<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



This wiki page provides a high-level overview of the architectural design of FastMCP. It explains the core subsystems, design patterns, and how components flow through the framework to bridge Python code and the Model Context Protocol (MCP).

For deep technical details on each subsystem, follow the links to the respective child pages.

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115]()

## Core Design Philosophy

FastMCP's architecture is built around three core design principles:

1. **Components as First-Class Abstractions**: All MCP primitives (tools, resources, and prompts) inherit from a unified base class [fastmcp_slim/fastmcp/server/server.py:106-109](), ensuring consistent lifecycle management, metadata handling, and identity via the `key` property.
2. **Provider and Transform Pipeline**: Components are dynamically discovered and loaded via `Provider` classes and can be modified, filtered, or extended using composable `Transform` classes [fastmcp_slim/fastmcp/server/server.py:92-104]().
3. **Separated Orchestration**: Server management, component execution, transport handling, and middleware dispatch are cleanly isolated into modular layers [fastmcp_slim/fastmcp/server/server.py:66-92]().

Sources: [fastmcp_slim/fastmcp/server/server.py:66-112]()

## System Layers

### Diagram: Architectural Overview
```mermaid
graph TB
    subgraph "Transport Layer"
        STDIO["StdioTransport"]
        HTTP["StreamableHttpTransport"]
        SSE["SSETransport"]
        MEMORY["MemoryTransport"]
    end
    
    subgraph "Server Layer [fastmcp_slim/fastmcp/server/server.py]"
        FastMCP["FastMCP"]
        LowLevelServer["LowLevelServer"]
        
        FastMCP --> LowLevelServer
    end
    
    subgraph "Provider Layer [fastmcp_slim/fastmcp/server/providers/]"
        LocalProvider["LocalProvider"]
        AggregateProvider["AggregateProvider"]
        
        LocalProvider --> AggregateProvider
        AggregateProvider -.feeds.-> FastMCP
    end
    
    subgraph "Component Layer [fastmcp_slim/fastmcp/tools/base.py]"
        Tool["Tool"]
        Resource["Resource"]
        Prompt["Prompt"]
        ToolResult["ToolResult"]
        
        Tool --> ToolResult
    end
    
    STDIO --> FastMCP
    HTTP --> FastMCP
    SSE --> FastMCP
```
Sources: [fastmcp_slim/fastmcp/server/server.py:66-112](), [fastmcp_slim/fastmcp/tools/base.py:1-15]()

### Diagram: Request Execution Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientReq["Client Request"] --> ServerExec["Server Execution"]
        ServerExec --> ClientResp["Client Response"]
    end

    subgraph "Code Entity Space"
        ClientReq --> LowLevelServer["LowLevelServer"]
        LowLevelServer --> Middleware["MiddlewareContext"]
        Middleware --> FunctionTool["FunctionTool"]
        FunctionTool --> ToolResult["ToolResult"]
        ToolResult --> ClientResp
    end
```
Sources: [fastmcp_slim/fastmcp/server/server.py:66-112](), [tests/server/middleware/test_middleware.py:15-46]()

---

## Component System

All MCP primitives share a unified type hierarchy rooted in `FastMCPComponent`. Tools wrap executable Python functions with schema validation and parameter mapping; Resources provide static or dynamic data streams; and Prompts render structured templates for LLM consumption. 

For details on the component type hierarchy, definition, registration, and execution, see [Component System](#2.1).

Sources: [fastmcp_slim/fastmcp/server/server.py:106-109](), [tests/server/middleware/test_middleware.py:120-142]()

---

## Provider and Transform Pattern

FastMCP uses a flexible provider architecture (`Provider`, `LocalProvider`, `AggregateProvider`) to discover and aggregate components from multiple sources—including local decorators, filesystem directories, and remote proxies. Once discovered, components pass through a transform pipeline that applies namespacing, version filtering, and visibility controls.

For details on providers and how transforms modify component behavior, see [Provider and Transform Pattern](#2.2).

Sources: [fastmcp_slim/fastmcp/server/server.py:92-104]()

---

## Context and Dependency Injection

The request-scoped `Context` object gives tools and resources direct access to server capabilities, progress reporting, logging, and session data. FastMCP's dependency injection system automatically resolves parameters requested by component functions at runtime.

For details on the `Context` object, dependency injection, and server capabilities, see [Context and Dependency Injection](#2.3).

Sources: [tests/server/middleware/test_middleware.py:143-150]()

---

## Transport Layer

FastMCP abstracts communication protocols behind a unified transport layer. Servers can simultaneously support STDIO, Streamable HTTP, Server-Sent Events (SSE), and in-memory test transports, handling protocol era negotiation and event storage seamlessly.

For details on the transport abstraction and protocol handling, see [Transport Layer](#2.4).

Sources: [fastmcp_slim/fastmcp/server/server.py:66-92]()

---

