<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/outbound-referrer.js](docs/outbound-referrer.js)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/updates.mdx](docs/updates.mdx)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [docs/v2/changelog.mdx](docs/v2/changelog.mdx)
- [docs/v2/getting-started/installation.mdx](docs/v2/getting-started/installation.mdx)
- [docs/v2/getting-started/quickstart.mdx](docs/v2/getting-started/quickstart.mdx)
- [docs/v2/updates.mdx](docs/v2/updates.mdx)
- [docs/v3/changelog.mdx](docs/v3/changelog.mdx)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)

</details>



FastMCP is a high-level Python framework designed to simplify the creation and consumption of [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) services. It provides an ergonomic, decorator-based interface for building MCP servers, interactive apps, and a robust, transport-agnostic client for interacting with them. [pyproject.toml:4-4](), [README.md:28-46]()

## Purpose and Scope

The Model Context Protocol connects Large Language Models (LLMs) to external tools, data sources, and interactive applications. FastMCP abstracts the low-level JSON-RPC details of the protocol, handling schema generation, validation, authentication, and transport management automatically. [README.md:46-47]()

The framework is organized into three primary pillars:

| Pillar | Purpose | Primary Class |
| :--- | :--- | :--- |
| **Servers** | Expose tools, resources, and prompts to LLMs | `FastMCP` [README.md:58-60]() |
| **Apps** | Build interactive UIs rendered in LLM conversations | `FastMCPApp` [docs/getting-started/quickstart.mdx:132-132]() |
| **Clients** | Connect to and interact with any MCP server | `Client` [docs/getting-started/quickstart.mdx:103-103]() |

FastMCP is widely adopted as a standard framework; its high-level API was incorporated into the official MCP Python SDK in 2024. [README.md:48-49]()

For details on getting started, installation, quickstarts, and migration paths, see [Getting Started](#1.1). For a tour of the available sample applications and integrations, see [Examples Gallery](#1.2).

Sources: [README.md:28-78](), [docs/getting-started/quickstart.mdx:101-143]()

## High-Level Architecture

FastMCP utilizes a layered architecture that bridges high-level Python code with the low-level MCP protocol requirements. As of version 4, the architecture supports sessionless application building on sessionless MCP.

### System Components

The architecture centers on the `FastMCP` server class, which manages components (`Tool`, `Resource`, `Prompt`) via `Provider` subclasses and modifies them through `Transform` classes.

**Diagram: FastMCP System Architecture**
```mermaid
graph TB
    subgraph "Server_Space"
        "FastMCP"["FastMCP"]
        "Provider_System"["LocalProvider / FileSystemProvider / SkillsProvider"]
        "Transform_System"["Namespace / ToolSearch / CodeMode"]
        "Session_State"["UserSession / SessionId"]
    end
    
    subgraph "Component_Space"
        "Tool_Entity"["Tool"]
        "Resource_Entity"["Resource"]
        "Prompt_Entity"["Prompt"]
    end
    
    subgraph "Transport_Layer"
        "Stdio_Transport"["StdioTransport"]
        "Http_Transport"["StreamableHttpTransport / SSE"]
        "Remote_Bridge"["fastmcp-remote"]
    end
    
    subgraph "Client_Space"
        "Client"["Client"]
        "Client_Transport"["Client Transport"]
    end
    
    "Tool_Entity" --> "Provider_System"
    "Resource_Entity" --> "Provider_System"
    "Prompt_Entity" --> "Provider_System"
    
    "Provider_System" --> "Transform_System"
    "Transform_System" --> "FastMCP"
    "Session_State" -.-> "FastMCP"
    
    "FastMCP" --> "Stdio_Transport"
    "FastMCP" --> "Http_Transport"
    "Remote_Bridge" --> "Http_Transport"
    
    "Stdio_Transport" --> "Client_Transport"
    "Http_Transport" --> "Client_Transport"
    
    "Client_Transport" --> "Client"
```
Sources: [README.md:51-75](), [docs/getting-started/quickstart.mdx:103-142]()

### Component Model

FastMCP components are defined using standard Python functions and type hints. FastMCP uses these to generate protocol-compliant schemas and validation logic automatically. [README.md:47-47]()

**Diagram: Component Registration and Execution Flow**
```mermaid
graph LR
    subgraph "Natural_Language_to_Code"
        "Tool_Decorator"["@mcp.tool"]
        "Resource_Decorator"["@mcp.resource"]
        "Prompt_Decorator"["@mcp.prompt"]
        "Python_Fn"["greet(name: str)"]
    end
    
    subgraph "Registry_and_Context"
        "LocalProvider"["LocalProvider"]
        "Context"["Context"]
        "Session_Storage"["UserSession"]
    end
    
    subgraph "Protocol_Output"
        "MCP_Schema"["JSONSchema"]
        "MCP_Result"["ToolResult"]
    end
    
    "Tool_Decorator" --> "Python_Fn"
    "Resource_Decorator" --> "Python_Fn"
    "Prompt_Decorator" --> "Python_Fn"
    
    "Python_Fn" --> "LocalProvider"
    "LocalProvider" --> "MCP_Schema"
    
    "Python_Fn" --> "Context"
    "Context" --> "Session_Storage"
    "Session_Storage" --> "MCP_Result"
```
Sources: [README.md:31-43](), [docs/getting-started/quickstart.mdx:30-40]()

*   **Tools** (`@mcp.tool`): Executable functions that can perform actions. FastMCP generates JSON Schema for arguments from Python type hints and docstrings. [README.md:36-39]()
*   **Resources** (`@mcp.resource`): Data sources identified by URIs. They support static URIs and URI templates.
*   **Prompts** (`@mcp.prompt`): Reusable templates for generating LLM messages and instructions.

Sources: [README.md:28-78](), [docs/getting-started/quickstart.mdx:30-143]()

## Dynamic Component Discovery

FastMCP utilizes a provider-based architecture that allows for dynamic component registration and transformation.

### Provider System
Components are sourced from `Provider` instances. Built-in providers include:
*   `LocalProvider`: Handles standard decorator registrations within the server instance.
*   `FileSystemProvider`: Exposes local file systems as resources.
*   `SkillsProvider` / `SkillCatalogProvider`: Provides specialized pre-built capabilities and directory-loaded skills (`SkillsDirectoryProvider`). [docs/changelog.mdx:13-15]()
*   `ProxyProvider`: Wraps and exposes another MCP server.

### Transform System
Transforms allow for post-processing components as they flow from providers to the server:
*   `Namespace`: Prefixing component names to avoid collisions in multi-server environments.
*   `ToolSearch`: Enables LLMs to discover tools dynamically.
*   `CodeMode`: Allows LLMs to search for tools and execute Python code in a secure sandbox.
*   `VersionFilter`: Filtering components based on version metadata.

Sources: [docs/changelog.mdx:13-42]()

## Key Features

### Background Task System
FastMCP supports long-running operations via the task system. This is an optional dependency provided by the `fastmcp-tasks` package, utilizing Docket for execution. [README.md:109-111]()

### Session State and Context
FastMCP provides mechanisms for managing session state and server-side context. The `Context` object handles capabilities like progress reporting and logging.

### MCP Apps
The `FastMCPApp` class and `app=True` tool parameter enable tools to return interactive UIs rendered directly in the conversation, leveraging Prefab UI integration. [docs/getting-started/quickstart.mdx:117-143]()

Sources: [README.md:107-111](), [docs/getting-started/quickstart.mdx:117-143]()

## CLI and Tooling
FastMCP includes a comprehensive CLI for development and deployment:
*   `fastmcp run`: Starts a server with auto-reload and module support. [docs/cli/overview.mdx:20-20]()
*   `fastmcp dev apps`: Preview interactive tool UIs locally. [docs/cli/overview.mdx:21-21]()
*   `fastmcp version`: Verify installation and environment details. [docs/cli/overview.mdx:34-34]()
*   `fastmcp-remote`: A standalone bridge that connects stdio-only MCP hosts to remote HTTP/SSE servers. [README.md:111-111]()

Sources: [docs/cli/overview.mdx:10-35](), [README.md:107-111]()

---

