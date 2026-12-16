<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 1 Overview · fetched 2026-11-16 -->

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

