<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 3 MCP Client Integration · fetched 2026-11-25 -->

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

