# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/outbound-referrer.js](docs/outbound-referrer.js)
- [docs/updates.mdx](docs/updates.mdx)
- [docs/v2/changelog.mdx](docs/v2/changelog.mdx)
- [docs/v2/getting-started/installation.mdx](docs/v2/getting-started/installation.mdx)
- [docs/v2/getting-started/quickstart.mdx](docs/v2/getting-started/quickstart.mdx)
- [docs/v2/updates.mdx](docs/v2/updates.mdx)
- [docs/v3/changelog.mdx](docs/v3/changelog.mdx)
- [tests/test_upgrade_from_v3.py](tests/test_upgrade_from_v3.py)

</details>



## Purpose and Scope
This page covers the installation procedures, quickstart patterns for building a first FastMCP server and client, interactive tool UIs via Prefab components, and structured upgrade paths from FastMCP 3, MCP SDK v1/v2, and low-level SDK implementations. FastMCP provides a high-level, declarative framework over the Model Context Protocol (MCP), handling protocol serialization, capability negotiation, and transport abstractions automatically.

Sources: `[docs/getting-started/quickstart.mdx:6-8](), [tests/test_upgrade_from_v3.py:1-18]()`

---

## Installation

FastMCP is distributed as a stable package on PyPI. The core `fastmcp` package acts as a wrapper around `fastmcp-slim`, resolving both packages together.

```bash
pip install "fastmcp>=4"
```

In a `pyproject.toml` file:

```toml
[project]
dependencies = ["fastmcp>=4"]
```

Sources: `[docs/updates.mdx:9-17]()`

---

## Quickstart: First Server and Client

A FastMCP server instantiates the `FastMCP` class to manage components like tools, resources, and prompts. Tools are registered using decorators like `@mcp.tool`, and the server executes via built-in transport bindings (`stdio` or `http`).

### Defining a Server and Tool

```python
from fastmcp import FastMCP

mcp = FastMCP("My MCP Server")

@mcp.tool
def greet(name: str) -> str:
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run(transport="http", port=8000)
```

### Connecting with a Client

The `Client` class handles transport negotiation and RPC invocation asynchronously:

```python
import asyncio
from fastmcp import Client

client = Client("http://localhost:8000/mcp")

async def call_tool(name: str):
    async with client:
        result = await client.call_tool("greet", {"name": name})
        print(result)

asyncio.run(call_tool("Ford"))
```

### Server Execution Architecture

```mermaid
graph TD
    ClientApp["Client"] -->|HTTP/JSON-RPC| StreamableHTTP["StreamableHttpTransport"]
    StreamableHTTP --> FastMCPInstance["FastMCP"]
    FastMCPInstance --> ToolRegistry["ToolRegistry"]
    ToolRegistry --> GreetFunc["FunctionTool"]
```
Sources: `[docs/getting-started/quickstart.mdx:10-113]()`

---

## Giving Your Tool a UI

Tools normally return text, but any tool can return an interactive UI component tree when the `apps` extra is installed (`pip install "fastmcp[apps]"`). By setting `app=True` on the tool decorator, FastMCP wires up renderers automatically using Prefab components.

```python
from prefab_ui.app import PrefabApp
from prefab_ui.components import Column, Heading, Text, Badge, Row
from fastmcp import FastMCP

mcp = FastMCP("My MCP Server")

@mcp.tool(app=True)
def greet(name: str) -> PrefabApp:
    """Greet someone with a visual card."""
    with Column(gap=4, css_class="p-6") as view:
        Heading(f"Hello, {name}!")
        with Row(gap=2, align="center"):
            Text("Status")
            Badge("Greeted", variant="success")

    return PrefabApp(view=view)
```

Sources: `[docs/getting-started/quickstart.mdx:118-145]()`

---

## Upgrade Paths

FastMCP supports migration paths from previous major versions and official MCP SDK variants.

### Upgrading from FastMCP 3
FastMCP 4 absorbs schema and field renaming internally (e.g., camelCase wire models mapping to snake_case Python attributes). Common servers using `FastMCP`, `Client`, `create_proxy`, and `Depends` upgrade cleanly.

Sources: `[tests/test_upgrade_from_v3.py:67-140]()`

### Upgrading from MCP SDK v1 (FastMCP 1.0)
Servers previously imported `FastMCP` from `mcp.server.fastmcp`. In FastMCP 4, imports migrate to the top-level package namespace:

```python
# Before
from mcp.server.fastmcp import FastMCP

# After
from fastmcp import FastMCP
```

Sources: `[docs/v2/getting-started/installation.mdx:64-77]()`

### Upgrading from MCP SDK v2 (`MCPServer`)
Servers implemented using the high-level `MCPServer` class migrate by renaming the class constructor and adapting context properties (`ctx.mcp_server` becomes `ctx.fastmcp`).

Sources: `[docs/getting-started/quickstart.mdx:13-21]()`

### Upgrading from Low-Level SDK (`Server`)
Low-level implementations utilizing explicit handler dictionaries (`on_list_tools`, `on_call_tool`) replace manual JSON Schema handling with declarative Python type hints managed by FastMCP:

### Protocol and Architecture Migration Flow

```mermaid
graph TD
    LowLevelServer["Server"] -->|Manual JSON-RPC & Dispatch| CustomRouting["CustomRoutingLogic"]
    FastMCPClass["FastMCP"] -->|Decorator `@mcp.tool`| DerivedSchema["FunctionTool & Type Introspection"]
```
Sources: `[tests/test_upgrade_from_v3.py:1-66]()`

---

# Page: Examples Gallery

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_file.py](examples/get_file.py)
- [examples/skills/README.md](examples/skills/README.md)
- [examples/skills/server.py](examples/skills/server.py)
- [fastmcp_slim/fastmcp/skills/_snapshot.py](fastmcp_slim/fastmcp/skills/_snapshot.py)
- [tests/skills/test_directory_provider.py](tests/skills/test_directory_provider.py)
- [tests/skills/test_models.py](tests/skills/test_models.py)
- [tests/skills/test_skill.py](tests/skills/test_skill.py)

</details>



This wiki page provides a comprehensive tour of the `examples/` directory in the FastMCP repository. It covers production-grade reference implementations including the `smart_home` composite server, `atproto_mcp` (Bluesky integration), `skills` (Agent Skills over MCP), interactive `apps` demos, `code_mode`, `tasks`, and `testing_demo`. Each subsection examines implementation details, data flow, key classes, and execution guidelines.

Sources: [`examples/smart_home/README.md:1-68](), [`examples/atproto_mcp/README.md:1-156](), [`examples/skills/README.md:1-32]()

---

## 1. Smart Home Composite Server (`smart_home`)

The `smart_home` example demonstrates server composition, namespace partitioning, lifespan-managed hardware connections, and dependency injection [examples/smart_home/README.md:1-7](). It unifies Philips Hue V2 lights and an Amazon Fire TV into a single multi-server architecture.

### Implementation and Data Flow

The hub server is defined in `examples/smart_home/src/smart_home/hub.py`, where independent subsystem servers (`lights_mcp` and `fire_tv_mcp`) are mounted with explicit namespaces [examples/smart_home/src/smart_home/hub.py:1-7]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserAgentRequestHueLights"] -->|Calls| B["HubServerNamespaceHue"]
        C["UserAgentRequestFireTV"] -->|Calls| D["HubServerNamespaceFireTV"]
    end

    subgraph "CodeEntitySpace"
        B -->|MountedVia| E["hub_mcp.mount(lights_mcp, namespace='hue') [examples/smart_home/src/smart_home/hub.py:6-6]"]
        D -->|MountedVia| F["hub_mcp.mount(fire_tv_mcp, namespace='fire_tv') [examples/smart_home/src/smart_home/hub.py:7-7]"]
        E -->|ExecutesTool| G["read_lights() [examples/smart_home/src/smart_home/lights/server.py:48-70]"]
        F -->|ExecutesClient| H["FireTVConnection.get() [examples/smart_home/src/smart_home/fire_tv/client.py:54-74]"]
        G -->|ResolvesDependency| I["get_bridge() [examples/smart_home/src/smart_home/lights/server.py:49-49]"]
        H -->|UsesLifespanContext| J["fire_tv_lifespan() [examples/smart_home/src/smart_home/fire_tv/client.py:81-94]"]
    end
```
Sources: [`examples/smart_home/src/smart_home/hub.py:1-8](), [`examples/smart_home/src/smart_home/lights/server.py:47-70](), [`examples/smart_home/src/smart_home/fire_tv/client.py:54-94]()

Lifespan context managers handle connection lifecycles. For instance, `fire_tv_lifespan` yields an active `FireTVConnection` bound to the server instance [examples/smart_home/src/smart_home/fire_tv/client.py:81-94](), which tools inject using `CurrentContext()` [examples/smart_home/src/smart_home/fire_tv/client.py:96-103]().

Sources: [`examples/smart_home/src/smart_home/fire_tv/client.py:81-103]()

---

## 2. ATProto / Bluesky Integration (`atproto_mcp`)

The `atproto_mcp` example exposes a public API for the AT Protocol (Bluesky), demonstrating read-only resources and complex parameterized mutation tools [examples/atproto_mcp/README.md:1-21]().

### Resources and Unified Mutation Tools

The server registers endpoints in `examples/atproto_mcp/src/atproto_mcp/server.py`. Read-only state queries are exposed via `@atproto_mcp.resource`, while state-changing actions use `@atproto_mcp.tool` with Pydantic field validations [examples/atproto_mcp/src/atproto_mcp/server.py:28-149]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CheckBlueskyProfileStatus"] -->|ReadsResource| B["atproto://profile/status"]
        C["CreateMultipartPostWithImages"] -->|CallsTool| D["post(...)"]
        E["CreateThreadWithAutomaticLinking"] -->|CallsTool| F["create_thread(...)"]
    end

    subgraph "CodeEntitySpace"
        B -->|ResolvesTo| G["atproto_status() [examples/atproto_mcp/src/atproto_mcp/server.py:29-32]"]
        D -->|ResolvesTo| H["post(...) [examples/atproto_mcp/src/atproto_mcp/server.py:48-85]"]
        F -->|ResolvesTo| I["create_thread(...) [examples/atproto_mcp/src/atproto_mcp/server.py:129-149]"]
        G -->|DelegatesTo| J["_atproto.get_profile_info() [examples/atproto_mcp/src/atproto_mcp/server.py:32-32]"]
        H -->|DelegatesTo| K["_atproto.create_post(...) [examples/atproto_mcp/src/atproto_mcp/server.py:83-85]"]
    end
```
Sources: [`examples/atproto_mcp/src/atproto_mcp/server.py:28-150]()

Clients interact with these endpoints asynchronously using the FastMCP `Client` context manager as shown in `examples/atproto_mcp/demo.py` [examples/atproto_mcp/demo.py:20-40]().

Sources: [`examples/atproto_mcp/demo.py:20-40]()

---

## 3. Agent Skills over MCP (`skills`)

The `skills` example demonstrates how to publish agent skill folders over MCP using `SkillsDirectoryProvider` [examples/skills/README.md:1-7](). Each skill folder contains a `SKILL.md` file with strict frontmatter parsing and supporting reference files.

### Implementation and Data Flow

The server initializes a `FastMCP` instance equipped with a `SkillsDirectoryProvider` pointing to local sample skill folders [examples/skills/server.py:1-13]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ListAvailableSkills"] -->|InvokesExtension| B["ClientListSkills"]
        C["ReadSkillInstructions"] -->|ReadsResource| D["skill://ops/deploy/SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        B -->|DiscoversVia| E["SkillsDirectoryProvider [examples/skills/server.py:9-9]"]
        D -->|ParsedBy| F["parse_frontmatter() [fastmcp_slim/fastmcp/skills/_snapshot.py:58-83]"]
        E -->|ValidatesFolders| G["scan_files() [fastmcp_slim/fastmcp/skills/_snapshot.py:86-99]"]
        F -->|ProducesModel| H["SkillFrontmatter [fastmcp_slim/fastmcp/skills/_snapshot.py:70-70]"]
    end
```
Sources: [`examples/skills/server.py:1-13](), [`fastmcp_slim/fastmcp/skills/_snapshot.py:58-99]()

Clients connect using `SkillsClientExtension`, discovering skills, reading complete definitions, and exporting them dynamically [examples/skills/README.md:10-19]().

Sources: [`examples/skills/README.md:1-32](), [`fastmcp_slim/fastmcp/skills/_snapshot.py:1-100]()

---

## 4. Interactive Apps Demos (`apps`)

The `examples/apps/` directory showcases rich user interfaces embedded within MCP workflows. A prominent example is `media_picker`, which coordinates agent-discovered media links with user selection widgets [examples/smart_home/README.md:46-50]().

### Key Characteristics
* **Prefab UI Integration**: Utilizes UI components for interactive decision-making.
* **Streamable Transports**: Bridges server-side tools with client rendering layers via custom resource schemes (`ui://`).

Sources: [`examples/smart_home/README.md:40-54]()

---

## 5. Code Mode, Auth Samples, and Tasks (`code_mode`, `auth`, `tasks`)

Additional example directories illustrate specialized capabilities:
* **`code_mode`**: Demonstrates safe execution sandboxes and code generation patterns for agent tool invocation.
* **`auth`**: Sample implementations of token authentication, OAuth flows, and scope-based permissions.
* **`tasks`**: Background execution models leveraging `fastmcp-tasks` for long-running operations and progress reporting.
* **`get_file.py`**: A standalone script demonstrating file returning mechanisms and URL-fetched PDF ingestion with `ToolAnnotations` [examples/get_file.py:1-40]().

Sources: [`examples/get_file.py:1-41]()

---

## 6. Testing Demo (`testing_demo`)

The `examples/testing_demo/` package provides canonical testing patterns for FastMCP servers. It validates tool execution and client-server contract compliance using `pytest` and async fixtures.

### Execution Pattern
Tests instantiate servers directly within async test loops, invoking tools via `FastMCP` client harnesses without requiring physical network bindings or subprocess spawning.

Sources: [`examples/testing_demo/uv.lock:1-24]()

---

## 7. How to Run the Examples

All examples use `uv` for dependency management and execution isolation. Follow these standard steps to run any example from the repository root:

| Example Directory | Setup Command | Execution Command |
| :--- | :--- | :--- |
| `examples/smart_home` | `cd examples/smart_home && uv sync` | `uv run smart-home` [examples/smart_home/README.md:10-33]() |
| `examples/atproto_mcp` | `cd examples/atproto_mcp && uv pip install -e .` | `uv run atproto-mcp` [examples/atproto_mcp/README.md:32-40]() |
| `examples/skills` | `cd examples && uv sync` | `uv run python -m examples.skills.server` [examples/skills/README.md:21-25]() |
| `examples/testing_demo` | `cd examples/testing_demo && uv sync` | `uv run pytest` |

Sources: [`examples/smart_home/README.md:10-33](), [`examples/atproto_mcp/README.md:32-40](), [`examples/skills/README.md:21-25]()

---

# Page: Architecture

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

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/apps/architecture.mdx](docs/apps/architecture.mdx)
- [docs/apps/fastmcp-app.mdx](docs/apps/fastmcp-app.mdx)
- [docs/servers/resources.mdx](docs/servers/resources.mdx)
- [fastmcp_slim/fastmcp/apps/app.py](fastmcp_slim/fastmcp/apps/app.py)
- [fastmcp_slim/fastmcp/resources/template.py](fastmcp_slim/fastmcp/resources/template.py)
- [fastmcp_slim/fastmcp/server/providers/addressing.py](fastmcp_slim/fastmcp/server/providers/addressing.py)
- [fastmcp_slim/fastmcp/server/providers/base.py](fastmcp_slim/fastmcp/server/providers/base.py)
- [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py](fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py)
- [fastmcp_slim/fastmcp/tools/base.py](fastmcp_slim/fastmcp/tools/base.py)
- [tests/apps/test_tool_names.py](tests/apps/test_tool_names.py)
- [tests/resources/test_resource_template.py](tests/resources/test_resource_template.py)
- [tests/server/providers/test_addressing.py](tests/server/providers/test_addressing.py)

</details>



## Purpose and Scope

This document describes the component system that provides the core abstractions for Tools, Resources, Resource Templates, and Prompts in FastMCP. It covers the base classes, result types, component lifecycle, identification and versioning mechanisms, and metadata handling. For information about how components are registered and aggregated from multiple sources, see [2.2 Provider and Transform Pattern](). For details about building specific component types, see [3. Building Servers]().

Sources: [fastmcp_slim/fastmcp/utilities/components.py:74-122]()

## Component Architecture

The component system is built on a unified base class hierarchy that provides shared infrastructure for all MCP capabilities. Each component type extends `FastMCPComponent` and implements type-specific behavior while inheriting common functionality for identification, versioning, tagging, and task execution.

### Component Class Hierarchy

The following diagram illustrates the relationship between the base component class and the specific MCP entities.

**Component Type Hierarchy**
```mermaid
classDiagram
    class FastMCPComponent {
        +str KEY_PREFIX
        +str name
        +str version
        +str title
        +str description
        +set tags
        +dict meta
        +TaskConfig task_config
        +str key
        +make_key(identifier) str
        +get_meta() dict
    }
    
    class Tool {
        +str KEY_PREFIX = "tool"
        +dict parameters
        +dict output_schema
        +ToolAnnotations annotations
        +ToolExecution execution
        +float timeout
        +AuthCheck auth
        +run(arguments) ToolResult
        +_run(arguments, task_meta) ToolResult|CreateTaskResult
        +to_mcp_tool() MCPTool
    }
    
    class Resource {
        +str KEY_PREFIX = "resource"
        +AnyUrl uri
        +str mime_type
        +Annotations annotations
        +AuthCheck auth
        +read() str|bytes|ResourceResult
        +_read(task_meta) ResourceResult|CreateTaskResult
        +to_mcp_resource() SDKResource
    }
    
    class ResourceTemplate {
        +str KEY_PREFIX = "template"
        +str uri_template
        +str mime_type
        +dict parameters
        +Annotations annotations
        +AuthCheck auth
        +matches(uri) dict|None
        +read(arguments) str|bytes|ResourceResult
        +_read(uri, params, task_meta) ResourceResult|CreateTaskResult
        +create_resource(uri, params) Resource
        +to_mcp_template() SDKResourceTemplate
    }
    
    class Prompt {
        +str KEY_PREFIX = "prompt"
        +list arguments
        +AuthCheck auth
        +render(arguments) str|list|PromptResult
        +_render(arguments, task_meta) PromptResult|CreateTaskResult
        +to_mcp_prompt() SDKPrompt
    }
    
    FastMCPComponent <|-- Tool
    FastMCPComponent <|-- Resource
    FastMCPComponent <|-- ResourceTemplate
    FastMCPComponent <|-- Prompt
```

Sources: [fastmcp_slim/fastmcp/utilities/components.py:74-122](), [fastmcp_slim/fastmcp/resources/template.py:167-190](), [fastmcp_slim/fastmcp/tools/base.py:153-188](), [fastmcp_slim/fastmcp/prompts/base.py:107-111]()

## FastMCPComponent Base Class

The `FastMCPComponent` class at [fastmcp_slim/fastmcp/utilities/components.py:74-213]() provides the foundation for all component types. It implements shared functionality that applies uniformly across Tools, Resources, Resource Templates, and Prompts.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `KEY_PREFIX` | `ClassVar[str]` | Type-specific prefix for component keys ("tool", "resource", "template", "prompt") |
| `name` | `str` | Component identifier (name for tools/prompts, URI for resources) |
| `version` | `str \| None` | Optional version identifier for coexisting versions |
| `title` | `str \| None` | Display title for user interfaces |
| `description` | `str \| None` | Human-readable description |
| `icons` | `list[Icon] \| None` | Optional icons for UI display |
| `tags` | `set[str]` | Tags for filtering and categorization |
| `meta` | `dict[str, Any] \| None` | Component-level metadata |
| `task_config` | `TaskConfig` | Background task execution configuration (SEP-2663) |

Sources: [fastmcp_slim/fastmcp/utilities/components.py:92-122]()

### Component Key System

Each component has a globally unique `key` property that combines its type prefix, identifier, and version. The `@` suffix is always present to enable unambiguous parsing of keys, as URIs may contain `@` characters.

**Component Key Construction**
```
Format: "{KEY_PREFIX}:{identifier}@{version}"
Examples: 
  - "tool:my_tool@v2"
  - "tool:my_tool@"  (unversioned)
  - "resource:file://x.txt@"
  - "template:data://{id}@v1"
```

Key prefixes are defined as class variables:
- `Tool.KEY_PREFIX = "tool"` [fastmcp_slim/fastmcp/tools/base.py:156]()
- `Resource.KEY_PREFIX = "resource"` [fastmcp_slim/fastmcp/resources/base.py:101]()
- `ResourceTemplate.KEY_PREFIX = "template"` [fastmcp_slim/fastmcp/resources/template.py:170]()
- `Prompt.KEY_PREFIX = "prompt"` [fastmcp_slim/fastmcp/prompts/base.py:108]()

Sources: [fastmcp_slim/fastmcp/utilities/components.py:125-159](), [fastmcp_slim/fastmcp/resources/template.py:170]()

### Component Metadata

The `get_meta()` method returns a dictionary that always includes a `fastmcp` namespace containing tags and version info. Internal keys (prefixed with `_`) are filtered out from the `fastmcp` namespace before serialization to ensure clean public metadata.

Sources: [fastmcp_slim/fastmcp/utilities/components.py:161-187]()

## Component Types

### Tool

The `Tool` class (implemented as `FunctionTool` at [fastmcp_slim/fastmcp/tools/function_tool.py:112-213]()) represents executable operations. Tools transform regular Python functions into capabilities that LLMs can invoke during conversations.

| Attribute | Type | Description |
|-----------|------|-------------|
| `fn` | `Callable` | The underlying Python function to execute |
| `parameters` | `dict[str, Any]` | JSON schema for tool input parameters (inferred from `fn`) |
| `output_schema` | `dict[str, Any] \| None` | JSON schema for structured output |
| `annotations` | `ToolAnnotations \| None` | Additional tool metadata (e.g. `readOnlyHint`, `idempotentHint`) |
| `timeout` | `float \| None` | Execution timeout in seconds |
| `run_in_thread` | `bool` | Whether to run sync functions in a thread pool |

Sources: [fastmcp_slim/fastmcp/tools/function_tool.py:112-140](), [fastmcp_slim/fastmcp/tools/base.py:95-162]()

### Resource

Resources provide read-only access to data. When a client requests a resource URI, FastMCP executes the corresponding definition and returns the content (text, JSON, or binary).

**Concrete Resource Implementations**
| Class | Source | Purpose |
|-------|--------|---------|
| `FunctionResource` | [fastmcp_slim/fastmcp/resources/function_resource.py:21-120]() | Wraps a Python function as a resource |
| `FileResource` | [fastmcp_slim/fastmcp/resources/base.py:101-101]() (tested in [tests/resources/test_file_resources.py:35-47]()) | Reads from a local file path (supports text/binary) |

Sources: [fastmcp_slim/fastmcp/resources/function_resource.py:21-120](), [fastmcp_slim/fastmcp/resources/base.py:101-120]()

### ResourceTemplate

`ResourceTemplate` at [fastmcp_slim/fastmcp/resources/template.py:167-190]() represents parameterized resources matching URIs using RFC 6570 URI templates.

**URI Template Matching Process**
```mermaid
graph LR
    subgraph "TemplateDefinition"
        Template["uri_template = 'data://{category}/{item_id}{?format,limit}'"]
    end
    
    subgraph "IncomingURI"
        URI["URI = 'data://users/123?format=json&limit=10'"]
    end
    
    subgraph "MatchingProcess"
        SplitURI["SplitURIIntoPathAndQuery"]
        BuildRegex["build_regex(template)"]
        MatchPath["RegexMatchOnPath"]
        ExtractQuery["extract_query_params(template)"]
        MergeParams["MergePathAndQuery"]
    end
    
    subgraph "ResultSpace"
        Params["params = {category: users, item_id: 123, format: json, limit: 10}"]
    end
    
    URI --> SplitURI
    Template --> BuildRegex
    SplitURI --> MatchPath
    BuildRegex --> MatchPath
    MatchPath --> ExtractQuery
    ExtractQuery --> MergeParams
    MergeParams --> Params
```

Sources: [fastmcp_slim/fastmcp/resources/template.py:35-116](), [tests/resources/test_resource_template.py:50-51]()

### Prompt

The `Prompt` class (implemented as `FunctionPrompt` at [fastmcp_slim/fastmcp/prompts/function_prompt.py:24-87]()) represents parameterized message templates. Prompts guide LLM behavior by providing structured conversational context.

| Attribute | Type | Description |
|-----------|------|-------------|
| `fn` | `Callable` | The underlying Python function to generate messages |
| `arguments` | `list[PromptArgument]` | List of arguments required to render the prompt |

Sources: [fastmcp_slim/fastmcp/prompts/function_prompt.py:24-40](), [tests/prompts/test_prompt.py:17-40]()

## Result Types and Data Flow

### Result Normalization

Components use specialized result types to handle normalization. `ResourceResult` at [fastmcp_slim/fastmcp/resources/base.py:26-98]() provides full control over contents, MIME types, and metadata. Tools return `ToolResult` for custom serialization control [fastmcp_slim/fastmcp/tools/base.py:95-162](). `ToolResult` can also carry an `is_error` flag to map execution errors to the protocol without raising exceptions [fastmcp_slim/fastmcp/tools/base.py:107-112]().

Sources: [fastmcp_slim/fastmcp/resources/base.py:26-98](), [fastmcp_slim/fastmcp/tools/base.py:95-162]()

### Execution and Task Submission

When a component is executed, FastMCP checks if it should be offloaded to a background task worker (SEP-2663) via `TaskConfig`. Sync functions are dispatched via `call_sync_fn_in_threadpool` if `run_in_thread` is True [fastmcp_slim/fastmcp/tools/function_tool.py:139-140]().

**Execution Data Flow**
```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Dispatcher as "ComponentDispatcher"
    participant Handler as "submit_to_docket()"
    participant Worker as "DocketWorker"
    participant Function as "PythonEntity(fn)"

    Client->>Dispatcher: call_tool(name, args)
    Dispatcher->>Dispatcher: CheckTaskConfig(TaskConfig)
    alt mode == "forbidden"
        Dispatcher->>Function: DirectExecution(call_sync_fn_in_threadpool)
        Function-->>Client: Result
    else mode == "supported" or "required"
        Dispatcher->>Handler: SubmitTask
        Handler->>Handler: SnapshotContext
        Handler->>Worker: QueueJob
        Handler-->>Client: CreateTaskResult(TaskId)
        Worker->>Function: ExecuteInBackground
        Function-->>Worker: Result
    end
```

Sources: [fastmcp_slim/fastmcp/utilities/components.py:119-122](), [fastmcp_slim/fastmcp/tools/function_tool.py:196-204](), [fastmcp_tasks/fastmcp_tasks/components.py:54-106]()

## Component Definition and Registration

FastMCP bridges "Natural Language Space" (how the LLM sees the tool or prompt) and "Code Entity Space" (how the Python code is structured) using decorators and parsing utilities.

**Bridging Tool Natural Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ToolName["ToolName: 'add'"]
        ToolDesc["Description: 'Add two numbers together'"]
        ToolSchema["JSONSchema: {a: integer, b: integer}"]
    end

    subgraph "CodeEntitySpace"
        PythonFn["@mcp.tool\ndef add(a: int, b: int): pass"]
        ParsedFn["FunctionIntrospection (function_parsing.py)"]
        CompInstance["FunctionTool (function_tool.py)"]
    end

    PythonFn --> ParsedFn
    ParsedFn --> CompInstance
    CompInstance -.-> ToolName
    CompInstance -.-> ToolDesc
    CompInstance -.-> ToolSchema
```

Sources: [fastmcp_slim/fastmcp/tools/function_tool.py:112-213](), [fastmcp_slim/fastmcp/tools/function_parsing.py:1-28]()

**Bridging Prompt Natural Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptName["PromptName: 'code_review'"]
        PromptDesc["Description: 'Review provided code snippet'"]
        PromptArgs["PromptArguments: {code: string}"]
    end

    subgraph "CodeEntitySpace"
        PromptFn["@mcp.prompt\ndef code_review(code: str) -> str: pass"]
        PromptIntrospect["PromptIntrospection (function_prompt.py)"]
        PromptInstance["FunctionPrompt (function_prompt.py)"]
    end

    PromptFn --> PromptIntrospect
    PromptIntrospect --> PromptInstance
    PromptInstance -.-> PromptName
    PromptInstance -.-> PromptDesc
    PromptInstance -.-> PromptArgs
```

Sources: [fastmcp_slim/fastmcp/prompts/function_prompt.py:24-87](), [tests/prompts/test_prompt.py:17-40]()

### Argument Transformation

For complex types, FastMCP performs automatic transformation between MCP's string-based protocol and Python's typed space using Pydantic TypeAdapters. `get_cached_typeadapter` [fastmcp_slim/fastmcp/utilities/types.py:45-120]() is used to minimize the cost of creating these adapters.

**Protocol Argument Transformation**
```mermaid
graph LR
    subgraph "ProtocolSpace"
        JSONInput["'{\"numbers\": [1, 2, 3]}'"]
    end

    subgraph "FastMCPTransformation"
        TypeAdapter["get_cached_typeadapter()"]
        Validator["PydanticValidation"]
    end

    subgraph "CodeEntitySpace"
        PythonList["list[int]"]
    end

    JSONInput --> TypeAdapter
    TypeAdapter --> Validator
    Validator --> PythonList
```

Sources: [fastmcp_slim/fastmcp/utilities/types.py:45-120](), [fastmcp_slim/fastmcp/tools/function_tool.py:164-174]()

## Component Versioning

Components support multiple coexisting versions through the `version` attribute. Version strings are coerced via `_coerce_version` [fastmcp_slim/fastmcp/utilities/components.py:52-71]() to ensure they are scalars (string, int, float) and do not contain reserved characters like `@`, which is used as a delimiter in the component `key`.

Sources: [fastmcp_slim/fastmcp/utilities/components.py:52-71](), [fastmcp_slim/fastmcp/utilities/components.py:154-159]()

---

# Page: Provider and Transform Pattern

# Provider and Transform Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/composition.mdx](docs/servers/composition.mdx)
- [docs/servers/transforms/namespace.mdx](docs/servers/transforms/namespace.mdx)
- [fastmcp_slim/fastmcp/client/mixins/resources.py](fastmcp_slim/fastmcp/client/mixins/resources.py)
- [fastmcp_slim/fastmcp/server/providers/proxy.py](fastmcp_slim/fastmcp/server/providers/proxy.py)
- [fastmcp_slim/fastmcp/server/transforms/namespace.py](fastmcp_slim/fastmcp/server/transforms/namespace.py)
- [tests/server/mount/test_resources.py](tests/server/mount/test_resources.py)
- [tests/server/providers/proxy/test_cache_refresh_races.py](tests/server/providers/proxy/test_cache_refresh_races.py)
- [tests/server/providers/test_transforming_provider.py](tests/server/providers/test_transforming_provider.py)

</details>



This page details FastMCP's provider and transform pattern, a two-stage architecture for aggregating and modifying MCP components (tools, resources, prompts) from multiple sources [fastmcp_slim/fastmcp/server/providers/base.py:77-107](). This pattern enables server composition, namespacing, filtering, provider-bundled extensions, and dynamic behavior without modifying core component definitions [fastmcp_slim/fastmcp/server/providers/base.py:124-146](), [docs/servers/composition.mdx:11-15]().

Sources: [fastmcp_slim/fastmcp/server/providers/base.py:77-147](), [docs/servers/composition.mdx:11-15]()

---

## Overview

FastMCP separates component discovery from component modification using two core abstractions:
1. **Providers**: Aggregate components from different sources, such as local registrations (`LocalProvider`), mounted servers (`FastMCPProvider`), remote proxies (`ProxyProvider`), or custom backends [fastmcp_slim/fastmcp/server/providers/base.py:77-107](), [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6]().
2. **Transforms**: Modify components dynamically as they flow from providers to clients, handling concerns like namespacing, renaming, and filtering [fastmcp_slim/fastmcp/server/providers/base.py:124-146](), [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42]().

**Key Classes:**
* `Provider`: Base abstract class for dynamic component providers [fastmcp_slim/fastmcp/server/providers/base.py:77-85]().
* `AggregateProvider`: Combines multiple child providers into a unified provider [fastmcp_slim/fastmcp/server/providers/aggregate.py:57-80]().
* `_WrappedProvider`: Internal provider class created by `wrap_transform()` for immutable transform composition [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-37]().
* `FastMCPProvider`: Wraps an existing `FastMCP` server instance to expose its components and delegate execution through its middleware chain [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-135]().
* `Namespace`: Transform subclass that prefixes component names and resource URIs [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42]().

Sources: [fastmcp_slim/fastmcp/server/providers/base.py:77-147](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:57-80](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-37](), [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42]()

---

## Provider Architecture

### The Provider Interface

The `Provider` base class defines protected `_list_*` and `_get_*` methods that subclasses override to provide dynamic content. Public methods handle automatic transform application [fastmcp_slim/fastmcp/server/providers/base.py:77-187]().

| Method | Purpose |
| :--- | :--- |
| `list_tools()` | Returns all tools with all provider-level transforms applied [fastmcp_slim/fastmcp/server/providers/base.py:184-187]() |
| `get_tool(name, version)` | Retrieves a specific tool by name, respecting transforms and version specs [fastmcp_slim/fastmcp/server/providers/base.py:189-210]() |
| `list_resources()` | Returns all resources with transforms applied [fastmcp_slim/fastmcp/server/providers/base.py:227-230]() |
| `get_resource(uri, version)` | Retrieves a resource by its transformed URI [fastmcp_slim/fastmcp/server/providers/base.py:232-246]() |
| `required_extensions()` | Declares protocol extensions bundled with this provider [fastmcp_slim/fastmcp/server/providers/base.py:98-107]() |

**Provider Semantics & Error Handling:**
* **Immutable Wrapping**: `wrap_transform()` returns a new `_WrappedProvider` instance instead of mutating the underlying provider, allowing safe composition without side effects [fastmcp_slim/fastmcp/server/providers/base.py:148-179](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-36]().
* **Graceful Degradation**: Errors encountered during `list_*` methods are logged and return empty collections, ensuring that a single failing provider does not disrupt the entire aggregation tree [fastmcp_slim/fastmcp/server/providers/base.py:90-93]().
* **Provider-Bundled Extensions**: Providers can bundle protocol extensions via `required_extensions()`. FastMCP automatically registers these extensions on receiving servers [fastmcp_slim/fastmcp/server/providers/base.py:98-107]().

Sources: [fastmcp_slim/fastmcp/server/providers/base.py:77-187](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-36]()

### AggregateProvider

`AggregateProvider` combines multiple child providers into a unified provider instance, serving as the primary engine for server composition and mounting [fastmcp_slim/fastmcp/server/providers/aggregate.py:57-80](), [docs/servers/composition.mdx:11-15]().

Title: "AggregateProvider and Provider Tree Data Flow"
```mermaid
graph TB
    subgraph CodeEntitySpace ["Code Entity Space"]
        AP["AggregateProvider"]
        LP["LocalProvider"]
        WP["_WrappedProvider"]
        FMP["FastMCPProvider"]
        
        AP -->|adds| LP
        AP -->|adds with namespace| WP
        AP -->|wraps server| FMP
        
        subgraph ExecutionMethods ["Execution Methods"]
            LT["list_tools()"]
            GT["get_tool(name)"]
            LE["required_extensions()"]
        end
        
        LT --> LP
        LT --> WP
        LT --> FMP
        GT --> LP
        GT --> WP
        GT --> FMP
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Combine multiple data sources"]
        NL2["Apply Namespace transform"]
        NL3["Delegate execution to server middleware"]
    end

    NL1 -.-> AP
    NL2 -.-> WP
    NL3 -.-> FMP
```
Sources: [fastmcp_slim/fastmcp/server/providers/aggregate.py:57-168](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-64]()

---

## Core Provider Types

### FastMCPProvider

When a FastMCP server is mounted or added as a provider, it is wrapped by `FastMCPProvider` [fastmcp_slim/fastmcp/server/providers/aggregate.py:145-149](). It exposes child components (`FastMCPProviderTool`, `FastMCPProviderResource`) that intercept execution calls and forward them to the child server's `call_tool()` or `read_resource()` methods [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-184](). This ensures that the child server's complete middleware chain, context variables, and extension interceptors execute correctly during invocation [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-122]().

Sources: [fastmcp_slim/fastmcp/server/providers/aggregate.py:145-149](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-184]()

### LocalProvider

`LocalProvider` manages static components registered directly via decorators (`@mcp.tool()`, `@mcp.resource()`) or programmatic additions [fastmcp_slim/fastmcp/server/providers/base.py:86](). Static components take precedence over dynamic providers during lookup searches [fastmcp_slim/fastmcp/server/providers/base.py:86]().

### ProxyProvider

`ProxyProvider` bridges remote or subprocess-based MCP servers into the local provider hierarchy via client factories [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6](). It maintains internal caching for tools, resources, and prompts with race condition safeguards for cache refreshes [tests/server/providers/proxy/test_cache_refresh_races.py:75-109]().

Sources: [fastmcp_slim/fastmcp/server/providers/base.py:86](), [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6](), [tests/server/providers/proxy/test_cache_refresh_races.py:75-109]()

---

## Transform Pattern

Transforms intercept and modify components as they flow through a provider. Each `Provider` maintains a sequence of active transforms [fastmcp_slim/fastmcp/server/providers/base.py:96-126]().

### Transform Execution Mechanism

* **List Transforms**: Modify collections of components (e.g., filtering, renaming, injecting synthetic tools) in a pure function style [fastmcp_slim/fastmcp/server/transforms/namespace.py:99-103]().
* **Get Transforms**: Intercept single-component lookups using a `call_next` continuation pattern, allowing transforms to map requested names back to backend identifiers before querying inner providers [fastmcp_slim/fastmcp/server/transforms/namespace.py:105-115](), [tests/server/providers/test_transforming_provider.py:151-158]().

Title: "Transform Application Pipeline"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLReq["List and invoke tools with prefix"]
        NLNs["Apply Namespace transform"]
        NLTs["Modify tool metadata"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Prov["Provider._list_tools()"]
        TrList["Transform.list_tools(tools)"]
        TrGet["Transform.get_tool(name, call_next)"]
        Transformed["Transformed Sequence[Tool]"]

        Prov --> TrList
        TrList --> TrGet
        TrGet --> Transformed
    end

    NLReq -.-> Prov
    NLNs -.-> TrList
    NLTs -.-> TrGet
```
Sources: [fastmcp_slim/fastmcp/server/providers/base.py:124-146](), [fastmcp_slim/fastmcp/server/transforms/namespace.py:99-115](), [tests/server/providers/test_transforming_provider.py:151-158]()

### Built-in Transforms

* **Namespace**: Prefixes tool and prompt names (e.g., `api_tool`) and namespaces resource URIs (`data://api/path`) to avoid collisions during server composition [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42](), [docs/servers/composition.mdx:113-145]().
* **ToolTransform**: Adjusts tool metadata, argument schemas, or renaming rules via `ToolTransformConfig` [fastmcp_slim/fastmcp/server/tools/tool_transform.py:1-30]().
* **Visibility Transforms**: Apply runtime filters based on component tags, names, or version specifications [fastmcp_slim/fastmcp/server/transforms/visibility.py:1-60]().

Sources: [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42](), [fastmcp_slim/fastmcp/server/tools/tool_transform.py:1-30](), [fastmcp_slim/fastmcp/server/transforms/visibility.py:1-60](), [docs/servers/composition.mdx:113-145]()

---

# Page: Context and Dependency Injection

# Context and Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



## Purpose and Scope

FastMCP decouples business logic from low-level protocol parameters by providing a dependency injection system powered by `uncalled-for`. Components declare runtime requirements via type annotations or parameter defaults, and FastMCP automatically resolves and injects these values during execution.

Sources: [fastmcp_slim/fastmcp/server/server.py:79-80]()

## Dependency Injection Engine

The dependency injection engine inspects component signatures at runtime, identifies injection markers like `Depends()` or type hints such as `Context`, and constructs the parameter graph. Dependency parameters are automatically stripped from the generated JSON schema so that clients never see internal injection arguments.

### Diagram: Dependency Resolution Pipeline

```mermaid
graph TB
    subgraph "Code Entity Space"
        UserComponent["FastMCP.tool / resource / prompt<br/>fastmcp.server.server:FastMCP"]
        DepAnnotation["Depends() / CurrentContext()<br/>fastmcp.server.dependencies"]
        Engine["uncalled-for Engine<br/>uncalled-for.resolution"]
    end

    subgraph "Execution Pipeline"
        Scan["Parameter Scanning<br/>inspect.signature()"]
        Resolve["resolve_dependencies()<br/>fastmcp.server.dependencies:resolve_dependencies"]
        ContextVarBind["bind_request_context()<br/>fastmcp.server.dependencies:bind_request_context"]
    end

    UserComponent --> DepAnnotation
    DepAnnotation --> Scan
    Scan --> Resolve
    ContextVarBind --> Resolve
    Resolve --> Engine
```
Sources: [fastmcp_slim/fastmcp/server/server.py:79-80](), [tests/server/middleware/test_middleware.py:143-148]()

## Context Object Architecture

The `Context` class (`fastmcp.server.context:Context`) provides an interface to session capabilities, including logging, progress reporting, session state management, and request metadata.

### Diagram: Context Capabilities & Code Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        CtxClass["Context<br/>fastmcp.server.context:Context"]
        CtxVar["fastmcp_request_ctx<br/>fastmcp.server.dependencies:fastmcp_request_ctx"]
    end

    subgraph "Capabilities"
        Logging["Logging Methods<br/>ctx.info() / ctx.error()"]
        Progress["Progress Reporting<br/>ctx.report_progress()"]
        State["State Management<br/>ctx.get_state() / ctx.set_state()"]
        Elicit["Elicitation<br/>ctx.elicit()"]
    end

    CtxVar --> CtxClass
    CtxClass --> Logging
    CtxClass --> Progress
    CtxClass --> State
    CtxClass --> Elicit
```
Sources: [tests/server/middleware/test_middleware.py:10](), [tests/server/middleware/test_middleware.py:143-148]()

## Built-in Dependencies and Accessors

FastMCP provides built-in dependency functions and injection tokens for accessing server state, HTTP layers, and request attributes:

| Injectable Dependency / Token | Function Accessor | Description |
|---------------------------------|---|---|
| `CurrentContext()` | `get_context()` | Injects the active `Context` instance. |
| `CurrentFastMCP()` | `get_server()` | Injects the parent `FastMCP` server instance. |
| `CurrentRequest()` | `get_http_request()` | Injects the Starlette `Request` (`starlette.requests:Request`) for HTTP/SSE transports. |
| `CurrentHeaders()` | `get_http_headers()` | Returns HTTP request headers with fallback support for background tasks. |

Sources: [fastmcp_slim/fastmcp/server/server.py:79-80]()

## Session State Management

`Context` exposes session-scoped state that persists across multiple requests within the same MCP session. State keys are isolated per session ID (derived from the `mcp-session-id` header on HTTP/SSE or generated locally for STDIO).

```python
@server.tool
async def update_counter(ctx: Context) -> int:
    val = await ctx.get_state("counter") or 0
    await ctx.set_state("counter", val + 1)
    return val + 1
```

Sources: [tests/server/middleware/test_middleware.py:10](), [tests/server/middleware/test_middleware.py:143-148]()

## Protocol Era and Context

FastMCP distinguishes between legacy handshake-era sessions and modern protocol versions. Certain context operations behave differently across eras:
- **Elicitation**: Imperative calls to `ctx.elicit()` are restricted to handshake-era connections and will raise an error on modern connections where input collection relies on declarative results (`InputRequiredResult`).

Sources: [fastmcp_slim/fastmcp/server/server.py:31-40]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/transports.mdx](docs/clients/transports.mdx)
- [fastmcp_slim/fastmcp/client/transports/config.py](fastmcp_slim/fastmcp/client/transports/config.py)
- [fastmcp_slim/fastmcp/client/transports/stdio.py](fastmcp_slim/fastmcp/client/transports/stdio.py)
- [fastmcp_slim/fastmcp/server/event_store.py](fastmcp_slim/fastmcp/server/event_store.py)
- [tests/client/client/test_session.py](tests/client/client/test_session.py)
- [tests/client/test_stdio.py](tests/client/test_stdio.py)
- [tests/client/test_stdio_session_kwargs.py](tests/client/test_stdio_session_kwargs.py)
- [tests/client/transports/test_config_tag_filters.py](tests/client/transports/test_config_tag_filters.py)
- [tests/server/test_event_store.py](tests/server/test_event_store.py)

</details>



The transport layer provides protocol abstraction between MCP clients and servers, enabling communication through multiple mechanisms: HTTP (Streamable HTTP), Server-Sent Events (SSE), STDIO subprocess pipes, and in-memory direct connections. This abstraction allows the same client and server code to work across different deployment scenarios without protocol-specific modifications.

## Transport Abstraction

FastMCP separates protocol concerns from application logic through a transport interface. All transport implementations provide the same core capability: establishing bidirectional communication channels for MCP protocol messages using read and write streams.

Title: Transport Hierarchy and Code Entities
```mermaid
graph TB
    subgraph "Client Side (fastmcp/client/transports/)"
        ClientTransport --> StreamableHttpTransport
        ClientTransport --> SSETransport
        ClientTransport --> StdioTransport
        ClientTransport --> FastMCPTransport
    end

    subgraph "Server Side (fastmcp/server/)"
        FastMCP -->|"http_app(transport='http')"| create_streamable_http_app
        FastMCP -->|"http_app(transport='sse')"| create_sse_app
        create_sse_app --> EventStore
    end
```

The transport implementations handle protocol-specific connection establishment and message framing, yielding streams for the MCP SDK's `ServerSession` or `ClientSession` to consume.

Sources: `[fastmcp_slim/fastmcp/client/transports/base.py:24-28]()`, `[fastmcp_slim/fastmcp/client/transports/http.py:31-32]()`, `[fastmcp_slim/fastmcp/client/transports/sse.py:33-34]()`, `[fastmcp_slim/fastmcp/server/http.py:25-26]()`, `[fastmcp_slim/fastmcp/server/event_store.py:52-53]()`

## Client-Side Transport Implementations

### StreamableHttpTransport

`StreamableHttpTransport` implements the MCP Streamable HTTP protocol. It is the recommended transport for production HTTP deployments due to its robust session management and authentication support. It recovers the session ID by capturing the `mcp-session-id` response header via an `httpx2` event hook. `[fastmcp_slim/fastmcp/client/transports/http.py:85-101]()`

Title: Streamable HTTP Client Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Transport as "StreamableHttpTransport"
    participant SDK as "streamable_http_client"
    participant HTTP as "httpx2.AsyncClient"
    
    Client->>Transport: "connect_session()"
    Transport->>HTTP: "_capture_session_id hook"
    Transport->>SDK: "streamable_http_client(url, auth, ...)"
    SDK->>HTTP: "POST /mcp (initialization)"
    HTTP-->>Transport: "Response with mcp-session-id"
    Transport->>Transport: "_capture_session_id(response)"
    Transport-->>Client: "ClientSession"
```

The transport supports passing custom headers which are propagated to the server. `[tests/client/test_streamable_http.py:170-180]()` It also handles complex authentication scenarios including OAuth and Bearer tokens. `[fastmcp_slim/fastmcp/client/transports/http.py:102-128]()`

Sources: `[fastmcp_slim/fastmcp/client/transports/http.py:31-101]()`, `[tests/client/test_streamable_http.py:182-189]()`

### SSETransport

`SSETransport` provides a client-side implementation for connecting to servers via Server-Sent Events. It supports custom paths and nested URL resolution, critical for servers mounted behind proxies. `[tests/client/test_sse.py:148-153]()`

It manages timeouts specifically for SSE streams through `sse_read_timeout`. `[fastmcp_slim/fastmcp/client/transports/sse.py:154-160]()`

Sources: `[fastmcp_slim/fastmcp/client/transports/sse.py:33-76]()`, `[tests/client/test_sse.py:159-171]()`

### StdioTransport

`StdioTransport` manages server subprocesses using standard input and output pipes. It handles command execution, environment variable propagation, and working directory configurations `[fastmcp_slim/fastmcp/client/transports/stdio.py:33-67]`. It includes session pooling via `keep_alive` semantics and connection locking to prevent race conditions during subprocess re-spawning `[fastmcp_slim/fastmcp/client/transports/stdio.py:97-128]`.

Sources: `[fastmcp_slim/fastmcp/client/transports/stdio.py:33-128]()`, `[tests/client/test_stdio.py:165-176]()`

### InMemory Transport

For testing and internal use, FastMCP provides an in-memory transport (`FastMCPTransport`) that connects a client directly to a server instance without network overhead. This is used extensively in the test suite to verify tool and resource logic. `[tests/test_compat.py:14-14]()`

Sources: `[tests/test_compat.py:14-14]()`, `[fastmcp_slim/fastmcp/client/transports/memory.py:1-10]()`

## Server-Side Transport Layer

Server-side transports are primarily implemented as ASGI applications using Starlette. The `TransportMixin` provides the logic to run the server in different modes (`stdio`, `http`, `sse`, `streamable-http`). `[fastmcp_slim/fastmcp/server/mixins/transport.py:68-73]()`

Sources: `[fastmcp_slim/fastmcp/server/mixins/transport.py:68-73]()`

### Event Management and Persistence

For stateful transports like SSE and Streamable HTTP, FastMCP uses an `EventStore` to manage message delivery and replay. This ensures that if a client temporarily disconnects, messages (like progress updates or elicitation requests) can be replayed. `[fastmcp_slim/fastmcp/server/event_store.py:52-81]()`

Title: SSE Event Replay Mechanism with Code Entities
```mermaid
graph TD
    subgraph "EventStore (event_store.py)"
        EventStore --> store_event
        EventStore --> replay_events_after
        store_event -->|"store_event(stream_id, message)"| AsyncKeyValue
        replay_events_after -->|"replay_events_after(event_id, callback)"| AsyncKeyValue
    end
    
    subgraph "Session Management (http.py)"
        FastMCPStreamableHTTPSessionManager --> EventStore
    end
```

The `EventStore` enforces a `max_events_per_stream` limit and a TTL to prevent memory leaks. It uses striped locks (`_LOCK_STRIPES = 64`) to serialize read-modify-write operations on stream event lists without global contention. `[fastmcp_slim/fastmcp/server/event_store.py:35-35]()`, `[fastmcp_slim/fastmcp/server/event_store.py:147-147]()`

Sources: `[fastmcp_slim/fastmcp/server/event_store.py:52-148]()`, `[tests/server/test_event_store.py:129-151]()`

### Protocol Era Negotiation

FastMCP supports dual-era protocol management, serving both legacy initialize-handshake protocol versions (such as `2025-11-25`) and modern discover-based protocol eras (such as `2026-07-28`) from the same underlying server object `[tests/server/test_protocol_eras.py:1-20]`. Depending on client capabilities and connection configurations, FastMCP negotiates the appropriate protocol handshake path dynamically, exposing the resolution status through flags like `legacy_only` on `MCPConfigTransport` `[fastmcp_slim/fastmcp/client/transports/config.py:116-128]`.

Sources: `[tests/server/test_protocol_eras.py:1-42]()`, `[fastmcp_slim/fastmcp/client/transports/config.py:116-128]()`

### HTTP Context and Dependencies

FastMCP provides utilities like `get_http_request()` to access the underlying Starlette `Request` object within tool or resource handlers. This is powered by an ASGI middleware that sets a context variable `_current_http_request`. `[fastmcp_slim/fastmcp/server/http.py:1-10]()`

This context is preserved even across background tasks via snapshotting, allowing workers to access the original request headers that triggered the task. `[tests/server/http/test_http_dependencies.py:180-186]()`

Sources: `[tests/server/http/test_http_dependencies.py:47-60]()`, `[tests/server/http/test_http_dependencies.py:189-192]()`, `[fastmcp_slim/fastmcp/server/http.py:1-10]()`

## Transport Security and SSL

Both `StreamableHttpTransport` and `SSETransport` support SSL verification configuration. Users can pass a boolean, a path to a CA bundle, or a custom `ssl.SSLContext`. `[fastmcp_slim/fastmcp/client/transports/http.py:40-41]()` This configuration is automatically propagated to authentication providers like `OAuth`. `[tests/client/transports/test_transports.py:165-175]()`

Title: SSL Propagation to Auth Entities
```mermaid
graph LR
    Client --> StreamableHttpTransport
    StreamableHttpTransport --> verify_factory
    verify_factory -->|"Injected into"| AuthProvider
    AuthProvider -->|"Creates"| AsyncClient
    AsyncClient -->|"verify=False"| Network
```

Sources: `[fastmcp_slim/fastmcp/client/transports/http.py:130-153]()`, `[tests/client/transports/test_transports.py:80-101]()`, `[tests/client/transports/test_transports.py:165-189]()`

---

# Page: Building Servers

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

# Page: FastMCP Server Basics

# FastMCP Server Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



## Purpose and Scope
This page covers the core architecture, initialization, configuration, lifespan management, pagination, argument completions, and component visibility features of the `FastMCP` server class. It details how FastMCP manages component registration via providers, handles server lifecycles using composable lifespan hooks, supports pagination for large lists, answers client completion requests, and configures server-level metadata and icons.

Sources: [docs/servers/server.mdx:10-20](), [tests/server/test_server.py:16-55](), [fastmcp_slim/fastmcp/server/lifespan.py:1-43](), [fastmcp_slim/fastmcp/server/server.py:1-120]()

---

## FastMCP Initialization and Configuration

The `FastMCP` class is the central orchestrator for building Model Context Protocol (MCP) servers in Python [docs/servers/server.mdx:10-12](). When initialized, a server can be assigned a name explicitly or given an auto-generated identifier [tests/server/test_server.py:18-19]().

```python
from fastmcp import FastMCP

mcp = FastMCP(
    name="MyServer",
    instructions="Server instructions for LLMs",
    version="1.0.0",
    list_page_size=50,
)
```

### Constructor Parameters
The constructor accepts metadata, composition parameters, and execution settings [docs/servers/server.mdx:94-181]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str \| None` | Auto-generated | Human-readable name (e.g., `FastMCP-{random_hex}`) [tests/server/test_server.py:18-19]() |
| `instructions` | `str \| None` | `None` | Behavioral description exposed to LLM clients [docs/servers/server.mdx:107-109]() |
| `version` | `str \| int \| float \| None` | `fastmcp.__version__` | Server version string [docs/servers/server.mdx:111-113]() |
| `website_url` | `str \| None` | `None` | Documentation or project website URL [docs/servers/server.mdx:115-119]() |
| `icons` | `list[Icon] \| None` | `None` | Visual icons with theme variants [docs/servers/server.mdx:121-125]() |
| `list_page_size` | `int \| None` | `None` | Default page size for tool/resource/prompt listings [fastmcp_slim/fastmcp/server/mixins/mcp_operations.py:151-152]() |
| `on_duplicate` | `Literal["warn", "error", "replace", "ignore"]` | `"warn"` | Handling strategy for duplicate component names [fastmcp_slim/fastmcp/server/server.py:171-173]() |

Sources: [docs/servers/server.mdx:94-181](), [tests/server/test_server.py:16-20](), [fastmcp_slim/fastmcp/server/server.py:157-179]()

---

## Server Architecture and Component Delegation

FastMCP delegates component storage and registration to providers [tests/server/test_server.py:53-55](). Direct decorators like `@mcp.tool`, `@mcp.resource`, and `@mcp.prompt` route directly to an internal `LocalProvider` instance [tests/server/test_server.py:56-93]().

Title: FastMCP Delegation Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ToolDec["@mcp.tool"]
        ResDec["@mcp.resource"]
        PromptDec["@mcp.prompt"]
    end

    subgraph "CodeEntitySpace"
        FastMCPInstance["FastMCP (fastmcp.server.server.FastMCP)"]
        LocalProv["LocalProvider (fastmcp.server.providers.LocalProvider)"]
        ToolStore["_tools: dict[str, Tool]"]
        ResStore["_resources: dict[str, Resource]"]
        PromptStore["_prompts: dict[str, Prompt]"]
    end

    ToolDec -- "registers to" --> FastMCPInstance
    ResDec -- "registers to" --> FastMCPInstance
    PromptDec -- "registers to" --> FastMCPInstance

    FastMCPInstance -- "delegates via _local_provider" --> LocalProv
    LocalProv --> ToolStore
    LocalProv --> ResStore
    LocalProv --> PromptStore
```

Sources: [tests/server/test_server.py:53-126](), [fastmcp_slim/fastmcp/server/server.py:77-81]()

---

## Lifespan and Lifecycle Management

FastMCP provides a composable lifespan system using the `@lifespan` decorator [fastmcp_slim/fastmcp/server/lifespan.py:1-3](). Lifespans manage asynchronous initialization and teardown of server-level resources (such as database connections or caches) and expose them through context dictionaries [fastmcp_slim/fastmcp/server/lifespan.py:11-24]().

```python
from fastmcp import FastMCP
from fastmcp.server.lifespan import lifespan

@lifespan
async def db_lifespan(server):
    conn = await connect_db()
    yield {"db": conn}
    await conn.close()

mcp = FastMCP("server", lifespan=db_lifespan)
```

Lifespans can be composed using the `|` operator via `ComposedLifespan`, or wrapped using `ContextManagerLifespan` for standard `@asynccontextmanager` generators [fastmcp_slim/fastmcp/server/lifespan.py:40-42,94-96]().

Sources: [fastmcp_slim/fastmcp/server/lifespan.py:1-202]()

---

## Server Operations: Pagination

To handle large inventories of tools, resources, or prompts, FastMCP supports server-side pagination through `list_page_size` and cursor-based navigation [fastmcp_slim/fastmcp/server/mixins/mcp_operations.py:56-70,149-152]().

Title: Pagination Processing Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ListReq["ListRequest"]
    end

    subgraph "CodeEntitySpace"
        ClientReq["client.list_tools()"]
        MCPHandler["MCPOperationsMixin._on_list_tools (fastmcp.server.mixins.mcp_operations)"]
        ApplyPag["_apply_pagination (fastmcp.server.mixins.mcp_operations)"]
        PagSeq["paginate_sequence (fastmcp.utilities.pagination)"]
    end

    ListReq --> ClientReq
    ClientReq -- "requests list" --> MCPHandler
    MCPHandler -- "fetches sequence" --> ApplyPag
    ApplyPag -- "slices with cursor/page_size" --> PagSeq
    PagSeq -- "returns page & next_cursor" --> MCPHandler
```

If `list_page_size` is configured, `_apply_pagination()` delegates to `paginate_sequence()`, returning a chunked subset of items and an encoded cursor string [fastmcp_slim/fastmcp/server/mixins/mcp_operations.py:56-70](). Malformed cursors raise `ValueError`, which is translated into an `MCPError` with code `INVALID_PARAMS` [fastmcp_slim/fastmcp/server/mixins/mcp_operations.py:67-70]().

Sources: [fastmcp_slim/fastmcp/server/mixins/mcp_operations.py:56-70](), [tests/server/test_pagination.py:125-157]()

---

## Argument Completions

FastMCP servers can suggest values while users type prompt arguments or resource template parameters by registering a completion handler with the `@mcp.completion` decorator [docs/servers/completions.mdx:12-18]().

```python
from fastmcp import FastMCP
from mcp.types import PromptReference

mcp = FastMCP("Completion Server")

@mcp.prompt
def write_poem(theme: str) -> str:
    return f"Write a poem about {theme}"

@mcp.completion
def complete(ref, argument, context):
    if isinstance(ref, PromptReference) and ref.name == "write_poem":
        if argument.name == "theme":
            options = ["nature", "love", "adventure"]
            return [o for o in options if o.startswith(argument.value)]
    return None
```

The completion handler accepts three arguments:
- `ref`: A `PromptReference` or `ResourceTemplateReference` [docs/servers/completions.mdx:43]().
- `argument`: A `CompletionArgument` containing the parameter `name` and partial `value` [docs/servers/completions.mdx:44]().
- `context`: A `CompletionContext` containing already-supplied arguments [docs/servers/completions.mdx:45]().

Registering a completion handler automatically advertises the `completions` server capability during initialization [tests/server/test_completions.py:77-83](). Handlers can return a list of strings, `None`, or a `Completion` object with pagination hints (`total`, `has_more`) [docs/servers/completions.mdx:115-121]().

Sources: [docs/servers/completions.mdx:1-166](), [tests/server/test_completions.py:31-83]()

---

## Component Visibility, Metadata, and Icons

Servers and individual components support rich metadata, website URLs, and icons with theme variants (`light` or `dark`) [docs/servers/icons.mdx:11-32,114-118]() for client user interfaces [docs/servers/icons.mdx:11]().

```python
from fastmcp import FastMCP
from mcp.types import Icon

mcp = FastMCP(
    name="WeatherService",
    website_url="https://weather.example.com",
    icons=[
        Icon(src="https://weather.example.com/icon-light.png", theme="light"),
        Icon(src="https://weather.example.com/icon-dark.png", theme="dark"),
    ]
)
```

Icons can also be attached to tools, resources, resource templates, and prompts using the `icons` parameter on their respective decorators or constructors [docs/servers/icons.mdx:62-113]() or generated from local files using the `Image` utility class [docs/servers/icons.mdx:173-189]().

Sources: [docs/servers/icons.mdx:1-191](), [tests/server/test_icons.py:13-201]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/apps/architecture.mdx](docs/apps/architecture.mdx)
- [docs/apps/fastmcp-app.mdx](docs/apps/fastmcp-app.mdx)
- [fastmcp_slim/fastmcp/apps/app.py](fastmcp_slim/fastmcp/apps/app.py)
- [fastmcp_slim/fastmcp/server/providers/addressing.py](fastmcp_slim/fastmcp/server/providers/addressing.py)
- [fastmcp_slim/fastmcp/server/providers/base.py](fastmcp_slim/fastmcp/server/providers/base.py)
- [fastmcp_slim/fastmcp/tools/base.py](fastmcp_slim/fastmcp/tools/base.py)
- [tests/apps/test_tool_names.py](tests/apps/test_tool_names.py)
- [tests/server/providers/test_addressing.py](tests/server/providers/test_addressing.py)
- [tests/server/test_hashed_tool_dispatch.py](tests/server/test_hashed_tool_dispatch.py)

</details>



This page documents how to define, register, and execute tools in FastMCP servers. Tools are Python functions exposed through the MCP protocol that allow LLM clients to perform actions, query data, and execute code.

For information about resources (read-only data access), see [Resources and Templates](3.3). For prompt templates, see [Prompts](3.4). For background task execution, see [Background Tasks](3.5).

## Overview

Tools are the core building blocks that allow your LLM to interact with external systems, execute code, and access data not present in its training data [docs/servers/tools.mdx:10-11](). In FastMCP, tools transform regular Python functions into capabilities that LLMs can invoke during conversations [docs/servers/tools.mdx:13-14]().

When an LLM decides to use a tool:
1. It sends a request with parameters based on the tool's schema [docs/servers/tools.mdx:15-15]().
2. FastMCP validates these parameters against your function's signature [docs/servers/tools.mdx:16-16]().
3. Your function executes with the validated inputs [docs/servers/tools.mdx:17-17]().
4. The result is returned to the LLM, which can use it in its response [docs/servers/tools.mdx:18-19]().

Sources: [docs/servers/tools.mdx:10-21]()

## Tool Class Hierarchy

"Tool Component Hierarchy"
```mermaid
graph TB
    subgraph "Code Entity Space"
        FastMCPComponent["FastMCPComponent<br/>(utilities/components.py:27)"]
        Tool["Tool<br/>(tools/base.py:207)"]
        FunctionTool["FunctionTool<br/>(tools/function_tool.py:91)"]
        TransformedTool["TransformedTool<br/>(tools/tool_transform.py:235)"]
        ToolResult["ToolResult<br/>(tools/base.py:95)"]
        TaskConfig["TaskConfig<br/>(utilities/tasks.py:29)"]
    end

    subgraph "Natural Language Space"
        Base["Base Component"]
        GenericTool["Generic Tool Definition"]
        FuncTool["Function-based Tool"]
        WrapTool["Transformed/Wrapped Tool"]
    end

    FastMCPComponent --- Base
    Tool --- GenericTool
    FunctionTool --- FuncTool
    TransformedTool --- WrapTool

    FastMCPComponent --> Tool
    Tool --> FunctionTool
    Tool --> TransformedTool
    
    Tool -->|"has"| ToolResult
    Tool -->|"has"| TaskConfig
    
    FunctionTool -->|"wraps"| UserFunction["User Function<br/>(Python callable)"]
```

**Tool Class Structure**

The `Tool` class [fastmcp_slim/fastmcp/tools/base.py:207-234]() extends `FastMCPComponent` [fastmcp_slim/fastmcp/utilities/components.py:27-111]() and provides:
- `parameters`: JSON schema for input parameters [fastmcp_slim/fastmcp/tools/base.py:213-213]().
- `output_schema`: Optional JSON schema for structured output [fastmcp_slim/fastmcp/tools/base.py:215-215]().
- `annotations`: MCP tool annotations (hints about behavior) [fastmcp_slim/fastmcp/tools/base.py:218-218]().
- `task_config`: Background task execution configuration [fastmcp_slim/fastmcp/utilities/components.py:53-53]().
- `auth`: Authorization checks [fastmcp_slim/fastmcp/tools/base.py:222-222]().
- `timeout`: Execution timeout in seconds [fastmcp_slim/fastmcp/tools/base.py:228-228]().

`FunctionTool` wraps user-defined Python functions and handles parameter parsing and thread-pool execution [fastmcp_slim/fastmcp/tools/function_tool.py:91-132](). It includes a `run_in_thread` flag (defaulting to `True`) for sync functions to prevent blocking the event loop [fastmcp_slim/fastmcp/tools/function_tool.py:94-108]().

Sources: [fastmcp_slim/fastmcp/tools/base.py:95-195](), [fastmcp_slim/fastmcp/utilities/components.py:27-111](), [fastmcp_slim/fastmcp/tools/function_tool.py:91-132](), [fastmcp_slim/fastmcp/utilities/tasks.py:29-29]()

## Tool Definition Methods

### The `@tool` Decorator

Creating a tool is as simple as decorating a Python function with `@mcp.tool` [docs/servers/tools.mdx:23-24]():

```python
from fastmcp import FastMCP

mcp = FastMCP(name="CalculatorServer")

@mcp.tool
def add(a: int, b: int) -> int:
    """Adds two integer numbers together."""
    return a + b
```

When this tool is registered, FastMCP automatically:
- Uses the function name (`add`) as the tool name [docs/servers/tools.mdx:38-38]().
- Parses the function's docstring for the tool description and parameter descriptions [docs/servers/tools.mdx:39-40]().
- Generates an input schema based on the function's parameters and type annotations [docs/servers/tools.mdx:41-41]().
- Handles parameter validation and error reporting [docs/servers/tools.mdx:42-42]().

**Decorator Parameters**: You can override inferred attributes and add metadata using arguments to `@mcp.tool` [docs/servers/tools.mdx:49-52]():
- `name`: Sets the explicit tool name exposed via MCP [docs/servers/tools.mdx:68-70]().
- `description`: Provides the description exposed via MCP [docs/servers/tools.mdx:72-74]().
- `title`: A human-readable display title [docs/servers/tools.mdx:76-79]().
- `tags`: A set of strings used to categorize the tool [docs/servers/tools.mdx:80-82]().
- `icons`: Optional list of icon representations [docs/servers/tools.mdx:85-89]().
- `annotations`: `ToolAnnotations` object or dictionary for hints [docs/servers/tools.mdx:91-93]().
- `meta`: Optional meta information passed to the client [docs/servers/tools.mdx:112-116]().
- `timeout`: Execution timeout in seconds [docs/servers/tools.mdx:118-122]().
- `version`: Optional version identifier [docs/servers/tools.mdx:124-128]().
- `output_schema`: Optional JSON schema for the tool's output [docs/servers/tools.mdx:130-134]().
- `run_in_thread`: Applies to sync functions; dispatches to a thread pool when `True` [docs/servers/tools.mdx:136-138]().

Sources: [docs/servers/tools.mdx:23-139](), [fastmcp_slim/fastmcp/tools/function_tool.py:68-88]()

### Using with Methods

For decorating instance or class methods, use the standalone `@tool` decorator from `fastmcp.tools` and register the bound method [docs/servers/tools.mdx:141-142]().

Sources: [docs/servers/tools.mdx:141-142](), [fastmcp_slim/fastmcp/tools/function_tool.py:68-88](), [fastmcp_slim/fastmcp/tools/function_tool.py:437-437]()

## Registration and Parsing

"Tool Registration and Parsing Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        ToolDecorator["@mcp.tool<br/>(FastMCP)"]
        FunctionToolFromFunction["FunctionTool.from_function()<br/>(fastmcp_slim/fastmcp/tools/function_tool.py:449)"]
        ParsedFunctionFromFunction["ParsedFunction.from_function()<br/>(fastmcp_slim/fastmcp/tools/function_parsing.py:53)"]
        DocstringParser["parse_docstring()<br/>(fastmcp_slim/fastmcp/utilities/docstring_parsing.py:10)"]
        JSONSchemaGenerator["GenerateJsonSchema<br/>(pydantic.json_schema)"]
        SchemaCompressor["compress_schema()<br/>(fastmcp_slim/fastmcp/utilities/json_schema.py:21)"]
        SchemaDereferencer["dereference_refs()<br/>(fastmcp_slim/fastmcp/utilities/json_schema.py:180)"]
    end

    subgraph "Natural Language Space"
        Signature["Function Signature"]
        Docstrings["Docstring Descriptions"]
        Schemas["JSON Input Schemas"]
        ToolMetadata["Tool Metadata<br/>(name, description, tags, etc.)"]
    end

    ToolDecorator --> ToolMetadata
    ToolDecorator --> FunctionToolFromFunction
    FunctionToolFromFunction --> ParsedFunctionFromFunction
    ParsedFunctionFromFunction --> Signature
    ParsedFunctionFromFunction --> DocstringParser
    DocstringParser --> Docstrings
    ParsedFunctionFromFunction --> JSONSchemaGenerator
    JSONSchemaGenerator --> SchemaCompressor
    SchemaCompressor --> SchemaDereferencer
    SchemaDereferencer --> Schemas
```

**JSON Schema Dereferencing**

FastMCP uses `dereference_refs()` to resolve `$ref` references in tool input schemas [fastmcp_slim/fastmcp/utilities/json_schema.py:180-213](). This ensures compatibility with MCP clients that do not support nested definitions [fastmcp_slim/fastmcp/utilities/json_schema.py:182-185]().

Sources: [fastmcp_slim/fastmcp/tools/function_tool.py:449-449](), [fastmcp_slim/fastmcp/tools/function_parsing.py:53-53](), [fastmcp_slim/fastmcp/utilities/docstring_parsing.py:10-10](), [fastmcp_slim/fastmcp/utilities/json_schema.py:21-21](), [fastmcp_slim/fastmcp/utilities/json_schema.py:180-213](), [tests/utilities/test_json_schema.py:200-218]()

## Tool Annotations

Tool annotations provide metadata hints to the MCP client about side effects and environment interaction [docs/servers/tools.mdx:91-110]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `title` | `str` | Human-readable title [docs/servers/tools.mdx:94-96]() |
| `readOnlyHint` | `bool` | True if the tool does not modify its environment [docs/servers/tools.mdx:97-99]() |
| `destructiveHint` | `bool` | True if the tool performs destructive updates [docs/servers/tools.mdx:100-102]() |
| `idempotentHint` | `bool` | True if repeated calls with same args have no additional effect [docs/servers/tools.mdx:103-105]() |
| `openWorldHint` | `bool` | True if tool interacts with external/unbounded entities [docs/servers/tools.mdx:106-108]() |

Sources: [docs/servers/tools.mdx:91-110](), [fastmcp_slim/fastmcp/tools/base.py:19-21]()

## Tool Parameters

### Type Annotation Processing

FastMCP generates JSON schemas from Python type annotations. Use `Annotated` with `Field()` for constraints and descriptions [docs/servers/tools.mdx:185-200]().

**Validation**: FastMCP performs input validation based on the generated schema.
- **Strict Input Validation**: Controlled by `strict_input_validation` on the `FastMCP` server [docs/servers/server.mdx:175-177](). When `True`, inputs must strictly match expected types [tests/server/test_input_validation.py:71-91](); when `False` (default), Pydantic coercion applies [tests/server/test_input_validation.py:93-106]().
- **Pydantic Models**: Supported as parameter types, coercing dictionary inputs [tests/server/test_input_validation.py:156-173]().

Sources: [docs/servers/tools.mdx:37-41](), [docs/servers/tools.mdx:179-359](), [docs/servers/server.mdx:175-177](), [fastmcp_slim/fastmcp/tools/function_parsing.py:53-118](), [tests/server/test_input_validation.py:71-189]()

### Dependency Injection

Parameters can be injected using `Depends()` or type-based injection (e.g., `Context`) [docs/servers/tools.mdx:360-381](). The `Context` object provides access to server capabilities like logging, progress reporting, resource access, and user elicitation [docs/servers/context.mdx:17-27]().

Sources: [docs/servers/tools.mdx:360-381](), [docs/servers/context.mdx:17-27]()

## Tool Results

### ToolResult Class

The `ToolResult` class [fastmcp_slim/fastmcp/tools/base.py:95-195]() provides structured tool responses, allowing control over content blocks, structured content, execution metadata, and error states (`is_error`) [fastmcp_slim/fastmcp/tools/base.py:98-112]().

Sources: [fastmcp_slim/fastmcp/tools/base.py:95-195]()

### Automatic Result Conversion

The framework handles conversion of raw return values into content blocks [fastmcp_slim/fastmcp/tools/base.py:126-126]():
- `str` → `TextContent` [fastmcp_slim/fastmcp/tools/base.py:18-18]()
- `bytes` → base64-encoded `BlobResourceContents` [fastmcp_slim/fastmcp/tools/base.py:18-18]()
- `list[ContentBlock]` → Used directly [fastmcp_slim/fastmcp/tools/base.py:126-126]()

Sources: [fastmcp_slim/fastmcp/tools/base.py:95-195]()

### Output Schemas

Tools can define an `output_schema` to specify the expected return structure [docs/servers/tools.mdx:130-134](). If a tool returns a value that does not conform to its `output_schema`, FastMCP raises a `ValidationError` [tests/tools/tool/test_output_schema.py:10-27]().

Sources: [docs/servers/tools.mdx:130-134](), [tests/tools/tool/test_output_schema.py:10-27]()

## Tool Fingerprinting, Addressing, and Identity

Every tool is a `FastMCPComponent`, inheriting a standard identity system [fastmcp_slim/fastmcp/utilities/components.py:27-60](). For tools inside `FastMCPApp` instances, deterministic hashing is used for backend tool routing and per-tool resources [fastmcp_slim/fastmcp/server/providers/addressing.py:1-27](). 

- **Tool Hashing**: Computed via `hash_tool(app_name, tool_name)` [fastmcp_slim/fastmcp/server/providers/addressing.py:44-50]().
- **Hashed Backend Names**: Formatted as `__<hash>_<local_name>` to support late-bound tool routing [fastmcp_slim/fastmcp/server/providers/addressing.py:73-75]().
- **Identity Protection**: App tool names matching the reserved pattern are validated and rejected at registration time to prevent collisions with generated tool addresses [tests/apps/test_tool_names.py:11-27]().

Sources: [fastmcp_slim/fastmcp/utilities/components.py:27-111](), [fastmcp_slim/fastmcp/server/providers/addressing.py:1-107](), [tests/apps/test_tool_names.py:11-57]()

---

# Page: Resources and Templates

# Resources and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/resources.mdx](docs/servers/resources.mdx)
- [fastmcp_slim/fastmcp/resources/template.py](fastmcp_slim/fastmcp/resources/template.py)
- [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py](fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py)
- [tests/resources/test_resource_template.py](tests/resources/test_resource_template.py)

</details>



**Purpose**: This page details resource types (text, binary, file, HTTP, function) and resource templates with URI parameters and path security in FastMCP servers. Resources expose data through URI-based access patterns, supporting both fixed URIs (Resources) and parameterized URIs (ResourceTemplates).

## Overview

FastMCP provides two abstractions for exposing data:

- **Resources**: Fixed URIs that return data when read (e.g., `file://readme.txt`, `data://config`). [fastmcp_slim/fastmcp/resources/base.py:210-213]()
- **ResourceTemplates**: Parameterized URI patterns using RFC 6570 syntax that dynamically match URIs and extract parameters (e.g., `weather://{city}/current`, `user://{user_id}`). [fastmcp_slim/fastmcp/resources/template.py:167-174]()

Both support multiple content types, MIME type specification, and component-level metadata. [fastmcp_slim/fastmcp/resources/base.py:221-232](), [fastmcp_slim/fastmcp/resources/template.py:172-182]()

**Sources**: [fastmcp_slim/fastmcp/resources/base.py:1-250](), [fastmcp_slim/fastmcp/resources/template.py:1-182](), [docs/servers/resources.mdx:10-22]()

## Component Class Hierarchy

The following diagram associates system concepts with the specific code entities used to implement resources and templates.

**Code Entity Space Mapping**
```mermaid
classDiagram
    class FastMCPComponent {
        <<fastmcp_slim/fastmcp/utilities/components.py>>
        +str name
        +str? version
        +str? description
        +set~str~ tags
        +str key
    }
    
    class Resource {
        <<fastmcp_slim/fastmcp/resources/base.py>>
        +AnyUrl uri
        +str mime_type
        +Annotations? annotations
        +read() ResourceResult
    }
    
    class FunctionResource {
        <<fastmcp_slim/fastmcp/resources/function_resource.py>>
        +Callable fn
        +read() ResourceResult
    }
    
    class ResourceTemplate {
        <<fastmcp_slim/fastmcp/resources/template.py>>
        +str uri_template
        +str mime_type
        +dict parameters
        +matches(uri) dict|None
        +create_resource(uri, params) Resource
    }
    
    FastMCPComponent <|-- Resource
    FastMCPComponent <|-- ResourceTemplate
    Resource <|-- FunctionResource
```

**Sources**: [fastmcp_slim/fastmcp/resources/base.py:210-434](), [fastmcp_slim/fastmcp/resources/template.py:167-183](), [fastmcp_slim/fastmcp/utilities/components.py:74-122](), [fastmcp_slim/fastmcp/resources/function_resource.py:17-45]()

## Resources (Fixed URIs)

Resources provide access to data at fixed URIs. Each resource has a single, concrete URI that clients use to request data via `resources/read`. [docs/servers/resources.mdx:56-57]()

### Creating Resources

Use the `@mcp.resource()` decorator to create a resource from a function. [docs/servers/resources.mdx:26-51]()

```python
from fastmcp import FastMCP

mcp = FastMCP()

# Basic dynamic resource returning a string
@mcp.resource("file://readme.txt")
def get_readme() -> str:
    """Provides the project README."""
    return "# Project README\n\nWelcome to the project!"

# Resource returning JSON data with explicit metadata
@mcp.resource(
    uri="data://config", 
    mime_type="application/json",
    meta={"version": "1.0"}
)
def get_config() -> str:
    import json
    return json.dumps({"version": "1.0", "enabled": True})
```

**Sources**: [fastmcp_slim/fastmcp/resources/function_resource.py:1-171](), [docs/servers/resources.mdx:30-82]()

### Concrete Resource Types

FastMCP includes built-in resource classes for common data sources and types.

| Class | Purpose | Key Parameters |
|-------|---------|----------------|
| `FunctionResource` | Wraps a Python function | `fn` [fastmcp_slim/fastmcp/resources/function_resource.py:17-45]() |
| `FileResource` | Reads from local filesystem | `path`, `is_binary`, `encoding` [tests/resources/test_file_resources.py:35-47]() |
| `TextResource` | Represents raw text content | `text`, `uri`, `mime_type` [tests/resources/test_resource_template.py:19]() |
| `BinaryResource` | Represents raw binary blob content | `blob`, `uri`, `mime_type` [tests/resources/test_resource_template.py:19]() |

**Sources**: [fastmcp_slim/fastmcp/resources/function_resource.py:17-45](), [tests/resources/test_file_resources.py:30-83](), [tests/resources/test_resource_template.py:19]()

### Resource Read Lifecycle

**Data Flow: Resource Execution**
```mermaid
flowchart TD
    Client["Client.read_resource(uri)"] --> FindResource["FastMCP.get_resource(uri)"]
    FindResource --> CallRead["FunctionResource.read()"]
    
    CallRead --> CheckReturn{"Return Type?"}
    CheckReturn -->|str| WrapText["ResourceContent(str)\nmime_type: text/plain"]
    CheckReturn -->|bytes| WrapBytes["ResourceContent(bytes)\nmime_type: application/octet-stream"]
    CheckReturn -->|dict/list| WrapJSON["ResourceContent(json)\nmime_type: application/json"]
    CheckReturn -->|ResourceResult| Direct["Pass through"]
    
    WrapText --> Result["ResourceResult"]
    WrapBytes --> Result
    WrapJSON --> Result
    Direct --> Result
    Result --> ToMCP["to_mcp_resource_contents(uri)"]
```

**Sources**: [fastmcp_slim/fastmcp/resources/base.py:39-100](), [fastmcp_slim/fastmcp/resources/function_resource.py:17-45](), [tests/resources/test_function_resources.py:29-88]()

## Resource Templates (Parameterized URIs)

Resource templates use RFC 6570 URI patterns to dynamically match URIs and extract parameters. They enable a single function to handle multiple concrete URIs. [fastmcp_slim/fastmcp/resources/template.py:167-174]()

### RFC 6570 URI Template Syntax

FastMCP supports several RFC 6570 patterns via `match_uri_template` and `build_regex`. [fastmcp_slim/fastmcp/resources/template.py:44-116], [fastmcp_slim/fastmcp/resources/template.py:169-183]()

| Pattern | Syntax | Example Template | Example URI | Extracted Params |
|---------|--------|------------------|-------------|------------------|
| Simple path | `{var}` | `user://{id}` | `user://123` | `{"id": "123"}` |
| Wildcard path | `{var*}` | `file://{path*}` | `file://docs/readme.txt` | `{"path": "docs/readme.txt"}` |
| Query params | `{?var1,var2}` | `search://{q}{?limit}` | `search://python?limit=10` | `{"q": "python", "limit": "10"}` |

**Sources**: [fastmcp_slim/fastmcp/resources/template.py:44-116](), [tests/resources/test_resource_template.py:37-56]()

### Creating Resource Templates

Use parameters in the URI pattern and matching function signature. [docs/servers/resources.mdx:210-230]()

```python
@mcp.resource("weather://{city}/current")
def get_weather(city: str) -> str:
    return f"Current weather in {city}: Sunny, 72°F"

@mcp.resource("file://{path*}")
def read_file(path: str) -> str:
    # 'path' will capture all segments after file://
    return f"Reading content of {path}"
```

**Sources**: [fastmcp_slim/fastmcp/resources/template.py:167-174](), [tests/resources/test_resource_template.py:16-32]()

### Template Matching and Parameter Extraction

**Natural Language Space to Code Entity Space**
```mermaid
flowchart TD
    Request["LLM: 'Read file://docs/info.txt'"] --> Match["ResourceTemplate.matches()"]
    
    subgraph "Regex Logic (fastmcp_slim/fastmcp/resources/template.py)"
    Match --> BuildRegex["build_regex()"]
    BuildRegex --> MatchPath["re.Pattern.match()"]
    end
    
    MatchPath -->|Match| Extract["match_uri_template()"]
    Extract --> Params["dict[str, str]"]
    
    subgraph "Execution Logic"
    Params --> Create["ResourceTemplate.create_resource()"]
    Create --> FunctionRes["FunctionResource"]
    FunctionRes --> Call["FunctionResource.read()"]
    end
```

**Sources**: [fastmcp_slim/fastmcp/resources/template.py:43-77](), [fastmcp_slim/fastmcp/resources/template.py:80-116](), [tests/resources/test_resource_template.py:171-191]()

### Parameter Validation Rules

Resource templates validate function signatures against URI patterns during creation. [tests/resources/test_resource_template.py:78-170]()

**Required Rules:**
1. All path parameters must be function parameters. [tests/resources/test_resource_template.py:93-117]()
2. Required function parameters must be path parameters. [tests/resources/test_resource_template.py:118-145]()
3. URI template must contain at least one parameter. [tests/resources/test_resource_template.py:78-92]()

**Sources**: [tests/resources/test_resource_template.py:78-170]()

### Path Security in Templates

When designing resource templates that access files or internal paths (such as `file://{path*}`), proper sanitization is required to prevent directory traversal attacks (e.g., passing `../` sequences). FastMCP servers rely on secure path resolution utilities to verify that resolved paths remain within authorized base directories.

**Sources**: [fastmcp_slim/fastmcp/resources/template.py:1-182](), [tests/resources/test_resource_template.py:1-194]()

## Content Wrappers

### ResourceContent

`ResourceContent` wraps individual content items with optional MIME type and metadata. It handles normalization of data types in `fastmcp_slim/fastmcp/resources/base.py`. [fastmcp_slim/fastmcp/resources/base.py:39-92]()

- **`str`**: Sent as `TextResourceContents` (default `mime_type="text/plain"`). [docs/servers/resources.mdx:149]()
- **`bytes`**: Base64 encoded and sent as `BlobResourceContents`. [docs/servers/resources.mdx:150]()
- **`dict` / `list` / `BaseModel`**: JSON serialized via `pydantic_core.to_json`, defaults to `application/json`. [fastmcp_slim/fastmcp/resources/base.py:83-86](), [fastmcp_slim/fastmcp/resources/base.py:138-160]()

**Sources**: [fastmcp_slim/fastmcp/resources/base.py:39-92](), [docs/servers/resources.mdx:147-156]()

### ResourceResult

`ResourceResult` provides explicit control over resource responses, allowing multiple content items and metadata. [fastmcp_slim/fastmcp/resources/base.py:121-158]()

```python
from fastmcp.resources import ResourceResult, ResourceContent

@mcp.resource("data://multi")
def get_data() -> ResourceResult:
    return ResourceResult(
        contents=[
            ResourceContent("Text content"),
            ResourceContent({"key": "value"}),
            ResourceContent(b"binary", mime_type="application/octet-stream")
        ],
        meta={"total_items": 3}
    )
```

**Sources**: [fastmcp_slim/fastmcp/resources/base.py:121-173](), [docs/servers/resources.mdx:163-178]()

## Advanced Features

### Context Injection

Resource functions can request the `Context` object via type annotation. FastMCP automatically injects the current context, providing access to logging and progress reporting. [docs/servers/context.mdx:58-61]()

```python
from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.server.context import Context

mcp = FastMCP(name="Context Demo")

@mcp.resource("resource://user-data")
async def get_user_data(ctx: Context = CurrentContext()) -> dict:
    await ctx.debug("Fetching user data")
    return {"user_id": "example"}
```

**Sources**: [docs/servers/context.mdx:58-61]()

### Component Keys and Versioning

Resources and templates use prefixed keys with version sentinels to allow multiple versions to coexist. [fastmcp_slim/fastmcp/utilities/components.py:125-152]()

- **Resource Key Prefix**: `resource` [fastmcp_slim/fastmcp/resources/base.py:215]()
- **Template Key Prefix**: `template` [fastmcp_slim/fastmcp/resources/template.py:173]()

The `@` suffix is always present in keys to enable unambiguous parsing of versions. [fastmcp_slim/fastmcp/utilities/components.py:145-146]()

**Sources**: [fastmcp_slim/fastmcp/utilities/components.py:125-160](), [fastmcp_slim/fastmcp/resources/base.py:215](), [fastmcp_slim/fastmcp/resources/template.py:173]()

---

# Page: Prompts

# Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/prompts/function_prompt.py](fastmcp_slim/fastmcp/prompts/function_prompt.py)
- [fastmcp_slim/fastmcp/server/middleware/error_handling.py](fastmcp_slim/fastmcp/server/middleware/error_handling.py)
- [tests/prompts/test_prompt.py](tests/prompts/test_prompt.py)
- [tests/server/middleware/test_error_handling.py](tests/server/middleware/test_error_handling.py)

</details>



Prompts are reusable, parameterized message templates that FastMCP servers expose to LLM clients. When a client requests a prompt, the server executes the prompt's function with provided arguments and returns generated messages that guide the LLM's response. This page covers the prompt system architecture, definition patterns, parameter handling, and execution flow.

## Prompt Component Architecture

The prompt system is built around core classes that define the structure, arguments, and results of a prompt. All prompts inherit from `FastMCPComponent`, which provides common metadata like names, descriptions, and versioning.

### Class Hierarchy

```mermaid
classDiagram
    class "FastMCPComponent" {
        +str name
        +str version
        +str description
        +set tags
        +dict meta
        +str key
        +make_key(identifier)
    }
    
    class "Prompt" {
        +list~PromptArgument~ arguments
        +render(arguments) PromptResult
    }
    
    class "FunctionPrompt" {
        +Callable fn
        +from_function(fn, metadata)
        +render(arguments) PromptResult
    }
    
    class "PromptResult" {
        +list~Message~ messages
        +str description
        +dict meta
    }
    
    class "Message" {
        +str role
        +TextContent|EmbeddedResource content
    }
    
    class "PromptArgument" {
        +str name
        +str description
        +bool required
    }
    
    "FastMCPComponent" <|-- "Prompt"
    "Prompt" <|-- "FunctionPrompt"
    "Prompt" ..> "PromptResult" : returns
    "PromptResult" o-- "Message" : contains
    "Prompt" o-- "PromptArgument" : has
```
Sources: `[fastmcp_slim/fastmcp/utilities/components.py:74-123]()`, `[fastmcp_slim/fastmcp/prompts/base.py:28-29]()`, `[fastmcp_slim/fastmcp/prompts/function_prompt.py:79-82]()`, `[tests/prompts/test_prompt.py:5-9]()`

### Component Roles

*   **`FastMCPComponent`**: The base class for all server capabilities. It manages the `KEY_PREFIX` (which is `"prompt"` for prompts) and unique lookup keys formatted as `prefix:name@version` `[fastmcp_slim/fastmcp/utilities/components.py:74-153]()`.
*   **`Prompt`**: The abstract base class for prompt components. It defines the interface for rendering messages `[fastmcp_slim/fastmcp/prompts/base.py:28-29]()`.
*   **`FunctionPrompt`**: The primary implementation used by the `@mcp.prompt` decorator. It wraps a Python function, using `inspect` to derive the argument schema and supporting both sync and async execution `[fastmcp_slim/fastmcp/prompts/function_prompt.py:79-114]()`, `[tests/prompts/test_prompt.py:13-35]()`.
*   **`PromptResult`**: A container for the rendered prompt output, containing one or more `Message` objects. It provides explicit control over multiple messages and metadata `[fastmcp_slim/fastmcp/prompts/base.py:110-145]()`.
*   **`Message`**: Represents a single turn in a conversation. It defaults to the `user` role but can be set to `assistant`. Content is automatically serialized to JSON if it is a `dict`, `list`, or `BaseModel` `[fastmcp_slim/fastmcp/prompts/base.py:38-67]()`.
*   **`PromptArgument`**: Defines a parameter expected by the prompt, including its name, description, and whether it is required `[fastmcp_slim/fastmcp/prompts/base.py:98-107]()`.

Sources: `[fastmcp_slim/fastmcp/utilities/components.py:74-153]`, `[fastmcp_slim/fastmcp/prompts/base.py:28-107]`, `[fastmcp_slim/fastmcp/prompts/function_prompt.py:79-114]`, `[tests/prompts/test_prompt.py:5-35]`

## Defining Prompts

The primary way to define prompts is via the `@mcp.prompt` decorator on the `FastMCP` server instance.

### Decorator Pattern

```python
@mcp.prompt(name="explain_topic", description="Explains a technical topic")
def explain_topic(topic: str, complexity: str = "beginner") -> str:
    """Explain a topic at a specific level."""
    return f"Please explain {topic} to a {complexity} audience."
```

When using the decorator, FastMCP:
1.  **Infers Metadata**: Uses the function name as the prompt name and the docstring as the description unless overridden in the decorator arguments `[fastmcp_slim/fastmcp/prompts/function_prompt.py:173-177]()`.
2.  **Schema Generation**: Automatically generates an input schema based on function parameters and type annotations `[fastmcp_slim/fastmcp/prompts/function_prompt.py:188-197]()`.
3.  **Validation**: Prevents the use of `*args` or `**kwargs` because the MCP protocol requires a complete, static parameter schema `[fastmcp_slim/fastmcp/prompts/function_prompt.py:134-141]()`.

### Method-Based Registration
For class methods, the standalone `@prompt` decorator is used to attach metadata without immediate registration. The bound method is then registered using `mcp.add_prompt()` to ensure `self` is correctly handled and excluded from the public schema `[fastmcp_slim/fastmcp/prompts/function_prompt.py:147-152]()`.

Sources: `[fastmcp_slim/fastmcp/prompts/function_prompt.py:85-197]`, `[fastmcp_slim/fastmcp/utilities/components.py:92-107]`

## Parameters and Argument Handling

The MCP specification requires all prompt arguments to be passed as strings. FastMCP provides a transformation layer to support rich Python types while maintaining protocol compatibility.

### Argument Coercion Logic

```mermaid
graph TD
    "ClientRequest"["MCP Client Request"]
    "FastMCPServer"["FastMCP Server"]
    "TypeAdapter"["get_cached_typeadapter() / JSON Parser"]
    "UserFunction"["User Function"]

    "ClientRequest" -->|"String Arguments"| "FastMCPServer"
    "FastMCPServer" --> "TypeAdapter"
    "TypeAdapter" -->|"Deserialized Object"| "UserFunction"
```
Sources: `[fastmcp_slim/fastmcp/prompts/function_prompt.py:181-184]`, `[fastmcp_slim/fastmcp/utilities/types.py:35-46]`

1.  **Complex Types**: For types like `list[int]` or `dict[str, str]`, FastMCP expects a JSON string from the client. It uses Pydantic `TypeAdapter` to deserialize and validate these strings into Python objects before calling the prompt function `[fastmcp_slim/fastmcp/prompts/function_prompt.py:181-184]()`.
2.  **Schema Enhancement**: To guide LLMs, FastMCP automatically appends JSON schema requirements to the argument descriptions, making it clear how to format the JSON string `[fastmcp_slim/fastmcp/prompts/function_prompt.py:188-197]()`.

Sources: `[fastmcp_slim/fastmcp/prompts/function_prompt.py:181-197]`, `[fastmcp_slim/fastmcp/utilities/types.py:35-46]`

## Message Construction and Rendering

Prompts are flexible in their return types, allowing developers to return simple strings or complex multi-turn conversations.

### Return Type Handling

| Return Type | Internal Transformation |
| :--- | :--- |
| `str` | Automatically converted to a single `Message` with `role="user"` `[fastmcp_slim/fastmcp/prompts/function_prompt.py:98]()`, `[tests/prompts/test_prompt.py:16-22]()`. |
| `list[Message]` | Returned as a multi-message conversation, preserving roles like `assistant` `[tests/prompts/test_prompt.py:104-107]()`. |
| `list[str]` | Each string is converted into an individual `user` message `[tests/prompts/test_prompt.py:96-107]()`. |
| `PromptResult` | Returned directly, allowing for custom metadata and descriptions `[fastmcp_slim/fastmcp/prompts/function_prompt.py:100]()`, `[tests/prompts/test_prompt.py:8-12]()`. |

### Embedded Resources
Prompts can include `EmbeddedResource` objects, which allow the server to "attach" its own resources (like files or data) directly into the prompt context for the LLM `[tests/prompts/test_prompt.py:109-125]()`.

```python
from fastmcp.prompts import Message
from mcp_types import EmbeddedResource, TextResourceContents

@mcp.prompt
def analyze_context(file_uri: str, file_text: str) -> list[Message]:
    return [
        Message(
            content=EmbeddedResource(
                type="resource",
                resource=TextResourceContents(
                    uri=file_uri,
                    text=file_text,
                    mime_type="text/plain",
                ),
            ),
            role="user",
        )
    ]
```

Sources: `[fastmcp_slim/fastmcp/prompts/function_prompt.py:97-101]`, `[tests/prompts/test_prompt.py:8-141]`

## Execution Flow

When a client requests a prompt, FastMCP manages the lifecycle from lookup to rendering.

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "FastMCPServer" as Server
    participant "LocalProvider" as Provider
    participant "FunctionPrompt" as Prompt
    
    Client->>Server: prompts/get
    Server->>Provider: get_prompt(name)
    Provider-->>Server: Prompt Instance
    Server->>Prompt: render(arguments)
    Note over Prompt: "1. Validate String Args"
    Note over Prompt: "2. Deserialize Complex Types"
    Note over Prompt: "3. Execute fn"
    Prompt->>Prompt: convert_result()
    Prompt-->>Server: PromptResult
    Server-->>Client: GetPromptResult
```
Sources: `[fastmcp_slim/fastmcp/utilities/components.py:125-136]()`, `[fastmcp_slim/fastmcp/prompts/function_prompt.py:27-30]()`, `[tests/prompts/test_prompt.py:13-44]()`

1.  **Lookup**: The server uses the prompt name to find the registered `FunctionPrompt` instance. It constructs a unique key using `make_key` `[fastmcp_slim/fastmcp/utilities/components.py:125-136]()`.
2.  **Rendering**: The `render()` method is invoked. If the function is synchronous, FastMCP dispatches it to a thread pool so it doesn't block the event loop `[fastmcp_slim/fastmcp/prompts/function_prompt.py:27-28]()`.
3.  **Context Injection**: If the prompt function includes a `Context` parameter, FastMCP automatically injects the current request context, allowing access to `request_id` and other server capabilities `[fastmcp_slim/fastmcp/prompts/function_prompt.py:180-186]()`.
4.  **Result Normalization**: The output of the user function is passed through normalization logic to ensure it is returned as a valid `PromptResult` containing `Message` objects `[fastmcp_slim/fastmcp/prompts/base.py:162-180]()`.
5.  **Special Results**: Prompts can return special result structures to trigger multi-round-trip interactions with the client, asking for additional user input before completing prompt rendering `[fastmcp_slim/fastmcp/prompts/base.py:192-205]()`.

Sources: `[fastmcp_slim/fastmcp/utilities/components.py:125-136]`, `[fastmcp_slim/fastmcp/prompts/function_prompt.py:27-30]`, `[fastmcp_slim/fastmcp/prompts/function_prompt.py:180-186]`, `[fastmcp_slim/fastmcp/prompts/base.py:162-205]`, `[tests/prompts/test_prompt.py:13-44]`

---

# Page: Background Tasks

# Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_tasks/fastmcp_tasks/client_models.py](fastmcp_tasks/fastmcp_tasks/client_models.py)
- [tests/tasks/client/test_routing_headers.py](tests/tasks/client/test_routing_headers.py)

</details>



FastMCP implements the MCP background task protocol ([SEP-2663](https://modelcontextprotocol.io/extensions/tasks/overview)), providing a production-ready distributed task scheduler for long-running operations. This system allows clients to start an operation, receive a task ID immediately, track progress, and retrieve results asynchronously [docs/servers/tasks.mdx:17-31]().

## Purpose and Scope

The background task system is designed to handle operations that take seconds or minutes, which would otherwise block the standard MCP request-response cycle [docs/servers/tasks.mdx:24-28]().
- **Protocol-Native**: Coordination happens at the MCP protocol level, allowing any compliant client to manage tasks [docs/servers/tasks.mdx:35-40]().
- **Docket Integration**: Powered by **Docket**, an open-source task scheduling library built by Prefect [docs/servers/tasks.mdx:19-21]().
- **End-and-Reenter Input**: Uses a non-blocking model for user input where workers are freed while waiting for client responses [fastmcp_tasks/fastmcp_tasks/input_store.py:1-9]().
- **Progressive Disclosure**: Enables real-time status polling and result retrieval [docs/servers/tasks.mdx:30-31]().

Sources: [docs/servers/tasks.mdx:17-40](), [fastmcp_tasks/fastmcp_tasks/input_store.py:1-9]()

## Architecture Overview

The system bridges the gap between the synchronous MCP protocol and asynchronous execution environments using the `TasksExtension` and a Redis-backed state store.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Developer defines @mcp.tool(task=True)"]
        ClientReq["Client sends CallToolRequest with task=True"]
    end

    subgraph "Code Entity Space (FastMCP Server)"
        TasksExt["TasksExtension"]
        TaskConfig["TaskConfig(mode='optional')"]
        Context["Context(input_responses=...)"]
        ReentrantWrap["reentrant_task_fn"]
    end
    
    subgraph "Execution Layer (Docket & Redis)"
        Docket["Docket(backend_url)"]
        Redis["Redis (State Store)"]
        Worker["Worker Process"]
        InputStore["input_store.py"]
    end

    User --> TaskConfig
    TaskConfig --> TasksExt
    ClientReq --> TasksExt
    TasksExt -- "Submits Task" --> Docket
    Docket --> Redis
    Redis --> Worker
    Worker -- "Wraps Tool" --> ReentrantWrap
    ReentrantWrap -- "Saves State" --> InputStore
    InputStore --> Redis
```
**Background Task System Mapping** - Associates developer decorators and client requests with the `TasksExtension`, `reentrant_task_fn` wrapper, and the `InputStore` state management.

Sources: [docs/servers/tasks.mdx:17-40](), [fastmcp_tasks/fastmcp_tasks/input_loop.py:125-138](), [fastmcp_tasks/fastmcp_tasks/input_store.py:1-25]()

## Task Configuration Modes

Execution behavior is controlled via the `TaskConfig` class or boolean shorthands in component decorators [docs/servers/tasks.mdx:71-74]().

| Mode | Client request without task | Client request with task |
|------|----------------------------|-------------------------|
| `"forbidden"` | Executes synchronously | Executes synchronously |
| `"optional"` | Executes synchronously | Executes as background task |
| `"required"` | Returns Error | Executes as background task |

**Shorthands:**
- `task=True` → `TaskConfig(mode="optional")` [docs/servers/tasks.mdx:109]().
- `task=False` → `TaskConfig(mode="forbidden")` [docs/servers/tasks.mdx:110]().

### Configuration Parameters
- **`poll_interval`**: A `timedelta` suggesting how often the client should poll. Default is 5 seconds [docs/servers/tasks.mdx:114-136]().
- **Server-wide default**: Setting `tasks=True` in the `FastMCP` constructor enables task support for all tools by default [docs/servers/tasks.mdx:140-145]().

Sources: [docs/servers/tasks.mdx:76-136](), [docs/servers/tasks.mdx:140-145]()

## Implementation and Data Flow

### Task Submission and Context
When a task is requested, FastMCP generates a unique task ID and submits it to Docket. It captures a `TaskContextSnapshot` to preserve state (auth tokens, headers) across process boundaries [fastmcp_tasks/fastmcp_tasks/context.py:160-172](). This snapshot is stored in Redis and restored in the worker process to ensure the background execution has access to the original request's security context [fastmcp_tasks/fastmcp_tasks/context.py:137-140]().

### Input-Required Rounds (End-and-Reenter)
FastMCP background tasks do not block workers while waiting for user input. Instead, they use an "end-and-reenter" pattern [fastmcp_tasks/fastmcp_tasks/input_store.py:1-9]():
1. **Tool Asks**: A tool returns an `InputRequiredResult` [tests/server/test_mrtr_guards.py:58-64]().
2. **State Saved**: The `reentrant_task_fn` wrapper saves the tool arguments and `request_state` to Redis via `InputStore` [fastmcp_tasks/fastmcp_tasks/input_loop.py:125-160]().
3. **Worker Freed**: The Docket execution completes.
4. **Client Answers**: The client calls `tasks/update` to deliver `inputResponses` [fastmcp_tasks/fastmcp_tasks/handlers.py:10-11]().
5. **Re-entry**: A new Docket execution (the next "leg") is enqueued, re-running the tool with injected answers [fastmcp_tasks/fastmcp_tasks/input_store.py:140-154]().

```mermaid
graph LR
    subgraph "Client"
        Poll["tasks/get"]
        Update["tasks/update"]
    end

    subgraph "FastMCP Handlers"
        HGet["tasks_get handler"]
        HUpdate["tasks_update handler"]
    end

    subgraph "State & Execution"
        RedisStore["Redis InputStore"]
        DocketLeg["Docket Leg (N)"]
    end

    Poll --> HGet
    HGet -- "Reads Status" --> RedisStore
    Update --> HUpdate
    HUpdate -- "Stores Answers" --> RedisStore
    HUpdate -- "Enqueues" --> DocketLeg
    DocketLeg -- "Loads State" --> RedisStore
```
**Leg-Based Execution Flow** - Shows how tasks transition between active execution and parked state in Redis during input rounds.

Sources: [fastmcp_tasks/fastmcp_tasks/handlers.py:6-13](), [fastmcp_tasks/fastmcp_tasks/input_store.py:1-25](), [fastmcp_tasks/fastmcp_tasks/input_loop.py:9-23]()

### Context Restoration
Inside a background worker, the `restore_task_snapshot` dependency ensures the environment matches the original request [fastmcp_tasks/fastmcp_tasks/context.py:22-35]().
- **Auth Preservation**: Restores the `access_token` into `auth_context_var` [tests/tasks/server/test_snapshot_restore.py:86-120]().
- **Header Propagation**: Restores HTTP headers for use by `get_http_headers()` [tests/tasks/server/test_snapshot_restore.py:122-140]().
- **Leg Tracking**: `get_task_leg_number()` identifies which round of input is currently executing [fastmcp_tasks/fastmcp_tasks/context.py:117-136]().

Sources: [fastmcp_tasks/fastmcp_tasks/context.py:160-172](), [fastmcp_tasks/fastmcp_tasks/context.py:137-140](), [tests/tasks/server/test_snapshot_restore.py:86-140](), [fastmcp_tasks/fastmcp_tasks/context.py:117-136]()

## Background Task Workers

Docket workers are responsible for executing the actual tool logic. They can run in-process with the server or as separate, distributed processes.

### Worker Processes
- **In-process**: By default, with a `memory://` Docket backend, workers run within the same process as the FastMCP server [examples/tasks/README.md:51-52]().
- **Distributed**: Using a `redis://` Docket backend, workers can be scaled horizontally across multiple processes or machines [examples/tasks/README.md:53-54]().
  - To start a separate worker process: `python -m fastmcp_tasks.worker_cli worker server.py` [examples/tasks/README.md:62]().
  - The `worker_cli.py` script initializes a Docket worker that connects to the configured backend and processes tasks [fastmcp_tasks/fastmcp_tasks/worker_cli.py]().

### Task Snapshots
When a task is submitted, a `TaskContextSnapshot` is created, capturing essential context from the original request [fastmcp_tasks/fastmcp_tasks/context.py:160-172](). This snapshot includes:
- `access_token_json`: Serialized access token for authentication [fastmcp_tasks/fastmcp_tasks/context.py:166]().
- `http_headers`: HTTP headers from the original request [fastmcp_tasks/fastmcp_tasks/context.py:167]().
- `origin_request_id`: Original request identifier [fastmcp_tasks/fastmcp_tasks/context.py:168]().
- `session_id`: The session ID [fastmcp_tasks/fastmcp_tasks/context.py:169]().
- `owning_tool_name`, `owning_tool_version`: Identifiers for the tool being executed [fastmcp_tasks/fastmcp_tasks/context.py:170-171]().

This snapshot is stored in Redis and is crucial for restoring the `Context` within the worker, ensuring that the background task executes with the same permissions and request context as the original foreground call [fastmcp_tasks/fastmcp_tasks/context.py:137-140](). The snapshot's TTL is refreshed alongside other task metadata to prevent expiration during long-running or input-required tasks [fastmcp_tasks/fastmcp_tasks/context.py:142-157]().

### Snapshot Encryption
For sensitive data within snapshots (e.g., access tokens), FastMCP supports encryption. The `snapshot_codec` module handles serialization and encryption/decryption of the `TaskContextSnapshot` [fastmcp_tasks/fastmcp_tasks/encryption.py:1-25]().
- Encryption is enabled if a `FASTMCP_DOCKET_SNAPSHOT_KEY` is provided [fastmcp_tasks/fastmcp_tasks/encryption.py:10-11]().
- `SnapshotDecryptionError` is raised if decryption fails, preventing unauthorized access to task context [fastmcp_tasks/fastmcp_tasks/encryption.py:12]().

Sources: [examples/tasks/README.md:51-62](), [fastmcp_tasks/fastmcp_tasks/worker_cli.py:1-30](), [fastmcp_tasks/fastmcp_tasks/context.py:137-172](), [fastmcp_tasks/fastmcp_tasks/encryption.py:1-25]()

## Progress Reporting and Status

Clients can poll the server for task status using the `tasks/get` method [fastmcp_tasks/fastmcp_tasks/client.py:89-98](). The server returns a `ClientGetTaskResult` [fastmcp_tasks/fastmcp_tasks/client_models.py:69-81]() containing:
- `task_id`: The unique identifier for the task [fastmcp_tasks/fastmcp_tasks/client_models.py:50]().
- `status`: Current state (`"working"`, `"input_required"`, `"completed"`, `"failed"`, `"cancelled"`) [fastmcp_tasks/fastmcp_tasks/client_models.py:38]().
- `status_message`: A human-readable message [fastmcp_tasks/fastmcp_tasks/client_models.py:55]().
- `poll_interval_ms`: Server's suggested polling frequency [fastmcp_tasks/fastmcp_tasks/client_models.py:56]().
- `result`: The final result if the task is completed [fastmcp_tasks/fastmcp_tasks/client_models.py:78]().
- `error`: Details if the task failed [fastmcp_tasks/fastmcp_tasks/client_models.py:79]().
- `input_requests`: If `input_required`, details the outstanding requests for client input [fastmcp_tasks/fastmcp_tasks/client_models.py:80]().

### Status Mapping
Docket's internal `ExecutionState` maps to MCP task statuses [fastmcp_tasks/fastmcp_tasks/handlers.py:75-82]():
- `SCHEDULED`, `QUEUED`, `RUNNING` → `"working"`
- `COMPLETED` → `"completed"`
- `FAILED` → `"failed"`
- `CANCELLED` → `"cancelled"`
- `"input_required"` is a derived state when the task is waiting for client input [fastmcp_tasks/fastmcp_tasks/handlers.py:73-74]().

### Client-Side Polling
The `fastmcp_tasks` client extension automatically handles polling and backoff [fastmcp_tasks/fastmcp_tasks/client.py:152-166]().
- It starts with a minimum poll interval and doubles it up to the server's suggested `poll_interval_ms` or a client-side ceiling [fastmcp_tasks/fastmcp_tasks/client.py:160-166](). This ensures quick tasks resolve fast while long-running tasks settle to a less aggressive polling cadence.

### Task Cancellation
Clients can request task cancellation using `tasks/cancel` [fastmcp_tasks/fastmcp_tasks/client.py:119-126](). Cancellation is cooperative; the task may still complete before the server processes the request [docs/clients/tasks.mdx:92]().
- Cancelling an `input_required` task marks it as cancelled and prevents further re-entry [tests/tasks/server/test_guard_reentrant.py:83-124]().
- Cancelling an already completed or failed task leaves its status unchanged [tests/tasks/server/test_task_methods.py:116-148]().

Sources: [fastmcp_tasks/fastmcp_tasks/client.py:89-166](), [fastmcp_tasks/fastmcp_tasks/client_models.py:38-81](), [fastmcp_tasks/fastmcp_tasks/handlers.py:73-82](), [tests/tasks/server/test_guard_reentrant.py:83-124](), [tests/tasks/server/test_task_methods.py:116-148]()

## Backends and Deployment

### Enabling Background Tasks
Requires the `fastmcp-tasks` package and registration of the `TasksExtension` [docs/servers/tasks.mdx:40-56]():
```bash
pip install "fastmcp[tasks]"
```
*Note: Background tasks require `async` functions. Sync tools must set `task=False` [docs/servers/tasks.mdx:70-72]().*

### Backend Configuration
The `TasksExtension` uses `FASTMCP_DOCKET_*` environment variables for configuration [docs/servers/tasks.mdx:153-154]().

| Component | Default Env Var | Role |
|-----------|-----------------|------|
| **Docket Backend** | `FASTMCP_DOCKET_URL` | Task queue (Redis/Memory) |
| **Execution TTL** | `FASTMCP_DOCKET_EXECUTION_TTL` | How long task results persist |
| **Concurrency** | `FASTMCP_DOCKET_CONCURRENCY` | Max concurrent tasks per worker |

Sources: [docs/servers/tasks.mdx:40-154](), [fastmcp_tasks/fastmcp_tasks/handlers.py:111-124](), [fastmcp_tasks/fastmcp_tasks/context.py:48-70]()

---

# Page: Session State Management

# Session State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



This document describes FastMCP's session state management system, which provides persistent key-value storage that spans multiple requests within an MCP session. Session state enables tools, resources, and prompts to maintain user-specific data across interactions, even when using stateless protocols.

## Purpose and Architecture

Session state solves the problem of maintaining user context across multiple MCP requests. FastMCP implements session state through a two-tier storage system managed by `FastMCP` [fastmcp_slim/fastmcp/server/server.py:1]() and accessed via the `Context` class [tests/server/middleware/test_middleware.py:10]():

1.  **Serializable state**: JSON-serializable values stored in a persistent backend.
2.  **Request-scoped state**: Non-serializable objects (HTTP clients, database connections) that live only for the lifetime of the current request's `Context` instance.

### System Architecture Diagram

Title: "FastMCP Session State Architecture"
```mermaid
graph TB
    subgraph "Client_Session"
        Tool["FunctionTool Execution"]
        Context["Context Instance<br/>ctx.get_state()<br/>ctx.set_state()"]
    end
    
    subgraph "FastMCP_Server"
        FastMCPInstance["FastMCP Server<br/>fastmcp_slim/fastmcp/server/server.py"]
        RequestState["Request-Scoped Dict<br/>_request_state"]
    end
    
    subgraph "Storage_Backend"
        AsyncKV["AsyncKeyValue Protocol"]
        MemoryStore["MemoryStore<br/>Default Backend"]
    end
    
    subgraph "Session_Identification"
        SessionID["Session ID<br/>HTTP: mcp-session-id header<br/>STDIO/SSE: Generated UUID"]
        Prefix["Collection Prefix<br/>fastmcp_state"]
    end
    
    Tool --> Context
    Context -->|"serializable=True"| FastMCPInstance
    Context -->|"serializable=False"| RequestState
    FastMCPInstance --> AsyncKV
    AsyncKV --> MemoryStore
    
    SessionID --> FastMCPInstance
    Prefix --> FastMCPInstance
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115](), [tests/server/middleware/test_middleware.py:10-15]()

## State Storage Classes

FastMCP uses several classes and protocols to implement session state storage:

| Class / Protocol | Location | Purpose |
| :--- | :--- | :--- |
| `FastMCP` | [fastmcp_slim/fastmcp/server/server.py:1]() | Main server interface initializing storage backends |
| `Context` | [tests/server/middleware/test_middleware.py:10]() | Request context exposing state accessor methods |
| `AsyncKeyValue` | `py-key-value-aio` library | Protocol defining storage backend interface |
| `MemoryStore` | `py-key-value-aio` library | Default in-memory backend for single-server deployments |

### Data Flow Diagram

Title: "Session State Serialization Flow"
```mermaid
graph LR
    subgraph "Value_Wrapping_Flow"
        UserValue["User Value<br/>dict, list, str, etc."]
        StateValue["StateValue Pydantic Model"]
        JSON["JSON Serialization"]
        Backend["AsyncKeyValue Backend"]
    end
    
    UserValue -->|"wrapped by"| StateValue
    StateValue -->|"serialized by"| JSON
    JSON -->|"stored in"| Backend
    
    Backend -->|"retrieved as"| JSON
    JSON -->|"deserialized to"| StateValue
    StateValue -->|"unwrapped to"| UserValue
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115]()

## Two-Tier Storage System

### Serializable State (Persistent)

When you call `ctx.set_state(key, value)` with `serializable=True` (the default), FastMCP stores the value in the persistent backend. This state survives across multiple requests within the same session.

**Storage Flow:**

Title: "Serializable State Persistence Sequence"
```mermaid
sequenceDiagram
    participant Tool as FunctionTool
    participant Context as Context
    participant Server as FastMCP
    participant Backend as AsyncKeyValue
    
    Tool->>Context: await ctx.set_state("key", value)
    Context->>Context: Get session_id
    Context->>Context: Build collection key
    Context->>Context: Wrap in StateValue
    Context->>Server: set(collection, key, StateValue)
    Server->>Backend: Store serialized JSON
    Backend-->>Server: Success
    Server-->>Context: Success
    Context-->>Tool: Success
    
    Note over Backend: TTL applies to prevent memory leaks
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115](), [tests/server/middleware/test_middleware.py:10-15]()

**Key Properties:**

*   **TTL**: State expires automatically to prevent unbounded memory growth.
*   **Session Isolation**: Each session has a unique identifier, ensuring complete data isolation between concurrent client sessions.
*   **Persistence**: Values survive server restarts if configured with a persistent storage backend passed to the `FastMCP` constructor.

### Non-Serializable State (Request-Scoped)

For objects that cannot be JSON-serialized (such as active HTTP clients or database connections), use `serializable=False`. This state is stored in request-scoped dictionaries that exist exclusively for the lifetime of the current request context.

Title: "Request-Scoped State Isolation"
```mermaid
graph TB
    subgraph "Request_1"
        R1Tool["FunctionTool Execution"]
        R1Context["Context Instance"]
        R1Dict["_request_state dict"]
    end
    
    subgraph "Request_2"
        R2Tool["FunctionTool Execution"]
        R2Context["Context Instance"]
        R2Dict["_request_state dict"]
    end
    
    R1Tool -->|"ctx.set_state('client', obj, serializable=False)"| R1Context
    R1Context --> R1Dict
    R1Dict -->|"Available within request scope"| R1Tool
    
    R2Tool -->|"ctx.get_state('client')"| R2Context
    R2Context --> R2Dict
    R2Dict -->|"Returns None (different request)"| R2Tool
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115](), [tests/server/middleware/test_middleware.py:10-15]()

## Session Identification

Session state is keyed by a session ID whose resolution varies depending on the underlying transport:

*   **HTTP Transport**: FastMCP reads the `mcp-session-id` header from incoming requests, allowing distributed HTTP deployments across multiple server replicas sharing a common storage backend.
*   **STDIO/SSE Transport**: FastMCP generates a unique session UUID and caches it on the active session context.

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115]()

## User Sessions in FastMCP 4

FastMCP 4 introduces the `UserSession` dependency for stateful applications on sessionless protocols. This binds state server-side to the authenticated user identity.

Declare a `UserSession` parameter in your tool, and FastMCP injects it automatically without exposing it in the public tool schema.

```python
from fastmcp import FastMCP
from fastmcp.server.sessions import UserSession

mcp = FastMCP("Assistant")

@mcp.tool
async def remember(fact: str, session: UserSession) -> str:
    facts = await session.get("facts", default=[])
    facts.append(fact)
    await session.set("facts", facts)
    return f"Remembered {len(facts)} facts."
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115]()

## Storage Backend Configuration

FastMCP initializes the session state store during `FastMCP` server construction. By default, it utilizes an in-memory backend suitable for single-process deployments, while production multi-replica environments can plug in persistent distributed backends.

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115]()

## State Operation Methods

The `Context` class exposes asynchronous methods for state operations:

*   `set_state(key, value, *, serializable=True)`: Stores a value in session state.
*   `get_state(key)`: Retrieves a value from session state, checking request-scoped storage first before querying the persistent backend.
*   `delete_state(key)`: Removes a value from session state.

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115](), [tests/server/middleware/test_middleware.py:10-15]()

## Integration with Middleware

Session state is fully accessible within middleware components via the `Context` object, enabling request interception, authentication tracking, and contextual data injection prior to tool execution [tests/server/middleware/test_middleware.py:23-46]().

Title: "Middleware State Initialization Sequence"
```mermaid
sequenceDiagram
    participant Client as Client
    participant Middleware as Middleware
    participant Context as Context
    participant Backend as FastMCP
    participant Tool as FunctionTool
    
    Client->>Middleware: Request
    Middleware->>Middleware: Authenticate user
    Middleware->>Context: await ctx.set_state("user", user_id)
    Context->>Backend: Store user with session ID
    Backend-->>Context: Success
    Middleware-->>Tool: Execute Tool
    
    Tool->>Context: await ctx.get_state("user")
    Context->>Backend: Retrieve with session ID
    Backend-->>Context: user_id
    Context-->>Tool: user_id
```

Sources: [fastmcp_slim/fastmcp/server/server.py:1-115](), [tests/server/middleware/test_middleware.py:23-46]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/resources.mdx](docs/servers/resources.mdx)
- [fastmcp_slim/fastmcp/resources/template.py](fastmcp_slim/fastmcp/resources/template.py)
- [fastmcp_slim/fastmcp/server/providers/__init__.py](fastmcp_slim/fastmcp/server/providers/__init__.py)
- [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py](fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py)
- [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py](fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py)
- [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py](fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py)
- [tests/resources/test_resource_template.py](tests/resources/test_resource_template.py)
- [tests/server/providers/test_skill_supporting_reads.py](tests/server/providers/test_skill_supporting_reads.py)
- [tests/utilities/test_skills.py](tests/utilities/test_skills.py)

</details>



The Provider System is FastMCP's component aggregation architecture. It enables a single `FastMCP` server to expose tools, resources, and prompts from multiple sources simultaneously—local decorators, file systems, remote MCP servers, and specialized "Skills"—through a unified interface. This system implements a plugin-like pattern where each provider supplies components independently, and the server aggregates them with optional namespacing to prevent collisions [fastmcp_slim/fastmcp/server/server.py:92](), [fastmcp_slim/fastmcp/server/providers/base.py:1-27]().

## Overview and Purpose

The provider system solves the problem of dynamic component discovery and aggregation. Rather than requiring all tools to be registered directly with decorators on the main server instance, FastMCP can discover components from various sources through a pluggable provider interface. The `FastMCP` class itself utilizes an internal aggregation mechanism to query multiple providers and combine their components [fastmcp_slim/fastmcp/server/providers/aggregate.py:1-19]().

### Core Architecture Diagram

Title: Provider Aggregation and Component Flow
```mermaid
graph TB
    subgraph "FastMCP_Server_Space"
        Server["FastMCP Class"]
        Aggregator["AggregateProvider"]
        
        subgraph "Provider_Chain"
            LP["LocalProvider"]
            FSP["FileSystemProvider"]
            PP["FastMCPProvider"]
            SP["SkillsDirectoryProvider"]
        end
        
        Server --> Aggregator
        Aggregator --> LP
        Aggregator --> FSP
        Aggregator --> PP
        Aggregator --> SP
    end
    
    subgraph "Component_Entities"
        Tool["Tool Object"]
        Resource["Resource Object"]
        Prompt["Prompt Object"]
    end
    
    LP -.-> Tool
    FSP -.-> Tool
    PP -.-> Tool
    SP -.-> Resource
    
    subgraph "Execution_Flow"
        Call["call_tool()"]
        Read["read_resource()"]
        Render["render_prompt()"]
    end
    
    Server --> Call
    Call --> Aggregator
    Aggregator --> LP
```
**Sources:** [fastmcp_slim/fastmcp/server/providers/base.py:57-73](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:47-69](), [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py:177-187]()

## Provider Protocol

All providers inherit from the base `Provider` class. This class defines the interface for listing and retrieving components, as well as a mechanism for applying Transforms to components as they flow out of the provider [fastmcp_slim/fastmcp/server/providers/base.py:57-73]().

### Base Provider Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `_list_tools()` | `Sequence[Tool]` | Private implementation to return all tools this provider offers [fastmcp_slim/fastmcp/server/providers/base.py:142-156](). |
| `_list_resources()` | `Sequence[Resource]` | Private implementation to return all resources this provider offers [fastmcp_slim/fastmcp/server/providers/base.py:214-228](). |
| `_list_prompts()` | `Sequence[Prompt]` | Private implementation to return all prompts this provider offers [fastmcp_slim/fastmcp/server/providers/base.py:270-284](). |
| `lifespan()` | `AsyncIterator` | Context manager for setup/teardown logic [fastmcp_slim/fastmcp/server/providers/base.py:334-338](). |

### Implementation Semantics
- **Dynamic Discovery**: Providers like `FileSystemProvider` can re-scan sources on every request when `reload=True` is set [tests/fs/test_provider.py:170-181]().
- **Immutable Wrapping**: `wrap_transform()` returns a `_WrappedProvider` that applies a transform without mutating the original provider [fastmcp_slim/fastmcp/server/providers/base.py:106-136](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-36]().
- **Precedence**: Providers are queried in registration order; first non-None result wins for `get_*` operations, though `AggregateProvider` can be configured to return the highest version [fastmcp_slim/fastmcp/server/providers/base.py:64-68](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:156-178]().

**Sources:** [fastmcp_slim/fastmcp/server/providers/base.py:57-136](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:156-178](), [tests/fs/test_provider.py:170-181](), [fastmcp_slim/fastmcp/server/providers/wrapped_provider.py:27-36]()

## Built-in Providers

### LocalProvider
`LocalProvider` is the default storage for components registered directly on the `FastMCP` instance via decorators like `@mcp.tool`. It maintains an internal `_components` dictionary [fastmcp_slim/fastmcp/server/providers/local_provider/local_provider.py:100](). It provides methods like `add_tool()`, `add_resource()`, `add_prompt()` and corresponding decorators (`@provider.tool`, `@provider.resource`, `@provider.prompt`) for registering components [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/tools.py:104-164](), [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/resources.py:100-159](), [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/prompts.py:99-158]().

**Sources:** [fastmcp_slim/fastmcp/server/providers/local_provider/local_provider.py:100](), [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/tools.py:104-164](), [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/resources.py:100-159](), [fastmcp_slim/fastmcp/server/providers/local_provider/decorators/prompts.py:99-158]()

### FileSystemProvider
`FileSystemProvider` scans a directory for Python files and automatically registers functions decorated with standalone decorators [tests/fs/test_provider.py:20-38]().

- **Discovery Rules**: Scans recursively for `.py` files, skipping `__init__.py` and `__pycache__` [tests/fs/test_discovery.py:41-73]().
- **Standalone Decorators**: Supports discovery of `@tool`, `@resource`, and `@prompt` decorators defined in the `fastmcp` package [tests/fs/test_provider.py:86-153]().
- **Reload Mode**: When `reload=True`, it re-scans the filesystem on every request. It uses file modification times (`mtime`) to deduplicate warnings for broken files [tests/fs/test_provider.py:170-238]().
- **Import Logic**: Uses `import_module_from_file` to load modules dynamically, supporting relative imports if the directory is a package [tests/fs/test_discovery.py:86-154]().

**Sources:** [tests/fs/test_provider.py:20-238](), [tests/fs/test_discovery.py:41-154](), [fastmcp_slim/fastmcp/server/providers/filesystem.py:1-20]()

### Skills Providers
The Skills Provider system exposes agent skill directories (containing instructions and reference files) as MCP resources [docs/servers/providers/skills.mdx:12-18]().

- **SkillProvider**: Handles a single skill folder. It loads the main file, parses frontmatter, scans for supporting files, and creates resources for the main file, a synthetic `_manifest` JSON resource, and supporting files [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py:177-187](), [docs/servers/providers/skills.mdx:123-136]().
- **SkillsDirectoryProvider**: Scans one or more root directories and creates a `SkillProvider` for each valid skill folder it finds. A folder is considered a valid skill if it contains the main file (default: `SKILL.md`) [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:1-19](), [docs/servers/providers/skills.mdx:139-150]().
- **Frontmatter Parsing**: Skills support YAML-like frontmatter in `SKILL.md` for metadata like description and version [tests/server/providers/test_skills_provider.py:20-63](). The `parse_frontmatter` function handles this, including malformed YAML gracefully [tests/server/providers/test_skills_provider.py:91-118]().
- **Resource URIs**: Uses the `skill://{skill_name}/{file_path}` scheme. The main instruction file is `skill://{skill_name}/SKILL.md`, the manifest is `skill://{skill_name}/_manifest`, and supporting files are `skill://{skill_name}/{file_path}` [docs/servers/providers/skills.mdx:77-111]().
- **Vendor Providers**: FastMCP includes pre-configured providers for popular AI coding tools like `ClaudeSkillsProvider`, `CursorSkillsProvider`, etc., which extend `SkillsDirectoryProvider` with appropriate default directories [docs/servers/providers/skills.mdx:166-178](), [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:100-102]().

**Sources:** [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py:177-187](), [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:1-19](), [tests/server/providers/test_skills_provider.py:20-63](), [tests/server/providers/test_skills_provider.py:91-118](), [docs/servers/providers/skills.mdx:12-18](), [docs/servers/providers/skills.mdx:77-111](), [docs/servers/providers/skills.mdx:123-136](), [docs/servers/providers/skills.mdx:139-150](), [docs/servers/providers/skills.mdx:166-178](), [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:100-102]()

### FastMCPProvider
`FastMCPProvider` wraps an existing `FastMCP` server and exposes its components through the `Provider` interface. This is crucial for server composition and mounting, allowing one FastMCP server to act as a provider for another. It ensures that when components from the wrapped server are executed, the wrapped server's middleware chain is correctly invoked [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:1-9]().

- **Delegation**: `FastMCPProviderTool` and `FastMCPProviderResource` are special component classes that delegate their `run()` or `read()` methods to the wrapped server's `call_tool()` or `read_resource()` respectively [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-45](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:130-137]().
- **Middleware Execution**: This delegation ensures that the full middleware stack of the *wrapped* server is executed, not just the calling server's [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:40-44](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:135-137]().

**Sources:** [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:1-9](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:38-45](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:130-137]()

## Provider Aggregation and Namespacing

`AggregateProvider` manages multiple providers. It supports **Namespacing** by automatically wrapping added providers with a `Namespace` transform if a namespace string is provided [fastmcp_slim/fastmcp/server/providers/aggregate.py:90-116]().

### Namespaced Component Discovery Diagram

Title: Component URI and Name Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["'Read the weather config'" ]
    end

    subgraph "Code_Entity_Space"
        Aggregator["AggregateProvider"]
        
        subgraph "Provider_weather"
            ConfigRes["SkillResource (uri='skill://weather/SKILL.md')"]
        end
        
        subgraph "Provider_local"
            LocalTool["Tool (name='get_weather')"]
        end
        
        Transform["Namespace('ns')"]
    end

    UserQuery -->|Routes to| Aggregator
    Aggregator -->|Checks| ConfigRes
    Aggregator -->|Checks| LocalTool
    ConfigRes --> Transform
    LocalTool --> Transform
    Transform -->|Result| FinalURI["'skill://ns/weather/SKILL.md'"]
    Transform -->|Result| FinalName["'ns_get_weather'"]
```
**Sources:** [fastmcp_slim/fastmcp/server/providers/aggregate.py:90-116](), [fastmcp_slim/fastmcp/server/providers/base.py:106-136]()

## Custom Provider Implementation

Developers create custom providers by subclassing `Provider` and overriding private `_list_*` and `_get_*` methods [fastmcp_slim/fastmcp/server/providers/base.py:57-73]().

```python
from fastmcp.server.providers import Provider
from fastmcp.tools import Tool

class DatabaseProvider(Provider):
    def __init__(self, db_url: str):
        super().__init__()
        self.db = Database(db_url)

    async def _list_tools(self) -> list[Tool]:
        rows = await self.db.fetch("SELECT * FROM tools")
        return [self._make_tool(row) for row in rows]

    async def _get_tool(self, name: str, version=None) -> Tool | None:
        row = await self.db.fetchone("SELECT * FROM tools WHERE name = ?", name)
        return self._make_tool(row) if row else None
```

**Sources:** [fastmcp_slim/fastmcp/server/providers/base.py:12-26](), [fastmcp_slim/fastmcp/server/providers/base.py:57-73]()

---

# Page: Middleware

# Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/prompts/function_prompt.py](fastmcp_slim/fastmcp/prompts/function_prompt.py)
- [fastmcp_slim/fastmcp/server/middleware/error_handling.py](fastmcp_slim/fastmcp/server/middleware/error_handling.py)
- [fastmcp_slim/fastmcp/server/middleware/logging.py](fastmcp_slim/fastmcp/server/middleware/logging.py)
- [fastmcp_slim/fastmcp/server/middleware/rate_limiting.py](fastmcp_slim/fastmcp/server/middleware/rate_limiting.py)
- [tests/prompts/test_prompt.py](tests/prompts/test_prompt.py)
- [tests/server/middleware/test_error_handling.py](tests/server/middleware/test_error_handling.py)
- [tests/server/middleware/test_logging_methods_filter.py](tests/server/middleware/test_logging_methods_filter.py)
- [tests/server/middleware/test_rate_limiting.py](tests/server/middleware/test_rate_limiting.py)

</details>



## Purpose and Scope

This page details the **middleware architecture** in FastMCP servers. Middleware wraps the request handling pipeline to intercept and modify MCP requests and responses. This enables implementing cross-cutting functionality such as caching, authentication, logging, rate limiting, error handling, and response transformation consistently across components without changing their implementation.

Middleware is a FastMCP-specific extension and is not part of the official MCP protocol specification.

Sources: `docs/servers/middleware.mdx:4-16`()

---

## Middleware Architecture

### Execution Pipeline

Middleware forms a nested bidirectional pipeline around server operations. When an MCP request arrives, it flows sequentially through each middleware added to the server in order. Each middleware can inspect or modify the request, then calls `call_next(context)` to invoke the next middleware or eventually the target handler. After the handler completes, the response flows back through the same middleware in reverse order:

```text
Request → Middleware A → Middleware B → Handler → Middleware B → Middleware A → Response
```

Not calling `call_next()` stops the chain and short-circuits further processing.

The chain is constructed by wrapping the middlewares into a callable chain using `make_middleware_wrapper()` which captures the next callable in the sequence.

Title: Middleware Execution and Construction Pipeline
```mermaid
graph TB
  subgraph "FastMCP Initialization"
    FMCP_init["FastMCP.__init__()"]
    FMCP_middleware_list["self._middleware: list of Middleware"]
    FMCP_init --> FMCP_middleware_list
  end

  subgraph "Chain Construction"
    MW_wrap["make_middleware_wrapper(middleware, call_next)"]
    Wrapped_MW1["Wrapped Middleware 1"]
    Wrapped_MW2["Wrapped Middleware 2"]
    Chain["Final Middleware Chain"]
    FMCP_middleware_list --> MW_wrap
    MW_wrap --> Wrapped_MW1
    Wrapped_MW1 --> Wrapped_MW2
    Wrapped_MW2 --> Chain
  end

  subgraph "Execution Pipeline"
    Chain --> MW_call["Middleware.__call__(context)"]
    MW_call --> Dispatch["_dispatch_handler(context)"]
    Dispatch --> Hooks["Middleware hooks on_message, on_request, on_call_tool, ..."]
    Hooks --> call_next["call_next(context)"]
    call_next --> Handler["Component Handler (tool/resource/prompt)"]
    Handler --> Hooks
  end

  FMCP_init --> MW_wrap
```

Sources: `docs/servers/middleware.mdx:18-30`(), `fastmcp_slim/fastmcp/server/middleware/middleware.py:66-76`()

### Middleware Registration and Ordering

Middleware is registered on a `FastMCP` server instance via `add_middleware(middleware: Middleware)`. The first middleware added is the outermost layer on the request path and innermost on the response path (last outbound):

```python
mcp = FastMCP("MyServer")
mcp.add_middleware(ErrorHandlingMiddleware())  # 1st in, last out
mcp.add_middleware(RateLimitingMiddleware())   # 2nd in, 2nd out
mcp.add_middleware(LoggingMiddleware())        # 3rd in, first out
```

Ordering matters: error handling should come early to catch all exceptions; logging late to capture the final outcome of requests.

When mounting servers (server composition), middleware applies hierarchically—the parent's middleware runs for all requests including ones routed to mounted servers, and mounted-server middleware applies only to its own components.

Sources: `docs/servers/middleware.mdx:47-88`()

---

## Hook Hierarchy

FastMCP middleware provides multiple hooks organized from general to specific on a per-request basis. Middleware hooks are async methods with signature:

```python
async def hook_name(
    self,
    context: MiddlewareContext,
    call_next: Callable[[MiddlewareContext], Awaitable[Any]],
) -> Any:
    # pre-processing
    result = await call_next(context)
    # post-processing
    return result
```

These hooks form a hierarchy that lets middleware target exactly the desired scope:

| Level | Hook(s) | Purpose |
|---|---|---|
| **Message** | `on_message` | All MCP messages (requests + notifications) |
| **Type** | `on_request`, `on_notification` | Requests expecting response vs. fire-and-forget |
| **Operation** | `on_call_tool`, `on_read_resource`, `on_get_prompt`, etc. | Operation-specific handling |
| **Lifecycle** | `on_initialize` | Initial handshake during client connect (legacy protocol only) |

All inbound messages pass through `on_message`, `on_request` (if request), and/or `on_notification` (if notification), even malformed or unroutable ones. Operation hooks fire exactly once per routed request.

Multi-round tool calls (elicitation rounds) also flow through the full middleware chain per round, with `on_call_tool` called once each round.

Title: Middleware Hook Dispatch Logic
```mermaid
graph TD
  MW_call["Middleware.__call__()"] --> Dispatch["_dispatch_handler()"]

  subgraph Dispatch Logic
    Dispatch --> MsgHook["on_message"]
    Dispatch --> TypeCheck["Check context.type"]
    TypeCheck --> |"request"| RequestHook["on_request"]
    TypeCheck --> |"notification"| NotificationHook["on_notification"]
    Dispatch --> MethodCheck["Match context.method"]
    MethodCheck --> |"tools/call"| ToolHook["on_call_tool"]
    MethodCheck --> |"resources/read"| ResourceHook["on_read_resource"]
    MethodCheck --> |"prompts/get"| PromptHook["on_get_prompt"]
    MethodCheck --> |"initialize"| InitializeHook["on_initialize"]
  end

  MsgHook --> RequestHook
  RequestHook --> ToolHook
  ToolHook --> call_next["call_next(context)"]
```

Sources: `fastmcp_slim/fastmcp/server/middleware/middleware.py:82-126`(), `docs/servers/middleware.mdx:87-116`()

---

## MiddlewareContext

Every middleware hook receives a `MiddlewareContext` argument parameterized with the request message type. This context provides unified access to details about the request and server context:

| Attribute | Type | Description |
|---|---|---|
| `message` | `T` | The raw MCP request or notification message object |
| `method` | `str` | MCP method string (e.g., `"tools/call"`) |
| `source` | `str` | `"client"` or `"server"` to indicate origin |
| `type` | `str` | Message type: `"request"` or `"notification"` |
| `fastmcp_context` | `Context` (optional) | The internal `fastmcp.server.context.Context` instance for the request |

Sources: `fastmcp_slim/fastmcp/server/middleware/middleware.py:46-63`(), `docs/servers/middleware.mdx:117-129`()

---

## Built-In Middleware

FastMCP provides several built-in middleware implementations addressing common cross-cutting concerns.

### ResponseCachingMiddleware
Caches responses for `tools/call`, `resources/read`, and `prompts/get` requests using TTL-based cache entries. It uses an `AsyncKeyValue` store to store serialized response wrappers [`fastmcp_slim/fastmcp/server/middleware/caching.py:34-291`]().

### LoggingMiddleware and StructuredLoggingMiddleware
Logs every MCP message passing through, optionally including serialized payloads and timing metrics. `StructuredLoggingMiddleware` extends this with JSON structured logs suitable for ingestion and analysis [`fastmcp_slim/fastmcp/server/middleware/logging.py:148-213`]().

### AuthMiddleware
Enforces authorization policies globally or per-component scopes using callables like `require_scopes` and `require_roles` [`docs/servers/authorization.mdx:13-143`]().

### ErrorHandlingMiddleware
Catches exceptions during request processing and transforms them into consistent MCP error responses (`MCPError`). Maps standard exceptions like `ValueError`, `FileNotFoundError`, and `PermissionError` to proper JSON-RPC error codes [`fastmcp_slim/fastmcp/server/middleware/error_handling.py:80-135`]().

### RetryMiddleware
Implements configurable automatic retries for transient failures like connection errors or timeouts using exponential backoff [`fastmcp_slim/fastmcp/server/middleware/error_handling.py:136-181`]().

### RateLimitingMiddleware
Protects the server from abuse using token bucket or sliding window algorithms to enforce rate limits per client or globally [`fastmcp_slim/fastmcp/server/middleware/rate_limiting.py:25-198`]().

### ResponseLimitingMiddleware
Truncates excessively large tool responses to keep responses within configured size limits [`fastmcp_slim/fastmcp/server/middleware/response_limiting.py:1-166`]().

Sources: `fastmcp_slim/fastmcp/server/middleware/caching.py:34-291`(), `fastmcp_slim/fastmcp/server/middleware/logging.py:148-213`(), `fastmcp_slim/fastmcp/server/middleware/error_handling.py:40-181`(), `fastmcp_slim/fastmcp/server/middleware/rate_limiting.py:25-198`(), `fastmcp_slim/fastmcp/server/middleware/response_limiting.py:1-166`()

---

## Custom Middleware Creation

To create custom middleware, subclass the `Middleware` base class and override relevant hook methods to intercept specific stages of request processing. Use `call_next(context)` to invoke downstream middleware or handlers:

```python
from fastmcp.server.middleware import Middleware, MiddlewareContext

class MyMiddleware(Middleware):
    async def on_call_tool(self, context: MiddlewareContext, call_next):
        print(f"Executing tool: {context.message.name}")
        result = await call_next(context)
        print("Execution complete")
        return result
```

Add your middleware to a FastMCP server instance via `add_middleware()`.

Sources: `docs/servers/middleware.mdx:611-628`(), `fastmcp_slim/fastmcp/server/middleware/middleware.py:128-205`()

---

## Summary Diagram: Middleware Ecosystem

Title: Middleware Ecosystem Code Entity Mapping
```mermaid
graph TB
  subgraph "FastMCP Server Construction"
    FMCP["FastMCP instance"]
    FMCP --> |"adds"| AddMW["add_middleware(middleware)"]
    AddMW --> MWList["_middleware list"]
  end

  subgraph "Middleware Classes"
    RC["ResponseCachingMiddleware\n(fastmcp/server/middleware/caching.py)"]
    RL["RateLimitingMiddleware\n(fastmcp/server/middleware/rate_limiting.py)"]
    LG["LoggingMiddleware, StructuredLoggingMiddleware\n(fastmcp/server/middleware/logging.py)"]
    EH["ErrorHandlingMiddleware, RetryMiddleware\n(fastmcp/server/middleware/error_handling.py)"]
    RM["ResponseLimitingMiddleware\n(fastmcp/server/middleware/response_limiting.py)"]
    AU["AuthMiddleware\n(docs/servers/authorization.mdx)"]
    CU["Custom Middleware\n(subclasses of Middleware)"]
  end

  subgraph "Execution Pipeline"
    MWList --> MP["Execution pipeline wraps"]
    MP --> Handler["Component Handlers\nTools, Resources, Prompts"]
  end

  MWList -- "registry order" --> RC
  MWList -- "registry order" --> RL
  MWList -- "registry order" --> LG
  MWList -- "registry order" --> EH
  MWList -- "registry order" --> RM
  MWList -- "registry order" --> AU
  MWList -- "registry order" --> CU

  RC -->|caches responses| Handler
  RL -->|rate limits calls| Handler
  LG -->|logs requests| Handler
  EH -->|handles errors| Handler
  RM -->|limits response size| Handler
  AU -->|checks authorization| Handler
  CU -->|custom behavior| Handler
```

Sources: `fastmcp_slim/fastmcp/server/middleware/caching.py:34-291`(), `fastmcp_slim/fastmcp/server/middleware/rate_limiting.py:25-198`(), `fastmcp_slim/fastmcp/server/middleware/logging.py:148-213`(), `fastmcp_slim/fastmcp/server/middleware/error_handling.py:17-181`()

---

# Page: HTTP Servers

# HTTP Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)
- [fastmcp_slim/fastmcp/server/event_store.py](fastmcp_slim/fastmcp/server/event_store.py)
- [tests/server/test_event_store.py](tests/server/test_event_store.py)

</details>



## Purpose and Scope

This document covers running FastMCP servers over HTTP using either **Streamable HTTP** or **SSE (Server-Sent Events)** transports. It details HTTP server architecture, ASGI integration, custom routes, event stores, user elicitation, LLM sampling, lifespan management, and host/origin protection [fastmcp_slim/fastmcp/server/http.py:43-114](), [fastmcp_slim/fastmcp/server/mixins/transport.py:130-190]().

Sources: [fastmcp_slim/fastmcp/server/http.py:43-114](), [fastmcp_slim/fastmcp/server/mixins/transport.py:130-190]()

---

## HTTP Transport Types

FastMCP supports two HTTP-based transports, both implemented as Starlette ASGI applications:

| Transport | Description | Use Case |
|---|---|---|
| **Streamable HTTP** | Bidirectional support via standard HTTP requests with event streaming and resumability [fastmcp_slim/fastmcp/server/http.py:43-78](). | **Recommended** for production. Compatible with load balancers and serverless environments [docs/deployment/http.mdx:16-23](). |
| **SSE** | POST `/messages` for requests, GET `/sse` for event stream [fastmcp_slim/fastmcp/server/http.py:270-280](). | Support for clients requiring traditional Server-Sent Events [docs/deployment/http.mdx:81-85](). |

Sources: [fastmcp_slim/fastmcp/server/http.py:43-78](), [fastmcp_slim/fastmcp/server/http.py:270-280](), [docs/deployment/http.mdx:16-23]()

---

## Creating HTTP Applications

### Using `http_app()`

The `FastMCP.http_app()` method returns a Starlette application instance [fastmcp_slim/fastmcp/server/http.py:218-223]() configured with the requested transport, event store, and middleware.

```python
from fastmcp import FastMCP

mcp = FastMCP("MyServer")

@mcp.tool()
def process(data: str) -> str:
    return f"Processed {data}"

# Create Streamable HTTP application (default)
app = mcp.http_app(path="/mcp")
```

Sources: [fastmcp_slim/fastmcp/server/http.py:218-223](), [docs/deployment/http.mdx:117-121]()

### Using `run()` with HTTP

For standalone execution, specify `transport="http"` in the `run()` method [docs/deployment/http.mdx:38-40]().

```python
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
```

Sources: [docs/deployment/http.mdx:25-40]()

---

## HTTP Server Architecture and Request Pipeline

### Component Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Expose my FastMCP server via Streamable HTTP'"]
        ConfigIntent["'Configure custom path /api/mcp and EventStore'"]
    end

    subgraph "Code Entity Space: FastMCP & Starlette"
        FastMCPClass["FastMCP Server Instance<br/>(fastmcp_slim/fastmcp/server/server.py)"]
        HTTPApp["http_app()<br/>(fastmcp_slim/fastmcp/server/mixins/transport.py)"]
        SHTTPApp["StreamableHTTPASGIApp<br/>(fastmcp_slim/fastmcp/server/http.py)"]
        ReqCtxMW["RequestContextMiddleware<br/>(fastmcp_slim/fastmcp/server/http.py)"]
        EventStoreClass["EventStore<br/>(fastmcp_slim/fastmcp/server/event_store.py)"]
        SessionMgr["FastMCPStreamableHTTPSessionManager<br/>(fastmcp_slim/fastmcp/server/http.py)"]
    end

    UserIntent -->|calls| HTTPApp
    ConfigIntent -->|parameters| HTTPApp
    HTTPApp -->|initializes| SHTTPApp
    HTTPApp -->|attaches| EventStoreClass
    HTTPApp -->|wraps with| ReqCtxMW
    SHTTPApp -->|manages sessions| SessionMgr
    ReqCtxMW -->|exposes context to| FastMCPClass
```

Sources: [fastmcp_slim/fastmcp/server/http.py:43-114](), [fastmcp_slim/fastmcp/server/http.py:218-268](), [fastmcp_slim/fastmcp/server/mixins/transport.py:25-26](), [fastmcp_slim/fastmcp/server/event_store.py:52-82]()

### Request and Execution Pipeline

```mermaid
graph TB
    subgraph "ASGI Layer"
        Client["HTTP Client Request"] -->|ASGI Protocol| ASGI["ASGI Server (Uvicorn)"]
    end
    
    subgraph "Middleware Stack"
        ASGI --> RCMW["RequestContextMiddleware<br/>(fastmcp_slim/fastmcp/server/http.py)"]
        RCMW --> AuthMW["RequireAuthMiddleware<br/>(Authentication Providers)"]
        AuthMW --> CustomMW["Custom Starlette Middleware<br/>(CORS, Logging)"]
    end
    
    subgraph "FastMCP Execution"
        CustomMW --> Handler["StreamableHTTPASGIApp<br/>(fastmcp_slim/fastmcp/server/http.py)"]
        Handler --> MCP["FastMCP Dispatcher"]
        MCP --> Tool["Tool Function Execution<br/>(Dependency Injection)"]
    end
    
    subgraph "Context Access"
        Tool -.->|get_http_request()| RCMW
    end
```

Sources: [fastmcp_slim/fastmcp/server/http.py:80-114](), [fastmcp_slim/fastmcp/server/http.py:218-268](), [fastmcp_slim/fastmcp/server/dependencies.py:168]()

---

## Event Store and Resumability

FastMCP provides an `EventStore` implementation backed by `AsyncKeyValue` (`fastmcp_slim/fastmcp/server/event_store.py:52-82]`). It enables SSE polling and stream resumability by storing emitted events so clients can replay them after reconnecting [fastmcp_slim/fastmcp/server/event_store.py:53-57](). It utilizes striped locks (`_LOCK_STRIPES = 64`) to serialize read-modify-write operations on stream event lists without blocking independent streams [fastmcp_slim/fastmcp/server/event_store.py:35-108]().

Sources: [fastmcp_slim/fastmcp/server/event_store.py:35-108](), [fastmcp_slim/fastmcp/server/event_store.py:52-82]()

---

## Accessing HTTP Context and Snapshotting

Tools, resources, and prompts can access request-scoped HTTP details using dependency injection helpers defined in `fastmcp_slim/fastmcp/server/dependencies.py`:
- `get_http_request()`: Returns the Starlette `Request` object [fastmcp_slim/fastmcp/server/dependencies.py:168]().
- `get_http_headers()`: Returns cleaned request headers [tests/server/http/test_http_dependencies.py:149-156]().

When executing background tasks, FastMCP snapshots request headers so workers can retrieve them via `get_task_context()` [tests/server/http/test_http_dependencies.py:180-186]().

Sources: [fastmcp_slim/fastmcp/server/dependencies.py:168](), [tests/server/http/test_http_dependencies.py:149-186]()

---

## Custom HTTP Routes

FastMCP allows registering custom endpoints alongside MCP routes using the `@server.custom_route` decorator [fastmcp_slim/fastmcp/server/mixins/transport.py:130-179](). Custom routes from mounted sub-servers are collected recursively into the root HTTP application [fastmcp_slim/fastmcp/server/mixins/transport.py:180-190]().

```python
from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

server = FastMCP("MyCustomServer")

@server.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})
```

Sources: [fastmcp_slim/fastmcp/server/mixins/transport.py:130-190](), [tests/server/http/test_custom_routes.py:10-20]()

---

## User Elicitation and Sampling over HTTP

Over Streamable HTTP, user elicitation (`ctx.elicit()`) and LLM sampling (`ctx.sample()`) operate via bidirectional message passing handled by session managers and event stores [fastmcp_slim/fastmcp/server/http.py:68-73](). The server dispatches requests back to the connected client over the open session stream.

```python
@mcp.tool
async def ask_user(ctx: Context) -> str:
    result = await ctx.elicit("Confirm action?", response_type=str)
    return result.data
```

Sources: [fastmcp_slim/fastmcp/server/http.py:68-73](), [tests/client/test_streamable_http.py:29-36]()

---

## Lifespan and ASGI Integration

When mounting a FastMCP app inside an outer ASGI application (such as Starlette or FastAPI), you must propagate the lifespan to initialize session managers and task groups [fastmcp_slim/fastmcp/server/http.py:98-107]().

```python
from starlette.applications import Starlette
from starlette.routing import Mount
from fastmcp import FastMCP

mcp = FastMCP("MyServer")
mcp_app = mcp.http_app()

app = Starlette(
    routes=[Mount("/mcp", mcp_app)], 
    lifespan=mcp_app.lifespan
)
```

Failing to supply the lifespan raises a `RuntimeError` with integration guidance [fastmcp_slim/fastmcp/server/http.py:98-110]().

Sources: [fastmcp_slim/fastmcp/server/http.py:80-114](), [tests/client/test_streamable_http.py:117-124]()

---

## Host and Origin Protection

FastMCP includes built-in request guards to validate `Host` and browser `Origin` headers against DNS rebinding and unauthorized embedding [docs/deployment/http.mdx:104-108]().

```python
mcp = FastMCP("My Server")

app = mcp.http_app(
    host_origin_protection=True,
    allowed_hosts=["mcp.example.com"],
    allowed_origins=["https://app.example.com"],
)
```

These settings normalize hosts, check loopback bindings [fastmcp_slim/fastmcp/server/http.py:116-162](), and can be configured via environment variables like `FASTMCP_HTTP_HOST_ORIGIN_PROTECTION` [docs/more/settings.mdx:46-48]().

Sources: [docs/deployment/http.mdx:104-121](), [fastmcp_slim/fastmcp/server/http.py:116-215]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_consent_page.py](tests/server/auth/test_oauth_consent_page.py)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of authentication providers, token verification, scope-based authorization, multi-auth, and SSRF protections in FastMCP servers. For information about HTTP server setup, see [HTTP Servers](#3.9). For details on accessing authenticated request context, see [Session State Management](#3.6). For deep dives into the OAuth/OIDC proxy pattern, see [OAuth Proxy Architecture](#7.3).

## Overview

FastMCP provides comprehensive authentication and authorization capabilities for securing MCP servers and their components. The system supports:

- **OAuth 2.1 proxy pattern** — Bridges traditional OAuth providers (GitHub, Google, Azure, etc.) to MCP's Dynamic Client Registration (DCR) flow [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:1-17](), [tests/server/auth/providers/test_azure.py:31-51]().
- **Identity Assertion (ID-JAG)** — Implements SEP-990 for enterprise "on-behalf-of" flows using RFC 7523 `jwt-bearer` grants [fastmcp_slim/fastmcp/server/auth/identity_assertion.py:7-25]().
- **Token verification** — Multiple strategies for validating access tokens, including JWT, OIDC, and provider-specific API calls [fastmcp_slim/fastmcp/server/auth/providers/jwt.py:1-15](), [tests/server/auth/test_jwt_provider.py:14-15]().
- **Component-level authorization** — Fine-grained auth checks on individual tools, resources, and prompts via scope-based decorators and middleware [tests/server/auth/test_authorization.py:12-19]().
- **Client authentication** — Browser-based OAuth flows with persistent token storage [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:8-12]().
- **Security features** — PKCE forwarding, consent screens with CSRF protection, and CIMD (Client ID Metadata Document) support [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py:1-10](), [fastmcp_slim/fastmcp/server/auth/cimd.py:1-10]().

Sources: [fastmcp_slim/fastmcp/server/auth/auth.py:26-32](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:75-80]()

## Authentication Architecture

### Core Components and Flow

Diagram: "Server Authentication Architecture"
```mermaid
graph TB
    subgraph "Server_Authentication_Layer"
        AuthProvider["OAuthProvider Interface<br/>fastmcp/server/auth/auth.py"]
        
        subgraph "OAuth_Proxy_Components"
            OAuthProxy["OAuthProxy Class<br/>fastmcp/server/auth/oauth_proxy/proxy.py"]
            OIDCProxy["OIDCProxy Class<br/>fastmcp/server/auth/oidc_proxy.py"]
            IdentityAssertion["IdentityAssertionValidator<br/>fastmcp/server/auth/identity_assertion.py"]
        end
        
        subgraph "Token_Verification"
            TokenVerifier["TokenVerifier Protocol<br/>fastmcp/server/auth/auth.py"]
            JWTVerifier["JWTVerifier Class<br/>fastmcp/server/auth/providers/jwt.py"]
        end
        
        AuthProvider --> OAuthProxy
        AuthProvider --> OIDCProxy
        AuthProvider --> TokenVerifier
        
        OAuthProxy --> JWTVerifier
        OAuthProxy --> IdentityAssertion
        OIDCProxy --> JWTVerifier
    end
    
    subgraph "HTTP_Middleware_Stack"
        AuthMiddleware["AuthMiddleware Class<br/>fastmcp/server/middleware/authorization.py"]
        
        AuthMiddleware --> AuthProvider
    end
    
    subgraph "Component_Authorization"
        Component["Tool/Resource/Prompt"]
        AuthContext["AuthContext Model<br/>fastmcp/server/auth/auth.py"]
        
        Component --> AuthContext
    end
```
Sources: [fastmcp_slim/fastmcp/server/auth/auth.py:26-32](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:75-80](), [fastmcp_slim/fastmcp/server/middleware/authorization.py:1-10]()

## Token Verification

FastMCP servers can validate bearer tokens issued by external systems, acting as a resource server. The `TokenVerifier` class handles signature verification, expiration, and claim extraction [docs/servers/auth/token-verification.mdx:47-55](). For JWTs, `JWTVerifier` supports JWKS endpoint integration for automatic public key rotation and various algorithms [fastmcp_slim/fastmcp/server/auth/providers/jwt.py:207-210]().

```python
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import JWTVerifier

verifier = JWTVerifier(
    jwks_uri="https://auth.yourcompany.com/.well-known/jwks.json",
    issuer="https://auth.yourcompany.com",
    audience="mcp-production-api"
)

mcp = FastMCP(name="Protected API", auth=verifier)
```
Sources: [docs/servers/auth/token-verification.mdx:47-55](), [fastmcp_slim/fastmcp/server/auth/providers/jwt.py:207-210]()

## Scope-Based Authorization

FastMCP provides a callable-based authorization system that allows fine-grained control over access to tools, resources, and prompts via `AuthContext` [docs/servers/authorization.mdx:24-35]().

### Built-in Authorization Helpers

- **`require_scopes(*scopes)`**: Ensures the authenticated token possesses all specified OAuth scopes [docs/servers/authorization.mdx:40-53]().
- **`require_roles(*roles, extract)`**: Validates roles from provider-specific claims within the token [docs/servers/authorization.mdx:66-79]().
- **`restrict_tag(tag, scopes)`**: Applies scope requirements conditionally based on component tags [docs/servers/authorization.mdx:134-148]().

Sources: [docs/servers/authorization.mdx:24-148]()

## Multi-Authentication

FastMCP supports `MultiAuth`, allowing a server to accept tokens from multiple authentication sources [tests/server/auth/test_multi_auth.py:61-66]().

Diagram: "Multi-Authentication Verification Flow"
```mermaid
graph TD
    Client1[Client_A] --> Token1[Token_From_Source_1]
    Client2[Client_B] --> Token2[Token_From_Source_2]

    subgraph "FastMCP_Server"
        MultiAuth["MultiAuth<br/>fastmcp/server/auth/multi_auth.py"]
        Verifier1[TokenVerifier_1]
        Verifier2[TokenVerifier_2]
        
        MultiAuth --> Verifier1
        MultiAuth --> Verifier2
    end

    Token1 --> MultiAuth
    Token2 --> MultiAuth

    MultiAuth --> AccessGranted[Access_Granted]
```
Sources: [tests/server/auth/test_multi_auth.py:61-66]()

## SSRF Protections

FastMCP incorporates robust Server-Side Request Forgery (SSRF) protections when fetching external resources like JWKS endpoints [fastmcp_slim/fastmcp/server/auth/ssrf.py:1-20](). Key protections include DNS resolution/IP validation, DNS pinning, HTTPS enforcement, and proxy trust options [fastmcp_slim/fastmcp/server/auth/ssrf.py:141-177]().

Sources: [fastmcp_slim/fastmcp/server/auth/ssrf.py:1-177]()

## Identity Provider Integrations

FastMCP offers pre-built integrations for various identity providers. For detailed per-provider setup instructions (Azure, Google, GitHub, AWS Cognito, Auth0, WorkOS, Descope, Scalekit, Supabase, Clerk, Discord, OCI, and HuggingFace), see [Identity Provider Integrations](#3.10.1).

Sources: [docs/servers/auth/oauth-proxy.mdx:12-24]()

---

# Page: Identity Provider Integrations

# Identity Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/showcase.mdx](docs/community/showcase.mdx)
- [docs/integrations/permit.mdx](docs/integrations/permit.mdx)
- [docs/v3/development/v3-notes/auth-provider-env-vars.mdx](docs/v3/development/v3-notes/auth-provider-env-vars.mdx)

</details>



## Purpose and Scope

This page details the implementation, configuration, and data flow of identity provider integrations within FastMCP. These modules allow FastMCP servers to authenticate users against external OAuth 2.0 and OpenID Connect (OIDC) providers. FastMCP supports both the OAuth Proxy pattern for legacy or non-DCR (Dynamic Client Registration) compliant providers and direct DCR-compliant remote provider integrations.

---

## Azure (Microsoft Entra ID)

The `AzureProvider` class defined in `fastmcp_slim/fastmcp/server/auth/providers/azure.py` [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97]() facilitates authentication with Azure/Microsoft Entra ID. Because Azure does not support Dynamic Client Registration, this integration uses the OAuth Proxy pattern.

### Configuration & Scopes

To integrate Azure, configure an App registration in the Azure Portal [docs/integrations/azure.mdx:28-32](). 

*   `required_scopes`: Unprefixed scope names (e.g., `["read", "write"]`) that are automatically prefixed with the `identifier_uri` during initialization [fastmcp_slim/fastmcp/server/auth/providers/azure.py:47-50]().
*   `additional_authorize_scopes`: Full-format scopes (e.g., `["User.Read"]`) that are not prefixed, validated, or advertised to clients [fastmcp_slim/fastmcp/server/auth/providers/azure.py:51-54]().
*   Standard OIDC scopes (`openid`, `profile`, `email`, `offline_access`) bypass prefixing [fastmcp_slim/fastmcp/server/auth/providers/azure.py:34-37](), [tests/server/auth/providers/test_azure_scopes.py:31-39]().

### Implementation & Data Flow

`AzureProvider` extends `OAuthProxy` [fastmcp_slim/fastmcp/server/auth/oauth_proxy.py]() and constructs endpoints using `tenant_id` [fastmcp_slim/fastmcp/server/auth/providers/azure.py:146-147](). The `AzureJWTVerifier` validates tokens using JWKS [fastmcp_slim/fastmcp/server/auth/providers/azure.py:200-200]().

```mermaid
graph TD
    subgraph "Code Entity Space: fastmcp_slim/fastmcp/server/auth/providers/azure.py"
        A["FastMCP()"] --> B["AzureProvider()"]
        B --> C["OAuthProxy()"]
        C --> D["AzureJWTVerifier()"]
    end

    subgraph "Azure Endpoints & Portal"
        L["AuthorizationEndpoint"]
        M["TokenEndpoint"]
        N["JWKSEndpoint"]
    end

    B -- "Redirects" --> L
    L -- "Authorizes" --> M
    M -- "Issues JWT" --> D
    D -- "Verifies JWKS" --> N

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Azure Integration Code-Entity Mapping**
Sources: [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy.py]()

Sources: [fastmcp_slim/fastmcp/server/auth/providers/azure.py:39-97](), [docs/integrations/azure.mdx:28-125](), [tests/server/auth/providers/test_azure_scopes.py:31-66]()

---

## Google OAuth

The `GoogleProvider` class in `fastmcp_slim/fastmcp/server/auth/providers/google.py` [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-22]() integrates FastMCP with Google OAuth via the OAuth Proxy pattern.

### Scope Normalization and Token Verification

Google accepts shorthand scopes (e.g., `email`) but returns full URI forms. The function `_normalize_google_scope` handles normalization [fastmcp_slim/fastmcp/server/auth/providers/google.py:48-55](). The `GoogleTokenVerifier` validates tokens against Google's `tokeninfo` and fetches user profile data from `userinfo` [fastmcp_slim/fastmcp/server/auth/providers/google.py:58-122]().

```mermaid
graph TD
    subgraph "Code Entity Space: fastmcp_slim/fastmcp/server/auth/providers/google.py"
        GP["GoogleProvider()"] --> OP["OAuthProxy()"]
        GTV["GoogleTokenVerifier()"] --> TC["TokenCache()"]
    end

    subgraph "Google APIs"
        TE["TokeninfoEndpoint"]
        UE["UserinfoEndpoint"]
    end

    OP --> GTV
    GTV -- "Verifies" --> TE
    GTV -- "Fetches Profile" --> UE

    style GP fill:none,stroke:#333,stroke-width:2px
    style OP fill:none,stroke:#333,stroke-width:2px
    style GTV fill:none,stroke:#333,stroke-width:2px
    style TC fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Google OAuth Code Architecture**
Sources: [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-122](), [tests/server/auth/providers/test_google.py:44-56]()

Sources: [fastmcp_slim/fastmcp/server/auth/providers/google.py:22-122](), [docs/integrations/google.mdx:27-119]()

---

## GitHub

The `GitHubProvider` [fastmcp_slim/fastmcp/server/auth/providers/github.py]() enables GitHub authentication using the OAuth Proxy pattern.

### Implementation Details

`GitHubProvider` extends `OAuthProxy`. The `GitHubTokenVerifier` validates incoming user tokens by querying GitHub's `/user` API endpoint [fastmcp_slim/fastmcp/server/auth/providers/github.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/github.py](), [docs/integrations/github.mdx:60-70]()

---

## AWS Cognito

The `AWSCognitoProvider` [fastmcp_slim/fastmcp/server/auth/providers/aws.py]() integrates with AWS Cognito User Pools and supports Dynamic Client Registration (DCR).

### Implementation Details

`AWSCognitoProvider` extends `RemoteAuthProvider` [fastmcp_slim/fastmcp/server/auth/auth.py:200-200](). It dynamically builds the OIDC discovery configuration based on `region` and `user_pool_id`, while `AWSCognitoJWTVerifier` validates tokens [fastmcp_slim/fastmcp/server/auth/providers/aws.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/aws.py](), [docs/integrations/aws-cognito.mdx:60-70]()

---

## Auth0

The `Auth0Provider` [fastmcp_slim/fastmcp/server/auth/providers/auth0.py]() connects FastMCP to Auth0 with DCR support.

### Implementation Details

`Auth0Provider` extends `RemoteAuthProvider` and uses the configured Auth0 domain to resolve OIDC discovery URLs. `Auth0JWTVerifier` handles token signature and claim verification [fastmcp_slim/fastmcp/server/auth/providers/auth0.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/auth0.py](), [docs/integrations/auth0.mdx:60-70]()

---

## WorkOS

FastMCP provides two integration modes in `fastmcp_slim/fastmcp/server/auth/providers/workos.py`:
1. `WorkOSProvider` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:131-163]() for WorkOS Connect applications using the OAuth Proxy pattern.
2. `AuthKitProvider` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:300-300]() for WorkOS AuthKit with DCR support.

### Implementation Details

`WorkOSProvider` validates tokens via the `/oauth2/userinfo` endpoint [fastmcp_slim/fastmcp/server/auth/providers/workos.py:65-66](), whereas `AuthKitProvider` relies on standard OIDC discovery via `authkit_domain` [fastmcp_slim/fastmcp/server/auth/providers/workos.py:300-300]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/workos.py:35-300](), [docs/integrations/workos.mdx:150-156]()

---

## Descope

The `DescopeProvider` [fastmcp_slim/fastmcp/server/auth/providers/descope.py]() provides DCR-compliant authentication.

### Scope Discovery and Verification

`DescopeProvider` lazily discovers supported scopes from the OIDC configuration URL (`config_url`) if omitted [docs/integrations/descope.mdx:90-106]() and utilizes `DescopeJWTVerifier` for verification [fastmcp_slim/fastmcp/server/auth/providers/descope.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/descope.py](), [docs/integrations/descope.mdx:26-106]()

---

## Scalekit

The `ScalekitProvider` [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py]() integrates with Scalekit using DCR.

### Implementation Details

Extends `RemoteAuthProvider` using `issuer_url` for OIDC discovery, with `ScalekitJWTVerifier` validating runtime tokens [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/scalekit.py](), [examples/auth/scalekit_oauth/server.py:10-18]()

---

## Supabase

The `SupabaseProvider` [docs/python-sdk/fastmcp-server-auth-providers-supabase.mdx]() integrates with Supabase Auth via DCR.

### Implementation Details

Extends `RemoteAuthProvider` and constructs OIDC discovery URLs from the Supabase project reference. `SupabaseJWTVerifier` validates bearer tokens.

Sources: [docs/python-sdk/fastmcp-server-auth-providers-supabase.mdx]()

---

## Clerk

The `ClerkProvider` [fastmcp_slim/fastmcp/server/auth/providers/clerk.py]() integrates Clerk authentication into FastMCP servers.

### Implementation Details

Extends `RemoteAuthProvider` using `frontend_api_url` for discovery. `ClerkJWTVerifier` verifies incoming user JWTs [fastmcp_slim/fastmcp/server/auth/providers/clerk.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/clerk.py]()

---

## Discord

The `DiscordProvider` [fastmcp_slim/fastmcp/server/auth/providers/discord.py]() integrates Discord OAuth2 via the OAuth Proxy pattern.

### Implementation Details

Extends `OAuthProxy`. `DiscordTokenVerifier` validates tokens against Discord's `/users/@me` endpoint [fastmcp_slim/fastmcp/server/auth/providers/discord.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/discord.py]()

---

## OCI (Oracle Cloud Infrastructure)

The `OCIProvider` [fastmcp_slim/fastmcp/server/auth/providers/oci.py]() integrates with OCI IAM as a DCR-compliant provider.

### Implementation Details

Extends `RemoteAuthProvider` using `oci_iam_base_url` for OIDC discovery. `OCIJWTVerifier` validates the token structure and signature [fastmcp_slim/fastmcp/server/auth/providers/oci.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/oci.py]()

---

## HuggingFace

The `HuggingFaceProvider` [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py]() integrates Hugging Face OAuth using the OAuth Proxy pattern.

### Implementation Details

Extends `OAuthProxy`. `HuggingFaceTokenVerifier` checks tokens against the `/oauth/userinfo` endpoint [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py:100-100]().

Sources: [fastmcp_slim/fastmcp/server/auth/providers/huggingface.py]()

---

# Page: Transforms

# Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/composition.mdx](docs/servers/composition.mdx)
- [docs/servers/transforms/namespace.mdx](docs/servers/transforms/namespace.mdx)
- [fastmcp_slim/fastmcp/client/mixins/resources.py](fastmcp_slim/fastmcp/client/mixins/resources.py)
- [fastmcp_slim/fastmcp/server/transforms/namespace.py](fastmcp_slim/fastmcp/server/transforms/namespace.py)
- [fastmcp_slim/fastmcp/tools/tool_transform.py](fastmcp_slim/fastmcp/tools/tool_transform.py)
- [tests/server/mount/test_resources.py](tests/server/mount/test_resources.py)
- [tests/server/providers/test_transforming_provider.py](tests/server/providers/test_transforming_provider.py)
- [tests/tools/tool_transform/test_schema_compatibility.py](tests/tools/tool_transform/test_schema_compatibility.py)
- [tests/tools/tool_transform/test_tool_transform.py](tests/tools/tool_transform/test_tool_transform.py)

</details>



The Transforms system in FastMCP allows for the dynamic modification of components (Tools, Resources, and Prompts) as they flow from providers to clients. Transforms act as a pipeline, enabling concerns like namespacing, filtering, visibility control, and protocol bridging to be implemented as reusable, composable layers.

## Overview and Mental Model

Transforms are implemented as a chain of objects that intercept `list_*` and `get_*` calls. When a client asks "what tools do you have?", the request passes through each transform in the chain [fastmcp_slim/fastmcp/server/transforms/catalog.py:12-25]().

### The Pipeline Pattern
The system uses two distinct patterns depending on the operation:
1.  **Pure Function Pattern (`list_*`)**: Receives a sequence of components and returns a new sequence. This is used for bulk operations like filtering or renaming the entire catalog [fastmcp_slim/fastmcp/server/transforms/catalog.py:141-154]().
2.  **Middleware Pattern (`get_*`)**: Uses a `call_next` functional argument to route requests. This allows transforms to map a client-visible name (e.g., `api_my_tool`) back to an internal name (e.g., `my_tool`) before passing it down the chain [fastmcp_slim/fastmcp/server/transforms/catalog.py:155-174]().

### Transformation Flow: Code to Natural Language
The following diagram illustrates how a code-defined tool is transformed into a namespaced entity visible to an LLM, bridging Code Entity Space and Natural Language Space.

**Tool Transformation Flow**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        A["@mcp.tool<br/>def process()"] -- "Registered in" --> B["FastMCPProvider"]
    end

    subgraph "TransformPipeline"
        B -- "Sequence[Tool]" --> C["Namespace('api')<br/>list_tools()"]
        C -- "Tool(name='api_process')" --> D["ToolTransform(...)<br/>list_tools()"]
    end

    subgraph "NaturalLanguageSpace"
        D -- "ListToolsResult" --> E["LLM sees:<br/>'api_process'"]
    end
```
Sources: [docs/servers/transforms/transforms.mdx:50-62](), [tests/server/test_tool_transformation.py:12-30]()

---

## Protocol Bridging

FastMCP includes specialized transforms that bridge the gap for clients that only support the Tool protocol, effectively exposing Resources and Prompts as callable tools.

### ResourcesAsTools
The `ResourcesAsTools` transform generates two synthetic tools: `list_resources` and `read_resource` [fastmcp_slim/fastmcp/server/transforms/resources_as_tools.py:46-47]().
*   **`list_resources`**: Returns a JSON array of metadata for all resources and templates, distinguishing between fixed URIs and parameterized `uri_template` fields [fastmcp_slim/fastmcp/server/transforms/resources_as_tools.py:100-136]().
*   **`read_resource`**: Accepts a `uri` and returns the content. Binary content is automatically base64-encoded to ensure transmission as a string [fastmcp_slim/fastmcp/server/transforms/resources_as_tools.py:143-160]().

### PromptsAsTools
Similarly, `PromptsAsTools` exposes prompts to tool-only clients. It provides tools to list available prompts and render them with arguments, returning the standard MCP message array [fastmcp_slim/fastmcp/server/transforms/prompts_as_tools.py:46-47]().

**Implementation Note**: These transforms must be applied to a `FastMCP` server instance rather than a raw `Provider` because they route calls through the server's full middleware chain (auth, visibility, etc.) at runtime [fastmcp_slim/fastmcp/server/transforms/resources_as_tools.py:66-72](), [fastmcp_slim/fastmcp/server/transforms/prompts_as_tools.py:61-67]().

Sources: [fastmcp_slim/fastmcp/server/transforms/resources_as_tools.py:1-187](), [fastmcp_slim/fastmcp/server/transforms/prompts_as_tools.py:1-176](), [tests/server/transforms/test_resources_as_tools.py:15-174](), [tests/server/transforms/test_prompts_as_tools.py:15-174]()

---

## Visibility and Argument Transformation

The `ToolTransform` class and `Tool.from_tool()` method allow for fine-grained control over individual tools, including renaming, hiding, and modifying parameter schemas.

### Enabled/Disabled Visibility
A tool can be hidden from the catalog by setting `enabled=False` in its configuration [tests/server/test_tool_transformation.py:142-143](). This is useful for feature flagging or environment-specific tool sets. Search results also respect these visibility transforms [tests/server/transforms/test_search.py:162-175](). Setting `enabled=True` can re-enable a tool previously disabled by a different filter [tests/server/test_tool_transformation.py:209-210]().

### Namespace
The `Namespace` transform prefixes component names to prevent conflicts when composing servers [docs/servers/transforms/transforms.mdx:28](). Tools and prompts receive an underscore-separated prefix, while resources and templates with `scheme://` URIs receive a path-segment prefix [fastmcp_slim/fastmcp/server/transforms/namespace.py:28-42](). URIs without `://`, such as `urn:example:config`, remain unchanged [docs/servers/transforms/namespace.mdx:14]().

### ArgTransform and Forwarding
The `ArgTransform` class allows modifying tool arguments without changing the underlying function [fastmcp_slim/fastmcp/tools/tool_transform.py:1-30]().
*   **`forward()`**: Handles argument mapping automatically using the `_current_tool` context variable [fastmcp_slim/fastmcp/tools/tool_transform.py:127-160]().
*   **`forward_raw()`**: Bypasses transformations to call the original function with its original parameter names [fastmcp_slim/fastmcp/tools/tool_transform.py:162-184]().

Sources: [fastmcp_slim/fastmcp/server/transforms/namespace.py:1-195](), [fastmcp_slim/fastmcp/tools/tool_transform.py:1-184](), [tests/server/providers/test_transforming_provider.py:12-84]()

---

## Tool Search and Versioning

For servers with massive toolsets, search transforms replace the full list with discovery tools.

### ToolSearch
Search transforms replace the standard tool list with meta-tools like `search_tools` and `call_tool` [docs/servers/transforms/tool-search.mdx:16-20]().
*   **`RegexSearchTransform`**: Matches tools against a regex pattern using case-insensitive search [docs/servers/transforms/tool-search.mdx:32-71]().
*   **`BM25SearchTransform`**: Ranks tools by relevance using the BM25 Okapi algorithm [docs/servers/transforms/tool-search.mdx:72-95]().
*   **`JevSearchTransform` (Experimental)**: Ranks tools using TypeSafe's Jev model [docs/servers/transforms/tool-search.mdx:98-137]().

### VersionFilter
FastMCP supports component versioning for serving multiple API versions from one codebase. The `VersionFilter` transform applies version constraints to components flowing through the pipeline. It uses `VersionKey` for semantic sorting, ensuring that "1.9" is correctly identified as older than "1.10" during component selection.

Sources: [docs/servers/transforms/tool-search.mdx:1-137](), [fastmcp_slim/fastmcp/server/transforms/search/base.py:1-100](), [fastmcp_slim/fastmcp/server/transforms/search/regex.py:1-66](), [fastmcp_slim/fastmcp/server/transforms/search/bm25.py:1-100]()

---

## CodeMode (Experimental)

`CodeMode` is an advanced transform that allows an LLM to orchestrate tools by writing and executing Python code in a sandbox [docs/servers/transforms/code-mode.mdx:17-22]().

### Discovery and Execution Flow
When `CodeMode` is enabled, the server hides original tools and exposes meta-tools for `search`, `get_schema`, and `execute` [docs/servers/transforms/code-mode.mdx:48-56]().

**CodeMode Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM(Client)"
    participant CM as "CodeMode(Transform)"
    participant SB as "SandboxProvider"
    participant T as "Tool(Base)"

    LLM->>CM: "search(query='math')"
    CM-->>LLM: "['add', 'multiply']"
    LLM->>CM: "get_schema(tools=['add'])"
    CM-->>LLM: "Markdown Schema for add(x, y)"
    LLM->>CM: "execute(code='a = await call_tool(\'add\', ...)')"
    CM->>SB: "run(code, external_functions={'call_tool': ...})"
    SB->>T: "call_tool('add', {'x': 3, 'y': 4})"
    T-->>SB: "7"
    SB-->>CM: "7"
    CM-->>LLM: "Result: 7"
```
Sources: [docs/servers/transforms/code-mode.mdx:58-110]()

### Sandbox and Discovery Tools
The system uses a `SandboxProvider` protocol to run the LLM-generated code [fastmcp_slim/fastmcp/experimental/transforms/code_mode.py:138-153]().
*   **`MontySandboxProvider`**: The production implementation backed by `pydantic-monty` with resource limits [fastmcp_slim/fastmcp/experimental/transforms/code_mode.py:175-186]().
*   **`Search`**, **`GetSchemas`**, **`GetToolCatalog`**: Discovery components.

Sources: [docs/servers/transforms/code-mode.mdx:1-146](), [tests/experimental/transforms/test_code_mode.py:127-140](), [fastmcp_slim/fastmcp/experimental/transforms/code_mode.py:1-204]()

---

## Core Implementation Classes

The logic for managing transforms resides in the `Transform` base class.

| Component | List Method (Pure) | Get Method (Middleware) |
| :--- | :--- | :--- |
| **Tools** | `list_tools(tools)` | `get_tool(name, call_next)` |
| **Resources** | `list_resources(resources)` | `get_resource(uri, call_next)` |
| **Prompts** | `list_prompts(prompts)` | `get_prompt(name, call_next)` |

Sources: [docs/servers/transforms/transforms.mdx:141-153]()

---

# Page: MCP Apps

# MCP Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/apps/architecture.mdx](docs/apps/architecture.mdx)
- [docs/apps/fastmcp-app.mdx](docs/apps/fastmcp-app.mdx)
- [fastmcp_slim/fastmcp/apps/app.py](fastmcp_slim/fastmcp/apps/app.py)
- [fastmcp_slim/fastmcp/server/providers/addressing.py](fastmcp_slim/fastmcp/server/providers/addressing.py)
- [fastmcp_slim/fastmcp/server/providers/base.py](fastmcp_slim/fastmcp/server/providers/base.py)
- [fastmcp_slim/fastmcp/server/providers/prefab_payload.py](fastmcp_slim/fastmcp/server/providers/prefab_payload.py)
- [fastmcp_slim/fastmcp/tools/base.py](fastmcp_slim/fastmcp/tools/base.py)
- [tests/apps/test_tool_names.py](tests/apps/test_tool_names.py)
- [tests/server/providers/test_addressing.py](tests/server/providers/test_addressing.py)
- [tests/server/providers/test_prefab_payload.py](tests/server/providers/test_prefab_payload.py)
- [tests/server/providers/test_prefab_roundtrip.py](tests/server/providers/test_prefab_roundtrip.py)

</details>



MCP Apps is a FastMCP extension that enables servers to provide interactive, visual user interfaces alongside traditional text-based tool outputs. By integrating with Prefab UI, FastMCP allows developers to return rich component trees (charts, tables, forms) that are rendered by supporting MCP hosts. This extension builds on the MCP Apps protocol extension.

Sources: [docs/apps/overview.mdx:13-16](), [docs/apps/prefab.mdx:19-22](), [docs/apps/overview.mdx:30-31]()

## The FastMCPApp Class

The `FastMCPApp` class (defined in [fastmcp_slim/fastmcp/apps/app.py:159-174]()) is the primary interface for building composable MCP applications. It acts as a specialized component provider that can be mounted onto a `FastMCP` server or used standalone to manage complex server-side interactions like forms and multi-step workflows. It binds entry-point tools (which the model calls) together with backend tools (which the UI calls via `CallTool`).

Sources: [docs/apps/overview.mdx:52-55](), [fastmcp_slim/fastmcp/apps/app.py:159-174](), [docs/apps/fastmcp-app.mdx:19-21]()

### Core Decorators

`FastMCPApp` provides two main decorators for registering components:

1.  **`@app.tool()`**: Registers a backend tool. By default, tools registered this way have their visibility set to `["app"]` in the tool metadata (`meta["ui"]["visibility"]`), meaning they are intended for internal use within the app's UI via `CallTool` rather than direct LLM invocation. Setting `model=True` allows the LLM to invoke the tool directly.
    Sources: [fastmcp_slim/fastmcp/apps/app.py:180-210](), [docs/apps/fastmcp-app.mdx:119-136]()
2.  **`@app.ui()`**: A specialized decorator for entry-point UIs that the model calls to open the app. It automatically configures the tool to return a `ui://` resource URI (`ui://prefab/renderer.html`) and sets the visibility to `["model"]`.
    Sources: [docs/apps/fastmcp-app.mdx:101-115]()

### Component Resolution, Hashing, and Tool Name Reservation

To ensure that backend tools can be found even when a server is namespaced or transformed, `FastMCPApp` uses an internal routing system. Backend tools are tagged with `meta["fastmcp"]["app"]`. FastMCP computes a deterministic hashed positional address (e.g., `__<hash>_<local_name>`) derived from the app name and tool name using `hash_tool` (in [fastmcp_slim/fastmcp/server/providers/addressing.py:44-50]()) to ensure stable routing during composition.

App tool names matching the reserved pattern `__<12 lowercase hex>_<name>` are strictly reserved for generated tool addresses. `@app.tool()`, `@app.ui()`, and `app.add_tool()` reject matching names with a `ValueError` at registration time [fastmcp_slim/fastmcp/apps/app.py:113-122](), [tests/apps/test_tool_names.py:18-27]().

Diagram: App Component Resolution and Hashing Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        Server["FastMCP"]
        App["FastMCPApp"]
        LocalProvider["LocalProvider"]
        Tool["Tool"]
        Addressing["fastmcp.server.providers.addressing"]
        AddressingHash["hash_tool"]
    end

    subgraph "Registration"
        App -->|"@app.ui()"| Tool
        Server -->|"add_provider(App)"| LocalProvider
        App -->|"hash_tool(app_name, tool_name)"| AddressingHash
    end

    subgraph "Execution Flow"
        Client["MCP Client"] -->|"call_tool('my_ui')"| Server
        Server -->|"list_tools()"| LocalProvider
        LocalProvider -->|"delegate"| App
        App -->|"_list_tools()"| Tool
    end
```
Sources: [fastmcp_slim/fastmcp/server/providers/addressing.py:44-50](), [fastmcp_slim/fastmcp/apps/app.py:159-174](), [tests/server/providers/test_prefab_roundtrip.py:47-69]()

## Prefab UI Integration & Serialization

FastMCP Apps leverage the `prefab-ui` library to define interfaces in pure Python. When a tool is marked with `app=True` or returns a `PrefabApp` or `Component` object, FastMCP handles the serialization into the wire-format JSON envelope [fastmcp_slim/fastmcp/tools/base.py:130-138]().

### Tool Result Serialization

The entry point for serialization is `PrefabApp.to_json()`. It walks the component tree and produces a JSON object with `view` (the component tree), `state` (initial values), and `_meta` (routing metadata). FastMCP serializes this tree into the `structuredContent` field of the `ToolResult` [docs/apps/architecture.mdx:46-52](), [fastmcp_slim/fastmcp/tools/base.py:130-140]().

### Late-Bound Tool Names and Name Rewriting

Because a UI is serialized deep inside server composition hierarchies, its tool references initially point to identity-addressed strings (`__<hash>_<local_name>`). As the payload flows outward through nested FastMCP servers or namespace transforms, `rewrite_payload_tool_names` (in [fastmcp_slim/fastmcp/server/providers/prefab_payload.py:115-161]()) dynamically rewrites these references to whatever name the outermost server lists that tool under. A name-to-identity map is maintained under `_meta.fastmcp.toolNames` to ensure round-trip safety.

Sources: [fastmcp_slim/fastmcp/server/providers/prefab_payload.py:1-22](), [docs/apps/architecture.mdx:72-80]()

## The `ui://` Resource Scheme

To facilitate the rendering of HTML-based UIs within MCP clients, FastMCP uses a custom `ui://` URI scheme. While the default renderer is `ui://prefab/renderer.html`, FastMCP synthesizes per-tool renderer resources on demand at `ui://prefab/tool/<hash>/renderer.html` to allow for tool-specific security policies [fastmcp_slim/fastmcp/server/providers/addressing.py:93-96]().

### Content Security Policy (CSP)

FastMCP configures the Content Security Policy for UI resources via the `ResourceCSP` model (in `fastmcp.apps.config`), declaring allowed external origins for script/connect connections, which are merged with default renderer CSPs during synthesis [docs/apps/low-level.mdx:166-167]().

Sources: [fastmcp_slim/fastmcp/server/providers/addressing.py:93-107](), [docs/apps/low-level.mdx:166-167]()

## Interactive Tool UIs & App Providers

Interactive apps allow for bi-directional communication between the UI and the MCP server using client-side state or server-side tool calls [docs/apps/fastmcp-app.mdx:142-150]().

### State and Reactivity

Prefab apps use a client-side state system managed via `SetState`, `Rx`, and action handlers like `CallTool`. Components bind to state keys, enabling instant reactive updates (filtering, form inputs) without requiring server round-trips for non-mutating UI state changes [docs/apps/fastmcp-app.mdx:61-75]().

### Specialized Providers

FastMCP includes several built-in providers that leverage the App extension:

| Provider | Purpose | Class Reference |
|----------|---------|-----------------|
| `Form` | Collects user input via a structured form. | `fastmcp.apps.form.Form` |
| `Choice` | Presents a list of options for user selection. | `fastmcp.apps.choice.Choice` |
| `FileUpload` | Drag-and-drop file management. | `fastmcp.apps.file_upload.FileUpload` |
| `GenerativeUI` | LLM-authored dynamic UIs. | `fastmcp.apps.generative.GenerativeUI` |

Sources: [docs/apps/overview.mdx:71-72](), [docs/apps/overview.mdx:56-62]()

Diagram: Interactive Tool Call Execution and Routing Loop
```mermaid
sequenceDiagram
    participant User as User (Browser/Client)
    participant Host as MCP Host (Renderer)
    participant Server as FastMCP Server
    participant Provider as FastMCPApp (Provider)

    User->>Host: "Interaction (SetState/CallTool)"
    Host->>Server: "tools/call(name='__<hash>_save', arguments={...})"
    Server->>Provider: "get_tool_by_hash(tool_hash)"
    Provider-->>Server: "Tool Instance"
    Server->>Server: "Execute tool function"
    Server-->>Host: "ToolResult(structuredContent=...)"
    Host->>User: "Updates UI based on result"
```
Sources: [docs/apps/quickstart.mdx:139-181](), [fastmcp_slim/fastmcp/server/providers/base.py:184-187](), [docs/apps/architecture.mdx:53-57]()

## Local Development: `fastmcp dev apps`

The FastMCP CLI provides a dedicated development server for previewing UIs locally without needing a full production MCP host [fastmcp_slim/fastmcp/cli/apps_dev.py:1-23]().

### Preview and Inspection

The `fastmcp dev apps` command starts a lightweight Starlette dev server. This server hosts a Prefab-based tool picker, proxies `/mcp` execution requests to the user's running FastMCP server, and renders app UIs in a browser environment.

Sources: [docs/apps/quickstart.mdx:86-94](), [fastmcp_slim/fastmcp/cli/apps_dev.py:1-23]()

---

# Page: Agent Skills

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev-docs/v4-notes/change-register.md](dev-docs/v4-notes/change-register.md)
- [docs/.mintlify/skills/fastmcp-server/SKILL.md](docs/.mintlify/skills/fastmcp-server/SKILL.md)
- [docs/getting-started/upgrading/from-fastmcp-3.mdx](docs/getting-started/upgrading/from-fastmcp-3.mdx)
- [docs/servers/skills.mdx](docs/servers/skills.mdx)
- [examples/skills/README.md](examples/skills/README.md)
- [examples/skills/client.py](examples/skills/client.py)
- [examples/skills/server.py](examples/skills/server.py)
- [fastmcp_slim/fastmcp/client/mixins/skills.py](fastmcp_slim/fastmcp/client/mixins/skills.py)
- [fastmcp_slim/fastmcp/server/providers/__init__.py](fastmcp_slim/fastmcp/server/providers/__init__.py)
- [fastmcp_slim/fastmcp/server/providers/skills/_common.py](fastmcp_slim/fastmcp/server/providers/skills/_common.py)
- [fastmcp_slim/fastmcp/server/providers/skills/_deprecation.py](fastmcp_slim/fastmcp/server/providers/skills/_deprecation.py)
- [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py](fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py)
- [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py](fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py)
- [fastmcp_slim/fastmcp/skills/_composition.py](fastmcp_slim/fastmcp/skills/_composition.py)
- [fastmcp_slim/fastmcp/skills/_proxy.py](fastmcp_slim/fastmcp/skills/_proxy.py)
- [fastmcp_slim/fastmcp/skills/_snapshot.py](fastmcp_slim/fastmcp/skills/_snapshot.py)
- [fastmcp_slim/fastmcp/skills/_source.py](fastmcp_slim/fastmcp/skills/_source.py)
- [fastmcp_slim/fastmcp/skills/extension.py](fastmcp_slim/fastmcp/skills/extension.py)
- [fastmcp_slim/fastmcp/skills/models.py](fastmcp_slim/fastmcp/skills/models.py)
- [fastmcp_slim/fastmcp/skills/provider.py](fastmcp_slim/fastmcp/skills/provider.py)
- [fastmcp_slim/fastmcp/skills/skill.py](fastmcp_slim/fastmcp/skills/skill.py)
- [fastmcp_slim/fastmcp/utilities/skills.py](fastmcp_slim/fastmcp/utilities/skills.py)
- [tests/server/providers/proxy/test_skills.py](tests/server/providers/proxy/test_skills.py)
- [tests/server/providers/test_skill_main_files.py](tests/server/providers/test_skill_main_files.py)
- [tests/server/providers/test_skill_supporting_reads.py](tests/server/providers/test_skill_supporting_reads.py)
- [tests/server/providers/test_skills_provider.py](tests/server/providers/test_skills_provider.py)
- [tests/server/providers/test_skills_vendor_providers.py](tests/server/providers/test_skills_vendor_providers.py)
- [tests/skills/test_deprecated_paths.py](tests/skills/test_deprecated_paths.py)
- [tests/skills/test_directory_provider.py](tests/skills/test_directory_provider.py)
- [tests/skills/test_models.py](tests/skills/test_models.py)
- [tests/skills/test_skill.py](tests/skills/test_skill.py)
- [tests/utilities/test_skills.py](tests/utilities/test_skills.py)

</details>



## Purpose and Scope
The Agent Skills subsystem enables FastMCP servers to distribute agent skills (`SKILL.md` instruction files accompanied by supporting assets) as standardized MCP resources and experimental SEP-2640 `skills` extension entries [`docs/servers/skills.mdx:1-30`](). This page details the skill authoring model, `MCPSkill` wire representations, provider abstractions (`SkillCatalogProvider` and `SkillsDirectoryProvider`), `skill://` URI resolution schemes, manifest generation, composition mounting, proxy forwarding, and migration paths from deprecated 4.1 APIs.

Sources: `docs/servers/skills.mdx:1-30`()

---

## 1. Skill Authoring Model and Wire Representations

Skills are authored as isolated value objects using `fastmcp.skills.Skill` [fastmcp_slim/fastmcp/skills/skill.py:86](). An authored skill encapsulates metadata, frontmatter, exact file contents in memory (`SKILL.md` instructions plus supporting files), and provides strict validation against size and path constraints.

```
+-------------------------------------------------------------------------------------------------+
|                                    Natural Language Space                                       |
|                  "Agent skill folder or Python definition with instructions and files"          |
+-------------------------------------------------------------------------------------------------+
                                                |
                                                v
+-------------------------------------------------------------------------------------------------+
|                                     Code Entity Space                                           |
|  - Authoring: fastmcp.skills.Skill [fastmcp_slim/fastmcp/skills/skill.py:86]                      |
|  - Wire Model: fastmcp.skills.models.MCPSkill [fastmcp_slim/fastmcp/skills/models.py:147]        |
|  - Frontmatter: fastmcp.skills.models.SkillFrontmatter [fastmcp_slim/fastmcp/skills/models.py:41] |
+-------------------------------------------------------------------------------------------------+
```

### Key Classes and Wire Models
* **`Skill`**: The core authoring class (`fastmcp_slim/fastmcp/skills/skill.py:86`) holding raw file bytes (`_files`) and validated frontmatter (`_frontmatter`). It can be instantiated via keyword arguments, loaded from a directory (`Skill.from_directory()`), or packaged assets (`Skill.from_package()`) [`docs/servers/skills.mdx:33-40`]().
* **`MCPSkill`**: The wire model (`fastmcp_slim/fastmcp/skills/models.py:147`) implementing SEP-2640 serialization structures. It validates `uri`, `frontmatter`, and `resources` lists [`fastmcp_slim/fastmcp/skills/models.py:157-175`]().
* **`SkillFrontmatter`**: Validates agent skill frontmatter fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`) via `fastmcp.skills.models.SkillFrontmatter` [fastmcp_slim/fastmcp/skills/models.py:41](). Names must consist of 1–64 lowercase alphanumeric characters and hyphens without consecutive or edge hyphens [fastmcp_slim/fastmcp/skills/models.py:45-55]().

Sources: `fastmcp_slim/fastmcp/skills/skill.py:86-170`(), `fastmcp_slim/fastmcp/skills/models.py:41-175`(), `docs/servers/skills.mdx:33-40`()

---

## 2. Skill Providers and Catalog Architecture

FastMCP exposes skills to clients via specialized providers extending the base `Provider` class [fastmcp_slim/fastmcp/skills/provider.py:81]().

```
+-------------------------------------------------------------------------------------------------+
|                                    Natural Language Space                                       |
|                   "Exposing static code skills or local directory trees"                        |
+-------------------------------------------------------------------------------------------------+
                                                |
                                                v
+-------------------------------------------------------------------------------------------------+
|                                     Code Entity Space                                           |
|  - SkillCatalogProvider [fastmcp_slim/fastmcp/skills/provider.py:81]                            |
|  - SkillsDirectoryProvider [fastmcp_slim/fastmcp/skills/provider.py:400]                        |
|  - Required Extension: fastmcp.skills.extension.SkillsExtension [fastmcp_slim/fastmcp/skills/extension.py:1]()|
+-------------------------------------------------------------------------------------------------+
```

### Provider Implementation
* **`SkillCatalogProvider`**: Manages a static or dynamically computed catalog of `Skill` instances (`fastmcp_slim/fastmcp/skills/provider.py:81`). Overriding `load_skills()` enables runtime loading (e.g., from database rows) once per request [fastmcp_slim/fastmcp/skills/provider.py:120-137](). It automatically registers `SkillsExtension` via `required_extensions()` [fastmcp_slim/fastmcp/skills/provider.py:115-118]().
* **`SkillsDirectoryProvider`**: Scans filesystem directory roots for subfolders containing valid `SKILL.md` files [fastmcp_slim/fastmcp/skills/provider.py:400](). Invalid folder structures trigger startup errors [docs/servers/skills.mdx:85]().

Sources: `fastmcp_slim/fastmcp/skills/provider.py:81-123`(), `fastmcp_slim/fastmcp/skills/provider.py:400-442`(), `docs/servers/skills.mdx:46-86`()

---

## 3. `skill://` Resources, Manifests, and Snapshots

Skills are published onto the MCP resource network using the `skill://` URI scheme [docs/servers/skills.mdx:29]().

```mermaid
sequenceDiagram
    participant Client as Client
    participant Server as FastMCP Server
    participant Provider as SkillCatalogProvider
    participant Resource as SkillFileResource

    Client->>Server: read_resource("skill://release-notes/SKILL.md")
    Server->>Provider: _get_resource("skill://release-notes/SKILL.md")
    Provider->>Resource: read()
    Resource-->>Client: ResourceResult([ResourceContent])
```

### Resource Representation and Manifests
* **`SkillFileResource`**: Exposes individual skill files (`SKILL.md`, supporting markdown or code assets) with exact byte contents and MIME type handling [fastmcp_slim/fastmcp/skills/provider.py:44-59]().
* **`SkillManifestResource`**: Generates a synthetic `_manifest` JSON document (`skill://{name}/_manifest`) containing file paths, sizes, and SHA-256 digests (`sha256:...`) for clients lacking native extension support [fastmcp_slim/fastmcp/skills/provider.py:62-79]().
* **Snapshot Parsing**: `fastmcp.skills._snapshot.parse_frontmatter` parses YAML frontmatter safely using `_FrontmatterLoader` to reject YAML aliases, recursive anchors, and non-finite numbers [fastmcp_slim/fastmcp/skills/_snapshot.py:19-83]().

Sources: `fastmcp_slim/fastmcp/skills/provider.py:44-79`(), `fastmcp_slim/fastmcp/skills/_snapshot.py:19-83`()

---

## 4. Composition and Skills Extension

When a server is mounted under a parent FastMCP instance, skills inherit namespacing rules [docs/servers/skills.mdx:91-94]().
* **Mounting**: `mcp.mount(child, namespace="team")` transforms `skill://review/` URIs into `skill://team/review/` [docs/servers/skills.mdx:93]().
* **Extension Protocol**: `SkillsExtension` (`fastmcp.skills.extension`) implements server-side handlers for `skills/list` and `skills/get`, while `SkillsClientExtension` handles client-side skill discovery [`docs/servers/skills.mdx:29`, `docs/servers/skills.mdx:133`]().

Sources: `docs/servers/skills.mdx:91-94`(), `fastmcp_slim/fastmcp/skills/extension.py:1-50`()

---

## 5. Proxy Forwarding

Gateways can proxy backend agent skills while maintaining protocol compatibility [docs/servers/skills.mdx:95-124]().
* **`ProxyProvider`**: Configured with `skills=True` and `mode="auto"` to negotiate modern protocol features with downstream servers [docs/servers/skills.mdx:100-112]().
* **`create_proxy`**: Automatically handles protocol mirroring and skill catalog aggregation [docs/servers/skills.mdx:117-121]().

Sources: `docs/servers/skills.mdx:95-124`()

---

## 6. Deprecated 4.1 Paths

Legacy 4.2 skill utilities and providers are deprecated and scheduled for removal in FastMCP 4.3 [fastmcp_slim/fastmcp/utilities/skills.py:1-31]().

### Deprecation Mapping Table
| Legacy Path (4.1) | Replacement (4.2+) |
| :--- | :--- |
| `fastmcp.utilities.skills.list_skills` [fastmcp_slim/fastmcp/utilities/skills.py:59]() | `await client.list_skills()` [docs/servers/skills.mdx:137]() |
| `fastmcp.utilities.skills.get_skill_manifest` [fastmcp_slim/fastmcp/utilities/skills.py:112]() | `await client.read_resource('skill://<name>/_manifest')` [fastmcp_slim/fastmcp/utilities/skills.py:127]() |
| `fastmcp.utilities.skills.download_skill` [fastmcp_slim/fastmcp/utilities/skills.py:163]() | `(await client.read_skill(...)).to_directory(...)` [fastmcp_slim/fastmcp/utilities/skills.py:204]() |
| `fastmcp.server.providers.skills.SkillProvider` [fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py:171]() | `SkillCatalogProvider([Skill.from_directory(...)])` [tests/skills/test_deprecated_paths.py:141]() |
| `fastmcp.server.providers.skills.SkillsDirectoryProvider` [fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:24]() | `fastmcp.skills.provider.SkillsDirectoryProvider` [tests/skills/test_deprecated_paths.py:34]() |

Sources: `fastmcp_slim/fastmcp/utilities/skills.py:1-31`(), `fastmcp_slim/fastmcp/server/providers/skills/skill_provider.py:171-176`(), `fastmcp_slim/fastmcp/server/providers/skills/directory_provider.py:24-30`(), `tests/skills/test_deprecated_paths.py:33-148`()

---

# Page: Using Clients

# Using Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/client.mdx](docs/clients/client.mdx)
- [fastmcp_slim/fastmcp/client/client.py](fastmcp_slim/fastmcp/client/client.py)
- [tests/client/client/test_client.py](tests/client/client/test_client.py)
- [tests/client/client/test_initialize.py](tests/client/client/test_initialize.py)

</details>



This page serves as a high-level guide to using the FastMCP client to interact with Model Context Protocol (MCP) servers. The `Client` class handles protocol details and connection management automatically, letting you focus on executing tools, reading resources, and managing sessions [docs/clients/client.mdx:12-14](). 

This is a parent page providing an architectural overview. For deep technical details, configuration options, and advanced features, please refer to the child pages:
- [Client Basics](#4.1) — Client class initialization, connection lifecycle, session management, and `fastmcp-slim[client]`.
- [Transports](#4.2) — Transport types (STDIO, HTTP, SSE, in-memory, MCPConfig), configuration, keep-alive, crash recovery, and transport inference.
- [Client Operations](#4.3) — Client methods for calling tools, reading resources, getting prompts, handling tasks, notifications, elicitation, and result hydration.
- [Client Authentication](#4.4) — OAuth client provider, token storage, browser-based authentication, token refresh, and bearer token auth.
- [Event Handlers](#4.5) — Callback handlers for logging, progress, roots, sampling, elicitation, and task notifications.
- [Client Groups](#4.6) — `ClientGroup` for orchestrating multiple MCP server connections behind one namespaced catalog, collision checking, and lifecycle.

## Client System Architecture

The client system uses a modular design where capability-specific mixins (`ClientToolsMixin`, `ClientResourcesMixin`, `ClientPromptsMixin`) are attached to the core `Client` class [fastmcp_slim/fastmcp/client/client.py:73-78](). It supports two protocol eras: **legacy** handshake-based negotiation and **modern** discovery-based negotiation (`negotiate_auto`) [fastmcp_slim/fastmcp/client/client.py:33]().

### Natural Language to Code Entity Mapping: Client Subsystems

```mermaid
graph TB
    subgraph "Client Interface Layer"
        Client["Client<br/>[fastmcp_slim/fastmcp/client/client.py]"]
    end
    
    subgraph "Capability Mixins"
        ClientToolsMixin["ClientToolsMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
        ClientResourcesMixin["ClientResourcesMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
        ClientPromptsMixin["ClientPromptsMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
    end
    
    subgraph "Session & Protocol Management"
        ClientSession["ClientSession<br/>[mcp/client/session.py]"]
        NegotiateAuto["negotiate_auto<br/>[mcp/client/_probe.py]"]
    end
    
    subgraph "Transport Layer"
        ClientTransport["ClientTransport<br/>[fastmcp_slim/fastmcp/client/transports/base.py]"]
        FastMCPTransport["FastMCPTransport<br/>[fastmcp_slim/fastmcp/client/transports/memory.py]"]
        StdioTransport["StdioTransport<br/>[fastmcp_slim/fastmcp/client/transports/stdio.py]"]
        HttpTransport["StreamableHttpTransport<br/>[fastmcp_slim/fastmcp/client/transports/http.py]"]
        MCPConfigTransport["MCPConfigTransport<br/>[fastmcp_slim/fastmcp/client/transports/config.py]"]
    end
    
    Client --> ClientToolsMixin
    Client --> ClientResourcesMixin
    Client --> ClientPromptsMixin
    
    Client --> ClientSession
    ClientSession --> NegotiateAuto
    
    Client --> ClientTransport
    ClientTransport --> FastMCPTransport
    ClientTransport --> StdioTransport
    ClientTransport --> HttpTransport
    ClientTransport --> MCPConfigTransport
```

**Client Architecture Overview**

The `Client` class abstracts away transport mechanics, allowing identical client code to target in-memory instances, local subprocesses, or remote HTTP servers [docs/clients/client.mdx:49-50](). For comprehensive details on setup, initialization parameters, and session contexts, see [Client Basics](#4.1).

Sources: [docs/clients/client.mdx:12-50](), [fastmcp_slim/fastmcp/client/client.py:66-111]()

## Client Instantiation and Protocol Negotiation

When you instantiate `Client`, the framework automatically infers the appropriate transport mechanism based on the provided argument (e.g., a `FastMCP` server instance, a script `Path`, a URL string, or a configuration dictionary) [docs/clients/client.mdx:20-22]().

### Natural Language to Code Entity Mapping: Protocol Negotiation

```mermaid
graph LR
    subgraph "Client Initialization"
        ConnectMode["mode:<br/>'auto' | 'legacy'"]
        AutoInit["auto_initialize:<br/>bool"]
    end
    
    subgraph "Negotiation Logic"
        Probe["server/discover probe"]
        Handshake["initialize handshake"]
    end
    
    subgraph "Protocol Era"
        Modern["Modern (2026-07-28)"]
        Legacy["Legacy (<= 2025-11-25)"]
    end
    
    ConnectMode -- "auto" --> Probe
    Probe -- "Success" --> Modern
    Probe -- "Failure" --> Handshake
    Handshake --> Legacy
    ConnectMode -- "legacy" --> Handshake
```

**Client Constructor Flow**

By default, `mode="auto"` probes the server via `server/discover` and adopts the modern protocol era if supported, falling back to the legacy initialize handshake otherwise [fastmcp_slim/fastmcp/client/client.py:132-144](). For details on transport inference rules and explicit transport configurations, see [Transports](#4.2).

Sources: [docs/clients/client.mdx:20-22](), [fastmcp_slim/fastmcp/client/client.py:132-144](), [tests/client/client/test_initialize.py:28-36]()

## Connection Lifecycle and Session Management

All client interactions must occur within an `async with` context manager block [docs/clients/client.mdx:43](). Entering the context establishes the transport connection, performs protocol negotiation, and fetches server metadata such as server capabilities and instructions [docs/clients/client.mdx:123-141]().

Exiting the context cleanly terminates subprocess pipes, closes network connections, and cleans up active sessions. For deep dives into manual initialization (`auto_initialize=False`), session timeout tuning, and connection error handling, refer to [Client Basics](#4.1).

Sources: [docs/clients/client.mdx:43](), [docs/clients/client.mdx:123-141](), [tests/client/client/test_initialize.py:46-53]()

## Transport Layer Abstraction

FastMCP provides multiple transport options to suit various deployment topologies:
- **In-Memory (`FastMCPTransport`)**: Connects directly to a `FastMCP` server instance within the same process [docs/clients/client.mdx:60-68]().
- **STDIO (`StdioTransport`, `PythonStdioTransport`)**: Launches and communicates with local subprocesses via pipes, supporting process reuse via `keep_alive=True` [docs/clients/transports.mdx:14-85]().
- **HTTP / SSE (`StreamableHttpTransport`, `SSETransport`)**: Connects to remote HTTP or Server-Sent Events endpoints with customizable SSL and authentication headers [docs/clients/transports.mdx:110-147]().
- **MCP Config (`MCPConfigTransport`)**: Orchestrates multi-server layouts from a unified configuration dictionary [docs/clients/client.mdx:107-120]().

For detailed transport settings, keep-alive policies, crash recovery, and inference mechanics, see [Transports](#4.2).

Sources: [docs/clients/client.mdx:60-120](), [docs/clients/transports.mdx:12-173]()

## Client Operations and Capabilities

Once connected, the client exposes high-level, typed methods for interacting with server components:
- **Tools**: Execute server-side functions using `call_tool()` and discover definitions via `list_tools()` [docs/clients/client.mdx:46-53]().
- **Resources**: Retrieve static or templated files and data streams via `read_resource()` [docs/clients/client.mdx:132]().
- **Prompts**: Render reusable prompt templates using `get_prompt()`.
- **Background Tasks & Notifications**: Monitor long-running operations and handle asynchronous events.

For complete coverage of tool execution, result hydration, raw MCP protocol methods, and elicitation routines, see [Client Operations](#4.3).

Sources: [docs/clients/client.mdx:41-53](), [docs/clients/client.mdx:132](), [tests/client/client/test_client.py:29-189]()

## Event Handlers and Authentication

FastMCP clients support robust event handling and authentication mechanisms:
- **Event Handlers**: Register custom callbacks for logging (`LogHandler`), progress tracking (`ProgressHandler`), roots negotiation (`RootsHandler`), model sampling (`SamplingHandler`), and user elicitation [docs/clients/client.mdx:67-88](). For callback wiring and handler patterns, see [Event Handlers](#4.5).
- **Authentication**: Secure client connections using `BearerAuth` or full `OAuth` authorization code flows with dynamic client registration and automatic token refresh [docs/clients/transports.mdx:129-135](). For setup guides, see [Client Authentication](#4.4).
- **Client Groups**: Orchestrate multiple independent server connections behind a single namespaced catalog using `ClientGroup` [docs/clients/client.mdx:137](). For details, see [Client Groups](#4.6).

Sources: [docs/clients/client.mdx:67-137](), [docs/clients/transports.mdx:129-135]()

---

# Page: Client Basics

# Client Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/client.mdx](docs/clients/client.mdx)
- [fastmcp_slim/fastmcp/client/client.py](fastmcp_slim/fastmcp/client/client.py)
- [tests/client/client/test_client.py](tests/client/client/test_client.py)
- [tests/client/client/test_initialize.py](tests/client/client/test_initialize.py)

</details>



## Purpose and Scope
This page covers the core `Client` class implementation (`fastmcp_slim/fastmcp/client/client.py`), which provides a programmatic, well-typed interface for connecting to and interacting with MCP servers [docs/clients/client.mdx:2-4](). It details client initialization, connection lifecycle management, the reentrant context manager pattern, session management, and the `fastmcp-slim[client]` lightweight distribution package.

Sources: [fastmcp_slim/fastmcp/client/client.py:1-118](), [docs/clients/client.mdx:2-4]()

## Client Class Overview

The `Client` class implements the MCP protocol for consuming server capabilities [docs/clients/client.mdx:12-15](). It delegates connection management to transport instances while providing high-level methods for MCP operations. The client supports multiple concurrent context managers through reference counting and background session management, enabling efficient session reuse in nested or parallel scenarios.

**Client Class Structure**

```mermaid
graph TB
    Client["Client[ClientTransportT]"]
    
    subgraph "Mixins"
        ClientToolsMixin["ClientToolsMixin"]
        ClientResourcesMixin["ClientResourcesMixin"]
        ClientPromptsMixin["ClientPromptsMixin"]
    end
    
    subgraph "State Management"
        ClientSessionState["_ClientSessionState"]
    end
    
    subgraph "Session"
        ClientSession["ClientSession"]
        InitializeResult["InitializeResult"]
    end
    
    subgraph "Transport"
        ClientTransport["ClientTransport"]
        infer_transport["infer_transport()"]
    end
    
    Client --> ClientToolsMixin
    Client --> ClientResourcesMixin
    Client --> ClientPromptsMixin
    
    Client --> ClientSessionState
    Client --> ClientTransport
    
    ClientSessionState --> ClientSession
    ClientSessionState --> InitializeResult
    
    ClientTransport -.->|creates| ClientSession
    infer_transport -.->|returns| ClientTransport
```

Sources: [fastmcp_slim/fastmcp/client/client.py:123-130](), [fastmcp_slim/fastmcp/client/client.py:96-111]()

## Creating Client Instances

The `Client` constructor accepts multiple input types and automatically infers the appropriate transport [docs/clients/client.mdx:16-18](). The transport inference system (via `infer_transport`) examines the input to determine whether to use STDIO, HTTP, SSE, in-memory, or multi-server transports [fastmcp_slim/fastmcp/client/client.py:110]().

**Constructor Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `transport` | Various | Server source: transport instance, FastMCP server, URL, file path, or config [fastmcp_slim/fastmcp/client/client.py:236-248]() |
| `mode` | `ConnectMode` | Negotiation mode: `"auto"`, `"legacy"`, or a specific version [fastmcp_slim/fastmcp/client/client.py:132-144]() |
| `roots` | `RootsList \| RootsHandler` | Filesystem roots for the server [fastmcp_slim/fastmcp/client/client.py:80-84]() |
| `sampling_handler` | `SamplingHandler` | Handler for server sampling requests [fastmcp_slim/fastmcp/client/client.py:85-88]() |
| `elicitation_handler` | `ElicitationHandler` | Handler for user input requests [fastmcp_slim/fastmcp/client/client.py:62-65]() |
| `log_handler` | `LogHandler` | Handler for server log messages [fastmcp_slim/fastmcp/client/client.py:67-71]() |
| `progress_handler` | `ProgressHandler` | Handler for progress notifications [fastmcp_slim/fastmcp/client/client.py:79-79]() |
| `timeout` | `timedelta \| float \| int` | Request timeout [fastmcp_slim/fastmcp/client/client.py:92-92]() |
| `auto_initialize` | `bool` | Whether to automatically perform initialization handshake (default: `True`) [tests/client/client/test_initialize.py:28-29]() |

**Protocol Negotiation Modes**
FastMCP supports both handshake-era and modern protocol eras [tests/client/client/test_initialize.py:136-136]():
- `"auto"` (default): Probes `server/discover` and adopts the modern era if supported, falling back to the initialize handshake otherwise [fastmcp_slim/fastmcp/client/client.py:135-137]().
- `"legacy"`: Forces the classic initialize handshake [fastmcp_slim/fastmcp/client/client.py:138-139]().
- `str` (e.g., `"2026-07-28"`): Adopts a specific modern version directly without probing [fastmcp_slim/fastmcp/client/client.py:140-141]().

Sources: [fastmcp_slim/fastmcp/client/client.py:123-144](), [docs/clients/client.mdx:16-18](), [tests/client/client/test_initialize.py:28-36]()

## Connection Lifecycle

The client uses async context managers for connection lifecycle management [docs/clients/client.mdx:140-143](). When entering the context, it establishes a connection and performs protocol negotiation.

**Connection Flow Diagram**

```mermaid
graph TB
    Start[""async with client:""]
    Enter["""__aenter__"""]
    Connect["""_connect()"""]
    CheckTask{"""session_task exists?"""}
    CreateTask["Create session_task"]
    SessionRunner["""_session_runner()"""]
    ContextManager["""_context_manager()"""]
    TransportConnect["""transport.connect_session()"""]
    SetSession["Set session state"]
    Initialize{"""auto_initialize?"""}
    DoInitialize["""initialize()"""]
    Ready["""ready_event.set()"""]
    IncrementCounter["nesting_counter += 1"]
    UseClient["Client operations"]
    Exit["""__aexit__"""]
    Disconnect["""_disconnect()"""]
    DecrementCounter["nesting_counter -= 1"]
    CheckCounter{"""nesting_counter == 0?"""}
    StopEvent["""stop_event.set()"""]
    WaitTask["await session_task"]
    CleanupState["Reset session state"]
    Done["End"]
    
    Start --> Enter
    Enter --> Connect
    Connect --> CheckTask
    CheckTask -->|No| CreateTask
    CheckTask -->|Yes| IncrementCounter
    CreateTask --> SessionRunner
    SessionRunner --> ContextManager
    ContextManager --> TransportConnect
    TransportConnect --> SetSession
    SetSession --> Initialize
    Initialize -->|Yes| DoInitialize
    Initialize -->|No| Ready
    DoInitialize --> Ready
    Ready --> IncrementCounter
    IncrementCounter --> UseClient
    UseClient --> Exit
    Exit --> Disconnect
    Disconnect --> DecrementCounter
    DecrementCounter --> CheckCounter
    CheckCounter -->|Yes| StopEvent
    CheckCounter -->|No| Done
    StopEvent --> WaitTask
    WaitTask --> CleanupState
    CleanupState --> Done
```

Sources: [fastmcp_slim/fastmcp/client/client.py:465-694]()

## Reentrant Context Managers

The client supports multiple concurrent `async with client:` blocks through reference counting and background session management. This prevents race conditions where tasks wait on events that get replaced by other tasks.

**Reentrant Pattern Architecture**

```mermaid
graph TB
    subgraph "First Context Entry"
        E1["Task A: async with client"]
        C1["_connect()"]
        L1["Acquire lock"]
        Check1["session_task exists?"]
        Create1["Create session_task"]
        Wait1["await ready_event.wait()"]
        Inc1["nesting_counter = 1"]
        Rel1["Release lock"]
    end
    
    subgraph "Second Context Entry"
        E2["Task B: async with client"]
        C2["_connect()"]
        L2["Acquire lock"]
        Check2["session_task exists?"]
        Inc2["nesting_counter = 2"]
        Rel2["Release lock"]
    end
    
    subgraph "Background Session Task"
        Runner["_session_runner()"]
        Connect["Connect transport"]
        Signal["ready_event.set()"]
        WaitStop["await stop_event.wait()"]
    end
    
    E1 --> C1 --> L1 --> Check1
    Check1 -->|No| Create1
    Create1 --> Wait1
    Create1 -.->|spawns| Runner
    Runner --> Connect --> Signal
    Signal -.->|unblocks| Wait1
    Wait1 --> Inc1 --> Rel1
    
    E2 --> C2 --> L2 --> Check2
    Check2 -->|Yes| Inc2
    Inc2 --> Rel2
```

**Key Session State Elements**

| Component | Purpose | Location |
|-----------|---------|----------|
| `nesting_counter` | Tracks active context manager entries | [fastmcp_slim/fastmcp/client/client.py:105]() |
| `lock` | Protects all session state changes | [fastmcp_slim/fastmcp/client/client.py:106]() |
| `session_task` | Background task managing session lifecycle | [fastmcp_slim/fastmcp/client/client.py:107]() |
| `ready_event` | Signals when session is ready for use | [fastmcp_slim/fastmcp/client/client.py:108]() |
| `stop_event` | Signals when session should terminate | [fastmcp_slim/fastmcp/client/client.py:109]() |

Sources: [fastmcp_slim/fastmcp/client/client.py:96-111](), [fastmcp_slim/fastmcp/client/client.py:543-669]()

## Session Management and Monitoring

The `_ClientSessionState` dataclass holds all connection-specific state [fastmcp_slim/fastmcp/client/client.py:96-111](). The `session` property provides access to the active `ClientSession` [fastmcp_slim/fastmcp/client/client.py:370-378]().

**Session Monitoring**
The `_await_with_session_monitoring()` method wraps session operations to detect background task failures [fastmcp_slim/fastmcp/client/client.py:696-759](). It monitors both the operation and the `session_task`, ensuring that if the session task fails (e.g., due to an HTTP error), pending operations receive the exception immediately rather than hanging.

**Error Propagation**
- If the session task completes unexpectedly without error, it raises `RuntimeError` [fastmcp_slim/fastmcp/client/client.py:734-738]().
- If the session task fails with an exception, that exception is propagated to the caller [fastmcp_slim/fastmcp/client/client.py:731-732]().

Sources: [fastmcp_slim/fastmcp/client/client.py:696-759]()

## Basic Operations

The client provides high-level methods for MCP operations, which are covered in depth in Section 4.3 (Client Operations).

**Core Methods Summary**

| Method | Purpose | Returns |
|--------|---------|---------|
| `ping()` | Test server connectivity (Legacy only) | `bool` [fastmcp_slim/fastmcp/client/client.py:783-790]() |
| `list_tools()` | Discover available tools | `list[Tool]` [tests/client/client/test_client.py:29-39]() |
| `call_tool()` | Execute a tool | `CallToolResult` [tests/client/client/test_client.py:54-66]() |
| `read_resource()` | Read resource content | `list[ContentBlock]` [tests/client/client/test_client.py:130-140]() |
| `get_prompt()` | Get rendered prompt | `GetPromptResult` [tests/client/client/test_client.py:180-189]() |

**Session Isolation**
The `new()` method creates a fresh client instance with the same configuration but independent session state, allowing for parallel connections to the same server source [fastmcp_slim/fastmcp/client/client.py:415-441]().

Sources: [fastmcp_slim/fastmcp/client/client.py:415-441](), [tests/client/client/test_client.py:29-189]()

## Client-Only Package (`fastmcp-slim[client]`)

For lightweight deployments, FastMCP provides a modular package structure. The `fastmcp-slim` package contains core client and protocol logic without heavy server-side dependencies (such as `uvicorn` or `starlette`).

- **Base package**: `fastmcp-slim`
- **Extra for full client**: `fastmcp-slim[client]` (includes optional client utilities and extensions)

This enables building MCP clients in resource-constrained environments or minimal container images.

Sources: [fastmcp_slim/fastmcp/client/client.py:1-118]()

---

# Page: Transports

# Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/transports.mdx](docs/clients/transports.mdx)
- [fastmcp_slim/fastmcp/client/transports/config.py](fastmcp_slim/fastmcp/client/transports/config.py)
- [fastmcp_slim/fastmcp/client/transports/stdio.py](fastmcp_slim/fastmcp/client/transports/stdio.py)
- [fastmcp_slim/fastmcp/mcp_config.py](fastmcp_slim/fastmcp/mcp_config.py)
- [tests/client/client/test_session.py](tests/client/client/test_session.py)
- [tests/client/test_stdio.py](tests/client/test_stdio.py)
- [tests/client/test_stdio_session_kwargs.py](tests/client/test_stdio_session_kwargs.py)
- [tests/client/transports/test_config_tag_filters.py](tests/client/transports/test_config_tag_filters.py)
- [tests/client/transports/test_oauth_transport_reuse.py](tests/client/transports/test_oauth_transport_reuse.py)

</details>



## Purpose and Scope

This page explains the transport layer in FastMCP (`fastmcp.client.transports`), detailing how clients connect to, authenticate with, and communicate across different types of Model Context Protocol (MCP) servers. Transports decouple high-level protocol operations from underlying transport channels, allowing the same `Client` implementation to communicate with local subprocesses, remote web services, in-process servers, and multi-server orchestrations.

---

## Transport Inference and Selection

When initializing a `Client` [fastmcp_slim/fastmcp/client/client.py:100-120](), developers can pass various input types. The client automatically infers and instantiates the correct transport implementation via its selection logic.

Title: Transport Selection and Inference Flow
```mermaid
graph TD
    Input["Client(source)<br/>(fastmcp.client.Client)"] --> CheckInstance{"Inspect Source Type"}
    
    CheckInstance -->|"FastMCP instance"| MemoryT["FastMCPTransport<br/>(fastmcp.client.transports.memory)"]
    CheckInstance -->|"Path / .py file"| StdioT["PythonStdioTransport<br/>(fastmcp.client.transports.stdio)"]
    CheckInstance -->|"http(s):// URL"| HttpT["StreamableHttpTransport<br/>(fastmcp.client.transports.http)"]
    CheckInstance -->|"MCPConfig / dict"| ConfigT["MCPConfigTransport<br/>(fastmcp.client.transports.config)"]
    
    MemoryT --> Connect["ClientSession Ready"]
    StdioT --> Connect
    HttpT --> Connect
    ConfigT --> Connect
```
Sources: [fastmcp_slim/fastmcp/client/client.py:100-120](), [docs/clients/transports.mdx:12-45]()

---

## STDIO Transports

`StdioTransport` [fastmcp_slim/fastmcp/client/transports/stdio.py:25-29]() communicates with MCP servers running as subprocesses through standard input/output pipes. Specialized subclasses like `PythonStdioTransport` configure command arguments for specific interpreters.

### Subprocess Environment and Security
STDIO servers inherit a limited, platform-specific allowlist of environment variables to prevent accidental credential leaks. Additional variables must be explicitly provided via the `env` argument [docs/clients/transports.mdx:18-34]().
- **POSIX allowlist**: `HOME`, `LOGNAME`, `PATH`, `SHELL`, `TERM`, `USER` [docs/clients/transports.mdx:21]().
- **Windows allowlist**: `APPDATA`, `HOMEDRIVE`, `HOMEPATH`, `LOCALAPPDATA`, `PATH`, `PATHEXT`, `PROCESSOR_ARCHITECTURE`, `SYSTEMDRIVE`, `SYSTEMROOT`, `TEMP`, `USERNAME`, `USERPROFILE` [docs/clients/transports.mdx:21]().

```python
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

transport = StdioTransport(
    command="python",
    args=["my_server.py"],
    env={"API_KEY": "secret"},
    cwd="/path/to/server",
    keep_alive=True,
)
client = Client(transport)
```
Sources: [fastmcp_slim/fastmcp/client/transports/stdio.py:33-68](), [docs/clients/transports.mdx:14-35]()

### Session Persistence and Keep-Alive
By default, `StdioTransport` sets `keep_alive=True`, keeping the subprocess active after a client context exits so subsequent connections reuse the same process [fastmcp_slim/fastmcp/client/transports/stdio.py:50-53](), [docs/clients/transports.mdx:82-98](). 

When connecting:
- A kept-alive session is reused if `TransportOptions` and session read timeouts match [fastmcp_slim/fastmcp/client/transports/stdio.py:118-121]().
- If options differ and another client is active, `connect()` raises a `RuntimeError` [fastmcp_slim/fastmcp/client/transports/stdio.py:123-129]().
- If options differ while idle, the transport automatically tears down the stale subprocess and starts a fresh one [fastmcp_slim/fastmcp/client/transports/stdio.py:130-131]().

Sources: [fastmcp_slim/fastmcp/client/transports/stdio.py:99-152](), [tests/client/test_stdio_session_kwargs.py:38-56]()

---

## HTTP and SSE Transports

Remote HTTP and SSE transports connect to MCP servers hosted as web services [docs/clients/transports.mdx:113-118]().

### Streamable HTTP Transport
`StreamableHttpTransport` uses stateless HTTP exchanges suited for production deployments.
- **Payload Limits**: Incoming Server-Sent Events (SSE) have a default 1 MiB limit. Adjust this via `max_sse_event_size` [docs/clients/transports.mdx:119-132]().
- **Authentication**: Integrates with `BearerAuth` or custom header dictionaries [docs/clients/transports.mdx:140-160]().
- **SSL Verification**: Managed through HTTPX2 using the `verify` parameter [docs/clients/transports.mdx:162-165]().

Sources: [docs/clients/transports.mdx:113-165]()

---

## In-Memory and MCPConfig Transports

### In-Memory Transport
`FastMCPTransport` connects directly to a `FastMCP` server instance within the same Python process without network overhead [tests/client/transports/test_config_tag_filters.py:41-43]().

### MCPConfig Transport
`MCPConfigTransport` (`fastmcp.client.transports.config.MCPConfigTransport`) handles single and multi-server configurations defined via `MCPConfig` objects or dictionaries [fastmcp_slim/fastmcp/client/transports/config.py:35-80]().
- **Single Server**: Delegates directly to the underlying transport [fastmcp_slim/fastmcp/client/transports/config.py:137-145]().
- **Multi-Server**: Mounts all configured servers onto a composite FastMCP router, applying prefix namespacing (`{server_name}_{tool_name}`) and tag filtering [fastmcp_slim/fastmcp/client/transports/config.py:147-167](), [tests/client/transports/test_config_tag_filters.py:73-82]().

Title: MCPConfig Multi-Server Routing Architecture
```mermaid
graph TB
    Config["MCPConfigTransport<br/>(fastmcp.client.transports.config)"] -->|"Multiple Servers"| Router["Composite FastMCP Instance"]
    Router --> ServerA["Server A<br/>(e.g., weather)"]
    Router --> ServerB["Server B<br/>(e.g., calendar)"]
    
    Client["Client(config)"] -->|"calls tool 'weather_get_forecast'"| Config
    Config -->|"routes to"| ServerA
```
Sources: [fastmcp_slim/fastmcp/client/transports/config.py:35-98](), [tests/client/transports/test_config_tag_filters.py:67-82]()

---

## Crash Recovery and Lifecycle Management

Clients monitor active sessions and handle unexpected disconnections or subprocess crashes gracefully.

Title: Transport Lifecycle and Crash Recovery
```mermaid
sequenceDiagram
    participant Client as "Client<br/>(fastmcp.client.Client)"
    participant Transport as "StdioTransport / StreamableHttpTransport"
    participant Server as "MCP Subprocess / Service"

    Client->>Transport: connect_session()
    Transport->>Server: Initialize / Handshake
    Note over Transport, Server: Active Session Running
    Server--xTransport: Subprocess Exit / Connection Dropped
    Client->>Transport: call_tool() / request
    Transport--xClient: Raises MCPError (CONNECTION_CLOSED)
    Note over Client, Transport: Automatic Teardown & Reconnect
    Client->>Transport: Re-establish connection
    Transport->>Server: Spawn new subprocess / reconnect
    Server-->>Transport: New Session Ready
```
Sources: [tests/client/client/test_session.py:77-118](), [tests/client/test_stdio.py:84-135]()

When a subprocess crashes, calls made during teardown raise connection errors (such as `MCPError` with `CONNECTION_CLOSED` or `RuntimeError`). Subsequent operations trigger transparent reconnection and spawn a new subprocess (`_recover_new_pid`) [tests/client/client/test_session.py:95-115](), [tests/client/test_stdio.py:91-114]().

Sources: [tests/client/client/test_session.py:77-138](), [tests/client/test_stdio.py:84-135]()

---

# Page: Client Operations

# Client Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/composition.mdx](docs/servers/composition.mdx)
- [docs/servers/transforms/namespace.mdx](docs/servers/transforms/namespace.mdx)
- [fastmcp_slim/fastmcp/client/mixins/resources.py](fastmcp_slim/fastmcp/client/mixins/resources.py)
- [fastmcp_slim/fastmcp/client/mixins/tools.py](fastmcp_slim/fastmcp/client/mixins/tools.py)
- [fastmcp_slim/fastmcp/server/transforms/namespace.py](fastmcp_slim/fastmcp/server/transforms/namespace.py)
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py](fastmcp_slim/fastmcp/utilities/json_schema_type.py)
- [tests/client/test_result_hydration.py](tests/client/test_result_hydration.py)
- [tests/server/mount/test_resources.py](tests/server/mount/test_resources.py)
- [tests/server/providers/test_transforming_provider.py](tests/server/providers/test_transforming_provider.py)
- [tests/utilities/json_schema_type/test_advanced.py](tests/utilities/json_schema_type/test_advanced.py)
- [tests/utilities/json_schema_type/test_json_schema_type.py](tests/utilities/json_schema_type/test_json_schema_type.py)

</details>



This page details the operations available through the `Client` class (`[fastmcp_slim/fastmcp/client/client.py]`) for interacting with MCP servers once a connection is established. The client provides a high-level, type-safe Pythonic interface for executing tools, reading resources, rendering prompts, managing background tasks, and handling elicitation rounds.

Sources: `[fastmcp_slim/fastmcp/client/client.py]()`

## Operation Architecture

The `Client` class delegates protocol operations to specialized mixin classes located in `fastmcp.client.mixins`. This separation isolates core connection and session management from capability-specific protocol methods.

**Client Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Call a tool named search'"]
        DataRequest["'Read system logs'"]
        PromptRequest["'Get the code review template'"]
        TaskMgmt["'Check status of background task'"]
        Elicit["'Provide user info requested by server'"]
    end

    subgraph "Code Entity Space (fastmcp.client)"
        Client["Client Class<br/>[fastmcp_slim/fastmcp/client/client.py]"]
        
        subgraph "Mixins"
            ToolsMixin["ClientToolsMixin<br/>[fastmcp_slim/fastmcp/client/mixins/tools.py:28]"]
            ResourcesMixin["ClientResourcesMixin<br/>[fastmcp_slim/fastmcp/client/mixins/resources.py:24]"]
            PromptsMixin["ClientPromptsMixin<br/>[fastmcp_slim/fastmcp/client/mixins/prompts.py]"]
        end

        Session["mcp.ClientSession<br/>(Low-level Protocol)"]
        TasksExtension["TasksClientExtension<br/>[fastmcp_tasks/fastmcp_tasks/client.py:32]"]
    end

    UserIntent --> ToolsMixin
    DataRequest --> ResourcesMixin
    PromptRequest --> PromptsMixin
    Elicit --> Client
    TaskMgmt --> TasksExtension

    ToolsMixin --> Client
    ResourcesMixin --> Client
    PromptsMixin --> Client
    TasksExtension --> Client
    
    Client --> Session
```

Sources: `[fastmcp_slim/fastmcp/client/client.py]()`, `[fastmcp_slim/fastmcp/client/mixins/tools.py:28-35]`, `[fastmcp_slim/fastmcp/client/mixins/resources.py:24-30]`, `[fastmcp_tasks/fastmcp_tasks/client.py:32-35]`

## Tool Operations

Tools are executable routines exposed by MCP servers. The client's `call_tool()` method executes a tool by name with arguments, automatically hydrating the returned payload into Python objects.

### Listing and Calling Tools

The `ClientToolsMixin` class (`[fastmcp_slim/fastmcp/client/mixins/tools.py:28]`) provides methods for discovering and invoking tools:

*   `list_tools()` (`[fastmcp_slim/fastmcp/client/mixins/tools.py:89]`): Automatically paginates through server-side tool lists, returning a full `list[mcp_types.Tool]`.
*   `list_tools_mcp()` (`[fastmcp_slim/fastmcp/client/mixins/tools.py:33]`): Sends a raw `tools/list` request and returns an `mcp_types.ListToolsResult`.
*   `call_tool()`: Executes a tool and returns a `CallToolResult` wrapping the typed response data.
*   `call_tool_mcp()` (`[fastmcp_slim/fastmcp/client/mixins/tools.py:145]`): Executes a tool and returns the raw `mcp_types.CallToolResult` without parsing or validation exceptions.

### Result Hydration

When calling a tool, FastMCP inspects the server's output schema and reconstructs native Python types (such as `datetime`, `date`, `time`, `timedelta`, `UUID`, and Pydantic models) from raw JSON payloads (`[tests/client/test_result_hydration.py:56-112]()`).

**Tool Call and Hydration Data Flow**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Mixin as "ClientToolsMixin<br/>[fastmcp_slim/fastmcp/client/mixins/tools.py]"
    participant Session as "mcp.ClientSession"
    participant SchemaType as "json_schema_to_type<br/>[fastmcp_slim/fastmcp/utilities/json_schema_type.py]"
    participant Server as "MCP Server"

    App->>Mixin: call_tool("read_reading", arguments)
    Mixin->>Session: call_tool(name, arguments)
    Session->>Server: tools/call
    Server-->>Session: CallToolResult (JSON content)
    Session-->>Mixin: mcp_types.CallToolResult
    Mixin->>SchemaType: Rebuild Python types from output schema
    SchemaType-->>Mixin: Hydrated data objects (datetime, UUID, etc.)
    Mixin-->>App: CallToolResult (.data, .structured_content)
```

Sources: `[fastmcp_slim/fastmcp/client/mixins/tools.py:28-145]`, `[tests/client/test_result_hydration.py:56-112]`, `[fastmcp_slim/fastmcp/utilities/json_schema_type.py:1-50]`

## Resource Operations

Resources represent static or dynamic data sources identified by URIs (`[fastmcp_slim/fastmcp/client/mixins/resources.py:24]()`).

### Resource Methods

*   `list_resources()` (`[fastmcp_slim/fastmcp/client/mixins/resources.py:73]`): Retrieves all available resources across pages.
*   `list_resources_mcp()` (`[fastmcp_slim/fastmcp/client/mixins/resources.py:29]`): Sends a raw `resources/list` request.
*   `read_resource(uri)`: Reads and returns resource content (`TextResourceContents` or `BlobResourceContents`).
*   `list_resource_templates()` (`[fastmcp_slim/fastmcp/client/mixins/resources.py:167]`): Retrieves all parametric resource templates.

Sources: `[fastmcp_slim/fastmcp/client/mixins/resources.py:24-184]`

## Prompt Operations

Prompts are message templates exposed by servers to structure LLM interactions (`[fastmcp_slim/fastmcp/client/mixins/prompts.py]`).

### Prompt Methods

*   `list_prompts()`: Discovers available prompt definitions.
*   `get_prompt(name, arguments)`: Renders and retrieves message sequences from a prompt template.

Sources: `[fastmcp_slim/fastmcp/client/mixins/prompts.py]`

## Background Tasks

FastMCP integrates with background task extensions (`[fastmcp_tasks/fastmcp_tasks/client.py:32]`), allowing long-running tool executions to run asynchronously without blocking the client session.

*   **Transparent Execution**: When `fastmcp-tasks` is active, `client.call_tool()` automatically polls background execution handles until completion (`[fastmcp_tasks/fastmcp_tasks/client.py:14-21]()`).
*   **Context Snapshot**: Client access tokens and HTTP headers are snapshotted and forwarded to worker execution contexts (`[fastmcp_tasks/fastmcp_tasks/context.py:160-172]()`).

Sources: `[fastmcp_tasks/fastmcp_tasks/client.py:14-35]`, `[fastmcp_tasks/fastmcp_tasks/context.py:160-172]`

## User Elicitation and Input-Required Rounds

Elicitation enables servers to request structured user inputs dynamically during tool execution.

*   **Elicitation Handler**: Clients register a callback that receives prompt text and generated response schemas (`[tests/client/test_elicitation.py:62-63]()`).
*   **Schema Conversion**: Response schemas use strict validation formatting and handle enums and literals (`[fastmcp_slim/fastmcp/server/elicitation.py:38-42]()`).

Sources: `[tests/client/test_elicitation.py:62-63]`, `[fastmcp_slim/fastmcp/server/elicitation.py:38-42]`

## Notifications, Logging, and Error Handling

*   **Logging**: Server log messages are routed through custom log handlers or the standard Python `logging` facility.
*   **Progress Tracking**: Execution loops accept progress handlers to receive real-time updates.
*   **Error Handling**: By default, `call_tool()` raises `ToolError` on failure unless `raise_on_error=False` is set (`[fastmcp_slim/fastmcp/client/mixins/tools.py]` ).

Sources: `[fastmcp_slim/fastmcp/client/mixins/tools.py]`

---

# Page: Client Authentication

# Client Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/mcp_config.py](fastmcp_slim/fastmcp/mcp_config.py)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py)
- [tests/client/transports/test_oauth_transport_reuse.py](tests/client/transports/test_oauth_transport_reuse.py)
- [tests/server/auth/test_oauth_consent_page.py](tests/server/auth/test_oauth_consent_page.py)

</details>



This page covers how FastMCP clients authenticate with MCP servers that require authentication, detailing OAuth client providers, token storage, browser-based authentication flows, token refresh mechanisms, and bearer token authentication.

For server-side authentication configuration, see [Authentication and Authorization](#3.10). For client transport details, see [Transports](#4.2).

## Overview

FastMCP clients support multiple authentication strategies when communicating with protected MCP servers:

1. **OAuth Authentication** (`OAuth`) — Browser-based OAuth 2.1 authorization code flows with automatic Dynamic Client Registration (DCR), token refresh, and persistent storage [fastmcp_slim/fastmcp/client/auth/oauth.py:202-235]().
2. **Bearer Token Authentication** (`BearerAuth`) — Simple token authentication for pre-issued or service-account credentials [docs/clients/auth/bearer.mdx:17-25]().
3. **Transport-Level Reuse** — Mechanisms ensuring token stores and `OAuth` instances persist across transport rebuilds in multi-server configurations [tests/client/transports/test_oauth_transport_reuse.py:1-9]().

Authentication is configured via the `auth` parameter on `Client` initialization [fastmcp_slim/fastmcp/client/client.py:87-103]() and integrates directly with HTTP-based transports (`StreamableHttpTransport` and `SSETransport`) [fastmcp_slim/fastmcp/client/transports/http.py:31-41]().

```mermaid
graph TB
    subgraph "Client Initialization [fastmcp.client]"
        Client["Client(transport, auth)"] -->|"auth='oauth'"| OAuthAuto["OAuth()<br/>Auto-configured"]
        Client -->|"auth=OAuth(...)"| OAuthExplicit["OAuth()<br/>Explicit config"]
        Client -->|"auth=BearerAuth(...)"| StaticToken["BearerAuth(token)"]
    end

    subgraph "Transport Layer [fastmcp.client.transports.http]"
        OAuthAuto --> SetAuth["StreamableHttpTransport._set_auth()"]
        OAuthExplicit --> SetAuth
        StaticToken --> SetAuth
        SetAuth --> HTTPTransport["StreamableHttpTransport<br/>or SSETransport"]
    end

    subgraph "Configuration Management [fastmcp.mcp_config]"
        MCPCfg["MCPConfig"] -->|"auth='oauth'"| SharedOAuth["Shared OAuth Instance<br/>test_oauth_transport_reuse.py"]
        SharedOAuth --> HTTPTransport
    end
```

**Sources:**
- [fastmcp_slim/fastmcp/client/auth/oauth.py:58-87]()
- [fastmcp_slim/fastmcp/client/transports/http.py:102-129]()
- [tests/client/transports/test_oauth_transport_reuse.py:1-9]()

---

## OAuth Client Provider & Lifecycle

The `OAuth` class manages the full lifecycle of OAuth 2.1 authentication for FastMCP clients, handling discovery, DCR, browser redirection, callback capture, and token exchange.

### Basic and Explicit Setup

Clients can trigger automatic OAuth negotiation by passing the string `"oauth"` to the `auth` parameter [docs/clients/auth/oauth.mdx:25-33](), or supply an explicit `OAuth` instance [fastmcp_slim/fastmcp/client/auth/oauth.py:202]() with custom scopes:

```python
from fastmcp import Client
from fastmcp.client.auth import OAuth

oauth = OAuth(scopes=["user", "read"])

async with Client("https://your-server.fastmcp.app/mcp", auth=oauth) as client:
    await client.list_tools()
```

When multi-server configurations (`MCPConfig`) or `ClientGroup` instances rebuild backend transports per request, `OAuth` instances and their underlying token stores are shared rather than re-instantiated, preventing redundant browser authorization loops [tests/client/transports/test_oauth_transport_reuse.py:46-68]().

```mermaid
sequenceDiagram
    participant C as "Client [fastmcp.client.Client]"
    participant O as "OAuth [fastmcp.client.auth.oauth.OAuth]"
    participant T as "StreamableHttpTransport [fastmcp.client.transports.http]"
    participant S as "FastMCP Server"
    participant B as "Browser"

    Note over C,S: "Phase 1: Discovery & Registration"
    C->>T: "to_transport()"
    T->>S: "GET /.well-known/oauth-authorization-server"
    S-->>T: "OAuth Metadata"
    O->>S: "POST /register (DCR)"
    S-->>O: "OAuthClientInformationFull"

    Note over C,S: "Phase 2: Authorization & Token Exchange"
    C->>O: "async_auth_flow()"
    O->>B: "redirect_handler()"
    B->>S: "User authorization"
    S->>O: "Callback with auth code"
    O->>S: "POST /token (Code + PKCE)"
    S-->>O: "OAuthToken (Access + Refresh)"

    Note over C,S: "Phase 3: Authenticated Request Execution"
    C->>T: "call_tool()"
    T->>O: "async_auth_flow() yields request"
    O->>T: "Attach Authorization: Bearer {token}"
    T->>S: "Authenticated HTTP Request"
```

**Sources:**
- [fastmcp_slim/fastmcp/client/auth/oauth.py:202-235]()
- [tests/client/transports/test_oauth_transport_reuse.py:46-68]()
- [docs/clients/auth/oauth.mdx:25-48]()

---

## Token Storage and Persistence

Token management relies on `TokenStorageAdapter` [fastmcp_slim/fastmcp/client/auth/oauth.py:88](), which wraps key-value storage backends via `PydanticAdapter` to serialize `OAuthToken` and `OAuthClientInformationFull` entities.

| Method / Attribute | Role / Target Entity |
| :--- | :--- |
| `get_tokens()` | Retrieves access and refresh tokens (`OAuthToken`) [fastmcp_slim/fastmcp/client/auth/oauth.py:144]() |
| `set_tokens()` | Persists tokens with absolute expiration timestamps [fastmcp_slim/fastmcp/client/auth/oauth.py:148]() |
| `get_client_info()` | Retrieves DCR registration metadata (`OAuthClientInformationFull`) [fastmcp_slim/fastmcp/client/auth/oauth.py:178]() |
| `set_client_info()` | Persists client metadata and secrets [fastmcp_slim/fastmcp/client/auth/oauth.py:184]() |

By default, `OAuth` utilizes an in-memory store (`MemoryStore`) [fastmcp_slim/fastmcp/client/auth/oauth.py:13](). Production environments can inject encrypted disk stores using `FernetEncryptionWrapper` [docs/clients/auth/oauth.mdx:111-123]().

**Sources:**
- [fastmcp_slim/fastmcp/client/auth/oauth.py:88-200]()
- [docs/clients/auth/oauth.mdx:101-136]()

---

## Browser-Based Authentication and Transport Reuse

The OAuth client provider executes browser redirects via `redirect_handler` and captures incoming redirection payloads using `create_oauth_callback_server` [fastmcp_slim/fastmcp/client/oauth_callback.py:28](). 

When operating within a multi-server `MCPConfig` or `ClientGroup` structure, transport reconstruction occurs frequently. As validated in `test_oauth_transport_reuse.py`, `auth="oauth"` configurations preserve the instantiated `OAuth` object and its token store across transport rebuilds, ensuring users are prompted for browser authorization exactly once per configured server session [tests/client/transports/test_oauth_transport_reuse.py:143-176]().

```mermaid
graph TB
    subgraph "MCPConfig Layer [fastmcp.mcp_config]"
        Config["MCPConfig.from_dict()"] --> ServerDef["RemoteMCPServer(auth='oauth')"]
        ServerDef --> TransportRebuild["to_transport() called per request/proxy"]
    end

    subgraph "Auth Sharing [tests.client.transports.test_oauth_transport_reuse]"
        TransportRebuild --> CheckOAuth["_http_auth() resolves OAuth"]
        CheckOAuth -->|"Shared Instance"| ReuseOAuth["OAuth instance preserved"]
        ReuseOAuth --> TokenStore["TokenStore survives rebuilds"]
    end
```

**Sources:**
- [fastmcp_slim/fastmcp/client/oauth_callback.py:26-32]()
- [tests/client/transports/test_oauth_transport_reuse.py:143-176]()
- [fastmcp_slim/fastmcp/mcp_config.py:1-50]()

---

## Static Token Authentication

For non-interactive workflows, headless services, or explicit API integrations, FastMCP provides static token authentication via the `BearerAuth` helper [docs/clients/auth/bearer.mdx:17]() or string-based token inputs [docs/clients/auth/bearer.mdx:58-71]().

```python
from fastmcp import Client
from fastmcp.client.auth import BearerAuth

# Explicit BearerAuth initialization
client = Client(
    "https://api.example.com/mcp",
    auth=BearerAuth(token="secret-service-token")
)
```

The helper automatically formats and attaches the `Authorization: Bearer <token>` header to all outgoing transport requests without initiating browser redirection or token exchange routines.

**Sources:**
- [docs/clients/auth/bearer.mdx:17-71]()
- [docs/integrations/openai.mdx:203-218]()

---

# Page: Event Handlers

# Event Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py](fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py)
- [tests/client/sampling/handlers/test_google_genai_handler.py](tests/client/sampling/handlers/test_google_genai_handler.py)

</details>



Event handlers allow FastMCP clients to respond to server-initiated requests and receive notifications. The client supports several handler types that enable bidirectional communication: sampling (LLM requests), elicitation (user input), logging (server messages), and progress (long-running operations).

## Handler Types and Registration

The `Client` class accepts handlers during initialization or via setter methods. Each handler type serves a specific communication purpose in the MCP protocol.

### Handler Configuration

```mermaid
graph TB
    ClientInit["fastmcp.client.Client.__init__"]
    
    subgraph "Handler_Parameters"
        SamplingParam["sampling_handler: SamplingHandler"]
        ElicitParam["elicitation_handler: ElicitationHandler"]
        LogParam["log_handler: LogHandler"]
        RootsParam["roots: RootsHandler | RootsList"]
    end
    
    subgraph "Callback_Factories"
        CreateSampling["create_sampling_callback"]
        CreateElicit["create_elicitation_callback"]
        CreateRoots["fastmcp.client.roots.create_roots_callback"]
    end
    
    subgraph "Session_Configuration"
        SessionKwargs["_session_kwargs dict"]
        SamplingCallback["sampling_callback"]
        ElicitCallback["elicitation_callback"]
        RootsCallback["list_roots_callback"]
    end
    
    ClientInit --> SamplingParam
    ClientInit --> ElicitParam
    ClientInit --> LogParam
    ClientInit --> RootsParam
    
    SamplingParam --> CreateSampling
    ElicitParam --> CreateElicit
    RootsParam --> CreateRoots
    
    CreateSampling --> SamplingCallback
    CreateElicit --> ElicitCallback
    CreateRoots --> RootsCallback
    
    SamplingCallback --> SessionKwargs
    ElicitCallback --> SessionKwargs
    RootsCallback --> SessionKwargs
```

| Handler Type | Purpose | User-Facing Type | MCP Callback Type | Default Behavior |
|--------------|---------|------------------|-------------------|------------------|
| **Sampling** | Respond to server LLM requests | `SamplingHandler` | `sampling_callback` | None (Disabled) |
| **Elicitation** | Provide interactive user input | `ElicitationHandler` | `elicitation_callback` | None (Disabled) |
| **Logging** | Handle server log notifications | `LogHandler` | `logging_callback` | `default_log_handler` |
| **Progress** | Receive task progress updates | `ProgressHandler` | N/A | `default_progress_handler` |
| **Roots** | Provide accessible directories | `RootsHandler` | `list_roots_callback` | Empty List |

Sources: `tests/client/test_sampling.py:100-107`(), `fastmcp_slim/fastmcp/client/roots.py:34-44`(), `docs/servers/logging.mdx`()

---

## Logging Handlers

The logging system routes messages from the server to the client. MCP servers emit log messages that the client captures via a `log_handler` callback. 

### Log Level Mapping

FastMCP clients map MCP-specific log levels to standard Python `logging` levels [tests/client/test_logs.py:16-22]().

| MCP Level | Python Logging Level |
|-----------|----------------------|
| `DEBUG` | `logging.DEBUG` |
| `INFO`, `NOTICE` | `logging.INFO` |
| `WARNING` | `logging.WARNING` |
| `ERROR` | `logging.ERROR` |
| `CRITICAL`, `ALERT`, `EMERGENCY` | `logging.CRITICAL` |

The `LogMessage` object received by the handler contains the severity `level`, the `logger` name, and a `data` field which is the JSON-serializable log payload [tests/client/test_logs.py:24-29](). FastMCP servers commonly send a dictionary with `msg` and `extra` keys, enabling structured logging [tests/client/test_logs.py:27-28]().

Servers can set a default `client_log_level` to filter messages for all sessions [tests/client/test_logs.py:144-146](). Clients can also set their own logging level, which overrides the server's default for that session (in legacy mode) [tests/client/test_logs.py:103-104]().

Sources: `tests/client/test_logs.py:16-22`(), `tests/client/test_logs.py:24-29`(), `tests/client/test_logs.py:27-28`(), `tests/client/test_logs.py:144-146`(), `tests/client/test_logs.py:103-104`()

---

## LLM Sampling Handlers

Sampling handlers allow servers to request text generation from the client's LLM during tool execution. This is managed via the `sampling_handler` parameter in the `Client` [tests/client/test_sampling.py:106-107]().

### Sampling Data Flow

```mermaid
graph LR
    subgraph "Server_Entity_Space"
        S_Context["fastmcp.Context"]
        S_Session["mcp.client.session.ClientSession.create_message"]
    end

    subgraph "Client_Entity_Space"
        C_Client["fastmcp.client.Client"]
        C_Handler["SamplingHandler"]
        C_Params["fastmcp.client.sampling.SamplingParams"]
    end

    S_Context -- "via SDK session (deprecated)" --> S_Session
    S_Session --> C_Client
    C_Client --> C_Handler
    C_Handler -- "returns str" --> C_Client
    C_Client -- "SamplingResult" --> S_Session
```

### Protocol Constraints
Sampling is a server-initiated request. Because the modern MCP protocol (2026-07-28) removed the back-channel for server-initiated requests, sampling is primarily used in the `legacy` (handshake-era) mode [tests/client/test_sampling.py:19-31](). The `Context` object in FastMCP's server API does not directly expose a `sample()` method for server-initiated sampling; instead, the server reaches the SDK session directly for testing legacy client behavior [tests/client/test_sampling.py:19-31](), [tests/conformance/server.py:179-184]().

### Capabilities Advertisement
FastMCP clients advertise sampling capabilities to the server. By default, the `SamplingCapabilities` object excludes the `tools` field if not provided, ensuring compatibility with servers that don't recognize the tools sub-field (e.g., older Java MCP SDK) [tests/client/test_sampling.py:194-201]().

### Built-in Sampling Handlers
FastMCP provides handlers for popular LLM providers:
*   **Anthropic**: `AnthropicSamplingHandler` [fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:72-90]()
    *   Supports converting `SamplingMessage` to Anthropic's message format, including text and image content [fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:177-195]().
    *   Handles model selection based on `ModelPreferences` [fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:154-175]().
    *   Converts MCP `Tool` and `ToolChoice` to Anthropic formats [fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:113-127]().
*   **Google GenAI**: `GoogleGenaiSamplingHandler` [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-88](), [tests/client/sampling/handlers/test_google_genai_handler.py:31-36]()
    *   Converts `SamplingMessage` to Google GenAI's `UserContent` and `ModelContent`, supporting text, image, and audio [tests/client/sampling/handlers/test_google_genai_handler.py:49-159]().
    *   Selects models based on `ModelPreferences` [tests/client/sampling/handlers/test_google_genai_handler.py:161-188]().
*   **OpenAI**: `OpenAISamplingHandler` [tests/client/sampling/handlers/test_openai_handler.py:31-35]()
    *   Converts `SamplingMessage` to OpenAI's chat completion message format, including system prompts, text, image, and audio content [tests/client/sampling/handlers/test_openai_handler.py:39-174]().
    *   Handles model selection and tool calls for OpenAI's API [tests/client/sampling/handlers/test_openai_handler.py:214-235]().

Sources: `tests/client/test_sampling.py:9-34`(), `tests/client/test_sampling.py:99-109`(), `tests/client/test_sampling.py:191-211`(), `tests/conformance/server.py:179-184`(), `fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:72-90`(), `fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:177-195`(), `fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:154-175`(), `fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:113-127`(), `fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-88`(), `tests/client/sampling/handlers/test_google_genai_handler.py:31-36`(), `tests/client/sampling/handlers/test_google_genai_handler.py:49-159`(), `tests/client/sampling/handlers/test_google_genai_handler.py:161-188`(), `tests/client/sampling/handlers/test_openai_handler.py:31-35`(), `tests/client/sampling/handlers/test_openai_handler.py:39-174`(), `tests/client/sampling/handlers/test_openai_handler.py:214-235`()

---

## User Elicitation Handlers

Elicitation allows a server to pause execution and request structured input from the user.

### Elicitation Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Input"]
    end

    subgraph "Code_Entity_Space"
        E_Ctx["fastmcp.server.elicitation.AcceptedElicitation"]
        E_Client["fastmcp.client.Client"]
        E_Handler["elicitation_handler"]
        E_Result["fastmcp.client.elicitation.ElicitResult"]
    end

    E_Ctx -- "JSON Schema" --> E_Client
    E_Client --> E_Handler
    E_Handler --> User
    User -- "accept/decline" --> E_Result
    E_Result --> E_Client
    E_Client -- "AcceptedElicitation" --> E_Ctx
```

The client receives a `message`, a `response_type`, and `params` containing the `requested_schema` [tests/server/test_protocol_eras.py:35](). The handler must return an `ElicitResult` with an action (`accept`, `decline`, or `cancel`) and the associated `content` [tests/server/test_protocol_eras.py:35]().

### Shorthand and Schema Support
Elicitation supports various shorthands that the client must render:
*   **Enums**: Python Enums are inlined into the JSON schema for MCP compatibility.
*   **Single-Select**: A dictionary mapping values to titles.
*   **Multi-Select**: A nested list of strings `[[options]]`.

Sources: `tests/server/test_protocol_eras.py:35`()

---

## Progress Monitoring

Progress reporting enables tools to send updates for long-running operations. The client receives these via a `progress_handler`.

### Implementation Details
*   **Handler Parameters**: The handler receives `progress` (float), `total` (float | None), and an optional `message` (str | None).
*   **Per-Call Overrides**: While a client-level handler can be set, individual `call_tool` calls can override it with a specific handler for that operation.

Sources: `tests/conformance/server.py:165-173`()

---

## Roots Handlers

Roots allow a client to inform the server about the file system directories it has access to.

### Roots Discovery Flow

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        R_Server["mcp.client.session.ClientSession.list_roots()"]
        R_Client["fastmcp.client.Client"]
        R_Handler["fastmcp.client.roots.RootsHandler"]
        R_Convert["fastmcp.client.roots.convert_roots_list"]
    end

    R_Server -- "Request" --> R_Client
    R_Client --> R_Handler
    R_Handler -- "RootsList" --> R_Convert
    R_Convert -- "List[mcp_types.Root]" --> R_Client
    R_Client -- "ListRootsResult" --> R_Server
```

Clients can provide roots as a static `RootsList` (list of strings or `mcp_types.Root` objects) or as a callable `RootsHandler` [fastmcp_slim/fastmcp/client/roots.py:12-17](). The `convert_roots_list` utility ensures all inputs are transformed into valid `mcp_types.Root` objects with `file://` schemes [fastmcp_slim/fastmcp/client/roots.py:20-31](). Because `roots/list` is a server-initiated request, it is primarily supported in the `legacy` protocol era [tests/client/test_roots.py:46-50]().

Sources: `fastmcp_slim/fastmcp/client/roots.py:12-17`(), `fastmcp_slim/fastmcp/client/roots.py:20-31`(), `tests/client/test_roots.py:46-50`(), `tests/client/test_roots.py:57-70`()

---

# Page: Client Groups

# Client Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/client-groups.mdx](docs/clients/client-groups.mdx)
- [fastmcp_slim/fastmcp/client/group.py](fastmcp_slim/fastmcp/client/group.py)
- [tests/client/group/test_client_group.py](tests/client/group/test_client_group.py)

</details>



## Purpose and Scope

The `ClientGroup` subsystem coordinates multiple independent FastMCP client connections behind a unified, namespaced tool and skill catalog. Unlike a multi-server proxy client—which aggregates endpoints under a single shared protocol era—a `ClientGroup` preserves separate client connections, allowing legacy and modern servers to operate simultaneously in their respective native protocol eras [docs/clients/client-groups.mdx:13-16](). 

This page details the implementation of `ClientGroup`, its connection lifecycle, reentrant context management, tool routing and lazy loading mechanics, configuration parsing, and extension integrations found in `fastmcp_slim/fastmcp/client/group.py` [fastmcp_slim/fastmcp/client/group.py:1-390]().

Sources:
- `docs/clients/client-groups.mdx:1-16` [docs/clients/client-groups.mdx:1-16]()
- `fastmcp_slim/fastmcp/client/group.py:1-391` [fastmcp_slim/fastmcp/client/group.py:1-390]()

---

## Architectural Design

A `ClientGroup` manages a dictionary of named `Client` instances [fastmcp_slim/fastmcp/client/group.py:63-67](). Each client retains its own transport, session state, capability handshake, and protocol version [fastmcp_slim/fastmcp/client/group.py:48-61](). The group acts strictly as a coordination layer for discovery (`list_tools`, `list_skills`) and request routing (`call_tool`, `resolve_tool`) [docs/clients/client-groups.mdx:13-14]().

```mermaid
graph TD
    User["User Code / Agent Framework"] --> Group["ClientGroup(fastmcp.client.group.ClientGroup)"]
    Group --> ClientLegacy["Client(fastmcp.client.client.Client) [Legacy Era]"]
    Group --> ClientModern["Client(fastmcp.client.client.Client) [Modern Era]"]
    ClientLegacy --> TransportLegacy["LegacyFastMCPTransport(tests.client.group.test_client_group)"]
    ClientModern --> TransportModern["FastMCPTransport(fastmcp.client.transports)"]
    ClientLegacy --> ServerLegacy["FastMCP Server (Legacy)"]
    ClientModern --> ServerModern["FastMCP Server (Modern)"]
```
*Figure 1: Architectural mapping of `ClientGroup` bridging user code to independent server clients.*

Sources:
- `docs/clients/client-groups.mdx:13-16` [docs/clients/client-groups.mdx:13-16]()
- `fastmcp_slim/fastmcp/client/group.py:48-67` [fastmcp_slim/fastmcp/client/group.py:48-67]()
- `tests/client/group/test_client_group.py:17-34` [tests/client/group/test_client_group.py:17-34]()

---

## Implementation and Lifecycle Management

The `ClientGroup` class is defined in `fastmcp_slim/fastmcp/client/group.py` [fastmcp_slim/fastmcp/client/group.py:48-61](). Membership is fixed upon initialization (`__init__`) to prevent discovered routes from going stale, and exposed via a read-only `clients` property backed by a `MappingProxyType` [fastmcp_slim/fastmcp/client/group.py:63-86]().

### Connection and Reentrancy

`ClientGroup` supports context management (`__aenter__` and `__aexit__`) with reference-counted nesting (`_nesting_counter`) [fastmcp_slim/fastmcp/client/group.py:69-124](). When entering the group, `_connect_all()` establishes connections concurrently using `gather()` with `return_exceptions=True` to ensure partial connection failures properly unwind and close successfully established sockets [fastmcp_slim/fastmcp/client/group.py:126-153]().

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Group as "ClientGroup"
    participant Stack as "AsyncExitStack"
    participant C1 as "Client A"
    participant C2 as "Client B"

    Caller->>Group: "async with group:"
    Group->>Group: "acquire _lifecycle_lock"
    alt "First Entry"
        Group->>Stack: "__aenter__()"
        Group->>C1: "_enter_client_context()"
        Group->>C2: "_enter_client_context()"
        par Concurrent Connection
            C1-->>Group: "_EnteredClient"
            C2-->>Group: "_EnteredClient"
        end
        Group->>Stack: "push_async_exit(exit_client)"
    else "Nested Entry"
        Group->>Group: "_nesting_counter += 1"
    end
    Group-->>Caller: "return self"
```
*Figure 2: Sequence flow of concurrent client connection entry inside `ClientGroup._connect_all`.*

Sources:
- `fastmcp_slim/fastmcp/client/group.py:63-174` [fastmcp_slim/fastmcp/client/group.py:63-174]()
- `tests/client/group/test_client_group.py:116-200` [tests/client/group/test_client_group.py:116-200]()

---

## Tool Discovery, Routing, and Lazy Loading

Tool discovery is handled lazily [docs/clients/client-groups.mdx:57](). When a tool is invoked or resolved via `resolve_tool(name)`, the catalog is populated if not already loaded (`_catalog_loaded`) [fastmcp_slim/fastmcp/client/group.py:71-73]().

### Tool Routing Datastructure

Each public namespaced tool maps to a `ToolRoute` dataclass containing the owning server name, the `Client` instance, and the upstream tool name [fastmcp_slim/fastmcp/client/group.py:25-32]().

```python
@dataclass(frozen=True)
class ToolRoute:
    server_name: str
    client: Client[Any]
    upstream_name: str
```
*(Defined in `fastmcp_slim/fastmcp/client/group.py:25-32`)* [fastmcp_slim/fastmcp/client/group.py:25-32]()

Once discovered, unknown tool names fail locally without repeating discovery across all downstream servers, minimizing round-trip overhead [docs/clients/client-groups.mdx:57](). Calling `list_tools()` explicitly refreshes the catalog and invalidates cached routes [docs/clients/client-groups.mdx:57]().

Sources:
- `docs/clients/client-groups.mdx:57-74` [docs/clients/client-groups.mdx:57-74]()
- `fastmcp_slim/fastmcp/client/group.py:25-32` [fastmcp_slim/fastmcp/client/group.py:25-32]()
- `tests/client/group/test_client_group.py:116-166` [tests/client/group/test_client_group.py:116-166]()

---

## Configuration and Skills Integration

### Configuration Factory

The `ClientGroup.from_config()` classmethod instantiates a `ClientGroup` directly from an `MCPConfig` object or raw configuration dictionary [fastmcp_slim/fastmcp/client/group.py:87-114](). It parses server parameters, extracts optional FastMCP-specific `mode` and `timeout` values, and constructs individual `Client` instances [fastmcp_slim/fastmcp/client/group.py:99-113]().

```python
    @classmethod
    def from_config(
        cls,
        config: MCPConfig | dict[str, Any],
        *,
        default_mode: ConnectMode = "auto",
    ) -> ClientGroup:
```
*(Defined in `fastmcp_slim/fastmcp/client/group.py:87-93`)* [fastmcp_slim/fastmcp/client/group.py:87-93]()

### Skills Extension Integration

`ClientGroup` supports cross-server skill aggregation via `list_skills()`, which collects entries from every client opted into the `SkillsClientExtension()` [docs/clients/client-groups.mdx:76-78](). Clients lacking this extension are ignored [docs/clients/client-groups.mdx:78]().

Sources:
- `docs/clients/client-groups.mdx:76-117` [docs/clients/client-groups.mdx:76-117]()
- `fastmcp_slim/fastmcp/client/group.py:87-114` [fastmcp_slim/fastmcp/client/group.py:87-114]()

---

# Page: CLI and Tooling

# CLI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)
- [fastmcp_slim/fastmcp/cli/cli.py](fastmcp_slim/fastmcp/cli/cli.py)
- [tests/cli/test_run.py](tests/cli/test_run.py)

</details>



This page serves as the parent guide for the FastMCP command-line interface (`fastmcp`) and the `fastmcp-remote` bridge package. The CLI provides a comprehensive suite of type-safe tools for managing the entire Model Context Protocol (MCP) server and client lifecycle—ranging from local development and hot-reloading to production deployment, credential management, and cross-editor installation.

For deep technical details, implementation specifics, and advanced usage options, refer to the child pages:
- **CLI Overview (#5.1)**: Command layout, resolution rules, and general discovery patterns.
- **Running Servers (#5.2)**: Direct server execution, module mode, and reload loops.
- **Development Tools (#5.3)**: Inspector integrations, app previews, and capability reporting.
- **Installation and Deployment (#5.4)**: Client registrations (Cursor, Claude Desktop, Gemini CLI, Goose) and Prefect Horizon / gateway deployment.
- **Other CLI Commands (#5.5)**: Utility commands like `list`, `call`, `mcp-json`, and code generation (`generate-cli`).
- **fastmcp-remote Bridge (#5.6)**: Bridging stdio-only MCP hosts to remote HTTP/SSE endpoints.

---

## CLI System Architecture

The command-line interface is built using [cyclopts](https://github.com/BrianPugh/cyclopts) to provide type-safe argument parsing directly from Python function signatures [fastmcp_slim/fastmcp/cli/cli.py:1-16](). The root application entrypoint is defined in `app = cyclopts.App(name="fastmcp", ...)` [fastmcp_slim/fastmcp/cli/cli.py:41-47](), which mounts specialized sub-applications like `dev_app` [fastmcp_slim/fastmcp/cli/cli.py:141-143]() for development tooling and `auth_app` [fastmcp_slim/fastmcp/cli/cli.py:23-23]() for credential handling.

```mermaid
graph TD
    User["User Terminal"] -->|Invokes command| CycloptsApp["app = cyclopts.App() \n fastmcp_slim/fastmcp/cli/cli.py:41"]
    
    CycloptsApp -->|Subcommand| RunCmd["run() \n fastmcp_slim/fastmcp/cli/run.py"]
    CycloptsApp -->|Subcommand| DevApp["dev_app = cyclopts.App() \n fastmcp_slim/fastmcp/cli/cli.py:141"]
    CycloptsApp -->|Subcommand| InstallApp["install_app \n fastmcp_slim/fastmcp/cli/install/"]
    CycloptsApp -->|Subcommand| AuthApp["auth_app \n fastmcp_slim/fastmcp/cli/auth.py"]

    DevApp --> InspectorCmd["inspector() \n fastmcp_slim/fastmcp/cli/cli.py:146"]
    DevApp --> AppsCmd["apps() \n fastmcp_slim/fastmcp/cli/apps_dev.py"]

    RunCmd --> ServerSpec["FileSystemSource \n fastmcp/utilities/mcp_server_config/v1/sources/filesystem.py"]
    ServerSpec --> FastMCPServer["FastMCP Instance \n fastmcp/server/server.py"]
```
*Sources: [fastmcp_slim/fastmcp/cli/cli.py:41-47](), [fastmcp_slim/fastmcp/cli/cli.py:141-143](), [tests/cli/test_run.py:61-64]()

---

## 5.1 CLI Overview

The CLI Overview introduces core command routing, environment detection, and server specification (server spec) resolution. When invoking commands like `fastmcp list` or `fastmcp call`, FastMCP automatically resolves whether the target is a remote URL, a local Python file, an `mcp.json` configuration file, or an installed editor entry.

For details, see [CLI Overview](#5.1).

*Sources: [docs/cli/overview.mdx:36-84]()

---

## 5.2 Running Servers

The `fastmcp run` command executes local or configured servers with support for module paths, entrypoint object specification (e.g., `server.py:my_app`), auto-reload file watching, and project preparation via `uv` dependency resolution.

For details, see [Running Servers](#5.2).

*Sources: [tests/cli/test_run.py:20-21](), [docs/deployment/server-configuration.mdx:20-28]()

---

## 5.3 Development Tools

Development commands such as `fastmcp dev inspector` spin up local proxy servers tied to the official MCP Inspector web UI for interactive tool and resource testing. The `fastmcp dev apps` command provides a dedicated preview UI for interactive Prefab App components.

For details, see [Development Tools](#5.3).

*Sources: [fastmcp_slim/fastmcp/cli/cli.py:143-210](), [tests/cli/test_run.py:14-15]()

---

## 5.4 Installation and Deployment

FastMCP simplifies client integration by automatically writing configurations for editors and agents such as Claude Desktop, Cursor, Claude Code, Gemini CLI, and Goose. Additionally, the platform integrates with FastMCP Gateway (Prefect Horizon) for cloud-native deployments, branch previews, and OAuth authentication.

For details, see [Installation and Deployment](#5.4).

*Sources: [docs/cli/overview.mdx:23-24](), [docs/deployment/fastmcp-gateway.mdx:8-12]()

---

## 5.5 Other CLI Commands

This section covers supporting operational commands including `fastmcp list`, `fastmcp call`, `fastmcp mcp-json`, version inspection, and `generate-cli` scaffolding which translates tool schemas into standalone typed command-line applications and LLM agent instruction files (`SKILL.md`).

For details, see [Other CLI Commands](#5.5) and [generate-cli Scaffolding](#5.5.1).

*Sources: [docs/cli/overview.mdx:18-34](), [fastmcp_slim/fastmcp/cli/generate.py:1-40]()

---

## 5.6 fastmcp-remote Bridge

The `fastmcp-remote` package acts as a standalone bridge utility enabling stdio-only MCP host environments (such as legacy desktop clients) to securely communicate with remote HTTP or Server-Sent Events (SSE) MCP servers, incorporating OAuth credential exchange, custom headers, and TLS validation options.

For details, see [fastmcp-remote Bridge](#5.6).

*Sources: [fastmcp_slim/fastmcp/cli/cli.py:21-35]()

---

# Page: CLI Overview

# CLI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)
- [fastmcp_slim/fastmcp/cli/discovery.py](fastmcp_slim/fastmcp/cli/discovery.py)
- [tests/cli/test_claude_code_precedence.py](tests/cli/test_claude_code_precedence.py)
- [tests/cli/test_discovery.py](tests/cli/test_discovery.py)

</details>



The FastMCP CLI provides command-line tools for running, developing, installing, and interacting with MCP servers. Built on the `cyclopts` library [fastmcp_slim/fastmcp/cli/cli.py:14-14](), it offers a technical interface for the entire FastMCP lifecycle: from development with the MCP Inspector, to production deployment, to client integration.

## CLI Application Structure

The FastMCP CLI is organized as a hierarchical command tree using `cyclopts.App` instances. The root application `app` is defined in `fastmcp/cli/cli.py` [fastmcp_slim/fastmcp/cli/cli.py:39-45]().

Title: "FastMCP CLI Command Hierarchy"
```mermaid
graph TB
    CLI["fastmcp CLI<br/>fastmcp_slim/fastmcp/cli/cli.py:app"]
    
    subgraph "Top-Level Commands"
        Version["version<br/>Display version info"]
        Run["run<br/>Execute servers"]
        Inspect["inspect<br/>Analyze servers"]
        List["list<br/>Query server tools"]
        Call["call<br/>Invoke tools"]
        Discover["discover<br/>Query capabilities"]
        Login["login<br/>Sign in to Prefect Horizon"]
        Whoami["whoami<br/>Show current Horizon account"]
        Logout["logout<br/>Revoke Horizon key"]
    end
    
    subgraph "Command Groups"
        DevApp["dev<br/>fastmcp_slim/fastmcp/cli/cli.py:dev_app"]
        ProjectApp["project<br/>fastmcp_slim/fastmcp/cli/cli.py:project_app"]
        InstallApp["install<br/>fastmcp_slim/fastmcp/cli/install/install.py:install_app"]
        AuthApp["auth<br/>fastmcp_slim/fastmcp/cli/cli.py:auth_app"]
        TasksApp["tasks<br/>fastmcp_slim/fastmcp/cli/cli.py:tasks_app"]
    end
    
    subgraph "Dev Commands"
        DevInspector["inspector<br/>Run with MCP Inspector"]
        DevApps["apps<br/>Preview Prefab Apps"]
    end
    
    CLI --> Version
    CLI --> Run
    CLI --> Inspect
    CLI --> List
    CLI --> Call
    CLI --> Discover
    CLI --> Login
    CLI --> Whoami
    CLI --> Logout
    
    CLI --> DevApp
    CLI --> ProjectApp
    CLI --> InstallApp
    CLI --> AuthApp
    CLI --> TasksApp
    
    DevApp --> DevInspector
    DevApp --> DevApps
```

Sources: [fastmcp_slim/fastmcp/cli/cli.py:39-45](), [fastmcp_slim/fastmcp/cli/cli.py:140-143](), [fastmcp_slim/fastmcp/cli/cli.py:22-25](), [fastmcp_slim/fastmcp/cli/cli.py:97-98](), [docs/cli/overview.mdx:18-31](), [fastmcp_slim/fastmcp/cli/cli.py:23-24]()

## Command Organization

Commands are categorized by their primary function within the MCP ecosystem:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Server Execution** | `run`, `dev inspector`, `dev apps` | Execute MCP servers with various transports and configurations. Supports auto-reload and module mode [fastmcp_slim/fastmcp/cli/cli.py:144-222](), [docs/cli/overview.mdx:20-21]() |
| **Client Operations** | `list`, `call`, `discover` | Query and interact with any MCP server (URL, file, or command) [docs/cli/overview.mdx:25-27]() |
| **Installation** | `install cursor`, `install claude-desktop`, `install claude-code`, `install gemini-cli`, `install goose`, `install mcp-json`, `install stdio` | Register servers with specific LLM client applications or generate configuration [tests/cli/test_cursor.py:8-12](), [docs/cli/overview.mdx:23-23](), [tests/cli/test_install.py:30-36]() |
| **Project Management** | `project prepare`, `inspect` | Manage server environments, generate JSON reports, or scaffold code [docs/cli/overview.mdx:24-29]() |
| **Utilities** | `version`, `generate-cli` | Display version details or scaffold standalone typed CLIs [fastmcp_slim/fastmcp/cli/cli.py:97-105](), [docs/cli/overview.mdx:28-31]() |
| **Authentication** | `auth cimd`, `login`, `whoami`, `logout` | Create and validate CIMD documents for OAuth, or manage Prefect Horizon credentials [docs/cli/overview.mdx:30-30](), [docs/cli/overview.mdx:31-33]() |

Sources: [fastmcp_slim/fastmcp/cli/cli.py:97-136](), [docs/cli/overview.mdx:18-31](), [fastmcp_slim/fastmcp/cli/cli.py:144-222](), [tests/cli/test_cursor.py:8-12](), [tests/cli/test_install.py:30-36]()

## Environment Management with UV

FastMCP integrates with `uv` for dependency isolation. Commands determine whether to spawn a `uv run` subprocess based on configuration and flags like `--python`, `--with`, and `--project` [fastmcp_slim/fastmcp/cli/cli.py:181-201]().

Title: "UV Subprocess Execution Flow"
```mermaid
graph TB
    Command["CLI Command Invoked"]
    
    CheckEnv{Requires Isolation?}
    
    CheckEnv -->|"Local Environment"| DirectRun["Execute in current Python"]
    CheckEnv -->|"uv run"| BuildCmd["UV Subprocess Flags<br/>--python, --with, --project, --with-requirements"]
    
    BuildCmd --> SpawnSubprocess["subprocess.run(['uv', 'run', ...])"]
    
    DirectRun --> Execute["Execute command directly"]
    SpawnSubprocess --> Execute
```

Sources: [fastmcp_slim/fastmcp/cli/cli.py:181-201](), [tests/cli/test_cli.py:119-142](), [tests/cli/test_install.py:85-96]()

## Server Specification and Resolution

CLI commands accept multiple server specification formats, which are resolved into `FastMCP` server instances or proxies.

Title: "Server Specification and Name-Based Resolution"
```mermaid
graph TB
    Input["Server Specification Input"]
    
    Input --> Type{Specification Type}
    
    Type -->|"is_url()<br/>tests/cli/test_run.py:33"| URL["http://... or https://..."]
    Type -->|".json file"| JSONFile["fastmcp.json or mcp_config.json"]
    Type -->|".py file"| PythonFile["server.py or server.py:app"]
    Type -->|"Name-based<br/>(e.g., 'weather')"| NameResolution["resolve_name()<br/>fastmcp_slim/fastmcp/cli/client.py:129"]
    Type -->|"Stdio Command<br/>(--command 'python server.py')"| StdioCommand["_build_stdio_from_command()<br/>fastmcp_slim/fastmcp/cli/client.py:135"]
    
    URL --> Proxy["Remote Server Proxy<br/>create_client_server()<br/>fastmcp_slim/fastmcp/cli/run.py:90"]
    
    JSONFile --> CheckJSONType{JSON Type?}
    CheckJSONType -->|"Has 'mcpServers'"| MCPConfig["create_mcp_config_server()<br/>fastmcp_slim/fastmcp/cli/run.py:115"]
    CheckJSONType -->|"FastMCP Config"| MCPServerConfig["load_mcp_server_config()<br/>fastmcp_slim/fastmcp/cli/run.py:141"]
    
    PythonFile --> FileSystemSource["FileSystemSource<br/>fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/sources/filesystem.py"]
    
    NameResolution --> ScanConfigs["discover_servers()<br/>fastmcp_slim/fastmcp/cli/discovery.py:21"]
    ScanConfigs --> ParseConfig["_parse_mcp_config()<br/>fastmcp_slim/fastmcp/cli/discovery.py:129"]
    ScanConfigs --> ScanClaudeCode["_scan_claude_code()<br/>fastmcp_slim/fastmcp/cli/discovery.py:166"]
    ScanConfigs --> ScanDesktop["_scan_claude_desktop()<br/>fastmcp_slim/fastmcp/cli/discovery.py:149"]
    
    ParseConfig --> DiscoveredServer["DiscoveredServer<br/>fastmcp_slim/fastmcp/cli/discovery.py:37"]
    ScanClaudeCode --> DiscoveredServer
    ScanDesktop --> DiscoveredServer
    
    StdioCommand --> StdioTransport["StdioTransport<br/>fastmcp_slim/fastmcp/client/transports/stdio.py"]
    
    FileSystemSource --> LoadSource["source.load_server()"]
    Proxy --> Server["FastMCP Server Instance"]
    MCPConfig --> Server
    MCPServerConfig --> LoadSource
    LoadSource --> Server
    DiscoveredServer --> Server
    StdioTransport --> Server
```

Sources: [tests/cli/test_run.py:32-51](), [fastmcp_slim/fastmcp/cli/run.py:115-121](), [fastmcp_slim/fastmcp/cli/run.py:141-141](), [tests/cli/test_run.py:56-103](), [docs/cli/overview.mdx:33-63](), [fastmcp_slim/fastmcp/cli/client.py:56-133](), [fastmcp_slim/fastmcp/cli/client.py:135-147](), [fastmcp_slim/fastmcp/cli/discovery.py:21-43](), [fastmcp_slim/fastmcp/cli/discovery.py:129-166]()

### Python Entrypoint Resolution

For Python files, the CLI supports explicit and inferred entrypoints via `FileSystemSource`. It parses the path and entrypoint by splitting on the last colon [tests/cli/test_run.py:65-73](). If no entrypoint is specified, it automatically detects standard names like `mcp`, `server`, or `app` [tests/cli/test_run.py:206-207]().

Sources: [tests/cli/test_run.py:65-73](), [tests/cli/test_run.py:206-207]()

### Server Discovery and Name-Based Resolution

Name-based target resolution uses the discovery subsystem to scan configuration files from editors and AI tooling (such as Claude Desktop, Claude Code, Cursor, Gemini CLI, and Goose) [fastmcp_slim/fastmcp/cli/discovery.py:1-8](). 
- `DiscoveredServer` encapsulates individual server entries containing their name, source identifier, configuration object, and path [fastmcp_slim/fastmcp/cli/discovery.py:37-43]().
- `_normalize_server_entry` handles schema discrepancies between different editor configurations (e.g., mapping Gemini's `httpUrl` to `url`, or Claude Code's `type` to `transport`) [fastmcp_slim/fastmcp/cli/discovery.py:68-87]().
- `_parse_mcp_config` reads JSON configuration files using explicit UTF-8 encoding [fastmcp_slim/fastmcp/cli/discovery.py:129-146]().
- Scanners like `_scan_claude_desktop` and `_scan_claude_code` parse global and project-scoped entries [fastmcp_slim/fastmcp/cli/discovery.py:149-206]().

Sources: [fastmcp_slim/fastmcp/cli/discovery.py:1-206](), [tests/cli/test_discovery.py:10-23]()

## Advanced CLI Patterns

### Argument Injection with `with_argv`

When running servers that expect command-line arguments, FastMCP uses the `with_argv` context manager to temporarily replace `sys.argv` during server loading. This preserves `sys.argv[0]` while injecting new arguments [fastmcp_slim/fastmcp/cli/cli.py:74-95]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:74-95]()

### Version and Clipboard Integration

The `version` command displays versions of FastMCP, MCP, and Python [fastmcp_slim/fastmcp/cli/cli.py:97-138](). It includes a `--copy` flag that uses `pyperclip` to copy plain-text version information to the clipboard without ANSI escape codes [tests/cli/test_cli.py:64-89]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:97-138](), [tests/cli/test_cli.py:64-89]()

### Cursor Deep-Link Generation

The `install cursor` command generates a `cursor://` scheme URL. This involves base64-encoding a `StdioMCPServer` configuration and URL-encoding the server name to prevent injection attacks [tests/cli/test_cursor.py:21-47](), [tests/cli/test_cursor.py:122-163]().

Sources: [tests/cli/test_cursor.py:21-47](), [tests/cli/test_cursor.py:122-163]()

### Environment Variable Parsing

The CLI handles environment variables passed via `--env KEY=value`. It uses `_parse_env_var` to split strings on the first equals sign, allowing values to contain additional equals signs [fastmcp_slim/fastmcp/cli/cli.py:62-71](), [tests/cli/test_cli.py:21-30](). The `fastmcp install` commands use a similar `parse_env_var` function [fastmcp_slim/fastmcp/cli/install/shared.py:166-174]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:62-71](), [tests/cli/test_cli.py:21-30](), [fastmcp_slim/fastmcp/cli/install/shared.py:166-174]()

### Dev UI and Proxying

The `dev apps` command starts a local Starlette server that proxies `/mcp` traffic to the user's server to avoid CORS restrictions [fastmcp_slim/fastmcp/cli/apps_dev.py:1-8](). It includes an in-memory `_MessageLog` to capture JSON-RPC traffic for local debugging [fastmcp_slim/fastmcp/cli/apps_dev.py:75-164]().

Sources: [fastmcp_slim/fastmcp/cli/apps_dev.py:1-164]()

---

# Page: Running Servers

# Running Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/cli/cli.py](fastmcp_slim/fastmcp/cli/cli.py)
- [tests/cli/test_run.py](tests/cli/test_run.py)

</details>



This page documents the `fastmcp run` command, which executes FastMCP servers directly, via module mode, or as proxies for remote servers. For installing servers into MCP clients like Claude Desktop or Cursor, see [Installation and Deployment](#5.4). For development testing with the MCP Inspector, see [Development Tools](#5.3).

## Command Structure

The `run` command accepts a server specification and optional configuration flags:

```bash
fastmcp run [SERVER_SPEC] [OPTIONS] [-- SERVER_ARGS]
```

The implementation consists of two layers:
1.  **CLI layer**: Handled by the `run` function in `fastmcp.cli.cli` [fastmcp_slim/fastmcp/cli/cli.py:440-440](). It parses arguments using Cyclopts, manages `uv` subprocess orchestration, and handles reload mode logic.
2.  **Execution layer**: Handled by `run_command` in `fastmcp.cli.run` [tests/cli/test_run.py:19-21](). This layer loads server instances from various sources, applies deployment configuration, and executes the selected transport.

Sources: [fastmcp_slim/fastmcp/cli/cli.py](), [tests/cli/test_run.py]()

## Server Specification Formats

The `SERVER_SPEC` argument supports several distinct formats, each handled by detection logic in the execution layer.

### Server Resolution Logic

The following diagram illustrates how the CLI maps a natural language string (`SERVER_SPEC`) to specific code entities and loaders.

Title: Server Resolution Data Flow
```mermaid
graph TD
    server_spec["SERVER_SPEC Argument"]
    
    server_spec --> is_url{"is_url()?"}
    server_spec --> json_check{"Ends with .json?"}
    server_spec --> file_check["Python file / Module"]
    
    is_url -->|Yes| create_client_server["create_client_server()<br/>Wraps Client in proxy"]
    
    json_check -->|Yes| json_type{"Check JSON keys"}
    json_type -->|"'mcpServers'"| create_mcp_config_server["create_mcp_config_server()<br/>Multi-server proxy"]
    json_type -->|Default| load_mcp_server_config["load_mcp_server_config()<br/>MCPServerConfig"]
    
    file_check --> file_type{"Contains ':'?"}
    file_type -->|Yes| FileSystemSource_Entry["FileSystemSource<br/>path='file.py'<br/>entrypoint='object'"]
    file_type -->|No| FileSystemSource_Inferred["FileSystemSource<br/>path='file.py'<br/>Infers 'mcp'/'server'/'app'"]
    
    create_client_server --> create_proxy["create_proxy(url)"]
    create_mcp_config_server --> create_proxy
    load_mcp_server_config --> load_server["config.source.load_server()"]
    FileSystemSource_Entry --> load_server
    FileSystemSource_Inferred --> load_server
    
    load_server --> ServerInstance["FastMCP instance"]
    create_proxy --> ServerInstance
```

### 1. Inferred Server Instance
**Format**: `server.py`  
The `FileSystemSource` imports the module and searches for a `FastMCP` instance named `mcp`, `server`, or `app` in that order [tests/cli/test_run.py:178-181]().

### 2. Explicit Server Entrypoint
**Format**: `server.py:object_name`  
The `FileSystemSource` splits the path from the object specification [tests/cli/test_run.py:69-71](). It then retrieves that specific attribute from the imported module.

### 3. Factory Function
**Format**: `server.py:factory_function`  
If the loaded object is a function, it is invoked to return a `FastMCP` instance during the `load_server()` call initiated in `run_command` [tests/cli/test_run.py:215-215]().

### 4. Remote Server Proxy
**Format**: `http://example.com/mcp`  
The `is_url()` helper [tests/cli/test_run.py:34-40]() detects the protocol. `create_client_server()` then initializes a proxy using `create_proxy(url)` [tests/cli/test_run.py:108-109]().

### 5. MCP Configuration
**Format**: `mcp_config.json`  
Files containing an `mcpServers` key are loaded via `create_mcp_config_server()` [tests/cli/test_run.py:135-138](). This allows running a multi-server configuration as a single proxy.

Sources: [tests/cli/test_run.py]()

## Module Mode

In addition to pointing to file paths, FastMCP supports executing Python modules directly using standard module notation (similar to `python -m`).

*   **Implementation**: Handled by `run_module_command` in `fastmcp.cli.run` [tests/cli/test_run.py:19-19]() which resolves dotted module paths into loadable server targets.
*   **Usage**: Useful for packaged applications where servers are distributed inside installable Python packages rather than loose script files.

Sources: [tests/cli/test_run.py]()

## Transport Protocols

The `--transport` flag determines the communication protocol.

| Transport | CLI Value | Description |
| :--- | :--- | :--- |
| **STDIO** | `stdio` | Default. Uses `stdin`/`stdout`. Best for local desktop clients [docs/deployment/running-server.mdx:41-45](). |
| **HTTP** | `http` | Streamable HTTP for bidirectional network access [docs/deployment/running-server.mdx:66-72](). |
| **SSE** | `sse` | Server-Sent Events (Legacy). Limited bidirectional support [docs/deployment/running-server.mdx:96-98](). |

### Execution Flow by Transport

Title: Transport Execution Logic
```mermaid
graph LR
    run_command["run_command()"]
    
    run_command --> TransportType{"Transport?"}
    
    TransportType -->|None / 'stdio'| StdioExec["server.run()<br/>(Default stdio)"]
    TransportType -->|'http'| HTTPExec["server.run(transport='http')"]
    TransportType -->|'sse'| SSEExec["server.run(transport='sse')"]
```

Sources: [docs/deployment/running-server.mdx](), [tests/cli/test_cli.py:163-188]()

## Project Prepare and Environment Management with `uv`

FastMCP integrates with `uv` to manage isolated environments and handle dependencies dynamically via project preparation hooks. The `UVEnvironment` class builds and executes the appropriate `uv run` commands [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/environments/uv.py:14-14]().

### Subprocess Orchestration

Title: UV Subprocess Orchestration
```mermaid
graph TD
    CLI_Start["fastmcp run"]
    
    CLI_Start --> Check_UV{"UVEnvironment._must_run_with_uv()"}
    
    Check_UV -->|Yes| Spawn_UV["subprocess.run(['uv', 'run', ...])"]
    Check_UV -->|No| Direct_Run["run_command() in current process"]
    
    Spawn_UV --> Child_Process["fastmcp run"]
```

**Detection Logic**: The CLI triggers a `uv run` subprocess if any of these options are present [docs/deployment/running-server.mdx:145-147]():
*   `--python` version specified [tests/cli/test_cli.py:126-139]().
*   `--with` packages provided [tests/cli/test_cli.py:107-118]().
*   `--with-requirements` file path [tests/cli/test_cli.py:130-141]().
*   `--project` directory [tests/cli/test_cli.py:128-142]().
*   `--with-editable` local package paths [fastmcp_slim/fastmcp/cli/cli.py:148-155]().

Sources: [tests/cli/test_cli.py](), [docs/deployment/running-server.mdx](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/environments/uv.py]()

## Reload Mode

The `--reload` flag enables automatic server restarts when source files change [fastmcp_slim/fastmcp/cli/cli.py:204-210]().

*   **Implementation**: `run_with_reload` [tests/cli/test_run.py:20-21]() monitors the filesystem using `watchfiles.awatch` [tests/cli/test_run.py:16-16]() and manages the lifecycle of the server process.
*   **Watched Extensions**: The system watches a broad set of extensions including `.py`, `.js`, `.json`, `.yaml`, and `.toml` [tests/cli/test_run.py:33-81]().
*   **Behavior**: When a change is detected, the current process is terminated and a new one is spawned.
*   **Statelessness**: Reloading typically requires the server to be stateless or handle session recovery, as the process restart clears in-memory state.

Sources: [tests/cli/test_run.py](), [fastmcp_slim/fastmcp/cli/cli.py]()

## Server Arguments and Execution Options

Arguments provided after the `--` separator are passed directly to the underlying server execution.

*   **Implementation**: The CLI captures everything after the separator and ensures it is available to the server [docs/deployment/running-server.mdx:149-151]().
*   **Usage**: This allows passing configuration flags like `--db-path` or `--config` to the server script without the FastMCP CLI attempting to parse them [docs/deployment/running-server.mdx:153-158]().
*   **Context Management**: When running via `MCPServerConfig`, deployment arguments are applied using the `with_argv` context manager to temporarily modify `sys.argv` [fastmcp_slim/fastmcp/cli/cli.py:86-94]().

Sources: [docs/deployment/running-server.mdx](), [fastmcp_slim/fastmcp/cli/cli.py]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/cli/cli.py](fastmcp_slim/fastmcp/cli/cli.py)
- [tests/cli/test_run.py](tests/cli/test_run.py)

</details>



This page covers the development tools provided by FastMCP's CLI for testing, debugging, and inspecting MCP servers. Specifically, it documents the `fastmcp dev inspector` command for standard MCP servers, the `fastmcp dev apps` command for previewing FastMCPApp UIs, and the `fastmcp inspect` utility for generating server manifests.

## Overview

The FastMCP development tools are primarily accessed through the `dev` command group and the top-level `inspect` command [fastmcp_slim/fastmcp/cli/cli.py:141-143](). These tools facilitate a "code-first" development cycle by providing immediate feedback on server components and protocol compatibility.

| Command | Purpose | Target | Code Entity / Module |
|---------|---------|--------|----------------------|
| `fastmcp dev inspector` | Interactive testing via the MCP Inspector UI | Standard MCP Servers | `fastmcp.cli.cli:inspector` [fastmcp_slim/fastmcp/cli/cli.py:146-146]() |
| `fastmcp dev apps` | Preview and test FastMCPApp UIs locally | FastMCPApp Servers | `fastmcp.cli.apps_dev` [fastmcp_slim/fastmcp/cli/apps_dev.py:1-12]() |
| `fastmcp inspect` | Generate JSON reports about server components | Local files / Configs | `fastmcp.utilities.inspect:inspect_fastmcp` [fastmcp_slim/fastmcp/cli/cli.py:29-33]() |
| `fastmcp list` | List tools, resources, and prompts | Any MCP Server (URL/File) | `fastmcp.cli.client:discover_command` [fastmcp_slim/fastmcp/cli/cli.py:24-24]() |
| `fastmcp call` | Execute a specific tool from the CLI | Any MCP Server (URL/File) | `fastmcp.cli.client:call_command` [fastmcp_slim/fastmcp/cli/cli.py:24-24]() |
| `fastmcp version` | Display version info for FastMCP and MCP | Local environment | `fastmcp.cli.cli:version` [fastmcp_slim/fastmcp/cli/cli.py:100-100]() |

Sources: [fastmcp_slim/fastmcp/cli/cli.py:24-33](), [fastmcp_slim/fastmcp/cli/cli.py:100-146](), [fastmcp_slim/fastmcp/cli/apps_dev.py:1-12]()

## Dev Inspector Command

The `dev inspector` command launches your server and wraps it with the official MCP Inspector (a Node.js-based web interface). This allows developers to manually trigger tools, view resource contents, and test prompts in a sandboxed environment.

### Architecture: Inspector Execution Flow

The command bridges the Python environment with a Node.js subprocess using `npx`. It builds a command string that typically uses `uv run` to ensure the server's dependencies are correctly managed in an isolated environment. The `_get_npx_command` helper ensures compatibility across Windows and Unix-like systems by checking for `npx.cmd`, `npx.exe`, or `npx` [fastmcp_slim/fastmcp/cli/cli.py:50-61]().

Title: Inspector Subprocess Lifecycle
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["UserCLI: fastmcp dev inspector server.py"]
    end

    subgraph "CodeEntitySpace"
        InspectorFunc["fastmcp.cli.cli:inspector()"]
        GetNpx["fastmcp.cli.cli:_get_npx_command()"]
        FileSystemSrc["fastmcp.utilities.mcp_server_config.v1.sources.filesystem:FileSystemSource"]
    end

    subgraph "SubprocessHierarchy"
        NPX["Subprocess: npx"]
        InspectorNode["Node: MCP Inspector UI"]
        ServerProc["Subprocess: FastMCP Server"]

        NPX --> InspectorNode
        InspectorNode --> ServerProc
    end

    CLI --> InspectorFunc
    InspectorFunc --> GetNpx
    InspectorFunc --> FileSystemSrc
    GetNpx --> NPX
```

Sources: [fastmcp_slim/fastmcp/cli/cli.py:50-61](), [fastmcp_slim/fastmcp/cli/cli.py:146-209]()

### Dependency Management
The `dev` command supports several flags to configure the ephemeral environment, often leveraging `uv` for isolation:
- `--with`: Adds additional packages to the execution environment (`with_packages`) [fastmcp_slim/fastmcp/cli/cli.py:156-161]().
- `--with-editable`: Installs local packages in editable mode [fastmcp_slim/fastmcp/cli/cli.py:149-155]().
- `--with-requirements`: Installs dependencies from a requirements file (`with_requirements`) [fastmcp_slim/fastmcp/cli/cli.py:190-196]().
- `--python`: Specifies the Python version (e.g., "3.10") (`python`) [fastmcp_slim/fastmcp/cli/cli.py:183-189]().
- `--project`: Runs the command within a specific project directory (`project`) [fastmcp_slim/fastmcp/cli/cli.py:197-203]().
- `--reload`: Enables auto-reload on file changes, which is active by default [fastmcp_slim/fastmcp/cli/cli.py:204-209]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:146-209]()

## Dev Apps Command

The `fastmcp dev apps` command provides a local development server for previewing and testing FastMCPApp UIs without needing a full MCP host client. It starts your FastMCP server and a lightweight Starlette dev server side-by-side [fastmcp_slim/fastmcp/cli/apps_dev.py:1-12]().

### Architecture: Dev Apps Server

The dev server performs several key functions:
1.  **AppBridge Host Page**: Serves the `AppBridge` host page at `GET /launch`, which connects to the MCP server and renders the selected UI tool inside an iframe [fastmcp_slim/fastmcp/cli/apps_dev.py:8-9]().
2.  **Tool Picker**: Serves a Prefab-based tool picker at `GET /` that lists all tools with UI metadata and generates forms for their arguments [fastmcp_slim/fastmcp/cli/apps_dev.py:7]().
3.  **MCP Proxy**: Proxies requests to `/mcp` to the user's MCP server, avoiding browser CORS restrictions [fastmcp_slim/fastmcp/cli/apps_dev.py:8]().
4.  **Message Log**: Captures MCP JSON-RPC messages flowing through the proxy for a dev UI log panel via `_MessageLog` [fastmcp_slim/fastmcp/cli/apps_dev.py:74-168]().

Title: Dev Apps Server Architecture
```mermaid
graph TD
    User["UserBrowser"]
    DevCLI["fastmcp.cli.cli:apps()"]

    subgraph "DevServerStarlette"
        DevApp["StarletteApp: _make_dev_app()"]
        RouteRoot["Route: GET /"]
        RouteLaunch["Route: GET /launch"]
        RouteMCPProxy["Route: /mcp"]
        DevSessionMW["fastmcp.cli.apps_dev_security:DevSessionMiddleware"]
        MessageLog["fastmcp.cli.apps_dev:_MessageLog"]
    end

    subgraph "UserServerSpace"
        UserMCP["fastmcp.server.server:FastMCP"]
    end

    DevCLI --> DevApp
    DevCLI --> UserMCP

    User -- "AccessesDevUI" --> DevApp
    DevApp -- "ProxiesMCPCalls" --> UserMCP
    UserMCP -- "RespondsWithData" --> DevApp

    RouteRoot -- "ListsTools" --> UserMCP
    RouteLaunch -- "LoadsAppBridge" --> UserMCP
    RouteMCPProxy -- "ForwardsRequests" --> UserMCP
    RouteMCPProxy -- "LogsTraffic" --> MessageLog

    DevSessionMW -- "AuthenticatesRequests" --> DevApp
```

Sources: [fastmcp_slim/fastmcp/cli/apps_dev.py:1-168](), [fastmcp_slim/fastmcp/cli/cli.py:14-15]()

### Session and Security
The `DevSessionMiddleware` ensures that only authorized requests can access the dev server. A session is initiated by accessing `GET /?token=...` with a secret startup token, which sets an `HttpOnly`, `SameSite=Strict` cookie. Subsequent requests must present this cookie. The middleware also validates the `Host` header and `Origin` to prevent cross-origin attacks. WebSocket connections are explicitly closed as the dev host has no WebSocket endpoints.

Sources: [tests/cli/test_run.py:1-27]()

## Server Inspection

The `fastmcp inspect` command and the `inspect_fastmcp` utility provide a manifest of a server's capabilities without requiring a full protocol handshake from a client.

### Data Flow: Code Entity to Manifest

This utility loads the `FastMCP` server instance and iterates through its internal registries to build a `FastMCPInfo` object. The `inspect_fastmcp` function automatically detects whether the instance is FastMCP v1.x or v2.x and uses the appropriate extraction method (`inspect_fastmcp_v1` or `inspect_fastmcp_v2`). The `format_info` function then formats this information into JSON, either in a FastMCP-specific format (`format_fastmcp_info`) or a standard MCP protocol format (`format_mcp_info`).

Title: Component Metadata Mapping
```mermaid
graph LR
    subgraph "PythonCodeSpace"
        Server["fastmcp.server.server:FastMCP"]
        T["Tool Decorator: @mcp.tool"]
        R["Resource Decorator: @mcp.resource"]
        P["Prompt Decorator: @mcp.prompt"]
    end

    subgraph "LogicSpace:fastmcp.utilities.inspect"
        InspectFastMCP["inspect_fastmcp()"]
        InspectV1["inspect_fastmcp_v1()"]
        InspectV2["inspect_fastmcp_v2()"]
        FormatInfo["format_info()"]
        FormatFastMCP["format_fastmcp_info()"]
        FormatMCP["format_mcp_info()"]
    end

    subgraph "DataEntitySpace"
        Info["FastMCPInfo Object"]
        JSON["JSON Output"]
    end

    T --> InspectV2
    R --> InspectV2
    P --> InspectV2
    Server -- "Instance" --> InspectFastMCP
    InspectFastMCP -- "Detects Version" --> InspectV1
    InspectFastMCP -- "Detects Version" --> InspectV2
    InspectV1 --> Info
    InspectV2 --> Info
    Info --> FormatInfo
    FormatInfo -- "Format: 'fastmcp'" --> FormatFastMCP
    FormatInfo -- "Format: 'mcp'" --> FormatMCP
    FormatFastMCP --> JSON
    FormatMCP --> JSON
```

Sources: [fastmcp_slim/fastmcp/cli/cli.py:29-33]()

### FastMCPInfo Structure
The `FastMCPInfo` class encapsulates the server's identity and capabilities:
- `name`: Server name.
- `fastmcp_version` / `mcp_version`: Versioning metadata for the framework and protocol.
- `tools`: List of `ToolInfo` objects containing names, descriptions, and schemas.
- `resources` / `templates`: Static and parameterized resources, represented by `ResourceInfo` and `TemplateInfo` respectively.
- `capabilities`: MCP capabilities like `listChanged` for tools or logging support.

Sources: [fastmcp_slim/fastmcp/cli/cli.py:29-33]()

## CLI Testing Tools

For quick verification, FastMCP provides `list` and `call` commands that act as a lightweight CLI client. These are integrated into the main `fastmcp` app via imports from `fastmcp.cli.client` [fastmcp_slim/fastmcp/cli/cli.py:24-24]().

### fastmcp list
Lists tools, resources, and prompts from any target via `discover_command` [fastmcp_slim/fastmcp/cli/cli.py:24-24](). It can target:
- **Remote URLs**: Connects to HTTP/SSE servers. The CLI uses `is_url` to detect protocols like `http://` or `https://` [tests/cli/test_run.py:18-18]().
- **Local Files**: Loads a server from a file path using `FileSystemSource`, which handles `path:object` entrypoints [tests/cli/test_run.py:26-26]().

### fastmcp call
Executes a specific tool via `call_command` [fastmcp_slim/fastmcp/cli/cli.py:24-24](). The CLI handles environment variable parsing for configuration via the `_parse_env_var` utility, which expects `KEY=VALUE` format [fastmcp_slim/fastmcp/cli/cli.py:64-73](). It also supports injecting arguments into `sys.argv` for servers that use CLI-based configuration through the `with_argv` context manager [fastmcp_slim/fastmcp/cli/cli.py:76-97]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:24-97](), [tests/cli/test_run.py:18-26]()

## Environment Verification

The `version` command provides critical diagnostic information about the local development environment [fastmcp_slim/fastmcp/cli/cli.py:100-106]().

### Version Information
Running `fastmcp version` returns:
- FastMCP version (from `fastmcp.__version__`).
- MCP protocol version (from `importlib.metadata.version("mcp")`).
- Python version and Platform details.
- The root path where FastMCP is installed.

The `--copy` flag allows users to quickly copy this information to the clipboard for bug reports using `pyperclip` and Rich capture features [fastmcp_slim/fastmcp/cli/cli.py:102-128]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:100-139]()

## Auto-Reload and URL Detection

The CLI includes utilities to improve the developer experience when targeting various server types:
- **URL Detection**: The `is_url` utility distinguishes between local file paths and remote endpoints (HTTP/HTTPS) [tests/cli/test_run.py:18-18]().
- **Reload Logic**: The `run_with_reload` function watches for file changes and restarts the server process [fastmcp_slim/fastmcp/cli/cli.py:20-20]().
- **Source Parsing**: `FileSystemSource` handles path parsing, including complex cases where filenames or entrypoints contain colons [fastmcp_slim/fastmcp/cli/cli.py:26-26](), [tests/cli/test_run.py:53-88]().

Sources: [fastmcp_slim/fastmcp/cli/cli.py:20-26](), [tests/cli/test_run.py:18-88]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-sdk-pages.json](docs/python-sdk-pages.json)
- [docs/python-sdk/fastmcp-apps-app.mdx](docs/python-sdk/fastmcp-apps-app.mdx)
- [docs/python-sdk/fastmcp-apps-file_upload.mdx](docs/python-sdk/fastmcp-apps-file_upload.mdx)
- [docs/python-sdk/fastmcp-apps-generative.mdx](docs/python-sdk/fastmcp-apps-generative.mdx)
- [docs/python-sdk/fastmcp-cli-cli.mdx](docs/python-sdk/fastmcp-cli-cli.mdx)
- [docs/python-sdk/fastmcp-cli-client.mdx](docs/python-sdk/fastmcp-cli-client.mdx)
- [docs/python-sdk/fastmcp-cli-deploy-state.mdx](docs/python-sdk/fastmcp-cli-deploy-state.mdx)
- [docs/python-sdk/fastmcp-cli-discovery.mdx](docs/python-sdk/fastmcp-cli-discovery.mdx)
- [docs/python-sdk/fastmcp-client-auth-client_credentials.mdx](docs/python-sdk/fastmcp-client-auth-client_credentials.mdx)
- [docs/python-sdk/fastmcp-client-auth-oauth.mdx](docs/python-sdk/fastmcp-client-auth-oauth.mdx)
- [fastmcp_slim/fastmcp/cli/discovery.py](fastmcp_slim/fastmcp/cli/discovery.py)
- [tests/cli/test_claude_code_precedence.py](tests/cli/test_claude_code_precedence.py)
- [tests/cli/test_discovery.py](tests/cli/test_discovery.py)

</details>



This page covers how to install FastMCP servers into MCP client applications (like Cursor, Claude Desktop, Claude Code, Gemini CLI, and Goose) and how to deploy servers for production use, including managed hosting via Prefect Horizon. FastMCP utilizes `uv` to manage isolated environments, ensuring that server dependencies do not conflict with the client application's environment.

## Purpose and Scope

Installation and deployment in FastMCP encompasses:
- Installing servers into MCP client applications with isolated environments.
- Preparing persistent environments for production use.
- Managing dependencies and Python versions via `uv`.
- Generating deployment configurations for different clients.
- Managed hosting and authentication via Prefect Horizon.

Sources: [tests/cli/test_install.py:5-7]()

## Installation Architecture

The installation system bridges local server code to isolated client environments through `uv`-based dependency management and client-specific integration patterns, translating natural language configuration into concrete code entities such as `UVEnvironment` and client installers.

Title: "FastMCP Installation Data Flow"
```mermaid
graph TB
    subgraph "Source_Entities"
        ServerFile["server.py"]
        FastMCPConfig["fastmcp.json"]
        Dependencies["--with / --with-editable"]
    end
    
    subgraph "Installation_Logic"
        InstallCLI["install_app"]
        ParseArgs["_parse_env_var()"]
        BuildEnv["UVEnvironment.build_command()"]
    end
    
    subgraph "Client_Integration_Code"
        CursorDeeplink["generate_cursor_deeplink()"]
        ClaudeDesktopConfig["update_config_file()"]
        ClaudeCodeCLI["install_claude_code()"]
        GeminiCLI["install_gemini_cli()"]
        GooseDeeplink["generate_goose_deeplink()"]
        MCPJson["install_mcp_json()"]
    end
    
    subgraph "Execution_Environment"
        UVRun["uv_run_subprocess"]
        FastMCPServer["FastMCP_Server_Instance"]
        ClientApp["Client_Application"]
    end
    
    ServerFile --> InstallCLI
    FastMCPConfig --> InstallCLI
    Dependencies --> InstallCLI
    
    InstallCLI --> ParseArgs
    ParseArgs --> BuildEnv
    
    BuildEnv --> CursorDeeplink
    BuildEnv --> ClaudeDesktopConfig
    BuildEnv --> ClaudeCodeCLI
    BuildEnv --> GeminiDeeplink[generate_gemini_deeplink()]
    BuildEnv --> GooseDeeplink
    BuildEnv --> MCPJson
    
    CursorDeeplink --> ClientApp
    ClaudeDesktopConfig --> ClientApp
    ClaudeCodeCLI --> ClientApp
    GeminiDeeplink --> ClientApp
    GooseDeeplink --> ClientApp
    
    ClientApp --> UVRun
    UVRun --> FastMCPServer
```

Sources: [tests/cli/test_install.py:5-7](), [fastmcp_slim/fastmcp/cli/install/cursor.py:11](), [fastmcp_slim/fastmcp/cli/install/claude_desktop.py:11](), [fastmcp_slim/fastmcp/cli/install/claude_code.py:11](), [fastmcp_slim/fastmcp/cli/install/gemini_cli.py:11](), [fastmcp_slim/fastmcp/cli/install/goose.py:11](), [fastmcp_slim/fastmcp/cli/install/mcp_json.py:7]()

## Client Installation Overview

The `fastmcp install` command installs servers into MCP client applications with complete environment isolation. All dependencies must be explicitly specified because clients run servers in isolated environments that don't have access to your local shell environment.

| Client | Installation Method | Configuration Location |
|--------|-------------------|----------------------|
| **Cursor** | Deeplink or direct write | `.cursor/mcp.json` (workspace) or `~/.cursor/mcp.json` [fastmcp_slim/fastmcp/cli/discovery.py:1] |
| **Claude Desktop** | Config file modification | `claude_desktop_config.json` (OS-specific) [fastmcp_slim/fastmcp/cli/discovery.py:149] |
| **Claude Code** | CLI command execution | Managed via `claude mcp add` [fastmcp_slim/fastmcp/cli/discovery.py:166] |
| **Gemini CLI** | Deeplink protocol | `~/.config/gemini/config.yaml` [fastmcp_slim/fastmcp/cli/discovery.py:77] |
| **Goose** | Deeplink protocol | `~/.config/goose/config.yaml` [fastmcp_slim/fastmcp/cli/discovery.py:1] |
| **MCP JSON** | JSON output | User-specified (stdout or clipboard) [fastmcp_slim/fastmcp/cli/discovery.py:1] |

Sources: [tests/cli/test_install.py:28-34](), [fastmcp_slim/fastmcp/cli/discovery.py:1-166]()

## Installation Command Pattern

All installation commands follow a consistent pattern using `UVEnvironment` to build isolated execution environments. The CLI handles the initial parsing of the server specification and environment variables.

Title: "Code Entity Mapping for Installation"
```mermaid
graph LR
    ServerSpec["FileSystemSource.path"]
    
    Options["UVEnvironment_Config<br/>dependencies<br/>python<br/>project<br/>env_vars"]
    
    ProcessCommonArgs["_parse_env_var()"]
    
    UVEnvironment["UVEnvironment<br/>build_command()"]
    
    Command["StdioMCPServer.command<br/>StdioMCPServer.args"]
    
    ClientIntegration["Client_Specific_Logic"]
    
    ServerSpec --> ProcessCommonArgs
    Options --> ProcessCommonArgs
    ProcessCommonArgs --> UVEnvironment
    UVEnvironment --> Command
    Command --> ClientIntegration
```

Sources: [tests/cli/test_install.py:46-53](), [fastmcp_slim/fastmcp/cli/cli.py:63-72]()

### Common Options

| Option | Flag | Purpose |
|--------|------|---------|
| Server Name | `--name` | Custom name for the server [tests/cli/test_install.py:53]() |
| Additional Packages | `--with` | Additional packages to install (can be used multiple times) [tests/cli/test_install.py:72]() |
| Editable Package | `--with-editable` | Directory to install in editable mode [fastmcp_slim/fastmcp/cli/cli.py:148-154]() |
| Environment Variables | `--env` | Environment variables in `KEY=VALUE` format [tests/cli/test_install.py:73]() |
| Python Version | `--python` | Python version to use (e.g., `3.10`, `3.11`) [tests/cli/test_install.py:92]() |
| Project Directory | `--project` | Run within the given project directory context [tests/cli/test_install.py:93]() |
| Requirements File | `--with-requirements`| Install dependencies from a file [tests/cli/test_install.py:94]() |

Sources: [tests/cli/test_install.py:55-94](), [fastmcp_slim/fastmcp/cli/cli.py:148-202]()

## Cursor Installation

Cursor installation supports two modes: global installation via a system deeplink and project-specific installation via workspace configuration.

### Deeplink-Based Installation
The command generates a `cursor://` URL containing the base64-encoded server configuration. This triggers Cursor's installation UI. The `generate_cursor_deeplink` function is responsible for creating this URL [fastmcp_slim/fastmcp/cli/install/cursor.py:11]().

### Workspace Installation
By default, FastMCP installs servers globally. You can use the `--workspace` flag to install to project-specific workspaces, which creates a `.cursor/mcp.json` file. The `install_cursor_workspace` function handles this [fastmcp_slim/fastmcp/cli/install/cursor.py:12]().

Sources: [fastmcp_slim/fastmcp/cli/install/cursor.py:11-12](), [tests/cli/test_cursor.py:21-47]()

## Claude Desktop Installation

Claude Desktop installation modifies the `claude_desktop_config.json` file. The configuration path varies by platform:

| Platform | Configuration Path |
|----------|-------------------|
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` [fastmcp_slim/fastmcp/cli/discovery.py:153-154] |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` [fastmcp_slim/fastmcp/cli/discovery.py:151-152] |

The `install_claude_desktop` function handles merging new configurations into the `mcpServers` key [fastmcp_slim/fastmcp/cli/install/claude_desktop.py:11](). It uses `uv run` to ensure isolation.

Sources: [fastmcp_slim/fastmcp/cli/install/claude_desktop.py:11](), [tests/cli/test_install.py:97-162](), [fastmcp_slim/fastmcp/cli/discovery.py:151-154]()

## Claude Code and Gemini CLI Installation

These integrations call the respective tool's built-in MCP management commands or generate deeplinks.

### Claude Code
FastMCP uses the `claude mcp add` command to register servers. The `install_claude_code` function executes this command [fastmcp_slim/fastmcp/cli/install/claude_code.py:11](). The CLI automatically finds the installation at `~/.claude/local/claude`.

### Gemini CLI
Gemini CLI uses a deeplink protocol (`gemini://`) to register servers. The `generate_gemini_deeplink` function creates this URL [fastmcp_slim/fastmcp/cli/install/gemini_cli.py:11]().

Sources: [fastmcp_slim/fastmcp/cli/install/claude_code.py:11](), [fastmcp_slim/fastmcp/cli/install/gemini_cli.py:11](), [tests/cli/test_install.py:40-96]()

## Goose Installation

Goose uses a deeplink protocol (`goose://`) to register extensions. FastMCP generates a command that uses `uvx` rather than `uv run` because Goose requires isolated execution environments managed by `uvx`. The `generate_goose_deeplink` function creates the deeplink [fastmcp_slim/fastmcp/cli/install/goose.py:11]().

Sources: [fastmcp_slim/fastmcp/cli/install/goose.py:11]()

## MCP JSON Generation

The `mcp-json` command generates the standard MCP configuration format. This is useful for manual configuration or for clients not directly supported by FastMCP's automated installers. The `install_mcp_json` function handles this generation [fastmcp_slim/fastmcp/cli/install/mcp_json.py:7]().

```bash
# Copy configuration to clipboard
fastmcp install mcp-json server.py --name "My Server" --copy
```

The CLI supports copying the resulting JSON directly to the clipboard using the `--copy` flag.

Sources: [fastmcp_slim/fastmcp/cli/install/mcp_json.py:7]()

## Managed Deployment: Prefect Horizon

Prefect Horizon is the managed hosting platform for FastMCP servers. It provides managed hosting, authentication, access control, and a registry of MCP capabilities.

### Horizon Architecture
Horizon is organized into four pillars:
1.  **Deploy**: Managed hosting with CI/CD and monitoring.
2.  **Registry**: Central catalog of MCP servers.
3.  **Gateway**: RBAC and audit logs.
4.  **Agents**: Permissioned chat interface.

Sources: [docs/deployment/prefect-horizon.mdx:18-23]()

### CLI Commands for Horizon
The FastMCP CLI provides top-level commands for interacting with Prefect Horizon:
- `fastmcp login`: Authenticates the user with Prefect Horizon using a device authorization flow [fastmcp_slim/fastmcp/cli/deploy/command.py:25]().
- `fastmcp whoami`: Displays information about the currently authenticated user [fastmcp_slim/fastmcp/cli/deploy/command.py:25]().
- `fastmcp logout`: Revokes the current Horizon API key and removes local credentials [fastmcp_slim/fastmcp/cli/deploy/command.py:25]().

These commands are implemented in `fastmcp.cli.deploy.command` [fastmcp_slim/fastmcp/cli/deploy/command.py:25]().

Sources: [fastmcp_slim/fastmcp/cli/deploy/command.py:25](), [tests/cli/test_cli.py:39-52](), [docs/cli/overview.mdx:31-33]()

### Device Authorization Workflow
The CLI uses a device authorization flow to authenticate with Horizon. This is managed by the `authorize_device` function [fastmcp_slim/fastmcp/cli/deploy/authentication.py:77-86](), which polls the server until the user completes the verification [fastmcp_slim/fastmcp/cli/deploy/authentication.py:32-38]().

Title: "Horizon Device Authorization Sequence"
```mermaid
sequenceDiagram
    participant CLI as "FastMCP CLI"
    participant HC as "HorizonClient"
    participant HS as "Horizon Server"
    participant B as "Web Browser"

    CLI->>HC: authorize_device()
    HC->>HS: create_device_authorization()
    HS-->>HC: DeviceAuthorization (device_code, verification_uri)
    HC->>B: Open verification_uri
    Note over B: User approves request
    loop Polling
        CLI->>HC: poll_device_authorization()
        HC->>HS: exchange_device_authorization(device_code)
        HS-->>HC: Token (or pending)
    end
    HC-->>CLI: SecretStr (Access Token)
```

Sources: [fastmcp_slim/fastmcp/cli/deploy/authentication.py:32-101](), [fastmcp_slim/fastmcp/cli/deploy/horizon_client.py:13-17]()

### Credential and State Management
Credentials are persisted locally using the `CredentialStore` [fastmcp_slim/fastmcp/cli/deploy/credentials.py:22](). On POSIX systems, file permissions are restricted to `0o600` (read/write by owner only) [tests/cli/deploy/test_credentials.py:57](). On Windows, ACLs are modified to restrict access to the current user [fastmcp_slim/fastmcp/cli/deploy/state.py:100-109]().

The `ConfigurationStore` persists non-secret settings like the `api_origin` [fastmcp_slim/fastmcp/cli/deploy/configuration.py:30-31](). If the `api_origin` is changed, the `CredentialStore` is automatically cleared to prevent token leakage [fastmcp_slim/fastmcp/cli/deploy/configuration.py:65-67]().

Sources: [fastmcp_slim/fastmcp/cli/deploy/credentials.py:22-25](), [fastmcp_slim/fastmcp/cli/deploy/configuration.py:30-68](), [tests/cli/deploy/test_credentials.py:51-71](), [fastmcp_slim/fastmcp/cli/deploy/state.py:100-109]()

## Installation Security

FastMCP implements safeguards to prevent command injection during the installation process:
-   **Server Name Validation**: `validate_server_name` restricts names to safe characters [fastmcp_slim/fastmcp/cli/install/shared.py:32-43]().
-   **State File Integrity**: `read_state` and `write_state` handle atomic file operations to prevent corruption [fastmcp_slim/fastmcp/cli/deploy/state.py:15]().
-   **Credential Revocation**: `revoke_and_clear_credential` ensures that tokens are invalidated both locally and on the Horizon server [fastmcp_slim/fastmcp/cli/deploy/credentials.py:25]().
-   **URL Encoding**: `generate_cursor_deeplink` properly URL-encodes server names and configuration to prevent injection vulnerabilities [tests/cli/test_cursor.py:122-163]().

Sources: [fastmcp_slim/fastmcp/cli/install/shared.py:32-43](), [fastmcp_slim/fastmcp/cli/deploy/state.py:15](), [fastmcp_slim/fastmcp/cli/deploy/credentials.py:25](), [tests/cli/test_cursor.py:122-163]()

---

# Page: Other CLI Commands

# Other CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/cli/client.py](fastmcp_slim/fastmcp/cli/client.py)
- [tests/cli/test_content_json.py](tests/cli/test_content_json.py)

</details>



This page documents utility CLI commands that provide management, inspection, and configuration capabilities beyond the primary server execution and development workflows. These commands leverage the underlying `Client` and `MCPServerConfig` infrastructure [fastmcp_slim/fastmcp/cli/client.py:59-144]().

For server execution commands, see [Running Servers](5.2). For development tools, see [Development Tools](5.3). For installation commands, see [Installation and Deployment](5.4).

## Command Categories

The FastMCP CLI includes several utility command groups implemented using `cyclopts` and accessible via the main `fastmcp` entry point. 

The following diagram maps natural language commands to their underlying code entity implementations across the subsystem:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLVersion["fastmcp version"]
        NLList["fastmcp list"]
        NLCall["fastmcp call"]
        NLJson["fastmcp mcp-json"]
        NLGen["fastmcp generate-cli"]
    end

    subgraph "Code Entity Space"
        ConsoleEntity["rich.console.Console"]
        ClientEntity["fastmcp.client.client.Client"]
        ResolveSpec["fastmcp.cli.client.resolve_server_spec"]
        StdioServer["fastmcp.mcp_config.StdioMCPServer"]
        CycloptsApp["cyclopts.App"]
    end

    NLVersion --> ConsoleEntity
    NLList --> ResolveSpec
    NLList --> ClientEntity
    NLCall --> ResolveSpec
    NLCall --> ClientEntity
    NLJson --> StdioServer
    NLGen --> CycloptsApp
```
Sources: `[fastmcp_slim/fastmcp/cli/client.py:59-144]()`, `[fastmcp_slim/fastmcp/cli/run.py:125-138]()`

## Version Command

The `version` command displays diagnostic information for FastMCP, the MCP protocol, Python environment, and host platform. It gathers system metadata using `platform` and `importlib.metadata`, retrieving package versions and runtime paths.

When the `--copy` flag is used, the command captures plain text output via `console.capture()` and copies it to the system clipboard using `pyperclip` while stripping ANSI escape codes, ensuring a clean format for bug reports and documentation.

Sources: `[docs/cli/overview.mdx:34]()`

## Client Query Commands

FastMCP provides CLI-based client operations that allow users to interact with servers directly without writing custom Python client scripts.

### list Command

The `fastmcp list` command connects to an MCP server and displays its available tools, resources, and prompts. It uses `resolve_server_spec` to interpret target inputs—such as URLs, Python files, or named configurations—and instantiates a `Client` to query component catalogs [fastmcp_slim/fastmcp/cli/client.py:59-144]().

```bash
fastmcp list http://localhost:8000/mcp
fastmcp list server.py
fastmcp list weather
```

Sources: `[fastmcp_slim/fastmcp/cli/client.py:59-144]()`

### call Command

The `fastmcp call` command invokes a specific tool on a target server, passing key-value arguments or raw JSON payloads from the command line [tests/cli/test_client_commands.py:27](). Argument values are automatically coerced to match the target tool's JSON schema types before execution.

```bash
fastmcp call http://localhost:8000/mcp get_forecast city=London
fastmcp call weather get_forecast --input-json '{"city": "London"}'
```

Sources: `[tests/cli/test_client_commands.py:27]()`, `[tests/cli/test_client_commands.py:146-147]()`

## Configuration Utilities

### mcp-json Command

The `fastmcp mcp-json` command generates standard MCP configuration JSON fragments for host integrations such as Claude Desktop or Cursor. It populates `StdioMCPServer` models and leverages environment parsing utilities (`parse_env_var`) to handle key-value settings [fastmcp_slim/fastmcp/cli/install/shared.py:166-174]() as well as `uv` environment structures [fastmcp_slim/fastmcp/cli/install/claude_code.py:110-123]().

```bash
fastmcp mcp-json my_server.py --name "My Local Server" --with "pandas" --env "API_KEY=123"
```

Sources: `[fastmcp_slim/fastmcp/cli/install/shared.py:166-174]()`, `[fastmcp_slim/fastmcp/cli/install/claude_code.py:110-123]()`

## generate-cli Command

The `fastmcp generate-cli` command creates standalone Python CLI scripts from remote or local MCP servers. For complete details on schema-to-cyclopts code generation, transport serialization, flag disambiguation, and agentic `SKILL.md` output, see [generate-cli Scaffolding](5.5.1).

Sources: `[fastmcp_slim/fastmcp/cli/generate.py:17]()`, `[fastmcp_slim/fastmcp/cli/generate.py:69-105]()`

---

# Page: generate-cli Scaffolding

# generate-cli Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli/generate-cli.mdx](docs/cli/generate-cli.mdx)
- [docs/python-sdk/fastmcp-cli-generate.mdx](docs/python-sdk/fastmcp-cli-generate.mdx)
- [docs/python-sdk/fastmcp-mcp_config.mdx](docs/python-sdk/fastmcp-mcp_config.mdx)
- [fastmcp_slim/fastmcp/cli/generate.py](fastmcp_slim/fastmcp/cli/generate.py)
- [tests/cli/test_generate_cli.py](tests/cli/test_generate_cli.py)
- [tests/cli/test_generate_cli_arguments.py](tests/cli/test_generate_cli_arguments.py)
- [tests/cli/test_generate_cli_help.py](tests/cli/test_generate_cli_help.py)
- [tests/cli/test_generate_cli_tool_names.py](tests/cli/test_generate_cli_tool_names.py)

</details>



## Purpose and Scope

This page provides a deep technical dive into the `fastmcp generate-cli` command subsystem implemented in `fastmcp.cli.generate`. It examines how MCP server schemas are introspected, translated into typed Python command structures using the [cyclopts](https://cyclopts.readthedocs.io/) framework, how client transports and authentication states are serialized into executable Python expressions, how flag disambiguation and argument parsing handle complex structures, and how agent-compatible `SKILL.md` files are produced.

Sources: `fastmcp_slim/fastmcp/cli/generate.py:1-194` [fastmcp_slim/fastmcp/cli/generate.py:1-194](), `docs/python-sdk/fastmcp-cli-generate.mdx:1-68` [docs/python-sdk/fastmcp-cli-generate.mdx:1-67]()

---

## 1. Schema-to-Cyclopts Code Generation

The generation subsystem introspects an MCP server to retrieve its tool schemas via `client.list_tools()`. Each tool's JSON Schema `input_schema` is mapped into Python type annotations and `cyclopts.Parameter` definitions so that command-line options carry accurate type constraints, help text, and defaults.

### Type Mapping Logic
The core conversion functions `_is_simple_type`, `_is_simple_array`, and `_schema_to_python_type` determine whether a parameter can be mapped directly to a primitive Python CLI flag or requires JSON parsing [fastmcp_slim/fastmcp/cli/generate.py:35-111]().

* **Simple Types**: JSON Schema types `string`, `integer`, `number`, `boolean`, and `null` map directly to `str`, `int`, `float`, `bool`, and `None` [fastmcp_slim/fastmcp/cli/generate.py:35-107](). Union types (e.g., `["string", "null"]`) are converted to union annotations such as `str | None` [tests/cli/test_generate_cli.py:82-86]().
* **Simple Arrays**: Arrays where `items` conform to a simple type are mapped to `list[str]`, `list[int]`, `list[float]`, or `list[bool]`, enabling repeatable CLI flags [fastmcp_slim/fastmcp/cli/generate.py:47-73]().
* **Complex Types**: Objects, nested arrays, or unconstrained structures fall back to `str` with a flag indicating that JSON parsing is required at runtime [fastmcp_slim/fastmcp/cli/generate.py:109-111]().

```mermaid
graph TD
  A["MCPToolSchema"] --> B["_schema_to_python_type"]
  B --> C{"Is Simple Type?"}
  C -- "Yes" --> D["Map to str, int, float, bool"]
  C -- "No" --> E{"Is Simple Array?"}
  E -- "Yes" --> F["Map to list[T]"]
  E -- "No" --> G["Fallback to str with JSON Parsing"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
```

Sources: `fastmcp_slim/fastmcp/cli/generate.py:35-111` [fastmcp_slim/fastmcp/cli/generate.py:35-111](), `tests/cli/test_generate_cli.py:31-87` [tests/cli/test_generate_cli.py:31-87]()

---

## 2. Transport Serialization

When `fastmcp generate-cli` runs, it resolves the target server spec into a concrete connection transport. The generated script must be a standalone client that connects dynamically on invocation. Therefore, the resolved transport instance is serialized back into a Python expression string via `serialize_transport` and `_serialize_auth` [fastmcp_slim/fastmcp/cli/generate.py:128-192]().

### Serialization Rules by Transport Type
* **String URLs**: Emitted directly as quoted string literals [fastmcp_slim/fastmcp/cli/generate.py:154-155]().
* **StdioTransport**: Serializes `command`, `args`, `env`, and `cwd` attributes into an instantiation expression `StdioTransport(command=..., args=...)` [fastmcp_slim/fastmcp/cli/generate.py:157-165]().
* **StreamableHttpTransport / SSETransport**: Serializes the `url`, `headers`, `auth`, and timeout parameters [fastmcp_slim/fastmcp/cli/generate.py:167-184]().
* **Authentication (`_serialize_auth`)**: Supports standard `BearerAuth` token extraction and the `"oauth"` flag shorthand. Custom `httpx2.Auth` subclasses raise a `ValueError` to prevent silent credential dropping [fastmcp_slim/fastmcp/cli/generate.py:128-142]().

```mermaid
graph TD
  A["ClientTransport"] --> B["serialize_transport"]
  B --> C{"Transport Subclass"}
  C -- "str / URL" --> D["Return URL Literal"]
  C -- "StdioTransport" --> E["Format StdioTransport(command, args, env, cwd)"]
  C -- "StreamableHttpTransport / SSETransport" --> F["Format Http/SSETransport(url, headers, auth)"]
  F --> G["_serialize_auth"]
  G --> H{"Auth Type"}
  H -- "OAuth" --> I["Return 'oauth'"]
  H -- "BearerAuth" --> J["Return Token String"]
  H -- "Custom Auth" --> K["Raise ValueError"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
  style H fill:#none,stroke:#333,stroke-width:2px
  style I fill:#none,stroke:#333,stroke-width:2px
  style J fill:#none,stroke:#333,stroke-width:2px
  style K fill:#none,stroke:#333,stroke-width:2px
```

Sources: `fastmcp_slim/fastmcp/cli/generate.py:128-192` [fastmcp_slim/fastmcp/cli/generate.py:128-192](), `tests/cli/test_generate_cli.py:118-144` [tests/cli/test_generate_cli.py:118-144]()

---

## 3. Flag Disambiguation and Argument Mapping

Generated CLI commands must cleanly map tool parameters to command-line flags without naming collisions or loss of help descriptions.

* **Identifier Sanitization**: Tool and parameter names containing hyphens, spaces, or dots are converted into valid Python identifiers (e.g., `get-forecast` becomes `get_forecast`) [tests/cli/test_generate_cli.py:93-111]().
* **Help Text Preservation**: Field descriptions from Pydantic models or tool schemas are preserved as string literals within `cyclopts.Parameter(help=...)`, correctly retaining line endings, quotes, and international characters [tests/cli/test_generate_cli_help.py:13-140]().
* **JSON Parameter Differentiation**: For complex parameters that accept JSON strings, passing literal `null` parses correctly as `None`, while omitting the optional flag preserves default values or omission semantics [tests/cli/test_generate_cli_arguments.py:30-82]().

Sources: `tests/cli/test_generate_cli.py:93-111` [tests/cli/test_generate_cli.py:93-111](), `tests/cli/test_generate_cli_help.py:13-140` [tests/cli/test_generate_cli_help.py:13-140](), `tests/cli/test_generate_cli_arguments.py:30-82` [tests/cli/test_generate_cli_arguments.py:30-82]()

---

## 4. SKILL.md Generation for Agents

Alongside the executable CLI script, `generate_cli_command` produces a `SKILL.md` file via `generate_skill_content` [docs/python-sdk/fastmcp-cli-generate.mdx:37-58](). 

The `SKILL.md` acts as a native skill catalog for AI agents (such as Claude Code). It embeds:
* Precise invocation syntax for every tool subcommand.
* Exact parameter flags, expected types, and schema descriptions.
* Instructions on how to execute the script using `python cli.py` or via package runners like `uv run`.

This allows agents to invoke server capabilities without performing trial-and-error discovery calls or parsing `--help` output at runtime.

Sources: `docs/python-sdk/fastmcp-cli-generate.mdx:37-58` [docs/python-sdk/fastmcp-cli-generate.mdx:37-58](), `docs/cli/generate-cli.mdx:88-97` [docs/cli/generate-cli.mdx:88-97]()

---

## 5. Command Orchestration & Data Flow

The end-to-end execution of `fastmcp generate-cli` follows a strict pipeline from server resolution to script and skill emission.

```mermaid
graph TD
  A["ServerSpec String"] --> B["resolve_server_spec"]
  B --> C["Client Connection Context"]
  C --> D["client.list_tools()"]
  D --> E["generate_cli_script"]
  E --> F["serialize_transport"]
  E --> G["_schema_to_python_type"]
  F --> H["Emit Python Script"]
  G --> H
  C --> I["generate_skill_content"]
  I --> J["Emit SKILL.md"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style B fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
  style D fill:#none,stroke:#333,stroke-width:2px
  style E fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
  style H fill:#none,stroke:#333,stroke-width:2px
  style I fill:#none,stroke:#333,stroke-width:2px
  style J fill:#none,stroke:#333,stroke-width:2px
```

Sources: `docs/python-sdk/fastmcp-cli-generate.mdx:47-67` [docs/python-sdk/fastmcp-cli-generate.mdx:47-67](), `docs/cli/generate-cli.mdx:16-30` [docs/cli/generate-cli.mdx:16-30]()

---

# Page: fastmcp-remote Bridge

# fastmcp-remote Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-fastmcp-remote.yml](.github/workflows/publish-fastmcp-remote.yml)
- [docs/clients/transports.mdx](docs/clients/transports.mdx)
- [fastmcp_slim/fastmcp/client/transports/config.py](fastmcp_slim/fastmcp/client/transports/config.py)
- [fastmcp_slim/fastmcp/client/transports/stdio.py](fastmcp_slim/fastmcp/client/transports/stdio.py)
- [tests/client/client/test_session.py](tests/client/client/test_session.py)
- [tests/client/test_stdio.py](tests/client/test_stdio.py)
- [tests/client/test_stdio_session_kwargs.py](tests/client/test_stdio_session_kwargs.py)
- [tests/client/transports/test_config_tag_filters.py](tests/client/transports/test_config_tag_filters.py)

</details>



The `fastmcp-remote` bridge is a standalone Python package designed to act as a stdio-to-remote bridge for Model Context Protocol (MCP) servers. It allows MCP hosts that are limited to launching local processes via `stdio` (such as Claude Desktop or Cursor) to connect to remote MCP servers hosted over `HTTP` or `SSE` [fastmcp_remote/README.md:1-4]().

## Overview

While the core `fastmcp` CLI provides comprehensive development and deployment tools, `fastmcp-remote` is a specialized, lightweight executable focused strictly on the proxying use case [fastmcp_remote/README.md:18-19](). It builds a single `Client` for a remote URL and exposes it as a local stdio server using the `create_proxy` architecture [fastmcp_remote/fastmcp_remote/cli.py:25]().

### Key Capabilities
- **Transport Bridging**: Converts remote `HTTP`/`SSE` traffic into local `stdio` [docs/clients/fastmcp-remote.mdx:7-8]().
- **Automatic OAuth**: Handles browser-based OAuth flows for remote servers requiring authentication, storing tokens in a local file-based key-value store [fastmcp_remote/fastmcp_remote/cli.py:219-225]().
- **Header Injection**: Supports custom headers (e.g., `Authorization: Bearer <token>`) with environment variable expansion [fastmcp_remote/fastmcp_remote/cli.py:73-85]().
- **TLS Control**: Provides options for custom CA bundles or disabling certificate verification for internal/self-signed servers [fastmcp_remote/fastmcp_remote/cli.py:88-95]().
- **Tool Filtering**: Allows hiding specific tools using glob patterns via the `IgnoreTools` transform [fastmcp_remote/fastmcp_remote/cli.py:51-70]().

Sources: [docs/clients/fastmcp-remote.mdx:1-23](), [fastmcp_remote/fastmcp_remote/cli.py:1-50](), [fastmcp_remote/README.md:1-20]().

---

## Architecture and Data Flow

The bridge operates by wrapping a remote `Client` inside a proxy server created via `create_proxy()` [fastmcp_remote/fastmcp_remote/cli.py:25](). This proxy is "lazy": it does not connect to the upstream server until the local host initializes the bridge [docs/clients/fastmcp-remote.mdx:57-58]().

### Bridge Component Interaction

The following diagram illustrates how the `fastmcp-remote` CLI components translate to the underlying entities in the codebase, bridging natural language configurations and CLI arguments to concrete code classes and functions.

**Diagram: CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "fastmcp-remote CLI Space"
        A["RemoteConfig"] -- "parsed by" --> B["parse_args()"]
        B -- "passed to" --> C["build_transport()"]
        D["IgnoreTools"] -- "implements" --> E["Transform"]
    end

    subgraph "Code Entity Space"
        C -- "returns" --> F["StreamableHttpTransport"]
        C -- "returns" --> G["SSETransport"]
        H["create_proxy()"] -- "wraps" --> I["Client"]
        I -- "uses" --> F
        I -- "uses" --> G
        J["FileTreeStore"] -- "provides" --> K["OAuth Storage"]
    end

    B -- "configures" --> H
    D -- "applied via" --> H
```
Sources: [fastmcp_remote/fastmcp_remote/cli.py:36-49](), [fastmcp_remote/fastmcp_remote/cli.py:185-187](), [fastmcp_remote/fastmcp_remote/cli.py:219-225](), [fastmcp_remote/fastmcp_remote/cli.py:25]().

### Data Flow: Request Proxying

When a request (e.g., a tool call) arrives via `stdio`, the proxy forwards it through the internal `Client` to the remote endpoint.

**Diagram: Proxy Request Flow**
```mermaid
sequenceDiagram
    participant Host as "MCP Host (e.g. Cursor)"
    participant Bridge as "fastmcp-remote (Proxy Server)"
    participant Transform as "IgnoreTools Transform"
    participant Remote as "Remote MCP Server (HTTP/SSE)"

    Host->>Bridge: stdio: tools/call (name="add")
    Bridge->>Transform: get_tool("add")
    alt is ignored
        Transform-->>Bridge: None
        Bridge-->>Host: Error: Tool not found
    else is allowed
        Transform-->>Bridge: Tool metadata
        Bridge->>Remote: HTTP POST: /tools/call
        Remote-->>Bridge: ToolResult
        Bridge-->>Host: stdio: JSON-RPC Response
    end
```
Sources: [fastmcp_remote/fastmcp_remote/cli.py:51-70](), [docs/clients/fastmcp-remote.mdx:57-58]().

---

## Implementation Details

### Tool Filtering with Transforms
The bridge implements a custom `Transform` called `IgnoreTools` to allow users to exclude specific tools from the remote server based on glob patterns [fastmcp_remote/fastmcp_remote/cli.py:51-53]().

| Method | Description |
| :--- | :--- |
| `list_tools` | Filters the sequence of tools returned by the remote server using `fnmatch` patterns [fastmcp_remote/fastmcp_remote/cli.py:58-59](). |
| `get_tool` | Intercepts individual tool requests; returns `None` if the name matches a pattern, preventing execution [fastmcp_remote/fastmcp_remote/cli.py:61-70](). |

### Header Expansion and Parsing
The `parse_header` function handles the conversion of CLI strings (format `Name: Value`) into dictionary entries. It specifically supports environment variable expansion using `ENV_VAR_PATTERN` (`\$\{([A-Za-z_][A-Za-z0-9_]*)\}`) [fastmcp_remote/fastmcp_remote/cli.py:32](), [fastmcp_remote/fastmcp_remote/cli.py:73-85](). This allows dynamic header values, for example, `Authorization:${AUTH_HEADER}` [docs/clients/fastmcp-remote.mdx:99-100]().

### Storage Isolation
OAuth tokens are isolated using a digest of a "resource" identifier. If no `--resource` is provided, a default directory is used. If one is provided, a SHA-256 hash of the identifier determines the sub-path [fastmcp_remote/fastmcp_remote/cli.py:98-106](). The base directory for storage can be configured via the `FASTMCP_REMOTE_CONFIG_DIR` environment variable [fastmcp_remote/fastmcp_remote/cli.py:100-101]().

Sources: [fastmcp_remote/fastmcp_remote/cli.py:32-106](), [tests/cli/test_fastmcp_remote.py:22-51]().

---

## Configuration and Security

### Authentication Modes
The bridge supports two explicit authentication modes and an automatic default:
1. **OAuth**: The default for HTTPS URLs. It utilizes a browser-based flow and stores tokens in `~/.fastmcp/remote` [fastmcp_remote/fastmcp_remote/cli.py:219-225](), [docs/clients/fastmcp-remote.mdx:59-60](). The callback port, host, and timeout can be configured via CLI arguments [fastmcp_remote/fastmcp_remote/cli.py:137-154]().
2. **Bearer Token / Custom**: Users can provide an `Authorization` header. If an `Authorization` header is detected, OAuth is disabled by default unless `--auth oauth` is explicitly provided [tests/cli/test_fastmcp_remote.py:87-128]().
3. **None**: Explicitly disabled via `--auth none` for unauthenticated development servers [fastmcp_remote/fastmcp_remote/cli.py:138]().

### TLS/SSL Verification
The `parse_verify` function interprets the `--verify` flag:
- **Boolean**: Strings like `false`, `no`, `off` disable verification [fastmcp_remote/fastmcp_remote/cli.py:88-95]().
- **Path**: Any other string is treated as a path to a CA bundle file [fastmcp_remote/fastmcp_remote/cli.py:95]().
By default, verification is enabled. The `SSL_CERT_FILE` environment variable is also respected by OpenSSL [docs/clients/fastmcp-remote.mdx:130-133]().

### CLI Arguments Summary

| Option | Role |
| :--- | :--- |
| `url` | The remote MCP endpoint (must be `http` or `https`) [fastmcp_remote/fastmcp_remote/cli.py:190-191](). |
| `callback_port` | Optional OAuth callback port. Defaults to an available local port [fastmcp_remote/fastmcp_remote/cli.py:117-121](). |
| `--transport` | Selects between `http` (Streamable) and `sse` [fastmcp_remote/fastmcp_remote/cli.py:122-126](). |
| `--header` | Adds custom headers; supports `${VAR}` expansion [fastmcp_remote/fastmcp_remote/cli.py:128-133](). |
| `--auth` | Explicitly sets authentication mode to `oauth` or `none` [fastmcp_remote/fastmcp_remote/cli.py:135-140](). |
| `--resource` | Isolates OAuth token storage for a named remote resource [fastmcp_remote/fastmcp_remote/cli.py:141-144](). |
| `--host` | Sets the OAuth callback hostname. Defaults to `localhost` [fastmcp_remote/fastmcp_remote/cli.py:146-149](). |
| `--auth-timeout` | Sets the timeout for the OAuth callback in seconds [fastmcp_remote/fastmcp_remote/cli.py:151-154](). |
| `--ignore-tool` | Glob pattern for hiding remote tools [fastmcp_remote/fastmcp_remote/cli.py:156-160](). |
| `--verify` | Path to CA bundle or `false` to skip TLS checks [fastmcp_remote/fastmcp_remote/cli.py:162-171](). |
| `--debug` | Enables debug logging [fastmcp_remote/fastmcp_remote/cli.py:174-177](). |
| `--silent` | Suppresses non-critical logs [fastmcp_remote/fastmcp_remote/cli.py:178-181](). |

Sources: [fastmcp_remote/fastmcp_remote/cli.py:109-182](), [docs/clients/fastmcp-remote.mdx:158-169]().

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/more/settings.mdx](docs/more/settings.mdx)

</details>



This page provides a high-level overview of FastMCP's configuration subsystems, covering global settings that control framework execution and canonical MCP configuration formats for single and multi-server deployments. 

For deep technical details, refer to the child pages:
- [Settings and Environment](#6.1)
- [MCPServerConfig](#6.2)
- [MCPConfig (Multi-Server)](#6.3)
- [Environment Management with uv](#6.4)

## Configuration Architecture

FastMCP separates configuration into two distinct subsystems: a global framework settings mechanism powered by `pydantic-settings`, and a structural server orchestration format handled by `MCPConfig`. 

Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Global Configuration"
        EnvVars["EnvironmentVariables"] -- "Overrides" --> SettingsClass["Settings"]
        SettingsFile["DotEnvFile"] -- "Loads from" --> SettingsClass
    end
    
    subgraph "Server Configuration"
        ConfigFile["MCPJsonConfig"] -- "Parses into" --> MCPConfigClass["MCPConfig"]
        MCPConfigClass -- "Defines" --> ServerTypes["StdioMCPServer"]
    end
    
    subgraph "Runtime Components"
        FastMCPServer["FastMCP"]
        CLICommands["CLI"]
        Client["Client"]
    end
    
    SettingsClass -- "Configures" --> FastMCPServer
    SettingsClass -- "Configures" --> CLICommands
    SettingsClass -- "Configures" --> Client
    
    MCPConfigClass -- "Used by" --> ServerTypes
    ServerTypes -- "Used by" --> CLICommands
    ServerTypes -- "Used by" --> Client
    MCPConfigClass -- "Used by" --> FastMCPServer
```

**Sources:** [fastmcp_slim/fastmcp/settings.py:34-44](), [fastmcp_slim/fastmcp/mcp_config.py:1-23]()

---

## Global Settings and Environment

The global settings system utilizes `pydantic-settings` to load configurations from process environment variables (prefixed with `FASTMCP_`) and `.env` files [fastmcp_slim/fastmcp/settings.py:34-44](). These configurations control core behaviors such as logging levels, transport bindings, timeout parameters, and telemetry flags.

For details on configuration loading order, environment variable tables, and framework defaults, see [Settings and Environment](#6.1).

**Sources:** [fastmcp_slim/fastmcp/settings.py:34-44](), [fastmcp_slim/fastmcp/settings.py:72-191]()

---

## Single-Server Configuration (MCPServerConfig)

Single-server configurations define how individual MCP servers are launched, supplying execution commands, arguments, environment variables, and transport overrides. This structure mirrors the canonical schema used by hosts such as Claude Desktop and Cursor [fastmcp_slim/fastmcp/mcp_config.py:179-195]().

Title: Configuration Entity Mapping
```mermaid
graph LR
    subgraph "Configuration Entities"
        MCPConfig["MCPConfig"]
        StdioMCPServer["StdioMCPServer"]
        RemoteMCPServer["RemoteMCPServer"]
        TransformingStdioMCPServer["TransformingStdioMCPServer"]
        TransformingRemoteMCPServer["TransformingRemoteMCPServer"]
    end
    
    subgraph "Client Transports"
        StdioTransport["StdioTransport"]
        SSETransport["SSETransport"]
        StreamableHttpTransport["StreamableHttpTransport"]
        FastMCPTransport["FastMCPTransport"]
    end
    
    StdioMCPServer -- "to_transport()" --> StdioTransport
    RemoteMCPServer -- "to_transport()" --> SSETransport
    RemoteMCPServer -- "to_transport()" --> StreamableHttpTransport
    TransformingStdioMCPServer -- "to_transport()" --> FastMCPTransport
    TransformingRemoteMCPServer -- "to_transport()" --> FastMCPTransport
```

For complete field documentation and schema specifications, see [MCPServerConfig](#6.2).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:179-195](), [fastmcp_slim/fastmcp/mcp_config.py:221-255]()

---

## Multi-Server Orchestration (MCPConfig)

Multi-server configurations allow operators to orchestrate multiple independent MCP endpoints through unified mapping schemas [fastmcp_slim/fastmcp/mcp_config.py:276-285](). The configuration supports `TransformingStdioMCPServer` and `TransformingRemoteMCPServer` classes, which wrap transport streams inside a proxy layer to apply namespace collision checks, tag filters, and runtime tool transformations [fastmcp_slim/fastmcp/mcp_config.py:85-100]().

For orchestration patterns, proxy forwarding limitations, and tool transformations, see [MCPConfig (Multi-Server)](#6.3).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:85-100](), [fastmcp_slim/fastmcp/mcp_config.py:276-285]()

---

## Environment Management with uv

FastMCP includes built-in support for the `uv` package manager, allowing server processes to execute within isolated environments via `uv run` or `uvx` commands [fastmcp_slim/fastmcp/mcp_config.py:186-191](). This integration handles dependency resolution and subprocess management automatically without manual virtual environment provisioning.

For details on virtual environment setup, subprocess isolation, and caching strategies, see [Environment Management with uv](#6.4).

**Sources:** [fastmcp_slim/fastmcp/mcp_config.py:14-16](), [fastmcp_slim/fastmcp/mcp_config.py:186-191]()

---

# Page: Settings and Environment

# Settings and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/more/settings.mdx](docs/more/settings.mdx)

</details>



This page documents FastMCP's global settings system, including the `Settings` class, environment variable configuration, and global configuration options that apply across all FastMCP servers and clients. For server-specific configuration including source loading and deployment options, see [MCPServerConfig](6.2). For multi-server orchestration configuration, see [MCPConfig (Multi-Server)](6.3).

## Settings System Overview

FastMCP uses a global settings object powered by `pydantic-settings` that provides type-safe configuration through environment variables and `.env` files [docs/more/settings.mdx:7-8](). Settings are loaded once at module import time and control behavior across all FastMCP servers and clients in the process. The `Settings` class in `fastmcp_slim/fastmcp/settings.py` defines the schema and default values [fastmcp_slim/fastmcp/settings.py:34-213]().

Title: Settings Loading and Distribution
```mermaid
graph TB
    subgraph "Settings Loading (Import Time)"
        EnvFile["'.env' File<br/>(FASTMCP_ENV_FILE)"]
        EnvVars["Environment Variables<br/>(FASTMCP_* prefix)"]
        Defaults["Default Values<br/>(fastmcp_slim/fastmcp/settings.py)"]
    end
    
    subgraph "Settings Classes"
        Settings["Settings<br/>(BaseSettings)"]
    end
    
    subgraph "Global Instance"
        GlobalSettings["fastmcp.settings<br/>(singleton)"]
    end
    
    subgraph "Configuration Methods"
        GetSet["get_setting()<br/>set_setting()"]
        DirectAccess["Direct attribute access"]
    end
    
    subgraph "Used By"
        Server["FastMCP Server"]
        Client["FastMCP Client"]
        CLI["CLI Commands"]
        Logging["Logging System"]
        Telemetry["Telemetry System"]
    end
    
    EnvFile --> Settings
    EnvVars --> Settings
    Defaults --> Settings
    
    Settings --> GlobalSettings
    
    GlobalSettings --> GetSet
    GlobalSettings --> DirectAccess
    
    GlobalSettings --> Server
    GlobalSettings --> Client
    GlobalSettings --> CLI
    GlobalSettings --> Logging
    GlobalSettings --> Telemetry
```

**Sources:** [docs/more/settings.mdx:7-18](), [fastmcp_slim/fastmcp/settings.py:1-44](), [fastmcp_slim/fastmcp/settings.py:37-43]()

## Settings Class Structure

The `Settings` class is the primary configuration entity. It uses Pydantic's `BaseSettings` for automatic environment variable parsing and validation [fastmcp_slim/fastmcp/settings.py:34-44]().

Title: Settings Class Diagram
```mermaid
classDiagram
    class BaseSettings {
        <<pydantic_settings>>
    }
    
    class Settings {
        +Path home
        +bool test_mode
        +bool log_enabled
        +str log_level
        +bool enable_rich_logging
        +bool enable_rich_tracebacks
        +str transport
        +str host
        +int port
        +str telemetry_mode
        +bool mask_error_details
        +bool strict_input_validation
        +bool deprecation_warnings
        +get_setting(attr: str) Any
        +set_setting(attr: str, value: Any) None
    }
    
    BaseSettings <|-- Settings
```

The `Settings` class provides helper methods for dynamic access:
* `get_setting(attr)`: Retrieves a setting, supporting nested attributes via double-underscore `__` [fastmcp_slim/fastmcp/settings.py:46-57]().
* `set_setting(attr, value)`: Updates a setting dynamically [fastmcp_slim/fastmcp/settings.py:59-70]().

**Sources:** [fastmcp_slim/fastmcp/settings.py:34-213](), [docs/more/settings.mdx:7-8]()

## Environment Variables

Environment variables follow a consistent naming convention with the `FASTMCP_` prefix [fastmcp_slim/fastmcp/settings.py:38](). Nested settings use double underscores (`__`) as delimiters [fastmcp_slim/fastmcp/settings.py:41]().

Title: Environment Variable Mapping
```mermaid
graph LR
    subgraph "Environment Variables"
        TopLevel["FASTMCP_LOG_LEVEL<br/>FASTMCP_TRANSPORT<br/>FASTMCP_TELEMETRY_MODE"]
        Paths["FASTMCP_SSE_PATH<br/>FASTMCP_MESSAGE_PATH<br/>FASTMCP_STREAMABLE_HTTP_PATH"]
        HTTPProtection["FASTMCP_HTTP_HOST_ORIGIN_PROTECTION<br/>FASTMCP_HTTP_ALLOWED_HOSTS<br/>FASTMCP_HTTP_ALLOWED_ORIGINS"]
        HTTPSession["FASTMCP_HTTP_SESSION_IDLE_TIMEOUT"]
    end
    
    subgraph "Code Entity Space (Settings Class)"
        Direct["Settings.log_level<br/>Settings.transport<br/>Settings.telemetry_mode"]
        HTTPAttrs["Settings.sse_path<br/>Settings.message_path<br/>Settings.streamable_http_path"]
        HTTPProtectionAttrs["Settings.http_host_origin_protection<br/>Settings.http_allowed_hosts<br/>Settings.http_allowed_origins"]
        HTTPSessionAttrs["Settings.http_session_idle_timeout"]
    end
    
    TopLevel --> Direct
    Paths --> HTTPAttrs
    HTTPProtection --> HTTPProtectionAttrs
    HTTPSession --> HTTPSessionAttrs
```

**Sources:** [fastmcp_slim/fastmcp/settings.py:38](), [fastmcp_slim/fastmcp/settings.py:41]()

### Standard Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `FASTMCP_LOG_LEVEL` | `Literal` | `INFO` | Log level for FastMCP's own output [fastmcp_slim/fastmcp/settings.py:77](). |
| `FASTMCP_LOG_ENABLED` | `bool` | `true` | Enable or disable FastMCP logging [fastmcp_slim/fastmcp/settings.py:76](). |
| `FASTMCP_TELEMETRY_MODE` | `Literal` | `native` | Controls OpenTelemetry instrumentation mode [fastmcp_slim/fastmcp/settings.py:154-177](). |
| `FASTMCP_TRANSPORT` | `Literal` | `stdio` | Default transport protocol [fastmcp_slim/fastmcp/settings.py:194](). |
| `FASTMCP_HOST` | `str` | `127.0.0.1` | Host to bind to for HTTP transports [fastmcp_slim/fastmcp/settings.py:197](). |
| `FASTMCP_PORT` | `int` | `8000` | Port to bind to for HTTP transports [fastmcp_slim/fastmcp/settings.py:198](). |
| `FASTMCP_MASK_ERROR_DETAILS` | `bool` | `false` | Mask error details before sending to clients [fastmcp_slim/fastmcp/settings.py:205](). |
| `FASTMCP_MCP_CAMELCASE_COMPAT` | `bool` | `true` | Bridge legacy camelCase reads on MCP SDK objects to snake_case [fastmcp_slim/fastmcp/settings.py:123-137](). |
| `FASTMCP_HTTP_HOST_ORIGIN_PROTECTION` | `bool \| "auto"` | `false` | Validate `Host` and browser `Origin` headers for Streamable HTTP and SSE requests [docs/more/settings.mdx:46](). |
| `FASTMCP_HTTP_ALLOWED_HOSTS` | `list[str] \| null` | `null` | Additional trusted hostnames when Host and Origin protection is enabled [docs/more/settings.mdx:47](). |
| `FASTMCP_HTTP_ALLOWED_ORIGINS` | `list[str] \| null` | `null` | Browser origins trusted when Host and Origin protection is enabled [docs/more/settings.mdx:48](). |
| `FASTMCP_HTTP_SESSION_IDLE_TIMEOUT` | `float \| "auto" \| "none"` | `"auto"` | Seconds a stateful Streamable HTTP session may remain idle before termination [docs/more/settings.mdx:49](). |

**Sources:** [fastmcp_slim/fastmcp/settings.py:72-213](), [docs/more/settings.mdx:20-81]()

## Core Settings Categories

### Telemetry Configuration

FastMCP introduces native OpenTelemetry instrumentation. The `telemetry_mode` setting controls how spans are emitted [docs/servers/telemetry.mdx:24-34]().

*   **`native`**: Emits FastMCP spans and propagates trace context via `_meta` [fastmcp_slim/fastmcp/settings.py:161-164]().
*   **`propagation_only`**: Suppresses FastMCP's own spans but still extracts/attaches trace context from inbound requests [fastmcp_slim/fastmcp/settings.py:165-169]().
*   **`off`**: Fully disables instrumentation and context propagation [fastmcp_slim/fastmcp/settings.py:170-173]().

Title: Telemetry Mode Logic
```mermaid
graph TD
    subgraph "Settings Class"
        TM["Settings.telemetry_mode"]
    end
    
    subgraph "fastmcp_slim/fastmcp/telemetry.py"
        GTracer["get_tracer()"]
        InjCtx["inject_trace_context()"]
    end
    
    TM -- "native" --> GTracer
    TM -- "native" --> InjCtx
    TM -- "propagation_only" --> InjCtx
    TM -- "propagation_only" --> NoSpans["No Spans Emitted"]
    TM -- "off" --> Transparent["Fully Transparent"]
```

**Sources:** [fastmcp_slim/fastmcp/settings.py:154-177](), [fastmcp_slim/fastmcp/telemetry.py:86-100](), [docs/servers/telemetry.mdx:24-39]()

### Logging Configuration

FastMCP logging behavior is governed by the `Settings` class. It supports both standard Python logging and `rich` formatting [fastmcp_slim/fastmcp/settings.py:86-96](). 

*   `enable_rich_logging`: Uses rich formatting for console output [fastmcp_slim/fastmcp/settings.py:86]().
*   `enable_rich_tracebacks`: Uses rich for error tracebacks [fastmcp_slim/fastmcp/settings.py:98]().
*   `deprecation_warnings`: Whether to show FastMCP deprecation warnings [fastmcp_slim/fastmcp/settings.py:109-121]().

**Sources:** [fastmcp_slim/fastmcp/settings.py:76-137](), [docs/more/settings.mdx:20-31]()

### Transport & HTTP Settings

These settings control the default behavior of servers when establishing HTTP or SSE connections [docs/more/settings.mdx:32-50]().

| Setting | Default | Behavior |
|---------|---------|----------|
| `sse_path` | `/sse` | Path for SSE endpoint [fastmcp_slim/fastmcp/settings.py:199](). |
| `message_path` | `/messages/` | Path for SSE message endpoint [fastmcp_slim/fastmcp/settings.py:200](). |
| `streamable_http_path` | `/mcp` | Path for Streamable HTTP endpoint [fastmcp_slim/fastmcp/settings.py:201](). |
| `client_init_timeout` | `None` | Timeout for the client initialization handshake [fastmcp_slim/fastmcp/settings.py:179-184](). |
| `stateless_http` | `false` | Enable stateless HTTP mode (new transport per request) [docs/more/settings.mdx:44](). |
| `http_host_origin_protection` | `false` | Controls validation of `Host` and `Origin` headers for HTTP requests [docs/more/settings.mdx:46](). Can be `true`, `false`, or `"auto"` [fastmcp_slim/fastmcp/server/http.py:40](). When `"auto"`, it protects localhost-bound servers and explicit host/origin allowlists [docs/more/settings.mdx:46]().
| `http_allowed_hosts` | `null` | A list of trusted hostnames for `Host` header validation [docs/more/settings.mdx:47]().
| `http_allowed_origins` | `null` | A list of trusted browser origins for `Origin` header validation [docs/more/settings.mdx:48]().
| `http_session_idle_timeout` | `"auto"` | Configures the idle timeout for stateful Streamable HTTP sessions [docs/more/settings.mdx:49](). `"auto"` uses the MCP SDK's default (30 minutes in SDK 2.2), a positive number overrides it, and `none` disables it [docs/more/settings.mdx:49]().

The `http_host_origin_protection` setting is crucial for security, especially when deploying servers remotely. It acts as a request guard against DNS rebinding attacks [docs/deployment/http.mdx:106](). When enabled, `allowed_hosts` and `allowed_origins` specify which hosts and origins are permitted to connect [docs/deployment/http.mdx:118-120]().

Title: HTTP Host/Origin Protection Flow
```mermaid
graph TD
    ClientRequest["Client HTTP Request"] --> HostHeader["Host Header"]
    ClientRequest --> OriginHeader["Origin Header"]

    subgraph "FastMCP Server"
        HTTPApp["ASGI Application<br/>(mcp.http_app())"]
        HostOriginGuardMiddleware["HostOriginGuardMiddleware"]
        SettingsCheck["Settings.http_host_origin_protection"]
        AllowedHostsCheck["Settings.http_allowed_hosts"]
        AllowedOriginsCheck["Settings.http_allowed_origins"]
    end

    HostHeader --> HostOriginGuardMiddleware
    OriginHeader --> HostOriginGuardMiddleware
    SettingsCheck --> HostOriginGuardMiddleware
    AllowedHostsCheck --> HostOriginGuardMiddleware
    AllowedOriginsCheck --> HostOriginGuardMiddleware

    HostOriginGuardMiddleware -- "Valid Host/Origin" --> MCPProcessing["MCP Session Handling"]
    HostOriginGuardMiddleware -- "Invalid Host/Origin" --> HTTP400["HTTP 400 Bad Request"]
```

**Sources:** [fastmcp_slim/fastmcp/settings.py:179-202](), [docs/more/settings.mdx:32-50](), [docs/deployment/http.mdx:106-148](), [fastmcp_slim/fastmcp/server/http.py:40](), [tests/test_settings.py:7-22](), [tests/server/http/test_http_auth_middleware.py:59-64]()

### Error Handling and Validation

FastMCP provides toggles for strictness in input handling and error reporting:
*   **Input Validation**: `strict_input_validation` (default `false`) controls whether compatible inputs are coerced (e.g., string `"10"` to integer `10`) [fastmcp_slim/fastmcp/settings.py:211-213]().
*   **Error Masking**: `mask_error_details` (default `false`) restricts client-visible errors to those explicitly raised as `ToolError`, `ResourceError`, or `PromptError` [fastmcp_slim/fastmcp/settings.py:205-210]().

**Sources:** [fastmcp_slim/fastmcp/settings.py:205-213](), [docs/more/settings.mdx:52-59]()

---

# Page: MCPServerConfig

# MCPServerConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/run-pytest/action.yml](.github/actions/run-pytest/action.yml)
- [.github/actions/setup-gitleaks/action.yml](.github/actions/setup-gitleaks/action.yml)
- [.github/actions/setup-uv/action.yml](.github/actions/setup-uv/action.yml)
- [.github/workflows/update-config-schema.yml](.github/workflows/update-config-schema.yml)
- [.github/workflows/update-sdk-docs.yml](.github/workflows/update-sdk-docs.yml)
- [README.md](README.md)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)
- [renovate.json](renovate.json)

</details>



## Purpose and Scope

`MCPServerConfig` is FastMCP's declarative configuration format for defining individual FastMCP servers using JSON files (typically `fastmcp.json`). It separates server configuration into three independent concerns: **source** (where the code lives), **environment** (dependency management), and **deployment** (runtime settings). This configuration format is used by the `fastmcp run`, `fastmcp dev inspector`, `fastmcp install`, and `fastmcp inspect` commands to provide a consistent execution environment across different platforms.
Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:1-6]()

For information about the standard MCP multi-server configuration format used by clients like Claude Desktop, see [6.3. MCPConfig (Multi-Server)]().

Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:1-6]()

## Configuration Structure

`MCPServerConfig` organizes server configuration into three distinct sections, each responsible for a different aspect of server deployment. The implementation uses Pydantic `BaseModel` to ensure validation.
Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:134-139]()

### Code Entity Space to System Space

The following diagram maps the Pydantic models in the codebase to the logical configuration sections they represent, bridging natural language system concepts to code entities.

**Configuration Model Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        MCPServerConfigModel["MCPServerConfig"]
        SourceTypeModel["SourceType"]
        EnvironmentTypeModel["EnvironmentType"]
        DeploymentModel["Deployment"]
    end

    subgraph "System Configuration Space"
        SourceConfig["Source Configuration"]
        EnvironmentConfig["Environment Configuration"]
        DeploymentConfig["Deployment Configuration"]
    end

    MCPServerConfigModel --> SourceTypeModel
    MCPServerConfigModel --> EnvironmentTypeModel
    MCPServerConfigModel --> DeploymentModel

    SourceTypeModel --> SourceConfig
    EnvironmentTypeModel --> EnvironmentConfig
    DeploymentModel --> DeploymentConfig
```

Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:30-34](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:36-37](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:39-83](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:134-168]()

## Source and Environment Configuration

The configuration schema (defined in `fastmcp.json`) distinguishes between local filesystem sources and their execution environments.

### FileSystemSource
Specifies the location of the Python code and the entry point for the server.
- `path`: Path to the Python file containing the server.
- `entrypoint`: Name of server instance or factory function (a no-arg function that returns a FastMCP server).
Sources: [docs/public/schemas/fastmcp.json/latest.json:166-199]()

### UVEnvironment
Defines the isolated environment in which the server should run using the `uv` package manager.
- `python`: Python version constraint (e.g., "3.10", "3.11", "3.12").
- `dependencies`: Python packages to install with PEP 508 specifiers.
- `requirements`: Path to `requirements.txt` file.
- `project`: Path to a directory containing a `pyproject.toml`.
Sources: [docs/public/schemas/fastmcp.json/latest.json:200-280]()

Sources: [docs/public/schemas/fastmcp.json/latest.json:166-280]()

## Deployment Configuration

The deployment section defines how the server is exposed and its runtime constraints. The `Deployment` schema supports both local execution and network binding.
Sources: [docs/public/schemas/fastmcp.json/latest.json:3-165]()

The `Deployment` model includes the following fields:
- `transport`: Transport protocol to use (e.g., "stdio", "http", "sse", "streamable-http").
Sources: [docs/public/schemas/fastmcp.json/latest.json:6-24]()
- `host`: Host to bind to when using HTTP transport.
Sources: [docs/public/schemas/fastmcp.json/latest.json:25-42]()
- `port`: Port to bind to when using HTTP transport.
Sources: [docs/public/schemas/fastmcp.json/latest.json:43-59]()
- `path`: URL path for the server endpoint.
Sources: [docs/public/schemas/fastmcp.json/latest.json:61-77]()
- `log_level`: Log level for the server (e.g., "DEBUG", "INFO").
Sources: [docs/public/schemas/fastmcp.json/latest.json:79-97]()
- `cwd`: Working directory for the server process.
Sources: [docs/public/schemas/fastmcp.json/latest.json:99-115]()
- `env`: Environment variables to set when running the server. Supports interpolation with `${VAR_NAME}` syntax.
Sources: [docs/public/schemas/fastmcp.json/latest.json:117-138](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:99-103]()
- `args`: Arguments to pass to the server.
Sources: [docs/public/schemas/fastmcp.json/latest.json:139-161]()

The `Deployment` class provides the `apply_runtime_settings` method to set environment variables and change the working directory based on the configuration.
Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:85-111]()

**Runtime Settings Application**
```mermaid
graph TD
    ConfigLoaded["MCPServerConfigLoaded"]
    DeploymentConfig["DeploymentConfiguration"]
    ApplySettings["Deployment.apply_runtime_settings"]
    SetEnv["SetEnvironmentVariables"]
    ChangeCWD["ChangeWorkingDirectory"]

    ConfigLoaded --> DeploymentConfig
    DeploymentConfig --> ApplySettings
    ApplySettings --> SetEnv
    ApplySettings --> ChangeCWD

    subgraph "EnvironmentVariableInterpolation"
        EnvVarValue["ValueFromConfigEnv"]
        Interpolate["_interpolate_env_vars"]
        OSGetEnv["os.environ.get"]
        FinalValue["InterpolatedValue"]

        EnvVarValue --> Interpolate
        Interpolate --> OSGetEnv
        OSGetEnv --> FinalValue
        Interpolate --> FinalValue
    end

    SetEnv --> EnvVarValue
```

Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:85-131]()

## Published JSON Schema

The `MCPServerConfig` adheres to a published JSON schema, which provides IDE support and validation. The schema is located at `https://gofastmcp.com/public/schemas/fastmcp.json/v1.json`.
Sources: [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:26-27](), [fastmcp_slim/fastmcp/utilities/mcp_server_config/v1/mcp_server_config.py:142-146]()

An example `fastmcp.json` file might look like this:

```json
{
  "$schema": "https://gofastmcp.com/public/schemas/fastmcp.json/v1.json",
  "source": {
    "path": "server.py",
    "entrypoint": "mcp_app"
  },
  "environment": {
    "type": "uv",
    "python": "3.11",
    "dependencies": [
      "fastmcp>=4.0",
      "requests"
    ]
  },
  "deployment": {
    "transport": "http",
    "host": "0.0.0.0",
    "port": 8000,
    "log_level": "INFO",
    "env": {
      "API_KEY": "${MY_API_KEY}",
      "DEBUG_MODE": "false"
    }
  }
}
```
Sources: [docs/public/schemas/fastmcp.json/v1.json]()

---

# Page: MCPConfig (Multi-Server)

# MCPConfig (Multi-Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/transports.mdx](docs/clients/transports.mdx)
- [fastmcp_slim/fastmcp/client/transports/config.py](fastmcp_slim/fastmcp/client/transports/config.py)
- [fastmcp_slim/fastmcp/client/transports/stdio.py](fastmcp_slim/fastmcp/client/transports/stdio.py)
- [fastmcp_slim/fastmcp/mcp_config.py](fastmcp_slim/fastmcp/mcp_config.py)
- [tests/client/client/test_session.py](tests/client/client/test_session.py)
- [tests/client/test_stdio.py](tests/client/test_stdio.py)
- [tests/client/test_stdio_session_kwargs.py](tests/client/test_stdio_session_kwargs.py)
- [tests/client/transports/test_config_tag_filters.py](tests/client/transports/test_config_tag_filters.py)
- [tests/client/transports/test_oauth_transport_reuse.py](tests/client/transports/test_oauth_transport_reuse.py)

</details>



## Purpose and Scope

This page explains multi-server orchestration, namespacing, tag filters, and tool transformations using the `MCPConfig` system. `MCPConfig` provides a declarative configuration format for managing single or multiple Model Context Protocol (MCP) servers, unifying different transports (such as `StdioTransport`, `StreamableHttpTransport`, and `SSETransport`) under a single client session (`MCPConfigTransport`).

Sources: [fastmcp_slim/fastmcp/mcp_config.py:1-23](), [fastmcp_slim/fastmcp/client/transports/config.py:35-80]()

---

## Configuration Format Overview

`MCPConfig` uses a dictionary structure containing server definitions under the `mcpServers` key. Each server entry specifies its transport type, connection parameters, and optional transformation rules.

```json
{
  "mcpServers": {
    "server_name": {
      "command": "python",
      "args": ["server.py"],
      "tools": {...},
      "include_tags": ["tag1"],
      "exclude_tags": ["tag2"]
    }
  }
}
```

The configuration automatically wraps servers at the root level if no `mcpServers` key is present via `MCPConfig.from_dict()` or related class methods [fastmcp_slim/fastmcp/mcp_config.py:277-302]().

### Configuration Types Hierarchy

```mermaid
graph TD
    BaseConfig["MCPConfig"]
    CanonicalConfig["CanonicalMCPConfig"]
    
    ServerTypes["MCPServerTypes"]
    CanonicalTypes["CanonicalMCPServerTypes"]
    TransformTypes["TransformingMCPServerTypes"]
    
    StdioServer["StdioMCPServer"]
    RemoteServer["RemoteMCPServer"]
    TransformStdio["TransformingStdioMCPServer"]
    TransformRemote["TransformingRemoteMCPServer"]
    
    BaseConfig -->|"mcpServers: dict"| ServerTypes
    CanonicalConfig -->|"mcpServers: dict"| CanonicalTypes
    
    ServerTypes --> CanonicalTypes
    ServerTypes --> TransformTypes
    
    CanonicalTypes --> StdioServer
    CanonicalTypes --> RemoteServer
    
    TransformTypes --> TransformStdio
    TransformTypes --> TransformRemote
    
    TransformStdio -.-> StdioServer
    TransformRemote -.-> RemoteServer
    
    TransformStdio -.-> TransformMixin["_TransformingMCPServerMixin"]
    TransformRemote -.-> TransformMixin
```

Sources: [fastmcp_slim/fastmcp/mcp_config.py:156-274](), [fastmcp_slim/fastmcp/mcp_config.py:277-344]()

---

## Server Type Definitions

### StdioMCPServer

Represents servers that communicate via stdio subprocess transport. Defined in `fastmcp_slim/fastmcp/mcp_config.py`, it manages command execution, environment variables, and process lifecycle parameters [fastmcp_slim/fastmcp/mcp_config.py:185-224]().

| Field | Type | Description |
|-------|------|-------------|
| `command` | `str` | Executable command (required) |
| `args` | `list[str]` | Command arguments |
| `env` | `dict[str, Any]` | Environment variables |
| `cwd` | `str \| None` | Working directory |
| `timeout` | `int \| None` | Response timeout (milliseconds) |
| `keep_alive` | `bool \| None` | Process persistence between sessions |
| `description` | `str \| None` | Human-readable server description |

The `to_transport()` method creates a `StdioTransport` instance [fastmcp_slim/fastmcp/mcp_config.py:209-224]().

### RemoteMCPServer

Represents servers accessible via HTTP/SSE network transport [fastmcp_slim/fastmcp/mcp_config.py:227-264]().

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | Server endpoint (required) |
| `transport` | `Literal["http", "streamable-http", "sse"] \| None` | Transport type |
| `headers` | `dict[str, str]` | HTTP headers |
| `auth` | `str \| Literal["oauth"] \| httpx.Auth \| None` | Authentication config |
| `sse_read_timeout` | `timedelta \| int \| float \| None` | SSE read timeout |
| `timeout` | `int \| None` | Response timeout (milliseconds) |

Transport type is inferred from URL paths if not explicitly stated; paths containing `/sse` select SSE transport, while others default to HTTP [fastmcp_slim/fastmcp/mcp_config.py:56-74](), [fastmcp_slim/fastmcp/mcp_config.py:266-288]().

Sources: [fastmcp_slim/fastmcp/mcp_config.py:185-224](), [fastmcp_slim/fastmcp/mcp_config.py:227-289]()

---

## Transforming Server Types

Transforming server types extend base server types with `_TransformingMCPServerMixin`, allowing tool modifications without modifying downstream server code [fastmcp_slim/fastmcp/mcp_config.py:86-179]().

### Mixin Fields

| Field | Type | Description |
|-------|------|-------------|
| `tools` | `dict[str, ToolTransformConfig]` | Per-tool transformations |
| `include_tags` | `set[str] \| None` | Expose only tools matching these tags |
| `exclude_tags` | `set[str] \| None` | Hide tools matching these tags |

Model validators ensure that server configurations containing these fields are correctly parsed as transforming variants [fastmcp_slim/fastmcp/mcp_config.py:103-122]().

### Transform Implementation Flow

```mermaid
graph TB
    Config["TransformingStdioMCPServer"]
    
    ToServerMethod["_to_server_and_underlying_transport()"]
    BaseTransport["super().to_transport()"]
    
    CreateClient["Client(transport, mode='legacy')"]
    CreateProxy["create_proxy(client)"]
    
    ApplyTags["Apply include_tags/exclude_tags"]
    ApplyTransforms["Add ToolTransform"]
    
    WrappedServer["FastMCP proxy server"]
    FinalTransport["FastMCPTransport"]
    
    Config --> ToServerMethod
    ToServerMethod --> BaseTransport
    BaseTransport --> CreateClient
    CreateClient --> CreateProxy
    
    CreateProxy --> ApplyTags
    ApplyTags --> ApplyTransforms
    ApplyTransforms --> WrappedServer
    
    WrappedServer --> FinalTransport
    
    ToServerMethod -.-> WrappedServer
    ToServerMethod -.-> BaseTransport
```

Sources: [fastmcp_slim/fastmcp/mcp_config.py:86-179]()

---

## Multi-Server Orchestration

`MCPConfigTransport` manages multiple server connections by building a composite `FastMCP` instance where each backend server is mounted under a unique namespace prefix [fastmcp_slim/fastmcp/client/transports/config.py:35-133]().

### Namespace Prefixing Example

```python
# Configuration with two servers
config = {
    "mcpServers": {
        "math": {"command": "python", "args": ["math_server.py"]},
        "string": {"command": "python", "args": ["string_server.py"]}
    }
}

client = Client(config)
# Client sees: "math_add" and "string_add"
```

### MCPConfigTransport Architecture

```mermaid
graph TD
    ConfigDict["Config Dictionary"]
    MCPConfig["MCPConfig.from_dict()"]
    
    Transport["MCPConfigTransport"]
    
    CheckCount{"Server count?"}
    
    SinglePath["Single Server Path"]
    DirectTransport["Create direct StdioTransport or RemoteMCPServer"]
    
    MultiPath["Multi-Server Path"]
    CreateProxies["Create ProxyClient for each server"]
    
    ProxyServer["create_proxy(client) with namespace prefix"]
    
    MountAll["Mount all proxies to composite FastMCP"]
    CompositeTransport["FastMCPTransport wrapping composite"]
    
    ConfigDict --> MCPConfig
    MCPConfig --> Transport
    
    Transport --> CheckCount
    
    CheckCount -->|"1"| SinglePath
    SinglePath --> DirectTransport
    
    CheckCount -->|"> 1"| MultiPath
    MultiPath --> CreateProxies
    
    CreateProxies --> ProxyServer
    ProxyServer --> MountAll
    MountAll --> CompositeTransport
```

Sources: [fastmcp_slim/fastmcp/client/transports/config.py:35-176]()

---

## Tool Transformations in Configuration

The `tools` dictionary in a transforming server config maps original tool names to `ToolTransformConfig` options, enabling renaming, argument restructuring, and tagging updates [fastmcp_slim/fastmcp/mcp_config.py:76-85](), [fastmcp_slim/fastmcp/tools/tool_transform.py:22-22]().

```mermaid
graph LR
    OriginalTool["Original Tool<br/>fetch_user(user_id)"]
    
    TransformConfig["ToolTransformConfig<br/>name: get_user_data"]
    
    CreateTransform["ToolTransform()"]
    AddToProxy["proxy.add_transform()"]
    
    TransformedTool["Transformed Tool<br/>get_user_data(id)"]
    
    OriginalTool -.-> BackendServer["Backend Server"]
    TransformConfig --> CreateTransform
    CreateTransform --> AddToProxy
    AddToProxy --> TransformedTool
    
    BackendServer --> ProxyServer["Proxy Server"]
    ProxyServer --> AddToProxy
```

Sources: [fastmcp_slim/fastmcp/mcp_config.py:150-159](), [fastmcp_slim/fastmcp/tools/tool_transform.py:22-22]()

---

## Tag-Based Filtering

`include_tags` and `exclude_tags` filter components exposed by a server [fastmcp_slim/fastmcp/mcp_config.py:93-101](). They invoke `enable(tags=..., only=True)` and `disable(tags=...)` on the underlying proxy server [fastmcp_slim/fastmcp/mcp_config.py:151-154]().

| Configuration | Behavior |
|--------------|----------|
| `include_tags: ["public"]` | Exposes only components tagged with `public` [fastmcp_slim/fastmcp/mcp_config.py:93-96]() |
| `exclude_tags: ["private"]` | Hides components tagged with `private` [fastmcp_slim/fastmcp/mcp_config.py:98-101]() |

Sources: [fastmcp_slim/fastmcp/mcp_config.py:93-101](), [fastmcp_slim/fastmcp/mcp_config.py:151-154]()

---

## Protocol Era and Legacy Support

Multi-server composites managed by `MCPConfigTransport` force the legacy protocol era (`legacy_only = True`) to support the `initialize` handshake and server-initiated features (such as sampling and elicitation) across proxy boundaries [fastmcp_slim/fastmcp/client/transports/config.py:116-182]().

Sources: [fastmcp_slim/fastmcp/client/transports/config.py:116-182]()

---

## Keep-Alive Configuration

The `keep_alive` parameter on `StdioMCPServer` governs whether the subprocess persists across client connections (`True` by default for stdio) or terminates after each session (`False`) [fastmcp_slim/fastmcp/mcp_config.py:185-202]().

Sources: [fastmcp_slim/fastmcp/mcp_config.py:185-202]()

---

## Authentication Configuration

`RemoteMCPServer` handles authentication via the `auth` property [fastmcp_slim/fastmcp/mcp_config.py:227-234](). Supported modes include:
- `None`: Unauthenticated requests.
- `str`: Bearer token string.
- `"oauth"`: OAuth 2.1 authorization code flow with PKCE [tests/client/transports/test_oauth_transport_reuse.py:1-36]().
- `httpx.Auth`: Custom transport authentication handlers.

Sources: [fastmcp_slim/fastmcp/mcp_config.py:227-234](), [tests/client/transports/test_oauth_transport_reuse.py:1-36]()

---

## Configuration File Management

`MCPConfig` provides helper utilities for file and dictionary serialization [fastmcp_slim/fastmcp/mcp_config.py:277-372]():
- `MCPConfig.from_dict()` [fastmcp_slim/fastmcp/mcp_config.py:285-289]()
- `MCPConfig.from_file()` [fastmcp_slim/fastmcp/mcp_config.py:313-328]()
- `MCPConfig.write_to_file()` [fastmcp_slim/fastmcp/mcp_config.py:304-311]()

Sources: [fastmcp_slim/fastmcp/mcp_config.py:277-372]()

---

# Page: Environment Management with uv

# Environment Management with uv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/run-pytest/action.yml](.github/actions/run-pytest/action.yml)
- [.github/actions/setup-gitleaks/action.yml](.github/actions/setup-gitleaks/action.yml)
- [.github/actions/setup-uv/action.yml](.github/actions/setup-uv/action.yml)
- [.github/workflows/update-config-schema.yml](.github/workflows/update-config-schema.yml)
- [.github/workflows/update-sdk-docs.yml](.github/workflows/update-sdk-docs.yml)
- [renovate.json](renovate.json)

</details>



This page details FastMCP's integration with `uv`, covering environment configuration, dependency management, resolution strategies, composite GitHub actions, and subprocess isolation for testing and runtime execution.

Sources: [.github/actions/setup-uv/action.yml:1-35](), [.github/actions/run-pytest/action.yml:1-77]()

## Overview and Dependency Management

FastMCP leverages `uv` as its core package manager and resolver to ensure consistent, isolated, and high-performance Python environments. Dependency specifications are managed via `pyproject.toml` and locked via `uv.lock`, allowing composite actions and CI pipelines to perform fast environment synchronization (`uv sync`) across multiple Python versions.

Sources: [.github/actions/setup-uv/action.yml:1-35](), [.github/workflows/update-sdk-docs.yml:34-42]()

## Code Entity Relationship

The following diagram maps environment management components (such as GitHub composite actions and pytest test runners) to their underlying code structures and execution commands.

**Environment Management Entity Map**
```mermaid
classDiagram
    class "SetupUVAction" {
        +str python_version
        +str resolution
        +run_sync()
    }
    
    class "RunPytestAction" {
        +str test_type
        +run_pytest()
    }
    
    class "UvRunner" {
        +uv_sync()
        +uv_run()
    }
    
    SetupUVAction --> UvRunner : "invokes"
    RunPytestAction --> UvRunner : "invokes uv run --no-sync"
```

Sources: [.github/actions/setup-uv/action.yml:1-35](), [.github/actions/run-pytest/action.yml:22-77]()

## Resolution Strategies in Composite Actions

The `Setup UV Environment` composite action ([.github/actions/setup-uv/action.yml]()) accepts a `resolution` input which controls how `uv sync` resolves package graphs:

- **`locked`**: Enforces strict adherence to `uv.lock` via `uv sync --locked`.
- **`upgrade`**: Updates dependencies to their latest compatible versions using `uv sync --upgrade`.
- **Custom Resolution**: Passes arbitrary resolution constraints via `uv sync --resolution "$RESOLUTION"`.

Additionally, caching is enabled by default using `cache-dependency-glob: "uv.lock"`.

Sources: [.github/actions/setup-uv/action.yml:4-35]()

## Test Execution and Subprocess Isolation

During testing, FastMCP executes test suites through custom test runner actions ([.github/actions/run-pytest/action.yml]()). To prevent redundant environment synchronization inside already-provisioned CI environments, tests invoke `uv` with the `--no-sync` flag.

### Pytest Runner Flow

```mermaid
sequenceDiagram
    participant GH as "RunPytestAction"
    participant UV as "UvRunner"
    participant PT as "PytestProcess"
    
    GH->>UV: uv run --no-sync pytest --timeout=$TIMEOUT
    Note over UV: Bypasses environment sync
    UV->>PT: Executed with inline-snapshot & parallel flags
    PT-->>GH: Test Results
```

Sources: [.github/actions/run-pytest/action.yml:22-77]()

### Subprocess Markers and Platform Handling

- **Test Markers**: Pytest runs target specific markers (`unit`, `integration`, `client_process`, `conformance`) depending on input configuration.
- **Parallel Workers**: Non-serial tests leverage `pytest-xdist` with `auto` numprocesses, max processes caps, and worksteal distribution.
- **Windows Adjustments**: Windows runners scale timeouts automatically to prevent runner jitter from triggering false-positive failures in contended environments.

Sources: [.github/actions/run-pytest/action.yml:22-77]()

---

# Page: Advanced Topics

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

# Page: Server Composition and Mounting

# Server Composition and Mounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/composition.mdx](docs/servers/composition.mdx)
- [docs/servers/transforms/namespace.mdx](docs/servers/transforms/namespace.mdx)
- [fastmcp_slim/fastmcp/client/mixins/resources.py](fastmcp_slim/fastmcp/client/mixins/resources.py)
- [fastmcp_slim/fastmcp/server/transforms/namespace.py](fastmcp_slim/fastmcp/server/transforms/namespace.py)
- [tests/server/mount/test_resources.py](tests/server/mount/test_resources.py)
- [tests/server/providers/test_transforming_provider.py](tests/server/providers/test_transforming_provider.py)

</details>



This document explains how to combine multiple FastMCP servers into a unified server using the `mount()` method, how namespace prefixing prevents component name collisions, and the internal Provider pattern that enables live composition.

## Overview

The `mount()` method combines servers by establishing a live provider link between them. When you mount a server, all its components (tools, resources, prompts, templates) become immediately available through the parent server. This connection is dynamic: components added to the child server after mounting are automatically visible through the parent [docs/servers/composition.mdx:12-15](), [fastmcp_slim/fastmcp/server/server.py:405-419]().

**Sources:** [docs/servers/composition.mdx:1-15](), [fastmcp_slim/fastmcp/server/server.py:405-419]()

## Basic Mounting

The `FastMCP` class provides a `mount()` method that accepts another FastMCP instance and an optional namespace [fastmcp_slim/fastmcp/server/server.py:405-419]().

```python
from fastmcp import FastMCP

child = FastMCP("ChildServer")

@child.tool
def process_data(data: str) -> str:
    return f"Processed: {data}"

parent = FastMCP("ParentServer")
parent.mount(child)

# parent now serves process_data
```

Without a namespace, components are mounted with their original names. When a namespace is provided, components receive prefixes to prevent collisions [docs/servers/composition.mdx:108-133](), [tests/server/test_provider_extensions.py:137-144]().

**Sources:** [docs/servers/composition.mdx:16-35](), [fastmcp_slim/fastmcp/server/server.py:405-419](), [tests/server/test_provider_extensions.py:137-144]()

## The Provider Pattern

### Architecture

Server composition uses the Provider pattern. Each `FastMCP` instance uses an `AggregateProvider` to manage its component sources [fastmcp_slim/fastmcp/server/server.py:212-218](). When you call `mount()`, the child server is added to the parent's provider list. If the child is a `FastMCP` instance, it is automatically wrapped in a `FastMCPProvider` to ensure its middleware and lifecycle are handled correctly [fastmcp_slim/fastmcp/server/providers/aggregate.py:92-99](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:117-122]().

### Provider Aggregation Diagram

Title: "Provider Aggregation in Server Mounting"
```mermaid
graph TB
    subgraph ParentServer["FastMCP (Server)"]
        Aggregator["AggregateProvider"]
        LocalProvider["LocalProvider<br/>(direct registrations)"]
        ChildProvider1["_WrappedProvider: FastMCPProvider: ChildServer<br/>(namespace='api')"]
        ChildProvider2["_WrappedProvider: FastMCPProvider: ChildServer2<br/>(namespace='db')"]
    end
    
    subgraph ChildServer["FastMCP (mounted)"]
        ChildLocal["LocalProvider"]
        ChildComponents["Components:<br/>tools, resources, prompts"]
    end
    
    subgraph ChildServer2["FastMCP (mounted)"]
        Child2Local["LocalProvider"]
        Child2Components["Components"]
    end
    
    Aggregator -->|"aggregates"| LocalProvider
    Aggregator -->|"aggregates"| ChildProvider1
    Aggregator -->|"aggregates"| ChildProvider2
    
    ChildProvider1 -->|"proxies to"| ChildServer
    ChildProvider2 -->|"proxies to"| ChildServer2
    
    ChildServer --> ChildLocal
    ChildLocal --> ChildComponents
    
    ChildServer2 --> Child2Local
    Child2Local --> Child2Components
```
**Sources:** [fastmcp_slim/fastmcp/server/providers/aggregate.py:46-104](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:117-122]()

### Component Resolution

When a client requests components (e.g., `list_tools()`), the parent server queries its providers. `AggregateProvider` calls `list_tools()` on all registered providers in parallel using `gather()` [fastmcp_slim/fastmcp/server/providers/aggregate.py:174-180]().

Title: "Component Resolution Flow"
```mermaid
graph LR
    Client["Client Request<br/>list_tools()"]
    Server["FastMCP.list_tools()"]
    
    subgraph Aggregation["AggregateProvider.list_tools()"]
        Provider1["LocalProvider<br/>list_tools()"]
        Provider2["FastMCPProvider 1<br/>namespace='api'"]
        Provider3["FastMCPProvider 2<br/>namespace='db'"]
    end
    
    subgraph Processing["Post-Aggregation"]
        Transforms["Server Transforms"]
        Visibility["Visibility Filters"]
    end
    
    Client --> Server
    Server --> Aggregation
    
    Provider1 -->|"[tool1]"| Transforms
    Provider2 -->|"[api_tool2]"| Transforms
    Provider3 -->|"[db_tool3]"| Transforms
    
    Transforms --> Visibility
    Visibility -->|"Final List"| Client
```
**Sources:** [fastmcp_slim/fastmcp/server/providers/aggregate.py:174-180](), [fastmcp_slim/fastmcp/server/providers/base.py:184-187]()

## Namespacing

### Namespace Transforms

Namespaces are implemented using the `Namespace` transform [fastmcp_slim/fastmcp/server/providers/aggregate.py:30](). When a namespace is provided to `mount()`, the provider is wrapped using `wrap_transform(Namespace(namespace))` [fastmcp_slim/fastmcp/server/providers/aggregate.py:101-102](). This transform modifies component names and URIs as they flow through the provider [fastmcp_slim/fastmcp/server/providers/base.py:148-150](), [tests/server/providers/test_catalog_tool_names.py:46-47]().

| Component Type | Original | With `namespace="api"` |
|----------------|----------|------------------------|
| Tool | `get_data` | `api_get_data` |
| Prompt | `analyze` | `api_analyze` |
| Resource | `data://config` | `data://api/config` |
| Template | `files://{path}` | `files://api/{path}` |

**Sources:** [docs/servers/composition.mdx:136-144](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:101-102](), [tests/server/providers/test_catalog_tool_names.py:46-47]()

### Collision Handling

When multiple providers supply components with the same name, the `AggregateProvider` resolves the conflict by selecting the highest version [fastmcp_slim/fastmcp/server/providers/aggregate.py:142-165](). It also emits warnings when the same MCP identity (calculated via `FastMCPComponent.key`) is returned by more than one provider to surface composition mistakes [fastmcp_slim/fastmcp/server/providers/aggregate.py:109-140](). If no versions are specified, the provider registered first wins [docs/servers/composition.mdx:223-242]().

**Sources:** [docs/servers/composition.mdx:219-243](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:142-165](), [fastmcp_slim/fastmcp/utilities/components.py:53-54]()

## Mounting External Servers

### Proxy Architecture

To mount external servers (HTTP, STDIO, etc.), FastMCP uses `create_proxy()` to generate a proxy server instance [docs/servers/composition.mdx:39-43](). This proxy wraps a `fastmcp.Client` and implements the `Provider` interface via `FastMCPProvider`, allowing it to be mounted like a local server [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:117-122](). When components are executed, `FastMCPProvider` component classes (like `FastMCPProviderTool`) delegate execution back to the wrapped server's `call_tool` or `read_resource` methods [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:42-101]().

Title: "Proxy Provider Architecture"
```mermaid
graph TB
    ParentServer["FastMCP<br/>(Parent)"]
    ProxyProvider["FastMCPProvider<br/>(Provider)"]
    Client["Client<br/>(fastmcp.Client)"]
    Transport["ClientTransport<br/>(HTTP/Stdio)"]
    ExternalServer["External MCP Server"]
    
    ParentServer -->|"mount()"| ProxyProvider
    ProxyProvider -->|"delegates to"| Client
    Client -->|"manages"| Transport
    Transport -->|"connects"| ExternalServer
    
    subgraph "Provider Methods"
        ListTools["_list_tools()"]
        GetTool["_get_tool()"]
    end
    
    ProxyProvider --> ListTools
    ProxyProvider --> GetTool
    
    ListTools -.->|"client.list_tools()"| Client
    GetTool -.->|"client.get_tool()"| Client
```
**Sources:** [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:117-122](), [docs/servers/composition.mdx:37-52](), [fastmcp_slim/fastmcp/server/providers/fastmcp_provider.py:42-142]()

## Live Composition

Mounting creates a live link. Because `AggregateProvider` holds references to the `Provider` instances (including other `FastMCP` servers), it always queries the current state of those providers [fastmcp_slim/fastmcp/server/providers/aggregate.py:174-180](). Components added to a child server after `mount()` is called are immediately visible through the parent's `list_tools()` or `get_tool()` calls [docs/servers/composition.mdx:146-159](), [tests/server/test_provider_extensions.py:154-165]() (example with `child.add_extension`).

**Sources:** [docs/servers/composition.mdx:146-159](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:174-180](), [tests/server/test_provider_extensions.py:154-165]()

## Protocol Extensions

When a local FastMCP server is mounted, its provider-bundled extensions are propagated to the parent. Extensions that opt into automatic registration (`auto_register = True`) provide the parent with the necessary capabilities and request methods. Explicitly configuring an extension on the parent allows setting its behavior for all mounted providers [docs/servers/composition.mdx:161-169]().

Extensions are entered in registration order, and their lifespans are managed by the root server in a runtime tree. A mounted child server defers to the root's extension lifespan, ensuring shared infrastructure (like a task queue backend) is owned by the root and accessed through context inheritance [fastmcp_slim/fastmcp/server/mixins/lifespan.py:88-96](). The `_extension_runtime` context manager in `Provider` and `AggregateProvider` ensures that extension requirements are validated across the composition hierarchy [fastmcp_slim/fastmcp/server/providers/base.py:110-118](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:110-126]().

Title: "Extension Propagation in Server Composition"
```mermaid
graph TD
    RootServer["FastMCP (Root)"]
    MountedServer["FastMCP (Mounted Child)"]
    AggregateProvider["AggregateProvider (Root)"]
    FastMCPProvider["FastMCPProvider (Wraps MountedChild)"]
    BundledExtension["BundledExtension (from MountedChild)"]
    RootExtensionInstance["BundledExtension Instance (on Root)"]

    RootServer -- "mount(MountedServer)" --> AggregateProvider
    AggregateProvider -- "add_provider(FastMCPProvider)" --> FastMCPProvider
    FastMCPProvider -- "required_extensions()" --> BundledExtension
    RootServer -- "registers" --> RootExtensionInstance
    RootExtensionInstance -- "bound to" --> RootServer
    
    subgraph ExtensionLifespan
        RootServer -- "enters _extensions_lifespan()" --> RootExtensionInstance
        RootExtensionInstance -- "starts shared infrastructure" --> SharedResource["Shared Resource (e.g., Docket)"]
        MountedServer -- "defers to root's lifespan" --> SharedResource
    end

    style RootServer fill:#f9f,stroke:#333,stroke-width:2px
    style MountedServer fill:#bbf,stroke:#333,stroke-width:2px
    style BundledExtension fill:#ccf,stroke:#333,stroke-width:1px
    style RootExtensionInstance fill:#ccf,stroke:#333,stroke-width:1px
```
**Sources:** [docs/servers/composition.mdx:161-169](), [fastmcp_slim/fastmcp/server/mixins/lifespan.py:88-96](), [fastmcp_slim/fastmcp/server/providers/base.py:110-118](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:110-126](), [fastmcp_slim/fastmcp/server/mixins/extensions.py:28-45](), [fastmcp_slim/fastmcp/server/extensions.py:77-82]()

## Transform Application

Transforms cascade through the mounting hierarchy. A component from a mounted server undergoes:
1. **Provider-level transforms**: (e.g., the `Namespace` transform applied during `mount`) [fastmcp_slim/fastmcp/server/providers/base.py:148-150]().
2. **Server-level transforms**: Global transforms applied to the `FastMCP` instance.
3. **Session-level transforms**: Dynamic transforms applied based on the current MCP session.

Tag filters applied to the parent server apply recursively to all mounted components [docs/servers/composition.mdx:170-184]().

**Sources:** [fastmcp_slim/fastmcp/server/providers/base.py:148-150](), [docs/servers/composition.mdx:170-184]()

## Performance Considerations

### Latency

Since `AggregateProvider` uses `asyncio.gather()`, the latency of a parent server operation is equal to the latency of its slowest provider [fastmcp_slim/fastmcp/server/providers/aggregate.py:176-179]().
- **Local registrations**: Near-zero latency.
- **Mounted HTTP servers**: Network round-trip latency (typically 300-400ms) [docs/servers/composition.mdx:186-190]().
- **Mounted Subprocesses**: IPC latency and interpreter startup time (~0.7s for Python) [docs/servers/composition.mdx:195-202]().

**Sources:** [docs/servers/composition.mdx:186-202](), [fastmcp_slim/fastmcp/server/providers/aggregate.py:174-180]()

## Custom HTTP Routes

Custom routes defined with `@server.custom_route()` are collected from mounted servers [fastmcp_slim/fastmcp/server/server.py:415-419](). These are aggregated into the parent's route management and served when the parent server is run as an HTTP application [docs/servers/composition.mdx:203-224](). Note that custom route paths are **not** namespaced by the `mount(namespace=...)` parameter [docs/servers/composition.mdx:216-217]().

**Sources:** [docs/servers/composition.mdx:203-224](), [fastmcp_slim/fastmcp/server/server.py:415-419]()

---

# Page: Proxy Servers

# Proxy Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/providers/proxy.py](fastmcp_slim/fastmcp/server/providers/proxy.py)
- [fastmcp_slim/fastmcp/skills/_proxy.py](fastmcp_slim/fastmcp/skills/_proxy.py)
- [tests/server/providers/proxy/test_cache_refresh_races.py](tests/server/providers/proxy/test_cache_refresh_races.py)
- [tests/server/providers/proxy/test_skills.py](tests/server/providers/proxy/test_skills.py)

</details>



This page details the proxy pattern in FastMCP, focusing on how proxy servers wrap remote MCP servers, manage session isolation, handle cache refresh race conditions, and forward metadata and protocol features. The proxy system is primarily implemented in `fastmcp.server.providers.proxy` [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6]().

Sources: [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6]()

---

## Architecture and `ProxyProvider`

The proxy architecture relies on `ProxyProvider`, a `Provider` implementation that queries components from a remote MCP client factory and wraps them in specialized proxy component classes (`ProxyTool`, `ProxyResource`, `ProxyTemplate`, and `ProxyPrompt`) [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6]().

### System Architecture: Code Entity Space

```mermaid
graph TB
    subgraph "Proxy_Server_Code_Entities"
        NodeFastMCPProxy["class FastMCPProxy"]
        NodeProxyProvider["class ProxyProvider"]
        NodeForwardingClientSession["class _ForwardingClientSession"]
        
        NodeFastMCPProxy -->|"contains"| NodeProxyProvider
        NodeProxyProvider -->|"uses"| NodeForwardingClientSession
    end
    
    subgraph "Component_Forwarding"
        NodeProxyTool["ProxyTool"]
        NodeProxyResource["ProxyResource"]
        NodeProxyPrompt["ProxyPrompt"]
        
        NodeProxyProvider -->|"discovers & wraps"| NodeProxyTool
        NodeProxyProvider -->|"discovers & wraps"| NodeProxyResource
        NodeProxyProvider -->|"discovers & wraps"| NodeProxyPrompt
    end
    
    subgraph "Remote_Backend"
        NodeClient["class Client"]
        NodeClientSession["class ClientSession"]
        
        NodeProxyTool -->|"calls"| NodeClient
        NodeProxyResource -->|"reads via"| NodeClient
        NodeProxyPrompt -->|"renders via"| NodeClient
        NodeClient -->|"session"| NodeClientSession
    end
```

**Sources:** [fastmcp_slim/fastmcp/server/providers/proxy.py:1-6](), [fastmcp_slim/fastmcp/server/providers/proxy.py:85-100]()

---

## Session Isolation and Client Wrapping

Proxies wrap an upstream MCP client using a client factory (`ClientFactoryT`) [fastmcp_slim/fastmcp/server/providers/proxy.py:81-82](). 

`create_proxy()` provides session isolation by default. Each request to the proxy spawns its own isolated backend session. To prevent the proxy from prematurely policing or raising errors on backend output schemas (leaving that responsibility to the end client), proxies configure backend connections with `_ForwardingClientSession` [fastmcp_slim/fastmcp/server/providers/proxy.py:85-100]().

```python
class _ForwardingClientSession(ClientSession):
    async def validate_tool_result(
        self, name: str, result: mcp_types.CallToolResult
    ) -> None:
        return None
```
*(See implementation in [fastmcp_slim/fastmcp/server/providers/proxy.py:85-100]())*

The default transport options (`PROXY_TRANSPORT_OPTIONS`) apply this session class and enable incoming header forwarding [fastmcp_slim/fastmcp/server/providers/proxy.py:104-107]():
```python
PROXY_TRANSPORT_OPTIONS = TransportOptions(
    session_class=_ForwardingClientSession,
    forward_incoming_headers=True,
)
```

Sources: [fastmcp_slim/fastmcp/server/providers/proxy.py:81-107]()

---

## Cache Refresh Races and Concurrency Control

`ProxyProvider` caches discovered tools, resources, templates, and prompts to avoid querying the remote backend on every request. When concurrent requests trigger cache refreshes, race conditions can occur where an older backend listing completes *after* a newer listing, potentially overwriting fresh data with stale components.

FastMCP guards against cache refresh races by ensuring that an older listing cannot replace a newer cache state [tests/server/providers/proxy/test_cache_refresh_races.py:75-109](). Furthermore, component lookups use their own refresh results without letting out-of-order background updates corrupt the active cache [tests/server/providers/proxy/test_cache_refresh_races.py:111-181]().

### Cache Refresh Sequence

```mermaid
sequenceDiagram
    participant Caller as "Client / Request"
    participant Provider as "ProxyProvider"
    participant Cache as "Internal Cache"
    participant Upstream as "Remote Upstream Server"

    Caller->>Provider: "List / Get Components"
    Provider->>Upstream: "list_tools() / list_resources()"
    Note over Provider,Upstream: "Concurrent refresh tasks can race"
    Upstream-->>Provider: "Return listing (Older / Newer)"
    Provider->>Cache: "Validate timestamp / generation sequence"
    alt "Result is newer than current cache"
        Cache-->>Provider: "Update cache with new items"
    else "Result is older than active cache"
        Cache-->>Provider: "Discard stale listing"
    end
    Provider-->>Caller: "Return consistent component list"
```

Sources: [tests/server/providers/proxy/test_cache_refresh_races.py:75-181]()

---

## Metadata Forwarding and Header Management

When a request passes through a proxy, certain metadata and request headers must be filtered or forwarded. Request `_meta` keys that describe a specific negotiated MCP connection (`_CONNECTION_META_KEYS`) are filtered out so that a modern backend session stamps its own negotiated values [fastmcp_slim/fastmcp/server/providers/proxy.py:166-172]().

```python
_CONNECTION_META_KEYS = frozenset(
    {
        mcp_types.PROTOCOL_VERSION_META_KEY,
        mcp_types.CLIENT_INFO_META_KEY,
        mcp_types.CLIENT_CAPABILITIES_META_KEY,
    }
)
```

Eligible incoming HTTP headers (such as `Authorization` and custom headers) are forwarded upstream when `forward_incoming_headers=True`, while connection-specific headers and cookies are omitted [fastmcp_slim/fastmcp/server/providers/proxy.py:104-107]().

Sources: [fastmcp_slim/fastmcp/server/providers/proxy.py:104-107](), [fastmcp_slim/fastmcp/server/providers/proxy.py:166-172]()

---

## MCP Feature Forwarding & Skills Integration

Proxy servers seamlessly forward advanced protocol features, including LLM sampling, roots, logging, progress notifications, and extension capabilities like Agent Skills [fastmcp_slim/fastmcp/skills/_proxy.py:1-163]().

When a proxy has skills enabled (`skills=True`), `_ProxiedSkills` queries the backend server's skill catalogue via custom MCP request handlers while ensuring validation and routing rules are preserved [fastmcp_slim/fastmcp/skills/_proxy.py:38-163]().

### Skills Forwarding Flow

```mermaid
graph TB
    subgraph "Proxy_Gateway"
        NodeProxyProvider["ProxyProvider(skills=True)"]
        NodeProxiedSkills["class _ProxiedSkills"]
        
        NodeProxyProvider -->|"enables"| NodeProxiedSkills
    end
    
    subgraph "Client_Communication"
        NodeClient["class Client"]
        NodeClientSession["ClientSession.send_request()"]
        
        NodeProxiedSkills -->|"gets client"| NodeClient
        NodeClient -->|"sends skills/list request"| NodeClientSession
    end
    
    subgraph "Remote_Backend"
        NodeBackend["Remote MCP Backend"]
        NodeSkillCatalog["SkillCatalogProvider"]
        
        NodeClientSession -->|"JSON-RPC"| NodeBackend
        NodeBackend -->|"serves"| NodeSkillCatalog
    end
```

Sources: [fastmcp_slim/fastmcp/skills/_proxy.py:38-163](), [tests/server/providers/proxy/test_skills.py:51-81]()

---

# Page: OAuth Proxy Architecture

# OAuth Proxy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py)
- [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py](fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_consent_page.py](tests/server/auth/test_oauth_consent_page.py)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the architectural design of FastMCP's OAuth Proxy system. The OAuth Proxy bridges MCP clients—which rely on Dynamic Client Registration (DCR) and dynamic callback ports—to traditional OAuth identity providers that require pre-registered applications and fixed redirect URIs [docs/servers/auth/oauth-proxy.mdx:12-15](). 

This page covers the core architectural subsystems: the proxy request lifecycle, token factory pattern, dual-PKCE security model, consent-based authorization, cookie-based session binding, persistent storage backends, Client ID Metadata Document (CIMD) handling, redirect validation rules, and the OIDC proxy extension.

---

## Architectural Overview

The OAuth Proxy solves a fundamental architectural mismatch in federated authentication for AI agents:
1. **MCP Clients** expect to dynamically register (`/register`) and obtain ephemeral client credentials and redirect URLs (often on arbitrary loopback ports).
2. **Traditional OAuth Providers** (GitHub, Google, Azure, etc.) require manual app registration in a developer console with fixed redirect endpoints [docs/servers/auth/oauth-proxy.mdx:12-15]().

The proxy presents a DCR-compliant OAuth 2.1 server interface to the MCP client while maintaining a single pre-configured application upstream [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:3-17]().

### Component Interaction and Data Flow

The following diagram bridges natural language concepts to the underlying code entities implementing the proxy lifecycle.

Title: OAuth Proxy Flow and Code Entities
```mermaid
graph TB
    subgraph "Client_Space"
        MCPClient["MCP Client<br/>(e.g. Claude Desktop)"]
    end
    
    subgraph "FastMCP_Server_OAuthProxy"
        DCREndpoint["_ApplicationTypeRegistrationHandler<br/>(/register)"]
        AuthEndpoint["AuthorizationHandler<br/>(/authorize)"]
        ConsentScreen["ConsentMixin<br/>(/consent UI)"]
        CallbackEndpoint["OAuthProxy.callback<br/>(/auth/callback)"]
        TokenEndpoint["TokenHandler<br/>(/token)"]
        
        JWTIssuer["JWTIssuer<br/>(Mints FastMCP JWTs)"]
        CIMDManager["CIMDClientManager<br/>(Remote Metadata)"]
        ClientStorage["AsyncKeyValue<br/>(Persistent Store)"]
    end
    
    subgraph "Upstream_Identity_Provider"
        UpstreamAuth["Provider /authorize"]
        UpstreamToken["Provider /token"]
    end
    
    MCPClient -->|"1. Register / CIMD"| DCREndpoint
    DCREndpoint -->|"Store Client"| ClientStorage
    CIMDManager -.->|"Fetch Metadata"| MCPClient
    
    MCPClient -->|"2. Authorize"| AuthEndpoint
    AuthEndpoint -->|"Show UI"| ConsentScreen
    ConsentScreen -->|"3. Redirect"| UpstreamAuth
    
    UpstreamAuth -->|"4. Callback"| CallbackEndpoint
    CallbackEndpoint -->|"Exchange"| UpstreamToken
    UpstreamToken -->|"5. Upstream Tokens"| CallbackEndpoint
    
    CallbackEndpoint -->|"6. Redirect"| MCPClient
    MCPClient -->|"7. Exchange Code"| TokenEndpoint
    TokenEndpoint -->|"Sign JWT"| JWTIssuer
    JWTIssuer -->|"8. Return FastMCP JWT"| MCPClient
```

Sources: [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:137-168](), [docs/servers/auth/oauth-proxy.mdx:14-16]()

---

## Token Factory Pattern

Instead of passing raw upstream tokens directly to MCP clients (which violates audience boundaries and risks credential leakage across server boundaries), the OAuth Proxy operates as a **token factory** [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:3-17]().

### Token Relationship and Verification

The proxy issues its own signed JSON Web Tokens (JWTs) to MCP clients while securely maintaining the upstream `UpstreamTokenSet` in local storage.

Title: Token Relationship and Verification Mapping
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        FastMCPJWT["AccessToken<br/>(FastMCP Issued JWT)"]
        Verifier["TokenVerifier<br/>(JWTVerifier / Introspection)"]
        Storage["AsyncKeyValue<br/>(Persistent Storage)"]
        UpstreamSet["UpstreamTokenSet<br/>(Encrypted IDP Tokens)"]
        JTIMap["JTIMapping<br/>(FastMCP JTI to Upstream)"]
    end

    FastMCPJWT -->|"Contains JTI"| Verifier
    Verifier -->|"Lookup JTI"| JTIMap
    JTIMap -->|"Retrieve from"| Storage
    Storage -->|"Load"| UpstreamSet
    UpstreamSet -->|"Validate with IDP"| Verifier
```

**Key Implementation Details:**
- **JTI Mapping**: The proxy generates a unique `jti` (JWT ID) for every session using the `JTIMapping` model. This identifier is embedded in the FastMCP access token [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:103]().
- **Encryption**: Upstream tokens (access and refresh tokens) are wrapped and encrypted in `client_storage` as an `UpstreamTokenSet` using `FernetEncryption` [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:107]().
- **Hashing**: Tokens are passed through `_hash_token` before being used as storage keys, preventing plaintext token extraction from storage backends [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:108]().

Sources: [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:96-109](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:75-80]()

---

## Dual-PKCE Security Model

To protect against interception and authorization code injection across the redirect boundary, the proxy enforces PKCE (Proof Key for Code Exchange) at two independent layers:
1. **Client-to-Proxy PKCE**: The MCP client provides a `code_challenge` during the `/authorize` step, and the proxy validates the corresponding `code_verifier` at the `/token` endpoint using `ClientCode` state [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:102]().
2. **Proxy-to-Upstream PKCE**: The proxy generates its own distinct PKCE challenge when forwarding authorization requests to the upstream IDP, ensuring upstream transport security [docs/servers/auth/oauth-proxy.mdx:103-107]().

Sources: [docs/servers/auth/oauth-proxy.mdx:16-17](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:102-104]()

---

## Consent and Browser-Session Binding

To mitigate confused deputy vulnerabilities and unauthorized client linkage, the proxy delegates interactive approval to `ConsentMixin` [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py:78-86]().

- **Cookie Signing**: Consent states and approval bindings are HMAC-SHA256 signed using a key derived from the client secret or `jwt_signing_key` [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py:118-138]().
- **Binding Cookie**: Upon consent, a binding cookie (`__Host-` prefixed over HTTPS) links the browser session uniquely to the active `OAuthTransaction` [tests/server/auth/test_oauth_consent_page.py:154-177]().
- **CSRF Protection**: Form submissions require a valid `csrf_token` tied to the transaction context [tests/server/auth/test_oauth_consent_page.py:100-103]().
- **Clickjacking Prevention**: Rendered HTML error and consent templates include strict security headers via `create_secure_html_response` [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py:34]().

Sources: [fastmcp_slim/fastmcp/server/auth/oauth_proxy/consent.py:1-50](), [tests/server/auth/test_oauth_consent_page.py:1-13]()

---

## Storage Architecture

Persistent state across server restarts is managed via the `key-value` storage abstraction (`AsyncKeyValue`), supporting memory and file-tree backends [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:38-45]().

### Storage Collections and Models

| Storage Collection | Model Type | Purpose |
| :--- | :--- | :--- |
| `mcp-oauth-client-info` | `ProxyDCRClient` | Stores registered client metadata, redirect patterns, and CIMD pointers [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:300-301]() |
| `mcp-oauth-transactions` | `OAuthTransaction` | Tracks multi-step state during proxy redirection [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:302-303]() |
| `mcp-oauth-codes` | `ClientCode` | Represents authorization codes issued to MCP clients [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:304-305]() |
| `mcp-oauth-jti-map` | `JTIMapping` | Maps FastMCP access token JTIs to upstream token sets [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:306-307]() |

Sources: [fastmcp_slim/fastmcp/server/auth/oauth_proxy/models.py:96-109](), [fastmcp_slim/fastmcp/server/auth/oauth_proxy/proxy.py:300-307]()

---

## CIMD Support and Redirect Validation

Client ID Metadata Documents (CIMD) allow an HTTPS URL to serve as a client identifier, pointing directly to a hosted JSON client metadata payload [fastmcp_slim/fastmcp/server/auth/cimd.py:1-20]().

- **`CIMDClientManager`**: Handles remote retrieval and schema validation of CIMD documents [fastmcp_slim/fastmcp/server/auth/cimd.py:81]().
- **Redirect Validation**: The proxy validates incoming redirect URIs against configured `allowed_client_redirect_uris` patterns (such as `http://localhost:*` for loopback adapters) using `validate_redirect_uri` [fastmcp_slim/fastmcp/server/auth/redirect_validation.py:114-118]() and `is_redirect_uri_allowed_for_application_type` [fastmcp_slim/fastmcp/server/auth/redirect_validation.py:116]().

Sources: [fastmcp_slim/fastmcp/server/auth/cimd.py:81-90](), [fastmcp_slim/fastmcp/server/auth/redirect_validation.py:1-25]()

---

## OIDC Proxy Extension

The `OIDCProxy` subclass builds on top of the OAuth Proxy by incorporating OpenID Connect Discovery [docs/servers/auth/oidc-proxy.mdx:12-14]().

- **Discovery Endpoint**: Automatically resolves authorization, token, and JWKS URIs by querying the provider's `/.well-known/openid-configuration` [docs/servers/auth/oidc-proxy.mdx:44-46]().
- **Configuration Validation**: Uses the `OIDCConfiguration` model to validate required discovery metadata properties before initializing endpoints [fastmcp_slim/fastmcp/server/auth/oidc_proxy.py:10]().

Sources: [docs/servers/auth/oidc-proxy.mdx:12-108](), [fastmcp_slim/fastmcp/server/auth/oidc_proxy.py:1-30]()

---

# Page: OpenAPI Integration

# OpenAPI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/openapi.mdx](docs/integrations/openapi.mdx)
- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [docs/servers/tools.mdx](docs/servers/tools.mdx)
- [fastmcp_slim/fastmcp/server/providers/openapi/components.py](fastmcp_slim/fastmcp/server/providers/openapi/components.py)
- [fastmcp_slim/fastmcp/server/providers/openapi/provider.py](fastmcp_slim/fastmcp/server/providers/openapi/provider.py)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_comprehensive.py](tests/server/providers/openapi/test_comprehensive.py)
- [tests/server/providers/openapi/test_default_names.py](tests/server/providers/openapi/test_default_names.py)
- [tests/server/providers/openapi/test_end_to_end_compatibility.py](tests/server/providers/openapi/test_end_to_end_compatibility.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_http_error_details_regression.py](tests/server/providers/openapi/test_http_error_details_regression.py)
- [tests/server/providers/openapi/test_http_errors.py](tests/server/providers/openapi/test_http_errors.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/server/providers/openapi/test_transport_errors.py](tests/server/providers/openapi/test_transport_errors.py)
- [tests/server/providers/openapi/test_undeclared_arguments.py](tests/server/providers/openapi/test_undeclared_arguments.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



This document explains how FastMCP integrates with OpenAPI specifications and FastAPI applications to automatically generate MCP tools, resources, and resource templates from REST API endpoints.

## Purpose and Scope

OpenAPI integration enables FastMCP servers to expose existing REST APIs as MCP components without manual wrapper code. The system automatically:
- Parses OpenAPI 3.0 and 3.1 specifications via `parse_openapi_to_http_routes` [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:36-41]().
- Converts API operations into MCP tools, resources, or resource templates using `OpenAPIProvider` [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:61-178]().
- Maps HTTP requests and responses using `RequestDirector` [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-92]() and `httpx2`.
- Handles parameter validation, serialization, and upstream error mapping [fastmcp_slim/fastmcp/server/providers/openapi/components.py:74-102]().

For deep technical details on JSON schema conversion, schema combination, and dereferencing, see [JSON Schema Utilities](#7.4.1).

Sources: [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:36-178](), [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-92](), [fastmcp_slim/fastmcp/server/providers/openapi/components.py:74-102]()

## Architecture Overview: The Director and Parser Pipeline

The OpenAPI subsystem relies on a robust parsing and request-building pipeline. An OpenAPI specification is parsed into internal `HTTPRoute` models, which are then processed by `OpenAPIProvider` to register components. When an LLM invokes a generated tool, the `RequestDirector` translates flattened arguments into structured HTTP requests.

**Request Transformation Flow**
```mermaid
graph TB
    subgraph "Natural_Language_LLM_Space"
        LLMArgs["LLM provides flat arguments<br/>(e.g., 'id', 'name', 'X-Header')"]
    end
    
    subgraph "FastMCP_Code_Entity_Space"
        Tool["OpenAPITool.run(arguments)"]
        Director["RequestDirector.build()"]
        Unflatten["_unflatten_arguments()"]
        HttpxReq["httpx2.Request"]
    end
    
    LLMArgs --> Tool
    Tool --> Director
    Director --> Unflatten
    Unflatten --> HttpxReq
```
*Figure: Flow of arguments from LLM invocation through `OpenAPITool` and `RequestDirector` to an `httpx2.Request`.*

Sources: [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-131](), [fastmcp_slim/fastmcp/server/providers/openapi/components.py:201-207]()

## Automatic Tool Creation and Component Mapping

By default, FastMCP converts every endpoint in an OpenAPI specification into an MCP **Tool** via `OpenAPITool` [docs/integrations/openapi.mdx:99-102](). Users can customize how routes are mapped using `RouteMap` objects and `MCPType` enum definitions [fastmcp_slim/fastmcp/server/providers/openapi/routing.py:26-32]().

| OpenAPI Element | MCP Component Field | Transformation Rule |
|----------------|---------------------|---------------------|
| `operationId` / Path | `name` | Used as the primary tool identifier, falling back to method and path if omitted [tests/server/providers/openapi/test_default_names.py:34-40](). |
| `summary` / `description` | `description` | Combined to provide context to the LLM [docs/integrations/openapi.mdx:24-47](). |
| `parameters` | `parameters` | Mapped to JSON Schema properties with collision suffixes (e.g. `id__path`) [tests/server/providers/openapi/test_end_to_end_compatibility.py:130-166](). |
| `responses` | `output_schema` | Extracted from successful (2xx) response definitions for validation [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:36-41](). |

**Resource Extraction Flow**
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Parser["parse_openapi_to_http_routes()"]
        HTTPRoute["HTTPRoute_model"]
        RouteMap["RouteMap_matching"]
    end
    
    subgraph "MCP_Component_Space"
        Res["RESOURCE"]
        ResTemp["RESOURCE_TEMPLATE"]
    end
    
    Parser --> HTTPRoute
    HTTPRoute --> RouteMap
    RouteMap -- "methods=['GET'], pattern=r'.*\{.*\}.*'" --> ResTemp
    RouteMap -- "methods=['GET'], pattern=r'.*'" --> Res
```
*Figure: Routing pipeline mapping HTTP GET routes to static resources or resource templates.*

Sources: [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:36-41](), [tests/server/providers/openapi/test_default_names.py:34-40](), [tests/server/providers/openapi/test_end_to_end_compatibility.py:130-166](), [docs/integrations/openapi.mdx:99-112]()

## FastAPI Integration

FastMCP provides seamless integration with FastAPI applications, allowing developers to expose their existing web application routes as MCP servers [docs/integrations/openapi.mdx:12-22](). 

The integration leverages the FastAPI app's generated OpenAPI specification to instantiate an `OpenAPIProvider` [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:61-79]() behind the scenes, mapping all router endpoints to callable MCP tools and resources.

**FastAPI / MCP Data Flow**
```mermaid
graph LR
    subgraph "FastAPI_App"
        Route["@app.get('/products')"]
    end
    
    subgraph "FastMCP_Server"
        Provider["OpenAPIProvider"]
        Tool["MCP_Tool: list_products"]
    end
    
    subgraph "MCP_Client"
        Client["FastMCP_Client"]
    end
    
    Route -- "OpenAPI Spec" --> Provider
    Provider -- "Generates" --> Tool
    Client -- "call_tool()" --> Tool
    Tool -- "httpx2 Request" --> Route
```
*Figure: Bidirectional integration linking FastAPI route handlers to MCP tools via `OpenAPIProvider`.*

Sources: [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:61-79](), [docs/integrations/openapi.mdx:12-22]()

## Error Handling and Upstream Responses

When an OpenAPI request receives a non-success status code, `_raise_for_status` formats a concise error message containing the status code, reason phrase, and upstream error details [fastmcp_slim/fastmcp/server/providers/openapi/components.py:74-102](). 

- **Timeouts**: Network timeouts (`httpx2.TimeoutException`) are caught and mapped to actionable error messages when error masking is enabled [tests/server/providers/openapi/test_transport_errors.py:45-56]().
- **Error Body Bounding**: Upstream error bodies are parsed as JSON or truncated to 1,000 characters to prevent prompt injection or token bloat [fastmcp_slim/fastmcp/server/providers/openapi/components.py:67-72]().
- **Client Configuration**: Authentication headers, base URLs, and timeout settings are managed via `httpx2.AsyncClient` instances passed to `OpenAPIProvider` [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:81-92]().

Sources: [fastmcp_slim/fastmcp/server/providers/openapi/components.py:67-102](), [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:81-92](), [tests/server/providers/openapi/test_transport_errors.py:45-56]()

## JSON Schema Utilities

The OpenAPI integration relies extensively on specialized JSON Schema processing utilities to combine schemas, rewrite `$defs`, strip `readOnly` fields, and extract output schemas from response definitions. 

For full technical details, see [JSON Schema Utilities](#7.4.1).

Sources: [fastmcp_slim/fastmcp/server/providers/openapi/provider.py:36-41]()

---

# Page: JSON Schema Utilities

# JSON Schema Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/client/mixins/tools.py](fastmcp_slim/fastmcp/client/mixins/tools.py)
- [fastmcp_slim/fastmcp/utilities/json_schema.py](fastmcp_slim/fastmcp/utilities/json_schema.py)
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py](fastmcp_slim/fastmcp/utilities/json_schema_type.py)
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py](fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py)
- [fastmcp_slim/fastmcp/utilities/openapi/parser.py](fastmcp_slim/fastmcp/utilities/openapi/parser.py)
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py](fastmcp_slim/fastmcp/utilities/openapi/schemas.py)
- [tests/client/test_result_hydration.py](tests/client/test_result_hydration.py)
- [tests/server/providers/openapi/test_component_property_refs.py](tests/server/providers/openapi/test_component_property_refs.py)
- [tests/server/providers/openapi/test_read_only_requests.py](tests/server/providers/openapi/test_read_only_requests.py)
- [tests/utilities/json_schema_type/test_advanced.py](tests/utilities/json_schema_type/test_advanced.py)
- [tests/utilities/json_schema_type/test_json_schema_type.py](tests/utilities/json_schema_type/test_json_schema_type.py)
- [tests/utilities/openapi/test_exclusive_bounds.py](tests/utilities/openapi/test_exclusive_bounds.py)
- [tests/utilities/openapi/test_inline_defs.py](tests/utilities/openapi/test_inline_defs.py)
- [tests/utilities/openapi/test_schemas.py](tests/utilities/openapi/test_schemas.py)
- [tests/utilities/openapi/test_subschema_keyword_refs.py](tests/utilities/openapi/test_subschema_keyword_refs.py)
- [tests/utilities/test_json_schema_expansion.py](tests/utilities/test_json_schema_expansion.py)

</details>



This page details the JSON Schema utility functions within FastMCP, focusing on schema manipulation (`fastmcp_slim/fastmcp/utilities/json_schema.py` [fastmcp_slim/fastmcp/utilities/json_schema.py]()), OpenAPI schema conversion and `$defs` rewriting (`fastmcp_slim/fastmcp/utilities/openapi/schemas.py` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]() and `fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py` [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py]()), and converting JSON Schemas into Pydantic-compatible Python types (`fastmcp_slim/fastmcp/utilities/json_schema_type.py` [fastmcp_slim/fastmcp/utilities/json_schema_type.py]()). These utilities provide robust support for schema compression, reference dereferencing, OpenAPI-to-JSON-Schema mapping, readOnly property filtering, and reliable runtime validation.

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema.py]()
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]()
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py]()

## JSON Schema Manipulation (`json_schema.py`)

The `json_schema.py` module [fastmcp_slim/fastmcp/utilities/json_schema.py]() provides core utilities for manipulating JSON Schemas, focusing on reference resolution, schema compression, and parameter pruning.

### `_copy_schema`

The `_copy_schema` function [fastmcp_slim/fastmcp/utilities/json_schema.py:17-48]() provides a deep copy mechanism for JSON schemas that avoids Python's default `copy.deepcopy` recursion limits. It iteratively copies dictionaries and lists while sharing immutable scalar values.

### Reference Resolution

JSON Schema uses `$ref` pointers to reference other parts of the schema or external definitions.

* **`_resolve_local_ref`**: Resolves local `$ref` pointers starting with `#` using JSON Pointer syntax, protected by `_MAX_ROOT_REF_HOPS` [fastmcp_slim/fastmcp/utilities/json_schema.py:58-102]() to prevent circular reference loops.
* **`dereference_refs`**: Attempts to inline all local `$ref` pointers within a schema using size and depth limits (`_MAX_INLINED_NODES`, `_MAX_INLINED_DEPTH`, `_MAX_INLINED_TEXT` [fastmcp_slim/fastmcp/utilities/json_schema.py:54-56]()). If limits are exceeded or circular references occur, it falls back to partial dereferencing while preserving `$defs` [fastmcp_slim/fastmcp/utilities/json_schema.py:200-260]().
* **`resolve_root_ref`**: Resolves root-level `$ref` pointers by merging referenced definitions with root properties [fastmcp_slim/fastmcp/utilities/json_schema.py:263-280]().

### Schema Compression and Pruning

* **`compress_schema`**: Reduces schema size by extracting common sub-schemas into `$defs` and replacing occurrences with `$ref` pointers [fastmcp_slim/fastmcp/utilities/json_schema.py:283-320]().
* **`_prune_param`**: Removes specified parameters from a schema's `properties` and `required` lists [fastmcp_slim/fastmcp/utilities/json_schema.py:323-349]().

### Diagram: JSON Schema Processing Flow

```mermaid
graph TD
    InputSchema["InputSchemaDict"] --> CopySchema["_copy_schema()"];
    CopySchema --> DerefSchema["dereference_refs()"];
    DerefSchema -- "Simple/Nested" --> Inlined["FullyInlinedSchema"];
    DerefSchema -- "Circular/Large" --> Partial["PartiallyInlinedWithDefs"];
    Inlined --> CompressSchema["compress_schema()"];
    Partial --> CompressSchema;
    CompressSchema --> Compressed["CompressedSchema"];
    Compressed --> PruneParam["_prune_param()"];
    PruneParam --> FinalSchema["ModifiedSchema"];

    style InputSchema fill:none,stroke:#333,stroke-width:2px;
    style FinalSchema fill:none,stroke:#333,stroke-width:2px;
```
**Diagram 1: Schema Processing Flow mapped to code utilities**

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema.py:17-48]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:54-102]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:200-280]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:283-349]()

## OpenAPI Schema Combination and `$defs` Rewriting

When bridging OpenAPI specs to FastMCP tools, schemas must be converted from OpenAPI 3.0/3.1 formats into valid JSON Schema objects. The module `fastmcp_slim/fastmcp/utilities/openapi/schemas.py` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]() handles OpenAPI schema combination, parameter mapping, and `$defs` rewriting.

### `$ref` to `$defs` Rewriting

OpenAPI schemas store shared definitions under `components/schemas/`. FastMCP rewrites these references to use JSON Schema 2020-12 `$defs` pointers using `_replace_ref_with_defs` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:106-181](). 

Key handling behaviors include:
- Transforming `#/components/schemas/Foo` into `#/$defs/Foo`.
- Preserving deep pointers into components (e.g., `#/components/schemas/Pet/properties/status` becomes `#/$defs/Pet/properties/status`) [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:129-136]().
- Recursively rewriting references inside single-schema keywords (such as `not`, `if`, `then`, `else`, `contains`, `unevaluatedItems`, `unevaluatedProperties`, `propertyNames`, `contentSchema`) and `dependentSchemas` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:167-178]().
- Preserving inline `$defs` declared inside media-type schemas alongside component-derived definitions [tests/utilities/openapi/test_inline_defs.py:29-64]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:106-181]()
- [tests/utilities/openapi/test_inline_defs.py:29-64]()
- [tests/server/providers/openapi/test_component_property_refs.py:11-56]()

## ReadOnly Stripping and Access Filtering

OpenAPI schemas frequently define properties tagged as `readOnly: true` (response-only) or `writeOnly: true` (request-only). FastMCP filters these fields during schema conversion via `convert_openapi_schema_to_json_schema` in `fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py` [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py:48-176]().

* **Input Schemas (Tools)**: `readOnly` properties are stripped from request bodies and query parameters so LLMs and clients do not supply server-generated IDs or timestamps when invoking tools [tests/server/providers/openapi/test_read_only_requests.py:69-90]().
* **Output Schemas**: Responses retain `readOnly` properties so clients can inspect full resource representations [tests/server/providers/openapi/test_read_only_requests.py:84-90]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py:48-176]()
- [tests/server/providers/openapi/test_read_only_requests.py:69-90]()

## Output Schema Extraction

FastMCP extracts tool output schemas from OpenAPI operation responses using `extract_output_schema_from_responses` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py](). 

* It inspects successful response codes (e.g., `200`, `201`), extracts media type content schemas, merges component schemas into `$defs`, and wraps non-object return types under `{"result": ...}` with `x-fastmcp-wrap-result: true` when necessary [tests/client/test_result_hydration.py:126-194]().
* Client result hydration (`Client.call_tool().data`) rebuilds complex Python types (such as `datetime`, `date`, `time`, `timedelta`, `UUID`, and nested Pydantic models) directly from the output schema [tests/client/test_result_hydration.py:1-125]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]()
- [tests/client/test_result_hydration.py:1-194]()

## JSON Schema to Python Type Conversion (`json_schema_type.py`)

The `json_schema_type.py` module [fastmcp_slim/fastmcp/utilities/json_schema_type.py]() converts JSON Schemas into Pydantic-compatible Python types to validate tool arguments, return values, and structured payloads.

### Key Capabilities

* **Basic & Complex Types**: Maps primitive types (`string`, `number`, `integer`, `boolean`, `null`) and complex structures (`array`, `object`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:6-7]().
* **Format Constraints**: Converts formats (`date-time`, `date`, `time`, `duration`, `uuid`, `email`, `uri`, `json`) to appropriate Python types (`datetime`, `date`, `time`, `timedelta`, `UUID`, `EmailStr`, `AnyUrl`, `Json`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:8-9, 151-160]().
* **Validation & Constraints**: Enforces numeric (`minimum`, `maximum`, `multipleOf`), string (`minLength`, `maxLength`, `pattern`), and array (`minItems`, `maxItems`, `uniqueItems`) constraints [fastmcp_slim/fastmcp/utilities/json_schema_type.py:9-11]().
* **Recursive & Union Types**: Resolves circular references and recursive models, alongside `anyOf` / `oneOf` unions [fastmcp_slim/fastmcp/utilities/json_schema_type.py:13, 15]() and JSON Schema `false` (`_UnsatisfiableType`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:143-149]().

### Graceful Regex Degradation

Pydantic's Rust-based regex engine does not support advanced regex assertions (such as lookaheads or Unicode property escapes). When encountering unsupported patterns, `json_schema_to_type` degrades gracefully:
1. Drops the pattern from `StringConstraints`.
2. Emits a `UserWarning`.
3. Preserves the pattern in metadata as `x-unsupported-pattern`.
4. Enforces remaining constraints like `minLength` and `maxLength` [fastmcp_slim/fastmcp/utilities/json_schema_type.py:18-34]().

### Internal Optimizations and Safeguards

* **`_check_nesting`**: Iteratively verifies schema nesting depth to prevent `RecursionError` [fastmcp_slim/fastmcp/utilities/json_schema_type.py:103-119]().
* **`_normalize_yaml_types`**: Converts YAML-parsed datetimes back to strings for valid JSON serialization [fastmcp_slim/fastmcp/utilities/json_schema_type.py:121-139]().
* **`_LRUCache`**: Bounded LRU cache charging weight by serialized schema size to manage memory for generated types [fastmcp_slim/fastmcp/utilities/json_schema_type.py:165-199]().

### Diagram: JSON Schema to Python Type Conversion Pipeline

```mermaid
graph TD
    JsonSchemaDict["JsonSchemaDict"] --> CheckNesting["_check_nesting()"];
    CheckNesting --> NormalizeYaml["_normalize_yaml_types()"];
    NormalizeYaml --> CacheLookup["_LRUCache.get()"];
    CacheLookup -- "Miss" --> SafeModel["safe_create_model()"];
    SafeModel --> FieldConstraints["Pydantic.Field & StringConstraints"];
    FieldConstraints --> FormatMapping["FORMAT_TYPES (datetime, UUID, EmailStr)"];
    FormatMapping --> Recursion["ForwardRef / Recursive Models"];
    Recursion --> TypeAdapterGen["TypeAdapter(GeneratedType)"];
    TypeAdapterGen --> RuntimeValidation["Runtime Data Validation"];

    style JsonSchemaDict fill:none,stroke:#333,stroke-width:2px;
    style RuntimeValidation fill:none,stroke:#333,stroke-width:2px;
```
**Diagram 2: Conversion pipeline from JSON Schema dictionary to Pydantic validation types**

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:1-51]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:103-139]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:165-199]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:800-820]()

---

# Page: Tool Transformations

# Tool Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/tools/tool_transform.py](fastmcp_slim/fastmcp/tools/tool_transform.py)
- [tests/tools/tool_transform/test_schema_compatibility.py](tests/tools/tool_transform/test_schema_compatibility.py)
- [tests/tools/tool_transform/test_tool_transform.py](tests/tools/tool_transform/test_tool_transform.py)

</details>



Tool transformations allow you to create new tools by modifying existing tools without rewriting their implementation. This system supports renaming tools, transforming arguments (rename, hide, add defaults), injecting custom logic, and controlling output schemas.

Tool transformations are particularly useful when working with tools from external providers (proxy servers, OpenAPI specs) where you cannot modify the original implementation but need to adapt the interface for your use case.

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:369-411](), [fastmcp_slim/fastmcp/tools/tool_transform.py:106-174](), [fastmcp_slim/fastmcp/tools/tool_transform.py:50-78]()

---

## Overview

The tool transformation system is built around three core components:

| Component | Type | Purpose |
|-----------|------|---------|
| `Tool.from_tool()` | Factory method | Creates a `TransformedTool` from a parent tool |
| `ArgTransform` | Dataclass | Configuration for transforming individual arguments |
| `forward()` / `forward_raw()` | Functions | Call parent tool from within custom transformation functions |

**Use Cases:**
- Adapting tools from third-party sources (`ProxyProvider`, `OpenAPIProvider`)
- Creating variants with different argument names or schemas
- Hiding credentials or implementation details from clients
- Adding validation, preprocessing, or post-processing logic
- Combining multiple tools into higher-level abstractions

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:369-411](), [fastmcp_slim/fastmcp/tools/tool_transform.py:106-174](), [fastmcp_slim/fastmcp/tools/tool_transform.py:132-184]()

---

## Core Architecture

### Tool Transformation Flow

```mermaid
graph TB
    subgraph "Creation"
        ParentTool["ParentTool"] -->|"wraps"| FromTool["FromTool"]
        FromTool -->|"creates"| TransformedTool["TransformedTool"]
    end
    
    subgraph "Configuration"
        TransformArgs["TransformArgs"] -->|"configures"| FromTool
        TransformFn["TransformFn"] -->|"optional"| FromTool
    end
    
    subgraph "Schema Building"
        TransformArgs --> CreateForwarding["CreateForwarding"]
        CreateForwarding --> ApplySingle["ApplySingle"]
        ApplySingle --> TypeAdapter["TypeAdapter"]
        TypeAdapter --> NewSchema["NewSchema"]
    end
    
    subgraph "Runtime"
        ClientCall["ClientCall"] --> RunMethod["RunMethod"]
        RunMethod --> ContextVar["ContextVar"]
        RunMethod -->|"if transform_fn"| TransformFn
        TransformFn -->|"calls"| ForwardCall["ForwardCall"]
        ForwardCall --> ForwardingFn["ForwardingFn"]
        ForwardingFn --> ParentRun["ParentRun"]
    end
```

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:241-367](), [fastmcp_slim/fastmcp/tools/tool_transform.py:613-696]()

### Key Components

| Component | File Location | Description |
|-----------|---------------|-------------|
| `TransformedTool` | [fastmcp_slim/fastmcp/tools/tool_transform.py:241-367]() | Tool subclass with modified interface |
| `ArgTransform` | [fastmcp_slim/fastmcp/tools/tool_transform.py:106-210]() | Dataclass defining argument transformations |
| `forward()` | [fastmcp_slim/fastmcp/tools/tool_transform.py:132-160]() | Call parent with transformed argument names |
| `forward_raw()` | [fastmcp_slim/fastmcp/tools/tool_transform.py:162-184]() | Call parent with original argument names |
| `_current_tool` | [fastmcp_slim/fastmcp/tools/tool_transform.py:126-129]() | `ContextVar` storing active `TransformedTool` |
| `forwarding_fn` | [fastmcp_slim/fastmcp/tools/tool_transform.py:613-696]() | Generated function mapping transformed → parent args |

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:241-367](), [fastmcp_slim/fastmcp/tools/tool_transform.py:613-696]()

---

## Basic Tool Transformations

### Renaming Tools

The simplest transformation is renaming a tool. This is often done via the `ToolTransform` configuration in server settings or via `Tool.from_tool()`:

```python
from fastmcp import FastMCP
from fastmcp.tools import Tool

mcp = FastMCP()

@mcp.tool()
async def calculate_sum(x: int, y: int) -> int:
    """Add two numbers."""
    return x + y

# Create renamed variant
add_tool = Tool.from_tool(
    calculate_sum,
    name="add",
    description="Add two integers together"
)
```

### Modifying Metadata

Change titles, descriptions, tags, and annotations. Transformed tools inherit structured output settings from their parents by default but allow overrides [fastmcp_slim/fastmcp/tools/tool_transform.py:401-410](). If a tool is disabled via transformation (`enabled=False`), it is hidden from the `list_tools` output [tests/tools/tool_transform/test_tool_transform.py:180-186]().

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:369-612](), [tests/tools/tool_transform/test_tool_transform.py:180-186]()

---

## Argument Transformations

The `ArgTransform` dataclass provides fine-grained control over individual arguments. Each transformation is specified in the `transform_args` dictionary, keyed by the **parent tool's argument name**.

### ArgTransform Processing Pipeline

```mermaid
graph LR
    subgraph "Input"
        ParentArg["ParentArg"]
        Transform["Transform"]
    end
    
    subgraph "Processing"
        ApplySingle["ApplySingle"] --> NewName["NewName"]
        ApplySingle --> NewDesc["NewDesc"]
        ApplySingle --> NewDefault["NewDefault"]
        ApplySingle --> NewType["NewType"]
        ApplySingle --> HideCheck["HideCheck"]
    end
    
    subgraph "Output"
        NewName --> NewSchema["NewSchema"]
        NewName --> Mapping["Mapping"]
        HideCheck -->|"hide=True"| HiddenDefaults["HiddenDefaults"]
    end
    
    ParentArg --> ApplySingle
    Transform --> ApplySingle
```

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:106-210](), [fastmcp_slim/fastmcp/tools/tool_transform.py:735-844]()

### ArgTransform Fields

| Field | Type | Purpose | Constraints |
|-------|------|---------|-------------|
| `name` | `str \| NotSetT` | Rename the argument | `NotSet` = keep original |
| `description` | `str \| NotSetT` | Change description | `NotSet` = keep original |
| `default` | `Any \| NotSetT` | Add/change default value | Cannot use with `default_factory` |
| `default_factory` | `Callable \| NotSetT` | Dynamic default value | Requires `hide=True` |
| `type` | `Any \| NotSetT` | Change type annotation | `NotSet` = keep original |
| `hide` | `bool` | Hide from client schema | Default: `False` |
| `required` | `Literal[True] \| NotSetT` | Make required (remove default) | Cannot use with defaults |
| `examples` | `Any \| NotSetT` | Add example values | `NotSet` = keep original |

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:106-210]()

---

## Forward Functions and Context

The transformation system provides two functions for calling parent tools from custom `transform_fn` implementations: `forward()` and `forward_raw()`.

### forward()

Calls the parent tool with **transformed argument names** [fastmcp_slim/fastmcp/tools/tool_transform.py:132-160](). This function uses the `forwarding_fn` of the `TransformedTool` to map arguments back to the parent's schema.

### forward_raw()

Calls the parent tool with **original argument names** [fastmcp_slim/fastmcp/tools/tool_transform.py:162-184](). This bypasses all argument transformation and validation, calling the parent directly.

### Context Variable Mechanism

```mermaid
graph TB
    subgraph "Code Entity Space"
        ClientCall["Client Call"] --> TransformedToolRun["TransformedTool.run()"]
        TransformedToolRun -->|"set"| CurrentToolVar["_current_tool (ContextVar)"]
        ForwardFn["forward()"] -->|"get"| CurrentToolVar
        ForwardFn --> ForwardingFn["TransformedTool.forwarding_fn()"]
        ForwardingFn --> ParentToolRun["ParentTool.run()"]
        ForwardRawFn["forward_raw()"] --> ParentToolRun
    end
    
    subgraph "Natural Language Space"
        UserCall["User calls transformed tool"] --> ClientCall
        Logic["Custom transform_fn logic"] -->|"calls"| ForwardFn
        Logic -->|"calls"| ForwardRawFn
    end
    
    TransformedToolRun --> Logic
```

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:45-184](), [fastmcp_slim/fastmcp/tools/tool_transform.py:241-367]()

---

## Output Schema Handling and Compatibility

Transformed tools handle output schemas with high flexibility:
- **Inheritance**: By default, a transformed tool inherits the `output_schema` and structured output settings of its parent.
- **Inference**: If a custom `transform_fn` is provided, FastMCP attempts to infer the output schema from the function's return annotation.
- **Schema Validation & Reannotations**: Schema compatibility checks ensure that reannotated types (e.g., nullable integers or constrained lists) preserve parent bounds and wire constraints [tests/tools/tool_transform/test_schema_compatibility.py:17-50]().

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:241-367](), [tests/tools/tool_transform/test_schema_compatibility.py:17-189]()

---

## Deferred vs. Immediate Transformation

FastMCP supports two patterns for applying transformations:
1. **Immediate (`Tool.from_tool()`)**: Creates a `TransformedTool` object manually when direct access to a tool instance is available [fastmcp_slim/fastmcp/tools/tool_transform.py:369-411]().
2. **Deferred (`ToolTransform`)**: A server-level transform that modifies tools dynamically as they flow through the provider or proxy system [tests/tools/tool_transform/test_tool_transform.py:12-31]().

Sources: [fastmcp_slim/fastmcp/tools/tool_transform.py:369-411](), [tests/tools/tool_transform/test_tool_transform.py:12-31]()

---

# Page: Caching Middleware

# Caching Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/prompts/function_prompt.py](fastmcp_slim/fastmcp/prompts/function_prompt.py)
- [fastmcp_slim/fastmcp/server/middleware/error_handling.py](fastmcp_slim/fastmcp/server/middleware/error_handling.py)
- [fastmcp_slim/fastmcp/server/middleware/rate_limiting.py](fastmcp_slim/fastmcp/server/middleware/rate_limiting.py)
- [tests/prompts/test_prompt.py](tests/prompts/test_prompt.py)
- [tests/server/middleware/test_error_handling.py](tests/server/middleware/test_error_handling.py)
- [tests/server/middleware/test_rate_limiting.py](tests/server/middleware/test_rate_limiting.py)

</details>



## Purpose and Scope

The caching middleware (`ResponseCachingMiddleware`) provides automatic response caching for MCP protocol operations. It intercepts requests for tools, resources, and prompts, storing results in a configurable backend to reduce redundant computations and improve response times [fastmcp_slim/fastmcp/server/middleware/caching.py:1-4](). This middleware implements TTL-based caching and is designed to handle multi-round elicitation flows safely by bypassing the cache during continuation legs [fastmcp_slim/fastmcp/server/middleware/caching.py:42-60]().

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:1-4](), [fastmcp_slim/fastmcp/server/middleware/caching.py:42-60]()

---

## Architecture Overview

The caching middleware implements a layered architecture that wraps the core storage backend with size limiting and statistics collection capabilities using the `py-key-value-aio` library [fastmcp_slim/fastmcp/server/middleware/caching.py:10-17]().

### Middleware Component Stack

```mermaid
graph TB
    Client["MCPClient"]
    MiddlewareChain["MiddlewareChain"]
    ResponseCaching["ResponseCachingMiddleware"]
    
    subgraph "Storage Stack"
        Stats["StatisticsWrapper"]
        SizeLimit["LimitSizeWrapper"]
        Backend["AsyncKeyValueBackend"]
    end
    
    CoreLogic["FastMCPCoreLogic"]
    
    Client -->|Request| MiddlewareChain
    MiddlewareChain --> ResponseCaching
    ResponseCaching -->|Check cache| Stats
    Stats --> SizeLimit
    SizeLimit --> Backend
    
    ResponseCaching -->|Cache miss| CoreLogic
    CoreLogic -->|Store result| ResponseCaching
    ResponseCaching -->|Return| Client
```

Title: Response Caching Architecture Stack
Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:208-224]()

The middleware intercepts six MCP operations, each with dedicated caching adapters and default TTL configurations:

| Operation | Cache Collection | Default TTL | Cache Key Format |
|-----------|-----------------|-------------|------------------|
| `tools/list` | `list_tools` | 5 minutes | `__global__` |
| `resources/list` | `list_resources` | 5 minutes | `__global__` |
| `prompts/list` | `list_prompts` | 5 minutes | `__global__` |
| `tools/call` | `call_tool` | 1 hour | `{auth_key}:{tool_name}:{arguments_hash}` |
| `resources/read` | `read_resource` | 1 hour | `{auth_key}:{uri}` |
| `prompts/get` | `get_prompt` | 1 hour | `{auth_key}:{prompt_name}:{arguments_hash}` |

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:64-65](), [fastmcp_slim/fastmcp/server/middleware/caching.py:246-282](), [fastmcp_slim/fastmcp/server/middleware/caching.py:428-515]()

---

## Multi-Round Call Handling (Elicitation)

A critical feature of `ResponseCachingMiddleware` is its handling of multi-round tool calls (SEP-2322). The middleware uses `_is_continuation_leg` to detect if a request is answering a previous round's ask [fastmcp_slim/fastmcp/server/middleware/caching.py:42-60]().

1. **Cache Bypass**: Continuation legs bypass the cache entirely to prevent serving final answers prematurely.
2. **Ask Prevention**: `InputRequiredToolResult`, `InputRequiredPromptResult`, and `InputRequiredResourceResult` are never stored in the cache [fastmcp_slim/fastmcp/server/middleware/caching.py:534-535](), [fastmcp_slim/fastmcp/server/middleware/caching.py:569-570](), [fastmcp_slim/fastmcp/server/middleware/caching.py:603-604]().

### Elicitation Guard Flow

```mermaid
graph TD
    Request["ResponseCachingMiddleware.on_call_tool"]
    IsCont["_is_continuation_leg"]
    Bypass["BypassCacheAndCallNext"]
    CheckCache["CheckCacheBackend"]
    CallNext["ExecuteToolLogic"]
    IsAsk["InputRequiredToolResultCheck"]
    Store["StoreFinalResult"]
    
    Request --> IsCont
    IsCont -->|Yes| Bypass
    IsCont -->|No| CheckCache
    CheckCache -->|Miss| CallNext
    CallNext --> IsAsk
    IsAsk -->|Yes| Return
    IsAsk -->|No| Store
    Store --> Return
```

Title: Elicitation Guard Flow
Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:42-60](), [fastmcp_slim/fastmcp/server/middleware/caching.py:534-548]()

---

## Basic Configuration

### Creating a Caching Middleware

The simplest configuration uses in-memory storage with default TTLs:

```python
from fastmcp import FastMCP
from fastmcp.server.middleware.caching import ResponseCachingMiddleware

mcp = FastMCP("MyServer")
cache_middleware = ResponseCachingMiddleware()
mcp.add_middleware(cache_middleware)
```

Sources: [tests/server/middleware/test_caching.py:291-323]()

### Custom Storage Backend

Use persistent storage for cache survival across server restarts:

```python
from key_value.aio.stores.filetree import FileTreeStore
from pathlib import Path

cache_storage = FileTreeStore(data_directory=Path("/tmp/cache"))
cache_middleware = ResponseCachingMiddleware(cache_storage=cache_storage)
```

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:210](), [tests/server/middleware/test_caching.py:301-305]()

---

## Cached Operations

### List Operations (Global Cache)

List operations (`tools/list`, `resources/list`, `prompts/list`) use a single global cache entry per operation, partitioned by authentication status [fastmcp_slim/fastmcp/server/middleware/caching.py:296-333](). The middleware normalizes component subclasses to base types (`Tool`, `Resource`, `Prompt`) before serialization [fastmcp_slim/fastmcp/server/middleware/caching.py:74-81](), [fastmcp_slim/fastmcp/server/middleware/caching.py:312-325]().

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:74-81](), [fastmcp_slim/fastmcp/server/middleware/caching.py:296-333]()

### Call Tool Caching

Tool call results are cached using a composite key derived from the tool name, argument hash, and caller authentication key [fastmcp_slim/fastmcp/server/middleware/caching.py:428-459](). Results are wrapped in `CacheableToolResult` [fastmcp_slim/fastmcp/server/middleware/caching.py:125-147]().

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:125-147](), [fastmcp_slim/fastmcp/server/middleware/caching.py:428-459]()

### Read Resource Caching

Resource reads are cached using a composite key of URI and authentication key, wrapped in `CacheableResourceResult` [fastmcp_slim/fastmcp/server/middleware/caching.py:96-137](), [fastmcp_slim/fastmcp/server/middleware/caching.py:549-579](). Binary contents are base64-encoded for JSON compatibility.

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:96-137](), [fastmcp_slim/fastmcp/server/middleware/caching.py:549-579]()

### Get Prompt Caching

Prompt results are cached using prompt name, argument hash, and authentication key, wrapped in `CacheablePromptResult` [fastmcp_slim/fastmcp/server/middleware/caching.py:176-205](), [fastmcp_slim/fastmcp/server/middleware/caching.py:580-615]().

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:176-205](), [fastmcp_slim/fastmcp/server/middleware/caching.py:580-615]()

---

## Versioned Caching

Cache keys for `call_tool`, `read_resource`, and `get_prompt` incorporate component versions specified in `_meta.fastmcp.version` [fastmcp_slim/fastmcp/server/middleware/caching.py:65](), [fastmcp_slim/fastmcp/server/middleware/caching.py:438-440](). If no version is specified, `DEFAULT_VERSION_CACHE_KEY` is utilized.

```python
# First call to specific version
version_one = await client.call_tool("calculate", {"x": 5}, version="1.0")
# Second call to specific version hits cache
version_one_cached = await client.call_tool("calculate", {"x": 5}, version="1.0")
```

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:65](), [tests/server/middleware/test_versioned_caching.py:64-81]()

---

## Tool Filtering

The `CallToolSettings` class controls which tools are cached through inclusion and exclusion filters [fastmcp_slim/fastmcp/server/middleware/caching.py:211-216]().

```python
from fastmcp.server.middleware.caching import CallToolSettings

cache_middleware = ResponseCachingMiddleware(
    call_tool_settings=CallToolSettings(
        included_tools=["expensive_calculation"],
        excluded_tools=["real_time_stock_price"],
    )
)
```

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:211-216]()

---

## Cache Statistics

`ResponseCachingStatistics` tracks hits, misses, and put counts across all operations [fastmcp_slim/fastmcp/server/middleware/caching.py:226-234]().

```python
stats = cache_middleware.statistics()
print(stats.call_tool.get.hit)
print(stats.call_tool.get.miss)
```

Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:226-234](), [tests/server/middleware/test_caching.py:484-525]()

---

## Size Limits

The `max_item_size` parameter (default 1MB) prevents oversized entries from being cached [fastmcp_slim/fastmcp/server/middleware/caching.py:67](), [fastmcp_slim/fastmcp/server/middleware/caching.py:217]().

```mermaid
graph TB
    StoreResult["StoreResult"]
    LimitSize["LimitSizeWrapper.put"]
    CheckSize{"SizeExceedsMaxItemSize"}
    SilentFail["SkipCachingSilent"]
    StoreBackend["StoreInBackend"]
    
    StoreResult --> LimitSize
    LimitSize --> CheckSize
    CheckSize -->|Yes| SilentFail
    CheckSize -->|No| StoreBackend
```

Title: Size Enforcement Flow
Sources: [fastmcp_slim/fastmcp/server/middleware/caching.py:217](), [fastmcp_slim/fastmcp/server/middleware/caching.py:220](), [tests/server/middleware/test_caching.py:370-388]()

---

# Page: Testing FastMCP Servers

# Testing FastMCP Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-downstream-smoke.yml](.github/workflows/run-downstream-smoke.yml)
- [tests/downstream/README.md](tests/downstream/README.md)
- [tests/downstream/smoke_agent_framework.py](tests/downstream/smoke_agent_framework.py)
- [tests/downstream/smoke_agno.py](tests/downstream/smoke_agno.py)
- [tests/downstream/smoke_openai_agents.py](tests/downstream/smoke_openai_agents.py)

</details>



This page covers testing strategies and utilities for FastMCP servers. Testing is essential for building reliable MCP servers, and FastMCP provides multiple approaches optimized for different scenarios ranging from unit tests to full protocol integration tests.

## Testing Approaches

FastMCP supports three distinct testing approaches, each with specific trade-offs:

Title: FastMCP Testing Strategies
```mermaid
graph TB
    subgraph "Testing_Approaches"
        InMemory["In-Memory Testing<br/>fastmcp.Client(server)"]
        AsyncTask["Async Task Testing<br/>run_server_async()"]
        Process["Process Testing<br/>run_server_in_process()"]
    end
    
    subgraph "Characteristics"
        InMemory --> Sync["Same process<br/>Same memory space<br/>No network overhead<br/>Fastest execution"]
        AsyncTask --> Async["Same process<br/>HTTP/SSE transport<br/>Real protocol testing<br/>No subprocess coordination"]
        Process --> Proc["Separate process<br/>Complete isolation<br/>True deployment simulation<br/>Slowest execution"]
    end
    
    subgraph "Use_Cases"
        Sync --> UC1["Unit testing tools<br/>Component logic<br/>Development iteration"]
        Async --> UC2["Integration testing<br/>HTTP behavior<br/>Protocol validation"]
        Proc --> UC3["End-to-end testing<br/>Deployment scenarios<br/>Environment isolation"]
    end
    
    TestRunner["pytest with asyncio_mode=auto"] --> InMemory
    TestRunner --> AsyncTask
    TestRunner --> Process
```

Sources: [docs/development/tests.mdx:11-32]()

### In-Memory Testing

In-memory testing connects a `Client` directly to a `FastMCP` instance. This approach eliminates network and subprocess overhead, making it ideal for rapid iteration and unit testing. In this mode, the server shares the process's environment and memory space [examples/testing_demo/tests/test_server.py:24-25]().

Title: In-Memory Data Flow
```mermaid
graph LR
    TestFunc["test_add_tool"] --> Client["fastmcp.client.Client<br/>(FastMCP instance)"]
    Client --> Server["fastmcp.FastMCP"]
    Server --> Tool1["@mcp.tool<br/>add()"]
    Server --> Tool2["@mcp.tool<br/>greet()"]
    
    Note["No network/subprocess<br/>Shared memory space<br/>Shared os.environ"] -.-> Client
```

Sources: [examples/testing_demo/tests/test_server.py:24-25](), [examples/testing_demo/server.py:11-18]()

#### Pytest Fixture Pattern

The recommended pattern uses `pytest-asyncio` fixtures to manage the client lifecycle. Configuring `asyncio_mode = "auto"` in `pyproject.toml` is required for seamless async test execution [examples/testing_demo/pyproject.toml:14-15](), [examples/testing_demo/tests/test_server.py:13-26]().

```python
import pytest
from fastmcp.client import Client
from server import mcp # Your FastMCP instance

@pytest.fixture
async def client():
    # Client handles connection and handshake automatically
    async with Client(mcp) as client:
        yield client

async def test_add_tool(client: Client):
    result = await client.call_tool("add", {"a": 2, "b": 3})
    assert result.data == 5
```

Sources: [examples/testing_demo/tests/test_server.py:13-31](), [examples/testing_demo/pyproject.toml:14-15]()

### Async Task Testing with `run_server_async`

The `run_server_async` context manager starts a FastMCP server as an ASGI application within the same process but on a separate asyncio task. This allows testing the server's HTTP/SSE transport layer and protocol interactions without the overhead of a separate process. It yields the URL of the running server, which can then be used by a `fastmcp.Client`.

Title: `run_server_async` Flow
```mermaid
graph TD
    TestFunction["Test Function"] --> RunServerAsync["run_server_async(server, ...)"]
    RunServerAsync -- "Yields URL" --> Client["fastmcp.Client(url)"]
    Client --> ServerTask["ASGI Server Task<br/>(uvicorn.Server)"]
    ServerTask --> FastMCPInstance["FastMCP Instance"]
    FastMCPInstance --> Handlers["Tool/Resource/Prompt Handlers"]

    subgraph "RunServerAsync Internals"
        RunServerAsync --> FindPort["find_available_port()"]
        RunServerAsync --> UvicornConfig["uvicorn.Config"]
        RunServerAsync --> UvicornServer["uvicorn.Server"]
        UvicornServer --> ServerRunTask["asyncio.create_task(server.serve())"]
        ServerRunTask --> WaitForServerStarted["_wait_for_server_started()"]
        WaitForServerStarted --> WaitForPort["_wait_for_port()"]
    end
```

Sources: [fastmcp_slim/fastmcp/utilities/tests.py:200-205](), [fastmcp_slim/fastmcp/utilities/tests.py:154-177](), [fastmcp_slim/fastmcp/utilities/tests.py:179-197]()

Example usage:
```python
import pytest
from fastmcp import Client, FastMCP
from fastmcp.utilities.tests import run_server_async

async def test_server_http_transport():
    mcp = FastMCP("test-server")

    @mcp.tool
    def hello(name: str) -> str:
        return f"Hello, {name}!"

    async with run_server_async(mcp, transport="http") as url:
        async with Client(url) as client:
            result = await client.call_tool("hello", {"name": "World"})
            assert result.data == "Hello, World!"
```

Sources: [tests/utilities/test_tests.py:53-58]()

### Process Testing with `run_server_in_process`

For scenarios requiring complete isolation, such as testing environment variable handling or daemonization, `run_server_in_process` [fastmcp_slim/fastmcp/utilities/tests.py:87-152]() starts the FastMCP server in a separate Python process. This simulates a real deployment more closely but incurs higher overhead.

```python
import pytest
from fastmcp import FastMCP
from fastmcp.utilities.tests import run_server_in_process
from fastmcp.client import Client
import os

def server_function(host: str, port: int):
    mcp = FastMCP("isolated-server")
    @mcp.tool
    def get_env(var_name: str) -> str | None:
        return os.getenv(var_name)
    mcp.run_http(host=host, port=port)

def test_server_in_separate_process():
    with run_server_in_process(server_function, provide_host_and_port=True) as url:
        os.environ["TEST_VAR"] = "process_test_value"
        client = Client(url)
        result = client.call_tool("get_env", {"var_name": "TEST_VAR"})
        assert result.data is None
```

Sources: [fastmcp_slim/fastmcp/utilities/tests.py:87-152]()

## Test Organization and Markers

FastMCP uses specific `pytest` markers to manage test execution, especially for resource-heavy or platform-specific scenarios [tests/conftest.py:70-74]().

| Marker | Purpose |
| :--- | :--- |
| `@pytest.mark.integration` | Tests against real external services (e.g., GitHub API) [tests/conftest.py:70-74](). |
| `@pytest.mark.client_process` | Tests involving subprocess spawns, like testing STDIO transports. |
| `@pytest.mark.subprocess_heavy` | Tests that import `fastmcp` in a fresh interpreter; isolated to avoid Windows CI crashes. |

Sources: [tests/conftest.py:70-74]()

## Subprocess Isolation and CI Stability

Windows CI environments often experience worker crashes when spawning many subprocesses under `pytest-xdist` [tests/conftest.py:21-25](). FastMCP mitigates this using the `subprocess_heavy` marker and specific CI configurations.

### The `subprocess_heavy` Strategy
Tests that spawn a full Python interpreter to import `fastmcp` are marked as `subprocess_heavy`. These are routed to run serially in the `client_process` CI step rather than competing with parallel xdist workers.

Title: CI Test Routing
```mermaid
graph TD
    subgraph "Pytest_Runner"
        Unit["Unit Step<br/>(Parallel xdist)"]
        Serial["Serial Step<br/>(MAX_PROCS=0)"]
    end
    
    subgraph "Markers"
        M1["not integration and not client_process and not subprocess_heavy"]
        M2["client_process or subprocess_heavy"]
    end
    
    M1 --> Unit
    M2 --> Serial
```

Sources: [.github/workflows/run-downstream-smoke.yml:122-175]()

## Testing Utilities

### `temporary_settings`
The `temporary_settings` context manager [fastmcp_slim/fastmcp/utilities/tests.py:35-66]() allows temporarily overriding FastMCP's global settings for the duration of a test.

```python
import fastmcp
from fastmcp.utilities.tests import temporary_settings

def test_temporary_log_level():
    original_log_level = fastmcp.settings.log_level
    with temporary_settings(log_level="ERROR"):
        assert fastmcp.settings.log_level == "ERROR"
    assert fastmcp.settings.log_level == original_log_level
```

Sources: [fastmcp_slim/fastmcp/utilities/tests.py:35-66](), [tests/utilities/test_tests.py:17-22]()

### `isolate_settings_home`
The `isolate_settings_home` fixture [tests/conftest.py:116-145]() ensures that each test runs with its own isolated `settings.home` directory, preventing file locking issues and state leakage.

Sources: [tests/conftest.py:116-145]()

### `user_meta`
The `user_meta` utility function [tests/conftest.py:27-39]() is used to strip the SDK's `serverInfo` stamp from a result's `_meta` field.

Sources: [tests/conftest.py:27-39]()

### `make_server_request_context`
This helper [tests/conftest.py:42-66]() constructs a minimal `ServerRequestContext` for unit testing FastMCP's `_on_*` handlers directly.

Sources: [tests/conftest.py:42-66]()

### `HeadlessOAuth`
The `HeadlessOAuth` class [fastmcp_slim/fastmcp/utilities/tests.py:400-403]() provides an OAuth client provider which bypasses browser interaction for automated testing environments.

```python
from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.utilities.tests import HeadlessOAuth, run_server_async
from fastmcp.server.server import FastMCP
from fastmcp.server.auth.providers.in_memory import InMemoryOAuthProvider
from fastmcp.server.auth.auth import ClientRegistrationOptions
from fastmcp.utilities.http import find_available_port

async def test_headless_oauth_client():
    port = find_available_port()
    issuer_url = f"http://127.0.0.1:{port}"
    server = FastMCP(
        "TestServer",
        auth=InMemoryOAuthProvider(
            base_url=issuer_url,
            client_registration_options=ClientRegistrationOptions(enabled=True)
        ),
    )

    @server.tool
    def protected_tool() -> str:
        return "Access granted"

    async with run_server_async(server, port=port, transport="http") as url:
        client = Client(
            transport=StreamableHttpTransport(url),
            auth=HeadlessOAuth(mcp_url=url, scopes=["read"]),
        )
        async with client:
            result = await client.call_tool("protected_tool")
            assert result.data == "Access granted"
```

Sources: [fastmcp_slim/fastmcp/utilities/tests.py:400-403](), [tests/client/auth/test_oauth_client.py:86-90]()

## Conformance and Downstream Smoke Tests

FastMCP employs a robust suite of conformance and downstream smoke tests to ensure compatibility and stability across its ecosystem.

### Conformance Tests
These tests verify that FastMCP adheres strictly to the MCP protocol specification across various communication methods.

### Downstream Smoke Tests
The workflow defined in [.github/workflows/run-downstream-smoke.yml:1-16]() drives FastMCP through downstream frameworks that depend on it (such as `pydantic-ai`, `langchain`, `agno`, and `openai-agents`) using freshly built wheels [.github/workflows/run-downstream-smoke.yml:84-92]().

Title: Downstream Smoke Test Workflow
```mermaid
graph TD
    Start["Workflow Trigger<br/>(.github/workflows/run-downstream-smoke.yml:23-52)"] --> Plan["Plan Job<br/>(Build wheels, resolve versions)<br/>[.github/workflows/run-downstream-smoke.yml:61-145]"]
    Plan -- "fastmcp-wheels" --> UploadArtifact["upload-artifact<br/>[.github/workflows/run-downstream-smoke.yml:94-98]"]
    Plan -- "Consumer Versions" --> DownstreamSuites["Consumer Test Suites<br/>(pydantic-ai, langchain, agno, etc.)<br/>[.github/workflows/run-downstream-smoke.yml:146-238]"]
    
    UploadArtifact --> DownloadArtifact["Download fastmcp-wheels<br/>[.github/workflows/run-downstream-smoke.yml:163-167]"]
    DownloadArtifact --> ResolveEnv["Resolve Environment & Overlay Wheels<br/>[.github/workflows/run-downstream-smoke.yml:177-184]"]
    ResolveEnv --> RunSmoke["Run Consumer Test Suite / Smoke Tests<br/>[tests/downstream/README.md:3-35]"]
```

Sources: [.github/workflows/run-downstream-smoke.yml:1-238](), [tests/downstream/README.md:1-35]()

The downstream smoke tests run via script exercises (e.g., [tests/downstream/smoke_openai_agents.py:1-25](), [tests/downstream/smoke_agno.py:1-12](), [tests/downstream/smoke_agent_framework.py:1-10]()) over stdio, HTTP, SSE, and proxy layers to guarantee that real-world consumer integrations remain fully functional.

Sources: [.github/workflows/run-downstream-smoke.yml:1-238](), [tests/downstream/README.md:1-74]()

---

# Page: Telemetry and Observability

# Telemetry and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/telemetry.mdx](docs/servers/telemetry.mdx)
- [fastmcp_slim/fastmcp/server/telemetry.py](fastmcp_slim/fastmcp/server/telemetry.py)
- [tests/server/telemetry/test_provider_tracing.py](tests/server/telemetry/test_provider_tracing.py)

</details>



FastMCP provides native OpenTelemetry (OTEL) instrumentation for distributed tracing across servers and clients [docs/servers/telemetry.mdx:11](). This system enables developers to monitor request flows, identify performance bottlenecks, and debug failures in complex Model Context Protocol (MCP) environments, including mounted servers, background tasks, and proxies [docs/servers/telemetry.mdx:11]().

## Overview and Design Principles

The telemetry system is designed with a "bring your own SDK" philosophy [docs/servers/telemetry.mdx:13-22](). FastMCP depends solely on the `opentelemetry-api` package, which ensures:
- **Zero Configuration**: Instrumentation is active out of the box without requiring manual setup [docs/servers/telemetry.mdx:17]().
- **No Overhead**: Without an initialized OpenTelemetry SDK, all telemetry operations evaluate as no-ops [docs/servers/telemetry.mdx:18]().
- **Standardization**: It adheres to the latest [OpenTelemetry MCP semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/mcp/) [docs/servers/telemetry.mdx:127]().

### Telemetry Modes
The `FASTMCP_TELEMETRY_MODE` environment variable (or `fastmcp.settings.telemetry_mode`) controls the depth of instrumentation [docs/servers/telemetry.mdx:27-28]():

| Mode | FastMCP Spans | Trace Context | Use Case |
| :--- | :--- | :--- | :--- |
| `native` (default) | Emitted | Propagated | Standard distributed tracing [docs/servers/telemetry.mdx:32](). |
| `propagation_only` | Suppressed | Propagated | When another layer owns the MCP span hierarchy [docs/servers/telemetry.mdx:33,38](). |
| `off` | Suppressed | Untouched | Full pass-through; no OTel overhead or context extraction [docs/servers/telemetry.mdx:34,36](). |

Sources: [docs/servers/telemetry.mdx:11-39]()

## Server-Side Instrumentation

Server-side telemetry is implemented via helpers and context managers defined in `fastmcp_slim/fastmcp/server/telemetry.py` [fastmcp_slim/fastmcp/server/telemetry.py:1](). Spans are created for every operation to provide visibility into request handling and provider delegation [docs/servers/telemetry.mdx:11]().

### The Seam Span and Middleware
Instrumentation begins at the `seam_span` context manager within the low-level middleware [fastmcp_slim/fastmcp/server/telemetry.py:172-173](). This span is opened for every inbound request, ensuring that requests rejected *before* reaching high-level handlers (such as authentication failures, route mismatches, or middleware vetoes) remain fully attributed [fastmcp_slim/fastmcp/server/telemetry.py:27-29,173-178]().

The active seam span is tracked using `_active_seam_span` (`ContextVar`) [fastmcp_slim/fastmcp/server/telemetry.py:38-40](). When high-level execution reaches `server_span`, it enriches this existing seam span with component attributes instead of opening a duplicate span [fastmcp_slim/fastmcp/server/telemetry.py:34-37]().

### Span Attributes and Exception Handling
Server spans are populated with standard attributes built via `_build_server_span_attrs`:
- **MCP Semantic Conventions**: `mcp.method.name` and `mcp.resource.uri` [fastmcp_slim/fastmcp/server/telemetry.py:144,154]().
- **GenAI Conventions**: `gen_ai.tool.name` and `gen_ai.prompt.name` [fastmcp_slim/fastmcp/server/telemetry.py:155-158]().
- **FastMCP Identity**: `fastmcp.server.name`, `fastmcp.component.type`, and `fastmcp.component.key` [fastmcp_slim/fastmcp/server/telemetry.py:146-148]().
- **Contextual Attributes**: Protocol version (`mcp.protocol.version`), session ID (`mcp.session.id`), and user identity (`enduser.id`) [fastmcp_slim/fastmcp/server/telemetry.py:51-94,149-151]().

Exceptions raised during tool or resource execution are captured using `record_span_exception`, which sets `error.type`, records the exception object, and marks the OpenTelemetry span status as `ERROR` [fastmcp_slim/fastmcp/server/telemetry.py:162-169]().

Diagram: Server Telemetry Seam and Middleware Flow
```mermaid
sequenceDiagram
    participant FastMCPServerMiddleware as "FastMCPServerMiddleware"
    participant seam_span as "seam_span"
    participant get_context as "dependencies.get_context"
    participant ComponentHandler as "Component_Handler"
    participant OpenTelemetryAPI as "opentelemetry.trace"

    Note over FastMCPServerMiddleware, OpenTelemetryAPI: "fastmcp_slim/fastmcp/server/telemetry.py"
    FastMCPServerMiddleware->>seam_span: "Call seam_span(method, server_name)"
    seam_span->>OpenTelemetryAPI: "Extract _meta trace context (extract_trace_context)"
    FastMCPServerMiddleware->>get_context: "Resolve auth & session attributes"
    get_context-->>FastMCPServerMiddleware: "enduser.id, mcp.session.id"
    FastMCPServerMiddleware->>OpenTelemetryAPI: "Set attributes on active SERVER span"
    FastMCPServerMiddleware->>ComponentHandler: "Execute tool/resource/prompt logic"
    alt Error Occurs
        ComponentHandler-->>FastMCPServerMiddleware: "Raise Exception"
        FastMCPServerMiddleware->>OpenTelemetryAPI: "record_span_exception(span, e)"
    else Success
        ComponentHandler-->>FastMCPServerMiddleware: "Return execution result"
    end
    FastMCPServerMiddleware->>seam_span: "Exit context manager and close span"
```
Sources: [fastmcp_slim/fastmcp/server/telemetry.py:1-180](), [docs/servers/telemetry.mdx:11-39]()

## Client-Side Tracing and Provider Delegation

### Client Spans
The FastMCP `Client` creates `CLIENT` kind spans for every outgoing request [docs/servers/telemetry.mdx:138-140](). These use naming patterns like `tools/call {name}`, `resources/read`, or `prompts/get {name}` [docs/servers/telemetry.mdx:129-134](). The client automatically injects the current trace context into the `_meta` field of the outgoing MCP request payload.

### Delegation and Proxy Spans
When working with mounted servers or proxies, FastMCP providers generate intermediate `delegate {name}` spans [tests/server/telemetry/test_provider_tracing.py:40-41](). These spans sit between the parent server's request span and the child server's execution span, detailing delegation pathways [tests/server/telemetry/test_provider_tracing.py:110-137]().

Diagram: Provider Delegation and Trace Propagation
```mermaid
graph TD
    subgraph ClientSpace ["Client Space"]
        ClientReq["fastmcp.Client"] --> ClientSpan["client_span (tools/call)"]
        ClientSpan -.->| "Inject trace context into _meta" | MetaPayload["MCP Request _meta"]
    end

    subgraph ServerSpace ["Server Space"]
        ServerMiddleware["FastMCPServerMiddleware"] --> SeamSpan["seam_span"]
        SeamSpan -.->| "Extract trace context from _meta" | ExtractMeta["Extract Trace Context"]
        
        subgraph DelegationLayer ["FastMCPProvider"]
            SeamSpan --> ServerSpan["server_span (enriched)"]
            ServerSpan --> DelegateSpan["delegate child_tool (INTERNAL)"]
        end

        subgraph ChildServer ["Child Server Execution"]
            DelegateSpan --> ChildToolSpan["tools/call child_tool (LocalProvider)"]
        end
    end

    MetaPayload -- "Propagates" --> ExtractMeta

    style ClientSpan stroke-dasharray: 5 5
    style SeamSpan stroke-dasharray: 5 5
    style DelegateSpan stroke-dasharray: 5 5
    style ChildToolSpan stroke-dasharray: 5 5
```
Sources: [tests/server/telemetry/test_provider_tracing.py:16-137]()

## Logging Integration

FastMCP integrates with Python's standard `logging` module and OpenTelemetry's logging instrumentation to correlate log messages with active traces [docs/servers/telemetry.mdx:73-75]().

### Exporting Server Logs
When using Python's `logging` inside tools, logs can be exported via OpenTelemetry [docs/servers/telemetry.mdx:81-110]() by installing `opentelemetry-instrumentation-logging` and configuring your environment:

```python
import logging
from fastmcp import FastMCP

logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger("inventory")
mcp = FastMCP("Inventory")

@mcp.tool
def stock_count(sku: str) -> int:
    """Return available stock."""
    logger.info("Checking inventory", extra={"product_sku": sku})
    return {"WIDGET": 12}.get(sku, 0)
```
To permit FastMCP's internal logs (`fastmcp.*`) to reach the root OpenTelemetry log handler, set `FASTMCP_LOG_ENABLED=false` before launch. This disables FastMCP's default console logger configuration [docs/servers/telemetry.mdx:104]().

### Client-Side Logging Notifications
Tools can emit protocol-level log notifications directly to the client via `ctx.debug()`, `ctx.info()`, `ctx.warning()`, and `ctx.error()` [docs/servers/telemetry.mdx:119](). These server-side notifications are recorded at `DEBUG` level on the `fastmcp.server.context.to_client` logger [docs/servers/telemetry.mdx:119]().

Sources: [docs/servers/telemetry.mdx:73-120]()

## Configuration and Tooling

### Setup via CLI
The `fastmcp` CLI works with standard OpenTelemetry environment variables and auto-instrumentation packages [docs/servers/telemetry.mdx:40-67]():

```bash
export OTEL_SERVICE_NAME=my-fastmcp-server
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317

opentelemetry-instrument fastmcp run server.py
```

Any OTLP-compatible backend (Jaeger, Zipkin, Grafana Tempo, Datadog) can capture these traces without code modifications [docs/servers/telemetry.mdx:67]().

Sources: [docs/servers/telemetry.mdx:40-67]()

---

# Page: Contrib Extensions

# Contrib Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/server/server.py](fastmcp_slim/fastmcp/server/server.py)
- [tests/server/middleware/test_middleware.py](tests/server/middleware/test_middleware.py)

</details>



The `fastmcp.contrib` package contains community-contributed extensions that provide high-level patterns for building and managing MCP servers. These extensions simplify class-based component registration, enable bulk execution of tools, and provide administrative HTTP interfaces for runtime server management.

While these modules extend FastMCP's functionality, they are not officially maintained by the core team and may have different stability guarantees or additional dependencies.

Sources: [fastmcp_slim/fastmcp/server/server.py:1-196]()

---

## MCPMixin: Class-Based Registration

The `MCPMixin` system allows developers to define MCP tools, resources, and prompts as methods within a class. This is particularly useful for maintaining state within a class instance and registering multiple instances of the same class with unique prefixes to avoid name collisions.

### Implementation Details

The system uses decorators to attach metadata to class methods, which are later scanned by the mixin's registration methods.

*   **Decorators**: `@mcp_tool` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:43-81](), `@mcp_resource` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:83-127](), and `@mcp_prompt` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:129-166]() store configuration in private attributes on the function object using keys like `_mcp_tool_registration`, `_mcp_resource_registration`, and `_mcp_prompt_registration` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:15-17]().
*   **Validation**: Decorators validate keyword arguments against the underlying `Tool.from_function`, `Resource.from_function`, and `Prompt.from_function` signatures at decoration time using `inspect.signature` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:30-40]().
*   **Registration**: The `MCPMixin` class provides methods to iterate over an instance's members and register them with a `FastMCP` server [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:169-177]().

### Data Flow: Mixin Registration

The following diagram illustrates how `MCPMixin` bridges the gap between class-defined methods and the `FastMCP` server registration system.

**Mixin Registration Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserClass["User Class"] -- "defines" --> Methods["Methods"]
        Methods -- "decorated with" --> MCPConfig["MCP Config"]
    end

    subgraph "CodeEntitySpace"
        UserClassMixin["UserClass[MCPMixin]"] -- "calls" --> RegisterAll["register_all(server)"]
        RegisterAll -- "scans" --> ToolAttr["mcp_tool_attr[_mcp_tool_registration]"]
        RegisterAll -- "scans" --> ResAttr["mcp_res_attr[_mcp_resource_registration]"]
        RegisterAll -- "scans" --> PromptAttr["mcp_prompt_attr[_mcp_prompt_registration]"]
        
        ToolAttr -- "calls" --> AddTool["server.add_tool()"]
        ResAttr -- "calls" --> AddRes["server.add_resource()"]
        PromptAttr -- "calls" --> AddPrompt["server.add_prompt()"]
    end
```
Sources: [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:15-177]()

### Key Functions and Classes

| Entity | Description |
| :--- | :--- |
| `MCPMixin` | Base class providing `register_all`, `register_tools`, `register_resources`, and `register_prompts` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:169-177](). |
| `@mcp_tool` | Decorator for marking a method as a tool. Supports `name`, `enabled`, and additional `kwargs` forwarded to `Tool.from_function` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:43-81](). |
| `@mcp_resource` | Decorator for marking a method as a resource. Requires a `uri`. Supports `name`, `enabled`, and additional `kwargs` forwarded to `Resource.from_function` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:83-127](). |
| `@mcp_prompt` | Decorator for marking a method as a prompt. Supports `name`, `enabled`, and additional `kwargs` forwarded to `Prompt.from_function` [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:129-166](). |

Sources: [fastmcp_slim/fastmcp/contrib/mcp_mixin/mcp_mixin.py:43-177]()

---

## BulkToolCaller

The `BulkToolCaller` extension provides a mechanism for clients to execute multiple tool calls in a single request. This is implemented as a specialized MCP tool that wraps an internal `Client` to call other tools on the same server.

### Execution Logic

1.  **Initialization**: When registered via `register_tools`, it prepares to route calls back to the host `FastMCP` server.
2.  **Execution**: It iterates through the requested tool calls and executes them.
3.  **Error Handling**: Supports a `continue_on_error` flag. If `False`, execution stops at the first failure.
4.  **Recursion Prevention**: The implementation prevents infinite loops by managing which tools can be called in bulk.

**Bulk Tool Call Data Flow**
```mermaid
sequenceDiagram
    participant Client as "External MCP Client"
    participant BTC as "BulkToolCaller (Tool)"
    participant InnerClient as "Internal FastMCP Client"
    participant Server as "FastMCP Server (Local Tools)"

    Client->>BTC: "call_tools_bulk(tool_calls=[...])"
    loop "for each tool_call"
        BTC->>InnerClient: "call_tool_mcp(name, args)"
        InnerClient->>Server: "Execute Local Tool"
        Server-->>InnerClient: "ToolResult"
        InnerClient-->>BTC: "CallToolRequestResult"
    end
    BTC-->>Client: "List[CallToolRequestResult]"
```

Sources: `tests/contrib/test_bulk_tool_caller.py`

---

## ComponentManager

The `ComponentManager` provides an administrative HTTP interface to enable or disable tools, resources, and prompts at runtime. This is useful for feature flagging or dynamic server reconfiguration without restarts.

### Configuration and Routes

The manager is initialized via `set_up_component_manager(server)` [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:22-24](). It registers several POST endpoints on the server's HTTP application [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:141-148]().

| Endpoint | Method | Component Type |
| :--- | :--- | :--- |
| `/tools/{name}/enable` | POST | Tool [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:142]() |
| `/tools/{name}/disable` | POST | Tool [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:143]() |
| `/resources/{uri:path}/enable` | POST | Resource / Template [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:144]() |
| `/resources/{uri:path}/disable` | POST | Resource / Template [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:145]() |
| `/prompts/{name}/enable` | POST | Prompt [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:146]() |
| `/prompts/{name}/disable` | POST | Prompt [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:147]() |

### Implementation Details

*   **Dynamic State**: The routes directly invoke `server.enable()` or `server.disable()` to update the server's internal registry [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:174-185]().
*   **Resource Handling**: Automatically detects if a resource URI is a template (contains `{}`) and updates the components accordingly [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:161-164]().
*   **Authentication**: Routes use the serving server's authentication provider. `_ComponentManagerAuth` middleware [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:55-98]() applies the appropriate authentication and scope requirements, potentially adding extra scopes specified during setup [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:77-79]().

**Component Management Architecture**
```mermaid
graph LR
    subgraph "HTTPRequestSpace"
        Req["POST /tools/test_tool/disable?version=1.0"]
    end

    subgraph "CodeEntitySpace"
        Req -- "routes to" --> Endpoint["_make_endpoint(server, 'tool', 'disable')"]
        Endpoint -- "extracts" --> Extracted["name='test_tool', version='1.0'"]
        Endpoint -- "calls" --> ServerDisable["server.disable(names={'test_tool'}, components={'tool'}, version=VersionSpec(eq='1.0'))"]
    end

    subgraph "FastMCPServerCore"
        ServerDisable -- "updates" --> Registry["Internal Component Registry"]
        Registry -- "filters" --> ListTools["list_tools()"]
    end
```
Sources: [fastmcp_slim/fastmcp/contrib/component_manager/component_manager.py:1-185](), [tests/contrib/test_component_manager.py:1-172]()

---

# Page: LLM Provider Integrations

# LLM Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/showcase.mdx](docs/community/showcase.mdx)
- [docs/integrations/permit.mdx](docs/integrations/permit.mdx)
- [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py](fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py)
- [tests/client/sampling/handlers/test_google_genai_handler.py](tests/client/sampling/handlers/test_google_genai_handler.py)

</details>



## Purpose and Scope
This page covers integrations between FastMCP clients/servers and major LLM providers (Anthropic, OpenAI, Google Gemini, Pydantic AI, and ChatGPT). It details how FastMCP servers can act as remote tool sources for external LLMs, and how FastMCP clients leverage provider SDKs via sampling handlers (`sampling/createMessage`) to execute agentic loops and tool calls.

## Provider Overview

The integration landscape consists of two primary patterns:
1. **Server-as-Tool-Source**: Exposing a FastMCP server via HTTP/SSE so that an LLM provider's API can call its tools directly.
2. **Client-Side Sampling**: Using a provider's SDK within a FastMCP client to handle `sampling/createMessage` requests, allowing the LLM to generate content or call tools during a session.

| Provider | Supported API | Primary Integration Mode |
| :--- | :--- | :--- |
| **Anthropic** | Messages API | Server-as-Tool-Source (SSE/HTTP) [docs/integrations/anthropic.mdx:11-15]() |
| **OpenAI** | Responses API | Server-as-Tool-Source (HTTP) [docs/integrations/openai.mdx:11-17]() |
| **Google Gemini** | Gemini SDK & `GoogleGenaiSamplingHandler` | Client-Side Sampling & Native MCP Support [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-78]() |
| **Pydantic AI** | Pydantic AI Agents | Model & Tool Integration [docs/integrations/pydantic_ai.mdx:1-10]() |
| **ChatGPT** | Chat & Deep Research | Remote HTTP Connector [docs/integrations/chatgpt.mdx:8-9]() |

Sources: [docs/integrations/anthropic.mdx:11-15](), [docs/integrations/openai.mdx:11-17](), [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-78]()

---

## Anthropic Integration

Anthropic's Messages API supports MCP servers as remote tool sources using the `mcp_servers` parameter. This requires the server to be deployed to a public URL using either SSE or Streamable HTTP transports.

### Data Flow: Anthropic Messages API to FastMCP

**Anthropic-FastMCP Interaction**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["User: 'Roll dice'"]
        Claude["ClaudeModel"]
    end

    subgraph "CodeEntitySpace"
        AnthropicSDK["anthropic.Anthropic()"]
        FastMCPServer["FastMCP(name='Dice Roller')"]
        RollDice["@mcp.tool: roll_dice"]
    end

    UserPrompt --> AnthropicSDK
    AnthropicSDK -->|"mcp_servers=[{'url': '...'}]"| Claude
    Claude -->|"HTTP POST /mcp/tools/call"| FastMCPServer
    FastMCPServer --> RollDice
    RollDice -->|"Return [4, 2, 6]"| FastMCPServer
    FastMCPServer -->|"200 OK (JSON)"| Claude
    Claude -->|"Final Response"| UserPrompt
```
Sources: [docs/integrations/anthropic.mdx:21-34](), [docs/integrations/anthropic.mdx:76-101]()

### Anthropic Sampling Handler
The `AnthropicSamplingHandler` class allows a FastMCP client to use the Anthropic API for sampling requests. It converts `SamplingMessage` objects into Anthropic's `MessageParam` format and handles tool calls.

**Anthropic Sampling Handler Data Flow**
```mermaid
graph TD
    Client["FastMCPClient"] --> Request{"Sampling Request"}
    Request --> Handler["AnthropicSamplingHandler"]
    Handler --> ConvMsg{"_convert_to_anthropic_messages"}
    ConvMsg --> MsgParam["Anthropic MessageParam"]
    Handler --> SelModel{"_select_model_from_preferences"}
    SelModel --> ModelParam["Anthropic ModelParam"]
    Handler --> ConvTools{"_convert_tools_to_anthropic"}
    ConvTools --> ToolParam["Anthropic ToolParam"]
    Handler --> ConvChoice{"_convert_tool_choice_to_anthropic"}
    ConvChoice --> ChoiceParam["Anthropic ToolChoiceParam"]
    Handler --> CreateCall["client.messages.create(**kwargs)"]
    CreateCall --> Api["Anthropic API"]
    Api --> Resp["Anthropic Message Response"]
    Resp --> ResConv{"_message_to_create_message_result"}
    ResConv --> FastResult["FastMCP CreateMessageResult"]
```
Sources: [fastmcp_slim/fastmcp/client/sampling/handlers/anthropic.py:98-151]()

---

## OpenAI Integration

OpenAI supports MCP tools specifically through the **Responses API**. Unlike the standard Chat Completions API, the Responses API can query a `list_tools` endpoint and expose those functions to the agent.

**OpenAI Tool Invocation**
```mermaid
sequenceDiagram
    participant O as OpenAI Responses API
    participant S as FastMCP Server
    participant T as @mcp.tool

    O->>S: GET /mcp/tools (list_tools)
    S-->>O: JSON Schema of tools
    O->>S: POST /mcp/tools/call { "name": "roll_dice", "arguments": {...} }
    S->>T: Execute roll_dice()
    T-->>S: Result: [1, 6]
    S-->>O: { "content": [...] }
```
Sources: [docs/integrations/openai.mdx:81-103]()

---

## Google Gemini Integration

Google's Gemini SDK provides native support for `fastmcp.Client` objects via `GoogleGenaiSamplingHandler` [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-78]().

### Implementation Details
* **`GoogleGenaiSamplingHandler`**: Manages conversion of `SamplingMessage` to `UserContent` or `ModelContent` [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:90-96]().
* **Media Support**: Converts `ImageContent` and `AudioContent` into Gemini `Part` and `Blob` types [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:199-250]().
* **Tool Schema Pruning**: Prunes `title` fields from tool schemas (`_convert_tool_to_google_genai`) to prevent `MALFORMED_FUNCTION_CALL` errors in Gemini [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:148-166]().

**Gemini SDK to FastMCP Client**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt2["User: 'Analyze image'"]
        GenAIModel["Gemini Model"]
    end

    subgraph "CodeEntitySpace"
        GenAIClient["google.genai.Client()"]
        GenerateContent["aio.models.generate_content"]
        McpSession["mcp_client.session"]
        SamplingHandler["GoogleGenaiSamplingHandler"]
    end

    UserPrompt2 --> GenAIClient
    GenAIClient --> GenerateContent
    GenerateContent -->|"tools=[mcp_client.session]"| McpSession
    McpSession -->|"sampling/createMessage"| SamplingHandler
    SamplingHandler -->|"Convert to Part"| GenAIClient
```
Sources: [fastmcp_slim/fastmcp/client/sampling/handlers/google_genai.py:58-166](), [tests/client/sampling/handlers/test_google_genai_handler.py:1-45]()

---

## Pydantic AI Integration

FastMCP integrates with Pydantic AI agents to seamlessly expose FastMCP tools, resources, and prompts to Pydantic AI models. Pydantic AI models can leverage FastMCP server sessions as tool definitions, automatically handling type validation, docstring extraction, and JSON schema generation through Pydantic models.

Sources: [docs/integrations/pydantic_ai.mdx:1-15]()

---

## ChatGPT Integration

ChatGPT supports MCP servers through remote HTTP connections in two distinct modes:
1. **Chat Mode**: Requires Developer Mode to allow interactive use of MCP tools registered via a connector [docs/integrations/chatgpt.mdx:10-12]().
2. **Deep Research Mode**: Requires implementation of `search` and `fetch` tools [docs/integrations/chatgpt.mdx:111-118]().

### Deep Research Pattern
* **`search(query: str)`**: Returns `{"ids": [...]}` [docs/integrations/chatgpt.mdx:124-132]().
* **`fetch(id: str)`**: Returns full record data [docs/integrations/chatgpt.mdx:134-147]().

Sources: [docs/integrations/chatgpt.mdx:8-35](), [docs/integrations/chatgpt.mdx:119-147]()

---

## OAuth and Token Management

For HTTP-based LLM provider integrations, FastMCP provides authentication helpers:
* **`OAuth` Helper**: Manages Authorization Code Flow with PKCE [docs/clients/auth/oauth.mdx:38-48]().
* **`BearerAuth`**: Simplifies static JWT or API key usage [docs/clients/auth/bearer.mdx:58-71]().
* **Token Security**: Employs `FernetEncryptionWrapper` with `DiskStore` or `RedisStore` for token persistence [docs/clients/auth/oauth.mdx:107-123]().

Sources: [docs/clients/auth/oauth.mdx:16-123](), [docs/clients/auth/bearer.mdx:16-22]()

---

# Page: Component Versioning

# Component Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/apps/architecture.mdx](docs/apps/architecture.mdx)
- [docs/apps/fastmcp-app.mdx](docs/apps/fastmcp-app.mdx)
- [fastmcp_slim/fastmcp/apps/app.py](fastmcp_slim/fastmcp/apps/app.py)
- [fastmcp_slim/fastmcp/server/providers/addressing.py](fastmcp_slim/fastmcp/server/providers/addressing.py)
- [fastmcp_slim/fastmcp/server/providers/base.py](fastmcp_slim/fastmcp/server/providers/base.py)
- [fastmcp_slim/fastmcp/tools/base.py](fastmcp_slim/fastmcp/tools/base.py)
- [tests/apps/test_tool_names.py](tests/apps/test_tool_names.py)
- [tests/server/providers/test_addressing.py](tests/server/providers/test_addressing.py)

</details>



Component versioning in FastMCP allows developers to maintain multiple implementations of tools, resources, and prompts under a single identifier within a single codebase. This system enables serving different API versions (e.g., `v1` and `v2`) from the same server by using version-based routing and filtering.

## Version Semantics and Comparison

FastMCP uses a robust versioning logic that prioritizes PEP 440 semantic versioning but gracefully falls back to lexicographic string comparison for non-standard formats like dates [fastmcp_slim/fastmcp/utilities/versions.py:1-13]().

### VersionKey and Sorting Logic
The `VersionKey` class handles the comparison logic for versions [fastmcp_slim/fastmcp/utilities/versions.py:124-132]():
1.  **None (Unversioned):** Sorts lowest [fastmcp_slim/fastmcp/utilities/versions.py:170-174]().
2.  **PEP 440:** Versions like `1.0`, `1.9`, and `1.10` are compared semantically (where `1.10 > 1.9`) [fastmcp_slim/fastmcp/utilities/versions.py:179-183]().
3.  **Normalization:** The `v` prefix (e.g., `v1.0`) is automatically stripped for comparison [fastmcp_slim/fastmcp/utilities/versions.py:143-147]().
4.  **String Fallback:** Invalid PEP 440 strings (e.g., `2024-01-01`) use lexicographic comparison [fastmcp_slim/fastmcp/utilities/versions.py:184-188]().

### Deterministic Selection
When multiple versions match a request, FastMCP selects the highest version. To ensure stability when two versions are semantically equivalent (e.g., `1` and `1.0`), a `version_sort_key` provides a total ordering by using the raw string as a tie-breaker [fastmcp_slim/fastmcp/utilities/versions.py:135-142]().

Diagram: Version Sorting and Selection Code Entities
```mermaid
graph TD
    StartComparison["StartComparison"] --> IsNone{"Is Version None?"}
    IsNone -- "Yes" --> SortLowest["VersionKey sorts lowest"]
    IsNone -- "No" --> IsPEP440{"Is valid PEP 440?"}
    IsPEP440 -- "Yes" --> SemanticComp["Semantic Comparison via VersionKey"]
    IsPEP440 -- "No" --> LexicographicComp["Lexicographic String Comparison"]
    SemanticComp --> TieBreak["version_sort_key tie-break with raw string"]
    LexicographicComp --> TieBreak
    TieBreak --> FinalOrder["Final Order Resolution"]
```
Sources: [fastmcp_slim/fastmcp/utilities/versions.py:124-191](), [tests/server/versioning/test_versioning.py:135-143]()

## Declaring Versions

Versions are declared using the `version` parameter in component decorators.

| Component Type | Decorator Example |
| :--- | :--- |
| **Tool** | `@mcp.tool(version="1.0")` |
| **Resource** | `@mcp.resource("uri://path", version="2.0")` |
| **Prompt** | `@mcp.prompt(version="1.1")` |

### The "All or Nothing" Rule
For a given component name (or URI), you must either version **all** implementations or **none** of them. The `FastMCPComponent` base class defines the shared surface — `name`, `version`, `tags`, and `meta` — and critically the `key` property which is the canonical MCP identity [fastmcp_slim/fastmcp/utilities/components.py:100-101](). Overrides in `Resource` [fastmcp_slim/fastmcp/resources/base.py:100-101]() and `ResourceTemplate` [fastmcp_slim/fastmcp/resources/template.py:34-35]() handle URI-based identity, and `.key` includes the version suffix so variants of the same component don't falsely collide [fastmcp_slim/fastmcp/utilities/components.py:100-101]().

Sources: [fastmcp_slim/fastmcp/utilities/components.py:100-101](), [fastmcp_slim/fastmcp/resources/base.py:100-101](), [fastmcp_slim/fastmcp/resources/template.py:34-35](), [tests/server/versioning/test_versioning.py:89-91]()

## VersionFilter and API Surfaces

The `VersionFilter` transform is the primary mechanism for creating versioned API surfaces. It allows a single `LocalProvider` containing all versions to be shared across multiple `FastMCP` server instances, each exposing a specific range.

### Filter Parameters
`VersionSpec` (used by filters) accepts three primary constraints [fastmcp_slim/fastmcp/utilities/versions.py:38-49]():
*   `gte`: Greater than or equal to.
*   `lt`: Less than (exclusive).
*   `eq`: Exact version match (PEP 440-normalized and `v`-prefix insensitive) [fastmcp_slim/fastmcp/utilities/versions.py:42-44]().

Diagram: Version Filter Component Architecture Mapping
```mermaid
classDiagram
    class FastMCP {
        +add_transform(transform)
        +list_tools()
    }
    class VersionFilter {
        +version_gte: str
        +version_lt: str
        +include_unversioned: bool
        +list_tools(tools)
    }
    class VersionSpec {
        +gte: str
        +lt: str
        +eq: str
        +matches(version)
    }
    class VersionKey {
        +_parsed: Version|str
        +__lt__(other)
    }
    FastMCP --> VersionFilter : "uses via transforms"
    VersionFilter --> VersionSpec : "internal logic"
    VersionSpec --> VersionKey : "compares via"
```

**Implementation Example: Serving v1 and v2**
```python
from fastmcp import FastMCP
from fastmcp.server.providers import LocalProvider
from fastmcp.utilities.versions import VersionFilter

# Shared components
components = LocalProvider()

@components.tool(version="1.0")
def search(q: str): ...

@components.tool(version="2.0")
def search(q: str, limit: int = 10): ...

# Server 1: v1.x only
api_v1 = FastMCP("V1", providers=[components])
api_v1.add_transform(VersionFilter(version_lt="2.0"))

# Server 2: v2.x and above
api_v2 = FastMCP("V2", providers=[components])
api_v2.add_transform(VersionFilter(version_gte="2.0"))
```
Sources: [fastmcp_slim/fastmcp/utilities/versions.py:31-54](), [tests/server/versioning/test_versioning.py:158-185]()

## Protocol Era Versioning

FastMCP tracks the current MCP Protocol version while serving earlier handshake versions alongside it. A FastMCP server negotiates the protocol era each client speaks — the sessionless `2026-07-28` era and earlier session-based eras are both handled by the same server [docs/development/releases.mdx:23-23]().

New features and conventions from the spec flow through to FastMCP as they land. For example, authentication and elicitation features may depend on the protocol era negotiated during the handshake [docs/development/releases.mdx:23-23]().

Sources: [docs/development/releases.mdx:23-23]()

## Versioning and Mounting

When a child server is mounted onto a parent, the parent's transforms (including `VersionFilter`) apply to all components, including those from the child.

1.  The parent applies namespacing (if any) to the child's tools via `Namespace` transform.
2.  The `VersionFilter` evaluates the `version` attribute of the component, regardless of the new namespaced name.
3.  Components that fall outside the parent's allowed range are hidden from the final tool/resource list.

Diagram: Mounted Versioned Tool Data Flow
```mermaid
graph LR
    subgraph ChildServer["Child Server"]
        T1["Tool(name='process', version='1.0')"]
    end
    subgraph ParentServerTransforms["Parent Server Transforms"]
        N["Namespace('child')"]
        VF["VersionFilter(version_lt='2.0')"]
    end
    T1 --> N
    N -->|"child_process (v1.0)"| VF
    VF -->|"Visible to Client"| C["Client"]
```
Sources: [fastmcp_slim/fastmcp/utilities/components.py:100-101](), [fastmcp_slim/fastmcp/utilities/versions.py:55-87]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/docs/SKILL.md](.agents/skills/docs/SKILL.md)
- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [docs/development/releases.mdx](docs/development/releases.mdx)
- [docs/docs.json](docs/docs.json)

</details>



This page provides technical reference material for the FastMCP project, including project metadata, core code entities, development workflow, and repository automation. FastMCP is a comprehensive Python framework (Python ≥3.10) for building Model Context Protocol (MCP) servers and clients [AGENTS.md:5-5]().

As a parent page, this section introduces high-level reference areas. For detailed information, see the child pages:
- **Project Structure**: Repository layout, key modules, and package organization [Project Structure](#8.1).
- **Dependencies and Import Performance**: Core dependencies, optional dependencies, and slim package boundaries [Dependencies and Import Performance](#8.2).
- **CI/CD and Automation**: GitHub Actions workflows, composite actions, and release processes [CI/CD and Automation](#8.3).
- **Contributing and Agent Skills**: Developer workflow guidelines, `.agents` and `.claude` skills, and test conventions [Contributing and Agent Skills](#8.4).
- **Changelog and Version History**: Tracking changes across FastMCP versions and protocol era transitions [Changelog and Version History](#8.5).
- **Agentic Maintenance Automation**: Overview of the agentic triage stack and maintenance workflows [Agentic Maintenance Automation](#8.6).

Sources: [AGENTS.md:1-42](), [docs/docs.json:1-100]()

## Project Metadata

FastMCP is maintained by Prefect and serves as a standard framework for the MCP ecosystem. It is distributed via a workspace containing specialized packages to optimize for different use cases [pyproject.toml:72-73]().

| Attribute | Value |
|-----------|-------|
| Package Name | `fastmcp` [pyproject.toml:2-2]() |
| Python Version | `>=3.10` [AGENTS.md:5-5]() |
| Primary Documentation | `gofastmcp.com` [.agents/skills/docs/SKILL.md:3-3]() |
| Repository | `https://github.com/PrefectHQ/fastmcp` [docs/development/releases.mdx:31-31]() |
| License | `Apache-2.0` [pyproject.toml:8-8]() |

Sources: [AGENTS.md:1-5](), [pyproject.toml:2-73](), [.agents/skills/docs/SKILL.md:1-10]()

## Core MCP Objects and Relationships

The following diagram illustrates how primary server classes manage various MCP component types and their shared identity logic. FastMCP components utilize a shared base class to ensure consistent identity via the `.key` property [AGENTS.md:88-88]().

### Component Identity and Hierarchy

```mermaid
graph TD
    subgraph "MCP Components (FastMCPComponent)"
        Tool["Tool<br/>fastmcp_slim/fastmcp/tools/"]
        Resource["Resource<br/>fastmcp_slim/fastmcp/resources/"]
        ResTemplate["Resource Template<br/>fastmcp_slim/fastmcp/resources/"]
        Prompt["Prompt<br/>fastmcp_slim/fastmcp/prompts/"]
    end

    FastMCP["class FastMCP<br/>fastmcp_slim/fastmcp/server/server.py"] -- "Registers" --> Tool
    FastMCP -- "Registers" --> Resource
    FastMCP -- "Registers" --> ResTemplate
    FastMCP -- "Registers" --> Prompt

    Base["FastMCPComponent<br/>fastmcp_slim/fastmcp/utilities/components.py"] -- "Defines .key identity" --> Tool
    Base -- "Defines .key identity" --> Resource
    Base -- "Defines .key identity" --> Prompt
```

Sources: [AGENTS.md:83-89]()

## Development Workflow

FastMCP utilizes `uv` for dependency management and `prek` for static analysis and linting [AGENTS.md:12-33](). For complete contribution guides, see [Contributing and Agent Skills](#8.4).

### Required Commands

| Phase | Command | Purpose |
|-------|---------|---------|
| **Install** | `uv sync` | Synchronize dependencies and virtual environment [AGENTS.md:12-12]() |
| **Test** | `uv run pytest tests/...` | Run relevant tests with selective execution [AGENTS.md:18-20]() |
| **Static Analysis** | `uv run prek run --all-files` | Execute static analysis checks including Ruff, Prettier, Ty, and Gitleaks [AGENTS.md:35-39]() |

### Code Entity Space Mapping

The following diagram bridges natural language system concepts to their concrete code entities in the repository:

### System to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Srv["MCP Server"]
        Cli["Client SDK"]
        Docs["Documentation Site"]
        StaticAnalysis["Static Analysis Hooks"]
        Tests["Test Suite"]
    end

    subgraph "Code Entity Space"
        FastMCP_Cls["class FastMCP<br/>fastmcp_slim/fastmcp/server/server.py"]
        Client_Dir["fastmcp_slim/fastmcp/client/"]
        Docs_Dir["docs/"]
        Prek_Tool["Workspace Configuration<br/>pyproject.toml"]
        Pytest_Tool["Pytest Configuration<br/>pyproject.toml"]
    end

    Srv --- FastMCP_Cls
    Cli --- Client_Dir
    Docs --- Docs_Dir
    StaticAnalysis --- Prek_Tool
    Tests --- Pytest_Tool
```

Sources: [AGENTS.md:12-42](), [pyproject.toml:72-73]()

## Repository Organization

The codebase is organized into functional modules that separate server, client, and shared utility logic across workspace packages [AGENTS.md:45-62](). For detailed package layouts, see [Project Structure](#8.1).

| Path | Purpose |
|------|---------|
| `fastmcp_slim/fastmcp/` | Core library source code, including server, client, tools, resources, prompts, and CLI [AGENTS.md:49-59]() |
| `fastmcp_remote/` | Standalone package for bridging STDIO-only MCP hosts to remote HTTP/SSE servers [AGENTS.md:45-48]() |
| `fastmcp_tasks/` | Background task execution for FastMCP servers via protocol extensions [AGENTS.md:45-48]() |
| `tests/` | Pytest suite for unit, integration, and conformance tests [AGENTS.md:60-60]() |
| `docs/` | Mintlify documentation source files [AGENTS.md:61-61]() |

Sources: [AGENTS.md:45-62]()

## CI/CD and Automation

FastMCP employs GitHub Actions automation, release skills, and agentic workflows to maintain code quality and publication consistency. For full details on workflows and release procedures, see [CI/CD and Automation](#8.3) and [Agentic Maintenance Automation](#8.6).

*   **Release Management**: Governed by `.agents/skills/release/SKILL.md`, coordinating changelog entries, version tagging, and package/documentation publishing [/.agents/skills/release/SKILL.md:1-20]().
*   **Documentation Pipeline**: Mintlify builds documentation from `docs/` on the `published-docs` branch [.agents/skills/docs/SKILL.md:8-8]().
*   **Issue/PR Templates**: Standardized templates guide bug reports and enhancement requests.

Sources: [.agents/skills/docs/SKILL.md:1-20](), [.agents/skills/release/SKILL.md:1-20](), [docs/development/releases.mdx:33-52]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/docs/SKILL.md](.agents/skills/docs/SKILL.md)
- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [docs/development/releases.mdx](docs/development/releases.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/python-sdk-pages.json](docs/python-sdk-pages.json)
- [docs/python-sdk/fastmcp-apps-app.mdx](docs/python-sdk/fastmcp-apps-app.mdx)
- [docs/python-sdk/fastmcp-apps-file_upload.mdx](docs/python-sdk/fastmcp-apps-file_upload.mdx)
- [docs/python-sdk/fastmcp-apps-generative.mdx](docs/python-sdk/fastmcp-apps-generative.mdx)
- [docs/python-sdk/fastmcp-cli-cli.mdx](docs/python-sdk/fastmcp-cli-cli.mdx)
- [docs/python-sdk/fastmcp-cli-client.mdx](docs/python-sdk/fastmcp-cli-client.mdx)
- [docs/python-sdk/fastmcp-cli-deploy-state.mdx](docs/python-sdk/fastmcp-cli-deploy-state.mdx)
- [docs/python-sdk/fastmcp-cli-discovery.mdx](docs/python-sdk/fastmcp-cli-discovery.mdx)
- [docs/python-sdk/fastmcp-client-auth-client_credentials.mdx](docs/python-sdk/fastmcp-client-auth-client_credentials.mdx)
- [docs/python-sdk/fastmcp-client-auth-oauth.mdx](docs/python-sdk/fastmcp-client-auth-oauth.mdx)

</details>



This page describes the physical organization of the FastMCP repository, detailing directory layouts, package boundaries, key modules, package entry points, documentation versioning, and CI/CD release pipelines.

---

## Purpose and Scope

FastMCP is structured as a multi-package workspace managed via `uv` [pyproject.toml:1-115](). It separates core library code (`fastmcp-slim`) from optional extensions (`fastmcp-tasks`, `fastmcp-remote`) and the top-level meta-package (`fastmcp`) [pyproject.toml:52-73](). This page documents how repository directories map to system subsystems and runtime entities.

Sources: [pyproject.toml:1-115](), [pyproject.toml:52-73]()

---

## Repository Layout & Package Organization

The repository root houses multiple packages, test suites, and documentation assets [AGENTS.md:45-62](). 

```mermaid
graph TB
    Root["Repository Root"] --> Slim["fastmcp_slim/<br/>Core Library Source"]
    Root --> Tasks["fastmcp_tasks/<br/>Background Tasks Source"]
    Root --> Remote["fastmcp_remote/<br/>Remote Bridge Source"]
    Root --> Tests["tests/<br/>Pytest Suite"]
    Root --> Docs["docs/<br/>Mintlify Documentation"]
    Root --> Examples["examples/<br/>Usage Examples"]
    
    Slim --> Server["fastmcp_slim/fastmcp/server/<br/>Server Implementation"]
    Slim --> Client["fastmcp_slim/fastmcp/client/<br/>Client SDK"]
    Slim --> Tools["fastmcp_slim/fastmcp/tools/<br/>Tool Definitions"]
    Slim --> Resources["fastmcp_slim/fastmcp/resources/<br/>Resources & Templates"]
    Slim --> Prompts["fastmcp_slim/fastmcp/prompts/<br/>Prompt Templates"]
    Slim --> CLI["fastmcp_slim/fastmcp/cli/<br/>CLI Commands"]
    Slim --> Utilities["fastmcp_slim/fastmcp/utilities/<br/>Shared Utilities"]
    
    Server --> Auth["fastmcp_slim/fastmcp/server/auth/<br/>Auth Providers"]
    Server --> Middleware["fastmcp_slim/fastmcp/server/middleware/<br/>Logic Hooks"]
```
Sources: [AGENTS.md:45-62](), [pyproject.toml:72-73]()

### Core Package Subsystems

- **`fastmcp_slim/`**: The lightweight core library source containing the core server implementation, client SDK, tool/resource/prompt definitions, CLI runner, and shared utilities [AGENTS.md:47-59]().
- **`fastmcp_tasks/`**: Implements background task execution following the `io.modelcontextprotocol/tasks` extension (SEP-2663), integrating with `pydocket` [fastmcp_tasks/pyproject.toml:4-5]().
- **`fastmcp_remote/`**: Standalone bridge package exposing remote HTTP/SSE MCP servers as local stdio processes using dedicated OAuth and transport configuration [fastmcp_remote/pyproject.toml:1-51]().

Sources: [AGENTS.md:47-59](), [fastmcp_tasks/pyproject.toml:4-5](), [fastmcp_remote/pyproject.toml:1-51]()

---

## Mapping Architecture to Code

To bridge high-level Model Context Protocol concepts to the codebase, the following diagrams link natural language entities to concrete Python classes and functions.

### Component Identity Mapping

This diagram maps abstract MCP component types to the unified `FastMCPComponent` base class and its canonical `.key` property implementation [AGENTS.md:79-88]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        T["Tool"]
        R["Resource"]
        RT["ResourceTemplate"]
        P["Prompt"]
    end

    subgraph "CodeEntitySpace"
        FMC["FastMCPComponent"]
        K["item.key"]
    end

    T -- "inherits" --> FMC
    R -- "inherits" --> FMC
    RT -- "inherits" --> FMC
    P -- "inherits" --> FMC
    FMC -- "exposes" --> K
```
Sources: [AGENTS.md:79-88]()

### Transport and Authentication Resolution

This diagram maps remote server configurations to the underlying client transport and authentication implementation classes.

```mermaid
graph TD
    subgraph "ConfigurationSpace"
        RC["fastmcp-remote"]
        URL["url (http/https)"]
        AUTH["auth (oauth/none)"]
    end

    subgraph "CodeEntitySpace"
        SHT["StreamableHttpTransport"]
        SSET["SSETransport"]
        OA["OAuthProvider"]
    end

    URL -- "http scheme" --> SHT
    URL -- "sse choice" --> SSET
    AUTH -- "oauth mode" --> OA
    RC -- "configures" --> SHT
    RC -- "configures" --> SSET
    RC -- "configures" --> OA
```
Sources: [fastmcp_remote/pyproject.toml:1-51](), [docs/python-sdk/fastmcp-client-transports-stdio.mdx:1-10](), [docs/python-sdk/fastmcp-client-auth-oauth.mdx:1-10]()

Sources: [AGENTS.md:79-88](), [fastmcp_remote/pyproject.toml:1-51]()

---

## Package Entry Points

The workspace exposes standard executable entry points defined in package configuration metadata:

| Entry Point | Source Module | Purpose |
| :--- | :--- | :--- |
| `fastmcp` | `fastmcp.cli:app` | Main command-line interface for running servers, inspections, and local development tools [fastmcp_slim/pyproject.toml:48](). |
| `fastmcp-remote` | `fastmcp_remote.cli:main` | Standalone stdio-to-remote bridge for HTTP/SSE servers [fastmcp_remote/pyproject.toml:48](). |

Sources: [fastmcp_slim/pyproject.toml:48](), [fastmcp_remote/pyproject.toml:48]()

---

## Documentation Versioning and Python SDK Reference Generation

Project documentation is built with Mintlify from the `docs/` directory [docs/docs.json:1-2](), [.agents/skills/docs/SKILL.md:8-9]().

- **Versioned Documentation**: The site maintains historical documentation snapshots under `docs/v2/` and `docs/v3/`, while current development targets `v4/` [docs/docs.json:85-100](), [.agents/skills/docs/SKILL.md:81-81]().
- **Python SDK Reference Generation**: The `docs/python-sdk/` directory contains generated `.mdx` reference pages compiled automatically from docstrings and type hints within `fastmcp_slim/fastmcp/` [.agents/skills/docs/SKILL.md:8-9](). This ensures API documentation remains synchronized with core implementations such as `fastmcp_slim/fastmcp/server/server.py` and `fastmcp_slim/fastmcp/server/context.py`.

Sources: [docs/docs.json:1-100](), [.agents/skills/docs/SKILL.md:8-9]()

---

## CI/CD and Release Structure

Releases follow a dependency-ordered publishing pipeline coordinated through GitHub Actions and documented in release runbooks [docs/development/releases.mdx:44-44](), [.agents/skills/release/SKILL.md:11-14]().

1. **`fastmcp-slim`**: Core library published first.
2. **`fastmcp-tasks` & `fastmcp-remote`**: Published subsequent to `fastmcp-slim` availability on PyPI.
3. **`fastmcp`**: Top-level meta-package published last to verify dependency integrity.

Static checks rely on `prek` hooks and `gitleaks`, accompanied by cross-platform pytest suites and automated dependency upgrade checks [AGENTS.md:28-42]().

Sources: [docs/development/releases.mdx:33-45](), [.agents/skills/release/SKILL.md:11-20]()

---

# Page: Dependencies and Import Performance

# Dependencies and Import Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



This page documents FastMCP's dependency structure and import performance optimization strategies. It covers core dependencies required for basic functionality, optional dependencies for specific features, development dependencies for contributing, and the techniques FastMCP uses to minimize import overhead for server-only and client-only use cases.

For information about environment management and dependency isolation in deployed servers, see [6.4 Environment Management with uv]().

## Core Dependencies

FastMCP is split into primary packages: `fastmcp` (the full package) and `fastmcp-slim` (the core logic with minimal dependencies). The core dependencies listed below are required for the base functionality of `fastmcp-slim`.

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `mcp-types` | `>=2.0.0,<3.0.0` | MCP Protocol Type definitions [fastmcp_slim/pyproject.toml:7]() |
| `platformdirs` | `>=4.0.0` | Cross-platform directory management [fastmcp_slim/pyproject.toml:8]() |
| `pydantic[email]` | `>=2.12.0` | Data validation and schema generation [fastmcp_slim/pyproject.toml:9]() |
| `pydantic-settings`| `>=2.0.0` | Environment-based configuration management [fastmcp_slim/pyproject.toml:10]() |
| `python-dotenv` | `>=1.1.0` | `.env` file support [fastmcp_slim/pyproject.toml:11]() |
| `rich` | `>=13.9.4` | Terminal formatting and logging [fastmcp_slim/pyproject.toml:12]() |
| `typing-extensions`| `>=4.0.0` | Backports for modern typing features [fastmcp_slim/pyproject.toml:13]() |

When installing the `[server]` or `[client]` extras of `fastmcp-slim`, additional core libraries are pulled in:

| Extra | Package | Purpose |
|-------|---------|---------|
| `mcp` | `mcp>=2.3.0,<3.0.0` | Official MCP SDK [fastmcp_slim/pyproject.toml:89]() |
| `httpx2` | `httpx2>=2.5.0` | Modern HTTP client for remote transports [fastmcp_slim/pyproject.toml:88]() |
| `uvicorn` | `uvicorn>=0.35` | ASGI server for HTTP/SSE [fastmcp_slim/pyproject.toml:114]() |
| `authlib` | `authlib>=1.6.11` | OAuth/OIDC implementation [fastmcp_slim/pyproject.toml:99]() |
| `py-key-value-aio` | `>=0.4.6,<0.5.0` | Async state storage [fastmcp_slim/pyproject.toml:109]() |
| `starlette` | `>=1.0.1` | Web framework base (pinned for security) [fastmcp_slim/pyproject.toml:93]() |

Sources: [fastmcp_slim/pyproject.toml:6-117]()

### Dependency Hierarchy and Architecture

The following diagram bridges the natural language space of capabilities to code entities and their underlying package requirements within `fastmcp-slim`.

```mermaid
graph TB
    subgraph "FastMCP_Slim_Core"
        FMCore["fastmcp-slim"]
        Settings["pydantic-settings"]
        Pydantic["pydantic"]
        Rich["rich"]
    end
    
    subgraph "Protocol_and_IO"
        MCPSDK["mcp"]
        HTTPX2["httpx2"]
        Uvicorn["uvicorn"]
        Websockets["websockets"]
    end
    
    subgraph "Validation_and_Schema"
        JSONRef["jsonref"]
        JSONSchemaPath["jsonschema-path"]
        OpenAPIPydantic["openapi-pydantic"]
    end
    
    subgraph "State_and_Auth"
        Authlib["authlib"]
        PyKeyValueAIO["py-key-value-aio"]
        Joserfc["joserfc"]
    end
    
    FMCore --> Settings
    FMCore --> Pydantic
    FMCore --> Rich
    
    FMCore -- "server" --> MCPSDK
    FMCore -- "server" --> Uvicorn
    FMCore -- "server" --> Authlib
    FMCore -- "server" --> PyKeyValueAIO
    FMCore -- "server" --> Joserfc
    FMCore -- "server" --> JSONRef
    FMCore -- "server" --> JSONSchemaPath
    FMCore -- "server" --> OpenAPIPydantic
    FMCore -- "server" --> Websockets

    FMCore -- "client" --> MCPSDK
    FMCore -- "client" --> HTTPX2
    FMCore -- "client" --> Authlib
    FMCore -- "client" --> PyKeyValueAIO
    
    OpenAPIPydantic --> JSONSchemaPath
    OpenAPIPydantic --> JSONRef
```

Sources: [fastmcp_slim/pyproject.toml:6-117]()

## Import Performance and Lazy Loading

FastMCP uses advanced lazy loading via `__getattr__` at the module level to minimize cold-start times. This is particularly important for MCP servers where tool execution latency is critical.

### Lazy Import Implementation
In the main package entry point, classes like `Client`, `FastMCP`, and `FastMCPApp` are not imported until accessed. This allows users to import `fastmcp` without immediately loading the entire client or server dependency chain [fastmcp_slim/fastmcp/__init__.py:47-90]().

If a user attempts to access a feature that is not installed (e.g., calling `Client` when only `fastmcp-slim` is installed without the `[client]` extra), FastMCP raises a descriptive `ImportError` using pre-defined installation hints [fastmcp_slim/fastmcp/__init__.py:49-52](), [fastmcp_slim/fastmcp/_install_hints.py:1-18]().

Sources: [fastmcp_slim/fastmcp/__init__.py:42-90](), [fastmcp_slim/fastmcp/_install_hints.py:1-18]()

## Optional Dependencies

FastMCP provides several optional dependency groups for specialized features. These can be installed via `pip install fastmcp[feature]`.

| Feature Group | Packages | Use Case |
|--------------|----------|----------|
| `anthropic` | `anthropic>=0.48.0` | Sampling with Claude models [fastmcp_slim/pyproject.toml:70]() |
| `openai` | `openai>=1.102.0` | Sampling with OpenAI models [fastmcp_slim/pyproject.toml:95]() |
| `gemini` | `google-genai>=1.18.0` | Sampling with Google Gemini [fastmcp_slim/pyproject.toml:82]() |
| `apps` | `prefab-ui>=0.18.0` | Interactive MCP Apps [fastmcp_slim/pyproject.toml:71]() |
| `code-mode` | `pydantic-monty>=1.1,<2` | Advanced code transformations [fastmcp_slim/pyproject.toml:80]() |
| `azure` | `azure-identity>=1.16.0`, `PyJWT>=2.12.0` | Azure AD authentication [fastmcp_slim/pyproject.toml:73]() |
| `jev` | `typesafe-sdk>=0.5.7` | Type safety SDK extensions [fastmcp_slim/pyproject.toml:81]() |

Sources: [fastmcp_slim/pyproject.toml:69-117]()

## Dependency Management with uv

FastMCP utilizes `uv` for reproducible builds and workspace management. The repository is structured as a workspace containing `fastmcp`, `fastmcp-slim`, `fastmcp-remote`, and `fastmcp-tasks` [uv.lock:36-41]().

### Platform and Version Resolution
The `uv.lock` file ensures consistent environments across Python versions 3.10 through 3.15 [uv.lock:3-15](). It handles version-specific requirements, such as requiring `caio` for `aiofile` only for Python versions older than 3.11 [uv.lock:48-51]() or newer versions [uv.lock:63-73](). The `exclude-newer-package` option in `uv.lock` and `pyproject.toml` prevents `uv` from upgrading specific first-party packages or critical third-party dependencies within a certain timeframe, ensuring stability for deliberate releases [uv.lock:22-33]().

```mermaid
graph LR
    subgraph "UV_Workspace_Management"
        UVLock["uv.lock"]
        PyProjectToml["pyproject.toml"]
    end
    
    subgraph "Packages"
        FastMCP_Full["fastmcp"]
        FastMCP_Slim["fastmcp-slim"]
        FastMCP_Remote["fastmcp-remote"]
        FastMCP_Tasks["fastmcp-tasks"]
    end
    
    subgraph "Environments"
        Python3_10["Python3.10"]
        Python3_11["Python3.11"]
        Python3_12["Python3.12"]
        Python3_13["Python3.13"]
        Python3_14["Python3.14"]
        Python3_15["Python3.15"]
    end
    
    UVLock -- "locks" --> FastMCP_Full
    UVLock -- "locks" --> FastMCP_Slim
    UVLock -- "locks" --> FastMCP_Remote
    UVLock -- "locks" --> FastMCP_Tasks
    
    PyProjectToml -- "workspace" --> FastMCP_Slim
    PyProjectToml -- "workspace" --> FastMCP_Remote
    PyProjectToml -- "workspace" --> FastMCP_Tasks
    PyProjectToml -- "python" --> Python3_10
    PyProjectToml -- "python" --> Python3_11
    PyProjectToml -- "python" --> Python3_12
    PyProjectToml -- "python" --> Python3_13
    PyProjectToml -- "python" --> Python3_14
    PyProjectToml -- "python" --> Python3_15

    FastMCP_Full -- "depends" --> FastMCP_Slim
    FastMCP_Full -- "optional" --> FastMCP_Tasks
    FastMCP_Full -- "optional" --> FastMCP_Remote
```

Sources: [uv.lock:1-41](), [fastmcp_slim/pyproject.toml:1-6]()

## Import Performance Visualization

This diagram maps the relationship between core code entities and the dependencies loaded immediately versus lazily.

```mermaid
graph TD
    subgraph "Immediate_Import_Scope"
        FastMCPSettings["fastmcp.settings"]
        FastMCPLogging["fastmcp.utilities.logging"]
        FastMCPWarnings["fastmcp._warnings"]
        FastMCPCompat["fastmcp._compat"]
        FastMCPExceptions["fastmcp.exceptions"]
    end

    subgraph "Lazy_Import_Scope"
        FastMCPClass["fastmcp.FastMCP"]
        ClientClass["fastmcp.Client"]
        FastMCPAppClass["fastmcp.FastMCPApp"]
    end

    subgraph "External_Dependencies"
        MCPSDKInternal["mcp"]
        HTTPX2Client["httpx2"]
        AuthlibOAuth["authlib"]
        UvicornASGI["uvicorn"]
        PyKeyValueAIOStore["py-key-value-aio"]
    end

    FastMCPSettings --> FastMCPLogging
    FastMCPLogging --> FastMCPWarnings
    FastMCPWarnings --> FastMCPCompat
    FastMCPCompat --> FastMCPExceptions

    Immediate_Import_Scope -- "triggers_lazy_load" --> Lazy_Import_Scope

    FastMCPClass -- "requires" --> MCPSDKInternal
    FastMCPClass -- "requires" --> UvicornASGI
    FastMCPClass -- "requires" --> AuthlibOAuth
    FastMCPClass -- "requires" --> PyKeyValueAIOStore

    ClientClass -- "requires" --> MCPSDKInternal
    ClientClass -- "requires" --> HTTPX2Client
    ClientClass -- "requires" --> AuthlibOAuth
    ClientClass -- "requires" --> PyKeyValueAIOStore

    FastMCPAppClass -- "requires" --> FastMCPClass
    FastMCPAppClass -- "requires" --> "prefab-ui"
```

Sources: [fastmcp_slim/fastmcp/__init__.py:47-90](), [fastmcp_slim/pyproject.toml:69-117]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/docs/SKILL.md](.agents/skills/docs/SKILL.md)
- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [.github/actions/run-pytest/action.yml](.github/actions/run-pytest/action.yml)
- [.github/actions/setup-gitleaks/action.yml](.github/actions/setup-gitleaks/action.yml)
- [.github/actions/setup-uv/action.yml](.github/actions/setup-uv/action.yml)
- [.github/agentic/flows/agentic_intake.py](.github/agentic/flows/agentic_intake.py)
- [.github/agentic/scripts/collect_fastmcp_stack_evidence.sh](.github/agentic/scripts/collect_fastmcp_stack_evidence.sh)
- [.github/agentic/tests/test_agentic_intake.py](.github/agentic/tests/test_agentic_intake.py)
- [.github/scripts/test-ci-workflows.mjs](.github/scripts/test-ci-workflows.mjs)
- [.github/workflows/auto-close-duplicates.yml](.github/workflows/auto-close-duplicates.yml)
- [.github/workflows/auto-close-needs-mre.yml](.github/workflows/auto-close-needs-mre.yml)
- [.github/workflows/marvin-comment-on-issue.yml](.github/workflows/marvin-comment-on-issue.yml)
- [.github/workflows/marvin-comment-on-pr.yml](.github/workflows/marvin-comment-on-pr.yml)
- [.github/workflows/marvin-dedupe-issues.yml](.github/workflows/marvin-dedupe-issues.yml)
- [.github/workflows/marvin-label-triage.yml](.github/workflows/marvin-label-triage.yml)
- [.github/workflows/update-config-schema.yml](.github/workflows/update-config-schema.yml)
- [.github/workflows/update-sdk-docs.yml](.github/workflows/update-sdk-docs.yml)
- [AGENTS.md](AGENTS.md)
- [docs/development/releases.mdx](docs/development/releases.mdx)
- [docs/docs.json](docs/docs.json)
- [renovate.json](renovate.json)
- [scripts/auto_close_duplicates.py](scripts/auto_close_duplicates.py)

</details>



This document explains the continuous integration, continuous deployment, and automation systems used in the FastMCP repository. The project employs extensive automation through GitHub Actions workflows and the Marvin Context Protocol bot to maintain code quality, manage issues, generate documentation, and publish releases.

## Overview

FastMCP's CI/CD system consists of three primary automation layers:

1.  **Marvin Bot System**: An AI-powered GitHub App that performs automated triage, analysis, and interactive issue management.
2.  **Code Quality Workflows**: Static analysis, testing, and validation pipelines including cross-platform and protocol conformance checks.
3.  **Automated Maintenance**: Documentation generation, schema updates, and issue lifecycle management.

### Automation Architecture

The following diagram illustrates the flow from external triggers to the various automation workflows and the Marvin Bot infrastructure.

Title: FastMCP Automation Pipeline
```mermaid
graph TB
    subgraph "External_Triggers"
        Push["Push_to_main"]
        PR["Pull_Request"]
        Issue["Issue_or_PR_opened"]
        Release["Release_published"]
        Schedule["Scheduled_cron"]
        Comment["Issue_or_PR_Comment"]
    end
    
    subgraph "Marvin_Bot_Workflows"
        LabelTriage[".github/workflows/marvin-label-triage.yml"]
        Dedupe[".github/workflows/marvin-dedupe-issues.yml"]
        PRComment[".github/workflows/marvin-comment-on-pr.yml"]
        IssueComment[".github/workflows/marvin-comment-on-issue.yml"]
        AutoClose[".github/workflows/auto-close-duplicates.yml"]
        AutoCloseMRE[".github/workflows/auto-close-needs-mre.yml"]
    end
    
    subgraph "Quality_Workflows"
        LinkCheck[".github/workflows/require-issue-link.yml"]
        Static["prek_checks"]
        Tests["just_test"]
        SchemaCrashTest[".github/workflows/run-schema-crash-test.yml"]
    end
    
    subgraph "Maintenance_Workflows"
        SDKDocs[".github/workflows/update-sdk-docs.yml"]
        Schema[".github/workflows/update-config-schema.yml"]
        MaintenanceStatus[".github/workflows/maintenance-status.yml"]
    end
    
    subgraph "Marvin_Infrastructure"
        AppToken["MARVIN_APP_ID"]
        ClaudeAPI["ANTHROPIC_API_KEY_FOR_CI"]
        ClaudeCodeAction["anthropics/claude-code-action@v1"]
    end
    
    Issue --> LabelTriage
    Issue --> Dedupe
    PR --> LinkCheck
    Comment --> PRComment
    Comment --> IssueComment
    Schedule --> AutoClose
    Schedule --> AutoCloseMRE
    
    Push --> SDKDocs
    Push --> Schema
    Push --> MaintenanceStatus
    
    LabelTriage --> AppToken
    Dedupe --> AppToken
    PRComment --> AppToken
    IssueComment --> AppToken
    AutoClose --> AppToken
    AutoCloseMRE --> AppToken
    SDKDocs --> AppToken
    Schema --> AppToken
    MaintenanceStatus --> AppToken

    LabelTriage --> ClaudeAPI
    Dedupe --> ClaudeAPI
    PRComment --> ClaudeAPI
    IssueComment --> ClaudeAPI

    LabelTriage --> ClaudeCodeAction
    Dedupe --> ClaudeCodeAction
    PRComment --> ClaudeCodeAction
    IssueComment --> ClaudeCodeAction

    Static --> Tests
    Tests --> SchemaCrashTest
```

Sources: [.github/workflows/marvin-label-triage.yml:1-30](), [.github/workflows/marvin-dedupe-issues.yml:1-21](), [.github/workflows/update-sdk-docs.yml:1-18](), [.github/workflows/update-config-schema.yml:1-18](), [.github/workflows/require-issue-link.yml:29-44](), [.github/workflows/marvin-comment-on-issue.yml:1-16](), [.github/workflows/marvin-comment-on-pr.yml:1-16](), [.github/workflows/auto-close-duplicates.yml:1-8](), [.github/workflows/auto-close-needs-mre.yml:1-8](), [.github/workflows/run-schema-crash-test.yml:1-10](), [.github/workflows/maintenance-status.yml:1-10]()

## Marvin Context Protocol Bot

The Marvin bot is a GitHub App that uses Claude AI (via the `anthropics/claude-code-action@v1` GitHub Action) to perform automated repository management tasks. It operates with elevated permissions through a GitHub App token, allowing it to label issues, close duplicates, and analyze code autonomously.

### Authentication and Permissions

Marvin authenticates using a GitHub App with stored credentials:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `MARVIN_APP_ID` | GitHub App identifier | All Marvin workflows [.github/workflows/marvin-label-triage.yml:58-60](), [.github/workflows/marvin-dedupe-issues.yml:33-34]() |
| `MARVIN_APP_PRIVATE_KEY` | App private key for token generation | All Marvin workflows [.github/workflows/marvin-label-triage.yml:58-60](), [.github/workflows/marvin-dedupe-issues.yml:33-34]() |
| `ANTHROPIC_API_KEY_FOR_CI` | Claude API access | Triage, Dedupe, Interactive comments [.github/workflows/marvin-dedupe-issues.yml:102]() |
| `CLAUDE_CODE_OAUTH_TOKEN` | Claude Code specific auth | Interactive comments [.github/workflows/marvin-comment-on-pr.yml:84]() |

The `actions/create-github-app-token@v3` action generates short-lived tokens with specific permissions for each workflow run [.github/workflows/marvin-label-triage.yml:56-68](), [.github/workflows/marvin-dedupe-issues.yml:31-41]().

Sources: [.github/workflows/marvin-label-triage.yml:56-68](), [.github/workflows/marvin-dedupe-issues.yml:31-41](), [.github/workflows/marvin-comment-on-issue.yml:39-53](), [.github/workflows/marvin-comment-on-pr.yml:41-53]()

## Automated Issue and PR Management

### Label Triage Workflow
The `marvin-label-triage.yml` workflow automatically triages issues and pull requests by applying appropriate labels based on content analysis. It enforces strict categorization rules via its prompt [.github/workflows/marvin-label-triage.yml:80-128]().

| Category Type | Labels | Mutual Exclusivity |
|--------------|--------|-------------------|
| Core Category | `bug`, `enhancement`, `feature`, `documentation` | Exactly one required [.github/workflows/marvin-label-triage.yml:115-119]() |
| Special | `breaking change` | Can combine with core [.github/workflows/marvin-label-triage.yml:123-125]() |
| Status | `needs more info`, `invalid`, `too-long` | Optional [.github/workflows/marvin-label-triage.yml:131-135]() |

**The `too-long` Label:** Applied when an issue or PR is overly verbose or lacks a Minimal Reproducible Example (MRE). Marvin is instructed to post a comment explaining the `CONTRIBUTING.md` requirements when this label is applied [.github/workflows/marvin-label-triage.yml:134]().

### Issue Deduplication
The `marvin-dedupe-issues.yml` workflow triggers on new issues to find likely duplicates [.github/workflows/marvin-dedupe-issues.yml:3-5](). It uses Claude to search for similar issues and filters for false positives using specific tests:
*   **Same fix test**: Could the candidate be closed by the exact same code change? [.github/workflows/marvin-dedupe-issues.yml:61-62]()
*   **Same symptom test**: Does the user experience the exact same broken behavior? [.github/workflows/marvin-dedupe-issues.yml:63-64]()

If duplicates are found, Marvin comments with the suspected duplicates and adds the `potential-duplicate` label [.github/workflows/marvin-dedupe-issues.yml:128-142](). The `auto-close-duplicates.yml` workflow then periodically closes issues marked as `potential-duplicate` if no human intervention occurs within a specified timeframe [.github/workflows/auto-close-duplicates.yml:1-8]().

### Auto-close Needs MRE
The `auto-close-needs-mre.yml` workflow automatically closes issues that have been labeled `needs-mre` and have not received a response from the author within a certain period. This helps maintain a clean issue backlog by removing stale issues that lack the necessary information for reproduction or debugging.

Sources: [.github/workflows/marvin-label-triage.yml:80-135](), [.github/workflows/marvin-dedupe-issues.yml:3-64](), [.github/workflows/marvin-dedupe-issues.yml:128-142](), [.github/workflows/auto-close-duplicates.yml:1-8](), [.github/workflows/auto-close-needs-mre.yml:1-10]()

## Interactive Automation

Marvin provides interactive capabilities via GitHub comments.

### Comment on Issue/PR
Users with `OWNER`, `MEMBER`, or `COLLABORATOR` associations can trigger Marvin by typing `/marvin` in a comment [.github/workflows/marvin-comment-on-issue.yml:19-22](), [.github/workflows/marvin-comment-on-pr.yml:18-21](). 
*   **Context**: Marvin uses `mcp__agents-md-generator__generate_agents_md` to gather repository context [.github/workflows/marvin-comment-on-issue.yml:98-100](), [.github/workflows/marvin-comment-on-pr.yml:123-125]().
*   **Capabilities**: Marvin can read/analyze code, modify files, run tests, and open PRs [.github/workflows/marvin-comment-on-issue.yml:86-88](), [.github/workflows/marvin-comment-on-pr.yml:108-110]().
*   **PR Specifics**: On PRs, Marvin can address review feedback directly by committing and pushing to the PR head branch [.github/workflows/marvin-comment-on-pr.yml:140-144]().

Sources: [.github/workflows/marvin-comment-on-issue.yml:1-154](), [.github/workflows/marvin-comment-on-pr.yml:1-155]()

## Pre-commit and Prek Checks

The repository uses `pre-commit` hooks and `prek` to enforce code quality and consistency before commits are made. Development instructions in `AGENTS.md` specify checking files using `prek` [AGENTS.md:28-39]().

Key checks include:
*   **Ruff**: Lints and formats Python code [AGENTS.md:38]().
*   **Prettier**: Formats YAML and JSON files [AGENTS.md:38]().
*   **`ty`**: Runs type checking across the codebase [AGENTS.md:38]().
*   **Gitleaks**: Scans for secrets in the codebase [AGENTS.md:38](). Note that the gitleaks binary must be present on `PATH` [.github/actions/setup-gitleaks/action.yml:1-10]().

These checks are integrated into local developer workflows and CI pipelines to ensure that all changes adhere to project standards.

Sources: [AGENTS.md:28-42](), [.github/actions/setup-gitleaks/action.yml:1-10]()

## Justfile Automation

The `justfile` provides a command runner for common development and maintenance tasks, simplifying complex commands and ensuring environment consistency.

Key `justfile` commands:
*   **`build`**: Installs dependencies via `uv sync` [.github/workflows/update-sdk-docs.yml:40-41]()
*   **`api-ref-all`**: Generates API reference documentation for all modules [.github/workflows/update-sdk-docs.yml:46-47]()

Sources: [.github/workflows/update-sdk-docs.yml:40-47]()

## Automated Maintenance

### SDK Documentation and Schema Updates
Documentation and schemas are kept in sync with code via automated PRs:
*   **SDK Documentation**: Regenerated on pushes to `main` using `just api-ref-all` [.github/workflows/update-sdk-docs.yml:46-47](). The workflow uses `peter-evans/create-pull-request@v8` to open a long-lived PR that updates automatically [.github/workflows/update-sdk-docs.yml:50-68]().
*   **Config Schema**: Automatically updates the `fastmcp.json` schema from the `MCPServerConfig` models [.github/workflows/update-config-schema.yml:43-50](). It uses `fastmcp.utilities.mcp_server_config.generate_schema` to produce the JSON files [.github/workflows/update-config-schema.yml:45-50](). Similar to SDK docs, it creates an auto-updating PR [.github/workflows/update-config-schema.yml:53-71]().

### PR Gating
The `require-issue-link.yml` workflow enforces that external PRs reference an issue with an auto-close keyword and that the author is assigned to that issue [.github/workflows/require-issue-link.yml:1-10](). PRs failing this check are labeled `missing-issue-link` and closed [.github/workflows/require-issue-link.yml:1-15]().

### Maintenance Status Site
The `maintenance-status.yml` workflow generates and updates a static site displaying the maintenance status of various components, utilizing backend collection flows [.github/agentic/flows/agentic_intake.py:1-20]().

Sources: [.github/workflows/update-sdk-docs.yml:1-68](), [.github/workflows/update-config-schema.yml:1-71](), [.github/workflows/require-issue-link.yml:1-20](), [.github/agentic/flows/agentic_intake.py:1-20]()

## Release and Publishing

The project uses a multi-package publishing process for `fastmcp`, `fastmcp-slim`, and dependent distributions [.agents/skills/release/SKILL.md:10-21]().

### PyPI Publishing
The publishing process is orchestrated across multiple workflows and triggered upon tagging releases, ensuring `fastmcp-slim`, `fastmcp-tasks`, and `fastmcp-remote` are successfully published before publishing `fastmcp` [docs/development/releases.mdx:33-45]().

Sources: [.agents/skills/release/SKILL.md:1-21](), [docs/development/releases.mdx:33-45]()

## Summary of Code Entities in Automation

The following diagram bridges the automation logic to the specific functions and configurations in the codebase.

Title: Automation to Code Entity Mapping
```mermaid
graph LR
    subgraph "Automation_Workflows"
        Triage[".github/workflows/marvin-label-triage.yml"]
        Schema[".github/workflows/update-config-schema.yml"]
        Dedupe[".github/workflows/marvin-dedupe-issues.yml"]
        SDKDocsWF[".github/workflows/update-sdk-docs.yml"]
    end

    subgraph "Code_Entity_Space"
        ConfigGen["fastmcp.utilities.mcp_server_config:generate_schema"]
        TriageLabelScript[".github/scripts/triage-label.sh"]
        ClaudeAction["anthropics/claude-code-action@v1"]
        JustfileTarget["just_api_ref_all"]
    end

    Schema -- "Invokes" --> ConfigGen
    Triage -- "Uses_Helper" --> TriageLabelScript
    Dedupe -- "Uses" --> ClaudeAction
    SDKDocsWF -- "Runs" --> JustfileTarget
```

Sources: [.github/workflows/update-config-schema.yml:45-50](), [.github/workflows/marvin-label-triage.yml:85-92](), [.github/workflows/marvin-dedupe-issues.yml:96-102](), [.github/workflows/update-sdk-docs.yml:46-47]()

---

# Page: Contributing and Agent Skills

# Contributing and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/review-issue/SKILL.md](.agents/skills/review-issue/SKILL.md)
- [.agents/skills/triage/SKILL.md](.agents/skills/triage/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/enhancement.yml](.github/ISSUE_TEMPLATE/enhancement.yml)
- [.github/scripts/test-issue-link.mjs](.github/scripts/test-issue-link.mjs)
- [.github/workflows/require-issue-link.yml](.github/workflows/require-issue-link.yml)
- [docs/development/contributing.mdx](docs/development/contributing.mdx)
- [justfile](justfile)
- [tests/test_label_triage.py](tests/test_label_triage.py)

</details>



This page details the developer workflow guidelines, repository skill sets, agent integration points, issue-link enforcement mechanisms, and conventions for contributing to FastMCP. It covers the role and structure of `.agents` and `.claude` skill directories, issue/PR templates, testing conventions, and dev-docs v3/v4 notes.

Sources: `docs/development/contributing.mdx:1-67`, `.agents/skills/triage/SKILL.md:1-38`

---

## 1. Purpose and Scope

FastMCP is a Python framework (≥3.10) for building MCP servers and clients with a protocol-based model. Contributions come both from human developers and LLM-driven engineering agents. This page documents the standard developer workflow, the usage of agent "skills" for various contribution tasks, issue-link enforcement policies, testing best practices, and the structure of development documentation versions.

Sources: `docs/development/contributing.mdx:1-11`, `.agents/skills/review-issue/SKILL.md:1-4`

---

## 2. Development Workflow Guidelines and Repository Setup

The FastMCP development workflow enforces rigorous standards for code quality, testing, and process before accepting changes. Both human contributors and agent systems must follow these required setup and validation steps:

- Fork and clone the repository, then install workspace dependencies and commit hooks [docs/development/contributing.mdx:49-56]():
  ```bash
  git clone https://github.com/YOUR-USERNAME/fastmcp.git
  cd fastmcp
  uv sync
  uv run prek install
  ```
- Run tests via `just` or direct `pytest` invocation [justfile:4-14]():
  ```bash
  uv run --frozen pytest -xvs tests
  uv run --frozen ty check
  ```
- Keep changes scoped to one problem and fix the causal code path [docs/development/contributing.mdx:66]().
- External contributions require linked issues with auto-close keywords (`Fixes #123`), and the author must be assigned to that issue unless the `prs welcome` label is present [docs/development/contributing.mdx:21-28]().

Sources: `docs/development/contributing.mdx:47-67`, `justfile:1-36`

---

## 3. Issue-Link Enforcement and Gating

FastMCP uses an automated GitHub workflow (`require-issue-link.yml`) to ensure all external pull requests are tied to tracked issues with proper assignment or waiver (`prs welcome`) [ .github/workflows/require-issue-link.yml:1-50]().

- **Gating mechanism**: PRs without a valid issue reference (e.g. `Fixes #42`) are labeled `missing-issue-link`, commented on, and closed automatically [.github/workflows/require-issue-link.yml:1-8, .github/scripts/test-issue-link.mjs:118-139]().
- **Collaborator permissions**: Maintainer status is checked authoritatively via `getCollaboratorPermissionLevel` rather than unreliable org membership scopes [.github/workflows/require-issue-link.yml:115-138]().
- **Re-opening on assignment**: Assigning the PR author to the linked issue automatically re-runs checks and re-opens gated PRs [.github/workflows/require-issue-link.yml:41-44, .github/scripts/test-issue-link.mjs:154-169]().

Sources: `.github/workflows/require-issue-link.yml:1-138`, `.github/scripts/test-issue-link.mjs:1-204`

---

## 4. Repository Skill System and Agent Roles

FastMCP’s repository includes an agent skill system used for automating engineering workflows and human developer guidance. Skills are grouped by responsibility and task domain under `.agents/skills/`, with symlinks in `.claude/skills/` for Claude Code integration.

### Skill Categories and Usage

| Job | Skill Location / Reference |
|------------------------------------------|-----------------------------------------|
| Find worthwhile issues for triage and release placement | `.agents/skills/triage/SKILL.md` [ .agents/skills/triage/SKILL.md:1-38]() |
| Decide assignment appropriateness for external contributors | `.agents/skills/review-issue/SKILL.md` [ .agents/skills/review-issue/SKILL.md:1-78]() |
| Carry a fix for selected bug to PR creation | `.agents/skills/fix-issue/SKILL.md` |
| Review a pull request for correctness and CI compliance | `.agents/skills/review-pr/SKILL.md` |

Sources: `.agents/skills/triage/SKILL.md:1-38`, `.agents/skills/review-issue/SKILL.md:1-78`

---

## 5. Issue and Pull Request Template Conventions

FastMCP uses structured templates in `.github/ISSUE_TEMPLATE/` to standardize contribution intake:

- **Bug Report Template (`bug.yml`)**: Requires minimal reproducible examples (MREs), version info via `fastmcp version --copy`, and explicitly forbids unsolicited root cause analysis or speculation [.github/ISSUE_TEMPLATE/bug.yml:1-72]().
- **Enhancement Request Template (`enhancement.yml`)**: Requires a clear motivating problem/use case while advising against pre-packaged API designs or multi-option analyses [.github/ISSUE_TEMPLATE/enhancement.yml:1-31]().

Sources: `.github/ISSUE_TEMPLATE/bug.yml:1-73`, `.github/ISSUE_TEMPLATE/enhancement.yml:1-32`

---

## 6. Test Conventions and Running Tests

Testing is critical for contribution acceptance. The repository includes test suites across submodules (`tests/server/`, `tests/client/`, `tests/resources/`) and workflow tests like `tests/test_label_triage.py` [tests/test_label_triage.py:1-108]().

- Run parallel tests using `uv run --frozen pytest -xvs tests` [justfile:8-10]().
- Tests must exercise public APIs, verify promises, use isolated fixtures, and be fully idempotent.

Sources: `justfile:1-36`, `tests/test_label_triage.py:1-109`

---

## 7. Developer Documentation Versions (v3 and v4 Notes)

The FastMCP repository maintains documentation versions corresponding to architectural eras:
- **Dev docs v3**: Legacy content supporting version 3.x and below releases.
- **Dev docs v4**: Updated topics aligned with FastMCP v4, enhanced middleware, and current protocol-era patterns.

Sources: `docs/development/contributing.mdx:1-67`

---

## 8. Summary Diagrams: Bridging Natural Language to Code Entities

Title: "Skill Invocation and Natural Language to Code Mapping"
```mermaid
flowchart TD
  NLQuery["NaturalLanguageQuery"] --> SkillLoader[".agents/skills/triage/SKILL.md"]
  SkillLoader --> TriageScript["tests/test_label_triage.py"]
  TriageScript --> GitHubAPI["gh api repos/PrefectHQ/fastmcp"]
  GitHubAPI --> WorkflowEngine[".github/workflows/require-issue-link.yml"]
  WorkflowEngine --> IssueLinkScript[".github/scripts/test-issue-link.mjs"]
```
Sources: `.agents/skills/triage/SKILL.md:1-38`, `.github/workflows/require-issue-link.yml:1-138`, `.github/scripts/test-issue-link.mjs:1-204`, `tests/test_label_triage.py:1-109`

Title: "Repository Skill and Workflow Architecture"
```mermaid
flowchart TD
  Contributor["HumanOrAgentContributor"] --> DocsGuide["docs/development/contributing.mdx"]
  DocsGuide --> JustfileTask["justfile:test"]
  JustfileTask --> SkillDir[".agents/skills/review-issue/SKILL.md"]
  SkillDir --> IssueTemplate[".github/ISSUE_TEMPLATE/bug.yml"]
  IssueTemplate --> WorkflowGate[".github/workflows/require-issue-link.yml"]
```
Sources: `docs/development/contributing.mdx:1-67`, `justfile:1-36`, `.agents/skills/review-issue/SKILL.md:1-78`, `.github/ISSUE_TEMPLATE/bug.yml:1-73`, `.github/workflows/require-issue-link.yml:1-138`

---

# References

- `docs/development/contributing.mdx:1-67` — Contribution guidelines and workspace setup.
- `.github/workflows/require-issue-link.yml:1-138` — Issue-link enforcement workflow.
- `.github/scripts/test-issue-link.mjs:1-204` — Test suite for issue-link gating.
- `.agents/skills/triage/SKILL.md:1-38` — Triage agent skill.
- `.agents/skills/review-issue/SKILL.md:1-78` — Issue review and assignment skill.
- `.github/ISSUE_TEMPLATE/bug.yml:1-73` — Bug report template.
- `.github/ISSUE_TEMPLATE/enhancement.yml:1-32` — Enhancement request template.
- `tests/test_label_triage.py:1-109` — Triage label collection tests.
- `justfile:1-36` — Task runner definitions.

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/outbound-referrer.js](docs/outbound-referrer.js)
- [docs/updates.mdx](docs/updates.mdx)
- [docs/v2/changelog.mdx](docs/v2/changelog.mdx)
- [docs/v2/getting-started/installation.mdx](docs/v2/getting-started/installation.mdx)
- [docs/v2/getting-started/quickstart.mdx](docs/v2/getting-started/quickstart.mdx)
- [docs/v2/updates.mdx](docs/v2/updates.mdx)
- [docs/v3/changelog.mdx](docs/v3/changelog.mdx)
- [docs/v3/development/v3-notes/v3-features.mdx](docs/v3/development/v3-notes/v3-features.mdx)
- [docs/v3/updates.mdx](docs/v3/updates.mdx)

</details>



## Purpose and Scope

This page serves as a technical reference for tracking changes across FastMCP versions, including the v4.0 migration notes, protocol era transitions [docs/changelog.mdx:8-72](), and recent feature additions such as experimental skills in the 4.2 alpha cycle [docs/updates.mdx:9-37](). 

This reference documents:
- **Versioning policy** — How FastMCP versions are assigned and semantic versioning rules with ecosystem adaptations [docs/v2/getting-started/installation.mdx:83-91]().
- **Major version history** — Key features, protocol shifts, and architectural changes across the v2.x, v3.x, and v4.x series [docs/changelog.mdx:8-72](), [docs/v3/changelog.mdx:9-26]().
- **Breaking changes timeline** — Significant API shifts, protocol migrations, and security hardening [docs/updates.mdx:28-50]().
- **Architectural evolution** — The shift from monolithic servers to the Provider/Transform pattern and the v4 migration to the MCP Python SDK v2 [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]().

Sources: [docs/changelog.mdx:8-72](), [docs/updates.mdx:9-50](), [docs/v2/getting-started/installation.mdx:83-91]()

## Versioning Policy

FastMCP follows semantic versioning with pragmatic adaptations for the rapidly evolving MCP ecosystem. Breaking changes may occur in minor versions when necessary to stay synchronized with the MCP Protocol [docs/v2/getting-started/installation.mdx:83-91]().

### Version Components and Timeline

The following diagram bridges natural language version concepts to codebase entities and protocol milestones.

Title: "FastMCP Version Evolution and Code Entities"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Major["MajorRelease<br/>ArchitectureShift"]
        Minor["MinorRelease<br/>FeatureAddition"]
        Patch["PatchRelease<br/>BugFix"]
    end
    
    subgraph "Code_Entity_Space"
        FastMCPClass["FastMCP<br/>class initialization"]
        ClientClass["Client<br/>session management"]
        SkillsProvider["fastmcp.skills.provider<br/>SkillsDirectoryProvider"]
    end
    
    subgraph "Protocol_Era"
        Handshake["HandshakeEra<br/>Session-based"]
        Sessionless["ModernProtocol<br/>2026-07-28"]
    end
    
    Major --> FastMCPClass
    Minor --> ClientClass
    Patch --> SkillsProvider
    
    FastMCPClass -.-> Handshake
    ClientClass -.-> Sessionless
```
Sources: [docs/changelog.mdx:8-72](), [docs/v2/getting-started/installation.mdx:83-91]()

### Breaking Change Philosophy

For production use, pinning to exact versions is strongly recommended to prevent unexpected breaking updates from minor release protocol adjustments:
```python
fastmcp==4.2.0a3  # Recommended for precise builds
```
Sources: [docs/v2/getting-started/installation.mdx:87-91]()

## Major Version History

### Version 4.2.x (Alpha Line, November 2026)

FastMCP 4.2 introduces code-defined skills, discovery through mounted and proxied servers, and strict directory loading (`SkillsDirectoryProvider`) under `fastmcp.skills.provider` [docs/updates.mdx:9-37]().

| Feature | Code Entity | Description |
|---------|-------------|-------------|
| **Strict Skills Directory** | `SkillsDirectoryProvider` | Validates each skill before publication; structured metadata or YAML `allowed-tools` lists are accepted [docs/updates.mdx:15]() |
| **Storage-Neutral Skill** | `Skill` vs `MCPSkill` | `Skill` represents file contents and authoring model, while `MCPSkill` is the strict wire-model [docs/updates.mdx:13]() |
| **Group Skills Discovery** | `ClientGroup` | Retains skill client lookups and discovery across grouped server backends [docs/updates.mdx:22,29]() |
| **Prefab Resource Sharing** | `PrefabApp` | Shares renderer resources across equivalent tools to optimize memory usage [docs/updates.mdx:20]() |

Sources: [docs/updates.mdx:9-37](), [docs/changelog.mdx:9-42]()

### Version 4.1.x (October 2026)

FastMCP 4.1 focuses on hardening OpenAPI generation, multi-auth scopes, skill file path validations, and full Python 3.15 support [docs/changelog.mdx:10-14]().

- **MultiAuth**: Client IDs are qualified by source, updating ownership scopes for existing sessions and tasks [docs/changelog.mdx:16]().
- **CodeMode**: Requires Monty 1.1, renaming `max_duration_secs` to `max_feed_duration_secs` [docs/changelog.mdx:21]().

Sources: [docs/changelog.mdx:10-21]()

### Version 4.0.0: "Four Real" (August 2026)

FastMCP 4.0 makes stateful MCP applications work on MCP's sessionless protocol (`2026-07-28`) [docs/getting-started/whats-new.mdx:8-21]().

| Feature | Code Entity | Description |
|---------|-------------|-------------|
| **Modern Protocol** | `2026-07-28` | Support for sessionless protocol era, negotiating mutual version per connection [docs/getting-started/whats-new.mdx:20-21]() |
| **Interactive Tools** | `InputRequiredResult` | Tools return needed input descriptions; client fulfills and re-invokes the tool [docs/getting-started/whats-new.mdx:47-51]() |
| **SDK v2 Migration** | `mcp_types` | Migration to MCP Python SDK v2, adopting snake_case field names [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]() |
| **ClientGroup** | `ClientGroup` | Orchestrates multiple MCP server connections behind a single namespaced catalog [docs/getting-started/whats-new.mdx:41-42]() |

Sources: [docs/getting-started/whats-new.mdx:8-121](), [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]()

### Version 3.4: "Remote Control" (June 2026)

Focused on HTTP hosting connectivity and bridging stdio hosts to remote servers [docs/updates.mdx:64-79]().
- **`fastmcp-remote`**: Standalone bridge connecting stdio hosts to HTTP servers [docs/updates.mdx:71]().
- **Initialize Forwarding**: `ProxyClient` forwards `initialize` upstream to fail loudly on misconfiguration [docs/updates.mdx:73]().

Sources: [docs/updates.mdx:64-79]()

## Architectural Evolution

### v4.x Telemetry and Instrumentation

FastMCP 4.0 introduced native OpenTelemetry instrumentation, binding telemetry pipelines directly to server request execution.

Title: "FastMCP Telemetry Data Flow to Code Entities"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NaturalRequest["IncomingClientRequest"]
        NaturalLogic["ToolAndResourceExecution"]
        NaturalObserver["TelemetryBackendExport"]
    end

    subgraph "Code_Entity_Space"
        Middleware["FastMCPMiddleware"]
        SpanStart["server_span_start"]
        ProtocolVer["mcp.protocol.version"]
        TelemetryOff["telemetry_off_switch"]
    end

    NaturalRequest --> Middleware
    Middleware --> SpanStart
    SpanStart --> NaturalLogic
    NaturalLogic --> ProtocolVer
    ProtocolVer --> TelemetryOff
    TelemetryOff --> NaturalObserver
```
Sources: [docs/changelog.mdx:56-77](), [docs/updates.mdx:34-48]()

### Evolution of Types and Compatibility

| Aspect | v3.x | v4.x |
|--------|------|------|
| **SDK Base** | MCP Python SDK v1 | MCP Python SDK v2 [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]() |
| **Type Source** | `mcp.types` | `mcp_types` (aliased back to `mcp.types`) [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]() |
| **Field Naming** | camelCase | snake_case [docs/getting-started/upgrading/from-fastmcp-3.mdx:8]() |
| **Telemetry** | Basic Logging | Native OpenTelemetry Spans [docs/changelog.mdx:56]() |
| **Sampling** | `ctx.sample()` | Removed; use direct LLM calls or `InputRequiredResult` |

Sources: [docs/getting-started/upgrading/from-fastmcp-3.mdx:8-98](), [docs/changelog.mdx:56]()

## Recent Patch History

### v4.2.0a3 (2026-11-03)
- **Breaking**: Consolidated skills around `Skill`, `SkillCatalogProvider`, and `SkillsDirectoryProvider` in `fastmcp.skills.provider` [docs/updates.mdx:15]().
- **Enhancement**: Added skills discovery to `ClientGroup` and `--skills` flag to `fastmcp list` [docs/updates.mdx:22-23]().
- **Fix**: Preserved OpenAPI schema references and explicit null values [docs/updates.mdx:15]().

### v4.2.0a2 (2026-11-01)
- **Enhancement**: Skills discovery through proxies pages backends with a bound limit [docs/updates.mdx:25]().
- **Fix**: JSON Schema `const` and `enum` compare strictly by JSON equality [docs/updates.mdx:25]().

### v4.1.4 (2026-10-26)
- **Enhancement**: Generated CLIs preserve remote transports and colliding parameter names [docs/updates.mdx:45]().
- **Fix**: Mounted servers honor session visibility and `mounted_components_raise_on_load_error` [docs/updates.mdx:45]().

### v4.1.3 (2026-10-20)
- **Security**: Updated certifi-backed dependencies following the eMudhra CA compromise; default to system trust stores [docs/updates.mdx:55]().

Sources: [docs/updates.mdx:9-57](), [docs/changelog.mdx:9-49]()

---

# Page: Agentic Maintenance Automation

# Agentic Maintenance Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agentic/README.md](.github/agentic/README.md)
- [.github/agentic/flows/agentic_stack_plans.py](.github/agentic/flows/agentic_stack_plans.py)
- [.github/agentic/pyproject.toml](.github/agentic/pyproject.toml)
- [.github/agentic/tests/test_agentic_canonical_collection.py](.github/agentic/tests/test_agentic_canonical_collection.py)
- [.github/agentic/uv.lock](.github/agentic/uv.lock)
- [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json](.github/agentic/workflows/fastmcp-stack-triage_review.plan.json)
- [.github/workflows/agentic-checks.yml](.github/workflows/agentic-checks.yml)

</details>



## Purpose and Scope

The `.github/agentic` directory houses an isolated Python 3.12 Prefect-based automation stack designed for issue triage, contribution verification, adversarial review, and status publishing for `PrefectHQ/fastmcp` [.github/agentic/README.md:1-5](). Because Prefect is not a core dependency of the main FastMCP framework, this agentic stack operates in an isolated environment managed by `uv` [.github/agentic/README.md:3-5](). 

This page serves as a high-level parent overview of the agentic maintenance automation subsystem. For granular technical details, refer to the child pages:
- [Triage Flows and Stack Controller](#8.6.1)
- [Review Publication and Verification](#8.6.2)
- [Status Site and Backlog Dashboards](#8.6.3)

Sources: [.github/agentic/README.md:1-5]()

---

## Architecture and Big Picture

The maintenance automation stack bridges natural language GitHub issues and pull requests to structured execution plans, runtime models, and verification routines defined in Python modules and JSON execution plans [.github/agentic/README.md:7-19](). Event automations trigger intake workflows that collect bounded GitHub evidence, pass batches to the stack controller, evaluate contributions against adversarial standards, and safely publish reviewer feedback without granting write privileges to agent roles [.github/agentic/README.md:7-29]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    GitHubEvent[""GitHub Issue / PR Event""] --> Intake[""cloud-triage-intake (.github/agentic/README.md)""]
    
    sub6["CodeEntitySpace"]
    Intake --> Batch[""cloud-stack-batch (.github/agentic/README.md)""]
    Batch --> Plan[""flows.agentic_triage_plan (flows/agentic_stack_plans.py)""]
    Plan --> ReviewNode[""TriageReview (flows/agentic_stack_plans.py)""]
    ReviewNode --> PlanJson[""fastmcp-stack-triage_review.plan.json (workflows/fastmcp-stack-triage_review.plan.json)""]
    PlanJson --> Finalize[""cloud-triage-finalize (.github/agentic/README.md)""]
```
*Figure 1: Bridging GitHub event automation to Prefect cloud triage flows and Pydantic validation models.*

Sources: [.github/agentic/README.md:7-29](), [.github/agentic/flows/agentic_stack_plans.py:100-119](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:18-26]()

---

## 1. Triage Flows and Stack Controller

The stack controller manages batch execution, runtime models, and dynamic triage plan generation. It leverages Pydantic models like `Assessment`, `Reproduction`, and `TriageReview` to enforce strict schema constraints on agent outputs [.github/agentic/flows/agentic_stack_plans.py:14-119](). Execution plans such as `fastmcp-stack-triage_review.plan.json` define agent nodes, model selection parameters (e.g., `gpt-6.1-sol`), and strict role instructions [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:18-26]().

For detailed coverage of `stack_batch`/`run_batch` controllers, execution plan JSON generation, native triage nodes, claims, freshness policies, and local shell tooling (`agentic_stack.sh`), see [Triage Flows and Stack Controller](#8.6.1).

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    BatchRunner[""Stack Batch CLI Runner""] --> RunBatch[""run_batch Controller""]
    
    sub2["CodeEntitySpace"]
    RunBatch --> AssessmentModel[""Assessment (flows/agentic_stack_plans.py:14)""]
    RunBatch --> ReproModel[""Reproduction (flows/agentic_stack_plans.py:32)""]
    RunBatch --> TriageReviewModel[""TriageReview (flows/agentic_stack_plans.py:100)""]
    TriageReviewModel --> PlanDef[""ExecutionPlan Node (workflows/fastmcp-stack-triage_review.plan.json:19)""]
```
*Figure 2: Stack controller execution mapping to Pydantic runtime validation structures.*

Sources: [.github/agentic/flows/agentic_stack_plans.py:14-119](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:18-26]()

---

## 2. Review Publication and Verification

Contribution verification ensures that changed author tests run successfully on both baseline and head commits [.github/agentic/README.md:43-54](). The verification subsystem fingerprints source files, test probes, and configuration metadata before execution to prevent persistent environment contamination [.github/agentic/README.md:55-64](). 

Adversarial review processes output structured feedback containing semantic `ReviewFinding` identifiers and `PublicReview` objects that undergo strict word-count and redaction validation [.github/agentic/flows/agentic_stack_plans.py:49-97](). Verified outcomes are delivered securely to GitHub as comments without granting autonomous merge or close privileges [.github/agentic/README.md:17-19]().

For details on adversarial review schemas, finding deduplication, revision verification, and public review delivery logic, see [Review Publication and Verification](#8.6.2).

Sources: [.github/agentic/README.md:43-86](), [.github/agentic/flows/agentic_stack_plans.py:49-97]()

---

## 3. Status Site and Backlog Dashboards

The automation infrastructure maintains public visibility through static backlog dashboards and status scripts. Utilities such as `scripts/backlog_status.py`, `public_triage.py`, and `rank_issues.py` process issue states and generate data feeds consumed by the static status site [.github/agentic/README.md:1-5](). Dedicated GitHub workflows under `.github/workflows/` orchestrate scheduled maintenance and backlog synchronization checks.

For documentation on backlog status scripts, public triage renderers, issue ranking algorithms, and static dashboard generation, see [Status Site and Backlog Dashboards](#8.6.3).

Sources: [.github/agentic/README.md:1-5]()

---

# Page: Triage Flows and Stack Controller

# Triage Flows and Stack Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agentic/README.md](.github/agentic/README.md)
- [.github/agentic/flows/agentic_claims.py](.github/agentic/flows/agentic_claims.py)
- [.github/agentic/flows/agentic_freshness.py](.github/agentic/flows/agentic_freshness.py)
- [.github/agentic/flows/agentic_native_triage.py](.github/agentic/flows/agentic_native_triage.py)
- [.github/agentic/flows/agentic_review_app.py](.github/agentic/flows/agentic_review_app.py)
- [.github/agentic/flows/agentic_stack.py](.github/agentic/flows/agentic_stack.py)
- [.github/agentic/flows/agentic_stack_controller.py](.github/agentic/flows/agentic_stack_controller.py)
- [.github/agentic/flows/agentic_stack_plans.py](.github/agentic/flows/agentic_stack_plans.py)
- [.github/agentic/flows/agentic_stack_policy.py](.github/agentic/flows/agentic_stack_policy.py)
- [.github/agentic/flows/agentic_stack_runtime.py](.github/agentic/flows/agentic_stack_runtime.py)
- [.github/agentic/flows/agentic_triage.py](.github/agentic/flows/agentic_triage.py)
- [.github/agentic/flows/agentic_triage_plan.py](.github/agentic/flows/agentic_triage_plan.py)
- [.github/agentic/flows/agentic_triage_review.py](.github/agentic/flows/agentic_triage_review.py)
- [.github/agentic/flows/agentic_verification_process.py](.github/agentic/flows/agentic_verification_process.py)
- [.github/agentic/prefect.yaml](.github/agentic/prefect.yaml)
- [.github/agentic/scripts/agentic_stack.sh](.github/agentic/scripts/agentic_stack.sh)
- [.github/agentic/tests/test_agentic_backlog.py](.github/agentic/tests/test_agentic_backlog.py)
- [.github/agentic/tests/test_agentic_native_triage.py](.github/agentic/tests/test_agentic_native_triage.py)
- [.github/agentic/tests/test_agentic_triage_review.py](.github/agentic/tests/test_agentic_triage_review.py)
- [.github/agentic/tests/verification_canary.py](.github/agentic/tests/verification_canary.py)
- [.github/agentic/workflows/events/failure-notification.txt.j2](.github/agentic/workflows/events/failure-notification.txt.j2)
- [.github/agentic/workflows/fastmcp-stack-assess.plan.json](.github/agentic/workflows/fastmcp-stack-assess.plan.json)
- [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json](.github/agentic/workflows/fastmcp-stack-triage_review.plan.json)
- [.github/agentic/workflows/stack-models.json](.github/agentic/workflows/stack-models.json)

</details>



## Purpose and Scope

The agentic maintenance infrastructure within `FastMCP` operates as an isolated Python 3.12 project located in `.github/agentic` [.github/agentic/README.md:1-5](). Prefect Cloud workers fetch an immutable commit of `PrefectHQ/fastmcp` to run triage flows without treating Prefect as a runtime dependency of FastMCP itself [.github/agentic/README.md:3-5](). This document details the implementation of the stack controller (`stack_batch` and `run_batch`), `Runtime` Pydantic models, execution plan JSON generation, native triage nodes, issue claims, freshness re-validation, policy execution, and the standalone shell tooling (`agentic_stack.sh`) [.github/agentic/README.md:1-17]().

Sources: [.github/agentic/README.md:1-17]()

---

## Stack Controller: `stack_batch` and `run_batch`

The stack controller orchestrates bounded batches of GitHub issues or pull requests through assessment, reproduction, verification, and independent review. The core orchestration resides in `.github/agentic/flows/agentic_stack_controller.py` [.github/agentic/flows/agentic_stack_controller.py:1-39]().

### Controller Authorization and Initialization

Before executing any batch tasks, `batch_owner()` verifies that the active Prefect flow run is managed, executes from the pinned deployment version matching `runtime.source_sha`, uses the correct idempotency key `fastmcp-stack-{batch.id}`, and operates within the valid time window [.github/agentic/flows/agentic_stack_controller.py:40-55]().

```python
def batch_owner(batch: Batch, runtime: Runtime) -> UUID:
    context = FlowRunContext.get()
    if context is None or context.flow_run is None:
        raise ValueError("A managed controller run is required")
    owner = context.flow_run.id
    if (
        context.flow_run.deployment_version != runtime.source_sha
        or context.flow_run.work_pool_name != "managed"
    ):
        raise ValueError("Controller must run from its pinned managed deployment")
    if context.flow_run.idempotency_key != f"fastmcp-stack-{batch.id}":
        raise ValueError("Start the batch with its stable idempotency key")
    if datetime.now(UTC) < batch.started_at:
        raise ValueError("Batch window has not started")
    owner_alive(owner, batch.expires_at)
    return owner
```
*(Cited from [.github/agentic/flows/agentic_stack_controller.py:40-55]())*

### Batch Execution Flow

`run_batch()` records the initial configuration artifact (`{batch.id}-configuration`), checks for existing result bins (`{batch.id}-review-bins`), and sets up outcome categorization buckets (`existing_review`, `evidence`, `pruning`, `decisions`, `operational`, `unchanged`) [.github/agentic/flows/agentic_stack_controller.py:58-81](). It iterates through item groups, collects repository evidence via `collect()`, routes intake items, and invokes native triage nodes [.github/agentic/flows/agentic_stack_controller.py:104-183]().

Diagram: Stack Controller Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
    A["run_batch(batch, runtime)"] --> B["batch_owner(batch, runtime)"]
    B --> C["record(owner, configuration)"]
    C --> D["saved(owner, review-bins)"]
    D --> E["collect(number, group.branch)"]
    E --> F["route_intake(evidence)"]
    F --> G["run_native_triage(owner, admission)"]
    G --> H["deliver_reviews(owner, bins)"]
    end
```
*Sources: [.github/agentic/flows/agentic_stack_controller.py:40-183](), [.github/agentic/README.md:10-18]*

---

## Runtime Models and Output Schemas

Agent behaviors and execution parameters are governed by strict Pydantic models defined in `.github/agentic/flows/agentic_stack_runtime.py` and `.github/agentic/flows/agentic_stack_plans.py` [.github/agentic/flows/agentic_stack_runtime.py:114-152](), [.github/agentic/flows/agentic_stack_plans.py:1-124]().

### The `Runtime` Model

The `Runtime` class defines constraints for pinned agent plans, native triage deployments, source code SHAs, and Sol review app integration [.github/agentic/flows/agentic_stack_runtime.py:120-130]().

```python
class Runtime(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    plans: dict[str, AgentPlan]
    verification_id: UUID | None = None
    triage_plan: AgentPlan | None = None
    triage_verify_id: UUID | None = None
    triage_finalize_id: UUID | None = None
    source_sha: str = Field(pattern=r"^[a-f0-9]{40}$")
    publish_reviews: bool = False
    reviewer_app: ReviewApp | None = None
```
*(Cited from [.github/agentic/flows/agentic_stack_runtime.py:120-130]())*

Validation rules ensure that all required stack agent roles are present, native triage configurations include their plan and deployment IDs, and automatic review publication requires independent triage review via the `triage_review` role [.github/agentic/flows/agentic_stack_runtime.py:131-151]().

### Output Schemas

Structured outputs returned by agent nodes are validated against models defined in `OUTPUTS`:
- `Assessment`: Validates decision literals (`reproduce`, `existing_review`, `evidence_needed`, `prune`, `maintainer`, `skip`, `environment_failure`), reasons, contracts, prior art, and questions [.github/agentic/flows/agentic_stack_plans.py:14-30]().
- `Reproduction`: Captures reproduction outcomes, regression patches, commands, observed behavior, contracts, and source paths [.github/agentic/flows/agentic_stack_plans.py:32-47]().
- `TriageReview`: Governs adversarial reviews, findings lists, public reviews, and mutation recommendations [.github/agentic/flows/agentic_stack_plans.py:100-118]().

Sources: [.github/agentic/flows/agentic_stack_runtime.py:114-152](), [.github/agentic/flows/agentic_stack_plans.py:1-124]()

---

## Execution Plan JSON Generation

Execution plans specify DAGs of agent nodes and deployment nodes processed by Prefect's execution plan engine. They are generated and validated via `.github/agentic/flows/agentic_triage_plan.py` and stored as JSON artifacts like `.github/agentic/workflows/fastmcp-stack-triage_review.plan.json` [.github/agentic/flows/agentic_triage_plan.py:1-206](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]().

### Plan Structure

An execution plan consists of `schema_version`, `kind` (`ExecutionPlan`), `inputs`, `nodes`, `edges`, and `outputs` [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-40](), [.github/agentic/flows/agentic_triage_plan.py:152-206]().

Diagram: Triage Execution Plan DAG
```mermaid
graph TD
    subgraph "ExecutionPlan Graph"
    PI["plan_input · assess_request"] --> AN["AgentNode · assess"]
    AN -->|branch decisions| BR["Branch Evaluator · assessment_branch()"]
    BR --> RE["AgentNode · reproduce"]
    BR --> DN["DeploymentNode · verify"]
    BR --> FN["DeploymentNode · finalize"]
    RE --> FN
    DN --> FN
    FN --> OP["output · result"]
    end
```
*Sources: [.github/agentic/flows/agentic_triage_plan.py:34-178](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]*

Nodes include `AgentNode` instances (running models such as `gpt-6.1-sol` with bounded efforts) and `DeploymentNode` instances that wait for child flow runs until terminal states [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:18-72]().

Sources: [.github/agentic/flows/agentic_triage_plan.py:1-206](), [.github/agentic/workflows/fastmcp-stack-triage_review.plan.json:1-38]()

---

## Native Triage Nodes, Claims, Freshness, and Policy

Native triage processes individual issue admissions through modular subsystems:
- **Claims**: `.github/agentic/flows/agentic_claims.py` handles work claiming and issue assignments without exceeding authorization boundaries [.github/agentic/flows/agentic_stack_controller.py:15]()
- **Freshness**: `.github/agentic/flows/agentic_freshness.py` implements `revalidate()` to ensure retained reproduction evidence is not invalidated by late human comments or upstream commits [.github/agentic/flows/agentic_stack_controller.py:16](), [.github/agentic/tests/test_agentic_backlog.py:162-190]()
- **Policy**: `.github/agentic/flows/agentic_stack_policy.py` defines batch structures and evaluation rules [.github/agentic/flows/agentic_stack_controller.py:23]()
- **Native Triage Runner**: `.github/agentic/flows/agentic_native_triage.py` coordinates assessment execution, reproduction validation via `.github/agentic/flows/agentic_reproduction_evidence.py`, and disposition application via `.github/agentic/flows/agentic_triage_review.py` [.github/agentic/flows/agentic_stack_controller.py:18-20]().

Sources: [.github/agentic/flows/agentic_stack_controller.py:15-20](), [.github/agentic/tests/test_agentic_backlog.py:162-190]()

---

## The `agentic_stack.sh` Tooling

The orchestration shell script at `.github/agentic/scripts/agentic_stack.sh` provides local administrative operations for validating execution plans, registering deployments, triggering runs, and retrieving artifacts [.github/agentic/scripts/agentic_stack.sh:1-82]().

### CLI Command Reference

| Command | Implementation / Function | Description |
| :--- | :--- | :--- |
| `validate` | `workflows/fastmcp-stack-*.plan.json` | Validates execution plan JSON structures against Prefect API schemas [.github/agentic/scripts/agentic_stack.sh:20-27]() |
| `register` | `prefect.yaml` deployments | Deploys flows (`cloud-stack-batch`, `cloud-triage-intake`, etc.) to Prefect Cloud for a given git revision [.github/agentic/scripts/agentic_stack.sh:28-41]() |
| `intake` | `deployments/$deployment/create_flow_run` | Triggers a managed intake flow run with stable idempotency keys [.github/agentic/scripts/agentic_stack.sh:42-56]() |
| `run` | `deployments/$deployment/create_flow_run` | Submits a stack controller flow run for a given batch configuration [.github/agentic/scripts/agentic_stack.sh:57-69]() |
| `results` | `/flow_runs/$run` & `/artifacts/filter` | Retrieves final review bins and execution artifacts for a completed controller run [.github/agentic/scripts/agentic_stack.sh:70-81]() |

Sources: [.github/agentic/scripts/agentic_stack.sh:1-82]()

---

# Page: Review Publication and Verification

# Review Publication and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adversarial-review/SKILL.md](.agents/skills/adversarial-review/SKILL.md)
- [.github/agentic/flows/agentic_artifacts.py](.github/agentic/flows/agentic_artifacts.py)
- [.github/agentic/flows/agentic_backlog.py](.github/agentic/flows/agentic_backlog.py)
- [.github/agentic/flows/agentic_existing_review.py](.github/agentic/flows/agentic_existing_review.py)
- [.github/agentic/flows/agentic_mutation_models.py](.github/agentic/flows/agentic_mutation_models.py)
- [.github/agentic/flows/agentic_pr_verification.py](.github/agentic/flows/agentic_pr_verification.py)
- [.github/agentic/flows/agentic_reproduction_evidence.py](.github/agentic/flows/agentic_reproduction_evidence.py)
- [.github/agentic/flows/agentic_review_delivery.py](.github/agentic/flows/agentic_review_delivery.py)
- [.github/agentic/flows/agentic_review_feedback.py](.github/agentic/flows/agentic_review_feedback.py)
- [.github/agentic/flows/agentic_review_publication.py](.github/agentic/flows/agentic_review_publication.py)
- [.github/agentic/flows/agentic_stack_context.py](.github/agentic/flows/agentic_stack_context.py)
- [.github/agentic/flows/agentic_triage_nodes.py](.github/agentic/flows/agentic_triage_nodes.py)
- [.github/agentic/flows/agentic_verification_inputs.py](.github/agentic/flows/agentic_verification_inputs.py)
- [.github/agentic/tests/test_agentic_events.py](.github/agentic/tests/test_agentic_events.py)
- [.github/agentic/tests/test_agentic_existing_review.py](.github/agentic/tests/test_agentic_existing_review.py)
- [.github/agentic/tests/test_agentic_pr_verification.py](.github/agentic/tests/test_agentic_pr_verification.py)
- [.github/agentic/tests/test_agentic_public_output_reporting.py](.github/agentic/tests/test_agentic_public_output_reporting.py)
- [.github/agentic/tests/test_agentic_review_deduplication.py](.github/agentic/tests/test_agentic_review_deduplication.py)
- [.github/agentic/tests/test_agentic_review_publication.py](.github/agentic/tests/test_agentic_review_publication.py)
- [.github/agentic/tests/test_agentic_skills.py](.github/agentic/tests/test_agentic_skills.py)
- [.github/agentic/tests/test_agentic_stack_context.py](.github/agentic/tests/test_agentic_stack_context.py)
- [.github/agentic/workflows/stack-skills.json](.github/agentic/workflows/stack-skills.json)

</details>



## Purpose and Scope
This page details the implementation of the review publication, feedback deduplication, existing-review detection, and PR verification subsystems located within `.github/agentic/`. These components form the automated triage layer that evaluates pull request contributions, protects against input mutations during test execution, and publishes structured adversarial reviews back to GitHub repositories under strict validation guarantees.

---

## 1. Adversarial Review Model & Decision Architecture
The adversarial review framework evaluates whether a pull request solves a reported issue without introducing regressions or altering unintended code boundaries. The core publication helpers in `.github/agentic/flows/agentic_review_publication.py` consume triage outcomes and format reviews for GitHub consumption.

The function `format_review()` constructs the Markdown wrapper containing version markers, baseline/head identifiers, an overview summary, and a collapsible check details block [.github/agentic/flows/agentic_review_publication.py:57-75](). The companion function `review_body()` validates that the underlying assessment contains a decision of type `review_existing` and extracts the retained public-feedback entry matching the target PR number before appending cryptographic feedback metadata [.github/agentic/flows/agentic_review_publication.py:78-94]().

```mermaid
graph TD
    A["ResultDict"] -->|"review_body()"| B["PublicReviewValidation"]
    B -->|get_candidates| C["PublicReviewModel"]
    C -->|summary & evidence| D["format_review()"]
    D -->|Markdown Output| E["attach_feedback()"]
    E --> F["FinalReviewBody"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_publication.review_body"]
      C["flows.agentic_stack_plans.PublicReview"]
      D["flows.agentic_review_publication.format_review"]
      E["flows.agentic_review_feedback.attach_feedback"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_publication.py:28-95]()*

---

## 2. Review Feedback Parsing, Fingerprinting, and Deduplication
To prevent duplicate or redundant comments across identical review states, FastMCP embeds a JSON metadata block inside hidden HTML comments in published reviews. This subsystem is implemented in `.github/agentic/flows/agentic_review_feedback.py`.

Key functions include:
- `normalized()`: Normalizes line endings (`\r\n` to `\n`) across multi-platform execution environments [.github/agentic/flows/agentic_review_feedback.py:17-18]().
- `feedback_key()`: Extracts deterministic fields (outcome and sorted finding identifiers) from a `ReviewFeedback` model [.github/agentic/flows/agentic_review_feedback.py:21-28]().
- `fingerprint()`: Computes an SHA-256 hash over the normalized body content and feedback key [..github/agentic/flows/agentic_review_feedback.py:31-33]().
- `attach_feedback()`: Injects the `<!-- fastmcp-triage-feedback:v1 ... -->` marker containing the payload and body checksum into the review body [..github/agentic/flows/agentic_review_feedback.py:36-49]().
- `read_feedback()`: Parses existing bot comments, validates markers, verifies checksum bindings, and returns structured feedback keys or `None` if tampered or malformed [.github/agentic/flows/agentic_review_feedback.py:52-73]().

```mermaid
graph TD
    A["ReviewBodyAndFeedback"] -->|normalized()| B["NormalizedText"]
    B -->|fingerprint()| C["SHA256Checksum"]
    C -->|attach_feedback()| D["CommentWithFeedbackMarker"]
    D -->|read_feedback()| E["ParsedFeedbackKey"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_feedback.normalized"]
      C["flows.agentic_review_feedback.fingerprint"]
      D["flows.agentic_review_feedback.attach_feedback"]
      E["flows.agentic_review_feedback.read_feedback"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_feedback.py:1-73]()*

---

## 3. Existing-Review Detection and Selection Logic
When evaluating backlog items or pull request batches, FastMCP filters and orchestrates contribution verification through `.github/agentic/flows/agentic_existing_review.py`.

The module provides functions to inspect artifacts, compute verification specs, and verify execution outputs:
- `verification_result()`: Reads Prefect flow run artifacts of type `fastmcp-contribution-verification` and validates input specs against hash digests [..github/agentic/flows/agentic_existing_review.py:24-51]().
- `summary()`: Aggregates execution stages (base, head, adjacent, probe bases/heads) into a standardized status summary with truncated output tails and failure counts [..github/agentic/flows/agentic_existing_review.py:54-89]().
- `unadmitted_selection()`: Identifies pull request numbers that were selected during assessment but not admitted by the deterministic route [..github/agentic/flows/agentic_existing_review.py:92-95]().
- `verification_specs()`: Validates that selected contributions target the correct release branch, restricts evaluation to a maximum of three PRs per batch, and generates immutable `VerificationSpec` models [.github/agentic/flows/agentic_existing_review.py:98-129]().

```mermaid
graph TD
    A["GroupAndItemData"] -->|unadmitted_selection()| B["AdmittedVsUnadmitted"]
    B -->|verification_specs()| C["ListVerificationSpec"]
    C -->|start_verification()| D["PrefectFlowRun"]
    D -->|verification_result()| E["VerificationArtifactDict"]
    E -->|summary()| F["AggregatedSummaryDict"]

    subgraph "Code Entity Space"
      B["flows.agentic_existing_review.unadmitted_selection"]
      C["flows.agentic_existing_review.verification_specs"]
      D["flows.agentic_existing_review.start_verification"]
      E["flows.agentic_existing_review.verification_result"]
      F["flows.agentic_existing_review.summary"]
    end
```
*Sources: [.github/agentic/flows/agentic_existing_review.py:24-129]()*

---

## 4. PR Verification Inputs and Mutation Models
To guarantee test isolation and prevent test pollution or unauthorized environmental mutations during contribution verification, FastMCP implements input snapshotting and mutation rejection in `.github/agentic/flows/agentic_verification_inputs.py`.

- `manifest()`: Recursively walks a repository directory, recording directory modes, symlink destinations, and SHA-256 file digests while ignoring `.git` and `.venv` internals when specified [.github/agentic/flows/agentic_verification_inputs.py:10-44]().
- `VerificationInputs`: A dataclass that seals the source tree manifest, virtual environment (`.venv`), and git metadata prior to command execution [..github/agentic/flows/agentic_verification_inputs.py:47-63]().
- `changes()`: Compares initial manifests against post-execution manifests to detect uncommitted file additions, modifications, or deletions [.github/agentic/flows/agentic_verification_inputs.py:64-89]().
- `reject_mutations()`: Intercepts verification results if environmental changes are detected, overriding the status to `input_mutation` and discarding potentially corrupted test transitions [.github/agentic/flows/agentic_verification_inputs.py:92-102]().

```mermaid
graph TD
    A["RepositoryPath"] -->|manifest()| B["SourceManifestDict"]
    B -->|VerificationInputs()| C["SealedInputsObject"]
    C -->|changes()| D["ListModifiedFiles"]
    D -->|reject_mutations()| E["MutatedResultOrOriginal"]

    subgraph "Code Entity Space"
      B["flows.agentic_verification_inputs.manifest"]
      C["flows.agentic_verification_inputs.VerificationInputs"]
      D["flows.agentic_verification_inputs.changes"]
      E["flows.agentic_verification_inputs.reject_mutations"]
    end
```
*Sources: [.github/agentic/flows/agentic_verification_inputs.py:10-102]()*

---

## 5. GitHub Review Delivery and State Reconciliation
Publishing reviews back to GitHub pull requests requires synchronized handling of concurrency, state drift, and token authorization. This is coordinated by `.github/agentic/flows/agentic_review_delivery.py` and `.github/agentic/flows/agentic_review_publication.py`.

The Prefect task `deliver_reviews()` validates run IDs, checks ownership/expiration constraints, verifies PR open states, and invokes posting routines inside a scoped GitHub installation client context [..github/agentic/flows/agentic_review_delivery.py:37-163](). 

The underlying `post_review()` function in `.github/agentic/flows/agentic_review_publication.py` implements the following sequence:
1. Validates that immutable head and base SHAs are 40-character hex strings and that the review body does not exceed 50 KB [..github/agentic/flows/agentic_review_publication.py:108-117]().
2. Asserts via `current()` that the target PR is open, not draft (unless permitted), not merged, and lacks a `HOLD` label [..github/agentic/flows/agentic_review_publication.py:119-135]().
3. Inspects existing bot reviews to detect semantic equivalence; if the latest feedback matches unchanged outcomes, it returns an `unchanged_feedback` status receipt without re-posting [..github/agentic/flows/agentic_review_publication.py:139-179]().
4. Executes the caller-supplied `guard()` check before submitting the review via GitHub API requests to guarantee that evidence remains fresh [..github/agentic/flows/agentic_review_publication.py:164-188]().

```mermaid
graph TD
    A["DeliverReviewsTask"] -->|deliver_reviews()| B["CheckPRStateAndEvidence"]
    B -->|post_review()| C["FetchExistingBotReviews"]
    C -->|matches latest?| D{"Unchanged Feedback?"}
    D -->|Yes| E["Return Unchanged Receipt"]
    D -->|No| F["Execute Guard & Post to GitHub API"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_delivery.deliver_reviews"]
      C["flows.agentic_review_publication.post_review"]
      E["flows.agentic_review_publication.post_review"]
      F["flows.agentic_review_publication.post_review"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_delivery.py:37-163](), [.github/agentic/flows/agentic_review_publication.py:97-188]()*

---

# Page: Status Site and Backlog Dashboards

# Status Site and Backlog Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backlog-status.yml](.github/workflows/backlog-status.yml)
- [.github/workflows/maintenance-status.yml](.github/workflows/maintenance-status.yml)
- [scripts/backlog_status.py](scripts/backlog_status.py)
- [scripts/maintenance_status.py](scripts/maintenance_status.py)
- [scripts/public_triage.py](scripts/public_triage.py)
- [scripts/rank_issues.py](scripts/rank_issues.py)
- [status-site/README.md](status-site/README.md)
- [status-site/app.js](status-site/app.js)
- [status-site/index.html](status-site/index.html)
- [status-site/operations.css](status-site/operations.css)
- [status-site/operations.html](status-site/operations.html)
- [status-site/operations.js](status-site/operations.js)
- [status-site/style.css](status-site/style.css)
- [tests/test_backlog_status.py](tests/test_backlog_status.py)
- [tests/test_issue_ranking.py](tests/test_issue_ranking.py)
- [tests/test_maintenance_status.py](tests/test_maintenance_status.py)
- [tests/test_public_triage.py](tests/test_public_triage.py)
- [tests/test_status_refresh.cjs](tests/test_status_refresh.cjs)

</details>



## Purpose and Scope
This section documents the maintenance and backlog monitoring stack of FastMCP, residing in `scripts/`, `.github/workflows/`, and `status-site/`. This system automates the collection of GitHub repository activity, computes daily open/close outcomes, evaluates public triage leads and issue rankings, and publishes a static HTML/JS dashboard to GitHub Pages on the `status` branch.

Sources: [`status-site/README.md:1-13`](), [status-site/index.html:1-138]()

---

## 1. Backlog Status Collection Engine (`scripts/backlog_status.py`)
The backlog script queries GitHub via the `gh` CLI to build historical and live snapshots of open issues and pull requests without inferring closures from count deltas.

### Key Functions and Data Flow
- `fetch_items()`: Executes a paginated REST API call to retrieve all issues and pull requests, extracting attributes such as number, state, state reason, creation date, closure date, draft status, and pull request metadata [scripts/backlog_status.py:20-35].
- `newest_number()`: Fetches the single newest issue or pull request number to verify pagination completeness [scripts/backlog_status.py:37-50].
- `require_complete()`: Validates that the collected items contain the newest item number, raising a `RuntimeError` if pagination ended early [scripts/backlog_status.py:53-58].
- `sample()`: Computes point-in-time open counts for issues and pull requests given a specific timestamp (`at`) [scripts/backlog_status.py:78-91].
- `build()`: Aggregates historical samples, daily outcomes using `America/Chicago` timezone conversion [scripts/backlog_status.py:17], and recent event windows [scripts/backlog_status.py:94-153].

```mermaid
graph TD
    A["CLI Invocation / Main"] -->|Calls| B["scripts/backlog_status.py:newest_number"]
    A -->|Calls| C["scripts/backlog_status.py:fetch_items"]
    C -->|Paginated GH API| D[GitHub API REST]
    B -->|Check Completion| E["scripts/backlog_status.py:require_complete"]
    C -->|Parsed JSON Items| F["scripts/backlog_status.py:build"]
    F -->|Computes Daily Outcomes| G["America/Chicago Buckets"]
    F -->|Outputs JSON| H["backlog.json"]

    sub5["Sources: scripts/backlog_status.py:20-186"]
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`scripts/backlog_status.py:20-186`]()

---

## 2. Public Triage Analysis (`scripts/public_triage.py`)
`scripts/public_triage.py` collects public review leads and inspects pull requests without relying on private judgments, model calls, or write credentials.

### Key Components and Logic
- `GitHubReadError`: Custom exception wrapping allowlisted diagnostics (timeout, invalid JSON, HTTP errors) without leaking raw stderr or credentials [scripts/public_triage.py:22-28].
- `github()`: Robust REST request helper with built-in retries, pagination slurp support, and status code extraction [scripts/public_triage.py:30-73].
- `review_binding()`: Validates triage app review markers against target PR numbers, commit SHAs, and body hashes [scripts/public_triage.py:84-101].
- `inspect_pr()`: Checks whether an open PR is eligible (non-draft, non-held), reads target branch baselines, and invokes `read_activity()` to analyze maintainer responses and review bindings [scripts/public_triage.py:113-152].

Sources: [`scripts/public_triage.py:22-179`]()

---

## 3. Issue Ranking and Scoring (`scripts/rank_issues.py`)
`scripts/rank_issues.py` prioritizes open issues for maintainer attention. 

### Scoring and Public Export Profiles
- **Private vs. Public Scoring**: Public scoring profiles exclude author reputation, cross-repository activity, and contributor-quality assessments before sorting [status-site/README.md:45].
- **Model Integration**: Scheduled main runs optionally invoke a language model (via `TYPESAFE_API_KEY`) for advanced issue assessments, strictly capped at ten assessments per run to prevent quota exhaustion [status-site/README.md:47].
- **Signals & Dismissals**: Computes penalties or boosts based on maintainer replies, assignment status, and explicit labels (e.g., `needs more info`, `duplicate`) [tests/test_issue_ranking.py:102-154].

Sources: [`status-site/README.md:45-47`][tests/test_issue_ranking.py:1-195]()

---

## 4. GitHub Actions Maintenance Workflows
Automation runs via two primary GitHub Actions workflows triggered on schedule, manual dispatch, or path updates.

### Workflow Architectures
1. **Maintenance Status (`maintenance-status.yml`)**: Runs twice daily (1 PM and 9 PM UTC) or on manual dispatch. It executes `scripts/rank_issues.py` and `scripts/maintenance_status.py`, uploading artifacts to be published on the `status` branch by a serialized publish job [.github/workflows/maintenance-status.yml:1-106].
2. **Backlog History (`backlog-status.yml`)**: Runs half-hourly (`7,37 * * * *`). It executes `scripts/backlog_status.py` and `scripts/public_triage.py`, validates dashboard refresh ordering via Node tests (`tests/test_status_refresh.cjs`), and commits updates to `backlog.json` and `triage.json` on the `status` branch [.github/workflows/backlog-status.yml:1-130].

```mermaid
graph TD
    A["Cron / Dispatch / PR"] -->|Triggers| B[".github/workflows/backlog-status.yml"]
    B -->|Build Job| C["scripts/backlog_status.py"]
    B -->|Triage Job| D["scripts/public_triage.py"]
    B -->|Test Job| E["tests/test_status_refresh.cjs"]
    C -->|Artifact: backlog.json| F["Publish Job"]
    D -->|Artifact: triage.json| G["Publish Triage Job"]
    F -->|Git Push| H["status Branch"]
    G -->|Git Push| H

    sub5["Sources: .github/workflows/backlog-status.yml:1-130"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/backlog-status.yml:1-130`][.github/workflows/maintenance-status.yml:1-105]()

---

## 5. Static Dashboard Frontend (`status-site/`)
The static dashboard is served directly from the `status` branch via GitHub Pages or local preview servers (`python -m http.server`) [status-site/README.md:3-33].

### Client Architecture (`status-site/app.js`)
- **Data Fetching**: Automatically detects environment. On `prefecthq.github.io`, it reads directly from raw GitHub URLs (`raw.githubusercontent.com/PrefectHQ/fastmcp/status/...`) to avoid Pages rebuild lags; otherwise, it fetches relative JSON files [status-site/app.js:2-9].
- **Keyboard and Pointer Interactions**: `interactions()` attaches pointer move, click, focus, and keydown listeners supporting arrow keys (`ArrowLeft`, `ArrowRight`, `Home`, `End`), `Enter`, and spacebar inspection of historical snapshots and activity days [status-site/app.js:110-144].
- **Freshness Control**: `tests/test_status_refresh.cjs` verifies that older successful or failed responses cannot overwrite newer refreshes, ensuring strict data monotonicity [tests/test_status_refresh.cjs:92-135].

```mermaid
graph TD
    A["status-site/index.html"] -->|Loads| B["status-site/app.js"]
    B -->|Fetches DATA_URL| C["backlog.json"]
    B -->|Fetches TRIAGE_URL| D["triage.json"]
    B -->|Renders SVG Charts| E["chartFrame / backlog / interactions"]
    E -->|User Input: Arrow Keys / Pointer| F["Readout & Detail DOM Update"]

    sub5["Sources: status-site/app.js:1-215, status-site/index.html:1-138"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`status-site/README.md:1-64`][status-site/app.js:1-215][status-site/index.html:1-138][tests/test_status_refresh.cjs:1-185]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/agentic/flows/agentic_stack_controller.py](.github/agentic/flows/agentic_stack_controller.py)
- [.github/agentic/flows/agentic_stack_runtime.py](.github/agentic/flows/agentic_stack_runtime.py)
- [.github/agentic/flows/agentic_triage_plan.py](.github/agentic/flows/agentic_triage_plan.py)
- [.github/agentic/flows/agentic_triage_review.py](.github/agentic/flows/agentic_triage_review.py)
- [.github/agentic/tests/test_agentic_native_triage.py](.github/agentic/tests/test_agentic_native_triage.py)
- [.github/agentic/tests/test_agentic_triage_review.py](.github/agentic/tests/test_agentic_triage_review.py)
- [.github/agentic/workflows/stack-models.json](.github/agentic/workflows/stack-models.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/getting-started/quickstart.mdx](docs/getting-started/quickstart.mdx)
- [docs/outbound-referrer.js](docs/outbound-referrer.js)
- [docs/servers/auth/oauth-proxy.mdx](docs/servers/auth/oauth-proxy.mdx)
- [docs/servers/skills.mdx](docs/servers/skills.mdx)
- [docs/updates.mdx](docs/updates.mdx)
- [docs/v2/changelog.mdx](docs/v2/changelog.mdx)
- [docs/v2/getting-started/installation.mdx](docs/v2/getting-started/installation.mdx)
- [docs/v2/getting-started/quickstart.mdx](docs/v2/getting-started/quickstart.mdx)
- [docs/v2/updates.mdx](docs/v2/updates.mdx)
- [docs/v3/changelog.mdx](docs/v3/changelog.mdx)
- [fastmcp_slim/fastmcp/skills/provider.py](fastmcp_slim/fastmcp/skills/provider.py)
- [fastmcp_slim/fastmcp/skills/skill.py](fastmcp_slim/fastmcp/skills/skill.py)
- [fastmcp_slim/fastmcp/utilities/openapi/director.py](fastmcp_slim/fastmcp/utilities/openapi/director.py)
- [fastmcp_slim/fastmcp/utilities/skills.py](fastmcp_slim/fastmcp/utilities/skills.py)
- [fastmcp_slim/pyproject.toml](fastmcp_slim/pyproject.toml)
- [tests/server/auth/test_oauth_proxy_storage.py](tests/server/auth/test_oauth_proxy_storage.py)
- [tests/server/providers/openapi/test_header_path_serialization.py](tests/server/providers/openapi/test_header_path_serialization.py)
- [tests/server/providers/openapi/test_query_key_collisions.py](tests/server/providers/openapi/test_query_key_collisions.py)
- [tests/skills/test_deprecated_paths.py](tests/skills/test_deprecated_paths.py)
- [tests/utilities/openapi/test_null_body.py](tests/utilities/openapi/test_null_body.py)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, architectural patterns, codebase-specific jargon, and abbreviations required for onboarding engineers to bridge high-level Model Context Protocol (MCP) concepts with their exact implementations across the FastMCP codebase.

---

## Core MCP Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Tool** | An executable function exposed to an LLM, possessing a structured JSON Schema for argument validation and return content blocks. | [README.md:36-40]() |
| **Resource** | Static or dynamic text/binary data read by clients, uniquely addressed by URIs. | [docs/servers/resources.mdx:10-11]() |
| **Resource Template** | A parameterized URI pattern (RFC 6570) allowing dynamic resource resolution based on URI variables. | [docs/updates.mdx:46-47]() |
| **Prompt** | A predefined template generating structured message sequences for LLM interactions. | [docs/servers/prompts.mdx:10-11]() |
| **Transport** | The communication protocol layer connecting clients and servers (`stdio`, `http`, `sse`, `in-memory`). | [docs/getting-started/welcome.mdx:50-51]() |
| **Protocol Era** | Refers to protocol revisions: **Legacy** (handshake-based) and **Modern** (sessionless `2026-07-28` version). | [docs/changelog.mdx:130-133]() |

**Sources:** [README.md](), [docs/servers/resources.mdx](), [docs/servers/prompts.mdx](), [docs/getting-started/welcome.mdx](), [docs/changelog.mdx]()

---

## FastMCP Specific Architecture

### Components and Skills
FastMCP standardizes discoverable items under a unified hierarchy anchored by `FastMCPComponent`, alongside storage-neutral agent skills [fastmcp_slim/fastmcp/skills/skill.py:86-105]().

*   **FastMCPComponent**: Base class defining metadata properties (`name`, `version`, `tags`, `meta`) and a canonical `key` property [CLAUDE.md:68-68]().
*   **Skill**: Storage-neutral authoring class representing a `SKILL.md` file plus supporting files [fastmcp_slim/fastmcp/skills/skill.py:87-92]().
*   **MCPSkill**: The wire-model Pydantic representation used for protocol transport and client/server serialization [fastmcp_slim/fastmcp/skills/skill.py:120-123]().

### Providers and Aggregation
*   **LocalProvider**: Registers local components defined via decorators. [CLAUDE.md:63-66]()
*   **ProxyProvider**: Wraps a remote server client to expose backend components locally. [docs/servers/providers/proxy.mdx:10-11]()
*   **SkillCatalogProvider**: Serves static or dynamically generated `Skill` instances as resources and via the Skills extension [fastmcp_slim/fastmcp/skills/provider.py:81-91]().
*   **SkillsDirectoryProvider**: Scans local directories for `SKILL.md` files, validating and serving them [docs/servers/skills.mdx:73-85]().

### Component Discovery and Execution Mapping
The following diagram bridges natural language configuration concepts to their concrete classes and methods in the codebase.

Title: Component Discovery and Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["LocalToolDecorator"]
        NL2["RemoteServerProxy"]
        NL3["SkillCatalogFolder"]
    end

    subgraph "CodeEntitySpace"
        CE1["FastMCP.tool()"] --> CE4["LocalProvider"]
        CE2["ProxyProvider"] --> CE5["ProxyClient"]
        CE3["SkillCatalogProvider"] --> CE6["SkillFileResource"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
**Sources:** [CLAUDE.md:63-66](), [docs/servers/providers/proxy.mdx:10-11](), [fastmcp_slim/fastmcp/skills/provider.py:44-60]()

---

## Agentic Triage Vocabulary

FastMCP incorporates an automated agentic triage framework (.github/agentic) for processing repository issues, executing validation flows, and publishing reviews.

*   **Batch**: A scheduled group of issues processed together within an expiration window [.github/agentic/flows/agentic_stack_controller.py:23-23]().
*   **Runtime**: Encapsulates workflow execution parameters, source hashes, and agent plans [.github/agentic/flows/agentic_stack_runtime.py:24-34]().
*   **Admission**: Represents an issue context submitted to native triage pipelines [.github/agentic/flows/agentic_stack_controller.py:168-182]().
*   **Adversarial Review**: An independent code review step executed on public-facing issues [.github/agentic/tests/test_agentic_triage_review.py:78-80]().
*   **Sol**: The designated high-tier model (`gpt-6.1-sol`) utilized for running adversarial triage reviews [.github/agentic/tests/test_agentic_triage_review.py:113-117]().

### Agentic Triage Stack Execution Mapping
The following diagram maps triage operations to their concrete controller functions and execution models.

Title: Agentic Triage Stack Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["IssueBatchController"]
        NL2["IntakeAndReproduction"]
        NL3["AdversarialReviewStage"]
    end

    subgraph "CodeEntitySpace"
        CE1["run_batch()"] --> CE2["batch_owner()"]
        CE2 --> CE3["run_native_triage()"]
        CE3 --> CE4["apply_disposition()"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE4
```
**Sources:** [.github/agentic/flows/agentic_stack_controller.py:40-58](), [.github/agentic/tests/test_agentic_triage_review.py:21-31]()

---

## Technical Jargon

*   **Context Injection**: Automatic parameter inspection where FastMCP injects a `Context` instance into handler signatures via dependency injection [docs/servers/context.mdx:34-48]().
*   **Elicitation**: A pattern (`ctx.elicit()`) pausing server execution to prompt users for structured input across multi-round trips [docs/servers/context.mdx:143-152]().
*   **RequestDirector**: A utility class (`RequestDirector`) responsible for translating `HTTPRoute` models and arguments into `httpx2.Request` objects using `openapi-core` [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-83]().
*   **Session State**: Ephemeral key-value storage scoped to an active connection using `UserSession` and `SessionId` [docs/servers/sessions.mdx:10-11]().
*   **DCR (Dynamic Client Registration)**: OAuth 2.0 extension enabling automated client registration with authorization servers [docs/servers/auth/oauth-proxy.mdx:12-14]().

**Sources:** [docs/servers/context.mdx:34-48](), [docs/servers/sessions.mdx:10-11](), [fastmcp_slim/fastmcp/utilities/openapi/director.py:80-83]()

---

## Internal Class Relationships

Title: FastMCP Architecture Delegation
```mermaid
classDiagram
    class FastMCP {
        +run()
        +tool()
        +resource()
        +http_app()
    }
    class Client {
        +call_tool()
        +read_resource()
        +initialize()
    }
    class Context {
        +info()
        +report_progress()
        +elicit()
        +set_state()
    }
    class ProxyProvider {
        +ClientFactoryT client_factory
        +get_tools()
    }

    FastMCP ..> Context : "injects_into_handlers"
    FastMCP o-- ProxyProvider : "uses_for_remote_tools"
    ProxyProvider o-- Client : "relays_to_backend"
```
**Sources:** [docs/servers/context.mdx:16-29](), [docs/clients/client.mdx:12-14](), [docs/servers/providers/proxy.mdx:57-62]()

---

## Abbreviations

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Transport mechanism for server-to-client push notifications in HTTP MCP deployments. [docs/servers/http.mdx:10-11]() |
| **TTL** | Time To Live | Expiration duration governing session states, caches, or token validity. [docs/servers/sessions.mdx:10-11]() |
| **JWKS** | JSON Web Key Set | Cryptographic key container verifying JWT signatures. [docs/changelog.mdx:43-43]() |
| **CIMD** | Client Information Metadata Document | Metadata specification used during OAuth registration flows. [docs/servers/auth/oauth-proxy.mdx:12-14]() |
| **ASGI** | Asynchronous Server Gateway Interface | Standard for asynchronous Python web applications used for HTTP deployments. [docs/servers/http.mdx:10-11]() |
| **SEP** | Standard Extension Proposal | Protocol extension proposal format (e.g., SEP-2663 for background tasks). [docs/servers/tasks.mdx:10-11]() |

**Sources:** [docs/servers/http.mdx](), [docs/servers/sessions.mdx](), [docs/changelog.mdx](), [docs/servers/auth/oauth-proxy.mdx](), [docs/servers/tasks.mdx]()