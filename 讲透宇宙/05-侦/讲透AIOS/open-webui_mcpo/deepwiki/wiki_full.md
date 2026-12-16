# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcpo/main.py](src/mcpo/main.py)

</details>



This document provides a comprehensive technical overview of MCPO (Model Context Protocol to OpenAPI), a proxy gateway that automatically translates MCP tools into OpenAPI-compatible HTTP endpoints. This page covers the core architecture, fundamental concepts, and high-level capabilities.

For detailed information on the project's role and architecture philosophy, see [What is MCPO?](#1.1). For setup instructions and basic usage, see [Installation & Quick Start](#1.2).

## What is MCPO?

MCPO is a FastAPI-based proxy server that bridges the gap between MCP (Model Context Protocol) servers and standard HTTP/OpenAPI clients [README.md:3-5](). It automatically discovers MCP tools, generates corresponding Pydantic models, creates FastAPI endpoints, and produces OpenAPI documentation—all without requiring manual configuration or code generation steps [README.md:19-21]().

The system solves key limitations of raw MCP implementations:
- **Security**: Adds authentication (API Keys, OAuth 2.1) to otherwise insecure stdio communication [README.md:13-17](), [src/mcpo/main.py:22]().
- **Compatibility**: Provides standard OpenAPI interfaces that work with existing LLM agents and SDKs [README.md:5-7]().
- **Documentation**: Auto-generates interactive Swagger/OpenAPI docs for every exposed tool [README.md:73]().
- **Lifecycle Management**: Manages MCP sessions and transparently handles reconnections [src/mcpo/main.py:56-60]().

**System Architecture Overview**

```mermaid
graph TB
    subgraph "External_Systems" ["External Systems"]
        HTTP_Clients["HTTP/OpenAPI Clients"]
        MCP_stdio["MCP Server (stdio)"]
        MCP_SSE["MCP Server (SSE)"] 
        MCP_HTTP["MCP Server (streamable-http)"]
    end
    
    subgraph "MCPO_Core" ["MCPO Core System"]
        CLI_Entry["main() Entry Point<br/>[src/mcpo/main.py]"]
        FastAPI_App["FastAPI Instance<br/>[main.py:365]"]
        Auth_Middleware["APIKeyMiddleware<br/>[src/mcpo/utils/auth.py]"]
        Config_Watcher["ConfigWatcher<br/>[src/mcpo/utils/config_watcher.py]"]
        Conn_Manager["MCPConnectionManager<br/>[src/mcpo/main.py:56]"]
    end
    
    subgraph "Dynamic_Components" ["Dynamic Components"]
        Sub_Apps["Sub-Applications<br/>[Mount points]"]
        Tool_Endpoints["get_tool_handler<br/>[src/mcpo/utils/main.py]"]
        Pydantic_Models["get_model_fields<br/>[src/mcpo/utils/main.py]"]
    end
    
    HTTP_Clients --> FastAPI_App
    FastAPI_App --> Auth_Middleware
    FastAPI_App --> Config_Watcher
    FastAPI_App --> Sub_Apps
    Sub_Apps --> Tool_Endpoints
    Tool_Endpoints --> Pydantic_Models
    Tool_Endpoints --> Conn_Manager
    Conn_Manager --> MCP_stdio
    Conn_Manager --> MCP_SSE
    Conn_Manager --> MCP_HTTP
```

Sources: [src/mcpo/main.py:56-187](), [src/mcpo/main.py:365-540](), [README.md:1-27]()

## Core Components

MCPO's architecture centers around a main FastAPI application that dynamically creates sub-applications for each configured MCP server using the `Mount` pattern [src/mcpo/main.py:15](), [src/mcpo/main.py:488-510]().

**Request Processing Pipeline**

```mermaid
flowchart TD
    Client_Request["HTTP Client Request"]
    Main_App["FastAPI Application<br/>[src/mcpo/main.py]"]
    Auth_Check["get_verify_api_key<br/>[src/mcpo/utils/auth.py]"]
    
    subgraph "MCP_Integration" ["MCP Integration Layer"]
        Session_Mgmt["MCPConnectionManager.get_session()<br/>[src/mcpo/main.py:92]"]
        Tool_Discovery["session.list_tools()<br/>[MCP Protocol]"]
        Schema_Proc["get_model_fields<br/>[src/mcpo/utils/main.py:24]"]
        Tool_Call["session.call_tool()<br/>[MCP Protocol]"]
    end
    
    subgraph "Response_Processing" ["Response Processing"]
        Response_Handler["get_tool_handler<br/>[src/mcpo/utils/main.py:25]"]
        OpenAPI_Response["HTTP JSON Response"]
    end
    
    Client_Request --> Main_App
    Main_App --> Auth_Check
    Auth_Check --> Session_Mgmt
    Session_Mgmt --> Tool_Discovery
    Tool_Discovery --> Schema_Proc
    Schema_Proc --> Tool_Call
    Tool_Call --> Response_Handler
    Response_Handler --> OpenAPI_Response
    OpenAPI_Response --> Client_Request
```

Sources: [src/mcpo/main.py:56-118](), [src/mcpo/utils/main.py:23-27](), [README.md:32-73]()

## Communication Modes

MCPO supports three distinct MCP server communication protocols, normalized via `normalize_server_type` [src/mcpo/main.py:26]():

| Mode | Configuration | Transport Implementation | Use Case |
|------|---------------|--------------------------|----------|
| `stdio` | `command` + `args` | `stdio_client` [src/mcpo/main.py:19]() | Local process execution |
| `sse` | `url` + `headers` | `sse_client` [src/mcpo/main.py:18]() | Server-Sent Events |
| `streamable-http` | `url` + `oauth` | `streamablehttp_client` [src/mcpo/main.py:20]() | HTTP streaming with Auth |

Sources: [src/mcpo/main.py:166-186](), [README.md:43-59](), [README.md:143-160]()

## Key Capabilities

### Dynamic Endpoint Generation
MCPO inspects MCP tool schemas at runtime and generates FastAPI routes. It converts JSON Schema tool definitions into Pydantic models to ensure strict request validation and accurate OpenAPI documentation [src/mcpo/utils/main.py:24-25]().

### Authentication & Security
- **API Keys**: Supports `APIKeyMiddleware` for securing the gateway [src/mcpo/utils/auth.py:22]().
- **OAuth 2.1**: Features a comprehensive OAuth integration for `streamable-http` servers, supporting dynamic client registration and secure token storage [src/mcpo/utils/oauth.py:30](), [README.md:143-160]().

### Configuration & Hot Reloading
The system can load multiple MCP servers from a JSON configuration file (Claude Desktop format) [README.md:89-110](). The `ConfigWatcher` utilizes file system events to reload servers dynamically without restarting the gateway [src/mcpo/utils/config_watcher.py:28](), [README.md:101-105]().

### Flexible Deployment
MCPO can be run via:
- **CLI**: Direct command execution using `uvx` or `pip` [README.md:30-41]().
- **Docker**: Official images available at `ghcr.io/open-webui/mcpo` [README.md:61-65]().

For more details on deployment, see [Installation & Quick Start](#1.2).

Sources: [src/mcpo/main.py:380-450](), [README.md:78-105](), [README.md:192-199]()

---

# Page: What is MCPO?

# What is MCPO?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a detailed explanation of MCPO's core purpose, the problems it solves, its architectural philosophy, and key capabilities. It covers the conceptual foundation of MCPO as an MCP-to-OpenAPI gateway.

For practical usage instructions, see **1.2 Installation & Quick Start**. For architectural implementation details, see **2.1 System Overview**. For deployment scenarios, see **5.1 Docker Deployment**.

---

## Overview

MCPO (Model Context Protocol to OpenAPI) is a **protocol gateway** that exposes Model Context Protocol (MCP) servers as standard HTTP/OpenAPI-compatible REST APIs. It acts as a transparent proxy that translates between the MCP protocol (which uses stdio, SSE, or streamable-http transports) and standard HTTP/REST requests, enabling MCP tools to work with any system that expects OpenAPI servers.

The core transformation MCPO performs is:

```
MCP Protocol (stdio/SSE/streamable-http) → HTTP/REST + OpenAPI Schema
```

**Sources:** [README.md:1-6]()

---

## The Protocol Translation Problem

### MCP's Native Transports

MCP servers typically communicate using three transport mechanisms:

| Transport Type | Description | Limitations |
|----------------|-------------|-------------|
| **stdio** | Child process communication via stdin/stdout | Local only, no network access, no standardized security |
| **SSE** | Server-Sent Events over HTTP | One-way streaming, limited tooling support |
| **streamable-http** | HTTP-based with streaming support | Requires MCP-specific client implementation |

All three transports use a **JSON-RPC 2.0 protocol** for message exchange, which is not natively understood by standard HTTP clients, OpenAPI/Swagger tooling, or LLM agent frameworks expecting REST APIs.

**Sources:** [README.md:11-16](), [src/mcpo/main.py:180-230]()

### Problems MCPO Solves

MCPO addresses several interoperability and operational challenges:

**System Interoperability Diagram**
```mermaid
graph TB
    subgraph "Without MCPO"
        MCP1["MCP Server<br/>(stdio)"]
        MCP2["MCP Server<br/>(SSE)"]
        MCP3["MCP Server<br/>(streamable-http)"]
        
        Client1["LLM Agent"]
        Client2["Web UI"]
        Client3["API Gateway"]
        
        Client1 -.->|"❌ Can't communicate<br/>No stdio support"| MCP1
        Client2 -.->|"❌ No JSON-RPC client<br/>No schema"| MCP2
        Client3 -.->|"❌ Custom protocol<br/>No OpenAPI spec"| MCP3
    end
    
    subgraph "With MCPO"
        MCPO["MCPO Gateway<br/>FastAPI App"]
        
        MCPO -->|"stdio_client<br/>StdioServerParameters"| MCP1_2["MCP Server<br/>(stdio)"]
        MCPO -->|"sse_client<br/>SSEServerParameters"| MCP2_2["MCP Server<br/>(SSE)"]
        MCPO -->|"streamablehttp_client<br/>StreamableHttpServerParameters"| MCP3_2["MCP Server<br/>(streamable-http)"]
        
        Client1_2["LLM Agent"]
        Client2_2["Web UI"]
        Client3_2["API Gateway"]
        
        Client1_2 -->|"✅ HTTP POST<br/>Standard REST"| MCPO
        Client2_2 -->|"✅ OpenAPI schema<br/>/docs endpoint"| MCPO
        Client3_2 -->|"✅ Standard HTTP<br/>Auth, CORS, metrics"| MCPO
    end
    
    style MCPO fill:#f9f9f9
```

**Key problems solved:**
1. **No Standardized Interface**: MCP tools lack HTTP/REST endpoints and OpenAPI schemas.
2. **Security Gaps**: stdio transport has no authentication or authorization [README.md:13-15]().
3. **Missing Operational Features**: No built-in documentation, health checks, or monitoring hooks.
4. **Integration Barriers**: Requires custom client code for each MCP transport type.

**Sources:** [README.md:9-26]()

---

## Core Architecture Philosophy

MCPO is built on three architectural principles:

### 1. Protocol Gateway Pattern

MCPO does not reimagine or replace MCP—it **translates** it. The gateway sits between clients and MCP servers, handling protocol conversion bidirectionally.

**Request Translation Flow**
```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant MCPO as "mcpo.main.create_app()"
    participant Handler as "get_tool_handler()"
    participant Session as "ClientSession"
    participant MCP as "MCP Server Process"
    
    Client->>MCPO: "POST /server_name/tool_name<br/>Content-Type: application/json"
    Note over MCPO: "FastAPI request processing<br/>Pydantic validation"
    MCPO->>Handler: "tool_handler(form_data, request)"
    Handler->>Handler: "form_data.model_dump()"
    Handler->>Session: "call_tool(endpoint_name, args, meta)"
    Note over Session: "JSON-RPC 2.0 serialization"
    Session->>MCP: "JSON-RPC request<br/>(stdio/SSE/HTTP transport)"
    MCP-->>Session: "CallToolResult"
    Session-->>Handler: "result.content"
    Handler->>Handler: "process_tool_response()"
    Handler-->>Client: "HTTP 200 JSON response"
```

**Sources:** [src/mcpo/main.py:255-334](), [src/mcpo/utils.py:440-488]()

### 2. Dynamic Schema-Driven Endpoint Generation

Rather than requiring manual route definitions, MCPO **introspects** MCP servers and **generates** FastAPI endpoints automatically. It converts JSON schemas provided by the MCP server into dynamic Pydantic models.

**Schema Transformation Pipeline**
```mermaid
graph TB
    subgraph "MCP Discovery Phase"
        ListTools["session.list_tools()<br/>(JSON-RPC call)"]
        ToolSchema["Tool.inputSchema<br/>(JSON Schema format)"]
        ListTools --> ToolSchema
    end
    
    subgraph "Schema Processing"
        GetFields["get_model_fields(schema)<br/>src/mcpo/utils.py"]
        ProcessProp["_process_schema_property()<br/>Recursive type conversion"]
        ModelCache["_model_cache: dict<br/>Circular reference detection"]
        
        GetFields --> ProcessProp
        ProcessProp -.-> ModelCache
    end
    
    subgraph "Pydantic Model Generation"
        FormModel["create_model()<br/>Dynamic BaseModel"]
        Fields["FieldInfo objects<br/>default, description, annotation"]
        
        ProcessProp --> Fields
        Fields --> FormModel
    end
    
    subgraph "FastAPI Endpoint Creation"
        ToolHandler["get_tool_handler(tool, session, config)<br/>Returns async function"]
        AddRoute["sub_app.add_api_route()<br/>path='/tool_name'<br/>methods=['POST']"]
        
        FormModel --> ToolHandler
        ToolHandler --> AddRoute
    end
    
    ToolSchema --> GetFields
    
    style GetFields fill:#f9f9f9
    style ProcessProp fill:#f9f9f9
    style ToolHandler fill:#f9f9f9
```

**Sources:** [src/mcpo/utils.py:102-237](), [src/mcpo/main.py:255-334]()

### 3. Multi-Tenancy via Sub-Application Pattern

MCPO supports hosting multiple MCP servers simultaneously with complete isolation using FastAPI's sub-application mounting. Each server defined in `config.json` becomes its own FastAPI application mounted under a specific path prefix.

**Application Isolation Structure**
```mermaid
graph TB
    subgraph "Main FastAPI App"
        MainApp["create_app()<br/>src/mcpo/main.py"]
        MainRouter["Main router<br/>path: '/'"]
        MainLifespan["MainAppLifespan<br/>Context manager"]
    end
    
    subgraph "Sub-App: memory server"
        SubApp1["FastAPI()<br/>Mounted at '/memory'"]
        State1["app.state.command = 'npx'<br/>app.state.args = ['-y', '@modelcontextprotocol/server-memory']"]
        Session1["ClientSession<br/>stdio_client transport"]
        Routes1["POST /memory/store<br/>POST /memory/retrieve"]
    end
    
    subgraph "Sub-App: time server"
        SubApp2["FastAPI()<br/>Mounted at '/time'"]
        State2["app.state.command = 'uvx'<br/>app.state.args = ['mcp-server-time']"]
        Session2["ClientSession<br/>stdio_client transport"]
        Routes2["POST /time/get_current_time"]
    end
    
    MainApp -->|"mount('/memory', SubApp1)"| SubApp1
    MainApp -->|"mount('/time', SubApp2)"| SubApp2
    
    MainLifespan -.->|"manages lifecycle"| SubApp1
    MainLifespan -.->|"manages lifecycle"| SubApp2
    
    SubApp1 --> State1
    SubApp1 --> Session1
    Session1 --> Routes1
    
    SubApp2 --> State2
    SubApp2 --> Session2
    Session2 --> Routes2
    
    style MainApp fill:#f9f9f9
    style SubApp1 fill:#f9f9f9
    style SubApp2 fill:#f9f9f9
```

**Sources:** [src/mcpo/main.py:337-418](), [README.md:137-141]()

---

## Key Capabilities

### 1. Universal Transport Support

MCPO supports all three MCP transport types through a unified interface:

| Transport | Implementation | Use Case |
|-----------|----------------|----------|
| **stdio** | `stdio_client` | Local Node.js or Python MCP servers [src/mcpo/main.py:182-187]() |
| **SSE** | `sse_client` | Remote servers with HTTP streaming [src/mcpo/main.py:188-198]() |
| **streamable-http** | `streamablehttp_client` | OAuth-protected remote servers [src/mcpo/main.py:199-230]() |

### 2. Automatic OpenAPI Schema Generation

Every MCP tool exposed through MCPO automatically receives:
- **Interactive documentation** at `/docs` and `/{server_name}/docs` [README.md:73]().
- **OpenAPI 3.x schema** with full type definitions.
- **Request/response models** derived from JSON schemas [src/mcpo/utils.py:102-237]().

### 3. Layered Security Model

MCPO implements defense-in-depth security:
- **Authentication**: API key middleware supporting Bearer and Basic auth [src/mcpo/main.py:65-98]().
- **CORS**: Configurable origin validation [src/mcpo/main.py:53-63]().
- **OAuth 2.1**: Support for dynamic client registration and token management for `streamable-http` servers [README.md:143-199]().

### 4. Hot-Reload Configuration Management

The `ConfigWatcher` class enables zero-downtime configuration updates by monitoring `config.json` for changes and remounting sub-applications dynamically [src/mcpo/utils.py:591-665]().

### 5. Response Processing Pipeline

MCPO transforms MCP `CallToolResult` objects into standard HTTP responses, handling text, JSON, and binary image data seamlessly [src/mcpo/utils.py:440-488]().

---

## Operational Modes

MCPO supports two operational modes:

### Single-Server Mode
Specified via CLI arguments (e.g., `mcpo -- your_command`). The MCP server is exposed at the root path (`/`).
**Sources:** [README.md:33-41]()

### Multi-Server Mode
Specified via a configuration file (`--config config.json`). Multiple MCP servers are hosted, each at a unique path prefix (e.g., `/memory`, `/time`).
**Sources:** [README.md:91-135]()

---

## When to Use MCPO

✅ **You have MCP tools that need HTTP/REST exposure** for LLM frameworks or Web UIs.
✅ **You need operational features** like API documentation, authentication, and CORS.
✅ **You want to serve multiple MCP servers** through a single, unified gateway.

**Sources:** [README.md:9-26]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [uv.lock](uv.lock)

</details>



This page provides step-by-step instructions for installing MCPO and getting your first MCP server running behind an OpenAPI-compatible HTTP gateway. MCPO can be installed via pip, uvx (recommended), or Docker. After installation, you'll be able to expose MCP tools as standard HTTP endpoints in minutes.

For detailed configuration options, see [Configuration Files](#3.2). For security setup, see [API Key Authentication](#4.1). For production deployment, see [Docker Deployment](#5.1).

---

## Prerequisites

MCPO requires:
- **Python 3.11+** (as specified in the lockfile [uv.lock:3]())
- **Docker** (for containerized deployment)
- **uv** (optional but highly recommended for performance and zero-config execution [README.md:30-31]())

The project dependencies [uv.lock:1-58]() include core libraries like FastAPI, Pydantic, and the MCP Python SDK to handle protocol communication.

---

## Installation Methods

MCPO supports three installation methods, each suited for different use cases:

```mermaid
graph LR
    Start["Choose Installation<br/>Method"]
    
    subgraph "Development & Testing"
        UVX["uvx (recommended)<br/>Zero config, instant startup<br/>No installation needed"]
        PIP["pip install<br/>Global or venv install<br/>Traditional Python workflow"]
    end
    
    subgraph "Production & Isolation"
        Docker["Docker<br/>Containerized deployment<br/>Multi-architecture support"]
    end
    
    Start --> UVX
    Start --> PIP
    Start --> Docker
    
    UVX --> Ready["Ready to run<br/>mcpo commands"]
    PIP --> Ready
    Docker --> Ready
```

**Sources:** [README.md:30-65](), [uv.lock:1-58]()

---

### Method 1: uvx (Recommended)

**uvx** provides the fastest startup with zero configuration. It automatically manages virtual environments and dependencies.

```bash
# Run MCPO directly without installation
uvx mcpo --port 8000 --api-key "your-secret-key" -- your_mcp_server_command
```

**Advantages:**
- No manual installation step required [README.md:30-31]()
- Automatic dependency management via `uv`
- Isolated execution environment
- Fastest cold start time

**Example with a real MCP server:**
```bash
uvx mcpo --port 8000 --api-key "top-secret" -- uvx mcp-server-time --local-timezone=America/New_York
```

**Sources:** [README.md:30-34](), [README.md:70-71]()

---

### Method 2: pip Install

For traditional Python workflows or when you need MCPO globally available:

```bash
# Install globally or in active virtual environment
pip install mcpo

# Run MCPO
mcpo --port 8000 --api-key "your-secret-key" -- your_mcp_server_command
```

**When to use:**
- Installing in a virtual environment for a project [README.md:38-39]()
- Integration with existing Python tooling
- Deployment scripts that use pip

**Sources:** [README.md:36-41]()

---

### Method 3: Docker

For containerized deployments with full isolation:

```bash
# Pull and run the latest image
docker run -p 8000:8000 ghcr.io/open-webui/mcpo:main --api-key "top-secret" -- your_mcp_server_command
```

**Available image tags:**
- `main` - Latest stable build from main branch [.github/workflows/docker-build.yaml:71]()
- `dev` - Development builds [.github/workflows/docker-build.yaml:8]()
- `v*` - Semantic version tags (e.g., `v0.0.19`) [.github/workflows/docker-build.yaml:9-10]()
- `git-<sha>` - Specific commit builds [.github/workflows/docker-build.yaml:67]()

**Multi-architecture support:** The Docker build pipeline [.github/workflows/docker-build.yaml:24-26]() builds images for both `linux/amd64` and `linux/arm64` platforms.

**Dockerfile structure:**
```mermaid
graph TB
    Base["python:3.12-slim-bookworm<br/>Base image"]
    UV["Install uv binary<br/>from ghcr.io/astral-sh/uv"]
    Runtime["Install Node.js 22.x<br/>+ git + curl"]
    Source["Copy source code<br/>to /app"]
    Venv["Create virtual env<br/>at /app/.venv"]
    Install["uv pip install .<br/>Install MCPO"]
    Entry["ENTRYPOINT mcpo<br/>CMD --help"]
    
    Base --> UV
    UV --> Runtime
    Runtime --> Source
    Source --> Venv
    Venv --> Install
    Install --> Entry
    
    style Entry fill:#f9f9f9
```

The Dockerfile [Dockerfile:1-42]() includes Node.js and npm to support stdio-based MCP servers that use Node.js (like `npx` commands [README.md:113-114]()).

**Port mapping:** The default exposed port is 8000 [Dockerfile:36](), but you can map to any host port:
```bash
docker run -p 9000:8000 ghcr.io/open-webui/mcpo:main --port 8000 --api-key "secret" -- ...
```

**Sources:** [README.md:62-65](), [Dockerfile:1-42](), [.github/workflows/docker-build.yaml:24-26]()

---

## Quick Start Examples

MCPO supports three MCP server types: **stdio**, **SSE**, and **streamable-http**.

```mermaid
graph TB
    Start["Determine Your<br/>MCP Server Type"]
    
    Check1{"Does server run<br/>as child process?"}
    Check2{"Does server expose<br/>HTTP SSE endpoint?"}
    Check3{"Does server support<br/>HTTP streaming?"}
    
    Stdio["Use stdio mode<br/>--server-type not needed<br/>Default for process commands"]
    SSE["Use SSE mode<br/>--server-type sse<br/>Specify HTTP URL"]
    StreamHTTP["Use streamable-http mode<br/>--server-type streamable-http<br/>Supports OAuth"]
    
    Start --> Check1
    Check1 -->|"Yes<br/>(npx, uvx, python)"| Stdio
    Check1 -->|No| Check2
    Check2 -->|"Yes<br/>(HTTP SSE)"| SSE
    Check2 -->|No| Check3
    Check3 -->|"Yes<br/>(HTTP streaming)"| StreamHTTP
```

**Sources:** [README.md:28-73]()

---

### Example 1: stdio Server (Default)

**stdio** is the default server type when you provide a command. MCPO spawns the command as a child process and communicates via stdin/stdout [README.md:11-15]().

```bash
# Time server example
uvx mcpo --port 8000 --api-key "top-secret" -- uvx mcp-server-time --local-timezone=America/New_York

# Memory server example (requires Node.js)
uvx mcpo --port 8000 --api-key "top-secret" -- npx -y @modelcontextprotocol/server-memory
```

**What happens:**
1. MCPO spawns the command as a subprocess.
2. Establishes stdio communication channel.
3. Automatically generates interactive docs for every tool [README.md:21]().
4. Starts HTTP server on port 8000.

**Access your API:**
- Interactive docs: `http://localhost:8000/docs` [README.md:73]()
- Tool endpoints: `http://localhost:8000/<tool_name>`

**Sources:** [README.md:28-41](), [README.md:67-73]()

---

### Example 2: SSE Server

For MCP servers that expose Server-Sent Events (SSE) endpoints over HTTP:

```bash
# Basic SSE connection
mcpo --port 8000 --api-key "top-secret" --server-type "sse" -- http://127.0.0.1:8001/sse

# With custom headers
mcpo --port 8000 \
  --api-key "top-secret" \
  --server-type "sse" \
  --header '{"Authorization": "Bearer token", "X-Custom-Header": "value"}' \
  -- http://127.0.0.1:8001/sse
```

The `--header` flag [README.md:52]() accepts a JSON object with header key-value pairs that will be sent with every request to the SSE endpoint.

**Sources:** [README.md:43-53]()

---

### Example 3: Streamable HTTP Server

For HTTP-based MCP servers with streaming support:

```bash
mcpo --port 8000 --api-key "top-secret" --server-type "streamable-http" -- http://127.0.0.1:8002/mcp
```

This mode supports OAuth 2.1 authentication with dynamic client registration [README.md:143-145]().

**Sources:** [README.md:55-59](), [README.md:143-160]()

---

### Example 4: Multi-Server Configuration

Serve multiple MCP servers simultaneously using a configuration file:

```bash
# Basic config file usage
mcpo --config /path/to/config.json

# With hot-reload for zero-downtime updates
mcpo --config /path/to/config.json --hot-reload
```

**Example config.json structure:**
```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    },
    "time": {
      "command": "uvx",
      "args": ["mcp-server-time", "--local-timezone=America/New_York"],
      "disabledTools": ["convert_time"]
    },
    "mcp_sse": {
      "type": "sse",
      "url": "http://127.0.0.1:8001/sse"
    }
  }
}
```

**Multi-server routing:**
```mermaid
graph LR
    Client["HTTP Client"]
    MCPO["MCPO Gateway<br/>:8000"]
    
    subgraph "Mounted Sub-Apps"
        Memory["Memory Server<br/>/memory/*"]
        Time["Time Server<br/>/time/*"]
        SSE["SSE Server<br/>/mcp_sse/*"]
    end
    
    Client -->|"POST /memory/store"| MCPO
    Client -->|"POST /time/get_time"| MCPO
    
    MCPO --> Memory
    MCPO --> Time
    MCPO --> SSE
```

Each server gets a dedicated route prefix and independent documentation endpoint (e.g., `/memory/docs`) [README.md:137-141]().

**Sources:** [README.md:89-141]()

---

## Verifying Installation

After starting MCPO, verify it's working correctly:

| Verification Step | URL | Expected Result |
|------------------|-----|----------------|
| **OpenAPI Documentation** | `http://localhost:8000/docs` | Interactive Swagger UI showing all tool endpoints [README.md:73]() |
| **Tool Execution** | `POST http://localhost:8000/<tool_name>` | Tool executes successfully with proper auth |

**Testing with curl:**
```bash
# Test a tool endpoint (example with a hypothetical "get_time" tool)
curl -X POST "http://localhost:8000/get_time" \
  -H "Authorization: Bearer top-secret" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Sources:** [README.md:73](), [README.md:141]()

---

## Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **npm/npx not found in Docker** | Node.js not installed in custom image | Use official image: `ghcr.io/open-webui/mcpo:main` [Dockerfile:13-15]() |
| **MCP server fails to start** | Invalid command or missing dependencies | Verify command works standalone (e.g., run `uvx mcp-server-time` directly) |

**Sources:** [Dockerfile:12-18](), [README.md:201-204]()

---

## Advanced Installation Options

### Installing from Source

For development or testing unreleased features:

```bash
# Clone repository
git clone https://github.com/open-webui/mcpo.git
cd mcpo

# Install with uv (recommended)
uv sync --dev
uv run pytest
```

**Sources:** [README.md:210-223]()

### Custom Docker Builds

Build a custom Docker image with modifications:

```bash
# Build locally
docker build -t mcpo-custom .
```

The Dockerfile uses a multi-stage approach with UV for fast dependency resolution [Dockerfile:4-5]() and includes Node.js 22.x for stdio MCP servers [Dockerfile:13-15]().

**Sources:** [Dockerfile:1-42]()

---

## Next Steps

Now that MCPO is installed and running, explore these topics:

- **[Command-Line Interface](#3.1)** - Complete reference for all CLI flags and options
- **[Configuration Files](#3.2)** - Advanced multi-server configuration
- **[API Key Authentication](#4.1)** - Securing your MCPO instance
- **[OAuth 2.0 Integration](#4.2)** - Setting up OAuth for streamable-http servers

**Integration with Open WebUI:**
If you're using MCPO with Open WebUI, see the [Open WebUI documentation](https://docs.openwebui.com/openapi-servers/open-webui/) for integration steps [README.md:75]().

**Sources:** [README.md:75](), [README.md:143-199]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



This document provides a technical overview of MCPO's internal architecture, focusing on how the system transforms MCP (Model Context Protocol) servers into OpenAPI-compatible HTTP endpoints. It covers the core FastAPI application structure, dynamic endpoint generation pipeline, multi-server mounting capabilities, and communication protocol abstractions.

For details on the high-level component interaction, see [System Overview](#2.1).

## System Overview

MCPO operates as a translation proxy between MCP servers and HTTP clients. The architecture centers around a main FastAPI application that dynamically discovers MCP tools and generates corresponding HTTP endpoints, Pydantic models, and OpenAPI documentation at runtime.

### High-Level Architecture

```mermaid
graph TB
    subgraph "HTTP Clients"
        OpenAPIClients["OpenAPI Clients"]
        WebUI["Browser/Swagger UI"]
    end
    
    subgraph "MCPO Proxy Layer"
        MainApp["FastAPI Main App<br/>main.py:run()"]
        SubApps["Sub-Applications<br/>create_sub_app()"]
        DynamicEndpoints["Dynamic Endpoints<br/>create_dynamic_endpoints()"]
        AuthMiddleware["APIKeyMiddleware<br/>auth.py"]
    end
    
    subgraph "MCP Protocol Layer"
        StdioClient["stdio_client<br/>mcp.client.stdio"]
        SSEClient["sse_client<br/>mcp.client.sse"]
        StreamableClient["streamablehttp_client<br/>mcp.client.streamable_http"]
    end
    
    subgraph "MCP Servers"
        StdioServers["stdio MCP Servers"]
        SSEServers["SSE MCP Servers"]
        StreamableServers["HTTP MCP Servers"]
    end
    
    OpenAPIClients --> AuthMiddleware
    WebUI --> AuthMiddleware
    AuthMiddleware --> MainApp
    MainApp --> SubApps
    SubApps --> DynamicEndpoints
    
    DynamicEndpoints --> StdioClient
    DynamicEndpoints --> SSEClient
    DynamicEndpoints --> StreamableClient
    
    StdioClient --> StdioServers
    SSEClient --> SSEServers
    StreamableClient --> StreamableServers
```

Sources: [src/mcpo/main.py:1-188](), [src/mcpo/utils/main.py:1-42]()

## Core Application Lifecycle

The application lifecycle is managed through FastAPI's lifespan context manager, which handles both single-server and multi-server configurations. The `MCPConnectionManager` class handles the persistent state and reconnection logic for MCP sessions.

### Application Startup Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI Entry"
    participant MainApp as "main_app<br/>FastAPI()"
    participant ConnMan as "MCPConnectionManager"
    participant MCPClient as "ClientSession"
    participant MCPServer as "MCP Server"
    
    CLI->>MainApp: "run() with config"
    MainApp->>MainApp: "lifespan() context"
    
    MainApp->>ConnMan: "get_session()"
    ConnMan->>MCPClient: "stdio_client() / sse_client() / streamablehttp_client()"
    ConnMan->>MCPClient: "ensure_initialized()"
    MCPClient->>MCPServer: "initialize()"
    MCPServer-->>MCPClient: "serverInfo, instructions"
    MCPClient->>MCPServer: "list_tools()"
    MCPServer-->>MCPClient: "tools[]"
    MainApp->>MainApp: "create_dynamic_endpoints()"
    
    MainApp-->>CLI: "Server ready"
```

Sources: [src/mcpo/main.py:56-123](), [src/mcpo/main.py:165-186]()

For a detailed explanation of MCPO's startup sequence and sub-application pattern, see [Server Lifecycle & Startup](#2.2).

## Dynamic Endpoint Generation

MCPO's core capability is automatically transforming MCP tool schemas into FastAPI endpoints. This process occurs during the lifespan startup phase.

### Schema to Endpoint Pipeline

```mermaid
flowchart TD
    SessionInit["session.initialize()"]
    ListTools["session.list_tools()"]
    ProcessTool["For each tool"]
    ExtractSchema["Extract inputSchema"]
    GenerateModels["get_model_fields()<br/>utils/main.py"]
    CreateHandler["get_tool_handler()<br/>utils/main.py"]
    RegisterEndpoint["app.post(/{tool_name})<br/>with handler"]
    
    SessionInit --> ListTools
    ListTools --> ProcessTool
    ProcessTool --> ExtractSchema
    ExtractSchema --> GenerateModels
    GenerateModels --> CreateHandler
    CreateHandler --> RegisterEndpoint
    
    subgraph "Model Generation"
        FormModel["create_model()<br/>Pydantic dynamic model"]
        SchemaProp["_process_schema_property()<br/>Recursive parsing"]
        ModelCache["_model_cache<br/>Prevents duplicates"]
    end
    
    GenerateModels --> FormModel
    GenerateModels --> SchemaProp
    SchemaProp --> ModelCache
```

Sources: [src/mcpo/utils/main.py:91-168](), [src/mcpo/utils/main.py:228-278]()

For more details on how MCPO automatically generates FastAPI endpoints from MCP tool schemas, see [Dynamic Endpoint Generation](#2.3).

## MCP Server Types & Transports

MCPO abstracts three different MCP communication protocols through a unified interface via the `MCPConnectionManager`.

### Protocol Client Architecture

```mermaid
graph TB
    subgraph "Protocol Abstraction Layer"
        ConnMan["MCPConnectionManager<br/>main.py"]
        ServerType["normalize_server_type()<br/>utils/main.py"]
    end
    
    subgraph "MCP Client Implementations"
        StdioContext["stdio_client<br/>(mcp.client.stdio)"]
        SSEContext["sse_client<br/>(mcp.client.sse)"]
        StreamableContext["streamablehttp_client<br/>(mcp.client.streamable_http)"]
    end
    
    subgraph "Connection Context"
        ClientSession["ClientSession<br/>(mcp.ClientSession)"]
        InitResult["initialize_result<br/>(mcp.types.InitializeResult)"]
    end
    
    ConnMan --> ServerType
    ServerType --> StdioContext
    ServerType --> SSEContext
    ServerType --> StreamableContext
    
    StdioContext --> ClientSession
    SSEContext --> ClientSession
    StreamableContext --> ClientSession
    
    ClientSession --> InitResult
```

Sources: [src/mcpo/main.py:165-186](), [src/mcpo/utils/main.py:37-41]()

For an explanation of stdio, SSE, and streamable-http server types and how MCPO communicates with each, see [MCP Server Types & Transports](#2.4).

## Authentication and Security Architecture

MCPO provides layered security through middleware and dependency injection, supporting API keys and OAuth 2.0.

- **API Key Authentication**: Implemented via `APIKeyMiddleware` and `get_verify_api_key`.
- **OAuth 2.0**: Specifically for `streamable-http` servers using `create_oauth_provider`.
- **Error Mapping**: MCP errors are mapped to standard HTTP status codes using `MCP_ERROR_TO_HTTP_STATUS`.

Sources: [src/mcpo/utils/auth.py:1-22](), [src/mcpo/utils/main.py:26-32](), [src/mcpo/utils/oauth.py:30-30]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/__init__.py](src/mcpo/__init__.py)
- [src/mcpo/main.py](src/mcpo/main.py)

</details>



MCPO is a gateway proxy that translates Model Context Protocol (MCP) servers into standard HTTP/OpenAPI endpoints. This page provides a high-level overview of the system architecture, core components, and how they interact to enable HTTP clients to communicate with MCP servers through standard REST protocols.

For detailed information about specific subsystems, see:
- Server Lifecycle & Startup (page 2.2)
- Dynamic Endpoint Generation (page 2.3)
- MCP Server Types & Transports (page 2.4)

## Overall System Architecture

MCPO operates as a FastAPI-based gateway that sits between HTTP clients and MCP servers. The system architecture consists of three main layers: the HTTP interface layer, the routing and processing layer, and the MCP communication layer.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "HTTP Clients"
        [Client1] -- "Web Browser"
        [Client2] -- "LLM Agent"
        [Client3] -- "API Consumer"
    end
    
    subgraph "MCPO Gateway"
        subgraph "HTTP Interface Layer"
            [CORS] -- "CORSMiddleware"
            [Auth] -- "APIKeyMiddleware"
            [MainApp] -- "FastAPI Main Application<br/>src/mcpo/main.py:run()"
        end
        
        subgraph "Routing Layer"
            [SubApp1] -- "Sub-Application 1<br/>FastAPI instance"
            [SubApp2] -- "Sub-Application 2<br/>FastAPI instance"
            [SubAppN] -- "Sub-Application N<br/>FastAPI instance"
        end
        
        subgraph "MCP Communication Layer"
            [Mgr1] -- "MCPConnectionManager"
            [Mgr2] -- "MCPConnectionManager"
            [MgrN] -- "MCPConnectionManager"
        end
    end
    
    subgraph "MCP Servers"
        [StdioServer] -- "stdio Server<br/>Child Process"
        [SSEServer] -- "SSE Server<br/>HTTP/SSE"
        [HTTPServer] -- "streamable-http Server<br/>HTTP"
    end
    
    subgraph "Configuration"
        [ConfigFile] -- "config.json"
        [EnvVars] -- ".env files"
    end
    
    [Client1] --> [CORS]
    [Client2] --> [CORS]
    [Client3] --> [CORS]
    
    [CORS] --> [Auth]
    [Auth] --> [MainApp]
    
    [MainApp] --> [SubApp1]
    [MainApp] --> [SubApp2]
    [MainApp] --> [SubAppN]
    
    [SubApp1] --> [Mgr1]
    [SubApp2] --> [Mgr2]
    [SubAppN] --> [MgrN]
    
    [Mgr1] -->|"stdio_client"| [StdioServer]
    [Mgr2] -->|"sse_client"| [SSEServer]
    [MgrN] -->|"streamablehttp_client"| [HTTPServer]
    
    [ConfigFile] -.->|"load_config()"| [MainApp]
    [EnvVars] -.->|"loaded by CLI"| [MainApp]
```

The architecture implements a sub-application pattern where each MCP server is represented by an independent FastAPI sub-application mounted on the main application. This design provides isolation, independent lifecycle management, and dedicated routing for each MCP server.

**Sources:** [src/mcpo/main.py:761-843](), [src/mcpo/__init__.py:13-156]()

## Core Components

MCPO consists of several interconnected components that work together to provide MCP-to-HTTP translation.

### Component Overview Table

| Component | Module/Class | Responsibility | Key Functions |
|-----------|--------------|----------------|---------------|
| CLI Entry Point | `src/mcpo/__init__.py:app` | Parse command-line arguments, load configuration | `main()` |
| Main Application | `src/mcpo/main.py:run()` | Create FastAPI app, mount sub-apps, start server | `run()` |
| Connection Manager | `src/mcpo/main.py:MCPConnectionManager` | Manages lifecycle and reconnection of MCP sessions | `get_session()`, `reconnect()` |
| Sub-Application Factory | `src/mcpo/main.py:create_sub_app()` | Create isolated FastAPI apps for each MCP server | `create_sub_app()` |
| Lifespan Manager | `src/mcpo/main.py:lifespan()` | Manage connection lifecycle and dynamic endpoint generation | `lifespan()` |
| Endpoint Generator | `src/mcpo/main.py:create_dynamic_endpoints()` | Generate FastAPI routes from MCP tool schemas | `create_dynamic_endpoints()` |
| Tool Handler Factory | `src/mcpo/utils/main.py:get_tool_handler()` | Create request handlers for each tool | `get_tool_handler()` |
| Schema Processor | `src/mcpo/utils/main.py:get_model_fields()` | Convert JSON schemas to Pydantic models | `get_model_fields()` |
| Config Watcher | `src/mcpo/utils/config_watcher.py:ConfigWatcher` | Monitor configuration file changes for hot reload | `ConfigWatcher.start()` |
| Shutdown Handler | `src/mcpo/main.py:GracefulShutdown` | Coordinate graceful shutdown on signals | `handle_signal()` |

**Sources:** [src/mcpo/__init__.py:1-161](), [src/mcpo/main.py:38-55](), [src/mcpo/main.py:56-187](), [src/mcpo/main.py:344-417](), [src/mcpo/main.py:419-582]()

### Application Hierarchy

MCPO uses a hierarchical application structure with a main FastAPI app coordinating multiple sub-applications:

```mermaid
graph TD
    [MainApp] -- "Main FastAPI Application<br/>Created in run()"
    
    [SubApp1] -- "Sub-Application<br/>Server: memory<br/>Type: stdio"
    [SubApp2] -- "Sub-Application<br/>Server: time<br/>Type: stdio"
    [SubApp3] -- "Sub-Application<br/>Server: api_server<br/>Type: streamable-http"
    
    [Route1] -- "POST /memory/store<br/>POST /memory/recall"
    [Route2] -- "POST /time/get_time<br/>POST /time/convert_time"
    [Route3] -- "POST /api_server/tool1<br/>POST /api_server/tool2"
    
    [Mgr1] -- "MCPConnectionManager<br/>stdio_client"
    [Mgr2] -- "MCPConnectionManager<br/>stdio_client"
    [Mgr3] -- "MCPConnectionManager<br/>streamablehttp_client"
    
    [MainApp] -->|"mount('/memory')"| [SubApp1]
    [MainApp] -->|"mount('/time')"| [SubApp2]
    [MainApp] -->|"mount('/api_server')"| [SubApp3]
    
    [SubApp1] --> [Route1]
    [SubApp2] --> [Route2]
    [SubApp3] --> [Route3]
    
    [Route1] --> [Mgr1]
    [Route2] --> [Mgr2]
    [Route3] --> [Mgr3]
    
    [Mgr1] -->|"call_tool()"| [MCPServer1] -- "MCP stdio Server"
    [Mgr2] -->|"call_tool()"| [MCPServer2] -- "MCP stdio Server"
    [Mgr3] -->|"call_tool()"| [MCPServer3] -- "MCP HTTP Server"
```

Each sub-application maintains its own state, routes, and `MCPConnectionManager`, providing complete isolation between servers.

**Sources:** [src/mcpo/main.py:253-342](), [src/mcpo/main.py:344-417]()

## Request Processing Flow

When an HTTP client sends a request to MCPO, it flows through multiple layers before reaching the MCP server and returning a response.

**Request Flow Diagram**

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant CORS as "CORSMiddleware"
    participant Auth as "APIKeyMiddleware"
    participant MainApp as "Main FastAPI App"
    participant SubApp as "Sub-Application<br/>FastAPI"
    participant Handler as "Tool Handler<br/>get_tool_handler()"
    participant Mgr as "MCPConnectionManager"
    participant MCP as "MCP Server"
    
    Client->>CORS: "POST /memory/store"
    CORS->>Auth: "Validate CORS origin"
    Auth->>Auth: "Verify API key"
    Auth->>MainApp: "Route request"
    MainApp->>SubApp: "Forward to /memory sub-app"
    SubApp->>Handler: "Invoke tool handler"
    Handler->>Handler: "Validate request with Pydantic model"
    Handler->>Mgr: "get_session() / call_tool('store', args)"
    Mgr->>MCP: "JSON-RPC request<br/>(stdio/SSE/HTTP)"
    MCP-->>Mgr: "CallToolResult"
    Mgr-->>Handler: "Return result"
    Handler->>Handler: "Process response<br/>process_tool_response()"
    Handler-->>Client: "HTTP JSON response"
```

The flow demonstrates how MCPO translates HTTP requests into MCP protocol calls and returns structured HTTP responses. The `MCPConnectionManager` ensures that if a connection is dropped, it can attempt a `reconnect()` transparently.

**Sources:** [src/mcpo/main.py:92-119](), [src/mcpo/utils/main.py:25-27]()

### Key Processing Stages

| Stage | Component | Function | Purpose |
|-------|-----------|----------|---------|
| **Security** | `CORSMiddleware`, `APIKeyMiddleware` | Middleware stack | Validate origin and authenticate requests |
| **Routing** | Main FastAPI app | `mount()` | Route to appropriate sub-application |
| **Validation** | Pydantic models | `FormModel.model_validate()` | Validate request parameters against schema |
| **Connection** | `MCPConnectionManager` | `get_session()` | Ensure active MCP session exists |
| **Translation** | Tool handler | `get_tool_handler()` | Convert HTTP request to MCP `call_tool()` |
| **Communication** | `ClientSession` | `session.call_tool()` | Execute MCP protocol communication |
| **Response Processing** | Tool handler | `process_tool_response()` | Convert MCP result to HTTP response |

**Sources:** [src/mcpo/main.py:56-87](), [src/mcpo/main.py:672-682](), [src/mcpo/utils/main.py:25-27]()

## Component Interactions

The following diagram shows how the major components interact during system operation, from configuration loading through request processing.

**Component Interaction Diagram**

```mermaid
graph TB
    subgraph "Configuration Phase"
        [CLI] -- "CLI Entry Point<br/>src/mcpo/__init__.py:main()"
        [ConfigLoad] -- "load_config()<br/>src/mcpo/main.py:121-152"
        [Validate] -- "validate_server_config()<br/>src/mcpo/main.py:189-223"
    end
    
    subgraph "Application Setup Phase"
        [CreateMain] -- "Create Main App<br/>FastAPI(lifespan=lifespan)"
        [CreateSubs] -- "create_sub_app()<br/>For each server"
        [MountSubs] -- "mount_config_servers()<br/>mount() sub-apps"
    end
    
    subgraph "Startup Phase"
        [Lifespan] -- "lifespan() context manager<br/>src/mcpo/main.py:419-582"
        [CreateMgr] -- "MCPConnectionManager<br/>src/mcpo/main.py:56-87"
        [InitSession] -- "session.initialize()"
        [GenEndpoints] -- "create_dynamic_endpoints()<br/>src/mcpo/main.py:344-417"
    end
    
    subgraph "Runtime Phase"
        [HandleRequest] -- "Tool handler<br/>get_tool_handler()"
        [SchemaProc] -- "Schema processing<br/>get_model_fields()"
        [CallTool] -- "session.call_tool()"
        [ProcessResp] -- "process_tool_response()"
    end
    
    subgraph "Hot Reload Support"
        [Watcher] -- "ConfigWatcher<br/>src/mcpo/utils/config_watcher.py"
        [ReloadHandler] -- "reload_config_handler()<br/>src/mcpo/main.py:253-342"
    end
    
    [CLI] --> [ConfigLoad]
    [ConfigLoad] --> [Validate]
    [Validate] --> [CreateMain]
    [CreateMain] --> [CreateSubs]
    [CreateSubs] --> [MountSubs]
    
    [MountSubs] --> [Lifespan]
    [Lifespan] --> [CreateMgr]
    [CreateMgr] --> [InitSession]
    [InitSession] --> [GenEndpoints]
    
    [GenEndpoints] --> [SchemaProc]
    [SchemaProc] --> [HandleRequest]
    [HandleRequest] --> [CallTool]
    [CallTool] --> [ProcessResp]
    
    [ConfigLoad] -.->|"Watch file"| [Watcher]
    [Watcher] -.->|"On change"| [ReloadHandler]
    [ReloadHandler] -.->|"Remount"| [CreateSubs]
```

**Sources:** [src/mcpo/__init__.py:13-156](), [src/mcpo/main.py:56-87](), [src/mcpo/main.py:121-152](), [src/mcpo/main.py:253-342](), [src/mcpo/main.py:419-582]()

## Data Flow Through the System

MCPO transforms data as it flows between HTTP clients and MCP servers, with each layer adding or removing protocol-specific information.

**Data Transformation Flow**

```mermaid
graph LR
    subgraph "HTTP Request"
        [HTTPReq] -- "POST /memory/store<br/>Content-Type: application/json<br/>{name: 'value'}"
    end
    
    subgraph "Validation Layer"
        [PydanticModel] -- "Pydantic FormModel<br/>Field validation<br/>Type coercion"
    end
    
    subgraph "MCP Translation"
        [MCPCall] -- "call_tool() parameters<br/>{<br/>  name: 'store',<br/>  arguments: {...}<br/>}"
    end
    
    subgraph "MCP Protocol"
        [JSONRPCReq] -- "JSON-RPC 2.0 Request<br/>stdio/SSE/HTTP transport"
    end
    
    subgraph "MCP Server Response"
        [MCPResult] -- "CallToolResult<br/>content: [{<br/>  type: 'text',<br/>  text: '...'<br/>}]"
    end
    
    subgraph "Response Processing"
        [ProcessedResp] -- "Processed Response<br/>Extract text/JSON/images<br/>Format for HTTP"
    end
    
    subgraph "HTTP Response"
        [HTTPResp] -- "HTTP 200 OK<br/>Content-Type: application/json<br/>{result: '...'}"
    end
    
    [HTTPReq] --> [PydanticModel]
    [PydanticModel] --> [MCPCall]
    [MCPCall] --> [JSONRPCReq]
    [JSONRPCReq] --> [MCPResult]
    [MCPResult] --> [ProcessedResp]
    [ProcessedResp] --> [HTTPResp]
```

**Sources:** [src/mcpo/utils/main.py:25-27](), [src/mcpo/main.py:344-417]()

## Configuration System Integration

### Configuration Loading and Validation

The configuration system integrates with core components through several validation and loading functions:

```mermaid
graph TD
    [ConfigPath] -- "config_path" --> [LoadConfig] -- "load_config()"
    [LoadConfig] --> [ParseJSON] -- "json.load()"
    [ParseJSON] --> [ExtractServers] -- "config.mcpServers"
    [ExtractServers] --> [ValidateEach] -- "validate_server_config()"
    
    [ValidateEach] --> [StdioValidation] -- "Check command & args"
    [ValidateEach] --> [SSEValidation] -- "Check type & url"
    [ValidateEach] --> [HTTPValidation] -- "Check type & url"
    
    [ValidateEach] --> [ConfigDict] -- "Validated config dictionary"
    [ConfigDict] --> [MountServers] -- "mount_config_servers()"
```

Configuration validation ensures each server definition contains the required fields for its connection type before attempting to create sub-applications.

**Sources:** [src/mcpo/main.py:189-223](), [src/mcpo/main.py:121-152]()

### Hot Reload Integration

Configuration changes trigger the hot reload system through the `reload_config_handler()`:

1. **Compare configurations** to identify added, removed, and modified servers [src/mcpo/main.py:253-342]().
2. **Unmount changed servers** using `unmount_servers()` [src/mcpo/main.py:225-242]().
3. **Create new sub-applications** for added/modified servers [src/mcpo/main.py:344-417]().
4. **Update stored configuration** in `main_app.state.config_data` [src/mcpo/main.py:293-294]().

**Sources:** [src/mcpo/main.py:225-342]()

## Graceful Shutdown System

### Shutdown Handler Implementation

The `GracefulShutdown` class provides coordinated shutdown across all application components:

```mermaid
classDiagram
    class GracefulShutdown {
        +shutdown_event: asyncio.Event
        +tasks: set
        +handle_signal(sig, frame)
        +track_task(task)
    }
    
    class ServerExecution {
        +server_task: asyncio.Task
        +shutdown_wait_task: asyncio.Task
        +signal_handlers: dict
    }
    
    GracefulShutdown --> ServerExecution: "coordinates shutdown"
```

The shutdown handler tracks all running tasks and coordinates their graceful termination when receiving `SIGINT` or `SIGTERM` signals.

**Sources:** [src/mcpo/main.py:38-55](), [src/mcpo/main.py:761-843]()

### Signal Handling and Task Cleanup

The shutdown process:

1. **Registers signal handlers** for `SIGINT` and `SIGTERM` [src/mcpo/main.py:785-794]().
2. **Tracks server task** and **shutdown wait task** [src/mcpo/main.py:808-825]().
3. **Waits for first completion** using `asyncio.wait()` [src/mcpo/main.py:826]().
4. **Cancels remaining tasks** and **waits for cleanup** [src/mcpo/main.py:832-835]().

This ensures all MCP connections (managed by `MCPConnectionManager`) are properly closed and resources are cleaned up before process termination.

**Sources:** [src/mcpo/main.py:761-843]()

---

# Page: Server Lifecycle & Startup

# Server Lifecycle & Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/__init__.py](src/mcpo/__init__.py)
- [src/mcpo/main.py](src/mcpo/main.py)

</details>



This document provides a detailed explanation of MCPO's startup sequence, lifespan management, and the sub-application pattern that enables multi-server hosting. It covers the complete lifecycle from CLI invocation through connection establishment, endpoint generation, and graceful shutdown.

**Scope**: This page focuses on the startup and shutdown mechanics of MCPO itself. For information about how endpoints are dynamically generated from MCP tool schemas, see [Dynamic Endpoint Generation](2.3). For details on the different MCP server transport types and how MCPO communicates with each, see [MCP Server Types & Transports](2.4). For configuration file structure, see [Configuration Files](3.2).

---

## Startup Sequence Overview

MCPO's startup follows a multi-phase initialization process that depends on whether it's running in single-server or multi-server mode. The system uses FastAPI's lifespan context managers to ensure proper resource management and graceful degradation.

```mermaid
stateDiagram-v2
    [*] --> CLI_Entry: "mcpo command"
    
    CLI_Entry --> Parse_Args: "main() in mcpo/__init__.py"
    Parse_Args --> Load_Env: "load_dotenv()"
    Load_Env --> Validate_Args
    
    state Validate_Args {
        [*] --> Check_Config
        Check_Config --> Single_Mode: "No --config flag"
        Check_Config --> Multi_Mode: "--config provided"
        
        Single_Mode --> Check_Separator: "Require -- separator"
        Check_Separator --> Extract_Command: "sys.argv after --"
    }
    
    Validate_Args --> Call_Run: "asyncio.run(run())"
    
    state Call_Run {
        [*] --> Setup_Logging: "Configure LOG_LEVEL"
        Setup_Logging --> Create_Main_App: "FastAPI(lifespan=lifespan)"
        Create_Main_App --> Add_Middleware: "CORS, APIKeyMiddleware"
        Add_Middleware --> Configure_Mode
        
        state Configure_Mode {
            [*] --> Mode_Check
            Mode_Check --> Single_Server: "server_command provided"
            Mode_Check --> Multi_Server: "config_path provided"
            
            Single_Server --> Set_State: "main_app.state.command"
            Multi_Server --> Load_Config: "load_config()"
            Load_Config --> Mount_Servers: "mount_config_servers()"
            Mount_Servers --> Setup_Watcher: "ConfigWatcher if hot_reload"
        }
        
        Configure_Mode --> Create_Uvicorn: "uvicorn.Config()"
        Create_Uvicorn --> Setup_Signals: "GracefulShutdown handlers"
        Setup_Signals --> Start_Server: "server.serve()"
    }
    
    Start_Server --> Lifespan_Start: "Lifespan __aenter__"
    
    state Lifespan_Start {
        [*] --> Check_App_Type
        Check_App_Type --> Main_App_Flow: "is_main_app=True"
        Check_App_Type --> Sub_App_Flow: "is_main_app=False"
        
        state Main_App_Flow {
            [*] --> Get_Mounts: "Iterate Mount routes"
            Get_Mounts --> Enter_Sub_Lifespan: "stack.enter_async_context()"
            Enter_Sub_Lifespan --> Track_Status: "is_connected flag"
            Track_Status --> Print_Summary: "Log successful/failed servers"
        }
        
        state Sub_App_Flow {
            [*] --> Check_OAuth: "oauth_config present?"
            Check_OAuth --> Create_OAuth: "create_oauth_provider()"
            Create_OAuth --> Select_Client: "stdio/sse/streamable-http"
            Select_Client --> Open_Connection: "async with client_context"
            Open_Connection --> Init_Session: "ClientSession(reader, writer)"
            Init_Session --> List_Tools: "session.list_tools()"
            List_Tools --> Create_Endpoints: "create_dynamic_endpoints()"
            Create_Endpoints --> Set_Connected: "is_connected = True"
        }
    }
    
    Lifespan_Start --> Running: "yield"
    Running --> Shutdown_Signal: "SIGTERM/SIGINT"
    Shutdown_Signal --> Lifespan_Exit: "__aexit__ all contexts"
    Lifespan_Exit --> [*]
```

**Diagram: MCPO Complete Startup State Machine**

**Sources:** [src/mcpo/__init__.py:13-156](), [src/mcpo/main.py:584-843](), [src/mcpo/main.py:419-582]()

---

## CLI Entry Point

The MCPO command-line interface is implemented using `typer` and serves as the primary entry point. The `main()` function in `src/mcpo/__init__.py` parses arguments and invokes the async `run()` function in `src/mcpo/main.py`.

### Argument Processing

| Argument Category | Key Arguments | Purpose |
|------------------|---------------|---------|
| **Network** | `--host`, `--port` | Server binding address |
| **Security** | `--api-key`, `--strict-auth`, `--ssl-certfile` | Authentication and TLS |
| **Server Config** | `--config`, `--type` | MCP server specification |
| **Operational** | `--hot-reload`, `--log-level` | Runtime behavior |

The CLI distinguishes between two operational modes:
1. **Single Server Mode**: Requires `--` separator followed by the MCP server command [src/mcpo/__init__.py:80-91]().
2. **Multi Server Mode**: Uses `--config` flag to specify a JSON configuration file [src/mcpo/__init__.py:95-96]().

**Sources:** [src/mcpo/__init__.py:14-156]()

---

## Configuration Loading and Validation

When running in multi-server mode, MCPO loads a JSON configuration file. The `validate_server_config` function ensures each server has the required fields based on its transport type.

```mermaid
graph TB
    LoadConfig["load_config()"] --> ReadJSON["json.load(config_path)"]
    ReadJSON --> CheckServers["Check mcpServers key exists"]
    CheckServers --> IterateServers["Iterate each server"]
    
    IterateServers --> ValidateServer["validate_server_config()"]
    
    ValidateServer --> CheckType{"Determine server type"}
    
    CheckType --> Stdio["stdio: command required"]
    CheckType --> SSE["sse: url required"]
    CheckType --> StreamableHTTP["streamable-http: url required"]
    
    Stdio --> ValidateCommand["command must be string"]
    ValidateCommand --> ValidateArgs["args must be list"]
    
    SSE --> ValidateURL1["url must be present"]
    StreamableHTTP --> ValidateURL2["url must be present"]
    
    ValidateArgs --> CheckDisabled["Check disabled_tools"]
    ValidateURL1 --> CheckDisabled
    ValidateURL2 --> CheckDisabled
    
    CheckDisabled --> ValidateHeaders["validate_client_header_forwarding_config()"]
    ValidateHeaders --> NextServer{"More servers?"}
```

**Diagram: Configuration Loading and Validation Flow**

**Sources:** [src/mcpo/main.py:189-223](), [src/mcpo/main.py:89-119]()

---

## FastAPI Application Creation

MCPO creates a hierarchical application structure. The main `FastAPI` app acts as a gateway, mounting sub-applications for each configured MCP server.

### Main Application Setup

The `run()` function in `src/mcpo/main.py` initializes the main application and stores configuration in `app.state`.

| State Variable | Purpose |
|----------------|---------|
| `shutdown_handler` | `GracefulShutdown` instance for signal handling [src/mcpo/main.py:772]() |
| `api_dependency` | `Depends(get_verify_api_key)` for auth [src/mcpo/main.py:615-618]() |
| `config_path` | Path to the config file for hot-reloading [src/mcpo/main.py:644]() |

### Sub-Application Creation

The `create_sub_app()` function generates a dedicated FastAPI instance for each MCP server, ensuring isolation of routes and middleware.

**Sources:** [src/mcpo/main.py:584-745](), [src/mcpo/main.py:121-193]()

---

## Lifespan Management

The `lifespan()` context manager in `src/mcpo/main.py` handles the connection to MCP servers and tool discovery.

### MCP Connection Manager

The `MCPConnectionManager` class encapsulates the lifecycle of the `ClientSession` and its underlying transport (stdio, SSE, or streamable-http).

```mermaid
classDiagram
    class MCPConnectionManager {
        +server_type: str
        +command: Optional[str]
        +args: List[str]
        +get_session() ClientSession
        +ensure_initialized()
        +reconnect()
        +close()
        -_create_client_context()
    }
    class ClientSession {
        +initialize()
        +list_tools()
        +call_tool()
    }
    MCPConnectionManager --> ClientSession : manages
```

**Diagram: MCPConnectionManager Class Structure**

**Sources:** [src/mcpo/main.py:56-187](), [src/mcpo/main.py:419-582]()

---

## Graceful Shutdown

MCPO implements comprehensive shutdown handling to ensure clean resource cleanup using the `GracefulShutdown` class and standard Unix signals.

```mermaid
sequenceDiagram
    participant Signal as "SIGTERM/SIGINT"
    participant Handler as "GracefulShutdown"
    participant MainTask as "Server Task"
    participant Lifespan as "Lifespan Contexts"
    
    Signal->>Handler: handle_signal(sig)
    Handler->>Handler: shutdown_event.set()
    Handler->>MainTask: Wait for completion
    
    MainTask->>Handler: Cancel tracked tasks
    MainTask->>Lifespan: Exit lifespan contexts
    
    Note over Lifespan: AsyncExitStack handles cleanup
    Lifespan->>Lifespan: Close all MCP sessions
```

**Diagram: Graceful Shutdown Sequence**

**Sources:** [src/mcpo/main.py:38-54](), [src/mcpo/main.py:770-843]()

---

## Hot Reload Support

When the `--hot-reload` flag is enabled, MCPO starts a `ConfigWatcher` that monitors the configuration file for changes and triggers the `reload_config_handler`.

**Sources:** [src/mcpo/main.py:747-756](), [src/mcpo/utils/config_watcher.py:1-50]()

---

## Summary

MCPO's startup lifecycle is designed for robustness:
1. **CLI Entry**: `mcpo/__init__.py` parses arguments.
2. **App Creation**: `main.py` sets up the FastAPI hierarchy.
3. **Lifespan**: `lifespan()` manages `MCPConnectionManager` and tool discovery.
4. **Shutdown**: `GracefulShutdown` ensures processes and sessions are terminated cleanly.

---

# Page: Dynamic Endpoint Generation

# Dynamic Endpoint Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/tests/__init__.py](src/mcpo/tests/__init__.py)
- [src/mcpo/tests/test_main.py](src/mcpo/tests/test_main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



## Purpose and Scope

This page documents how MCPO automatically generates FastAPI endpoints from MCP tool schemas. When an MCP server connection is established, MCPO queries the server for available tools, extracts their JSON Schema definitions, converts them to Pydantic models, and registers corresponding HTTP POST endpoints—all without requiring manual route definitions.

For information about the server lifecycle and when endpoint generation occurs, see [Server Lifecycle & Startup](#2.2). For details on how tool responses are processed after endpoint invocation, see [Tool Response Processing](#6.2). For error handling during endpoint execution, see [Error Handling & Status Codes](#6.3).

---

## Overview of the Generation Process

The dynamic endpoint generation process occurs during the sub-application lifespan startup, after the MCP client session is established. The complete pipeline transforms MCP tool definitions into fully-functional FastAPI routes with automatic request validation and response processing.

**High-Level Process Flow**

```mermaid
graph TB
    subgraph "Lifespan Startup"
        [A] --> [B]
        [A] ["ClientSession.initialize()"]
        [B] ["ClientSession.list_tools()"]
    end
    
    subgraph "create_dynamic_endpoints()"
        [C] --> [D]
        [D] --> [E]
        [C] ["Extract Tool Definitions"]
        [D] ["Filter Disabled Tools"]
        [E] ["For Each Tool..."]
    end
    
    subgraph "Per-Tool Processing"
        [F] --> [G]
        [G] --> [H]
        [H] --> [I]
        [I] --> [E]
        [F] ["Extract inputSchema<br/>and outputSchema"]
        [G] ["get_model_fields()<br/>Convert schema to Pydantic fields"]
        [H] ["get_tool_handler()<br/>Create async handler function"]
        [I] ["app.post()<br/>Register FastAPI route"]
    end
```

**Sources:** [src/mcpo/main.py:344-417](), [src/mcpo/main.py:419-582]()

---

## Schema Discovery Phase

When a sub-application's lifespan context enters (via `__aenter__`), it establishes an MCP connection and calls `create_dynamic_endpoints()`. This function begins by initializing the session and querying the MCP server for available tools.

**MCP Server Introspection**

```mermaid
sequenceDiagram
    participant App as "FastAPI Sub-App"
    participant CEF as "create_dynamic_endpoints()"
    participant Session as "ClientSession"
    participant MCP as "MCP Server"
    
    App->>CEF: await create_dynamic_endpoints(app)
    CEF->>Session: await session.initialize()
    Session->>MCP: JSON-RPC: initialize
    MCP-->>Session: InitializeResult
    Session-->>CEF: result
    
    Note over CEF: Update app.title, app.description
    
    CEF->>Session: await session.list_tools()
    Session->>MCP: JSON-RPC: tools/list
    MCP-->>Session: ListToolsResult
    Session-->>CEF: tools_result
    
    Note over CEF: Extract tools_result.tools<br/>Filter disabled_tools
    
    CEF->>CEF: For each tool:<br/>process schema and register route
```

**Sources:** [src/mcpo/main.py:344-373](), [src/mcpo/main.py:419-582]()

### Tool Schema Structure

Each `Tool` object returned by `list_tools()` contains:
- `name` (str): Tool identifier, becomes the endpoint path [src/mcpo/main.py:410]()
- `description` (str): Tool documentation, appears in OpenAPI docs [src/mcpo/main.py:412]()
- `inputSchema` (dict): JSON Schema defining required/optional parameters [src/mcpo/main.py:362]()

The `inputSchema` follows JSON Schema format with properties like `type`, `properties`, and `required` [src/mcpo/utils/main.py:126-171]().

### Disabled Tools Filtering

Before processing tools, MCPO checks the sub-app's `state.disabled_tools` list and filters out any tools whose names appear in that list [src/mcpo/main.py:365-372]().

---

## Schema-to-Model Conversion

The core of dynamic endpoint generation is converting JSON Schema definitions into Pydantic models. This is handled by `get_model_fields()`, which builds a dictionary of field specifications for `create_model()` [src/mcpo/utils/main.py:244-274]().

**Conversion Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        [GMF] ["get_model_fields()<br/>src/mcpo/utils/main.py:244"]
    end
    
    subgraph "Per-Property Processing"
        [PSP] ["_process_schema_property()<br/>src/mcpo/utils/main.py:91"]
        [Cache] ["_model_cache<br/>Dict[str, Type]"]
    end
    
    subgraph "Type Resolution"
        [Primitive] ["Primitive Types<br/>str, int, bool, float"]
        [Array] ["Array Types<br/>List[T]"]
        [Object] ["Object Types<br/>Nested BaseModel"]
        [Union] ["Union Types<br/>anyOf, type lists"]
        [Ref] ["$ref Resolution<br/>schema_defs lookup"]
    end
    
    [GMF] --> [PSP]
    [PSP] --> [Cache]
    [PSP] --> [Primitive]
    [PSP] --> [Array]
    [PSP] --> [Object]
    [PSP] --> [Union]
    [PSP] --> [Ref]
    
    [Object] -.->|recursive call| [PSP]
    [Array] -.->|recursive call| [PSP]
    
    [GMF] --> [ModelFields]
    [ModelFields] ["Dict[str, Tuple[Type, FieldInfo]]"]
    [ModelFields] --> [CreateModel]
    [CreateModel] ["create_model(**model_fields)"]
    [CreateModel] --> [PydanticModel]
```

**Sources:** [src/mcpo/utils/main.py:244-274](), [src/mcpo/utils/main.py:91-241]()

### Recursive Schema Processing

The `_process_schema_property()` function is the workhorse of schema conversion. It recursively processes nested schemas and returns a tuple of `(type_hint, FieldInfo)` [src/mcpo/utils/main.py:91-106]().

**Type Mapping Table**

| JSON Schema Type | Python Type Hint | Source |
|------------------|------------------|--------|
| `"string"` | `str` | [src/mcpo/utils/main.py:230-231]() |
| `"integer"` | `int` | [src/mcpo/utils/main.py:232-233]() |
| `"boolean"` | `bool` | [src/mcpo/utils/main.py:234-235]() |
| `"number"` | `float` | [src/mcpo/utils/main.py:236-237]() |
| `"null"` | `None` | [src/mcpo/utils/main.py:238-239]() |
| `"array"` | `List[T]` | [src/mcpo/utils/main.py:212-228]() |
| `"object"` | Nested `BaseModel` | [src/mcpo/utils/main.py:169-210]() |
| `anyOf` | `Union[...]` | [src/mcpo/utils/main.py:134-146]() |

### Circular Reference Detection

The `_model_cache` detects circular references by checking if the reference path is a prefix substring of the current model path [src/mcpo/utils/main.py:107-121]().

### Field Aliasing for Reserved Names

Pydantic v2 does not allow field names with leading underscores. MCPO strips leading underscores and uses Pydantic's `alias` parameter to map the Python name back to the original schema name [src/mcpo/utils/main.py:65-88](), [src/mcpo/utils/main.py:192-200]().

---

## Tool Handler Generation

MCPO creates an async handler function for each tool using `get_tool_handler()` [src/mcpo/utils/main.py:277-437]().

### Request Processing Steps

Inside each generated handler, the following steps occur:

1. **Pydantic Validation:** `form_data.model_dump(exclude_none=True, by_alias=True)` [src/mcpo/utils/main.py:296-300]().
2. **Header Forwarding:** `process_headers_for_server()` if enabled [src/mcpo/utils/main.py:302-306]().
3. **MCP Call:** `await session.call_tool(endpoint_name, arguments=args)` [src/mcpo/utils/main.py:313]().
4. **Response Processing:** `process_tool_response(result)` [src/mcpo/utils/main.py:44-62](), [src/mcpo/utils/main.py:326]().
5. **Exception Handling:** Mapping `McpError` to HTTP status codes [src/mcpo/utils/main.py:26-32](), [src/mcpo/utils/main.py:344-353]().

**Sources:** [src/mcpo/utils/main.py:277-437]()

---

## Route Registration

After creating the handler, `create_dynamic_endpoints()` registers it as a FastAPI POST route [src/mcpo/main.py:410-416]().

**Route Configuration:**

| Parameter | Value | Source |
|-----------|-------|--------|
| Path | `f"/{endpoint_name}"` | [src/mcpo/main.py:410]() |
| `summary` | Title-cased tool name | [src/mcpo/main.py:411]() |
| `description` | `tool.description` | [src/mcpo/main.py:412]() |
| `dependencies` | API key auth if set | [src/mcpo/main.py:416]() |

---

## Code Entity Reference Map

| Function | Location | Purpose |
|----------|----------|---------|
| `create_dynamic_endpoints()` | [src/mcpo/main.py:344-417]() | Orchestrates endpoint generation |
| `get_model_fields()` | [src/mcpo/utils/main.py:244-274]() | Converts Schema to Pydantic fields |
| `_process_schema_property()` | [src/mcpo/utils/main.py:91-241]() | Recursive schema processor |
| `get_tool_handler()` | [src/mcpo/utils/main.py:277-437]() | Creates async handler closures |
| `process_tool_response()` | [src/mcpo/utils/main.py:44-62]() | Formats MCP tool responses |

**Sources:** [src/mcpo/main.py:344-417](), [src/mcpo/utils/main.py:244-274](), [src/mcpo/utils/main.py:91-241](), [src/mcpo/utils/main.py:277-437](), [src/mcpo/utils/main.py:44-62]()

---

# Page: MCP Server Types & Transports

# MCP Server Types & Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcpo/main.py](src/mcpo/main.py)

</details>



This document explains the three MCP server transport types supported by MCPO: **stdio**, **SSE (Server-Sent Events)**, and **streamable-http**. It covers the technical details of how MCPO establishes connections, communicates with each transport type, and manages their lifecycles via the `MCPConnectionManager`.

## Transport Type Overview

MCPO supports three distinct transport mechanisms for communicating with MCP servers. These are managed by the `MCPConnectionManager` class, which handles session persistence and reconnection logic.

| Transport Type | Protocol | Connection Model | OAuth Support | Primary Use Case |
|---------------|----------|------------------|---------------|------------------|
| **stdio** | Process I/O | Child process spawn | ❌ No | Local MCP servers, CLI tools |
| **SSE** | HTTP + SSE | HTTP connection with event stream | ❌ No | Remote streaming MCP servers |
| **streamable-http** | HTTP with streaming | HTTP bidirectional streaming | ✅ Yes | Remote MCP servers with Auth |

**Sources:** [src/mcpo/main.py:56-86](), [src/mcpo/main.py:165-186]()

### Transport Type Normalization

MCPO normalizes transport type strings using `normalize_server_type` to handle variations in user configuration (e.g., underscores vs hyphens).

```mermaid
graph LR
    Input1["streamable_http"]
    Input2["streamable-http"]
    Input3["streamablehttp"]
    Input4["sse"]
    Input5["stdio"]
    
    Normalize["normalize_server_type()"]
    
    Output1["streamable-http"]
    Output2["sse"]
    Output3["stdio"]
    
    Input1 --> Normalize
    Input2 --> Normalize
    Input3 --> Normalize
    Input1 -.-> Output1
    Input2 -.-> Output1
    Input3 -.-> Output1
    
    Input4 --> Normalize
    Input4 -.-> Output2
    
    Input5 --> Normalize
    Input5 -.-> Output3
```

**Sources:** [src/mcpo/utils/main.py:26-26](), [src/mcpo/main.py:73-73]()

## The MCPConnectionManager

The `MCPConnectionManager` is the core entity responsible for the lifecycle of the `ClientSession`. It wraps the underlying transport and provides methods for initialization and transparent reconnection.

### Key Methods
- `get_session()`: Returns an active `ClientSession`, opening one if it doesn't exist [src/mcpo/main.py:92-96]().
- `ensure_initialized()`: Ensures the MCP `initialize` handshake has been completed [src/mcpo/main.py:98-111]().
- `reconnect()`: Closes the current session and opens a new one [src/mcpo/main.py:113-118]().
- `_create_client_context()`: Factory method that returns the appropriate MCP client based on `server_type` [src/mcpo/main.py:165-186]().

**Sources:** [src/mcpo/main.py:56-123]()

## stdio Transport

### Architecture

The stdio transport spawns MCP servers as child processes and communicates over standard input/output streams.

```mermaid
sequenceDiagram
    participant Manager as "MCPConnectionManager"
    participant StdioClient as "mcp.client.stdio.stdio_client"
    participant Process as "Child Process (Subprocess)"
    participant Session as "mcp.ClientSession"
    
    Manager->>Manager: _create_client_context()
    Note over Manager: server_type == "stdio"
    Manager->>StdioClient: stdio_client(StdioServerParameters)
    StdioClient->>Process: asyncio.create_subprocess_exec()
    Process-->>StdioClient: stdin/stdout pipes
    
    Manager->>Session: ClientSession(reader, writer)
    Manager->>Session: __aenter__()
    Session->>Process: JSON-RPC initialize
    Process-->>Session: InitializeResult
```

**Sources:** [src/mcpo/main.py:166-172](), [src/mcpo/main.py:124-149]()

### Implementation Details

The `stdio_client` is initialized using `StdioServerParameters`, which includes the command, arguments, and an environment dictionary merged from `os.environ` and the server config [src/mcpo/main.py:167-171]().

## SSE (Server-Sent Events) Transport

### Architecture

The SSE transport connects to remote MCP servers over HTTP, using a long-lived GET request for the event stream and POST requests for sending messages.

```mermaid
sequenceDiagram
    participant Manager as "MCPConnectionManager"
    participant SSEClient as "mcp.client.sse.sse_client"
    participant Remote as "Remote SSE Server"
    
    Manager->>Manager: _create_client_context()
    Note over Manager: server_type == "sse"
    Manager->>SSEClient: sse_client(url, headers, timeout)
    SSEClient->>Remote: HTTP GET (EventStream)
    Remote-->>SSEClient: SSE Stream
    
    Manager->>Manager: Create ClientSession
    Manager->>Remote: JSON-RPC via POST
```

**Sources:** [src/mcpo/main.py:173-179]()

### Implementation Details

- **Timeout:** Uses `sse_read_timeout` which defaults to 900 seconds unless `CONNECTION_TIMEOUT` is set [src/mcpo/main.py:35](), [src/mcpo/main.py:174-177]().
- **Headers:** Supports custom headers passed via configuration for basic authentication or custom metadata [src/mcpo/main.py:178-178]().

## streamable-http Transport

### Architecture

The `streamable-http` transport provides bidirectional streaming over HTTP and is the only transport that supports OAuth 2.1 integration via an `auth_provider`.

```mermaid
sequenceDiagram
    participant Manager as "MCPConnectionManager"
    participant OAuth as "OAuthProvider"
    participant StreamClient as "mcp.client.streamable_http.streamablehttp_client"
    participant Remote as "Remote HTTP Server"
    
    Manager->>Manager: _create_client_context()
    Note over Manager: server_type == "streamable-http"
    
    alt Auth Provider Present
        Manager->>OAuth: Get Access Token
        OAuth-->>Manager: Token
    end
    
    Manager->>StreamClient: streamablehttp_client(url, headers, auth)
    StreamClient->>Remote: HTTP Connection
```

**Sources:** [src/mcpo/main.py:180-185](), [src/mcpo/main.py:71-71]()

### Implementation Details

- **Auth Provider:** The `auth_provider` (typically an `OAuthProvider` instance) is passed into the `streamablehttp_client` to handle token injection into requests [src/mcpo/main.py:184-184]().
- **Flexibility:** This transport is designed for cloud-native MCP servers where standard HTTP infrastructure (load balancers, WAFs) is present.

## Configuration Validation

Before a connection is attempted, the configuration is validated to ensure the required fields for the specific transport are present.

```mermaid
graph TD
    V[validate_server_config] --> Type{Check Type}
    Type -- "sse/streamable-http" --> ReqURL{Has 'url'?}
    Type -- "stdio" --> ReqCmd{Has 'command'?}
    
    ReqURL -- No --> Err1[ValueError: url required]
    ReqCmd -- No --> Err2[ValueError: command required]
    
    ReqURL -- Yes --> Valid[Config OK]
    ReqCmd -- Yes --> Valid
```

**Sources:** [src/mcpo/main.py:189-204]()

## Connection Lifecycle Flow

The `MCPConnectionManager` ensures that sessions are opened and closed correctly using `AsyncExitStack` behavior within `_open_session_locked` and `_close_session_locked`.

1.  **Opening:** `_open_session_locked` enters the client context (e.g., `stdio_client`), then enters the `ClientSession` context [src/mcpo/main.py:124-149]().
2.  **Initialization:** `ensure_initialized` calls `session.initialize()` once per session [src/mcpo/main.py:98-111]().
3.  **Closing:** `_close_session_locked` ensures both the session and the underlying transport context are exited using `contextlib.suppress` to prevent cleanup errors from masking original issues [src/mcpo/main.py:150-164]().

**Sources:** [src/mcpo/main.py:124-164]()

---

# Page: Configuration & Usage

# Configuration & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcpo/__init__.py](src/mcpo/__init__.py)

</details>



This document provides a comprehensive guide to configuring and using MCPO in various deployment scenarios. It covers both operational modes (single server via CLI, multi-server via config file), environment variables, server type configuration, and common usage patterns.

For detailed CLI flag reference, see [Command-Line Interface](#3.1). For configuration file structure and schema, see [Configuration Files](#3.2). For runtime configuration updates, see [Hot Reload System](#3.3). For security-specific configuration (API keys, OAuth, CORS), see [Security](#4).

---

## Operational Modes

MCPO supports two distinct operational modes, selected based on the presence of the `--config` flag:

| Mode | Trigger | Use Case | Configuration Source |
|------|---------|----------|---------------------|
| **Single Server** | No `--config` flag | Development, simple deployments, single MCP server | CLI arguments + `--` separator |
| **Multi Server** | `--config` flag present | Production, multiple MCP servers, centralized config | JSON config file |

### Single Server Mode

In single server mode, the MCP server command is specified directly on the command line after the `--` separator. This mode is configured entirely through CLI flags.

```bash
uvx mcpo --port 8000 --api-key "secret" -- uvx mcp-server-time
```

The `--` separator is mandatory in this mode and parsed at [src/mcpo/__init__.py:82-91](). The command after `--` is captured as `server_command` and passed to the main application.

### Multi Server Mode

In multi server mode, MCPO reads server definitions from a JSON configuration file that follows the [Claude Desktop format](https://modelcontextprotocol.io/quickstart/user).

```bash
mcpo --config /path/to/config.json --port 8000 --api-key "secret"
```

Each server in the config gets its own sub-application mounted at a unique path prefix (e.g., `/memory`, `/time`). See [Configuration Files](#3.2) for detailed config schema.

**Configuration Mode Selection Diagram**

```mermaid
flowchart TD
    Start["mcpo command invoked"]
    CheckConfig{"--config flag<br/>present?"}
    ParseCLI["Parse CLI arguments<br/>src/mcpo/__init__.py:14-78"]
    
    CheckSeparator{"'--' separator<br/>found in sys.argv?"}
    ExtractCommand["Extract server_command<br/>sys.argv after '--'<br/>__init__.py:86-87"]
    
    LoadConfigFile["Read config.json<br/>validate_server_config()"]
    
    CreateApp["Create FastAPI app<br/>run() in main.py"]
    SingleMode["Single server mode<br/>One sub-app mounted"]
    MultiMode["Multi server mode<br/>mount_config_servers()"]
    
    Error1["Error: No '--' separator"]
    Error2["Error: No command after '--'"]
    
    Start --> ParseCLI
    ParseCLI --> CheckConfig
    
    CheckConfig -->|No| CheckSeparator
    CheckSeparator -->|No| Error1
    CheckSeparator -->|Yes| ExtractCommand
    ExtractCommand -->|Empty command| Error2
    ExtractCommand -->|Valid| CreateApp
    CreateApp --> SingleMode
    
    CheckConfig -->|Yes| LoadConfigFile
    LoadConfigFile --> CreateApp
    CreateApp --> MultiMode
```

**Sources:** [src/mcpo/__init__.py:14-156](), [README.md:28-141]()

---

## Environment Variables

MCPO supports three methods for setting environment variables, processed in the following order:

### Environment Variable Processing Pipeline

```mermaid
flowchart LR
    CLI["--env flag<br/>key=value pairs"]
    EnvFile["--env-path flag<br/>Points to .env file"]
    SystemEnv["System environment"]
    
    ParseEnv["Parse --env values<br/>Split on '='<br/>__init__.py:104-107"]
    LoadDotenv["load_dotenv(env_path)<br/>__init__.py:111"]
    MergeDict["Merge into env_dict<br/>__init__.py:112"]
    SetOsEnv["os.environ[key] = value<br/>__init__.py:115-116"]
    
    CLI --> ParseEnv
    EnvFile --> LoadDotenv
    ParseEnv --> SetOsEnv
    LoadDotenv --> MergeDict
    MergeDict --> SetOsEnv
    SystemEnv -.->|"Already available"| SetOsEnv
```

**Sources:** [src/mcpo/__init__.py:103-118]()

### CLI Environment Variables

Individual environment variables can be set via the `--env` flag:

```bash
mcpo --env "API_TOKEN=secret123" --env "DEBUG=true" -- your_command
```

Each `--env` argument is split on the first `=` character at [src/mcpo/__init__.py:106]().

### Environment File Loading

Load variables from a `.env` file using `--env-path`:

```bash
mcpo --env-path /path/to/.env -- your_command
```

The file is loaded using `dotenv.load_dotenv()` at [src/mcpo/__init__.py:111](). Variables from the file are merged with the system environment at [src/mcpo/__init__.py:112]().

### Log Level Configuration

The `--log-level` flag sets the `LOG_LEVEL` environment variable:

```bash
mcpo --log-level DEBUG -- your_command
```

Valid values: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. This is set at [src/mcpo/__init__.py:132-133]().

**Sources:** [src/mcpo/__init__.py:35-41](), [src/mcpo/__init__.py:75-77](), [src/mcpo/__init__.py:103-133]()

---

## Server Types

MCPO supports three MCP server transport protocols. The server type determines how MCPO communicates with the backend MCP server.

| Type | Transport | Use Case | CLI Flag Value |
|------|-----------|----------|----------------|
| **stdio** | Standard input/output | Local process servers (Node.js, Python) | `--server-type stdio` (default) |
| **SSE** | Server-Sent Events over HTTP | Remote HTTP MCP servers | `--server-type sse` |
| **streamable-http** | HTTP with bidirectional streaming | OAuth-protected MCP servers | `--server-type streamable-http` |

### stdio Server Type

Default transport for local MCP servers that communicate via standard input/output. MCPO spawns the command as a child process.

**CLI Usage:**
```bash
mcpo --server-type stdio -- npx @modelcontextprotocol/server-memory
```

**Config File:**
```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    }
  }
}
```

The `type` field is optional and defaults to `stdio` when `command` is present [README.md:111-115]().

### SSE Server Type

For MCP servers exposed via HTTP with Server-Sent Events. The URL is specified after the `--` separator or in the `url` field.

**CLI Usage:**
```bash
mcpo --server-type sse -- http://127.0.0.1:8001/sse
```

**With Custom Headers:**
```bash
mcpo --server-type sse --header '{"Authorization": "Bearer token"}' -- http://127.0.0.1:8001/sse
```

**Config File:**
```json
{
  "mcpServers": {
    "remote": {
      "type": "sse",
      "url": "http://127.0.0.1:8001/sse",
      "headers": {
        "Authorization": "Bearer token"
      }
    }
  }
}
```

### streamable-http Server Type

For MCP servers using bidirectional HTTP streaming, typically with OAuth 2.1 authentication [README.md:143-159]().

**CLI Usage:**
```bash
mcpo --server-type streamable-http -- http://127.0.0.1:8002/mcp
```

**Config File:**
```json
{
  "mcpServers": {
    "oauth_server": {
      "type": "streamable-http",
      "url": "http://127.0.0.1:8002/mcp",
      "oauth": {
        "server_url": "http://127.0.0.1:8002"
      }
    }
  }
}
```

**Server Type Configuration Flow**

```mermaid
flowchart TD
    Input["Server configuration<br/>CLI or config.json"]
    
    CheckType{"Determine type"}
    
    StdioConfig["type: 'stdio'<br/>or command present"]
    SSEConfig["type: 'sse'<br/>url present"]
    StreamConfig["type: 'streamable-http'<br/>url present"]
    
    CreateStdio["Create stdio_client<br/>StdioServerParameters"]
    CreateSSE["Create sse_client<br/>SSEServerParameters"]
    CreateStream["Create streamablehttp_client<br/>StreamableHTTPServerParameters"]
    
    SpawnProcess["Spawn child process<br/>subprocess communication"]
    HTTPConnection["HTTP/SSE connection<br/>to remote URL"]
    OAuthFlow["OAuth 2.1 flow<br/>if oauth config present"]
    
    SessionInit["ClientSession.initialize()"]
    ListTools["session.list_tools()"]
    CreateEndpoints["create_dynamic_endpoints()"]
    
    Input --> CheckType
    
    CheckType -->|"stdio (default)"| StdioConfig
    CheckType -->|"sse"| SSEConfig
    CheckType -->|"streamable-http"| StreamConfig
    
    StdioConfig --> CreateStdio
    SSEConfig --> CreateSSE
    StreamConfig --> CreateStream
    
    CreateStdio --> SpawnProcess
    CreateSSE --> HTTPConnection
    CreateStream --> OAuthFlow
    
    SpawnProcess --> SessionInit
    HTTPConnection --> SessionInit
    OAuthFlow --> SessionInit
    
    SessionInit --> ListTools
    ListTools --> CreateEndpoints
```

**Sources:** [README.md:42-59](), [README.md:121-132](), [src/mcpo/__init__.py:42-44]()

---

## Path and Routing Configuration

MCPO provides several options for controlling URL routing and path structure.

### Root Path (`--root-path`)

Sets the root path for the entire application, useful when MCPO is served behind a reverse proxy:

```bash
mcpo --root-path "/api/mcpo" --port 8000 -- your_command
```

All routes will be served under this prefix: `http://localhost:8000/api/mcpo/tool_name` [README.md:86]().

### Path Prefix (`--path-prefix`)

The `--path-prefix` option controls the URL prefix for dynamically generated endpoints. This is normalized to always start and end with `/` at [src/mcpo/__init__.py:120-129]():

```python
# Normalization logic
if path_prefix is None:
    path_prefix = "/"
if not path_prefix.endswith("/"):
    path_prefix = f"{path_prefix}/"
if not path_prefix.startswith("/"):
    path_prefix = f"/{path_prefix}"
```

### Multi-Server Routing

In multi-server mode, each server gets its own path prefix based on the config key [README.md:137-141]():

Routes:
- `/memory/create_memory`
- `/time/get_current_time`
- `/memory/docs` (OpenAPI docs)
- `/time/docs` (OpenAPI docs)

**Routing Architecture**

```mermaid
graph TB
    Client["HTTP Client<br/>Request"]
    
    MainApp["Main FastAPI App<br/>root_path configuration"]
    
    RootDocs["GET /<br/>Root documentation"]
    
    SubApp1["Sub-App: memory<br/>Mounted at /memory"]
    SubApp2["Sub-App: time<br/>Mounted at /time"]
    
    Routes1["POST /memory/create_memory<br/>POST /memory/recall_memory<br/>GET /memory/docs"]
    Routes2["POST /time/get_current_time<br/>POST /time/get_timezone<br/>GET /time/docs"]
    
    Client --> MainApp
    MainApp --> RootDocs
    MainApp -->|"mount('/memory')"| SubApp1
    MainApp -->|"mount('/time')"| SubApp2
    
    SubApp1 --> Routes1
    SubApp2 --> Routes2
```

**Sources:** [README.md:78-87](), [README.md:136-141](), [src/mcpo/__init__.py:63-129]()

---

## TLS/SSL Configuration

MCPO supports HTTPS via TLS/SSL certificates configured with `--ssl-certfile` and `--ssl-keyfile` flags at [src/mcpo/__init__.py:57-62]():

```bash
mcpo --ssl-certfile /path/to/cert.pem --ssl-keyfile /path/to/key.pem -- your_command
```

**Certificate Paths:**
- `--ssl-certfile`: Path to the SSL certificate file
- `--ssl-keyfile`: Path to the SSL private key file

**Sources:** [src/mcpo/__init__.py:57-62]()

---

## Next Steps

- For complete CLI reference including all flags and options, see [Command-Line Interface](#3.1)
- For detailed config file schema and advanced options, see [Configuration Files](#3.2)
- For runtime configuration updates without restart, see [Hot Reload System](#3.3)
- For security configuration (API keys, OAuth, CORS), see [Security](#4)
- For deployment examples and patterns, see [Deployment](#5)

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcpo/__init__.py](src/mcpo/__init__.py)

</details>



This document covers MCPO's command-line interface (CLI), including all available options, usage patterns, and operational modes. The CLI serves as the primary entry point for running MCPO proxy servers in both single-server and multi-server configurations.

For information about configuration file formats and hot-reload functionality, see [Configuration Files](#3.2). For authentication setup and security options, see [Hot Reload System](#3.3).

## CLI Architecture Overview

MCPO's CLI is built using the `typer` framework [src/mcpo/__init__.py:3-10]() and supports two primary operational modes: single-server mode (with command-line MCP server specification) and multi-server mode (using configuration files).

### CLI Command Flow

The CLI entry point parses arguments and prepares the environment before handing off execution to the `run` function in `mcpo.main`.

```mermaid
flowchart TD
    CLI["mcpo CLI Entry Point<br/>(src/mcpo/__init__.py)"] --> ArgParse["Typer Argument Parsing<br/>main() function"]
    ArgParse --> ModeCheck{"Config file<br/>provided?"}
    
    ModeCheck -->|No| SingleMode["Single Server Mode<br/>Parse server command after '--'"]
    ModeCheck -->|Yes| MultiMode["Multi-Server Mode<br/>Load config.json"]
    
    SingleMode --> ValidateCmd["Validate Server Command<br/>sys.argv after '--'"]
    ValidateCmd --> EnvSetup["Environment Setup<br/>load_dotenv(), env vars"]
    
    MultiMode --> ValidateConfig["Validate Config Path<br/>config_path parameter"]
    ValidateConfig --> EnvSetup
    
    EnvSetup --> PrefixNorm["Path Prefix Normalization<br/>Ensure starts/ends with '/'"]
    PrefixNorm --> RunCall["Call run() from mcpo.main<br/>asyncio.run()"]
    
    RunCall --> FastAPIApp["FastAPI Application<br/>Server startup"]
```

**Sources:** [src/mcpo/__init__.py:13-156]()

### CLI Parameter Categories

The CLI organizes parameters into logical categories for different aspects of server configuration:

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Server Basics** | `--host`, `--port`, `--name`, `--description`, `--version` | Basic server identification and network binding |
| **Authentication** | `--api-key`, `--strict-auth` | Security and access control |
| **Connection** | `--type`, `--header` | MCP server connection configuration |
| **Configuration** | `--config`, `--hot-reload` | File-based configuration management |
| **Environment** | `--env`, `--env-path`, `--log-level` | Environment variable and logging handling |
| **Network** | `--cors-allow-origins`, `--path-prefix`, `--root-path` | HTTP networking and routing |
| **Security** | `--ssl-certfile`, `--ssl-keyfile` | SSL/TLS encryption |

**Sources:** [src/mcpo/__init__.py:14-77]()

## Single Server Mode

Single server mode allows you to proxy a single MCP server by specifying its command directly on the command line after a `--` separator.

### Command Structure

```mermaid
flowchart LR
    MCPOCmd["mcpo"] --> Options["CLI Options<br/>--host, --port, etc."]
    Options --> Separator["-- separator"]
    Separator --> ServerCmd["MCP Server Command<br/>your_mcp_server_command"]
    
    subgraph "Command Validation"
        CmdCheck["sys.argv.index('--')"]
        CmdExtract["sys.argv[idx + 1:]"]
        CmdValidate["Ensure command exists"]
    end
    
    ServerCmd --> CmdCheck
    CmdCheck --> CmdExtract
    CmdExtract --> CmdValidate
```

### Usage Examples

**Basic stdio MCP server:**
```bash
uvx mcpo --port 8000 --api-key "secret" -- uvx mcp-server-time --local-timezone=America/New_York
```

**SSE-based MCP server:**
```bash
mcpo --port 8000 --api-key "secret" --server-type "sse" -- http://127.0.0.1:8001/sse
```

**Streamable HTTP MCP server:**
```bash
mcpo --port 8000 --api-key "secret" --server-type "streamable-http" -- http://127.0.0.1:8002/mcp
```

### Command Validation Logic

The CLI validates single server commands using this logic from `main()`:

```mermaid
flowchart TD
    StartCheck["config_path provided?"] -->|No| CheckSeparator["'--' in sys.argv?"]
    CheckSeparator -->|No| ErrorMsg["Print usage message<br/>typer.Exit(1)"]
    CheckSeparator -->|Yes| FindIndex["idx = sys.argv.index('--')"]
    FindIndex --> ExtractCmd["server_command = sys.argv[idx + 1:]"]
    ExtractCmd --> ValidateEmpty["server_command empty?"]
    ValidateEmpty -->|Yes| ErrorEmpty["Error: Must specify MCP server command"]
    ValidateEmpty -->|No| Success["Command validated"]
    
    StartCheck -->|Yes| ConfigMode["Use config file mode"]
```

**Sources:** [src/mcpo/__init__.py:79-91](), [README.md:32-59]()

## Multi-Server Mode

Multi-server mode uses a configuration file to define multiple MCP servers that are served simultaneously under different routes.

### Configuration File Usage

```bash
# Basic config file usage
mcpo --config /path/to/config.json

# With hot-reload enabled
mcpo --config /path/to/config.json --hot-reload
```

When using config file mode, the CLI bypasses the requirement for the `--` separator and passes the `config_path` parameter to the `run()` function [src/mcpo/__init__.py:80-95]().

### Hot-Reload Functionality

The `--hot-reload` flag enables automatic configuration file monitoring:

```mermaid
flowchart TD
    ConfigFile["config.json"] --> FileWatcher["ConfigWatcher<br/>(File system monitoring)"]
    FileWatcher --> ChangeDetected["File change detected"]
    ChangeDetected --> ReloadProcess["Reload servers<br/>without downtime"]
    ReloadProcess --> NewEndpoints["Update FastAPI routes<br/>Dynamic endpoint generation"]
```

**Sources:** [src/mcpo/__init__.py:72-74](), [README.md:89-105]()

## Server Connection Types

MCPO supports three MCP server connection types, specified via the `--type` (or `--server-type`) parameter:

### Connection Type Matrix

| Type | CLI Value | Default | Purpose |
|------|-----------|---------|---------|
| **Standard I/O** | `stdio` | ✓ | Process-based MCP servers using stdin/stdout |
| **Server-Sent Events** | `sse` |  | HTTP-based MCP servers with SSE protocol |
| **Streamable HTTP** | `streamable-http` |  | HTTP-based MCP servers with streaming protocol |

### Server Type Configuration

```mermaid
flowchart TD
    ServerType["--server-type parameter"] --> TypeCheck{"Value?"}
    
    TypeCheck -->|"stdio" or unspecified| StdioMode["Process Execution<br/>subprocess communication"]
    TypeCheck -->|"sse"| SSEMode["HTTP Connection<br/>Server-Sent Events"]
    TypeCheck -->|"streamable-http"| StreamMode["HTTP Connection<br/>Streamable protocol"]
    
    SSEMode --> HeaderSupport["--header support<br/>JSON format headers"]
    StreamMode --> HeaderSupport
    
    StdioMode --> ProcessSpawn["spawn MCP process<br/>stdio communication"]
    HeaderSupport --> HTTPConnect["HTTP client connection<br/>Custom headers"]
```

**Sources:** [src/mcpo/__init__.py:42-44](), [README.md:43-59]()

## Authentication and Security Options

The CLI provides several authentication and security configuration options:

### Authentication Parameters

| Parameter | Short | Default | Description |
|-----------|--------|---------|-------------|
| `--api-key` | `-k` | `None` | API key for endpoint authentication |
| `--strict-auth` | | `False` | Extends auth to docs/OpenAPI endpoints |
| `--cors-allow-origins` | | `["*"]` | CORS policy configuration |

### SSL/TLS Configuration

| Parameter | Short | Default | Description |
|-----------|--------|---------|-------------|
| `--ssl-certfile` | `-t` | `None` | SSL certificate file path |
| `--ssl-keyfile` | `-K` | `None` | SSL private key file path |

### Security Flow

```mermaid
flowchart TD
    Request["HTTP Request"] --> AuthCheck{"API key<br/>provided?"}
    
    AuthCheck -->|Yes| KeyValidation["Validate API key<br/>Bearer or Basic auth"]
    AuthCheck -->|No| StrictCheck{"--strict-auth<br/>enabled?"}
    
    StrictCheck -->|Yes| BlockRequest["Block request<br/>401 Unauthorized"]
    StrictCheck -->|No| PublicEndpoint{"Public endpoint?<br/>/docs, /openapi.json"}
    
    PublicEndpoint -->|Yes| AllowRequest["Allow request"]
    PublicEndpoint -->|No| BlockRequest
    
    KeyValidation -->|Valid| AllowRequest
    KeyValidation -->|Invalid| BlockRequest
```

**Sources:** [src/mcpo/__init__.py:25-34](), [src/mcpo/__init__.py:57-62]()

## Environment and Development Options

### Environment Variable Management

The CLI supports environment variables through multiple mechanisms:

| Parameter | Purpose | Format |
|-----------|---------|---------|
| `--env` / `-e` | Inline environment variables | `KEY=value` pairs |
| `--env-path` | Environment file path | Path to `.env` file |
| `--log-level` | System logging level | `DEBUG`, `INFO`, etc. |

### Environment Processing Flow

```mermaid
flowchart TD
    EnvInput["Environment Input"] --> EnvCheck{"--env parameters<br/>provided?"}
    
    EnvCheck -->|Yes| ParseInline["Parse inline vars<br/>key=value format"]
    ParseInline --> EnvDict["env_dict collection"]
    
    EnvCheck -->|No| EnvDict
    
    EnvDict --> FileCheck{"--env-path<br/>provided?"}
    FileCheck -->|Yes| LoadDotenv["load_dotenv(env_path)<br/>Update env_dict"]
    FileCheck -->|No| SetVars["Set environment variables<br/>os.environ[key] = value"]
    
    LoadDotenv --> SetVars
```

**Sources:** [src/mcpo/__init__.py:35-41](), [src/mcpo/__init__.py:102-118](), [src/mcpo/__init__.py:132-133]()

## Path and Prefix Normalization

The CLI handles routing configuration through `root_path` and `path_prefix`.

### Prefix Processing Logic

The `path_prefix` is automatically normalized to ensure it starts and ends with a forward slash.

```mermaid
flowchart TD
    PrefixInput["--path-prefix input"] --> DefaultCheck{"Input provided?"}
    
    DefaultCheck -->|No| SetDefault["path_prefix = '/'"]
    DefaultCheck -->|Yes| CheckEnd{"Ends with '/'?"}
    
    CheckEnd -->|No| AddEnd["path_prefix = f'{path_prefix}/'"]
    CheckEnd -->|Yes| CheckStart{"Starts with '/'?"}
    
    AddEnd --> CheckStart
    CheckStart -->|No| AddStart["path_prefix = f'/{path_prefix}'"]
    CheckStart -->|Yes| Normalized["Normalized path prefix"]
    
    AddStart --> Normalized
    SetDefault --> Normalized
```

**Sources:** [src/mcpo/__init__.py:63-68](), [src/mcpo/__init__.py:121-129]()

## Complete CLI Reference

### Command Syntax

```bash
mcpo [OPTIONS] [-- SERVER_COMMAND...]
```

### All Available Options

| Option | Short | Type | Default | Description |
|--------|--------|------|---------|-------------|
| `--host` | `-h` | `str` | `"0.0.0.0"` | Host address to bind server |
| `--port` | `-p` | `int` | `8000` | Port number to bind server |
| `--cors-allow-origins` | | `List[str]` | `["*"]` | CORS allowed origins |
| `--api-key` | `-k` | `str` | `None` | API key for authentication |
| `--strict-auth` | | `bool` | `False` | API key protects all endpoints |
| `--env` | `-e` | `List[str]` | `None` | Environment variables |
| `--env-path` | | `str` | `None` | Environment variables file path |
| `--type`/`--server-type` | | `str` | `"stdio"` | Server connection type |
| `--config` | `-c` | `str` | `None` | Configuration file path |
| `--name` | `-n` | `str` | `None` | Server name |
| `--description` | `-d` | `str` | `None` | Server description |
| `--version` | `-v` | `str` | `None` | Server version |
| `--ssl-certfile` | `-t` | `str` | `None` | SSL certificate file |
| `--ssl-keyfile` | `-K` | `str` | `None` | SSL private key file |
| `--root-path` | | `str` | `""` | Root path for reverse proxies |
| `--path-prefix` | | `str` | `None` | URL path prefix |
| `--header` | `-H` | `str` | `None` | Headers in JSON format |
| `--hot-reload` | | `bool` | `False` | Enable config hot-reload |
| `--log-level` | | `str` | `None` | Set log level (DEBUG, INFO, etc.) |

**Sources:** [src/mcpo/__init__.py:14-77]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/mcpo/main.py](src/mcpo/main.py)

</details>



This document describes the structure and options available in MCPO's configuration files. Configuration files enable multi-server mode, allowing you to expose multiple MCP servers through a single MCPO instance. For command-line interface options, see [Command-Line Interface](#3.1). For hot-reload functionality, see [Hot Reload System](#3.3). For authentication and security configuration, see [API Key Authentication](#4.1) and [OAuth 2.0 Integration](#4.2).

## Configuration File Overview

MCPO uses JSON configuration files to define multiple MCP servers in a single deployment. The configuration format follows the [Claude Desktop](https://modelcontextprotocol.io/quickstart/user) configuration standard, ensuring compatibility with existing MCP ecosystem tools.

### Configuration Modes

| Mode | Configuration Method | Use Case |
|------|---------------------|----------|
| Single Server Mode | CLI arguments with `--` delimiter | Quick testing, single tool exposure |
| Multi-Server Mode | JSON file via `--config` | Production deployments, multiple tools |

### Loading Configuration Files

Configuration files are loaded and validated during MCPO startup. The logic resides in the `main` module, where the configuration is parsed to create sub-applications.

```mermaid
flowchart TD
    CLI["CLI Entrypoint"] --> LoadConfig["load_config()"]
    
    LoadConfig --> ParseJSON["json.load()"]
    ParseJSON --> CheckServers{"'mcpServers' present?"}
    
    CheckServers -->|No| ErrorNoServers["ValueError: No 'mcpServers' found"]
    CheckServers -->|Yes| IterateServers["Iterate server definitions"]
    
    IterateServers --> ValidateServer["validate_server_config()"]
    ValidateServer --> ValidateHeaders["validate_client_header_forwarding_config()"]
    ValidateHeaders --> NextServer{"More servers?"}
    
    NextServer -->|Yes| IterateServers
    NextServer -->|No| ReturnConfig["Return config_data"]
    
    ReturnConfig --> MountServers["mount_config_servers()"]
    MountServers --> CreateSubApps["create_sub_app() for each"]
    CreateSubApps --> ConnectionManager["MCPConnectionManager"]
```

*Configuration Loading Flow*

Sources: [src/mcpo/main.py:189-223](), [src/mcpo/main.py:226-259]()

## Configuration File Structure

### Top-Level Format

The configuration file must contain a `mcpServers` object at the top level. Each key within this object represents a unique server name that becomes the URL path prefix for that server's endpoints.

```json
{
  "mcpServers": {
    "server_name_1": { /* server config */ },
    "server_name_2": { /* server config */ }
  }
}
```

**URL Mapping**: Each server is mounted at `/{server_name}`, so a server named `"memory"` will have endpoints accessible at `http://localhost:8000/memory/tool_name`.

Sources: [src/mcpo/main.py:236-241](), [README.md:109-135]()

## Server Types and Configuration Options

MCPO supports three types of MCP server connections, managed by the `MCPConnectionManager` class [src/mcpo/main.py:56-86]().

### Server Type: stdio

Standard input/output servers that spawn a child process.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `command` | string | Yes | Executable command (e.g., `"npx"`, `"uvx"`, `"python"`) |
| `args` | array of strings | No | Command-line arguments |
| `env` | object | No | Environment variables (merged with system environment) |
| `disabledTools` | array of strings | No | List of tool names to exclude from API |
| `client_header_forwarding` | object | No | Header forwarding configuration |

**Example:**
```json
{
  "memory": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-memory"],
    "env": {
      "LOG_LEVEL": "DEBUG"
    },
    "disabledTools": ["reset_memory"]
  }
}
```

Sources: [src/mcpo/main.py:166-172](), [src/mcpo/main.py:198-204](), [README.md:111-120]()

### Server Type: sse

Server-Sent Events servers accessed via HTTP.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be `"sse"` |
| `url` | string | Yes | SSE endpoint URL |
| `headers` | object | No | HTTP headers to include in requests |
| `disabledTools` | array of strings | No | List of tool names to exclude from API |

**Example:**
```json
{
  "remote_sse": {
    "type": "sse",
    "url": "http://127.0.0.1:8001/sse",
    "headers": {
      "Authorization": "Bearer secret-token"
    }
  }
}
```

Sources: [src/mcpo/main.py:173-179](), [src/mcpo/main.py:193-197](), [README.md:121-128]()

### Server Type: streamable-http

HTTP streaming servers with optional OAuth 2.0 authentication.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be `"streamable-http"` |
| `url` | string | Yes | HTTP endpoint URL |
| `headers` | object | No | HTTP headers to include in requests |
| `oauth` | object | No | OAuth 2.0 configuration |

**Example:**
```json
{
  "remote_http": {
    "type": "streamable-http",
    "url": "http://127.0.0.1:8002/mcp",
    "oauth": {
      "server_url": "http://auth.example.com"
    }
  }
}
```

Sources: [src/mcpo/main.py:180-185](), [README.md:129-132]()

### Server Type Validation

The `validate_server_config` function [src/mcpo/main.py:189-223]() enforces type-specific requirements:

```mermaid
graph TD
    Start["validate_server_config()"] --> GetType["Get server_cfg.type"]
    GetType --> Normalize["normalize_server_type()"]
    
    Normalize --> CheckType{Server Type?}
    
    CheckType -->|"sse"| ValidateSSE["Require 'url' field"]
    CheckType -->|"streamable-http"| ValidateHTTP["Require 'url' field"]
    CheckType -->|"stdio"| ValidateStdio["Require 'command' field"]
    
    ValidateSSE --> URLCheck{"url present?"}
    ValidateHTTP --> URLCheck
    
    URLCheck -->|No| ErrorURL["ValueError: requires 'url' field"]
    URLCheck -->|Yes| ValidateDisabled["Validate 'disabledTools'"]
    
    ValidateStdio --> CmdCheck{"'command' is string?"}
    CmdCheck -->|No| ErrorCmd["ValueError: 'command' must be string"]
    CmdCheck -->|Yes| ArgsCheck{"'args' present?"}
    
    ArgsCheck -->|Yes| ArgsList{"'args' is list?"}
    ArgsCheck -->|No| ValidateDisabled
    
    ArgsList -->|No| ErrorArgs["ValueError: 'args' must be list"]
    ArgsList -->|Yes| ValidateDisabled
    
    ValidateDisabled --> DisabledCheck{"'disabledTools' present?"}
    DisabledCheck -->|No| Success["Validation passed"]
    DisabledCheck -->|Yes| DisabledList{"is list?"}
    
    DisabledList -->|No| ErrorDisabled["ValueError: must be list"]
    DisabledList -->|Yes| Success
```

*Server Configuration Validation Flow*

Sources: [src/mcpo/main.py:189-223]()

## Common Configuration Options

### Disabled Tools

Any server type can disable specific tools from being exposed via the API using the `disabledTools` key:

```json
{
  "time": {
    "command": "uvx",
    "args": ["mcp-server-time"],
    "disabledTools": ["convert_time"]
  }
}
```

The disabled tools are filtered during endpoint creation in `create_dynamic_endpoints` [src/mcpo/main.py:388-444]().

Sources: [src/mcpo/main.py:218-223](), [README.md:119]()

### Header Forwarding Configuration

The `client_header_forwarding` configuration controls which HTTP headers from client requests are forwarded to the MCP server. This is validated by `validate_client_header_forwarding_config` [src/mcpo/utils/headers.py:8-25]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | boolean | `false` | Enable header forwarding |
| `whitelist` | array of strings | `[]` | Only forward these headers |
| `blacklist` | array of strings | `[]` | Never forward these headers |
| `debug_headers` | boolean | `false` | Log forwarded headers for debugging |

Sources: [src/mcpo/utils/headers.py:8-25](), [src/mcpo/main.py:214-216]()

### OAuth Configuration

OAuth 2.0 authentication is supported for `streamable-http` servers. MCPO implements dynamic client registration by default via `create_oauth_provider` [src/mcpo/utils/oauth.py:304-328]().

**Minimal Configuration (Dynamic Registration):**
```json
{
  "oauth_server": {
    "type": "streamable-http",
    "url": "http://api.example.com/mcp",
    "oauth": {
      "server_url": "http://api.example.com"
    }
  }
}
```

**Full Configuration Options:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `server_url` | string | Yes | - | OAuth server base URL |
| `storage_type` | string | No | `"file"` | Token storage: `"file"` or `"memory"` |
| `callback_port` | integer | No | `3030` | Local callback server port |
| `use_loopback` | boolean | No | `true` | Auto-open browser for authorization |

Sources: [README.md:143-199](), [src/mcpo/utils/oauth.py:304-328]()

## Environment Variables

Environment variables are merged when starting MCP servers, specifically for `stdio` transports.

### Environment Variable Precedence

Environment variables are merged in the following order:

1. **System Environment**: Variables from the parent process (`os.environ`).
2. **Server-Specific Environment**: Defined in configuration file's `env` object.

```mermaid
graph LR
    SystemEnv["os.environ"] --> Merge["Merge logic in MCPConnectionManager"]
    ConfigEnv["config.json 'env' object"] --> Merge
    
    Merge --> FinalEnv["Final Environment Dict"]
    
    FinalEnv --> StdioParams["StdioServerParameters(env=...)"]
    StdioParams --> StdioClient["stdio_client()"]
```

*Environment Variable Merging*

Sources: [src/mcpo/main.py:166-172]()

## Runtime Configuration Management

The runtime system maintains configuration state and handles dynamic updates through the FastAPI application state.

### Application State Management

```mermaid
graph TD
    ConfigLoad["load_config()"] --> AppState["FastAPI app.state"]
    
    AppState --> ConfigData["config_data"]
    AppState --> ConfigPath["config_path"]
    AppState --> ApiKey["api_key"]
    AppState --> ConnTimeout["connection_timeout"]
    
    ConfigPath --> ConfigWatcher["ConfigWatcher"]
    ConfigWatcher --> ReloadTrigger["reload_config_servers()"]
```

*Runtime State Management*

Sources: [src/mcpo/main.py:262-311](), [src/mcpo/utils/config_watcher.py:10-24]()

### Sub-Application Creation

The `create_sub_app` function [src/mcpo/main.py:314-385]() generates individual FastAPI applications for each MCP server. It initializes an `MCPConnectionManager` [src/mcpo/main.py:56-86]() which handles the lifecycle of the `ClientSession` [src/mcpo/main.py:89-96]().

Sources: [src/mcpo/main.py:56-187](), [src/mcpo/main.py:314-385]()

---

# Page: Hot Reload System

# Hot Reload System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/tests/test_hot_reload.py](src/mcpo/tests/test_hot_reload.py)
- [src/mcpo/utils/config_watcher.py](src/mcpo/utils/config_watcher.py)

</details>



## Purpose and Scope

This document describes MCPO's hot reload system, which enables dynamic reconfiguration of MCP servers without restarting the application gateway. The system monitors the configuration file for changes and automatically remounts, updates, or removes servers based on configuration differences.

For information about the configuration file structure itself, see [3.2 Configuration Files](). For CLI options to enable hot reload, see [3.1 Command-Line Interface]().

---

## Overview

The hot reload system provides zero-downtime configuration updates when running MCPO in multi-server mode with a configuration file. When enabled via the `--hot-reload` flag, MCPO monitors the configuration file for changes and dynamically adjusts the running server topology.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Add Servers** | Mount new MCP servers without restart |
| **Remove Servers** | Unmount and cleanup servers no longer in config |
| **Update Servers** | Detect configuration changes and remount affected servers |
| **Graceful Cleanup** | Properly close connections and cleanup resources |
| **Rollback on Failure** | Revert to previous configuration if reload fails |
| **Symlink Support** | Track configuration files through symbolic links |

### Usage

```bash
mcpo --config config.json --hot-reload
```

**Note**: Hot reload only works with configuration files (`--config`). Single-server mode (direct CLI arguments) does not support hot reload.

**Sources**: [src/mcpo/main.py:591-755](), [CHANGELOG.md:57-58]()

---

## System Architecture

The hot reload system consists of three main components: a file watcher, a reload handler, and lifespan management.

### Component Diagram

```mermaid
graph TB
    subgraph "File System"
        ConfigFile["config.json"]
        SymLink["Symbolic Link<br/>(optional)"]
    end
    
    subgraph "ConfigWatcher System"
        ConfigWatcher["ConfigWatcher<br/>src/mcpo/utils/config_watcher.py"]
        ConfigChangeHandler["ConfigChangeHandler<br/>FileSystemEventHandler"]
        Observer["watchdog.Observer<br/>Background Thread"]
    end
    
    subgraph "Main Application"
        MainApp["FastAPI main_app"]
        AppState["app.state<br/>config_data, active_lifespans"]
        ReloadHandler["reload_config_handler()<br/>src/mcpo/main.py:244-341"]
    end
    
    subgraph "Server Management"
        UnmountServers["unmount_servers()<br/>line 225-242"]
        CreateSubApp["create_sub_app()<br/>line 121-193"]
        MountServers["mount_config_servers()<br/>line 196-223"]
    end
    
    subgraph "Sub-Applications"
        SubApp1["SubApp 1<br/>MCP Server 1"]
        SubApp2["SubApp 2<br/>MCP Server 2"]
        Lifespan1["lifespan_context"]
        Lifespan2["lifespan_context"]
    end
    
    ConfigFile -.->|watches| Observer
    SymLink -.->|resolves to| ConfigFile
    Observer -->|"on_modified<br/>on_moved<br/>on_created"| ConfigChangeHandler
    ConfigChangeHandler -->|"debounce & validate"| ConfigChangeHandler
    ConfigChangeHandler -->|"asyncio.run_coroutine_threadsafe"| ReloadHandler
    
    ReloadHandler -->|"reads"| AppState
    ReloadHandler -->|"compare configs"| ReloadHandler
    ReloadHandler -->|"remove"| UnmountServers
    ReloadHandler -->|"create"| CreateSubApp
    ReloadHandler -->|"mount"| MountServers
    ReloadHandler -->|"updates"| AppState
    
    UnmountServers -.->|"cleanup"| Lifespan1
    CreateSubApp -->|"new instance"| SubApp1
    MountServers -->|"mount & initialize"| SubApp2
    
    SubApp1 -.->|"stores"| Lifespan1
    SubApp2 -.->|"stores"| Lifespan2
    AppState -->|"tracks"| Lifespan1
    AppState -->|"tracks"| Lifespan2
    
    ConfigWatcher -->|"owns"| ConfigChangeHandler
    ConfigWatcher -->|"manages"| Observer
    MainApp -->|"creates & starts"| ConfigWatcher
```

**Sources**: [src/mcpo/utils/config_watcher.py:123-171](), [src/mcpo/main.py:244-341]()

---

## Configuration File Watching

### ConfigWatcher Class

The `ConfigWatcher` class manages the `watchdog.Observer` and coordinates between the file system thread and the main async event loop.

```mermaid
classDiagram
    class ConfigWatcher {
        +Path origin_config_path
        +Path config_path
        +Callable reload_callback
        +Observer observer
        +ConfigChangeHandler handler
        +AbstractEventLoop loop
        +start()
        +stop()
    }
    
    class ConfigChangeHandler {
        +Path origin_config_path
        +Path config_path
        +bool is_symlink
        +Callable reload_callback
        +AbstractEventLoop loop
        +float _last_modification
        +float _debounce_delay
        +on_modified(event)
        +on_moved(event)
        +on_created(event)
        -_trigger_reload()
        -_handle_config_change()
    }
    
    class Observer {
        <<watchdog>>
        +schedule(handler, path)
        +start()
        +stop()
        +join()
    }
    
    ConfigWatcher --> ConfigChangeHandler : creates
    ConfigWatcher --> Observer : manages
    ConfigChangeHandler --> Observer : registered with
```

### File Event Handling

The `ConfigChangeHandler` listens for three types of file system events:

1. **Modified Events** (`on_modified`): Direct file edits [src/mcpo/utils/config_watcher.py:27-49]().
2. **Move Events** (`on_moved`): Atomic writes (common with editors using temporary files) [src/mcpo/utils/config_watcher.py:51-64]().
3. **Create Events** (`on_created`): New file creation at the watched path [src/mcpo/utils/config_watcher.py:66-79]().

Each event triggers the same reload pipeline with debouncing to prevent duplicate reloads during rapid writes.

### Debouncing Mechanism

```mermaid
sequenceDiagram
    participant FS as File System
    participant Handler as ConfigChangeHandler
    participant Timer as _last_modification
    participant Loop as Async Event Loop
    
    FS->>Handler: File Modified (event 1)
    Handler->>Timer: Check time since last reload
    Timer-->>Handler: 0.0s (OK)
    Handler->>Handler: Update _last_modification
    Handler->>Loop: run_coroutine_threadsafe(_handle_config_change)
    
    Note over Handler,Loop: 100ms later
    FS->>Handler: File Modified (event 2)
    Handler->>Timer: Check time since last reload
    Timer-->>Handler: 0.1s (< 0.5s threshold)
    Handler->>Handler: Ignore (debounced)
    
    Note over Handler,Loop: 600ms later
    FS->>Handler: File Modified (event 3)
    Handler->>Timer: Check time since last reload
    Timer-->>Handler: 0.6s (> 0.5s threshold)
    Handler->>Handler: Update _last_modification
    Handler->>Loop: run_coroutine_threadsafe(_handle_config_change)
```

The debounce delay is set to 500ms [src/mcpo/utils/config_watcher.py:25]() to handle:
- Rapid successive file modifications.
- Multiple events from a single save operation (e.g., metadata updates).
- Temporary file operations by text editors performing atomic saves.

**Sources**: [src/mcpo/utils/config_watcher.py:15-121]()

---

## Reload Process

### reload_config_handler Function

The `reload_config_handler()` function orchestrates the entire reload process by comparing the `old_config` and `new_config` and performing differential updates [src/mcpo/main.py:244-341]().

### Reload State Machine

```mermaid
stateDiagram-v2
    [*] --> BackupRoutes: Start reload
    BackupRoutes --> CompareConfigs: Backup current routes
    
    CompareConfigs --> CalculateDiff: Load old & new config
    
    state CalculateDiff {
        [*] --> SetOperations
        SetOperations --> servers_to_add
        SetOperations --> servers_to_remove
        SetOperations --> servers_to_check
        
        servers_to_check --> CompareServerConfigs
        CompareServerConfigs --> servers_to_update
    }
    
    CalculateDiff --> RemoveServers: Diff calculated
    
    state RemoveServers {
        [*] --> IterateRemovals
        IterateRemovals --> CallUnmount: For each server
        CallUnmount --> CleanupLifespan
        CleanupLifespan --> IterateRemovals: More servers?
        IterateRemovals --> [*]: Done
    }
    
    RemoveServers --> UpdateServers: Servers removed
    
    state UpdateServers {
        [*] --> AddToRemoveList
        AddToRemoveList --> UnmountUpdated
        UnmountUpdated --> AddToAddList
        AddToAddList --> [*]
    }
    
    UpdateServers --> AddServers: Updated servers queued
    
    state AddServers {
        [*] --> IterateAdditions
        IterateAdditions --> CreateSubApp: For each server
        CreateSubApp --> MountSubApp
        MountSubApp --> InitLifespan: mount(path, sub_app)
        InitLifespan --> EnterLifespan: lifespan_context.__aenter__()
        EnterLifespan --> StoreContext: active_lifespans[name] = context
        StoreContext --> CheckConnection
        CheckConnection --> IterateAdditions: More servers?
        IterateAdditions --> [*]: Done
    }
    
    AddServers --> UpdateState: All servers added
    UpdateState --> Success: Store new config_data
    
    Success --> [*]: Reload complete
    
    CreateSubApp --> RollbackOnError: Exception
    MountSubApp --> RollbackOnError: Exception
    InitLifespan --> RollbackOnError: Exception
    
    state RollbackOnError {
        [*] --> RestoreRoutes
        RestoreRoutes --> LogError
        LogError --> [*]: Raise exception
    }
    
    RollbackOnError --> [*]: Rollback complete
```

### Configuration Comparison

The reload handler uses set operations to determine which servers need changes:

| Set Operation | Purpose | Code Location |
|--------------|---------|---------------|
| `servers_to_add` | `new_servers - old_servers` | [src/mcpo/main.py:254]() |
| `servers_to_remove` | `old_servers - new_servers` | [src/mcpo/main.py:255]() |
| `servers_to_check` | `old_servers & new_servers` | [src/mcpo/main.py:256]() |
| `servers_to_update` | Servers where the configuration dictionary has changed | [src/mcpo/main.py:273-278]() |

### Error Handling and Rollback

The reload process includes comprehensive error handling to ensure the gateway remains stable:

1. **Route Backup**: Current routes are backed up before any changes are applied [src/mcpo/main.py:247]().
2. **Try-Catch Block**: All operations are wrapped in a try-catch block to capture failures in server initialization [src/mcpo/main.py:249-341]().
3. **Rollback on Failure**: Routes are restored from the backup if any new server fails to mount or initialize [src/mcpo/main.py:329-331]().
4. **Lifespan Guard**: The reload handler checks for the presence of an async context manager before awaiting startup to prevent errors when lifespan context is unavailable [CHANGELOG.md:19]().

**Sources**: [src/mcpo/main.py:244-341](), [CHANGELOG.md:19-25]()

---

## Lifespan Management

### Active Lifespans Tracking

During hot reload, MCPO maintains a dictionary of active lifespan contexts in `app.state.active_lifespans` for cleanup:

```python
# Stored in app.state.active_lifespans
{
    "server_name_1": <lifespan_context_1>,
    "server_name_2": <lifespan_context_2>,
    ...
}
```

This tracking enables proper cleanup of transport resources and MCP sessions when servers are removed or updated [src/mcpo/main.py:236-242]().

### Lifespan Initialization Flow

```mermaid
sequenceDiagram
    participant RH as reload_config_handler
    participant SubApp as FastAPI Sub-App
    participant Router as sub_app.router
    participant LC as lifespan_context
    participant Session as MCP ClientSession
    participant State as app.state
    
    RH->>SubApp: create_sub_app(server_name, config)
    RH->>RH: main_app.mount(path, sub_app)
    RH->>Router: sub_app.router.lifespan_context(sub_app)
    Router-->>LC: Create context manager
    
    RH->>LC: await lifespan_context.__aenter__()
    
    Note over LC: Enter lifespan() function<br/>src/mcpo/main.py:419-582
    
    LC->>LC: Determine server_type (stdio/sse/streamable-http)
    LC->>LC: Create OAuth provider if configured
    LC->>Session: Connect via transport client
    LC->>Session: await session.initialize()
    LC->>Session: await session.list_tools()
    LC->>LC: create_dynamic_endpoints(app, session)
    LC->>State: Set is_connected = True
    LC-->>RH: Lifespan entered successfully
    
    RH->>State: active_lifespans[server_name] = lifespan_context
```

**Sources**: [src/mcpo/main.py:225-242](), [src/mcpo/main.py:290-314](), [src/mcpo/main.py:419-582]()

---

## Symlink Handling

The hot reload system properly handles symbolic links, which is critical for deployment patterns like Kubernetes ConfigMaps or atomic deployments where the config file is a symlink to a versioned directory [CHANGELOG.md:51-52]().

### Symlink Detection and Resolution

The `ConfigChangeHandler` stores the original path and whether it is a symlink at initialization [src/mcpo/utils/config_watcher.py:19-21](). On modification events, if the original path was a symlink, the handler re-resolves it to get the latest target [src/mcpo/utils/config_watcher.py:29-32]():

```python
if self.is_symlink:
    self.config_path = self.origin_config_path.resolve()  # Re-resolve to get the latest symlink target
    logger.info(f"Symlink file modified: {self.config_path}")
    self._trigger_reload()
```

**Sources**: [src/mcpo/utils/config_watcher.py:18-32](), [CHANGELOG.md:51-52]()

---

## Thread Safety and Event Loop Integration

The hot reload system bridges the `watchdog` background thread and the main `asyncio` event loop.

### Cross-Thread Communication

1. **Loop Capture**: The event loop reference is captured when `ConfigWatcher.start()` is called in the main thread [src/mcpo/utils/config_watcher.py:140-145]().
2. **Scheduling**: The `_trigger_reload` method uses `asyncio.run_coroutine_threadsafe` to schedule the async reload task from the watchdog thread into the main event loop [src/mcpo/utils/config_watcher.py:96]().

### Key Thread Safety Mechanisms

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| **Event Loop Reference** | Store main loop for thread-safe scheduling | [src/mcpo/utils/config_watcher.py:140-145]() |
| **run_coroutine_threadsafe** | Bridge watchdog thread to asyncio loop | [src/mcpo/utils/config_watcher.py:96]() |
| **Debouncing** | Prevent race conditions from rapid file events | [src/mcpo/utils/config_watcher.py:83-88]() |

**Sources**: [src/mcpo/utils/config_watcher.py:93-99](), [src/mcpo/utils/config_watcher.py:140-145]()

---

## Testing

MCPO includes comprehensive tests for the hot reload system in `src/mcpo/tests/test_hot_reload.py`.

### Test Coverage

| Test | Purpose |
|------|---------|
| `test_validate_server_config_stdio` | Validates stdio server configuration validation [src/mcpo/tests/test_hot_reload.py:12-16]() |
| `test_validate_server_config_sse` | Validates SSE server configuration validation [src/mcpo/tests/test_hot_reload.py:19-23]() |
| `test_load_config_valid` | Tests loading a valid JSON config file [src/mcpo/tests/test_hot_reload.py:58-72]() |
| `test_reload_config_handler` | Mocks a FastAPI app to verify route updates and config state changes [src/mcpo/tests/test_hot_reload.py:103-139]() |
| `test_config_watcher_initialization` | Verifies that the file watcher correctly initializes paths and callbacks [src/mcpo/tests/test_hot_reload.py:142-157]() |

**Sources**: [src/mcpo/tests/test_hot_reload.py:1-158]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/utils/auth.py](src/mcpo/utils/auth.py)
- [src/mcpo/utils/oauth.py](src/mcpo/utils/oauth.py)

</details>



This page documents MCPO's comprehensive security architecture, including transport encryption, authentication mechanisms, authorization controls, and secure communication patterns. MCPO implements defense-in-depth security with multiple configurable layers to protect both the gateway itself and communications with backend MCP servers.

For specific implementation details on API Key authentication, see [API Key Authentication](#4.1). For OAuth 2.0 configuration, see [OAuth 2.0 Integration](#4.2). For header management and transport security, see [Header Forwarding & CORS](#4.3).

## Security Architecture Overview

MCPO's security model consists of three primary layers that work together to provide comprehensive protection:

**Security Layers:**

| Layer | Components | Protection Scope |
|-------|-----------|------------------|
| **Transport Layer** | TLS/SSL encryption | Data in transit between clients and MCPO |
| **Application Layer** | `APIKeyMiddleware`, CORS, Strict Auth Mode | Request authentication and origin validation |
| **Backend Layer** | OAuth 2.0, Header Filtering | Secure communication with MCP servers |

### Security Components and Data Flow

The following diagram maps security components to their implementation classes and logic in the codebase.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["HTTP/HTTPS Client"]
    end
    
    subgraph "MCPO Gateway Security Layers"
        TLS["TLS/SSL Layer<br/>[uvicorn.run ssl_ params]"]
        CORS["CORSMiddleware<br/>[fastapi.middleware.cors]"]
        APIKey["APIKeyMiddleware<br/>[src/mcpo/utils/auth.py]"]
        StrictAuth{"Strict Auth Mode<br/>[--strict-auth flag]"}
        
        Client --> TLS
        TLS --> CORS
        CORS --> APIKey
        APIKey --> StrictAuth
    end
    
    subgraph "Request Processing"
        Docs["/docs endpoint"]
        Tools["Tool endpoints<br/>[POST /{tool_name}]"]
        
        StrictAuth -->|strict_auth=false| Docs
        StrictAuth -->|strict_auth=true| APIKey
        StrictAuth --> Tools
    end
    
    subgraph "Backend Communication Security"
        HeaderFilter["Header Filtering<br/>[process_headers_for_server]"]
        OAuth["OAuth Provider<br/>[src/mcpo/utils/oauth.py]"]
        
        Tools --> HeaderFilter
        HeaderFilter -->|OAuth configured| OAuth
    end
    
    subgraph "MCP Servers"
        StreamHTTP["streamablehttp_client<br/>[mcp.client.http]"]
        OtherServers["stdio_client, sse_client<br/>[mcp.client.stdio/sse]"]
        
        OAuth --> StreamHTTP
        HeaderFilter --> OtherServers
    end
```

**Sources:** [src/mcpo/main.py:1-843](), [src/mcpo/utils/auth.py:39-42](), [src/mcpo/utils/oauth.py:14-15]()

## Transport Layer Security

MCPO supports TLS/SSL encryption to protect data in transit. This is configured via command-line flags that specify the certificate and private key files.

- **SSL Configuration**: [src/mcpo/main.py:611-612]()
- **Server Startup with SSL**: [src/mcpo/main.py:760-768]()

The TLS configuration is passed to the underlying `uvicorn` server, ensuring all incoming traffic is encrypted before reaching the FastAPI application.

## Application Layer Security

### API Key Authentication

MCPO implements an `APIKeyMiddleware` that supports both **Bearer Token** and **Basic Auth** schemes.

```mermaid
graph LR
    subgraph "src/mcpo/utils/auth.py"
        Middleware["APIKeyMiddleware"]
        VerifyFunc["get_verify_api_key"]
    end

    Request["Incoming Request"] --> Middleware
    Middleware -->|"Check Authorization Header"| HeaderType{Header Type}
    
    HeaderType -->|"Bearer <key>"| Bearer["Compare token to api_key"]
    HeaderType -->|"Basic <base64>"| Basic["Decode and compare password to api_key"]
    
    Bearer --> Result
    Basic --> Result
    Result{Match?} -->|Yes| Next["call_next(request)"]
    Result -->|No| Error["401/403 JSONResponse"]
```

- **Middleware Definition**: [src/mcpo/utils/auth.py:39-101]()
- **Dependency Injection Logic**: [src/mcpo/utils/auth.py:19-36]()

For details, see [API Key Authentication](#4.1).

### Strict Authentication Mode

The `--strict-auth` flag determines if documentation and OpenAPI schemas are protected by the API key.
- **Implementation**: [src/mcpo/main.py:174-175](), [src/mcpo/main.py:681-682]()

### CORS (Cross-Origin Resource Sharing)

MCPO uses `CORSMiddleware` to manage cross-origin requests, defaulting to `allow_origins=["*"]` unless configured otherwise via `--cors-allow-origins`.
- **Main App CORS**: [src/mcpo/main.py:672-678]()
- **Sub-app CORS**: [src/mcpo/main.py:139-145]()

For details, see [Header Forwarding & CORS](#4.3).

## OAuth 2.0 Integration

For `streamable-http` servers, MCPO supports full OAuth 2.0 flows, including dynamic client registration and token persistence.

### OAuth Components

MCPO provides specialized storage classes for tokens:
- **`InMemoryTokenStorage`**: [src/mcpo/utils/oauth.py:55-74]()
- **`FileTokenStorage`**: [src/mcpo/utils/oauth.py:76-123]()

It also includes a local `CallbackServer` to handle the redirect from the OAuth provider:
- **`CallbackServer`**: [src/mcpo/utils/oauth.py:174-210]()

The `OAuthClientProvider` is integrated during the server lifespan if an `oauth` configuration is detected for a specific server:
- **OAuth Integration**: [src/mcpo/main.py:517-536]()

For details, see [OAuth 2.0 Integration](#4.2).

## Security Configuration Matrix

| Feature | Implementation | Configuration |
|---------|----------------|---------------|
| **Auth Middleware** | `APIKeyMiddleware` | `--api-key` |
| **TLS/SSL** | `uvicorn.Config` | `--ssl-certfile`, `--ssl-keyfile` |
| **OAuth 2.0** | `OAuthClientProvider` | `oauth` section in `config.json` |
| **Token Storage** | `FileTokenStorage` | `storage_type: "file"` in config |
| **CORS** | `CORSMiddleware` | `--cors-allow-origins` |

**Sources:** [src/mcpo/utils/auth.py:39-42](), [src/mcpo/utils/oauth.py:76-78](), [src/mcpo/main.py:672-678]()

---

# Page: API Key Authentication

# API Key Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/__init__.py](src/mcpo/__init__.py)
- [src/mcpo/utils/auth.py](src/mcpo/utils/auth.py)

</details>



This document describes MCPO's API key authentication system, which provides Bearer token and Basic authentication to secure access to MCP tool endpoints. API key authentication is the primary security mechanism for controlling who can invoke tools through the MCPO gateway.

## Purpose and Scope

API key authentication in MCPO serves two primary functions:

1.  **Access Control**: Prevents unauthorized clients from invoking MCP tools.
2.  **Identity Verification**: Validates that requests come from trusted sources.

The system supports two authentication methods (Bearer token and Basic auth) and two enforcement strategies (normal and strict mode). All authentication logic is stateless and does not require session management or token persistence.

Sources: [src/mcpo/utils/auth.py:1-102](), [src/mcpo/__init__.py:25-34]()

## Authentication Methods

MCPO accepts credentials via two standard HTTP authentication schemes.

### Bearer Token Authentication

The Bearer token scheme uses the `Authorization` header with a `Bearer` prefix:

```http
Authorization: Bearer <api-key>
```

The token is compared directly against the configured API key. This is the recommended method for programmatic API access and LLM integrations.

Sources: [src/mcpo/utils/auth.py:67-72]()

### Basic Authentication

The Basic authentication scheme uses base64-encoded credentials in the format `username:password`:

```http
Authorization: Basic <base64(username:password)>
```

MCPO accepts **any username** but requires the password to match the configured API key. This provides compatibility with clients that only support Basic auth.

Sources: [src/mcpo/utils/auth.py:74-91]()

## Configuration

### CLI Flags

Authentication is configured via the `mcpo` CLI entry point:

| Flag | Description | Default |
|------|-------------|---------|
| `--api-key`, `-k` | The secret key required for authentication. | `None` |
| `--strict-auth` | Protects all endpoints including documentation. | `False` |

If no `--api-key` is provided, authentication is disabled and all endpoints are publicly accessible.

Sources: [src/mcpo/__init__.py:25-34]()

### Enforcement Strategies

| Mode | Tool Endpoints | Documentation Endpoints | Implementation |
|------|---------------|------------------------|----------------|
| **Normal** (default) | Protected | Public | FastAPI Dependency Injection |
| **Strict** (`--strict-auth`) | Protected | Protected | `APIKeyMiddleware` |

Sources: [src/mcpo/__init__.py:29-34](), [src/mcpo/utils/auth.py:39-42]()

## Authentication Flow and Logic

### Normal Mode (Dependency Injection)

In normal mode, authentication is enforced at the route level using FastAPI's `Depends` mechanism.

**Diagram: Normal Mode Authentication Flow**

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI_Router ["FastAPI Router"]
    participant verify_api_key ["verify_api_key (Dependency)"]
    participant Tool_Endpoint ["Tool Endpoint"]

    Client->>FastAPI_Router: "POST /tools/my_tool"
    FastAPI_Router->>verify_api_key: "Execute Depends(bearer_security)"
    
    alt "Valid API Key"
        verify_api_key->>Tool_Endpoint: "Authorized"
        Tool_Endpoint-->>Client: "200 OK + Tool Result"
    else "Invalid/Missing Key"
        verify_api_key-->>Client: "401/403 Error"
    end

    Client->>FastAPI_Router: "GET /docs"
    FastAPI_Router-->>Client: "200 OK (Public Access)"
```

Sources: [src/mcpo/utils/auth.py:19-36]()

### Strict Mode (Middleware)

In strict mode, the `APIKeyMiddleware` intercepts all requests before they reach the router.

**Diagram: Strict Mode Middleware Logic**

```mermaid
graph TD
    Start["Request Received"] --> IsOptions{"Is Method OPTIONS?"}
    IsOptions -- "Yes" --> Allow["call_next(request)"]
    IsOptions -- "No" --> HasAuth{"Has Authorization Header?"}
    
    HasAuth -- "No" --> Err401["401 Unauthorized"]
    HasAuth -- "Yes" --> Scheme{"Auth Scheme?"}
    
    Scheme -- "Bearer" --> CheckBearer["Token == api_key?"]
    Scheme -- "Basic" --> CheckBasic["Password == api_key?"]
    Scheme -- "Other" --> Err401_Unsupp["401 Unsupported Method"]
    
    CheckBearer -- "Match" --> Allow
    CheckBearer -- "No Match" --> Err403["403 Forbidden"]
    
    CheckBasic -- "Match" --> Allow
    CheckBasic -- "No Match" --> Err403
```

Sources: [src/mcpo/utils/auth.py:39-101]()

## Code Entity Relationships

The following diagram maps the natural language authentication concepts to the specific code entities in the `mcpo` codebase.

**Diagram: Authentication Code Mapping**

```mermaid
graph TB
    subgraph "CLI & Initialization"
        Init["mcpo/__init__.py"]
        API_Key_Arg["--api-key CLI Argument"]
    end
    
    subgraph "Authentication Logic [src/mcpo/utils/auth.py]"
        get_verify["get_verify_api_key(api_key)"]
        verify_func["verify_api_key(authorization)"]
        Middleware["class APIKeyMiddleware"]
        BearerSec["bearer_security: HTTPBearer"]
    end
    
    subgraph "Execution Context"
        MainRun["mcpo/main.py: run()"]
        SubApp["create_sub_app()"]
    end

    API_Key_Arg -->|"Passed to"| MainRun
    MainRun -->|"Calls"| get_verify
    get_verify -->|"Generates"| verify_func
    verify_func -->|"Uses"| BearerSec
    
    MainRun -->|"If strict_auth"| Middleware
    Middleware -->|"Uses"| BearerSec
    
    verify_func -->|"Injected into"| SubApp
```

Sources: [src/mcpo/__init__.py:136-156](), [src/mcpo/utils/auth.py:16-46]()

## Technical Implementation Details

### Verification Function
The `get_verify_api_key` function returns a closure that FastAPI uses as a dependency. It utilizes `HTTPBearer(auto_error=False)` to prevent the framework from automatically throwing errors, allowing MCPO to provide custom error messages and headers.

Sources: [src/mcpo/utils/auth.py:16-36]()

### Middleware Dispatch
The `APIKeyMiddleware.dispatch` method handles the manual parsing of headers:
1.  **Bearer**: Extracts the token by stripping the first 7 characters (`Bearer `). [src/mcpo/utils/auth.py:67-68]()
2.  **Basic**: Strips the first 6 characters (`Basic `), decodes the remaining string from Base64, and splits the result at the first colon (`:`) to isolate the password. [src/mcpo/utils/auth.py:74-80]()

### Error Handling
The system returns specific JSON responses for various failure states:
*   **401 Unauthorized**: Returned when the header is missing, the scheme is unsupported, or Basic auth format is invalid. Includes `WWW-Authenticate: Bearer, Basic` header. [src/mcpo/utils/auth.py:60-64](), [src/mcpo/utils/auth.py:87-97]()
*   **403 Forbidden**: Returned when the API key or Basic password does not match the configured secret. [src/mcpo/utils/auth.py:69-72](), [src/mcpo/utils/auth.py:82-85]()
*   **500 Internal Server Error**: Returned if an unexpected exception occurs during parsing. [src/mcpo/utils/auth.py:100-101]()

Sources: [src/mcpo/utils/auth.py:57-101]()

---

# Page: OAuth 2.0 Integration

# OAuth 2.0 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OAUTH_GUIDE.md](OAUTH_GUIDE.md)
- [src/mcpo/utils/oauth.py](src/mcpo/utils/oauth.py)
- [src/mcpo/utils/oauth_callback.html](src/mcpo/utils/oauth_callback.html)

</details>



This document describes MCPO's OAuth 2.0 client implementation for authenticating with streamable-http MCP servers. OAuth 2.0 support enables MCPO to connect to MCP servers that require user authorization through standard OAuth flows.

**Scope**: This page covers OAuth client configuration, token storage mechanisms, authorization flows, and integration with the streamable-http transport. For API key-based authentication of clients connecting to MCPO itself, see [API Key Authentication](#4.1). For general security configuration including CORS and TLS, see [Header Forwarding & CORS](#4.3).

**Compatibility**: OAuth 2.0 authentication is only supported for `streamable-http` server types. The `stdio` and `sse` server types do not support OAuth.

---

## Overview

MCPO implements OAuth 2.0 Authorization Code flow with PKCE (Proof Key for Code Exchange) and automatic token refresh. The implementation prioritizes **dynamic client registration** for maximum compatibility, allowing MCPO to automatically register itself with OAuth providers that support this feature.

### Key Components

```mermaid
graph TB
    subgraph "OAuth Configuration"
        ConfigJSON["config.json<br/>oauth section"]
        OAuthConfig["oauth_config dict<br/>server_url, storage_type, etc"]
    end
    
    subgraph "OAuth Provider Creation"
        CreateProvider["create_oauth_provider()<br/>[src/mcpo/utils/oauth.py:216-294]"]
        ClientMetadata["OAuthClientMetadata<br/>client_name, redirect_uris"]
        TokenStore["TokenStorage interface<br/>get_tokens(), set_tokens()"]
    end
    
    subgraph "Storage Implementations"
        InMemory["InMemoryTokenStorage<br/>[src/mcpo/utils/oauth.py:55-74]"]
        FileStorage["FileTokenStorage<br/>[src/mcpo/utils/oauth.py:76-123]<br/>~/.mcpo/tokens/"]
    end
    
    subgraph "Authorization Flow"
        CallbackSrv["CallbackServer<br/>[src/mcpo/utils/oauth.py:174-214]<br/>localhost:3030"]
        CallbackHandler["CallbackHandler<br/>[src/mcpo/utils/oauth.py:125-172]<br/>HTTP request handler"]
        HTMLTemplate["oauth_callback.html<br/>Success/error pages"]
    end
    
    subgraph "MCP SDK Integration"
        OAuthProvider["OAuthClientProvider<br/>mcp.client.auth"]
        StreamHTTP["streamablehttp_client<br/>Uses OAuth tokens"]
    end
    
    ConfigJSON --> OAuthConfig
    OAuthConfig --> CreateProvider
    CreateProvider --> ClientMetadata
    CreateProvider --> TokenStore
    CreateProvider --> OAuthProvider
    
    TokenStore -.->|storage_type=memory| InMemory
    TokenStore -.->|storage_type=file| FileStorage
    
    CreateProvider --> CallbackSrv
    CallbackSrv --> CallbackHandler
    CallbackHandler --> HTMLTemplate
    
    OAuthProvider --> StreamHTTP
    
    style CreateProvider fill:#f9f9f9
    style CallbackSrv fill:#f9f9f9
    style FileStorage fill:#f9f9f9
```

**Sources**: [src/mcpo/utils/oauth.py:1-294](), [OAUTH_GUIDE.md:7-11]()

---

## Configuration

### Dynamic Client Registration (Recommended)

Dynamic client registration allows MCPO to automatically register with OAuth servers without pre-configured client credentials. This is the recommended approach and requires minimal configuration:

```json
{
  "mcpServers": {
    "oauth-server": {
      "type": "streamable-http",
      "url": "http://localhost:8000/mcp",
      "oauth": {
        "server_url": "http://localhost:8000"
      }
    }
  }
}
```

With this configuration, MCPO will:
1. Discover OAuth endpoints from `/.well-known/oauth-authorization-server`
2. Perform dynamic client registration
3. Use server-provided scopes and configuration

**Sources**: [OAUTH_GUIDE.md:15-37]()

### Static Client Configuration

For OAuth servers that do not support dynamic registration, you can provide static client metadata:

```json
{
  "mcpServers": {
    "legacy-server": {
      "type": "streamable-http",
      "url": "http://api.example.com/mcp",
      "oauth": {
        "server_url": "http://api.example.com",
        "storage_type": "file",
        "callback_port": 3030,
        "client_metadata": {
          "client_name": "My MCPO Client",
          "redirect_uris": ["http://localhost:3030/callback"],
          "grant_types": ["authorization_code", "refresh_token"],
          "response_types": ["code"]
        }
      }
    }
  }
}
```

**Important**: Avoid hardcoding `scope`, `authorization_endpoint`, or `token_endpoint`. These should be discovered from server metadata.

**Sources**: [OAUTH_GUIDE.md:38-64]()

### Configuration Options Reference

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `server_url` | Yes | - | Base URL of the OAuth server |
| `storage_type` | No | `"file"` | Token storage: `"file"` or `"memory"` |
| `callback_port` | No | `3030` | Port for local callback server |
| `use_loopback` | No | `true` | Enable automatic browser authorization |
| `client_metadata` | No | Auto-generated | Static client registration metadata |

**Sources**: [OAUTH_GUIDE.md:66-90](), [src/mcpo/utils/oauth.py:223-248]()

---

## Token Storage

MCPO provides two token storage implementations, both implementing the `TokenStorage` interface from the MCP SDK [src/mcpo/utils/oauth.py:14]().

### Token Storage Interface

```mermaid
classDiagram
    class TokenStorage {
        <<interface>>
        +get_tokens() OAuthToken
        +set_tokens(tokens: OAuthToken) None
        +get_client_info() OAuthClientInformationFull
        +set_client_info(info: OAuthClientInformationFull) None
    }
    
    class InMemoryTokenStorage {
        -server_name: str
        -tokens: Optional~OAuthToken~
        -client_info: Optional~OAuthClientInformationFull~
        +__init__(server_name: str)
        +get_tokens() OAuthToken
        +set_tokens(tokens: OAuthToken) None
        +get_client_info() OAuthClientInformationFull
        +set_client_info(info: OAuthClientInformationFull) None
    }
    
    class FileTokenStorage {
        -server_name: str
        -storage_dir: Path
        -token_file: Path
        -client_file: Path
        +__init__(server_name: str, storage_dir: str)
        +get_tokens() OAuthToken
        +set_tokens(tokens: OAuthToken) None
        +get_client_info() OAuthClientInformationFull
        +set_client_info(info: OAuthClientInformationFull) None
    }
    
    TokenStorage <|.. InMemoryTokenStorage
    TokenStorage <|.. FileTokenStorage
```

**Sources**: [src/mcpo/utils/oauth.py:55-123]()

### InMemoryTokenStorage

`InMemoryTokenStorage` stores tokens in-process for the duration of the MCPO session. Tokens are lost when MCPO restarts.

**Implementation**: [src/mcpo/utils/oauth.py:55-74]()

```python
class InMemoryTokenStorage(TokenStorage):
    def __init__(self, server_name: str):
        self.server_name = server_name
        self.tokens: Optional[OAuthToken] = None
        self.client_info: Optional[OAuthClientInformationFull] = None
```

**Use cases**:
- Development and testing
- Temporary sessions
- Environments where token persistence is undesired

**Sources**: [src/mcpo/utils/oauth.py:55-74](), [OAUTH_GUIDE.md:113-117]()

### FileTokenStorage

`FileTokenStorage` persists tokens to disk in the user's home directory, allowing tokens to survive MCPO restarts.

**Implementation**: [src/mcpo/utils/oauth.py:76-123]()

**Storage structure**:
```
~/.mcpo/tokens/
├── <hash>_tokens.json    # OAuth tokens
└── <hash>_client.json    # Client registration info
```

The hash is computed from the server name: `hashlib.md5(server_name.encode()).hexdigest()[:8]` [src/mcpo/utils/oauth.py:81]().

**File format** (`*_tokens.json`):
```json
{
  "access_token": "...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "...",
  "scope": "read write"
}
```

**Benefits**:
- Tokens persist across restarts [OAUTH_GUIDE.md:109]()
- Per-server isolation [OAUTH_GUIDE.md:110]()
- No re-authorization on restart [OAUTH_GUIDE.md:109]()

**Sources**: [src/mcpo/utils/oauth.py:76-123](), [OAUTH_GUIDE.md:108-112]()

---

## Authorization Flow

### Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant MCPO
    participant CallbackSrv as "CallbackServer<br/>localhost:3030"
    participant Browser
    participant OAuthSvr as "OAuth Server"
    participant MCPServer as "MCP Server"
    
    Note over MCPO: Startup with OAuth config
    MCPO->>MCPO: create_oauth_provider()
    MCPO->>MCPO: Check TokenStorage for existing tokens
    
    alt Tokens exist and valid
        MCPO->>MCPServer: Connect with access_token
    else No valid tokens
        MCPO->>CallbackSrv: start() on port 3030
        CallbackSrv-->>MCPO: Server ready
        
        MCPO->>OAuthSvr: Request authorization URL
        OAuthSvr-->>MCPO: Authorization URL with state
        
        MCPO->>Browser: webbrowser.open(auth_url)
        Browser->>OAuthSvr: GET authorization_endpoint
        OAuthSvr-->>User: Show authorization page
        User->>OAuthSvr: Grant permission
        
        OAuthSvr->>Browser: Redirect to callback with code
        Browser->>CallbackSrv: GET /callback?code=...&state=...
        CallbackSrv->>CallbackSrv: Extract code and state
        CallbackSrv-->>Browser: HTML success page
        
        CallbackSrv-->>MCPO: Return code and state
        MCPO->>CallbackSrv: stop()
        
        MCPO->>OAuthSvr: POST token_endpoint with code
        OAuthSvr-->>MCPO: access_token, refresh_token
        
        MCPO->>MCPO: TokenStorage.set_tokens()
        MCPO->>MCPServer: Connect with access_token
    end
    
    Note over MCPO,MCPServer: All MCP requests use OAuth token
```

**Sources**: [src/mcpo/utils/oauth.py:216-294](), [OAUTH_GUIDE.md:91-104]()

### Callback Server Implementation

The `CallbackServer` class implements a lightweight HTTP server for capturing OAuth callbacks [src/mcpo/utils/oauth.py:174-214]().

**Architecture**:

```mermaid
graph TB
    subgraph "CallbackServer Instance"
        ServerData["data dict<br/>authorization_code<br/>state<br/>error"]
        HTTPSrv["HTTPServer<br/>localhost:callback_port"]
        Thread["Background thread<br/>serve_forever()"]
    end
    
    subgraph "Request Handling"
        Handler["CallbackHandler<br/>BaseHTTPRequestHandler"]
        DoGET["do_GET()<br/>Parse query params"]
        Template["_load_callback_html()<br/>Render success/error"]
    end
    
    subgraph "Main Thread"
        WaitCode["wait_code(timeout=300)<br/>Poll for authorization_code"]
        Stop["stop()<br/>Shutdown server"]
    end
    
    HTTPSrv --> Handler
    Handler --> DoGET
    DoGET --> ServerData
    DoGET --> Template
    
    Thread -.->|daemon thread| HTTPSrv
    WaitCode -.->|polls| ServerData
    Stop --> HTTPSrv
    Stop --> Thread
    
    style CallbackHandler fill:#f9f9f9
    style ServerData fill:#f9f9f9
```

**Sources**: [src/mcpo/utils/oauth.py:174-214]()

**Key methods**:

| Method | Description |
|--------|-------------|
| `start()` | Spawns background thread running `HTTPServer.serve_forever()` [src/mcpo/utils/oauth.py:189-197]() |
| `wait_code(timeout)` | Polls `data["authorization_code"]` until received or timeout [src/mcpo/utils/oauth.py:202-210]() |
| `stop()` | Shuts down server and joins thread [src/mcpo/utils/oauth.py:212-214]() |
| `state()` | Returns the OAuth state parameter [src/mcpo/utils/oauth.py:199-200]() |

**Sources**: [src/mcpo/utils/oauth.py:189-214]()

### CallbackHandler Request Processing

The `CallbackHandler` processes OAuth callback requests and renders HTML responses [src/mcpo/utils/oauth.py:125-172]().

**Query parameter handling**:
- `?code=...&state=...` → Success flow, extract authorization code [src/mcpo/utils/oauth.py:133-148]()
- `?error=...&error_description=...` → Error flow, capture error details [src/mcpo/utils/oauth.py:149-163]()
- Other paths → 404 Not Found [src/mcpo/utils/oauth.py:166-168]()

**HTML Template Rendering**:

`_load_callback_html()` loads and renders the OAuth callback template [src/mcpo/utils/oauth.py:20-53]():

```
src/mcpo/utils/oauth_callback.html
```

Template variables:
- `{title}` - Page title [src/mcpo/utils/oauth_callback.html:6]()
- `{status_class}` - CSS class: "success" or "error" [src/mcpo/utils/oauth_callback.html:126]()
- `{icon}` - Visual indicator: "✓" or "✕" [src/mcpo/utils/oauth_callback.html:127]()
- `{heading}` - Page heading [src/mcpo/utils/oauth_callback.html:128]()
- `{message}` - Detailed message [src/mcpo/utils/oauth_callback.html:129]()
- `{action_text}` - Next steps for user [src/mcpo/utils/oauth_callback.html:130]()

**Sources**: [src/mcpo/utils/oauth.py:20-53](), [src/mcpo/utils/oauth.py:125-172](), [src/mcpo/utils/oauth_callback.html:1-133]()

---

## OAuth Provider Creation

The `create_oauth_provider()` function orchestrates OAuth setup and returns an `OAuthClientProvider` instance [src/mcpo/utils/oauth.py:216-294]().

### Function Signature

```python
async def create_oauth_provider(
    server_name: str,
    oauth_config: Dict[str, Any],
    storage_type: str = "file"
) -> OAuthClientProvider
```

**Parameters**:
- `server_name`: Unique identifier for the MCP server
- `oauth_config`: Dictionary from config.json `oauth` section
- `storage_type`: `"file"` or `"memory"` (default: `"file"`)

**Sources**: [src/mcpo/utils/oauth.py:216-221]()

### Configuration Processing

```mermaid
graph TB
    Input["oauth_config dict"]
    
    subgraph "Extract Configuration"
        ServerURL["server_url<br/>(required)"]
        CallbackPort["callback_port<br/>(default: 3030)"]
        UseLoopback["use_loopback<br/>(default: true)"]
        ClientMeta["client_metadata<br/>(optional)"]
    end
    
    subgraph "Build Client Metadata"
        SetDefaults["Set defaults:<br/>client_name<br/>redirect_uris<br/>grant_types<br/>response_types"]
        ValidateMeta["OAuthClientMetadata.model_validate()"]
    end
    
    subgraph "Create Components"
        Storage["Create TokenStorage<br/>InMemory or File"]
        Handlers["Create callback handlers<br/>redirect_handler<br/>callback_handler"]
    end
    
    Output["OAuthClientProvider instance"]
    
    Input --> ServerURL
    Input --> CallbackPort
    Input --> UseLoopback
    Input --> ClientMeta
    
    ClientMeta --> SetDefaults
    SetDefaults --> ValidateMeta
    
    ValidateMeta --> Output
    Storage --> Output
    Handlers --> Output
    
    style SetDefaults fill:#f9f9f9
    style ValidateMeta fill:#f9f9f9
```

**Sources**: [src/mcpo/utils/oauth.py:223-294]()

### Default Client Metadata

If `client_metadata` is not provided or incomplete, defaults are applied [src/mcpo/utils/oauth.py:228-241]():

```python
if not metadata_dict.get("client_name"):
    metadata_dict["client_name"] = f"MCPO Client for {server_name}"
if not metadata_dict.get("redirect_uris"):
    callback_port = oauth_config.get("callback_port", 3030)
    metadata_dict["redirect_uris"] = [f"http://localhost:{callback_port}/callback"]
if not metadata_dict.get("grant_types"):
    metadata_dict["grant_types"] = ["authorization_code", "refresh_token"]
if not metadata_dict.get("response_types"):
    metadata_dict["response_types"] = ["code"]
```

**Fields NOT set by default**:
- `scope` - Handled by dynamic registration [OAUTH_GUIDE.md:87]()
- `authorization_endpoint` - Discovered from server metadata [OAUTH_GUIDE.md:88]()
- `token_endpoint` - Discovered from server metadata [OAUTH_GUIDE.md:89]()

**Sources**: [src/mcpo/utils/oauth.py:228-241](), [OAUTH_GUIDE.md:86-90]()

---

## Authorization Handlers

MCPO supports two authorization flows: automatic browser-based (loopback) and manual copy/paste.

### Loopback Flow (use_loopback=true)

```python
if use_loopback:
    callback_server = CallbackServer(callback_port)
    
    async def redirect_handler(url: str) -> None:
        logger.info(f"Opening browser for OAuth: {url}")
        webbrowser.open(url)
        
    async def callback_handler() -> Tuple[str, Optional[str]]:
        callback_server.start()
        try:
            code = callback_server.wait_code()
            return code, callback_server.state()
        finally:
            callback_server.stop()
```

**Flow**:
1. `redirect_handler` opens the authorization URL in the default browser [src/mcpo/utils/oauth.py:264]()
2. `callback_handler` starts the local HTTP server [src/mcpo/utils/oauth.py:267]()
3. Browser redirects to `http://localhost:callback_port/callback`
4. `CallbackServer` captures the authorization code [src/mcpo/utils/oauth.py:269]()
5. Server shuts down and returns code + state [src/mcpo/utils/oauth.py:272]()

**Sources**: [src/mcpo/utils/oauth.py:259-273](), [OAUTH_GUIDE.md:120-126]()

### Manual Flow (use_loopback=false)

```python
else:
    async def redirect_handler(url: str) -> None:
        print(f"\n\nPlease visit this URL to authorize:\n{url}\n")
        
    async def callback_handler() -> Tuple[str, Optional[str]]:
        callback_url = input("Paste the callback URL here: ")
        q = parse_qs(urlparse(callback_url).query)
        code = q.get("code", [None])[0]
        state = q.get("state", [None])[0]
        if not code:
            raise ValueError("No authorization code found in callback URL")
        return code, state
```

**Flow**:
1. `redirect_handler` prints the authorization URL [src/mcpo/utils/oauth.py:276]()
2. User manually opens URL in a browser [OAUTH_GUIDE.md:130]()
3. After authorization, user copies the full callback URL [OAUTH_GUIDE.md:131]()
4. User pastes the URL into the terminal [src/mcpo/utils/oauth.py:279]()
5. `callback_handler` extracts code and state from URL [src/mcpo/utils/oauth.py:280-282]()

**Sources**: [src/mcpo/utils/oauth.py:274-286](), [OAUTH_GUIDE.md:127-133]()

---

## Security Considerations

### Token Storage Security

**File-based tokens** ([src/mcpo/utils/oauth.py:76-123]()):
- Stored in plaintext in `~/.mcpo/tokens/` [OAUTH_GUIDE.md:143]()
- Readable only by the user running MCPO (standard OS file permissions)
- **Production recommendation**: Consider implementing encrypted storage [OAUTH_GUIDE.md:143]()

### Redirect URI Security

**Development**:
- Use `http://localhost:PORT/callback` for local development [OAUTH_GUIDE.md:144]()
- Localhost is exempt from HTTPS requirements in many OAuth implementations.

**Production**:
- Always use HTTPS redirect URIs [OAUTH_GUIDE.md:144]()
- Register exact redirect URIs with OAuth provider.

**Sources**: [OAUTH_GUIDE.md:141-147]()

### Scope Minimization

- Request only necessary OAuth scopes [OAUTH_GUIDE.md:145]()
- Scopes are automatically provided during dynamic registration [OAUTH_GUIDE.md:87]()
- Avoid hardcoding broad scopes in static configurations [OAUTH_GUIDE.md:63]()

**Sources**: [OAUTH_GUIDE.md:63](), [OAUTH_GUIDE.md:145]()

### Token Lifecycle

- **Access tokens**: Short-lived, automatically refreshed [OAUTH_GUIDE.md:103]()
- **Refresh tokens**: Longer-lived, used to obtain new access tokens [OAUTH_GUIDE.md:82]()
- **Expired tokens**: Not automatically deleted; remain in storage [OAUTH_GUIDE.md:146]()
- **Revocation**: Manual deletion of token files or clearing memory storage.

**Sources**: [OAUTH_GUIDE.md:146]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "OAuth server_url required" | Missing `server_url` in config | Add `"server_url": "http://..."` to `oauth` section [OAUTH_GUIDE.md:150-151]() |
| Browser doesn't open | `use_loopback=false` or no default browser | Set `use_loopback: true` and ensure browser is configured [OAUTH_GUIDE.md:153-154]() |
| "No authorization code found" | Incomplete callback URL pasted | Copy entire URL including `?code=...` parameters [OAUTH_GUIDE.md:156-157]() |
| Port already in use | `callback_port` conflict | Change `callback_port` to available port [OAUTH_GUIDE.md:159-160]() |
| Tokens not persisting | Using memory storage | Set `"storage_type": "file"` [OAUTH_GUIDE.md:162-163]() |

**Sources**: [OAUTH_GUIDE.md:148-163]()

---

## Implementation Details

### MCP SDK Integration

MCPO's OAuth implementation leverages the Python MCP SDK's built-in `OAuthClientProvider` which handles [OAUTH_GUIDE.md:198-200]():

- PKCE (Proof Key for Code Exchange) when required.
- Token refresh logic.
- Dynamic client registration.

**Sources**: [OAUTH_GUIDE.md:196-203]()

### Per-Server Token Isolation

Each MCP server configured with OAuth maintains isolated authentication [src/mcpo/utils/oauth.py:77-87]():

- Separate token storage files using server name hash [src/mcpo/utils/oauth.py:81]().
- Independent authorization sessions.
- No token sharing between servers.

**File naming**: `hashlib.md5(server_name.encode()).hexdigest()[:8]_tokens.json` [src/mcpo/utils/oauth.py:81-86]().

**Sources**: [src/mcpo/utils/oauth.py:80-87](), [OAUTH_GUIDE.md:110]()

---

# Page: Header Forwarding & CORS

# Header Forwarding & CORS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/__init__.py](src/mcpo/__init__.py)
- [src/mcpo/utils/headers.py](src/mcpo/utils/headers.py)

</details>



This page documents MCPO's Cross-Origin Resource Sharing (CORS) policies, client header forwarding mechanisms, and TLS/SSL configuration. These features control how MCPO handles incoming HTTP requests, filters and forwards headers to backend MCP servers, and secures communication channels.

For API key and OAuth authentication mechanisms, see [API Key Authentication](#4.1) and [OAuth 2.0 Integration](#4.2).

---

## CORS Configuration

CORS (Cross-Origin Resource Sharing) controls which external domains can access MCPO's HTTP endpoints. This is essential when MCPO is accessed from web browsers or frontend applications hosted on different domains.

### Configuration Options

CORS can be configured via the `--cors-allow-origins` CLI flag [src/mcpo/__init__.py:21-24]():

```bash
# Allow all origins (default, permissive)
mcpo --cors-allow-origins "*" -- <server_command>

# Allow specific origins
mcpo --cors-allow-origins "https://app.example.com,https://dashboard.example.com" -- <server_command>

# Allow single origin
mcpo --cors-allow-origins "http://localhost:3000" -- <server_command>
```

### Middleware Implementation

CORS middleware is applied at two levels in MCPO:

1.  **Main Application Level**: Applied to the root FastAPI app in `run()` [src/mcpo/main.py:672-678]().
2.  **Sub-Application Level**: Applied to each mounted MCP server sub-app within `create_sub_app()` [src/mcpo/main.py:138-145]().

Both levels use FastAPI's `CORSMiddleware` with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `allow_origins` | CLI value or `["*"]` | Permitted origin domains |
| `allow_credentials` | `True` | Allow cookies/auth headers |
| `allow_methods` | `["*"]` | All HTTP methods permitted |
| `allow_headers` | `["*"]` | All request headers permitted |

**Sources**: [src/mcpo/__init__.py:21-24](), [src/mcpo/main.py:138-145](), [src/mcpo/main.py:672-678]()

---

## Client Header Forwarding

Client header forwarding enables MCPO to propagate HTTP headers from incoming client requests to backend MCP servers. This feature supports distributed tracing, correlation IDs, authentication tokens, and other contextual metadata that backend servers may need.

### Use Cases

-   **Distributed Tracing**: Forward `X-Trace-Id`, `X-Request-Id` headers for observability.
-   **Authentication Context**: Pass user identity headers to backend services.
-   **Custom Metadata**: Propagate application-specific headers (e.g., `X-Tenant-Id`, `X-Region`).
-   **Debugging**: Enable header logging to troubleshoot integration issues.

### Configuration Structure

Header forwarding is configured per MCP server in `config.json`:

```json
{
  "mcpServers": {
    "my_server": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-memory"],
      "client_header_forwarding": {
        "enabled": true,
        "whitelist": ["X-Trace-*", "X-Request-Id"],
        "blacklist": ["Authorization", "Cookie"],
        "debug_headers": false
      }
    }
  }
}
```

### Configuration Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `enabled` | `boolean` | Yes | `false` | Enable/disable header forwarding for this server [src/mcpo/utils/headers.py:14-16]() |
| `whitelist` | `array[string]` | No | `[]` | Patterns of headers to include (empty = include all) [src/mcpo/utils/headers.py:21-25]() |
| `blacklist` | `array[string]` | No | `[]` | Patterns of headers to exclude (takes precedence) [src/mcpo/utils/headers.py:22-28]() |
| `debug_headers` | `boolean` | No | `false` | Log header filtering decisions at DEBUG level [src/mcpo/utils/headers.py:30-32]() |

### Pattern Matching

Header patterns support wildcard matching with `*`. The matching logic is implemented in `match_header_pattern()` [src/mcpo/utils/headers.py:35-47]():

-   **Exact Match**: `"X-Request-Id"` matches only that header.
-   **Prefix Wildcard**: `"X-Trace-*"` matches `X-Trace-Id`, `X-Trace-Parent`, etc. [src/mcpo/utils/headers.py:40-43]().
-   **Match All**: `"*"` matches all headers [src/mcpo/utils/headers.py:38-39]().

**Sources**: [src/mcpo/utils/headers.py:9-47]()

### Header Filtering Logic

Headers are filtered through a two-stage process defined in `filter_headers()` [src/mcpo/utils/headers.py:50-74]():

```mermaid
graph TB
    Start["Incoming Request"] --> ExtractHeaders["Extract request.headers<br/>(FastAPI Request object)"]
    ExtractHeaders --> CheckEnabled{"client_header_forwarding<br/>enabled?"}
    
    CheckEnabled -->|"false"| ReturnEmpty["Return empty dict"]
    CheckEnabled -->|"true"| IterateHeaders["Iterate headers"]
    
    IterateHeaders --> CheckBlacklist{"Header in<br/>blacklist?"}
    CheckBlacklist -->|"yes"| SkipHeader["Skip header<br/>(debug log if enabled)"]
    CheckBlacklist -->|"no"| CheckWhitelist{"Whitelist<br/>defined?"}
    
    CheckWhitelist -->|"yes"| MatchWhitelist{"Header matches<br/>whitelist pattern?"}
    CheckWhitelist -->|"no"| AddHeader["Add to filtered_headers"]
    
    MatchWhitelist -->|"yes"| AddHeader
    MatchWhitelist -->|"no"| SkipHeader
    
    AddHeader --> MoreHeaders{"More<br/>headers?"}
    SkipHeader --> MoreHeaders
    
    MoreHeaders -->|"yes"| CheckBlacklist
    MoreHeaders -->|"no"| ReturnFiltered["Return filtered_headers dict"]
    
    ReturnEmpty --> End["Pass to MCP server"]
    ReturnFiltered --> End
```

**Filtering Algorithm**:
1.  If forwarding disabled → return empty dict [src/mcpo/utils/headers.py:82-83]().
2.  For each header [src/mcpo/utils/headers.py:59]():
    -   **Blacklist Check**: If header matches blacklist pattern → skip [src/mcpo/utils/headers.py:61-64]().
    -   **Whitelist Check**: 
        -   If no whitelist defined → include header [src/mcpo/utils/headers.py:67-68]().
        -   If whitelist defined and header matches → include header [src/mcpo/utils/headers.py:67-70]().
        -   Otherwise → skip [src/mcpo/utils/headers.py:71-72]().
3.  Return filtered headers dict [src/mcpo/utils/headers.py:74]().

**Sources**: [src/mcpo/utils/headers.py:50-99]()

---

## Header Forwarding Data Flow

The following diagram bridges the Natural Language space of "Forwarding" to the Code Entity space of `mcpo/utils/headers.py` and `mcpo/main.py`.

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant FastAPI as "FastAPI Endpoint<br/>(tool handler)"
    participant Process as "process_headers_for_server()<br/>headers.py:77-100"
    participant Filter as "filter_headers()<br/>headers.py:50-75"
    participant Match as "match_header_pattern()<br/>headers.py:35-48"
    participant Session as "ClientSession"
    participant MCP as "MCP Server"
    
    Client->>FastAPI: "POST /server/tool<br/>Headers: X-Trace-Id, Authorization, ..."
    
    FastAPI->>FastAPI: "Get client_header_forwarding<br/>from app.state"
    
    FastAPI->>Process: "process_headers_for_server(request, config)"
    
    Process->>Process: "Check config.enabled"
    
    alt "enabled = false"
        Process-->>FastAPI: "return {}"
    else "enabled = true"
        Process->>Process: "dict(request.headers)"
        Process->>Filter: "filter_headers(headers, whitelist, blacklist, debug)"
        
        loop "For each header"
            Filter->>Match: "match_header_pattern(header, blacklist)"
            Match-->>Filter: "boolean result"
            
            alt "In blacklist"
                Filter->>Filter: "Skip header (log if debug)"
            else "Not in blacklist"
                Filter->>Match: "match_header_pattern(header, whitelist)"
                Match-->>Filter: "boolean result"
                
                alt "Matches whitelist or no whitelist"
                    Filter->>Filter: "Add to filtered_headers (log if debug)"
                else "No match"
                    Filter->>Filter: "Skip header (log if debug)"
                end
            end
        end
        
        Filter-->>Process: "filtered_headers dict"
        Process-->>FastAPI: "filtered_headers dict"
    end
    
    FastAPI->>Session: "call_tool(name, args, _meta={<br/>  'headers': filtered_headers<br/>})"
    Session->>MCP: "JSON-RPC request with headers"
    MCP-->>Session: "CallToolResult"
    Session-->>FastAPI: "result"
    FastAPI-->>Client: "HTTP Response"
```

**Key Code Entities**:
-   `process_headers_for_server()`: Main entry point for per-request header processing [src/mcpo/utils/headers.py:77-100]().
-   `filter_headers()`: Core filtering logic using whitelist/blacklist [src/mcpo/utils/headers.py:50-75]().
-   `match_header_pattern()`: Pattern matching engine supporting wildcards [src/mcpo/utils/headers.py:35-48]().
-   `client_header_forwarding`: State variable stored in `sub_app.state` [src/mcpo/main.py:184-187]().

**Sources**: [src/mcpo/utils/headers.py:35-100](), [src/mcpo/main.py:184-187](), [src/mcpo/main.py:397-408]()

---

## Configuration Validation

MCPO validates header forwarding configuration during startup via `validate_client_header_forwarding_config()` [src/mcpo/utils/headers.py:9-33]().

```mermaid
graph TB
    LoadConfig["load_config(config_path)<br/>main.py:89-119"] --> IterateServers["Iterate mcpServers"]
    
    IterateServers --> GetHeaderConfig["server_cfg.get('client_header_forwarding')"]
    
    GetHeaderConfig --> HasConfig{"Header config<br/>present?"}
    
    HasConfig -->|"no"| NextServer["Next server"]
    HasConfig -->|"yes"| Validate["validate_client_header_forwarding_config()<br/>headers.py:9-33"]
    
    Validate --> CheckDict{"Is dict?"}
    CheckDict -->|"no"| RaiseError1["ValueError:<br/>'must be a dictionary'"]
    CheckDict -->|"yes"| CheckEnabled{"enabled<br/>is bool?"}
    
    CheckEnabled -->|"no"| RaiseError2["ValueError:<br/>'enabled must be boolean'"]
    CheckEnabled -->|"yes"| IsEnabled{"enabled<br/>= true?"}
    
    IsEnabled -->|"no"| Valid["Valid - skip further checks"]
    IsEnabled -->|"yes"| CheckWhitelistType{"whitelist<br/>is list?"}
    
    CheckWhitelistType -->|"no"| RaiseError3["ValueError:<br/>'whitelist must be list'"]
    CheckWhitelistType -->|"yes"| CheckBlacklistType{"blacklist<br/>is list?"}
    
    CheckBlacklistType -->|"no"| RaiseError4["ValueError:<br/>'blacklist must be list'"]
    CheckBlacklistType -->|"yes"| CheckDebugType{"debug_headers<br/>is bool?"}
    
    CheckDebugType -->|"no"| RaiseError5["ValueError:<br/>'debug_headers must be boolean'"]
    CheckDebugType -->|"yes"| Valid
    
    Valid --> NextServer
    NextServer --> MoreServers{"More<br/>servers?"}
    MoreServers -->|"yes"| GetHeaderConfig
    MoreServers -->|"no"| ConfigValid["Config valid - proceed"]
    
    RaiseError1 --> Abort["Abort startup"]
    RaiseError2 --> Abort
    RaiseError3 --> Abort
    RaiseError4 --> Abort
    RaiseError5 --> Abort
```

**Validation Rules**:
1.  Configuration must be a dictionary [src/mcpo/utils/headers.py:11-12]().
2.  `enabled` field must be boolean [src/mcpo/utils/headers.py:15-16]().
3.  If enabled, `whitelist` must be a list (if present) [src/mcpo/utils/headers.py:24-25]().
4.  If enabled, `blacklist` must be a list (if present) [src/mcpo/utils/headers.py:27-28]().
5.  `debug_headers` must be boolean (if present) [src/mcpo/utils/headers.py:31-32]().

**Sources**: [src/mcpo/utils/headers.py:9-33](), [src/mcpo/main.py:104-107]()

---

## TLS/SSL Configuration

MCPO supports HTTPS through TLS/SSL certificate configuration, enabling encrypted communication between clients and the gateway.

### Configuration Options

SSL is configured via CLI flags in `mcpo/__init__.py`:
-   `--ssl-certfile` (`-t`): Path to SSL certificate [src/mcpo/__init__.py:57-59]().
-   `--ssl-keyfile` (`-K`): Path to SSL private key [src/mcpo/__init__.py:60-62]().

### Implementation

SSL configuration is passed through multiple layers:

1.  **Main App Configuration**: Certificate/key paths are passed to the `run()` function [src/mcpo/__init__.py:149-150]() and stored in the FastAPI app initialization [src/mcpo/main.py:658-666]().
2.  **Uvicorn Configuration**: The paths are passed to the `uvicorn.Config` object [src/mcpo/main.py:760-767]().
3.  **Logging**: Certificate paths are logged at startup for confirmation [src/mcpo/main.py:648-651]().

**Sources**: [src/mcpo/__init__.py:57-62](), [src/mcpo/main.py:648-666](), [src/mcpo/main.py:760-767]()

---

## Integration with Request Pipeline

Header forwarding integrates into MCPO's request processing at the tool handler level within `create_dynamic_endpoints()` [src/mcpo/main.py:344-417]().

**Configuration Flow**:
1.  During startup, `create_dynamic_endpoints()` retrieves the `client_header_forwarding` configuration from the sub-app's `app.state` [src/mcpo/main.py:397-400]().
2.  This configuration is passed to `get_tool_handler()`, which returns the endpoint handler function [src/mcpo/main.py:402-408]().

**Runtime Flow**:
1.  A client request arrives at a tool endpoint.
2.  The tool handler calls `process_headers_for_server()` using the `request` object and the stored `config` [src/mcpo/utils/headers.py:77-100]().
3.  Filtered headers are passed to the MCP session's `call_tool()` method within the `_meta` dictionary [src/mcpo/main.py:397-408]().

**Sources**: [src/mcpo/main.py:344-417](), [src/mcpo/utils/headers.py:77-100]()

---

## Configuration Storage

Header forwarding configuration follows MCPO's sub-application isolation pattern.

**Key Storage Points**:
-   **Config File**: Per-server configuration in `mcpServers.[server_name].client_header_forwarding`.
-   **Sub-App State**: Stored in `sub_app.state.client_header_forwarding` during `create_sub_app()` [src/mcpo/main.py:184-187]().
-   **Handler Closure**: The config is captured in the tool handler function scope during endpoint generation in the sub-app lifespan [src/mcpo/main.py:397-408]().

**Sources**: [src/mcpo/main.py:121-193](), [src/mcpo/main.py:344-417]()

---

## Security Considerations

### Header Blacklisting

Always blacklist sensitive headers that should not be forwarded to prevent credential leakage [src/mcpo/utils/headers.py:61-64]():

```json
{
  "blacklist": [
    "Authorization",
    "Cookie",
    "X-API-Key",
    "X-CSRF-Token",
    "Proxy-Authorization"
  ]
}
```

### Whitelist Best Practices

Use explicit whitelists for production environments to ensure only intended metadata is propagated [src/mcpo/utils/headers.py:67-73]():

```json
{
  "whitelist": [
    "X-Request-Id",
    "X-Correlation-Id",
    "X-Trace-*",
    "X-User-Id"
  ]
}
```

**Sources**: [src/mcpo/utils/headers.py:50-75]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [Dockerfile](Dockerfile)

</details>



This page covers the various methods and environments for deploying MCPO, including local development setups, containerized deployments, and production configurations. For information about Docker containerization specifics, see [Docker Deployment](#5.1). For details about the automated build and publishing system, see [CI/CD & Release Process](#5.2).

## Deployment Methods Overview

MCPO supports multiple deployment approaches to accommodate different use cases, from local development to production environments. The system is designed to be deployment-agnostic while providing standardized packaging and distribution mechanisms.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevLocal["Local Development<br/>uv run mcpo"]
        DevConfig["config.json<br/>Hot-reload enabled"]
    end
    
    subgraph "Package Distribution"
        PyPI["PyPI Package<br/>pip install mcpo"]
        UVX["UV Global Tools<br/>uvx mcpo"]
        SourceInstall["Source Installation<br/>uv pip install ."]
    end
    
    subgraph "Container Registry"
        GHCR["ghcr.io/open-webui/mcpo<br/>Multi-arch images"]
        DockerTags["Tags: main, dev, vX.Y.Z<br/>Platforms: linux/amd64, linux/arm64"]
    end
    
    subgraph "Runtime Environments"
        LocalDev["Local Runtime<br/>uvicorn server on port 8000"]
        DockerRun["Docker Container<br/>ENTRYPOINT mcpo"]
        ProdDeploy["Production Deployment<br/>SSL, Auth, CORS configured"]
    end
    
    DevLocal --> DevConfig
    
    PyPI --> LocalDev
    UVX --> LocalDev
    SourceInstall --> DevLocal
    
    GHCR --> DockerRun
    DockerTags --> DockerRun
    
    LocalDev --> ProdDeploy
    DockerRun --> ProdDeploy
```

Sources: [Dockerfile:1-42](), [README.md:28-94]()

## Local Development Deployment

For local development and testing, MCPO provides several installation methods that integrate with modern Python tooling.

### UV-based Installation

The recommended approach uses `uv` for fast, isolated package management:

```bash
# Global installation via uvx
uvx mcpo --port 8000 --api-key "top-secret" -- your_mcp_server_command

# Development installation from source
git clone https://github.com/open-webui/mcpo.git
cd mcpo
uv pip install .
uv run mcpo --port 8000 -- your_mcp_server_command
```

### Traditional pip Installation

For environments without UV, standard pip installation is supported:

```bash
pip install mcpo
mcpo --port 8000 --api-key "top-secret" -- your_mcp_server_command
```

### Configuration-based Deployment

Multi-server deployments use configuration files with optional hot-reload capabilities:

```bash
# Static configuration
mcpo --config /path/to/config.json

# Hot-reload enabled (development)
mcpo --config /path/to/config.json --hot-reload
```

Sources: [README.md:28-94](), [README.md:135-171]()

## Container Deployment

MCPO provides pre-built Docker images with multi-architecture support through automated CI/CD pipelines.

### Container Runtime Architecture

```mermaid
graph TB
    subgraph "Base Image Layer"
        BaseImage["python:3.12-slim-bookworm"]
        SystemDeps["System Dependencies<br/>git, curl, ca-certificates"]
        NodeJS["Node.js 22.x<br/>npm package manager"]
    end
    
    subgraph "UV Installation Layer"
        UVBinary["UV Binary<br/>--from=ghcr.io/astral-sh/uv:latest"]
        VirtualEnv["Virtual Environment<br/>VIRTUAL_ENV=/app/.venv"]
        MCPOInstall["MCPO Installation<br/>uv pip install ."]
    end
    
    subgraph "Runtime Configuration"
        Entrypoint["ENTRYPOINT ['mcpo']"]
        DefaultCmd["CMD ['--help']"]
        ExposedPort["EXPOSE 8000"]
        WorkingDir["WORKDIR /app"]
    end
    
    subgraph "Registry Distribution"
        GHCRMain["ghcr.io/open-webui/mcpo:main"]
        GHCRTags["Tags: dev, vX.Y.Z, git-SHA"]
        MultiArch["linux/amd64, linux/arm64"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> NodeJS
    NodeJS --> UVBinary
    
    UVBinary --> VirtualEnv
    VirtualEnv --> MCPOInstall
    
    MCPOInstall --> Entrypoint
    Entrypoint --> DefaultCmd
    DefaultCmd --> ExposedPort
    ExposedPort --> WorkingDir
    
    WorkingDir --> GHCRMain
    GHCRMain --> GHCRTags
    GHCRTags --> MultiArch
```

Sources: [Dockerfile:1-42]()

### Container Usage

Pull and run pre-built images directly from the GitHub Container Registry:

```bash
# Latest main branch
docker run -p 8000:8000 ghcr.io/open-webui/mcpo:main --api-key "top-secret" -- your_mcp_server_command
```

The container includes both Python and Node.js runtimes to support diverse MCP server implementations, with `uv` providing efficient package management. For details, see [Docker Deployment](#5.1).

Sources: [Dockerfile:6-18](), [Dockerfile:38-42]()

## CI/CD & Release Process

MCPO's deployment pipeline automates building, testing, and publishing across multiple architectures and environments.

### Automated Build Pipeline

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main branch"]
        PushDev["Push to dev branch"] 
        TagPush["Tag push (v*)"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        AMD64["linux/amd64<br/>ubuntu-latest"]
        ARM64["linux/arm64<br/>ubuntu-24.04-arm"]
    end
    
    subgraph "Image Operations"
        BuildPush["docker/build-push-action@v5"]
        DigestExport["Export build digests<br/>/tmp/digests"]
    end
    
    subgraph "Manifest Creation"
        MergeImages["merge-main-images job"]
        CreateManifest["docker buildx imagetools create"]
        PushRegistry["Push to ghcr.io"]
    end
    
    subgraph "Release Process"
        PyProject["pyproject.toml version check"]
        GitHubRelease["Create GitHub release"]
        Changelog["Extract CHANGELOG.md notes"]
    end
    
    PushMain --> AMD64
    PushDev --> ARM64
    TagPush --> AMD64
    ManualTrigger --> ARM64
    
    AMD64 --> BuildPush
    ARM64 --> BuildPush
    
    BuildPush --> DigestExport
    DigestExport --> MergeImages
    
    MergeImages --> CreateManifest
    CreateManifest --> PushRegistry
    
    PushMain --> PyProject
    PyProject --> Changelog
    Changelog --> GitHubRelease
```

Sources: [.github/workflows/docker-build.yaml:1-166](), [.github/workflows/build-release.yml:1-63]()

### Release Automation

The release workflow is triggered on pushes to the `main` branch [.github/workflows/build-release.yml:3-6](). It performs the following steps:
1.  **Version Detection**: Extracts the version number from `pyproject.toml` [.github/workflows/build-release.yml:23-28]().
2.  **Changelog Extraction**: Parses the latest entry from `CHANGELOG.md` to use as release notes [.github/workflows/build-release.yml:30-37]().
3.  **Release Creation**: Uses the GitHub API to create a new release with the detected version tag [.github/workflows/build-release.yml:39-52]().
4.  **Artifact Upload**: Packages the repository content and uploads it to the release [.github/workflows/build-release.yml:54-63]().

For details, see [CI/CD & Release Process](#5.2).

Sources: [.github/workflows/build-release.yml:1-63]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers deploying MCPO using Docker containers, including image usage, common deployment patterns, multi-architecture support, and custom image building. For detailed CI/CD pipeline information, see page 5.2.

## Pre-Built Docker Images

MCPO provides official Docker images published to GitHub Container Registry (GHCR) with support for multiple architectures.

### Available Images and Tags

**Image Location**: `ghcr.io/open-webui/mcpo`

**Tagging Strategy**

| Tag Pattern | Description | Use Case |
|------------|-------------|----------|
| `latest` | Latest stable release from main branch | Production deployments |
| `main` | Current main branch build | Testing stable features |
| `dev` | Development branch build | Testing experimental features |
| `v1.2.3` | Specific version tag | Pinned production deployments |
| `git-<sha>` | Specific commit build | Debugging and reproduction |

**Supported Architectures**

- `linux/amd64` - x86-64 processors (Intel, AMD)
- `linux/arm64` - ARM64 processors (Apple Silicon, AWS Graviton, Raspberry Pi 4+)

Docker automatically pulls the correct architecture image based on your system.

Sources: [.github/workflows/docker-build.yaml:64-72](), [.github/workflows/docker-build.yaml:148-155]()

### Image Contents and Runtime Requirements

**Docker Image Composition**
```mermaid
flowchart LR
    subgraph "Base Image: python:3.12-slim-bookworm"
        Python["Python 3.12 Runtime"]
        UV["UV Package Manager"]
        NodeJS["Node.js 22.x + npm"]
        Git["git, curl, ca-certificates"]
    end
    
    subgraph "MCPO Application"
        VirtualEnv["/app/.venv"]
        MCPOInstalled["mcpo CLI installed"]
        WorkDir["/app working directory"]
    end
    
    subgraph "Exposed Ports"
        Port8000["Port 8000 (default)"]
    end
    
    Python --> VirtualEnv
    UV --> MCPOInstalled
    NodeJS --> MCPOInstalled
    Git --> MCPOInstalled
    VirtualEnv --> MCPOInstalled
    MCPOInstalled --> Port8000
```

The MCPO Docker image includes both Python and Node.js runtimes to support MCP servers written in either language. The `uv` package manager provides fast dependency resolution and installation.

Sources: [Dockerfile:1-30]()

## Basic Docker Usage

### Pulling the Image

```bash
# Pull latest stable release
docker pull ghcr.io/open-webui/mcpo:latest

# Pull specific version
docker pull ghcr.io/open-webui/mcpo:v1.0.0

# Pull development version
docker pull ghcr.io/open-webui/mcpo:dev
```

### Running a Simple Container

**Single MCP Server (stdio)**

```bash
docker run -p 8000:8000 \
  ghcr.io/open-webui/mcpo:latest \
  --api-key "your-secret-key" \
  -- uvx mcp-server-time
```

This command:
- Maps container port 8000 to host port 8000
- Sets API key for authentication
- Runs the `uvx mcp-server-time` MCP server

**Default Behavior**

Running the container without arguments shows help:

```bash
docker run ghcr.io/open-webui/mcpo:latest
# Displays mcpo --help output
```

Sources: [Dockerfile:38-42]()

### Entry Point and Command Structure

**Container Command Flow**
```mermaid
flowchart TD
    DockerRun["docker run ghcr.io/open-webui/mcpo"] --> Entrypoint["ENTRYPOINT: mcpo"]
    Entrypoint --> UserArgs["User-provided arguments"]
    UserArgs --> MCPOParser["MCPO CLI argument parser"]
    
    subgraph "Default Behavior (no args)"
        NoArgs["No arguments"] --> DefaultCmd["CMD: --help"]
        DefaultCmd --> HelpOutput["Display help text"]
    end
    
    subgraph "Custom Execution"
        CustomArgs["--api-key ... -- server_command"] --> ConfigParsing["Parse configuration"]
        ConfigParsing --> ServerStartup["Start FastAPI server"]
        ServerStartup --> BindPort["Bind to port 8000"]
    end
    
    UserArgs --> CustomArgs
    Entrypoint --> NoArgs
```

The container's `ENTRYPOINT` is set to `mcpo`, so all arguments passed to `docker run` are automatically forwarded to the MCPO CLI.

Sources: [Dockerfile:38-42]()

## Common Deployment Scenarios

### Multi-Server Configuration with Volume Mounts

**Directory Structure**

```
/deployment/
├── config.json          # MCPO server configuration
├── .env                 # Environment variables
└── data/               # Persistent data (optional)
```

**Docker Command**

```bash
docker run -p 8000:8000 \
  -v $(pwd)/config.json:/app/config.json:ro \
  -v $(pwd)/.env:/app/.env:ro \
  -v $(pwd)/data:/app/data \
  ghcr.io/open-webui/mcpo:latest \
  --config /app/config.json
```

**Volume Mount Breakdown**

| Mount | Purpose | Read-Only |
|-------|---------|-----------|
| `config.json:/app/config.json` | Server configuration | Yes (`:ro`) |
| `.env:/app/.env` | Environment variables | Yes (`:ro`) |
| `data:/app/data` | Persistent data storage | No |

Sources: [Dockerfile:21-22](), [.dockerignore:63-67]()

### Network Configuration

**Bridge Network (default)**

```bash
docker run -p 8000:8000 ghcr.io/open-webui/mcpo:latest ...
```

**Docker Compose Example**

```yaml
version: '3.8'

services:
  mcpo:
    image: ghcr.io/open-webui/mcpo:latest
    ports:
      - "8000:8000"
    volumes:
      - ./config.json:/app/config.json:ro
    command: --config /app/config.json --api-key ${API_KEY}
```

Sources: [Dockerfile:35-36]()

## Multi-Architecture Support

MCPO Docker images support multiple CPU architectures through multi-platform manifests.

### Automatic Architecture Selection

**Architecture Selection Flow**
```mermaid
flowchart TD
    DockerPull["docker pull ghcr.io/open-webui/mcpo:latest"] --> DockerDaemon["Docker Daemon"]
    DockerDaemon --> DetectArch["Detect host architecture"]
    
    DetectArch --> AMD64Check{"linux/amd64?"}
    DetectArch --> ARM64Check{"linux/arm64?"}
    
    AMD64Check -->|Yes| AMD64Image["Pull AMD64 image"]
    ARM64Check -->|Yes| ARM64Image["Pull ARM64 image"]
    
    AMD64Image --> Run["Run container"]
    ARM64Image --> Run
```

Docker automatically selects the correct image variant based on the host's architecture.

**Supported Platforms**

| Architecture | Compatible Hardware | Runner Type |
|--------------|-------------------|-------------|
| `linux/amd64` | Intel/AMD x86-64, Cloud VMs (AWS EC2, GCP, Azure) | `ubuntu-latest` |
| `linux/arm64` | Apple Silicon (M1/M2/M3), AWS Graviton, Raspberry Pi 4+ | `ubuntu-24.04-arm` |

Sources: [.github/workflows/docker-build.yaml:17-26]()

### Build Process Overview

**CI Build and Merge Pipeline**
```mermaid
flowchart TD
    Trigger["Git push/tag"] --> Matrix["Build Matrix Strategy"]
    
    subgraph "Parallel Builds"
        Matrix --> AMD64["AMD64 Build<br/>ubuntu-latest runner"]
        Matrix --> ARM64["ARM64 Build<br/>ubuntu-24.04-arm runner"]
    end
    
    AMD64 --> BuildAMD64["docker/build-push-action"]
    ARM64 --> BuildARM64["docker/build-push-action"]
    
    BuildAMD64 --> DigestAMD64["Export digest"]
    BuildARM64 --> DigestARM64["Export digest"]
    
    DigestAMD64 --> Merge["Merge digests"]
    DigestARM64 --> Merge
    
    Merge --> Manifest["Create multi-platform manifest"]
    Manifest --> Push["Push to ghcr.io"]
```

The build process creates separate images for each architecture, then combines them into a single multi-platform manifest using `docker buildx imagetools create`.

Sources: [.github/workflows/docker-build.yaml:16-111](), [.github/workflows/docker-build.yaml:113-166]()

## Building Custom Docker Images

For development or customization, you can build MCPO Docker images locally.

### Local Build Process

**Basic Build**

```bash
# Clone repository
git clone https://github.com/open-webui/mcpo.git
cd mcpo

# Build for current architecture
docker build -t mcpo:local .
```

Sources: [Dockerfile:1-42]()

### Build Process Details

**Dockerfile Layer Construction**
```mermaid
flowchart TD
    subgraph "Build Context Preparation"
        SourceFiles["Source files"] --> Dockerignore[".dockerignore filtering"]
        Dockerignore --> BuildContext["Filtered build context"]
    end
    
    subgraph "Image Layers"
        BuildContext --> BaseLayer["python:3.12-slim-bookworm"]
        BaseLayer --> UVCopy["COPY uv from ghcr.io/astral-sh/uv"]
        UVCopy --> SystemPackages["Install git, curl, Node.js 22"]
        SystemPackages --> AppCopy["COPY application source"]
        AppCopy --> VenvCreate["Create /app/.venv"]
        VenvCreate --> UVInstall["uv pip install ."]
        UVInstall --> CacheClean["Remove caches"]
        CacheClean --> Entrypoint["Set ENTRYPOINT mcpo"]
    end
```

**Dockerfile Optimization Strategies**

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| Binary copying | `COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/` | Fast package management |
| Cache removal | `rm -rf ~/.cache` | Smaller image size |
| Layer ordering | Dependencies before app code | Better cache utilization |
| Virtual environment | Explicit `ENV VIRTUAL_ENV=/app/.venv` | Predictable environment |

Sources: [Dockerfile:4-30]()

### Build Arguments

The Dockerfile supports optional build arguments via GitHub Actions:

```bash
docker build \
  --build-arg BUILD_HASH=${{ github.sha }} \
  -t mcpo:custom .
```

Sources: [.github/workflows/docker-build.yaml:96-97]()

## Security and Isolation Features

### File System Security

The `.dockerignore` configuration ensures sensitive files are excluded from the container image:

**Security-Minded Exclusions**
```mermaid
flowchart TD
    subgraph "Excluded Categories"
        VCS["Version Control<br/>.git, .gitignore"]
        Docker["Docker Artifacts<br/>Dockerfile, docker-compose.yml"]
        Python["Python Bytecode<br/>__pycache__, *.pyc"]
        Testing["Test Artifacts<br/>.pytest_cache, coverage.xml"]
        Deps["Dependencies<br/>.venv, *.egg-info"]
        Secrets["Sensitive Data<br/>*.env, *.key, *.pem, config.json"]
        IDE["IDE Files<br/>.idea, .vscode"]
        OS["OS Artifacts<br/>.DS_Store, Thumbs.db"]
    end
    
    subgraph "Security Benefits"
        Secrets --> SecretProtection["Prevents credential leakage"]
        VCS --> SizeReduction["Reduces image size"]
        Python --> CacheProtection["Avoids cache pollution"]
        Testing --> CleanProduction["Clean production builds"]
    end
```

**Critical Security Exclusions**

The `.dockerignore` specifically prevents sensitive information from being included in container images:

- **Environment files**: `*.env`, `.env*` patterns prevent credential exposure [ .dockerignore:63-64 ]()
- **Private keys**: `*.pem`, `*.key` files are excluded from images [ .dockerignore:65-66 ]()
- **Configuration files**: `config.json` files that may contain sensitive MCP server configurations [ .dockerignore:67 ]()
- **Git history**: Entire `.git` directory prevents source code history exposure [ .dockerignore:4 ]()

### Container Isolation

The container provides process and file system isolation while maintaining necessary runtime capabilities:

- **Virtual Environment Isolation**: Python dependencies are contained within `/app/.venv` [ Dockerfile:25-27 ]()
- **Port Isolation**: Only exposes port 8000 by default [ Dockerfile:36 ]()
- **File System Boundaries**: Application code is contained within `/app` directory [ Dockerfile:21-22 ]()

Sources: [Dockerfile:21-36](), [.dockerignore:1-72]()

---

# Page: CI/CD & Release Process

# CI/CD & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers the automated continuous integration, deployment, and containerization pipelines for MCPO. It details the GitHub Actions workflows responsible for version management, PyPI publishing, and multi-architecture Docker image distribution.

## Overview

MCPO utilizes GitHub Actions to automate the software development lifecycle. The automation suite is divided into three primary functional areas:
1.  **Release Management**: Automated GitHub release creation and version tracking.
2.  **Package Distribution**: Automated building and publishing of Python wheels to PyPI.
3.  **Containerization**: Multi-platform Docker image builds (amd64/arm64) published to GitHub Container Registry (GHCR).

## Release Workflow Architecture

The release workflow automatically creates GitHub releases when changes are detected in the project version within `pyproject.toml`.

```mermaid
flowchart TD
    subgraph "Trigger"
        A["Push to main branch"]
    end

    subgraph "Version Logic"
        B["build-release.yml"]
        C["git diff pyproject.toml"]
        D["Extract version via awk"]
        E["Parse CHANGELOG.md"]
    end

    subgraph "Output"
        F["github.rest.repos.createRelease"]
        G["Upload Artifacts"]
    end
    
    A --> B
    B --> C
    C -->|"Changes Detected"| D
    D --> E
    E --> F
    F --> G
    
    C -->|"No changes"| K["Exit 1"]
    
    style B fill:#f9f9f9
    style F fill:#e8f5e8
    style K fill:#ffebee
```

**Release Workflow Components**

The `build-release.yml` workflow [.github/workflows/build-release.yml:1-63]() implements a multi-step release process:

| Step | Purpose | Implementation |
|------|---------|----------------|
| Version Detection | Extract current version from `pyproject.toml` | AWK pattern matching [.github/workflows/build-release.yml:26]() |
| Change Validation | Ensure `pyproject.toml` was modified | `git diff --cached` check [.github/workflows/build-release.yml:17-21]() |
| Changelog Parsing | Extract latest release notes | AWK section parsing [.github/workflows/build-release.yml:33]() |
| Release Creation | Generate GitHub release with tag | `github.rest.repos.createRelease` [.github/workflows/build-release.yml:45-51]() |
| Artifact Upload | Attach source code to release | `actions/upload-artifact@v4` [.github/workflows/build-release.yml:55-62]() |

Sources: [.github/workflows/build-release.yml:1-63]()

## Publishing Pipeline (PyPI)

The publishing workflow handles automated PyPI package distribution using the `uv` build tool.

```mermaid
flowchart TD
    A["Push to main"] --> C["publish.yaml"]
    B["GitHub release published"] --> C
    C --> D["Setup Python 3.11"]
    D --> E["pip install uv"]
    E --> F["uv build --no-sources"]
    F --> G["uv publish"]
    
    H["PYPI_API_TOKEN"] --> G
    
    style C fill:#f9f9f9
    style F fill:#e1f5fe
    style G fill:#e8f5e8
```

**Publishing Workflow Configuration**

The `publish.yaml` workflow [.github/workflows/publish.yaml:1-39]() provides dual-trigger publishing:
- **Push Trigger**: Activates on `main` branch pushes [.github/workflows/publish.yaml:5-7]().
- **Release Trigger**: Activates when a GitHub release is published [.github/workflows/publish.yaml:8-9]().

The build process uses `uv build --no-sources` [.github/workflows/publish.yaml:32](), and authentication is handled via the `UV_PUBLISH_TOKEN` environment variable [.github/workflows/publish.yaml:36-38]().

Sources: [.github/workflows/publish.yaml:1-39]()

## Docker Build & Multi-Arch Distribution

MCPO provides official Docker images for both `linux/amd64` and `linux/arm64` architectures. The process uses a "build-then-merge" strategy to create multi-platform manifests.

```mermaid
flowchart TD
    subgraph "Build Phase (Matrix)"
        P1["linux/amd64"]
        P2["linux/arm64"]
    end

    subgraph "Code Entity Space"
        DF["Dockerfile"]
        UV["uv pip install ."]
        EP["ENTRYPOINT ['mcpo']"]
    end

    subgraph "Registry"
        GHCR["ghcr.io/open-webui/mcpo"]
    end

    P1 & P2 -->|"docker buildx"| DF
    DF --> UV
    UV --> EP
    EP -->|"Upload Digests"| GHCR
    GHCR -->|"imagetools create"| M["Multi-arch Manifest"]

    style GHCR fill:#f9f9f9
    style M fill:#e8f5e8
```

**Docker Build Process**
1.  **Environment**: The Dockerfile uses `python:3.12-slim-bookworm` as the base [.Dockerfile:1]().
2.  **Dependencies**: It installs `uv` for Python package management, alongside `nodejs`, `npm`, and `git` to support various MCP server types [.Dockerfile:3-15]().
3.  **Installation**: The source code is copied to `/app` [.Dockerfile:21](), a virtual environment is created at `/app/.venv` [.Dockerfile:25](), and the package is installed via `uv pip install .` [.Dockerfile:30]().
4.  **Entrypoint**: The container is configured with `mcpo` as the `ENTRYPOINT` [.Dockerfile:39]().

**Workflow Execution (`docker-build.yaml`)**
- **Strategy**: Uses a matrix strategy to build on `ubuntu-latest` (amd64) and `ubuntu-24.04-arm` (arm64) [.github/workflows/docker-build.yaml:21-26]().
- **Caching**: Implements registry-based caching using `type=registry` to speed up subsequent builds [.github/workflows/docker-build.yaml:94-95]().
- **Manifest Merging**: The `merge-main-images` job uses `docker buildx imagetools create` to combine the architecture-specific digests into a single multi-platform tag [.github/workflows/docker-build.yaml:113-162]().

Sources: [.Dockerfile:1-42](), [.github/workflows/docker-build.yaml:1-166]()

## Security and Secrets Management

The CI/CD system relies on the following secrets for secure operations:

| Secret | Usage | Scope |
|--------|-------|-------|
| `GITHUB_TOKEN` | Release creation, artifact upload, and GHCR login | Repository-scoped [.github/workflows/build-release.yml:42](), [.github/workflows/docker-build.yaml:57]() |
| `PYPI_API_TOKEN` | PyPI package publishing authentication | Map to `UV_PUBLISH_TOKEN` [.github/workflows/publish.yaml:36]() |

Sources: [.github/workflows/build-release.yml:42](), [.github/workflows/publish.yaml:36](), [.github/workflows/docker-build.yaml:57]()

## Version Management Strategy

The authoritative version source for MCPO is the `version` field in `pyproject.toml`.

1.  **Extraction**: The `build-release.yml` workflow extracts this version using `awk` [.github/workflows/build-release.yml:26]().
2.  **Tagging**: This version is used to create the GitHub tag (e.g., `v0.1.0`) [.github/workflows/build-release.yml:48]().
3.  **Docker Tagging**: The `docker-build.yaml` workflow uses `docker/metadata-action` to generate tags based on the git ref, including `latest`, semver (major/minor), and git SHA [.github/workflows/docker-build.yaml:61-71]().

Sources: [.github/workflows/build-release.yml:26-51](), [.github/workflows/docker-build.yaml:59-71]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for MCPO's internal architecture, data structures, and core systems. It covers the foundational patterns and implementation details that power MCPO's ability to dynamically expose Model Context Protocol (MCP) servers as OpenAPI endpoints.

For specific subsystem details, see:
- Schema processing and Pydantic model generation: [Schema Processing Pipeline](#6.1)
- Tool response parsing and formatting: [Tool Response Processing](#6.2)
- Exception handling and HTTP status mapping: [Error Handling & Status Codes](#6.3)

For configuration options and usage patterns, see [Configuration & Usage](#3).

---

## Core Architecture Patterns

### Connection Management and Lifecycle

MCPO manages the lifecycle of MCP sessions through the `MCPConnectionManager` class [src/mcpo/main.py:56-79](). This component handles the complexity of underlying transports (stdio, SSE, streamable-http) and provides transparent reconnection logic.

**Connection Flow:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
    end

    subgraph "Code Entity Space"
        Manager["MCPConnectionManager"]
        Session["mcp.ClientSession"]
        Transport["Transport (stdio/sse/http)"]
        
        Manager -->|"get_session()"| Session
        Manager -->|"_create_client_context()"| Transport
        Session -->|"initialize()"| Transport
    end

    User --> Manager
    Manager -.->|"reconnect()"| Transport
```

**Key Implementation Details:**

The `MCPConnectionManager` [src/mcpo/main.py:56-187]() ensures that connections are initialized only once and handles failures gracefully:

- **Lazy Initialization**: The session is opened only when `get_session()` is called [src/mcpo/main.py:92-97]().
- **Thread Safety**: Uses `asyncio.Lock` to prevent race conditions during session creation and initialization [src/mcpo/main.py:83-84]().
- **Transport Selection**: The `_create_client_context()` method [src/mcpo/main.py:165-186]() maps server types to specific MCP client implementations:
    - `stdio`: `stdio_client` [src/mcpo/main.py:166-172]()
    - `sse`: `sse_client` [src/mcpo/main.py:173-179]()
    - `streamable-http`: `streamablehttp_client` [src/mcpo/main.py:180-185]()

Sources: [src/mcpo/main.py:56-187]()

---

### Dynamic Endpoint Generation

MCPO automatically generates FastAPI endpoints from MCP tool schemas. This process bridges the gap between the dynamic JSON schemas provided by MCP servers and the static type requirements of OpenAPI/FastAPI.

**Schema to Route Mapping:**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Tool["MCP Tool Definition"]
        Schema["JSON Schema"]
    end

    subgraph "Code Entity Space"
        GetFields["get_model_fields()"]
        Handler["get_tool_handler()"]
        FastAPIRoute["app.post()"]
        
        Tool --> Schema
        Schema --> GetFields
        GetFields --> Handler
        Handler --> FastAPIRoute
    end
```

**Implementation Steps:**

1. **Schema Parsing**: `_process_schema_property` [src/mcpo/utils/main.py:91-274]() recursively converts JSON schema properties into Pydantic-compatible types.
2. **Field Generation**: `get_model_fields` [src/mcpo/utils/main.py:277-316]() constructs a dictionary of field definitions for `pydantic.create_model`.
3. **Handler Creation**: `get_tool_handler` [src/mcpo/utils/main.py:319-437]() creates the async function that FastAPI calls when the endpoint is hit. This handler:
    - Extracts headers if configured [src/mcpo/utils/main.py:377-384]().
    - Forwards the call to the MCP `session.call_tool` [src/mcpo/utils/main.py:386-390]().
    - Processes the response via `process_tool_response` [src/mcpo/utils/main.py:393-395]().

Sources: [src/mcpo/utils/main.py:91-437]()

---

## State Management and Constants

### MCP Error Mapping

MCPO maps MCP JSON-RPC error codes to standard HTTP status codes to provide a familiar REST experience.

| MCP Error Constant | Code | HTTP Status |
|--------------------|------|-------------|
| `PARSE_ERROR` | -32700 | 400 Bad Request |
| `INVALID_REQUEST` | -32600 | 400 Bad Request |
| `METHOD_NOT_FOUND` | -32601 | 404 Not Found |
| `INVALID_PARAMS` | -32602 | 422 Unprocessable Entity |
| `INTERNAL_ERROR` | -32603 | 500 Internal Server Error |

This mapping is defined in `MCP_ERROR_TO_HTTP_STATUS` [src/mcpo/utils/main.py:26-32]().

### Tool Response Processing

The `process_tool_response` function [src/mcpo/utils/main.py:44-62]() acts as a universal adapter for MCP content types:

- **TextContent**: Returns the raw string or parses it as JSON if possible [src/mcpo/utils/main.py:48-55]().
- **ImageContent**: Converts image data to a base64 Data URI [src/mcpo/utils/main.py:56-58]().
- **EmbeddedResource**: Currently returns a "not supported" message [src/mcpo/utils/main.py:59-61]().

Sources: [src/mcpo/utils/main.py:26-62]()

---

## Graceful Shutdown

MCPO implements a `GracefulShutdown` class [src/mcpo/main.py:38-54]() to ensure that when the proxy stops, all child processes (for stdio servers) and network connections are closed cleanly.

- **Signal Handling**: `handle_signal` [src/mcpo/main.py:43-49]() catches `SIGINT` and `SIGTERM`.
- **Task Tracking**: `track_task` [src/mcpo/main.py:50-54]() allows the system to wait for active requests to finish before shutting down the event loop.

Sources: [src/mcpo/main.py:38-54]()

---

## Configuration Validation

Before starting, MCPO validates the server configuration using `validate_server_config` [src/mcpo/main.py:189-211](). This ensures that:
- `sse` and `streamable-http` servers have a `url` [src/mcpo/main.py:193-197]().
- `stdio` servers have a valid `command` string and `args` list [src/mcpo/main.py:198-203]().

Sources: [src/mcpo/main.py:189-211]()

---

# Page: Schema Processing Pipeline

# Schema Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/tests/__init__.py](src/mcpo/tests/__init__.py)
- [src/mcpo/tests/test_main.py](src/mcpo/tests/test_main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



## Purpose and Scope

The Schema Processing Pipeline is responsible for converting JSON Schema definitions (from MCP tool specifications) into Pydantic models that FastAPI uses for request validation and response serialization. This pipeline enables MCPO's core capability of automatically generating type-safe API endpoints without manual model definition.

This page covers the schema-to-model conversion process. For information about how these models are used to create FastAPI endpoints, see [Dynamic Endpoint Generation](#2.3). For details on processing tool responses, see [Tool Response Processing](#6.2).

**Sources:** [src/mcpo/utils/main.py:1-438]()

---

## System Architecture

```mermaid
graph TB
    subgraph "MCP Discovery"
        ToolSchema["MCP Tool Input Schema<br/>(JSON Schema format)"]
        ResponseSchema["MCP Tool Response Schema<br/>(Optional)"]
    end
    
    subgraph "Schema Processing Pipeline"
        GetModelFields["get_model_fields()<br/>Entry Point"]
        ProcessProp["_process_schema_property()<br/>Recursive Processor"]
        ModelCache["_model_cache<br/>Dict[str, Type]"]
        
        GetModelFields --> ProcessProp
        ProcessProp --> ModelCache
        ModelCache -.->|"retrieve cached"| ProcessProp
    end
    
    subgraph "Type Conversion"
        Primitives["Primitive Types<br/>str, int, bool, float"]
        Arrays["Arrays<br/>List[T]"]
        Objects["Objects<br/>BaseModel subclasses"]
        Unions["Unions<br/>Union[T1, T2, ...]"]
        Refs["References<br/>$ref resolution"]
    end
    
    subgraph "Field Processing"
        FieldInfo["Pydantic FieldInfo<br/>default, description"]
        AliasHandler["name_needs_alias()<br/>generate_alias_name()"]
    end
    
    subgraph "Output Models"
        FormModel["FormModel<br/>Request validation"]
        ResponseModel["ResponseModel<br/>Response serialization"]
    end
    
    subgraph "Endpoint Generation"
        GetToolHandler["get_tool_handler()<br/>Creates FastAPI endpoint"]
    end
    
    ToolSchema --> GetModelFields
    ResponseSchema --> GetModelFields
    
    ProcessProp --> Primitives
    ProcessProp --> Arrays
    ProcessProp --> Objects
    ProcessProp --> Unions
    ProcessProp --> Refs
    
    Objects -.->|"recursive call"| ProcessProp
    Arrays -.->|"recursive call"| ProcessProp
    Unions -.->|"recursive call"| ProcessProp
    
    ProcessProp --> FieldInfo
    ProcessProp --> AliasHandler
    
    GetModelFields --> FormModel
    GetModelFields --> ResponseModel
    
    FormModel --> GetToolHandler
    ResponseModel --> GetToolHandler
```

**Sources:** [src/mcpo/utils/main.py:89-274]()

---

## Core Components

### Entry Point: `get_model_fields`

The `get_model_fields` function serves as the entry point to the schema processing pipeline. It receives a JSON Schema's properties and required fields, then orchestrates the conversion to Pydantic-compatible field definitions.

| Parameter | Type | Description |
|-----------|------|-------------|
| `form_model_name` | `str` | Base name for the generated model |
| `properties` | `Dict[str, Any]` | JSON Schema properties object |
| `required_fields` | `List[str]` | List of required field names |
| `schema_defs` | `Optional[Dict]` | JSON Schema definitions for `$ref` resolution |

**Return Value:** `Dict[str, tuple[Type, FieldInfo]]` - Mapping of field names to (type_hint, field_info) tuples suitable for Pydantic's `create_model`.

**Key Responsibilities:**
1. Initialize the model cache for circular reference detection [src/mcpo/utils/main.py:255-256]()
2. Iterate through all properties in the schema [src/mcpo/utils/main.py:258-259]()
3. Delegate type resolution to `_process_schema_property` [src/mcpo/utils/main.py:260-267]()
4. Handle field name aliasing for Python-incompatible identifiers [src/mcpo/utils/main.py:270-272]()
5. Return field specifications ready for model creation [src/mcpo/utils/main.py:274-275]()

**Sources:** [src/mcpo/utils/main.py:244-274]()

---

### Recursive Processor: `_process_schema_property`

The `_process_schema_property` function is the core recursive engine that converts individual schema properties into Python type hints and Pydantic field definitions. It handles all JSON Schema constructs including primitives, objects, arrays, unions, and references.

```mermaid
graph TD
    Start["_process_schema_property()"]
    
    CheckRef{"Has $ref?"}
    ResolveRef["Resolve reference<br/>Check circular reference"]
    
    CheckAnyOf{"Has anyOf?"}
    ProcessUnion["Process each option<br/>Create Union type"]
    
    CheckTypeList{"Type is list?"}
    ProcessTypeList["Process each type<br/>Create Union type"]
    
    DetermineType{"JSON Schema Type"}
    
    ProcessObject["type: object<br/>Create nested BaseModel"]
    ProcessArray["type: array<br/>Create List[T]"]
    ProcessString["type: string<br/>Return str"]
    ProcessInteger["type: integer<br/>Return int"]
    ProcessBoolean["type: boolean<br/>Return bool"]
    ProcessNumber["type: number<br/>Return float"]
    ProcessNull["type: null<br/>Return None"]
    ProcessUnknown["unknown type<br/>Return Any"]
    
    CreateField["Create FieldInfo<br/>default, description"]
    
    Return["Return tuple:<br/>type_hint, field_info"]
    
    Start --> CheckRef
    CheckRef -->|Yes| ResolveRef
    CheckRef -->|No| CheckAnyOf
    ResolveRef --> CheckAnyOf
    
    CheckAnyOf -->|Yes| ProcessUnion
    CheckAnyOf -->|No| CheckTypeList
    ProcessUnion --> CreateField
    
    CheckTypeList -->|Yes| ProcessTypeList
    CheckTypeList -->|No| DetermineType
    ProcessTypeList --> CreateField
    
    DetermineType -->|object| ProcessObject
    DetermineType -->|array| ProcessArray
    DetermineType -->|string| ProcessString
    DetermineType -->|integer| ProcessInteger
    DetermineType -->|boolean| ProcessBoolean
    DetermineType -->|number| ProcessNumber
    DetermineType -->|null| ProcessNull
    DetermineType -->|other| ProcessUnknown
    
    ProcessObject -.->|recursive| Start
    ProcessArray -.->|recursive| Start
    
    ProcessObject --> CreateField
    ProcessArray --> CreateField
    ProcessString --> CreateField
    ProcessInteger --> CreateField
    ProcessBoolean --> CreateField
    ProcessNumber --> CreateField
    ProcessNull --> CreateField
    ProcessUnknown --> CreateField
    
    CreateField --> Return
```

**Function Signature:**
```python
def _process_schema_property(
    _model_cache: Dict[str, Type],
    prop_schema: Dict[str, Any],
    model_name_prefix: str,
    prop_name: str,
    is_required: bool,
    schema_defs: Optional[Dict] = None,
) -> tuple[Union[Type, List, ForwardRef, Any], FieldInfo]
```

**Sources:** [src/mcpo/utils/main.py:91-242](), [src/mcpo/tests/test_main.py:18-86]()

---

## Type Mapping System

### Primitive Type Conversions

The pipeline maps JSON Schema primitive types to Python built-in types:

| JSON Schema Type | Python Type | Field Default (if optional) |
|-----------------|-------------|----------------------------|
| `"string"` | `str` | `None` |
| `"integer"` | `int` | `None` |
| `"number"` | `float` | `None` |
| `"boolean"` | `bool` | `None` |
| `"null"` | `None` | `None` |
| unknown | `Any` | `None` |

Required fields use Pydantic's ellipsis (`...`) as the default value to enforce validation [src/mcpo/utils/main.py:129]().

**Sources:** [src/mcpo/utils/main.py:230-241](), [src/mcpo/tests/test_main.py:18-86]()

---

### Array Type Processing

Arrays are converted to `List[T]` where `T` is recursively determined by processing the `items` schema [src/mcpo/utils/main.py:212-228]():

```mermaid
graph LR
    ArraySchema["type: array<br/>items: {schema}"]
    GetItems["Extract items schema"]
    RecursiveCall["_process_schema_property()<br/>for item type"]
    CreateList["Construct List[T]"]
    
    ArraySchema --> GetItems
    GetItems --> RecursiveCall
    RecursiveCall --> CreateList
```

**Special Case:** If `items` is missing from the schema, the function defaults to `List[Any]` [src/mcpo/utils/main.py:226-228]().

**Sources:** [src/mcpo/utils/main.py:212-228](), [src/mcpo/tests/test_main.py:89-109]()

---

### Object Type Processing

Object types trigger the most complex processing path, generating new Pydantic `BaseModel` subclasses [src/mcpo/utils/main.py:169-210]():

**Process Flow:**
1. Extract nested properties and required fields [src/mcpo/utils/main.py:170-171]()
2. Generate unique model name: `{model_name_prefix}_{prop_name}_model` [src/mcpo/utils/main.py:174-176]()
3. Check model cache to avoid duplicate generation [src/mcpo/utils/main.py:178-179]()
4. Recursively process each nested property [src/mcpo/utils/main.py:183-190]()
5. Handle field name aliasing if needed [src/mcpo/utils/main.py:192-202]()
6. Create model using `pydantic.create_model()` [src/mcpo/utils/main.py:207]()
7. Cache the model for future references [src/mcpo/utils/main.py:208]()

**Empty Object Handling:** Objects with no properties are converted to `Dict[str, Any]` rather than creating an empty model [src/mcpo/utils/main.py:204-205]().

```mermaid
sequenceDiagram
    participant Caller
    participant Process as "_process_schema_property"
    participant Cache as "_model_cache"
    participant Pydantic as "create_model()"
    
    Caller->>Process: schema with type: object
    Process->>Process: Extract properties & required
    Process->>Process: Generate model_name
    Process->>Cache: Check if model exists
    
    alt Model in cache
        Cache-->>Process: Return cached model
    else Model not in cache
        loop For each property
            Process->>Process: Recursive call
        end
        Process->>Pydantic: create_model(name, **fields)
        Pydantic-->>Process: New BaseModel class
        Process->>Cache: Store model
    end
    
    Process->>Process: Create FieldInfo
    Process-->>Caller: Return (ModelClass, FieldInfo)
```

**Sources:** [src/mcpo/utils/main.py:167-210](), [src/mcpo/tests/test_main.py:111-169]()

---

### Union Type Processing

Union types arise from two JSON Schema constructs:

#### 1. `anyOf` Keyword

The `anyOf` keyword allows a property to match any of multiple schemas. Each option is processed recursively and combined into a `Union` type [src/mcpo/utils/main.py:134-146]():

```python
# JSON Schema with anyOf
{
    "anyOf": [
        {"type": "string"},
        {"type": "integer"},
        {
            "type": "object",
            "properties": {"id": {"type": "integer"}}
        }
    ]
}

# Resulting Python type
Union[str, int, SomeGeneratedModel]
```

**Sources:** [src/mcpo/utils/main.py:131-144](), [src/mcpo/tests/test_main.py:262-313]()

#### 2. Multi-Type Arrays

When the `type` field is a list rather than a string, all types are processed and combined [src/mcpo/utils/main.py:149-167]():

```python
# JSON Schema with type list
{
    "type": ["string", "number"]
}

# Resulting Python type
Union[str, float]
```

**Sources:** [src/mcpo/utils/main.py:146-165](), [src/mcpo/tests/test_main.py:240-260]()

---

## Reference Resolution

The pipeline supports JSON Schema's `$ref` mechanism for referencing shared definitions [src/mcpo/utils/main.py:107-125]():

### Standard Reference Handling

References are resolved by:
1. Extracting the reference path from the `$ref` value [src/mcpo/utils/main.py:122]()
2. Looking up the definition in `schema_defs` [src/mcpo/utils/main.py:123-124]()
3. Processing the referenced schema [src/mcpo/utils/main.py:124]()

**Sources:** [src/mcpo/utils/main.py:105-122]()

---

### Circular Reference Detection

The pipeline includes sophisticated circular reference detection to prevent infinite recursion [src/mcpo/utils/main.py:109-121]():

```mermaid
graph TB
    RefDetection["Detect $ref in schema"]
    ExtractPath["Extract reference path"]
    CheckCircular{"Is ref path<br/>prefix of<br/>current path?"}
    ReturnAny["Return Any type<br/>Break recursion"]
    ResolveNormal["Resolve reference normally"]
    
    RefDetection --> ExtractPath
    ExtractPath --> CheckCircular
    CheckCircular -->|Yes - Circular| ReturnAny
    CheckCircular -->|No| ResolveNormal
```

**Detection Algorithm:**
1. Extract the reference path from `$ref` (e.g., `#/properties/data/properties/children/items`) [src/mcpo/utils/main.py:109-112]()
2. Extract the current model path from `model_name_prefix` [src/mcpo/utils/main.py:111]()
3. Translate the `$ref` path to the `model_name_prefix` style [src/mcpo/utils/main.py:114-115]()
4. If the reference path is a prefix of the current path, a circular reference exists [src/mcpo/utils/main.py:119]()
5. Return `Any` type to break the cycle [src/mcpo/utils/main.py:121]()

**Sources:** [src/mcpo/utils/main.py:105-119](), [src/mcpo/tests/test_main.py:315-327]()

---

## Field Name Aliasing

### Problem: Python Identifier Restrictions

Pydantic v2 does not allow field names that start with underscores in certain contexts. However, MCP tool schemas may define parameters with names like `__top` or `__filter`.

### Solution: Automatic Aliasing

The pipeline automatically detects problematic field names and generates aliases [src/mcpo/utils/main.py:65-88]():

**Process:**
1. `name_needs_alias()` checks if the name starts with underscore [src/mcpo/utils/main.py:65-67]()
2. `generate_alias_name()` creates a valid Python identifier by stripping leading underscores and handling conflicts [src/mcpo/utils/main.py:70-88]()
3. The field is created with the alias as the Python name and the original name in the `alias` parameter [src/mcpo/utils/main.py:197-202]()

```mermaid
graph LR
    OriginalName["__filter"]
    CheckAlias["name_needs_alias()"]
    StripUnderscore["Strip underscores:<br/>'filter'"]
    CheckConflict{"Name conflicts<br/>with existing?"}
    AddSuffix["Add suffix:<br/>'filter_1'"]
    CreateField["Field(alias='__filter')"]
    
    OriginalName --> CheckAlias
    CheckAlias --> StripUnderscore
    StripUnderscore --> CheckConflict
    CheckConflict -->|No conflict| CreateField
    CheckConflict -->|Conflict| AddSuffix
    AddSuffix --> CreateField
```

**Sources:** [src/mcpo/utils/main.py:63-86](), [src/mcpo/utils/main.py:190-202](), [src/mcpo/utils/main.py:260-270]()

---

## Model Caching Strategy

The pipeline uses a model cache (`_model_cache: Dict[str, Type]`) to optimize performance and ensure model consistency.

### Cache Key Generation

Cache keys are deterministic based on the model structure [src/mcpo/utils/main.py:174-176]():
- Base name from `model_name_prefix`
- Property name from `prop_name`
- Suffix `_model`

Example: `test_outer_prop_model_user_model`

### Cache Behavior

```mermaid
stateDiagram-v2
    [*] --> CheckCache: Process object type
    
    CheckCache --> UseCached: Model exists in cache
    CheckCache --> GenerateNew: Model not in cache
    
    GenerateNew --> ProcessFields: Create field definitions
    ProcessFields --> CreateModel: call create_model()
    CreateModel --> StoreCache: Store in _model_cache
    StoreCache --> Return: Return model
    
    UseCached --> Return: Return cached model
    
    Return --> [*]
```

**Sources:** [src/mcpo/utils/main.py:176-177](), [src/mcpo/utils/main.py:207-208](), [src/mcpo/tests/test_main.py:209-238]()

---

## Integration with Endpoint Generation

The schema processing pipeline integrates with endpoint generation through `get_tool_handler` [src/mcpo/utils/main.py:277-363]():

```mermaid
sequenceDiagram
    participant Discovery as "Tool Discovery"
    participant GetFields as "get_model_fields()"
    participant GetHandler as "get_tool_handler()"
    participant Pydantic as "create_model()"
    participant FastAPI as "FastAPI Route"
    
    Discovery->>GetFields: Tool input schema
    GetFields->>GetFields: Process all properties
    GetFields-->>GetHandler: form_model_fields
    
    Discovery->>GetFields: Tool response schema (optional)
    GetFields->>GetFields: Process response properties
    GetFields-->>GetHandler: response_model_fields
    
    GetHandler->>Pydantic: create_model(FormModel, **fields)
    Pydantic-->>GetHandler: FormModel class
    
    alt Response schema exists
        GetHandler->>Pydantic: create_model(ResponseModel, **fields)
        Pydantic-->>GetHandler: ResponseModel class
    else No response schema
        GetHandler->>GetHandler: ResponseModel = Any
    end
    
    GetHandler->>GetHandler: Create async tool() function
    GetHandler-->>FastAPI: tool_handler with types
    
    FastAPI->>FastAPI: Generate OpenAPI schema
    FastAPI->>FastAPI: Add request validation
```

### FormModel Creation

The `FormModel` is created from the tool's input schema and used for request validation [src/mcpo/utils/main.py:281-284]():

```python
FormModel = create_model(
    f"{endpoint_name}_form_model",
    **form_model_fields
)

async def tool(form_data: FormModel, request: Request):
    args = form_data.model_dump(exclude_none=True, by_alias=True)
    # ... call MCP tool with args
```

Key aspects:
- `model_dump()` converts the validated Pydantic model to a dictionary [src/mcpo/utils/main.py:306]()
- `by_alias=True` ensures aliased fields use their original names when calling the MCP tool [src/mcpo/utils/main.py:306]()
- `exclude_none=True` omits optional fields that weren't provided [src/mcpo/utils/main.py:306]()

**Sources:** [src/mcpo/utils/main.py:277-363]()

---

### ResponseModel Creation

The `ResponseModel` is optionally created from the tool's response schema for response serialization [src/mcpo/utils/main.py:286-290]():

```python
ResponseModel = create_model(
    f"{endpoint_name}_response_model",
    **response_model_fields
) if response_model_fields else Any
```

**Sources:** [src/mcpo/utils/main.py:286-290]()

---

## Error Handling and Edge Cases

### Handling Missing or Invalid Schemas

| Scenario | Behavior |
|----------|----------|
| Missing `type` field with `anyOf` | Process as union type [src/mcpo/utils/main.py:134-146]() |
| Missing `type` field without `anyOf` | Return `Any` [src/mcpo/utils/main.py:241]() |
| Missing `items` in array | Return `List[Any]` [src/mcpo/utils/main.py:226-228]() |
| Empty object (no properties) | Return `Dict[str, Any]` [src/mcpo/utils/main.py:204-205]() |
| Unknown type value | Return `Any` [src/mcpo/utils/main.py:241]() |
| Missing `$ref` target | Assertion error [src/mcpo/utils/main.py:123]() |

### Default Value Logic

The pipeline applies the following logic for default values [src/mcpo/utils/main.py:129-130]():

```python
if is_required:
    default_value = ...  # Pydantic's required sentinel
elif "default" in prop_schema:
    default_value = prop_schema["default"]
else:
    default_value = None
```

**Sources:** [src/mcpo/utils/main.py:127-130](), [src/mcpo/utils/main.py:214-216](), [src/mcpo/utils/main.py:204-205]()

---

## Testing Coverage

The pipeline has comprehensive test coverage for all type conversions and edge cases:

| Test Category | Test File Location |
|--------------|-------------------|
| Primitive types | [src/mcpo/tests/test_main.py:18-86]() |
| Arrays | [src/mcpo/tests/test_main.py:89-109]() |
| Objects (simple & nested) | [src/mcpo/tests/test_main.py:111-169]() |
| Arrays of objects | [src/mcpo/tests/test_main.py:171-196]() |
| Empty objects | [src/mcpo/tests/test_main.py:198-207]() |
| Model caching | [src/mcpo/tests/test_main.py:209-238]() |
| Union types (list) | [src/mcpo/tests/test_main.py:240-260]() |
| Union types (anyOf) | [src/mcpo/tests/test_main.py:262-313]() |
| Circular references | [src/mcpo/tests/test_main.py:315-327]() |

**Sources:** [src/mcpo/tests/test_main.py:1-328]()

---

# Page: Tool Response Processing

# Tool Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



This document covers how MCPO processes responses from MCP tool calls and transforms them into appropriate HTTP responses for clients. It details the content type handling, error processing, and response formatting mechanisms that bridge MCP protocol responses to OpenAPI-compatible HTTP responses.

## Overview

When an MCP tool is invoked via the dynamically generated FastAPI routes, the resulting `CallToolResult` must be parsed and serialized. MCPO handles various content types (text, images, and JSON) to ensure that the final HTTP response is both machine-readable and compatible with standard web clients.

## Response Content Types

MCPO handles three primary content types returned by MCP tools through the `process_tool_response` function [src/mcpo/utils/main.py:44-62](). Each content type is processed differently to ensure proper HTTP response formatting.

### Text Content Processing
Text content is the most common response type. The system attempts to parse JSON strings automatically while preserving non-JSON text as-is. If a string is valid JSON, it is deserialized into a Python dictionary/list to be returned as a JSON object in the HTTP response [src/mcpo/utils/main.py:48-55]().

### Image Content Processing
Image responses are converted to base64 data URIs using the format `data:{mimeType};base64,{data}` [src/mcpo/utils/main.py:56-58](). This allows images to be embedded directly in the JSON response body.

### Embedded Resource Handling
Currently, embedded resources return a placeholder message indicating they are not yet supported [src/mcpo/utils/main.py:59-61]().

**Tool Response Content Flow**
```mermaid
flowchart TD
    A["types.CallToolResult"] -- "iterate content" --> B{"Content Type?"}
    B -- "TextContent" --> C["types.TextContent.text"]
    C -- "json.loads()" --> D{"Is valid JSON?"}
    D -- "Yes" --> E["Append Object"]
    D -- "No" --> F["Append String"]
    B -- "ImageContent" --> G["Construct Data URI"]
    G -- "data:{mime};base64,{data}" --> H["Append String"]
    B -- "EmbeddedResource" --> I["Placeholder String"]
    I --> J["Append String"]
    E & F & H & J --> K["Return List[Any]"]
```
Sources: [src/mcpo/utils/main.py:44-62]()

## Error Handling and Status Codes

MCPO maps MCP error codes to appropriate HTTP status codes through a predefined mapping system [src/mcpo/utils/main.py:26-32](). This ensures that MCP protocol errors are properly translated to HTTP semantics.

| MCP Error Code | HTTP Status | Description |
|---|---|---|
| `PARSE_ERROR` | 400 | Request parsing failed |
| `INVALID_REQUEST` | 400 | Malformed request |  
| `METHOD_NOT_FOUND` | 404 | Tool not found |
| `INVALID_PARAMS` | 422 | Parameter validation failed |
| `INTERNAL_ERROR` | 500 | Server-side error |

### Error Processing Logic
1. **Protocol Errors**: If the MCP server returns an error via the JSON-RPC layer, it is caught as an `McpError` and mapped via `MCP_ERROR_TO_HTTP_STATUS` [src/mcpo/utils/main.py:311-315](), [src/mcpo/utils/main.py:365-369]().
2. **Tool Execution Errors**: If the tool executes but the `CallToolResult.isError` flag is true, MCPO raises an `HTTPException` with status 500 [src/mcpo/utils/main.py:327-331](), [src/mcpo/utils/main.py:382-386]().
3. **Connection Failures**: If the underlying transport (e.g., a subprocess or SSE stream) is closed, MCPO catches `ClosedResourceError` or `ConnectionError` and attempts to trigger a session reconnection [src/mcpo/utils/main.py:316-321](), [src/mcpo/utils/main.py:370-375]().

Sources: [src/mcpo/utils/main.py:26-32](), [src/mcpo/utils/main.py:311-331](), [src/mcpo/utils/main.py:365-386]()

## Response Processing Flow

The complete response processing flow involves multiple layers, from the initial MCP tool call through to the final HTTP response returned to the client.

**Natural Language to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant C as "HTTP Client"
    participant H as "get_tool_handler (Closure)"
    participant S as "MCPConnectionManager"
    participant CS as "ClientSession"
    participant P as "process_tool_response"

    C->>H: POST /tools/{name}
    H->>S: get_session()
    S-->>H: ClientSession
    H->>CS: call_tool(name, arguments)
    CS-->>H: CallToolResult
    Note over H: Check result.isError
    H->>P: process_tool_response(result)
    P-->>H: List[Any]
    Note over H: Unwrap if single item
    H-->>C: 200 OK (JSON)
```
Sources: [src/mcpo/utils/main.py:285-332](), [src/mcpo/utils/main.py:341-387](), [src/mcpo/main.py:92-97]()

## Response Formatting and Structure

The final response formatting depends on the number of content items returned by the MCP tool. Single content items are unwrapped to provide a cleaner API, while multiple items are returned as arrays.

- **Single Item**: If `process_tool_response` returns a list of length 1, the handler returns `response_data[0]` [src/mcpo/utils/main.py:309](), [src/mcpo/utils/main.py:363]().
- **Multiple Items**: If the list length is greater than 1, the entire list is returned as a JSON array [src/mcpo/utils/main.py:307](), [src/mcpo/utils/main.py:361]().

## Integration with Tool Handlers

The response processing integrates tightly with the tool handler system, which manages the lifecycle of tool calls and provides consistent error handling across all dynamically generated endpoints.

### Parameterized vs Parameterless Tools
The system handles both tools that require parameters and those that don't, but both use the same response processing pipeline:
- **Parameterized tools**: Created by `make_endpoint_func()` [src/mcpo/utils/main.py:285-332]().
- **Parameterless tools**: Created by `make_endpoint_func_no_args()` [src/mcpo/utils/main.py:341-387]().

### Error Context Preservation
Tool handlers preserve error context by logging the full exception traceback [src/mcpo/utils/main.py:322](), [src/mcpo/utils/main.py:376]() while providing sanitized error messages to HTTP clients. This maintains security while enabling debugging.

**Exception Handling Logic**
```mermaid
flowchart TD
    A["Handler Call"] --> B["try...except block"]
    B -- "McpError" --> C["Map code to HTTP status"]
    B -- "ConnectionError" --> D["manager.reconnect()"]
    B -- "Exception" --> E["log.error(traceback)"]
    C & D & E --> F["raise HTTPException"]
    B -- "Success" --> G["process_tool_response"]
    G --> H["Unwrap single item"]
    H --> I["Return Response"]
```
Sources: [src/mcpo/utils/main.py:311-331](), [src/mcpo/utils/main.py:365-386]()

---

# Page: Error Handling & Status Codes

# Error Handling & Status Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



This document describes how MCPO handles errors from MCP servers, Python exceptions, and translates them into appropriate HTTP status codes and error responses. It covers the error handling pipeline, exception mapping, error response formats, and resilient connection management.

---

## Error Handling Architecture

MCPO implements a multi-layered error handling system that translates MCP protocol errors and Python exceptions into standardized HTTP error responses. The system ensures that clients receive meaningful error information while maintaining protocol consistency.

### System Error Translation Flow

```mermaid
graph TB
    subgraph "MCP Server Layer"
        MCPServer["MCP Server<br/>(stdio/SSE/HTTP)"]
        MCPError["MCP Protocol Error<br/>PARSE_ERROR, INVALID_REQUEST,<br/>METHOD_NOT_FOUND, INVALID_PARAMS,<br/>INTERNAL_ERROR"]
        ToolError["Tool Execution Error<br/>CallToolResult.isError=True"]
        ConnError["ClosedResourceError<br/>(Connection Drop)"]
    end
    
    subgraph "MCPO Translation Layer"
        SessionCall["session.call_tool()"]
        ResultCheck["Check result.isError"]
        ExceptionCatch["Exception Handlers"]
        
        ConnManager["MCPConnectionManager<br/>(Auto-Reconnect Logic)"]
        McpErrorHandler["McpError Handler<br/>main.py:339-351"]
        GenericHandler["Generic Exception Handler<br/>main.py:352-359"]
        ErrorResultHandler["Error Result Handler<br/>main.py:319-331"]
    end
    
    subgraph "HTTP Response Layer"
        StatusMapper["MCP_ERROR_TO_HTTP_STATUS<br/>main.py:26-32"]
        HTTPException["HTTPException<br/>with status_code & detail"]
        ErrorResponse["JSON Error Response<br/>{message, data}"]
    end
    
    MCPServer -->|"raises"| MCPError
    MCPServer -->|"returns"| ToolError
    MCPServer -->|"raises"| ConnError
    
    ConnError --> ConnManager
    ConnManager -->|"Retries"| SessionCall
    
    MCPError -->|"via session"| SessionCall
    ToolError -->|"via session"| SessionCall
    
    SessionCall --> ResultCheck
    SessionCall -->|"raises McpError"| ExceptionCatch
    SessionCall -->|"raises Exception"| ExceptionCatch
    
    ResultCheck -->|"isError=True"| ErrorResultHandler
    ExceptionCatch -->|"McpError"| McpErrorHandler
    ExceptionCatch -->|"Exception"| GenericHandler
    
    McpErrorHandler --> StatusMapper
    StatusMapper --> HTTPException
    
    ErrorResultHandler --> HTTPException
    GenericHandler --> HTTPException
    
    HTTPException --> ErrorResponse
```

**Sources:** [src/mcpo/utils/main.py:26-32](), [src/mcpo/utils/main.py:316-359](), [CHANGELOG.md:12-14]()

---

## MCP Error Code Mapping

MCPO maps MCP JSON-RPC error codes to HTTP status codes using the `MCP_ERROR_TO_HTTP_STATUS` dictionary. This ensures that protocol-level errors are correctly translated for HTTP clients.

### Error Code Translation Table

| MCP Error Code | Error Name | HTTP Status | Meaning |
|----------------|------------|-------------|---------|
| `-32700` | `PARSE_ERROR` | `400 Bad Request` | Invalid JSON received by the server |
| `-32600` | `INVALID_REQUEST` | `400 Bad Request` | JSON is not a valid Request object |
| `-32601` | `METHOD_NOT_FOUND` | `404 Not Found` | The method does not exist or is unavailable |
| `-32602` | `INVALID_PARAMS` | `422 Unprocessable Entity` | Invalid method parameters |
| `-32603` | `INTERNAL_ERROR` | `500 Internal Server Error` | Internal JSON-RPC error |

**Sources:** [src/mcpo/utils/main.py:9-17](), [src/mcpo/utils/main.py:26-32]()

---

## Exception Handling Flow

The `get_tool_handler()` function generates endpoint handlers with comprehensive exception handling. Since version 0.0.20, this architecture has been simplified to resolve sessions from the request app state at call time, enabling reconnect-aware execution.

### Tool Handler Exception Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "tool_handler<br/>(main.py:295-361)"
    participant ConnMan as "MCPConnectionManager"
    participant MCP as "MCP Server"
    
    Client->>Handler: POST request
    Handler->>ConnMan: get_session(server_name)
    Handler->>ConnMan: call_tool(endpoint_name, args)
    
    alt Connection Drops (ClosedResourceError)
        ConnMan->>ConnMan: reconnect()
        ConnMan->>MCP: retry call_tool()
    end

    alt MCP raises McpError
        ConnMan--xHandler: McpError exception
        Handler->>Handler: status = MCP_ERROR_TO_HTTP_STATUS.get(code, 500)
        Handler-->>Client: HTTPException(status_code, detail)
    else Tool returns isError=True
        ConnMan-->>Handler: CallToolResult (isError=True)
        Handler-->>Client: HTTPException(500, {message})
    else Success
        ConnMan-->>Handler: CallToolResult (isError=False)
        Handler-->>Client: JSON response
    end
```

**Sources:** [src/mcpo/utils/main.py:292-361](), [CHANGELOG.md:12-14](), [CHANGELOG.md:18-19]()

### Exception Handler Implementation

The tool handler implements three distinct exception paths:

**1. McpError Exception Handler** (Lines 339-351, 410-423):
- Catches `McpError` exceptions from the MCP SDK.
- Extracts `e.error.code` to look up HTTP status code from `MCP_ERROR_TO_HTTP_STATUS`. [src/mcpo/utils/main.py:343]()
- Includes `e.error.message` and optional `e.error.data` in response. [src/mcpo/utils/main.py:346-350]()
- Logs full traceback for debugging via `traceback.format_exc()`. [src/mcpo/utils/main.py:341]()

**2. Generic Exception Handler** (Lines 352-359, 424-431):
- Catches all other Python exceptions.
- Returns `500 Internal Server Error`.
- Logs full traceback to the system logger. [src/mcpo/utils/main.py:353-355]()

**3. Error Result Handler** (Lines 319-331, 393-402):
- Checks `result.isError` flag on successful call completion. [src/mcpo/utils/main.py:319]()
- Extracts error message from `result.content[0].text`. [src/mcpo/utils/main.py:321-326]()
- Always returns `500` status code for tool-level execution failures.

**Sources:** [src/mcpo/utils/main.py:316-361](), [src/mcpo/utils/main.py:388-431]()

---

## Resilient Connection Handling

Introduced in version 0.0.20, the `MCPConnectionManager` provides automatic recovery for connection-level errors.

### Auto-Reconnect Logic
When a tool call encounters a `ClosedResourceError` (typically from a dropped stdio pipe or timed-out SSE connection), the system:
1. Catches the error within the connection manager.
2. Automatically re-establishes the transport and session.
3. Retries the original tool call transparently.

This eliminates manual restarts for intermittent server disconnects.

**Sources:** [src/mcpo/utils/main.py:6](), [CHANGELOG.md:12-14]()

---

## Error Response Format

MCPO returns structured JSON error responses following a consistent format.

### Response Structure

```json
{
  "detail": {
    "message": "Error description",
    "data": {
      "key": "value"
    }
  }
}
```

### Error Detail Construction

```mermaid
graph TB
    subgraph "Error Processing Logic"
        McpErr["McpError Exception"]
        ErrResult["result.isError = True"]
        GenExc["Generic Exception"]
    end
    
    subgraph "Detail Builder"
        BuildMcp["detail = {message, data}"]
        BuildRes["detail = {message}"]
        BuildGen["detail = {message: 'Unexpected error', error: str(e)}"]
    end
    
    McpErr --> BuildMcp
    ErrResult --> BuildRes
    GenExc --> BuildGen
    
    BuildMcp --> Final["HTTPException(status, detail)"]
    BuildRes --> Final
    BuildGen --> Final
```

**Sources:** [src/mcpo/utils/main.py:319-331](), [src/mcpo/utils/main.py:339-359]()

---

## Logging and Debugging

MCPO provides comprehensive logging for error scenarios to aid in monitoring.

### Logging Levels

| Log Level | Scenario | Code Reference |
|-----------|----------|----------------|
| `INFO` | MCP error caught with traceback | [src/mcpo/utils/main.py:340-342]() |
| `INFO` | Unexpected error caught | [src/mcpo/utils/main.py:353-355]() |
| `ERROR` | `asyncio.CancelledError` during startup | [CHANGELOG.md:23-25]() |

### Stacktrace Propagation
Since version 0.0.15, when a connected MCP server raises an internal error, MCPO displays the detailed stacktrace from the tool directly in the logs, facilitating debugging of complex agentic flows.

**Sources:** [src/mcpo/utils/main.py:340-342](), [CHANGELOG.md:82-83]()

---

## Implementation Details

### Default Status Codes
When an MCP error code is not found in the mapping, MCPO defaults to `500`:
`status_code = MCP_ERROR_TO_HTTP_STATUS.get(e.error.code, 500)` [src/mcpo/utils/main.py:343]()

### Lifecycle Guarding
During hot reloads, the system guards against `asyncio.CancelledError` and checks for the presence of async context managers before awaiting sub-app lifespan startup, preventing silent crashes during dynamic reconfiguration.

**Sources:** [CHANGELOG.md:19-20](), [CHANGELOG.md:23-25]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides essential information for developers and contributors working on the MCPO codebase itself. It covers development environment setup, project structure, build system configuration, and code organization patterns.

## Development Environment Overview

MCPO is built using modern Python development practices with a focus on type safety, async programming, and dynamic code generation. The development environment requires Python 3.11+ and uses standard Python tooling with a preference for `uv`.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Development Tools"
        Python["Python 3.11+"]
        Pytest["pytest + pytest-asyncio"]
        Hatchling["hatchling build backend"]
        Typer["typer CLI framework"]
    end
    
    subgraph "Core Dependencies"
        FastAPI["FastAPI web framework"]
        MCP["mcp + mcp[cli]"]
        Pydantic["Pydantic v2 models"]
        Uvicorn["Uvicorn ASGI server"]
    end
    
    subgraph "Development Workflow"
        PyProject["pyproject.toml config"]
        DevGroup["dev dependency group"]
        Scripts["project.scripts.mcpo"]
        UV["uv package manager"]
    end
    
    Python --> FastAPI
    Python --> MCP
    Python --> Pydantic
    FastAPI --> Uvicorn
    
    PyProject --> DevGroup
    PyProject --> Scripts
    DevGroup --> Pytest
    Scripts --> Typer
    
    UV --> PyProject
```

Sources: [pyproject.toml:1-36](), [uv.lock:1-26]()

### Required Dependencies

The project uses a modern Python build system with clearly defined dependency groups. Runtime dependencies are kept lean to ensure the proxy remains lightweight.

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Core Runtime | `fastapi>=0.115.12`, `mcp>=1.17.0`, `pydantic>=2.11.1` | Web framework, MCP protocol, data validation |
| CLI & Server | `typer>=0.15.2`, `uvicorn>=0.34.0`, `click>=8.1.8` | Command-line interface and ASGI server |
| Security | `passlib[bcrypt]>=1.7.4`, `pyjwt[crypto]>=2.10.1` | Authentication and JWT handling |
| Configuration | `python-dotenv>=1.1.0`, `watchdog>=4.0.0` | Environment management and file monitoring |
| Development | `pytest>=8.3.5`, `pytest-asyncio>=0.23.0` | Testing framework for async code |

Sources: [pyproject.toml:10-35]()

## Project Structure and Code Architecture

MCPO's architecture centers around dynamic code generation and proxy functionality. The system transforms MCP tool definitions into FastAPI endpoints at runtime. For a deep dive into how the files are organized, see [Project Structure](#7.1).

### Code Organization Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_Entry["mcpo:app"]
        MainInit["mcpo/__init__.py"]
    end
    
    subgraph "Core Application"
        MainApp["mcpo/main.py FastAPI"]
        UtilsMain["mcpo/utils/main.py"]
        UtilsAuth["mcpo/utils/auth.py"]
    end
    
    subgraph "Dynamic Components"
        ModelGeneration["_process_schema_property()"]
        EndpointGeneration["create_fastapi_endpoint()"]
        ModelCache["_model_cache global dict"]
        ResponseProcessor["process_tool_response()"]
    end
    
    subgraph "Configuration System"
        ConfigWatcher["ConfigWatcher class"]
        HotReload["reload_config_file()"]
        EnvLoader["python-dotenv integration"]
    end
    
    CLI_Entry --> MainInit
    MainInit --> MainApp
    MainApp --> UtilsMain
    MainApp --> UtilsAuth
    
    UtilsMain --> ModelGeneration
    UtilsMain --> EndpointGeneration
    ModelGeneration --> ModelCache
    EndpointGeneration --> ResponseProcessor
    
    MainApp --> ConfigWatcher
    ConfigWatcher --> HotReload
    ConfigWatcher --> EnvLoader
```

Sources: [pyproject.toml:24-25]()

## Build System and Testing

The project uses the `hatchling` build backend and leverages `uv` for lightning-fast dependency resolution and environment management. For details on the build pipeline, see [Dependencies & Build System](#7.3).

### Build System Architecture

```mermaid
graph LR
    subgraph "Build Configuration"
        PyProjectToml["pyproject.toml"]
        ProjectSection["[project] metadata"]
        ScriptsSection["[project.scripts]"]
        BuildSection["[build-system]"]
    end
    
    subgraph "Build Backend"
        Hatchling["hatchling.build"]
        Requirements["hatchling requirement"]
    end
    
    subgraph "Distribution"
        WheelPackage["Built wheel package"]
        EntryPoint["mcpo CLI command"]
    end
    
    PyProjectToml --> ProjectSection
    PyProjectToml --> ScriptsSection  
    PyProjectToml --> BuildSection
    
    BuildSection --> Hatchling
    BuildSection --> Requirements
    ScriptsSection --> EntryPoint
    
    Hatchling --> WheelPackage
    EntryPoint --> WheelPackage
```

Sources: [pyproject.toml:24-29]()

Testing is handled via `pytest` with a focus on asynchronous execution to mirror the real-world behavior of MCP servers. For information on how to run and write tests, see [Testing](#7.2).

## Contributing Workflow

MCPO follows modern Python development practices with emphasis on async testing and dynamic code generation testing. All contributions should target the `dev` branch and follow the Conventional Commits specification. For the full process, see [Contributing Guide](#7.4).

### Development Workflow Process

```mermaid
flowchart TD
    subgraph "Code Development"
        FeatureBranch["Feature Branch Creation"]
        CodeChanges["Code Implementation"]
        LocalTesting["Local pytest Execution"]
    end
    
    subgraph "Pull Request Process"
        PRCreation["PR Creation"]
        DevBranch["Target: dev branch"]
        PrefixCheck["Title Prefix Validation"]
    end
    
    subgraph "PR Requirements"
        DescriptionCheck["Concise Description"]
        ChangelogEntry["Changelog Entry"]
        DependencyCheck["Dependency Updates"]
        TestValidation["Test Coverage"]
        SelfReview["Code Self-Review"]
    end
    
    FeatureBranch --> CodeChanges
    CodeChanges --> LocalTesting
    LocalTesting --> PRCreation
    
    PRCreation --> DevBranch
    PRCreation --> PrefixCheck
    PRCreation --> DescriptionCheck
    PRCreation --> ChangelogEntry
    PRCreation --> DependencyCheck
    PRCreation --> TestValidation
    PRCreation --> SelfReview
```

Sources: [pyproject.toml:31-35]()

## Code Organization Principles

MCPO's codebase is organized around several key principles that developers should follow:

1.  **Async-First Design**: All MCP interactions use async/await patterns.
2.  **Type Safety**: Extensive use of Pydantic for runtime type validation.
3.  **Dynamic Generation**: Runtime creation of models and endpoints based on MCP schemas.
4.  **Modular Architecture**: Clear separation between core app, utilities, and generated components.
5.  **Configuration Flexibility**: Support for both CLI arguments and configuration files with hot-reload capability.

For a history of changes and version evolution, see [Changelog](#7.5). Licensing information can be found in [License](#7.6).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



This document provides a technical overview of the MCPO codebase organization, detailing the directory layout, key modules, core classes, and the data flow between components.

## Overview

MCPO is structured as a Python package that acts as a bridge between the Model Context Protocol (MCP) and OpenAPI. The codebase is organized around a FastAPI core that dynamically generates endpoints based on MCP tool definitions. It utilizes a modular utility system for authentication, schema processing, and connection management.

## Directory Structure

**High-Level Directory Layout**
```mermaid
graph TD
    root["Repository Root"] --> src["src/"]
    root --> github[".github/"]
    root --> pyproject["pyproject.toml"]
    root --> readme["README.md"]
    
    src --> mcpo_pkg["mcpo/"]
    
    mcpo_pkg --> init["__init__.py<br/>CLI Entry Point"]
    mcpo_pkg --> main_py["main.py<br/>Core Application Logic"]
    mcpo_pkg --> utils_dir["utils/"]
    
    utils_dir --> utils_main["main.py<br/>Schema & Tool Processing"]
    utils_dir --> auth_py["auth.py<br/>Authentication Middleware"]
    utils_dir --> config_watcher["config_watcher.py<br/>Hot Reload Logic"]
    utils_dir --> headers_py["headers.py<br/>Header Management"]
    utils_dir --> oauth_py["oauth.py<br/>OAuth Provider Factory"]
    
    github --> workflows[".github/workflows/"]
    github --> templates["ISSUE_TEMPLATE/"]

    style mcpo_pkg stroke-width:2px
    style utils_dir stroke-width:2px
```

### Directory Descriptions

| Directory/File | Purpose |
|----------------|---------|
| `src/mcpo/` | Primary package source code. |
| `src/mcpo/__init__.py` | CLI entry point defined using `typer`. |
| `src/mcpo/main.py` | Contains the `MCPConnectionManager`, sub-application logic, and server lifespan management. |
| `src/mcpo/utils/` | Specialized logic for schema conversion, security, and configuration watching. |
| `pyproject.toml` | Project metadata, including dependencies like `fastapi`, `mcp`, and `pydantic`. |

Sources: [src/mcpo/main.py:1-31](), [pyproject.toml:1-25]()

## Core Modules

### Application Core: `src/mcpo/main.py`

This module manages the lifecycle of MCP connections and the generation of FastAPI routes.

#### MCPConnectionManager
The `MCPConnectionManager` class handles the stateful connection to MCP servers (stdio, SSE, or streamable-http) and provides transparent reconnection logic.

| Method | Purpose |
|--------|---------|
| `get_session()` | Retrieves the current `ClientSession` or opens a new one. [src/mcpo/main.py:92-96]() |
| `ensure_initialized()` | Ensures the MCP session has completed the `initialize` handshake. [src/mcpo/main.py:98-111]() |
| `reconnect()` | Closes the current session and establishes a fresh connection. [src/mcpo/main.py:113-118]() |
| `_create_client_context()` | Factory method for `stdio_client`, `sse_client`, or `streamablehttp_client`. [src/mcpo/main.py:165-186]() |

#### Application Lifecycle
The server uses a FastAPI `lifespan` context manager to initialize MCP clients and register tools as HTTP endpoints.

| Component | Purpose |
|-----------|---------|
| `create_sub_app()` | Generates a new FastAPI instance for a specific MCP server. [src/mcpo/main.py:121-194]() |
| `lifespan()` | Manages the startup (connecting to MCP) and shutdown (cleanup) of the app. [src/mcpo/main.py:419-582]() |
| `create_dynamic_endpoints()` | Iterates through `session.list_tools()` to mount POST routes. [src/mcpo/main.py:344-417]() |

Sources: [src/mcpo/main.py:56-187](), [src/mcpo/main.py:344-417](), [src/mcpo/main.py:419-582]()

### Utility Modules: `src/mcpo/utils/`

#### `utils/main.py` - Schema & Tool Processing
This module bridges the gap between MCP's JSON Schema definitions and FastAPI's Pydantic-based validation.

| Function | Purpose |
|----------|---------|
| `process_tool_response()` | Converts `CallToolResult` (Text, Image, or Resource) into a standard list format. [src/mcpo/utils/main.py:44-62]() |
| `_process_schema_property()` | A recursive processor that converts JSON Schema types into Pydantic-compatible type hints. [src/mcpo/utils/main.py:91-236]() |
| `get_tool_handler()` | Returns an async function that serves as the FastAPI route handler for a tool. [src/mcpo/utils/main.py:346-424]() |

**Schema to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (MCP Tool)"
        tool_name["Tool Name: 'get_weather'"]
        tool_desc["Description: 'Fetch weather'"]
        tool_schema["JSON Schema: {type: 'object', ...}"]
    end

    subgraph "Code Entity Space (MCPO Internal)"
        pydantic_model["Pydantic: 'FormModel'"]
        handler_fn["Function: 'get_tool_handler'"]
        fastapi_route["FastAPI: 'app.post('/get_weather')'"]
    end

    tool_schema -- "processed by" --> _process_schema_property
    _process_schema_property -- "creates" --> pydantic_model
    tool_name -- "path in" --> fastapi_route
    pydantic_model -- "validated in" --> handler_fn
```
Sources: [src/mcpo/utils/main.py:91-236](), [src/mcpo/utils/main.py:346-424]()

#### `utils/auth.py` - Security
Implements the `APIKeyMiddleware` to protect the proxy gateway. It supports Bearer tokens and Basic Auth.
Sources: [src/mcpo/utils/auth.py:1-85]()

## Data Flow & Execution

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant Client as "External HTTP Client"
    participant FastAPI as "FastAPI Route"
    participant Handler as "get_tool_handler"
    participant Manager as "MCPConnectionManager"
    participant MCP as "MCP Server (Stdio/SSE/HTTP)"

    Client->>FastAPI: POST /tools/my_tool {args}
    FastAPI->>Handler: Invoke with validated Pydantic model
    Handler->>Manager: get_session()
    Manager-->>Handler: ClientSession
    Handler->>MCP: session.call_tool("my_tool", arguments)
    MCP-->>Handler: CallToolResult
    Handler->>Handler: process_tool_response()
    Handler-->>Client: 200 OK [Content List]
```

### Response Processing
The `process_tool_response` function handles multiple content types from the MCP server:
1.  **TextContent**: Attempted JSON parsing, otherwise returned as string. [src/mcpo/utils/main.py:48-55]()
2.  **ImageContent**: Converted to base64 data URIs. [src/mcpo/utils/main.py:56-58]()
3.  **EmbeddedResource**: Currently flagged as not supported. [src/mcpo/utils/main.py:59-61]()

Sources: [src/mcpo/utils/main.py:44-62](), [src/mcpo/main.py:344-417]()

## Dependencies
The project relies on `uv` or `pip` for dependency management. Key requirements include:
- `fastapi`: Web framework.
- `mcp`: Official Python SDK for Model Context Protocol.
- `pydantic`: Data validation and settings management.
- `uvicorn`: ASGI server implementation.

Sources: [pyproject.toml:10-22]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/tests/__init__.py](src/mcpo/tests/__init__.py)
- [src/mcpo/tests/test_hot_reload.py](src/mcpo/tests/test_hot_reload.py)
- [src/mcpo/tests/test_main.py](src/mcpo/tests/test_main.py)
- [src/mcpo/utils/config_watcher.py](src/mcpo/utils/config_watcher.py)

</details>



This page covers MCPO's test suite organization, testing patterns, and methodologies for validating the dynamic endpoint generation and configuration management systems. The tests focus on ensuring reliable schema processing, model caching, configuration hot-reloading, and server validation functionality.

## Test Suite Organization

MCPO's test suite is organized into focused modules that test specific system components. The test structure mirrors the application's core functionality areas, specifically targeting the transformation of MCP schemas into Pydantic models and the lifecycle of configuration management.

### Code Entity Relationship Diagram

This diagram maps test files and functions to the specific internal code entities they validate.

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TestMain["test_main.py<br/>Dynamic Model Generation Tests"]
        TestHotReload["test_hot_reload.py<br/>Configuration Management Tests"]
    end
    
    subgraph "Core Functions Under Test"
        ProcessSchema["mcpo.utils.main._process_schema_property()<br/>Schema-to-Pydantic conversion"]
        LoadConfig["mcpo.main.load_config()<br/>Configuration file loading"]
        ValidateConfig["mcpo.main.validate_server_config()<br/>Server config validation"]
        ReloadHandler["mcpo.main.reload_config_handler()<br/>Hot-reload functionality"]
        ConfigWatcherEnt["mcpo.utils.config_watcher.ConfigWatcher<br/>File monitoring"]
    end
    
    subgraph "Internal State & Infrastructure"
        ModelCache["_model_cache<br/>Pydantic model caching"]
        TempFiles["tempfile.NamedTemporaryFile<br/>Config file testing"]
        AsyncMocks["unittest.mock.AsyncMock<br/>Async operation testing"]
    end
    
    TestMain --> ProcessSchema
    TestHotReload --> LoadConfig
    TestHotReload --> ValidateConfig
    TestHotReload --> ReloadHandler
    TestHotReload --> ConfigWatcherEnt
    
    ProcessSchema --> ModelCache
    LoadConfig --> TempFiles
    ReloadHandler --> AsyncMocks
```

**Sources**: [src/mcpo/tests/test_main.py:1-205](), [src/mcpo/tests/test_hot_reload.py:1-158](), [src/mcpo/utils/config_watcher.py:123-133]()

## Dynamic Model Generation Testing

The primary focus of MCPO's test suite is validating the dynamic Pydantic model generation from JSON schemas. These tests ensure that MCP tool schemas are correctly translated into FastAPI-compatible request/response models.

### Schema Processing Test Coverage

| Schema Type | Test Function | Purpose |
|-------------|---------------|---------|
| Simple Types | `test_process_simple_string_required` | String, integer, boolean, number, null type handling [src/mcpo/tests/test_main.py:18-76]() |
| Collections | `test_process_array_of_strings` | Array processing with typed items [src/mcpo/tests/test_main.py:89-98]() |
| Objects | `test_process_simple_object` | Object schema to Pydantic model conversion [src/mcpo/tests/test_main.py:111-136]() |
| Nested Objects | `test_process_nested_object` | Multi-level object nesting [src/mcpo/tests/test_main.py:138-169]() |
| Complex Arrays | `test_process_array_of_objects` | Arrays containing object schemas [src/mcpo/tests/test_main.py:171-196]() |
| Empty Objects | `test_process_empty_object` | Defaults to `Dict[str, Any]` [src/mcpo/tests/test_main.py:198-205]() |

### Model Generation Testing Workflow

```mermaid
sequenceDiagram
    participant Test as "test_main.py"
    participant ProcessSchema as "_process_schema_property()"
    participant ModelCache as "_model_cache"
    participant Pydantic as "pydantic.BaseModel"
    
    Test->>ProcessSchema: Call with JSON schema & property name
    ProcessSchema->>ModelCache: Check for cached model
    
    alt Model Not Cached
        ProcessSchema->>Pydantic: Generate via create_model()
        ProcessSchema->>ModelCache: Store generated model
    else Model Cached
        ModelCache->>ProcessSchema: Return cached model
    end
    
    ProcessSchema->>Test: Return (type, pydantic.fields.FieldInfo)
    Test->>Test: Assert result_type == expected_type
    Test->>Test: Assert result_field.default == expected_field.default
```

**Sources**: [src/mcpo/tests/test_main.py:18-205](), [src/mcpo/utils/main.py:5-5]()

### Test Fixtures and Cache Management

The test suite employs a fixture to ensure test isolation by resetting the global `_model_cache` used by the processing logic.

```python
@pytest.fixture(autouse=True)
def clear_model_cache():
    _model_cache.clear()
    yield
    _model_cache.clear()
```

This fixture ([src/mcpo/tests/test_main.py:11-15]()) ensures that the `_model_cache` ([src/mcpo/tests/test_main.py:8-8]()) is cleared before and after each test, preventing model pollution between test runs.

## Configuration Management Testing

MCPO's configuration system includes comprehensive testing for both static configuration loading and dynamic hot-reload functionality, specifically focusing on the validation logic in `mcpo.main`.

### Configuration Validation Testing

The `validate_server_config` function is tested against various valid and invalid scenarios to ensure the gateway only attempts to connect to properly defined MCP servers.

| Test Case | Function | Validation Target |
|-----------|----------|------------------|
| stdio Config | `test_validate_server_config_stdio` | `command` and `args` presence [src/mcpo/tests/test_hot_reload.py:12-16]() |
| SSE Config | `test_validate_server_config_sse` | `type: sse` and `url` presence [src/mcpo/tests/test_hot_reload.py:19-23]() |
| Invalid Config | `test_validate_server_config_invalid` | Missing required fields raises `ValueError` [src/mcpo/tests/test_hot_reload.py:26-32]() |
| Disabled Tools | `test_validate_server_config_disabled_tools_valid` | `disabledTools` must be a list [src/mcpo/tests/test_hot_reload.py:45-55]() |

### Hot-Reload Testing Architecture

The hot-reload tests verify that `reload_config_handler` correctly updates the `FastAPI.state` and mounts new sub-applications without a full process restart.

```mermaid
graph TB
    subgraph "Hot-Reload Test Components"
        TestReload["test_reload_config_handler()"]
        MockApp["FastAPI Instance (app)"]
        MockSubApp["mock_create_sub_app()"]
    end
    
    subgraph "Execution Flow"
        CallReload["reload_config_handler(app, new_config)"]
        UpdateState["app.state.config_data = new_config"]
        MountApp["app.mount('/new_server', sub_app)"]
    end
    
    TestReload --> CallReload
    CallReload --> UpdateState
    CallReload --> MockSubApp
    CallReload --> MountApp
```

**Sources**: [src/mcpo/tests/test_hot_reload.py:104-140](), [src/mcpo/main.py:9-9]()

## Configuration File Testing Patterns

The test suite uses `tempfile.NamedTemporaryFile` to simulate disk-based configuration changes.

```python
with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
    json.dump(config_data, f)
    config_path = f.name
```

This pattern ([src/mcpo/tests/test_hot_reload.py:64-67]()) is used in `test_load_config_valid` and `test_config_watcher_initialization` to ensure the `ConfigWatcher` ([src/mcpo/utils/config_watcher.py:123-133]()) can correctly resolve and monitor file paths.

### Error Condition Testing

The test suite validates that the system handles malformed configuration files gracefully:
- **Invalid JSON**: `test_load_config_invalid_json` ensures `json.JSONDecodeError` is raised [src/mcpo/tests/test_hot_reload.py:75-85]().
- **Missing Sections**: `test_load_config_missing_servers` ensures a `ValueError` is raised if `mcpServers` is absent [src/mcpo/tests/test_hot_reload.py:88-101]().

## Async Testing Patterns

MCPO uses `pytest-asyncio` to test the non-blocking configuration reload system. The `reload_config_handler` is an `async` function that requires a running event loop to interact with FastAPI's mounting system.

```python
@pytest.mark.asyncio
async def test_reload_config_handler():
    # ... setup mock app state ...
    await reload_config_handler(app, new_config)
    assert app.state.config_data == new_config
```

The `ConfigWatcher` also uses `asyncio.run_coroutine_threadsafe` to bridge the `watchdog` library's thread-based events back into the FastAPI main event loop ([src/mcpo/utils/config_watcher.py:95-97]()).

**Sources**: [src/mcpo/tests/test_hot_reload.py:104-140](), [src/mcpo/utils/config_watcher.py:123-158]()

---

# Page: Dependencies & Build System

# Dependencies & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents MCPO's dependency management approach, build system configuration, and the role of each dependency in the codebase. It covers the package structure defined in `pyproject.toml`, dependency resolution via `uv`, and the build process using Hatchling.

For information about the actual project structure and module organization, see [Project Structure](#7.1). For deployment-specific considerations, see [Docker Deployment](#5.1).

---

## Dependency Management Strategy

MCPO uses **uv** as its primary dependency management tool, which provides fast, reliable dependency resolution and lock file management. The project configuration follows PEP 621 standards via `pyproject.toml`, with exact dependency versions tracked in `uv.lock`.

**Sources:** [pyproject.toml:1-36](), [uv.lock:1-60]()

### Package Metadata

```toml
[project]
name = "mcpo"
version = "0.0.20"
description = "A simple, secure MCP-to-OpenAPI proxy server"
requires-python = ">=3.11"
```

The project requires **Python 3.11 or higher**, leveraging modern Python features like improved asyncio support and better type hinting capabilities. The current version is tracked as `0.0.20`.

**Sources:** [pyproject.toml:1-9]()

---

## Build System Configuration

MCPO uses **Hatchling** as its build backend, a modern, standards-compliant Python packaging tool.

### Build Artifact Generation
```mermaid
graph LR
    subgraph "Build_Configuration"
        PyProject["pyproject.toml<br/>[build-system]"]
        Hatchling["hatchling<br/>Build Backend"]
        SourceCode["src/mcpo/<br/>Source Code"]
    end
    
    subgraph "Build_Artifacts"
        Wheel["mcpo-*.whl<br/>Wheel Distribution"]
        Tarball["mcpo-*.tar.gz<br/>Source Distribution"]
    end
    
    PyProject -->|"requires"| Hatchling
    Hatchling -->|"packages"| SourceCode
    Hatchling -->|"builds"| Wheel
    Hatchling -->|"builds"| Tarball
    
    Wheel -->|"pip install"| Installed["Installed Package"]
    Tarball -->|"pip install"| Installed
```

The build system configuration is minimal:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Hatchling automatically discovers Python packages in the standard `src/` layout and handles wheel and source distribution creation.

**Sources:** [pyproject.toml:27-29]()

---

## Core Runtime Dependencies

The following diagram maps MCPO's runtime dependencies to their functional roles within the system architecture:

### Functional Dependency Mapping
```mermaid
graph TB
    subgraph "Runtime_Dependencies"
        CLI_Layer["CLI Layer"]
        Web_Layer["Web Framework Layer"]
        MCP_Layer["MCP Integration Layer"]
        Auth_Layer["Security & Auth Layer"]
        Config_Layer["Configuration Layer"]
        Server_Layer["ASGI Server Layer"]
        Watch_Layer["File Watching Layer"]
    end
    
    CLI_Layer --> click["click>=8.1.8<br/>Core CLI utilities"]
    CLI_Layer --> typer["typer>=0.15.2<br/>CLI interface builder"]
    
    Web_Layer --> fastapi["fastapi>=0.115.12<br/>Web framework"]
    Web_Layer --> pydantic["pydantic>=2.11.1<br/>Data validation"]
    
    MCP_Layer --> mcp["mcp>=1.17.0<br/>MCP SDK"]
    MCP_Layer --> mcp_cli["mcp[cli]>=1.17.0<br/>MCP CLI extras"]
    
    Auth_Layer --> passlib["passlib[bcrypt]>=1.7.4<br/>Password hashing"]
    Auth_Layer --> pyjwt["pyjwt[crypto]>=2.10.1<br/>JWT handling"]
    
    Config_Layer --> dotenv["python-dotenv>=1.1.0<br/>Environment loading"]
    
    Server_Layer --> uvicorn["uvicorn>=0.34.0<br/>ASGI server"]
    
    Watch_Layer --> watchdog["watchdog>=4.0.0<br/>File system events"]
```

### Detailed Dependency Roles

| Dependency | Version Constraint | Purpose | Key Features Used |
|------------|-------------------|---------|-------------------|
| **click** | >=8.1.8 | Core CLI framework | Command decoration, parameter handling |
| **fastapi** | >=0.115.12 | Web framework | Async routes, dependency injection, OpenAPI generation |
| **mcp** | >=1.17.0 | MCP SDK | `ClientSession`, stdio/SSE/HTTP transports |
| **mcp[cli]** | >=1.17.0 | MCP CLI extras | Additional CLI utilities for MCP operations |
| **passlib[bcrypt]** | >=1.7.4 | Password hashing | API key hashing, bcrypt support |
| **pydantic** | >=2.11.1 | Data validation | Dynamic model creation, schema validation |
| **pyjwt[crypto]** | >=2.10.1 | JWT operations | OAuth token handling, cryptographic signatures |
| **python-dotenv** | >=1.1.0 | Environment config | `.env` file loading |
| **typer** | >=0.15.2 | CLI builder | Type-hint-based CLI generation |
| **uvicorn** | >=0.34.0 | ASGI server | Production-ready async HTTP server |
| **watchdog** | >=4.0.0 | File watching | Hot-reload for config changes |

**Sources:** [pyproject.toml:10-22]()

### Transitive Dependencies

The lock file tracks all transitive dependencies. Key transitive dependencies include:

- **anyio**: Cross-platform async I/O [uv.lock:15-26]()
- **attrs**: Classes without boilerplate [uv.lock:29-35]()
- **bcrypt**: Password hashing implementation [uv.lock:38-60]()
- **idna**: Internationalized Domain Names in Applications [uv.lock:19-19]()
- **sniffio**: Detect which async library is running [uv.lock:20-20]()

**Sources:** [uv.lock:1-60]()

---

## Development Dependencies

Development dependencies are defined in a separate `[dependency-groups]` section:

```toml
[dependency-groups]
dev = [
    "pytest>=8.3.5",
    "pytest-asyncio>=0.23.0",
]
```

### Testing Stack
```mermaid
graph LR
    subgraph "Development_Workflow"
        Tests["Test Suite"]
        AsyncTests["Async Tests"]
    end
    
    subgraph "Dev_Dependencies"
        pytest["pytest>=8.3.5<br/>Testing framework"]
        pytest_asyncio["pytest-asyncio>=0.23.0<br/>Async test support"]
    end
    
    Tests --> pytest
    AsyncTests --> pytest
    AsyncTests --> pytest_asyncio
    
    pytest --> TestRunner["Test Execution"]
    pytest_asyncio --> TestRunner
```

### Testing Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| **pytest** | >=8.3.5 | Core testing framework with fixtures, assertions, and test discovery |
| **pytest-asyncio** | >=0.23.0 | Enables `async def` test functions and fixtures for testing async code |

**Sources:** [pyproject.toml:31-35]()

---

## Entry Points and Scripts

MCPO defines a single console script entry point in `pyproject.toml`:

```toml
[project.scripts]
mcpo = "mcpo:app"
```

This creates the `mcpo` command-line executable that invokes the `app` object from the `mcpo` package root. The `app` object is a `typer.Typer` application that serves as the main CLI entry point.

### CLI Execution Flow
```mermaid
graph LR
    CLI_Command["$ mcpo<br/>Command invocation"]
    EntryPoint["mcpo:app<br/>Entry point in pyproject.toml"]
    TyperApp["app = typer.Typer()<br/>in mcpo package"]
    MainFunc["main() function<br/>CLI command handler"]
    
    CLI_Command --> EntryPoint
    EntryPoint --> TyperApp
    TyperApp --> MainFunc
    MainFunc --> FastAPIApp["FastAPI application startup"]
```

**Sources:** [pyproject.toml:24-25]()

---

## Dependency Resolution with uv

The `uv.lock` file contains a complete, reproducible snapshot of the dependency tree. 

### Lock File Architecture
```mermaid
graph TB
    subgraph "uv.lock_Structure"
        Meta["Metadata<br/>version: 1<br/>revision: 2<br/>requires-python: >=3.11"]
        
        Packages["Package Entries<br/>[[package]]"]
        
        Direct["Direct Dependencies<br/>From pyproject.toml"]
        Transitive["Transitive Dependencies<br/>Auto-resolved"]
    end
    
    Meta --> Packages
    Packages --> Direct
    Packages --> Transitive
    
    Direct --> Example1["name: fastapi<br/>version: 0.115.12"]
    Direct --> Example2["name: mcp<br/>version: 1.17.0"]
    
    Transitive --> Example3["name: anyio<br/>version: 4.9.0"]
    Transitive --> Example4["name: annotated-types<br/>version: 0.7.0"]
```

### Platform-Specific Resolution

The lock file includes platform-specific wheel URLs for binary dependencies to ensure deterministic installations across environments. For example, `bcrypt` includes wheels for `macosx_10_12_universal2`, `manylinux_2_17_aarch64`, and `win_amd64`.

**Sources:** [uv.lock:1-60]()

---

## Optional Dependencies and Extras

Several dependencies are installed with extras to enable additional features:

*   **mcp[cli]**: The MCP SDK with CLI utilities for interacting with MCP servers from the command line.
*   **passlib[bcrypt]**: Password hashing with bcrypt support, pulling in the `bcrypt` package for secure API key storage.
*   **pyjwt[crypto]**: JWT handling with cryptographic support via the `cryptography` package for OAuth flow signatures.

**Sources:** [pyproject.toml:14-17]()

---

## Build and Packaging Workflow

### Distribution Pipeline
```mermaid
graph TB
    Source["Source Code<br/>src/mcpo/"]
    Config["pyproject.toml<br/>Package metadata"]
    Lock["uv.lock<br/>Dependency snapshot"]
    
    Build["Build Process<br/>hatchling build"]
    
    Wheel["Wheel Distribution<br/>mcpo-0.0.20-py3-none-any.whl"]
    Sdist["Source Distribution<br/>mcpo-0.0.20.tar.gz"]
    
    PyPI["PyPI Registry<br/>pip install mcpo"]
    LocalInstall["Local Install<br/>pip install -e ."]
    
    Source --> Build
    Config --> Build
    Build --> Wheel
    Build --> Sdist
    
    Wheel --> PyPI
    Sdist --> PyPI
    
    Source --> LocalInstall
    Config --> LocalInstall
    Lock --> LocalInstall
```

**Build Commands:**

```bash
# Build wheel and source distribution
uv build

# Install in development mode
uv pip install -e .
```

**Sources:** [pyproject.toml:27-29]()

---

## Summary

MCPO's dependency management is built on modern tooling (uv) and standard compliance (PEP 621). The use of `uv.lock` ensures complete reproducibility of the dependency tree, including platform-specific binaries for critical security components like `bcrypt`. The build system utilizes `hatchling` to generate standardized Python distributions from the metadata defined in `pyproject.toml`.

**Sources:** [pyproject.toml:1-36](), [uv.lock:1-60]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)

</details>



This guide explains how to contribute to MCPO, including how to report bugs, request features, and submit code changes. It covers the project's contribution workflow, pull request requirements, and community guidelines.

For information about the project structure and codebase organization, see [Project Structure](#7.1). For testing procedures, see [Testing](#7.2).

---

## Scope and Purpose

This document covers:
- Issue reporting procedures (bug reports and feature requests)
- Pull request submission process and requirements
- Code review expectations and checklist
- Changelog format and requirements
- Community collaboration guidelines

This guide does not cover development environment setup or testing procedures, which are documented in [Testing](#7.2) and [Dependencies & Build System](#7.3).

---

## Contribution Workflow Overview

The MCPO project follows a standard GitHub-based contribution workflow with specific requirements for issue templates, pull request structure, and changelog entries.

### Contribution Process Flow

```mermaid
graph TD
    Start["Identify Issue or Feature"]
    
    CheckExisting["Check Existing Issues/Discussions<br/>.github/ISSUE_TEMPLATE/"]
    
    CreateIssue["Create Issue<br/>bug_report.yaml or<br/>feature_request.yaml"]
    
    StartDiscussion["Start Discussion<br/>if uncertain"]
    
    ForkRepo["Fork Repository"]
    
    CreateBranch["Create Feature Branch<br/>from 'dev' branch"]
    
    MakeChanges["Make Code Changes"]
    
    WriteTests["Write/Update Tests"]
    
    UpdateDocs["Update Documentation"]
    
    SelfReview["Perform Self-Review"]
    
    CreatePR["Create Pull Request<br/>using pull_request_template.md"]
    
    FillChangelog["Fill Changelog Entry<br/>Keep a Changelog format"]
    
    CIChecks["CI/CD Pipeline Runs<br/>Tests, Linting, Build"]
    
    CodeReview["Code Review by Maintainers"]
    
    AddressComments["Address Review Comments"]
    
    Approved["PR Approved"]
    
    MergeToDev["Merge to 'dev' Branch"]
    
    End["Changes Integrated"]
    
    Start --> CheckExisting
    CheckExisting -->|Found Similar| StartDiscussion
    CheckExisting -->|Not Found| CreateIssue
    StartDiscussion -->|Proceed| CreateIssue
    CreateIssue --> ForkRepo
    ForkRepo --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> WriteTests
    WriteTests --> UpdateDocs
    UpdateDocs --> SelfReview
    SelfReview --> CreatePR
    CreatePR --> FillChangelog
    FillChangelog --> CIChecks
    CIChecks -->|Failed| AddressComments
    CIChecks -->|Passed| CodeReview
    CodeReview -->|Changes Requested| AddressComments
    AddressComments --> CIChecks
    CodeReview -->|Approved| Approved
    Approved --> MergeToDev
    MergeToDev --> End
```

**Sources:** [.github/pull_request_template.md:1-70]()

---

## Before Contributing

### Check Existing Issues and Discussions

Before creating a new issue or pull request, contributors must:

1. **Search existing issues**: Check [GitHub Issues](https://github.com/open-webui/mcpo/issues) for similar bug reports or feature requests. [.github/ISSUE_TEMPLATE/bug_report.yaml:14-14](), [.github/ISSUE_TEMPLATE/feature_request.yaml:11-11]()
2. **Review discussions**: Check [GitHub Discussions](https://github.com/open-webui/mcpo/discussions) for ongoing conversations. [.github/ISSUE_TEMPLATE/bug_report.yaml:14-14](), [.github/ISSUE_TEMPLATE/feature_request.yaml:11-11]()
3. **Start a discussion if uncertain**: If unsure whether something is a bug or feature, start a discussion first to help the maintainers focus efficiently. [.github/ISSUE_TEMPLATE/bug_report.yaml:14-14](), [.github/ISSUE_TEMPLATE/feature_request.yaml:12-13]()

This helps avoid duplicate work and ensures efficient use of maintainer time.

### Project Context and Expectations

MCPO is a **volunteer-driven project** with the following characteristics:

| Aspect | Details |
|--------|---------|
| **Maintenance Model** | Single maintainer with volunteer contributors. [.github/ISSUE_TEMPLATE/bug_report.yaml:16-16](), [.github/ISSUE_TEMPLATE/feature_request.yaml:20-20]() |
| **Contributor Availability** | Contributors have full-time jobs outside this project. [.github/ISSUE_TEMPLATE/bug_report.yaml:16-16](), [.github/ISSUE_TEMPLATE/feature_request.yaml:21-21]() |
| **Collaboration Style** | Constructive and respectful communication required. [.github/ISSUE_TEMPLATE/bug_report.yaml:16-16](), [.github/ISSUE_TEMPLATE/feature_request.yaml:15-16]() |
| **Self-Service Encouraged** | Contributors are encouraged to submit PRs or fork the project. [.github/ISSUE_TEMPLATE/bug_report.yaml:18-18](), [.github/ISSUE_TEMPLATE/feature_request.yaml:27-27]() |
| **Burnout Prevention** | Project actively works to prevent contributor burnout. [.github/ISSUE_TEMPLATE/bug_report.yaml:18-18](), [.github/ISSUE_TEMPLATE/feature_request.yaml:27-27]() |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:14-20](), [.github/ISSUE_TEMPLATE/feature_request.yaml:9-31]()

---

## Issue Creation Process

### Bug Reports

Bug reports use the structured template at [.github/ISSUE_TEMPLATE/bug_report.yaml:1-134]().

#### Required Information

```mermaid
graph LR
    BugReport["Bug Report<br/>bug_report.yaml"]
    
    Checkboxes["Pre-submission Checks<br/>- Searched existing issues<br/>- Using latest version"]
    
    VersionInfo["Version Information<br/>- mcpo version<br/>- Open WebUI version<br/>- Operating system<br/>- Browser"]
    
    Confirmation["Confirmation Checkboxes<br/>- Read README.md<br/>- Using latest versions<br/>- Included console logs<br/>- Included Docker logs<br/>- Detailed repro steps"]
    
    Description["Issue Description<br/>- Expected behavior<br/>- Actual behavior<br/>- Reproduction steps<br/>- Logs & screenshots"]
    
    BugReport --> Checkboxes
    BugReport --> VersionInfo
    BugReport --> Confirmation
    BugReport --> Description
```

#### Bug Report Template Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `issue-check` | Checkboxes | Yes | Confirmation of search and version check. [.github/ISSUE_TEMPLATE/bug_report.yaml:23-31]() |
| `mcpo-version` | Input | Yes | Specific version (e.g., v0.3.11). [.github/ISSUE_TEMPLATE/bug_report.yaml:33-40]() |
| `open-webui-version` | Input | No | Open WebUI version if applicable. [.github/ISSUE_TEMPLATE/bug_report.yaml:41-48]() |
| `operating-system` | Input | Yes | OS and version (e.g., Ubuntu 22.04). [.github/ISSUE_TEMPLATE/bug_report.yaml:49-56]() |
| `browser` | Input | No | Browser and version if applicable. [.github/ISSUE_TEMPLATE/bug_report.yaml:57-64]() |
| `confirmation` | Checkboxes | Yes | Prerequisites checklist including logs and repro steps. [.github/ISSUE_TEMPLATE/bug_report.yaml:65-81]() |
| `expected-behavior` | Textarea | Yes | What should have happened. [.github/ISSUE_TEMPLATE/bug_report.yaml:82-89]() |
| `actual-behavior` | Textarea | Yes | What actually happened. [.github/ISSUE_TEMPLATE/bug_report.yaml:90-97]() |
| `reproduction-steps` | Textarea | Yes | Step-by-step instructions. [.github/ISSUE_TEMPLATE/bug_report.yaml:98-110]() |
| `logs-screenshots` | Textarea | Yes | Browser console logs, Docker logs, errors. [.github/ISSUE_TEMPLATE/bug_report.yaml:111-119]() |

#### Bug Reproducibility Requirements

Bugs must be reproducible in one of these environments:
- Docker setup using `:main` or `:dev` tags. [.github/ISSUE_TEMPLATE/bug_report.yaml:20-20]()
- `pip install` on Python 3.11. [.github/ISSUE_TEMPLATE/bug_report.yaml:20-20]()

If a bug cannot be reproduced in these environments, it may be moved to the Discussions section for community assistance due to limited resources. [.github/ISSUE_TEMPLATE/bug_report.yaml:20-20](), [.github/ISSUE_TEMPLATE/feature_request.yaml:30-30]()

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-134]()

### Feature Requests

Feature requests use the template at [.github/ISSUE_TEMPLATE/feature_request.yaml:1-65]().

#### Feature Request Template Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `existing-issue` | Checkboxes | Yes | Confirmation of search. [.github/ISSUE_TEMPLATE/feature_request.yaml:32-39]() |
| `problem-description` | Textarea | Yes | Description of problem being solved. [.github/ISSUE_TEMPLATE/feature_request.yaml:40-47]() |
| `solution-description` | Textarea | Yes | Desired solution. [.github/ISSUE_TEMPLATE/feature_request.yaml:48-54]() |
| `alternatives-considered` | Textarea | No | Alternative approaches considered. [.github/ISSUE_TEMPLATE/feature_request.yaml:55-60]() |
| `additional-context` | Textarea | No | Extra context or screenshots. [.github/ISSUE_TEMPLATE/feature_request.yaml:61-65]() |

**Sources:** [.github/ISSUE_TEMPLATE/feature_request.yaml:1-65]()

---

## Pull Request Process

### Branch Targeting

All pull requests must target the `dev` branch. [.github/pull_request_template.md:5-5]()

```mermaid
graph LR
    main["main branch<br/>Production releases"]
    dev["dev branch<br/>Integration/staging"]
    feature["feature/* branches<br/>Individual contributions"]
    
    feature -->|"Pull Request"| dev
    dev -->|"Release merge"| main
```

### Pull Request Checklist

The pull request template at [.github/pull_request_template.md:1-25]() requires verification of the following items:

```mermaid
graph TB
    PRSubmission["Pull Request Submission"]
    
    TargetBranch["✓ Target Branch: dev"]
    Description["✓ Description: Concise change summary"]
    Changelog["✓ Changelog: Keep a Changelog format"]
    Dependencies["✓ Dependencies: New deps documented"]
    Testing["✓ Testing: Sufficient tests written/run"]
    CodeReview["✓ Code Review: Self-review performed"]
    Prefix["✓ Prefix: Categorized with label"]
    
    PRSubmission --> TargetBranch
    PRSubmission --> Description
    PRSubmission --> Changelog
    PRSubmission --> Dependencies
    PRSubmission --> Testing
    PRSubmission --> CodeReview
    PRSubmission --> Prefix
    
    Prefix --> PrefixTypes["Prefix Types:<br/>BREAKING CHANGE, build, ci,<br/>chore, docs, feat, fix, i18n,<br/>perf, refactor, style, test, WIP"]
```

### Pull Request Title Prefixes

Pull requests must be prefixed with one of the following categories to clearly categorize the work:

| Prefix | Usage |
|--------|-------|
| `BREAKING CHANGE` | Significant changes affecting compatibility. [.github/pull_request_template.md:12-12]() |
| `build` | Changes to build system or external dependencies. [.github/pull_request_template.md:13-13]() |
| `ci` | Changes to CI processes or workflows. [.github/pull_request_template.md:14-14]() |
| `chore` | Refactor, cleanup, or non-functional changes. [.github/pull_request_template.md:15-15]() |
| `docs` | Documentation update or addition. [.github/pull_request_template.md:16-16]() |
| `feat` | New feature or enhancement. [.github/pull_request_template.md:17-17]() |
| `fix` | Bug fix or error correction. [.github/pull_request_template.md:18-18]() |
| `i18n` | Internationalization or localization changes. [.github/pull_request_template.md:19-19]() |
| `perf` | Performance improvement. [.github/pull_request_template.md:20-20]() |
| `refactor` | Code restructuring for maintainability. [.github/pull_request_template.md:21-21]() |
| `style` | Formatting changes (whitespace, etc.). [.github/pull_request_template.md:22-22]() |
| `test` | Adding or correcting tests. [.github/pull_request_template.md:23-23]() |
| `WIP` | Work in progress (incomplete). [.github/pull_request_template.md:24-24]() |

**Sources:** [.github/pull_request_template.md:1-25]()

---

## Changelog Requirements

Every pull request must include a changelog entry following the [Keep a Changelog](https://keepachangelog.com/) format. [.github/pull_request_template.md:7-7]()

### Changelog Structure

The changelog entry must be included at the bottom of the PR description with the following sections:

```mermaid
graph TB
    Changelog["Changelog Entry"]
    
    Description["Description<br/>Concise summary of changes,<br/>motivation, and impact"]
    
    Added["Added<br/>New features, functionalities,<br/>or additions"]
    
    Changed["Changed<br/>Updates, refactorings,<br/>or optimizations"]
    
    Deprecated["Deprecated<br/>Deprecated functionality<br/>or removed features"]
    
    Removed["Removed<br/>Removed features, files,<br/>or functionalities"]
    
    Fixed["Fixed<br/>Fixes, corrections,<br/>or bug fixes"]
    
    Security["Security<br/>Security-related changes,<br/>vulnerability fixes"]
    
    Breaking["Breaking Changes<br/>Compatibility-affecting changes"]
    
    Additional["Additional Information<br/>Context, notes, screenshots"]
    
    Changelog --> Description
    Changelog --> Added
    Changelog --> Changed
    Changelog --> Deprecated
    Changelog --> Removed
    Changelog --> Fixed
    Changelog --> Security
    Changelog --> Breaking
    Changelog --> Additional
```

**Sources:** [.github/pull_request_template.md:26-70]()

---

## Code Review Process

### Self-Review Requirements

Before submitting a pull request, contributors must perform a self-review, addressing coding standards and project adherence. [.github/pull_request_template.md:10-10]()

| Review Aspect | Requirements |
|---------------|--------------|
| **Coding Standards** | Code adheres to project style guidelines. [.github/pull_request_template.md:10-10]() |
| **Functionality** | Changes work as intended. [.github/pull_request_template.md:6-6]() |
| **Documentation** | New dependencies and changes are documented. [.github/pull_request_template.md:8-8]() |
| **Tests** | Sufficient test coverage for new code. [.github/pull_request_template.md:9-9]() |

**Sources:** [.github/pull_request_template.md:1-25]()

---

## Community Guidelines

### Respectful Collaboration

The MCPO project requires constructive and respectful communication. If negativity is part of an approach, the maintainers' capacity to engage may be limited. [.github/ISSUE_TEMPLATE/feature_request.yaml:16-16]()

| Guideline | Expectation |
|-----------|-------------|
| **Tone** | Be constructive and professional. [.github/ISSUE_TEMPLATE/feature_request.yaml:16-16]() |
| **Patience** | Understand maintainer capacity (single maintainer). [.github/ISSUE_TEMPLATE/feature_request.yaml:20-23]() |
| **Learning** | Be open to feedback and suggestions. [.github/ISSUE_TEMPLATE/feature_request.yaml:16-16]() |

### Issue and PR Triage Process

Issues and pull requests are tagged with labels (e.g., `bug`, `triage`) for organization. [.github/ISSUE_TEMPLATE/bug_report.yaml:4-4](), [.github/ISSUE_TEMPLATE/feature_request.yaml:4-4]()

Incomplete bug reports or those not following instructions may not be addressed. [.github/ISSUE_TEMPLATE/bug_report.yaml:132-132]()

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-134](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-65]()

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This document provides a comprehensive record of all notable changes to the MCPO project, organized by version number and release date. It follows the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format and adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) principles.

For information about contributing to the project and how to document changes, see [7.4 Contributing Guide](). For details about project dependencies, see [7.3 Dependencies & Build System]().

## Release Timeline Overview

Below is a visual timeline of MCPO's version releases, highlighting key features introduced in each version:

```mermaid
timeline
    title "MCPO Version Release Timeline"
    section 2025 Q2
        April 2 : "v0.0.6: API Key Auth"
        April 3 : "v0.0.7: Image Output Support"
        April 12 : "v0.0.11: SSE Support"
        May 11 : "v0.0.14: Streamable HTTP Transport"
        June 6 : "v0.0.15: Custom Headers & MCP Instructions"
    section 2025 Q3
        July 2 : "v0.0.16: Arbitrary Return Types"
        July 22 : "v0.0.17: Hot Reload"
    section 2025 Q4
        October 14 : "v0.0.18: OAuth 2.0 & Disabled Tools"
    section 2026 Q1
        February 27 : "v0.0.20: MCP Connection Manager & Auto-Reconnect"
```

Sources: [CHANGELOG.md:1-139]()

## Version History

### [0.0.20] - 2026-02-27

#### Added
- 🔁 **MCP Connection Manager with Auto-Reconnect**: Introduced `MCPConnectionManager` to manage the full lifecycle of MCP client sessions and transports. Connections that drop due to a `ClosedResourceError` are now automatically re-established. [CHANGELOG.md:12-12]()
- 🔄 **Automatic Retry on Closed Sessions**: Tool calls encountering a `ClosedResourceError` now automatically reconnect and retry the call. [CHANGELOG.md:13-13]()

#### Changed
- 🧩 **Normalized disabledTools Configuration Key**: The setting now accepts both `disabledTools` (camelCase) and `disabled_tools` (snake_case) for consistency. [CHANGELOG.md:17-17]()
- 🧹 **Simplified Tool Handler Architecture**: Refactored `get_tool_handler` to remove the session parameter, instead resolving the session from request app state at call time. [CHANGELOG.md:18-18]()
- 🛡️ **Guarded Lifespan Startup**: The reload handler now checks for async context managers before awaiting sub-app lifespan startup. [CHANGELOG.md:19-19]()

#### Fixed
- 🪛 **Validation Raise in disabledTools**: Removed a misplaced `raise` statement in `validate_server_config`. [CHANGELOG.md:23-23]()
- 🧯 **Graceful Handling of asyncio.CancelledError**: Added explicit handling during server creation and lifespan startup. [CHANGELOG.md:24-24]()

Sources: [CHANGELOG.md:8-25]()

### [0.0.19] - 2025-10-14

#### Fixed
- 🔁 **Reverted Client Header Forwarding**: Reverted changes introduced in 0.0.18 related to automatic header forwarding. [CHANGELOG.md:30-30]()

Sources: [CHANGELOG.md:26-31]()

### [0.0.18] - 2025-10-14

#### Added
- 🧩 **OAuth Support for Streamable HTTP Servers**: Introduced full OAuth 2.0 support with dynamic client registration for `streamable_http` servers. [CHANGELOG.md:36-36]()
- 🔧 **Configurable Disabled Tools**: Added `disabled_tools` option in server configuration for selective tool disabling. [CHANGELOG.md:37-37]()
- 🧠 **Adjustable Log Level at Runtime**: Logging verbosity can now be adjusted dynamically without restarts. [CHANGELOG.md:38-38]()
- 🛤️ **Support for Custom Path Prefixes**: Servers can now run under a custom path prefix for flexible deployment. [CHANGELOG.md:40-40]()

#### Changed
- 🧰 **Refactored Connection Timeout Defaults**: Connection timeout is now set to `None` by default to prevent premature disconnects. [CHANGELOG.md:45-45]()
- 🧹 **Removed Deprecated Python Version Tagging**: Official support for Python 3.11+ established. [CHANGELOG.md:46-46]()

#### Fixed
- 🪛 **Improved Hot Reload Lifespan Tracking**: Fixed sub-application initialization/cleanup during hot reloads. [CHANGELOG.md:50-50]()
- 🔗 **Symlink Handling in Config Watcher**: Resolved issue where configuration symlinks were not updating correctly. [CHANGELOG.md:51-51]()

Sources: [CHANGELOG.md:32-52]()

### [0.0.17] - 2025-07-22

#### Added
- 🔄 **Hot Reload Support**: Added `--hot-reload` flag to watch config files and dynamically reload servers. [CHANGELOG.md:57-57]()
- 🤫 **HTTP Request Filtering**: Added configurable log filtering to reduce noise from frequent requests. [CHANGELOG.md:58-58]()

#### Changed
- ⬆️ **Updated MCP Package to v1.12.1**: Upgraded dependency for Pydantic compatibility. [CHANGELOG.md:62-62]()

Sources: [CHANGELOG.md:53-65]()

### [0.0.16] - 2025-07-02

#### Added
- 🔁 **Enhanced Endpoint Support for Arbitrary Return Types**: Endpoints can now return any JSON-serializable value. [CHANGELOG.md:69-69]()
- 🪵 **Improved Log Clarity**: Internal logging upgraded with structured print traces. [CHANGELOG.md:70-70]()

#### Fixed
- 🔄 **Circular Reference Fix**: Resolved infinite loop edge case in custom schema inference (`$ref`). [CHANGELOG.md:74-74]()

Sources: [CHANGELOG.md:66-75]()

### [0.0.15] - 2025-06-06

#### Added
- 🔐 **Custom Headers**: Support for passing custom HTTP headers in SSE and Streamable HTTP connections. [CHANGELOG.md:80-80]()
- 📘 **MCP Server Instructions Exposure**: MCPO now detects and exposes tool instructions in the OpenAPI schema. [CHANGELOG.md:81-81]()
- 🧪 **Exception Stacktrace Printing**: Displays detailed stacktraces from MCP tools in logs during failures. [CHANGELOG.md:82-82]()

Sources: [CHANGELOG.md:76-87]()

### [0.0.14] - 2025-05-11

#### Added
- 🌐 **Streamable HTTP Transport Support**: Support for MCP servers using Streamable HTTP transport via CLI or config. [CHANGELOG.md:92-92]()

Sources: [CHANGELOG.md:88-94]()

## Feature Evolution Across Versions

The following diagram shows how key features in MCPO have evolved across versions, mapping high-level features to code-level changes:

```mermaid
graph TD
    subgraph "Resiliency & Session Management"
        SessionInit["Basic Session<br>(Initial)"] --> TimeoutNone["Timeout=None<br>(v0.0.18)"]
        TimeoutNone --> ConnManager["MCPConnectionManager<br>(v0.0.20)"]
        ConnManager --> AutoRetry["Auto-Reconnect Retry<br>(v0.0.20)"]
    end
    
    subgraph "Authentication & Security"
        APIKey["--api-key<br>(v0.0.6)"] --> SSL["SSL Support<br>(v0.0.8)"]
        SSL --> StrictAuth["--strict-auth<br>(v0.0.13)"]
        StrictAuth --> OAuth["OAuth 2.0<br>(v0.0.18)"]
        OAuth --> CustomHeaders["Custom Headers<br>(v0.0.15)"]
    end
    
    subgraph "Protocol Support"
        Stdio["Stdio Transport<br>(Initial)"] --> SSE["SSE Transport<br>(v0.0.11)"]
        SSE --> StreamableHTTP["Streamable HTTP<br>(v0.0.14)"]
    end

    subgraph "Configuration & Runtime"
        ConfigJson["config.json<br>(Initial)"] --> HotReload["--hot-reload<br>(v0.0.17)"]
        HotReload --> LifespanFix["Lifespan Tracking Fix<br>(v0.0.18)"]
        LifespanFix --> SnakeCase["Snake Case Support<br>(v0.0.20)"]
    end
```

Sources: [CHANGELOG.md:1-139]()

## Implementation of Key Recent Changes

The transition to version 0.0.20 introduced significant architectural changes to how MCP sessions are managed to improve reliability.

### Connection Resilience Architecture

```mermaid
sequenceDiagram
    participant C as FastAPI Client
    participant H as Tool Handler
    participant CM as MCPConnectionManager
    participant S as MCP Server

    C->>H: POST /tools/my_tool
    H->>CM: get_session()
    alt Session is Active
        CM-->>H: active_session
    else Session is Closed
        CM->>S: Re-establish Transport
        S-->>CM: new_session
        CM-->>H: new_session
    end
    H->>S: call_tool()
    alt ClosedResourceError
        S-->>H: Error
        H->>CM: force_reconnect()
        CM->>S: Re-establish
        H->>S: retry call_tool()
    end
    S-->>C: Tool Result
```

| Component | Role in v0.0.20 | File Reference |
|-----------|-----------------|----------------|
| `MCPConnectionManager` | Manages transport lifecycle and auto-reconnection | [CHANGELOG.md:12-12]() |
| `get_tool_handler` | Refactored to resolve session from app state dynamically | [CHANGELOG.md:18-18]() |
| `validate_server_config` | Fixed validation logic for `disabled_tools` | [CHANGELOG.md:23-23]() |
| `reload_handler` | Added lifespan guards for hot-reloading | [CHANGELOG.md:19-19]() |

Sources: [CHANGELOG.md:8-25]()

## Version Summary Table

| Version | Release Date | Primary Focus | Key Code Entity |
|---------|-------------|---------------|-----------------|
| 0.0.20  | 2026-02-27  | Resilience    | `MCPConnectionManager` |
| 0.0.18  | 2025-10-14  | Security      | `OAuth2` / `disabled_tools` |
| 0.0.17  | 2025-07-22  | DX            | `--hot-reload` |
| 0.0.15  | 2025-06-06  | Observability | `MCP Instructions` |
| 0.0.14  | 2025-05-11  | Transport     | `streamable_http` |

Sources: [CHANGELOG.md:1-139]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms for MCPO, including copyright information, usage rights, and obligations. This information is relevant for users deploying MCPO in production environments, developers contributing to the project, and organizations evaluating MCPO for commercial use.

For information about contributing code to MCPO, see [Contributing Guide](#7.4). For deployment considerations, see [Deployment](#5).

## License Type and Terms

MCPO is distributed under the **MIT License**, one of the most permissive open source licenses. The complete license text is located in [LICENSE:1-21]().

### Copyright Holder

```text
Copyright (c) 2025 Timothy Jaeryang Baek (Open WebUI)
```

The copyright is held by Timothy Jaeryang Baek under the Open WebUI organization, as stated in [LICENSE:3]().

### License Text

The MIT License grants broad permissions as specified in [LICENSE:5-10]():

| Permission | Description |
|:---|:---|
| **Use** | Run MCPO for any purpose, commercial or non-commercial |
| **Modify** | Alter the source code to suit your needs |
| **Distribute** | Share copies of MCPO with others |
| **Sublicense** | Include MCPO in proprietary software |
| **Sell** | Commercialize MCPO or derivative works |

The only requirement is that the copyright notice and license text ([LICENSE:12-13]()) must be included in all copies or substantial portions of the software.

Sources: [LICENSE:1-21]()

## Permitted Use Cases

The following diagram illustrates how the MIT License applies to different MCPO usage scenarios:

**Diagram: License Application Scenarios**
```mermaid
graph TB
    MCPO["MCPO Source Code<br/>(MIT Licensed)"]
    
    subgraph "Permitted Activities"
        UsePrivate["Deploy Internally<br/>• No source distribution required<br/>• Retain LICENSE file"]
        UsePublic["Deploy as Public Service<br/>• No source distribution required<br/>• Retain LICENSE file"]
        Modify["Create Modified Version<br/>• Change source code<br/>• Add features<br/>• Fix bugs"]
        Distribute["Distribute Copies<br/>• Include LICENSE<br/>• Include copyright notice"]
        Integrate["Integrate into Product<br/>• Proprietary or open source<br/>• Commercial or non-commercial"]
    end
    
    subgraph "Requirements"
        IncludeLicense["Include LICENSE file<br/>(or full text)"]
        IncludeCopyright["Include copyright notice:<br/>'Copyright (c) 2025<br/>Timothy Jaeryang Baek<br/>(Open WebUI)'"]
    end
    
    MCPO --> UsePrivate
    MCPO --> UsePublic
    MCPO --> Modify
    MCPO --> Distribute
    MCPO --> Integrate
    
    UsePrivate --> IncludeLicense
    UsePublic --> IncludeLicense
    Modify --> IncludeLicense
    Distribute --> IncludeLicense
    Distribute --> IncludeCopyright
    Integrate --> IncludeLicense
    Integrate --> IncludeCopyright
```

Sources: [LICENSE:5-13]()

## Warranty Disclaimer

The MIT License includes important warranty disclaimers in [LICENSE:15-21](). Understanding these is critical for production deployments:

### No Warranty

The software is provided **"AS IS"** without any warranties, including but not limited to:

- **MERCHANTABILITY**: No guarantee that MCPO is fit for any particular purpose.
- **FITNESS FOR A PARTICULAR PURPOSE**: No guarantee of specific functionality.
- **NONINFRINGEMENT**: No guarantee that use won't violate third-party rights.

### No Liability

The copyright holder is not liable for:

- Claims arising from use of the software.
- Damages (direct, indirect, incidental, special, exemplary, or consequential).
- Issues arising from using, modifying, or distributing MCPO.

This means operators deploying MCPO in production assume full responsibility for security vulnerabilities, data integrity, and service availability.

Sources: [LICENSE:15-21]()

## Practical Implications

### For End Users

If you are **using MCPO** as a service (deploying it to expose MCP servers as OpenAPI endpoints):

✅ **You can:**
- Use MCPO in commercial or non-commercial environments.
- Deploy on-premises or in cloud infrastructure.
- Charge for services built on top of MCPO.
- Keep your deployment private (no source disclosure required).

📋 **You must:**
- Retain the [LICENSE:1-21]() file if distributing MCPO binaries.
- Include the copyright notice if redistributing.

Sources: [LICENSE:5-13]()

### For Developers/Contributors

If you are **modifying MCPO** source code:

✅ **You can:**
- Fork the repository and make changes.
- Create proprietary extensions or plugins.
- Use modified versions commercially.
- Distribute modified versions under different terms (but must retain MIT notice for original code).

📋 **You must:**
- Include the original copyright notice and license.

⚠️ **Note:** Contributions to the main MCPO repository (via pull requests) become part of the MIT-licensed codebase.

Sources: [LICENSE:5-13]()

## Dependency Licensing

MCPO utilizes various third-party libraries. The following diagram shows MCPO's relationship to its core dependencies and their typical licensing models:

**Diagram: Dependency License Relationship**
```mermaid
graph TD
    subgraph "MCPO_Core [mcpo]"
        MCPO_Entity["MCPO Logic<br/>(MIT License)"]
    end

    subgraph "Third_Party_Dependencies"
        FastAPI_Entity["fastapi<br/>(MIT License)"]
        Pydantic_Entity["pydantic<br/>(MIT License)"]
        Uvicorn_Entity["uvicorn<br/>(BSD License)"]
        MCP_SDK["mcp SDK<br/>(MIT License)"]
    end

    MCPO_Entity --> FastAPI_Entity
    MCPO_Entity --> Pydantic_Entity
    MCPO_Entity --> Uvicorn_Entity
    MCPO_Entity --> MCP_SDK
```

**Note:** Specific dependencies and their versions are defined in the project's dependency management files. All runtime dependencies use permissive licenses compatible with MCPO's MIT license.

Sources: [LICENSE:1-21]()

## Attribution Requirements

When distributing MCPO or derivative works, you must include:

### 1. The Complete License File

Include the entire [LICENSE:1-21]() file in your distribution. Acceptable locations include the root directory of the source distribution or embedded in the documentation.

### 2. Copyright Notice

The copyright notice from [LICENSE:3]() must be preserved:

```text
Copyright (c) 2025 Timothy Jaeryang Baek (Open WebUI)
```

This must appear in the `LICENSE` file itself and is required if distributing the software.

Sources: [LICENSE:3](), [LICENSE:12-13]()

## License Compatibility

The MIT License is compatible with most other open-source and proprietary licenses:

| License | Compatible? | Notes |
|:---|:---|:---|
| **GPL (v2, v3)** | ✅ Yes | Can incorporate MIT code into GPL projects. |
| **Apache 2.0** | ✅ Yes | Can combine MIT and Apache code. |
| **BSD** | ✅ Yes | Very similar permissive terms. |
| **Proprietary** | ✅ Yes | Can include in closed-source software. |

Sources: [LICENSE:1-21]()

---

**Summary:** MCPO is released under the MIT License, which grants broad permissions for use, modification, and distribution with minimal restrictions. The only requirement is attribution through inclusion of the copyright notice and license text. This permissive licensing makes MCPO suitable for both open source and commercial applications.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/auth.py](src/mcpo/utils/auth.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)
- [src/mcpo/utils/oauth.py](src/mcpo/utils/oauth.py)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the **MCPO** codebase. It is intended to help onboarding engineers navigate the system architecture and implementation details.

## Core Concepts

### MCP (Model Context Protocol)
The underlying protocol that MCPO proxies. It allows LLM applications to interact with external tools and data sources through a standardized interface.
*   **Implementation**: MCPO uses the `mcp` Python SDK to implement client-side communication [src/mcpo/main.py:17-20]().

### Gateway / Proxy
MCPO acts as a gateway that translates between **OpenAPI (HTTP/REST)** and **MCP (stdio/SSE/Streamable-HTTP)**.
*   **Data Flow**: 
    1.  Client sends HTTP POST to a generated FastAPI route.
    2.  MCPO validates the payload using Pydantic models.
    3.  MCPO forwards the request to the MCP server via the `ClientSession`.
    4.  MCPO processes the `CallToolResult` and returns JSON to the client.

### Dynamic Endpoint Generation
The process where MCPO inspects an MCP server's tool definitions and programmatically creates FastAPI routes and Pydantic models at runtime.
*   **Key Function**: `get_model_fields` and `create_model` are used to build request schemas from JSON Schema definitions [src/mcpo/utils/main.py:24](), [src/mcpo/utils/main.py:236-258]().

---

## Technical Terms & Abbreviations

### ClientSession
An MCP SDK class that represents an active connection to an MCP server. It handles the low-level JSON-RPC communication.
*   **Location**: [src/mcpo/main.py:81]().
*   **Lifecycle**: Managed by the `MCPConnectionManager` [src/mcpo/main.py:56-60]().

### Connection Manager (`MCPConnectionManager`)
A wrapper class that manages the lifecycle of `ClientSession` and its underlying transport. It handles initialization, heartbeat/connection checks, and transparent reconnection if the transport fails (e.g., `ClosedResourceError`).
*   **Location**: [src/mcpo/main.py:56-187]().
*   **Key Method**: `reconnect()` handles closing the old session and opening a new one [src/mcpo/main.py:113-118]().

### Hot Reload
A feature that monitors the `config.json` file for changes and updates the running FastAPI application (adding/removing sub-apps) without restarting the main process.
*   **Implementation**: Handled by `ConfigWatcher` using the `watchfiles` library [src/mcpo/utils/config_watcher.py:12-16]().
*   **Trigger**: The `on_config_change` callback in `main.py` [src/mcpo/main.py:565-594]().

### SSE (Server-Sent Events)
A transport type where the MCP server provides a persistent HTTP connection for sending events to the client.
*   **Implementation**: Utilizes `sse_client` from the `mcp` package [src/mcpo/main.py:173-179]().

### Streamable-HTTP
A modern MCP transport that uses standard HTTP requests, often requiring session management and authentication (like OAuth).
*   **Implementation**: Utilizes `streamablehttp_client` [src/mcpo/main.py:180-185]().

### Sub-Application Pattern
MCPO uses FastAPI's `Mount` feature to host multiple MCP servers on a single HTTP port. Each MCP server in the config gets its own isolated FastAPI instance mounted under a path prefix (e.g., `/server-name`).
*   **Implementation**: `app.mount(path_prefix, sub_app)` [src/mcpo/main.py:527]().

---

## Mapping Natural Language to Code Entities

### Connection Lifecycle Diagram
This diagram maps the logical states of an MCP connection to the specific class methods and variables in `MCPConnectionManager`.

Title: MCP Connection Management Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Server"]
        B["First Request"]
        C["Connection Drop"]
        D["Auto Recovery"]
    end

    subgraph "Code Entity Space (src/mcpo/main.py)"
        E["_create_client_context()"]
        F["ensure_initialized()"]
        G["_session.initialize()"]
        H["ClosedResourceError"]
        I["reconnect()"]
    end

    A --> E
    E --> F
    F --> G
    G --> B
    B -- "Network Error" --> H
    H --> I
    I --> F
    I --> D
```
**Sources:** [src/mcpo/main.py:56-187](), [src/mcpo/main.py:250-280]()

### Schema Translation Diagram
This diagram bridges the concept of "JSON Schema to OpenAPI" to the internal utility functions that perform the conversion.

Title: Schema Transformation Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        JS["MCP Tool JSON Schema"]
        PM["Pydantic Model"]
        EP["FastAPI Endpoint"]
    end

    subgraph "Code Entity Space (src/mcpo/utils/main.py)"
        F1["_process_schema_property()"]
        F2["get_model_fields()"]
        F3["create_model()"]
        F4["get_tool_handler()"]
    end

    JS --> F1
    F1 --> F2
    F2 --> F3
    F3 --> PM
    PM --> F4
    F4 --> EP
```
**Sources:** [src/mcpo/utils/main.py:91-230](), [src/mcpo/utils/main.py:236-258](), [src/mcpo/utils/main.py:261-300]()

---

## Configuration Jargon

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **`root-path`** | The base URL path if MCPO is behind a reverse proxy. | [src/mcpo/main.py:465]() |
| **`disabledTools`** | A list of tool names to exclude from the generated OpenAPI schema. | [src/mcpo/main.py:504-508]() |
| **`sse_read_timeout`** | Maximum time to wait for data on an SSE connection. | [src/mcpo/main.py:177]() |
| **`dynamic registration`** | OAuth flow where MCPO registers itself as a client to the MCP server at runtime. | [src/mcpo/utils/oauth.py:202-230]() |

**Sources:** [src/mcpo/main.py:177](), [src/mcpo/main.py:465](), [src/mcpo/main.py:504-508](), [src/mcpo/utils/oauth.py:202-230]()