<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 1 Overview · fetched 2026-11-25 -->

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

