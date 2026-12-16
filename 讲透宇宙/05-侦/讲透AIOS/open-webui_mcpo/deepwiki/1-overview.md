<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 1 Overview · fetched 2026-11-16 -->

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

