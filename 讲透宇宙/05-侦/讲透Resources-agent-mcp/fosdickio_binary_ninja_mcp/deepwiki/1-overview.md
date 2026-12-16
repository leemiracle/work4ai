<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This document provides a high-level introduction to Binary Ninja MCP, a system that bridges Binary Ninja's reverse engineering capabilities with Large Language Model (LLM) clients through the Model Context Protocol (MCP). This page covers the system's purpose, architecture, and major components. For detailed installation instructions, see [Installation and Setup](#2). For component-specific documentation, see [Architecture Deep Dive](#3), [MCP Bridge Reference](#4), [HTTP API Reference](#5), and [Plugin Components](#6).

## What is Binary Ninja MCP

Binary Ninja MCP is a three-tier system that enables LLM-assisted reverse engineering by exposing Binary Ninja's analysis capabilities through standardized protocols. The system consists of:

1. **Binary Ninja Plugin** - A Python plugin that runs inside Binary Ninja and exposes an HTTP server
2. **MCP Bridge** - A FastMCP-based server that translates MCP protocol requests into HTTP API calls
3. **LLM Client Integration** - Support for MCP clients including Cline, Claude Desktop, Cursor, Roo Code, Windsurf, Claude Code, and LM Studio

The system allows users to interact with Binary Ninja through natural language prompts, enabling AI-assisted code analysis, function renaming, type definition, cross-reference tracking, and other reverse engineering tasks.

Sources: [README.md:1-11](), [plugin.json:1-21]()

## System Architecture

The following diagram illustrates the three-tier architecture and the flow of requests from LLM clients to Binary Ninja:

**Figure 1: Three-Tier System Architecture**

```mermaid
graph TB
    subgraph "Tier_1_LLM_Clients"
        Cline["Cline"]
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Roo["Roo Code"]
        Windsurf["Windsurf"]
        LMStudio["LM Studio"]
    end
    
    subgraph "Tier_2_MCP_Bridge"
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tools["64 MCP Tools<br/>decompile_function()<br/>get_il()<br/>list_strings()<br/>define_types()"]
        Bridge --> Tools
    end
    
    subgraph "Tier_3_Plugin"
        HTTPServer["MCPServer<br/>HTTP Server<br/>localhost:9009"]
        Endpoints["BinaryNinjaEndpoints<br/>API Layer"]
        BinaryOps["BinaryOperations<br/>Core Analysis"]
        
        HTTPServer --> Endpoints
        Endpoints --> BinaryOps
    end
    
    subgraph "Binary_Ninja_Process"
        Plugin["BinaryNinjaMCP<br/>Plugin Entry Point"]
        BNAPI["Binary Ninja API"]
        BinaryViews["BinaryView Objects"]
        
        Plugin --> HTTPServer
        BinaryOps --> BNAPI
        BNAPI --> BinaryViews
    end
    
    Cline -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    Claude -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    Cursor -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    Roo -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    Windsurf -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    LMStudio -->|"MCP Protocol<br/>JSON-RPC"| Bridge
    
    Bridge -->|"HTTP Requests"| HTTPServer
```

**Tier 1: LLM Client Layer** - MCP-compatible clients send JSON-RPC requests over stdio to the bridge. Each client runs the bridge as a subprocess configured through client-specific settings files.

**Tier 2: MCP Bridge Layer** - The `binja_mcp_bridge.py` module implements a FastMCP server that exposes 64 tools (functions) for reverse engineering operations. It translates MCP tool invocations into HTTP GET/POST requests targeting the plugin's HTTP server at `localhost:9009`.

**Tier 3: Binary Ninja Plugin Layer** - The plugin consists of three primary modules:
- `MCPServer` - HTTP server listening on port 9009
- `BinaryNinjaEndpoints` - Request routing and validation layer
- `BinaryOperations` - Core logic that interacts with Binary Ninja's API

Sources: [README.md:20-26](), [plugin.json:5-7]()

## Key Components and Code Entities

The following diagram maps high-level system concepts to specific code entities:

**Figure 2: Component Architecture with Code Entities**

```mermaid
graph TB
    subgraph "bridge_directory"
        BridgeScript["binja_mcp_bridge.py"]
        BridgeTools["@mcp.tool() decorators<br/>decompile_function<br/>get_il<br/>define_types<br/>rename_function<br/>list_strings"]
    end
    
    subgraph "plugin_directory"
        InitFile["plugin/__init__.py<br/>BinaryNinjaMCP class"]
        ServerFile["plugin/mcp_server.py<br/>MCPServer class"]
        EndpointsFile["plugin/endpoints.py<br/>BinaryNinjaEndpoints class"]
        OpsFile["plugin/binary_operations.py<br/>BinaryOperations class"]
        ConfigFile["plugin/config.py<br/>Config class"]
    end
    
    subgraph "scripts_directory"
        Installer["scripts/mcp_client_installer.py"]
        AutoSetup["scripts/auto_setup.py"]
    end
    
    subgraph "Binary_Ninja_Integration"
        PluginCommand["PluginCommand.register"]
        UIContext["UIContext.registerNotification"]
        BinaryViewAPI["binaryninjaui.BinaryView"]
    end
    
    BridgeScript --> BridgeTools
    BridgeTools -->|"HTTP GET/POST"| ServerFile
    
    InitFile --> ServerFile
    InitFile --> ConfigFile
    ServerFile --> EndpointsFile
    EndpointsFile --> OpsFile
    
    InitFile --> PluginCommand
    InitFile --> UIContext
    OpsFile --> BinaryViewAPI
    
    Installer --> AutoSetup
    AutoSetup -->|"Creates .venv"| BridgeScript
```

**Core Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `BinaryNinjaMCP` | [plugin/__init__.py]() | Plugin entry point, manages server lifecycle and UI integration |
| `MCPServer` | [plugin/mcp_server.py]() | HTTP server implementation, runs on localhost:9009 |
| `BinaryNinjaEndpoints` | [plugin/endpoints.py]() | Request routing, parameter validation, response formatting |
| `BinaryOperations` | [plugin/binary_operations.py]() | Core reverse engineering logic, multi-binary management |
| `Config` | [plugin/config.py]() | Configuration management for server settings |

**Bridge Module:**

The `binja_mcp_bridge.py` file uses the FastMCP framework to define tools through `@mcp.tool()` decorators. Each tool function maps to one or more HTTP endpoints exposed by `MCPServer`.

**Setup Scripts:**

- `mcp_client_installer.py` - Standalone installer for manual setup/uninstall operations
- `auto_setup.py` - Automatic configuration injection executed during plugin installation

Sources: [README.md:20-26](), [plugin.json:1-21]()

## Available Capabilities

Binary Ninja MCP provides 64+ tools organized into seven functional categories:

**Table 1: Tool Categories and Representative Functions**

| Category | Example Tools | Purpose |
|----------|---------------|---------|
| **Code Analysis** | `decompile_function`, `get_il`, `get_assembly_function` | Retrieve decompiled code, intermediate language, and disassembly |
| **Type System** | `define_types`, `declare_c_type`, `get_type_info`, `search_types` | Define and query type information |
| **Naming Operations** | `rename_function`, `rename_data`, `rename_single_variable` | Rename program entities |
| **Binary Structure** | `list_segments`, `list_exports`, `list_imports`, `get_entry_points` | Query binary metadata and structure |
| **Cross-References** | `get_xrefs_to`, `get_xrefs_to_field`, `get_xrefs_to_type` | Track references and usage patterns |
| **Data Inspection** | `hexdump_address`, `get_data_decl`, `list_all_strings` | Examine memory and data definitions |
| **Binary Management** | `list_binaries`, `select_binary` | Manage multiple open binaries |

Each tool is implemented as:
1. An `@mcp.tool()` decorated function in `binja_mcp_bridge.py`
2. An HTTP endpoint in `MCPServer` (defined in `mcp_server.py`)
3. A method in `BinaryNinjaEndpoints` (defined in `endpoints.py`)
4. Core logic in `BinaryOperations` (defined in `binary_operations.py`)

For complete tool documentation, see [MCP Bridge Reference](#4) and [HTTP API Reference](#5).

Sources: [README.md:125-181]()

## Request Flow Example

The following diagram illustrates how a request flows through all system layers:

**Figure 3: Request Processing Pipeline for decompile_function**

```mermaid
sequenceDiagram
    participant User
    participant MCPClient["MCP Client<br/>(e.g., Cline)"]
    participant Bridge["binja_mcp_bridge.py<br/>decompile_function()"]
    participant HTTPServer["MCPServer<br/>(localhost:9009)"]
    participant Endpoints["BinaryNinjaEndpoints<br/>decompile_function()"]
    participant BinOps["BinaryOperations<br/>get_function_by_name_or_address()"]
    participant BNAPI["Binary Ninja API"]
    
    User->>MCPClient: "Decompile main function"
    MCPClient->>Bridge: MCP tool call<br/>decompile_function("main")
    
    Bridge->>Bridge: Build HTTP request
    Bridge->>HTTPServer: GET /decompile?name=main
    
    HTTPServer->>HTTPServer: Parse query parameters<br/>Check binary loaded
    HTTPServer->>Endpoints: decompile_function("main")
    
    Endpoints->>BinOps: get_function_by_name_or_address("main")
    BinOps->>BNAPI: Query function by name
    BNAPI-->>BinOps: Function object
    
    BinOps->>BNAPI: function.hlil
    BNAPI-->>BinOps: HLIL representation
    BinOps-->>Endpoints: Formatted decompilation
    
    Endpoints-->>HTTPServer: JSON response
    HTTPServer-->>Bridge: HTTP 200 with JSON
    Bridge-->>MCPClient: MCP response
    MCPClient-->>User: Formatted result
```

Each layer has a specific responsibility:
- **Bridge Layer**: Protocol translation (MCP to HTTP)
- **HTTP Server**: Request routing and validation
- **Endpoints Layer**: API contract enforcement
- **Operations Layer**: Binary Ninja interaction logic

Sources: [README.md:131]()

## Multi-Binary Support

The `BinaryOperations` class maintains a registry of open `BinaryView` objects, allowing operations on multiple binaries:

```mermaid
graph LR
    BinOps["BinaryOperations"]
    Registry["binary_views dict"]
    CurrentView["current_view"]
    
    BV1["BinaryView 1<br/>id: 0x12345"]
    BV2["BinaryView 2<br/>id: 0x67890"]
    BV3["BinaryView 3<br/>id: 0xabcdef"]
    
    BinOps --> Registry
    BinOps --> CurrentView
    
    Registry --> BV1
    Registry --> BV2
    Registry --> BV3
    
    CurrentView -.->|"active"| BV2
```

Key methods:
- `register_binary_view(bv)` - Add a BinaryView to the registry
- `select_binary(view_id_or_filename)` - Set the active binary
- `list_binaries()` - Return all registered binaries with active status
- `get_current_view()` - Retrieve the currently active BinaryView

The active binary is automatically detected from Binary Ninja's UI context and can be changed via the `select_binary` tool.

Sources: [README.md:12-13](), [README.md:157-158]()

## Plugin Lifecycle

**Figure 4: Plugin Initialization and Server Startup**

```mermaid
graph TD
    BNStart["Binary Ninja Startup"]
    LoadPlugin["Plugin Manager loads<br/>plugin.json"]
    InitClass["BinaryNinjaMCP.__init__"]
    CreateServer["MCPServer instance"]
    CreateConfig["Config instance"]
    RegisterCmds["PluginCommand.register<br/>Start/Stop commands"]
    CreateUI["Status button<br/>QPushButton"]
    StartTimers["QTimer for status<br/>QTimer for BV monitoring"]
    StartServer["server.start()"]
    HTTPThread["HTTP Server Thread<br/>daemon=True"]
    
    BNStart --> LoadPlugin
    LoadPlugin --> InitClass
    InitClass --> CreateConfig
    InitClass --> CreateServer
    InitClass --> RegisterCmds
    InitClass --> CreateUI
    InitClass --> StartTimers
    InitClass --> StartServer
    StartServer --> HTTPThread
    
    CreateServer --> CreateConfig
```

The plugin automatically starts the HTTP server on Binary Ninja startup. Users can manually control the server through registered commands accessed via the UI button.

Sources: [README.md:92-97](), [plugin.json:1-21]()

## Configuration and Setup

MCP clients are configured through JSON files specifying how to launch the bridge:

**Typical Configuration Entry:**
```json
{
    "mcpServers": {
        "binary_ninja_mcp": {
            "command": "/path/to/.venv/bin/python",
            "args": ["/path/to/binja_mcp_bridge.py"]
        }
    }
}
```

The `auto_setup.py` script automatically injects this configuration during plugin installation for supported clients:

| Client | Configuration File |
|--------|-------------------|
| Cline | `cline_mcp_settings.json` |
| Claude Desktop | `claude_desktop_config.json` |
| Cursor | `mcp.json` |
| Windsurf | `mcp_config.json` |
| Roo Code | Configuration varies by platform |
| Claude Code | Configuration varies by platform |
| LM Studio | Configuration varies by platform |

For manual setup instructions, see [Configuring MCP Clients](#2.3).

Sources: [README.md:33-90]()

## Related Documentation

- **[Installation and Setup](#2)** - Detailed installation steps and client configuration
- **[Architecture Deep Dive](#3)** - In-depth component architecture and data flow
- **[MCP Bridge Reference](#4)** - Complete tool documentation and usage examples
- **[HTTP API Reference](#5)** - Direct HTTP endpoint reference
- **[Plugin Components](#6)** - Internal plugin structure and implementation details
- **[Use Cases and Examples](#8)** - Practical demonstrations including CTF and malware analysis
- **[Troubleshooting](#10)** - Common issues and solutions

---

