# Page: Overview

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

# Page: What is Binary Ninja MCP

# What is Binary Ninja MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



**Purpose and Scope**: This page explains the fundamental concept of Binary Ninja MCP - what it is, the problem it solves, and how it enables Large Language Models to interact with Binary Ninja's reverse engineering capabilities through the Model Context Protocol (MCP). For detailed architecture information, see [System Architecture](#1.2). For specific capabilities and features, see [Key Features](#1.3).

## What is Binary Ninja MCP?

Binary Ninja MCP is a three-component system that bridges Binary Ninja's reverse engineering capabilities with Large Language Model (LLM) clients through the Model Context Protocol (MCP). It allows AI assistants to programmatically analyze binaries, retrieve decompilation results, inspect types, navigate cross-references, and modify analysis artifacts directly within Binary Ninja.

The system consists of:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Binary Ninja Plugin** | HTTP server running inside Binary Ninja | `plugin/` directory, loads as Binary Ninja extension |
| **MCP Bridge** | FastMCP server translating MCP to HTTP | `bridge/binja_mcp_bridge.py` |
| **MCP Clients** | LLM applications using MCP protocol | Cline, Claude Desktop, Cursor, Roo Code, Windsurf, etc. |

Sources: [README.md:1-26](), [plugin.json:1-21]()

## The Problem Space

Traditional reverse engineering workflows require manual interaction with Binary Ninja's GUI. When working with LLM assistants, users must:

1. Copy decompilation output from Binary Ninja
2. Paste it into the LLM conversation
3. Receive suggestions from the LLM
4. Manually apply changes back in Binary Ninja
5. Repeat for each function, type, or analysis task

This manual copy-paste workflow is inefficient and breaks the flow of AI-assisted analysis. Binary Ninja MCP eliminates this friction by allowing LLM clients to directly query and modify Binary Ninja's analysis state.

```mermaid
graph LR
    subgraph "Manual Workflow"
        User1["User"]
        BN1["Binary Ninja GUI"]
        LLM1["LLM Chat"]
        
        User1 -->|"Copy decompilation"| BN1
        BN1 -->|"Paste into chat"| LLM1
        LLM1 -->|"Read suggestions"| User1
        User1 -->|"Apply manually"| BN1
    end
    
    subgraph "Binary Ninja MCP Workflow"
        User2["User"]
        Client["MCP Client<br/>(Cline, Claude, etc)"]
        Bridge["binja_mcp_bridge.py"]
        BN2["Binary Ninja Plugin"]
        
        User2 -->|"Natural language request"| Client
        Client -->|"MCP protocol calls"| Bridge
        Bridge -->|"HTTP API calls"| BN2
        BN2 -->|"Results"| Bridge
        Bridge -->|"Formatted response"| Client
        Client -->|"AI analysis"| User2
    end
```

**Diagram: Manual vs. Automated Workflow**

Sources: [README.md:3-13](), [README.md:98-123]()

## The Model Context Protocol (MCP)

The Model Context Protocol is an open standard that allows LLM applications to connect to external tools and data sources. Binary Ninja MCP implements this protocol to expose Binary Ninja's functionality as MCP tools.

### MCP Architecture in Binary Ninja MCP

```mermaid
graph TB
    subgraph "MCP Client Layer"
        Cline["Cline"]
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        
        Cline -->|"JSON-RPC over stdio"| MCPCall1["MCP Function Call:<br/>decompile_function('main')"]
        Claude -->|"JSON-RPC over stdio"| MCPCall1
        Cursor -->|"JSON-RPC over stdio"| MCPCall1
    end
    
    subgraph "MCP Bridge (binja_mcp_bridge.py)"
        FastMCP["FastMCP Framework"]
        Tools["64 MCP Tools"]
        HTTPClient["HTTP Client"]
        
        MCPCall1 --> FastMCP
        FastMCP --> Tools
        Tools -->|"Translate to HTTP"| HTTPClient
    end
    
    subgraph "Binary Ninja Plugin"
        HTTPServer["MCPServer<br/>localhost:9009"]
        Endpoints["BinaryNinjaEndpoints"]
        BinaryOps["BinaryOperations"]
        BNAPI["Binary Ninja API"]
        
        HTTPClient -->|"GET /decompile?name=main"| HTTPServer
        HTTPServer --> Endpoints
        Endpoints --> BinaryOps
        BinaryOps --> BNAPI
    end
    
    subgraph "Binary Ninja Process"
        BNCore["Binary Ninja Core"]
        LoadedBinary["Loaded Binary File"]
        
        BNAPI --> BNCore
        BNCore --> LoadedBinary
    end
```

**Diagram: MCP Protocol Flow with Code Entities**

The MCP protocol operates over JSON-RPC on standard input/output. The `binja_mcp_bridge.py` bridge receives MCP function calls and translates them into HTTP requests to the plugin's `MCPServer` class running on `localhost:9009`. The plugin then executes the request against the loaded binary and returns results through the same path.

Sources: [README.md:22-26](), [README.md:76-91]()

## Component Overview

### 1. Binary Ninja Plugin

The plugin runs inside the Binary Ninja process and provides:

- **HTTP Server**: `MCPServer` class listening on `localhost:9009`
- **API Layer**: `BinaryNinjaEndpoints` class routing requests to operations
- **Core Operations**: `BinaryOperations` class implementing reverse engineering functionality
- **UI Integration**: Status indicator, auto-start capability, multi-binary tracking

The plugin is installed through Binary Ninja's Plugin Manager or manually into the plugins directory.

```mermaid
graph TB
    subgraph "Binary Ninja Process"
        PluginManager["Binary Ninja<br/>Plugin Manager"]
        
        subgraph "BinaryNinjaMCP Plugin"
            PluginInit["plugin/__init__.py<br/>BinaryNinjaMCP class"]
            ServerInstance["plugin/server.py<br/>MCPServer instance"]
            EndpointsLayer["plugin/endpoints.py<br/>BinaryNinjaEndpoints"]
            OpsLayer["plugin/operations.py<br/>BinaryOperations"]
            
            PluginInit -->|"Creates"| ServerInstance
            ServerInstance -->|"Routes to"| EndpointsLayer
            EndpointsLayer -->|"Delegates to"| OpsLayer
        end
        
        BNAPI2["Binary Ninja API<br/>(binaryninja module)"]
        
        PluginManager -->|"Loads"| PluginInit
        OpsLayer -->|"Calls"| BNAPI2
    end
```

**Diagram: Plugin Component Structure**

Sources: [README.md:24](), [plugin.json:1-21]()

### 2. MCP Bridge

The bridge (`bridge/binja_mcp_bridge.py`) runs as a separate process launched by MCP clients. It:

- Implements the MCP server protocol using the FastMCP framework
- Exposes 64 MCP tools for reverse engineering operations
- Translates MCP function calls into HTTP requests to `localhost:9009`
- Formats HTTP responses into MCP-compliant results

The bridge is configured in each MCP client's configuration file with the path to the Python interpreter and bridge script.

Sources: [README.md:25](), [README.md:76-90]()

### 3. MCP Client Integration

Binary Ninja MCP supports multiple MCP clients through automatic setup:

| Client | Platform Support | Auto-Setup | Configuration File |
|--------|-----------------|------------|-------------------|
| Cline | VS Code extension | ✓ | `cline_mcp_settings.json` |
| Claude Desktop | Desktop app | ✓ | `claude_desktop_config.json` |
| Cursor | Code editor | ✓ | `mcp.json` |
| Roo Code | VS Code extension | ✓ | `mcp_config.json` |
| Windsurf | Code editor | ✓ | `mcp_config.json` |
| Claude Code | VS Code extension | ✓ | Configuration in extension |
| LM Studio | Desktop app | ✓ | Configuration in app |

The auto-setup system (`scripts/auto_setup.py` and `scripts/mcp_client_installer.py`) detects installed clients, creates a Python virtual environment, and injects the bridge configuration automatically during plugin installation.

Sources: [README.md:32-51](), [README.md:63-90]()

## Integration Model

### MCP Tool Exposure

The bridge exposes 64 MCP tools organized into categories:

```mermaid
graph TB
    subgraph "MCP Tools (binja_mcp_bridge.py)"
        CodeAnalysis["Code Analysis Tools<br/>decompile_function<br/>get_il<br/>get_assembly_function"]
        TypeSystem["Type System Tools<br/>define_types<br/>declare_c_type<br/>get_user_defined_type"]
        DataInspection["Data Inspection Tools<br/>hexdump_address<br/>get_data_decl<br/>list_all_strings"]
        CrossRefs["Cross-Reference Tools<br/>get_xrefs_to<br/>get_xrefs_to_field<br/>get_xrefs_to_type"]
        BinaryMgmt["Binary Management Tools<br/>list_binaries<br/>select_binary"]
        Naming["Naming Tools<br/>rename_function<br/>rename_data<br/>set_comment"]
        Structure["Binary Structure Tools<br/>list_methods<br/>list_segments<br/>get_entry_points"]
    end
    
    subgraph "HTTP Endpoints (plugin/endpoints.py)"
        DecompileEndpoint["/decompile"]
        TypesEndpoint["/defineTypes"]
        HexdumpEndpoint["/hexdump"]
        XrefsEndpoint["/getXrefsTo"]
        BinariesEndpoint["/binaries"]
        RenameEndpoint["/renameFunction"]
        MethodsEndpoint["/methods"]
    end
    
    CodeAnalysis -->|"Maps to"| DecompileEndpoint
    TypeSystem -->|"Maps to"| TypesEndpoint
    DataInspection -->|"Maps to"| HexdumpEndpoint
    CrossRefs -->|"Maps to"| XrefsEndpoint
    BinaryMgmt -->|"Maps to"| BinariesEndpoint
    Naming -->|"Maps to"| RenameEndpoint
    Structure -->|"Maps to"| MethodsEndpoint
```

**Diagram: MCP Tools to HTTP Endpoint Mapping**

Each MCP tool in the bridge corresponds to one or more HTTP endpoints in the plugin. For example, `decompile_function` calls `/decompile`, `hexdump_address` calls `/hexdump`, and `get_xrefs_to` calls `/getXrefsTo`.

Sources: [README.md:125-181](), [README.md:182-210]()

## Communication Protocol

Binary Ninja MCP uses a two-layer communication protocol:

1. **MCP Protocol (Client ↔ Bridge)**: JSON-RPC over standard input/output streams
2. **HTTP Protocol (Bridge ↔ Plugin)**: RESTful HTTP requests on `localhost:9009`

```mermaid
sequenceDiagram
    participant User
    participant Client as "MCP Client<br/>(e.g., Cline)"
    participant Bridge as "binja_mcp_bridge.py"
    participant Plugin as "Binary Ninja Plugin<br/>(MCPServer)"
    participant BN as "Binary Ninja Core"
    
    User->>Client: "Decompile the main function"
    Client->>Bridge: MCP call: decompile_function("main")
    Note over Client,Bridge: JSON-RPC over stdio
    
    Bridge->>Plugin: HTTP GET /decompile?name=main
    Note over Bridge,Plugin: HTTP on localhost:9009
    
    Plugin->>BN: Query function "main"
    BN-->>Plugin: Function object
    
    Plugin->>BN: Get HLIL representation
    BN-->>Plugin: HLIL code
    
    Plugin-->>Bridge: HTTP 200 JSON response
    Bridge-->>Client: MCP response with decompilation
    Client-->>User: Display formatted code
```

**Diagram: Request Flow from User to Binary Ninja**

This separation allows the bridge to be stateless - it simply translates between protocols. The plugin maintains all state related to loaded binaries, current analysis, and Binary Ninja API interactions.

Sources: [README.md:22-26](), [README.md:182-210]()

## Use Cases

Binary Ninja MCP enables several AI-assisted reverse engineering workflows:

| Use Case | MCP Tools Used | Description |
|----------|---------------|-------------|
| **CTF Challenge Solving** | `decompile_function`, `rename_function`, `set_comment`, `list_strings` | LLM analyzes challenge logic, renames functions/variables, adds explanatory comments |
| **Malware Analysis** | `get_xrefs_to`, `get_assembly_function`, `define_types`, `hexdump_address` | LLM traces execution flow, identifies suspicious behavior, documents findings |
| **Type Recovery** | `declare_c_type`, `search_types`, `get_xrefs_to_field` | LLM infers data structures from usage patterns, defines types |
| **Function Identification** | `search_functions_by_name`, `get_il`, `set_function_prototype` | LLM identifies library functions, sets correct prototypes |
| **Multi-Binary Analysis** | `list_binaries`, `select_binary`, `get_entry_points` | LLM compares multiple binaries, tracks relationships |

For detailed examples, see [Use Cases and Examples](#8).

Sources: [README.md:98-123]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



## Purpose and Scope

This document describes the three-tier architecture of Binary Ninja MCP, explaining how the system bridges Binary Ninja's reverse engineering capabilities with LLM clients through the Model Context Protocol (MCP). It covers the structural organization of components, their responsibilities, and how data flows between tiers.

For installation and setup procedures, see [Installation and Setup](#2). For detailed information on individual components, see [MCP Bridge Reference](#4), [HTTP API Reference](#5), and [Plugin Components](#6).

## Three-Tier Architecture Overview

Binary Ninja MCP implements a three-tier architecture that separates concerns and enables multiple LLM clients to access Binary Ninja simultaneously without client-specific code.

```mermaid
graph TB
    subgraph Tier1["Tier 1: LLM Client Layer"]
        Cline["Cline"]
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Roo["Roo Code"]
        Other["Other MCP Clients"]
    end
    
    subgraph Tier2["Tier 2: MCP Bridge Layer"]
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tools["64 MCP Tools<br/>@mcp.tool() decorated"]
    end
    
    subgraph Tier3["Tier 3: Binary Ninja Plugin Layer"]
        Server["MCPServer<br/>HTTPServer on :9009"]
        Handler["MCPRequestHandler<br/>Request routing"]
        Endpoints["BinaryNinjaEndpoints<br/>API layer"]
        BinOps["BinaryOperations<br/>Core analysis logic"]
    end
    
    subgraph BN["Binary Ninja Process"]
        Plugin["BinaryNinjaMCP Plugin<br/>__init__.py"]
        BNAPI["Binary Ninja API<br/>binaryninja module"]
        Views["BinaryView objects"]
    end
    
    Cline -->|"JSON-RPC over stdio"| Bridge
    Claude -->|"JSON-RPC over stdio"| Bridge
    Cursor -->|"JSON-RPC over stdio"| Bridge
    Roo -->|"JSON-RPC over stdio"| Bridge
    Other -->|"JSON-RPC over stdio"| Bridge
    
    Bridge -->|"HTTP GET/POST"| Server
    Tools --> Bridge
    
    Server --> Handler
    Handler --> Endpoints
    Endpoints --> BinOps
    
    Plugin --> Server
    BinOps --> BNAPI
    BNAPI --> Views
```

**Sources:** [README.md:1-50](), [bridge/binja_mcp_bridge.py:1-17](), [plugin/server/http_server.py:2066-2112]()

| Tier | Component | Technology | Communication Protocol | Port/Transport |
|------|-----------|------------|----------------------|----------------|
| 1 | LLM Clients | Various (Cline, Claude Desktop, etc.) | MCP (JSON-RPC) | stdio |
| 2 | MCP Bridge | FastMCP Python server | HTTP | Client → Bridge: stdio<br/>Bridge → Plugin: HTTP |
| 3 | Binary Ninja Plugin | Python HTTP server | HTTP REST API | localhost:9009 |

## Tier 1: LLM Client Layer

The client layer consists of various MCP-compatible applications that communicate with the bridge using the Model Context Protocol over standard input/output streams.

**Supported Clients:**
- Cline (VSCode extension)
- Claude Desktop
- Cursor
- Roo Code
- Windsurf
- Claude Code
- LM Studio

Each client is configured to launch the MCP bridge as a subprocess, passing commands and receiving responses via JSON-RPC messages on stdio. The configuration specifies the Python interpreter path and bridge script location:

```json
{
  "binary_ninja_mcp": {
    "command": "/path/to/.venv/bin/python",
    "args": ["/path/to/bridge/binja_mcp_bridge.py"]
  }
}
```

**Sources:** [README.md:28-90](), [bridge/binja_mcp_bridge.py:12-17]()

## Tier 2: MCP Bridge Layer

The bridge layer translates MCP protocol messages into HTTP requests targeting the Binary Ninja plugin. It is implemented as a FastMCP server in `binja_mcp_bridge.py`.

```mermaid
graph LR
    subgraph Bridge["binja_mcp_bridge.py"]
        FastMCP["FastMCP Server<br/>mcp = FastMCP('binja-mcp')"]
        Tools["Tool Decorators<br/>@mcp.tool()"]
        Helpers["Helper Functions<br/>safe_get(), get_json(), safe_post()"]
    end
    
    subgraph Examples["Example Tools"]
        Tool1["decompile_function()"]
        Tool2["get_il()"]
        Tool3["list_methods()"]
        Tool4["rename_function()"]
        Tool5["set_comment()"]
    end
    
    FastMCP --> Tools
    Tools --> Tool1
    Tools --> Tool2
    Tools --> Tool3
    Tools --> Tool4
    Tools --> Tool5
    
    Tool1 -->|"GET /decompile"| Helpers
    Tool2 -->|"GET /il"| Helpers
    Tool3 -->|"GET /methods"| Helpers
    Tool4 -->|"POST /renameFunction"| Helpers
    Tool5 -->|"POST /comment"| Helpers
    
    Helpers -->|"requests library"| HTTP["HTTP to localhost:9009"]
```

**Sources:** [bridge/binja_mcp_bridge.py:12-17](), [bridge/binja_mcp_bridge.py:138-809]()

### Bridge Components

**FastMCP Server Instance:**
- Declared at module level: `mcp = FastMCP("binja-mcp")`
- Handles JSON-RPC protocol automatically
- Routes tool calls to decorated functions

**HTTP Helper Functions:**

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `safe_get(endpoint, params, timeout)` | GET request returning text lines | `list[str]` |
| `get_json(endpoint, params, timeout)` | GET request returning parsed JSON | `dict` or `None` |
| `get_text(endpoint, params, timeout)` | GET request returning raw text | `str` |
| `safe_post(endpoint, data)` | POST request with form or JSON data | `str` |

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

### Tool Decoration Pattern

Each MCP tool is a Python function decorated with `@mcp.tool()`. The decorator automatically exposes the function through the MCP protocol:

```python
@mcp.tool()
def decompile_function(name: str) -> str:
    """Decompile a specific function by name and return the decompiled C code."""
    data = get_json("decompile", {"name": name}, timeout=None)
    # Process response...
```

The bridge implements 64 tools covering:
- Function analysis (decompilation, IL, assembly)
- Type system operations
- Cross-reference queries
- Data inspection
- Symbol renaming
- Binary management

**Sources:** [bridge/binja_mcp_bridge.py:138-800](), [README.md:126-181]()

## Tier 3: Binary Ninja Plugin Layer

The plugin layer implements an HTTP server within Binary Ninja that exposes reverse engineering capabilities through REST endpoints.

```mermaid
graph TB
    subgraph ServerModule["http_server.py"]
        MCPServer["MCPServer class<br/>lines 2066-2112"]
        HTTPServer["HTTPServer instance<br/>stdlib http.server"]
        Handler["MCPRequestHandler<br/>lines 14-2064"]
        Thread["daemon thread<br/>server.serve_forever()"]
    end
    
    subgraph HandlerComponents["Request Handler Components"]
        ParseQuery["_parse_query_params()<br/>line 71"]
        ParsePost["_parse_post_params()<br/>lines 75-115"]
        DoGET["do_GET()<br/>lines 223-1632"]
        DoPOST["do_POST()<br/>lines 1685-2063"]
        Endpoints2["self.endpoints property<br/>lines 21-27"]
    end
    
    subgraph Dependencies["Dependencies"]
        BinOps2["BinaryOperations<br/>binary_operations.py"]
        EndpointsAPI["BinaryNinjaEndpoints<br/>endpoints.py"]
        Config["Config<br/>config.py"]
    end
    
    MCPServer -->|"creates"| HTTPServer
    MCPServer -->|"passes"| Handler
    MCPServer -->|"instantiates"| BinOps2
    
    HTTPServer -->|"runs in"| Thread
    HTTPServer -->|"handles with"| Handler
    
    Handler --> ParseQuery
    Handler --> ParsePost
    Handler --> DoGET
    Handler --> DoPOST
    Handler --> Endpoints2
    
    Endpoints2 -->|"wraps"| EndpointsAPI
    EndpointsAPI -->|"uses"| BinOps2
    
    BinOps2 -->|"configured by"| Config
```

**Sources:** [plugin/server/http_server.py:2066-2112](), [plugin/server/http_server.py:14-28]()

### MCPServer Class

The `MCPServer` class manages the HTTP server lifecycle:

**Initialization ([plugin/server/http_server.py:2076-2080]()):**
- Accepts a `Config` object
- Instantiates `BinaryOperations` for analysis
- Creates server and thread references

**start() method ([plugin/server/http_server.py:2082-2099]()):**
- Binds to `localhost:9009` (configurable)
- Creates dynamic handler class with `binary_ops` attribute
- Spawns daemon thread running `serve_forever()`

**stop() method ([plugin/server/http_server.py:2101-2111]()):**
- Calls `server.shutdown()` to stop accepting requests
- Joins thread and cleans up resources

### MCPRequestHandler Class

The `MCPRequestHandler` class routes HTTP requests to appropriate handlers based on URL path.

**Request Processing Pattern:**

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Endpoints as BinaryNinjaEndpoints
    participant BinOps as BinaryOperations
    participant BN as Binary Ninja API
    
    Client->>Handler: GET /decompile?name=main
    Handler->>Handler: _parse_query_params()
    Handler->>Handler: _check_binary_loaded()
    Handler->>Handler: do_GET() routing
    
    alt Endpoint uses wrapper
        Handler->>Endpoints: decompile_function("main")
        Endpoints->>BinOps: get_function_info("main")
        BinOps->>BN: bv.get_function_by_name()
        BN-->>BinOps: Function object
        BinOps->>BN: func.hlil
        BN-->>BinOps: HLIL representation
        BinOps-->>Endpoints: Formatted code
        Endpoints-->>Handler: Result dict
    else Direct BinOps call
        Handler->>BinOps: method()
        BinOps->>BN: API calls
        BN-->>BinOps: Data
        BinOps-->>Handler: Result
    end
    
    Handler->>Handler: _send_json_response()
    Handler-->>Client: JSON response
```

**Sources:** [plugin/server/http_server.py:14-2064](), [plugin/server/http_server.py:223-1632]()

### Endpoint Routing

The `do_GET()` method implements routing logic using URL path matching:

| URL Path Pattern | Handler Logic | Lines |
|-----------------|---------------|-------|
| `/status` | Returns binary load status | 238-246 |
| `/functions`, `/methods` | Lists function names with pagination | 248-251 |
| `/decompile` | Decompiles function to HLIL-like C | 663-674 |
| `/assembly` | Returns disassembly | 676-730 |
| `/il` | Returns IL (HLIL/MLIL/LLIL, optional SSA) | 732-791 |
| `/strings` | Lists strings with pagination | 346-353 |
| `/localTypes` | Lists user-defined types | 316-324 |
| `/comment` | Gets/sets/deletes comments | 892-995 |
| `/binaries`, `/views` | Lists open binaries | 265-267 |
| `/selectBinary` | Switches active binary | 269-274 |

**Sources:** [plugin/server/http_server.py:223-1632]()

## BinaryOperations Core

The `BinaryOperations` class encapsulates all Binary Ninja API interactions, providing a clean abstraction for the HTTP layer.

```mermaid
graph TB
    subgraph BinaryOps["BinaryOperations"]
        CurrentView["current_view<br/>Active BinaryView"]
        ViewRegistry["_views dict<br/>id -> BinaryView mapping"]
        
        FunctionOps["Function Operations<br/>get_function_info()<br/>decompile_function()<br/>get_function_il()"]
        
        TypeOps["Type Operations<br/>list_local_types()<br/>get_type_info()<br/>define_types()"]
        
        DataOps["Data Operations<br/>get_strings()<br/>get_defined_data()<br/>infer_data_size()"]
        
        XRefOps["XRef Operations<br/>get_xrefs_to_address()<br/>get_xrefs_to_field()<br/>get_xrefs_to_type()"]
        
        ManagementOps["Binary Management<br/>register_binary_view()<br/>select_binary()<br/>list_binaries()"]
    end
    
    CurrentView --> FunctionOps
    CurrentView --> TypeOps
    CurrentView --> DataOps
    CurrentView --> XRefOps
    
    ViewRegistry --> ManagementOps
    ManagementOps --> CurrentView
```

**Multi-Binary Support:**
The `BinaryOperations` class maintains a registry of open binaries, allowing clients to work with multiple targets simultaneously:

- `register_binary_view(bv)`: Adds a `BinaryView` to the registry
- `select_binary(identifier)`: Switches `current_view` by ordinal ID, filename, or basename
- `list_binaries()`: Returns all registered views with metadata

**Sources:** [plugin/core/binary_operations.py]() (referenced in [plugin/server/http_server.py:7]())

## Data Flow Architecture

### Request Flow from Client to Binary Ninja

```mermaid
sequenceDiagram
    participant LLM as LLM Client
    participant Bridge as binja_mcp_bridge.py
    participant Server as MCPServer
    participant Handler as MCPRequestHandler
    participant Endpoints as BinaryNinjaEndpoints
    participant BinOps as BinaryOperations
    participant BN as binaryninja module
    
    LLM->>Bridge: MCP call: decompile_function("main")
    Note over Bridge: @mcp.tool() decorated function
    Bridge->>Bridge: get_json("decompile", {"name": "main"})
    Bridge->>Server: HTTP GET localhost:9009/decompile?name=main
    
    Server->>Handler: Request routed to do_GET()
    Handler->>Handler: _parse_query_params()
    Handler->>Handler: _check_binary_loaded()
    Handler->>Handler: path == "/decompile"
    Handler->>Handler: _handle_decompile("main")
    Handler->>BinOps: get_function_info("main")
    BinOps->>BN: bv.get_function_by_name("main")
    BN-->>BinOps: Function object
    BinOps-->>Handler: Function metadata
    Handler->>BinOps: decompile_function("main")
    BinOps->>BN: func.hlil.root
    BN-->>BinOps: HLIL root node
    BinOps->>BinOps: Format as C-like code
    BinOps-->>Handler: Decompiled string
    Handler->>Handler: _send_json_response({"decompiled": code})
    Handler-->>Server: JSON response
    Server-->>Bridge: HTTP 200 with JSON body
    Bridge->>Bridge: Parse response["decompiled"]
    Bridge-->>LLM: MCP response with formatted code
```

**Sources:** [bridge/binja_mcp_bridge.py:304-316](), [plugin/server/http_server.py:663-674](), [plugin/server/http_server.py:1633-1683]()

### Error Handling Flow

Each tier implements error handling appropriate to its protocol:

**Tier 2 - Bridge Layer:**
- Catches HTTP request exceptions
- Returns error messages as strings or JSON
- Handles timeouts with configurable values

Example from [bridge/binja_mcp_bridge.py:56-93]():
- Non-OK responses parsed as JSON if possible
- Synthesizes error dict with `{"error": "...", "status": code}`
- Transport errors return `{"error": "Request failed: ..."}`

**Tier 3 - Plugin Layer:**
- Validates parameters before processing
- Returns appropriate HTTP status codes (400, 404, 500)
- Includes helpful error messages with context

Example error response structure:
```json
{
  "error": "Function not found",
  "requested_name": "invalid_func",
  "available_functions": ["main", "foo", "bar"]
}
```

**Sources:** [bridge/binja_mcp_bridge.py:56-93](), [plugin/server/http_server.py:1643-1656]()

## Communication Protocols

### MCP Protocol (Tier 1 ↔ Tier 2)

The bridge implements MCP using the FastMCP library, which handles:
- JSON-RPC message framing over stdio
- Tool discovery and schema generation
- Parameter validation
- Automatic serialization/deserialization

The `mcp.run()` call at [bridge/binja_mcp_bridge.py:805]() starts the main loop.

### HTTP REST (Tier 2 ↔ Tier 3)

The bridge makes HTTP requests using the `requests` library:

**GET Requests:**
- Query parameters for simple values
- Timeout configurable per-request
- Response parsed as JSON or text

**POST Requests:**
- Form-encoded or JSON body
- Used for mutations (rename, comment, type definitions)

**Example from [bridge/binja_mcp_bridge.py:119-135]():**
```python
def safe_post(endpoint: str, data: dict | str) -> str:
    if isinstance(data, dict):
        response = requests.post(f"{binja_server_url}/{endpoint}", 
                                data=data, timeout=5)
    else:
        response = requests.post(f"{binja_server_url}/{endpoint}", 
                                data=data.encode("utf-8"), timeout=5)
```

**Sources:** [bridge/binja_mcp_bridge.py:16](), [bridge/binja_mcp_bridge.py:30-136](), [plugin/server/http_server.py:1-4]()

## Thread Safety and Concurrency

**HTTP Server Threading Model:**
- Main server runs in daemon thread ([plugin/server/http_server.py:2094-2096]())
- Each request handled in server's thread
- Binary Ninja API calls must respect BN's threading requirements

**Binary View Synchronization:**
- `BinaryOperations` maintains single `current_view` reference
- View switching is not atomic across concurrent requests
- Clients should coordinate binary selection

**Sources:** [plugin/server/http_server.py:2082-2099]()

## Port Configuration

The system uses a single configurable port:

| Component | Default Port | Configuration |
|-----------|--------------|---------------|
| MCPServer | 9009 | `Config.server.port` |
| Bridge target | 9009 | `binja_server_url` at [bridge/binja_mcp_bridge.py:16]() |

**Sources:** [bridge/binja_mcp_bridge.py:16](), [plugin/server/http_server.py:2084]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)

</details>



This page enumerates and explains the core capabilities provided by Binary Ninja MCP. These features enable LLM-assisted reverse engineering workflows by exposing Binary Ninja's analysis capabilities through standardized MCP tools.

For information about the overall system architecture and how these features are implemented across the three-tier design, see [System Architecture](#1.2). For detailed MCP tool reference and HTTP endpoint documentation, see [MCP Bridge Reference](#4) and [HTTP API Reference](#5).

---

## Feature Overview

Binary Ninja MCP provides 64+ tools organized into seven major capability areas. The following diagram shows how these feature categories map to the implementation layers:

```mermaid
graph TB
    subgraph "Feature Categories"
        MultiB["Multi-Binary Support<br/>list_binaries, select_binary"]
        FuncAnal["Function Analysis<br/>decompile, get_il, assembly"]
        TypeSys["Type System<br/>define_types, search_types, get_type_info"]
        XRefs["Cross-References<br/>get_xrefs_to_*, field/type/enum tracking"]
        DataInsp["Data Inspection<br/>hexdump, strings, data_items"]
        Naming["Naming & Annotation<br/>rename_*, set_comment"]
        BinMgmt["Binary Management<br/>make_function_at, entry_points, platforms"]
    end
    
    subgraph "Core Implementation"
        BinOps["BinaryOperations<br/>plugin/core/binary_operations.py"]
        MultiView["Multi-View Management<br/>_views_by_id, _register_view"]
        FuncOps["Function Operations<br/>get_function_by_name_or_address"]
        TypeOps["Type Operations<br/>list_local_types, get_type_info"]
        XRefOps["XRef Operations<br/>get_xrefs_to_*"]
        DataOps["Data Operations<br/>get_defined_data, infer_data_size"]
    end
    
    MultiB --> MultiView
    FuncAnal --> FuncOps
    TypeSys --> TypeOps
    XRefs --> XRefOps
    DataInsp --> DataOps
    Naming --> FuncOps
    BinMgmt --> FuncOps
    
    MultiView --> BinOps
    FuncOps --> BinOps
    TypeOps --> BinOps
    XRefOps --> BinOps
    DataOps --> BinOps
```

**Sources:** [README.md:126-180](), [plugin/core/binary_operations.py:12-3161]()

---

## Multi-Binary Support

Binary Ninja MCP supports working with multiple open binaries simultaneously. The active binary can be switched programmatically, allowing analysis across multiple targets without closing files.

### Implementation Details

| Method | Purpose | File Location |
|--------|---------|---------------|
| `register_view()` | Add BinaryView to managed list | [plugin/core/binary_operations.py:144-146]() |
| `list_open_binaries()` | List all tracked binaries with ids | [plugin/core/binary_operations.py:184-224]() |
| `select_view()` | Switch active binary by id/filename | [plugin/core/binary_operations.py:226-299]() |
| `unregister_by_filename()` | Remove closed binaries | [plugin/core/binary_operations.py:148-182]() |

The multi-binary system uses weak references ([plugin/core/binary_operations.py:18]()) to automatically prune closed binaries and maintains filename-to-id mappings ([plugin/core/binary_operations.py:20]()) for stable selection across sessions.

```mermaid
graph LR
    subgraph "BinaryOperations State"
        CurrentView["_current_view<br/>Active BinaryView"]
        ViewsById["_views_by_id<br/>dict[str, weakref]"]
        IdByFilename["_id_by_filename<br/>dict[str, str]"]
        NextId["_next_view_id<br/>int counter"]
    end
    
    subgraph "Operations"
        Register["register_view()<br/>Assign ID, store weakref"]
        List["list_open_binaries()<br/>Return [{id, filename, active}]"]
        Select["select_view()<br/>Set _current_view"]
        Prune["_prune_views()<br/>Remove dead weakrefs"]
    end
    
    Register --> ViewsById
    Register --> IdByFilename
    Register --> NextId
    List --> ViewsById
    List --> IdByFilename
    Select --> CurrentView
    Prune --> ViewsById
```

**Sources:** [plugin/core/binary_operations.py:16-300]()

---

## Function Analysis

Function analysis features provide multiple representations and manipulation capabilities for binary functions.

### Decompilation

The `decompile_function()` method ([plugin/core/binary_operations.py:670-728]()) returns HLIL (High Level IL) with address prefixes per instruction. Falls back to MLIL when HLIL unavailable.

```mermaid
graph TD
    Input["identifier: str | int<br/>Function name or address"]
    Resolve["get_function_by_name_or_address()<br/>Resolve to Function object"]
    CheckSkipped["func.analysis_skipped = False<br/>Ensure analysis runs"]
    GetHLIL["func.hlil.instructions<br/>Iterate HLIL"]
    FormatLines["Format: address + text<br/>e.g., '00401000    if (var_8)...'"]
    Output["Return formatted string"]
    
    Input --> Resolve
    Resolve --> CheckSkipped
    CheckSkipped --> GetHLIL
    GetHLIL --> FormatLines
    FormatLines --> Output
```

**Sources:** [plugin/core/binary_operations.py:670-728]()

### Intermediate Language (IL) Views

The `get_function_il()` method ([plugin/core/binary_operations.py:730-793]()) supports three IL levels with optional SSA form:

| View | Description | SSA Support |
|------|-------------|-------------|
| `hlil` | High Level IL (default) | No |
| `mlil` | Medium Level IL | Yes |
| `llil` | Low Level IL | Yes |

**Sources:** [plugin/core/binary_operations.py:730-793]()

### Assembly Representation

The `get_assembly_function()` method ([plugin/core/binary_operations.py:1786-1890]()) provides annotated assembly with:
- Hex bytes per instruction ([plugin/core/binary_operations.py:1990]())
- Resolved call targets ([plugin/core/binary_operations.py:1928-1944]())
- User comments ([plugin/core/binary_operations.py:1981-1995]())
- Block-based organization ([plugin/core/binary_operations.py:1850-1878]())

**Sources:** [plugin/core/binary_operations.py:1786-2000]()

### Function Manipulation

| Operation | Method | Description |
|-----------|--------|-------------|
| Rename | `rename_function()` | Multiple fallback strategies including symbol table | 
| Set Prototype | (via MCP bridge) | Modify function signature |
| Create Function | `make_function_at()` | Create function at address with optional platform |
| Search | `search_functions_by_name()` | (via HTTP endpoints) Substring search |

**Sources:** [plugin/core/binary_operations.py:559-638](), [plugin/core/binary_operations.py:810-968](), [README.md:155-180]()

---

## Type System Integration

The type system features enable querying, defining, and applying type information.

### Type Database Operations

```mermaid
graph TB
    subgraph "Type Sources"
        UTC["user_type_container<br/>Explicit user types"]
        ViewTypes["bv.types<br/>View-local types"]
        PlatformLibs["platform.type_libraries<br/>System types (optional)"]
    end
    
    subgraph "Type Operations"
        ListLocal["list_local_types()<br/>Enumerate types with kind/decl"]
        SearchLocal["search_local_types()<br/>Substring search"]
        GetInfo["get_type_info()<br/>Resolve with members/enums"]
        Define["define_types()<br/>Parse C declarations"]
    end
    
    subgraph "Type Classification"
        StructT["struct: StructureVariant.StructStructureType"]
        UnionT["union: StructureVariant.UnionStructureType"]
        ClassT["class: StructureVariant.ClassStructureType"]
        EnumT["enum: EnumerationTypeClass"]
        Typedef["typedef: NamedTypeReferenceClass"]
    end
    
    UTC --> ListLocal
    ViewTypes --> ListLocal
    PlatformLibs -.-> ListLocal
    
    ListLocal --> SearchLocal
    ListLocal --> GetInfo
    
    GetInfo --> StructT
    GetInfo --> UnionT
    GetInfo --> ClassT
    GetInfo --> EnumT
    GetInfo --> Typedef
```

**Sources:** [plugin/core/binary_operations.py:1173-1564]()

### Type Resolution and Details

The `get_type_info()` method ([plugin/core/binary_operations.py:1401-1564]()) returns:

- **name**: Type identifier
- **kind**: Struct/union/class/enum/typedef/primitive
- **decl**: String representation
- **members**: For struct/union/class `[{name, type, offset}]`
- **enum_members**: For enums `[{name, value}]`
- **underlying**: For typedefs, underlying type hint
- **source**: `local` (view types) or `library` (platform types)

**Sources:** [plugin/core/binary_operations.py:1401-1564]()

### Type Usage Tracking

Type system integration includes cross-reference tracking (see next section) for finding where types are used in code and data.

**Sources:** [plugin/core/binary_operations.py:2385-2969]()

---

## Cross-Reference Analysis

Cross-reference analysis enables tracking how addresses, types, and struct members are used throughout the binary.

### Address-Based References

The `get_xrefs_to_address()` method ([plugin/core/binary_operations.py:2167-2297]()) returns:

```mermaid
graph LR
    Address["Target Address<br/>int or hex string"]
    CodeRefs["Code References<br/>Function calls/jumps"]
    DataRefs["Data References<br/>Memory accesses"]
    
    subgraph "Code Reference Entry"
        CRFunc["function: str"]
        CRAddr["address: hex"]
        CRCall["following_call_address: hex (heuristic)"]
        CRTarget["following_call_target: str (heuristic)"]
    end
    
    subgraph "Data Reference Entry"
        DRFunc["function: str | None"]
        DRAddr["address: hex"]
    end
    
    Address --> CodeRefs
    Address --> DataRefs
    CodeRefs --> CRFunc
    CodeRefs --> CRAddr
    CodeRefs -.-> CRCall
    CodeRefs -.-> CRTarget
    DataRefs --> DRFunc
    DataRefs --> DRAddr
```

The heuristic for `following_call_address` ([plugin/core/binary_operations.py:2203-2274]()) attempts to identify when a data address is loaded into an argument register and passed to a subsequent call.

**Sources:** [plugin/core/binary_operations.py:2167-2297]()

### Type-Level Cross-References

| Method | Target | Strategy |
|--------|--------|----------|
| `get_xrefs_to_type()` | Struct/type name | Global instances + HLIL text matches |
| `get_xrefs_to_struct()` | Struct name | Member access + field addresses + casts |
| `get_xrefs_to_union()` | Union name | Member access + typed variables |
| `get_xrefs_to_enum()` | Enum name | Constant value matching in HLIL |
| `get_xrefs_to_field()` | Struct field | Text patterns + computed addresses |

**Sources:** [plugin/core/binary_operations.py:2299-3161]()

### Struct Cross-Reference Example

The `get_xrefs_to_struct()` method ([plugin/core/binary_operations.py:2600-2969]()) provides comprehensive tracking:

```mermaid
graph TD
    StructName["struct name: str"]
    
    subgraph "Discovery Strategies"
        Members["Extract members & offsets<br/>from type definition"]
        Globals["Find global instances<br/>type string match"]
        Symbols["Find symbol instances<br/>symbol name match"]
        FieldAddrs["Compute field addresses<br/>global_base + member_offset"]
        HLILScan["Scan HLIL for member access<br/>regex: '.field' or '->field'"]
        CastScan["Scan HLIL for casts<br/>regex: '(StructName*)'"]
    end
    
    subgraph "Results"
        DataInstances["data_instances: [{address, type, name}]"]
        DataCodeRefs["data_code_references: [{function, address, target}]"]
        FieldCodeRefs["field_code_references: [{function, address, field_address, member}]"]
        CodeRefs["code_references: [{function, address, text}]"]
        FuncTypes["functions_with_type: [func_name]"]
        VarTypes["vars_with_type: [{function, var, type}]"]
    end
    
    StructName --> Members
    StructName --> Globals
    StructName --> Symbols
    Globals --> FieldAddrs
    Symbols --> FieldAddrs
    
    Globals --> DataInstances
    DataInstances --> DataCodeRefs
    FieldAddrs --> FieldCodeRefs
    HLILScan --> CodeRefs
    CastScan --> CodeRefs
    Members --> HLILScan
```

**Sources:** [plugin/core/binary_operations.py:2600-2969]()

---

## Data Inspection

Data inspection features enable examination of memory, defined data variables, and strings.

### Hexdump Functionality

Two hexdump methods provide flexible memory inspection:

- `hexdump_address()` (via HTTP): Raw memory at address
- `hexdump_data()` (via HTTP): By data symbol name with automatic label resolution

Both support `length < 0` to read exact defined size when available ([plugin/core/binary_operations.py:1034-1045]()).

**Sources:** [README.md:187-189]()

### Data Variables

The `get_defined_data()` method ([plugin/core/binary_operations.py:970-1102]()) returns enriched data variable information:

| Field | Description |
|-------|-------------|
| `address` | Hex string |
| `name` / `raw_name` | Symbol names |
| `type` | Type string from BN |
| `size` / `width` | Exact defined size in bytes |
| `value` | Integer value for small types (≤8 bytes) |
| `bytes_hex` | Hex representation of preview bytes |
| `ascii_preview` | ASCII-printable representation |
| `repr` | Concise summary: `int:123` or `ascii:"hello"` or `hex:deadbeef` |

**Sources:** [plugin/core/binary_operations.py:970-1102]()

### Size Inference Heuristic

For data without explicit BN type width, `infer_data_size()` ([plugin/core/binary_operations.py:1104-1171]()) scans HLIL for calls to `memcmp`, `strncmp`, `memcpy`, `strncpy` where the address appears as an argument, extracting the size parameter as a best-effort length.

**Sources:** [plugin/core/binary_operations.py:1104-1171]()

### String Extraction

The `get_strings()` method ([plugin/core/binary_operations.py:1566-1653]()) provides paginated string extraction with:
- Address and length
- String type (from BN)
- Decoded and escaped value ([plugin/utils/string_utils.py]())
- Automatic null-termination handling

Filtering available via HTTP endpoint `strings/filter` with substring matching.

**Sources:** [plugin/core/binary_operations.py:1566-1653](), [README.md:201-202]()

---

## Comment and Annotation System

Comment management enables LLM-driven code annotation during analysis.

### Comment Operations

| Operation | Method | Scope |
|-----------|--------|-------|
| Set | `set_comment()` | Address-based |
| Set | `set_function_comment()` | Function-based |
| Get | `get_comment()` | Address-based |
| Get | `get_function_comment()` | Function-based |
| Delete | `delete_comment()` | Address-based |
| Delete | `delete_function_comment()` | Function-based |

**Sources:** [plugin/core/binary_operations.py:1655-1781]()

### Value Formatting

The `format_value` endpoint (via HTTP only, [README.md:185]()) converts values and annotates them as comments, supporting number base conversion for LLM-readable annotations.

**Sources:** [README.md:185]()

---

## Binary Management

Binary management features provide control over analysis scope and function creation.

### Entry Point Detection

The `get_entry_points()` method ([plugin/core/binary_operations.py:2021-2077]()) returns:
- Primary entry point from `bv.entry_point`
- Common startup symbols: `_start`, `entry`, `WinMain`, `mainCRTStartup`

Each entry includes address and resolved name.

**Sources:** [plugin/core/binary_operations.py:2021-2077]()

### Platform Enumeration

The `list_platforms()` endpoint (via HTTP) enumerates available Binary Ninja platforms for architecture-specific function creation.

**Sources:** [README.md:191]()

### Function Creation

The `make_function_at()` method ([plugin/core/binary_operations.py:810-968]()) creates functions with:

- **address**: Hex string or integer
- **platform**: Optional; `"default"` uses view/platform default
- **Idempotent**: Returns existing function if already present

Platform resolution includes fuzzy matching with suggestions on failure ([plugin/core/binary_operations.py:874-932]()).

```mermaid
graph TD
    Input["address: str | int<br/>platform: str | None"]
    Parse["Parse address to int"]
    CheckExist["Check existing function<br/>bv.get_function_at()"]
    Exists["Return {status: exists, name, address}"]
    
    ResolvePlat["Resolve platform<br/>Default: bv.platform"]
    Create["bv.create_user_function()<br/>or bv.add_function()"]
    Fetch["Fetch created function"]
    Return["Return {status: ok, name, address, platform}"]
    
    Input --> Parse
    Parse --> CheckExist
    CheckExist -->|Found| Exists
    CheckExist -->|Not Found| ResolvePlat
    ResolvePlat --> Create
    Create --> Fetch
    Fetch --> Return
```

**Sources:** [plugin/core/binary_operations.py:810-968]()

---

## Variable and Symbol Management

Additional capabilities for managing variables and symbols:

### Variable Operations

| Operation | Scope | Implementation |
|-----------|-------|----------------|
| Rename single | Function-local | `rename_single_variable()` (via MCP) |
| Rename batch | Function-local | `rename_multi_variables()` with mapping support |
| Retype | Function-local | `set_local_variable_type()`, `retype_variable()` |

Batch rename ([README.md:204-210]()) supports three input formats: JSON array, JSON mapping object, or compact pairs string.

**Sources:** [README.md:172-176](), [README.md:204-210]()

### Data Symbol Renaming

The `rename_data()` method ([plugin/core/binary_operations.py:795-808]()) creates user symbols for data addresses using `bn.SymbolType.DataSymbol`.

**Sources:** [plugin/core/binary_operations.py:795-808]()

---

## Feature Completeness Summary

The following table maps high-level capabilities to their implementation locations:

| Capability | Primary Implementation | HTTP Endpoints | MCP Tools |
|------------|----------------------|----------------|-----------|
| Multi-Binary | [binary_operations.py:16-300]() | `/binaries`, `/selectBinary` | `list_binaries`, `select_binary` |
| Function Analysis | [binary_operations.py:301-793]() | `/decompile`, `/assembly`, `/getIL` | `decompile_function`, `get_il`, `get_assembly_function` |
| Type System | [binary_operations.py:1173-1564]() | `/localTypes`, `/searchTypes`, `/getTypeInfo` | `list_local_types`, `search_types`, `get_type_info`, `define_types` |
| Cross-References | [binary_operations.py:2167-3161]() | `/getXrefsTo*` | `get_xrefs_to_*` (6 variants) |
| Data Inspection | [binary_operations.py:970-1172]() | `/hexdump*`, `/data`, `/strings` | `hexdump_*`, `get_data_decl`, `list_strings` |
| Comments | [binary_operations.py:1655-1781]() | (via MCP bridge) | `set_comment`, `get_comment`, `delete_comment` (6 variants) |
| Binary Management | [binary_operations.py:810-968](), [2021-2077]() | `/makeFunctionAt`, `/platforms` | `make_function_at`, `list_platforms`, `get_entry_points` |

**Sources:** [README.md:126-210](), [plugin/core/binary_operations.py:1-3161]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



This page provides step-by-step instructions for installing the Binary Ninja MCP plugin and configuring it to work with supported MCP clients. The installation process consists of installing the plugin itself, setting up a Python virtual environment, and configuring one or more MCP clients to communicate with the Binary Ninja MCP server.

For architectural details about how these components interact, see [Architecture Deep Dive](#3). For reference documentation on the MCP bridge tools, see [MCP Bridge Reference](#4).

## Overview

The installation process involves three main steps:

1. **Prerequisites**: Ensure Binary Ninja, Python 3.12+, and at least one MCP client are installed
2. **Plugin Installation**: Install via Binary Ninja Plugin Manager or manually
3. **Client Configuration**: Automatic setup for supported clients or manual configuration
4. **Server Startup**: Launch the MCP server and verify connectivity

The system includes automated setup utilities that detect installed MCP clients and configure them automatically, minimizing manual configuration steps.

## Prerequisites

Before installing Binary Ninja MCP, ensure the following software is installed:

| Requirement | Version | Notes |
|------------|---------|-------|
| Binary Ninja | Any current version | Commercial or Personal license |
| Python | 3.12 or higher | System Python for virtual environment creation |
| MCP Client | Latest version | At least one from supported list below |

### Supported MCP Clients

The following MCP clients support automatic configuration:

1. **Cline** (recommended for VS Code users)
2. **Roo Code** 
3. **Claude Desktop** (recommended for standalone use)
4. **Cursor**
5. **Windsurf**
6. **Claude Code**
7. **LM Studio**

**Important**: Install your chosen MCP client(s) *before* installing the Binary Ninja MCP plugin to enable automatic configuration. If you install an MCP client after the plugin, you may need to reinstall the plugin or run the manual setup script.

**Sources**: [README.md:27-46]()

## Installing the Plugin

Binary Ninja MCP can be installed through the Plugin Manager or manually. Both methods trigger automatic setup of detected MCP clients.

### Via Binary Ninja Plugin Manager

The recommended installation method is through Binary Ninja's built-in Plugin Manager:

1. Open Binary Ninja
2. Navigate to `Plugins > Manage Plugins`
3. Search for "Binary Ninja MCP"
4. Click `Install`
5. Restart Binary Ninja when prompted

The Plugin Manager installation automatically:
- Downloads the plugin to Binary Ninja's plugin directory
- Creates a Python virtual environment at `.venv`
- Installs Python dependencies from `bridge/requirements.txt`
- Detects and configures installed MCP clients
- Creates a sentinel file `.mcp_auto_setup_done` to prevent redundant setup

### Manual Installation

To install manually, clone or download the repository to Binary Ninja's plugin directory:

```bash
# On macOS
cd ~/Library/Application\ Support/Binary\ Ninja/plugins/
git clone https://github.com/fosdickio/binary_ninja_mcp

# On Linux
cd ~/.binaryninja/plugins/
git clone https://github.com/fosdickio/binary_ninja_mcp

# On Windows
cd %APPDATA%\Binary Ninja\plugins\
git clone https://github.com/fosdickio/binary_ninja_mcp
```

After manual installation, restart Binary Ninja. The plugin will automatically execute the setup process on first load.

### Installation Flow

```mermaid
graph TD
    User["User initiates<br/>installation"]
    PluginMgr["Binary Ninja<br/>Plugin Manager"]
    ManualCopy["Manual git clone<br/>to plugin directory"]
    
    PluginInit["plugin/__init__.py<br/>BinaryNinjaMCP class"]
    AutoSetup["auto_setup.install_mcp_clients()"]
    
    CheckSentinel["Check .mcp_auto_setup_done"]
    DetectClients["Detect installed clients<br/>via _targets()"]
    CreateVenv["create_venv_with_system_python()<br/>creates .venv"]
    InstallDeps["pip install -r<br/>bridge/requirements.txt"]
    InjectConfigs["Inject mcpServers entry<br/>into client configs"]
    WriteSentinel["Write .mcp_auto_setup_done"]
    
    User --> |"Option 1"| PluginMgr
    User --> |"Option 2"| ManualCopy
    
    PluginMgr --> PluginInit
    ManualCopy --> PluginInit
    
    PluginInit --> AutoSetup
    AutoSetup --> CheckSentinel
    CheckSentinel --> |"Not found"| DetectClients
    CheckSentinel --> |"Found"| End["Setup complete"]
    
    DetectClients --> CreateVenv
    CreateVenv --> InstallDeps
    InstallDeps --> InjectConfigs
    InjectConfigs --> WriteSentinel
    WriteSentinel --> End
```

**Diagram**: Installation and auto-setup flow showing the path from user action through plugin initialization to configured MCP clients.

**Sources**: [README.md:33-62](), [plugin/utils/auto_setup.py:88-182]()

## Configuring MCP Clients

Binary Ninja MCP uses an automated configuration system that detects installed MCP clients and injects the necessary server configuration. For unsupported clients, manual configuration is available.

### Automatic Configuration

The automatic setup process is handled by the `install_mcp_clients()` function, which:

1. Detects the operating system (Windows, macOS, Linux)
2. Searches for known MCP client configuration directories
3. Creates or updates client configuration files with the `binary_ninja_mcp` server entry
4. Uses the virtual environment Python interpreter for launching the bridge

The configuration entry includes:

| Field | Value | Purpose |
|-------|-------|---------|
| `command` | `.venv/bin/python3` (Unix)<br/>`.venv/Scripts/python.exe` (Windows) | Python interpreter in virtual environment |
| `args` | `["bridge/binja_mcp_bridge.py"]` | Path to MCP bridge script |
| `timeout` | `1800` | 30-minute timeout for bridge operations |
| `disabled` | `false` | Server enabled by default |
| `env` | Platform-specific variables | Python path and environment variables |

### Configuration File Locations

```mermaid
graph TD
    Platform{"Operating System"}
    
    Windows["Windows"]
    macOS["macOS"]
    Linux["Linux"]
    
    Platform --> Windows
    Platform --> macOS
    Platform --> Linux
    
    Windows --> ClineWin["Cline<br/>%APPDATA%/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
    Windows --> ClaudeWin["Claude Desktop<br/>%APPDATA%/Claude/<br/>claude_desktop_config.json"]
    Windows --> CursorWin["Cursor<br/>~/.cursor/<br/>mcp.json"]
    
    macOS --> ClineMac["Cline<br/>~/Library/Application Support/Code/<br/>User/globalStorage/saoudrizwan.claude-dev/<br/>settings/cline_mcp_settings.json"]
    macOS --> ClaudeMac["Claude Desktop<br/>~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
    macOS --> CursorMac["Cursor<br/>~/.cursor/<br/>mcp.json"]
    
    Linux --> ClineLinux["Cline<br/>~/.config/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
    Linux --> CursorLinux["Cursor<br/>~/.cursor/<br/>mcp.json"]
```

**Diagram**: Platform-specific configuration file paths used by `_targets()` function to locate and update MCP client configurations.

**Sources**: [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-114]()

### Manual Configuration

If automatic setup fails or for unsupported MCP clients, use the standalone installer script:

```bash
# From the plugin directory
cd ~/Library/Application\ Support/Binary\ Ninja/plugins/binary_ninja_mcp

# Install configuration for all detected clients
python scripts/mcp_client_installer.py --install

# Uninstall configuration from all clients
python scripts/mcp_client_installer.py --uninstall

# Print generic configuration template
python scripts/mcp_client_installer.py --config
```

For completely unsupported clients, manually add this configuration to the client's MCP settings file:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/ABSOLUTE/PATH/TO/.venv/bin/python3",
      "args": [
        "/ABSOLUTE/PATH/TO/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

Replace `/ABSOLUTE/PATH/TO` with the actual path to the plugin directory. The command must point to the Python interpreter inside the `.venv` directory, not Binary Ninja's embedded Python.

**Sources**: [README.md:63-91](), [scripts/mcp_client_installer.py:60-73]()

### Virtual Environment Setup

The plugin creates an isolated Python virtual environment to avoid dependency conflicts with Binary Ninja's embedded Python:

```mermaid
graph LR
    SystemPython["System Python 3.12+<br/>get_python_executable()"]
    CreateVenv["python -m venv<br/>.venv directory"]
    InstallReqs["pip install<br/>bridge/requirements.txt"]
    VenvPython[".venv/bin/python3<br/>Isolated interpreter"]
    BridgeScript["bridge/binja_mcp_bridge.py<br/>FastMCP server"]
    
    SystemPython --> |"create_venv_with_system_python()"| CreateVenv
    CreateVenv --> InstallReqs
    InstallReqs --> VenvPython
    VenvPython --> |"Executes"| BridgeScript
    
    subgraph ".venv Contents"
        VenvPython
        FastMCP["fastmcp package"]
        HTTPx["httpx package"]
        OtherDeps["Other dependencies"]
    end
```

**Diagram**: Virtual environment creation flow managed by `create_venv_with_system_python()` from [plugin/utils/python_detection.py]().

The virtual environment approach ensures:
- MCP bridge dependencies (FastMCP, httpx) are isolated
- Binary Ninja's embedded Python is not modified
- MCP clients can communicate with the bridge via standard stdio
- Windows compatibility (Binary Ninja's embedded interpreter launcher causes stdio issues)

**Sources**: [plugin/utils/auto_setup.py:35-48](), [scripts/mcp_client_installer.py:45-54]()

## Starting the Server

The MCP server starts automatically when Binary Ninja launches if the plugin is installed. Manual control is available through plugin commands and a UI status indicator.

### Automatic Startup

The plugin attempts to start the HTTP server on initialization:

1. Binary Ninja loads the plugin from `plugin.json`
2. `BinaryNinjaMCP.__init__()` instantiates the plugin class
3. `MCPServer` instance is created and `server.start()` is called
4. HTTP server binds to `localhost:9009`
5. Status indicator appears in the bottom-left corner of the UI

If port 9009 is already in use, the server will fail to start. Check the Binary Ninja log console for error messages.

### Manual Server Control

Two plugin commands provide manual control:

| Command | Action | Location |
|---------|--------|----------|
| `Start MCP Server` | Starts the HTTP server on `localhost:9009` | `Plugins > Start MCP Server` |
| `Stop MCP Server` | Stops the HTTP server and closes all connections | `Plugins > Stop MCP Server` |

These commands are registered via `PluginCommand.register()` in the plugin initialization.

### Status Indicator

A visual status indicator appears in Binary Ninja's status bar (bottom-left corner):

| Indicator | Meaning |
|-----------|---------|
| 🟢 Green dot | Server is running and accepting connections |
| 🔴 Red dot | Server is stopped or failed to start |

The indicator is implemented as a `QPushButton` widget that updates every 500ms via a `QTimer`. Clicking the indicator toggles the server on/off.

```mermaid
graph TD
    PluginInit["BinaryNinjaMCP.__init__()"]
    CreateServer["MCPServer instance<br/>localhost:9009"]
    StartServer["server.start()<br/>Daemon thread"]
    
    CreateButton["QPushButton<br/>status indicator"]
    IndicatorTimer["QTimer<br/>500ms interval"]
    UpdateStatus["_update_indicator_button()<br/>Check server.is_running()"]
    
    BVMonitorTimer["QTimer<br/>1000ms interval"]
    DiscoverBinaries["_discover_open_binaries()<br/>Register BinaryViews"]
    
    PluginInit --> CreateServer
    PluginInit --> CreateButton
    PluginInit --> StartServer
    
    CreateButton --> IndicatorTimer
    IndicatorTimer --> UpdateStatus
    UpdateStatus --> |"Update text and color"| CreateButton
    
    StartServer --> BVMonitorTimer
    BVMonitorTimer --> DiscoverBinaries
```

**Diagram**: Server lifecycle and UI integration showing the components from `plugin/__init__.py` that manage server state and visual feedback.

**Sources**: [plugin/__init__.py:1-200]() (entire file)

### Verifying the Connection

To verify the server is running and accepting connections:

1. Check the status indicator in Binary Ninja's UI (should be green 🟢)
2. Open a terminal and test the health endpoint:

```bash
curl http://localhost:9009/health
```

Expected response:
```json
{"status": "OK"}
```

3. Check the Binary Ninja log console for startup messages
4. In your MCP client, attempt to list available tools - you should see 64 tools from the `binary_ninja_mcp` server

If the connection fails:
- Verify port 9009 is not in use by another application
- Check that the virtual environment was created successfully
- Ensure the MCP client configuration points to the correct Python interpreter
- Review the Binary Ninja console log for error messages

For detailed troubleshooting, see [Troubleshooting](#10).

**Sources**: [README.md:92-97]()

## Configuration Reference

### MCP Server Entry Structure

The complete structure of the MCP server configuration entry:

```json
{
  "binary_ninja_mcp": {
    "command": "/path/to/.venv/bin/python3",
    "args": [
      "/path/to/bridge/binja_mcp_bridge.py"
    ],
    "timeout": 1800,
    "disabled": false,
    "env": {
      "PYTHONPATH": "/path/to/binary/ninja",
      "BN_DISABLE_AUTO_UPDATE": "1"
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `command` | string | Absolute path to virtual environment Python interpreter |
| `args` | array | Command-line arguments - path to bridge script |
| `timeout` | integer | Maximum seconds for bridge operations (default 1800) |
| `disabled` | boolean | Whether the server is disabled (default false) |
| `env` | object | Optional environment variables passed to the bridge process |

The `env` object is populated by `copy_python_env()` and may include Binary Ninja-specific paths and Python environment variables required for the bridge to locate Binary Ninja's API modules.

**Sources**: [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

### Sentinel File

The `.mcp_auto_setup_done` sentinel file prevents redundant auto-setup on every Binary Ninja launch:

- **Location**: Plugin root directory
- **Content**: Single line containing `"ok"`
- **Purpose**: Marks successful completion of automatic configuration
- **Removal**: Deleted by `--uninstall` flag to allow re-running setup

The sentinel check in `install_mcp_clients()` includes logic to proceed with setup if the sentinel exists but no client actually has the `binary_ninja_mcp` server configured, handling edge cases where the sentinel was created but configuration failed.

**Sources**: [plugin/utils/auto_setup.py:94-114](), [scripts/mcp_client_installer.py:214-224]()

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This page documents the software requirements needed before installing Binary Ninja MCP. It covers Binary Ninja version requirements, Python version requirements, supported MCP clients, and operating system compatibility. For actual installation steps, see [Installing the Plugin](#2.2).

## Required Software Components

Binary Ninja MCP requires three main software components to be installed before the plugin can function. The system has specific version requirements and platform dependencies that must be satisfied.

### Binary Ninja Version Requirements

Binary Ninja MCP requires Binary Ninja version 4.0 or later. This minimum version is enforced by the [plugin.json:20]() metadata file through the `minimumbinaryninjaversion` field set to `4000`.

| Requirement | Value | Defined In |
|-------------|-------|------------|
| Minimum Binary Ninja Version | 4.0 (build 4000) | [plugin.json:20]() |
| Plugin API | `python3` | [plugin.json:6]() |
| Plugin Types | `core`, `binaryview`, `architecture`, `helper` | [plugin.json:5]() |

The plugin uses Binary Ninja's Python 3 API exclusively and integrates as a core plugin with access to binary view, architecture, and helper functionality.

**Sources:** [plugin.json:5-6](), [plugin.json:20]()

### Python Version Requirements

The system requires Python 3.12 or later. This requirement applies to both the virtual environment created during setup and the Python interpreter used by Binary Ninja to load the plugin.

```
Python 3.12+ is required for:
- Virtual environment creation (.venv directory)
- FastMCP server dependencies in bridge layer
- Binary Ninja plugin execution
```

The Python version check is performed during the auto-setup process by scripts that detect the system's Python installation. The virtual environment is created with the detected Python interpreter and dependencies are installed from `requirements.txt`.

**Sources:** [README.md:30]()

### MCP Client Requirements

Binary Ninja MCP supports seven MCP clients with automatic configuration. At least one MCP client must be installed **before** installing the Binary Ninja plugin to enable auto-setup functionality.

```mermaid
graph TB
    subgraph "Supported MCP Clients"
        Cline["Cline<br/>(recommended)"]
        Claude["Claude Desktop<br/>(recommended)"]
        Roo["Roo Code"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
        ClaudeCode["Claude Code"]
        LMStudio["LM Studio"]
    end
    
    subgraph "Configuration Files"
        ClineConfig["cline_mcp_settings.json"]
        ClaudeConfig["claude_desktop_config.json"]
        CursorConfig["mcp.json"]
        WindsurfConfig["mcp_config.json"]
    end
    
    subgraph "Auto-Setup System"
        Detector["Client Detection Logic"]
        Injector["Config Injection"]
        Sentinel[".mcp_auto_setup_done"]
    end
    
    Cline -.->|"has config"| ClineConfig
    Claude -.->|"has config"| ClaudeConfig
    Cursor -.->|"has config"| CursorConfig
    Windsurf -.->|"has config"| WindsurfConfig
    
    ClineConfig --> Detector
    ClaudeConfig --> Detector
    CursorConfig --> Detector
    WindsurfConfig --> Detector
    
    Detector --> Injector
    Injector --> Sentinel
```

**MCP Client Auto-Setup Support**

| Client | Priority | Config File | Notes |
|--------|----------|-------------|-------|
| Cline | Recommended | `cline_mcp_settings.json` | VSCode extension |
| Claude Desktop | Recommended | `claude_desktop_config.json` | Anthropic's desktop app |
| Roo Code | Supported | (client-specific) | VSCode extension |
| Cursor | Supported | `mcp.json` | AI-powered IDE |
| Windsurf | Supported | `mcp_config.json` | AI coding assistant |
| Claude Code | Supported | (client-specific) | Command-line tool |
| LM Studio | Supported | (client-specific) | Local LLM server |

The auto-setup process is triggered automatically when the plugin is installed through the Binary Ninja Plugin Manager or during manual installation. For details on how auto-setup works, see [Auto-Setup System](#7.1).

**Sources:** [README.md:36-46]()

### Installation Order Requirement

The MCP client **must** be installed before the Binary Ninja plugin to enable automatic configuration. This ordering constraint is critical for the auto-setup system to function correctly.

```mermaid
sequenceDiagram
    participant User
    participant System
    participant MCPClient as "MCP Client"
    participant Plugin as "Binary Ninja Plugin"
    participant AutoSetup as "Auto-Setup Process"
    
    User->>System: Install MCP Client
    System->>MCPClient: Create config file
    MCPClient-->>System: Config file exists
    
    User->>System: Install Binary Ninja Plugin
    System->>Plugin: Load plugin files
    Plugin->>AutoSetup: Trigger auto_setup.py
    
    AutoSetup->>System: Detect MCP client configs
    System-->>AutoSetup: Found config files
    
    AutoSetup->>AutoSetup: Create .venv
    AutoSetup->>System: Inject mcpServers entry
    System->>MCPClient: Update config file
    AutoSetup->>System: Create .mcp_auto_setup_done
    
    Note over User,AutoSetup: If MCP client not installed first,<br/>auto-setup cannot inject configuration
```

If the MCP client is installed **after** the Binary Ninja plugin, users must either:
1. Reinstall the Binary Ninja plugin to trigger auto-setup again
2. Manually configure the MCP client using the installer script: `python scripts/mcp_client_installer.py --install`
3. Manually edit the client's configuration file following the template in [README.md:75-88]()

**Sources:** [README.md:37-38](), [README.md:51]()

## Operating System Compatibility

Binary Ninja MCP supports three operating systems as defined in [plugin.json:13]():

```mermaid
graph LR
    subgraph "Platform Support"
        Darwin["Darwin (macOS)"]
        Windows["Windows"]
        Linux["Linux"]
    end
    
    subgraph "Common Requirements"
        BN["Binary Ninja 4.0+"]
        Python["Python 3.12+"]
        MCPClient["MCP Client"]
    end
    
    Darwin --> BN
    Windows --> BN
    Linux --> BN
    
    Darwin --> Python
    Windows --> Python
    Linux --> Python
    
    Darwin --> MCPClient
    Windows --> MCPClient
    Linux --> MCPClient
```

### Platform-Specific Considerations

| Platform | Python Path Detection | Config Locations | Notes |
|----------|----------------------|------------------|-------|
| Darwin (macOS) | `/usr/bin/python3`, `/usr/local/bin/python3` | User home directory | Uses Homebrew Python if available |
| Windows | `python.exe`, `python3.exe` in PATH | AppData/Local, AppData/Roaming | Requires Python from Microsoft Store or official installer |
| Linux | `/usr/bin/python3`, system Python | User home directory, XDG config dirs | Uses distribution Python package |

The auto-setup scripts detect the operating system and adjust paths accordingly for virtual environment creation and configuration file injection.

**Sources:** [plugin.json:13]()

## Verification Checklist

Before proceeding to installation, verify all prerequisites are met:

| Component | Check Method | Expected Result |
|-----------|--------------|-----------------|
| Binary Ninja | `Help > About Binary Ninja` | Version 4.0 or higher |
| Python | `python3 --version` | Python 3.12.x or higher |
| MCP Client | Check applications/extensions | At least one client installed |
| Operating System | `uname -s` (Unix) or `ver` (Windows) | Darwin, Linux, or Windows |

Once all prerequisites are satisfied, proceed to [Installing the Plugin](#2.2) for installation instructions.

**Sources:** [README.md:27-31](), [plugin.json:13](), [plugin.json:20]()

---

# Page: Installing the Plugin

# Installing the Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This page covers the installation process for the Binary Ninja MCP plugin. Two installation methods are supported: installation through Binary Ninja's Plugin Manager and manual installation. Both methods automatically trigger the setup process for supported MCP clients after installation.

For information about prerequisites and required software, see [Prerequisites](#2.1). For configuring MCP clients after installation, see [Configuring MCP Clients](#2.3). For starting and verifying the server, see [Starting the Server](#2.4).

## Installation Methods

The Binary Ninja MCP plugin can be installed using one of two methods. Both methods install identical plugin files and trigger the same auto-setup process for MCP clients.

### Installation via Plugin Manager

The recommended installation method uses Binary Ninja's built-in Plugin Manager. This method handles repository cloning and dependency management automatically.

**Steps:**

1. Open Binary Ninja
2. Navigate to `Plugins > Manage Plugins`
3. Search for "Binary Ninja MCP"
4. Click Install

The Plugin Manager installs the plugin to the Binary Ninja plugins directory at:
- **macOS**: `~/Library/Application Support/Binary Ninja/plugins/repositories/community/plugins/fosdickio_binary_ninja_mcp`
- **Linux**: `~/.binaryninja/plugins/repositories/community/plugins/fosdickio_binary_ninja_mcp`
- **Windows**: `%APPDATA%\Binary Ninja\plugins\repositories\community\plugins\fosdickio_binary_ninja_mcp`

Sources: [README.md:53-57](), [plugin.json:1-21]()

### Manual Installation

Manual installation involves cloning the repository directly into the Binary Ninja plugins directory. This method provides the same functionality as Plugin Manager installation.

**Steps:**

1. Locate your Binary Ninja plugins directory (see paths above)
2. Clone the repository:
```bash
cd <plugins_directory>
git clone https://github.com/fosdickio/binary_ninja_mcp fosdickio_binary_ninja_mcp
```

The plugin must be placed in a subdirectory named `fosdickio_binary_ninja_mcp` to match the expected plugin structure.

Sources: [README.md:59-61]()

```mermaid
graph TB
    Start["User initiates installation"]
    
    subgraph "Method 1: Plugin Manager"
        PM_Open["Open Plugins > Manage Plugins"]
        PM_Search["Search 'Binary Ninja MCP'"]
        PM_Install["Click Install"]
        PM_Clone["Binary Ninja clones repository<br/>to plugins/repositories/community/"]
    end
    
    subgraph "Method 2: Manual"
        Manual_Navigate["Navigate to plugins directory"]
        Manual_Clone["git clone repository<br/>as fosdickio_binary_ninja_mcp"]
    end
    
    subgraph "Common Installation Path"
        Files_Installed["Plugin files installed:<br/>plugin.json<br/>__init__.py<br/>plugin/ directory<br/>bridge/ directory<br/>scripts/ directory"]
        BN_Loads["Binary Ninja detects plugin.json"]
        Auto_Setup_Check["Check for .mcp_auto_setup_done"]
    end
    
    Start --> PM_Open
    Start --> Manual_Navigate
    
    PM_Open --> PM_Search --> PM_Install --> PM_Clone
    Manual_Navigate --> Manual_Clone
    
    PM_Clone --> Files_Installed
    Manual_Clone --> Files_Installed
    
    Files_Installed --> BN_Loads
    BN_Loads --> Auto_Setup_Check
    
    Auto_Setup_Check -->|"Not found"| Run_Auto_Setup["scripts/auto_setup.py executes"]
    Auto_Setup_Check -->|"Found"| Skip_Setup["Skip auto-setup"]
    
    Run_Auto_Setup --> Complete["Installation complete"]
    Skip_Setup --> Complete
```

**Diagram: Plugin Installation Flow**

Sources: [README.md:53-61](), [plugin.json:1-21]()

## Installed File Structure

After installation, the following directory structure is created within the plugin directory:

| Path | Description |
|------|-------------|
| `plugin.json` | Plugin metadata and configuration |
| `__init__.py` | Plugin entry point |
| `plugin/` | Core plugin code directory |
| `plugin/__init__.py` | `BinaryNinjaMCP` class definition |
| `plugin/mcp_server.py` | `MCPServer` HTTP server implementation |
| `plugin/binary_ninja_endpoints.py` | `BinaryNinjaEndpoints` API layer |
| `plugin/binary_operations.py` | `BinaryOperations` core analysis logic |
| `bridge/` | MCP bridge components |
| `bridge/binja_mcp_bridge.py` | FastMCP server with 64 tools |
| `bridge/requirements.txt` | Python dependencies for bridge |
| `scripts/` | Setup and configuration utilities |
| `scripts/auto_setup.py` | Automatic MCP client configuration |
| `scripts/mcp_client_installer.py` | Manual setup utility |
| `.venv/` | Python virtual environment (created during setup) |
| `.mcp_auto_setup_done` | Sentinel file (created after first setup) |

Sources: [README.md:1-215](), [plugin.json:1-21]()

## Post-Installation Auto-Setup

After the plugin files are installed, the auto-setup process runs automatically on first load. This process configures supported MCP clients without manual intervention.

### Auto-Setup Process

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja"
    participant Plugin as "plugin/__init__.py"
    participant AutoSetup as "scripts/auto_setup.py"
    participant Venv as "Virtual Environment"
    participant Clients as "MCP Client Configs"
    
    BN->>Plugin: Load plugin on startup
    Plugin->>Plugin: Check for .mcp_auto_setup_done
    
    alt Sentinel file not found
        Plugin->>AutoSetup: Execute auto_setup.py
        
        AutoSetup->>AutoSetup: Detect installed MCP clients:<br/>Cline, Claude Desktop, Cursor,<br/>Roo Code, Windsurf, etc.
        
        AutoSetup->>Venv: Create .venv directory
        AutoSetup->>Venv: Install requirements.txt<br/>(fastmcp, httpx)
        
        AutoSetup->>Clients: Read client config files
        AutoSetup->>Clients: Inject binary_ninja_mcp entry
        AutoSetup->>Clients: Write updated configs
        
        AutoSetup->>AutoSetup: Create .mcp_auto_setup_done
        AutoSetup-->>Plugin: Setup complete
    else Sentinel file exists
        Plugin->>Plugin: Skip auto-setup
    end
    
    Plugin->>BN: Continue loading plugin
```

**Diagram: Auto-Setup Sequence**

The auto-setup process performs these steps:

1. **Detection**: Scans for installed MCP clients in platform-specific locations
2. **Virtual Environment**: Creates `.venv` and installs dependencies from `bridge/requirements.txt`
3. **Configuration**: Injects the `binary_ninja_mcp` server entry into each detected client's config file
4. **Sentinel Creation**: Creates `.mcp_auto_setup_done` to prevent redundant runs

Sources: [README.md:37-51](), [README.md:63-90]()

### Supported MCP Clients

Auto-setup detects and configures these clients:

| Client | Configuration File | Notes |
|--------|-------------------|-------|
| Cline | `cline_mcp_settings.json` | Recommended |
| Claude Desktop | `claude_desktop_config.json` | Recommended |
| Roo Code | Configuration varies | Auto-detected |
| Cursor | `mcp.json` | Auto-detected |
| Windsurf | `mcp_config.json` | Auto-detected |
| Claude Code | Configuration varies | Auto-detected |
| LM Studio | Configuration varies | Auto-detected |

Sources: [README.md:38-46]()

## Configuration Entry

The auto-setup process injects this configuration entry into each detected MCP client:

```json
{
    "mcpServers": {
        "binary_ninja_mcp": {
            "command": "/absolute/path/to/plugins/fosdickio_binary_ninja_mcp/.venv/bin/python",
            "args": [
                "/absolute/path/to/plugins/fosdickio_binary_ninja_mcp/bridge/binja_mcp_bridge.py"
            ],
            "timeout": 1800,
            "disabled": false
        }
    }
}
```

The paths are automatically resolved to absolute paths based on the plugin installation location. The virtual environment's Python interpreter is used to ensure access to installed dependencies.

Sources: [README.md:77-87]()

```mermaid
graph TB
    subgraph "Plugin Directory Structure"
        PluginRoot["fosdickio_binary_ninja_mcp/"]
        
        PluginJSON["plugin.json"]
        InitPy["__init__.py"]
        
        PluginDir["plugin/"]
        PluginInit["plugin/__init__.py<br/>(BinaryNinjaMCP)"]
        MCPServer["plugin/mcp_server.py<br/>(MCPServer)"]
        Endpoints["plugin/binary_ninja_endpoints.py<br/>(BinaryNinjaEndpoints)"]
        BinOps["plugin/binary_operations.py<br/>(BinaryOperations)"]
        
        BridgeDir["bridge/"]
        BridgePy["bridge/binja_mcp_bridge.py<br/>(FastMCP server)"]
        BridgeReqs["bridge/requirements.txt"]
        
        ScriptsDir["scripts/"]
        AutoSetupPy["scripts/auto_setup.py"]
        InstallerPy["scripts/mcp_client_installer.py"]
        
        VenvDir[".venv/<br/>(created by auto-setup)"]
        VenvBin[".venv/bin/python"]
        VenvLib[".venv/lib/site-packages/"]
        
        Sentinel[".mcp_auto_setup_done<br/>(created by auto-setup)"]
    end
    
    PluginRoot --> PluginJSON
    PluginRoot --> InitPy
    PluginRoot --> PluginDir
    PluginRoot --> BridgeDir
    PluginRoot --> ScriptsDir
    PluginRoot --> VenvDir
    PluginRoot --> Sentinel
    
    PluginDir --> PluginInit
    PluginDir --> MCPServer
    PluginDir --> Endpoints
    PluginDir --> BinOps
    
    BridgeDir --> BridgePy
    BridgeDir --> BridgeReqs
    
    ScriptsDir --> AutoSetupPy
    ScriptsDir --> InstallerPy
    
    VenvDir --> VenvBin
    VenvDir --> VenvLib
    
    BridgeReqs -.->|"pip install"| VenvLib
    VenvBin -.->|"executes"| BridgePy
```

**Diagram: Installed Plugin File Structure and Dependencies**

Sources: [README.md:1-215](), [plugin.json:1-21]()

## Verification

After installation, verify the plugin loaded successfully:

1. **Check Plugin List**: Navigate to `Plugins > Manage Plugins` and verify "Binary Ninja MCP" appears in the installed plugins list
2. **Check Version**: The plugin version should match the value in `plugin.json` (currently 1.0.1)
3. **Check Console**: Open Binary Ninja's console (`` Ctrl+` `` or `Cmd+``) and verify no error messages related to "MCP" or "binary_ninja_mcp"
4. **Check Status Button**: A status indicator button should appear in the bottom-left corner of the Binary Ninja UI (covered in detail in [Starting the Server](#2.4))

Sources: [plugin.json:19-20]()

### Troubleshooting Installation

If the plugin does not appear or fails to load:

| Issue | Solution |
|-------|----------|
| Plugin not listed | Ensure the directory is named `fosdickio_binary_ninja_mcp` |
| Import errors | Verify Binary Ninja version ≥ 4.0 (minimum version from `plugin.json:20`) |
| Auto-setup failed | Manually run `python scripts/mcp_client_installer.py --install` |
| Virtual environment missing | Manually create: `python3 -m venv .venv && .venv/bin/pip install -r bridge/requirements.txt` |

For detailed troubleshooting, see [Server Connection Issues](#10.1) and [Python Environment Issues](#10.3).

Sources: [plugin.json:20](), [README.md:69-72]()

## Manual Setup (Optional)

If auto-setup fails or you need to configure unsupported MCP clients, use the manual installer script:

```bash
# Install and configure all detected clients
python scripts/mcp_client_installer.py --install

# Remove all configurations
python scripts/mcp_client_installer.py --uninstall

# Print generic configuration JSON
python scripts/mcp_client_installer.py --config
```

The `--install` flag performs the same operations as auto-setup but can be run at any time. The `--uninstall` flag removes the MCP server entry from all client configurations and deletes the `.mcp_auto_setup_done` sentinel file.

For detailed manual configuration instructions, see [Configuring MCP Clients](#2.3).

Sources: [README.md:69-72]()

---

# Page: Configuring MCP Clients

# Configuring MCP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)
- [scripts/setup_claude_desktop.py](scripts/setup_claude_desktop.py)

</details>



This page explains how MCP clients (Cline, Claude Desktop, Cursor, etc.) are configured to connect to the Binary Ninja MCP server. Configuration occurs automatically during plugin installation for supported clients, but can also be performed manually using command-line tools.

For information about installing the Binary Ninja plugin itself, see [Installing the Plugin](#2.2). For information about starting the MCP server after configuration, see [Starting the Server](#2.4).

## Auto-Setup Process

The plugin includes an automatic configuration system that runs during installation. When the plugin loads for the first time, it detects installed MCP clients on the system and injects the appropriate server configuration into each client's settings file.

### Auto-Setup Flow

```mermaid
flowchart TD
    PluginLoad["Plugin loads in Binary Ninja"]
    CheckSentinel{"Sentinel file<br/>'.mcp_auto_setup_done'<br/>exists?"}
    DetectClients["install_mcp_clients()<br/>Detect installed clients"]
    CreateVenv["_ensure_local_venv()<br/>Create/verify .venv"]
    InjectConfigs["Inject 'binary_ninja_mcp'<br/>into client configs"]
    WriteSentinel["Write .mcp_auto_setup_done"]
    Skip["Skip setup"]
    
    PluginLoad --> CheckSentinel
    CheckSentinel -->|No| DetectClients
    CheckSentinel -->|Yes| Skip
    DetectClients --> CreateVenv
    CreateVenv --> InjectConfigs
    InjectConfigs --> WriteSentinel
```

**Sources:** [plugin/utils/auto_setup.py:88-182]()

The auto-setup process executes the following steps:

1. **Sentinel Check**: Checks for `.mcp_auto_setup_done` in the plugin root directory [plugin/utils/auto_setup.py:94-114]()
2. **Client Detection**: Scans platform-specific paths for installed MCP clients via `_targets()` [plugin/utils/auto_setup.py:51-86]()
3. **Virtual Environment**: Creates or verifies `.venv` with dependencies via `_ensure_local_venv()` [plugin/utils/auto_setup.py:35-48]()
4. **Configuration Injection**: Reads existing client configs, injects `binary_ninja_mcp` server entry [plugin/utils/auto_setup.py:126-172]()
5. **Sentinel Creation**: Writes sentinel file to prevent redundant setup [plugin/utils/auto_setup.py:174-180]()

### Virtual Environment Creation

```mermaid
flowchart LR
    SystemPython["System Python 3.10+"]
    CreateVenv["create_venv_with_system_python()"]
    VenvDir[".venv directory"]
    InstallDeps["pip install -r<br/>requirements.txt"]
    VenvPython[".venv/bin/python3<br/>(or Scripts/python.exe)"]
    
    SystemPython --> CreateVenv
    CreateVenv --> VenvDir
    VenvDir --> InstallDeps
    InstallDeps --> VenvPython
```

**Sources:** [plugin/utils/auto_setup.py:35-48](), [plugin/utils/python_detection.py]()

The virtual environment is created at `[plugin_root]/.venv` and populated with dependencies from `bridge/requirements.txt`. The venv Python executable path is platform-dependent:
- **Windows**: `.venv/Scripts/python.exe` [plugin/utils/auto_setup.py:30]()
- **macOS/Linux**: `.venv/bin/python3` [plugin/utils/auto_setup.py:32]()

## Manual Setup

Manual configuration can be performed using the `mcp_client_installer.py` script. This is useful when:
- Adding a new MCP client after plugin installation
- Reinstalling configurations after manual removal
- Troubleshooting auto-setup issues

### Installer Commands

```bash
# Install configuration for all detected clients
python scripts/mcp_client_installer.py --install

# Remove configuration from all clients
python scripts/mcp_client_installer.py --uninstall

# Print generic config JSON for manual copying
python scripts/mcp_client_installer.py --config
```

**Sources:** [scripts/mcp_client_installer.py:196-230](), [README.md:69-73]()

The `--install` command replicates the auto-setup behavior, while `--uninstall` removes the `binary_ninja_mcp` entry from all client configs and deletes the `.mcp_auto_setup_done` sentinel [scripts/mcp_client_installer.py:212-225]().

### Installation Process Details

```mermaid
flowchart TD
    Start["install_mcp_servers()"]
    GetTargets["_config_targets()<br/>Platform-specific paths"]
    IterateClients["For each client"]
    CheckDir{"Config directory<br/>exists?"}
    ReadConfig["Read existing config<br/>(or create empty)"]
    InjectEntry["Set mcpServers['binary_ninja_mcp']<br/>with command, args, env"]
    WriteConfig["Write JSON to config file"]
    NextClient["Next client"]
    Done["Return modified count"]
    
    Start --> GetTargets
    GetTargets --> IterateClients
    IterateClients --> CheckDir
    CheckDir -->|No| NextClient
    CheckDir -->|Yes| ReadConfig
    ReadConfig --> InjectEntry
    InjectEntry --> WriteConfig
    WriteConfig --> NextClient
    NextClient --> IterateClients
    NextClient --> Done
```

**Sources:** [scripts/mcp_client_installer.py:117-193]()

The installer preserves existing configuration keys and only modifies the `mcpServers.binary_ninja_mcp` entry. If a legacy key `binary_ninja_mcp_max` exists, its configuration is migrated to the new key [scripts/mcp_client_installer.py:145-156]().

## Supported MCP Clients

The following table lists all MCP clients with auto-setup support and their platform-specific configuration file locations.

| Client Name | Windows Config Path | macOS Config Path | Linux Config Path |
|-------------|---------------------|-------------------|-------------------|
| **Cline** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| **Roo Code** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | `~/Library/Application Support/Claude/claude_desktop_config.json` | *(not supported)* |
| **Cursor** | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` |
| **Claude Code** | `~/.claude.json` | `~/.claude.json` | `~/.claude.json` |
| **LM Studio** | `~/.lmstudio/mcp.json` | `~/.lmstudio/mcp.json` | `~/.lmstudio/mcp.json` |

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-114]()

Path resolution logic:
- **Windows**: Uses `%APPDATA%` environment variable (typically `C:\Users\<username>\AppData\Roaming`) [plugin/utils/auto_setup.py:54]()
- **macOS**: Uses `~/Library/Application Support` for application data [plugin/utils/auto_setup.py:64-72]()
- **Linux**: Uses `~/.config` for XDG-compliant applications [plugin/utils/auto_setup.py:74-82]()

## Configuration Structure

Each MCP client configuration file contains an `mcpServers` object. The auto-setup process injects a `binary_ninja_mcp` entry with the following structure:

### Configuration Entry Format

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/plugin/.venv/bin/python3",
      "args": [
        "/path/to/plugin/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "PYTHONPATH": "/path/to/Binary Ninja/python"
      }
    }
  }
}
```

**Sources:** [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

### Configuration Fields

```mermaid
graph TD
    Config["binary_ninja_mcp config"]
    Command["command<br/>Path to venv Python"]
    Args["args<br/>Array with bridge path"]
    Timeout["timeout: 1800<br/>30 minute timeout"]
    Disabled["disabled: false<br/>Enable by default"]
    Env["env (optional)<br/>Python environment vars"]
    
    Config --> Command
    Config --> Args
    Config --> Timeout
    Config --> Disabled
    Config --> Env
    
    Command --> VenvPython[".venv/bin/python3<br/>or .venv/Scripts/python.exe"]
    Args --> BridgeScript["bridge/binja_mcp_bridge.py"]
    Env --> PythonPath["PYTHONPATH, DYLD_LIBRARY_PATH, etc."]
```

**Sources:** [plugin/utils/auto_setup.py:158-164]()

| Field | Description | Value |
|-------|-------------|-------|
| `command` | Python executable path | Absolute path to `.venv/bin/python3` (or `Scripts/python.exe` on Windows) |
| `args` | Command arguments | Array containing absolute path to `bridge/binja_mcp_bridge.py` |
| `timeout` | Server response timeout | `1800` seconds (30 minutes) |
| `disabled` | Enable/disable server | `false` (enabled by default) |
| `env` | Environment variables | Optional. Contains `PYTHONPATH`, `DYLD_LIBRARY_PATH`, etc. if Binary Ninja uses custom Python |

The `env` field is populated by `copy_python_env()` when Binary Ninja uses an embedded or custom Python installation [scripts/mcp_client_installer.py:167-168]().

## Configuration Validation

After setup completes, verify the configuration was applied correctly:

### Verification Steps

1. **Check Sentinel File**: Confirm `.mcp_auto_setup_done` exists in plugin root directory
2. **Inspect Client Config**: Open the client's configuration file and verify `binary_ninja_mcp` entry exists
3. **Verify Python Path**: Ensure `command` points to `.venv/bin/python3` (not Binary Ninja's embedded Python)
4. **Check Bridge Path**: Ensure `args[0]` points to `bridge/binja_mcp_bridge.py`
5. **Test Virtual Environment**: Run `.venv/bin/python3 -m pip list` to verify dependencies installed

```mermaid
flowchart LR
    Sentinel[".mcp_auto_setup_done<br/>exists"]
    ConfigFile["Client config file<br/>contains entry"]
    VenvExists[".venv directory<br/>populated"]
    BridgeExists["binja_mcp_bridge.py<br/>accessible"]
    DepsInstalled["requirements.txt<br/>dependencies installed"]
    
    Sentinel --> ConfigFile
    ConfigFile --> VenvExists
    VenvExists --> BridgeExists
    BridgeExists --> DepsInstalled
```

**Sources:** [plugin/utils/auto_setup.py:94-96](), [scripts/mcp_client_installer.py:214-220]()

If verification fails, run `python scripts/mcp_client_installer.py --uninstall` followed by `--install` to reset the configuration.

## Manual Configuration for Unsupported Clients

For MCP clients without auto-setup support, use the `--config` command to generate a configuration template:

```bash
python scripts/mcp_client_installer.py --config
```

This outputs a JSON snippet that can be manually copied into the client's configuration file [scripts/mcp_client_installer.py:60-73]().

### Generic Configuration Template

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/absolute/path/to/plugin/.venv/bin/python3",
      "args": [
        "/absolute/path/to/plugin/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

**Sources:** [README.md:77-88]()

**Important Notes:**
- Replace placeholder paths with absolute paths to your plugin installation
- Use forward slashes (`/`) on all platforms
- On Windows, use `.venv/Scripts/python.exe` instead of `.venv/bin/python3`
- Ensure the `command` path points to the virtual environment Python, not Binary Ninja's embedded interpreter

### Configuration File Locations

If the client's configuration file location is unknown:

1. Check the client's documentation for MCP configuration settings
2. Search for existing `mcp.json`, `mcp_settings.json`, or similar files in common locations:
   - `~/.config/<client-name>/`
   - `~/Library/Application Support/<client-name>/` (macOS)
   - `%APPDATA%\<client-name>\` (Windows)
3. Consult the client's settings UI for configuration file path

## Configuration Persistence

Configuration entries persist across Binary Ninja and MCP client restarts. The `.mcp_auto_setup_done` sentinel prevents redundant setup attempts.

### Reconfiguration Scenarios

```mermaid
flowchart TD
    NeedReconfig["Need to reconfigure?"]
    AddedNewClient{"Added new<br/>MCP client?"}
    DeletedSentinel{"Deleted<br/>.mcp_auto_setup_done?"}
    ManuallyEdited{"Manually edited<br/>config?"}
    ReinstallPlugin{"Reinstalled<br/>plugin?"}
    
    NeedReconfig --> AddedNewClient
    NeedReconfig --> DeletedSentinel
    NeedReconfig --> ManuallyEdited
    NeedReconfig --> ReinstallPlugin
    
    AddedNewClient -->|Yes| RunInstaller["Run --install"]
    DeletedSentinel -->|Yes| AutoSetup["Auto-setup on next plugin load"]
    ManuallyEdited -->|Yes| NoAction["No action needed"]
    ReinstallPlugin -->|Yes| AutoSetup
```

**Sources:** [plugin/utils/auto_setup.py:94-114](), [scripts/mcp_client_installer.py:212-225]()

To force reconfiguration:
- **Method 1**: Delete `.mcp_auto_setup_done` and restart Binary Ninja
- **Method 2**: Run `python scripts/mcp_client_installer.py --uninstall` then `--install`
- **Method 3**: Manually edit the client's configuration file

The installer script provides `--uninstall` which removes both the configuration entries and the sentinel file, enabling fresh setup [scripts/mcp_client_installer.py:212-225]().

---

# Page: Starting the Server

# Starting the Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/__init__.py](plugin/__init__.py)

</details>



This page explains how to start and stop the MCP server within Binary Ninja, understand the status indicator, and verify that the server is running and ready to accept connections from MCP clients. For information about configuring MCP clients to connect to the server, see [Configuring MCP Clients](#2.3). For details about the server's internal architecture, see [MCPServer Implementation](#6.2).

---

## Manual Server Control

The Binary Ninja MCP plugin provides two methods for manually controlling the server: menu commands and a clickable status indicator in the status bar.

### Menu Commands

Two plugin commands are registered in the Binary Ninja menu system:

| Command | Action | Requirements |
|---------|--------|--------------|
| `MCP Server\Start MCP Server` | Starts the HTTP server on `localhost:9009` | Active BinaryView must be open |
| `MCP Server\Stop MCP Server` | Stops the server and clears the active binary | Server must be running |

**Start Server Flow:**

```mermaid
flowchart TD
    StartCmd["start_server(bv)"]
    CheckBV{"bv is None?"}
    ShowPopup["Show 'No BinaryView' popup"]
    CheckRunning{"Server already running?"}
    ShowAlready["Log: 'Server already running'"]
    SetBV["Set current_view = bv"]
    RegisterBV["Register BinaryView"]
    StartHTTP["server.start()"]
    ClearFlag["_mcp_user_stopped = False"]
    UpdateUI["Update status indicator to 🟢"]
    ShowSuccess["Show success popup"]
    
    StartCmd --> CheckBV
    CheckBV -->|Yes| ShowPopup
    CheckBV -->|No| CheckRunning
    CheckRunning -->|Yes| ShowAlready
    CheckRunning -->|No| SetBV
    SetBV --> RegisterBV
    RegisterBV --> StartHTTP
    StartHTTP --> ClearFlag
    ClearFlag --> UpdateUI
    UpdateUI --> ShowSuccess
```

**Sources:** [plugin/__init__.py:16-55]()

**Stop Server Flow:**

```mermaid
flowchart TD
    StopCmd["stop_server(bv)"]
    CheckRunning{"Server running?"}
    ShowNotRunning["Show 'Not running' popup"]
    SetFlag["_mcp_user_stopped = True"]
    ClearBV["current_view = None"]
    StopHTTP["server.stop()"]
    UpdateUI["Update status indicator to 🔴"]
    ShowSuccess["Show stopped popup"]
    
    StopCmd --> CheckRunning
    CheckRunning -->|No| ShowNotRunning
    CheckRunning -->|Yes| SetFlag
    SetFlag --> ClearBV
    ClearBV --> StopHTTP
    StopHTTP --> UpdateUI
    UpdateUI --> ShowSuccess
```

**Sources:** [plugin/__init__.py:57-73]()

### Prerequisites for Starting

The server requires an active `BinaryView` to start. If no binary is open when the start command is invoked, the plugin displays a warning message and defers the start until a binary is loaded. This validation ensures that the server has a valid target binary to operate on.

**Sources:** [plugin/__init__.py:18-22]()

---

## Status Indicator Button

The plugin creates a clickable status button in Binary Ninja's status bar that provides visual feedback about the server state and allows toggling the server on/off.

### Status Button States

| State | Display | Meaning |
|-------|---------|---------|
| Running | 🟢 MCP: Running | Server is active and accepting HTTP requests |
| Stopped | 🔴 MCP: Stopped | Server is not running |

### Button Location and Creation

The status button is created and inserted into the Binary Ninja status bar at initialization. The button is placed at index 1 in the status bar widget layout, positioning it near the left side but not at the far left edge.

```mermaid
graph LR
    StatusBar["QStatusBar"]
    Container["QWidget Container<br/>(mcpStatusContainer)"]
    Button["QPushButton<br/>(mcpStatusButton)"]
    LeftMargin["Left margin<br/>(icon size + padding)"]
    
    StatusBar --> Container
    Container --> LeftMargin
    Container --> Button
    
    style Button fill:#f9f9f9
    style Container fill:#f0f0f0
```

**Sources:** [plugin/__init__.py:162-268]()

The button is wrapped in a container widget with horizontal margins to prevent accidental clicks on the margin area. The left margin is calculated based on the Binary Ninja toolbar icon size (default 24 pixels).

**Sources:** [plugin/__init__.py:140-159](), [plugin/__init__.py:203-211]()

### Click Behavior

When clicked, the status button toggles the server state:

```mermaid
flowchart TD
    Click["Button clicked"]
    CheckState{"Server running?"}
    CallStop["plugin.stop_server(None)"]
    GetBV["Get active BinaryView from UIContext"]
    CheckBV{"BinaryView available?"}
    ShowPopup["Show 'No BinaryView' popup"]
    CallStart["plugin.start_server(bv)"]
    UpdateButton["Update button state"]
    
    Click --> CheckState
    CheckState -->|Yes| CallStop
    CheckState -->|No| GetBV
    GetBV --> CheckBV
    CheckBV -->|No| ShowPopup
    CheckBV -->|Yes| CallStart
    CallStop --> UpdateButton
    CallStart --> UpdateButton
```

**Sources:** [plugin/__init__.py:226-248]()

The button handler attempts to acquire the active `BinaryView` from the UI context when starting the server. If no `BinaryView` is available, it displays a focused popup warning instead of attempting to start.

**Sources:** [plugin/__init__.py:232-246]()

### Status Indicator Lifecycle

The status indicator is created through a multi-stage initialization process to handle Binary Ninja's asynchronous UI loading:

1. **Immediate creation attempt** at plugin load
2. **Periodic watcher timer** (`_indicator_timer`) that retries creation every 500ms until successful
3. **Scheduled retries** at 200ms, 500ms, 1000ms, 1500ms, and 2000ms after startup

This ensures the indicator appears as soon as the UI is ready, even if Binary Ninja's UI context initializes late.

**Sources:** [plugin/__init__.py:292-360]()

---

## Auto-Start Behavior

The plugin automatically starts the server when a binary is opened, reducing manual interaction. However, this behavior is suppressed under certain conditions to respect user intent.

### Auto-Start Triggers

The server auto-starts in response to these events:

| Event Source | Trigger Condition | Implementation |
|--------------|-------------------|----------------|
| `OnViewChange` | User switches to a different binary view | UI notification callback |
| `OnAfterOpenFile` | User opens a new binary file | UI notification callback |
| `BinaryView.initial_analysis_completion` | Binary analysis completes | Global BinaryView event |
| `BinaryView.finalized` | BinaryView is fully initialized | Global BinaryView event |
| Plugin load with open binary | Binary is already open when plugin loads | Immediate attempt at startup |

**Auto-Start Decision Logic:**

```mermaid
flowchart TD
    Trigger["Auto-start triggered"]
    CheckFlag{"_mcp_user_stopped == True?"}
    Suppressed["Log: 'autostart suppressed'<br/>Do nothing"]
    CheckBV{"Valid BinaryView?"}
    Skip["Skip auto-start"]
    StartServer["plugin.start_server(bv)"]
    
    Trigger --> CheckFlag
    CheckFlag -->|Yes| Suppressed
    CheckFlag -->|No| CheckBV
    CheckBV -->|No| Skip
    CheckBV -->|Yes| StartServer
```

**Sources:** [plugin/__init__.py:83-92]()

### User Stop Override

The global flag `_mcp_user_stopped` tracks whether the user has manually stopped the server. When `True`, auto-start is suppressed for all subsequent binary operations until the user explicitly starts the server again. This flag is:

- Set to `True` when `stop_server` is called
- Reset to `False` when `start_server` is called

**Sources:** [plugin/__init__.py:8](), [plugin/__init__.py:44](), [plugin/__init__.py:65](), [plugin/__init__.py:86-88]()

### UI Event Integration

The plugin registers a `UIContextNotification` class that monitors Binary Ninja's UI events and coordinates auto-start:

```mermaid
graph TD
    UIContext["UIContext"]
    Notification["_MCPMaxUINotification"]
    OnViewChange["OnViewChange()"]
    OnAfterOpenFile["OnAfterOpenFile()"]
    OnBeforeCloseFile["OnBeforeCloseFile()"]
    OnContextOpen["OnContextOpen()"]
    
    RegisterBV["Register BinaryView"]
    AutoStart["_try_autostart_for_bv(bv)"]
    EnsureUI["Ensure status indicator"]
    UnregisterBV["Unregister BinaryView"]
    
    UIContext --> Notification
    Notification --> OnViewChange
    Notification --> OnAfterOpenFile
    Notification --> OnBeforeCloseFile
    Notification --> OnContextOpen
    
    OnViewChange --> RegisterBV
    OnViewChange --> EnsureUI
    OnViewChange --> AutoStart
    
    OnAfterOpenFile --> RegisterBV
    OnAfterOpenFile --> EnsureUI
    OnAfterOpenFile --> AutoStart
    
    OnBeforeCloseFile --> UnregisterBV
    OnContextOpen --> EnsureUI
```

**Sources:** [plugin/__init__.py:526-616]()

### Startup Retries

When Binary Ninja loads with an already-open binary (e.g., opening a `.bndb` file directly), the plugin schedules multiple retry attempts on the UI thread to catch the `BinaryView` after the UI is fully initialized:

**Sources:** [plugin/__init__.py:619-651]()

This retry mechanism uses `QTimer.singleShot` to schedule attempts at 200ms, 500ms, 1000ms, 1500ms, and 2000ms after plugin load.

---

## Verifying Server Status

### Checking if Running

The server status can be verified through multiple indicators:

| Method | Location | Details |
|--------|----------|---------|
| Status button | Binary Ninja status bar | Shows 🟢 when running, 🔴 when stopped |
| Binary Ninja log | Log window | Contains startup/shutdown messages |
| HTTP request | External tool | `curl http://localhost:9009/binaries` |
| Plugin state | Internal | `plugin.server.server` is not `None` |

### Default Configuration

The server uses these default settings (defined in `Config` class):

| Setting | Value | Purpose |
|---------|-------|---------|
| Host | `127.0.0.1` | Localhost-only binding for security |
| Port | `9009` | HTTP server listen port |
| Thread | Daemon | Background thread that exits with Binary Ninja |

**Sources:** [plugin/__init__.py:46-47]()

### Log Messages

Key log messages to look for:

```
[INFO] MCP server started successfully on http://127.0.0.1:9009
[INFO] MCP Max server already running; skip new start
[INFO] Binary Ninja MCP Max plugin stopped successfully
[ERROR] Failed to start MCP server: <error details>
```

**Sources:** [plugin/__init__.py:45-48](), [plugin/__init__.py:25](), [plugin/__init__.py:68](), [plugin/__init__.py:54]()

---

## Server Lifecycle Details

### Thread Model

The HTTP server runs in a daemon thread, allowing it to operate without blocking Binary Ninja's UI. The daemon thread automatically terminates when Binary Ninja exits.

**Server Start Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant BinaryNinjaMCP
    participant MCPServer
    participant BinaryOperations
    participant HTTPServer
    participant Thread
    
    User->>BinaryNinjaMCP: start_server(bv)
    BinaryNinjaMCP->>BinaryOperations: current_view = bv
    BinaryNinjaMCP->>BinaryOperations: register_view(bv)
    BinaryNinjaMCP->>MCPServer: start()
    MCPServer->>HTTPServer: Create server instance
    MCPServer->>Thread: Start daemon thread
    Thread->>HTTPServer: serve_forever()
    MCPServer-->>BinaryNinjaMCP: Started
    BinaryNinjaMCP->>User: Update UI indicator
```

**Sources:** [plugin/__init__.py:16-55]()

### State Management

The plugin maintains several state variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `_mcp_user_stopped` | `bool` | Tracks manual stop to suppress auto-start |
| `plugin.server` | `MCPServer` | Server instance reference |
| `plugin.server.server` | `HTTPServer` | Underlying HTTP server (None when stopped) |
| `plugin.server.binary_ops.current_view` | `BinaryView` | Active binary target |
| `_status_button` | `QPushButton` | Status bar UI widget |

**Sources:** [plugin/__init__.py:8](), [plugin/__init__.py:11-14](), [plugin/__init__.py:134]()

### BinaryView Monitoring

A separate `QTimer` (`_bv_monitor_timer`) runs every 1000ms to discover and register newly opened binaries from the UI layer, ensuring the multi-binary management system stays synchronized with Binary Ninja's state:

```mermaid
flowchart TD
    Timer["_bv_monitor_timer<br/>(1000ms interval)"]
    Discover["Discover all open BVs<br/>from UI contexts"]
    Register["Register discovered BVs"]
    Prune["Prune closed BVs<br/>(via weakrefs)"]
    CheckCurrent{"current_view is None?"}
    Adopt["Adopt UI-active BV<br/>as current_view"]
    Continue["Continue monitoring"]
    
    Timer --> Discover
    Discover --> Register
    Register --> Prune
    Prune --> CheckCurrent
    CheckCurrent -->|Yes| Adopt
    CheckCurrent -->|No| Continue
    Adopt --> Continue
    Continue --> Timer
```

**Sources:** [plugin/__init__.py:363-522]()

This monitoring ensures that:
1. Newly opened binaries are automatically registered for the `/binaries` endpoint
2. Closed binaries are removed from the registry
3. The `current_view` is set to an open binary if it becomes `None`

### Duplicate Start Protection

The `start_server` method includes protection against duplicate starts. If the server is already running when start is called, it:
1. Logs that the server is already running
2. Ensures the `current_view` is set if it was somehow cleared
3. Attempts to register the provided `BinaryView` if not already registered
4. Shows a popup message
5. Returns without creating a new server instance

**Sources:** [plugin/__init__.py:24-36]()

---

## Troubleshooting

### Server Won't Start

If the server fails to start:

1. **Check for active BinaryView**: Ensure a binary file is open in Binary Ninja
2. **Check logs**: Look for error messages in the Binary Ninja log window
3. **Port conflict**: Verify port 9009 is not already in use by another process
4. **Check status button**: If it shows 🟢, the server is already running

### Auto-Start Not Working

If auto-start doesn't trigger:

1. **Check `_mcp_user_stopped` flag**: If you previously stopped the server manually, auto-start is suppressed until you manually start it again
2. **Verify UI notifications**: Ensure the UI notification registration succeeded (check logs for "MCP Max UI notifications installed")
3. **Check BinaryView availability**: Auto-start requires a valid `BinaryView` object

### Status Indicator Missing

If the status button doesn't appear:

1. **Wait for UI initialization**: The indicator creation includes retry logic with delays up to 2 seconds
2. **Check UI availability**: Headless mode doesn't support UI indicators
3. **Check logs**: Look for "MCP Max UI notifications not installed" errors

**Sources:** [plugin/__init__.py:614-616]()

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the Binary Ninja MCP system architecture, explaining how the three-tier design separates concerns and enables LLM clients to interact with Binary Ninja's reverse engineering capabilities. It covers the internal structure of each component, their interactions, and key design patterns including multi-binary management, threading models, and plugin lifecycle.

For detailed API specifications, see [HTTP API Reference](#5) and [MCP Bridge Reference](#4). For installation and setup details, see [Installation and Setup](#2).

---

## System Overview

The Binary Ninja MCP system implements a three-tier architecture that cleanly separates client protocol handling, HTTP transport, and Binary Ninja API interaction. This design allows multiple MCP clients to access a single Binary Ninja instance without requiring client-specific implementations.

```mermaid
graph TB
    subgraph Tier1["Tier 1: MCP Protocol Layer"]
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tools["64 @mcp.tool() Functions<br/>decompile_function<br/>get_il<br/>list_strings<br/>etc."]
        Bridge --> Tools
    end
    
    subgraph Tier2["Tier 2: HTTP Server Layer"]
        MCPServer["MCPServer<br/>HTTPServer wrapper"]
        MCPRequestHandler["MCPRequestHandler<br/>BaseHTTPRequestHandler"]
        Endpoints["BinaryNinjaEndpoints<br/>API facade"]
        
        MCPServer --> MCPRequestHandler
        MCPRequestHandler --> Endpoints
    end
    
    subgraph Tier3["Tier 3: Binary Operations Layer"]
        BinaryOps["BinaryOperations<br/>Core analysis logic"]
        ViewMgmt["Multi-binary tracking<br/>_views_by_id<br/>_id_by_filename"]
        BN_API["Binary Ninja API<br/>binaryninja module"]
        
        BinaryOps --> ViewMgmt
        BinaryOps --> BN_API
    end
    
    subgraph Plugin["Binary Ninja Plugin"]
        PluginInit["BinaryNinjaMCP<br/>__init__.py"]
        UINotif["UIContextNotification<br/>View/file events"]
        StatusBtn["Status QPushButton<br/>Green/Red indicator"]
        
        PluginInit --> MCPServer
        PluginInit --> UINotif
        PluginInit --> StatusBtn
    end
    
    Tools -->|"HTTP GET/POST<br/>localhost:9009"| MCPRequestHandler
    Endpoints --> BinaryOps
    MCPServer -.->|"Set binary_ops"| MCPRequestHandler
    BN_API -->|"BinaryView<br/>Functions<br/>Types"| Plugin
    
    Client["MCP Client<br/>Cline/Claude/etc."] -->|"JSON-RPC<br/>stdin/stdout"| Bridge
```

**Sources:** [README.md:1-215](), [bridge/binja_mcp_bridge.py:1-810](), [plugin/server/http_server.py:1-2112](), [plugin/core/binary_operations.py:1-300]()

---

## Component Layers

### Tier 1: MCP Bridge Layer

The MCP bridge (`binja_mcp_bridge.py`) uses the FastMCP framework to expose 64 tools as MCP protocol endpoints. Each tool is decorated with `@mcp.tool()` and translates high-level operations into HTTP requests to the Binary Ninja plugin server.

**Key Components:**
- `FastMCP("binja-mcp")` - MCP server instance at [bridge/binja_mcp_bridge.py:17]()
- `safe_get()` / `get_json()` / `get_text()` - HTTP client helpers at [bridge/binja_mcp_bridge.py:30-117]()
- Tool functions like `decompile_function()`, `get_il()`, `list_binaries()` at [bridge/binja_mcp_bridge.py:138-800]()
- `binja_server_url = "http://localhost:9009"` - hardcoded endpoint at [bridge/binja_mcp_bridge.py:16]()

The bridge runs as a subprocess spawned by MCP clients, communicating via JSON-RPC over stdin/stdout. For detailed tool documentation, see [MCP Bridge Reference](#4).

**Sources:** [bridge/binja_mcp_bridge.py:1-810](), [README.md:20-26]()

### Tier 2: HTTP Server Layer

The HTTP server layer provides a REST-like API for binary analysis operations. It consists of two main classes in `http_server.py`:

**`MCPServer` Class** [plugin/server/http_server.py:2066-2112]()
- Wraps Python's `HTTPServer` with lifecycle management
- Initializes `BinaryOperations` instance at [plugin/server/http_server.py:2080]()
- Runs in daemon thread via `start()` method at [plugin/server/http_server.py:2082-2099]()
- Binds to `localhost:9009` by default

**`MCPRequestHandler` Class** [plugin/server/http_server.py:14-2064]()
- Extends `BaseHTTPRequestHandler` to route HTTP requests
- Accesses `BinaryOperations` via class variable `binary_ops` at [plugin/server/http_server.py:15]()
- Implements `do_GET()` at [plugin/server/http_server.py:223-1631]() for read operations
- Implements `do_POST()` at [plugin/server/http_server.py:1685-2063]() for write operations
- Routes to `BinaryNinjaEndpoints` for structured API calls at [plugin/server/http_server.py:21-27]()

Example endpoint routing:
```python
# From http_server.py:663-674
elif path == "/decompile":
    function_name = params.get("name") or params.get("functionName")
    if not function_name:
        self._send_json_response({"error": "Missing function name"}, 400)
        return
    self._handle_decompile(function_name)
```

For complete endpoint documentation, see [HTTP API Reference](#5).

**Sources:** [plugin/server/http_server.py:14-2112]()

### Tier 3: Binary Operations Layer

The `BinaryOperations` class encapsulates all direct interaction with the Binary Ninja API, managing analysis state and providing a clean interface for the HTTP layer.

**Core Responsibilities:**
- **Multi-binary tracking** via `_views_by_id` dict and `_id_by_filename` mapping at [plugin/core/binary_operations.py:16-21]()
- **Function analysis** including decompilation, IL retrieval, and disassembly at [plugin/core/binary_operations.py:670-1900]()
- **Type system operations** including type listing, searching, and cross-reference queries at [plugin/core/binary_operations.py:1173-1565]()
- **Data inspection** with size inference heuristics at [plugin/core/binary_operations.py:970-1172]()
- **Symbol management** for renaming functions and data variables at [plugin/core/binary_operations.py:559-809]()

**Multi-Binary Management:**

```mermaid
graph LR
    subgraph "BinaryOperations State"
        current["_current_view<br/>Optional[BinaryView]"]
        views["_views_by_id<br/>dict[str, weakref]"]
        filenames["_id_by_filename<br/>dict[str, str]"]
        next_id["_next_view_id<br/>int counter"]
    end
    
    subgraph "Public API"
        register["register_view(bv)<br/>returns view_id"]
        unregister["unregister_by_filename(fn)<br/>returns count"]
        list_bins["list_open_binaries()<br/>returns list[dict]"]
        select["select_view(ident)<br/>returns dict"]
    end
    
    register -->|"Assign ID"| next_id
    register -->|"Store weakref"| views
    register -->|"Map filename"| filenames
    select -->|"Update"| current
    
    prune["_prune_views()<br/>Remove dead weakrefs"]
    prune -.->|"Cleanup"| views
    prune -.->|"Rebuild"| filenames
```

The use of `weakref.ref()` at [plugin/core/binary_operations.py:18]() allows closed binaries to be automatically garbage collected without explicit cleanup.

For detailed operation documentation, see [Binary Operations Layer](#3.4).

**Sources:** [plugin/core/binary_operations.py:1-1900]()

---

## Plugin Architecture

The Binary Ninja plugin integrates the HTTP server with Binary Ninja's event system and UI, managing server lifecycle and tracking open binaries.

```mermaid
graph TB
    subgraph "Plugin Entry Point"
        PluginJSON["plugin.json<br/>Metadata"]
        InitPy["__init__.py<br/>BinaryNinjaMCP class"]
    end
    
    subgraph "Server Management"
        Config["Config<br/>host=localhost<br/>port=9009"]
        Server["MCPServer instance<br/>self.server"]
        BinOps["BinaryOperations<br/>server.binary_ops"]
    end
    
    subgraph "UI Integration"
        StatusBtn["QPushButton<br/>self.status_button"]
        StatusTimer["QTimer(500ms)<br/>Update indicator"]
        BVTimer["QTimer(1000ms)<br/>Discover new BVs"]
        UINotif["UIContextNotification<br/>File open/close events"]
    end
    
    subgraph "Plugin Commands"
        StartCmd["Start MCP Server<br/>PluginCommand"]
        StopCmd["Stop MCP Server<br/>PluginCommand"]
    end
    
    PluginJSON -->|"Loads"| InitPy
    InitPy -->|"Create"| Config
    InitPy -->|"Create"| Server
    InitPy -->|"Create"| StatusBtn
    InitPy -->|"Start"| StatusTimer
    InitPy -->|"Start"| BVTimer
    InitPy -->|"Register"| UINotif
    
    Server --> BinOps
    StartCmd -->|"Call"| Server
    StopCmd -->|"Call"| Server
    
    StatusTimer -.->|"Update"| StatusBtn
    BVTimer -.->|"Scan"| BinOps
    UINotif -.->|"register_view"| BinOps
```

**Key Integration Points:**

1. **Server Lifecycle** at [plugin/__init__.py:75-125]():
   - Auto-start on plugin load (configurable)
   - Manual start/stop via Plugin menu commands
   - Status persistence across Binary Ninja sessions

2. **Binary View Tracking** at [plugin/__init__.py:127-180]():
   - `UIContextNotification` callbacks monitor file operations
   - `OnAfterOpenFile()` registers new `BinaryView` instances
   - `OnBeforeCloseFile()` unregisters by filename
   - Timer-based discovery catches UI-opened files

3. **Visual Feedback** at [plugin/__init__.py:181-220]():
   - Status button shows 🟢 (running) or 🔴 (stopped)
   - Positioned at bottom-left of Binary Ninja UI
   - Click to toggle server state

**Sources:** [plugin/__init__.py:1-220]() (file not provided but referenced in diagrams)

---

## Request Processing Flow

A typical request flows through all three tiers, with each layer adding value through protocol translation, routing, or Binary Ninja API interaction.

```mermaid
sequenceDiagram
    participant Client as MCP Client<br/>(Cline)
    participant Bridge as binja_mcp_bridge.py<br/>decompile_function()
    participant HTTP as MCPRequestHandler<br/>do_GET()
    participant Endpoints as BinaryNinjaEndpoints<br/>decompile_function()
    participant BinOps as BinaryOperations<br/>decompile_function()
    participant BN as Binary Ninja API<br/>Function.hlil
    
    Client->>Bridge: Call tool: decompile_function("main")
    Note over Bridge: @mcp.tool() decorator
    Bridge->>Bridge: Construct URL:<br/>GET /decompile?name=main
    Bridge->>HTTP: HTTP GET to localhost:9009
    
    HTTP->>HTTP: Parse query params:<br/>{"name": "main"}
    HTTP->>HTTP: Check binary loaded
    HTTP->>Endpoints: self.endpoints.decompile_function("main")
    
    Note over Endpoints: Parameter validation
    Endpoints->>BinOps: get_function_by_name_or_address("main")
    BinOps->>BN: Search functions by name
    BN-->>BinOps: Function object
    
    BinOps->>BN: func.hlil.instructions
    BN-->>BinOps: HLIL instruction list
    BinOps->>BinOps: Format with addresses:<br/>"00401000  if (rax == 0)"
    BinOps-->>Endpoints: Formatted decompilation string
    
    Endpoints-->>HTTP: Return decompilation
    HTTP->>HTTP: _send_json_response():<br/>{"decompiled": "..."}
    HTTP-->>Bridge: HTTP 200 + JSON body
    
    Bridge->>Bridge: Parse response.json()
    Bridge-->>Client: Return decompilation string
```

**Processing Steps:**

1. **MCP Tool Invocation** [bridge/binja_mcp_bridge.py:304-316]()
   - Client sends JSON-RPC request via stdin
   - FastMCP routes to decorated tool function
   - Tool constructs HTTP request with query parameters

2. **HTTP Request Handling** [plugin/server/http_server.py:663-674]()
   - `do_GET()` parses path and query string
   - Checks if binary is loaded via `_check_binary_loaded()` at [plugin/server/http_server.py:216-221]()
   - Routes to appropriate endpoint handler

3. **API Layer Processing** (implied via `BinaryNinjaEndpoints`)
   - Validates parameters and handles errors
   - Delegates to `BinaryOperations` methods
   - Formats responses consistently

4. **Binary Operations Execution** [plugin/core/binary_operations.py:670-728]()
   - Resolves function by name or address using `get_function_by_name_or_address()` at [plugin/core/binary_operations.py:301-350]()
   - Accesses Binary Ninja API: `func.hlil.instructions`
   - Formats output with address prefixes per line

5. **Response Propagation**
   - JSON serialization at [plugin/server/http_server.py:47-69]()
   - HTTP response with `Content-Type: application/json`
   - Bridge returns to client as MCP tool result

For detailed request flow analysis, see [Request Flow](#3.5).

**Sources:** [bridge/binja_mcp_bridge.py:304-316](), [plugin/server/http_server.py:223-1631](), [plugin/core/binary_operations.py:670-728]()

---

## Threading and Lifecycle

The system uses a daemon thread model to keep the HTTP server responsive without blocking Binary Ninja's UI thread.

```mermaid
graph TB
    subgraph "Main Thread (Binary Ninja UI)"
        BN_UI["Binary Ninja UI<br/>Qt Event Loop"]
        Plugin["BinaryNinjaMCP<br/>Plugin instance"]
        UIEvents["UIContextNotification<br/>File open/close"]
        Timers["QTimer callbacks<br/>Status update<br/>BV discovery"]
    end
    
    subgraph "Daemon Thread"
        HTTPThread["Server Thread<br/>thread.daemon = True"]
        HTTPServer["HTTPServer.serve_forever()<br/>Accept connections"]
        RequestHandler["MCPRequestHandler<br/>Handle each request"]
    end
    
    subgraph "Client Processes"
        MCP1["MCP Client 1<br/>Cline"]
        MCP2["MCP Client 2<br/>Claude Desktop"]
        Bridge1["Bridge subprocess 1"]
        Bridge2["Bridge subprocess 2"]
    end
    
    BN_UI --> Plugin
    Plugin -->|"start()"| HTTPThread
    HTTPThread --> HTTPServer
    HTTPServer -->|"New connection"| RequestHandler
    
    Plugin --> UIEvents
    Plugin --> Timers
    UIEvents -.->|"register_view"| RequestHandler
    
    MCP1 --> Bridge1
    MCP2 --> Bridge2
    Bridge1 -->|"HTTP request"| HTTPServer
    Bridge2 -->|"HTTP request"| HTTPServer
    
    RequestHandler -.->|"Shared access"| BinaryOps["BinaryOperations<br/>current_view"]
```

**Threading Details:**

1. **Server Start** [plugin/server/http_server.py:2082-2099]()
   ```python
   self.thread = threading.Thread(target=self.server.serve_forever)
   self.thread.daemon = True
   self.thread.start()
   ```
   - Daemon threads exit when main thread exits
   - Prevents server from blocking Binary Ninja shutdown

2. **Request Handling** [plugin/server/http_server.py:14-2064]()
   - Each HTTP request runs in `serve_forever()` loop
   - `BaseHTTPRequestHandler` spawns no additional threads
   - Operations are serialized per request

3. **Shared State Access**
   - `BinaryOperations.current_view` accessed from daemon thread at [plugin/core/binary_operations.py:22-36]()
   - Binary Ninja API is thread-safe for read operations
   - Write operations (rename, comment) may require main thread

4. **UI Updates** (from main thread)
   - QTimer callbacks at 500ms (status) and 1000ms (BV discovery)
   - `UIContextNotification` fires on main thread
   - All Qt operations remain on main thread

**Sources:** [plugin/server/http_server.py:2082-2099](), [plugin/core/binary_operations.py:22-36]()

---

## Multi-Binary Management

The system supports analyzing multiple open binaries simultaneously, with automatic tracking and cleanup.

```mermaid
graph TB
    subgraph "Registration Flow"
        OpenFile["User opens binary in BN"]
        UICallback["UIContextNotification<br/>OnAfterOpenFile"]
        RegisterView["BinaryOperations.register_view(bv)"]
        AssignID["Assign view_id<br/>Increment _next_view_id"]
        StoreWeakref["Store weakref.ref(bv)<br/>in _views_by_id"]
        MapFilename["Map filename to id<br/>in _id_by_filename"]
    end
    
    subgraph "Selection Flow"
        ListBins["list_binaries() tool"]
        ClientSelects["Client calls select_binary(id)"]
        SelectView["BinaryOperations.select_view(ident)"]
        UpdateCurrent["Set _current_view = bv"]
    end
    
    subgraph "Cleanup Flow"
        CloseFile["User closes binary"]
        UICloseCallback["OnBeforeCloseFile"]
        Unregister["unregister_by_filename(fn)"]
        Prune["_prune_views()<br/>Remove dead weakrefs"]
        AutoGC["weakref() allows GC<br/>Closed views auto-pruned"]
    end
    
    OpenFile --> UICallback
    UICallback --> RegisterView
    RegisterView --> AssignID
    AssignID --> StoreWeakref
    StoreWeakref --> MapFilename
    
    ListBins --> ClientSelects
    ClientSelects --> SelectView
    SelectView --> UpdateCurrent
    
    CloseFile --> UICloseCallback
    UICloseCallback --> Unregister
    Unregister --> Prune
    Prune --> AutoGC
```

**Implementation Details:**

1. **View Registration** [plugin/core/binary_operations.py:112-146]()
   - Each `BinaryView` assigned unique string ID (incremental)
   - Stored as `weakref.ref(bv)` to allow garbage collection
   - Filename mapped to ID for lookup by path

2. **View Selection** [plugin/core/binary_operations.py:226-299]()
   ```python
   def select_view(self, ident: str) -> dict[str, str] | None:
       # Try: numeric ID, 1-based ordinal, filename, basename
       # Set self._current_view on success
   ```
   - Supports selection by ID, ordinal (from list), or filename
   - Updates `_current_view` for subsequent operations
   - Returns selection info on success

3. **Automatic Cleanup** [plugin/core/binary_operations.py:83-110]()
   - `_prune_views()` called before operations
   - Dead `weakref` entries automatically removed
   - Filename map rebuilt from alive views
   - `current_view` cleared if no longer alive

4. **Client Workflow**:
   ```
   1. Call list_binaries() → see all open files with IDs
   2. Call select_binary("2") → activate second binary
   3. Call decompile_function("main") → operates on selected binary
   4. Call select_binary("myfile.exe") → switch by filename
   ```

**Sources:** [plugin/core/binary_operations.py:83-299](), [bridge/binja_mcp_bridge.py:546-596]()

---

## Error Handling Strategy

The system implements consistent error handling across all three tiers:

**Bridge Layer:**
- All HTTP client helpers return structured errors at [bridge/binja_mcp_bridge.py:30-136]()
- `get_json()` returns `{"error": "..."}` dict on failure
- `safe_get()` returns list with error string
- Never throws exceptions to MCP clients

**HTTP Layer:**
- `_check_binary_loaded()` validates state before operations at [plugin/server/http_server.py:216-221]()
- `_send_json_response()` with appropriate status codes (400, 404, 500)
- Broken pipe exceptions caught and logged at [plugin/server/http_server.py:40-69]()
- All exceptions result in JSON error responses

**Operations Layer:**
- Binary Ninja API exceptions caught and logged
- `None` return values indicate operation failure
- Heuristic operations (size inference) fail gracefully

**Sources:** [bridge/binja_mcp_bridge.py:30-136](), [plugin/server/http_server.py:216-221](), [plugin/core/binary_operations.py:1104-1172]()

---

# Page: Three-Tier Architecture

# Three-Tier Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page explains the three-tier architectural pattern used in Binary Ninja MCP, detailing the separation between LLM clients, the MCP bridge, and the Binary Ninja plugin. This separation enables multiple MCP clients to access Binary Ninja's analysis capabilities through a standardized protocol without requiring client-specific implementations.

For implementation details of each layer, see:
- MCP Bridge Layer: [3.2](#3.2)
- HTTP Server Layer: [3.3](#3.3)
- Binary Operations Layer: [3.4](#3.4)
- Complete request flow: [3.5](#3.5)

## Architectural Overview

The Binary Ninja MCP system employs a three-tier architecture that decouples LLM clients from Binary Ninja's internal APIs through two translation layers. This design allows any MCP-compatible client to perform reverse engineering operations without directly interfacing with Binary Ninja's plugin API.

### Architecture Diagram

```mermaid
graph TB
    subgraph Tier1["Tier 1: LLM Client Layer"]
        Cline["Cline"]
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Roo["Roo Code"]
        Windsurf["Windsurf"]
        LMStudio["LM Studio"]
    end
    
    subgraph Tier2["Tier 2: MCP Bridge Layer"]
        Bridge["binja_mcp_bridge.py"]
        FastMCP["FastMCP Server"]
        Tools["64 MCP Tools"]
        
        Bridge --> FastMCP
        FastMCP --> Tools
    end
    
    subgraph Tier3["Tier 3: Binary Ninja Plugin Layer"]
        HTTPServer["MCPServer"]
        HTTPHandler["MCPRequestHandler"]
        Endpoints["BinaryNinjaEndpoints"]
        BinOps["BinaryOperations"]
        BNAPI["Binary Ninja API"]
        
        HTTPServer --> HTTPHandler
        HTTPHandler --> Endpoints
        Endpoints --> BinOps
        BinOps --> BNAPI
    end
    
    Cline -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    Claude -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    Cursor -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    Roo -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    Windsurf -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    LMStudio -->|"MCP Protocol<br/>JSON-RPC over stdio"| Bridge
    
    Bridge -->|"HTTP Requests<br/>localhost:9009"| HTTPServer
```

**Sources:** [README.md:1-215](), [bridge/binja_mcp_bridge.py:1-810](), [plugin/server/http_server.py:1-2112]()

## Tier 1: LLM Client Layer

The top tier consists of MCP-compatible LLM clients that users interact with directly. These clients communicate with the bridge using the Model Context Protocol (MCP), a standardized JSON-RPC protocol over stdio.

### Supported Clients

| Client | Configuration File | Platform Support |
|--------|-------------------|------------------|
| Cline | `cline_mcp_settings.json` | Windows, macOS, Linux |
| Claude Desktop | `claude_desktop_config.json` | Windows, macOS, Linux |
| Cursor | `mcp.json` | Windows, macOS, Linux |
| Roo Code | `mcp_config.json` | Windows, macOS, Linux |
| Windsurf | `mcp_config.json` | Windows, macOS, Linux |
| Claude Code | Configuration varies | Windows, macOS, Linux |
| LM Studio | Configuration varies | Windows, macOS, Linux |

### Client Communication Protocol

Clients spawn the bridge process and communicate over stdio using MCP's JSON-RPC format:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Bridge as "binja_mcp_bridge.py"
    
    Client->>Bridge: Launch process with args
    Note over Client,Bridge: stdio connection established
    
    Client->>Bridge: JSON-RPC request<br/>{"method": "tools/call", "params": {...}}
    Bridge->>Bridge: Parse MCP function call
    Bridge-->>Client: JSON-RPC response<br/>{"result": {...}}
    
    Note over Client,Bridge: Connection remains open<br/>for subsequent calls
```

**Sources:** [README.md:36-90](), [bridge/binja_mcp_bridge.py:1-17]()

## Tier 2: MCP Bridge Layer

The bridge layer (`binja_mcp_bridge.py`) acts as a protocol translator between MCP clients and the Binary Ninja HTTP server. It implements 64 MCP tools using the FastMCP framework and translates function calls into HTTP requests.

### Bridge Architecture

```mermaid
graph LR
    subgraph Bridge["binja_mcp_bridge.py"]
        FastMCPInstance["mcp = FastMCP('binja-mcp')"]
        ToolDecorators["@mcp.tool() decorators"]
        HTTPHelpers["HTTP Helper Functions"]
        
        ToolDecorators --> FastMCPInstance
        HTTPHelpers --> ToolDecorators
    end
    
    subgraph HTTPHelpers["HTTP Helper Functions"]
        safe_get["safe_get()"]
        get_json["get_json()"]
        get_text["get_text()"]
        safe_post["safe_post()"]
    end
    
    subgraph Tools["MCP Tools (Examples)"]
        decompile["decompile_function()"]
        get_il["get_il()"]
        list_methods["list_methods()"]
        rename_func["rename_function()"]
    end
    
    Tools --> HTTPHelpers
```

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `FastMCP` instance | [bridge/binja_mcp_bridge.py:17]() | MCP server framework instance |
| `binja_server_url` | [bridge/binja_mcp_bridge.py:16]() | HTTP endpoint (`http://localhost:9009`) |
| `safe_get()` | [bridge/binja_mcp_bridge.py:30-54]() | HTTP GET request wrapper |
| `get_json()` | [bridge/binja_mcp_bridge.py:56-94]() | JSON response parser |
| `get_text()` | [bridge/binja_mcp_bridge.py:96-117]() | Text response handler |
| `safe_post()` | [bridge/binja_mcp_bridge.py:119-136]() | HTTP POST request wrapper |

### Tool Categories

The bridge exposes 64 tools organized into seven functional categories:

```mermaid
graph TD
    Bridge["MCP Bridge<br/>64 Total Tools"]
    
    CodeAnalysis["Code Analysis Tools<br/>decompile_function<br/>get_il<br/>fetch_disassembly<br/>list_methods"]
    
    TypeSystem["Type System Tools<br/>define_types<br/>declare_c_type<br/>list_local_types<br/>search_types"]
    
    Naming["Naming Operations<br/>rename_function<br/>rename_data<br/>rename_single_variable<br/>rename_multi_variables"]
    
    BinaryStructure["Binary Structure<br/>list_segments<br/>list_sections<br/>list_imports<br/>list_exports"]
    
    CrossRef["Cross-References<br/>get_xrefs_to<br/>get_xrefs_to_field<br/>get_xrefs_to_struct<br/>get_xrefs_to_type"]
    
    DataInspection["Data Inspection<br/>hexdump_address<br/>hexdump_data<br/>get_data_decl<br/>list_strings"]
    
    BinaryMgmt["Binary Management<br/>list_binaries<br/>select_binary<br/>get_binary_status"]
    
    Bridge --> CodeAnalysis
    Bridge --> TypeSystem
    Bridge --> Naming
    Bridge --> BinaryStructure
    Bridge --> CrossRef
    Bridge --> DataInspection
    Bridge --> BinaryMgmt
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800](), [README.md:126-181]()

### Example Tool Implementation

Tool implementations follow a consistent pattern:

```mermaid
sequenceDiagram
    participant MCP as "FastMCP Framework"
    participant Tool as "@mcp.tool()<br/>decompile_function()"
    participant Helper as "get_json()"
    participant HTTP as "HTTP Server"
    
    MCP->>Tool: Call with name parameter
    Tool->>Helper: get_json('decompile', {'name': name})
    Helper->>HTTP: GET /decompile?name=main
    HTTP-->>Helper: JSON response
    Helper-->>Tool: Parsed data
    Tool->>Tool: Format response
    Tool-->>MCP: Return string result
```

**Sources:** [bridge/binja_mcp_bridge.py:303-317]()

## Tier 3: Binary Ninja Plugin Layer

The plugin layer runs inside Binary Ninja's process and provides the actual reverse engineering capabilities. It consists of four sub-layers:

### Plugin Layer Architecture

```mermaid
graph TB
    subgraph Plugin["Binary Ninja Plugin"]
        ServerClass["MCPServer class"]
        HandlerClass["MCPRequestHandler class"]
        EndpointsClass["BinaryNinjaEndpoints class"]
        BinOpsClass["BinaryOperations class"]
    end
    
    subgraph Components["Component Relationships"]
        MCPServerInit["MCPServer.__init__()"]
        MCPServerStart["MCPServer.start()"]
        HandlerDo["MCPRequestHandler.do_GET()<br/>MCPRequestHandler.do_POST()"]
        EndpointsMethods["BinaryNinjaEndpoints methods"]
        BinOpsMethods["BinaryOperations methods"]
    end
    
    ServerClass --> MCPServerInit
    MCPServerInit --> BinOpsClass
    MCPServerStart --> HandlerClass
    HandlerClass --> HandlerDo
    HandlerDo --> EndpointsClass
    EndpointsClass --> EndpointsMethods
    EndpointsMethods --> BinOpsMethods
    BinOpsMethods -->|"Direct API calls"| BN["Binary Ninja API<br/>binaryninja module"]
```

### Layer Responsibilities

| Layer | Class | File | Responsibility |
|-------|-------|------|----------------|
| HTTP Server | `MCPServer` | [plugin/server/http_server.py:2066-2112]() | Server lifecycle, threading |
| Request Handler | `MCPRequestHandler` | [plugin/server/http_server.py:14-2064]() | HTTP request routing, parameter parsing |
| API Endpoints | `BinaryNinjaEndpoints` | [plugin/api/endpoints.py]() | Request validation, response formatting |
| Core Operations | `BinaryOperations` | [plugin/core/binary_operations.py]() | Binary Ninja API interaction, multi-binary tracking |

### HTTP Server Implementation

The `MCPServer` class manages the HTTP server lifecycle:

```mermaid
graph LR
    Init["MCPServer.__init__()<br/>Create BinaryOperations"]
    Start["MCPServer.start()"]
    Thread["Daemon Thread<br/>HTTPServer.serve_forever()"]
    Handler["MCPRequestHandler<br/>with binary_ops reference"]
    Stop["MCPServer.stop()"]
    
    Init --> Start
    Start --> Thread
    Start --> Handler
    Thread --> Handler
    Handler -->|"Until stopped"| Handler
    Stop --> Thread
```

**Sources:** [plugin/server/http_server.py:2076-2112]()

### Request Handler Structure

The `MCPRequestHandler` implements endpoint routing:

```mermaid
graph TD
    Request["HTTP Request<br/>GET or POST"]
    
    ParsePath["Parse URL path"]
    ParseParams["Parse query/body parameters"]
    
    CheckBinary["_check_binary_loaded()"]
    
    RouteEndpoint{"Route to endpoint<br/>path matching"}
    
    StatusEndpoint["/status"]
    DecompileEndpoint["/decompile"]
    ILEndpoint["/il"]
    RenameEndpoint["/renameFunction"]
    OtherEndpoints["... (60+ more endpoints)"]
    
    Response["Send JSON/Text Response"]
    
    Request --> ParsePath
    ParsePath --> ParseParams
    ParseParams --> CheckBinary
    CheckBinary --> RouteEndpoint
    
    RouteEndpoint --> StatusEndpoint
    RouteEndpoint --> DecompileEndpoint
    RouteEndpoint --> ILEndpoint
    RouteEndpoint --> RenameEndpoint
    RouteEndpoint --> OtherEndpoints
    
    StatusEndpoint --> Response
    DecompileEndpoint --> Response
    ILEndpoint --> Response
    RenameEndpoint --> Response
    OtherEndpoints --> Response
```

**Sources:** [plugin/server/http_server.py:223-2063]()

## Inter-Tier Communication

Communication between tiers uses well-defined protocols and interfaces:

### Tier 1 ↔ Tier 2: MCP Protocol

```mermaid
sequenceDiagram
    participant Client as "Cline/Claude/etc"
    participant Bridge as "binja_mcp_bridge.py"
    
    Note over Client,Bridge: MCP JSON-RPC over stdio
    
    Client->>Bridge: {"jsonrpc": "2.0",<br/>"method": "tools/call",<br/>"params": {"name": "decompile_function",<br/>"arguments": {"name": "main"}}}
    
    Bridge->>Bridge: Parse params<br/>Call decompile_function("main")
    
    Bridge-->>Client: {"jsonrpc": "2.0",<br/>"result": "File: binary.exe\n\nint main() {...}"}
```

### Tier 2 ↔ Tier 3: HTTP Protocol

```mermaid
sequenceDiagram
    participant Bridge as "binja_mcp_bridge.py"
    participant Server as "MCPServer<br/>localhost:9009"
    
    Note over Bridge,Server: HTTP over localhost
    
    Bridge->>Server: GET /decompile?name=main
    
    Server->>Server: Route to handler<br/>Call binary_ops.decompile_function()
    
    Server-->>Bridge: HTTP 200 OK<br/>{"decompiled": "int main() {...}",<br/>"function": {...}}
```

**Sources:** [bridge/binja_mcp_bridge.py:16-136](), [plugin/server/http_server.py:223-246]()

### Protocol Translation Example

This diagram shows how a single user request flows through all protocol layers:

```mermaid
sequenceDiagram
    participant User as "User/LLM"
    participant Client as "Cline"
    participant Bridge as "decompile_function()"
    participant HTTP as "GET /decompile"
    participant Handler as "do_GET()"
    participant BinOps as "decompile_function()"
    participant BNAPI as "function.hlil"
    
    User->>Client: "Decompile main"
    Client->>Bridge: MCP call<br/>decompile_function("main")
    Bridge->>HTTP: http://localhost:9009/decompile?name=main
    HTTP->>Handler: Route request
    Handler->>Handler: Parse params<br/>name="main"
    Handler->>BinOps: decompile_function("main")
    BinOps->>BinOps: get_function_by_name_or_address("main")
    BinOps->>BNAPI: function.hlil
    BNAPI-->>BinOps: HLIL instructions
    BinOps->>BinOps: Format as text
    BinOps-->>Handler: Decompiled code string
    Handler-->>HTTP: JSON {"decompiled": "..."}
    HTTP-->>Bridge: HTTP 200 + JSON body
    Bridge->>Bridge: Extract "decompiled" field
    Bridge-->>Client: MCP response with text
    Client-->>User: Display formatted code
```

**Sources:** [bridge/binja_mcp_bridge.py:303-317](), [plugin/server/http_server.py:663-683]()

## Architectural Benefits

### Separation of Concerns

| Tier | Concerns |
|------|----------|
| **Tier 1** | User interaction, LLM integration, prompt processing |
| **Tier 2** | MCP protocol handling, HTTP request formation, error translation |
| **Tier 3** | Binary analysis, Binary Ninja API usage, multi-binary management |

### Extensibility

The three-tier design enables independent extension at each layer:

```mermaid
graph TB
    AddClient["Add New MCP Client"]
    AddTool["Add New MCP Tool"]
    AddEndpoint["Add New HTTP Endpoint"]
    AddOperation["Add New Binary Operation"]
    
    Tier1["Tier 1<br/>LLM Clients"]
    Tier2["Tier 2<br/>MCP Bridge"]
    Tier3["Tier 3<br/>Plugin"]
    
    AddClient -.->|"No changes required"| Tier2
    AddClient -.->|"No changes required"| Tier3
    
    AddTool -->|"Modify bridge only"| Tier2
    AddTool -.->|"May add endpoint"| Tier3
    
    AddEndpoint -->|"Modify handler only"| Tier3
    AddEndpoint -.->|"No bridge changes"| Tier2
    
    AddOperation -->|"Modify BinaryOperations"| Tier3
    AddOperation -.->|"Existing endpoints work"| Tier3
```

### Protocol Isolation

Each tier speaks its native protocol without awareness of other layers:

| Tier | Input Protocol | Output Protocol | Isolation Benefit |
|------|---------------|-----------------|-------------------|
| **Tier 1** | User natural language | MCP JSON-RPC | Clients don't know about HTTP or Binary Ninja |
| **Tier 2** | MCP JSON-RPC | HTTP/JSON | Bridge doesn't know about Binary Ninja internals |
| **Tier 3** | HTTP/JSON | Binary Ninja API | Plugin doesn't know about MCP protocol |

**Sources:** [README.md:20-26](), [bridge/binja_mcp_bridge.py:1-17](), [plugin/server/http_server.py:2066-2112]()

## Port and Process Architecture

The system uses a single fixed port and multiple processes:

```mermaid
graph TB
    subgraph BNProcess["Binary Ninja Process<br/>(Main Application)"]
        Plugin["BinaryNinjaMCP Plugin"]
        HTTPServer["MCPServer<br/>localhost:9009"]
        BinOps["BinaryOperations"]
        
        Plugin --> HTTPServer
        HTTPServer --> BinOps
    end
    
    subgraph BridgeProcess1["Bridge Process 1<br/>(Spawned by Cline)"]
        Bridge1["binja_mcp_bridge.py"]
    end
    
    subgraph BridgeProcess2["Bridge Process 2<br/>(Spawned by Claude)"]
        Bridge2["binja_mcp_bridge.py"]
    end
    
    subgraph BridgeProcessN["Bridge Process N<br/>(Spawned by Cursor)"]
        BridgeN["binja_mcp_bridge.py"]
    end
    
    Bridge1 -->|"HTTP to :9009"| HTTPServer
    Bridge2 -->|"HTTP to :9009"| HTTPServer
    BridgeN -->|"HTTP to :9009"| HTTPServer
    
    Cline -->|stdio| Bridge1
    Claude -->|stdio| Bridge2
    Cursor -->|stdio| BridgeN
```

### Process Model

- **Single Binary Ninja process**: Runs the plugin and HTTP server on port 9009
- **Multiple bridge processes**: Each MCP client spawns its own bridge instance
- **Shared HTTP endpoint**: All bridges connect to the same HTTP server
- **Concurrent requests**: HTTP server handles requests from multiple clients simultaneously

**Sources:** [bridge/binja_mcp_bridge.py:16](), [plugin/server/http_server.py:2084-2099](), [README.md:75-88]()

## Configuration and Initialization

### Bridge Configuration

Each MCP client's configuration specifies how to launch the bridge:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python",
      "args": [
        "/path/to/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

### Plugin Initialization

The plugin initializes the HTTP server during Binary Ninja startup:

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja"
    participant Plugin as "__init__.py"
    participant Server as "MCPServer"
    participant BinOps as "BinaryOperations"
    
    BN->>Plugin: Load plugin
    Plugin->>Plugin: Create Config
    Plugin->>Server: MCPServer(config)
    Server->>BinOps: BinaryOperations(config)
    BinOps-->>Server: Instance
    Server-->>Plugin: Instance
    Plugin->>Server: server.start()
    Server->>Server: Create HTTPServer on :9009
    Server->>Server: Start daemon thread
    Server-->>Plugin: Server running
    Plugin-->>BN: Plugin loaded
    
    Note over BN,BinOps: Server ready for connections
```

**Sources:** [README.md:69-90](), [plugin/server/http_server.py:2076-2099]()

## Error Handling Across Tiers

Errors propagate through tiers with appropriate translation:

```mermaid
graph TB
    Error["Error in Binary Ninja API"]
    BinOps["BinaryOperations<br/>catches exception"]
    Handler["MCPRequestHandler<br/>wraps in HTTP error"]
    Bridge["Bridge get_json()<br/>parses error JSON"]
    Tool["MCP tool<br/>returns error string"]
    Client["Client<br/>displays to user"]
    
    Error --> BinOps
    BinOps -->|"Return None or raise"| Handler
    Handler -->|"HTTP 400/500 + JSON"| Bridge
    Bridge -->|"Extract 'error' field"| Tool
    Tool -->|"MCP response"| Client
```

### Error Flow Example

For a function that doesn't exist:

1. **Tier 3**: `BinaryOperations.get_function_by_name_or_address()` returns `None`
2. **Tier 3**: `MCPRequestHandler` returns HTTP 404 with `{"error": "Function not found", "requested_name": "fake_func"}`
3. **Tier 2**: `get_json()` parses the error JSON
4. **Tier 2**: Tool returns `"Error: Function not found"`
5. **Tier 1**: Client displays error to user/LLM

**Sources:** [plugin/server/http_server.py:1643-1683](), [bridge/binja_mcp_bridge.py:56-94]()

---

# Page: MCP Bridge Layer

# MCP Bridge Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



The MCP Bridge Layer translates Model Context Protocol (MCP) function calls into HTTP requests to the Binary Ninja plugin's HTTP server. This layer enables any MCP-compatible client to interact with Binary Ninja without requiring client-specific implementations.

For information about how the bridge fits into the overall architecture, see [Three-Tier Architecture](#3.1). For details about the HTTP endpoints that the bridge targets, see [HTTP Server Layer](#3.3) and [HTTP API Reference](#5).

## Purpose and Scope

The bridge serves as the middle tier in the system's three-tier architecture. It receives JSON-RPC requests from MCP clients over stdio, translates them into HTTP GET/POST requests to `localhost:9009`, and formats responses back to MCP protocol. The bridge is implemented as a standalone Python script that MCP clients launch as a subprocess.

**Key responsibilities:**
- Define and expose 64 MCP tools using the FastMCP framework
- Translate MCP function calls to HTTP requests
- Format HTTP responses for MCP clients
- Handle errors and timeouts consistently
- Provide LLM-friendly response formatting

**Sources:** [bridge/binja_mcp_bridge.py:1-17]()

## FastMCP Framework Integration

```mermaid
graph TB
    subgraph "binja_mcp_bridge.py Structure"
        ExceptHook["_bridge_excepthook()"]
        FastMCPImport["from mcp.server.fastmcp import FastMCP"]
        MCPInstance["mcp = FastMCP('binja-mcp')"]
        ServerURL["binja_server_url = 'http://localhost:9009'"]
        
        subgraph "Helper Functions"
            SafeGet["safe_get(endpoint, params, timeout)"]
            GetJSON["get_json(endpoint, params, timeout)"]
            GetText["get_text(endpoint, params, timeout)"]
            SafePost["safe_post(endpoint, data)"]
            ActiveFilename["_active_filename()"]
        end
        
        subgraph "Tool Definitions (64 total)"
            Tool1["@mcp.tool() list_methods()"]
            Tool2["@mcp.tool() decompile_function()"]
            Tool3["@mcp.tool() get_il()"]
            ToolN["@mcp.tool() ... 61 more"]
        end
        
        MainBlock["if __name__ == '__main__': mcp.run()"]
    end
    
    ExceptHook --> FastMCPImport
    FastMCPImport --> MCPInstance
    MCPInstance --> ServerURL
    ServerURL --> SafeGet
    ServerURL --> GetJSON
    ServerURL --> GetText
    ServerURL --> SafePost
    
    SafeGet --> Tool1
    GetJSON --> Tool2
    GetText --> Tool3
    SafePost --> ToolN
    
    Tool1 --> MainBlock
    Tool2 --> MainBlock
    Tool3 --> MainBlock
    ToolN --> MainBlock
```

The bridge uses the FastMCP library to implement the MCP server protocol. The `mcp` instance is created at module level [bridge/binja_mcp_bridge.py:17]() and tools are registered using the `@mcp.tool()` decorator. When the script runs, `mcp.run()` starts the stdio-based JSON-RPC server [bridge/binja_mcp_bridge.py:805]().

An early exception hook captures import errors [bridge/binja_mcp_bridge.py:6-10]() to ensure startup failures are logged to stderr, avoiding corruption of the MCP protocol's stdio communication.

**Sources:** [bridge/binja_mcp_bridge.py:1-17](), [bridge/binja_mcp_bridge.py:801-809]()

## HTTP Communication Helpers

The bridge provides four helper functions that wrap the `requests` library to communicate with the Binary Ninja HTTP server:

### safe_get()

```python
def safe_get(endpoint: str, params: dict = None, timeout: float | None = 5) -> list
```

Performs a GET request and returns the response as a list of text lines. Used for tools that return line-oriented output like function lists or disassembly.

[bridge/binja_mcp_bridge.py:30-53]()

### get_json()

```python
def get_json(endpoint: str, params: dict = None, timeout: float | None = 5)
```

Performs a GET request and returns parsed JSON. Handles both success and error responses:
- On 2xx: returns parsed JSON data
- On 4xx/5xx: attempts to parse JSON error response; if unparseable, returns `{"error": "Error <code>: <text>"}`
- On transport error: returns `{"error": "Request failed: <exception>"}`

This consistent error format ensures LLMs always receive structured error information.

[bridge/binja_mcp_bridge.py:56-93]()

### get_text()

```python
def get_text(endpoint: str, params: dict = None, timeout: float | None = 5) -> str
```

Performs a GET request and returns the raw text response. Used for endpoints returning formatted text like hexdumps.

[bridge/binja_mcp_bridge.py:96-116]()

### safe_post()

```python
def safe_post(endpoint: str, data: dict | str) -> str
```

Performs a POST request with form data or raw bytes. Used for mutation operations like renaming and commenting.

[bridge/binja_mcp_bridge.py:119-135]()

### Helper: _active_filename()

```python
def _active_filename() -> str
```

Queries the `/status` endpoint to retrieve the currently active binary filename. Used to prefix tool responses with context about which file is being analyzed.

[bridge/binja_mcp_bridge.py:19-27]()

**Sources:** [bridge/binja_mcp_bridge.py:19-135]()

## Tool Decoration Pattern

```mermaid
graph LR
    MCPClient["MCP Client"]
    Decorator["@mcp.tool() decorator"]
    ToolFunc["Tool Function e.g., decompile_function()"]
    Helper["Helper Function e.g., get_json()"]
    HTTPRequest["HTTP GET/POST"]
    BNServer["Binary Ninja Server :9009"]
    
    MCPClient -->|"JSON-RPC call"| Decorator
    Decorator -->|"invokes"| ToolFunc
    ToolFunc -->|"calls"| Helper
    Helper -->|"constructs"| HTTPRequest
    HTTPRequest -->|"sends to"| BNServer
    BNServer -->|"HTTP response"| Helper
    Helper -->|"formats"| ToolFunc
    ToolFunc -->|"returns"| Decorator
    Decorator -->|"JSON-RPC response"| MCPClient
```

Each tool follows a consistent pattern:

1. **Declaration:** Function decorated with `@mcp.tool()` [e.g., bridge/binja_mcp_bridge.py:138]()
2. **Documentation:** Docstring describing the tool's purpose (exposed to MCP clients)
3. **Parameter mapping:** Convert tool parameters to HTTP query parameters or POST data
4. **HTTP invocation:** Call appropriate helper function (safe_get, get_json, get_text, safe_post)
5. **Response formatting:** Transform HTTP response to LLM-friendly format
6. **Error handling:** Return descriptive error strings when operations fail

Example tool implementation:

```python
@mcp.tool()
def decompile_function(name: str) -> str:
    """
    Decompile a specific function by name and return the decompiled C code.
    """
    file_line = f"File: {_active_filename()}\n\n"
    data = get_json("decompile", {"name": name}, timeout=None)
    if not data:
        return file_line + "Error: no response"
    if "decompiled" in data:
        return file_line + data["decompiled"]
    if "error" in data:
        return file_line + f"Error: {data.get('error')}"
    return file_line + str(data)
```

[bridge/binja_mcp_bridge.py:303-316]()

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Tool Categories

The 64 MCP tools are organized into seven functional categories:

| Category | Tool Count | Example Tools | Purpose |
|----------|-----------|---------------|---------|
| **Code Analysis** | 10 | `decompile_function`, `get_il`, `fetch_disassembly`, `get_entry_points` | Retrieve decompiled code, IL representations, assembly |
| **Type System** | 9 | `define_types`, `declare_c_type`, `list_local_types`, `search_types`, `get_type_info` | Define, query, and manipulate type information |
| **Naming Operations** | 6 | `rename_function`, `rename_data`, `rename_single_variable`, `rename_multi_variables` | Rename functions, data labels, and local variables |
| **Binary Structure** | 8 | `list_methods`, `list_segments`, `list_imports`, `list_exports`, `list_classes` | Query binary metadata and structure |
| **Cross-References** | 7 | `get_xrefs_to`, `get_xrefs_to_type`, `get_xrefs_to_field`, `get_xrefs_to_enum` | Find references to addresses, types, fields |
| **Data Inspection** | 7 | `hexdump_address`, `hexdump_data`, `get_data_decl`, `list_strings`, `list_data_items` | Examine memory contents and data variables |
| **Binary Management** | 4 | `list_binaries`, `select_binary`, `get_binary_status` | Manage multiple open binaries |

Additional utility tools include `format_value`, `convert_number`, `set_comment`, `get_comment`, `set_function_comment`, `get_function_comment`, `delete_comment`, `delete_function_comment`, `function_at`, `make_function_at`, `list_platforms`.

**Sources:** [bridge/binja_mcp_bridge.py:138-800](), [README.md:129-180]()

## Code Analysis Tools

```mermaid
graph TB
    subgraph "Code Analysis Tools → HTTP Endpoints"
        T1["decompile_function(name)"]
        T2["get_il(name_or_address, view, ssa)"]
        T3["fetch_disassembly(name)"]
        T4["get_entry_points()"]
        T5["list_methods(offset, limit)"]
        T6["search_functions_by_name(query)"]
        
        E1["/decompile?name=X"]
        E2["/il?name=X&view=hlil&ssa=0"]
        E3["/assembly?name=X"]
        E4["/entryPoints"]
        E5["/methods?offset=N&limit=M"]
        E6["/searchFunctions?query=Q"]
        
        T1 -->|"GET"| E1
        T2 -->|"GET"| E2
        T3 -->|"GET"| E3
        T4 -->|"GET"| E4
        T5 -->|"GET"| E5
        T6 -->|"GET"| E6
    end
```

### decompile_function

Returns HLIL-like decompiled C code for a specified function. Prefixes output with the active filename for context. Supports timeout override for large functions.

[bridge/binja_mcp_bridge.py:303-316]()

### get_il

Retrieves IL representation in `hlil`, `mlil`, or `llil` views. Accepts function name or address. SSA form available for MLIL/LLIL. The `view` parameter maps directly to Binary Ninja's IL levels.

[bridge/binja_mcp_bridge.py:318-340]()

### fetch_disassembly

Returns assembly mnemonic instructions for a function. Uses the `/assembly` endpoint.

[bridge/binja_mcp_bridge.py:342-355]()

### get_entry_points

Lists entry points with addresses and names. Formats response as tab-separated values for easy LLM parsing.

[bridge/binja_mcp_bridge.py:147-160]()

**Sources:** [bridge/binja_mcp_bridge.py:138-160](), [bridge/binja_mcp_bridge.py:303-356](), [bridge/binja_mcp_bridge.py:525-534]()

## Type System Tools

```mermaid
graph TB
    subgraph "Type System Operations"
        Define["define_types(c_code)"]
        Declare["declare_c_type(c_declaration)"]
        ListTypes["list_local_types(offset, count)"]
        SearchTypes["search_types(query, offset, count)"]
        GetTypeInfo["get_type_info(type_name)"]
        GetUserDef["get_user_defined_type(type_name)"]
        SetProto["set_function_prototype(name_or_address, prototype)"]
        SetVarType["set_local_variable_type(function_addr, var_name, new_type)"]
        RetypeVar["retype_variable(function_name, var_name, type_str)"]
    end
    
    subgraph "HTTP Endpoints"
        EP1["/defineTypes?cCode=..."]
        EP2["/declareCType?declaration=..."]
        EP3["/localTypes?offset=N&limit=M"]
        EP4["/searchTypes?query=Q"]
        EP5["/getTypeInfo?name=..."]
        EP6["/getUserDefinedType?name=..."]
        EP7["/setFunctionPrototype"]
        EP8["/setLocalVariableType"]
        EP9["/retypeVariable"]
    end
    
    Define --> EP1
    Declare --> EP2
    ListTypes --> EP3
    SearchTypes --> EP4
    GetTypeInfo --> EP5
    GetUserDef --> EP6
    SetProto --> EP7
    SetVarType --> EP8
    RetypeVar --> EP9
```

### define_types

Accepts C code containing type definitions (structs, enums, typedefs). Parses and registers types in Binary Ninja's type database. Returns list of defined type names.

[bridge/binja_mcp_bridge.py:236-249]()

### declare_c_type

Creates or updates a single type from a C declaration. Returns count and names of declared types.

[bridge/binja_mcp_bridge.py:769-782]()

### list_local_types & search_types

Paginated listing and searching of types by name or declaration substring. Includes `include_libraries` flag to optionally include platform types.

[bridge/binja_mcp_bridge.py:462-474]()

### get_type_info

Resolves a type name and returns detailed JSON including declaration, kind (struct/enum/union/typedef), and members with offsets/types.

[bridge/binja_mcp_bridge.py:696-707]()

### Type Application Tools

- `set_function_prototype`: Apply function signature/prototype by name or address
- `set_local_variable_type`: Change type of local variable in function
- `retype_variable`: Alias for variable type changes

[bridge/binja_mcp_bridge.py:709-729](), [bridge/binja_mcp_bridge.py:784-799](), [bridge/binja_mcp_bridge.py:162-174]()

**Sources:** [bridge/binja_mcp_bridge.py:162-174](), [bridge/binja_mcp_bridge.py:236-249](), [bridge/binja_mcp_bridge.py:462-474](), [bridge/binja_mcp_bridge.py:696-729](), [bridge/binja_mcp_bridge.py:769-799]()

## Data Inspection Tools

```mermaid
graph TB
    subgraph "Data Inspection Tool → Endpoint Mapping"
        HexAddr["hexdump_address(address, length)"]
        HexData["hexdump_data(name_or_address, length)"]
        GetDataDecl["get_data_decl(name_or_address, length)"]
        ListStrings["list_strings(offset, count)"]
        ListAllStrings["list_all_strings(batch_size)"]
        FilterStrings["list_strings_filter(offset, count, filter)"]
        ListDataItems["list_data_items(offset, limit)"]
    end
    
    subgraph "HTTP Endpoints"
        EP1["/hexdump?address=X&length=N"]
        EP2["/hexdumpByName?name=X&length=N"]
        EP3["/getDataDecl?name=X&length=N"]
        EP4["/strings?offset=N&limit=M"]
        EP5["/strings pagination loop"]
        EP6["/strings/filter?offset=N&filter=Q"]
        EP7["/data?offset=N&limit=M"]
    end
    
    HexAddr --> EP1
    HexData --> EP2
    GetDataDecl --> EP3
    ListStrings --> EP4
    ListAllStrings --> EP5
    FilterStrings --> EP6
    ListDataItems --> EP7
```

### hexdump_address & hexdump_data

Return text hexdumps at specified addresses or data symbols. When `length < 0`, reads the exact defined size of the data variable if available. Supports BN auto-labels like `data_<hex>`, `byte_<hex>`, etc.

[bridge/binja_mcp_bridge.py:260-278]()

### get_data_decl

Provides both a C-like declaration and hexdump for data symbols. Returns JSON with fields: `address`, `name`, `size`, `type`, `decl`, `hexdump`. LLM-friendly format combining type information with raw data.

[bridge/binja_mcp_bridge.py:281-300]()

### String Tools

- `list_strings`: Paginated string listing
- `list_strings_filter`: Filtered string search by substring
- `list_all_strings`: Aggregates all strings across pages (no pagination limits)

The `list_all_strings` tool demonstrates pagination handling by repeatedly calling the `/strings` endpoint with increasing offsets until no more results are returned [bridge/binja_mcp_bridge.py:477-499]().

### list_data_items

Returns defined data variables with type information and value previews. Supports pagination.

[bridge/binja_mcp_bridge.py:517-522]()

**Sources:** [bridge/binja_mcp_bridge.py:260-300](), [bridge/binja_mcp_bridge.py:449-499](), [bridge/binja_mcp_bridge.py:517-522]()

## Cross-Reference Tools

The bridge provides seven specialized xref tools mapping to corresponding HTTP endpoints:

| Tool | Endpoint | Purpose |
|------|----------|---------|
| `get_xrefs_to(address)` | `/getXrefsTo` | All code and data references to address |
| `get_xrefs_to_type(type_name)` | `/getXrefsToType` | References to struct/type (globals, code refs, HLIL) |
| `get_xrefs_to_field(struct_name, field_name)` | `/getXrefsToField` | References to struct field/member |
| `get_xrefs_to_struct(struct_name)` | `/getXrefsToStruct` | Struct usages (members, globals, refs) |
| `get_xrefs_to_enum(enum_name)` | `/getXrefsToEnum` | Enum member constant matches |
| `get_xrefs_to_union(union_name)` | `/getXrefsToUnion` | Union usages (members, globals, refs) |

All xref tools use `safe_get()` to return line-oriented results suitable for LLM parsing.

[bridge/binja_mcp_bridge.py:628-670]()

**Sources:** [bridge/binja_mcp_bridge.py:628-670]()

## Multi-Binary Management

```mermaid
sequenceDiagram
    participant LLM as "LLM/User"
    participant Bridge as "MCP Bridge"
    participant Server as "HTTP Server :9009"
    participant BinOps as "BinaryOperations"
    
    LLM->>Bridge: list_binaries()
    Bridge->>Server: GET /binaries
    Server->>BinOps: get_open_binaries()
    BinOps-->>Server: JSON with binary list
    Server-->>Bridge: HTTP 200 + JSON
    Bridge-->>LLM: Formatted list with IDs, filenames, active flags
    
    LLM->>Bridge: select_binary("2")
    Bridge->>Server: GET /selectBinary?view=2
    Server->>BinOps: select_binary_view("2")
    BinOps-->>Server: Updated active binary
    Server-->>Bridge: HTTP 200 + selection details
    Bridge-->>LLM: "Selected 2: binary.exe"
    
    LLM->>Bridge: decompile_function("main")
    Note over Bridge,BinOps: Now operates on selected binary
    Bridge->>Server: GET /decompile?name=main
    Server->>BinOps: Uses current_view (binary #2)
```

### list_binaries

Returns detailed information about all open binaries including:
- Ordinal ID (1, 2, 3...)
- Internal view ID (memory address)
- Full path and basename
- Selectors (all valid selection strings)
- Active flag

Example output:
```
1. crackme.exe view=0x7f8a40001234 *active*
    path: /home/user/samples/crackme.exe
    selectors: 1, 0x7f8a40001234, /home/user/samples/crackme.exe, crackme.exe
2. keygen.dll view=0x7f8a40005678
    path: /home/user/samples/keygen.dll
    selectors: 2, 0x7f8a40005678, /home/user/samples/keygen.dll, keygen.dll
```

[bridge/binja_mcp_bridge.py:545-570]()

### select_binary

Switches the active binary for subsequent operations. Accepts ordinal ID, internal view ID, full path, or basename as the `view` parameter. Returns details of the newly selected binary.

[bridge/binja_mcp_bridge.py:572-596]()

### get_binary_status

Returns status information about the currently active binary (file type, analysis state, etc.).

[bridge/binja_mcp_bridge.py:537-542]()

**Sources:** [bridge/binja_mcp_bridge.py:537-596]()

## Error Handling Strategy

```mermaid
graph TD
    HTTPRequest["HTTP Request"]
    
    HTTPRequest --> TransportCheck{Transport Success?}
    TransportCheck -->|Exception| TransportError["Return error dict/string"]
    TransportCheck -->|Success| StatusCheck{HTTP Status}
    
    StatusCheck -->|2xx Success| ParseJSON{JSON Parseable?}
    StatusCheck -->|4xx/5xx Error| ParseError{JSON Error Parseable?}
    
    ParseJSON -->|Yes| ReturnData["Return parsed JSON/data"]
    ParseJSON -->|No| ReturnText["Return raw text or error string"]
    
    ParseError -->|Yes| EnhanceError["Add 'error' field if missing, return dict"]
    ParseError -->|No| SynthesizeError["Return {'error': 'Error CODE: text'}"]
    
    TransportError --> LLMResponse["LLM receives structured error"]
    EnhanceError --> LLMResponse
    SynthesizeError --> LLMResponse
    ReturnData --> LLMResponse
    ReturnText --> LLMResponse
```

The bridge implements multi-layered error handling:

1. **Transport errors:** Caught exceptions return `{"error": "Request failed: <exception>"}` or `"Request failed: <exception>"` depending on helper function
2. **HTTP errors (4xx/5xx):** Parse response JSON if possible; ensure `"error"` field exists; add `"status"` code
3. **JSON parse failures:** Synthesize error dict with HTTP status and response text
4. **Tool-level validation:** Individual tools check for missing responses, extract error fields, format user-friendly messages

Example error transformation in `get_json()`:

```python
# Non-OK HTTP status with parseable JSON
if isinstance(data, dict):
    if "error" not in data:
        data = {"error": str(data)}
    data.setdefault("status", response.status_code)
    return data
# Non-parseable response
text = (response.text or "").strip()
return {"error": f"Error {response.status_code}: {text}"}
```

[bridge/binja_mcp_bridge.py:82-93]()

This ensures LLMs always receive actionable error information in a consistent format.

**Sources:** [bridge/binja_mcp_bridge.py:30-135]()

## Request Translation Example

Complete flow showing how `decompile_function("main")` translates through the bridge:

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Cline)"
    participant JSONRPC as "JSON-RPC over stdio"
    participant FastMCP as "FastMCP Framework"
    participant Tool as "decompile_function()"
    participant Helper as "get_json()"
    participant HTTP as "HTTP Request"
    participant Server as "BN HTTP Server :9009"
    
    Client->>JSONRPC: MCP function call {"method": "tools/call", "params": {"name": "decompile_function", "arguments": {"name": "main"}}}
    JSONRPC->>FastMCP: Deserialize JSON-RPC
    FastMCP->>Tool: Invoke decompile_function(name="main")
    
    Tool->>Tool: file_line = f"File: {_active_filename()}"
    Tool->>Helper: get_json("decompile", {"name": "main"}, timeout=None)
    
    Helper->>Helper: Build URL: http://localhost:9009/decompile?name=main
    Helper->>HTTP: requests.get(url, timeout=None)
    HTTP->>Server: GET /decompile?name=main
    
    Server-->>HTTP: HTTP 200 {"decompiled": "int main() { ... }"}
    HTTP-->>Helper: Response object
    Helper->>Helper: Parse JSON, check status
    Helper-->>Tool: {"decompiled": "int main() { ... }"}
    
    Tool->>Tool: Extract "decompiled" field
    Tool->>Tool: Prepend file_line context
    Tool-->>FastMCP: Return "File: binary.exe\n\nint main() { ... }"
    FastMCP->>JSONRPC: Serialize to JSON-RPC response
    JSONRPC-->>Client: {"result": "File: binary.exe\n\nint main() { ... }"}
```

**Key translation steps:**

1. **MCP protocol:** JSON-RPC over stdio with method name and typed arguments
2. **FastMCP routing:** Decorator registry maps `"decompile_function"` to Python function
3. **Parameter mapping:** Tool function constructs HTTP query params `{"name": "main"}`
4. **URL construction:** Helper builds `http://localhost:9009/decompile?name=main`
5. **HTTP request:** Standard GET request to Binary Ninja plugin
6. **Response parsing:** Helper extracts JSON, handles errors
7. **Context addition:** Tool prepends filename for LLM context
8. **MCP response:** FastMCP serializes result back to JSON-RPC

**Sources:** [bridge/binja_mcp_bridge.py:303-316](), [bridge/binja_mcp_bridge.py:56-93]()

## Tool Timeout Configuration

Most tools use default 5-second timeouts, but certain operations support extended timeouts:

| Operation Type | Timeout | Tools |
|----------------|---------|-------|
| Quick queries | 5s default | `list_methods`, `get_comment`, `list_imports` |
| Code analysis | `None` (no timeout) | `decompile_function`, `get_il`, `fetch_disassembly` |
| Data operations | `None` (no timeout) | `hexdump_address`, `hexdump_data`, `get_data_decl` |
| Type operations | `None` (no timeout) | `get_type_info`, `convert_number` |
| String aggregation | `None` (no timeout) | `list_all_strings` (multiple requests) |

Large functions, extensive data dumps, and full string listings may take significant time, so these operations disable HTTP timeouts to prevent premature failures.

[bridge/binja_mcp_bridge.py:260-499]()

**Sources:** [bridge/binja_mcp_bridge.py:30-135](), [bridge/binja_mcp_bridge.py:260-499]()

---

# Page: HTTP Server Layer

# HTTP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



The HTTP Server Layer implements the HTTP endpoint interface within the Binary Ninja plugin, accepting requests from the MCP Bridge and routing them to the appropriate analysis operations. This layer handles request parsing, parameter validation, endpoint routing, and response formatting. It runs as a background thread within Binary Ninja's UI process and exposes the analysis API over HTTP on `localhost:9009`.

For information about the endpoint API contracts and parameters, see [HTTP API Reference](#5). For details on how endpoints delegate to core analysis operations, see [Binary Operations Layer](#3.4).

**Sources:** [plugin/server/http_server.py:1-2112]()

---

## Server Architecture

The HTTP server is implemented using Python's `http.server` module with a custom request handler and threading model.

### Class Structure

```mermaid
graph TB
    subgraph "Server Management"
        MCPServer["MCPServer<br/>Main server class"]
        Config["Config<br/>Configuration object"]
        BinaryOps["BinaryOperations<br/>Core operations"]
    end
    
    subgraph "Request Handling"
        HTTPServer["HTTPServer<br/>Python stdlib"]
        Handler["MCPRequestHandler<br/>Custom request handler"]
        Endpoints["BinaryNinjaEndpoints<br/>API layer"]
    end
    
    subgraph "Threading"
        Thread["threading.Thread<br/>Daemon thread"]
        ServeForever["serve_forever()<br/>Request loop"]
    end
    
    MCPServer -->|"creates"| HTTPServer
    MCPServer -->|"initializes"| BinaryOps
    MCPServer -->|"starts"| Thread
    Thread -->|"runs"| ServeForever
    ServeForever -->|"dispatches to"| Handler
    
    HTTPServer -->|"uses handler"| Handler
    Handler -->|"class attr"| BinaryOps
    Handler -->|"lazy creates"| Endpoints
    Endpoints -->|"delegates to"| BinaryOps
    
    Config -->|"configures"| MCPServer
```

**Sources:** [plugin/server/http_server.py:2066-2111]()

### MCPServer Class

The `MCPServer` class manages the server lifecycle:

| Method | Purpose |
|--------|---------|
| `__init__(config)` | Initializes server with configuration and creates `BinaryOperations` instance |
| `start()` | Creates `HTTPServer`, spawns daemon thread, begins serving requests |
| `stop()` | Shuts down server, closes connections, joins thread, clears references |

The server binds to `localhost:9009` by default and runs in a daemon thread to avoid blocking Binary Ninja's UI. The thread runs `serve_forever()` which continuously accepts and dispatches requests.

**Sources:** [plugin/server/http_server.py:2066-2111]()

### MCPRequestHandler Class

The request handler implements HTTP method handlers and endpoint routing:

```mermaid
graph LR
    Request["HTTP Request"]
    Handler["MCPRequestHandler"]
    DoGET["do_GET()"]
    DoPOST["do_POST()"]
    ParseQuery["_parse_query_params()"]
    ParsePost["_parse_post_params()"]
    CheckBinary["_check_binary_loaded()"]
    SendJSON["_send_json_response()"]
    
    Request --> Handler
    Handler --> DoGET
    Handler --> DoPOST
    DoGET --> ParseQuery
    DoPOST --> ParsePost
    DoGET --> CheckBinary
    DoPOST --> CheckBinary
    DoGET --> SendJSON
    DoPOST --> SendJSON
```

The handler uses a shared `binary_ops` class attribute set by `MCPServer` when creating the handler class dynamically. The `endpoints` property lazily creates a `BinaryNinjaEndpoints` instance on first access.

**Sources:** [plugin/server/http_server.py:14-28](), [plugin/server/http_server.py:2086-2091]()

---

## Request Processing Pipeline

### GET Request Flow

The `do_GET()` method implements the main request processing pipeline:

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Parser as Parameter Parser
    participant Validator as Binary Checker
    participant Router as Endpoint Router
    participant Response as JSON Response
    
    Client->>Handler: GET /decompile?name=main
    Handler->>Parser: _parse_query_params()
    Parser-->>Handler: {"name": "main"}
    
    Handler->>Validator: _check_binary_loaded()
    alt No binary loaded
        Validator-->>Client: 400 error
    else Binary loaded
        Validator-->>Handler: True
        Handler->>Router: Route to endpoint
        Router->>Handler: Result data
        Handler->>Response: _send_json_response()
        Response-->>Client: JSON result
    end
```

**Sources:** [plugin/server/http_server.py:223-1631]()

### POST Request Flow

The `do_POST()` method handles modification operations:

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Parser as POST Parser
    participant Validator as Validation
    participant Operation as Binary Operation
    
    Client->>Handler: POST /rename/function<br/>oldName=sub_1000&newName=main
    Handler->>Parser: _parse_post_params()
    
    alt JSON body
        Parser->>Parser: json.loads()
    else Form data
        Parser->>Parser: parse_qsl()
    else Plain text
        Parser->>Parser: Treat as name
    end
    
    Parser-->>Handler: Parsed params
    Handler->>Validator: Validate params
    
    alt Missing params
        Validator-->>Client: 400 error
    else Valid
        Validator-->>Handler: OK
        Handler->>Operation: Execute operation
        Operation-->>Handler: Success/failure
        Handler-->>Client: JSON response
    end
```

**Sources:** [plugin/server/http_server.py:1685-2063]()

### Parameter Parsing

The handler supports multiple content types:

| Content-Type | Parsing Method | Use Case |
|--------------|----------------|----------|
| `application/json` | `json.loads()` | Structured data, arrays, nested objects |
| `application/x-www-form-urlencoded` | `urllib.parse.parse_qsl()` | Simple key-value pairs |
| `text/plain` | Raw text as `name` field | Function names, type definitions |

**Sources:** [plugin/server/http_server.py:75-115]()

---

## Endpoint Routing

The handler routes requests based on URL path using a large if-elif chain in `do_GET()` and `do_POST()`.

### Endpoint Categories

```mermaid
graph TB
    subgraph "Status & Configuration"
        Status["/status"]
        Platforms["/platforms"]
        Binaries["/binaries, /views"]
        SelectBin["/selectBinary"]
    end
    
    subgraph "Function Analysis"
        Decompile["/decompile"]
        Assembly["/assembly"]
        IL["/il"]
        FuncAt["/functionAt"]
        SearchFuncs["/searchFunctions"]
    end
    
    subgraph "Data Inspection"
        Hexdump["/hexdump"]
        HexdumpName["/hexdumpByName"]
        DataDecl["/getDataDecl"]
        Strings["/strings, /allStrings"]
        StringsFilter["/strings/filter"]
    end
    
    subgraph "Type System"
        LocalTypes["/localTypes"]
        SearchTypes["/searchTypes"]
        TypeInfo["/getTypeInfo"]
        DefineTypes["/defineTypes"]
        DeclareType["/declareCType"]
        UserType["/getUserDefinedType"]
    end
    
    subgraph "Cross-References"
        XrefsTo["/getXrefsTo"]
        XrefsField["/getXrefsToField"]
        XrefsStruct["/getXrefsToStruct"]
        XrefsType["/getXrefsToType"]
        XrefsEnum["/getXrefsToEnum"]
        XrefsUnion["/getXrefsToUnion"]
    end
    
    subgraph "Modification"
        RenameFunc["/rename/function"]
        RenameData["/rename/data"]
        RenameVar["/renameVariable"]
        RenameVars["/renameVariables"]
        SetProto["/setFunctionPrototype"]
        MakeFunc["/makeFunctionAt"]
        SetVarType["/setLocalVariableType"]
    end
    
    subgraph "Comments"
        GetComment["/comment GET"]
        SetComment["/comment POST"]
        DelComment["/comment DELETE"]
        FuncComment["/comment/function"]
    end
    
    subgraph "Metadata"
        Functions["/functions, /methods"]
        Classes["/classes"]
        Segments["/segments"]
        Imports["/imports"]
        Exports["/exports"]
        Namespaces["/namespaces"]
        Data["/data"]
        EntryPoints["/entryPoints"]
    end
```

**Sources:** [plugin/server/http_server.py:223-1631](), [plugin/server/http_server.py:1685-2063]()

### Parameter Handling Patterns

The handler supports flexible parameter naming to accommodate different client conventions:

```mermaid
graph TB
    subgraph "Function Identifier"
        Param1["name or functionName<br/>or address"]
    end
    
    subgraph "Address Parameter"
        Param2["address or addr<br/>or functionAddress"]
    end
    
    subgraph "Type Declaration"
        Param3["declaration or cDecl<br/>or cDeclaration or decl"]
    end
    
    subgraph "Prototype/Signature"
        Param4["prototype or signature<br/>or type"]
    end
    
    subgraph "Pagination"
        Param5["limit or count"]
        Param6["offset"]
    end
```

This flexibility allows the bridge and clients to use natural parameter names without strict conventions.

**Sources:** [plugin/server/http_server.py:664-673](), [plugin/server/http_server.py:1159-1165](), [plugin/server/http_server.py:1607-1612]()

---

## Error Handling and Validation

### Binary Loaded Check

Most endpoints require an active binary. The `_check_binary_loaded()` helper enforces this:

```python
def _check_binary_loaded(self):
    if not self.binary_ops or not self.binary_ops.current_view:
        self._send_json_response({"error": "No binary loaded"}, 400)
        return False
    return True
```

Exempt endpoints: `/status`, `/convertNumber`, `/platforms`, `/binaries`, `/views`, `/selectBinary`.

**Sources:** [plugin/server/http_server.py:216-221](), [plugin/server/http_server.py:225-227]()

### Exception Handling Strategy

The handler wraps all endpoint logic in try-except blocks:

```mermaid
graph TB
    Request["Request"]
    TryBlock["try: Process request"]
    Success["Success response"]
    ValueError["ValueError exception"]
    GenericError["Generic Exception"]
    
    Request --> TryBlock
    TryBlock -->|"normal"| Success
    TryBlock -->|"invalid input"| ValueError
    TryBlock -->|"unexpected"| GenericError
    
    ValueError -->|"400"| ErrorResponse400["400 Bad Request"]
    GenericError -->|"500"| ErrorResponse500["500 Internal Server Error"]
    Success -->|"200"| SuccessResponse["200 OK"]
```

- `ValueError`: Parameter validation failures → 400 Bad Request
- Generic `Exception`: Unexpected errors → 500 Internal Server Error
- Broken pipe errors during response: Silently caught and logged

**Sources:** [plugin/server/http_server.py:1180-1184](), [plugin/server/http_server.py:1629-1631](), [plugin/server/http_server.py:40-69]()

### Response Formatting

All JSON responses use `_send_json_response()`:

```python
def _send_json_response(self, data: Dict[str, Any], status_code: int = 200):
    try:
        self._set_headers(status_code=status_code)
        body = json.dumps(data).encode("utf-8")
        self.wfile.write(body)
    except (BrokenPipeError, OSError):
        # Client disconnected; log and suppress
        pass
```

This method handles:
- Setting appropriate headers (Content-Type, CORS, Connection)
- JSON serialization with UTF-8 encoding
- Broken pipe exceptions when clients disconnect abruptly

**Sources:** [plugin/server/http_server.py:47-69]()

---

## Helper Utilities

### Address Resolution

The `_resolve_name_to_address()` helper resolves function/data names to addresses:

```mermaid
graph TB
    Input["Input string"]
    
    HexCheck["Try parse as hex<br/>0x... or bare hex"]
    RawName["Try get_symbol_by_raw_name()"]
    PrettyName["Try get_symbol_by_name()"]
    AutoLabel["Match auto-label pattern<br/>data_*, byte_*, word_*, etc."]
    ScanVars["Scan data_vars for match"]
    NotFound["Return None, None"]
    Found["Return address, label"]
    
    Input --> HexCheck
    HexCheck -->|"valid hex"| Found
    HexCheck -->|"not hex"| RawName
    RawName -->|"found"| Found
    RawName -->|"not found"| PrettyName
    PrettyName -->|"found"| Found
    PrettyName -->|"not found"| AutoLabel
    AutoLabel -->|"matched"| Found
    AutoLabel -->|"no match"| ScanVars
    ScanVars -->|"found"| Found
    ScanVars -->|"not found"| NotFound
```

This method recognizes:
- Hex addresses: `0x401000`, `401000`
- Symbol names: `main`, `_start`
- Binary Ninja auto-labels: `data_100003f66`, `byte_1000`, `qword_2000`, `off_3000`

**Sources:** [plugin/server/http_server.py:117-177]()

### Hexdump Generation

The handler implements custom hexdump formatting for `/hexdump` and `/hexdumpByName`:

```
401000  main:
401000  55 48 89 e5 48 83 ec 10  U H . . H . . .
401008  89 7d fc 48 8b 45 fc c9  . } . H . E . .
401010  c3                       .
```

Features:
- 16-byte aligned rows with address labels
- Hex and ASCII side-by-side display
- Symbol name in header when available
- Handles unaligned first row (address % 16 ≠ 0)
- Exact size reading when data variable size is defined

**Sources:** [plugin/server/http_server.py:365-464](), [plugin/server/http_server.py:466-539]()

### C String Escaping

The `_c_escape()` helper generates C string literals for data declarations:

| Byte | Escape Sequence |
|------|-----------------|
| `0x22` (") | `\"` |
| `0x5c` (\\) | `\\` |
| `0x0a` (\n) | `\n` |
| `0x0d` (\r) | `\r` |
| `0x09` (\t) | `\t` |
| Printable (32-126) | Literal character |
| Other | `\xNN` hex escape |

Used by `/getDataDecl` to format char array initializers.

**Sources:** [plugin/server/http_server.py:179-201]()

---

## Threading and Concurrency

### Daemon Thread Model

The server runs in a daemon thread, which has important implications:

```mermaid
graph LR
    BNMain["Binary Ninja<br/>Main Thread"]
    ServerThread["Server Thread<br/>daemon=True"]
    RequestHandler["Request Handler<br/>same thread"]
    BinaryOps["BinaryOperations<br/>accesses BN API"]
    
    BNMain -->|"starts"| ServerThread
    ServerThread -->|"dispatches"| RequestHandler
    RequestHandler -->|"calls"| BinaryOps
    BinaryOps -->|"thread-safe calls"| BNMain
```

Key points:
- Daemon threads terminate automatically when Binary Ninja exits
- HTTP requests execute in the server thread, not the UI thread
- Binary Ninja API calls from `BinaryOperations` must be thread-safe
- Server shutdown joins the thread to ensure clean termination

**Sources:** [plugin/server/http_server.py:2094-2096](), [plugin/server/http_server.py:2101-2111]()

### Connection Handling

The handler sets `Connection: close` header to encourage clients to close connections promptly:

```python
self.send_header("Connection", "close")
```

This reduces the likelihood of broken pipe errors when clients disconnect during long-running operations. The response methods also catch and suppress `BrokenPipeError` exceptions gracefully.

**Sources:** [plugin/server/http_server.py:38](), [plugin/server/http_server.py:40-46](), [plugin/server/http_server.py:56-62]()

---

## Integration Points

### BinaryOperations Delegation

The handler delegates all analysis operations to the `BinaryOperations` instance:

| Handler Method | Delegates To |
|----------------|--------------|
| `/decompile` | `binary_ops.decompile_function()` |
| `/assembly` | `binary_ops.get_assembly_function()` |
| `/il` | `binary_ops.get_function_il()` |
| `/strings` | `binary_ops.get_strings()` |
| `/rename/function` | `binary_ops.rename_function()` |
| `/rename/data` | `binary_ops.rename_data()` |

For details on these operations, see [Binary Operations Layer](#3.4).

**Sources:** [plugin/server/http_server.py:1660](), [plugin/server/http_server.py:1704](), [plugin/server/http_server.py:763](), [plugin/server/http_server.py:349](), [plugin/server/http_server.py:1746](), [plugin/server/http_server.py:1788]()

### BinaryNinjaEndpoints Wrapping

Complex operations use the `BinaryNinjaEndpoints` wrapper:

| Handler Endpoint | Endpoints Method |
|------------------|------------------|
| `/selectBinary` | `endpoints.select_binary()` |
| `/setFunctionPrototype` | `endpoints.set_function_prototype()` |
| `/makeFunctionAt` | `endpoints.make_function_at()` |
| `/setLocalVariableType` | `endpoints.set_local_variable_type()` |
| `/renameVariables` | `endpoints.rename_variables()` |

The endpoints layer provides additional validation and error handling. See [BinaryNinjaEndpoints](#6.3) for details.

**Sources:** [plugin/server/http_server.py:274](), [plugin/server/http_server.py:1178](), [plugin/server/http_server.py:1196](), [plugin/server/http_server.py:1234](), [plugin/server/http_server.py:1364]()

---

# Page: Binary Operations Layer

# Binary Operations Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)

</details>



## Purpose and Scope

The Binary Operations Layer is the core business logic component of the Binary Ninja MCP plugin, encapsulated in the `BinaryOperations` class. This layer sits between the HTTP API endpoints and the Binary Ninja API, providing a clean abstraction over Binary Ninja's internal operations. It manages multiple open binaries, coordinates analysis tasks, and implements sophisticated heuristics for type inference and cross-reference tracking.

For information about the HTTP endpoints that expose these operations, see [HTTP Server Layer](#3.3). For details on the API endpoint implementations that call these operations, see [BinaryNinjaEndpoints](#6.3).

**Sources:** [plugin/core/binary_operations.py:1-100]()

---

## System Overview

The `BinaryOperations` class provides the following core capabilities:

| Category | Responsibility | Key Methods |
|----------|---------------|-------------|
| **Multi-Binary Management** | Track multiple open BinaryViews, switch active binary | `register_view`, `select_view`, `list_open_binaries` |
| **Function Analysis** | Locate, decompile, rename, and analyze functions | `get_function_by_name_or_address`, `decompile_function`, `get_function_il` |
| **Data Operations** | Extract data variables, infer sizes, read memory | `get_defined_data`, `infer_data_size`, `hexdump_address` |
| **Type System** | Query, search, and define types | `list_local_types`, `search_local_types`, `get_type_info` |
| **Cross-References** | Find usages of addresses, types, fields, enums | `get_xrefs_to_address`, `get_xrefs_to_field`, `get_xrefs_to_struct` |
| **Comments & Strings** | Manage comments and extract strings | `set_comment`, `get_strings` |

**Sources:** [plugin/core/binary_operations.py:12-81](), [README.md:126-181]()

---

## Class Structure and Dependencies

```mermaid
graph TB
    subgraph "BinaryOperations Class"
        Config["config: BinaryNinjaConfig"]
        CurrentView["_current_view: Optional[BinaryView]"]
        ViewsById["_views_by_id: dict[str, weakref]"]
        IdByFilename["_id_by_filename: dict[str, str]"]
        NextId["_next_view_id: int"]
    end
    
    subgraph "Core Dependencies"
        BNConfig["BinaryNinjaConfig"]
        BNAPI["binaryninja module"]
        BV["BinaryView objects"]
    end
    
    subgraph "Utility Modules"
        StringUtils["string_utils.escape_non_ascii"]
        NumberUtils["number_utils.convert_number"]
    end
    
    BNConfig -->|injected| Config
    BNAPI -->|imported| BinaryOperations
    BV -->|weak reference| ViewsById
    BV -->|strong reference| CurrentView
    StringUtils -->|imported| BinaryOperations
    NumberUtils -->|imported| BinaryOperations
    
    subgraph "Key Operations"
        FuncOps["Function Operations"]
        DataOps["Data Operations"]
        TypeOps["Type Operations"]
        XrefOps["Cross-Reference Operations"]
    end
    
    BinaryOperations --> FuncOps
    BinaryOperations --> DataOps
    BinaryOperations --> TypeOps
    BinaryOperations --> XrefOps
```

**Sources:** [plugin/core/binary_operations.py:12-36](), [plugin/core/binary_operations.py:1-9]()

---

## Multi-Binary Management System

The `BinaryOperations` class maintains a registry of open binaries using weak references to avoid memory leaks when binaries are closed in the Binary Ninja UI. Each binary is assigned a unique string ID, and one binary is designated as the "active" target for operations.

### View Registration and Selection Flow

```mermaid
sequenceDiagram
    participant UI as "Binary Ninja UI"
    participant BinOps as "BinaryOperations"
    participant Registry as "View Registry"
    participant BV as "BinaryView"
    
    UI->>BinOps: Open binary file
    BinOps->>BinOps: load_binary(filepath)
    BinOps->>BV: Create BinaryView
    BV-->>BinOps: BinaryView instance
    BinOps->>BinOps: _register_view(bv)
    BinOps->>Registry: Check existing by filename
    
    alt "Filename already registered"
        Registry-->>BinOps: Existing ID
        BinOps->>Registry: Update weak reference
    else "New binary"
        BinOps->>Registry: Assign new ID
        BinOps->>Registry: Store weakref.ref(bv)
        BinOps->>Registry: Map filename to ID
    end
    
    BinOps->>BinOps: Set as current_view
    BinOps-->>UI: Binary loaded
    
    Note over BinOps,Registry: Later: Switch active binary
    UI->>BinOps: select_view("2")
    BinOps->>Registry: Lookup ID or filename
    BinOps->>BinOps: Dereference weakref
    alt "BinaryView still alive"
        BinOps->>BinOps: Set as current_view
        BinOps-->>UI: Success
    else "BinaryView closed"
        BinOps-->>UI: None (not found)
    end
```

**Sources:** [plugin/core/binary_operations.py:82-143](), [plugin/core/binary_operations.py:226-300]()

### Key Implementation Details

| Method | Purpose | Key Logic |
|--------|---------|-----------|
| `_register_view(bv)` | Add BinaryView to registry | Deduplicates by filename; assigns numeric ID; stores weak reference |
| `_prune_views()` | Remove dead references | Iterates registry, dereferences weakrefs, removes None entries |
| `select_view(ident)` | Switch active binary | Accepts ID, filename, basename, or ordinal index; updates `current_view` |
| `list_open_binaries()` | List all tracked binaries | Prunes first, returns `[{id, filename, active}]` sorted by filename |
| `unregister_by_filename(filename)` | Remove binary from registry | Scans for matching filename, deletes entries, clears `current_view` if matched |

**Sources:** [plugin/core/binary_operations.py:83-183](), [plugin/core/binary_operations.py:184-224](), [plugin/core/binary_operations.py:226-300]()

---

## Function Analysis Operations

The Binary Operations layer provides comprehensive function analysis capabilities, from locating functions by name or address to extracting multiple intermediate language (IL) representations.

### Function Resolution Pipeline

```mermaid
graph LR
    Input["identifier<br/>(name or address)"]
    
    subgraph "get_function_by_name_or_address"
        ParseAddr["Parse as address<br/>hex or decimal"]
        AddrLookup["get_function_at(addr)"]
        NameExact["Exact name match<br/>current_view.functions"]
        NameCI["Case-insensitive<br/>name match"]
        SymTable["Symbol table lookup<br/>get_symbol_by_raw_name"]
    end
    
    Input --> ParseAddr
    ParseAddr -->|"Success"| AddrLookup
    ParseAddr -->|"ValueError"| NameExact
    AddrLookup -->|"Found"| Result["Function object"]
    AddrLookup -->|"None"| NameExact
    NameExact -->|"Found"| Result
    NameExact -->|"None"| NameCI
    NameCI -->|"Found"| Result
    NameCI -->|"None"| SymTable
    SymTable -->|"Found"| Result
    SymTable -->|"None"| NotFound["None"]
```

**Sources:** [plugin/core/binary_operations.py:301-350]()

### Function Operations Table

| Operation | Method | Input | Output |
|-----------|--------|-------|--------|
| **Locate function** | `get_function_by_name_or_address` | Name or address (hex/decimal) | `Function` object or `None` |
| **List functions** | `get_function_names` | `offset`, `limit` | `[{name, address, raw_name}]` |
| **Get function info** | `get_function_info` | Identifier | `{name, raw_name, address, symbol}` |
| **Decompile** | `decompile_function` | Identifier | HLIL/MLIL text with addresses per line |
| **Get IL** | `get_function_il` | Identifier, view (`hlil`/`mlil`/`llil`), SSA flag | IL text with addresses per line |
| **Get assembly** | `get_assembly_function` | Identifier | Assembly with hex bytes, addresses, comments |
| **Rename** | `rename_function` | Old name, new name | Boolean success |
| **Set prototype** | `set_function_prototype` | Name/address, prototype string | Boolean success |
| **Make function** | `make_function_at` | Address, optional platform | `{status, address, name, platform}` |

**Sources:** [plugin/core/binary_operations.py:301-969]()

### IL View Selection Logic

The `get_function_il` method supports three IL views with optional SSA form:

```mermaid
graph TD
    ViewParam["view parameter"]
    
    ViewParam -->|"'hlil' or default"| HLIL["func.hlil"]
    ViewParam -->|"'mlil' or aliases"| MLIL["func.mlil"]
    ViewParam -->|"'llil' or 'il'"| LLIL["func.llil"]
    
    SSAParam["ssa parameter"]
    
    HLIL --> CheckSSA["SSA available?"]
    MLIL --> CheckSSA
    LLIL --> CheckSSA
    
    CheckSSA -->|"ssa=True and<br/>has ssa_form"| UseSSA["Use il_func.ssa_form"]
    CheckSSA -->|"ssa=False or<br/>no ssa_form"| Direct["Use il_func directly"]
    
    UseSSA --> Extract["Extract instructions<br/>with addresses"]
    Direct --> Extract
    
    Extract --> Format["Format as<br/>address  instruction"]
```

**Sources:** [plugin/core/binary_operations.py:730-793]()

---

## Data Analysis and Memory Operations

The Binary Operations layer provides access to defined data variables, memory contents, and implements heuristics to infer data sizes when type information is incomplete.

### Data Variable Extraction

The `get_defined_data` method returns structured information about each defined data variable:

```mermaid
graph TB
    DataVars["current_view.data_vars"]
    
    subgraph "Per Variable"
        GetDV["get_data_var_at(address)"]
        TypeObj["Extract type object"]
        Width["Type width if available"]
        ReadVal["Read numeric value<br/>if width <= 8"]
        ReadBytes["Read preview bytes"]
        MakeASCII["Generate ASCII preview"]
        InferSize["infer_data_size()<br/>if width unknown"]
        GetSym["get_symbol_at(address)"]
    end
    
    DataVars --> GetDV
    GetDV --> TypeObj
    TypeObj --> Width
    Width -->|"width known"| ReadVal
    Width -->|"width known"| ReadBytes
    Width -->|"None"| InferSize
    ReadBytes --> MakeASCII
    GetSym --> Result
    
    Result["Return {address, name, type,<br/>size, value, bytes_hex,<br/>ascii_preview, repr}"]
```

**Sources:** [plugin/core/binary_operations.py:970-1102]()

### Data Size Inference Heuristic

When Binary Ninja does not provide type width information, the `infer_data_size` method uses a best-effort heuristic by scanning HLIL for string/memory functions:

```mermaid
graph LR
    Input["Data address"]
    
    subgraph "infer_data_size"
        CheckBN["Check BN type width"]
        ScanHLIL["Scan all function HLIL"]
        MatchAddr["Find instructions<br/>mentioning address"]
        CheckFunc["Check for memcmp,<br/>strncmp, memcpy,<br/>strncpy"]
        ExtractNum["Extract numeric<br/>constants from call"]
        LastArg["Take last constant<br/>as size argument"]
        MaxSize["Return maximum<br/>size seen"]
    end
    
    Input --> CheckBN
    CheckBN -->|"width available"| Return["Return width"]
    CheckBN -->|"None"| ScanHLIL
    ScanHLIL --> MatchAddr
    MatchAddr --> CheckFunc
    CheckFunc --> ExtractNum
    ExtractNum --> LastArg
    LastArg --> MaxSize
    MaxSize --> Return
```

**Sources:** [plugin/core/binary_operations.py:1104-1171]()

---

## Type System Operations

The Binary Operations layer provides comprehensive access to Binary Ninja's type system, including local types, platform type libraries, and user-defined types.

### Type Source Resolution

```mermaid
graph TB
    Query["Type query"]
    
    subgraph "Type Resolution Sources"
        UTC["user_type_container.types"]
        ViewTypes["current_view.types"]
        PlatformLibs["platform.type_libraries"]
    end
    
    Query --> UTC
    Query --> ViewTypes
    Query -->|"include_libraries=True"| PlatformLibs
    
    UTC --> Combine["Combine & deduplicate"]
    ViewTypes --> Combine
    PlatformLibs --> Combine
    
    Combine --> Extract["Extract metadata:<br/>name, kind, type_class, decl"]
    
    Extract --> Classify["Classify by TypeClass:<br/>struct, union, class,<br/>enum, typedef,<br/>int, float, pointer, array"]
    
    Classify --> Result["[{name, kind, type_class, decl}]"]
```

**Sources:** [plugin/core/binary_operations.py:1173-1374](), [plugin/core/binary_operations.py:1401-1564]()

### Type Operations Summary

| Operation | Method | Parameters | Returns |
|-----------|--------|------------|---------|
| **List types** | `list_local_types` | `offset`, `limit`, `include_libraries` | `[{name, kind, type_class, decl}]` |
| **Search types** | `search_local_types` | `query`, `offset`, `limit` | Filtered list matching substring |
| **Get type details** | `get_type_info` | `type_name` | `{name, kind, decl, members, enum_members, underlying, source}` |
| **Get user type** | `get_user_defined_type` | `type_name` | `{name, type, definition}` (C-style) |

### Type Classification Logic

The type classification system maps Binary Ninja's `TypeClass` enum to human-readable categories:

| TypeClass | Mapped Kind | Additional Logic |
|-----------|-------------|------------------|
| `StructureTypeClass` | `struct`, `union`, or `class` | Checks `StructureVariant` to distinguish |
| `EnumerationTypeClass` | `enum` | Extracts members with values |
| `NamedTypeReferenceClass` | `typedef` | Attempts to infer underlying type from declaration text |
| `IntegerTypeClass` | `int` | - |
| `FloatTypeClass` | `float` | - |
| `PointerTypeClass` | `pointer` | - |
| `ArrayTypeClass` | `array` | - |
| `FunctionTypeClass` | `function` | - |

**Sources:** [plugin/core/binary_operations.py:1226-1261](), [plugin/core/binary_operations.py:1471-1554]()

---

## Cross-Reference Analysis System

The Binary Operations layer implements sophisticated cross-reference analysis using multiple heuristics to track how code and data elements are used throughout the binary.

### Cross-Reference Analysis Architecture

```mermaid
graph TB
    subgraph "Address-Based XRefs"
        XrefAddr["get_xrefs_to_address"]
        CodeRefs["get_code_refs(address)"]
        DataRefs["get_data_refs(address)"]
        FollowCall["Heuristic: Track arg<br/>register to following call"]
    end
    
    subgraph "Type-Based XRefs"
        XrefType["get_xrefs_to_type"]
        GlobalScan["Scan data_vars<br/>for type matches"]
        HLILScan["Scan HLIL for<br/>type mentions/casts"]
        SigScan["Scan function<br/>signatures"]
    end
    
    subgraph "Struct/Union XRefs"
        XrefStruct["get_xrefs_to_struct"]
        MemberRes["Resolve members<br/>with offsets"]
        GlobalInst["Find global instances"]
        FieldAddr["Compute field addresses<br/>(base + offset)"]
        MemberAccess["HLIL member access<br/>patterns (.field, ->field)"]
        VarScan["Local variables<br/>with struct type"]
        CastPat["Cast pattern detection"]
    end
    
    subgraph "Field-Specific XRefs"
        XrefField["get_xrefs_to_field"]
        OffsetCalc["Calculate member offset"]
        FieldHLIL["HLIL text matching<br/>for .field / ->field"]
    end
    
    subgraph "Enum XRefs"
        XrefEnum["get_xrefs_to_enum"]
        EnumMembers["Resolve enum members<br/>and values"]
        ConstMatch["Match constants<br/>in HLIL"]
    end
```

**Sources:** [plugin/core/binary_operations.py:2167-3160]()

### Cross-Reference Methods Comparison

| Method | Target | Heuristics Used | Output Structure |
|--------|--------|-----------------|------------------|
| `get_xrefs_to_address` | Memory address | Code refs, data refs, arg register tracking to calls | `{address, code_references: [{function, address, following_call_address?, following_call_target?}], data_references: [{function, address}]}` |
| `get_xrefs_to_field` | Struct member | HLIL text matching (`.field`/`->field`), global instance + offset | `[{kind, function, address, text?, field_address?}]` |
| `get_xrefs_to_type` | Type name | Global data types, HLIL casts/annotations, function signatures | `{type, data_instances, data_code_references, code_references, functions_with_type}` |
| `get_xrefs_to_enum` | Enum type | Constant value matching in HLIL | `{enum, members: [{name, value}], usages: [{function, address, text, member, value}]}` |
| `get_xrefs_to_struct` | Struct type | Members + offsets, globals, field addresses, HLIL patterns, casts, local vars | `{struct, members, data_instances, data_code_references, field_code_references, code_references, functions_with_type, vars_with_type, code_references_by_cast}` |
| `get_xrefs_to_union` | Union type | Same as struct with union-specific handling | Same as struct |

**Sources:** [plugin/core/binary_operations.py:2167-2297](), [plugin/core/binary_operations.py:2299-2383](), [plugin/core/binary_operations.py:2385-2482](), [plugin/core/binary_operations.py:2484-2598](), [plugin/core/binary_operations.py:2600-2969](), [plugin/core/binary_operations.py:2971-3159]()

### Advanced Heuristic: Following Call Detection

The `get_xrefs_to_address` method includes a heuristic to detect when a data reference is passed as an argument to a function call:

```mermaid
sequenceDiagram
    participant Method as "get_xrefs_to_address"
    participant Heuristic as "Following Call Logic"
    participant Disasm as "Disassembly"
    
    Method->>Method: Find code reference
    Method->>Disasm: get_disassembly(ref_address)
    Disasm-->>Method: "mov rcx, 0x401000"
    Method->>Heuristic: Check destination register
    Heuristic->>Heuristic: Canonicalize register (rcx)
    Heuristic->>Heuristic: Is arg register? (rcx, rdx, r8, r9, rdi, rsi)
    
    alt "Destination is arg register"
        Heuristic->>Heuristic: Scan next 16 instructions
        loop "Each instruction"
            Heuristic->>Disasm: get_disassembly(current)
            Disasm-->>Heuristic: Instruction text
            
            alt "Register overwritten"
                Heuristic->>Heuristic: Stop (arg register clobbered)
            else "Call instruction found"
                Heuristic->>Method: Add following_call_address
                Heuristic->>Method: Resolve call target symbol
                Heuristic->>Method: Add following_call_target
                Heuristic->>Heuristic: Stop (found)
            end
        end
    end
```

**Sources:** [plugin/core/binary_operations.py:2204-2274]()

### Struct Cross-Reference Special Cases

The `get_xrefs_to_struct` method handles PE-specific struct aliases and nested struct scenarios:

**PE Struct Alias Handling:**
```python
# Candidate names include variants like IMAGE_FILE_HEADER, _IMAGE_FILE_HEADER
candidate_names = {name}
if name.startswith("_"):
    candidate_names.add(name[1:])
else:
    candidate_names.add("_" + name)
```

**Nested Struct Detection:**
- Scans all struct types for members whose type mentions the target struct
- For each parent struct instance found globally, computes field addresses as `parent_addr + parent_member_offset + nested_offset`
- Collects code references to these computed addresses

**Sources:** [plugin/core/binary_operations.py:2614-2633](), [plugin/core/binary_operations.py:2798-2889]()

---

## Supporting Operations

### Comment Management

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `set_comment` | Set address comment | `address`, `comment` | Boolean success |
| `get_comment` | Get address comment | `address` | Comment string or `None` |
| `delete_comment` | Delete address comment | `address` | Boolean success |
| `set_function_comment` | Set function comment | `identifier`, `comment` | Boolean success |
| `get_function_comment` | Get function comment | `identifier` | Comment string or `None` |
| `delete_function_comment` | Delete function comment | `identifier` | Boolean success |

**Sources:** [plugin/core/binary_operations.py:1655-1780]()

### String Extraction

The `get_strings` method extracts all strings from the binary with best-effort decoding:

```mermaid
graph LR
    GetStrings["get_strings(offset, limit)"]
    
    subgraph "String Extraction"
        Prefer["Prefer get_strings()<br/>if available"]
        Fallback["Fall back to<br/>current_view.strings"]
        
        subgraph "Per String"
            GetAttr["Extract address, length,<br/>type, value attributes"]
            ReadFallback["Read raw bytes<br/>if value missing"]
            Decode["Decode UTF-8 or<br/>Latin-1 with fallback"]
            Escape["escape_non_ascii()"]
        end
    end
    
    GetStrings --> Prefer
    Prefer --> Fallback
    Fallback --> GetAttr
    GetAttr --> ReadFallback
    ReadFallback --> Decode
    Decode --> Escape
    Escape --> Result["[{address, length, type, value}]"]
```

**Sources:** [plugin/core/binary_operations.py:1566-1653]()

### Entry Point Discovery

The `get_entry_points` method combines multiple sources to identify binary entry points:

1. Primary: `current_view.entry_point` attribute
2. Fallback: Common startup symbol names (`_start`, `entry`, `start`, `WinMain`, `mainCRTStartup`)
3. Returns: `[{address, name}]` with deduplication

**Sources:** [plugin/core/binary_operations.py:2021-2077]()

### Platform Management

The `make_function_at` method includes sophisticated platform resolution with error messages suggesting similar platform names when an unknown platform is specified:

```python
# Uses difflib.get_close_matches for suggestions
# Catalogs platforms: decree-x86, efi-x86, freebsd-x86_64, ios-aarch64,
#                     linux-ppc64, mac-x86_64, windows-x86, etc.
# Returns suggestions sorted by match quality
```

**Sources:** [plugin/core/binary_operations.py:810-968]()

---

## Error Handling and Robustness

The Binary Operations layer implements defensive programming patterns throughout:

1. **Weak References for Memory Safety**: Uses `weakref.ref()` for all BinaryView storage to allow garbage collection
2. **Try-Except Wrappers**: Nearly every operation wrapped in exception handlers with logging
3. **Null Checks**: Validates `current_view` is not None before operations
4. **Fallback Chains**: Multiple resolution paths (e.g., type lookup tries view, then libraries, then symbol table)
5. **Best-Effort Heuristics**: Type inference and size detection use multiple strategies with graceful degradation

**Example Pattern:**
```python
try:
    func = self.get_function_by_name_or_address(identifier)
    if not func:
        bn.log_error(f"Function not found: {identifier}")
        return None
    # ... operation ...
except Exception as e:
    bn.log_error(f"Error during operation: {e}")
    return None
```

**Sources:** [plugin/core/binary_operations.py:301-350](), [plugin/core/binary_operations.py:670-728](), [plugin/core/binary_operations.py:1104-1171]()

---

**Complete Sources:** [plugin/core/binary_operations.py:1-3161](), [plugin/core/config.py:1-50](), [plugin/utils/string_utils.py:1-20](), [plugin/utils/number_utils.py:1-50](), [README.md:126-181]()

---

# Page: Request Flow

# Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document traces the complete journey of a request through the Binary Ninja MCP system, from an LLM client's initial call through all architectural layers to the Binary Ninja API and back. For details about individual layers, see [MCP Bridge Layer](#3.2), [HTTP Server Layer](#3.3), and [Binary Operations Layer](#3.4). For HTTP endpoint specifications, see [HTTP API Reference](#5).

## Overview

Every request in the Binary Ninja MCP system flows through a five-layer architecture before reaching the Binary Ninja core. The system is designed to decouple LLM clients from Binary Ninja internals through protocol translation and abstraction layers.

```mermaid
graph TD
    User["User/LLM<br/>(Natural Language)"]
    Client["MCP Client<br/>(Cline, Claude, etc.)"]
    Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
    HTTPServer["MCPServer<br/>HTTPServer:9009"]
    Handler["MCPRequestHandler<br/>do_GET/do_POST"]
    Endpoints["BinaryNinjaEndpoints"]
    BinOps["BinaryOperations"]
    BNAPI["Binary Ninja API<br/>(binaryninja module)"]
    
    User -->|"Prompt"| Client
    Client -->|"MCP JSON-RPC<br/>stdio"| Bridge
    Bridge -->|"HTTP GET/POST<br/>localhost:9009"| HTTPServer
    HTTPServer -->|"Route request"| Handler
    Handler -->|"Parse & validate"| Endpoints
    Endpoints -->|"Execute operation"| BinOps
    BinOps -->|"API calls"| BNAPI
    
    BNAPI -.->|"Return data"| BinOps
    BinOps -.->|"Format result"| Endpoints
    Endpoints -.->|"JSON response"| Handler
    Handler -.->|"HTTP response"| HTTPServer
    HTTPServer -.->|"Status code + body"| Bridge
    Bridge -.->|"MCP response"| Client
    Client -.->|"Formatted text"| User
```

**Sources:** [bridge/binja_mcp_bridge.py:12-17](), [plugin/server/http_server.py:2066-2112](), [plugin/core/binary_operations.py:12-36]()

## Layer 1: MCP Client Request Initiation

The request flow begins when a user interacts with an MCP client through natural language. The client translates the user's intent into an MCP tool call.

### Tool Discovery and Registration

When the MCP bridge starts, it registers 64 tools with the FastMCP framework using the `@mcp.tool()` decorator. Each tool is exposed to MCP clients through the JSON-RPC protocol.

```mermaid
graph LR
    BridgeStart["binja_mcp_bridge.py<br/>__main__"]
    FastMCP["FastMCP('binja-mcp')"]
    Tools["@mcp.tool() decorated<br/>functions"]
    MCPRun["mcp.run()"]
    
    BridgeStart --> FastMCP
    FastMCP --> Tools
    Tools -->|"Register 64 tools"| MCPRun
    MCPRun -->|"Listen on stdio"| JSONRPCInterface["JSON-RPC<br/>stdin/stdout"]
```

**Sources:** [bridge/binja_mcp_bridge.py:16-17](), [bridge/binja_mcp_bridge.py:801-809]()

### Example: Decompile Function Request

When a user asks "decompile the main function", the MCP client invokes the `decompile_function` tool:

```mermaid
sequenceDiagram
    participant User
    participant Client as MCP Client
    participant Bridge as FastMCP<br/>binja_mcp_bridge
    
    User->>Client: "Decompile main function"
    Client->>Client: Parse intent
    Client->>Bridge: JSON-RPC call<br/>tool="decompile_function"<br/>args={"name": "main"}
    Bridge->>Bridge: Route to @mcp.tool()<br/>decompile_function()
```

**Sources:** [bridge/binja_mcp_bridge.py:303-316]()

## Layer 2: MCP Bridge Translation

The MCP bridge receives the JSON-RPC request and translates it into an HTTP request to the Binary Ninja plugin's HTTP server.

### Request Translation Process

The bridge layer uses three helper functions to communicate with the HTTP server:

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `safe_get()` | GET requests returning text lines | [bridge/binja_mcp_bridge.py:30-53]() |
| `get_json()` | GET requests expecting JSON | [bridge/binja_mcp_bridge.py:56-93]() |
| `get_text()` | GET requests returning raw text | [bridge/binja_mcp_bridge.py:96-116]() |
| `safe_post()` | POST requests with data | [bridge/binja_mcp_bridge.py:119-135]() |

### Decompile Function Translation

The `decompile_function` tool constructs an HTTP request to the `/decompile` endpoint:

```mermaid
graph TD
    ToolCall["decompile_function(name='main')"]
    GetFilename["_active_filename()<br/>Query /status"]
    BuildURL["Build URL<br/>http://localhost:9009/decompile?name=main"]
    GetJSON["get_json('decompile', {'name': name})"]
    ParseResp["Parse JSON response"]
    FormatOutput["Format with filename header"]
    
    ToolCall --> GetFilename
    GetFilename --> BuildURL
    BuildURL --> GetJSON
    GetJSON -->|"response.json()"| ParseResp
    ParseResp -->|"data['decompiled']"| FormatOutput
```

**Key Code:**
- Server URL: [bridge/binja_mcp_bridge.py:16]() defines `binja_server_url = "http://localhost:9009"`
- Endpoint construction: [bridge/binja_mcp_bridge.py:66-69]() builds query string from params
- Response parsing: [bridge/binja_mcp_bridge.py:76-91]() handles JSON or error responses

**Sources:** [bridge/binja_mcp_bridge.py:303-316]()

## Layer 3: HTTP Server Reception

The HTTP server receives the request and routes it to the appropriate handler method.

### Server Architecture

The `MCPServer` class creates an `HTTPServer` instance with a custom request handler:

```mermaid
classDiagram
    class MCPServer {
        +Config config
        +HTTPServer server
        +Thread thread
        +BinaryOperations binary_ops
        +start()
        +stop()
    }
    
    class MCPRequestHandler {
        +binary_ops: BinaryOperations
        +endpoints: BinaryNinjaEndpoints
        +do_GET()
        +do_POST()
        -_parse_query_params()
        -_send_json_response()
        -_check_binary_loaded()
    }
    
    class HTTPServer {
        +serve_forever()
    }
    
    MCPServer --> HTTPServer : creates
    MCPServer --> MCPRequestHandler : configures
    MCPRequestHandler --> BinaryOperations : uses
```

**Server Initialization:**
- Server creation: [plugin/server/http_server.py:2082-2099]()
- Handler class injection: [plugin/server/http_server.py:2087-2091]() dynamically creates handler with `binary_ops` attribute
- Threading: [plugin/server/http_server.py:2094-2096]() runs server in daemon thread

**Sources:** [plugin/server/http_server.py:2066-2112]()

### Request Handler Dispatch

When the HTTP server receives a request, it dispatches to `do_GET()` or `do_POST()` based on the HTTP method:

```mermaid
graph TD
    HTTPRequest["HTTP Request<br/>GET /decompile?name=main"]
    ParsePath["urllib.parse.urlparse(self.path)"]
    ParseParams["_parse_query_params()"]
    CheckBinary["_check_binary_loaded()"]
    RouteEndpoint["Path-based routing<br/>if path == '/decompile':"]
    Validate["Validate parameters<br/>function_name required"]
    HandleDecompile["_handle_decompile(function_name)"]
    
    HTTPRequest --> ParsePath
    ParsePath --> ParseParams
    ParseParams --> CheckBinary
    CheckBinary -->|"Binary loaded"| RouteEndpoint
    CheckBinary -->|"No binary"| Error400["400: No binary loaded"]
    RouteEndpoint --> Validate
    Validate -->|"Valid"| HandleDecompile
    Validate -->|"Missing param"| Error400b["400: Missing parameter"]
```

**Key Methods:**
- Query parsing: [plugin/server/http_server.py:71-73]() extracts URL parameters
- Binary check: [plugin/server/http_server.py:216-221]() validates current_view exists
- Endpoint routing: [plugin/server/http_server.py:663-674]() handles `/decompile` path
- Decompile handler: [plugin/server/http_server.py:1633-1683]() implementation

**Sources:** [plugin/server/http_server.py:223-1631]()

## Layer 4: Endpoint Processing

The request handler delegates to the `BinaryNinjaEndpoints` layer for parameter validation and response formatting.

### Endpoints Layer Responsibilities

The endpoint layer sits between the HTTP handler and core operations:

```mermaid
graph LR
    Handler["MCPRequestHandler<br/>_handle_decompile()"]
    GetInfo["binary_ops.get_function_info(name)"]
    CheckExists["Validate function exists"]
    CallDecomp["binary_ops.decompile_function(name)"]
    FormatJSON["Format JSON response<br/>{decompiled, function}"]
    
    Handler --> GetInfo
    GetInfo --> CheckExists
    CheckExists -->|"Found"| CallDecomp
    CheckExists -->|"Not found"| Error404["404 + available_functions"]
    CallDecomp --> FormatJSON
    FormatJSON --> Response["_send_json_response()"]
```

**Handler Logic:**
- Function lookup: [plugin/server/http_server.py:1644]() calls `get_function_info()`
- Existence check: [plugin/server/http_server.py:1645-1657]() validates and returns 404 if not found
- Decompilation call: [plugin/server/http_server.py:1660]() invokes core operation
- Response formatting: [plugin/server/http_server.py:1672-1674]() wraps result in JSON

**Sources:** [plugin/server/http_server.py:1633-1683]()

## Layer 5: Binary Operations Execution

The `BinaryOperations` class executes the actual Binary Ninja API calls and returns formatted data.

### Function Decompilation Flow

```mermaid
sequenceDiagram
    participant Handler as MCPRequestHandler
    participant BinOps as BinaryOperations
    participant BNFunc as bn.Function
    participant HLIL as func.hlil
    
    Handler->>BinOps: decompile_function("main")
    BinOps->>BinOps: get_function_by_name_or_address("main")
    BinOps->>BinOps: current_view.functions lookup
    BinOps->>BNFunc: Found function object
    BinOps->>BNFunc: func.analysis_skipped = False
    BinOps->>BinOps: current_view.update_analysis_and_wait()
    BinOps->>HLIL: func.hlil.instructions
    HLIL-->>BinOps: Instruction list
    BinOps->>BinOps: Format with addresses<br/>addr_str + instruction text
    BinOps-->>Handler: Formatted HLIL string
```

**Key Operations:**

### 1. Function Resolution

The system supports multiple identifier formats:

```mermaid
graph TD
    Input["Identifier: 'main' or '0x401000' or 401000"]
    TryAddress["Try parse as address<br/>0x prefix or all hex"]
    TryName["Try exact name match"]
    TryCaseInsensitive["Try case-insensitive match"]
    TrySymbol["Try symbol table lookup"]
    
    Input --> TryAddress
    TryAddress -->|"Parsed"| GetFuncAtAddr["current_view.get_function_at(addr)"]
    TryAddress -->|"ValueError"| TryName
    TryName -->|"Match"| ReturnFunc["Return Function"]
    TryName -->|"No match"| TryCaseInsensitive
    TryCaseInsensitive -->|"Match"| ReturnFunc
    TryCaseInsensitive -->|"No match"| TrySymbol
    TrySymbol -->|"Found"| GetFuncAtAddr
    TrySymbol -->|"Not found"| ReturnNone["Return None"]
    GetFuncAtAddr --> ReturnFunc
```

**Implementation:** [plugin/core/binary_operations.py:301-350]()

### 2. HLIL Extraction

The decompilation process retrieves High Level IL with address annotations:

**Code Flow:**
1. Get function object: [plugin/core/binary_operations.py:682-684]()
2. Ensure analysis complete: [plugin/core/binary_operations.py:687-688]()
3. Retrieve HLIL: [plugin/core/binary_operations.py:691-706]()
4. Format with addresses: [plugin/core/binary_operations.py:693-706]() prefixes each instruction with 8-digit hex address
5. Fallback to MLIL: [plugin/core/binary_operations.py:708-723]() if HLIL unavailable

**Sources:** [plugin/core/binary_operations.py:670-728]()

### 3. Multi-Binary Context

The system maintains multiple open binaries with the `current_view` property:

```mermaid
graph TD
    Request["API Request"]
    CurrentView["BinaryOperations.current_view"]
    ViewsById["_views_by_id dict<br/>weakref storage"]
    PruneViews["_prune_views()<br/>Remove closed references"]
    
    Request --> CurrentView
    CurrentView -->|"Property access"| CheckExists["Check if current_view valid"]
    CheckExists -->|"Valid"| ExecuteOp["Execute operation"]
    CheckExists -->|"None/closed"| Error["No binary loaded"]
    
    ViewsById --> PruneViews
    PruneViews -->|"Clean stale refs"| ViewsById
```

**Key Properties:**
- View storage: [plugin/core/binary_operations.py:15-20]() uses weak references
- Current view getter/setter: [plugin/core/binary_operations.py:22-36]()
- Pruning mechanism: [plugin/core/binary_operations.py:83-110]() removes closed views
- View registration: [plugin/core/binary_operations.py:112-146]()

**Sources:** [plugin/core/binary_operations.py:12-299]()

## Response Path

The response travels back through the same layers in reverse, with each layer adding formatting:

```mermaid
sequenceDiagram
    participant BNAPI as Binary Ninja API
    participant BinOps as BinaryOperations
    participant Handler as MCPRequestHandler
    participant HTTPServer as HTTPServer
    participant Bridge as binja_mcp_bridge
    participant Client as MCP Client
    
    BNAPI-->>BinOps: HLIL instructions list
    BinOps-->>BinOps: Format as text<br/>with addresses
    BinOps-->>Handler: Return string
    Handler-->>Handler: Wrap in JSON<br/>{decompiled, function}
    Handler-->>HTTPServer: _send_json_response(data)
    HTTPServer-->>HTTPServer: Set headers<br/>Content-Type: application/json
    HTTPServer-->>Bridge: HTTP 200 + JSON body
    Bridge-->>Bridge: parse response.json()
    Bridge-->>Bridge: Add filename header
    Bridge-->>Client: Return formatted text
    Client-->>Client: Present to user
```

### Response Formatting Layers

| Layer | Input Format | Output Format | Reference |
|-------|--------------|---------------|-----------|
| BinaryOperations | bn.Function | Formatted string | [binary_operations.py:693-706]() |
| Handler | String | JSON object | [http_server.py:1672-1674]() |
| HTTPServer | JSON dict | HTTP response | [http_server.py:47-69]() |
| Bridge | HTTP response | MCP tool result | [binja_mcp_bridge.py:309-316]() |
| MCP Client | Tool result | User-friendly text | (Client-specific) |

**Sources:** [plugin/server/http_server.py:47-69](), [bridge/binja_mcp_bridge.py:303-316]()

## Complete Example: Trace of get_il Request

Let's trace a complete request for retrieving IL (Intermediate Language) with SSA form:

### 1. Bridge Layer: Tool Invocation

**User Intent:** "Get MLIL SSA for function at 0x401000"

**MCP Tool Call:** [bridge/binja_mcp_bridge.py:318-340]()
```
get_il(name_or_address="0x401000", view="mlil", ssa=True)
```

**Bridge Translation:**
- Construct params: [bridge/binja_mcp_bridge.py:327-331]() distinguishes name vs address
- Build URL: `http://localhost:9009/il?address=0x401000&view=mlil&ssa=1`
- Make request: [bridge/binja_mcp_bridge.py:332]() calls `get_json("il", params)`
- Parse response: [bridge/binja_mcp_bridge.py:333-340]() extracts `data["il"]`

### 2. HTTP Server: Request Routing

**Request Reception:** [plugin/server/http_server.py:732-791]()

**Path Matching:**
```
elif path == "/il":
```

**Parameter Extraction:**
- Identifier: [plugin/server/http_server.py:734]() from `name`, `functionName`, or `address`
- View: [plugin/server/http_server.py:746]() defaults to "hlil"
- SSA flag: [plugin/server/http_server.py:747-748]() parses as boolean

**Validation:** [plugin/server/http_server.py:751-761]() checks function exists

### 3. Binary Operations: IL Retrieval

**Function:** [plugin/core/binary_operations.py:730-793]()

**Execution Steps:**

```mermaid
graph TD
    GetFunc["get_function_by_name_or_address(0x401000)"]
    ParseAddr["Parse hex address<br/>int('0x401000', 16)"]
    LookupFunc["current_view.get_function_at(addr)"]
    CheckView["Determine IL view<br/>mlil/hlil/llil"]
    GetIL["func.mlil property"]
    CheckSSA["ssa param?"]
    GetSSAForm["il_func.ssa_form"]
    Iterate["Iterate instructions"]
    Format["Format with addresses<br/>addr_str + text"]
    
    GetFunc --> ParseAddr
    ParseAddr --> LookupFunc
    LookupFunc --> CheckView
    CheckView --> GetIL
    GetIL --> CheckSSA
    CheckSSA -->|"True"| GetSSAForm
    CheckSSA -->|"False"| Iterate
    GetSSAForm --> Iterate
    Iterate --> Format
```

**View Selection:** [plugin/core/binary_operations.py:755-762]()
- Normalize view parameter to "llil", "mlil", or "hlil"
- Default to "hlil" for unknown values

**SSA Form:** [plugin/core/binary_operations.py:769-771]()
- Only MLIL/LLIL support SSA
- Check `hasattr(il_func, "ssa_form")`
- Use `.ssa_form` property if available

**Instruction Iteration:** [plugin/core/binary_operations.py:777-790]()
- Extract address from each instruction
- Format as 8-digit hex + instruction text
- Preserve last address for instructions without explicit address

**Sources:** [plugin/core/binary_operations.py:730-793]()

### 4. Response Formatting

**Handler Response:** [plugin/server/http_server.py:777-779]()
```json
{
  "il": "00401000        rax_1 = φ(rax, rdi)\n00401003        ...",
  "function": {
    "name": "sub_401000",
    "address": "0x401000",
    ...
  },
  "view": "mlil",
  "ssa": true
}
```

**Bridge Formatting:** [bridge/binja_mcp_bridge.py:334-340]()
- Prepend filename header from `/status` endpoint
- Return concatenated string with IL text

## Error Handling Flow

Error handling occurs at each layer with different responsibilities:

```mermaid
graph TD
    Error["Error Occurs"]
    Layer{"Which Layer?"}
    
    Error --> Layer
    
    Layer -->|"Binary Operations"| LogError["bn.log_error()"]
    Layer -->|"HTTP Handler"| JSONError["_send_json_response(error, status_code)"]
    Layer -->|"Bridge"| ReturnError["Return error dict/string"]
    Layer -->|"MCP Client"| DisplayError["Display to user"]
    
    LogError --> ReturnNone["Return None or raise"]
    ReturnNone --> JSONError
    JSONError --> HTTPResp["HTTP 400/404/500"]
    HTTPResp --> ReturnError
    ReturnError --> DisplayError
```

### Error Response Structure

**Binary Operations Layer:**
- Returns `None` for missing functions: [binary_operations.py:349-350]()
- Logs errors via `bn.log_error()`: [binary_operations.py:349]()

**HTTP Handler Layer:**
- Validates parameters: [http_server.py:665-672]() returns 400 for missing params
- Checks function exists: [http_server.py:1645-1657]() returns 404 with suggestions
- Wraps exceptions: [http_server.py:1675-1683]() returns 500 with error message

**Bridge Layer:**
- Parses JSON errors: [bridge/binja_mcp_bridge.py:84-91]() handles non-OK responses
- Adds error field: [bridge/binja_mcp_bridge.py:85-88]() ensures `error` key exists
- Transport errors: [bridge/binja_mcp_bridge.py:92-93]() catches request failures

**Example Error Response:**
```json
{
  "error": "Function not found",
  "requested_name": "nonexistent_func",
  "available_functions": [
    {"name": "main", "address": "0x401000"},
    ...
  ]
}
```

**Sources:** [plugin/server/http_server.py:1645-1683](), [bridge/binja_mcp_bridge.py:76-93]()

## Performance Considerations

### Request Timing

```mermaid
graph LR
    T0["T0: Bridge receives call"]
    T1["T1: HTTP request sent"]
    T2["T2: Server receives"]
    T3["T3: BinOps starts"]
    T4["T4: BN API returns"]
    T5["T5: Response formatted"]
    T6["T6: HTTP response"]
    T7["T7: Bridge returns"]
    
    T0 -->|"<1ms<br/>URL construction"| T1
    T1 -->|"<5ms<br/>localhost"| T2
    T2 -->|"<1ms<br/>routing"| T3
    T3 -->|"Variable<br/>analysis wait"| T4
    T4 -->|"<5ms<br/>formatting"| T5
    T5 -->|"<5ms"| T6
    T6 -->|"<1ms<br/>parse JSON"| T7
```

**Key Delays:**
- Analysis wait: [binary_operations.py:688]() calls `update_analysis_and_wait()` which can take seconds for large functions
- HTTP timeout: [binja_mcp_bridge.py:43-46]() defaults to 5 seconds, can be `None` for long operations
- Bridge timeout: [binja_mcp_bridge.py:309]() uses `timeout=None` for decompilation

**Optimization Notes:**
- Daemon thread: [http_server.py:2095]() prevents blocking UI
- Connection header: [http_server.py:38]() sets `Connection: close` to reduce overhead
- Weak references: [binary_operations.py:18]() enable automatic cleanup

**Sources:** [plugin/server/http_server.py:2094-2096](), [bridge/binja_mcp_bridge.py:30-53](), [plugin/core/binary_operations.py:687-688]()

## Summary

The request flow through Binary Ninja MCP involves five distinct layers, each with specific responsibilities:

| Layer | Component | Primary Role | Key Files |
|-------|-----------|--------------|-----------|
| 1 | MCP Client | User interaction, intent parsing | (External) |
| 2 | MCP Bridge | Protocol translation (MCP → HTTP) | [binja_mcp_bridge.py]() |
| 3 | HTTP Server | Request routing, parameter parsing | [http_server.py]() |
| 4 | Endpoints | Validation, response formatting | [endpoints.py]() |
| 5 | Binary Operations | Binary Ninja API calls | [binary_operations.py]() |

This layered architecture enables:
- **Protocol independence**: Multiple MCP clients can connect without code changes
- **Clean separation**: HTTP concerns separate from Binary Ninja logic
- **Error isolation**: Each layer handles errors appropriate to its level
- **Flexibility**: New endpoints can be added without modifying the bridge

**Sources:** [bridge/binja_mcp_bridge.py:1-809](), [plugin/server/http_server.py:1-2112](), [plugin/core/binary_operations.py:1-2500]()

---

# Page: MCP Bridge Reference

# MCP Bridge Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This document provides a complete reference for the MCP bridge component, which serves as the translation layer between MCP clients and the Binary Ninja HTTP server. The bridge implements 64 MCP tools using the FastMCP framework, translating high-level function calls into HTTP requests.

For detailed information about specific tool categories, see:
- Code analysis tools: [Code Analysis Tools](#4.3)
- Type system operations: [Type System Tools](#4.4)
- Data inspection capabilities: [Data Inspection Tools](#4.5)
- Bridge architecture and implementation: [Bridge Architecture](#4.1)

For HTTP endpoint details, see [HTTP API Reference](#5). For the Binary Ninja plugin implementation, see [Plugin Components](#6).

## Bridge Overview

The MCP bridge is implemented in [bridge/binja_mcp_bridge.py:1-810]() and serves as the adapter between the MCP protocol (JSON-RPC over stdio) and the Binary Ninja HTTP API. It instantiates a FastMCP server and decorates 64 functions with `@mcp.tool()` to expose them to MCP clients.

```mermaid
graph TB
    subgraph Client["MCP Client Layer"]
        LLM["LLM Application<br/>(Cline, Claude, etc)"]
    end
    
    subgraph Bridge["MCP Bridge (binja_mcp_bridge.py)"]
        FastMCP["FastMCP Server<br/>mcp = FastMCP('binja-mcp')"]
        Tools["64 @mcp.tool() Functions"]
        Helpers["Helper Functions"]
        
        FastMCP --> Tools
        Tools --> Helpers
    end
    
    subgraph Server["Binary Ninja HTTP Server"]
        HTTPEndpoints["HTTP Endpoints<br/>localhost:9009"]
    end
    
    LLM -->|"JSON-RPC<br/>(stdio)"| FastMCP
    Helpers -->|"HTTP GET/POST"| HTTPEndpoints
    
    Tools -->|"decompile_function()"| Helpers
    Tools -->|"list_methods()"| Helpers
    Tools -->|"rename_function()"| Helpers
    Tools -->|"get_xrefs_to()"| Helpers
```

**Sources:** [bridge/binja_mcp_bridge.py:1-18](), [bridge/binja_mcp_bridge.py:801-809]()

## Bridge Architecture Components

### FastMCP Server Instance

The bridge creates a FastMCP server instance that handles MCP protocol communication:

```python
mcp = FastMCP("binja-mcp")  # Line 17
```

This server listens on stdio and processes JSON-RPC requests from MCP clients. The main entry point runs the server indefinitely:

```python
if __name__ == "__main__":
    mcp.run()  # Line 805
```

**Sources:** [bridge/binja_mcp_bridge.py:17](), [bridge/binja_mcp_bridge.py:801-809]()

### Helper Functions

The bridge implements four core helper functions that encapsulate HTTP communication with the Binary Ninja server at `http://localhost:9009`:

```mermaid
graph LR
    Tools["MCP Tool Functions"]
    
    subgraph Helpers["Helper Functions"]
        safe_get["safe_get()<br/>Returns list of lines"]
        get_json["get_json()<br/>Returns parsed JSON"]
        get_text["get_text()<br/>Returns raw text"]
        safe_post["safe_post()<br/>POST with data"]
    end
    
    subgraph HTTP["HTTP Layer"]
        Requests["requests library"]
        Server["localhost:9009"]
    end
    
    Tools -->|"String lists"| safe_get
    Tools -->|"Structured data"| get_json
    Tools -->|"Text output"| get_text
    Tools -->|"Mutations"| safe_post
    
    safe_get --> Requests
    get_json --> Requests
    get_text --> Requests
    safe_post --> Requests
    
    Requests --> Server
```

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

#### Helper Function Details

| Function | Purpose | Return Type | Common Usage |
|----------|---------|-------------|--------------|
| `safe_get()` | GET request returning lines | `list[str]` | List endpoints (methods, strings, imports) |
| `get_json()` | GET request returning JSON | `dict | None` | Structured data (decompile, IL, xrefs) |
| `get_text()` | GET request returning text | `str` | Raw output (hexdump, status) |
| `safe_post()` | POST request with data | `str` | Mutations (rename, comment, define types) |

All helpers include error handling and return error messages as structured data rather than raising exceptions. This ensures LLMs receive actionable error information.

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

### Error Handling Strategy

The bridge implements defensive error handling at multiple levels:

```mermaid
graph TD
    Entry["Tool Function Entry"]
    Helper["Helper Function"]
    HTTP["HTTP Request"]
    
    Entry -->|"Validate params"| Helper
    Helper -->|"try/except"| HTTP
    
    HTTP -->|"200 OK"| ParseJSON["Parse JSON/Text"]
    HTTP -->|"4xx/5xx"| ErrorJSON["Return error dict"]
    HTTP -->|"Exception"| ErrorMsg["Return error message"]
    
    ParseJSON --> Return["Return to MCP Client"]
    ErrorJSON --> Return
    ErrorMsg --> Return
```

Error responses follow consistent patterns:
- Network errors: `{"error": "Request failed: <message>"}`
- HTTP errors: `{"error": "Error <code>: <text>", "status": <code>}`
- Validation errors: `{"error": "<validation message>"}`

**Sources:** [bridge/binja_mcp_bridge.py:6-10](), [bridge/binja_mcp_bridge.py:52-93]()

## Tool Organization

The 64 MCP tools are organized into functional categories:

```mermaid
graph TB
    Bridge["MCP Bridge<br/>64 Tools"]
    
    subgraph Analysis["Code Analysis (5)"]
        A1["decompile_function"]
        A2["get_il"]
        A3["fetch_disassembly"]
        A4["function_at"]
        A5["get_entry_points"]
    end
    
    subgraph Functions["Function Management (5)"]
        F1["list_methods"]
        F2["search_functions_by_name"]
        F3["rename_function"]
        F4["set_function_prototype"]
        F5["make_function_at"]
    end
    
    subgraph Types["Type System (6)"]
        T1["define_types"]
        T2["declare_c_type"]
        T3["get_user_defined_type"]
        T4["get_type_info"]
        T5["list_local_types"]
        T6["search_types"]
    end
    
    subgraph Variables["Variable Operations (4)"]
        V1["rename_single_variable"]
        V2["rename_multi_variables"]
        V3["retype_variable"]
        V4["set_local_variable_type"]
    end
    
    subgraph Data["Data Inspection (5)"]
        D1["hexdump_address"]
        D2["hexdump_data"]
        D3["get_data_decl"]
        D4["list_data_items"]
        D5["rename_data"]
    end
    
    subgraph Strings["String Operations (3)"]
        S1["list_strings"]
        S2["list_strings_filter"]
        S3["list_all_strings"]
    end
    
    subgraph Comments["Comments (6)"]
        C1["set_comment"]
        C2["get_comment"]
        C3["delete_comment"]
        C4["set_function_comment"]
        C5["get_function_comment"]
        C6["delete_function_comment"]
    end
    
    subgraph XRefs["Cross-References (6)"]
        X1["get_xrefs_to"]
        X2["get_xrefs_to_field"]
        X3["get_xrefs_to_struct"]
        X4["get_xrefs_to_type"]
        X5["get_xrefs_to_enum"]
        X6["get_xrefs_to_union"]
    end
    
    subgraph Structure["Binary Structure (8)"]
        B1["list_segments"]
        B2["list_sections"]
        B3["list_imports"]
        B4["list_exports"]
        B5["list_classes"]
        B6["list_namespaces"]
        B7["list_platforms"]
    end
    
    subgraph Management["Binary Management (3)"]
        M1["list_binaries"]
        M2["select_binary"]
        M3["get_binary_status"]
    end
    
    subgraph Utilities["Utilities (2)"]
        U1["format_value"]
        U2["convert_number"]
    end
    
    Bridge --> Analysis
    Bridge --> Functions
    Bridge --> Types
    Bridge --> Variables
    Bridge --> Data
    Bridge --> Strings
    Bridge --> Comments
    Bridge --> XRefs
    Bridge --> Structure
    Bridge --> Management
    Bridge --> Utilities
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Complete Tool Reference

### Code Analysis Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `decompile_function` | `name: str` | `str` | `/decompile` | Decompile function to HLIL-like C code |
| `get_il` | `name_or_address: str`<br/>`view: str = "hlil"`<br/>`ssa: bool = False` | `str` | `/il` | Get IL representation (HLIL/MLIL/LLIL, optional SSA) |
| `fetch_disassembly` | `name: str` | `str` | `/assembly` | Get assembly mnemonics for function |
| `function_at` | `address: str` | `str` | `/functionAt` | Get function name containing address |
| `get_entry_points` | None | `list[str]` | `/entryPoints` | List binary entry points |

**Sources:** [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:615-620](), [bridge/binja_mcp_bridge.py:147-161]()

### Function Management Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_methods` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/methods` | List all function names (paginated) |
| `search_functions_by_name` | `query: str`<br/>`offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/searchFunctions` | Search functions by substring |
| `rename_function` | `old_name: str`<br/>`new_name: str` | `str` | `/renameFunction` | Rename function (POST) |
| `set_function_prototype` | `name_or_address: str`<br/>`prototype: str` | `str` | `/setFunctionPrototype` | Set function signature |
| `make_function_at` | `address: str`<br/>`platform: str = ""` | `str` | `/makeFunctionAt` | Create function at address |

**Sources:** [bridge/binja_mcp_bridge.py:138-146](), [bridge/binja_mcp_bridge.py:358-363](), [bridge/binja_mcp_bridge.py:525-535](), [bridge/binja_mcp_bridge.py:710-752]()

### Type System Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `define_types` | `c_code: str` | `str` | `/defineTypes` | Define types from C code string |
| `declare_c_type` | `c_declaration: str` | `str` | `/declareCType` | Create/update type from C declaration |
| `get_user_defined_type` | `type_name: str` | `str` | `/getUserDefinedType` | Get type definition (struct/enum/typedef/union) |
| `get_type_info` | `type_name: str` | `str` | `/getTypeInfo` | Resolve type with declaration and members |
| `list_local_types` | `offset: int = 0`<br/>`count: int = 200`<br/>`include_libraries: bool = False` | `list[str]` | `/localTypes` | List local types (paginated) |
| `search_types` | `query: str`<br/>`offset: int = 0`<br/>`count: int = 200`<br/>`include_libraries: bool = False` | `list[str]` | `/searchTypes` | Search types by substring |

**Sources:** [bridge/binja_mcp_bridge.py:237-250](), [bridge/binja_mcp_bridge.py:770-783](), [bridge/binja_mcp_bridge.py:622-627](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:463-475]()

### Variable Operations Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `rename_single_variable` | `function_name: str`<br/>`variable_name: str`<br/>`new_name: str` | `str` | `/renameVariable` | Rename one local variable |
| `rename_multi_variables` | `function_identifier: str`<br/>`mapping_json: str = ""`<br/>`pairs: str = ""`<br/>`renames_json: str = ""` | `str` | `/renameVariables` | Batch rename locals (mapping/pairs/array) |
| `retype_variable` | `function_name: str`<br/>`variable_name: str`<br/>`type_str: str` | `str` | `/retypeVariable` | Change variable type |
| `set_local_variable_type` | `function_address: str`<br/>`variable_name: str`<br/>`new_type: str` | `str` | `/setLocalVariableType` | Set local variable type by address |

**Sources:** [bridge/binja_mcp_bridge.py:177-189](), [bridge/binja_mcp_bridge.py:191-235](), [bridge/binja_mcp_bridge.py:163-175](), [bridge/binja_mcp_bridge.py:785-800]()

### Data Inspection Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `hexdump_address` | `address: str`<br/>`length: int = -1` | `str` | `/hexdump` | Hexdump at address (length=-1 reads defined size) |
| `hexdump_data` | `name_or_address: str`<br/>`length: int = -1` | `str` | `/hexdumpByName` | Hexdump by symbol name or address |
| `get_data_decl` | `name_or_address: str`<br/>`length: int = -1` | `str` | `/getDataDecl` | Get C declaration and hexdump for data |
| `list_data_items` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/data` | List defined data labels (paginated) |
| `rename_data` | `address: str`<br/>`new_name: str` | `str` | `/renameData` | Rename data label (POST) |

**Sources:** [bridge/binja_mcp_bridge.py:260-301](), [bridge/binja_mcp_bridge.py:518-523](), [bridge/binja_mcp_bridge.py:365-371]()

### String Operations Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_strings` | `offset: int = 0`<br/>`count: int = 100` | `list[str]` | `/strings` | List strings (paginated) |
| `list_strings_filter` | `offset: int = 0`<br/>`count: int = 100`<br/>`filter: str = ""` | `list[str]` | `/strings/filter` | List strings matching filter (paginated) |
| `list_all_strings` | `batch_size: int = 500` | `list[str]` | `/strings` | Aggregate all strings across pages |

**Sources:** [bridge/binja_mcp_bridge.py:449-461](), [bridge/binja_mcp_bridge.py:477-500]()

### Comment Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `set_comment` | `address: str`<br/>`comment: str` | `str` | `/comment` | Set comment at address (POST) |
| `get_comment` | `address: str` | `str` | `/comment` | Get comment at address |
| `delete_comment` | `address: str` | `str` | `/comment` | Delete comment at address (POST with _method=DELETE) |
| `set_function_comment` | `function_name: str`<br/>`comment: str` | `str` | `/comment/function` | Set function comment (POST) |
| `get_function_comment` | `function_name: str` | `str` | `/comment/function` | Get function comment |
| `delete_function_comment` | `function_name: str` | `str` | `/comment/function` | Delete function comment (POST with _method=DELETE) |

**Sources:** [bridge/binja_mcp_bridge.py:374-412](), [bridge/binja_mcp_bridge.py:600-613]()

### Cross-Reference Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `get_xrefs_to` | `address: str` | `list[str]` | `/getXrefsTo` | All xrefs (code+data) to address |
| `get_xrefs_to_field` | `struct_name: str`<br/>`field_name: str` | `list[str]` | `/getXrefsToField` | Xrefs to struct field |
| `get_xrefs_to_struct` | `struct_name: str` | `list[str]` | `/getXrefsToStruct` | Xrefs/usages of struct |
| `get_xrefs_to_type` | `type_name: str` | `list[str]` | `/getXrefsToType` | Xrefs to type (globals, code refs, HLIL matches) |
| `get_xrefs_to_enum` | `enum_name: str` | `list[str]` | `/getXrefsToEnum` | Enum usages by member value matching |
| `get_xrefs_to_union` | `union_name: str` | `list[str]` | `/getXrefsToUnion` | Xrefs/usages of union |

**Sources:** [bridge/binja_mcp_bridge.py:629-671]()

### Binary Structure Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_segments` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/segments` | List memory segments (paginated) |
| `list_sections` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/sections` | List sections with semantics (paginated) |
| `list_imports` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/imports` | List imported symbols (paginated) |
| `list_exports` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/exports` | List exported symbols (paginated) |
| `list_classes` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/classes` | List namespace/class names (paginated) |
| `list_namespaces` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/namespaces` | List non-global namespaces (paginated) |
| `list_platforms` | None | `str` | `/platforms` | List available platform names |

**Sources:** [bridge/binja_mcp_bridge.py:406-515](), [bridge/binja_mcp_bridge.py:252-257](), [bridge/binja_mcp_bridge.py:754-768]()

### Binary Management Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_binaries` | None | `list[str]` | `/binaries` | List open binaries with ids and active flag |
| `select_binary` | `view: str` | `str` | `/selectBinary` | Select active binary by id/filename |
| `get_binary_status` | None | `str` | `/status` | Get current binary status |

**Sources:** [bridge/binja_mcp_bridge.py:546-597](), [bridge/binja_mcp_bridge.py:538-543]()

### Utility Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `format_value` | `address: str`<br/>`text: str`<br/>`size: int = 0` | `list[str]` | `/formatValue` | Convert value and add comment at address |
| `convert_number` | `text: str`<br/>`size: int = 0` | `str` | `/convertNumber` | Convert number to multiple representations (hex/dec/bin/LE/BE) |

**Sources:** [bridge/binja_mcp_bridge.py:674-695]()

## Request Translation Pattern

The bridge follows a consistent pattern for translating MCP tool calls into HTTP requests:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "@mcp.tool() Function"
    participant Helper as "Helper Function"
    participant HTTP as "HTTP Request"
    participant Server as "localhost:9009"
    
    Client->>Tool: decompile_function("main")
    Tool->>Tool: Build params dict
    Tool->>Helper: get_json("decompile", {name: "main"})
    Helper->>Helper: Construct URL with query string
    Helper->>HTTP: GET request with timeout
    HTTP->>Server: http://localhost:9009/decompile?name=main
    Server-->>HTTP: JSON response
    HTTP-->>Helper: Response object
    Helper->>Helper: Parse JSON or error
    Helper-->>Tool: Parsed data/error dict
    Tool->>Tool: Format for LLM
    Tool-->>Client: Formatted string/list
```

**Sources:** [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:56-94]()

### Parameter Resolution

Tools handle flexible parameter formats, especially for identifying functions and addresses:

```python
# Example from rename_multi_variables (lines 199-203)
ident = (function_identifier or "").strip()
if ident.lower().startswith("0x") or ident.isdigit():
    params["address"] = ident
else:
    params["functionName"] = ident
```

This pattern appears in multiple tools (`get_il`, `set_function_prototype`, `rename_multi_variables`, `get_data_decl`) to accept either names or hex addresses.

**Sources:** [bridge/binja_mcp_bridge.py:191-235](), [bridge/binja_mcp_bridge.py:710-730](), [bridge/binja_mcp_bridge.py:282-301]()

### Response Formatting

Tools format responses for LLM consumption, often including context information:

```python
# Example from decompile_function (lines 308-316)
file_line = f"File: {_active_filename()}\n\n"
data = get_json("decompile", {"name": name}, timeout=None)
if not data:
    return file_line + "Error: no response"
if "decompiled" in data:
    return file_line + data["decompiled"]
if "error" in data:
    return file_line + f"Error: {data.get('error')}"
return file_line + str(data)
```

The `_active_filename()` helper queries `/status` to include the current binary name in output, providing context to the LLM.

**Sources:** [bridge/binja_mcp_bridge.py:19-28](), [bridge/binja_mcp_bridge.py:304-317]()

## Tool Categories Deep Dive

### Category: Code Analysis (5 tools)

These tools retrieve function representations in various forms (decompiled, IL, assembly). They support the primary reverse engineering workflow of examining code.

Key characteristics:
- Support both function names and hex addresses
- Include file context in output
- Use `timeout=None` for potentially long operations
- Return formatted text suitable for LLM consumption

**Sources:** [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:615-620](), [bridge/binja_mcp_bridge.py:147-161]()

### Category: Type System (6 tools)

Type system tools enable LLMs to query, define, and search types. This supports the workflow of understanding and documenting data structures.

Key characteristics:
- `define_types` and `declare_c_type` accept C code strings
- Search and list operations support pagination
- `get_type_info` returns JSON with full type details
- Optional `include_libraries` parameter for type queries

**Sources:** [bridge/binja_mcp_bridge.py:237-250](), [bridge/binja_mcp_bridge.py:463-475](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:770-783]()

### Category: Cross-References (6 tools)

Cross-reference tools enable dependency analysis by finding all references to code/data elements. These are critical for understanding code relationships.

Key characteristics:
- Support addresses, structs, fields, types, enums, and unions
- Return lists of xref locations with context
- `get_xrefs_to_type` includes HLIL matches and signature references
- `get_xrefs_to_enum` matches member constant values

**Sources:** [bridge/binja_mcp_bridge.py:629-671]()

### Category: Binary Management (3 tools)

Multi-binary tools enable LLMs to work with multiple open binaries simultaneously, switching context as needed.

Key characteristics:
- `list_binaries` returns ids, filenames, basenames, and selectors
- `select_binary` accepts ordinal id, view id, full path, or basename
- Active binary marked with `*active*` flag
- Status includes analysis progress

**Sources:** [bridge/binja_mcp_bridge.py:546-597](), [bridge/binja_mcp_bridge.py:538-543]()

## Advanced Features

### Batch Variable Renaming

The `rename_multi_variables` tool supports three input formats for flexibility:

```python
# Option 1: JSON array of {old, new} objects
renames_json='[{"old":"var_8","new":"counter"},{"old":"var_10","new":"buffer"}]'

# Option 2: JSON mapping object
mapping_json='{"var_8":"counter","var_10":"buffer"}'

# Option 3: Compact pairs string
pairs="var_8:counter,var_10:buffer"
```

The tool processes renames in order, allowing later renames to reference earlier new names.

**Sources:** [bridge/binja_mcp_bridge.py:191-235]()

### Pagination Patterns

List operations consistently support offset/limit pagination:

```python
# Standard pagination parameters
offset: int = 0   # Start index
limit: int = 100  # Number of items
```

The `list_all_strings` tool demonstrates aggregation across pages:

```python
# Aggregates all pages automatically (lines 477-499)
while True:
    data = get_json("strings", {"offset": offset, "limit": batch_size})
    items = data.get("strings", [])
    if not items or len(items) < batch_size:
        break
    offset += batch_size
```

**Sources:** [bridge/binja_mcp_bridge.py:477-500]()

### Timeout Configuration

The bridge uses different timeout strategies based on operation type:

- Default timeout: 5 seconds (quick operations)
- Extended timeout: `timeout=None` (decompile, hexdump, IL, strings)
- Configurable timeout: passed to helper functions

Operations that analyze or process large amounts of data use `timeout=None` to avoid premature termination.

**Sources:** [bridge/binja_mcp_bridge.py:30-136](), [bridge/binja_mcp_bridge.py:260-268]()

---

# Page: Bridge Architecture

# Bridge Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



The MCP bridge serves as the translation layer between LLM clients using the Model Context Protocol and Binary Ninja's HTTP API. This page explains how the bridge uses the FastMCP framework, registers tools, handles HTTP communication, and translates requests. For details about individual tool implementations, see [Tool Categories](#4.2). For the HTTP endpoints that the bridge communicates with, see [HTTP API Reference](#5).

## Overview

The bridge is implemented in a single file that provides 64 MCP tools by wrapping HTTP calls to Binary Ninja's plugin server. The bridge operates as a stdio-based JSON-RPC server using the FastMCP framework.

```mermaid
graph TB
    subgraph "MCP Bridge Process"
        MainEntry["__main__ entry<br/>binja_mcp_bridge.py:801-809"]
        FastMCPInit["FastMCP('binja-mcp')<br/>line 17"]
        ToolRegistry["64 decorated tools<br/>@mcp.tool()<br/>lines 138-800"]
        MCPRun["mcp.run()<br/>stdio JSON-RPC server"]
    end
    
    subgraph "HTTP Communication Layer"
        SafeGet["safe_get()<br/>lines 30-54"]
        GetJSON["get_json()<br/>lines 56-94"]
        GetText["get_text()<br/>lines 96-117"]
        SafePost["safe_post()<br/>lines 119-136"]
        ServerURL["binja_server_url<br/>localhost:9009<br/>line 16"]
    end
    
    subgraph "Helper Utilities"
        ActiveFilename["_active_filename()<br/>lines 19-27"]
        ExceptHook["_bridge_excepthook()<br/>lines 6-10"]
    end
    
    MainEntry --> FastMCPInit
    FastMCPInit --> ToolRegistry
    MainEntry --> MCPRun
    
    ToolRegistry --> SafeGet
    ToolRegistry --> GetJSON
    ToolRegistry --> GetText
    ToolRegistry --> SafePost
    
    SafeGet --> ServerURL
    GetJSON --> ServerURL
    GetText --> ServerURL
    SafePost --> ServerURL
    
    ToolRegistry --> ActiveFilename
    MainEntry --> ExceptHook
```

**Sources:** [bridge/binja_mcp_bridge.py:1-809]()

## FastMCP Framework Integration

The bridge uses FastMCP, a Python framework that simplifies MCP server implementation. The framework handles JSON-RPC protocol details, tool discovery, and stdio communication.

### Initialization

The FastMCP server is initialized with a single identifier at module level:

[bridge/binja_mcp_bridge.py:17]()

```python
mcp = FastMCP("binja-mcp")
```

This creates a server instance named `"binja-mcp"` that will be discoverable by MCP clients. The server instance is a global object used throughout the module to register tools.

### Entry Point

The bridge runs as a standalone script with stdio-based communication:

[bridge/binja_mcp_bridge.py:801-809]()

The `mcp.run()` call blocks and handles all MCP protocol communication, including:
- Tool discovery requests from clients
- Tool invocation requests
- Parameter validation and deserialization
- Result serialization and response formatting

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(stdin/stdout)"
    participant Bridge as "binja_mcp_bridge.py"
    participant FastMCP as "FastMCP Framework"
    participant Tool as "Tool Function<br/>(@mcp.tool)"
    
    Client->>Bridge: JSON-RPC request<br/>(list tools)
    Bridge->>FastMCP: mcp.run() processes request
    FastMCP->>FastMCP: Enumerate registered tools
    FastMCP->>Client: Tool list response
    
    Client->>Bridge: JSON-RPC request<br/>(call tool)
    Bridge->>FastMCP: mcp.run() processes request
    FastMCP->>Tool: Invoke with parameters
    Tool->>Tool: Execute tool logic
    Tool-->>FastMCP: Return result
    FastMCP-->>Client: JSON-RPC response
```

**Sources:** [bridge/binja_mcp_bridge.py:12-17](), [bridge/binja_mcp_bridge.py:801-809]()

## Tool Registration Pattern

All 64 tools follow a consistent registration pattern using the `@mcp.tool()` decorator. The decorator registers functions with FastMCP and generates tool schemas from function signatures and docstrings.

### Decorator Usage

Each tool is defined as a Python function decorated with `@mcp.tool()`:

```mermaid
graph LR
    Decorator["@mcp.tool()"] --> FunctionDef["def tool_name(params)"]
    FunctionDef --> Docstring["'''Description'''"]
    FunctionDef --> Implementation["HTTP call + formatting"]
    
    Decorator -.->|"registers"| ToolRegistry["FastMCP<br/>tool registry"]
    Docstring -.->|"generates"| Schema["MCP tool schema<br/>(name, params, desc)"]
```

### Example Tool Structure

The `decompile_function` tool demonstrates the typical structure:

[bridge/binja_mcp_bridge.py:303-317]()

| Component | Purpose | Example |
|-----------|---------|---------|
| Decorator | Registers with FastMCP | `@mcp.tool()` |
| Function name | Tool identifier | `decompile_function` |
| Parameters | Typed inputs | `name: str` |
| Docstring | Tool description for LLM | "Decompile a specific function..." |
| File header | Context for response | `f"File: {_active_filename()}"` |
| HTTP call | Backend communication | `get_json("decompile", {...})` |
| Error handling | Response validation | Check for "error" key |
| Formatting | LLM-friendly output | Prepend file context |

### Parameter Types and Patterns

Tools use Python type hints that FastMCP translates to MCP type schemas:

| Python Type | Common Parameters | Examples |
|-------------|------------------|----------|
| `str` | Names, addresses, code | `name`, `address`, `c_code` |
| `int` | Offsets, limits, counts | `offset`, `limit`, `length` |
| `bool` | Flags | `ssa`, `include_libraries` |

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## HTTP Communication Layer

The bridge provides four helper functions that encapsulate all HTTP communication with the Binary Ninja server. These functions handle URL construction, timeouts, error responses, and format conversions.

### Communication Architecture

```mermaid
graph TB
    subgraph "Tool Functions"
        Tool1["list_methods()<br/>line 139"]
        Tool2["decompile_function()<br/>line 304"]
        Tool3["hexdump_address()<br/>line 260"]
        Tool4["rename_function()<br/>line 358"]
    end
    
    subgraph "HTTP Helpers"
        SafeGet["safe_get()<br/>Returns: list[str]<br/>lines 30-54"]
        GetJSON["get_json()<br/>Returns: dict | None<br/>lines 56-94"]
        GetText["get_text()<br/>Returns: str<br/>lines 96-117"]
        SafePost["safe_post()<br/>Returns: str<br/>lines 119-136"]
    end
    
    subgraph "HTTP Layer"
        Requests["requests.get()<br/>requests.post()"]
        ServerURL["localhost:9009"]
    end
    
    Tool1 --> SafeGet
    Tool2 --> GetJSON
    Tool3 --> GetText
    Tool4 --> SafePost
    
    SafeGet --> Requests
    GetJSON --> Requests
    GetText --> Requests
    SafePost --> Requests
    
    Requests --> ServerURL
```

### Helper Function Reference

#### safe_get()

Returns line-oriented text responses as a list of strings. Used for simple listings.

[bridge/binja_mcp_bridge.py:30-54]()

**Behavior:**
- Constructs query string from params dict
- Default timeout: 5 seconds
- Success: Returns `response.text.splitlines()`
- Error: Returns single-element list with error message

**Usage Pattern:**
```python
safe_get("methods", {"offset": 0, "limit": 100})
# Returns: ["function1", "function2", ...]
```

#### get_json()

Parses JSON responses and handles both success and error cases.

[bridge/binja_mcp_bridge.py:56-94]()

**Behavior:**
- Always attempts JSON parsing
- Success (2xx): Returns parsed JSON object
- Error (4xx/5xx): Returns error dict with `error` and `status` fields
- Transport error: Returns dict with `error` field
- Never returns `None` (always returns a dict or parsed data)

**Usage Pattern:**
```python
data = get_json("decompile", {"name": "main"})
if "error" in data:
    # Handle error
else:
    # Process data["decompiled"]
```

#### get_text()

Returns raw text responses for large outputs like hexdumps.

[bridge/binja_mcp_bridge.py:96-117]()

**Behavior:**
- Returns entire response body as single string
- No splitlines() processing
- Preserves formatting and whitespace

#### safe_post()

Sends POST requests with form or raw data.

[bridge/binja_mcp_bridge.py:119-136]()

**Behavior:**
- Accepts dict (form-encoded) or str (raw bytes)
- Fixed 5-second timeout
- Returns stripped response text or error string

### URL Construction

All helpers build URLs using consistent patterns:

```
http://localhost:9009/{endpoint}?{param1}={value1}&{param2}={value2}
```

The `binja_server_url` constant [line 16]() defines the base URL. Each helper constructs the full URL with query parameters manually rather than using `requests.get(url, params={...})` to maintain explicit control over encoding.

**Sources:** [bridge/binja_mcp_bridge.py:16](), [bridge/binja_mcp_bridge.py:30-136]()

## Error Handling Strategy

The bridge implements multiple layers of error handling to provide reliable diagnostics when issues occur.

### Early Exception Hook

An exception hook is installed at module import time to capture any errors before the MCP server starts:

[bridge/binja_mcp_bridge.py:6-10]()

This ensures that import errors or early initialization failures are logged to stderr rather than corrupting the stdio-based JSON-RPC protocol.

### HTTP Error Handling Patterns

Each helper function implements consistent error handling:

```mermaid
graph TD
    Request["HTTP Request"]
    
    Request --> Try{Try block}
    Try -->|Success| StatusCheck{response.ok?}
    Try -->|Exception| TransportError["Return error string<br/>Request failed: {str(e)}"]
    
    StatusCheck -->|True| ParseResponse["Parse/return response"]
    StatusCheck -->|False| HTTPError["Return error string<br/>Error {code}: {text}"]
    
    ParseResponse --> Result["Result to tool function"]
    TransportError --> Result
    HTTPError --> Result
```

### Response Validation in Tools

Tools implement additional validation on parsed responses:

[bridge/binja_mcp_bridge.py:309-316]()

| Check | Purpose | Action |
|-------|---------|--------|
| `not data` | No response received | Return "Error: no response" |
| `"error" in data` | Server returned error object | Extract and format error message |
| `"decompiled" in data` | Expected field present | Return successful result |
| Fallback | Unexpected response format | Convert to string |

### Error Message Formatting

Tools prepend context to error messages for LLM clarity:

```python
file_line = f"File: {_active_filename()}\n\n"
# Later:
return file_line + f"Error: {data.get('error')}"
```

This provides the LLM with context about which binary generated the error, enabling better error interpretation and user communication.

**Sources:** [bridge/binja_mcp_bridge.py:6-10](), [bridge/binja_mcp_bridge.py:30-136](), [bridge/binja_mcp_bridge.py:303-317]()

## Request Translation Pipeline

The bridge translates high-level MCP tool calls into specific HTTP requests with parameter mapping and format conversions.

### Translation Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant FastMCP as "FastMCP Framework"
    participant Tool as "Tool Function"
    participant Helper as "HTTP Helper"
    participant Server as "Binary Ninja<br/>HTTP Server"
    
    LLM->>FastMCP: MCP tool call<br/>decompile_function("main")
    FastMCP->>Tool: Call with params<br/>name="main"
    
    Tool->>Tool: Build file context<br/>_active_filename()
    
    Tool->>Helper: get_json("decompile",<br/>{"name": "main"})
    
    Helper->>Helper: Construct URL<br/>localhost:9009/decompile?name=main
    
    Helper->>Server: GET /decompile?name=main
    Server-->>Helper: JSON response
    
    Helper->>Helper: Parse JSON<br/>Check status
    Helper-->>Tool: Parsed dict
    
    Tool->>Tool: Validate response<br/>Check for "error"
    Tool->>Tool: Format output<br/>Prepend file context
    Tool-->>FastMCP: Formatted string
    FastMCP-->>LLM: MCP response
```

### Parameter Mapping Patterns

Tools implement flexible parameter handling to support multiple input formats:

#### Address or Name Resolution

Many tools accept either names or addresses:

[bridge/binja_mcp_bridge.py:318-341]()

```python
ident = (name_or_address or "").strip()
params = {"view": view, "ssa": int(bool(ssa))}
if ident.lower().startswith("0x") or ident.isdigit():
    params["address"] = ident
else:
    params["name"] = ident
```

| Input Format | Detection | HTTP Parameter |
|--------------|-----------|----------------|
| Hex address | Starts with "0x" | `?address=0x401000` |
| Decimal address | All digits | `?address=4198400` |
| Function name | Other string | `?name=main` |

#### Complex Parameter Types

Some tools accept structured data in multiple formats:

[bridge/binja_mcp_bridge.py:190-234]()

The `rename_multi_variables` tool accepts:
- `mapping_json`: JSON object `{"old1": "new1", "old2": "new2"}`
- `renames_json`: JSON array `[{"old": "old1", "new": "new1"}, ...]`
- `pairs`: String format `"old1:new1,old2:new2"`

The tool normalizes these into a consistent HTTP request format.

#### Boolean Flags

Boolean parameters are converted to integers for HTTP transmission:

```python
params["ssa"] = int(bool(ssa))
params["includeLibraries"] = int(bool(include_libraries))
```

This ensures consistent representation in query strings.

### Response Formatting

Tools format responses to be maximally useful for LLMs:

| Format | Use Case | Example Tool |
|--------|----------|--------------|
| Plain string | Single values | `get_binary_status()` |
| List of strings | Line-oriented data | `list_methods()` |
| Formatted JSON | Structured data | `get_type_info()` |
| Mixed format | Complex output | `get_data_decl()` |

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Helper Utilities

### Active Filename Context

The `_active_filename()` helper provides context for tool responses:

[bridge/binja_mcp_bridge.py:19-27]()

**Behavior:**
- Queries `/status` endpoint
- Extracts current filename from response
- Returns `"(none)"` if unavailable or on error
- Used by tools to prepend file context to results

**Usage in Tools:**
```python
header = f"File: {_active_filename()}"
body = safe_get("methods", {...})
return [header] + body
```

This allows LLMs to understand which binary produced the analysis results, crucial when multiple binaries are open.

### Timeout Configuration

Different operations use different timeout strategies:

| Timeout Value | Use Case | Rationale |
|---------------|----------|-----------|
| 5 seconds | Most operations | Default for quick queries |
| `None` | Analysis operations | Decompilation, IL retrieval may be slow |
| Explicit in tool | Special cases | Override for specific needs |

Examples:
- `get_json("decompile", {...}, timeout=None)` - No timeout for decompilation
- `safe_get("strings", {...}, timeout=None)` - No timeout for string extraction
- `get_json("status")` - Uses default 5-second timeout

**Sources:** [bridge/binja_mcp_bridge.py:19-27](), [bridge/binja_mcp_bridge.py:30-136]()

---

This bridge architecture provides a clean separation between the MCP protocol layer (handled by FastMCP) and the Binary Ninja HTTP API layer, with consistent error handling and response formatting optimized for LLM consumption.

---

# Page: Tool Categories

# Tool Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This page organizes the 64 MCP tools provided by the bridge into seven functional categories. Each category addresses a specific aspect of reverse engineering workflows, from function analysis to type system manipulation to binary management. For detailed documentation of individual tools within each category, see [Code Analysis Tools](#4.3), [Type System Tools](#4.4), and [Data Inspection Tools](#4.5). For information about the bridge architecture and FastMCP framework, see [Bridge Architecture](#4.1).

## Overview of Tool Categories

The MCP bridge exposes tools through decorated functions in [bridge/binja_mcp_bridge.py](). Each tool is marked with the `@mcp.tool()` decorator and provides a specific capability for interacting with Binary Ninja. The tools are organized into seven logical categories based on their primary function:

```mermaid
graph TB
    subgraph "Code Analysis (8 tools)"
        CA1["decompile_function"]
        CA2["get_il"]
        CA3["fetch_disassembly"]
        CA4["function_at"]
        CA5["get_entry_points"]
        CA6["make_function_at"]
        CA7["list_methods"]
        CA8["search_functions_by_name"]
    end
    
    subgraph "Type System (8 tools)"
        TS1["define_types"]
        TS2["declare_c_type"]
        TS3["get_user_defined_type"]
        TS4["get_type_info"]
        TS5["list_local_types"]
        TS6["search_types"]
        TS7["set_local_variable_type"]
        TS8["retype_variable"]
    end
    
    subgraph "Naming & Annotation (11 tools)"
        NA1["rename_function"]
        NA2["rename_data"]
        NA3["rename_single_variable"]
        NA4["rename_multi_variables"]
        NA5["set_comment"]
        NA6["get_comment"]
        NA7["set_function_comment"]
        NA8["get_function_comment"]
        NA9["delete_comment"]
        NA10["delete_function_comment"]
        NA11["set_function_prototype"]
    end
    
    subgraph "Binary Structure (12 tools)"
        BS1["list_classes"]
        BS2["list_segments"]
        BS3["list_sections"]
        BS4["list_imports"]
        BS5["list_exports"]
        BS6["list_namespaces"]
        BS7["list_platforms"]
        BS8["list_data_items"]
    end
    
    subgraph "Cross-References (6 tools)"
        XR1["get_xrefs_to"]
        XR2["get_xrefs_to_field"]
        XR3["get_xrefs_to_struct"]
        XR4["get_xrefs_to_type"]
        XR5["get_xrefs_to_enum"]
        XR6["get_xrefs_to_union"]
    end
    
    subgraph "Data Inspection (9 tools)"
        DI1["hexdump_address"]
        DI2["hexdump_data"]
        DI3["get_data_decl"]
        DI4["list_strings"]
        DI5["list_strings_filter"]
        DI6["list_all_strings"]
        DI7["format_value"]
        DI8["convert_number"]
    end
    
    subgraph "Binary Management (3 tools)"
        BM1["list_binaries"]
        BM2["select_binary"]
        BM3["get_binary_status"]
    end
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Category Breakdown

### 1. Code Analysis Tools

Code Analysis tools focus on retrieving and analyzing executable code at the function level. They provide access to decompiled source, intermediate language (IL) representations, and disassembly.

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `decompile_function` | 304-317 | Returns HLIL-like decompiled C code for a function |
| `get_il` | 319-341 | Retrieves IL representation (HLIL/MLIL/LLIL, with SSA support) |
| `fetch_disassembly` | 343-356 | Returns assembly mnemonics for a function |
| `function_at` | 615-620 | Identifies which function contains a given address |
| `get_entry_points` | 148-161 | Lists all entry points in the binary |
| `make_function_at` | 732-752 | Creates a function at a specified address |
| `list_methods` | 139-146 | Enumerates all functions in the program (paginated) |
| `search_functions_by_name` | 526-535 | Searches for functions by substring match |

These tools support both address-based and name-based lookups. The IL retrieval tool [bridge/binja_mcp_bridge.py:319-341]() supports multiple IL levels (`hlil`, `mlil`, `llil`) and optional SSA form for MLIL and LLIL.

**Sources:** [bridge/binja_mcp_bridge.py:139-161](), [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:526-535](), [bridge/binja_mcp_bridge.py:615-620](), [bridge/binja_mcp_bridge.py:732-752]()

### 2. Type System Tools

Type System tools manage type definitions, queries, and applications within the Binary Ninja type database. They enable creating, retrieving, and applying types to variables and functions.

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `define_types` | 237-250 | Defines multiple types from a C code string |
| `declare_c_type` | 770-783 | Creates or updates a single type from a C declaration |
| `get_user_defined_type` | 622-627 | Retrieves a specific type definition (struct/enum/typedef/union) |
| `get_type_info` | 697-708 | Returns detailed type information including members |
| `list_local_types` | 463-468 | Lists all user-defined types (paginated) |
| `search_types` | 470-475 | Searches types by substring match in name or declaration |
| `set_local_variable_type` | 785-800 | Applies a type to a local variable |
| `retype_variable` | 163-175 | Changes a variable's type in a function |

Type operations interact with Binary Ninja's `user_type_container` and support both library types and user-defined types. The `include_libraries` parameter in [bridge/binja_mcp_bridge.py:463-475]() controls whether library types are included in listings and searches.

**Sources:** [bridge/binja_mcp_bridge.py:163-175](), [bridge/binja_mcp_bridge.py:237-250](), [bridge/binja_mcp_bridge.py:463-475](), [bridge/binja_mcp_bridge.py:622-627](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:770-783](), [bridge/binja_mcp_bridge.py:785-800]()

### 3. Naming and Annotation Tools

Naming and Annotation tools handle renaming of functions, variables, and data labels, as well as managing comments and function prototypes. These are critical for documenting reverse engineering progress.

```mermaid
graph LR
    subgraph "Renaming Operations"
        RF["rename_function<br/>line 358"]
        RD["rename_data<br/>line 366"]
        RSV["rename_single_variable<br/>line 177"]
        RMV["rename_multi_variables<br/>line 191"]
    end
    
    subgraph "Comment Operations"
        SC["set_comment<br/>line 374"]
        GC["get_comment<br/>line 390"]
        SFC["set_function_comment<br/>line 382"]
        GFC["get_function_comment<br/>line 398"]
        DC["delete_comment<br/>line 600"]
        DFC["delete_function_comment<br/>line 608"]
    end
    
    subgraph "Prototype Operations"
        SFP["set_function_prototype<br/>line 710"]
    end
```

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `rename_function` | 358-363 | Renames a function by current name |
| `rename_data` | 366-371 | Renames a data label at an address |
| `rename_single_variable` | 177-189 | Renames one local variable in a function |
| `rename_multi_variables` | 191-235 | Batch renames multiple variables (supports JSON mapping or pairs) |
| `set_comment` | 374-379 | Adds or updates a comment at an address |
| `get_comment` | 390-395 | Retrieves the comment at an address |
| `set_function_comment` | 382-387 | Sets a function-level comment |
| `get_function_comment` | 398-403 | Retrieves a function-level comment |
| `delete_comment` | 600-605 | Removes a comment at an address |
| `delete_function_comment` | 608-613 | Removes a function-level comment |
| `set_function_prototype` | 710-730 | Sets a function's signature/prototype |

The batch rename tool [bridge/binja_mcp_bridge.py:191-235]() supports three input formats: `renames_json` (array of objects), `mapping_json` (object), or `pairs` (compact string format). This flexibility accommodates different LLM output formats.

**Sources:** [bridge/binja_mcp_bridge.py:177-189](), [bridge/binja_mcp_bridge.py:191-235](), [bridge/binja_mcp_bridge.py:358-387](), [bridge/binja_mcp_bridge.py:390-403](), [bridge/binja_mcp_bridge.py:600-613](), [bridge/binja_mcp_bridge.py:710-730]()

### 4. Binary Structure Tools

Binary Structure tools enumerate and search the organizational elements of the binary: classes, segments, sections, imports, exports, and namespaces. These provide the high-level layout of the program.

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `list_classes` | 252-257 | Lists all namespace/class names |
| `list_segments` | 406-411 | Lists memory segments |
| `list_sections` | 414-439 | Lists sections with semantics/type information |
| `list_imports` | 441-446 | Lists imported symbols |
| `list_exports` | 502-507 | Lists exported functions/symbols |
| `list_namespaces` | 510-515 | Lists non-global namespaces |
| `list_platforms` | 754-768 | Lists available platform names |
| `list_data_items` | 518-523 | Lists defined data labels with values |

Most structure tools support pagination via `offset` and `limit` parameters [bridge/binja_mcp_bridge.py:406-523](). The sections tool [bridge/binja_mcp_bridge.py:414-439]() provides additional semantic information (e.g., code vs data) when available.

**Sources:** [bridge/binja_mcp_bridge.py:252-257](), [bridge/binja_mcp_bridge.py:406-446](), [bridge/binja_mcp_bridge.py:502-523](), [bridge/binja_mcp_bridge.py:754-768]()

### 5. Cross-Reference Tools

Cross-Reference tools track where types, fields, and addresses are used throughout the binary. They are essential for impact analysis when modifying types or understanding data flow.

```mermaid
graph TB
    XR["Cross-Reference Tools"]
    
    XR --> ADDR["get_xrefs_to<br/>line 629<br/>Address-based xrefs"]
    XR --> STRUCT["get_xrefs_to_struct<br/>line 644<br/>Struct usages"]
    XR --> FIELD["get_xrefs_to_field<br/>line 637<br/>Field member xrefs"]
    XR --> TYPE["get_xrefs_to_type<br/>line 651<br/>Type usages (globals, HLIL)"]
    XR --> ENUM["get_xrefs_to_enum<br/>line 659<br/>Enum constant matches"]
    XR --> UNION["get_xrefs_to_union<br/>line 666<br/>Union usages"]
    
    ADDR --> RESULT1["Code & data xrefs"]
    STRUCT --> RESULT2["Members, globals, code refs"]
    FIELD --> RESULT3["Field access locations"]
    TYPE --> RESULT4["Globals, refs, HLIL matches"]
    ENUM --> RESULT5["Member value matches"]
    UNION --> RESULT6["Members, globals, refs"]
```

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `get_xrefs_to` | 629-635 | Returns all code and data cross-references to an address |
| `get_xrefs_to_field` | 637-642 | Returns xrefs to a specific struct field |
| `get_xrefs_to_struct` | 644-649 | Returns usages of a struct (members, globals, code refs) |
| `get_xrefs_to_type` | 651-657 | Returns comprehensive type usages including HLIL matches |
| `get_xrefs_to_enum` | 659-664 | Returns usages by matching enum member constants |
| `get_xrefs_to_union` | 666-671 | Returns union usages (members, globals, code refs) |

These tools leverage Binary Ninja's analysis to find both direct references and semantic matches. The type-based xref tools [bridge/binja_mcp_bridge.py:637-671]() can identify usage patterns that simple text search would miss.

**Sources:** [bridge/binja_mcp_bridge.py:629-671]()

### 6. Data Inspection Tools

Data Inspection tools provide views of raw data in memory, including hexdumps, string extraction, and value conversion. They support both exact-size reads and arbitrary-length reads.

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `hexdump_address` | 260-268 | Hexdump starting at an address |
| `hexdump_data` | 271-279 | Hexdump by data symbol name or address |
| `get_data_decl` | 282-301 | Returns C-like declaration plus hexdump |
| `list_strings` | 449-454 | Lists strings with pagination |
| `list_strings_filter` | 456-461 | Lists strings matching a substring |
| `list_all_strings` | 477-500 | Aggregates all strings across pages |
| `format_value` | 674-680 | Converts and annotates a value at an address |
| `convert_number` | 682-695 | Converts numbers to multiple representations |

The hexdump tools [bridge/binja_mcp_bridge.py:260-301]() support a special `length=-1` parameter that reads the exact defined size of a data variable when available, making them ideal for inspecting typed data. The `get_data_decl` tool [bridge/binja_mcp_bridge.py:282-301]() combines type information with raw bytes for comprehensive data inspection.

**Sources:** [bridge/binja_mcp_bridge.py:260-301](), [bridge/binja_mcp_bridge.py:449-500](), [bridge/binja_mcp_bridge.py:674-695]()

### 7. Binary Management Tools

Binary Management tools handle multi-binary scenarios, allowing LLMs to work with multiple loaded binaries and switch between them as needed.

| Tool | Line | Primary Purpose |
|------|------|-----------------|
| `list_binaries` | 546-571 | Lists all managed binaries with metadata |
| `select_binary` | 573-597 | Switches the active analysis target |
| `get_binary_status` | 538-543 | Returns current binary status |

The binary management system supports multiple selection methods: ordinal ID, internal view ID, full path, or basename. The `list_binaries` output [bridge/binja_mcp_bridge.py:546-571]() includes all available selectors for each binary, making it easy for LLMs to construct valid `select_binary` calls.

```mermaid
graph LR
    LB["list_binaries<br/>line 546"]
    SB["select_binary<br/>line 573"]
    GBS["get_binary_status<br/>line 538"]
    
    LB -->|"Returns: id, view_id, filename, basename, selectors"| INFO["Binary Metadata"]
    INFO -->|"Choose selector"| SB
    SB -->|"Updates active_view"| ACTIVE["Active Binary Context"]
    GBS -->|"Query current state"| ACTIVE
    
    ACTIVE -->|"Used by all other tools"| OTHER["Code Analysis, Types, Data, etc."]
```

**Sources:** [bridge/binja_mcp_bridge.py:538-597]()

## Tool Organization by HTTP Endpoint

The tools map to HTTP endpoints exposed by the Binary Ninja plugin. This table shows the relationship between tool categories and endpoint groups:

| Category | Primary Endpoints | Tool Count |
|----------|------------------|------------|
| Code Analysis | `/decompile`, `/il`, `/assembly`, `/functionAt`, `/makeFunctionAt`, `/methods`, `/searchFunctions` | 8 |
| Type System | `/defineTypes`, `/declareCType`, `/getUserDefinedType`, `/getTypeInfo`, `/localTypes`, `/searchTypes`, `/setLocalVariableType`, `/retypeVariable` | 8 |
| Naming & Annotation | `/renameFunction`, `/renameData`, `/renameVariable`, `/renameVariables`, `/comment`, `/comment/function`, `/setFunctionPrototype` | 11 |
| Binary Structure | `/classes`, `/segments`, `/sections`, `/imports`, `/exports`, `/namespaces`, `/platforms`, `/data` | 12 |
| Cross-References | `/getXrefsTo`, `/getXrefsToField`, `/getXrefsToStruct`, `/getXrefsToType`, `/getXrefsToEnum`, `/getXrefsToUnion` | 6 |
| Data Inspection | `/hexdump`, `/hexdumpByName`, `/getDataDecl`, `/strings`, `/strings/filter`, `/formatValue`, `/convertNumber` | 9 |
| Binary Management | `/binaries`, `/selectBinary`, `/status` | 3 |

**Sources:** [bridge/binja_mcp_bridge.py:1-810](), [README.md:182-210]()

## Request Flow by Category

Different tool categories follow different request patterns when communicating with the HTTP server:

```mermaid
sequenceDiagram
    participant LLM as LLM Client
    participant Bridge as binja_mcp_bridge.py
    participant Server as HTTP Server (localhost:9009)
    
    Note over LLM,Server: Code Analysis Request
    LLM->>Bridge: decompile_function("main")
    Bridge->>Bridge: get_json("decompile", params)
    Bridge->>Server: GET /decompile?name=main
    Server-->>Bridge: JSON with "decompiled" field
    Bridge-->>LLM: Formatted decompilation text
    
    Note over LLM,Server: Naming Request (POST)
    LLM->>Bridge: rename_function("sub_401000", "decrypt")
    Bridge->>Bridge: safe_post("renameFunction", data)
    Bridge->>Server: POST /renameFunction
    Server-->>Bridge: Status text
    Bridge-->>LLM: Status message
    
    Note over LLM,Server: Binary Management Request
    LLM->>Bridge: select_binary("malware.exe")
    Bridge->>Bridge: get_json("selectBinary", params)
    Bridge->>Server: GET /selectBinary?view=malware.exe
    Server-->>Bridge: JSON with "selected" object
    Bridge-->>LLM: Formatted selection confirmation
```

Most tools use GET requests via `get_json()` [bridge/binja_mcp_bridge.py:56-94]() or `get_text()` [bridge/binja_mcp_bridge.py:96-117](). Naming operations that modify the binary use POST requests via `safe_post()` [bridge/binja_mcp_bridge.py:119-136]().

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

## Tool Parameter Patterns

Tools follow consistent parameter patterns within each category:

| Pattern | Categories | Example Tools | Parameter Style |
|---------|-----------|---------------|-----------------|
| Name or Address | Code Analysis, Naming | `decompile_function`, `get_il`, `rename_function` | `name` (string) or `address` (hex string) |
| Pagination | Binary Structure, Type System, Data Inspection | `list_methods`, `list_strings`, `list_local_types` | `offset` (int), `limit` (int) |
| Type Name | Type System, Cross-References | `get_user_defined_type`, `get_xrefs_to_type` | `type_name` or `name` (string) |
| Address Only | Cross-References, Data Inspection | `get_xrefs_to`, `hexdump_address` | `address` (hex string) |
| Selector | Binary Management | `select_binary` | `view` (id, filename, or basename) |

The helper functions [bridge/binja_mcp_bridge.py:19-28]() standardize how tools determine the active binary context, ensuring consistent behavior across all categories.

**Sources:** [bridge/binja_mcp_bridge.py:19-28](), [bridge/binja_mcp_bridge.py:139-800]()

---

# Page: Code Analysis Tools

# Code Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This page documents the code analysis category of MCP tools provided by the Binary Ninja MCP bridge. These tools enable LLM clients to query and retrieve code representations from Binary Ninja, including function listings, decompilation, intermediate language (IL) views, and disassembly.

For type-related operations, see [Type System Tools](#4.4). For memory inspection and data operations, see [Data Inspection Tools](#4.5). For the overall bridge architecture and tool decoration system, see [Bridge Architecture](#4.1).

## Overview

The code analysis tools provide seven primary capabilities for examining binary code:

| Tool | Purpose | HTTP Endpoint |
|------|---------|---------------|
| `list_methods` | Enumerate all function names with pagination | `/methods` |
| `search_functions_by_name` | Find functions matching a substring query | `/searchFunctions` |
| `get_entry_points` | List binary entry points | `/entryPoints` |
| `decompile_function` | Retrieve HLIL-like decompiled C code | `/decompile` |
| `get_il` | Retrieve IL representation (HLIL/MLIL/LLIL, with SSA) | `/il` |
| `fetch_disassembly` | Retrieve assembly mnemonics | `/assembly` |
| `function_at` | Resolve function name from an address | `/functionAt` |

These tools form the foundation for AI-assisted reverse engineering workflows, allowing LLMs to understand program structure, analyze control flow, and generate insights based on multiple code representations.

**Sources:** [bridge/binja_mcp_bridge.py:138-620]()

## Function Enumeration and Discovery

### list_methods Tool

The `list_methods` tool provides paginated access to all function names in the currently active binary. It is implemented as a FastMCP-decorated function that queries the `/methods` endpoint.

```mermaid
graph LR
    LLM["LLM Client"]
    Tool["list_methods(offset, limit)"]
    HTTP["/methods endpoint"]
    BinOps["BinaryOperations"]
    BNAPI["bv.functions"]
    
    LLM --> Tool
    Tool --> HTTP
    HTTP --> BinOps
    BinOps --> BNAPI
    
    BNAPI -.->|"Function list"| BinOps
    BinOps -.->|"JSON response"| HTTP
    HTTP -.->|"Text lines"| Tool
    Tool -.->|"List[str]"| LLM
```

**Tool signature:**
```python
@mcp.tool()
def list_methods(offset: int = 0, limit: int = 100) -> list
```

**Parameters:**
- `offset`: Starting index for pagination (default: 0)
- `limit`: Maximum number of functions to return (default: 100)

**Return format:** List of strings, with the first line indicating the active filename, followed by one function name per line.

**Sources:** [bridge/binja_mcp_bridge.py:138-145]()

### search_functions_by_name Tool

The `search_functions_by_name` tool filters the function list by a substring query. This enables rapid discovery of functions of interest without iterating through the entire function list.

**Tool signature:**
```python
@mcp.tool()
def search_functions_by_name(query: str, offset: int = 0, limit: int = 100) -> list
```

**Parameters:**
- `query`: Substring to match against function names (required)
- `offset`: Starting index for pagination
- `limit`: Maximum results to return

**HTTP mapping:** `GET /searchFunctions?query=<substring>&offset=<n>&limit=<m>`

**Sources:** [bridge/binja_mcp_bridge.py:526-534]()

### get_entry_points Tool

The `get_entry_points` tool retrieves the binary's entry point(s), which serve as the initial execution addresses. This is typically the starting point for program analysis.

**Tool signature:**
```python
@mcp.tool()
def get_entry_points() -> list
```

**Return format:** List of strings formatted as `<address>\t<name>`, where address is hexadecimal and name is the function name or "(unknown)".

**HTTP mapping:** `GET /entryPoints` returns JSON with an `entry_points` array containing objects with `address` and `name` fields.

**Sources:** [bridge/binja_mcp_bridge.py:147-160]()

## Function Decompilation

### decompile_function Tool

The `decompile_function` tool retrieves high-level decompiled C-like code for a specified function. This representation is based on Binary Ninja's High-Level Intermediate Language (HLIL) and includes both code and address annotations.

```mermaid
graph TB
    subgraph "MCP Bridge"
        DT["decompile_function(name)"]
        Helper["_active_filename()"]
        GetJSON["get_json('decompile', params)"]
    end
    
    subgraph "HTTP Server"
        Endpoint["/decompile endpoint"]
        BNEP["BinaryNinjaEndpoints.decompile_function"]
    end
    
    subgraph "Binary Operations"
        GetFunc["get_function_by_name_or_address"]
        HLIL["function.hlil"]
    end
    
    DT --> Helper
    DT --> GetJSON
    GetJSON --> Endpoint
    Endpoint --> BNEP
    BNEP --> GetFunc
    GetFunc --> HLIL
    
    HLIL -.->|"HLIL repr"| BNEP
    BNEP -.->|"JSON with 'decompiled' field"| GetJSON
    GetJSON -.->|"Formatted text"| DT
```

**Tool signature:**
```python
@mcp.tool()
def decompile_function(name: str) -> str
```

**Parameters:**
- `name`: Function name to decompile

**Return format:** String containing:
1. Header line: `File: <filename>`
2. Decompiled C-like code with address annotations

**HTTP mapping:** `GET /decompile?name=<function_name>` returns JSON with a `decompiled` field containing the formatted code.

**Error handling:** Returns JSON error object if function not found or decompilation fails. The bridge formats these as `Error: <message>`.

**Sources:** [bridge/binja_mcp_bridge.py:303-316]()

## Intermediate Language Retrieval

### get_il Tool

The `get_il` tool provides access to Binary Ninja's three intermediate language representations: HLIL (High-Level), MLIL (Medium-Level), and LLIL (Low-Level). Each representation offers different levels of abstraction, and SSA (Static Single Assignment) form is available for MLIL and LLIL.

**Tool signature:**
```python
@mcp.tool()
def get_il(name_or_address: str, view: str = "hlil", ssa: bool = False) -> str
```

**Parameters:**
- `name_or_address`: Function name or hex address (e.g., "0x401000")
- `view`: One of `"hlil"`, `"mlil"`, or `"llil"` (default: "hlil")
- `ssa`: Boolean indicating whether to request SSA form (default: False)

**IL view characteristics:**

| View | Abstraction Level | SSA Support | Use Case |
|------|-------------------|-------------|----------|
| HLIL | High (C-like) | No | Understanding program logic |
| MLIL | Medium | Yes | Data flow analysis, optimization |
| LLIL | Low (near-assembly) | Yes | Precise instruction semantics |

**HTTP mapping:** The tool constructs parameters based on the identifier format:
- Hex address (starts with "0x") or numeric: `GET /il?address=<addr>&view=<view>&ssa=<0|1>`
- Function name: `GET /il?name=<name>&view=<view>&ssa=<0|1>`

**Return format:** String containing:
1. Header line: `File: <filename>`
2. IL representation as text (one instruction per line)

**Sources:** [bridge/binja_mcp_bridge.py:318-340]()

### IL View Selection Flow

```mermaid
graph TD
    Input["get_il call"]
    ParseID["Parse name_or_address"]
    CheckHex{"Starts with '0x'<br/>or is digit?"}
    UseAddr["params['address'] = ident"]
    UseName["params['name'] = ident"]
    SetView["params['view'] = view"]
    SetSSA["params['ssa'] = int(ssa)"]
    HTTPReq["GET /il with params"]
    
    Input --> ParseID
    ParseID --> CheckHex
    CheckHex -->|Yes| UseAddr
    CheckHex -->|No| UseName
    UseAddr --> SetView
    UseName --> SetView
    SetView --> SetSSA
    SetSSA --> HTTPReq
```

**Sources:** [bridge/binja_mcp_bridge.py:326-332]()

## Assembly Retrieval

### fetch_disassembly Tool

The `fetch_disassembly` tool retrieves the disassembled assembly code for a function. This provides the lowest-level, most precise representation of the compiled code.

**Tool signature:**
```python
@mcp.tool()
def fetch_disassembly(name: str) -> str
```

**Parameters:**
- `name`: Function name to disassemble

**Return format:** String containing:
1. Header line: `File: <filename>`
2. Assembly instructions with addresses and mnemonics

**HTTP mapping:** `GET /assembly?name=<function_name>` returns JSON with an `assembly` field.

**Comparison with IL:**

```mermaid
graph LR
    Func["Binary Function"]
    ASM["Assembly<br/>(fetch_disassembly)"]
    LLIL["LLIL<br/>(get_il view=llil)"]
    MLIL["MLIL<br/>(get_il view=mlil)"]
    HLIL["HLIL<br/>(decompile_function)"]
    
    Func --> ASM
    Func --> LLIL
    LLIL --> MLIL
    MLIL --> HLIL
    
    style ASM fill:#f9f9f9
    style LLIL fill:#f0f0f0
    style MLIL fill:#e8e8e8
    style HLIL fill:#e0e0e0
```

**Sources:** [bridge/binja_mcp_bridge.py:342-355]()

## Function Address Resolution

### function_at Tool

The `function_at` tool resolves which function contains a given address. This is essential for navigating disassembly and understanding cross-references.

**Tool signature:**
```python
@mcp.tool()
def function_at(address: str) -> str
```

**Parameters:**
- `address`: Hexadecimal address (e.g., "0x401234")

**Return format:** Single string containing the function name that contains the address.

**HTTP mapping:** `GET /functionAt?address=<hex_address>`

**Use case example:** When analyzing a cross-reference or a data pointer, use `function_at` to determine the containing function before requesting decompilation or IL.

**Sources:** [bridge/binja_mcp_bridge.py:615-619]()

## Tool Request Pipeline

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Tool as "Code Analysis Tool"
    participant Helper as "Helper Functions"
    participant HTTP as "HTTP Transport"
    participant Server as "MCPServer"
    participant Ops as "BinaryOperations"
    
    LLM->>Tool: "decompile_function('main')"
    Tool->>Helper: "_active_filename()"
    Helper->>HTTP: "GET /status"
    HTTP-->>Helper: "JSON with filename"
    Helper-->>Tool: "File: binary.exe"
    
    Tool->>HTTP: "get_json('decompile', {'name': 'main'})"
    HTTP->>Server: "GET /decompile?name=main"
    Server->>Ops: "get_function_by_name_or_address('main')"
    Ops->>Ops: "Search functions"
    Ops-->>Server: "Function object"
    Server->>Ops: "function.hlil"
    Ops-->>Server: "HLIL representation"
    Server-->>HTTP: "JSON: {'decompiled': '...'}"
    HTTP-->>Tool: "Parsed JSON"
    Tool-->>LLM: "File: binary.exe\n\n<decompiled code>"
```

**Sources:** [bridge/binja_mcp_bridge.py:19-27](), [bridge/binja_mcp_bridge.py:56-93](), [bridge/binja_mcp_bridge.py:303-316]()

## Tool Parameter Reference

### Common Patterns

All code analysis tools follow consistent parameter conventions:

**Function identification:**
- By name: Pass function name as string (e.g., "main", "sub_401000")
- By address: Pass hex address as string (e.g., "0x401000")
- Tools automatically detect format and route to appropriate HTTP parameter

**Pagination parameters:**
- `offset`: Zero-based starting index
- `limit` or `count`: Maximum number of results
- Default values: offset=0, limit=100

**Timeout handling:**
- Short operations (function lists): 5-second timeout
- Long operations (decompilation, IL): No timeout (`timeout=None`)

**Error responses:**
- Tools check for `error` field in JSON responses
- HTTP errors (4xx/5xx) are converted to error strings
- Network failures return "Request failed: <exception>"

### Complete Tool Mapping Table

| MCP Tool | HTTP Endpoint | Key Parameters | Response Type | Timeout |
|----------|---------------|----------------|---------------|---------|
| `list_methods` | `/methods` | offset, limit | List of strings | 5s |
| `search_functions_by_name` | `/searchFunctions` | query, offset, limit | List of strings | 5s |
| `get_entry_points` | `/entryPoints` | None | List of strings | 5s |
| `decompile_function` | `/decompile` | name | String (formatted) | None |
| `get_il` | `/il` | name/address, view, ssa | String (formatted) | None |
| `fetch_disassembly` | `/assembly` | name | String (formatted) | None |
| `function_at` | `/functionAt` | address | String | 5s |

**Sources:** [bridge/binja_mcp_bridge.py:30-54](), [bridge/binja_mcp_bridge.py:56-116](), [bridge/binja_mcp_bridge.py:138-620]()

## Integration with Binary Operations

The code analysis tools delegate to the `BinaryOperations` class for actual Binary Ninja API interaction. The key integration points are:

**Function resolution:** [plugin/binary_operations.py]() implements `get_function_by_name_or_address()` which handles:
- Function name lookup via `bv.functions` iteration
- Address-based lookup via `bv.get_function_at()`
- Hex string to integer conversion
- Auto-named function detection (e.g., "sub_401000")

**IL generation:** Binary Ninja's function objects expose IL properties:
- `function.hlil`: High-Level IL view
- `function.mlil` / `function.mlil.ssa`: Medium-Level IL and SSA form
- `function.llil` / `function.llil.ssa`: Low-Level IL and SSA form

**Assembly generation:** Accessed via `function.instructions` iterator, formatted with addresses and mnemonics.

**Sources:** [plugin/binary_operations.py](), README context about BinaryOperations

---

# Page: Type System Tools

# Type System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This page documents the MCP tools provided by the bridge for interacting with Binary Ninja's type system. These tools enable LLM clients to define custom types, query existing types, retrieve type information, and apply types to variables and functions.

For information about the HTTP endpoints that these tools use, see [Type System Endpoints](#5.4). For cross-reference operations on types, see the related tools documented in [Code Analysis Tools](#4.3). For the overall bridge architecture and tool decoration pattern, see [Bridge Architecture](#4.1).

## Overview

The type system tools in the MCP bridge provide comprehensive access to Binary Ninja's type database. These tools are exposed through the FastMCP framework and translate type-related operations into HTTP requests to the Binary Ninja plugin server. The type system is central to reverse engineering workflows, as it enables:

- **Type Definition**: Creating new types (structs, enums, unions, typedefs) from C declarations
- **Type Querying**: Searching and listing types in the database
- **Type Information**: Retrieving detailed information about existing types
- **Type Application**: Applying types to variables and function signatures

All type system tools operate on the currently active binary selected via `select_binary()`. The tools support pagination for listing operations and include filtering capabilities for search operations.

**Sources**: [bridge/binja_mcp_bridge.py:1-810](), [README.md:126-180]()

## Type System Architecture

```mermaid
graph TB
    subgraph "MCP Tools Layer"
        DefineTools["define_types()<br/>declare_c_type()"]
        QueryTools["list_local_types()<br/>search_types()"]
        InfoTools["get_user_defined_type()<br/>get_type_info()"]
        ApplyTools["set_local_variable_type()"]
    end
    
    subgraph "HTTP Translation Layer"
        DefineEP["/defineTypes<br/>/declareCType"]
        QueryEP["/localTypes<br/>/searchTypes"]
        InfoEP["/getUserDefinedType<br/>/getTypeInfo"]
        ApplyEP["/setLocalVariableType"]
    end
    
    subgraph "Binary Ninja Type System"
        TypeContainer["user_type_container"]
        TypeDB["Type Database"]
        Variables["Variable Types"]
        Functions["Function Signatures"]
    end
    
    DefineTools -->|"get_json()"| DefineEP
    QueryTools -->|"safe_get()"| QueryEP
    InfoTools -->|"get_json()"| InfoEP
    ApplyTools -->|"get_json()"| ApplyEP
    
    DefineEP --> TypeContainer
    QueryEP --> TypeDB
    InfoEP --> TypeDB
    ApplyEP --> Variables
    ApplyEP --> Functions
    
    TypeContainer --> TypeDB
```

This diagram illustrates the flow from MCP tool invocations through HTTP endpoints to Binary Ninja's type system. Type definitions are added to the `user_type_container`, queries access the type database, and type applications modify variable and function signature types.

**Sources**: [bridge/binja_mcp_bridge.py:237-799]()

## Tool Reference Table

The following table maps each type system tool to its corresponding HTTP endpoint and primary use case:

| MCP Tool | HTTP Endpoint | Purpose | Response Format |
|----------|---------------|---------|-----------------|
| `define_types()` | `/defineTypes` | Define multiple types from C code string | List of type names or error |
| `declare_c_type()` | `/declareCType` | Define single type from C declaration | JSON with defined type names |
| `list_local_types()` | `/localTypes` | List all types with pagination | Line-delimited type list |
| `search_types()` | `/searchTypes` | Search types by substring | Filtered line-delimited list |
| `get_user_defined_type()` | `/getUserDefinedType` | Get type definition string | Raw type definition text |
| `get_type_info()` | `/getTypeInfo` | Get detailed type information | JSON with kind, members, declaration |
| `set_local_variable_type()` | `/setLocalVariableType` | Apply type to local variable | Status JSON with applied type |

**Sources**: [bridge/binja_mcp_bridge.py:237-799](), [README.md:126-180]()

## Type Definition Tools

### define_types

Defines one or more types from a C code string containing struct, enum, union, or typedef declarations. This tool accepts multi-line C code and parses it to extract type definitions.

**Function**: `define_types(c_code: str) -> str` [bridge/binja_mcp_bridge.py:237-249]()

**Parameters**:
- `c_code`: String containing C-style type declarations

**HTTP Endpoint**: `GET /defineTypes?cCode=<encoded_c_code>`

**Response**: Returns a string listing the defined type names (e.g., "Defined types: MyStruct, MyEnum") or an error message.

**Example Declaration**:
```c
struct FileHeader {
    uint32_t magic;
    uint32_t version;
    uint64_t offset;
};

enum FileType {
    TYPE_EXECUTABLE = 1,
    TYPE_LIBRARY = 2
};
```

**Error Handling**: The tool checks for the presence of an "error" key in the response dictionary. If present, it returns a formatted error string. The tool normalizes list and tuple responses to comma-separated strings.

**Sources**: [bridge/binja_mcp_bridge.py:237-249]()

### declare_c_type

Creates or updates a single local type from a C declaration. This is a more focused version of `define_types()` that handles one type at a time and provides detailed feedback about the defined type.

**Function**: `declare_c_type(c_declaration: str) -> str` [bridge/binja_mcp_bridge.py:770-782]()

**Parameters**:
- `c_declaration`: Single C-style type declaration string

**HTTP Endpoint**: `GET /declareCType?declaration=<encoded_declaration>`

**Response**: Returns a formatted string indicating the count and names of defined types (e.g., "Declared types (1): MyStruct") or an error message.

**Implementation Details**: The tool extracts the `defined_types` dictionary from the response and joins the type names. The response includes a `count` field indicating how many types were successfully defined.

**Sources**: [bridge/binja_mcp_bridge.py:770-782]()

## Type Querying Tools

### list_local_types

Lists all local types in the current binary's type database with pagination support. Returns type names, kinds (struct/enum/union/typedef), and declarations.

**Function**: `list_local_types(offset: int = 0, count: int = 200, include_libraries: bool = False) -> list` [bridge/binja_mcp_bridge.py:463-467]()

**Parameters**:
- `offset`: Starting index for pagination (default: 0)
- `count`: Maximum number of types to return (default: 200)
- `include_libraries`: Whether to include library types (default: False)

**HTTP Endpoint**: `GET /localTypes?offset=<n>&limit=<m>&includeLibraries=<0|1>`

**Response**: Returns a list of strings, each representing one type with its name, kind, and declaration.

**Usage Pattern**: For large type databases, use pagination by incrementing `offset` by `count` in successive calls until an empty list is returned.

**Sources**: [bridge/binja_mcp_bridge.py:463-467]()

### search_types

Searches the type database for types whose name or declaration contains the specified substring. Supports pagination and optional library type inclusion.

**Function**: `search_types(query: str, offset: int = 0, count: int = 200, include_libraries: bool = False) -> list` [bridge/binja_mcp_bridge.py:470-474]()

**Parameters**:
- `query`: Substring to search for in type names and declarations
- `offset`: Starting index for pagination (default: 0)
- `count`: Maximum results to return (default: 200)
- `include_libraries`: Whether to search library types (default: False)

**HTTP Endpoint**: `GET /searchTypes?query=<substr>&offset=<n>&limit=<m>&includeLibraries=<0|1>`

**Response**: Returns a filtered list of type strings matching the query.

**Use Cases**:
- Finding all types containing "File" in their name or declaration
- Locating struct definitions with specific field names
- Identifying enum types with certain value patterns

**Sources**: [bridge/binja_mcp_bridge.py:470-474]()

## Type Information Retrieval

### get_user_defined_type

Retrieves the definition string for a user-defined type by name. Returns the raw type definition as it appears in the type database.

**Function**: `get_user_defined_type(type_name: str) -> str` [bridge/binja_mcp_bridge.py:622-626]()

**Parameters**:
- `type_name`: Name of the type (struct, enum, union, or typedef)

**HTTP Endpoint**: `GET /getUserDefinedType?name=<type_name>`

**Response**: Returns the raw definition string or an error message if the type is not found.

**Format**: The response is a plain text representation of the type definition as stored in Binary Ninja's type container.

**Sources**: [bridge/binja_mcp_bridge.py:622-626]()

### get_type_info

Resolves a type name and returns comprehensive information including its declaration, kind (struct/enum/union/typedef), members (for structs), fields with offsets, and enum values.

**Function**: `get_type_info(type_name: str) -> str` [bridge/binja_mcp_bridge.py:697-707]()

**Parameters**:
- `type_name`: Name of the type to query

**HTTP Endpoint**: `GET /getTypeInfo?name=<type_name>`

**Response**: Returns a JSON string containing:
- `declaration`: Full C-style declaration
- `kind`: Type category (struct, enum, union, typedef)
- `members`: List of struct/union members with types and offsets
- `values`: Enum member names and values

**Output Format**: The tool uses `json.dumps()` with `indent=2` and `ensure_ascii=False` to produce human-readable JSON output.

**Error Handling**: If the response contains an "error" key, it returns a formatted error string. Transport errors return "Error: no response".

**Sources**: [bridge/binja_mcp_bridge.py:697-707]()

## Type Application Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Tool as "set_local_variable_type()"
    participant Bridge as "get_json()"
    participant HTTP as "HTTP Endpoint"
    participant BN as "Binary Ninja API"
    
    LLM->>Tool: "set_local_variable_type(<br/>function_address='0x401000',<br/>variable_name='buffer',<br/>new_type='char[256]')"
    
    Tool->>Bridge: "endpoint='setLocalVariableType'<br/>params={'functionAddress': '0x401000',<br/>'variableName': 'buffer',<br/>'newType': 'char[256]'}"
    
    Bridge->>HTTP: "GET /setLocalVariableType?<br/>functionAddress=0x401000&<br/>variableName=buffer&<br/>newType=char[256]"
    
    HTTP->>BN: "Parse type string<br/>Locate function and variable<br/>Apply type"
    
    BN-->>HTTP: "{'status': 'ok',<br/>'function': 'sub_401000',<br/>'variable': 'buffer',<br/>'applied_type': 'char[256]'}"
    
    HTTP-->>Bridge: "JSON response"
    Bridge-->>Tool: "Parsed dictionary"
    
    Tool-->>LLM: "'Retyped buffer in sub_401000<br/>to char[256]'"
```

This sequence diagram illustrates the flow when applying a type to a local variable. The tool constructs parameters, the bridge translates to HTTP, and the response is formatted into a user-friendly message.

**Sources**: [bridge/binja_mcp_bridge.py:785-799]()

## Type Application Tools

### set_local_variable_type

Applies a type to a local variable within a function. This modifies the variable's type in Binary Ninja's database and affects decompilation output.

**Function**: `set_local_variable_type(function_address: str, variable_name: str, new_type: str) -> str` [bridge/binja_mcp_bridge.py:785-799]()

**Parameters**:
- `function_address`: Hexadecimal address of the function containing the variable
- `variable_name`: Name of the variable to retype
- `new_type`: C-style type string to apply

**HTTP Endpoint**: `GET /setLocalVariableType?functionAddress=<addr>&variableName=<name>&newType=<type>`

**Response Handling**:
- **Success**: Returns formatted string "Retyped {variable} in {function} to {applied_type}"
- **Error**: Returns "Error: {error_message}"
- **No Response**: Returns "Error: no response"

**Type String Format**: The `new_type` parameter accepts any valid C type string including:
- Basic types: `int`, `char`, `void*`
- Array types: `char[256]`, `int[10]`
- Pointer types: `struct MyStruct*`
- User-defined types: Type names must exist in the type database

**Implementation**: The tool constructs a parameter dictionary and calls `get_json()` with a timeout of None, allowing complex type parsing operations to complete. It checks for a `status` field of "ok" in the response to determine success.

**Sources**: [bridge/binja_mcp_bridge.py:785-799]()

## Helper Function: get_json

All type system tools that return structured data use the `get_json()` helper function for HTTP communication and response parsing.

**Function**: `get_json(endpoint: str, params: dict = None, timeout: float | None = 5)` [bridge/binja_mcp_bridge.py:56-93]()

**Behavior**:
- Constructs URL with query parameters from `params` dictionary
- Sets response encoding to UTF-8
- Attempts to parse JSON from response body regardless of HTTP status code
- On success (2xx): Returns parsed JSON data
- On error (4xx/5xx): Returns parsed error JSON if available, otherwise synthesizes error dictionary with `error` and `status` fields
- On transport failure: Returns `{"error": "Request failed: <exception>"}` dictionary

**Error Normalization**: The function ensures all error responses include an "error" field for consistent LLM processing. This prevents tools from needing to handle multiple error response formats.

**Sources**: [bridge/binja_mcp_bridge.py:56-93]()

## Type System Cross-References

While documented separately under cross-reference tools, several MCP tools specifically target type-related cross-references:

| Tool | Endpoint | Purpose |
|------|----------|---------|
| `get_xrefs_to_field()` | `/getXrefsToField` | Find code references to struct/union fields |
| `get_xrefs_to_struct()` | `/getXrefsToStruct` | Find usage of struct type |
| `get_xrefs_to_type()` | `/getXrefsToType` | Find all references to a type |
| `get_xrefs_to_enum()` | `/getXrefsToEnum` | Find enum value usages |
| `get_xrefs_to_union()` | `/getXrefsToUnion` | Find union type usages |

These tools are implemented in [bridge/binja_mcp_bridge.py:637-670]() and complement type definition and querying by enabling analysis of type usage throughout the binary.

**Sources**: [bridge/binja_mcp_bridge.py:637-670]()

## Common Usage Patterns

### Pattern 1: Progressive Type Definition

1. Define types using `define_types()` with multiple declarations
2. Query defined types with `list_local_types()` to verify creation
3. Retrieve detailed information with `get_type_info()` for specific types
4. Apply types to variables using `set_local_variable_type()`
5. Find usage with `get_xrefs_to_type()` to verify application

### Pattern 2: Type Search and Refinement

1. Use `search_types()` to find types matching a pattern
2. Retrieve full definition with `get_user_defined_type()`
3. Modify definition and redefine with `declare_c_type()`
4. Verify changes with `get_type_info()`

### Pattern 3: Batch Type Operations

1. List all types with `list_local_types()` using pagination
2. Filter types client-side or use `search_types()` for server-side filtering
3. Process types in batches to avoid timeout issues
4. Apply types to multiple variables in sequence

**Sources**: [bridge/binja_mcp_bridge.py:237-799]()

## Error Handling

All type system tools implement consistent error handling patterns:

### Response Validation

Tools check for response validity and presence of expected fields:
- `if not data:` returns "Error: no response"
- `if "error" in data:` returns formatted error string
- Missing expected fields return descriptive error messages

### Type Parsing Errors

Type definition tools (`define_types()`, `declare_c_type()`) return server-side parsing errors when:
- C syntax is invalid
- Type references are undefined
- Type conflicts exist in the database

### Variable Type Application Errors

`set_local_variable_type()` may fail with errors such as:
- Function not found at specified address
- Variable name not found in function
- Type string parsing failure
- Type compatibility issues

**Sources**: [bridge/binja_mcp_bridge.py:237-799]()

## Integration with Binary Operations

The type system tools operate through the HTTP endpoints defined in the Binary Ninja plugin. These endpoints are implemented in the `BinaryNinjaEndpoints` and `BinaryOperations` classes. Type operations interact with:

- **Binary Ninja Type Container**: The `user_type_container` accessed via `bv.types`
- **Type Parser**: Binary Ninja's C parser for type string interpretation
- **Variable Database**: Function-local variable information including types
- **Symbol System**: Type information for global data variables

For implementation details of these endpoints, see [Type System Endpoints](#5.4). For the underlying operations layer, see [BinaryOperations](#6.4).

**Sources**: [bridge/binja_mcp_bridge.py:1-810]()

---

# Page: Data Inspection Tools

# Data Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This page documents the data inspection tools provided by the MCP bridge for examining raw memory, data declarations, strings, and numeric values in loaded binaries. These tools enable LLM clients to read and interpret binary data without requiring decompilation.

For function-level analysis and decompilation, see [Code Analysis Tools](#4.3). For type system operations, see [Type System Tools](#4.4). For the underlying HTTP API details, see [Data and Memory Endpoints](#5.3).

**Sources:** [bridge/binja_mcp_bridge.py:1-810]()

## Tool Overview

The data inspection category provides nine MCP tools organized into four functional groups:

| Tool | Lines | Purpose |
|------|-------|---------|
| `hexdump_address` | 260-267 | Raw hexdump at memory address |
| `hexdump_data` | 270-278 | Hexdump of named data symbol |
| `get_data_decl` | 282-300 | C-style declaration with hexdump |
| `list_data_items` | 518-522 | List all defined data variables |
| `list_strings` | 449-453 | Paginated string listing |
| `list_strings_filter` | 456-460 | Filtered string search |
| `list_all_strings` | 477-499 | Aggregate all strings (no pagination) |
| `format_value` | 674-679 | Convert and annotate value at address |
| `convert_number` | 682-694 | Multi-format number conversion |

**Sources:** [bridge/binja_mcp_bridge.py:260-694]()

## Tool to Endpoint Mapping

```mermaid
graph TB
    subgraph "MCP Tools"
        hexdump_address["hexdump_address(address, length)"]
        hexdump_data["hexdump_data(name_or_address, length)"]
        get_data_decl["get_data_decl(name_or_address, length)"]
        list_data_items["list_data_items(offset, limit)"]
        list_strings["list_strings(offset, count)"]
        list_strings_filter["list_strings_filter(offset, count, filter)"]
        list_all_strings["list_all_strings(batch_size)"]
        format_value["format_value(address, text, size)"]
        convert_number["convert_number(text, size)"]
    end
    
    subgraph "HTTP Endpoints"
        hexdump["/hexdump?address=&length="]
        hexdumpByName["/hexdumpByName?name=&length="]
        getDataDecl["/getDataDecl?name=|address=&length="]
        data["/data?offset=&limit=&length="]
        strings["/strings?offset=&limit="]
        strings_filter["/strings/filter?offset=&limit=&filter="]
        formatValue["/formatValue?address=&text=&size="]
        convertNumber["/convertNumber?text=&size="]
    end
    
    hexdump_address --> hexdump
    hexdump_data --> hexdumpByName
    hexdump_data --> hexdump
    get_data_decl --> getDataDecl
    list_data_items --> data
    list_strings --> strings
    list_strings_filter --> strings_filter
    list_all_strings --> strings
    format_value --> formatValue
    convert_number --> convertNumber
```

**Sources:** [bridge/binja_mcp_bridge.py:260-694](), [README.md:188-202]()

## Memory Inspection Tools

### hexdump_address

Produces a text hexdump starting at a specific memory address. The `length` parameter controls how many bytes to read.

**Function signature:** `hexdump_address(address: str, length: int = -1) -> str`

**Parameters:**
- `address` (str): Memory address in hexadecimal (e.g., `"0x401000"`)
- `length` (int): Number of bytes to read. When `length < 0`, reads the exact defined size if available

**Returns:** Text hexdump formatted with address offsets and ASCII representation

**Implementation details:**
- Maps to `/hexdump` endpoint via `get_text()` helper
- Uses `timeout=None` for potentially large reads
- Parameter `length` is optional; omitted when `-1`

**Sources:** [bridge/binja_mcp_bridge.py:260-267]()

### hexdump_data

Produces a hexdump for a data symbol identified by name or address. Automatically detects whether the identifier is an address (starts with `"0x"`) or a symbol name.

**Function signature:** `hexdump_data(name_or_address: str, length: int = -1) -> str`

**Parameters:**
- `name_or_address` (str): Data symbol name or hexadecimal address
- `length` (int): Number of bytes to read. When `length < 0`, reads exact defined size

**Symbol name recognition:**
- Standard names: user-defined labels
- Auto-generated labels: `data_<hex>`, `byte_<hex>`, `word_<hex>`, `dword_<hex>`, `qword_<hex>`, `off_<hex>`, `unk_<hex>`
- Plain addresses: any string starting with `"0x"`

**Implementation details:**
- Delegates to `hexdump_address()` if identifier starts with `"0x"`
- Otherwise maps to `/hexdumpByName` endpoint
- Shares same `length < 0` exact-size semantics

**Sources:** [bridge/binja_mcp_bridge.py:270-278](), [README.md:189]()

## Data Declaration Tools

### get_data_decl

Returns both a C-style declaration and hexdump for a data symbol, providing LLM-friendly output that combines type information with raw data.

**Function signature:** `get_data_decl(name_or_address: str, length: int = -1) -> str`

**Parameters:**
- `name_or_address` (str): Data symbol name or address
- `length` (int): Bytes to read; `-1` for exact defined size

**Returns:** Multi-line string containing:
1. Declaration header with address and name
2. C-like declaration (when type is known)
3. Hexdump section

**Output format example:**
```
Declaration (0x404000 global_config):
struct config_t global_config;

Hexdump:
0x404000: 01 00 00 00 10 00 00 00  |........|
0x404008: 00 00 00 00 00 00 00 00  |........|
```

**Implementation details:**
- Maps to `/getDataDecl` endpoint
- Receives JSON response with fields: `address`, `name`, `size`, `type`, `decl`, `hexdump`
- Formats multi-section output for readability
- Handles both named symbols and raw addresses

**Sources:** [bridge/binja_mcp_bridge.py:282-300](), [README.md:187]()

### list_data_items

Lists all defined data variables with pagination support.

**Function signature:** `list_data_items(offset: int = 0, limit: int = 100) -> list`

**Parameters:**
- `offset` (int): Starting index for pagination
- `limit` (int): Maximum items to return

**Returns:** List of strings, each representing one data item with address, name, and preview

**Implementation details:**
- Maps to `/data` endpoint with `offset` and `limit` query parameters
- Server-side controls preview length (exact defined size by default)
- Use multiple calls to paginate through large data sections

**Sources:** [bridge/binja_mcp_bridge.py:518-522](), [README.md:194]()

## String Extraction Tools

```mermaid
graph LR
    subgraph "MCP Layer"
        list_strings["list_strings(offset, count)"]
        list_strings_filter["list_strings_filter(offset, count, filter)"]
        list_all_strings["list_all_strings(batch_size)"]
    end
    
    subgraph "HTTP Layer"
        strings_endpoint["/strings"]
        strings_filter_endpoint["/strings/filter"]
    end
    
    subgraph "String Processing"
        paginated["Paginated Response<br/>{strings: [...], total: N}"]
        aggregation["Batch Aggregation Loop"]
        formatting["Format: addr\\tlength\\ttype\\tvalue"]
    end
    
    list_strings --> strings_endpoint
    list_strings_filter --> strings_filter_endpoint
    list_all_strings --> aggregation
    
    strings_endpoint --> paginated
    strings_filter_endpoint --> paginated
    aggregation --> strings_endpoint
    
    paginated --> formatting
    aggregation --> formatting
```

**Sources:** [bridge/binja_mcp_bridge.py:449-499]()

### list_strings

Retrieves strings from the binary database with pagination support.

**Function signature:** `list_strings(offset: int = 0, count: int = 100) -> list`

**Parameters:**
- `offset` (int): Starting index
- `count` (int): Maximum strings to return

**Returns:** List of tab-separated strings with format: `address\tlength\ttype\tvalue`

**String types:** `AsciiString`, `Utf16String`, `Utf8String`, etc.

**Implementation details:**
- Maps to `/strings` endpoint
- Uses `timeout=None` for potentially slow string discovery
- Returns raw response lines from `safe_get()`

**Sources:** [bridge/binja_mcp_bridge.py:449-453](), [README.md:201]()

### list_strings_filter

Searches for strings matching a substring filter with pagination.

**Function signature:** `list_strings_filter(offset: int = 0, count: int = 100, filter: str = "") -> list`

**Parameters:**
- `offset` (int): Starting index
- `count` (int): Maximum strings to return
- `filter` (str): Substring to match (case-sensitive)

**Returns:** List of matching strings in same format as `list_strings`

**Implementation details:**
- Maps to `/strings/filter` endpoint
- Filter applied server-side for efficiency
- Uses `timeout=None` for potentially large result sets

**Sources:** [bridge/binja_mcp_bridge.py:456-460](), [README.md:202]()

### list_all_strings

Aggregates all strings across multiple pages, eliminating the need for manual pagination.

**Function signature:** `list_all_strings(batch_size: int = 500) -> list`

**Parameters:**
- `batch_size` (int): Number of strings per HTTP request (default: 500)

**Returns:** Complete list of all strings in the binary

**Implementation details:**
- Uses `get_json()` to retrieve paginated responses
- Loops until response contains fewer items than `batch_size`
- Parses JSON objects with fields: `address`, `length`, `type`, `value`
- Formats each string as tab-separated line
- No timeout limit on individual requests

**Pagination logic:**
```python
offset = 0
while True:
    data = get_json("strings", {"offset": offset, "limit": batch_size})
    items = data.get("strings", [])
    if not items or len(items) < batch_size:
        break
    offset += batch_size
```

**Sources:** [bridge/binja_mcp_bridge.py:477-499]()

## Value Conversion Tools

### format_value

Converts a numeric or string value to multiple representations and adds a comment at the specified address in Binary Ninja.

**Function signature:** `format_value(address: str, text: str, size: int = 0) -> list`

**Parameters:**
- `address` (str): Memory address in hexadecimal
- `text` (str): Value to convert (decimal, hex, string, etc.)
- `size` (int): Size hint in bytes (0 for auto-detection)

**Returns:** List containing conversion results and confirmation

**Side effect:** Creates a comment at `address` with hex/decimal/literal representations

**Implementation details:**
- Maps to `/formatValue` endpoint
- Uses `timeout=None` for processing
- Comment persists in Binary Ninja workspace

**Sources:** [bridge/binja_mcp_bridge.py:674-679](), [README.md:185]()

### convert_number

Converts numbers between multiple representations without modifying the Binary Ninja workspace.

**Function signature:** `convert_number(text: str, size: int = 0) -> str`

**Parameters:**
- `text` (str): Value to convert
- `size` (int): Size hint in bytes

**Supported input formats:**
- Decimal: `123`, `-42`
- Hexadecimal: `0x7b`, `7Bh`
- Binary: `0b1111011`
- Octal: `0o173`
- Character: `'A'`
- String: `"ABC"` with escape sequences like `\x41`

**Returns:** JSON string with conversion results including:
- Hexadecimal and decimal representations
- Little-endian and big-endian byte sequences
- C character literals
- C string literals
- Binary and octal representations

**Implementation details:**
- Maps to `/convertNumber` endpoint
- Returns JSON via `get_json()` helper
- Formats with `json.dumps()` for readability
- Uses `timeout=None` for processing

**Sources:** [bridge/binja_mcp_bridge.py:682-694]()

## Request Flow for Data Inspection

```mermaid
sequenceDiagram
    participant LLM as LLM Client
    participant Tool as MCP Tool
    participant Helper as get_text/get_json
    participant HTTP as HTTP Endpoint
    participant BinOps as BinaryOperations
    participant BV as BinaryView
    
    LLM->>Tool: hexdump_data("global_data", -1)
    
    Tool->>Tool: Check if starts with "0x"
    
    alt Address format
        Tool->>Helper: get_text("hexdump", params)
    else Symbol name
        Tool->>Helper: get_text("hexdumpByName", params)
    end
    
    Helper->>HTTP: GET with address/name + length
    HTTP->>BinOps: Resolve symbol to address
    BinOps->>BV: Get DataVariable
    BV-->>BinOps: DataVariable object
    
    BinOps->>BinOps: Determine read size
    Note over BinOps: length < 0 uses defined size
    
    BinOps->>BV: read(address, size)
    BV-->>BinOps: Raw bytes
    
    BinOps->>BinOps: Format hexdump
    BinOps-->>HTTP: Formatted text
    HTTP-->>Helper: HTTP 200 + text body
    Helper-->>Tool: Hexdump string
    Tool-->>LLM: Formatted hexdump
```

**Sources:** [bridge/binja_mcp_bridge.py:260-300]()

## Common Usage Patterns

### Pattern 1: Inspect Data Variable

To examine a known data variable with type information:

1. Use `get_data_decl("variable_name", -1)` to get declaration and hexdump
2. If type is incomplete, use `hexdump_data()` with explicit length
3. Use `format_value()` to add annotations if needed

### Pattern 2: Search and Extract Strings

For string-based analysis:

1. Use `list_strings_filter(0, 50, "password")` to search for specific strings
2. If more comprehensive, use `list_all_strings()` to aggregate all strings
3. Cross-reference addresses with code using cross-reference tools

### Pattern 3: Analyze Unknown Data

For unknown memory regions:

1. Start with `hexdump_address()` for raw inspection
2. Use `convert_number()` to interpret specific values
3. Define types with Type System Tools (see [Type System Tools](#4.4))
4. Re-inspect with `get_data_decl()` after type application

### Pattern 4: Value Annotation Workflow

For documenting specific values:

1. Use `convert_number()` to explore representations
2. Use `format_value()` to add persistent comment with interpretations
3. Verify with `get_comment()` from naming tools

**Sources:** [bridge/binja_mcp_bridge.py:260-694](), [README.md:129-180]()

## Length Parameter Semantics

The `length` parameter appears in three data inspection tools with special semantics:

| Value | Behavior |
|-------|----------|
| `length > 0` | Read exactly `length` bytes from address |
| `length == 0` | Read 0 bytes (effectively no-op) |
| `length < 0` | Read the exact defined size if DataVariable exists, otherwise use heuristic |

**Defined size resolution:**
- For named data symbols, Binary Ninja tracks declared size via DataVariable
- For raw addresses without definitions, server may apply heuristics
- When no definition exists, `length < 0` may return error or empty result

**Use cases:**
- `length=-1`: Preferred for reading complete defined data items
- `length=256`: Useful for fixed-size buffers regardless of type
- `length=0`: Can be used to check if data exists without reading

**Sources:** [bridge/binja_mcp_bridge.py:260-300](), [README.md:187-189]()

## Error Handling

All data inspection tools use the bridge's standard error handling:

### Network Errors
- Connection failures return: `"Request failed: <exception>"`
- Timeout errors (when timeout is set) return connection error

### HTTP Errors
- 400 errors: Invalid parameters or address out of range
- 404 errors: Symbol not found or no binary loaded
- 500 errors: Internal Binary Ninja API errors

### Response Formats
- Text endpoints (`hexdump_*`): Return error string directly
- JSON endpoints (`get_data_decl`, `list_*`): Return dict with `"error"` field
- Conversion tools: Return JSON with error details

**Error propagation:** All errors are surfaced to LLM clients as readable strings, not exceptions.

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document provides a complete reference for the HTTP API endpoints exposed by the Binary Ninja MCP plugin. These endpoints run on `localhost:9009` by default and provide direct programmatic access to Binary Ninja's analysis capabilities.

For information about the MCP bridge tools that wrap these endpoints for LLM clients, see [MCP Bridge Reference](#4). For details about the underlying implementation and request handling, see [HTTP Server Layer](#3.3).

---

## Endpoint Overview

The HTTP API is implemented by the `MCPRequestHandler` class in [plugin/server/http_server.py]() and organized into the following categories:

```mermaid
graph TB
    subgraph "HTTP Server (localhost:9009)"
        Handler["MCPRequestHandler"]
        
        subgraph "Function Analysis"
            Decompile["/decompile"]
            IL["/il"]
            Assembly["/assembly"]
            SearchFunc["/searchFunctions"]
        end
        
        subgraph "Data & Memory"
            Hexdump["/hexdump"]
            HexdumpByName["/hexdumpByName"]
            GetDataDecl["/getDataDecl"]
            Data["/data"]
            Strings["/strings"]
            AllStrings["/allStrings"]
        end
        
        subgraph "Type System"
            LocalTypes["/localTypes"]
            SearchTypes["/searchTypes"]
            GetTypeInfo["/getTypeInfo"]
            DefineTypes["/defineTypes"]
            DeclareCType["/declareCType"]
            GetUserDefinedType["/getUserDefinedType"]
        end
        
        subgraph "Cross-References"
            XrefsTo["/getXrefsTo"]
            XrefsField["/getXrefsToField"]
            XrefsStruct["/getXrefsToStruct"]
            XrefsType["/getXrefsToType"]
            XrefsEnum["/getXrefsToEnum"]
            XrefsUnion["/getXrefsToUnion"]
        end
        
        subgraph "Binary Management"
            Status["/status"]
            Binaries["/binaries"]
            SelectBinary["/selectBinary"]
            EntryPoints["/entryPoints"]
        end
        
        subgraph "Naming & Comments"
            RenameFunction["/rename/function"]
            RenameData["/rename/data"]
            RenameVariable["/renameVariable"]
            RenameVariables["/renameVariables"]
            Comment["/comment"]
            FunctionComment["/comment/function"]
        end
        
        Handler --> Decompile
        Handler --> IL
        Handler --> Assembly
        Handler --> Hexdump
        Handler --> LocalTypes
        Handler --> XrefsTo
        Handler --> Status
        Handler --> RenameFunction
    end
```

**Sources:** [plugin/server/http_server.py:223-2064]()

### Common Request Patterns

All endpoints follow consistent conventions:

| Aspect | Convention |
|--------|-----------|
| **Base URL** | `http://localhost:9009` |
| **Content-Type** | `application/json` for responses |
| **Address Format** | Hexadecimal with `0x` prefix or decimal |
| **Error Responses** | JSON with `error` field and HTTP status 4xx/5xx |
| **Pagination** | `offset` and `limit` (or `count`) parameters |

### Request Flow Through Components

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Handler as "MCPRequestHandler"
    participant Endpoints as "BinaryNinjaEndpoints"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    Client->>Handler: "GET /decompile?name=main"
    Handler->>Handler: "_check_binary_loaded()"
    Handler->>Handler: "_parse_query_params()"
    Handler->>Handler: "_handle_decompile('main')"
    Handler->>BinOps: "get_function_info('main')"
    BinOps->>BN: "Query function object"
    BN-->>BinOps: "Function object"
    Handler->>BinOps: "decompile_function('main')"
    BinOps->>BN: "Get HLIL representation"
    BN-->>BinOps: "HLIL code"
    BinOps-->>Handler: "Formatted decompilation"
    Handler->>Handler: "_send_json_response()"
    Handler-->>Client: "JSON response"
```

**Sources:** [plugin/server/http_server.py:14-70](), [plugin/server/http_server.py:216-222]()

---

## Function Analysis Endpoints

These endpoints provide access to function-level analysis capabilities including decompilation, intermediate language representations, and assembly code.

### `/decompile` - Decompile Function

Retrieve the high-level IL (HLIL) decompilation of a function.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name or hex address |

**Example Request:**
```
GET /decompile?name=main
GET /decompile?name=0x401000
```

**Response Format:**
```json
{
  "decompiled": "int32_t main(int32_t argc, char** argv) {\n  ...\n}",
  "function": {
    "name": "main",
    "address": "0x401000",
    "size": 256
  }
}
```

**Error Response:**
```json
{
  "error": "Function not found",
  "requested_name": "nonexistent",
  "available_functions": ["main", "sub_401100", ...]
}
```

**Sources:** [plugin/server/http_server.py:663-674](), [plugin/server/http_server.py:1633-1683]()

---

### `/il` - Get Intermediate Language

Retrieve IL representation in HLIL, MLIL, or LLIL formats, with optional SSA form.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `functionName`, or `address` | Yes | Function identifier |
| `view` or `il` | No | IL view: `hlil`, `mlil`, or `llil` (default: `hlil`) |
| `ssa` or `isSSA` | No | Enable SSA form: `0`, `1`, `true`, `false` (default: `0`) |

**Example Request:**
```
GET /il?name=main&view=mlil&ssa=1
GET /il?address=0x401000&view=llil
```

**Response Format:**
```json
{
  "il": "0 @ 00401000  rax = arg1...",
  "function": {
    "name": "main",
    "address": "0x401000"
  },
  "view": "mlil",
  "ssa": true
}
```

**Sources:** [plugin/server/http_server.py:732-791]()

---

### `/assembly` - Get Assembly Code

Retrieve the assembly language representation of a function.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name or address |

**Example Request:**
```
GET /assembly?name=main
```

**Response Format:**
```json
{
  "assembly": "push rbp\nmov rbp, rsp\n...",
  "function": {
    "name": "main",
    "address": "0x401000"
  }
}
```

**Sources:** [plugin/server/http_server.py:676-730]()

---

### `/searchFunctions` - Search Functions by Name

Search for functions whose names contain a given substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `query` | Yes | Substring to search for |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /searchFunctions?query=parse&limit=50
```

**Response Format:**
```json
{
  "matches": [
    {"name": "parse_header", "address": "0x401100"},
    {"name": "parse_body", "address": "0x401200"}
  ]
}
```

**Sources:** [plugin/server/http_server.py:658-661]()

---

### `/functionAt` - Find Function Containing Address

Retrieve the name of the function(s) that contain a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |

**Example Request:**
```
GET /functionAt?address=0x401050
```

**Response Format:**
```json
{
  "address": "0x401050",
  "functions": ["main"]
}
```

**Sources:** [plugin/server/http_server.py:793-839]()

---

### `/functions` or `/methods` - List All Functions

Retrieve a paginated list of all function names in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /functions?offset=0&limit=50
```

**Response Format:**
```json
{
  "functions": ["main", "sub_401100", "parse_header", ...]
}
```

**Sources:** [plugin/server/http_server.py:248-251]()

---

## Data and Memory Endpoints

These endpoints provide direct memory access, hexdump functionality, and data variable inspection.

### `/hexdump` - Hexdump at Address

Generate a formatted hexdump starting at a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |
| `length` | No | Bytes to read; `-1` = exact defined size (default: 64) |

**Example Request:**
```
GET /hexdump?address=0x403000&length=128
GET /hexdump?address=0x403000&length=-1
```

**Response Format (text/plain):**
```
403000  data_403000:
403000  48 65 6c 6c 6f 20 57 6f 72 6c 64 21 00 00 00 00  Hello World!....
403010  54 68 69 73 20 69 73 20 61 20 74 65 73 74 00 00  This is a test..
```

**Sources:** [plugin/server/http_server.py:365-464]()

---

### `/hexdumpByName` - Hexdump by Symbol Name

Generate a hexdump for a named symbol or data variable.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `symbol`, or `raw_name` | Yes | Symbol name (supports BN auto-labels like `data_403000`, `byte_`, `dword_`, etc.) |
| `length` | No | Bytes to read; `-1` = exact defined size (default: 64) |

**Example Request:**
```
GET /hexdumpByName?name=data_403000
GET /hexdumpByName?symbol=greeting_str&length=-1
```

**Response Format:** Same as `/hexdump` (text/plain)

**Sources:** [plugin/server/http_server.py:466-539]()

---

### `/getDataDecl` - Get Data Declaration

Retrieve a C-style declaration and hexdump for a data symbol or address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `symbol`, `raw_name`, or `address` | Yes | Data identifier |
| `length` | No | Bytes to read; `-1` = exact defined size |

**Example Request:**
```
GET /getDataDecl?name=greeting_str
GET /getDataDecl?address=0x403000
```

**Response Format:**
```json
{
  "address": "0x403000",
  "name": "greeting_str",
  "size": 13,
  "type": "char [13]",
  "decl": "char [13] greeting_str = \"Hello World!\";",
  "hexdump": "403000  greeting_str:\n403000  48 65 6c 6c ... Hello World!\n"
}
```

**Sources:** [plugin/server/http_server.py:541-639]()

---

### `/data` - List Defined Data Variables

Retrieve a paginated list of defined data variables with type information and previews.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |
| `length` or `previewLen` | No | Preview bytes per item; `-1` = exact size (default: -1) |

**Example Request:**
```
GET /data?offset=0&limit=50&length=32
```

**Response Format:**
```json
{
  "data": [
    {
      "address": "0x403000",
      "name": "greeting_str",
      "type": "char [13]",
      "size": 13,
      "preview": "Hello World!"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:298-314]()

---

### `/strings` - List Strings (Paginated)

Retrieve a paginated list of all strings found in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /strings?offset=0&limit=100
```

**Response Format:**
```json
{
  "strings": [
    {
      "address": "0x403000",
      "value": "Hello World!",
      "length": 13,
      "type": "ascii"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:346-353]()

---

### `/allStrings` - Get All Strings

Retrieve all strings without pagination (returns entire string table).

**Method:** `GET`

**Example Request:**
```
GET /allStrings
```

**Response Format:** Same as `/strings` but with all results.

**Sources:** [plugin/server/http_server.py:355-363]()

---

### `/strings/filter` - Filter Strings by Substring

Search for strings containing a specific substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `filter` | Yes | Substring to search for (case-insensitive) |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |

**Example Request:**
```
GET /strings/filter?filter=password&limit=50
```

**Response Format:**
```json
{
  "strings": [...],
  "total": 3
}
```

**Sources:** [plugin/server/http_server.py:641-656]()

---

## Type System Endpoints

These endpoints enable interaction with Binary Ninja's type system, including querying, defining, and applying types.

### Type System Architecture

```mermaid
graph TB
    subgraph "Type Operations"
        LocalTypes["/localTypes"]
        SearchTypes["/searchTypes"]
        GetTypeInfo["/getTypeInfo"]
        GetUserDef["/getUserDefinedType"]
        DefineTypes["/defineTypes"]
        DeclareCType["/declareCType"]
    end
    
    subgraph "Binary Ninja Type System"
        TypeContainer["user_type_container"]
        TypeDB["Type Database"]
        TypeParser["C Parser"]
    end
    
    subgraph "Application"
        SetPrototype["/setFunctionPrototype"]
        SetVarType["/setLocalVariableType"]
        RetypeVar["/retypeVariable"]
    end
    
    LocalTypes --> TypeContainer
    SearchTypes --> TypeContainer
    GetTypeInfo --> TypeDB
    GetUserDef --> TypeContainer
    
    DefineTypes --> TypeParser
    DeclareCType --> TypeParser
    TypeParser --> TypeDB
    
    TypeDB --> SetPrototype
    TypeDB --> SetVarType
    TypeDB --> RetypeVar
```

**Sources:** [plugin/server/http_server.py:316-344](), [plugin/server/http_server.py:842-890]()

---

### `/localTypes` - List Local Types

Retrieve a paginated list of user-defined types in the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results (default: 100) |
| `includeLibraries` | No | Include library types: `1`, `true` (default: false) |

**Example Request:**
```
GET /localTypes?offset=0&limit=50
GET /localTypes?includeLibraries=1
```

**Response Format:**
```json
{
  "types": [
    {
      "name": "struct user_data",
      "kind": "struct",
      "declaration": "struct user_data { int32_t id; char name[32]; }"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:316-324]()

---

### `/searchTypes` - Search Types by Name

Search for types whose name or declaration contains a substring.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `query` or `q` | Yes | Search substring |
| `offset` | No | Pagination offset (default: 0) |
| `limit` or `count` | No | Maximum results; `-1` for all (default: 100) |
| `includeLibraries` | No | Include library types (default: false) |

**Example Request:**
```
GET /searchTypes?query=user&limit=50
GET /searchTypes?q=config&count=-1
```

**Response Format:**
```json
{
  "types": [...],
  "query": "user",
  "total": 5,
  "offset": 0,
  "limit": 50,
  "includeLibraries": false
}
```

**Sources:** [plugin/server/http_server.py:326-344]()

---

### `/getTypeInfo` - Get Type Details

Resolve a type and return its full declaration and structure details.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `type`, or `typeName` | Yes | Type name to query |

**Example Request:**
```
GET /getTypeInfo?name=struct user_data
```

**Response Format:**
```json
{
  "name": "struct user_data",
  "kind": "struct",
  "declaration": "struct user_data { ... }",
  "size": 36,
  "members": [
    {"name": "id", "type": "int32_t", "offset": 0},
    {"name": "name", "type": "char [32]", "offset": 4}
  ]
}
```

**Sources:** [plugin/server/http_server.py:1455-1468]()

---

### `/getUserDefinedType` - Get User-Defined Type

Retrieve a specific user-defined type (struct, enum, typedef, union).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` | Yes | Type name |

**Example Request:**
```
GET /getUserDefinedType?name=struct config
```

**Response Format:**
```json
{
  "name": "struct config",
  "type": "struct",
  "definition": "struct config { int32_t version; char path[256]; }"
}
```

**Sources:** [plugin/server/http_server.py:842-890]()

---

### `/defineTypes` - Define Types from C Code

Parse and define types from a C code string (supports multiple declarations).

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `cCode` | Yes | C type definitions |

**Example Request:**
```
GET /defineTypes?cCode=struct%20point%20%7B%20int%20x%3B%20int%20y%3B%20%7D%3B
```

**Response Format:**
```json
{
  "success": true,
  "types_defined": ["struct point"],
  "message": "Successfully parsed and defined types"
}
```

**Sources:** [plugin/server/http_server.py:1590-1605]()

---

### `/declareCType` - Define Single Type

Create or update a local type from a single C declaration.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `declaration`, `cDecl`, `cDeclaration`, or `decl` | Yes | Single C type declaration |

**Example Request:**
```
POST /declareCType
Content-Type: application/json
{
  "declaration": "typedef struct { int x; int y; } point_t;"
}
```

**Response Format:**
```json
{
  "success": true,
  "type_name": "point_t",
  "declaration": "typedef struct { ... } point_t;"
}
```

**Sources:** [plugin/server/http_server.py:1606-1625]()

---

### `/setFunctionPrototype` - Set Function Signature

Set or update a function's prototype/signature.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address`, `functionAddress`, `addr`, or `name` | Yes | Function identifier |
| `prototype`, `signature`, or `type` | Yes | Function signature |

**Example Request:**
```
POST /setFunctionPrototype
{
  "address": "0x401000",
  "prototype": "int parse_config(const char* path, struct config* out)"
}
```

**Response Format:**
```json
{
  "success": true,
  "function": "parse_config",
  "address": "0x401000",
  "prototype": "int parse_config(const char*, struct config*)"
}
```

**Sources:** [plugin/server/http_server.py:1157-1184]()

---

### `/setLocalVariableType` - Set Variable Type

Set the type of a local variable in a function.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionAddress`, `address`, `function`, `functionName`, or `name` | Yes | Function identifier |
| `variableName`, `variable`, or `nameOrVar` | Yes | Variable name |
| `newType`, `type`, or `signature` | Yes | New type string |

**Example Request:**
```
GET /setLocalVariableType?address=0x401000&variableName=buffer&newType=char*
```

**Response Format:**
```json
{
  "success": true,
  "function": "parse_header",
  "variable": "buffer",
  "new_type": "char*"
}
```

**Sources:** [plugin/server/http_server.py:1213-1240]()

---

## Cross-Reference Endpoints

These endpoints provide cross-reference analysis to track where addresses, types, fields, and enums are used throughout the binary.

### Cross-Reference Types Diagram

```mermaid
graph LR
    subgraph "XRef Sources"
        Code["Code References"]
        Data["Data References"]
        Type["Type Usage"]
    end
    
    subgraph "XRef Targets"
        Address["/getXrefsTo<br/>Address"]
        Field["/getXrefsToField<br/>Struct Field"]
        Struct["/getXrefsToStruct<br/>Struct Type"]
        TypeXRef["/getXrefsToType<br/>Any Type"]
        Enum["/getXrefsToEnum<br/>Enum Values"]
        Union["/getXrefsToUnion<br/>Union Type"]
    end
    
    Code --> Address
    Data --> Address
    Code --> Field
    Type --> Struct
    Type --> TypeXRef
    Code --> Enum
    Type --> Union
```

**Sources:** [plugin/server/http_server.py:1372-1588]()

---

### `/getXrefsTo` - Get Cross-References to Address

Retrieve all code and data references to a specific address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Hex or decimal address |

**Example Request:**
```
GET /getXrefsTo?address=0x403000
```

**Response Format:**
```json
{
  "address": "0x403000",
  "code_references": [
    {
      "from": "0x401050",
      "function": "main",
      "type": "data"
    }
  ],
  "data_references": [
    {
      "from": "0x402000",
      "type": "pointer"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1372-1391]()

---

### `/getXrefsToField` - Get References to Struct Field

Find all code locations that access a specific struct field.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `struct` or `structName` | Yes | Struct type name |
| `field` or `fieldName` | Yes | Field name |

**Example Request:**
```
GET /getXrefsToField?struct=user_data&field=id
```

**Response Format:**
```json
{
  "struct": "user_data",
  "field": "id",
  "references": [
    {
      "address": "0x401100",
      "function": "validate_user",
      "instruction": "mov eax, [rbx+0x0]"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1393-1415]()

---

### `/getXrefsToStruct` - Get References to Struct

Find all usages of a struct type (members, globals, code references).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `struct`, or `structName` | Yes | Struct type name |

**Example Request:**
```
GET /getXrefsToStruct?name=user_data
```

**Response Format:**
```json
{
  "struct": "user_data",
  "member_references": [...],
  "global_references": [...],
  "code_references": [...]
}
```

**Sources:** [plugin/server/http_server.py:1417-1434]()

---

### `/getXrefsToType` - Get References to Type

Find all usages of any type (structs, typedefs, etc.) including in globals and HLIL.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `type`, or `typeName` | Yes | Type name |

**Example Request:**
```
GET /getXrefsToType?name=config_t
```

**Response Format:**
```json
{
  "type": "config_t",
  "globals": [...],
  "code_references": [...],
  "hlil_matches": [...]
}
```

**Sources:** [plugin/server/http_server.py:1436-1453]()

---

### `/getXrefsToEnum` - Get References to Enum

Find usages of enum members by matching their constant values in code.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `enum`, or `enumName` | Yes | Enum type name |

**Example Request:**
```
GET /getXrefsToEnum?name=error_code
```

**Response Format:**
```json
{
  "enum": "error_code",
  "member_references": [
    {
      "member": "ERR_INVALID_INPUT",
      "value": 1,
      "locations": [...]
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1472-1489]()

---

### `/getXrefsToUnion` - Get References to Union

Find all usages of a union type (members, globals, code references).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name`, `union`, or `unionName` | Yes | Union type name |

**Example Request:**
```
GET /getXrefsToUnion?name=variant
```

**Response Format:**
```json
{
  "union": "variant",
  "member_references": [...],
  "global_references": [...],
  "code_references": [...]
}
```

**Sources:** [plugin/server/http_server.py:1571-1588]()

---

## Binary Management Endpoints

These endpoints handle binary lifecycle, status queries, and multi-binary management.

### `/status` - Get Server Status

Check if a binary is loaded and get basic information.

**Method:** `GET`

**Example Request:**
```
GET /status
```

**Response Format:**
```json
{
  "loaded": true,
  "filename": "/path/to/binary"
}
```

**Sources:** [plugin/server/http_server.py:238-246]()

---

### `/binaries` or `/views` - List Open Binaries

List all currently managed/open binaries with their IDs and active status.

**Method:** `GET`

**Example Request:**
```
GET /binaries
```

**Response Format:**
```json
{
  "binaries": [
    {
      "id": "1",
      "filename": "/path/to/binary1",
      "active": true
    },
    {
      "id": "2",
      "filename": "/path/to/binary2",
      "active": false
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:265-267]()

---

### `/selectBinary` - Select Active Binary

Switch the active binary for subsequent operations when multiple binaries are open.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `view`, `binary`, `id`, or `file` | Yes | Binary ID or filename |

**Example Request:**
```
GET /selectBinary?view=1
GET /selectBinary?file=/path/to/binary
```

**Response Format:**
```json
{
  "success": true,
  "active_binary": {
    "id": "1",
    "filename": "/path/to/binary1"
  }
}
```

**Sources:** [plugin/server/http_server.py:269-274]()

---

### `/entryPoints` - Get Entry Points

List all entry points in the currently loaded binary.

**Method:** `GET`

**Example Request:**
```
GET /entryPoints
```

**Response Format:**
```json
{
  "entry_points": [
    {
      "address": "0x401000",
      "name": "_start",
      "type": "program_entry"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:286-292]()

---

### `/platforms` - List Available Platforms

List all available platform/architecture names for use with `/makeFunctionAt`.

**Method:** `GET`

**Example Request:**
```
GET /platforms
```

**Response Format:**
```json
{
  "platforms": [
    "linux-x86_64",
    "windows-x86_64",
    "linux-armv7",
    ...
  ]
}
```

**Sources:** [plugin/server/http_server.py:1207-1212]()

---

### `/makeFunctionAt` - Create Function at Address

Create a function at a specific address (idempotent if function already exists).

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` or `addr` | Yes | Hex or decimal address |
| `platform`, `arch`, or `architecture` | No | Platform name or `default` for view default |

**Example Request:**
```
GET /makeFunctionAt?address=0x401500
GET /makeFunctionAt?address=0x401500&platform=default
```

**Response Format:**
```json
{
  "success": true,
  "address": "0x401500",
  "function": "sub_401500",
  "created": true
}
```

**Sources:** [plugin/server/http_server.py:1185-1206]()

---

## Additional Endpoints

### Naming and Renaming

#### `/rename/function` or `/renameFunction` - Rename Function

**Method:** `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `oldName` or `old_name` | Yes | Current function name or address |
| `newName` or `new_name` | Yes | New function name |

**Example Request:**
```
POST /rename/function
{
  "oldName": "sub_401100",
  "newName": "parse_header"
}
```

**Sources:** [plugin/server/http_server.py:1711-1775]()

---

#### `/renameVariable` - Rename Single Variable

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionName` | Yes | Function name |
| `variableName` | Yes | Current variable name |
| `newName` | Yes | New variable name |

**Sources:** [plugin/server/http_server.py:1271-1300]()

---

#### `/renameVariables` - Batch Rename Variables

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `functionAddress`, `address`, `function`, `functionName`, or `name` | Yes | Function identifier |
| `renames` | Conditional | JSON array of `{old, new}` objects |
| `mapping` | Conditional | JSON object of `old->new` |
| `pairs` | Conditional | String format: `old1:new1,old2:new2` |

**Example Request:**
```
POST /renameVariables
{
  "functionName": "main",
  "renames": [
    {"old": "var_10", "new": "buffer"},
    {"old": "var_20", "new": "size"}
  ]
}
```

**Response Format:**
```json
{
  "success": true,
  "total_renamed": 2,
  "results": [
    {"old": "var_10", "new": "buffer", "success": true},
    {"old": "var_20", "new": "size", "success": true}
  ]
}
```

**Sources:** [plugin/server/http_server.py:1302-1370]()

---

#### `/rename/data` or `/renameData` - Rename Data Variable

**Method:** `POST`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address of data variable |
| `newName` or `new_name` | Yes | New name |

**Sources:** [plugin/server/http_server.py:1777-1791]()

---

### Comments

#### `/comment` - Get/Set/Delete Address Comment

**Method:** `GET`, `POST`, or `DELETE`

**Parameters (GET/DELETE):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address |

**Parameters (POST):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address |
| `comment` | Yes | Comment text |

**Sources:** [plugin/server/http_server.py:892-995](), [plugin/server/http_server.py:1793-1896]()

---

#### `/comment/function` - Get/Set/Delete Function Comment

**Method:** `GET`, `POST`, or `DELETE`

**Parameters (GET/DELETE):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name |

**Parameters (POST):**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` or `functionName` | Yes | Function name |
| `comment` | Yes | Comment text |

**Sources:** [plugin/server/http_server.py:997-1088](), [plugin/server/http_server.py:1898-1989]()

---

### Utility Endpoints

#### `/formatValue` - Convert and Annotate Value

Compute number/string representations and set as a comment at an address.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Address to annotate |
| `text` | Yes | Value to convert |
| `size` | No | Size hint (1, 2, 4, 8) |

**Example Request:**
```
GET /formatValue?address=0x401050&text=0x41414141&size=4
```

**Response Format:**
```json
{
  "address": "0x401050",
  "converted": {
    "bases": {
      "hex": "0x41414141",
      "dec": "1094795585"
    },
    "c_literal": "'AAAA'",
    "c_string": "\"AAAA\""
  },
  "applied_comment": true,
  "comment": "Converted: hex=0x41414141, dec=1094795585, char='AAAA', str=\"AAAA\""
}
```

**Sources:** [plugin/server/http_server.py:1493-1548]()

---

#### `/convertNumber` - Convert Number Representations

Compute various representations of a number or string without modifying the binary.

**Method:** `GET`

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `text` | Yes | Value to convert |
| `size` | No | Size hint (1, 2, 4, 8, or 0 for auto) |

**Example Request:**
```
GET /convertNumber?text=0x41414141&size=4
```

**Response Format:**
```json
{
  "bases": {
    "hex": "0x41414141",
    "dec": "1094795585",
    "oct": "0o10101020501",
    "bin": "0b1000001010000010100000101000001"
  },
  "little_endian": "41 41 41 41",
  "big_endian": "41 41 41 41",
  "c_literal": "'AAAA'",
  "c_string": "\"AAAA\""
}
```

**Sources:** [plugin/server/http_server.py:1550-1569]()

---

### Additional Information Endpoints

#### `/segments` - List Memory Segments

List all memory segments in the binary.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:257-259]()

---

#### `/imports` - List Import Symbols

List all imported symbols.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:261-263]()

---

#### `/exports` - List Export Symbols

List all exported functions/symbols.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:276-278]()

---

#### `/namespaces` - List Namespaces

List all non-global namespaces.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:294-296]()

---

#### `/classes` - List Classes

List all namespace/class names.

**Method:** `GET`

**Parameters:** `offset`, `limit`

**Sources:** [plugin/server/http_server.py:253-255]()

---

## Error Handling

### Error Response Format

All error responses follow a consistent JSON structure:

```json
{
  "error": "Error message",
  "help": "Optional help text",
  "received": {
    "parameter1": "value1"
  }
}
```

### Common HTTP Status Codes

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| `200` | Success | Request completed successfully |
| `400` | Bad Request | Missing/invalid parameters, invalid address format |
| `404` | Not Found | Function/symbol/type not found |
| `500` | Internal Error | Binary Ninja API error, decompilation failure |

**Sources:** [plugin/server/http_server.py:32-69]()

---

## Implementation Details

### Request Handler Class Hierarchy

```mermaid
graph TB
    BaseHTTPRequestHandler["BaseHTTPRequestHandler<br/>(Python stdlib)"]
    MCPRequestHandler["MCPRequestHandler<br/>plugin/server/http_server.py"]
    
    BaseHTTPRequestHandler -->|inherits| MCPRequestHandler
    
    subgraph "Request Handler Methods"
        do_GET["do_GET()<br/>Handle GET requests"]
        do_POST["do_POST()<br/>Handle POST requests"]
        parse_query["_parse_query_params()<br/>Parse URL parameters"]
        parse_post["_parse_post_params()<br/>Parse POST body"]
        send_json["_send_json_response()<br/>Send JSON response"]
        check_binary["_check_binary_loaded()<br/>Verify binary loaded"]
    end
    
    subgraph "Delegate Objects"
        BinaryOps["BinaryOperations<br/>binary_ops"]
        Endpoints["BinaryNinjaEndpoints<br/>endpoints"]
    end
    
    MCPRequestHandler --> do_GET
    MCPRequestHandler --> do_POST
    MCPRequestHandler --> parse_query
    MCPRequestHandler --> parse_post
    MCPRequestHandler --> send_json
    MCPRequestHandler --> check_binary
    
    do_GET --> BinaryOps
    do_GET --> Endpoints
    do_POST --> BinaryOps
    do_POST --> Endpoints
```

**Sources:** [plugin/server/http_server.py:14-28]()

---

### Server Lifecycle

The HTTP server is managed by the `MCPServer` class:

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Starting: server.start()
    Starting --> Running: Thread spawned
    Running --> Stopping: server.stop()
    Stopping --> Stopped: Thread joined
    Stopped --> [*]
    
    Running --> Running: Handle requests
```

**Implementation:**
- Server runs in a daemon thread to avoid blocking the UI
- Listens on `localhost:9009` by default (configurable)
- Thread-safe request handling
- Clean shutdown with thread join

**Sources:** [plugin/server/http_server.py:2066-2111]()

---

# Page: Endpoint Overview

# Endpoint Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page provides a comprehensive reference for all HTTP endpoints exposed by the Binary Ninja MCP server. These endpoints form the HTTP API layer that the MCP bridge uses to communicate with Binary Ninja. For detailed documentation of specific endpoint categories, see:

- Function analysis operations: [Function Analysis Endpoints](#5.2)
- Data and memory operations: [Data and Memory Endpoints](#5.3)
- Type system operations: [Type System Endpoints](#5.4)
- Cross-reference queries: [Cross-Reference Endpoints](#5.5)
- Binary management: [Binary Management Endpoints](#5.6)

The HTTP server runs on `localhost:9009` by default and accepts both GET and POST requests. All endpoints return JSON responses unless otherwise specified (hexdump endpoints return plain text).

Sources: [plugin/server/http_server.py:1-2112](), [README.md:182-210]()

## Endpoint Categories

The Binary Ninja MCP server exposes 60+ HTTP endpoints organized into seven functional categories. Each endpoint is implemented as a path handler in the `MCPRequestHandler` class and delegates to either `BinaryNinjaEndpoints` or `BinaryOperations` for actual Binary Ninja API interaction.

```mermaid
graph TB
    subgraph "HTTP Endpoints by Category"
        BinMgmt["Binary Management<br/>4 endpoints"]
        FuncAnalysis["Function Analysis<br/>7 endpoints"]
        DataMem["Data & Memory<br/>7 endpoints"]
        TypeSys["Type System<br/>8 endpoints"]
        XRefs["Cross-References<br/>6 endpoints"]
        Naming["Naming & Comments<br/>10 endpoints"]
        Structure["Binary Structure<br/>7 endpoints"]
        Utils["Utilities<br/>3 endpoints"]
    end
    
    subgraph "Implementation Layer"
        Handler["MCPRequestHandler<br/>do_GET/do_POST"]
        Endpoints["BinaryNinjaEndpoints"]
        BinOps["BinaryOperations"]
    end
    
    BinMgmt --> Handler
    FuncAnalysis --> Handler
    DataMem --> Handler
    TypeSys --> Handler
    XRefs --> Handler
    Naming --> Handler
    Structure --> Handler
    Utils --> Handler
    
    Handler --> Endpoints
    Handler --> BinOps
    
    Endpoints --> BinOps
```

Sources: [plugin/server/http_server.py:14-2064]()

## Endpoint Routing Architecture

The HTTP server uses path-based routing in the `do_GET` and `do_POST` methods. Requests are parsed, validated, and dispatched to the appropriate handler based on the URL path.

```mermaid
graph LR
    Request["HTTP Request"] --> ParsePath["urlparse.urlparse<br/>extract path"]
    ParsePath --> ParseParams["_parse_query_params<br/>or _parse_post_params"]
    ParseParams --> CheckBinary["_check_binary_loaded"]
    CheckBinary --> RouteSwitch["Path-based routing<br/>if path == '/decompile'"]
    
    RouteSwitch --> DirectCall["Direct BinaryOps call<br/>e.g. decompile_function"]
    RouteSwitch --> EndpointCall["Endpoint method call<br/>e.g. endpoints.get_imports"]
    
    DirectCall --> SendResponse["_send_json_response"]
    EndpointCall --> SendResponse
    
    SendResponse --> Response["HTTP JSON Response"]
```

Sources: [plugin/server/http_server.py:223-1632](), [plugin/server/http_server.py:1685-2063]()

## Complete Endpoint Reference

The following table lists all available endpoints with their HTTP methods, parameters, and response types. Query parameters are specified with `?param=value` syntax, multiple parameters use `&` separator.

### Binary Management Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/status` | GET | None | Check if binary is loaded and get filename |
| `/binaries`, `/views` | GET | None | List all managed/open binaries with IDs |
| `/selectBinary` | GET | `view=<id\|filename>` | Select active binary for operations |
| `/load` | POST | `filepath=<path>` | Load binary from filesystem |

### Function Analysis Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/functions`, `/methods` | GET | `offset=<n>`, `limit=<m>` | List function names (paginated) |
| `/decompile` | GET | `name=<func>` | Decompile function to HLIL |
| `/assembly` | GET | `name=<func>` | Get assembly representation |
| `/il` | GET | `name=<func>`, `view=<hlil\|mlil\|llil>`, `ssa=<0\|1>` | Get IL representation |
| `/functionAt` | GET | `address=<addr>` | Get function name at address |
| `/searchFunctions` | GET | `query=<term>`, `offset=<n>`, `limit=<m>` | Search functions by name substring |
| `/entryPoints` | GET | None | List binary entry points |

### Data and Memory Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/data` | GET | `offset=<n>`, `limit=<m>`, `length=<n>` | List defined data items with previews |
| `/hexdump` | GET | `address=<addr>`, `length=<n>` | Text hexdump at address |
| `/hexdumpByName` | GET | `name=<symbol>`, `length=<n>` | Text hexdump by symbol name |
| `/getDataDecl` | GET | `name=<symbol>` or `address=<addr>`, `length=<n>` | Get data declaration and hexdump |
| `/strings` | GET | `offset=<n>`, `limit=<m>` | List strings (paginated) |
| `/allStrings` | GET | None | List all strings (no pagination) |
| `/strings/filter` | GET | `filter=<substr>`, `offset=<n>`, `limit=<m>` | Filter strings by substring |

### Type System Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/localTypes` | GET | `offset=<n>`, `limit=<m>`, `includeLibraries=<0\|1>` | List local types |
| `/searchTypes` | GET | `query=<term>`, `offset=<n>`, `limit=<m>` | Search types by substring |
| `/getUserDefinedType` | GET | `name=<type>` | Get user-defined type definition |
| `/getTypeInfo` | GET | `name=<type>` | Get type declaration and details |
| `/defineTypes` | GET | `cCode=<code>` | Define types from C code string |
| `/declareCType` | GET | `declaration=<decl>` | Create/update type from C declaration |
| `/setFunctionPrototype` | GET/POST | `address=<addr>`, `prototype=<proto>` | Set function prototype |
| `/setLocalVariableType` | GET/POST | `functionAddress=<addr>`, `variableName=<var>`, `newType=<type>` | Set local variable type |

### Cross-Reference Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/getXrefsTo` | GET | `address=<addr>` | Get all xrefs to address |
| `/getXrefsToField` | GET | `struct=<name>`, `field=<name>` | Get xrefs to struct field |
| `/getXrefsToStruct` | GET | `name=<struct>` | Get xrefs to struct |
| `/getXrefsToType` | GET | `name=<type>` | Get xrefs to type |
| `/getXrefsToEnum` | GET | `name=<enum>` | Get xrefs to enum |
| `/getXrefsToUnion` | GET | `name=<union>` | Get xrefs to union |

### Naming and Comments Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/rename/function`, `/renameFunction` | POST | `oldName=<name>`, `newName=<name>` | Rename function |
| `/rename/data`, `/renameData` | POST | `address=<addr>`, `newName=<name>` | Rename data symbol |
| `/renameVariable` | GET | `functionName=<func>`, `variableName=<var>`, `newName=<name>` | Rename single variable |
| `/renameVariables` | GET/POST | `functionAddress=<addr>`, `renames=[...]` or `mapping={...}` or `pairs=old:new,...` | Batch rename variables |
| `/retypeVariable` | GET | `functionName=<func>`, `variableName=<var>`, `type=<type>` | Retype variable |
| `/comment` | GET/POST/DELETE | `address=<addr>`, `comment=<text>` | Get/set/delete comment |
| `/comment/function` | GET/POST/DELETE | `name=<func>`, `comment=<text>` | Get/set/delete function comment |
| `/getComment` | GET/POST | `address=<addr>` | Get comment at address |
| `/getFunctionComment` | GET/POST | `name=<func>` | Get function comment |
| `/setFunctionPrototype` | GET/POST | `address=<addr>`, `prototype=<proto>` | Set function prototype |

### Binary Structure Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/classes` | GET | `offset=<n>`, `limit=<m>` | List class/namespace names |
| `/segments` | GET | `offset=<n>`, `limit=<m>` | List memory segments |
| `/sections` | GET | `offset=<n>`, `limit=<m>` | List binary sections |
| `/namespaces` | GET | `offset=<n>`, `limit=<m>` | List non-global namespaces |
| `/imports` | GET | `offset=<n>`, `limit=<m>` | List imported symbols |
| `/exports` | GET | `offset=<n>`, `limit=<m>` | List exported symbols |
| `/platforms` | GET | None | List available platform names |

### Utility Endpoints

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/convertNumber` | GET | `text=<value>`, `size=<1\|2\|4\|8>` | Convert number to various bases/formats |
| `/formatValue` | GET | `address=<addr>`, `text=<value>`, `size=<n>` | Convert value and set as comment |
| `/makeFunctionAt` | GET | `address=<addr>`, `platform=<name\|default>` | Create function at address |

Sources: [plugin/server/http_server.py:238-1627](), [README.md:182-210]()

## Request and Response Formats

All endpoints accept parameters via URL query strings for GET requests or via request body for POST requests. POST requests support three content types:

- `application/json` - JSON object with parameters
- `application/x-www-form-urlencoded` - Form-encoded parameters
- `text/plain` - Raw text (interpreted as `name` parameter)

```mermaid
graph TD
    subgraph "Request Processing"
        IncomingReq["HTTP Request"] --> CheckMethod{"Method?"}
        CheckMethod -->|GET| ParseQuery["_parse_query_params<br/>urllib.parse.parse_qsl"]
        CheckMethod -->|POST| ParseBody["_parse_post_params"]
        
        ParseBody --> CheckContentType{"Content-Type?"}
        CheckContentType -->|"application/json"| JSONParse["json.loads"]
        CheckContentType -->|"form-urlencoded"| FormParse["urllib.parse.parse_qsl"]
        CheckContentType -->|"text/plain"| TextParse["{'name': post_data}"]
        
        ParseQuery --> ParamsDict["params: Dict[str, str]"]
        JSONParse --> ParamsDict
        FormParse --> ParamsDict
        TextParse --> ParamsDict
    end
    
    subgraph "Response Generation"
        ResultData["Result data"] --> JSONEncode["json.dumps"]
        JSONEncode --> SetHeaders["_set_headers<br/>status_code, Content-Type"]
        SetHeaders --> WriteBody["wfile.write"]
        WriteBody --> Response["HTTP Response"]
    end
```

Sources: [plugin/server/http_server.py:71-215]()

### Standard Response Structure

All JSON endpoints return responses in a consistent format:

**Success Response:**
```json
{
  "success": true,
  "data": { /* endpoint-specific data */ }
}
```

**Error Response:**
```json
{
  "error": "Error description",
  "help": "Optional help message",
  "received": { /* parameters received */ }
}
```

HTTP status codes indicate success (200), client errors (400, 404), or server errors (500).

Sources: [plugin/server/http_server.py:47-69]()

## Parameter Flexibility

Many endpoints accept flexible parameter names for common identifiers. The server normalizes these variations:

| Concept | Accepted Parameter Names |
|---------|-------------------------|
| Function identifier | `name`, `functionName`, `address`, `functionAddress` |
| Type name | `name`, `type`, `typeName` |
| Variable name | `variableName`, `variable`, `nameOrVar` |
| Symbol name | `name`, `symbol`, `raw_name` |
| Pagination | `offset`, `limit` or `count` |

This flexibility allows MCP bridge tools to use natural parameter names without requiring strict naming conventions.

Sources: [plugin/server/http_server.py:1160-1221]()

## Endpoint Implementation Mapping

Each HTTP endpoint path maps to specific implementation code in the server:

```mermaid
graph TB
    subgraph "MCPRequestHandler Methods"
        DoGET["do_GET()<br/>line 223-1632"]
        DoPOST["do_POST()<br/>line 1685-2063"]
    end
    
    subgraph "Path Routing Logic"
        IfDecompile["if path == '/decompile'<br/>line 663"]
        IfAssembly["if path == '/assembly'<br/>line 676"]
        IfIL["if path == '/il'<br/>line 732"]
        IfStrings["if path == '/strings'<br/>line 346"]
        IfXrefs["if path == '/getXrefsTo'<br/>line 1372"]
        IfTypes["if path == '/localTypes'<br/>line 316"]
    end
    
    subgraph "Delegation Targets"
        BinaryOps["self.binary_ops.method()"]
        Endpoints["self.endpoints.method()"]
        Helper["Helper methods<br/>_resolve_name_to_address"]
    end
    
    DoGET --> IfDecompile
    DoGET --> IfAssembly
    DoGET --> IfIL
    DoGET --> IfStrings
    DoGET --> IfXrefs
    DoGET --> IfTypes
    
    IfDecompile --> BinaryOps
    IfAssembly --> BinaryOps
    IfIL --> BinaryOps
    IfStrings --> BinaryOps
    IfXrefs --> BinaryOps
    IfTypes --> BinaryOps
    
    IfDecompile --> Helper
    
    DoPOST --> Endpoints
    DoPOST --> BinaryOps
```

Sources: [plugin/server/http_server.py:223-2064]()

## Error Handling

The server implements comprehensive error handling at multiple levels:

1. **Binary Load Check**: Most endpoints require a loaded binary. The `_check_binary_loaded()` method returns a 400 error if no binary is active.

2. **Parameter Validation**: Missing or invalid parameters return 400 errors with helpful messages indicating required parameters.

3. **Symbol Resolution**: The `_resolve_name_to_address()` helper tries multiple resolution strategies (hex address, symbol name, raw name, data vars) before failing.

4. **Exception Handling**: All endpoint handlers wrap operations in try-except blocks, logging errors via `bn.log_error()` and returning 500 status codes.

5. **Disconnect Handling**: BrokenPipeError and OSError exceptions are caught during response writing to handle client disconnects gracefully.

Sources: [plugin/server/http_server.py:216-222](), [plugin/server/http_server.py:117-177](), [plugin/server/http_server.py:32-69]()

## Pagination Support

Endpoints that return large result sets support pagination using `offset` and `limit` (or `count`) parameters:

- `offset`: Starting index (default: 0)
- `limit` or `count`: Number of results (default: 100)

Setting `limit=-1` or `count=-1` returns all results without pagination. This is useful for comprehensive queries but may be slow for large binaries.

**Example:**
```
GET /functions?offset=100&limit=50
GET /strings?offset=0&count=-1
GET /searchTypes?query=packet&offset=0&limit=20
```

Sources: [plugin/server/http_server.py:231-237]()

---

# Page: Function Analysis Endpoints

# Function Analysis Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page documents the HTTP endpoints for analyzing functions in the loaded binary. These endpoints provide access to decompiled code, intermediate language (IL) representations, assembly code, and function metadata. For general endpoint information, see [Endpoint Overview](#5.1). For data inspection operations, see [Data and Memory Endpoints](#5.3).

## Overview

Function analysis endpoints enable programmatic access to Binary Ninja's core reverse engineering capabilities through HTTP. These endpoints accept function identifiers (names or addresses) and return various code representations and metadata. The HTTP server layer ([plugin/server/http_server.py:223-1631]()) routes requests to `BinaryNinjaEndpoints` ([plugin/api/endpoints.py:7-738]()), which delegates to `BinaryOperations` for actual Binary Ninja API calls.

**Endpoint Categories:**
- **Code Retrieval**: Get decompiled, assembly, or IL representations
- **Function Discovery**: List and search functions by name
- **Function Metadata**: Retrieve function information and resolve addresses

Sources: [plugin/server/http_server.py:223-1631](), [plugin/api/endpoints.py:7-738](), [README.md:129-181]()

---

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Endpoints as BinaryNinjaEndpoints
    participant BinOps as BinaryOperations
    participant BNAPI as Binary Ninja API
    
    Client->>Handler: GET /decompile?name=main
    Handler->>Handler: "_parse_query_params()"
    Handler->>Handler: "_check_binary_loaded()"
    Handler->>Handler: "_handle_decompile()"
    Handler->>BinOps: "get_function_info('main')"
    BinOps->>BNAPI: "resolve function by name"
    BNAPI-->>BinOps: "Function object"
    BinOps-->>Handler: "func_info dict"
    Handler->>BinOps: "decompile_function('main')"
    BinOps->>BNAPI: "func.hlil.root.lines"
    BNAPI-->>BinOps: "HLIL lines"
    BinOps-->>Handler: "decompiled code string"
    Handler->>Handler: "_send_json_response()"
    Handler-->>Client: "JSON: {decompiled, function}"
```

**Flow Description:**
1. Handler parses query parameters and validates binary is loaded
2. Function identifier (name or address) is resolved to a Binary Ninja `Function` object
3. Requested analysis operation is performed via Binary Ninja API
4. Results are formatted and returned as JSON

Sources: [plugin/server/http_server.py:223-246](), [plugin/server/http_server.py:1633-1683]()

---

## Endpoint: `/decompile`

Decompile a function and return HLIL-like pseudocode with addresses.

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Aliases | Required | Description |
|-----------|---------|----------|-------------|
| `name` | `functionName` | Yes | Function name or hex address (e.g., `"main"`, `"0x401000"`) |

**Request Examples:**
```
GET /decompile?name=main
GET /decompile?functionName=0x401000
```

**Response Format:**
```json
{
  "decompiled": "int32_t main(int32_t argc, char** argv) {\n    0x401000  int32_t rax = ...;\n    ...\n}",
  "function": {
    "name": "main",
    "address": "0x401000",
    "start": "0x401000",
    "end": "0x401234"
  }
}
```

**Error Responses:**
```json
{
  "error": "Function not found",
  "requested_name": "invalid_func",
  "available_functions": ["main", "sub_401234", ...]
}
```

**Implementation Details:**
- Handler: [plugin/server/http_server.py:663-674]()
- Delegate: [plugin/server/http_server.py:1633-1683]()
- Endpoint method: [plugin/api/endpoints.py:237-243]()

The decompilation process:
1. Resolves function identifier via `get_function_info()` 
2. Retrieves HLIL representation from Binary Ninja
3. Formats output with addresses and type annotations
4. Returns 404 with available functions if not found

Sources: [plugin/server/http_server.py:663-683](), [plugin/api/endpoints.py:237-243]()

---

## Endpoint: `/assembly`

Get the disassembly listing for a function.

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Aliases | Required | Description |
|-----------|---------|----------|-------------|
| `name` | `functionName` | Yes | Function name or hex address |

**Request Examples:**
```
GET /assembly?name=main
GET /assembly?functionName=0x401000
```

**Response Format:**
```json
{
  "assembly": "main:\n  401000: 55                push rbp\n  401001: 48 89 e5          mov rbp, rsp\n  ...",
  "function": {
    "name": "main",
    "address": "0x401000",
    "start": "0x401000",
    "end": "0x401234"
  }
}
```

**Error Responses:**
- 404: Function not found (includes available functions)
- 500: Assembly retrieval failed (with detailed reason)

**Implementation Details:**
- Handler: [plugin/server/http_server.py:676-730]()
- Endpoint method: [plugin/api/endpoints.py:245-251]()

The assembly generation retrieves the native instruction listing directly from Binary Ninja's disassembler, formatting each instruction with its address and mnemonic.

Sources: [plugin/server/http_server.py:676-730](), [plugin/api/endpoints.py:245-251]()

---

## Endpoint: `/il`

Get intermediate language (IL) representation of a function. Supports HLIL, MLIL, and LLIL views, with optional SSA form.

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Aliases | Required | Default | Description |
|-----------|---------|----------|---------|-------------|
| `name` | `functionName`, `address` | Yes | - | Function identifier |
| `view` | `il` | No | `"hlil"` | IL view: `"hlil"`, `"mlil"`, or `"llil"` |
| `ssa` | `isSSA` | No | `false` | Enable SSA form (MLIL/LLIL only) |

**IL View Hierarchy:**

```mermaid
graph TD
    Native["Native Assembly"]
    LLIL["Low Level IL (LLIL)<br/>Register-based"]
    MLIL["Medium Level IL (MLIL)<br/>Variables & expressions"]
    HLIL["High Level IL (HLIL)<br/>C-like pseudocode"]
    
    Native-->LLIL
    LLIL-->MLIL
    MLIL-->HLIL
    
    LLIL_SSA["LLIL SSA Form<br/>Static single assignment"]
    MLIL_SSA["MLIL SSA Form<br/>Static single assignment"]
    
    LLIL-.->LLIL_SSA
    MLIL-.->MLIL_SSA
    
    style HLIL fill:#f9f9f9
    style MLIL fill:#f9f9f9
    style LLIL fill:#f9f9f9
    style LLIL_SSA fill:#f9f9f9
    style MLIL_SSA fill:#f9f9f9
```

**Request Examples:**
```
GET /il?name=main
GET /il?name=main&view=mlil&ssa=1
GET /il?address=0x401000&view=llil
```

**Response Format:**
```json
{
  "il": "0: int32_t rax_1 = ...\n1: if (rax_1 != 0) then 3 else 5\n...",
  "function": {
    "name": "main",
    "address": "0x401000"
  },
  "view": "mlil",
  "ssa": true
}
```

**Error Responses:**
```json
{
  "error": "Failed to get IL",
  "function": {...},
  "view": "hlil",
  "ssa": false,
  "reason": "Unsupported IL view or unavailable instructions"
}
```

**Implementation Details:**
- Handler: [plugin/server/http_server.py:732-791]()
- SSA parameter parsing: [plugin/server/http_server.py:746-748]()

The IL retrieval process:
1. Parses view parameter (`hlil`/`mlil`/`llil`)
2. Parses SSA parameter (accepts `"1"`, `"true"`, `"yes"`, `"on"`)
3. Retrieves appropriate IL property from function object
4. Formats IL instructions as text with indices

**IL View Characteristics:**

| View | Level | SSA Support | Use Case |
|------|-------|-------------|----------|
| HLIL | High | No | Human-readable decompilation, structural analysis |
| MLIL | Medium | Yes | Variable tracking, data flow analysis |
| LLIL | Low | Yes | Register-level analysis, precise control flow |

Sources: [plugin/server/http_server.py:732-791](), [README.md:132]()

---

## Endpoint: `/searchFunctions`

Search for functions whose names contain a substring (case-insensitive).

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `query` | Yes | - | Search substring |
| `offset` | No | `0` | Pagination offset |
| `limit` | No | `100` | Maximum results |

**Request Examples:**
```
GET /searchFunctions?query=init
GET /searchFunctions?query=crypt&offset=0&limit=50
```

**Response Format:**
```json
{
  "matches": [
    {
      "name": "init_crypto",
      "address": "0x401000",
      "raw_name": "init_crypto",
      "symbol": {
        "type": "FunctionSymbol",
        "full_name": "init_crypto"
      }
    },
    ...
  ]
}
```

**Implementation Details:**
- Handler: [plugin/server/http_server.py:658-661]()
- Search implementation: [plugin/api/endpoints.py:205-235]()

The search performs case-insensitive substring matching against all function names in the binary. Results are sorted alphabetically and paginated.

Sources: [plugin/server/http_server.py:658-661](), [plugin/api/endpoints.py:205-235]()

---

## Endpoint: `/functions` (or `/methods`)

List all function names in the binary with pagination.

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `offset` | No | `0` | Pagination offset |
| `limit` or `count` | No | `100` | Maximum results |

**Request Examples:**
```
GET /functions
GET /functions?offset=100&limit=50
GET /methods?count=1000
```

**Response Format:**
```json
{
  "functions": [
    "main",
    "sub_401000",
    "init_crypto",
    ...
  ]
}
```

**Implementation Details:**
- Handler: [plugin/server/http_server.py:248-251]()

This endpoint provides a simple list of function names for enumeration. For detailed metadata, use individual function queries. Note that both `limit` and `count` parameters are supported as aliases for pagination size ([plugin/server/http_server.py:232-236]()).

Sources: [plugin/server/http_server.py:248-251]()

---

## Endpoint: `/functionAt`

Retrieve the name(s) of function(s) that contain a given address.

**HTTP Method:** `GET`

**Parameters:**
| Parameter | Required | Description |
|-----------|----------|-------------|
| `address` | Yes | Instruction address (hex like `"0x401234"` or decimal) |

**Request Examples:**
```
GET /functionAt?address=0x401234
GET /functionAt?address=4198964
```

**Response Format:**
```json
{
  "address": "0x401234",
  "functions": ["main", "sub_401000"]
}
```

**Error Responses:**
```json
{
  "error": "Invalid address format",
  "help": "Address must be a valid hexadecimal (0x...) or decimal number",
  "received": "invalid"
}
```

**Implementation Details:**
- Handler: [plugin/server/http_server.py:793-839]()
- Address parsing: [plugin/server/http_server.py:806-811]()

The endpoint:
1. Accepts addresses in hex (with/without `0x` prefix) or decimal
2. Returns all functions whose address range contains the given address
3. Useful for determining function boundaries during analysis

Sources: [plugin/server/http_server.py:793-839]()

---

## Function Identifier Resolution

```mermaid
graph TD
    Input["Function Identifier<br/>(name or address)"]
    
    IsHex{"Starts with '0x'<br/>or all hex digits?"}
    Input-->IsHex
    
    ParseAddr["Parse as hex address"]
    IsHex-->|Yes|ParseAddr
    
    TrySymbol["Try symbol lookup"]
    IsHex-->|No|TrySymbol
    
    GetByName["bv.get_symbol_by_name()"]
    TrySymbol-->GetByName
    
    GetByRaw["bv.get_symbol_by_raw_name()"]
    GetByName-->|Not found|GetByRaw
    
    GetFunc["bv.get_function_at(address)"]
    ParseAddr-->GetFunc
    GetByRaw-->|Found|GetFunc
    
    Result["Function object"]
    GetFunc-->Result
    
    Error["404 Not Found"]
    GetByRaw-->|Not found|Error
    GetFunc-->|NULL|Error
```

**Resolution Logic:**

All function analysis endpoints accept flexible identifiers that can be either:
- **Function names**: `"main"`, `"sub_401000"`, `"_Z3foov"` (mangled)
- **Hex addresses**: `"0x401000"`, `"401000"`
- **Decimal addresses**: `4198400`

The resolution process ([plugin/server/http_server.py:117-177]()):
1. Attempts to parse as hexadecimal address (with or without `0x`)
2. Falls back to symbol name lookup (both raw and pretty names)
3. Scans data variables for matching symbol names as last resort
4. Returns 404 with available functions list if all methods fail

Sources: [plugin/server/http_server.py:117-177]()

---

## Common Error Handling

All function analysis endpoints implement consistent error handling:

**Binary Not Loaded:**
```json
{
  "error": "No binary loaded"
}
```
Status: `400 Bad Request`

Checked by: [plugin/server/http_server.py:216-221]()

**Missing Parameters:**
```json
{
  "error": "Missing function name parameter. Use ?name=function_name or ?functionName=function_name",
  "received": {...}
}
```
Status: `400 Bad Request`

**Function Not Found:**
```json
{
  "error": "Function not found",
  "requested_name": "invalid_func",
  "available_functions": ["main", "sub_401000", ...]
}
```
Status: `404 Not Found`

**Analysis Failed:**
```json
{
  "error": "Decompilation failed",
  "function": {...},
  "reason": "Function could not be decompiled. This might be due to missing debug information or unsupported function type."
}
```
Status: `500 Internal Server Error`

Sources: [plugin/server/http_server.py:216-221](), [plugin/server/http_server.py:1646-1670]()

---

## Integration with MCP Bridge

The MCP bridge ([bridge/binja_mcp_bridge.py]()) exposes these HTTP endpoints as MCP tools:

**Decompilation Tools:**
- `decompile_function(name_or_address)` → `/decompile`
- `get_il(name_or_address, view, ssa)` → `/il`
- `get_assembly_function(name_or_address)` → `/assembly`

**Discovery Tools:**
- `list_methods(offset, count)` → `/functions`
- `search_functions_by_name(query, offset, count)` → `/searchFunctions`
- `function_at(address)` → `/functionAt`

Each MCP tool wraps the corresponding HTTP endpoint, providing parameter validation and result formatting for LLM consumption. See [MCP Bridge Reference](#4) for complete tool documentation.

Sources: [README.md:129-181]()

---

## Usage Examples

**Example 1: Decompile a function and get metadata**
```bash
curl "http://localhost:9009/decompile?name=main"
```

**Example 2: Get MLIL SSA form for advanced analysis**
```bash
curl "http://localhost:9009/il?name=main&view=mlil&ssa=1"
```

**Example 3: Find all crypto-related functions**
```bash
curl "http://localhost:9009/searchFunctions?query=crypt&limit=50"
```

**Example 4: Identify function containing specific address**
```bash
curl "http://localhost:9009/functionAt?address=0x401234"
```

**Example 5: List all functions for enumeration**
```bash
curl "http://localhost:9009/functions?offset=0&limit=1000"
```

Sources: [README.md:92-123]()

---

# Page: Data and Memory Endpoints

# Data and Memory Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page documents HTTP endpoints for inspecting binary data and memory contents. These endpoints provide access to hexdumps, data variable declarations, and string extraction capabilities exposed by the Binary Ninja MCP server.

For function-level analysis, see [Function Analysis Endpoints](#5.2). For type system operations, see [Type System Endpoints](#5.4). For managing multiple binaries, see [Binary Management Endpoints](#5.6).

## Endpoint Overview

The data and memory endpoints provide three primary capabilities:

| Capability | Endpoints | Purpose |
|------------|-----------|---------|
| **Memory Inspection** | `/hexdump`, `/hexdumpByName` | Raw byte visualization at addresses or symbols |
| **Data Variables** | `/data`, `/getDataDecl` | Enumeration and declaration of defined data |
| **String Extraction** | `/strings`, `/allStrings`, `/strings/filter` | String discovery and search across binary |

All endpoints require a loaded binary (checked via `_check_binary_loaded()`) except `/status` and binary management endpoints.

**Sources:** [plugin/server/http_server.py:216-221]()

## Architecture: Data Access Layer

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        HexDump["/hexdump<br/>GET ?address=0x401000&length=64"]
        HexByName["/hexdumpByName<br/>GET ?name=data_100003f66"]
        GetDataDecl["/getDataDecl<br/>GET ?name=global_var&length=-1"]
        DataList["/data<br/>GET ?offset=0&limit=100&length=-1"]
        StringsPage["/strings<br/>GET ?offset=0&limit=100"]
        AllStrings["/allStrings<br/>GET"]
        StringsFilter["/strings/filter<br/>GET ?filter=password&offset=0"]
    end
    
    subgraph "Request Handler: MCPRequestHandler"
        CheckBinary["_check_binary_loaded()"]
        ParseParams["_parse_query_params()"]
        ResolveSymbol["_resolve_name_to_address(ident)"]
        CEscape["_c_escape(raw, limit)"]
    end
    
    subgraph "BinaryOperations Layer"
        CurrentView["current_view: BinaryView"]
        InferSize["infer_data_size(addr)"]
        GetDefData["get_defined_data(offset, limit, read_len)"]
        GetStrings["get_strings(offset, limit)"]
        ReadMemory["current_view.read(addr, len)"]
        GetSymbol["current_view.get_symbol_at(addr)"]
        GetDataVar["current_view.get_data_var_at(addr)"]
    end
    
    HexDump --> CheckBinary
    HexByName --> CheckBinary
    GetDataDecl --> CheckBinary
    DataList --> CheckBinary
    
    CheckBinary --> ParseParams
    ParseParams --> ResolveSymbol
    
    HexByName --> ResolveSymbol
    GetDataDecl --> ResolveSymbol
    
    ResolveSymbol --> GetSymbol
    HexDump --> InferSize
    HexByName --> InferSize
    GetDataDecl --> InferSize
    
    HexDump --> ReadMemory
    HexByName --> ReadMemory
    GetDataDecl --> ReadMemory
    
    GetDataDecl --> CEscape
    GetDataDecl --> GetDataVar
    
    DataList --> GetDefData
    StringsPage --> GetStrings
    AllStrings --> GetStrings
    StringsFilter --> GetStrings
    
    GetDefData --> CurrentView
    GetStrings --> CurrentView
    InferSize --> CurrentView
```

**Sources:** [plugin/server/http_server.py:14-28](), [plugin/server/http_server.py:117-177](), [plugin/core/binary_operations.py]()

## Hexdump Endpoints

### `/hexdump` - Address-Based Hexdump

Returns a text hexdump of memory at a specific address with aligned formatting.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | hex string | Yes | Memory address (e.g., `0x401000` or bare hex) |
| `length` | integer | No | Bytes to read; `-1` reads exact defined size if available; default: 64 |

**Response Format:** `text/plain` with aligned hexdump output

**Example Request:**
```
GET /hexdump?address=0x401000&length=128
```

**Example Response:**
```
401000  _start:
401000  48 8b 05 e9 2f 00 00  48 8d 3d c2 2f 00 00 ff  H.../.H.=./...
401010  e0 66 0f 1f 44 00 00  48 8b 05 d2 2f 00 00 48  .f..D..H..../..H
```

The implementation handles unaligned addresses by padding the first line appropriately and uses `_printable()` for ASCII representation:

**Sources:** [plugin/server/http_server.py:365-464]()

### `/hexdumpByName` - Symbol-Based Hexdump

Resolves a data symbol name to its address and returns a hexdump. Supports Binary Ninja auto-generated labels like `data_<hex>`, `byte_<hex>`, `word_<hex>`, `dword_<hex>`, `qword_<hex>`, `off_<hex>`, and `unk_<hex>`.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name`, `symbol`, or `raw_name` | string | Yes | Symbol name or auto-label |
| `length` | integer | No | Bytes to read; `-1` reads exact defined size; default: 64 |

**Example Request:**
```
GET /hexdumpByName?name=data_100003f66&length=-1
```

**Symbol Resolution Process:**

```mermaid
flowchart TD
    Input["Symbol name: 'data_100003f66'"]
    
    TryHex{"Parse as hex<br/>address?"}
    TryRaw{"get_symbol_by_raw_name()"}
    TryPretty{"get_symbol_by_name()"}
    TryPattern{"Match BN auto-label<br/>pattern?"}
    ScanVars{"Scan data_vars<br/>for match"}
    
    FoundAddr["Address + Label<br/>Found"]
    NotFound["Return None, None"]
    
    Input --> TryHex
    TryHex -->|"0x... or bare hex"| FoundAddr
    TryHex -->|No| TryRaw
    
    TryRaw -->|Found| FoundAddr
    TryRaw -->|None| TryPretty
    
    TryPretty -->|Found| FoundAddr
    TryPretty -->|None| TryPattern
    
    TryPattern -->|"Regex match<br/>(data|byte|word|...)_hex"| FoundAddr
    TryPattern -->|No match| ScanVars
    
    ScanVars -->|"name or raw_name match"| FoundAddr
    ScanVars -->|No match| NotFound
```

The `_resolve_name_to_address()` helper method implements this multi-stage resolution strategy to maximize compatibility with different symbol naming conventions.

**Sources:** [plugin/server/http_server.py:466-539](), [plugin/server/http_server.py:117-177]()

## Data Declaration Endpoint

### `/getDataDecl` - Declaration with Hexdump

Retrieves both a C-style declaration and hexdump for a data symbol or address. Returns structured JSON with type information, size, and memory contents.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name`, `symbol`, `raw_name`, or `address` | string | Yes | Data identifier |
| `length` | integer | No | Override read length (default: use defined size) |

**Response Format:** JSON

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | string | Hexadecimal address |
| `name` | string | Symbol name or label |
| `size` | integer | Data size in bytes |
| `type` | string | Type declaration (e.g., `char [16]`, `int32_t`) |
| `decl` | string | C-style declaration with initialization if applicable |
| `hexdump` | string | Aligned hexdump text |

**Example Response:**
```json
{
  "address": "0x100003f66",
  "name": "global_string",
  "size": 16,
  "type": "char [16]",
  "decl": "char [16] global_string = \"Hello, World!\\n\";",
  "hexdump": "100003f66  global_string:\n100003f66  48 65 6c 6c 6f 2c 20 57 6f 72 6c 64 21 0a 00 00  Hello, World!..\n"
}
```

### Declaration Generation Logic

The endpoint attempts to produce meaningful C declarations by inspecting Binary Ninja's type information:

```mermaid
flowchart TD
    Resolve["Resolve symbol<br/>to address + label"]
    
    GetType{"get_data_var_at(addr)<br/>.type available?"}
    InferSize["infer_data_size(addr)"]
    DefaultSize["Default: 64 bytes"]
    
    ReadBytes["current_view.read(addr, size)"]
    
    CheckCharArray{"Type is<br/>char array?"}
    EscapeInit["_c_escape() for<br/>initialization"]
    GenCharDecl["Generate:<br/>char [N] name = '...'"]
    
    HasType{"Type string<br/>available?"}
    GenTypedDecl["Generate:<br/>TYPE name;"]
    GenCommentDecl["Generate:<br/>/* size=N */ name;"]
    
    BuildHexdump["Format aligned<br/>hexdump text"]
    ReturnJSON["Return JSON with<br/>decl + hexdump"]
    
    Resolve --> GetType
    
    GetType -->|Yes| InferSize
    GetType -->|No| InferSize
    
    InferSize -->|"size > 0"| ReadBytes
    InferSize -->|"No defined size"| DefaultSize
    DefaultSize --> ReadBytes
    
    ReadBytes --> CheckCharArray
    
    CheckCharArray -->|Yes| EscapeInit
    CheckCharArray -->|No| HasType
    
    EscapeInit --> GenCharDecl
    GenCharDecl --> BuildHexdump
    
    HasType -->|Yes| GenTypedDecl
    HasType -->|No| GenCommentDecl
    
    GenTypedDecl --> BuildHexdump
    GenCommentDecl --> BuildHexdump
    
    BuildHexdump --> ReturnJSON
```

The `_c_escape()` helper converts raw bytes into C string literal format, handling escape sequences for special characters:

**Sources:** [plugin/server/http_server.py:541-639](), [plugin/server/http_server.py:179-201]()

## Data Variables Endpoint

### `/data` - List Defined Data

Enumerates all defined data variables in the binary with type information and optional preview values.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `offset` | integer | No | Pagination offset (default: 0) |
| `limit` | integer | No | Items per page (default: 100) |
| `length` or `previewLen` | integer | No | Preview bytes; `-1` reads exact defined size (default: -1) |

**Response Format:** JSON with `data` array

**Data Entry Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | string | Hexadecimal address |
| `name` | string | Symbol name or `(unnamed)` |
| `raw_name` | string\|null | Mangled/raw symbol name |
| `type` | string\|null | Type declaration |
| `size` | integer | Data size in bytes |
| `value` | string | Preview value or `(complex data)` |
| `hexdump` | string | Hexadump of preview bytes |

**Example Request:**
```
GET /data?offset=0&limit=50&length=32
```

The endpoint calls `BinaryOperations.get_defined_data()` which iterates `current_view.data_vars` and retrieves type/symbol information for each entry.

**Sources:** [plugin/server/http_server.py:298-314](), [plugin/core/binary_operations.py]()

## String Endpoints

### `/strings` - Paginated Strings

Returns strings found in the binary with pagination support.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `offset` | integer | No | Starting index (default: 0) |
| `limit` or `count` | integer | No | Items per page (default: 100) |

**Response Format:** JSON with `strings` array

**String Entry Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | string | Hexadecimal address |
| `value` | string | String content |
| `length` | integer | String length |
| `type` | string | String type (e.g., `AsciiString`, `Utf8String`) |

**Example Request:**
```
GET /strings?offset=0&limit=100
```

**Sources:** [plugin/server/http_server.py:346-353]()

### `/allStrings` - Complete String List

Returns all strings without pagination. Use with caution on large binaries.

**Request:** No parameters

**Example:**
```
GET /allStrings
```

Internally calls `get_strings(0, 2147483647)` to retrieve all entries.

**Sources:** [plugin/server/http_server.py:355-363]()

### `/strings/filter` - Filtered String Search

Searches strings by substring match (case-insensitive) with pagination.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `filter` | string | Yes | Substring to match (case-insensitive) |
| `offset` | integer | No | Starting index in filtered results (default: 0) |
| `limit` | integer | No | Items per page (default: 100) |

**Response Format:** JSON with `strings` array and `total` count

**Example Request:**
```
GET /strings/filter?filter=password&offset=0&limit=20
```

**Example Response:**
```json
{
  "strings": [
    {"address": "0x402050", "value": "Enter password:", "length": 15, "type": "AsciiString"},
    {"address": "0x402180", "value": "Invalid password", "length": 16, "type": "AsciiString"}
  ],
  "total": 2
}
```

The filtering logic retrieves all strings, applies case-insensitive substring matching, then paginates the results.

**Sources:** [plugin/server/http_server.py:641-656]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant BinOps as BinaryOperations
    participant BV as BinaryView
    
    Client->>Handler: GET /hexdumpByName?name=data_401000&length=-1
    
    Handler->>Handler: _check_binary_loaded()
    Handler->>Handler: _parse_query_params()
    
    Note over Handler: Parse name="data_401000"<br/>length=-1
    
    Handler->>Handler: _resolve_name_to_address("data_401000")
    Handler->>BV: get_symbol_by_raw_name("data_401000")
    BV-->>Handler: Symbol or None
    
    alt Symbol not found by name
        Handler->>Handler: Match regex pattern<br/>"data_([0-9a-fA-F]+)"
        Note over Handler: Extract address 0x401000
    end
    
    Handler->>BinOps: infer_data_size(0x401000)
    BinOps->>BV: get_data_var_at(0x401000)
    BV-->>BinOps: DataVariable with type
    BinOps-->>Handler: size (e.g., 16 bytes)
    
    Handler->>BV: read(0x401000, 16)
    BV-->>Handler: bytes
    
    Handler->>Handler: Format hexdump<br/>with alignment
    
    Note over Handler: Build text output:<br/>401000  data_401000:<br/>401000  48 65 6c 6c ...
    
    Handler->>Handler: _set_headers(text/plain, 200)
    Handler-->>Client: Hexdump text response
```

**Sources:** [plugin/server/http_server.py:466-539](), [plugin/server/http_server.py:117-177]()

## Size Inference and Memory Reading

The data endpoints use a consistent pattern for determining how many bytes to read:

```mermaid
flowchart LR
    Start["length parameter<br/>from request"]
    
    CheckNeg{"length < 0?"}
    InferCall["Call infer_data_size(addr)"]
    
    HasDataVar{"BinaryView has<br/>data_var_at(addr)?"}
    GetWidth["Return type.width"]
    NoInfer["Return None"]
    
    UseInferred["Use inferred size"]
    UseParam["Use parameter value"]
    DefaultSize["Use default<br/>(64 bytes)"]
    
    ReadMem["current_view.read(addr, size)"]
    
    Start --> CheckNeg
    
    CheckNeg -->|Yes| InferCall
    CheckNeg -->|No| UseParam
    
    InferCall --> HasDataVar
    
    HasDataVar -->|Yes| GetWidth
    HasDataVar -->|No| NoInfer
    
    GetWidth --> UseInferred
    NoInfer --> DefaultSize
    
    UseInferred --> ReadMem
    UseParam --> ReadMem
    DefaultSize --> ReadMem
```

The `infer_data_size()` method in `BinaryOperations` queries Binary Ninja's type system to determine the exact size of defined data:

**Sources:** [plugin/server/http_server.py:382-402](), [plugin/core/binary_operations.py]()

## Common Patterns

### Symbol Resolution Strategy

All data endpoints that accept names use `_resolve_name_to_address()` which implements a fallback chain:

1. **Hex address parsing** - Direct `0x...` or bare hex strings
2. **Raw symbol lookup** - `get_symbol_by_raw_name()`
3. **Pretty name lookup** - `get_symbol_by_name()`
4. **Auto-label pattern matching** - Regex for `(data|byte|word|dword|qword|off|unk)_<hex>`
5. **Data variable scan** - Iterate all `data_vars` checking symbol names

This ensures compatibility with both user-defined symbols and Binary Ninja's automatically generated labels.

**Sources:** [plugin/server/http_server.py:117-177]()

### Hexdump Formatting

All hexdump-generating endpoints share common formatting logic:

- **16 bytes per line** with hex and ASCII columns
- **Address alignment** - First line may be partial if address not 16-byte aligned
- **Printable characters** - ASCII 32-126 shown as-is, others as `.`
- **Header line** - Shows address and symbol name

The implementation handles partial first lines by calculating `first_pad = addr % 16` and adjusting hex/ASCII output accordingly.

**Sources:** [plugin/server/http_server.py:422-456](), [plugin/server/http_server.py:502-531](), [plugin/server/http_server.py:599-627]()

### Error Handling

Data endpoints return appropriate HTTP status codes and descriptive error messages:

| Error Condition | Status | Response |
|----------------|--------|----------|
| No binary loaded | 400 | `{"error": "No binary loaded"}` |
| Missing required parameter | 400 | `{"error": "Missing ...", "help": "..."}` |
| Symbol not found | 404 | `{"error": "Symbol not found", "ident": "..."}` |
| Invalid address format | 400 | `{"error": "Invalid address format"}` |
| Memory read failure | 500 | Returns empty bytes |

**Sources:** [plugin/server/http_server.py:216-221](), [plugin/server/http_server.py:468-477](), [plugin/server/http_server.py:543-550]()

---

# Page: Type System Endpoints

# Type System Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page documents HTTP endpoints for querying and managing Binary Ninja's type system. These endpoints allow clients to list user-defined types, search types by name, retrieve type declarations, and define new types from C code.

For endpoints that apply types to functions or variables, see [Function Analysis Endpoints](#5.2). For cross-references to types, see [Cross-Reference Endpoints](#5.5).

**Sources:** [README.md:126-181](), [plugin/server/http_server.py:316-344,842-890,1455-1468,1590-1625](), [plugin/api/endpoints.py:287-315,617-659]()

## Endpoint Overview

The type system endpoints interact with Binary Ninja's user type container, which stores struct, union, enum, and typedef definitions. All endpoints require a binary to be loaded except where noted.

| Endpoint | Method | Purpose | Pagination |
|----------|--------|---------|------------|
| `/localTypes` | GET | List all user-defined types | Yes |
| `/searchTypes` | GET | Search types by name or declaration substring | Yes |
| `/getTypeInfo` | GET | Get detailed information about a specific type | No |
| `/getUserDefinedType` | GET | Retrieve complete definition of a user-defined type | No |
| `/defineTypes` | GET/POST | Define multiple types from C code block | No |
| `/declareCType` | GET/POST | Define a single type from C declaration | No |

**Sources:** [README.md:182-210](), [plugin/server/http_server.py:316-625]()

## Type System Architecture

```mermaid
graph TB
    subgraph "HTTP Layer"
        LocalTypes["/localTypes<br/>GET"]
        SearchTypes["/searchTypes<br/>GET"]
        GetTypeInfo["/getTypeInfo<br/>GET"]
        GetUserType["/getUserDefinedType<br/>GET"]
        DefineTypes["/defineTypes<br/>GET/POST"]
        DeclareCType["/declareCType<br/>GET/POST"]
    end
    
    subgraph "Endpoints Layer"
        DefineTypesMethod["define_types(c_code)"]
        DeclareCTypeMethod["declare_c_type(c_declaration)"]
    end
    
    subgraph "BinaryOperations Layer"
        ListLocalTypes["list_local_types(offset, limit, include_libraries)"]
        SearchLocalTypes["search_local_types(term, offset, limit, include_libraries)"]
        GetTypeInfoOp["get_type_info(type_name)"]
        GetUserDefinedTypeOp["get_user_defined_type(type_name)"]
    end
    
    subgraph "Binary Ninja API"
        ParseTypesFromString["bv.parse_types_from_string(c_code)"]
        DefineUserType["bv.define_user_type(name, type_obj)"]
        UserTypeContainer["bv.user_type_container"]
        GetTypeAt["bv.get_type_at(address)"]
    end
    
    LocalTypes --> ListLocalTypes
    SearchTypes --> SearchLocalTypes
    GetTypeInfo --> GetTypeInfoOp
    GetUserType --> GetUserDefinedTypeOp
    DefineTypes --> DefineTypesMethod
    DeclareCType --> DeclareCTypeMethod
    
    DefineTypesMethod --> ParseTypesFromString
    DefineTypesMethod --> DefineUserType
    DeclareCTypeMethod --> ParseTypesFromString
    DeclareCTypeMethod --> DefineUserType
    
    ListLocalTypes --> UserTypeContainer
    SearchLocalTypes --> UserTypeContainer
    GetTypeInfoOp --> UserTypeContainer
    GetUserDefinedTypeOp --> UserTypeContainer
```

**Sources:** [plugin/server/http_server.py:14-27,316-625](), [plugin/api/endpoints.py:7-9,287-315,617-659](), [plugin/core/binary_operations.py]()

## Type Querying Endpoints

### `/localTypes` - List Local Types

Lists user-defined types in the current binary's type database with pagination support.

**Method:** `GET`

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `offset` | int | 0 | Starting index for pagination |
| `limit` or `count` | int | 100 | Maximum number of types to return |
| `includeLibraries` | bool | false | Include library types (accepts "1", "true", "True") |

**Request Example:**
```
GET /localTypes?offset=0&limit=50&includeLibraries=false
```

**Response Format:**
```json
{
  "types": [
    {
      "name": "MyStruct",
      "kind": "struct",
      "declaration": "struct MyStruct { int field1; char* field2; }"
    },
    {
      "name": "MyEnum",
      "kind": "enum",
      "declaration": "enum MyEnum { VALUE1 = 0, VALUE2 = 1 }"
    }
  ]
}
```

**Implementation:** The endpoint calls `BinaryOperations.list_local_types()` which iterates over `bv.user_type_container.types` and extracts type name, kind, and declaration string. Library types are filtered based on the `includeLibraries` parameter.

**Sources:** [plugin/server/http_server.py:316-324](), [plugin/core/binary_operations.py]()

### `/searchTypes` - Search Types by Substring

Searches local types by matching a substring against type names and declarations. Returns total count along with paginated results.

**Method:** `GET`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` or `q` | string | Yes | Search term to match against type names/declarations |
| `offset` | int | No (default: 0) | Starting index for pagination |
| `limit` or `count` | int | No (default: 100) | Maximum results (-1 for all) |
| `includeLibraries` | bool | No (default: false) | Include library types |

**Request Example:**
```
GET /searchTypes?query=Socket&offset=0&limit=20
```

**Response Format:**
```json
{
  "types": [
    {
      "name": "SocketInfo",
      "kind": "struct",
      "declaration": "struct SocketInfo { int fd; int port; }"
    }
  ],
  "query": "Socket",
  "total": 3,
  "offset": 0,
  "limit": 20,
  "includeLibraries": false
}
```

**Implementation:** The endpoint first retrieves all matching types using `BinaryOperations.search_local_types()` with `limit=-1`, then slices the result array for the requested page. This ensures accurate `total` count.

**Sources:** [plugin/server/http_server.py:326-344]()

### `/getTypeInfo` - Resolve Type Details

Resolves a type by name and returns its declaration, kind, and member information.

**Method:** `GET`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name`, `type`, or `typeName` | string | Yes | Name of the type to resolve |

**Request Example:**
```
GET /getTypeInfo?name=MyStruct
```

**Response Format:**
```json
{
  "name": "MyStruct",
  "kind": "struct",
  "declaration": "struct MyStruct { int field1; char* field2; }",
  "members": [
    {
      "name": "field1",
      "type": "int",
      "offset": 0
    },
    {
      "name": "field2",
      "type": "char*",
      "offset": 4
    }
  ],
  "size": 8
}
```

**Implementation:** Calls `BinaryOperations.get_type_info()` which looks up the type in `bv.user_type_container` and extracts detailed member information for structs/unions, or enum member values for enums.

**Sources:** [plugin/server/http_server.py:1455-1468](), [plugin/core/binary_operations.py]()

### `/getUserDefinedType` - Get User-Defined Type

Retrieves the complete definition of a user-defined type (struct, enum, typedef, or union) by name.

**Method:** `GET`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Name of the user-defined type |

**Request Example:**
```
GET /getUserDefinedType?name=ComplexStruct
```

**Response Format:**
```json
{
  "name": "ComplexStruct",
  "type": "struct ComplexStruct { int a; struct Inner { char b; } nested; }",
  "kind": "struct"
}
```

**Error Response (404):**
```json
{
  "error": "Type not found",
  "requested_type": "NonExistentType",
  "available_types": {
    "ComplexStruct": "struct ComplexStruct {...}",
    "MyEnum": "enum MyEnum {...}"
  }
}
```

**Implementation:** The endpoint calls `BinaryOperations.get_user_defined_type()` which accesses `bv.user_type_container.types` directly. On error, it enumerates available types for debugging.

**Sources:** [plugin/server/http_server.py:842-890]()

## Type Definition Endpoints

### `/defineTypes` - Define Multiple Types from C Code

Parses a C code block and defines all types found within it. Accepts multiple type definitions (structs, enums, typedefs, unions) in a single request.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `cCode` | string | Yes | C code string containing type definitions |

**Request Example (GET):**
```
GET /defineTypes?cCode=struct%20Point%20%7B%20int%20x%3B%20int%20y%3B%20%7D%3B
```

**Request Example (POST with JSON):**
```json
POST /defineTypes
Content-Type: application/json

{
  "cCode": "struct Point { int x; int y; }; typedef struct Point Point_t;"
}
```

**Response Format:**
```json
{
  "Point": "struct Point",
  "Point_t": "Point_t"
}
```

**Implementation:** The endpoint calls `BinaryNinjaEndpoints.define_types()` which:
1. Parses the C code using `bv.parse_types_from_string(c_code)`
2. Iterates over `parse_result.types`
3. Defines each type with `bv.define_user_type(name, type_obj)`
4. Returns a mapping of defined type names to their string representations

**Error Handling:** If parsing fails, returns a 500 error with the exception message.

**Sources:** [plugin/server/http_server.py:1590-1605](), [plugin/api/endpoints.py:287-315]()

### `/declareCType` - Define Single Type from Declaration

Creates or updates a single type from a C declaration. Simpler than `/defineTypes` for single-type operations.

**Method:** `GET` or `POST`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `declaration`, `cDecl`, `cDeclaration`, or `decl` | string | Yes | Single C type declaration |

**Request Example (GET):**
```
GET /declareCType?declaration=typedef%20struct%20%7B%20int%20a%3B%20%7D%20Foo%3B
```

**Request Example (POST):**
```json
POST /declareCType
Content-Type: application/json

{
  "declaration": "enum Status { OK = 0, ERROR = 1 };"
}
```

**Response Format:**
```json
{
  "defined_types": {
    "Status": "enum Status"
  },
  "count": 1
}
```

**Implementation:** The endpoint calls `BinaryNinjaEndpoints.declare_c_type()` which:
1. Strips whitespace and validates the declaration
2. Parses using `bv.parse_types_from_string(decl)`
3. Defines each resulting type with `bv.define_user_type(name, type_obj)`
4. Returns defined types and count

**Error Handling:**
- Returns 400 if declaration is empty or parsing fails
- Returns 400 if no named types found in the declaration

**Sources:** [plugin/server/http_server.py:1606-1625](), [plugin/api/endpoints.py:617-659]()

## Type System Request Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant HTTP as "MCPRequestHandler"
    participant Endpoints as "BinaryNinjaEndpoints"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    Note over Client,BN: Type Definition Flow
    Client->>HTTP: POST /defineTypes<br/>cCode="struct Foo { int x; };"
    HTTP->>HTTP: "_parse_post_params()"
    HTTP->>Endpoints: "define_types(c_code)"
    Endpoints->>BN: "bv.parse_types_from_string(c_code)"
    BN-->>Endpoints: "ParseResult{types: {'Foo': Type}}"
    Endpoints->>BN: "bv.define_user_type('Foo', type_obj)"
    BN-->>Endpoints: "success"
    Endpoints-->>HTTP: "{'Foo': 'struct Foo'}"
    HTTP-->>Client: "JSON response"
    
    Note over Client,BN: Type Query Flow
    Client->>HTTP: GET /searchTypes?query=Foo
    HTTP->>HTTP: "_parse_query_params()"
    HTTP->>BinOps: "search_local_types('Foo', 0, -1)"
    BinOps->>BN: "bv.user_type_container.types"
    BN-->>BinOps: "type dictionary"
    BinOps->>BinOps: "filter by substring match"
    BinOps-->>HTTP: "matching types array"
    HTTP->>HTTP: "paginate results"
    HTTP-->>Client: "JSON with types, total, offset"
```

**Sources:** [plugin/server/http_server.py:71-73,326-344,1590-1605](), [plugin/api/endpoints.py:287-315](), [plugin/core/binary_operations.py]()

## Common Type System Workflows

```mermaid
graph TB
    subgraph "Workflow 1: Define Custom Types"
        W1Start["LLM analyzes binary<br/>identifies data structures"]
        W1Define["POST /defineTypes<br/>cCode with struct definitions"]
        W1Verify["GET /localTypes<br/>confirm types created"]
        W1Apply["Use types in xrefs<br/>or set_local_variable_type"]
        
        W1Start --> W1Define
        W1Define --> W1Verify
        W1Verify --> W1Apply
    end
    
    subgraph "Workflow 2: Explore Existing Types"
        W2List["GET /localTypes<br/>browse available types"]
        W2Search["GET /searchTypes<br/>find specific type"]
        W2Details["GET /getTypeInfo<br/>examine structure details"]
        W2Xrefs["GET /getXrefsToType<br/>find usage locations"]
        
        W2List --> W2Search
        W2Search --> W2Details
        W2Details --> W2Xrefs
    end
    
    subgraph "Workflow 3: Iterative Refinement"
        W3Decompile["GET /decompile<br/>view function code"]
        W3Identify["Identify struct patterns<br/>in decompiled code"]
        W3Declare["POST /declareCType<br/>define struct"]
        W3Retype["POST /setLocalVariableType<br/>apply type to variables"]
        W3Reanalyze["Binary Ninja reanalyzes<br/>with new type info"]
        
        W3Decompile --> W3Identify
        W3Identify --> W3Declare
        W3Declare --> W3Retype
        W3Retype --> W3Reanalyze
        W3Reanalyze --> W3Decompile
    end
```

**Sources:** [README.md:98-123](), [plugin/server/http_server.py:316-625](), [plugin/api/endpoints.py:287-736]()

## Parameter Flexibility

The type system endpoints support multiple parameter name variants for compatibility with different clients:

### Type Identifier Parameters

The `/getTypeInfo`, `/getUserDefinedType`, and cross-reference endpoints accept any of:
- `name` - Primary parameter name
- `type` - Common alternative
- `typeName` - Verbose form

**Example:**
```
GET /getTypeInfo?name=MyStruct
GET /getTypeInfo?type=MyStruct
GET /getTypeInfo?typeName=MyStruct
```

### Pagination Parameters

Pagination endpoints accept:
- `limit` or `count` - Results per page (default: 100)
- `offset` - Starting index (default: 0)

Special value: `count=-1` or `limit=-1` returns all results (used internally by `/searchTypes` to calculate total count).

### Declaration Parameters

The `/declareCType` endpoint accepts:
- `declaration` - Primary parameter
- `cDecl` - Short form
- `cDeclaration` - Verbose form
- `decl` - Abbreviated

**Sources:** [plugin/server/http_server.py:326-344,842-890,1455-1625]()

## Type System Integration Points

### User Type Container

All type queries access Binary Ninja's `user_type_container` object, which stores types defined by the user (as opposed to types from debug info or binary metadata). The container is accessed via:

```
bv.user_type_container.types
```

This returns a dictionary where:
- Keys are type IDs (internal identifiers)
- Values are tuples of `(type_name, NamedTypeReference)`

### Type Parsing

Type definitions use Binary Ninja's C parser:

```
parse_result = bv.parse_types_from_string(c_code)
```

The result object contains:
- `types` - Dictionary mapping type names to Type objects
- `variables` - Any variable declarations found
- `functions` - Any function declarations found

### Type Application

Defined types can be applied through multiple endpoints:
- `/setFunctionPrototype` - Apply function type to a function ([5.2](#5.2))
- `/setLocalVariableType` - Apply type to local variable ([5.2](#5.2))
- Cross-reference endpoints - Find where types are used ([5.5](#5.5))

**Sources:** [plugin/api/endpoints.py:287-315,617-736](), [plugin/core/binary_operations.py]()

## Error Handling

### Type Not Found (404)

When a requested type doesn't exist, endpoints return available types for reference:

```json
{
  "error": "Type not found",
  "requested_type": "NonExistent",
  "available_types": {
    "ExistingType1": "struct ExistingType1 {...}",
    "ExistingType2": "enum ExistingType2 {...}"
  }
}
```

### Parse Errors (400)

Type definition endpoints return detailed parse errors:

```json
{
  "error": "Failed to parse declaration: syntax error at line 1"
}
```

### No Binary Loaded (400)

All type endpoints except `/status` require a loaded binary:

```json
{
  "error": "No binary loaded"
}
```

**Sources:** [plugin/server/http_server.py:216-221,842-890,1590-1625]()

---

# Page: Cross-Reference Endpoints

# Cross-Reference Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



## Purpose and Scope

This page documents the HTTP endpoints that provide cross-reference (xref) analysis capabilities in the Binary Ninja MCP system. Cross-references identify where addresses, types, structs, fields, enums, and unions are used throughout a binary. These endpoints enable clients to understand data flow, type usage, and code relationships.

For general endpoint information, see [Endpoint Overview](#5.1). For type definition and management operations, see [Type System Endpoints](#5.4).

## Overview

Cross-reference endpoints expose Binary Ninja's reference tracking capabilities through HTTP. They allow clients to:

- Find all code and data references to a specific address
- Locate all usages of a struct, including field accesses
- Identify where types appear in global variables and HLIL expressions
- Discover enum member constant matches in code
- Track union member usage and references

All cross-reference endpoints are accessed via `GET` requests and return JSON responses. They require a binary to be loaded before use.

**Sources:** [plugin/server/http_server.py:1372-1588](), [README.md:145-153]()

## Cross-Reference Endpoint Architecture

```mermaid
graph TB
    subgraph "HTTP Endpoints (MCPRequestHandler)"
        GetXrefsTo["/getXrefsTo<br/>Address References"]
        GetXrefsToField["/getXrefsToField<br/>Field References"]
        GetXrefsToStruct["/getXrefsToStruct<br/>Struct Usage"]
        GetXrefsToType["/getXrefsToType<br/>Type Usage"]
        GetXrefsToEnum["/getXrefsToEnum<br/>Enum Constants"]
        GetXrefsToUnion["/getXrefsToUnion<br/>Union Usage"]
        GetTypeInfo["/getTypeInfo<br/>Type Resolution"]
    end
    
    subgraph "BinaryOperations Methods"
        GetXrefsAddr["get_xrefs_to_address()"]
        GetXrefsField["get_xrefs_to_field()"]
        GetXrefsStruct["get_xrefs_to_struct()"]
        GetXrefsType["get_xrefs_to_type()"]
        GetXrefsEnum["get_xrefs_to_enum()"]
        GetXrefsUnion["get_xrefs_to_union()"]
        GetTypeInfoOp["get_type_info()"]
    end
    
    subgraph "Binary Ninja API"
        CodeRefs["get_code_refs()"]
        DataRefs["get_data_refs()"]
        TypeDB["user_type_container"]
        DataVars["data_vars"]
        HLIL["HLIL AST"]
    end
    
    GetXrefsTo --> GetXrefsAddr
    GetXrefsToField --> GetXrefsField
    GetXrefsToStruct --> GetXrefsStruct
    GetXrefsToType --> GetXrefsType
    GetXrefsToEnum --> GetXrefsEnum
    GetXrefsToUnion --> GetXrefsUnion
    GetTypeInfo --> GetTypeInfoOp
    
    GetXrefsAddr --> CodeRefs
    GetXrefsAddr --> DataRefs
    GetXrefsField --> HLIL
    GetXrefsStruct --> TypeDB
    GetXrefsStruct --> DataVars
    GetXrefsType --> TypeDB
    GetXrefsType --> HLIL
    GetXrefsEnum --> HLIL
    GetXrefsUnion --> TypeDB
    GetTypeInfoOp --> TypeDB
```

This diagram shows how cross-reference endpoints in `MCPRequestHandler` delegate to corresponding `BinaryOperations` methods, which in turn query various Binary Ninja API components to gather reference information.

**Sources:** [plugin/server/http_server.py:14-27](), [plugin/server/http_server.py:1372-1588]()

## Address Cross-References

### Endpoint: `/getXrefsTo`

Retrieves all code and data references to a specific address.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `address` | string | Yes | Target address in hex (e.g., `0x401000`) or decimal format |

**Request Example:**
```
GET /getXrefsTo?address=0x401000
```

**Response Format:**
```json
{
  "address": "0x401000",
  "code_refs": [
    {"address": "0x401234", "function": "main"},
    {"address": "0x401456", "function": "init"}
  ],
  "data_refs": [
    {"address": "0x403000", "type": "pointer"}
  ]
}
```

**Error Responses:**

| Status Code | Condition | Response |
|-------------|-----------|----------|
| 400 | Missing address parameter | `{"error": "Missing address parameter", "help": "..."}` |
| 400 | Invalid address format | `{"error": "Invalid address format"}` |
| 500 | Internal processing error | `{"error": "..."}` |

**Implementation:** The endpoint parses the address parameter, converts it to an integer, and calls `binary_ops.get_xrefs_to_address()` which internally uses Binary Ninja's `get_code_refs()` and `get_data_refs()` methods.

**Sources:** [plugin/server/http_server.py:1372-1391](), [README.md:145]()

## Type System Cross-References

### Struct Cross-References

#### Endpoint: `/getXrefsToStruct`

Returns all usages of a struct, including member accesses, global variables with the struct type, and code references.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` (or `struct`, `structName`) | string | Yes | Name of the struct to query |

**Request Example:**
```
GET /getXrefsToStruct?name=file_header
```

**Response Format:**
```json
{
  "struct": "file_header",
  "members": [
    {"field": "magic", "references": [...]},
    {"field": "size", "references": [...]}
  ],
  "globals": [
    {"address": "0x404000", "name": "g_header"}
  ],
  "code_refs": [...]
}
```

**Sources:** [plugin/server/http_server.py:1417-1434](), [README.md:151]()

#### Endpoint: `/getXrefsToField`

Retrieves all references to a specific field within a struct.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `struct` (or `structName`) | string | Yes | Name of the struct containing the field |
| `field` (or `fieldName`) | string | Yes | Name of the field within the struct |

**Request Example:**
```
GET /getXrefsToField?struct=file_header&field=magic
```

**Response Format:**
```json
{
  "struct": "file_header",
  "field": "magic",
  "references": [
    {
      "address": "0x401234",
      "function": "validate_header",
      "context": "if (header->magic == 0x12345678)"
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1393-1415](), [README.md:150]()

### General Type Cross-References

#### Endpoint: `/getXrefsToType`

Finds all usages of a type, including in global variables, function prototypes, and HLIL expressions.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` (or `type`, `typeName`) | string | Yes | Name of the type to query |

**Request Example:**
```
GET /getXrefsToType?name=custom_struct
```

**Response Format:**
```json
{
  "type": "custom_struct",
  "globals": [
    {"address": "0x404000", "name": "instance1"},
    {"address": "0x404100", "name": "instance2"}
  ],
  "code_refs": [
    {"address": "0x401234", "function": "process_data"}
  ],
  "hlil_matches": [
    {"function": "init", "usage": "cast to custom_struct*"}
  ]
}
```

**Sources:** [plugin/server/http_server.py:1436-1453](), [README.md:152]()

#### Endpoint: `/getTypeInfo`

Resolves a type and returns its full declaration, kind, and member information.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` (or `type`, `typeName`) | string | Yes | Name of the type to resolve |

**Request Example:**
```
GET /getTypeInfo?name=file_header
```

**Response Format:**
```json
{
  "name": "file_header",
  "kind": "struct",
  "declaration": "struct file_header { uint32_t magic; uint32_t size; }",
  "members": [
    {"name": "magic", "type": "uint32_t", "offset": 0},
    {"name": "size", "type": "uint32_t", "offset": 4}
  ],
  "size": 8
}
```

**Sources:** [plugin/server/http_server.py:1455-1468](), [README.md:154]()

### Enum Cross-References

#### Endpoint: `/getXrefsToEnum`

Locates enum usage by matching member constant values in code.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` (or `enum`, `enumName`) | string | Yes | Name of the enum to query |

**Request Example:**
```
GET /getXrefsToEnum?name=ErrorCode
```

**Response Format:**
```json
{
  "enum": "ErrorCode",
  "members": [
    {
      "name": "ERROR_SUCCESS",
      "value": 0,
      "matches": [
        {"address": "0x401234", "function": "check_result"}
      ]
    },
    {
      "name": "ERROR_INVALID",
      "value": -1,
      "matches": [
        {"address": "0x401567", "function": "validate"}
      ]
    }
  ]
}
```

**Sources:** [plugin/server/http_server.py:1472-1489](), [README.md:149]()

### Union Cross-References

#### Endpoint: `/getXrefsToUnion`

Returns all references to a union, including member accesses, global variables, and code references.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` (or `union`, `unionName`) | string | Yes | Name of the union to query |

**Request Example:**
```
GET /getXrefsToUnion?name=value_union
```

**Response Format:**
```json
{
  "union": "value_union",
  "members": [
    {"field": "int_val", "references": [...]},
    {"field": "float_val", "references": [...]}
  ],
  "globals": [
    {"address": "0x405000", "name": "temp_val"}
  ],
  "code_refs": [...]
}
```

**Sources:** [plugin/server/http_server.py:1571-1588](), [README.md:153]()

## Cross-Reference Request Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Handler as "MCPRequestHandler"
    participant Parser as "Query Parser"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    Client->>Handler: "GET /getXrefsToField?struct=header&field=magic"
    Handler->>Parser: "_parse_query_params()"
    Parser-->>Handler: "{'struct': 'header', 'field': 'magic'}"
    
    Handler->>Handler: "Validate parameters"
    alt Missing parameters
        Handler-->>Client: "400: Missing parameters"
    end
    
    Handler->>BinOps: "get_xrefs_to_field('header', 'magic')"
    BinOps->>BN: "Query user_type_container"
    BN-->>BinOps: "Type definition"
    
    BinOps->>BN: "Iterate functions"
    loop Each function
        BinOps->>BN: "Get HLIL"
        BinOps->>BinOps: "Scan for field access"
    end
    BN-->>BinOps: "Field references"
    
    BinOps-->>Handler: "Reference list"
    Handler->>Handler: "_send_json_response()"
    Handler-->>Client: "200: JSON response"
```

This sequence diagram illustrates the typical flow of a cross-reference request. The handler parses query parameters, validates them, delegates to `BinaryOperations`, which queries the Binary Ninja API and returns structured reference data.

**Sources:** [plugin/server/http_server.py:71-73](), [plugin/server/http_server.py:1393-1415]()

## Parameter Flexibility

All cross-reference endpoints support parameter aliases for convenience:

**Address References:**
- `address` parameter accepts hex (`0x401000`) or decimal format

**Type/Struct References:**
- `name`, `type`, `typeName` are aliases for the type identifier
- `struct`, `structName` are aliases for struct names
- `field`, `fieldName` are aliases for field names
- `enum`, `enumName` are aliases for enum names
- `union`, `unionName` are aliases for union names

This flexibility accommodates different client conventions without requiring strict parameter naming.

**Sources:** [plugin/server/http_server.py:1374](), [plugin/server/http_server.py:1394-1395](), [plugin/server/http_server.py:1418](), [plugin/server/http_server.py:1437](), [plugin/server/http_server.py:1473](), [plugin/server/http_server.py:1572]()

## Error Handling

### Common Error Patterns

| Error Type | Status Code | Response Pattern |
|------------|-------------|------------------|
| Missing parameters | 400 | `{"error": "Missing ...", "help": "...", "received": {...}}` |
| Invalid format | 400 | `{"error": "Invalid ... format"}` |
| Type not found | 404 | `{"error": "Type not found", "requested_type": "..."}` |
| Processing error | 500 | `{"error": "..."}` |

All errors are logged to Binary Ninja's logging system using `bn.log_error()` for debugging purposes.

**Sources:** [plugin/server/http_server.py:1375-1382](), [plugin/server/http_server.py:1397-1404]()

## Cross-Reference Type Matrix

```mermaid
graph LR
    subgraph "Reference Sources"
        Code["Code References<br/>(Instructions)"]
        Data["Data References<br/>(Global Variables)"]
        HLIL["HLIL Expressions<br/>(Type Casts, Accesses)"]
    end
    
    subgraph "Reference Targets"
        Addr["Address"]
        Struct["Struct"]
        Field["Struct Field"]
        Type["Generic Type"]
        Enum["Enum"]
        Union["Union"]
    end
    
    Code --> Addr
    Data --> Addr
    Code --> Field
    HLIL --> Field
    Data --> Struct
    HLIL --> Struct
    Data --> Type
    HLIL --> Type
    HLIL --> Enum
    Data --> Union
    HLIL --> Union
```

This diagram categorizes the types of references that each endpoint searches for. Address references include both code and data references. Type-related references primarily come from HLIL analysis and global variable declarations.

**Sources:** [plugin/server/http_server.py:1372-1588]()

## Integration with Type System Endpoints

Cross-reference endpoints complement type system endpoints ([Type System Endpoints](#5.4)):

- Use `/localTypes` or `/searchTypes` to discover available types before querying references
- Use `/getTypeInfo` to understand a type's structure before analyzing field references
- Use `/defineTypes` or `/declareCType` to create types, then use cross-reference endpoints to track their usage

**Example workflow:**
1. `/searchTypes?query=header` - Find types matching "header"
2. `/getTypeInfo?name=file_header` - Get struct member details
3. `/getXrefsToField?struct=file_header&field=magic` - Find where `magic` field is accessed
4. `/getXrefsToStruct?name=file_header` - Find all struct usages

**Sources:** [plugin/server/http_server.py:316-344](), [plugin/server/http_server.py:1417-1468]()

## Common Use Cases

### Finding Function Callers

To find all functions that call a specific address:
```
GET /getXrefsTo?address=0x401000
```

Filter the `code_refs` in the response to identify calling functions.

### Tracking Struct Usage

To understand how a struct is used throughout the binary:
```
GET /getXrefsToStruct?name=config_data
```

The response includes all member accesses, global instances, and code references.

### Analyzing Field Accesses

To find all locations where a specific field is read or written:
```
GET /getXrefsToField?struct=config_data&field=flags
```

Useful for understanding data flow and security-critical field access patterns.

### Identifying Enum Constants

To find where enum values appear as constants:
```
GET /getXrefsToEnum?name=OperationType
```

Helps identify switch statements and conditional logic using enum values.

**Sources:** [README.md:109-123](), [plugin/server/http_server.py:1372-1588]()

---

# Page: Binary Management Endpoints

# Binary Management Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page documents the HTTP endpoints for managing multiple open binaries within Binary Ninja. These endpoints allow clients to list all currently loaded binary files and switch the active target for subsequent analysis operations.

For endpoints related to analyzing functions, see [Function Analysis Endpoints](#5.2). For type system operations, see [Type System Endpoints](#5.4).

## Overview

Binary Ninja MCP supports simultaneous management of multiple loaded binaries. While the Binary Ninja UI may have several binary files open in tabs, the MCP server maintains a registry of these binaries and tracks which one is currently active for API operations. The binary management endpoints provide:

- **Listing**: Enumerate all registered/open binaries with metadata
- **Selection**: Switch the active binary target for subsequent operations
- **Status tracking**: Identify which binary is currently selected

All non-management endpoints (decompilation, IL retrieval, type queries, etc.) operate on the currently active binary.

**Sources:** [README.md:156-193](), [plugin/server/http_server.py:265-274]()

## Multi-Binary Architecture

```mermaid
graph TB
    subgraph "BinaryOperations Layer"
        ViewRegistry["_binary_views: Dict[str, BinaryView]"]
        CurrentView["current_view: BinaryView"]
        RegisterMethod["register_binary_view(view)"]
        SelectMethod["select_view(identifier)"]
        ListMethod["list_open_binaries()"]
    end
    
    subgraph "HTTP Endpoints"
        ListEndpoint["/binaries<br/>/views"]
        SelectEndpoint["/selectBinary<br/>?view=id|filename"]
    end
    
    subgraph "Endpoint Layer"
        FormatHelper["_format_binary_listing(raw)"]
        ListBinaries["list_binaries()"]
        SelectBinary["select_binary(ident)"]
    end
    
    subgraph "Binary Ninja Core"
        BV1["BinaryView: file1.exe"]
        BV2["BinaryView: file2.elf"]
        BV3["BinaryView: lib.so"]
    end
    
    ListEndpoint --> ListBinaries
    SelectEndpoint --> SelectBinary
    
    ListBinaries --> FormatHelper
    FormatHelper --> ListMethod
    SelectBinary --> SelectMethod
    
    RegisterMethod --> ViewRegistry
    SelectMethod --> ViewRegistry
    SelectMethod --> CurrentView
    ListMethod --> ViewRegistry
    
    ViewRegistry -.-> BV1
    ViewRegistry -.-> BV2
    ViewRegistry -.-> BV3
    CurrentView -.-> BV2
    
    style CurrentView fill:#f9f9f9
    style ViewRegistry fill:#f9f9f9
```

**Figure 1: Multi-Binary Management System**

The system maintains an internal registry (`_binary_views`) mapping unique identifiers to `BinaryView` objects. The `current_view` pointer indicates which binary receives subsequent API calls. Binaries are automatically registered when opened in Binary Ninja's UI through the `UIContextNotification` hooks.

**Sources:** [plugin/core/binary_operations.py](), [plugin/api/endpoints.py:24-95]()

## Endpoint Reference

### List Binaries

Lists all currently managed binaries with metadata and selection identifiers.

| Property | Value |
|----------|-------|
| **Path** | `/binaries` or `/views` |
| **Method** | `GET` |
| **Parameters** | None |
| **Authentication** | None (localhost only) |

**Response Format:**

```json
{
  "binaries": [
    {
      "id": "1",
      "view_id": "00001a2b",
      "filename": "/path/to/binary.exe",
      "basename": "binary.exe",
      "active": true,
      "selectors": ["1", "00001a2b", "/path/to/binary.exe", "binary.exe"]
    },
    {
      "id": "2",
      "view_id": "00003c4d",
      "filename": "/path/to/library.so",
      "basename": "library.so",
      "active": false,
      "selectors": ["2", "00003c4d", "/path/to/library.so", "library.so"]
    }
  ]
}
```

**Field Descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Sequential ordinal (1-based) for user-friendly selection |
| `view_id` | string | Internal BinaryView identifier from Binary Ninja |
| `filename` | string | Absolute path to the binary file |
| `basename` | string | File name without directory path |
| `active` | boolean | Whether this binary is currently selected |
| `selectors` | string[] | All valid identifiers that can be used with `/selectBinary` |

The `id` field provides a stable, 1-based index for command-line or LLM-based selection (e.g., "select binary 1"). The `selectors` array shows all acceptable values for the `/selectBinary` endpoint, allowing selection by ordinal, view ID, full path, or basename.

**Sources:** [plugin/server/http_server.py:265-267](), [plugin/api/endpoints.py:52-59](), [plugin/api/endpoints.py:25-50]()

### Select Binary

Changes the active binary for subsequent operations.

| Property | Value |
|----------|-------|
| **Path** | `/selectBinary` |
| **Method** | `GET` |
| **Parameters** | `view` (required) |
| **Authentication** | None (localhost only) |

**Query Parameters:**

| Parameter | Aliases | Type | Required | Description |
|-----------|---------|------|----------|-------------|
| `view` | `binary`, `id`, `file` | string | Yes | Binary identifier (ordinal, view_id, filename, or basename) |

**Examples:**

```
GET /selectBinary?view=1
GET /selectBinary?view=00001a2b
GET /selectBinary?view=/path/to/binary.exe
GET /selectBinary?view=binary.exe
```

**Success Response:**

```json
{
  "status": "ok",
  "selected": {
    "id": "1",
    "view_id": "00001a2b",
    "filename": "/path/to/binary.exe",
    "basename": "binary.exe",
    "active": true,
    "selectors": ["1", "00001a2b", "/path/to/binary.exe", "binary.exe"]
  }
}
```

**Error Response (Binary Not Found):**

```json
{
  "error": "Binary not found: nonexistent.exe",
  "available": [
    {
      "id": "1",
      "view_id": "00001a2b",
      "filename": "/path/to/binary.exe",
      "basename": "binary.exe",
      "active": true,
      "selectors": ["1", "00001a2b", "/path/to/binary.exe", "binary.exe"]
    }
  ]
}
```

When a binary cannot be found, the error response includes the full list of available binaries to assist with correction.

**Sources:** [plugin/server/http_server.py:269-274](), [plugin/api/endpoints.py:61-95]()

## Implementation Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Server as "MCPRequestHandler"
    participant Endpoints as "BinaryNinjaEndpoints"
    participant BinOps as "BinaryOperations"
    participant Registry as "_binary_views Dict"
    
    Note over Client,Registry: List Binaries Flow
    
    Client->>Server: GET /binaries
    Server->>Endpoints: list_binaries()
    Endpoints->>BinOps: list_open_binaries()
    BinOps->>Registry: Iterate all views
    Registry-->>BinOps: Raw view data
    BinOps-->>Endpoints: List[{id, filename, active}]
    Endpoints->>Endpoints: _format_binary_listing(raw)
    Note over Endpoints: Add ordinals, basenames, selectors
    Endpoints-->>Server: {binaries: [...]}
    Server-->>Client: JSON response
    
    Note over Client,Registry: Select Binary Flow
    
    Client->>Server: GET /selectBinary?view=2
    Server->>Endpoints: select_binary("2")
    Endpoints->>BinOps: select_view("2")
    BinOps->>Registry: Match identifier
    Note over BinOps: Try ordinal, view_id, filename, basename
    Registry-->>BinOps: Matching BinaryView
    BinOps->>BinOps: Update current_view pointer
    BinOps-->>Endpoints: {id, filename, ...}
    Endpoints->>Endpoints: _format_binary_listing()
    Endpoints-->>Server: {status: "ok", selected: {...}}
    Server-->>Client: JSON response
```

**Figure 2: Binary Management Request Flow**

The listing operation retrieves raw binary metadata from `BinaryOperations`, then formats it with user-friendly ordinals and selector arrays. The selection operation attempts to match the provided identifier against multiple fields (ordinal, view_id, filename, basename) in order, updating the `current_view` pointer upon success.

**Sources:** [plugin/server/http_server.py:265-274](), [plugin/api/endpoints.py:25-95]()

## Identifier Resolution Strategy

The `select_binary` method resolves identifiers using the following precedence:

```mermaid
flowchart TD
    Start["Identifier: '2'"] --> Ordinal{"Match ordinal<br/>in formatted list?"}
    Ordinal -->|Yes| SelectOrd["Select by position"]
    Ordinal -->|No| ViewID{"Match view_id<br/>in registry?"}
    
    ViewID -->|Yes| SelectVID["Select by view_id"]
    ViewID -->|No| FullPath{"Match full<br/>filename path?"}
    
    FullPath -->|Yes| SelectFull["Select by filename"]
    FullPath -->|No| Basename{"Match basename?"}
    
    Basename -->|Yes| SelectBase["Select by basename"]
    Basename -->|No| NotFound["Return error with<br/>available binaries"]
    
    SelectOrd --> Success["Update current_view"]
    SelectVID --> Success
    SelectFull --> Success
    SelectBase --> Success
    
    style Success fill:#f9f9f9
    style NotFound fill:#f9f9f9
```

**Figure 3: Binary Identifier Resolution**

This multi-level resolution allows flexible selection: users can reference binaries by simple ordinals (1, 2, 3), internal IDs (for programmatic use), full paths (for unambiguous selection), or basenames (for convenience). Basenames must be unique within the open binary set to avoid ambiguity.

**Sources:** [plugin/api/endpoints.py:61-95](), [plugin/core/binary_operations.py]()

## Response Formatting

### Ordinal Assignment

The `_format_binary_listing` helper [plugin/api/endpoints.py:25-50]() assigns 1-based sequential ordinals to binaries. These ordinals remain stable across a single listing response but may change if binaries are closed and reopened. The ordinals simplify LLM-driven workflows where natural language like "analyze the second binary" can be directly translated to `?view=2`.

### Selector Generation

Each binary entry includes a `selectors` array containing all valid identifiers:

```json
{
  "id": "1",
  "view_id": "00001a2b",
  "filename": "/home/user/bins/target.elf",
  "basename": "target.elf",
  "selectors": ["1", "00001a2b", "/home/user/bins/target.elf", "target.elf"]
}
```

This array is generated by collecting unique, non-null values from the `id`, `view_id`, `filename`, and `basename` fields. Clients can present these options to users or store them for later use.

**Sources:** [plugin/api/endpoints.py:25-50]()

## Integration with Analysis Endpoints

All analysis endpoints implicitly operate on the binary referenced by `BinaryOperations.current_view`:

| Endpoint Category | Affected Operations |
|-------------------|---------------------|
| Function Analysis | `/decompile`, `/assembly`, `/il`, `/functions` |
| Type System | `/localTypes`, `/searchTypes`, `/defineTypes` |
| Data Inspection | `/strings`, `/hexdump`, `/data` |
| Cross-References | `/getXrefsTo`, `/getXrefsToType`, `/getXrefsToField` |
| Code Modification | `/rename/function`, `/comment`, `/setFunctionPrototype` |

Before calling these endpoints, clients should verify or explicitly set the active binary using `/selectBinary`. The `/status` endpoint [plugin/server/http_server.py:238-246]() reports the currently loaded binary:

```json
{
  "loaded": true,
  "filename": "/path/to/current.exe"
}
```

**Sources:** [plugin/server/http_server.py:216-227](), [plugin/core/binary_operations.py]()

## Error Handling

### Binary Not Found

When an identifier doesn't match any registered binary, the response includes all available binaries:

```json
{
  "error": "Binary not found: xyz.bin",
  "available": [
    {
      "id": "1",
      "view_id": "00001a2b",
      "filename": "/path/to/binary.exe",
      "basename": "binary.exe",
      "active": true,
      "selectors": ["1", "00001a2b", "/path/to/binary.exe", "binary.exe"]
    }
  ]
}
```

This design assists LLM clients in auto-correcting: the model can inspect the `available` array and retry with a valid selector.

### Empty Registry

If no binaries are registered (e.g., Binary Ninja was started but no files opened), `/binaries` returns:

```json
{
  "binaries": []
}
```

Subsequent analysis operations will fail with "No binary loaded" errors until a binary is opened in Binary Ninja's UI.

**Sources:** [plugin/api/endpoints.py:61-95]()

## Usage Examples

### List All Open Binaries

```bash
curl http://localhost:9009/binaries
```

Response:
```json
{
  "binaries": [
    {
      "id": "1",
      "view_id": "00001a2b",
      "filename": "/home/user/malware.exe",
      "basename": "malware.exe",
      "active": true,
      "selectors": ["1", "00001a2b", "/home/user/malware.exe", "malware.exe"]
    },
    {
      "id": "2",
      "view_id": "00003c4d",
      "filename": "/home/user/libcrypto.so",
      "basename": "libcrypto.so",
      "active": false,
      "selectors": ["2", "00003c4d", "/home/user/libcrypto.so", "libcrypto.so"]
    }
  ]
}
```

### Switch to Second Binary by Ordinal

```bash
curl "http://localhost:9009/selectBinary?view=2"
```

Response:
```json
{
  "status": "ok",
  "selected": {
    "id": "2",
    "view_id": "00003c4d",
    "filename": "/home/user/libcrypto.so",
    "basename": "libcrypto.so",
    "active": true,
    "selectors": ["2", "00003c4d", "/home/user/libcrypto.so", "libcrypto.so"]
  }
}
```

### Switch by Basename

```bash
curl "http://localhost:9009/selectBinary?view=malware.exe"
```

### Workflow: Analyze Multiple Binaries

```bash
# 1. List available binaries
curl http://localhost:9009/binaries

# 2. Select first binary
curl "http://localhost:9009/selectBinary?view=1"

# 3. Decompile main function in first binary
curl "http://localhost:9009/decompile?name=main"

# 4. Switch to second binary
curl "http://localhost:9009/selectBinary?view=2"

# 5. List functions in second binary
curl "http://localhost:9009/functions?offset=0&limit=20"
```

**Sources:** [README.md:182-193]()

## Implementation Details

### Binary Registration

Binaries are registered automatically through UI event hooks [plugin/__init__.py]():

- `OnAfterOpenFile`: Triggered when a binary is opened in Binary Ninja
- `OnViewChange`: Triggered when switching between tabs
- `OnContextOpen`: Triggered when a new analysis context is created

Each event handler calls `BinaryOperations.register_binary_view(bv)`, which adds the `BinaryView` to the internal registry if not already present.

### View Tracking

The `_binary_views` dictionary [plugin/core/binary_operations.py]() uses unique identifiers (typically memory addresses or view IDs) as keys:

```python
self._binary_views: Dict[str, BinaryView] = {}
self._current_view: Optional[BinaryView] = None
```

When a binary is selected via `/selectBinary`, the `current_view` pointer is updated, and subsequent operations use this view for analysis.

### Cleanup

Binaries are unregistered on close through `OnBeforeCloseFile` events, removing them from the registry to prevent stale references.

**Sources:** [plugin/core/binary_operations.py](), [plugin/__init__.py]()

## API Client Considerations

### Polling vs. Event-Driven

The binary management endpoints do not push notifications when binaries are opened/closed in the UI. Clients should:

1. Call `/binaries` periodically to discover new binaries
2. Cache the current binary list and detect changes
3. Prompt users when multiple binaries are available

### LLM Integration Pattern

For LLM-based clients (e.g., Claude, Cline):

1. **Discovery**: Call `/binaries` at workflow start
2. **Disambiguation**: If multiple binaries exist, ask the user which to analyze
3. **Explicit Selection**: Use `/selectBinary` to set the target before analysis
4. **Context Retention**: Track the selected binary in conversation context
5. **Error Recovery**: Parse `available` arrays in error responses to auto-correct

Example LLM prompt pattern:
```
I see you have 3 binaries open: 1) malware.exe, 2) libcrypto.so, 3) kernel.elf.
Which would you like me to analyze? [Respond with the number or filename]
```

**Sources:** [README.md:98-123]()

## Related Endpoints

| Endpoint | Purpose | Reference |
|----------|---------|-----------|
| `/status` | Check if any binary is loaded and get filename | [HTTP API Reference](#5.1) |
| `/decompile` | Decompile functions in active binary | [Function Analysis](#5.2) |
| `/localTypes` | List types in active binary | [Type System](#5.4) |
| `/strings` | Extract strings from active binary | [Data and Memory](#5.3) |

**Sources:** [plugin/server/http_server.py:238-246]()

---

# Page: Plugin Components

# Plugin Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/__init__.py](plugin/__init__.py)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document provides detailed documentation of the Binary Ninja plugin's internal structure and components. The plugin represents Tier 3 of the system architecture, managing the HTTP server, Binary Ninja API interactions, and UI integration. For information about the MCP bridge that translates MCP protocol calls to HTTP requests, see [MCP Bridge Reference](#4). For details on individual HTTP endpoints, see [HTTP API Reference](#5). For the overall system architecture, see [System Architecture](#1.2).

## Component Overview

The plugin consists of four primary components that work together to expose Binary Ninja's reverse engineering capabilities via HTTP:

```mermaid
graph TB
    subgraph "plugin/__init__.py"
        BinaryNinjaMCP["BinaryNinjaMCP<br/>Plugin Entry Point"]
        UINotifications["_MCPMaxUINotification<br/>UIContextNotification"]
        StatusIndicator["_status_button<br/>QPushButton"]
    end
    
    subgraph "plugin/server/http_server.py"
        MCPServer["MCPServer<br/>HTTP Server"]
        MCPRequestHandler["MCPRequestHandler<br/>Request Handler"]
    end
    
    subgraph "plugin/api/endpoints.py"
        BinaryNinjaEndpoints["BinaryNinjaEndpoints<br/>API Layer"]
    end
    
    subgraph "plugin/core/binary_operations.py"
        BinaryOperations["BinaryOperations<br/>Core Operations"]
    end
    
    subgraph "Binary Ninja Core"
        BNCore["BinaryView<br/>Functions<br/>Types"]
    end
    
    BinaryNinjaMCP --> MCPServer
    BinaryNinjaMCP --> StatusIndicator
    BinaryNinjaMCP --> UINotifications
    MCPServer --> BinaryOperations
    MCPRequestHandler --> BinaryNinjaEndpoints
    BinaryNinjaEndpoints --> BinaryOperations
    BinaryOperations --> BNCore
    UINotifications --> BinaryOperations
```

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-1300](), [plugin/api/endpoints.py:1-739](), [plugin/core/binary_operations.py:1-1500]()

The plugin follows a layered architecture:

| Component | File | Primary Responsibility |
|-----------|------|----------------------|
| `BinaryNinjaMCP` | `plugin/__init__.py` | Plugin initialization, lifecycle management, UI integration |
| `MCPServer` | `plugin/server/http_server.py` | HTTP server hosting, threading, request routing |
| `MCPRequestHandler` | `plugin/server/http_server.py` | HTTP request parsing and response generation |
| `BinaryNinjaEndpoints` | `plugin/api/endpoints.py` | API layer with validation and error handling |
| `BinaryOperations` | `plugin/core/binary_operations.py` | Direct Binary Ninja API interactions and multi-binary tracking |

## BinaryNinjaMCP - Plugin Entry Point

The `BinaryNinjaMCP` class serves as the main plugin entry point, managing the server lifecycle and coordinating with Binary Ninja's plugin system.

### Initialization and Lifecycle

```mermaid
graph LR
    Load["Plugin Load"] --> Init["BinaryNinjaMCP.__init__"]
    Init --> CreateConfig["Config()"]
    Init --> CreateServer["MCPServer(config)"]
    CreateServer --> Ready["Plugin Ready"]
    
    UserStart["User/Auto Start"] --> StartServer["start_server(bv)"]
    StartServer --> SetBV["server.binary_ops.current_view = bv"]
    SetBV --> ServerStart["server.start()"]
    ServerStart --> UpdateUI["_set_status_indicator(True)"]
    
    UserStop["User Stop"] --> StopServer["stop_server(bv)"]
    StopServer --> ClearBV["server.binary_ops.current_view = None"]
    ClearBV --> ServerStop["server.stop()"]
    ServerStop --> UpdateUI2["_set_status_indicator(False)"]
```

**Sources:** [plugin/__init__.py:11-74]()

The plugin creates a singleton instance at load time:
- **Line 76:** `plugin = BinaryNinjaMCP()` - Global plugin instance
- **Lines 12-14:** Constructor initializes `Config` and `MCPServer` objects
- **Lines 16-55:** `start_server(bv)` method checks for existing server, sets current BinaryView, starts HTTP server
- **Lines 57-73:** `stop_server(bv)` method sets `_mcp_user_stopped` flag, clears current view, stops server

### Menu Commands

The plugin registers two commands in Binary Ninja's plugin menu:

```python
# Lines 670-678
bn.PluginCommand.register(
    "MCP Server\\Start MCP Server",
    "Start the Binary Ninja MCP server",
    plugin.start_server,
)
bn.PluginCommand.register(
    "MCP Server\\Stop MCP Server",
    "Stop the Binary Ninja MCP server",
    plugin.stop_server,
)
```

**Sources:** [plugin/__init__.py:670-679]()

### Auto-Start Behavior

The plugin implements automatic server startup when a BinaryView is opened:

```mermaid
graph TD
    BVOpen["BinaryView Opened"] --> CheckStopped{"_mcp_user_stopped?"}
    CheckStopped -->|Yes| Skip["Skip Auto-Start"]
    CheckStopped -->|No| TryStart["_try_autostart_for_bv(bv)"]
    TryStart --> StartServer["plugin.start_server(bv)"]
    
    UserStop["User Stops Server"] --> SetFlag["_mcp_user_stopped = True"]
    UserStart["User Starts Server"] --> ClearFlag["_mcp_user_stopped = False"]
```

**Sources:** [plugin/__init__.py:83-92](), [plugin/__init__.py:8](), [plugin/__init__.py:44](), [plugin/__init__.py:65]()

- **Line 8:** Global `_mcp_user_stopped` flag prevents auto-start after manual stop
- **Lines 83-92:** `_try_autostart_for_bv(bv)` respects the flag before starting
- **Lines 618-651:** Immediate auto-start attempts if BinaryView already open at load time

## MCPServer - HTTP Server Implementation

The `MCPServer` class in [plugin/server/http_server.py]() implements a threaded HTTP server that listens on `localhost:9009` by default.

### Server Architecture

```mermaid
graph TB
    MCPServer["MCPServer<br/>Lines 1-80"]
    
    subgraph "Server Lifecycle"
        Start["start()"] --> CheckRunning{"server exists?"}
        CheckRunning -->|Yes| Return["Return"]
        CheckRunning -->|No| CreateServer["HTTPServer(host, port)"]
        CreateServer --> SetHandler["MCPRequestHandler.binary_ops = self.binary_ops"]
        SetHandler --> CreateThread["Thread(target=server.serve_forever)"]
        CreateThread --> StartDaemon["thread.daemon = True<br/>thread.start()"]
    end
    
    subgraph "Request Handling"
        Request["HTTP Request"] --> MCPRequestHandler["MCPRequestHandler"]
        MCPRequestHandler --> ParseRequest["Parse URL + Parameters"]
        ParseRequest --> RouteEndpoint["Route to Endpoint"]
        RouteEndpoint --> BinaryOps["Call binary_ops methods"]
        BinaryOps --> FormatResponse["Format JSON Response"]
    end
```

**Sources:** [plugin/server/http_server.py:1-80]()

### Threading Model

The server runs in a daemon thread to avoid blocking Binary Ninja's UI:

| Aspect | Implementation |
|--------|---------------|
| Thread Creation | `threading.Thread(target=self.server.serve_forever)` |
| Daemon Mode | `thread.daemon = True` - terminates when Binary Ninja exits |
| Server Lifecycle | `serve_forever()` runs until `shutdown()` called |
| Request Handling | Each request handled synchronously in handler thread |

**Sources:** [plugin/server/http_server.py:45-65]()

### MCPRequestHandler

The `MCPRequestHandler` class (extends `BaseHTTPRequestHandler`) processes incoming HTTP requests:

```mermaid
graph LR
    Request["HTTP Request"] --> ParseMethod{"Method"}
    ParseMethod -->|GET| DoGET["do_GET()"]
    ParseMethod -->|POST| DoPOST["do_POST()"]
    ParseMethod -->|DELETE| DoDELETE["do_DELETE()"]
    
    DoGET --> ParseParams["_parse_query_params()"]
    DoPOST --> ParseBody["_parse_post_params()"]
    
    ParseParams --> CheckBinary{"Check Binary Loaded"}
    ParseBody --> CheckBinary
    
    CheckBinary -->|No| Error400["400 Error Response"]
    CheckBinary -->|Yes| RouteEndpoint["Route to Endpoint Handler"]
    
    RouteEndpoint --> CallBinaryOps["Call binary_ops methods"]
    CallBinaryOps --> FormatJSON["_send_json_response()"]
```

**Sources:** [plugin/server/http_server.py:14-1300]()

Key handler methods:
- **Lines 223-1200:** `do_GET()` - Handles GET requests with parameter parsing and endpoint routing
- **Lines 71-115:** `_parse_query_params()` / `_parse_post_params()` - Extract parameters from URL or body
- **Lines 216-221:** `_check_binary_loaded()` - Validates BinaryView exists before processing
- **Lines 47-69:** `_send_json_response()` - Formats and sends JSON responses with error handling

## BinaryNinjaEndpoints - API Layer

The `BinaryNinjaEndpoints` class provides a clean API abstraction over `BinaryOperations`, handling validation, error formatting, and response normalization.

### Endpoint Categories

```mermaid
graph TB
    BinaryNinjaEndpoints["BinaryNinjaEndpoints<br/>plugin/api/endpoints.py"]
    
    subgraph "Binary Management"
        ListBinaries["list_binaries()<br/>Lines 52-59"]
        SelectBinary["select_binary(ident)<br/>Lines 61-95"]
    end
    
    subgraph "Function Operations"
        GetFunctionInfo["get_function_info(identifier)<br/>Lines 97-103"]
        DecompileFunction["decompile_function(identifier)<br/>Lines 237-243"]
        GetAssembly["get_assembly_function(identifier)<br/>Lines 245-251"]
    end
    
    subgraph "Type System"
        DefineTypes["define_types(c_code)<br/>Lines 287-315"]
        DeclareCType["declare_c_type(c_declaration)<br/>Lines 617-659"]
        SetFunctionPrototype["set_function_prototype(address, prototype)<br/>Lines 525-615"]
    end
    
    subgraph "Symbol/Data"
        GetImports["get_imports(offset, limit)<br/>Lines 105-124"]
        GetExports["get_exports(offset, limit)<br/>Lines 126-150"]
        GetDefinedData["get_defined_data(offset, limit)<br/>Lines 168-203"]
    end
    
    BinaryNinjaEndpoints --> ListBinaries
    BinaryNinjaEndpoints --> SelectBinary
    BinaryNinjaEndpoints --> GetFunctionInfo
    BinaryNinjaEndpoints --> DecompileFunction
    BinaryNinjaEndpoints --> GetAssembly
    BinaryNinjaEndpoints --> DefineTypes
    BinaryNinjaEndpoints --> DeclareCType
    BinaryNinjaEndpoints --> SetFunctionPrototype
    BinaryNinjaEndpoints --> GetImports
    BinaryNinjaEndpoints --> GetExports
    BinaryNinjaEndpoints --> GetDefinedData
```

**Sources:** [plugin/api/endpoints.py:1-739]()

### Validation and Error Handling

The endpoints layer performs several validation tasks:

| Validation Type | Implementation | Example |
|----------------|----------------|---------|
| Binary Loaded | Check `self.binary_ops.current_view is not None` | Lines 108, 128, 154 |
| Parameter Presence | Check required parameters exist | Lines 337-338, 506-507 |
| Function Existence | Validate function before operations | Lines 336-338, 505-508 |
| Type Parsing | Parse C type strings with fallbacks | Lines 556-601 |
| Error Formatting | Return structured error dicts | Lines 65-68, 314-315 |

**Sources:** [plugin/api/endpoints.py:105-739]()

### Multi-Binary Support

The endpoints provide user-friendly binary listing with normalized formatting:

```python
# Lines 25-50
def _format_binary_listing(self, raw: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize binary listing entries with ordinal, view id, basename, and selectors."""
    formatted: List[Dict[str, Any]] = []
    for ordinal, item in enumerate(raw, start=1):
        filename = item.get("filename")
        view_id = str(item.get("id") or "")
        basename = os.path.basename(filename) if filename else None
        entry: Dict[str, Any] = {
            "id": str(ordinal),           # 1-based index
            "view_id": view_id,           # Internal tracking ID
            "filename": filename,         # Full path
            "basename": basename,         # Filename only
            "active": bool(item.get("active")),
        }
        # Build selectors list for user convenience
        selectors: List[str] = []
        for candidate in (entry["id"], view_id, filename, basename):
            if candidate and candidate not in selectors:
                selectors.append(candidate)
        entry["selectors"] = selectors
        formatted.append(entry)
    return formatted
```

**Sources:** [plugin/api/endpoints.py:25-50]()

## BinaryOperations - Core Operations Layer

The `BinaryOperations` class is the workhorse of the plugin, directly interacting with Binary Ninja's API to perform all analysis operations.

### Class Structure

```mermaid
graph TB
    BinaryOperations["BinaryOperations<br/>Lines 12-1500"]
    Config["BinaryNinjaConfig"]
    CurrentView["_current_view<br/>Optional[BinaryView]"]
    ViewsById["_views_by_id<br/>dict[str, weakref]"]
    IdByFilename["_id_by_filename<br/>dict[str, str]"]
    
    BinaryOperations --> Config
    BinaryOperations --> CurrentView
    BinaryOperations --> ViewsById
    BinaryOperations --> IdByFilename
    
    subgraph "Multi-Binary Management"
        Register["_register_view(bv)"]
        Prune["_prune_views()"]
        List["list_open_binaries()"]
        Select["select_view(ident)"]
    end
    
    subgraph "Function Analysis"
        GetFunc["get_function_by_name_or_address()"]
        Decompile["decompile_function()"]
        GetIL["get_function_il()"]
        GetAsm["get_assembly_function()"]
    end
    
    subgraph "Type System"
        ListTypes["list_local_types()"]
        SearchTypes["search_local_types()"]
        GetTypeInfo["get_user_defined_type()"]
    end
    
    subgraph "Data Operations"
        GetData["get_defined_data()"]
        InferSize["infer_data_size()"]
        GetStrings["get_strings()"]
    end
```

**Sources:** [plugin/core/binary_operations.py:12-1500]()

### Multi-Binary Tracking with Weak References

The plugin tracks multiple open binaries using weak references to allow automatic cleanup:

```python
# Lines 16-20
self._current_view: Optional[bn.BinaryView] = None
# Store weak references so closed views are auto-pruned
self._views_by_id: dict[str, weakref.ReferenceType] = {}
self._next_view_id: int = 1
self._id_by_filename: dict[str, str] = {}
```

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `_prune_views()` | Remove dead weakrefs, rebuild filename map | 83-110 |
| `_register_view(bv)` | Add BinaryView with deduplication by filename | 112-142 |
| `unregister_by_filename(filename)` | Remove views matching filename | 148-182 |
| `list_open_binaries()` | Return tracked binaries with active flags | 184-224 |
| `select_view(ident)` | Select active binary by ID/filename/ordinal | 226-299 |

**Sources:** [plugin/core/binary_operations.py:16-299]()

### Function Analysis Operations

The core function analysis methods with address-prefixed output:

```python
# Lines 670-728: decompile_function with address prefixes
def decompile_function(self, identifier: Union[str, int]) -> Optional[str]:
    func = self.get_function_by_name_or_address(identifier)
    if not func:
        return None
    
    # Get HLIL with address prefixes
    il = getattr(func, "hlil", None)
    if il and hasattr(il, "instructions"):
        lines: list[str] = []
        for ins in il.instructions:
            addr = getattr(ins, "address", None) or func.start
            addr_str = f"{int(addr):08x}"
            text = str(ins)
            lines.append(f"{addr_str}        {text}")
        return "\n".join(lines)
```

**Sources:** [plugin/core/binary_operations.py:670-793]()

### Data Size Inference Heuristics

When Binary Ninja doesn't provide type width, the plugin uses call-site heuristics:

```python
# Lines 1104-1164: infer_data_size
def infer_data_size(self, address: int) -> Optional[int]:
    # 1) Try BN-provided width
    dv = self._current_view.get_data_var_at(address)
    if dv and hasattr(dv, "type") and dv.type.width:
        return int(dv.type.width)
    
    # 2) HLIL heuristic: scan for memcmp/strncmp/memcpy/strncpy calls
    # Extract last numeric constant from calls referencing this address
    candidates: List[int] = []
    for func in self._current_view.functions:
        for ins in func.hlil.instructions:
            text = str(ins)
            if hex(address) in text and any(n in text for n in ("memcmp", "strncmp", "memcpy", "strncpy")):
                # Extract all numeric constants, use last as likely size
                nums = re.findall(r"0x[0-9a-fA-F]+|\b\d+\b", text)
                if nums:
                    candidates.append(int(nums[-1], 16 if nums[-1].startswith("0x") else 10))
    return max(candidates) if candidates else None
```

**Sources:** [plugin/core/binary_operations.py:1104-1164]()

## UI Integration

The plugin integrates deeply with Binary Ninja's UI to provide status indication, automatic BinaryView tracking, and responsive behavior.

### Status Indicator

A clickable status button in the Binary Ninja status bar:

```mermaid
graph TB
    StatusButton["QPushButton<br/>_status_button<br/>Lines 134-290"]
    Container["QWidget Container<br/>_status_container<br/>Lines 203-211"]
    
    StatusButton --> Text{"Server State"}
    Text -->|Running| Green["🟢 MCP: Running"]
    Text -->|Stopped| Red["🔴 MCP: Stopped"]
    
    Click["User Clicks Button"] --> CheckState{"Current State"}
    CheckState -->|Running| StopServer["plugin.stop_server()"]
    CheckState -->|Stopped| StartServer["plugin.start_server(bv)"]
    
    StartServer --> RequireBV{"BinaryView?"}
    RequireBV -->|No| ShowPopup["Show 'Open Binary First' popup"]
    RequireBV -->|Yes| DoStart["Start Server"]
```

**Sources:** [plugin/__init__.py:134-290]()

### UIContext Notifications

The plugin registers a `UIContextNotification` subclass to monitor Binary Ninja events:

```python
# Lines 529-608: _MCPMaxUINotification
class _MCPMaxUINotification(ui.UIContextNotification):
    def OnViewChange(self, *args):
        bv = self._get_active_bv()
        _ensure_status_indicator()
        _set_status_indicator(bool(plugin.server and plugin.server.server))
        if bv:
            plugin.server.binary_ops.register_view(bv)
            _try_autostart_for_bv(bv)
    
    def OnAfterOpenFile(self, *args):
        # Same behavior: track view and auto-start
        
    def OnBeforeCloseFile(self, *args):
        # Unregister closed files
        plugin.server.binary_ops.unregister_by_filename(filename)
    
    def OnContextOpen(self, *args):
        # Ensure status indicator exists when UI context opens
        _ensure_status_indicator()
```

**Sources:** [plugin/__init__.py:529-608]()

### BinaryView Monitor Timer

A `QTimer` that periodically discovers and tracks all open BinaryViews:

```mermaid
graph TB
    Timer["QTimer<br/>_bv_monitor_timer<br/>Interval: 1000ms"]
    
    Timer --> Tick["_tick()"]
    Tick --> Prune["ops.list_open_binaries()"]
    Prune --> Discover["_discover_all_open_bvs()"]
    
    Discover --> AllContexts["UIContext.allContexts()"]
    AllContexts --> Frames["For each ViewFrame"]
    Frames --> GetBV["getCurrentBinaryView()"]
    GetBV --> Register["ops.register_view(bv)"]
    
    Tick --> CheckCurrent{"ops.current_view exists?"}
    CheckCurrent -->|No| AdoptActive["Adopt UI-active BV"]
    CheckCurrent -->|Yes| Keep["Keep current selection"]
```

**Sources:** [plugin/__init__.py:363-522]()

The monitor runs continuously while Binary Ninja is open:
- **Lines 377-456:** `_discover_all_open_bvs(ops)` - Heuristically finds all open BinaryViews from UI contexts
- **Lines 459-504:** `_tick()` - Prunes closed views, discovers new ones, maintains current selection
- **Lines 506-520:** Timer setup with 1-second interval running on UI thread

### Component Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant BN as Binary Ninja
    participant Plugin as BinaryNinjaMCP
    participant UI as UINotifications
    participant Server as MCPServer
    participant Ops as BinaryOperations
    
    User->>BN: Open Binary
    BN->>UI: OnAfterOpenFile(bv)
    UI->>Ops: register_view(bv)
    UI->>Plugin: _try_autostart_for_bv(bv)
    Plugin->>Server: start()
    Server->>Server: Create HTTPServer thread
    Plugin->>UI: _set_status_indicator(True)
    
    Note over Server: Server running in daemon thread
    
    User->>BN: Switch View
    BN->>UI: OnViewChange(bv)
    UI->>Ops: register_view(bv)
    
    Note over UI: Monitor timer ticks every 1s
    UI->>Ops: list_open_binaries()
    UI->>UI: _discover_all_open_bvs()
    UI->>Ops: register_view(discovered_bv)
    
    User->>Plugin: Click Status Button
    Plugin->>Server: stop()
    Plugin->>UI: _set_status_indicator(False)
```

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-80](), [plugin/core/binary_operations.py:12-299]()

## Component Interaction Summary

The plugin components form a cohesive system with clear separation of concerns:

| Component | Depends On | Provides To | Key Responsibility |
|-----------|-----------|-------------|-------------------|
| `BinaryNinjaMCP` | `MCPServer`, `Config` | Binary Ninja | Lifecycle management, menu integration |
| `MCPServer` | `BinaryOperations`, `HTTPServer` | `MCPRequestHandler` | HTTP server hosting, threading |
| `MCPRequestHandler` | `BinaryNinjaEndpoints` | HTTP clients | Request parsing, routing, response formatting |
| `BinaryNinjaEndpoints` | `BinaryOperations` | `MCPRequestHandler` | API validation, error handling |
| `BinaryOperations` | Binary Ninja API, `Config` | `BinaryNinjaEndpoints` | Direct BN operations, multi-binary tracking |
| `UINotifications` | `BinaryNinjaMCP`, UI API | Binary Ninja | Event monitoring, auto-start, view tracking |

The components communicate through direct method calls in a layered architecture, with `BinaryOperations` at the core providing all Binary Ninja API access. The HTTP server runs in a separate daemon thread, while UI integration runs on the main thread via `execute_on_main_thread()` calls.

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-1300](), [plugin/api/endpoints.py:1-739](), [plugin/core/binary_operations.py:1-1500]()

---

# Page: Plugin Initialization

# Plugin Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.json](plugin.json)
- [plugin/__init__.py](plugin/__init__.py)

</details>



**Purpose and Scope**: This document explains how the Binary Ninja MCP plugin initializes when loaded by Binary Ninja. It covers the `BinaryNinjaMCP` class instantiation, server lifecycle management, UI integration mechanisms, auto-start behavior, and BinaryView tracking. For details on the HTTP server implementation itself, see [MCPServer Implementation](#6.2). For information about the UI components beyond initialization, see [UI Integration](#6.5). For the underlying operations layer, see [BinaryOperations](#6.4).

---

## Overview

The plugin initialization occurs in [plugin/__init__.py:1-718]() when Binary Ninja loads the plugin at startup. The initialization process creates a singleton `BinaryNinjaMCP` instance, registers menu commands, installs UI notifications, and optionally auto-starts the server when a BinaryView becomes available.

**Sources:** [plugin/__init__.py:1-718](), [plugin.json:1-22]()

---

## BinaryNinjaMCP Class

### Class Structure

The `BinaryNinjaMCP` class defined at [plugin/__init__.py:11-74]() serves as the main entry point for the plugin. It encapsulates the configuration and server instances, providing methods for starting and stopping the MCP server.

```mermaid
classDiagram
    class BinaryNinjaMCP {
        +Config config
        +MCPServer server
        +start_server(bv)
        +stop_server(bv)
    }
    
    class Config {
        +server ServerConfig
    }
    
    class MCPServer {
        +BinaryOperations binary_ops
        +HTTPServer server
        +start()
        +stop()
    }
    
    class BinaryOperations {
        +BinaryView current_view
        +register_view(bv)
        +unregister_by_filename(fn)
        +list_open_binaries()
    }
    
    BinaryNinjaMCP --> Config
    BinaryNinjaMCP --> MCPServer
    MCPServer --> BinaryOperations
```

**Diagram: BinaryNinjaMCP Class Composition**

The class is instantiated as a module-level singleton at [plugin/__init__.py:76]():

```python
plugin = BinaryNinjaMCP()
```

This singleton pattern ensures only one server instance exists per Binary Ninja process.

**Sources:** [plugin/__init__.py:11-76]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja Core"
    participant Init as "__init__.py"
    participant Plugin as "BinaryNinjaMCP instance"
    participant Config as "Config object"
    participant Server as "MCPServer instance"
    participant UI as "UI Integration"
    
    BN->>Init: "Load plugin"
    Init->>Plugin: "BinaryNinjaMCP()"
    Plugin->>Config: "Config()"
    Config-->>Plugin: "config object"
    Plugin->>Server: "MCPServer(config)"
    Server-->>Plugin: "server object"
    Plugin-->>Init: "plugin instance"
    Init->>Init: "Register commands"
    Init->>UI: "Install UIContextNotification"
    Init->>UI: "_schedule_status_init()"
    Init->>UI: "_start_indicator_watcher()"
    Init->>UI: "_start_bv_monitor()"
```

**Diagram: Plugin Initialization Sequence**

The initialization at [plugin/__init__.py:12-14]() creates:
1. A `Config` object that reads settings from configuration files
2. An `MCPServer` instance initialized with the config but not yet started

**Sources:** [plugin/__init__.py:11-76]()

---

## Server Lifecycle Management

### Start Server Method

The `start_server` method at [plugin/__init__.py:16-55]() handles server startup with several safety checks:

| Check | Line Reference | Purpose |
|-------|---------------|---------|
| BinaryView validation | [plugin/__init__.py:19-22]() | Ensures a binary is open before starting |
| Duplicate start prevention | [plugin/__init__.py:24-36]() | Prevents multiple server instances |
| BinaryView registration | [plugin/__init__.py:27-40]() | Tracks the active binary for operations |
| User stop flag reset | [plugin/__init__.py:43-44]() | Re-enables auto-start after manual start |

The method sets `binary_ops.current_view` at [plugin/__init__.py:37]() to establish the initial working context, then calls `server.start()` at [plugin/__init__.py:42]() to launch the HTTP server thread.

**Sources:** [plugin/__init__.py:16-55]()

### Stop Server Method

The `stop_server` method at [plugin/__init__.py:57-73]() performs a clean shutdown:

```mermaid
graph TD
    Stop["stop_server(bv)"]
    CheckRunning{"server.server<br/>exists?"}
    SetFlag["Set _mcp_user_stopped = True"]
    ClearView["current_view = None"]
    StopServer["server.stop()"]
    UpdateUI["_set_status_indicator(False)"]
    ShowPopup["_show_popup('Server Stopped')"]
    NotRunning["Show 'not running' popup"]
    
    Stop --> CheckRunning
    CheckRunning -->|No| NotRunning
    CheckRunning -->|Yes| SetFlag
    SetFlag --> ClearView
    ClearView --> StopServer
    StopServer --> UpdateUI
    UpdateUI --> ShowPopup
```

**Diagram: Server Stop Flow**

The global `_mcp_user_stopped` flag at [plugin/__init__.py:8]() prevents auto-start from immediately restarting the server after a user-initiated stop. This flag is only cleared when the user explicitly starts the server again at [plugin/__init__.py:43-44]().

**Sources:** [plugin/__init__.py:8-73]()

---

## Plugin Registration and Commands

### Plugin Metadata

The [plugin.json:1-22]() file defines plugin metadata that Binary Ninja uses for loading:

| Field | Value | Purpose |
|-------|-------|---------|
| `pluginmetadataversion` | 2 | Metadata format version |
| `name` | "Binary Ninja MCP" | Display name in Plugin Manager |
| `type` | ["core", "binaryview", "architecture", "helper"] | Plugin categories |
| `api` | ["python3"] | Required API support |
| `minimumbinaryninjaversion` | 4000 | Minimum BN version (4.0) |

**Sources:** [plugin.json:1-22]()

### Command Registration

The plugin registers two menu commands at [plugin/__init__.py:670-679]():

```python
bn.PluginCommand.register(
    "MCP Server\\Start MCP Server",
    "Start the Binary Ninja MCP server",
    plugin.start_server,
)
bn.PluginCommand.register(
    "MCP Server\\Stop MCP Server",
    "Stop the Binary Ninja MCP server",
    plugin.stop_server,
)
```

These commands appear in the "Tools > MCP Server" menu, providing manual control over the server lifecycle.

**Sources:** [plugin/__init__.py:670-679]()

---

## UI Integration at Startup

### Status Indicator Creation

The plugin creates a status indicator button in Binary Ninja's status bar through the `_ensure_status_indicator` function at [plugin/__init__.py:162-267](). The indicator:

- Displays "🟢 MCP: Running" or "🔴 MCP: Stopped"
- Acts as a clickable toggle for server control
- Uses a `QPushButton` wrapped in a container widget for precise positioning

```mermaid
graph TD
    Ensure["_ensure_status_indicator()"]
    CheckExists{"_status_button<br/>exists?"}
    GetContext["Get UIContext.activeContext()"]
    GetStatusBar["Get mainWindow.statusBar()"]
    CreateButton["Create QPushButton"]
    SetStyle["Set flat style, margins, cursor"]
    CreateContainer["Wrap in QWidget container"]
    SetMargins["Set left margin = icon_size"]
    ConnectClick["Connect clicked signal to _on_click"]
    InsertWidget["Insert at statusBar index 1"]
    
    Ensure --> CheckExists
    CheckExists -->|Exists| Return["Return"]
    CheckExists -->|Missing| GetContext
    GetContext --> GetStatusBar
    GetStatusBar --> CreateButton
    CreateButton --> SetStyle
    SetStyle --> CreateContainer
    CreateContainer --> SetMargins
    SetMargins --> ConnectClick
    ConnectClick --> InsertWidget
```

**Diagram: Status Indicator Creation Flow**

The indicator is positioned at index 1 in the status bar at [plugin/__init__.py:254](), placing it near the left edge but not at the far left. The left margin calculation at [plugin/__init__.py:203-207]() ensures proper spacing aligned with sidebar icons.

**Sources:** [plugin/__init__.py:140-267]()

### UIContext Notification System

The plugin installs a `_MCPMaxUINotification` class at [plugin/__init__.py:529-608]() to monitor Binary Ninja UI events:

| Event Handler | Trigger | Actions |
|--------------|---------|---------|
| `OnViewChange` | View switches between tabs/splits | Register BinaryView, ensure status indicator, attempt auto-start |
| `OnAfterOpenFile` | File opened in Binary Ninja | Register BinaryView, ensure status indicator, attempt auto-start |
| `OnBeforeCloseFile` | File about to close | Unregister BinaryView by filename |
| `OnAfterCloseFile` | File closed | Force weakref pruning via `list_open_binaries()` |
| `OnContextOpen` | UI context created | Ensure status indicator exists |

The notification is registered at [plugin/__init__.py:608]():

```python
ui.UIContext.registerNotification(_MCPMaxUINotification())
```

**Sources:** [plugin/__init__.py:525-617]()

### Timer Initialization

Two QTimer instances provide periodic monitoring:

**1. Indicator Watcher Timer** ([plugin/__init__.py:292-332]()):
- Interval: 500ms
- Purpose: Ensure status indicator appears after UI initialization
- Stops itself once indicator exists

**2. BinaryView Monitor Timer** ([plugin/__init__.py:363-522]()):
- Interval: 1000ms (1 second)
- Purpose: Discover newly opened BinaryViews and prune closed ones
- Runs continuously while plugin is loaded

```mermaid
graph LR
    subgraph "Indicator Watcher Timer"
        IT["QTimer 500ms"]
        ITick["_tick()"]
        IEnsure["_ensure_status_indicator()"]
        ISet["_set_status_indicator()"]
        IStop{"Indicator<br/>exists?"}
        
        IT --> ITick
        ITick --> IEnsure
        ITick --> ISet
        ITick --> IStop
        IStop -->|Yes| Stop["timer.stop()"]
    end
    
    subgraph "BV Monitor Timer"
        BT["QTimer 1000ms"]
        BTick["_tick()"]
        BDiscover["_discover_all_open_bvs()"]
        BPrune["list_open_binaries()"]
        BAdopt{"current_view<br/>is None?"}
        
        BT --> BTick
        BTick --> BPrune
        BTick --> BDiscover
        BTick --> BAdopt
        BAdopt -->|Yes| Adopt["Adopt UI-active BinaryView"]
    end
```

**Diagram: Timer-Based Monitoring System**

Both timers are started through multiple scheduled attempts at [plugin/__init__.py:611-613]() and [plugin/__init__.py:647-648]() to handle late UI initialization across different Binary Ninja versions.

**Sources:** [plugin/__init__.py:292-522](), [plugin/__init__.py:611-650]()

---

## Auto-Start Behavior

### Auto-Start Mechanism

The `_try_autostart_for_bv` function at [plugin/__init__.py:83-92]() implements conditional auto-start:

```mermaid
graph TD
    AutoStart["_try_autostart_for_bv(bv)"]
    CheckStopped{"_mcp_user_stopped<br/>== True?"}
    LogSuppressed["Log: autostart suppressed"]
    CallStart["plugin.start_server(bv)"]
    
    AutoStart --> CheckStopped
    CheckStopped -->|Yes| LogSuppressed
    CheckStopped -->|No| CallStart
```

**Diagram: Auto-Start Decision Logic**

The auto-start is invoked from three locations:

1. **OnViewChange handler** ([plugin/__init__.py:555]()): When user switches to a different binary tab
2. **OnAfterOpenFile handler** ([plugin/__init__.py:573]()): When a file is opened
3. **Immediate startup check** ([plugin/__init__.py:618-652]()): If a BinaryView is already open when plugin loads

**Sources:** [plugin/__init__.py:83-92](), [plugin/__init__.py:541-576](), [plugin/__init__.py:618-652]()

### User Stop Override

The global `_mcp_user_stopped` flag at [plugin/__init__.py:8]() implements stop-override semantics:

| Scenario | Flag Value | Auto-Start Behavior |
|----------|-----------|-------------------|
| Plugin just loaded | `False` | Auto-start enabled |
| User starts server | `False` (reset at line 44) | Auto-start enabled |
| User stops server | `True` (set at line 65) | Auto-start suppressed |
| BinaryView changes while stopped | `True` | Auto-start suppressed |

This prevents the annoying behavior where auto-start immediately re-launches the server after the user explicitly stops it.

**Sources:** [plugin/__init__.py:8](), [plugin/__init__.py:43-44](), [plugin/__init__.py:64-65](), [plugin/__init__.py:86-89]()

---

## BinaryView Tracking and Registration

### BinaryView Event Hooks

The plugin registers handlers for BinaryView lifecycle events at [plugin/__init__.py:693-717]():

```python
def _on_bv_initial_analysis(bv):
    try:
        if plugin.server and plugin.server.binary_ops:
            plugin.server.binary_ops.register_view(bv)
    except Exception:
        pass

BinaryViewType.add_binaryview_initial_analysis_completion_event(_on_bv_initial_analysis)
BinaryViewType.add_binaryview_finalized_event(_on_bv_initial_analysis)
```

These global hooks catch BinaryViews opened through any mechanism (file open, project load, programmatic creation), ensuring comprehensive tracking.

**Sources:** [plugin/__init__.py:693-717]()

### Multi-Binary Discovery

The `_discover_all_open_bvs` function at [plugin/__init__.py:377-456]() implements heuristic discovery of open BinaryViews by traversing UI contexts:

```mermaid
graph TD
    Discover["_discover_all_open_bvs(ops)"]
    GetContexts["UIContext.allContexts()"]
    FallbackActive["Try UIContext.activeContext()"]
    
    subgraph "For each context"
        GetCurrent["ctx.getCurrentViewFrame()"]
        GetBV1["vf.getCurrentBinaryView()"]
        GetAllFrames["Try getViewFrames, viewFrames, etc."]
        GetBV2["For each frame: getBinaryView()"]
    end
    
    RegisterAll["Register all discovered BVs"]
    BuildFilenames["Build set of filenames"]
    
    Discover --> GetContexts
    GetContexts -->|Empty| FallbackActive
    GetContexts --> GetCurrent
    FallbackActive --> GetCurrent
    GetCurrent --> GetBV1
    GetCurrent --> GetAllFrames
    GetAllFrames --> GetBV2
    GetBV1 --> RegisterAll
    GetBV2 --> RegisterAll
    RegisterAll --> BuildFilenames
```

**Diagram: BinaryView Discovery Process**

The function tries multiple attribute names ([plugin/__init__.py:428-440]()) to handle API variations across Binary Ninja versions:
- `getViewFrames`
- `viewFrames`
- `allViewFrames`
- `frames`

**Sources:** [plugin/__init__.py:377-456]()

### Weakref Pruning and Synchronization

The BinaryView monitor timer ([plugin/__init__.py:459-504]()) maintains synchronization:

1. **Pruning**: Calling `list_open_binaries()` at [plugin/__init__.py:467]() triggers automatic weakref cleanup
2. **Discovery**: Discovering UI BinaryViews and registering new ones at [plugin/__init__.py:472-475]()
3. **Current View Adoption**: If `current_view` is `None`, adopting the UI-active view at [plugin/__init__.py:485-501]()

The approach of not pruning based solely on UI enumeration at [plugin/__init__.py:477-478]() is defensive—UI heuristics may miss open tabs, so explicit close notifications and weakref cleanup are preferred.

**Sources:** [plugin/__init__.py:459-504]()

---

## Initialization Summary

The complete initialization sequence when Binary Ninja loads the plugin:

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja"
    participant Init as "__init__.py"
    participant Plugin as "plugin (singleton)"
    participant UI as "UI System"
    participant BV as "BinaryView Events"
    
    BN->>Init: "Import plugin"
    Init->>Plugin: "Create BinaryNinjaMCP()"
    Init->>Init: "Register PluginCommands"
    Init->>UI: "Register _MCPMaxUINotification"
    Init->>Init: "_schedule_status_init()"
    Init->>Init: "_start_indicator_watcher()"
    Init->>Init: "_start_bv_monitor()"
    Init->>BV: "Register BV event handlers"
    Init->>Init: "install_mcp_clients(quiet=True)"
    Init->>Init: "Try immediate autostart"
    
    Note over Init: "Plugin loaded, ready for events"
    
    BV-->>Init: "OnAfterOpenFile"
    Init->>Plugin: "_try_autostart_for_bv(bv)"
    Plugin->>Plugin: "start_server(bv)"
```

**Diagram: Complete Plugin Initialization Flow**

The initialization is designed to be defensive and opportunistic—multiple attempts to create UI components, delayed timers to handle late initialization, and best-effort error handling ensure the plugin works across different Binary Ninja versions and loading scenarios.

**Sources:** [plugin/__init__.py:1-718](), [plugin.json:1-22]()

---

# Page: MCPServer Implementation

# MCPServer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document describes the HTTP server implementation that provides the Binary Ninja plugin's REST API. The `MCPServer` manages server lifecycle and threading, while `MCPRequestHandler` processes incoming HTTP requests and routes them to appropriate endpoints.

For information about the API endpoint layer that receives these requests, see [BinaryNinjaEndpoints](#6.3). For details on the core binary operations, see [BinaryOperations](#6.4). For the bridge that makes HTTP requests to this server, see [MCP Bridge Layer](#3.2).

## Overview

The HTTP server implementation consists of two primary classes in [plugin/server/http_server.py]():

- `MCPServer` - Manages the HTTP server lifecycle, threading, and dependency injection
- `MCPRequestHandler` - Handles individual HTTP requests, validates parameters, and delegates to endpoint layer

The server runs on `localhost:9009` (configurable) and provides a RESTful interface for binary analysis operations. It operates as a daemon thread within the Binary Ninja process, ensuring it doesn't block the UI and terminates cleanly when Binary Ninja exits.

Sources: [plugin/server/http_server.py:1-2111]()

## Server Architecture

### MCPServer Class

The `MCPServer` class provides a simple interface for starting and stopping the HTTP server:

```mermaid
classDiagram
    class MCPServer {
        +Config config
        +HTTPServer server
        +Thread thread
        +BinaryOperations binary_ops
        +__init__(config)
        +start()
        +stop()
    }
    
    class HTTPServer {
        <<Python stdlib>>
    }
    
    class Thread {
        <<Python stdlib>>
        +daemon: bool
    }
    
    class BinaryOperations {
        +current_view
        +decompile_function()
        +get_function_info()
    }
    
    class Config {
        +server.host
        +server.port
        +binary_ninja
    }
    
    MCPServer --> HTTPServer : creates
    MCPServer --> Thread : manages
    MCPServer --> BinaryOperations : owns
    MCPServer --> Config : uses
```

**Server Lifecycle**

| Method | Description | Implementation |
|--------|-------------|----------------|
| `__init__(config)` | Initialize server with configuration and create `BinaryOperations` instance | [plugin/server/http_server.py:2076-2080]() |
| `start()` | Create `HTTPServer`, start daemon thread running `serve_forever()` | [plugin/server/http_server.py:2082-2099]() |
| `stop()` | Call `shutdown()` and `server_close()`, join thread, clear references | [plugin/server/http_server.py:2101-2111]() |

The `start()` method uses dynamic class creation to inject the `binary_ops` instance into the handler class:

```python
handler_class = type(
    "MCPRequestHandlerWithOps",
    (MCPRequestHandler,),
    {"binary_ops": self.binary_ops},
)
```

This approach allows the stateless handler class to access the shared `BinaryOperations` instance without global variables.

Sources: [plugin/server/http_server.py:2066-2111]()

## Threading Model

```mermaid
graph TB
    subgraph "Binary Ninja UI Thread"
        BN_UI["Binary Ninja UI"]
        Plugin["BinaryNinjaMCP Plugin"]
    end
    
    subgraph "HTTP Server Thread daemon=True"
        HTTPServer["HTTPServer.serve_forever()"]
        RequestHandler["MCPRequestHandler instances"]
        
        HTTPServer --> RequestHandler
    end
    
    subgraph "Shared Resources"
        BinaryOps["BinaryOperations"]
        CurrentView["current_view BinaryView"]
        
        BinaryOps --> CurrentView
    end
    
    Plugin -->|"start() creates"| HTTPServer
    Plugin -->|"stop() shuts down"| HTTPServer
    RequestHandler -->|"accesses via binary_ops"| BinaryOps
    
    style HTTPServer fill:#e1f5ff
    style BinaryOps fill:#d4edda
```

**Thread Safety Considerations**

The HTTP server runs in a daemon thread separate from Binary Ninja's UI thread. Key design decisions:

1. **Daemon Thread**: Set via `thread.daemon = True` in [plugin/server/http_server.py:2095](). This ensures the thread terminates automatically when Binary Ninja exits, preventing orphaned processes.

2. **Shared State**: The `BinaryOperations` instance is shared between threads. Binary Ninja's API is generally thread-safe for read operations, but modifications to the binary must be made carefully.

3. **Connection Handling**: Uses `Connection: close` header [plugin/server/http_server.py:38]() to encourage clients to disconnect promptly, reducing the chance of broken pipe errors.

Sources: [plugin/server/http_server.py:2082-2099]()

## Request Handler Implementation

### MCPRequestHandler Class Structure

```mermaid
classDiagram
    class MCPRequestHandler {
        +binary_ops: BinaryOperations
        -_endpoints: BinaryNinjaEndpoints
        +endpoints property
        +do_GET()
        +do_POST()
        +_set_headers()
        +_send_json_response()
        +_parse_query_params()
        +_parse_post_params()
        +_check_binary_loaded()
        +_resolve_name_to_address()
        +_c_escape()
        +_handle_decompile()
        +log_message()
    }
    
    class BaseHTTPRequestHandler {
        <<Python stdlib>>
        +path: str
        +command: str
        +headers: dict
        +rfile: IO
        +wfile: IO
    }
    
    class BinaryNinjaEndpoints {
        +search_functions()
        +get_imports()
        +get_exports()
        +define_types()
        +set_function_prototype()
    }
    
    class BinaryOperations {
        +current_view: BinaryView
        +get_function_names()
        +decompile_function()
        +rename_function()
        +get_strings()
    }
    
    MCPRequestHandler --|> BaseHTTPRequestHandler
    MCPRequestHandler --> BinaryNinjaEndpoints : creates on-demand
    MCPRequestHandler --> BinaryOperations : accesses via binary_ops
```

The handler extends Python's `BaseHTTPRequestHandler` and implements HTTP request processing with Binary Ninja-specific logic.

Sources: [plugin/server/http_server.py:14-2063]()

### Endpoints Property Pattern

The handler creates a `BinaryNinjaEndpoints` instance lazily:

```python
@property
def endpoints(self):
    if not hasattr(self, "_endpoints"):
        if not self.binary_ops:
            raise RuntimeError("binary_ops not initialized")
        self._endpoints = BinaryNinjaEndpoints(self.binary_ops)
    return self._endpoints
```

This pattern ensures the endpoints layer has access to `binary_ops` and avoids creating endpoints instances unnecessarily. Implementation at [plugin/server/http_server.py:20-27]().

Sources: [plugin/server/http_server.py:20-27]()

## Request Processing Pipeline

### GET Request Flow

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Parser as Parameter Parser
    participant Check as Binary Check
    participant Endpoints as BinaryNinjaEndpoints
    participant BinOps as BinaryOperations
    
    Client->>Handler: GET /decompile?name=main
    Handler->>Parser: _parse_query_params()
    Parser-->>Handler: {"name": "main"}
    
    Handler->>Check: _check_binary_loaded()
    Check->>BinOps: binary_ops.current_view?
    BinOps-->>Check: BinaryView instance
    Check-->>Handler: True
    
    Handler->>Handler: _handle_decompile("main")
    Handler->>BinOps: get_function_info("main")
    BinOps-->>Handler: func_info
    Handler->>BinOps: decompile_function("main")
    BinOps-->>Handler: decompiled code
    
    Handler->>Handler: _send_json_response(data)
    Handler->>Client: HTTP 200 + JSON body
```

**Key GET Endpoints by Category**

| Category | Endpoints | Implementation Lines |
|----------|-----------|---------------------|
| Status | `/status` | [plugin/server/http_server.py:238-246]() |
| Functions | `/functions`, `/decompile`, `/assembly`, `/il` | [plugin/server/http_server.py:248-791]() |
| Data | `/data`, `/hexdump`, `/strings` | [plugin/server/http_server.py:298-656]() |
| Types | `/localTypes`, `/searchTypes`, `/getUserDefinedType` | [plugin/server/http_server.py:316-890]() |
| Cross-refs | `/getXrefsTo`, `/getXrefsToField`, `/getXrefsToType` | [plugin/server/http_server.py:1372-1588]() |
| Binary Management | `/binaries`, `/selectBinary` | [plugin/server/http_server.py:265-274]() |
| Comments | `/comment`, `/getComment`, `/getFunctionComment` | [plugin/server/http_server.py:892-1156]() |

Sources: [plugin/server/http_server.py:223-1631]()

### POST Request Flow

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Handler as MCPRequestHandler
    participant Parser as POST Parser
    participant BinOps as BinaryOperations
    
    Client->>Handler: POST /rename/function<br/>body: {"oldName": "sub_401000", "newName": "main"}
    Handler->>Parser: _parse_post_params()
    Parser->>Parser: Check Content-Type
    
    alt application/json
        Parser->>Parser: json.loads(post_data)
    else application/x-www-form-urlencoded
        Parser->>Parser: parse_qsl(post_data)
    else text/plain
        Parser->>Parser: {"name": post_data.strip()}
    end
    
    Parser-->>Handler: {"oldName": "sub_401000", "newName": "main"}
    
    Handler->>BinOps: get_function_info("sub_401000")
    BinOps-->>Handler: func_info
    Handler->>BinOps: rename_function("sub_401000", "main")
    BinOps-->>Handler: True
    
    Handler->>Client: {"success": true, "message": "..."}
```

**POST Endpoints**

| Endpoint | Purpose | Lines |
|----------|---------|-------|
| `/load` | Load a binary file | [plugin/server/http_server.py:1695-1709]() |
| `/rename/function` | Rename a function | [plugin/server/http_server.py:1711-1775]() |
| `/rename/data` | Rename a data variable | [plugin/server/http_server.py:1777-1791]() |
| `/comment` | Set comment at address | [plugin/server/http_server.py:1793-1896]() |

Sources: [plugin/server/http_server.py:1685-2063]()

### Parameter Parsing

The handler supports multiple content types for POST requests:

**POST Parameter Parsing Logic**

```mermaid
graph TD
    Start["_parse_post_params()"]
    CheckLen["Content-Length > 0?"]
    GetType["Get Content-Type"]
    
    IsJSON{"Contains<br/>application/json?"}
    IsForm{"Contains<br/>application/x-www-form-urlencoded?"}
    IsText{"Contains<br/>text/plain?"}
    
    ParseJSON["json.loads(post_data)"]
    ParseForm["parse_qsl(post_data)"]
    ParseText["{name: post_data.strip}"]
    
    ReturnEmpty["return {}"]
    ReturnData["return parsed data"]
    
    Start --> CheckLen
    CheckLen -->|No| ReturnEmpty
    CheckLen -->|Yes| GetType
    GetType --> IsJSON
    IsJSON -->|Yes| ParseJSON --> ReturnData
    IsJSON -->|No| IsForm
    IsForm -->|Yes| ParseForm --> ReturnData
    IsForm -->|No| IsText
    IsText -->|Yes| ParseText --> ReturnData
    IsText -->|No| ParseText
```

Implementation at [plugin/server/http_server.py:75-114]().

Sources: [plugin/server/http_server.py:75-114]()

## Error Handling

### Connection Error Handling

The server implements robust handling for client disconnections:

```python
def _set_headers(self, content_type="application/json", status_code=200):
    try:
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Connection", "close")
        self.end_headers()
    except (BrokenPipeError, OSError):
        try:
            import binaryninja as _bn
            _bn.log_warn("Client disconnected while sending headers")
        except Exception:
            pass
```

**Error Handling Strategy**

| Error Type | Location | Handling |
|------------|----------|----------|
| `BrokenPipeError`, `OSError` | Header sending | Log warning, suppress exception | 
| `BrokenPipeError`, `OSError` | Body writing | Log warning, suppress exception |
| General exceptions | Request handlers | Return HTTP 500 with error JSON |
| Missing binary | All endpoints (except status) | Return HTTP 400 "No binary loaded" |
| Invalid parameters | Parameter validation | Return HTTP 400 with help message |
| Function not found | Decompilation, IL, etc. | Return HTTP 404 with available functions list |

Sources: [plugin/server/http_server.py:32-69](), [plugin/server/http_server.py:216-221]()

### Binary Loaded Check

Most endpoints require a binary to be loaded. The `_check_binary_loaded()` method provides this validation:

```python
def _check_binary_loaded(self):
    """Check if a binary is loaded and return appropriate error response if not"""
    if not self.binary_ops or not self.binary_ops.current_view:
        self._send_json_response({"error": "No binary loaded"}, 400)
        return False
    return True
```

This is called at the start of `do_GET()` for all endpoints except `/status`, `/convertNumber`, `/platforms`, `/binaries`, `/views`, and `/selectBinary` [plugin/server/http_server.py:226]().

Sources: [plugin/server/http_server.py:216-221](), [plugin/server/http_server.py:226-227]()

## Helper Utilities

### Address Resolution

The `_resolve_name_to_address()` method converts symbol names or address strings to numeric addresses:

```mermaid
graph TD
    Start["_resolve_name_to_address(ident)"]
    TryHex{"Try parse<br/>as hex?"}
    TryRaw{"get_symbol_by_raw_name?"}
    TryPretty{"get_symbol_by_name?"}
    TryHeuristic{"Match BN pattern?<br/>data_, byte_, word_, etc."}
    TryScan{"Scan data_vars<br/>for matching symbol?"}
    
    ReturnAddr["return (address, label)"]
    ReturnNone["return (None, None)"]
    
    Start --> TryHex
    TryHex -->|"Matches 0x... or<br/>all hex digits"| ReturnAddr
    TryHex -->|No| TryRaw
    TryRaw -->|"Found symbol"| ReturnAddr
    TryRaw -->|No| TryPretty
    TryPretty -->|"Found symbol"| ReturnAddr
    TryPretty -->|No| TryHeuristic
    TryHeuristic -->|"Matches pattern"| ReturnAddr
    TryHeuristic -->|No| TryScan
    TryScan -->|"Found in data_vars"| ReturnAddr
    TryScan -->|No| ReturnNone
```

This method tries multiple strategies to resolve identifiers:
1. Parse as hexadecimal address (with or without `0x` prefix)
2. Look up by raw symbol name
3. Look up by pretty name
4. Match Binary Ninja auto-generated patterns like `data_100003f66`, `byte_401000`, etc.
5. Scan all data variables for matching symbols

Implementation at [plugin/server/http_server.py:117-177]().

Sources: [plugin/server/http_server.py:117-177]()

### Response Formatting

**JSON Response Helper**

```python
def _send_json_response(self, data: Dict[str, Any], status_code: int = 200):
    try:
        self._set_headers(status_code=status_code)
        body = json.dumps(data).encode("utf-8")
        self.wfile.write(body)
    except (BrokenPipeError, OSError):
        bn.log_warn("Client disconnected while sending body")
    except Exception:
        bn.log_debug("Suppressed exception during response write")
```

The method:
- Sets appropriate HTTP headers with CORS support
- Encodes data as UTF-8 JSON
- Handles client disconnections gracefully
- Suppresses cascading errors on failed writes

Sources: [plugin/server/http_server.py:47-69]()

### C String Escaping

The `_c_escape()` method formats raw bytes as C string literals for data declarations:

```python
def _c_escape(self, raw: bytes, limit: int | None = None) -> str:
    """Escape bytes as a C string literal."""
```

It handles:
- Printable ASCII characters (32-126)
- Special escape sequences: `\n`, `\r`, `\t`
- Quote and backslash escaping
- Hex escape codes for non-printable bytes

Used by `/getDataDecl` endpoint to display data variables as C declarations [plugin/server/http_server.py:586-588]().

Sources: [plugin/server/http_server.py:179-201]()

## Logging Integration

The handler integrates with Binary Ninja's logging system:

```python
def log_message(self, format, *args):
    bn.log_info(format % args)
```

All HTTP requests are logged via `bn.log_info()`, making them visible in Binary Ninja's log window. Error conditions use `bn.log_error()` for enhanced visibility.

Sources: [plugin/server/http_server.py:29-30]()

## Response Format Standards

All JSON responses follow consistent patterns:

**Success Response**
```json
{
    "decompiled": "...",
    "function": {
        "name": "main",
        "address": "0x401000",
        "size": 128
    }
}
```

**Error Response**
```json
{
    "error": "Function not found",
    "requested_name": "invalid_func",
    "available_functions": ["main", "sub_401000", ...],
    "help": "..."
}
```

**Paginated Response**
```json
{
    "functions": [...],
    "total": 1250,
    "offset": 0,
    "limit": 100
}
```

Error responses include:
- `error`: Error message
- `help`: Usage guidance (when applicable)
- `received`: Echo of received parameters for debugging
- Context-specific hints (available functions, types, etc.)

Sources: [plugin/server/http_server.py:238-1631]()

---

# Page: BinaryNinjaEndpoints

# BinaryNinjaEndpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



## Purpose and Scope

The `BinaryNinjaEndpoints` class serves as the API endpoint layer between the HTTP server and core Binary Ninja operations. It provides request validation, error handling, and response formatting for all HTTP endpoints exposed by the plugin. This layer translates HTTP-level operations into structured calls to the underlying `BinaryOperations` class, ensuring consistent error handling and response formats across all endpoints.

For information about the HTTP server that routes requests to these endpoints, see [MCPServer Implementation](#6.2). For details on the underlying core operations, see [BinaryOperations](#6.4). For the complete HTTP API reference, see [HTTP API Reference](#5).

**Sources:** [plugin/api/endpoints.py:1-739]()

## Architecture and Layer Position

`BinaryNinjaEndpoints` occupies the middle layer in the plugin's three-layer architecture, positioned between the HTTP request handlers and the core analysis operations:

```mermaid
graph TD
    HTTP["MCPRequestHandler<br/>(HTTP Layer)"]
    Endpoints["BinaryNinjaEndpoints<br/>(API Layer)"]
    BinOps["BinaryOperations<br/>(Core Layer)"]
    BNAPI["Binary Ninja API"]
    
    HTTP -->|"do_GET()<br/>do_POST()"| Endpoints
    Endpoints -->|"Validated requests"| BinOps
    BinOps -->|"Direct API calls"| BNAPI
    
    HTTP -.->|"Direct calls for<br/>simple operations"| BinOps
```

**Sources:** [plugin/api/endpoints.py:7-9](), [plugin/server/http_server.py:20-27]()

## Initialization and Dependencies

The `BinaryNinjaEndpoints` class is instantiated on-demand by the HTTP request handler, ensuring that it always has access to the current `BinaryOperations` instance:

```mermaid
graph LR
    Handler["MCPRequestHandler"]
    EndpointsProp["@property endpoints"]
    Create["BinaryNinjaEndpoints(binary_ops)"]
    BinOps["binary_ops instance"]
    
    Handler -->|"Access .endpoints"| EndpointsProp
    EndpointsProp -->|"Creates if needed"| Create
    BinOps -.->|"Injected dependency"| Create
```

The handler creates endpoints lazily:

| Component | Responsibility |
|-----------|---------------|
| `MCPRequestHandler.binary_ops` | Class-level reference to `BinaryOperations` instance |
| `MCPRequestHandler.endpoints` | Property that creates `BinaryNinjaEndpoints` with current `binary_ops` |
| `BinaryNinjaEndpoints.__init__` | Stores reference to `BinaryOperations` for delegation |

**Sources:** [plugin/server/http_server.py:14-27](), [plugin/api/endpoints.py:7-9]()

## Core Responsibilities

The endpoints layer provides four primary functions:

### 1. Request Validation

Endpoints validate parameters before forwarding to core operations:

```mermaid
graph TD
    Request["HTTP Request"]
    Validate["Parameter Validation"]
    CheckBinary["Binary Loaded Check"]
    ParseType["Type Parsing"]
    Error["Return Error Response"]
    Forward["Forward to BinaryOperations"]
    
    Request --> Validate
    Validate -->|"Missing params"| Error
    Validate -->|"Valid"| CheckBinary
    CheckBinary -->|"No binary"| Error
    CheckBinary -->|"Binary loaded"| ParseType
    ParseType -->|"Parse failed"| Error
    ParseType -->|"Success"| Forward
```

Examples of validation:
- **Required parameters**: Checking for missing function names, addresses, or type strings
- **Binary state**: Verifying a binary is loaded before operations that require it
- **Format validation**: Parsing hex addresses, validating type strings
- **Type parsing**: Pre-parsing C type strings before applying them

**Sources:** [plugin/api/endpoints.py:237-243](), [plugin/api/endpoints.py:525-551](), [plugin/api/endpoints.py:661-709]()

### 2. Error Handling

The layer provides consistent error handling with descriptive messages:

| Error Type | Handling Strategy | Example |
|------------|------------------|---------|
| Missing binary | Raise `RuntimeError` | `"No binary loaded"` |
| Invalid parameter | Raise `ValueError` | `"Function 'foo' not found"` |
| Parse failure | Raise `ValueError` with details | `"Failed to parse prototype: int foo"` |
| Operation failure | Raise `ValueError` with context | `"Failed to rename variable: {error}"` |
| Not found | Return `None` or empty dict | Function not found returns `None` |

**Sources:** [plugin/api/endpoints.py:97-103](), [plugin/api/endpoints.py:331-350]()

### 3. Response Formatting

Endpoints format raw Binary Ninja data into consistent JSON-serializable structures:

```mermaid
graph LR
    RawData["Raw BN Objects"]
    Extract["Extract Fields"]
    Format["Format Values"]
    Structure["Structure Response"]
    JSON["JSON-Ready Dict"]
    
    RawData --> Extract
    Extract --> Format
    Format --> Structure
    Structure --> JSON
```

Common formatting patterns:
- **Addresses**: Convert integers to hex strings with `hex()`
- **Symbol metadata**: Extract name, raw_name, full_name, address, type
- **Binary listings**: Add sequential IDs, selectors, active flags
- **Status indicators**: Boolean flags and descriptive messages
- **Error responses**: Include error message, help text, and context

**Sources:** [plugin/api/endpoints.py:25-50](), [plugin/api/endpoints.py:105-124](), [plugin/api/endpoints.py:191-203]()

### 4. Multi-Binary Management

The endpoints layer adds presentation-level concerns to multi-binary operations:

```mermaid
graph TD
    RawList["BinaryOperations.list_open_binaries()"]
    Format["_format_binary_listing()"]
    AddOrdinal["Add sequential IDs (1..N)"]
    AddSelectors["Generate selector list"]
    AddBasename["Extract basename"]
    Return["Return formatted list"]
    
    RawList --> Format
    Format --> AddOrdinal
    AddOrdinal --> AddSelectors
    AddSelectors --> AddBasename
    AddBasename --> Return
```

The formatted binary listing includes:
- **Ordinal ID**: Sequential number (1-based) for user-friendly selection
- **View ID**: Internal BinaryView ID from core operations
- **Filename**: Full path to binary file
- **Basename**: Filename without path
- **Active flag**: Whether this binary is currently selected
- **Selectors**: List of all valid identifiers for selecting this binary

**Sources:** [plugin/api/endpoints.py:24-50](), [plugin/api/endpoints.py:52-95]()

## Method Categories

The `BinaryNinjaEndpoints` class organizes its methods into logical categories:

### Status and Binary Management

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_status()` | Check if binary is loaded | Dict with loaded flag and filename |
| `list_binaries()` | List all open binaries | Dict with formatted binary list |
| `select_binary(ident)` | Switch active binary | Dict with selected binary info or error |
| `get_entry_points()` | Get binary entry points | List of entry point dicts |

**Sources:** [plugin/api/endpoints.py:11-23](), [plugin/api/endpoints.py:52-95]()

### Function Analysis

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `get_function_info(identifier)` | Get function metadata | Function name or address | Dict with name, address, symbol info |
| `decompile_function(identifier)` | Decompile to C pseudocode | Function name or address | String of decompiled code or None |
| `get_assembly_function(identifier)` | Get disassembly | Function name or address | String of assembly or None |
| `search_functions(term, offset, limit)` | Search by name | Search term, pagination | List of matching functions |
| `make_function_at(address, arch)` | Create function | Address, optional platform | Dict with status or error |

**Sources:** [plugin/api/endpoints.py:97-103](), [plugin/api/endpoints.py:237-251](), [plugin/api/endpoints.py:253-285]()

### Symbol and Data Queries

| Method | Purpose | Pagination | Returns |
|--------|---------|-----------|---------|
| `get_imports(offset, limit)` | List imported functions | Yes | List of import symbols |
| `get_exports(offset, limit)` | List exported symbols | Yes | List of export symbols |
| `get_namespaces(offset, limit)` | List C++ namespaces | Yes | List of namespace strings |
| `get_defined_data(offset, limit)` | List data variables | Yes | List of data var dicts |

**Sources:** [plugin/api/endpoints.py:105-167](), [plugin/api/endpoints.py:168-203]()

### Type System Operations

```mermaid
graph TB
    TypeOps["Type System Endpoints"]
    
    DefineTypes["define_types(c_code)"]
    DeclareType["declare_c_type(c_declaration)"]
    SetProto["set_function_prototype(addr, proto)"]
    SetVarType["set_local_variable_type(fn, var, type)"]
    
    TypeOps --> DefineTypes
    TypeOps --> DeclareType
    TypeOps --> SetProto
    TypeOps --> SetVarType
    
    DefineTypes -.->|"Multiple types from source"| ParseBlock["parse_types_from_string()"]
    DeclareType -.->|"Single declaration"| ParseBlock
    SetProto -.->|"Function type"| ParseProto["parse_type_string()"]
    SetVarType -.->|"Variable type"| ParseProto
```

**Type Definition Methods:**

| Method | Input Format | Parse Strategy | Result |
|--------|-------------|----------------|--------|
| `define_types()` | Multi-line C code | `parse_types_from_string()` | Dict of defined types |
| `declare_c_type()` | Single C declaration | `parse_types_from_string()` | Dict with defined_types, count |
| `set_function_prototype()` | Function signature | Multiple fallback parsers | Dict with status, applied_type |
| `set_local_variable_type()` | C type string | `parse_type_string()` | Dict with status, applied_type |

**Sources:** [plugin/api/endpoints.py:287-315](), [plugin/api/endpoints.py:617-659](), [plugin/api/endpoints.py:525-615](), [plugin/api/endpoints.py:661-736]()

### Variable Operations

The endpoints layer provides both single and batch variable operations:

```mermaid
graph TD
    VarOps["Variable Operations"]
    
    Rename["rename_variable(fn, old, new)"]
    Retype["retype_variable(fn, name, type)"]
    BatchRename["rename_variables(fn, renames)"]
    
    VarOps --> Rename
    VarOps --> Retype
    VarOps --> BatchRename
    
    Rename -.->|"Single operation"| GetVar["get_variable_by_name()"]
    Retype -.->|"Single operation"| GetVar
    BatchRename -.->|"Multiple operations"| Loop["Iterate rename pairs"]
    Loop -.->|"For each"| GetVar
```

**Batch Renaming Features:**
- Accepts both list format (`[{"old": "x", "new": "y"}]`) and dict format (`{"x": "y"}`)
- Processes renames sequentially, allowing later renames to reference earlier results
- Returns detailed per-item success/failure status
- Triggers function reanalysis after all operations

**Sources:** [plugin/api/endpoints.py:317-350](), [plugin/api/endpoints.py:487-520](), [plugin/api/endpoints.py:352-485]()

## Request Validation Patterns

The endpoints layer implements consistent validation patterns across all methods:

### Parameter Validation Pattern

```python
# 1. Check for required parameters
if not required_param:
    raise ValueError("Missing required parameter")

# 2. Validate binary loaded (if needed)
if not self.binary_ops.current_view:
    raise RuntimeError("No binary loaded")

# 3. Resolve identifiers (functions, addresses)
func = self.binary_ops.get_function_by_name_or_address(identifier)
if not func:
    raise ValueError(f"Function '{identifier}' not found")

# 4. Parse/validate input formats
try:
    type_obj, _ = self.binary_ops.current_view.parse_type_string(type_str)
except Exception as e:
    raise ValueError(f"Failed to parse type: {e}")

# 5. Execute operation with error context
try:
    result = perform_operation()
except Exception as e:
    raise ValueError(f"Operation failed: {e}")
```

**Sources:** [plugin/api/endpoints.py:525-615](), [plugin/api/endpoints.py:661-736]()

## Type System Parsing with Fallbacks

The `set_function_prototype()` method demonstrates sophisticated error handling with multiple parsing fallbacks:

```mermaid
graph TD
    Input["Prototype String"]
    Method1["parse_type_string()"]
    Method2["parse_types_from_string()"]
    Method3["Synthesize declaration"]
    Success["Apply type to function"]
    Error["Raise ValueError"]
    
    Input --> Method1
    Method1 -->|"Success"| Success
    Method1 -->|"Failed"| Method2
    Method2 -->|"Success"| Success
    Method2 -->|"Failed"| Method3
    Method3 -->|"Success"| Success
    Method3 -->|"Failed"| Error
```

**Fallback sequence:**
1. **Direct parsing**: Try `parse_type_string()` on prototype as-is
2. **Declaration block**: Parse as complete type declaration with `parse_types_from_string()`
3. **Synthesized declaration**: For bare signatures like `int(char*)`, insert function name and retry
4. **Error with context**: If all methods fail, return error with original input and last exception

**Sources:** [plugin/api/endpoints.py:525-615]()

## Response Format Standards

All endpoint methods follow consistent response formatting:

### Success Response Formats

| Operation Type | Response Structure | Example Keys |
|---------------|-------------------|--------------|
| Status check | Dict with state flags | `loaded`, `filename` |
| List operation | Dict with array | `binaries`, `functions`, `imports` |
| Single item | Dict with item fields | `name`, `address`, `type` |
| Mutation | Dict with status | `status`, `message`, `success` |
| Error | Dict with error info | `error`, `help`, `received` |

### Multi-Binary Response Format

```python
{
    "binaries": [
        {
            "id": "1",              # Sequential ordinal
            "view_id": "uuid",      # Internal view ID
            "filename": "/path/to/binary",
            "basename": "binary",
            "active": True,         # Currently selected
            "selectors": ["1", "uuid", "/path/to/binary", "binary"]
        }
    ]
}
```

**Sources:** [plugin/api/endpoints.py:25-50](), [plugin/api/endpoints.py:52-95]()

## Integration with HTTP Server

The HTTP server accesses endpoints through a lazy-initialized property:

```mermaid
sequenceDiagram
    participant Handler as MCPRequestHandler
    participant Prop as @property endpoints
    participant Create as __init__
    participant Endpoints as BinaryNinjaEndpoints
    participant BinOps as BinaryOperations
    
    Handler->>Prop: Access self.endpoints
    Prop->>Prop: Check _endpoints exists?
    Prop->>Create: Create if needed
    Create->>Endpoints: BinaryNinjaEndpoints(binary_ops)
    Endpoints->>BinOps: Store reference
    Prop-->>Handler: Return endpoints instance
    Handler->>Endpoints: Call endpoint method
    Endpoints->>BinOps: Delegate to core operations
```

**HTTP Handler Usage Patterns:**

```python
# Pattern 1: Simple delegation
result = self.endpoints.get_imports(offset, limit)
self._send_json_response({"imports": result})

# Pattern 2: With error handling
try:
    result = self.endpoints.make_function_at(address_str, arch)
    if isinstance(result, dict) and result.get("error"):
        self._send_json_response(result, 400)
    else:
        self._send_json_response(result)
except ValueError as ve:
    self._send_json_response({"error": str(ve)}, 400)
```

**Sources:** [plugin/server/http_server.py:20-27](), [plugin/server/http_server.py:262-278](), [plugin/server/http_server.py:1196-1206]()

## Error Handling Strategy

The endpoints layer uses Python exceptions for error propagation, which are caught by the HTTP handler:

```mermaid
graph TD
    Endpoint["Endpoint Method"]
    RuntimeErr["RuntimeError<br/>(No binary)"]
    ValueError["ValueError<br/>(Invalid input)"]
    Exception["Exception<br/>(Unexpected)"]
    Handler["HTTP Handler"]
    JSON400["JSON Response 400"]
    JSON500["JSON Response 500"]
    
    Endpoint -->|"No binary loaded"| RuntimeErr
    Endpoint -->|"Invalid param/parse fail"| ValueError
    Endpoint -->|"Other errors"| Exception
    
    RuntimeErr --> Handler
    ValueError --> Handler
    Exception --> Handler
    
    Handler -->|RuntimeError| JSON400
    Handler -->|ValueError| JSON400
    Handler -->|Exception| JSON500
```

**Exception Types and HTTP Status Codes:**

| Exception | Meaning | HTTP Status | Response Format |
|-----------|---------|-------------|-----------------|
| `RuntimeError` | Binary not loaded | 400 | `{"error": "No binary loaded"}` |
| `ValueError` | Invalid input | 400 | `{"error": "...", "help": "..."}` |
| `Exception` | Operation failure | 500 | `{"error": "...", "details": "..."}` |

**Sources:** [plugin/api/endpoints.py:237-243](), [plugin/api/endpoints.py:331-350](), [plugin/server/http_server.py:1176-1184]()

## Platform Enumeration for Error Responses

The `make_function_at()` method demonstrates comprehensive error handling by enumerating available platforms when an invalid architecture is specified:

```python
# On ValueError from architecture validation:
platforms = []
try:
    plats_obj = getattr(bn, 'Platform', None)
    if plats_obj is not None:
        platforms = [str(getattr(p, 'name', str(p))) for p in list(plats_obj)]
except Exception:
    # Fallback to hardcoded list
    platforms = [
        'decree-x86', 'efi-x86', 'efi-windows-x86', 'efi-x86_64',
        'linux-x86', 'linux-x86_64', 'linux-aarch64', 'linux-armv7',
        'mac-x86', 'mac-x86_64', 'mac-aarch64',
        'windows-x86', 'windows-x86_64', 'windows-aarch64',
        # ... 40+ platforms
    ]
return {"error": str(e), "available_platforms": platforms}
```

This pattern allows LLM clients to automatically retry with correct platform identifiers.

**Sources:** [plugin/api/endpoints.py:253-285]()

## Usage Examples

### Direct HTTP Handler Usage

```python
# In MCPRequestHandler.do_GET()

# Simple query with pagination
if path == "/imports":
    imports = self.endpoints.get_imports(offset, limit)
    self._send_json_response({"imports": imports})

# Binary selection
elif path == "/selectBinary":
    ident = params.get("view") or params.get("binary")
    if not ident:
        self._send_json_response({"error": "Missing parameter"}, 400)
    else:
        self._send_json_response(self.endpoints.select_binary(ident))

# Function search with pagination
elif path == "/searchFunctions":
    search_term = params.get("query", "")
    matches = self.endpoints.search_functions(search_term, offset, limit)
    self._send_json_response({"matches": matches})
```

**Sources:** [plugin/server/http_server.py:262-278](), [plugin/server/http_server.py:269-274](), [plugin/server/http_server.py:658-661]()

### Type Definition Operations

```python
# In MCPRequestHandler.do_GET()

# Define types from C code
if path == "/defineTypes":
    c_code = params.get("cCode")
    if not c_code:
        self._send_json_response({"error": "Missing cCode parameter"}, 400)
        return
    try:
        self._send_json_response(self.endpoints.define_types(c_code))
    except Exception as e:
        self._send_json_response({"error": str(e)}, 500)

# Declare single type
elif path == "/declareCType":
    c_decl = params.get("declaration")
    if not c_decl:
        self._send_json_response({"error": "Missing declaration parameter"}, 400)
        return
    try:
        self._send_json_response(self.endpoints.declare_c_type(c_decl))
    except ValueError as ve:
        self._send_json_response({"error": str(ve)}, 400)
```

**Sources:** [plugin/server/http_server.py:1590-1625]()

---

# Page: BinaryOperations

# BinaryOperations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)

</details>



## Purpose and Scope

The `BinaryOperations` class is the core analysis layer of the Binary Ninja MCP plugin. It encapsulates all direct interactions with the Binary Ninja API, providing a comprehensive interface for binary analysis operations. This class handles multi-binary management, function analysis, type system queries, data inspection, and cross-reference resolution.

For HTTP endpoint implementations that use these operations, see [BinaryNinjaEndpoints](#6.3). For the HTTP server that routes requests to endpoints, see [MCPServer Implementation](#6.2).

**Sources:** [plugin/core/binary_operations.py:12-21]()

---

## Class Architecture

### Initialization and State Management

The `BinaryOperations` class maintains state for managing multiple open binaries and provides operations on the currently active binary view.

```mermaid
graph TB
    Config["BinaryNinjaConfig"]
    BinaryOps["BinaryOperations"]
    CurrentView["_current_view<br/>(Optional[BinaryView])"]
    ViewsById["_views_by_id<br/>(dict[str, weakref])"]
    IdByFilename["_id_by_filename<br/>(dict[str, str])"]
    NextViewId["_next_view_id<br/>(int counter)"]
    
    Config -->|"passed to __init__"| BinaryOps
    BinaryOps -->|"maintains"| CurrentView
    BinaryOps -->|"maintains"| ViewsById
    BinaryOps -->|"maintains"| IdByFilename
    BinaryOps -->|"maintains"| NextViewId
    
    CurrentView -.->|"strong reference"| BV1["BinaryView 1"]
    ViewsById -.->|"weak references"| BV1
    ViewsById -.->|"weak references"| BV2["BinaryView 2"]
    ViewsById -.->|"weak references"| BV3["BinaryView 3"]
    
    IdByFilename -->|"maps filename → id"| ViewsById
```

**Sources:** [plugin/core/binary_operations.py:12-21](), [plugin/core/binary_operations.py:22-36]()

### Key Design Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Weak References** | `weakref.ref()` for tracked views | Automatic cleanup when Binary Ninja closes a file |
| **Property Pattern** | `current_view` getter/setter | Auto-registration of views when set as current |
| **Pruning Strategy** | `_prune_views()` called before operations | Remove dead references periodically |
| **ID Generation** | Monotonic counter `_next_view_id` | Stable identifiers for view selection |
| **Filename Deduplication** | `_id_by_filename` mapping | Reuse IDs when same file reopened |

**Sources:** [plugin/core/binary_operations.py:17-20](), [plugin/core/binary_operations.py:83-111]()

---

## Multi-Binary Management System

### View Registration and Tracking

The multi-binary system uses weak references to track open binaries without preventing Binary Ninja's internal cleanup mechanisms.

```mermaid
sequenceDiagram
    participant API as "API/UI"
    participant Ops as "BinaryOperations"
    participant Prune as "_prune_views()"
    participant Register as "_register_view()"
    participant Store as "_views_by_id"
    
    API->>Ops: "current_view = bv"
    Ops->>Register: "_register_view(bv)"
    Register->>Prune: "Clean up dead refs"
    Prune->>Store: "Remove None refs"
    Register->>Store: "Check if bv already tracked"
    
    alt Object already tracked
        Store-->>Register: "Return existing id"
    else New object
        Register->>Register: "Check filename dedup"
        alt Filename exists
            Register->>Store: "Update weakref for id"
            Store-->>Register: "Return existing id"
        else New file
            Register->>Register: "vid = _next_view_id++"
            Register->>Store: "Store weakref(bv)"
            Store-->>Register: "Return new id"
        end
    end
    
    Register-->>Ops: "vid"
    Ops->>Ops: "Log registration"
```

**Sources:** [plugin/core/binary_operations.py:112-146](), [plugin/core/binary_operations.py:83-111]()

### View Selection Mechanism

The `select_view()` method accepts multiple identifier formats:

| Identifier Type | Example | Resolution Strategy |
|----------------|---------|---------------------|
| View ID | `"1"`, `"2"` | Direct lookup in `_views_by_id` |
| 1-based ordinal | `"1"`, `"2"` (when ID not found) | Map to `list_open_binaries()[index-1]` |
| Absolute filename | `"/path/to/binary"` | Lookup in `_id_by_filename` |
| Basename | `"binary.exe"` | Scan all views for matching basename |

```mermaid
graph TD
    SelectView["select_view(ident)"]
    Prune["_prune_views()"]
    TryID["Try as view ID"]
    TryOrdinal["Try as 1-based ordinal"]
    TryFilename["Try as filename"]
    TryBasename["Scan for basename match"]
    SetCurrent["Set current_view"]
    
    SelectView --> Prune
    Prune --> TryID
    TryID -->|"found"| SetCurrent
    TryID -->|"not found"| TryOrdinal
    TryOrdinal -->|"found"| SetCurrent
    TryOrdinal -->|"not found"| TryFilename
    TryFilename -->|"found"| SetCurrent
    TryFilename -->|"not found"| TryBasename
    TryBasename -->|"found"| SetCurrent
    TryBasename -->|"not found"| Return["Return None"]
    SetCurrent --> ReturnInfo["Return {id, filename}"]
```

**Sources:** [plugin/core/binary_operations.py:226-299]()

---

## Function Analysis Operations

### Function Resolution Strategy

The `get_function_by_name_or_address()` method implements a multi-stage fallback strategy for robustly finding functions:

```mermaid
graph TD
    Input["identifier: Union[str, int]"]
    ParseAddr["Parse as address<br/>(hex or decimal)"]
    GetAtAddr["get_function_at(addr)"]
    CaseSensitive["Case-sensitive name match"]
    CaseInsensitive["Case-insensitive name match"]
    SymbolLookup["Symbol table lookup<br/>get_symbol_by_raw_name()"]
    NotFound["Return None"]
    Found["Return Function"]
    
    Input --> ParseAddr
    ParseAddr -->|"success"| GetAtAddr
    GetAtAddr -->|"found"| Found
    GetAtAddr -->|"not found"| CaseSensitive
    ParseAddr -->|"ValueError"| CaseSensitive
    
    CaseSensitive -->|"found"| Found
    CaseSensitive -->|"not found"| CaseInsensitive
    CaseInsensitive -->|"found"| Found
    CaseInsensitive -->|"not found"| SymbolLookup
    SymbolLookup -->|"found"| Found
    SymbolLookup -->|"not found"| NotFound
```

**Sources:** [plugin/core/binary_operations.py:301-350]()

### Function Representation Methods

| Method | Output Format | Key Features |
|--------|---------------|--------------|
| `decompile_function()` | HLIL with addresses | `"{addr:08x}        {instruction}"` per line |
| `get_function_il()` | Selectable IL view | Supports HLIL/MLIL/LLIL, optional SSA form |
| `get_assembly_function()` | Assembly with annotations | Includes hex bytes, comments, call targets |

#### IL View Selection

The `get_function_il()` method normalizes view names:

```python
# View name aliases (case-insensitive)
"il" / "llil" / "low" / "lowlevel" → "llil"
"mlil" / "medium" / "mediumlevel" → "mlil"
default / "hlil" / "high" → "hlil"
```

**Sources:** [plugin/core/binary_operations.py:670-728](), [plugin/core/binary_operations.py:730-793](), [plugin/core/binary_operations.py:1786-1890]()

### Assembly Generation with Annotations

The `get_assembly_function()` method produces richly annotated assembly output:

```mermaid
graph LR
    Function["Function object"]
    Blocks["Basic blocks"]
    GetInstr["_get_instruction_with_annotations()"]
    Disasm["Binary Ninja disassembly"]
    Annotate["Annotation pipeline"]
    Output["Formatted output"]
    
    Function --> Blocks
    Blocks -->|"for each block"| GetInstr
    GetInstr --> Disasm
    Disasm --> Annotate
    
    Annotate --> CallTargets["Resolve call targets<br/>to function names"]
    Annotate --> MemRefs["Annotate memory refs<br/>with variable names"]
    Annotate --> Comments["Append user comments"]
    
    CallTargets --> Output
    MemRefs --> Output
    Comments --> Output
    
    Output --> Format["addr  hex_bytes  instruction  ; comment"]
```

**Sources:** [plugin/core/binary_operations.py:1786-1890](), [plugin/core/binary_operations.py:1892-2000]()

---

## Type System Operations

### Type Resolution and Discovery

The type system operations support querying both local (user-defined) types and platform library types.

```mermaid
graph TB
    ListTypes["list_local_types()"]
    SearchTypes["search_local_types()"]
    GetTypeInfo["get_type_info()"]
    
    ListTypes --> UTC["user_type_container.types"]
    ListTypes --> ViewTypes["bv.types"]
    ListTypes --> PlatformLibs["platform.type_libraries<br/>(optional)"]
    
    SearchTypes --> ListTypes
    SearchTypes --> Filter["Substring match on<br/>name or declaration"]
    
    GetTypeInfo --> LocalResolve["bv.get_type_by_name()"]
    GetTypeInfo --> LibResolve["platform libraries<br/>fallback"]
    GetTypeInfo --> ExtractDetails["Extract members,<br/>enum values, etc."]
    
    UTC --> Normalize["Normalize type entries"]
    ViewTypes --> Normalize
    PlatformLibs --> Normalize
    
    Normalize --> Classify["Classify type kind:<br/>struct/union/enum/typedef"]
    Classify --> Results["List of {name, kind, decl}"]
```

**Type Classification Logic:**

The system classifies types by examining `TypeClass` and `StructureVariant`:

| Type Class | Variant | Kind |
|-----------|---------|------|
| `StructureTypeClass` | `StructStructureType` | `"struct"` |
| `StructureTypeClass` | `UnionStructureType` | `"union"` |
| `StructureTypeClass` | `ClassStructureType` | `"class"` |
| `EnumerationTypeClass` | - | `"enum"` |
| `NamedTypeReferenceClass` | - | `"typedef"` |
| `IntegerTypeClass` | - | `"int"` |
| `PointerTypeClass` | - | `"pointer"` |

**Sources:** [plugin/core/binary_operations.py:1173-1374](), [plugin/core/binary_operations.py:1376-1399](), [plugin/core/binary_operations.py:1401-1564]()

### Type Information Retrieval

The `get_type_info()` method provides detailed type information:

```mermaid
graph TD
    GetTypeInfo["get_type_info(name)"]
    LocalLookup["bv.get_type_by_name()"]
    LibraryFallback["Scan platform.type_libraries"]
    
    GetTypeInfo --> LocalLookup
    LocalLookup -->|"found"| ExtractInfo["Extract type details"]
    LocalLookup -->|"not found"| LibraryFallback
    LibraryFallback -->|"found"| ExtractInfo
    LibraryFallback -->|"not found"| ReturnDefault["Return defaults"]
    
    ExtractInfo --> CheckClass["Check type_class"]
    
    CheckClass -->|"StructureTypeClass"| ExtractMembers["Extract members:<br/>{name, type, offset}"]
    CheckClass -->|"EnumerationTypeClass"| ExtractEnumMembers["Extract enum_members:<br/>{name, value}"]
    CheckClass -->|"NamedTypeReferenceClass"| InferUnderlying["Infer underlying type<br/>from declaration text"]
    
    ExtractMembers --> BuildResult["Build result dict"]
    ExtractEnumMembers --> BuildResult
    InferUnderlying --> BuildResult
    
    BuildResult --> Return["{name, kind, decl,<br/>members?, enum_members?,<br/>underlying?, source}"]
```

**Sources:** [plugin/core/binary_operations.py:1401-1564]()

---

## Data Inspection Operations

### Defined Data Variables

The `get_defined_data()` method retrieves data variables with rich metadata:

```mermaid
graph LR
    DataVars["bv.data_vars"]
    GetDataVar["get_data_var_at(addr)"]
    GetType["Extract type info"]
    ReadValue["Read numeric value<br/>(if ≤8 bytes)"]
    ReadBytes["Read preview bytes"]
    InferSize["infer_data_size()<br/>heuristic"]
    
    DataVars -->|"for each addr"| GetDataVar
    GetDataVar --> GetType
    GetType -->|"type.width"| ReadValue
    GetType --> ReadBytes
    
    GetType -->|"width=None"| InferSize
    
    ReadValue --> Format["Format result"]
    ReadBytes --> Format
    InferSize --> Format
    
    Format --> Result["{address, name, type,<br/>size, value, bytes_hex,<br/>ascii_preview, repr}"]
```

**Result fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | `str` | Hex address |
| `name` | `str` | Symbol name or `"(unnamed)"` |
| `type` | `str` | Type string if available |
| `size` / `width` | `int` | Exact defined size in bytes |
| `value` | `str` | Integer value for small types (≤8 bytes) |
| `bytes_hex` | `str` | Hex representation of bytes |
| `ascii_preview` | `str` | ASCII visualization (`.` for non-printable) |
| `repr` | `str` | Concise summary: `"int:42"`, `"ascii:\"hello\""`, or `"hex:..."` |

**Sources:** [plugin/core/binary_operations.py:970-1102]()

### Data Size Inference Heuristic

When Binary Ninja doesn't provide a type width, `infer_data_size()` scans HLIL for memory operation calls:

```mermaid
graph TD
    InferSize["infer_data_size(address)"]
    CheckBN["Check DataVariable.type.width"]
    CheckBN -->|"available"| ReturnWidth["Return type.width"]
    CheckBN -->|"not available"| ScanHLIL["Scan all functions' HLIL"]
    
    ScanHLIL --> FilterInstr["Filter instructions<br/>containing hex(address)"]
    FilterInstr --> CheckFuncs["Check for memcmp, strncmp,<br/>memcpy, strncpy calls"]
    CheckFuncs --> ExtractConsts["Extract numeric constants<br/>from instruction text"]
    ExtractConsts --> PickLast["Last constant = likely size"]
    PickLast --> CollectMax["Collect max across all calls"]
    CollectMax --> ReturnMax["Return maximum size found"]
```

**Sources:** [plugin/core/binary_operations.py:1104-1171]()

### String Extraction

The `get_strings()` method retrieves all strings with fallback decoding:

```mermaid
graph LR
    GetStrings["bv.get_strings() or<br/>bv.strings"]
    Extract["Extract StringReference attrs:<br/>start, length, type, value"]
    FallbackRead["Fallback: read raw bytes"]
    Decode["Decode: UTF-8 → Latin-1"]
    Escape["escape_non_ascii()"]
    Result["{address, length, type, value}"]
    
    GetStrings --> Extract
    Extract -->|"value=None"| FallbackRead
    FallbackRead --> Decode
    Extract -->|"value present"| Escape
    Decode --> Escape
    Escape --> Result
```

**Sources:** [plugin/core/binary_operations.py:1566-1653]()

---

## Cross-Reference Analysis System

The cross-reference system implements multiple strategies for finding usages of different entity types.

### Address Cross-References

The `get_xrefs_to_address()` method finds all code and data references to a specific address:

```mermaid
graph TB
    XrefAddr["get_xrefs_to_address(address)"]
    CodeRefs["bv.get_code_refs(addr)"]
    DataRefs["bv.get_data_refs(addr)"]
    Heuristic["Following call heuristic"]
    
    XrefAddr --> CodeRefs
    XrefAddr --> DataRefs
    
    CodeRefs --> ProcessCode["For each code ref"]
    ProcessCode --> GetFunc["ref.function"]
    ProcessCode --> Heuristic
    
    Heuristic --> CheckArgReg["Address loaded into<br/>arg register?<br/>(rcx, rdx, r8, r9, rdi, rsi)"]
    CheckArgReg -->|"yes"| ScanForward["Scan forward 16 instrs"]
    ScanForward --> FindCall["Find call instruction<br/>before register clobbered"]
    FindCall -->|"found"| AttachCall["Attach following_call_address<br/>and following_call_target"]
    
    ProcessCode --> BuildCodeEntry["{function, address,<br/>following_call_address?,<br/>following_call_target?}"]
    
    DataRefs --> ProcessData["For each data ref"]
    ProcessData --> BuildDataEntry["{function, address}"]
    
    BuildCodeEntry --> Result["Result dict with<br/>code_references and<br/>data_references lists"]
    BuildDataEntry --> Result
```

**Following Call Heuristic:** When a data address is loaded into a parameter register (x64 calling convention), the system attempts to identify if that value is passed to a subsequent call, which helps determine how the data is used.

**Sources:** [plugin/core/binary_operations.py:2167-2297]()

### Struct Field Cross-References

The `get_xrefs_to_field()` method combines multiple strategies:

```mermaid
graph TB
    XrefField["get_xrefs_to_field(struct_name, field_name)"]
    ResolveOffset["Resolve member offset<br/>from struct type"]
    HLILScan["Scan HLIL for textual matches:<br/>.field_name or ->field_name"]
    GlobalInstances["Find global data vars<br/>of struct type"]
    
    XrefField --> ResolveOffset
    XrefField --> HLILScan
    
    ResolveOffset --> GlobalInstances
    
    GlobalInstances --> ComputeFieldAddr["field_addr = base + offset"]
    ComputeFieldAddr --> GetCodeRefs["bv.get_code_refs(field_addr)"]
    GetCodeRefs --> ResultGlobal["Add {kind: 'global-field-ref',<br/>function, address, field_address}"]
    
    HLILScan --> RegexMatch["Regex: (\.|->)\s*field_name"]
    RegexMatch --> ResultHLIL["Add {kind: 'hlil-match',<br/>function, address, text}"]
    
    ResultGlobal --> CombineResults["Return list of all refs"]
    ResultHLIL --> CombineResults
```

**Sources:** [plugin/core/binary_operations.py:2299-2383]()

### Struct Cross-References

The `get_xrefs_to_struct()` method is the most comprehensive, combining multiple heuristics:

```mermaid
graph TB
    XrefStruct["get_xrefs_to_struct(struct_name)"]
    
    XrefStruct --> Aliases["Build candidate name aliases:<br/>_NAME, NAME, PE-specific aliases"]
    XrefStruct --> ResolveMembers["Resolve struct members<br/>with offsets and types"]
    XrefStruct --> FindGlobals["Find global data instances"]
    XrefStruct --> FindSymbols["Find symbol-based instances"]
    XrefStruct --> FieldRefs["Compute field address refs"]
    XrefStruct --> HLILScan["HLIL member access scan"]
    XrefStruct --> CastScan["HLIL cast detection"]
    XrefStruct --> VarScan["Function variable type scan"]
    XrefStruct --> SigScan["Function signature scan"]
    
    FindGlobals --> GetType["Check if type string<br/>mentions struct name"]
    GetType --> CodeRefsToGlobal["get_code_refs(global_addr)"]
    
    FindSymbols --> CheckSymName["Check if symbol name<br/>mentions struct alias"]
    CheckSymName --> CodeRefsToSymbol["get_code_refs(symbol.address)"]
    
    FieldRefs --> ForEachGlobal["For each global instance"]
    ForEachGlobal --> ForEachMember["For each member"]
    ForEachMember --> FieldAddrRefs["get_code_refs(base + offset)"]
    
    HLILScan --> RegexPatterns["Regex for .member or ->member"]
    CastScan --> CastRegex["Regex for (struct_name*) casts"]
    VarScan --> CheckVarTypes["Check func.vars[*].type"]
    SigScan --> CheckFuncType["Check func.type string"]
    
    CodeRefsToGlobal --> ResultDict["Build comprehensive result:<br/>{members, data_instances,<br/>data_code_references,<br/>field_code_references,<br/>code_references,<br/>functions_with_type,<br/>vars_with_type,<br/>code_references_by_cast}"]
    
    CodeRefsToSymbol --> ResultDict
    FieldAddrRefs --> ResultDict
    RegexPatterns --> ResultDict
    CastRegex --> ResultDict
    CheckVarTypes --> ResultDict
    CheckFuncType --> ResultDict
```

**PE-specific struct alias handling:** The system recognizes common PE header structure name variations:
- COFF_Header → `IMAGE_FILE_HEADER`, `_IMAGE_FILE_HEADER`
- PE64_Optional_Header → `IMAGE_OPTIONAL_HEADER64`, `_IMAGE_OPTIONAL_HEADER64`
- DOS_Header → `IMAGE_DOS_HEADER`, `_IMAGE_DOS_HEADER`

**Sources:** [plugin/core/binary_operations.py:2600-2969]()

### Enum Cross-References

The `get_xrefs_to_enum()` method finds usages by matching enum member values:

```mermaid
graph TB
    XrefEnum["get_xrefs_to_enum(enum_name)"]
    FindEnum["Find EnumerationTypeClass<br/>by name (case-insensitive)"]
    ExtractMembers["Extract members:<br/>{name, value}"]
    BuildPatterns["Build regex patterns<br/>for hex constants"]
    
    XrefEnum --> FindEnum
    FindEnum --> ExtractMembers
    ExtractMembers --> BuildPatterns
    
    BuildPatterns --> ScanHLIL["Scan all HLIL instructions"]
    ScanHLIL --> MatchConst["Match hex constants<br/>against member values"]
    MatchConst --> MapMember["Map value → member name"]
    MapMember --> Result["Add {function, address, text,<br/>member, value}"]
    
    Result --> ReturnResult["{enum, members, usages}"]
```

**Note:** Enums are values, not addressable entities, so there are no traditional "data references" to enums. The analysis relies on matching numeric constants in code.

**Sources:** [plugin/core/binary_operations.py:2484-2598]()

---

## Binary Structure Operations

### Segments and Sections

The class provides methods to query binary layout:

| Method | Returns | Key Fields |
|--------|---------|-----------|
| `get_segments()` | List of segments | `start`, `end`, `name`, `flags`, `readable`, `writable`, `executable` |
| `get_sections()` | List of sections | `name`, `start`, `end`, `size`, `type`, `semantics`, `linked_section`, `alignment` |

**Section enumeration strategy:** The implementation handles multiple Binary Ninja API versions where sections are exposed as either an iterable or a dict-like object:

```python
# Detect container type and iterate appropriately
if hasattr(container, "items"):
    for name, sec in container.items():
        yield sec
else:
    for sec in container:
        yield sec
```

**Sources:** [plugin/core/binary_operations.py:431-471](), [plugin/core/binary_operations.py:473-557]()

### Entry Points

The `get_entry_points()` method identifies binary entry points:

```mermaid
graph LR
    GetEntry["get_entry_points()"]
    Primary["bv.entry_point"]
    CommonSyms["Common startup symbols:<br/>_start, entry, start,<br/>WinMain, mainCRTStartup"]
    
    GetEntry --> Primary
    GetEntry --> CommonSyms
    
    Primary --> Append["Append to results"]
    CommonSyms --> GetSymbol["bv.get_symbol_by_name()"]
    GetSymbol --> Append
    
    Append --> Dedup["Deduplicate by address"]
    Dedup --> Result["List of {address, name}"]
```

**Sources:** [plugin/core/binary_operations.py:2021-2077]()

---

## Function Modification Operations

### Function Renaming

The `rename_function()` method implements multiple fallback strategies:

```mermaid
graph TD
    Rename["rename_function(old_name, new_name)"]
    GetFunc["get_function_by_name_or_address()"]
    Validate["Validate new_name"]
    
    Rename --> GetFunc
    GetFunc --> Validate
    
    Validate --> DirectAssign["Try: func.name = new_name"]
    DirectAssign -->|"success"| VerifyDirect["Verify: func.name == new_name"]
    VerifyDirect -->|"yes"| Success["Return True"]
    VerifyDirect -->|"no"| SymbolBased["Try: define_user_symbol()<br/>with new Symbol()"]
    
    DirectAssign -->|"exception"| SymbolBased
    
    SymbolBased -->|"success"| Success
    SymbolBased -->|"exception"| UpdateMethod["Try: bv.update_function()"]
    
    UpdateMethod -->|"success"| Success
    UpdateMethod -->|"exception"| Failure["Return False"]
```

**Sources:** [plugin/core/binary_operations.py:559-638]()

### Function Creation

The `make_function_at()` method creates functions with platform/architecture support:

```mermaid
graph TB
    MakeFunc["make_function_at(address, architecture)"]
    ParseAddr["Parse address:<br/>hex or decimal"]
    CheckExists["bv.get_function_at(addr)"]
    
    MakeFunc --> ParseAddr
    ParseAddr --> CheckExists
    CheckExists -->|"exists"| ReturnExists["{status: 'exists',<br/>address, name, architecture}"]
    
    CheckExists -->|"not found"| ResolveArch["Resolve architecture/platform"]
    ResolveArch --> DefaultPlatform["Default: bv.platform"]
    ResolveArch --> LookupPlatform["Lookup: Platform[architecture]"]
    
    LookupPlatform -->|"not found"| BuildSuggestions["Build suggestions:<br/>substring match + difflib"]
    BuildSuggestions --> RaiseError["Raise ValueError with suggestions"]
    
    LookupPlatform -->|"found"| CreateFunc["bv.create_user_function(addr, plat)"]
    DefaultPlatform --> CreateFunc
    
    CreateFunc --> FetchInfo["Fetch created function"]
    FetchInfo --> ReturnOK["{status: 'ok',<br/>address, name, platform, architecture}"]
```

**Platform Resolution:** The system maintains a comprehensive catalog of Binary Ninja platforms for suggestion matching when an invalid platform is specified.

**Sources:** [plugin/core/binary_operations.py:810-968]()

---

## Comment Operations

The class provides CRUD operations for comments:

| Method | Purpose | Target |
|--------|---------|--------|
| `set_comment(address, comment)` | Create/update comment | Specific address |
| `set_function_comment(identifier, comment)` | Create/update comment | Function start address |
| `get_comment(address)` | Retrieve comment | Specific address |
| `get_function_comment(identifier)` | Retrieve comment | Function start address |
| `delete_comment(address)` | Delete comment | Specific address |
| `delete_function_comment(identifier)` | Delete comment | Function object |

**Implementation note:** Comments are stored at addresses in Binary Ninja. Function comments use `bv.set_comment_at(func.start, comment)` for consistency, while deletion uses `func.comment = None` to directly modify the function object.

**Sources:** [plugin/core/binary_operations.py:1655-1780]()

---

## Version Compatibility and Error Handling

### API Version Compatibility

The `load_binary()` method demonstrates the pattern used throughout the class for handling Binary Ninja API evolution:

```mermaid
graph TD
    LoadBinary["load_binary(filepath)"]
    
    LoadBinary --> Check1["hasattr(bn, 'open_view')"]
    Check1 -->|"yes"| UseOpenView["Use bn.open_view(filepath)"]
    Check1 -->|"no"| Check2["hasattr(bn.BinaryViewType,<br/>'get_view_of_file')"]
    
    Check2 -->|"yes"| CheckOptions["hasattr(bn.BinaryViewType,<br/>'get_default_options')"]
    CheckOptions -->|"yes"| UseWithOptions["BinaryViewType.get_view_of_file(<br/>filepath, metadata, options)"]
    CheckOptions -->|"no"| UseWithoutOptions["BinaryViewType.get_view_of_file(<br/>filepath, metadata)"]
    
    Check2 -->|"no"| UseLegacy["BinaryViewType.get_view_of_file_with_options(<br/>filepath, metadata).open()"]
    
    UseOpenView --> AutoRegister["Auto-register in _register_view()"]
    UseWithOptions --> AutoRegister
    UseWithoutOptions --> AutoRegister
    UseLegacy --> AutoRegister
    
    AutoRegister --> ReturnView["Return BinaryView"]
```

**Sources:** [plugin/core/binary_operations.py:38-80]()

### Logging Strategy

The implementation uses Binary Ninja's logging system consistently:

| Level | Usage |
|-------|-------|
| `bn.log_info()` | Successful operations, state changes |
| `bn.log_error()` | Operation failures, exceptions |
| `bn.log_debug()` | Detailed processing information (string extraction, type processing) |

**Sources:** Used throughout [plugin/core/binary_operations.py]()

---

## Implementation Patterns

### Safe Attribute Access

The code extensively uses try-except blocks and `hasattr()` checks to safely access attributes that may not exist across Binary Ninja versions:

```python
# Pattern: Safe attribute access with fallback
try:
    value = getattr(obj, 'attr_name', None)
    if value is not None:
        # Use value
except Exception:
    value = None  # Fallback
```

**Sources:** Examples throughout [plugin/core/binary_operations.py:996-1062](), [plugin/core/binary_operations.py:2198-2240]()

### Iterator Safety

When iterating over Binary Ninja collections, the code wraps iterators in `list()` to avoid mutation during iteration:

```python
for func in list(self._current_view.functions):
    # Safe iteration even if functions collection changes
```

**Sources:** [plugin/core/binary_operations.py:2136](), [plugin/core/binary_operations.py:2335]()

### String Normalization

Type and name strings are normalized to handle Binary Ninja's QualifiedName objects:

```python
try:
    name_str = str(name) if name is not None else None
except Exception:
    name_str = None
```

**Sources:** [plugin/core/binary_operations.py:1188-1193]()

---

## Summary

The `BinaryOperations` class serves as the core abstraction layer between HTTP API requests and Binary Ninja's internal API. Key architectural principles:

1. **Weak reference management** enables automatic cleanup of closed binaries
2. **Multi-stage fallback strategies** ensure compatibility across Binary Ninja versions
3. **Comprehensive heuristics** supplement Binary Ninja's type information
4. **Defensive programming** with extensive error handling and attribute checking
5. **Rich result formatting** provides LLM-friendly output with multiple representations

The class encapsulates approximately **3,000 lines** of Binary Ninja API interaction code, exposing a clean interface to the endpoint layer while handling complexity internally.

**Sources:** [plugin/core/binary_operations.py:1-3161]()

---

# Page: UI Integration

# UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/__init__.py](plugin/__init__.py)

</details>



This document describes how the Binary Ninja MCP plugin integrates with Binary Ninja's user interface. The UI integration provides visual feedback about server status, automatically discovers and tracks open binaries, and manages the server lifecycle in response to user actions and Binary Ninja events.

For information about the HTTP server implementation itself, see [MCPServer Implementation](#6.2). For details about how the plugin tracks and manages multiple open binaries at the operations level, see [BinaryOperations](#6.4). For general plugin initialization, see [Plugin Initialization](#6.1).

---

## Status Indicator

The plugin creates a clickable status button in Binary Ninja's status bar that displays the current MCP server state and allows users to start or stop the server with a single click.

### Status Button Components

The status indicator consists of three global UI components defined in [plugin/__init__.py:134-137]():

| Component | Type | Purpose |
|-----------|------|---------|
| `_status_button` | `QPushButton` | Clickable button displaying "🟢 MCP: Running" or "🔴 MCP: Stopped" |
| `_status_container` | `QWidget` | Wrapper widget with margins to control clickable area |
| `_indicator_timer` | `QTimer` | Periodic timer ensuring indicator stays visible and synchronized |

### Status Button Creation Flow

```mermaid
flowchart TD
    Start["_ensure_status_indicator()"]
    CheckExists{"_status_button<br/>exists?"}
    GetContext["Get UIContext.activeContext()"]
    GetMainWindow["Get mainWindow()"]
    GetStatusBar["Get mainWindow.statusBar()"]
    CreateButton["Create QPushButton"]
    SetProperties["Set flat style, cursor,<br/>tooltip, margins"]
    CreateContainer["Create QWidget container<br/>with margins"]
    SetInitialState["Set initial text/style<br/>based on server state"]
    ConnectClick["Connect clicked signal<br/>to _on_click()"]
    InsertWidget["Insert container at<br/>statusBar index 1"]
    End["Status indicator ready"]
    
    Start --> CheckExists
    CheckExists -->|Yes| End
    CheckExists -->|No| GetContext
    GetContext --> GetMainWindow
    GetMainWindow --> GetStatusBar
    GetStatusBar --> CreateButton
    CreateButton --> SetProperties
    SetProperties --> CreateContainer
    CreateContainer --> SetInitialState
    SetInitialState --> ConnectClick
    ConnectClick --> InsertWidget
    InsertWidget --> End
```

**Sources**: [plugin/__init__.py:162-268]()

The button is created with specific styling to match Binary Ninja's UI:
- Flat style with no borders for seamless integration
- Pointing hand cursor to indicate interactivity
- Left margin matching the sidebar icon size (typically 24px) retrieved via `_sidebar_icon_margin_default()` [plugin/__init__.py:140-160]()
- Positioned at status bar index 1 (slightly to the right, not far-right)

### Status Update Mechanism

The `_set_status_indicator(running: bool)` function [plugin/__init__.py:270-289]() updates the button's appearance:

```mermaid
flowchart LR
    Input["running: bool"]
    EnsureExists["_ensure_status_indicator()"]
    CheckButton{"_status_button<br/>exists?"}
    UpdateRunning["Set text: '🟢 MCP: Running'<br/>Update stylesheet"]
    UpdateStopped["Set text: '🔴 MCP: Stopped'<br/>Update stylesheet"]
    Execute["execute_on_main_thread()<br/>to run on UI thread"]
    
    Input --> Execute
    Execute --> EnsureExists
    EnsureExists --> CheckButton
    CheckButton -->|No| Return["Return"]
    CheckButton -->|Yes| RunningCheck{"running?"}
    RunningCheck -->|Yes| UpdateRunning
    RunningCheck -->|No| UpdateStopped
```

**Sources**: [plugin/__init__.py:270-289]()

All UI updates are dispatched to the main thread using `binaryninjaui.execute_on_main_thread()` to ensure thread safety, since the MCP server runs in a separate daemon thread.

### Click Handler Behavior

When the status button is clicked, the `_on_click()` handler [plugin/__init__.py:226-249]() performs the following actions:

| Current State | Action | BinaryView Requirement |
|--------------|--------|----------------------|
| Server Running | Call `plugin.stop_server(None)` | None required |
| Server Stopped | Acquire active BinaryView from UIContext | Must have active BinaryView or show warning |
| Server Stopped | Call `plugin.start_server(bv)` | Pass acquired BinaryView |
| Either | Call `_set_status_indicator()` to update display | None required |

If no BinaryView is active when attempting to start, the handler calls `_show_no_bv_popup()` [plugin/__init__.py:109-131](), which displays a warning message box to the user.

**Sources**: [plugin/__init__.py:226-249](), [plugin/__init__.py:109-131]()

---

## UIContext Notification System

The plugin registers a custom notification handler that receives events from Binary Ninja's UI system, allowing it to respond to file operations and view changes.

### Notification Class Architecture

```mermaid
classDiagram
    class UIContextNotification {
        <<Binary Ninja API>>
    }
    
    class _MCPMaxUINotification {
        +_get_active_bv() BinaryView
        +OnViewChange(*args)
        +OnAfterOpenFile(*args)
        +OnBeforeCloseFile(*args)
        +OnAfterCloseFile(*args)
        +OnContextOpen(*args)
    }
    
    UIContextNotification <|-- _MCPMaxUINotification
    
    note for _MCPMaxUINotification "Registered via:\nUIContext.registerNotification()"
```

**Sources**: [plugin/__init__.py:529-608]()

The `_MCPMaxUINotification` class [plugin/__init__.py:529-608]() extends Binary Ninja's `ui.UIContextNotification` base class and implements several event handlers. The class is instantiated and registered at module load time [plugin/__init__.py:608]().

### Event Handler Responsibilities

```mermaid
flowchart TB
    subgraph "OnViewChange / OnAfterOpenFile"
        GetBV["_get_active_bv()"]
        EnsureIndicator["_ensure_status_indicator()"]
        SetStatus["_set_status_indicator()"]
        StartWatcher["_start_indicator_watcher()"]
        StartMonitor["_start_bv_monitor()"]
        RegisterView["plugin.server.binary_ops.register_view(bv)"]
        TryAutostart["_try_autostart_for_bv(bv)"]
        
        GetBV --> EnsureIndicator
        EnsureIndicator --> SetStatus
        SetStatus --> StartWatcher
        StartWatcher --> StartMonitor
        StartMonitor --> RegisterView
        RegisterView --> TryAutostart
    end
    
    subgraph "OnBeforeCloseFile"
        GetBV2["_get_active_bv()"]
        GetFilename["bv.file.filename"]
        Unregister["plugin.server.binary_ops.unregister_by_filename(fn)"]
        
        GetBV2 --> GetFilename
        GetFilename --> Unregister
    end
    
    subgraph "OnAfterCloseFile"
        Prune["plugin.server.binary_ops.list_open_binaries()<br/>(triggers weakref pruning)"]
    end
    
    subgraph "OnContextOpen"
        EnsureIndicator2["_ensure_status_indicator()"]
        SetStatus2["_set_status_indicator()"]
        StartWatcher2["_start_indicator_watcher()"]
        
        EnsureIndicator2 --> SetStatus2
        SetStatus2 --> StartWatcher2
    end
```

**Sources**: [plugin/__init__.py:541-606]()

### Helper Method: _get_active_bv()

The `_get_active_bv()` method [plugin/__init__.py:530-539]() defensively retrieves the currently active BinaryView:

1. Get the active UIContext via `UIContext.activeContext()`
2. Get the current ViewFrame via `ctx.getCurrentViewFrame()`
3. Get the BinaryView via `vf.getCurrentBinaryView()`
4. Return `None` if any step fails (headless mode, API unavailability, etc.)

This defensive approach ensures the plugin works across different Binary Ninja versions and configurations.

**Sources**: [plugin/__init__.py:530-539]()

---

## Timer-Based Monitoring

The plugin uses two QTimers for periodic background tasks that ensure UI consistency and BinaryView discovery.

### Indicator Watcher Timer

The `_indicator_timer` [plugin/__init__.py:299-332]() is a self-stopping timer that ensures the status indicator becomes visible shortly after plugin load:

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> Running: _start_indicator_watcher()
    Running --> Ticking: QTimer.start()
    Ticking --> CheckIndicator: Every 500ms
    CheckIndicator --> EnsureExists: _ensure_status_indicator()
    EnsureExists --> UpdateStatus: _set_status_indicator()
    UpdateStatus --> CheckExists: _status_button exists?
    CheckExists --> Stopped: Yes - timer.stop()
    CheckExists --> Ticking: No - continue ticking
    Stopped --> [*]
```

**Sources**: [plugin/__init__.py:292-332]()

The timer runs every 500ms and stops itself once `_status_button` is confirmed to exist. This handles cases where the UI context initializes late or becomes available asynchronously.

### BinaryView Monitor Timer

The `_bv_monitor_timer` [plugin/__init__.py:363-522]() continuously discovers and tracks open binaries:

| Property | Value |
|----------|-------|
| Interval | 1000ms (1 second) |
| Function | `_tick()` [plugin/__init__.py:459-504]() |
| Purpose | Sync registry with UI-visible BinaryViews |

### BinaryView Discovery Algorithm

```mermaid
flowchart TD
    Start["_tick() called every 1s"]
    GetOps["Get plugin.server.binary_ops"]
    ListBinaries["ops.list_open_binaries()<br/>(prunes dead weakrefs)"]
    DiscoverBVs["_discover_all_open_bvs(ops)"]
    
    subgraph "_discover_all_open_bvs()"
        GetContexts["Get all UIContext instances"]
        IterateContexts["For each context"]
        GetFrame["Get current ViewFrame"]
        GetBVFromFrame["vf.getCurrentBinaryView()"]
        TryAlternate["Try vf.getBinaryView()"]
        TryFrameList["Try ctx.getViewFrames(), etc."]
        CollectAll["Collect all found BVs"]
        RegisterEach["ops.register_view(bv) for each"]
        ReturnFilenames["Return set of filenames"]
    end
    
    CheckCurrent{"ops.current_view<br/>is None?"}
    AdoptActive["Adopt active BV from UIContext<br/>as current_view"]
    
    Start --> GetOps
    GetOps --> ListBinaries
    ListBinaries --> DiscoverBVs
    DiscoverBVs --> GetContexts
    GetContexts --> IterateContexts
    IterateContexts --> GetFrame
    GetFrame --> GetBVFromFrame
    GetBVFromFrame --> TryAlternate
    TryAlternate --> TryFrameList
    TryFrameList --> CollectAll
    CollectAll --> RegisterEach
    RegisterEach --> ReturnFilenames
    ReturnFilenames --> CheckCurrent
    CheckCurrent -->|Yes| AdoptActive
    CheckCurrent -->|No| End["End tick"]
    AdoptActive --> End
```

**Sources**: [plugin/__init__.py:363-522](), [plugin/__init__.py:377-456](), [plugin/__init__.py:459-504]()

The `_discover_all_open_bvs(ops)` function [plugin/__init__.py:377-456]() uses multiple heuristics to find open BinaryViews:

1. **Multiple UIContext sources**: Tries `UIContext.allContexts()`, falls back to `UIContext.activeContext()`
2. **Multiple frame accessors**: For each context, attempts `getCurrentViewFrame()` and various list accessors (`getViewFrames`, `viewFrames`, `allViewFrames`, `frames`)
3. **Multiple BinaryView getters**: For each frame, tries both `getCurrentBinaryView()` and `getBinaryView()`
4. **Defensive exception handling**: Each accessor is wrapped in try-except to handle API variations across Binary Ninja versions

This comprehensive approach ensures binary discovery works across different Binary Ninja versions and UI states.

### Pruning Strategy

The monitor intentionally **does not** prune binaries based on UI enumeration alone [plugin/__init__.py:477-478](), because:

- UI enumeration may miss open tabs that aren't currently visible
- Explicit close notifications (`OnBeforeCloseFile`) handle intentional closes
- Weakref pruning in `BinaryOperations.list_open_binaries()` handles dangling references

The monitor only adopts a new `current_view` if the current one is `None`, preserving MCP-selected views independent of UI focus [plugin/__init__.py:481-501]().

**Sources**: [plugin/__init__.py:477-478](), [plugin/__init__.py:481-501]()

---

## BinaryView Discovery at Startup

In addition to timer-based monitoring, the plugin attempts immediate BinaryView discovery at load time to handle pre-opened files (e.g., when Binary Ninja launches with a `.bndb` argument).

### Startup Discovery Flow

```mermaid
sequenceDiagram
    participant Module as Module Load
    participant UIContext
    participant ViewFrame
    participant Timers as QTimer Retries
    participant AutoStart as _try_autostart_for_bv()
    
    Module->>UIContext: activeContext()
    UIContext-->>Module: context or None
    Module->>ViewFrame: getCurrentViewFrame()
    ViewFrame-->>Module: viewFrame or None
    Module->>ViewFrame: getCurrentBinaryView()
    ViewFrame-->>Module: bv or None
    
    alt BinaryView found
        Module->>AutoStart: _try_autostart_for_bv(bv)
    end
    
    Module->>Timers: Schedule retries at 200, 500, 1000, 1500, 2000 ms
    
    loop Each retry
        Timers->>UIContext: activeContext()
        Timers->>ViewFrame: getCurrentBinaryView()
        Timers->>AutoStart: _try_autostart_for_bv(bv2)
        Timers->>Module: _schedule_status_init()
    end
```

**Sources**: [plugin/__init__.py:618-651]()

The module performs:
1. **Immediate attempt**: Tries to get active BinaryView synchronously [plugin/__init__.py:619-627]()
2. **Delayed retries**: Schedules 5 retry attempts via QTimer at increasing intervals (200ms, 500ms, 1s, 1.5s, 2s) [plugin/__init__.py:647-648]()
3. **Status initialization**: Each retry also calls `_schedule_status_init()` to ensure the status button appears [plugin/__init__.py:643]()

This multi-attempt strategy accounts for asynchronous UI initialization in different Binary Ninja startup scenarios.

**Sources**: [plugin/__init__.py:618-651]()

---

## Auto-Start Behavior

The plugin automatically starts the MCP server when a BinaryView becomes available, with logic to respect user-initiated stops.

### Auto-Start Decision Logic

```mermaid
flowchart TD
    Trigger["Event trigger:<br/>OnViewChange, OnAfterOpenFile,<br/>startup discovery"]
    GetBV["Get active BinaryView"]
    CallAutostart["_try_autostart_for_bv(bv)"]
    CheckStopped{"_mcp_user_stopped<br/>flag set?"}
    LogSuppressed["Log: autostart suppressed<br/>due to manual stop"]
    CallStart["plugin.start_server(bv)"]
    
    subgraph "start_server(bv)"
        CheckNone{"bv is None?"}
        ShowPopup["_show_no_bv_popup()"]
        CheckRunning{"server.server<br/>exists?"}
        SetCurrent["server.binary_ops.current_view = bv"]
        RegisterView["server.binary_ops.register_view(bv)"]
        ServerStart["server.start()"]
        ClearFlag["_mcp_user_stopped = False"]
        UpdateUI["_set_status_indicator(True)"]
        ShowSuccess["_show_popup('Started')"]
    end
    
    Trigger --> GetBV
    GetBV --> CallAutostart
    CallAutostart --> CheckStopped
    CheckStopped -->|Yes| LogSuppressed
    CheckStopped -->|No| CallStart
    CallStart --> CheckNone
    CheckNone -->|Yes| ShowPopup
    CheckNone -->|No| CheckRunning
    CheckRunning -->|Yes| Return["Return (already running)"]
    CheckRunning -->|No| SetCurrent
    SetCurrent --> RegisterView
    RegisterView --> ServerStart
    ServerStart --> ClearFlag
    ClearFlag --> UpdateUI
    UpdateUI --> ShowSuccess
```

**Sources**: [plugin/__init__.py:83-93](), [plugin/__init__.py:16-56]()

### User Stop Tracking

The global flag `_mcp_user_stopped` [plugin/__init__.py:8]() maintains auto-start suppression state:

| Flag State | Meaning | Set By | Cleared By |
|------------|---------|--------|-----------|
| `False` | Auto-start enabled | Initial state, `start_server()` [plugin/__init__.py:44]() | Default |
| `True` | Auto-start suppressed | `stop_server()` [plugin/__init__.py:65]() | Manual start via menu/button |

When the user explicitly stops the server via the menu command or status button, `stop_server()` sets the flag to `True` [plugin/__init__.py:65](). Auto-start logic checks this flag and logs a debug message if suppressed [plugin/__init__.py:86-89](). The flag is cleared when the user explicitly starts the server again [plugin/__init__.py:44](), re-enabling auto-start for subsequent BinaryView changes.

**Sources**: [plugin/__init__.py:8](), [plugin/__init__.py:44](), [plugin/__init__.py:65](), [plugin/__init__.py:86-89]()

---

## Event-Driven BinaryView Registration

Beyond UI notifications and timers, the plugin registers callbacks with Binary Ninja's BinaryView event system for comprehensive tracking.

### BinaryView Event Callbacks

The plugin registers two event handlers at module load [plugin/__init__.py:694-717]():

```mermaid
flowchart LR
    BVType["BinaryViewType"]
    InitialAnalysis["add_binaryview_initial_analysis_completion_event()"]
    Finalized["add_binaryview_finalized_event()"]
    Handler["_on_bv_initial_analysis(bv)"]
    Register["plugin.server.binary_ops.register_view(bv)"]
    
    BVType --> InitialAnalysis
    BVType --> Finalized
    InitialAnalysis --> Handler
    Finalized --> Handler
    Handler --> Register
```

**Sources**: [plugin/__init__.py:694-717]()

Both event types trigger the same handler `_on_bv_initial_analysis(bv)` [plugin/__init__.py:697-703](), which simply registers the BinaryView:

```python
def _on_bv_initial_analysis(bv):
    try:
        if plugin.server and plugin.server.binary_ops:
            plugin.server.binary_ops.register_view(bv)
    except Exception:
        pass
```

### Event Registration Rationale

| Event Type | Purpose |
|------------|---------|
| `initial_analysis_completion` | Catches BinaryViews that have completed initial analysis |
| `finalized` | Catches newly created/opened views early in their lifecycle |

Registering for both events provides redundant coverage, ensuring the plugin discovers BinaryViews regardless of which event fires first or whether specific events are available in a given Binary Ninja version.

**Sources**: [plugin/__init__.py:694-717]()

---

## Thread Safety Considerations

All UI operations are dispatched to the main thread using `binaryninjaui.execute_on_main_thread()` to ensure thread safety, since the MCP HTTP server runs in a daemon thread.

### Main Thread Dispatch Pattern

```mermaid
flowchart TD
    CallerThread["Any Thread:<br/>Timer, Event Handler, etc."]
    DefineFunc["Define _update() or _create()<br/>containing UI operations"]
    TryExecute["Try:<br/>ui.execute_on_main_thread(func)"]
    CatchFallback["Except:<br/>Call func() directly"]
    MainThread["Main Thread:<br/>Execute UI operations"]
    
    CallerThread --> DefineFunc
    DefineFunc --> TryExecute
    TryExecute --> MainThread
    TryExecute --> CatchFallback
    CatchFallback --> MainThread
```

**Sources**: [plugin/__init__.py:262-265](), [plugin/__init__.py:284-287](), [plugin/__init__.py:327-330]()

Examples of this pattern:
- `_ensure_status_indicator()` [plugin/__init__.py:262-265]()
- `_set_status_indicator()` [plugin/__init__.py:284-287]()
- `_start_indicator_watcher()` [plugin/__init__.py:327-330]()
- `_start_bv_monitor()` [plugin/__init__.py:517-520]()

The try-except fallback handles cases where the UI thread dispatch API is unavailable (e.g., headless mode), falling back to direct execution.

---

## Integration Points Summary

The following table summarizes all UI integration points and their triggering mechanisms:

| Integration Point | Type | Trigger | Purpose |
|------------------|------|---------|---------|
| `_status_button` | QPushButton | Created at startup/on-demand | Visual server status and control |
| `_MCPMaxUINotification` | UIContextNotification | View/file events | Respond to UI state changes |
| `_indicator_timer` | QTimer (500ms) | Started at load | Ensure status indicator exists |
| `_bv_monitor_timer` | QTimer (1000ms) | Started at load | Discover and sync BinaryViews |
| `OnViewChange` | Event handler | View focus changes | Register BV, auto-start server |
| `OnAfterOpenFile` | Event handler | File opened | Register BV, auto-start server |
| `OnBeforeCloseFile` | Event handler | Before file close | Unregister BV by filename |
| `OnAfterCloseFile` | Event handler | After file close | Prune dead weakrefs |
| `OnContextOpen` | Event handler | UI context opens | Ensure status indicator exists |
| `initial_analysis_completion` | BinaryView event | Analysis completes | Register BV |
| `finalized` | BinaryView event | BinaryView finalized | Register BV early |
| Startup discovery | Module load | Plugin loads | Find pre-opened files |
| Status button click | User action | Button clicked | Start/stop server |

**Sources**: [plugin/__init__.py:1-717]()

This multi-layered integration strategy ensures the plugin maintains accurate state across all usage scenarios, from headless automation to interactive UI sessions with multiple open binaries.

---

# Page: Setup and Configuration Tools

# Setup and Configuration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)
- [scripts/setup_claude_desktop.py](scripts/setup_claude_desktop.py)

</details>



This document describes the automated and manual tools for configuring MCP clients to work with Binary Ninja MCP. These tools handle virtual environment creation, Python executable detection, and injection of MCP server entries into client configuration files across multiple platforms.

For details on the Binary Ninja plugin initialization and server startup, see [Plugin Components](#6). For troubleshooting setup issues, see [Troubleshooting](#10).

## Overview

The Binary Ninja MCP system provides two primary setup mechanisms:

1. **Automatic Setup** (`auto_setup.py`) - Runs when the plugin loads, silently configuring detected MCP clients
2. **CLI Installer** (`mcp_client_installer.py`) - Standalone script for manual installation, uninstallation, and configuration management

Both tools share common functionality for Python environment detection, virtual environment creation, and client configuration. They support seven MCP clients across Windows, macOS, and Linux platforms.

**Sources:** [plugin/utils/auto_setup.py:1-183](), [scripts/mcp_client_installer.py:1-234]()

## Setup Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        PluginLoad["Plugin Load<br/>(__init__.py)"]
        CLIInvoke["CLI Invocation<br/>(--install flag)"]
    end
    
    subgraph "Setup Modules"
        AutoSetup["auto_setup.py<br/>install_mcp_clients()"]
        Installer["mcp_client_installer.py<br/>install_mcp_servers()"]
    end
    
    subgraph "Shared Utilities"
        PythonDetect["python_detection.py<br/>get_python_executable()<br/>create_venv_with_system_python()<br/>copy_python_env()"]
    end
    
    subgraph "Configuration Targets"
        ConfigTargets["_targets() / _config_targets()<br/>Platform-specific paths"]
    end
    
    subgraph "Virtual Environment"
        VenvCreate["Create .venv/<br/>Install requirements.txt"]
        VenvPython["Get venv Python path<br/>_venv_python()"]
    end
    
    subgraph "Config Writing"
        ReadConfigs["Read existing configs<br/>(JSON)"]
        InjectEntry["Inject mcpServers entry<br/>binary_ninja_mcp"]
        WriteConfigs["Write updated configs"]
        Sentinel["Write .mcp_auto_setup_done"]
    end
    
    PluginLoad --> AutoSetup
    CLIInvoke --> Installer
    
    AutoSetup --> ConfigTargets
    Installer --> ConfigTargets
    
    AutoSetup --> PythonDetect
    Installer --> PythonDetect
    
    PythonDetect --> VenvCreate
    VenvCreate --> VenvPython
    
    ConfigTargets --> ReadConfigs
    VenvPython --> InjectEntry
    ReadConfigs --> InjectEntry
    InjectEntry --> WriteConfigs
    WriteConfigs --> Sentinel
    
    style AutoSetup fill:#f9f9f9
    style Installer fill:#f9f9f9
    style PythonDetect fill:#f0f0f0
```

**Sources:** [plugin/utils/auto_setup.py:88-183](), [scripts/mcp_client_installer.py:117-194]()

## Configuration Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Setup Tool"
    participant Sentinel as "Sentinel File"
    participant Detect as "Client Detection"
    participant Venv as "Virtual Environment"
    participant Config as "Client Configs"
    
    User->>Tool: Trigger setup
    Tool->>Sentinel: Check .mcp_auto_setup_done
    
    alt Sentinel exists
        Sentinel-->>Tool: exists
        Tool->>Config: Verify install exists
        alt Already installed
            Config-->>Tool: Found binary_ninja_mcp
            Tool-->>User: Skip setup (already done)
        else Not installed
            Config-->>Tool: Not found
            Note over Tool: Continue setup
        end
    end
    
    Tool->>Detect: Get platform targets
    Detect-->>Tool: Config paths per client
    
    Tool->>Venv: ensure_local_venv()
    Venv->>Venv: create_venv_with_system_python()
    Venv-->>Tool: Python executable path
    
    loop For each detected client
        Tool->>Config: Read config file
        Config-->>Tool: Existing JSON
        Tool->>Tool: Inject mcpServers entry
        Tool->>Config: Write updated JSON
        Config-->>Tool: Success
    end
    
    Tool->>Sentinel: Write sentinel file
    Tool-->>User: Setup complete
```

**Sources:** [plugin/utils/auto_setup.py:88-183](), [scripts/mcp_client_installer.py:117-194]()

## Automatic Setup System

The `auto_setup.py` module runs automatically when the Binary Ninja plugin loads. It performs one-time configuration of detected MCP clients.

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `install_mcp_clients()` | [plugin/utils/auto_setup.py:88-183]() | Main entry point; configures all detected clients |
| `_ensure_local_venv()` | [plugin/utils/auto_setup.py:35-49]() | Creates and returns path to `.venv` Python executable |
| `_targets()` | [plugin/utils/auto_setup.py:51-86]() | Returns platform-specific config paths for supported clients |
| `_repo_root()` | [plugin/utils/auto_setup.py:8-10]() | Calculates plugin repository root directory |
| `_sentinel_path()` | [plugin/utils/auto_setup.py:17-18]() | Returns path to `.mcp_auto_setup_done` marker file |

### Sentinel-Based Execution

The auto-setup uses a sentinel file to prevent redundant configuration:

1. Checks for `.mcp_auto_setup_done` at repository root
2. If sentinel exists, verifies at least one client has `binary_ninja_mcp` entry
3. If no installations found despite sentinel, proceeds with setup
4. Creates sentinel only after successful modification of at least one config

**Sources:** [plugin/utils/auto_setup.py:94-114]()

### Configuration Injection

For each detected client, the tool:

1. Reads existing configuration JSON or creates empty dict
2. Ensures `mcpServers` object exists
3. Handles legacy `binary_ninja_mcp_max` key by copying to `binary_ninja_mcp`
4. Injects server configuration with command, args, timeout, and environment
5. Writes JSON back with 2-space indentation

**Sources:** [plugin/utils/auto_setup.py:127-172]()

## CLI Installer

The `mcp_client_installer.py` script provides manual control over MCP client configuration.

### Command-Line Interface

```bash
# Install MCP server entries
python scripts/mcp_client_installer.py --install

# Uninstall MCP server entries
python scripts/mcp_client_installer.py --uninstall

# Print generic config for unsupported clients
python scripts/mcp_client_installer.py --config

# Reduce output verbosity
python scripts/mcp_client_installer.py --install --quiet
```

**Sources:** [scripts/mcp_client_installer.py:196-230]()

### Install vs Uninstall Behavior

**Install Mode:**
- Creates virtual environment if missing
- Reads existing configs or creates new ones
- Preserves existing environment variables
- Injects `binary_ninja_mcp` server entry
- Creates config directories if needed

**Uninstall Mode:**
- Removes `binary_ninja_mcp` entry from configs
- Removes `.mcp_auto_setup_done` sentinel
- Skips configs that don't have the entry
- Preserves other MCP servers in config

**Sources:** [scripts/mcp_client_installer.py:117-194]()

## Supported MCP Clients

The following table shows supported clients and their configuration file locations:

| Client | Windows | macOS | Linux |
|--------|---------|-------|-------|
| **Cline** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| **Roo Code** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\mcp_settings.json` | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings/mcp_settings.json` |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | `~/Library/Application Support/Claude/claude_desktop_config.json` | Not supported |
| **Cursor** | `~\.cursor\mcp.json` | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` |
| **Windsurf** | `~\.codeium\windsurf\mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` |
| **Claude Code** | `~\.claude.json` | `~/.claude.json` | `~/.claude.json` |
| **LM Studio** | `~\.lmstudio\mcp.json` | `~/.lmstudio/mcp.json` | `~/.lmstudio/mcp.json` |

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-114]()

## Configuration Structure

The tools inject the following structure into each client's `mcpServers` object:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": [
        "/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "PYTHONPATH": "/path/to/binary/ninja",
        "BN_ENTERPRISE_SERVER": "...",
        "BN_DISABLE_USER_SETTINGS": "..."
      }
    }
  }
}
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `command` | string | Path to virtual environment Python executable |
| `args` | array | Arguments passed to Python; contains bridge script path |
| `timeout` | integer | MCP server timeout in seconds (1800 = 30 minutes) |
| `disabled` | boolean | Whether server is enabled; always `false` |
| `env` | object | Optional environment variables for Binary Ninja Python API |

**Sources:** [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

## Python Environment Management

```mermaid
graph TB
    subgraph "Environment Detection"
        GetPython["get_python_executable()"]
        CheckBinja["Check if Binary Ninja Python"]
        FindSystem["Find system Python >= 3.10"]
    end
    
    subgraph "Virtual Environment Creation"
        VenvDir[".venv directory<br/>at repo root"]
        CreateVenv["create_venv_with_system_python()"]
        InstallDeps["Install requirements.txt"]
    end
    
    subgraph "Platform-Specific Paths"
        Windows["Windows:<br/>.venv/Scripts/python.exe"]
        Unix["macOS/Linux:<br/>.venv/bin/python3"]
    end
    
    subgraph "Environment Variables"
        CopyEnv["copy_python_env()"]
        PythonPath["PYTHONPATH"]
        BNVars["BN_* variables"]
    end
    
    GetPython --> CheckBinja
    CheckBinja -->|Is Binary Ninja| FindSystem
    CheckBinja -->|Not Binary Ninja| VenvDir
    FindSystem --> CreateVenv
    
    CreateVenv --> VenvDir
    VenvDir --> InstallDeps
    InstallDeps --> Windows
    InstallDeps --> Unix
    
    CopyEnv --> PythonPath
    CopyEnv --> BNVars
    
    Windows --> CopyEnv
    Unix --> CopyEnv
    
    style VenvDir fill:#f9f9f9
    style CreateVenv fill:#f9f9f9
```

**Sources:** [plugin/utils/auto_setup.py:35-49](), [scripts/mcp_client_installer.py:45-54]()

### Virtual Environment Creation

The setup tools create a dedicated virtual environment at `.venv` in the repository root:

1. **Detect Python:** Uses `get_python_executable()` to find system Python >= 3.10
2. **Avoid Binary Ninja Python:** On Windows, always uses real `python.exe`, not `binaryninja.exe`
3. **Create Venv:** Calls `create_venv_with_system_python()`
4. **Install Dependencies:** Installs packages from `bridge/requirements.txt`
5. **Return Path:** Returns platform-specific path to venv Python

**Sources:** [plugin/utils/auto_setup.py:35-49](), [scripts/mcp_client_installer.py:45-54]()

### Environment Variable Propagation

The `copy_python_env()` function extracts Binary Ninja-specific environment variables and includes them in the MCP server configuration:

- `PYTHONPATH` - Binary Ninja Python API location
- `BN_ENTERPRISE_SERVER` - Enterprise server URL
- `BN_DISABLE_USER_SETTINGS` - User settings flag
- Other `BN_*` variables

This ensures the MCP bridge has access to the Binary Ninja Python API even when running in an isolated virtual environment.

**Sources:** [plugin/utils/auto_setup.py:121](), [scripts/mcp_client_installer.py:167-168]()

## Legacy Setup Scripts

### setup_claude_desktop.py

The `setup_claude_desktop.py` script is a legacy, macOS-specific setup tool for Claude Desktop. It remains for backward compatibility but is superseded by the unified auto-setup and CLI installer.

**Key Differences:**
- macOS only (checks `platform.system() == "Darwin"`)
- Claude Desktop specific configuration
- Manual venv creation with fallback strategies
- Does not use shared utilities from `python_detection.py`

**Sources:** [scripts/setup_claude_desktop.py:1-162]()

## Configuration Verification

Both setup tools provide feedback on configuration status:

### Auto-Setup (Silent)
- Runs silently in plugin context
- Returns count of modified configs
- Creates sentinel on success
- Best-effort; skips failures without notification

### CLI Installer (Verbose)
- Prints status for each client
- Shows config file paths
- Warns about custom Python environment variables
- Prints generic config if no clients detected

**Example Output:**
```
Installed Cline MCP server (restart required)
  Config: /home/user/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
Installed Claude Desktop MCP server (restart required)
  Config: /home/user/Library/Application Support/Claude/claude_desktop_config.json
```

**Sources:** [scripts/mcp_client_installer.py:185-192]()

---

# Page: Auto-Setup System

# Auto-Setup System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)

</details>



## Purpose and Scope

This document describes the auto-setup system that automatically configures MCP clients to communicate with the Binary Ninja MCP bridge. The auto-setup system is implemented in [plugin/utils/auto_setup.py]() and handles client detection, virtual environment creation, and configuration file injection across multiple platforms (Windows, macOS, Linux).

For the standalone installer script that provides similar functionality for manual setup, see [MCP Client Installer](#7.2). For details on virtual environment management and Python detection, see [Python Environment Management](#7.3).

## Overview

The auto-setup system runs automatically when the Binary Ninja MCP plugin is loaded. It performs three primary tasks:

1. **Client Detection**: Identifies installed MCP clients by checking platform-specific configuration directories
2. **Virtual Environment Creation**: Creates an isolated Python environment with required dependencies
3. **Configuration Injection**: Adds the `binary_ninja_mcp` server entry to each detected client's configuration file

A sentinel file (`.mcp_auto_setup_done`) prevents redundant execution on subsequent Binary Ninja launches.

**Diagram: Auto-Setup Flow**

```mermaid
flowchart TD
    Start["Plugin Load"] --> CheckSentinel{"Sentinel file exists?"}
    CheckSentinel -->|Yes| VerifyInstall["Check if any client<br/>has binary_ninja_mcp entry"]
    CheckSentinel -->|No| DetectClients
    
    VerifyInstall -->|Found| End["Skip auto-setup"]
    VerifyInstall -->|Not found| DetectClients
    
    DetectClients["_targets()<br/>Get platform-specific paths"] --> CreateVenv["_ensure_local_venv()<br/>Create .venv directory"]
    
    CreateVenv --> LoopClients["For each detected client"]
    
    LoopClients --> CheckConfigDir{"Config directory exists?"}
    CheckConfigDir -->|No| NextClient
    CheckConfigDir -->|Yes| ReadConfig["Read existing config file"]
    
    ReadConfig --> CheckLegacy{"Legacy key exists?"}
    CheckLegacy -->|Yes| CopyLegacy["Copy legacy config<br/>to new key"]
    CheckLegacy -->|No| CreateEntry["Create new server entry"]
    
    CopyLegacy --> MergeEnv["Merge environment variables"]
    CreateEntry --> AddEntry["Add command, args, timeout"]
    MergeEnv --> WriteConfig["Write updated config"]
    AddEntry --> WriteConfig
    
    WriteConfig --> IncrementCount["modified += 1"]
    IncrementCount --> NextClient["Next client"]
    
    NextClient --> MoreClients{"More clients?"}
    MoreClients -->|Yes| CheckConfigDir
    MoreClients -->|No| CheckModified{"modified > 0?"}
    
    CheckModified -->|Yes| WriteSentinel["Write .mcp_auto_setup_done"]
    CheckModified -->|No| End
    WriteSentinel --> End
    
    End["Return modified count"]
```

Sources: [plugin/utils/auto_setup.py:88-182]()

## Entry Point and Orchestration

The `install_mcp_clients()` function at [plugin/utils/auto_setup.py:88-182]() is the primary entry point. It accepts a `quiet` parameter to control logging output and returns the number of successfully modified configuration files.

```python
def install_mcp_clients(quiet: bool = True) -> int
```

The function orchestrates the entire setup process:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Check sentinel | `_sentinel_path()` to avoid redundant runs |
| 2 | Get client paths | `_targets()` returns platform-specific paths |
| 3 | Create venv | `_ensure_local_venv()` creates isolated Python environment |
| 4 | Get bridge path | `_bridge_entrypoint()` points to `bridge/binja_mcp_bridge.py` |
| 5 | Configure clients | Iterate through detected clients and inject config |
| 6 | Write sentinel | Create `.mcp_auto_setup_done` on success |

Sources: [plugin/utils/auto_setup.py:88-182]()

## Client Detection System

### Platform-Specific Client Paths

The `_targets()` function at [plugin/utils/auto_setup.py:51-85]() returns a dictionary mapping client names to their configuration directory and filename. The paths vary by platform:

**Diagram: Client Detection by Platform**

```mermaid
graph TB
    subgraph "_targets() Function"
        Platform["sys.platform check"]
    end
    
    subgraph "Windows (win32)"
        Win_Cline["Cline:<br/>%APPDATA%/Code/User/globalStorage/saoudrizwan.claude-dev/settings<br/>cline_mcp_settings.json"]
        Win_Roo["Roo Code:<br/>%APPDATA%/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings<br/>mcp_settings.json"]
        Win_Claude["Claude:<br/>%APPDATA%/Claude<br/>claude_desktop_config.json"]
        Win_Cursor["Cursor:<br/>~/.cursor<br/>mcp.json"]
        Win_Windsurf["Windsurf:<br/>~/.codeium/windsurf<br/>mcp_config.json"]
        Win_ClaudeCode["Claude Code:<br/>~/.claude.json"]
        Win_LMStudio["LM Studio:<br/>~/.lmstudio<br/>mcp.json"]
    end
    
    subgraph "macOS (darwin)"
        Mac_Cline["Cline:<br/>~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings<br/>cline_mcp_settings.json"]
        Mac_Roo["Roo Code:<br/>~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings<br/>mcp_settings.json"]
        Mac_Claude["Claude:<br/>~/Library/Application Support/Claude<br/>claude_desktop_config.json"]
        Mac_Cursor["Cursor:<br/>~/.cursor<br/>mcp.json"]
        Mac_Windsurf["Windsurf:<br/>~/.codeium/windsurf<br/>mcp_config.json"]
        Mac_ClaudeCode["Claude Code:<br/>~/.claude.json"]
        Mac_LMStudio["LM Studio:<br/>~/.lmstudio<br/>mcp.json"]
    end
    
    subgraph "Linux"
        Linux_Cline["Cline:<br/>~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings<br/>cline_mcp_settings.json"]
        Linux_Roo["Roo Code:<br/>~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings<br/>mcp_settings.json"]
        Linux_Cursor["Cursor:<br/>~/.cursor<br/>mcp.json"]
        Linux_Windsurf["Windsurf:<br/>~/.codeium/windsurf<br/>mcp_config.json"]
        Linux_ClaudeCode["Claude Code:<br/>~/.claude.json"]
        Linux_LMStudio["LM Studio:<br/>~/.lmstudio<br/>mcp.json"]
    end
    
    Platform -->|"sys.platform == 'win32'"| Win_Cline
    Platform -->|"sys.platform == 'darwin'"| Mac_Cline
    Platform -->|"sys.platform == 'linux'"| Linux_Cline
```

Sources: [plugin/utils/auto_setup.py:51-85]()

### Supported Clients by Platform

| Client | Windows | macOS | Linux | Config Filename |
|--------|---------|-------|-------|----------------|
| Cline | ✓ | ✓ | ✓ | `cline_mcp_settings.json` |
| Roo Code | ✓ | ✓ | ✓ | `mcp_settings.json` |
| Claude Desktop | ✓ | ✓ | ✗ | `claude_desktop_config.json` |
| Cursor | ✓ | ✓ | ✓ | `mcp.json` |
| Windsurf | ✓ | ✓ | ✓ | `mcp_config.json` |
| Claude Code | ✓ | ✓ | ✓ | `.claude.json` |
| LM Studio | ✓ | ✓ | ✓ | `mcp.json` |

Sources: [plugin/utils/auto_setup.py:51-85]()

## Virtual Environment Management

### Virtual Environment Creation

The `_ensure_local_venv()` function at [plugin/utils/auto_setup.py:35-48]() creates a local virtual environment in the `.venv` directory at the plugin root. It delegates to `create_venv_with_system_python()` from the Python detection module.

**Diagram: Virtual Environment Setup**

```mermaid
flowchart LR
    EnsureVenv["_ensure_local_venv()"] --> GetVenvDir["_venv_dir()<br/>Returns .venv path"]
    GetVenvDir --> CheckReq["Check for<br/>bridge/requirements.txt"]
    CheckReq --> CreateVenv["create_venv_with_system_python()<br/>(vdir, requirements)"]
    
    CreateVenv --> TryCreate{"Creation<br/>successful?"}
    TryCreate -->|Yes| ReturnVenvPy["Return venv python path"]
    TryCreate -->|No| Fallback["Fallback to<br/>get_python_executable()"]
    
    ReturnVenvPy --> End["Python executable path"]
    Fallback --> End
```

Sources: [plugin/utils/auto_setup.py:35-48]()

### Platform-Specific Python Paths

The `_venv_python()` function at [plugin/utils/auto_setup.py:25-32]() returns the platform-specific path to the virtual environment's Python executable:

| Platform | Path |
|----------|------|
| Windows | `.venv/Scripts/python.exe` |
| macOS/Linux | `.venv/bin/python3` |

**Important**: On Windows, the function returns `python.exe` rather than `binaryninja.exe` to ensure MCP stdio servers work correctly ([plugin/utils/auto_setup.py:28-30]()).

Sources: [plugin/utils/auto_setup.py:25-32]()

## Configuration Injection Process

### MCP Server Entry Structure

For each detected client, the auto-setup system injects a `binary_ninja_mcp` entry into the `mcpServers` section of the client's configuration file. The entry structure is:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": ["/path/to/bridge/binja_mcp_bridge.py"],
      "timeout": 1800,
      "disabled": false,
      "env": {
        // Environment variables copied via copy_python_env()
      }
    }
  }
}
```

Sources: [plugin/utils/auto_setup.py:158-164]()

### Configuration Update Flow

**Diagram: Configuration Injection Logic**

```mermaid
flowchart TD
    Start["For each client in _targets()"] --> CheckDir{"Config directory<br/>exists?"}
    CheckDir -->|No| Skip["Skip this client"]
    CheckDir -->|Yes| CheckFile{"Config file<br/>exists?"}
    
    CheckFile -->|No| EmptyConfig["config = {}"]
    CheckFile -->|Yes| ReadFile["Read and parse<br/>JSON config"]
    
    EmptyConfig --> EnsureServers
    ReadFile --> ParseError{"Parse<br/>successful?"}
    ParseError -->|No| Skip
    ParseError -->|Yes| EnsureServers
    
    EnsureServers["config.setdefault('mcpServers', {})"] --> CheckLegacy{"Legacy key<br/>'binary_ninja_mcp_max'<br/>exists?"}
    
    CheckLegacy -->|Yes| CopyLegacy["Copy legacy config<br/>to 'binary_ninja_mcp'"]
    CheckLegacy -->|No| CheckNew{"'binary_ninja_mcp'<br/>already exists?"}
    
    CopyLegacy --> MergeEnv["Merge environment<br/>variables"]
    CheckNew -->|Yes| WriteFile
    CheckNew -->|No| CreateNew["Create new entry:<br/>command, args, timeout"]
    
    MergeEnv --> WriteFile["Write JSON to file"]
    CreateNew --> WriteFile
    
    WriteFile --> WriteError{"Write<br/>successful?"}
    WriteError -->|Yes| Increment["modified += 1"]
    WriteError -->|No| Skip
    
    Increment --> Next["Next client"]
    Skip --> Next
```

Sources: [plugin/utils/auto_setup.py:127-172]()

### Legacy Configuration Migration

The system checks for a legacy key `binary_ninja_mcp_max` at [plugin/utils/auto_setup.py:144-156](). If found and the new `binary_ninja_mcp` key doesn't exist, the legacy configuration is copied to the new key:

1. Copy the entire legacy configuration dictionary
2. Merge existing environment variables with new ones
3. Create the new `binary_ninja_mcp` entry with merged config
4. **Note**: The legacy key is not removed to maintain backward compatibility

Sources: [plugin/utils/auto_setup.py:144-156]()

## Sentinel File Mechanism

### Preventing Redundant Setup

The sentinel file at `.mcp_auto_setup_done` in the plugin root prevents redundant setup on subsequent Binary Ninja launches. The logic at [plugin/utils/auto_setup.py:94-114]() implements:

1. **Check sentinel existence**: If file exists, verify at least one client has the `binary_ninja_mcp` entry
2. **Verification**: If no client has the entry, ignore the sentinel and proceed with setup
3. **Creation**: Write sentinel only after successfully modifying at least one client configuration

This approach ensures the auto-setup runs when needed even if the sentinel exists but configurations were manually removed.

**Diagram: Sentinel File Logic**

```mermaid
flowchart TD
    CheckSentinel["Check _sentinel_path()<br/>.mcp_auto_setup_done"] --> Exists{"File exists?"}
    
    Exists -->|No| ProceedSetup["Proceed with setup"]
    Exists -->|Yes| VerifyLoop["Loop through all clients"]
    
    VerifyLoop --> ReadClientConfig["Read client config"]
    ReadClientConfig --> HasKey{"Has 'binary_ninja_mcp'<br/>in mcpServers?"}
    
    HasKey -->|Yes| Return0["Return 0<br/>(skip setup)"]
    HasKey -->|No| MoreClients{"More clients<br/>to check?"}
    
    MoreClients -->|Yes| VerifyLoop
    MoreClients -->|No| ProceedSetup
    
    ProceedSetup --> RunSetup["Execute setup process"]
    RunSetup --> CheckModified{"modified > 0?"}
    
    CheckModified -->|Yes| WriteSentinel["Write sentinel file"]
    CheckModified -->|No| End["End without sentinel"]
    
    WriteSentinel --> End
    Return0 --> End
```

Sources: [plugin/utils/auto_setup.py:94-114](), [plugin/utils/auto_setup.py:174-180]()

## Key Helper Functions

### Repository Path Functions

The auto-setup system uses several helper functions to compute paths relative to the plugin root:

| Function | Returns | Implementation |
|----------|---------|----------------|
| `_repo_root()` | Plugin root directory | [plugin/utils/auto_setup.py:8-10]() |
| `_bridge_entrypoint()` | `bridge/binja_mcp_bridge.py` path | [plugin/utils/auto_setup.py:13-14]() |
| `_sentinel_path()` | `.mcp_auto_setup_done` path | [plugin/utils/auto_setup.py:17-18]() |
| `_venv_dir()` | `.venv` directory path | [plugin/utils/auto_setup.py:21-22]() |
| `_venv_python()` | Platform-specific Python executable | [plugin/utils/auto_setup.py:25-32]() |

**Diagram: Path Resolution Chain**

```mermaid
flowchart LR
    AutoSetupPy["plugin/utils/auto_setup.py"] --> RepoRoot["_repo_root()<br/>plugin/../.."]
    
    RepoRoot --> Bridge["_bridge_entrypoint()<br/>repo_root/bridge/binja_mcp_bridge.py"]
    RepoRoot --> Sentinel["_sentinel_path()<br/>repo_root/.mcp_auto_setup_done"]
    RepoRoot --> VenvDir["_venv_dir()<br/>repo_root/.venv"]
    
    VenvDir --> VenvPython["_venv_python()<br/>.venv/bin/python3<br/>or .venv/Scripts/python.exe"]
```

Sources: [plugin/utils/auto_setup.py:8-32]()

## Environment Variable Handling

The auto-setup system calls `copy_python_env(env)` at [plugin/utils/auto_setup.py:121]() to populate environment variables needed for the bridge process. This dictionary is merged into the MCP server entry's `env` field, ensuring the bridge has access to necessary system paths and Binary Ninja environment variables.

The environment merging logic at [plugin/utils/auto_setup.py:149-153]() handles legacy configurations by:
1. Extracting existing `env` from legacy config
2. Updating with new environment variables
3. Storing merged result in the new server entry

Sources: [plugin/utils/auto_setup.py:120-121](), [plugin/utils/auto_setup.py:149-153](), [plugin/utils/auto_setup.py:163]()

## Error Handling

The auto-setup system implements best-effort error handling throughout:

- **JSON parsing errors**: Caught at [plugin/utils/auto_setup.py:138-139](), skips to next client
- **File write errors**: Caught at [plugin/utils/auto_setup.py:170-172](), skips to next client
- **Virtual environment creation**: Falls back to `get_python_executable()` at [plugin/utils/auto_setup.py:47-48]()
- **Sentinel file errors**: Silently ignored at [plugin/utils/auto_setup.py:179-180]()
- **Configuration verification errors**: Caught at [plugin/utils/auto_setup.py:112-114](), proceeds with setup

This approach ensures partial setup success rather than complete failure when some clients cannot be configured.

Sources: [plugin/utils/auto_setup.py:35-48](), [plugin/utils/auto_setup.py:98-114](), [plugin/utils/auto_setup.py:134-172]()

## Integration with Plugin Initialization

The auto-setup system is invoked during plugin initialization. The plugin's `__init__.py` calls `install_mcp_clients()` to ensure MCP clients are configured before the server starts. This automatic execution means users typically do not need to manually configure any MCP clients after installing the Binary Ninja MCP plugin.

For details on how the plugin initialization integrates with auto-setup, see [Plugin Initialization](#6.1).

Sources: [plugin/utils/auto_setup.py:88-182]()

---

# Page: MCP Client Installer

# MCP Client Installer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



The **MCP Client Installer** is a standalone command-line tool that allows users to manually install or uninstall the Binary Ninja MCP server configuration across supported MCP clients. This script is located at [scripts/mcp_client_installer.py]() and provides direct control over client configuration, virtual environment setup, and server registration.

This document covers the manual installer script. For information about the automatic setup process that runs during plugin initialization, see [Auto-Setup System](#7.1). For details on Python environment management utilities, see [Python Environment Management](#7.3). For a complete list of supported clients and their configuration paths, see [Supported MCP Clients](#7.4).

## Purpose and Scope

The installer script serves three primary functions:

1. **Installation**: Injects the `binary_ninja_mcp` server configuration into detected MCP client config files
2. **Uninstallation**: Removes the server configuration and clears the auto-setup sentinel
3. **Configuration Export**: Prints a generic configuration snippet for unsupported clients

Unlike the auto-setup system (see [#7.1](#7.1)), this script is designed for manual execution and provides explicit control over the installation process.

Sources: [scripts/mcp_client_installer.py:1-234]()

## Command-Line Interface

The installer provides a simple CLI with three primary operations:

```bash
# Install MCP server entries for all detected clients
python scripts/mcp_client_installer.py --install

# Remove MCP server entries from all configured clients
python scripts/mcp_client_installer.py --uninstall

# Print generic configuration JSON for manual setup
python scripts/mcp_client_installer.py --config

# Reduce output verbosity
python scripts/mcp_client_installer.py --install --quiet
```

### Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--install` | flag | Install MCP server entries for supported clients |
| `--uninstall` | flag | Remove MCP server entries from supported clients |
| `--config` | flag | Print generic MCP config JSON for unsupported clients |
| `--quiet` | flag | Reduce output noise during operations |

The default behavior (when no flags are provided) is equivalent to `--install`.

Sources: [scripts/mcp_client_installer.py:196-230]()

## Installer Workflow

```mermaid
flowchart TD
    Start["main()"]
    ParseArgs["Parse command-line arguments"]
    CheckConflict{"--install AND --uninstall?"}
    CheckConfig{"--config?"}
    CheckUninstall{"--uninstall?"}
    
    PrintConfig["print_mcp_config()"]
    Uninstall["install_mcp_servers(uninstall=True)"]
    RemoveSentinel["Remove .mcp_auto_setup_done"]
    Install["install_mcp_servers(uninstall=False)"]
    End["End"]
    
    Start --> ParseArgs
    ParseArgs --> CheckConflict
    CheckConflict -->|Yes| ErrorExit["Print error and exit"]
    CheckConflict -->|No| CheckConfig
    CheckConfig -->|Yes| PrintConfig
    PrintConfig --> End
    CheckConfig -->|No| CheckUninstall
    CheckUninstall -->|Yes| Uninstall
    Uninstall --> RemoveSentinel
    RemoveSentinel --> End
    CheckUninstall -->|No| Install
    Install --> End
    
    ErrorExit --> End
```

**Installer Main Flow**

This diagram shows the control flow through the `main()` function at [scripts/mcp_client_installer.py:196-230](). The installer validates arguments, executes the requested operation, and manages the auto-setup sentinel file during uninstallation.

Sources: [scripts/mcp_client_installer.py:196-230]()

## Installation Process

The installation process follows these steps:

```mermaid
flowchart TD
    Start["install_mcp_servers(uninstall=False)"]
    EnsureVenv["ensure_local_venv()"]
    GetTargets["_config_targets()"]
    CheckPlatform{"Platform supported?"}
    
    IterateClients["For each client in targets"]
    CheckDir{"Config directory exists?"}
    ReadConfig["Read existing config or create empty dict"]
    CheckJSON{"Valid JSON?"}
    
    GetServers["Get or create 'mcpServers' dict"]
    PreserveEnv["Preserve existing env overrides"]
    CopyEnv["copy_python_env(env)"]
    
    BuildConfig["Build server config:<br/>- command: venv python<br/>- args: [bridge script]<br/>- timeout: 1800<br/>- disabled: false<br/>- env: if needed"]
    
    InjectConfig["mcp_servers[MCP_SERVER_KEY] = server_cfg"]
    WriteConfig["Write updated JSON to file"]
    PrintSuccess["Print success message"]
    
    NextClient["Next client"]
    CountCheck{"Any clients installed?"}
    PrintGeneric["print_mcp_config()"]
    ReturnCount["Return installed count"]
    
    Start --> EnsureVenv
    EnsureVenv --> GetTargets
    GetTargets --> CheckPlatform
    CheckPlatform -->|No| ReturnCount
    CheckPlatform -->|Yes| IterateClients
    
    IterateClients --> CheckDir
    CheckDir -->|No| NextClient
    CheckDir -->|Yes| ReadConfig
    ReadConfig --> CheckJSON
    CheckJSON -->|No| NextClient
    CheckJSON -->|Yes| GetServers
    
    GetServers --> PreserveEnv
    PreserveEnv --> CopyEnv
    CopyEnv --> BuildConfig
    BuildConfig --> InjectConfig
    InjectConfig --> WriteConfig
    WriteConfig --> PrintSuccess
    PrintSuccess --> NextClient
    
    NextClient --> CountCheck
    CountCheck -->|No| PrintGeneric
    CountCheck -->|Yes| ReturnCount
    PrintGeneric --> ReturnCount
```

**Installation Process Flow**

This diagram traces the `install_mcp_servers()` function at [scripts/mcp_client_installer.py:117-193]() showing how the installer creates the virtual environment, detects clients, and injects configuration.

Sources: [scripts/mcp_client_installer.py:117-193](), [scripts/mcp_client_installer.py:45-54]()

### Virtual Environment Creation

The installer ensures a local virtual environment exists before installing:

```mermaid
flowchart TD
    Start["ensure_local_venv()"]
    GetVenvDir["_venv_dir() -> repo_root/.venv"]
    GetReqPath["Get bridge/requirements.txt path"]
    
    TryCreate["create_venv_with_system_python(vdir, req)"]
    Success{"Creation successful?"}
    
    GetVenvPython["_venv_python() -> platform-specific path"]
    CheckExists{"Python executable exists?"}
    
    ReturnVenv["Return venv python path"]
    Fallback["Return get_python_executable()"]
    
    Start --> GetVenvDir
    GetVenvDir --> GetReqPath
    GetReqPath --> TryCreate
    TryCreate --> Success
    Success -->|Yes| GetVenvPython
    Success -->|No| Fallback
    GetVenvPython --> CheckExists
    CheckExists -->|Yes| ReturnVenv
    CheckExists -->|No| Fallback
```

**Virtual Environment Setup**

The `ensure_local_venv()` function at [scripts/mcp_client_installer.py:45-54]() creates a `.venv` directory at the repository root with dependencies from [bridge/requirements.txt](). The `_venv_python()` function at [scripts/mcp_client_installer.py:34-42]() returns the platform-specific path to the Python executable, using `Scripts\python.exe` on Windows and `bin/python3` on Unix systems.

Sources: [scripts/mcp_client_installer.py:45-54](), [scripts/mcp_client_installer.py:34-42](), [scripts/mcp_client_installer.py:30-32]()

### Server Configuration Structure

The installer injects a configuration entry with the following structure:

| Field | Type | Description | Example Value |
|-------|------|-------------|---------------|
| `command` | string | Path to venv Python executable | `.venv/bin/python3` |
| `args` | array | Arguments to pass to Python | `["bridge/binja_mcp_bridge.py"]` |
| `timeout` | integer | Server startup timeout in seconds | `1800` |
| `disabled` | boolean | Whether the server is disabled | `false` |
| `env` | object | Optional environment variables | `{"PYTHONPATH": "..."}` |

This configuration is stored under the key `binary_ninja_mcp` (defined as `MCP_SERVER_KEY` at [scripts/mcp_client_installer.py:18]()) within each client's `mcpServers` object.

Sources: [scripts/mcp_client_installer.py:170-178](), [scripts/mcp_client_installer.py:18]()

## Uninstallation Process

Uninstallation performs the inverse operation:

```mermaid
flowchart TD
    Start["install_mcp_servers(uninstall=True)"]
    GetTargets["_config_targets()"]
    IterateClients["For each client in targets"]
    
    CheckDir{"Config directory exists?"}
    CheckFile{"Config file exists?"}
    ReadConfig["Read existing config"]
    CheckJSON{"Valid JSON?"}
    
    GetServers["Get 'mcpServers' dict"]
    CheckKey{"MCP_SERVER_KEY exists?"}
    
    DeleteKey["del mcp_servers[MCP_SERVER_KEY]"]
    WriteConfig["Write updated JSON to file"]
    PrintSuccess["Print success message"]
    
    NextClient["Next client"]
    
    RemoveSentinel["Remove .mcp_auto_setup_done from repo root"]
    ReturnCount["Return uninstalled count"]
    
    Start --> GetTargets
    GetTargets --> IterateClients
    IterateClients --> CheckDir
    CheckDir -->|No| NextClient
    CheckDir -->|Yes| CheckFile
    CheckFile -->|No| NextClient
    CheckFile -->|Yes| ReadConfig
    ReadConfig --> CheckJSON
    CheckJSON -->|No| NextClient
    CheckJSON -->|Yes| GetServers
    GetServers --> CheckKey
    CheckKey -->|No| NextClient
    CheckKey -->|Yes| DeleteKey
    DeleteKey --> WriteConfig
    WriteConfig --> PrintSuccess
    PrintSuccess --> NextClient
    NextClient --> RemoveSentinel
    RemoveSentinel --> ReturnCount
```

**Uninstallation Process Flow**

The uninstallation path at [scripts/mcp_client_installer.py:154-159]() removes the `binary_ninja_mcp` key from each client's configuration. After processing all clients, the sentinel file `.mcp_auto_setup_done` is removed at [scripts/mcp_client_installer.py:215-220]() to allow auto-setup to run again if the plugin is reloaded.

Sources: [scripts/mcp_client_installer.py:117-193](), [scripts/mcp_client_installer.py:212-225]()

## Client Detection and Configuration

The installer detects installed MCP clients by checking for the existence of their configuration directories:

```mermaid
graph TD
    Start["_config_targets()"]
    GetHome["os.path.expanduser('~')"]
    CheckPlatform{"sys.platform"}
    
    Windows["Windows: APPDATA based paths"]
    MacOS["macOS: Library/Application Support paths"]
    Linux["Linux: .config based paths"]
    
    BuildDict["Build dict[client_name] = (config_dir, filename)"]
    
    Cline["Cline:<br/>globalStorage/.../settings/cline_mcp_settings.json"]
    RooCode["Roo Code:<br/>globalStorage/.../settings/mcp_settings.json"]
    Claude["Claude:<br/>Claude/claude_desktop_config.json"]
    Cursor["Cursor:<br/>.cursor/mcp.json"]
    Windsurf["Windsurf:<br/>.codeium/windsurf/mcp_config.json"]
    ClaudeCode["Claude Code:<br/>~/.claude.json"]
    LMStudio["LM Studio:<br/>.lmstudio/mcp.json"]
    
    ReturnDict["Return client configuration map"]
    
    Start --> GetHome
    GetHome --> CheckPlatform
    CheckPlatform -->|"win32"| Windows
    CheckPlatform -->|"darwin"| MacOS
    CheckPlatform -->|"linux"| Linux
    
    Windows --> BuildDict
    MacOS --> BuildDict
    Linux --> BuildDict
    
    BuildDict --> Cline
    BuildDict --> RooCode
    BuildDict --> Claude
    BuildDict --> Cursor
    BuildDict --> Windsurf
    BuildDict --> ClaudeCode
    BuildDict --> LMStudio
    
    Cline --> ReturnDict
    RooCode --> ReturnDict
    Claude --> ReturnDict
    Cursor --> ReturnDict
    Windsurf --> ReturnDict
    ClaudeCode --> ReturnDict
    LMStudio --> ReturnDict
```

**Client Detection Logic**

The `_config_targets()` function at [scripts/mcp_client_installer.py:76-114]() returns a dictionary mapping client names to tuples of `(config_dir, config_file)`. The function contains platform-specific path definitions for Windows (lines 82-92), macOS (lines 93-102), and Linux (lines 103-112).

Sources: [scripts/mcp_client_installer.py:76-114]()

### Platform-Specific Configuration Paths

| Client | Windows | macOS | Linux |
|--------|---------|-------|-------|
| **Cline** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings` | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings` |
| **Roo Code** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings` | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` |
| **Claude** | `%APPDATA%\Claude` | `~/Library/Application Support/Claude` | Not supported |
| **Cursor** | `~\.cursor` | `~/.cursor` | `~/.cursor` |
| **Windsurf** | `~\.codeium\windsurf` | `~/.codeium/windsurf` | `~/.codeium/windsurf` |
| **Claude Code** | `~\.claude.json` | `~/.claude.json` | `~/.claude.json` |
| **LM Studio** | `~\.lmstudio` | `~/.lmstudio` | `~/.lmstudio` |

Sources: [scripts/mcp_client_installer.py:82-112]()

## Configuration File Management

The installer carefully manages JSON configuration files to preserve existing settings:

```mermaid
flowchart TD
    Start["Process client config"]
    BuildPath["config_path = os.path.join(config_dir, config_file)"]
    CheckFile{"File exists?"}
    
    CreateEmpty["config = {}"]
    ReadFile["Read file with UTF-8 encoding"]
    CheckEmpty{"File empty?"}
    ParseJSON["json.loads(data)"]
    
    CheckValid{"Valid JSON?"}
    Skip["Skip client (invalid JSON)"]
    
    GetServers["config.setdefault('mcpServers', {})"]
    CheckMode{"Install or uninstall?"}
    
    UninstallPath["Remove MCP_SERVER_KEY if exists"]
    InstallPath["Preserve existing env<br/>Build new config<br/>Inject into mcp_servers"]
    
    MkdirP["os.makedirs(config_dir, exist_ok=True)"]
    WriteJSON["json.dump(config, file, indent=2)"]
    Success["Print success message"]
    
    Start --> BuildPath
    BuildPath --> CheckFile
    CheckFile -->|No| CreateEmpty
    CheckFile -->|Yes| ReadFile
    CreateEmpty --> GetServers
    ReadFile --> CheckEmpty
    CheckEmpty -->|Yes| CreateEmpty
    CheckEmpty -->|No| ParseJSON
    ParseJSON --> CheckValid
    CheckValid -->|No| Skip
    CheckValid -->|Yes| GetServers
    GetServers --> CheckMode
    CheckMode -->|Uninstall| UninstallPath
    CheckMode -->|Install| InstallPath
    UninstallPath --> MkdirP
    InstallPath --> MkdirP
    MkdirP --> WriteJSON
    WriteJSON --> Success
```

**Configuration File Processing**

The configuration management logic at [scripts/mcp_client_installer.py:139-186]() handles missing files, empty files, and invalid JSON gracefully. During installation, the installer preserves existing environment variable overrides from the target configuration (lines 162-164) before building the new server entry.

Sources: [scripts/mcp_client_installer.py:139-186](), [scripts/mcp_client_installer.py:150-152]()

### JSON Structure Example

Before installation:
```json
{
  "mcpServers": {
    "some_other_server": {
      "command": "/path/to/other/server"
    }
  }
}
```

After installation:
```json
{
  "mcpServers": {
    "some_other_server": {
      "command": "/path/to/other/server"
    },
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": [
        "/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "PYTHONPATH": "/custom/path"
      }
    }
  }
}
```

Sources: [scripts/mcp_client_installer.py:170-178]()

## Generic Configuration Export

For unsupported MCP clients, the installer can print a generic configuration snippet:

```mermaid
flowchart TD
    Start["print_mcp_config()"]
    EnsureVenv["ensure_local_venv()"]
    GetBridge["_bridge_entrypoint()"]
    
    BuildConfig["Build mcp_config dict:<br/>- command<br/>- args<br/>- timeout<br/>- disabled"]
    
    InitEnv["env = {}"]
    CopyEnv["copy_python_env(env)"]
    CheckEnv{"env populated?"}
    
    AddEnv["mcp_config['env'] = env"]
    WrapServers["Wrap in {'mcpServers': {MCP_SERVER_KEY: mcp_config}}"]
    PrintJSON["json.dumps(..., indent=2)<br/>Print to stdout"]
    
    Start --> EnsureVenv
    EnsureVenv --> GetBridge
    GetBridge --> BuildConfig
    BuildConfig --> InitEnv
    InitEnv --> CopyEnv
    CopyEnv --> CheckEnv
    CheckEnv -->|Yes| AddEnv
    CheckEnv -->|No| WrapServers
    AddEnv --> WrapServers
    WrapServers --> PrintJSON
```

**Generic Configuration Export Flow**

The `print_mcp_config()` function at [scripts/mcp_client_installer.py:60-73]() generates a configuration snippet that users can manually copy into any MCP client's settings. This is useful for clients not explicitly supported by the installer or for debugging configuration issues.

Sources: [scripts/mcp_client_installer.py:60-73]()

## Python Environment Detection

The installer uses utilities from the `python_detection` module to find a suitable Python executable:

```mermaid
graph TD
    Start["Python Detection"]
    
    ImportUtils["Import from utils.python_detection:<br/>- get_python_executable()<br/>- create_venv_with_system_python()<br/>- copy_python_env()"]
    
    TryRelative["Try relative import (module execution)"]
    CatchImport{"ImportError?"}
    FallbackDirect["Add plugin to sys.path<br/>Import directly (script execution)"]
    
    GetExecutable["get_python_executable():<br/>Find system Python 3.8+"]
    CreateVenv["create_venv_with_system_python():<br/>Create venv and install requirements"]
    CopyEnv["copy_python_env():<br/>Copy PYTHONPATH and other vars"]
    
    VenvPython["_venv_python():<br/>Platform-specific venv path"]
    
    Start --> ImportUtils
    ImportUtils --> TryRelative
    TryRelative --> CatchImport
    CatchImport -->|Yes| FallbackDirect
    CatchImport -->|No| GetExecutable
    FallbackDirect --> GetExecutable
    
    GetExecutable --> CreateVenv
    CreateVenv --> VenvPython
    CreateVenv --> CopyEnv
```

**Python Detection and Environment Setup**

The installer imports Python detection utilities at [scripts/mcp_client_installer.py:8-14]() with a fallback mechanism that supports both module execution and direct script execution. On Windows, the installer specifically avoids using `binaryninja.exe` as the Python interpreter (see note at [scripts/mcp_client_installer.py:37-39]()) because it's an embedded interpreter launcher that doesn't behave correctly for stdio-based MCP servers.

Sources: [scripts/mcp_client_installer.py:8-14](), [scripts/mcp_client_installer.py:34-42]()

## Key File and Directory References

| Symbol | Type | Description | Line Reference |
|--------|------|-------------|----------------|
| `MCP_SERVER_KEY` | constant | Configuration key: `"binary_ninja_mcp"` | [scripts/mcp_client_installer.py:18]() |
| `_repo_root()` | function | Returns parent directory of `scripts/` | [scripts/mcp_client_installer.py:21-23]() |
| `_bridge_entrypoint()` | function | Returns path to `bridge/binja_mcp_bridge.py` | [scripts/mcp_client_installer.py:26-27]() |
| `_venv_dir()` | function | Returns `.venv` directory path | [scripts/mcp_client_installer.py:30-31]() |
| `_venv_python()` | function | Platform-specific venv Python executable | [scripts/mcp_client_installer.py:34-42]() |
| `ensure_local_venv()` | function | Creates venv with requirements | [scripts/mcp_client_installer.py:45-54]() |
| `_config_targets()` | function | Platform-specific client config paths | [scripts/mcp_client_installer.py:76-114]() |
| `install_mcp_servers()` | function | Main install/uninstall logic | [scripts/mcp_client_installer.py:117-193]() |
| `print_mcp_config()` | function | Export generic configuration | [scripts/mcp_client_installer.py:60-73]() |
| `main()` | function | CLI entry point | [scripts/mcp_client_installer.py:196-233]() |

Sources: [scripts/mcp_client_installer.py:18-233]()

## Error Handling and Edge Cases

The installer handles several edge cases:

1. **Missing Configuration Directories**: Skips clients whose config directories don't exist (not installed)
2. **Invalid JSON**: Skips clients with corrupted configuration files
3. **Empty Configuration Files**: Treats as empty dict and initializes `mcpServers` key
4. **Platform Detection**: Returns empty dict for unsupported platforms
5. **Virtual Environment Failure**: Falls back to `get_python_executable()` if venv creation fails
6. **Preserved Environment Variables**: Maintains existing `env` overrides when updating configuration
7. **Sentinel File Removal**: Handles `FileNotFoundError` gracefully during uninstallation

Sources: [scripts/mcp_client_installer.py:134-149](), [scripts/mcp_client_installer.py:162-164](), [scripts/mcp_client_installer.py:216-224]()

## Usage Examples

### Example 1: Install for All Detected Clients

```bash
$ python scripts/mcp_client_installer.py --install

Installed Cline MCP server (restart required)
  Config: /Users/user/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
  
Installed Claude MCP server (restart required)
  Config: /Users/user/Library/Application Support/Claude/claude_desktop_config.json
  
Installed Cursor MCP server (restart required)
  Config: /Users/user/.cursor/mcp.json
```

### Example 2: Uninstall and Reset

```bash
$ python scripts/mcp_client_installer.py --uninstall

Uninstalled Cline MCP server (restart required)
  Config: /Users/user/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
  
Removed auto-setup marker: /path/to/plugin/.mcp_auto_setup_done
```

### Example 3: Export Configuration for Manual Setup

```bash
$ python scripts/mcp_client_installer.py --config

{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": [
        "/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

### Example 4: Quiet Installation

```bash
$ python scripts/mcp_client_installer.py --install --quiet
# Minimal output, only errors shown
```

Sources: [scripts/mcp_client_installer.py:196-230]()

## Integration with Auto-Setup

The installer script is separate from but complementary to the auto-setup system:

| Feature | Auto-Setup ([#7.1](#7.1)) | Manual Installer (This Page) |
|---------|---------------|----------------------|
| **Trigger** | Automatic on plugin load | Manual CLI execution |
| **Sentinel File** | Creates `.mcp_auto_setup_done` | Removes sentinel on uninstall |
| **Virtual Environment** | Shared `.venv` directory | Same `.venv` directory |
| **Client Detection** | Same detection logic | Same detection logic |
| **Use Case** | First-time setup | Manual control, troubleshooting |

The installer removes the `.mcp_auto_setup_done` sentinel during uninstallation at [scripts/mcp_client_installer.py:215-220](), allowing the auto-setup system to run again if needed.

Sources: [scripts/mcp_client_installer.py:212-225]()

---

# Page: Python Environment Management

# Python Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [plugin/utils/python_detection.py](plugin/utils/python_detection.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



This page documents the Python environment management subsystem, which handles Python interpreter detection, virtual environment creation, and environment variable management for the Binary Ninja MCP bridge. This subsystem solves a critical challenge: Binary Ninja runs with its own embedded Python interpreter that cannot execute MCP stdio servers properly, so the system must detect and use a standard system Python interpreter instead.

For information about how this environment is used during installation, see [Auto-Setup System](#7.1) and [MCP Client Installer](#7.2).

---

## Overview and Purpose

The Python environment management subsystem consists of three primary components:

| Component | File | Purpose |
|-----------|------|---------|
| Python Detection | `plugin/utils/python_detection.py` | Locates suitable Python interpreters on the system |
| Virtual Environment Management | `plugin/utils/python_detection.py` | Creates and validates `.venv` for bridge execution |
| Integration Layer | `plugin/utils/auto_setup.py`, `scripts/mcp_client_installer.py` | Integrates detection/venv creation with setup processes |

The core challenge this subsystem addresses is that Binary Ninja's embedded Python interpreter (`binaryninja.exe` on Windows, or the embedded interpreter on macOS/Linux) cannot properly handle stdio communication required by MCP servers. The system must:

1. Detect a standard system Python interpreter
2. Create an isolated virtual environment
3. Install bridge dependencies (`fastmcp`, etc.)
4. Pass environment variables that affect Python imports
5. Provide the correct interpreter path to MCP client configurations

**Sources:** [plugin/utils/python_detection.py:1-209](), [plugin/utils/auto_setup.py:1-183](), [scripts/mcp_client_installer.py:1-234]()

---

## Python Interpreter Detection

### Detection Strategy

The `get_python_executable` function implements a priority-based detection strategy:

```mermaid
flowchart TD
    Start["get_python_executable()"]
    CheckVenv["Check VIRTUAL_ENV<br/>environment variable"]
    VenvExists{"Virtual env<br/>exists?"}
    CheckPlatform{"Platform is<br/>macOS/Linux?"}
    CheckBNPython{"Is current Python<br/>Binary Ninja's?"}
    TrySystemPython["Try system Python paths:<br/>- /opt/homebrew/bin/python3<br/>- /usr/local/bin/python3<br/>- /usr/bin/python3"]
    SystemFound{"System Python<br/>found?"}
    InferFromPath["Infer from sys.path<br/>zip/embedded layout"]
    InferFound{"Candidate<br/>found?"}
    FallbackSysExec["Return sys.executable"]
    ReturnVenv["Return venv Python"]
    ReturnSystem["Return system Python"]
    ReturnInferred["Return inferred Python"]
    
    Start --> CheckVenv
    CheckVenv --> VenvExists
    VenvExists -->|Yes| ReturnVenv
    VenvExists -->|No| CheckPlatform
    CheckPlatform -->|Yes| CheckBNPython
    CheckPlatform -->|No| InferFromPath
    CheckBNPython -->|Yes| TrySystemPython
    CheckBNPython -->|No| InferFromPath
    TrySystemPython --> SystemFound
    SystemFound -->|Yes| ReturnSystem
    SystemFound -->|No| InferFromPath
    InferFromPath --> InferFound
    InferFound -->|Yes| ReturnInferred
    InferFound -->|No| FallbackSysExec
```

**Detection Priority (get_python_executable)**

1. **Active Virtual Environment** - If `VIRTUAL_ENV` is set, use `$VIRTUAL_ENV/bin/python3` (Unix) or `%VIRTUAL_ENV%\Scripts\python.exe` (Windows) [plugin/utils/python_detection.py:58-65]()

2. **System Python (macOS/Linux only)** - When running from Binary Ninja's embedded Python, try system Python candidates from `get_system_python_candidates()` [plugin/utils/python_detection.py:68-73]()

3. **Inferred from sys.path** - Search `sys.path` for `.zip` files indicating embedded layout and infer Python location [plugin/utils/python_detection.py:76-88]()

4. **Fallback** - Return `sys.executable` as last resort [plugin/utils/python_detection.py:91]()

**Sources:** [plugin/utils/python_detection.py:45-92]()

---

### Platform-Specific Python Candidates

The `get_system_python_candidates` function returns platform-specific paths:

| Platform | Candidates (in priority order) |
|----------|-------------------------------|
| **Windows** | `py`, `python.exe`, `python3.exe` |
| **macOS** | `/opt/homebrew/bin/python3`, `/usr/local/bin/python3`, `/usr/bin/python3` |
| **Linux** | `/usr/bin/python3`, `/usr/local/bin/python3` |

On Windows, `py` is the Python Launcher, which automatically selects the latest Python 3 installation.

**Sources:** [plugin/utils/python_detection.py:12-30]()

---

### Binary Ninja Python Detection

The function `is_binary_ninja_python` identifies whether a Python path belongs to Binary Ninja's embedded interpreter:

```python
def is_binary_ninja_python(python_path: str) -> bool:
    return "Binary Ninja" in python_path or "binaryninja" in python_path.lower()
```

This check prevents using Binary Ninja's embedded Python for MCP servers, which would fail on Windows due to `binaryninja.exe` being a launcher rather than a true Python interpreter.

**Sources:** [plugin/utils/python_detection.py:33-42]()

---

## Virtual Environment Management

### Creation Process

The `create_venv_with_system_python` function manages virtual environment creation with recreation logic to avoid Binary Ninja Python contamination:

```mermaid
flowchart TD
    Start["create_venv_with_system_python(venv_dir, requirements_file)"]
    DeterminePath["Determine expected venv Python path:<br/>Windows: Scripts/python.exe<br/>Unix: bin/python3"]
    CheckExists{"venv Python<br/>exists?"}
    CheckPlatform1{"Platform is<br/>Windows?"}
    CheckBNLauncher{"binaryninja.exe<br/>exists in venv?"}
    SetRecreateTrue1["should_recreate = True"]
    CheckPlatformUnix{"Platform is<br/>macOS/Linux?"}
    CheckBNPython2{"Existing venv uses<br/>Binary Ninja Python?"}
    SetRecreateTrue2["should_recreate = True"]
    ShouldRecreate{"should_recreate<br/>is True?"}
    TrySystemPython["Try system Python to create venv:<br/>Windows: py -3 -m venv<br/>Unix: system python -m venv"]
    SystemSuccess{"Creation<br/>succeeded?"}
    FallbackVenvBuilder["Use venv.EnvBuilder(with_pip=True)"]
    InstallReqs{"requirements_file<br/>provided?"}
    PipInstall["Run: venv_python -m pip install -r requirements_file"]
    ReturnPath["Return venv_python path"]
    SkipRecreate["Skip recreation"]
    
    Start --> DeterminePath
    DeterminePath --> CheckExists
    CheckExists -->|No| SetRecreateTrue1
    CheckExists -->|Yes| CheckPlatform1
    CheckPlatform1 -->|Yes| CheckBNLauncher
    CheckPlatform1 -->|No| CheckPlatformUnix
    CheckBNLauncher -->|Yes| SetRecreateTrue1
    CheckBNLauncher -->|No| ShouldRecreate
    CheckPlatformUnix -->|Yes| CheckBNPython2
    CheckPlatformUnix -->|No| ShouldRecreate
    CheckBNPython2 -->|Yes| SetRecreateTrue2
    CheckBNPython2 -->|No| ShouldRecreate
    SetRecreateTrue1 --> ShouldRecreate
    SetRecreateTrue2 --> ShouldRecreate
    ShouldRecreate -->|Yes| TrySystemPython
    ShouldRecreate -->|No| SkipRecreate
    TrySystemPython --> SystemSuccess
    SystemSuccess -->|No| FallbackVenvBuilder
    SystemSuccess -->|Yes| InstallReqs
    FallbackVenvBuilder --> InstallReqs
    InstallReqs -->|Yes| PipInstall
    InstallReqs -->|No| ReturnPath
    PipInstall --> ReturnPath
    SkipRecreate --> ReturnPath
```

### Recreation Triggers

The function recreates the virtual environment when:

1. **Missing Python Executable** - The expected Python path doesn't exist [plugin/utils/python_detection.py:114]()

2. **Binary Ninja Launcher (Windows)** - `binaryninja.exe` exists in `Scripts/` directory, indicating contamination [plugin/utils/python_detection.py:117-120]()

3. **Binary Ninja Python (macOS/Linux)** - The existing venv's Python is Binary Ninja's embedded interpreter, detected by running `python -c "import sys; print(sys.executable)"` and checking output [plugin/utils/python_detection.py:123-132]()

**Sources:** [plugin/utils/python_detection.py:94-179]()

---

### Virtual Environment Creation Methods

The system attempts multiple methods to create a clean virtual environment:

#### Method 1: System Python Subprocess (Preferred)

**Windows:**
```bash
py -3 -m venv <venv_dir>
```

**macOS/Linux:**
```bash
<system_python> -m venv <venv_dir>
```

Tries each candidate from `get_system_python_candidates()` until one succeeds [plugin/utils/python_detection.py:139-162]().

#### Method 2: venv.EnvBuilder (Fallback)

If subprocess methods fail, uses Python's built-in `venv.EnvBuilder`:

```python
builder = venv.EnvBuilder(with_pip=True, upgrade=False)
builder.create(venv_dir)
```

This fallback may use Binary Ninja's Python but ensures a venv exists [plugin/utils/python_detection.py:165-167]().

#### Dependency Installation

After creation, if `requirements_file` is provided and exists, dependencies are installed:

```bash
<venv_python> -m pip install -r <requirements_file>
```

Errors are suppressed to allow best-effort installation [plugin/utils/python_detection.py:169-177]().

**Sources:** [plugin/utils/python_detection.py:134-178]()

---

## Environment Variable Management

### Python Environment Variables

The `copy_python_env` function copies Python-related environment variables that affect module imports and interpreter behavior. These variables must be propagated to MCP server subprocesses to maintain consistent Python behavior.

**Copied Variables:**

| Variable | Purpose |
|----------|---------|
| `PYTHONHOME` | Root directory of Python installation |
| `PYTHONPATH` | Additional module search paths |
| `PYTHONSAFEPATH` | Disables automatic addition of cwd to sys.path |
| `PYTHONPLATLIBDIR` | Platform-specific library directory name |
| `PYTHONPYCACHEPREFIX` | Alternative bytecode cache location |
| `PYTHONNOUSERSITE` | Disables user site-packages directory |
| `PYTHONUSERBASE` | Base directory for user site-packages |

```mermaid
flowchart LR
    EnvVars["Environment Variables:<br/>PYTHONHOME<br/>PYTHONPATH<br/>PYTHONSAFEPATH<br/>..."]
    CopyFunc["copy_python_env(env)"]
    OutDict["env dictionary"]
    MCPConfig["MCP Server Config:<br/>{<br/>  command: python,<br/>  args: [bridge.py],<br/>  env: {...}<br/>}"]
    
    EnvVars --> CopyFunc
    CopyFunc --> OutDict
    OutDict --> MCPConfig
```

The function returns `True` if any variables were copied, allowing callers to warn users about custom Python environments [plugin/utils/python_detection.py:182-208]().

**Sources:** [plugin/utils/python_detection.py:182-208]()

---

## Integration with Setup Systems

### Auto-Setup Integration

The `auto_setup.py` module uses Python detection utilities to configure MCP clients automatically:

```mermaid
graph TB
    AutoSetup["install_mcp_clients()"]
    EnsureVenv["_ensure_local_venv()"]
    CreateVenv["create_venv_with_system_python(_venv_dir(), requirements.txt)"]
    GetPythonExec["get_python_executable() fallback"]
    VenvPython["_venv_python() path"]
    CopyEnv["copy_python_env(env)"]
    WriteConfigs["Write MCP client configs"]
    
    AutoSetup --> EnsureVenv
    EnsureVenv --> CreateVenv
    CreateVenv -->|Success| VenvPython
    CreateVenv -->|Failure| GetPythonExec
    GetPythonExec --> VenvPython
    VenvPython --> CopyEnv
    CopyEnv --> WriteConfigs
```

**Key Functions:**

- **`_ensure_local_venv()`** - Creates `.venv` at repository root and returns Python path, falling back to `get_python_executable()` on failure [plugin/utils/auto_setup.py:35-48]()

- **`_venv_python()`** - Returns platform-specific path to venv Python: `Scripts/python.exe` (Windows) or `bin/python3` (Unix) [plugin/utils/auto_setup.py:25-32]()

- **`_venv_dir()`** - Returns `.venv` directory path at repository root [plugin/utils/auto_setup.py:21-22]()

**Sources:** [plugin/utils/auto_setup.py:21-48]()

---

### Standalone Installer Integration

The `mcp_client_installer.py` script provides the same functionality for manual installations:

```mermaid
graph TB
    InstallerMain["main()"]
    EnsureVenv["ensure_local_venv()"]
    CreateVenv["create_venv_with_system_python(_venv_dir(), requirements.txt)"]
    GetPythonExec["get_python_executable() fallback"]
    VenvPython["_venv_python() path"]
    CopyEnv["copy_python_env(env)"]
    InstallMCP["install_mcp_servers(env=env)"]
    WriteConfigs["Write MCP client configs"]
    
    InstallerMain --> EnsureVenv
    EnsureVenv --> CreateVenv
    CreateVenv -->|Success| VenvPython
    CreateVenv -->|Failure| GetPythonExec
    GetPythonExec --> VenvPython
    VenvPython --> CopyEnv
    CopyEnv --> InstallMCP
    InstallMCP --> WriteConfigs
```

**Key Functions:**

- **`ensure_local_venv()`** - Identical to auto_setup's `_ensure_local_venv()` [scripts/mcp_client_installer.py:45-54]()

- **`_venv_python()`** - Returns platform-specific venv Python path, with explicit comment about avoiding `binaryninja.exe` on Windows [scripts/mcp_client_installer.py:34-42]()

**Sources:** [scripts/mcp_client_installer.py:45-54](), [scripts/mcp_client_installer.py:34-42]()

---

## Platform-Specific Behavior

### Windows Specifics

**Python Detection:**
- Uses `py` launcher as first candidate, which selects latest Python 3 [plugin/utils/python_detection.py:19]()
- Falls back to `python.exe` and `python3.exe`

**Virtual Environment:**
- Python located at `Scripts\python.exe` [plugin/utils/python_detection.py:109]()
- Checks for `binaryninja.exe` contamination in `Scripts\` [plugin/utils/python_detection.py:118-120]()
- Uses `py -3 -m venv` for creation [plugin/utils/python_detection.py:142-147]()

**Critical Note:** `binaryninja.exe` is a launcher, not a true Python interpreter. It cannot handle stdio properly, causing MCP servers to fail. The system always prefers `python.exe` from system or venv [plugin/utils/auto_setup.py:28-29](), [scripts/mcp_client_installer.py:38-39]().

---

### macOS Specifics

**Python Detection:**
- Checks Homebrew paths first: `/opt/homebrew/bin/python3` [plugin/utils/python_detection.py:22]()
- Then `/usr/local/bin/python3` [plugin/utils/python_detection.py:23]()
- Finally system path: `/usr/bin/python3` [plugin/utils/python_detection.py:24]()

**Virtual Environment:**
- Python located at `bin/python3` [plugin/utils/python_detection.py:111]()
- Validates existing venv by executing it and checking `sys.executable` output [plugin/utils/python_detection.py:123-132]()
- Uses `python -m venv` with system Python [plugin/utils/python_detection.py:154-160]()

---

### Linux Specifics

**Python Detection:**
- Primary candidate: `/usr/bin/python3` [plugin/utils/python_detection.py:28]()
- Secondary: `/usr/local/bin/python3` [plugin/utils/python_detection.py:29]()

**Virtual Environment:**
- Python located at `bin/python3` [plugin/utils/python_detection.py:111]()
- Same validation and creation process as macOS [plugin/utils/python_detection.py:123-132](), [plugin/utils/python_detection.py:154-160]()

**Sources:** [plugin/utils/python_detection.py:12-30](), [plugin/utils/python_detection.py:108-132](), [plugin/utils/python_detection.py:139-162]()

---

## Configuration Output Format

The Python environment management system produces configuration entries for MCP clients in the following format:

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": ["/path/to/bridge/binja_mcp_bridge.py"],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "PYTHONPATH": "/custom/path",
        "PYTHONHOME": "/custom/home"
      }
    }
  }
}
```

**Field Descriptions:**

| Field | Source | Purpose |
|-------|--------|---------|
| `command` | `ensure_local_venv()` / `_venv_python()` | Path to venv Python interpreter |
| `args[0]` | `_bridge_entrypoint()` | Path to MCP bridge script |
| `timeout` | Hardcoded | Server startup timeout (1800 seconds) |
| `env` | `copy_python_env()` | Python environment variables (optional) |

The `env` field is only included if Python environment variables are present in the current environment [plugin/utils/auto_setup.py:120-164](), [scripts/mcp_client_installer.py:166-178]().

**Sources:** [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

---

# Page: Supported MCP Clients

# Supported MCP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



This page documents the seven MCP clients officially supported by Binary Ninja MCP, including their configuration file locations, platform availability, and client-specific details. For information about the automated setup process, see [Auto-Setup System](#7.1). For manual installation procedures, see [MCP Client Installer](#7.2).

## Client Support Overview

Binary Ninja MCP supports automatic configuration for seven MCP clients across Windows, macOS, and Linux platforms. The system identifies clients through their standard configuration file locations and injects the `binary_ninja_mcp` server entry automatically.

### Supported Clients Matrix

| Client        | Windows | macOS | Linux | Configuration File           |
|---------------|---------|-------|-------|------------------------------|
| Cline         | ✓       | ✓     | ✓     | `cline_mcp_settings.json`    |
| Roo Code      | ✓       | ✓     | ✓     | `mcp_settings.json`          |
| Claude Desktop| ✓       | ✓     | ✗     | `claude_desktop_config.json` |
| Cursor        | ✓       | ✓     | ✓     | `mcp.json`                   |
| Windsurf      | ✓       | ✓     | ✓     | `mcp_config.json`            |
| Claude Code   | ✓       | ✓     | ✓     | `.claude.json`               |
| LM Studio     | ✓       | ✓     | ✓     | `mcp.json`                   |

**Note:** Claude Desktop is not supported on Linux as the application is not available on that platform.

**Sources:** [README.md:36-46](), [plugin/utils/auto_setup.py:51-86]()

## Configuration File Location Resolution

The auto-setup system uses platform-specific logic to locate client configuration files. Each platform has different standard locations for application data storage.

### Configuration Path Resolution Flow

```mermaid
graph TB
    subgraph "_targets() / _config_targets()"
        Platform["sys.platform<br/>(win32/darwin/linux)"]
        Home["os.path.expanduser('~')"]
        AppData["APPDATA env var<br/>(Windows only)"]
    end
    
    subgraph "Path Construction"
        BaseDir["Base Directory<br/>(platform-specific)"]
        ConfigDir["Config Directory"]
        ConfigFile["Configuration File"]
    end
    
    subgraph "Client Identification"
        ClineID["Cline:<br/>saoudrizwan.claude-dev"]
        RooID["Roo Code:<br/>rooveterinaryinc.roo-cline"]
        ClaudeID["Claude:<br/>Claude/"]
        CursorID["Cursor:<br/>.cursor/"]
        WindsurfID["Windsurf:<br/>.codeium/windsurf"]
        ClaudeCodeID["Claude Code:<br/>.claude.json"]
        LMStudioID["LM Studio:<br/>.lmstudio/"]
    end
    
    Platform --> BaseDir
    Home --> BaseDir
    AppData --> BaseDir
    
    BaseDir --> ConfigDir
    ConfigDir --> ConfigFile
    
    ClineID --> ConfigDir
    RooID --> ConfigDir
    ClaudeID --> ConfigDir
    CursorID --> ConfigDir
    WindsurfID --> ConfigDir
    ClaudeCodeID --> ConfigFile
    LMStudioID --> ConfigDir
```

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-115]()

## Platform-Specific Configuration Paths

### Windows Configuration Paths

On Windows, the system uses the `APPDATA` environment variable for VS Code-based clients and the user home directory for others.

| Client        | Configuration Directory                                                                          | File Name                    |
|---------------|--------------------------------------------------------------------------------------------------|------------------------------|
| Cline         | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings`                              | `cline_mcp_settings.json`    |
| Roo Code      | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings`                         | `mcp_settings.json`          |
| Claude Desktop| `%APPDATA%\Claude`                                                                               | `claude_desktop_config.json` |
| Cursor        | `~\.cursor`                                                                                      | `mcp.json`                   |
| Windsurf      | `~\.codeium\windsurf`                                                                            | `mcp_config.json`            |
| Claude Code   | `~`                                                                                              | `.claude.json`               |
| LM Studio     | `~\.lmstudio`                                                                                    | `mcp.json`                   |

**Implementation:** [plugin/utils/auto_setup.py:53-63](), [scripts/mcp_client_installer.py:82-92]()

### macOS Configuration Paths

On macOS, configuration files are stored in `~/Library/Application Support` for GUI applications and dot directories in the home folder for others.

| Client        | Configuration Directory                                                                          | File Name                    |
|---------------|--------------------------------------------------------------------------------------------------|------------------------------|
| Cline         | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings`          | `cline_mcp_settings.json`    |
| Roo Code      | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings`     | `mcp_settings.json`          |
| Claude Desktop| `~/Library/Application Support/Claude`                                                           | `claude_desktop_config.json` |
| Cursor        | `~/.cursor`                                                                                      | `mcp.json`                   |
| Windsurf      | `~/.codeium/windsurf`                                                                            | `mcp_config.json`            |
| Claude Code   | `~`                                                                                              | `.claude.json`               |
| LM Studio     | `~/.lmstudio`                                                                                    | `mcp.json`                   |

**Implementation:** [plugin/utils/auto_setup.py:64-73](), [scripts/mcp_client_installer.py:93-102]()

### Linux Configuration Paths

On Linux, configuration files follow XDG standards with VS Code configurations in `~/.config` and other clients using dot directories.

| Client        | Configuration Directory                                                                          | File Name                    |
|---------------|--------------------------------------------------------------------------------------------------|------------------------------|
| Cline         | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings`                              | `cline_mcp_settings.json`    |
| Roo Code      | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings`                         | `mcp_settings.json`          |
| Cursor        | `~/.cursor`                                                                                      | `mcp.json`                   |
| Windsurf      | `~/.codeium/windsurf`                                                                            | `mcp_config.json`            |
| Claude Code   | `~`                                                                                              | `.claude.json`               |
| LM Studio     | `~/.lmstudio`                                                                                    | `mcp.json`                   |

**Note:** Claude Desktop is intentionally excluded as it is not available on Linux.

**Implementation:** [plugin/utils/auto_setup.py:74-83](), [scripts/mcp_client_installer.py:103-112]()

## Configuration File Structure

All supported clients use JSON configuration files with a common structure. The auto-setup system injects a server entry under the `mcpServers` key.

### Standard MCP Server Entry

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": [
        "/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

**Key Fields:**
- `command`: Path to Python interpreter in the plugin's virtual environment
- `args`: Array containing the path to `binja_mcp_bridge.py`
- `timeout`: Maximum server lifetime in seconds (1800 = 30 minutes)
- `disabled`: Boolean flag to enable/disable the server

**Sources:** [plugin/utils/auto_setup.py:158-164](), [scripts/mcp_client_installer.py:170-178]()

### Configuration Entry Management

```mermaid
graph LR
    subgraph "Configuration File Operations"
        ReadConfig["Read config file<br/>json.loads()"]
        CheckKey["Check for<br/>mcpServers key"]
        CheckServer["Check for<br/>binary_ninja_mcp"]
        CreateEntry["Create server entry"]
        PreserveEnv["Preserve existing<br/>env overrides"]
        WriteConfig["Write config file<br/>json.dump()"]
    end
    
    subgraph "Server Entry Structure"
        Command["command:<br/>_venv_python()"]
        Args["args:<br/>[binja_mcp_bridge.py]"]
        Timeout["timeout: 1800"]
        Disabled["disabled: false"]
        Env["env:<br/>(optional)"]
    end
    
    ReadConfig --> CheckKey
    CheckKey --> CheckServer
    CheckServer --> PreserveEnv
    PreserveEnv --> CreateEntry
    
    CreateEntry --> Command
    CreateEntry --> Args
    CreateEntry --> Timeout
    CreateEntry --> Disabled
    CreateEntry --> Env
    
    Command --> WriteConfig
    Args --> WriteConfig
    Timeout --> WriteConfig
    Disabled --> WriteConfig
    Env --> WriteConfig
```

**Sources:** [plugin/utils/auto_setup.py:127-172](), [scripts/mcp_client_installer.py:130-188]()

## Client-Specific Details

### VS Code-Based Clients (Cline, Roo Code)

Cline and Roo Code are VS Code extensions that store their configuration in VS Code's global storage directory under extension-specific subdirectories.

**Identifiers:**
- Cline: `saoudrizwan.claude-dev`
- Roo Code: `rooveterinaryinc.roo-cline`

**Configuration Files:**
- Cline: `cline_mcp_settings.json`
- Roo Code: `mcp_settings.json`

**Sources:** [plugin/utils/auto_setup.py:56-57,66-67,76-77]()

### Claude Desktop

Claude Desktop is an Electron-based standalone application available on Windows and macOS. It uses a simple directory structure directly under the application support folder.

**Configuration File:** `claude_desktop_config.json`

**Platform Limitations:** Not available on Linux

**Sources:** [plugin/utils/auto_setup.py:58,68](), [README.md:78]()

### Cursor

Cursor stores its configuration in a `.cursor` directory in the user's home directory, using a generic `mcp.json` filename.

**Configuration Directory:** `~/.cursor`

**Configuration File:** `mcp.json`

**Sources:** [plugin/utils/auto_setup.py:59,69,79]()

### Windsurf

Windsurf uses the Codeium directory structure for configuration storage, placing its MCP configuration in a dedicated subdirectory.

**Configuration Directory:** `~/.codeium/windsurf`

**Configuration File:** `mcp_config.json`

**Sources:** [plugin/utils/auto_setup.py:60,70,80]()

### Claude Code

Claude Code stores its configuration as a hidden file directly in the user's home directory.

**Configuration File:** `~/.claude.json`

**Note:** Unlike other clients, this client places the configuration file directly in the home directory rather than a subdirectory.

**Sources:** [plugin/utils/auto_setup.py:61,71,81]()

### LM Studio

LM Studio uses a dedicated `.lmstudio` directory in the user's home directory with a generic `mcp.json` configuration file.

**Configuration Directory:** `~/.lmstudio`

**Configuration File:** `mcp.json`

**Sources:** [plugin/utils/auto_setup.py:62,72,82]()

## Server Key Identifier

All clients are configured with a consistent server key for identification and management purposes.

**Server Key:** `binary_ninja_mcp`

This key is defined in [scripts/mcp_client_installer.py:18]() as `MCP_SERVER_KEY` and used throughout the auto-setup and installer systems to ensure consistent naming across all client configurations.

**Legacy Key:** The system also checks for a legacy key `binary_ninja_mcp_max` and automatically migrates it to the new key while preserving any custom environment variables. See [plugin/utils/auto_setup.py:144-156]() for migration logic.

**Sources:** [scripts/mcp_client_installer.py:18](), [plugin/utils/auto_setup.py:95]()

## Configuration Detection and Validation

The auto-setup system includes logic to detect existing configurations and avoid redundant modifications.

### Sentinel File Mechanism

After successful configuration, the system creates a sentinel file to prevent repeated auto-setup on every Binary Ninja startup.

**Sentinel File:** `.mcp_auto_setup_done`

**Location:** Plugin root directory

**Behavior:** The `install_mcp_clients()` function checks for this sentinel file and skips setup if it exists and at least one client already has the `binary_ninja_mcp` server entry configured.

**Sources:** [plugin/utils/auto_setup.py:94-114]()

### Configuration File Handling

The system handles various configuration file states:

| State                  | Behavior                                           |
|------------------------|----------------------------------------------------|
| File does not exist    | Creates new file with minimal structure            |
| File is empty          | Treats as empty object, adds structure             |
| File has invalid JSON  | Skips modification (installer only)                |
| Key already exists     | Updates entry, preserves existing `env` overrides  |
| Directory missing      | Skips client (directory must exist to be detected) |

**Sources:** [plugin/utils/auto_setup.py:131-139](), [scripts/mcp_client_installer.py:139-150]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/chal](example/chal)
- [example/chal.c](example/chal.c)

</details>



This page demonstrates practical applications of Binary Ninja MCP through concrete examples and workflows. It shows how the system handles common reverse engineering tasks like CTF challenge analysis and malware inspection, illustrating the flow from natural language prompts to MCP tool invocations to Binary Ninja operations.

For details about the available MCP tools and their parameters, see [MCP Bridge Reference](#4). For information about the underlying HTTP API, see [HTTP API Reference](#5).

---

## Overview of Example Workflows

Binary Ninja MCP enables LLM-assisted reverse engineering by translating high-level natural language requests into sequences of Binary Ninja operations. The system supports several common workflows:

| Workflow Type | Primary Tools Used | Key Operations |
|--------------|-------------------|----------------|
| CTF Challenge Analysis | `decompile_function`, `rename_function`, `rename_multi_variables`, `set_comment` | Function analysis, variable renaming, code annotation |
| Malware Analysis | `get_entry_points`, `decompile_function`, `get_xrefs_to`, `list_strings`, `list_imports` | Entry point identification, control flow analysis, IOC extraction |
| Type System Refinement | `define_types`, `declare_c_type`, `get_type_info`, `set_function_prototype` | Structure definition, type propagation |
| Cross-Reference Investigation | `get_xrefs_to`, `get_xrefs_to_type`, `get_xrefs_to_field`, `search_functions_by_name` | Usage analysis, dependency mapping |

**Sources:** [README.md:98-123]()

---

## CTF Challenge Analysis

### Example Scenario: Flag Validation Challenge

The repository includes a sample CTF challenge binary at [example/chal]() compiled from [example/chal.c](). This challenge validates flag input by applying XOR operations and bit rotations, then comparing against a hardcoded expected array.

**CTF Challenge Analysis Flow**

```mermaid
graph TB
    Prompt["User Prompt:<br/>Solve this CTF challenge"]
    
    subgraph "MCP Bridge Layer"
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tool1["decompile_function"]
        Tool2["rename_function"]
        Tool3["rename_multi_variables"]
        Tool4["set_comment"]
        Tool5["list_all_strings"]
    end
    
    subgraph "HTTP Server Layer"
        Server["MCPServer<br/>localhost:9009"]
        EP1["/decompile"]
        EP2["/renameFunction"]
        EP3["/renameVariables"]
        EP4["/comment"]
        EP5["/allStrings"]
    end
    
    subgraph "Binary Ninja Operations"
        Ops["BinaryOperations"]
        BV["current_view<br/>BinaryView"]
        Func["Function.hlil"]
        Rename["Function.name"]
        Vars["Function.vars"]
        Comments["Function.set_comment_at"]
    end
    
    Prompt --> Bridge
    Bridge --> Tool1 & Tool2 & Tool3 & Tool4 & Tool5
    
    Tool1 --> EP1
    Tool2 --> EP2
    Tool3 --> EP3
    Tool4 --> EP4
    Tool5 --> EP5
    
    EP1 & EP2 & EP3 & EP4 & EP5 --> Server
    Server --> Ops
    
    Ops --> BV
    Ops --> Func
    Ops --> Rename
    Ops --> Vars
    Ops --> Comments
```

**Sources:** [README.md:16-18](), [example/chal.c:1-53](), [bridge/binja_mcp_bridge.py:1-50]()

### Example Prompt for CTF Analysis

The following prompt demonstrates a comprehensive approach to CTF challenge solving:

```
You're the best CTF player in the world. Please solve this reversing CTF 
challenge in the <folder_name> folder using Binary Ninja. Rename ALL the 
function and the variables during your analyzation process (except for main 
function) so I can better read the code. Write a python solve script if you 
need. Also, if you need to create struct or anything, please go ahead. 
Reverse the code like a human reverser so that I can read the decompiled 
code that analyzed by you.
```

This prompt triggers the following tool sequence:

1. **`get_entry_points`** → Identify the `main` function at `0x100003ca0` (example address)
2. **`decompile_function(name="main")`** → Retrieve HLIL representation via `/decompile` endpoint
3. **`list_all_strings`** → Extract strings like "Enter flag:", "FLAG{", "Nope", "Correct!" 
4. **`get_data_decl`** → Examine the `EXPECTED` constant array at specific addresses
5. **`rename_function`** → Rename helper functions (e.g., `sub_100003bc0` → `rol8`)
6. **`rename_multi_variables`** → Batch rename local variables for clarity
7. **`set_comment`** → Annotate XOR operations and validation logic
8. **`define_types`** → Create structures if complex data types are involved

**Sources:** [README.md:100-104](), [example/chal.c:5-8](), [example/chal.c:12-17]()

### CTF Challenge Code Structure

The sample challenge demonstrates several patterns that the MCP system helps analyze:

| Code Element | Location | Analysis Tool |
|-------------|----------|---------------|
| Rotation function `rol8` | [example/chal.c:5-8]() | `decompile_function`, `rename_function` |
| Expected validation array | [example/chal.c:12-17]() | `get_data_decl`, `hexdump_data` |
| Main validation loop | [example/chal.c:39-44]() | `decompile_function`, `get_il` |
| String format checks | [example/chal.c:32]() | `list_all_strings`, `search_functions_by_name` |

**Sources:** [example/chal.c:1-53]()

---

## Malware Analysis Workflow

### Malware Analysis Strategy

When analyzing unknown or potentially malicious binaries, a systematic approach using Binary Ninja MCP follows this pattern:

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Bridge as "binja_mcp_bridge.py"
    participant Server as "MCPServer:9009"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    LLM->>Bridge: "Analyze unknown binary"
    
    Bridge->>Server: get_entry_points()
    Server->>BinOps: get_function_by_name("start")
    BinOps->>BN: bv.entry_function
    BN-->>BinOps: Function object
    BinOps-->>Server: Entry point address
    Server-->>Bridge: {"address": "0x100003ca0"}
    
    Bridge->>Server: decompile_function("start")
    Server->>BinOps: get_function_hlil()
    BinOps->>BN: function.hlil.root
    BN-->>BinOps: HLIL tree
    BinOps-->>Server: Decompiled code
    Server-->>Bridge: HLIL text
    
    Bridge->>Server: get_xrefs_to("0x100003ca0")
    Server->>BinOps: get_code_refs_to(addr)
    BinOps->>BN: bv.get_code_refs(addr)
    BN-->>BinOps: Reference list
    BinOps-->>Server: Cross-references
    Server-->>Bridge: Caller functions
    
    Bridge->>Server: list_imports()
    Server->>BinOps: get_imports()
    BinOps->>BN: bv.get_symbols()
    BN-->>BinOps: Import symbols
    BinOps-->>Server: Import list
    Server-->>Bridge: {"imports": ["socket", "connect", ...]}
    
    Bridge->>Server: set_comment(addr, "Suspicious network call")
    Server->>BinOps: set_comment_at(addr, text)
    BinOps->>BN: function.set_comment_at()
    BN-->>BinOps: Success
    BinOps-->>Server: Comment set
    Server-->>Bridge: {"success": true}
```

**Sources:** [README.md:106-123](), [plugin/binary_operations.py:100-200]()

### Example Prompt for Malware Analysis

The following comprehensive prompt guides systematic malware analysis:

```
Your task is to analyze an unknown file which is currently open in Binary Ninja. 
You can use the existing MCP server called "binary_ninja_mcp" to interact with 
the Binary Ninja instance and retrieve information, using the tools made 
available by this server. In general use the following strategy:

- Start from the entry point of the code
- If this function call others, make sure to follow through the calls and 
  analyze these functions as well to understand their context
- If more details are necessary, disassemble or decompile the function and 
  add comments with your findings
- Inspect the decompilation and add comments with your findings to important 
  areas of code
- Add a comment to each function with a brief summary of what it does
- Rename variables and function parameters to more sensible names
- Change the variable and argument types if necessary (especially pointer 
  and array types)
- Change function names to be more descriptive, using vibe_ as prefix.
- NEVER convert number bases yourself. Use the convert_number MCP tool if needed!
- When you finish your analysis, report how long the analysis took
- At the end, create a report with your findings.
- Based only on these findings, make an assessment on whether the file is 
  malicious or not.
```

This prompt systematically invokes tools in the following order:

1. **Entry Point Discovery:** `get_entry_points()` → Identifies starting functions
2. **Control Flow Analysis:** `decompile_function()` → Retrieves high-level code
3. **Import Analysis:** `list_imports()` → Identifies external dependencies
4. **String Analysis:** `list_all_strings()` → Extracts embedded strings/IOCs
5. **Cross-Reference Tracing:** `get_xrefs_to()` → Maps function call relationships
6. **Annotation:** `set_comment()`, `set_function_comment()` → Documents findings
7. **Refactoring:** `rename_function()`, `rename_multi_variables()` → Improves readability
8. **Type Refinement:** `set_function_prototype()`, `retype_variable()` → Corrects types

**Sources:** [README.md:108-123]()

---

## Common LLM Prompts and Tool Mappings

### Prompt Pattern Categories

Different reverse engineering tasks map to specific MCP tool combinations:

**Decompilation and Code Review**

```mermaid
graph LR
    P1["Get decompiled code<br/>for function X"]
    P2["Show me the IL<br/>representation"]
    P3["What does this<br/>function do?"]
    
    T1["decompile_function"]
    T2["get_il"]
    T3["get_assembly_function"]
    
    P1 --> T1
    P2 --> T2
    P3 --> T1
    P3 --> T2
    
    T1 --> E1["/decompile"]
    T2 --> E2["/getIL"]
    T3 --> E3["/assembly"]
    
    E1 --> O1["BinaryOperations.<br/>get_function_hlil"]
    E2 --> O2["BinaryOperations.<br/>get_function_il"]
    E3 --> O3["BinaryOperations.<br/>get_assembly"]
```

**Variable and Function Renaming**

```mermaid
graph LR
    P1["Rename variables<br/>to meaningful names"]
    P2["Rename function<br/>to describe purpose"]
    
    T1["rename_multi_variables"]
    T2["rename_function"]
    
    P1 --> T1
    P2 --> T2
    
    T1 --> E1["/renameVariables"]
    T2 --> E2["/renameFunction"]
    
    E1 --> O1["Function.vars<br/>Variable.name"]
    E2 --> O2["Function.name"]
```

**Type System Operations**

```mermaid
graph LR
    P1["Define this struct"]
    P2["What are the members<br/>of struct X?"]
    P3["Apply type to<br/>this variable"]
    
    T1["define_types"]
    T2["get_type_info"]
    T3["set_local_variable_type"]
    
    P1 --> T1
    P2 --> T2
    P3 --> T3
    
    T1 --> E1["/defineTypes"]
    T2 --> E2["/getTypeInfo"]
    T3 --> E3["/setVariableType"]
    
    E1 --> O1["bv.user_type_container.<br/>add_type_from_string"]
    E2 --> O2["bv.types.get"]
    E3 --> O3["Variable.type"]
```

**Sources:** [README.md:98-180](), [bridge/binja_mcp_bridge.py:1-50]()

### Tool Invocation Patterns by Task

| Task Type | Primary Tools | Expected Sequence |
|-----------|--------------|-------------------|
| **Initial Triage** | `get_entry_points`, `list_imports`, `list_exports`, `list_all_strings` | Entry → Imports → Strings |
| **Function Analysis** | `decompile_function`, `get_il`, `get_assembly_function` | Decompile → IL (if needed) → Assembly (if needed) |
| **Code Navigation** | `search_functions_by_name`, `get_xrefs_to`, `function_at` | Search → Get refs → Analyze callers |
| **Refactoring** | `rename_function`, `rename_multi_variables`, `set_function_prototype` | Rename → Retype → Document |
| **Data Inspection** | `hexdump_address`, `get_data_decl`, `list_data_items` | Dump → Interpret → Document |
| **Cross-Reference Analysis** | `get_xrefs_to_type`, `get_xrefs_to_field`, `get_xrefs_to_struct` | Find type uses → Analyze contexts |

**Sources:** [README.md:129-180]()

---

## Advanced Usage Patterns

### Multi-Binary Analysis

When analyzing related binaries (e.g., different versions of malware), the workflow uses binary management tools:

```mermaid
graph TD
    subgraph "Binary Selection"
        List["list_binaries()"]
        Select["select_binary(id)"]
    end
    
    subgraph "Comparative Analysis"
        Func1["decompile_function<br/>(binary 1)"]
        Func2["decompile_function<br/>(binary 2)"]
        Diff["LLM compares<br/>decompilations"]
    end
    
    subgraph "BinaryOperations State"
        Views["open_views<br/>Dict[str, BinaryView]"]
        Current["current_view<br/>Active BinaryView"]
    end
    
    List --> Views
    Select --> Current
    Current --> Func1
    Select --> Current
    Current --> Func2
    Func1 --> Diff
    Func2 --> Diff
```

**Example prompt:**
```
I have two versions of this binary open. Compare the main function in both 
to identify what changed between versions.
```

This invokes: `list_binaries()` → `select_binary("binary1.exe")` → `decompile_function("main")` → `select_binary("binary2.exe")` → `decompile_function("main")` → LLM comparison

**Sources:** [plugin/binary_operations.py:50-100](), [README.md:158-159]()

### Type-Driven Analysis

Complex data structures benefit from type system operations:

```mermaid
sequenceDiagram
    participant LLM
    participant define_types
    participant get_type_info
    participant get_xrefs_to_struct
    participant retype_variable
    
    LLM->>define_types: "struct packet { uint32_t magic; ... }"
    define_types-->>LLM: Type defined
    
    LLM->>get_type_info: "packet"
    get_type_info-->>LLM: {"members": [...], "size": 32}
    
    LLM->>get_xrefs_to_struct: "packet"
    get_xrefs_to_struct-->>LLM: Found 5 uses
    
    loop For each use
        LLM->>retype_variable: Apply "packet*" type
        retype_variable-->>LLM: Variable retyped
    end
```

**Example prompt:**
```
I see a buffer at 0x100008000. Define a struct for the network packet format 
I describe, then apply it to all places that use this buffer.
```

**Sources:** [README.md:132-137](), [README.md:149-154]()

---

## YouTube Demo Walkthrough

The repository includes a demonstration video showing the complete CTF challenge solving workflow. The video demonstrates:

1. Opening the `example/chal` binary in Binary Ninja
2. Starting the MCP server via the status button
3. Using an LLM client (Cline) to send the CTF analysis prompt
4. Observing the automatic tool invocations: `decompile_function`, `rename_function`, `rename_multi_variables`
5. Reviewing the improved decompilation with renamed variables
6. Generating a Python solve script based on the reversed algorithm
7. Executing the solve script to recover the flag

**Video link:** [YouTube Demo](https://www.youtube.com/watch?v=0ffMHH39L_M)

**Sources:** [README.md:16-18]()

---

## Tool Usage Best Practices

### Batch Operations for Efficiency

When renaming multiple variables, use `rename_multi_variables` instead of multiple `rename_single_variable` calls:

**Inefficient approach:**
```
rename_single_variable("main", "var_1", "input_buffer")
rename_single_variable("main", "var_2", "key")
rename_single_variable("main", "var_3", "result")
```

**Efficient approach using mapping:**
```
rename_multi_variables(function="main", mapping={
    "var_1": "input_buffer",
    "var_2": "key", 
    "var_3": "result"
})
```

The batch operation uses the `/renameVariables` endpoint which processes all renames in a single transaction, respecting dependency ordering.

**Sources:** [README.md:173-174](), [README.md:204-210]()

### Hexdump Length Parameter

When inspecting data, use `length=-1` to read the exact defined size:

```
hexdump_data("EXPECTED", length=-1)  # Reads exactly 32 bytes for the array
```

This prevents over-reading or under-reading when the data symbol has a defined size in Binary Ninja.

**Sources:** [README.md:147-148](), [README.md:188-189]()

### IL Level Selection

Choose the appropriate IL level for your analysis:

| IL Level | Use Case | Tool Parameter |
|----------|----------|----------------|
| HLIL | High-level code review, algorithm understanding | `get_il(view="hlil")` |
| MLIL | Type analysis, SSA form needed | `get_il(view="mlil", ssa=True)` |
| LLIL | Low-level operations, register tracking | `get_il(view="llil", ssa=True)` |

**Sources:** [README.md:132]()

---

# Page: CTF Challenge Analysis

# CTF Challenge Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/chal](example/chal)
- [example/chal.c](example/chal.c)

</details>



This document demonstrates how to use Binary Ninja MCP to analyze and solve Capture The Flag (CTF) reverse engineering challenges with LLM assistance. The page walks through a complete workflow using an example challenge, highlighting which MCP tools are most useful at each stage and how to structure your interaction with the LLM for effective analysis.

For information about malware analysis workflows, see [Malware Analysis Workflow](#8.2). For general prompting strategies, see [Common LLM Prompts](#8.3).

## Purpose and Scope

This page covers the practical application of Binary Ninja MCP's 64 tools to CTF challenge analysis, including:

- Identifying challenge structure and constraints
- Using decompilation and IL tools to understand program logic
- Leveraging cross-reference analysis to trace data flow
- Renaming functions and variables for clarity
- Extracting constants and understanding transformations
- Writing and testing solution scripts

The example uses a simple flag-checking challenge to demonstrate the workflow, but the techniques apply to more complex challenges.

**Sources:** [README.md:15-18](), [README.md:100-104]()

## Challenge Overview

The example CTF challenge is located in the `example` directory. The challenge implements a flag verification program that:

1. Accepts a 32-character input starting with `FLAG{` and ending with `}`
2. Applies a cryptographic transformation to each character
3. Compares the result against a hardcoded `EXPECTED` array
4. Returns "Correct!" if the transformed input matches the expected values

```mermaid
graph TB
    Input["User Input<br/>(32 chars)"]
    Validation["Length & Format Check<br/>strncmp, strcspn"]
    Transform["Transform Loop<br/>XOR + rol8"]
    Compare["memcmp vs EXPECTED"]
    Success["puts('Correct!')"]
    Fail["puts('Nope')"]
    
    Input --> Validation
    Validation -->|"n==32 && FLAG{...}"| Transform
    Validation -->|"Invalid"| Fail
    Transform --> Compare
    Compare -->|"Match"| Success
    Compare -->|"No Match"| Fail
```

The transformation function in [example/chal.c:5-8]() performs a rotate-left operation on 8-bit values, and the main loop in [example/chal.c:39-44]() applies XOR with `0x5A + i` followed by rotation.

**Sources:** [example/chal.c:1-54](), [README.md:15-18]()

## CTF Analysis Workflow with MCP Tools

The following diagram maps the typical CTF analysis workflow to specific MCP tools available through Binary Ninja MCP:

```mermaid
graph TD
    Start["Load Binary in<br/>Binary Ninja"]
    FindEntry["Identify Entry Point<br/>get_entry_points"]
    Decompile["Decompile Main<br/>decompile_function"]
    UnderstandLogic["Analyze Program Logic<br/>get_il, get_assembly_function"]
    FindData["Locate Constants<br/>hexdump_address, get_data_decl"]
    Rename["Rename Functions/Vars<br/>rename_function, rename_multi_variables"]
    TraceXrefs["Trace Data Usage<br/>get_xrefs_to"]
    AnnotateTypes["Set Types & Comments<br/>set_function_prototype, set_comment"]
    ExtractAlgo["Extract Algorithm"]
    WriteSolver["Write Solver Script"]
    TestSolver["Test Solution"]
    
    Start --> FindEntry
    FindEntry --> Decompile
    Decompile --> UnderstandLogic
    UnderstandLogic --> FindData
    FindData --> TraceXrefs
    UnderstandLogic --> Rename
    Rename --> AnnotateTypes
    AnnotateTypes --> ExtractAlgo
    TraceXrefs --> ExtractAlgo
    ExtractAlgo --> WriteSolver
    WriteSolver --> TestSolver
```

**Sources:** [README.md:129-181]()

## Key MCP Tools for CTF Analysis

The following table summarizes the most useful MCP tools for CTF challenge analysis, organized by analysis stage:

| Analysis Stage | MCP Tool | Purpose |
|---|---|---|
| **Initial Exploration** | `get_entry_points` | Locate program entry point |
| | `list_methods` | List all functions in binary |
| | `search_functions_by_name` | Find specific functions (e.g., "main") |
| **Understanding Logic** | `decompile_function` | Get HLIL decompilation of function |
| | `get_il` | Retrieve MLIL/LLIL/HLIL representation |
| | `get_assembly_function` | View disassembly for specific instructions |
| **Data Analysis** | `list_all_strings` | Find all strings (useful for finding flags) |
| | `hexdump_address` | Examine memory at specific address |
| | `get_data_decl` | Get declaration for data variables |
| | `list_data_items` | List all defined data labels |
| **Cross-Reference Analysis** | `get_xrefs_to` | Find all references to address |
| | `get_xrefs_to_type` | Find usages of struct/type |
| | `get_xrefs_to_field` | Find references to struct field |
| **Code Improvement** | `rename_function` | Give functions meaningful names |
| | `rename_multi_variables` | Batch rename local variables |
| | `set_comment` | Add comments at addresses |
| | `set_function_comment` | Document function purpose |
| | `set_function_prototype` | Define function signature |
| **Type Analysis** | `list_local_types` | View user-defined types |
| | `declare_c_type` | Define new types from C code |
| | `set_local_variable_type` | Set variable types |

**Sources:** [README.md:129-181]()

## Detailed Analysis Example

### Step 1: Initial Reconnaissance

Start by loading the binary in Binary Ninja and starting the MCP server. The LLM can use `get_entry_points` to find where execution begins, then `decompile_function` to understand the main logic.

**Example prompt:**
```
I've loaded a CTF challenge binary. Can you analyze the main function 
and tell me what this program does?
```

The LLM will call:
- `get_entry_points()` - Returns the entry point address
- `decompile_function("main")` - Gets HLIL decompilation
- `list_all_strings()` - Identifies interesting strings like "Enter flag:", "Correct!", "Nope"

### Step 2: Understanding the Algorithm

```mermaid
graph LR
    subgraph "Source Code (chal.c)"
        SourceLoop["for loop<br/>lines 39-44"]
        SourceXOR["XOR operation<br/>line 41"]
        SourceRol["rol8 call<br/>line 42"]
        SourceRol8["rol8 function<br/>lines 5-8"]
    end
    
    subgraph "Binary Analysis (Binary Ninja)"
        BNMain["main function"]
        BNLoop["HLIL loop construct"]
        BNXorInst["XOR instruction"]
        BNShiftInst["Shift/rotate logic"]
    end
    
    subgraph "MCP Tools"
        DecompTool["decompile_function"]
        ILTool["get_il (MLIL)"]
        AsmTool["get_assembly_function"]
    end
    
    SourceLoop -.corresponds to.-> BNLoop
    SourceXOR -.corresponds to.-> BNXorInst
    SourceRol -.corresponds to.-> BNShiftInst
    
    BNMain --> DecompTool
    BNLoop --> ILTool
    BNXorInst --> AsmTool
```

**Example prompt:**
```
Can you analyze the transformation loop in main? I need to understand 
the exact operations performed on each byte of input.
```

The LLM uses:
- `get_il("main", "mlil")` - Gets medium-level IL to see operations clearly
- `get_assembly_function("main")` - Examines specific instructions if needed
- `hexdump_address(<address>, 32)` - Views the `EXPECTED` array data

### Step 3: Code Annotation and Improvement

To make the decompilation more readable, rename variables and add comments:

```mermaid
sequenceDiagram
    participant LLM
    participant MCP as MCP Bridge
    participant BN as Binary Ninja
    
    LLM->>MCP: rename_function("sub_3cb0", "check_flag")
    MCP->>BN: HTTP POST /renameFunction
    BN-->>MCP: Success
    MCP-->>LLM: Function renamed
    
    LLM->>MCP: rename_multi_variables("check_flag", {<br/>  "var_10": "input_buffer",<br/>  "var_18": "transformed"<br/>})
    MCP->>BN: HTTP POST /renameVariables
    BN-->>MCP: 2 variables renamed
    MCP-->>LLM: Batch rename complete
    
    LLM->>MCP: set_comment(0x3cb4, "XOR with 0x5A + index")
    MCP->>BN: HTTP POST /setComment
    BN-->>MCP: Comment added
    MCP-->>LLM: Comment set
```

**Example prompt:**
```
Please rename all the functions and variables in this challenge to be 
more descriptive. Also add comments explaining the transformation algorithm.
```

The LLM calls:
- `rename_function` - Renames `sub_xxxx` to `check_flag`, `transform_byte`, etc.
- `rename_multi_variables` - Batch renames local variables in functions
- `set_comment` - Adds inline comments explaining operations
- `set_function_comment` - Documents function purposes

**Sources:** [README.md:172-173]()

### Step 4: Extracting Constants and Data

The `EXPECTED` array at [example/chal.c:12-17]() contains the target values. Use MCP tools to extract this data:

```mermaid
graph TB
    FindData["Locate EXPECTED array"]
    GetDecl["get_data_decl('EXPECTED')"]
    HexDump["hexdump_data('EXPECTED', -1)"]
    TraceXref["get_xrefs_to(EXPECTED_addr)"]
    
    FindData --> GetDecl
    GetDecl --> HexDump
    GetDecl --> TraceXref
    
    GetDecl -->|"Returns"| DeclInfo["Declaration:<br/>const uint8_t[32]"]
    HexDump -->|"Returns"| HexData["Hex bytes:<br/>1c 2e 74 d0 52 e2..."]
    TraceXref -->|"Returns"| Refs["References in:<br/>memcmp call"]
```

**Example prompt:**
```
Can you extract the expected byte array that the program compares against?
```

The LLM uses:
- `list_data_items` - Finds defined data variables
- `get_data_decl("EXPECTED")` - Gets the array declaration and size
- `hexdump_data("EXPECTED", -1)` - Dumps all 32 bytes (length=-1 reads exact size)
- `get_xrefs_to(<EXPECTED_address>)` - Finds where it's used (in `memcmp`)

**Sources:** [README.md:147](), [README.md:188-189]()

### Step 5: Writing the Solver

Once the algorithm is understood, the LLM can write a Python solver script. The transformation is:

```
transformed[i] = rol8(input[i] ^ (0x5A + i), i & 7)
```

To reverse it:
```python
def ror8(x, r):
    r &= 7
    return ((x >> r) | (x << (8 - r))) & 0xFF

def solve_flag():
    expected = [0x1c, 0x2e, 0x74, 0xd0, 0x52, 0xe2, 0xd4, 0x86,
                0x0e, 0xa6, 0xec, 0x39, 0x75, 0x21, 0x17, 0x8d,
                0x13, 0x68, 0x88, 0xe2, 0x00, 0xa0, 0x11, 0x17,
                0x3f, 0x60, 0x90, 0x51, 0xb3, 0x68, 0x00, 0x02]
    
    flag = []
    for i in range(32):
        # Reverse: undo rotate, then undo XOR
        unrotated = ror8(expected[i], i & 7)
        original = unrotated ^ (0x5A + i)
        flag.append(chr(original))
    
    return ''.join(flag)
```

**Sources:** [example/chal.c:5-8](), [example/chal.c:39-44]()

## Example LLM Prompt for CTF Analysis

The README provides a comprehensive prompt template for CTF challenges:

```
You're the best CTF player in the world. Please solve this reversing 
CTF challenge in the <folder_name> folder using Binary Ninja. Rename 
ALL the function and the variables during your analyzation process 
(except for main function) so I can better read the code. Write a 
python solve script if you need. Also, if you need to create struct 
or anything, please go ahead. Reverse the code like a human reverser 
so that I can read the decompiled code that analyzed by you.
```

This prompt encourages the LLM to:
- Use Binary Ninja MCP tools systematically
- Improve code readability through renaming
- Create custom types when needed
- Generate solver scripts
- Work iteratively like a human analyst

**Sources:** [README.md:100-104]()

## Tool Usage Patterns

### Pattern 1: Iterative Refinement

```mermaid
graph LR
    Decompile["decompile_function"]
    Analyze["Understand logic"]
    Rename["rename_multi_variables"]
    Decompile2["decompile_function (again)"]
    Analyze2["Better understanding"]
    
    Decompile --> Analyze
    Analyze --> Rename
    Rename --> Decompile2
    Decompile2 --> Analyze2
    Analyze2 -.repeat.-> Rename
```

Call `decompile_function` multiple times as you rename variables to see the improving code quality.

### Pattern 2: Cross-Reference Tracing

For understanding how data flows through the program:

1. `list_data_items` - Find interesting data
2. `get_data_decl` - Understand data structure  
3. `get_xrefs_to` - Find all uses
4. `decompile_function` - Examine each usage context

### Pattern 3: Type-Driven Analysis

For challenges with complex data structures:

1. `get_il` - See type information in IL
2. `declare_c_type` - Define struct from C code
3. `set_local_variable_type` - Apply types to variables
4. `decompile_function` - See improved decompilation with types

**Sources:** [README.md:129-181]()

## Multi-Binary CTF Challenges

Some CTF challenges involve multiple binaries (e.g., client/server, stages). Binary Ninja MCP supports this through multi-binary management:

```mermaid
graph TB
    LoadBin1["Open binary 1 in BN"]
    LoadBin2["Open binary 2 in BN"]
    ListBins["list_binaries()"]
    SelectBin1["select_binary('stage1')"]
    Analyze1["Analyze stage 1"]
    SelectBin2["select_binary('stage2')"]
    Analyze2["Analyze stage 2"]
    
    LoadBin1 --> ListBins
    LoadBin2 --> ListBins
    ListBins --> SelectBin1
    SelectBin1 --> Analyze1
    Analyze1 --> SelectBin2
    SelectBin2 --> Analyze2
```

Use `list_binaries` to see all open binaries and `select_binary` to switch between them. This allows the LLM to maintain context across multiple related binaries.

**Sources:** [README.md:157-158](), [README.md:192-193]()

## Common Pitfalls and Solutions

| Issue | Solution |
|---|---|
| Decompilation looks messy | Use `rename_multi_variables` to rename locals, `set_local_variable_type` to set types |
| Can't find the main function | Try `search_functions_by_name("main")` or `get_entry_points` and trace from there |
| Need to see exact instructions | Use `get_assembly_function` instead of `decompile_function` |
| Array data is unclear | Use `hexdump_address` with appropriate length, or `get_data_decl` for declared data |
| Lost track of which binary is active | Call `get_binary_status` or `list_binaries` to check |
| Want to see multiple IL levels | Call `get_il` with different views: "hlil", "mlil", "llil" |

**Sources:** [README.md:129-181]()

## Demo Video Reference

A complete walkthrough of solving a CTF challenge using Binary Ninja MCP is available in the demo video linked in the README. The video demonstrates:

- Loading the challenge binary
- Using MCP tools through an LLM client (Cline)
- Iterative analysis and code improvement
- Writing and testing the solver script

**Video link:** https://www.youtube.com/watch?v=0ffMHH39L_M

**Sources:** [README.md:15-18]()

---

# Page: Malware Analysis Workflow

# Malware Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This document describes a systematic workflow for analyzing potentially malicious binaries using Binary Ninja MCP. It covers the reconnaissance, analysis, documentation, and reporting phases of malware analysis, demonstrating how to leverage the 64 available MCP tools to understand binary behavior and determine malicious intent.

For information about CTF challenge analysis workflows, see [CTF Challenge Analysis](#8.1). For general tool reference, see [MCP Bridge Reference](#4). For example LLM prompts, see [Common LLM Prompts](#8.3).

## Analysis Workflow Overview

Malware analysis with Binary Ninja MCP follows a systematic approach that mirrors traditional reverse engineering methodology, enhanced with LLM assistance. The workflow progresses from reconnaissance through detailed analysis to final reporting.

```mermaid
graph TB
    Start["Open Binary in Binary Ninja"]
    Recon["Phase 1: Initial Reconnaissance"]
    Entry["Phase 2: Entry Point Analysis"]
    Functions["Phase 3: Function-by-Function Analysis"]
    Data["Phase 4: Data Structure Analysis"]
    Doc["Phase 5: Documentation & Annotation"]
    Report["Phase 6: Generate Assessment Report"]
    
    Start --> Recon
    Recon --> Entry
    Entry --> Functions
    Functions --> Data
    Data --> Doc
    Doc --> Report
    
    Recon --> ReconTools["list_imports<br/>list_strings<br/>list_sections<br/>list_exports"]
    Entry --> EntryTools["get_entry_points<br/>decompile_function<br/>get_xrefs_to"]
    Functions --> FuncTools["decompile_function<br/>get_il<br/>set_comment<br/>rename_function"]
    Data --> DataTools["hexdump_address<br/>get_data_decl<br/>define_types<br/>list_data_items"]
    Doc --> DocTools["set_function_comment<br/>rename_single_variable<br/>set_function_prototype"]
```

**Sources:** [README.md:106-123](), [bridge/binja_mcp_bridge.py:138-800]()

## Phase 1: Initial Reconnaissance

The reconnaissance phase gathers high-level information about the binary structure, imports, exports, and strings to understand the binary's capabilities before diving into code analysis.

### Structural Analysis

Use `list_sections` and `list_segments` to understand the binary layout:

```mermaid
graph LR
    Analyst["LLM/Analyst"]
    
    Analyst -->|"list_sections"| Sections["Section Information<br/>Code, Data, Resources"]
    Analyst -->|"list_segments"| Segments["Segment Information<br/>Memory Layout"]
    Analyst -->|"list_exports"| Exports["Exported Symbols<br/>Public API"]
    
    Sections --> Analysis["Identify:<br/>- Packed sections<br/>- Unusual sizes<br/>- Suspicious names"]
    Segments --> Analysis
    Exports --> Analysis
```

**Sources:** [bridge/binja_mcp_bridge.py:406-438](), [bridge/binja_mcp_bridge.py:502-506]()

### Import Analysis

Import analysis reveals which system APIs the binary uses, indicating potential capabilities:

```mermaid
graph TB
    ListImports["list_imports"]
    
    ListImports --> Network["Network APIs<br/>WinSock, WinHTTP<br/>InternetOpen"]
    ListImports --> File["File Operations<br/>CreateFile, WriteFile<br/>DeleteFile"]
    ListImports --> Process["Process Control<br/>CreateProcess<br/>OpenProcess"]
    ListImports --> Crypto["Cryptography<br/>CryptEncrypt<br/>BCrypt*"]
    ListImports --> Registry["Registry Access<br/>RegOpenKey<br/>RegSetValue"]
    
    Network --> Indicators["Malware Indicators"]
    File --> Indicators
    Process --> Indicators
    Crypto --> Indicators
    Registry --> Indicators
```

Tool usage: `list_imports(offset=0, limit=200)` retrieves imported symbols paginated.

**Sources:** [bridge/binja_mcp_bridge.py:441-445]()

### String Analysis

Strings often reveal command-and-control domains, registry keys, file paths, and encoded data:

```mermaid
graph TB
    StringTools["String Analysis Tools"]
    
    StringTools --> ListAll["list_all_strings<br/>Complete dataset"]
    StringTools --> ListPaged["list_strings<br/>Paginated access"]
    StringTools --> Filter["list_strings_filter<br/>Substring search"]
    
    ListAll --> Examine["Examine for:<br/>- URLs/IPs<br/>- Mutex names<br/>- Registry keys<br/>- Error messages<br/>- Encryption keys"]
    Filter --> Targeted["Targeted searches:<br/>- 'http'<br/>- '.exe'<br/>- 'HKEY_'<br/>- 'mutex'"]
```

Example: `list_strings_filter(offset=0, count=100, filter="http")` finds network-related strings.

**Sources:** [bridge/binja_mcp_bridge.py:449-499]()

## Phase 2: Entry Point Analysis

Analysis begins at the program's entry point, following execution flow to understand initialization and main logic.

```mermaid
sequenceDiagram
    participant Analyst
    participant get_entry_points
    participant decompile_function
    participant get_xrefs_to
    participant set_comment
    
    Analyst->>get_entry_points: Request entry points
    get_entry_points-->>Analyst: Entry addresses & names
    
    Analyst->>decompile_function: Decompile entry function
    decompile_function-->>Analyst: HLIL pseudocode
    
    Note over Analyst: Identify:<br/>- Initialization routines<br/>- Anti-debug checks<br/>- Called functions
    
    Analyst->>get_xrefs_to: Find callers of suspicious function
    get_xrefs_to-->>Analyst: Cross-reference list
    
    Analyst->>set_comment: Document findings
    set_comment-->>Analyst: Comment applied
```

**Sources:** [bridge/binja_mcp_bridge.py:148-160](), [bridge/binja_mcp_bridge.py:304-316](), [bridge/binja_mcp_bridge.py:629-634](), [bridge/binja_mcp_bridge.py:374-378]()

### Entry Point Tools

| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| `get_entry_points()` | List all entry points | Returns address and name for each entry |
| `decompile_function(name)` | Get HLIL decompilation | Pass function name or address |
| `get_il(name_or_address, view, ssa)` | Get specific IL level | `view="hlil"/"mlil"/"llil"`, `ssa=True/False` |
| `fetch_disassembly(name)` | Get assembly code | Use when IL is insufficient |

**Sources:** [bridge/binja_mcp_bridge.py:148-160](), [bridge/binja_mcp_bridge.py:304-356]()

## Phase 3: Function-by-Function Analysis

After understanding the entry point, systematically analyze called functions, following execution paths and documenting behavior.

### Function Analysis Workflow

```mermaid
graph TB
    Start["Identify Target Function"]
    
    Start --> Search["search_functions_by_name<br/>or function_at"]
    Search --> Decomp["decompile_function"]
    Decomp --> Analyze["Analyze HLIL"]
    
    Analyze --> Complex{"Complex<br/>logic?"}
    Complex -->|Yes| MLIL["get_il(view='mlil')<br/>Detailed analysis"]
    Complex -->|No| Document
    
    MLIL --> Document["Document Findings"]
    
    Document --> Rename["rename_function<br/>rename_single_variable"]
    Rename --> Prototype["set_function_prototype<br/>if needed"]
    Prototype --> Comment["set_function_comment"]
    
    Comment --> Xrefs["get_xrefs_to<br/>Find callers"]
    Xrefs --> Next{"More<br/>functions?"}
    Next -->|Yes| Start
    Next -->|No| Complete["Analysis Complete"]
```

**Sources:** [bridge/binja_mcp_bridge.py:526-534](), [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:358-403](), [bridge/binja_mcp_bridge.py:710-729]()

### Variable and Type Analysis

Understanding local variables and function parameters is critical for comprehending malware logic:

```mermaid
graph LR
    FuncAnalysis["Function Analysis"]
    
    FuncAnalysis --> VarRename["rename_single_variable<br/>rename_multi_variables"]
    FuncAnalysis --> VarType["set_local_variable_type<br/>retype_variable"]
    FuncAnalysis --> FuncProto["set_function_prototype"]
    
    VarRename --> Clarity["Improved Code Readability"]
    VarType --> Clarity
    FuncProto --> Clarity
    
    Clarity --> Understanding["Better Understanding<br/>of Malware Logic"]
```

Example batch renaming: `rename_multi_variables(function_identifier="sub_401000", pairs="var_8:buffer,var_c:size,arg1:socket_handle")`

**Sources:** [bridge/binja_mcp_bridge.py:177-234](), [bridge/binja_mcp_bridge.py:163-175](), [bridge/binja_mcp_bridge.py:785-799](), [bridge/binja_mcp_bridge.py:710-729]()

### Cross-Reference Analysis

Cross-references reveal how functions, types, and data are used throughout the binary:

| Tool | Purpose | Returns |
|------|---------|---------|
| `get_xrefs_to(address)` | Code and data refs to address | List of referencing addresses |
| `get_xrefs_to_field(struct, field)` | References to struct member | Usage locations |
| `get_xrefs_to_type(type_name)` | Type usage locations | Global vars, code refs, HLIL matches |
| `get_xrefs_to_enum(enum_name)` | Enum constant usage | Matching constant values in code |

**Sources:** [bridge/binja_mcp_bridge.py:629-670]()

## Phase 4: Data Structure Analysis

Malware often uses custom data structures for configuration, network protocols, or encrypted payloads. The type system tools enable defining and applying these structures.

### Data Inspection

```mermaid
graph TB
    DataTarget["Identify Data Location"]
    
    DataTarget --> List["list_data_items<br/>Enumerate defined data"]
    DataTarget --> Strings["list_strings<br/>String constants"]
    
    List --> Inspect["hexdump_address<br/>hexdump_data<br/>get_data_decl"]
    Strings --> Inspect
    
    Inspect --> Structure{"Structured<br/>data?"}
    
    Structure -->|Yes| DefineType["define_types<br/>declare_c_type"]
    Structure -->|No| RenameData["rename_data"]
    
    DefineType --> TypeInfo["get_type_info<br/>get_user_defined_type"]
    TypeInfo --> Apply["Apply to variables"]
    
    RenameData --> Next["Continue analysis"]
    Apply --> Next
```

**Sources:** [bridge/binja_mcp_bridge.py:260-300](), [bridge/binja_mcp_bridge.py:518-522](), [bridge/binja_mcp_bridge.py:237-249](), [bridge/binja_mcp_bridge.py:770-782](), [bridge/binja_mcp_bridge.py:622-626](), [bridge/binja_mcp_bridge.py:697-707]()

### Type Definition Workflow

Define custom types to represent malware-specific structures:

```mermaid
sequenceDiagram
    participant Analyst
    participant hexdump_address
    participant define_types
    participant get_type_info
    participant get_xrefs_to_type
    
    Analyst->>hexdump_address: Inspect suspected structure
    hexdump_address-->>Analyst: Raw bytes + interpretation
    
    Note over Analyst: Identify pattern:<br/>- Magic values<br/>- Size fields<br/>- Pointer arrays
    
    Analyst->>define_types: Submit C structure definition
    define_types-->>Analyst: Type created
    
    Analyst->>get_type_info: Verify structure
    get_type_info-->>Analyst: Declaration + members
    
    Analyst->>get_xrefs_to_type: Find usage locations
    get_xrefs_to_type-->>Analyst: Global vars + code refs
    
    Note over Analyst: Apply type to variables<br/>and function parameters
```

Example type definition:
```c
struct MalwareConfig {
    uint32_t magic;
    uint32_t version;
    char c2_server[256];
    uint16_t port;
    uint32_t flags;
    uint8_t encryption_key[32];
};
```

Call: `define_types("struct MalwareConfig { uint32_t magic; uint32_t version; char c2_server[256]; ... }")`

**Sources:** [bridge/binja_mcp_bridge.py:237-249](), [bridge/binja_mcp_bridge.py:697-707](), [bridge/binja_mcp_bridge.py:651-656]()

### Hexdump and Data Declaration

Tools for inspecting raw data and understanding memory layout:

| Tool | Purpose | Length Parameter |
|------|---------|------------------|
| `hexdump_address(address, length)` | Hex dump at address | `length < 0` reads exact defined size |
| `hexdump_data(name_or_address, length)` | Hex dump by symbol | `length < 0` reads exact defined size |
| `get_data_decl(name_or_address, length)` | C-style declaration + hexdump | Combined view |

The `get_data_decl` tool is particularly useful as it provides both type information and raw data in a single call.

**Sources:** [bridge/binja_mcp_bridge.py:260-300]()

## Phase 5: Documentation and Annotation

Comprehensive documentation ensures analysis findings are preserved and readable. This phase involves systematic annotation of all analyzed components.

### Documentation Tools Matrix

```mermaid
graph TB
    Doc["Documentation Phase"]
    
    Doc --> FuncDoc["Function Documentation"]
    Doc --> AddrDoc["Address-Specific Comments"]
    Doc --> Naming["Naming Improvements"]
    
    FuncDoc --> SetFuncComment["set_function_comment"]
    FuncDoc --> GetFuncComment["get_function_comment"]
    FuncDoc --> DelFuncComment["delete_function_comment"]
    
    AddrDoc --> SetComment["set_comment"]
    AddrDoc --> GetComment["get_comment"]
    AddrDoc --> DelComment["delete_comment"]
    
    Naming --> RenameFunctions["rename_function"]
    Naming --> RenameVars["rename_single_variable<br/>rename_multi_variables"]
    Naming --> RenameData["rename_data"]
```

**Sources:** [bridge/binja_mcp_bridge.py:374-403](), [bridge/binja_mcp_bridge.py:600-612](), [bridge/binja_mcp_bridge.py:358-370]()

### Comment Strategy

Effective commenting documents:

1. **Function purpose**: What the function does, high-level behavior
2. **Parameter semantics**: What each parameter represents
3. **Return values**: What the function returns and when
4. **Side effects**: Registry changes, file operations, network activity
5. **Suspicious behavior**: Anti-debugging, obfuscation, evasion techniques

Example workflow:
```
1. set_function_comment(function_name="sub_401000", 
   comment="Establishes C2 connection to domain from config. Returns socket handle or -1 on failure.")

2. set_comment(address="0x403020", 
   comment="Encrypted C2 domain - decrypted at runtime by sub_401500")

3. rename_function(old_name="sub_401000", new_name="vibe_connect_to_c2")
```

**Sources:** [bridge/binja_mcp_bridge.py:374-403]()

### Naming Convention

The example malware analysis prompt in the README suggests using `vibe_` prefix for renamed functions to distinguish analysis-derived names from original symbols. This convention helps track analysis progress:

- `vibe_connect_to_c2` - clearly analyst-named
- `vibe_decrypt_config` - indicates custom naming
- Original imports/exports retain their names

**Sources:** [README.md:118]()

## Phase 6: Assessment and Reporting

The final phase synthesizes findings into an assessment of whether the binary is malicious and documents the evidence.

### Report Components

A comprehensive malware analysis report should include:

| Component | Information Source |
|-----------|-------------------|
| **Executive Summary** | High-level verdict and key findings |
| **Binary Metadata** | From `get_binary_status()`, `list_sections()` |
| **Capabilities** | Derived from `list_imports()`, function analysis |
| **Network Indicators** | C2 domains/IPs from `list_strings()`, config parsing |
| **File System Activity** | File paths, registry keys from strings and code |
| **Obfuscation/Evasion** | Anti-debug, packing, encryption techniques |
| **Behavior Assessment** | Malicious/benign determination with evidence |
| **IOC List** | Domains, IPs, hashes, registry keys, file paths |

### Evidence Collection Workflow

```mermaid
graph TB
    Analysis["Completed Analysis"]
    
    Analysis --> Capabilities["Document Capabilities"]
    Analysis --> Indicators["Extract IOCs"]
    Analysis --> Behavior["Characterize Behavior"]
    
    Capabilities --> NetworkCap["Network:<br/>list_imports for WinSock/WinHTTP<br/>Functions calling connect/send"]
    Capabilities --> FileCap["File Operations:<br/>CreateFile/WriteFile imports<br/>File path strings"]
    Capabilities --> ProcCap["Process Control:<br/>CreateProcess imports<br/>Injection techniques"]
    
    Indicators --> NetIOC["Network IOCs:<br/>C2 domains from strings<br/>IP addresses from config"]
    Indicators --> FileIOC["File IOCs:<br/>Dropped file paths<br/>Registry persistence keys"]
    Indicators --> CryptoIOC["Crypto Keys:<br/>Extracted from configs<br/>Hardcoded in data"]
    
    Behavior --> Verdict["Malicious Determination"]
    
    NetworkCap --> Verdict
    FileCap --> Verdict
    ProcCap --> Verdict
    NetIOC --> Verdict
    FileIOC --> Verdict
    CryptoIOC --> Verdict
```

**Sources:** [README.md:121-122]()

## Tool Integration: Complete Analysis Example

This example demonstrates a complete analysis sequence for a suspected malware binary:

```mermaid
sequenceDiagram
    participant A as Analyst/LLM
    participant B as Bridge Tools
    participant N as Binary Ninja
    
    Note over A: Phase 1: Reconnaissance
    A->>B: list_imports()
    B->>N: GET /imports
    N-->>B: Import list
    B-->>A: WinSock, CreateFile, RegSetValue
    
    A->>B: list_strings_filter(filter="http")
    B->>N: GET /strings/filter
    N-->>B: Filtered strings
    B-->>A: "http://malicious[.]com/config"
    
    Note over A: Phase 2: Entry Analysis
    A->>B: get_entry_points()
    B->>N: GET /entryPoints
    N-->>B: Entry point data
    B-->>A: 0x401000 (start)
    
    A->>B: decompile_function("start")
    B->>N: GET /decompile?name=start
    N-->>B: HLIL decompilation
    B-->>A: Pseudocode with sub_401500 call
    
    Note over A: Phase 3: Function Analysis
    A->>B: decompile_function("sub_401500")
    B->>N: GET /decompile?name=sub_401500
    N-->>B: HLIL decompilation
    B-->>A: Network connection logic
    
    A->>B: set_function_comment("sub_401500", "C2 connection")
    B->>N: POST /comment/function
    N-->>B: Success
    B-->>A: Comment applied
    
    A->>B: rename_function("sub_401500", "vibe_connect_c2")
    B->>N: POST /renameFunction
    N-->>B: Success
    B-->>A: Function renamed
    
    Note over A: Phase 4: Data Analysis
    A->>B: hexdump_address("0x403000", 512)
    B->>N: GET /hexdump
    N-->>B: Hex data
    B-->>A: Configuration structure
    
    A->>B: define_types("struct C2Config {...}")
    B->>N: GET /defineTypes
    N-->>B: Type created
    B-->>A: C2Config defined
    
    Note over A: Phase 5: Documentation
    A->>B: rename_multi_variables("vibe_connect_c2", pairs="var_8:socket,var_c:port")
    B->>N: GET /renameVariables
    N-->>B: Batch result
    B-->>A: 2/2 renamed
    
    Note over A: Phase 6: Assessment
    Note over A: Generate report:<br/>Verdict: MALICIOUS<br/>Evidence: C2 communications,<br/>persistence via registry
```

**Sources:** [bridge/binja_mcp_bridge.py:1-810]()

## Number Conversion Utility

During malware analysis, interpreting numeric constants correctly is critical. The `convert_number` and `format_value` tools assist with this:

```mermaid
graph LR
    Value["Numeric Value<br/>in Decompilation"]
    
    Value --> Convert["convert_number(text, size)"]
    Convert --> Output["Multiple Representations:<br/>- Hex/Dec/Bin<br/>- LE/BE bytes<br/>- C literals<br/>- String interpretation"]
    
    Value --> Format["format_value(address, text, size)"]
    Format --> Comment["Annotate at address<br/>with conversions"]
    
    Output --> Understand["Understand:<br/>- Magic numbers<br/>- Flags/bitmasks<br/>- Encoded strings"]
    Comment --> Understand
```

Example: `convert_number("0x41424344", 4)` might reveal it represents the string "ABCD" in little-endian encoding.

The README explicitly warns: **"NEVER convert number bases yourself. Use the convert_number MCP tool if needed!"** This ensures consistent, accurate conversions.

**Sources:** [README.md:119](), [bridge/binja_mcp_bridge.py:674-694]()

## Multi-Binary Workflow

When analyzing malware campaigns or related samples, the multi-binary support enables comparative analysis:

```mermaid
graph TB
    Multiple["Multiple Binaries Loaded"]
    
    Multiple --> List["list_binaries()"]
    List --> Display["Display all open binaries<br/>with IDs and selectors"]
    
    Display --> Select["select_binary(view)"]
    Select --> Active["Set active binary<br/>for analysis"]
    
    Active --> Analyze["Perform analysis on<br/>selected binary"]
    
    Analyze --> Compare{"Compare<br/>with others?"}
    Compare -->|Yes| Select
    Compare -->|No| Report["Generate comparative<br/>report"]
```

Example workflow:
```
1. list_binaries() -> Shows "1. malware_v1.exe *active*" and "2. malware_v2.exe"
2. Analyze malware_v1.exe
3. select_binary("2") or select_binary("malware_v2.exe")
4. Analyze malware_v2.exe
5. Compare findings (network IOCs, dropped files, etc.)
```

**Sources:** [bridge/binja_mcp_bridge.py:546-596]()

## Advanced IL Analysis

For complex obfuscation or low-level understanding, different IL views provide varying levels of detail:

| IL Level | Use Case | SSA Support |
|----------|----------|-------------|
| HLIL (High-Level) | Quick understanding, pseudocode-like | No |
| MLIL (Medium-Level) | Detailed logic flow, type inference | Yes |
| LLIL (Low-Level) | Near-assembly, register operations | Yes |

Call `get_il(name_or_address, view="mlil", ssa=True)` for SSA-form MLIL when analyzing complex control flow or variable dependencies.

**Sources:** [bridge/binja_mcp_bridge.py:318-340]()

## Function Creation

When malware contains obfuscated code or data that should be analyzed as code, use `make_function_at`:

```mermaid
graph LR
    UnrecognizedCode["Unrecognized Code Region"]
    
    UnrecognizedCode --> MakeFunc["make_function_at(address, platform)"]
    MakeFunc --> Created["Function Created/Verified"]
    
    Created --> Analyze["Now analyzable with:<br/>decompile_function<br/>get_il<br/>etc."]
```

Example: `make_function_at("0x405000", "linux-x86_64")` or `make_function_at("0x405000", "default")` to use Binary Ninja's default platform.

**Sources:** [bridge/binja_mcp_bridge.py:732-751](), [bridge/binja_mcp_bridge.py:753-767]()

## Summary: Key Tools by Phase

| Phase | Primary Tools |
|-------|---------------|
| **Reconnaissance** | `list_imports`, `list_strings`, `list_sections`, `list_exports`, `get_binary_status` |
| **Entry Analysis** | `get_entry_points`, `decompile_function`, `get_xrefs_to` |
| **Function Analysis** | `decompile_function`, `get_il`, `search_functions_by_name`, `function_at` |
| **Data Analysis** | `hexdump_address`, `get_data_decl`, `list_data_items`, `define_types`, `get_type_info` |
| **Documentation** | `set_comment`, `set_function_comment`, `rename_function`, `rename_multi_variables` |
| **Type System** | `define_types`, `declare_c_type`, `get_user_defined_type`, `set_function_prototype`, `get_xrefs_to_type` |

**Sources:** [bridge/binja_mcp_bridge.py:138-800](), [README.md:129-180]()

---

# Page: Common LLM Prompts

# Common LLM Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This page provides practical examples of prompts for interacting with Binary Ninja through MCP-enabled LLM clients. These prompts demonstrate how to leverage the 64 available MCP tools for common reverse engineering tasks. For complete CTF and malware analysis workflows, see [CTF Challenge Analysis](#8.1) and [Malware Analysis Workflow](#8.2). For a reference of all available tools, see [MCP Bridge Reference](#4).

## Prompt Design Principles

Effective prompts for Binary Ninja MCP should:

| Principle | Example | Tools Commonly Used |
|-----------|---------|---------------------|
| **Be task-oriented** | "Analyze the authentication function" vs "Show me code" | `decompile_function`, `get_il`, `list_methods` |
| **Request incremental changes** | "Rename this function, then analyze its callers" | `rename_function`, `get_xrefs_to` |
| **Ask for documentation** | "Add comments explaining the crypto logic" | `set_comment`, `set_function_comment` |
| **Specify analysis depth** | "List all functions, then decompile main and its callees" | `list_methods`, `decompile_function` |
| **Use Binary Ninja terminology** | "Get HLIL for the entry point" vs "Show me pseudo-code" | `get_il`, `get_entry_points` |

The LLM has access to all 64 MCP tools listed in [bridge/binja_mcp_bridge.py:138-800](). Well-structured prompts guide the LLM to use appropriate tool sequences.

**Sources:** [README.md:98-123](), [bridge/binja_mcp_bridge.py:1-810]()

## Prompt Workflow Patterns

```mermaid
graph TD
    Reconnaissance["Reconnaissance Prompts"]
    FunctionAnalysis["Function Analysis Prompts"]
    TypeWork["Type System Prompts"]
    DataInspection["Data Inspection Prompts"]
    XRefAnalysis["Cross-Reference Prompts"]
    Annotation["Annotation Prompts"]
    
    Reconnaissance --> list_methods["list_methods()"]
    Reconnaissance --> list_strings["list_strings()"]
    Reconnaissance --> list_imports["list_imports()"]
    Reconnaissance --> get_entry_points["get_entry_points()"]
    Reconnaissance --> list_segments["list_segments()"]
    
    FunctionAnalysis --> decompile_function["decompile_function()"]
    FunctionAnalysis --> get_il["get_il()"]
    FunctionAnalysis --> fetch_disassembly["fetch_disassembly()"]
    FunctionAnalysis --> search_functions_by_name["search_functions_by_name()"]
    
    TypeWork --> define_types["define_types()"]
    TypeWork --> declare_c_type["declare_c_type()"]
    TypeWork --> list_local_types["list_local_types()"]
    TypeWork --> get_type_info["get_type_info()"]
    TypeWork --> set_function_prototype["set_function_prototype()"]
    
    DataInspection --> hexdump_address["hexdump_address()"]
    DataInspection --> get_data_decl["get_data_decl()"]
    DataInspection --> list_data_items["list_data_items()"]
    
    XRefAnalysis --> get_xrefs_to["get_xrefs_to()"]
    XRefAnalysis --> get_xrefs_to_field["get_xrefs_to_field()"]
    XRefAnalysis --> get_xrefs_to_type["get_xrefs_to_type()"]
    
    Annotation --> rename_function["rename_function()"]
    Annotation --> set_comment["set_comment()"]
    Annotation --> rename_multi_variables["rename_multi_variables()"]
    Annotation --> set_function_comment["set_function_comment()"]
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Initial Reconnaissance Prompts

### Binary Overview

```
List all entry points, imports, and exported functions. Show me the memory segments and their permissions.
```

**Tools invoked:** `get_entry_points`, `list_imports`, `list_exports`, `list_segments`

### String Analysis

```
Find all strings containing "password", "key", or "auth". For each match, show the string and which functions reference it.
```

**Tools invoked:** `list_strings_filter`, `get_xrefs_to`

### Function Discovery

```
Search for functions with names containing "crypt", "hash", or "encode". List them with their addresses.
```

**Tools invoked:** `search_functions_by_name`

### Multi-Binary Context

```
I have multiple binaries open. List them all, then select the one named "challenge.exe" for analysis.
```

**Tools invoked:** `list_binaries`, `select_binary`

**Sources:** [bridge/binja_mcp_bridge.py:148-161](), [bridge/binja_mcp_bridge.py:449-460](), [bridge/binja_mcp_bridge.py:546-596]()

## Function Analysis Prompts

### Basic Decompilation

```
Decompile the main function and show me the high-level IL representation.
```

**Tools invoked:** `decompile_function`, `get_il`

### Deep Analysis

```
Starting from the entry point, decompile the function and all functions it calls. For each function, add a comment summarizing what it does.
```

**Tools invoked:** `get_entry_points`, `decompile_function`, `get_xrefs_to`, `set_function_comment`

### IL Comparison

```
For the function at 0x401000, show me the HLIL, MLIL, and LLIL representations so I can understand the optimization levels.
```

**Tools invoked:** `get_il` (with different view parameters)

### Assembly Review

```
Get the assembly code for the authentication function and identify any anti-debugging checks.
```

**Tools invoked:** `fetch_disassembly`, `search_functions_by_name`

**Sources:** [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:319-341](), [bridge/binja_mcp_bridge.py:343-356]()

## Type System Prompts

### Structure Definition

```
I found a struct at 0x403000 that looks like a config structure. It has a 4-byte magic, 2-byte version, and then file paths. Define this as a C struct named "Config".
```

**Tools invoked:** `hexdump_address`, `define_types`, `get_data_decl`

### Type Application

```
The function at 0x401500 takes a pointer to a network packet. Set its prototype to "int process_packet(PacketHeader* pkt, size_t len)".
```

**Tools invoked:** `set_function_prototype`

### Type Discovery

```
List all user-defined structs that contain a field named "callback" or "handler". For each, show where the struct is used.
```

**Tools invoked:** `list_local_types`, `search_types`, `get_xrefs_to_type`

### Enum Analysis

```
Find the enum named "ErrorCode" and show me everywhere in the code that uses its values.
```

**Tools invoked:** `get_type_info`, `get_xrefs_to_enum`

**Sources:** [bridge/binja_mcp_bridge.py:237-249](), [bridge/binja_mcp_bridge.py:710-729](), [bridge/binja_mcp_bridge.py:770-782]()

## Data Inspection Prompts

### Hexdump Analysis

```
Hexdump 256 bytes starting at 0x404000. If there are patterns, define them as data variables with appropriate types.
```

**Tools invoked:** `hexdump_address`, `get_data_decl`, `rename_data`

### Data Variable Inspection

```
Show me all defined data variables in the .data section. For each one that looks like a string table or config, show the full hexdump.
```

**Tools invoked:** `list_data_items`, `list_segments`, `hexdump_data`

### Number Conversion

```
Convert the value 0x41424344 to all representations (little/big endian, as string, as decimal). Do NOT compute this yourself - use the conversion tool.
```

**Tools invoked:** `convert_number`

**Sources:** [bridge/binja_mcp_bridge.py:260-268](), [bridge/binja_mcp_bridge.py:271-279](), [bridge/binja_mcp_bridge.py:682-694]()

## Cross-Reference Analysis Prompts

### Code Reference Tracking

```
Find all code references to the address 0x405000. For each reference, show the function name and decompile a few lines of context.
```

**Tools invoked:** `get_xrefs_to`, `function_at`, `decompile_function`

### Field Usage Analysis

```
For the struct "FileHeader", find all places where the "signature" field is accessed. Show the surrounding code for each access.
```

**Tools invoked:** `get_xrefs_to_field`, `decompile_function`

### Type Propagation

```
Find everywhere the type "ConnectionInfo" is used - as globals, parameters, or local variables. Show which functions work with this type.
```

**Tools invoked:** `get_xrefs_to_type`, `get_type_info`

**Sources:** [bridge/binja_mcp_bridge.py:629-634](), [bridge/binja_mcp_bridge.py:637-641](), [bridge/binja_mcp_bridge.py:651-656]()

## Tool-to-Task Mapping

```mermaid
graph LR
    subgraph "Reconnaissance Tasks"
        T1["Identify entry points"]
        T2["Survey imports/exports"]
        T3["Find interesting strings"]
        T4["Map memory layout"]
    end
    
    subgraph "Analysis Tasks"
        T5["Understand function logic"]
        T6["Track data flow"]
        T7["Identify algorithms"]
        T8["Find vulnerabilities"]
    end
    
    subgraph "Type System Tasks"
        T9["Define structures"]
        T10["Set prototypes"]
        T11["Track type usage"]
    end
    
    subgraph "Annotation Tasks"
        T12["Rename functions"]
        T13["Rename variables"]
        T14["Add comments"]
        T15["Document findings"]
    end
    
    T1 --> get_entry_points
    T2 --> list_imports
    T2 --> list_exports
    T3 --> list_all_strings
    T3 --> list_strings_filter
    T4 --> list_segments
    T4 --> list_sections
    
    T5 --> decompile_function
    T5 --> get_il
    T6 --> get_xrefs_to
    T7 --> fetch_disassembly
    T8 --> search_functions_by_name
    
    T9 --> define_types
    T9 --> declare_c_type
    T10 --> set_function_prototype
    T11 --> get_xrefs_to_type
    T11 --> get_xrefs_to_field
    
    T12 --> rename_function
    T13 --> rename_single_variable
    T13 --> rename_multi_variables
    T14 --> set_comment
    T14 --> set_function_comment
    T15 --> set_function_comment
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Annotation and Documentation Prompts

### Systematic Renaming

```
Analyze all functions in the binary. For each one, determine its purpose and rename it using a descriptive name with a "app_" prefix. Do NOT rename library functions or the main function.
```

**Tools invoked:** `list_methods`, `decompile_function`, `rename_function`

### Variable Renaming

```
In the function "parse_config", rename all local variables to meaningful names based on their usage. Use the batch rename tool for efficiency.
```

**Tools invoked:** `decompile_function`, `rename_multi_variables`

### Comprehensive Documentation

```
For the crypto_init function: (1) decompile it, (2) add inline comments at key operations, (3) add a function comment summarizing what it initializes, (4) rename all variables, (5) if it uses any structs, define proper types for them.
```

**Tools invoked:** `decompile_function`, `set_comment`, `set_function_comment`, `rename_multi_variables`, `define_types`

**Sources:** [bridge/binja_mcp_bridge.py:358-362](), [bridge/binja_mcp_bridge.py:177-188](), [bridge/binja_mcp_bridge.py:191-234]()

## Advanced Analysis Workflows

### CTF Challenge Analysis (Comprehensive)

```txt
You're the best CTF player in the world. Please solve this reversing CTF challenge in the <folder_name> folder using Binary Ninja. Rename ALL the functions and variables during your analysis process (except for main function) so I can better read the code. Write a python solve script if you need. Also, if you need to create structs or anything, please go ahead. Reverse the code like a human reverser so that I can read the decompiled code that was analyzed by you.
```

**Typical tool sequence:**
1. `get_entry_points`, `list_methods` - understand program structure
2. `decompile_function` - analyze main and key functions  
3. `list_strings` - find flag format or hints
4. `define_types` - create structs for complex data
5. `rename_function`, `rename_multi_variables` - improve readability
6. `set_comment` - document key algorithms
7. `get_xrefs_to` - trace flag processing

**Sources:** [README.md:100-104]()

### Malware Analysis (Structured)

```txt
Your task is to analyze an unknown file which is currently open in Binary Ninja. You can use the existing MCP server called "binary_ninja_mcp" to interact with the Binary Ninja instance and retrieve information, using the tools made available by this server. In general use the following strategy:

- Start from the entry point of the code
- If this function calls others, make sure to follow through the calls and analyze these functions as well to understand their context
- If more details are necessary, disassemble or decompile the function and add comments with your findings
- Inspect the decompilation and add comments with your findings to important areas of code
- Add a comment to each function with a brief summary of what it does
- Rename variables and function parameters to more sensible names
- Change the variable and argument types if necessary (especially pointer and array types)
- Change function names to be more descriptive, using vibe_ as prefix.
- NEVER convert number bases yourself. Use the convert_number MCP tool if needed!
- When you finish your analysis, report how long the analysis took
- At the end, create a report with your findings.
- Based only on these findings, make an assessment on whether the file is malicious or not.
```

**Typical tool sequence:**
1. `get_entry_points`, `list_imports` - identify suspicious APIs
2. `decompile_function` - analyze control flow
3. `get_xrefs_to` - track data/API usage
4. `list_strings` - find C2 URLs, registry keys
5. `set_function_comment` - document behaviors
6. `rename_function` - categorize functions (e.g., vibe_decrypt, vibe_persist)
7. `define_types` - model malware data structures
8. `convert_number` - decode constants without errors

**Sources:** [README.md:106-123]()

### Architecture-Specific Analysis

```
This is an x86-64 binary. List all available platforms, then create a function at 0x401234 using the linux-x86_64 platform. Analyze the calling convention and parameter passing.
```

**Tools invoked:** `list_platforms`, `make_function_at`, `decompile_function`

**Sources:** [bridge/binja_mcp_bridge.py:754-767](), [bridge/binja_mcp_bridge.py:732-751]()

## Multi-Binary Workflow Prompts

### Binary Comparison

```
I have two versions of the same binary open. List all binaries, then for each version: (1) select it, (2) decompile the main function, (3) list all imports. Compare the results to identify what changed.
```

**Tools invoked:** `list_binaries`, `select_binary`, `decompile_function`, `list_imports`

### Library vs Application Analysis

```
List all open binaries. Select the main executable, analyze its imports, then switch to the associated DLL and find which exports the main executable uses.
```

**Tools invoked:** `list_binaries`, `select_binary`, `list_imports`, `list_exports`, `get_xrefs_to`

**Sources:** [bridge/binja_mcp_bridge.py:546-596]()

## Prompt Anti-Patterns

| Anti-Pattern | Problem | Better Approach |
|-------------|---------|-----------------|
| "Convert 0x1234 to decimal" | LLM may compute incorrectly | "Use convert_number tool for 0x1234" |
| "Show me everything" | Overwhelming output | "List functions, then decompile main" |
| "Analyze this binary" | Too vague | "Find the authentication function and trace its inputs" |
| "Fix the types" | No specific target | "Set the prototype for parse_header to match the struct" |
| No file context with multiple binaries | Wrong binary analyzed | "Select challenge.exe, then decompile main" |

**Sources:** [README.md:119](), [bridge/binja_mcp_bridge.py:573-596]()

## Combining Tools in Prompts

```mermaid
graph TD
    Prompt["LLM Prompt:<br/>Analyze crypto in binary"]
    
    Prompt --> Step1["search_functions_by_name('crypt')"]
    Step1 --> Step2["decompile_function() for each"]
    Step2 --> Step3["get_xrefs_to() for constants"]
    Step3 --> Step4["hexdump_address() for tables"]
    Step4 --> Step5["set_comment() with findings"]
    Step5 --> Step6["rename_function() with algorithm"]
    
    Step1 --> F1["crypto_init"]
    Step1 --> F2["crypto_process"]
    Step1 --> F3["crypto_cleanup"]
    
    Step3 --> C1["0x403000: IV table"]
    Step3 --> C2["0x403100: Key material"]
    
    Step6 --> R1["aes_initialize"]
    Step6 --> R2["aes_encrypt_block"]
    Step6 --> R3["aes_free_context"]
```

**Sources:** [bridge/binja_mcp_bridge.py:526-534](), [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:629-634]()

## Tool Parameter Patterns

### Pagination Parameters

Many list functions support `offset` and `limit`/`count`:

```
List the first 50 strings (offset=0, count=50), then if interesting patterns appear, get the next batch (offset=50, count=50).
```

**Tools with pagination:** `list_methods`, `list_strings`, `list_local_types`, `search_types`, `list_data_items`

### Address Parameters

Address parameters accept hex (with 0x prefix) or decimal:

```
Get cross-references to 0x401000 and to decimal address 4198400 (same address).
```

**Tools with addresses:** `get_xrefs_to`, `hexdump_address`, `set_comment`, `make_function_at`, `function_at`

### Name vs Address

Many tools accept either name or address:

```
Decompile the function named "main" OR decompile the function at address 0x401000, whichever works.
```

**Dual-mode tools:** `decompile_function`, `get_il`, `set_function_prototype`, `make_function_at`

**Sources:** [bridge/binja_mcp_bridge.py:139-145](), [bridge/binja_mcp_bridge.py:319-341](), [bridge/binja_mcp_bridge.py:710-729]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs_for_llms/bn_docs_plugins.html](docs_for_llms/bn_docs_plugins.html)
- [plugin.json](plugin.json)

</details>



This page provides an overview of how to contribute to the Binary Ninja MCP project. It covers the repository structure, common development tasks, testing workflows, and contribution guidelines. For detailed information about specific development topics, see the child pages: [Development Setup](#9.1), [Plugin Architecture for Developers](#9.2), [Adding New MCP Tools](#9.3), and [Binary Ninja Plugin Development Reference](#9.4).

---

## Repository Structure

The Binary Ninja MCP repository is organized into three primary development areas, each representing a different layer of the system architecture.

```mermaid
graph TB
    Root["binary_ninja_mcp<br/>Repository Root"]
    
    PluginDir["plugin/<br/>Binary Ninja Plugin Layer"]
    PluginInit["__init__.py<br/>BinaryNinjaMCP"]
    PluginServer["mcp_server.py<br/>MCPServer"]
    PluginEndpoints["endpoints.py<br/>BinaryNinjaEndpoints"]
    PluginOps["operations.py<br/>BinaryOperations"]
    PluginConfig["config.py<br/>Config"]
    
    BridgeDir["bridge/<br/>MCP Bridge Layer"]
    BridgePy["binja_mcp_bridge.py<br/>FastMCP server + 64 tools"]
    
    ScriptsDir["scripts/<br/>Setup & Installation"]
    Installer["mcp_client_installer.py"]
    AutoSetup["auto_setup.py"]
    
    DocsDir["docs_for_llms/<br/>LLM Context Documentation"]
    
    ConfigFiles["Configuration Files"]
    PluginJSON["plugin.json<br/>Plugin Metadata"]
    ReqTxt["requirements.txt<br/>Python Dependencies"]
    
    Root --> PluginDir
    Root --> BridgeDir
    Root --> ScriptsDir
    Root --> DocsDir
    Root --> ConfigFiles
    
    PluginDir --> PluginInit
    PluginDir --> PluginServer
    PluginDir --> PluginEndpoints
    PluginDir --> PluginOps
    PluginDir --> PluginConfig
    
    BridgeDir --> BridgePy
    
    ScriptsDir --> Installer
    ScriptsDir --> AutoSetup
    
    ConfigFiles --> PluginJSON
    ConfigFiles --> ReqTxt
```

**Sources:** [README.md:20-25](), [plugin.json:1-21]()

### Key Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Plugin Entry Point | `plugin/__init__.py` | Initializes `BinaryNinjaMCP` class, manages server lifecycle, UI integration |
| HTTP Server | `plugin/mcp_server.py` | `MCPServer` class running on port 9009 |
| API Endpoints | `plugin/endpoints.py` | `BinaryNinjaEndpoints` class providing HTTP endpoint handlers |
| Core Operations | `plugin/operations.py` | `BinaryOperations` class implementing Binary Ninja API interactions |
| MCP Bridge | `bridge/binja_mcp_bridge.py` | FastMCP server exposing 64 tools to LLM clients |
| Client Installer | `scripts/mcp_client_installer.py` | Automated MCP client configuration |
| Auto Setup | `scripts/auto_setup.py` | Plugin installation hook for automatic client setup |

**Sources:** [README.md:20-25](), [plugin.json:1-21]()

---

## Development Areas

Contributors can enhance Binary Ninja MCP in several areas, depending on their interests and expertise.

```mermaid
graph LR
    Contribute["Contribution Areas"]
    
    Tools["MCP Tools<br/>bridge/binja_mcp_bridge.py"]
    Plugin["Plugin Features<br/>plugin/*.py"]
    Setup["Installation<br/>scripts/*.py"]
    Docs["Documentation<br/>docs_for_llms/"]
    
    ToolsDetail["Add new analysis capabilities<br/>Enhance existing tools<br/>Improve error handling"]
    PluginDetail["HTTP endpoints<br/>Binary operations<br/>UI integration"]
    SetupDetail["Client detection<br/>Configuration generation<br/>Cross-platform support"]
    DocsDetail["Usage examples<br/>API documentation<br/>LLM context"]
    
    Contribute --> Tools
    Contribute --> Plugin
    Contribute --> Setup
    Contribute --> Docs
    
    Tools --> ToolsDetail
    Plugin --> PluginDetail
    Setup --> SetupDetail
    Docs --> DocsDetail
```

**Sources:** [README.md:212-214]()

### Adding New MCP Tools

The most common contribution area is adding new MCP tools to expose additional Binary Ninja capabilities. Each tool in [bridge/binja_mcp_bridge.py]() corresponds to an HTTP endpoint in [plugin/endpoints.py]() and often requires new methods in [plugin/operations.py](). See [Adding New MCP Tools](#9.3) for detailed guidance.

### Enhancing Plugin Features

Core plugin enhancements involve modifying [plugin/mcp_server.py](), [plugin/endpoints.py](), or [plugin/operations.py](). This includes adding new HTTP endpoints, improving multi-binary management, or extending Binary Ninja API integration.

### Improving Installation and Setup

The automated setup system in [scripts/auto_setup.py]() and [scripts/mcp_client_installer.py]() can be enhanced to support additional MCP clients, improve cross-platform compatibility, or add more robust error handling.

### Documentation Contributions

Documentation improvements help both human developers and LLM clients understand the system. The [docs_for_llms/]() directory contains context documentation for LLM clients, while code comments and docstrings benefit human maintainers.

**Sources:** [README.md:212-214]()

---

## Development Setup Overview

Before contributing, you need a working development environment with Binary Ninja installed and the plugin source code available for modification. The development setup process includes:

1. Cloning the repository
2. Installing Binary Ninja (Commercial or Ultimate for testing automation)
3. Setting up the plugin for development (symlink or manual install)
4. Installing Python dependencies
5. Configuring your IDE or editor

See [Development Setup](#9.1) for complete step-by-step instructions, including IDE configuration for debugging and hot-reloading techniques.

**Sources:** [README.md:27-91](), [docs_for_llms/bn_docs_plugins.html:2633-2641]()

---

## Understanding the Codebase

The system follows a three-tier architecture where each tier has distinct responsibilities. Understanding this architecture is essential for effective contributions.

```mermaid
graph TB
    subgraph "Tier 1: LLM Clients"
        Clients["MCP Clients<br/>Cline, Claude, Cursor, etc."]
    end
    
    subgraph "Tier 2: MCP Bridge"
        BridgeFile["binja_mcp_bridge.py"]
        FastMCP["FastMCP Framework"]
        Tools["64 Tool Definitions"]
        
        BridgeFile --> FastMCP
        BridgeFile --> Tools
    end
    
    subgraph "Tier 3: Binary Ninja Plugin"
        PluginInit2["__init__.py<br/>BinaryNinjaMCP"]
        ServerClass["mcp_server.py<br/>MCPServer<br/>localhost:9009"]
        EndpointsClass["endpoints.py<br/>BinaryNinjaEndpoints"]
        OpsClass["operations.py<br/>BinaryOperations"]
        
        PluginInit2 -->|creates| ServerClass
        ServerClass -->|uses| EndpointsClass
        EndpointsClass -->|delegates to| OpsClass
        OpsClass -->|calls| BNAPI["Binary Ninja API"]
    end
    
    Clients -->|MCP JSON-RPC| BridgeFile
    Tools -->|HTTP requests| ServerClass
    
    style BridgeFile fill:#f9f9f9
    style ServerClass fill:#f9f9f9
    style EndpointsClass fill:#f9f9f9
    style OpsClass fill:#f9f9f9
```

**Sources:** [README.md:20-25]()

### Request Processing Flow

Understanding how a request flows through the system helps identify where to make changes:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Bridge as binja_mcp_bridge.py<br/>FastMCP Tool
    participant Server as mcp_server.py<br/>MCPServer.do_GET/POST
    participant Endpoints as endpoints.py<br/>BinaryNinjaEndpoints
    participant Ops as operations.py<br/>BinaryOperations
    participant BN as Binary Ninja API
    
    Client->>Bridge: tool_name(args)
    Bridge->>Bridge: _call_server_http(endpoint, params)
    Bridge->>Server: GET/POST /endpoint?params
    Server->>Server: parse_path(), parse query
    Server->>Endpoints: method(param1, param2)
    Endpoints->>Ops: helper_method()
    Ops->>BN: bv.get_function_at()
    BN-->>Ops: Function object
    Ops-->>Endpoints: formatted result
    Endpoints-->>Server: JSON response
    Server-->>Bridge: HTTP response
    Bridge-->>Client: MCP response
```

**Sources:** [README.md:20-25]()

For detailed architectural information, including class relationships and design patterns, see [Plugin Architecture for Developers](#9.2).

---

## Common Development Tasks

### Adding a New MCP Tool

To add a new MCP tool that exposes Binary Ninja functionality:

1. **Define the tool in bridge layer** ([bridge/binja_mcp_bridge.py]())
   - Add `@mcp.tool()` decorated function
   - Implement `_call_server_http()` call to corresponding endpoint

2. **Add HTTP endpoint in plugin** ([plugin/endpoints.py]())
   - Add method to `BinaryNinjaEndpoints` class
   - Parse parameters, call `BinaryOperations` methods
   - Format response as JSON

3. **Implement core logic** ([plugin/operations.py]())
   - Add method to `BinaryOperations` class if needed
   - Use Binary Ninja API to perform operation
   - Handle errors and edge cases

See [Adding New MCP Tools](#9.3) for complete walkthrough with examples.

**Sources:** [README.md:129-181]()

### Modifying HTTP Endpoints

The HTTP server in [plugin/mcp_server.py:1-200]() handles all HTTP requests. The `MCPServer` class extends `http.server.BaseHTTPRequestHandler` and routes requests to `BinaryNinjaEndpoints` methods.

To modify endpoint behavior:

1. Locate the handler method in [plugin/endpoints.py]()
2. Modify parameter parsing, operation calls, or response formatting
3. Test with both direct HTTP requests and MCP bridge calls

Example endpoint structure:
```python
def endpoint_method(self, param1, param2=None):
    """Handler for /endpoint_name"""
    try:
        # Parse and validate parameters
        # Call BinaryOperations methods
        result = self.operations.some_operation(param1, param2)
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}
```

**Sources:** [README.md:182-210]()

### Extending BinaryOperations

The `BinaryOperations` class in [plugin/operations.py]() provides the core Binary Ninja API interactions. When adding new functionality:

1. Add method to `BinaryOperations` class
2. Use `self.current_view` to access the active `BinaryView`
3. Handle cases where no binary is loaded
4. Implement proper error handling
5. Document parameters and return values

Common patterns in `BinaryOperations`:
- Multi-binary management via `register_binary_view()`, `select_binary()`, `list_binaries()`
- Function lookup via `get_function_by_name_or_address()`
- Type system access via `current_view.types`
- String and data variable enumeration

**Sources:** [README.md:129-181]()

---

## Testing Your Changes

### Local Testing Workflow

```mermaid
graph TB
    Edit["Edit Source Code"]
    Reload["Reload Plugin in Binary Ninja"]
    Test["Test via MCP Client or HTTP"]
    Debug["Debug if Needed"]
    Verify["Verify All Use Cases"]
    
    Edit --> Reload
    Reload --> Test
    Test --> Debug
    Debug --> Edit
    Test --> Verify
    Verify -->|Issues Found| Edit
    Verify -->|Success| Commit["Commit Changes"]
    
    style Edit fill:#f9f9f9
    style Test fill:#f9f9f9
    style Verify fill:#f9f9f9
```

**Sources:** [docs_for_llms/bn_docs_plugins.html:2633-2641]()

### Testing Methods

| Method | Use Case | Setup Required |
|--------|----------|----------------|
| Python Console Reload | Quick iteration on Python code | `import importlib; importlib.reload(module)` |
| HTTP Direct | Test endpoints without MCP client | `curl http://localhost:9009/endpoint` |
| MCP Client | End-to-end testing | MCP client configured and running |
| Binary Ninja Headless | Automated testing | Commercial/Ultimate license |

### Hot-Reloading Plugin Code

For rapid development, use the following pattern in Binary Ninja's Python console:

```python
import plugin.operations
import importlib
importlib.reload(plugin.operations)
# Test your changes
```

Note: Some plugin types (Architectures, BinaryViews) cannot be reloaded during a running session and require Binary Ninja restart.

**Sources:** [docs_for_llms/bn_docs_plugins.html:2633-2641]()

### Testing HTTP Endpoints Directly

Test endpoints without going through the MCP bridge:

```bash
# Example: Test decompile endpoint
curl "http://localhost:9009/decompile?name=main"

# Example: Test with POST data
curl -X POST "http://localhost:9009/defineTypes" \
  -H "Content-Type: application/json" \
  -d '{"type_string": "struct MyStruct { int x; int y; };"}'
```

**Sources:** [README.md:182-210]()

### Testing with MCP Clients

End-to-end testing requires:
1. Binary Ninja running with plugin loaded
2. MCP server started (green status indicator)
3. MCP client configured and connected
4. Binary loaded in Binary Ninja

Test by prompting the LLM client to use Binary Ninja MCP tools.

**Sources:** [README.md:92-123]()

---

## Contribution Process

### Workflow Overview

```mermaid
graph LR
    Fork["Fork Repository"]
    Clone["Clone Your Fork"]
    Branch["Create Feature Branch"]
    Develop["Develop & Test"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Develop
    Review -->|Approved| Merge
```

**Sources:** [README.md:212-214]()

### Submission Guidelines

1. **Fork and Clone**: Fork the repository on GitHub and clone your fork locally

2. **Create Branch**: Create a descriptive feature branch
   ```bash
   git checkout -b feature/add-symbol-search-tool
   ```

3. **Develop**: Make your changes following the code structure patterns

4. **Test**: Verify your changes work correctly using local testing methods

5. **Commit**: Write clear commit messages describing your changes
   ```bash
   git commit -m "Add symbol search MCP tool and endpoint"
   ```

6. **Push**: Push your branch to your fork
   ```bash
   git push origin feature/add-symbol-search-tool
   ```

7. **Pull Request**: Create a pull request on GitHub with:
   - Clear description of changes
   - Explanation of testing performed
   - Any relevant issue numbers

**Sources:** [README.md:212-214]()

### Code Style and Standards

- Follow existing code organization patterns
- Use descriptive variable and function names
- Add docstrings to new functions and classes
- Handle errors gracefully with appropriate error messages
- Test edge cases (no binary loaded, invalid parameters, etc.)

### What to Include in Pull Requests

- **Description**: Explain what changes were made and why
- **Testing**: Describe how you tested the changes
- **Documentation**: Update README.md if adding new tools
- **Examples**: Provide usage examples for new features

**Sources:** [README.md:212-214]()

---

## Development Resources

### Binary Ninja Plugin Development

For general Binary Ninja plugin development information beyond the scope of this project, see [Binary Ninja Plugin Development Reference](#9.4). This includes:

- Binary Ninja API documentation
- Plugin architecture concepts
- UI plugin development
- Native plugin development
- Binary Ninja specific debugging techniques

**Sources:** [docs_for_llms/bn_docs_plugins.html:2610-2939]()

### MCP Protocol Resources

- [FastMCP Documentation](https://github.com/jlowin/fastmcp) - Framework used by the bridge layer
- [MCP Specification](https://modelcontextprotocol.io/) - Official Model Context Protocol specification

### Project-Specific Documentation

- [README.md]() - Installation, usage, and capabilities reference
- [plugin.json]() - Plugin metadata and configuration
- Child pages of this section provide detailed development guides

**Sources:** [README.md:1-214]()

---

## Getting Help

When developing Binary Ninja MCP:

- **Issues**: Check existing GitHub issues or create a new one
- **Questions**: Review the README.md and related wiki pages first
- **Code Examples**: Look at existing MCP tools in [bridge/binja_mcp_bridge.py]() for patterns
- **Binary Ninja Help**: Refer to [Binary Ninja Plugin Development Reference](#9.4)

**Sources:** [README.md:212-214]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This page explains how to set up a development environment for working on the Binary Ninja MCP plugin. It covers repository setup, dependency installation, plugin linking, and development workflows. For information about the plugin's internal architecture, see [Plugin Architecture for Developers](#9.2). For end-user installation instructions, see [Installing the Plugin](#2.2).

## Purpose and Scope

This document guides developers through:
- Cloning and understanding the repository structure
- Setting up Python virtual environments for development
- Linking the plugin to Binary Ninja in development mode
- Testing components individually and in integration
- Development workflows for efficient iteration

## Prerequisites

Before setting up the development environment, ensure you have:

| Requirement | Version/Details |
|-------------|-----------------|
| Binary Ninja | Version 4000+ (as specified in [plugin.json:20]()) |
| Python | 3.12 or higher (as specified in [README.md:30]()) |
| Git | For cloning the repository |
| Text Editor/IDE | VSCode, PyCharm, or similar |

**Sources**: [README.md:27-31](), [plugin.json:20]()

## Repository Structure

The repository is organized into distinct components that correspond to the three-tier architecture:

```mermaid
graph TB
    subgraph "Repository Root"
        PluginDir["plugin/<br/>(Binary Ninja Plugin)"]
        BridgeDir["bridge/<br/>(MCP Bridge)"]
        ScriptsDir["scripts/<br/>(Setup Tools)"]
        ImagesDir["images/<br/>(Documentation)"]
        RootFiles["Root Files<br/>README.md, plugin.json, .gitignore"]
    end
    
    subgraph "plugin/ Contents"
        PluginInit["__init__.py<br/>BinaryNinjaMCP class"]
        PluginServer["mcp_server.py<br/>MCPServer class"]
        PluginEndpoints["endpoints.py<br/>BinaryNinjaEndpoints"]
        PluginOps["operations.py<br/>BinaryOperations"]
        PluginConfig["config.py<br/>Config class"]
    end
    
    subgraph "bridge/ Contents"
        BridgeMCP["binja_mcp_bridge.py<br/>FastMCP server, 64 tools"]
    end
    
    subgraph "scripts/ Contents"
        Installer["mcp_client_installer.py<br/>CLI installer"]
        AutoSetup["auto_setup.py<br/>Auto-configuration"]
    end
    
    subgraph "Generated/Ignored"
        Venv[".venv/<br/>Virtual environment"]
        Sentinel[".mcp_auto_setup_done<br/>Setup marker"]
        Pycache["__pycache__/<br/>Compiled Python"]
    end
    
    PluginDir --> PluginInit
    PluginDir --> PluginServer
    PluginDir --> PluginEndpoints
    PluginDir --> PluginOps
    PluginDir --> PluginConfig
    
    BridgeDir --> BridgeMCP
    
    ScriptsDir --> Installer
    ScriptsDir --> AutoSetup
    
    RootFiles -.->|Creates| Venv
    RootFiles -.->|Ignored by| Pycache
    AutoSetup -.->|Creates| Sentinel
```

**Key Directories**:
- `plugin/`: Binary Ninja plugin code (Tier 3 in architecture)
- `bridge/`: MCP bridge server (Tier 2 in architecture)
- `scripts/`: Installation and setup utilities
- `images/`: Documentation assets

**Generated Files** (listed in [.gitignore:1-28]()):
- `.venv/`: Virtual environment for the bridge
- `.mcp_auto_setup_done`: Sentinel file indicating setup completion
- `__pycache__/`: Python bytecode cache

**Sources**: [.gitignore:1-28](), [README.md:20-26]()

## Setting Up the Development Environment

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/fosdickio/binary_ninja_mcp.git
cd binary_ninja_mcp
```

### Step 2: Understand the Virtual Environment Strategy

The project uses a virtual environment specifically for the MCP bridge component. This isolation ensures that bridge dependencies don't conflict with Binary Ninja's plugin environment.

```mermaid
graph LR
    subgraph "Binary Ninja Process"
        BNPython["Binary Ninja's<br/>Python Environment"]
        Plugin["Plugin Code<br/>plugin/*.py"]
    end
    
    subgraph "Separate Process"
        VenvPython[".venv/bin/python3"]
        Bridge["Bridge Code<br/>bridge/binja_mcp_bridge.py"]
        FastMCP["FastMCP<br/>Dependencies"]
    end
    
    subgraph "MCP Clients"
        Cline["Cline"]
        Claude["Claude Desktop"]
        Others["Others..."]
    end
    
    BNPython --> Plugin
    Plugin -->|HTTP localhost:9009| Bridge
    
    VenvPython --> Bridge
    VenvPython --> FastMCP
    
    Cline -->|MCP Protocol| Bridge
    Claude -->|MCP Protocol| Bridge
    Others -->|MCP Protocol| Bridge
```

**Why Separate Environments?**
- The plugin runs inside Binary Ninja's embedded Python environment
- The bridge runs as a separate process with its own dependencies (FastMCP, httpx, etc.)
- This separation prevents dependency conflicts and allows independent updates

**Sources**: [README.md:80-91]()

### Step 3: Create the Bridge Virtual Environment

The bridge requires a virtual environment with its dependencies:

```bash
# From repository root
python3 -m venv .venv

# Activate the virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install bridge dependencies
pip install -r requirements.txt
```

The `requirements.txt` should contain dependencies for the FastMCP bridge (not shown in provided files, but typically includes `fastmcp`, `httpx`, etc.).

**Verification**: After installation, verify the environment:

```bash
which python3  # Should point to .venv/bin/python3
python3 -c "import fastmcp; print('FastMCP installed')"
```

**Sources**: [README.md:80-91](), [.gitignore:10]()

## Plugin Development Setup

### Linking to Binary Ninja

The plugin must be accessible from Binary Ninja's plugin directory. Use one of these approaches:

#### Option A: Symbolic Link (Recommended for Development)

```bash
# Find your Binary Ninja plugins directory
# Default locations:
# macOS: ~/Library/Application Support/Binary Ninja/plugins/
# Linux: ~/.binaryninja/plugins/
# Windows: %APPDATA%\Binary Ninja\plugins\

# Create symbolic link
ln -s /path/to/binary_ninja_mcp "/path/to/Binary Ninja/plugins/repositories/community/plugins/fosdickio_binary_ninja_mcp"
```

This allows you to edit code in the original repository location while Binary Ninja loads it from the plugins directory.

#### Option B: Direct Copy (Alternative)

```bash
# Copy entire repository to plugins directory
cp -r /path/to/binary_ninja_mcp "/path/to/Binary Ninja/plugins/repositories/community/plugins/fosdickio_binary_ninja_mcp"
```

With this method, you must recopy after making changes.

**Plugin Metadata**: Binary Ninja uses [plugin.json:1-21]() to identify and load the plugin:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "Binary Ninja MCP" | Display name in Plugin Manager |
| `type` | `["core", "binaryview", "architecture", "helper"]` | Plugin capabilities |
| `api` | `["python3"]` | Uses Python 3 API |
| `platforms` | `["Darwin", "Windows", "Linux"]` | Supported operating systems |
| `minimumbinaryninjaversion` | `4000` | Minimum Binary Ninja version |

**Sources**: [plugin.json:1-21](), [README.md:49-61]()

### Development Mode Configuration

During development, you may want to skip the auto-setup process to avoid modifying MCP client configurations repeatedly:

```bash
# Create sentinel file to skip auto-setup
touch .mcp_auto_setup_done
```

This prevents [scripts/auto_setup.py]() from running when Binary Ninja loads the plugin. The sentinel file is listed in [.gitignore:28]() so it won't be committed.

**Sources**: [.gitignore:28]()

## Testing the Development Setup

### Testing the Plugin Loading

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant BN as Binary Ninja
    participant Plugin as Plugin Code
    participant Server as MCPServer
    
    Dev->>BN: Start Binary Ninja
    BN->>Plugin: Load from plugins directory
    Plugin->>Plugin: Check .mcp_auto_setup_done
    Plugin->>Plugin: Initialize BinaryNinjaMCP
    Plugin->>Server: Create MCPServer instance
    Server->>Server: Bind to localhost:9009
    Plugin->>BN: Register UI button
    BN-->>Dev: Show status indicator
    
    Dev->>BN: Click status button
    BN->>Plugin: Toggle server state
    Plugin->>Server: start() or stop()
    Server-->>Dev: Status updates in console
```

**Verification Steps**:

1. **Start Binary Ninja**: Launch the application
2. **Check Console Output**: Open the Binary Ninja console (View > Log) for plugin loading messages
3. **Locate Status Button**: Look for the MCP server status indicator in the bottom-left corner
4. **Load a Binary**: Open any binary file to trigger BinaryView creation
5. **Start Server**: Click the status button to start the MCP server

**Expected Console Output**:
```
[BinaryNinjaMCP] Plugin loaded
[BinaryNinjaMCP] Server starting on localhost:9009
[BinaryNinjaMCP] Server started successfully
```

**Sources**: [README.md:92-96]()

### Testing HTTP Endpoints Directly

With the server running, test endpoints using `curl` or similar tools:

```bash
# Test health endpoint
curl http://localhost:9009/health

# List entry points (requires binary loaded)
curl http://localhost:9009/entryPoints

# List available binaries
curl http://localhost:9009/binaries

# Get decompilation (example with 'main' function)
curl "http://localhost:9009/decompile?name=main"
```

For a complete list of HTTP endpoints, see [HTTP API Reference](#5).

**Sources**: [README.md:183-210]()

### Testing the MCP Bridge

Test the bridge component independently:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run bridge with test MCP client
cd bridge
python3 binja_mcp_bridge.py
```

The bridge will attempt to connect to `localhost:9009`. With the Binary Ninja plugin running and a binary loaded, you should see MCP protocol communication.

**Sources**: [README.md:80-91]()

## Development Workflow

### Making Changes and Reloading

```mermaid
graph TD
    EditCode["Edit Python Files"]
    SaveFiles["Save Changes"]
    StopServer["Stop MCP Server<br/>(if running)"]
    ReloadPlugin["Reload Plugin<br/>Plugins > Reload"]
    StartServer["Start MCP Server"]
    Test["Test Changes"]
    
    EditCode --> SaveFiles
    SaveFiles --> StopServer
    StopServer --> ReloadPlugin
    ReloadPlugin --> StartServer
    StartServer --> Test
    Test -->|Issues Found| EditCode
    Test -->|Success| Done["Done"]
```

**Workflow Steps**:

1. **Edit Code**: Modify files in `plugin/` or `bridge/`
2. **Save Files**: Ensure all changes are saved
3. **Stop Server**: Click status button to stop (if running)
4. **Reload Plugin**: Use Binary Ninja's `Plugins > Reload All Plugins` or restart Binary Ninja
5. **Start Server**: Click status button to start
6. **Test Changes**: Verify through console output, HTTP requests, or MCP client

**Hot Reload Limitations**:
- Binary Ninja does not automatically reload plugins on file changes
- Changes to `plugin.json` require a full restart
- Python bytecode cache may need clearing (`rm -rf __pycache__`)

**Sources**: [.gitignore:2-3]()

### Testing Individual Components

The system's three-tier architecture allows testing components in isolation:

| Component | How to Test | Independence |
|-----------|-------------|--------------|
| **BinaryOperations** | Write unit tests calling methods directly | Requires Binary Ninja API and loaded BinaryView |
| **MCPServer** | Test HTTP endpoints with `curl` | Requires BinaryOperations |
| **MCP Bridge** | Run bridge script with mock HTTP server | Independent of Binary Ninja |

**Testing BinaryOperations**:
```python
# Example test script (run inside Binary Ninja's Python console)
from plugin.operations import BinaryOperations
ops = BinaryOperations()
# Requires a binary to be open
ops.register_view(bv)
result = ops.list_functions()
print(result)
```

**Testing MCPServer**:
- Start server manually
- Use HTTP client libraries or command-line tools
- Check responses against expected formats

**Testing MCP Bridge**:
- Create a mock HTTP server that returns expected responses
- Run bridge and verify MCP protocol compliance
- Test with actual MCP clients

**Sources**: [README.md:20-26]()

### Debugging Tips

**Python Console Access**:
- Binary Ninja provides a Python console (View > Python Console)
- Access plugin objects: `import plugin; print(plugin.mcp_plugin)`

**Logging**:
- Add print statements for console output
- Binary Ninja's log appears in console and log view
- Use `binaryninja.log_info()`, `log_warn()`, `log_error()` for proper logging

**Network Debugging**:
- Verify port 9009 is not in use: `lsof -i :9009` (macOS/Linux) or `netstat -ano | findstr :9009` (Windows)
- Test HTTP endpoints directly with curl
- Monitor HTTP traffic with tools like Wireshark or Charles Proxy

**Common Issues**:
- **Plugin Not Loading**: Check console for import errors, verify Python 3.12+
- **Server Won't Start**: Check port availability, firewall settings
- **Bridge Connection Fails**: Verify server is running, check localhost connectivity
- **Auto-setup Runs Repeatedly**: Create `.mcp_auto_setup_done` sentinel file

**Sources**: [README.md:92-96](), [.gitignore:28]()

## File Structure Reference

Complete file tree for development:

```
binary_ninja_mcp/
├── plugin/                      # Binary Ninja Plugin (Tier 3)
│   ├── __init__.py              # BinaryNinjaMCP class, plugin entry point
│   ├── mcp_server.py            # MCPServer HTTP server implementation
│   ├── endpoints.py             # BinaryNinjaEndpoints API layer
│   ├── operations.py            # BinaryOperations core logic
│   └── config.py                # Config class for settings
├── bridge/                      # MCP Bridge (Tier 2)
│   └── binja_mcp_bridge.py      # FastMCP server with 64 tools
├── scripts/                     # Setup and Installation Tools
│   ├── mcp_client_installer.py  # CLI installer script
│   └── auto_setup.py            # Auto-configuration utility
├── images/                      # Documentation assets
├── plugin.json                  # Plugin metadata for Binary Ninja
├── README.md                    # User documentation
├── requirements.txt             # Bridge Python dependencies
├── .gitignore                   # Git ignore rules
├── .venv/                       # Virtual environment (generated, ignored)
└── .mcp_auto_setup_done         # Setup sentinel (generated, ignored)
```

**Sources**: [.gitignore:1-28](), [plugin.json:1-21](), [README.md:1-215]()

---

This completes the development setup guide. For information about the plugin's internal architecture and how to extend it, see [Plugin Architecture for Developers](#9.2). To add new MCP tools to the bridge, see [Adding New MCP Tools](#9.3).

---

# Page: Plugin Architecture for Developers

# Plugin Architecture for Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/__init__.py](plugin/__init__.py)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document describes the internal architecture of the Binary Ninja plugin component for developers who want to modify or extend the system. It covers the plugin's initialization flow, component structure, UI integration mechanisms, and multi-binary management system.

For information about adding new MCP tools to the bridge layer, see [Adding New MCP Tools](#9.3). For details on the HTTP API endpoints themselves, see [HTTP API Reference](#5). For the overall system architecture including the bridge and client layers, see [Architecture Deep Dive](#3).

---

## Plugin Entry Point and Initialization

The plugin's entry point is [`plugin/__init__.py`](). This module is loaded automatically by Binary Ninja's plugin manager when the application starts.

### Core Plugin Class

The `BinaryNinjaMCP` class ([plugin/__init__.py:11-73]()) is the main plugin controller. It instantiates two primary components:

| Component | Type | Purpose |
|-----------|------|---------|
| `self.config` | `Config` | Loads server configuration (host, port) |
| `self.server` | `MCPServer` | HTTP server instance that handles requests |

A singleton instance `plugin` is created at module level ([plugin/__init__.py:76]()) and used throughout the plugin lifecycle.

**Initialization Diagram: Component Instantiation**

```mermaid
graph TD
    BNPluginManager["Binary Ninja Plugin Manager"]
    InitModule["plugin/__init__.py module load"]
    BinaryNinjaMCP["BinaryNinjaMCP() instance"]
    Config["Config object"]
    MCPServer["MCPServer instance"]
    BinaryOps["BinaryOperations instance"]
    
    BNPluginManager -->|"loads"| InitModule
    InitModule -->|"creates singleton"| BinaryNinjaMCP
    BinaryNinjaMCP -->|"self.config = Config()"| Config
    BinaryNinjaMCP -->|"self.server = MCPServer(config)"| MCPServer
    MCPServer -->|"self.binary_ops = BinaryOperations(config)"| BinaryOps
    
    InitModule -->|"PluginCommand.register"| MenuCommands["Start/Stop menu items"]
    InitModule -->|"UIContext.registerNotification"| UINotif["_MCPMaxUINotification"]
```

Sources: [plugin/__init__.py:11-76]()

### Menu Command Registration

Two plugin commands are registered at module initialization ([plugin/__init__.py:670-679]()):

- `"MCP Server\\Start MCP Server"` → `plugin.start_server`
- `"MCP Server\\Stop MCP Server"` → `plugin.stop_server`

These appear in Binary Ninja's plugin menu and are always visible regardless of server state.

Sources: [plugin/__init__.py:670-679]()

---

## Component Architecture

The plugin follows a layered architecture where each component has a distinct responsibility.

**Component Layer Diagram**

```mermaid
graph TB
    subgraph "Plugin Layer (plugin/__init__.py)"
        BinaryNinjaMCP["BinaryNinjaMCP class"]
        UINotif["_MCPMaxUINotification"]
        StatusButton["_status_button (QPushButton)"]
        Timers["_indicator_timer<br/>_bv_monitor_timer"]
    end
    
    subgraph "Server Layer (plugin/server/)"
        MCPServer["MCPServer class<br/>(http_server.py)"]
        MCPRequestHandler["MCPRequestHandler<br/>(BaseHTTPRequestHandler)"]
    end
    
    subgraph "API Layer (plugin/api/)"
        BinaryNinjaEndpoints["BinaryNinjaEndpoints class<br/>(endpoints.py)"]
    end
    
    subgraph "Core Layer (plugin/core/)"
        BinaryOperations["BinaryOperations class<br/>(binary_operations.py)"]
        Config["Config/BinaryNinjaConfig<br/>(config.py)"]
    end
    
    subgraph "Binary Ninja API"
        BNCore["binaryninja module"]
        BinaryView["BinaryView objects"]
    end
    
    BinaryNinjaMCP -->|"owns"| MCPServer
    BinaryNinjaMCP -->|"reads"| Config
    UINotif -->|"callbacks to"| BinaryNinjaMCP
    StatusButton -->|"click triggers"| BinaryNinjaMCP
    Timers -->|"periodic calls to"| BinaryNinjaMCP
    
    MCPServer -->|"creates"| BinaryOperations
    MCPServer -->|"request handler instantiates"| MCPRequestHandler
    MCPRequestHandler -->|"creates on demand"| BinaryNinjaEndpoints
    MCPRequestHandler -->|"shares reference to"| BinaryOperations
    
    BinaryNinjaEndpoints -->|"delegates to"| BinaryOperations
    BinaryOperations -->|"calls"| BNCore
    BinaryOperations -->|"tracks/operates on"| BinaryView
```

Sources: [plugin/__init__.py:11-76](), [plugin/server/http_server.py:14-27](), [plugin/api/endpoints.py:7-9](), [plugin/core/binary_operations.py:12-20]()

### MCPServer (Server Layer)

The `MCPServer` class ([plugin/server/http_server.py]()) manages the HTTP server lifecycle. Key attributes:

- `self.binary_ops: BinaryOperations` - Core operations instance shared across requests
- `self.server: HTTPServer | None` - Python's `http.server.HTTPServer` instance
- `self.server_thread: Thread | None` - Daemon thread running the server

The server runs in a background daemon thread ([plugin/server/http_server.py:76-92]()) to avoid blocking Binary Ninja's UI thread.

Sources: [plugin/server/http_server.py:29-92]()

### MCPRequestHandler (Request Processing)

`MCPRequestHandler` ([plugin/server/http_server.py:14-28]()) extends `BaseHTTPRequestHandler` and processes individual HTTP requests. It has a class-level `binary_ops` reference set by the server, and creates a `BinaryNinjaEndpoints` instance on demand ([plugin/server/http_server.py:20-27]()).

Request routing occurs in `do_GET` ([plugin/server/http_server.py:223-1300]()) and `do_POST` ([plugin/server/http_server.py:1302-1700]()) methods, which parse URLs and dispatch to appropriate handlers.

Sources: [plugin/server/http_server.py:14-28](), [plugin/server/http_server.py:223-1700]()

### BinaryNinjaEndpoints (API Layer)

The `BinaryNinjaEndpoints` class ([plugin/api/endpoints.py:7-9]()) provides a clean interface between HTTP request handlers and core binary operations. Each method corresponds to one API endpoint and handles:

- Parameter validation
- Calling appropriate `BinaryOperations` methods
- Formatting results for JSON responses

Example methods: `get_status`, `list_binaries`, `select_binary`, `decompile_function`, `search_functions`.

Sources: [plugin/api/endpoints.py:7-738]()

### BinaryOperations (Core Layer)

`BinaryOperations` ([plugin/core/binary_operations.py:12-20]()) encapsulates all Binary Ninja API interactions. It maintains:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self._current_view` | `Optional[BinaryView]` | Currently active binary for operations |
| `self._views_by_id` | `dict[str, weakref.ReferenceType]` | Weak references to all open binaries |
| `self._id_by_filename` | `dict[str, str]` | Mapping of filenames to internal IDs |
| `self._next_view_id` | `int` | Auto-incrementing ID counter |

Sources: [plugin/core/binary_operations.py:12-20]()

---

## Server Lifecycle Management

### Starting the Server

The `start_server` method ([plugin/__init__.py:16-55]()) performs these steps:

1. **Validate BinaryView**: Requires an active binary to be open ([plugin/__init__.py:18-22]())
2. **Check for duplicate start**: Returns early if server already running ([plugin/__init__.py:24-35]())
3. **Set current view**: Assigns `self.server.binary_ops.current_view = bv` ([plugin/__init__.py:37]())
4. **Register view**: Tracks the binary in multi-binary registry ([plugin/__init__.py:38-41]())
5. **Start HTTP server**: Calls `self.server.start()` ([plugin/__init__.py:42]())
6. **Update UI**: Sets status indicator to running state ([plugin/__init__.py:48]())
7. **Clear stop flag**: Resets `_mcp_user_stopped` to allow future auto-starts ([plugin/__init__.py:43-44]())

**Server Start Flow**

```mermaid
sequenceDiagram
    participant User
    participant BinaryNinjaMCP as "BinaryNinjaMCP.start_server"
    participant MCPServer as "MCPServer.start"
    participant HTTPServer as "http.server.HTTPServer"
    participant Thread as "server_thread (daemon)"
    participant UI as "_set_status_indicator"
    
    User->>BinaryNinjaMCP: "start_server(bv)"
    BinaryNinjaMCP->>BinaryNinjaMCP: "validate bv is not None"
    BinaryNinjaMCP->>BinaryNinjaMCP: "check if already running"
    BinaryNinjaMCP->>BinaryNinjaMCP: "self.server.binary_ops.current_view = bv"
    BinaryNinjaMCP->>BinaryNinjaMCP: "register_view(bv)"
    BinaryNinjaMCP->>MCPServer: "self.server.start()"
    MCPServer->>HTTPServer: "HTTPServer(address, RequestHandler)"
    MCPServer->>Thread: "threading.Thread(target=serve_forever, daemon=True)"
    Thread->>Thread: "start()"
    MCPServer-->>BinaryNinjaMCP: "return"
    BinaryNinjaMCP->>UI: "_set_status_indicator(True)"
    BinaryNinjaMCP-->>User: "show popup: Server Started"
```

Sources: [plugin/__init__.py:16-55](), [plugin/server/http_server.py:63-92]()

### Stopping the Server

The `stop_server` method ([plugin/__init__.py:57-73]()) shuts down the server:

1. **Check if running**: Returns early with message if not running ([plugin/__init__.py:60-63]())
2. **Set stop flag**: Sets global `_mcp_user_stopped = True` to suppress auto-restart ([plugin/__init__.py:64-65]())
3. **Clear current view**: Sets `self.server.binary_ops.current_view = None` ([plugin/__init__.py:66]())
4. **Stop HTTP server**: Calls `self.server.stop()` which shuts down the server thread ([plugin/__init__.py:67]())
5. **Update UI**: Sets status indicator to stopped state ([plugin/__init__.py:69]())

Sources: [plugin/__init__.py:57-73]()

### Auto-start Mechanism

The plugin attempts auto-start when a BinaryView becomes available ([plugin/__init__.py:83-92]()). Auto-start is triggered by:

- `OnViewChange` notifications ([plugin/__init__.py:541-557]())
- `OnAfterOpenFile` notifications ([plugin/__init__.py:560-575]())
- Initial load if a BinaryView is already open ([plugin/__init__.py:619-651]())

Auto-start is **suppressed** when the global `_mcp_user_stopped` flag is `True` ([plugin/__init__.py:86-89]()), which persists until the user explicitly starts the server again. This prevents unwanted restarts after a manual stop.

Sources: [plugin/__init__.py:83-92](), [plugin/__init__.py:541-575]()

---

## UI Integration

### Status Indicator

The plugin displays a clickable status button in Binary Ninja's status bar showing server state as "🟢 MCP: Running" or "🔴 MCP: Stopped".

**Status Indicator Implementation**

The status button is a `QPushButton` stored in the module-level `_status_button` variable ([plugin/__init__.py:134]()):

```mermaid
graph LR
    StatusBar["Binary Ninja StatusBar"]
    Container["_status_container<br/>(QWidget with margins)"]
    Button["_status_button<br/>(QPushButton flat)"]
    
    StatusBar -->|"insertWidget(1)"| Container
    Container -->|"QHBoxLayout contains"| Button
    Button -->|"clicked signal"| ClickHandler["_on_click lambda"]
    ClickHandler -->|"toggles"| ServerState["plugin.start_server<br/>or<br/>plugin.stop_server"]
```

Sources: [plugin/__init__.py:134-267]()

#### Creation and Placement

The `_ensure_status_indicator` function ([plugin/__init__.py:162-267]()) creates the status button:

1. Obtains active `UIContext` and `mainWindow`
2. Creates a flat `QPushButton` with styling ([plugin/__init__.py:194-200]())
3. Wraps in a container `QWidget` with left margin equal to sidebar icon size ([plugin/__init__.py:203-211]())
4. Inserts at position 1 in status bar (not far-right) ([plugin/__init__.py:253-259]())
5. Connects click handler to toggle server state ([plugin/__init__.py:226-250]())

Sources: [plugin/__init__.py:162-267]()

#### Periodic Updates

Two timers ensure the status indicator remains visible and accurate:

| Timer | Interval | Purpose | Code Reference |
|-------|----------|---------|----------------|
| `_indicator_timer` | 500ms | Creates indicator shortly after UI loads, stops once created | [plugin/__init__.py:292-332]() |
| `_bv_monitor_timer` | 1000ms | Discovers open binaries and syncs registry | [plugin/__init__.py:363-522]() |

The indicator timer runs only during startup and stops itself after the button exists ([plugin/__init__.py:311-312]()). The BV monitor timer runs continuously when the server is active.

Sources: [plugin/__init__.py:292-332](), [plugin/__init__.py:363-522]()

### UI Context Notifications

The `_MCPMaxUINotification` class ([plugin/__init__.py:529-607]()) extends `UIContextNotification` to receive Binary Ninja UI events:

**UI Event Handling**

```mermaid
graph TD
    BNUISystem["Binary Ninja UI System"]
    MCPUINotif["_MCPMaxUINotification"]
    
    BNUISystem -->|"OnViewChange"| ViewChange["Ensure indicator<br/>Register BV<br/>Try autostart"]
    BNUISystem -->|"OnAfterOpenFile"| FileOpen["Ensure indicator<br/>Register BV<br/>Try autostart"]
    BNUISystem -->|"OnBeforeCloseFile"| FileClosing["Unregister by filename"]
    BNUISystem -->|"OnAfterCloseFile"| FileClosed["Force prune weakrefs"]
    BNUISystem -->|"OnContextOpen"| ContextOpen["Ensure indicator"]
    
    ViewChange -->|"calls"| MCPUINotif
    FileOpen -->|"calls"| MCPUINotif
    FileClosing -->|"calls"| MCPUINotif
    FileClosed -->|"calls"| MCPUINotif
    ContextOpen -->|"calls"| MCPUINotif
```

Sources: [plugin/__init__.py:529-607]()

Each notification method:

- Retrieves the active `BinaryView` via `_get_active_bv` helper ([plugin/__init__.py:530-539]())
- Ensures status indicator exists and is current
- Registers the BinaryView with `BinaryOperations` for multi-binary tracking
- Triggers auto-start if appropriate

The notification is registered with `UIContext.registerNotification` at module load ([plugin/__init__.py:608]()).

Sources: [plugin/__init__.py:529-608]()

---

## Multi-Binary View Management

The plugin supports working with multiple open binaries simultaneously. Clients can list all open binaries and select which one to operate on.

### BinaryView Tracking Data Structures

`BinaryOperations` maintains three data structures for multi-binary support ([plugin/core/binary_operations.py:16-20]()):

| Structure | Type | Purpose |
|-----------|------|---------|
| `_views_by_id` | `dict[str, weakref.ReferenceType]` | Maps internal ID strings to weak references of BinaryView objects |
| `_id_by_filename` | `dict[str, str]` | Maps absolute filenames to canonical internal IDs |
| `_current_view` | `Optional[BinaryView]` | The currently selected binary for operations |

**Weak references** are used so that closed BinaryViews are automatically garbage collected and don't prevent memory cleanup.

Sources: [plugin/core/binary_operations.py:16-20]()

### View Registration Flow

When a BinaryView is opened, it's registered via `_register_view` ([plugin/core/binary_operations.py:112-142]()):

**BinaryView Registration Logic**

```mermaid
flowchart TD
    Start["_register_view(bv)"]
    Prune["_prune_views()"]
    CheckExisting["Check if bv object<br/>already tracked"]
    ReuseID["Return existing ID"]
    GetFilename["Extract filename from bv.file.filename"]
    CheckFilename["Filename already<br/>mapped to ID?"]
    UpdateRef["Update weakref<br/>for existing ID"]
    NewID["Generate new ID:<br/>str(_next_view_id++)"]
    StoreRef["Store weakref.ref(bv)<br/>in _views_by_id"]
    MapFilename["Map filename to ID<br/>in _id_by_filename"]
    Return["Return ID"]
    
    Start --> Prune
    Prune --> CheckExisting
    CheckExisting -->|"Yes"| ReuseID
    CheckExisting -->|"No"| GetFilename
    GetFilename --> CheckFilename
    CheckFilename -->|"Yes"| UpdateRef
    CheckFilename -->|"No"| NewID
    UpdateRef --> Return
    NewID --> StoreRef
    StoreRef --> MapFilename
    MapFilename --> Return
    ReuseID --> Return
```

Sources: [plugin/core/binary_operations.py:112-142]()

Key behaviors:

- **Deduplication by object identity**: If the same BinaryView object is registered twice, the existing ID is reused ([plugin/core/binary_operations.py:116-122]())
- **Deduplication by filename**: If a new BinaryView has the same filename as a tracked one, the existing ID is reused and the weakref updated ([plugin/core/binary_operations.py:130-135]())
- **Auto-incrementing IDs**: New binaries get sequential integer IDs converted to strings ([plugin/core/binary_operations.py:137-138]())

### View Pruning

The `_prune_views` method ([plugin/core/binary_operations.py:83-110]()) removes dead weak references:

1. Iterates `_views_by_id` and attempts to dereference each weakref ([plugin/core/binary_operations.py:88-93]())
2. Keeps only alive references in new dicts ([plugin/core/binary_operations.py:94-104]())
3. Rebuilds `_id_by_filename` map from alive views ([plugin/core/binary_operations.py:98-102]())
4. Clears `_current_view` if it's no longer alive ([plugin/core/binary_operations.py:105-110]())

Pruning is called automatically before most multi-binary operations to ensure stale data is removed.

Sources: [plugin/core/binary_operations.py:83-110]()

### Listing and Selection

**Listing Open Binaries**

The `list_open_binaries` method ([plugin/core/binary_operations.py:184-224]()) returns a list of tracked binaries:

1. Calls `_prune_views` to remove closed views
2. Iterates `_views_by_id` and dereferences weakrefs
3. Deduplicates by filename using a seen set ([plugin/core/binary_operations.py:209-211]())
4. Sorts by filename for stable ordering ([plugin/core/binary_operations.py:221]())
5. Returns list of dicts with `id`, `filename`, and `active` fields ([plugin/core/binary_operations.py:222-224]())

Sources: [plugin/core/binary_operations.py:184-224]()

**Selecting a Binary**

The `select_view` method ([plugin/core/binary_operations.py:226-299]()) switches the active binary by ID, filename, or 1-based ordinal:

1. **Try internal ID lookup**: Direct key in `_views_by_id` ([plugin/core/binary_operations.py:236-242]())
2. **Try ordinal (1-based)**: If input is numeric, treat as index into sorted list ([plugin/core/binary_operations.py:244-257]())
3. **Try filename mapping**: Lookup in `_id_by_filename` ([plugin/core/binary_operations.py:259-267]())
4. **Try fuzzy filename match**: Iterate views and compare full path or basename ([plugin/core/binary_operations.py:268-286]())
5. **Update current_view**: Sets `self.current_view = vb` on success ([plugin/core/binary_operations.py:289]())

Returns selection info dict or `None` on failure.

Sources: [plugin/core/binary_operations.py:226-299]()

### BinaryView Discovery Timer

The `_bv_monitor_timer` ([plugin/__init__.py:363-522]()) runs every 1 second when the server is active. It discovers and registers BinaryViews that may have been opened without triggering UI notifications:

**BinaryView Discovery Process**

```mermaid
graph TB
    Timer["_bv_monitor_timer (1s)"]
    Discover["_discover_all_open_bvs(ops)"]
    Contexts["UIContext.allContexts()"]
    Frames["ViewFrames from contexts"]
    GetBV["getCurrentBinaryView() from frames"]
    Register["ops.register_view(bv)"]
    CheckCurrent["ops.current_view is None?"]
    AdoptActive["Set current_view to UI-active BV"]
    
    Timer -->|"timeout"| Discover
    Discover --> Contexts
    Contexts --> Frames
    Frames --> GetBV
    GetBV --> Register
    Register --> CheckCurrent
    CheckCurrent -->|"Yes"| AdoptActive
    CheckCurrent -->|"No"| Timer
    AdoptActive --> Timer
```

Sources: [plugin/__init__.py:363-522]()

The discovery function `_discover_all_open_bvs` ([plugin/__init__.py:377-456]()) uses multiple heuristics:

- Queries `UIContext.allContexts()` if available
- Falls back to `UIContext.activeContext()`
- Tries `getCurrentBinaryView()`, `getBinaryView()` on each frame
- Tries accessing `viewFrames`, `allViewFrames`, `frames` attributes

This defensive approach handles API variations across Binary Ninja versions.

Sources: [plugin/__init__.py:377-522]()

---

## Extension Points for Developers

### Adding New Binary Operations

To add a new operation that the HTTP API can expose:

1. **Add method to `BinaryOperations`** ([plugin/core/binary_operations.py]()): Implement the logic using Binary Ninja API
2. **Add method to `BinaryNinjaEndpoints`** ([plugin/api/endpoints.py]()): Create a wrapper that validates parameters and formats results
3. **Add route handler in `MCPRequestHandler`** ([plugin/server/http_server.py]()): Add URL pattern matching in `do_GET` or `do_POST` and call the endpoint method

Example pattern:

```python
# In BinaryOperations
def my_new_operation(self, param: str) -> List[str]:
    if not self._current_view:
        raise RuntimeError("No binary loaded")
    # Use self._current_view to access Binary Ninja API
    return results

# In BinaryNinjaEndpoints
def my_new_endpoint(self, param: str) -> Dict[str, Any]:
    try:
        results = self.binary_ops.my_new_operation(param)
        return {"results": results}
    except Exception as e:
        bn.log_error(f"Error in my_new_endpoint: {e}")
        return {"error": str(e)}

# In MCPRequestHandler.do_GET
elif path == "/myNewEndpoint":
    param = params.get("param")
    if not param:
        self._send_json_response({"error": "Missing param"}, 400)
        return
    self._send_json_response(self.endpoints.my_new_endpoint(param))
```

Sources: [plugin/core/binary_operations.py](), [plugin/api/endpoints.py](), [plugin/server/http_server.py]()

### Customizing UI Integration

The status indicator can be customized by modifying `_ensure_status_indicator` ([plugin/__init__.py:162-267]()):

- Change button text/emoji: Update strings at lines 219, 222, 278, 281
- Change position: Modify `insertWidget(1, ...)` to use different index
- Change styling: Update `setStyleSheet` calls with different CSS
- Add tooltips: Modify `setToolTip` call

To add new UI notifications, extend `_MCPMaxUINotification` with additional methods matching Binary Ninja's `UIContextNotification` interface.

Sources: [plugin/__init__.py:162-267](), [plugin/__init__.py:529-607]()

### Modifying Auto-start Behavior

Auto-start logic is in `_try_autostart_for_bv` ([plugin/__init__.py:83-92]()). To customize:

- Disable auto-start: Remove calls to `_try_autostart_for_bv` from notification handlers
- Condition on settings: Add checks before calling `plugin.start_server(bv)`
- Delay auto-start: Wrap in a `QTimer.singleShot` call with delay

The `_mcp_user_stopped` flag ([plugin/__init__.py:8]()) controls suppression. You can add additional conditions by checking settings or binary properties before allowing auto-start.

Sources: [plugin/__init__.py:8](), [plugin/__init__.py:83-92]()

### Working with BinaryView Lifecycle

To hook into BinaryView open/close events beyond what the plugin already does:

Binary Ninja provides global callbacks via `BinaryViewType`:

- `add_binaryview_initial_analysis_completion_event` ([plugin/__init__.py:706]())
- `add_binaryview_finalized_event` ([plugin/__init__.py:712]())

The plugin already registers these ([plugin/__init__.py:694-716]()) to track all opened views. Add additional logic to the `_on_bv_initial_analysis` callback function to perform custom actions on every binary open.

Sources: [plugin/__init__.py:694-716]()

---

## Request Processing Pipeline

Understanding how a request flows through the plugin helps when debugging or adding features.

**Complete Request Processing Flow**

```mermaid
sequenceDiagram
    participant Client as "MCP Bridge<br/>(binja_mcp_bridge.py)"
    participant HTTP as "HTTPServer<br/>(Python http.server)"
    participant Handler as "MCPRequestHandler<br/>do_GET/do_POST"
    participant Endpoints as "BinaryNinjaEndpoints"
    participant BinOps as "BinaryOperations"
    participant BN as "binaryninja.BinaryView"
    
    Client->>HTTP: "GET /decompile?name=main"
    HTTP->>Handler: "instantiate MCPRequestHandler"
    Handler->>Handler: "_parse_query_params()"
    Handler->>Handler: "_check_binary_loaded()"
    Handler->>Handler: "path == '/decompile'"
    Handler->>Handler: "self.endpoints (property)<br/>creates BinaryNinjaEndpoints"
    Handler->>Endpoints: "endpoints.decompile_function('main')"
    Endpoints->>BinOps: "binary_ops.decompile_function('main')"
    BinOps->>BinOps: "get_function_by_name_or_address('main')"
    BinOps->>BN: "current_view.functions"
    BN-->>BinOps: "Function object"
    BinOps->>BN: "func.hlil.instructions"
    BN-->>BinOps: "HLIL code"
    BinOps-->>Endpoints: "formatted string"
    Endpoints-->>Handler: "decompiled code"
    Handler->>Handler: "_send_json_response({...})"
    Handler->>Client: "HTTP 200 JSON response"
```

Sources: [plugin/server/http_server.py:14-28](), [plugin/server/http_server.py:223-730](), [plugin/api/endpoints.py:237-243](), [plugin/core/binary_operations.py:670-728]()

### Request Handler Properties

The `MCPRequestHandler` uses a property-based lazy initialization pattern for `endpoints` ([plugin/server/http_server.py:20-27]()):

- The `binary_ops` class attribute is set once by `MCPServer` when the request handler class is created
- Each request creates a new `MCPRequestHandler` instance
- The `endpoints` property creates a `BinaryNinjaEndpoints` instance on first access
- The same `binary_ops` instance is shared across all requests

This pattern ensures thread-safe access to shared state while creating endpoint wrappers per-request.

Sources: [plugin/server/http_server.py:14-28]()

### Error Handling

Errors are handled at multiple layers:

1. **Binary Ninja API calls**: `BinaryOperations` methods catch exceptions and log to Binary Ninja's log ([plugin/core/binary_operations.py]()), then raise or return `None`
2. **Endpoint layer**: `BinaryNinjaEndpoints` methods catch exceptions, log errors, and return error dicts ([plugin/api/endpoints.py]())
3. **HTTP handler**: `MCPRequestHandler` validates parameters and sends appropriate HTTP status codes ([plugin/server/http_server.py]())

This layered approach ensures clients receive actionable error messages while detailed diagnostics appear in Binary Ninja's log.

Sources: [plugin/core/binary_operations.py](), [plugin/api/endpoints.py](), [plugin/server/http_server.py]()

---

## Code Organization Summary

| Path | Primary Classes/Functions | Responsibility |
|------|--------------------------|----------------|
| `plugin/__init__.py` | `BinaryNinjaMCP`, `_MCPMaxUINotification`, `_ensure_status_indicator`, timers | Plugin lifecycle, UI integration, auto-start |
| `plugin/server/http_server.py` | `MCPServer`, `MCPRequestHandler` | HTTP server management, request routing |
| `plugin/api/endpoints.py` | `BinaryNinjaEndpoints` | API method wrappers, parameter validation |
| `plugin/core/binary_operations.py` | `BinaryOperations` | Binary Ninja API interactions, multi-binary tracking |
| `plugin/core/config.py` | `Config`, `BinaryNinjaConfig` | Configuration loading and storage |
| `plugin/utils/` | Helper functions | String escaping, number parsing, setup utilities |

Sources: [plugin/__init__.py](), [plugin/server/http_server.py](), [plugin/api/endpoints.py](), [plugin/core/binary_operations.py]()

---

This architecture provides clear separation of concerns while maintaining flexibility for extensions. Developers can add operations at the `BinaryOperations` level, expose them via `BinaryNinjaEndpoints`, and route them through `MCPRequestHandler` without modifying the plugin's core lifecycle management or UI integration code.

---

# Page: Adding New MCP Tools

# Adding New MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This guide explains how to extend the MCP bridge with new tools that expose Binary Ninja functionality to LLM clients. Adding a tool involves defining a decorated Python function in the bridge layer that translates MCP requests into HTTP calls to the Binary Ninja plugin server.

For information about the overall architecture, see [System Architecture](#1.2). For details on the HTTP endpoints that tools call, see [HTTP API Reference](#5). For modifying the plugin server itself, see [Plugin Architecture for Developers](#9.2).

## Architecture Context

MCP tools are defined in the bridge layer and serve as the interface between LLM clients and Binary Ninja. Each tool:

1. Exposes a function signature to MCP clients with typed parameters and documentation
2. Translates the function call into HTTP requests to `http://localhost:9009`
3. Formats responses for optimal LLM consumption
4. Handles errors and provides helpful feedback

```mermaid
graph LR
    LLM["LLM Client"] -->|"MCP protocol"| Tool["@mcp.tool()<br/>Function"]
    Tool -->|"HTTP GET/POST"| Helpers["safe_get()<br/>get_json()<br/>safe_post()"]
    Helpers -->|"localhost:9009"| Server["MCPServer<br/>HTTPServer"]
    Server --> Endpoint["BinaryNinjaEndpoints"]
    Endpoint --> BinOps["BinaryOperations"]
    
    style Tool fill:#fff4e1
    style Helpers fill:#e1f5ff
```

**Sources:** [bridge/binja_mcp_bridge.py:1-810]()

## Tool Definition Pattern

All MCP tools follow this basic structure:

```python
@mcp.tool()
def tool_name(param1: type, param2: type = default) -> return_type:
    """
    Description for LLM clients explaining what this tool does.
    Parameter descriptions can be included here.
    """
    # 1. Prepare parameters
    params = {"key1": param1, "key2": param2}
    
    # 2. Make HTTP request
    response = get_json("endpoint_name", params)
    
    # 3. Handle response
    if not response or "error" in response:
        return "Error: ..."
    
    # 4. Format for LLM
    return formatted_result
```

The `@mcp.tool()` decorator automatically registers the function with FastMCP and generates JSON-RPC bindings from the type hints and docstring.

**Sources:** [bridge/binja_mcp_bridge.py:138-146](), [bridge/binja_mcp_bridge.py:162-175](), [bridge/binja_mcp_bridge.py:304-317]()

## Helper Functions

The bridge provides three main HTTP request helpers:

| Function | Purpose | Return Type | Use When |
|----------|---------|-------------|----------|
| `safe_get()` | GET request returning lines | `list[str]` | Simple text responses, line-oriented data |
| `get_json()` | GET request with JSON parsing | `dict \| None` | Structured data, error objects with status codes |
| `get_text()` | GET request returning raw text | `str` | Unformatted text like hexdumps, decompilation |
| `safe_post()` | POST request | `str` | Mutations (rename, comment, etc.) |

### Using `get_json()`

This is the most common helper for tools that need structured data:

```python
data = get_json("endpoint", {"param": value}, timeout=5)
if not data:
    return "Error: no response"
if "error" in data:
    return f"Error: {data['error']}"
# Process successful response
return format_result(data)
```

**Key behaviors:**
- Returns parsed JSON dict on 2xx responses
- Returns error dict with `error` and `status` fields on 4xx/5xx
- Returns `{"error": "Request failed: ..."}` on network errors
- Never returns `None` except on transport failure

**Sources:** [bridge/binja_mcp_bridge.py:56-94]()

### Using `safe_get()`

For simple line-oriented responses:

```python
lines = safe_get("endpoint", {"offset": offset, "limit": limit})
return lines  # Returns list directly, errors as single-item list
```

**Sources:** [bridge/binja_mcp_bridge.py:30-54]()

### Using `get_text()`

For large text responses like decompilation or hexdumps:

```python
text = get_text("decompile", {"name": function_name}, timeout=None)
if text.startswith("Error"):
    return text
return f"File: {_active_filename()}\n\n{text}"
```

**Sources:** [bridge/binja_mcp_bridge.py:96-117]()

## Parameter Handling Patterns

### Function Identifier (Name or Address)

Many tools accept either a function name or hex address:

```python
def tool_by_function(name_or_address: str) -> str:
    ident = (name_or_address or "").strip()
    params = {}
    if ident.lower().startswith("0x") or ident.isdigit():
        params["address"] = ident
    else:
        params["name"] = ident
    
    data = get_json("endpoint", params)
    # ... handle response
```

This pattern allows flexible input: `"main"`, `"0x401000"`, or `"401000"`.

**Sources:** [bridge/binja_mcp_bridge.py:318-341]()

### Pagination Parameters

Tools that return lists should support pagination:

```python
def list_items(offset: int = 0, limit: int = 100) -> list:
    return safe_get("items", {"offset": offset, "limit": limit})
```

Standard defaults: `offset=0`, `limit=100` or `limit=200` for types.

**Sources:** [bridge/binja_mcp_bridge.py:139-146](), [bridge/binja_mcp_bridge.py:463-468]()

### Optional Parameters

Use Python defaults and conditional parameter building:

```python
def hexdump_address(address: str, length: int = -1) -> str:
    params = {"address": address}
    if length is not None:
        params["length"] = length
    return get_text("hexdump", params, timeout=None)
```

Negative `length` conventionally means "use exact defined size".

**Sources:** [bridge/binja_mcp_bridge.py:260-268]()

## Response Formatting for LLMs

### Include Context

Prefix responses with the active filename so LLMs know which binary is being analyzed:

```python
def decompile_function(name: str) -> str:
    file_line = f"File: {_active_filename()}\n\n"
    data = get_json("decompile", {"name": name}, timeout=None)
    if not data:
        return file_line + "Error: no response"
    if "decompiled" in data:
        return file_line + data["decompiled"]
    if "error" in data:
        return file_line + f"Error: {data.get('error')}"
    return file_line + str(data)
```

**Sources:** [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:19-28]()

### Structured Lists vs. JSON

For simple lists, return `list[str]` where each line is human-readable:

```python
def list_sections(offset: int = 0, limit: int = 100) -> list:
    data = get_json("sections", {"offset": offset, "limit": limit})
    if not data or not isinstance(data, dict):
        return ["Error: no response"]
    sections = data.get("sections", []) or []
    out = [f"File: {_active_filename()}"]
    for s in sections:
        start = s.get("start") or ""
        end = s.get("end") or ""
        size = s.get("size")
        name = s.get("name") or "(unnamed)"
        out.append(f"{start}-{end}\t{size}\t{name}")
    return out
```

For complex structured data, return formatted JSON strings:

```python
def get_type_info(type_name: str) -> str:
    data = get_json("getTypeInfo", {"name": type_name}, timeout=None)
    if not data:
        return "Error: no response"
    if "error" in data:
        return f"Error: {data.get('error')}"
    import json as _json
    return _json.dumps(data, indent=2, ensure_ascii=False)
```

**Sources:** [bridge/binja_mcp_bridge.py:406-439](), [bridge/binja_mcp_bridge.py:697-708]()

## Complete Example: Adding a New Tool

Let's walk through adding a hypothetical tool to list stack variables in a function:

### Step 1: Define the Tool Function

```python
@mcp.tool()
def list_stack_variables(function_name: str, show_types: bool = True) -> str:
    """
    List all stack variables in a function with their offsets and types.
    
    Args:
        function_name: Name or address of the function
        show_types: Include type information (default: True)
    
    Returns:
        Formatted list of stack variables with offsets and optional types
    """
```

### Step 2: Implement HTTP Request Logic

```python
    # Build parameters based on identifier type
    ident = (function_name or "").strip()
    params = {"showTypes": int(bool(show_types))}
    
    if ident.lower().startswith("0x") or ident.isdigit():
        params["address"] = ident
    else:
        params["name"] = ident
    
    # Make request with appropriate timeout
    data = get_json("stackVariables", params, timeout=5)
```

### Step 3: Handle Errors

```python
    # Check for response
    if not data:
        return "Error: no response"
    
    # Check for error field
    if isinstance(data, dict) and "error" in data:
        return f"Error: {data['error']}"
```

### Step 4: Format Response

```python
    # Format structured response for LLM
    file_prefix = f"File: {_active_filename()}\n"
    func_name = data.get("function", function_name)
    variables = data.get("variables", [])
    
    if not variables:
        return f"{file_prefix}Function {func_name}: No stack variables"
    
    lines = [f"{file_prefix}Stack variables in {func_name}:"]
    for var in variables:
        offset = var.get("offset", "?")
        name = var.get("name", "(unnamed)")
        type_str = f": {var.get('type')}" if show_types and var.get("type") else ""
        lines.append(f"  {offset:6}\t{name}{type_str}")
    
    return "\n".join(lines)
```

### Complete Tool

```python
@mcp.tool()
def list_stack_variables(function_name: str, show_types: bool = True) -> str:
    """
    List all stack variables in a function with their offsets and types.
    """
    ident = (function_name or "").strip()
    params = {"showTypes": int(bool(show_types))}
    
    if ident.lower().startswith("0x") or ident.isdigit():
        params["address"] = ident
    else:
        params["name"] = ident
    
    data = get_json("stackVariables", params, timeout=5)
    
    if not data:
        return "Error: no response"
    if isinstance(data, dict) and "error" in data:
        return f"Error: {data['error']}"
    
    file_prefix = f"File: {_active_filename()}\n"
    func_name = data.get("function", function_name)
    variables = data.get("variables", [])
    
    if not variables:
        return f"{file_prefix}Function {func_name}: No stack variables"
    
    lines = [f"{file_prefix}Stack variables in {func_name}:"]
    for var in variables:
        offset = var.get("offset", "?")
        name = var.get("name", "(unnamed)")
        type_str = f": {var.get('type')}" if show_types and var.get("type") else ""
        lines.append(f"  {offset:6}\t{name}{type_str}")
    
    return "\n".join(lines)
```

**Note:** This assumes a corresponding `/stackVariables` endpoint exists in the HTTP server. See [HTTP API Reference](#5) for endpoint implementation.

**Sources:** Pattern derived from [bridge/binja_mcp_bridge.py:318-341](), [bridge/binja_mcp_bridge.py:406-439]()

## Tool Categories and Naming Conventions

Tools are organized by functionality. Follow these naming patterns:

| Category | Prefix/Pattern | Example | Return Type |
|----------|----------------|---------|-------------|
| Listing | `list_*` | `list_methods`, `list_strings` | `list[str]` |
| Searching | `search_*` | `search_functions_by_name` | `list[str]` |
| Retrieval | `get_*` | `get_il`, `get_user_defined_type` | `str` or `dict` |
| Analysis | verb + noun | `decompile_function`, `hexdump_address` | `str` |
| Mutation | verb + noun | `rename_function`, `set_comment` | `str` (status) |
| Cross-references | `get_xrefs_to_*` | `get_xrefs_to_type` | `list[str]` |
| Conversion | `convert_*`, `format_*` | `convert_number` | `str` (JSON) |

**Sources:** [bridge/binja_mcp_bridge.py:138-810]()

## Parameter Type Conventions

```mermaid
graph TB
    subgraph "Common Parameter Types"
        NameAddr["name_or_address: str<br/>Accepts name or hex address"]
        Query["query: str<br/>Search term"]
        Offset["offset: int = 0<br/>Pagination start"]
        Limit["limit: int = 100<br/>Page size"]
        Bool["flag: bool = False<br/>Optional behavior"]
    end
    
    subgraph "Parameter Validation"
        NameAddr --> Check1["Check .startswith('0x')<br/>or .isdigit()"]
        Check1 -->|"Yes"| UseAddr["Use 'address' param"]
        Check1 -->|"No"| UseName["Use 'name' param"]
        
        Limit --> Check2["Check for -1<br/>or special values"]
        Check2 -->|"Yes"| NoLimit["Return all results"]
        Check2 -->|"No"| PagedResults["Return paginated"]
    end
    
    style NameAddr fill:#fff4e1
    style Query fill:#fff4e1
    style Offset fill:#e1f5ff
    style Limit fill:#e1f5ff
```

**Sources:** [bridge/binja_mcp_bridge.py:318-341](), [bridge/binja_mcp_bridge.py:463-475]()

## Error Handling Best Practices

### Always Check for Errors

```python
# Pattern 1: get_json with dict response
data = get_json("endpoint", params)
if not data:
    return "Error: no response"
if isinstance(data, dict) and "error" in data:
    return f"Error: {data['error']}"

# Pattern 2: safe_get with list response  
lines = safe_get("endpoint", params)
# Lines will contain error as first item if request failed
return lines
```

### Provide Context in Errors

```python
if "error" in data:
    import json as _json
    # Return full error context for debugging
    return _json.dumps(data, indent=2, ensure_ascii=False)
```

### Handle Missing Data Gracefully

```python
# Check for expected fields
if "expected_field" not in data:
    return f"Error: unexpected response format: {data}"

# Use .get() with defaults for optional fields
items = data.get("items", []) or []
if not items:
    return "No items found"
```

**Sources:** [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:572-597]()

## Advanced Patterns

### Multi-Format Input (JSON, Pairs, Mapping)

For complex tools accepting multiple input formats:

```python
@mcp.tool()
def rename_multi_variables(function_identifier: str, mapping_json: str = "", 
                          pairs: str = "", renames_json: str = "") -> str:
    """Accept renames as JSON object, JSON array, or comma-separated pairs."""
    params = {}
    
    # Determine function identifier type
    ident = (function_identifier or "").strip()
    if ident.lower().startswith("0x") or ident.isdigit():
        params["address"] = ident
    else:
        params["functionName"] = ident
    
    # Parse payload from various formats
    import json as _json
    payload = None
    
    if renames_json:
        try:
            payload = _json.loads(renames_json)
        except Exception:
            return "Error: renames_json is not valid JSON"
        params["renames"] = payload
    elif mapping_json:
        try:
            payload = _json.loads(mapping_json)
        except Exception:
            return "Error: mapping_json is not valid JSON"
        params["mapping"] = payload
    elif pairs:
        params["pairs"] = pairs
    else:
        return "Error: provide mapping_json, renames_json, or pairs"
    
    data = get_json("renameVariables", params)
    # ... handle response
```

**Sources:** [bridge/binja_mcp_bridge.py:190-235]()

### Batched/Aggregated Results

For tools that aggregate multiple paginated requests:

```python
@mcp.tool()
def list_all_strings(batch_size: int = 500) -> list:
    """Fetch all strings by aggregating paginated results."""
    results = []
    offset = 0
    
    while True:
        data = get_json("strings", {"offset": offset, "limit": batch_size}, timeout=None)
        if not data or "strings" not in data:
            break
            
        items = data.get("strings", [])
        if not items:
            break
            
        for s in items:
            addr = s.get("address")
            value = s.get("value")
            results.append(f"{addr}\t{value}")
            
        if len(items) < batch_size:
            break
        offset += batch_size
    
    return results
```

**Sources:** [bridge/binja_mcp_bridge.py:477-500]()

## Testing New Tools

### Manual Testing with MCP Inspector

1. Start the Binary Ninja plugin server
2. Start the MCP bridge: `python3 bridge/binja_mcp_bridge.py`
3. Use an MCP client to invoke your tool
4. Verify the response format and error handling

### Integration Testing

```python
# Test parameter variations
test_cases = [
    {"name": "main"},                    # By name
    {"name": "0x401000"},               # By hex address  
    {"name": "401000"},                 # By decimal hex
    {"name": "nonexistent_function"},   # Error case
]

for params in test_cases:
    result = tool_function(**params)
    print(f"Params: {params}\nResult: {result}\n")
```

### Verify HTTP Endpoint Exists

Before deploying, ensure the corresponding endpoint is implemented:

```python
# In plugin/server/http_server.py
elif path == "/yourNewEndpoint":
    param = params.get("param")
    if not param:
        self._send_json_response({"error": "Missing param"}, 400)
        return
    
    try:
        result = self.endpoints.your_method(param)
        self._send_json_response(result)
    except Exception as e:
        bn.log_error(f"Error: {e}")
        self._send_json_response({"error": str(e)}, 500)
```

**Sources:** [plugin/server/http_server.py:223-1632]()

## Common Pitfalls

### 1. Forgetting File Context

❌ **Wrong:**
```python
def decompile_function(name: str) -> str:
    data = get_json("decompile", {"name": name})
    return data.get("decompiled", "")
```

✅ **Correct:**
```python
def decompile_function(name: str) -> str:
    file_line = f"File: {_active_filename()}\n\n"
    data = get_json("decompile", {"name": name})
    return file_line + data.get("decompiled", "")
```

### 2. Not Handling Missing Responses

❌ **Wrong:**
```python
data = get_json("endpoint", params)
return data["field"]  # May raise KeyError
```

✅ **Correct:**
```python
data = get_json("endpoint", params)
if not data:
    return "Error: no response"
if "error" in data:
    return f"Error: {data['error']}"
return data.get("field", "N/A")
```

### 3. Inconsistent Parameter Names

Use the conventions from existing tools:
- `name` or `functionName` (not `func_name`)
- `address` (not `addr` in parameters, though `addr` is OK for display)
- `offset` and `limit` (not `start`/`count`)

**Sources:** Pattern analysis from [bridge/binja_mcp_bridge.py:138-810]()

## Tool Registration Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant File as "binja_mcp_bridge.py"
    participant FastMCP as "FastMCP Framework"
    participant Client as "MCP Client"
    
    Dev->>File: Add @mcp.tool()<br/>decorated function
    File->>FastMCP: Import and initialize<br/>mcp = FastMCP("binja-mcp")
    FastMCP->>FastMCP: Parse decorators<br/>Build tool registry
    
    Note over File,FastMCP: On mcp.run()
    
    FastMCP->>FastMCP: Generate JSON-RPC<br/>bindings
    FastMCP->>Client: Advertise tools<br/>via MCP protocol
    
    Client->>FastMCP: Call tool via<br/>JSON-RPC
    FastMCP->>File: Invoke Python function
    File->>File: Execute HTTP request<br/>via helpers
    File->>FastMCP: Return result
    FastMCP->>Client: JSON-RPC response
```

**Sources:** [bridge/binja_mcp_bridge.py:1-17](), [bridge/binja_mcp_bridge.py:801-810]()

## Summary Checklist

When adding a new MCP tool:

- [ ] Choose appropriate tool name following conventions
- [ ] Define function with `@mcp.tool()` decorator
- [ ] Add comprehensive docstring for LLMs
- [ ] Use type hints for all parameters
- [ ] Implement flexible parameter handling (name or address when applicable)
- [ ] Use appropriate helper function (`get_json`, `safe_get`, `get_text`, `safe_post`)
- [ ] Include file context with `_active_filename()`
- [ ] Handle missing responses and errors
- [ ] Format response for LLM readability
- [ ] Test with various parameter combinations
- [ ] Verify corresponding HTTP endpoint exists
- [ ] Document any special behaviors or limitations

**Sources:** Derived from patterns in [bridge/binja_mcp_bridge.py:138-810]()

---

# Page: Binary Ninja Plugin Development Reference

# Binary Ninja Plugin Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs_for_llms/bn_docs_index.html](docs_for_llms/bn_docs_index.html)
- [docs_for_llms/bn_docs_plugins.html](docs_for_llms/bn_docs_plugins.html)

</details>



This page provides an overview of Binary Ninja's plugin development resources and how they relate to the Binary Ninja MCP project. It serves as a reference guide for developers who want to understand Binary Ninja's plugin architecture, API, and development workflows when working on or extending this project.

For information about setting up a development environment specifically for this project, see [Development Setup](#9.1). For details on this project's internal architecture, see [Plugin Architecture for Developers](#9.2). For guidance on adding new functionality to the MCP bridge, see [Adding New MCP Tools](#9.3).

## Binary Ninja Plugin Ecosystem

Binary Ninja provides a comprehensive plugin system that allows developers to extend reverse engineering capabilities through multiple language APIs. The Binary Ninja MCP plugin is implemented as a Python plugin that leverages the Python API to expose Binary Ninja's analysis capabilities to external LLM clients.

```mermaid
graph TB
    subgraph "Binary Ninja Core"
        BNCore["Binary Ninja Core<br/>(binaryninjacore)"]
        CoreAPI["Core C API<br/>(binaryninjacore.h)"]
    end
    
    subgraph "Language Bindings"
        CppAPI["C++ API<br/>(binaryninjaapi.h)"]
        PythonAPI["Python API<br/>(binaryninja module)"]
        RustAPI["Rust API<br/>(experimental)"]
    end
    
    subgraph "Plugin Types"
        CorePlugin["Core Plugins<br/>CorePluginInit()"]
        UIPlugin["UI Plugins<br/>UIPluginInit()"]
        PythonPlugin["Python Plugins<br/>(__init__.py)"]
    end
    
    subgraph "Binary Ninja MCP Plugin"
        MCPPlugin["BinaryNinjaMCP<br/>(plugin/__init__.py)"]
        MCPServer["MCPServer<br/>(plugin/mcp_server.py)"]
        BNEndpoints["BinaryNinjaEndpoints<br/>(plugin/binary_ninja_endpoints.py)"]
        BNOps["BinaryOperations<br/>(plugin/binary_operations.py)"]
    end
    
    BNCore --> CoreAPI
    CoreAPI --> CppAPI
    CoreAPI --> PythonAPI
    CoreAPI --> RustAPI
    
    PythonAPI --> PythonPlugin
    CppAPI --> CorePlugin
    CppAPI --> UIPlugin
    
    PythonPlugin --> MCPPlugin
    MCPPlugin --> MCPServer
    MCPServer --> BNEndpoints
    BNEndpoints --> BNOps
    BNOps --> PythonAPI
```

**Sources:** [docs_for_llms/bn_docs_index.html:2163-2189](), [plugin/__init__.py]()

## API Documentation Resources

The Binary Ninja API is documented across multiple resources, each targeting different programming languages and use cases.

| Resource | URL | Description | Relevance to This Project |
|----------|-----|-------------|---------------------------|
| Python API Reference | https://api.binary.ninja/ | Complete Python API documentation | Primary reference for all plugin code |
| C++ API Reference | https://api.binary.ninja/cpp/ | C++ and UI API documentation | Useful for understanding UI integration concepts |
| Core API Header | binaryninjacore.h | Low-level C API header | Reference for understanding API internals |
| Plugin Guide | docs.binary.ninja/dev/plugins.html | Comprehensive plugin development guide | Essential for understanding plugin structure |
| Cookbook | docs.binary.ninja/dev/cookbook.html | Common scripting examples | Useful patterns for common tasks |

**Sources:** [docs_for_llms/bn_docs_index.html:2164-2189](), [docs_for_llms/bn_docs_plugins.html:2614-2644]()

## Python Plugin Structure

Binary Ninja Python plugins follow a standardized structure defined by `plugin.json` metadata and Python module conventions. The Binary Ninja MCP plugin implements this structure as follows:

```mermaid
graph LR
    subgraph "Plugin Files"
        PluginJSON["plugin.json<br/>(metadata)"]
        InitPy["__init__.py<br/>(entry point)"]
        Requirements["requirements.txt<br/>(dependencies)"]
    end
    
    subgraph "Plugin Lifecycle"
        Load["Plugin Load"]
        Init["Module Import"]
        Register["Command Registration"]
        Execute["User Invocation"]
    end
    
    subgraph "BinaryNinjaMCP Implementation"
        BNMCPClass["BinaryNinjaMCP class<br/>(plugin/__init__.py)"]
        StartServer["start_mcp_server()<br/>PluginCommand"]
        StopServer["stop_mcp_server()<br/>PluginCommand"]
        AutoStart["Auto-start on load"]
    end
    
    PluginJSON --> Load
    Load --> Init
    Init --> InitPy
    InitPy --> Register
    Register --> BNMCPClass
    BNMCPClass --> StartServer
    BNMCPClass --> StopServer
    BNMCPClass --> AutoStart
    AutoStart --> Execute
```

**Sources:** [docs_for_llms/bn_docs_plugins.html:2613-2622](), [plugin/__init__.py](), [plugin.json]()

## Core API Concepts Used in This Project

The Binary Ninja MCP plugin extensively uses several core Binary Ninja API concepts. Understanding these is essential for extending or modifying the plugin.

### BinaryView and Multi-Binary Management

The `BinaryView` is Binary Ninja's fundamental representation of a loaded binary file. The MCP plugin manages multiple open `BinaryView` objects through the `BinaryOperations` class:

```mermaid
graph TB
    subgraph "Binary Ninja Core"
        BNApplication["BinaryNinja Application"]
        FileContext["FileContext objects"]
        BVCollection["BinaryView instances"]
    end
    
    subgraph "BinaryOperations Class"
        ViewsDict["self.views<br/>(Dict[str, BinaryView])"]
        CurrentView["self.current_view<br/>(BinaryView | None)"]
        RegisterBV["register_binary_view()"]
        SelectBV["select_binary_view()"]
        ListBVs["list_binary_views()"]
    end
    
    subgraph "API Methods"
        GetBV["get_binary_view_by_name()"]
        GetFunc["get_function_by_name()"]
        GetTypes["bv.types"]
        GetSymbols["bv.symbols"]
    end
    
    BNApplication --> FileContext
    FileContext --> BVCollection
    BVCollection --> RegisterBV
    RegisterBV --> ViewsDict
    SelectBV --> CurrentView
    CurrentView --> GetBV
    GetBV --> GetFunc
    GetBV --> GetTypes
    GetBV --> GetSymbols
```

**Sources:** [plugin/binary_operations.py](), [docs_for_llms/bn_docs_index.html:2161-2189]()

### Function Analysis APIs

Function objects provide access to decompilation, intermediate languages, and control flow analysis:

```mermaid
graph LR
    subgraph "Function Object"
        FunctionAPI["binaryninja.Function"]
        FuncName["function.name"]
        FuncStart["function.start"]
        FuncSymbol["function.symbol"]
    end
    
    subgraph "Code Representations"
        HLIL["function.hlil<br/>(High Level IL)"]
        MLIL["function.mlil<br/>(Medium Level IL)"]
        LLIL["function.llil<br/>(Low Level IL)"]
        Disasm["function.get_disassembly_text()"]
    end
    
    subgraph "MCP Bridge Tools"
        Decompile["decompile_function<br/>(bridge/binja_mcp_bridge.py)"]
        GetIL["get_il<br/>(bridge/binja_mcp_bridge.py)"]
        GetAsm["get_assembly<br/>(bridge/binja_mcp_bridge.py)"]
    end
    
    FunctionAPI --> HLIL
    FunctionAPI --> MLIL
    FunctionAPI --> LLIL
    FunctionAPI --> Disasm
    
    HLIL --> Decompile
    MLIL --> GetIL
    LLIL --> GetIL
    Disasm --> GetAsm
```

**Sources:** [plugin/binary_operations.py](), [bridge/binja_mcp_bridge.py]()

### Type System APIs

The type system provides access to structures, enums, typedefs, and type analysis:

```mermaid
graph TB
    subgraph "Type Containers"
        UserTypes["bv.user_type_container"]
        AutoTypes["bv.auto_type_container"]
        TypeLibs["bv.type_libraries"]
    end
    
    subgraph "Type Operations"
        DefineType["define_user_type()"]
        GetType["get_type_by_name()"]
        ParseTypes["bv.parse_types_from_string()"]
        TypeInfo["Type.get_string()"]
    end
    
    subgraph "MCP Type Tools"
        ListTypes["list_types"]
        SearchTypes["search_types"]
        DefineTypes["define_types_from_c"]
        GetTypeInfo["get_type_info"]
    end
    
    UserTypes --> GetType
    UserTypes --> DefineType
    ParseTypes --> DefineType
    
    GetType --> ListTypes
    GetType --> SearchTypes
    DefineType --> DefineTypes
    TypeInfo --> GetTypeInfo
```

**Sources:** [plugin/binary_operations.py](), [bridge/binja_mcp_bridge.py]()

## Plugin Registration and Commands

Binary Ninja plugins register functionality through the `PluginCommand` API. The MCP plugin registers two commands for manual server control:

```mermaid
graph LR
    subgraph "Command Registration"
        RegisterCmd["PluginCommand.register()"]
        CmdName["Command name string"]
        CmdDesc["Command description"]
        CmdFunc["Callback function"]
    end
    
    subgraph "BinaryNinjaMCP Commands"
        StartCmd["'Start MCP Server'<br/>start_mcp_server()"]
        StopCmd["'Stop MCP Server'<br/>stop_mcp_server()"]
    end
    
    subgraph "Command Execution"
        UIMenu["Tools > MCP Server menu"]
        ScriptingConsole["Python Console"]
        Callback["Command callback invoked"]
    end
    
    RegisterCmd --> StartCmd
    RegisterCmd --> StopCmd
    StartCmd --> UIMenu
    StopCmd --> UIMenu
    UIMenu --> Callback
    ScriptingConsole --> Callback
```

**Sources:** [plugin/__init__.py](), [docs_for_llms/bn_docs_plugins.html:2667-2672]()

## UI Integration Points

Binary Ninja provides UI extension capabilities through the `binaryninjaui` module and Qt integration. The MCP plugin uses several UI features:

```mermaid
graph TB
    subgraph "UI Components"
        UIContext["UIContext<br/>(context notifications)"]
        UIAction["UIAction<br/>(menu/toolbar actions)"]
        StatusBar["Status widgets"]
    end
    
    subgraph "MCP Plugin UI"
        StatusButton["QPushButton<br/>(status indicator)"]
        UINotifications["UIContextNotification<br/>(file/view events)"]
        Timers["QTimer instances"]
    end
    
    subgraph "Event Handling"
        OnViewChange["OnViewChange<br/>(view switching)"]
        OnOpenFile["OnAfterOpenFile<br/>(file opened)"]
        OnCloseFile["OnBeforeCloseFile<br/>(file closed)"]
    end
    
    UIContext --> UINotifications
    UINotifications --> OnViewChange
    UINotifications --> OnOpenFile
    UINotifications --> OnCloseFile
    
    StatusButton --> StatusBar
    Timers --> StatusButton
    
    OnViewChange --> BVRegistration["Register BinaryView"]
    OnOpenFile --> BVRegistration
    OnCloseFile --> BVUnregister["Unregister BinaryView"]
```

**Sources:** [plugin/__init__.py](), [docs_for_llms/bn_docs_plugins.html:2667-2672]()

## Headless API Usage

The Commercial and Ultimate editions of Binary Ninja support headless scripting through the Python API. This is particularly relevant for testing and automation:

```mermaid
graph LR
    subgraph "Headless Setup"
        InstallAPI["install_api.py script"]
        BNModule["import binaryninja"]
        LoadBinary["binaryninja.load()"]
    end
    
    subgraph "Testing Workflow"
        TestScript["Test script"]
        ImportPlugin["import plugin module"]
        Reload["importlib.reload()"]
        TestFunc["Call plugin functions"]
    end
    
    subgraph "MCP Testing"
        HTTPServer["MCPServer instance"]
        DirectAPI["BinaryOperations methods"]
        MockRequests["Test HTTP endpoints"]
    end
    
    InstallAPI --> BNModule
    BNModule --> LoadBinary
    LoadBinary --> TestScript
    TestScript --> ImportPlugin
    ImportPlugin --> Reload
    Reload --> TestFunc
    TestFunc --> DirectAPI
    TestFunc --> MockRequests
```

**Sources:** [docs_for_llms/bn_docs_plugins.html:2634-2644]()

## Plugin Development Workflow

The recommended development workflow for Binary Ninja plugins combines rapid iteration with proper testing:

| Development Phase | Approach | Tools |
|------------------|----------|-------|
| Initial Development | Use scripting console with `importlib.reload()` | Binary Ninja Python Console |
| Testing | Headless scripts with `import binaryninja` | Command-line Python |
| UI Integration | Qt Designer + `binaryninjaui` module | Qt Creator (optional) |
| Debugging | Remote debugger attachment | VSCode/PyCharm debugger |
| Distribution | Plugin Manager submission | GitHub releases |

**Sources:** [docs_for_llms/bn_docs_plugins.html:2633-2666]()

## Remote Debugging Setup

For complex plugins, remote debugging provides breakpoint and variable inspection capabilities:

### VSCode Debugger Integration

1. Install `debugpy` in Binary Ninja's Python environment
2. Configure `launch.json` with Remote Attach configuration
3. Use `connect_vscode_debugger(port=12345)` from Binary Ninja's Python Console
4. Start debugging session in VSCode

**Sources:** [docs_for_llms/bn_docs_plugins.html:2646-2657]()

### PyCharm Debugger Integration

1. Create Python Debug Server run configuration in PyCharm Professional
2. Install `pydevd-pycharm` using provided pip command
3. Start debug server in PyCharm
4. Use `connect_pycharm_debugger(port=12345)` from Binary Ninja's Python Console

**Sources:** [docs_for_llms/bn_docs_plugins.html:2658-2666]()

## Native Plugin Development

While the Binary Ninja MCP plugin is implemented in Python, Binary Ninja also supports native (C++) plugins for performance-critical functionality. Key considerations:

| Aspect | Python Plugins | Native Plugins |
|--------|---------------|----------------|
| Language | Python 3.x | C++20 |
| API Access | Full Python API | Full C++ API |
| Reload Support | Hot-reload via `importlib` | Requires Binary Ninja restart |
| Build System | None (interpreted) | CMake |
| Performance | Moderate | High |
| Complexity | Low | High |
| UI Integration | Via `binaryninjaui` | Via Qt6 and `binaryninjaui` |

**Sources:** [docs_for_llms/bn_docs_plugins.html:2672-2777]()

## Key External Resources

The following external resources are essential references for Binary Ninja plugin development:

1. **Python API Documentation**: https://api.binary.ninja/
   - Complete Python API reference
   - Available offline via Help menu in Binary Ninja

2. **C++ API Documentation**: https://api.binary.ninja/cpp/
   - UI and C++ API reference
   - Useful for understanding UI concepts even in Python plugins

3. **Plugin Development Guide**: https://docs.binary.ninja/dev/plugins.html
   - Comprehensive guide to plugin creation and submission
   - Covers Python and native plugin development

4. **Script Cookbook**: https://docs.binary.ninja/dev/cookbook.html
   - Common scripting patterns and examples
   - Useful for learning API usage patterns

5. **Community Plugins Repository**: https://github.com/Vector35/community-plugins
   - Example plugins for reference
   - Plugin Manager source data

6. **API GitHub Repository**: https://github.com/Vector35/binaryninja-api
   - Python API source code
   - Example plugins in `python/examples/`

**Sources:** [docs_for_llms/bn_docs_index.html:2164-2189](), [docs_for_llms/bn_docs_plugins.html:2614-2622]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/__init__.py](plugin/__init__.py)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)

</details>



This document provides solutions to common issues encountered when installing, configuring, or using Binary Ninja MCP. It covers three main areas: server connection problems, client configuration issues, and Python environment errors.

For information about initial installation and setup, see [Installation and Setup](#2). For details on the auto-setup system internals, see [Auto-Setup System](#7.1).

---

## Overview

The Binary Ninja MCP system has several potential failure points across its three-tier architecture. Issues can arise at the plugin level (server startup), the bridge level (MCP client configuration), or the environment level (Python interpreter and dependencies). This page systematically addresses each category.

**Sources:** [README.md:27-91](), [plugin/__init__.py:1-692](), [plugin/utils/auto_setup.py:1-183]()

---

## Common Diagnostic Steps

Before diving into specific issues, these general diagnostic steps apply to most problems:

| Step | Action | Expected Result |
|------|--------|-----------------|
| 1. Check Logs | Open Binary Ninja's log console (`View > Log`) | Look for `MCP` prefixed messages |
| 2. Verify Status | Look for status button in bottom-left corner | Should show `🟢 MCP: Running` or `🔴 MCP: Stopped` |
| 3. Check Port | Test `http://localhost:9009/binaries` in browser | Should return JSON list of open binaries |
| 4. Verify Binary Loaded | Ensure a binary file is open in Binary Ninja | Required for server to start |
| 5. Check Sentinel | Look for `.mcp_auto_setup_done` in plugin directory | Indicates auto-setup completed |

**Sources:** [plugin/__init__.py:162-268](), [plugin/__init__.py:46-52]()

---

## Server Startup Troubleshooting Flow

```mermaid
flowchart TD
    Start["User starts MCP server"]
    CheckBV{"BinaryView<br/>active?"}
    ShowNoBV["_show_no_bv_popup()<br/>plugin/__init__.py:109-130"]
    CheckRunning{"self.server.server<br/>exists?"}
    AlreadyRunning["Log 'already running'<br/>plugin/__init__.py:24-36"]
    SetCurrentView["self.server.binary_ops.current_view = bv<br/>plugin/__init__.py:37"]
    RegisterView["binary_ops.register_view(bv)<br/>plugin/__init__.py:39"]
    CallStart["self.server.start()<br/>plugin/__init__.py:42"]
    StartSuccess{"Server started<br/>successfully?"}
    SetIndicator["_set_status_indicator(True)<br/>plugin/__init__.py:48"]
    ShowSuccess["Show success popup<br/>plugin/__init__.py:49-52"]
    LogError["Log error<br/>plugin/__init__.py:54"]
    ShowError["Show error popup<br/>plugin/__init__.py:55"]
    
    Start --> CheckBV
    CheckBV -->|No| ShowNoBV
    CheckBV -->|Yes| CheckRunning
    CheckRunning -->|Yes| AlreadyRunning
    CheckRunning -->|No| SetCurrentView
    SetCurrentView --> RegisterView
    RegisterView --> CallStart
    CallStart --> StartSuccess
    StartSuccess -->|Yes| SetIndicator
    SetIndicator --> ShowSuccess
    StartSuccess -->|No| LogError
    LogError --> ShowError
```

**Sources:** [plugin/__init__.py:16-56]()

---

## 10.1 Server Connection Issues

### Server Won't Start - No BinaryView Active

**Symptom:** Clicking the status button or using the menu command shows "No BinaryView is active, please open a binary first".

**Cause:** The MCP server requires an active BinaryView to function. The check occurs at [plugin/__init__.py:18-23]().

**Solution:**
1. Open a binary file in Binary Ninja (`File > Open`)
2. Wait for initial analysis to complete
3. Click the status button again or use `Plugins > MCP Server > Start MCP Server`

The requirement is enforced by the `_can_start` predicate at [plugin/__init__.py:661-662]().

**Sources:** [plugin/__init__.py:16-23](), [plugin/__init__.py:109-130](), [plugin/__init__.py:661-662]()

---

### Server Won't Start - Port Already in Use

**Symptom:** Server fails to start with an error about the port being unavailable.

**Cause:** Another process is listening on port 9009 (the default MCP server port).

**Solution:**

**Option 1 - Stop Conflicting Process:**
```bash
# On Linux/macOS:
lsof -i :9009
kill <PID>

# On Windows:
netstat -ano | findstr :9009
taskkill /PID <PID> /F
```

**Option 2 - Change Port (Not Currently Supported):**
The port is hardcoded in the `Config` class. To change it, you would need to modify the configuration system (see [Development and Contributing](#9) for extension guidance).

**Sources:** [README.md:95-96]()

---

### Server Shows "Already Running" But Can't Connect

**Symptom:** Status indicator shows `🟢 MCP: Running`, but HTTP requests to `localhost:9009` fail.

**Cause:** The server thread may have crashed while the `self.server.server` reference remains set, or the server is listening but the BinaryView became invalid.

**Diagnostic Flow:**

```mermaid
flowchart TD
    Issue["Server shows running<br/>but unreachable"]
    CheckRef["Check self.server.server<br/>plugin/__init__.py:24"]
    RefExists{"Reference<br/>exists?"}
    CheckPort["Test http://localhost:9009/binaries<br/>in browser"]
    PortResponds{"Port<br/>responds?"}
    BVIssue["BinaryView invalid<br/>or closed"]
    ThreadCrash["Server thread crashed<br/>but ref not cleared"]
    StopStart["Stop and restart server"]
    CheckBVList["Check /binaries endpoint<br/>for active binary"]
    SelectBinary["Use /selectBinary endpoint<br/>or select_binary tool"]
    
    Issue --> CheckRef
    CheckRef --> RefExists
    RefExists -->|Yes| CheckPort
    RefExists -->|No| StopStart
    CheckPort --> PortResponds
    PortResponds -->|No| ThreadCrash
    PortResponds -->|Yes| CheckBVList
    ThreadCrash --> StopStart
    CheckBVList --> BVIssue
    BVIssue --> SelectBinary
```

**Solution:**
1. Stop the server: Click status button or use `Plugins > MCP Server > Stop MCP Server`
2. Verify the port is free: `curl http://localhost:9009/binaries` should fail
3. Ensure a binary is loaded and analyzed
4. Start the server again

The server status check is at [plugin/__init__.py:24-36](), and the stop logic clears the reference at [plugin/__init__.py:57-73]().

**Sources:** [plugin/__init__.py:24-36](), [plugin/__init__.py:57-73](), [plugin/__init__.py:654-658]()

---

### Status Indicator Doesn't Appear

**Symptom:** The MCP status button doesn't appear in the Binary Ninja status bar.

**Cause:** The UI context may not be initialized yet, or the indicator creation failed.

**Solution:**

The plugin uses multiple strategies to ensure the indicator appears:

1. **Immediate Creation:** [plugin/__init__.py:611-613]()
2. **Delayed Retries:** [plugin/__init__.py:354-358]()
3. **Indicator Watcher Timer:** [plugin/__init__.py:292-332]()
4. **UI Event Triggers:** [plugin/__init__.py:541-606]()

If the indicator still doesn't appear after 2-3 seconds:

1. Restart Binary Ninja
2. Check the log for UI-related errors: `grep -i "mcp max ui" ~/.binaryninja/binaryninjaui.log`
3. Verify that `binaryninjaui` module is available (required for GUI features)

The indicator is created in [plugin/__init__.py:162-268]() and positioned at status bar index 1 at [plugin/__init__.py:253-259]().

**Sources:** [plugin/__init__.py:162-268](), [plugin/__init__.py:292-332](), [plugin/__init__.py:335-361]()

---

### Auto-Start Not Triggering

**Symptom:** Opening a binary doesn't automatically start the MCP server.

**Cause:** The `_mcp_user_stopped` flag is set, suppressing auto-start after a manual stop.

**Mechanism:**

```mermaid
flowchart TD
    OpenBinary["Binary opened"]
    UINotif["UIContextNotification<br/>OnViewChange or OnAfterOpenFile"]
    CheckFlag{"_mcp_user_stopped<br/>flag set?"}
    Suppress["Log 'autostart suppressed'<br/>plugin/__init__.py:88"]
    TryStart["_try_autostart_for_bv(bv)<br/>plugin/__init__.py:83-92"]
    CheckRunning{"Server already<br/>running?"}
    CallStartServer["plugin.start_server(bv)<br/>plugin/__init__.py:90"]
    ClearFlag["_mcp_user_stopped = False<br/>plugin/__init__.py:44"]
    
    OpenBinary --> UINotif
    UINotif --> CheckFlag
    CheckFlag -->|Yes| Suppress
    CheckFlag -->|No| TryStart
    TryStart --> CheckRunning
    CheckRunning -->|No| CallStartServer
    CallStartServer --> ClearFlag
    CheckRunning -->|Yes| ClearFlag
```

**Solution:**
1. Manually start the server once using the status button or menu command
2. This clears the suppression flag at [plugin/__init__.py:43-44]()
3. Auto-start will resume on subsequent binary opens

The suppression logic is at [plugin/__init__.py:83-92]().

**Sources:** [plugin/__init__.py:6-8](), [plugin/__init__.py:43-44](), [plugin/__init__.py:64-65](), [plugin/__init__.py:83-92]()

---

## 10.2 Client Configuration Problems

### Auto-Setup Didn't Run

**Symptom:** MCP client doesn't show `binary_ninja_mcp` server option.

**Cause:** Auto-setup may have been skipped due to sentinel file existence, or the client was installed after the plugin.

**Diagnostic Steps:**

| Check | Location | Action |
|-------|----------|--------|
| Sentinel File | `<plugin_dir>/.mcp_auto_setup_done` | Delete to force re-run |
| Virtual Environment | `<plugin_dir>/.venv/` | Must exist with dependencies |
| Client Config | See table below | Check for `mcpServers.binary_ninja_mcp` |

**Client Configuration Paths:**

```mermaid
graph TB
    subgraph Windows
        W_Cline["Cline<br/>%APPDATA%/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
        W_Roo["Roo Code<br/>%APPDATA%/Code/User/globalStorage/<br/>rooveterinaryinc.roo-cline/settings/<br/>mcp_settings.json"]
        W_Claude["Claude Desktop<br/>%APPDATA%/Claude/<br/>claude_desktop_config.json"]
        W_Cursor["Cursor<br/>~/.cursor/mcp.json"]
        W_Windsurf["Windsurf<br/>~/.codeium/windsurf/mcp_config.json"]
    end
    
    subgraph macOS
        M_Cline["Cline<br/>~/Library/Application Support/Code/<br/>User/globalStorage/saoudrizwan.claude-dev/<br/>settings/cline_mcp_settings.json"]
        M_Claude["Claude Desktop<br/>~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
        M_Cursor["Cursor<br/>~/.cursor/mcp.json"]
    end
    
    subgraph Linux
        L_Cline["Cline<br/>~/.config/Code/User/globalStorage/<br/>saoudrizwan.claude-dev/settings/<br/>cline_mcp_settings.json"]
        L_Cursor["Cursor<br/>~/.cursor/mcp.json"]
    end
```

**Solution 1 - Re-run Auto-Setup:**

```bash
cd "<Binary Ninja plugins directory>/repositories/community/plugins/fosdickio_binary_ninja_mcp"
rm .mcp_auto_setup_done
# Restart Binary Ninja - auto-setup runs on plugin load
```

The sentinel check is at [plugin/utils/auto_setup.py:94-114]().

**Solution 2 - Manual Setup:**

```bash
python scripts/mcp_client_installer.py --install
```

This invokes the standalone installer at [scripts/mcp_client_installer.py]().

**Sources:** [plugin/utils/auto_setup.py:51-86](), [plugin/utils/auto_setup.py:88-182](), [README.md:64-73]()

---

### Configuration File Corrupted or Invalid

**Symptom:** MCP client fails to start or shows configuration errors.

**Cause:** The JSON configuration file is malformed, has syntax errors, or contains invalid values.

**Diagnostic:**

```bash
# Test JSON validity
python -m json.tool < path/to/config.json
```

If the file is corrupted, the auto-setup logic handles this defensively at [plugin/utils/auto_setup.py:134-139]() by catching exceptions and skipping the client.

**Solution:**

**Option 1 - Let Auto-Setup Recreate:**
```bash
# Back up existing config
cp path/to/config.json path/to/config.json.bak

# Delete or fix the file, then delete sentinel
cd "<plugin_directory>"
rm .mcp_auto_setup_done

# Restart Binary Ninja to trigger auto-setup
```

**Option 2 - Manual Repair:**

The expected structure is:
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/path/to/.venv/bin/python3",
      "args": ["/path/to/binja_mcp_bridge.py"],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "DYLD_LIBRARY_PATH": "...",
        "BN_DISABLE_USER_PLUGINS": "..."
      }
    }
  }
}
```

The structure is created at [plugin/utils/auto_setup.py:158-164]().

**Sources:** [plugin/utils/auto_setup.py:134-139](), [plugin/utils/auto_setup.py:141-164](), [README.md:77-88]()

---

### Wrong Python Interpreter Path

**Symptom:** MCP client shows error about Python not found or module import failures.

**Cause:** The `command` field in the config points to an incorrect Python interpreter.

**Expected Values:**

| Platform | Expected Path |
|----------|--------------|
| Windows | `<plugin_dir>/.venv/Scripts/python.exe` |
| macOS/Linux | `<plugin_dir>/.venv/bin/python3` |

The paths are computed at [plugin/utils/auto_setup.py:25-33]():

```python
def _venv_python() -> str:
    d = _venv_dir()
    if sys.platform == "win32":
        py = os.path.join(d, "Scripts", "python.exe")
        return py
    return os.path.join(d, "bin", "python3")
```

**Solution:**

1. Verify the virtual environment exists: `ls <plugin_dir>/.venv/`
2. Check the Python executable: `<plugin_dir>/.venv/bin/python3 --version` (or `Scripts\python.exe --version` on Windows)
3. If missing, delete `.venv` and `.mcp_auto_setup_done`, then restart Binary Ninja

The virtual environment creation is at [plugin/utils/auto_setup.py:35-48]().

**Sources:** [plugin/utils/auto_setup.py:25-33](), [plugin/utils/auto_setup.py:35-48]()

---

### Legacy Configuration Key Present

**Symptom:** Configuration has `binary_ninja_mcp_max` key instead of `binary_ninja_mcp`.

**Cause:** Upgrade from an older version of the plugin.

**Auto-Migration:**

The auto-setup system automatically migrates legacy keys at [plugin/utils/auto_setup.py:144-156]():

```python
legacy_key = "binary_ninja_mcp_max"
if legacy_key in servers and server_key not in servers:
    try:
        legacy_cfg = dict(servers[legacy_key])
        # merge env
        if env:
            merged_env = dict(legacy_cfg.get("env", {}))
            merged_env.update(env)
            legacy_cfg["env"] = merged_env
        servers[server_key] = legacy_cfg
    except Exception:
        pass
```

**Solution:**

If auto-migration didn't occur:
1. Manually rename `binary_ninja_mcp_max` to `binary_ninja_mcp` in the config file
2. Restart the MCP client

The old key is preserved to avoid breaking existing setups.

**Sources:** [plugin/utils/auto_setup.py:144-156]()

---

## 10.3 Python Environment Issues

### Virtual Environment Not Created

**Symptom:** No `.venv` directory in plugin folder, or auto-setup fails silently.

**Cause:** System Python detection failed, or insufficient permissions to create directories.

**Diagnostic:**

```bash
cd "<plugin_directory>"
ls -la .venv/  # Should show bin/ or Scripts/ directory

# Test Python detection
python3 --version  # macOS/Linux
python --version   # Windows
```

The virtual environment creation is attempted at [plugin/utils/auto_setup.py:35-48]():

```python
def _ensure_local_venv() -> str:
    vdir = _venv_dir()
    req = os.path.join(_repo_root(), "bridge", "requirements.txt")
    
    try:
        py = create_venv_with_system_python(vdir, req if os.path.exists(req) else None)
        return py if os.path.exists(py) else get_python_executable()
    except Exception:
        return get_python_executable()
```

**Solution:**

**Manual Creation:**
```bash
cd "<plugin_directory>"

# macOS/Linux
python3 -m venv .venv
.venv/bin/pip install -r bridge/requirements.txt

# Windows
python -m venv .venv
.venv\Scripts\pip install -r bridge\requirements.txt
```

If this fails, check:
1. Python 3.12+ is installed: `python3 --version`
2. `venv` module is available: `python3 -m venv --help`
3. Write permissions in plugin directory: `ls -ld <plugin_directory>`

The Python detection logic is in [plugin/utils/python_detection.py]().

**Sources:** [plugin/utils/auto_setup.py:35-48](), [plugin/utils/auto_setup.py:21-23](), [README.md:30]()

---

### Missing Dependencies in Virtual Environment

**Symptom:** MCP bridge fails to start with `ModuleNotFoundError` for packages like `fastmcp`, `httpx`, etc.

**Cause:** The `requirements.txt` wasn't installed into the virtual environment.

**Diagnostic:**

```bash
# Check installed packages
<plugin_dir>/.venv/bin/pip list  # macOS/Linux
<plugin_dir>/.venv/Scripts/pip list  # Windows

# Should include: fastmcp, httpx, pydantic, etc.
```

**Solution:**

```bash
cd "<plugin_directory>"

# macOS/Linux
.venv/bin/pip install -r bridge/requirements.txt

# Windows
.venv\Scripts\pip install -r bridge\requirements.txt
```

If `requirements.txt` is missing or corrupted, check the repository integrity:
```bash
cd "<plugin_directory>"
git status  # If installed via git
# Or reinstall via Plugin Manager
```

The requirements installation occurs in `create_venv_with_system_python` called from [plugin/utils/auto_setup.py:45]().

**Sources:** [plugin/utils/auto_setup.py:42-46](), [README.md:90]()

---

### Python Version Mismatch

**Symptom:** Virtual environment creation fails with Python version errors, or dependencies fail to install.

**Cause:** System Python is older than 3.12 (the minimum required version).

**Diagnostic:**

```bash
python3 --version
# Should be 3.12.0 or higher
```

**Solution:**

**Option 1 - Install Python 3.12+:**
- macOS: `brew install python@3.12`
- Ubuntu/Debian: `sudo apt install python3.12 python3.12-venv`
- Windows: Download from [python.org](https://www.python.org/downloads/)

**Option 2 - Use Specific Python Version:**
```bash
cd "<plugin_directory>"
python3.12 -m venv .venv
.venv/bin/pip install -r bridge/requirements.txt
```

Then update the MCP client configuration to use the correct path to this virtual environment's Python.

**Sources:** [README.md:30]()

---

### Platform-Specific Path Issues

**Symptom:** MCP client can't execute the Python interpreter, or wrong executable is used.

**Windows-Specific Issues:**

The virtual environment uses `Scripts\python.exe` instead of `bin/python3`. This is handled at [plugin/utils/auto_setup.py:27-31]():

```python
if sys.platform == "win32":
    # Always prefer a real Python interpreter (python.exe) for MCP stdio servers.
    # Returning binaryninja.exe here causes the MCP client to fail on Windows.
    py = os.path.join(d, "Scripts", "python.exe")
    return py
```

**Common Windows Error:** Using `binaryninja.exe` instead of `python.exe` causes MCP clients to fail. The code explicitly avoids this at [plugin/utils/auto_setup.py:28-29]().

**macOS-Specific Issues:**

System Integrity Protection (SIP) may interfere with environment variable propagation. The `env` field in the config includes necessary paths:

```json
"env": {
  "DYLD_LIBRARY_PATH": "/Applications/Binary Ninja.app/Contents/MacOS",
  "BN_DISABLE_USER_PLUGINS": "1"
}
```

This environment is copied into the configuration at [plugin/utils/auto_setup.py:163]() via the `copy_python_env` helper.

**Linux-Specific Issues:**

Executable is named `python3` not `python`. The path resolution at [plugin/utils/auto_setup.py:32]() returns `bin/python3`.

**Sources:** [plugin/utils/auto_setup.py:25-33](), [plugin/utils/auto_setup.py:119-124]()

---

## Python Environment Setup Flow

```mermaid
flowchart TD
    Start["Auto-setup triggered<br/>plugin/__init__.py:686-691"]
    CheckSentinel{"Sentinel file<br/>.mcp_auto_setup_done<br/>exists?"}
    CheckExistingConfigs["Check if any client<br/>has binary_ninja_mcp key<br/>auto_setup.py:98-110"]
    HasConfig{"Any config<br/>found?"}
    ReturnEarly["Return 0<br/>Skip setup"]
    GetTargets["_targets() returns<br/>client config paths<br/>auto_setup.py:51-86"]
    CopyEnv["copy_python_env(env)<br/>auto_setup.py:121"]
    EnsureVenv["_ensure_local_venv()<br/>auto_setup.py:35-48"]
    CreateVenv["create_venv_with_system_python<br/>python_detection.py"]
    InstallReqs["pip install -r requirements.txt"]
    VenvSuccess{"Venv created<br/>successfully?"}
    GetSysPython["get_python_executable()<br/>fallback<br/>auto_setup.py:48"]
    IterateClients["For each client in targets<br/>auto_setup.py:127-172"]
    CheckConfigDir{"Config dir<br/>exists?"}
    SkipClient["Skip this client<br/>Continue loop"]
    ReadConfig["Read existing config<br/>or create empty dict<br/>auto_setup.py:131-139"]
    CheckLegacy{"Legacy key<br/>exists?"}
    MigrateLegacy["Copy legacy config<br/>to new key<br/>auto_setup.py:147-156"]
    CreateEntry["Create mcpServers entry<br/>auto_setup.py:158-164"]
    WriteConfig["Write config file<br/>auto_setup.py:166-172"]
    WriteSuccess{"Write<br/>successful?"}
    IncrementCount["modified += 1"]
    CheckModified{"modified > 0?"}
    WriteSentinel["Write sentinel file<br/>auto_setup.py:176-180"]
    ReturnCount["Return modified count"]
    
    Start --> CheckSentinel
    CheckSentinel -->|Yes| CheckExistingConfigs
    CheckSentinel -->|No| GetTargets
    CheckExistingConfigs --> HasConfig
    HasConfig -->|Yes| ReturnEarly
    HasConfig -->|No| GetTargets
    GetTargets --> CopyEnv
    CopyEnv --> EnsureVenv
    EnsureVenv --> CreateVenv
    CreateVenv --> InstallReqs
    InstallReqs --> VenvSuccess
    VenvSuccess -->|No| GetSysPython
    VenvSuccess -->|Yes| IterateClients
    GetSysPython --> IterateClients
    IterateClients --> CheckConfigDir
    CheckConfigDir -->|No| SkipClient
    CheckConfigDir -->|Yes| ReadConfig
    ReadConfig --> CheckLegacy
    CheckLegacy -->|Yes| MigrateLegacy
    CheckLegacy -->|No| CreateEntry
    MigrateLegacy --> WriteConfig
    CreateEntry --> WriteConfig
    WriteConfig --> WriteSuccess
    WriteSuccess -->|Yes| IncrementCount
    WriteSuccess -->|No| SkipClient
    IncrementCount --> IterateClients
    SkipClient --> IterateClients
    IterateClients -->|Done| CheckModified
    CheckModified -->|Yes| WriteSentinel
    CheckModified -->|No| ReturnCount
    WriteSentinel --> ReturnCount
```

**Sources:** [plugin/utils/auto_setup.py:88-182](), [plugin/__init__.py:685-691]()

---

## Configuration File Resolution by Client

The following table maps each supported MCP client to its configuration file location and format:

| Client | Platform | Config Directory | Config File | Server Key |
|--------|----------|------------------|-------------|------------|
| **Cline** | Windows | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| **Roo Code** | Windows | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | `~/.config/Code/User/globalStorage/rooveterinaryinc.roo-cline/settings` | `mcp_settings.json` | `mcpServers.binary_ninja_mcp` |
| **Claude Desktop** | Windows | `%APPDATA%\Claude` | `claude_desktop_config.json` | `mcpServers.binary_ninja_mcp` |
| | macOS | `~/Library/Application Support/Claude` | `claude_desktop_config.json` | `mcpServers.binary_ninja_mcp` |
| | Linux | Not supported | - | - |
| **Cursor** | All | `~/.cursor` | `mcp.json` | `mcpServers.binary_ninja_mcp` |
| **Windsurf** | All | `~/.codeium/windsurf` | `mcp_config.json` | `mcpServers.binary_ninja_mcp` |
| **Claude Code** | All | `~` (home) | `.claude.json` | `mcpServers.binary_ninja_mcp` |
| **LM Studio** | All | `~/.lmstudio` | `mcp.json` | `mcpServers.binary_ninja_mcp` |

**Sources:** [plugin/utils/auto_setup.py:51-86]()

---

## Manual Configuration Verification

If auto-setup completed but the client still doesn't recognize the server, verify the configuration manually:

```bash
# Example for Cline on macOS
CONFIG_FILE="$HOME/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json"

# Check if file exists
ls -l "$CONFIG_FILE"

# Validate JSON structure
python3 -m json.tool < "$CONFIG_FILE"

# Check for binary_ninja_mcp entry
cat "$CONFIG_FILE" | python3 -c "import sys, json; config = json.load(sys.stdin); print('binary_ninja_mcp' in config.get('mcpServers', {}))"

# Verify Python path exists
cat "$CONFIG_FILE" | python3 -c "import sys, json, os; config = json.load(sys.stdin); cmd = config.get('mcpServers', {}).get('binary_ninja_mcp', {}).get('command', ''); print('EXISTS' if os.path.exists(cmd) else f'MISSING: {cmd}')"
```

**Expected Structure:**
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/absolute/path/to/.venv/bin/python3",
      "args": [
        "/absolute/path/to/bridge/binja_mcp_bridge.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "env": {
        "DYLD_LIBRARY_PATH": "/Applications/Binary Ninja.app/Contents/MacOS",
        "BN_DISABLE_USER_PLUGINS": "1"
      }
    }
  }
}
```

**Sources:** [plugin/utils/auto_setup.py:141-172](), [README.md:77-88]()

---

## Getting Further Help

If issues persist after following this guide:

1. **Check Logs:** Binary Ninja log console shows detailed MCP server output
2. **Review README:** [README.md]() contains installation and usage instructions
3. **Check Configuration:** Review [Configuring MCP Clients](#2.3) for setup details
4. **Report Issues:** Open an issue at the GitHub repository with:
   - Binary Ninja version
   - Plugin version
   - Operating system and Python version
   - Relevant log excerpts
   - MCP client being used

**Sources:** [README.md:1-215]()

---

# Page: Server Connection Issues

# Server Connection Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/__init__.py](plugin/__init__.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This page covers troubleshooting server startup failures, connection problems between the MCP bridge and Binary Ninja HTTP server, and port conflicts. For issues configuring MCP clients, see [Client Configuration Problems](#10.2). For Python environment and dependency problems, see [Python Environment Issues](#10.3).

## Overview

The Binary Ninja MCP plugin runs an HTTP server (`MCPServer`) on `localhost:9009` that the MCP bridge connects to. Connection issues typically fall into three categories:

| Issue Type | Symptoms | Common Causes |
|------------|----------|---------------|
| Server Won't Start | Status indicator shows red/stopped | No BinaryView loaded, port conflict, server already running |
| Bridge Can't Connect | MCP tools fail with connection errors | Server not running, port mismatch, timeout before server ready |
| Server Starts but Fails | Server stops immediately after start | Port already in use, permission denied, thread initialization failure |

Sources: [plugin/__init__.py:16-73](), [plugin/server/http_server.py:1-15]()

## Server Startup Flow

Understanding the startup sequence helps identify where failures occur:

```mermaid
sequenceDiagram
    participant User as "User/UI"
    participant Plugin as "BinaryNinjaMCP"
    participant Server as "MCPServer"
    participant Thread as "Server Thread"
    participant Port as "localhost:9009"
    
    User->>Plugin: "start_server(bv)"
    
    alt No BinaryView
        Plugin->>User: "Show error popup"
        Note over Plugin: "No BinaryView is active"
    end
    
    alt Server already running
        Plugin->>Plugin: "Check self.server.server"
        Plugin->>User: "Server is already running"
    end
    
    Plugin->>Server: "binary_ops.current_view = bv"
    Plugin->>Server: "register_view(bv)"
    Plugin->>Server: "start()"
    
    Server->>Port: "Bind to localhost:9009"
    
    alt Port conflict
        Port-->>Server: "OSError: Address already in use"
        Server-->>Plugin: "Exception raised"
        Plugin->>User: "Failed to start: [error]"
    end
    
    Server->>Thread: "Start daemon thread"
    Thread->>Port: "HTTPServer listening"
    Server-->>Plugin: "Success"
    
    Plugin->>User: "Update status indicator"
    Plugin->>User: "Server started popup"
```

**Diagram: Server Startup Sequence with Failure Points**

The startup process has three critical validation points where failures commonly occur: BinaryView availability check, server uniqueness check, and port binding.

Sources: [plugin/__init__.py:16-55](), [plugin/server/http_server.py:1-15]()

## Verifying Server Status

### Using the Status Indicator

The plugin displays a status button in the Binary Ninja status bar:

| Indicator | Meaning | Location |
|-----------|---------|----------|
| 🟢 MCP: Running | Server is active and listening | Bottom left, slightly right of center |
| 🔴 MCP: Stopped | Server is not running | Bottom left, slightly right of center |

The indicator is created by `_ensure_status_indicator()` and updated by `_set_status_indicator(running)`. If the indicator doesn't appear:

1. Check Binary Ninja logs for UI initialization errors
2. Wait 1-2 seconds after Binary Ninja loads (indicator timer retries)
3. Open a binary file to trigger UI notifications

Sources: [plugin/__init__.py:162-289]()

### Using the `/status` Endpoint

Query the status endpoint directly to verify server accessibility:

```bash
curl http://localhost:9009/status
```

Expected response when running:
```json
{
  "loaded": true,
  "filename": "/path/to/binary"
}
```

Expected response when no binary loaded:
```json
{
  "loaded": false,
  "filename": null
}
```

If the request fails with "Connection refused", the server is not running.

Sources: [plugin/server/http_server.py:238-246]()

### Checking Binary Ninja Logs

The plugin logs all server lifecycle events:

```
[INFO] MCP server started successfully on http://localhost:9009
[INFO] Binary Ninja MCP Max plugin stopped successfully
[ERROR] Failed to start MCP server: [error details]
```

View logs via `View > Show Log` in Binary Ninja.

Sources: [plugin/__init__.py:43-55]()

## Server Won't Start

### No BinaryView Loaded

**Problem**: The server requires an active BinaryView before starting.

**Detection**: Popup message "No BinaryView is active, please open a binary first"

**Solution**:
1. Open a binary file in Binary Ninja (`File > Open`)
2. Wait for analysis to begin (progress bar appears)
3. Start server via `Plugins > MCP Server > Start MCP Server` or click status indicator

**Code path**: [plugin/__init__.py:18-22]()

```mermaid
flowchart TD
    Start["User starts server"]
    CheckBV{"bv is None?"}
    ShowPopup["Show 'No BinaryView' popup"]
    Defer["Log: deferring start"]
    CheckRunning{"self.server.server<br/>exists?"}
    AlreadyRunning["Log: already running"]
    SetBV["Set binary_ops.current_view = bv"]
    Register["register_view(bv)"]
    StartServer["server.start()"]
    Success["Server running"]
    
    Start-->CheckBV
    CheckBV-->|Yes|ShowPopup
    ShowPopup-->Defer
    CheckBV-->|No|CheckRunning
    CheckRunning-->|Yes|AlreadyRunning
    CheckRunning-->|No|SetBV
    SetBV-->Register
    Register-->StartServer
    StartServer-->Success
```

**Diagram: BinaryView Validation Flow**

Sources: [plugin/__init__.py:16-36]()

### Server Already Running

**Problem**: Attempting to start when a server instance already exists.

**Detection**: 
- Log message: "MCP Max server already running; skip new start"
- Popup: "Server is already running"

**Solution**: This is not an error. The server is operational. To restart:
1. Click the status indicator (toggles off)
2. Wait for "🔴 MCP: Stopped"
3. Click again to start fresh

**Code path**: [plugin/__init__.py:24-36]()

Sources: [plugin/__init__.py:24-36]()

### Port Already in Use

**Problem**: Another process is using port 9009.

**Detection**: Error message containing "Address already in use" or "OSError"

**Solutions**:

1. **Find the conflicting process**:
   ```bash
   # Linux/macOS
   lsof -i :9009
   
   # Windows
   netstat -ano | findstr :9009
   ```

2. **Terminate the conflicting process** or change the MCP server port:
   - Edit `plugin/core/config.py` 
   - Change `self.port = 9009` to a different port (e.g., 9010)
   - Update MCP bridge configuration to match

3. **Verify another Binary Ninja instance isn't running** with the plugin active

**Prevention**: Stop the server before closing Binary Ninja to ensure clean shutdown.

Sources: [plugin/core/config.py]() (referenced but not in provided files)

### Permission Denied

**Problem**: Operating system blocks port binding due to permissions or firewall.

**Detection**: Error containing "Permission denied" or "Access denied"

**Solutions**:

1. **Port below 1024 (unlikely)**: Elevated privileges required, but plugin uses 9009
2. **Firewall blocking**: 
   - Allow Binary Ninja through firewall for localhost connections
   - Check antivirus software blocking localhost servers
3. **SELinux/AppArmor** (Linux): May restrict Binary Ninja from network operations

**Verification**:
```bash
# Test if port is bindable
python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',9009)); print('OK')"
```

Sources: General networking troubleshooting

### Thread Initialization Failure

**Problem**: Server thread fails to start due to threading issues.

**Detection**: Server appears to start but immediately stops, or no error message appears

**Diagnostic steps**:

1. Check Binary Ninja logs for threading exceptions
2. Verify Python threading is available:
   ```python
   import threading
   print(threading.active_count())
   ```
3. Restart Binary Ninja completely

**Rare causes**:
- Binary Ninja running in restricted environment
- Python threading module corrupted
- Resource exhaustion (too many threads)

Sources: [plugin/server/http_server.py:1-15]() (server uses threading)

## Connection Failures from MCP Bridge

### Bridge Connection Timing

The MCP bridge attempts to connect immediately on startup. If Binary Ninja starts the server after the bridge initializes, connection fails.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Bridge as "binja_mcp_bridge.py"
    participant Server as "MCPServer<br/>localhost:9009"
    
    Client->>Bridge: "Start bridge process"
    Bridge->>Bridge: "Initialize FastMCP"
    Bridge->>Server: "HTTP request to localhost:9009"
    
    alt Server not started yet
        Server-->>Bridge: "Connection refused"
        Bridge->>Bridge: "Wait/retry with timeout"
        Note over Bridge: "Default timeout: 1800s"
    end
    
    alt Server started
        Server-->>Bridge: "200 OK"
        Bridge->>Client: "MCP tools available"
    end
    
    alt Timeout exceeded
        Bridge-->>Client: "Connection error"
        Note over Client: "MCP tools fail"
    end
```

**Diagram: Bridge-to-Server Connection Handshake**

Sources: [README.md:77-88]() (bridge configuration includes timeout)

### Verification Steps

1. **Confirm server is running**:
   ```bash
   curl http://localhost:9009/status
   ```

2. **Verify bridge configuration**:
   - Check `mcpServers.binary_ninja_mcp.command` points to correct Python
   - Check `args` includes correct path to `bridge/binja_mcp_bridge.py`
   - Example:
     ```json
     {
       "command": "/path/to/.venv/bin/python",
       "args": ["/path/to/bridge/binja_mcp_bridge.py"]
     }
     ```

3. **Test direct HTTP access**:
   ```bash
   # Should return function list
   curl http://localhost:9009/functions
   ```

Sources: [README.md:75-90]()

### Common Bridge Errors

| Error Message | Cause | Solution |
|---------------|-------|----------|
| "Connection refused" | Server not running | Start server in Binary Ninja first |
| "Connection timeout" | Server unreachable or slow start | Increase timeout in bridge config |
| "No binary loaded" | Server running but no file open | Open a binary in Binary Ninja |
| "HTTP 404" | Wrong endpoint or server version mismatch | Verify plugin and bridge versions match |

Sources: [plugin/server/http_server.py:216-221]() (binary check), [plugin/server/http_server.py:1627]() (404 handling)

### Port Mismatch

**Problem**: Bridge configured for different port than server uses.

**Detection**: Bridge fails to connect despite server running

**Verification**:
1. Server always uses `localhost:9009` (hardcoded in config)
2. Check bridge logs for connection URL
3. Ensure no proxy or redirect settings affect localhost

**Solution**: Bridge should connect to `http://localhost:9009`. If modified, ensure consistency.

Sources: [plugin/core/config.py]() (server configuration)

## Auto-Start Behavior Issues

### Understanding Auto-Start

The plugin attempts to auto-start when:
- A BinaryView opens or changes
- Binary Ninja launches with a `.bndb` file
- UI notifications fire (`OnViewChange`, `OnAfterOpenFile`)

Auto-start is suppressed if the user manually stopped the server (`_mcp_user_stopped` flag).

Sources: [plugin/__init__.py:83-93]()

### Debugging Auto-Start

```mermaid
flowchart TD
    Event["BinaryView event<br/>(open/change)"]
    CheckStopped{"_mcp_user_stopped<br/>is True?"}
    Suppress["Log: autostart suppressed"]
    TryStart["start_server(bv)"]
    CheckBV{"bv is not None?"}
    CheckRunning{"Server already<br/>running?"}
    Start["Server starts"]
    Skip["Skip start"]
    
    Event-->CheckStopped
    CheckStopped-->|Yes|Suppress
    CheckStopped-->|No|TryStart
    TryStart-->CheckBV
    CheckBV-->|Yes|CheckRunning
    CheckBV-->|No|Skip
    CheckRunning-->|No|Start
    CheckRunning-->|Yes|Skip
```

**Diagram: Auto-Start Decision Flow**

**To enable auto-start after manual stop**:
- Start server manually once (click indicator or menu)
- Auto-start re-enables automatically

**To disable auto-start**:
- Stop server manually (sets `_mcp_user_stopped = True`)
- Remains disabled until next manual start

Sources: [plugin/__init__.py:83-93]()

## Status Indicator Not Appearing

### Indicator Creation Process

The status indicator is created by `_ensure_status_indicator()` which:
1. Queries `UIContext.activeContext()` for main window
2. Accesses `mainWindow.statusBar()`
3. Creates `QPushButton` wrapped in layout
4. Inserts at index 1 in status bar

Sources: [plugin/__init__.py:162-268]()

### Troubleshooting Steps

**If indicator never appears**:

1. **Check UI availability**:
   - Log message "MCP Max UI notifications not installed" indicates headless mode
   - Indicator requires PySide6/Qt UI

2. **Wait for retries**:
   - Indicator timer retries every 500ms
   - Scheduled retries at 200ms, 500ms, 1000ms, 1500ms, 2000ms
   - May take up to 2 seconds to appear

3. **Force indicator creation**:
   - Open or switch to any binary file
   - Triggers `OnViewChange` which calls `_ensure_status_indicator()`

**If indicator shows wrong state**:

1. Click indicator to toggle (forces refresh)
2. Check Binary Ninja logs for server state
3. Query `/status` endpoint directly

Sources: [plugin/__init__.py:292-361]()

### Headless/Non-UI Environments

In headless mode:
- Status indicator unavailable (no UI)
- Server must be started programmatically or via menu commands
- Use `/status` endpoint for monitoring

The plugin registers menu commands that work without UI:
- `Plugins > MCP Server > Start MCP Server`
- `Plugins > MCP Server > Stop MCP Server`

Sources: [plugin/__init__.py:669-679]()

## Diagnostic Checklist

Use this checklist to systematically diagnose connection issues:

### Server-Side Checks

```
☐ Binary Ninja is running with a binary file open
☐ Status indicator shows 🟢 MCP: Running
☐ Binary Ninja log contains "MCP server started successfully"
☐ curl http://localhost:9009/status returns valid JSON
☐ No firewall/antivirus blocking localhost:9009
☐ Only one Binary Ninja instance running with plugin
```

### Bridge-Side Checks

```
☐ MCP client configuration includes binary_ninja_mcp server entry
☐ command path points to .venv/bin/python (or Scripts\python.exe on Windows)
☐ args includes correct path to binja_mcp_bridge.py
☐ MCP client restarted after configuration change
☐ Bridge process running (check task manager/process list)
```

### Connection Validation

```
☐ curl http://localhost:9009/functions returns function list
☐ curl http://localhost:9009/binaries returns binary info
☐ No proxy settings affecting localhost
☐ Server and bridge on same machine
```

Sources: [README.md:75-90](), [plugin/__init__.py:16-73]()

## Advanced Diagnostics

### Enabling Verbose Logging

To see detailed HTTP requests:

1. Open `plugin/server/http_server.py`
2. Locate `log_message()` method [plugin/server/http_server.py:29-30]()
3. Add additional logging in request handlers
4. Monitor Binary Ninja log view

### Testing Server Without Bridge

Use curl to verify server endpoints:

```bash
# Get server status
curl http://localhost:9009/status

# List open binaries
curl http://localhost:9009/binaries

# List functions (requires binary loaded)
curl http://localhost:9009/functions

# Get function names (with pagination)
curl "http://localhost:9009/functions?offset=0&limit=10"
```

If curl succeeds but bridge fails, the issue is in bridge configuration or MCP client setup (see [Client Configuration Problems](#10.2)).

Sources: [plugin/server/http_server.py:223-1632]() (endpoint definitions)

### Network Capture

For persistent issues, capture network traffic:

```bash
# Linux/macOS - capture localhost traffic
tcpdump -i lo -A "port 9009"

# Windows - use Wireshark on loopback adapter
# Filter: tcp.port == 9009
```

Look for:
- SYN packets with no response (server not listening)
- RST packets (connection rejected)
- HTTP requests and responses

Sources: General network diagnostics

## Recovery Procedures

### Clean Restart

If server state becomes inconsistent:

1. Stop server via status indicator or menu
2. Close all binary files in Binary Ninja
3. Wait 5 seconds
4. Open binary file
5. Start server

This clears `_mcp_user_stopped`, resets `BinaryOperations` state, and re-registers views.

Sources: [plugin/__init__.py:57-73]()

### Plugin Reinstall

For persistent issues:

1. Stop server
2. Uninstall plugin via Plugin Manager
3. Delete plugin directory manually:
   - `~/.binaryninja/plugins/repositories/community/plugins/fosdickio_binary_ninja_mcp/`
4. Reinstall via Plugin Manager
5. Restart Binary Ninja

Auto-setup will re-run for MCP clients.

Sources: [README.md:47-62]()

### Port Conflict Resolution

If port 9009 is permanently occupied:

1. Identify the conflicting process:
   ```bash
   lsof -i :9009  # or netstat -ano | findstr :9009
   ```
2. Stop the conflicting service, OR
3. Modify plugin to use different port (requires code change in `config.py`)
4. Update bridge configuration to match new port

Sources: [plugin/core/config.py]() (port configuration)

---

# Page: Client Configuration Problems

# Client Configuration Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [scripts/mcp_client_installer.py](scripts/mcp_client_installer.py)

</details>



This page covers troubleshooting issues related to MCP client configuration, including auto-setup failures, configuration file problems, and client detection issues. For server connection and startup issues, see [Server Connection Issues](#10.1). For Python environment and dependency issues, see [Python Environment Issues](#10.3).

## Overview

Binary Ninja MCP uses an automated configuration system to inject server entries into supported MCP clients. When this process fails or produces incorrect configurations, clients cannot connect to the Binary Ninja MCP server. This page documents common configuration problems and their solutions.

**Sources:** [README.md:1-91](), [plugin/utils/auto_setup.py:1-183](), [scripts/mcp_client_installer.py:1-234]()

## Configuration System Architecture

The following diagram shows how the configuration system detects and configures MCP clients:

```mermaid
graph TD
    AutoSetup["install_mcp_clients()<br/>(auto_setup.py)"]
    Installer["install_mcp_servers()<br/>(mcp_client_installer.py)"]
    
    Targets["_targets() / _config_targets()<br/>Platform-specific paths"]
    Sentinel[".mcp_auto_setup_done<br/>Sentinel file"]
    VenvPython["_ensure_local_venv()<br/>Virtual environment"]
    
    ConfigFiles["Configuration Files"]
    ClineConf["cline_mcp_settings.json"]
    ClaudeConf["claude_desktop_config.json"]
    CursorConf["mcp.json"]
    WindsurfConf["mcp_config.json"]
    ClaudeCodeConf[".claude.json"]
    LMStudioConf["mcp.json (.lmstudio)"]
    
    AutoSetup --> Targets
    Installer --> Targets
    
    AutoSetup --> Sentinel
    AutoSetup --> VenvPython
    Installer --> VenvPython
    
    Targets --> ConfigFiles
    ConfigFiles --> ClineConf
    ConfigFiles --> ClaudeConf
    ConfigFiles --> CursorConf
    ConfigFiles --> WindsurfConf
    ConfigFiles --> ClaudeCodeConf
    ConfigFiles --> LMStudioConf
    
    VenvPython --> |"command field"| ConfigFiles
    
    AutoSetup -.->|"Creates if modified > 0"| Sentinel
```

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-115]()

## Common Configuration Problems

### Configuration File Not Found

**Symptom:** MCP client is installed but auto-setup reports "not found" or skips the client.

**Diagnosis:** The configuration directory or file does not exist at the expected location.

**Root Cause:** Each platform has specific configuration paths defined in `_targets()` and `_config_targets()`:

| Platform | Client | Configuration Path |
|----------|--------|-------------------|
| Windows | Cline | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` |
| Windows | Claude Desktop | `%APPDATA%\Claude\claude_desktop_config.json` |
| Windows | Cursor | `~\.cursor\mcp.json` |
| macOS | Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| macOS | Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Linux | Cline | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |

**Solution:**
1. Launch the MCP client at least once to create its configuration directory
2. Verify the configuration file exists: [plugin/utils/auto_setup.py:128-132]()
3. If missing, manually create the directory and an empty JSON file containing `{}`
4. Re-run the installer: `python scripts/mcp_client_installer.py --install`

**Sources:** [plugin/utils/auto_setup.py:51-86](), [scripts/mcp_client_installer.py:76-115]()

### Invalid JSON in Configuration File

**Symptom:** Setup script reports "invalid JSON" or "Skipping {client} uninstall (invalid JSON)".

**Diagnosis:** The client's configuration file contains malformed JSON.

**Root Cause:** Configuration file corruption or manual editing errors at [scripts/mcp_client_installer.py:146-149]().

**Solution:**
1. Open the configuration file in a text editor
2. Validate JSON syntax using a validator (e.g., `python -m json.tool < config.json`)
3. Common errors:
   - Trailing commas in JSON objects/arrays
   - Missing quotes around strings
   - Unescaped backslashes in Windows paths
4. Fix syntax errors or restore from backup
5. Re-run installation

**Sources:** [scripts/mcp_client_installer.py:142-149]()

### Sentinel File Prevents Re-configuration

**Symptom:** After fixing a configuration issue, auto-setup still doesn't run when Binary Ninja starts.

**Diagnosis:** The `.mcp_auto_setup_done` sentinel file exists and blocks re-execution.

**Root Cause:** The sentinel is created after successful configuration to avoid redundant setup on every Binary Ninja launch: [plugin/utils/auto_setup.py:94-114]().

**Solution:**
1. Delete the sentinel file: `<plugin_root>/.mcp_auto_setup_done`
2. Restart Binary Ninja to trigger auto-setup again
3. Alternatively, use the CLI installer which bypasses the sentinel: `python scripts/mcp_client_installer.py --install`

**Note:** Running `--uninstall` automatically removes the sentinel: [scripts/mcp_client_installer.py:214-224]().

**Sources:** [plugin/utils/auto_setup.py:94-114](), [scripts/mcp_client_installer.py:214-224]()

### Python Path Issues

**Symptom:** Client fails to start the MCP server with errors like "command not found" or "python: not found".

**Diagnosis:** The `command` field in the configuration points to a non-existent Python executable.

**Root Cause:** Virtual environment creation failed or Python path is incorrect.

The configuration uses virtual environment Python: [plugin/utils/auto_setup.py:25-33]()

```mermaid
graph LR
    VenvDir[".venv directory"]
    WinPath["Scripts\python.exe<br/>(Windows)"]
    UnixPath["bin/python3<br/>(Unix/macOS)"]
    Fallback["get_python_executable()<br/>Fallback"]
    
    VenvDir --> WinPath
    VenvDir --> UnixPath
    WinPath -.->|"If missing"| Fallback
    UnixPath -.->|"If missing"| Fallback
```

**Solution:**
1. Verify the `.venv` directory exists in the plugin root
2. Check the Python executable exists:
   - Windows: `<plugin_root>\.venv\Scripts\python.exe`
   - Unix/macOS: `<plugin_root>/.venv/bin/python3`
3. If missing, manually create the virtual environment:
   ```bash
   cd <plugin_root>
   python3 -m venv .venv
   .venv/bin/pip install -r bridge/requirements.txt
   ```
4. Re-run the installer to update configuration paths

**Sources:** [plugin/utils/auto_setup.py:25-48](), [scripts/mcp_client_installer.py:34-54]()

### Bridge Script Path Issues

**Symptom:** Client reports errors like "No such file or directory: binja_mcp_bridge.py".

**Diagnosis:** The `args` field contains an incorrect path to the bridge script.

**Root Cause:** Path resolution issues in `_bridge_entrypoint()`.

**Expected Configuration:**
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "<absolute_path>/.venv/bin/python3",
      "args": ["<absolute_path>/bridge/binja_mcp_bridge.py"]
    }
  }
}
```

**Solution:**
1. Verify the bridge script exists: `<plugin_root>/bridge/binja_mcp_bridge.py`
2. Ensure the `args` field uses an absolute path: [plugin/utils/auto_setup.py:13-14]()
3. Manual fix: Edit the client configuration and replace the `args` value with the absolute path
4. Or re-run: `python scripts/mcp_client_installer.py --install`

**Sources:** [plugin/utils/auto_setup.py:13-14](), [scripts/mcp_client_installer.py:26-27]()

## Platform-Specific Issues

### Windows: APPDATA Variable Not Set

**Symptom:** Auto-setup fails on Windows with no clients detected.

**Diagnosis:** The `APPDATA` environment variable is not set.

**Root Cause:** The code expects `APPDATA` for Windows paths: [plugin/utils/auto_setup.py:54]().

**Solution:**
1. Check if `APPDATA` is set: `echo %APPDATA%`
2. If not set, manually define it: `set APPDATA=%USERPROFILE%\AppData\Roaming`
3. Or modify the config manually using the fallback path: `%USERPROFILE%\AppData\Roaming`

**Sources:** [plugin/utils/auto_setup.py:52-63](), [scripts/mcp_client_installer.py:82-92]()

### macOS: Library Directory Permissions

**Symptom:** Cannot write to configuration files on macOS.

**Diagnosis:** Permission denied when writing to `~/Library/Application Support/`.

**Solution:**
1. Check directory permissions: `ls -la ~/Library/Application\ Support/`
2. Fix ownership if needed: `chown -R $USER ~/Library/Application\ Support/Claude`
3. Ensure parent directories are writable
4. Re-run installation

**Sources:** [plugin/utils/auto_setup.py:64-73](), [scripts/mcp_client_installer.py:93-102]()

### Linux: Claude Desktop Not Supported

**Symptom:** Claude Desktop client is not auto-configured on Linux.

**Diagnosis:** Claude Desktop is not officially supported on Linux.

**Root Cause:** The `_targets()` function excludes Claude Desktop for Linux: [plugin/utils/auto_setup.py:74-83]().

**Solution:**
- Use a supported client (Cline, Cursor, Windsurf, etc.) on Linux
- Or configure Claude Desktop manually if running under compatibility layer

**Sources:** [plugin/utils/auto_setup.py:74-83](), [scripts/mcp_client_installer.py:103-113]()

## Client-Specific Issues

### Cline/Roo Code: Settings Directory Not Created

**Symptom:** Auto-setup cannot find Cline or Roo Code configuration.

**Root Cause:** VS Code extensions create their settings directories only after first use.

**Expected Paths:**
- Cline: `saoudrizwan.claude-dev/settings/cline_mcp_settings.json`
- Roo Code: `rooveterinaryinc.roo-cline/settings/mcp_settings.json`

**Solution:**
1. Open VS Code
2. Activate the Cline/Roo Code extension at least once
3. Close VS Code to ensure settings are written
4. Re-run: `python scripts/mcp_client_installer.py --install`

**Sources:** [plugin/utils/auto_setup.py:56-57](), [plugin/utils/auto_setup.py:66-67](), [plugin/utils/auto_setup.py:76-77]()

### Cursor: Hidden Directory Issues

**Symptom:** Cursor configuration not found despite Cursor being installed.

**Root Cause:** The `.cursor` directory is hidden and may not exist until Cursor runs.

**Solution:**
1. Launch Cursor IDE at least once
2. Verify directory exists: `ls -la ~/.cursor` (Unix/macOS) or `dir %USERPROFILE%\.cursor` (Windows)
3. If missing, create manually: `mkdir ~/.cursor` and add `mcp.json` with `{}`
4. Re-run installation

**Sources:** [plugin/utils/auto_setup.py:59](), [plugin/utils/auto_setup.py:69](), [plugin/utils/auto_setup.py:79]()

### Windsurf: Codeium Directory Structure

**Symptom:** Windsurf not auto-configured.

**Root Cause:** Windsurf uses `.codeium/windsurf` nested structure which may not exist.

**Solution:**
1. Launch Windsurf at least once
2. Verify: `~/.codeium/windsurf/mcp_config.json` exists
3. Create if missing: `mkdir -p ~/.codeium/windsurf && echo '{}' > ~/.codeium/windsurf/mcp_config.json`
4. Re-run installation

**Sources:** [plugin/utils/auto_setup.py:60](), [plugin/utils/auto_setup.py:70](), [plugin/utils/auto_setup.py:80]()

## Configuration Validation

The following diagram shows the validation flow when configuration is read:

```mermaid
graph TD
    Start["Read config file"]
    Exists{{"File exists?"}}
    Parse{{"Valid JSON?"}}
    HasServers{{"Has mcpServers?"}}
    HasKey{{"Has binary_ninja_mcp?"}}
    
    EmptyConfig["config = {}"]
    ParseError["Skip (invalid JSON)"]
    CreateServers["config['mcpServers'] = {}"]
    InstallServer["Install server entry"]
    AlreadyInstalled["Already configured"]
    
    Start --> Exists
    Exists -->|No| EmptyConfig
    Exists -->|Yes| Parse
    Parse -->|No| ParseError
    Parse -->|Yes| HasServers
    EmptyConfig --> CreateServers
    HasServers -->|No| CreateServers
    HasServers -->|Yes| HasKey
    HasKey -->|No| InstallServer
    HasKey -->|Yes| AlreadyInstalled
    CreateServers --> InstallServer
```

**Sources:** [scripts/mcp_client_installer.py:139-178]()

## Manual Configuration Verification

To verify a client configuration manually:

**Step 1: Locate Configuration File**

Use this table to find your client's configuration file:

| Client | Platform | Configuration File Path |
|--------|----------|------------------------|
| Cline | All | See platform-specific paths above |
| Claude Desktop | Windows/macOS | `{platform_path}/claude_desktop_config.json` |
| Cursor | All | `~/.cursor/mcp.json` |
| Windsurf | All | `~/.codeium/windsurf/mcp_config.json` |
| Claude Code | All | `~/.claude.json` |
| LM Studio | All | `~/.lmstudio/mcp.json` |

**Step 2: Verify JSON Structure**

The configuration must contain:
```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "<absolute_path_to_python>",
      "args": ["<absolute_path_to_bridge_script>"],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

**Step 3: Validate Paths**

Check that both paths are absolute and valid:
```bash
# Test command path
<command_path> --version

# Test args path
ls -l <args_path>
```

**Step 4: Check Environment Variables (if present)**

Some installations include `env` field with Python environment variables: [scripts/mcp_client_installer.py:162-169]()

**Sources:** [README.md:75-90](), [scripts/mcp_client_installer.py:117-194]()

## Using the CLI Installer

For troubleshooting configuration issues, the standalone installer provides more control:

```bash
# Print current configuration template
python scripts/mcp_client_installer.py --config

# Force reinstall all clients
python scripts/mcp_client_installer.py --install

# Remove all configurations
python scripts/mcp_client_installer.py --uninstall

# Quiet mode (less output)
python scripts/mcp_client_installer.py --install --quiet
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `install_mcp_servers()` | [scripts/mcp_client_installer.py:117-194]() | Main installation/uninstallation logic |
| `print_mcp_config()` | [scripts/mcp_client_installer.py:60-73]() | Generate generic config template |
| `_config_targets()` | [scripts/mcp_client_installer.py:76-115]() | Platform-specific configuration paths |
| `ensure_local_venv()` | [scripts/mcp_client_installer.py:45-54]() | Create/verify virtual environment |

**Sources:** [scripts/mcp_client_installer.py:196-233]()

## Legacy Configuration Migration

**Symptom:** Old installations used `binary_ninja_mcp_max` as the server key.

**Root Cause:** Earlier versions used a different key name.

**Migration Logic:** The auto-setup system automatically copies legacy configurations: [plugin/utils/auto_setup.py:144-156]()

**Manual Migration:**
1. Open your client configuration file
2. Find the `binary_ninja_mcp_max` entry under `mcpServers`
3. Copy its entire configuration
4. Create a new entry with key `binary_ninja_mcp`
5. Optional: Remove the old `binary_ninja_mcp_max` entry
6. Save the file

**Sources:** [plugin/utils/auto_setup.py:144-156]()

## Configuration Environment Variables

Some configurations include environment variables for Python discovery: [scripts/mcp_client_installer.py:166-169]()

**Common Variables:**
- `PYTHONPATH`: Custom module search paths
- `PATH`: Directory containing Python executable
- `LD_LIBRARY_PATH` (Linux): Shared library paths
- `DYLD_LIBRARY_PATH` (macOS): Dynamic library paths

**Preservation Logic:**
The installer preserves existing environment variables when updating: [scripts/mcp_client_installer.py:162-164]()

**Sources:** [scripts/mcp_client_installer.py:162-178]()

## Testing Configuration

To verify your configuration is correct:

**Test 1: Manual Server Launch**
```bash
# Use the exact command from your config
cd <plugin_root>
.venv/bin/python3 bridge/binja_mcp_bridge.py
```

Expected output: Server should start and wait for stdin (MCP protocol uses stdio).

**Test 2: Configuration Syntax**
```bash
# Validate JSON
python -m json.tool < <config_file>
```

**Test 3: Path Resolution**
```bash
# Test command path
<command_from_config> --version

# Test bridge script path
ls -l <args_from_config>
```

**Sources:** [README.md:63-90]()

## Summary of Configuration Files

```mermaid
graph TB
    subgraph "Configuration Storage"
        Win["Windows Configs"]
        Mac["macOS Configs"]
        Linux["Linux Configs"]
    end
    
    subgraph "Written By"
        AutoSetup["auto_setup.py<br/>install_mcp_clients()"]
        CliInstaller["mcp_client_installer.py<br/>install_mcp_servers()"]
    end
    
    subgraph "Control Files"
        Sentinel[".mcp_auto_setup_done"]
        Venv[".venv/"]
    end
    
    AutoSetup --> Win
    AutoSetup --> Mac
    AutoSetup --> Linux
    AutoSetup --> Sentinel
    
    CliInstaller --> Win
    CliInstaller --> Mac
    CliInstaller --> Linux
    
    AutoSetup -.->|"Creates"| Venv
    CliInstaller -.->|"Creates"| Venv
    
    Sentinel -.->|"Blocks"| AutoSetup
```

**Sources:** [plugin/utils/auto_setup.py:88-183](), [scripts/mcp_client_installer.py:117-194]()

---

# Page: Python Environment Issues

# Python Environment Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/utils/auto_setup.py](plugin/utils/auto_setup.py)
- [plugin/utils/python_detection.py](plugin/utils/python_detection.py)

</details>



This page addresses common problems related to Python interpreter detection, virtual environment creation, and dependency management in Binary Ninja MCP. These issues typically manifest as MCP bridge failures, import errors, or auto-setup problems.

For issues related to server startup and connectivity, see [Server Connection Issues](#10.1). For MCP client configuration problems, see [Client Configuration Problems](#10.2).

## Python Environment Architecture

Binary Ninja MCP requires a proper Python environment to run the MCP bridge (`binja_mcp_bridge.py`). The system must distinguish between Binary Ninja's embedded Python interpreter and the system Python, then create an isolated virtual environment with the necessary dependencies.

### Python Detection Priority

The system uses a hierarchical approach to locate a suitable Python interpreter for running the MCP bridge:

```mermaid
graph TD
    Start["get_python_executable()"]
    CheckVenv["Check VIRTUAL_ENV<br/>environment variable"]
    VenvExists{"Virtual env<br/>exists?"}
    UseVenv["Use venv Python<br/>Scripts/python.exe or bin/python3"]
    
    CheckPlatform{"Platform?"}
    CheckBN["is_binary_ninja_python()<br/>Check if sys.executable<br/>is Binary Ninja's Python"]
    IsBN{"Is Binary<br/>Ninja Python?"}
    
    TrySystem["Try system Python candidates<br/>get_system_python_candidates()"]
    SystemFound{"System Python<br/>found?"}
    UseSystem["Use system Python"]
    
    CheckSysPath["Check sys.path for<br/>.zip embedded layout"]
    ZipFound{"Found .zip<br/>layout?"}
    InferPath["Infer Python path<br/>from zip location"]
    
    Fallback["Fallback to sys.executable"]
    
    Start --> CheckVenv
    CheckVenv --> VenvExists
    VenvExists -->|Yes| UseVenv
    VenvExists -->|No| CheckPlatform
    
    CheckPlatform -->|macOS/Linux| CheckBN
    CheckPlatform -->|Windows| CheckSysPath
    
    CheckBN --> IsBN
    IsBN -->|Yes| TrySystem
    IsBN -->|No| CheckSysPath
    
    TrySystem --> SystemFound
    SystemFound -->|Yes| UseSystem
    SystemFound -->|No| CheckSysPath
    
    CheckSysPath --> ZipFound
    ZipFound -->|Yes| InferPath
    ZipFound -->|No| Fallback
```

**Sources:** [plugin/utils/python_detection.py:45-91]()

### Virtual Environment Creation Flow

The auto-setup system creates a local virtual environment to isolate the bridge's dependencies from Binary Ninja's Python environment:

```mermaid
sequenceDiagram
    participant Setup as auto_setup.py
    participant Detection as python_detection.py
    participant VenvModule as venv/subprocess
    participant FS as File System
    
    Setup->>Detection: create_venv_with_system_python(venv_dir, requirements.txt)
    Detection->>FS: Check if .venv/bin/python3 exists
    
    alt Venv needs recreation
        Detection->>Detection: Determine platform
        
        alt Windows
            Detection->>VenvModule: subprocess.run(["py", "-3", "-m", "venv", venv_dir])
        else macOS/Linux
            Detection->>Detection: get_system_python_candidates()
            loop Try each candidate
                Detection->>VenvModule: subprocess.run([python_path, "-m", "venv", venv_dir])
                alt Success
                    Detection->>Detection: Break loop
                end
            end
        end
        
        alt System methods failed
            Detection->>VenvModule: venv.EnvBuilder(with_pip=True).create(venv_dir)
        end
        
        Detection->>VenvModule: subprocess.run([venv_python, "-m", "pip", "install", "-r", requirements.txt])
    end
    
    Detection-->>Setup: Return venv_python path
```

**Sources:** [plugin/utils/python_detection.py:94-179](), [plugin/utils/auto_setup.py:35-48]()

## Common Issues and Solutions

### Issue 1: Binary Ninja Python Used Instead of System Python

**Symptom:** MCP bridge fails to start with import errors or module not found errors, even though dependencies are installed.

**Cause:** The virtual environment was created using Binary Ninja's embedded Python interpreter instead of the system Python. Binary Ninja's Python has limited packages and cannot run the MCP bridge.

**Detection:** Check if the venv Python is a Binary Ninja interpreter:

| Platform | Check Location | Binary Ninja Indicator |
|----------|---------------|------------------------|
| Windows | `.venv\Scripts\python.exe` | Path contains `binaryninja.exe` |
| macOS | `.venv/bin/python3` | Path contains "Binary Ninja" |
| Linux | `.venv/bin/python3` | Path contains "Binary Ninja" or "binaryninja" |

**Solution:**

1. Delete the existing virtual environment:
   ```bash
   # Navigate to the Binary Ninja MCP plugin directory
   rm -rf .venv
   ```

2. Ensure system Python is accessible:
   ```bash
   # macOS/Linux
   which python3
   
   # Windows
   py --version
   ```

3. Manually recreate the virtual environment:
   ```bash
   # macOS/Linux
   /usr/bin/python3 -m venv .venv
   source .venv/bin/activate
   pip install -r bridge/requirements.txt
   
   # Windows
   py -3 -m venv .venv
   .venv\Scripts\activate
   pip install -r bridge\requirements.txt
   ```

**Code Reference:** The system attempts to detect Binary Ninja Python using `is_binary_ninja_python()` [plugin/utils/python_detection.py:33-42]() and forces recreation if detected [plugin/utils/python_detection.py:123-132]().

**Sources:** [plugin/utils/python_detection.py:33-42](), [plugin/utils/python_detection.py:94-179]()

### Issue 2: No System Python Found (macOS/Linux)

**Symptom:** Auto-setup completes but bridge fails to start. MCP clients report "command not found" or similar errors.

**Cause:** System Python is not installed or not in expected locations. The detection logic checks specific paths but may miss custom Python installations.

**System Python Candidates:**

| Platform | Priority 1 | Priority 2 | Priority 3 |
|----------|-----------|-----------|-----------|
| macOS | `/opt/homebrew/bin/python3` | `/usr/local/bin/python3` | `/usr/bin/python3` |
| Linux | `/usr/bin/python3` | `/usr/local/bin/python3` | N/A |
| Windows | `py` (launcher) | `python.exe` | `python3.exe` |

**Solution:**

1. Install Python 3 using your system's package manager:
   ```bash
   # macOS (Homebrew)
   brew install python3
   
   # Ubuntu/Debian
   sudo apt-get install python3 python3-venv
   
   # Fedora/RHEL
   sudo dnf install python3
   ```

2. Verify Python is in the expected location:
   ```bash
   ls -l /usr/bin/python3  # or /opt/homebrew/bin/python3 on macOS
   ```

3. Re-run the installer:
   ```bash
   python3 mcp_client_installer.py --install
   ```

**Code Reference:** Candidate paths are defined in `get_system_python_candidates()` [plugin/utils/python_detection.py:12-30]().

**Sources:** [plugin/utils/python_detection.py:12-30](), [plugin/utils/python_detection.py:68-73]()

### Issue 3: Windows Python Launcher Not Available

**Symptom:** Auto-setup fails on Windows with "py: command not found" error.

**Cause:** The Python launcher (`py.exe`) is not installed or not in PATH. This typically happens with manual Python installations that don't include the launcher.

**Solution:**

1. Verify Python launcher availability:
   ```cmd
   py --version
   ```

2. If not available, install Python from python.org with the launcher option enabled, or manually create the virtual environment:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r bridge\requirements.txt
   ```

3. Update the client configuration manually to use the full path:
   ```json
   {
     "mcpServers": {
       "binary_ninja_mcp": {
         "command": "C:\\path\\to\\Binary Ninja MCP\\.venv\\Scripts\\python.exe",
         "args": ["bridge\\binja_mcp_bridge.py"]
       }
     }
   }
   ```

**Code Reference:** Windows venv creation attempts to use the Python launcher first [plugin/utils/python_detection.py:139-148]().

**Sources:** [plugin/utils/python_detection.py:139-148](), [plugin/utils/python_detection.py:18-19]()

### Issue 4: Dependency Installation Failures

**Symptom:** Virtual environment is created but dependencies fail to install. MCP bridge crashes with import errors.

**Cause:** Network issues, pip version too old, or incompatible package versions.

**Solution:**

1. Activate the virtual environment and upgrade pip:
   ```bash
   # macOS/Linux
   source .venv/bin/activate
   pip install --upgrade pip
   
   # Windows
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   ```

2. Manually install dependencies with verbose output:
   ```bash
   pip install -r bridge/requirements.txt -v
   ```

3. If specific packages fail, check for platform-specific requirements:
   ```bash
   # Check installed packages
   pip list
   
   # Verify fastmcp is installed
   pip show fastmcp
   ```

4. For SSL/certificate errors, try:
   ```bash
   pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r bridge/requirements.txt
   ```

**Code Reference:** Requirements installation is attempted in `create_venv_with_system_python()` [plugin/utils/python_detection.py:169-177]().

**Sources:** [plugin/utils/python_detection.py:169-177](), [plugin/utils/auto_setup.py:42-46]()

### Issue 5: Environment Variables Not Propagated

**Symptom:** MCP bridge fails to start with import errors, despite virtual environment being correct. Often affects systems with custom Python configurations.

**Cause:** Python-related environment variables (e.g., `PYTHONPATH`, `PYTHONHOME`) are not propagated to the MCP bridge process.

**Relevant Environment Variables:**

| Variable | Purpose | Impact if Missing |
|----------|---------|-------------------|
| `PYTHONHOME` | Specifies Python installation root | Import failures for standard library |
| `PYTHONPATH` | Additional module search paths | Custom modules not found |
| `PYTHONSAFEPATH` | Controls sys.path initialization | Security/isolation issues |
| `PYTHONPLATLIBDIR` | Platform-specific library directory | Platform modules not found |

**Solution:**

1. Check what variables are being copied:
   ```python
   import os
   vars = ["PYTHONHOME", "PYTHONPATH", "PYTHONSAFEPATH", 
           "PYTHONPLATLIBDIR", "PYTHONPYCACHEPREFIX",
           "PYTHONNOUSERSITE", "PYTHONUSERBASE"]
   for v in vars:
       print(f"{v}: {os.environ.get(v, 'NOT SET')}")
   ```

2. Manually add required variables to client configuration:
   ```json
   {
     "mcpServers": {
       "binary_ninja_mcp": {
         "command": ".venv/bin/python3",
         "args": ["bridge/binja_mcp_bridge.py"],
         "env": {
           "PYTHONPATH": "/custom/python/modules",
           "PYTHONHOME": "/usr/local"
         }
       }
     }
   }
   ```

**Code Reference:** Environment variable copying is handled by `copy_python_env()` [plugin/utils/python_detection.py:182-208]() and used during auto-setup [plugin/utils/auto_setup.py:120-121]().

**Sources:** [plugin/utils/python_detection.py:182-208](), [plugin/utils/auto_setup.py:120-121](), [plugin/utils/auto_setup.py:149-164]()

## Environment Variable Propagation

The auto-setup system copies Python-related environment variables from Binary Ninja's process to the MCP bridge configuration:

```mermaid
graph LR
    BN["Binary Ninja Process<br/>Environment Variables"]
    Copy["copy_python_env()<br/>Filter Python variables"]
    Config["Client Configuration<br/>env section"]
    Bridge["MCP Bridge Process<br/>Inherited environment"]
    
    BN -->|"PYTHONHOME<br/>PYTHONPATH<br/>PYTHONSAFEPATH<br/>etc."| Copy
    Copy -->|"Only Python-related vars"| Config
    Config -->|"Passed via MCP client"| Bridge
    
    style Copy fill:#f9f9f9
    style Config fill:#f9f9f9
```

**Sources:** [plugin/utils/python_detection.py:182-208](), [plugin/utils/auto_setup.py:120-121]()

## Diagnostic Commands

### Check Virtual Environment Status

```bash
# Navigate to Binary Ninja MCP plugin directory
cd ~/Library/Application\ Support/Binary\ Ninja/plugins/Binary\ Ninja\ MCP  # macOS
cd ~/.binaryninja/plugins/Binary\ Ninja\ MCP  # Linux
cd %APPDATA%\Binary Ninja\plugins\Binary Ninja MCP  # Windows

# Check if venv exists
ls -la .venv

# Check venv Python
.venv/bin/python3 --version  # macOS/Linux
.venv\Scripts\python.exe --version  # Windows

# Check installed packages
.venv/bin/python3 -m pip list  # macOS/Linux
.venv\Scripts\python.exe -m pip list  # Windows
```

### Verify System Python

```bash
# Check system Python availability
which python3  # macOS/Linux
where python  # Windows
py --version  # Windows (launcher)

# Test venv creation manually
python3 -m venv test_venv  # macOS/Linux
py -3 -m venv test_venv  # Windows
```

### Test MCP Bridge Manually

```bash
# Activate venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate  # Windows

# Try running bridge directly
python bridge/binja_mcp_bridge.py

# Check for import errors
python -c "import fastmcp; print(fastmcp.__version__)"
```

### Check Client Configuration

```bash
# Cline (VSCode)
cat ~/Library/Application\ Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json  # macOS

# Claude Desktop
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json  # macOS

# Look for binary_ninja_mcp entry
jq '.mcpServers.binary_ninja_mcp' config_file.json
```

**Sources:** [plugin/utils/auto_setup.py:51-85](), [plugin/utils/python_detection.py:12-91]()

## Platform-Specific Considerations

### macOS

- **Homebrew Python Location:** Python installed via Homebrew is at `/opt/homebrew/bin/python3` on Apple Silicon Macs
- **System Python:** macOS may have outdated system Python at `/usr/bin/python3`
- **Preferred Installation:** Use Homebrew for most reliable setup: `brew install python3`
- **Binary Ninja Location:** Plugin directory is typically at `~/Library/Application Support/Binary Ninja/plugins/`

### Linux

- **System Python:** Most distributions include Python 3 by default at `/usr/bin/python3`
- **Venv Module:** Some distributions require separate package: `sudo apt-get install python3-venv`
- **Permissions:** Ensure user has write access to plugin directory
- **Binary Ninja Location:** Plugin directory is typically at `~/.binaryninja/plugins/`

### Windows

- **Python Launcher:** Preferred method is using the `py` launcher for venv creation
- **Path Issues:** Windows path separators must be handled correctly (`\` vs `/`)
- **Binary Ninja Python:** Windows version may include `binaryninja.exe` launcher that should not be used for venv
- **Script Directory:** Virtual environment executables are in `Scripts\` not `bin\`

**Sources:** [plugin/utils/python_detection.py:18-30](), [plugin/utils/python_detection.py:108-111](), [plugin/utils/auto_setup.py:53-85]()

## Manual Virtual Environment Setup

If auto-setup fails completely, you can manually create and configure the environment:

```mermaid
flowchart TD
    Start["Manual Setup Required"]
    
    CreateVenv["Create virtual environment<br/>python3 -m venv .venv"]
    ActivateVenv["Activate environment<br/>source .venv/bin/activate"]
    InstallDeps["Install dependencies<br/>pip install -r bridge/requirements.txt"]
    
    FindPath["Find venv Python path<br/>.venv/bin/python3 or<br/>.venv/Scripts/python.exe"]
    EditConfig["Edit client config file<br/>Update command and args"]
    
    TestBridge["Test bridge manually<br/>python bridge/binja_mcp_bridge.py"]
    Success{"Bridge<br/>starts?"}
    
    RestartClient["Restart MCP client"]
    Done["Manual setup complete"]
    
    Debug["Debug import errors<br/>Check dependencies"]
    
    Start --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDeps
    InstallDeps --> FindPath
    FindPath --> EditConfig
    EditConfig --> TestBridge
    TestBridge --> Success
    Success -->|Yes| RestartClient
    Success -->|No| Debug
    RestartClient --> Done
    Debug --> InstallDeps
```

**Example manual configuration:**

```json
{
  "mcpServers": {
    "binary_ninja_mcp": {
      "command": "/absolute/path/to/.venv/bin/python3",
      "args": ["/absolute/path/to/bridge/binja_mcp_bridge.py"],
      "timeout": 1800,
      "disabled": false
    }
  }
}
```

**Important:** Use absolute paths in manual configurations to avoid path resolution issues.

**Sources:** [plugin/utils/auto_setup.py:124-164](), [plugin/utils/python_detection.py:94-179]()

## Troubleshooting Checklist

When encountering Python environment issues:

| Step | Check | Command | Expected Result |
|------|-------|---------|-----------------|
| 1 | System Python exists | `python3 --version` or `py --version` | Python 3.8+ |
| 2 | Venv module available | `python3 -m venv --help` | Help text displayed |
| 3 | Virtual environment exists | `ls .venv/bin/python3` | File exists |
| 4 | Venv is not Binary Ninja Python | `.venv/bin/python3 -c "import sys; print(sys.executable)"` | Path does not contain "Binary Ninja" |
| 5 | Dependencies installed | `.venv/bin/python3 -m pip list` | Shows `fastmcp` and other packages |
| 6 | Bridge can be imported | `.venv/bin/python3 -c "import sys; sys.path.insert(0, 'bridge'); import binja_mcp_bridge"` | No import errors |
| 7 | Client config has correct command | `jq '.mcpServers.binary_ninja_mcp.command' config.json` | Points to venv Python |
| 8 | Sentinel file exists | `ls .mcp_auto_setup_done` | File exists |

**Sources:** [plugin/utils/auto_setup.py:88-182](), [plugin/utils/python_detection.py:45-179]()