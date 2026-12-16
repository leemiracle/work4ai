<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 6 Client Integration · fetched 2026-11-16 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/transports/streamablehttp_transport.py](mcpgateway/transports/streamablehttp_transport.py)
- [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py](tests/unit/mcpgateway/transports/test_streamablehttp_transport.py)

</details>



This document provides a high-level guide for integrating AI clients and applications with the ContextForge gateway. It covers the available connection methods, authentication mechanisms, and transport protocols that enable clients to discover and invoke tools, prompts, and resources hosted by the Gateway.

For detailed information about specific clients, see [Client Examples](#6.3). For in-depth transport protocol specifications, see [Transport Protocols](#6.2). For wrapper configuration details, see [Client Setup & Wrapper](#6.1).

---

## Overview

ContextForge supports multiple client integration patterns to accommodate different deployment scenarios, from local desktop applications to remote cloud services. Clients can connect using:

- **Direct network transports**: SSE, Streamable HTTP, and WebSocket for remote or web-based clients [mcpgateway/transports/streamablehttp_transport.py:6-15]().
- **Stdio bridge**: The `mcpgateway.wrapper` module for local processes that require the standard MCP stdio protocol [mcpgateway/wrapper.py:8-14]().
- **Unified Authentication**: Support for JWT Bearer tokens, API tokens, and platform-level authentication [docs/docs/overview/quick_start.md:24-26]().

Sources: [docs/docs/index.md:5-13](), [mcpgateway/transports/streamablehttp_transport.py:6-15](), [mcpgateway/wrapper.py:2-14](), [docs/docs/overview/quick_start.md:24-26]()

---

## Client Integration Architecture

The following diagram bridges the **Natural Language Space** of client usage to the **Code Entity Space** by mapping components to their specific implementations in the codebase.

### Gateway Integration Flow
```mermaid
graph TB
    subgraph "Client Space"
        Claude["ClaudeDesktop"]
        Continue["ContinueIDE"]
        MCPCLI["mcpcli"]
        Custom["CustomApp"]
    end
    
    subgraph "Transport Layer"
        Wrapper["mcpgateway.wrapper"]
        StreamableHTTP["StreamableHTTPSessionManager"]
    end
    
    subgraph "Service Layer"
        ToolSvc["ToolService"]
        PromptSvc["PromptService"]
        ResourceSvc["ResourceService"]
    end

    subgraph "Data Layer"
        SessReg["SessionRegistry"]
    end

    Claude --> Wrapper
    Continue --> Wrapper
    MCPCLI --> Wrapper
    Custom --> StreamableHTTP
    
    Wrapper -- "HTTP/SSE" --> StreamableHTTP
    StreamableHTTP -- "JSON-RPC" --> ToolSvc
    StreamableHTTP -- "JSON-RPC" --> PromptSvc
    StreamableHTTP -- "JSON-RPC" --> ResourceSvc
    StreamableHTTP --> SessReg
    SessReg -- "State" --> ToolSvc
```
Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/services/tool_service.py:50-60]()

**Key Integration Entities:**

| Code Entity | Purpose | File Path |
|:---|:---|:---|
| `mcpgateway.wrapper` | Bridges stdio clients to HTTP/SSE gateway endpoints. | [mcpgateway/wrapper.py:10-14]() |
| `StreamableHTTPSessionManager` | Manages sessions for streamable HTTP transport. | [mcpgateway/transports/streamablehttp_transport.py:54-55]() |
| `InMemoryEventStore` | Stores, replays, and manages stream events in memory. | [mcpgateway/transports/streamablehttp_transport.py:14-15]() |
| `RedisEventStore` | Redis-backed event store for stream resumption across workers. | [mcpgateway/transports/streamablehttp_transport.py:106-107]() |

Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:14-15](), [mcpgateway/transports/streamablehttp_transport.py:54-55](), [mcpgateway/transports/streamablehttp_transport.py:106-107]()

---

## Transport Protocols

ContextForge provides protocol flexibility, allowing users to choose the MCP protocol version and transport method. 

### Protocol Translation Mapping
This diagram shows how Streamable HTTP and associated session components handle client requests and route them through the gateway transport handlers.

```mermaid
graph LR
    subgraph "Input Protocol"
        StdioIn["StdioJSONRPC"]
        StreamableHTTPIn["StreamableHTTP"]
    end

    subgraph "Translation Core"
        SessionMgr["StreamableHTTPSessionManager"]
        EventStore["InMemoryEventStore / RedisEventStore"]
    end

    subgraph "Output Protocol"
        StdioOut["LocalStdio"]
        StreamableHTTPOut["ExposedStreamableHTTP"]
    end

    StdioIn -- "Forward" --> SessionMgr
    SessionMgr -- "Store" --> EventStore
    EventStore -- "Dispatch" --> StreamableHTTPOut
    StreamableHTTPIn -- "StatefulSession" --> SessionMgr
    SessionMgr -- "Bridge" --> StdioOut
```
Sources: [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/transports/streamablehttp_transport.py:54-55]()

**Available Protocols:**
- **Streamable HTTP**: Supports stateful (session-managed) and stateless modes with event stores [mcpgateway/transports/streamablehttp_transport.py:6-15]().
- **Stdio**: Native local integration via `mcpgateway.wrapper` [mcpgateway/wrapper.py:8-14]().

For details, see [Transport Protocols](#6.2).

Sources: [mcpgateway/transports/streamablehttp_transport.py:6-15](), [mcpgateway/wrapper.py:8-14]()

---

## Authentication & Security

Security is enforced via token verification and middleware checks.

- **JWT and OAuth Tokens**: Primary method for API and client access, verified via `verify_oauth_access_token` and `verify_credentials_cached` [mcpgateway/transports/streamablehttp_transport.py:121-124]().
- **Session Management**: Handled by session managers, supporting TTL for sessions and messages to prevent resource leaks [mcpgateway/transports/streamablehttp_transport.py:10-15]().

For details, see [Production Security Checklist](#5.7) and [Authentication & Authorization](#2.6).

Sources: [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/transports/streamablehttp_transport.py:121-124]()

---

## Sub-Pages

### [Client Setup & Wrapper](#6.1)
Detailed guide on using `mcpgateway.wrapper` to connect stdio-based clients like Claude Desktop or `mcp-cli` to the gateway. 

### [Transport Protocols](#6.2)
Deep dive into transport modules including Streamable HTTP and SSE keep-alives.

### [Client Examples](#6.3)
Concrete configuration snippets for Claude Desktop, Continue IDE, GitHub Copilot, and `mcp-cli`.

### [MCP Servers & Agent Runtimes](#6.4)
Reference implementations including bundled servers and prompt assets.

Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:6-15]()

---

