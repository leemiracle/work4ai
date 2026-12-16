<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 10 Client Integration · fetched 2026-11-16 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)

</details>



This document provides a high-level overview of integrating Windows-MCP with various MCP-compatible clients. It serves as a central hub linking to detailed guides for specific client configurations and transport mechanisms.

For detailed architecture information, see [Architectural Layers](#3.1). For information on the core services, see [Core Services](#5).

## Overview

Windows-MCP is designed to bridge the gap between Large Language Models (LLMs) and the Windows operating system [README.md:24-26](). It exposes a rich set of tools for UI automation, file system management, and application control [manifest.json:69-116]().

Integration is primarily achieved through the Model Context Protocol (MCP), supporting multiple transport methods and configuration patterns across different AI agent platforms.

### Integration Architecture

The integration follows a standard pattern where the client spawns the Windows-MCP server as a subprocess (stdio) or connects via network (SSE/HTTP).

**Diagram: Client-Server Interaction Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        LLM["LLM Agent"]
    end

    subgraph "Code Entity Space"
        Client["MCP Client<br/>(Claude/Perplexity/etc)"]
        Server["src/windows_mcp/__main__.py<br/>FastMCP Server"]
        Tools["src/windows_mcp/server.py<br/>register_all()"]
        Desktop["src/windows_mcp/services/desktop.py<br/>DesktopService"]
    end

    User -->|"Prompt"| LLM
    LLM -->|"Tool Call"| Client
    Client -->|"JSON-RPC (stdio/SSE)"| Server
    Server -->|"Dispatch"| Tools
    Tools -->|"Execute"| Desktop
    Desktop -->|"Windows API"| OS["Windows OS"]
```

Sources: [src/windows_mcp/__main__.py:1-12](), [src/windows_mcp/server.py:28-40](), [README.md:24-26]()

## Supported Integration Methods

Windows-MCP supports several major clients, each with specific configuration requirements.

### Claude Desktop Integration
Claude Desktop is the primary client for Windows-MCP. It can be configured using a `claude_desktop_config.json` file to launch the server via `uvx` or from source.
- **Transport**: Standard Input/Output (stdio).
- **Key Files**: `claude_desktop_config.json`.
- **Command**: `uvx windows-mcp` or `uv run windows-mcp`.

For details, see [Claude Desktop Integration](#10.1).

### Other Client Integrations
Windows-MCP also supports integration with a variety of other clients, including:
- **Perplexity Desktop**: Configured via the application's connector settings.
- **Gemini CLI**: Configured via `~/.gemini/settings.json`.
- **Qwen Code**: Configured via `~/.qwen/settings.json`.
- **Codex CLI**: Configured via `~/.codex/config.toml`.

For details, see [Other Client Integrations](#10.2).

## Transport and Execution

The server supports different transport modes which determine how it communicates with the client [manifest.json:22-38]().

| Transport | Description | Use Case |
| :--- | :--- | :--- |
| `stdio` | Standard input/output pipes. | Local desktop clients (Claude, CLI). |
| `sse` | Server-Sent Events over HTTP. | Remote or web-based clients. |
| `streamable-http` | Bidirectional HTTP streaming. | Advanced remote integrations. |

**Diagram: Execution Entry Points**

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["pyproject.toml<br/>[project.scripts]<br/>'windows-mcp'"]
        Main["src/windows_mcp/__main__.py<br/>main()"]
    end

    subgraph "Transport Setup"
        Factory["src/windows_mcp/server.py<br/>_build_mcp()"]
        Run["src/windows_mcp/server.py<br/>run_server()"]
    end

    CLI -->|"Calls"| Main
    Main -->|"Invokes"| Run
    Run -->|"Configures"| Factory
    Factory -->|"Returns"| FastMCP["FastMCP Instance"]
```

Sources: [pyproject.toml:50-52](), [src/windows_mcp/__main__.py:1-12](), [src/windows_mcp/server.py:340-365](), [src/windows_mcp/server.py:368-400]()

## Common Configuration

Most clients require the following parameters to be configured:
- **Command**: Usually `uv` or `uvx` [README.md:95-107]().
- **Arguments**: Path to the directory and the `run` command [README.md:123-132]().
- **Environment Variables**: Such as `ANONYMIZED_TELEMETRY` or `WINDOWS_MCP_DEBUG` [manifest.json:30-36]().

For a full list of available environment variables, see [Environment Variables](#8.3).

Sources: [README.md:95-107](), [README.md:123-132](), [manifest.json:30-36]()

---

