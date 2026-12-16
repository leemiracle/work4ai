<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 6 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/more/settings.mdx](docs/more/settings.mdx)

</details>



This page provides a high-level overview of FastMCP's configuration subsystems, covering global settings that control framework execution and canonical MCP configuration formats for single and multi-server deployments. 

For deep technical details, refer to the child pages:
- [Settings and Environment](#6.1)
- [MCPServerConfig](#6.2)
- [MCPConfig (Multi-Server)](#6.3)
- [Environment Management with uv](#6.4)

## Configuration Architecture

FastMCP separates configuration into two distinct subsystems: a global framework settings mechanism powered by `pydantic-settings`, and a structural server orchestration format handled by `MCPConfig`. 

Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Global Configuration"
        EnvVars["EnvironmentVariables"] -- "Overrides" --> SettingsClass["Settings"]
        SettingsFile["DotEnvFile"] -- "Loads from" --> SettingsClass
    end
    
    subgraph "Server Configuration"
        ConfigFile["MCPJsonConfig"] -- "Parses into" --> MCPConfigClass["MCPConfig"]
        MCPConfigClass -- "Defines" --> ServerTypes["StdioMCPServer"]
    end
    
    subgraph "Runtime Components"
        FastMCPServer["FastMCP"]
        CLICommands["CLI"]
        Client["Client"]
    end
    
    SettingsClass -- "Configures" --> FastMCPServer
    SettingsClass -- "Configures" --> CLICommands
    SettingsClass -- "Configures" --> Client
    
    MCPConfigClass -- "Used by" --> ServerTypes
    ServerTypes -- "Used by" --> CLICommands
    ServerTypes -- "Used by" --> Client
    MCPConfigClass -- "Used by" --> FastMCPServer
```

**Sources:** [fastmcp_slim/fastmcp/settings.py:34-44](), [fastmcp_slim/fastmcp/mcp_config.py:1-23]()

---

## Global Settings and Environment

The global settings system utilizes `pydantic-settings` to load configurations from process environment variables (prefixed with `FASTMCP_`) and `.env` files [fastmcp_slim/fastmcp/settings.py:34-44](). These configurations control core behaviors such as logging levels, transport bindings, timeout parameters, and telemetry flags.

For details on configuration loading order, environment variable tables, and framework defaults, see [Settings and Environment](#6.1).

**Sources:** [fastmcp_slim/fastmcp/settings.py:34-44](), [fastmcp_slim/fastmcp/settings.py:72-191]()

---

## Single-Server Configuration (MCPServerConfig)

Single-server configurations define how individual MCP servers are launched, supplying execution commands, arguments, environment variables, and transport overrides. This structure mirrors the canonical schema used by hosts such as Claude Desktop and Cursor [fastmcp_slim/fastmcp/mcp_config.py:179-195]().

Title: Configuration Entity Mapping
```mermaid
graph LR
    subgraph "Configuration Entities"
        MCPConfig["MCPConfig"]
        StdioMCPServer["StdioMCPServer"]
        RemoteMCPServer["RemoteMCPServer"]
        TransformingStdioMCPServer["TransformingStdioMCPServer"]
        TransformingRemoteMCPServer["TransformingRemoteMCPServer"]
    end
    
    subgraph "Client Transports"
        StdioTransport["StdioTransport"]
        SSETransport["SSETransport"]
        StreamableHttpTransport["StreamableHttpTransport"]
        FastMCPTransport["FastMCPTransport"]
    end
    
    StdioMCPServer -- "to_transport()" --> StdioTransport
    RemoteMCPServer -- "to_transport()" --> SSETransport
    RemoteMCPServer -- "to_transport()" --> StreamableHttpTransport
    TransformingStdioMCPServer -- "to_transport()" --> FastMCPTransport
    TransformingRemoteMCPServer -- "to_transport()" --> FastMCPTransport
```

For complete field documentation and schema specifications, see [MCPServerConfig](#6.2).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:179-195](), [fastmcp_slim/fastmcp/mcp_config.py:221-255]()

---

## Multi-Server Orchestration (MCPConfig)

Multi-server configurations allow operators to orchestrate multiple independent MCP endpoints through unified mapping schemas [fastmcp_slim/fastmcp/mcp_config.py:276-285](). The configuration supports `TransformingStdioMCPServer` and `TransformingRemoteMCPServer` classes, which wrap transport streams inside a proxy layer to apply namespace collision checks, tag filters, and runtime tool transformations [fastmcp_slim/fastmcp/mcp_config.py:85-100]().

For orchestration patterns, proxy forwarding limitations, and tool transformations, see [MCPConfig (Multi-Server)](#6.3).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:85-100](), [fastmcp_slim/fastmcp/mcp_config.py:276-285]()

---

## Environment Management with uv

FastMCP includes built-in support for the `uv` package manager, allowing server processes to execute within isolated environments via `uv run` or `uvx` commands [fastmcp_slim/fastmcp/mcp_config.py:186-191](). This integration handles dependency resolution and subprocess management automatically without manual virtual environment provisioning.

For details on virtual environment setup, subprocess isolation, and caching strategies, see [Environment Management with uv](#6.4).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:14-16](), [fastmcp_slim/fastmcp/mcp_config.py:186-191]()

---

