<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/providers/proxy.py](fastmcp_slim/fastmcp/server/providers/proxy.py)
- [tests/server/providers/proxy/test_cache_refresh_races.py](tests/server/providers/proxy/test_cache_refresh_races.py)

</details>



## Purpose and Scope

This section covers advanced FastMCP features and patterns for building sophisticated MCP servers. These topics address production scenarios including server composition, dynamic proxying, stateless interaction patterns (Elicitation and Sampling), OpenAPI integration, caching middleware, and high-performance middleware.

FastMCP 4 introduces significant changes to handle the **modern (sessionless) protocol era** [fastmcp_slim/fastmcp/client/client.py:50-50](), which requires new patterns for stateful applications and interactive tools.

## Advanced Features Overview

FastMCP architecture is built on **Providers** and **Transforms** [fastmcp_slim/fastmcp/server/server.py:81-87](). This allows for advanced patterns that enable dynamic component management and sophisticated tool behavior:

| Feature | Purpose | Key Classes / Functions |
|:---|:---|:---|
| **Server Composition** | Mounting multiple servers into a single interface | `FastMCP.mount()` [docs/servers/composition.mdx:32-32]() |
| **Proxy Servers** | Wrapping remote MCP servers as local components | `create_proxy`, `ProxyProvider` [fastmcp_slim/fastmcp/server/providers/proxy.py:24-29]() |
| **Stateful Proxies** | Reusing backend sessions for stable state | `StatefulProxyClient`, `new_stateful` [tests/server/providers/proxy/test_stateful_proxy_client.py:20-21]() |
| **OpenAPI Integration** | Generating MCP tools from REST API specs | `FastMCP.from_openapi` [fastmcp_slim/fastmcp/server/server.py:108-110]() |
| **Tool Transforms** | Dynamic renaming, mapping, and filtering | `TransformedTool`, `ToolTransform` [tests/server/providers/proxy/test_proxy_server.py:33-35]() |
| **Session Isolation** | Preventing context mixing in proxies | `PROXY_TRANSPORT_OPTIONS` [fastmcp_slim/fastmcp/server/providers/proxy.py:101-104]() |

Sources: [fastmcp_slim/fastmcp/server/server.py:81-110](), [fastmcp_slim/fastmcp/server/providers/proxy.py:24-29](), [tests/server/providers/proxy/test_stateful_proxy_client.py:20-21](), [docs/servers/composition.mdx:32-32]()

## Advanced Architecture Pattern

The following diagram bridges the gap between high-level request flows and the specific code entities that handle them, specifically highlighting the protocol negotiation and proxy forwarding added in FastMCP 4.

### Request Execution Pipeline
```mermaid
---
title: "Request Execution Pipeline"
---
graph TB
    subgraph "Natural Language Space (User Intent)"
        Intent["'Call the weather tool and ask for city'"]
    end

    subgraph "Code Entity Space (FastMCP Internals)"
        Intent --> Client["Client(mode='auto')<br/>(client.py)"]
        Client --> Negotiate["Protocol Negotiation<br/>(negotiate_auto)"]
        
        subgraph "Middleware Stack"
            Negotiate --> MW["Middleware Stack<br/>(middleware.py)"]
        end

        subgraph "Component Discovery"
            MW --> AggProvider["AggregateProvider"]
            AggProvider --> Local["LocalProvider<br/>(@mcp.tool)"]
            AggProvider --> ProxyP["ProxyProvider<br/>(proxy.py)"]
        end

        subgraph "Proxy Logic"
            ProxyP --> Factory["_create_client_factory<br/>(proxy.py)"]
            Factory --> ForwSession["_ForwardingClientSession<br/>(Relays Results)"]
        end

        ForwSession --> Exec["ProxyClient.call_tool()<br/>(proxy.py)"]
    end

    Exec --> Result["ToolResult"]
    Result --> Intent
```

Sources: [fastmcp_slim/fastmcp/client/client.py:26-26](), [fastmcp_slim/fastmcp/server/providers/proxy.py:82-96](), [fastmcp_slim/fastmcp/server/providers/proxy.py:243-255]()

## Core Advanced Subsystems

### Server Composition and Mounting
FastMCP allows developers to combine multiple independent servers into one. Using `server.mount(other_server)`, components from the mounted server are integrated into the parent's registry [docs/servers/composition.mdx:32-32](). This allows for namespace collision prevention and live composition [docs/servers/composition.mdx:149-159](). Extensions from mounted servers are also propagated to the parent [docs/servers/composition.mdx:161-169]().
For details, see [Server Composition and Mounting](#7.1).

Sources: [docs/servers/composition.mdx:32-169]()

### Proxy and Remote Architectures
The proxy pattern enables a server to act as a gateway to other MCP servers using `create_proxy()` [fastmcp_slim/fastmcp/server/providers/proxy.py:24](). The `ProxyProvider` forwards execution to remote servers while handling protocol era differences [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6](). Race conditions during cache refreshes are handled by checking listing order and ensuring older listings do not overwrite newer ones [tests/server/providers/proxy/test_cache_refresh_races.py:75-109]().
For details, see [Proxy Servers](#7.2) and [OAuth Proxy Architecture](#7.3).

Sources: [fastmcp_slim/fastmcp/server/providers/proxy.py:1-24](), [tests/server/providers/proxy/test_cache_refresh_races.py:75-109]()

### OpenAPI and Tool Transformations
OpenAPI integration automates the creation of tools from REST API specifications using `FastMCP.from_openapi()` [fastmcp_slim/fastmcp/server/server.py:108-110](). FastMCP uses `RouteMap` to determine how to map OpenAPI routes to `TOOL`, `RESOURCE`, or `EXCLUDE` types [docs/integrations/openapi.mdx:74-76](). These can be further modified using `TransformedTool` for argument mapping and schema modification [tests/server/providers/proxy/test_proxy_server.py:33-35]().
For details, see [OpenAPI Integration](#7.4) and [Tool Transformations](#7.5).

Sources: [fastmcp_slim/fastmcp/server/server.py:108-110](), [docs/integrations/openapi.mdx:74-76](), [tests/server/providers/proxy/test_proxy_server.py:33-35]()

### Testing and Observability
Testing complex servers is facilitated by using the `fastmcp.Client` with `FastMCPTransport` to perform integration tests without network overhead [tests/server/providers/proxy/test_proxy_server.py:182-183](). Utilities like `run_server_async` provide context managers for testing HTTP/SSE server lifecycles [tests/server/providers/proxy/test_proxy_server.py:37-37]().
For details, see [Testing FastMCP Servers](#7.7) and [Telemetry and Observability](#7.8).

Sources: [tests/server/providers/proxy/test_proxy_server.py:37-183]()

### Contrib Extensions
FastMCP supports community-contributed extensions that provide additional functionality. These extensions can add new request methods, intercept tool calls, and manage their own lifespans, similar to how built-in extensions like background tasks are implemented [fastmcp_slim/fastmcp/server/extensions.py:10-20](). Providers can also bundle required extensions, which are automatically registered when the provider is added or mounted [docs/servers/extensions.mdx:71-78]().
For details, see [Contrib Extensions](#7.9).

Sources: [fastmcp_slim/fastmcp/server/extensions.py:10-20](), [docs/servers/extensions.mdx:71-78]()

## Advanced Component Mapping

This diagram maps system concepts to the specific Python classes that implement them in the v4 architecture.

### System Concept to Code Entity Map
```mermaid
---
title: "System Concept to Code Entity Map"
---
graph LR
    subgraph "System Concepts"
        C1["Era-Agnostic Proxy"]
        C2["Stateless Bridge"]
        C3["Stateful Proxy"]
        C4["OpenAPI Source"]
        C5["Server Extension"]
    end

    subgraph "Code Entities"
        C1 --- P1["ProxyProvider<br/>(proxy.py)"]
        C1 --- P2["_ForwardingClientSession<br/>(proxy.py)"]
        
        C2 --- T1["StreamableHttpTransport<br/>(transports.py)"]
        
        C3 --- A1["StatefulProxyClient<br/>(proxy.py)"]
        C3 --- A2["new_stateful<br/>(proxy.py)"]
        
        C4 --- B1["OpenAPIProvider<br/>(openapi.py)"]
        C4 --- B2["RouteMap<br/>(routing.py)"]

        C5 --- E1["ServerExtension<br/>(extensions.py)"]
        C5 --- E2["FastMCP.add_extension()<br/>(server.py)"]
    end
```

Sources: [fastmcp_slim/fastmcp/server/providers/proxy.py:82-96](), [tests/server/providers/proxy/test_stateful_proxy_client.py:20-21](), [docs/integrations/openapi.mdx:74-76](), [fastmcp_slim/fastmcp/client/client.py:101-101](), [fastmcp_slim/fastmcp/server/extensions.py:161-165](), [fastmcp_slim/fastmcp/server/server.py:106-106]()

---

The following child pages provide deep dives into these topics:
- [Server Composition and Mounting](#7.1)
- [Proxy Servers](#7.2)
- [OAuth Proxy Architecture](#7.3)
- [OpenAPI Integration](#7.4)
- [Tool Transformations](#7.5)
- [Caching Middleware](#7.6)
- [Testing FastMCP Servers](#7.7)
- [Telemetry and Observability](#7.8)
- [Contrib Extensions](#7.9)
- [LLM Provider Integrations](#7.10)
- [Component Versioning](#7.11)

---

