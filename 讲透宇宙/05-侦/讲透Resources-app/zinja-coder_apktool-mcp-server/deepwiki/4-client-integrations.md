<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/apktool-mcp-server · page 4 Client Integrations · fetched 2026-11-16 -->

# Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical guidance for integrating apktool-mcp-server with different AI clients and development environments. It covers the common integration patterns, configuration requirements, and client-specific setup procedures.

For detailed installation instructions, see [Installation & Setup](#2). For information about specific MCP tools available through these integrations, see [MCP Tools Reference](#3).

## Integration Architecture Overview

The apktool-mcp-server supports multiple client integration patterns through the Model Context Protocol (MCP) using STDIO transport. All integrations follow a common architecture where clients communicate with the FastMCP server instance running `apktool_mcp_server.py`.

```mermaid
graph TB
    subgraph "Client Layer"
        CLAUDE["Claude Desktop Client"]
        CHERRY["Cherry Studio Client"] 
        ZIN["ZIN-MCP-Client + Ollama"]
        CUSTOM["Custom MCP Client"]
    end
    
    subgraph "Transport Layer"
        STDIO["STDIO Transport Protocol"]
        UV["uv Package Runner"]
    end
    
    subgraph "Server Layer"
        FASTMCP["FastMCP Server Instance"]
        MAIN_PY["apktool_mcp_server.py"]
    end
    
    subgraph "Configuration Files"
        CLAUDE_CONFIG["claude_desktop_config.json"]
        CHERRY_CONFIG["Cherry Studio MCP Settings"]
        ZIN_CONFIG["ZIN Client Config"]
    end
    
    subgraph "Core Engine"
        APKTOOL_CLI["APKTool CLI"]
        WORKSPACE["apktool_mcp_server_workspace/"]
    end
    
    %% Client connections
    CLAUDE --> CLAUDE_CONFIG
    CHERRY --> CHERRY_CONFIG
    ZIN --> ZIN_CONFIG
    
    %% Transport connections
    CLAUDE_CONFIG --> UV
    CHERRY_CONFIG --> UV
    ZIN_CONFIG --> STDIO
    CUSTOM --> STDIO
    
    %% Server execution
    UV --> MAIN_PY
    STDIO --> MAIN_PY
    MAIN_PY --> FASTMCP
    
    %% Backend connections
    FASTMCP --> APKTOOL_CLI
    FASTMCP --> WORKSPACE
```

Sources: [README.md:197-249]()

## Client Integration Patterns

The server supports two primary integration patterns based on the client architecture and execution environment.

### Desktop Application Pattern

Desktop AI applications like Claude Desktop and Cherry Studio use configuration files to define MCP server connections. These clients manage the server lifecycle and communicate via STDIO.

```mermaid
graph LR
    subgraph "Desktop_Client_Process"
        APP["AI Application"]
        MCP_HANDLER["MCP Client Handler"]
    end
    
    subgraph "Configuration"
        CONFIG["mcpServers Configuration"]
        COMMAND["command: uv"]
        ARGS["args: [--directory, path, run, apktool_mcp_server.py]"]
    end
    
    subgraph "Server_Process"
        UV_RUNNER["uv Process"]
        PYTHON_PROC["Python apktool_mcp_server.py"]
        FASTMCP_INSTANCE["FastMCP Server"]
    end
    
    subgraph "MCP_Tools"
        DECODE_APK["decode_apk"]
        GET_MANIFEST["get_manifest"] 
        BUILD_APK["build_apk"]
        OTHER_TOOLS["... 10 other tools"]
    end
    
    APP --> MCP_HANDLER
    MCP_HANDLER --> CONFIG
    CONFIG --> COMMAND
    CONFIG --> ARGS
    
    COMMAND --> UV_RUNNER
    ARGS --> UV_RUNNER
    UV_RUNNER --> PYTHON_PROC
    PYTHON_PROC --> FASTMCP_INSTANCE
    
    FASTMCP_INSTANCE --> DECODE_APK
    FASTMCP_INSTANCE --> GET_MANIFEST
    FASTMCP_INSTANCE --> BUILD_APK
    FASTMCP_INSTANCE --> OTHER_TOOLS
```

Sources: [README.md:212-226](), [README.md:238-247]()

### CLI Bridge Pattern

Command-line tools and local LLM setups use direct STDIO communication, often through bridge clients that handle the MCP protocol translation.

```mermaid
graph LR
    subgraph "Local_LLM_Stack"
        OLLAMA["Ollama Local LLM"]
        ZIN_CLIENT["zin-mcp-client"]
    end
    
    subgraph "STDIO_Communication"
        STDIN["Standard Input"]
        STDOUT["Standard Output"]
        STDERR["Standard Error"]
    end
    
    subgraph "Server_Direct"
        APKTOOL_SERVER["apktool_mcp_server.py"]
        FASTMCP_DIRECT["FastMCP STDIO Handler"]
    end
    
    OLLAMA --> ZIN_CLIENT
    ZIN_CLIENT --> STDIN
    ZIN_CLIENT --> STDOUT
    
    STDIN --> APKTOOL_SERVER
    STDOUT --> APKTOOL_SERVER
    APKTOOL_SERVER --> FASTMCP_DIRECT
    
    FASTMCP_DIRECT --> STDERR
```

Sources: [README.md:183-194]()

## Common Configuration Requirements

All client integrations share these technical requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| `uv` executable | Must be in system PATH or specified absolutely | Package management and Python execution |
| `apktool_mcp_server.py` | Main server script | FastMCP server entry point |
| `apktool` CLI | System-wide installation | Backend APK processing |
| Working directory | Absolute path to server directory | Context for relative imports and resources |

### Universal Command Structure

All integrations use this command pattern:
```bash
uv --directory /path/to/apktool-mcp-server run apktool_mcp_server.py
```

The `--directory` flag ensures `uv` operates in the correct context for dependency resolution and script execution.

Sources: [README.md:216-222](), [README.md:242-247]()

## Client-Specific Integration Guides

### Claude Desktop Integration
Complete setup instructions for Claude Desktop including `claude_desktop_config.json` configuration examples. See [Claude Desktop Integration](#4.1).

### Cherry Studio Integration  
Configuration steps for Cherry Studio's MCP settings interface with stdio transport setup. See [Cherry Studio Integration](#4.2).

### Local LLM with Ollama
Using apktool-mcp-server with local LLMs through ZIN-MCP-Client bridge for offline development workflows. See [Local LLM with Ollama](#4.3).

## Integration Testing

To verify a client integration is working correctly, test these basic MCP tools:

1. `decode_apk` - Confirms APKTool CLI access and workspace setup
2. `list_smali_directories` - Validates project navigation 
3. `get_manifest` - Tests file system access and parsing

Each successful integration should expose all 13 MCP tools defined in the FastMCP server implementation.

Sources: [README.md:50-66]()

---

