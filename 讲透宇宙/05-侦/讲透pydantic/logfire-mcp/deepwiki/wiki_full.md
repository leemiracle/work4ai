# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/__main__.py](logfire_mcp/__main__.py)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This document provides a high-level overview of the logfire-mcp project, explaining its purpose, architecture, and how its components interact. For detailed information about specific tools, see [Available Tools](#5). For setup instructions, see [Getting Started](#2). For architecture details, see [Architecture](#4).

## Purpose and Scope

`logfire-mcp` is a Model Context Protocol (MCP) server that provides Large Language Models (LLMs) with programmatic access to OpenTelemetry traces and metrics stored in Pydantic Logfire. The server exposes a set of tools that allow LLMs to query telemetry data, analyze distributed traces, and execute arbitrary SQL queries against Logfire's DataFusion database.

The project serves as a bridge between MCP-compatible development tools (Cursor, Claude Desktop, VS Code, Cline, Zed) and the Pydantic Logfire observability platform, enabling conversational queries about application telemetry.

**Sources:** [README.md:3-13](), [logfire_mcp/main.py:1-173]()

## System Architecture

The following diagram shows how logfire-mcp fits into the broader MCP ecosystem:

```mermaid
graph TB
    subgraph "MCP Clients"
        Cursor["Cursor IDE"]
        Claude["Claude Desktop"]
        VSCode["VS Code"]
        Cline["Cline"]
        Zed["Zed Editor"]
    end
    
    subgraph "logfire_mcp Package"
        CLI["__main__.py<br/>CLI Entry Point"]
        Factory["app_factory()<br/>in main.py"]
        FastMCP["FastMCP Instance"]
        Lifespan["Lifespan Context Manager"]
        State["MCPState Dataclass"]
    end
    
    subgraph "Tools"
        T1["find_exceptions_in_file()"]
        T2["arbitrary_query()"]
        T3["logfire_link()"]
        T4["schema_reference()"]
    end
    
    subgraph "Query Layer"
        Client["AsyncLogfireQueryClient"]
    end
    
    subgraph "Pydantic Logfire"
        API["REST API Endpoints<br/>/v1/read-token-info<br/>/v1/schemas<br/>/v1/query"]
        DataFusion["DataFusion SQL Engine"]
    end
    
    Cursor -->|"stdio transport"| CLI
    Claude -->|"stdio transport"| CLI
    VSCode -->|"stdio transport"| CLI
    Cline -->|"stdio transport"| CLI
    Zed -->|"stdio transport"| CLI
    
    CLI -->|"calls"| Factory
    Factory -->|"creates"| FastMCP
    Factory -->|"configures"| Lifespan
    Lifespan -->|"initializes"| Client
    Lifespan -->|"yields"| State
    State -->|"contains"| Client
    
    FastMCP -->|"registers"| T1
    FastMCP -->|"registers"| T2
    FastMCP -->|"registers"| T3
    FastMCP -->|"registers"| T4
    
    T1 -->|"uses"| Client
    T2 -->|"uses"| Client
    T3 -->|"uses"| Client
    T4 -->|"uses"| Client
    
    Client -->|"HTTP requests with<br/>LOGFIRE_READ_TOKEN"| API
    API -->|"executes queries"| DataFusion
```

**Architecture Overview**

The system follows a layered architecture where MCP clients communicate with the server via stdio transport using JSON-RPC. The `FastMCP` instance manages tool registration and request routing, while the `AsyncLogfireQueryClient` handles authentication and communication with Logfire's REST API.

**Sources:** [logfire_mcp/__main__.py:13-52](), [logfire_mcp/main.py:150-164]()

## Core Components

The following table summarizes the key components and their responsibilities:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `main()` | [logfire_mcp/__main__.py:13-52]() | CLI entry point, argument parsing, token resolution |
| `app_factory()` | [logfire_mcp/main.py:150-164]() | Creates and configures FastMCP application instance |
| `MCPState` | [logfire_mcp/main.py:14-16]() | Dataclass holding shared state (logfire_client) |
| `AsyncLogfireQueryClient` | Referenced from logfire package | HTTP client for Logfire API queries |
| `find_exceptions_in_file()` | [logfire_mcp/main.py:35-59]() | Tool for finding exceptions in specific files |
| `arbitrary_query()` | [logfire_mcp/main.py:62-74]() | Tool for executing arbitrary SQL queries |
| `logfire_link()` | [logfire_mcp/main.py:133-147]() | Tool for generating Logfire UI trace links |
| `schema_reference()` | [logfire_mcp/main.py:77-130]() | Tool for retrieving DataFusion schema information |

**Sources:** [logfire_mcp/main.py:1-173](), [logfire_mcp/__main__.py:1-102]()

## Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as "MCP Client"
    participant Main as "__main__.main()"
    participant Factory as "app_factory()"
    participant FastMCP
    participant Lifespan
    participant State as "MCPState"
    participant QueryClient as "AsyncLogfireQueryClient"
    participant Logfire as "Logfire API"
    
    User->>Client: Configure with uvx logfire-mcp@latest
    Client->>Main: Launch via stdio with LOGFIRE_READ_TOKEN
    Main->>Main: Parse args and resolve token
    Main->>Factory: Call with token and base_url
    Factory->>FastMCP: Create FastMCP instance
    Factory->>Lifespan: Define lifespan context manager
    activate Lifespan
    Lifespan->>QueryClient: Initialize with token and headers
    Lifespan->>State: Create MCPState(logfire_client)
    Lifespan-->>Factory: Yield state
    Factory->>FastMCP: Register tools
    Factory-->>Main: Return FastMCP app
    Main->>FastMCP: app.run(transport='stdio')
    
    Note over Client,FastMCP: Server running, accepting tool calls
    
    Client->>FastMCP: Call tool (e.g., find_exceptions_in_file)
    FastMCP->>State: Access ctx.request_context.lifespan_context
    State->>QueryClient: Execute query_json_rows()
    QueryClient->>Logfire: HTTP POST with SQL query
    Logfire-->>QueryClient: JSON response with rows
    QueryClient-->>FastMCP: Return rows
    FastMCP-->>Client: Return tool response
    
    deactivate Lifespan
```

**Data Flow**

1. **Initialization**: The CLI entry point resolves authentication tokens from command-line arguments, environment variables, or `.env` files
2. **Application Creation**: `app_factory()` creates a `FastMCP` instance with a lifespan context that initializes `AsyncLogfireQueryClient`
3. **Tool Registration**: Four tools are registered with the FastMCP instance
4. **Request Handling**: When a tool is invoked, it accesses the `logfire_client` from `MCPState` via the context parameter
5. **Query Execution**: The client sends authenticated HTTP requests to Logfire's REST API
6. **Response Formatting**: Query results are returned as JSON structures to the MCP client

**Sources:** [logfire_mcp/__main__.py:13-52](), [logfire_mcp/main.py:150-164]()

## Tool Architecture

The four tools exposed by the MCP server follow a consistent pattern:

```mermaid
graph LR
    subgraph "Tool Function Signature"
        Ctx["ctx: Context[ServerSession, MCPState]"]
        Params["Function-specific parameters<br/>with Pydantic Field annotations"]
    end
    
    subgraph "Tool Implementation"
        Extract["Extract logfire_client<br/>from ctx.request_context.lifespan_context"]
        Query["Construct SQL query<br/>or API call"]
        Execute["Call AsyncLogfireQueryClient methods:<br/>query_json_rows() or client.get()"]
    end
    
    subgraph "Return Types"
        List["list[Any]<br/>(find_exceptions_in_file, arbitrary_query)"]
        Str["str<br/>(logfire_link, schema_reference)"]
    end
    
    Ctx --> Extract
    Params --> Query
    Extract --> Execute
    Query --> Execute
    Execute --> List
    Execute --> Str
```

Each tool:
- Accepts a `Context[ServerSession, MCPState]` parameter to access shared state
- Uses Pydantic `Field` annotations for parameter validation and description
- Extracts the `logfire_client` from the context's lifespan state
- Executes queries or API calls via `AsyncLogfireQueryClient`
- Returns structured data (lists or strings) for LLM consumption

**Sources:** [logfire_mcp/main.py:35-148]()

## Authentication and Configuration

The server supports multiple methods for providing authentication credentials:

| Method | Priority | Source Location |
|--------|----------|-----------------|
| `--read-token` CLI argument | 1 (highest) | [logfire_mcp/__main__.py:21-24]() |
| `LOGFIRE_READ_TOKEN` environment variable | 2 | [logfire_mcp/__main__.py:38-44]() |
| `.env` file in working directory | 3 (lowest) | [logfire_mcp/__main__.py:91-97]() |

The `get_read_token()` function implements this resolution order at [logfire_mcp/__main__.py:91-97](). Base URL configuration follows a similar pattern with `LOGFIRE_BASE_URL` environment variable or `--base-url` argument.

**Sources:** [logfire_mcp/__main__.py:38-46](), [logfire_mcp/__main__.py:91-97](), [README.md:44-94]()

## Operational Modes

The server supports two operational modes controlled by the `--test` flag:

### Server Mode (default)

```mermaid
graph LR
    Main["main()"] --> AppFactory["app_factory()"]
    AppFactory --> FastMCP["FastMCP instance"]
    FastMCP --> Run["app.run(transport='stdio')"]
    Run --> Stdio["Listen on stdio for MCP requests"]
```

Server mode creates the FastMCP application and runs it with stdio transport, waiting for MCP client connections.

### Test Mode (`--test` flag)

```mermaid
graph LR
    Main["main()"] --> Test["test() async function"]
    Test --> Subprocess["Spawn self as subprocess"]
    Subprocess --> Client["Create ClientSession"]
    Client --> Init["Initialize connection"]
    Init --> List["List tools and resources"]
    List --> Call["Call test tools"]
    Call --> Exit["Exit with results"]
```

Test mode spawns the server as a subprocess and tests tool invocation using the MCP client session API. This validates that the server can start, authenticate, and respond to tool calls.

**Sources:** [logfire_mcp/__main__.py:31-52](), [logfire_mcp/__main__.py:54-89]()

## Key Technologies

The project relies on the following core dependencies:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `logfire` | `>=3.7.1` | Provides `AsyncLogfireQueryClient` for API communication |
| `mcp[cli]` | `>=1.10.0` | FastMCP framework and MCP protocol implementation |
| `python-dotenv` | `>=1.1.1` | `.env` file parsing for configuration |

The server requires Python 3.11 or higher and uses `uv` for dependency management and distribution. The package is distributed via PyPI with version numbers dynamically generated from Git tags using `uv-dynamic-versioning`.

**Sources:** [README.md:36-42](), referenced from pyproject.toml

## Request-Response Example

The following diagram illustrates a complete request-response cycle for the `find_exceptions_in_file` tool:

```mermaid
sequenceDiagram
    participant LLM
    participant Tool as "find_exceptions_in_file()"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire /v1/query"
    participant DF as "DataFusion Engine"
    
    LLM->>Tool: Invoke with filepath='app/api.py', age=1440
    Tool->>Tool: Calculate min_timestamp = now() - 1440 minutes
    Tool->>Tool: Construct SQL query with LIKE filter
    Tool->>Client: query_json_rows(sql, min_timestamp)
    Client->>API: POST with query and authentication
    API->>DF: Execute SQL against records table
    DF-->>API: Return matching exception records
    API-->>Client: JSON response with rows array
    Client-->>Tool: Return result['rows']
    Tool-->>LLM: List of exception dictionaries
```

Each exception record includes:
- `created_at`: Timestamp of the exception
- `message`: Log message
- `exception_type`: Exception class name
- `exception_message`: Exception message
- `exception_stacktrace`: Full stack trace with file paths

**Sources:** [logfire_mcp/main.py:35-59](), [README.md:201-229]()

## Distribution and Deployment

The package is distributed through PyPI and can be executed without installation using `uvx`:

```mermaid
graph TB
    Git["Git Repository<br/>pydantic/logfire-mcp"] --> CI["GitHub Actions CI"]
    CI --> Build["uv build"]
    Build --> PyPI["PyPI Package Index"]
    PyPI --> UV["uvx logfire-mcp@latest"]
    UV --> Runtime["Server Runtime"]
    
    Config["MCP Client Config"] --> UV
    Token["LOGFIRE_READ_TOKEN"] --> Runtime
```

The `uvx` command downloads the latest version from PyPI and executes it in an isolated environment, making deployment as simple as:

```bash
uvx logfire-mcp@latest --read-token=YOUR_TOKEN
```

MCP clients typically configure this command in their settings files (`.cursor/mcp.json`, Claude Desktop config, `.vscode/mcp.json`, etc.) to automatically launch the server when needed.

**Sources:** [README.md:54-76](), [README.md:96-197]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page explains how to install the `logfire-mcp` package and its prerequisites. For information about configuring authentication after installation, see [Authentication and Configuration](#2.2). For information about setting up specific MCP clients, see [MCP Client Integration](#3).

## Purpose and Scope

The installation process for `logfire-mcp` involves two steps: installing the `uv` package manager, and then using `uvx` (provided by `uv`) to install and run the MCP server. This page covers system requirements, installation procedures, and dependency resolution.

## System Requirements

The `logfire-mcp` package has the following requirements:

| Requirement | Specification | Source |
|------------|---------------|---------|
| Python Version | ≥ 3.11 | [pyproject.toml:22]() |
| Package Manager | `uv` (latest recommended) | [README.md:38-40]() |
| Operating Systems | Linux, macOS, Windows | Inherited from `uv` |

The package is tested on Python versions 3.11, 3.12, and 3.13, as defined in the project classifiers [pyproject.toml:29-31]().

**Sources:** [pyproject.toml:22](), [pyproject.toml:29-31](), [README.md:38-40]()

## Installation Flow

```mermaid
graph TB
    User["User"]
    
    subgraph "Step 1: Install uv"
        CheckUV["Check if uv installed"]
        InstallUV["Install uv via<br/>curl or pip"]
        UpdateUV["uv self update"]
    end
    
    subgraph "Step 2: Install logfire-mcp"
        UVX["uvx command"]
        PyPI["PyPI Registry"]
        DownloadPkg["Download logfire-mcp<br/>wheel/sdist"]
        ResolveDeps["Resolve dependencies:<br/>logfire, mcp[cli],<br/>python-dotenv"]
        InstallDeps["Install to isolated<br/>environment"]
    end
    
    subgraph "Step 3: Verification"
        RunServer["uvx logfire-mcp@latest<br/>--read-token=TOKEN"]
        ServerReady["Server running<br/>on stdio"]
    end
    
    User --> CheckUV
    CheckUV -->|not installed| InstallUV
    CheckUV -->|old version| UpdateUV
    InstallUV --> UVX
    UpdateUV --> UVX
    CheckUV -->|latest| UVX
    
    UVX --> PyPI
    PyPI --> DownloadPkg
    DownloadPkg --> ResolveDeps
    ResolveDeps --> InstallDeps
    InstallDeps --> RunServer
    RunServer --> ServerReady
```

**Sources:** [README.md:36-80](), Diagram 5 from system architecture

## Step 1: Install uv

The `uv` package manager is required to install and run `logfire-mcp`. It provides the `uvx` command, which installs packages in isolated environments and executes them.

### Installation Methods

Install `uv` using one of the following methods:

**On macOS and Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**On Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Using pip:**
```bash
pip install uv
```

For detailed installation instructions and alternative methods, consult the official `uv` installation documentation at https://docs.astral.sh/uv/getting-started/installation/.

### Updating uv

If you have an older version of `uv` installed, update it to the latest version:

```bash
uv self update
```

This is important because `logfire-mcp` may require features from recent `uv` versions [README.md:42]().

**Sources:** [README.md:36-42]()

## Step 2: Install logfire-mcp

Once `uv` is installed, you can install and run `logfire-mcp` using the `uvx` command. The `uvx` tool automatically handles dependency resolution, creates an isolated environment, and executes the package.

### Basic Installation Command

```bash
uvx logfire-mcp@latest --read-token=YOUR_READ_TOKEN
```

This command performs the following operations:

1. Downloads the latest version of `logfire-mcp` from PyPI
2. Resolves and installs all runtime dependencies
3. Creates an isolated virtual environment
4. Executes the `logfire-mcp` entry point defined in [pyproject.toml:35-36]()

### Version Pinning

To install a specific version instead of `@latest`:

```bash
uvx logfire-mcp@0.2.0 --read-token=YOUR_READ_TOKEN
```

The version number is dynamically generated from Git tags using `uv-dynamic-versioning` [pyproject.toml:8-11]().

**Sources:** [README.md:55-75](), [pyproject.toml:35-36](), [pyproject.toml:8-11]()

## Runtime Dependencies

```mermaid
graph TB
    LogfireMCP["logfire-mcp"]
    
    subgraph "Direct Dependencies"
        Logfire["logfire >= 3.7.1"]
        MCP["mcp[cli] >= 1.10.0"]
        Dotenv["python-dotenv >= 1.1.1"]
    end
    
    subgraph "Purpose"
        LogfirePurpose["Logfire API client<br/>for querying traces"]
        MCPPurpose["FastMCP framework<br/>stdio transport"]
        DotenvPurpose["Load .env files<br/>for configuration"]
    end
    
    LogfireMCP --> Logfire
    LogfireMCP --> MCP
    LogfireMCP --> Dotenv
    
    Logfire -.-> LogfirePurpose
    MCP -.-> MCPPurpose
    Dotenv -.-> DotenvPurpose
```

The package declares three runtime dependencies in [pyproject.toml:33]():

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `logfire` | ≥ 3.7.1 | Provides `AsyncLogfireQueryClient` for querying the Logfire API [logfire_mcp/main.py:21]() |
| `mcp[cli]` | ≥ 1.10.0 | FastMCP framework with stdio transport support [logfire_mcp/main.py:13-14]() |
| `python-dotenv` | ≥ 1.1.1 | Loads configuration from `.env` files [logfire_mcp/__main__.py:11]() |

The `mcp[cli]` extra includes the CLI tooling required for stdio transport, which is used by all MCP clients [logfire_mcp/main.py:100]().

**Sources:** [pyproject.toml:33](), [logfire_mcp/main.py:13-14](), [logfire_mcp/main.py:21](), [logfire_mcp/__main__.py:11]()

## Installation Verification

After installation, verify that `logfire-mcp` is working correctly:

### Test Mode

The package includes a built-in test mode that validates the installation:

```bash
uvx logfire-mcp@latest --test --read-token=YOUR_READ_TOKEN
```

This spawns the server as a subprocess and executes test tool invocations to verify functionality [logfire_mcp/__main__.py:27-48]().

### Server Mode

To run the server in normal mode (waiting for client connections):

```bash
uvx logfire-mcp@latest --read-token=YOUR_READ_TOKEN
```

The server will start and wait for stdio input from an MCP client. If the command executes without errors, the installation is successful. To exit, press `Ctrl+C`.

**Sources:** [README.md:55-79](), [logfire_mcp/__main__.py:27-48]()

## Package Distribution Architecture

```mermaid
graph LR
    subgraph "GitHub Repository"
        Source["Source Code<br/>logfire_mcp/*.py"]
        Pyproject["pyproject.toml"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>build backend"]
        UVDynamic["uv-dynamic-versioning<br/>from git tags"]
    end
    
    subgraph "Distribution Artifacts"
        Wheel["logfire_mcp-X.Y.Z-py3-none-any.whl"]
        Sdist["logfire_mcp-X.Y.Z.tar.gz"]
    end
    
    subgraph "PyPI Registry"
        PyPIPkg["logfire-mcp package"]
    end
    
    subgraph "End User"
        UVXCmd["uvx logfire-mcp@latest"]
    end
    
    Source --> Hatchling
    Pyproject --> Hatchling
    Pyproject --> UVDynamic
    UVDynamic --> Hatchling
    Hatchling --> Wheel
    Hatchling --> Sdist
    Wheel --> PyPIPkg
    Sdist --> PyPIPkg
    PyPIPkg --> UVXCmd
```

The package is built using `hatchling` as the build backend [pyproject.toml:2-3]() with dynamic versioning from Git history [pyproject.toml:5-11](). The build process creates:

1. **Wheel distribution** (`.whl`): Binary distribution format for faster installation
2. **Source distribution** (`.tar.gz`): Contains full source code for inspection

Both distributions are uploaded to PyPI via GitHub Actions trusted publishing workflow. When you run `uvx logfire-mcp@latest`, `uvx` downloads the appropriate distribution from PyPI and installs it in an isolated environment.

**Sources:** [pyproject.toml:1-11](), Diagram 5 from system architecture

## Troubleshooting

### Common Issues

**Problem:** `uv: command not found`
- **Solution:** Ensure `uv` is installed and in your PATH. Run the installation script again or add `~/.cargo/bin` (Linux/macOS) or `%USERPROFILE%\.cargo\bin` (Windows) to your PATH.

**Problem:** `Python 3.11 or higher is required`
- **Solution:** Install Python 3.11 or newer. Check your version with `python --version`.

**Problem:** Package not found on PyPI
- **Solution:** Verify you have an internet connection and that PyPI is accessible. Try specifying a version explicitly: `uvx logfire-mcp@0.2.0`.

**Problem:** Read token authentication fails
- **Solution:** This is a configuration issue, not an installation issue. See [Authentication and Configuration](#2.2) for token setup instructions.

**Sources:** [README.md:36-94](), [pyproject.toml:22]()

## Next Steps

After successful installation, proceed to [Authentication and Configuration](#2.2) to set up your Logfire read token and configure the server for use with MCP clients.

---

# Page: Authentication and Configuration

# Authentication and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/__main__.py](logfire_mcp/__main__.py)

</details>



## Purpose and Scope

This document explains how to authenticate the logfire-mcp server with the Pydantic Logfire platform and configure optional settings. Authentication is required to access your project's telemetry data through the Logfire APIs. For information about installing the server, see [Installation](#2.1). For information about integrating with specific MCP clients, see [MCP Client Integration](#3).

## Overview

The logfire-mcp server requires authentication via a read token to access the Pydantic Logfire platform. The system provides flexible configuration options with a clear precedence order. Configuration can be provided through CLI arguments, environment variables, or a `.env` file.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["--read-token<br/>--base-url<br/>CLI Arguments"]
        ENV["LOGFIRE_READ_TOKEN<br/>LOGFIRE_BASE_URL<br/>Environment Variables"]
        DOTENV[".env File<br/>LOGFIRE_READ_TOKEN"]
    end
    
    subgraph "Resolution Logic"
        GET_TOKEN["get_read_token()<br/>logfire_mcp/__main__.py:91-97"]
        GET_BASE["os.getenv('LOGFIRE_BASE_URL')<br/>logfire_mcp/__main__.py:46"]
    end
    
    subgraph "Validation"
        VALIDATE["parser.error()<br/>if token missing"]
    end
    
    subgraph "Application"
        FACTORY["app_factory()<br/>with resolved config"]
    end
    
    CLI -->|"Priority 1"| GET_TOKEN
    ENV -->|"Priority 2"| GET_TOKEN
    DOTENV -->|"Priority 3"| GET_TOKEN
    
    CLI -->|"Priority 1"| GET_BASE
    ENV -->|"Priority 2"| GET_BASE
    
    GET_TOKEN --> VALIDATE
    GET_BASE --> FACTORY
    VALIDATE -->|"token present"| FACTORY
    VALIDATE -->|"token missing"| ERROR["Exit with error message"]
    
    style GET_TOKEN fill:#f9f9f9
    style VALIDATE fill:#f9f9f9
    style FACTORY fill:#f9f9f9
```

**Configuration Resolution Flow**: Shows how configuration values are resolved with priority order and validation.

Sources: [logfire_mcp/__main__.py:20-46](), [logfire_mcp/__main__.py:91-97]()

## Required: Pydantic Logfire Read Token

### What is a Read Token?

A read token is a credential that grants read-only access to a specific Pydantic Logfire project. The token is required for all API requests made by the MCP server to retrieve telemetry data.

**Important:** Read tokens are project-specific. Each project requires its own token, and a token from one project cannot be used to access data from another project.

### Obtaining a Read Token

1. Navigate to your project settings in Pydantic Logfire
2. Access the "Read Tokens" section at: `https://logfire.pydantic.dev/-/redirect/latest-project/settings/read-tokens`
3. Create a new read token for your project
4. Copy the token value (format: `pylf_v1_us_...`)

The token should be stored securely and not committed to version control systems.

Sources: [README.md:44-51]()

## Configuration Methods

The logfire-mcp server supports three methods for providing configuration, evaluated in the following precedence order:

| Priority | Method | Token Parameter | Base URL Parameter | Persistence |
|----------|--------|-----------------|-------------------|-------------|
| 1 | CLI Arguments | `--read-token` | `--base-url` | Session only |
| 2 | Environment Variables | `LOGFIRE_READ_TOKEN` | `LOGFIRE_BASE_URL` | Shell session |
| 3 | `.env` File | `LOGFIRE_READ_TOKEN` | Not supported | Directory-specific |

### Method 1: CLI Arguments

Pass configuration directly when launching the server:

```bash
uvx logfire-mcp@latest --read-token=pylf_v1_us_abc123xyz
```

For self-hosted installations, include the base URL:

```bash
uvx logfire-mcp@latest --read-token=pylf_v1_us_abc123xyz --base-url=https://logfire.my-company.com
```

**Use Case:** Cursor IDE configuration, which does not support environment variable injection in MCP configuration.

**Implementation:** [logfire_mcp/__main__.py:20-30]() defines the argument parser, and [logfire_mcp/__main__.py:39]() retrieves the value.

Sources: [README.md:71-79](), [README.md:90-94](), [logfire_mcp/__main__.py:20-30]()

### Method 2: Environment Variables

Set environment variables in your shell:

```bash
export LOGFIRE_READ_TOKEN=pylf_v1_us_abc123xyz
export LOGFIRE_BASE_URL=https://logfire.my-company.com  # Optional

uvx logfire-mcp@latest
```

Or inline with the command:

```bash
LOGFIRE_READ_TOKEN=pylf_v1_us_abc123xyz uvx logfire-mcp@latest
```

**Use Case:** Claude Desktop, VS Code, Cline, and Zed configurations, which support environment variable injection.

**Implementation:** [logfire_mcp/__main__.py:94-95]() checks `os.getenv('LOGFIRE_READ_TOKEN')`, and [logfire_mcp/__main__.py:46]() checks `os.getenv('LOGFIRE_BASE_URL')`.

Sources: [README.md:57-61](), [README.md:84-88](), [logfire_mcp/__main__.py:94-95](), [logfire_mcp/__main__.py:46]()

### Method 3: `.env` File

Create a `.env` file in the working directory:

```bash
LOGFIRE_READ_TOKEN=pylf_v1_us_abc123xyz
```

**Important:** The MCP server must be launched from the directory containing the `.env` file for this method to work. The `python-dotenv` library uses `find_dotenv(usecwd=True)` to locate the file.

**Limitation:** Base URL configuration via `.env` file is not supported. Only the read token can be configured this way.

**Implementation:** [logfire_mcp/__main__.py:97]() uses `dotenv_values(dotenv_path=find_dotenv(usecwd=True))` to load the token.

Sources: [README.md:63-69](), [logfire_mcp/__main__.py:97]()

## Configuration Resolution Details

```mermaid
sequenceDiagram
    participant CLI as "CLI Parser"
    participant Main as "main()<br/>__main__.py:13"
    participant Resolver as "get_read_token()<br/>__main__.py:91"
    participant DotEnv as "python-dotenv<br/>Library"
    participant App as "app_factory()<br/>main.py"
    
    CLI->>Main: "Parse args<br/>(--read-token, --base-url)"
    Main->>Resolver: "get_read_token(args)"
    
    alt "args.read_token provided"
        Resolver-->>Main: "token, 'CLI argument'"
    else "LOGFIRE_READ_TOKEN env var set"
        Resolver->>Resolver: "os.getenv('LOGFIRE_READ_TOKEN')"
        Resolver-->>Main: "token, 'environment variable'"
    else "Check .env file"
        Resolver->>DotEnv: "find_dotenv(usecwd=True)"
        DotEnv->>DotEnv: "Search for .env<br/>in current directory"
        DotEnv-->>Resolver: "dotenv_path"
        Resolver->>DotEnv: "dotenv_values(dotenv_path)"
        DotEnv-->>Resolver: "{'LOGFIRE_READ_TOKEN': value}"
        Resolver-->>Main: "token, 'dotenv file'"
    end
    
    Main->>Main: "os.getenv('LOGFIRE_BASE_URL')<br/>or args.base_url"
    
    alt "Token found"
        Main->>App: "app_factory(token, base_url)"
    else "Token not found"
        Main->>Main: "parser.error()<br/>Exit with message"
    end
```

**Configuration Resolution Sequence**: Shows the exact order and logic for resolving configuration values.

Sources: [logfire_mcp/__main__.py:38-51](), [logfire_mcp/__main__.py:91-97]()

## Optional: Base URL Configuration

### When Base URL is Required

The base URL configuration is only necessary when using a self-hosted Pydantic Logfire installation. The default configuration assumes the hosted Logfire platform.

### Configuration Methods

The base URL can be configured through:

1. **CLI Argument**: `--base-url=https://logfire.my-company.com`
2. **Environment Variable**: `LOGFIRE_BASE_URL=https://logfire.my-company.com`

Example with both token and base URL:

```bash
uvx logfire-mcp@latest \
  --read-token=pylf_v1_us_abc123xyz \
  --base-url=https://logfire.my-company.com
```

Or using environment variables:

```bash
LOGFIRE_READ_TOKEN=pylf_v1_us_abc123xyz \
LOGFIRE_BASE_URL=https://logfire.my-company.com \
uvx logfire-mcp@latest
```

**Note:** The `.env` file method does not support `LOGFIRE_BASE_URL` configuration. This is because [logfire_mcp/__main__.py:46]() only checks `os.getenv()` and `args.base_url`, not the dotenv values.

Sources: [README.md:81-94](), [logfire_mcp/__main__.py:26-30](), [logfire_mcp/__main__.py:46]()

## Validation and Error Handling

If no read token is found through any configuration method, the server exits with an error message:

```
error: Pydantic Logfire read token must be provided either via --read-token argument or LOGFIRE_READ_TOKEN environment variable
```

**Implementation:** The validation occurs at [logfire_mcp/__main__.py:40-44]() using `parser.error()`, which prints the error message and exits with status code 2.

Sources: [logfire_mcp/__main__.py:40-44]()

## Test Mode Configuration

The `--test` flag enables a test mode that validates configuration and tests server connectivity:

```bash
uvx logfire-mcp@latest --read-token=pylf_v1_us_abc123xyz --test
```

This mode:
1. Displays the configured token (partially masked) and its source
2. Displays the base URL if configured
3. Launches a server subprocess
4. Tests tool listing and invocation
5. Exits after validation

Test mode output includes:
- Token source identification (`CLI argument`, `environment variable`, or `dotenv file`)
- Available tools and resources
- Sample tool invocations to verify connectivity

**Implementation:** [logfire_mcp/__main__.py:47-48]() invokes [logfire_mcp/__main__.py:54-88]() when the `--test` flag is present.

Sources: [logfire_mcp/__main__.py:31](), [logfire_mcp/__main__.py:47-48](), [logfire_mcp/__main__.py:54-88]()

## Configuration in MCP Client Files

Different MCP clients require different configuration formats. Here's how authentication is specified in each:

### Cursor Configuration

File: `.cursor/mcp.json`

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": ["logfire-mcp@latest", "--read-token=YOUR-TOKEN"]
    }
  }
}
```

**Note:** Cursor does not support the `env` field, requiring CLI argument configuration.

### Claude Desktop / VS Code / Cline Configuration

Files: Claude Desktop settings, `.vscode/mcp.json`, `cline_mcp_settings.json`

```json
{
  "command": ["uvx"],
  "args": ["logfire-mcp@latest"],
  "env": {
    "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
  }
}
```

These clients support environment variable injection through the `env` field.

For detailed client-specific configuration instructions, see [MCP Client Integration](#3).

Sources: [README.md:98-196]()

## Security Considerations

1. **Token Storage**: Never commit read tokens to version control. Use environment variables or `.env` files (with `.env` in `.gitignore`)
2. **Token Scope**: Read tokens provide read-only access to a single project
3. **Token Format**: Tokens follow the format `pylf_v1_us_...` or similar regional variants
4. **Rotation**: Read tokens can be rotated in the Logfire project settings without code changes

Sources: [README.md:44-51]()

---

# Page: MCP Client Integration

# MCP Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the architecture and configuration patterns for integrating the logfire-mcp server with Model Context Protocol (MCP) clients. It explains how MCP clients communicate with the server, the common configuration patterns across different clients, and provides an overview of supported clients.

For detailed step-by-step setup instructions for specific clients, see:
- Cursor: [#3.1](#3.1)
- Claude Desktop: [#3.2](#3.2)
- VS Code: [#3.3](#3.3)
- Other clients (Cline, Zed): [#3.4](#3.4)

For information about obtaining authentication tokens and configuring the server itself, see [Authentication and Configuration](#2.2).

## Overview

The logfire-mcp server implements the Model Context Protocol (MCP), enabling Large Language Models (LLMs) to access Pydantic Logfire telemetry data through tool invocations. MCP clients such as Cursor IDE, Claude Desktop, VS Code, Cline, and Zed Editor can launch and communicate with the server to provide LLMs with access to trace and metric analysis tools.

The server is distributed as a Python package and is launched on-demand by MCP clients using the `uvx` command from the `uv` package manager. Clients communicate with the server over standard input/output (stdio) using JSON-RPC messages.

Sources: [README.md:1-264]()

## Communication Architecture

The following diagram illustrates how MCP clients establish connections with the logfire-mcp server and how messages flow through the system:

```mermaid
graph TB
    subgraph "MCP Client Process"
        CLIENT["MCP Client<br/>(Cursor/Claude/VS Code/etc)"]
        LLM["LLM Integration"]
    end
    
    subgraph "Server Launch"
        UVX["uvx command"]
        ARGS["Command Arguments<br/>--read-token<br/>--base-url"]
        ENV["Environment Variables<br/>LOGFIRE_READ_TOKEN<br/>LOGFIRE_BASE_URL"]
    end
    
    subgraph "logfire-mcp Process"
        MAIN["__main__.py<br/>CLI Entry Point"]
        FACTORY["main.py<br/>app_factory()"]
        FASTMCP["FastMCP Application"]
        STDIO["stdio Transport"]
    end
    
    subgraph "Protocol Layer"
        JSONRPC["JSON-RPC Messages"]
        SESSION["MCP Session"]
    end
    
    subgraph "Tool Execution"
        TOOLS["Registered Tools<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"]
    end
    
    CLIENT -->|"spawns subprocess"| UVX
    CLIENT -->|"passes configuration"| ARGS
    CLIENT -->|"sets environment"| ENV
    
    UVX -->|"launches"| MAIN
    ARGS -->|"parsed by"| MAIN
    ENV -->|"loaded by"| MAIN
    
    MAIN -->|"creates"| FACTORY
    FACTORY -->|"initializes"| FASTMCP
    FASTMCP -->|"configures"| STDIO
    
    CLIENT <-->|"stdin/stdout pipes"| STDIO
    STDIO <-->|"serializes/deserializes"| JSONRPC
    JSONRPC <-->|"manages"| SESSION
    
    LLM -->|"tool invocation request"| CLIENT
    SESSION -->|"routes to"| TOOLS
    TOOLS -->|"returns results"| SESSION
    SESSION -->|"response"| LLM
```

**Client-Server Communication Flow**

The MCP client spawns the logfire-mcp server as a subprocess using the `uvx` command. The client passes configuration through command-line arguments and environment variables, then establishes bidirectional communication over stdin/stdout pipes. All messages are serialized as JSON-RPC over the stdio transport.

Sources: [README.md:98-197]()

## Configuration Patterns

MCP clients use different configuration file formats, but all follow a common pattern of specifying the command to launch the server, arguments, and environment variables. The following diagram maps the common configuration elements to their roles:

```mermaid
graph LR
    subgraph "Configuration Elements"
        CMD["command: uvx"]
        PKG["package: logfire-mcp@latest"]
        TOKEN_ARG["--read-token argument"]
        TOKEN_ENV["LOGFIRE_READ_TOKEN env"]
        BASE_URL_ARG["--base-url argument"]
        BASE_URL_ENV["LOGFIRE_BASE_URL env"]
    end
    
    subgraph "Server Resolution"
        UVX_EXEC["uvx executable"]
        PYPI["PyPI Package Registry"]
        VERSION["Latest Package Version"]
    end
    
    subgraph "Server Configuration"
        CLI_PARSER["__main__.py<br/>argument parser"]
        DOTENV["python-dotenv<br/>loader"]
        TOKEN["read_token variable"]
        BASE_URL["base_url variable"]
    end
    
    CMD -->|"executes"| UVX_EXEC
    PKG -->|"resolves from"| PYPI
    PYPI -->|"downloads"| VERSION
    UVX_EXEC -->|"runs"| VERSION
    
    TOKEN_ARG -->|"parsed by"| CLI_PARSER
    TOKEN_ENV -->|"loaded by"| DOTENV
    CLI_PARSER -->|"sets"| TOKEN
    DOTENV -->|"provides"| TOKEN
    
    BASE_URL_ARG -->|"parsed by"| CLI_PARSER
    BASE_URL_ENV -->|"loaded by"| DOTENV
    CLI_PARSER -->|"sets"| BASE_URL
    DOTENV -->|"provides"| BASE_URL
```

**Configuration Resolution**

The server accepts configuration through both command-line arguments and environment variables. Command-line arguments take precedence over environment variables, which take precedence over `.env` file values. The `--read-token` and `--base-url` arguments map to `LOGFIRE_READ_TOKEN` and `LOGFIRE_BASE_URL` environment variables respectively.

Sources: [README.md:57-94]()

## Supported MCP Clients

The logfire-mcp server is compatible with multiple MCP clients, each using slightly different configuration file formats and locations:

| Client | Configuration File | Token Method | Notes |
|--------|-------------------|--------------|-------|
| **Cursor IDE** | `.cursor/mcp.json` | `--read-token` argument only | Does not support `env` field in configuration |
| **Claude Desktop** | Claude settings file | `env.LOGFIRE_READ_TOKEN` | Standard MCP configuration format |
| **VS Code** | `.vscode/mcp.json` | `env.LOGFIRE_READ_TOKEN` | Requires MCP support enabled in settings |
| **Cline** | `cline_mcp_settings.json` | `env.LOGFIRE_READ_TOKEN` | Includes `disabled` and `autoApprove` fields |
| **Zed Editor** | `.zed/settings.json` | `env.LOGFIRE_READ_TOKEN` | Uses `context_servers` configuration key |

All clients use the `uvx` command to launch the server with the `logfire-mcp@latest` package specification.

Sources: [README.md:98-197]()

## Common Configuration Elements

### Command Specification

All MCP clients specify the server launch command using a consistent pattern:

```json
{
  "command": "uvx",
  "args": ["logfire-mcp@latest"]
}
```

The `uvx` command is provided by the `uv` package manager and automatically resolves and executes Python packages from PyPI. The `@latest` suffix ensures the most recent version is used.

Sources: [README.md:106-107](), [README.md:129-130](), [README.md:146-147](), [README.md:169-170](), [README.md:188-189]()

### Authentication Token

The authentication token can be provided in two ways:

**Environment Variable (Recommended)**:
```json
{
  "env": {
    "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
  }
}
```

**Command-Line Argument**:
```json
{
  "args": ["logfire-mcp@latest", "--read-token=YOUR_TOKEN"]
}
```

Cursor IDE does not support the `env` field, so it must use the command-line argument approach.

Sources: [README.md:107](), [README.md:132-134](), [README.md:148-150](), [README.md:171-173](), [README.md:190-192]()

### Base URL (Self-Hosted Environments)

For self-hosted Logfire installations, the base URL can be specified:

**Environment Variable**:
```json
{
  "env": {
    "LOGFIRE_BASE_URL": "https://logfire.my-company.com"
  }
}
```

**Command-Line Argument**:
```json
{
  "args": ["logfire-mcp@latest", "--base-url=https://logfire.my-company.com"]
}
```

Sources: [README.md:84-94]()

## Server Lifecycle

The following sequence diagram illustrates the lifecycle of a client-server connection and tool invocation:

```mermaid
sequenceDiagram
    participant Client as "MCP Client Process"
    participant Subprocess as "Server Subprocess"
    participant Main as "__main__.py"
    participant Factory as "app_factory()"
    participant FastMCP as "FastMCP Application"
    participant Tool as "Tool Function"
    participant Logfire as "Logfire API"
    
    Client->>Subprocess: "spawn uvx logfire-mcp@latest"
    Note over Subprocess: "Process created with stdin/stdout pipes"
    
    Subprocess->>Main: "execute module"
    Main->>Main: "parse arguments and environment"
    Main->>Factory: "app_factory(read_token, base_url)"
    Factory->>FastMCP: "create FastMCP instance"
    Factory->>FastMCP: "register tools"
    Factory-->>Main: "return app"
    Main->>FastMCP: "app.run(transport='stdio')"
    
    Note over FastMCP: "Server ready, waiting for messages"
    
    Client->>FastMCP: "JSON-RPC: list tools"
    FastMCP-->>Client: "tool definitions"
    
    Client->>FastMCP: "JSON-RPC: invoke tool"
    FastMCP->>Tool: "call tool function"
    Tool->>Logfire: "HTTP request with read token"
    Logfire-->>Tool: "query results"
    Tool-->>FastMCP: "TextContent response"
    FastMCP-->>Client: "JSON-RPC: tool result"
    
    Client->>Subprocess: "close stdin"
    Subprocess->>FastMCP: "shutdown signal"
    FastMCP->>FastMCP: "cleanup resources"
    Subprocess->>Subprocess: "exit"
```

**Connection and Tool Invocation Flow**

1. The MCP client spawns the server subprocess using `uvx`
2. The server parses configuration and initializes the FastMCP application
3. The client queries available tools via JSON-RPC
4. The client invokes tools as needed by the LLM
5. Tools execute queries against the Logfire API
6. Results are returned to the client via JSON-RPC
7. The client terminates the server by closing stdin

Sources: [README.md:98-197]()

## Transport Protocol

The logfire-mcp server uses the stdio transport, which means all communication occurs over the subprocess's standard input and output streams. This is specified in the FastMCP application initialization:

```python
app.run(transport='stdio')
```

The stdio transport is preferred for MCP servers because:
- It integrates naturally with subprocess management in client applications
- It avoids network configuration and firewall issues
- It ensures the server process lifecycle is tied to the client process

Alternative MCP transports (such as Server-Sent Events) are not used by logfire-mcp.

Sources: [README.md:98-197]()

## Next Steps

For detailed configuration instructions specific to your MCP client:
- [Cursor Setup](#3.1)
- [Claude Desktop Setup](#3.2)
- [VS Code Setup](#3.3)
- [Other Clients (Cline, Zed)](#3.4)

For information about the tools available through the MCP server, see [Available Tools](#5).

---

# Page: Cursor Setup

# Cursor Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides step-by-step instructions for configuring Cursor IDE to use the logfire-mcp server. Cursor will automatically launch and manage the MCP server process when you interact with the AI assistant.

For information about installing `uv` and obtaining a read token, see [Installation](#2.1) and [Authentication and Configuration](#2.2). For setup instructions for other MCP clients, see [Claude Desktop Setup](#3.2), [VS Code Setup](#3.3), or [Other Clients](#3.4).

## Configuration Overview

Cursor discovers MCP servers through a JSON configuration file located in the `.cursor` directory of your project. Unlike other MCP clients, Cursor does not support the `env` field for environment variables, requiring authentication credentials to be passed directly through command-line arguments.

**Configuration File Structure**

```mermaid
graph TB
    Project["Project Root Directory"]
    CursorDir[".cursor/"]
    ConfigFile["mcp.json"]
    
    Project --> CursorDir
    CursorDir --> ConfigFile
    
    ConfigFile --> MCPServers["mcpServers object"]
    MCPServers --> LogfireConfig["logfire configuration"]
    
    LogfireConfig --> Command["command: uvx"]
    LogfireConfig --> Args["args array"]
    
    Args --> Package["logfire-mcp@latest"]
    Args --> Token["--read-token=YOUR_TOKEN"]
```

**Sources:** [README.md:98-113]()

## Step-by-Step Configuration

### 1. Create Configuration Directory

Create a `.cursor` directory in your project root if it doesn't already exist:

```bash
mkdir -p .cursor
```

### 2. Create MCP Configuration File

Create or edit `.cursor/mcp.json` in your project root with the following structure:

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": ["logfire-mcp@latest", "--read-token=YOUR-TOKEN"]
    }
  }
}
```

Replace `YOUR-TOKEN` with your actual Pydantic Logfire read token obtained from the Logfire project settings.

**Sources:** [README.md:100-111]()

### 3. Configuration Fields

| Field | Value | Description |
|-------|-------|-------------|
| `command` | `"uvx"` | The `uvx` executable provided by the `uv` package manager |
| `args[0]` | `"logfire-mcp@latest"` | Package specification that `uvx` will install and run |
| `args[1]` | `"--read-token=YOUR-TOKEN"` | Authentication token passed directly as a command-line argument |

**Important:** Cursor does not support the `env` field for environment variables. You cannot use `LOGFIRE_READ_TOKEN` as an environment variable in the Cursor configuration.

**Sources:** [README.md:98-113]()

### 4. Optional: Self-Hosted Logfire Configuration

If you are using a self-hosted Logfire instance, add the `--base-url` argument:

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": [
        "logfire-mcp@latest",
        "--read-token=YOUR-TOKEN",
        "--base-url=https://logfire.my-company.com"
      ]
    }
  }
}
```

**Sources:** [README.md:81-94]()

## Connection Flow

When Cursor starts and you interact with the AI assistant, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant Cursor["Cursor IDE"]
    participant UVX["uvx process"]
    participant MCPServer["logfire-mcp server<br/>(__main__.py)"]
    participant Logfire["Logfire API"]
    
    User->>Cursor: "Open AI chat"
    Cursor->>Cursor: "Read .cursor/mcp.json"
    Cursor->>UVX: "Launch: uvx logfire-mcp@latest --read-token=..."
    
    UVX->>UVX: "Resolve and download<br/>logfire-mcp package"
    UVX->>MCPServer: "Execute __main__.py<br/>with CLI arguments"
    
    MCPServer->>MCPServer: "Parse --read-token argument"
    MCPServer->>MCPServer: "app_factory() creates<br/>FastMCP instance"
    MCPServer->>MCPServer: "Register tools:<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"
    
    MCPServer->>Cursor: "stdio transport ready"
    Cursor->>Cursor: "MCP server available"
    
    Note over User,Cursor: "User asks question about traces"
    
    User->>Cursor: "What exceptions occurred<br/>in app/api.py?"
    Cursor->>MCPServer: "Tool call: find_exceptions_in_file"
    MCPServer->>Logfire: "HTTP request with read token"
    Logfire->>MCPServer: "Query results"
    MCPServer->>Cursor: "Formatted response"
    Cursor->>User: "Display results in chat"
```

**Sources:** [README.md:98-113](), [Diagram 4 from context]

## Verification

### Check MCP Server Status

After configuration, restart Cursor and open the AI chat. You can verify the MCP server is running by:

1. Opening the Cursor AI chat panel
2. Checking the MCP servers list (if Cursor provides such a UI)
3. Asking a question that would require MCP tools, such as: "What is the schema for the Logfire database?"

### Available Tools in Cursor

Once configured, the following tools become available to the Cursor AI assistant:

| Tool Name | Purpose | Reference |
|-----------|---------|-----------|
| `find_exceptions_in_file` | Find recent exceptions in traces by file path | [Tool Documentation](#5.1) |
| `arbitrary_query` | Execute custom SQL queries against Logfire DataFusion | [Tool Documentation](#5.2) |
| `logfire_link` | Generate Logfire UI links for traces | [Tool Documentation](#5.3) |
| `schema_reference` | Retrieve DataFusion database schema | [Tool Documentation](#5.4) |

**Sources:** [README.md:15-32]()

## Cursor-Specific Constraints

### Environment Variable Limitation

Cursor's MCP implementation does not support the `env` configuration field. This means:

- ❌ Cannot use `LOGFIRE_READ_TOKEN` environment variable
- ❌ Cannot load from `.env` file automatically
- ✅ Must use `--read-token` command-line argument
- ✅ Token is embedded directly in the configuration file

**Security Consideration:** Since the token must be in the `.cursor/mcp.json` file, ensure this file is included in `.gitignore` to prevent accidentally committing credentials to version control.

**Sources:** [README.md:113]()

### Configuration File Location

```mermaid
graph LR
    Git[".gitignore"]
    CursorConfig[".cursor/mcp.json<br/>(contains read token)"]
    VCS["Version Control"]
    
    Git -->|"should exclude"| CursorConfig
    CursorConfig -.->|"DO NOT COMMIT"| VCS
    
    style CursorConfig fill:#fff
    style Git fill:#fff
```

**Sources:** [README.md:98-113]()

## CLI Argument Parsing

The `--read-token` argument is parsed by the [`__main__.py`]() entry point. The configuration maps to the following execution:

| Cursor Config | Command Executed |
|---------------|------------------|
| `"command": "uvx"` | Launches the `uvx` tool |
| `"args": ["logfire-mcp@latest"]` | Installs/runs the latest version from PyPI |
| `"args": ["--read-token=TOKEN"]` | Passed to `logfire_mcp.__main__.main()` |

The server parses this argument and passes it to the `app_factory()` function in [`logfire_mcp/main.py`](), which creates an `AsyncLogfireQueryClient` instance with the provided token for authentication.

**Sources:** [README.md:100-111](), [Diagram 1 from context], [Diagram 4 from context]

## Troubleshooting

### Common Issues

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| "MCP server not found" | `uv` not installed | Install `uv` per [Installation](#2.1) |
| "Authentication failed" | Invalid read token | Verify token from Logfire settings |
| "Server crashes on start" | Incorrect JSON syntax | Validate `.cursor/mcp.json` syntax |
| "Tools not available" | Configuration not loaded | Restart Cursor after editing config |

### Manual Server Testing

You can manually test the server outside of Cursor to verify your token works:

```bash
uvx logfire-mcp@latest --read-token=YOUR-TOKEN --test
```

The `--test` flag causes the server to run a self-test of its tools and exit. If this succeeds, the configuration should work in Cursor.

**Sources:** [README.md:55-74]()

## Example Cursor Workflow

```mermaid
graph TB
    User["Developer in Cursor"]
    Question["Ask: 'Show recent errors<br/>in app/main.py'"]
    CursorAI["Cursor AI Assistant"]
    
    Tool["find_exceptions_in_file tool"]
    Client["AsyncLogfireQueryClient"]
    API["Logfire /v1/query API"]
    
    Response["Formatted exception list<br/>with trace_id, message,<br/>line numbers"]
    
    User --> Question
    Question --> CursorAI
    CursorAI --> Tool
    
    Tool --> Client
    Client --> API
    API --> Client
    Client --> Tool
    
    Tool --> Response
    Response --> CursorAI
    CursorAI --> User
```

**Sources:** [README.md:199-229](), [Diagram 2 from context]

---

# Page: Claude Desktop Setup

# Claude Desktop Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides step-by-step instructions for configuring the logfire-mcp server with Claude Desktop. Claude Desktop is an MCP-compatible client application that runs the MCP server as a subprocess and communicates over stdio transport.

For setup with other MCP clients, see [Cursor Setup](#3.1), [VS Code Setup](#3.3), or [Other Clients](#3.4). For general installation and authentication requirements, see [Installation](#2.1) and [Authentication and Configuration](#2.2).

## Configuration File Location

Claude Desktop stores MCP server configurations in a JSON file at a platform-specific location:

| Platform | Configuration Path |
|----------|-------------------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

The configuration file may not exist by default and must be created manually.

Sources: [README.md:123-136]()

## Configuration Structure

The Claude Desktop configuration file defines MCP servers in a JSON structure. Each server is identified by a key (e.g., `"logfire"`) and contains transport details and environment variables.

**Title:** Claude Desktop Configuration File Structure

```mermaid
graph TB
    ConfigFile["claude_desktop_config.json"]
    MCPServers["mcpServers object"]
    LogfireServer["logfire server entry"]
    Command["command: array"]
    Args["args: array"]
    Type["type: 'stdio'"]
    Env["env: object"]
    Token["LOGFIRE_READ_TOKEN"]
    
    ConfigFile --> MCPServers
    MCPServers --> LogfireServer
    LogfireServer --> Command
    LogfireServer --> Args
    LogfireServer --> Type
    LogfireServer --> Env
    Env --> Token
    
    Command -.-> UVX["['uvx']"]
    Args -.-> MCPPackage["['logfire-mcp@latest']"]
    Token -.-> ReadToken["YOUR_TOKEN value"]
```

Sources: [README.md:123-136]()

## Minimal Configuration

The minimal configuration required for Claude Desktop to run logfire-mcp:

```json
{
  "mcpServers": {
    "logfire": {
      "command": ["uvx"],
      "args": ["logfire-mcp@latest"],
      "type": "stdio",
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      }
    }
  }
}
```

| Field | Type | Purpose |
|-------|------|---------|
| `mcpServers` | object | Root container for all MCP server definitions |
| `logfire` | object | Server identifier (can be any unique name) |
| `command` | array | Executable command to launch the server (`uvx`) |
| `args` | array | Arguments passed to the command (`logfire-mcp@latest`) |
| `type` | string | Transport protocol (must be `"stdio"`) |
| `env` | object | Environment variables passed to the server process |
| `LOGFIRE_READ_TOKEN` | string | Authentication token for Logfire API access |

Replace `YOUR_TOKEN` with an actual read token obtained from https://logfire.pydantic.dev/-/redirect/latest-project/settings/read-tokens.

Sources: [README.md:123-136]()

## Step-by-Step Setup

**Title:** Claude Desktop Setup Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigFile as "claude_desktop_config.json"
    participant ClaudeDesktop as "Claude Desktop App"
    participant UVX as "uvx command"
    participant MCPServer as "logfire-mcp server"
    participant LogfireAPI as "Logfire API"
    
    User->>User: Obtain LOGFIRE_READ_TOKEN
    User->>ConfigFile: Create/edit configuration file
    User->>ConfigFile: Add logfire server entry
    User->>ClaudeDesktop: Restart Claude Desktop
    ClaudeDesktop->>ConfigFile: Read configuration
    ClaudeDesktop->>UVX: Spawn subprocess: uvx logfire-mcp@latest
    UVX->>UVX: Download/cache logfire-mcp@latest
    UVX->>MCPServer: Launch server with LOGFIRE_READ_TOKEN
    MCPServer->>MCPServer: Initialize AsyncLogfireQueryClient
    MCPServer->>ClaudeDesktop: Establish stdio connection
    ClaudeDesktop->>MCPServer: List available tools
    MCPServer->>ClaudeDesktop: Return tool definitions
    Note over ClaudeDesktop,MCPServer: Server ready for tool invocations
    User->>ClaudeDesktop: Ask question requiring telemetry
    ClaudeDesktop->>MCPServer: Invoke tool (e.g., find_exceptions_in_file)
    MCPServer->>LogfireAPI: Execute query with read token
    LogfireAPI->>MCPServer: Return results
    MCPServer->>ClaudeDesktop: Format and return response
    ClaudeDesktop->>User: Display results in chat
```

Sources: [README.md:123-136]()

### Steps

1. **Obtain a read token** from your Logfire project settings (see [Authentication and Configuration](#2.2))

2. **Locate the configuration file path** for your operating system (see table above)

3. **Create the configuration directory** if it doesn't exist:
   ```bash
   # macOS
   mkdir -p ~/Library/Application\ Support/Claude
   
   # Linux
   mkdir -p ~/.config/Claude
   
   # Windows (PowerShell)
   New-Item -ItemType Directory -Force -Path "$env:APPDATA\Claude"
   ```

4. **Create or edit the configuration file** with the logfire server entry (see Minimal Configuration above)

5. **Save the file** and ensure it contains valid JSON

6. **Restart Claude Desktop** to load the new configuration

7. **Verify the server is running** by checking if MCP tools appear in Claude Desktop's tool list

Sources: [README.md:123-136]()

## Configuration with Base URL

For self-hosted Logfire installations, add the `LOGFIRE_BASE_URL` environment variable:

```json
{
  "mcpServers": {
    "logfire": {
      "command": ["uvx"],
      "args": ["logfire-mcp@latest"],
      "type": "stdio",
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN",
        "LOGFIRE_BASE_URL": "https://logfire.my-company.com"
      }
    }
  }
}
```

The `LOGFIRE_BASE_URL` variable is parsed by the server's CLI entry point at [logfire_mcp/__main__.py:29-30]() and passed to the `app_factory` function.

Sources: [README.md:82-94](), [README.md:123-136]()

## Verification

After restarting Claude Desktop, verify the configuration:

**Title:** Configuration Verification Points

```mermaid
graph TB
    Start["Claude Desktop started"]
    LoadConfig["Load claude_desktop_config.json"]
    ParseJSON["Parse JSON configuration"]
    ValidateFields["Validate required fields"]
    SpawnUVX["Spawn uvx subprocess"]
    DownloadPackage["Download logfire-mcp@latest if needed"]
    LaunchServer["Launch server with env vars"]
    EstablishStdio["Establish stdio transport"]
    RegisterTools["Register 4 tools with FastMCP"]
    ToolsAvailable["Tools available in UI"]
    
    Start --> LoadConfig
    LoadConfig --> ParseJSON
    ParseJSON -->|Valid| ValidateFields
    ParseJSON -->|Invalid| Error1["Error: Invalid JSON"]
    ValidateFields -->|Complete| SpawnUVX
    ValidateFields -->|Missing fields| Error2["Error: Missing required fields"]
    SpawnUVX --> DownloadPackage
    DownloadPackage -->|Success| LaunchServer
    DownloadPackage -->|Fail| Error3["Error: Package not found"]
    LaunchServer --> EstablishStdio
    EstablishStdio -->|Success| RegisterTools
    EstablishStdio -->|Fail| Error4["Error: Server failed to start"]
    RegisterTools --> ToolsAvailable
    
    style ToolsAvailable fill:#e1ffe1
    style Error1 fill:#ffe1e1
    style Error2 fill:#ffe1e1
    style Error3 fill:#ffe1e1
    style Error4 fill:#ffe1e1
```

Sources: [README.md:15-32]()

### Verification Steps

1. **Check tool availability:** Open a conversation in Claude Desktop and verify the following tools are available:
   - `find_exceptions_in_file`
   - `arbitrary_query`
   - `logfire_link`
   - `schema_reference`

2. **Test a simple tool:** Ask Claude to "get the database schema" which should invoke the `schema_reference` tool

3. **Review logs:** Check Claude Desktop's logs for any errors related to the MCP server startup

4. **Verify authentication:** Ask Claude to query recent traces to confirm the read token is valid

Sources: [README.md:15-32]()

## Multiple Server Configurations

Claude Desktop supports multiple MCP servers simultaneously. To add logfire-mcp alongside other servers:

```json
{
  "mcpServers": {
    "logfire": {
      "command": ["uvx"],
      "args": ["logfire-mcp@latest"],
      "type": "stdio",
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      }
    },
    "another-server": {
      "command": ["node"],
      "args": ["/path/to/server.js"],
      "type": "stdio"
    }
  }
}
```

Each server entry must have a unique key within the `mcpServers` object.

Sources: [README.md:123-136]()

## Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Tools not appearing | Configuration not loaded | Restart Claude Desktop after saving config file |
| "Server failed to start" | Invalid JSON syntax | Validate JSON structure with a linter |
| "Authentication failed" | Invalid read token | Verify token from Logfire project settings |
| "Package not found" | `uvx` not installed | Install `uv` (see [Installation](#2.1)) |
| Environment variable not set | Incorrect env field | Check env object contains `LOGFIRE_READ_TOKEN` |
| Self-hosted connection fails | Missing base URL | Add `LOGFIRE_BASE_URL` to env object |

**Title:** Claude Desktop MCP Server Architecture

```mermaid
graph LR
    subgraph "Claude Desktop Process"
        UI["Claude UI"]
        MCPClient["MCP Client Layer"]
        StdioTransport["stdio Transport Handler"]
    end
    
    subgraph "uvx subprocess"
        UVXRunner["uvx runtime"]
        LogfireMCP["logfire-mcp package"]
    end
    
    subgraph "logfire-mcp internals"
        CLIEntry["__main__.py CLI"]
        AppFactory["main.py app_factory"]
        FastMCPApp["FastMCP application"]
        Tools["Registered tools"]
    end
    
    subgraph "External"
        LogfireAPI["Logfire REST APIs"]
    end
    
    UI --> MCPClient
    MCPClient --> StdioTransport
    StdioTransport <-->|JSON-RPC over stdin/stdout| UVXRunner
    UVXRunner --> LogfireMCP
    LogfireMCP --> CLIEntry
    CLIEntry --> AppFactory
    AppFactory --> FastMCPApp
    FastMCPApp --> Tools
    Tools -->|HTTP with LOGFIRE_READ_TOKEN| LogfireAPI
```

Sources: [README.md:123-136]()

### Debug Mode

To enable verbose logging for troubleshooting, Claude Desktop does not provide a built-in debug mode for MCP servers. However, you can test the server manually using:

```bash
uvx logfire-mcp@latest --read-token=YOUR_TOKEN --test
```

This runs the server in test mode, which invokes a subprocess and tests tool invocations as defined in [logfire_mcp/__main__.py:71-94]().

Sources: [README.md:123-136]()

## Platform-Specific Notes

### macOS

The configuration file is stored in the `Application Support` directory, which may be hidden in Finder. Use Terminal to access it or enable hidden files in Finder (Command+Shift+.).

### Windows

The `%APPDATA%` environment variable typically resolves to `C:\Users\YourUsername\AppData\Roaming`. Use File Explorer's address bar or PowerShell to access this directory.

### Linux

The configuration follows the XDG Base Directory Specification, using `~/.config` as the configuration root.

Sources: [README.md:123-136]()

---

# Page: VS Code Setup

# VS Code Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides step-by-step instructions for configuring VS Code to use the logfire-mcp server with GitHub Copilot Chat. After completing this setup, you will be able to ask Copilot questions about your Logfire telemetry data, and it will use the MCP tools to query your traces and metrics.

For configuration instructions for other MCP clients, see [Cursor Setup](#3.1), [Claude Desktop Setup](#3.2), and [Other Clients](#3.4). For general installation and authentication information, see [Installation](#2.1) and [Authentication and Configuration](#2.2).

## Prerequisites

Before configuring VS Code, ensure you have:

1. **VS Code with MCP support enabled** - MCP support is available in VS Code Insiders and requires enabling the feature flag (covered below)
2. **uv installed** - The `uvx` command must be available in your PATH. See [Installation](#2.1)
3. **Logfire read token** - Obtain from your Logfire project settings. See [Authentication and Configuration](#2.2)

## Enabling MCP Support in VS Code

MCP support in VS Code is currently an experimental feature that must be explicitly enabled:

1. Open VS Code Settings (⌘+, on macOS or Ctrl+, on Windows/Linux)
2. Search for "MCP"
3. Enable the setting: **"GitHub Copilot: Enable MCP Support"**

Alternatively, you can enable it by adding to your `settings.json`:

```json
{
  "github.copilot.chat.mcp.enabled": true
}
```

**Note:** MCP support is currently only available in VS Code Insiders builds. You may need to install VS Code Insiders if you're using the stable release.

Sources: [README.md:158-177]()

## Configuration File Structure

VS Code reads MCP server configurations from a `.vscode/mcp.json` file in your project's root directory. This file defines which MCP servers should be available to Copilot Chat.

### Basic Configuration

Create `.vscode/mcp.json` in your project root:

```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      }
    }
  }
}
```

### Configuration Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `type` | string | Yes | Transport protocol, must be `"stdio"` for logfire-mcp |
| `command` | string | Yes | Executable to run, typically `"uvx"` or absolute path `/path/to/uvx` |
| `args` | array | Yes | Command arguments, must include `"logfire-mcp@latest"` |
| `env` | object | Yes | Environment variables, must include `LOGFIRE_READ_TOKEN` |

### Configuration with Base URL

For self-hosted Logfire instances, add the `LOGFIRE_BASE_URL` environment variable:

```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN",
        "LOGFIRE_BASE_URL": "https://logfire.my-company.com"
      }
    }
  }
}
```

### Using Absolute Path to uvx

If `uvx` is not in your PATH or you want to specify an exact location:

```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "/Users/username/.local/bin/uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      }
    }
  }
}
```

To find the absolute path to `uvx`, run: `which uvx` (macOS/Linux) or `where uvx` (Windows).

Sources: [README.md:158-177]()

## VS Code MCP Integration Architecture

```mermaid
graph TB
    subgraph "VS Code Environment"
        USER["User typing in Copilot Chat"]
        COPILOT["GitHub Copilot Chat Extension"]
        MCP_CLIENT["MCP Client<br/>(embedded in VS Code)"]
        CONFIG[".vscode/mcp.json"]
    end
    
    subgraph "Process Spawning"
        UVX["uvx command"]
        PROCESS["Spawned Server Process"]
    end
    
    subgraph "logfire-mcp Server"
        CLI["__main__.py CLI Entry"]
        FACTORY["app_factory"]
        FASTMCP["FastMCP Application"]
        TOOLS["MCP Tools<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"]
    end
    
    subgraph "stdio Transport"
        STDIN["stdin pipe"]
        STDOUT["stdout pipe"]
    end
    
    subgraph "Logfire Backend"
        CLIENT["AsyncLogfireQueryClient"]
        APIS["Logfire REST APIs"]
    end
    
    USER -->|asks question| COPILOT
    COPILOT -->|determines tool needed| MCP_CLIENT
    MCP_CLIENT -->|reads configuration| CONFIG
    CONFIG -->|specifies command + env| UVX
    MCP_CLIENT -->|spawns once per session| UVX
    UVX -->|executes| PROCESS
    PROCESS -->|runs| CLI
    CLI -->|initializes| FACTORY
    FACTORY -->|creates| FASTMCP
    FASTMCP -->|registers| TOOLS
    
    MCP_CLIENT <-->|JSON-RPC over stdio| STDIN
    STDIN --> FASTMCP
    FASTMCP --> STDOUT
    STDOUT <-->|JSON-RPC responses| MCP_CLIENT
    
    TOOLS -->|authenticated requests| CLIENT
    CLIENT -->|HTTP with read token| APIS
    
    MCP_CLIENT -->|returns results| COPILOT
    COPILOT -->|displays answer| USER
```

**VS Code MCP Integration Architecture**: This diagram shows how VS Code's Copilot Chat extension spawns the logfire-mcp server based on `.vscode/mcp.json` configuration. The MCP client embedded in VS Code reads the configuration file to determine the `uvx` command and environment variables, spawns the server process once per session, and communicates via stdio pipes using JSON-RPC. The server initializes through `__main__.py`, which calls `app_factory` to create the FastMCP application with registered tools. These tools use `AsyncLogfireQueryClient` to query Logfire APIs.

Sources: [README.md:158-177](), Architecture diagrams (Diagram 1, Diagram 4)

## Configuration Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Copilot as "Copilot Chat"
    participant MCP as "MCP Client"
    participant Config as ".vscode/mcp.json"
    participant Shell as "Shell Process"
    participant Server as "logfire-mcp Server"
    
    User->>VSCode: Opens workspace
    VSCode->>MCP: Initialize MCP support
    MCP->>Config: Read server configurations
    Config-->>MCP: Return server definitions
    
    Note over MCP: Server not started yet
    
    User->>Copilot: Asks question about Logfire data
    Copilot->>MCP: Needs to invoke MCP tool
    
    alt Server not running
        MCP->>Config: Get "logfire" server config
        Config-->>MCP: command: "uvx"<br/>args: ["logfire-mcp@latest"]<br/>env: {"LOGFIRE_READ_TOKEN": "..."}
        MCP->>Shell: spawn("uvx", ["logfire-mcp@latest"], env)
        Shell->>Server: uvx logfire-mcp@latest
        Server->>Server: __main__.py parses args
        Server->>Server: app_factory(token, base_url)
        Server->>Server: FastMCP.run(transport="stdio")
        Server-->>MCP: Server ready on stdio
    end
    
    MCP->>Server: JSON-RPC tool invocation
    Server->>Server: Execute tool logic
    Server-->>MCP: Tool result
    MCP-->>Copilot: Formatted response
    Copilot-->>User: Display answer with citations
```

**Configuration Loading Sequence**: This diagram shows the initialization flow from VS Code startup to tool invocation. VS Code reads `.vscode/mcp.json` during initialization but only spawns the server when Copilot needs to invoke a tool. The MCP client extracts the `command`, `args`, and `env` from the configuration, spawns a subprocess using these values, and the server initializes through `__main__.py` which calls `app_factory` to create the FastMCP application listening on stdio.

Sources: [README.md:158-177](), [logfire_mcp/__main__.py](), [logfire_mcp/main.py](), Architecture diagrams (Diagram 4)

## Environment Variable Configuration

The `env` object in `.vscode/mcp.json` defines environment variables passed to the server process. These are the same environment variables that can be set when running the server manually (see [Authentication and Configuration](#2.2)).

### Required Environment Variables

| Variable | Example | Purpose |
|----------|---------|---------|
| `LOGFIRE_READ_TOKEN` | `pylf_v1_us_...` | Authenticates requests to Logfire APIs (required) |

### Optional Environment Variables

| Variable | Example | Purpose |
|----------|---------|---------|
| `LOGFIRE_BASE_URL` | `https://logfire.my-company.com` | Override default Logfire API endpoint for self-hosted instances |

**Note:** Environment variables in `.vscode/mcp.json` take precedence over `.env` files. The server's working directory is set by VS Code, so `.env` files in your project root may not be loaded.

Sources: [README.md:82-94](), [logfire_mcp/__main__.py]()

## Server Configuration Mapping

```mermaid
graph LR
    subgraph ".vscode/mcp.json"
        JSON_TYPE["type: stdio"]
        JSON_CMD["command: uvx"]
        JSON_ARGS["args: [logfire-mcp@latest]"]
        JSON_ENV["env.LOGFIRE_READ_TOKEN"]
        JSON_BASE["env.LOGFIRE_BASE_URL"]
    end
    
    subgraph "MCP Client Execution"
        SPAWN["subprocess.spawn()"]
        STDIO["stdio pipes"]
    end
    
    subgraph "__main__.py"
        CLI_MAIN["main() function"]
        ARG_PARSER["parse_args()"]
        TOKEN_RESOLUTION["read_token resolution"]
        BASE_RESOLUTION["base_url resolution"]
    end
    
    subgraph "app_factory"
        FACTORY["app_factory(token, base_url)"]
        CLIENT_INIT["AsyncLogfireQueryClient(token, ...)"]
    end
    
    JSON_TYPE -->|determines transport| STDIO
    JSON_CMD -->|executable name| SPAWN
    JSON_ARGS -->|command arguments| SPAWN
    JSON_ENV -->|environment variable| TOKEN_RESOLUTION
    JSON_BASE -->|environment variable| BASE_RESOLUTION
    
    SPAWN -->|executes| CLI_MAIN
    STDIO -->|connected to| CLI_MAIN
    
    CLI_MAIN -->|parses| ARG_PARSER
    ARG_PARSER -->|resolves| TOKEN_RESOLUTION
    ARG_PARSER -->|resolves| BASE_RESOLUTION
    
    TOKEN_RESOLUTION -->|passed to| FACTORY
    BASE_RESOLUTION -->|passed to| FACTORY
    FACTORY -->|initializes| CLIENT_INIT
```

**Server Configuration Mapping**: This diagram shows how the JSON configuration in `.vscode/mcp.json` maps to server initialization. The `type` field determines stdio transport, `command` and `args` are used for process spawning, and `env` variables are resolved by `__main__.py` through environment variable lookup. The `main()` function in `__main__.py` uses `parse_args()` to resolve `LOGFIRE_READ_TOKEN` and `LOGFIRE_BASE_URL`, which are then passed to `app_factory` to initialize the `AsyncLogfireQueryClient`.

Sources: [README.md:158-177](), [logfire_mcp/__main__.py](), [logfire_mcp/main.py]()

## Verifying the Setup

After creating `.vscode/mcp.json`, verify the configuration:

1. **Restart VS Code** - Configuration files are read during initialization
2. **Open Copilot Chat** - Click the chat icon or use keyboard shortcut
3. **Check MCP server status** - Look for "logfire" in the list of available context sources (if visible in UI)
4. **Test with a query** - Ask: "What are the available tools in the logfire MCP server?"

If configured correctly, Copilot should be able to invoke logfire-mcp tools. Try asking:
- "Show me recent exceptions in my Logfire traces"
- "Get the Logfire database schema"
- "Query my Logfire traces for errors in the last hour"

See [Available Tools](#5) for full documentation of the four MCP tools exposed by the server.

Sources: [README.md:15-32]()

## Troubleshooting

### Server Not Starting

**Symptom**: Copilot doesn't respond to Logfire-related questions or reports server errors.

**Possible causes**:
1. **uvx not in PATH** - VS Code cannot find the `uvx` command
   - Solution: Use absolute path in `command` field: `"/path/to/uvx"`
   - Find path with: `which uvx` (macOS/Linux) or `where uvx` (Windows)

2. **Invalid read token** - The `LOGFIRE_READ_TOKEN` is missing or incorrect
   - Solution: Verify token format starts with `pylf_v1_`
   - Create new token at: https://logfire.pydantic.dev/-/redirect/latest-project/settings/read-tokens

3. **MCP support not enabled** - Feature flag not set in VS Code
   - Solution: Enable "GitHub Copilot: Enable MCP Support" in settings

4. **Wrong VS Code version** - Using stable release instead of Insiders
   - Solution: Install VS Code Insiders which has MCP support

### Configuration Not Loading

**Symptom**: Changes to `.vscode/mcp.json` don't take effect.

**Solution**: Restart VS Code. Configuration files are read during initialization and not reloaded dynamically.

### Permission Denied Errors

**Symptom**: Server fails to start with permission errors.

**Possible causes**:
1. **uvx not executable** - The `uvx` binary doesn't have execute permissions
   - Solution: Run `chmod +x /path/to/uvx`

2. **Working directory access** - VS Code doesn't have access to workspace directory
   - Solution: Check VS Code workspace permissions

### Server Crashes or Timeouts

**Symptom**: Server starts but crashes during tool invocation.

**Possible causes**:
1. **Network issues** - Cannot reach Logfire APIs
   - Solution: Check `LOGFIRE_BASE_URL` if using self-hosted instance
   - Verify network connectivity to Logfire

2. **Invalid SQL query** - Using `arbitrary_query` with malformed SQL
   - Solution: Verify SQL syntax against DataFusion schema (see [schema_reference](#5.4))

3. **Token permissions** - Read token doesn't have necessary permissions
   - Solution: Create new read token with appropriate project access

Sources: [README.md:158-177](), [logfire_mcp/__main__.py]()

## Multiple Project Configurations

Each workspace can have its own `.vscode/mcp.json` with different read tokens:

```
workspace-1/
  .vscode/
    mcp.json         # Token for project-1
  
workspace-2/
  .vscode/
    mcp.json         # Token for project-2
```

When you open a workspace, VS Code reads that workspace's `.vscode/mcp.json`. This allows different projects to access different Logfire projects without reconfiguration.

**Note**: Read tokens are project-specific in Logfire. Each workspace should use a read token from the corresponding Logfire project.

Sources: [README.md:45-51]()

## Using with VS Code Remote Development

When using VS Code Remote Development (SSH, Containers, WSL), the `.vscode/mcp.json` file should be in the remote workspace root, and `uvx` must be installed in the remote environment.

For Remote-SSH:
1. Install `uv` on the remote host
2. Create `.vscode/mcp.json` in the remote workspace
3. Restart the remote VS Code connection

For Dev Containers:
1. Add `uv` installation to your Dockerfile or `devcontainer.json`
2. Include `.vscode/mcp.json` in your container workspace
3. Rebuild the container

Sources: [README.md:36-42]()

## Configuration Examples

### Minimal Configuration
```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "pylf_v1_us_..."
      }
    }
  }
}
```

### Self-Hosted Logfire
```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "pylf_v1_...",
        "LOGFIRE_BASE_URL": "https://logfire.internal.company.com"
      }
    }
  }
}
```

### Absolute Path with Logging
```json
{
  "servers": {
    "logfire": {
      "type": "stdio",
      "command": "/Users/username/.cargo/bin/uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "pylf_v1_us_...",
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

Sources: [README.md:158-177]()

## Next Steps

After configuring VS Code:

1. **Explore the tools** - See [Available Tools](#5) for detailed documentation of each MCP tool
2. **Learn the architecture** - See [Architecture](#4) to understand how the server works internally
3. **Try example queries** - The README contains example interactions showing how to query your telemetry data

For other MCP clients, see [Cursor Setup](#3.1), [Claude Desktop Setup](#3.2), and [Other Clients](#3.4).

Sources: [README.md:158-177](), [README.md:199-263]()

---

# Page: Other Clients (Cline, Zed)

# Other Clients (Cline, Zed)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zed/settings.json](.zed/settings.json)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides configuration instructions for integrating logfire-mcp with Cline and Zed editors. Both clients support the Model Context Protocol and can invoke the logfire-mcp server to query telemetry data from Pydantic Logfire.

For configuration instructions for other MCP clients, see:
- Cursor IDE: [3.1](#3.1)
- Claude Desktop: [3.2](#3.2)
- VS Code: [3.3](#3.3)

For general setup prerequisites (installing `uv` and obtaining a read token), see [2.1](#2.1) and [2.2](#2.2).

## Configuration Overview

Both Cline and Zed use JSON configuration files to define MCP servers. The key differences between them are:

| Aspect | Cline | Zed |
|--------|-------|-----|
| Configuration File | `cline_mcp_settings.json` | `.zed/settings.json` |
| Root Key | `mcpServers` | `context_servers` |
| Server Source | Implicit | Requires `"source": "custom"` |
| Enable Flag | `"disabled": false` | `"enabled": true` |
| Additional Fields | `"autoApprove": []` | None required |

Both clients execute the server using `uvx logfire-mcp@latest` and pass the `LOGFIRE_READ_TOKEN` via environment variables.

Sources: [README.md:138-197]()

## Cline Configuration

### Configuration File Location

Cline reads MCP server configuration from `cline_mcp_settings.json` in the IDE's settings directory. The exact location depends on your operating system and Cline installation.

### Configuration Structure

Create or modify `cline_mcp_settings.json` with the following structure:

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

**Configuration Fields:**

- `command`: Specifies `uvx` as the package runner
- `args`: Array containing `"logfire-mcp@latest"` to run the latest version
- `env`: Object containing environment variables, specifically `LOGFIRE_READ_TOKEN`
- `disabled`: Boolean flag; set to `false` to enable the server
- `autoApprove`: Array of tools to automatically approve without user confirmation (leave empty for manual approval)

### Self-Hosted Logfire

If using a self-hosted Logfire instance, add `LOGFIRE_BASE_URL` to the `env` object:

```json
{
  "mcpServers": {
    "logfire": {
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN",
        "LOGFIRE_BASE_URL": "https://logfire.my-company.com"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Sources: [README.md:138-156]()

## Zed Configuration

### Configuration File Location

Zed reads MCP server configuration from `.zed/settings.json` in the project's root directory. This project-level configuration allows different projects to use different MCP servers.

### Configuration Structure

Create a `.zed/settings.json` file in your project root:

```json
{
  "context_servers": {
    "logfire": {
      "source": "custom",
      "command": "uvx",
      "args": ["logfire-mcp@latest"],
      "env": {
        "LOGFIRE_READ_TOKEN": "YOUR_TOKEN"
      },
      "enabled": true
    }
  }
}
```

**Configuration Fields:**

- `source`: Must be set to `"custom"` for user-defined servers
- `command`: Specifies `uvx` as the package runner
- `args`: Array containing `"logfire-mcp@latest"` to run the latest version
- `env`: Object containing environment variables, specifically `LOGFIRE_READ_TOKEN`
- `enabled`: Boolean flag; set to `true` to activate the server

### Development Configuration

For local development, the repository includes a development-specific Zed configuration at [.zed/settings.json:1-11]() that uses `uv run logfire-mcp` instead of `uvx logfire-mcp@latest`. This configuration runs the local codebase version instead of the published package:

```json
{
  "context_servers": {
    "logfire": {
      "source": "custom",
      "command": "uv",
      "args": ["run", "logfire-mcp"],
      "enabled": true
    }
  }
}
```

Note that this development configuration omits the `env` object, relying instead on environment variables set in the shell or a `.env` file.

Sources: [README.md:179-197](), [.zed/settings.json:1-11]()

## Configuration Initialization Flow

### Cline and Zed Server Initialization

```mermaid
sequenceDiagram
    participant User
    participant Client as "Cline/Zed Client"
    participant Config as "Configuration File"
    participant Shell as "Shell Environment"
    participant UVX as "uvx"
    participant CLI as "__main__.py"
    participant App as "app_factory"

    User->>Client: "Open editor with project"
    Client->>Config: "Read configuration JSON"
    Config-->>Client: "mcpServers/context_servers object"
    
    Client->>Client: "Parse 'logfire' server config"
    Client->>Client: "Check enabled/disabled flag"
    
    alt Server Enabled
        Client->>Shell: "Prepare environment with LOGFIRE_READ_TOKEN"
        Client->>UVX: "Execute: uvx logfire-mcp@latest"
        
        UVX->>UVX: "Fetch/install package from PyPI"
        UVX->>CLI: "Invoke __main__.py entry point"
        
        CLI->>CLI: "Parse --read-token from env/args"
        CLI->>CLI: "Parse --base-url from env/args"
        CLI->>App: "app_factory(token, base_url)"
        
        App-->>CLI: "Return FastMCP app"
        CLI->>Client: "Start stdio server"
        
        Note over Client,CLI: "Server running, awaiting tool invocations"
    else Server Disabled
        Client->>Client: "Skip server initialization"
    end
```

This sequence diagram shows how both Cline and Zed initialize the logfire-mcp server. The main differences occur in configuration parsing (step 2-4), where each client uses its own JSON structure.

Sources: [README.md:138-197](), [.zed/settings.json:1-11]()

## Configuration File Structure Comparison

### JSON Configuration Schema Mapping

```mermaid
graph TB
    subgraph "Cline Configuration"
        CLINE_ROOT["cline_mcp_settings.json"]
        CLINE_SERVERS["mcpServers"]
        CLINE_LOGFIRE["logfire"]
        CLINE_COMMAND["command: uvx"]
        CLINE_ARGS["args: [logfire-mcp@latest]"]
        CLINE_ENV["env.LOGFIRE_READ_TOKEN"]
        CLINE_DISABLED["disabled: false"]
        CLINE_AUTO["autoApprove: []"]
    end
    
    subgraph "Zed Configuration"
        ZED_ROOT[".zed/settings.json"]
        ZED_SERVERS["context_servers"]
        ZED_LOGFIRE["logfire"]
        ZED_SOURCE["source: custom"]
        ZED_COMMAND["command: uvx"]
        ZED_ARGS["args: [logfire-mcp@latest]"]
        ZED_ENV["env.LOGFIRE_READ_TOKEN"]
        ZED_ENABLED["enabled: true"]
    end
    
    subgraph "Common Runtime"
        UVX_EXEC["uvx execution"]
        PKG_SPEC["logfire-mcp@latest"]
        ENTRY["__main__.py"]
        TOKEN["LOGFIRE_READ_TOKEN"]
    end
    
    CLINE_ROOT --> CLINE_SERVERS
    CLINE_SERVERS --> CLINE_LOGFIRE
    CLINE_LOGFIRE --> CLINE_COMMAND
    CLINE_LOGFIRE --> CLINE_ARGS
    CLINE_LOGFIRE --> CLINE_ENV
    CLINE_LOGFIRE --> CLINE_DISABLED
    CLINE_LOGFIRE --> CLINE_AUTO
    
    ZED_ROOT --> ZED_SERVERS
    ZED_SERVERS --> ZED_LOGFIRE
    ZED_LOGFIRE --> ZED_SOURCE
    ZED_LOGFIRE --> ZED_COMMAND
    ZED_LOGFIRE --> ZED_ARGS
    ZED_LOGFIRE --> ZED_ENV
    ZED_LOGFIRE --> ZED_ENABLED
    
    CLINE_COMMAND --> UVX_EXEC
    CLINE_ARGS --> PKG_SPEC
    CLINE_ENV --> TOKEN
    
    ZED_COMMAND --> UVX_EXEC
    ZED_ARGS --> PKG_SPEC
    ZED_ENV --> TOKEN
    
    UVX_EXEC --> PKG_SPEC
    PKG_SPEC --> ENTRY
    TOKEN --> ENTRY
```

This diagram maps the configuration structure for both clients to their common runtime components. Despite different JSON schemas, both configurations result in the same `uvx` invocation with the same package specification and environment variables.

Sources: [README.md:138-197]()

## Configuration Validation

### Required Configuration Elements

Both Cline and Zed require these elements for successful server initialization:

| Element | Purpose | Validation |
|---------|---------|------------|
| `command` | Package runner executable | Must be `uvx` (or absolute path to `uvx`) |
| `args` | Package specification | Must include `logfire-mcp@latest` or version pin |
| `env.LOGFIRE_READ_TOKEN` | Authentication credential | Must be valid project read token |
| Enable flag | Server activation | `disabled: false` (Cline) or `enabled: true` (Zed) |

### Optional Configuration Elements

| Element | Purpose | Default Behavior |
|---------|---------|------------------|
| `env.LOGFIRE_BASE_URL` | Self-hosted instance URL | Uses `https://logfire.pydantic.dev` |
| `autoApprove` (Cline only) | Auto-approved tool list | Empty array (manual approval) |

Sources: [README.md:138-197]()

## Troubleshooting

### Common Configuration Issues

**Server Not Starting:**
- Verify `uvx` is available in PATH by running `uvx --version`
- Check that the enable flag is correctly set (`disabled: false` for Cline, `enabled: true` for Zed)
- Ensure the configuration file is in the correct location
- Verify JSON syntax is valid (no trailing commas, proper quotes)

**Authentication Failures:**
- Confirm `LOGFIRE_READ_TOKEN` is set in the `env` object
- Verify the token is valid at [Logfire project settings](https://logfire.pydantic.dev/-/redirect/latest-project/settings/read-tokens)
- Ensure the token matches the project you want to query

**Self-Hosted Connection Issues:**
- Verify `LOGFIRE_BASE_URL` is correctly set in the `env` object
- Ensure the base URL is accessible from the client machine
- Check that the base URL does not have a trailing slash

### Client-Specific Considerations

**Cline:**
- The `autoApprove` array can be populated with tool names (`find_exceptions_in_file`, `arbitrary_query`, `logfire_link`, `schema_reference`) to skip approval prompts
- The server name `"logfire"` must match the key used in `mcpServers`

**Zed:**
- The `source` field must be `"custom"` for user-defined servers
- Configuration is project-specific; each project needs its own `.zed/settings.json`
- The development configuration at [.zed/settings.json:1-11]() shows how to use a local version during development

Sources: [README.md:138-197](), [.zed/settings.json:1-11]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/__main__.py](logfire_mcp/__main__.py)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This page provides a deep dive into the internal architecture of the logfire-mcp server, including its component structure, the FastMCP integration, and how data flows through the system. For details about individual tools and their implementations, see [Available Tools](#5). For information about setting up development environments and contributing, see [Development Guide](#6).

## Overview

The logfire-mcp server is built as a Model Context Protocol (MCP) server that exposes Pydantic Logfire telemetry data to Large Language Models through a set of tools. The architecture follows a three-layer design:

1. **Transport Layer** - Handles stdio-based communication with MCP clients
2. **Application Layer** - FastMCP application with lifespan-managed state and tool registration
3. **Integration Layer** - AsyncLogfireQueryClient that interfaces with Logfire REST APIs

The server operates in two modes: **server mode** (the primary operation mode that serves MCP requests) and **test mode** (a self-testing mode that validates functionality).

## System Components

### Component Diagram

```mermaid
graph TB
    subgraph CLI["CLI Entry Point (__main__.py)"]
        main["main()"]
        get_read_token["get_read_token()"]
        test["test()"]
    end
    
    subgraph Factory["Application Factory (main.py)"]
        app_factory["app_factory()"]
        lifespan["lifespan() context manager"]
        MCPState["MCPState dataclass"]
    end
    
    subgraph FastMCP["FastMCP Framework"]
        FastMCPApp["FastMCP instance"]
        tool_decorator["@mcp.tool() decorator"]
    end
    
    subgraph Tools["Tool Functions (main.py)"]
        find_exceptions["find_exceptions_in_file()"]
        arbitrary_query["arbitrary_query()"]
        logfire_link["logfire_link()"]
        schema_reference["schema_reference()"]
    end
    
    subgraph State["Server State"]
        AsyncLogfireQueryClient["AsyncLogfireQueryClient"]
        httpx_client["HTTPX async client"]
    end
    
    subgraph External["Logfire Platform"]
        read_token_info["/v1/read-token-info"]
        schemas["/v1/schemas"]
        query_json_rows["/query endpoints"]
    end
    
    main --> get_read_token
    main --> test
    main --> app_factory
    
    app_factory --> lifespan
    app_factory --> FastMCPApp
    app_factory --> tool_decorator
    
    lifespan --> MCPState
    MCPState --> AsyncLogfireQueryClient
    
    tool_decorator --> find_exceptions
    tool_decorator --> arbitrary_query
    tool_decorator --> logfire_link
    tool_decorator --> schema_reference
    
    find_exceptions --> AsyncLogfireQueryClient
    arbitrary_query --> AsyncLogfireQueryClient
    logfire_link --> AsyncLogfireQueryClient
    schema_reference --> AsyncLogfireQueryClient
    
    AsyncLogfireQueryClient --> httpx_client
    httpx_client --> read_token_info
    httpx_client --> schemas
    httpx_client --> query_json_rows
```

**Sources:** [logfire_mcp/__main__.py:1-102](), [logfire_mcp/main.py:1-173]()

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `main()` | [logfire_mcp/__main__.py:13-52]() | CLI entry point, parses arguments and launches server or test mode |
| `app_factory()` | [logfire_mcp/main.py:150-164]() | Creates and configures the FastMCP application instance |
| `lifespan()` | [logfire_mcp/main.py:152-156]() | Async context manager for server lifecycle management |
| `MCPState` | [logfire_mcp/main.py:14-16]() | Dataclass holding server state, specifically the AsyncLogfireQueryClient |
| Tool functions | [logfire_mcp/main.py:35-148]() | Four async functions implementing the MCP tools |
| `AsyncLogfireQueryClient` | External (logfire library) | Client for querying Logfire APIs, injected via context |

**Sources:** [logfire_mcp/__main__.py:1-102](), [logfire_mcp/main.py:1-173]()

## Application Lifecycle

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant main as "main()"
    participant argparse as "argparse.ArgumentParser"
    participant get_read_token as "get_read_token()"
    participant app_factory as "app_factory()"
    participant lifespan as "lifespan()"
    participant MCPState as "MCPState"
    participant FastMCP as "FastMCP"
    participant AsyncLogfireQueryClient as "AsyncLogfireQueryClient"
    
    User->>main: "uvx logfire-mcp --read-token=TOKEN"
    main->>argparse: "parse_args()"
    argparse-->>main: "args"
    main->>get_read_token: "get_read_token(args)"
    
    alt Token from CLI arg
        get_read_token-->>main: "(token, 'CLI argument')"
    else Token from env var
        get_read_token-->>main: "(token, 'environment variable')"
    else Token from .env file
        get_read_token-->>main: "(token, 'dotenv file')"
    end
    
    alt Test mode
        main->>main: "asyncio.run(test())"
    else Server mode
        main->>app_factory: "app_factory(token, base_url)"
        app_factory->>lifespan: "Define async context manager"
        app_factory->>FastMCP: "FastMCP('Logfire', lifespan=lifespan)"
        FastMCP-->>app_factory: "mcp instance"
        app_factory->>app_factory: "mcp.tool()(find_exceptions_in_file)"
        app_factory->>app_factory: "mcp.tool()(arbitrary_query)"
        app_factory->>app_factory: "mcp.tool()(logfire_link)"
        app_factory->>app_factory: "mcp.tool()(schema_reference)"
        app_factory-->>main: "mcp"
        main->>FastMCP: "app.run(transport='stdio')"
        
        Note over FastMCP,lifespan: Server starts, lifespan begins
        
        lifespan->>AsyncLogfireQueryClient: "AsyncLogfireQueryClient(token, headers, base_url)"
        AsyncLogfireQueryClient-->>lifespan: "client"
        lifespan->>MCPState: "MCPState(logfire_client=client)"
        MCPState-->>lifespan: "state"
        lifespan-->>FastMCP: "yield state"
        
        Note over FastMCP: Server accepts stdio connections
    end
```

**Sources:** [logfire_mcp/__main__.py:13-52](), [logfire_mcp/main.py:150-164]()

### Configuration Resolution

The server resolves configuration from three sources in priority order:

1. **CLI arguments** (`--read-token`, `--base-url`)
2. **Environment variables** (`LOGFIRE_READ_TOKEN`, `LOGFIRE_BASE_URL`)
3. **Dotenv file** (`.env` in working directory)

The `get_read_token()` function implements this resolution strategy:

```python
# Priority: CLI arg > env var > dotenv file
if args.read_token:
    return args.read_token, 'CLI argument'
elif token := os.getenv('LOGFIRE_READ_TOKEN'):
    return token, 'environment variable'
else:
    return dotenv_values(dotenv_path=find_dotenv(usecwd=True)).get('LOGFIRE_READ_TOKEN'), 'dotenv file'
```

**Sources:** [logfire_mcp/__main__.py:91-98]()

## FastMCP Integration

### Application Factory Pattern

The `app_factory()` function creates a configured FastMCP instance with all tools registered. This factory pattern separates configuration from instantiation and enables testing:

```mermaid
graph LR
    subgraph Input["Input Parameters"]
        token["logfire_read_token: str"]
        base_url["logfire_base_url: str | None"]
    end
    
    subgraph Factory["app_factory()"]
        define_lifespan["Define lifespan<br/>context manager"]
        create_fastmcp["Create FastMCP<br/>instance"]
        register_tools["Register 4 tools<br/>via decorators"]
    end
    
    subgraph Output["FastMCP Application"]
        fastmcp_instance["FastMCP('Logfire')"]
        tools["Registered tools:<br/>- find_exceptions_in_file<br/>- arbitrary_query<br/>- logfire_link<br/>- schema_reference"]
        lifespan_ctx["Lifespan context<br/>manages AsyncLogfireQueryClient"]
    end
    
    token --> Factory
    base_url --> Factory
    
    define_lifespan --> lifespan_ctx
    create_fastmcp --> fastmcp_instance
    register_tools --> tools
    
    lifespan_ctx --> fastmcp_instance
    tools --> fastmcp_instance
```

**Sources:** [logfire_mcp/main.py:150-164]()

### Lifespan Management

The lifespan context manager pattern ensures proper resource management for the `AsyncLogfireQueryClient`:

| Lifecycle Phase | Action |
|----------------|--------|
| **Startup** | Create `AsyncLogfireQueryClient` with authentication headers |
| **Active** | Yield `MCPState` instance containing the client for tool access |
| **Shutdown** | Automatically close the client via async context manager |

The lifespan function is implemented as an async context manager at [logfire_mcp/main.py:152-156]():

```python
@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[MCPState]:
    headers = {'User-Agent': f'logfire-mcp/{__version__}'}
    async with AsyncLogfireQueryClient(logfire_read_token, headers=headers, base_url=logfire_base_url) as client:
        yield MCPState(logfire_client=client)
```

**Sources:** [logfire_mcp/main.py:151-157]()

## Tool Architecture

### Tool Registration and Context Injection

All tools follow a consistent pattern for accessing server state through FastMCP's context injection:

```mermaid
graph TB
    subgraph Registration["Tool Registration Phase"]
        app_factory_fn["app_factory()"]
        mcp_instance["FastMCP instance"]
        tool_decorator["mcp.tool() decorator"]
        tool_functions["Tool functions:<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"]
    end
    
    subgraph Runtime["Tool Execution Phase"]
        mcp_client["MCP Client<br/>(Cursor/Claude/etc)"]
        fastmcp_runtime["FastMCP runtime"]
        context["Context[ServerSession, MCPState]"]
        tool_impl["Tool implementation"]
        logfire_client["ctx.request_context<br/>.lifespan_context<br/>.logfire_client"]
    end
    
    subgraph API["Logfire API Calls"]
        query_json_rows["query_json_rows()"]
        http_get["client.get()"]
        api_endpoints["Logfire REST endpoints"]
    end
    
    app_factory_fn --> mcp_instance
    mcp_instance --> tool_decorator
    tool_decorator --> tool_functions
    
    mcp_client --> fastmcp_runtime
    fastmcp_runtime --> context
    context --> tool_impl
    tool_impl --> logfire_client
    
    logfire_client --> query_json_rows
    logfire_client --> http_get
    query_json_rows --> api_endpoints
    http_get --> api_endpoints
```

**Sources:** [logfire_mcp/main.py:35-148](), [logfire_mcp/main.py:158-162]()

### Context Access Pattern

Each tool receives a `Context[ServerSession, MCPState]` parameter that provides access to the shared `AsyncLogfireQueryClient`:

```python
async def find_exceptions_in_file(
    ctx: Context[ServerSession, MCPState],
    filepath: str,
    age: Age,
) -> list[Any]:
    # Access client from context
    logfire_client = ctx.request_context.lifespan_context.logfire_client
    # Use client to query
    result = await logfire_client.query_json_rows(...)
```

This pattern is used consistently across all four tools at:
- [logfire_mcp/main.py:41]() - `find_exceptions_in_file`
- [logfire_mcp/main.py:71]() - `arbitrary_query`
- [logfire_mcp/main.py:102]() - `schema_reference`
- [logfire_mcp/main.py:138]() - `logfire_link`

**Sources:** [logfire_mcp/main.py:35-148]()

## Data Flow Architecture

### Query Execution Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM in<br/>MCP Client"
    participant FastMCP as "FastMCP<br/>Runtime"
    participant Tool as "Tool Function"
    participant Client as "AsyncLogfire<br/>QueryClient"
    participant API as "Logfire<br/>REST API"
    participant DataFusion as "DataFusion<br/>SQL Engine"
    
    LLM->>FastMCP: "Tool invocation<br/>(e.g., find_exceptions_in_file)"
    FastMCP->>FastMCP: "Inject Context[ServerSession, MCPState]"
    FastMCP->>Tool: "call tool(ctx, filepath, age)"
    
    Tool->>Tool: "Extract logfire_client from ctx"
    Tool->>Tool: "Calculate min_timestamp<br/>from age parameter"
    
    alt Query tool (find_exceptions / arbitrary_query)
        Tool->>Client: "query_json_rows(sql, min_timestamp)"
        Client->>API: "POST /query endpoint<br/>with SQL and timestamp"
        API->>DataFusion: "Execute SQL query"
        DataFusion-->>API: "Result rows"
        API-->>Client: "JSON response with rows"
        Client-->>Tool: "result['rows']"
    else Schema tool
        Tool->>Client: "client.get('/v1/schemas')"
        Client->>API: "GET /v1/schemas"
        API-->>Client: "Schema JSON"
        Client-->>Tool: "response.json()"
        Tool->>Tool: "schema_to_sql() conversion"
    else Link tool
        Tool->>Client: "client.get('/v1/read-token-info')"
        Client->>API: "GET /v1/read-token-info"
        API-->>Client: "Token info JSON"
        Client-->>Tool: "ReadTokenInfo"
        Tool->>Tool: "Construct URL from<br/>org/project names"
    end
    
    Tool-->>FastMCP: "Return result"
    FastMCP-->>LLM: "TextContent response"
```

**Sources:** [logfire_mcp/main.py:35-148]()

### API Endpoint Mapping

| Tool | API Endpoint | Method | Response Type |
|------|-------------|--------|---------------|
| `find_exceptions_in_file` | `/query` | POST | JSON rows from DataFusion |
| `arbitrary_query` | `/query` | POST | JSON rows from DataFusion |
| `schema_reference` | `/v1/schemas` | GET | Schema metadata JSON |
| `logfire_link` | `/v1/read-token-info` | GET | Token info JSON |

The `AsyncLogfireQueryClient` handles authentication by including the read token in request headers for all API calls.

**Sources:** [logfire_mcp/main.py:43-58](), [logfire_mcp/main.py:73](), [logfire_mcp/main.py:103](), [logfire_mcp/main.py:139]()

## Type System and Validation

### Age Parameter Constraint

The server enforces query time window constraints through the `Age` type alias, which uses Pydantic's validation:

```python
Age = Annotated[
    int,
    Field(ge=0, le=7 * DAY, description='...'),
    WithJsonSchema({'type': 'integer'}),
]
```

This type is defined at [logfire_mcp/main.py:24-32]() and constrains queries to:
- Minimum: 0 minutes (current time)
- Maximum: 10,080 minutes (7 days)

**Sources:** [logfire_mcp/main.py:19-32]()

### State Management Types

| Type | Purpose | Location |
|------|---------|----------|
| `MCPState` | Dataclass holding server state (AsyncLogfireQueryClient) | [logfire_mcp/main.py:14-16]() |
| `ReadTokenInfo` | TypedDict for read token metadata from API | [logfire_mcp/main.py:167-173]() |
| `Context[ServerSession, MCPState]` | FastMCP context type for tool injection | Used in all tool signatures |

**Sources:** [logfire_mcp/main.py:14-16](), [logfire_mcp/main.py:167-173]()

## Transport Layer

### Stdio Communication

The server uses stdio (standard input/output) as its transport mechanism, which is the standard for MCP servers:

```mermaid
graph LR
    subgraph Client["MCP Client Process"]
        client_write["Write to stdin"]
        client_read["Read from stdout"]
    end
    
    subgraph Server["logfire-mcp Process"]
        server_stdin["stdin: JSON-RPC requests"]
        fastmcp["FastMCP runtime"]
        server_stdout["stdout: JSON-RPC responses"]
    end
    
    client_write -->|"JSON-RPC"| server_stdin
    server_stdin --> fastmcp
    fastmcp --> server_stdout
    server_stdout -->|"JSON-RPC"| client_read
```

The transport is configured in [logfire_mcp/__main__.py:51]():
```python
app.run(transport='stdio')
```

**Sources:** [logfire_mcp/__main__.py:51]()

### Test Mode Architecture

Test mode spawns the server as a subprocess and tests it using the MCP client SDK:

```mermaid
graph TB
    subgraph Parent["Test Mode Parent Process"]
        test_fn["test() function"]
        ClientSession["ClientSession"]
    end
    
    subgraph Child["Server Subprocess"]
        subprocess["Python subprocess:<br/>sys.executable -m logfire_mcp"]
        server["Server running<br/>in stdio mode"]
    end
    
    subgraph Communication["Stdio Communication"]
        read["Read stream"]
        write["Write stream"]
    end
    
    test_fn --> subprocess
    subprocess --> server
    
    test_fn --> ClientSession
    ClientSession --> read
    ClientSession --> write
    
    server --> read
    write --> server
```

The test implementation is at [logfire_mcp/__main__.py:54-89]() and validates:
- Server initialization
- Tool listing
- Resource listing  
- Tool invocation (calls `sql_reference` and `get_logfire_records_schema`)

**Sources:** [logfire_mcp/__main__.py:54-89]()

## Key Architectural Patterns

### 1. Factory Pattern
`app_factory()` separates configuration from instantiation, enabling:
- Dependency injection of the read token and base URL
- Testability without global state
- Lazy initialization of the client

**Sources:** [logfire_mcp/main.py:150-164]()

### 2. Context Manager Pattern
The `lifespan()` async context manager ensures:
- Proper resource acquisition (client creation)
- Automatic cleanup on shutdown
- Isolation of lifecycle concerns

**Sources:** [logfire_mcp/main.py:151-157]()

### 3. Dependency Injection
FastMCP's `Context` parameter provides:
- Tool access to shared state without globals
- Type-safe access to `MCPState`
- Request-scoped and lifespan-scoped data separation

**Sources:** [logfire_mcp/main.py:36](), [logfire_mcp/main.py:63](), [logfire_mcp/main.py:77](), [logfire_mcp/main.py:134]()

### 4. Type Safety
Pydantic-based types provide:
- Runtime validation of tool parameters
- IDE autocomplete and type checking
- JSON schema generation for MCP protocol

**Sources:** [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:167-173]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logfire_mcp/__main__.py](logfire_mcp/__main__.py)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



## Purpose and Scope

This page documents the application entry points for logfire-mcp, focusing on the CLI interface, configuration resolution, and operational modes. It covers how the application is invoked, how configuration is resolved from multiple sources, and the two operational modes (server and test). For information about the FastMCP application factory and lifespan management, see [FastMCP Application](#4.2). For details about individual tools, see [Available Tools](#5).

---

## Entry Point Module

The primary entry point for logfire-mcp is the `main()` function in [logfire_mcp/__main__.py:13-52](). This module serves as the CLI interface when the package is invoked via `uvx logfire-mcp` or `python -m logfire_mcp`.

The module provides:
- Argument parsing via `argparse`
- Configuration resolution from multiple sources
- Two operational modes: server mode and test mode
- Version information display

**Sources:** [logfire_mcp/__main__.py:1-102]()

---

## Configuration Resolution

Configuration for logfire-mcp is resolved from three sources, checked in the following priority order:

```mermaid
graph TD
    Start["Configuration Request"]
    CLI["1. CLI Arguments<br/>(--read-token, --base-url)"]
    ENV["2. Environment Variables<br/>(LOGFIRE_READ_TOKEN, LOGFIRE_BASE_URL)"]
    DOTENV["3. .env File<br/>(via python-dotenv)"]
    Valid{"Configuration<br/>Valid?"}
    Error["Error: Missing Token"]
    Success["Continue Execution"]
    
    Start --> CLI
    CLI -->|"Not provided"| ENV
    CLI -->|"Provided"| Valid
    ENV -->|"Not set"| DOTENV
    ENV -->|"Set"| Valid
    DOTENV -->|"Not found"| Valid
    DOTENV -->|"Found"| Valid
    Valid -->|"Token missing"| Error
    Valid -->|"Token present"| Success
```

**Configuration Parameters**

| Parameter | CLI Argument | Environment Variable | Required | Default |
|-----------|-------------|---------------------|----------|---------|
| Read Token | `--read-token` | `LOGFIRE_READ_TOKEN` | Yes | None |
| Base URL | `--base-url` | `LOGFIRE_BASE_URL` | No | None (uses default) |

The `get_read_token()` function [logfire_mcp/__main__.py:91-97]() implements this resolution logic, returning both the token value and the source for diagnostic purposes. The function uses `dotenv_values()` and `find_dotenv()` from the `python-dotenv` library to locate and read `.env` files in the current working directory tree.

**Sources:** [logfire_mcp/__main__.py:38-46](), [logfire_mcp/__main__.py:91-97]()

---

## Command-Line Interface

The CLI is implemented using Python's `argparse` module [logfire_mcp/__main__.py:15-33](). The interface accepts the following arguments:

```mermaid
graph LR
    CLI["logfire-mcp"]
    ReadToken["--read-token<br/>Logfire read token"]
    BaseURL["--base-url<br/>Logfire base URL"]
    Test["--test<br/>Test mode flag"]
    Version["--version<br/>Version display"]
    
    CLI --> ReadToken
    CLI --> BaseURL
    CLI --> Test
    CLI --> Version
```

**Argument Specifications**

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--read-token` | `str` | No* | Pydantic Logfire read token (can use env var) |
| `--base-url` | `str` | No | Pydantic Logfire base URL (can use env var) |
| `--test` | flag | No | Enable test mode |
| `--version` | flag | No | Display version and exit |

*Required if not set via environment variable or `.env` file.

The parser is configured with a custom formatter class (`RawTextHelpFormatter`) to preserve formatting in the help text and includes a link to the GitHub repository [logfire_mcp/__main__.py:15-19]().

**Sources:** [logfire_mcp/__main__.py:15-36]()

---

## Server Mode

Server mode is the default operational mode when the `--test` flag is not provided. In this mode, the application:

1. Resolves configuration from CLI arguments and environment
2. Creates a FastMCP application via `app_factory()` [logfire_mcp/main.py:150-164]()
3. Launches the MCP server with stdio transport

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Config as "get_read_token()"
    participant Factory as "app_factory()"
    participant FastMCP as "FastMCP.run()"
    participant Stdio as "stdio Transport"
    
    User->>Main: "uvx logfire-mcp --read-token=..."
    Main->>Config: "Parse arguments"
    Config-->>Main: "token, source"
    Main->>Factory: "app_factory(token, base_url)"
    Factory-->>Main: "FastMCP instance"
    Main->>FastMCP: "app.run(transport='stdio')"
    FastMCP->>Stdio: "Listen on stdin/stdout"
    Note over FastMCP,Stdio: "Server running,<br/>waiting for client"
```

The server mode execution flow [logfire_mcp/__main__.py:49-51]():
- Line 50: Calls `app_factory()` to create the FastMCP application
- Line 51: Invokes `app.run(transport='stdio')` to start the server

In server mode, the application communicates with MCP clients via stdio (standard input/output), using JSON-RPC protocol. The server remains running until terminated by the client or system signal.

**Sources:** [logfire_mcp/__main__.py:49-51](), [logfire_mcp/main.py:150-164]()

---

## Test Mode

Test mode is activated with the `--test` flag and provides a self-diagnostic mechanism. In this mode, the application spawns itself as a subprocess and performs integration tests against the running server.

```mermaid
graph TB
    Main["main() with --test flag"]
    Subprocess["Launch subprocess:<br/>python -m logfire_mcp --read-token=..."]
    Client["Create ClientSession"]
    Init["Initialize session"]
    ListTools["List tools"]
    ListRes["List resources"]
    CallTools["Call test tools:<br/>sql_reference,<br/>get_logfire_records_schema"]
    Display["Display results to stdout"]
    Exit["Exit"]
    
    Main --> Subprocess
    Subprocess --> Client
    Client --> Init
    Init --> ListTools
    ListTools --> ListRes
    ListRes --> CallTools
    CallTools --> Display
    Display --> Exit
```

The `test()` function [logfire_mcp/__main__.py:54-88]() implements the test mode flow:

1. **Subprocess Creation** [logfire_mcp/__main__.py:58-63](): Constructs command-line arguments to spawn the server as a subprocess using `sys.executable` and `StdioServerParameters`
2. **Client Session** [logfire_mcp/__main__.py:64-66](): Creates a `ClientSession` connected to the subprocess via stdio
3. **Capability Discovery** [logfire_mcp/__main__.py:68-76](): Lists available tools and resources
4. **Tool Testing** [logfire_mcp/__main__.py:78-88](): Invokes `sql_reference` and `get_logfire_records_schema` tools
5. **Output Display**: Displays diagnostic information including truncated tool outputs

Test mode output includes:
- Masked read token showing first 12 and last 5 characters for verification
- Configuration source (CLI argument, environment variable, or dotenv file)
- Base URL if configured
- List of available tools and resources
- Sample tool invocation results

**Sources:** [logfire_mcp/__main__.py:47-88]()

---

## Application Launch Flow

The complete application launch flow depends on the operational mode selected:

```mermaid
graph TD
    Entry["__main__.main()"]
    ParseArgs["Parse CLI arguments"]
    VersionCheck{"--version<br/>flag?"}
    ShowVersion["Print version and exit"]
    ResolveToken["Resolve read token<br/>via get_read_token()"]
    TokenCheck{"Token<br/>found?"}
    TokenError["parser.error():<br/>Missing token"]
    ResolveURL["Resolve base URL<br/>from args or env"]
    TestCheck{"--test<br/>flag?"}
    TestMode["asyncio.run(test())"]
    ServerMode["app = app_factory()<br/>app.run(transport='stdio')"]
    
    Entry --> ParseArgs
    ParseArgs --> VersionCheck
    VersionCheck -->|"Yes"| ShowVersion
    VersionCheck -->|"No"| ResolveToken
    ResolveToken --> TokenCheck
    TokenCheck -->|"No"| TokenError
    TokenCheck -->|"Yes"| ResolveURL
    ResolveURL --> TestCheck
    TestCheck -->|"Yes"| TestMode
    TestCheck -->|"No"| ServerMode
```

**Mode Selection Logic**

The application determines its operational mode based on command-line flags [logfire_mcp/__main__.py:47-51]():

| Condition | Mode | Action |
|-----------|------|--------|
| `--version` present | Version display | Print version string and exit |
| `--test` present | Test mode | Execute `test()` via `asyncio.run()` |
| Neither flag present | Server mode | Create FastMCP app and run with stdio |

Both server and test modes require a valid read token; the application will exit with an error if the token cannot be resolved from any source.

**Sources:** [logfire_mcp/__main__.py:13-52](), [logfire_mcp/__main__.py:91-97]()

---

## Version Information

The application version is obtained from package metadata via `importlib.metadata.version()` [logfire_mcp/main.py:22](). The version is:
- Displayed when `--version` flag is used [logfire_mcp/__main__.py:34-36]()
- Included in the User-Agent header for HTTP requests [logfire_mcp/main.py:154]()
- Used in the program identification string [logfire_mcp/__main__.py:14]()

The version follows PEP 440 conventions and is dynamically generated from Git tags during the build process using `uv-dynamic-versioning`.

**Sources:** [logfire_mcp/__main__.py:14](), [logfire_mcp/__main__.py:34-36](), [logfire_mcp/main.py:22](), [logfire_mcp/main.py:154]()

---

# Page: FastMCP Application

# FastMCP Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This document explains the core FastMCP application setup in logfire-mcp, including the `app_factory` function, lifespan context management, and AsyncLogfireQueryClient initialization. This covers how the MCP server instance is created and configured before it begins accepting client connections.

For information about CLI entry points and how the application is invoked, see [Application Entry Points](#4.1). For details about how tools execute queries, see [Tool Registration and Execution](#4.3).

## Overview

The FastMCP application is created by the `app_factory` function in [logfire_mcp/main.py:150-164](), which:

1. Defines an asynchronous lifespan context manager to initialize and cleanup resources
2. Creates a `FastMCP` instance with server name and lifespan
3. Registers four tools with the server
4. Returns the configured application

The lifespan pattern ensures the `AsyncLogfireQueryClient` is properly initialized when the server starts and cleaned up when it shuts down.

**Sources:** [logfire_mcp/main.py:150-164]()

## Application Factory Function

```mermaid
graph TB
    subgraph "app_factory Function"
        INPUT["app_factory(logfire_read_token, logfire_base_url)"]
        LIFESPAN["Define lifespan context manager"]
        CREATE["FastMCP('Logfire', lifespan=lifespan)"]
        REGISTER["Register 4 tools"]
        RETURN["Return FastMCP instance"]
    end
    
    subgraph "Lifespan Context Manager"
        HEADERS["Create headers with User-Agent"]
        CLIENT_INIT["AsyncLogfireQueryClient(token, headers, base_url)"]
        STATE["MCPState(logfire_client=client)"]
        YIELD["Yield MCPState"]
        CLEANUP["Cleanup on exit"]
    end
    
    INPUT --> LIFESPAN
    LIFESPAN --> CREATE
    CREATE --> REGISTER
    REGISTER --> RETURN
    
    LIFESPAN -.-> HEADERS
    HEADERS -.-> CLIENT_INIT
    CLIENT_INIT -.-> STATE
    STATE -.-> YIELD
    YIELD -.-> CLEANUP
```

The `app_factory` function signature:

```python
def app_factory(logfire_read_token: str, logfire_base_url: str | None = None) -> FastMCP
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `logfire_read_token` | `str` | Read-only token for authenticating with Logfire APIs |
| `logfire_base_url` | `str \| None` | Optional custom base URL for Logfire (defaults to production) |

**Returns:** A configured `FastMCP` instance ready to accept MCP protocol connections.

**Sources:** [logfire_mcp/main.py:150]()

## MCPState Dataclass

The `MCPState` dataclass serves as the shared state container passed to all tool functions via their `Context` parameter:

```python
@dataclass
class MCPState:
    logfire_client: AsyncLogfireQueryClient
```

This dataclass holds a single field containing the initialized `AsyncLogfireQueryClient`. Tools access this client through the context parameter: `ctx.request_context.lifespan_context.logfire_client`.

**Sources:** [logfire_mcp/main.py:14-16]()

## Lifespan Context Manager

```mermaid
sequenceDiagram
    participant Factory as app_factory
    participant Lifespan as lifespan context manager
    participant Client as AsyncLogfireQueryClient
    participant FastMCP
    participant Tools
    
    Factory->>Lifespan: Define @asynccontextmanager
    Note over Lifespan: Async context for resource management
    
    Lifespan->>Lifespan: Create headers dict
    Note over Lifespan: User-Agent: logfire-mcp/VERSION
    
    Lifespan->>Client: AsyncLogfireQueryClient(token, headers, base_url)
    Note over Client: Async context manager enters
    
    Lifespan->>Lifespan: Create MCPState(logfire_client=client)
    Lifespan->>FastMCP: Yield MCPState
    Note over FastMCP: Server runs, tools execute
    
    FastMCP->>Tools: Tool invocations access MCPState
    Tools->>Client: Query Logfire APIs
    
    Note over FastMCP: Server shutdown initiated
    FastMCP-->>Lifespan: Context exits
    Lifespan->>Client: Cleanup (async __aexit__)
```

The lifespan context manager is defined as an async inner function within `app_factory`:

```python
@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[MCPState]:
    headers = {'User-Agent': f'logfire-mcp/{__version__}'}
    async with AsyncLogfireQueryClient(logfire_read_token, headers=headers, base_url=logfire_base_url) as client:
        yield MCPState(logfire_client=client)
```

**Key aspects:**

1. **User-Agent Header**: Constructed from package version at [logfire_mcp/main.py:154](). The version is imported from package metadata at [logfire_mcp/main.py:22]().

2. **Async Context Management**: Uses `async with` to ensure the `AsyncLogfireQueryClient` is properly initialized and cleaned up.

3. **State Yielding**: Yields `MCPState` instance containing the client, making it available to all tool functions via their context parameter.

4. **Resource Cleanup**: When the FastMCP server shuts down, the async context manager ensures the client connection is properly closed.

**Sources:** [logfire_mcp/main.py:151-156](), [logfire_mcp/main.py:22](), [logfire_mcp/main.py:154]()

## AsyncLogfireQueryClient Initialization

The `AsyncLogfireQueryClient` is initialized within the lifespan context with three parameters:

```mermaid
graph LR
    subgraph "Client Initialization"
        TOKEN["logfire_read_token<br/>(from app_factory param)"]
        HEADERS["headers<br/>{'User-Agent': 'logfire-mcp/VERSION'}"]
        URL["base_url<br/>(optional, from param)"]
    end
    
    subgraph "AsyncLogfireQueryClient"
        INIT["__init__(token, headers, base_url)"]
        HTTP["HTTP client with auth"]
        API["API endpoint access"]
    end
    
    TOKEN --> INIT
    HEADERS --> INIT
    URL --> INIT
    
    INIT --> HTTP
    INIT --> API
```

**Client Configuration:**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `logfire_read_token` | Function parameter | Authentication token for Logfire APIs |
| `headers` | Generated locally | User-Agent tracking for API requests |
| `base_url` | Optional function parameter | Custom Logfire instance URL (defaults to production) |

The client provides three key methods used by tools:

1. **`query_json_rows(query, min_timestamp)`**: Executes SQL queries against DataFusion database
2. **`client.get(endpoint)`**: Makes HTTP GET requests to Logfire REST API
3. **Context management**: Automatic connection lifecycle via `async with`

**Sources:** [logfire_mcp/main.py:155]()

## FastMCP Instance Creation

The `FastMCP` instance is created with server name and lifespan configuration:

```python
mcp = FastMCP('Logfire', lifespan=lifespan)
```

**Configuration:**

- **Server Name**: `'Logfire'` - identifies the server in MCP protocol messages
- **Lifespan**: The async context manager defined above for resource management

The FastMCP library handles:
- JSON-RPC protocol implementation
- stdio transport management
- Request routing to registered tools
- Session management

**Sources:** [logfire_mcp/main.py:158]()

## Tool Registration

```mermaid
graph TB
    subgraph "FastMCP Instance"
        MCP["mcp = FastMCP('Logfire', lifespan)"]
    end
    
    subgraph "Tool Functions"
        T1["find_exceptions_in_file(ctx, filepath, age)"]
        T2["arbitrary_query(ctx, query, age)"]
        T3["logfire_link(ctx, trace_id)"]
        T4["schema_reference(ctx)"]
    end
    
    subgraph "Registration"
        REG1["mcp.tool()(find_exceptions_in_file)"]
        REG2["mcp.tool()(arbitrary_query)"]
        REG3["mcp.tool()(logfire_link)"]
        REG4["mcp.tool()(schema_reference)"]
    end
    
    subgraph "Tool Metadata"
        META["Extracted from:<br/>- Function signature<br/>- Type annotations<br/>- Docstrings<br/>- Pydantic Field descriptions"]
    end
    
    MCP --> REG1
    MCP --> REG2
    MCP --> REG3
    MCP --> REG4
    
    T1 --> REG1
    T2 --> REG2
    T3 --> REG3
    T4 --> REG4
    
    T1 -.-> META
    T2 -.-> META
    T3 -.-> META
    T4 -.-> META
```

Tools are registered using the decorator pattern at [logfire_mcp/main.py:159-162]():

```python
mcp.tool()(find_exceptions_in_file)
mcp.tool()(arbitrary_query)
mcp.tool()(logfire_link)
mcp.tool()(schema_reference)
```

**Registration Process:**

1. **Tool Decorator**: `mcp.tool()` returns a decorator that registers the function with FastMCP
2. **Metadata Extraction**: FastMCP inspects the function to extract:
   - Parameter names and types from signature
   - Parameter descriptions from `Annotated` and `Field` metadata
   - Tool description from docstring
3. **Context Injection**: First parameter `Context[ServerSession, MCPState]` is automatically provided by FastMCP
4. **Schema Generation**: Parameter types are converted to JSON Schema for MCP protocol

**Tool Summary:**

| Tool | Function | Purpose |
|------|----------|---------|
| `find_exceptions_in_file` | [logfire_mcp/main.py:35-59]() | Queries recent exceptions by filepath |
| `arbitrary_query` | [logfire_mcp/main.py:62-74]() | Executes custom SQL queries |
| `logfire_link` | [logfire_mcp/main.py:133-147]() | Generates Logfire UI trace links |
| `schema_reference` | [logfire_mcp/main.py:77-130]() | Provides database schema documentation |

**Sources:** [logfire_mcp/main.py:159-162](), [logfire_mcp/main.py:35-147]()

## Type Annotations and Validation

```mermaid
graph TB
    subgraph "Type Definition"
        AGE["Age = Annotated[int, Field(ge=0, le=10080), WithJsonSchema]"]
        NOTE1["Maximum: 7 days = 10,080 minutes"]
    end
    
    subgraph "Tool Parameters"
        T1_AGE["find_exceptions_in_file(..., age: Age)"]
        T2_AGE["arbitrary_query(..., age: Age)"]
    end
    
    subgraph "Validation"
        CHECK["Pydantic Field validation:<br/>- Minimum: 0 minutes<br/>- Maximum: 7*24*60 minutes<br/>- JSON Schema: integer type"]
    end
    
    AGE --> T1_AGE
    AGE --> T2_AGE
    T1_AGE --> CHECK
    T2_AGE --> CHECK
```

The `Age` type alias provides validated time range parameters at [logfire_mcp/main.py:24-32]():

```python
Age = Annotated[
    int,
    Field(
        ge=0,
        le=7 * DAY,
        description='Number of minutes to look back...',
    ),
    WithJsonSchema({'type': 'integer'}),
]
```

**Validation Constraints:**
- **Minimum**: 0 minutes (no negative lookback)
- **Maximum**: 10,080 minutes (7 days)
- **Type**: Integer enforced via JSON Schema
- **Description**: Provided to LLM for understanding parameter purpose

Constants for time calculations are defined at [logfire_mcp/main.py:19-20]():
```python
HOUR = 60  # minutes
DAY = 24 * HOUR
```

**Sources:** [logfire_mcp/main.py:19-32]()

## Application Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: app_factory() called
    Created --> Initialized: FastMCP instance created
    Initialized --> Starting: app.run(transport='stdio')
    Starting --> Running: Lifespan context entered
    Running --> Running: Tools execute
    Running --> Stopping: Shutdown signal
    Stopping --> Cleanup: Lifespan context exits
    Cleanup --> [*]: AsyncLogfireQueryClient closed
    
    note right of Running: MCPState available<br/>AsyncLogfireQueryClient active
    note right of Cleanup: Automatic resource cleanup<br/>via async context manager
```

**Lifecycle Phases:**

1. **Creation**: `app_factory()` defines lifespan and creates FastMCP instance
2. **Initialization**: Tools are registered with the server
3. **Starting**: Server begins listening on stdio transport
4. **Running**: 
   - Lifespan context enters, creating `AsyncLogfireQueryClient`
   - `MCPState` yielded and available to tools
   - Server processes MCP protocol messages
5. **Stopping**: Shutdown initiated (process termination, client disconnect)
6. **Cleanup**: 
   - Lifespan context exits
   - `AsyncLogfireQueryClient` async context manager cleanup
   - Resources released

**Sources:** [logfire_mcp/main.py:150-164]()

---

# Page: Tool Registration and Execution

# Tool Registration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This page explains how tools are registered with FastMCP in the logfire-mcp server and how they execute queries against the Pydantic Logfire backend. For details about the individual tools themselves, see [Available Tools](#5). For information about the FastMCP application initialization and lifespan management, see [FastMCP Application](#4.2).

## Overview

The logfire-mcp server exposes four tools to MCP clients: `find_exceptions_in_file`, `arbitrary_query`, `logfire_link`, and `schema_reference`. These tools are registered with FastMCP during application initialization and share a common pattern for accessing the `AsyncLogfireQueryClient` through the request context.

## Tool Registration Process

The `app_factory` function in [logfire_mcp/main.py:150-164]() is responsible for creating the FastMCP application and registering all available tools.

```mermaid
graph TD
    app_factory["app_factory(logfire_read_token, logfire_base_url)"]
    lifespan["lifespan context manager"]
    mcp["FastMCP('Logfire', lifespan=lifespan)"]
    
    tool1["find_exceptions_in_file"]
    tool2["arbitrary_query"]
    tool3["logfire_link"]
    tool4["schema_reference"]
    
    decorator["mcp.tool() decorator"]
    
    app_factory --> lifespan
    app_factory --> mcp
    
    mcp --> decorator
    
    decorator --> tool1
    decorator --> tool2
    decorator --> tool3
    decorator --> tool4
    
    mcp --> return["Return FastMCP instance"]
```

**Tool Registration Sequence**

Sources: [logfire_mcp/main.py:150-164]()

The registration occurs in the following order:

| Order | Tool Function | Line Reference | Purpose |
|-------|---------------|----------------|---------|
| 1 | `find_exceptions_in_file` | [logfire_mcp/main.py:159]() | Find recent exceptions in a specific file |
| 2 | `arbitrary_query` | [logfire_mcp/main.py:160]() | Execute custom SQL queries |
| 3 | `logfire_link` | [logfire_mcp/main.py:161]() | Generate Logfire UI trace links |
| 4 | `schema_reference` | [logfire_mcp/main.py:162]() | Retrieve database schema information |

Each tool is registered using the `mcp.tool()` decorator, which makes the function available to MCP clients. The decorator introspects the function signature to generate the tool's JSON schema for client consumption.

Sources: [logfire_mcp/main.py:159-162]()

## Tool Function Signature Pattern

All tool functions follow a consistent signature pattern that enables type-safe access to the request context and client state.

```mermaid
graph LR
    signature["Tool Function Signature"]
    
    ctx["ctx: Context[ServerSession, MCPState]"]
    params["Function-specific parameters<br/>(filepath, query, trace_id, age)"]
    return["Return type<br/>(list[Any], str)"]
    
    signature --> ctx
    signature --> params
    signature --> return
    
    ctx --> session["ServerSession<br/>(MCP protocol session)"]
    ctx --> state["MCPState<br/>(logfire_client)"]
```

**Context Type Structure**

Sources: [logfire_mcp/main.py:9](), [logfire_mcp/main.py:14-16]()

The `Context[ServerSession, MCPState]` generic type provides:
- **`ServerSession`**: The MCP protocol session from the `mcp.server.session` module
- **`MCPState`**: The application state dataclass containing the `AsyncLogfireQueryClient`

The `MCPState` dataclass is defined at [logfire_mcp/main.py:14-16]():

```python
@dataclass
class MCPState:
    logfire_client: AsyncLogfireQueryClient
```

This state is populated during the lifespan context and made available to all tool invocations through the `ctx.request_context.lifespan_context` attribute.

Sources: [logfire_mcp/main.py:14-16]()

## Accessing the Logfire Client

Every tool function accesses the `AsyncLogfireQueryClient` through the same context path:

```mermaid
graph LR
    ctx["ctx parameter"]
    request["ctx.request_context"]
    lifespan["lifespan_context"]
    client["logfire_client"]
    
    ctx --> request
    request --> lifespan
    lifespan --> client
    
    client --> query["AsyncLogfireQueryClient methods:<br/>- query_json_rows()<br/>- client.get()"]
```

**Client Access Pattern**

Sources: [logfire_mcp/main.py:41](), [logfire_mcp/main.py:71](), [logfire_mcp/main.py:102](), [logfire_mcp/main.py:138]()

All four tools use the identical pattern to access the client:

```python
logfire_client = ctx.request_context.lifespan_context.logfire_client
```

This appears at:
- [logfire_mcp/main.py:41]() in `find_exceptions_in_file`
- [logfire_mcp/main.py:71]() in `arbitrary_query`
- [logfire_mcp/main.py:102]() in `schema_reference`
- [logfire_mcp/main.py:138]() in `logfire_link`

The `AsyncLogfireQueryClient` provides two primary methods for interacting with Logfire:
1. **`query_json_rows(query, min_timestamp)`**: Execute SQL queries against DataFusion
2. **`client.get(endpoint)`**: Make HTTP GET requests to Logfire REST APIs

Sources: [logfire_mcp/main.py:41-74](), [logfire_mcp/main.py:102-147]()

## Tool Execution Flow

When an MCP client invokes a tool, the execution follows this pattern:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(LLM)"
    participant FastMCP as "FastMCP<br/>Tool Dispatcher"
    participant Tool as "Tool Function<br/>(e.g., arbitrary_query)"
    participant Context as "Context<br/>[ServerSession, MCPState]"
    participant QueryClient as "AsyncLogfireQueryClient"
    participant API as "Logfire REST API"
    participant DataFusion as "DataFusion<br/>SQL Engine"
    
    Client->>FastMCP: "Call tool with parameters"
    FastMCP->>Tool: "Invoke function(ctx, ...params)"
    Tool->>Context: "Access ctx.request_context.lifespan_context"
    Context-->>Tool: "Return MCPState"
    Tool->>Tool: "Extract logfire_client"
    
    alt SQL Query Tools (find_exceptions_in_file, arbitrary_query)
        Tool->>Tool: "Calculate min_timestamp from age"
        Tool->>QueryClient: "query_json_rows(query, min_timestamp)"
        QueryClient->>API: "POST /query"
        API->>DataFusion: "Execute SQL query"
        DataFusion-->>API: "Query results"
        API-->>QueryClient: "JSON response"
        QueryClient-->>Tool: "result['rows']"
    else REST API Tools (logfire_link, schema_reference)
        Tool->>QueryClient: "client.get(endpoint)"
        QueryClient->>API: "GET /v1/read-token-info or /v1/schemas"
        API-->>QueryClient: "JSON response"
        QueryClient-->>Tool: "response.json()"
        Tool->>Tool: "Process response data"
    end
    
    Tool-->>FastMCP: "Return results"
    FastMCP-->>Client: "Return formatted response"
```

**Execution Flow Details**

Sources: [logfire_mcp/main.py:35-74]()

### SQL Query Execution Pattern

Tools that execute SQL queries (`find_exceptions_in_file` and `arbitrary_query`) follow this pattern:

1. **Extract client** from context: [logfire_mcp/main.py:41](), [logfire_mcp/main.py:71]()
2. **Calculate timestamp** using `age` parameter: [logfire_mcp/main.py:42](), [logfire_mcp/main.py:72]()
3. **Execute query** via `query_json_rows()`: [logfire_mcp/main.py:43-58](), [logfire_mcp/main.py:73]()
4. **Return rows** from result: [logfire_mcp/main.py:59](), [logfire_mcp/main.py:74]()

The `Age` type annotation enforces constraints on the lookback period: [logfire_mcp/main.py:24-32]()

```python
Age = Annotated[
    int,
    Field(ge=0, le=7 * DAY, description='Number of minutes to look back...'),
    WithJsonSchema({'type': 'integer'}),
]
```

This limits queries to a maximum of 7 days of historical data.

Sources: [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:35-74]()

### REST API Execution Pattern

Tools that fetch metadata (`logfire_link` and `schema_reference`) use direct HTTP requests:

1. **Extract client** from context: [logfire_mcp/main.py:102](), [logfire_mcp/main.py:138]()
2. **Make HTTP request** via `client.get()`: [logfire_mcp/main.py:103](), [logfire_mcp/main.py:139]()
3. **Process response** data: [logfire_mcp/main.py:104-130](), [logfire_mcp/main.py:140-147]()
4. **Return formatted result**: [logfire_mcp/main.py:130](), [logfire_mcp/main.py:147]()

Sources: [logfire_mcp/main.py:77-147]()

## Tool Categories and Implementation

The four tools fall into two implementation categories based on their data access patterns:

```mermaid
graph TB
    subgraph "SQL Query Tools"
        T1["find_exceptions_in_file<br/>[main.py:35-59]"]
        T2["arbitrary_query<br/>[main.py:62-74]"]
    end
    
    subgraph "REST API Tools"
        T3["schema_reference<br/>[main.py:77-130]"]
        T4["logfire_link<br/>[main.py:133-147]"]
    end
    
    subgraph "Data Access Layer"
        QueryMethod["AsyncLogfireQueryClient.<br/>query_json_rows()"]
        HTTPMethod["AsyncLogfireQueryClient.<br/>client.get()"]
    end
    
    subgraph "Backend Services"
        DataFusion["DataFusion SQL Engine<br/>(Traces & Metrics)"]
        TokenAPI["GET /v1/read-token-info"]
        SchemaAPI["GET /v1/schemas"]
    end
    
    T1 --> QueryMethod
    T2 --> QueryMethod
    QueryMethod --> DataFusion
    
    T3 --> HTTPMethod
    T4 --> HTTPMethod
    HTTPMethod --> SchemaAPI
    HTTPMethod --> TokenAPI
```

**Tool Implementation Summary**

Sources: [logfire_mcp/main.py:35-147]()

| Tool | Lines | Access Pattern | Backend Target |
|------|-------|----------------|----------------|
| `find_exceptions_in_file` | [35-59]() | SQL via `query_json_rows()` | DataFusion database |
| `arbitrary_query` | [62-74]() | SQL via `query_json_rows()` | DataFusion database |
| `schema_reference` | [77-130]() | HTTP GET `/v1/schemas` | Logfire REST API |
| `logfire_link` | [133-147]() | HTTP GET `/v1/read-token-info` | Logfire REST API |

Sources: [logfire_mcp/main.py:35-147]()

## Type Annotations and Validation

The tool functions use Pydantic's `Field` and `Annotated` types for parameter validation and documentation generation:

```mermaid
graph LR
    subgraph "Parameter Types"
        filepath["filepath: Annotated[str, Field(...)]"]
        query["query: Annotated[str, Field(...)]"]
        trace_id["trace_id: Annotated[str, Field(...)]"]
        age["age: Age (Annotated int)"]
    end
    
    subgraph "Validation"
        field_desc["Field(description=...)"]
        age_constraints["Field(ge=0, le=10080)"]
        json_schema["WithJsonSchema({'type': 'integer'})"]
    end
    
    filepath --> field_desc
    query --> field_desc
    trace_id --> field_desc
    age --> age_constraints
    age --> json_schema
    
    subgraph "FastMCP Processing"
        introspect["Tool decorator introspection"]
        json_rpc["JSON-RPC schema generation"]
    end
    
    field_desc --> introspect
    age_constraints --> introspect
    json_schema --> introspect
    introspect --> json_rpc
```

**Parameter Annotation Pattern**

Sources: [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:37](), [logfire_mcp/main.py:64](), [logfire_mcp/main.py:135]()

Each parameter uses `Annotated` with `Field` to provide:
- **Description**: Explains the parameter's purpose to LLMs
- **Validation**: Enforces constraints (e.g., `ge=0, le=7*DAY` for `Age`)
- **JSON Schema**: Ensures proper serialization for MCP protocol

The `Age` type at [logfire_mcp/main.py:24-32]() is particularly notable as it enforces a 7-day maximum lookback window across all tools that accept time-based queries.

Sources: [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:37-38](), [logfire_mcp/main.py:64-65](), [logfire_mcp/main.py:135]()

## Error Handling and Response Format

Tool functions return data in formats that FastMCP automatically serializes for the MCP protocol:

| Return Type | Tools | Format |
|-------------|-------|--------|
| `list[Any]` | `find_exceptions_in_file`, `arbitrary_query` | JSON rows from DataFusion |
| `str` | `schema_reference` | SQL DDL schema representation |
| `str` | `logfire_link` | URL string to Logfire UI |

FastMCP wraps these return values in `TextContent` objects for MCP clients, as shown in the high-level system diagrams. The client's AsyncLogfireQueryClient handles HTTP-level errors and authentication, while tool functions focus on data transformation and formatting.

Sources: [logfire_mcp/main.py:35-147](), [README.md:15-32]()

---

# Page: Available Tools

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



This page provides a comprehensive reference for all tools exposed by the logfire-mcp server. Each tool enables LLMs to interact with Pydantic Logfire's telemetry data through the Model Context Protocol.

For detailed information about each specific tool, including parameters, return types, and usage examples, see the individual tool pages: [find_exceptions_in_file](#5.1), [arbitrary_query](#5.2), [logfire_link](#5.3), and [schema_reference](#5.4). For information about how tools are registered and executed within the FastMCP framework, see [Tool Registration and Execution](#4.3).

## Tool Overview

The logfire-mcp server exposes four primary tools that provide different ways to query and interact with Logfire telemetry data:

| Tool Name | Purpose | Query Type | Parameters | Response Type |
|-----------|---------|------------|------------|---------------|
| `find_exceptions_in_file` | Find recent exceptions in traces by file path | Pre-built SQL query | `filepath`, `age` | List of exception records |
| `arbitrary_query` | Execute custom SQL queries | User-provided SQL | `query`, `age` | List of query result rows |
| `logfire_link` | Generate Logfire UI trace links | API metadata fetch | `trace_id` | URL string |
| `schema_reference` | Retrieve database schema information | API schema fetch | None | SQL DDL string |

All tools are implemented as async functions in [logfire_mcp/main.py:35-147]() and registered with FastMCP in [logfire_mcp/main.py:159-162]().

**Sources:** [logfire_mcp/main.py:35-173](), [README.md:15-32]()

## Tool Categories

### Query Tools

Two tools execute SQL queries against the DataFusion database:

- **`find_exceptions_in_file`**: A specialized query tool that constructs a predefined SQL query to find exceptions. It filters by file path pattern and returns the 10 most recent exceptions. Implementation at [logfire_mcp/main.py:35-59]().

- **`arbitrary_query`**: A flexible query tool that accepts any user-provided SQL string. This enables LLMs to construct custom queries based on user requirements. Implementation at [logfire_mcp/main.py:62-74]().

Both query tools:
- Accept an `age` parameter (type `Age`) to specify the time range
- Use `AsyncLogfireQueryClient.query_json_rows()` method
- Return lists of JSON row objects
- Apply a `min_timestamp` filter based on the `age` parameter

**Sources:** [logfire_mcp/main.py:35-74]()

### Metadata Tools

Two tools fetch metadata and configuration information:

- **`schema_reference`**: Retrieves the complete database schema from the `/v1/schemas` API endpoint and converts it to SQL DDL format. This enables LLMs to understand the available tables and columns. Implementation at [logfire_mcp/main.py:77-130]().

- **`logfire_link`**: Fetches read token information from the `/v1/read-token-info` API endpoint to construct a properly formatted Logfire UI URL for a specific trace. Implementation at [logfire_mcp/main.py:133-147]().

**Sources:** [logfire_mcp/main.py:77-147]()

## Tool Execution Flow

The following diagram illustrates how tool invocations flow from the MCP client through the server to the Logfire API:

```mermaid
sequenceDiagram
    participant LLM as "LLM in MCP Client"
    participant FastMCP as "FastMCP Application"
    participant Tool as "Tool Function"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire REST API"
    participant DB as "DataFusion Database"

    LLM->>FastMCP: "Tool invocation request"
    FastMCP->>Tool: "Call with Context[ServerSession, MCPState]"
    Tool->>Tool: "Extract ctx.request_context.lifespan_context.logfire_client"
    
    alt Query Tools (find_exceptions_in_file, arbitrary_query)
        Tool->>Tool: "Calculate min_timestamp from age parameter"
        Tool->>Client: "query_json_rows(sql, min_timestamp)"
        Client->>API: "POST /query with SQL and filters"
        API->>DB: "Execute SQL query"
        DB-->>API: "Query results"
        API-->>Client: "JSON response with rows"
        Client-->>Tool: "{'rows': [...]}"
        Tool-->>FastMCP: "Return list[Any]"
    else Metadata Tools (schema_reference, logfire_link)
        Tool->>Client: "client.get('/v1/schemas') or get('/v1/read-token-info')"
        Client->>API: "GET request"
        API-->>Client: "JSON metadata"
        Client-->>Tool: "Response data"
        Tool->>Tool: "Process/format data"
        Tool-->>FastMCP: "Return string"
    end
    
    FastMCP-->>LLM: "Tool response as TextContent"
```

**Sources:** [logfire_mcp/main.py:35-147]()

## Tool Registration and Context

All tools are registered with the FastMCP application through the `app_factory` function. The following diagram shows the relationship between tools, the FastMCP instance, and the shared state:

```mermaid
graph TB
    subgraph "app_factory Function"
        AppFactory["app_factory(logfire_read_token, logfire_base_url)"]
        Lifespan["@asynccontextmanager lifespan"]
        MCPInstance["mcp = FastMCP('Logfire', lifespan=lifespan)"]
    end
    
    subgraph "MCPState Lifespan Context"
        State["MCPState dataclass"]
        ClientField["logfire_client: AsyncLogfireQueryClient"]
        ClientInstance["AsyncLogfireQueryClient instance"]
    end
    
    subgraph "Tool Registration"
        Reg1["mcp.tool()(find_exceptions_in_file)"]
        Reg2["mcp.tool()(arbitrary_query)"]
        Reg3["mcp.tool()(logfire_link)"]
        Reg4["mcp.tool()(schema_reference)"]
    end
    
    subgraph "Tool Functions"
        Tool1["find_exceptions_in_file(ctx, filepath, age)"]
        Tool2["arbitrary_query(ctx, query, age)"]
        Tool3["logfire_link(ctx, trace_id)"]
        Tool4["schema_reference(ctx)"]
    end
    
    AppFactory-->Lifespan
    Lifespan-->State
    State-->ClientField
    ClientField-->ClientInstance
    
    AppFactory-->MCPInstance
    MCPInstance-->Reg1
    MCPInstance-->Reg2
    MCPInstance-->Reg3
    MCPInstance-->Reg4
    
    Reg1-.->Tool1
    Reg2-.->Tool2
    Reg3-.->Tool3
    Reg4-.->Tool4
    
    Tool1-->ClientField
    Tool2-->ClientField
    Tool3-->ClientField
    Tool4-->ClientField
```

Each tool receives a `Context[ServerSession, MCPState]` parameter that provides access to the shared `AsyncLogfireQueryClient` instance via `ctx.request_context.lifespan_context.logfire_client`. This pattern ensures all tools share the same authenticated HTTP client throughout the server's lifecycle.

**Sources:** [logfire_mcp/main.py:150-164](), [logfire_mcp/main.py:14-16]()

## Common Patterns

### Age Parameter

Query tools (`find_exceptions_in_file` and `arbitrary_query`) both accept an `age` parameter of type `Age`, defined in [logfire_mcp/main.py:24-32]():

```python
Age = Annotated[
    int,
    Field(
        ge=0,
        le=7 * DAY,
        description='Number of minutes to look back, e.g. 30 for last 30 minutes. Maximum allowed value is 7 days.',
    ),
    WithJsonSchema({'type': 'integer'}),
]
```

This parameter:
- Accepts integer values from 0 to 10,080 (7 days in minutes)
- Is converted to a `min_timestamp` using `datetime.now(UTC) - timedelta(minutes=age)`
- Passed to `query_json_rows()` to filter records by creation time

**Sources:** [logfire_mcp/main.py:19-32](), [logfire_mcp/main.py:42-43](), [logfire_mcp/main.py:72-73]()

### Context Access Pattern

All tools follow the same pattern to access the shared Logfire client:

```python
logfire_client = ctx.request_context.lifespan_context.logfire_client
```

This pattern appears in:
- [logfire_mcp/main.py:41]() for `find_exceptions_in_file`
- [logfire_mcp/main.py:71]() for `arbitrary_query`
- [logfire_mcp/main.py:102]() for `schema_reference`
- [logfire_mcp/main.py:138]() for `logfire_link`

The `ctx` parameter is of type `Context[ServerSession, MCPState]`, where `MCPState` is a dataclass containing the `logfire_client` field.

**Sources:** [logfire_mcp/main.py:41-42](), [logfire_mcp/main.py:71-72](), [logfire_mcp/main.py:102-103](), [logfire_mcp/main.py:138-139](), [logfire_mcp/main.py:14-16]()

## Tool Signature Summary

The following table shows the function signatures for all tools:

| Tool | Function Signature | Return Type |
|------|-------------------|-------------|
| `find_exceptions_in_file` | `async def find_exceptions_in_file(ctx: Context[ServerSession, MCPState], filepath: str, age: Age) -> list[Any]` | `list[Any]` |
| `arbitrary_query` | `async def arbitrary_query(ctx: Context[ServerSession, MCPState], query: str, age: Age) -> list[Any]` | `list[Any]` |
| `logfire_link` | `async def logfire_link(ctx: Context[ServerSession, MCPState], trace_id: str) -> str` | `str` |
| `schema_reference` | `async def schema_reference(ctx: Context[ServerSession, MCPState]) -> str` | `str` |

All tools are async functions that accept a `Context` parameter as their first argument. The context provides access to both the MCP session (`ServerSession`) and the lifespan state (`MCPState`).

**Sources:** [logfire_mcp/main.py:35-39](), [logfire_mcp/main.py:62-66](), [logfire_mcp/main.py:133-136](), [logfire_mcp/main.py:77]()

## Tool Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        LogfireSDK["logfire.experimental.query_client.AsyncLogfireQueryClient"]
        FastMCPLib["mcp.server.fastmcp (FastMCP, Context)"]
        PydanticLib["pydantic (Field, WithJsonSchema)"]
    end
    
    subgraph "Tool Infrastructure"
        MCPState["MCPState dataclass"]
        AgeType["Age type alias"]
        Version["__version__ from importlib.metadata"]
    end
    
    subgraph "Tools"
        T1["find_exceptions_in_file"]
        T2["arbitrary_query"]
        T3["logfire_link"]
        T4["schema_reference"]
    end
    
    subgraph "Logfire Backend"
        QueryAPI["/query endpoint"]
        SchemasAPI["/v1/schemas endpoint"]
        TokenAPI["/v1/read-token-info endpoint"]
    end
    
    LogfireSDK-->MCPState
    FastMCPLib-->T1
    FastMCPLib-->T2
    FastMCPLib-->T3
    FastMCPLib-->T4
    PydanticLib-->AgeType
    Version-->MCPState
    
    MCPState-->T1
    MCPState-->T2
    MCPState-->T3
    MCPState-->T4
    
    AgeType-->T1
    AgeType-->T2
    
    T1-->QueryAPI
    T2-->QueryAPI
    T3-->TokenAPI
    T4-->SchemasAPI
```

**Sources:** [logfire_mcp/main.py:1-11](), [logfire_mcp/main.py:14-16](), [logfire_mcp/main.py:24-32]()

## Type Definitions

### ReadTokenInfo

The `logfire_link` tool uses a `ReadTokenInfo` TypedDict to type-cast the response from the `/v1/read-token-info` API endpoint, defined at [logfire_mcp/main.py:167-172]():

| Field | Type | Description |
|-------|------|-------------|
| `token_id` | `str` | Unique identifier for the read token |
| `organization_id` | `str` | Organization UUID |
| `project_id` | `str` | Project UUID |
| `organization_name` | `str` | Human-readable organization name |
| `project_name` | `str` | Human-readable project name |

This information is used to construct URLs in the format: `{base_url}/{organization_name}/{project_name}?q=trace_id='{trace_id}'`

**Sources:** [logfire_mcp/main.py:167-172](), [logfire_mcp/main.py:140-146]()

---

# Page: find_exceptions_in_file

# find_exceptions_in_file

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



## Purpose and Scope

The `find_exceptions_in_file` tool enables LLMs to retrieve details about recent exceptions that occurred in traces associated with a specific file path. This tool queries the Logfire DataFusion database to find exception records by matching file paths in exception stack traces.

For running custom SQL queries with more control, see [arbitrary_query](#5.2). For understanding the database schema that this tool queries, see [schema_reference](#5.4). For generating links to view traces in the Logfire UI, see [logfire_link](#5.3).

**Sources:** [logfire_mcp/main.py:35-60](), [README.md:15-20]()

## Tool Overview

`find_exceptions_in_file` is registered as an MCP tool in the FastMCP application and provides a simplified interface for one of the most common debugging tasks: finding exceptions that occurred in a specific code file.

| Property | Value |
|----------|-------|
| Tool Name | `find_exceptions_in_file` |
| Function Location | [logfire_mcp/main.py:35-60]() |
| Return Type | `list[Any]` |
| Query Limit | 10 most recent exceptions |
| Max Time Range | 7 days (10,080 minutes) |

**Sources:** [logfire_mcp/main.py:35-60](), [logfire_mcp/main.py:150-164]()

## Tool Execution Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM in MCP Client"
    participant FastMCP as "FastMCP Application"
    participant Tool as "find_exceptions_in_file"
    participant MCPState as "MCPState.logfire_client"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire Query API"
    participant DataFusion as "DataFusion Database"

    LLM->>FastMCP: "Tool invocation with filepath and age"
    FastMCP->>Tool: "find_exceptions_in_file(ctx, filepath, age)"
    Tool->>MCPState: "ctx.request_context.lifespan_context.logfire_client"
    MCPState-->>Tool: "AsyncLogfireQueryClient instance"
    
    Tool->>Tool: "Calculate min_timestamp from age"
    Tool->>Tool: "Construct SQL query with filepath filter"
    
    Tool->>Client: "query_json_rows(sql, min_timestamp)"
    Client->>API: "POST /v1/query with SQL and timestamp"
    API->>DataFusion: "Execute SQL query on records table"
    
    DataFusion-->>API: "Query results (max 10 rows)"
    API-->>Client: "JSON response with rows"
    Client-->>Tool: "result['rows']"
    
    Tool-->>FastMCP: "list of exception records"
    FastMCP-->>LLM: "TextContent with JSON results"
```

**Sources:** [logfire_mcp/main.py:35-60](), [logfire_mcp/main.py:14-16]()

## Parameters

### filepath

```python
filepath: Annotated[str, Field(description='The path to the file to find exceptions in.')]
```

The `filepath` parameter specifies the file path to search for in exception stack traces. The tool uses a SQL `LIKE` pattern match to find exceptions where the `exception_stacktrace` column contains the provided file path.

**Key characteristics:**
- Type: `string`
- Required: Yes
- Matching: Substring match using SQL `LIKE '%{filepath}%'`
- Case-sensitive: Depends on database collation
- Examples: `"app/api.py"`, `"src/handlers/auth.py"`, `"main.py"`

**Sources:** [logfire_mcp/main.py:37](), [logfire_mcp/main.py:53]()

### age

```python
age: Age
```

The `age` parameter defines the time window for the query in minutes, looking back from the current time.

**Type definition:**
```python
Age = Annotated[
    int,
    Field(
        ge=0,
        le=7 * DAY,  # 7 * 24 * 60 = 10,080 minutes
        description='Number of minutes to look back, e.g. 30 for last 30 minutes. Maximum allowed value is 7 days.',
    ),
    WithJsonSchema({'type': 'integer'}),
]
```

| Constraint | Value | Notes |
|------------|-------|-------|
| Minimum | 0 | Present moment |
| Maximum | 10,080 | 7 days |
| Type | `integer` | Minutes |
| Validation | Pydantic Field | Enforced at parameter validation |

**Common values:**
- `30` - Last 30 minutes
- `60` - Last hour
- `1440` - Last 24 hours
- `10080` - Last 7 days (maximum)

**Sources:** [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:19-20]()

## SQL Query Structure

### Query Construction

The tool constructs a SQL query to search the `records` table in the DataFusion database:

```sql
SELECT
    created_at,
    message,
    exception_type,
    exception_message,
    exception_stacktrace
FROM records
WHERE is_exception = true
    AND exception_stacktrace like '%{filepath}%'
ORDER BY created_at DESC
LIMIT 10
```

**Sources:** [logfire_mcp/main.py:44-56]()

### Query Components Breakdown

```mermaid
graph TB
    Query["SQL Query Construction"]
    
    Select["SELECT Clause"]
    Fields["Selected Fields:<br/>- created_at<br/>- message<br/>- exception_type<br/>- exception_message<br/>- exception_stacktrace"]
    
    From["FROM records"]
    Table["records table<br/>(spans and logs)"]
    
    Where["WHERE Clause"]
    ExceptionFilter["is_exception = true"]
    FileFilter["exception_stacktrace LIKE '%filepath%'"]
    
    Order["ORDER BY created_at DESC"]
    Limit["LIMIT 10"]
    
    Timestamp["min_timestamp parameter"]
    TimeCalc["datetime.now(UTC) - timedelta(minutes=age)"]
    
    Query --> Select
    Select --> Fields
    
    Query --> From
    From --> Table
    
    Query --> Where
    Where --> ExceptionFilter
    Where --> FileFilter
    
    Query --> Order
    Query --> Limit
    
    Query --> Timestamp
    Timestamp --> TimeCalc
```

**Sources:** [logfire_mcp/main.py:44-56](), [logfire_mcp/main.py:42]()

### Filtering Logic

| Filter | Purpose | Implementation |
|--------|---------|----------------|
| `is_exception = true` | Only exception records | Built-in boolean column in records table |
| `exception_stacktrace like '%{filepath}%'` | Match file path | Substring search in stack trace text |
| `min_timestamp` | Time range filter | Passed to `query_json_rows()` method |

The `min_timestamp` parameter is calculated at [logfire_mcp/main.py:42]() and passed to the `query_json_rows()` method, which applies it as an additional filter to the query.

**Sources:** [logfire_mcp/main.py:42-58]()

## Return Format

The tool returns a list of exception records, where each record is a dictionary containing the selected fields.

### Response Structure

```mermaid
graph LR
    Result["query_json_rows() result"]
    Rows["result['rows']"]
    List["list[dict]"]
    
    Record["Exception Record"]
    CreatedAt["created_at: timestamp"]
    Message["message: string"]
    ExcType["exception_type: string"]
    ExcMsg["exception_message: string"]
    ExcStack["exception_stacktrace: string"]
    
    Result --> Rows
    Rows --> List
    List --> Record
    
    Record --> CreatedAt
    Record --> Message
    Record --> ExcType
    Record --> ExcMsg
    Record --> ExcStack
```

**Sources:** [logfire_mcp/main.py:58-59]()

### Example Response

From the README documentation at [README.md:212-229]():

```json
[
  {
    "created_at": "2024-03-20T10:30:00Z",
    "message": "Failed to process request",
    "exception_type": "ValueError",
    "exception_message": "Invalid input format",
    "function_name": "process_request",
    "line_number": "42",
    "attributes": {
      "service.name": "api-service",
      "code.filepath": "app/api.py"
    },
    "trace_id": "1234567890abcdef"
  }
]
```

**Note:** The example in the README shows additional fields (`function_name`, `line_number`, `attributes`, `trace_id`) that are not explicitly selected in the SQL query at [logfire_mcp/main.py:44-50](). These may be included in actual responses depending on the DataFusion query execution or may be documentation examples.

**Sources:** [README.md:201-229](), [logfire_mcp/main.py:44-59]()

## Implementation Details

### Context Access Pattern

```mermaid
graph LR
    Ctx["ctx: Context[ServerSession, MCPState]"]
    RequestCtx["ctx.request_context"]
    LifespanCtx["request_context.lifespan_context"]
    State["MCPState instance"]
    Client["logfire_client: AsyncLogfireQueryClient"]
    
    Ctx --> RequestCtx
    RequestCtx --> LifespanCtx
    LifespanCtx --> State
    State --> Client
```

The tool accesses the shared `AsyncLogfireQueryClient` instance through the context hierarchy:

1. `ctx` - FastMCP Context object
2. `ctx.request_context` - ServerSession instance
3. `ctx.request_context.lifespan_context` - MCPState instance
4. `ctx.request_context.lifespan_context.logfire_client` - AsyncLogfireQueryClient

**Sources:** [logfire_mcp/main.py:36](), [logfire_mcp/main.py:41](), [logfire_mcp/main.py:14-16]()

### AsyncLogfireQueryClient Usage

The tool invokes the `query_json_rows()` method:

```python
result = await logfire_client.query_json_rows(
    query_string,
    min_timestamp=min_timestamp,
)
return result['rows']
```

| Method | Parameters | Return Type |
|--------|------------|-------------|
| `query_json_rows()` | `query: str`, `min_timestamp: datetime` | `dict` with `'rows'` key |

The method returns a dictionary containing a `'rows'` key with the query results as a list.

**Sources:** [logfire_mcp/main.py:43-59]()

## Tool Registration

The `find_exceptions_in_file` function is registered with FastMCP in the `app_factory()` function:

```python
def app_factory(logfire_read_token: str, logfire_base_url: str | None = None) -> FastMCP:
    # ... lifespan setup ...
    
    mcp = FastMCP('Logfire', lifespan=lifespan)
    mcp.tool()(find_exceptions_in_file)  # Registration
    mcp.tool()(arbitrary_query)
    mcp.tool()(logfire_link)
    mcp.tool()(schema_reference)
    
    return mcp
```

Registration occurs at [logfire_mcp/main.py:159]() using the FastMCP decorator pattern `mcp.tool()()`, which wraps the function and exposes it as an MCP tool with automatic parameter validation and documentation generation.

**Sources:** [logfire_mcp/main.py:150-164]()

## Usage Examples

### Example 1: Recent Exceptions in API File

**Request:**
```json
{
  "name": "find_exceptions_in_file",
  "arguments": {
    "filepath": "app/api.py",
    "age": 60
  }
}
```

This searches for exceptions in `app/api.py` from the last hour.

**Sources:** [README.md:201-210]()

### Example 2: Last 24 Hours of Exceptions

**Request:**
```json
{
  "name": "find_exceptions_in_file",
  "arguments": {
    "filepath": "handlers/auth.py",
    "age": 1440
  }
}
```

This searches for exceptions in `handlers/auth.py` from the last 24 hours (1440 minutes).

**Sources:** [README.md:15-20]()

## Relationship to Other Components

```mermaid
graph TB
    Tool["find_exceptions_in_file"]
    ArbitraryQuery["arbitrary_query tool"]
    SchemaRef["schema_reference tool"]
    LogfireLink["logfire_link tool"]
    
    MCPState["MCPState dataclass"]
    Client["AsyncLogfireQueryClient"]
    
    FastMCP["FastMCP application"]
    Lifespan["lifespan context manager"]
    
    Records["records table"]
    DataFusion["DataFusion database"]
    
    Tool -.->|"uses client from"| MCPState
    Tool -->|"queries"| Client
    Client -->|"HTTP POST to query API"| DataFusion
    DataFusion -->|"executes SQL on"| Records
    
    ArbitraryQuery -.->|"alternative for custom queries"| Client
    SchemaRef -.->|"provides schema info"| Records
    LogfireLink -.->|"creates UI links for trace_id"| Client
    
    FastMCP -->|"registers"| Tool
    FastMCP -->|"manages via"| Lifespan
    Lifespan -->|"creates and provides"| MCPState
    MCPState -->|"contains"| Client
```

**Sources:** [logfire_mcp/main.py:35-164]()

## Limitations and Considerations

### Query Limitations

| Limitation | Value | Reason |
|------------|-------|--------|
| Result limit | 10 records | Hard-coded in SQL query |
| Time range | 7 days maximum | Validation in `Age` type definition |
| Matching | Substring only | Uses SQL `LIKE` operator |

**Sources:** [logfire_mcp/main.py:55](), [logfire_mcp/main.py:24-32]()

### Performance Considerations

1. **String matching**: The `LIKE '%{filepath}%'` pattern requires scanning the `exception_stacktrace` column, which may be slow on large datasets
2. **Index usage**: Filtering on `is_exception` and `min_timestamp` should use indexes if available
3. **Result ordering**: `ORDER BY created_at DESC` with `LIMIT 10` efficiently returns recent exceptions

**Sources:** [logfire_mcp/main.py:52-55]()

### Security Considerations

1. **SQL injection**: The `filepath` parameter is embedded directly into the SQL string using f-string interpolation at [logfire_mcp/main.py:53](), creating a potential SQL injection vulnerability
2. **Read-only access**: The tool only performs SELECT queries through the read token
3. **Authentication**: All queries require a valid Logfire read token

**Sources:** [logfire_mcp/main.py:53]()

---

# Page: arbitrary_query

# arbitrary_query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)

</details>



## Overview

The `arbitrary_query` tool enables Language Learning Models (LLMs) to execute custom SQL queries against the Pydantic Logfire DataFusion database. This tool provides unrestricted SQL query access to OpenTelemetry traces and metrics data, making it the most flexible tool in the logfire-mcp server.

For information about querying exceptions in a specific file, see [find_exceptions_in_file](#5.1). For information about obtaining the database schema to construct queries, see [schema_reference](#5.4). For generating trace links from query results, see [logfire_link](#5.3).

**Sources:** [logfire_mcp/main.py:62-74](), [README.md:22-25]()

## Function Signature and Registration

The `arbitrary_query` function is defined as an async function and registered as an MCP tool through the FastMCP framework.

```
async def arbitrary_query(
    ctx: Context[ServerSession, MCPState],
    query: str,
    age: Age,
) -> list[Any]
```

The function is registered in the `app_factory` function:

```
mcp.tool()(arbitrary_query)
```

**Function Location:** [logfire_mcp/main.py:62-74]()  
**Registration Location:** [logfire_mcp/main.py:160]()

## Parameters

The tool accepts two parameters:

| Parameter | Type | Constraints | Description |
|-----------|------|-------------|-------------|
| `query` | `str` | SQL string | The SQL query to execute against the DataFusion database. Must be valid DataFusion SQL syntax. |
| `age` | `Age` (int) | 0 ≤ age ≤ 10,080 (7 days) | Number of minutes to look back from the current time. Used to calculate `min_timestamp` for the query. |

The `Age` type is defined as an annotated integer with validation constraints:

```python
Age = Annotated[
    int,
    Field(
        ge=0,
        le=7 * DAY,  # 10,080 minutes
        description='Number of minutes to look back, e.g. 30 for last 30 minutes. Maximum allowed value is 7 days.',
    ),
    WithJsonSchema({'type': 'integer'}),
]
```

**Sources:** [logfire_mcp/main.py:64-65](), [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:19-20]()

## Execution Flow

The following diagram illustrates how `arbitrary_query` processes a request from invocation to response:

```mermaid
sequenceDiagram
    participant LLM as "LLM in MCP Client"
    participant Tool as "arbitrary_query"
    participant Context as "Context[ServerSession, MCPState]"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire API /query endpoint"
    participant DataFusion as "DataFusion SQL Engine"

    LLM->>Tool: "invoke(query, age)"
    Tool->>Context: "ctx.request_context.lifespan_context.logfire_client"
    Context-->>Tool: "logfire_client instance"
    Tool->>Tool: "datetime.now(UTC) - timedelta(minutes=age)"
    Tool->>Tool: "min_timestamp calculated"
    Tool->>Client: "query_json_rows(query, min_timestamp)"
    Client->>API: "POST with SQL query and min_timestamp"
    API->>DataFusion: "Execute SQL query with time filter"
    DataFusion-->>API: "Query result rows"
    API-->>Client: "JSON response {'rows': [...]}"
    Client-->>Tool: "result dict"
    Tool->>Tool: "result['rows']"
    Tool-->>LLM: "list[Any] of row data"
```

**Execution Steps:**

1. **Context Retrieval** [logfire_mcp/main.py:71](): The function retrieves the `AsyncLogfireQueryClient` from the lifespan context
2. **Timestamp Calculation** [logfire_mcp/main.py:72](): Computes `min_timestamp` by subtracting the `age` parameter from the current UTC time
3. **Query Execution** [logfire_mcp/main.py:73](): Calls `query_json_rows` on the client, passing the SQL query and `min_timestamp`
4. **Result Extraction** [logfire_mcp/main.py:74](): Extracts the `rows` key from the returned dictionary

**Sources:** [logfire_mcp/main.py:62-74]()

## Query Language and DataFusion

The `arbitrary_query` tool executes SQL queries using Apache DataFusion, a query engine with PostgreSQL-like syntax but distinct capabilities.

### DataFusion SQL Syntax

```mermaid
graph TB
    Query["SQL Query String"]
    Parser["DataFusion SQL Parser"]
    Optimizer["Query Optimizer"]
    Executor["Physical Plan Executor"]
    
    Tables["Available Tables:<br/>- records<br/>- metrics"]
    Schema["Schema Information<br/>from schema_reference tool"]
    
    Query-->Parser
    Schema-.->Query
    Parser-->Optimizer
    Optimizer-->Executor
    Tables-->Executor
    
    Executor-->Results["Query Results"]
    
    subgraph "Special Operators"
        JSON["JSON operators:<br/>-> accessor<br/>->> text accessor<br/>::type casting"]
    end
    
    Parser-.->JSON
```

### Key SQL Features

**Table Access:**
- `records` table: Contains spans and logs (OpenTelemetry data)
- `metrics` table: Contains metric data points

**JSON Column Access:**
The `attributes` column stores JSON data. Access nested fields using:
- `->` operator: Returns JSON type
- `->>` operator: Returns TEXT type
- Type casting: `(attributes->'cost')::float`

**Efficient Filters:**
Queries should filter on indexed columns when possible:
- `start_timestamp`: Time-based filtering
- `service_name`: Service identification
- `span_name`: Span type filtering  
- `metric_name`: Metric type filtering
- `trace_id`: Trace identification

**Sources:** [logfire_mcp/main.py:94-100](), [README.md:236]()

## Time Filtering Mechanism

The `age` parameter controls the time window for queries:

```mermaid
graph LR
    Now["datetime.now(UTC)"]
    Age["age parameter<br/>(minutes)"]
    Delta["timedelta(minutes=age)"]
    MinTime["min_timestamp"]
    
    Query["SQL Query"]
    Client["query_json_rows()"]
    
    Now-->Sub["-"]
    Delta-->Sub
    Age-->Delta
    Sub-->MinTime
    
    Query-->Client
    MinTime-->Client
    
    Client-->API["Logfire API applies<br/>min_timestamp filter"]
```

The `min_timestamp` parameter is automatically applied by the `AsyncLogfireQueryClient` to filter results. This ensures that only data from the specified time window is returned, even if the SQL query itself doesn't include a time filter.

**Sources:** [logfire_mcp/main.py:72-73]()

## Return Format

The function returns `list[Any]`, where each element represents a row from the query result.

### Return Value Structure

```python
[
    {
        "column1": value1,
        "column2": value2,
        ...
    },
    {
        "column1": value1,
        "column2": value2,
        ...
    }
]
```

Each row is a dictionary with column names as keys. The column names and types depend on the SQL query's SELECT clause.

**Sources:** [logfire_mcp/main.py:66](), [logfire_mcp/main.py:74]()

## Example Queries

The following examples demonstrate common query patterns:

### Example 1: Recent Errors by Service

**MCP Tool Invocation:**
```json
{
  "name": "arbitrary_query",
  "arguments": {
    "query": "SELECT trace_id, message, created_at, attributes->>'service.name' as service FROM records WHERE severity_text = 'ERROR' ORDER BY created_at DESC LIMIT 10",
    "age": 1440
  }
}
```

**Query Breakdown:**
- `attributes->>'service.name'`: Extracts service name from JSON attributes as text
- `severity_text = 'ERROR'`: Filters for error-level records
- `age: 1440`: Looks back 24 hours (1440 minutes)

**Sources:** [README.md:232-239]()

### Example 2: Exception Type Aggregation

```sql
SELECT 
    exception_type,
    COUNT(*) as count,
    attributes->>'service.name' as service
FROM records
WHERE is_exception = true
GROUP BY exception_type, attributes->>'service.name'
ORDER BY count DESC
LIMIT 20
```

### Example 3: Span Duration Analysis

```sql
SELECT 
    span_name,
    AVG(span_duration) as avg_duration_ns,
    MAX(span_duration) as max_duration_ns,
    COUNT(*) as span_count
FROM records
WHERE span_name IS NOT NULL
GROUP BY span_name
ORDER BY avg_duration_ns DESC
LIMIT 50
```

### Example 4: JSON Attribute with Type Casting

```sql
SELECT 
    trace_id,
    message,
    (attributes->'http.status_code')::int as status_code,
    (attributes->'response.size')::float as response_bytes
FROM records
WHERE (attributes->'http.status_code')::int >= 400
ORDER BY created_at DESC
LIMIT 100
```

**Sources:** [README.md:232-249]()

## Error Handling and Limitations

The `arbitrary_query` tool has several constraints and potential error scenarios:

### Parameter Constraints

| Constraint | Validation | Error Behavior |
|------------|------------|----------------|
| `age` maximum | 7 days (10,080 minutes) | Pydantic validation error before execution |
| `age` minimum | 0 minutes | Pydantic validation error before execution |
| SQL syntax | DataFusion-compatible SQL | API returns error response |

### Common Error Scenarios

```mermaid
graph TB
    Input["Query Input"]
    
    AgeCheck{"age within<br/>0-10080?"}
    SQLValid{"Valid DataFusion<br/>SQL syntax?"}
    TableExists{"Tables/columns<br/>exist?"}
    TypeValid{"Type casting<br/>valid?"}
    
    Input-->AgeCheck
    AgeCheck-->|No|ValidationErr["Pydantic ValidationError"]
    AgeCheck-->|Yes|SQLValid
    
    SQLValid-->|No|ParseErr["SQL Parse Error<br/>from API"]
    SQLValid-->|Yes|TableExists
    
    TableExists-->|No|NotFoundErr["Table/Column Not Found<br/>Error from API"]
    TableExists-->|Yes|TypeValid
    
    TypeValid-->|No|TypeError["Type Casting Error<br/>from API"]
    TypeValid-->|Yes|Success["Successful Query<br/>Returns list[Any]"]
```

### Limitations

1. **Time Window:** Maximum lookback period is 7 days
2. **Query Timeout:** Long-running queries may timeout at the API level
3. **Result Size:** Large result sets may be truncated or cause performance issues
4. **Schema Dependencies:** Query must match the actual schema (use `schema_reference` tool for current schema)
5. **Read-Only:** Only SELECT queries are supported; no INSERT, UPDATE, or DELETE operations

**Sources:** [logfire_mcp/main.py:24-32](), [logfire_mcp/main.py:62-74]()

## Integration with Other Tools

The `arbitrary_query` tool works in conjunction with other logfire-mcp tools:

```mermaid
graph TB
    SchemaRef["schema_reference tool"]
    ArbQuery["arbitrary_query tool"]
    LogfireLink["logfire_link tool"]
    FindExc["find_exceptions_in_file tool"]
    
    SchemaRef-->|"provides schema<br/>information"|ArbQuery
    ArbQuery-->|"returns trace_id<br/>in results"|LogfireLink
    FindExc-->|"specialized case<br/>of"|ArbQuery
    
    LLM["LLM Decision Making"]
    
    LLM-->|"1. Get schema"|SchemaRef
    LLM-->|"2. Construct query"|ArbQuery
    LLM-->|"3. Generate UI link"|LogfireLink
    
    subgraph "Typical Workflow"
        SchemaRef
        ArbQuery
        LogfireLink
    end
```

### Relationship to Other Tools

| Tool | Relationship | Usage Pattern |
|------|--------------|---------------|
| `schema_reference` | Prerequisite | LLM typically calls `schema_reference` before constructing complex queries to understand available tables and columns |
| `logfire_link` | Post-processing | Results containing `trace_id` can be passed to `logfire_link` to generate UI links |
| `find_exceptions_in_file` | Specialized variant | The `find_exceptions_in_file` tool is essentially a pre-built query pattern that could be replicated with `arbitrary_query` |

### Tool Invocation Pattern

1. **Schema Discovery:** LLM invokes `schema_reference` to understand database structure
2. **Query Construction:** LLM constructs SQL query based on user requirements and schema
3. **Query Execution:** LLM invokes `arbitrary_query` with constructed SQL
4. **Link Generation:** For results containing trace IDs, LLM invokes `logfire_link` to provide user-friendly UI links

**Sources:** [logfire_mcp/main.py:77-131](), [logfire_mcp/main.py:133-147](), [logfire_mcp/main.py:35-59](), [logfire_mcp/main.py:158-162]()

## Implementation Details

The `arbitrary_query` function relies on several core components:

### Context and State Management

The function receives a `Context[ServerSession, MCPState]` object:

```
ctx: Context[ServerSession, MCPState]
```

- **ServerSession:** MCP protocol session management
- **MCPState:** Application state containing the `AsyncLogfireQueryClient` instance

The client is retrieved via:
```python
logfire_client = ctx.request_context.lifespan_context.logfire_client
```

**Sources:** [logfire_mcp/main.py:63](), [logfire_mcp/main.py:71](), [logfire_mcp/main.py:14-16]()

### AsyncLogfireQueryClient Integration

The tool delegates query execution to `AsyncLogfireQueryClient.query_json_rows()`:

```mermaid
graph LR
    ArbQuery["arbitrary_query"]
    Method["query_json_rows()"]
    HTTP["HTTP POST Request"]
    API["Logfire Query API"]
    
    ArbQuery-->|"passes query<br/>and min_timestamp"|Method
    Method-->|"constructs request"|HTTP
    HTTP-->|"authenticated<br/>with read token"|API
    API-->|"returns JSON"|Method
    Method-->|"returns dict<br/>with 'rows' key"|ArbQuery
```

The `query_json_rows` method:
1. Authenticates using the read token from `MCPState`
2. Sends the SQL query and `min_timestamp` to the Logfire API
3. Receives JSON response containing query results
4. Returns a dictionary with at minimum a `rows` key containing the result rows

**Sources:** [logfire_mcp/main.py:73](), [logfire_mcp/main.py:150-164]()

---

# Page: logfire_link

# logfire_link

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)
- [tests/test_logfire_link.py](tests/test_logfire_link.py)

</details>



## Purpose and Scope

This page documents the `logfire_link` tool, which generates web links to view specific traces in the Pydantic Logfire UI. This tool is one of four tools exposed by the logfire-mcp server and is designed to bridge the gap between trace IDs found in query results and the visual trace explorer in the Logfire web interface.

For information about executing queries to find traces, see [arbitrary_query](#5.2) and [find_exceptions_in_file](#5.1). For database schema information, see [schema_reference](#5.4).

## Overview

The `logfire_link` tool converts a trace ID into a clickable URL that navigates directly to that trace in the Logfire web UI. When an LLM discovers interesting traces through other tools like `find_exceptions_in_file` or `arbitrary_query`, it can use `logfire_link` to provide users with direct access to the full trace visualization, including spans, metrics, and detailed attributes.

The tool performs the following operations:
1. Accepts a trace ID as a string parameter
2. Queries the Logfire API to retrieve organization and project context
3. Constructs a properly formatted URL with query parameters
4. Returns the URL as a string that can be presented to the user

**Key Characteristics:**
- No time range filtering (unlike query tools)
- Requires only a trace ID
- Automatically discovers organization and project information from the read token
- Returns a single string URL

Sources: [logfire_mcp/main.py:133-148](), [README.md:27-29]()

## Implementation Details

The `logfire_link` function is implemented as an async function that follows the FastMCP tool pattern, accepting a `Context` parameter and a `trace_id` string.

### Function Signature

```python
async def logfire_link(
    ctx: Context[ServerSession, MCPState],
    trace_id: Annotated[str, Field(description='The trace ID to link to.')],
) -> str
```

The function is decorated with `@mcp.tool()` during registration in `app_factory` at [logfire_mcp/main.py:161]().

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `ctx.request_context.lifespan_context.logfire_client` | `AsyncLogfireQueryClient` | HTTP client for Logfire API requests |
| `trace_id` | `str` | The OpenTelemetry trace ID to link to |
| `ReadTokenInfo` | `TypedDict` | Type definition for API response structure |
| `client.base_url` | `URL` | Base URL for Logfire API (configurable for self-hosted) |

Sources: [logfire_mcp/main.py:133-148](), [logfire_mcp/main.py:167-173]()

## Data Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM / MCP Client"
    participant Tool as "logfire_link"
    participant Client as "AsyncLogfireQueryClient"
    participant API as "Logfire API<br/>/v1/read-token-info"
    
    LLM->>Tool: "call_tool('logfire_link',<br/>{'trace_id': '01...28'})"
    Tool->>Client: "client.get('/v1/read-token-info')"
    Client->>API: "GET /v1/read-token-info<br/>Authorization: Bearer token"
    API-->>Client: "{'organization_name': 'logfire',<br/>'project_name': 'gateway', ...}"
    Client-->>Tool: "response.json()"
    Tool->>Tool: "Extract organization_name<br/>and project_name"
    Tool->>Tool: "Construct URL:<br/>base_url + org/project<br/>+ query param"
    Tool-->>LLM: "TextContent(text=<br/>'https://logfire-us...q=trace_id=...')"
```

Sources: [logfire_mcp/main.py:133-148](), [tests/test_logfire_link.py:8-16]()

## API Interaction

The tool makes a single HTTP GET request to retrieve token metadata:

### Read Token Info Endpoint

**Request:** `GET /v1/read-token-info`

**Response Structure:** The API returns a `ReadTokenInfo` object with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `token_id` | `str` | Unique identifier for the read token |
| `organization_id` | `str` | Organization UUID |
| `project_id` | `str` | Project UUID |
| `organization_name` | `str` | Human-readable organization name used in URLs |
| `project_name` | `str` | Human-readable project name used in URLs |

The function specifically extracts `organization_name` and `project_name` at [logfire_mcp/main.py:141-142]() to construct the URL path.

Sources: [logfire_mcp/main.py:139-142](), [logfire_mcp/main.py:167-173]()

## URL Construction

```mermaid
graph LR
    BaseURL["client.base_url<br/>(e.g., https://logfire-us.pydantic.dev)"]
    OrgProj["organization_name/project_name<br/>(e.g., logfire/gateway)"]
    QueryParam["q=trace_id='...'<br/>(URL-encoded)"]
    FinalURL["Final URL"]
    
    BaseURL -->|"join()"| OrgProj
    OrgProj -->|"copy_add_param()"| QueryParam
    QueryParam --> FinalURL
    
    FinalURL -.->|"Example"| Example["https://logfire-us.pydantic.dev/<br/>logfire/gateway?<br/>q=trace_id%3D%27019837...%27"]
```

The URL construction process at [logfire_mcp/main.py:144-147]() uses three operations:

1. **Path Joining:** `url.join(f'{organization_name}/{project_name}')` - Appends the organization and project path segments to the base URL
2. **Query Parameter Addition:** `url.copy_add_param('q', f"trace_id='{trace_id}'")` - Adds the trace filter as a query parameter
3. **String Conversion:** `str(url)` - Converts the URL object to a string for the tool response

The `q` parameter contains a filter expression in Logfire's query language: `trace_id='<trace_id>'`. This expression is automatically URL-encoded.

Sources: [logfire_mcp/main.py:144-147](), [tests/test_logfire_link.py:11-15]()

## Example Usage

### Tool Invocation

```json
{
  "name": "logfire_link",
  "arguments": {
    "trace_id": "019837e6ba8ab0ede383b398b6706f28"
  }
}
```

### Response

The tool returns a `TextContent` object with the generated URL:

```json
{
  "content": [
    {
      "type": "text",
      "text": "https://logfire-us.pydantic.dev/logfire/gateway?q=trace_id%3D%27019837e6ba8ab0ede383b398b6706f28%27"
    }
  ]
}
```

Sources: [tests/test_logfire_link.py:8-16](), [README.md:27-29]()

## Typical Workflow

```mermaid
graph TD
    Query["LLM executes<br/>find_exceptions_in_file"]
    Results["Results contain trace_ids"]
    LinkTool["LLM calls logfire_link<br/>for specific trace_id"]
    URL["URL generated"]
    User["User clicks link<br/>to view trace in UI"]
    
    Query --> Results
    Results --> LinkTool
    LinkTool --> URL
    URL --> User
    
    Results -.->|"Example trace_id"| TraceID["trace_id:<br/>'019837e6ba8ab0ede383b398b6706f28'"]
    TraceID -.-> LinkTool
```

The `logfire_link` tool is typically used in combination with other query tools:

1. **Discovery Phase:** The LLM uses `find_exceptions_in_file` or `arbitrary_query` to identify traces of interest
2. **Link Generation:** For traces that need deeper investigation, the LLM calls `logfire_link` with the trace ID
3. **User Navigation:** The generated link is presented to the user, who can click it to open the full trace visualization

Sources: [logfire_mcp/main.py:35-59](), [logfire_mcp/main.py:133-148]()

## Base URL Configuration

The tool respects the `LOGFIRE_BASE_URL` configuration for self-hosted Logfire instances. The base URL is stored in `logfire_client.client.base_url` and is configurable via:

- Environment variable: `LOGFIRE_BASE_URL`
- CLI argument: `--base-url`

For SaaS users, the default base URL is `https://logfire-us.pydantic.dev`. Self-hosted users must configure this to point to their deployment.

Sources: [logfire_mcp/main.py:144](), [README.md:81-94]()

## Error Handling

The tool relies on the `AsyncLogfireQueryClient` for error handling. Potential failure scenarios include:

- **Invalid Read Token:** If the read token is invalid or expired, the `/v1/read-token-info` request will fail with an HTTP error
- **Network Errors:** Connection failures to the Logfire API will raise exceptions
- **Invalid Trace ID Format:** The tool accepts any string as a trace ID and constructs a valid URL regardless; invalid trace IDs will result in "no results" in the Logfire UI

The FastMCP framework automatically converts exceptions into appropriate MCP error responses.

Sources: [logfire_mcp/main.py:138-140]()

## Integration Points

### MCP Protocol

The tool is registered with FastMCP at [logfire_mcp/main.py:161]() and exposed to MCP clients as a callable tool. The tool conforms to the MCP tool specification by:

- Accepting structured parameters (trace_id)
- Returning `TextContent` response format
- Using async execution model
- Accessing shared state through `Context[ServerSession, MCPState]`

### AsyncLogfireQueryClient

The tool accesses the client through the context path: `ctx.request_context.lifespan_context.logfire_client`. This client is initialized in the lifespan context at [logfire_mcp/main.py:150-156]() and provides both the HTTP client (`client.client`) and base URL configuration.

Sources: [logfire_mcp/main.py:138](), [logfire_mcp/main.py:161](), [logfire_mcp/main.py:150-157]()

---

# Page: schema_reference

# schema_reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [logfire_mcp/main.py](logfire_mcp/main.py)
- [tests/test_schema_reference.py](tests/test_schema_reference.py)

</details>



This page documents the `schema_reference` tool, which provides comprehensive schema information for the Logfire DataFusion database. This tool is essential for understanding the available tables, columns, and data types when constructing SQL queries.

For information about executing custom SQL queries using this schema, see [arbitrary_query](#5.2). For information about pre-built queries for exception analysis, see [find_exceptions_in_file](#5.1).

## Purpose and Scope

The `schema_reference` tool retrieves and formats the complete database schema for Logfire's DataFusion query engine. It provides:

- All available tables (`records` for spans/logs, `metrics` for metrics)
- Complete column definitions with data types
- Nullability constraints
- Column descriptions explaining the purpose of each field
- SQL DDL (Data Definition Language) statements in a format compatible with DataFusion

This tool requires no parameters and returns the schema as formatted SQL CREATE TABLE statements.

**Sources:** [logfire_mcp/main.py:77-131](), [README.md:31]()

## Tool Signature

```python
async def schema_reference(ctx: Context[ServerSession, MCPState]) -> str
```

The tool is registered as an MCP tool in the FastMCP application and can be invoked by LLM clients without any arguments.

**Parameters:** None

**Return Type:** `str` - SQL DDL statements representing the complete database schema

**Sources:** [logfire_mcp/main.py:77]()

## Execution Flow

```mermaid
graph TB
    LLM["LLM Client"]
    TOOL["schema_reference<br/>function"]
    CTX["Context[ServerSession, MCPState]"]
    CLIENT["AsyncLogfireQueryClient"]
    API["Logfire API<br/>/v1/schemas"]
    CONVERT["schema_to_sql<br/>converter"]
    RESULT["SQL DDL<br/>CREATE TABLE statements"]
    
    LLM -->|"invokes tool<br/>(no parameters)"| TOOL
    TOOL -->|"extracts client from"| CTX
    CTX -->|"provides"| CLIENT
    TOOL -->|"GET request"| API
    API -->|"JSON schema response"| TOOL
    TOOL -->|"converts via"| CONVERT
    CONVERT -->|"generates"| RESULT
    RESULT -->|"returns to"| LLM
```

**Sources:** [logfire_mcp/main.py:77-131]()

## Implementation Details

The `schema_reference` function performs the following operations:

1. **Client Extraction**: Retrieves the `AsyncLogfireQueryClient` from the request context [logfire_mcp/main.py:102]()
2. **API Request**: Makes a GET request to `/v1/schemas` endpoint [logfire_mcp/main.py:103]()
3. **JSON Parsing**: Parses the JSON response containing schema metadata [logfire_mcp/main.py:104]()
4. **Schema Conversion**: Transforms JSON schema to SQL DDL format via `schema_to_sql` helper [logfire_mcp/main.py:106-129]()
5. **DDL Generation**: Constructs CREATE TABLE statements with column definitions, types, and comments [logfire_mcp/main.py:125]()

### Schema Conversion Logic

The `schema_to_sql` helper function (defined inside `schema_reference`) processes the JSON schema:

```mermaid
graph LR
    JSON["JSON Schema<br/>{tables: [...]}"]
    TABLES["For each table"]
    COLS["For each column"]
    DEF["Build column definition"]
    COMMENTS["Add descriptions<br/>as SQL comments"]
    CREATE["CREATE TABLE statement"]
    
    JSON --> TABLES
    TABLES --> COLS
    COLS --> DEF
    DEF --> COMMENTS
    COMMENTS --> CREATE
```

For each column, the converter:
- Extracts the column name [logfire_mcp/main.py:112]()
- Determines the data type [logfire_mcp/main.py:113]()
- Checks nullability constraints [logfire_mcp/main.py:114]()
- Includes inline comments for descriptions [logfire_mcp/main.py:115]()
- Appends NOT NULL constraints when applicable [logfire_mcp/main.py:118-119]()

**Sources:** [logfire_mcp/main.py:106-129]()

## Database Schema Structure

The Logfire DataFusion database contains two primary tables:

### Records Table

The `records` table stores OpenTelemetry spans and logs. This is the primary table for trace analysis.

```mermaid
graph TB
    RECORDS["records table"]
    
    ID_COLS["Identifiers"]
    TIME_COLS["Timestamps"]
    SPAN_COLS["Span Data"]
    EXC_COLS["Exception Data"]
    HTTP_COLS["HTTP Data"]
    OTEL_COLS["OpenTelemetry Metadata"]
    SVC_COLS["Service Information"]
    
    RECORDS --> ID_COLS
    RECORDS --> TIME_COLS
    RECORDS --> SPAN_COLS
    RECORDS --> EXC_COLS
    RECORDS --> HTTP_COLS
    RECORDS --> OTEL_COLS
    RECORDS --> SVC_COLS
    
    ID_COLS --> trace_id
    ID_COLS --> span_id
    ID_COLS --> parent_span_id
    
    TIME_COLS --> created_at
    TIME_COLS --> start_timestamp
    TIME_COLS --> end_timestamp
    TIME_COLS --> duration
    
    SPAN_COLS --> span_name
    SPAN_COLS --> message
    SPAN_COLS --> kind
    SPAN_COLS --> level
    
    EXC_COLS --> is_exception
    EXC_COLS --> exception_type
    EXC_COLS --> exception_message
    EXC_COLS --> exception_stacktrace
    
    HTTP_COLS --> http_method
    HTTP_COLS --> http_route
    HTTP_COLS --> http_response_status_code
    HTTP_COLS --> url_full
    HTTP_COLS --> url_path
    
    OTEL_COLS --> otel_status_code
    OTEL_COLS --> otel_events
    OTEL_COLS --> otel_links
    OTEL_COLS --> attributes
    
    SVC_COLS --> service_name
    SVC_COLS --> service_namespace
    SVC_COLS --> service_version
```

**Key Columns:**

| Column Group | Example Columns | Purpose |
|-------------|----------------|---------|
| Identifiers | `trace_id`, `span_id`, `parent_span_id` | Link spans within traces |
| Timestamps | `created_at`, `start_timestamp`, `end_timestamp`, `duration` | Time-based filtering and analysis |
| Span Metadata | `span_name`, `message`, `kind`, `level` | Span classification and content |
| Exceptions | `is_exception`, `exception_type`, `exception_message`, `exception_stacktrace` | Exception analysis |
| HTTP Context | `http_method`, `http_route`, `http_response_status_code` | HTTP request analysis |
| Service Info | `service_name`, `service_namespace`, `service_version` | Service identification |
| OpenTelemetry | `attributes`, `otel_events`, `otel_links`, `otel_resource_attributes` | Raw OTEL data |

**Sources:** [tests/test_schema_reference.py:17-62]()

### Metrics Table

The `metrics` table stores OpenTelemetry metrics data including histograms, gauges, and counters.

**Key Columns:**

| Column Group | Example Columns | Purpose |
|-------------|----------------|---------|
| Metric Identity | `metric_name`, `metric_type`, `metric_description` | Metric classification |
| Timestamps | `created_at`, `start_timestamp`, `recorded_timestamp` | Time-series analysis |
| Scalar Values | `scalar_value`, `unit` | Simple metric values |
| Histograms | `histogram_count`, `histogram_sum`, `histogram_explicit_bounds`, `histogram_bucket_counts` | Distribution metrics |
| Exponential Histograms | `exp_histogram_scale`, `exp_histogram_positive_bucket_counts`, `exp_histogram_negative_bucket_counts` | High-resolution distributions |
| Aggregation | `aggregation_temporality`, `is_monotonic` | Aggregation metadata |
| Service Info | `service_name`, `service_namespace`, `service_version` | Service identification |

**Sources:** [tests/test_schema_reference.py:64-106]()

## Return Value Format

The tool returns a string containing SQL DDL statements. Each CREATE TABLE statement includes:

1. **Table Name**: The name of the table (`records` or `metrics`)
2. **Column Definitions**: One per line, indented for readability
3. **Data Types**: DataFusion-compatible SQL types (TEXT, INTEGER, BOOLEAN, DOUBLE PRECISION, arrays, etc.)
4. **Constraints**: NOT NULL constraints where applicable
5. **Comments**: Inline SQL comments (`-- description`) explaining each column's purpose

**Example Output Structure:**

```
CREATE TABLE records (
    attributes TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    trace_id TEXT NOT NULL,
    span_id TEXT NOT NULL,
    message TEXT NOT NULL,
    -- ... more columns
);

CREATE TABLE metrics (
    metric_name TEXT NOT NULL,
    metric_type TEXT NOT NULL,
    scalar_value DOUBLE PRECISION,
    -- ... more columns
);
```

The format is designed to be:
- Human-readable for LLMs to understand the schema
- Copy-paste ready for SQL query construction
- Self-documenting with inline comments

**Sources:** [tests/test_schema_reference.py:12-110](), [logfire_mcp/main.py:125]()

## Usage Notes from Docstring

The function docstring [logfire_mcp/main.py:78-101]() provides important guidance for using the schema:

### SQL Syntax

The Logfire database uses **Apache DataFusion** as its query engine, which provides SQL syntax similar to PostgreSQL but with some differences. Users should be aware that while the syntax looks like Postgres, the underlying engine has different capabilities and optimization strategies.

### JSON Field Access

To access nested JSON fields in columns like `attributes`:

- Use `->` operator for JSON navigation: `attributes->'cost'`
- Use `->>` operator for text extraction: `attributes->>'service.name'`
- May require type casting: `(attributes->'cost')::float + 10`

### Query Optimization

The docstring recommends applying filters to improve query performance:

**Efficient Filter Columns:**
- `start_timestamp` - Time-based filtering
- `service_name` - Service identification
- `span_name` - Span type filtering
- `metric_name` - Metric type filtering
- `trace_id` - Specific trace lookup

These columns are likely indexed or partitioned for efficient querying.

**Sources:** [logfire_mcp/main.py:94-100]()

## Integration with MCP Application

The `schema_reference` tool is registered in the FastMCP application:

```mermaid
graph LR
    FACTORY["app_factory"]
    FASTMCP["FastMCP instance"]
    TOOL["schema_reference<br/>function"]
    REGISTRATION["mcp.tool()"]
    
    FACTORY -->|"creates"| FASTMCP
    FACTORY -->|"registers via"| REGISTRATION
    REGISTRATION -->|"wraps"| TOOL
    TOOL -->|"added to"| FASTMCP
```

The registration occurs at [logfire_mcp/main.py:162]() as part of the application initialization sequence. The tool is made available to all connected MCP clients without requiring any configuration beyond the read token authentication.

**Sources:** [logfire_mcp/main.py:150-164]()

## Usage Patterns

### Discovering Available Data

Before constructing queries with `arbitrary_query`, LLMs should invoke `schema_reference` to understand:

1. **Available tables**: What data sources exist
2. **Column names**: What fields can be queried
3. **Data types**: How to construct type-safe queries
4. **Column semantics**: What each field represents

### Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant LLM
    participant SchemaRef as schema_reference
    participant ArbQuery as arbitrary_query
    
    User->>LLM: "Show me recent errors"
    LLM->>SchemaRef: Invoke (no params)
    SchemaRef-->>LLM: SQL schema with records table
    Note over LLM: Learns about is_exception,<br/>exception_type, created_at columns
    LLM->>ArbQuery: SELECT * FROM records<br/>WHERE is_exception = true<br/>ORDER BY created_at DESC LIMIT 10
    ArbQuery-->>LLM: Query results
    LLM-->>User: Formatted error report
```

### Query Construction Guidance

The schema information enables LLMs to:

- Validate column names before querying
- Understand nullable vs non-nullable constraints
- Choose appropriate data types for comparisons
- Navigate JSON fields using the correct operators
- Select efficient filter columns for performance

**Sources:** [logfire_mcp/main.py:77-101](), [README.md:22-26]()

## Testing

The tool is tested in [tests/test_schema_reference.py:9-110](). The test:

1. Invokes the tool via MCP client session
2. Captures the returned SQL DDL
3. Uses `inline-snapshot` to verify the exact schema structure
4. Uses `pytest-recording` (VCR cassettes) to replay HTTP responses

This ensures the schema conversion logic produces stable, correct output.

**Sources:** [tests/test_schema_reference.py:1-110]()

## Related Tools

- **[arbitrary_query](#5.2)**: Uses the schema information from this tool to construct and execute custom SQL queries
- **[find_exceptions_in_file](#5.1)**: Pre-built query that operates on the `records` table schema
- **[logfire_link](#5.3)**: Generates UI links for trace IDs found in query results

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide is for developers who want to contribute to or modify the logfire-mcp codebase. It covers the development environment setup, testing infrastructure, code quality tooling, and documentation workflows.

For information about installing and using logfire-mcp as an end user, see [Getting Started](#2). For details about the internal architecture, see [Architecture](#4).

## Overview

The logfire-mcp project uses modern Python tooling to maintain code quality and developer productivity. The development workflow is built around four key components:

1. **Environment Management**: Using `uv` for fast, reproducible dependency resolution
2. **Testing**: Using `pytest` with VCR cassettes for deterministic HTTP replay
3. **Code Quality**: Using `ruff` for linting/formatting and `pyright` for type checking
4. **Documentation**: Using Jinja templates for dynamic README generation

```mermaid
graph TB
    subgraph "Development Entry Points"
        MAKE[Makefile<br/>Task Automation]
        PRECOMMIT[.pre-commit-config.yaml<br/>Git Hooks]
    end
    
    subgraph "Core Tools"
        UV[uv<br/>Package Manager]
        PYTEST[pytest<br/>Test Runner]
        RUFF[ruff<br/>Linter/Formatter]
        PYRIGHT[pyright<br/>Type Checker]
        JINJA[Jinja2<br/>Template Engine]
    end
    
    subgraph "Configuration Files"
        PYPROJECT[pyproject.toml<br/>Project Metadata]
        UVLOCK[uv.lock<br/>Locked Dependencies]
    end
    
    subgraph "Source Artifacts"
        SRC[logfire_mcp/*.py]
        TESTS[tests/*.py]
        TEMPLATE[README.md.jinja]
    end
    
    MAKE -->|orchestrates| UV
    MAKE -->|runs| PYTEST
    MAKE -->|runs| RUFF
    MAKE -->|runs| PYRIGHT
    
    PRECOMMIT -->|triggers| RUFF
    PRECOMMIT -->|triggers| PYRIGHT
    
    UV -->|reads| PYPROJECT
    UV -->|generates| UVLOCK
    PYTEST -->|tests| SRC
    PYTEST -->|executes| TESTS
    RUFF -->|formats/lints| SRC
    RUFF -->|formats/lints| TESTS
    PYRIGHT -->|type-checks| SRC
    JINJA -->|renders| TEMPLATE
    
    style PYPROJECT fill:#f9f9f9
    style MAKE fill:#f9f9f9
```

**Diagram: Development Toolchain Architecture**

Sources: [Makefile:1-50](), [pyproject.toml:1-81]()

## Development Workflow

The typical development cycle follows this pattern:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant UV as uv
    participant PreCommit as pre-commit
    participant Tests as pytest
    participant CI as GitHub Actions
    
    Dev->>UV: make install
    UV->>UV: uv sync --frozen
    UV->>PreCommit: pre-commit install
    
    Dev->>Dev: Make code changes
    Dev->>Dev: git commit
    
    PreCommit->>PreCommit: Run ruff format
    PreCommit->>PreCommit: Run ruff check
    PreCommit->>PreCommit: Run pyright
    
    alt Hooks Pass
        PreCommit-->>Dev: Commit allowed
        Dev->>CI: git push
        CI->>CI: Run lint job
        CI->>Tests: Run test job (3.11-3.13)
        CI->>CI: Build artifacts
    else Hooks Fail
        PreCommit-->>Dev: Commit blocked
        Dev->>Dev: Fix issues
    end
```

**Diagram: Development Commit Flow**

Sources: [Makefile:12-14](), [Makefile:36-36]()

## Key Development Commands

The `Makefile` provides convenient targets for all development tasks. These commands use `uv run` to execute tools within the project's virtual environment without manual activation:

| Command | Purpose | Makefile Target |
|---------|---------|-----------------|
| `make install` | Install dependencies and pre-commit hooks | [Makefile:12-14]() |
| `make format` | Auto-format code with ruff | [Makefile:17-19]() |
| `make lint` | Check code style without modifications | [Makefile:22-24]() |
| `make typecheck` | Run pyright type checker | [Makefile:27-29]() |
| `make test` | Run pytest test suite | [Makefile:32-33]() |
| `make all` | Run format, lint, typecheck, and test | [Makefile:36-36]() |

The `make all` target represents the complete validation pipeline that mirrors CI checks.

Sources: [Makefile:1-50]()

## Tool Configuration

All development tools are configured through `pyproject.toml`:

```mermaid
graph LR
    subgraph "pyproject.toml Configuration"
        BUILD["[build-system]<br/>hatchling<br/>uv-dynamic-versioning"]
        PROJECT["[project]<br/>name, version<br/>dependencies"]
        DEPS["[dependency-groups]<br/>dev dependencies"]
        RUFF_CONF["[tool.ruff]<br/>line-length: 120<br/>select/ignore rules"]
        SNAPSHOT["[tool.inline-snapshot]<br/>format-command"]
    end
    
    BUILD --> HATCH[hatchling]
    BUILD --> UVDYN[uv-dynamic-versioning]
    PROJECT --> RUNTIME[Runtime deps:<br/>logfire>=3.7.1<br/>mcp[cli]>=1.10.0<br/>python-dotenv>=1.1.1]
    DEPS --> DEV[Dev deps:<br/>ruff, pyright<br/>pytest-recording<br/>inline-snapshot]
    RUFF_CONF --> RUFF_TOOL[ruff tool]
    SNAPSHOT --> INLINE[inline-snapshot]
    
    style BUILD fill:#f9f9f9
    style RUFF_CONF fill:#f9f9f9
```

**Diagram: pyproject.toml Configuration Sections**

Key configuration highlights:

- **Line length**: 120 characters ([pyproject.toml:54-54]())
- **Quote style**: Single quotes for inline, double for multiline ([pyproject.toml:67-67]())
- **Python requirement**: `>=3.11` ([pyproject.toml:22-22]())
- **Ruff rules**: Extended select includes Q, RUF100, C90, UP, I, TID251 ([pyproject.toml:57-65]())

Sources: [pyproject.toml:1-81]()

## Dependency Management with uv

The project uses `uv` for dependency management, which provides:

1. **Fast resolution**: Rust-based resolver for quick dependency calculations
2. **Reproducible builds**: `uv.lock` pins exact versions across all platforms
3. **Workspaces**: Support for development dependencies separate from runtime

The dependency resolution flow:

```mermaid
graph TB
    PYPROJECT[pyproject.toml<br/>declares dependencies]
    RESOLVE[uv resolve<br/>dependency resolution]
    LOCK[uv.lock<br/>locked versions]
    SYNC[uv sync<br/>install packages]
    VENV[.venv/<br/>virtual environment]
    
    PYPROJECT -->|input| RESOLVE
    RESOLVE -->|generates| LOCK
    LOCK -->|input| SYNC
    SYNC -->|creates| VENV
    
    PYPROJECT -.->|changes trigger| RESOLVE
    
    style LOCK fill:#f9f9f9
    style VENV fill:#f9f9f9
```

**Diagram: uv Dependency Management Flow**

The `--frozen` flag in `make install` ensures that `uv.lock` is not modified, using only pre-resolved dependencies for reproducibility.

Sources: [Makefile:13-13](), [pyproject.toml:33-33](), [pyproject.toml:44-51]()

## Pre-commit Hooks

The pre-commit framework runs automated checks before each commit. Configuration is stored in `.pre-commit-config.yaml` (referenced but not shown in source files). The hooks enforce:

- **Code formatting**: Ensures consistent style via `ruff format`
- **Linting**: Catches common issues via `ruff check`  
- **Type checking**: Validates type annotations via `pyright`

These checks prevent commits that would fail CI, providing fast feedback during development.

Sources: [Makefile:8-9](), [Makefile:14-14]()

## Next Steps

For detailed information on specific development topics, see:

- **[Development Environment Setup](#6.1)**: Complete instructions for setting up uv, pre-commit, and dependencies
- **[Running Tests](#6.2)**: Understanding the test infrastructure, fixtures, and VCR cassettes
- **[Code Quality and Linting](#6.3)**: Deep dive into ruff and pyright configuration and usage
- **[Documentation Generation](#6.4)**: How the README.md is dynamically generated from templates

For information about the CI/CD pipeline and release process, see [CI/CD and Publishing](#8).

Sources: [Makefile:1-50](), [pyproject.toml:1-81]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document explains how to configure a local development environment for contributing to or modifying the logfire-mcp codebase. It covers installing dependencies with `uv`, configuring pre-commit hooks, and verifying the environment is correctly set up.

For information about running tests after setup, see [Running Tests](#6.2). For details on code quality tools and their usage, see [Code Quality and Linting](#6.3).

## Prerequisites

Before setting up the development environment, ensure the following tools are installed on your system:

| Tool | Minimum Version | Purpose | Installation Guide |
|------|----------------|---------|-------------------|
| Python | 3.11+ | Runtime interpreter | https://www.python.org/downloads/ |
| uv | Latest | Package manager and build tool | https://docs.astral.sh/uv/getting-started/installation/ |
| pre-commit | Latest | Git hook manager | https://pre-commit.com/ |
| Git | 2.x+ | Version control | https://git-scm.com/downloads |

The Python version requirement is defined in [pyproject.toml:22]() as `requires-python = ">=3.11"`. The project is tested against Python 3.11, 3.12, and 3.13 in continuous integration [pyproject.toml:29-31]().

**Sources:** [pyproject.toml:22](), [Makefile:4-9]()

## Development Environment Overview

```mermaid
graph TB
    subgraph "Developer Workstation"
        GIT["git clone<br/>pydantic/logfire-mcp"]
        UV["uv<br/>(Package Manager)"]
        PRECOMMIT["pre-commit<br/>(Git Hook Manager)"]
    end
    
    subgraph "Project Files"
        PYPROJECT["pyproject.toml<br/>Project Configuration"]
        UVLOCK["uv.lock<br/>Locked Dependencies"]
        PRECOMMIT_CONFIG[".pre-commit-config.yaml<br/>Hook Definitions"]
        MAKEFILE["Makefile<br/>Task Automation"]
    end
    
    subgraph "Development Tools"
        RUFF["ruff<br/>Linter & Formatter"]
        PYRIGHT["pyright<br/>Type Checker"]
        PYTEST["pytest<br/>Test Runner"]
        INLINE_SNAPSHOT["inline-snapshot<br/>Test Assertions"]
    end
    
    subgraph "Git Hooks"
        PRE_COMMIT_HOOKS["Pre-Commit Hooks:<br/>format, lint, typecheck"]
    end
    
    GIT --> PYPROJECT
    GIT --> UVLOCK
    GIT --> PRECOMMIT_CONFIG
    GIT --> MAKEFILE
    
    UV --> PYPROJECT
    UV --> UVLOCK
    UV --> RUFF
    UV --> PYRIGHT
    UV --> PYTEST
    UV --> INLINE_SNAPSHOT
    
    PRECOMMIT --> PRECOMMIT_CONFIG
    PRECOMMIT_CONFIG --> PRE_COMMIT_HOOKS
    PRE_COMMIT_HOOKS --> RUFF
    PRE_COMMIT_HOOKS --> PYRIGHT
    
    MAKEFILE --> UV
    MAKEFILE --> PRECOMMIT
```

**Development Environment Architecture**

This diagram shows how development tools interact with project configuration files. The `uv` package manager reads [pyproject.toml]() and [uv.lock]() to install dependencies, while `pre-commit` reads [.pre-commit-config.yaml]() to configure git hooks that run quality checks before each commit.

**Sources:** [pyproject.toml:1-81](), [Makefile:1-50](), [.pre-commit-config.yaml:1-53]()

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/pydantic/logfire-mcp.git
cd logfire-mcp
```

The repository URL is defined in [pyproject.toml:39-40]() as the project homepage and repository location.

**Sources:** [pyproject.toml:39-40]()

### 2. Install Dependencies and Pre-Commit Hooks

The [Makefile:12-14]() provides a convenience target that performs both dependency installation and pre-commit hook setup:

```bash
make install
```

This command executes two operations:

1. **`uv sync --frozen --all-extras`** - Installs all dependencies from [uv.lock]() without modifying the lock file. The `--frozen` flag ensures reproducible installations [Makefile:13]().
2. **`pre-commit install --install-hooks`** - Installs git hooks defined in [.pre-commit-config.yaml]() and downloads hook dependencies [Makefile:14]().

The `make install` target first checks for `uv` and `pre-commit` availability using the `.uv` and `.pre-commit` phony targets [Makefile:3-9]().

**Sources:** [Makefile:12-14](), [Makefile:3-9]()

### 3. Verify Installation

After installation, verify the environment is correctly configured:

```bash
# Check that the package is importable
uv run python -c "import logfire_mcp; print(logfire_mcp.__file__)"

# Verify development tools are available
uv run ruff --version
uv run pyright --version
uv run pytest --version
```

**Sources:** [pyproject.toml:44-51]()

## Dependency Groups

```mermaid
graph LR
    subgraph "pyproject.toml"
        PROJECT["[project]<br/>Runtime Dependencies"]
        DEV_GROUP["[dependency-groups]<br/>Development Dependencies"]
    end
    
    subgraph "Runtime Dependencies"
        LOGFIRE["logfire>=3.7.1"]
        MCP["mcp[cli]>=1.10.0"]
        DOTENV["python-dotenv>=1.1.1"]
    end
    
    subgraph "Development Dependencies"
        RUFF["ruff<br/>(Linter/Formatter)"]
        PYRIGHT["pyright>=1.1.403<br/>(Type Checker)"]
        PYTEST["pytest-recording>=0.13.4<br/>(Test Framework)"]
        INLINE["inline-snapshot[black]>=0.24.0<br/>(Test Assertions)"]
        JINJA["jinja2>=3.1.6<br/>(Template Engine)"]
        DEVTOOLS["devtools>=0.12.2<br/>(Debugging)"]
    end
    
    PROJECT --> LOGFIRE
    PROJECT --> MCP
    PROJECT --> DOTENV
    
    DEV_GROUP --> RUFF
    DEV_GROUP --> PYRIGHT
    DEV_GROUP --> PYTEST
    DEV_GROUP --> INLINE
    DEV_GROUP --> JINJA
    DEV_GROUP --> DEVTOOLS
```

**Dependency Structure in pyproject.toml**

The project separates runtime dependencies (required for execution) from development dependencies (required only for contributing). Runtime dependencies are defined in the `[project]` section [pyproject.toml:33](), while development dependencies are in `[dependency-groups]` [pyproject.toml:43-51]().

**Sources:** [pyproject.toml:33](), [pyproject.toml:43-51]()

### Runtime Dependencies

The following packages are required to run the MCP server [pyproject.toml:33]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| logfire | >=3.7.1 | Pydantic Logfire SDK for API interactions |
| mcp[cli] | >=1.10.0 | Model Context Protocol framework with CLI support |
| python-dotenv | >=1.1.1 | Environment variable loading from `.env` files |

### Development Dependencies

Development dependencies are defined in the `[dependency-groups]` section [pyproject.toml:44-51]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| devtools | >=0.12.2 | Debugging utilities |
| inline-snapshot[black] | >=0.24.0 | Test assertion management with black formatting |
| jinja2 | >=3.1.6 | README template rendering |
| pyright | >=1.1.403 | Static type checking |
| pytest-recording | >=0.13.4 | HTTP request/response recording for tests |
| ruff | (latest) | Linting and code formatting |

**Sources:** [pyproject.toml:33](), [pyproject.toml:44-51]()

## Pre-Commit Hook Configuration

The [.pre-commit-config.yaml]() defines git hooks that run automatically before each commit to enforce code quality standards.

### Standard Hooks

Pre-commit hooks from the `pre-commit-hooks` repository [.pre-commit-config.yaml:2-9]():

- **`no-commit-to-branch`** - Prevents direct commits to the `main` branch
- **`check-yaml`** - Validates YAML file syntax
- **`check-toml`** - Validates TOML file syntax
- **`end-of-file-fixer`** - Ensures files end with a newline
- **`trailing-whitespace`** - Removes trailing whitespace

### Text Processing Hooks

Hooks from `texthooks` for text normalization [.pre-commit-config.yaml:11-19]():

- **`fix-smartquotes`** - Converts smart quotes to regular quotes (excludes cassettes)
- **`fix-spaces`** - Normalizes space characters (excludes cassettes)
- **`fix-ligatures`** - Converts ligatures to regular characters (excludes cassettes)

### Spell Checking

The `codespell` hook checks for common spelling errors [.pre-commit-config.yaml:21-28](), configured to skip test cassettes [.pre-commit-config.yaml:26]().

### Local Development Hooks

Custom hooks that invoke `make` targets [.pre-commit-config.yaml:30-52]():

- **`format`** - Runs `make format` to format Python code
- **`lint`** - Runs `make lint` to check for linting issues
- **`typecheck`** - Runs `make typecheck` for static type analysis

These hooks execute the corresponding Makefile targets, which use `uv run` to invoke `ruff` and `pyright` [Makefile:17-29]().

**Sources:** [.pre-commit-config.yaml:1-53](), [Makefile:17-29]()

## Makefile Targets

```mermaid
graph TB
    subgraph "Makefile Targets"
        INSTALL["make install"]
        FORMAT["make format"]
        LINT["make lint"]
        TYPECHECK["make typecheck"]
        TEST["make test"]
        ALL["make all"]
    end
    
    subgraph "uv Commands"
        UV_SYNC["uv sync --frozen --all-extras"]
        UV_FORMAT["uv run ruff format"]
        UV_FIX["uv run ruff check --fix"]
        UV_LINT_FORMAT["uv run ruff format --check"]
        UV_LINT_CHECK["uv run ruff check"]
        UV_PYRIGHT["uv run pyright"]
        UV_PYTEST["uv run pytest"]
    end
    
    subgraph "Pre-Commit"
        PRECOMMIT_INSTALL["pre-commit install --install-hooks"]
    end
    
    INSTALL --> UV_SYNC
    INSTALL --> PRECOMMIT_INSTALL
    
    FORMAT --> UV_FORMAT
    FORMAT --> UV_FIX
    
    LINT --> UV_LINT_FORMAT
    LINT --> UV_LINT_CHECK
    
    TYPECHECK --> UV_PYRIGHT
    
    TEST --> UV_PYTEST
    
    ALL --> FORMAT
    ALL --> LINT
    ALL --> TYPECHECK
    ALL --> TEST
```

**Makefile Target Execution Flow**

This diagram shows how Makefile targets map to specific `uv run` commands and tools. The `make all` target combines format, lint, typecheck, and test into a single command for comprehensive code validation.

The [Makefile]() provides the following targets [Makefile:1-50]():

| Target | Purpose | Commands Executed |
|--------|---------|-------------------|
| `install` | Set up development environment | `uv sync --frozen --all-extras`<br/>`pre-commit install --install-hooks` |
| `format` | Format code and auto-fix issues | `uv run ruff format`<br/>`uv run ruff check --fix --fix-only` |
| `lint` | Check code formatting and style | `uv run ruff format --check`<br/>`uv run ruff check` |
| `typecheck` | Run static type analysis | `uv run pyright` (with `PYRIGHT_PYTHON_IGNORE_WARNINGS=1`) |
| `test` | Run test suite | `uv run pytest` |
| `all` | Run all quality checks | Executes `format`, `lint`, `typecheck`, and `test` |
| `help` | Display available targets | Prints this information |

The `typecheck` target sets `PYRIGHT_PYTHON_IGNORE_WARNINGS=1` to avoid GitHub API requests on every invocation [Makefile:28-29]().

**Sources:** [Makefile:1-50]()

## Build System Configuration

The project uses `hatchling` as the build backend with `uv-dynamic-versioning` for automatic version management [pyproject.toml:1-11]():

```toml
[build-system]
requires = ["hatchling", "uv-dynamic-versioning"]
build-backend = "hatchling.build"

[tool.hatch.version]
source = "uv-dynamic-versioning"

[tool.uv-dynamic-versioning]
vcs = "git"
style = "pep440"
bump = true
```

The `uv-dynamic-versioning` plugin generates PEP 440-compliant versions from Git tags and commit history [pyproject.toml:8-11](). This eliminates the need to manually manage version numbers in the source code.

**Sources:** [pyproject.toml:1-11]()

## Tool Configuration

### Ruff Configuration

Ruff is configured for both linting and formatting [pyproject.toml:53-73]():

**Linting Rules:**
- Line length: 120 characters [pyproject.toml:54]()
- Extended rule sets: Q (quotes), RUF100 (unused noqa), RUF018 (assert assignments), C90 (complexity), UP (pyupgrade), I (isort), TID251 (banned imports) [pyproject.toml:57-65]()
- Ignored rules: UP031 (printf string formatting) [pyproject.toml:66]()
- Single quotes for inline strings, double quotes for multiline strings [pyproject.toml:67]()
- Combined imports for `as` statements [pyproject.toml:68]()

**Formatting:**
- Docstring code is not formatted (pytest-examples handles this) [pyproject.toml:72]()
- Single quote style [pyproject.toml:73]()

### Inline Snapshot Configuration

The `inline-snapshot` tool uses `ruff format` for code formatting [pyproject.toml:75-80]():

```toml
[tool.inline-snapshot]
format-command = "ruff format --stdin-filename {filename}"

[tool.inline-snapshot.shortcuts]
snap-fix = ["create", "fix"]
snap = ["create"]
```

This ensures test snapshots are formatted consistently with the rest of the codebase.

**Sources:** [pyproject.toml:53-80]()

## Common Development Workflows

### Initial Setup

```bash
# Clone repository
git clone https://github.com/pydantic/logfire-mcp.git
cd logfire-mcp

# Install dependencies and hooks
make install
```

### Before Committing Changes

```bash
# Format code
make format

# Run all quality checks
make all
```

Pre-commit hooks will automatically run `format`, `lint`, and `typecheck` when you attempt to commit. If any checks fail, the commit will be aborted.

### Manual Quality Checks

```bash
# Check formatting without modifying files
make lint

# Run type checker
make typecheck

# Run tests
make test
```

### Updating Dependencies

```bash
# Update lock file with latest compatible versions
uv lock --upgrade

# Sync environment with new lock file
uv sync --frozen
```

**Sources:** [Makefile:1-50](), [.pre-commit-config.yaml:30-52]()

## Troubleshooting

### `uv` Not Found

If `make install` fails with "uv: command not found", install `uv` following the instructions at https://docs.astral.sh/uv/getting-started/installation/.

The Makefile checks for `uv` availability in the `.uv` target [Makefile:4-5]().

### `pre-commit` Not Found

If `make install` fails with "pre-commit: command not found", install `pre-commit` following the instructions at https://pre-commit.com/.

The Makefile checks for `pre-commit` availability in the `.pre-commit` target [Makefile:8-9]().

### Pre-Commit Hooks Fail

If pre-commit hooks fail:

1. Run `make format` to auto-fix formatting issues
2. Run `make lint` to see remaining linting issues
3. Run `make typecheck` to see type errors
4. Fix any remaining issues manually
5. Re-attempt the commit

You can bypass hooks temporarily (not recommended) with `git commit --no-verify`.

### Type Checking Errors

Type checking failures often indicate missing type annotations or incorrect type usage. Review the error output from `make typecheck` and consult the `pyright` documentation for guidance.

**Sources:** [Makefile:4-9](), [Makefile:17-29]()

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/cassettes/test_logfire_link/test_logfire_link.yaml](tests/cassettes/test_logfire_link/test_logfire_link.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_logfire_link.py](tests/test_logfire_link.py)

</details>



This document explains the test infrastructure for logfire-mcp, including pytest fixtures, VCR cassettes for HTTP replay, and how to execute tests locally. The testing system enables deterministic testing of MCP tool functionality without requiring live Logfire API access during test runs.

For information about setting up the development environment, see [Development Environment Setup](#6.1). For information about CI/CD test execution, see [Continuous Integration](#8.1).

## Test Infrastructure Overview

The logfire-mcp test suite uses `pytest` as the test runner with several supporting libraries:

- **pytest**: Core test framework
- **pytest-vcr**: Records and replays HTTP interactions for deterministic testing
- **pytest-anyio**: Enables async/await testing with anyio backend
- **inline-snapshot**: Provides snapshot testing capabilities

All test files are located in the `tests/` directory and follow the naming convention `test_*.py`. Test cassettes (recorded HTTP interactions) are stored in `tests/cassettes/` organized by test module and function.

**Sources:** [tests/conftest.py:1-38](), [tests/test_logfire_link.py:1-17]()

## Pytest Fixtures

The test suite defines several reusable fixtures in `conftest.py` that provide common test dependencies:

### Core Fixtures

| Fixture Name | Purpose | Scope |
|--------------|---------|-------|
| `anyio_backend` | Specifies `asyncio` as the async backend | Function |
| `vcr_config` | Filters sensitive headers from VCR cassettes | Function |
| `logfire_read_token` | Provides read token from environment or fake token | Function |
| `app` | Creates `FastMCP` instance via `app_factory` | Function |
| `session` | Creates connected MCP client/server session | Async function |

**Sources:** [tests/conftest.py:12-38]()

### Fixture Dependency Chain

```mermaid
graph TD
    anyio["anyio_backend fixture<br/>returns 'asyncio'"]
    vcr["vcr_config fixture<br/>filters authorization headers"]
    token["logfire_read_token fixture<br/>from LOGFIRE_READ_TOKEN env"]
    app_fx["app fixture<br/>calls app_factory()"]
    session_fx["session fixture<br/>creates ClientSession"]
    
    token --> app_fx
    app_fx --> session_fx
    
    anyio -.-> session_fx
    vcr -.-> session_fx
```

**Diagram: Pytest Fixture Dependency Graph**

**Sources:** [tests/conftest.py:12-38]()

### Token Resolution

The `logfire_read_token` fixture attempts to read from the `LOGFIRE_READ_TOKEN` environment variable. If not present, it returns `'fake-token'`, which is sufficient when running with VCR cassettes that replay recorded interactions:

[tests/conftest.py:23-25]()

**Sources:** [tests/conftest.py:22-26]()

### Session Creation

The `session` fixture creates a fully connected MCP client-server session for testing tool invocations:

[tests/conftest.py:33-37]()

This uses `create_connected_server_and_client_session` from the `mcp.shared.memory` module to establish an in-memory connection between the MCP server and a test client. The `raise_exceptions=True` parameter ensures that any errors during tool execution are propagated to the test.

**Sources:** [tests/conftest.py:33-38]()

## VCR Cassettes for HTTP Replay

The test suite uses `pytest-vcr` to record HTTP interactions with the Logfire API and replay them during subsequent test runs. This approach provides several benefits:

- **Deterministic testing**: Tests produce consistent results without network variability
- **Offline testing**: Tests run without requiring internet access or live API credentials
- **Speed**: Replaying cassettes is faster than making real HTTP requests
- **Privacy**: Sensitive data in headers (e.g., authorization tokens) is filtered out

### VCR Configuration

The `vcr_config` fixture specifies which headers to filter from recorded cassettes:

[tests/conftest.py:17-19]()

This removes the `authorization` header value from stored cassettes, replacing it with `None`.

**Sources:** [tests/conftest.py:17-19]()

### Cassette Structure

VCR cassettes are YAML files stored in `tests/cassettes/{test_module}/{test_function}.yaml`. Each cassette records:

- Request details (method, URI, headers, body)
- Response details (status code, headers, body)
- Multiple interactions per test if needed

Example cassette structure from `test_logfire_link`:

[tests/cassettes/test_logfire_link/test_logfire_link.yaml:1-56]()

The cassette shows a GET request to `/v1/read-token-info` with the response body gzip-compressed and the authorization header filtered out.

**Sources:** [tests/cassettes/test_logfire_link/test_logfire_link.yaml:1-56]()

### Using VCR in Tests

Tests that interact with the Logfire API should use the `@pytest.mark.vcr` marker:

[tests/test_logfire_link.py:5]()

This marker instructs pytest-vcr to record (on first run) or replay (on subsequent runs) HTTP interactions.

**Sources:** [tests/test_logfire_link.py:1-17]()

## Running Tests Locally

### Using Make

The simplest way to run tests is using the `Makefile`:

```bash
make test
```

This command:
1. Ensures dependencies are installed via `uv sync`
2. Runs pytest with appropriate configuration

**Sources:** Based on development workflow patterns (Makefile not in provided files)

### Using pytest Directly

Tests can also be run directly with pytest:

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_logfire_link.py

# Run specific test function
uv run pytest tests/test_logfire_link.py::test_logfire_link

# Run with verbose output
uv run pytest -v

# Run with coverage reporting
uv run pytest --cov=logfire_mcp
```

**Sources:** Standard pytest usage patterns

### Environment Variables

For recording new cassettes or testing against a live API, set the `LOGFIRE_READ_TOKEN` environment variable:

```bash
export LOGFIRE_READ_TOKEN=your_actual_token
uv run pytest
```

To obtain a read token, navigate to your Logfire project's settings page at: `https://logfire-us.pydantic.dev/{org}/{project}/settings/read-tokens/`

**Sources:** [tests/conftest.py:24]()

### Recording New Cassettes

To record new cassettes or update existing ones:

1. Delete the existing cassette file(s) in `tests/cassettes/`
2. Set a valid `LOGFIRE_READ_TOKEN` environment variable
3. Run the specific test(s)
4. Review the generated cassette to ensure sensitive data is filtered

**Sources:** VCR testing workflow

## Test Execution Flow

The following diagram illustrates how test execution flows through the fixture setup and tool invocation:

```mermaid
sequenceDiagram
    participant PT as "pytest"
    participant CF as "conftest.py fixtures"
    participant APP as "app_factory()"
    participant FMCP as "FastMCP instance"
    participant SRV as "MCP Server"
    participant SESS as "ClientSession"
    participant VCR as "VCR Cassette"
    participant API as "Logfire API<br/>(or recorded response)"
    participant TEST as "Test Function"
    
    PT->>CF: Request fixtures
    CF->>CF: Resolve logfire_read_token
    CF->>APP: app_factory(token)
    APP->>FMCP: Create FastMCP app
    FMCP->>CF: Return app
    
    CF->>SRV: Extract _mcp_server
    CF->>SESS: create_connected_server_and_client_session()
    SESS->>CF: Return ClientSession
    CF->>TEST: Inject session fixture
    
    TEST->>SESS: call_tool('logfire_link', args)
    
    alt VCR Replay Mode
        SESS->>SRV: Route tool invocation
        SRV->>VCR: HTTP request intercepted
        VCR->>SRV: Return recorded response
        SRV->>SESS: Tool result
    else VCR Record Mode
        SESS->>SRV: Route tool invocation
        SRV->>API: Actual HTTP request
        API->>SRV: Live response
        VCR->>VCR: Record interaction
        SRV->>SESS: Tool result
    end
    
    SESS->>TEST: Return result
    TEST->>TEST: Assert expectations
```

**Diagram: Test Execution and VCR Flow**

**Sources:** [tests/conftest.py:12-38](), [tests/test_logfire_link.py:1-17]()

## Example Test Case

The `test_logfire_link` test demonstrates the typical structure of a logfire-mcp test:

[tests/test_logfire_link.py:8-16]()

This test:
1. Uses the `session` fixture to get a connected MCP client
2. Calls the `logfire_link` tool with a `trace_id` argument
3. Asserts that the result contains a `TextContent` object with the expected Logfire URL
4. Relies on VCR to replay the recorded HTTP interaction with `/v1/read-token-info`

**Sources:** [tests/test_logfire_link.py:1-17]()

## Test Organization

Tests are organized by the tool or functionality they cover:

```mermaid
graph TB
    tests["tests/"]
    conftest["conftest.py<br/>Shared fixtures"]
    init["__init__.py"]
    test_link["test_logfire_link.py<br/>Tests logfire_link tool"]
    test_other["test_*.py<br/>Other tool tests"]
    
    cassettes["cassettes/"]
    link_cassette["test_logfire_link/<br/>test_logfire_link.yaml"]
    other_cassettes["test_*/<br/>*.yaml"]
    
    tests --> conftest
    tests --> init
    tests --> test_link
    tests --> test_other
    tests --> cassettes
    
    cassettes --> link_cassette
    cassettes --> other_cassettes
```

**Diagram: Test Directory Structure**

Each test module has its own subdirectory in `cassettes/` containing YAML files for each test function that makes HTTP requests.

**Sources:** [tests/conftest.py:1](), [tests/test_logfire_link.py:1](), [tests/cassettes/test_logfire_link/test_logfire_link.yaml:1](), [tests/__init__.py:1]()

## Test Markers

The test suite uses pytest markers to categorize tests:

| Marker | Purpose |
|--------|---------|
| `@pytest.mark.vcr` | Test uses VCR for HTTP recording/replay |
| `@pytest.mark.anyio` | Test uses anyio for async execution |

These markers are combined in the `pytestmark` module-level variable:

[tests/test_logfire_link.py:5]()

This applies both markers to all tests in the module.

**Sources:** [tests/test_logfire_link.py:5]()

## Key Testing Principles

The logfire-mcp test suite follows these principles:

1. **Isolation**: Each test uses fixtures that create fresh instances
2. **Determinism**: VCR cassettes ensure consistent behavior across runs
3. **Async Support**: Uses `anyio_backend` fixture for async tool testing
4. **Security**: Filters sensitive headers from recorded cassettes
5. **Type Safety**: Asserts on concrete types like `TextContent` rather than generic dicts

**Sources:** [tests/conftest.py:1-38](), [tests/test_logfire_link.py:1-17]()

---

# Page: Code Quality and Linting

# Code Quality and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the code quality tools and processes used in the logfire-mcp project. It covers the linting, formatting, and type checking tools configured in the repository, as well as the pre-commit hooks that enforce code quality standards automatically. For information about running tests, see [Running Tests](#6.2). For information about the development environment setup, see [Development Environment Setup](#6.1).

## Overview

The logfire-mcp project uses a multi-layered approach to code quality enforcement:

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| **ruff** | Linting and formatting | [pyproject.toml:53-73]() |
| **pyright** | Static type checking | [pyproject.toml:48]() |
| **pre-commit** | Automated hooks on commit | [.pre-commit-config.yaml]() |
| **Makefile** | Task orchestration | [Makefile]() |

All code quality tools are installed as development dependencies via `uv` and can be executed through convenient Makefile targets.

```mermaid
graph TB
    subgraph "Developer Workflow"
        DEV["Developer writes code"]
        COMMIT["git commit"]
    end
    
    subgraph "Makefile Targets"
        MAKE_FORMAT["make format"]
        MAKE_LINT["make lint"]
        MAKE_TYPECHECK["make typecheck"]
        MAKE_ALL["make all"]
    end
    
    subgraph "Pre-commit Hooks"
        HOOK_FORMAT["format hook"]
        HOOK_LINT["lint hook"]
        HOOK_TYPECHECK["typecheck hook"]
        HOOK_YAML["check-yaml"]
        HOOK_TOML["check-toml"]
        HOOK_TRAILING["trailing-whitespace"]
        HOOK_CODESPELL["codespell"]
    end
    
    subgraph "Tools"
        RUFF_FMT["ruff format"]
        RUFF_CHECK["ruff check"]
        PYRIGHT["pyright"]
    end
    
    DEV -->|manual| MAKE_FORMAT
    DEV -->|manual| MAKE_LINT
    DEV -->|manual| MAKE_TYPECHECK
    DEV -->|manual| MAKE_ALL
    
    COMMIT -->|triggers| HOOK_FORMAT
    COMMIT -->|triggers| HOOK_LINT
    COMMIT -->|triggers| HOOK_TYPECHECK
    COMMIT -->|triggers| HOOK_YAML
    COMMIT -->|triggers| HOOK_TOML
    COMMIT -->|triggers| HOOK_TRAILING
    COMMIT -->|triggers| HOOK_CODESPELL
    
    MAKE_FORMAT -->|invokes| RUFF_FMT
    MAKE_FORMAT -->|invokes| RUFF_CHECK
    MAKE_LINT -->|invokes| RUFF_FMT
    MAKE_LINT -->|invokes| RUFF_CHECK
    MAKE_TYPECHECK -->|invokes| PYRIGHT
    MAKE_ALL -->|runs all| MAKE_FORMAT
    MAKE_ALL -->|runs all| MAKE_LINT
    MAKE_ALL -->|runs all| MAKE_TYPECHECK
    
    HOOK_FORMAT -->|calls| MAKE_FORMAT
    HOOK_LINT -->|calls| MAKE_LINT
    HOOK_TYPECHECK -->|calls| MAKE_TYPECHECK
```

**Sources:** [Makefile:1-49](), [.pre-commit-config.yaml:1-53](), [pyproject.toml:43-51]()

## Ruff Configuration

Ruff is configured as both a linter and formatter through the `[tool.ruff]` sections in `pyproject.toml`.

### Basic Settings

```mermaid
graph LR
    RUFF["ruff"]
    
    subgraph "Configuration"
        LINE["line-length = 120"]
        QUOTE["quote-style = 'single'"]
        DOCSTRING["docstring-code-format = false"]
    end
    
    subgraph "Lint Rules"
        Q["Q - quotes"]
        RUF100["RUF100 - unused noqa"]
        RUF018["RUF018 - assert assignment"]
        C90["C90 - complexity"]
        UP["UP - pyupgrade"]
        I["I - isort"]
        TID251["TID251 - banned imports"]
    end
    
    subgraph "Ignored Rules"
        UP031["UP031 - printf formatting"]
    end
    
    RUFF -->|applies| LINE
    RUFF -->|applies| QUOTE
    RUFF -->|applies| DOCSTRING
    RUFF -->|enables| Q
    RUFF -->|enables| RUF100
    RUFF -->|enables| RUF018
    RUFF -->|enables| C90
    RUFF -->|enables| UP
    RUFF -->|enables| I
    RUFF -->|enables| TID251
    RUFF -->|ignores| UP031
```

**Sources:** [pyproject.toml:53-73]()

### Linting Rules

The project extends the default ruff rule set with the following rules configured in [pyproject.toml:56-66]():

| Rule Code | Description | Documentation |
|-----------|-------------|---------------|
| `Q` | Quote style enforcement | Enforces single quotes for inline strings |
| `RUF100` | Unused noqa comments | Removes unnecessary suppression comments |
| `RUF018` | Assignment in assert | Prevents accidental assignment in assertions |
| `C90` | McCabe complexity | Checks function complexity |
| `UP` | pyupgrade | Modernizes Python syntax |
| `I` | isort | Sorts and organizes imports |
| `TID251` | Banned import detection | Prevents importing from specific modules |

The rule `UP031` (printf-string-formatting) is explicitly ignored in [pyproject.toml:66]().

### Format Settings

Ruff's formatter is configured with:

- **Line length**: 120 characters ([pyproject.toml:54]())
- **Quote style**: Single quotes for inline strings, double quotes for multiline strings ([pyproject.toml:67](), [pyproject.toml:73]())
- **Docstring code formatting**: Disabled ([pyproject.toml:72]())
- **Import combining**: `as` imports are combined ([pyproject.toml:68]())

### Inline Snapshot Integration

The `inline-snapshot` tool is configured to use ruff for formatting snapshot updates:

```mermaid
graph LR
    INLINE["inline-snapshot"]
    RUFF_FMT["ruff format"]
    
    SHORTCUTS["Shortcuts:<br/>snap-fix, snap"]
    
    INLINE -->|"format-command"| RUFF_FMT
    INLINE -->|defines| SHORTCUTS
```

This configuration is found in [pyproject.toml:75-80](), ensuring that snapshot files maintain consistent formatting.

**Sources:** [pyproject.toml:53-80]()

## Pyright Configuration

Pyright is used for static type checking. The tool is listed in development dependencies at [pyproject.toml:48]() with version `>=1.1.403`.

### Execution

Pyright is executed via the Makefile target at [Makefile:26-29]():

```bash
make typecheck
```

The implementation sets the environment variable `PYRIGHT_PYTHON_IGNORE_WARNINGS=1` to avoid the overhead of making GitHub requests on every invocation.

```mermaid
graph TD
    MAKE["make typecheck"]
    ENV["PYRIGHT_PYTHON_IGNORE_WARNINGS=1"]
    UV["uv run pyright"]
    SOURCES["logfire_mcp/*.py"]
    TYPES["Type Checking"]
    
    MAKE -->|sets| ENV
    MAKE -->|executes| UV
    UV -->|analyzes| SOURCES
    UV -->|performs| TYPES
    
    TYPES -->|reports| ERRORS["Type Errors"]
    TYPES -->|reports| SUCCESS["No Issues"]
```

**Sources:** [Makefile:26-29](), [pyproject.toml:48]()

## Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality automatically before commits. The configuration is defined in `.pre-commit-config.yaml`.

### Standard Hooks

The following standard hooks are configured in [.pre-commit-config.yaml:2-28]():

| Hook | Purpose | Repository |
|------|---------|------------|
| `no-commit-to-branch` | Prevents direct commits to `main` | pre-commit-hooks |
| `check-yaml` | Validates YAML syntax | pre-commit-hooks |
| `check-toml` | Validates TOML syntax | pre-commit-hooks |
| `end-of-file-fixer` | Ensures files end with newline | pre-commit-hooks |
| `trailing-whitespace` | Removes trailing whitespace | pre-commit-hooks |
| `fix-smartquotes` | Converts smart quotes to ASCII | texthooks |
| `fix-spaces` | Normalizes whitespace | texthooks |
| `fix-ligatures` | Removes ligatures | texthooks |
| `codespell` | Spell checker for code | codespell-project |

Note that `fix-smartquotes`, `fix-spaces`, `fix-ligatures`, and `codespell` exclude the `cassettes/` directory ([.pre-commit-config.yaml:15](), [.pre-commit-config.yaml:17](), [.pre-commit-config.yaml:19](), [.pre-commit-config.yaml:26]()).

### Local Hooks

Three local hooks are defined in [.pre-commit-config.yaml:30-52]() that delegate to Makefile targets:

```mermaid
graph TB
    subgraph "Git Commit"
        COMMIT["git commit"]
    end
    
    subgraph "Pre-commit Framework"
        PRECOMMIT["pre-commit run"]
    end
    
    subgraph "Local Hooks"
        HOOK_FMT["format hook"]
        HOOK_LINT["lint hook"]
        HOOK_TYPE["typecheck hook"]
    end
    
    subgraph "Makefile Targets"
        MAKE_FMT["make format"]
        MAKE_LINT["make lint"]
        MAKE_TYPE["make typecheck"]
    end
    
    subgraph "Tools"
        RUFF["ruff format<br/>ruff check --fix"]
        RUFF_CHECK["ruff format --check<br/>ruff check"]
        PYRIGHT["pyright"]
    end
    
    COMMIT -->|triggers| PRECOMMIT
    PRECOMMIT -->|invokes| HOOK_FMT
    PRECOMMIT -->|invokes| HOOK_LINT
    PRECOMMIT -->|invokes| HOOK_TYPE
    
    HOOK_FMT -->|entry: make args: [format]| MAKE_FMT
    HOOK_LINT -->|entry: make args: [lint]| MAKE_LINT
    HOOK_TYPE -->|entry: make args: [typecheck]| MAKE_TYPE
    
    MAKE_FMT -->|executes| RUFF
    MAKE_LINT -->|executes| RUFF_CHECK
    MAKE_TYPE -->|executes| PYRIGHT
```

These hooks:
- Run only on Python files (`types: [python]`)
- Use `pass_filenames: false` to process all files at once
- Use the system language environment

**Sources:** [.pre-commit-config.yaml:1-53]()

## Makefile Targets

The Makefile provides convenient targets for running code quality tools. These targets are used both manually and by pre-commit hooks.

### Format Target

Defined in [Makefile:16-19]():

```bash
make format
```

This target:
1. Runs `uv run ruff format` to format code
2. Runs `uv run ruff check --fix --fix-only` to auto-fix linting issues

### Lint Target

Defined in [Makefile:21-24]():

```bash
make lint
```

This target:
1. Runs `uv run ruff format --check` to verify formatting
2. Runs `uv run ruff check` to check for linting violations

### Typecheck Target

Defined in [Makefile:26-29]():

```bash
make typecheck
```

Executes `PYRIGHT_PYTHON_IGNORE_WARNINGS=1 uv run pyright` for static type checking.

### All Target

Defined in [Makefile:35-36]():

```bash
make all
```

Runs all quality checks in sequence: `format`, `lint`, `typecheck`, and `test`.

```mermaid
graph LR
    ALL["make all"]
    FMT["make format"]
    LINT["make lint"]
    TYPE["make typecheck"]
    TEST["make test"]
    
    ALL -->|"1. format code"| FMT
    ALL -->|"2. check formatting"| LINT
    ALL -->|"3. type check"| TYPE
    ALL -->|"4. run tests"| TEST
```

**Sources:** [Makefile:1-49]()

## Tool Dependencies

All code quality tools are installed as development dependencies via the `[dependency-groups]` section in [pyproject.toml:43-51]():

| Package | Version | Purpose |
|---------|---------|---------|
| `ruff` | latest | Linting and formatting |
| `pyright` | `>=1.1.403` | Static type checking |
| `inline-snapshot[black]` | `>=0.24.0` | Test snapshot management |
| `devtools` | `>=0.12.2` | Development utilities |
| `jinja2` | `>=3.1.6` | Template rendering for docs |
| `pytest-recording` | `>=0.13.4` | HTTP request recording for tests |

These dependencies are installed using:

```bash
uv sync --frozen --all-extras
```

This command is part of the `make install` target in [Makefile:12-14]().

**Sources:** [pyproject.toml:43-51](), [Makefile:12-14]()

## Code Quality Workflow

The typical workflow for maintaining code quality in development:

```mermaid
sequenceDiagram
    participant DEV as Developer
    participant FILES as Source Files
    participant MAKE as Makefile
    participant RUFF as ruff
    participant PYRIGHT as pyright
    participant GIT as Git
    participant HOOKS as pre-commit
    
    DEV->>FILES: Edit source code
    
    Note over DEV,MAKE: Manual checks (optional)
    DEV->>MAKE: make format
    MAKE->>RUFF: ruff format
    MAKE->>RUFF: ruff check --fix
    RUFF->>FILES: Apply fixes
    
    DEV->>MAKE: make lint
    MAKE->>RUFF: ruff format --check
    MAKE->>RUFF: ruff check
    RUFF-->>MAKE: Report violations
    
    DEV->>MAKE: make typecheck
    MAKE->>PYRIGHT: pyright
    PYRIGHT-->>MAKE: Type check results
    
    Note over DEV,HOOKS: Automated checks on commit
    DEV->>GIT: git commit
    GIT->>HOOKS: Trigger hooks
    
    HOOKS->>MAKE: format hook
    HOOKS->>MAKE: lint hook
    HOOKS->>MAKE: typecheck hook
    HOOKS->>HOOKS: check-yaml, check-toml, etc.
    
    alt All checks pass
        HOOKS-->>GIT: Allow commit
        GIT-->>DEV: Commit successful
    else Checks fail
        HOOKS-->>GIT: Block commit
        GIT-->>DEV: Fix issues and retry
    end
```

### Best Practices

1. **Run `make format` before committing** to automatically fix formatting and simple linting issues
2. **Run `make all` periodically** during development to catch issues early
3. **Install pre-commit hooks** using `make install` to enforce checks automatically
4. **Address type errors** reported by pyright before pushing code
5. **Review ruff violations** and fix them according to project style guidelines

**Sources:** [Makefile:1-49](), [.pre-commit-config.yaml:1-53](), [pyproject.toml:43-81]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md.jinja](tests/README.md.jinja)
- [tests/test_readme.py](tests/test_readme.py)

</details>



This document describes the automated README generation system used in logfire-mcp. The system dynamically generates the project's `README.md` file from a Jinja2 template by introspecting the MCP server's available tools at test time.

For information about the overall development workflow, see [Development Guide](#6). For information about testing infrastructure, see [Running Tests](#6.2).

## Purpose and Scope

The documentation generation system ensures that the README always reflects the actual tools available in the MCP server. Rather than manually updating documentation when tools change, the system:

1. Queries the running MCP server for its tools via `ClientSession.list_tools()`
2. Extracts tool metadata (names, descriptions, parameters)
3. Renders a Jinja2 template with this metadata
4. Writes the output to `README.md`

This approach eliminates documentation drift and ensures consistency between the codebase and user-facing documentation.

**Sources:** [tests/test_readme.py:1-45](), [tests/README.md.jinja:1-265]()

## System Architecture

The documentation generation system consists of two primary components: a Jinja2 template that defines the README structure, and a pytest test that executes the generation process.

```mermaid
graph TB
    subgraph "Template Definition"
        JINJA["tests/README.md.jinja<br/>Template File"]
    end
    
    subgraph "Test Infrastructure"
        TEST["test_generate_readme"]
        SESSION["ClientSession<br/>(pytest fixture)"]
    end
    
    subgraph "MCP Server"
        SERVER["Running logfire-mcp<br/>Server Instance"]
        TOOLS["Registered Tools:<br/>find_exceptions_in_file<br/>arbitrary_query<br/>logfire_link<br/>schema_reference"]
    end
    
    subgraph "Data Extraction"
        LISTTOOLSCALL["session.list_tools()"]
        METADATA["Tool Metadata:<br/>name, description,<br/>inputSchema"]
    end
    
    subgraph "Rendering"
        JINJA2ENGINE["Jinja2 Environment"]
        RENDER["template.render(tools=tools)"]
    end
    
    subgraph "Output"
        README["README.md<br/>(Project Root)"]
    end
    
    TEST --> SESSION
    SESSION --> LISTTOOLSCALL
    LISTTOOLSCALL --> SERVER
    SERVER --> TOOLS
    TOOLS --> METADATA
    
    TEST --> JINJA
    JINJA --> JINJA2ENGINE
    METADATA --> RENDER
    JINJA2ENGINE --> RENDER
    
    RENDER --> README
```

**Diagram: Documentation Generation Flow**

The system uses the `session` pytest fixture (defined in `conftest.py`) to establish a connection to the MCP server. This connection is used to query tool definitions, which are then transformed into structured data for template rendering.

**Sources:** [tests/test_readme.py:27-44](), [tests/README.md.jinja:1-265]()

## Template Configuration

The Jinja2 template is loaded using a `FileSystemLoader` that points to the `tests` directory. This configuration is established at module import time:

```mermaid
graph LR
    PATHLIB["Path(__file__).parent<br/>(tests directory)"]
    FSLOADER["FileSystemLoader"]
    JINJA2ENV["Jinja2 Environment"]
    TEMPLATE["template variable<br/>(README.md.jinja)"]
    
    PATHLIB --> FSLOADER
    FSLOADER --> JINJA2ENV
    JINJA2ENV --> TEMPLATE
```

**Diagram: Template Loader Configuration**

The relevant code is at [tests/test_readme.py:8-9]():
- Line 8 creates a Jinja2 `Environment` with a `FileSystemLoader` pointing to the test directory
- Line 9 loads the `README.md.jinja` template from this environment

This configuration allows the test to locate and load the template file regardless of where pytest is executed from.

**Sources:** [tests/test_readme.py:8-9]()

## Tool Metadata Extraction

The `test_generate_readme` function extracts tool metadata through a structured process that transforms MCP tool definitions into a simplified format suitable for documentation:

```mermaid
graph TB
    subgraph "Input: MCP Tool Objects"
        MCPTOOLS["mcp_tools.tools<br/>(ListToolsResult)"]
        TOOLTOOL["tool (Tool object)"]
        TOOLDESC["tool.description"]
        TOOLNAME["tool.name"]
        TOOLSCHEMA["tool.inputSchema"]
    end
    
    subgraph "Processing Loop"
        LOOP["for tool in mcp_tools.tools"]
        FIRSTLINE["description.split('\\n', 1)[0].strip()"]
        ARGLOOP["for argument_name, argument_schema<br/>in tool.inputSchema['properties'].items()"]
    end
    
    subgraph "Extracted Data Structures"
        TOOL["Tool (TypedDict)"]
        ARGLIST["arguments: list[Argument]"]
        ARG["Argument (TypedDict)"]
    end
    
    subgraph "Argument Attributes"
        ARGNAME["name: str"]
        ARGDESC["description: str"]
        ARGTYPE["type: str"]
    end
    
    MCPTOOLS --> LOOP
    LOOP --> TOOLTOOL
    TOOLTOOL --> TOOLDESC
    TOOLTOOL --> TOOLNAME
    TOOLTOOL --> TOOLSCHEMA
    
    TOOLDESC --> FIRSTLINE
    FIRSTLINE --> TOOL
    TOOLNAME --> TOOL
    
    TOOLSCHEMA --> ARGLOOP
    ARGLOOP --> ARG
    
    ARG --> ARGNAME
    ARG --> ARGDESC
    ARG --> ARGTYPE
    
    ARG --> ARGLIST
    ARGLIST --> TOOL
```

**Diagram: Tool Metadata Extraction Process**

The extraction logic at [tests/test_readme.py:27-40]() performs the following transformations:

1. **Description Processing** (line 33): Extracts only the first line of the tool description to create concise summaries
2. **Argument Schema Parsing** (lines 35-39): Iterates through the `inputSchema['properties']` dictionary to extract argument metadata
3. **Type Dictionary Construction** (lines 37-39): Creates `Argument` TypedDict instances with `name`, `description`, and `type` fields
4. **Tool Assembly** (line 40): Combines all metadata into a `Tool` TypedDict with `name`, `description`, and `arguments` fields

The TypedDict definitions at [tests/test_readme.py:15-24]() provide type safety for this data structure:

| TypedDict | Fields | Purpose |
|-----------|--------|---------|
| `Argument` | `name`, `description`, `type` | Represents a single tool parameter |
| `Tool` | `name`, `description`, `arguments` | Represents a complete tool definition |

**Sources:** [tests/test_readme.py:15-24](), [tests/test_readme.py:27-40]()

## Template Structure

The `README.md.jinja` template at [tests/README.md.jinja:1-265]() defines the complete structure of the generated README. The template uses Jinja2 control structures to dynamically generate documentation sections:

### Available Tools Section

The tools section (lines 13-24) uses a Jinja2 loop to generate documentation for each tool:

```
{% for tool in tools -%}
* `{{ tool.name }}` - {{ tool.description }}
{%- if tool.arguments %}
  * Arguments:
{%- for argument in tool.arguments %}
    * `{{ argument.name }}` ({{ argument.type }}) - {{ argument.description }}
{%- endfor %}
{%- endif %}

{% endfor %}
```

This loop structure:
1. Iterates through the `tools` list provided during rendering
2. Outputs each tool name in backticks with its description
3. Conditionally renders the "Arguments:" subsection if arguments exist
4. Iterates through each argument to display its name, type, and description

### Static Content Sections

The template also includes extensive static content for:
- Installation instructions (lines 25-34)
- Authentication setup (lines 35-43)
- Manual server execution (lines 44-71)
- MCP client configuration examples (lines 87-189)
- Example interactions (lines 190-240)
- Getting started guide (lines 242-255)
- Contributing and license information (lines 256-265)

**Sources:** [tests/README.md.jinja:13-24](), [tests/README.md.jinja:1-265]()

## Template Rendering and Output

The final stage of the generation process renders the template and writes the output to the project root:

```mermaid
graph LR
    TOOLSLIST["tools: list[Tool]<br/>(extracted metadata)"]
    TEMPLATERENDER["template.render(tools=tools)"]
    READMESTR["readme: str<br/>(rendered markdown)"]
    FILEOPEN["open('README.md', 'w')"]
    FILEWRITE["f.write(readme)"]
    READMEMD["README.md<br/>(project root)"]
    
    TOOLSLIST --> TEMPLATERENDER
    TEMPLATERENDER --> READMESTR
    READMESTR --> FILEOPEN
    FILEOPEN --> FILEWRITE
    FILEWRITE --> READMEMD
```

**Diagram: Template Rendering Pipeline**

The rendering process at [tests/test_readme.py:42-44]():
1. **Line 42**: Calls `template.render(tools=tools)` to generate the complete README content as a string
2. **Line 43**: Opens `README.md` in write mode in the current working directory (project root)
3. **Line 44**: Writes the rendered content to the file

The `render()` method receives the `tools` list as a context variable, making it available to the template's Jinja2 expressions and control structures.

**Sources:** [tests/test_readme.py:42-44]()

## Execution Context

The documentation generation is triggered as part of the test suite through pytest:

```mermaid
graph TB
    PYTEST["pytest execution"]
    VCRDECO["@pytest.mark.vcr<br/>VCR recording decorator"]
    ANYIODECO["@pytest.mark.anyio<br/>Async test marker"]
    TESTFUNC["test_generate_readme(session)"]
    SESSIONFIX["session: ClientSession<br/>(conftest.py fixture)"]
    MCPSERVER["MCP Server Instance<br/>(subprocess)"]
    
    PYTEST --> VCRDECO
    PYTEST --> ANYIODECO
    VCRDECO --> TESTFUNC
    ANYIODECO --> TESTFUNC
    
    TESTFUNC --> SESSIONFIX
    SESSIONFIX --> MCPSERVER
    
    TESTFUNC --> GENERATION["Documentation<br/>Generation Logic"]
```

**Diagram: Test Execution Context**

The test function at [tests/test_readme.py:27-44]() is decorated with:
- `@pytest.mark.vcr` (line 12): Enables VCR cassette recording/playback for HTTP interactions
- `@pytest.mark.anyio` (line 12): Marks the test as asynchronous using anyio

The `session` parameter is a pytest fixture that provides a `ClientSession` instance connected to the MCP server. This fixture is defined in `conftest.py` and handles server lifecycle management.

**Sources:** [tests/test_readme.py:12](), [tests/test_readme.py:27-44]()

## Running Documentation Generation

To regenerate the README, execute the specific test function:

```bash
pytest tests/test_readme.py::test_generate_readme -v
```

The test will:
1. Start an MCP server instance using the `session` fixture
2. Query the server for available tools
3. Extract and transform tool metadata
4. Render the template with the metadata
5. Write the output to `README.md`

The generation process is also automatically executed as part of the CI pipeline when running the full test suite, ensuring that the README stays synchronized with code changes.

For information about the broader testing infrastructure, see [Running Tests](#6.2). For details about CI/CD workflows, see [Continuous Integration](#8.1).

**Sources:** [tests/test_readme.py:27-44]()

## Data Structures

The following table summarizes the key data structures used in the documentation generation system:

| Structure | Location | Fields | Purpose |
|-----------|----------|--------|---------|
| `Argument` | [tests/test_readme.py:15-18]() | `name: str`<br/>`description: str`<br/>`type: str` | Represents a tool parameter with its metadata |
| `Tool` | [tests/test_readme.py:21-24]() | `name: str`<br/>`description: str`<br/>`arguments: list[Argument]` | Represents a complete tool definition for template rendering |
| `tools: list[Tool]` | [tests/test_readme.py:28]() | List of Tool TypedDict instances | Context variable passed to Jinja2 template |

These TypedDicts provide type safety and IDE support during the metadata extraction and template rendering process.

**Sources:** [tests/test_readme.py:15-24](), [tests/test_readme.py:28]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document explains the dependency management system used by logfire-mcp, which relies on the modern Python package manager `uv` for both runtime and development dependencies. The system ensures reproducible builds through lock files and dynamic versioning through Git history.

For information about the development environment setup and using these dependencies in practice, see [Development Environment Setup](#6.1). For details about the CI/CD pipeline that validates and publishes these dependencies, see [CI/CD and Publishing](#8).

---

## Overview

The logfire-mcp project uses `uv` as its primary dependency manager, configured through [pyproject.toml:1-81](). The system manages three distinct categories of dependencies:

1. **Build dependencies** - Required to build the package itself
2. **Runtime dependencies** - Required to run the MCP server
3. **Development dependencies** - Required for testing, linting, and development workflows

All dependencies are locked in `uv.lock` to ensure reproducible installations across environments and contributors.

**Dependency Management Architecture**

```mermaid
graph TB
    subgraph "Source Configuration"
        PYPROJECT["pyproject.toml"]
        BUILD_SYSTEM["[build-system]"]
        RUNTIME["[project.dependencies]"]
        DEV["[dependency-groups.dev]"]
    end
    
    subgraph "Package Managers"
        UV["uv package manager"]
        PIP["pip (fallback)"]
    end
    
    subgraph "Resolution"
        RESOLVE["Dependency Resolution"]
        LOCK["uv.lock file"]
    end
    
    subgraph "Build System"
        HATCHLING["hatchling"]
        UV_DYN["uv-dynamic-versioning"]
        GIT["Git history"]
    end
    
    subgraph "Installed Dependencies"
        RT_INSTALLED["Runtime packages:<br/>logfire, mcp, python-dotenv"]
        DEV_INSTALLED["Dev packages:<br/>ruff, pyright, pytest-recording"]
    end
    
    PYPROJECT --> BUILD_SYSTEM
    PYPROJECT --> RUNTIME
    PYPROJECT --> DEV
    
    BUILD_SYSTEM --> HATCHLING
    BUILD_SYSTEM --> UV_DYN
    GIT --> UV_DYN
    
    RUNTIME --> UV
    DEV --> UV
    UV --> RESOLVE
    RESOLVE --> LOCK
    
    LOCK --> RT_INSTALLED
    LOCK --> DEV_INSTALLED
    
    HATCHLING -.->|build backend| UV
    UV_DYN -.->|dynamic version| HATCHLING
```

**Sources:** [pyproject.toml:1-81]()

---

## Build System Configuration

The build system is configured in [pyproject.toml:1-11]() and uses two primary tools:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `hatchling` | Build backend for creating wheels and source distributions | [pyproject.toml:3]() |
| `uv-dynamic-versioning` | Generates PEP 440 compliant versions from Git history | [pyproject.toml:8-11]() |

### Dynamic Versioning

The project uses `uv-dynamic-versioning` to automatically generate version numbers based on Git tags and commits. This eliminates manual version management and ensures versions follow semantic versioning principles.

**Configuration:**
- **VCS source:** Git ([pyproject.toml:9]())
- **Style:** PEP 440 compliant ([pyproject.toml:10]())
- **Bump:** Enabled to automatically increment versions ([pyproject.toml:11]())

The dynamic version is declared in [pyproject.toml:15]() where `version` is listed in the `dynamic` array, instructing the build system to generate it at build time rather than storing it statically.

**Build System Flow**

```mermaid
sequenceDiagram
    participant USER as "Developer/CI"
    participant UV as "uv build"
    participant HATCH as "hatchling"
    participant VERSIONPLUG as "uv-dynamic-versioning"
    participant GIT as "Git Repository"
    participant ARTIFACTS as "Build Artifacts"
    
    USER->>UV: "uv build"
    UV->>HATCH: Invoke build backend
    HATCH->>VERSIONPLUG: Request version
    VERSIONPLUG->>GIT: Query tags and commits
    GIT-->>VERSIONPLUG: Latest tag + commit count
    VERSIONPLUG-->>HATCH: PEP 440 version string
    HATCH->>HATCH: Build wheel with version
    HATCH->>HATCH: Build sdist with version
    HATCH-->>ARTIFACTS: "logfire_mcp-{version}-py3-none-any.whl"
    HATCH-->>ARTIFACTS: "logfire_mcp-{version}.tar.gz"
    ARTIFACTS-->>USER: Distributable packages
```

**Sources:** [pyproject.toml:1-11](), [pyproject.toml:15]()

---

## Runtime Dependencies

Runtime dependencies are declared in [pyproject.toml:33]() and represent the minimal set of packages required to run the logfire-mcp server. The project requires Python 3.11 or higher ([pyproject.toml:22]()).

### Core Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `logfire` | `>=3.7.1` | Pydantic Logfire SDK for API authentication and client functionality |
| `mcp[cli]` | `>=1.10.0` | Model Context Protocol framework with CLI extras for stdio transport |
| `python-dotenv` | `>=1.1.1` | Environment variable loading from `.env` files |

**Dependency Purposes:**

1. **logfire (>=3.7.1):** Provides the `AsyncLogfireQueryClient` used in [logfire_mcp/main.py]() for querying the Logfire platform APIs. The version constraint ensures compatibility with the query interface and authentication mechanisms.

2. **mcp[cli] (>=1.10.0):** Supplies the `FastMCP` framework and stdio transport capabilities. The `[cli]` extras include the necessary components for running as a stdio-based MCP server that communicates with clients like Cursor and Claude Desktop.

3. **python-dotenv (>=1.1.1):** Enables automatic loading of environment variables from `.env` files, simplifying configuration management for read tokens and base URLs.

**Runtime Dependency Graph**

```mermaid
graph LR
    subgraph "logfire-mcp Application"
        MAIN["logfire_mcp/__main__.py"]
        FACTORY["logfire_mcp/main.py<br/>app_factory()"]
        TOOLS["Tool implementations"]
    end
    
    subgraph "Runtime Dependencies"
        LOGFIRE["logfire>=3.7.1<br/>AsyncLogfireQueryClient"]
        MCP["mcp[cli]>=1.10.0<br/>FastMCP framework"]
        DOTENV["python-dotenv>=1.1.1<br/>load_dotenv()"]
    end
    
    subgraph "External Services"
        API["Logfire REST APIs"]
    end
    
    MAIN --> DOTENV
    MAIN --> FACTORY
    FACTORY --> MCP
    FACTORY --> LOGFIRE
    TOOLS --> LOGFIRE
    LOGFIRE --> API
    
    MCP -.->|"provides FastMCP class"| FACTORY
    DOTENV -.->|"loads LOGFIRE_READ_TOKEN"| MAIN
    LOGFIRE -.->|"HTTP client"| TOOLS
```

**Sources:** [pyproject.toml:22](), [pyproject.toml:33]()

---

## Development Dependencies

Development dependencies are defined in the `[dependency-groups.dev]` section at [pyproject.toml:43-51](). These packages are not installed when users install logfire-mcp via `uvx` or `pip`, but are required for contributors working on the codebase.

### Development Dependency Breakdown

| Package | Version Constraint | Primary Use Case |
|---------|-------------------|------------------|
| `devtools` | `>=0.12.2` | Debugging utilities and development helpers |
| `inline-snapshot[black]` | `>=0.24.0` | Snapshot testing with inline code formatting |
| `jinja2` | `>=3.1.6` | README template generation from [README.md.jinja]() |
| `pyright` | `>=1.1.403` | Static type checking for Python code |
| `pytest-recording` | `>=0.13.4` | VCR cassette recording for HTTP request mocking |
| `ruff` | (no constraint) | Linting and code formatting |

### Tool Integration

**Code Quality Tools Configuration**

```mermaid
graph TB
    subgraph "Development Tools"
        RUFF["ruff"]
        PYRIGHT["pyright"]
        PYTEST["pytest"]
        JINJA["jinja2"]
    end
    
    subgraph "Configuration Sources"
        PYPROJECT_RUFF["[tool.ruff]<br/>pyproject.toml:53-73"]
        PYPROJECT_SNAPSHOT["[tool.inline-snapshot]<br/>pyproject.toml:75-80"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end
    
    subgraph "Source Code"
        PY_FILES["logfire_mcp/*.py"]
        TEST_FILES["tests/*.py"]
        README_JINJA["README.md.jinja"]
    end
    
    subgraph "Outputs"
        FORMATTED["Formatted code"]
        TYPE_ERRORS["Type errors"]
        TEST_RESULTS["Test results"]
        README["README.md"]
    end
    
    PYPROJECT_RUFF --> RUFF
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYRIGHT
    PYPROJECT_SNAPSHOT --> PYTEST
    
    PY_FILES --> RUFF
    PY_FILES --> PYRIGHT
    TEST_FILES --> PYTEST
    README_JINJA --> JINJA
    
    RUFF --> FORMATTED
    PYRIGHT --> TYPE_ERRORS
    PYTEST --> TEST_RESULTS
    JINJA --> README
```

**Sources:** [pyproject.toml:43-51]()

### Ruff Configuration

Ruff serves as both the linter and formatter for the project. Its configuration in [pyproject.toml:53-73]() includes:

- **Line length:** 120 characters ([pyproject.toml:54]())
- **Enabled rule sets:** Quote consistency (Q), unused noqa comments (RUF100), complexity checks (C90), modern Python upgrades (UP), import sorting (I), and banned imports (TID251) ([pyproject.toml:57-65]())
- **Quote style:** Single quotes for inline strings, double quotes for multiline ([pyproject.toml:67]())
- **Import formatting:** Combined as-imports enabled ([pyproject.toml:68]())

### Inline Snapshot Integration

The `inline-snapshot` tool is configured to use `ruff` for formatting snapshot code ([pyproject.toml:76]()). Two convenience shortcuts are defined:

- **snap-fix:** Create and fix snapshots ([pyproject.toml:79]())
- **snap:** Create snapshots only ([pyproject.toml:80]())

**Sources:** [pyproject.toml:53-80]()

---

## Lock File and Reproducibility

The `uv.lock` file (not shown in sources but referenced in system diagrams) provides deterministic dependency resolution. When contributors or CI systems run `uv sync`, they receive identical dependency versions, ensuring:

1. **Consistent testing environments** across developer machines and CI runners
2. **Reproducible builds** that match the exact versions tested during development
3. **Transitive dependency locking** including sub-dependencies of declared packages

### Lock File Workflow

**Dependency Resolution Process**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant PYPROJECT as "pyproject.toml"
    participant UV as "uv resolver"
    participant LOCK as "uv.lock"
    participant VENV as "Virtual Environment"
    
    Note over DEV,LOCK: Initial Setup or Dependency Addition
    
    DEV->>PYPROJECT: Add/modify dependency
    DEV->>UV: "uv lock"
    UV->>PYPROJECT: Read dependencies
    UV->>UV: Resolve full dependency tree
    UV->>LOCK: Write locked versions
    
    Note over DEV,VENV: Installation
    
    DEV->>UV: "uv sync"
    UV->>LOCK: Read locked versions
    UV->>VENV: Install exact versions
    VENV-->>DEV: Ready environment
    
    Note over DEV,VENV: Reproducing Environment
    
    DEV->>UV: "uv sync" (on different machine)
    UV->>LOCK: Read same locked versions
    UV->>VENV: Install identical packages
    VENV-->>DEV: Identical environment
```

### Updating Dependencies

To update dependencies while maintaining the lock file:

```bash
# Update all dependencies to latest compatible versions
uv lock --upgrade

# Update specific package only
uv lock --upgrade-package logfire

# Sync environment after lock update
uv sync
```

**Sources:** Referenced in high-level architecture diagrams

---

## Dependency Version Constraints

The project uses minimal version constraints ([pyproject.toml:33]()) rather than pinning exact versions, following best practices for library distribution:

### Runtime Constraint Strategy

| Constraint Type | Example | Rationale |
|----------------|---------|-----------|
| Lower bound only | `>=3.7.1` | Ensures minimum required features while allowing bug fixes |
| No upper bound | No `<4.0` constraints | Avoids blocking users from getting security updates |

This strategy allows:
- Users to receive security patches without waiting for logfire-mcp updates
- Compatibility with other packages that depend on newer versions
- Flexibility in dependency resolution in larger applications

### Python Version Requirement

The project requires Python 3.11 or higher ([pyproject.toml:22]()), supporting Python 3.11, 3.12, and 3.13 as declared in the classifiers ([pyproject.toml:29-31]()). This requirement is driven by:

- Modern async/await features used in `AsyncLogfireQueryClient`
- Type annotation features leveraged throughout the codebase
- Performance improvements in recent Python releases

**Sources:** [pyproject.toml:22](), [pyproject.toml:29-33]()

---

## Package Distribution Metadata

The dependency configuration includes package distribution metadata used when publishing to PyPI:

**Project Metadata Summary**

| Field | Value | Location |
|-------|-------|----------|
| Package name | `logfire-mcp` | [pyproject.toml:14]() |
| Authors | Marcelo Trylesinski, Samuel Colvin | [pyproject.toml:17-20]() |
| License | MIT | [pyproject.toml:23-24]() |
| Development status | Beta | [pyproject.toml:26]() |
| Entry point | `logfire-mcp` command | [pyproject.toml:36]() |

The entry point at [pyproject.toml:35-36]() defines the `logfire-mcp` console script that maps to `logfire_mcp.__main__:main`, enabling users to run the server via:

```bash
uvx logfire-mcp --read-token=<token>
```

**Sources:** [pyproject.toml:13-41]()

---

## Integration with Build and CI Systems

The dependency configuration integrates with multiple build and continuous integration systems:

**Build and CI Integration Flow**

```mermaid
graph TB
    subgraph "Source Control"
        GIT_COMMIT["Git commit"]
        PYPROJECT["pyproject.toml"]
        LOCK["uv.lock"]
    end
    
    subgraph "CI Pipeline"
        LINT_JOB["Lint job"]
        TEST_JOB["Test job<br/>Python 3.11-3.13"]
        BUILD_JOB["Build job"]
    end
    
    subgraph "Dependency Installation"
        UV_SYNC_LINT["uv sync<br/>(dev dependencies)"]
        UV_SYNC_TEST["uv sync<br/>(all dependencies)"]
        UV_BUILD["uv build"]
    end
    
    subgraph "Validation Steps"
        RUFF_CHECK["ruff check/format"]
        PYRIGHT_CHECK["pyright"]
        PYTEST_RUN["pytest"]
    end
    
    subgraph "Artifacts"
        WHEEL["Wheel file"]
        SDIST["Source distribution"]
    end
    
    GIT_COMMIT --> LINT_JOB
    GIT_COMMIT --> TEST_JOB
    
    LINT_JOB --> UV_SYNC_LINT
    TEST_JOB --> UV_SYNC_TEST
    
    PYPROJECT --> UV_SYNC_LINT
    PYPROJECT --> UV_SYNC_TEST
    LOCK --> UV_SYNC_LINT
    LOCK --> UV_SYNC_TEST
    
    UV_SYNC_LINT --> RUFF_CHECK
    UV_SYNC_LINT --> PYRIGHT_CHECK
    UV_SYNC_TEST --> PYTEST_RUN
    
    RUFF_CHECK --> BUILD_JOB
    PYRIGHT_CHECK --> BUILD_JOB
    PYTEST_RUN --> BUILD_JOB
    
    BUILD_JOB --> UV_BUILD
    PYPROJECT --> UV_BUILD
    
    UV_BUILD --> WHEEL
    UV_BUILD --> SDIST
```

The CI system (detailed in [CI/CD and Publishing](#8)) relies on the locked dependencies to ensure:

1. **Consistent linting** across all contributors using the same ruff version
2. **Reproducible test results** with identical dependency versions
3. **Reliable builds** with verified compatible dependency combinations

**Sources:** [pyproject.toml:1-81](), high-level architecture diagrams

---

# Page: Runtime Dependencies

# Runtime Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the runtime dependencies required by logfire-mcp to function. These are the packages that must be installed for the MCP server to operate, as distinct from development dependencies used only during development and testing.

For information about development dependencies, see [Development Dependencies](#7.2). For information about how dependencies are locked and resolved, see [Lock File and Reproducibility](#7.3).

## Overview

The logfire-mcp package declares three runtime dependencies in [pyproject.toml:33](). These dependencies provide the core functionality for MCP protocol implementation, Logfire API communication, and environment configuration.

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `logfire` | 3.7.1 | Pydantic Logfire SDK for API communication and query execution |
| `mcp[cli]` | 1.10.0 | Model Context Protocol implementation with CLI transport support |
| `python-dotenv` | 1.1.1 | Environment variable loading from `.env` files |

**Sources:** [pyproject.toml:33]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "logfire-mcp Application"
        MAIN["__main__.py<br/>CLI Entry Point"]
        FACTORY["main.py<br/>app_factory"]
        CLIENT["AsyncLogfireQueryClient"]
        TOOLS["Tool Implementations"]
    end
    
    subgraph "Runtime Dependencies"
        LOGFIRE["logfire>=3.7.1"]
        MCP["mcp[cli]>=1.10.0"]
        DOTENV["python-dotenv>=1.1.1"]
    end
    
    subgraph "MCP Components"
        FASTMCP["FastMCP"]
        STDIO["stdio Transport"]
        SERVER["Server Implementation"]
    end
    
    MAIN -->|"loads .env files"| DOTENV
    MAIN -->|"creates FastMCP app"| MCP
    
    FACTORY -->|"imports FastMCP"| MCP
    FACTORY -->|"creates client"| CLIENT
    
    CLIENT -->|"HTTP requests to Logfire API"| LOGFIRE
    TOOLS -->|"uses client methods"| CLIENT
    
    MCP -->|"provides"| FASTMCP
    MCP -->|"provides"| STDIO
    MCP -->|"provides"| SERVER
    
    FASTMCP -->|"registers"| TOOLS
    STDIO -->|"transport for"| SERVER
```

**Dependency Usage Flow**

This diagram shows how each runtime dependency is consumed by different components of logfire-mcp. The `python-dotenv` package is used at the CLI entry point, `mcp[cli]` provides the FastMCP framework, and `logfire` enables communication with the Logfire platform.

**Sources:** [pyproject.toml:33](), [logfire_mcp/__main__.py](), [logfire_mcp/main.py]()

## Core Dependencies

### logfire (>=3.7.1)

The `logfire` package is the official Pydantic Logfire SDK. This dependency provides the HTTP client infrastructure for communicating with the Logfire platform's REST APIs.

**Primary Usage:**
- The `AsyncLogfireQueryClient` class instantiates an HTTP client from the `logfire` package
- Used to authenticate requests with read tokens
- Executes SQL queries against the DataFusion database via `/v1/query` endpoints
- Fetches metadata from endpoints like `/v1/read-token-info` and `/v1/schemas`

**Version Constraint:** The minimum version 3.7.1 ensures compatibility with the query API features used by logfire-mcp. This version includes necessary fixes and features for async query execution.

**Key Code References:**
- Client initialization occurs in the lifespan context in [logfire_mcp/main.py]()
- The client is stored in `MCPState.logfire_client` and passed to all tool implementations

**Sources:** [pyproject.toml:33](), [logfire_mcp/main.py]()

### mcp[cli] (>=1.10.0)

The `mcp` package with the `cli` extra provides the Model Context Protocol implementation. The `[cli]` extra specifically includes dependencies for command-line interface support and stdio transport.

**Primary Usage:**
- Provides the `FastMCP` class that serves as the application framework
- Implements the stdio transport layer for communication with MCP clients
- Handles JSON-RPC message serialization/deserialization
- Manages tool registration and invocation lifecycle
- Provides the CLI runner infrastructure

**Version Constraint:** Version 1.10.0 or higher is required for compatibility with the FastMCP API and lifespan management features used by logfire-mcp.

**The [cli] Extra:** This extra includes:
- Click-based CLI framework components
- stdio transport implementation
- Additional utilities for building command-line MCP servers

**Key Code References:**
- `FastMCP` is imported and instantiated in [logfire_mcp/main.py]()
- The `app.run(transport='stdio')` method is called in [logfire_mcp/__main__.py]()
- Tool registration uses the `@mcp.tool()` decorator pattern

```mermaid
graph LR
    subgraph "mcp[cli] Components"
        FASTMCP_PKG["FastMCP Class"]
        STDIO_PKG["stdio Transport"]
        CLICK_PKG["Click CLI Framework"]
        SERVER_PKG["MCP Server Implementation"]
    end
    
    subgraph "logfire-mcp Usage"
        APP_FACTORY["app_factory function"]
        MAIN_RUN["main function"]
        TOOL_REG["Tool Registration"]
    end
    
    APP_FACTORY -->|"instantiates"| FASTMCP_PKG
    MAIN_RUN -->|"uses"| STDIO_PKG
    MAIN_RUN -->|"uses"| CLICK_PKG
    TOOL_REG -->|"decorates with"| FASTMCP_PKG
    
    FASTMCP_PKG -.->|"manages"| SERVER_PKG
    STDIO_PKG -.->|"transports to"| SERVER_PKG
```

**MCP Package Integration**

This diagram shows how the `mcp[cli]` package components integrate with logfire-mcp's architecture. The FastMCP class provides the core framework, while stdio transport and CLI utilities enable command-line operation.

**Sources:** [pyproject.toml:33](), [logfire_mcp/main.py](), [logfire_mcp/__main__.py]()

### python-dotenv (>=1.1.1)

The `python-dotenv` package enables loading environment variables from `.env` files. This provides a convenient mechanism for configuring the Logfire read token without exposing it in configuration files or command-line arguments.

**Primary Usage:**
- Loads environment variables from `.env` files when present
- Supports `LOGFIRE_READ_TOKEN` and `LOGFIRE_BASE_URL` configuration
- Allows users to keep sensitive tokens outside of version control
- Provides fallback mechanism when explicit CLI arguments are not provided

**Version Constraint:** Version 1.1.1 or higher ensures compatibility with Python 3.11+ and includes important bug fixes for environment variable parsing.

**Configuration Precedence:**
1. Command-line arguments (`--read-token`, `--base-url`)
2. Environment variables from `.env` file
3. System environment variables

**Key Code References:**
- Environment loading occurs at the CLI entry point in [logfire_mcp/__main__.py]()
- The `load_dotenv()` function is called before parsing CLI arguments
- Token resolution checks environment variables if CLI arguments are not provided

**Sources:** [pyproject.toml:33](), [logfire_mcp/__main__.py]()

## Dependency Resolution and Installation

```mermaid
graph TB
    subgraph "Package Definition"
        PYPROJECT["pyproject.toml<br/>dependencies field"]
    end
    
    subgraph "Installation Methods"
        UVX["uvx logfire-mcp"]
        PIP["pip install logfire-mcp"]
        UV["uv pip install logfire-mcp"]
    end
    
    subgraph "Dependency Resolution"
        RESOLVER["Package Resolver"]
        PYPI["PyPI Package Index"]
    end
    
    subgraph "Installed Packages"
        LOGFIRE_INSTALLED["logfire 3.7.1+"]
        MCP_INSTALLED["mcp 1.10.0+<br/>+ cli extras"]
        DOTENV_INSTALLED["python-dotenv 1.1.1+"]
    end
    
    subgraph "Transitive Dependencies"
        HTTPX["httpx"]
        PYDANTIC["pydantic"]
        CLICK["click"]
        OTHERS["... other transitive deps"]
    end
    
    PYPROJECT -->|"declares"| RESOLVER
    
    UVX -->|"resolves via"| RESOLVER
    PIP -->|"resolves via"| RESOLVER
    UV -->|"resolves via"| RESOLVER
    
    RESOLVER -->|"fetches from"| PYPI
    
    RESOLVER -->|"installs"| LOGFIRE_INSTALLED
    RESOLVER -->|"installs"| MCP_INSTALLED
    RESOLVER -->|"installs"| DOTENV_INSTALLED
    
    LOGFIRE_INSTALLED -->|"depends on"| HTTPX
    LOGFIRE_INSTALLED -->|"depends on"| PYDANTIC
    MCP_INSTALLED -->|"depends on"| CLICK
    MCP_INSTALLED -->|"depends on"| OTHERS
```

**Dependency Installation Flow**

This diagram illustrates how runtime dependencies are resolved and installed. When logfire-mcp is installed via uvx, pip, or uv, the package resolver reads the dependencies from `pyproject.toml`, fetches compatible versions from PyPI, and installs them along with their transitive dependencies.

**Sources:** [pyproject.toml:33]()

## Version Constraints Rationale

| Dependency | Constraint | Rationale |
|------------|-----------|-----------|
| `logfire>=3.7.1` | Minimum version only | Ensures async query API is available; allows newer versions for bug fixes and features |
| `mcp[cli]>=1.10.0` | Minimum version only | Requires FastMCP lifespan support; allows protocol updates |
| `python-dotenv>=1.1.1` | Minimum version only | Ensures Python 3.11+ compatibility; stable API unlikely to break |

**Upper Bound Policy:** None of the runtime dependencies specify upper version bounds. This follows modern Python packaging best practices:
- Allows users to benefit from security updates and bug fixes
- Reduces dependency conflicts in larger projects
- Assumes semantic versioning compliance by upstream packages

**Python Version Requirement:** All runtime dependencies must support Python 3.11 or higher, as declared in [pyproject.toml:22]().

**Sources:** [pyproject.toml:22](), [pyproject.toml:33]()

## Dependency Matrix

The following table shows how runtime dependencies are used across different modules:

| Dependency | Used In | Purpose |
|------------|---------|---------|
| `logfire` | [logfire_mcp/main.py]() | Client instantiation, API communication |
| `logfire` | [logfire_mcp/tools.py]() | Query execution, response handling |
| `mcp[cli]` | [logfire_mcp/__main__.py]() | CLI entry point, server lifecycle |
| `mcp[cli]` | [logfire_mcp/main.py]() | FastMCP app creation, tool registration |
| `python-dotenv` | [logfire_mcp/__main__.py]() | Environment variable loading |

**Sources:** [logfire_mcp/__main__.py](), [logfire_mcp/main.py]()

## Installation Verification

Users can verify that runtime dependencies are correctly installed by checking the package versions:

```bash
# Check installed version
uvx logfire-mcp --version

# Verify dependencies are available
python -c "import logfire; import mcp; import dotenv; print('All dependencies available')"
```

For troubleshooting dependency issues, see the [Installation](#2.1) page for system requirements and common installation problems.

**Sources:** [pyproject.toml:35-36]()

---

# Page: Development Dependencies

# Development Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the development dependencies used in the logfire-mcp project. These dependencies are tools and libraries required for developing, testing, and maintaining the codebase but are not needed for running the application itself. For runtime dependencies that are required when using logfire-mcp as an MCP server, see [Runtime Dependencies](#7.1). For information about how these dependencies are locked and managed, see [Lock File and Reproducibility](#7.3).

## Overview

Development dependencies are defined in the `dependency-groups.dev` section of [pyproject.toml:43-51]() and are organized into several categories based on their purpose: code quality enforcement, testing infrastructure, debugging utilities, and documentation generation. These dependencies are installed automatically when setting up the development environment as described in [Development Environment Setup](#6.1).

## Development Dependency Categories

```mermaid
graph TB
    subgraph "pyproject.toml dependency-groups.dev"
        DEV["[dependency-groups]<br/>dev"]
    end
    
    subgraph "Code Quality Tools"
        RUFF["ruff<br/>Linter & Formatter"]
        PYRIGHT["pyright>=1.1.403<br/>Type Checker"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST_REC["pytest-recording>=0.13.4<br/>VCR Cassettes"]
        INLINE["inline-snapshot[black]>=0.24.0<br/>Snapshot Testing"]
    end
    
    subgraph "Development Utilities"
        DEVTOOLS["devtools>=0.12.2<br/>Debugging Helper"]
        JINJA["jinja2>=3.1.6<br/>Template Rendering"]
    end
    
    subgraph "Configuration Files"
        RUFF_CONF["[tool.ruff]<br/>pyproject.toml:53-73"]
        SNAP_CONF["[tool.inline-snapshot]<br/>pyproject.toml:75-80"]
        PRECOMMIT[".pre-commit-config.yaml<br/>Hook Definitions"]
    end
    
    subgraph "Usage Contexts"
        MAKE["Makefile<br/>Task Automation"]
        CICD["GitHub Actions<br/>CI Workflows"]
        LOCAL["Local Development<br/>Pre-commit Hooks"]
    end
    
    DEV --> RUFF
    DEV --> PYRIGHT
    DEV --> PYTEST_REC
    DEV --> INLINE
    DEV --> DEVTOOLS
    DEV --> JINJA
    
    RUFF -.->|configured by| RUFF_CONF
    INLINE -.->|configured by| SNAP_CONF
    
    RUFF_CONF --> MAKE
    RUFF_CONF --> CICD
    RUFF_CONF --> LOCAL
    
    PYRIGHT --> MAKE
    PYRIGHT --> CICD
    PYRIGHT --> LOCAL
    
    PYTEST_REC --> MAKE
    PYTEST_REC --> CICD
    
    INLINE --> MAKE
    
    JINJA --> MAKE
    DEVTOOLS --> LOCAL
```

**Sources**: [pyproject.toml:43-51]()

## Code Quality Dependencies

### ruff

`ruff` is an extremely fast Python linter and code formatter written in Rust. It serves dual purposes in the project: linting to catch code quality issues and formatting to ensure consistent code style.

**Configuration**: [pyproject.toml:53-73]()

Key configuration aspects:
- **Line length**: Set to 120 characters ([pyproject.toml:54]())
- **Enabled rules**: Includes quote style enforcement (Q), unused noqa comments (RUF100), assignment in assert detection (RUF018), complexity checks (C90), modern Python upgrades (UP), import sorting (I), and banned import detection (TID251) ([pyproject.toml:57-65]())
- **Quote style**: Single quotes for inline strings, double quotes for multiline strings ([pyproject.toml:67]())
- **Import style**: Combines `as` imports when possible ([pyproject.toml:68]())

Usage contexts:
- Pre-commit hooks for automatic formatting and linting
- Makefile targets for manual invocation
- CI pipeline for validating code quality

### pyright (>=1.1.403)

`pyright` is a static type checker for Python maintained by Microsoft. It validates type annotations and catches type-related errors before runtime.

**Minimum version**: 1.1.403 ensures compatibility with recent Python type system features and provides consistent type checking across development environments.

Usage contexts:
- Pre-commit hooks for type checking modified files
- Makefile targets for full project type checking
- CI pipeline for enforcing type safety
- IDE integration for real-time type feedback

**Sources**: [pyproject.toml:44-51](), [pyproject.toml:53-73]()

## Testing Infrastructure Dependencies

### pytest-recording (>=0.13.4)

`pytest-recording` is a pytest plugin that provides VCR (Video Cassette Recorder) functionality for HTTP interactions. It records HTTP requests and responses during test execution and replays them in subsequent runs, enabling deterministic testing without network dependencies.

**Key features**:
- Records actual HTTP interactions with Logfire APIs during initial test runs
- Replays recorded interactions from cassette files in subsequent runs
- Enables offline testing and faster test execution
- Prevents test flakiness from network issues

Integration points:
- Used in test fixtures defined in `conftest.py`
- Cassette files stored for replay
- Enables testing of `AsyncLogfireQueryClient` without live API access

### inline-snapshot[black] (>=0.24.0)

`inline-snapshot` is a pytest plugin that enables snapshot testing with inline assertions. The `[black]` extra indicates it includes the Black formatter for snapshot formatting.

**Configuration**: [pyproject.toml:75-80]()

Key configuration aspects:
- **Format command**: Uses `ruff format` instead of Black ([pyproject.toml:76]())
- **Shortcuts**: Defines `snap-fix` for creating and fixing snapshots, and `snap` for creating only ([pyproject.toml:78-80]())

Usage pattern:
- Snapshots are embedded directly in test code
- Automatically updates snapshots when expected output changes
- Provides readable diffs when tests fail
- Formats snapshots using ruff for consistency

**Sources**: [pyproject.toml:46-51](), [pyproject.toml:75-80]()

## Development Utility Dependencies

### devtools (>=0.12.2)

`devtools` is a Python debugging library that provides enhanced printing and debugging capabilities during development.

**Primary features**:
- Pretty printing of complex data structures
- Enhanced debug output with context information
- Better representation of objects during development

Usage context:
- Ad-hoc debugging during development
- Inspecting complex data structures from Logfire API responses
- Development-time troubleshooting

### jinja2 (>=3.1.6)

`jinja2` is a templating engine used for generating dynamic documentation content.

**Usage in project**:
- Renders `README.md.jinja` template to generate `README.md`
- Enables programmatic documentation generation
- Allows embedding dynamic content like tool examples and configuration snippets

Integration:
- Used in documentation generation scripts
- Maintains consistency between code and documentation
- Facilitates automated README updates

**Sources**: [pyproject.toml:45-51]()

## Dependency Installation and Usage

```mermaid
graph LR
    subgraph "Installation"
        UV["uv sync<br/>--group dev"]
    end
    
    subgraph "pyproject.toml Sections"
        DEP_GROUPS["[dependency-groups]<br/>dev list"]
        TOOL_RUFF["[tool.ruff]<br/>config"]
        TOOL_SNAP["[tool.inline-snapshot]<br/>config"]
    end
    
    subgraph "Installed Tools"
        RUFF_BIN["ruff binary"]
        PYRIGHT_BIN["pyright binary"]
        PYTEST_BIN["pytest with plugins"]
        JINJA_LIB["jinja2 library"]
        DEV_LIB["devtools library"]
    end
    
    subgraph "Usage Workflows"
        LINT["make lint<br/>ruff check"]
        FORMAT["make format<br/>ruff format"]
        TYPE["make type-check<br/>pyright"]
        TEST["make test<br/>pytest"]
        GEN["make docs<br/>jinja render"]
    end
    
    UV --> DEP_GROUPS
    DEP_GROUPS --> RUFF_BIN
    DEP_GROUPS --> PYRIGHT_BIN
    DEP_GROUPS --> PYTEST_BIN
    DEP_GROUPS --> JINJA_LIB
    DEP_GROUPS --> DEV_LIB
    
    TOOL_RUFF -.->|configures| RUFF_BIN
    TOOL_SNAP -.->|configures| PYTEST_BIN
    
    RUFF_BIN --> LINT
    RUFF_BIN --> FORMAT
    PYRIGHT_BIN --> TYPE
    PYTEST_BIN --> TEST
    JINJA_LIB --> GEN
```

**Sources**: [pyproject.toml:43-80]()

## Configuration Details

The development dependencies are configured through multiple sections in [pyproject.toml:43-80]():

| Tool | Configuration Section | Key Settings |
|------|----------------------|--------------|
| `ruff` | `[tool.ruff]` and `[tool.ruff.lint]` ([pyproject.toml:53-73]()) | Line length: 120, quote style: single, enabled rule sets: Q, RUF100, RUF018, C90, UP, I, TID251 |
| `ruff` (format) | `[tool.ruff.format]` ([pyproject.toml:70-73]()) | Quote style: single, no docstring code formatting |
| `inline-snapshot` | `[tool.inline-snapshot]` ([pyproject.toml:75-80]()) | Format command: `ruff format`, shortcuts: snap-fix, snap |
| `pyright` | External `pyproject.toml` or `pyrightconfig.json` | Not shown in provided files, likely uses defaults |
| `pytest-recording` | Fixture configuration in `conftest.py` | Not shown in provided files |

## Integration with Development Workflow

Development dependencies integrate into several workflow stages:

1. **Local Development**: Pre-commit hooks run `ruff` and `pyright` on staged files
2. **Manual Verification**: Makefile targets invoke tools for full project checks
3. **Continuous Integration**: GitHub Actions run all quality checks on every push
4. **Test Execution**: pytest plugins enhance testing capabilities
5. **Documentation**: jinja2 generates README from template

The complete development workflow is detailed in [Development Environment Setup](#6.1), [Running Tests](#6.2), and [Code Quality and Linting](#6.3).

**Sources**: [pyproject.toml:43-80]()

## Version Constraints

All development dependencies specify minimum versions to ensure compatibility:

| Dependency | Constraint | Rationale |
|------------|-----------|-----------|
| `devtools` | `>=0.12.2` | Minimum version for required features |
| `inline-snapshot[black]` | `>=0.24.0` | Recent snapshot testing capabilities |
| `jinja2` | `>=3.1.6` | Template rendering features |
| `pyright` | `>=1.1.403` | Type checking compatibility with Python 3.11-3.13 |
| `pytest-recording` | `>=0.13.4` | VCR cassette functionality |
| `ruff` | No constraint | Always use latest for best linting rules |

These constraints are resolved and locked in `uv.lock` as described in [Lock File and Reproducibility](#7.3).

**Sources**: [pyproject.toml:44-51]()

---

# Page: Lock File and Reproducibility

# Lock File and Reproducibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents how `logfire-mcp` uses the `uv.lock` lock file to ensure reproducible builds and consistent dependency resolution across all environments. This includes the lock file structure, dependency resolution process, and integration with the build system.

For information about which runtime dependencies are specified, see [Runtime Dependencies](#7.1). For development dependencies, see [Development Dependencies](#7.2). For setting up a development environment using the lock file, see [Development Environment Setup](#6.1).

## Purpose of the Lock File

The `uv.lock` file serves as a complete snapshot of all resolved dependencies, including transitive dependencies, with exact versions and hashes. This file is generated by the `uv` package manager based on the constraints defined in [pyproject.toml:33-51]().

**Key Guarantees:**
- Identical dependency versions across development, CI, and production environments
- Protection against upstream dependency changes that could break builds
- Fast, deterministic dependency resolution without network queries
- Cryptographic verification of package integrity through hashes

Sources: pyproject.toml, Diagram 5 (Package Distribution and Dependency Management)

## Lock File Generation and Resolution

```mermaid
graph TB
    subgraph "Source Constraints"
        PYPROJECT["pyproject.toml<br/>[project.dependencies]<br/>[dependency-groups.dev]"]
        VERSIONS["Version Constraints:<br/>logfire>=3.7.1<br/>mcp[cli]>=1.10.0<br/>python-dotenv>=1.1.1"]
    end
    
    subgraph "uv Resolution Process"
        UV["uv package manager"]
        RESOLVER["Dependency Resolver"]
        PYPI["PyPI Registry"]
        TRANSITIVE["Transitive Dependencies<br/>pydantic, httpx, etc."]
    end
    
    subgraph "Lock File Output"
        LOCK["uv.lock"]
        EXACT["Exact Versions<br/>package==x.y.z"]
        HASHES["SHA256 Hashes"]
        METADATA["Package Metadata<br/>URLs, dependencies"]
    end
    
    subgraph "Installation"
        SYNC["uv sync"]
        VENV["Virtual Environment<br/>.venv/"]
        INSTALLED["Installed Packages"]
    end
    
    PYPROJECT -->|defines constraints| VERSIONS
    VERSIONS -->|input to| UV
    UV -->|queries| PYPI
    UV -->|runs| RESOLVER
    RESOLVER -->|fetches metadata| TRANSITIVE
    RESOLVER -->|resolves conflicts| UV
    
    UV -->|generates| LOCK
    LOCK -->|contains| EXACT
    LOCK -->|contains| HASHES
    LOCK -->|contains| METADATA
    
    LOCK -->|read by| SYNC
    SYNC -->|creates/updates| VENV
    SYNC -->|installs exact versions| INSTALLED
    
    INSTALLED -.->|validates against| HASHES
```

**Resolution Process Steps:**

1. **Constraint Parsing**: `uv` reads [pyproject.toml:33]() for runtime dependencies and [pyproject.toml:44-51]() for development dependencies
2. **Dependency Graph**: Resolver builds complete transitive dependency graph
3. **Version Selection**: Selects compatible versions satisfying all constraints
4. **Hash Computation**: Downloads packages and computes SHA256 hashes
5. **Lock File Writing**: Writes `uv.lock` with exact versions and metadata

Sources: pyproject.toml:33-51, Diagram 5

## Dependency Resolution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant UV as "uv CLI"
    participant Lock as "uv.lock"
    participant PyPI as "PyPI Registry"
    participant Venv as ".venv/"
    
    Note over Dev,Venv: Initial Setup / Dependency Update
    
    Dev->>UV: uv sync
    UV->>Lock: Read existing lock file
    
    alt Lock file exists and is up-to-date
        Lock-->>UV: Return locked versions
        UV->>Venv: Install from lock file
        Note over UV,Venv: No network queries needed
    else Lock file missing or outdated
        UV->>PyPI: Query package metadata
        PyPI-->>UV: Return available versions
        UV->>UV: Resolve dependency graph
        UV->>PyPI: Download packages
        PyPI-->>UV: Return package files
        UV->>UV: Compute SHA256 hashes
        UV->>Lock: Write uv.lock
        Lock-->>UV: Lock file updated
        UV->>Venv: Install resolved packages
    end
    
    Venv-->>UV: Installation complete
    UV-->>Dev: Environment ready
    
    Note over Dev,Venv: Subsequent Installs
    
    Dev->>UV: uv sync (on another machine)
    UV->>Lock: Read lock file
    Lock-->>UV: Exact versions + hashes
    UV->>Venv: Install from lock file
    Note over UV,Venv: Reproducible installation
```

**Key Commands:**

| Command | Purpose | Lock File Behavior |
|---------|---------|-------------------|
| `uv sync` | Install/sync dependencies | Reads lock file, installs exact versions |
| `uv lock` | Update lock file | Resolves latest compatible versions, writes lock |
| `uv add <package>` | Add new dependency | Updates pyproject.toml and regenerates lock |
| `uv remove <package>` | Remove dependency | Updates pyproject.toml and regenerates lock |

Sources: Diagram 3 (Development and Testing Ecosystem)

## Lock File Structure

The `uv.lock` file uses a custom format that includes:

**Core Components:**

```
[[package]]
name = "logfire"
version = "3.7.1"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "pydantic" },
    { name = "httpx" },
    ...
]
wheels = [
    { url = "...", hash = "sha256:..." }
]
```

**Stored Information:**

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Package identifier | `"logfire"` |
| `version` | Exact version | `"3.7.1"` |
| `source` | Package registry | `{ registry = "https://pypi.org/simple" }` |
| `dependencies` | Direct dependencies | `[{ name = "pydantic" }]` |
| `wheels` | Download URLs + hashes | `{ url = "...", hash = "sha256:..." }` |
| `requires-python` | Python version constraint | `">=3.11"` |

**Dependency Categories in Lock File:**

- **Runtime dependencies** from [pyproject.toml:33](): `logfire`, `mcp[cli]`, `python-dotenv`
- **Development dependencies** from [pyproject.toml:44-51](): `ruff`, `pyright`, `pytest-recording`, etc.
- **Transitive dependencies**: All dependencies of the above (e.g., `pydantic`, `httpx`, `fastapi`)

Sources: pyproject.toml:33-51

## Reproducibility Guarantees

```mermaid
graph LR
    subgraph "Developer Machine"
        DEV_LOCK["uv.lock<br/>logfire==3.7.1<br/>hash: abc123..."]
        DEV_VENV[".venv/<br/>Installed Packages"]
    end
    
    subgraph "CI Environment"
        CI_LOCK["uv.lock<br/>(same file)"]
        CI_VENV["CI .venv/<br/>Installed Packages"]
        CI_TEST["Test Execution"]
    end
    
    subgraph "Production/End User"
        PYPI["PyPI Package<br/>logfire-mcp"]
        USER_INSTALL["uvx logfire-mcp"]
        USER_ENV["Isolated Environment"]
    end
    
    subgraph "Version Control"
        GIT["Git Repository<br/>uv.lock committed"]
    end
    
    GIT -->|cloned by| DEV_LOCK
    GIT -->|cloned by| CI_LOCK
    
    DEV_LOCK -->|uv sync| DEV_VENV
    CI_LOCK -->|uv sync| CI_VENV
    CI_VENV -->|runs| CI_TEST
    
    DEV_LOCK -.->|identical versions| CI_LOCK
    DEV_VENV -.->|identical environment| CI_VENV
    
    DEV_LOCK -->|influences build| PYPI
    PYPI -->|installs from| USER_INSTALL
    USER_INSTALL -->|resolves fresh| USER_ENV
    
    Note1["Reproducible<br/>Development & CI"]
    Note2["Fresh Resolution<br/>for End Users"]
    
    DEV_VENV -.-> Note1
    CI_VENV -.-> Note1
    USER_ENV -.-> Note2
```

**Reproducibility Contexts:**

1. **Development Environment**: All developers get identical package versions when running `uv sync`
2. **CI Pipeline**: GitHub Actions uses `uv sync` to install exact versions from lock file (see [CI Configuration](#8.1))
3. **Testing**: VCR cassettes recorded with specific versions remain valid (see [Running Tests](#6.2))
4. **End Users**: While end users via `uvx` get fresh resolution, the tested configuration is documented

**Hash Verification:**

Each package in `uv.lock` includes SHA256 hashes. During installation:
```
uv sync -> Downloads package -> Computes SHA256 -> Compares to lock file -> Installs if match
```

If hashes don't match, installation fails, protecting against:
- Compromised package repositories
- Man-in-the-middle attacks
- Accidental package corruption

Sources: Diagram 3 (Development and Testing Ecosystem), Diagram 5 (Package Distribution)

## Updating Dependencies

**Routine Updates:**

```bash
# Update all dependencies to latest compatible versions
uv lock --upgrade

# Update specific package
uv lock --upgrade-package logfire

# Sync environment after lock update
uv sync
```

**Adding New Dependencies:**

```bash
# Add runtime dependency (updates pyproject.toml and uv.lock)
uv add httpx

# Add development dependency
uv add --dev pytest-asyncio
```

**When to Update:**

| Scenario | Action | Command |
|----------|--------|---------|
| Security vulnerability | Targeted update | `uv lock --upgrade-package <package>` |
| New feature needed | Add dependency | `uv add <package>` |
| Regular maintenance | Full update | `uv lock --upgrade` |
| After changing pyproject.toml | Regenerate lock | `uv lock` |

**Lock File in Version Control:**

The `uv.lock` file **must be committed** to the repository. This ensures:
- All developers work with identical dependencies
- CI tests run against the same versions developers use
- Dependency changes are visible in code review
- Build reproducibility across time

Sources: Diagram 3, Diagram 5

## Integration with Build System

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>requires"]
        BUILD_DEPS["Build Dependencies:<br/>hatchling<br/>uv-dynamic-versioning"]
    end
    
    subgraph "Lock File Ecosystem"
        LOCK["uv.lock"]
        RUNTIME["Runtime Deps<br/>logfire>=3.7.1<br/>mcp[cli]>=1.10.0"]
        DEV["Dev Deps<br/>ruff, pyright<br/>pytest-recording"]
    end
    
    subgraph "Build Process"
        UV_BUILD["uv build"]
        HATCH["hatchling<br/>build backend"]
        VERSION["uv-dynamic-versioning<br/>Git-based versioning"]
    end
    
    subgraph "Artifacts"
        WHEEL["Wheel Package<br/>logfire_mcp-x.y.z.whl"]
        SDIST["Source Distribution<br/>logfire_mcp-x.y.z.tar.gz"]
        METADATA["METADATA file<br/>Requires-Dist entries"]
    end
    
    PYPROJECT -->|defines build deps| BUILD_DEPS
    PYPROJECT -->|defines runtime deps| RUNTIME
    PYPROJECT -->|defines dev deps| DEV
    
    LOCK -->|locks runtime deps| RUNTIME
    LOCK -->|locks dev deps| DEV
    
    UV_BUILD -->|uses| BUILD_DEPS
    UV_BUILD -->|invokes| HATCH
    UV_BUILD -->|invokes| VERSION
    
    HATCH -->|reads| RUNTIME
    HATCH -->|builds| WHEEL
    HATCH -->|builds| SDIST
    
    WHEEL -->|contains| METADATA
    SDIST -->|contains| METADATA
    METADATA -->|specifies| RUNTIME
    
    Note["uv.lock ensures dev/test<br/>consistency but is not<br/>included in distributions"]
```

**Build-Time vs Runtime:**

| Dependency Type | Defined In | Locked By | Included In Distribution |
|----------------|------------|-----------|-------------------------|
| Build system | [pyproject.toml:2]() | Not locked | No (used only during build) |
| Runtime | [pyproject.toml:33]() | `uv.lock` | Yes (in package metadata) |
| Development | [pyproject.toml:44-51]() | `uv.lock` | No (dev-only) |

**Key Points:**

- The lock file ensures **development and testing** use consistent versions
- The **distribution** (wheel/sdist) contains only runtime dependency **constraints** from [pyproject.toml:33]()
- End users resolve dependencies freshly against these constraints
- Build dependencies [pyproject.toml:2]() are specified but not locked, allowing flexibility

**CI/CD Usage:**

In GitHub Actions workflows:
```yaml
- name: Install dependencies
  run: uv sync --all-extras
```

This command:
1. Reads `uv.lock` for exact versions
2. Creates isolated environment
3. Installs locked dependencies
4. Ensures CI tests run against developer-tested versions

Sources: pyproject.toml:2-51, Diagram 5 (Package Distribution and Dependency Management), Diagram 3 (Development and Testing Ecosystem)

## Platform and Python Version Considerations

**Python Version Locking:**

The lock file respects [pyproject.toml:22]():
```toml
requires-python = ">=3.11"
```

The lock file includes platform-specific wheels when available:
- Linux (x86_64, aarch64)
- macOS (x86_64, arm64)
- Windows (x86_64)

**Platform-Specific Considerations:**

```mermaid
graph TB
    subgraph "Lock File Resolution"
        LOCK["uv.lock<br/>Cross-platform"]
        PY311["Python 3.11 wheels"]
        PY312["Python 3.12 wheels"]
        PY313["Python 3.13 wheels"]
        PLATFORM["Platform-specific<br/>wheels"]
    end
    
    subgraph "Installation Contexts"
        DEV_MAC["Developer on macOS<br/>Python 3.12"]
        DEV_LINUX["Developer on Linux<br/>Python 3.11"]
        CI_WIN["CI Windows<br/>Python 3.13"]
    end
    
    LOCK -->|contains| PY311
    LOCK -->|contains| PY312
    LOCK -->|contains| PY313
    LOCK -->|contains| PLATFORM
    
    PY312 -->|selected for| DEV_MAC
    PY311 -->|selected for| DEV_LINUX
    PY313 -->|selected for| CI_WIN
    
    PLATFORM -->|filtered by OS| DEV_MAC
    PLATFORM -->|filtered by OS| DEV_LINUX
    PLATFORM -->|filtered by OS| CI_WIN
```

The `uv` resolver automatically selects appropriate wheels based on:
- Current Python version
- Operating system
- CPU architecture

CI testing across Python 3.11, 3.12, and 3.13 ensures compatibility (see [Continuous Integration](#8.1)).

Sources: pyproject.toml:22-32, Diagram 3 (CI/CD testing matrix)

---

# Page: CI/CD and Publishing

# CI/CD and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the automated continuous integration, release, and publishing infrastructure for the logfire-mcp project. It covers the GitHub Actions workflows that enforce code quality, run tests across multiple Python versions, and publish packages to PyPI.

For information about local development and code quality tools, see [Code Quality and Linting](#6.3). For details on the dependency management system that underpins the build process, see [Dependency Management](#7).

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for all automation. Two primary workflows orchestrate the CI/CD pipeline: `main.yml` handles continuous integration on every push and pull request, while `publish.yml` handles the release and publishing process when a GitHub release is created.

**CI/CD Pipeline Flow**

```mermaid
flowchart TB
    subgraph "Triggers"
        PUSH["Push to main branch"]
        PR["Pull Request"]
        RELEASE["GitHub Release Created"]
    end
    
    subgraph "CI Workflow (.github/workflows/main.yml)"
        LINT["lint job<br/>Ubuntu Latest<br/>Python 3.12"]
        TEST["test job<br/>Matrix: 3.11, 3.12, 3.13"]
        CHECK["check job<br/>alls-green verification"]
    end
    
    subgraph "Lint Job Steps"
        L1["actions/checkout@v4"]
        L2["astral-sh/setup-uv@v6"]
        L3["uv sync"]
        L4["uvx pre-commit run"]
    end
    
    subgraph "Test Job Steps"
        T1["actions/checkout@v4"]
        T2["astral-sh/setup-uv@v6<br/>matrix python version"]
        T3["uv sync --frozen"]
        T4["uv run pytest"]
    end
    
    subgraph "Publish Workflow (.github/workflows/publish.yml)"
        BUILD["build job<br/>Build distribution"]
        PUBLISH["pypi-publish job<br/>Upload to PyPI"]
    end
    
    subgraph "Build Job Steps"
        B1["actions/checkout@v4"]
        B2["astral-sh/setup-uv@v6"]
        B3["uv build"]
        B4["Upload artifacts"]
    end
    
    subgraph "Publish Job Steps"
        P1["Download artifacts"]
        P2["astral-sh/setup-uv@v6"]
        P3["uv publish --trusted-publishing"]
    end
    
    PUSH --> LINT
    PR --> LINT
    PUSH --> TEST
    PR --> TEST
    
    LINT --> L1 --> L2 --> L3 --> L4
    TEST --> T1 --> T2 --> T3 --> T4
    
    LINT --> CHECK
    TEST --> CHECK
    
    RELEASE --> BUILD
    BUILD --> B1 --> B2 --> B3 --> B4
    BUILD --> PUBLISH
    PUBLISH --> P1 --> P2 --> P3
```

Sources: [.github/workflows/main.yml:1-61](), [.github/workflows/publish.yml:1-44]()

---

## Version Management

The project uses `uv-dynamic-versioning` to automatically generate version numbers from Git history. This eliminates manual version management and ensures that every build has a unique, PEP 440-compliant version identifier.

### Build System Configuration

The build system is configured in `pyproject.toml` with three key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `hatchling` | Build backend | Specified in `[build-system]` |
| `uv-dynamic-versioning` | Version generation | Configured in `[tool.uv-dynamic-versioning]` |
| Dynamic version field | Tells hatchling to use dynamic versioning | Set in `[project]` |

**Version Generation Configuration**

```mermaid
graph LR
    GIT["Git Repository<br/>Tags & Commits"]
    UDV["uv-dynamic-versioning"]
    HATCH["hatchling"]
    PKG["Built Package<br/>wheel & sdist"]
    
    GIT -->|"vcs = 'git'"| UDV
    UDV -->|"style = 'pep440'<br/>bump = true"| HATCH
    HATCH -->|"source = 'uv-dynamic-versioning'"| PKG
```

The versioning configuration in `pyproject.toml` specifies:
- `vcs = "git"`: Use Git as the version control system
- `style = "pep440"`: Generate PEP 440-compliant versions
- `bump = true`: Automatically increment the version

Sources: [pyproject.toml:1-11]()

### Version Format

The generated versions follow these patterns:

| Git State | Example Version | Description |
|-----------|----------------|-------------|
| Tagged commit | `1.2.3` | Clean release from a Git tag |
| Post-tag commit | `1.2.4.dev5+g1234567` | Development version after tag |
| Untagged commit | `0.0.0.dev8+g7654321` | Development version without tag |

Sources: [pyproject.toml:8-11]()

---

## Continuous Integration

The CI workflow is defined in `.github/workflows/main.yml` and runs on every push to the `main` branch and on all pull requests.

### Environment Configuration

The workflow sets global environment variables that control `uv` behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `COLUMNS` | `150` | Terminal width for output formatting |
| `UV_PYTHON` | `3.12` | Default Python version for lint job |
| `UV_FROZEN` | `1` | Enforce frozen dependency resolution |

Sources: [.github/workflows/main.yml:9-12]()

### Lint Job

The lint job runs on Ubuntu with Python 3.12 and executes all pre-commit hooks to enforce code quality standards.

**Lint Job Execution Flow**

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions Runner"
    participant UV as "uv Package Manager"
    participant CACHE as "Pre-commit Cache"
    participant HOOKS as "Pre-commit Hooks"
    
    GHA->>GHA: actions/checkout@v4
    GHA->>UV: astral-sh/setup-uv@v6<br/>enable-cache: true
    UV->>UV: uv sync<br/>Install dependencies
    
    GHA->>CACHE: actions/cache@v4<br/>key: pre-commit|3.12|hash
    
    GHA->>HOOKS: uvx pre-commit run<br/>--all-files --verbose
    Note over HOOKS: SKIP: no-commit-to-branch
    
    HOOKS->>HOOKS: ruff linting
    HOOKS->>HOOKS: ruff formatting
    HOOKS->>HOOKS: pyright type checking
    HOOKS->>HOOKS: Other hooks
    
    HOOKS-->>GHA: Exit code (0 = pass)
```

The lint job performs these steps:

1. **Checkout**: Clones the repository with `actions/checkout@v4`
2. **Setup uv**: Installs the `uv` package manager with caching enabled
3. **Sync dependencies**: Runs `uv sync` to install all dependencies from the lock file
4. **Cache pre-commit**: Caches pre-commit hook environments to speed up subsequent runs
5. **Run hooks**: Executes `uvx pre-commit run --color=always --all-files --verbose`

The `SKIP: no-commit-to-branch` environment variable excludes the branch protection hook, which only applies to local commits.

Sources: [.github/workflows/main.yml:15-33]()

### Test Job

The test job uses a matrix strategy to test against three Python versions: 3.11, 3.12, and 3.13.

**Test Matrix Strategy**

```mermaid
graph TB
    TEST["test job"]
    
    subgraph "Python 3.11"
        T11_1["actions/checkout@v4"]
        T11_2["setup-uv with 3.11"]
        T11_3["uv sync --frozen"]
        T11_4["uv run pytest"]
    end
    
    subgraph "Python 3.12"
        T12_1["actions/checkout@v4"]
        T12_2["setup-uv with 3.12"]
        T12_3["uv sync --frozen"]
        T12_4["uv run pytest"]
    end
    
    subgraph "Python 3.13"
        T13_1["actions/checkout@v4"]
        T13_2["setup-uv with 3.13"]
        T13_3["uv sync --frozen"]
        T13_4["uv run pytest"]
    end
    
    TEST --> T11_1 --> T11_2 --> T11_3 --> T11_4
    TEST --> T12_1 --> T12_2 --> T12_3 --> T12_4
    TEST --> T13_1 --> T13_2 --> T13_3 --> T13_4
```

Each matrix job performs these steps:

1. **Checkout**: Clones the repository
2. **Setup uv**: Installs `uv` with the specific Python version from the matrix
3. **Sync dependencies**: Runs `uv sync --frozen` to ensure exact dependency versions
4. **Run tests**: Executes `uv run pytest` to run the test suite

The `--frozen` flag ensures that the exact versions from `uv.lock` are used, preventing any unexpected dependency updates during CI.

Sources: [.github/workflows/main.yml:35-50]()

### Branch Protection Check

The `check` job ensures all required CI jobs pass before allowing merges. It uses the `alls-green` action to verify that both `lint` and `test` jobs succeeded.

**Branch Protection Flow**

```mermaid
graph LR
    LINT["lint job"]
    TEST["test job<br/>All matrix variants"]
    CHECK["check job<br/>re-actors/alls-green"]
    MERGE["Merge Allowed"]
    
    LINT -->|"needs: [lint, test]"| CHECK
    TEST -->|"needs: [lint, test]"| CHECK
    CHECK -->|"all green"| MERGE
    CHECK -.->|"any failure"| BLOCKED["Merge Blocked"]
```

The `check` job configuration:

- `if: always()`: Runs even if previous jobs fail, allowing it to report the overall status
- `needs: [lint, test]`: Waits for both lint and test jobs to complete
- Uses `re-actors/alls-green@release/v1` to verify all dependencies passed
- Provides a single status check for branch protection rules

Sources: [.github/workflows/main.yml:52-61]()

---

## Release and Publishing

The publishing workflow is defined in `.github/workflows/publish.yml` and triggers when a GitHub release is published. It builds distribution packages and publishes them to PyPI using trusted publishing.

### Build Job

The build job creates both wheel (`.whl`) and source distribution (`.tar.gz`) packages.

**Build Process**

```mermaid
sequenceDiagram
    participant GH as "GitHub Release"
    participant RUNNER as "Ubuntu Runner"
    participant UV as "uv build"
    participant UDV as "uv-dynamic-versioning"
    participant HATCH as "hatchling"
    participant ARTIFACTS as "GitHub Artifacts"
    
    GH->>RUNNER: Trigger on release: [published]
    RUNNER->>RUNNER: actions/checkout@v4
    RUNNER->>UV: astral-sh/setup-uv@v6
    
    RUNNER->>UV: uv build
    UV->>UDV: Get version from Git
    UDV->>UV: Return PEP 440 version
    UV->>HATCH: Build with version
    HATCH->>HATCH: Create wheel package
    HATCH->>HATCH: Create sdist package
    HATCH-->>UV: dist/logfire_mcp-*.whl<br/>dist/logfire-mcp-*.tar.gz
    
    UV->>ARTIFACTS: actions/upload-artifact@v4<br/>name: release-dists
```

The build job steps:

1. **Checkout**: Clones the repository at the release tag
2. **Setup uv**: Installs the `uv` package manager with caching enabled
3. **Build**: Runs `uv build` which:
   - Invokes `uv-dynamic-versioning` to generate version from Git tags
   - Uses `hatchling` to build both wheel and source distributions
   - Places artifacts in the `dist/` directory
4. **Upload artifacts**: Uploads the `dist/` directory contents as `release-dists` artifact

Sources: [.github/workflows/publish.yml:8-25]()

### PyPI Publishing Job

The PyPI publishing job uses OpenID Connect (OIDC) trusted publishing to securely authenticate with PyPI without requiring long-lived credentials.

**Trusted Publishing Flow**

```mermaid
graph TB
    BUILD["build job<br/>Creates artifacts"]
    DOWNLOAD["Download artifacts"]
    SETUP["Setup uv"]
    PUBLISH["uv publish<br/>--trusted-publishing always"]
    
    subgraph "GitHub OIDC"
        TOKEN["id-token: write<br/>permission"]
        OIDC["OIDC token generation"]
    end
    
    subgraph "PyPI"
        VERIFY["Verify OIDC token"]
        INDEX["Package Index"]
    end
    
    BUILD -->|"needs: [build]"| DOWNLOAD
    DOWNLOAD --> SETUP
    SETUP --> PUBLISH
    
    TOKEN --> OIDC
    OIDC -->|"OIDC token"| PUBLISH
    PUBLISH -->|"Authenticate"| VERIFY
    VERIFY -->|"Upload packages"| INDEX
```

The PyPI publishing job configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `environment` | `release` | GitHub environment for deployment protection |
| `needs` | `[build]` | Waits for build job to complete |
| `permissions.id-token` | `write` | Required for OIDC trusted publishing |

The job steps:

1. **Download artifacts**: Retrieves the `release-dists` artifact from the build job
2. **Setup uv**: Installs the `uv` package manager
3. **Publish**: Runs `uv publish --trusted-publishing always` which:
   - Obtains an OIDC token from GitHub
   - Authenticates with PyPI using the token
   - Uploads both wheel and source distribution packages

The `--trusted-publishing always` flag instructs `uv` to use OIDC authentication instead of requiring a PyPI token.

Sources: [.github/workflows/publish.yml:27-44]()

### Trusted Publishing Configuration

Trusted publishing is configured in the PyPI project settings (not in the repository). The configuration links:

- Repository: `pydantic/logfire-mcp`
- Workflow: `.github/workflows/publish.yml`
- Environment: `release`

This configuration ensures that only the official release workflow from the main repository can publish packages.

Sources: [.github/workflows/publish.yml:30-33]()

---

## Deployment Protection

The publishing process includes multiple layers of protection:

| Protection Layer | Implementation | Purpose |
|------------------|----------------|---------|
| Branch protection | `check` job in CI | Prevents merging broken code |
| Release gating | Manual GitHub release creation | Requires explicit release action |
| Environment protection | `environment: release` | Can add required reviewers |
| Trusted publishing | OIDC authentication | Prevents credential theft |
| Build separation | Separate build and publish jobs | Isolates build process |

**Complete CI/CD Protection Flow**

```mermaid
flowchart TD
    PR["Pull Request"]
    LINT["lint job"]
    TEST["test job<br/>3 Python versions"]
    CHECK["check job"]
    MERGE["Merge to main"]
    TAG["Create Git Tag"]
    RELEASE["Publish GitHub Release"]
    BUILD["build job<br/>Create packages"]
    REVIEW["Environment Review<br/>(optional)"]
    PUBLISH["pypi-publish job"]
    PYPI["PyPI Package Index"]
    
    PR --> LINT
    PR --> TEST
    LINT --> CHECK
    TEST --> CHECK
    CHECK -->|"All pass"| MERGE
    CHECK -.->|"Any fail"| BLOCKED["Merge Blocked"]
    
    MERGE --> TAG
    TAG --> RELEASE
    RELEASE --> BUILD
    BUILD --> REVIEW
    REVIEW --> PUBLISH
    PUBLISH --> PYPI
```

Sources: [.github/workflows/main.yml:52-61](), [.github/workflows/publish.yml:30]()

---

## Summary

The logfire-mcp CI/CD pipeline provides:

1. **Automated Quality Enforcement**: Every pull request is linted and tested across Python 3.11, 3.12, and 3.13
2. **Branch Protection**: The `check` job ensures all CI jobs pass before allowing merges
3. **Dynamic Versioning**: Git tags automatically generate PEP 440-compliant version numbers
4. **Secure Publishing**: OIDC trusted publishing eliminates the need for long-lived PyPI tokens
5. **Reproducible Builds**: The `UV_FROZEN=1` environment variable and `--frozen` flag ensure consistent dependency resolution

The workflows use modern tools (`uv`, trusted publishing) and best practices (matrix testing, artifact uploads, OIDC) to provide a robust and maintainable release process.

Sources: [.github/workflows/main.yml:1-61](), [.github/workflows/publish.yml:1-44](), [pyproject.toml:1-11]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [Makefile](Makefile)

</details>



The continuous integration system for logfire-mcp ensures code quality and compatibility across Python versions through automated testing, linting, and type checking. This page documents the CI pipeline implemented in GitHub Actions, including job definitions, environment configuration, and branch protection requirements.

For information about the release and publishing workflow, see [Release and Publishing](#8.2). For details on code quality tools used locally, see [Code Quality and Linting](#6.3).

## CI Workflow Overview

The CI system is defined in [.github/workflows/main.yml:1-61]() and runs on every push to `main` and on all pull requests. The workflow consists of three jobs: `lint`, `test`, and `check`, which must all pass before code can be merged.

**CI Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["push to main branch"]
        PR["pull_request event"]
    end
    
    subgraph "CI Jobs (parallel)"
        LINT["lint job<br/>ubuntu-latest"]
        TEST["test job<br/>ubuntu-latest<br/>matrix: 3.11, 3.12, 3.13"]
    end
    
    subgraph "Lint Steps"
        L1["actions/checkout@v4"]
        L2["astral-sh/setup-uv@v6"]
        L3["uv sync"]
        L4["actions/cache@v4<br/>~/.cache/pre-commit"]
        L5["uvx pre-commit run<br/>--all-files"]
    end
    
    subgraph "Test Steps (per Python version)"
        T1["actions/checkout@v4"]
        T2["astral-sh/setup-uv@v6<br/>with python-version"]
        T3["uv sync --frozen"]
        T4["uv run pytest"]
    end
    
    subgraph "Branch Protection"
        CHECK["check job<br/>re-actors/alls-green"]
    end
    
    PUSH -->|triggers| LINT
    PUSH -->|triggers| TEST
    PR -->|triggers| LINT
    PR -->|triggers| TEST
    
    LINT --> L1 --> L2 --> L3 --> L4 --> L5
    TEST --> T1 --> T2 --> T3 --> T4
    
    LINT -->|status| CHECK
    TEST -->|status| CHECK
    
    CHECK -->|all green| MERGE[Branch Protection Pass]
    CHECK -->|any failure| BLOCK[Block Merge]
```

Sources: [.github/workflows/main.yml:1-61]()

## Environment Configuration

The CI workflow defines global environment variables that control build behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `COLUMNS` | `150` | Sets terminal width for readable output |
| `UV_PYTHON` | `3.12` | Default Python version for non-matrix jobs |
| `UV_FROZEN` | `1` | Forces use of locked dependencies from `uv.lock` |

These are set in [.github/workflows/main.yml:9-12](). The `UV_FROZEN` variable ensures reproducible builds by preventing `uv` from resolving dependencies at runtime.

Sources: [.github/workflows/main.yml:9-12]()

## Lint Job

The `lint` job runs code quality checks using pre-commit hooks on a single Python version (3.12):

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant UV as astral-sh/setup-uv
    participant Cache as actions/cache
    participant PreCommit as pre-commit
    
    GH->>GH: Checkout repository
    GH->>UV: Setup uv with cache enabled
    UV->>UV: Install uv tool
    GH->>UV: uv sync
    Note over UV: Install all dependencies<br/>from uv.lock
    
    GH->>Cache: Restore ~/.cache/pre-commit
    Note over Cache: Key: pre-commit|3.12|hash(.pre-commit-config.yaml)
    
    GH->>PreCommit: uvx pre-commit run --all-files
    PreCommit->>PreCommit: Skip no-commit-to-branch hook
    PreCommit->>PreCommit: Run ruff format --check
    PreCommit->>PreCommit: Run ruff check
    PreCommit->>PreCommit: Run pyright type checking
    PreCommit-->>GH: Exit code (0=success)
```

The lint job executes the command `uvx pre-commit run --color=always --all-files --verbose` from [.github/workflows/main.yml:31](), with the `SKIP=no-commit-to-branch` environment variable to avoid blocking CI on direct pushes to protected branches.

The pre-commit cache is restored from `~/.cache/pre-commit` using a cache key that includes the Python version and a hash of `.pre-commit-config.yaml`, ensuring cache invalidation when hook configurations change [.github/workflows/main.yml:26-29]().

Sources: [.github/workflows/main.yml:15-33]()

## Test Job

The `test` job runs the full test suite across multiple Python versions using a matrix strategy:

**Test Matrix Configuration**

```mermaid
graph LR
    subgraph "Matrix Strategy"
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Job Execution Flow"
        CHECKOUT["actions/checkout@v4"]
        SETUP["astral-sh/setup-uv@v6<br/>with python-version"]
        SYNC["uv sync --frozen"]
        PYTEST["uv run pytest"]
    end
    
    PY311 --> CHECKOUT
    PY312 --> CHECKOUT
    PY313 --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> SYNC
    SYNC --> PYTEST
```

The matrix is defined in [.github/workflows/main.yml:38-39]():

```yaml
strategy:
  matrix:
    python-version: ["3.11", "3.12", "3.13"]
```

Each matrix job:
1. Checks out the repository with `actions/checkout@v4`
2. Sets up uv with the specific Python version via `astral-sh/setup-uv@v6`
3. Synchronizes dependencies with `uv sync --frozen` to use locked versions
4. Runs tests with `uv run pytest`

The `--frozen` flag in [.github/workflows/main.yml:48]() ensures that dependency resolution matches the local `uv.lock` file exactly, preventing version drift between CI and development environments.

Sources: [.github/workflows/main.yml:35-50]()

## Branch Protection Check

The `check` job implements the alls-green pattern for branch protection requirements:

```mermaid
graph TB
    subgraph "Required Jobs"
        LINT_RESULT["lint job result"]
        TEST_RESULT["test job results<br/>(3 Python versions)"]
    end
    
    subgraph "Check Job Logic"
        CONDITIONAL["if: always()<br/>condition"]
        ALLSGREEN["re-actors/alls-green@release/v1"]
        EVALUATE["Evaluate all job statuses"]
    end
    
    subgraph "Outcomes"
        SUCCESS["All jobs passed<br/>✓ Branch protection satisfied"]
        FAILURE["Any job failed<br/>✗ Block merge"]
    end
    
    LINT_RESULT --> CONDITIONAL
    TEST_RESULT --> CONDITIONAL
    
    CONDITIONAL --> ALLSGREEN
    Note right of CONDITIONAL: Runs even if<br/>dependencies failed
    
    ALLSGREEN --> EVALUATE
    EVALUATE -->|jobs.*.result == 'success'| SUCCESS
    EVALUATE -->|any other status| FAILURE
```

The check job is defined in [.github/workflows/main.yml:52-60]() and uses the `if: always()` condition to ensure it runs regardless of whether the `lint` or `test` jobs succeed or fail. This pattern allows branch protection rules to depend on a single job (`check`) rather than multiple jobs, simplifying GitHub repository settings.

The job passes the JSON-serialized status of all dependency jobs to the `re-actors/alls-green` action:

```yaml
needs: [lint, test]
steps:
  - uses: re-actors/alls-green@release/v1
    with:
      jobs: ${{ toJSON(needs) }}
```

This evaluates to success only if all jobs in the `needs` array completed successfully.

Sources: [.github/workflows/main.yml:52-60]()

## Caching Strategy

The CI workflow implements two caching mechanisms to reduce build times:

| Cache Type | Location | Key | Purpose |
|------------|----------|-----|---------|
| uv cache | Managed by `setup-uv` action | Internal to action | Caches Python interpreters and package downloads |
| pre-commit cache | `~/.cache/pre-commit` | `pre-commit\|${{UV_PYTHON}}\|${{hashFiles('.pre-commit-config.yaml')}}` | Caches pre-commit hook environments |

The uv cache is enabled via `enable-cache: true` in the `astral-sh/setup-uv@v6` action configuration [.github/workflows/main.yml:21-22]() and [.github/workflows/main.yml:44-46](). This caches downloaded packages and Python interpreters across workflow runs.

The pre-commit cache is explicitly managed with `actions/cache@v4` [.github/workflows/main.yml:26-29](), using a composite key that invalidates the cache when the Python version or pre-commit configuration changes.

Sources: [.github/workflows/main.yml:20-29](), [.github/workflows/main.yml:43-46]()

## Local Development Integration

The CI workflow mirrors the tasks defined in the `Makefile` for local development:

**CI to Local Development Mapping**

```mermaid
graph LR
    subgraph "CI Jobs"
        CI_LINT["lint job:<br/>uvx pre-commit run"]
        CI_TEST["test job:<br/>uv run pytest"]
    end
    
    subgraph "Makefile Targets"
        MAKE_FORMAT["make format:<br/>ruff format<br/>ruff check --fix"]
        MAKE_LINT["make lint:<br/>ruff format --check<br/>ruff check"]
        MAKE_TYPECHECK["make typecheck:<br/>pyright"]
        MAKE_TEST["make test:<br/>pytest"]
        MAKE_ALL["make all:<br/>format + lint +<br/>typecheck + test"]
    end
    
    subgraph "Pre-commit Hooks"
        HOOK_FORMAT["ruff format"]
        HOOK_LINT["ruff check"]
        HOOK_TYPE["pyright"]
    end
    
    CI_LINT -.->|runs| HOOK_FORMAT
    CI_LINT -.->|runs| HOOK_LINT
    CI_LINT -.->|runs| HOOK_TYPE
    
    MAKE_FORMAT -.->|equivalent to| HOOK_FORMAT
    MAKE_LINT -.->|equivalent to| HOOK_LINT
    MAKE_TYPECHECK -.->|equivalent to| HOOK_TYPE
    
    CI_TEST -.->|equivalent to| MAKE_TEST
    
    MAKE_ALL -.->|combines all checks| CI_LINT
    MAKE_ALL -.->|combines all checks| CI_TEST
```

The `Makefile` provides convenient targets for running the same quality checks locally:

- `make lint` runs ruff format checking and linting [Makefile:22-24]()
- `make typecheck` runs pyright type checking [Makefile:26-29]()
- `make test` runs pytest [Makefile:32-33]()
- `make all` runs all checks in sequence [Makefile:35-36]()

The pre-commit hooks configured in `.pre-commit-config.yaml` are installed locally with `pre-commit install --install-hooks` [Makefile:14](), ensuring that the same checks run automatically on commit.

The `SKIP=no-commit-to-branch` environment variable in the CI lint job [.github/workflows/main.yml:32-33]() disables the branch protection hook that would otherwise prevent direct commits to `main` during CI execution.

Sources: [.github/workflows/main.yml:31-33](), [Makefile:15-36]()

## Workflow Trigger Configuration

The CI workflow triggers are defined in [.github/workflows/main.yml:3-7]():

```yaml
on:
  push:
    branches:
      - main
  pull_request: {}
```

This configuration means:
- **Push to main**: The workflow runs on every commit pushed directly to the `main` branch
- **Pull requests**: The workflow runs on pull request events (opened, synchronized, reopened) targeting any branch

The `pull_request: {}` empty configuration applies default behavior, running on all PR events without branch restrictions.

Sources: [.github/workflows/main.yml:3-7]()

---

# Page: Release and Publishing

# Release and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the automated release and publishing process for the logfire-mcp package, including version management, build system configuration, and trusted publishing to PyPI via GitHub Actions. For information about the continuous integration process that precedes releases, see [Continuous Integration](#8.1).

## Version Management

The logfire-mcp project uses dynamic versioning through the `uv-dynamic-versioning` tool, which automatically generates version numbers from Git history following the PEP 440 specification.

### Dynamic Versioning Configuration

The version management system is configured in [pyproject.toml:5-11]():

```toml
[tool.hatch.version]
source = "uv-dynamic-versioning"

[tool.uv-dynamic-versioning]
vcs = "git"
style = "pep440"
bump = true
```

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `vcs` | `git` | Uses Git as the version control system source |
| `style` | `pep440` | Generates PEP 440-compliant version strings |
| `bump` | `true` | Automatically increments versions based on commits |

The version is declared as dynamic in the project metadata at [pyproject.toml:15]():

```toml
[project]
name = "logfire-mcp"
dynamic = ["version"]
```

### Version Generation Strategy

```mermaid
graph TB
    GitTags["Git Tags<br/>(e.g., v1.2.3)"]
    GitCommits["Git Commit History"]
    UVDynamic["uv-dynamic-versioning"]
    PEP440["PEP 440 Version<br/>(e.g., 1.2.3, 1.2.3.dev42)"]
    Hatchling["hatchling<br/>Build Backend"]
    Metadata["Package Metadata<br/>(__version__)"]
    
    GitTags -->|"reads tags"| UVDynamic
    GitCommits -->|"reads history"| UVDynamic
    UVDynamic -->|"generates"| PEP440
    PEP440 -->|"provides version to"| Hatchling
    Hatchling -->|"embeds in"| Metadata
    
    style UVDynamic fill:#f9f9f9
    style PEP440 fill:#f9f9f9
```

**Version Generation Rules:**
- **Tagged releases**: Git tags (e.g., `v1.2.3`) generate release versions (e.g., `1.2.3`)
- **Development commits**: Commits after a tag generate development versions (e.g., `1.2.3.dev42+g1234567`)
- **Dirty working tree**: Uncommitted changes append local identifiers (e.g., `1.2.3.dev42+g1234567.d20240115`)

Sources: [pyproject.toml:5-11](), [pyproject.toml:15]()

## Build System

The package uses `hatchling` as its PEP 517-compliant build backend, with `uv` as the build frontend.

### Build Configuration

The build system is declared in [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["hatchling", "uv-dynamic-versioning"]
build-backend = "hatchling.build"
```

| Component | Role |
|-----------|------|
| `hatchling` | PEP 517 build backend that creates wheel and source distributions |
| `uv-dynamic-versioning` | Build-time dependency that provides dynamic version information |
| `uv build` | Build frontend command that orchestrates the build process |

### Build Artifacts

The build process generates two distribution formats:

1. **Wheel distribution** (`.whl`): Binary distribution format
   - Filename pattern: `logfire_mcp-{version}-py3-none-any.whl`
   - Platform-independent pure Python wheel

2. **Source distribution** (`.tar.gz`): Source code archive
   - Filename pattern: `logfire-mcp-{version}.tar.gz`
   - Contains source code and build metadata

Sources: [pyproject.toml:1-3](), [.github/workflows/publish.yml:18-19]()

## Release Workflow

The release and publishing process is fully automated through GitHub Actions and is triggered when a new GitHub release is published.

### Release Process Sequence

```mermaid
sequenceDiagram
    participant Maintainer
    participant GitHub
    participant BuildJob["build Job<br/>(ubuntu-latest)"]
    participant PyPIJob["pypi-publish Job<br/>(release environment)"]
    participant PyPI["PyPI Registry"]
    
    Maintainer->>GitHub: Create and publish release
    GitHub->>BuildJob: Trigger publish.yml workflow
    
    activate BuildJob
    BuildJob->>BuildJob: actions/checkout@v4
    BuildJob->>BuildJob: astral-sh/setup-uv@v6
    BuildJob->>BuildJob: uv build
    Note over BuildJob: Generates wheel & sdist
    BuildJob->>BuildJob: upload-artifact@v4<br/>(name: release-dists)
    deactivate BuildJob
    
    BuildJob->>PyPIJob: Pass artifacts via needs
    
    activate PyPIJob
    PyPIJob->>PyPIJob: download-artifact@v4<br/>(name: release-dists)
    PyPIJob->>PyPIJob: astral-sh/setup-uv@v6
    PyPIJob->>PyPI: uv publish --trusted-publishing always
    Note over PyPIJob,PyPI: OIDC authentication
    deactivate PyPIJob
    
    PyPI-->>Maintainer: Package published
```

Sources: [.github/workflows/publish.yml:1-44]()

### Workflow Configuration

The publishing workflow at [.github/workflows/publish.yml:1-6]() is triggered by GitHub release events:

```yaml
name: Publishing

on:
  release:
    types: [published]
```

**Key characteristics:**
- Runs only when a release is published (not on drafts or pre-releases marked as such)
- Requires manual creation of a GitHub release
- Release tag determines the version to publish

Sources: [.github/workflows/publish.yml:1-6]()

### Build Job

The build job runs on Ubuntu and creates distribution artifacts:

```mermaid
graph LR
    Checkout["actions/checkout@v4"]
    SetupUV["astral-sh/setup-uv@v6<br/>(enable-cache: true)"]
    Build["uv build"]
    Upload["upload-artifact@v4<br/>(name: release-dists)"]
    
    Checkout --> SetupUV
    SetupUV --> Build
    Build --> Upload
    
    style Build fill:#f9f9f9
```

Job definition at [.github/workflows/publish.yml:8-25]():

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v4` | Retrieves repository source code |
| Setup UV | `astral-sh/setup-uv@v6` | Installs uv build tool with cache |
| Build | `uv build` | Creates wheel and sdist in `dist/` directory |
| Upload | `actions/upload-artifact@v4` | Stores artifacts for publishing job |

Sources: [.github/workflows/publish.yml:8-25]()

### PyPI Publishing Job

The publishing job uses OpenID Connect (OIDC) trusted publishing to securely authenticate with PyPI without storing credentials.

```mermaid
graph TB
    subgraph "GitHub Actions Environment"
        PyPIJob["pypi-publish Job"]
        IDToken["id-token: write<br/>Permission"]
        Environment["release<br/>Environment"]
    end
    
    subgraph "Authentication Flow"
        GitHubOIDC["GitHub OIDC Provider"]
        PyPIOIDC["PyPI OIDC Verifier"]
    end
    
    subgraph "Publishing"
        Download["download-artifact@v4"]
        SetupUV["astral-sh/setup-uv@v6"]
        Publish["uv publish<br/>--trusted-publishing always"]
        PyPI["PyPI Registry"]
    end
    
    PyPIJob --> IDToken
    PyPIJob --> Environment
    IDToken --> GitHubOIDC
    GitHubOIDC --> PyPIOIDC
    PyPIOIDC --> Publish
    
    Download --> SetupUV
    SetupUV --> Publish
    Publish --> PyPI
    
    style IDToken fill:#f9f9f9
    style Publish fill:#f9f9f9
```

Job configuration at [.github/workflows/publish.yml:27-43]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `environment` | `release` | Protected environment for PyPI publishing |
| `needs` | `[build]` | Waits for build job completion |
| `permissions.id-token` | `write` | Required for OIDC token generation |

**Publishing command** at [.github/workflows/publish.yml:43]():
```bash
uv publish --trusted-publishing always
```

The `--trusted-publishing always` flag instructs `uv` to use OIDC authentication instead of API tokens.

Sources: [.github/workflows/publish.yml:27-43]()

## Trusted Publishing

Trusted Publishing is a secure authentication mechanism that eliminates the need for long-lived API tokens. It uses OpenID Connect (OIDC) to verify the identity of the GitHub Actions workflow.

### OIDC Authentication Flow

```mermaid
sequenceDiagram
    participant Workflow["GitHub Actions Workflow"]
    participant GitHubOIDC["GitHub OIDC Provider"]
    participant PyPIOIDC["PyPI OIDC Endpoint"]
    participant PyPI["PyPI Index"]
    
    Workflow->>GitHubOIDC: Request OIDC token
    Note over Workflow,GitHubOIDC: id-token: write permission
    GitHubOIDC->>Workflow: JWT token with claims<br/>(repo, workflow, ref)
    
    Workflow->>PyPIOIDC: Present JWT token
    PyPIOIDC->>PyPIOIDC: Verify token signature
    PyPIOIDC->>PyPIOIDC: Validate claims against<br/>configured publisher
    
    alt Valid Token
        PyPIOIDC->>Workflow: Temporary upload token
        Workflow->>PyPI: Upload distributions<br/>with temporary token
        PyPI-->>Workflow: Upload successful
    else Invalid Token
        PyPIOIDC-->>Workflow: Authentication failed
    end
```

**Security Benefits:**
- No credential storage in GitHub secrets
- Tokens are short-lived (valid only for the workflow run)
- Token scope is limited to the specific repository and workflow
- PyPI can verify the authenticity of the publishing request

**Required Configuration:**
1. PyPI project must be configured with GitHub as a trusted publisher
2. GitHub Actions workflow must include `id-token: write` permission at [.github/workflows/publish.yml:32-33]()
3. Workflow must run from the configured repository and branch

Sources: [.github/workflows/publish.yml:32-33](), [.github/workflows/publish.yml:43]()

## Package Metadata

The package metadata embedded in distributions includes information for PyPI display and pip installation.

### Project Metadata

Configuration at [pyproject.toml:13-41]():

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `logfire-mcp` | PyPI package name |
| `description` | `The Pydantic Logfire MCP server! 🔍` | Short description for PyPI |
| `authors` | Marcelo Trylesinski, Samuel Colvin | Package maintainers |
| `readme` | `README.md` | Long description from README |
| `requires-python` | `>=3.11` | Minimum Python version |
| `license` | `MIT` | License type |
| `license-files` | `["LICENSE"]` | License text file |

### Classifiers

Python package classifiers at [pyproject.toml:25-32]():

```toml
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
]
```

These classifiers help users discover the package on PyPI and understand its maturity and compatibility.

### Entry Points

The CLI entry point at [pyproject.toml:35-36]():

```toml
[project.scripts]
logfire-mcp = "logfire_mcp.__main__:main"
```

This creates the `logfire-mcp` command that invokes the `main()` function from `logfire_mcp.__main__` module.

### Project URLs

URLs for package documentation and support at [pyproject.toml:38-41]():

| URL Type | Link |
|----------|------|
| Homepage | https://github.com/pydantic/logfire-mcp |
| Repository | https://github.com/pydantic/logfire-mcp |
| Issues | https://github.com/pydantic/logfire-mcp/issues |

Sources: [pyproject.toml:13-41]()

## Release Checklist

To publish a new release:

1. **Ensure CI passes**: Verify that all tests pass on the `main` branch (see [Continuous Integration](#8.1))
2. **Create Git tag**: Tag the commit with version (e.g., `v1.2.3`)
3. **Push tag**: `git push origin v1.2.3`
4. **Create GitHub release**: Publish a release on GitHub with the tag
5. **Monitor workflow**: Watch the publish.yml workflow in GitHub Actions
6. **Verify PyPI**: Check that the package appears on https://pypi.org/project/logfire-mcp/

### Workflow Execution Flow

```mermaid
graph TB
    MainBranch["main Branch<br/>(CI passing)"]
    CreateTag["Create Git Tag<br/>(e.g., v1.2.3)"]
    PushTag["Push Tag to GitHub"]
    CreateRelease["Create GitHub Release"]
    
    TriggerWorkflow["Trigger publish.yml"]
    BuildDist["Build Distributions<br/>(build job)"]
    PublishPyPI["Publish to PyPI<br/>(pypi-publish job)"]
    
    Verify["Verify on PyPI"]
    UserInstall["Users install via:<br/>uvx logfire-mcp@latest"]
    
    MainBranch --> CreateTag
    CreateTag --> PushTag
    PushTag --> CreateRelease
    
    CreateRelease --> TriggerWorkflow
    TriggerWorkflow --> BuildDist
    BuildDist --> PublishPyPI
    
    PublishPyPI --> Verify
    Verify --> UserInstall
    
    style CreateRelease fill:#f9f9f9
    style PublishPyPI fill:#f9f9f9
```

**Important Notes:**
- The workflow only triggers on published releases, not drafts
- Version must match the Git tag format expected by `uv-dynamic-versioning`
- The `release` environment in GitHub Actions may require approval from maintainers
- Publishing failures can be debugged via GitHub Actions logs

Sources: [.github/workflows/publish.yml:1-44](), [pyproject.toml:5-11]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This section provides reference information about the logfire-mcp project, including project metadata, configuration files, licensing, and repository structure. This serves as a quick lookup guide for understanding the project's technical specifications and organizational details.

For detailed information about the repository file layout, see [Project Structure](#9.1). For licensing terms and contribution guidelines, see [License and Contributing](#9.2).

## Project Metadata

The logfire-mcp package is configured through [pyproject.toml:1-81](), which defines all project metadata, dependencies, and tooling configuration following PEP 621 standards.

### Package Information

| Property | Value |
|----------|-------|
| Package Name | `logfire-mcp` |
| Python Version | `>=3.11` |
| License | MIT |
| Development Status | Beta (4) |
| Entry Point | `logfire_mcp.__main__:main` |

**Sources:** [pyproject.toml:13-36]()

### Authors and Maintainers

| Name | Email | Role |
|------|-------|------|
| Marcelo Trylesinski | marcelotryle@gmail.com | Author |
| Samuel Colvin | samuel@pydantic.dev | Author |

**Sources:** [pyproject.toml:17-20]()

### Project URLs

| Link Type | URL |
|-----------|-----|
| Homepage | https://github.com/pydantic/logfire-mcp |
| Repository | https://github.com/pydantic/logfire-mcp |
| Issues | https://github.com/pydantic/logfire-mcp/issues |

**Sources:** [pyproject.toml:38-41]()

## Configuration Files Architecture

The following diagram shows how the major configuration files relate to each other and what systems they configure:

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        HATCH["hatchling<br/>(build backend)"]
        UVDYN["uv-dynamic-versioning"]
        GIT["Git VCS"]
    end
    
    subgraph "Code Quality"
        PRECOMMIT[".pre-commit-config.yaml"]
        RUFF["ruff<br/>(linter & formatter)"]
        PYRIGHT["pyright<br/>(type checker)"]
        PRECOMMIT_HOOKS["pre-commit hooks"]
    end
    
    subgraph "Runtime Configuration"
        SCRIPTS["project.scripts<br/>logfire-mcp"]
        DEPS["dependencies"]
        DEVDEPS["dev dependencies"]
    end
    
    subgraph "Tool Configuration"
        RUFF_CONFIG["tool.ruff"]
        INLINE_SNAP["tool.inline-snapshot"]
        HATCH_VERSION["tool.hatch.version"]
    end
    
    PYPROJECT -->|"requires"| HATCH
    PYPROJECT -->|"requires"| UVDYN
    UVDYN -->|"reads from"| GIT
    
    PYPROJECT -->|"defines"| SCRIPTS
    PYPROJECT -->|"declares"| DEPS
    PYPROJECT -->|"declares"| DEVDEPS
    
    PYPROJECT -->|"configures"| RUFF_CONFIG
    PYPROJECT -->|"configures"| INLINE_SNAP
    PYPROJECT -->|"configures"| HATCH_VERSION
    
    PRECOMMIT -->|"runs"| RUFF
    PRECOMMIT -->|"runs"| PYRIGHT
    PRECOMMIT -->|"executes"| PRECOMMIT_HOOKS
    
    RUFF_CONFIG -->|"configures"| RUFF
```

**Sources:** [pyproject.toml:1-81](), [.pre-commit-config.yaml:1-53]()

## Build System Configuration

The project uses a modern build system combining `hatchling` as the build backend with `uv-dynamic-versioning` for automatic version management.

```mermaid
graph LR
    subgraph "Version Source"
        GIT_TAGS["Git Tags"]
        GIT_COMMITS["Git Commits"]
    end
    
    subgraph "Version Generation"
        UVDYN_VCS["uv-dynamic-versioning<br/>vcs='git'"]
        UVDYN_STYLE["style='pep440'"]
        UVDYN_BUMP["bump=true"]
    end
    
    subgraph "Build Backend"
        HATCH_VERSION["hatch.version<br/>source='uv-dynamic-versioning'"]
        HATCH_BUILD["hatchling.build"]
    end
    
    subgraph "Outputs"
        WHEEL["wheel (.whl)"]
        SDIST["source distribution (.tar.gz)"]
    end
    
    GIT_TAGS -->|"provides"| UVDYN_VCS
    GIT_COMMITS -->|"provides"| UVDYN_VCS
    
    UVDYN_VCS -->|"generates"| UVDYN_STYLE
    UVDYN_STYLE -->|"with"| UVDYN_BUMP
    UVDYN_BUMP -->|"feeds"| HATCH_VERSION
    
    HATCH_VERSION -->|"used by"| HATCH_BUILD
    HATCH_BUILD -->|"produces"| WHEEL
    HATCH_BUILD -->|"produces"| SDIST
```

**Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `build-system.requires` | `["hatchling", "uv-dynamic-versioning"]` | Build dependencies |
| `build-system.build-backend` | `"hatchling.build"` | Build backend implementation |
| `tool.uv-dynamic-versioning.vcs` | `"git"` | Version control system |
| `tool.uv-dynamic-versioning.style` | `"pep440"` | Version format standard |
| `tool.uv-dynamic-versioning.bump` | `true` | Automatic version bumping |

**Sources:** [pyproject.toml:1-11]()

## Dependencies Reference

### Runtime Dependencies

The following table documents all runtime dependencies and their minimum versions:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `logfire` | `>=3.7.1` | Pydantic Logfire SDK for API interactions |
| `mcp[cli]` | `>=1.10.0` | Model Context Protocol implementation with CLI support |
| `python-dotenv` | `>=1.1.1` | Environment variable loading from `.env` files |

**Sources:** [pyproject.toml:33]()

### Development Dependencies

Development dependencies are organized under `[dependency-groups]`:

| Package | Purpose |
|---------|---------|
| `devtools>=0.12.2` | Development utilities and debugging |
| `inline-snapshot[black]>=0.24.0` | Snapshot testing with formatting |
| `jinja2>=3.1.6` | Template engine for README generation |
| `pyright>=1.1.403` | Static type checker |
| `pytest-recording>=0.13.4` | VCR cassette recording for HTTP tests |
| `ruff` | Fast Python linter and formatter |

**Sources:** [pyproject.toml:43-51]()

## Tool Configuration Reference

### Ruff Configuration

Ruff is configured for both linting and formatting:

**Linting Configuration:**

| Rule Set | Description |
|----------|-------------|
| `Q` | Quotes |
| `RUF100` | Unused noqa directives |
| `RUF018` | Assignment in assert |
| `C90` | McCabe complexity |
| `UP` | pyupgrade |
| `I` | isort imports |
| `TID251` | Banned imports |

**Ignored Rules:**
- `UP031` - Printf string formatting (preserved for compatibility)

**Formatting Configuration:**

| Setting | Value |
|---------|-------|
| `line-length` | 120 |
| `quote-style` | `'single'` |
| `docstring-code-format` | `false` |
| `flake8-quotes.inline-quotes` | `'single'` |
| `flake8-quotes.multiline-quotes` | `'double'` |
| `isort.combine-as-imports` | `true` |

**Sources:** [pyproject.toml:53-73]()

### Inline Snapshot Configuration

```mermaid
graph LR
    INLINE["tool.inline-snapshot"]
    FORMAT_CMD["format-command"]
    SHORTCUTS["shortcuts"]
    
    RUFF_FORMAT["ruff format --stdin-filename"]
    SNAP_FIX["snap-fix=['create','fix']"]
    SNAP["snap=['create']"]
    
    INLINE -->|"defines"| FORMAT_CMD
    INLINE -->|"defines"| SHORTCUTS
    
    FORMAT_CMD -->|"executes"| RUFF_FORMAT
    SHORTCUTS -->|"defines"| SNAP_FIX
    SHORTCUTS -->|"defines"| SNAP
```

**Sources:** [pyproject.toml:75-80]()

## Pre-commit Hook Configuration

The `.pre-commit-config.yaml` file configures automated checks that run before commits:

### Standard Hooks

| Hook ID | Purpose |
|---------|---------|
| `no-commit-to-branch` | Prevent direct commits to `main` |
| `check-yaml` | Validate YAML syntax |
| `check-toml` | Validate TOML syntax |
| `end-of-file-fixer` | Ensure files end with newline |
| `trailing-whitespace` | Remove trailing whitespace |

**Sources:** [.pre-commit-config.yaml:2-9]()

### Text Processing Hooks

| Hook ID | Purpose | Exclusions |
|---------|---------|------------|
| `fix-smartquotes` | Convert smart quotes to straight quotes | `cassettes/` |
| `fix-spaces` | Fix non-breaking spaces | `cassettes/` |
| `fix-ligatures` | Fix typographic ligatures | `cassettes/` |

**Sources:** [.pre-commit-config.yaml:11-19]()

### Local Hooks

Local hooks execute Makefile targets:

| Hook | Entry Point | Arguments |
|------|-------------|-----------|
| `format` | `make` | `[format]` |
| `lint` | `make` | `[lint]` |
| `typecheck` | `make` | `[typecheck]` |

All local hooks run on Python files and execute without passing individual filenames.

**Sources:** [.pre-commit-config.yaml:30-52]()

## Python Version Support

The project supports Python 3.11 and later:

```mermaid
graph LR
    REQUIRES["requires-python='>=3.11'"]
    
    PY311["Python 3.11"]
    PY312["Python 3.12"]
    PY313["Python 3.13"]
    
    CLASSIFIER311["Programming Language :: Python :: 3.11"]
    CLASSIFIER312["Programming Language :: Python :: 3.12"]
    CLASSIFIER313["Programming Language :: Python :: 3.13"]
    
    REQUIRES -->|"supports"| PY311
    REQUIRES -->|"supports"| PY312
    REQUIRES -->|"supports"| PY313
    
    PY311 -->|"declared in"| CLASSIFIER311
    PY312 -->|"declared in"| CLASSIFIER312
    PY313 -->|"declared in"| CLASSIFIER313
```

**Sources:** [pyproject.toml:22](), [pyproject.toml:25-31]()

## PyPI Classifiers

The package declares the following PyPI classifiers:

| Classifier | Value |
|------------|-------|
| Development Status | `4 - Beta` |
| Intended Audience | `Developers` |
| Programming Language | `Python :: 3` |
| Python 3.11 | `Programming Language :: Python :: 3.11` |
| Python 3.12 | `Programming Language :: Python :: 3.12` |
| Python 3.13 | `Programming Language :: Python :: 3.13` |

**Sources:** [pyproject.toml:25-32]()

## Command Line Entry Point

The package registers a console script entry point:

```mermaid
graph LR
    SCRIPTS["project.scripts"]
    ENTRYPOINT["logfire-mcp"]
    MODULE["logfire_mcp.__main__"]
    FUNCTION["main()"]
    
    SCRIPTS -->|"defines"| ENTRYPOINT
    ENTRYPOINT -->|"points to"| MODULE
    MODULE -->|"calls"| FUNCTION
```

**Invocation Methods:**

| Method | Command |
|--------|---------|
| Installed package | `logfire-mcp` |
| Via pip/uvx | `uvx logfire-mcp` |
| Direct module | `python -m logfire_mcp` |

**Sources:** [pyproject.toml:35-36]()

## License Information

The project is licensed under the MIT License with copyright held by Pydantic Services Inc. (2025-present).

**Key License Terms:**
- Free to use, modify, and distribute
- Commercial use permitted
- Requires copyright notice and license text in distributions
- Provided "AS IS" without warranty

For complete license text, see [LICENSE:1-22]().

**Sources:** [pyproject.toml:23-24](), [LICENSE:1-22]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [logfire_mcp/__init__.py](logfire_mcp/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of the repository structure for the logfire-mcp project. It describes the organization of source code, tests, configuration files, and automation scripts that comprise the codebase. For information about how the application initializes and runs, see [Application Entry Points](#4.1). For details about specific tools and their implementations, see [Available Tools](#5).

## Purpose and Scope

This page documents the physical organization of files and directories in the repository, explaining what each component contains and its role in the overall system. It serves as a reference for developers navigating the codebase and understanding how different parts of the project are organized.

## Repository Root Structure

The repository follows a standard Python package layout with additional configuration for modern development tooling:

```mermaid
graph TB
    ROOT["logfire-mcp/"]
    
    subgraph "Source Package"
        SRC["logfire_mcp/"]
        INIT["__init__.py"]
        MAIN["__main__.py"]
        APPFACTORY["main.py"]
    end
    
    subgraph "Test Suite"
        TESTS["tests/"]
        TEST_FILES["test_*.py"]
        CONFTEST["conftest.py"]
        CASSETTES["cassettes/"]
    end
    
    subgraph "Project Metadata"
        PYPROJECT["pyproject.toml"]
        UVLOCK["uv.lock"]
        LICENSE["LICENSE"]
        README["README.md"]
    end
    
    subgraph "Configuration"
        GITIGNORE[".gitignore"]
        PRECOMMIT[".pre-commit-config.yaml"]
        MAKEFILE["Makefile"]
        ENVRC[".envrc (git-ignored)"]
    end
    
    subgraph "Templates"
        JINJA["README.md.jinja"]
    end
    
    subgraph "CI/CD"
        GITHUB[".github/"]
        WORKFLOWS["workflows/*.yml"]
    end
    
    subgraph "Build Artifacts"
        DIST["dist/ (git-ignored)"]
        BUILD["build/ (git-ignored)"]
        VENV[".venv (git-ignored)"]
    end
    
    ROOT --> SRC
    ROOT --> TESTS
    ROOT --> PYPROJECT
    ROOT --> GITIGNORE
    ROOT --> GITHUB
    ROOT --> JINJA
    ROOT --> DIST
    
    SRC --> INIT
    SRC --> MAIN
    SRC --> APPFACTORY
    
    TESTS --> TEST_FILES
    TESTS --> CONFTEST
    TESTS --> CASSETTES
    
    PYPROJECT -.-> UVLOCK
    PYPROJECT -.-> LICENSE
    PYPROJECT -.-> README
    
    GITIGNORE -.-> PRECOMMIT
    GITIGNORE -.-> MAKEFILE
    GITIGNORE -.-> ENVRC
    
    GITHUB --> WORKFLOWS
    
    DIST -.-> BUILD
    DIST -.-> VENV
```

**Sources:** [pyproject.toml:1-81](), [.gitignore:1-15](), [logfire_mcp/__init__.py:1]()

## Source Code Directory (`logfire_mcp/`)

The `logfire_mcp/` directory contains the main application code that implements the MCP server functionality:

| File | Purpose | Key Components |
|------|---------|----------------|
| `__init__.py` | Package initialization | Empty file marking the directory as a Python package |
| `__main__.py` | CLI entry point | `main()` function, argument parsing, server/test mode routing |
| `main.py` | Application factory | `app_factory()`, lifespan context, `AsyncLogfireQueryClient`, tool registration |

```mermaid
graph LR
    subgraph "logfire_mcp Package"
        INIT["__init__.py<br/>(package marker)"]
        
        CLI["__main__.py"]
        CLI_MAIN["main() function"]
        CLI_ARGS["argparse configuration"]
        CLI_TEST["test mode logic"]
        CLI_SERVER["server mode launcher"]
        
        FACTORY["main.py"]
        APP_FACTORY["app_factory(token, base_url)"]
        LIFESPAN["@asynccontextmanager<br/>lifespan()"]
        CLIENT["AsyncLogfireQueryClient"]
        TOOLS["Tool decorators:<br/>@mcp.tool()"]
        
        STATE["MCPState dataclass"]
    end
    
    CLI --> CLI_MAIN
    CLI_MAIN --> CLI_ARGS
    CLI_MAIN --> CLI_TEST
    CLI_MAIN --> CLI_SERVER
    
    CLI_SERVER --> APP_FACTORY
    
    FACTORY --> APP_FACTORY
    APP_FACTORY --> LIFESPAN
    APP_FACTORY --> TOOLS
    
    LIFESPAN --> CLIENT
    LIFESPAN --> STATE
    
    TOOLS --> CLIENT
```

### Entry Point Script Configuration

The package is configured as a console script entry point in [pyproject.toml:35-36]():

```toml
[project.scripts]
logfire-mcp = "logfire_mcp.__main__:main"
```

This allows the server to be invoked via the command `logfire-mcp` after installation, which maps to the `main()` function in `__main__.py`.

**Sources:** [logfire_mcp/__init__.py:1](), [pyproject.toml:35-36]()

## Test Infrastructure (`tests/`)

The test suite is organized to support comprehensive testing with fixtures, VCR cassette recordings, and snapshot testing:

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        
        CONFTEST["conftest.py"]
        FIXTURES["Pytest fixtures:<br/>- token()<br/>- base_url()<br/>- mcp_server<br/>- vcr_config()"]
        
        TEST_MAIN["test_main.py"]
        TEST_TOOLS["Tool integration tests:<br/>- test_find_exceptions_in_file<br/>- test_arbitrary_query<br/>- test_logfire_link<br/>- test_schema_reference"]
        
        TEST_README["test_readme.py"]
        README_GEN["README.md generation<br/>from Jinja template"]
        
        CASSETTES["cassettes/"]
        VCR_YAML["*.yaml files<br/>(HTTP recordings)"]
    end
    
    TESTS --> CONFTEST
    TESTS --> TEST_MAIN
    TESTS --> TEST_README
    TESTS --> CASSETTES
    
    CONFTEST --> FIXTURES
    TEST_MAIN --> TEST_TOOLS
    TEST_README --> README_GEN
    CASSETTES --> VCR_YAML
    
    FIXTURES -.->|"provides to"| TEST_TOOLS
    VCR_YAML -.->|"replays HTTP for"| TEST_TOOLS
```

### Test Fixtures and VCR Integration

The `conftest.py` file provides reusable fixtures that configure the test environment and enable deterministic HTTP testing through VCR (Video Cassette Recorder) cassettes. These cassettes record HTTP interactions on first run and replay them in subsequent test runs, eliminating dependency on live Logfire APIs during testing.

### Documentation Generation Testing

The `test_readme.py` file tests the dynamic documentation generation process, ensuring that the `README.md` file is generated correctly from the `README.md.jinja` template with up-to-date tool listings and examples.

**Sources:** Tests directory organization referenced in high-level diagrams

## Configuration Files

The project uses several configuration files to manage dependencies, code quality, and build processes:

### Package Configuration (`pyproject.toml`)

The [pyproject.toml:1-81]() file is the central configuration hub for the project:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[build-system]` | Build backend configuration | `hatchling`, `uv-dynamic-versioning` |
| `[tool.hatch.version]` | Version source | Dynamic from Git via `uv-dynamic-versioning` |
| `[project]` | Package metadata | Name, description, authors, Python version requirement |
| `[project.dependencies]` | Runtime dependencies | `logfire>=3.7.1`, `mcp[cli]>=1.10.0`, `python-dotenv>=1.1.1` |
| `[dependency-groups]` | Development dependencies | `ruff`, `pyright`, `pytest-recording`, `inline-snapshot`, etc. |
| `[tool.ruff]` | Linting and formatting | Line length (120), quote style (single), import sorting |
| `[tool.inline-snapshot]` | Snapshot testing | Format command using ruff |

```mermaid
graph LR
    subgraph "pyproject.toml Structure"
        PYPROJECT["pyproject.toml"]
        
        BUILD["[build-system]<br/>hatchling +<br/>uv-dynamic-versioning"]
        
        VERSION["[tool.hatch.version]<br/>[tool.uv-dynamic-versioning]<br/>Dynamic versioning from Git"]
        
        PROJECT["[project]<br/>Metadata, dependencies,<br/>entry points"]
        
        DEPS["[dependency-groups]<br/>dev group"]
        
        TOOLS["Tool configurations:<br/>[tool.ruff]<br/>[tool.inline-snapshot]"]
    end
    
    PYPROJECT --> BUILD
    PYPROJECT --> VERSION
    PYPROJECT --> PROJECT
    PYPROJECT --> DEPS
    PYPROJECT --> TOOLS
    
    BUILD -.->|"builds"| DIST["dist/<br/>wheel + sdist"]
    VERSION -.->|"reads"| GIT["Git tags<br/>& commits"]
    PROJECT -.->|"defines"| ENTRY["logfire-mcp<br/>console script"]
```

### Dependency Lock File (`uv.lock`)

The `uv.lock` file contains exact versions of all dependencies (both direct and transitive) to ensure reproducible builds across different environments. This file is automatically generated and maintained by the `uv` package manager.

### Git Ignore Configuration (`.gitignore`)

The [.gitignore:1-15]() file specifies which files and directories should not be tracked by Git:

- **Python artifacts**: `__pycache__/`, `*.py[oc]`, `*.egg-info`
- **Build outputs**: `build/`, `dist/`, `wheels/`
- **Virtual environment**: `.venv`
- **Local configuration**: `.envrc`, `.env`, `.claude`

**Sources:** [pyproject.toml:1-81](), [.gitignore:1-15]()

## Build System and Versioning

The project uses a modern build system with dynamic versioning:

```mermaid
graph TB
    subgraph "Build Configuration"
        HATCH["hatchling<br/>(build backend)"]
        UV_DYN["uv-dynamic-versioning<br/>(version plugin)"]
    end
    
    subgraph "Version Source"
        GIT_HISTORY["Git repository"]
        TAGS["Git tags"]
        COMMITS["Git commits"]
    end
    
    subgraph "Version Generation"
        PEP440["PEP 440 compliant<br/>version string"]
        BUMP["Automatic bump<br/>on dirty working tree"]
    end
    
    subgraph "Build Outputs"
        WHEEL["Wheel (.whl)"]
        SDIST["Source distribution (.tar.gz)"]
    end
    
    GIT_HISTORY --> TAGS
    GIT_HISTORY --> COMMITS
    
    TAGS --> UV_DYN
    COMMITS --> UV_DYN
    
    UV_DYN --> PEP440
    UV_DYN --> BUMP
    
    HATCH --> WHEEL
    HATCH --> SDIST
    
    PEP440 -.->|"embedded in"| WHEEL
    PEP440 -.->|"embedded in"| SDIST
```

The versioning configuration in [pyproject.toml:5-11]() specifies:

```toml
[tool.hatch.version]
source = "uv-dynamic-versioning"

[tool.uv-dynamic-versioning]
vcs = "git"
style = "pep440"
bump = true
```

This setup enables automatic version generation from Git history, following PEP 440 conventions, with automatic version bumping for development builds.

**Sources:** [pyproject.toml:1-11]()

## Automation and Tooling

The project includes several files for automation and developer tooling:

### Makefile

The `Makefile` provides convenient commands for common development tasks such as:
- Installing dependencies with `uv`
- Running tests with `pytest`
- Executing linters and formatters (`ruff`, `pyright`)
- Building documentation

### Pre-commit Configuration (`.pre-commit-config.yaml`)

Configures Git hooks to automatically run code quality checks before commits, typically including:
- `ruff` for linting and formatting
- `pyright` for type checking
- Other validation tools

### Documentation Templates (`README.md.jinja`)

A Jinja2 template file used to dynamically generate the `README.md`. This allows tool documentation and examples to be automatically updated from the codebase during testing.

**Sources:** Referenced in high-level diagrams

## CI/CD Workflows (`.github/workflows/`)

The `.github/workflows/` directory contains GitHub Actions workflow definitions for automated testing and publishing:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| Lint workflow | Push, PR | Runs `ruff` and `pyright` checks |
| Test workflow | Push, PR | Runs test suite across Python 3.11, 3.12, 3.13 |
| Build workflow | After lint/test pass | Creates distribution packages |
| Publish workflow | Release tags | Publishes to PyPI using trusted publishing |

```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        PUSH["Push or PR<br/>to repository"]
        
        LINT["Lint Job<br/>(ruff, pyright)"]
        TEST["Test Job<br/>(pytest on 3.11-3.13)"]
        
        BUILD["Build Job<br/>(uv build)"]
        
        RELEASE["Release Tag<br/>(v*.*.*)"]
        PUBLISH["Publish Job<br/>(PyPI trusted publishing)"]
    end
    
    PUSH --> LINT
    PUSH --> TEST
    
    LINT --> BUILD
    TEST --> BUILD
    
    RELEASE --> PUBLISH
    BUILD -.->|"artifacts used by"| PUBLISH
```

**Sources:** Referenced in high-level diagrams showing CI/CD pipeline

## Runtime Dependency Mapping

The [pyproject.toml:33]() defines three core runtime dependencies that map to specific system capabilities:

| Dependency | Version Constraint | Purpose in System |
|------------|-------------------|-------------------|
| `logfire` | `>=3.7.1` | Provides client for querying Logfire APIs, implements `AsyncLogfireQueryClient` |
| `mcp[cli]` | `>=1.10.0` | Provides FastMCP framework, `@mcp.tool()` decorators, stdio transport, and CLI runner |
| `python-dotenv` | `>=1.1.1` | Loads environment variables from `.env` files for local development configuration |

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        LOGFIRE["logfire>=3.7.1"]
        MCP["mcp[cli]>=1.10.0"]
        DOTENV["python-dotenv>=1.1.1"]
    end
    
    subgraph "Code Usage"
        CLIENT["AsyncLogfireQueryClient<br/>(in main.py)"]
        FASTMCP["FastMCP application<br/>(in main.py)"]
        TOOLS["@mcp.tool() decorators<br/>(in main.py)"]
        STDIO["app.run(transport='stdio')<br/>(in __main__.py)"]
        ENV["load_dotenv()<br/>(in __main__.py)"]
    end
    
    LOGFIRE --> CLIENT
    MCP --> FASTMCP
    MCP --> TOOLS
    MCP --> STDIO
    DOTENV --> ENV
```

The package requires Python 3.11 or higher as specified in [pyproject.toml:22]():

```toml
requires-python = ">=3.11"
```

**Sources:** [pyproject.toml:22](), [pyproject.toml:33]()

## Development Dependency Organization

The [pyproject.toml:43-51]() defines development dependencies in a `[dependency-groups]` section:

| Dependency | Purpose |
|------------|---------|
| `devtools` | Development utilities and debugging helpers |
| `inline-snapshot` | Snapshot testing with automatic updating |
| `jinja2` | Template rendering for README.md generation |
| `pyright` | Static type checking |
| `pytest-recording` | VCR cassette recording for HTTP mocking |
| `ruff` | Fast linting and code formatting |

These dependencies are only installed in development environments and are not included in distribution packages.

**Sources:** [pyproject.toml:43-51]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the license terms under which logfire-mcp is distributed and provides guidelines for contributing to the project. For information about setting up a development environment, see [Development Environment Setup](#6.1). For details on running tests and code quality tools, see [Running Tests](#6.2) and [Code Quality and Linting](#6.3).

## License

The logfire-mcp project is distributed under the MIT License, which is a permissive open-source license that allows free use, modification, and distribution of the software.

### License Terms

The project uses the standard MIT License with the following copyright holder:

| Property | Value |
|----------|-------|
| License Type | MIT License |
| Copyright Holder | Pydantic Services Inc. |
| Copyright Year | 2025 to present |
| License File | [LICENSE:1-22]() |

The MIT License grants the following permissions:
- **Use**: Run the software for any purpose
- **Modify**: Make changes to the source code
- **Distribute**: Share copies of the software
- **Sublicense**: Include in other projects with different licenses
- **Sell**: Include in commercial products

The only requirement is that the license and copyright notice must be included in all copies or substantial portions of the software.

### Project Metadata

The license is declared in the project metadata:

```
license = "MIT"
license-files = ["LICENSE"]
```

**Sources:** [pyproject.toml:23-24](), [LICENSE:1-22]()

## Contributing Guidelines

Contributions to logfire-mcp are welcome. The project follows standard GitHub workflow practices with automated quality checks to ensure code consistency and correctness.

### Contribution Workflow

```mermaid
graph TB
    FORK["Fork Repository<br/>pydantic/logfire-mcp"]
    CLONE["Clone Fork<br/>git clone"]
    SETUP["Setup Environment<br/>uv sync"]
    HOOKS["Install pre-commit<br/>pre-commit install"]
    BRANCH["Create Branch<br/>git checkout -b feature"]
    DEVELOP["Write Code<br/>logfire_mcp/*.py"]
    TEST["Run Tests<br/>make test"]
    PRECOMMIT["Pre-commit Checks<br/>format, lint, typecheck"]
    COMMIT["Commit Changes<br/>git commit"]
    PUSH["Push to Fork<br/>git push origin feature"]
    PR["Open Pull Request<br/>GitHub UI"]
    CI["CI Pipeline<br/>.github/workflows"]
    LINT_JOB["Lint Job<br/>ruff check"]
    TEST_JOB["Test Job<br/>pytest on py3.11-3.13"]
    REVIEW["Code Review<br/>by maintainers"]
    MERGE["Merge to main<br/>with squash"]
    
    FORK --> CLONE
    CLONE --> SETUP
    SETUP --> HOOKS
    HOOKS --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> PRECOMMIT
    PRECOMMIT --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> CI
    CI --> LINT_JOB
    CI --> TEST_JOB
    LINT_JOB --> REVIEW
    TEST_JOB --> REVIEW
    REVIEW --> MERGE
    
    style PRECOMMIT fill:#f9f9f9
    style CI fill:#f9f9f9
```

**Figure 1: Contribution Workflow** - Shows the complete process from forking to merging, including automated checks at multiple stages.

**Sources:** [.pre-commit-config.yaml:1-53](), [pyproject.toml:1-81]()

### Code Quality Requirements

All contributions must pass the following automated checks before being merged:

#### Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality standards on every commit. These hooks are defined in `.pre-commit-config.yaml` and must be installed locally:

```mermaid
graph LR
    subgraph "Pre-commit Framework"
        COMMIT["git commit"]
    end
    
    subgraph "Standard Hooks"
        YAML["check-yaml"]
        TOML["check-toml"]
        EOF["end-of-file-fixer"]
        TRAIL["trailing-whitespace"]
        BRANCH["no-commit-to-branch"]
    end
    
    subgraph "Text Cleanup Hooks"
        QUOTES["fix-smartquotes"]
        SPACES["fix-spaces"]
        LIGATURES["fix-ligatures"]
    end
    
    subgraph "Spelling"
        CODESPELL["codespell<br/>--skip cassettes/*"]
    end
    
    subgraph "Local Hooks via Makefile"
        FORMAT["make format<br/>ruff format"]
        LINT["make lint<br/>ruff check"]
        TYPECHECK["make typecheck<br/>pyright"]
    end
    
    COMMIT --> BRANCH
    COMMIT --> YAML
    COMMIT --> TOML
    COMMIT --> EOF
    COMMIT --> TRAIL
    COMMIT --> QUOTES
    COMMIT --> SPACES
    COMMIT --> LIGATURES
    COMMIT --> CODESPELL
    COMMIT --> FORMAT
    COMMIT --> LINT
    COMMIT --> TYPECHECK
```

**Figure 2: Pre-commit Hook Execution Flow** - Shows all automated checks that run on every commit, organized by category.

| Hook Type | Purpose | Configuration |
|-----------|---------|---------------|
| `no-commit-to-branch` | Prevents direct commits to `main` | [.pre-commit-config.yaml:5]() |
| `check-yaml` | Validates YAML syntax | [.pre-commit-config.yaml:6]() |
| `check-toml` | Validates TOML syntax | [.pre-commit-config.yaml:7]() |
| `end-of-file-fixer` | Ensures files end with newline | [.pre-commit-config.yaml:8]() |
| `trailing-whitespace` | Removes trailing whitespace | [.pre-commit-config.yaml:9]() |
| `fix-smartquotes` | Converts smart quotes to straight quotes | [.pre-commit-config.yaml:14]() |
| `fix-spaces` | Fixes non-breaking spaces | [.pre-commit-config.yaml:16]() |
| `fix-ligatures` | Removes ligature characters | [.pre-commit-config.yaml:18]() |
| `codespell` | Checks for common spelling errors | [.pre-commit-config.yaml:25]() |
| `format` | Runs `make format` (ruff format) | [.pre-commit-config.yaml:32-38]() |
| `lint` | Runs `make lint` (ruff check) | [.pre-commit-config.yaml:39-45]() |
| `typecheck` | Runs `make typecheck` (pyright) | [.pre-commit-config.yaml:46-52]() |

**Sources:** [.pre-commit-config.yaml:1-53]()

#### Ruff Configuration

The project uses `ruff` for both code formatting and linting. Contributors must ensure their code passes ruff checks:

```mermaid
graph TB
    subgraph "ruff Configuration"
        LINELEN["line-length = 120"]
    end
    
    subgraph "Enabled Lint Rules"
        Q["Q: Quotes"]
        RUF100["RUF100: Unused noqa"]
        RUF018["RUF018: Assignment in assert"]
        C90["C90: Complexity"]
        UP["UP: pyupgrade"]
        I["I: isort"]
        TID251["TID251: Banned imports"]
    end
    
    subgraph "Format Rules"
        QUOTES["inline-quotes = single"]
        MULTILINE["multiline-quotes = double"]
        NOCODEDOCS["docstring-code-format = false"]
    end
    
    subgraph "Special Configurations"
        COMBINE["combine-as-imports = true"]
        IGNORE["ignore UP031"]
    end
    
    LINELEN -.-> Q
    LINELEN -.-> RUF100
    LINELEN -.-> RUF018
    LINELEN -.-> C90
    LINELEN -.-> UP
    LINELEN -.-> I
    LINELEN -.-> TID251
    
    Q -.-> QUOTES
    Q -.-> MULTILINE
    I -.-> COMBINE
    UP -.-> IGNORE
```

**Figure 3: Ruff Configuration and Rules** - Shows the configured line length, enabled lint rules, and formatting preferences.

Key ruff settings:
- **Line Length**: 120 characters maximum [pyproject.toml:54]()
- **Quote Style**: Single quotes for inline strings, double quotes for multiline strings [pyproject.toml:67]()
- **Import Sorting**: Combines imports with `isort` [pyproject.toml:68]()
- **Enabled Rules**: Includes quotes (Q), unused noqa (RUF100), complexity (C90), pyupgrade (UP), isort (I), and more [pyproject.toml:57-65]()

**Sources:** [pyproject.toml:53-74]()

#### Type Checking

The project uses `pyright` for static type checking. All contributions must be fully typed and pass type checking without errors:

```python
# Type checking is configured in development dependencies
"pyright>=1.1.403"
```

**Sources:** [pyproject.toml:48]()

### Development Dependencies

Contributors should install the development dependency group to access all required tools:

```bash
uv sync --dev
```

The development dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `devtools` | >=0.12.2 | Debugging utilities |
| `inline-snapshot[black]` | >=0.24.0 | Snapshot testing |
| `jinja2` | >=3.1.6 | README template generation |
| `pyright` | >=1.1.403 | Type checking |
| `pytest-recording` | >=0.13.4 | HTTP request recording for tests |
| `ruff` | (latest) | Linting and formatting |

**Sources:** [pyproject.toml:43-51]()

### Continuous Integration Checks

All pull requests must pass CI checks before merging. The CI pipeline includes:

```mermaid
graph TB
    PR["Pull Request Opened"]
    
    subgraph "CI Pipeline"
        LINT["Lint Job<br/>ruff check"]
        TEST311["Test Job<br/>Python 3.11"]
        TEST312["Test Job<br/>Python 3.12"]
        TEST313["Test Job<br/>Python 3.13"]
    end
    
    LINT_PASS["Lint Passes"]
    TEST_PASS["All Tests Pass"]
    REVIEW["Ready for Review"]
    
    PR --> LINT
    PR --> TEST311
    PR --> TEST312
    PR --> TEST313
    
    LINT --> LINT_PASS
    TEST311 --> TEST_PASS
    TEST312 --> TEST_PASS
    TEST313 --> TEST_PASS
    
    LINT_PASS --> REVIEW
    TEST_PASS --> REVIEW
```

**Figure 4: Continuous Integration Pipeline** - Shows parallel execution of lint and test jobs across multiple Python versions.

For detailed information about the CI pipeline, see [Continuous Integration](#8.1).

**Sources:** [pyproject.toml:25-32]()

### Branch Protection

Direct commits to the `main` branch are prevented by:
1. Pre-commit hook: `no-commit-to-branch` [.pre-commit-config.yaml:5]()
2. GitHub branch protection rules (configured in repository settings)

All changes must be submitted through pull requests.

**Sources:** [.pre-commit-config.yaml:5]()

### Testing Requirements

Contributors should ensure their changes include appropriate tests and that all existing tests continue to pass. The test infrastructure uses:
- `pytest` for test execution
- `pytest-recording` (VCR) for HTTP request mocking [pyproject.toml:49]()
- `inline-snapshot` for snapshot testing [pyproject.toml:46]()

For detailed testing guidance, see [Running Tests](#6.2).

**Sources:** [pyproject.toml:46-49]()

### Repository Information

| Property | Value |
|----------|-------|
| Homepage | https://github.com/pydantic/logfire-mcp |
| Repository | https://github.com/pydantic/logfire-mcp |
| Issue Tracker | https://github.com/pydantic/logfire-mcp/issues |

**Sources:** [pyproject.toml:38-41]()

### Making Your First Contribution

To make your first contribution:

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Set up the development environment** (see [Development Environment Setup](#6.1))
4. **Install pre-commit hooks**: `pre-commit install`
5. **Create a feature branch**: `git checkout -b my-feature`
6. **Make your changes** to the codebase
7. **Run tests**: `make test`
8. **Commit your changes** (pre-commit hooks will run automatically)
9. **Push to your fork**: `git push origin my-feature`
10. **Open a pull request** on GitHub

The maintainers will review your contribution and provide feedback. All contributions are welcome, including bug fixes, new features, documentation improvements, and test additions.

**Sources:** [pyproject.toml:38-41](), [.pre-commit-config.yaml:1-53]()