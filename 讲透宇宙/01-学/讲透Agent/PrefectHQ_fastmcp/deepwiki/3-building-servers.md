<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 3 Building Servers · fetched 2026-11-13 -->

# Building Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



This section provides a comprehensive guide to creating and configuring FastMCP servers. It covers the `FastMCP` class, component registration patterns, server configuration, and architectural concepts that enable dynamic, production-ready MCP servers.

For deployment and running servers, see [CLI and Tooling](#5). For client-side interaction with servers, see [Using Clients](#4). For advanced patterns like server composition and proxying, see [Advanced Topics](#7).

Sources: [fastmcp_slim/fastmcp/server/server.py:1-48](), [tests/server/middleware/test_middleware.py:1-12]()

## Overview

The `FastMCP` class is the central server implementation in the framework. It acts as the container for your tools, resources, and prompts, managing communication with MCP clients and orchestrating the entire server lifecycle [docs/servers/server.mdx:10-12](). It inherits from `AggregateProvider`, which manages component aggregation from multiple sources, and includes mixins for lifespan management, MCP protocol operations, and transport handling [fastmcp_slim/fastmcp/server/server.py:279-348]().

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Base Class** | `AggregateProvider` — enables multi-provider component aggregation [fastmcp_slim/fastmcp/server/server.py:279]() |
| **Component Types** | Tools, Resources, Resource Templates, Prompts [docs/servers/server.mdx:31-33]() |
| **Registration Methods** | Decorators (`@mcp.tool`), direct methods (`add_tool`), providers [docs/servers/server.mdx:139-153]() |
| **Execution Model** | Async-first with dependency injection via `Context` [fastmcp_slim/fastmcp/server/context.py:143-150]() |
| **Transport Support** | STDIO, HTTP, SSE, Streamable HTTP [docs/servers/server.mdx:81-85]() |
| **Extension Points** | Middleware, Transforms, Providers, Authentication [docs/servers/server.mdx:134-164]() |

Sources: [fastmcp_slim/fastmcp/server/server.py:279-348](), [docs/servers/server.mdx:1-85]()

## FastMCP Initialization

### FastMCP Constructor Parameters

The `FastMCP` constructor is the primary entry point for configuring server identity and behavior [docs/servers/server.mdx:94-96]().

Title: "FastMCP Initialization Structure"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ServerIdentity[""Server Identity Configuration""]
        ComponentSources[""Component Sources Setup""]
        BehaviorSettings[""Behavior & Execution Setup""]
    end
    subgraph "CodeEntitySpace"
        FastMCPInit[""FastMCP.__init__()""]
        LocalProviderClass[""LocalProvider""]
        AggregateProviderClass[""AggregateProvider""]
    end
    ServerIdentity --> FastMCPInit
    ComponentSources --> FastMCPInit
    BehaviorSettings --> FastMCPInit
    FastMCPInit --> LocalProviderClass
    FastMCPInit --> AggregateProviderClass
```

**Parameter Reference:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `name` | `"FastMCP"` | Human-readable server name [docs/servers/server.mdx:103]() |
| `instructions` | `None` | Instructions for LLMs to understand server purpose [docs/servers/server.mdx:107]() |
| `version` | `None` | Server version string [docs/servers/server.mdx:111]() |
| `auth` | `None` | OAuth/OIDC authentication provider [docs/servers/server.mdx:143]() |
| `middleware` | `[]` | Middleware stack for cross-cutting concerns [docs/servers/server.mdx:147]() |
| `providers` | `[]` | Additional component providers [docs/servers/server.mdx:151]() |
| `transforms` | `[]` | Server-level component transforms [docs/servers/server.mdx:155]() |
| `lifespan` | `None` | Server-level setup and teardown logic [docs/servers/server.mdx:161]() |
| `strict_input_validation` | `False` | Validate tool arguments strictly against JSON Schema [docs/servers/server.mdx:175]() |

Sources: [docs/servers/server.mdx:94-180](), [fastmcp_slim/fastmcp/server/server.py:279-390]()

## Component Registration Architecture

FastMCP supports three primary methods for registering components: decorators, direct registration, and providers. All components ultimately flow through the `LocalProvider` for storage [fastmcp_slim/fastmcp/server/server.py:279-348]().

Title: "Component Registration Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCode[""User Function Registration""]
    end
    subgraph "CodeEntitySpace"
        ToolDecorator[""FastMCP.tool""]
        AddToolMethod[""FastMCP.add_tool()""]
        LocalProvInstance[""LocalProvider._tools""]
    end
    UserCode --> ToolDecorator
    UserCode --> AddToolMethod
    ToolDecorator --> AddToolMethod
    AddToolMethod --> LocalProvInstance
```

Sources: [fastmcp_slim/fastmcp/server/server.py:456-463](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:1-40]()

### Decorator Registration Pattern

The most common registration method uses Python decorators. These decorators are syntactic sugar that call the underlying `add_*` methods.

**Tool Registration:**
```python
mcp = FastMCP("MyServer")

@mcp.tool
def add(a: int, b: int) -> int:
    """Adds two integer numbers together."""
    return a + b
```

**Resource Registration:**
```python
@mcp.resource("resource://greeting")
def get_greeting() -> str:
    """Provides a simple greeting message."""
    return "Hello from FastMCP Resources!"
```

**Prompt Registration:**
```python
@mcp.prompt
def ask_about_topic(topic: str) -> str:
    """Generates a user message asking for an explanation of a topic."""
    return f"Can you please explain the concept of '{topic}'?"
```

Sources: [docs/servers/tools.mdx:22-35](), [docs/servers/resources.mdx:30-41](), [docs/servers/prompts.mdx:25-49]()

## Server Capabilities and Child Guides

FastMCP servers are built around several core capabilities and architectural extensions. Each major capability is documented in detail in its respective child page:

- **FastMCP Server Basics:** Cover FastMCP class initialization, basic configuration, lifecycle management, lifespan hooks, pagination, completions, and component visibility. For details, see [FastMCP Server Basics](#3.1).
- **Tools:** Explain how to define and register tools, including decorators, parameters, return types, annotations, validation, timeouts, and output schemas. For details, see [Tools](#3.2).
- **Resources and Templates:** Detail resource types (text, binary, file, HTTP, function) and resource templates with URI parameters and path security. For details, see [Resources and Templates](#3.3).
- **Prompts:** Explain prompt definition, parameterization, message structures, and prompt rendering. For details, see [Prompts](#3.4).
- **Background Tasks:** Cover the background task system (SEP-2663/fastmcp-tasks), task configuration modes, Docket integration, worker processes, snapshots, and progress reporting. For details, see [Background Tasks](#3.5).
- **Session State Management:** Explain session state storage, serialization, TTL, storage backends, and the two-tier storage system. For details, see [Session State Management](#3.6).
- **Provider System:** Detail how to create custom providers for dynamic component discovery and registration, including LocalProvider, FileSystemProvider, and SkillsProvider. For details, see [Provider System](#3.7).
- **Middleware:** Explain middleware architecture, hook hierarchy, built-in middleware (caching, rate limiting, logging, error handling, response limiting), and custom middleware creation. For details, see [Middleware](#3.8).
- **HTTP Servers:** Cover HTTP/SSE/Streamable HTTP server creation, ASGI integration, custom routes, elicitation, sampling, and lifespan. For details, see [HTTP Servers](#3.9).
- **Authentication and Authorization:** Overview of authentication providers, token verification, scope-based authorization, multi-auth, and SSRF protections; links to the OAuth proxy deep dive. For details, see [Authentication and Authorization](#3.10).
- **Transforms:** Explain the transforms system including ResourcesAsTools, PromptsAsTools, ToolSearch, Namespace, Enabled/Disabled visibility, VersionFilter, and CodeMode transforms. For details, see [Transforms](#3.11).
- **MCP Apps:** Explain the MCP Apps extension, FastMCPApp class, Prefab UI integration, interactive tool UIs, app providers (form, choice, file upload, generative), and the ui:// resource scheme. For details, see [MCP Apps](#3.12).
- **Agent Skills:** Detail the Agent Skills subsystem: the Skill authoring model, MCPSkill wire models, SkillCatalogProvider and SkillsDirectoryProvider, skill:// resources, manifests, snapshots, composition, the skills MCP extension, proxy forwarding, and deprecated 4.1 paths. For details, see [Agent Skills](#3.13).

Sources: [docs/servers/server.mdx:1-304](), [fastmcp_slim/fastmcp/server/server.py:1-348]()

---

