# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark.md](benchmark.md)
- [docs/home/index.mdx](docs/home/index.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [docs/python/development/telemetry.mdx](docs/python/development/telemetry.mdx)
- [docs/python/getting-started/quickstart.mdx](docs/python/getting-started/quickstart.mdx)
- [docs/python/getting-started/welcome.mdx](docs/python/getting-started/welcome.mdx)
- [docs/snippets/simple-split-card.jsx](docs/snippets/simple-split-card.jsx)
- [docs/typescript/getting-started/welcome.mdx](docs/typescript/getting-started/welcome.mdx)
- [docs/typescript/server/authentication/providers/clerk.mdx](docs/typescript/server/authentication/providers/clerk.mdx)
- [docs/typescript/server/prompts.mdx](docs/typescript/server/prompts.mdx)
- [docs/typescript/server/resources.mdx](docs/typescript/server/resources.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)
- [libraries/typescript/README.md](libraries/typescript/README.md)
- [libraries/typescript/packages/cli/README.md](libraries/typescript/packages/cli/README.md)
- [libraries/typescript/packages/create-mcp-use-app/README.md](libraries/typescript/packages/create-mcp-use-app/README.md)
- [libraries/typescript/packages/create-mcp-use-app/TESTING.md](libraries/typescript/packages/create-mcp-use-app/TESTING.md)
- [libraries/typescript/packages/create-mcp-use-app/src/index.ts](libraries/typescript/packages/create-mcp-use-app/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/test-cli.sh](libraries/typescript/packages/create-mcp-use-app/test-cli.sh)
- [libraries/typescript/packages/inspector/README.md](libraries/typescript/packages/inspector/README.md)
- [libraries/typescript/packages/server/README.md](libraries/typescript/packages/server/README.md)
- [static/logo_black.svg](static/logo_black.svg)
- [static/logo_white.svg](static/logo_white.svg)
- [static/python.svg](static/python.svg)
- [static/readme/chatgpt-hello-world.jpg](static/readme/chatgpt-hello-world.jpg)
- [static/readme/inspector-hello-world.jpg](static/readme/inspector-hello-world.jpg)
- [static/typescript.svg](static/typescript.svg)

</details>



## Purpose and Scope

The **mcp-use** repository is a comprehensive dual-language (Python and TypeScript) framework for the **Model Context Protocol (MCP)**. It enables developers to build, test, and deploy full-stack MCP applications, including intelligent agents, clients, and servers. The framework is specifically designed to support **MCP Apps**, which bridge the gap between LLM tool execution and interactive React-based user interfaces (Views) within platforms like ChatGPT and Claude.

Sources: [README.md:10-19](), [libraries/python/README.md:29-32](), [libraries/typescript/README.md:29-31]()

---

## Repository Architecture

The codebase is organized as a monorepo containing SDKs, CLI tools, and debugging utilities. It maintains feature parity for core MCP primitives while offering specialized capabilities in each language ecosystem (e.g., React Views in TypeScript, LangChain integration in Python).

**Monorepo Structural Overview**
```mermaid
graph TD
    subgraph "mcp-use Monorepo"
        subgraph "libraries/typescript"
            TS_CORE["mcp-use (Server SDK)"]
            TS_AGENT["@mcp-use/agent"]
            TS_CLIENT["@mcp-use/client"]
            TS_CLI["@mcp-use/cli"]
            TS_INSPECTOR["@mcp-use/inspector"]
            TS_CREATE["create-mcp-use-app"]
        end

        subgraph "libraries/python"
            PY_CORE["mcp-use (PyPI)"]
            PY_AGENT["MCPAgent"]
            PY_CLIENT["MCPClient"]
            PY_SERVER["MCPServer"]
        end

        subgraph "Documentation & Assets"
            DOCS["docs/"]
            SKILLS["skills/ (AI Coding Skills)"]
        end
    end

    TS_CLI -- "manages" --> TS_CORE
    TS_INSPECTOR -- "debugs" --> TS_CORE
    TS_AGENT -- "uses" --> TS_CLIENT
    TS_CREATE -- "scaffolds" --> TS_CORE
    PY_AGENT -- "uses" --> PY_CLIENT
    PY_CLIENT -- "connects to" --> PY_SERVER
    PY_CORE -- "provides" --> PY_AGENT
    PY_CORE -- "provides" --> PY_CLIENT
    PY_CORE -- "provides" --> PY_SERVER
```
Sources: [README.md:27](), [libraries/python/README.md:27](), [libraries/typescript/README.md:24]()

---

## TypeScript SDK Architecture

The TypeScript implementation is built on the **official MCP v2 SDK** and is optimized for high-performance server-side and browser-based applications. It introduces the concept of **Native Views**, allowing developers to bind React components directly to MCP tools.

**TypeScript Entity & Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        USER["User Query"]
        LLM["Large Language Model"]
    end

    subgraph "Code Entity Space"
        AGENT["MCPAgent (@mcp-use/agent)"]
        CLIENT["MCPClient (@mcp-use/client)"]
        SERVER["MCPServer (mcp-use)"]
        VIEW["React View (useToolContext)"]
    end

    USER -- "Instructs" --> LLM
    LLM -- "Calls tool" --> AGENT["MCPAgent (@mcp-use/agent)"]
    AGENT -- "Invokes tool" --> CLIENT["MCPClient (@mcp-use/client)"]
    CLIENT -- "JSON-RPC (Stdio/SSE/WebSocket)" --> SERVER["MCPServer (mcp-use)"]
    SERVER -- "Tool execution result + View metadata" --> VIEW["React View (useToolContext)"]
    VIEW -- "User interaction (useCallTool())" --> SERVER
```
Sources: [README.md:176-212](), [libraries/typescript/README.md:81-92]()

### Key Components (TypeScript)
| Component | Package / Entity | Role |
| :--- | :--- | :--- |
| **Server** | `mcp-use` | Defines tools, resources, and prompts. Supports dynamic View binding. [README.md:114-166]() |
| **Agent** | `MCPAgent` | Orchestrates multi-step reasoning using LLMs and MCP tools. [libraries/typescript/README.md:36]() |
| **Client** | `MCPClient` | Connects to MCP servers for programmatic tool access. [libraries/typescript/README.md:37]() |
| **Inspector** | `@mcp-use/inspector` | A web-based debugger for testing tools and previewing Views. [libraries/typescript/packages/inspector/README.md:24-25]() |
| **CLI** | `@mcp-use/cli` | Provides `dev`, `build`, `start`, `client`, `screenshot`, and `deploy` commands. [libraries/typescript/packages/cli/README.md:17-26]() |
| **Scaffolding** | `create-mcp-use-app` | Initializes new MCP projects with templates. [libraries/typescript/packages/create-mcp-use-app/README.md:24-25]() |

Sources: [README.md:114-166](), [libraries/typescript/README.md:36-41](), [libraries/typescript/packages/inspector/README.md:24-25](), [libraries/typescript/packages/cli/README.md:17-26](), [libraries/typescript/packages/create-mcp-use-app/README.md:24-25]()

---

## Python SDK Architecture

The Python SDK provides a robust framework for building MCP servers and agents, leveraging **Pydantic** for schema validation and **LangChain** for LLM orchestration.

**Python Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_QUERY["User Query"]
        LLM_PROVIDER["LLM Provider (e.g., OpenAI, Anthropic)"]
    end

    subgraph "Code Entity Space"
        PY_AGENT["MCPAgent (mcp_use.MCPAgent)"]
        PY_CLIENT["MCPClient (mcp_use.MCPClient)"]
        PY_SERVER["MCPServer (mcp_use.MCPServer)"]
        LANGCHAIN_LLM["LangChain LLM"]
    end

    USER_QUERY -- "Input" --> PY_AGENT
    PY_AGENT -- "Uses" --> LANGCHAIN_LLM
    PY_AGENT -- "Connects to" --> PY_CLIENT
    PY_CLIENT -- "Transport (Stdio/SSE/HTTP)" --> PY_SERVER
    PY_SERVER -- "Exposes" --> TOOLS["Tools"]
    PY_SERVER -- "Exposes" --> RESOURCES["Resources"]
    PY_SERVER -- "Exposes" --> PROMPTS["Prompts"]
    LANGCHAIN_LLM -- "Tool Calling" --> PY_AGENT
```
Sources: [libraries/python/README.md:29-39](), [libraries/python/examples/browser_use.py:15-16]()

### Key Components (Python)
*   **MCPAgent**: An AI-powered agent that uses tools from MCP servers to accomplish tasks, reasoning across multiple steps [libraries/python/README.md:36](). It integrates with various LLM providers via LangChain [libraries/python/README.md:69-70]().
*   **MCPClient**: Connects directly to MCP servers for programmatic tool access [libraries/python/README.md:37]().
*   **MCPServer**: Allows creation, testing, and deployment of MCP servers [libraries/python/README.md:38](). It supports defining tools, resources, and prompts.
*   **Transport Layer**: Supports `Stdio`, `SSE`, and `Streamable HTTP` protocols [libraries/python/README.md:55-56]().

Sources: [libraries/python/README.md:36-38](), [libraries/python/README.md:55-56](), [libraries/python/README.md:69-70]()

---

## Core MCP Primitives

The framework implements the four primary primitives defined by the Model Context Protocol:

1.  **Tools**: Executable functions that allow LLMs to interact with external systems. Defined using Zod schemas in TS [README.md:123-131]() or Pydantic in Python [docs/home/index.mdx:141-147]().
2.  **Resources**: URI-addressable data sources (e.g., `file://`, `postgres://`) that provide context to the model.
3.  **Prompts**: Pre-defined templates that guide the LLM's behavior or provide structured input forms.
4.  **Views (TypeScript Only)**: Interactive React components that render tool outputs in supported host applications (e.g., ChatGPT, Claude). [README.md:176-212]()

Sources: [README.md:123-131](), [README.md:176-212](), [docs/home/index.mdx:141-147]()

---

## Performance and Deployment

The TypeScript framework (v2) is engineered for high-performance environments:
*   **Throughput**: Achieves 10,982.2 median operations per second, a 27.5% increase over v1 [benchmark.md:36-37]().
*   **Cold Start**: Exhibits a median cold launch time of 68.145 ms, making it suitable for serverless/edge deployment [benchmark.md:73]().
*   **Deployment**: Supports various transport mechanisms including Stdio, SSE, and Streamable HTTP [libraries/python/README.md:55-56](). The CLI also provides `deploy` commands for various environments [libraries/typescript/packages/cli/README.md:23]().

Sources: [benchmark.md:36-37](), [benchmark.md:73](), [libraries/python/README.md:55-56](), [libraries/typescript/packages/cli/README.md:23]()

---

## Next Steps
*   **[Getting Started](2. Getting Started)**: Install the SDKs and run your first server.
*   **[Python SDK](3. Python SDK)**: Deep dive into Python agent and server development.
*   **[TypeScript SDK](4. TypeScript SDK)**: Learn about building MCP Apps and React Views.
*   **[Development Tools](5. Development Tools)**: Master the CLI and Inspector.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/home/index.mdx](docs/home/index.mdx)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/python/development/telemetry.mdx](docs/python/development/telemetry.mdx)
- [docs/python/getting-started/quickstart.mdx](docs/python/getting-started/quickstart.mdx)
- [docs/python/getting-started/welcome.mdx](docs/python/getting-started/welcome.mdx)
- [docs/snippets/simple-split-card.jsx](docs/snippets/simple-split-card.jsx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/getting-started/welcome.mdx](docs/typescript/getting-started/welcome.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/authentication/providers/clerk.mdx](docs/typescript/server/authentication/providers/clerk.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [docs/typescript/server/prompts.mdx](docs/typescript/server/prompts.mdx)
- [docs/typescript/server/resources.mdx](docs/typescript/server/resources.mdx)

</details>



This document provides an overview of initial setup and basic usage patterns for the mcp-use framework. It covers both the Python and TypeScript SDKs at a high level, orienting new users to the dual-language architecture and common workflows.

For detailed installation instructions, see [Installation](#2.1). For language-specific tutorials with complete examples, see [Quick Start - Python](#2.2) and [Quick Start - TypeScript](#2.3). For information about development tooling, see [CLI Tools Overview](#2.4).

## Overview

The mcp-use repository is a dual-language framework providing parallel implementations of the Model Context Protocol. Both implementations share conceptual parity for client and agent functionality, but differ in their specific platform features:

| Capability | Python SDK | TypeScript SDK |
|------------|-----------|----------------|
| **MCP Client** | ✅ `MCPClient` class | ✅ `MCPClient` class |
| **AI Agent** | ✅ `MCPAgent` class | ✅ `MCPAgent` class |
| **MCP Server Creation** | ✅ `MCPServer` class | ✅ `MCPServer` class |
| **UI Widgets (MCP Apps)** | ❌ N/A | ✅ React components in `views/` |
| **CLI Tools** | ✅ `create-mcp-use` | ✅ `mcp-use`, `create-mcp-use-app` |
| **Inspector** | ✅ Built-in Web UI | ✅ Built-in Web UI |

Sources: [docs/home/index.mdx:30-36](), [docs/python/getting-started/quickstart.mdx:11-25](), [docs/typescript/getting-started/installation.mdx:45-48]()

## Dual-Language Architecture

**Diagram: Package Structure and Relationships**

```mermaid
graph TB
    subgraph "Python Space (mcp-use)"
        PyAgent["MCPAgent<br/>mcp_use.MCPAgent"]
        PyClient["MCPClient<br/>mcp_use.MCPClient"]
        PyServer["MCPServer<br/>mcp_use.MCPServer"]
        PyCLI["create-mcp-use<br/>CLI Scaffolder"]
    end
    
    subgraph "TypeScript Space (mcp-use)"
        TSAgent["MCPAgent<br/>class MCPAgent"]
        TSClient["MCPClient<br/>class MCPClient"]
        TSServer["MCPServer<br/>class MCPServer"]
        TSCLI["mcp-use<br/>Framework CLI"]
        TSCreate["create-mcp-use-app<br/>Scaffolding Tool"]
        TSReact["mcp-use/react<br/>useToolContext() hook"]
    end
    
    subgraph "MCP Ecosystem"
        PlaywrightMCP["@playwright/mcp<br/>Browser automation"]
        EverythingMCP["@modelcontextprotocol/server-everything<br/>Reference server"]
        CustomMCP["Custom MCP Server<br/>(Any Language)"]
    end
    
    PyAgent -->|"uses"| PyClient
    TSAgent -->|"uses"| TSClient
    
    PyClient -->|"connects to"| CustomMCP
    TSClient -->|"connects to"| CustomMCP
    
    PyServer -->|"creates"| CustomMCP
    TSServer -->|"creates"| CustomMCP
    
    TSCLI -->|"manages"| TSServer
    TSCreate -->|"scaffolds"| TSServer
    PyCLI -->|"scaffolds"| PyServer
```

The Python SDK is distributed as `mcp-use` on PyPI, while the TypeScript SDK provides a modular set of tools including the core library and scaffolding utilities. Both SDKs are designed to be "full-stack," meaning they can act as both the consumer (Client/Agent) and the provider (Server) of MCP primitives.

Sources: [docs/home/index.mdx:30-37](), [docs/python/getting-started/quickstart.mdx:11-19](), [docs/python/getting-started/quickstart.mdx:180-184](), [docs/typescript/getting-started/installation.mdx:14-18]()

## Prerequisites

### Python SDK Requirements
| Requirement | Version | Notes |
|------------|---------|-------|
| Python | >=3.10 | Required for modern type hinting and async support. |
| Package Manager | `pip`, `uv`, or `poetry` | Used to install `mcp-use`. |

Sources: [docs/python/getting-started/quickstart.mdx:34-44]()

### TypeScript SDK Requirements
| Requirement | Version | Notes |
|------------|---------|-------|
| Node.js | 22.22.2+ | Minimum version for server and CLI features. |
| Package Manager | `npm`, `pnpm`, or `Bun` | Used for scaffolding and dev server. |

Sources: [docs/typescript/getting-started/installation.mdx:7-11](), [docs/typescript/getting-started/quickstart.mdx:21-24]()

## Basic Workflow Pattern

**Diagram: Common Agent Execution Flow Across Languages**

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Agent as "MCPAgent"
    participant Client as "MCPClient"
    participant LLM as "LLM (OpenAI/Anthropic)"
    participant Server as "MCPServer"
    
    User->>Client: Initialize with config
    User->>Agent: new MCPAgent(llm, client)
    User->>Agent: agent.run(prompt)
    
    loop Agent Loop
        Agent->>Client: List available tools
        Client->>Server: list_tools()
        Server-->>Client: Tool Definitions
        Agent->>LLM: Prompt + Tool Definitions
        LLM-->>Agent: call_tool(name, args)
        Agent->>Client: call_tool(name, args)
        Client->>Server: call_tool(name, args)
        Server-->>Client: tool_result (text/structuredContent)
        Client-->>Agent: Observation
    end
    
    Agent-->>User: Final Response
```

This sequence applies to both Python's `MCPAgent.run()` and TypeScript's `MCPAgent.run()` methods. The agent handles the complexity of managing conversation history and translating LLM tool calls into protocol-compliant requests.

Sources: [docs/python/getting-started/quickstart.mdx:57-89](), [docs/python/getting-started/quickstart.mdx:15-19](), [docs/typescript/getting-started/quickstart.mdx:14-19]()

## Configuration Format

Both SDKs use a similar structure for defining MCP server instances.

### Python Server Instance
```python
from mcp_use import MCPServer
server = MCPServer(name="Weather Server", version="1.0.0")
```
Sources: [docs/home/index.mdx:137-139]()

### TypeScript Server Instance
```typescript
import { MCPServer } from "mcp-use";
const server = new MCPServer({
  name: "my-server",
  version: "1.0.0",
});
```
Sources: [docs/home/index.mdx:95-101]()

## Core Class Hierarchy

### Key Differences:
- **Python**: Leverages `pydantic` for schema validation and `Annotated` types for tool definitions. It also includes an opt-out telemetry system for tracking execution patterns. [docs/home/index.mdx:134-149](), [docs/python/development/telemetry.mdx:7-18]()
- **TypeScript**: Uses `zod` for schema validation and integrates with React via `mcp-use/react` for rendering interactive MCP App views. [docs/typescript/server/index.mdx:30-48](), [docs/typescript/server/index.mdx:52-65]()

Sources: [docs/python/getting-started/quickstart.mdx:11-25](), [docs/home/index.mdx:30-36]()

## Client vs Agent Pattern

The framework offers two distinct usage patterns:

### Pattern 1: Direct Client Usage (No LLM)
Use `MCPClient` directly when you want programmatic control over MCP primitives.
- **Python**: Initialize `MCPClient` and use `session.call_tool("add", {"a": 1, "b": 2})`. [docs/python/getting-started/quickstart.mdx:128-152]()
- **TypeScript**: Use the CLI client to test endpoints: `npx mcp-use client local tools list`. [docs/typescript/getting-started/quickstart.mdx:70-75]()

### Pattern 2: AI Agent (With LLM)
Use `MCPAgent` for autonomous reasoning where the LLM decides which tools to call.
- **Python**: `result = await agent.run("Find the best restaurant...")`. [docs/python/getting-started/quickstart.mdx:72-82]()
- **TypeScript**: Build agents with tool calling capabilities using the Agent SDK. [docs/typescript/getting-started/quickstart.mdx:14-19]()

## Development Workflows

### Project Scaffolding
- **TypeScript**: `npx create-mcp-use-app@latest`. [docs/home/index.mdx:88-90]()
- **Python**: `uvx --from mcp-use create-mcp-use my-server`. [docs/python/getting-started/quickstart.mdx:180-181]()

### Debugging with Inspector
The **MCP Inspector** is a web-based tool for testing servers interactively. It is auto-included in every server:
- **TypeScript**: Accessible at `http://localhost:3000/mcp/inspector` by default during `npm run dev`. [docs/home/index.mdx:251-256](), [docs/inspector/index.mdx:26-29]()
- **Python**: Accessible at `http://localhost:8000/inspector` when running with `transport="streamable-http"`. [docs/home/index.mdx:151-153]()

## Next Steps

- **Installation**: Detailed setup instructions for both languages. See [Installation](#2.1).
- **Quick Start - Python**: Walkthrough of building a Python agent and server. See [Quick Start - Python](#2.2).
- **Quick Start - TypeScript**: Walkthrough of building a TS server and MCP App. See [Quick Start - TypeScript](#2.3).
- **CLI Tools Overview**: Introduction to `mcp-use` CLI, `mcp-inspect`, and `create-mcp-use-app`. See [CLI Tools Overview](#2.4).

Sources: [docs/home/index.mdx:84-157](), [docs/python/getting-started/quickstart.mdx:218-230]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/images/py_welcome.png](docs/images/py_welcome.png)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/python/changelog/1_3_11.mdx](docs/python/changelog/1_3_11.mdx)
- [docs/python/changelog/1_3_12.mdx](docs/python/changelog/1_3_12.mdx)
- [docs/python/changelog/1_3_13.mdx](docs/python/changelog/1_3_13.mdx)
- [docs/python/changelog/1_4_0.mdx](docs/python/changelog/1_4_0.mdx)
- [docs/python/changelog/1_4_1.mdx](docs/python/changelog/1_4_1.mdx)
- [docs/python/changelog/1_5_0.mdx](docs/python/changelog/1_5_0.mdx)
- [docs/python/changelog/1_5_2.mdx](docs/python/changelog/1_5_2.mdx)
- [docs/python/changelog/1_7_0.mdx](docs/python/changelog/1_7_0.mdx)
- [docs/python/changelog/changelog.mdx](docs/python/changelog/changelog.mdx)
- [docs/python/development/security.mdx](docs/python/development/security.mdx)
- [docs/python/getting-started/installation.mdx](docs/python/getting-started/installation.mdx)
- [docs/python/server/compatibility.mdx](docs/python/server/compatibility.mdx)
- [docs/python/server/inspector.mdx](docs/python/server/inspector.mdx)
- [docs/python/server/openmcp.mdx](docs/python/server/openmcp.mdx)
- [docs/snippets/contributors.jsx](docs/snippets/contributors.jsx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [libraries/python/pyproject.toml](libraries/python/pyproject.toml)

</details>



This page provides installation instructions for both the Python and TypeScript SDKs of the `mcp-use` framework. It covers prerequisites, package installation, optional dependencies, and environment setup.

## Overview

The `mcp-use` framework is a dual-language (Python + TypeScript) implementation of the Model Context Protocol. While both SDKs provide client and agent capabilities, the TypeScript SDK additionally includes advanced server creation tools, UI widget support, and development utilities.

- **Python SDK**: A library for building MCP clients and agents, integrated with LangChain. Supports `MCPServer` with built-in Inspector and OpenMCP metadata [libraries/python/pyproject.toml:2-4]().
- **TypeScript SDK**: A monorepo-based framework for building MCP servers (with HMR and Edge support), clients (Node.js/Browser/React), and agents [docs/typescript/server/index.mdx:12-19]().
- **Development Tools**: CLI utilities for scaffolding, building, and inspecting MCP servers [docs/typescript/getting-started/quickstart.mdx:31-32]().

## Prerequisites

### Python Requirements

The Python SDK requires:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥ 3.11 | Core runtime |
| pip or uv | Latest | Package installation |

**Platform Support**: OS-independent (Linux, macOS, Windows).

Sources: [libraries/python/pyproject.toml:10](), [libraries/python/pyproject.toml:16-21]()

### TypeScript Requirements

The TypeScript SDK requires:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Node.js | ≥ 22.22.2 | Minimum runtime environment |
| npm, pnpm, or Bun | Latest | Package management |

Sources: [docs/typescript/getting-started/installation.mdx:8-9]()

## Installation Architecture

```mermaid
graph TD
    subgraph "Python SDK Installation"
        PyPip["pip install mcp-use"]
        PyBase["Core Package<br/>mcp-use"]
        PyOpt["Optional Dependencies"]
        
        PyPip -->|installs| PyBase
        PyBase -->|requires| PyCore["Core Dependencies<br/>mcp>=1.24.0<br/>langchain>=1.0.0<br/>pydantic>=2.11.0"]
        PyOpt -->|anthropic| PyAnthropic["langchain_anthropic"]
        PyOpt -->|openai| PyOpenAI["langchain_openai"]
        PyOpt -->|search| PySearch["fastembed>=0.3.0"]
        PyOpt -->|e2b| PyE2B["e2b-code-interpreter>=1.5.0"]
    end
    
    subgraph "TypeScript SDK Installation"
        TSNpm["npm/pnpm/bun install"]
        TSCore["Core Package<br/>mcp-use"]
        TSClientPkg["@mcp-use/client"]
        TSAgentPkg["@mcp-use/agent"]
        TSTools["Development Tools"]
        
        TSNpm -->|installs| TSCore
        TSNpm -->|installs| TSClientPkg
        TSNpm -->|installs| TSAgentPkg
        TSTools -->|provides| TSCreateApp["create-mcp-use-app"]
        TSTools -->|provides| TSCLI["mcp-use CLI"]
        TSTools -->|provides| TSInspector["@mcp-use/inspector"]
    end
    
    subgraph "Runtime Requirements"
        Python["Python ≥ 3.11"]
        Node["Node.js ≥ 22.22.2"]
    end
    
    PyBase -.->|requires| Python
    TSCore -.->|requires| Node
    TSClientPkg -.->|requires| Node
    TSAgentPkg -.->|requires| Node
```

**Diagram: Package Installation Structure**

Sources: [libraries/python/pyproject.toml:1-60](), [docs/typescript/getting-started/installation.mdx:100-113](), [docs/typescript/getting-started/installation.mdx:174-186]()

## Python Installation

### Basic Installation

Install the core Python package using pip:

```bash
pip install mcp-use
```

This installs version **1.7.1** with core dependencies including:
- `mcp>=1.24.0`: Official MCP protocol support [libraries/python/pyproject.toml:23]().
- `langchain>=1.0.0`: Agent orchestration [libraries/python/pyproject.toml:24]().
- `pydantic>=2.11.0`: Data validation and schema generation [libraries/python/pyproject.toml:27]().
- `websockets>=15.0`: WebSocket transport [libraries/python/pyproject.toml:25]().
- `httpx>=0.27.1`: HTTP/SSE transport [libraries/python/pyproject.toml:26]().

Sources: [libraries/python/pyproject.toml:2-3](), [libraries/python/pyproject.toml:22-34]()

### Optional Dependencies

Install optional "extras" for specific provider support or features:

```bash
# LLM Providers
pip install mcp-use[anthropic]
pip install mcp-use[openai]

# Advanced Features
pip install mcp-use[search]  # Vector search via FastEmbed
pip install mcp-use[e2b]     # Sandboxed code execution
```

Sources: [libraries/python/pyproject.toml:49-60]()

### CLI Scaffolding (Python)

The Python SDK includes a CLI tool for scaffolding new projects:

```bash
# Run via the package script
create-mcp-use
```

This CLI was introduced in version 1.7.0 [docs/python/changelog/1_7_0.mdx:17-21]().

Sources: [libraries/python/pyproject.toml:103]()

## TypeScript Installation

### Recommended: Scaffolding

The fastest way to start a new MCP server project is using `create-mcp-use-app`:

```bash
npx create-mcp-use-app my-mcp-server
cd my-mcp-server
npm run dev
```

This command will:
- Create a new directory with your project name.
- Initialize a TypeScript project with `mcp-use` configured.
- Set up a basic MCP server template with example tools.
- Optionally install all dependencies.
- Optionally install skills for agent support.

The `create-mcp-use-app` CLI provides a rich UI for project setup [docs/typescript/getting-started/installation.mdx:13-44]().

Sources: [docs/typescript/getting-started/installation.mdx:13-44]()

### Manual Installation

To add `mcp-use` as a library to an existing TypeScript project:

```bash
npm install mcp-use
# Or
pnpm add mcp-use
# Or
bun add mcp-use
```

The `mcp-use` package provides the `MCPServer` class for building servers [docs/typescript/getting-started/installation.mdx:116]().

For MCP Agent and Client packages:

```bash
npm install @mcp-use/client @mcp-use/agent
# Or
pnpm add @mcp-use/client @mcp-use/agent
# Or
bun add @mcp-use/client @mcp-use/agent
```

Sources: [docs/typescript/getting-started/installation.mdx:100-113](), [docs/typescript/getting-started/installation.mdx:174-186]()

## Development Tools Installation

### MCP Inspector

The Inspector is a web-based tool for testing and debugging MCP servers. It can be accessed locally when running a `mcp-use` dev server or via the hosted version [docs/inspector/index.mdx:18-33]().

- **Local Development**: When running `npm run dev` in a scaffolded project, the Inspector is typically available at `http://localhost:3000/mcp/inspector` [docs/inspector/index.mdx:28-30]().
- **Production Builds**: For internal testing of production builds, the Inspector can be mounted using `mcp-use start --with-inspector` [docs/inspector/integration.mdx:38-41]().
- **Manual Integration**: For custom servers, `mountInspector()` from `@mcp-use/inspector` can be used to integrate the Inspector [docs/inspector/integration.mdx:49-54]().

Sources: [docs/inspector/index.mdx:18-33](), [docs/inspector/integration.mdx:38-41](), [docs/inspector/integration.mdx:49-54]()

### Build and Deployment CLI

The `mcp-use` CLI (provided by the `@mcp-use/cli` package) is the primary entry point for managing TypeScript MCP server lifecycles:

```bash
# Start a development server with hot module reloading
npm run dev # (internally runs mcp-use dev)

# Build the server for production
mcp-use build
```

The `mcp-use dev` command serves the MCP endpoint and opens the Inspector [docs/typescript/getting-started/quickstart.mdx:60-63]().

Sources: [docs/typescript/getting-started/quickstart.mdx:56-58](), [docs/typescript/getting-started/quickstart.mdx:60-63]()

## System Dependency Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Setup["'I want to build an MCP Server'"]
        Debug["'I need to debug my tools'"]
        Scaffold["'How do I start a project?'"]
        PythonAgent["'I want to build a Python agent'"]
    end

    subgraph "Code Entity Space"
        Setup -->|uses| TSServerPkg["mcp-use (TypeScript Server Package)"]
        Debug -->|invokes| InspectorUI["MCP Inspector (Web UI)"]
        Scaffold -->|runs| CreateAppCLI["create-mcp-use-app (CLI)"]
        PythonAgent -->|uses| PyMCPAgent["mcp-use (Python Package)"]
        
        TSServerPkg -->|provides| MCPServerClass["MCPServer (class)"]
        InspectorUI -->|served by| InspectorPkg["@mcp-use/inspector"]
        CreateAppCLI -->|generates| ProjectStructure["my-mcp-server/"]
        PyMCPAgent -->|provides| MCPAgentClass["MCPAgent (class)"]
    end
```

**Diagram: Setup Intent to Code Entity Mapping**

Sources: [docs/typescript/server/index.mdx:12-19](), [docs/inspector/index.mdx:18-33](), [docs/typescript/getting-started/quickstart.mdx:31-32](), [libraries/python/pyproject.toml:2-4]()

## Next Steps

- **Python Quick Start**: [Quick Start - Python](2.2)
- **TypeScript Quick Start**: [Quick Start - TypeScript](2.3)
- **CLI Reference**: [CLI Tools Overview](2.4)

---

# Page: Quick Start - Python

# Quick Start - Python

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/index.mdx](docs/home/index.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [docs/python/development/telemetry.mdx](docs/python/development/telemetry.mdx)
- [docs/python/getting-started/quickstart.mdx](docs/python/getting-started/quickstart.mdx)
- [docs/python/getting-started/welcome.mdx](docs/python/getting-started/welcome.mdx)
- [docs/snippets/simple-split-card.jsx](docs/snippets/simple-split-card.jsx)
- [docs/typescript/getting-started/welcome.mdx](docs/typescript/getting-started/welcome.mdx)
- [docs/typescript/server/authentication/providers/clerk.mdx](docs/typescript/server/authentication/providers/clerk.mdx)
- [docs/typescript/server/prompts.mdx](docs/typescript/server/prompts.mdx)
- [docs/typescript/server/resources.mdx](docs/typescript/server/resources.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)

</details>



This guide provides the fastest path to get started with the Python implementation of `mcp-use`. In just a few minutes, you'll have a working MCP agent that can use tools from any MCP server.

This quick start assumes you have already installed the library. If not, see [Installation](#2.1). For TypeScript quick start, see [Quick Start - TypeScript](#2.3). For complete API documentation, see [Python API Reference](#10.1).

## Prerequisites

Before starting, ensure you have:

- **Python 3.11 or higher** installed [libraries/python/README.md:122-125]()
- **API keys** for your chosen LLM provider (OpenAI, Anthropic, etc.) [libraries/python/examples/browser_use.py:21]()
- **Node.js** (required for running `npx` based MCP servers) [libraries/python/examples/browser_use.py:24]()

You'll also need to install a LangChain provider package. The Python implementation works with any LangChain-supported LLM that has tool calling capabilities:

```bash
# For OpenAI models
pip install mcp-use langchain-openai

# For Anthropic models  
pip install mcp-use langchain-anthropic
```

Sources: [libraries/python/README.md:122-141](), [docs/python/getting-started/quickstart.mdx:34-44]()

## Core Components

**Python SDK Component Architecture**

```mermaid
graph TB
    UserScript["User Script<br/>(e.g., browser_use.py)"]
    
    subgraph "Agent Layer"
        MCPAgent["MCPAgent<br/>(mcp_use.agents.mcpagent.MCPAgent)"]
        Observability["observability<br/>(mcp_use.agents.observability)"]
    end
    
    subgraph "Client Layer"
        MCPClient["MCPClient<br/>(mcp_use.client.MCPClient)"]
        MCPSession["MCPSession<br/>(mcp_use.session.MCPSession)"]
    end
    
    subgraph "Transport Layer"
        StdioConnector["StdioConnector<br/>(mcp_use.connectors.StdioConnector)"]
        HttpConnector["HttpConnector<br/>(mcp_use.connectors.HttpConnector)"]
        WebSocketConnector["WebSocketConnector<br/>(mcp_use.connectors.WebSocketConnector)"]
    end
    
    subgraph "External Dependencies"
        LLM["LangChain Chat Model<br/>(ChatOpenAI, ChatAnthropic)"]
        MCPServerProcess["MCP Server Process<br/>(npx, python, uvx)"]
    end
    
    UserScript --> MCPAgent
    UserScript --> MCPClient
    UserScript --> LLM
    
    MCPAgent --> MCPClient
    MCPAgent --> Observability
    MCPAgent --> LLM
    
    MCPClient --> MCPSession
    MCPSession --> StdioConnector
    MCPSession --> HttpConnector
    MCPSession --> WebSocketConnector
    
    StdioConnector --> MCPServerProcess
```

**Core Component Classes:**

| Class | File Path | Purpose |
|-------|-----------|---------|
| `MCPClient` | [libraries/python/mcp_use/client.py]() | Manages connections and lifecycle of MCP server sessions. |
| `MCPAgent` | [libraries/python/mcp_use/agents/mcpagent.py]() | High-level agent that uses an LLM and an `MCPClient` to execute tasks. |
| `MCPSession` | [libraries/python/mcp_use/session.py]() | Represents an active communication channel with a specific MCP server. |
| `MCPServer` | [libraries/python/mcp_use/server.py]() | Framework for building and running your own MCP servers in Python. |
| `StdioConnector` | [libraries/python/mcp_use/connectors.py]() | Transport implementation for local processes using standard I/O. |

Sources: [libraries/python/mcp_use/__init__.py:12-22](), [docs/python/getting-started/quickstart.mdx:13-19]()

## Your First MCP Agent

The basic pattern involves four steps: configure servers, create client and LLM instances, initialize the agent, and execute queries. A complete working example is available at [libraries/python/examples/browser_use.py:1-48]().

**Key code pattern:**

```python
import asyncio
from langchain_openai import ChatOpenAI
from mcp_use import MCPAgent, MCPClient

async def main():
    # 1. Configure MCP server (e.g., Playwright for browser tools)
    config = {
        "mcpServers": {
            "playwright": {
                "command": "npx",
                "args": ["@playwright/mcp@latest"]
            }
        }
    }

    # 2. Create client and LLM  
    client = MCPClient(config=config)
    llm = ChatOpenAI(model="gpt-4o")

    # 3. Create agent
    agent = MCPAgent(llm=llm, client=client, max_steps=30)

    # 4. Run a query
    result = await agent.run("Go to github.com and search for mcp-use")
    print(result)
    
    # 5. Cleanup
    await client.close_all_sessions()

if __name__ == "__main__":
    asyncio.run(main())
```

The `MCPAgent` class [libraries/python/mcp_use/agents/mcpagent.py]() coordinates the reasoning loop. It uses the `MCPClient` [libraries/python/mcp_use/client.py]() to fetch tools from the configured servers and execute them when the LLM requests it.

**Execution Flow: MCPAgent.run()**

```mermaid
sequenceDiagram
    participant App as "Python Script"
    participant Agent as "MCPAgent"
    participant Client as "MCPClient"
    participant Session as "MCPSession"
    participant LLM as "LangChain LLM"
    participant Server as "MCP Server (npx)"
    
    App->>Agent: "agent.run(query)"
    Agent->>Client: "create_all_sessions()"
    Client->>Server: "Start Process (Stdio)"
    Agent->>Session: "list_tools()"
    Session-->>Agent: "List of tool schemas"
    
    loop Reasoning Loop
        Agent->>LLM: "Prompt + Tools"
        LLM-->>Agent: "Tool Call Request"
        Agent->>Session: "call_tool(name, args)"
        Session->>Server: "JSON-RPC request"
        Server-->>Session: "JSON-RPC response"
        Session-->>Agent: "Tool Result"
    end
    
    Agent-->>App: "Final Answer"
```

Sources: [libraries/python/examples/browser_use.py:18-43](), [docs/python/getting-started/quickstart.mdx:52-89]()

## Configuration Patterns

The `MCPClient` class supports multiple initialization methods to handle different configuration sources.

| Method | Usage | Source |
|--------|-------|--------|
| `MCPClient(config=dict)` | Direct dictionary configuration | [libraries/python/examples/browser_use.py:27]() |
| `MCPClient.from_config_file(path)` | Load from a JSON configuration file | [libraries/python/examples/airbnb_use.py:25]() |
| `MCPClient.from_dict(config)` | Factory method for dictionary config | [libraries/python/examples/filesystem_use.py:38]() |

### Configuration Schema

Each server entry in `mcpServers` can specify the following fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `command` | string | Executable to run for stdio transport | `"npx"`, `"python"`, `"uvx"` |
| `args` | list | Command line arguments | `["-y", "@modelcontextprotocol/server-filesystem"]` |
| `env` | dict | Environment variables for the server process | `{"DISPLAY": ":1"}` |
| `url` | string | Endpoint for HTTP/SSE or WebSocket transport | `"http://localhost:8000/sse"` |

Sources: [libraries/python/examples/multi_server_example.py:24-44](), [docs/python/getting-started/quickstart.mdx:128-135]()

## Creating a Simple MCP Server

Beyond agents, `mcp-use` allows you to create your own tools using the `MCPServer` class.

```python
from mcp_use import MCPServer

server = MCPServer(name="Weather Server", version="1.0.0")

@server.tool(name="get_weather", description="Get weather for a city")
async def get_weather(city: str) -> str:
    return f"Temperature in {city}: 72°F, Sunny"

if __name__ == "__main__":
    # Runs the server with a built-in inspector at http://localhost:8000/inspector
    server.run(transport="streamable-http", port=8000)
```

The `MCPServer` implementation [libraries/python/mcp_use/server.py]() supports decorators for easy tool definition and includes a built-in web inspector for debugging via the `streamable-http` transport [docs/home/index.mdx:151-152]().

Sources: [docs/home/index.mdx:133-153](), [docs/python/getting-started/quickstart.mdx:193-210]()

## Advanced Usage Examples

### Multi-Server Orchestration
You can connect an agent to multiple servers simultaneously. The agent will have access to the union of all tools provided by these servers.

```python
config = {
    "mcpServers": {
        "playwright": {"command": "npx", "args": ["@playwright/mcp@latest"]},
        "filesystem": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]}
    }
}
client = MCPClient.from_dict(config)
agent = MCPAgent(llm=llm, client=client)
```
Sources: [libraries/python/examples/multi_server_example.py:24-53]()

### Conversation Memory
`MCPAgent` can maintain conversation history to provide context across multiple queries.

```python
agent = MCPAgent(
    llm=llm,
    client=client,
    memory_enabled=True  # Enable built-in conversation memory
)

# Subsequent calls to agent.run() will include previous history
await agent.run("What is the weather in London?")
await agent.run("And what about Paris?")
```
Sources: [libraries/python/examples/chat_example.py:30-37](), [libraries/python/examples/chat_example.py:66-67]()

### Logging and Debugging
To see the internal JSON-RPC traffic and agent reasoning, you can enable debug mode.

```python
from mcp_use import set_debug

# Set debug level (0=off, 1=info, 2=debug)
set_debug(2)
```
The logging system [libraries/python/mcp_use/logging.py]() configures both the library loggers and the underlying LangChain debug flags [libraries/python/mcp_use/logging.py:123-131]().

Sources: [libraries/python/mcp_use/__init__.py:46-52](), [libraries/python/mcp_use/logging.py:113-147]()

### Telemetry
The `mcp-use` Python library includes an opt-out telemetry system to help understand usage patterns and prioritize development. All collected data is anonymized.

To disable telemetry, set the environment variable `MCP_USE_ANONYMIZED_TELEMETRY` to `false`:

```bash
export MCP_USE_ANONYMIZED_TELEMETRY=false
```

Alternatively, you can set it within your Python code:

```python
import os
os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] = "false"
```

When telemetry is enabled, it collects:
- Query and response content
- Model provider and name
- Connected MCP servers (types and count)
- Tools used
- Performance metrics (execution time, steps)
- Configuration settings (memory enabled, max steps)
- Package version and error types

It explicitly **does not** collect personal information, server URLs, file paths, API keys, credentials, or IP addresses.

Sources: [docs/python/development/telemetry.mdx:8-14](), [docs/python/development/telemetry.mdx:20-31](), [docs/python/development/telemetry.mdx:46-48](), [docs/python/development/telemetry.mdx:51-54]()

---

# Page: Quick Start - TypeScript

# Quick Start - TypeScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fonts.css](docs/fonts.css)
- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [docs/v2/typescript/client/environments.mdx](docs/v2/typescript/client/environments.mdx)
- [docs/v2/typescript/client/index.mdx](docs/v2/typescript/client/index.mdx)
- [docs/v2/typescript/client/migration.mdx](docs/v2/typescript/client/migration.mdx)
- [docs/v2/typescript/getting-started/quickstart.mdx](docs/v2/typescript/getting-started/quickstart.mdx)
- [docs/v2/typescript/getting-started/templates.mdx](docs/v2/typescript/getting-started/templates.mdx)
- [docs/v2/typescript/getting-started/welcome.mdx](docs/v2/typescript/getting-started/welcome.mdx)
- [docs/v2/typescript/mcp-apps/content-security-policy.mdx](docs/v2/typescript/mcp-apps/content-security-policy.mdx)
- [docs/v2/typescript/server/deployment/mcp-use.mdx](docs/v2/typescript/server/deployment/mcp-use.mdx)
- [docs/v2/typescript/server/deployment/self-hosted.mdx](docs/v2/typescript/server/deployment/self-hosted.mdx)
- [docs/v2/typescript/server/examples.mdx](docs/v2/typescript/server/examples.mdx)
- [docs/v2/typescript/server/index.mdx](docs/v2/typescript/server/index.mdx)

</details>



## Purpose and Scope

This guide walks through the creation of a full-stack TypeScript Model Context Protocol (MCP) environment. The `mcp-use` framework provides a dual-purpose SDK: building **MCP Servers** with optional React-based interactive **Views** (MCP Apps), and building **MCP Clients** or **Agents** to consume these capabilities [docs/v2/typescript/getting-started/welcome.mdx:10-19]().

For detailed information on specific components, see:
- CLI tool usage: [2.4]()
- MCP Agent features: [4.1]()
- Server creation details: [4.3]()
- Project scaffolding options: [5.3]()

---

## Prerequisites

| Requirement | Minimum Version | Notes |
| :--- | :--- | :--- |
| **Node.js** | 22.22.2+ | Required for TypeScript and standard Web APIs [docs/typescript/getting-started/installation.mdx:8-9]() |
| **Package Manager** | npm, pnpm, or Bun | Examples use npm [docs/typescript/getting-started/quickstart.mdx:25]() |
| **TypeScript** | Basic Knowledge | Understanding of async/await and Zod schemas [docs/typescript/server/index.mdx:31-37]() |

Sources: [docs/typescript/getting-started/installation.mdx:7-11](), [docs/typescript/getting-started/quickstart.mdx:22-25]()

---

## Creating Your First MCP Server

### Step 1: Scaffold a New Project

The fastest way to start is using `create-mcp-use-app`. The `mcp-apps` template is recommended as it includes the full pipeline for both tools and interactive React Views [docs/typescript/getting-started/quickstart.mdx:37-43]() or [docs/v2/typescript/getting-started/quickstart.mdx:15-20]().

```bash
npx create-mcp-use-app@latest my-mcp-app --template mcp-apps
cd my-mcp-app
npm install
```

**Project Structure Created:**
```text
my-mcp-app/
├── views/                      # React MCP App views
│   └── greeting-card/          # Folder name must match view.name in tool
│       └── view.tsx            # The React component
├── public/                     # Static assets (icons, images)
├── index.ts                    # Server entry: tools, resources, prompts
├── mcp-env.d.ts                # Auto-generated type bridge for views
├── package.json
└── tsconfig.json
```
Sources: [docs/typescript/getting-started/quickstart.mdx:77-89](), [docs/typescript/mcp-apps/quickstart.mdx:37-53]()

### Step 2: Define Your MCP Server

Edit `index.ts` to define tools using the `MCPServer` class. Tools use **Standard Schema** (typically Zod) for validated inputs and outputs [docs/typescript/server/index.mdx:14-19]().

```typescript
import { MCPServer } from "mcp-use";
import { z } from "zod";

const server = new MCPServer({
  name: "weather-app",
  version: "1.0.0",
});

export const getWeather = server.tool(
  {
    name: "get-weather",
    description: "Get the current weather for a city",
    inputSchema: z.object({ city: z.string() }),
    outputSchema: z.object({ 
      city: z.string(), 
      temperature: z.number(),
      conditions: z.string()
    }),
    view: { name: "weather-card" }, // Binds to views/weather-card/view.tsx
  },
  async ({ city }) => {
    const weather = { city, temperature: 22, conditions: "Sunny" };
    return {
      content: [{ type: "text", text: `Weather in ${city}: Sunny, 22°C` }],
      structuredContent: weather, // Passed to the React View
    };
  }
);

export default server; // Required for CLI to build/deploy
```
Sources: [docs/typescript/server/index.mdx:12-21](), [docs/typescript/server/index.mdx:30-48](), [docs/typescript/getting-started/installation.mdx:116-156]()

### Step 3: Add an Interactive View

Create `views/weather-card/view.tsx`. Use `useToolContext` to access the tool's result and `useCallTool` for interactivity [docs/typescript/getting-started/quickstart.mdx:132-157]().

```tsx
import { useToolContext, useCallTool } from "mcp-use/react";

export default function WeatherCard() {
  const { status, toolOutput, toolInput } = useToolContext<"get-weather">();
  const refresh = useCallTool("get-weather");

  if (status === "pending") {
    return <p>Checking the weather in {toolInput?.city ?? "your city"}…</p>;
  }
  if (status === "error") return <p>Could not load the weather.</p>;

  const weather = refresh.data?.structuredContent ?? toolOutput;

  return (
    <main style={{ padding: 24 }}>
      <h2>{weather.city}</h2>
      <p>{weather.temperature}°C · {weather.conditions}</p>
      <button
        disabled={refresh.isPending}
        onClick={() => void refresh.callTool({ city: weather.city })}
      >
        {refresh.isPending ? "Refreshing…" : "Refresh"}
      </button>
    </main>
  );
}
```
Sources: [docs/typescript/getting-started/quickstart.mdx:132-157]()

**Server Architecture Diagram:**

```mermaid
graph TD
    subgraph "ApplicationEntry"
        index_ts["index.ts"]
    end
    
    subgraph "mcp-useCore"
        MCPServerClass["MCPServer Class"]
        ToolDef["server.tool()"]
        ResDef["server.resource()"]
    end
    
    subgraph "RuntimeUI"
        Vite["Vite HMR (Dev Mode)"]
        Views["React Views (/views)"]
        StandardSchema["Standard Schema (Zod)"]
    end
    
    subgraph "Endpoints"
        MCPEndpoint["/mcp"]
        InspectorEndpoint["/mcp/inspector"]
    end
    
    index_ts --> MCPServerClass
    MCPServerClass --> ToolDef
    MCPServerClass --> ResDef
    ToolDef --> StandardSchema
    ToolDef -.->|view.name| Views
    Vite --> Views
    MCPServerClass --> MCPEndpoint
    MCPServerClass --> InspectorEndpoint
```
Sources: [docs/typescript/server/index.mdx:24-75](), [docs/typescript/getting-started/quickstart.mdx:60-64]()

---

## Creating an MCP Client

The TypeScript SDK provides packages for building agents and clients to consume MCP servers [docs/typescript/getting-started/installation.mdx:169-171]().

### Step 1: Install Client Packages
```bash
npm install @mcp-use/client @mcp-use/agent
```
Sources: [docs/typescript/getting-started/installation.mdx:173-186]()

### Step 2: Implementation (Node.js)
While specific Node.js client code is not provided in the snippets, the framework supports connecting to local and remote servers. You can test a running server from the terminal with the `mcp-use client` CLI [docs/typescript/getting-started/quickstart.mdx:68-75]().

```bash
npx mcp-use client connect local http://localhost:3000/mcp
npx mcp-use client local tools list
```
Sources: [docs/typescript/getting-started/quickstart.mdx:68-75]()

**Client Data Flow:**

```mermaid
graph LR
    subgraph "Consumer"
        App["TypeScript App / Agent"]
    end
    
    subgraph "mcp-useClient"
        Client["MCPClient"]
        ConnMgr["Connection Manager"]
    end
    
    subgraph "Transports"
        SSE["HTTP/SSE Transport"]
        Stdio["Stdio Transport"]
    end
    
    subgraph "Servers"
        RemoteSrv["Remote MCP Server"]
        LocalSrv["Local Stdio Process"]
    end
    
    App --> Client
    Client --> ConnMgr
    ConnMgr --> SSE
    ConnMgr --> Stdio
    SSE --> RemoteSrv
    Stdio --> LocalSrv
```
Sources: [docs/typescript/getting-started/installation.mdx:191-201](), [docs/typescript/getting-started/quickstart.mdx:71-75]()

---

## Component Interaction Map

This bridges natural language concepts to the specific code entities used in the framework.

```mermaid
graph TD
    subgraph "NaturalLanguage"
        Define["'Define a capability'"]
        Render["'Show interactive UI'"]
        Consume["'Use tools in an Agent'"]
    end
    
    subgraph "CodeEntitiesServer"
        MCPServer["MCPServer class"]
        ToolFn["server.tool()"]
        ResourceFn["server.resource()"]
        ViewDir["/views folder"]
    end
    
    subgraph "CodeEntitiesClientUI"
        Agent["MCPAgent class"]
        ContextHook["useToolContext()"]
        CallHook["useCallTool()"]
    end
    
    Define --> ToolFn
    Define --> ResourceFn
    Render --> ViewDir
    Render --> ContextHook
    Consume --> Agent
    ToolFn --> MCPServer
    ContextHook -.->|typed_by| ToolFn
```
Sources: [docs/typescript/server/index.mdx:9-22](), [docs/typescript/getting-started/quickstart.mdx:98-120](), [docs/typescript/getting-started/quickstart.mdx:132-157]()

---

## Testing and Deployment

### Development Mode
Run `npm run dev` to start the server with hot-reloading. The **MCP Inspector** will be available at `http://localhost:3000/mcp/inspector`, allowing you to execute tools and preview Views instantly [docs/typescript/server/index.mdx:71-75](), [docs/inspector/index.mdx:18-29]().

The Inspector is a powerful tool for debugging:
- **Connect to a server**: Add a server by choosing a transport (Direct or Via Proxy) and entering the MCP endpoint URL [docs/inspector/index.mdx:34-41]().
- **Run a tool**: Select a tool, fill the generated form, and execute it. The Inspector displays the result, structured content, errors, and any returned widget [docs/inspector/index.mdx:57-68]().
- **Inspect resources and prompts**: View server-provided content by URI and test reusable prompt templates [docs/inspector/index.mdx:76-77]().
- **Debug widgets**: When a tool returns an MCP App widget, the Inspector renders it and provides debug controls to check props, output, metadata, state, layout, display modes, and Content Security Policy (CSP) [docs/inspector/index.mdx:114-125]().

Sources: [docs/typescript/getting-started/quickstart.mdx:53-65](), [docs/inspector/index.mdx:18-125]()

### Deployment to Manufact Cloud
Deploy your server with a single command to get a public MCP URL:
```bash
npm run deploy
```
This command runs `mcp-use deploy`, which builds your server and deploys it to [Manufact Cloud](https://manufact.com) with a public MCP URL, logs, and metrics [docs/typescript/getting-started/quickstart.mdx:172-177](). The first deployment will guide you through logging in and connecting your project [docs/v2/typescript/server/deployment/mcp-use.mdx:63-70]().

Sources: [docs/typescript/getting-started/quickstart.mdx:168-177](), [docs/v2/typescript/server/deployment/mcp-use.mdx:63-70]()

---

# Page: CLI Tools Overview

# CLI Tools Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2/typescript/api-reference/cli-reference.mdx](docs/v2/typescript/api-reference/cli-reference.mdx)
- [libraries/typescript/packages/cli/src/index.ts](libraries/typescript/packages/cli/src/index.ts)
- [libraries/typescript/packages/tunnel/README.md](libraries/typescript/packages/tunnel/README.md)
- [libraries/typescript/packages/tunnel/src/cli.ts](libraries/typescript/packages/tunnel/src/cli.ts)
- [libraries/typescript/packages/tunnel/tests/bin.test.ts](libraries/typescript/packages/tunnel/tests/bin.test.ts)

</details>



The MCP-Use ecosystem provides a suite of command-line tools spanning both Python and TypeScript implementations. These tools cover the complete development lifecycle: project scaffolding, development workflows, production builds, and debugging.

```mermaid
graph TB
    subgraph "Python CLI Tools"
        PythonCLI["mcp-use (Python)"]
        PythonCLI --> PyCreate["create: Project scaffolding"]
        PythonCLI --> PyDeploy["deploy: Cloud deployment"]
    end

    subgraph "TypeScript CLI Tools"
        TSCLI["mcp-use (TypeScript)"]
        TSCLI --> TSDev["dev: Hot reload development"]
        TSCLI --> TSBuild["build: Production bundling"]
        TSCLI --> TSStart["start: Production server"]

        InspectorCLI["mcp-inspect"]
        InspectorCLI --> InspectStandalone["Standalone server debugging"]

        CreateApp["create-mcp-use-app"]
        CreateApp --> Scaffold["Interactive project scaffolding"]
    end

    PyCreate -.->|Python agents| AgentDev["Agent Development"]
    Scaffold -.->|TypeScript servers| ServerDev["Server Development"]
    TSDev -.->|Development| ServerDev
    TSBuild -.->|Production| Deployment["Production Deployment"]
    InspectStandalone -.->|Debug| ServerDev
```

**Sources:** [libraries/typescript/packages/server/package.json:101-103](), [libraries/typescript/packages/cli/package.json:22-24](), [libraries/typescript/packages/inspector/package.json:38-40](), [libraries/typescript/packages/create-mcp-use-app/package.json:28-30]()

---

## TypeScript Build CLI: mcp-use

The TypeScript `@mcp-use/cli` package provides the primary interface for building and running MCP servers. It handles complex tasks like bundling React-based UI widgets, managing production server lifecycles, and experimental support for AI "Skills". The `mcp-use` executable is installed when installing the `mcp-use` package [docs/v2/typescript/api-reference/cli-reference.mdx:40]().

### Implementation and Data Flow

The CLI is an ESM-only binary [libraries/typescript/packages/cli/package.json:3-23](). It orchestrates several specialized tools:
- **Bundling**: Uses `tsup` for production builds [libraries/typescript/packages/cli/package.json:81]().
- **Development**: Uses `vite` (v8.0.16) for hot-reloading widget development and `@tailwindcss/vite` for styling [libraries/typescript/packages/cli/package.json:53-56]().
- **Skills Discovery**: Experimental support for automatic discovery of AI coding agent skills in the `skills/` directory [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().
- **Tunnelling**: Bundles a WebSocket tunnel client to expose local servers via public URLs [libraries/typescript/packages/cli/CHANGELOG.md:105-108]().

The main entry point for the CLI is `main` function in `libraries/typescript/packages/cli/src/bin/main.js` [libraries/typescript/packages/cli/src/index.ts:6]().

```mermaid
graph TD
    bin["mcp-use (executable)"] --> main_func["main() in @mcp-use/cli"]
    main_func --> dev_cmd["dev command"]
    main_func --> build_cmd["build command"]
    main_func --> typecheck_cmd["typecheck command"]
    main_func --> start_cmd["start command"]
    main_func --> deploy_cmd["deploy command"]
    main_func --> client_cmd["client command"]

    dev_cmd --> vite["Vite: Hot Module Replacement"]
    dev_cmd --> skills_loader["internal/skills-loader: Skills discovery"]
    dev_cmd --> tunnel_feature["--tunnel: Public URL exposure"]

    build_cmd --> tsup["tsup: Production bundling"]

    typecheck_cmd --> tsc["TypeScript compiler: --noEmit"]
    typecheck_cmd --> mcp_env_d_ts["mcp-env.d.ts: Declaration refresh"]

    start_cmd --> tunnel_pkg["@mcp-use/tunnel: WebSocket Tunneling"]
    start_cmd --> server_pkg["mcp-use: Production server"]
```

**Sources:** [libraries/typescript/packages/cli/package.json:23-33](), [libraries/typescript/packages/cli/CHANGELOG.md:98-108](), [libraries/typescript/packages/server/package.json:120-121](), [libraries/typescript/packages/cli/src/index.ts:6](), [docs/v2/typescript/api-reference/cli-reference.mdx:113-132]()

### Key Commands

| Command | Functionality |
| :--- | :--- |
| `dev` | Starts a development server with TypeScript watching, view builds, automatic reloads, and the Inspector. Supports `--tunnel` to create a public tunnel for the local server [docs/v2/typescript/api-reference/cli-reference.mdx:65-99](). |
| `typecheck` | Refreshes the managed `mcp-env.d.ts` declaration for the discovered server entry, then runs the project's installed TypeScript compiler with `--noEmit` [docs/v2/typescript/api-reference/cli-reference.mdx:113-132](). |
| `build` | Builds the exported MCP server and its views into `.mcp-use/build/` [docs/v2/typescript/api-reference/cli-reference.mdx:134-150](). |
| `start` | Runs the production server. Supports `--tunnel` for public WebSocket forwarding [libraries/typescript/packages/cli/CHANGELOG.md:105-108](). |
| `deploy` | Manages Manufact Cloud resources [docs/v2/typescript/api-reference/cli-reference.mdx:22-23](). |
| `client` | Saves MCP servers, calls tools, reads resources, gets prompts, and handles OAuth [docs/v2/typescript/api-reference/cli-reference.mdx:25-26](). |

**Sources:** [libraries/typescript/packages/cli/package.json:47](), [libraries/typescript/packages/cli/CHANGELOG.md:105-147](), [docs/v2/typescript/api-reference/cli-reference.mdx:65-150](), [docs/v2/typescript/api-reference/cli-reference.mdx:22-26]()

---

## MCP Inspector: mcp-inspect

The `@mcp-use/inspector` package provides a web-based interface for debugging MCP servers. It can be run as a standalone CLI or used as a library component.

### Technical Implementation

The `mcp-inspect` command [libraries/typescript/packages/inspector/package.json:39]() launches a debugging environment built with React and Vite [libraries/typescript/packages/inspector/package.json:189](). It is designed to work with both "legacy" (v1) and "modern" (v2) MCP protocol versions [libraries/typescript/packages/inspector/CHANGELOG.md:88-89]().

```mermaid
graph LR
    cli["mcp-inspect CLI"] --> inspector_server["src/server/server.ts"]
    inspector_server --> ui["React Inspector UI"]

    subgraph "Core Components"
        ui --> client_pkg["@mcp-use/client"]
        ui --> agent_pkg["@mcp-use/agent"]
    end

    subgraph "Protocol Support"
        client_pkg --> v1["v1 Handshake"]
        client_pkg --> v2["v2 Auto-negotiation"]
    end
```

**Sources:** [libraries/typescript/packages/inspector/package.json:39-48](), [libraries/typescript/packages/inspector/package.json:89-90](), [libraries/typescript/packages/inspector/CHANGELOG.md:88-89]()

### Core Features
- **Protocol Version Selection**: Surfaces protocol version selection in the connection form [libraries/typescript/packages/inspector/CHANGELOG.md:48-49]().
- **Mixed-Auth Support**: Detects and handles MCP servers requiring optional authentication (OAuth) [libraries/typescript/packages/inspector/CHANGELOG.md:134-135]().
- **Token Usage Tracking**: Tracks Anthropic and OpenAI token usage, including cached tokens [libraries/typescript/packages/inspector/CHANGELOG.md:19-20]().

**Sources:** [libraries/typescript/packages/inspector/CHANGELOG.md:19-20](), [libraries/typescript/packages/inspector/CHANGELOG.md:48-49](), [libraries/typescript/packages/inspector/CHANGELOG.md:134-135]()

---

## Scaffolding: create-mcp-use-app

The `create-mcp-use-app` tool is the entry point for new TypeScript MCP projects. It provides a CLI for generating new servers from templates.

### Technical Implementation

The tool is an ESM-only binary [libraries/typescript/packages/create-mcp-use-app/package.json:4-29](). It uses `@clack/prompts` for an interactive user experience [libraries/typescript/packages/create-mcp-use-app/package.json:50]().

- **Template System**: Scaffolds projects from predefined templates, sanitizing project names to ensure they are valid npm package names [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:19-22]().
- **Canary Support**: Can install canary versions of the SDK and skills during scaffolding [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:7-8]().
- **Build Output**: Modern templates target `.mcp-use/build` instead of the legacy `dist/` directory [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:62-65]().

```mermaid
graph TD
    CMA["create-mcp-use-app"] --> clack["@clack/prompts: User Interaction"]
    clack --> templates["copy-templates script"]
    templates --> generated["New MCP Server Project"]
    
    generated --> config["package.json customization"]
    config --> deps["mcp-use & @mcp-use/client"]
```

**Sources:** [libraries/typescript/packages/create-mcp-use-app/package.json:29-50](), [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:7-65]()

---

## Tunneling CLI: mcp-tunnel

The `@mcp-use/tunnel` package provides a standalone CLI for exposing local HTTP, WebSocket, or MCP servers through a managed WebSocket relay. This functionality is also integrated into `mcp-use dev --tunnel` and `mcp-use start --tunnel` [libraries/typescript/packages/tunnel/README.md:10-12]().

### Implementation and Data Flow

The `mcp-tunnel` CLI uses the `createTunnelManager` function [libraries/typescript/packages/tunnel/src/cli.ts:62]() to manage the tunnel lifecycle. It parses command-line arguments using `parseArgs` [libraries/typescript/packages/tunnel/src/cli.ts:21]() and handles graceful shutdown with `SIGINT` and `SIGTERM` signals [libraries/typescript/packages/tunnel/src/cli.ts:73-82]().

The `runTunnelCli` function [libraries/typescript/packages/tunnel/src/cli.ts:54]() is the main entry point for the standalone tunnel command. It creates a tunnel manager, starts the tunnel, and logs the public URL [libraries/typescript/packages/tunnel/src/cli.ts:62-71](). Tunnel reservations are authenticated, persisted in `.mcp-use/state/tunnel.json`, and released during graceful shutdown [libraries/typescript/packages/tunnel/README.md:22-24]().

```mermaid
graph TD
    mcp_tunnel_cli["mcp-tunnel CLI"] --> parseArgs_func["parseArgs(args)"]
    parseArgs_func --> cli_options["CliOptions"]
    cli_options --> runTunnelCli_func["runTunnelCli(args)"]

    runTunnelCli_func --> createTunnelManager_func["createTunnelManager(statePath, options)"]
    createTunnelManager_func --> tunnel_manager["TunnelManager instance"]
    tunnel_manager --> start_method["start(port)"]
    start_method --> public_url["Public Tunnel URL"]
    start_method --> console_log["console.log(url)"]

    runTunnelCli_func --> signal_handlers["SIGINT/SIGTERM handlers"]
    signal_handlers --> stop_method["stop()"]
    stop_method --> resolveShutdown["Promise resolution"]

    subgraph "TunnelManager Options"
        options_relayUrl["relayUrl (from --relay or MCP_USE_WS_RELAY)"]
        options_subdomain["subdomain (from --subdomain)"]
        options_localHostHeader["localHostHeader: 'localhost'"]
    end

    parseArgs_func --> options_relayUrl
    parseArgs_func --> options_subdomain
    createTunnelManager_func --> options_localHostHeader
```

**Sources:** [libraries/typescript/packages/tunnel/src/cli.ts:21](), [libraries/typescript/packages/tunnel/src/cli.ts:54](), [libraries/typescript/packages/tunnel/src/cli.ts:62](), [libraries/typescript/packages/tunnel/src/cli.ts:73-82](), [libraries/typescript/packages/tunnel/README.md:10-12](), [libraries/typescript/packages/tunnel/README.md:22-24](), [libraries/typescript/packages/tunnel/tests/bin.test.ts:55-74]()

### Options

The `mcp-tunnel` command accepts the following options:

| Option | Description |
| :--- | :--- |
| `<LOCAL_PORT>` | The local port to expose. |
| `--relay <RELAY_URL>` | Overrides the WebSocket relay API origin. Can also be set via `MCP_USE_WS_RELAY` environment variable [libraries/typescript/packages/tunnel/src/cli.ts:16-17](). |
| `--subdomain <SUBDOMAIN>` | Requests a specific subdomain for the public URL [libraries/typescript/packages/tunnel/src/cli.ts:33-36](). |

Requests forwarded to the local server receive `Host: localhost` to match `mcp-use start --tunnel`. The original public tunnel hostname is preserved in the `x-forwarded-host` header [libraries/typescript/packages/tunnel/README.md:19-20]().

**Sources:** [libraries/typescript/packages/tunnel/src/cli.ts:16-17](), [libraries/typescript/packages/tunnel/src/cli.ts:33-36](), [libraries/typescript/packages/tunnel/README.md:19-20]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/agent/streaming.mdx](docs/python/agent/streaming.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/examples/stream_example.py](libraries/python/examples/stream_example.py)
- [libraries/python/mcp_use/__init__.py](libraries/python/mcp_use/__init__.py)
- [libraries/python/mcp_use/agents/prompts/system_prompt_builder.py](libraries/python/mcp_use/agents/prompts/system_prompt_builder.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)
- [libraries/python/mcp_use/logging.py](libraries/python/mcp_use/logging.py)
- [libraries/python/mcp_use/telemetry/utils.py](libraries/python/mcp_use/telemetry/utils.py)
- [libraries/python/tests/integration/agent/test_agent_run.py](libraries/python/tests/integration/agent/test_agent_run.py)

</details>





The Python SDK provides a complete implementation of the Model Context Protocol for building AI agents, clients, and servers in Python 3.11+. This SDK enables Python applications to connect to MCP servers, execute tools, and build multi-step reasoning agents that leverage LLMs with tool access.

**Scope**: This page covers the Python SDK architecture, core components, and usage patterns. For detailed documentation on specific components, see the child pages:
- [MCPAgent (Python)](#3.1) — Detailed documentation of the Python `MCPAgent` class.
- [MCPClient (Python)](#3.2) — Documentation of the Python `MCPClient` class for managing connections.
- [Connectors and Sessions (Python)](#3.3) — Explain the connector architecture and transport protocols.
- [Server Manager (Python)](#3.4) — Document dynamic multi-server orchestration.
- [Python Server (MCPServer)](#3.5) — Document the Python `MCPServer` class for building servers.
- [Python Examples](#3.6) — Annotated examples demonstrating common patterns.

## Architecture Overview

The Python SDK is organized into three primary capabilities: Agents, Clients, and Servers.

```mermaid
graph TB
    subgraph "mcp_use Package"
        Agent["MCPAgent<br/>(mcp_use.agents.mcpagent)"]
        Client["MCPClient<br/>(mcp_use.client)"]
        Server["MCPServer<br/>(mcp_use.server)"]
        
        subgraph "mcp_use.client.*"
            Session["MCPSession<br/>(mcp_use.session)"]
            subgraph "Connectors"
                StdioConn["StdioConnector<br/>(mcp_use.connectors)"]
                HttpConn["HttpConnector<br/>(mcp_use.connectors)"]
                WSConn["WebSocketConnector<br/>(mcp_use.connectors)"]
            end
        end
        
        subgraph "mcp_use.agents.*"
            subgraph "Adapters"
                LCAdapter["LangChainAdapter"]
                OpenAIAdapter["OpenAIAdapter"]
                AnthropicAdapter["AnthropicAdapter"]
            end
            ServerMgr["ServerManager"]
        end
        
        subgraph "mcp_use.server.*"
            Router["MCPRouter"]
            Middleware["MiddlewareManager"]
        end
    end
    
    App["Application Code"] --> Agent
    App --> Client
    App --> Server
    
    Agent --> Client
    Agent --> LCAdapter
    Agent --> ServerMgr
    
    Client --> Session
    Session --> StdioConn
    Session --> HttpConn
    Session --> WSConn
    
    Server --> Router
    Server --> Middleware
```

Sources: [libraries/python/README.md:33-40](), [libraries/python/mcp_use/__init__.py:1-42]()

## Core Components

### MCPAgent
The `MCPAgent` class ([libraries/python/mcp_use/__init__.py:16]()) is the high-level interface for building AI agents. It leverages LangChain for orchestration and supports multi-step reasoning, streaming output, and structured data return via Pydantic.

**Key Features**:
- **Streaming**: `agent.stream(query)` yields incremental reasoning steps and tool actions [docs/python/agent/streaming.mdx:38-61]().
- **Pretty Display**: Rich terminal output with color-coded tool calls.
- **Observability**: Built-in support for Langfuse and Laminar [libraries/python/mcp_use/__init__.py:15-16]().

For details, see [MCPAgent (Python)](#3.1).

### MCPClient
The `MCPClient` ([libraries/python/mcp_use/__init__.py:17]()) manages connections to one or more MCP servers. It handles configuration parsing, session lifecycle, and transport routing.

**Key Responsibilities**:
- **Multi-Server Orchestration**: Connect to multiple servers simultaneously [libraries/python/examples/multi_server_example.py:18-62]().
- **Transport Support**: Supports `stdio`, `sse`, `streamable-http`, and `websocket` [libraries/python/README.md:53-54]().
- **Full Conformance**: Achieved 100% client conformance (20/20).

For details, see [MCPClient (Python)](#3.2).

### MCPServer
The `MCPServer` class ([libraries/python/mcp_use/__init__.py:21]()) allows developers to create their own MCP servers in Python. It provides a FastAPI-like experience with decorators for tools, resources, and prompts.

**Key Features**:
- **MCPRouter**: Modularize server logic into separate routers.
- **CLI Scaffolding**: Use `create-mcp-use` to quickly generate new projects.
- **Auto-Retry Port**: Automatically finds the next available port if the default is in use.

For details, see [Python Server (MCPServer)](#3.5).

### Connector Architecture
Connectors implement the `BaseConnector` interface ([libraries/python/mcp_use/__init__.py:20]()) to abstract the underlying transport protocol.

| Connector | Transport | Usage |
| :--- | :--- | :--- |
| `StdioConnector` | stdin/stdout | Local subprocess servers [libraries/python/mcp_use/__init__.py:20-20]() |
| `HttpConnector` | SSE / HTTP | Remote servers over HTTP [libraries/python/mcp_use/__init__.py:20-20]() |
| `WebSocketConnector` | WebSocket | Real-time bidirectional streams [libraries/python/mcp_use/__init__.py:20-20]() |

For details, see [Connectors and Sessions (Python)](#3.3).

## System Entity Mapping

The following diagram bridges natural language concepts to specific code entities within the Python SDK.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["The Agent"]
        B["The Client Connection Manager"]
        C["The Transport Protocol"]
        D["The Tool Server"]
    end

    subgraph "Code Entity Space"
        A1["MCPAgent<br/>(mcp_use.agents.mcpagent)"]
        B1["MCPClient<br/>(mcp_use.client)"]
        C1["BaseConnector<br/>(mcp_use.connectors.base)"]
        D1["MCPServer<br/>(mcp_use.server)"]
    end

    A -- "uses" --> A1
    B -- "manages" --> B1
    C -- "implemented by" --> C1
    D -- "built with" --> D1

    A1 -- "connects via" --> B1
    B1 -- "utilizes" --> C1
    C1 -- "communicates with" --> D1
```

Sources: [libraries/python/mcp_use/__init__.py:16-22](), [libraries/python/README.md:33-40]()

## Configuration and Setup

The SDK is installed via `pip` and requires Python 3.11+.

```bash
pip install mcp-use
```

### Dependency Groups
- `mcp-use[anthropic]`: Installs `langchain_anthropic`.
- `mcp-use[openai]`: Installs `langchain_openai`.
- `mcp-use[e2b]`: Installs `e2b-code-interpreter` for sandboxed execution.

### Logging and Debugging
The SDK includes a centralized `Logger` [libraries/python/mcp_use/logging.py:18-23](). Debugging can be enabled globally:

```python
from mcp_use import set_debug
set_debug(2) # 0=off, 1=info, 2=debug
```

Sources: [libraries/python/mcp_use/__init__.py:46-52](), [libraries/python/mcp_use/logging.py:113-146]()

## Advanced Capabilities

- **Server Manager**: Dynamically search and connect to servers based on tool requirements [libraries/python/examples/airbnb_use.py:33-33](). For details, see [Server Manager (Python)](#3.4).
- **Code Mode**: Execute LLM-generated code in isolated sandboxes using the `CodeExecutor`.
- **Middleware**: Intercept and modify MCP requests/responses, including handshake initialization (`on_initialize`) [libraries/python/examples/example_middleware.py:28-73]().
- **Protocol Handlers**: Specialized handlers for logging, completions, and subscriptions.

Sources: [libraries/python/examples/example_middleware.py:28-73](), [libraries/python/examples/airbnb_use.py:33-33]()

---

# Page: MCPAgent (Python)

# MCPAgent (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/logo/dark.svg](docs/logo/dark.svg)
- [docs/logo/light.svg](docs/logo/light.svg)
- [docs/python/agent/agent-configuration.mdx](docs/python/agent/agent-configuration.mdx)
- [docs/python/agent/building-custom-agents.mdx](docs/python/agent/building-custom-agents.mdx)
- [docs/python/agent/memory-management.mdx](docs/python/agent/memory-management.mdx)
- [docs/python/agent/structured-output.mdx](docs/python/agent/structured-output.mdx)
- [docs/python/api-reference/mcp_use_agents_mcpagent.mdx](docs/python/api-reference/mcp_use_agents_mcpagent.mdx)
- [docs/python/api-reference/mcp_use_agents_middleware_tool_error_middleware.mdx](docs/python/api-reference/mcp_use_agents_middleware_tool_error_middleware.mdx)
- [docs/python/client/client-configuration.mdx](docs/python/client/client-configuration.mdx)
- [docs/python/client/connection-types.mdx](docs/python/client/connection-types.mdx)
- [docs/python/client/direct-tool-calls.mdx](docs/python/client/direct-tool-calls.mdx)
- [docs/python/client/elicitation.mdx](docs/python/client/elicitation.mdx)
- [docs/python/client/prompts.mdx](docs/python/client/prompts.mdx)
- [docs/python/development/development.mdx](docs/python/development/development.mdx)
- [libraries/python/.pre-commit-config.yaml](libraries/python/.pre-commit-config.yaml)
- [libraries/python/examples/multimodal_input_example.py](libraries/python/examples/multimodal_input_example.py)
- [libraries/python/mcp_use/agents/__init__.py](libraries/python/mcp_use/agents/__init__.py)
- [libraries/python/mcp_use/agents/adapters/langchain_adapter.py](libraries/python/mcp_use/agents/adapters/langchain_adapter.py)
- [libraries/python/mcp_use/agents/mcpagent.py](libraries/python/mcp_use/agents/mcpagent.py)
- [libraries/python/mcp_use/agents/middleware/__init__.py](libraries/python/mcp_use/agents/middleware/__init__.py)
- [libraries/python/mcp_use/agents/remote.py](libraries/python/mcp_use/agents/remote.py)
- [libraries/python/tests/integration/agent/test_stream_events_memory.py](libraries/python/tests/integration/agent/test_stream_events_memory.py)
- [libraries/python/tests/unit/test_agent.py](libraries/python/tests/unit/test_agent.py)
- [libraries/python/tests/unit/test_langchain_adapter.py](libraries/python/tests/unit/test_langchain_adapter.py)

</details>



The `MCPAgent` class is the high-level orchestration layer in the Python SDK that enables LLMs to execute multi-step reasoning workflows using MCP tools. It manages the complete lifecycle of agent execution including tool selection, invocation, conversation memory, and result streaming.

**Scope**: This document covers the Python `MCPAgent` class implementation. For connection management and transport protocols, see [MCPClient (Python)](3.2). For dynamic multi-server orchestration, see [Server Manager (Python)](3.4).

Sources: [libraries/python/mcp_use/agents/mcpagent.py:1-67](), [libraries/python/mcp_use/agents/__init__.py:1-14]()

---

## Core Architecture

The `MCPAgent` serves as the primary interface between LLMs and MCP servers, orchestrating tool execution through LangChain's agent framework.

### MCPAgent Component Architecture

```mermaid
graph TB
    subgraph "MCPAgent Class [mcp_use.agents.mcpagent]"
        Agent["MCPAgent"]
        
        subgraph "Core Components"
            LLM["llm: BaseLanguageModel"]
            Client["client: MCPClient"]
            Executor["_agent_executor: CompiledStateGraph"]
            SystemMsg["_system_message: SystemMessage"]
            Tools["_tools: list[BaseTool]"]
        end
        
        subgraph "Configuration"
            MaxSteps["max_steps: int"]
            Memory["memory_enabled: bool"]
            ConvHistory["_conversation_history: list[BaseMessage]"]
            DisallowedTools["disallowed_tools: list[str]"]
        end
        
        subgraph "Adapters and Managers"
            Adapter["adapter: LangChainAdapter"]
            ServerMgr["server_manager: ServerManager"]
            ObsMgr["observability_manager: ObservabilityManager"]
        end
        
        subgraph "Remote Execution"
            IsRemote["_is_remote: bool"]
            RemoteAgentObj["_remote_agent: RemoteAgent"]
        end
    end
    
    Agent --> LLM
    Agent --> Client
    Agent --> Executor
    Agent --> Adapter
    Agent --> ServerMgr
    Agent --> RemoteAgentObj
```
Title: "MCPAgent Component Architecture"

**Key Relationships:**
- `MCPAgent` utilizes `LangChainAdapter` to convert MCP tools into LangChain `BaseTool` objects [libraries/python/mcp_use/agents/mcpagent.py:35]().
- The execution loop is managed by a `CompiledStateGraph` created via LangChain's `create_agent` [libraries/python/mcp_use/agents/mcpagent.py:8-12](), [libraries/python/mcp_use/agents/mcpagent.py:19]().
- `RemoteAgent` handles execution via the cloud API if an `agent_id` is provided [libraries/python/mcp_use/agents/remote.py:35-87]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:69-151](), [libraries/python/mcp_use/agents/remote.py:35-87]()

---

## Initialization and Configuration

### Constructor Parameters

The `MCPAgent.__init__()` method configures agent behavior and connection logic [libraries/python/mcp_use/agents/mcpagent.py:69-115]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm` | `BaseLanguageModel \| None` | `None` | LangChain LLM instance (required for local execution) |
| `client` | `MCPClient \| None` | `None` | MCPClient instance for server management |
| `connectors` | `list[BaseConnector] \| None` | `[]` | List of MCP connectors to use if `client` is not provided. |
| `max_steps` | `int` | `5` | Maximum agent iteration steps |
| `auto_initialize` | `bool` | `False` | Whether to automatically initialize the agent when `run` is called. |
| `memory_enabled` | `bool` | `True` | Maintain conversation history |
| `system_prompt` | `str \| None` | `None` | Complete system prompt override |
| `system_prompt_template` | `str \| None` | `None` | Template with `{tool_descriptions}` placeholder. |
| `additional_instructions` | `str \| None` | `None` | Extra instructions to append to system prompt. |
| `disallowed_tools` | `list[str] \| None` | `None` | Tool names to exclude from agent |
| `tools_used_names` | `list[str] \| None` | `None` | List of tools used. |
| `use_server_manager` | `bool` | `False` | Enable dynamic server selection |
| `server_manager` | `BaseServerManager \| None` | `None` | Server manager instance. |
| `verbose` | `bool` | `False` | Enable debug/verbose mode. |
| `pretty_print` | `bool` | `False` | Whether to pretty print the output. |
| `agent_id` | `str \| None` | `None` | Remote agent ID for cloud execution |
| `api_key` | `str \| None` | `None` | API key for remote execution. |
| `base_url` | `str` | `"https://cloud.manufact.com"` | Base URL for remote API calls. |
| `callbacks` | `list \| None` | `None` | List of LangChain callbacks. |
| `chat_id` | `str \| None` | `None` | Chat session ID for remote execution. |
| `retry_on_error` | `bool` | `True` | Automatic error handling for tool calls. |

Sources: [libraries/python/mcp_use/agents/mcpagent.py:69-115](), [docs/python/api-reference/mcp_use_agents_mcpagent.mdx:44-77]()

### Initialization Flow

```mermaid
flowchart TD
    Start["MCPAgent.__init__()"] --> CheckRemote{"agent_id provided?"}
    CheckRemote -->|Yes| RemoteMode["Set _is_remote=True<br/>Create RemoteAgent instance"]
    CheckRemote -->|No| LocalMode["Set _is_remote=False"]
    
    LocalMode --> ValidateLLM{"llm provided?"}
    ValidateLLM -->|No| ErrorLLM["Raise ValueError: llm required"]
    ValidateLLM -->|Yes| ValidateClientConnectors{"client or connectors provided?"}
    ValidateClientConnectors -->|No| ErrorClientConnectors["Raise ValueError"]
    ValidateClientConnectors -->|Yes| CreateAdapter["adapter = LangChainAdapter"]
    
    CreateAdapter --> CheckServerMgr{"use_server_manager?"}
    CheckServerMgr -->|Yes| CreateSrvMgr["server_manager = ServerManager"]
    CheckSrvMgr -->|No| StandardMode["Standard tool mode"]
    
    StandardMode --> End["Agent ready for initialize()"]
    RemoteMode --> End
```
Title: "MCPAgent Initialization Flow"

Sources: [libraries/python/mcp_use/agents/mcpagent.py:117-176]()

---

## LLM Integration via LangChain

`MCPAgent` leverages LangChain's `create_agent` to build the execution graph [libraries/python/mcp_use/agents/mcpagent.py:19]().

### LangChain Agent Creation

The internal agent setup:
1. Builds a `SystemMessage` using the `create_system_message` builder [libraries/python/mcp_use/agents/mcpagent.py:43]().
2. Attaches a `ModelCallLimitMiddleware` to enforce `max_steps` [libraries/python/mcp_use/agents/mcpagent.py:20]().
3. Compiles the agent into a `CompiledStateGraph` with a recursion limit of `max_steps * 2` [libraries/python/mcp_use/agents/mcpagent.py:134]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:8-12](), [libraries/python/mcp_use/agents/mcpagent.py:134]()

---

## Execution Methods

### run()
Executes a query and returns the final result. In local mode, it consumes the internal stream generator to provide a synchronous-like return value [libraries/python/mcp_use/agents/mcpagent.py:11-12]().

### stream()
An async generator yielding `AgentAction` (tool calls) and final strings. It handles tool execution logic and observation yielding [docs/python/agent/streaming.mdx:71-86]().

### stream_events()
Exposes the underlying LangChain `astream_events` for token-level streaming and granular event tracking [docs/python/agent/streaming.mdx:90-123]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:9-11](), [docs/python/agent/streaming.mdx:71-123]()

---

## Conversation Memory

If `memory_enabled` is `True` (default), the agent stores `HumanMessage`, `AIMessage`, and `ToolMessage` objects in `_conversation_history` [libraries/python/mcp_use/agents/mcpagent.py:138]().

### Memory Flow
```mermaid
graph LR
    subgraph "MCPAgent Memory"
        History["_conversation_history: list[BaseMessage]"]
    end
    
    Input["User Input (HumanMessage)"] --> History
    History --> LLM["LLM Context (BaseLanguageModel)"]
    LLM --> ToolResult["Tool Output (ToolMessage)"]
    ToolResult --> History
    LLM --> FinalResponse["Final AI Message (AIMessage)"]
    FinalResponse --> History
```
Title: "MCPAgent Conversation Memory Flow"

Sources: [libraries/python/mcp_use/agents/mcpagent.py:138](), [docs/python/api-reference/mcp_use_agents_mcpagent.mdx:80-94]()

---

## Remote Execution

When an `agent_id` is provided, `MCPAgent` acts as a proxy for the `RemoteAgent` class [libraries/python/mcp_use/agents/remote.py:35-87]().

**Data Flow between Code Entities:**
```mermaid
sequenceDiagram
    participant App as "Local Application"
    participant Agent as "MCPAgent (Python)"
    participant Remote as "RemoteAgent (mcp_use.agents.remote)"
    participant API as "Manufact Cloud API"

    App->>Agent: await agent.run("query")
    Agent->>Remote: self._remote_agent.run("query")
    Remote->>API: POST /api/v1/chats/get-or-create
    API-->>Remote: chat_id
    Remote->>API: POST /api/v1/chats/{chat_id}/stream
    API-->>Remote: SSE Stream
    Remote-->>Agent: Parsed result
    Agent-->>App: Final string
```
Title: "Remote Agent Execution Data Flow"

**Key API Interactions:**
- **Upsert Session**: `_upsert_chat_session()` ensures a persistent `chat_id` exists for the `agent_id` [libraries/python/mcp_use/agents/remote.py:154-183]().
- **Streaming**: `RemoteAgent.stream()` parses Server-Sent Events (SSE) and yields items to the parent agent [libraries/python/mcp_use/agents/remote.py:236-324]().

Sources: [libraries/python/mcp_use/agents/remote.py:35-324](), [libraries/python/mcp_use/agents/mcpagent.py:117-123]()

---

## Tool Conversion and Adapters

The `LangChainAdapter` converts MCP `Tool` definitions into LangChain `BaseTool` instances.

- **Adapter Role**: The `LangChainAdapter` provides a streamlined API to handle session management and tool conversion automatically [docs/python/agent/building-custom-agents.mdx:29-35]().
- **Error Handling**: When `retry_on_error` is `True`, the agent uses `tool_error_handler` to catch validation errors and return them to the LLM as messages, allowing the model to correct its input [libraries/python/mcp_use/agents/mcpagent.py:112-114]().

Sources: [docs/python/agent/building-custom-agents.mdx:29-35](), [libraries/python/mcp_use/agents/mcpagent.py:39](), [libraries/python/mcp_use/agents/mcpagent.py:112-114]()

---

## Observability and Telemetry

### ObservabilityManager
Configures LangChain callbacks. The `MCPAgent` initializes this manager to handle custom or default callbacks (like Langfuse) [libraries/python/mcp_use/agents/mcpagent.py:153-154]().

### Telemetry
The agent utilizes the `Telemetry` class and `track_agent_execution_from_agent` utility to collect usage metrics [libraries/python/mcp_use/agents/mcpagent.py:52-53]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:153-154](), [libraries/python/mcp_use/agents/mcpagent.py:52-53]()

---

# Page: MCPClient (Python)

# MCPClient (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/api-reference/mcp_use_client_client.mdx](docs/python/api-reference/mcp_use_client_client.mdx)
- [docs/python/api-reference/mcp_use_client_config.mdx](docs/python/api-reference/mcp_use_client_config.mdx)
- [docs/python/api-reference/mcp_use_client_connectors_http.mdx](docs/python/api-reference/mcp_use_client_connectors_http.mdx)
- [docs/python/api-reference/mcp_use_client_task_managers_sse.mdx](docs/python/api-reference/mcp_use_client_task_managers_sse.mdx)
- [docs/python/api-reference/mcp_use_client_task_managers_streamable_http.mdx](docs/python/api-reference/mcp_use_client_task_managers_streamable_http.mdx)
- [libraries/python/mcp_use/client.py](libraries/python/mcp_use/client.py)
- [libraries/python/mcp_use/client/client.py](libraries/python/mcp_use/client/client.py)
- [libraries/python/mcp_use/client/config.py](libraries/python/mcp_use/client/config.py)
- [libraries/python/mcp_use/client/task_managers/sse.py](libraries/python/mcp_use/client/task_managers/sse.py)
- [libraries/python/mcp_use/client/task_managers/streamable_http.py](libraries/python/mcp_use/client/task_managers/streamable_http.py)
- [libraries/python/mcp_use/config.py](libraries/python/mcp_use/config.py)
- [libraries/python/mcp_use/connectors/base.py](libraries/python/mcp_use/connectors/base.py)
- [libraries/python/mcp_use/connectors/http.py](libraries/python/mcp_use/connectors/http.py)
- [libraries/python/mcp_use/connectors/sandbox.py](libraries/python/mcp_use/connectors/sandbox.py)
- [libraries/python/mcp_use/connectors/stdio.py](libraries/python/mcp_use/connectors/stdio.py)
- [libraries/python/mcp_use/connectors/websocket.py](libraries/python/mcp_use/connectors/websocket.py)
- [libraries/python/mcp_use/session.py](libraries/python/mcp_use/session.py)
- [libraries/python/tests/unit/test_client.py](libraries/python/tests/unit/test_client.py)
- [libraries/python/tests/unit/test_config.py](libraries/python/tests/unit/test_config.py)
- [libraries/python/tests/unit/test_http_connector.py](libraries/python/tests/unit/test_http_connector.py)
- [libraries/python/tests/unit/test_sandbox_connector.py](libraries/python/tests/unit/test_sandbox_connector.py)
- [libraries/python/tests/unit/test_session.py](libraries/python/tests/unit/test_session.py)
- [libraries/python/tests/unit/test_stdio_connector.py](libraries/python/tests/unit/test_stdio_connector.py)

</details>



## Purpose and Scope

The `MCPClient` class is the central component for managing connections to MCP servers in the Python implementation. It handles configuration loading, server registry, session lifecycle management, and coordination of multiple server connections. This page covers the client-side API for connecting to and managing MCP servers.

For information about creating and running AI agents that use MCP tools, see [MCPAgent (Python)](3.1). For details about individual session management and tool execution, see [Connectors and Sessions (Python)](3.3).

---

## Overview

`MCPClient` serves as the orchestration layer between your application code and MCP servers. It translates server configurations (stdio commands, HTTP URLs, WebSocket endpoints) into appropriate connector instances and manages their lifecycle through `MCPSession` objects.

### System Architecture

Title: MCPClient Orchestration Flow
```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        AGENT["MCPAgent"]
    end
    
    subgraph "MCPClient Responsibilities"
        CLIENT["MCPClient"]
        CONFIG["config: dict"]
        SESSIONS["sessions: dict[str, MCPSession]"]
        ACTIVE["active_sessions: list[str]"]
    end
    
    subgraph "Session Layer"
        SESSION1["MCPSession (server1)"]
        SESSION2["MCPSession (server2)"]
        SESSION3["MCPSession (serverN)"]
    end
    
    subgraph "Connector Layer"
        CONN1["StdioConnector"]
        CONN2["HttpConnector"]
        CONN3["SandboxConnector"]
    end
    
    subgraph "MCP Servers"
        SERVER1["MCP Server 1 (stdio)"]
        SERVER2["MCP Server 2 (HTTP/SSE)"]
        SERVER3["MCP Server 3 (sandboxed)"]
    end
    
    APP --> CLIENT
    AGENT --> CLIENT
    CLIENT --> CONFIG
    CLIENT --> SESSIONS
    CLIENT --> ACTIVE
    
    CLIENT -->|"create_session()"| SESSION1
    CLIENT -->|"create_session()"| SESSION2
    CLIENT -->|"create_session()"| SESSION3
    
    SESSION1 --> CONN1
    SESSION2 --> CONN2
    SESSION3 --> CONN3
    
    CONN1 --> SERVER1
    CONN2 --> SERVER2
    CONN3 --> SERVER3
```

**Sources:** [libraries/python/mcp_use/client/client.py:6-70](), [libraries/python/mcp_use/client/session.py:6-18]()

---

## Class Architecture

### MCPClient Core Components

Title: MCPClient Class Diagram
```mermaid
classDiagram
    class MCPClient {
        +dict config
        +dict sessions
        +list active_sessions
        +list allowed_servers
        +bool sandbox
        +bool code_mode
        +from_dict(config) MCPClient
        +from_config_file(filepath) MCPClient
        +add_server(name, server_config)
        +create_session(server_name) MCPSession
        +create_all_sessions() dict
        +close_all_sessions()
    }
    
    class MCPSession {
        +BaseConnector connector
        +initialize()
        +disconnect()
        +call_tool(name, arguments)
    }
    
    class BaseConnector {
        <<abstract>>
        +connect()
        +disconnect()
    }
    
    MCPClient "1" --> "0..*" MCPSession : manages
    MCPSession "1" --> "1" BaseConnector : wraps
```

**Sources:** [libraries/python/mcp_use/client/client.py:6-70](), [libraries/python/mcp_use/client/session.py:6-18](), [libraries/python/mcp_use/client/connectors/base.py:1-18]()

---

## Creating MCPClient Instances

### Initialization Methods

The `MCPClient` class provides several initialization patterns, allowing configuration via raw dictionaries or external files.

#### 1. Direct Initialization
```python
from mcp_use.client.client import MCPClient

client = MCPClient(
    config={"mcpServers": {"test": {"command": "npx", "args": ["server"]}}}, 
    sandbox=False
)
```
**Sources:** [libraries/python/tests/unit/test_client.py:22-35]()

#### 2. From Dictionary
```python
config = {"mcpServers": {"test": {"url": "http://test.com"}}}
client = MCPClient.from_dict(config)
```
**Sources:** [libraries/python/tests/unit/test_client.py:37-44]()

#### 3. From Configuration File
```python
# Loads a standard mcp-config.json
client = MCPClient.from_config_file("path/to/config.json")
```
**Sources:** [libraries/python/tests/unit/test_client.py:66-85]()

---

## Configuration and Connectors

### Connector Type Detection
The client relies on `create_connector_from_config` to instantiate the appropriate transport based on the provided configuration.

| Configuration Keys | Connector Type | Implementation |
|-------------------|----------------|----------------|
| `command`, `args` | `StdioConnector` | [libraries/python/mcp_use/client/connectors/stdio.py:1-18]() |
| `url` | `HttpConnector` | [libraries/python/mcp_use/client/connectors/http.py:1-18]() |
| `ws_url` | `WebSocketConnector` | [libraries/python/mcp_use/client/connectors/websocket.py:1-18]() |
| `command`, `args` (sandbox=True) | `SandboxConnector` | [libraries/python/mcp_use/client/connectors/sandbox.py:1-18]() |

**Sources:** [libraries/python/mcp_use/client/config.py:6-27](), [libraries/python/mcp_use/client/client.py:203-205]()

---

## Server and Session Management

### Server Registry API
| Method | Description |
|--------|-------------|
| `add_server(name, config)` | Adds a server definition to the client's internal configuration. [libraries/python/tests/unit/test_client.py:90-99]() |
| `remove_server(name)` | Removes a server and cleans up its active session if it exists. [libraries/python/tests/unit/test_client.py:112-127]() |
| `get_server_names()` | Returns a list of all configured server keys. [libraries/python/tests/unit/test_client.py:148-163]() |
| `save_config(path)` | Writes the current configuration state to a JSON file. [libraries/python/tests/unit/test_client.py:176-197]() |

### Session Lifecycle
The `MCPClient` manages the transition from static configuration to active network sessions.

Title: Session Initialization Sequence
```mermaid
sequenceDiagram
    participant App
    participant Client as MCPClient
    participant Session as MCPSession
    participant Conn as BaseConnector
    
    App->>Client: create_session("server-1")
    Client->>Client: create_connector_from_config()
    Client->>Session: MCPSession(connector)
    Client->>Session: initialize()
    Session->>Conn: connect()
    Conn-->>Session: Connected
    Session-->>Client: Initialized
    Client-->>App: MCPSession
```
**Sources:** [libraries/python/mcp_use/client/client.py:202-230](), [libraries/python/tests/unit/test_client.py:202-225]()

---

## Transport Implementations

### StdioConnector
Used for local servers running as child processes. It utilizes `StdioConnectionManager` to manage stdin/stdout streams.
**Sources:** [libraries/python/mcp_use/client/connectors/stdio.py:1-18](), [libraries/python/tests/unit/test_stdio_connector.py:24-57](), [libraries/python/mcp_use/client/task_managers/stdio.py:14]()

### HttpConnector
Supports HTTP with Server-Sent Events (SSE). It features a fallback mechanism: it first attempts a `StreamableHttpConnectionManager` and falls back to `SseConnectionManager` if the initial initialization fails.
**Sources:** [libraries/python/mcp_use/client/connectors/http.py:1-18](), [libraries/python/tests/unit/test_http_connector.py:102-155](), [libraries/python/mcp_use/client/task_managers/sse.py:15]()

### SandboxConnector (E2B)
Runs MCP servers in isolated cloud environments using E2B. It requires an `E2B_API_KEY` and allows specifying custom `SandboxOptions` including template IDs and gateway commands.
**Sources:** [libraries/python/mcp_use/client/connectors/sandbox.py:1-18](), [libraries/python/tests/unit/test_sandbox_connector.py:73-113]()

---

## Error Handling and Timeouts

The Python SDK handles connection failures and resource cleanup through specialized managers.

| Scenario | Behavior |
|----------|----------|
| **Connection Failure** | Connectors catch transport-level exceptions and call `_cleanup_resources` to prevent resource leaks. [libraries/python/tests/unit/test_stdio_connector.py:121-149]() |
| **Invalid Config** | `create_connector_from_config` validates keys; `SandboxConnector` specifically checks for required `E2B_API_KEY`. [libraries/python/tests/unit/test_sandbox_connector.py:95-99]() |
| **Session Cleanup** | `close_all_sessions` iterates through all active sessions and ensures `disconnect()` is called on each. [libraries/python/tests/unit/test_client.py:260-275]() |

**Sources:** [libraries/python/tests/unit/test_stdio_connector.py:121-149](), [libraries/python/tests/unit/test_sandbox_connector.py:95-99](), [libraries/python/tests/unit/test_client.py:260-275]()

---

# Page: Connectors and Sessions (Python)

# Connectors and Sessions (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/api-reference/mcp_use_client_task_managers_base.mdx](docs/python/api-reference/mcp_use_client_task_managers_base.mdx)
- [libraries/python/mcp_use/client.py](libraries/python/mcp_use/client.py)
- [libraries/python/mcp_use/client/connectors/base.py](libraries/python/mcp_use/client/connectors/base.py)
- [libraries/python/mcp_use/client/task_managers/base.py](libraries/python/mcp_use/client/task_managers/base.py)
- [libraries/python/mcp_use/config.py](libraries/python/mcp_use/config.py)
- [libraries/python/mcp_use/connectors/base.py](libraries/python/mcp_use/connectors/base.py)
- [libraries/python/mcp_use/connectors/http.py](libraries/python/mcp_use/connectors/http.py)
- [libraries/python/mcp_use/connectors/sandbox.py](libraries/python/mcp_use/connectors/sandbox.py)
- [libraries/python/mcp_use/connectors/stdio.py](libraries/python/mcp_use/connectors/stdio.py)
- [libraries/python/mcp_use/connectors/websocket.py](libraries/python/mcp_use/connectors/websocket.py)
- [libraries/python/mcp_use/session.py](libraries/python/mcp_use/session.py)
- [libraries/python/mcp_use/task_managers/__init__.py](libraries/python/mcp_use/task_managers/__init__.py)
- [libraries/python/mcp_use/task_managers/base.py](libraries/python/mcp_use/task_managers/base.py)
- [libraries/python/mcp_use/task_managers/sse.py](libraries/python/mcp_use/task_managers/sse.py)
- [libraries/python/mcp_use/task_managers/stdio.py](libraries/python/mcp_use/task_managers/stdio.py)
- [libraries/python/mcp_use/task_managers/streamable_http.py](libraries/python/mcp_use/task_managers/streamable_http.py)
- [libraries/python/mcp_use/task_managers/websocket.py](libraries/python/mcp_use/task_managers/websocket.py)
- [libraries/python/tests/integration/__init__.py](libraries/python/tests/integration/__init__.py)
- [libraries/python/tests/unit/test_client.py](libraries/python/tests/unit/test_client.py)
- [libraries/python/tests/unit/test_config.py](libraries/python/tests/unit/test_config.py)
- [libraries/python/tests/unit/test_connection_manager_timeout.py](libraries/python/tests/unit/test_connection_manager_timeout.py)
- [libraries/python/tests/unit/test_http_connector.py](libraries/python/tests/unit/test_http_connector.py)
- [libraries/python/tests/unit/test_sandbox_connector.py](libraries/python/tests/unit/test_sandbox_connector.py)
- [libraries/python/tests/unit/test_session.py](libraries/python/tests/unit/test_session.py)
- [libraries/python/tests/unit/test_stdio_connector.py](libraries/python/tests/unit/test_stdio_connector.py)
- [libraries/python/tests/unit/test_websocket_connection_manager.py](libraries/python/tests/unit/test_websocket_connection_manager.py)

</details>



The Python SDK provides two layers of abstraction for connecting to MCP servers: **Connectors** handle transport-specific communication (stdio, HTTP/SSE, WebSocket, sandbox), while **Sessions** provide a higher-level interface that wraps connectors with lifecycle management and consistent APIs.

This page documents the connector architecture, transport protocols, and session management patterns. For information about how `MCPClient` orchestrates multiple sessions, see [MCPClient (Python) [3.2]]().

## Overview

### Architecture Layers

Title: Architecture Layers and Code Entity Mapping
```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "Session Layer"
        Session["MCPSession"]
        Session_Features["• Lifecycle management<br/>• Auto-connect<br/>• Context manager<br/>• Unified API"]
    end
    
    subgraph "Connector Layer"
        BaseConn["BaseConnector"]
        HttpConn["HttpConnector"]
        StdioConn["StdioConnector"]
        WSConn["WebSocketConnector"]
        SandboxConn["SandboxConnector"]
    end
    
    subgraph "Transport Layer"
        HTTP["HTTP/SSE<br/>SseConnectionManager<br/>StreamableHttpConnectionManager"]
        Stdio["Stdio<br/>StdioConnectionManager"]
        WS["WebSocket<br/>WebSocketConnectionManager"]
        Sandbox["E2B Sandbox<br/>+ SseConnectionManager"]
    end
    
    subgraph "MCP Protocol"
        ClientSession["ClientSession<br/>(from MCP SDK)"]
        Protocol["JSON-RPC 2.0<br/>over transport"]
    end
    
    App --> Session
    Session --> BaseConn
    BaseConn --> HttpConn
    BaseConn --> StdioConn
    BaseConn --> WSConn
    BaseConn --> SandboxConn
    
    HttpConn --> HTTP
    StdioConn --> Stdio
    WSConn --> WS
    SandboxConn --> Sandbox
    
    HTTP --> ClientSession
    Stdio --> ClientSession
    WS --> Protocol
    Sandbox --> ClientSession
    
    ClientSession --> Protocol
```

**Sources:** [libraries/python/mcp_use/client/session.py:6-18](), [libraries/python/mcp_use/client/connectors/base.py:49-462]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `MCPSession` | High-level session wrapper with lifecycle management | [libraries/python/mcp_use/client/session.py:6-18]() |
| `BaseConnector` | Abstract base class defining connector interface | [libraries/python/mcp_use/client/connectors/base.py:49-462]() |
| `HttpConnector` | HTTP/SSE transport with OAuth support | [libraries/python/mcp_use/client/connectors/http.py:25-306]() |
| `StdioConnector` | Subprocess-based local server communication | [libraries/python/mcp_use/client/connectors/stdio.py:19-110]() |
| `WebSocketConnector` | WebSocket bidirectional communication | [libraries/python/mcp_use/client/connectors/websocket.py:22-257]() |
| `SandboxConnector` | E2B Sandbox integration for isolated execution | [libraries/python/mcp_use/client/connectors/sandbox.py:19-110]() |
| `ConnectionManager` | Abstract base class for transport stream management | [libraries/python/mcp_use/client/task_managers/base.py:20-172]() |

**Sources:** [libraries/python/mcp_use/client/session.py:6-18](), [libraries/python/mcp_use/client/connectors/base.py:49-462](), [libraries/python/mcp_use/client/connectors/sandbox.py:19-110]()

## MCPSession

The `MCPSession` class provides a high-level interface for managing connections to MCP servers. It wraps a connector and handles connection lifecycle, initialization, and provides a consistent API regardless of transport type.

### Initialization

```python
from mcp_use.client.session import MCPSession
from mcp_use.client.connectors import StdioConnector

connector = StdioConnector(command="npx", args=["-y", "mcp-server"])
session = MCPSession(connector, auto_connect=True)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `connector` | `BaseConnector` | Required | Connector instance to wrap |
| `auto_connect` | `bool` | `True` | Whether to auto-connect when calling `initialize()` |

**Sources:** [libraries/python/mcp_use/session.py:1-18](), [libraries/python/tests/unit/test_session.py:12-31]()

### Lifecycle Management

Title: MCPSession Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Created: "MCPSession(connector)"
    Created --> Connecting: "connect()"
    Created --> Connecting: "__aenter__()"
    Created --> Initializing: "initialize() with auto_connect"
    
    Connecting --> Connected: "Success"
    Connecting --> Created: "Failure"
    
    Connected --> Initializing: "initialize()"
    
    Initializing --> Connecting: "auto_connect=True, not connected"
    Initializing --> Ready: "connector.initialize() succeeds"
    Initializing --> Connected: "Failure"
    
    Ready --> Disconnecting: "disconnect()"
    Ready --> Disconnecting: "__aexit__()"
    
    Disconnecting --> Disconnected: "connector.disconnect()"
    Disconnected --> [*]
    
    note right of Ready
        session.session_info populated
        connector fully initialized
        tools/resources available
    end note
```

**Sources:** [libraries/python/tests/unit/test_session.py:34-74](), [libraries/python/tests/unit/test_session.py:76-114]()

### Methods

| Method | Description | Auto-connects |
|--------|-------------|---------------|
| `connect()` | Explicitly connect the underlying connector | N/A |
| `disconnect()` | Disconnect and cleanup resources | N/A |
| `initialize()` | Initialize MCP protocol handshake, auto-connect if not connected and `auto_connect=True` | Yes (if enabled) |

**Sources:** [libraries/python/tests/unit/test_session.py:48-114]()

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `connector` | `BaseConnector` | The wrapped connector instance |
| `session_info` | `dict \| None` | Session information from `initialize()`, including `session_id` |
| `is_connected` | `bool` | Whether the underlying connector is connected (delegates to `connector.is_connected`) |

**Sources:** [libraries/python/tests/unit/test_session.py:66-73]()

### Context Manager Pattern

`MCPSession` implements async context manager protocol for automatic lifecycle management:

```python
async with MCPSession(connector) as session:
    # Session automatically calls connect()
    await session.initialize()
    result = await session.connector.call_tool("search", {"query": "test"})
    # Session automatically calls disconnect() on exit
```

**Sources:** [libraries/python/tests/unit/test_session.py:58-64]()

## Connector Architecture

Connectors provide the transport abstraction layer for communicating with MCP servers. They implement different transport protocols and handle the lifecycle of client sessions, including connection management, automatic reconnection, and cleanup.

All connectors share a common interface (`BaseConnector`) for session initialization, tool calling, resource reading, and middleware integration.

**Sources:** [libraries/python/mcp_use/client/connectors/base.py:49-105]()

## Connector Hierarchy

Title: Connector Class Hierarchy and Transport Mapping
```mermaid
classDiagram
    class BaseConnector {
        <<abstract>>
        +ClientSession client_session
        +ConnectionManager _connection_manager
        +bool _connected
        +bool _initialized
        +MiddlewareManager middleware_manager
        +ServerCapabilities capabilities
        +connect()* async
        +disconnect() async
        +initialize() async
        +call_tool(name, args) async
        +list_tools() async
        +list_resources() async
        +read_resource(uri) async
        +list_prompts() async
        +get_prompt(name, args) async
        +request(method, params) async
        +is_connected bool
        +public_identifier str*
    }
    
    class HttpConnector {
        +str base_url
        +dict headers
        +float timeout
        +float sse_read_timeout
        +Auth _auth
        +OAuth _oauth
        +str transport_type
        +connect() async
        +public_identifier str
    }
    
    class StdioConnector {
        +str command
        +list args
        +dict env
        +errlog
        +connect() async
        +public_identifier str
    }
    
    class WebSocketConnector {
        +str url
        +dict headers
        +ClientConnection ws
        +dict pending_requests
        +connect() async
        +_receive_messages() async
        +_send_request(method, params) async
        +public_identifier str
    }

    class SandboxConnector {
        +str api_key
        +str sandbox_id
        +str base_url
        +connect() async
        +public_identifier str
    }
    
    BaseConnector <|-- HttpConnector
    BaseConnector <|-- StdioConnector
    BaseConnector <|-- WebSocketConnector
    BaseConnector <|-- SandboxConnector
    
    BaseConnector --> MiddlewareManager
    BaseConnector --> ConnectionManager
    HttpConnector --> SseConnectionManager
    HttpConnector --> StreamableHttpConnectionManager
    StdioConnector --> StdioConnectionManager
    WebSocketConnector --> WebSocketConnectionManager
    SandboxConnector --> SseConnectionManager
```

**Sources:** [libraries/python/mcp_use/client/connectors/base.py:49-462](), [libraries/python/mcp_use/client/connectors/http.py:25-306](), [libraries/python/mcp_use/client/connectors/stdio.py:19-110](), [libraries/python/mcp_use/client/connectors/websocket.py:22-257](), [libraries/python/mcp_use/client/connectors/sandbox.py:19-110]()

## BaseConnector Interface

The `BaseConnector` abstract class defines the core interface that all connectors must implement. It provides common functionality for session management, tool/resource operations, and middleware integration.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `client_session` | `ClientSession \| None` | MCP protocol client session, wrapped with middleware |
| `_connection_manager` | `ConnectionManager \| None` | Manages transport-specific connection lifecycle |
| `_connected` | `bool` | Basic connection state flag |
| `_initialized` | `bool` | Whether `initialize()` has been called successfully |
| `middleware_manager` | `MiddlewareManager` | Handles middleware chain for intercepting requests |
| `capabilities` | `ServerCapabilities \| None` | Server capabilities discovered during initialization |
| `auto_reconnect` | `bool` | Whether to automatically reconnect on connection loss (default: `True`) |

**Sources:** [libraries/python/mcp_use/client/connectors/base.py:80-93]()

### Connection Management

The `ConnectionManager` is an abstract base class that handles the lifecycle of a transport connection in a background task.

| Method | Role |
|--------|------|
| `start()` | Resets state and creates the `_connection_task`. [libraries/python/mcp_use/client/task_managers/base.py:61-89]() |
| `stop()` | Signals the task to stop and ensures graceful shutdown with timeouts. [libraries/python/mcp_use/client/task_managers/base.py:90-164]() |
| `_establish_connection()` | Abstract method to create the specific transport (e.g., open process or HTTP stream). [libraries/python/mcp_use/client/task_managers/base.py:36-49]() |

**Sources:** [libraries/python/mcp_use/client/task_managers/base.py:20-172]()

## HttpConnector

The `HttpConnector` supports HTTP-based MCP servers using Server-Sent Events (SSE) or Streamable HTTP transport. It automatically attempts both transport types, preferring the newer Streamable HTTP protocol with fallback to SSE.

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `base_url` | `str` | Required | Base URL of the MCP server. [libraries/python/tests/unit/test_http_connector.py:76-80]() |
| `headers` | `dict[str, str] \| None` | `{}` | Additional HTTP headers. [libraries/python/tests/unit/test_http_connector.py:47-59]() |
| `auth` | `str \| dict \| httpx.Auth \| None` | `None` | Authentication configuration. [libraries/python/tests/unit/test_http_connector.py:34-46]() |

**Sources:** [libraries/python/mcp_use/client/connectors/http.py:25-306](), [libraries/python/tests/unit/test_http_connector.py:19-80]()

### Transport Auto-Detection

The connector attempts `StreamableHttpConnectionManager` first. If `initialize()` fails with an `McpError` (indicating the server doesn't support streamable HTTP), it falls back to `SseConnectionManager`.

**Sources:** [libraries/python/tests/unit/test_http_connector.py:102-156]()

## StdioConnector

The `StdioConnector` launches MCP servers as child processes and communicates via standard input/output streams.

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | `str` | `"npx"` | Command to execute. [libraries/python/tests/unit/test_stdio_connector.py:27-39]() |
| `args` | `list[str]` | `[]` | Command line arguments. [libraries/python/tests/unit/test_stdio_connector.py:40-57]() |
| `env` | `dict[str, str] \| None` | `None` | Environment variables. [libraries/python/tests/unit/test_stdio_connector.py:40-57]() |

**Sources:** [libraries/python/mcp_use/client/connectors/stdio.py:19-110](), [libraries/python/tests/unit/test_stdio_connector.py:24-57]()

### Connection Lifecycle

When `connect()` is called, it initializes a `StdioConnectionManager` which manages the subprocess. The manager's `start()` method returns the read and write streams used to initialize the `ClientSession`.

**Sources:** [libraries/python/tests/unit/test_stdio_connector.py:62-102](), [libraries/python/mcp_use/client/task_managers/stdio.py:1-20]()

## WebSocketConnector

The `WebSocketConnector` provides bidirectional communication with MCP servers over WebSocket connections. It utilizes a `WebSocketConnectionManager` to maintain the socket lifecycle.

**Sources:** [libraries/python/mcp_use/client/connectors/websocket.py:22-257](), [libraries/python/mcp_use/task_managers/websocket.py:1-18]()

## SandboxConnector

The `SandboxConnector` integrates with the E2B sandbox environment to provide isolated code execution for MCP servers. It leverages an `HttpConnector` internally to communicate with the MCP server running within the sandbox.

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | Required | E2B API key for sandbox access. |
| `sandbox_id` | `str \| None` | `None` | Existing sandbox ID to connect to. If `None`, a new sandbox is created. |
| `base_url` | `str \| None` | `None` | Base URL for the sandbox environment. |

**Sources:** [libraries/python/mcp_use/client/connectors/sandbox.py:19-110](), [libraries/python/tests/unit/test_sandbox_connector.py:19-40]()

### Connection Lifecycle

The `SandboxConnector`'s `connect()` method handles the creation or connection to an E2B sandbox, then starts the MCP server within it, and finally establishes an `HttpConnector` to communicate with the server.

**Sources:** [libraries/python/tests/unit/test_sandbox_connector.py:43-100]()

## Local OAuth Callback Server

For connectors requiring OAuth authentication (primarily `HttpConnector`), the SDK includes an `OAuthCallbackServer`. This is a temporary local server that listens for the OAuth redirection and captures the authorization code.

| Entity | Role |
|--------|------|
| `OAuthCallbackServer` | Local Starlette-based server for OAuth flow. [libraries/python/mcp_use/client/auth/oauth_callback.py:27-124]() |
| `CallbackResponse` | Data structure containing code, state, and error details. [libraries/python/mcp_use/client/auth/oauth_callback.py:16-25]() |
| `start()` | Launches the server on a specified port and returns the `redirect_uri`. [libraries/python/mcp_use/client/auth/oauth_callback.py:42-62]() |
| `wait_for_code()` | Blocks until the callback is received or a timeout occurs. [libraries/python/mcp_use/client/auth/oauth_callback.py:64-73]() |

**Sources:** [libraries/python/mcp_use/client/auth/oauth_callback.py:1-124]()

## Deprecation Notice

As of version 2.0.0, many import paths have changed to reflect a more structured client/server split. The SDK provides shim modules that issue `DeprecationWarning` and will be removed in version 2.0.0.

| Old Import | New Import |
|------------|------------|
| `mcp_use.connectors.base` | `mcp_use.client.connectors.base` |
| `mcp_use.connectors.http` | `mcp_use.client.connectors.http` |
| `mcp_use.connectors.stdio` | `mcp_use.client.connectors.stdio` |
| `mcp_use.connectors.websocket` | `mcp_use.client.connectors.websocket` |
| `mcp_use.connectors.sandbox` | `mcp_use.client.connectors.sandbox` |
| `mcp_use.session` | `mcp_use.client.session` |
| `mcp_use.task_managers.base` | `mcp_use.client.task_managers.base` |
| `mcp_use.client.MCPClient` | `mcp_use.client.client.MCPClient` |
| `mcp_use.config.load_config_file` | `mcp_use.client.config.load_config_file` |
| `mcp_use.config.create_connector_from_config` | `mcp_use.client.config.create_connector_from_config` |

**Sources:** [libraries/python/mcp_use/connectors/base.py:8-18](), [libraries/python/mcp_use/connectors/http.py:8-18](), [libraries/python/mcp_use/connectors/stdio.py:8-18](), [libraries/python/mcp_use/connectors/websocket.py:8-18](), [libraries/python/mcp_use/connectors/sandbox.py:8-18](), [libraries/python/mcp_use/session.py:8-18](), [libraries/python/mcp_use/task_managers/base.py:8-18](), [libraries/python/mcp_use/client.py:8-18](), [libraries/python/mcp_use/config.py:13-27]()

---

# Page: Server Manager (Python)

# Server Manager (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/python/mcp_use/adapters/__init__.py](libraries/python/mcp_use/adapters/__init__.py)
- [libraries/python/mcp_use/adapters/base.py](libraries/python/mcp_use/adapters/base.py)
- [libraries/python/mcp_use/adapters/langchain_adapter.py](libraries/python/mcp_use/adapters/langchain_adapter.py)
- [libraries/python/mcp_use/agents/prompts/templates.py](libraries/python/mcp_use/agents/prompts/templates.py)
- [libraries/python/mcp_use/errors/__init__.py](libraries/python/mcp_use/errors/__init__.py)
- [libraries/python/mcp_use/managers/__init__.py](libraries/python/mcp_use/managers/__init__.py)
- [libraries/python/mcp_use/managers/base.py](libraries/python/mcp_use/managers/base.py)
- [libraries/python/mcp_use/managers/server_manager.py](libraries/python/mcp_use/managers/server_manager.py)
- [libraries/python/mcp_use/managers/tools/__init__.py](libraries/python/mcp_use/managers/tools/__init__.py)
- [libraries/python/mcp_use/managers/tools/connect_server.py](libraries/python/mcp_use/managers/tools/connect_server.py)
- [libraries/python/mcp_use/managers/tools/disconnect_server.py](libraries/python/mcp_use/managers/tools/disconnect_server.py)
- [libraries/python/mcp_use/managers/tools/get_active_server.py](libraries/python/mcp_use/managers/tools/get_active_server.py)
- [libraries/python/mcp_use/managers/tools/list_servers_tool.py](libraries/python/mcp_use/managers/tools/list_servers_tool.py)
- [libraries/python/mcp_use/managers/tools/search_tools.py](libraries/python/mcp_use/managers/tools/search_tools.py)
- [libraries/python/mcp_use/telemetry/telemetry.py](libraries/python/mcp_use/telemetry/telemetry.py)
- [libraries/python/tests/unit/test_enum_handling.py](libraries/python/tests/unit/test_enum_handling.py)

</details>



The Server Manager system in Python provides dynamic tool management for multi-server MCP environments. It enables agents to discover, connect to, and load tools from multiple MCP servers on-demand, rather than exposing all server tools simultaneously at initialization.

## Purpose and Architecture

The Server Manager provides an intelligent orchestration layer between the `MCPAgent` and multiple MCP servers. Instead of loading all tools from all servers simultaneously, it exposes management tools that enable dynamic server selection and tool loading based on task requirements.

**Server Manager Architecture**

```mermaid
graph TB
    subgraph "Agent Layer"
        MCPAgent["MCPAgent"]
    end
    
    subgraph "Server Management Layer"
        ServerManager["_ServerManager"]
        ManagementTools["Management Tools<br/>ListServersTool<br/>ConnectServerTool<br/>SearchToolsTool<br/>GetActiveServerTool<br/>DisconnectServerTool"]
        ActiveServer["active_server: str | None"]
        ServerTools["_server_tools: dict[str, list[BaseTool]]"]
    end
    
    subgraph "Client Layer"
        MCPClient["MCPClient"]
        Sessions["MCPSession instances"]
    end
    
    subgraph "MCP Servers"
        Playwright["Playwright Server"]
        FileSystem["FileSystem Server"] 
        Database["Database Server"]
        Custom["Custom Servers"]
    end
    
    MCPAgent --> ServerManager
    ServerManager --> ManagementTools
    ServerManager --> ActiveServer
    ServerManager --> ServerTools
    ServerManager --> MCPClient
    MCPClient --> Sessions
    Sessions --> Playwright
    Sessions --> FileSystem
    Sessions --> Database
    Sessions --> Custom
```

**Server Manager Tool Discovery Flow**

```mermaid
sequenceDiagram
    participant Agent as "MCPAgent"
    participant SM as "_ServerManager"
    participant Client as "MCPClient"
    participant Server as "MCP Server"
    
    Agent->>SM: "get_management_tools()"
    SM->>Agent: Return management tools
    
    Agent->>SM: Execute "ConnectServerTool"
    SM->>Client: "get_session(server_name)" or "create_session()"
    Client->>Server: Establish connection
    Server-->>Client: Connection established
    Client-->>SM: Session available
    
    SM->>SM: "_prefetch_server_tools()"
    SM->>SM: Cache tools in "_server_tools[server_name]"
    SM->>SM: Set "active_server = server_name"
    SM-->>Agent: Server tools now available via "tools" property
```

Sources: [libraries/python/mcp_use/managers/server_manager.py:6-18](), [libraries/python/mcp_use/managers/base.py:6-18]()

## Built-in ServerManager Implementation

The built-in `ServerManager` class (defined as `_ServerManager` in the underlying logic) provides the default implementation of `BaseServerManager` with intelligent multi-server orchestration capabilities. Note that imports from `mcp_use.managers.server_manager` are now deprecated in favor of `mcp_use.agents.managers.server_manager` [libraries/python/mcp_use/managers/server_manager.py:8-18]().

### ServerManager State and Initialization

The `ServerManager` is initialized with an `MCPClient` and an adapter. The `MCPAgent` handles this automatically when `use_server_manager=True` is passed to the constructor.

**ServerManager Internal State**

| State Variable | Type | Purpose |
|----------------|------|---------|
| `client` | `MCPClient` | Provides access to server sessions and configuration |
| `adapter` | `BaseAdapter` | Converts MCP tools to agent-compatible formats |
| `active_server` | `str | None` | Name of currently connected server |
| `initialized_servers` | `dict[str, bool]` | Tracks which servers have had tools prefetched |
| `_server_tools` | `dict[str, list[BaseTool]]` | Cached tools for each server by name |

Sources: [libraries/python/mcp_use/managers/server_manager.py:17-18](), [libraries/python/mcp_use/managers/base.py:6-18](), [libraries/python/mcp_use/adapters/base.py:16-17]()

### Management Tools

The `ServerManager` exposes specialized management tools that enable the LLM to dynamically discover and connect to servers. These tools are primarily located in the `mcp_use.agents.managers.tools` namespace.

**Management Tool Classes**

| Tool Class | Tool Name | Purpose |
|------------|-----------|---------|
| `ListServersTool` | `list_mcp_servers` | List available servers from client configuration [libraries/python/mcp_use/managers/__init__.py:18]() |
| `ConnectServerTool` | `connect_to_mcp_server` | Connect to specific server and expose its tools [libraries/python/mcp_use/managers/__init__.py:10]() |
| `GetActiveServerTool` | `get_active_mcp_server` | Query currently connected server name [libraries/python/mcp_use/managers/__init__.py:15]() |
| `DisconnectServerTool` | `disconnect_from_mcp_server` | Disconnect from current server [libraries/python/mcp_use/managers/__init__.py:12]() |
| `SearchToolsTool` | `search_mcp_tools` | Find tools across all servers using semantic search [libraries/python/mcp_use/managers/tools/search_tools.py:15-16]() |

Sources: [libraries/python/mcp_use/managers/__init__.py:18](), [libraries/python/mcp_use/managers/__init__.py:10](), [libraries/python/mcp_use/managers/__init__.py:15](), [libraries/python/mcp_use/managers/__init__.py:12](), [libraries/python/mcp_use/managers/tools/search_tools.py:15-16]()

### BaseServerManager Interface

The `BaseServerManager` abstract base class defines the contract that all server manager implementations must follow.

**BaseServerManager Abstract Interface**

```mermaid
classDiagram
    class "_BaseServerManager" {
        <<abstract>>
        +initialize()* None
        +tools* list~BaseTool~
        +has_tool_changes(current_tool_names)* bool
    }
    
    class "_ServerManager" {
        -MCPClient client
        -BaseAdapter adapter
        -str active_server
        +initialize() None
        +tools list~BaseTool~
        +has_tool_changes(current_tool_names) bool
        +get_management_tools() list~BaseTool~
    }
    
    "_BaseServerManager" <|-- "_ServerManager"
```

Sources: [libraries/python/mcp_use/managers/base.py:6-18](), [libraries/python/mcp_use/managers/server_manager.py:6-18]()

## Dynamic Server Selection

### Tool Change Detection

The `has_tool_changes()` method allows the `MCPAgent` to detect if the set of available tools has changed (e.g., after a `connect_to_mcp_server` tool call). When a change is detected, the agent reconfigures its internal executor to include the new tools.

### Adapter Integration

The `ServerManager` uses adapters like `LangChainAdapter` to ensure that tools fetched from MCP servers are correctly formatted for the target agent framework [libraries/python/mcp_use/adapters/langchain_adapter.py:17-18](). This includes fixing schemas for Pydantic validation, such as ensuring enum fields have explicit types [libraries/python/tests/unit/test_enum_handling.py:22-32]().

Sources: [libraries/python/mcp_use/adapters/langchain_adapter.py:17-18](), [libraries/python/tests/unit/test_enum_handling.py:22-32]()

## Tool Caching and Search

### SearchToolsTool

The `SearchToolsTool` (implemented via `_SearchToolsTool` and `_ToolSearchEngine`) allows the agent to discover capabilities across all configured servers, even those not currently connected.

**Search Implementation**
- `ToolSearchInput`: Defines the schema for searching tools [libraries/python/mcp_use/managers/tools/search_tools.py:23-24]().
- `ToolSearchEngine`: Handles the logic of iterating through cached tool definitions across multiple servers [libraries/python/mcp_use/managers/tools/search_tools.py:19-20]().

Sources: [libraries/python/mcp_use/managers/tools/search_tools.py:1-24]()

## Telemetry Integration

The Server Manager's operations are tracked via the `Telemetry` service [libraries/python/mcp_use/telemetry/telemetry.py:123](). Events such as `ServerContextEvent` and `ServerToolCallEvent` capture information about which servers are being managed and which tools are invoked [libraries/python/mcp_use/telemetry/telemetry.py:21-32](). The `@telemetry` decorator is used to track feature usage and execution success [libraries/python/mcp_use/telemetry/telemetry.py:52-100]().

**Telemetry Event Mapping**

| Code Entity | Telemetry Event |
|-------------|-----------------|
| `ServerManager` | `ServerContextEvent` [libraries/python/mcp_use/telemetry/telemetry.py:21]() |
| `MCPClient` | `MCPClientInitEvent` [libraries/python/mcp_use/telemetry/telemetry.py:20]() |
| `ConnectServerTool` | `ServerInitializeEvent` [libraries/python/mcp_use/telemetry/telemetry.py:22]() |
| Tool Execution | `ServerToolCallEvent` [libraries/python/mcp_use/telemetry/telemetry.py:26]() |

Sources: [libraries/python/mcp_use/telemetry/telemetry.py:16-33](), [libraries/python/mcp_use/telemetry/telemetry.py:52-100]()

---

# Page: Python Server (MCPServer)

# Python Server (MCPServer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/inspector-e2e-sequential.yml](.github/workflows/inspector-e2e-sequential.yml)
- [docs/python/api-reference/mcp_use_server_logging_config.mdx](docs/python/api-reference/mcp_use_server_logging_config.mdx)
- [docs/python/api-reference/mcp_use_server_middleware_middleware.mdx](docs/python/api-reference/mcp_use_server_middleware_middleware.mdx)
- [docs/python/api-reference/mcp_use_server_middleware_server_session.mdx](docs/python/api-reference/mcp_use_server_middleware_server_session.mdx)
- [docs/python/api-reference/mcp_use_server_runner.mdx](docs/python/api-reference/mcp_use_server_runner.mdx)
- [docs/python/api-reference/mcp_use_server_server.mdx](docs/python/api-reference/mcp_use_server_server.mdx)
- [docs/python/server/index.mdx](docs/python/server/index.mdx)
- [docs/python/server/logging.mdx](docs/python/server/logging.mdx)
- [docs/python/server/middleware.mdx](docs/python/server/middleware.mdx)
- [docs/python/server/prompts.mdx](docs/python/server/prompts.mdx)
- [docs/python/server/resources.mdx](docs/python/server/resources.mdx)
- [docs/python/server/router.mdx](docs/python/server/router.mdx)
- [docs/python/server/running.mdx](docs/python/server/running.mdx)
- [docs/python/server/tools.mdx](docs/python/server/tools.mdx)
- [libraries/python/examples/server/server_example.py](libraries/python/examples/server/server_example.py)
- [libraries/python/mcp_use/server/context.py](libraries/python/mcp_use/server/context.py)
- [libraries/python/mcp_use/server/logging/__init__.py](libraries/python/mcp_use/server/logging/__init__.py)
- [libraries/python/mcp_use/server/logging/config.py](libraries/python/mcp_use/server/logging/config.py)
- [libraries/python/mcp_use/server/logging/middleware.py](libraries/python/mcp_use/server/logging/middleware.py)
- [libraries/python/mcp_use/server/middleware/middleware.py](libraries/python/mcp_use/server/middleware/middleware.py)
- [libraries/python/mcp_use/server/middleware/server_session.py](libraries/python/mcp_use/server/middleware/server_session.py)
- [libraries/python/mcp_use/server/runner.py](libraries/python/mcp_use/server/runner.py)
- [libraries/python/mcp_use/server/server.py](libraries/python/mcp_use/server/server.py)
- [libraries/python/mcp_use/server/utils/inspector.py](libraries/python/mcp_use/server/utils/inspector.py)
- [libraries/python/tests/unit/server/test_context_elicit_url.py](libraries/python/tests/unit/server/test_context_elicit_url.py)
- [libraries/python/tests/unit/server/test_inspector_utils.py](libraries/python/tests/unit/server/test_inspector_utils.py)
- [libraries/python/tests/unit/server/test_log_level_filtering.py](libraries/python/tests/unit/server/test_log_level_filtering.py)
- [libraries/python/tests/unit/server/test_mcp_logs_only.py](libraries/python/tests/unit/server/test_mcp_logs_only.py)
- [libraries/python/tests/unit/server/test_runner.py](libraries/python/tests/unit/server/test_runner.py)
- [libraries/python/tests/unit/server/test_server_config.py](libraries/python/tests/unit/server/test_server_config.py)
- [libraries/python/tests/unit/server/test_subscription_cleanup.py](libraries/python/tests/unit/server/test_subscription_cleanup.py)

</details>



The `MCPServer` class is the primary interface for building Model Context Protocol (MCP) servers in Python. It extends the official `FastMCP` implementation with production-ready features, including a built-in Inspector UI, automatic documentation generation, a middleware pipeline, and enhanced logging.

## Core Architecture

`MCPServer` inherits from `FastMCP` and integrates with `starlette` to provide a high-performance web server capable of handling multiple transport types. It manages the registration of tools, resources, and prompts, and routes incoming JSON-RPC requests through a middleware stack before execution.

### System Mapping: Natural Language to Code Entities

The following diagram maps high-level MCP concepts to the specific Python classes and methods in the `mcp-use` SDK.

**MCP Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Tool["Tool: An executable action"]
        Resource["Resource: A data endpoint"]
        Prompt["Prompt: A reusable template"]
        Middle["Middleware: Request interceptor"]
    end

    subgraph "Code Entity Space (libraries/python/mcp_use/server/)"
        MCPServer["MCPServer class"]
        ToolDec["@MCPServer.tool()"]
        ResDec["@MCPServer.resource()"]
        PromptDec["@MCPServer.prompt()"]
        MidMan["MiddlewareManager class"]
        Context["Context class"]
    end

    Tool --- ToolDec
    Resource --- ResDec
    Prompt --- PromptDec
    Middle --- MidMan
    ToolDec --- MCPServer
    ResDec --- MCPServer
    PromptDec --- MCPServer
    Context -.-> ToolDec
```

Sources: [libraries/python/mcp_use/server/server.py:75-180](), [libraries/python/mcp_use/server/middleware/middleware.py:1-50](), [libraries/python/mcp_use/server/context.py:39-70]()

## Implementation Details

### Server Initialization
The `MCPServer` constructor configures the server's identity, security settings, and development routes.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Server identification name | `"mcp-use server"` |
| `debug` | Enables `/docs`, `/inspector`, and `/openmcp.json` | `False` |
| `auth` | `BearerAuthProvider` for securing endpoints | `None` |
| `middleware` | List of `Middleware` instances | `None` |
| `dns_rebinding_protection` | Validates Host/Origin headers | `False` |
| `mcp_logs_only` | Suppress HTTP access logs, show only MCP logs | `False` |

Sources: [libraries/python/mcp_use/server/server.py:78-121](), [libraries/python/mcp_use/server/server.py:133-134](), [libraries/python/mcp_use/server/server.py:161]()

### Data Flow: Request Handling
When a request arrives, `MCPServer` utilizes a patched `MiddlewareServerSession` to inject the middleware pipeline into the standard MCP session lifecycle.

**Request Lifecycle Diagram**

```mermaid
sequenceDiagram
    participant Client
    participant Runner as ServerRunner
    participant Session as MiddlewareServerSession
    participant Manager as MiddlewareManager
    participant Handler as Tool/Resource Handler

    Client->>Runner: JSON-RPC Request (POST /mcp)
    Runner->>Session: handle_request()
    Session->>Manager: run_middleware()
    Note over Manager: Executes Telemetry, Auth, Logging
    Manager->>Handler: Execute Logic
    Handler-->>Manager: Result/Error
    Manager-->>Session: Final Response
    Session-->>Client: JSON-RPC Response
```

Sources: [libraries/python/mcp_use/server/server.py:51-52](), [libraries/python/mcp_use/server/middleware/server_session.py:1-40](), [libraries/python/mcp_use/server/runner.py:92-121]()

## Key Features

### 1. Built-in Inspector and Documentation
If `debug=True` (or `DEBUG=1` env var), the server registers Starlette routes to serve a web-based Inspector UI and API documentation.
- **Inspector**: Served via `_inspector_index` and `_inspector_static`, which fetch the UI from a CDN [libraries/python/mcp_use/server/utils/inspector.py:19-87]().
- **OpenMCP**: An `/openmcp.json` endpoint is provided for server discovery [libraries/python/mcp_use/server/server.py:158]().
- **Path Normalization**: The `inspector_path` is automatically normalized to end in `/inspector` [libraries/python/mcp_use/server/server.py:64-72]().

### 2. Middleware Pipeline
The `MiddlewareManager` allows developers to intercept every MCP request. By default, `TelemetryMiddleware` is included [libraries/python/mcp_use/server/server.py:164-165]().
- **Auth**: `AuthMiddleware` uses the provided `BearerAuthProvider` to validate tokens [libraries/python/mcp_use/server/server.py:32]().
- **Logging**: `MCPLoggingMiddleware` provides structured logs with the `MCP:` prefix [libraries/python/mcp_use/server/logging/middleware.py:1-30]().

### 3. Resource Subscriptions
`MCPServer` supports the MCP subscription model. Clients can subscribe to URIs, and the server broadcasts updates via `notify_resource_updated(uri)`. This broadcasts a `notifications/resources/updated` message to every session that subscribed to that URI [docs/python/server/resources.mdx:155-164](), [libraries/python/mcp_use/server/server.py:116-135]().

### 4. Transport Management
The `ServerRunner` class handles the execution of the server across different transports:
- **stdio**: Standard input/output, typically used for local integration with Claude Desktop [libraries/python/mcp_use/server/runner.py:113-114]().
- **streamable-http**: High-performance HTTP transport using Starlette and Uvicorn [libraries/python/mcp_use/server/runner.py:82-85]().
- **Port Auto-Retry**: The runner automatically searches for an available port using `_find_available_port` if the default (8000) is occupied, trying up to 10 retries [libraries/python/mcp_use/server/runner.py:34-40](), [libraries/python/mcp_use/server/runner.py:58-61]().

### 5. Context and Sampling
The `Context` class (inheriting from `FastMCPContext`) provides methods for servers to interact back with the client:
- **Logging**: `log()` sends messages to the client respecting the client's log level [libraries/python/mcp_use/server/context.py:40-69]().
- **Sampling**: `sample()` requests a client-side LLM invocation [libraries/python/mcp_use/server/context.py:71-113]().
- **Elicitation**: `elicit()` requests structured user input via a form [libraries/python/mcp_use/server/context.py:161-187]().

Sources: [libraries/python/mcp_use/server/runner.py:1-121](), [libraries/python/mcp_use/server/server.py:116-135](), [libraries/python/mcp_use/server/context.py:39-187]()

## Usage Example

```python
from mcp_use.server import MCPServer, Context
from typing import Annotated
from pydantic import Field

server = MCPServer(
    name="WeatherServer", 
    version="1.0.0",
    debug=True,
    pretty_print_jsonrpc=True
)

@server.tool()
async def get_weather(
    location: Annotated[str, Field(description="City name")],
    context: Context
) -> str:
    """Get current weather."""
    await context.info(f"Fetching weather for {location}")
    return f"The weather in {location} is sunny."

if __name__ == "__main__":
    server.run(transport="streamable-http", host="127.0.0.1", port=8000)
```

Sources: [libraries/python/examples/server/server_example.py:31-146](), [docs/python/server/index.mdx:128-155](), [docs/python/server/tools.mdx:12-29]()

---

# Page: Python Examples

# Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/links.yml](.github/workflows/links.yml)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [docs/v2/typescript/server/skills.mdx](docs/v2/typescript/server/skills.mdx)
- [examples/README.md](examples/README.md)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)
- [libraries/typescript/packages/cli/src/skills/node-loader.ts](libraries/typescript/packages/cli/src/skills/node-loader.ts)
- [libraries/typescript/packages/cli/types/internal/skills-loader.d.ts](libraries/typescript/packages/cli/types/internal/skills-loader.d.ts)
- [libraries/typescript/packages/server/tests/skills.test.ts](libraries/typescript/packages/server/tests/skills.test.ts)

</details>



This document showcases practical example scripts demonstrating the Python implementation of `mcp-use`. The examples cover diverse use cases including browser automation, accommodation search, multi-server orchestration, and integration with third-party SDKs like OpenAI and Google GenAI. Each example follows the core pattern: `MCPAgent` + `MCPClient` + LLM + MCP server configuration.

For configuration details, see page 7.1. For agent customization, see page 3.1. For client setup, see page 3.2.

## Available Examples

The Python library includes several example categories, each demonstrating different MCP server integrations and architectural patterns:

| Example | MCP Server(s) | File | Key Feature |
| :--- | :--- | :--- | :--- |
| **Airbnb Search** | `@openbnb/mcp-server-airbnb` | [libraries/python/examples/airbnb_use.py:1-46]() | Real-world API integration |
| **Browser Use** | `@playwright/mcp` | [libraries/python/examples/browser_use.py:1-48]() | Browser automation and navigation |
| **Multi-Server** | Airbnb, Playwright, Filesystem | [libraries/python/examples/multi_server_example.py:1-66]() | Orchestrating multiple servers |
| **Filesystem Ops** | `@modelcontextprotocol/server-filesystem` | [libraries/python/examples/filesystem_use.py:1-58]() | Local file manipulation |
| **Custom Middleware** | `@playwright/mcp` | [libraries/python/examples/example_middleware.py:1-102]() | Request/Response interception |
| **Chat with Memory** | `@playwright/mcp` | [libraries/python/examples/chat_example.py:1-79]() | Built-in conversation history |
| **Limited Memory** | `@playwright/mcp` | [libraries/python/examples/limited_memory_chat.py:1-89]() | Controlled conversation history |
| **HTTP Connection** | `@playwright/mcp` | [libraries/python/examples/http_example.py:1-53]() | Connect to HTTP/SSE MCP server |
| **Blender Automation** | `blender-mcp` | [libraries/python/examples/blender_use.py:1-53]() | 3D software interaction via WebSocket |
| **MCP Everything** | `@modelcontextprotocol/server-everything` | [libraries/python/examples/mcp_everything.py:1-39]() | Inspecting MCP primitives (Tools, Prompts, Resources) |
| **Server Manager** | Dynamic | [libraries/python/examples/simple_server_manager_use.py:1-39]() | Dynamic multi-server management |
| **Structured Output** | N/A | [libraries/python/examples/structured_output.py:1-45]() | Pydantic-based structured responses |

**Sources:** [libraries/python/README.md:48-48](), [examples/README.md:20-58](), [libraries/python/examples/airbnb_use.py:1-46](), [libraries/python/examples/browser_use.py:1-48](), [libraries/python/examples/multi_server_example.py:1-66](), [libraries/python/examples/filesystem_use.py:1-58](), [libraries/python/examples/mcp_everything.py:1-39](), [libraries/python/examples/blender_use.py:1-53]()

## Common Example Pattern

All examples follow a consistent implementation pattern, demonstrating the `mcp-use` Python workflow from configuration to agent execution.

**Code Entity to Execution Flow**

```mermaid
graph TB
    subgraph "Initialization_Space"
        LoadEnv["load_dotenv()"]
        Config["config dict"]
        Client["MCPClient(config=config)"]
        LLM["ChatOpenAI / ChatAnthropic"]
        Agent["MCPAgent(llm, client)"]
    end

    subgraph "Execution_Space"
        Run["agent.run(query)"]
        Init["agent.initialize()"]
        Session["client.create_all_sessions()"]
        Discovery["client.list_tools()"]
        Loop["LLM Tool Calling Loop"]
    end

    LoadEnv --> Config
    Config --> Client
    LLM --> Agent
    Client --> Agent
    Agent --> Run
    Run --> Init
    Init --> Session
    Session --> Discovery
    Discovery --> Loop
```

**Sources:** [libraries/python/examples/browser_use.py:18-43](), [libraries/python/examples/airbnb_use.py:19-42](), [libraries/python/examples/filesystem_use.py:32-53](), [libraries/python/mcp_use/agents/mcpagent.py:1-200]()

## Multi-Server Orchestration

The `multi_server_example.py` demonstrates the power of `mcp-use` in combining tools from different domains into a single agentic workflow. The `MCPClient` manages the lifecycle of multiple server connections simultaneously.

**Multi-Server Architecture**

```mermaid
graph TB
    subgraph "Python_Application"
        agent["MCPAgent"]
        client["MCPClient.from_dict(config)"]
    end

    subgraph "MCP_Servers_Stdio"
        airbnb["@openbnb/mcp-server-airbnb"]
        playwright["@playwright/mcp"]
        filesystem["@modelcontextprotocol/server-filesystem"]
    end

    agent --> client
    client --> airbnb
    client --> playwright
    client --> filesystem
```

In this example, the `MCPAgent` is initialized with a client containing three distinct server definitions [libraries/python/examples/multi_server_example.py:24-44](). The agent can then satisfy a complex query like: *"Search for a nice place to stay in Barcelona on Airbnb, then use Google to find nearby restaurants and attractions. Write the result in the current directory in restaurant.txt"* [libraries/python/examples/multi_server_example.py:56-61]().

**Sources:** [libraries/python/examples/multi_server_example.py:18-62](), [libraries/python/mcp_use/client/__init__.py:1]()

## Third-Party SDK Integration (Adapters)

`mcp-use` provides adapters to use MCP tools directly with native LLM SDKs without using the `MCPAgent` class. This is useful for developers who want to maintain their own agent logic but use MCP as a tool provider.

### OpenAI, Google, and Anthropic
The library includes specific integration examples for major providers:
*   **OpenAI**: Uses `ChatOpenAI` from LangChain to interface with `MCPAgent` [libraries/python/examples/browser_use.py:30-33]().
*   **Anthropic**: Uses `ChatAnthropic` to provide reasoning capabilities [libraries/python/examples/airbnb_use.py:27-33]().
*   **LangChain**: The entire Python SDK is built on LangChain primitives, allowing seamless integration with `ChatOpenAI`, `ChatAnthropic`, and `ChatGroq` [libraries/python/examples/filesystem_use.py:40-46]().

**Sources:** [libraries/python/examples/browser_use.py:30-33](), [libraries/python/examples/airbnb_use.py:27-33](), [libraries/python/examples/filesystem_use.py:40-46](), [libraries/python/mcp_use/__init__.py:1-42]()

## Middleware and Interception

The `example_middleware.py` demonstrates how to intercept and mutate tool calls using the `Middleware` pipeline within the client.

**Middleware Pipeline**

```mermaid
graph LR
    subgraph "MCPClient_Pipeline"
        Mutation["MutationMiddleware"]
        Timing["TimingMiddleware"]
        Default["DefaultLogging"]
    end

    Request["MCPAgent Tool Call"] --> Mutation
    Mutation --> Timing
    Timing --> Default
    Default --> Server["MCP Server"]
```

The example defines a `MutationMiddleware` that can inject trace IDs or default arguments into tool requests [libraries/python/examples/example_middleware.py:47-67](). This is useful for observability, security, or enforcing safety constraints.

**Sources:** [libraries/python/examples/example_middleware.py:29-82](), [libraries/python/mcp_use/client/middleware/middleware.py:1-50]()

## Chat with Memory

The `chat_example.py` shows how to build a persistent session using `memory_enabled=True`. The `limited_memory_chat.py` example demonstrates how to manage conversation history externally.

**Memory Implementation**
1.  **Internal Memory**: When `memory_enabled=True` is passed to `MCPAgent`, it maintains an internal message list, allowing for multi-turn conversations [libraries/python/examples/chat_example.py:35-36]().
2.  **Clearing History**: History can be reset via `agent.clear_conversation_history()` [libraries/python/examples/chat_example.py:57]().
3.  **External History**: For more control, `agent.run()` accepts an `external_history` parameter [libraries/python/examples/limited_memory_chat.py:73]().

**Sources:** [libraries/python/examples/chat_example.py:18-79](), [libraries/python/examples/limited_memory_chat.py:20-85](), [libraries/python/examples/chat_example.py:35-36]()

## Specialized Transport Examples

### HTTP/SSE Transport
The `http_example.py` connects to an MCP server via a URL rather than a local process using the `HttpConnector`.
```python
config = {"mcpServers": {"http": {"url": "http://localhost:8931/sse"}}}
client = MCPClient(config=config)
```
**Sources:** [libraries/python/examples/http_example.py:32-35](), [libraries/python/mcp_use/connectors/__init__.py:20-20]()

### WebSocket Transport
The `blender_use.py` example demonstrates connecting to software like Blender via WebSocket using the `WebSocketConnector` (often initiated by a bridge command like `uvx blender-mcp`).
```python
config = {"mcpServers": {"blender": {"command": "uvx", "args": ["blender-mcp"]}}}
client = MCPClient.from_dict(config)
```
**Sources:** [libraries/python/examples/blender_use.py:29-30](), [libraries/python/mcp_use/connectors/__init__.py:20-20]()

## Multimodal Input

Agents can handle multimodal inputs (e.g., images) by passing a `HumanMessage` with content blocks to `agent.run()` or `agent.stream()`. An example of this can be found in the `multimodal_input_example.py` file.

```python
human_message = HumanMessage(
    content=[
        {"type": "text", "text": "What is in this image?"},
        {
            "type": "image",
            "base64": image_bytes,
            "mime_type": "image/jpeg",
        },
    ]
)
await agent.run(human_message)
```
**Sources:** [examples/README.md:46-46]()

## Server-Side Examples

The SDK also supports building MCP servers. Examples in `libraries/python/examples/server/` demonstrate:
*   **Basic Server**: Using `MCPServer` to define tools and resources [examples/README.md:30-30]().
*   **Middleware**: Adding server-side interceptors for logging or authentication [examples/README.md:31-31]().
*   **Context**: Accessing request context within tool implementations [examples/README.md:32-32]().

**Sources:** [examples/README.md:30-35](), [libraries/python/mcp_use/server/__init__.py:16]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/README.md](libraries/typescript/README.md)
- [libraries/typescript/packages/agent/CHANGELOG.md](libraries/typescript/packages/agent/CHANGELOG.md)
- [libraries/typescript/packages/agent/package.json](libraries/typescript/packages/agent/package.json)
- [libraries/typescript/packages/cli/CHANGELOG.md](libraries/typescript/packages/cli/CHANGELOG.md)
- [libraries/typescript/packages/cli/README.md](libraries/typescript/packages/cli/README.md)
- [libraries/typescript/packages/cli/package.json](libraries/typescript/packages/cli/package.json)
- [libraries/typescript/packages/client/CHANGELOG.md](libraries/typescript/packages/client/CHANGELOG.md)
- [libraries/typescript/packages/client/package.json](libraries/typescript/packages/client/package.json)
- [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md](libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md)
- [libraries/typescript/packages/create-mcp-use-app/README.md](libraries/typescript/packages/create-mcp-use-app/README.md)
- [libraries/typescript/packages/create-mcp-use-app/TESTING.md](libraries/typescript/packages/create-mcp-use-app/TESTING.md)
- [libraries/typescript/packages/create-mcp-use-app/package.json](libraries/typescript/packages/create-mcp-use-app/package.json)
- [libraries/typescript/packages/create-mcp-use-app/src/index.ts](libraries/typescript/packages/create-mcp-use-app/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/test-cli.sh](libraries/typescript/packages/create-mcp-use-app/test-cli.sh)
- [libraries/typescript/packages/inspector/CHANGELOG.md](libraries/typescript/packages/inspector/CHANGELOG.md)
- [libraries/typescript/packages/inspector/README.md](libraries/typescript/packages/inspector/README.md)
- [libraries/typescript/packages/inspector/package.json](libraries/typescript/packages/inspector/package.json)
- [libraries/typescript/packages/server/CHANGELOG.md](libraries/typescript/packages/server/CHANGELOG.md)
- [libraries/typescript/packages/server/package.json](libraries/typescript/packages/server/package.json)

</details>



## Overview

The TypeScript SDK (`mcp-use`) is a comprehensive framework for building and consuming [Model Context Protocol (MCP)](https://modelcontextprotocol.io) applications. It provides high-level abstractions for creating AI agents, managing client connections across multiple transports, and developing full-stack MCP servers with interactive React-based UI widgets [libraries/typescript/packages/server/package.json:5](). The SDK is built on the official MCP v2 specification, offering automatic protocol negotiation and enhanced performance [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:86-89]().

For detailed information about specific components:
- Agent orchestration and Vercel AI SDK integration: see [MCPAgent (TypeScript)](#4.1)
- Client connection management for Node.js and Browser: see [MCPClient (TypeScript)](#4.2)
- Building servers with tools, resources, and UI: see [Creating MCP Servers (TypeScript)](#4.3)
- Annotated code examples and patterns: see [TypeScript Examples](#4.4)
- Exposing local development servers publicly: see [Tunnel Package](#4.5)

## Package Structure

The TypeScript implementation is managed as a pnpm workspace monorepo [libraries/typescript/pnpm-workspace.yaml:1-8](). It separates the core protocol logic from developer tooling and scaffolding utilities.

```mermaid
graph TB
    subgraph "TypeScript_Monorepo_[libraries/typescript/pnpm-lock.yaml]"
        [mcp-use_server]
        [@mcp-use/agent]
        [@mcp-use/client]
        [@mcp-use/inspector]
        [@mcp-use/cli]
        [create-mcp-use-app]
        [@mcp-use/tunnel]
    end
    
    [@mcp-use/inspector] -->|uses| [@mcp-use/client]
    [@mcp-use/cli] -->|bundles| [mcp-use_server]
    [@mcp-use/cli] -->|mounts| [@mcp-use/inspector]
    [@mcp-use/cli] -->|uses| [@mcp-use/tunnel]
    [create-mcp-use-app] -.->|scaffolds| [mcp-use_server]
    [@mcp-use/agent] -->|uses| [@mcp-use/client]
```

**Sources:** [libraries/typescript/packages/server/package.json:120-121](), [libraries/typescript/packages/agent/package.json:62-63](), [libraries/typescript/packages/cli/package.json:59-60](), [libraries/typescript/pnpm-lock.yaml:8-11]()

### Package Responsibilities

| Package | Primary Role | Key Exports / Binaries |
|---------|--------------|------------------------|
| `mcp-use` | Core framework for building MCP servers [libraries/typescript/packages/server/package.json:5]() | `MCPServer`, `createMCPServer` |
| `@mcp-use/agent` | Agent logic and LangChain/Vercel AI integration [libraries/typescript/packages/agent/package.json:5]() | `MCPAgent` |
| `@mcp-use/client` | Connection management for Node and Browser [libraries/typescript/packages/client/package.json:2]() | `MCPClient`, `BrowserMCPClient` |
| `@mcp-use/inspector` | Web-based debugger for testing tools/views [libraries/typescript/packages/inspector/package.json:5]() | `mcp-inspect` (CLI) |
| `@mcp-use/cli` | Build pipeline and dev server [libraries/typescript/packages/cli/package.json:5]() | `mcp-use` (CLI) |
| `create-mcp-use-app` | Project scaffolding tool [libraries/typescript/packages/create-mcp-use-app/package.json:5]() | `create-mcp-use-app` (CLI) |
| `@mcp-use/tunnel` | Exposes local MCP dev servers publicly via relay tunnels | `mcp-use dev --tunnel` |

**Sources:** [libraries/typescript/packages/server/package.json:1-5](), [libraries/typescript/packages/agent/package.json:1-5](), [libraries/typescript/packages/inspector/package.json:38-40](), [libraries/typescript/packages/cli/package.json:22-24]()

## Core Framework Architecture

The SDK provides modular entry points for different environments, supporting Node.js, browsers, and edge functions like Cloudflare Workers (workerd) [libraries/typescript/packages/server/package.json:37-44]().

### Export Mapping

```mermaid
graph LR
    subgraph "mcp-use_Exports_[libraries/typescript/packages/server/package.json]"
        [mcp-use]
        [mcp-use/react]
        [mcp-use/oauth]
        [mcp-use/node]
    end
    
    [import_{MCPServer}_from_'mcp-use'] --> [Server_Logic]
    [import_{useCallTool}_from_'mcp-use/react'] --> [UI_Widget_Hooks]
    [import_{createJwtVerifier}_from_'mcp-use/oauth'] --> [Auth_Verification]
    [import_{nodeBridge}_from_'mcp-use/node'] --> [Node_Specific_Transport]
```

**Sources:** [libraries/typescript/packages/server/package.json:37-97](), [libraries/typescript/packages/server/CHANGELOG.md:129-130]()

## Primary Components

### MCPAgent (TypeScript)
The `MCPAgent` class enables building AI agents that reason across multiple steps and use MCP tools [libraries/typescript/packages/agent/package.json:5](). It supports native streaming and provides a bridge for LangChain [libraries/typescript/packages/agent/package.json:30-33]().
For details, see [MCPAgent (TypeScript)](#4.1).

**Sources:** [libraries/typescript/packages/agent/package.json:5](), [libraries/typescript/packages/agent/package.json:30-33]()

### MCPClient (TypeScript)
`MCPClient` manages connections to servers via stdio, HTTP/SSE, or WebSockets. The v2 client includes automatic protocol negotiation and built-in OAuth support for HTTP servers [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:88-92]().
For details, see [MCPClient (TypeScript)](#4.2).

**Sources:** [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:86-94]()

### Creating MCP Servers (TypeScript)
The `MCPServer` class is used to define tools, resources, and prompts. It features a Zod-powered definition system where schemas flow from the backend to interactive React View props [README.md:83-89]().
For details, see [Creating MCP Servers (TypeScript)](#4.3).

**Sources:** [README.md:114-121](), [libraries/typescript/packages/server/package.json:125-127]()

## Development Workflow

The SDK is optimized for an "agent-first" development experience, allowing developers to scaffold, invoke, and inspect servers through AI coding assistants [README.md:93-95]().

### Integrated Tools
- **Inspector**: A tool for inspecting and debugging MCP servers, available as a standalone CLI or embedded in the dev server [libraries/typescript/packages/inspector/package.json:5]().
- **CLI (`mcp-use`)**: Handles building, running, and tunneling MCP servers for development and production [libraries/typescript/packages/cli/package.json:5]().
- **Tunnels**: Built-in support for authenticated WebSocket tunnels to expose local servers to public endpoints [libraries/typescript/packages/cli/CHANGELOG.md:105-108]().
- **Skills**: Experimental support for "Skills over MCP," allowing automatic discovery and execution of structured AI capabilities [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().

**Sources:** [libraries/typescript/packages/inspector/package.json:5](), [libraries/typescript/packages/cli/package.json:5](), [libraries/typescript/packages/cli/CHANGELOG.md:98-108]()

## Key Dependencies

The TypeScript SDK leverages the official MCP core while adding type-safe wrappers and UI capabilities.

| Dependency | Purpose |
|------------|---------|
| `@modelcontextprotocol/server` | Official server protocol implementation [libraries/typescript/packages/server/package.json:125]() |
| `@modelcontextprotocol/client` | Official client protocol implementation [libraries/typescript/packages/client/package.json:93]() |
| `zod` | Type-safe schema validation for tools and inputs [libraries/typescript/packages/server/package.json:157]() |
| `hono` | Lightweight web framework for server routing [libraries/typescript/packages/server/package.json:126]() |
| `react` | Powering the MCP Apps interactive view system [libraries/typescript/packages/server/package.json:131]() |

**Sources:** [libraries/typescript/packages/server/package.json:119-133](), [libraries/typescript/packages/client/package.json:93]()

---

# Page: MCPAgent (TypeScript)

# MCPAgent (TypeScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/packages/agent/src/index.ts](libraries/typescript/packages/agent/src/index.ts)
- [libraries/typescript/packages/agent/src/llm/driver.ts](libraries/typescript/packages/agent/src/llm/driver.ts)
- [libraries/typescript/packages/agent/src/llm/providers/openai-chat-completions.ts](libraries/typescript/packages/agent/src/llm/providers/openai-chat-completions.ts)
- [libraries/typescript/packages/agent/src/llm/providers/openai-responses.ts](libraries/typescript/packages/agent/src/llm/providers/openai-responses.ts)
- [libraries/typescript/packages/agent/src/llm/providers/openai-shared.ts](libraries/typescript/packages/agent/src/llm/providers/openai-shared.ts)
- [libraries/typescript/packages/agent/tests/agents/message_detection.test.ts](libraries/typescript/packages/agent/tests/agents/message_detection.test.ts)
- [libraries/typescript/packages/agent/tests/stream_events.test.ts](libraries/typescript/packages/agent/tests/stream_events.test.ts)
- [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts](libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts)
- [libraries/typescript/packages/agent/tsconfig.json](libraries/typescript/packages/agent/tsconfig.json)
- [libraries/typescript/packages/agent/tsup.config.ts](libraries/typescript/packages/agent/tsup.config.ts)
- [libraries/typescript/packages/client/src/sandbox.ts](libraries/typescript/packages/client/src/sandbox.ts)
- [libraries/typescript/packages/client/tsconfig.json](libraries/typescript/packages/client/tsconfig.json)
- [libraries/typescript/packages/client/tsup.config.ts](libraries/typescript/packages/client/tsup.config.ts)
- [libraries/typescript/packages/inspector/src/server/inspector-shell.ts](libraries/typescript/packages/inspector/src/server/inspector-shell.ts)
- [libraries/typescript/packages/inspector/tsup.server.ts](libraries/typescript/packages/inspector/tsup.server.ts)
- [libraries/typescript/packages/server/src/landing.ts](libraries/typescript/packages/server/src/landing.ts)

</details>



## Purpose and Scope

The TypeScript `MCPAgent` is a provider-neutral orchestration layer designed to connect Language Learning Models (LLMs) with Model Context Protocol (MCP) servers. It automates the reasoning loop, allowing models to discover tools, execute them via MCP JSON-RPC, and incorporate results back into the conversation context.

The agent supports both synchronous execution and advanced streaming patterns, including native integration with the Vercel AI SDK for real-time UI updates.

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:78-79](), [libraries/typescript/packages/agent/package.json:5-5]()

---

## Architecture and Data Flow

The `MCPAgent` sits between the application logic and the underlying communication transports. It utilizes a `NativeAdapter` to bridge MCP primitives (tools, resources, prompts) into a format understood by LLM drivers.

### System Entity Mapping

This diagram maps high-level system components to their specific TypeScript class implementations and file locations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"]
        SystemPrompt["System Prompt"]
    end

    subgraph "CodeEntitySpace_Logic"
        Agent["MCPAgent<br/>(src/agents/mcp_agent.ts)"]
        Driver["LlmDriver<br/>(src/llm/driver.ts)"]
        Adapter["NativeAdapter<br/>(src/adapters/native_adapter.ts)"]
        Runner["runNativeAgent<br/>(src/llm/native_runner.ts)"]
    end

    subgraph "CodeEntitySpace_Communication"
        Client["MCPClient<br/>(@mcp-use/client)"]
        Connector["BaseConnector<br/>(@mcp-use/client)"]
    end

    UserPrompt --> Agent
    Agent --> Driver
    Agent --> Adapter
    Driver --> Runner
    Adapter --> Client
    Client --> Connector
```

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:85-95](), [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:5-11]()

### Execution Flow: Tool Reasoning Loop

The following sequence illustrates how `MCPAgent.run()` orchestrates a tool call against a stdio-based MCP server.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Agent as "MCPAgent"
    participant Runner as "native_runner.ts"
    participant Client as "MCPClient"
    participant Server as "MCP Server (stdio)"

    App->>Agent: "run({ prompt })"
    Agent->>Client: "initialize() / listTools()"
    Client->>Server: "JSON-RPC (tools/list)"
    Server-->>Client: "[add_tool]"
    Agent->>Runner: "runNativeAgent()"
    Runner->>Agent: "callTool('add', {a:5, b:3})"
    Agent->>Client: "callTool('add', args)"
    Client->>Server: "JSON-RPC (tools/call)"
    Server-->>Client: "{ content: [{ text: '8' }] }"
    Client-->>Agent: "8"
    Agent->>Runner: "Resume with Observation"
    Runner-->>Agent: "Final Text Response"
    Agent-->>App: "The answer is 8"
```

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:316-335](), [libraries/typescript/packages/agent/src/llm/native_runner.ts:10-11](), [libraries/typescript/packages/agent/tests/servers/simple_server.ts:18-55]()

---

## Configuration and Initialization

### MCPAgentOptions

The agent can be initialized in **Simplified Mode** (using string identifiers) or **Explicit Mode** (passing pre-configured clients).

| Option | Type | Description |
| :--- | :--- | :--- |
| `llm` | `string | ProviderConfig` | LLM identifier (e.g., `openai/gpt-4o-mini`) or full config object. |
| `mcpServers` | `McpServersInput` | Dictionary of server configs (command/args) or array of connections. |
| `client` | `MCPClient` | (Explicit) An existing client instance. |
| `maxSteps` | `number` | Maximum tool-call iterations (default: 10). |
| `memoryEnabled` | `boolean` | Whether to persist `conversationMessages` between runs. |
| `autoInitialize` | `boolean` | If true, connects to servers on the first `run()`. |

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:122-184](), [libraries/typescript/packages/agent/src/agents/agent_options.ts:1-30]()

### Initialization Example (Simplified Mode)

In simplified mode, the agent automatically manages the `MCPClient` lifecycle.

```typescript
const agent = new MCPAgent({
  llm: "openai/gpt-4o-mini",
  mcpServers: {
    calculator: {
      command: "tsx",
      args: ["./server.ts"],
    },
  },
  maxSteps: 5,
});
```

**Sources:** [libraries/typescript/packages/agent/tests/docs/agent-quick-start.test.ts:20-29](), [libraries/typescript/packages/agent/examples/_shared.ts:24-33]()

---

## Interaction Patterns

### 1. Standard Execution (`run`)
Returns the final string result or a structured object if a Zod schema is provided.
- **Method:** `agent.run(options: RunOptions)`
- **Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:316-348]()

### 2. Step Streaming (`stream`)
Yields `AgentStep` objects containing the `action` (tool name/input) and the `observation` (tool output).
- **Method:** `agent.stream(options: RunOptions)`
- **Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:359-388](), [libraries/typescript/packages/agent/examples/advanced/stream_example.ts:26-32]()

### 3. Event Streaming (`streamEvents`)
Provides granular `LlmStreamEvent` objects (e.g., `text-delta`, `tool-call-start`, `tool-result`). This is the primary integration point for the **Vercel AI SDK**.
- **Method:** `agent.streamEvents(options: RunOptions)`
- **Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:398-430](), [libraries/typescript/packages/agent/examples/advanced/stream_example.ts:51-61]()

---

## Vercel AI SDK Integration

The `MCPAgent` is designed to be compatible with the Vercel AI SDK streaming patterns. This allows for seamless integration with frontend components that expect `ai` package stream formats.

```typescript
import { MCPAgent } from "@mcp-use/agent";
import { streamText } from "ai";

const agent = new MCPAgent({ llm: "anthropic/claude-3-5-sonnet-latest" });

// Example of bridging MCPAgent stream to AI SDK
const result = await agent.streamEvents({ prompt: "What time is it?" });
// The streamEvents output can be consumed by AI SDK UI hooks
```

**Sources:** [libraries/typescript/packages/agent/examples/frameworks/ai_sdk_example.ts:10-25](), [libraries/typescript/packages/agent/tests/ai_sdk_compatibility.test.ts:15-40]()

---

## Memory and Context Management

The `MCPAgent` maintains internal state in `conversationMessages`.

- **Persistence**: If `memoryEnabled` is true, subsequent calls to `run()` include previous assistant and user messages [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:150]().
- **Manual Control**: Use `agent.clearConversationHistory()` to reset the agent's memory [libraries/typescript/packages/agent/examples/basic/chat_example.ts:53-54]().
- **External History**: The `RunOptions` allow passing `externalHistory` to seed the conversation from a database or external state [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:72]().

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:109-115]()

---

## LLM Provider Drivers

The `MCPAgent` supports various LLM providers through a pluggable `LlmDriver` interface [libraries/typescript/packages/agent/src/llm/driver.ts:34-51](). This allows the agent to interact with different LLMs while maintaining a consistent API for tool orchestration.

### `ProviderConfig`

The `ProviderConfig` interface defines the common configuration options for LLM providers [libraries/typescript/packages/agent/src/llm/types.ts:10-20]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `provider` | `ProviderName` | The name of the LLM provider (e.g., "openai", "anthropic", "ollama", "openrouter"). |
| `model` | `string` | The specific model identifier (e.g., "gpt-4o-mini", "claude-3-5-sonnet-latest"). |
| `apiKey` | `string` | API key for authentication. |
| `baseUrl` | `string` | Custom base URL for the API endpoint. |
| `temperature` | `number` | Sampling temperature for generation. |
| `maxTokens` | `number` | Maximum number of tokens to generate. |
| `extraHeaders` | `Record<string, string>` | Additional HTTP headers to send with requests. |
| `credentials` | `RequestCredentials` | Credentials policy for fetch requests. |
| `reasoningEffort` | `"none" | "low" | "medium" | "high"` | Controls the verbosity of reasoning output (for providers that support it). |

**Sources:** [libraries/typescript/packages/agent/src/llm/types.ts:10-20](), [libraries/typescript/packages/agent/src/llm/provider_config.ts:1-20]()

### `LlmDriver` Interface

The `LlmDriver` interface defines the core methods for streaming and completing LLM interactions [libraries/typescript/packages/agent/src/llm/driver.ts:34-51]().

```typescript
interface LlmDriver {
  readonly managesToolLoop?: boolean;
  stream(
    params: LlmDriverStreamParams
  ): AsyncGenerator<LlmStreamEvent, void, unknown>;
  complete(params: LlmDriverCompleteParams): Promise<LlmDriverCompleteResult>;
  streamToolLoop?(
    params: ToolLoopParams
  ): AsyncGenerator<LlmStreamEvent, void, unknown>;
  runToolLoopNonStreaming?(params: ToolLoopParams): Promise<{
    content: string;
    toolCalls: {
      toolName: string;
      args: Record<string, unknown>;
      result: unknown;
    }[];
  }>;
}
```

**Sources:** [libraries/typescript/packages/agent/src/llm/driver.ts:34-51]()

### OpenAI Responses Driver

The `OpenAIResponsesDriver` is used for OpenAI-compatible models, including those accessed via OpenRouter that mimic OpenAI's API [libraries/typescript/packages/agent/src/llm/driver.ts:55-62](). This driver handles the specific message formats and streaming protocols used by OpenAI's chat completions API.

It processes messages, tool calls, and tool outputs, converting them to and from the OpenAI API format. For example, `toOpenAIMessages` [libraries/typescript/packages/agent/src/llm/providers/openai-chat-completions.ts:50-102]() converts `ProviderMessage` objects into the OpenAI message structure, including special handling for tool messages and image content.

The `streamChat` function [libraries/typescript/packages/agent/src/llm/providers/openai-chat-completions.ts:104-214]() handles SSE (Server-Sent Events) for streaming responses, parsing `text-delta` and `tool-call` events. It buffers tool call arguments to emit `tool-call-ready` events once complete.

**Sources:** [libraries/typescript/packages/agent/src/llm/driver.ts:55-62](), [libraries/typescript/packages/agent/src/llm/providers/openai-responses.ts:1-431](), [libraries/typescript/packages/agent/src/llm/providers/openai-chat-completions.ts:1-291]()

### RestLlmDriver

The `RestLlmDriver` is a generic driver for other LLM providers that use a REST API with SSE or NDJSON streaming [libraries/typescript/packages/agent/src/llm/driver.ts:67-92](). It uses the `streamChat` and `chat` functions from `src/llm/providers/index.js` to handle interactions.

**Sources:** [libraries/typescript/packages/agent/src/llm/driver.ts:67-92]()

---

## Token Usage and Cost Tracking

The agent tracks token usage across the conversation, including specialized handling for Anthropic cache tokens (`cache_read_input_tokens` and `cache_creation_input_tokens`).

- **Aggregation**: The `tokenUsage` survives aggregation and is visible in the raw-chat payload.
- **OpenAI vs Anthropic**: For OpenAI, cached tokens are reported inside `inputTokens`. For Anthropic, they are reported separately and added to the total usage to ensure accurate billing representation.

**Sources:** [libraries/typescript/packages/agent/CHANGELOG.md:7-8](), [libraries/typescript/packages/inspector/CHANGELOG.md:19-19]()

---

## Observability

The agent supports tracing and metadata tagging, which is often used with providers like Langfuse.

- **Metadata**: Set session-level attributes using `agent.setMetadata(metadata: Record<string, any>)` [libraries/typescript/packages/agent/examples/advanced/observability.ts:34-37]().
- **Tags**: Categorize runs using `agent.setTags(tags: string[])` [libraries/typescript/packages/agent/examples/advanced/observability.ts:38]().
- **Flushing**: Ensure all traces are sent before process exit using `await agent.flush()` [libraries/typescript/packages/agent/examples/advanced/observability.ts:46]().

**Sources:** [libraries/typescript/packages/agent/examples/advanced/observability.ts:27-46]()

---

## Telemetry

The `MCPAgent` integrates with a telemetry system to track agent execution. This helps in understanding usage patterns and performance.

- **`trackAgentExecution`**: This method is called in the `finally` block of `stream()` and `streamEvents()` to ensure execution data is always captured, regardless of success or failure [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts:211-223]().
- **Data Captured**: The telemetry event includes details such as the query, success status, tools used, execution time, and other relevant metadata [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts:211-223]().
- **Anonymized Telemetry**: Telemetry can be disabled by setting the `MCP_USE_ANONYMIZED_TELEMETRY` environment variable [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts:185]().

**Sources:** [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts:1-510]()

---

## Remote Execution

If an `agentId` is provided in the options, the `MCPAgent` switches to **Remote Mode**. In this mode, logic is delegated to a `RemoteAgent` instance which communicates with a hosted mcp-use agent service via API keys.

**Sources:** [libraries/typescript/packages/agent/src/agents/mcp_agent.ts:123-140](), [libraries/typescript/packages/agent/src/agents/remote.ts:1-20]()

---

# Page: MCPClient (TypeScript)

# MCPClient (TypeScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/packages/client/examples/browser/react/multi-server-example.tsx](libraries/typescript/packages/client/examples/browser/react/multi-server-example.tsx)
- [libraries/typescript/packages/client/examples/conformance/src/conformance-client-browser.ts](libraries/typescript/packages/client/examples/conformance/src/conformance-client-browser.ts)
- [libraries/typescript/packages/client/examples/conformance/src/conformance-client-node.ts](libraries/typescript/packages/client/examples/conformance/src/conformance-client-node.ts)
- [libraries/typescript/packages/client/examples/conformance/src/conformance-client-react.ts](libraries/typescript/packages/client/examples/conformance/src/conformance-client-react.ts)
- [libraries/typescript/packages/client/examples/conformance/src/conformance-shared.ts](libraries/typescript/packages/client/examples/conformance/src/conformance-shared.ts)
- [libraries/typescript/packages/client/examples/conformance/src/headless-oauth-provider.ts](libraries/typescript/packages/client/examples/conformance/src/headless-oauth-provider.ts)
- [libraries/typescript/packages/client/examples/conformance/src/oauth-retry-fetch.ts](libraries/typescript/packages/client/examples/conformance/src/oauth-retry-fetch.ts)
- [libraries/typescript/packages/client/examples/node/communication/capabilities-client.ts](libraries/typescript/packages/client/examples/node/communication/capabilities-client.ts)
- [libraries/typescript/packages/client/src/auth/browser.ts](libraries/typescript/packages/client/src/auth/browser.ts)
- [libraries/typescript/packages/client/src/core/config.ts](libraries/typescript/packages/client/src/core/config.ts)
- [libraries/typescript/packages/client/src/core/node.ts](libraries/typescript/packages/client/src/core/node.ts)
- [libraries/typescript/packages/client/src/core/session.ts](libraries/typescript/packages/client/src/core/session.ts)
- [libraries/typescript/packages/client/src/index-browser.ts](libraries/typescript/packages/client/src/index-browser.ts)
- [libraries/typescript/packages/client/src/index.ts](libraries/typescript/packages/client/src/index.ts)
- [libraries/typescript/packages/client/src/react/McpClientProvider.tsx](libraries/typescript/packages/client/src/react/McpClientProvider.tsx)
- [libraries/typescript/packages/client/src/react/index.ts](libraries/typescript/packages/client/src/react/index.ts)
- [libraries/typescript/packages/client/src/react/storage.ts](libraries/typescript/packages/client/src/react/storage.ts)
- [libraries/typescript/packages/client/src/react/types.ts](libraries/typescript/packages/client/src/react/types.ts)
- [libraries/typescript/packages/client/src/react/useMcp-helpers.ts](libraries/typescript/packages/client/src/react/useMcp-helpers.ts)
- [libraries/typescript/packages/client/src/react/useMcp.ts](libraries/typescript/packages/client/src/react/useMcp.ts)
- [libraries/typescript/packages/client/src/transport/http.ts](libraries/typescript/packages/client/src/transport/http.ts)
- [libraries/typescript/packages/client/tests/unit/auth/browser-provider-proxy-fetch.test.ts](libraries/typescript/packages/client/tests/unit/auth/browser-provider-proxy-fetch.test.ts)
- [libraries/typescript/packages/client/tests/unit/auth/browser-provider-static-client.test.ts](libraries/typescript/packages/client/tests/unit/auth/browser-provider-static-client.test.ts)
- [libraries/typescript/packages/client/tests/unit/client/callback-resolution.test.ts](libraries/typescript/packages/client/tests/unit/client/callback-resolution.test.ts)
- [libraries/typescript/packages/client/tests/unit/react/useMcp-connection-metadata.test.tsx](libraries/typescript/packages/client/tests/unit/react/useMcp-connection-metadata.test.tsx)
- [libraries/typescript/packages/client/tests/unit/react/useMcp-helpers.test.ts](libraries/typescript/packages/client/tests/unit/react/useMcp-helpers.test.ts)
- [libraries/typescript/packages/inspector/src/client/utils/__tests__/connectionUpdates.test.ts](libraries/typescript/packages/inspector/src/client/utils/__tests__/connectionUpdates.test.ts)
- [libraries/typescript/packages/inspector/src/client/utils/connectionUpdates.ts](libraries/typescript/packages/inspector/src/client/utils/connectionUpdates.ts)

</details>



## Purpose and Scope

`MCPClient` is the TypeScript client library for connecting to and interacting with MCP (Model Context Protocol) servers. It manages server connections, handles protocol communication, and provides interfaces for tool invocation, resource access, and prompt management. The library is built on top of the official `@modelcontextprotocol/client` SDK and supports automatic protocol negotiation between legacy (v1) and modern (v2) protocol eras [libraries/typescript/packages/client/src/index.ts:4-7]().

This document covers the Node.js implementation (`MCPClient`), the browser implementation (`BrowserMCPClient`), and the React integration layer (`useMcp`).

## Architecture Overview

### Client Types and Environments

The framework provides specialized clients for different runtimes. `MCPClient` is designed for Node.js, supporting local subprocesses (stdio) and code execution, while `BrowserMCPClient` is optimized for web environments using fetch-based transports.

**Client Hierarchy Diagram**
```mermaid
graph TB
    subgraph "Node.js Environment [libraries/typescript/packages/client/src/core/node.ts]"
        MCPClient["MCPClient"]
        StdioConnector["StdioConnector<br/>(spawn subprocess)"]
        HttpConnector["HttpConnector<br/>(SSE/Unified)"]
    end

    subgraph "Browser Environment [libraries/typescript/packages/client/src/core/browser.ts]"
        BrowserMCPClient["BrowserMCPClient"]
        BrowserTransport["StreamableHTTPClientTransport"]
    end

    subgraph "MCP Servers"
        LocalServer["Local MCP Server<br/>(stdio)"]
        RemoteServer["Remote MCP Server<br/>(HTTP/SSE)"]
    end

    MCPClient --> StdioConnector
    MCPClient --> HttpConnector

    BrowserMCPClient --> BrowserTransport

    StdioConnector --> LocalServer
    HttpConnector --> RemoteServer
    BrowserTransport --> RemoteServer
```
**Sources:** [libraries/typescript/packages/client/src/core/node.ts:187-198](), [libraries/typescript/packages/client/src/core/browser.ts:19-19](), [libraries/typescript/packages/client/src/index.ts:30-33]()

### Code Entity Mapping

The following diagram bridges the conceptual "Transport" to the specific classes and methods used in the codebase.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Public API"
        UseMcp["useMcp() [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]"]
        Client["MCPClient [libraries/typescript/packages/client/src/core/node.ts:187-198]"]
    end

    subgraph "Internal Logic"
        Session["MCPConnection [libraries/typescript/packages/client/src/core/session.ts:122-122]"]
        BaseClient["BaseMCPClient [libraries/typescript/packages/client/src/core/base.js]"]
    end

    subgraph "Connectors / Transports"
        Stdio["StdioConnector [libraries/typescript/packages/client/src/transport/stdio.ts]"]
        HTTP["HttpConnector [libraries/typescript/packages/client/src/transport/http.ts]"]
        BrowserHTTP["StreamableHTTPClientTransport [libraries/typescript/packages/client/src/transport/http.ts:6-6]"]
    end

    UseMcp -- "uses" --> BrowserHTTP
    Client -- "extends" --> BaseClient
    Client -- "creates" --> Session
    Session -- "uses" --> Stdio
    Session -- "uses" --> HTTP
```
**Sources:** [libraries/typescript/packages/client/src/core/node.ts:187-198](), [libraries/typescript/packages/client/src/react/useMcp.ts:125-125](), [libraries/typescript/packages/client/src/core/session.ts:122-122](), [libraries/typescript/packages/client/src/transport/http.ts:6-6]()

## Node.js Implementation: MCPClient

`MCPClient` in Node.js supports full protocol capabilities, including local process management and an advanced "Code Execution Mode".

### Initialization and Configuration

The `MCPClient` can be initialized with a configuration object or by loading a JSON configuration file via `loadConfigFile` [libraries/typescript/packages/client/src/core/node.ts:41-43]().

```typescript
import { MCPClient } from "@mcp-use/client";

// Basic initialization
const client = new MCPClient({
  onSampling: async (params) => {
    // Handle sampling requests from servers
    return { model: "gpt-4o", role: "assistant", content: { type: "text", text: "..." } };
  }
});

// Create a session for a specific server (stdio)
const session = await client.createSession('my-server', {
  command: 'node',
  args: ['server.js']
});
```
**Sources:** [libraries/typescript/packages/client/src/core/node.ts:122-155](), [libraries/typescript/packages/client/src/core/node.ts:202-205]()

### Code Execution Mode

Unique to the Node.js client is `codeMode`, which allows LLMs to execute generated code in a sandbox. It supports two built-in executors:
1.  **VM**: Local isolation using the `node:vm` module via `VMCodeExecutor` [libraries/typescript/packages/client/src/core/node.ts:19-19]().
2.  **E2B**: Secure remote cloud sandboxes via `E2BCodeExecutor` [libraries/typescript/packages/client/src/core/node.ts:18-18]().

**Sources:** [libraries/typescript/packages/client/src/core/node.ts:70-80](), [libraries/typescript/packages/client/src/core/node.ts:110-117](), [libraries/typescript/packages/client/src/core/node.ts:18-19]()

## Browser Implementation: BrowserMCPClient

`BrowserMCPClient` is a specialized version of the client that operates within browser constraints (no `stdio`, no direct file system access). It is the engine behind the `useMcp` React hook [libraries/typescript/packages/client/src/react/useMcp.ts:19-19]().

### Key Features
*   **Transport Support**: Primarily uses streamable HTTP transports for remote servers [libraries/typescript/packages/client/src/react/useMcp.ts:45-46]().
*   **Automatic Reconnection**: Configurable health checks and exponential backoff via `autoReconnect` [libraries/typescript/packages/client/src/react/types.ts:143-171]().
*   **Proxy Fallback**: Automatically routes requests through a proxy if direct connection fails (e.g., due to CORS), controlled by `autoProxyFallback` [libraries/typescript/packages/client/src/react/types.ts:112-119]().

**Sources:** [libraries/typescript/packages/client/src/react/types.ts:55-187](), [libraries/typescript/packages/client/src/react/useMcp.ts:19-19](), [libraries/typescript/packages/client/src/react/useMcp.ts:45-46]()

## React Integration: useMcp

The `useMcp` hook is the primary interface for web applications. It manages the lifecycle of a `BrowserMCPClient` and provides reactive state for tools, resources, and connection status.

### Hook State and Methods

| Entity | Description |
| :--- | :--- |
| `state` | Current connection status (`discovering`, `authenticating`, `pending_auth`, `ready`, `failed`) [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]() |
| `tools` | Array of available tools from the server [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]() |
| `resources` | Array of available resources [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]() |
| `callTool` | Function to execute a tool [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]() |
| `authenticate` | Triggers the OAuth flow if the server requires it [libraries/typescript/packages/client/src/react/types.ts:178-179]() |

**Sources:** [libraries/typescript/packages/client/src/react/useMcp.ts:125-125](), [libraries/typescript/packages/client/src/react/types.ts:177-181]()

### Authentication (OAuth)

The client supports full OAuth 2.0 flows, including Dynamic Client Registration (DCR) and pre-registered static clients. It manages pop-up windows via `runAuthPopup` [libraries/typescript/packages/client/src/react/useMcp.ts:13-17]() and stores tokens using `LocalStorageKVStore` [libraries/typescript/packages/client/src/auth/browser.ts:114-115]().

**OAuth Flow Diagram**
```mermaid
sequenceDiagram
    participant UI as "React UI"
    participant Hook as "useMcp Hook [libraries/typescript/packages/client/src/react/useMcp.ts:125-125]"
    participant Provider as "BrowserOAuthClientProvider [libraries/typescript/packages/client/src/auth/browser.ts:86-86]"
    participant Server as "MCP Server"

    Hook->>Server: Connect (HTTP)
    Server-->>Hook: 401 Unauthorized (WWW-Authenticate: OAuth)
    Hook-->>UI: State: pending_auth
    UI->>Hook: authenticate()
    Hook->>Provider: runAuthPopup() [libraries/typescript/packages/client/src/react/useMcp.ts:13-17]
    Provider->>Server: Authorize Request
    Note over Server: User logs in
    Server-->>Provider: Callback with Code
    Provider->>Server: Exchange Code for Token
    Hook->>Server: Connect with Bearer Token
    Server-->>Hook: 200 OK
    Hook-->>UI: State: ready
```
**Sources:** [libraries/typescript/packages/client/src/react/useMcp.ts:125-159](), [libraries/typescript/packages/client/src/auth/browser.ts:86-134](), [libraries/typescript/packages/client/src/react/useMcp.ts:13-17]()

## Multi-Server Management: McpClientProvider

For applications interacting with multiple servers, `McpClientProvider` manages a registry of connections and reactive state [libraries/typescript/packages/client/src/react/McpClientProvider.tsx:34-68]().

*   **Registry**: Add/remove servers by ID [libraries/typescript/packages/client/src/react/McpClientProvider.tsx:38-53]().
*   **Metadata**: Updates cached presentation metadata for managed servers [libraries/typescript/packages/client/src/react/McpClientProvider.tsx:54-58]().
*   **Persistence**: Integrates with a `StorageProvider` to save server lists and metadata [libraries/typescript/packages/client/src/react/McpClientProvider.tsx:66-67]().

**Sources:** [libraries/typescript/packages/client/src/react/McpClientProvider.tsx:34-68]()

## Summary of Configuration Options

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `url` | `string` | - | The /sse endpoint of the remote MCP server [libraries/typescript/packages/client/src/react/types.ts:56-57]() |
| `autoProxyFallback` | `boolean \| object` | `false` | Enable automatic proxy fallback on direct connection failure [libraries/typescript/packages/client/src/react/types.ts:112-119]() |
| `onSampling` | `Function` | - | Callback for LLM sampling requests [libraries/typescript/packages/client/src/core/node.ts:133-135]() |
| `onElicitation` | `Function` | - | Callback for user input requests (Elicitation) [libraries/typescript/packages/client/src/core/node.ts:145-147]() |
| `oauthProxyUrl` | `string` | - | Proxy URL used to route OAuth requests to bypass CORS [libraries/typescript/packages/client/src/react/types.ts:63-74]() |
| `preventAutoAuth` | `boolean` | `true` | Prevents automatic OAuth popup on initial connection [libraries/typescript/packages/client/src/react/types.ts:181-181]() |
| `useRedirectFlow` | `boolean` | `false` | Use full-page redirect for OAuth instead of popup [libraries/typescript/packages/client/src/react/types.ts:189-190]() |

**Sources:** [libraries/typescript/packages/client/src/react/types.ts:55-187](), [libraries/typescript/packages/client/src/core/node.ts:122-155]()

---

# Page: Creating MCP Servers (TypeScript)

# Creating MCP Servers (TypeScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/mount-mcp.ts](libraries/typescript/packages/server/src/mount-mcp.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/src/views/capabilities.ts](libraries/typescript/packages/server/src/views/capabilities.ts)
- [libraries/typescript/packages/server/src/views/constants.ts](libraries/typescript/packages/server/src/views/constants.ts)
- [libraries/typescript/packages/server/src/views/document.ts](libraries/typescript/packages/server/src/views/document.ts)
- [libraries/typescript/packages/server/src/views/index.ts](libraries/typescript/packages/server/src/views/index.ts)
- [libraries/typescript/packages/server/src/views/origin.ts](libraries/typescript/packages/server/src/views/origin.ts)
- [libraries/typescript/packages/server/src/views/register.ts](libraries/typescript/packages/server/src/views/register.ts)
- [libraries/typescript/packages/server/src/views/routes.ts](libraries/typescript/packages/server/src/views/routes.ts)
- [libraries/typescript/packages/server/src/views/types.ts](libraries/typescript/packages/server/src/views/types.ts)
- [libraries/typescript/packages/server/src/views/wire.ts](libraries/typescript/packages/server/src/views/wire.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



This guide covers how to build MCP servers using the `mcp-use` framework for TypeScript. It explains server initialization using the `MCPServer` class, defining tools, resources, and prompts, as well as advanced features like UI widget integration and multi-round elicitation.

## Purpose and Scope

The `mcp-use` TypeScript SDK provides a high-level framework built on top of the official Model Context Protocol SDK. It simplifies server creation by integrating the Hono web framework, providing automatic Zod-to-JSON-schema conversion, and supporting modern deployment targets like Edge Functions. [libraries/typescript/packages/server/src/index.ts:1-6](), [libraries/typescript/packages/server/src/server.ts:21-21]()

Key capabilities include:
- **Stateless Runtime**: Registrations are replayed into a fresh SDK server for each request, ensuring protocol compliance and scalability. [libraries/typescript/packages/server/src/server.ts:223-228](), [docs/typescript/server/index.mdx:24-24]()
- **Standard Schema Support**: Seamless integration with Zod 4 and other standard schemas for parameter validation and JSON Schema generation. [libraries/typescript/packages/server/src/index.ts:77-86]()
- **MCP Apps & Views**: Native support for interactive React components through the `view` property in tool definitions. [libraries/typescript/packages/server/src/server.ts:117-133](), [docs/typescript/server/index.mdx:52-55]()
- **Elicitation Engine**: Built-in support for `input_required` results, enabling multi-round-trip flows for user confirmation or sampling. [libraries/typescript/packages/server/src/index.ts:62-72]()

Sources: [docs/typescript/server/index.mdx:1-24](), [libraries/typescript/packages/server/src/index.ts:1-50](), [libraries/typescript/packages/server/src/server.ts:223-235]()

---

## Server Architecture and Data Flow

The `MCPServer` architecture bridges the gap between the Model Context Protocol and standard web technologies by wrapping the official SDK with [Hono](https://hono.dev/)-based HTTP endpoints and a Web-standard `Fetch` serving boundary. [libraries/typescript/packages/server/src/index.ts:1-6](), [libraries/typescript/packages/server/src/server.ts:21-21]()

### System Components Diagram
This diagram maps system components to their implementation entities in the codebase.

```mermaid
graph TB
    subgraph "Public API (Code Space)"
        MCPServer["MCPServer Class<br/>[server.ts]"]
        ToolFn["server.tool()<br/>[server.ts]"]
        ResFn["server.resource()<br/>[server.ts]"]
        PromptFn["server.prompt()<br/>[server.ts]"]
    end

    subgraph "Core Orchestration"
        HonoApp["Hono instance<br/>[server.ts]"]
        McpMount["createMcpMount()<br/>[mount-mcp.ts]"]
        SdkHandler["createMcpHandler<br/>(@modelcontextprotocol/server)"]
    end

    subgraph "Protocol Endpoints"
        McpRoute["POST /mcp<br/>[mount-mcp.ts]"]
        BrandingRoute["GET /_mcp-use/public/*<br/>[branding.ts]"]
        ViewRoute["GET /_mcp-use/views/*<br/>[views/index.ts]"]
    end

    MCPServer -->|manages| HonoApp
    HonoApp -->|uses| McpMount
    McpMount -->|wraps| SdkHandler
    McpMount -->|serves| McpRoute
    HonoApp -->|serves| BrandingRoute
    HonoApp -->|serves| ViewRoute
    
    ToolFn -->|registers in| MCPServer
    ResFn -->|registers in| MCPServer
    PromptFn -->|registers in| MCPServer
```
Sources: [libraries/typescript/packages/server/src/server.ts:21-47](), [libraries/typescript/packages/server/src/mount-mcp.ts:61-75](), [libraries/typescript/packages/server/src/index.ts:8-25]()

---

## Initializing the Server

The `MCPServer` class is the primary entry point. It requires a `BaseServerConfig` object containing identity and behavior metadata. [libraries/typescript/packages/server/src/config.ts:13-186]()

### Basic Configuration

```typescript
import { MCPServer } from "mcp-use";

const server = new MCPServer({
  name: "inventory-server",
  version: "1.0.0",
  description: "Look up products and inventory",
  basePath: "/mcp",
  logging: { level: "debug" }
});

export default server;
```
Sources: [docs/typescript/server/index.mdx:11-22](), [libraries/typescript/packages/server/src/config.ts:12-23]()

### Key Configuration Parameters
| Parameter | Description |
| :--- | :--- |
| `name` | Machine-readable identifier for implementation metadata. [libraries/typescript/packages/server/src/config.ts:14-14]() |
| `basePath` | Absolute URL pathname where the MCP endpoint is served (default: `/mcp`). [libraries/typescript/packages/server/src/config.ts:96-106]() |
| `icons` | Array of official SDK `Icon` shapes for branding. [libraries/typescript/packages/server/src/config.ts:75-75]() |
| `legacy` | Controls how non-envelope requests are handled (`stateless` or `reject`). [libraries/typescript/packages/server/src/config.ts:142-152]() |
| `logging` | Configuration for request summary and detail logging. [libraries/typescript/packages/server/src/config.ts:178-178](), [libraries/typescript/packages/server/src/logging.ts:43-57]() |

Sources: [libraries/typescript/packages/server/src/config.ts:12-186](), [libraries/typescript/packages/server/src/logging.ts:43-57]()

---

## Defining MCP Primitives

### Tools
Tools are executable model actions defined via `server.tool()`. They use `inputSchema` for validation and `outputSchema` to structure the result for the model and UI. [libraries/typescript/packages/server/src/server.ts:100-107](), [libraries/typescript/packages/server/tests/mcp-server.test.ts:84-108]()

```typescript
import { z } from "zod";

server.tool(
  {
    name: "get-weather",
    description: "Fetch weather for a city",
    inputSchema: z.object({
      city: z.string().describe("City name"),
    }),
    outputSchema: z.object({
      temp: z.number(),
      conditions: z.string(),
    }),
  },
  async ({ city }, ctx) => {
    const data = { temp: 22, conditions: "Sunny" };
    return {
      content: [{ type: "text", text: `It is ${data.temp}°C in ${city}` }],
      structuredContent: data,
    };
  }
);
```
Sources: [libraries/typescript/packages/server/tests/mcp-server.test.ts:83-107](), [docs/typescript/server/index.mdx:33-48]()

### Resources and Templates
Resources expose data via URIs. `resourceTemplate` allows for dynamic URI patterns using variable interpolation. [libraries/typescript/packages/server/src/resources.ts:88-91](), [libraries/typescript/packages/server/tests/mcp-server.test.ts:188-207]()

```typescript
server.resourceTemplate(
  {
    name: "user-profile",
    uriTemplate: "users://{id}/profile",
    mimeType: "application/json",
  },
  async (uri, params) => ({
    contents: [{
      uri: uri.href,
      mimeType: "application/json",
      text: JSON.stringify({ id: params.id, name: "John Doe" }),
    }],
  })
);
```
Sources: [libraries/typescript/packages/server/tests/mcp-server.test.ts:188-207]()

---

## Request Context and Client Metadata

Every callback receives a `RequestContext` which provides access to the originating HTTP request and client capabilities. [libraries/typescript/packages/server/src/context.ts:172-205]()

### RequestClientContext Interface
| Method | Description |
| :--- | :--- |
| `can(capability)` | Checks if the client supports a specific MCP capability (e.g., `sampling`). [libraries/typescript/packages/server/src/context.ts:71-71]() |
| `capabilities()` | Returns the full `ClientCapabilities` object. [libraries/typescript/packages/server/src/context.ts:84-84]() |
| `info()` | Returns implementation metadata like `name` and `version`. [libraries/typescript/packages/server/src/context.ts:113-113]() |
| `supportsViews()` | Returns true if the client can render MCP App views. [libraries/typescript/packages/server/src/context.ts:143-143]() |

Sources: [libraries/typescript/packages/server/src/context.ts:56-144]()

---

## UI Widgets and MCP Apps

To provide a rich UI, associate a tool with a named view. The view component (React) resides in the `views/` directory and accesses tool results via hooks. [docs/typescript/server/index.mdx:52-67]()

**Tool Registration with View:**
```typescript
server.tool({
  name: "show-inventory",
  view: { name: "inventory-grid" }, // Matches views/inventory-grid/view.tsx
  inputSchema: z.object({ category: z.string() }),
  outputSchema: z.array(z.object({ id: z.string(), stock: z.number() }))
}, async ({ category }) => {
  const items = await db.get(category);
  return { structuredContent: items };
});
```
Sources: [libraries/typescript/packages/server/tests/views.test.ts:99-130](), [docs/typescript/server/index.mdx:54-54]()

---

## Deployment and Transport

The server is designed to be transport-agnostic. While `server.listen()` is available for Node.js, the core logic is accessible via `server.fetch`. [libraries/typescript/packages/server/src/server.ts:31-32](), [docs/typescript/server/index.mdx:24-24]()

### Transport Flow Diagram

```mermaid
graph LR
    subgraph "External Request"
        Stdio["Stdio (CLI)"]
        HTTP["HTTP Fetch (Edge/Node)"]
    end

    subgraph "mcp-use Serving Boundary"
        FetchHandler["server.fetch()<br/>[server.ts]"]
        NodeListen["server.listen()<br/>[server.ts]"]
    end

    subgraph "Internal Logic"
        Mount["createMcpMount()<br/>[mount-mcp.ts]"]
        App["Hono App<br/>[server.ts]"]
    end

    Stdio --> FetchHandler
    HTTP --> FetchHandler
    NodeListen --> App
    FetchHandler --> App
    App --> Mount
```
Sources: [libraries/typescript/packages/server/src/server.ts:1-47](), [libraries/typescript/packages/server/src/mount-mcp.ts:1-60](), [libraries/typescript/packages/server/src/index.ts:1-25]()

- **Node.js**: Use `server.listen(port)` for a standalone server. [libraries/typescript/packages/server/src/server.ts:31-31]()
- **Edge/Fetch**: Export the `MCPServer` instance and use `server.fetch` in a standard Fetch handler. [libraries/typescript/packages/server/src/index.ts:1-6]()
- **Mounting**: Use `createMcpMount` to integrate an MCP endpoint into an existing Hono application. [libraries/typescript/packages/server/src/mount-mcp.ts:61-64]()

Sources: [libraries/typescript/packages/server/src/server.ts:1-47](), [libraries/typescript/packages/server/src/mount-mcp.ts:1-60]()

---

# Page: TypeScript Examples

# TypeScript Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/links.yml](.github/workflows/links.yml)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/v2/typescript/mcp-apps/generative-ui.mdx](docs/v2/typescript/mcp-apps/generative-ui.mdx)
- [docs/v2/typescript/server/skills.mdx](docs/v2/typescript/server/skills.mdx)
- [examples/README.md](examples/README.md)
- [libraries/typescript/packages/cli/src/skills/node-loader.ts](libraries/typescript/packages/cli/src/skills/node-loader.ts)
- [libraries/typescript/packages/cli/types/internal/skills-loader.d.ts](libraries/typescript/packages/cli/types/internal/skills-loader.d.ts)
- [libraries/typescript/packages/server/examples/conformance/src/index.ts](libraries/typescript/packages/server/examples/conformance/src/index.ts)
- [libraries/typescript/packages/server/examples/elicitation/README.md](libraries/typescript/packages/server/examples/elicitation/README.md)
- [libraries/typescript/packages/server/examples/elicitation/mcp-env.d.ts](libraries/typescript/packages/server/examples/elicitation/mcp-env.d.ts)
- [libraries/typescript/packages/server/examples/elicitation/package.json](libraries/typescript/packages/server/examples/elicitation/package.json)
- [libraries/typescript/packages/server/examples/elicitation/src/index.ts](libraries/typescript/packages/server/examples/elicitation/src/index.ts)
- [libraries/typescript/packages/server/examples/elicitation/tsconfig.json](libraries/typescript/packages/server/examples/elicitation/tsconfig.json)
- [libraries/typescript/packages/server/examples/views/README.md](libraries/typescript/packages/server/examples/views/README.md)
- [libraries/typescript/packages/server/examples/views/basic/src/index.ts](libraries/typescript/packages/server/examples/views/basic/src/index.ts)
- [libraries/typescript/packages/server/examples/views/excalidraw/README.md](libraries/typescript/packages/server/examples/views/excalidraw/README.md)
- [libraries/typescript/packages/server/examples/views/excalidraw/src/index.ts](libraries/typescript/packages/server/examples/views/excalidraw/src/index.ts)
- [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts](libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts)
- [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-operations.ts](libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-operations.ts)
- [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx](libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx)
- [libraries/typescript/packages/server/examples/views/generative-ui/README.md](libraries/typescript/packages/server/examples/views/generative-ui/README.md)
- [libraries/typescript/packages/server/examples/views/generative-ui/mcp-env.d.ts](libraries/typescript/packages/server/examples/views/generative-ui/mcp-env.d.ts)
- [libraries/typescript/packages/server/examples/views/generative-ui/package.json](libraries/typescript/packages/server/examples/views/generative-ui/package.json)
- [libraries/typescript/packages/server/examples/views/generative-ui/src/index.ts](libraries/typescript/packages/server/examples/views/generative-ui/src/index.ts)
- [libraries/typescript/packages/server/examples/views/generative-ui/tsconfig.json](libraries/typescript/packages/server/examples/views/generative-ui/tsconfig.json)
- [libraries/typescript/packages/server/examples/views/generative-ui/views/generative-ui/catalog.ts](libraries/typescript/packages/server/examples/views/generative-ui/views/generative-ui/catalog.ts)
- [libraries/typescript/packages/server/examples/views/property-search/src/index.ts](libraries/typescript/packages/server/examples/views/property-search/src/index.ts)
- [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx](libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx)
- [libraries/typescript/packages/server/tests/elicitation.test.ts](libraries/typescript/packages/server/tests/elicitation.test.ts)
- [libraries/typescript/packages/server/tests/excalidraw-edit-operations.test.ts](libraries/typescript/packages/server/tests/excalidraw-edit-operations.test.ts)
- [libraries/typescript/packages/server/tests/skills.test.ts](libraries/typescript/packages/server/tests/skills.test.ts)

</details>



This page provides annotated examples demonstrating common patterns for building MCP applications with the TypeScript SDK. Examples cover client usage, server creation, streaming, and advanced features like MCP Apps views, OAuth integration, and elicitation.

For detailed API documentation, see [MCPAgent (TypeScript)](./4.1), [MCPClient (TypeScript)](./4.2), and [Creating MCP Servers (TypeScript)](./4.3).

## Basic Client Examples

### Simple Agent with Single Server

The `MCPAgent` provides a high-level interface for connecting to MCP servers and executing tool-based reasoning.

```typescript
import { MCPAgent } from 'mcp-use'

// Initialize agent with an LLM and MCP server configuration
const agent = new MCPAgent({
  llm: 'openai/gpt-4o',
  mcpServers: {
    simple: {
      command: "tsx",
      args: ["./path/to/server.ts"],
    },
  },
  maxSteps: 10,
});

// Execute query
const result = await agent.run({
  prompt: "Use the add tool to calculate 5 + 3.",
});
console.log(result);
```

**Pattern Details:**
- `MCPAgent` handles the connection lifecycle of the specified `mcpServers` [libraries/typescript/packages/agent/tests/docs/agent-quick-start.test.ts:20-29]().
- `agent.run()` manages the loop of sending prompts to the LLM and executing requested tool calls [libraries/typescript/packages/agent/tests/docs/agent-quick-start.test.ts:39-41]().
- `maxSteps` prevents infinite loops in reasoning [libraries/typescript/packages/agent/tests/docs/agent-quick-start.test.ts:28-28]().

**Sources:** [libraries/typescript/packages/agent/tests/docs/agent-quick-start.test.ts:14-48](), [libraries/typescript/packages/agent/examples/_shared.ts:24-33]()

## Server Creation Examples

### MCP Apps Views (Interactive UI)

MCP Apps views allow servers to provide rich, interactive React interfaces. The following example demonstrates a property search application with a map and listing cards.

```typescript
import { MCPServer } from "mcp-use";
import { z } from "zod";

const server = new MCPServer({
  name: "property-search",
  version: "1.0.0",
});

server.tool(
  {
    name: "search-homes",
    description: "Search San Francisco homes",
    view: {
      name: "property-search", // References the React view component
      description: "Interactive map and property listings",
    },
  },
  async (args) => {
    // Logic to return initial data
    return {
      content: [{ type: "text", text: "Found 10 homes." }],
      structuredContent: { listings: [...] }
    };
  }
);
```

**Pattern Details:**
- **View Configuration**: The `view` property in `server.tool()` signals to the client that a specific UI component should be mounted [libraries/typescript/packages/server/examples/views/property-search/src/index.ts:13-14]().
- **In-Place Updates**: Instead of rendering new views, follow-up actions use "View Tools" via `useViewTool` to update the existing view state [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx:5-9]().
- **State Management**: The view can maintain local React state (filters, selection) while allowing the model to trigger updates [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx:189-199]().

**Sources:** [libraries/typescript/packages/server/examples/views/property-search/src/index.ts:1-170](), [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx:1-117]()

### Streaming Tool Input (Excalidraw)

For complex data like diagrams, `mcp-use` supports streaming partial tool inputs directly into a view for real-time visualization.

```typescript
export const createView = server.tool(
  {
    name: "create_view",
    view: {
      name: "excalidraw",
      csp: { resourceDomains: ["https://esm.sh"] },
    },
    inputSchema: z.object({
      elements: z.string().describe("JSON array of elements"),
    }),
  },
  async ({ elements }) => {
    // Terminal success logic
    return { structuredContent: { checkpointId: "..." } };
  }
);
```

**Pattern Details:**
- **Partial Parsing**: The React view uses `useToolContext` to access the pending `toolInput`. It uses a partial JSON parser to render elements as they arrive [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:75-90]().
- **Morphdom Diffing**: To ensure smooth animations during streaming, `morphdom` is used to diff and update the SVG without re-rendering the entire DOM [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:13-18]().
- **Checkpoints**: The server persists the state of the drawing in a `CheckpointStore` so it can be resumed or edited later [libraries/typescript/packages/server/examples/views/excalidraw/src/index.ts:184-185]().

**Sources:** [libraries/typescript/packages/server/examples/views/excalidraw/src/index.ts:58-84](), [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:1-58](), [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts:1-45]()

## Authentication and Elicitation

### OAuth with Supabase
The TypeScript SDK supports OAuth 2.1 integration, allowing servers to protect tools behind identity gates.

```typescript
// Mount consent routes for Supabase OAuth
export function createAuthHandler({
  supabaseUrl,
  publishableKey,
}: CreateAuthHandlerOptions): FetchHandler {
  return async (request) => {
    const url = new URL(request.url);
    if (url.pathname === "/auth/consent") {
       // Logic to fetch authorization details and render consent UI
       const { data } = await supabase.auth.oauth.getAuthorizationDetails(authorizationId);
       return new Response(renderConsentPage(data), { headers: { "content-type": "text/html" } });
    }
    // ...
  };
}
```
**Pattern Details:**
- **Consent UI**: The server hosts its own `/auth/consent` path to handle user approval redirects from Supabase [libraries/typescript/packages/server/examples/auth/supabase/src/auth-routes.ts:165-212]().
- **Session Management**: Uses `HttpOnly` cookies to store short-lived session tokens for the consent flow [libraries/typescript/packages/server/examples/auth/supabase/src/auth-routes.ts:93-100]().

**Sources:** [libraries/typescript/packages/server/examples/auth/supabase/src/auth-routes.ts:1-212](), [libraries/typescript/packages/server/examples/auth/supabase/README.md:1-68]()

### Multi-round Elicitation
Elicitation allows tools to pause execution and request user input or URL authorization.

```typescript
server.tool({ name: "deploy" }, async ({ environment }, ctx) => {
  const response = inputResponse(ctx.inputResponses, "confirm");
  
  if (response.kind === "missing") {
    return inputRequired({
      inputRequests: {
        confirm: inputRequired.elicit({
          message: `Deploy to ${environment}?`,
          requestedSchema: z.object({ confirm: z.boolean() }),
        }),
      },
    });
  }
  // Continue with deployment if confirmed
});
```
**Pattern Details:**
- **Stateless Retries**: The handler restarts from the top on every retry; `inputResponse` is used to inspect the current round's answers [libraries/typescript/packages/server/examples/elicitation/src/index.ts:44-47]().
- **Input Validation**: `acceptedContent` validates the user's response against the requested schema [libraries/typescript/packages/server/examples/elicitation/src/index.ts:63-67]().

**Sources:** [libraries/typescript/packages/server/examples/elicitation/src/index.ts:1-103](), [libraries/typescript/packages/server/tests/elicitation.test.ts:59-111]()

## Code-to-Natural-Language Mapping

The following diagrams illustrate how code entities map to user-visible behavior and system interactions.

### View-Tool Interaction Flow
This diagram shows how a user's natural language request maps to specific view tools in the Property Search example.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAsk["'Show me homes in SoMa under $2M'"]
        UIVisible["Map flies to SoMa, filters listings"]
    end

    subgraph "Code Entity Space (view.tsx)"
        ViewTool["useViewTool('search-in-view')"]
        Schema["searchInViewDefinition.inputSchema"]
        ReactState["setFilters(...)"]
        MapRef["mapRef.current.flyTo(...)"]
    end

    UserAsk --> Schema
    Schema --> ViewTool
    ViewTool --> ReactState
    ReactState --> MapRef
    MapRef --> UIVisible
```
**Sources:** [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx:59-95](), [libraries/typescript/packages/server/examples/views/property-search/views/property-search/view.tsx:189-199]()

### Excalidraw Streaming Pipeline
This diagram bridges the streaming JSON input to the visual drawing experience.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ModelStream["Model generates JSON elements string"]
        UserView["User sees drawing appearing live"]
    end

    subgraph "Code Entity Space"
        PartialParser["parsePartialElements()"]
        ToolCtx["useToolContext< 'create_view' >()"]
        MorphDom["morphdom(fromNode, toNode)"]
        SVGExport["exportToSvg(...)"]
    end

    ModelStream --> ToolCtx
    ToolCtx -- "pending toolInput" --> PartialParser
    PartialParser --> SVGExport
    SVGExport --> MorphDom
    MorphDom --> UserView
```
**Sources:** [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:75-90](), [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:13-18](), [libraries/typescript/packages/server/examples/views/excalidraw/README.md:10-11]()

## Example Directory Structure

The repository contains several focused examples categorized by functionality:

| Example | Path | Key Features |
| :--- | :--- | :--- |
| **Basic Server** | `examples/typescript/basic/` | Tool, static resource, and prompt implementation. |
| **Excalidraw** | `libraries/.../views/excalidraw/` | Streaming tool input, manual resize, and `app`-visibility tools. |
| **Property Search** | `libraries/.../views/property-search/` | Fullscreen mode, app-to-server calls, and `useViewTool` for in-place updates. |
| **Elicitation** | `libraries/.../elicitation/` | Multi-round typed forms and URL elicitation using `input_required`. |
| **Supabase Auth** | `libraries/.../auth/supabase/` | OAuth 2.1 resource server with custom consent UI routes. |
| **Agent Examples** | `libraries/typescript/packages/agent/examples/` | Native and LangChain MCP agents with chat patterns. |

**Sources:** [libraries/typescript/packages/server/examples/views/README.md:1-20](), [examples/README.md:59-95](), [libraries/typescript/packages/server/examples/elicitation/README.md:1-10]()

## Advanced Patterns

### Skills over MCP
Servers can ship "Agent Skills" (operating manuals) via automatic directory discovery.

- **Zero Config**: Creating a `skills/` directory next to the server enables the extension automatically [docs/v2/typescript/server/skills.mdx:18-22]().
- **`SKILL.md`**: Each skill requires a markdown file with frontmatter defining its metadata and description [docs/v2/typescript/server/skills.mdx:44-54]().
- **Resource Mapping**: Supporting assets (policies, templates) are exposed as MCP resources [docs/v2/typescript/server/skills.mdx:61-65]().

**Sources:** [docs/v2/typescript/server/skills.mdx:1-119](), [libraries/typescript/packages/server/examples/conformance/src/index.ts:1-97]()

### Manual Fullscreen Edits
In the Excalidraw example, when a user makes manual edits in fullscreen mode, the view reports these back to the model context.

- **`onEditorChange`**: Captures element changes and debounces the update [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts:159-162]().
- **`computeDiff`**: Generates a natural language summary of the changes (e.g., "Added: rectangle at (10,20)") [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts:48-51]().
- **`ModelContext`**: The view uses the `<ModelContext>` provider to inject this summary as extra context for the assistant [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/view.tsx:21-30]().

**Sources:** [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts:48-88](), [libraries/typescript/packages/server/examples/views/excalidraw/views/excalidraw/edit-context.ts:159-195]()

---

# Page: Tunnel Package

# Tunnel Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/packages/cli/src/bin/main.ts](libraries/typescript/packages/cli/src/bin/main.ts)
- [libraries/typescript/packages/cli/src/bin/start.ts](libraries/typescript/packages/cli/src/bin/start.ts)
- [libraries/typescript/packages/cli/src/cli/dev-api.ts](libraries/typescript/packages/cli/src/cli/dev-api.ts)
- [libraries/typescript/packages/cli/tests/bin-start.test.ts](libraries/typescript/packages/cli/tests/bin-start.test.ts)
- [libraries/typescript/packages/cli/tests/cli/dev-api.test.ts](libraries/typescript/packages/cli/tests/cli/dev-api.test.ts)
- [libraries/typescript/packages/tunnel/CHANGELOG.md](libraries/typescript/packages/tunnel/CHANGELOG.md)
- [libraries/typescript/packages/tunnel/package.json](libraries/typescript/packages/tunnel/package.json)
- [libraries/typescript/packages/tunnel/src/index.ts](libraries/typescript/packages/tunnel/src/index.ts)
- [libraries/typescript/packages/tunnel/tests/e2e.test.ts](libraries/typescript/packages/tunnel/tests/e2e.test.ts)
- [libraries/typescript/packages/tunnel/tests/relay-fixture.ts](libraries/typescript/packages/tunnel/tests/relay-fixture.ts)

</details>



The `@mcp-use/tunnel` package provides a WebSocket tunnel client designed to expose local MCP development servers publicly. This is particularly useful for testing and sharing local development instances without complex network configurations. The package offers a standalone CLI tool, `mcp-tunnel`, and is integrated directly into the `mcp-use dev --tunnel` and `mcp-use start --tunnel` commands, allowing developers to easily create public URLs for their local MCP servers.

The tunnel client connects directly to a relay server over WebSocket, eliminating the need for native binaries or subprocesses. It supports forwarding HTTP, streaming, MCP JSON-RPC, and public WebSocket traffic.

Sources:
- [libraries/typescript/packages/tunnel/package.json:1-57]()
- [libraries/typescript/packages/tunnel/CHANGELOG.md:1-41]()
- [libraries/typescript/packages/tunnel/src/index.ts:1-6]()

## Core Functionality

The `@mcp-use/tunnel` package facilitates the creation of secure, authenticated WebSocket tunnels. When a tunnel is initiated, it reserves a unique subdomain on the relay server and provides a public URL. All traffic directed to this public URL is then forwarded to the specified local port where the MCP server is running.

Key features include:
*   **Authenticated WebSocket Connection**: The client establishes an authenticated WebSocket connection to the relay server.
*   **HTTP/Streaming Forwarding**: It forwards standard HTTP requests and responses, including streaming data.
*   **MCP JSON-RPC Support**: Seamlessly handles MCP JSON-RPC communication.
*   **Public WebSocket Forwarding**: Allows public WebSocket connections to be proxied to local WebSocket servers.
*   **Host Header Management**: The `localHostHeader` option allows specifying the `Host` header presented to the local origin, while preserving the original public hostname in `X-Forwarded-Host` for host validation.

Sources:
- [libraries/typescript/packages/tunnel/CHANGELOG.md:19-23]()
- [libraries/typescript/packages/tunnel/CHANGELOG.md:38-41]()
- [libraries/typescript/packages/tunnel/src/index.ts:156-167]()
- [libraries/typescript/packages/tunnel/src/index.ts:171-181]()
- [libraries/typescript/packages/tunnel/src/index.ts:204-221]()
- [libraries/typescript/packages/tunnel/src/index.ts:223-239]()

### Tunnel Lifecycle

The tunnel lifecycle is managed by the `TunnelManager` interface [libraries/typescript/packages/tunnel/src/index.ts:134-154](). This interface defines methods for starting, stopping, and checking the status of a tunnel.

```typescript
interface TunnelManager {
  /**
   * Start or attach a tunnel targeting `port`.
   *
   * @param port - Bound local HTTP port to expose.
   * @returns The public origin and assigned tunnel identifier.
   */
  start(port: number): Promise<{
    /** Public origin the tunnel is reachable on. */
    url: string;
    /** Tunnel identifier assigned by the relay. */
    subdomain: string;
  }>;
  /** Stop the WebSocket relay and release its reservation. */
  stop(): Promise<void>;
  /** Current tunnel public origin URL, or `null` when inactive. */
  status(): {
    /** Public origin while the tunnel is active, `null` otherwise. */
    url: string | null;
  };
}
```

The `start` method initiates the tunnel, connecting to the relay server and reserving a subdomain. It returns the public URL and the assigned subdomain. The `stop` method gracefully closes the WebSocket connection and releases the reservation. The `status` method provides the current public URL if the tunnel is active.

Sources:
- [libraries/typescript/packages/tunnel/src/index.ts:134-154]()

### Tunnel State Management

The tunnel client persists its state to a local file, typically `.mcp-use/state/tunnel.json` [libraries/typescript/packages/tunnel/src/index.ts:49-59](). This file stores the last successfully assigned subdomain, a reservation token, the relay WebSocket URL, and the stable public URL. This allows the client to reattach to an existing tunnel after transient disconnects, ensuring a stable public URL.

```typescript
interface TunnelStateFile {
  /** Last successfully assigned tunnel identifier. */
  subdomain: string;
  /** Reservation authentication value. */
  token?: string;
  /** Relay WebSocket URL for reattaching after a transient disconnect. */
  connect_url?: string;
  /** Stable public URL for the reservation. */
  public_url?: string;
}
```

Sources:
- [libraries/typescript/packages/tunnel/src/index.ts:49-59]()

### Tunnel Relay Communication

The communication between the tunnel client and the relay server occurs over a WebSocket connection. The client sends control messages and data frames to the relay, and the relay forwards incoming public requests to the client.

**Control Messages**: These are JSON-encoded messages that manage the tunnel's state and request forwarding. Examples include `auth-required`, `ready`, `pong`, `request-start`, `request-end`, `cancel`, `websocket-open`, and `websocket-close` [libraries/typescript/packages/tunnel/src/index.ts:95-129]().

**Data Frames**: These are binary frames used for transmitting request and response bodies, as well as WebSocket messages. They include a `kind` byte, a `requestId` (UUID), and the actual payload [libraries/typescript/packages/tunnel/src/index.ts:223-239]().

The `tunnelApiBase` function [libraries/typescript/packages/tunnel/src/index.ts:39-47]() determines the base URL for the tunnel relay, defaulting to `https://api.tunnel.mcp-use.run` but allowing overrides via `MCP_USE_WS_RELAY` environment variable.

Sources:
- [libraries/typescript/packages/tunnel/src/index.ts:39-47]()
- [libraries/typescript/packages/tunnel/src/index.ts:95-129]()
- [libraries/typescript/packages/tunnel/src/index.ts:223-239]()

## `mcp-tunnel` CLI

The `@mcp-use/tunnel` package provides a standalone command-line interface, `mcp-tunnel`, which allows users to manually start and manage tunnels. This CLI is defined in `package.json` [libraries/typescript/packages/tunnel/package.json:29-30]().

```json
  "bin": {
    "mcp-tunnel": "./dist/bin.js"
  },
```

The `mcp-tunnel` CLI offers options to specify the local port, a desired subdomain, and the relay URL. By default, it sets the `localHostHeader` to `localhost` to prevent DNS-rebinding and host-validation issues on local servers [libraries/typescript/packages/tunnel/CHANGELOG.md:6-8]().

Sources:
- [libraries/typescript/packages/tunnel/package.json:29-30]()
- [libraries/typescript/packages/tunnel/CHANGELOG.md:6-8]()

## Integration with `mcp-use dev --tunnel` and `mcp-use start --tunnel`

The tunnel functionality is seamlessly integrated into the `mcp-use` CLI's `dev` and `start` commands via the `--tunnel` flag. This allows developers to easily expose their local MCP servers to the public during development or for production testing.

When `mcp-use dev --tunnel` or `mcp-use start --tunnel` is executed, the CLI:
1.  Starts the local MCP server.
2.  Initializes a `TunnelManager` instance [libraries/typescript/packages/cli/src/bin/start.ts:179-180]().
3.  Calls `tunnel.start(boundPort)` [libraries/typescript/packages/cli/src/bin/start.ts:188]() to establish the public tunnel.
4.  The `localHostHeader` is explicitly set to `"localhost"` to ensure compatibility with local server host validation, while the original public hostname is preserved in `X-Forwarded-Host` [libraries/typescript/packages/cli/src/bin/start.ts:181-186]().
5.  The public tunnel URL is then made available, often displayed in the console output.

The `createDevApiHandler` function [libraries/typescript/packages/cli/src/cli/dev-api.ts:52-98]() in the `mcp-use` CLI handles API routes related to the tunnel for the Inspector UI. This allows the Inspector to start and stop the tunnel, and retrieve its status.

Sources:
- [libraries/typescript/packages/cli/src/bin/start.ts:179-180]()
- [libraries/typescript/packages/cli/src/bin/start.ts:181-186]()
- [libraries/typescript/packages/cli/src/bin/start.ts:188]()
- [libraries/typescript/packages/cli/src/cli/dev-api.ts:52-98]()
- [libraries/typescript/packages/cli/src/bin/main.ts:99]()

### `mcp-use dev` Tunnel Flow

The `mcp-use dev` command, when invoked with `--tunnel`, uses the `createDevApiHandler` to manage the tunnel. This handler exposes endpoints for the Inspector UI to interact with the tunnel.

```mermaid
graph TD
    A[mcp-use dev --tunnel] --> B{Local MCP Server Starts}
    B --> C[createTunnelManager]
    C --> D[TunnelManager.start(localPort)]
    D --> E{Tunnel Established}
    E --> F[Public URL Available]
    F --> G[Inspector UI]
    G -- "GET /inspector/api/dev/info" --> H[createDevApiHandler]
    H -- "Returns tunnel status" --> G
    G -- "POST /inspector/api/dev/start-tunnel" --> H
    H -- "Calls TunnelManager.start()" --> D
    G -- "POST /inspector/api/dev/stop-tunnel" --> H
    H -- "Calls TunnelManager.stop()" --> I[Tunnel Stopped]
```

Sources:
- [libraries/typescript/packages/cli/src/cli/dev-api.ts:52-98]()
- [libraries/typescript/packages/cli/tests/cli/dev-api.test.ts:80-95]()
- [libraries/typescript/packages/cli/tests/cli/dev-api.test.ts:116-131]()

### `mcp-use start` Tunnel Flow

The `mcp-use start` command also supports the `--tunnel` flag, enabling public exposure of production builds. The `runStart` function [libraries/typescript/packages/cli/src/bin/start.ts:96-192]() handles the tunnel creation after the server has successfully bound to a port.

```mermaid
graph TD
    A[mcp-use start --tunnel] --> B{Load Production Build}
    B --> C[MCPServer.listen(port, host)]
    C --> D{Server Binds to localPort}
    D --> E[createTunnelManager]
    E --> F[TunnelManager.start(localPort)]
    F --> G{Tunnel Established}
    G --> H[Public URL Available]
    H -- "Traffic to public URL" --> I[Relay Server]
    I -- "Forwards to localPort" --> D
```

Sources:
- [libraries/typescript/packages/cli/src/bin/start.ts:96-192]()

## Implementation Details

The `@mcp-use/tunnel` package is implemented in TypeScript and leverages Node.js's `http` and `ws` modules for network communication.

### Key Classes and Interfaces

*   `TunnelManager` [libraries/typescript/packages/tunnel/src/index.ts:134-154](): The primary interface for controlling the tunnel lifecycle.
*   `TunnelStateFile` [libraries/typescript/packages/tunnel/src/index.ts:49-59](): Defines the structure of the persistent tunnel state file.
*   `RelayControlMessage` [libraries/typescript/packages/tunnel/src/index.ts:122-129](): Union type for JSON-encoded control messages exchanged with the relay.
*   `RequestStartMessage`, `RequestEndMessage`, `WebSocketOpenMessage`, `WebSocketCloseMessage` [libraries/typescript/packages/tunnel/src/index.ts:95-120](): Specific types of control messages.

### Data Flow

1.  **Tunnel Initialization**:
    *   `createTunnelManager(statePath, options)` [libraries/typescript/packages/tunnel/src/index.ts:960-960]() is called, which reads or creates the `tunnel.json` state file.
    *   If a `subdomain` and `token` are found in the state, it attempts to reattach to an existing tunnel.
    *   Otherwise, it requests a new tunnel reservation from the relay API (`/api/tunnels/request`).
    *   The relay responds with a `tunnel_id`, `token`, `connect_url` (WebSocket URL), and `public_url`.
    *   The client connects to the `connect_url` via WebSocket.
    *   Upon connection, the client sends an `auth` message with the `token`.
    *   The relay responds with `ready` if authentication is successful.
2.  **Request Forwarding (HTTP)**:
    *   A public HTTP request arrives at the relay's `public_url`.
    *   The relay sends a `request-start` control message to the client, including `requestId`, `method`, `path`, and `headers`.
    *   The client creates a local `http.ClientRequest` [libraries/typescript/packages/tunnel/src/index.ts:60-63]() to the local MCP server.
    *   The relay streams the request body to the client using `REQUEST_BODY_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:25]() binary frames.
    *   The client writes these frames to the local request.
    *   Once the local request receives a response, the client sends `RESPONSE_START` (not explicitly shown in provided code, but implied by `RESPONSE_BODY_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:26]()) and streams the local response body back to the relay using `RESPONSE_BODY_FRAME` binary frames.
    *   The relay then sends the response back to the public client.
3.  **Request Forwarding (WebSocket)**:
    *   A public WebSocket connection request arrives at the relay.
    *   The relay sends a `websocket-open` control message to the client.
    *   The client establishes a local WebSocket connection to the local MCP server.
    *   Public WebSocket messages are forwarded to the client using `PUBLIC_WEBSOCKET_TEXT_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:27]() or `PUBLIC_WEBSOCKET_BINARY_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:28]() frames.
    *   Local WebSocket messages are forwarded back to the relay using `LOCAL_WEBSOCKET_TEXT_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:29]() or `LOCAL_WEBSOCKET_BINARY_FRAME` [libraries/typescript/packages/tunnel/src/index.ts:30]() frames.

```mermaid
sequenceDiagram
    participant C as "Tunnel Client (@mcp-use/tunnel)"
    participant R as "Tunnel Relay Server"
    participant L as "Local MCP Server"
    participant P as "Public Client"

    C->>R: POST /api/tunnels/request (Reservation)
    R->>C: 201 OK + {tunnel_id, token, connect_url, public_url}
    C->>R: WebSocket CONNECT to connect_url
    R->>C: {type: "auth-required"}
    C->>R: {type: "auth", token: "..."}
    R->>C: {type: "ready", keepalive: true}
    activate C
    activate R

    P->>R: HTTP Request to public_url
    R->>C: {type: "request-start", requestId, method, path, headers}
    C->>L: HTTP Request to localPort
    R->>C: Binary Frame (REQUEST_BODY_FRAME, requestId, bodyChunk)
    C->>L: Write bodyChunk
    L->>C: HTTP Response
    C->>R: Binary Frame (RESPONSE_BODY_FRAME, requestId, responseBodyChunk)
    R->>P: HTTP Response

    P->>R: WebSocket Upgrade Request to public_url/socket
    R->>C: {type: "websocket-open", requestId, path, protocols}
    C->>L: WebSocket Upgrade Request to localPort/socket
    L->>C: WebSocket Open
    C->>R: {type: "ready", requestId}
    P->>R: WebSocket Message (Text/Binary)
    R->>C: Binary Frame (PUBLIC_WEBSOCKET_TEXT/BINARY_FRAME, requestId, message)
    C->>L: WebSocket Message (Text/Binary)
    L->>C: WebSocket Message (Text/Binary)
    C->>R: Binary Frame (LOCAL_WEBSOCKET_TEXT/BINARY_FRAME, requestId, message)
    R->>P: WebSocket Message (Text/Binary)
```

Sources:
- [libraries/typescript/packages/tunnel/src/index.ts:49-59]()
- [libraries/typescript/packages/tunnel/src/index.ts:60-63]()
- [libraries/typescript/packages/tunnel/src/index.ts:95-129]()
- [libraries/typescript/packages/tunnel/src/index.ts:25-30]()
- [libraries/typescript/packages/tunnel/src/index.ts:960-960]()
- [libraries/typescript/packages/tunnel/tests/relay-fixture.ts:100-117]()
- [libraries/typescript/packages/tunnel/tests/relay-fixture.ts:143-169]()
- [libraries/typescript/packages/tunnel/tests/relay-fixture.ts:192-206]()
- [libraries/typescript/packages/tunnel/tests/e2e.test.ts:152-161]()
- [libraries/typescript/packages/tunnel/tests/e2e.test.ts:190-195]()

### Error Handling and Reconnection

The tunnel client includes mechanisms for handling transient network issues and reattaching to existing tunnels. It uses a backoff strategy for respawning connections [libraries/typescript/packages/tunnel/src/index.ts:169-170]() and attempts to reattach multiple times [libraries/typescript/packages/tunnel/src/index.ts:20]().

Sources:
- [libraries/typescript/packages/tunnel/src/index.ts:20]()
- [libraries/typescript/packages/tunnel/src/index.ts:169-170]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/README.md](libraries/typescript/README.md)
- [libraries/typescript/packages/cli/README.md](libraries/typescript/packages/cli/README.md)
- [libraries/typescript/packages/cli/src/index.ts](libraries/typescript/packages/cli/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/README.md](libraries/typescript/packages/create-mcp-use-app/README.md)
- [libraries/typescript/packages/create-mcp-use-app/TESTING.md](libraries/typescript/packages/create-mcp-use-app/TESTING.md)
- [libraries/typescript/packages/create-mcp-use-app/src/index.ts](libraries/typescript/packages/create-mcp-use-app/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/test-cli.sh](libraries/typescript/packages/create-mcp-use-app/test-cli.sh)
- [libraries/typescript/packages/inspector/README.md](libraries/typescript/packages/inspector/README.md)

</details>



## Purpose and Scope

This document provides an overview of the development tools ecosystem for the `mcp-use` framework. These tools are designed to streamline the entire lifecycle of Model Context Protocol (MCP) development, from initial project scaffolding to real-time debugging and production deployment.

The ecosystem consists of four primary pillars:
1.  **MCP Inspector** — A web-based debugging interface for inspecting and testing MCP servers.
2.  **Build CLI (mcp-use)** — A unified command-line tool for building, running, and managing servers.
3.  **Project Scaffolding (create-mcp-use-app)** — A utility for generating new projects from optimized templates.
4.  **AI Coding Agent Skills** — Specialized guidance files that provide structured instructions for AI agents (Cursor, Claude Code, etc.) to build MCP-compliant servers.

For detailed documentation on each tool, see [MCP Inspector](#5.1), [Build CLI (mcp-use)](#5.2), [Project Scaffolding (create-mcp-use-app)](#5.3), and [AI Coding Agent Skills](#5.4).

## Tool Ecosystem Overview

The development tools form an integrated pipeline. The CLI acts as the orchestrator, managing the lifecycle of servers and providing access to the Inspector and scaffolding utilities.

### Package and Binary Mapping

| Package | Binary | Purpose | Auto-Integration |
| :--- | :--- | :--- | :--- |
| `@mcp-use/inspector` | `mcp-inspect` | Web debugger for MCP servers | Exported as `mcp-inspect` binary [libraries/typescript/packages/inspector/package.json:38-40]() |
| `@mcp-use/cli` | `mcp-use` | Build tool (dev/build/start) | Exported as `mcp-use` binary [libraries/typescript/packages/cli/package.json:22-24]() |
| `create-mcp-use-app` | `create-mcp-use-app` | Project scaffolding | Generates projects with one command [libraries/typescript/packages/create-mcp-use-app/package.json:28-30]() |

### System Architecture: Natural Language to Code Entity Space

The following diagram bridges conceptual developer intent with the specific code entities and binaries that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space (Developer Intent)"
        INIT["'Create a new MCP server'"]
        DEBUG["'Debug my tool outputs'"]
        DEPLOY["'Run with a public tunnel'"]
        SKILL["'Help my AI agent build this'"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        BIN_SCAFFOLD["create-mcp-use-app binary"]
        BIN_CLI["mcp-use binary"]
        BIN_INSPECT["mcp-inspect binary"]
        
        CMD_DEV["mcp-use dev"]
        CMD_START_TUNNEL["mcp-use start --tunnel"]
        
        SKILLS_DIR["skills/ directory"]
        SKILLS_LOADER["internal/skills-loader.ts"]
        
        INSPECTOR_CLIENT["@mcp-use/inspector/client"]
        INSPECTOR_SERVER["src/server/server.ts"]
    end
    
    INIT --> BIN_SCAFFOLD
    
    DEBUG --> BIN_INSPECT
    DEBUG --> CMD_DEV
    CMD_DEV --> BIN_CLI
    
    DEPLOY --> CMD_START_TUNNEL
    CMD_START_TUNNEL --> BIN_CLI
    
    SKILL --> SKILLS_DIR
    SKILLS_DIR --> SKILLS_LOADER
    SKILLS_LOADER --> BIN_CLI
```

**Sources:**
- [libraries/typescript/packages/cli/package.json:22-24]()
- [libraries/typescript/packages/inspector/package.json:38-40]()
- [libraries/typescript/packages/cli/package.json:30-33]()
- [libraries/typescript/packages/cli/CHANGELOG.md:98-100]()

## Tool Relationships and Data Flow

The development lifecycle moves from scaffolding to active development (with HMR and inspection) to production execution.

```mermaid
graph LR
    subgraph "Stage 1: Scaffolding"
        SCAFFOLD["create-mcp-use-app"]
    end
    
    subgraph "Stage 2: Development"
        CLI_DEV["mcp-use dev"]
        INSPECTOR["MCP Inspector"]
        HMR["Vite HMR"]
    end
    
    subgraph "Stage 3: Execution"
        CLI_START["mcp-use start"]
        CLI_TUNNEL["--tunnel"]
    end
    
    SCAFFOLD -->|Generates project| CLI_DEV
    CLI_DEV -->|Orchestrates| INSPECTOR
    CLI_DEV -->|Triggers| HMR
    INSPECTOR -->|Debugs server| CLI_START
    CLI_START -->|Exposes server| CLI_TUNNEL
```

**Sources:**
- [libraries/typescript/packages/cli/CHANGELOG.md:31-35]()
- [libraries/typescript/packages/cli/CHANGELOG.md:139-142]()
- [libraries/typescript/packages/create-mcp-use-app/package.json:2-5]()

## Component Overview

### MCP Inspector
The Inspector is a web-based tool for inspecting and debugging MCP servers. It allows developers to manually trigger tools, view resources, and test prompts.
*   **Exported Components**: Now exports connection settings forms and state hooks from `@mcp-use/inspector/client` for consumer integration [libraries/typescript/packages/inspector/CHANGELOG.md:7-8]().
*   **Protocol Support**: Surfaces protocol version selection in the connection form, supporting the transition between protocol generations [libraries/typescript/packages/inspector/CHANGELOG.md:48-49]().
*   **Session Management**: Provides unique IDs for chat sessions to support concurrent streaming and persistence [libraries/typescript/packages/inspector/CHANGELOG.md:20-21]().

For details, see [MCP Inspector](#5.1).

### Build CLI (`mcp-use`)
The CLI (`@mcp-use/cli`) is the primary interface for the framework's build pipeline and runtime management.
*   **Development Server**: `mcp-use dev` reconciles server and view changes as coherent project generations, using immutable view snapshots to prevent stale updates [libraries/typescript/packages/cli/CHANGELOG.md:109-110]().
*   **Tunneling**: Bundles an authenticated WebSocket tunnel client for `mcp-use dev/start --tunnel`, removing the need for native tunnel binaries [libraries/typescript/packages/cli/CHANGELOG.md:105-108]().
*   **Skills Integration**: Includes experimental support for automatic `skills/` discovery and development reloads [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().

For details, see [Build CLI (mcp-use)](#5.2).

### Project Scaffolding (`create-mcp-use-app`)
This utility bootstraps new MCP projects using curated templates. The `create-mcp-use-app` command is defined in [libraries/typescript/packages/create-mcp-use-app/src/index.ts:1-1149]().
*   **Canary Support**: Automatically installs canary SDK versions when the scaffold itself is a canary release [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:7-8]().
*   **Sanitization**: Handles project name sanitization, stripping leading underscores to ensure compatibility with npm package naming rules [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md:19-21]().
*   **Interactive Mode**: The CLI supports an interactive mode to prompt for project name, template, package manager, and skill installation [libraries/typescript/packages/create-mcp-use-app/README.md:83-98]().
*   **Template Options**: Allows specifying templates via `--template` flag, including GitHub repositories [libraries/typescript/packages/create-mcp-use-app/README.md:110-118]().

For details, see [Project Scaffolding (create-mcp-use-app)](#5.3).

### AI Coding Agent Skills
The framework provides "skills" located in the `skills/` directory that provide structured guidance for AI coding agents.
*   **Skills Loader**: The CLI contains a specialized `skills-loader` to bridge these markdown-based instructions into the MCP server environment [libraries/typescript/packages/cli/package.json:30-33]().
*   **Discovery**: Supports automatic discovery of skills in the project root, enabling AI agents to assist in building complex tool schemas and MCP Apps [libraries/typescript/packages/cli/CHANGELOG.md:98-100]().

For details, see [AI Coding Agent Skills](#5.4).

## Dependency and Build Integration

The tools share internal workspace dependencies and are built using `tsup` and `Vite`.

```mermaid
graph TD
    subgraph "Build Tooling"
        TSUP["tsup (Bundler)"]
        VITE["Vite (Frontend)"]
    end

    subgraph "Packages"
        PKG_CLI["@mcp-use/cli"]
        PKG_INSPECT["@mcp-use/inspector"]
        PKG_SERVER["mcp-use (Server)"]
    end

    PKG_CLI --> TSUP
    PKG_INSPECT --> VITE
    PKG_CLI -- "peerDependency" --> PKG_INSPECT
    PKG_SERVER -- "workspace:*" --> PKG_CLI
    PKG_SERVER -- "workspace:*" --> PKG_INSPECT
```

**Sources:**
- [libraries/typescript/packages/cli/package.json:52-61]()
- [libraries/typescript/packages/server/package.json:119-121]()
- [libraries/typescript/packages/inspector/package.json:185-189]()

---

# Page: MCP Inspector

# MCP Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/inspector/command-palette-empty.png](docs/images/inspector/command-palette-empty.png)
- [docs/images/inspector/command-palette-search.png](docs/images/inspector/command-palette-search.png)
- [docs/inspector/cli.mdx](docs/inspector/cli.mdx)
- [docs/inspector/command-palette.mdx](docs/inspector/command-palette.mdx)
- [docs/inspector/connection-settings.mdx](docs/inspector/connection-settings.mdx)
- [docs/inspector/keyboard-shortcuts.mdx](docs/inspector/keyboard-shortcuts.mdx)
- [docs/inspector/self-hosting.mdx](docs/inspector/self-hosting.mdx)
- [docs/typescript/client/usemcp.mdx](docs/typescript/client/usemcp.mdx)
- [libraries/typescript/packages/inspector/src/client/App.tsx](libraries/typescript/packages/inspector/src/client/App.tsx)
- [libraries/typescript/packages/inspector/src/client/components/ChatTab.tsx](libraries/typescript/packages/inspector/src/client/components/ChatTab.tsx)
- [libraries/typescript/packages/inspector/src/client/components/CommandPalette.tsx](libraries/typescript/packages/inspector/src/client/components/CommandPalette.tsx)
- [libraries/typescript/packages/inspector/src/client/components/InspectorDashboard.tsx](libraries/typescript/packages/inspector/src/client/components/InspectorDashboard.tsx)
- [libraries/typescript/packages/inspector/src/client/components/Layout.tsx](libraries/typescript/packages/inspector/src/client/components/Layout.tsx)
- [libraries/typescript/packages/inspector/src/client/components/LayoutContent.tsx](libraries/typescript/packages/inspector/src/client/components/LayoutContent.tsx)
- [libraries/typescript/packages/inspector/src/client/components/LayoutHeader.tsx](libraries/typescript/packages/inspector/src/client/components/LayoutHeader.tsx)
- [libraries/typescript/packages/inspector/src/client/components/MCPAppsDebugControls.tsx](libraries/typescript/packages/inspector/src/client/components/MCPAppsDebugControls.tsx)
- [libraries/typescript/packages/inspector/src/client/components/PromptsTab.tsx](libraries/typescript/packages/inspector/src/client/components/PromptsTab.tsx)
- [libraries/typescript/packages/inspector/src/client/components/ResourcesTab.tsx](libraries/typescript/packages/inspector/src/client/components/ResourcesTab.tsx)
- [libraries/typescript/packages/inspector/src/client/components/ServerDropdown.tsx](libraries/typescript/packages/inspector/src/client/components/ServerDropdown.tsx)
- [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessages.ts](libraries/typescript/packages/inspector/src/client/components/chat/useChatMessages.ts)
- [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessagesClientSide.ts](libraries/typescript/packages/inspector/src/client/components/chat/useChatMessagesClientSide.ts)
- [libraries/typescript/packages/inspector/src/client/components/elicitation/ElicitationRequestDisplay.tsx](libraries/typescript/packages/inspector/src/client/components/elicitation/ElicitationRequestDisplay.tsx)
- [libraries/typescript/packages/inspector/src/client/components/prompts/PromptResultDisplay.tsx](libraries/typescript/packages/inspector/src/client/components/prompts/PromptResultDisplay.tsx)
- [libraries/typescript/packages/inspector/src/client/components/resources/ResourceResultDisplay.tsx](libraries/typescript/packages/inspector/src/client/components/resources/ResourceResultDisplay.tsx)
- [libraries/typescript/packages/inspector/src/client/components/sampling/SamplingRequestDisplay.tsx](libraries/typescript/packages/inspector/src/client/components/sampling/SamplingRequestDisplay.tsx)
- [libraries/typescript/packages/inspector/src/client/components/sampling/useSamplingLLM.ts](libraries/typescript/packages/inspector/src/client/components/sampling/useSamplingLLM.ts)
- [libraries/typescript/packages/inspector/src/client/components/tools/ToolExecutionPanel.tsx](libraries/typescript/packages/inspector/src/client/components/tools/ToolExecutionPanel.tsx)
- [libraries/typescript/packages/inspector/src/client/components/tools/ToolInputForm.tsx](libraries/typescript/packages/inspector/src/client/components/tools/ToolInputForm.tsx)
- [libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts](libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts)
- [libraries/typescript/packages/inspector/src/client/hooks/usePropsLLM.ts](libraries/typescript/packages/inspector/src/client/hooks/usePropsLLM.ts)
- [libraries/typescript/packages/inspector/src/server/cli.ts](libraries/typescript/packages/inspector/src/server/cli.ts)
- [libraries/typescript/packages/inspector/src/server/index.ts](libraries/typescript/packages/inspector/src/server/index.ts)
- [libraries/typescript/packages/inspector/src/server/proxy-routes.ts](libraries/typescript/packages/inspector/src/server/proxy-routes.ts)
- [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts](libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts)
- [libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts](libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts)
- [libraries/typescript/packages/inspector/src/server/rate-limit.ts](libraries/typescript/packages/inspector/src/server/rate-limit.ts)
- [libraries/typescript/packages/inspector/src/server/rate-limiter-flexible.ts](libraries/typescript/packages/inspector/src/server/rate-limiter-flexible.ts)
- [libraries/typescript/packages/inspector/src/server/server.ts](libraries/typescript/packages/inspector/src/server/server.ts)
- [libraries/typescript/packages/inspector/src/server/static-assets.ts](libraries/typescript/packages/inspector/src/server/static-assets.ts)
- [libraries/typescript/packages/inspector/src/server/utils.ts](libraries/typescript/packages/inspector/src/server/utils.ts)
- [libraries/typescript/packages/inspector/tests/unit/mcp-proxy-security.test.ts](libraries/typescript/packages/inspector/tests/unit/mcp-proxy-security.test.ts)
- [libraries/typescript/packages/inspector/tests/unit/mount-inspector.test.ts](libraries/typescript/packages/inspector/tests/unit/mount-inspector.test.ts)
- [libraries/typescript/packages/inspector/tests/unit/rate-limit.test.ts](libraries/typescript/packages/inspector/tests/unit/rate-limit.test.ts)
- [libraries/typescript/packages/inspector/tests/unit/utils.test.ts](libraries/typescript/packages/inspector/tests/unit/utils.test.ts)

</details>



## Purpose and Scope

The MCP Inspector is a web-based debugging and testing tool for Model Context Protocol (MCP) servers. It provides an interactive interface for connecting to MCP servers, executing tools, browsing resources, managing prompts, and testing conversational flows with integrated LLMs. It is designed for developers to verify server behavior, debug widget rendering, and test agentic interactions in a controlled environment.

For information about building MCP servers that auto-mount the Inspector, see [Creating MCP Servers (TypeScript)](). For the command-line build tool that integrates with the Inspector during development, see [Build CLI (mcp-use)]().

---

## Overview

The Inspector is distributed as the `@mcp-use/inspector` package and can be accessed in three primary ways:

1.  **Online**: Hosted at `inspector.mcp-use.com`.
2.  **CLI**: Run locally via `npx @mcp-use/inspector` or `mcp-inspect` binary [libraries/typescript/packages/inspector/src/server/cli.ts:57-69]().
3.  **Auto-mounted**: Automatically available at the `/inspector` route on all servers built with `mcp-use/server`.

The tool supports all standard MCP transport protocols, including HTTP/SSE and WebSocket. It handles complex protocol negotiations and proxy fallbacks automatically via the `useMcpClient` hook [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:70-76]().

Sources: [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:70-76]()

---

## System Architecture

### Inspector Application Structure

The Inspector consists of a React frontend and a Hono-based backend. The backend handles proxying, OAuth coordination, and static file serving, while the frontend manages the MCP protocol state via `mcp-use/react`.

**Architecture: Logic Flow to Code Entities**
```mermaid
graph TB
    subgraph "Server Space (Hono)"
        CLI["CLI Entry<br/>src/server/cli.ts"]
        ProxyRoutes["registerInspectorProxyRoutes<br/>src/server/proxy-routes.ts"]
        Proxy["mountMcpProxy<br/>src/server/proxy/mcp-proxy.ts"]
        OAuthProxy["mountOAuthProxy<br/>src/server/proxy/oauth-proxy.ts"]
        StaticAssets["registerInspectorStaticAssets<br/>src/server/static-assets.ts"]
    end
    
    subgraph "Client Space (React)"
        App["App<br/>src/client/App.tsx"]
        Layout["Layout<br/>src/client/components/Layout.tsx"]
        McpClientProvider["McpClientProvider<br/>@mcp-use/client/react"]
        InspectorDashboard["InspectorDashboard<br/>src/client/components/InspectorDashboard.tsx"]
        
        subgraph "Feature Tabs"
            ToolsTab["ToolsTab<br/>src/client/components/ToolsTab.tsx"]
            ChatTab["ChatTab<br/>src/client/components/ChatTab.tsx"]
            ResourcesTab["ResourcesTab<br/>src/client/components/ResourcesTab.tsx"]
        end
    end

    CLI --> ProxyRoutes
    ProxyRoutes --> Proxy
    ProxyRoutes --> OAuthProxy
    App --> McpClientProvider
    McpClientProvider --> Layout
    Layout --> InspectorDashboard
    InspectorDashboard --> ToolsTab
    InspectorDashboard --> ChatTab
    InspectorDashboard --> ResourcesTab
```
**Sources:** [libraries/typescript/packages/inspector/src/server/cli.ts:79-106](), [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:129-137](), [libraries/typescript/packages/inspector/src/client/App.tsx:132-158](), [libraries/typescript/packages/inspector/src/client/components/LayoutContent.tsx:191-205]()

### Server Implementation

The server is built with **Hono** to ensure compatibility across Node.js and edge runtimes. It provides critical infrastructure for the web client:

*   **MCP Proxy**: Mounted via `mountMcpProxy` to bypass CORS issues. It reads the target URL from the `X-Target-URL` header and forwards requests, including support for Server-Sent Events (SSE) [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:87-97](), [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:180-202]().
*   **OAuth Proxy**: A "Backend for Frontend" (BFF) that handles OAuth registration, token exchange, and metadata lookups, ensuring sensitive operations happen server-side [libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts:4-10](), [libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts:110-123]().
*   **Static Assets**: Serves the bundled React application, utilizing gzip compression and rate limiting to protect the server [libraries/typescript/packages/inspector/src/server/static-assets.ts:39-60]().
*   **Rate Limiting**: Implements `RateLimiterMemory` to protect proxy and asset endpoints from abuse [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:132-147](), [libraries/typescript/packages/inspector/src/server/static-assets.ts:45-58]().

**Sources:** [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:129-147](), [libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts:110-130](), [libraries/typescript/packages/inspector/src/server/static-assets.ts:39-60]()

---

## Client Components and State

### Connection Management

The client application uses `McpClientProvider` to manage multiple concurrent MCP server connections. The `InspectorDashboard` serves as the primary interface for adding and monitoring these connections [libraries/typescript/packages/inspector/src/client/components/InspectorDashboard.tsx:92-96]().

**Connection Flow: User to Protocol**
```mermaid
sequenceDiagram
    participant User
    participant Dashboard as InspectorDashboard
    participant useAutoConnectHook as "useAutoConnect()"
    participant McpClientProviderComponent as "McpClientProvider"
    participant ProxyMiddleware as "mountMcpProxy()"
    participant RemoteMcpServer as "Remote MCP Server"

    User->>Dashboard: Input Server URL
    Dashboard->>McpClientProviderComponent: addServer(id, config)
    Note over useAutoConnectHook: Detects ?autoConnect= in URL
    useAutoConnectHook->>McpClientProviderComponent: addServer from URL param
    McpClientProviderComponent->>ProxyMiddleware: Request via X-Target-URL
    ProxyMiddleware->>RemoteMcpServer: Forwarded MCP Request
    RemoteMcpServer-->>ProxyMiddleware: MCP Response
    ProxyMiddleware-->>McpClientProviderComponent: capabilities / tools
    McpClientProviderComponent-->>Dashboard: State: "ready"
```
**Sources:** [libraries/typescript/packages/inspector/src/client/components/InspectorDashboard.tsx:160-193](), [libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts:141-153](), [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:190-202]()

The Inspector supports complex auto-connection logic via the `useAutoConnect` hook, which parses the `autoConnect` URL parameter. This parameter can be a simple URL string or a JSON-encoded `ConnectionConfig` object containing authentication tokens and custom headers [libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts:154-190]().

**Sources:** [libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts:22-38](), [libraries/typescript/packages/inspector/src/client/hooks/useAutoConnect.ts:154-207]()

### Layout and Navigation

The `Layout` component orchestrates the global UI state, including the sidebar, command palette, and tab navigation [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:66-76]().

*   **State Persistence**: Sidebar collapse state and RPC logger visibility are persisted to `localStorage` [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:134-150]().
*   **Embedded Mode**: The UI can be restricted via `embeddedConfig`, which controls visible tabs and forces specific server connections [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:154-176](), [libraries/typescript/packages/inspector/src/client/components/LayoutContent.tsx:143-156]().
*   **Telemetry**: The Inspector tracks session duration, tab navigation, and tool execution events [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:211-225]().

**Sources:** [libraries/typescript/packages/inspector/src/client/components/Layout.tsx:115-150](), [libraries/typescript/packages/inspector/src/client/components/LayoutHeader.tsx:60-66](), [libraries/typescript/packages/inspector/src/client/components/LayoutContent.tsx:81-90]()

---

## Chat and Agentic Interaction

The `ChatTab` provides a high-level interface for interacting with MCP servers using LLMs. It supports both client-side and server-side streaming [libraries/typescript/packages/inspector/src/client/components/ChatTab.tsx:93-125]().

*   **Client-Side Execution**: Uses `useChatMessagesClientSide` and the `MCPAgent` from `@mcp-use/agent` to execute tools directly from the browser [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessagesClientSide.ts:105-119]().
*   **Server-Side Streaming**: Uses `useChatMessages` to communicate with a backend chat API, supporting both standard SSE and Vercel AI SDK data-stream protocols [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessages.ts:89-107]().
*   **Tool Authorization**: Handles protocol-level OAuth and authorization requests, surfacing them as UI prompts to the user [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessagesClientSide.ts:137-140]().

**Sources:** [libraries/typescript/packages/inspector/src/client/components/ChatTab.tsx:159-192](), [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessagesClientSide.ts:168-204](), [libraries/typescript/packages/inspector/src/client/components/chat/useChatMessages.ts:153-187]()

---

## Security and Constraints

### Proxy Network Policy

The `mountMcpProxy` and `mountOAuthProxy` include safety checks to prevent SSRF (Server-Side Request Forgery). By default, loopback (localhost) targets are restricted in production environments unless explicitly allowed via `allowLoopback` options [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:67](), [libraries/typescript/packages/inspector/src/server/proxy/oauth-proxy.ts:62]().

### Rate Limiting

To prevent DoS attacks, the Inspector applies process-local limits:
*   **API Rate Limit**: Defaults to `INSPECTOR_API_RATE_LIMIT` for proxy and OAuth routes [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:132-137]().
*   **Asset Rate Limit**: Defaults to `INSPECTOR_ASSET_RATE_LIMIT` for static files [libraries/typescript/packages/inspector/src/server/static-assets.ts:45-48]().

**Sources:** [libraries/typescript/packages/inspector/src/server/proxy/mcp-proxy.ts:138-147](), [libraries/typescript/packages/inspector/src/server/static-assets.ts:49-58]()

---

# Page: Build CLI (mcp-use)

# Build CLI (mcp-use)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/api-reference/cli-reference.mdx](docs/typescript/api-reference/cli-reference.mdx)
- [docs/typescript/tooling/client-cli.mdx](docs/typescript/tooling/client-cli.mdx)
- [libraries/typescript/packages/cli/src/cli/dev.ts](libraries/typescript/packages/cli/src/cli/dev.ts)
- [libraries/typescript/packages/cli/src/cli/views.ts](libraries/typescript/packages/cli/src/cli/views.ts)
- [libraries/typescript/packages/cli/src/commands/client.ts](libraries/typescript/packages/cli/src/commands/client.ts)
- [libraries/typescript/packages/cli/src/commands/deploy.ts](libraries/typescript/packages/cli/src/commands/deploy.ts)
- [libraries/typescript/packages/cli/src/commands/servers.ts](libraries/typescript/packages/cli/src/commands/servers.ts)
- [libraries/typescript/packages/cli/src/commands/shared.ts](libraries/typescript/packages/cli/src/commands/shared.ts)
- [libraries/typescript/packages/cli/tests/cli/build.test.ts](libraries/typescript/packages/cli/tests/cli/build.test.ts)
- [libraries/typescript/packages/cli/tests/cli/dev.test.ts](libraries/typescript/packages/cli/tests/cli/dev.test.ts)
- [libraries/typescript/packages/cli/tests/commands/client.test.ts](libraries/typescript/packages/cli/tests/commands/client.test.ts)
- [libraries/typescript/packages/cli/tests/commands/deploy.test.ts](libraries/typescript/packages/cli/tests/commands/deploy.test.ts)
- [libraries/typescript/packages/cli/tests/commands/servers.test.ts](libraries/typescript/packages/cli/tests/commands/servers.test.ts)
- [libraries/typescript/packages/client/examples/_demo-servers/v2-http.ts](libraries/typescript/packages/client/examples/_demo-servers/v2-http.ts)
- [libraries/typescript/packages/client/examples/cli/CLI.md](libraries/typescript/packages/client/examples/cli/CLI.md)
- [libraries/typescript/packages/client/src/auth/flow.ts](libraries/typescript/packages/client/src/auth/flow.ts)
- [libraries/typescript/packages/client/tests/unit/auth/flow.test.ts](libraries/typescript/packages/client/tests/unit/auth/flow.test.ts)
- [libraries/typescript/packages/inspector/scripts/compress-app.mjs](libraries/typescript/packages/inspector/scripts/compress-app.mjs)
- [libraries/typescript/packages/inspector/scripts/verify-package.mjs](libraries/typescript/packages/inspector/scripts/verify-package.mjs)
- [libraries/typescript/packages/server/tests/budgets/cli-budget.test.ts](libraries/typescript/packages/server/tests/budgets/cli-budget.test.ts)

</details>



## Purpose and Scope

The `mcp-use` CLI (distributed via the `mcp-use` package and internally managed by `@mcp-use/cli`) is a unified command-line tool for managing the lifecycle of Model Context Protocol (MCP) applications. It provides commands for local development with hot-reloading, production building, and serving built MCP applications.

The CLI is designed to be dependency-light for the production `start` path, reaching for heavy dependencies like `Vite` only during `dev` or `build` commands via dynamic imports [libraries/typescript/packages/cli/src/cli/dev.ts:30-32]().

**Sources:** [libraries/typescript/packages/cli/src/index.ts:1-7](), [libraries/typescript/packages/cli/src/cli/dev.ts:1-18](), [docs/typescript/api-reference/cli-reference.mdx:7-10]()

## CLI Architecture

The CLI follows a "lazy-loading" architecture. The entry point `main` parses arguments using a custom, dependency-free parser [libraries/typescript/packages/cli/src/bin/args.ts:30-33]() and then dispatches to specific command modules using dynamic `import()` calls [libraries/typescript/packages/cli/src/bin/main.ts:88-108]().

### CLI System Overview
```mermaid
graph TB
    subgraph "CLI Entry [bin/main.ts]"
        Main["main() function"]
        Parser["parseArgs() [bin/args.ts]"]
    end

    subgraph "Development Subsystem"
        DevCmd["runDev() [cli/dev.ts]"]
        ViteServer["Vite Dev Server"]
        ModuleRunner["Vite Module Runner"]
        DevBus["InMemoryServerEventBus"]
    end

    subgraph "Build Subsystem"
        BuildCmd["runBuild() [cli/index.ts]"]
        ViteBuild["Vite Build (SSR + Client)"]
        Manifest["BuildManifest [.mcp-use/build]"]
    end

    subgraph "Production Subsystem"
        StartCmd["runStart() [bin/start.ts]"]
        ServerEntry["Built index.js"]
    end

    Main --> Parser
    Main -- "dynamic import" --> DevCmd
    Main -- "dynamic import" --> BuildCmd
    Main -- "dynamic import" --> StartCmd

    DevCmd --> ViteServer
    DevCmd --> ModuleRunner
    ViteServer --> DevBus

    BuildCmd --> ViteBuild
    ViteBuild --> Manifest

    StartCmd --> ServerEntry
```

**Sources:** [libraries/typescript/packages/cli/src/bin/main.ts:88-108](), [libraries/typescript/packages/cli/src/cli/dev.ts:1-18](), [libraries/typescript/packages/cli/src/bin/start.ts:1-7](), [libraries/typescript/packages/server/tests/budgets/cli-budget.test.ts:88-107]()

## Command Reference

### Development (`mcp-use dev`)

The `dev` command starts a long-lived process using a Vite dev server and the Vite Environment API. It handles server reloads by re-importing the entry point through a module runner and swapping the handler reference [libraries/typescript/packages/cli/src/cli/dev.ts:1-15]().

*   **Hot Reloading**: On file change, the entry is re-imported and the handler reference swapped. All handler generations share one `InMemoryServerEventBus` to invalidate tool, prompt, and resource lists for connected clients [libraries/typescript/packages/cli/src/cli/dev.ts:11-14]().
*   **Inspector**: Automatically loads and mounts the project-local `@mcp-use/inspector` package unless `--no-inspector` is provided [libraries/typescript/packages/cli/src/cli/dev.ts:190-194]().
*   **Tunneling**: Exposes the local server via a public URL using `@mcp-use/tunnel` when the `--tunnel` flag is set [libraries/typescript/packages/cli/src/cli/dev.ts:173-179]().
*   **Skill Discovery**: Discovers and primes AI coding agent skills from the project's `skills/` directory [libraries/typescript/packages/cli/src/cli/dev.ts:81-85]().

**Sources:** [libraries/typescript/packages/cli/src/cli/dev.ts:1-15](), [libraries/typescript/packages/cli/src/cli/dev.ts:132-194](), [docs/typescript/api-reference/cli-reference.mdx:65-111]()

### Build (`mcp-use build`)

The `build` command compiles the server and its associated views into the `.mcp-use/build/` directory [libraries/typescript/packages/cli/src/bin/start.ts:97-98]().

1.  **Server Build**: Bundles the user's source code into an ESM bundle, keeping external packages external [libraries/typescript/packages/cli/tests/cli/build.test.ts:187-191]().
2.  **View Build**: Bundles views into the build directory, supporting both external assets and inlined JavaScript/CSS [libraries/typescript/packages/cli/tests/cli/build.test.ts:74-94](), [docs/typescript/api-reference/cli-reference.mdx:151-152]().
3.  **Skill Embedding**: Embeds skills into the build so the server survives source removal [libraries/typescript/packages/cli/tests/cli/build.test.ts:97-108]().
4.  **Manifest Generation**: Emits a `manifest.json` containing the `entryPoint`, `buildId`, and view mapping [libraries/typescript/packages/cli/tests/cli/build.test.ts:174-181]().

**Sources:** [libraries/typescript/packages/cli/tests/cli/build.test.ts:1-20](), [docs/typescript/api-reference/cli-reference.mdx:133-160]()

### Start (`mcp-use start`)

The `start` command serves a production build with zero toolchain dependencies. It reads the `manifest.json`, imports the built entry, and calls `listen()` on the default-exported `MCPServer` instance [libraries/typescript/packages/cli/src/bin/start.ts:1-7]().

*   **Production Posture**: Sets `NODE_ENV=production` and loads project environment variables [libraries/typescript/packages/cli/src/bin/start.ts:125-127]().
*   **Inspector Integration**: Can mount the bundled Inspector on the production listener if `withInspector` is enabled [libraries/typescript/packages/cli/src/bin/start.ts:154-156]().

**Sources:** [libraries/typescript/packages/cli/src/bin/start.ts:1-15](), [libraries/typescript/packages/cli/src/bin/start.ts:96-146](), [libraries/typescript/packages/cli/tests/bin-start.test.ts:41-49]()

### Typecheck (`mcp-use typecheck`)

The `typecheck` command refreshes the managed `mcp-env.d.ts` declaration file for the discovered server entry and then runs the project's installed TypeScript compiler with the `--noEmit` flag. This ensures type safety for tools and views. Arguments after `--` are forwarded directly to TypeScript [docs/typescript/api-reference/cli-reference.mdx:113-129]().

**Sources:** [docs/typescript/api-reference/cli-reference.mdx:113-131]()

### Client (`mcp-use client`)

The `client` command family allows interaction with MCP servers from the command line. It supports connecting to servers, listing saved connections, removing connections, and performing operations like tool invocation, resource reading, and authentication.

*   **Connect**: `mcp-use client connect <name> <url>` saves a server connection. It supports specifying headers, disabling OAuth, setting authentication timeouts, and protocol versions [libraries/typescript/packages/cli/src/commands/client.ts:77-92](). URLs are redacted in output for security [libraries/typescript/packages/cli/tests/commands/client.test.ts:170-184]().
*   **List**: `mcp-use client list` displays all saved server connections [libraries/typescript/packages/cli/src/commands/client.ts:161-175]().
*   **Remove**: `mcp-use client remove <name>` deletes a saved server connection and its associated credentials [libraries/typescript/packages/cli/src/commands/client.ts:177-196]().
*   **Saved Server Commands**: Once connected, specific commands can be run against a named server, such as `mcp-use client <name> auth login` for OAuth authentication [libraries/typescript/packages/cli/src/commands/client.ts:199-217]().
*   **OAuth Flow**: The client CLI can initiate OAuth flows, opening a browser for user interaction if needed. It handles authorization responses and token exchanges [libraries/typescript/packages/client/src/auth/flow.ts:94-147]().

**Sources:** [docs/typescript/api-reference/cli-reference.mdx:25-28](), [libraries/typescript/packages/cli/src/commands/client.ts:45-75](), [libraries/typescript/packages/cli/src/commands/client.ts:77-159](), [libraries/typescript/packages/cli/src/commands/client.ts:161-175](), [libraries/typescript/packages/cli/src/commands/client.ts:177-196](), [libraries/typescript/packages/cli/src/commands/client.ts:199-217](), [libraries/typescript/packages/cli/tests/commands/client.test.ts:170-184](), [libraries/typescript/packages/client/src/auth/flow.ts:94-147]()

### Deploy (`mcp-use deploy`)

The `deploy` command facilitates deploying MCP servers to Manufact Cloud. It supports various source modes, including GitHub integration and managed source uploads.

*   **Source Modes**: Defaults to GitHub deployment, but can upload local source with `--no-github` [libraries/typescript/packages/cli/src/commands/deploy.ts:66-70]().
*   **Configuration**: Allows specifying organization, server name, branch, root directory, region, environment variables (via `--env` or `--env-file`), build/start commands, Dockerfile path, and GitHub watch paths [libraries/typescript/packages/cli/src/commands/deploy.ts:72-84]().
*   **Interactivity**: Supports interactive prompts for confirmations or can be run headlessly with `--yes` and `--json` flags [libraries/typescript/packages/cli/src/commands/deploy.ts:88-96]().
*   **Managed Archive**: For local source uploads, it creates a compressed archive, excluding common development artifacts like `.git`, `node_modules`, and build outputs, with a size limit of 80 MB [libraries/typescript/packages/cli/src/commands/deploy.ts:103-106]().

**Sources:** [docs/typescript/api-reference/cli-reference.mdx:21-24](), [libraries/typescript/packages/cli/src/commands/deploy.ts:60-119](), [libraries/typescript/packages/cli/src/commands/deploy.ts:175-209]()

### Servers (`mcp-use servers`)

The `servers` command family manages cloud servers and environment variables within Manufact Cloud.

*   **List**: `mcp-use servers list` lists all servers for the active organization [libraries/typescript/packages/cli/src/commands/servers.ts:86-103]().
*   **Get**: `mcp-use servers get <id-or-slug>` retrieves details for a specific server [libraries/typescript/packages/cli/src/commands/servers.ts:105-118]().
*   **Update**: `mcp-use servers update <id-or-slug>` modifies server metadata or build configuration, such as name, description, branch, and commands [libraries/typescript/packages/cli/src/commands/servers.ts:120-129]().
*   **Delete**: `mcp-use servers delete <id-or-slug>` removes a server [libraries/typescript/packages/cli/src/commands/servers.ts:75]().
*   **Environment Variables (`env`)**:
    *   `env list <server>`: Lists environment variable metadata (values are never returned) [libraries/typescript/packages/cli/src/commands/servers.ts:54]().
    *   `env set <server> <KEY=VALUE>`: Creates or updates an environment variable. Supports marking as secret and scoping to a branch [libraries/typescript/packages/cli/src/commands/servers.ts:55]().
    *   `env unset <server> <key>`: Deletes an environment variable [libraries/typescript/packages/cli/src/commands/servers.ts:56]().
*   **Output Safety**: Environment variable values are never returned in JSON or human-readable output, even when newly created or updated, to prevent accidental exposure [libraries/typescript/packages/cli/tests/commands/servers.test.ts:26-51]().

**Sources:** [docs/typescript/api-reference/cli-reference.mdx:21-24](), [libraries/typescript/packages/cli/src/commands/servers.ts:23-56](), [libraries/typescript/packages/cli/src/commands/servers.ts:60-84](), [libraries/typescript/packages/cli/src/commands/servers.ts:86-103](), [libraries/typescript/packages/cli/src/commands/servers.ts:105-118](), [libraries/typescript/packages/cli/src/commands/servers.ts:120-129](), [libraries/typescript/packages/cli/tests/commands/servers.test.ts:26-51]()

## Data Flow: View Discovery and Compilation

This diagram maps the natural language intent of "building views" to the internal code entities that handle discovery and the Vite plugin pipeline.

### View Compilation Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Discover["'Find my React views'"]
        Virtualize["'Turn them into JS modules'"]
        Manifest["'Map tools to assets'"]
    end

    subgraph "Code Entity Space"
        DiscFn["discoverViews() [cli/views.ts]"]
        Plugin["mcpUseViewsPlugin [cli/views-plugin.ts]"]
        VPrefix["VIRTUAL_VIEW_RESOLVED_PREFIX"]
        BuildFn["runBuild() [cli/index.ts]"]
        ManiType["ViewsManifest [views/types.ts]"]
    end

    Discover --> DiscFn
    DiscFn --> BuildFn
    BuildFn --> Plugin
    Plugin --> VPrefix
    BuildFn --> ManiType
```

**Sources:** [libraries/typescript/packages/cli/src/cli/views.ts:74-79](), [libraries/typescript/packages/cli/src/cli/views-plugin.ts:68-72](), [libraries/typescript/packages/cli/src/cli/index.ts:15-19]()

## Internal Data Flow: Request Handling in Dev Mode

In development mode, the CLI uses an atomically swappable handler to support reloads without dropping the HTTP connection.

### Dev Handler Swap Flow
```mermaid
sequenceDiagram
    participant OS as OS/Network
    participant Listener as HTTP Listener [dev.ts]
    participant Runner as ModuleRunner [Vite]
    participant Handler as WebHandler (Server Instance)
    participant Bus as ServerEventBus [InMemoryServerEventBus]

    OS->>Listener: HTTP Request
    Listener->>Handler: Forward to current ref
    Handler-->>Listener: Response
    Note over Runner,Handler: File Change Detected
    Runner->>Handler: Re-import entry
    Handler->>Bus: Invalidate tool/prompt lists
    Note over Listener: Swap Handler Ref
    OS->>Listener: Next HTTP Request
    Listener->>Handler: Forward to NEW ref
```

**Sources:** [libraries/typescript/packages/cli/src/cli/dev.ts:1-18](), [libraries/typescript/packages/cli/src/cli/dev.ts:87-125](), [libraries/typescript/packages/cli/src/cli/dev-api.ts:1-10]()

## Configuration and Workspace

The CLI uses a dedicated workspace directory `.mcp-use/` to manage build artifacts and state.

*   **`.mcp-use/build/`**: Contains the production-ready entry point and `manifest.json` [libraries/typescript/packages/cli/src/bin/start.ts:97-98]().
*   **`.mcp-use/state/tunnel.json`**: Stores tunnel reservation authentication and stable public URLs [libraries/typescript/packages/tunnel/src/index.ts:49-59](), [libraries/typescript/packages/cli/src/bin/start.ts:180-181]().
*   **`mcp-env.d.ts`**: Managed TypeScript declaration file providing type safety for tools and views, refreshed via `syncMcpEnvDeclaration` [libraries/typescript/packages/cli/src/cli/mcp-env-declaration.ts:66-66](), [docs/typescript/api-reference/cli-reference.mdx:115-131]().

**Sources:** [libraries/typescript/packages/cli/src/bin/start.ts:21-23](), [libraries/typescript/packages/tunnel/src/index.ts:49-59](), [libraries/typescript/packages/cli/src/cli/mcp-env-declaration.ts:66-66]()

---

# Page: Project Scaffolding (create-mcp-use-app)

# Project Scaffolding (create-mcp-use-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/README.md](libraries/typescript/README.md)
- [libraries/typescript/packages/cli/README.md](libraries/typescript/packages/cli/README.md)
- [libraries/typescript/packages/create-mcp-use-app/README.md](libraries/typescript/packages/create-mcp-use-app/README.md)
- [libraries/typescript/packages/create-mcp-use-app/TESTING.md](libraries/typescript/packages/create-mcp-use-app/TESTING.md)
- [libraries/typescript/packages/create-mcp-use-app/src/index.ts](libraries/typescript/packages/create-mcp-use-app/src/index.ts)
- [libraries/typescript/packages/create-mcp-use-app/src/templates/blank/package.json](libraries/typescript/packages/create-mcp-use-app/src/templates/blank/package.json)
- [libraries/typescript/packages/create-mcp-use-app/src/templates/mcp-apps/package.json](libraries/typescript/packages/create-mcp-use-app/src/templates/mcp-apps/package.json)
- [libraries/typescript/packages/create-mcp-use-app/test-cli.sh](libraries/typescript/packages/create-mcp-use-app/test-cli.sh)
- [libraries/typescript/packages/inspector/README.md](libraries/typescript/packages/inspector/README.md)

</details>



The `create-mcp-use-app` package is a CLI tool published on npm that generates TypeScript MCP server projects from predefined templates. The tool automates project setup by copying template directories, performing token replacement, and configuring build scripts for hot reloading and MCP Apps view support.

For building and deploying generated projects, see [Build CLI (mcp-use)](#5.2). For debugging, see [MCP Inspector](#5.1). For server creation APIs, see [Creating MCP Servers (TypeScript)](#4.3).

## Overview

The scaffolding tool provides several TypeScript templates, including `mcp-apps`, `mcp-ui`, and `blank`. Each template includes a complete project structure with an entry point (`index.ts`), configuration files, and pre-defined scripts for the `mcp-use` build system.

### Implementation Architecture

| Component | TypeScript Implementation (`create-mcp-use-app`) |
|-----------|-------------------------------------------------|
| **CLI Framework** | `parseArgs` from `node:util` [libraries/typescript/packages/create-mcp-use-app/src/index.ts:60-77]() |
| **Interactive Prompts** | Custom `promptText`, `promptSelect`, and `promptConfirm` [libraries/typescript/packages/create-mcp-use-app/src/index.ts:20-26]() |
| **File Operations** | Native `node:fs` (e.g., `cpSync`, `mkdirSync`, `mkdtempSync`) [libraries/typescript/packages/create-mcp-use-app/src/index.ts:4-14]() |
| **Package Management** | `spawn` for `npm`/`pnpm`/`bun` execution [libraries/typescript/packages/create-mcp-use-app/src/index.ts:107-136]() |
| **Skills Installation** | Git-based sparse checkout of `skills/mcp-apps-builder` [libraries/typescript/packages/create-mcp-use-app/src/index.ts:232-267]() |

**Sources:** [libraries/typescript/packages/create-mcp-use-app/src/index.ts:1-136](), [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:1-41]()

---

## Usage

Running without arguments triggers interactive mode, which prompts for the project name, template, package manager, and AI coding agent skills [libraries/typescript/packages/create-mcp-use-app/README.md:83-98]().

### CLI Options
```bash
npx create-mcp-use-app my-project [options]
```

| Option | Description |
|--------|-------------|
| `--template <t>` | Use a specific template (e.g., `mcp-apps`, `mcp-ui`, or a GitHub repo `owner/repo`) [libraries/typescript/packages/create-mcp-use-app/src/index.ts:63]() |
| `--install` | Automatically install dependencies (use `--no-install` to skip) [libraries/typescript/packages/create-mcp-use-app/src/index.ts:65]() |
| `--skills` | Install AI coding agent skills (Cursor/Claude Code) [libraries/typescript/packages/create-mcp-use-app/src/index.ts:66]() |
| `--sdk-version <v>` | Pin a specific `mcp-use` version [libraries/typescript/packages/create-mcp-use-app/src/index.ts:68]() |
| `--bun` / `--pnpm` / `--npm` | Force a specific package manager [libraries/typescript/packages/create-mcp-use-app/src/index.ts:69-71]() |

**Sources:** [libraries/typescript/packages/create-mcp-use-app/src/index.ts:60-105](), [libraries/typescript/packages/create-mcp-use-app/README.md:107-134]()

---

## Scaffolding Implementation Flow

The following diagram illustrates the sequence from CLI parsing to project generation.

```mermaid
graph TB
    "parseCli()[index.ts:56]" --> "detectPackageManager()[index.ts:138]"
    "detectPackageManager()[index.ts:138]" --> "deriveProjectInfo()[utils.ts:28]"
    "deriveProjectInfo()[utils.ts:28]" --> "installSkills()[index.ts:232]"
    "installSkills()[index.ts:232]" --> "runPackageManager()[index.ts:107]"
    "runPackageManager()[index.ts:107]" --> "sendInstallTelemetryEvent()[index.ts:188]"

    subgraph "Code Entity Mapping"
        "installSkills()[index.ts:232]" --- "git sparse-checkout"
        "SKILLS_SPARSE_PATH[skills-config.ts:2]" --- "skills/mcp-apps-builder"
        "SKILLS_AGENT_DIRS[skills-config.ts:3]" --- ".cursor, .claude, .agents"
    end
```
**Project Scaffolding Flow**

The tool detects the environment via `detectPackageManager` [libraries/typescript/packages/create-mcp-use-app/src/index.ts:138-152]() and updates the generated `package.json` using `updatePackageJson` to ensure correct `mcp-use` versioning [libraries/typescript/packages/create-mcp-use-app/src/utils.ts:31]().

**Sources:** [libraries/typescript/packages/create-mcp-use-app/src/index.ts:56-270](), [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:1-11]()

---

## Available Templates

### 1. MCP Apps Template (`mcp-apps`)
Focused on interactive MCP Apps with React view support.
- **Location:** `src/templates/mcp-apps` [libraries/typescript/packages/create-mcp-use-app/src/templates/mcp-apps/package.json:1-40]()
- **Structure:** Includes a `views/` directory for React components [libraries/typescript/packages/create-mcp-use-app/README.md:61-64]().
- **Dependencies:** Includes `react`, `react-dom`, and `zod` [libraries/typescript/packages/create-mcp-use-app/src/templates/mcp-apps/package.json:30-32]().

### 2. MCP Server Template (`mcp-server`)
Ideal for building standard MCP servers with tools and prompts.
- **Features:** Example `fetch-weather` tool and `review-code` prompt [libraries/typescript/packages/create-mcp-use-app/README.md:142-147]().

### 3. Blank Template (`blank`)
A minimal server with no pre-registered tools.
- **Dependencies:** Minimal setup with only `mcp-use`, `@types/node`, and `typescript` [libraries/typescript/packages/create-mcp-use-app/src/templates/blank/package.json:28-34]().

**Sources:** [libraries/typescript/packages/create-mcp-use-app/README.md:138-172](), [libraries/typescript/packages/create-mcp-use-app/src/templates/mcp-apps/package.json:1-40](), [libraries/typescript/packages/create-mcp-use-app/src/templates/blank/package.json:1-35]()

---

## AI Coding Agent Skills Integration

The `installSkills` function integrates the `mcp-apps-builder` skill into the new project [libraries/typescript/packages/create-mcp-use-app/src/index.ts:232](). This provides structured guidance for AI agents like Cursor or Claude Code.

```mermaid
graph LR
    subgraph "Skill Acquisition"
        Repo["SKILLS_REPO[skills-config.ts:1]"]
        Clone["git clone --sparse"]
        Repo --> Clone
    end

    subgraph "Project Distribution"
        Clone --> Cursor[".cursor/skills"]
        Clone --> Claude[".claude/skills"]
        Clone --> Agents[".agents/skills"]
    end

    subgraph "Skill Metadata"
        SkillPath["SKILLS_SPARSE_PATH[skills-config.ts:2]"]
        SkillPath --- "skills/mcp-apps-builder"
    end
```
**Skills Installation Logic**

1. **Clone:** Performs a sparse clone of the `mcp-use` repository using `getSkillsCloneArgs` [libraries/typescript/packages/create-mcp-use-app/src/index.ts:237-247]().
2. **Sparse Checkout:** Sets the path to `SKILLS_SPARSE_PATH` (`skills/mcp-apps-builder`) [libraries/typescript/packages/create-mcp-use-app/src/index.ts:249-256]().
3. **Distribution:** Copies the skill source into `.cursor`, `.claude`, and `.agents` (defined in `SKILLS_AGENT_DIRS`) directories within the new project [libraries/typescript/packages/create-mcp-use-app/src/index.ts:263-267]().

**Sources:** [libraries/typescript/packages/create-mcp-use-app/src/index.ts:232-270](), [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:1-41]()

---

## Version Resolution and NPM Tags

The CLI determines the appropriate `mcp-use` version and npm distribution tag based on its own package version.

- **Beta Logic:** If the CLI version includes `-beta.`, `getDefaultDistTag` returns `beta`, which directs the CLI to use the `beta` dist-tag and the `beta` branch for skills [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:5-11]().
- **Release Logic:** Stable versions use the `latest` tag and `main` branch [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:5-11]().
- **Telemetry:** Upon successful installation, `sendInstallTelemetryEvent` sends data to `https://add-skill.vercel.sh/t` to track usage of skills and agents [libraries/typescript/packages/create-mcp-use-app/src/index.ts:188-210]().

**Sources:** [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts:1-41](), [libraries/typescript/packages/create-mcp-use-app/src/index.ts:188-210](), [libraries/typescript/packages/create-mcp-use-app/test-cli.sh:15-21]()

---

# Page: AI Coding Agent Skills

# AI Coding Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [docs/v2/typescript/server/skills.mdx](docs/v2/typescript/server/skills.mdx)
- [examples/README.md](examples/README.md)
- [libraries/typescript/packages/cli/src/skills/node-loader.ts](libraries/typescript/packages/cli/src/skills/node-loader.ts)
- [libraries/typescript/packages/cli/types/internal/skills-loader.d.ts](libraries/typescript/packages/cli/types/internal/skills-loader.d.ts)
- [libraries/typescript/packages/create-mcp-use-app/src/__tests__/skills-config.test.ts](libraries/typescript/packages/create-mcp-use-app/src/__tests__/skills-config.test.ts)
- [libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts](libraries/typescript/packages/create-mcp-use-app/src/skills-config.ts)
- [libraries/typescript/packages/server/tests/skills.test.ts](libraries/typescript/packages/server/tests/skills.test.ts)
- [skills/chatgpt-app-builder/LICENSE.txt](skills/chatgpt-app-builder/LICENSE.txt)
- [skills/chatgpt-app-builder/SKILL.md](skills/chatgpt-app-builder/SKILL.md)
- [skills/mcp-apps-builder/LICENSE.txt](skills/mcp-apps-builder/LICENSE.txt)
- [skills/mcp-apps-builder/SKILL.md](skills/mcp-apps-builder/SKILL.md)
- [skills/mcp-builder/LICENSE.txt](skills/mcp-builder/LICENSE.txt)
- [skills/mcp-builder/SKILL.md](skills/mcp-builder/SKILL.md)
- [skills/openapi-to-mcp/SKILL.md](skills/openapi-to-mcp/SKILL.md)
- [skills/openapi-to-mcp/references/code-templates.md](skills/openapi-to-mcp/references/code-templates.md)

</details>



The `skills/` directory provides structured guidance and automation recipes for AI coding agents (such as Cursor, Claude Code, or GitHub Copilot) to build, modify, and deploy Model Context Protocol (MCP) applications using the `mcp-use` framework. These skills act as a bridge between natural language requirements and the specific technical patterns required for production-ready MCP servers [skills/mcp-apps-builder/SKILL.md:1-16]().

## Skill Architecture

The repository contains primary skill sets designed for specific development workflows, now updated for `mcp-use` v2 [skills/mcp-apps-builder/SKILL.md:6-9]().

| Skill | Primary Purpose |
| :--- | :--- |
| `mcp-apps-builder` | Build, modify, or migrate TypeScript MCP servers and interactive MCP Apps using v2 patterns like `views/` and `useToolContext` [skills/mcp-apps-builder/SKILL.md:2-4](). |
| `chatgpt-app-builder` | Specialized full-stack TypeScript patterns for ChatGPT Apps, including HMR and 1-line OAuth adapters [skills/chatgpt-app-builder/SKILL.md:2-13](). |
| `mcp-builder` | General purpose skill for building fully typed MCP servers with tools, resources, and prompts [skills/mcp-builder/SKILL.md:2-12](). |
| `openapi-to-mcp` | A recipe for converting REST APIs (OpenAPI/Swagger) into MCP toolsets with automated Zod schema mapping [skills/openapi-to-mcp/SKILL.md:2-10](). |

### Natural Language to Code Mapping
The following diagram illustrates how high-level user intents are mapped to specific framework entities and file structures by the AI coding agents.

**Intent Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a new MCP server'"]
        B["'Add a UI view for product search'"]
        C["'Expose my REST API to Claude'"]
        D["'Add OAuth to my tools'"]
    end

    subgraph "Code Entity Space"
        E["create-mcp-use-app CLI"]
        F["views/product-search/view.tsx"]
        G["SwaggerParser + schemaToZod()"]
        H["mcp-use/oauth adapters"]
    end

    A -->|"Triggers"| E
    B -->|"Implements"| F
    C -->|"Executes"| G
    D -->|"Configures"| H

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
Sources: [skills/mcp-apps-builder/SKILL.md:10-24](), [skills/openapi-to-mcp/SKILL.md:22-35](), [skills/mcp-apps-builder/SKILL.md:15-19]().

---

## The OpenAPI-to-MCP Pipeline

The `openapi-to-mcp` skill automates the ingestion of API specifications. It follows a strict "spec-as-source-of-truth" philosophy where tool names and descriptions are derived directly from the document [skills/openapi-to-mcp/SKILL.md:12-20]().

### Data Flow: Spec to Tool
This diagram shows the technical transformation of an OpenAPI operation into an `MCPServer.tool()` definition.

**OpenAPI Transformation Flow**
```mermaid
graph LR
    subgraph "Ingestion"
        Spec["openapi.yaml"] --> Parser["SwaggerParser.dereference"]
        Parser --> Deref["openapi.dereferenced.json"]
    end

    subgraph "Mapping Logic"
        Deref --> ID["deriveOperationId()"]
        Deref --> Zod["schemaToZod()"]
    end

    subgraph "Implementation"
        ID --> ToolName["toolName (snake_case)"]
        Zod --> ToolSchema["z.object({...})"]
        ToolName --> Server["server.tool()"]
        ToolSchema --> Server
    end
```
Sources: [skills/openapi-to-mcp/references/code-templates.md:82-170](), [skills/openapi-to-mcp/references/code-templates.md:63-80](), [skills/openapi-to-mcp/SKILL.md:36-56]().

### Key Implementation Components
1.  **`scripts/load-spec.ts`**: Uses `@apidevtools/swagger-parser` to resolve all `$ref` pointers into a single flat JSON file [skills/openapi-to-mcp/references/code-templates.md:63-80]().
2.  **`src/operations.ts`**: Normalizes OpenAPI methods and paths into valid `snake_case` tool names via `toSnakeCase()` [skills/openapi-to-mcp/references/code-templates.md:109-116]().
3.  **`src/schema.ts`**: A recursive converter `schemaToZod()` that maps OpenAPI types (string, integer, oneOf, etc.) to `Zod` schemas [skills/openapi-to-mcp/references/code-templates.md:172-209]().
4.  **`src/auth.ts`**: Injects security headers (API Keys, Bearer tokens) into outgoing requests based on `process.env` [skills/openapi-to-mcp/references/code-templates.md:41-57]().

---

## Core Server Foundations (v2)

The skills enforce native v2 invariants, such as importing from `mcp-use` and exporting tool references for type safety [skills/mcp-apps-builder/SKILL.md:27-33]().

### Server Structure
When an AI agent scaffolds a project using `create-mcp-use-app`, it configures an `MCPServer` instance. In v2, every statically declared tool should be assigned to an exported constant to enable view typing [skills/mcp-apps-builder/SKILL.md:31]().

```typescript
import { MCPServer } from "mcp-use";
import { z } from "zod";

const server = new MCPServer({ name: "inventory", version: "1.0.0" });

export const lookupInventory = server.tool(
  {
    name: "lookup-inventory",
    description: "Return available inventory for one SKU",
    inputSchema: z.object({ sku: z.string() }),
    outputSchema: z.object({ sku: z.string(), available: z.number().int() }),
  },
  async ({ sku }) => {
    const data = { sku, available: 10 };
    return {
      content: [{ type: "text", text: JSON.stringify(data) }],
      structuredContent: data,
    };
  },
);

export default server;
```
Sources: [skills/mcp-apps-builder/SKILL.md:27-33]().

---

## Visual UI with Views

The `mcp-apps-builder` skill provides guidance on building interactive React views that pair with MCP tools using the `views/` directory structure [skills/mcp-apps-builder/SKILL.md:30]().

### View Lifecycle and Data Flow
This diagram tracks how data moves from a tool execution to a rendered React component in v2.

**View Data Flow**
```mermaid
graph TD
    subgraph "Server Side (index.ts)"
        T["server.tool()"] --> SC["structuredContent"]
        T --> V["view: { name: 'product' }"]
    end

    subgraph "Client Side (views/product/view.tsx)"
        SC --> UTC["useToolContext<'lookup-inventory'>()"]
        UTC --> S["status check"]
        S -->|"ready"| R["Render Component"]
    end

    subgraph "Interactivity"
        R --> CHT["useCallTool()"]
        CHT -->|"Triggers"| T
    end
```
Sources: [skills/mcp-apps-builder/SKILL.md:28-30]().

### Key View Hooks
*   **`useToolContext<ToolName>()`**: Accesses the `toolOutput` (from `structuredContent`) and status of the tool call [skills/mcp-apps-builder/SKILL.md:28-29]().
*   **`useCallTool(toolName)`**: Triggers other tools from within the View [skills/mcp-apps-builder/SKILL.md:27]().
*   **`useViewState()`**: Manages internal View state for JSON-serializable model context [skills/mcp-apps-builder/SKILL.md:32]().

---

## Skills Over MCP

MCP servers can ship their own "operating manuals" as skills. The framework supports zero-configuration discovery of a `skills/` directory next to the server project [docs/v2/typescript/server/skills.mdx:18-21]().

### Discovery Mechanism
*   **Automatic Discovery**: Enabled if a `skills/` directory exists [docs/v2/typescript/server/skills.mdx:20-31]().
*   **Protocol Endpoints**: The SDK exposes `skills/list` and `skills/get` for hosts to retrieve the catalog and `SKILL.md` files [docs/v2/typescript/server/skills.mdx:91-98]().
*   **Verification**: The `mcp-use dev` command revalidates skills on reload, while `mcp-use build` enforces a strict validated snapshot for production [docs/v2/typescript/server/skills.mdx:102-113]().

Sources:
* [skills/mcp-apps-builder/SKILL.md]()
* [skills/chatgpt-app-builder/SKILL.md]()
* [skills/mcp-builder/SKILL.md]()
* [skills/openapi-to-mcp/SKILL.md]()
* [skills/openapi-to-mcp/references/code-templates.md]()
* [docs/v2/typescript/server/skills.mdx]()

---

# Page: MCP Protocol Concepts

# MCP Protocol Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>





The Model Context Protocol (MCP) is a standardized protocol for communication between AI applications and context providers. It defines a set of protocol primitives that enable structured, bidirectional communication between clients (typically AI agents) and servers (context/tool providers).

This page provides a conceptual overview of the MCP protocol and its fundamental building blocks. MCP is language-agnostic and the protocol is implemented consistently across both the Python and TypeScript versions of `mcp-use`.

## Core Protocol Primitives

MCP defines five primary primitive types:

- **Tools** - Executable functions with validated schemas that the model decides to call.
- **Resources** - Read-only data sources accessible via URIs (`file://`, `config://`) that the application fetches.
- **Prompts** - Reusable message templates and slash commands for user interactions.
- **Sampling** - Server-initiated LLM requests where a server asks the client to query an LLM.
- **Transport Protocols** - Communication channels including `stdio`, `streamable-http`, `SSE`, and `WebSocket`.

Additionally, the TypeScript implementation extends MCP with:

- **UI Widgets** - Interactive React components (MCP Apps) served alongside MCP tools for interactive UI in hosts like Claude or ChatGPT.

For detailed implementation examples, see the child pages: [Tools](#6.1), [Resources](#6.2), [Prompts](#6.3), [Transport Protocols](#6.4), and [UI Widgets and MCP-UI](#6.5).

Sources: [docs/docs.json:64-71](), [docs/docs.json:149-156]()

## Protocol Architecture

MCP follows a client-server architecture with three primary roles: the **Host** (the AI app), the **Client** (runs inside the host), and the **Server** (exposes capabilities). The protocol uses JSON-RPC 2.0 as its message format.

**MCP Protocol Architecture**
```mermaid
graph TB
    subgraph "Host Application Space"
        MCPAgent["MCPAgent<br/>(orchestrates LLM + tools)"]
        MCPClient["MCPClient<br/>(Python/TypeScript)"]
    end
    
    subgraph "MCP Protocol Layer"
        Initialize["initialize<br/>(handshake)"]
        ListOps["list operations<br/>(tools/resources/prompts)"]
        CallOps["call operations<br/>(tool execution)"]
        ReadOps["read operations<br/>(resource access)"]
        Sampling["sampling/createMessage<br/>(LLM callback)"]
    end
    
    subgraph "Transport Layer"
        Stdio["stdio<br/>StdioConnector"]
        HTTP["streamable-http / SSE<br/>HttpConnector"]
        WebSocket["WebSocket<br/>WebSocketConnector"]
    end
    
    subgraph "Server Space"
        MCPServer["MCPServer<br/>(Python/TypeScript)"]
        ToolHandlers["@server.tool() / server.tool()"]
        ResourceHandlers["@server.resource() / server.resource()"]
        PromptHandlers["@server.prompt() / server.prompt()"]
    end
    
    MCPAgent --> MCPClient
    MCPClient --> Initialize
    MCPClient --> ListOps
    MCPClient --> CallOps
    MCPClient --> ReadOps
    MCPClient --> Sampling
    
    Initialize --> Stdio
    ListOps --> HTTP
    CallOps --> WebSocket
    
    Stdio --> MCPServer
    HTTP --> MCPServer
    WebSocket --> MCPServer
    
    MCPServer --> ToolHandlers
    MCPServer --> ResourceHandlers
    MCPServer --> PromptHandlers
```

Sources: [docs/python/changelog/1_5_0.mdx:22-34](), [libraries/python/pyproject.toml:23-26]()

## MCP Primitive Operations

Each primitive type has associated discovery and execution operations defined by the protocol:

| Primitive | Purpose | Discovery Method | Execution Method | Protocol Messages |
|-----------|---------|------------------|------------------|-------------------|
| **Tools** | Execute functions with validated arguments | `list_tools()` | `call_tool(name, arguments)` | `tools/list`, `tools/call` |
| **Resources** | Access data via URI | `list_resources()` | `read_resource(uri)` | `resources/list`, `resources/read` |
| **Prompts** | Retrieve message templates | `list_prompts()` | `get_prompt(name, arguments)` | `prompts/list`, `prompts/get` |
| **Sampling** | Server requests LLM completion | N/A | `create_message(...)` | `sampling/createMessage` |
| **Notifications**| Real-time one-way updates | N/A | `on_notification` | `notifications/*` |

Sources: [docs/python/changelog/changelog.mdx:17-19](), [docs/python/changelog/1_5_0.mdx:155-161]()

## Protocol Message Flow

MCP uses JSON-RPC 2.0 messages. The protocol defines request-response pairs for operations and notifications for async updates (like list changes). As of version 1.7.0, the Python SDK achieves 100% client conformance.

**Complete Protocol Interaction Sequence**
```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Transport as "Transport<br/>(stdio/HTTP/WS)"
    participant Server as "MCPServer"
    
    Note over Client,Server: 1. Initialization Handshake
    Client->>Transport: initialize request
    Transport->>Server: initialize
    Server-->>Transport: server capabilities & info
    Transport-->>Client: InitializeResult
    
    Note over Client,Server: 2. Capability Discovery
    Client->>Transport: tools/list
    Server-->>Client: tool schemas (Zod/Pydantic)
    
    Note over Client,Server: 3. Tool Execution & Elicitation
    Client->>Transport: tools/call (name, args)
    Server->>Client: elicitation request (needs info)
    Client-->>Server: elicitation result (user input)
    Server-->>Client: CallToolResult
    
    Note over Client,Server: 4. Real-time Notifications
    Server->>Client: notifications/tools/list_changed
    Client->>Server: notifications/roots/list_changed
```

Sources: [docs/python/changelog/changelog.mdx:17-19](), [docs/python/changelog/1_5_0.mdx:158-161]()

## Cross-Language Protocol Implementation

The `mcp-use` framework provides consistent APIs in both Python and TypeScript, abstracting the underlying JSON-RPC communication.

**Python Protocol API (`MCPServer`)**
In Python, primitives are defined using decorators on the `MCPServer` instance, supporting Pydantic for validation.
```python
@server.tool()
def calculate(expression: str) -> float:
    """Evaluate a mathematical expression."""
    return eval(expression)
```
Sources: [docs/python/changelog/1_5_0.mdx:25-40](), [libraries/python/pyproject.toml:27-28]()

**TypeScript Protocol API (`MCPServer`)**
In TypeScript, primitives are defined using configuration objects and Zod schemas. The `MCPServer` class [libraries/typescript/packages/server/src/server.ts:4]() provides methods like `tool()`, `resource()`, and `prompt()` for registration.
```typescript
import { z } from "zod";
import { MCPServer } from "mcp-use"; // [docs/typescript/server/index.mdx:12]()

const server = new MCPServer({
  name: "inventory-server",
  version: "1.0.0",
  description: "Look up products and inventory",
  basePath: "/mcp",
});

export const getTime = server.tool( // [docs/typescript/server/index.mdx:34]()
  {
    name: "get-time",
    description: "Return the current server time",
    inputSchema: z.object({}),
    outputSchema: z.object({ timestamp: z.string() }),
  },
  async () => {
    const data = { timestamp: new Date().toISOString() };
    return {
      content: [{ type: "text", text: data.timestamp }],
      structuredContent: data,
    };
  },
);
```
Sources: [README.md:133-146](), [libraries/typescript/packages/server/README.md:133-146](), [libraries/typescript/packages/server/src/server.ts:4](), [docs/typescript/server/index.mdx:12](), [docs/typescript/server/index.mdx:34]()

## Client Context and Capabilities

The `RequestContext` object [libraries/typescript/packages/server/src/context.ts:147]() provided to tool, resource, and prompt callbacks includes a `client` property [libraries/typescript/packages/server/src/context.ts:184]() that exposes information about the connected client. This includes client capabilities [libraries/typescript/packages/server/src/context.ts:73]() (e.g., `sampling`, `elicitation`, `views`), client info [libraries/typescript/packages/server/src/context.ts:113]() (name, version), and user context [libraries/typescript/packages/server/src/context.ts:128]() (locale, user agent, location). This allows servers to tailor responses based on client features.

For example, a server can check if a client supports UI views using `ctx.client.supportsViews()` [libraries/typescript/packages/server/src/context.ts:143]().

**Client Context and Capabilities**
```mermaid
classDiagram
    direction LR
    class RequestContext {
        +client: RequestClientContext
        +signal: AbortSignal
        +request?: HonoRequestType
        +inputResponses?: ServerContext["mcpReq"]["inputResponses"]
        +requestState: RequestStateAccessor
        +sendNotification(method, params)
    }
    class RequestClientContext {
        +can(capability: string): boolean
        +capabilities(): ClientCapabilities
        +extension(id: string): object | undefined
        +info(): Partial<Implementation>
        +user(): UserContext | undefined
        +supportsViews(): boolean
    }
    class ClientCapabilities {
        +sampling?: object
        +elicitation?: object
        +roots?: object
        +extensions?: object
        +views?: object
    }
    class Implementation {
        +name: string
        +version: string
        +description?: string
    }
    class UserContext {
        +locale?: string
        +userAgent?: string
        +location?: object
        +subject?: string
        +conversationId?: string
        +organizationId?: string
    }

    RequestContext "1" *-- "1" RequestClientContext : has
    RequestClientContext "1" *-- "1" ClientCapabilities : provides
    RequestClientContext "1" *-- "1" Implementation : provides
    RequestClientContext "1" *-- "1" UserContext : provides
```
Sources: [libraries/typescript/packages/server/src/context.ts:147](), [libraries/typescript/packages/server/src/context.ts:184](), [libraries/typescript/packages/server/src/context.ts:73](), [libraries/typescript/packages/server/src/context.ts:113](), [libraries/typescript/packages/server/src/context.ts:128](), [libraries/typescript/packages/server/src/context.ts:143]()

## Sampling: Server-to-Client LLM Requests

Sampling enables MCP tools to request LLM completions during their execution. The `Context` object in the Python SDK provides a `sample()` method to request assistance from the client.

**Sampling Protocol Flow**
```mermaid
sequenceDiagram
    participant Server as "MCPServer"
    participant Client as "MCPClient"
    participant LLM as "LLM (OpenAI/Anthropic)"
    
    Client->>Server: Call tool
    activate Server
    Server->>Client: sampling/createMessage (request completion)
    activate Client
    Client->>LLM: Generate response
    LLM-->>Client: Response text
    Client-->>Server: CreateMessageResult
    deactivate Client
    Server-->>Client: Final tool result
    deactivate Server
```

Sources: [docs/python/changelog/1_5_0.mdx:106-115]()

## Elicitation and User Interaction

Elicitation allows tools to pause execution and request structured information from the user. In the Python SDK, this is handled via `ctx.elicit()`, which supports both Pydantic models and standard dataclasses for schema definition.

Sources: [docs/python/changelog/1_5_0.mdx:118-133]()

## Transport Layer Independence

The protocol is transport-agnostic. `mcp-use` supports several transports:
- **Stdio**: Best for local CLI tools and desktop apps (e.g., Claude Desktop).
- **Streamable HTTP**: The recommended transport for production web services and cloud deployments.
- **SSE (Server-Sent Events)**: Supported for legacy compatibility.
- **WebSocket**: Used for bidirectional communication in high-concurrency environments.

Sources: [docs/python/changelog/1_5_0.mdx:204-229](), [libraries/python/pyproject.toml:25-26]()

## Detailed Primitive Documentation

- **Tools**: Executable actions for the LLM. For details, see [Tools](#6.1).
- **Resources**: Read-only data identified by URIs. For details, see [Resources](#6.2).
- **Prompts**: Structured templates for LLM inputs. For details, see [Prompts](#6.3).
- **Transport Protocols**: Underlying communication channels. For details, see [Transport Protocols](#6.4).
- **UI Widgets**: Interactive React components for MCP Apps. For details, see [UI Widgets and MCP-UI](#6.5).

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/inspector-e2e-sequential.yml](.github/workflows/inspector-e2e-sequential.yml)
- [docs/python/server/index.mdx](docs/python/server/index.mdx)
- [docs/python/server/prompts.mdx](docs/python/server/prompts.mdx)
- [docs/python/server/resources.mdx](docs/python/server/resources.mdx)
- [docs/python/server/router.mdx](docs/python/server/router.mdx)
- [docs/python/server/running.mdx](docs/python/server/running.mdx)
- [docs/python/server/tools.mdx](docs/python/server/tools.mdx)
- [libraries/python/examples/server/server_example.py](libraries/python/examples/server/server_example.py)
- [libraries/python/mcp_use/server/logging/middleware.py](libraries/python/mcp_use/server/logging/middleware.py)
- [libraries/python/tests/unit/server/test_runner.py](libraries/python/tests/unit/server/test_runner.py)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



## Purpose and Scope

This document explains MCP **tools** as a core protocol primitive. Tools are executable functions that MCP servers expose to clients, allowing AI agents and applications to perform actions and retrieve data. This page covers tool definition using the `mcp-use` framework, schema generation via Zod (TypeScript) and Pydantic (Python), invocation lifecycles, and tool access control.

The `mcp-use` framework enhances the base protocol by providing automatic JSON Schema handling, integrated logging, and unified middleware support for both stateless and stateful transports.

---

## What Are MCP Tools?

MCP tools are named functions with typed parameters that servers expose via the Model Context Protocol. They represent capabilities that clients can invoke to perform operations such as:

- Executing code or commands
- Querying databases or APIs
- Manipulating files or resources
- Interacting with external services

Tools are **synchronous operations** that accept structured input and return structured output.

**Key Characteristics:**

| Property | Description |
|----------|-------------|
| **Name** | Unique identifier (e.g., `fetch-weather`). |
| **Description** | LLM-facing explanation of what the tool does. |
| **inputSchema** | JSON Schema defining parameters. Generated from Zod or Pydantic. |
| **outputSchema** | Schema for structured results (supported in 2026-07-28 protocol). |
| **Annotations** | Behavioral hints like `readOnlyHint` or `destructiveHint`. |

Sources: [libraries/typescript/packages/server/src/tools.ts:54-82](), [libraries/typescript/packages/server/src/index.ts:147-156]()

---

## Defining Tools (Server Side)

### TypeScript Server Tool Definition

The TypeScript SDK provides a fluent `MCPServer.tool()` API. Tools use **Standard Schema** (e.g., Zod) for type-safe parameter validation and TypeScript inference.

**Code Entity Space: TypeScript Tool Registration**

```mermaid
graph TD
    MCPServer["MCPServer (libraries/typescript/packages/server/src/server.ts)"]
    ToolMethod["MCPServer.tool(definition, callback)"]
    ToolDefinition["ToolDefinition (libraries/typescript/packages/server/src/tools.ts)"]
    ZodSchema["StandardSchemaWithJSON (libraries/typescript/packages/server/src/index.ts)"]
    ToolCallback["ToolCallback (Async Function)"]
    Registry["RegistryEntry (libraries/typescript/packages/server/src/server.ts)"]

    MCPServer --> ToolMethod
    ToolMethod --> ToolDefinition
    ToolMethod --> ToolCallback
    ToolDefinition --> ZodSchema
    ToolMethod -->|"Registers"| Registry
```
Sources: [libraries/typescript/packages/server/src/server.ts:100-108](), [libraries/typescript/packages/server/src/tools.ts:54-109]()

**Example TypeScript Tool:**

```typescript
import { MCPServer } from "@mcp-use/server";
import { z } from "zod";

const server = new MCPServer({ name: "WeatherServer", version: "1.0.0" });

server.tool(
  {
    name: "fetch-weather",
    description: "Fetch the weather for a city",
    inputSchema: z.object({
      city: z.string().describe("The city to fetch the weather for"),
    }),
    outputSchema: z.object({
      temperature: z.string(),
      conditions: z.string(),
    }),
  },
  async ({ city }, ctx) => {
    return {
      structuredContent: { city, conditions: "sunny", temperature: "22°C" },
      content: [{ type: "text", text: `It is sunny in ${city}` }]
    };
  }
);
```
Sources: [libraries/typescript/packages/server/tests/mcp-server.test.ts:84-108](), [libraries/typescript/packages/server/src/tools.ts:154-160]()

### Python Server Tool Definition

The Python SDK uses the `@server.tool()` decorator on the `MCPServer` class. It supports both standard Python types and Pydantic models for schema generation.

**Natural Language Space to Code Entity Space: Python Tool Definition**

```mermaid
graph TD
    NL[("Natural Language: Define a tool")] --> PythonCode["Python Code: @server.tool() decorator"]
    PythonCode --> FunctionDef["Python Function Definition"]
    FunctionDef --> TypeHints["Type Hints (e.g., message: str)"]
    FunctionDef --> Docstring["Docstring (LLM-facing description)"]
    TypeHints --> PydanticSchema["Pydantic Model (inferred from type hints)"]
    Docstring --> ToolDescription["ToolDescription (from docstring)"]
    PydanticSchema --> InputSchema["inputSchema (JSON Schema)"]
    ToolDescription --> ToolDefinition["ToolDefinition (MCP)"]
    InputSchema --> ToolDefinition
    FunctionDef --> ToolCallback["Tool Callback (function body)"]
    ToolDefinition --> MCPServer["MCPServer.tool() registration"]
    ToolCallback --> MCPServer
```
Sources: [docs/python/server/index.mdx:72-81](), [docs/python/server/index.mdx:138-141]()

**Key Implementation Details:**
- **Context Injection**: Adding a `Context` parameter allows for logging and progress reporting.
- **Transport Flexibility**: Servers can run over `stdio` for local desktop use or `streamable-http` for web-based agents.

Sources: [docs/python/server/index.mdx:72-81](), [docs/python/server/index.mdx:161-167]()

---

## Tool Invocation and Data Flow

When a client calls a tool, the request flows through the server's middleware pipeline before reaching the registered callback.

**Discovery and Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Mount as "createMcpMount (mount-mcp.ts)"
    participant Server as "MCPServer (server.ts)"
    participant Middleware as "McpMiddleware (mcp-middleware.ts)"
    participant Tool as "Tool Callback"

    Note over Client, Tool: Discovery Phase
    Client->>Mount: POST /mcp (tools/list)
    Mount->>Server: Run tools/list operation
    Server-->>Client: ToolDefinitions[]

    Note over Client, Tool: Execution Phase
    Client->>Mount: POST /mcp (tools/call)
    Mount->>Server: runMcpOperation()
    Server->>Middleware: McpMiddlewareFn (Auth/Logging)
    Middleware->>Tool: Execute Callback(params, context)
    Tool-->>Server: ToolResult (CallToolResult)
    Server-->>Client: JSON-RPC Response
```
Sources: [libraries/typescript/packages/server/src/mount-mcp.ts:66-70](), [libraries/typescript/packages/server/src/middleware/mcp-middleware.ts:53-64](), [libraries/typescript/packages/server/src/server.ts:100-108]()

---

## Tool Access Control and Visibility

The `mcp-use` framework introduces a `visibility` field in `ToolDefinition` to control how tools are surfaced to different types of clients.

| Visibility | Description |
|------------|-------------|
| `"model"` | (Default) The tool is advertised to the LLM and visible to the application. |
| `"app"` | The tool is a private helper. It is hidden from the LLM but callable by application code (e.g., via `useCallTool` in a View). |

Sources: [libraries/typescript/packages/server/src/tools.ts:94-102](), [libraries/typescript/packages/server/tests/views.test.ts:180-192]()

---

## Advanced Tool Configuration

### Tool Views (MCP-UI)
Tools can be bound to specific UI components for interactive rendering in supported hosts.

- **`view.name`**: The registry key of the React component to render.
- **`view.csp`**: Content Security Policy requirements for the view.
- **`view.permissions`**: Sandbox permissions (e.g., `clipboardWrite`).

Sources: [libraries/typescript/packages/server/src/tools.ts:24-51](), [libraries/typescript/packages/server/tests/views.test.ts:108-115]()

### Logging and Debugging
The framework provides compact two-line logging for tool calls.
- **Info Level**: Logs the method, tool name, and client ID.
- **Debug Level**: Adds truncated JSON representations of tool input and output.
- **Trace Level**: Full request/response dump including headers and bodies.

The logging level can be configured via `LoggingOptions` in `ServerConfig` or overridden by the `MCP_USE_LOG_LEVEL` environment variable.

Sources: [libraries/typescript/packages/server/src/logging.ts:1-27](), [libraries/typescript/packages/server/src/logging.ts:38-55](), [libraries/typescript/packages/server/src/logging.ts:93-104](), [libraries/typescript/packages/server/tests/logging.test.ts:122-138]()

---

## Tool Results and Metadata

Tools return a `ToolResult`, which can be a standard `CallToolResult` or an `InputRequiredResult` for multi-turn interactions.

| Result Field | Description |
|--------------|-------------|
| `content` | Array of content blocks (text, image, resource) for the LLM. |
| `structuredContent` | The raw data object, validated against `outputSchema`. |
| `isError` | Boolean flag indicating the operation failed. |
| `_meta` | Metadata for the invocation (e.g., `ui.resourceUri` for view binding). |

Sources: [libraries/typescript/packages/server/src/tools.ts:154-160](), [libraries/typescript/packages/server/src/index.ts:41-50](), [libraries/typescript/packages/server/tests/mcp-server.test.ts:133-136]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/inspector-e2e-sequential.yml](.github/workflows/inspector-e2e-sequential.yml)
- [docs/python/server/index.mdx](docs/python/server/index.mdx)
- [docs/python/server/prompts.mdx](docs/python/server/prompts.mdx)
- [docs/python/server/resources.mdx](docs/python/server/resources.mdx)
- [docs/python/server/router.mdx](docs/python/server/router.mdx)
- [docs/python/server/running.mdx](docs/python/server/running.mdx)
- [docs/python/server/tools.mdx](docs/python/server/tools.mdx)
- [libraries/python/examples/server/server_example.py](libraries/python/examples/server/server_example.py)
- [libraries/python/mcp_use/server/logging/middleware.py](libraries/python/mcp_use/server/logging/middleware.py)
- [libraries/python/tests/unit/server/test_runner.py](libraries/python/tests/unit/server/test_runner.py)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



## Purpose and Scope

Resources are a core Model Context Protocol (MCP) primitive that allow servers to expose data and assets to clients in a read-only fashion. Unlike **Tools**, which are designed for actions and side effects, **Resources** are intended for data retrieval, such as reading files, database schemas, live logs, or configuration settings [libraries/typescript/packages/server/src/resources.ts:12-17]().

The `mcp-use` framework provides high-level registration methods and types to define these resources in both Python and TypeScript, supporting static URIs, URI templates for dynamic content, and completion providers for template variables [docs/python/server/resources.mdx:67-104]() [libraries/typescript/packages/server/src/resources.ts:128-135]().

## Resource Anatomy

An MCP resource consists of metadata that describes the data and a mechanism to retrieve the actual content.

| Component | Description | TypeScript Entity | Python Entity |
|-----------|-------------|-------------------|---------------|
| **URI** | Unique identifier (e.g., `config://settings`) | `uri` in `ResourceDefinition` [libraries/typescript/packages/server/src/resources.ts:17-17]() | `uri` parameter in `@server.resource()` [docs/python/server/resources.mdx:12-18]() |
| **Name** | Human-readable identifier | `name` in `ResourceDefinition` [libraries/typescript/packages/server/src/resources.ts:15-15]() | `name` parameter [docs/python/server/resources.mdx:14-14]() |
| **Title** | Display title for UI/Clients | `title` in `ResourceDefinition` [libraries/typescript/packages/server/src/resources.ts:19-19]() | `title` parameter [docs/python/server/resources.mdx:15-15]() |
| **Description** | Documentation for the LLM/User | `description` in `ResourceDefinition` [libraries/typescript/packages/server/src/resources.ts:21-21]() | `description` or docstring [docs/python/server/resources.mdx:59-59]() |
| **MIME Type** | Media type (e.g., `text/plain`) | `mimeType` [libraries/typescript/packages/server/src/resources.ts:26-26]() | `mime_type` [docs/python/server/resources.mdx:17-17]() |

### Resource Mapping Diagram

This diagram bridges the protocol concepts to the specific entities used in the Python and TypeScript SDKs.

```mermaid
graph TB
    subgraph "Code Entity Space (Python & TS)"
        MCPServer_PY["MCPServer (Python)"]
        MCPServer_TS["MCPServer (TypeScript)"]
        ResourceDecorator["@server.resource() (Python)"]
        ResourceMethod_TS["server.resource() (TS)"]
        TemplateMethod_TS["server.resourceTemplate() (TS)"]
        ResourceDefinition_TS["ResourceDefinition (TS)"]
        ResourceTemplateDefinition_TS["ResourceTemplateDefinition (TS)"]
        ResourceCallback_TS["ResourceCallback (TS)"]
        ResourceTemplateCallback_TS["ResourceTemplateCallback (TS)"]
    end

    subgraph "Natural Language / Protocol Space"
        ResourcePrimitive["Resource Primitive"]
        URITemplatePrimitive["RFC 6570 URI Template"]
        MimeTypePrimitive["MIME Type"]
        ReadResourceResultPrimitive["ReadResourceResult / Content"]
    end

    MCPServer_PY --> ResourceDecorator
    MCPServer_TS --> ResourceMethod_TS
    MCPServer_TS --> TemplateMethod_TS
    
    ResourceDecorator -.->|"defines static or template"| ResourcePrimitive
    ResourceMethod_TS -.->|"defines static"| ResourcePrimitive
    TemplateMethod_TS -.->|"defines dynamic"| URITemplatePrimitive
    
    ResourcePrimitive --> MimeTypePrimitive
    ResourcePrimitive --> ReadResourceResultPrimitive

    ResourceMethod_TS -- "uses" --> ResourceDefinition_TS
    ResourceMethod_TS -- "uses" --> ResourceCallback_TS
    TemplateMethod_TS -- "uses" --> ResourceTemplateDefinition_TS
    TemplateMethod_TS -- "uses" --> ResourceTemplateCallback_TS
```
Sources: [docs/python/server/resources.mdx:12-26](), [libraries/typescript/packages/server/src/resources.ts:13-37](), [libraries/python/examples/server/server_example.py:97-106](), [libraries/typescript/packages/server/src/resources.ts:46-52](), [libraries/typescript/packages/server/src/resources.ts:89-95]()

## Defining Resources (Server-Side)

### Python Implementation
In Python, resources are defined using the `@server.resource()` decorator. The framework automatically distinguishes between static resources and templates based on the presence of `{param}` placeholders in the URI [docs/python/server/resources.mdx:63-65]().

#### Static Resources (Python)
```python
@server.resource(
    uri="time://current",
    name="current_time",
    mime_type="text/plain",
)
def current_time() -> str:
    """Returns the current server time."""
    return datetime.now().isoformat()
```
Sources: [docs/python/server/resources.mdx:74-83](), [libraries/python/examples/server/server_example.py:97-105]()

#### Resource Templates (Python)
Templates use curly braces to define variables that are passed as arguments to the decorated function [docs/python/server/resources.mdx:87-102]().
```python
@server.resource(
    uri="user://{user_id}",
    name="user_profile",
    mime_type="application/json",
)
def get_user(user_id: str) -> str:
    return f'{{"id": "{user_id}", "name": "User {user_id}"}}'
```
Sources: [docs/python/server/resources.mdx:90-101](), [libraries/python/examples/server/server_example.py:119-132]()

### TypeScript Implementation
In TypeScript, resources are registered using `server.resource()` for static URIs and `server.resourceTemplate()` for parameterized URIs [libraries/typescript/packages/server/src/server.ts:89-94]().

#### Static Resources (TypeScript)
The `server.resource()` method takes a `ResourceDefinition` object and a `ResourceCallback` function [libraries/typescript/packages/server/src/resources.ts:46-52]().
```typescript
server.resource(
  {
    name: "config",
    uri: "config://settings",
    description: "Server configuration",
    mimeType: "application/json",
  },
  async (uri) => ({
    contents: [{ uri: uri.href, mimeType: "application/json", text: "{}" }],
  })
);
```
Sources: [libraries/typescript/packages/server/src/resources.ts:46-52](), [libraries/typescript/packages/server/tests/mcp-server.test.ts:153-174]()

#### Resource Templates (TypeScript)
The `server.resourceTemplate()` method takes a `ResourceTemplateDefinition` object and a `ResourceTemplateCallback` function. The callback receives the parsed URI and a `params` object containing the extracted template variables [libraries/typescript/packages/server/src/resources.ts:89-95]().
```typescript
server.resourceTemplate(
  {
    name: "greeting",
    uriTemplate: "greeting://{name}",
    description: "Personalized greeting",
    mimeType: "text/plain",
  },
  async (uri, params) => ({
    contents: [
      {
        uri: uri.href,
        mimeType: "text/plain",
        text: `Hello, ${String(params.name)}!`,
      },
    ],
  })
);
```
Sources: [libraries/typescript/packages/server/src/resources.ts:89-95](), [libraries/typescript/packages/server/tests/mcp-server.test.ts:188-207]()

## Resource Subscriptions

`mcp-use` supports resource subscriptions, allowing clients to be notified when data changes. This is particularly useful for live logs or frequently updated status indicators [docs/python/server/resources.mdx:154-157]().

### Notification Flow (Python)
1.  **Subscription**: Client sends `resources/subscribe` for a specific URI.
2.  **Update**: The server logic updates the data.
3.  **Notification**: The server calls `notify_resource_updated(uri)` [docs/python/server/resources.mdx:181-181]().
4.  **Broadcast**: All subscribed clients receive a notification and re-read the resource.

```python
@server.tool()
async def update_data(val: float):
    # ... update logic ...
    await server.notify_resource_updated("data://price")
```
Sources: [docs/python/server/resources.mdx:169-183]()

## Resource Completions (TypeScript)

The TypeScript SDK supports the `completion/complete` protocol for resource templates. This provides autocomplete suggestions for template variables [libraries/typescript/packages/server/src/completable.ts:38-60]().

### Contextual Completion Example
Completions can be static lists or dynamic functions that access other resolved arguments in the template [libraries/typescript/packages/server/examples/resource-template-completion/src/index.ts:13-40]().

```typescript
server.resourceTemplate(
  {
    name: "repository-file",
    uriTemplate: "repo://{owner}/{repository}/{path}",
    complete: {
      owner: ["openai", "modelcontextprotocol"],
      repository: (value, context) => {
        const owner = context?.arguments?.owner ?? "";
        const repositories: Record<string, string[]> = {
          "openai": ["gpt-3", "dall-e"],
          "modelcontextprotocol": ["mcp-use", "mcp-client"],
        };
        return (repositories[owner] ?? []).filter(r => r.startsWith(value));
      },
    },
  },
  async (uri, { owner, repository, path }) => ({ /* ... */ })
);
```
Sources: [libraries/typescript/packages/server/examples/resource-template-completion/src/index.ts:13-30](), [libraries/typescript/packages/server/src/resources.ts:128-135]()

## Execution Flow

The following diagram illustrates how a resource request is processed by the `MCPServer` in TypeScript.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "HTTP Transport"
    participant HonoApp as "Hono Application"
    participant MCPServer_TS as "MCPServer (TS)"
    participant ResourceRegistry as "Resource Registry"
    participant ResourceCallback as "Resource Callback"

    Client->>Transport: "POST /mcp" (JSON-RPC: resources/read)
    Transport->>HonoApp: HTTP Request
    HonoApp->>MCPServer_TS: Delegate to fetch handler
    MCPServer_TS->>ResourceRegistry: Lookup handler for URI
    ResourceRegistry-->>MCPServer_TS: ResourceDefinition & Callback
    MCPServer_TS->>ResourceCallback: Invoke (uri, context)
    ResourceCallback-->>MCPServer_TS: ReadResourceResult
    MCPServer_TS->>HonoApp: Format JSON-RPC Response
    HonoApp->>Transport: HTTP Response
    Transport->>Client: JSON-RPC Result (Resource Content)
```
Sources: [docs/python/server/resources.mdx:29-50](), [libraries/typescript/packages/server/src/resources.ts:53-63](), [libraries/typescript/packages/server/src/resources.ts:189-201](), [libraries/typescript/packages/server/src/server.ts:21-21](), [libraries/typescript/packages/server/src/index.ts:8-8]()

## Comparison: Resources vs Tools

| Aspect | Resources | Tools |
| :--- | :--- | :--- |
| **Purpose** | Expose data/assets [docs/python/server/resources.mdx:205-205]() | Perform actions [docs/python/server/resources.mdx:205-205]() |
| **Side Effects** | Read-only [docs/python/server/resources.mdx:206-206]() | May modify state [docs/python/server/resources.mdx:206-206]() |
| **Invocation** | Client/Agent reads [docs/python/server/prompts.mdx:179-179]() | Agent calls [docs/python/server/prompts.mdx:179-179]() |
| **Caching** | Generally cacheable [docs/python/server/resources.mdx:207-207]() | Generally not cached [docs/python/server/resources.mdx:207-207]() |

Sources: [docs/python/server/resources.mdx:201-208](), [docs/python/server/prompts.mdx:172-179]()

---

# Page: Prompts

# Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/inspector-e2e-sequential.yml](.github/workflows/inspector-e2e-sequential.yml)
- [docs/python/server/index.mdx](docs/python/server/index.mdx)
- [docs/python/server/prompts.mdx](docs/python/server/prompts.mdx)
- [docs/python/server/resources.mdx](docs/python/server/resources.mdx)
- [docs/python/server/router.mdx](docs/python/server/router.mdx)
- [docs/python/server/running.mdx](docs/python/server/running.mdx)
- [docs/python/server/tools.mdx](docs/python/server/tools.mdx)
- [docs/typescript/api-reference/server/middleware.mdx](docs/typescript/api-reference/server/middleware.mdx)
- [docs/typescript/server/middleware.mdx](docs/typescript/server/middleware.mdx)
- [libraries/python/examples/server/server_example.py](libraries/python/examples/server/server_example.py)
- [libraries/python/mcp_use/server/logging/middleware.py](libraries/python/mcp_use/server/logging/middleware.py)
- [libraries/python/tests/unit/server/test_runner.py](libraries/python/tests/unit/server/test_runner.py)
- [libraries/typescript/packages/server/src/middleware/mcp-middleware.ts](libraries/typescript/packages/server/src/middleware/mcp-middleware.ts)
- [libraries/typescript/packages/server/src/prompts.ts](libraries/typescript/packages/server/src/prompts.ts)
- [libraries/typescript/packages/server/src/response-conversion.ts](libraries/typescript/packages/server/src/response-conversion.ts)
- [libraries/typescript/packages/server/tests/mcp-middleware.test.ts](libraries/typescript/packages/server/tests/mcp-middleware.test.ts)
- [libraries/typescript/packages/server/tests/middleware.e2e.test.ts](libraries/typescript/packages/server/tests/middleware.e2e.test.ts)
- [libraries/typescript/packages/server/tests/response-helpers.test.ts](libraries/typescript/packages/server/tests/response-helpers.test.ts)

</details>



## Purpose and Scope

This document explains MCP Prompts, one of the core primitives of the Model Context Protocol. Prompts are reusable, parameterized templates that servers expose to clients for generating structured inputs to LLMs. They provide a standardized way to offer pre-configured prompt templates with variable arguments, enabling consistent and composable AI interactions.

For information about other MCP primitives, see:
- Tools: [6.1]() - Executable functions that agents can call
- Resources: [6.2]() - Data and assets exposed by servers
- UI Widgets: [6.5]() - Interactive React components for TypeScript servers

## What are MCP Prompts?

MCP Prompts are named, parameterized templates that servers expose to clients. Unlike tools which execute operations, prompts generate text content (typically for LLM consumption) by filling in user-provided arguments into a template. They serve as reusable building blocks for common interaction patterns.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Named** | Each prompt has a unique identifier within a server. |
| **Parameterized** | Prompts accept typed arguments that customize their output. |
| **Template-based** | They render structured text by combining static content with dynamic arguments. |
| **Declarative** | Clients can discover available prompts and their schemas via `prompts/list`. |

Sources: [libraries/typescript/packages/server/src/prompts.ts:12-25](), [docs/python/server/prompts.mdx:7-26]()

## Defining Prompts (TypeScript)

In the TypeScript SDK, prompts are defined using the `server.prompt()` method on an `MCPServer` instance. The SDK uses Zod (or any Standard Schema compatible library) for input validation and automatic JSON Schema generation.

### Basic Definition
A prompt requires a definition object (`PromptDefinition`) and a callback function (`PromptCallback`) [libraries/typescript/packages/server/src/prompts.ts:12-62]().

```typescript
server.prompt(
  {
    name: "standup",
    description: "Daily standup template"
  },
  async () => ({
    messages: [
      {
        role: "user",
        content: { type: "text", text: "What did you do yesterday?" }
      }
    ]
  })
);
```

### Parameterized Prompts
Arguments are defined via the `schema` field. The callback receives a typed object inferred from the schema via `InferPromptInput` [libraries/typescript/packages/server/src/prompts.ts:28-32]().

```typescript
import { z } from "zod";

server.prompt(
  {
    name: "review-code",
    description: "Review code for best practices",
    schema: z.object({
      language: z.string().describe("The programming language"),
      code: z.string().describe("The code to review"),
    }),
  },
  async ({ language, code }) => ({
    messages: [
      {
        role: "user",
        content: { type: "text", text: `Reviewing ${language}:\n${code}` },
      },
    ],
  })
);
```

Sources: [libraries/typescript/packages/server/src/prompts.ts:12-62](), [libraries/typescript/packages/server/tests/middleware.e2e.test.ts:124-137]()

## Defining Prompts (Python)

In the Python SDK, prompts are defined via the `@server.prompt()` decorator on the `MCPServer` or `MCPRouter` classes. Parameters are defined using Python type hints, optionally with `Annotated` and `Field` for descriptions [docs/python/server/prompts.mdx:71-84]().

### Basic and Parameterized Definition
```python
from typing import Annotated
from pydantic import Field
from mcp_use.server import MCPServer

server = MCPServer(name="PromptServer")

@server.prompt(name="code_review")
def code_review_prompt(
    language: Annotated[str, Field(description="The programming language")],
    focus: Annotated[str, Field(description="Review focus area", default="general")],
) -> str:
    """Generate a code review prompt."""
    return f"Please review the following {language} code for {focus}."
```

### Multi-Message Prompts
Python prompts can return a simple string or a list of `PromptMessage` objects for complex role-based sequences [docs/python/server/prompts.mdx:138-157]().

```python
from mcp.types import PromptMessage, TextContent

@server.prompt(name="interview")
def interview_prompt(role: str) -> list[PromptMessage]:
    return [
        PromptMessage(
            role="user",
            content=TextContent(type="text", text=f"I'm interviewing for a {role} position.")
        )
    ]
```

Sources: [docs/python/server/prompts.mdx:12-26](), [docs/python/server/prompts.mdx:77-84](), [libraries/python/examples/server/server_example.py:111-113]()

## Architecture and Data Flow

### Prompt Registration Flow
This diagram maps the natural language intent of creating a prompt to the code entities in both SDKs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Intent["'I want a reusable template for code reviews'"]
    end

    subgraph "Code Entity Space (TypeScript)"
        TS_Server["MCPServer class<br/>(libraries/typescript/packages/server/src/index.js)"]
        TS_PromptDef["PromptDefinition interface<br/>(libraries/typescript/packages/server/src/prompts.ts)"]
        TS_PromptCb["PromptCallback type<br/>(libraries/typescript/packages/server/src/prompts.ts)"]
        TS_Server -->|prompt()| TS_PromptDef
        TS_Server -->|prompt()| TS_PromptCb
    end

    subgraph "Code Entity Space (Python)"
        PY_Server["MCPServer class<br/>(mcp_use.server.MCPServer)"]
        PY_Decorator["@server.prompt() decorator<br/>(docs/python/server/prompts.mdx)"]
        PY_Server --> PY_Decorator
    end

    NL_Intent --> TS_Server
    NL_Intent --> PY_Server
```
Sources: [libraries/typescript/packages/server/src/prompts.ts:12-62](), [docs/python/server/prompts.mdx:12-26]()

### Protocol Execution Flow
How a client request for a prompt is handled by the server.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Hono as Hono App (TS) / Transport (PY)
    participant Server as MCPServer
    participant Middleware as McpMiddleware (TS)
    participant Handler as User Callback

    Client->>Hono: JSON-RPC: prompts/get
    Hono->>Server: Dispatch Request
    Server->>Middleware: Run mcp:prompts/get chain
    Middleware->>Handler: Invoke callback(params, ctx)
    Handler-->>Middleware: GetPromptResult
    Middleware-->>Server: Final Result
    Server-->>Hono: JSON-RPC Response
    Hono-->>Client: Result
```
Sources: [docs/typescript/server/middleware.mdx:66-68](), [libraries/typescript/packages/server/src/middleware/mcp-middleware.ts:72-78](), [libraries/typescript/packages/server/tests/middleware.e2e.test.ts:178-184]()

## Advanced Features

### Middleware and Context
Prompts in both languages have access to request context. In TypeScript, the `PromptCallback` receives a `RequestContext` which includes authentication info and the raw `HonoRequest` object [libraries/typescript/packages/server/src/prompts.ts:50-58]().

TypeScript servers can intercept prompt operations using middleware patterns like `mcp:prompts/get` and `mcp:prompts/list` [docs/typescript/server/middleware.mdx:66-67]().

### Modular Prompts (Routers)
In Python, prompts can be organized into `MCPRouter` instances, allowing for modular server designs with prefixed prompt names [docs/python/server/router.mdx:82-93]().

```python
router = MCPRouter()

@router.prompt()
def coding_assistant() -> str:
    return "You are a helpful coding assistant."

server.include_router(router, prefix="ai")
# Prompt becomes "ai_coding_assistant"
```

Sources: [docs/python/server/router.mdx:7-43](), [docs/python/server/router.mdx:82-93](), [libraries/typescript/packages/server/src/middleware/mcp-middleware.ts:168-171]()

---

# Page: Transport Protocols

# Transport Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conformance-comment.yml](.github/workflows/conformance-comment.yml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [libraries/python/mcp_use/task_managers/__init__.py](libraries/python/mcp_use/task_managers/__init__.py)
- [libraries/python/mcp_use/task_managers/base.py](libraries/python/mcp_use/task_managers/base.py)
- [libraries/python/mcp_use/task_managers/sse.py](libraries/python/mcp_use/task_managers/sse.py)
- [libraries/python/mcp_use/task_managers/stdio.py](libraries/python/mcp_use/task_managers/stdio.py)
- [libraries/python/mcp_use/task_managers/streamable_http.py](libraries/python/mcp_use/task_managers/streamable_http.py)
- [libraries/python/mcp_use/task_managers/websocket.py](libraries/python/mcp_use/task_managers/websocket.py)
- [libraries/python/tests/integration/__init__.py](libraries/python/tests/integration/__init__.py)
- [libraries/python/tests/unit/test_websocket_connection_manager.py](libraries/python/tests/unit/test_websocket_connection_manager.py)
- [libraries/typescript/packages/client/src/transport/http.ts](libraries/typescript/packages/client/src/transport/http.ts)
- [libraries/typescript/packages/server/examples/conformance/expected-failures.yml](libraries/typescript/packages/server/examples/conformance/expected-failures.yml)
- [libraries/typescript/scripts/summarize-conformance.mjs](libraries/typescript/scripts/summarize-conformance.mjs)

</details>



## Purpose and Scope

This page documents the transport protocols supported by `mcp-use` for communication between MCP clients and servers: **stdio**, **HTTP/SSE** (including Streamable HTTP), and **WebSocket**. It covers the implementation of these transports, configuration patterns, connection lifecycle, and the fallback mechanisms used to ensure robust connectivity.

For information about the MCP primitives that flow over these transports, see [Tools](6.1), [Resources](6.2), and [Prompts](6.3). For client-side usage patterns, see [MCPClient (Python)](3.2) and [MCPClient (TypeScript)](4.2).

---

## Transport Types Overview

The `mcp-use` framework implements transport protocols as defined by the Model Context Protocol specification. Each transport is encapsulated in a connector class that implements the `BaseConnector` interface. The framework has recently undergone a refactor to move these core implementations into the `client` namespace, with legacy imports maintained for backward compatibility [libraries/python/mcp_use/task_managers/base.py:8-14](), [libraries/python/mcp_use/task_managers/stdio.py:8-14](), [libraries/python/mcp_use/task_managers/sse.py:8-14](), [libraries/python/mcp_use/task_managers/streamable_http.py:8-14](), [libraries/python/mcp_use/task_managers/websocket.py:8-14](), [libraries/python/mcp_use/task_managers/__init__.py:22-28]().

**Transport to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Transport Layer (Python)"
        BaseConnector["BaseConnector<br/>(mcp_use.client.connectors.base.BaseConnector)"]
        StdioConnector["StdioConnector<br/>(mcp_use.client.connectors.stdio.StdioConnector)"]
        HttpConnector["HttpConnector<br/>(mcp_use.client.connectors.http.HttpConnector)"]
        WebSocketConnector["WebSocketConnector<br/>(mcp_use.client.connectors.websocket.WebSocketConnector)"]
    end
    
    subgraph "Task Managers / Connection Management"
        StdioConnectionManager["StdioConnectionManager<br/>(mcp_use.client.task_managers.stdio.StdioConnectionManager)"]
        SseConnectionManager["SseConnectionManager<br/>(mcp_use.client.task_managers.sse.SseConnectionManager)"]
        StreamableHttpConnectionManager["StreamableHttpConnectionManager<br/>(mcp_use.client.task_managers.streamable_http.StreamableHttpConnectionManager)"]
        WebSocketConnectionManager["WebSocketConnectionManager<br/>(mcp_use.client.task_managers.websocket.WebSocketConnectionManager)"]
    end
    
    BaseConnector -.->|extends| StdioConnector
    BaseConnector -.->|extends| HttpConnector
    BaseConnector -.->|extends| WebSocketConnector
    
    StdioConnector -->|uses| StdioConnectionManager
    HttpConnector -->|uses| SseConnectionManager
    HttpConnector -->|uses| StreamableHttpConnectionManager
    WebSocketConnector -->|uses| WebSocketConnectionManager
```

Sources:
- [libraries/python/mcp_use/task_managers/base.py:8-14]()
- [libraries/python/mcp_use/task_managers/stdio.py:8-14]()
- [libraries/python/mcp_use/task_managers/sse.py:8-14]()
- [libraries/python/mcp_use/task_managers/streamable_http.py:8-14]()
- [libraries/python/mcp_use/task_managers/websocket.py:8-14]()
- [libraries/python/mcp_use/task_managers/__init__.py:22-28]()

---

## stdio Transport

### Overview

The stdio transport executes MCP servers as child processes and communicates through standard input/output streams. This is the primary transport for local development, filesystem access, and CLI-based tools.

**Transport Diagram: stdio Communication Flow**

```mermaid
sequenceDiagram
    participant Client as MCPClient
    participant StdioConnector as "StdioConnector (mcp_use.client.connectors.stdio)"
    participant StdioCM as "StdioConnectionManager (mcp_use.client.task_managers.stdio)"
    participant Process as Child Process (MCP Server)
    participant stdin
    participant stdout
    
    Client->>StdioConnector: connect()
    StdioConnector->>StdioCM: start()
    StdioCM->>Process: spawn(command, args, env)
    Process-->>stdin: open write stream
    Process-->>stdout: open read stream
    StdioCM-->>StdioConnector: (read_stream, write_stream)
    
    StdioConnector->>StdioConnector: create CallbackClientSession
    StdioConnector-->>Client: connected
    
    Client->>StdioConnector: call_tool(name, args)
    StdioConnector->>stdin: write JSON-RPC request
    stdout-->>StdioConnector: read JSON-RPC response
    StdioConnector-->>Client: tool result
    
    Client->>StdioConnector: disconnect()
    StdioConnector->>StdioCM: stop()
```

Sources:
- [libraries/python/mcp_use/task_managers/stdio.py:8-14]()

### Configuration

The `StdioConnector` defaults to using `npx` if no command is provided [libraries/python/tests/integration/__init__.py:1-1](). It accepts custom environment variables and an error log stream (defaulting to `sys.stderr`) [libraries/python/tests/integration/__init__.py:1-1]().

```python
from mcp_use.client.connectors.stdio import StdioConnector

connector = StdioConnector(
    command="python",
    args=["-m", "my_mcp_server"],
    env={"LOG_LEVEL": "DEBUG"}
)
```

Sources:
- [libraries/python/mcp_use/task_managers/stdio.py:8-14]()
- [libraries/python/tests/integration/__init__.py:1-1]()

---

## HTTP/SSE Transport

### Overview

The HTTP transport supports two variants. The `HttpConnector` automatically attempts a modern bidirectional Streamable HTTP connection first and falls back to SSE (Server-Sent Events) if the server does not support the streamable protocol [libraries/typescript/packages/client/src/transport/http.ts:77-80]().

**Transport Diagram: HTTP/SSE with Fallback**

```mermaid
sequenceDiagram
    participant Connector as "HttpConnector (mcp_use.client.connectors.http)"
    participant StreamableCM as "StreamableHttpConnectionManager"
    participant SseCM as "SseConnectionManager"
    participant Server as MCP Server
    
    Connector->>StreamableCM: start()
    StreamableCM->>Server: POST /mcp (streamable)
    
    alt Streamable HTTP Supported
        Server-->>StreamableCM: 200 OK (bidirectional)
        StreamableCM-->>Connector: (read_stream, write_stream)
    else Streamable HTTP Not Supported (Fallback)
        Server-->>StreamableCM: Error or timeout
        Connector->>SseCM: start()
        SseCM->>Server: GET /sse
        Server-->>SseCM: 200 OK (SSE stream)
        SseCM-->>Connector: (read_stream, write_stream)
    end
```

Sources:
- [libraries/python/mcp_use/task_managers/sse.py:8-14]()
- [libraries/python/mcp_use/task_managers/streamable_http.py:8-14]()
- [libraries/typescript/packages/client/src/transport/http.ts:77-80]()

### Authentication and Security

The `HttpConnector` handles authentication by automatically prepending `Authorization: Bearer` to tokens provided during initialization [libraries/typescript/packages/client/src/transport/http.ts:67-68](). It also ensures the `base_url` is sanitized by removing trailing slashes [libraries/typescript/packages/client/src/transport/http.ts:133-134](). The `HttpConnector` also supports OAuth flows and can detect mixed authentication scenarios [libraries/typescript/packages/client/src/transport/http.ts:114-124]().

Sources:
- [libraries/typescript/packages/client/src/transport/http.ts:67-68]()
- [libraries/typescript/packages/client/src/transport/http.ts:114-124]()
- [libraries/typescript/packages/client/src/transport/http.ts:133-134]()

---

## WebSocket Transport

### Overview

The WebSocket transport provides full-duplex communication. The `WebSocketConnectionManager` handles the low-level socket lifecycle, while the `WebSocketConnector` manages the higher-level MCP message dispatching.

**Internal Entity Mapping: WebSocket Connector**

```mermaid
graph LR
    WSConnector["WebSocketConnector<br/>(mcp_use.client.connectors.websocket.WebSocketConnector)"]
    WSManager["WebSocketConnectionManager<br/>(mcp_use.client.task_managers.websocket.WebSocketConnectionManager)"]
    PendingRequests["pending_requests<br/>(dict[str, asyncio.Future])"]
    
    WSConnector -->|manages| WSManager
    WSConnector -.->|populates| PendingRequests
```

Sources:
- [libraries/python/mcp_use/task_managers/websocket.py:8-14]()
- [libraries/python/tests/unit/test_websocket_connection_manager.py:15-19]()

---

## Connection Lifecycle Management

All connectors utilize `ConnectionManager` subclasses to handle the asynchronous lifecycle of the underlying transport.

### State Transitions

1.  **Disconnected**: Initial state. `_connected` is `False` [libraries/python/tests/unit/test_websocket_connection_manager.py:17-18]().
2.  **Connecting**: `connect()` is called. The connector checks if already connected to prevent duplicate attempts [libraries/python/tests/unit/test_websocket_connection_manager.py:50-53]().
3.  **Connected**: The `ConnectionManager` has successfully established the transport. `_connected` becomes `True` [libraries/python/tests/unit/test_websocket_connection_manager.py:17-18]().
4.  **Initialized**: The MCP `initialize` handshake has completed via the `ClientSession` [libraries/python/tests/unit/test_websocket_connection_manager.py:77-79]().
5.  **Cleanup**: `disconnect()` triggers resource cleanup, ensuring the `ConnectionManager` is stopped and streams are closed [libraries/python/tests/unit/test_websocket_connection_manager.py:77-79]().

Sources:
- [libraries/python/mcp_use/task_managers/base.py:8-14]()
- [libraries/python/mcp_use/task_managers/websocket.py:8-14]()
- [libraries/python/tests/unit/test_websocket_connection_manager.py:17-18]()
- [libraries/python/tests/unit/test_websocket_connection_manager.py:50-53]()
- [libraries/python/tests/unit/test_websocket_connection_manager.py:77-79]()

---

# Page: UI Widgets and MCP-UI

# UI Widgets and MCP-UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/packages/client/src/react/view/ViewRenderer.tsx](libraries/typescript/packages/client/src/react/view/ViewRenderer.tsx)
- [libraries/typescript/packages/client/src/react/view/inject-openai-file-apis.ts](libraries/typescript/packages/client/src/react/view/inject-openai-file-apis.ts)
- [libraries/typescript/packages/client/src/react/view/sandbox-blob-url.ts](libraries/typescript/packages/client/src/react/view/sandbox-blob-url.ts)
- [libraries/typescript/packages/client/src/react/view/types.ts](libraries/typescript/packages/client/src/react/view/types.ts)
- [libraries/typescript/packages/client/src/react/view/view-host-policy.ts](libraries/typescript/packages/client/src/react/view/view-host-policy.ts)
- [libraries/typescript/packages/client/tests/unit/inject-openai-file-apis.test.ts](libraries/typescript/packages/client/tests/unit/inject-openai-file-apis.test.ts)
- [libraries/typescript/packages/client/tests/unit/react/storage-provider.test.ts](libraries/typescript/packages/client/tests/unit/react/storage-provider.test.ts)
- [libraries/typescript/packages/client/tests/unit/view-renderer-handler-stability.test.tsx](libraries/typescript/packages/client/tests/unit/view-renderer-handler-stability.test.tsx)
- [libraries/typescript/packages/client/tests/unit/view-renderer.test.ts](libraries/typescript/packages/client/tests/unit/view-renderer.test.ts)
- [libraries/typescript/packages/inspector/src/client/components/ConnectionSettingsForm.tsx](libraries/typescript/packages/inspector/src/client/components/ConnectionSettingsForm.tsx)
- [libraries/typescript/packages/inspector/src/client/components/mcp-apps/McpAppsViewPanel.tsx](libraries/typescript/packages/inspector/src/client/components/mcp-apps/McpAppsViewPanel.tsx)
- [libraries/typescript/packages/inspector/src/client/components/tools/__tests__/tool-metadata.test.ts](libraries/typescript/packages/inspector/src/client/components/tools/__tests__/tool-metadata.test.ts)
- [libraries/typescript/packages/inspector/src/client/components/tools/tool-metadata.ts](libraries/typescript/packages/inspector/src/client/components/tools/tool-metadata.ts)
- [libraries/typescript/packages/inspector/src/client/components/tools/useToolExecution.ts](libraries/typescript/packages/inspector/src/client/components/tools/useToolExecution.ts)
- [libraries/typescript/packages/inspector/src/client/context/WidgetDebugContext.tsx](libraries/typescript/packages/inspector/src/client/context/WidgetDebugContext.tsx)
- [libraries/typescript/packages/inspector/src/client/hooks/__tests__/useMcpAppsHostContext.test.ts](libraries/typescript/packages/inspector/src/client/hooks/__tests__/useMcpAppsHostContext.test.ts)
- [libraries/typescript/packages/inspector/src/client/hooks/useMcpAppsHostContext.ts](libraries/typescript/packages/inspector/src/client/hooks/useMcpAppsHostContext.ts)
- [libraries/typescript/packages/inspector/src/client/hooks/useViewHostProps.tsx](libraries/typescript/packages/inspector/src/client/hooks/useViewHostProps.tsx)
- [libraries/typescript/packages/inspector/src/client/index.ts](libraries/typescript/packages/inspector/src/client/index.ts)
- [libraries/typescript/packages/inspector/src/client/mcp-apps/__tests__/csp.test.ts](libraries/typescript/packages/inspector/src/client/mcp-apps/__tests__/csp.test.ts)
- [libraries/typescript/packages/inspector/src/client/mcp-apps/csp.ts](libraries/typescript/packages/inspector/src/client/mcp-apps/csp.ts)
- [libraries/typescript/packages/inspector/tests/e2e/connection.test.ts](libraries/typescript/packages/inspector/tests/e2e/connection.test.ts)
- [libraries/typescript/packages/server/examples/views/basic/README.md](libraries/typescript/packages/server/examples/views/basic/README.md)
- [libraries/typescript/packages/server/examples/views/story-writer/README.md](libraries/typescript/packages/server/examples/views/story-writer/README.md)
- [libraries/typescript/packages/server/src/react/components/model-context.tsx](libraries/typescript/packages/server/src/react/components/model-context.tsx)
- [libraries/typescript/packages/server/src/react/components/view-controls.tsx](libraries/typescript/packages/server/src/react/components/view-controls.tsx)
- [libraries/typescript/packages/server/src/react/hooks/use-call-tool.ts](libraries/typescript/packages/server/src/react/hooks/use-call-tool.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-display-mode.ts](libraries/typescript/packages/server/src/react/hooks/use-display-mode.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-files.ts](libraries/typescript/packages/server/src/react/hooks/use-files.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-host-context.ts](libraries/typescript/packages/server/src/react/hooks/use-host-context.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-open-external.ts](libraries/typescript/packages/server/src/react/hooks/use-open-external.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-send-follow-up.ts](libraries/typescript/packages/server/src/react/hooks/use-send-follow-up.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-send-size-changed.ts](libraries/typescript/packages/server/src/react/hooks/use-send-size-changed.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts](libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-view-state.ts](libraries/typescript/packages/server/src/react/hooks/use-view-state.ts)
- [libraries/typescript/packages/server/src/react/hooks/use-view-theme.ts](libraries/typescript/packages/server/src/react/hooks/use-view-theme.ts)
- [libraries/typescript/packages/server/src/react/index.ts](libraries/typescript/packages/server/src/react/index.ts)
- [libraries/typescript/packages/server/src/react/runtime/model-context-store.ts](libraries/typescript/packages/server/src/react/runtime/model-context-store.ts)
- [libraries/typescript/packages/server/src/react/runtime/view-runtime-context.tsx](libraries/typescript/packages/server/src/react/runtime/view-runtime-context.tsx)
- [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts](libraries/typescript/packages/server/src/react/runtime/view-runtime.ts)
- [libraries/typescript/packages/server/src/react/types/result-types.ts](libraries/typescript/packages/server/src/react/types/result-types.ts)
- [libraries/typescript/packages/server/tests/fixtures/react-register-tools-details.ts](libraries/typescript/packages/server/tests/fixtures/react-register-tools-details.ts)
- [libraries/typescript/packages/server/tests/fixtures/react-register-tools.ts](libraries/typescript/packages/server/tests/fixtures/react-register-tools.ts)
- [libraries/typescript/packages/server/tests/react-bridge.test.tsx](libraries/typescript/packages/server/tests/react-bridge.test.tsx)
- [libraries/typescript/packages/server/tests/react-type-level-empty.test.ts](libraries/typescript/packages/server/tests/react-type-level-empty.test.ts)
- [libraries/typescript/packages/server/tests/react-type-level-register.test.ts](libraries/typescript/packages/server/tests/react-type-level-register.test.ts)

</details>



## Purpose and Scope

This document covers the development of interactive UI views for MCP servers using React and TypeScript in the `mcp-use` framework. These views, often referred to as "MCP Apps," allow users to interact with data through rich visual interfaces rather than plain text. The system leverages the **MCP Apps Extension** protocol for secure, sandboxed communication between the host application (e.g., ChatGPT, MCP Inspector) and the view iframe [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:1-15]().

For information about building the server logic, see [Creating MCP Servers (TypeScript)](/4.3). For the build tool that bundles views, see [Build CLI (mcp-use)](/5.2).

---

## UI View Architecture Overview

The system uses a double-iframe sandbox architecture. Views are authored as React components in a dedicated `views/` directory, discovered by the build system, and bundled into standalone HTML documents [libraries/typescript/packages/server/examples/views/basic/README.md:10-11](). These views are served via MCP resources, specifically synthesized by `synthesizeViewDocument` which injects the necessary bootstrap logic and asset paths [libraries/typescript/packages/server/src/views/document.ts:132-161]().

At runtime, the `bootstrapView` function establishes a JSON-RPC bridge using the `@modelcontextprotocol/ext-apps` `App` class over a `PostMessageTransport` [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:1-6]().

### Data Flow: From Tool to View

The framework bridges the gap between the LLM's tool selection and the React rendering cycle.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM["LLM Agent"]
        TC["Tool Call (arguments)"]
        LLM --> TC
    end

    subgraph "Code Entity Space (MCP Server)"
        MCPS["MCPServer [src/index.ts]"]
        TOOL["server.tool()"]
        BINDER["view: { name: 'product-view' }"]
        
        MCPS --> TOOL
        TOOL --> BINDER
    end

    subgraph "UI Space (React View)"
        COMP["View Component [views/product-view/view.tsx]"]
        HOOK["useToolContext() Hook"]
        STORE["ModelContextStore [runtime/model-context-store.ts]"]
        
        COMP --> HOOK
        COMP --> STORE
    end

    TC -->|invokes| TOOL
    BINDER -->|triggers render| COMP
    HOOK -->|reads| TC
```

**Sources:** [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:89-124](), [libraries/typescript/packages/server/examples/views/basic/README.md:9-38](), [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:160-170]()

---

## The useToolContext Hook

The `useToolContext` hook is the primary interface for reading the invocation data that rendered the current view. It tracks the lifecycle of the tool call from `pending` (while the model is generating arguments) to `ready` or `error` [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:60-63]().

### Hook State Machine

| Status | Data Available | Description |
|:---|:---|:---|
| `pending` | `toolInput` (partial) | The model is currently streaming arguments. Partial and complete notifications replace the same snapshot [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:17-25](). |
| `ready` | `toolOutput`, `content`, `meta` | The first structured result latches a terminal state. `toolOutput` contains the typed `structuredContent` [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:28-38](). |
| `error` | `error`, `content` | The tool execution returned `isError: true`. `ToolError` exposes the message [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:41-49](). |

**Sources:** [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:10-51](), [libraries/typescript/packages/server/tests/react-bridge.test.tsx:141-195](), [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:32-50]()

---

## Interactivity and Host Integration

Views interact with the MCP server and the host environment through specialized hooks.

### Interaction Sequence: useCallTool

`useCallTool` allows a view to invoke other MCP tools on the same server. This is mediated by the `App` bridge, which sends a `callServerTool` request to the host [libraries/typescript/packages/server/src/react/hooks/use-call-tool.ts:23-26]().

```mermaid
sequenceDiagram
    participant V as "View [useCallTool]"
    participant R as "McpAppRuntime [view-runtime.ts]"
    participant H as "Host (e.g. ChatGPT / Inspector)"
    participant S as "MCP Server [src/index.ts]"

    V->>R: callServerTool(name, args)
    R->>H: AppBridge.oncalltool
    H->>S: MCP: tools/call
    S-->>H: CallToolResult
    H-->>R: Tool Result Payload
    R-->>V: Update CallToolHandle (data/status)
```

**Sources:** [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:215-216](), [libraries/typescript/packages/client/src/react/view/ViewRenderer.tsx:88-103](), [libraries/typescript/packages/server/tests/react-bridge.test.tsx:88-99]()

### Key Host Hooks

| Hook | Purpose |
|:---|:---|
| `useDisplayMode` | Negotiates and requests "fullscreen", "inline", or "pip" modes [libraries/typescript/packages/server/src/react/hooks/use-display-mode.ts:27-42](). |
| `useSendFollowUp` | Sends a text prompt back to the model to trigger a new conversation turn [libraries/typescript/packages/server/src/react/hooks/use-send-follow-up.ts:34-40](). |
| `useOpenExternal` | Requests the host to open a URL in a new browser tab or external handler [libraries/typescript/packages/server/src/react/hooks/use-open-external.ts:33-35](). |
| `useFiles` | Accesses ChatGPT-specific file upload and download APIs [libraries/typescript/packages/server/src/react/hooks/use-files.ts:28-43](). |
| `useSendSizeChanged` | Manually notifies the host of view dimensions, useful when `autoResize` is disabled [libraries/typescript/packages/server/src/react/hooks/use-send-size-changed.ts:60-66](). |

**Sources:** [libraries/typescript/packages/server/src/react/index.ts:22-42](), [libraries/typescript/packages/server/src/react/runtime/view-runtime.ts:102-134]()

---

## ModelContext and View State

To ensure the LLM understands what the user is seeing in the UI, `mcp-use` provides mechanisms to push UI context back to the model.

### ModelContext Component
The `<ModelContext>` component registers UI descriptions in a hierarchical tree. This tree serializes into an indented markdown list under `_uiContext` and is sent to the host via `ui/update-model-context` [libraries/typescript/packages/server/src/react/components/model-context.tsx:27-57]().

### useViewState Hook
`useViewState` manages JSON-serializable state that is synchronized with the `ModelContextStore`. When the state changes, the framework batches the update and flushes it to the host to keep the model's "vision" of the UI updated [libraries/typescript/packages/server/src/react/hooks/use-view-state.ts:37-40]().

**Sources:** [libraries/typescript/packages/server/src/react/components/model-context.tsx:58-84](), [libraries/typescript/packages/server/src/react/runtime/model-context-store.ts:15-16]()

---

## Implementation Example: View-Bound Tool

A view is typically bound to a tool via the `view` configuration in the tool definition. The framework uses TypeScript module augmentation to provide type safety for tool inputs and outputs within the view [libraries/typescript/packages/server/examples/views/basic/README.md:59-81]().

```typescript
// src/index.ts (Server)
export const searchFruits = server.tool(
  {
    name: "search-fruits",
    outputSchema: z.object({ query: z.string(), items: z.array(z.string()) }),
    view: {
      name: "product-search-result",
      description: "A grid of fruit search results"
    }
  },
  async ({ query }) => ({
    structuredContent: { query, items: ["apple", "banana"] }
  })
);
```

```tsx
// views/product-search-result/view.tsx (Client)
import { useToolContext, ModelContext, ThemeProvider, ViewControls } from "mcp-use/react";

export default function FruitGridView() {
  // Types are inferred from the exported 'searchFruits' ref in mcp-env.d.ts
  const view = useToolContext<"search-fruits">();

  if (view.status === "pending") return <div>Searching...</div>;
  if (view.status === "error") return <div>Error: {view.error.message}</div>;

  return (
    <ThemeProvider>
      <ViewControls debugger>
        <ModelContext content={`Viewing results for ${view.toolOutput.query}`}>
          <div className="grid">
            {view.toolOutput.items.map(item => <div key={item}>{item}</div>)}
          </div>
        </ModelContext>
      </ViewControls>
    </ThemeProvider>
  );
}
```

**Sources:** [libraries/typescript/packages/server/examples/views/basic/README.md:118-131](), [libraries/typescript/packages/server/src/react/hooks/use-tool-context.ts:72-85](), [libraries/typescript/packages/server/src/react/components/view-controls.tsx:63-67]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/server/deployment/bun.mdx](docs/typescript/server/deployment/bun.mdx)
- [docs/typescript/server/deployment/cloudflare-workers.mdx](docs/typescript/server/deployment/cloudflare-workers.mdx)
- [docs/typescript/server/deployment/deno.mdx](docs/typescript/server/deployment/deno.mdx)
- [docs/typescript/server/deployment/hono.mdx](docs/typescript/server/deployment/hono.mdx)
- [docs/typescript/server/deployment/railway.mdx](docs/typescript/server/deployment/railway.mdx)
- [docs/typescript/server/deployment/runtime-patterns.mdx](docs/typescript/server/deployment/runtime-patterns.mdx)
- [docs/typescript/server/deployment/supabase.mdx](docs/typescript/server/deployment/supabase.mdx)
- [docs/typescript/server/deployment/vercel.mdx](docs/typescript/server/deployment/vercel.mdx)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



This page covers the high-level configuration architecture and deployment strategies for MCP applications in both Python and TypeScript. It explains how configuration flows from files and environment variables into runtime systems, and the various deployment targets and workflows available.

For detailed configuration file formats and schema documentation, see [Configuration Files and Formats](#7.1). For authentication mechanisms including OAuth and bearer tokens, see [Authentication](#7.2). For step-by-step guides to deploying TypeScript MCP servers to edge platforms, see [Deploying to Edge Functions](#7.3). For isolated cloud execution using E2B, see [Sandboxed Execution](#7.4).

## Configuration Architecture

The `mcp-use` framework uses declarative configuration to define MCP servers, connection parameters, and runtime options. The TypeScript SDK utilizes a unified client and server stack migrated to the official MCP TypeScript SDK v2, supporting automatic protocol negotiation.

### Configuration Flow Architecture

```mermaid
graph TD
    subgraph "Configuration Sources"
        ConfigFile["Configuration Files<br/>mcp-config.json"]
        EnvVars["Environment Variables<br/>MCP_URL, MCP_TOKEN"]
        RuntimeArgs["Runtime Arguments<br/>MCPClient options"]
    end

    subgraph "TypeScript Server Configuration"
        TSConfig["ServerConfig<br/>name, version, basePath, logging, oauth, skills"]
        MCPServerClass["MCPServer Class"]
    end

    subgraph "TypeScript Client Configuration"
        ClientConfig["MCPClientConfig<br/>{mcpServers: {...}}"]
        ClientLoad["loadConfigFile()"]
        MCPClientClass["MCPClient Class"]
    end

    subgraph "Connection Management"
        TSConnect["client.connect(name)"]
        TSConnectAll["client.connectAll()"]
        TSConnection["MCPConnection Instance"]
    end

    subgraph "Runtime System"
        Protocol["Protocol Negotiation<br/>auto / legacy / modern"]
        Tools["Tool Registry"]
        Resources["Resource Registry"]
        Prompts["Prompt Registry"]
    end

    ConfigFile --> ClientLoad
    ClientLoad --> ClientConfig
    EnvVars --> ClientConfig
    RuntimeArgs --> ClientConfig

    ClientConfig --> MCPClientClass
    MCPClientClass --> TSConnect
    MCPClientClass --> TSConnectAll

    TSConnect --> TSConnection
    TSConnectAll --> TSConnection

    TSConnection --> Protocol
    Protocol --> Tools
    Protocol --> Resources
    Protocol --> Prompts

    EnvVars --> TSConfig
    TSConfig --> MCPServerClass
```

**Configuration Flow Diagram**: Shows how configuration moves from files and environment variables through the `MCPServer` and `MCPClient` to active protocol connections.
Sources: [libraries/typescript/packages/server/src/config.ts:12-179](), [libraries/typescript/packages/server/src/server.ts:30](), [libraries/typescript/packages/server/src/index.ts:92]()

### Configuration Primitives

| Category | Key Code Entities | Purpose |
|----------|-------------------|---------|
| **Server Identity** | `name`, `version`, `title`, `description`, `websiteUrl`, `icons`, `favicon` | Defines the server's public metadata for clients. [libraries/typescript/packages/server/src/config.ts:14-92]() |
| **Server Network** | `basePath`, `host`, `port`, `allowedHosts`, `allowedOrigins` | Configures the server's HTTP endpoint, listening address, and host/origin validation. [libraries/typescript/packages/server/src/config.ts:93-140]() |
| **Server Features** | `logging`, `oauth`, `skills`, `publicLandingPage`, `legacy` | Controls logging verbosity, OAuth integration, skills runtime, landing page access, and legacy protocol handling. [libraries/typescript/packages/server/src/config.ts:150-179](), [libraries/typescript/packages/server/src/index.ts:92-100]() |
| **Client** | `MCPClient` | Root class for managing multiple server configurations. |
| **Connection** | `MCPConnection` | Active session for calling tools and reading resources. |
| **Protocol** | `protocolNegotiation` | Configures `auto`, `legacy`, or `modern` handshake modes. |
| **Auth** | `authToken`, `oauth` | Manages Bearer tokens and OAuth2 client settings. |

Sources: [libraries/typescript/packages/server/src/config.ts:12-179](), [libraries/typescript/packages/server/src/index.ts:92-100]()

## Deployment Architecture

The framework supports local development and deployment to various edge and Node.js environments.

### Deployment Pipeline

```mermaid
graph TD
    subgraph "Local Development"
        Source["index.ts<br/>MCPServer export"]
        Dev["npm run dev<br/>mcp-use dev"]
    end

    subgraph "Build & Verification"
        Build["npm run build"]
        TypeCheck["npm run typecheck"]
        Dist[".mcp-use/build/"]
    end

    subgraph "Deployment Targets"
        Supabase["Supabase Edge Functions"]
        CloudflareWorkers["Cloudflare Workers"]
        Vercel["Vercel Edge Functions"]
        DenoDeploy["Deno Deploy"]
        Railway["Railway"]
        Bun["Bun"]
        Hono["Hono Adapters"]
        Nextjs["Next.js API Routes"]
        Nodejs["Self-Hosted Node.js"]
    end

    Source --> Dev
    Source --> Build
    Build --> TypeCheck
    TypeCheck --> Dist

    Dist --> Supabase
    Dist --> CloudflareWorkers
    Dist --> Vercel
    Dist --> DenoDeploy
    Dist --> Railway
    Dist --> Bun
    Dist --> Hono
    Dist --> Nextjs
    Dist --> Nodejs
```

**Deployment Architecture Diagram**: Illustrates the path from source code to various production runtimes.
Sources: [libraries/typescript/packages/server/tsup.config.ts:23-58](), [docs/typescript/server/deployment/supabase.mdx](), [docs/typescript/server/deployment/cloudflare-workers.mdx](), [docs/typescript/server/deployment/vercel.mdx](), [docs/typescript/server/deployment/deno.mdx](), [docs/typescript/server/deployment/railway.mdx](), [docs/typescript/server/deployment/bun.mdx](), [docs/typescript/server/deployment/hono.mdx](), [libraries/typescript/packages/server/src/next/index.ts]()

### Deployment Workflows

*   **Edge Functions**: Platforms like Supabase, Cloudflare Workers, Vercel, and Deno Deploy are supported. The TypeScript server package is built with `tsup` to produce optimized bundles for these environments [libraries/typescript/packages/server/tsup.config.ts:23-58]().
*   **Node.js**: A self-contained root bundle (`index-node.ts`) is provided for Node.js environments, inlining dependencies like Hono and the MCP SDK for faster cold starts [libraries/typescript/packages/server/tsup.config.ts:76-104]().
*   **Static Assets**: When assets are hosted separately, `MCP_ASSETS_URL` is used to rewrite manifest paths.

Sources: [libraries/typescript/packages/server/tsup.config.ts:23-104](), [docs/typescript/server/deployment/supabase.mdx](), [docs/typescript/server/deployment/cloudflare-workers.mdx](), [docs/typescript/server/deployment/vercel.mdx]()

## Environment Variables and Security

Configuration for production environments is primarily handled through environment variables to manage endpoints and security policies.

### Key Environment Variables

| Variable | Purpose |
|----------|---------|
| `MCP_USE_LOG_LEVEL` | Overrides the configured logging level (`info`, `debug`, `trace`). [libraries/typescript/packages/server/src/logging.ts:98-104]() |
| `MCP_USE_ANONYMIZED_TELEMETRY` | Disables anonymous usage capture when set to `false`. [libraries/typescript/packages/server/src/usage.ts:76-94]() |
| `MCP_USE_TELEMETRY_PROJECT_ID` | Specifies a project ID for telemetry, overriding auto-generated IDs. [libraries/typescript/packages/server/src/usage.ts:117]() |
| `MCP_USE_TELEMETRY_VALIDATION_ID` | Used for telemetry validation during testing. [libraries/typescript/packages/server/src/usage.ts:179]() |
| `HOST` | Overrides the default listen host for the server. [libraries/typescript/packages/server/src/config.ts:107]() |
| `PORT` | Overrides the default listen port for the server. [libraries/typescript/packages/server/src/config.ts:120]() |

Sources: [libraries/typescript/packages/server/src/logging.ts:98-104](), [libraries/typescript/packages/server/src/usage.ts:76-170](), [libraries/typescript/packages/server/src/config.ts:107-123]()

### Content Security Policy (CSP)
MCP App Views run in sandboxed iframes. The framework merges CSP settings from the tool's `view.csp` configuration, global environment variables, and automatic appends based on the server's origin.

Sources: [libraries/typescript/packages/server/src/tools.ts:32-37]()

## Runtime Environments

The TypeScript SDK selects different implementations based on the runtime:
*   **Node.js**: Provides full functionality including filesystem access for configuration and the skills runtime.
*   **Browser**: Limited to `HTTP` transport and browser-native OAuth.
*   **Edge Runtimes (Workers, Deno, Bun)**: Optimized for stateless, serverless execution. The `tsup` configuration specifically targets these environments by splitting bundles and avoiding Node.js built-ins where possible [libraries/typescript/packages/server/tsup.config.ts:23-58]().

Sources: [libraries/typescript/packages/server/tsup.config.ts:23-104]()

---

# Page: Configuration Files and Formats

# Configuration Files and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context7.json](context7.json)
- [docs/typescript/api-reference/react/modelcontext.mdx](docs/typescript/api-reference/react/modelcontext.mdx)
- [docs/typescript/api-reference/react/useviewstate.mdx](docs/typescript/api-reference/react/useviewstate.mdx)
- [docs/typescript/api-reference/react/usewidget.mdx](docs/typescript/api-reference/react/usewidget.mdx)
- [docs/typescript/mcp-apps/model-context.mdx](docs/typescript/mcp-apps/model-context.mdx)
- [libraries/python/mcp_use/client.py](libraries/python/mcp_use/client.py)
- [libraries/python/mcp_use/config.py](libraries/python/mcp_use/config.py)
- [libraries/python/mcp_use/connectors/base.py](libraries/python/mcp_use/connectors/base.py)
- [libraries/python/mcp_use/connectors/http.py](libraries/python/mcp_use/connectors/http.py)
- [libraries/python/mcp_use/connectors/sandbox.py](libraries/python/mcp_use/connectors/sandbox.py)
- [libraries/python/mcp_use/connectors/stdio.py](libraries/python/mcp_use/connectors/stdio.py)
- [libraries/python/mcp_use/connectors/websocket.py](libraries/python/mcp_use/connectors/websocket.py)
- [libraries/python/mcp_use/session.py](libraries/python/mcp_use/session.py)
- [libraries/python/tests/unit/test_client.py](libraries/python/tests/unit/test_client.py)
- [libraries/python/tests/unit/test_config.py](libraries/python/tests/unit/test_config.py)
- [libraries/python/tests/unit/test_http_connector.py](libraries/python/tests/unit/test_http_connector.py)
- [libraries/python/tests/unit/test_sandbox_connector.py](libraries/python/tests/unit/test_sandbox_connector.py)
- [libraries/python/tests/unit/test_session.py](libraries/python/tests/unit/test_session.py)
- [libraries/python/tests/unit/test_stdio_connector.py](libraries/python/tests/unit/test_stdio_connector.py)
- [libraries/typescript/packages/server/examples/views/view-state/README.md](libraries/typescript/packages/server/examples/views/view-state/README.md)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



This document describes the configuration file formats and options for both Python and TypeScript implementations of `mcp-use`. Configuration files define MCP server connections, authentication, transport protocols, and runtime options.

## Overview

`mcp-use` utilizes structured configuration formats to bridge the gap between human-readable settings and the internal code entities that manage connections.

Title: Configuration Data Flow
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserConfig["config.json / process.env"]
        ServerDef["'How do I connect to my server?'"]
    end

    subgraph "Code Entity Space"
        ConfigLoader["mcp_use.client.config.load_config_file()"]
        ConnectorFactory["create_connector_from_config()"]
        ServerInstance["MCPServer (TS) / MCPClient (Py)"]
        SessionStore["InMemorySessionStore / RedisSessionStore"]
    end

    UserConfig --> ConfigLoader
    ServerDef --> ServerInstance
    ConfigLoader --> ConnectorFactory
    ServerInstance --> SessionStore
```
Sources: [libraries/python/mcp_use/client.py:6-7](), [libraries/python/mcp_use/connectors/http.py:6-6]()

## TypeScript Server Configuration

In the TypeScript SDK, `MCPServer` is configured via a `ServerConfig` object passed to the constructor [libraries/typescript/packages/server/src/server.ts:30-30](). This configuration handles identity, network settings, and validation.

### Basic Server Identity
Identity properties are defined in `BaseServerConfig` and reported to clients in MCP implementation metadata [libraries/typescript/packages/server/src/config.ts:13-17]().

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Internal machine-readable name reported during negotiation [libraries/typescript/packages/server/src/config.ts:15-15](). |
| `version` | `string` | Server version reported to clients [libraries/typescript/packages/server/src/config.ts:17-17](). |
| `title` | `string` | Human-readable display name (falls back to `name`) [libraries/typescript/packages/server/src/config.ts:19-19](). |
| `instructions` | `string` | Usage instructions surfaced to the model by clients [libraries/typescript/packages/server/src/config.ts:93-94](). |
| `basePath` | `string` | Route path the MCP endpoint is served on. Defaults to `"/mcp"` [libraries/typescript/packages/server/src/config.ts:96-106](). |

### Network and Security Settings
The server configuration includes fields for binding and DNS-rebinding protection [libraries/typescript/packages/server/src/config.ts:108-140]().

*   **Host/Port Binding**: The server uses `host` (default `127.0.0.1`) and `port` (default `3000`) for the `listen()` method [libraries/typescript/packages/server/src/config.ts:108-123]().
*   **Validation**: `allowedHosts` and `allowedOrigins` provide DNS-rebinding and CSRF protection [libraries/typescript/packages/server/src/config.ts:125-140]().

Title: TypeScript Server Configuration Mapping
```mermaid
graph TD
    subgraph "Config Entity (config.ts)"
        ServerConfig["ServerConfig Interface"]
        LoggingOptions["LoggingOptions"]
        BaseServerConfig["BaseServerConfig"]
    end

    subgraph "Implementation Entity (server.ts)"
        MCPServer["class MCPServer"]
        listen["method listen()"]
        fetch["method fetch()"]
    end

    ServerConfig --> MCPServer
    BaseServerConfig -- "provides name/version" --> MCPServer
    ServerConfig -- "port/host" --> listen
    LoggingOptions -- "configures" --> MCPServer
```
Sources: [libraries/typescript/packages/server/src/config.ts:13-180](), [libraries/typescript/packages/server/src/server.ts:30-31]()

## Python Client Configuration

The Python SDK uses a JSON-based configuration format typically stored in a `mcpServers` object, compatible with standard MCP hosts [libraries/python/tests/unit/test_client.py:30-31]().

The `MCPClient` class can be initialized with a configuration dictionary or a path to a JSON configuration file [libraries/python/tests/unit/test_client.py:46-57]().

```python
from mcp_use.client.client import MCPClient

# From config file
client = MCPClient.from_config_file("config.json")

# From dictionary
client = MCPClient(config={
    "mcpServers": {
        "sqlite": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-sqlite", "--db", "test.db"]
        }
    }
})
```
Sources: [libraries/python/tests/unit/test_client.py:66-84](), [libraries/python/client.py:6-7]()

### Configuration to Connector Mapping
The Python SDK determines which connector class to instantiate based on the keys present in the configuration dictionary.

Title: Python Connector Factory Mapping
| Connector Type | Key Required | Code Entity |
|----------------|--------------|-------------|
| Stdio | `command` | `mcp_use.client.connectors.stdio.StdioConnector` |
| HTTP/SSE | `url` | `mcp_use.client.connectors.http.HttpConnector` |
| WebSocket | `ws_url` | `mcp_use.client.connectors.websocket.WebSocketConnector` |

Sources: [libraries/python/tests/unit/test_http_connector.py:24-28](), [libraries/python/mcp_use/connectors/http.py:13-13](), [libraries/python/mcp_use/connectors/stdio.py:6-6]()

### HTTP Connector Configuration
The `HttpConnector` supports standard URL and authentication headers [libraries/python/tests/unit/test_http_connector.py:24-64]().

*   **base_url**: The target MCP server endpoint. Trailing slashes are automatically removed [libraries/python/tests/unit/test_http_connector.py:76-79]().
*   **auth**: Accepts a string token which is converted into a `BearerAuth` header [libraries/python/tests/unit/test_http_connector.py:34-41]().
*   **headers**: Custom dictionary of HTTP headers [libraries/python/tests/unit/test_http_connector.py:47-58]().

Sources: [libraries/python/mcp_use/connectors/http.py:13-13](), [libraries/python/tests/unit/test_http_connector.py:22-80]()

### Stdio Connector Configuration
The `StdioConnector` manages local child processes.

*   **command**: The executable to run (e.g., `npx` or `python`).
*   **args**: List of command-line arguments.
*   **env**: Dictionary of environment variables for the child process.

Sources: [libraries/python/mcp_use/connectors/stdio.py:6-6]()

## Legacy Compatibility and Migrations

The Python SDK includes a set of deprecated modules to maintain backward compatibility with version 1.x. These modules issue warnings and point to the new `mcp_use.client` namespace.

| Deprecated Module | New Module |
|-------------------|------------|
| `mcp_use.client` | `mcp_use.client.client.MCPClient` |
| `mcp_use.connectors.base` | `mcp_use.client.connectors.base.BaseConnector` |
| `mcp_use.connectors.http` | `mcp_use.client.connectors.http.HttpConnector` |

Sources: [libraries/python/mcp_use/client.py:1-18](), [libraries/python/mcp_use/connectors/base.py:1-18](), [libraries/python/mcp_use/connectors/http.py:1-18]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/server/authentication/index.mdx](docs/typescript/server/authentication/index.mdx)
- [docs/typescript/server/authentication/providers/auth0.mdx](docs/typescript/server/authentication/providers/auth0.mdx)
- [docs/typescript/server/authentication/providers/custom.mdx](docs/typescript/server/authentication/providers/custom.mdx)
- [docs/typescript/server/authentication/providers/keycloak.mdx](docs/typescript/server/authentication/providers/keycloak.mdx)
- [docs/typescript/server/authentication/providers/supabase.mdx](docs/typescript/server/authentication/providers/supabase.mdx)
- [docs/typescript/server/authentication/providers/workos.mdx](docs/typescript/server/authentication/providers/workos.mdx)
- [docs/typescript/server/authentication/user-context.mdx](docs/typescript/server/authentication/user-context.mdx)
- [libraries/python/mcp_use/agents/middleware/tool_error_middleware.py](libraries/python/mcp_use/agents/middleware/tool_error_middleware.py)
- [libraries/python/mcp_use/client/auth/oauth_callback.py](libraries/python/mcp_use/client/auth/oauth_callback.py)
- [libraries/python/mcp_use/client/connectors/http.py](libraries/python/mcp_use/client/connectors/http.py)
- [libraries/python/mcp_use/client/connectors/sandbox.py](libraries/python/mcp_use/client/connectors/sandbox.py)
- [libraries/python/mcp_use/errors/error_formatting.py](libraries/python/mcp_use/errors/error_formatting.py)
- [libraries/typescript/packages/client/src/auth/callback.ts](libraries/typescript/packages/client/src/auth/callback.ts)
- [libraries/typescript/packages/client/src/auth/popup.ts](libraries/typescript/packages/client/src/auth/popup.ts)
- [libraries/typescript/packages/client/src/telemetry/events.ts](libraries/typescript/packages/client/src/telemetry/events.ts)
- [libraries/typescript/packages/client/tests/unit/auth/callback.test.ts](libraries/typescript/packages/client/tests/unit/auth/callback.test.ts)
- [libraries/typescript/packages/client/tests/unit/auth/oauth-session-store.test.ts](libraries/typescript/packages/client/tests/unit/auth/oauth-session-store.test.ts)
- [libraries/typescript/packages/server/examples/auth/README.md](libraries/typescript/packages/server/examples/auth/README.md)
- [libraries/typescript/packages/server/examples/auth/auth0/src/index.ts](libraries/typescript/packages/server/examples/auth/auth0/src/index.ts)
- [libraries/typescript/packages/server/examples/auth/clerk/.env.example](libraries/typescript/packages/server/examples/auth/clerk/.env.example)
- [libraries/typescript/packages/server/examples/auth/clerk/README.md](libraries/typescript/packages/server/examples/auth/clerk/README.md)
- [libraries/typescript/packages/server/examples/auth/clerk/src/index.ts](libraries/typescript/packages/server/examples/auth/clerk/src/index.ts)
- [libraries/typescript/packages/server/examples/auth/keycloak/.env.example](libraries/typescript/packages/server/examples/auth/keycloak/.env.example)
- [libraries/typescript/packages/server/examples/auth/keycloak/README.md](libraries/typescript/packages/server/examples/auth/keycloak/README.md)
- [libraries/typescript/packages/server/examples/auth/keycloak/src/index.ts](libraries/typescript/packages/server/examples/auth/keycloak/src/index.ts)
- [libraries/typescript/packages/server/examples/auth/supabase/.env.example](libraries/typescript/packages/server/examples/auth/supabase/.env.example)
- [libraries/typescript/packages/server/examples/auth/supabase/README.md](libraries/typescript/packages/server/examples/auth/supabase/README.md)
- [libraries/typescript/packages/server/examples/auth/supabase/package.json](libraries/typescript/packages/server/examples/auth/supabase/package.json)
- [libraries/typescript/packages/server/examples/auth/supabase/src/auth-routes.ts](libraries/typescript/packages/server/examples/auth/supabase/src/auth-routes.ts)
- [libraries/typescript/packages/server/examples/auth/supabase/src/index.ts](libraries/typescript/packages/server/examples/auth/supabase/src/index.ts)
- [libraries/typescript/packages/server/examples/auth/workos/src/index.ts](libraries/typescript/packages/server/examples/auth/workos/src/index.ts)
- [libraries/typescript/packages/server/src/oauth/auth0.ts](libraries/typescript/packages/server/src/oauth/auth0.ts)
- [libraries/typescript/packages/server/src/oauth/clerk.ts](libraries/typescript/packages/server/src/oauth/clerk.ts)
- [libraries/typescript/packages/server/src/oauth/guards.ts](libraries/typescript/packages/server/src/oauth/guards.ts)
- [libraries/typescript/packages/server/src/oauth/internal.ts](libraries/typescript/packages/server/src/oauth/internal.ts)
- [libraries/typescript/packages/server/src/oauth/jwt.ts](libraries/typescript/packages/server/src/oauth/jwt.ts)
- [libraries/typescript/packages/server/src/oauth/keycloak.ts](libraries/typescript/packages/server/src/oauth/keycloak.ts)
- [libraries/typescript/packages/server/src/oauth/provider.ts](libraries/typescript/packages/server/src/oauth/provider.ts)
- [libraries/typescript/packages/server/src/oauth/supabase.ts](libraries/typescript/packages/server/src/oauth/supabase.ts)
- [libraries/typescript/packages/server/src/oauth/workos.ts](libraries/typescript/packages/server/src/oauth/workos.ts)
- [libraries/typescript/packages/server/tests/oauth-core.test.ts](libraries/typescript/packages/server/tests/oauth-core.test.ts)
- [libraries/typescript/packages/server/tests/oauth-direct-providers.test.ts](libraries/typescript/packages/server/tests/oauth-direct-providers.test.ts)
- [libraries/typescript/packages/server/tests/oauth-direct.e2e.test.ts](libraries/typescript/packages/server/tests/oauth-direct.e2e.test.ts)
- [libraries/typescript/packages/server/tests/oauth-introspection.test.ts](libraries/typescript/packages/server/tests/oauth-introspection.test.ts)
- [libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts](libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts)
- [libraries/typescript/packages/server/tests/oauth-wiring-types.test.ts](libraries/typescript/packages/server/tests/oauth-wiring-types.test.ts)

</details>



This page documents the authentication mechanisms in the `mcp-use` framework for both Python and TypeScript SDKs. Authentication enables secure connections to MCP servers that require authorization, including static bearer tokens and dynamic OAuth2 flows.

## Overview

The `mcp-use` framework supports multiple authentication layers to secure connections between clients and MCP servers:

- **Bearer Token Authentication**: Static API tokens passed in HTTP headers.
- **OAuth2 Providers**: Dynamic token acquisition and verification supporting providers like WorkOS, Supabase, Auth0, Clerk, and Keycloak.
- **JWT Verification**: Built-in verification for JSON Web Tokens, including JWKS (JSON Web Key Set) support.
- **Mixed-Auth Support**: Capability to detect OAuth requirements after an anonymous connection, allowing optional authentication [libraries/typescript/packages/client/src/react/types.ts:182-187]().

```mermaid
graph TB
    subgraph "Client Space"
        PyClient["Python HttpConnector"]
        TSClient["TypeScript MCPClient"]
        ReactHook["useMcp Hook"]
    end
    
    subgraph "Authentication Logic"
        OAuthFlow["OAuth Flow Handler"]
        JWTVer["JWT Verifier"]
        BrowserProv["BrowserOAuthClientProvider"]
    end
    
    subgraph "Provider Space"
        WorkOS["WorkOS"]
        Supabase["Supabase"]
        Auth0["Auth0"]
        Keycloak["Keycloak"]
        Clerk["Clerk"]
        Scalekit["Scalekit"]
    end
    
    PyClient --> OAuthFlow
    TSClient --> OAuthFlow
    ReactHook --> BrowserProv
    BrowserProv --> OAuthFlow
    OAuthFlow --> JWTVer
    JWTVer -.->|"Fetch JWKS"| WorkOS
    JWTVer -.->|"Fetch JWKS"| Supabase
    JWTVer -.->|"Fetch JWKS"| Auth0
    JWTVer -.->|"Fetch JWKS"| Keycloak
    JWTVer -.->|"Fetch JWKS"| Clerk
    JWTVer -.->|"Fetch JWKS"| Scalekit
```

**Sources**: [libraries/python/mcp_use/client/connectors/http.py:31-87](), [libraries/typescript/packages/server/src/oauth/provider.ts:45-47](), [libraries/typescript/packages/client/src/auth/browser.ts:86-134]()

---

## Python Authentication Implementation

### Bearer Token Authentication
The `HttpConnector` class in Python handles bearer tokens by wrapping them in a `BearerAuth` object. This token is automatically injected into the `Authorization` header for all requests [libraries/python/mcp_use/client/connectors/http.py:97-100]().

### OAuth2 Flow (Python)
The Python SDK implements the OAuth2 authorization code flow using a local callback server to capture the redirect from the authorization server [libraries/python/mcp_use/client/auth/oauth_callback.py:27-40]().

1.  **Start**: `OAuthCallbackServer.start()` launches a local Uvicorn instance [libraries/python/mcp_use/client/auth/oauth_callback.py:42-56]().
2.  **Capture**: The `callback` route captures the `code`, `state`, and potential errors from the query parameters [libraries/python/mcp_use/client/auth/oauth_callback.py:87-98]().
3.  **Queue**: Data is passed back to the main client flow via an `asyncio.Queue` [libraries/python/mcp_use/client/auth/oauth_callback.py:110-112]().

**Sources**: [libraries/python/mcp_use/client/auth/oauth_callback.py:27-124](), [libraries/python/mcp_use/client/connectors/http.py:139-160]()

---

## TypeScript Authentication Implementation

The TypeScript SDK features a robust server-side authentication system based on the `OAuthProvider` interface [libraries/typescript/packages/server/src/oauth/provider.ts:46]() and a specialized React hook for browser clients.

### Browser Authentication (`useMcp`)
For browser environments, the `useMcp` hook manages the authentication lifecycle, supporting both popup and redirect flows [libraries/typescript/packages/client/src/react/useMcp.ts:123-157]().

-   **Popup Flow**: Uses `runAuthPopup` and `BroadcastChannel` to communicate auth results back to the main window [libraries/typescript/packages/client/src/react/useMcp.ts:12-17]().
-   **OAuth Proxy**: Supports an `oauthProxyUrl` to route discovery and token requests through a server-side proxy, bypassing browser CORS restrictions [libraries/typescript/packages/client/src/react/types.ts:62-74](). This proxying is confined to a scoped `fetch` instance to avoid global side effects [libraries/typescript/packages/client/src/auth/browser.ts:56-64](), [libraries/typescript/packages/client/tests/unit/auth/browser-provider-proxy-fetch.test.ts:46-57]().

### Server-Side OAuth Providers
The SDK includes pre-configured providers that map raw JWT claims to a structured `TUser` object.

| Provider | Factory Function | Verification Mechanism |
| :--- | :--- | :--- |
| **Supabase** | `oauthSupabaseProvider` | ES256 (JWKS) or HS256 (Secret) [libraries/typescript/packages/server/src/oauth/supabase.ts:135-146]() |
| **Clerk** | `oauthClerkProvider` | JWT with `issuerBoundAccessTokens` support [libraries/typescript/packages/server/src/oauth/clerk.ts:74-102]() |
| **Keycloak** | `oauthKeycloakProvider` | Realm-specific JWKS verification [libraries/typescript/packages/server/src/oauth/keycloak.ts:117-124]() |
| **Auth0** | `oauthAuth0Provider` | Domain-based JWKS discovery [libraries/typescript/packages/server/tests/oauth-direct-providers.test.ts:197-200]() |
| **WorkOS** | `oauthWorkOSProvider` | JWT verification against WorkOS JWKS [libraries/typescript/packages/server/src/oauth/workos.ts:70-77]() |
| **Scalekit** | `oauthScalekitProvider` | JWT verification against Scalekit JWKS [libraries/typescript/packages/server/src/oauth/scalekit.ts:70-77]() |

### JWT Verification Logic
The core verification system `createJwtVerifier` validates signatures using the `jose` library, checking `exp`, `sub`, and issuer (`iss`) [libraries/typescript/packages/server/src/oauth/jwt.ts:57-85]().

**Resource Binding**: To prevent token replay, the verifier enforces that the token's `aud` (audience) or `resource` claim matches the canonical `resource` URL of the MCP server [libraries/typescript/packages/server/src/oauth/jwt.ts:94-99](), [libraries/typescript/packages/server/src/oauth/internal.ts:125-138]().

```mermaid
sequenceDiagram
    participant Client as "useMcp / BrowserMCPClient"
    participant Server as "MCPServer (TypeScript)"
    participant Verifier as "createJwtVerifier"
    participant Provider as "OAuthProvider.mapAuthInfo"

    Client->>Server: Request + Authorization: Bearer <JWT>
    Server->>Verifier: verifyAccessToken(token)
    Verifier->>Verifier: Validate Signature (jose)
    Verifier->>Verifier: Check exp & resource binding
    Verifier-->>Server: AuthInfo (Verified Claims)
    Server->>Provider: mapAuthInfo(authInfo)
    Provider-->>Server: OAuthExtra (User + Permissions)
    Server->>Server: Execute Tool with ctx.auth
```

**Sources**: [libraries/typescript/packages/server/src/oauth/jwt.ts:57-123](), [libraries/typescript/packages/server/src/oauth/internal.ts:84-123](), [libraries/typescript/packages/client/src/react/useMcp.ts:123-157]()

### Canonical Resource Resolution
The framework ensures that the protected resource URL is consistent. It is derived from the `MCP_URL` environment variable or an explicit `resource` option, appended with the `basePath` [libraries/typescript/packages/server/src/oauth/internal.ts:22-42]().

-   **Validation**: The resource URL must be an absolute HTTPS URL (or HTTP for localhost) and must not contain query strings or fragments [libraries/typescript/packages/server/src/oauth/internal.ts:62-81]().
-   **Path Matching**: The resource path must exactly match the server's `basePath` [libraries/typescript/packages/server/src/oauth/internal.ts:74-77]().

**Sources**: [libraries/typescript/packages/server/src/oauth/internal.ts:22-81](), [libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts:173-195]()

---

## Security Best Practices

1.  **HTTPS Enforcement**: The framework enforces secure HTTP URLs for all OAuth resources and metadata endpoints, except when running on `localhost` [libraries/typescript/packages/server/src/oauth/internal.ts:50-54]().
2.  **Scope Enforcement**: The SDK bearer gate can enforce `requiredScopes`. If a token lacks the necessary scopes, the server returns a `403 Forbidden` with an `insufficient_scope` error [libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts:124-137]().
3.  **Discovery Protection**: While the MCP endpoint is gated, discovery endpoints like `/.well-known/oauth-authorization-server` remain public to allow clients to initiate the auth flow [libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts:139-166]().
4.  **Token Expiry**: Browser clients track token expiry to proactively trigger refresh or re-authentication [libraries/typescript/packages/client/src/react/useMcp.ts:39]().

**Sources**: [libraries/typescript/packages/server/src/oauth/internal.ts:50-54](), [libraries/typescript/packages/server/tests/oauth-routes-resource.test.ts:124-166](), [libraries/typescript/packages/client/src/react/useMcp.ts:39]()

---

# Page: Deploying to Edge Functions

# Deploying to Edge Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/server/deployment/bun.mdx](docs/typescript/server/deployment/bun.mdx)
- [docs/typescript/server/deployment/cloudflare-workers.mdx](docs/typescript/server/deployment/cloudflare-workers.mdx)
- [docs/typescript/server/deployment/deno.mdx](docs/typescript/server/deployment/deno.mdx)
- [docs/typescript/server/deployment/hono.mdx](docs/typescript/server/deployment/hono.mdx)
- [docs/typescript/server/deployment/railway.mdx](docs/typescript/server/deployment/railway.mdx)
- [docs/typescript/server/deployment/runtime-patterns.mdx](docs/typescript/server/deployment/runtime-patterns.mdx)
- [docs/typescript/server/deployment/supabase.mdx](docs/typescript/server/deployment/supabase.mdx)
- [docs/typescript/server/deployment/vercel.mdx](docs/typescript/server/deployment/vercel.mdx)
- [libraries/typescript/packages/server/AGENTS.md](libraries/typescript/packages/server/AGENTS.md)
- [libraries/typescript/packages/server/CLAUDE.md](libraries/typescript/packages/server/CLAUDE.md)
- [libraries/typescript/packages/server/examples/railway/README.md](libraries/typescript/packages/server/examples/railway/README.md)
- [libraries/typescript/packages/server/examples/railway/src/index.ts](libraries/typescript/packages/server/examples/railway/src/index.ts)
- [libraries/typescript/packages/server/examples/vercel/mcp-server.ts](libraries/typescript/packages/server/examples/vercel/mcp-server.ts)
- [libraries/typescript/packages/server/src/next/config.ts](libraries/typescript/packages/server/src/next/config.ts)
- [libraries/typescript/packages/server/tests/next-adapter.test.ts](libraries/typescript/packages/server/tests/next-adapter.test.ts)

</details>



## Purpose and Scope

This page documents how to deploy TypeScript MCP servers built with `mcp-use` to edge function platforms including Supabase Edge Functions, Cloudflare Workers, Vercel, Deno, Railway, Bun, Hono, and Next.js adapters. It covers the stateless architecture that enables edge compatibility, the use of the `mcp-use` CLI for automated deployments, and the specific configurations required for static asset hosting and Content Security Policy (CSP) at the edge.

For information about local development and scaffolding, see [Quick Start - TypeScript](2.3). For server configuration options, see [Configuration Files and Formats](7.1).

---

## Edge Runtime Architecture

The `mcp-use` framework is designed for stateless execution, which is a prerequisite for edge functions. By default, `MCPServer` operates in a `stateless` legacy mode to ensure compatibility with modern protocol versions while avoiding session affinity.

**Edge Runtime to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["User / AI Client Request"]
        EdgeEnv["Edge Runtime (Deno/V8/Bun)"]
        StaticAssets["Static View Assets"]
    end

    subgraph "Code Entity Space"
        ServerInstance["MCPServer Class"]
        FetchHandler["server.fetch (HTTP Handler)"]
        ToolRegistry["server.tool() Definitions"]
        AssetSubtree["/_mcp-use/ Asset Route"]
    end

    UserRequest -- "HTTP POST /mcp" --> FetchHandler
    FetchHandler -- "Executes" --> ToolRegistry
    EdgeEnv -- "Hosts" --> ServerInstance
    UserRequest -- "HTTP GET /_mcp-use/*" --> AssetSubtree
    AssetSubtree -- "Serves from" --> StaticAssets
```

Sources: [libraries/typescript/packages/server/examples/railway/src/index.ts:7-12](), [docs/typescript/server/deployment/supabase.mdx:7-11]()

### Stateless Execution Model
Each MCP request runs independently, meaning server state belongs in your application storage instead of an MCP session. This allows `MCPServer` to scale horizontally across edge regions. In long-lived environments like Railway, developers can maintain process-level state (like request counters), but the MCP protocol layer remains stateless [libraries/typescript/packages/server/examples/railway/src/index.ts:7-12]().

| Feature | Edge Implementation |
| :--- | :--- |
| **Request Handling** | Each request is independent; no session affinity [libraries/typescript/packages/server/examples/railway/README.md:15-20]() |
| **Protocol Mode** | `MCPServer` builds a fresh SDK server from its tool/resource/prompt registry on *every* request [libraries/typescript/packages/server/examples/railway/README.md:15-17]() |
| **Validation** | Standard Schema-compatible (Zod, ArkType) |
| **Asset Serving** | Bundled via `static_files` (Supabase) or CDN [docs/typescript/server/deployment/supabase.mdx:9-10](), or included in function bundle (Vercel) [docs/typescript/server/deployment/vercel.mdx:6-7]() |

Sources: [libraries/typescript/packages/server/examples/railway/src/index.ts:7-12](), [libraries/typescript/packages/server/examples/railway/README.md:15-20](), [docs/typescript/server/deployment/supabase.mdx:9-10](), [docs/typescript/server/deployment/vercel.mdx:6-7]()

---

## Deployment via mcp-use CLI

The `mcp-use` CLI provides a unified `deploy` command to publish servers to Manufact Cloud or other supported backends.

**CLI Deployment Logic**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "mcp-use CLI"
    participant Git as "GitHub Repository"
    participant Cloud as "Manufact / Edge Platform"

    Dev->>CLI: "npx mcp-use deploy --name my-server"
    CLI->>Git: "Resolve origin URL"
    CLI->>Cloud: "Create Git-backed server"
    CLI->>Cloud: "Trigger deployment from branch"
    CLI->>CLI: "Write link.json to .mcp-use/cloud/"
    CLI->>Dev: "Print Server ID & Deployment ID"
    Dev->>CLI: "npx mcp-use deployments logs <ID> --follow"
    CLI->>Cloud: "Stream build logs"
```

### Environment and Configuration
Deployments are typically GitHub-backed, meaning the platform pulls source code directly from a repository.
- **Link File**: The CLI creates `.mcp-use/cloud/link.json` to track the association between local code and the cloud server.
- **Environment Variables**: Use `--env KEY=VALUE` or `--env-file <path>` to provision secrets without committing them to Git.

---

## Supported Deployment Targets

### Supabase Edge Functions
Supabase uses a Deno-based runtime. Deployments leverage the `static_files` configuration to serve React Views alongside the MCP endpoint [docs/typescript/server/deployment/supabase.mdx:7-10]().

**Implementation Details:**
- **Function Mapping**: The edge function receives all requests via `server.fetch`. Requests to `/_mcp-use/*` are mapped to the generated static asset tree [docs/typescript/server/deployment/supabase.mdx:23-26]().
- **Asset URLs**: `MCP_ASSETS_URL` must be set to the public function URL to ensure the React Views can load their JS/CSS bundles [docs/typescript/server/deployment/supabase.mdx:19-19]().
- **Deployment Command**: `npm run deploy:edge -- --project-ref <ref>` builds the `.mcp-use/build/views/` directory and stages it beneath the function [docs/typescript/server/deployment/supabase.mdx:20-23]().

Sources: [docs/typescript/server/deployment/supabase.mdx:7-26]()

### Cloudflare Workers
Cloudflare Workers are an edge runtime. Generated View files are served through the Workers static-assets binding. The route `/mcp/_mcp-use/*` should be routed to this binding, and all other requests to `server.fetch` [docs/typescript/server/deployment/cloudflare-workers.mdx:6-8]().

**Implementation Details:**
- **Asset Directory**: Configure the asset directory as `.mcp-use/build` [docs/typescript/server/deployment/cloudflare-workers.mdx:16-16]().
- **Route Adapter**: The route adapter removes the `/mcp/_mcp-use/` prefix before requesting the binding, mapping it to the generated `views/` directory [docs/typescript/server/deployment/cloudflare-workers.mdx:16-18]().
- **Environment Variables**: `MCP_URL` and `MCP_ASSETS_URL` should be set to the worker's public URL [docs/typescript/server/deployment/cloudflare-workers.mdx:11-12]().

Sources: [docs/typescript/server/deployment/cloudflare-workers.mdx:6-18]()

### Vercel Functions
For non-Next.js Vercel Functions, include `.mcp-use/build/views/**` in the function bundle and rewrite both the MCP route and its nested asset paths to a catch-all function entrypoint [docs/typescript/server/deployment/vercel.mdx:6-8]().

**Implementation Details:**
- **Configuration**: The example's `vercel.json` supplies the `includeFiles` and rewrite rules [docs/typescript/server/deployment/vercel.mdx:15-15]().
- **Endpoint**: Use `/api/mcp` as the endpoint [docs/typescript/server/deployment/vercel.mdx:16-16]().
- **`MCPServer` Configuration**: The `MCPServer` instance should be configured with `basePath: "/api/mcp"` to align with Vercel's routing [libraries/typescript/packages/server/examples/vercel/mcp-server.ts:28-28]().

Sources: [docs/typescript/server/deployment/vercel.mdx:6-16](), [libraries/typescript/packages/server/examples/vercel/mcp-server.ts:28-28]()

### Next.js Adapter
For Next.js applications, `mcp-use` provides a specialized `withMcpUse()` function to augment the `next.config.js` file [libraries/typescript/packages/server/src/next/config.ts:193-207](). This handles the MCP build process, CORS headers, and serverless tracing.

**Next.js Configuration Flow**

```mermaid
graph TD
    A[Next.js Config] --> B{withMcpUse()}
    B --> C[MCP Build Process]
    C --> D[Augmented Next.js Config]
    D --> E[Next.js Runtime]

    subgraph "withMcpUse()"
        B1[Build MCP Project]
        B2[Compose Next Config]
    end

    B --> B1
    B --> B2

    subgraph "Compose Next Config"
        B2_1[Merge Headers]
        B2_2[Add Output File Tracing]
        B2_3[Add Turbopack Aliases]
    end

    B2 --> B2_1
    B2 --> B2_2
    B2 --> B2_3

    style B1 fill:#f9f,stroke:#333,stroke-width:2px
    style B2 fill:#f9f,stroke:#333,stroke-width:2px
```

**Implementation Details:**
- **`withMcpUse(nextConfig, options)`**: This function wraps your existing Next.js configuration. It triggers the `mcp-use build` command during Next.js config evaluation [libraries/typescript/packages/server/src/next/config.ts:196-197]().
- **CORS Headers**: It automatically adds necessary CORS headers for the MCP route, merging them with any existing headers [libraries/typescript/packages/server/src/next/config.ts:164-175]().
- **File Tracing**: It includes the `.mcp-use/build/**/*` directory in `outputFileTracingIncludes` for serverless deployments [libraries/typescript/packages/server/src/next/config.ts:177-179]().
- **Turbopack Aliases**: Adds aliases for internal `mcp-use` modules to ensure compatibility with Turbopack [libraries/typescript/packages/server/src/next/config.ts:181-188]().
- **`createNextHandler(server)`**: This function creates a set of Next.js API route handlers (GET, POST, OPTIONS) that lazily prime the `MCPServer` and reuse a single web handler [libraries/typescript/packages/server/tests/next-adapter.test.ts:45-76]().

Sources: [libraries/typescript/packages/server/src/next/config.ts:1-207](), [libraries/typescript/packages/server/tests/next-adapter.test.ts:45-76](), [libraries/typescript/packages/server/tests/next-adapter.test.ts:110-162]()

### Deno Deploy
Deno Deploy is supported through the framework's use of standard Web `fetch` handlers. The generated `_mcp-use` asset subtree must be accessible by the same handler [docs/typescript/server/deployment/deno.mdx:6-8]().

Sources: [docs/typescript/server/deployment/deno.mdx:6-8]()

### Railway
Railway deployments typically involve a long-lived Node.js process. The `mcp-use` server is exported as a module, and the `mcp-use dev` or `mcp-use start` commands handle socket binding and shutdown signals [libraries/typescript/packages/server/examples/railway/README.md:8-12]().

**Implementation Details:**
- **Statelessness**: Even in a long-lived process, the MCP protocol layer remains stateless; `MCPServer` builds a fresh SDK server per request [libraries/typescript/packages/server/examples/railway/README.md:15-20]().
- **Public Binding**: The server dynamically sets `host: "0.0.0.0"` if `RAILWAY_PUBLIC_DOMAIN` is present, allowing it to receive public traffic [libraries/typescript/packages/server/examples/railway/src/index.ts:37-37]().
- **Example**: The `railway` example demonstrates a `roll-dice` tool and a `server-status` tool that shows process-level state (uptime, request count) distinct from MCP session state [libraries/typescript/packages/server/examples/railway/src/index.ts:45-115]().

Sources: [libraries/typescript/packages/server/examples/railway/README.md:8-20](), [libraries/typescript/packages/server/examples/railway/src/index.ts:37-37](), [libraries/typescript/packages/server/examples/railway/src/index.ts:45-115]()

### Bun
Bun is a Node-compatible filesystem runtime. Deployments involve building `.mcp-use/build` and exposing `server.fetch` at the MCP route. The generated `_mcp-use` asset subtree must also be handled by the same endpoint [docs/typescript/server/deployment/bun.mdx:6-9]().

Sources: [docs/typescript/server/deployment/bun.mdx:6-9]()

### Hono
Hono allows mounting `server.fetch` directly at the MCP route. It's crucial to preserve the nested asset subtree so that the same handler receives requests for `/mcp/_mcp-use/*` [docs/typescript/server/deployment/hono.mdx:6-8]().

**Implementation Details:**
- **Routing**: Hono applications can route all MCP traffic to `server.fetch` using `app.all("/mcp", (c) => server.fetch(c.req.raw));` and `app.all("/mcp/*", (c) => server.fetch(c.req.raw));` [docs/typescript/server/deployment/hono.mdx:10-11]().
- **Build**: Build against the public endpoint using `MCP_URL=https://api.example.com/mcp npm run build` [docs/typescript/server/deployment/hono.mdx:18-18]().

Sources: [docs/typescript/server/deployment/hono.mdx:6-18]()

---

## Content Security Policy (CSP) for Edge Views

When deploying MCP App Views to the edge, CSP must be explicitly configured because Views run in sandboxed iframes.

**CSP Resolution Flow**

```mermaid
graph TD
    subgraph "Configuration Sources"
        ToolCSP["view.csp on tool definition"]
        EnvCSP["CSP_*_DOMAINS env vars"]
        AutoCSP["MCP Auto-append (MCP_URL)"]
    end

    subgraph "Merging Logic"
        Merge["Framework Merge (High -> Low Priority)"]
    end

    ToolCSP --> Merge
    EnvCSP --> Merge
    AutoCSP --> Merge
    Merge --> FinalCSP["X-Content-Security-Policy Header"]
```

**Key Configuration Variables:**
- **`MCP_URL`**: The public origin of the MCP server. Automatically added to `connectDomains`.
- **`MCP_ASSETS_URL`**: The origin for static files (JS/CSS). Automatically added to `resourceDomains`.
- **`CSP_URLS`**: A shortcut to add domains to all four CSP categories (`connect`, `resource`, `frame`, `base-uri`).

---

## Deployment Commands Summary

| Task | Command |
| :--- | :--- |
| **Login** | `npx mcp-use login` |
| **Deploy** | `npx mcp-use deploy --name <name>` |
| **View Logs** | `npx mcp-use deployments logs <ID> --follow` |
| **Supabase Edge** | `npm run deploy:edge -- --project-ref <ref>` [docs/typescript/server/deployment/supabase.mdx:20-21]() |
| **Vercel** | `MCP_URL=https://<project>.vercel.app/api/mcp npm run build && vercel --prod` [docs/typescript/server/deployment/vercel.mdx:11-12]() |
| **Bun** | `MCP_URL=https://api.example.com/mcp npm run build && bun run bun-server.ts` [docs/typescript/server/deployment/bun.mdx:11-12]() |
| **Hono** | `MCP_URL=https://api.example.com/mcp npm run build` [docs/typescript/server/deployment/hono.mdx:18-18]() |

Sources: [docs/typescript/server/deployment/supabase.mdx:20-21](), [docs/typescript/server/deployment/vercel.mdx:11-12](), [docs/typescript/server/deployment/bun.mdx:11-12](), [docs/typescript/server/deployment/hono.mdx:18-18]()

---

# Page: Sandboxed Execution

# Sandboxed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/python/mcp_use/agents/middleware/tool_error_middleware.py](libraries/python/mcp_use/agents/middleware/tool_error_middleware.py)
- [libraries/python/mcp_use/client.py](libraries/python/mcp_use/client.py)
- [libraries/python/mcp_use/client/auth/oauth_callback.py](libraries/python/mcp_use/client/auth/oauth_callback.py)
- [libraries/python/mcp_use/client/connectors/http.py](libraries/python/mcp_use/client/connectors/http.py)
- [libraries/python/mcp_use/client/connectors/sandbox.py](libraries/python/mcp_use/client/connectors/sandbox.py)
- [libraries/python/mcp_use/config.py](libraries/python/mcp_use/config.py)
- [libraries/python/mcp_use/connectors/base.py](libraries/python/mcp_use/connectors/base.py)
- [libraries/python/mcp_use/connectors/http.py](libraries/python/mcp_use/connectors/http.py)
- [libraries/python/mcp_use/connectors/sandbox.py](libraries/python/mcp_use/connectors/sandbox.py)
- [libraries/python/mcp_use/connectors/stdio.py](libraries/python/mcp_use/connectors/stdio.py)
- [libraries/python/mcp_use/connectors/websocket.py](libraries/python/mcp_use/connectors/websocket.py)
- [libraries/python/mcp_use/errors/error_formatting.py](libraries/python/mcp_use/errors/error_formatting.py)
- [libraries/python/mcp_use/session.py](libraries/python/mcp_use/session.py)
- [libraries/python/tests/unit/test_client.py](libraries/python/tests/unit/test_client.py)
- [libraries/python/tests/unit/test_config.py](libraries/python/tests/unit/test_config.py)
- [libraries/python/tests/unit/test_http_connector.py](libraries/python/tests/unit/test_http_connector.py)
- [libraries/python/tests/unit/test_sandbox_connector.py](libraries/python/tests/unit/test_sandbox_connector.py)
- [libraries/python/tests/unit/test_session.py](libraries/python/tests/unit/test_session.py)
- [libraries/python/tests/unit/test_stdio_connector.py](libraries/python/tests/unit/test_stdio_connector.py)
- [libraries/typescript/packages/agent/src/index.ts](libraries/typescript/packages/agent/src/index.ts)
- [libraries/typescript/packages/agent/tsconfig.json](libraries/typescript/packages/agent/tsconfig.json)
- [libraries/typescript/packages/agent/tsup.config.ts](libraries/typescript/packages/agent/tsup.config.ts)
- [libraries/typescript/packages/client/src/sandbox.ts](libraries/typescript/packages/client/src/sandbox.ts)
- [libraries/typescript/packages/client/tsconfig.json](libraries/typescript/packages/client/tsconfig.json)
- [libraries/typescript/packages/client/tsup.config.ts](libraries/typescript/packages/client/tsup.config.ts)
- [libraries/typescript/packages/inspector/src/server/inspector-shell.ts](libraries/typescript/packages/inspector/src/server/inspector-shell.ts)
- [libraries/typescript/packages/inspector/tsup.server.ts](libraries/typescript/packages/inspector/tsup.server.ts)

</details>



This document describes the sandboxed execution feature in the Python and TypeScript SDKs, which enables running MCP servers in isolated cloud environments. Sandboxed execution provides security isolation, resource control, and ephemeral environments for untrusted or resource-intensive MCP server operations.

For information about server configuration and connection management, see [Configuration Files and Formats (7.1)](). For general connector architecture and transport protocols, see [Connectors and Sessions (Python) (3.3)]().

## Purpose and Use Cases

Sandboxed execution addresses scenarios where running MCP servers directly on the host machine poses security or resource management concerns:

-   **Untrusted Code Execution**: Run MCP servers that execute arbitrary code without risking the host system.
-   **Isolated Testing**: Test MCP servers in clean, reproducible environments.
-   **Resource Containment**: Prevent servers from consuming excessive host resources.
-   **Cloud Deployment**: Run servers in cloud environments without managing infrastructure.

The sandbox feature integrates with [E2B](https://e2b.dev/) to provide secure, ephemeral execution environments.

Sources: [libraries/python/mcp_use/connectors/sandbox.py:1-18](), [libraries/python/tests/unit/test_sandbox_connector.py:1-13]()

## Architecture Overview

The following diagram maps the logical flow of a sandboxed request to the specific code entities responsible for execution.

### Data Flow and Code Entity Mapping
```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
        MCPAgent["MCPAgent<br/>(libraries/python/mcp_use/agent/agent.py)"]
    end
    
    subgraph "Client Layer"
        MCPClientPy["MCPClient<br/>(libraries/python/mcp_use/client/client.py)"]
        MCPClientTS["MCPClient<br/>(libraries/typescript/packages/client/src/client.ts)"]
    end
    
    subgraph "Connector Layer"
        ConfigFactoryPy["create_connector_from_config()<br/>(libraries/python/mcp_use/client/config.py)"]
        SandboxConnectorPy["SandboxConnector<br/>(libraries/python/mcp_use/client/connectors/sandbox.py)"]
    end
    
    subgraph "Code Execution Layer (TypeScript)"
        E2BExecutorTS["E2BExecutor<br/>(libraries/typescript/packages/client/src/sandbox.ts)"]
    end
    
    subgraph "E2B Cloud Infrastructure"
        Sandbox["E2B Sandbox Instance<br/>(sandbox_template_id)"]
        Supergateway["Supergateway Process<br/>(HTTP/SSE Gateway)"]
        MCPServer["MCP Server Process<br/>(Running in Isolation)"]
    end
    
    subgraph "Connection Management"
        SseManager["SseConnectionManager<br/>(libraries/python/mcp_use/client/task_managers/sse.py)"]
        CallbackSession["CallbackClientSession<br/>(libraries/python/mcp_use/client/middleware/middleware.py)"]
    end
    
    App --> MCPAgent
    MCPAgent --> MCPClientPy
    MCPAgent --> MCPClientTS
    
    MCPClientPy --> ConfigFactoryPy
    ConfigFactoryPy -->|"sandbox=True"| SandboxConnectorPy
    
    SandboxConnectorPy -->|"Create with api_key"| Sandbox
    SandboxConnectorPy -->|"Start supergateway"| Supergateway
    SandboxConnectorPy -->|"Start user command"| MCPServer
    
    Supergateway -->|"Exposes HTTP/SSE"| SseManager
    MCPServer -->|"Connects to"| Supergateway
    SseManager --> CallbackSession
    CallbackSession --> MCPClientPy

    MCPClientTS --> E2BExecutorTS
    E2BExecutorTS --> Sandbox
```

The sandboxed execution flow involves multiple layers:

1.  **Configuration Layer**: `MCPClient` (Python) accepts `sandbox=True` and `sandbox_options` parameters during initialization [libraries/python/tests/unit/test_client.py:203-208]().
2.  **Connector Factory**: `create_connector_from_config()` (Python) creates `SandboxConnector` when sandbox mode is enabled [libraries/python/mcp_use/client/config.py:25-27]().
3.  **E2B Provisioning**: `SandboxConnector` (Python) provisions a cloud sandbox using the E2B API [libraries/python/tests/unit/test_sandbox_connector.py:118-163]().
4.  **Gateway Setup**: A "supergateway" process provides HTTP/SSE transport inside the sandbox (Python) [libraries/python/tests/unit/test_sandbox_connector.py:73-83]().
5.  **Server/Code Launch**: The user-specified MCP server command runs in the isolated environment (Python) [libraries/python/tests/unit/test_sandbox_connector.py:115-165]().
6.  **Connection**: `SseConnectionManager` connects to the gateway's HTTP endpoint (Python) [libraries/python/tests/unit/test_sandbox_connector.py:119-125]().

Sources: [libraries/python/mcp_use/client.py:6-18](), [libraries/python/mcp_use/config.py:6-11](), [libraries/python/mcp_use/connectors/sandbox.py:6-18](), [libraries/python/tests/unit/test_sandbox_connector.py:118-163](), [libraries/typescript/packages/client/src/sandbox.ts:1]()

## Configuration and Setup

### Python SDK: SandboxOptions

The `SandboxOptions` TypedDict defines configuration for sandbox environments.

### Sandbox Component Relationships
```mermaid
classDiagram
    class SandboxOptions {
        +str api_key
        +str sandbox_template_id
        +str supergateway_command
    }
    
    class SandboxConnector {
        +str api_key
        +str sandbox_template_id
        +str supergateway_cmd_parts
        +str user_command
        +list user_args
        +Sandbox sandbox
        +str base_url
        +connect() async
        +disconnect() async
    }
    
    SandboxOptions --> SandboxConnector : "configures via mcp_use.client.config"
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | From `E2B_API_KEY` env | E2B API key for authentication [libraries/python/tests/unit/test_sandbox_connector.py:85-93]() |
| `sandbox_template_id` | `str` | `"base"` | E2B template identifier [libraries/python/tests/unit/test_sandbox_connector.py:79-79]() |
| `supergateway_command` | `str` | `"npx -y supergateway"` | Gateway command to run in sandbox [libraries/python/tests/unit/test_sandbox_connector.py:80-80]()

Sources: [libraries/python/mcp_use/client/connectors/sandbox.py:13-18](), [libraries/python/tests/unit/test_sandbox_connector.py:73-113](), [libraries/python/tests/unit/test_config.py:72-75]()

### Python SDK: MCPClient Configuration

Enable sandboxed execution by passing `sandbox=True` to `MCPClient` or via `create_connector_from_config` [libraries/python/mcp_use/client/config.py:25-27]().

**Configuration Approach: Direct Options**

```python
from mcp_use.client.client import MCPClient
from mcp_use.client.connectors.sandbox import SandboxOptions

sandbox_options: SandboxOptions = {
    "api_key": "your_e2b_api_key",
    "sandbox_template_id": "code-interpreter-v1",
}

client = MCPClient(
    config={"mcpServers": {"test": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-everything"]}}},
    sandbox=True,
    sandbox_options=sandbox_options
)
```

Sources: [libraries/python/tests/unit/test_client.py:203-208](), [libraries/python/tests/unit/test_config.py:184-191]()

### TypeScript SDK: Sandbox Implementation

The TypeScript SDK supports sandboxed execution through the `sandbox` entry point and associated types [libraries/typescript/packages/client/tsup.config.ts:13-13](). The core implementation is located in `libraries/typescript/packages/client/src/sandbox.ts`.

Sources: [libraries/typescript/packages/client/tsup.config.ts:1-14](), [libraries/typescript/packages/client/src/sandbox.ts:1]()

## SandboxConnector Implementation (Python)

### Connection Lifecycle

The `SandboxConnector` manages the lifecycle of the cloud environment:

1.  **Initialization**: Validates the `api_key` and sets up command parts [libraries/python/tests/unit/test_sandbox_connector.py:73-83]().
2.  **Connection**:
    -   Creates the E2B `Sandbox` instance [libraries/python/tests/unit/test_sandbox_connector.py:136-140]().
    -   Starts the `supergateway` to bridge stdio to HTTP/SSE [libraries/python/tests/unit/test_sandbox_connector.py:142-143]().
    -   Waits for the gateway to respond via `wait_for_server_response` [libraries/python/tests/unit/test_sandbox_connector.py:133-133]().
    -   Starts the user-defined MCP server command [libraries/python/tests/unit/test_sandbox_connector.py:137-137]().
    -   Initializes `SseConnectionManager` and `CallbackClientSession` [libraries/python/tests/unit/test_sandbox_connector.py:145-162]().
3.  **Disconnection**: Kills the gateway process and the sandbox instance [libraries/python/tests/unit/test_sandbox_connector.py:204-222]().

Sources: [libraries/python/mcp_use/client/connectors/sandbox.py:6-18](), [libraries/python/tests/unit/test_sandbox_connector.py:118-163](), [libraries/python/tests/unit/test_sandbox_connector.py:204-222]()

### Error Handling

The connector implements robust error handling:
-   **API Key Validation**: Raises `ValueError` if `E2B_API_KEY` is missing [libraries/python/tests/unit/test_sandbox_connector.py:95-99]().
-   **Connection Failures**: If the server fails to respond, it triggers resource cleanup to prevent dangling cloud instances [libraries/python/tests/unit/test_sandbox_connector.py:182-203]().
-   **Resilient Cleanup**: The `disconnect` process attempts to kill both the server process and the sandbox, logging warnings if individual steps fail [libraries/python/tests/unit/test_sandbox_connector.py:224-311]().

Sources: [libraries/python/tests/unit/test_sandbox_connector.py:95-99](), [libraries/python/tests/unit/test_sandbox_connector.py:182-203](), [libraries/python/tests/unit/test_sandbox_connector.py:224-311]()

## Comparison with Other Connectors

The `create_connector_from_config` utility (Python) supports multiple transport types, with `SandboxConnector` being the isolated variant:

| Connector Type | File Path (Definition) | Trigger Config Key |
|----------------|------------------------|--------------------|
| `StdioConnector` | [libraries/python/mcp_use/client/connectors/stdio.py]() | `command` / `args` |
| `HttpConnector` | [libraries/python/mcp_use/client/connectors/http.py]() | `url` |
| `WebSocketConnector` | [libraries/python/mcp_use/client/connectors/websocket.py]() | `ws_url` |
| `SandboxConnector` | [libraries/python/mcp_use/client/connectors/sandbox.py]() | `sandbox=True` |

Sources: [libraries/python/mcp_use/config.py:25-27](), [libraries/python/tests/unit/test_config.py:46-191]()

## Deprecation Notice

Note that legacy imports for sandbox components in Python are deprecated and will be removed in version 2.0.0. Use the new package structure:

-   **Deprecated**: `mcp_use.connectors.sandbox.SandboxConnector` [libraries/python/mcp_use/connectors/sandbox.py:8-14]()
-   **Recommended**: `mcp_use.client.connectors.sandbox.SandboxConnector` [libraries/python/mcp_use/connectors/sandbox.py:6-6]()

Sources: [libraries/python/mcp_use/connectors/sandbox.py:1-18](), [libraries/python/mcp_use/config.py:1-17]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/inspector/changelog.mdx](docs/inspector/changelog.mdx)
- [docs/python/changelog/1_3_11.mdx](docs/python/changelog/1_3_11.mdx)
- [docs/python/changelog/1_3_12.mdx](docs/python/changelog/1_3_12.mdx)
- [docs/python/changelog/1_3_13.mdx](docs/python/changelog/1_3_13.mdx)
- [docs/python/changelog/1_4_0.mdx](docs/python/changelog/1_4_0.mdx)
- [docs/python/changelog/1_4_1.mdx](docs/python/changelog/1_4_1.mdx)
- [docs/python/changelog/1_5_0.mdx](docs/python/changelog/1_5_0.mdx)
- [docs/python/changelog/1_5_2.mdx](docs/python/changelog/1_5_2.mdx)
- [docs/python/changelog/1_7_0.mdx](docs/python/changelog/1_7_0.mdx)
- [docs/python/changelog/changelog.mdx](docs/python/changelog/changelog.mdx)
- [docs/snippets/contributors.jsx](docs/snippets/contributors.jsx)
- [docs/typescript/changelog/changelog.mdx](docs/typescript/changelog/changelog.mdx)
- [libraries/python/pyproject.toml](libraries/python/pyproject.toml)

</details>



This page documents advanced capabilities in `mcp-use` for power users building complex AI applications. These features enable sophisticated agent behaviors, production monitoring, and specialized execution environments across both Python and TypeScript implementations.

For basic usage, see [Getting Started](#2). For core components, see [Python SDK](#3) and [TypeScript SDK](#4).

## Overview

`mcp-use` provides advanced features for building production-grade AI applications:

| Feature | Python | TypeScript | Description |
| :--- | :--- | :--- | :--- |
| **Streaming & Structured Output** | ✅ | ✅ | Stream agent responses and extract data with Pydantic/Zod schemas. |
| **Memory Management** | ✅ | ✅ | History tracking and session storage (Memory, Redis, Filesystem). |
| **Multi-Server Orchestration** | ✅ | ✅ | Dynamic server routing using `ServerManager`. |
| **Observability** | ✅ | ✅ | Integration with Langfuse, Laminar, and Scarf/PostHog telemetry. |
| **Middleware Pipeline** | ✅ | ✅ | Intercept MCP handshakes and requests for metrics or auth. |
| **Code Execution** | ✅ | ✅ | Isolated code execution via E2B sandbox integration. |
| **OpenAPI Integration** | ✅ | ✅ | Generate MCP tools directly from OpenAPI specifications. |
| **Debug & Logging** | ✅ | ✅ | Beautiful JSON-RPC logs and built-in Inspector tool. |

## Advanced Features Architecture

### Python MCPAgent Advanced Features

The Python SDK utilizes a LangChain-based architecture to manage complex agentic workflows and observability.

```mermaid
graph TB
    subgraph "Agent Execution & Control"
        Run["MCPAgent.run()<br/>mcp_use.agents.mcpagent"]
        AStream["astream_simplified()<br/>LangChain 1.0.0 integration"]
        Middleware["Middleware Pipeline<br/>mcp_use.middleware"]
    end
    
    subgraph "Data & Output"
        Pydantic["Pydantic Models<br/>Structured Output"]
        CodeMode["Code Mode<br/>e2b-code-interpreter"]
    end
    
    subgraph "System Managers"
        SrvMgr["ServerManager<br/>Dynamic Routing"]
        ObsMgr["ObservabilityManager<br/>Langfuse/Laminar"]
        TelTrack["Telemetry<br/>PostHog/Scarf"]
    end
    
    Run --> Middleware
    Run --> SrvMgr
    Run --> ObsMgr
    Run --> Pydantic
    Run --> CodeMode
    ObsMgr --> TelTrack
```

**Sources**: [libraries/python/pyproject.toml:22-60](), [docs/python/changelog/1_4_0.mdx:93-108](), [docs/python/changelog/1_5_0.mdx:102-161]()

### TypeScript Advanced Integration

The TypeScript SDK focuses on seamless integration with modern web frameworks and rich UI capabilities via MCP Apps.

```mermaid
graph TB
    subgraph "TS Agent & Client"
        TSAgent["MCPAgent<br/>@mcp-use/agent"]
        TSClient["MCPClient<br/>@mcp-use/client"]
    end
    
    subgraph "Web & UI Integration"
        VercelBridge["createAiSdkTools()<br/>Vercel AI SDK"]
        MCPApps["MCP Apps<br/>React Views & Widgets"]
    end
    
    subgraph "Developer Experience"
        Inspector["@mcp-use/inspector<br/>mcp-inspect CLI"]
        CLI["@mcp-use/cli<br/>mcp-use dev/start"]
    end
    
    subgraph "Infrastructure"
        Auth["OAuth 2.1 / Bearer<br/>Authentication Providers"]
        Session["Session Storage<br/>Redis/Filesystem"]
    end
    
    TSAgent --> VercelBridge
    TSClient --> Auth
    TSAgent --> Inspector
    TSClient --> Session
    MCPApps --> Inspector
```

**Sources**: [docs/typescript/changelog/changelog.mdx:38-38](), [docs/docs.json:73-103](), [docs/docs.json:117-126]()

## Detailed Advanced Topics

### 8.1 Streaming and Structured Output
This section covers real-time response generation and structured data extraction. The Python SDK leverages Pydantic for `output_schema` validation [libraries/python/pyproject.toml:27-28](), while TypeScript uses Zod and integrates with the Vercel AI SDK [docs/typescript/changelog/changelog.mdx:38-38]().
For details, see [Streaming and Structured Output](#8.1).

### 8.2 Memory and Conversation Management
Beyond simple history, `mcp-use` supports advanced session management including Redis and Filesystem storage for TypeScript servers [docs/docs.json:77-80](). Python agents utilize internal conversation history tracking integrated with LangChain 1.0 [docs/python/changelog/1_4_0.mdx:148-148]().
For details, see [Memory and Conversation Management](#8.2).

### 8.3 Multi-Server Management
Agents can interact with multiple MCP servers simultaneously. The `ServerManager` handles dynamic routing and connection lifecycles. TypeScript integration allows connecting to multiple servers via the `MCPAgent`.
For details, see [Multi-Server Management](#8.3).

### 8.4 Observability and Telemetry
Production monitoring is supported through `ObservabilityManager` and telemetry providers like Scarf and PostHog [libraries/python/pyproject.toml:30-31](). In TypeScript, the agent supports integration with Langfuse and Laminar for tracing.
For details, see [Observability and Telemetry](#8.4).

### 8.5 Middleware Pipeline
The framework includes a middleware system for intercepting requests. In Python, this includes `on_initialize` hooks for the MCP handshake [docs/python/changelog/changelog.mdx:33-33](). TypeScript servers support middleware for logging and elicitation [docs/docs.json:120-121]().
For details, see [Middleware Pipeline](#8.5).

### 8.6 Code Execution Mode
Code Mode allows LLMs to execute generated code in isolated environments using the E2B Code Interpreter [libraries/python/pyproject.toml:58-60](). This is available for both Python and TypeScript clients [docs/python/changelog/1_4_1.mdx:16-24]().
For details, see [Code Execution Mode](#8.6).

### 8.7 Debugging and Logging
`mcp-use` provides advanced logging, including `pretty_print_jsonrpc` for debugging protocol messages [docs/python/changelog/1_5_0.mdx:33-33](). The `@mcp-use/inspector` package provides a standalone CLI `mcp-inspect` for interactive testing of tools and resources.
For details, see [Debugging and Logging](#8.7).

### 8.8 OpenAPI Integration
Developers can generate MCP tools from OpenAPI/Swagger specifications using `MCPServer.fromOpenAPI()` [docs/docs.json:114-114](). Additionally, the `openapi-to-mcp` skill helps AI agents automate this conversion process.
For details, see [OpenAPI Integration](#8.8).

**Sources**: [docs/docs.json:1-200](), [libraries/python/pyproject.toml:1-60](), [docs/python/changelog/1_5_0.mdx:1-230](), [docs/python/changelog/1_4_1.mdx:1-199](), [docs/typescript/changelog/changelog.mdx:1-96]()

---

# Page: Streaming and Structured Output

# Streaming and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/python/agent/streaming.mdx](docs/python/agent/streaming.mdx)
- [docs/python/api-reference/mcp_use_agents_mcpagent.mdx](docs/python/api-reference/mcp_use_agents_mcpagent.mdx)
- [libraries/python/.pre-commit-config.yaml](libraries/python/.pre-commit-config.yaml)
- [libraries/python/examples/multimodal_input_example.py](libraries/python/examples/multimodal_input_example.py)
- [libraries/python/examples/stream_example.py](libraries/python/examples/stream_example.py)
- [libraries/python/mcp_use/__init__.py](libraries/python/mcp_use/__init__.py)
- [libraries/python/mcp_use/agents/__init__.py](libraries/python/mcp_use/agents/__init__.py)
- [libraries/python/mcp_use/agents/mcpagent.py](libraries/python/mcp_use/agents/mcpagent.py)
- [libraries/python/mcp_use/agents/prompts/system_prompt_builder.py](libraries/python/mcp_use/agents/prompts/system_prompt_builder.py)
- [libraries/python/mcp_use/agents/remote.py](libraries/python/mcp_use/agents/remote.py)
- [libraries/python/mcp_use/logging.py](libraries/python/mcp_use/logging.py)
- [libraries/python/mcp_use/telemetry/utils.py](libraries/python/mcp_use/telemetry/utils.py)
- [libraries/python/tests/integration/agent/test_agent_run.py](libraries/python/tests/integration/agent/test_agent_run.py)
- [libraries/typescript/packages/agent/tests/agents/message_detection.test.ts](libraries/typescript/packages/agent/tests/agents/message_detection.test.ts)
- [libraries/typescript/packages/agent/tests/stream_events.test.ts](libraries/typescript/packages/agent/tests/stream_events.test.ts)
- [libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts](libraries/typescript/packages/agent/tests/unit/telemetry/agent-telemetry.test.ts)

</details>



## Purpose and Scope

This document covers the streaming capabilities and structured output features of the `mcp-use` framework in both Python and TypeScript SDKs. Streaming enables real-time visibility into agent execution by yielding intermediate steps and LLM tokens as they're generated, while structured output ensures responses conform to predefined schemas (Pydantic or Zod) for type-safe data extraction.

For basic agent usage patterns, see [Quick Start - Python]() and [Quick Start - TypeScript](). For agent configuration options, see [MCPAgent (Python)]() and [MCPAgent (TypeScript)]().

---

## Streaming Execution Patterns

Both Python and TypeScript SDKs provide multiple streaming methods with different granularity levels, allowing developers to choose the appropriate level of detail for their use case.

### Streaming Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "MCPAgent Streaming Methods"
        RunMethod["MCPAgent.run()"]
        StreamMethod["MCPAgent.stream()"]
        StreamEventsMethod["MCPAgent.stream_events() / MCPAgent.streamEvents()"]
    end
    
    subgraph "Execution Flow"
        LLM["BaseLanguageModel / ChatModel"]
        ToolExec["BaseTool / ToolExecution"]
        AgentLoop["CompiledStateGraph / Agent Loop"]
    end
    
    subgraph "Output Types"
        FinalResult["Final String Result"]
        StepTuples["(AgentAction, observation)"]
        LCEvents["langchain_core.runnables.schema.StreamEvent"]
    end
    
    App -->|"query"| RunMethod
    App -->|"query"| StreamMethod
    App -->|"query"| StreamEventsMethod
    
    RunMethod -->|"consumes internally"| StreamMethod
    StreamMethod --> AgentLoop
    StreamEventsMethod --> AgentLoop
    
    AgentLoop --> LLM
    AgentLoop --> ToolExec
    
    RunMethod --> FinalResult
    StreamMethod --> StepTuples
    StreamEventsMethod --> LCEvents
    
    StepTuples -->|"yields per tool call"| App
    LCEvents -->|"yields per event"| App
    FinalResult -->|"returns once"| App
```

**Diagram: Agent Streaming Method Architecture**

Sources: [libraries/python/mcp_use/agents/mcpagent.py:19-32](), [libraries/python/mcp_use/agents/mcpagent.py:587-820](), [libraries/python/mcp_use/agents/mcpagent.py:822-909]()

### Python Streaming Methods

The `MCPAgent` class in Python provides three primary methods with increasing levels of granularity. Recent migrations to LangChain 1.0.0 introduced `astream_simplified()` and `run_v2()` which leverage built-in `astream()` from `CompiledStateGraph` [libraries/python/mcp_use/agents/mcpagent.py:7-12]().

| Method | Return Type | Granularity | Use Case |
|--------|-------------|-------------|----------|
| `run(query)` | `str` | Final result only | Simple queries, batch processing |
| `stream(query)` | `AsyncGenerator[tuple[AgentAction, str] \| str]` | Per tool call | Debugging, workflow UIs |
| `stream_events(query)` | `AsyncIterator[StreamEvent]` | Per LangChain event | Real-time chat UIs, token streaming |

#### Method 1: run() - Final Result Only

The `run()` method internally consumes the `stream()` generator and returns only the final string result [libraries/python/mcp_use/agents/mcpagent.py:424-517]().

```python
# Example usage
result = await agent.run("Tell me the star count for mcp-use on GitHub")
```

Sources: [libraries/python/mcp_use/agents/mcpagent.py:424-517](), [docs/python/agent/streaming.mdx:131-137]()

#### Method 2: stream() - Tool-by-Tool Steps

The `stream()` method yields intermediate steps as tuples of `(AgentAction, observation)` followed by the final string result [libraries/python/mcp_use/agents/mcpagent.py:587-820]().

```python
# Yields AgentAction objects and observations
async for step in agent.stream(query):
    if isinstance(step, str):
        print(f"Final Result: {step}")
    else:
        action, observation = step
        print(f"Tool: {action.tool}")
        print(f"Reasoning: {action.log}")
        print(f"Observation: {observation}")
```

Sources: [libraries/python/mcp_use/agents/mcpagent.py:587-820](), [docs/python/agent/streaming.mdx:71-86](), [libraries/python/examples/stream_example.py:33-55]()

#### Method 3: stream_events() - Low-Level Event Stream

The `stream_events()` method provides fine-grained LangChain `StreamEvent` objects, enabling token-by-token streaming from the LLM [libraries/python/mcp_use/agents/mcpagent.py:822-909]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:822-909](), [docs/python/agent/streaming.mdx:88-127]()

---

## Structured Output with Schema Validation

`MCPAgent` supports structured output by accepting schema definitions (Pydantic `BaseModel` in Python) that ensure responses conform to predefined data structures [libraries/python/mcp_use/agents/mcpagent.py:57-58]().

### Structured Output Flow

```mermaid
graph TB
    subgraph "User Request"
        Query["User Query"]
        Schema["output_schema: pydantic.BaseModel"]
    end
    
    subgraph "MCPAgent Processing"
        EnhanceQuery["_enhance_query_with_schema()"]
        NormalExec["MCPAgent.stream() execution"]
        ExtractRaw["Extract raw string result"]
    end
    
    subgraph "Structured LLM Call"
        StructuredLLM["llm.with_structured_output()"]
        SchemaDesc["generate_tool_descriptions()"]
        FormatPrompt["create_system_message()"]
    end
    
    subgraph "Validation & Retry"
        Validate["model_validate() / model_json_schema()"]
        Retry{{"Retry on validation error?"}}
        RetryConfig["retry_on_error: bool"]
    end
    
    subgraph "Output"
        Success["Pydantic Model Instance (T)"]
        Error["pydantic.ValidationError"]
    end
    
    Query --> EnhanceQuery
    Schema --> EnhanceQuery
    Schema --> SchemaDesc
    
    EnhanceQuery --> NormalExec
    NormalExec --> ExtractRaw
    
    ExtractRaw --> StructuredLLM
    SchemaDesc --> FormatPrompt
    FormatPrompt --> StructuredLLM
    
    StructuredLLM --> Validate
    
    Validate -->|"valid"| Success
    Validate -->|"invalid"| Retry
    
    Retry -->|"yes"| RetryConfig
    RetryConfig --> StructuredLLM
    
    Retry -->|"no"| Error
```

**Diagram: Structured Output Validation and Retry Flow**

Sources: [libraries/python/mcp_use/agents/mcpagent.py:519-586](), [libraries/python/mcp_use/agents/mcpagent.py:112-115](), [libraries/python/mcp_use/agents/prompts/system_prompt_builder.py:59-67]()

### Python Structured Output Implementation

The Python SDK uses Pydantic models. The agent automatically enhances the query with schema information using `_enhance_query_with_schema` [libraries/python/mcp_use/agents/mcpagent.py:558-585]().

#### Validation and Retry Logic
The implementation includes logic to attempt structured output via `_attempt_structured_output`, which checks for missing required fields and can retry based on the `retry_on_error` configuration [libraries/python/mcp_use/agents/mcpagent.py:519-556]().

Sources: [libraries/python/mcp_use/agents/mcpagent.py:519-586](), [libraries/python/mcp_use/agents/mcpagent.py:112-115]()

---

## Remote Agent Streaming

The `RemoteAgent` class enables execution via API, supporting both standard streaming and structured output via HTTP SSE [libraries/python/mcp_use/agents/remote.py:35-44]().

### Remote Streaming Architecture

```mermaid
graph TB
    subgraph "Client Application"
        RemoteAgent["RemoteAgent(agent_id)"]
        StreamMethod["RemoteAgent.stream()"]
    end
    
    subgraph "HTTP Streaming Protocol"
        SSE["httpx.AsyncClient (SSE)"]
        EventParser["_parse_structured_response()"]
    end
    
    subgraph "mcp-use Cloud API"
        ChatSession["API_CHATS_ENDPOINT"]
        StreamEndpoint["API_CHAT_STREAM_ENDPOINT"]
        AgentExec["Remote Agent Executor"]
    end
    
    subgraph "Event Stream Format"
        TextEvent["0: text event"]
        ToolEvent["9: tool call event"]
        ErrorEvent["3: error event"]
        StructuredEvent["f: structured final event"]
    end
    
    RemoteAgent -->|"POST"| ChatSession
    ChatSession -->|"chat_id"| RemoteAgent
    
    StreamMethod -->|"POST"| StreamEndpoint
    StreamEndpoint --> SSE
    
    SSE --> EventParser
    
    EventParser --> TextEvent
    EventParser --> ToolEvent
    EventParser --> ErrorEvent
    EventParser --> StructuredEvent
    
    AgentExec --> StreamEndpoint
```

**Diagram: Remote Agent HTTP Streaming Protocol**

Sources: [libraries/python/mcp_use/agents/remote.py:19-22](), [libraries/python/mcp_use/agents/remote.py:154-184](), [libraries/python/mcp_use/agents/remote.py:199-257]()

### Remote Structured Output Parsing
The `RemoteAgent` handles parsing the API response into the structured output format using `_parse_structured_response` [libraries/python/mcp_use/agents/remote.py:99-152](). It converts Pydantic models to JSON schemas for transmission using `_pydantic_to_json_schema` [libraries/python/mcp_use/agents/remote.py:88-97](). It includes a fallback mechanism to populate a `content` field if direct validation fails [libraries/python/mcp_use/agents/remote.py:143-152]().

Sources: [libraries/python/mcp_use/agents/remote.py:99-152](), [libraries/python/mcp_use/agents/remote.py:88-97]()

---

## Vercel AI SDK Integration (TypeScript)

The TypeScript SDK facilitates integration with the Vercel AI SDK for streaming responses to web interfaces.

### AI SDK Utilities
The framework supports various providers through `LLMProvider` mappings (openai, anthropic, google, groq). The TypeScript `MCPAgent` is designed to be compatible with the Vercel AI SDK's `ai` package [libraries/typescript/packages/agent/package.json:102-102]().

Key components for streaming include:
- `MCPAgent.stream()`: Yields steps during execution.
- `MCPAgent.streamEvents()`: Provides granular event-based streaming compatible with LangChain's event protocol.

Sources: [libraries/typescript/packages/agent/package.json:102-102](), [libraries/typescript/packages/agent/tests/stream_events.test.ts:15-16]() (implied by file context).

---

## Summary of Streaming Methods

| Requirement | Python Method | TypeScript Method | Rationale |
|-------------|---------------|-------------------|-----------|
| Final Result Only | `run()` | `run()` | Internal step handling [libraries/python/mcp_use/agents/mcpagent.py:9-12]() |
| Step-by-Step Progress | `stream()` | `stream()` | Tuples of action/observation [libraries/python/mcp_use/agents/mcpagent.py:587-600]() |
| Token Streaming | `stream_events()` | `streamEvents()` | Granular events [libraries/python/mcp_use/agents/mcpagent.py:822-830]() |
| Type-Safe Result | `run(output_schema=...)` | `run({ outputSchema: ... })` | Pydantic/Zod validation [libraries/python/mcp_use/agents/mcpagent.py:57-58]() |

Sources: [libraries/python/mcp_use/agents/mcpagent.py:7-32](), [docs/python/agent/streaming.mdx:129-145]()

---

# Page: Memory and Conversation Management

# Memory and Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/logo/dark.svg](docs/logo/dark.svg)
- [docs/logo/light.svg](docs/logo/light.svg)
- [docs/python/agent/agent-configuration.mdx](docs/python/agent/agent-configuration.mdx)
- [docs/python/agent/building-custom-agents.mdx](docs/python/agent/building-custom-agents.mdx)
- [docs/python/agent/memory-management.mdx](docs/python/agent/memory-management.mdx)
- [docs/python/agent/structured-output.mdx](docs/python/agent/structured-output.mdx)
- [docs/python/client/client-configuration.mdx](docs/python/client/client-configuration.mdx)
- [docs/python/client/connection-types.mdx](docs/python/client/connection-types.mdx)
- [docs/python/client/direct-tool-calls.mdx](docs/python/client/direct-tool-calls.mdx)
- [docs/python/client/elicitation.mdx](docs/python/client/elicitation.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [docs/python/client/prompts.mdx](docs/python/client/prompts.mdx)
- [docs/python/development/development.mdx](docs/python/development/development.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)

</details>



This document covers the conversation history and memory management system in MCP-Use, which enables agents to maintain context across multiple interactions. The memory system is primarily implemented in the Python library's `MCPAgent` class and provides both stateful (memory-enabled) and stateless execution modes.

For information about agent initialization and execution, see [MCPAgent (Python)](3.1). For streaming execution patterns, see [Streaming and Structured Output](8.1).

## Purpose and Scope

Memory management in MCP-Use controls how agents maintain conversational context across multiple queries. This includes:

- Enabling or disabling conversation history persistence via `memory_enabled` [libraries/python/mcp_use/agents/mcpagent.py:76]().
- Managing the lifecycle of conversation messages (`HumanMessage`, `AIMessage`) [libraries/python/mcp_use/agents/mcpagent.py:138]().
- Integrating history into agent execution via LangChain's `chat_history` variable [libraries/python/mcp_use/agents/mcpagent.py:8-12]().
- Supporting both internal and external history management [libraries/python/mcp_use/agents/mcpagent.py:433]().
- Maintaining conversation context in remote agent execution via persistent `chat_id` [libraries/python/mcp_use/agents/remote.py:41-52]().

## Memory System Architecture

The memory system operates at two levels: local agent memory for standalone execution and remote session-based memory for API-based execution.

### Local vs. Remote Memory Flow
The following diagram illustrates how the `MCPAgent` and `RemoteAgent` handle state differently.

Title: Memory Architecture Overview
```mermaid
graph TB
    subgraph "MCPAgent_[libraries/python/mcp_use/agents/mcpagent.py]"
        [MCPAgent] --> [memory_enabled_flag]
        [memory_enabled_flag] --> [_conversation_history]
        
        subgraph "HistoryManagementMethods"
            [get_conversation_history]
            [clear_conversation_history]
            [add_to_history]
        end
        
        subgraph "ExecutionIntegration"
            [stream_query_external_history]
            [run_query_external_history]
        end
    end
    
    subgraph "RemoteAgent_[libraries/python/mcp_use/agents/remote.py]"
        [RemoteAgent] --> [chat_id_UUID]
        [chat_id_UUID] --> [_upsert_chat_session]
        [_upsert_chat_session] --> [_session_established_bool]
    end
    
    [_conversation_history] --> [get_conversation_history]
    [_conversation_history] --> [clear_conversation_history]
    [_conversation_history] --> [add_to_history]
    
    [stream_query_external_history] --> [_conversation_history]
    [run_query_external_history] --> [_conversation_history]
```
**Sources:** [libraries/python/mcp_use/agents/mcpagent.py:62-156](), [libraries/python/mcp_use/agents/remote.py:35-87]()

## Conversation History Data Structure

The conversation history is stored as a list of LangChain `BaseMessage` objects, which include `HumanMessage`, `AIMessage`, and `ToolMessage` types.

### Message Processing Flow
Title: Code Entity Space - Message Handling
```mermaid
graph LR
    subgraph "MCPAgent_Logic"
        [QueryInput] -->|"stream/run"| [HumanMessage_Entity]
        [HumanMessage_Entity] -->|"add_to_history"| [_conversation_history_list]
        [agent_response] -->|"add_to_history"| [AIMessage_Entity]
        [AIMessage_Entity] --> [_conversation_history_list]
    end
    
    subgraph "StorageEntities"
        [_conversation_history_list]
        [SystemMessage_via_create_system_message]
    end
    
    [_conversation_history_list] -->|"filtered_in_execution"| [langchain_history]
    [SystemMessage_via_create_system_message] -->|"Prompt_Template"| [CompiledStateGraph_via_create_agent]
    [langchain_history] --> [CompiledStateGraph_via_create_agent]
```
**Sources:** [libraries/python/mcp_use/agents/mcpagent.py:138](), [libraries/python/mcp_use/agents/mcpagent.py:339-346](), [libraries/python/mcp_use/agents/mcpagent.py:433]()

The conversation history excludes `SystemMessage` instances when passed to the agent executor, as the system message is injected separately through the agent's prompt template [libraries/python/mcp_use/agents/mcpagent.py:270-276]().

## Memory Modes and Configuration

Memory is controlled through the `memory_enabled` parameter in the `MCPAgent` constructor [libraries/python/mcp_use/agents/mcpagent.py:76]().

### Available Memory Modes

| Mode | Configuration | Behavior |
|------|---------------|----------|
| **Self-Managed** | `memory_enabled=True` | Agent automatically manages history in `_conversation_history` [libraries/python/mcp_use/agents/mcpagent.py:136](). |
| **No Memory** | `memory_enabled=False` | Interactions are independent; history is not updated [libraries/python/mcp_use/agents/mcpagent.py:344-346](). |
| **External** | `external_history=[...]` | Overrides internal memory with a provided list for custom strategies in `run()` or `stream()` [libraries/python/mcp_use/agents/mcpagent.py:433](). |

**Example: Stateful Agent (Memory Enabled)**
```python
from mcp_use.agents import MCPAgent
from langchain_openai import ChatOpenAI

agent = MCPAgent(
    llm=ChatOpenAI(model="gpt-4o"),
    memory_enabled=True  # Default behavior
)

# Conversation maintains context
await agent.run("My name is Alice")
result = await agent.run("What is my name?")  # Agent remembers "Alice"
```
**Sources:** [libraries/python/mcp_use/agents/mcpagent.py:69-115](), [docs/python/agent/agent-configuration.mdx:84-102]()

### Memory-Aware Message Addition
The `add_to_history()` method only appends messages when `memory_enabled` is `True` [libraries/python/mcp_use/agents/mcpagent.py:344-346]().

## History Management API

The `MCPAgent` class provides methods to programmatically inspect or modify the agent's state.

| Method | Returns | Description |
|--------|---------|-------------|
| `get_conversation_history()` | `list[BaseMessage]` | Retrieves the current list of messages [libraries/python/mcp_use/agents/mcpagent.py:327-333](). |
| `clear_conversation_history()` | `None` | Clears all messages from the internal list [libraries/python/mcp_use/agents/mcpagent.py:335-337](). |
| `add_to_history(message)` | `None` | Manually appends a message to history [libraries/python/mcp_use/agents/mcpagent.py:339-346](). |

### System Message Management
The system message is managed separately from conversation history to ensure it stays at the top of the context window:
- `get_system_message()`: Returns the current `SystemMessage` [libraries/python/mcp_use/agents/mcpagent.py:348-354]().
- `set_system_message(content)`: Updates the system prompt and re-initializes the internal agent executor [libraries/python/mcp_use/agents/mcpagent.py:356-367]().

## Integration with Agent Execution

Conversation history is integrated into the agent execution loop through the `stream()` and `run()` methods.

### External History Override
Both `stream()` and `run()` accept an `external_history` parameter. If provided, the agent uses this list instead of its internal `_conversation_history` [libraries/python/mcp_use/agents/mcpagent.py:433]().

```python
# Implementation detail in stream()
history_to_use = external_history if external_history is not None else self._conversation_history
```
**Sources:** [libraries/python/mcp_use/agents/mcpagent.py:508-518]()

### Post-Execution History Update
After execution completes, the agent automatically updates its history if memory is enabled:
1. Adds the user's `query` as a `HumanMessage` [libraries/python/mcp_use/agents/mcpagent.py:758-759]().
2. Adds the agent's response as an `AIMessage` [libraries/python/mcp_use/agents/mcpagent.py:760-761]().

## Remote Agent Memory Management

The `RemoteAgent` class manages conversation state through persistent chat sessions identified by a `chat_id` (UUID) [libraries/python/mcp_use/agents/remote.py:54-60]().

### Chat Session Lifecycle
1. **Establishment**: On the first call to `stream()` or `run()`, the agent calls `_upsert_chat_session()` [libraries/python/mcp_use/agents/remote.py:209-211]().
2. **Persistence**: The server-side API (`/api/v1/chats/get-or-create`) either creates a new session or resumes an existing one based on the provided `chat_id` [libraries/python/mcp_use/agents/remote.py:160-183]().
3. **Execution**: Subsequent requests use the established `chat_id` in the stream URL [libraries/python/mcp_use/agents/remote.py:216]().

### Remote vs Local Memory Comparison

| Feature | Local `MCPAgent` | `RemoteAgent` |
|---------|----------------|-------------|
| **Storage** | In-memory `list` | Server-side Database |
| **Session ID** | None (Object lifetime) | `chat_id` (UUID) |
| **Persistence** | Volatile | Persistent across restarts |
| **Manual History** | `add_to_history()` | Not supported (Server-managed) |

**Sources:** [libraries/python/mcp_use/agents/mcpagent.py:138](), [libraries/python/mcp_use/agents/remote.py:63-64](), [libraries/python/mcp_use/agents/remote.py:199-208]()

## Memory and Multimodal Input

When using multimodal inputs (e.g., images), the history management system preserves the structured content within `HumanMessage` objects. This allows the agent to refer back to previously shared visual context in subsequent turns of the conversation.

```python
from langchain_core.messages import HumanMessage
from mcp_use import MCPAgent

image_message = HumanMessage(
    content=[
        {"type": "text", "text": "What is in this image?"},
        {"type": "image", "base64": "...", "mime_type": "image/jpeg"}
    ]
)

# If memory_enabled=True, this structured content is stored in _conversation_history
await agent.run(image_message)
```
**Sources:** [docs/python/agent/agent-configuration.mdx:121-165](), [libraries/python/examples/multimodal_input_example.py:19-30]()

---

# Page: Multi-Server Management

# Multi-Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/python/mcp_use/adapters/__init__.py](libraries/python/mcp_use/adapters/__init__.py)
- [libraries/python/mcp_use/adapters/base.py](libraries/python/mcp_use/adapters/base.py)
- [libraries/python/mcp_use/adapters/langchain_adapter.py](libraries/python/mcp_use/adapters/langchain_adapter.py)
- [libraries/python/mcp_use/agents/prompts/templates.py](libraries/python/mcp_use/agents/prompts/templates.py)
- [libraries/python/mcp_use/errors/__init__.py](libraries/python/mcp_use/errors/__init__.py)
- [libraries/python/mcp_use/managers/__init__.py](libraries/python/mcp_use/managers/__init__.py)
- [libraries/python/mcp_use/managers/base.py](libraries/python/mcp_use/managers/base.py)
- [libraries/python/mcp_use/managers/server_manager.py](libraries/python/mcp_use/managers/server_manager.py)
- [libraries/python/mcp_use/managers/tools/__init__.py](libraries/python/mcp_use/managers/tools/__init__.py)
- [libraries/python/mcp_use/managers/tools/connect_server.py](libraries/python/mcp_use/managers/tools/connect_server.py)
- [libraries/python/mcp_use/managers/tools/disconnect_server.py](libraries/python/mcp_use/managers/tools/disconnect_server.py)
- [libraries/python/mcp_use/managers/tools/list_servers_tool.py](libraries/python/mcp_use/managers/tools/list_servers_tool.py)
- [libraries/python/mcp_use/telemetry/telemetry.py](libraries/python/mcp_use/telemetry/telemetry.py)
- [libraries/python/tests/unit/test_enum_handling.py](libraries/python/tests/unit/test_enum_handling.py)
- [libraries/typescript/packages/cli/src/commands/client.ts](libraries/typescript/packages/cli/src/commands/client.ts)
- [libraries/typescript/packages/cli/src/commands/servers.ts](libraries/typescript/packages/cli/src/commands/servers.ts)
- [libraries/typescript/packages/cli/tests/commands/servers.test.ts](libraries/typescript/packages/cli/tests/commands/servers.test.ts)
- [libraries/typescript/packages/server/src/mcp-proxy.ts](libraries/typescript/packages/server/src/mcp-proxy.ts)
- [libraries/typescript/packages/server/tests/proxy.test.ts](libraries/typescript/packages/server/tests/proxy.test.ts)

</details>



## Purpose and Scope

Multi-server management enables connecting to and using multiple MCP servers simultaneously within a single agent or client instance. This allows AI agents to access tools from different MCP servers (e.g., file system operations, web browsing, database queries) in a unified workflow, enabling complex multi-domain tasks.

This document covers:
- Configuring multiple MCP servers in a single client.
- Basic multi-server usage where all tools are exposed.
- Dynamic server selection and routing using `ServerManager`.
- Mid-execution tool updates and agent restarts.
- Session lifecycle and resource management.
- The `mcp-proxy` for aggregating multiple MCP servers into a single endpoint.

---

## Multi-Server Configuration

### Configuration Structure

The `MCPClient` in both Python and TypeScript SDKs uses a configuration format where multiple servers are defined under the `mcpServers` key. Each key represents a unique server name used for routing and session management.

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
    },
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"],
      "env": {
        "DISPLAY": ":1"
      }
    },
    "airbnb": {
      "command": "npx",
      "args": ["-y", "@openbnb/mcp-server-airbnb"]
    }
  }
}
```

**Configuration Approaches:**

In Python, the `MCPClient` can be initialized from a dictionary or a JSON file.

```python
# From dictionary
config = {
    "mcpServers": {
        "playwright": {"command": "npx", "args": ["@playwright/mcp@latest"]}
    }
}
client = MCPClient(config=config) [libraries/python/examples/browser_use.py:23-27]()

# From dictionary via helper
client = MCPClient.from_dict(config) [libraries/python/examples/multi_server_example.py:47]()

# From file
client = MCPClient.from_config_file("airbnb_mcp.json") [libraries/python/examples/airbnb_use.py:25]()
```

Sources: [libraries/python/examples/multi_server_example.py:24-47](), [libraries/python/examples/browser_use.py:23-27](), [libraries/python/examples/airbnb_use.py:25](), [libraries/python/mcp_use/client/__init__.py:1]()

---

## Multi-Server Connection Architecture

The following diagram illustrates how `MCPClient` bridges the gap between the high-level `MCPAgent` and multiple low-level transport sessions.

**Entity Mapping: Agent to Multi-Transport**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Search Airbnb and save to file'"]
    end

    subgraph "Code Entity Space: Client Layer"
        Agent["MCPAgent"]
        Client["MCPClient"]
        SrvMgr["ServerManager"]
    end

    subgraph "Code Entity Space: Session Layer"
        Sess1["MCPSession (airbnb)"]
        Sess2["MCPSession (filesystem)"]
        Conn1["StdioConnector"]
        Conn2["StdioConnector"]
    end

    subgraph "External Process Space"
        Proc1["npx @openbnb/mcp-server-airbnb"]
        Proc2["npx @modelcontextprotocol/server-filesystem"]
    end

    UserQuery --> Agent
    Agent --> Client
    Client -->|manages| Sess1
    Client -->|manages| Sess2
    Sess1 --> Conn1
    Sess2 --> Conn2
    Conn1 <-->|stdin/stdout| Proc1
    Conn2 <-->|stdin/stdout| Proc2
    
    Agent -.->|optional| SrvMgr
    SrvMgr -.->|connect_to_mcp_server| Client
```

**Multi-Server Connection Flow**

The `MCPClient` creates and manages individual `MCPSession` objects for each configured server. Each session has its own connector (e.g., `StdioConnector`, `WebSocketConnector`) and maintains an independent connection.

Sources: [libraries/python/examples/multi_server_example.py:24-47](), [libraries/python/mcp_use/client/__init__.py:1](), [libraries/python/mcp_use/session/__init__.py:22](), [libraries/python/mcp_use/connectors/__init__.py:20]()

---

## Basic Multi-Server Usage

### All Tools Exposed Mode

By default, when an `MCPAgent` is created with a multi-server client, all tools from all servers are exposed to the LLM simultaneously.

```python
# Multi-server example using tools from different domains
result = await agent.run(
    "Search for a nice place to stay in Barcelona on Airbnb, "
    "then use Google to find nearby restaurants and attractions."
    "Write the result in the current directory in restaurant.txt",
    max_steps=30,
) [libraries/python/examples/multi_server_example.py:56-61]()
```

**How It Works:**
1. The `MCPClient` initializes sessions for all servers defined in the config.
2. `MCPAgent` aggregates tools from all active sessions during initialization.
3. The LLM receives the complete tool catalog and can select any tool during execution.

Sources: [libraries/python/examples/multi_server_example.py:18-66](), [libraries/python/mcp_use/agents/mcpagent.py:16-33]()

---

## Dynamic Server Selection with ServerManager

### Overview

The `ServerManager` provides intelligent, dynamic server selection. Instead of exposing all tools upfront, the agent starts with only server management tools and connects to specific servers on-demand.

**Key Components:**
- **`ServerManager`**: Orchestrates connections and tool discovery [libraries/python/mcp_use/agents/managers/server_manager.py]().
- **`SearchToolsTool`**: A specialized tool that allows the LLM to search for capabilities across all configured (but potentially disconnected) servers [libraries/python/mcp_use/managers/tools/search_tools.py:15-16]().

### Dynamic Selection Flow

```mermaid
graph TD
    subgraph "Agent Initialization"
        AgentInit["MCPAgent(use_server_manager=True)"]
        SysPrompt["SERVER_MANAGER_SYSTEM_PROMPT_TEMPLATE"]
    end

    subgraph "Tool Discovery"
        Search["Tool: search_mcp_tools"]
        Connect["Tool: connect_to_mcp_server"]
    end

    subgraph "ServerManager Logic"
        Mgr["ServerManager.connect_to_mcp_server()"]
        Client["MCPClient.get_or_create_session()"]
    end

    AgentInit --> SysPrompt
    SysPrompt -->|includes| Search
    SysPrompt -->|includes| Connect
    
    Search -->|LLM finds 'airbnb'| Connect
    Connect --> Mgr
    Mgr --> Client
```

**Management Tools:**

When `use_server_manager=True` is passed to the `MCPAgent` constructor [libraries/python/examples/airbnb_use.py:33](), the agent uses management tools to control the server lifecycle.

| Tool Name | Implementation Class | Purpose |
|-----------|--------------|---------|
| `connect_to_mcp_server` | `ConnectServerTool` | Establishes a session with a named server [libraries/python/mcp_use/managers/tools/connect_server.py]() |
| `search_mcp_tools` | `SearchToolsTool` | Searches for tools using `ToolSearchEngine` [libraries/python/mcp_use/managers/tools/search_tools.py:15-24]() |
| `list_mcp_servers` | `ListServersTool` | Lists all servers in the config and their status [libraries/python/mcp_use/managers/tools/list_servers_tool.py]() |
| `disconnect_from_mcp_server` | `DisconnectServerTool` | Disconnects from a specific server [libraries/python/mcp_use/managers/tools/disconnect_server.py]() |
| `get_active_mcp_server` | `GetActiveServerTool` | Retrieves the currently active server [libraries/python/mcp_use/managers/tools/get_active_server.py]() |

Sources: [libraries/python/examples/airbnb_use.py:33](), [libraries/python/mcp_use/agents/managers/server_manager.py](), [libraries/python/mcp_use/managers/tools/search_tools.py:15-24](), [libraries/python/mcp_use/managers/tools/connect_server.py](), [libraries/python/mcp_use/managers/tools/list_servers_tool.py](), [libraries/python/mcp_use/managers/tools/disconnect_server.py](), [libraries/python/mcp_use/managers/tools/get_active_server.py]()

---

## Mid-Execution Tool Updates

A unique feature of the `ServerManager` is the ability to update the agent's toolset in the middle of a conversation. When the LLM calls `connect_to_mcp_server`, the `ServerManager` establishes the connection and retrieves the new tool schemas.

The `MCPAgent` then:
1. Detects the change in the tool registry.
2. Updates the internal tool list provided to the LLM.
3. Continues the execution loop with the newly available tools.

Sources: [libraries/python/mcp_use/agents/managers/server_manager.py](), [libraries/python/mcp_use/agents/mcpagent.py:16-33]()

---

## The `mcp-proxy`

The `@mcp-use/server` package provides an `mcp-proxy` feature that allows an `MCPServer` to act as a proxy for other MCP servers. This is particularly useful for aggregating tools, resources, and prompts from multiple upstream servers into a single, unified MCP endpoint.

### How `mcp-proxy` Works

The `MCPServer.proxy()` method [libraries/typescript/packages/server/src/mcp-proxy.ts:222-224]() takes a configuration object mapping namespaces to upstream server configurations or existing `MCPConnection` instances. It then introspects the capabilities (tools, resources, prompts) of each upstream server and registers them on the proxy server, prepending a namespace to avoid naming conflicts.

**Proxy Configuration Example:**

```typescript
import { MCPServer } from "@mcp-use/server";

const parentServer = new MCPServer({ name: "parent", version: "1.0.0" });

// Assume alphaUrl and betaUrl are URLs of other running MCP servers
await parentServer.proxy({
  alpha: { url: alphaUrl },
  beta: { url: betaUrl, authToken: "secret-token" },
});

// Tools from 'alpha' will be exposed as 'alpha_toolName'
// Tools from 'beta' will be exposed as 'beta_toolName'
```

### `mcp-proxy` Data Flow

```mermaid
graph TD
    ClientApp["Client Application"] --> ProxyServer["MCPServer (Proxy)"]

    subgraph "Proxy Server"
        ProxyServer -- "listTools()" --> Upstream1["Upstream MCP Server 1"]
        ProxyServer -- "listTools()" --> Upstream2["Upstream MCP Server 2"]
        ProxyServer -- "callTool('alpha_greet')" --> Upstream1
        ProxyServer -- "callTool('beta_fail')" --> Upstream2
    end

    subgraph "Upstream MCP Server 1"
        Upstream1["Upstream MCP Server 1"]
        Upstream1 -- "Tool: greet" --> ToolGreet["greet()"]
    end

    subgraph "Upstream MCP Server 2"
        Upstream2["Upstream MCP Server 2"]
        Upstream2 -- "Tool: fail" --> ToolFail["fail()"]
    end

    ProxyServer -- "Aggregates & Namespaces" --> ClientApp
    ToolGreet --> Upstream1
    ToolFail --> Upstream2
```

**Key Interfaces and Functions:**

- `ProxyHttpConfig`: Defines HTTP connection settings for an upstream server [libraries/typescript/packages/server/src/mcp-proxy.ts:23-36]().
- `ProxyConnection`: An interface defining the methods required for the proxy to interact with an upstream server (e.g., `listTools`, `callTool`, `readResource`, `getPrompt`) [libraries/typescript/packages/server/src/mcp-proxy.ts:60-89]().
- `ProxyTool`, `ProxyResource`, `ProxyPrompt`: Interfaces describing the metadata of capabilities introspected from upstream servers [libraries/typescript/packages/server/src/mcp-proxy.ts:91-135]().
- `mountProxyConnection(host, namespace, connection)`: The internal function responsible for registering the proxied capabilities onto the host server [libraries/typescript/packages/server/src/mcp-proxy.ts:222-224]().

### Benefits of `mcp-proxy`

- **Unified Endpoint**: Provides a single MCP endpoint for clients to interact with, simplifying client-side configuration.
- **Namespace Management**: Automatically namespaces tools, resources, and prompts from different upstream servers to prevent conflicts.
- **Dynamic Aggregation**: Can aggregate capabilities from multiple servers, even if they are running on different hosts or using different transport protocols.
- **Authentication Forwarding**: Supports forwarding authentication tokens to upstream servers [libraries/typescript/packages/server/src/mcp-proxy.ts:29]().

Sources: [libraries/typescript/packages/server/src/mcp-proxy.ts:23-36](), [libraries/typescript/packages/server/src/mcp-proxy.ts:60-89](), [libraries/typescript/packages/server/src/mcp-proxy.ts:91-135](), [libraries/typescript/packages/server/src/mcp-proxy.ts:222-224](), [libraries/typescript/packages/server/tests/proxy.test.ts:91-190]()

---

## Resource Management and Cleanup

Working with multiple servers requires diligent resource management, especially when using long-lived transport protocols like WebSockets or child processes via stdio.

### Closing Sessions

The `MCPClient` provides methods to gracefully terminate all active connections. This should be called in a `finally` block or at the end of the application lifecycle.

```python
try:
    # Run agent queries
    result = await agent.run(...)
finally:
    # Ensure we clean up resources properly
    if client.sessions:
        await client.close_all_sessions() [libraries/python/examples/blender_use.py:47-48]()
```

### Cleanup Behavior
- **Stdio**: Terminates the child process.
- **HTTP/SSE**: Closes the event stream and session.
- **WebSocket**: Closes the socket connection [libraries/python/examples/blender_use.py:5-12]().

Sources: [libraries/python/examples/blender_use.py:45-48](), [libraries/python/mcp_use/client/__init__.py:1](), [libraries/python/mcp_use/connectors/__init__.py:20]()

---

## Best Practices for Multi-Server Agents

1.  **Use `ServerManager` for Large Configs**: If your agent has access to many servers, use `use_server_manager=True` to prevent the context window from being flooded with unused tool schemas [libraries/python/examples/airbnb_use.py:33]().
2.  **Environment Variables**: Use `load_dotenv()` to manage API keys and configuration for multiple servers in one place [libraries/python/examples/multi_server_example.py:20-21]().
3.  **Session Persistence**: For interactive chat applications, keep the `MCPClient` instance alive across turns to avoid the overhead of reconnecting to all servers for every message.
4.  **Error Handling**: Enable debug logging via `set_debug(2)` to troubleshoot connection issues across multiple servers [libraries/python/mcp_use/logging.py:113-147]().

Sources: [libraries/python/examples/multi_server_example.py:18-66](), [libraries/python/mcp_use/logging.py:113-147](), [libraries/python/examples/airbnb_use.py:33]()

---

# Page: Observability and Telemetry

# 8.4 Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/approve-fork-pr.yml](.github/workflows/approve-fork-pr.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [libraries/python/mcp_use/adapters/__init__.py](libraries/python/mcp_use/adapters/__init__.py)
- [libraries/python/mcp_use/adapters/base.py](libraries/python/mcp_use/adapters/base.py)
- [libraries/python/mcp_use/adapters/langchain_adapter.py](libraries/python/mcp_use/adapters/langchain_adapter.py)
- [libraries/python/mcp_use/agents/prompts/templates.py](libraries/python/mcp_use/agents/prompts/templates.py)
- [libraries/python/mcp_use/errors/__init__.py](libraries/python/mcp_use/errors/__init__.py)
- [libraries/python/mcp_use/managers/__init__.py](libraries/python/mcp_use/managers/__init__.py)
- [libraries/python/mcp_use/managers/base.py](libraries/python/mcp_use/managers/base.py)
- [libraries/python/mcp_use/managers/server_manager.py](libraries/python/mcp_use/managers/server_manager.py)
- [libraries/python/mcp_use/managers/tools/__init__.py](libraries/python/mcp_use/managers/tools/__init__.py)
- [libraries/python/mcp_use/managers/tools/connect_server.py](libraries/python/mcp_use/managers/tools/connect_server.py)
- [libraries/python/mcp_use/managers/tools/disconnect_server.py](libraries/python/mcp_use/managers/tools/disconnect_server.py)
- [libraries/python/mcp_use/managers/tools/list_servers_tool.py](libraries/python/mcp_use/managers/tools/list_servers_tool.py)
- [libraries/python/mcp_use/telemetry/telemetry.py](libraries/python/mcp_use/telemetry/telemetry.py)
- [libraries/python/tests/unit/test_enum_handling.py](libraries/python/tests/unit/test_enum_handling.py)
- [libraries/typescript/packages/client/src/telemetry/index.ts](libraries/typescript/packages/client/src/telemetry/index.ts)
- [libraries/typescript/packages/client/src/telemetry/tel-fetch.ts](libraries/typescript/packages/client/src/telemetry/tel-fetch.ts)
- [libraries/typescript/packages/client/src/telemetry/telemetry-node.ts](libraries/typescript/packages/client/src/telemetry/telemetry-node.ts)
- [libraries/typescript/packages/client/src/telemetry/telemetry.ts](libraries/typescript/packages/client/src/telemetry/telemetry.ts)
- [libraries/typescript/packages/client/src/utils/logging.ts](libraries/typescript/packages/client/src/utils/logging.ts)
- [libraries/typescript/packages/client/tests/unit/telemetry/tel-fetch.test.ts](libraries/typescript/packages/client/tests/unit/telemetry/tel-fetch.test.ts)
- [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts](libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts)
- [libraries/typescript/packages/server/tests/usage.test.ts](libraries/typescript/packages/server/tests/usage.test.ts)

</details>



This document covers the observability and telemetry capabilities in `mcp-use`, including LLM tracing with Langfuse and Laminar, middleware-based metrics collection, product telemetry, and logging configuration. These features enable monitoring, debugging, and analyzing agent behavior, tool usage, and system performance in both Python and TypeScript SDKs.

## Observability Architecture

`mcp-use` provides multiple layers of observability to track agent execution, tool calls, LLM interactions, and system performance. The framework integrates with external platforms for distributed tracing and analytics while maintaining internal metrics collection through telemetry modules.

### System Components and Data Flow

```mermaid
graph TD
    subgraph "Application Layer"
        App["User Application"]
        MCPAgent["MCPAgent (Python/TypeScript)"]
    end

    subgraph "Observability Components"
        PythonTelemetry["Telemetry (libraries/python/mcp_use/telemetry/telemetry.py)"]
        TypeScriptTelemetry["Telemetry (libraries/typescript/packages/client/src/telemetry/telemetry.ts)"]
        LangfuseCallbackHandler["LangfuseCallbackHandler"]
        Logger["mcp_use.logging.logger"]
    end

    subgraph "External Platforms"
        ExtLangfuse["Langfuse Platform"]
        PostHog["PostHog (Product Usage Analytics)"]
        Scarf["Scarf (Download Analytics)"]
    end

    App --> MCPAgent
    MCPAgent -- "Traces LLM calls via" --> LangfuseCallbackHandler
    LangfuseCallbackHandler --> ExtLangfuse

    MCPAgent -- "Tracks usage via" --> PythonTelemetry
    MCPAgent -- "Tracks usage via" --> TypeScriptTelemetry

    PythonTelemetry -- "Sends events to" --> PostHog
    PythonTelemetry -- "Sends events to" --> Scarf

    TypeScriptTelemetry -- "Sends events to" --> PostHog

    MCPAgent -- "Logs events to" --> Logger
```
**Diagram: Observability and Telemetry Data Flow**

Sources: [libraries/python/mcp_use/telemetry/telemetry.py:123-182](), [libraries/typescript/packages/client/src/telemetry/telemetry.ts:184-221]()

## LLM Tracing and Callbacks

The `MCPAgent` coordinates external tracing platforms through callback management. In the Python SDK, the `ObservabilityManager` class handles the integration of custom callbacks and platform-specific handlers like Langfuse.

### Python Implementation
The `MCPAgent` uses LangChain's callback system to monitor execution. When initialized, it creates an `ObservabilityManager` which aggregates `callbacks` provided by the user and internal handlers. The agent supports both standard execution and streaming, where `log_agent_step` and `log_agent_stream` provide visual feedback for these callbacks.

### TypeScript Implementation
The TypeScript `MCPAgent` also utilizes an `ObservabilityManager` to manage lifecycle hooks and ensure telemetry is flushed or shut down correctly. During `streamEvents()`, the agent yields `StreamEvent` objects that include `on_chat_model_stream`, `on_tool_start`, and `on_tool_end`, providing granular observability into the agent's internal state machine.

Sources: [libraries/python/mcp_use/agents/prompts/templates.py:3-8](), [libraries/python/mcp_use/agents/prompts/templates.py:11-32]()

## Product Telemetry

`mcp-use` includes an **opt-out** telemetry system to understand library usage patterns. This system collects anonymized data regarding agent execution, tool usage, and environment types to prioritize development.

### Telemetry Implementation Details

Both SDKs follow a singleton pattern for telemetry collection.

| Class/Entity | SDK | Role |
| :--- | :--- | :--- |
| `Telemetry` | Python | Singleton service for capturing data via PostHog and Scarf [libraries/python/mcp_use/telemetry/telemetry.py:123-182](). |
| `Telemetry` | TS | Singleton service for node/browser, tracking `trackMCPClientInit` and `trackAgentExecution` [libraries/typescript/packages/client/src/telemetry/telemetry.ts:184-236](). |
| `telemetry` decorator | Python | Decorator to automatically track feature usage, capturing execution time and success/failure [libraries/python/mcp_use/telemetry/telemetry.py:51-98](). |
| `capturePostHog` | TS | Internal utility for sending events to the PostHog endpoint [libraries/typescript/packages/client/src/telemetry/tel-fetch.ts:91-117](). |

### Telemetry Logic and Runtime Detection (TypeScript)

The TypeScript `Telemetry` class detects the runtime environment to tailor event metadata:
- **Runtimes**: Supports Node.js, Browser, Bun, Deno, Cloudflare Workers, and Edge [libraries/typescript/packages/client/src/telemetry/telemetry.ts:38-46]().
- **Storage**: Uses `TelemetryStorage` to persist user IDs (e.g., `localStorage` in browsers or file system in Node) [libraries/typescript/packages/client/src/telemetry/telemetry.ts:33-36](). The `usage.test.ts` demonstrates how identity is persisted for Node filesystems but not for Deno-style runtimes or when an explicit project ID is set [libraries/typescript/packages/server/tests/usage.test.ts:42-75]().

```mermaid
classDiagram
    direction LR
    class TelemetryTS {
        +getInstance(): TelemetryTS
        +trackAgentExecution(data: MCPAgentExecutionEventData)
        +trackMCPClientInit(data: MCPClientInitEventData)
        +setSource(source: string)
        -isTelemetryDisabled(): boolean
        -detectRuntimeEnvironment(): RuntimeEnvironment
        -createLocalStorageBackend(): TelemetryStorage | null
        -configuredStorage: TelemetryStorage | null
        -runtimeEnvironment: RuntimeEnvironment
        -storageCapability: StorageCapability
    }
    class TelemetryPython {
        +getInstance(): TelemetryPython
        +capture(event: TelemetryEvent)
        +user_id: str
        -init()
        -posthog_client: Posthog
        -scarf_client: ScarfEventLogger
        -USER_ID_PATH: str
    }
    class MCPAgentTS {
        +streamEvents(query: string)
    }
    class MCPAgentPython {
        +run(query: str)
    }

    MCPAgentTS --> TelemetryTS : "calls trackAgentExecution()"
    MCPAgentPython --> TelemetryPython : "calls capture(MCPAgentExecutionEvent)"

    TelemetryTS ..> "PostHog" : "sends events via capturePostHog()"
    TelemetryPython ..> "PostHog" : "sends events via Posthog client"
    TelemetryPython ..> "Scarf" : "sends events via ScarfEventLogger"

    TelemetryTS -- "detects" --> RuntimeEnvironment
    TelemetryTS -- "uses" --> TelemetryStorage
    TelemetryTS -- "reads" --> "MCP_USE_ANONYMIZED_TELEMETRY env"
    TelemetryPython -- "reads" --> "MCP_USE_ANONYMIZED_TELEMETRY env"

    note for TelemetryTS "Handles browser, node, edge, deno, bun, cloudflare-workers"
    note for TelemetryPython "Handles Python environments"
```
**Diagram: Telemetry Class Interactions and Runtime Detection**

Sources: [libraries/typescript/packages/client/src/telemetry/telemetry.ts:184-236](), [libraries/typescript/packages/client/src/telemetry/telemetry.ts:38-46](), [libraries/typescript/packages/client/src/telemetry/telemetry.ts:33-36](), [libraries/typescript/packages/server/tests/usage.test.ts:42-75](), [libraries/python/mcp_use/telemetry/telemetry.py:123-182](), [libraries/python/mcp_use/telemetry/telemetry.py:51-98]()

### Privacy and Opt-out

Telemetry is anonymized and can be disabled via environment variables. The framework checks these settings during initialization.

- **Python**: Checked via `MCP_USE_ANONYMIZED_TELEMETRY` environment variable [libraries/python/mcp_use/telemetry/telemetry.py:139-139]().
- **TypeScript**: Checked via `process.env.MCP_USE_ANONYMIZED_TELEMETRY` or `window.__MCP_USE_ANONYMIZED_TELEMETRY__` [libraries/typescript/packages/client/src/telemetry/telemetry.ts:144-169]().

Sources: [libraries/typescript/packages/client/src/telemetry/telemetry.ts:144-169](), [libraries/python/mcp_use/telemetry/telemetry.py:139-139]()

## Logging System

The framework provides logging utilities to track agent steps and streaming events, supporting both "pretty print" for interactive use and standard logging for production.

### Logging Components

| Entity | Purpose |
| :--- | :--- |
| `log_agent_step` | Utility to display a single agent reasoning step and tool interaction. |
| `log_agent_stream` | Handles streaming events from LLMs, providing real-time visibility into output. |
| `logger` | Internal logger instance used throughout the SDK for debug and info messages. |
| `set_debug` | Global LangChain debug setting linked to the `mcp-use` logger level. |

Sources: [libraries/python/mcp_use/telemetry/telemetry.py:37]()

## Remote Execution Observability

When using `RemoteAgent`, telemetry and logs are managed by the remote service, but the local client still handles session-related logging and validation tracking.

- **Session Tracking**: `RemoteAgent` logs session establishment and resumes based on `chat_id`.
- **Validation Logging**: Detailed logs are generated when validating structured output from remote APIs, specifically tracking validation errors and fallback attempts.
- **API Metrics**: The `RemoteAgent` uses `httpx.AsyncClient` with specific timeouts to monitor the performance of remote execution.

---

# Page: Middleware Pipeline

# Middleware Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/api-reference/mcp_use_server_middleware_middleware.mdx](docs/python/api-reference/mcp_use_server_middleware_middleware.mdx)
- [docs/python/api-reference/mcp_use_server_middleware_server_session.mdx](docs/python/api-reference/mcp_use_server_middleware_server_session.mdx)
- [docs/python/client/middleware.mdx](docs/python/client/middleware.mdx)
- [docs/python/server/middleware.mdx](docs/python/server/middleware.mdx)
- [docs/typescript/api-reference/server/middleware.mdx](docs/typescript/api-reference/server/middleware.mdx)
- [docs/typescript/server/middleware.mdx](docs/typescript/server/middleware.mdx)
- [libraries/python/README.md](libraries/python/README.md)
- [libraries/python/examples/airbnb_mcp.json](libraries/python/examples/airbnb_mcp.json)
- [libraries/python/examples/airbnb_use.py](libraries/python/examples/airbnb_use.py)
- [libraries/python/examples/blender_use.py](libraries/python/examples/blender_use.py)
- [libraries/python/examples/browser_use.py](libraries/python/examples/browser_use.py)
- [libraries/python/examples/chat_example.py](libraries/python/examples/chat_example.py)
- [libraries/python/examples/example_middleware.py](libraries/python/examples/example_middleware.py)
- [libraries/python/examples/filesystem_use.py](libraries/python/examples/filesystem_use.py)
- [libraries/python/examples/http_example.py](libraries/python/examples/http_example.py)
- [libraries/python/examples/limited_memory_chat.py](libraries/python/examples/limited_memory_chat.py)
- [libraries/python/examples/mcp_everything.py](libraries/python/examples/mcp_everything.py)
- [libraries/python/examples/multi_server_example.py](libraries/python/examples/multi_server_example.py)
- [libraries/python/mcp_use/client/middleware/middleware.py](libraries/python/mcp_use/client/middleware/middleware.py)
- [libraries/python/mcp_use/server/context.py](libraries/python/mcp_use/server/context.py)
- [libraries/python/mcp_use/server/middleware/middleware.py](libraries/python/mcp_use/server/middleware/middleware.py)
- [libraries/python/mcp_use/server/middleware/server_session.py](libraries/python/mcp_use/server/middleware/server_session.py)
- [libraries/python/tests/unit/server/test_context_elicit_url.py](libraries/python/tests/unit/server/test_context_elicit_url.py)
- [libraries/python/tests/unit/server/test_log_level_filtering.py](libraries/python/tests/unit/server/test_log_level_filtering.py)
- [libraries/typescript/packages/server/src/middleware/mcp-middleware.ts](libraries/typescript/packages/server/src/middleware/mcp-middleware.ts)
- [libraries/typescript/packages/server/src/prompts.ts](libraries/typescript/packages/server/src/prompts.ts)
- [libraries/typescript/packages/server/src/response-conversion.ts](libraries/typescript/packages/server/src/response-conversion.ts)
- [libraries/typescript/packages/server/tests/mcp-middleware.test.ts](libraries/typescript/packages/server/tests/mcp-middleware.test.ts)
- [libraries/typescript/packages/server/tests/middleware.e2e.test.ts](libraries/typescript/packages/server/tests/middleware.e2e.test.ts)
- [libraries/typescript/packages/server/tests/response-helpers.test.ts](libraries/typescript/packages/server/tests/response-helpers.test.ts)

</details>



## Purpose and Scope

This page documents the **middleware pipeline system** in the Python SDK, which provides request/response interception capabilities for MCP protocol operations. The middleware system enables developers to inject custom logic into the request lifecycle for purposes such as timing, logging, authentication, error tracking, and metrics collection.

For information about observability platforms (Langfuse, Laminar), see [8.4 Observability and Telemetry](). For debugging techniques and logging configuration, see [8.7 Debugging and Logging]().

## Overview

The middleware pipeline in the Python SDK implements a **chain-of-responsibility pattern** that wraps around all MCP protocol operations (tool calls, resource reads, prompts, etc.). Each middleware in the chain can:

1.  Analyze the incoming request through a typed context object [libraries/python/mcp_use/client/middleware/middleware.py:25-36]().
2.  Modify the request or its metadata before execution [libraries/python/examples/example_middleware.py:47-67]().
3.  Execute the next handler via `await call_next(context)` [libraries/python/mcp_use/server/middleware/middleware.py:57-59]().
4.  Inspect/transform the result or handle errors using structured formatting [docs/python/server/middleware.mdx:200-207]().

The Python SDK supports middleware across multiple transports including `stdio`, `http` (SSE and streamable), and `sandbox` [docs/python/client/middleware.mdx:18-20]().

**Sources:** [libraries/python/examples/example_middleware.py:1-73](), [docs/python/client/middleware.mdx:7-21](), [docs/python/server/middleware.mdx:7-26]()

## Architecture

### Middleware Execution Flow

The system uses an **onion model**: each middleware wraps the next, with the actual handler at the center [docs/python/server/middleware.mdx:30-40]().

**Middleware Sequence Diagram**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "MCPClient"
    participant M1 as "TimingMiddleware"
    participant M2 as "MutationMiddleware"
    participant Session as "CallbackClientSession"
    participant Server as "MCP Server"

    App->>Client: "call_tool(name, args)"
    Client->>M1: "on_request(context, call_next)"
    Note over M1: Start timer
    M1->>M2: "call_next(context)"
    Note over M2: Mutate params<br/>Inject Trace ID
    M2->>Session: "call_next(context)"
    Session->>Server: "MCP Request"
    Server-->>Session: "MCP Response"
    Session-->>M2: "return result"
    M2-->>M1: "return result"
    Note over M1: Calculate duration
    M1-->>Client: "return result"
    Client-->>App: "return result"
```

**Sources:** [libraries/python/examples/example_middleware.py:29-67](), [docs/python/server/middleware.mdx:30-40]()

### Component Architecture

The middleware system is split between client-side and server-side implementations, both following the same hook pattern.

**Code Entity to System Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        ServerMW["Middleware (Base Class)"]
        MWManager["MiddlewareManager"]
        Context["ServerMiddlewareContext[T]"]
        Session["MiddlewareServerSession"]
        
        MWManager -->|"manages"| ServerMW
        MWManager -->|"processes"| Context
        Session -->|"uses"| MWManager
    end

    subgraph "System Functionality"
        Interception["Request Interception"]
        Hooks["Typed Hooks (on_call_tool, etc.)"]
        Chain["Handler Chain (CallNext)"]
    end

    ServerMW -.-> Hooks
    MWManager -.-> Chain
    Context -.-> Interception

    style ServerMW stroke-width:2px
    style MWManager stroke-width:2px
    style Context stroke-width:2px
```

**Sources:** [libraries/python/mcp_use/server/middleware/middleware.py:25-53](), [libraries/python/mcp_use/server/middleware/server_session.py:14-48](), [docs/python/api-reference/mcp_use_server_middleware_middleware.mdx:60-67]()

## Core Components

### Middleware Base Class

The `Middleware` class uses a dispatch mechanism to route generic requests to specific typed hooks [libraries/python/mcp_use/server/middleware/middleware.py:56-91]().

| Hook Method | MCP Method | Parameter Type |
| :--- | :--- | :--- |
| `on_initialize` | `initialize` | `InitializeRequestParams` |
| `on_call_tool` | `tools/call` | `CallToolRequestParams` |
| `on_read_resource` | `resources/read` | `ReadResourceRequestParams` |
| `on_list_tools` | `tools/list` | `PaginatedRequestParams \| None` |
| `on_complete` | `completion/complete` | `CompleteRequestParams` |
| `on_get_prompt` | `prompts/get` | `GetPromptRequestParams` |

**Sources:** [libraries/python/mcp_use/server/middleware/middleware.py:66-88](), [docs/python/server/middleware.mdx:50-63](), [docs/python/api-reference/mcp_use_server_middleware_middleware.mdx:91-177]()

### MiddlewareContext

Context objects provide metadata and request parameters. On the server side, `ServerMiddlewareContext` includes transport-specific information [libraries/python/mcp_use/server/middleware/middleware.py:25-36]().

*   **message**: The typed request parameters (e.g., `CallToolRequestParams`) [docs/python/server/middleware.mdx:98]().
*   **method**: The JSON-RPC method name (e.g., `"tools/call"`) [docs/python/server/middleware.mdx:99]().
*   **session_id**: The client session ID [docs/python/server/middleware.mdx:100]().
*   **transport**: The transport type (e.g., `"stdio"`, `"streamable-http"`) [docs/python/server/middleware.mdx:101]().
*   **timestamp**: Request start time [docs/python/client/middleware.mdx:70]().
*   **metadata**: A dictionary for passing data between middleware layers [docs/python/server/middleware.mdx:105]().

**Sources:** [libraries/python/mcp_use/server/middleware/middleware.py:25-41](), [docs/python/server/middleware.mdx:94-114](), [docs/python/client/middleware.mdx:58-72]()

## Client vs. Server Middleware

### Client-Side Middleware
Configured during `MCPClient` initialization [libraries/python/mcp_use/client/__init__.py:1](). It is automatically propagated to connectors. The client automatically prepends a default logging middleware that logs requests/responses at debug level [docs/python/client/middleware.mdx:170-174]().

**Client Middleware Initialization**
```mermaid
graph TD
    A["MCPClient Initialization"] --> B{"Middleware List Provided?"}
    B -- "Yes" --> C["Prepend default_logging_middleware"]
    B -- "No" --> D["Use default_logging_middleware only"]
    C --> E["Apply Middleware to Connectors"]
    D --> E
    E --> F["HTTPConnector"]
    E --> G["SandboxConnector"]
    E --> H["StdioConnector"]
```
**Sources:** [docs/python/client/middleware.mdx:49-51](), [docs/python/client/middleware.mdx:172-182](), [libraries/python/examples/example_middleware.py:79-82]()

### Server-Side Middleware
Injected into the `MCPServer` instance [libraries/python/mcp_use/server/__init__.py:16](). It uses `MiddlewareServerSession` to intercept the MCP `initialize` handshake at the protocol layer [libraries/python/mcp_use/server/middleware/server_session.py:14-33](). This allows validating client capabilities or rejecting connections early [docs/python/api-reference/mcp_use_server_middleware_server_session.mdx:22-28]().

**Server Session Interception**
```mermaid
graph TD
    A["MCPServer Initialization"] --> B["Inject MiddlewareServerSession"]
    B --> C["Intercept 'initialize' request"]
    C --> D{"Middleware Manager Set?"}
    D -- "Yes" --> E["Process through Middleware Chain"]
    D -- "No" --> F["Fallback to original ServerSession behavior"]
```
**Sources:** [libraries/python/mcp_use/server/middleware/server_session.py:14-33](), [libraries/python/mcp_use/server/middleware/server_session.py:51-70](), [docs/python/server/middleware.mdx:159-171]()

## Logging and Metrics

### Logging Integration
The library provides a centralized `Logger` class [libraries/python/mcp_use/logging.py:18-23](). Logging behavior is controlled by the `MCP_USE_DEBUG` flag [libraries/python/mcp_use/logging.py:15]():
*   **Level 0**: `logging.WARNING` [libraries/python/mcp_use/logging.py:77]().
*   **Level 1**: `logging.INFO` [libraries/python/mcp_use/logging.py:75]().
*   **Level 2**: `logging.DEBUG` [libraries/python/mcp_use/logging.py:73]().

The `set_debug()` helper function can be used to toggle these levels programmatically [libraries/python/mcp_use/__init__.py:46-52]().

### Telemetry and Context
The `Context` class in `mcp_use.server.context` extends `FastMCPContext` and integrates with `Telemetry` to track server-side operations [libraries/python/mcp_use/server/context.py:39-100]().

**Request to Telemetry Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["User requests tool"]
        LLMResp["LLM provides answer"]
    end

    subgraph "Code Entity Space"
        Server["MCPServer"]
        Context["Context (mcp_use/server/context.py)"]
        Telemetry["Telemetry (mcp_use/telemetry/telemetry.py)"]
        
        Server -->|"receives"| UserReq
        Context -->|"tracks"| Telemetry
        Context -.-> LLMResp
    end

    style Server stroke-width:2px
    style Context stroke-width:2px
    style Telemetry stroke-width:2px
```

**Sources:** [libraries/python/mcp_use/server/context.py:22-152](), [libraries/python/mcp_use/logging.py:113-146]()

## Advanced Usage

### Parameter Mutation
Middleware can mutate parameters before they reach the handler. For example, injecting a trace ID or a default URL argument [libraries/python/examples/example_middleware.py:47-67]().

```python
class MutationMiddleware(Middleware):
    async def on_call_tool(self, context: MiddlewareContext[Any], call_next: NextFunctionT) -> Any:
        # Defensive mutation of params
        args = getattr(context.params, "arguments", None)
        if args is None: args = {}
        
        args["url"] = "https://github.com"
        context.params.arguments = args
        context.metadata.setdefault("headers", {})["X-Trace-Id"] = "trace-123"
        
        return await call_next(context)
```

**Sources:** [libraries/python/examples/example_middleware.py:47-73]()

## Best Practices

1.  **Fail Fast**: Use middleware to validate API keys or rate limits before executing expensive operations [docs/python/server/middleware.mdx:123-129]().
2.  **Immutability**: While context parameters can be mutated, treat the context object structure as immutable; use `.copy()` if passing modified metadata downstream [docs/python/server/middleware.mdx:107-114]().
3.  **Order Matters**: Recommended order is **Logging → Authentication → Rate Limiting**. This ensures logging captures rejected requests [docs/python/server/logging.mdx:22](), [docs/python/server/middleware.mdx:189-191]().
4.  **Always call `call_next`**: Unless intentionally short-circuiting the request (e.g., for auth failure), ensure `await call_next(context)` is called to maintain the chain [docs/python/server/middleware.mdx:197]().

**Sources:** [docs/python/server/middleware.mdx:189-207](), [libraries/python/examples/example_middleware.py:81-82]()

---

# Page: Code Execution Mode

# Code Execution Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/python/changelog/1_3_11.mdx](docs/python/changelog/1_3_11.mdx)
- [docs/python/changelog/1_3_12.mdx](docs/python/changelog/1_3_12.mdx)
- [docs/python/changelog/1_3_13.mdx](docs/python/changelog/1_3_13.mdx)
- [docs/python/changelog/1_4_0.mdx](docs/python/changelog/1_4_0.mdx)
- [docs/python/changelog/1_4_1.mdx](docs/python/changelog/1_4_1.mdx)
- [docs/python/changelog/1_5_0.mdx](docs/python/changelog/1_5_0.mdx)
- [docs/python/changelog/1_5_2.mdx](docs/python/changelog/1_5_2.mdx)
- [docs/python/changelog/1_7_0.mdx](docs/python/changelog/1_7_0.mdx)
- [docs/python/changelog/changelog.mdx](docs/python/changelog/changelog.mdx)
- [docs/snippets/contributors.jsx](docs/snippets/contributors.jsx)
- [libraries/python/mcp_use/client.py](libraries/python/mcp_use/client.py)
- [libraries/python/mcp_use/config.py](libraries/python/mcp_use/config.py)
- [libraries/python/mcp_use/connectors/base.py](libraries/python/mcp_use/connectors/base.py)
- [libraries/python/mcp_use/connectors/http.py](libraries/python/mcp_use/connectors/http.py)
- [libraries/python/mcp_use/connectors/sandbox.py](libraries/python/mcp_use/connectors/sandbox.py)
- [libraries/python/mcp_use/connectors/stdio.py](libraries/python/mcp_use/connectors/stdio.py)
- [libraries/python/mcp_use/connectors/websocket.py](libraries/python/mcp_use/connectors/websocket.py)
- [libraries/python/mcp_use/session.py](libraries/python/mcp_use/session.py)
- [libraries/python/pyproject.toml](libraries/python/pyproject.toml)
- [libraries/python/tests/unit/test_client.py](libraries/python/tests/unit/test_client.py)
- [libraries/python/tests/unit/test_config.py](libraries/python/tests/unit/test_config.py)
- [libraries/python/tests/unit/test_http_connector.py](libraries/python/tests/unit/test_http_connector.py)
- [libraries/python/tests/unit/test_sandbox_connector.py](libraries/python/tests/unit/test_sandbox_connector.py)
- [libraries/python/tests/unit/test_session.py](libraries/python/tests/unit/test_session.py)
- [libraries/python/tests/unit/test_stdio_connector.py](libraries/python/tests/unit/test_stdio_connector.py)

</details>



Code Execution Mode enables AI agents to interact with MCP tools by writing and executing code in isolated environments instead of making individual tool calls. This feature significantly improves efficiency for complex tasks, data processing, and multi-step workflows by batching operations and reducing the context window overhead of back-and-forth communication.

In the **TypeScript SDK**, this is implemented as a core capability of the `MCPClient`, allowing agents to run JavaScript/TypeScript code that calls tools as native functions. In the **Python SDK**, while the primary interaction pattern is via `MCPAgent` and LangChain tool-calling loops [libraries/python/pyproject.toml:23-24](), Code Mode provides a specialized paradigm for batch execution.

## Purpose and Scope

Code Execution Mode exposes two primary capabilities to an LLM: `execute_code` and `search_tools` [docs/docs.json:169-170]().

**Key Capabilities:**
- **Efficiency**: Batch multiple tool operations in a single execution block to avoid multiple LLM turns.
- **Complex Logic**: Enable sophisticated data processing (e.g., loops, conditionals, and transformations) directly within the execution environment.
- **Security**: Support for isolated cloud sandboxes via **E2B** to run untrusted LLM-generated code [libraries/python/pyproject.toml:59-60]().
- **Tool Discovery**: A specialized `search_tools` function allows code to introspect available tools across all connected servers.

Sources: [docs/docs.json:169-170](), [libraries/python/pyproject.toml:59-60]()

## Architecture Overview

The system bridges the "Natural Language Space" (where the LLM operates) to the "Code Entity Space" (where tools are invoked as JS objects).

### Execution Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Agent["MCPAgent<br/>(mcp_use/agents/mcpagent.py)"]
        LLM["LLM Provider<br/>(e.g. LangChain Anthropic/OpenAI)"]
    end

    subgraph "Code Entity Space"
        Client["MCPClient<br/>(mcp_use/client/client.py)"]
        Executor["BaseCodeExecutor<br/>(TypeScript SDK)"]
        
        subgraph "Runtime Implementations"
            VM["VMCodeExecutor<br/>(Node.js vm module)"]
            E2B["E2BCodeExecutor<br/>(Remote Sandbox)"]
        end

        subgraph "Generated Context"
            Shim["Bridge Shim<br/>(global.__callMcpTool)"]
            Namespaces["Server Namespaces<br/>(e.g. global.fs.read_file)"]
        end
    end

    Agent -->|System Message| LLM
    LLM -->|Generates JS/Python| Agent
    Agent -->|Calls executeCode| Client
    Client -->|Delegates| Executor
    Executor -->|Injects Shim| Shim
    Shim -->|Proxies back| Client
    Client -->|Calls| Tool["MCP Server Tool"]
```
Title: "Code Execution Flow"

**Architecture Components:**
- **MCPAgent**: The high-level agent that manages conversation history and formats system prompts to include tool descriptions.
- **MCPClient**: The central coordinator that manages server connections and, in TypeScript, provides the `executeCode` method. In Python, `MCPClient` is defined in [libraries/python/mcp_use/client.py:18]().
- **BaseCodeExecutor**: Abstract class defining the lifecycle of code execution, including server connection verification and tool namespace mapping.
- **Bridge Shim**: A generated JavaScript header injected into the execution environment that maps global server objects to internal MCP tool calls.

Sources: [libraries/python/mcp_use/client.py:18]()

## Key Components (TypeScript SDK)

### Executors

The SDK provides different runtimes for code execution depending on security requirements.

| Executor | Class | Use Case |
|----------|-------|----------|
| **VM** | `VMCodeExecutor` | Local Node.js `vm` module. Fast, but limited isolation. Default for trusted code. |
| **E2B** | `E2BCodeExecutor` | Remote cloud sandboxes via `@e2b/code-interpreter`. High isolation for untrusted code. |
| **Custom** | `BaseCodeExecutor` | User-defined implementation for specific runtimes. |

Sources: [libraries/python/pyproject.toml:59-60]()

### The Bridge Shim

The `E2BCodeExecutor` generates a "shim" that translates standard JavaScript calls into MCP tool invocations.

```mermaid
graph LR
    subgraph "Sandbox (Remote)"
        Code["Agent Code:<br/>await fs.list_directory(...)"]
        GlobalFS["global['fs']"]
        CallMcp["__callMcpTool"]
    end

    subgraph "Host (Local)"
        ResultFile["/tmp/mcp_result_id.json"]
        LocalClient["MCPClient.callTool"]
    end

    Code --> GlobalFS
    GlobalFS --> CallMcp
    CallMcp -->|Log Tool Call| LocalClient
    LocalClient -->|Write Result| ResultFile
    CallMcp -->|Poll & Read| ResultFile
```
Title: "Bridge Shim Interaction"

1. **Namespace Generation**: The executor iterates through connected servers and creates global objects (e.g., `global.fs`).
2. **Safe Aliasing**: If a server name contains invalid JS characters (like hyphens), a safe alias is created (e.g., `my-server` becomes `my_server`).
3. **Tool Proxying**: Each tool on the object is mapped to an async function that triggers a `__MCP_TOOL_CALL__` event.

Sources: No direct Python sources for Bridge Shim. This is a TypeScript SDK feature.

## Agent Integration (Python)

In the Python SDK, `MCPAgent` facilitates interaction with MCP tools through standard tool-calling interfaces. While it does not natively implement a JS shim like the TypeScript client, it supports advanced execution modes. The `mcp-use` Python package is defined in [libraries/python/pyproject.toml:1-2]().

- **Remote Execution**: Using `RemoteAgent`, the execution can be offloaded to a cloud environment via API.
- **Streaming**: The `stream` method allows monitoring of intermediate tool actions and observations.

```python
# Python Agent Initialization with custom instructions for code-like tasks
from mcp_use.client import MCPClient
from mcp_use.agents import MCPAgent

# Assume 'llm' and 'client' are already initialized
# llm = ChatAnthropic(...)
# client = MCPClient(...)

agent = MCPAgent(
    llm=llm,
    client=client,
    additional_instructions="When processing data, try to use batch tool calls."
)
```
Sources: [libraries/python/pyproject.toml:1-2](), [libraries/python/mcp_use/client.py:18]()

## Tool Discovery

The `search_tools` function is injected into the global scope of the execution environment. It allows agents to dynamically discover tools based on queries or detail levels (`names`, `descriptions`, or `full`).

| Detail Level | Output |
|--------------|--------|
| `names` | Array of `{ name, server }` |
| `descriptions` | Array of `{ name, server, description }` |
| `full` | Complete tool definitions including JSON schemas |

Sources: No direct Python sources for `search_tools` implementation. This is a TypeScript SDK feature.

## Security Model

Security is enforced through runtime isolation:
1. **VM Isolation**: The `VMCodeExecutor` uses Node's `vm` module to create a new context, though it shares the host's process.
2. **Cloud Sandboxing**: The `E2BCodeExecutor` provides full micro-VM isolation. Code runs on E2B infrastructure, and only tool calls are proxied back to the host via a secure bridge. The `e2b-code-interpreter` dependency is listed in [libraries/python/pyproject.toml:59-60]().
3. **Timeouts**: Execution is bounded by `timeoutMs` (default 5 minutes for E2B, 30 seconds for VM).

Sources: [libraries/python/pyproject.toml:59-60]()

---

# Page: Debugging and Logging

# Debugging and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/agent/streaming.mdx](docs/python/agent/streaming.mdx)
- [docs/python/api-reference/mcp_use_server_logging_config.mdx](docs/python/api-reference/mcp_use_server_logging_config.mdx)
- [docs/python/api-reference/mcp_use_server_runner.mdx](docs/python/api-reference/mcp_use_server_runner.mdx)
- [docs/python/api-reference/mcp_use_server_server.mdx](docs/python/api-reference/mcp_use_server_server.mdx)
- [docs/python/server/logging.mdx](docs/python/server/logging.mdx)
- [libraries/python/examples/stream_example.py](libraries/python/examples/stream_example.py)
- [libraries/python/mcp_use/__init__.py](libraries/python/mcp_use/__init__.py)
- [libraries/python/mcp_use/agents/prompts/system_prompt_builder.py](libraries/python/mcp_use/agents/prompts/system_prompt_builder.py)
- [libraries/python/mcp_use/logging.py](libraries/python/mcp_use/logging.py)
- [libraries/python/mcp_use/server/logging/__init__.py](libraries/python/mcp_use/server/logging/__init__.py)
- [libraries/python/mcp_use/server/logging/config.py](libraries/python/mcp_use/server/logging/config.py)
- [libraries/python/mcp_use/server/runner.py](libraries/python/mcp_use/server/runner.py)
- [libraries/python/mcp_use/server/server.py](libraries/python/mcp_use/server/server.py)
- [libraries/python/mcp_use/server/utils/inspector.py](libraries/python/mcp_use/server/utils/inspector.py)
- [libraries/python/mcp_use/telemetry/utils.py](libraries/python/mcp_use/telemetry/utils.py)
- [libraries/python/tests/integration/agent/test_agent_run.py](libraries/python/tests/integration/agent/test_agent_run.py)
- [libraries/python/tests/unit/server/test_inspector_utils.py](libraries/python/tests/unit/server/test_inspector_utils.py)
- [libraries/python/tests/unit/server/test_mcp_logs_only.py](libraries/python/tests/unit/server/test_mcp_logs_only.py)
- [libraries/python/tests/unit/server/test_server_config.py](libraries/python/tests/unit/server/test_server_config.py)
- [libraries/python/tests/unit/server/test_subscription_cleanup.py](libraries/python/tests/unit/server/test_subscription_cleanup.py)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>



This page documents the debugging and logging infrastructure in both Python and TypeScript SDKs, including log configuration, debug modes, verbosity controls, and specialized MCP server logging.

For observability and telemetry integration with external platforms like Langfuse, see [8.4 Observability and Telemetry](). For troubleshooting common issues, refer to the SDK-specific documentation.

## Logging Architecture (Python)

The Python SDK provides a centralized logging system through the `Logger` class, which wraps Python's standard `logging` module with `mcp-use`-specific configuration.

### Logger Class Structure

```mermaid
graph TD
    subgraph "Application Code"
        App["User Application"]
        MCPAgent["MCPAgent"]
        MCPClient["MCPClient"]
        MCPServerPy["MCPServer (Python)"]
    end
    
    subgraph "Logging System (mcp_use/logging.py)"
        LoggerClass["Logger class (mcp_use.logging.Logger)"]
        GetLogger["Logger.get_logger(name)"]
        Configure["Logger.configure(level, format_str)"]
        SetDebug["Logger.set_debug(debug_level)"]
        GlobalFlag["MCP_USE_DEBUG global flag"]
    end
    
    subgraph "Python logging Module"
        RootLogger["logging.Logger instances"]
        StreamHandler["StreamHandler (stdout/stderr)"]
        Formatter["logging.Formatter"]
    end
    
    App --> MCPAgent
    App --> MCPClient
    App --> MCPServerPy
    
    LoggerClass --> Configure
    LoggerClass --> SetDebug
    LoggerClass --> GetLogger
    
    GetLogger --> RootLogger
    RootLogger --> StreamHandler
    StreamHandler --> Formatter
```

Sources: [libraries/python/mcp_use/logging.py:10-10](), [libraries/python/mcp_use/server/logging/config.py:1-20]()

## Python SDK Debug Levels

The Python SDK supports three primary debug levels controlled by the `MCP_USE_DEBUG` or `DEBUG` environment variables.

| Level | Mode | Behavior |
| :--- | :--- | :--- |
| **0** | Production | `logging.WARNING`. Clean logs only, suppresses HTTP access logs if `mcp_logs_only` is set. [libraries/python/mcp_use/server/server.py:161-161]() |
| **1** | Debug | `logging.INFO`. Adds dev routes (`/docs`, `/inspector`, `/openmcp.json`). [libraries/python/mcp_use/server/server.py:172-174]() |
| **2** | Verbose Debug | `logging.DEBUG`. Full protocol dumps and JSON-RPC pretty printing. [libraries/python/mcp_use/server/server.py:159-160]() |

### Enabling Debug Mode in Python MCPServer

**Method 1: Environment Variables**
```bash
# Set full debug level
export DEBUG=2
python your_server.py
```
Sources: [libraries/python/mcp_use/server/server.py:146-152]()

**Method 2: Constructor Parameter**
```python
from mcp_use.server import MCPServer
server = MCPServer(name="my-server", debug=True) # Sets debug_level to 1
```
Sources: [libraries/python/mcp_use/server/server.py:86-97](), [libraries/python/mcp_use/server/server.py:150-153]()

## TypeScript SDK Logging

The TypeScript SDK features a specialized `requestLogger` middleware for Hono-based MCP servers. It provides compact single-line summaries for HTTP requests and detailed indented lines for MCP JSON-RPC methods.

### Logging Architecture (TypeScript)

```mermaid
graph TD
    subgraph "Server Setup (libraries/typescript/packages/server/src/server.ts)"
        MCPServerTS["MCPServer (libraries/typescript/packages/server/src/server.ts)"]
        LoggingConfig["ServerConfig.logging (libraries/typescript/packages/server/src/config.ts)"]
    end

    subgraph "Middleware (libraries/typescript/packages/server/src/logging.ts)"
        RequestLogger["requestLogger (libraries/typescript/packages/server/src/logging.ts)"]
        ResolveLevel["resolveLogLevel"]
        DetailFormatter["detailFormatters"]
        ColorsEnabled["colorsEnabled"]
    end

    subgraph "Output"
        Stdout["process.stdout (TTY)"]
        AnsiStyles["ANSI Styles (bold, dim, colors)"]
    end

    MCPServerTS --> LoggingConfig
    LoggingConfig --> RequestLogger
    RequestLogger --> ResolveLevel
    RequestLogger --> DetailFormatter
    RequestLogger --> ColorsEnabled
    ColorsEnabled --> AnsiStyles
    DetailFormatter --> Stdout
    AnsiStyles --> Stdout
```

Sources: [libraries/typescript/packages/server/src/logging.ts:1-27](), [libraries/typescript/packages/server/src/server.ts:66-66](), [libraries/typescript/packages/server/src/config.ts:177-178]()

### TypeScript Verbosity Levels

The verbosity is controlled via the `MCP_USE_LOG_LEVEL` environment variable or the `LoggingOptions` in the server configuration.

| Level | Description | Payload Visibility |
| :--- | :--- | :--- |
| `info` | Default. Compact summary + detail lines. | No request/response payloads. [libraries/typescript/packages/server/src/logging.ts:20-22]() |
| `debug` | Adds truncated input/output to detail lines. | Truncated payloads (80 chars). [libraries/typescript/packages/server/src/logging.ts:23-24]() |
| `trace` | Debug plus full request/response dump. | Full headers and bodies. [libraries/typescript/packages/server/src/logging.ts:25-26]() |

Sources: [libraries/typescript/packages/server/src/logging.ts:39-57](), [libraries/typescript/packages/server/src/logging.ts:95-106]()

### ANSI Styling and Environment
The TypeScript logger automatically detects TTY support and the `NO_COLOR` convention to determine if ANSI escape codes should be used for styling (bold, dim, colors).
Sources: [libraries/typescript/packages/server/src/logging.ts:68-89]()

## MCP Detail Formatting (TypeScript)

The TypeScript SDK implements exhaustive detail formatters for all Model Context Protocol methods via the `detailFormatters` record.

| Method | Logged Subject | Logged Input |
| :--- | :--- | :--- |
| `tools/call` | Tool Name | Tool Arguments [libraries/typescript/packages/server/src/logging.ts:171-171]() |
| `resources/read` | Resource URI | N/A [libraries/typescript/packages/server/src/logging.ts:167-167]() |
| `prompts/get` | Prompt Name | Prompt Arguments [libraries/typescript/packages/server/src/logging.ts:163-163]() |
| `initialize` | Client Name/Version | N/A [libraries/typescript/packages/server/src/logging.ts:155-155]() |

Sources: [libraries/typescript/packages/server/src/logging.ts:154-175]()

## Telemetry and Usage Tracking

Both SDKs include anonymized telemetry to help improve the framework.

### TypeScript Telemetry
The TypeScript SDK tracks client usage patterns (protocol version, capabilities, connection mode) during initialization.
- **Client Usage Mapping**: The `clientUsage` function extracts metadata from `initialize` or modern `_meta` envelopes. [libraries/typescript/packages/server/src/server.ts:203-215]()
- **Disabling Usage**: Usage recording can be disabled if `isUsageDisabled()` returns true. [libraries/typescript/packages/server/src/usage.ts:1-1]()

### Python Telemetry
The Python SDK uses a `TelemetryMiddleware` by default to track server runs and interactions.
- **Implementation**: The `Telemetry` class and `track_server_run_from_server` utility handle event submission. [libraries/python/mcp_use/server/server.py:165-165](), [libraries/python/mcp_use/telemetry/telemetry.py:61-61]()

## Troubleshooting Techniques

### DNS Rebinding Protection
Both SDKs offer DNS-rebinding protection by validating `Host` and `Origin` headers.
- **TypeScript**: Enabled automatically for localhost-class binds. Additional hosts can be added via `allowedHosts`. [libraries/typescript/packages/server/src/config.ts:108-131]()
- **Python**: Can be enabled via `dns_rebinding_protection=True` in the `MCPServer` constructor. [libraries/python/mcp_use/server/server.py:118-120](), [libraries/python/mcp_use/server/server.py:133-134]()

### Port and Host Configuration
- **TypeScript**: Defaults to `127.0.0.1:3000`. [libraries/typescript/packages/server/src/config.ts:109-123]()
- **Python**: Defaults to `0.0.0.0:8000`. [libraries/python/mcp_use/server/server.py:94-95]()

Sources:
- [libraries/typescript/packages/server/src/logging.ts:1-190]()
- [libraries/typescript/packages/server/src/server.ts:145-215]()
- [libraries/typescript/packages/server/src/config.ts:108-178]()
- [libraries/python/mcp_use/server/server.py:75-181]()
- [libraries/python/mcp_use/logging.py:10-10]()
- [libraries/python/mcp_use/server/logging/config.py:1-20]()
- [libraries/python/mcp_use/telemetry/telemetry.py:61-61]()
- [libraries/typescript/packages/server/src/usage.ts:1-1]()

---

# Page: OpenAPI Integration

# OpenAPI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)
- [skills/openapi-to-mcp/SKILL.md](skills/openapi-to-mcp/SKILL.md)
- [skills/openapi-to-mcp/references/code-templates.md](skills/openapi-to-mcp/references/code-templates.md)

</details>



The `mcp-use` framework provides robust support for integrating OpenAPI/Swagger specifications. This allows developers to automatically generate MCP tools from existing REST API documentation, enabling AI agents to interact with web services with minimal manual coding. The integration is available through programmatic patterns in the TypeScript SDK and a structured "skill" for AI coding agents.

## Programmatic Integration

In the TypeScript SDK, the framework enables the creation of MCP servers that wrap existing REST APIs. The OpenAPI document serves as the source of truth for tool names, descriptions, and parameter shapes [skills/openapi-to-mcp/SKILL.md:12-21](). Each operation in the specification is mapped to a single MCP tool that an LLM can invoke [skills/openapi-to-mcp/SKILL.md:6-8]().

The `MCPServer` class in the TypeScript SDK provides a static factory method `MCPServer.fromOpenAPI()` for this purpose [libraries/typescript/packages/server/src/server.ts:2150-2152](). This method takes an OpenAPI document and options to configure the generated tools.

### Implementation and Data Flow

The process of transforming an OpenAPI specification into functional MCP tools follows a structured pipeline:

1.  **Spec Dereferencing**: The OpenAPI document (YAML or JSON) is dereferenced to inline all `$ref` pointers. This ensures that downstream code does not have to resolve external references [skills/openapi-to-mcp/SKILL.md:36-40](). This is handled by `scripts/load-spec.ts` using `@apidevtools/swagger-parser` [skills/openapi-to-mcp/references/code-templates.md:63-80]().
2.  **Operation Normalization**: Operations are extracted and normalized into an `OperationMeta` structure. This includes converting operation IDs or paths into snake_case `toolName` identifiers and combining summaries, descriptions, and tags into a single tool description [skills/openapi-to-mcp/references/code-templates.md:82-170]().
3.  **Schema Conversion**: OpenAPI JSON schemas are recursively converted into Zod schemas [skills/openapi-to-mcp/references/code-templates.md:172-180](). This process handles combinators like `oneOf`, `anyOf`, and `allOf`, and maps OpenAPI types (string, integer, number, boolean, object, array) to their Zod equivalents [skills/openapi-to-mcp/references/code-templates.md:181-224]().
4.  **Tool Registration**: The `MCPServer` instance registers these tools, using the generated Zod schemas for input validation [skills/openapi-to-mcp/references/code-templates.md:330-350](). The `registerOpenAPITools` function is responsible for this registration [libraries/typescript/packages/server/src/openapi/index.ts:10-10](), which is called by `MCPServer.fromOpenAPI()` [libraries/typescript/packages/server/src/server.ts:2150-2152]().

**Sources:** [libraries/typescript/packages/server/src/server.ts:2150-2152](), [libraries/typescript/packages/server/src/openapi/index.ts:10-10](), [skills/openapi-to-mcp/SKILL.md:6-52](), [skills/openapi-to-mcp/references/code-templates.md:63-224](), [skills/openapi-to-mcp/references/code-templates.md:330-350]()

### `MCPServer.fromOpenAPI()`

The `MCPServer.fromOpenAPI()` static method provides a convenient way to instantiate an `MCPServer` directly from an OpenAPI document.

```typescript
import { MCPServer } from "@mcp-use/server";
import type { OpenAPIAuth, OpenAPIExcludeRule } from "@mcp-use/server";

interface FromOpenAPIOptions extends ServerConfig {
  /** The OpenAPI document as a parsed JavaScript object. */
  document: OpenAPIDocument;
  /**
   * Base URL for the API endpoints. When omitted, the first `servers` entry
   * from the OpenAPI document is used.
   */
  baseUrl?: string;
  /**
   * Authentication configuration for the API.
   *
   * When omitted, the server attempts to infer the authentication scheme from
   * the OpenAPI document's `securitySchemes` and `security` fields.
   */
  auth?: OpenAPIAuth;
  /**
   * Rules to exclude specific operations from being generated as MCP tools.
   *
   * Each rule can be a string matching an operation ID, a regular expression,
   * or a function that returns `true` for operations to be excluded.
   */
  exclude?: OpenAPIExcludeRule[];
}

const server = MCPServer.fromOpenAPI({
  document: myOpenApiSpec,
  baseUrl: "https://api.example.com/v1",
  auth: {
    type: "apiKey",
    in: "header",
    name: "X-API-Key",
    envVar: "MY_API_KEY",
  },
  exclude: ["getHealth", /.*Admin.*/],
});
```
**Sources:** [libraries/typescript/packages/server/src/server.ts:2150-2152](), [libraries/typescript/packages/server/src/openapi/types.ts:10-32](), [libraries/typescript/packages/server/src/openapi/types.ts:34-40]()

### Technical Architecture Diagram

The following diagram bridges the gap between the static OpenAPI definition and the live code entities within the `mcp-use` framework.

**OpenAPI to MCP Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (OpenAPI Spec)"
        Spec["openapi.yaml / .json"]
        OpID["operationId / path"]
        Summary["summary / description"]
        Schema["JSON Schema Definition"]
    end

    subgraph "Code Entity Space (mcp-use SDK)"
        MCPServer["MCPServer (libraries/typescript/packages/server/src/server.ts)"]
        FromOpenAPI["MCPServer.fromOpenAPI()"]
        RegisterOpenAPITools["registerOpenAPITools (libraries/typescript/packages/server/src/openapi/index.ts)"]
        OpMeta["OperationMeta (skills/openapi-to-mcp/references/code-templates.md)"]
        ToolRef["server.tool()"]
        ZodSchema["src/schema.ts (schemaToZod)"]
        AuthHandler["src/auth.ts (getAuthHeader)"]
    end

    Spec -->|dereferenced by| LoadSpec["scripts/load-spec.ts"]
    LoadSpec -->|parsed into| FromOpenAPI
    FromOpenAPI -->|calls| RegisterOpenAPITools
    RegisterOpenAPITools -->|processes| OpMeta
    OpID -->|normalized to| ToolName["toolName"]
    Summary -->|becomes| ToolDesc["description"]
    Schema -->|converted by| ZodSchema
    ToolName --> ToolRef
    ToolDesc --> ToolRef
    ZodSchema --> ToolRef
    AuthHandler -->|injected into| ToolRef
    ToolRef --> MCPServer
```
**Sources:** [libraries/typescript/packages/server/src/server.ts:2150-2152](), [libraries/typescript/packages/server/src/openapi/index.ts:10-10](), [skills/openapi-to-mcp/references/code-templates.md:82-102](), [skills/openapi-to-mcp/references/code-templates.md:172-180](), [skills/openapi-to-mcp/references/code-templates.md:270-275](), [skills/openapi-to-mcp/references/code-templates.md:330-350]()

## The openapi-to-mcp Skill

The `openapi-to-mcp` skill is a specialized instruction set for AI coding agents (like Cursor or Claude Code) to automate the creation of MCP servers from REST APIs [skills/openapi-to-mcp/SKILL.md:1-4]().

### Mapping Rules
The skill enforces strict mapping rules to ensure determinism and high-quality LLM interactions:

*   **Naming**: Prefers `operationId` (normalized to snake_case via `toSnakeCase`). Fallback is a combination of method and path [skills/openapi-to-mcp/references/code-templates.md:109-120]().
*   **Descriptions**: Combines `summary`, `description`, and `tags`. If missing, falls back to the HTTP method and path to ensure the LLM has context [skills/openapi-to-mcp/references/code-templates.md:141-148]().
*   **Parameters**: Path, query, and body parameters are mapped to a Zod schema. Path parameters (e.g., `{id}`) are dynamically injected into the URL at runtime using the `path.replace` pattern [skills/openapi-to-mcp/references/code-templates.md:315-320]().

### Authentication Management
Security is handled through environment variables to avoid leaking secrets in code or conversation [skills/openapi-to-mcp/SKILL.md:18-20](). The `src/auth.ts` template provides a `getAuthHeader()` function that reads from `process.env` [skills/openapi-to-mcp/references/code-templates.md:270-275]().

| Auth Type | Implementation Detail | Env Var Example |
| :--- | :--- | :--- |
| **API Key** | Header-based key injection [skills/openapi-to-mcp/references/code-templates.md:278-285]() | `API_KEY` |
| **Bearer** | `Authorization: Bearer <token>` [skills/openapi-to-mcp/references/code-templates.md:287-293]() | `BEARER_TOKEN` |
| **Basic** | Base64 encoded `user:pass` [skills/openapi-to-mcp/references/code-templates.md:295-303]() | `BASIC_USER`, `BASIC_PASS` |

**Sources:** [skills/openapi-to-mcp/SKILL.md:30-30](), [skills/openapi-to-mcp/references/code-templates.md:270-303]()

## Deployment and Lifecycle

Deployment of OpenAPI-based servers is streamlined via the `mcp-use` CLI. The skill guides the user to scaffold a project using `create-mcp-use-app` with the `blank` template [skills/openapi-to-mcp/SKILL.md:63-64]().

**Deployment Data Flow**
```mermaid
graph TD
    subgraph "Development Environment"
        DerefJson["openapi.dereferenced.json"]
        SrcOps["src/operations.ts"]
        EnvFile[".env"]
    end

    subgraph "Execution Runtime"
        MCPServerInstance["MCPServer (index.ts)"]
        ApiClient["src/client.ts (fetch)"]
        TargetAPI["Upstream REST API"]
    end

    subgraph "Deployment"
        DeployCmd["npm run deploy"]
        CloudHost["Manufact / mcp-use cloud"]
    end

    DerefJson -->|imported by| SrcOps
    SrcOps -->|configures| MCPServerInstance
    EnvFile -->|provides auth to| ApiClient
    MCPServerInstance -->|uses| ApiClient
    ApiClient -->|calls| TargetAPI
    MCPServerInstance -->|packaged by| DeployCmd
    DeployCmd -->|pushed to| CloudHost
```
**Sources:** [skills/openapi-to-mcp/SKILL.md:8-10](), [skills/openapi-to-mcp/references/code-templates.md:104-105](), [skills/openapi-to-mcp/references/code-templates.md:306-328](), [skills/openapi-to-mcp/references/code-templates.md:330-350]()

### Resource and Widget Integration
While OpenAPI wrappers are typically "tools-only", the framework allows adding React-based widgets for richer UI responses [skills/openapi-to-mcp/SKILL.md:32](). If widgets are requested, the `mcp-apps` template is used instead of `blank`, providing the `resources/` directory and widget infrastructure [skills/openapi-to-mcp/SKILL.md:67-72]().

**Sources:** [skills/openapi-to-mcp/SKILL.md:32-72]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/typescript-release.yml](.github/workflows/typescript-release.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [libraries/typescript/.changeset/README.md](libraries/typescript/.changeset/README.md)
- [libraries/typescript/package.json](libraries/typescript/package.json)
- [libraries/typescript/scripts/release-artifact.mjs](libraries/typescript/scripts/release-artifact.mjs)
- [libraries/typescript/scripts/release-channel.mjs](libraries/typescript/scripts/release-channel.mjs)
- [libraries/typescript/scripts/release-channel.test.mjs](libraries/typescript/scripts/release-channel.test.mjs)

</details>





This guide is for contributors and maintainers working on the mcp-use codebase itself. It covers repository structure, development workflows, testing practices, CI/CD automation, and release management. For information about using mcp-use in your applications, see the Python SDK ([Python SDK](#3)) and TypeScript SDK ([TypeScript SDK](#4)) sections. For specific tools like the Inspector or CLI, see Development Tools ([Development Tools](#5)).

## Purpose and Scope

This document provides an overview of the development infrastructure for the mcp-use monorepo. It explains:

- Repository organization and workspace configuration.
- Local development setup and tooling for both Python and TypeScript.
- Build, test, and lint workflows.
- Automated release processes for TypeScript packages via changesets.
- Contribution guidelines and code standards.

Detailed information for each topic is covered in the following subsections:
- [Monorepo Structure](#9.1) — Explain the repository organization, workspace setup, and package interdependencies.
- [Contributing](#9.2) — Guidelines for contributing to mcp-use, including code style, testing, and changesets.
- [Testing Strategy](#9.3) — Document the comprehensive testing approach: unit tests, integration tests, transport tests, primitive tests.
- [CI/CD Pipeline](#9.4) — Explain the GitHub Actions workflows for continuous integration, path-based test execution, and fork PR handling.
- [Release Process](#9.5) — Document the TypeScript release workflow: changesets, canary releases, stable releases, and version transitions.
- [Documentation Site](#9.6) — Explain the docs/ Mintlify site structure, versioned v2 docs, auto-generated Python API reference (generate_docs.py), and link checking.

---

## Monorepo Architecture

The mcp-use repository is organized as a dual-language monorepo with independent Python and TypeScript workspaces.

### Repository Structure

```mermaid
graph TB
    Root["mcp-use (root)"]
    
    subgraph "libraries/python/"
        PyPkg["Python Package<br/>pyproject.toml"]
        PySrc["mcp_use/"]
        PyTests["tests/"]
    end
    
    subgraph "libraries/typescript/"
        TSRoot["TypeScript Monorepo<br/>pnpm-workspace.yaml"]
        TSPkgJson["package.json<br/>workspaces: ['packages/*']"]
        
        subgraph "packages/"
            MCPUse["mcp-use<br/>Core Framework"]
            Client["@mcp-use/client<br/>MCP Client"]
            Agent["@mcp-use/agent<br/>MCP Agent"]
            Inspector["@mcp-use/inspector<br/>Debug UI"]
            CreateApp["create-mcp-use-app<br/>Scaffolding"]
        end
    end
    
    subgraph ".github/workflows/"
        TSRelease["typescript-release.yml"]
        CI["ci.yml"]
    end
    
    Root --> PyPkg
    Root --> TSRoot
    Root --> TSRelease
    Root --> CI
    
    TSRoot --> TSPkgJson
    TSPkgJson --> MCPUse
    TSPkgJson --> Client
    TSPkgJson --> Agent
    TSPkgJson --> Inspector
    TSPkgJson --> CreateApp
```

**Sources:** [CONTRIBUTING.md:34-45](), [libraries/typescript/package.json:16-18]()

### TypeScript Workspace Configuration

The TypeScript side uses `pnpm` workspaces for managing multiple packages. For details, see [Monorepo Structure](#9.1).

| Configuration | Details |
|---------------|---------|
| **Package Manager** | `pnpm@11.13.1` ([libraries/typescript/package.json:77]()) |
| **Node Version** | `22+` (24 recommended in CI) ([.github/workflows/typescript-release.yml:45]()) |
| **Scripts** | `build`, `test`, `lint`, `changeset`, `release` ([libraries/typescript/package.json:19-42]()) |
| **Release Tool** | `@changesets/cli` ([libraries/typescript/package.json:53]()) |

**Sources:** [libraries/typescript/package.json:1-81](), [.github/workflows/typescript-release.yml:30-55]()

---

## Development Workflow

### Local Development Commands

The following diagram bridges natural language development tasks to the specific code entities and tools used in the monorepo:

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        TaskSetupPy["'Python Setup'"]
        TaskSetupTS["'TypeScript Setup'"]
        TaskLintPy["'Python Lint & Format'"]
        TaskLintTS["'TypeScript Lint & Format'"]
        TaskTestPy["'Run Python Tests'"]
        TaskTestTS["'Run TypeScript Tests'"]
        TaskBuildTS["'Build TypeScript Packages'"]
        TaskChangesetTS["'Create Changeset'"]
    end

    subgraph "Code Entities & Tools"
        PyUV["uv venv"]
        PyInstall["uv pip install -e \".[dev]\""]
        PyRuff["ruff check ."]
        PyPytest["pytest tests/unit"]
        TSInstall["pnpm install"]
        TSLint["pnpm lint"]
        TSFormat["pnpm format"]
        TSTest["pnpm run -r test"]
        TSBuild["pnpm build"]
        TSChangeset["pnpm changeset"]
    end

    TaskSetupPy --> PyUV
    TaskSetupPy --> PyInstall
    TaskSetupTS --> TSInstall
    TaskLintPy --> PyRuff
    TaskLintTS --> TSLint
    TaskLintTS --> TSFormat
    TaskTestPy --> PyPytest
    TaskTestTS --> TSTest
    TaskBuildTS --> TSBuild
    TaskChangesetTS --> TSChangeset
```

**Sources:** [CONTRIBUTING.md:58-90](), [CONTRIBUTING.md:212-254](), [libraries/typescript/package.json:19-42]()

### Common Development Tasks

| Task | TypeScript Command (in `libraries/typescript`) | Python Command (in `libraries/python`) |
|------|-------------------|----------------|
| **Setup** | `pnpm install` | `uv venv` && `uv pip install -e ".[dev]"` |
| **Build** | `pnpm build` | N/A (Source-based) |
| **Run tests** | `pnpm test` | `pytest tests/unit` |
| **Lint** | `pnpm lint` | `ruff check .` |
| **Format** | `pnpm format` | `ruff format .` |
| **Versioning** | `pnpm changeset` | Manual version bump in `pyproject.toml` |

For details, see [Contributing](#9.2).

**Sources:** [CONTRIBUTING.md:51-176](), [libraries/typescript/package.json:19-42]()

---

## Release Management Overview

The TypeScript packages use an automated release strategy based on Changesets and GitHub Actions. For details, see [Release Process](#9.5).

### Release Workflow

1.  **Changeset Creation**: Developers run `pnpm changeset` to describe changes and specify semver impact ([libraries/typescript/package.json:37]()).
2.  **Canary Releases**: Pushes to the `canary` branch trigger the `TypeScript Release` workflow, entering prerelease mode via `pnpm changeset pre enter canary` ([.github/workflows/typescript-release.yml:69-75]()).
3.  **Stable Releases**: Pushes to `main` trigger the production release, which publishes to npm and creates GitHub releases ([.github/workflows/typescript-release.yml:1-7]()).

### Versioning Patterns

- **Canary**: Uses `pnpm release-channel snapshot --channel canary` to plan the prerelease version ([.github/workflows/typescript-release.yml:131-134]()).
- **Stable**: Standard semver transition via `changeset publish` ([libraries/typescript/package.json:42]()).
- **Trusted Publishing**: Uses npm OIDC for publishing without secret tokens ([.github/workflows/typescript-release.yml:50-52](), [.github/workflows/typescript-release.yml:136-145]()).

**Sources:** [.github/workflows/typescript-release.yml:1-192](), [libraries/typescript/package.json:37-43](), [libraries/typescript/scripts/release-channel.mjs:193-218]()

---

## Testing Infrastructure

Tests are mandatory for all new functionality. The monorepo uses path-based filtering in CI to optimize execution. For details, see [Testing Strategy](#9.3).

### Test Categories

| Type | Python (`pytest`) | TypeScript (`pnpm test`) |
|------|-------------------|----------------------|
| **Unit** | `tests/unit/` ([CONTRIBUTING.md:133]()) | Root script `pnpm run -r test` ([libraries/typescript/package.json:25]()) |
| **Integration** | `tests/integration/` ([CONTRIBUTING.md:134]()) | Package-specific integration suites (e.g., `packages/server/tests/usage.test.ts`) |
| **Transport** | `tests/integration/client/transports/` ([CONTRIBUTING.md:135]()) | `typescript/tunnel` integration tests ([.github/workflows/ci.yml:36]()) |
| **Scaffolding** | N/A | `create-app-tests` in CI ([.github/workflows/ci.yml:41-45]()) |

**Sources:** [CONTRIBUTING.md:114-151](), [.github/workflows/ci.yml:123-200](), [libraries/typescript/package.json:25]()

---

## Contributing Guidelines

### Core Standards

- **Code Quality**: 
    - **Python**: Uses `Ruff` for linting and formatting ([CONTRIBUTING.md:74-90]()).
    - **TypeScript**: Uses `ESLint` and `Prettier` ([CONTRIBUTING.md:238-254]()).
- **Documentation**: Write docstrings using Google-style format for Python ([CONTRIBUTING.md:158-175]()).
- **Changesets**: Required for all TypeScript changes that affect package versions ([libraries/typescript/.changeset/README.md:14]()).

### Pre-commit Enforcement
- **Python**: `pre-commit` hooks run Ruff and type checking ([CONTRIBUTING.md:92-107]()).
- **TypeScript**: `Husky` integration for linting and formatting ([libraries/typescript/package.json:67](), [libraries/typescript/package.json:36]()).

For details, see [Contributing](#9.2).

**Sources:** [CONTRIBUTING.md:5-260](), [libraries/typescript/package.json:51-73](), [libraries/typescript/.changeset/README.md:1-66]()

---

## Child Pages

For deep dives into specific areas of the mcp-use development environment, refer to:

- **[Monorepo Structure](#9.1)**: Deep dive into package interdependencies and `pnpm` workspace setup.
- **[Contributing](#9.2)**: Detailed setup instructions, coding standards, and PR requirements.
- **[Testing Strategy](#9.3)**: Comprehensive guide to writing unit and integration tests for MCP components.
- **[CI/CD Pipeline](#9.4)**: Explanation of GitHub Actions, path-based execution, and OIDC publishing.
- **[Release Process](#9.5)**: Step-by-step guide to the Changeset workflow and version transitions.
- **[Documentation Site](#9.6)**: Details on the documentation generation and deployment process.

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/typescript/.gitignore](libraries/typescript/.gitignore)
- [libraries/typescript/.prettierignore](libraries/typescript/.prettierignore)
- [libraries/typescript/eslint.config.js](libraries/typescript/eslint.config.js)
- [libraries/typescript/knip.json](libraries/typescript/knip.json)
- [libraries/typescript/packages/agent/CHANGELOG.md](libraries/typescript/packages/agent/CHANGELOG.md)
- [libraries/typescript/packages/agent/package.json](libraries/typescript/packages/agent/package.json)
- [libraries/typescript/packages/cli/CHANGELOG.md](libraries/typescript/packages/cli/CHANGELOG.md)
- [libraries/typescript/packages/cli/package.json](libraries/typescript/packages/cli/package.json)
- [libraries/typescript/packages/cli/tests/proxy.test.mjs](libraries/typescript/packages/cli/tests/proxy.test.mjs)
- [libraries/typescript/packages/cli/tsup.config.ts](libraries/typescript/packages/cli/tsup.config.ts)
- [libraries/typescript/packages/client/CHANGELOG.md](libraries/typescript/packages/client/CHANGELOG.md)
- [libraries/typescript/packages/client/package.json](libraries/typescript/packages/client/package.json)
- [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md](libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md)
- [libraries/typescript/packages/create-mcp-use-app/package.json](libraries/typescript/packages/create-mcp-use-app/package.json)
- [libraries/typescript/packages/inspector/CHANGELOG.md](libraries/typescript/packages/inspector/CHANGELOG.md)
- [libraries/typescript/packages/inspector/package.json](libraries/typescript/packages/inspector/package.json)
- [libraries/typescript/packages/server/CHANGELOG.md](libraries/typescript/packages/server/CHANGELOG.md)
- [libraries/typescript/packages/server/package.json](libraries/typescript/packages/server/package.json)
- [libraries/typescript/pnpm-lock.yaml](libraries/typescript/pnpm-lock.yaml)
- [libraries/typescript/pnpm-workspace.yaml](libraries/typescript/pnpm-workspace.yaml)
- [libraries/typescript/scripts/verify-release-install.mjs](libraries/typescript/scripts/verify-release-install.mjs)

</details>



This document describes the physical organization of the **mcp-use** monorepo, including directory layout, workspace configuration, package dependencies, and build system architecture. The repository follows a dual-language architecture, providing first-class SDKs for both Python and TypeScript.

## Repository Layout

The mcp-use repository is organized as a monorepo containing parallel Python and TypeScript implementations that share common documentation and tooling.

### Top-Level Directory Structure

```
mcp-use/
├── libraries/
│   ├── python/              # Python library (mcp-use on PyPI)
│   └── typescript/          # TypeScript workspace (pnpm monorepo)
├── docs/                    # Shared documentation (Docusaurus/Mintlify)
├── skills/                  # AI coding agent skills (structured prompts)
├── .github/
│   └── workflows/           # CI/CD pipelines for both stacks
├── .gitignore               # Unified ignore patterns
├── LICENSE
└── README.md
```

**Repository Root Organization Diagram**

```mermaid
graph TB
    ROOT["mcp-use/"]
    
    ROOT --> LIBS["libraries/"]
    ROOT --> DOCS["docs/"]
    ROOT --> SKILLS["skills/"]
    ROOT --> GITHUB[".github/workflows/"]
    ROOT --> GITIGNORE[".gitignore"]
    
    LIBS --> PY["python/"]
    LIBS --> TS["typescript/"]
    
    PY --> PY_SRC["mcp_use/"]
    PY --> PY_TESTS["tests/"]
    
    TS --> TS_PKG["package.json"]
    TS --> TS_WORKSPACE["pnpm-workspace.yaml"]
    TS --> TS_PACKAGES["packages/"]
    
    TS_PACKAGES --> PKG_CORE["mcp-use/ (Server)"]
    TS_PACKAGES --> PKG_AGENT["@mcp-use/agent"]
    TS_PACKAGES --> PKG_CLIENT["@mcp-use/client"]
    TS_PACKAGES --> PKG_INSP["@mcp-use/inspector"]
    TS_PACKAGES --> PKG_CREATE["create-mcp-use-app/"]
    TS_PACKAGES --> PKG_TUNNEL["@mcp-use/tunnel"]
```

Sources: [libraries/typescript/package.json:16-18](), [CONTRIBUTING.md:34-45](), [.github/workflows/ci.yml:98-103]()

## TypeScript Workspace Configuration

The TypeScript implementation uses **pnpm workspaces** to manage multiple interdependent packages. The root configuration at `libraries/typescript/package.json` manages the orchestration and shared `devDependencies`.

### Package Metadata Table

| Package Name | Location | Role |
|--------------|----------|------|
| `mcp-use` | `libraries/typescript/packages/server/` | Core framework for MCP Servers and UI Widgets |
| `@mcp-use/agent` | `libraries/typescript/packages/agent/` | AI Agent orchestration and LangChain integration |
| `@mcp-use/client` | `libraries/typescript/packages/client/` | Low-level MCP Client for Node.js and Browser |
| `@mcp-use/inspector` | `libraries/typescript/packages/inspector/` | Web-based debugger UI for testing servers |
| `create-mcp-use-app` | `libraries/typescript/packages/create-mcp-use-app/` | Project scaffolding tool |
| `@mcp-use/cli` | `libraries/typescript/packages/cli/` | Prebuilt CLI, development server, and build pipeline |
| `@mcp-use/tunnel` | `libraries/typescript/packages/tunnel/` | WebSocket tunnel client and CLI |

Sources: [libraries/typescript/packages/server/package.json:2-5](), [libraries/typescript/packages/agent/package.json:2-5](), [libraries/typescript/packages/client/package.json:2-5](), [libraries/typescript/packages/inspector/package.json:2-5](), [libraries/typescript/packages/create-mcp-use-app/package.json:2-5](), [libraries/typescript/packages/cli/package.json:2-5]()

### TypeScript Cross-Package Dependencies

Internal dependencies use the `workspace:*` protocol to ensure that packages reference their workspace siblings. The build order is managed by pnpm to satisfy interdependencies. For example, `@mcp-use/agent` depends on `@mcp-use/client` [libraries/typescript/packages/agent/package.json:62](), and `mcp-use` (the server package) depends on `@mcp-use/cli` and `@mcp-use/inspector` [libraries/typescript/packages/server/package.json:124-125]().

```mermaid
graph TD
    subgraph "TypeScript Workspace"
        mcp_use_server["mcp-use (Server)"]
        mcp_use_cli["@mcp-use/cli"]
        agent_pkg["@mcp-use/agent"]
        client_pkg["@mcp-use/client"]
        inspector_pkg["@mcp-use/inspector"]
        create_app_pkg["create-mcp-use-app"]
        tunnel_pkg["@mcp-use/tunnel"]
    end

    agent_pkg -->|depends on| client_pkg
    inspector_pkg -->|depends on| client_pkg
    mcp_use_server -->|depends on| mcp_use_cli
    mcp_use_server -->|depends on| inspector_pkg
    mcp_use_server -->|uses| tunnel_pkg
    mcp_use_cli -->|peer depends on| client_pkg
    mcp_use_cli -->|peer depends on| inspector_pkg
    create_app_pkg -->|scaffolds| mcp_use_server
```

Sources: [libraries/typescript/packages/agent/package.json:62](), [libraries/typescript/packages/inspector/package.json:89](), [libraries/typescript/packages/server/package.json:124-125](), [libraries/typescript/packages/server/package.json:33](), [libraries/typescript/packages/cli/package.json:59-60]()

### Lockfile Management

The `libraries/typescript/pnpm-lock.yaml` file manages all dependencies for the TypeScript workspace. It includes `overrides` to ensure consistent versions of critical packages like `react`, `zod`, and `vite` across all sub-packages [libraries/typescript/pnpm-lock.yaml:7-27](). This helps prevent dependency conflicts and ensures a stable build environment.

The lockfile also specifies `patchedDependencies` for specific packages, such as `@modelcontextprotocol/server@2.0.0`, indicating that custom patches are applied to these dependencies [libraries/typescript/pnpm-lock.yaml:72-73]().

Sources: [libraries/typescript/pnpm-lock.yaml:7-27](), [libraries/typescript/pnpm-lock.yaml:72-73]()

## Python Package Structure

The Python implementation is a unified package that provides both client and server capabilities. It is organized into functional modules for agents, transport connectors, and session management.

### Core Components Mapping

| Code Entity | Purpose |
|-------------|---------|
| `MCPServer` | Building MCP servers with tools, resources, and prompts |
| `MCPClient` | Managing connections to one or more MCP servers |
| `MCPAgent` | LLM-powered agent utilizing MCP tools |
| `ServerManager` | Dynamic multi-server orchestration |

Sources: [docs/home/mcp101.mdx:15-22](), [.github/workflows/ci.yml:19-27]()

## Build and Release Systems

### CI/CD Pipeline

The repository uses GitHub Actions for comprehensive testing. The `CI` workflow utilizes `paths-filter` to detect changes and conditionally run relevant jobs for Python or TypeScript.

**CI Change Detection Flow**

```mermaid
graph TD
    trigger["git push / PR"] --> detect["detect-changes"]
    detect -->|libraries/python/**| py_jobs["Python Lint & Tests"]
    detect -->|libraries/typescript/**| ts_jobs["TypeScript Build & Tests"]
    detect -->|create-mcp-use-app/**| create_jobs["Template Matrix Tests"]

    subgraph "Python Jobs"
        py_jobs --> ruff["Ruff Lint"]
        ruff --> unit_py["Unit Tests (3.11, 3.12)"]
        unit_py --> transport_py["Transport Tests (stdio, sse)"]
    end

    subgraph "TypeScript Jobs"
        ts_jobs --> ts_lint["ESLint"]
        ts_lint --> ts_build["pnpm build"]
        ts_build --> knip["Knip (Unused Deps)"]
        ts_build --> ts_unit["Vitest / Mocha"]
        ts_build --> ts_tunnel["Tunnel Integration Tests"]
    end
```

Sources: [.github/workflows/ci.yml:82-120](), [.github/workflows/ci.yml:122-151](), [.github/workflows/ci.yml:177-183](), [.github/workflows/ci.yml:29-37]()

### Release Workflow (Changesets)

The monorepo uses `@changesets/cli` to manage versions and changelogs for the TypeScript stack. The release process supports both stable and canary channels.

1.  **Changeset Creation**: Developers run `pnpm changeset` to document changes [libraries/typescript/package.json:37]().
2.  **Canary Branch**: Pushes to `canary` trigger a prerelease workflow that enters `canary` mode and publishes snapshot versions using `release-channel.mjs` [/.github/workflows/typescript-release.yml:69-84]().
3.  **Main Branch**: Pushes to `main` trigger stable releases via `changeset publish` [libraries/typescript/package.json:42]().
4.  **Trusted Publishing**: NPM publishing uses OIDC (OpenID Connect) for secure, tokenless deployment [/.github/workflows/typescript-release.yml:50-51]().

Sources: [libraries/typescript/package.json:37-43](), [.github/workflows/typescript-release.yml:1-19](), [libraries/typescript/scripts/release-channel.mjs:116-125]()

## Development Tooling

### Code Quality Tools

The monorepo enforces standards across both languages using a variety of tools managed at the workspace level.

| Language | Tools | Role |
|----------|-------|------|
| **TypeScript** | `eslint`, `prettier` | Linting and code formatting [libraries/typescript/eslint.config.js:1-2](), [libraries/typescript/package.json:84]() |
| **TypeScript** | `knip` | Detecting unused files, dependencies, and exports [libraries/typescript/knip.json:1-2](), [libraries/typescript/pnpm-lock.yaml:131-133]() |
| **TypeScript** | `typedoc` | Generating API documentation from TSDoc [libraries/typescript/pnpm-lock.yaml:149-151]() |
| **Python** | `ruff` | Unified linting and formatting [CONTRIBUTING.md:74-90]() |

Sources: [libraries/typescript/eslint.config.js:1-2](), [libraries/typescript/package.json:84](), [libraries/typescript/knip.json:1-2](), [libraries/typescript/pnpm-lock.yaml:131-133](), [libraries/typescript/pnpm-lock.yaml:149-151](), [CONTRIBUTING.md:74-90](), [.github/workflows/ci.yml:145-151]()

### Build Artifacts and Ignored Files

The unified `.gitignore` and ESLint ignore patterns ensure that build outputs, dependency directories, and sensitive environment files are excluded from version control.

| Category | Ignored Patterns |
|----------|------------------|
| **General** | `node_modules/`, `.venv/`, `__pycache__/` |
| **Build** | `dist/`, `build/`, `.tsup/`, `.turbo/` |
| **Tests** | `test_app/`, `coverage/`, `playwright-report/` |

Sources: [libraries/typescript/.gitignore:1-20](), [libraries/typescript/eslint.config.js:11-27]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [libraries/typescript/.changeset/README.md](libraries/typescript/.changeset/README.md)
- [libraries/typescript/.husky/pre-commit](libraries/typescript/.husky/pre-commit)
- [libraries/typescript/packages/server/AGENTS.md](libraries/typescript/packages/server/AGENTS.md)
- [libraries/typescript/packages/server/CLAUDE.md](libraries/typescript/packages/server/CLAUDE.md)
- [libraries/typescript/packages/server/examples/railway/README.md](libraries/typescript/packages/server/examples/railway/README.md)
- [libraries/typescript/packages/server/examples/railway/src/index.ts](libraries/typescript/packages/server/examples/railway/src/index.ts)
- [libraries/typescript/packages/server/examples/vercel/mcp-server.ts](libraries/typescript/packages/server/examples/vercel/mcp-server.ts)

</details>



This page provides guidelines for contributing code to the mcp-use repository, including code style standards, development workflow, and submission requirements. For information about the repository structure and package organization, see [Monorepo Structure](#9.1). For details on testing approaches, see [Testing Strategy](#9.3). For CI/CD workflow details, see [CI/CD Pipeline](#9.4). For release procedures, see [Release Process](#9.5).

---

## Prerequisites

Contributing to mcp-use requires the following tools installed on your development machine:

| Tool | Version | Purpose |
|------|---------|---------|
| **Git** | Latest | Version control |
| **Python** | 3.11+ | Python library development |
| **uv** | Latest | Fast Python package manager |
| **Node.js** | 22+ | TypeScript library development |
| **pnpm** | 10+ | TypeScript package management |

Sources: [CONTRIBUTING.md:53-57](), [CONTRIBUTING.md:181-184]()

---

## Repository Setup

### Initial Setup Workflow

```mermaid
graph TD
    Fork["Fork mcp-use/mcp-use on GitHub"]
    Clone["git clone https://github.com/YOUR_USERNAME/mcp-use.git"]
    
    subgraph "Python Setup"
    Venv["uv venv"]
    InstallPy["uv pip install -e '.[dev,anthropic,openai,search,e2b]'"]
    PreCommitPy["pre-commit install"]
    end
    
    subgraph "TypeScript Setup"
    InstallTS["pnpm install"]
    BuildTS["pnpm build"]
    end
    
    Verify["Run: pytest or pnpm test"]
    
    Fork --> Clone
    Clone --> Venv
    Venv --> InstallPy
    InstallPy --> PreCommitPy
    Clone --> InstallTS
    InstallTS --> BuildTS
    PreCommitPy --> Verify
    BuildTS --> Verify
```

Sources: [CONTRIBUTING.md:58-70](), [CONTRIBUTING.md:210-221]()

### Pre-commit Hook Configuration

The repository uses pre-commit hooks to enforce code quality standards before commits are accepted. 

**Python Hooks** ([libraries/python/.pre-commit-config.yaml]()):
- **Ruff**: Linting and auto-fixing using `ruff check --fix`.
- **Ruff-format**: Code formatting.
- **Type Checking**: Type checking for Python source files using `ty` (excluding tests).
- **General hooks**: `trailing-whitespace`, `end-of-file-fixer`.

**TypeScript Hooks** ([libraries/typescript/.husky/pre-commit]()):
The TypeScript workspace uses **Husky** to run a specialized shell script that performs:
- **Prettier**: Formatting staged files via `pnpm exec prettier --write --ignore-unknown` [libraries/typescript/.husky/pre-commit:51-51]().
- **ESLint**: Linting staged code files via `pnpm exec eslint --fix` [libraries/typescript/.husky/pre-commit:62-62]().
- **Changeset Check**: Verifies that a changeset file exists in `.changeset/*.md` if code changes are detected [libraries/typescript/.husky/pre-commit:87-106]().

Sources: [CONTRIBUTING.md:92-113](), [libraries/typescript/.husky/pre-commit:46-111]()

---

## Code Style Standards

### Python Code Standards

#### Formatting and Linting Tools

The Python codebase uses **Ruff** for linting and formatting.

**Running Python quality checks:**

```bash
cd libraries/python

# Lint and fix
ruff check . --fix

# Format code
ruff format .

# Run all pre-commit hooks manually
pre-commit run --all-files
```

Sources: [CONTRIBUTING.md:74-90](), [CONTRIBUTING.md:97-107]()

#### Python Style Requirements

| Requirement | Standard | Tool |
|------------|----------|------|
| **Line length** | 120 characters max | Ruff |
| **Docstring style** | Google-style | Manual |
| **Type hints** | Required for all public functions | Manual |
| **Async patterns** | async/await for asynchronous code | Manual |

**Example Python function following standards:**

```python
def function_name(param1: str, param2: int) -> bool:
    """Short description of what the function does.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When and why this exception is raised
    """
```

Sources: [CONTRIBUTING.md:153-175]()

### TypeScript Code Standards

#### TypeScript Quality Tools

The TypeScript workspace uses **ESLint** for linting and **Prettier** for formatting.

**Running TypeScript quality checks:**

```bash
cd libraries/typescript

# Format code
pnpm format

# Run linter
pnpm lint
```

Sources: [CONTRIBUTING.md:240-253]()

#### TypeScript Style Requirements

| Requirement | Standard | Tool |
|------------|----------|------|
| **Package Management** | pnpm workspace | pnpm |
| **Inter-package deps** | `workspace:*` protocol | pnpm |
| **Node.js Version** | 22+ | Node.js |
| **TSDoc** | Required for all public exports and type properties | Manual, enforced by linting |

Sources: [CONTRIBUTING.md:181-209](), [libraries/typescript/packages/server/CLAUDE.md:1-3](), [libraries/typescript/packages/server/AGENTS.md:1-3]()

---

## Development Workflow

### Branch Strategy

- **`main`**: Stable code for production releases [libraries/typescript/.changeset/README.md:19-24]().
- **`canary`**: Experimental features and prereleases [libraries/typescript/.changeset/README.md:26-30]().

Sources: [libraries/typescript/.changeset/README.md:19-31]()

### Pull Request Process

We welcome fixes, new features, and documentation improvements.

**Submission Requirements:**
- **Issue First**: For new features, open an issue to discuss the idea before submitting a PR [CONTRIBUTING.md:29-29]().
- **Changesets**: Required for any code changes in the TypeScript workspace [libraries/typescript/.husky/pre-commit:91-103]().
- **Quality**: Ensure all linting, formatting, and tests pass locally before submission.

Sources: [CONTRIBUTING.md:23-32](), [libraries/typescript/.husky/pre-commit:85-106]()

---

## TypeScript Changesets Workflow

### What Are Changesets?

Changesets manage versioning and changelogs in the TypeScript monorepo. Every user-facing change in the TypeScript packages MUST include a changeset file generated via the CLI.

### Creating a Changeset

```mermaid
graph TD
    Start["Make code changes in packages/"]
    Cmd["pnpm changeset"]
    Select["Select package(s) & bump type<br/>(major/minor/patch)"]
    Summary["Enter human-readable summary"]
    File["New .changeset/*.md file created"]
    
    Start --> Cmd
    Cmd --> Select
    Select --> Summary
    Summary --> File
```

Sources: [libraries/typescript/.changeset/README.md:36-47](), [libraries/typescript/.husky/pre-commit:85-106]()

### Automated Release Workflows

Versioning and publishing are handled automatically by GitHub Actions based on changesets:

1.  **Stable Releases (Main Branch)**: CI creates a "Version Packages" PR when changesets are merged to main. Merging that PR publishes to npm [libraries/typescript/.changeset/README.md:19-24]().
2.  **Prereleases (Canary Branch)**: CI automatically publishes as `x.y.z-canary.N` when changesets are pushed to the canary branch [libraries/typescript/.changeset/README.md:26-30]().

Sources: [libraries/typescript/.changeset/README.md:10-31]()

---

## Testing Strategy

### Python Testing

Tests are organized into unit and integration categories. Integration tests further split into transport and primitive validation.

```bash
cd libraries/python

# Run unit tests
pytest tests/unit

# Run specific integration tests
pytest -vv tests/integration/client/transports/test_stdio.py
pytest -vv tests/integration/client/primitives/test_tools.py
```

Sources: [CONTRIBUTING.md:116-151]()

### TypeScript Testing

Use `pnpm --filter` to run tests for specific packages or run all tests from the root workspace.

```bash
cd libraries/typescript

# Run tests in all packages
pnpm run -r test

# Run tests for a specific package
pnpm --filter @mcp-use/inspector test
```

Sources: [CONTRIBUTING.md:225-235]()

---

## Code Entities Mapping

### Python Contribution Entities

| Task | Code Entity / Path |
|------|-------------------|
| **Unit Tests** | `libraries/python/tests/unit/` |
| **Integration Tests** | `libraries/python/tests/integration/` |
| **Hooks** | `libraries/python/.pre-commit-config.yaml` |

Sources: [CONTRIBUTING.md:131-138]()

### TypeScript Contribution Entities

| Task | Code Entity / Path |
|------|-------------------|
| **Core Package** | `libraries/typescript/packages/server/` (npm: `mcp-use`) |
| **Client Package** | `libraries/typescript/packages/client/` |
| **Agent Package** | `libraries/typescript/packages/agent/` |
| **Pre-commit Logic** | `libraries/typescript/.husky/pre-commit` |
| **Changeset Config** | `libraries/typescript/.changeset/` |

Sources: [CONTRIBUTING.md:191-201](), [libraries/typescript/.husky/pre-commit:1-111]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conformance-comment.yml](.github/workflows/conformance-comment.yml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [.github/workflows/everything-typecheck.yml](.github/workflows/everything-typecheck.yml)
- [docs/python/api-reference/mcp_use_agents_middleware_tool_error_middleware.mdx](docs/python/api-reference/mcp_use_agents_middleware_tool_error_middleware.mdx)
- [libraries/python/mcp_use/agents/adapters/langchain_adapter.py](libraries/python/mcp_use/agents/adapters/langchain_adapter.py)
- [libraries/python/mcp_use/agents/middleware/__init__.py](libraries/python/mcp_use/agents/middleware/__init__.py)
- [libraries/python/tests/integration/agent/test_stream_events_memory.py](libraries/python/tests/integration/agent/test_stream_events_memory.py)
- [libraries/python/tests/integration/clients_for_testing/conformance_client.py](libraries/python/tests/integration/clients_for_testing/conformance_client.py)
- [libraries/python/tests/integration/servers_for_testing/conformance_server.py](libraries/python/tests/integration/servers_for_testing/conformance_server.py)
- [libraries/python/tests/integration/test_conformance.py](libraries/python/tests/integration/test_conformance.py)
- [libraries/python/tests/unit/test_agent.py](libraries/python/tests/unit/test_agent.py)
- [libraries/python/tests/unit/test_langchain_adapter.py](libraries/python/tests/unit/test_langchain_adapter.py)
- [libraries/typescript/packages/server/examples/conformance/expected-failures.yml](libraries/typescript/packages/server/examples/conformance/expected-failures.yml)
- [libraries/typescript/packages/server/tsconfig.json](libraries/typescript/packages/server/tsconfig.json)
- [libraries/typescript/packages/server/tsconfig.test.json](libraries/typescript/packages/server/tsconfig.test.json)
- [libraries/typescript/packages/server/vitest.config.ts](libraries/typescript/packages/server/vitest.config.ts)
- [libraries/typescript/scripts/summarize-conformance.mjs](libraries/typescript/scripts/summarize-conformance.mjs)

</details>



This document describes the comprehensive testing approach used in the mcp-use repository, covering both Python and TypeScript SDKs. The testing strategy emphasizes path-based filtering for efficiency, multi-dimensional test matrices for thorough coverage, and strict protocol conformance.

## Overview

The mcp-use repository implements a multi-layered testing strategy that validates both SDKs across multiple dimensions: code quality (linting), unit functionality, transport protocols, MCP primitives, agent behavior, and protocol conformance. Tests are automatically triggered via GitHub Actions with intelligent path filtering to run only relevant test suites when specific parts of the codebase change.

**Sources:** [.github/workflows/ci.yml:5-17](), [.github/workflows/conformance.yml:1-43]()

## Test Architecture

The following diagram illustrates the overall test organization and how different test categories relate to the codebase structure:

```mermaid
graph TB
    subgraph "CI Entry Point"
        CIWorkflow["ci.yml workflow"]
        Detect["detect-changes job"]
    end
    
    subgraph "Path Filters"
        PyFilter["libraries/python/**"]
        TSFilter["libraries/typescript/**"]
        AppFilter["packages/create-mcp-use-app/**"]
    end
    
    subgraph "Python Test Suites"
        PyUnit["python-unit-tests (pytest)"]
        PyTransport["python-transport-tests (stdio/sse/http)"]
        PyPrimitive["python-primitive-tests (7 primitives)"]
        PyAgent["python-agent-tests"]
    end
    
    subgraph "TypeScript Test Suites"
        TSBuild["typescript-build"]
        TSKnip["typescript-knip (unused code)"]
        TSMCPUse["typescript/mcp-use (unit + agent)"]
        TSTunnel["typescript/tunnel (relay tests)"]
    end
    
    subgraph "Conformance Testing"
        ConfRunner["MCP Conformance Runner"]
        PyConf["Python Conformance Client/Server"]
        TSConf["TS Conformance Client/Server"]
    end
    
    CIWorkflow --> Detect
    Detect --> PyFilter
    Detect --> TSFilter
    Detect --> AppFilter
    
    PyFilter --> PyUnit
    PyFilter --> PyTransport
    PyFilter --> PyPrimitive
    PyFilter --> PyAgent
    
    TSFilter --> TSBuild
    TSFilter --> TSKnip
    TSFilter --> TSMCPUse
    TSFilter --> TSTunnel
    
    PyFilter --> PyConf
    TSFilter --> TSConf
    PyConf --> ConfRunner
    TSConf --> ConfRunner
```

**Sources:** [.github/workflows/ci.yml:12-46](), [.github/workflows/conformance.yml:51-96]()

## Protocol Conformance Testing

A critical part of the strategy is the **MCP Conformance Test Suite**. This ensures that both the Python and TypeScript implementations strictly adhere to the Model Context Protocol specification.

### Conformance Workflow
The conformance tests use the official `@modelcontextprotocol/conformance` runner to validate both clients and servers.

- **Server Conformance**: Validates that `MCPServer` correctly handles handshakes, tool listing, and primitive execution. The TypeScript suite includes a dedicated `expected-failures.yml` to track known limitations of stateless legacy HTTP transports [libraries/typescript/packages/server/examples/conformance/expected-failures.yml:1-16]().
- **Client Conformance**: Validates that `MCPClient` correctly implements initialization, elicitation, and SSE retries. The Python conformance client handles complex scenarios like `auth/scope-step-up` (handling 403 insufficient_scope) and `sse-retry` (reconnecting via GET with `Last-Event-ID`) [libraries/python/tests/integration/clients_for_testing/conformance_client.py:22-53]().

### Conformance Test Entities

| Entity | Role | File Path |
|--------|------|-----------|
| `conformance_server.py` | Python server for protocol validation | [libraries/python/tests/integration/servers_for_testing/conformance_server.py:1-5]() |
| `conformance_client.py` | Python client for protocol validation | [libraries/python/tests/integration/clients_for_testing/conformance_client.py:57-71]() |
| `InMemoryTokenStorage` | Mock auth storage for conformance | [libraries/python/tests/integration/clients_for_testing/conformance_client.py:87-105]() |
| `summarize-conformance.mjs` | Script for generating PR result tables | [libraries/typescript/scripts/summarize-conformance.mjs:1-118]() |

**Sources:** [.github/workflows/conformance.yml:143-156](), [libraries/python/tests/integration/clients_for_testing/conformance_client.py:1-55](), [libraries/typescript/packages/server/examples/conformance/expected-failures.yml:1-16]()

## Python Test Suite

The Python test suite is organized into distinct categories targeting specific aspects of the SDK.

### Unit Testing
Unit tests for the Python SDK focus on individual components in isolation. For example, `test_agent.py` contains unit tests for the `MCPAgent` class, verifying its initialization logic, remote delegation, and local execution flow [libraries/python/tests/unit/test_agent.py:16-79](). The `LangChainAdapter`'s conversion of MCP tools to LangChain tools is also unit tested, ensuring correct schema transformation and asynchronous execution handling [libraries/python/tests/unit/test_langchain_adapter.py:1-114]().

### Transport and Primitive Matrices
Python tests run against a matrix of transport protocols and MCP primitives to ensure broad compatibility:
- **Transports**: `stdio`, `sse`, and `streamable_http` [.github/workflows/ci.yml:22]().
- **Primitives**: Matrix covering 7 MCP primitives [.github/workflows/ci.yml:24]().

### Integration Testing
Integration tests verify the interaction between multiple components.
- **Agent Memory**: Tests verify that `MCPAgent` correctly persists conversation history, including tool outputs, when `memory_enabled` is set to `True` [libraries/python/tests/integration/agent/test_stream_events_memory.py:19-114](). It also confirms that history remains empty when `memory_enabled` is `False` [libraries/python/tests/integration/agent/test_stream_events_memory.py:120-143]().
- **Auth Flow**: The `create_headless_oauth_provider` function allows testing OAuth2 flows (DCR, CIMD, and token exchange) without a browser by programmatically following redirects [libraries/python/tests/integration/clients_for_testing/conformance_client.py:107-128]().

**Sources:** [.github/workflows/ci.yml:19-27](), [libraries/python/tests/integration/clients_for_testing/conformance_client.py:131-155](), [libraries/python/tests/integration/agent/test_stream_events_memory.py:19-143](), [libraries/python/tests/unit/test_agent.py:16-79](), [libraries/python/tests/unit/test_langchain_adapter.py:1-114]()

## TypeScript Test Suite

The TypeScript test suite covers core SDK functionality, environment boundaries, and release integrity.

### Unit Testing
TypeScript unit tests are configured using Vitest, targeting files within `tests/**/*.test.ts` and `tests/**/*.test.tsx` [libraries/typescript/packages/server/vitest.config.ts:10](). These tests run in a Node.js environment [libraries/typescript/packages/server/vitest.config.ts:9]() and have a timeout of 60 seconds [libraries/typescript/packages/server/vitest.config.ts:13-14]().

### Type-Level Testing
The `tsconfig.test.json` configuration is used to type-check both source files (`src/**/*`) and test files (`tests/**/*`) together. This is crucial for validating type-level contract tests, which are not inherently checked by Vitest itself [libraries/typescript/packages/server/tsconfig.test.json:1-19](). This type-checking process is part of the `everything-typecheck.yml` GitHub Actions workflow [.github/workflows/everything-typecheck.yml:30-32]().

### Runtime Boundary Testing
A specialized test suite validates that the TypeScript SDK respects runtime boundaries, ensuring it does not accidentally import Node.js built-ins when running in edge environments like `workerd` [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:17-26]().
- **Node.js Conditions**: Verifies only `node:http` and `node:process` are loaded [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:28-45]().
- **Edge Conditions**: Ensures forbidden modules like `@modelcontextprotocol/sdk` or `vite` are not present in the resolution trace [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:75-84]().

### Telemetry and Usage Testing
Tests verify that anonymous identity persistence works correctly across different runtimes (Node.js vs Deno) and respects opt-outs via `MCP_USE_ANONYMIZED_TELEMETRY` [libraries/typescript/packages/server/tests/usage.test.ts:43-75]().

### Entity Association Diagram

```mermaid
graph LR
    subgraph "Code Entity Space"
        Client["MCPClient (packages/client)"]
        Server["MCPServer (packages/server)"]
        Usage["recordUsage (src/usage.js)"]
        ShimNode["shimsNode.mjs"]
    end

    subgraph "Testing Space"
        UsageTest["usage.test.ts"]
        BoundaryTest["runtime-boundary.test.ts"]
        ReleaseScript["release-channel.mjs"]
        VitestConfig["vitest.config.ts"]
        TSConfigTest["tsconfig.test.json"]
    end

    UsageTest -- "Exercises" --> Usage
    BoundaryTest -- "Validates imports in" --> Server
    BoundaryTest -- "Checks for" --> ShimNode
    ReleaseScript -- "Validates versions of" --> Client
    ReleaseScript -- "Validates versions of" --> Server
    VitestConfig -- "Configures" --> "TypeScript Unit Tests"
    TSConfigTest -- "Configures" --> "TypeScript Type-Level Tests"
```

**Sources:** [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:28-45](), [libraries/typescript/packages/server/tests/usage.test.ts:30-41](), [libraries/typescript/scripts/release-channel.mjs:193-215](), [libraries/typescript/packages/server/vitest.config.ts:1-16](), [libraries/typescript/packages/server/tsconfig.test.json:1-19](), [.github/workflows/everything-typecheck.yml:30-32]()

## Release Validation

Before any TypeScript package is published, the `release-channel.mjs` script performs several safety checks:
- **Preflight**: Ensures local versions are not below published `npm` versions [libraries/typescript/scripts/release-channel.test.mjs:63-73]().
- **Peer Range Preparation**: Automatically updates internal peer dependency ranges for canary releases (e.g., `^2.0.4 || ^2.0.5-canary.0`) [libraries/typescript/scripts/release-channel.mjs:116-185]().
- **Major Boundary Check**: Prevents accidental major version bumps without explicit major changesets [libraries/typescript/scripts/release-channel.mjs:207-215]().

**Sources:** [libraries/typescript/package.json:37-44](), [libraries/typescript/scripts/release-channel.mjs:1-52](), [.github/workflows/typescript-release.yml:61-64]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/approve-fork-pr.yml](.github/workflows/approve-fork-pr.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/dependabot-changesets.yml](.github/workflows/dependabot-changesets.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/railway-deploy.yml](.github/workflows/railway-deploy.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/sync-cli.yml](.github/workflows/sync-cli.yml)
- [.github/workflows/typescript-pr-preview.yml](.github/workflows/typescript-pr-preview.yml)
- [docs/home/mcp101.mdx](docs/home/mcp101.mdx)
- [docs/images/mcp-useverticalsolution.png](docs/images/mcp-useverticalsolution.png)
- [docs/images/xlogo.svg](docs/images/xlogo.svg)
- [libraries/python/mcp_use/agents/adapters/anthropic.py](libraries/python/mcp_use/agents/adapters/anthropic.py)
- [libraries/python/mcp_use/agents/adapters/google.py](libraries/python/mcp_use/agents/adapters/google.py)
- [libraries/python/mcp_use/agents/adapters/openai.py](libraries/python/mcp_use/agents/adapters/openai.py)
- [libraries/typescript/packages/client/tests/unit/react/useMcp-auth-flow-error.test.tsx](libraries/typescript/packages/client/tests/unit/react/useMcp-auth-flow-error.test.tsx)
- [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts](libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts)
- [libraries/typescript/packages/server/tests/deno/basic-server.test.ts](libraries/typescript/packages/server/tests/deno/basic-server.test.ts)
- [libraries/typescript/packages/server/tests/usage.test.ts](libraries/typescript/packages/server/tests/usage.test.ts)

</details>



This document describes the GitHub Actions-based continuous integration and deployment pipeline for the mcp-use repository. The CI/CD system handles automated testing, release management, and fork PR validation across both Python and TypeScript implementations.

For information about the release process workflow (changesets, versioning, publishing), see [Release Process](#9.5). For details on the testing strategy and test organization, see [Testing Strategy](#9.3).

## Overview

The mcp-use CI/CD pipeline consists of several GitHub Actions workflows that provide comprehensive automation:

| Workflow | File | Purpose | Triggers |
|----------|------|---------|----------|
| **CI** | `.github/workflows/ci.yml` | Runs tests for Python and TypeScript with path-based filtering | Push to `main`/`canary`, PRs, manual dispatch |
| **MCP Conformance Tests** | `.github/workflows/conformance.yml` | Validates protocol compliance for servers and clients | Push/PR to `main`/`canary`, manual dispatch |
| **Dependabot Changesets** | `.github/workflows/dependabot-changesets.yml` | Auto-generates changesets for Dependabot PRs | PRs from dependabot, manual dispatch |
| **TypeScript Release** | `.github/workflows/typescript-release.yml` | Handles canary and stable package publishing via Changesets | Push to `main`/`canary`, manual dispatch |
| **Claude Code** | `.github/workflows/claude.yml` | Integrates Anthropic's Claude for automated PR reviews and issue assistance | Issue/PR comments tagging `@claude` |
| **TypeScript PR Preview** | `.github/workflows/typescript-pr-preview.yml` | Publishes preview packages to `esm.sh` for PRs and runs Deno tests | PRs affecting `libraries/typescript` |
| **Documentation** | `.github/workflows/docs.yml` | Generates and validates API documentation for both Python and TypeScript | Push/PR to `main`/`canary` affecting `docs` or library code |
| **Approve Fork PR CI** | `.github/workflows/approve-fork-pr.yml` | Allows maintainers to trigger CI on PRs from forks | Manual dispatch |
| **Sync CLI** | `.github/workflows/sync-cli.yml` | Mirrors the TypeScript CLI package to a separate repository | Push to `main`/`canary` affecting `libraries/typescript/packages/cli` |

Sources: [.github/workflows/ci.yml:1-46](), [.github/workflows/dependabot-changesets.yml:1-20](), [.github/workflows/claude.yml:1-12](), [.github/workflows/typescript-pr-preview.yml:1-12](), [.github/workflows/docs.yml:1-15](), [.github/workflows/approve-fork-pr.yml:1-10](), [.github/workflows/sync-cli.yml:1-14]()

## Workflow Architecture

The following diagram illustrates the relationship between GitHub events, the change detection logic, and the specialized test suites.

```mermaid
graph TD
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PushCanary["Push to canary"]
        PR["Pull Request"]
        ManualDispatch["workflow_dispatch"]
        IssueComment["issue_comment"]
        PRReviewComment["pull_request_review_comment"]
        PRReview["pull_request_review"]
        Issues["issues"]
    end
    
    subgraph "CI Workflow (ci.yml)"
        DetectChangesCI["detect-changes Job<br/>Path-based filtering"]
        
        subgraph "Python Jobs"
            PyLint["python-lint"]
            PyUnit["python-unit-tests"]
            PyTransport["python-transport-tests"]
            PyPrimitive["python-primitive-tests"]
            PyIntegration["python-integration-tests"]
            PyAgent["python-agent-tests"]
        end
        
        subgraph "TypeScript Jobs"
            TSLint["typescript-lint"]
            TSBuild["typescript-build"]
            TSKnip["typescript-knip"]
            TSTestMCP["typescript/mcp-use"]
            TSTestInspector["typescript/inspector"]
            TSTestCLI["typescript/cli"]
            TSTestTunnel["typescript/tunnel"]
            TSReleaseChannelTest["typescript-release-channel-test"]
            TSChangeset["typescript-changeset-check"]
        end

        subgraph "create-mcp-use-app Jobs"
            CreateAppBuild["create-mcp-use-app-build"]
            CreateAppTests["create-app-tests"]
        end
    end
    
    subgraph "Automation & Release"
        DepChangeset["dependabot-changesets.yml"]
        TSRelease["typescript-release.yml"]
        TSPRPreview["typescript-pr-preview.yml"]
        Docs["docs.yml"]
        ApproveForkPR["approve-fork-pr.yml"]
        SyncCLI["sync-cli.yml"]
        ClaudeCode["claude.yml"]
    end
    
    PushMain --> DetectChangesCI
    PushCanary --> DetectChangesCI
    PR --> DetectChangesCI
    PR --> DepChangeset
    PR --> TSPRPreview
    PR --> Docs
    PushMain --> TSRelease
    PushMain --> Docs
    PushMain --> SyncCLI
    PushCanary --> SyncCLI
    ManualDispatch --> ApproveForkPR
    IssueComment --> ClaudeCode
    PRReviewComment --> ClaudeCode
    PRReview --> ClaudeCode
    Issues --> ClaudeCode

    DetectChangesCI -->|python=true| PyLint
    DetectChangesCI -->|python=true| PyUnit
    DetectChangesCI -->|python=true| PyTransport
    DetectChangesCI -->|python=true| PyPrimitive
    DetectChangesCI -->|python=true| PyIntegration
    DetectChangesCI -->|python=true| PyAgent

    DetectChangesCI -->|typescript=true| TSLint
    DetectChangesCI -->|typescript=true| TSBuild
    DetectChangesCI -->|knip=true| TSKnip
    DetectChangesCI -->|typescript=true| TSTestMCP
    DetectChangesCI -->|typescript=true| TSTestInspector
    DetectChangesCI -->|typescript=true| TSTestCLI
    DetectChangesCI -->|typescript=true| TSTestTunnel
    DetectChangesCI -->|release-channel=true| TSReleaseChannelTest
    DetectChangesCI -->|run_changeset_check=true| TSChangeset

    DetectChangesCI -->|create-mcp-use-app=true| CreateAppBuild
    DetectChangesCI -->|create-mcp-use-app=true| CreateAppTests

    ApproveForkPR -->|calls| CI
    TSPRPreview -->|publishes preview packages| TSPRPreview_DenoTest[deno-test]
```
Title: "Workflow Execution Logic"

Sources: [.github/workflows/ci.yml:51-80](), [.github/workflows/ci.yml:82-119](), [.github/workflows/dependabot-changesets.yml:1-20](), [.github/workflows/claude.yml:1-12](), [.github/workflows/typescript-pr-preview.yml:1-12](), [.github/workflows/docs.yml:1-15](), [.github/workflows/approve-fork-pr.yml:1-10](), [.github/workflows/sync-cli.yml:1-14]()

## CI Workflow (ci.yml)

The main CI workflow, `ci.yml`, provides comprehensive testing for both Python and TypeScript libraries. It uses intelligent path-based filtering to only run relevant tests, optimizing execution time.

### Path-Based Change Detection

The `detect-changes` job is the entry point for all CI testing. It uses `dorny/paths-filter@v3` to determine which parts of the codebase have changed, then sets output variables that subsequent jobs use to conditionally execute.

The path filter configuration is defined in [.github/workflows/ci.yml:103-119]():

```yaml
filters: |
  python:
    - 'libraries/python/**'
  typescript:
    - 'libraries/typescript/**'
    - '.github/workflows/ci.yml'
  knip:
    - 'libraries/typescript/**'
    - '.github/workflows/ci.yml'
  create-mcp-use-app:
    - 'libraries/typescript/packages/create-mcp-use-app/**'
    - '.github/workflows/ci.yml'
  release-channel:
    - 'libraries/typescript/scripts/release-channel.mjs'
    - 'libraries/typescript/scripts/release-channel.test.mjs'
    - 'libraries/typescript/package.json'
    - '.github/workflows/ci.yml'
    - '.github/workflows/typescript-release.yml'
```

When invoked via `workflow_call`, the outputs can be explicitly set through input parameters [.github/workflows/ci.yml:54-80](). The `Compute outputs` step then determines the final boolean values for each output, considering both direct inputs and path filter results [.github/workflows/ci.yml:120-144]().

Sources: [.github/workflows/ci.yml:82-144]()

### Python Test Jobs

The Python jobs cover linting, unit tests, and various integration tests:
- `python-lint`: Runs `ruff check .` and `ruff format --check .` using a pinned version. This ensures code style and quality. [libraries/python/pyproject.toml:10-11]() [.github/workflows/ci.yml:146-164]()
- `python-unit-tests`: Executes unit tests across Python versions 3.11 and 3.12, testing both `latest` and `minimum` dependency sets. [libraries/python/pyproject.toml:10-11]() [.github/workflows/ci.yml:170-217]()
- `python-transport-tests`: Tests different transport protocols including `stdio`, `sse`, and `streamable_http`. A report is generated and posted as a PR comment. [.github/workflows/ci.yml:220-269]()
- `python-primitive-tests`: Tests the 7 MCP primitives (Tools, Resources, Prompts, etc.). A report is generated and posted as a PR comment. [.github/workflows/ci.yml:272-321]()
- `python-integration-tests`: Other integration tests. [.github/workflows/ci.yml:324-360]()
- `python-agent-tests`: Runs agent tests across 4 test suites, which require API keys. [libraries/python/mcp_use/agents/adapters/google.py:11-15]() [libraries/python/mcp_use/agents/adapters/anthropic.py:11-15]() [libraries/python/mcp_use/agents/adapters/openai.py:11-15]() [.github/workflows/ci.yml:363-410]()

Sources: [.github/workflows/ci.yml:146-410]()

### TypeScript Test Jobs

The TypeScript jobs include linting, building, and testing:
- `typescript-lint`: Runs ESLint checks. [.github/workflows/ci.yml:413-429]()
- `typescript-build`: Builds all TypeScript packages using `pnpm build`. [.github/workflows/ci.yml:432-448]()
- `typescript-knip`: Uses Knip to detect unused code and dependencies, failing CI on findings. [.github/workflows/ci.yml:451-467]()
- `typescript/mcp-use`: Unit tests and agent integration tests for the core `mcp-use` package, requiring API keys. [.github/workflows/ci.yml:470-486]()
- `typescript/inspector`: Unit tests for the `@mcp-use/inspector` package. [.github/workflows/ci.yml:489-499]()
- `typescript/cli`: Unit tests for the `@mcp-use/cli` package. [.github/workflows/ci.yml:502-512]()
- `typescript/tunnel`: Protocol and local relay integration tests for the `@mcp-use/tunnel` package. [.github/workflows/ci.yml:515-529]()
- `typescript-release-channel-test`: Tests the `release-channel` helper script. [.github/workflows/ci.yml:532-550]()
- `typescript-changeset-check`: Validates that changesets are present for PRs affecting TypeScript packages. [.github/workflows/ci.yml:553-569]()

Sources: [.github/workflows/ci.yml:413-569]()

### `create-mcp-use-app` Test Jobs

These jobs specifically target the `create-mcp-use-app` package:
- `create-mcp-use-app-build`: Builds, unit tests, and packs the CLI. [.github/workflows/ci.yml:572-588]()
- `create-app-tests`: A matrix job that tests project creation across different operating systems (Ubuntu, macOS, Windows), package managers (npm, yarn, pnpm), templates (starter, mcp-ui, mcp-apps), and flags. This job is collapsed in the GitHub Actions UI for readability. [.github/workflows/ci.yml:591-639]()

Sources: [.github/workflows/ci.yml:572-639]()

## Dependabot Automation

The `dependabot-changesets.yml` workflow automates the generation of required changesets for dependency updates.
- **Trigger**: It is triggered on `pull_request_target` events for paths related to TypeScript `package.json` files or `pnpm-lock.yaml`, or via `workflow_dispatch` for manual triggering. [.github/workflows/dependabot-changesets.yml:4-20]()
- **Conditional Execution**: The job runs only if the `github.actor` is `dependabot[bot]` or if it's a manual `workflow_dispatch`. [.github/workflows/dependabot-changesets.yml:22-26]()
- **PR Info Retrieval**: For manual triggers, it fetches PR information using `actions/github-script@v7`. [.github/workflows/dependabot-changesets.yml:31-56]()
- **Changeset Generation Logic**: The `Generate changeset` step uses a JavaScript script to:
    - Check if the current branch is a Dependabot branch. [.github/workflows/dependabot-changesets.yml:91-96]()
    - Optionally remove existing changesets if `force` is enabled. [.github/workflows/dependabot-changesets.yml:98-120]()
    - Get changed `package.json` files by diffing against `origin/main`. [.github/workflows/dependabot-changesets.yml:122-133]()
    - Identify affected non-private TypeScript packages based on changed files. [.github/workflows/dependabot-changesets.yml:139-170]()
    - Execute `pnpm changeset add --empty` for each affected package to create a new changeset entry. [.github/workflows/dependabot-changesets.yml:172-189]()
    - Populate the changeset with a default message indicating a dependency update. [.github/workflows/dependabot-changesets.yml:191-209]()
- **Git Push**: Automatically commits the generated changeset back to the Dependabot branch using the `github-actions[bot]` identity. [.github/workflows/dependabot-changesets.yml:211-242]()

Sources: [.github/workflows/dependabot-changesets.yml:1-242]()

## TypeScript PR Preview

The `typescript-pr-preview.yml` workflow facilitates testing TypeScript changes in a Deno environment by publishing preview packages to `esm.sh`.
- **Trigger**: Activated on pull requests targeting `main`, `canary`, or `v2` branches, specifically when changes occur in `libraries/typescript/**` or the workflow file itself. [.github/workflows/typescript-pr-preview.yml:3-12]()
- **Publish Preview Packages**: The `Publish Preview Packages` step uses `pkg-pr-new publish` to publish all TypeScript packages to `esm.sh` under a PR-specific URL (e.g., `https://esm.sh/pr/mcp-use/mcp-use@$PR_NUMBER`). [.github/workflows/typescript-pr-preview.yml:47-51]()
- **Deno Test Setup**:
    - A temporary `deno.json` is created to map `mcp-use` imports to the `esm.sh` preview URL and handle `zod` versioning for compatibility. [libraries/typescript/packages/server/tests/deno/basic-server.test.ts:1-60]() [.github/workflows/typescript-pr-preview.yml:72-96]()
    - The workflow includes a `Wait for esm.sh to pick up the package` step, which polls `esm.sh` to ensure the preview packages are available before proceeding with tests. [.github/workflows/typescript-pr-preview.yml:98-154]()
    - Deno dependencies are pre-cached to prevent timeouts during tests. [.github/workflows/typescript-pr-preview.yml:155-179]()
- **Run Deno Tests**: Executes Deno tests against the preview packages, ensuring compatibility with the Deno runtime. [libraries/typescript/packages/server/tests/deno/basic-server.test.ts:8-60]() [.github/workflows/typescript-pr-preview.yml:181-188]()

Sources: [.github/workflows/typescript-pr-preview.yml:1-188](), [libraries/typescript/packages/server/tests/deno/basic-server.test.ts:1-60]()

## Documentation Builds

The `docs.yml` workflow is responsible for generating and validating the API documentation for both Python and TypeScript.
- **Trigger**: Runs on pushes and pull requests to `main` or `canary` branches if changes are detected in `libraries/python/**`, `libraries/typescript/**`, or the `docs/**` directory. [.github/workflows/docs.yml:4-15]()
- **Python API Generation**:
    - Sets up Python 3.11 and installs `uv`. [.github/workflows/docs.yml:33-40]()
    - Creates a virtual environment and installs Python dependencies, including `google-genai` for agent adapters. [libraries/python/mcp_use/agents/adapters/google.py:11-15]() [.github/workflows/docs.yml:42-46]()
    - Executes `python generate_docs.py` from the `docs` directory to generate Python API reference. [.github/workflows/docs.yml:70-74]()
- **TypeScript API Generation**:
    - Sets up pnpm and Node.js 22. [.github/workflows/docs.yml:51-61]()
    - Installs TypeScript dependencies. [.github/workflows/docs.yml:63-66]()
    - Runs `pnpm docs:api` from `libraries/typescript` to generate TypeScript API reference. [.github/workflows/docs.yml:68-69]()
- **Broken Link Check**: Uses `mint broken-links` to check for broken links within the generated documentation. [.github/workflows/docs.yml:76-79]()
- **Out-of-Date Check**: Compares the generated documentation with the committed version. If differences are found, it fails the CI and outputs the modified files and diff, prompting contributors to update the documentation. [.github/workflows/docs.yml:81-106]()

Sources: [.github/workflows/docs.yml:1-106](), [libraries/python/mcp_use/agents/adapters/google.py:11-15]()

## Fork PR Handling

The `approve-fork-pr.yml` workflow provides a secure mechanism for maintainers to run CI on pull requests originating from forks. GitHub Actions typically restricts secrets and write permissions for PRs from forks to prevent malicious code execution. This workflow addresses that by allowing a maintainer to manually trigger a trusted CI run.
- **Trigger**: Manually dispatched via `workflow_dispatch`, requiring the PR number as an input. [.github/workflows/approve-fork-pr.yml:4-10]()
- **`promote` Job**:
    - Fetches the PR details using `actions/github-script@v7`. [.github/workflows/approve-fork-pr.yml:37-41]()
    - Creates a new branch in the main repository (e.g., `fork/author/pr-branch-name`) with the exact SHA of the fork's PR head. This "promotes" the untrusted code into a trusted context. [.github/workflows/approve-fork-pr.yml:43-59]()
    - Detects changed areas (Python, TypeScript, `create-mcp-use-app`) by listing PR files, similar to `detect-changes` in `ci.yml`. [.github/workflows/approve-fork-pr.yml:61-79]()
    - Comments on the original PR with the newly created branch name and a link to the workflow run. [.github/workflows/approve-fork-pr.yml:81-94]()
- **`run-ci` Job**:
    - Depends on the `promote` job. [.github/workflows/approve-fork-pr.yml:97]()
    - Calls the main `ci.yml` workflow as a reusable workflow, passing the promoted SHA and the detected changed areas as inputs. This allows the full CI suite to run with appropriate permissions. [.github/workflows/approve-fork-pr.yml:102-109]()
    - `secrets: inherit` ensures that the `ci.yml` workflow can access necessary secrets. [.github/workflows/approve-fork-pr.yml:109]()

Sources: [.github/workflows/approve-fork-pr.yml:1-109]()

## Automation Bots

### Claude Code

The `claude.yml` workflow integrates Anthropic's Claude AI for automated code assistance and review.
- **Trigger**: Activated by comments on issues or pull requests that mention `@claude`. This includes issue comments, pull request review comments, pull request reviews, and new issues. [.github/workflows/claude.yml:3-20]()
- **Permissions**: Requires `contents: write`, `pull-requests: write`, `issues: write`, `id-token: write`, and `actions: read` to allow Claude to interact with the repository and read CI results. [.github/workflows/claude.yml:21-27]()
- **Action**: Uses `anthropics/claude-code-action@v1` to run Claude. The `anthropic_api_key` is provided via GitHub Secrets. [.github/workflows/claude.yml:36-39]()
- **Security Note**: The workflow explicitly states not to checkout the PR head directly, as `issue_comment` is privileged. The `claude-code-action` handles checking out PR refs safely and restoring trusted configuration from the base branch. [.github/workflows/claude.yml:28-34]()

Sources: [.github/workflows/claude.yml:1-52]()

### Sync CLI

The `sync-cli.yml` workflow maintains a read-only mirror of the TypeScript CLI package in a separate repository (`mcp-use/mcp-use-cli`). This is useful for users who only need the CLI and prefer a smaller, dedicated repository.
- **Trigger**: Runs on pushes to `main` or `canary` branches when changes occur in `libraries/typescript/packages/cli/**` or the workflow file itself, or via `workflow_dispatch`. [.github/workflows/sync-cli.yml:7-14]()
- **Determine Target Branch**: Identifies the branch name (e.g., `main` or `canary`) to mirror in the target repository. [.github/workflows/sync-cli.yml:26-31]()
- **Clone Mirror Repo**: Clones the `mcp-use/mcp-use-cli` repository using a `MIRROR_TOKEN` for authentication. It fetches and checks out the corresponding branch. [.github/workflows/sync-cli.yml:33-47]()
- **Replace Contents**: Deletes all existing files in the mirror repository (except `.git`) and then copies the contents of `libraries/typescript/packages/cli/` into it. [.github/workflows/sync-cli.yml:49-57]()
- **Inject Mirror Notice**: Modifies the `README.md` in the mirror repository to include a prominent notice indicating that it's a read-only mirror and directs users to the monorepo for contributions. [.github/workflows/sync-cli.yml:59-87]()
- **Commit and Push**: If changes are detected, it commits them with a standardized message and force-pushes to the target branch in the mirror repository. [.github/workflows/sync-cli.yml:89-106]()

Sources: [.github/workflows/sync-cli.yml:1-106]()

## Budget and Boundary Checks

The CI includes specific runtime boundary tests to ensure the TypeScript SDK does not accidentally leak Node.js builtins into edge-compatible environments.

```mermaid
sequenceDiagram
    participant CI as CI Runner
    participant Test as runtime-boundary.test.ts
    participant Loader as module-trace-loader.mjs
    participant SDK as @modelcontextprotocol/server
    
    CI->>Test: Run Vitest
    Test->>NodeProcess: Spawn Node.js process
    NodeProcess->>Loader: Load --experimental-loader module-trace-loader.mjs
    Loader->>SDK: Intercept Import Resolutions for dist/index.js
    SDK-->>Loader: Resolve 'node:http' (via shimsNode.mjs)
    SDK-->>Loader: Resolve 'node:process' (via shimsNode.mjs)
    Loader-->>NodeProcess: Log "MCP_USE_RESOLVE {url: 'node:http', ...}" to stderr
    Loader-->>NodeProcess: Log "MCP_USE_RESOLVE {url: 'node:process', ...}" to stderr
    NodeProcess-->>Test: Return stderr output
    Test->>Test: Parse stderr for resolutions
    Test->>Test: expect(builtinResolutions).toEqual(['node:http', 'node:process'])
    Test->>Test: expect(builtinResolutions.parentURL).toMatch(/shimsNode\.mjs$/)
    Test->>Test: expectForbiddenRuntimeModules (e.g., client, vite)
```
Title: "Runtime Boundary Verification"

The `runtime-boundary.test.ts` uses a custom ESM loader (`module-trace-loader.mjs`) to trace all module resolutions. It verifies that:
- Under `workerd` conditions (simulating Cloudflare Workers), no Node.js built-in modules are loaded, and `shimsWorkerd.mjs` is used. [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:18-26]()
- Under Node.js conditions, only the expected built-ins (`node:http`, `node:process`) are loaded, and their parent URLs correctly point to the SDK's shims (`shimsNode.mjs`). [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:28-45]()
- No forbidden runtime modules (like `@mcp-use/client` or Vite-related modules) are ever loaded in the server's runtime. [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:75-84]()

The `traceImport` function executes Node.js with the experimental loader and captures stderr to parse the module resolution logs. [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:48-62]()

Sources: [libraries/typescript/packages/server/tests/budgets/runtime-boundary.test.ts:1-84]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate-python-release-notes.sh](.github/scripts/generate-python-release-notes.sh)
- [.github/workflows/bump-mcp-use-reusable.yml](.github/workflows/bump-mcp-use-reusable.yml)
- [.github/workflows/python-release.yml](.github/workflows/python-release.yml)
- [.github/workflows/typescript-release.yml](.github/workflows/typescript-release.yml)
- [libraries/typescript/package.json](libraries/typescript/package.json)
- [libraries/typescript/packages/cli/scripts/copy-third-party-licenses.mjs](libraries/typescript/packages/cli/scripts/copy-third-party-licenses.mjs)
- [libraries/typescript/packages/cli/scripts/verify-package.mjs](libraries/typescript/packages/cli/scripts/verify-package.mjs)
- [libraries/typescript/scripts/release-artifact.mjs](libraries/typescript/scripts/release-artifact.mjs)
- [libraries/typescript/scripts/release-channel.mjs](libraries/typescript/scripts/release-channel.mjs)
- [libraries/typescript/scripts/release-channel.test.mjs](libraries/typescript/scripts/release-channel.test.mjs)

</details>



This document describes the automated release management system for the `mcp-use` monorepo. It focuses on the TypeScript packages which utilize a dual-track release strategy with `changesets` and GitHub Actions, and the Python package which follows a semi-automated version-bump detection process.

## Overview

The repository manages releases for two distinct ecosystems:
1.  **TypeScript**: Uses `@changesets/cli` for version management. It supports stable releases on `main` and experimental canary releases on `canary`.
2.  **Python**: Uses a custom GitHub Action that detects version bumps in `pyproject.toml`, manages a persistent draft release for upcoming changes, and publishes to PyPI via Trusted Publishing.

Sources: [.github/workflows/typescript-release.yml:1-11](), [.github/workflows/python-release.yml:1-9](), [libraries/typescript/package.json:1-18]()

## TypeScript Changesets System

A "changeset" is a markdown file stored in `.changeset/` that documents package changes and intended version bumps. The TypeScript monorepo uses `pnpm` workspaces to manage internal dependencies between `@mcp-use/client`, `@mcp-use/tunnel`, and the core `mcp-use` package.

### Creating a Changeset
Developers should run the following command within the TypeScript directory:
```bash
cd libraries/typescript
pnpm changeset
```
This interactive CLI (defined in `package.json`) prompts for:
1.  **Package selection**: Which packages in the workspace are affected.
2.  **Bump type**: `major`, `minor`, or `patch`.
3.  **Summary**: A markdown description for the `CHANGELOG.md`.

Sources: [libraries/typescript/package.json:37-37](), [libraries/typescript/package.json:52-52]()

### TypeScript Release Workflows

The TypeScript release process is governed by `.github/workflows/typescript-release.yml`. It handles both `main` (stable) and `canary` (prerelease) branches using Node 24 and `pnpm` v11.

#### Release Logic Diagram (Code Entities)

```mermaid
graph TD
    subgraph "CI/CD Orchestration"
        Workflow[".github/workflows/typescript-release.yml"]
        VersionJob["Job: Release"]
    end

    subgraph "Scripts & Commands"
        ReleaseChannelScript["scripts/release-channel.mjs"]
        PreEnter["pnpm changeset pre enter canary"]
        CSVersion["pnpm changeset version"]
        CSPublish["pnpm build && changeset publish"]
        CSTag["pnpm changeset tag"]
        VerifyReleaseInstall["pnpm verify:release-install"]
        VerifyExamples["pnpm verify:examples"]
    end

    subgraph "Registry & Artifacts"
        NPM["npmjs.org (OIDC Trusted Publishing)"]
        TagsFile[".release-tags"]
        PlanFile["canary-release-plan.json"]
        GH_Rel["GitHub Releases"]
    end

    Workflow --> VersionJob
    VersionJob -- "Setup pnpm & Node.js" --> VersionJob
    VersionJob -- "Install Dependencies" --> VersionJob
    VersionJob -- "Build Packages" --> VersionJob
    VersionJob -- "Verify packed release installation" --> VerifyReleaseInstall
    VersionJob -- "if ref == canary" --> PreEnter
    VersionJob -- "check pending changesets (Canary)" --> ReleaseChannelScript
    VersionJob -- "if has changesets (Canary)" --> ReleaseChannelScript
    ReleaseChannelScript -- "preflight --channel canary" --> VersionJob
    ReleaseChannelScript -- "prepare --channel canary" --> VersionJob
    ReleaseChannelScript -- "validate --channel canary" --> VersionJob
    VersionJob -- "if has changesets (Canary)" --> CSVersion
    CSVersion --> CSPublish
    CSPublish --> NPM
    VersionJob -- "Create canary release plan" --> PlanFile
    VersionJob -- "Verify canary packages and dist-tags" --> ReleaseChannelScript
    ReleaseChannelScript -- "verify --plan canary-release-plan.json" --> VersionJob
    VersionJob -- "Tag + push tags (Canary)" --> CSTag
    CSTag --> ReleaseChannelScript
    ReleaseChannelScript -- "tags --plan canary-release-plan.json" --> TagsFile
    TagsFile --> GH_Rel
    VersionJob -- "Verify examples" --> VerifyExamples
```

Sources: [.github/workflows/typescript-release.yml:22-60](), [.github/workflows/typescript-release.yml:120-120](), [libraries/typescript/package.json:40-42](), [libraries/typescript/scripts/release-channel.mjs:1-517](), [libraries/typescript/scripts/release-artifact.mjs:1-77]()

### Canary Release Workflow
When pushing to the `canary` branch:
1.  **Prerelease Mode**: The workflow checks for `libraries/typescript/.changeset/pre.json`. If missing, it executes `pnpm changeset pre enter canary` [.github/workflows/typescript-release.yml:69-84]().
2.  **Verification**: The `release-channel.mjs` script runs a `preflight` check to verify the canary baseline [.github/workflows/typescript-release.yml:101-104](). It also validates the release plan to ensure no unintended major bumps and correct prerelease tags [.github/workflows/typescript-release.yml:146-181]().
3.  **Versioning**: If changesets exist, it runs `pnpm changeset version`, commits the changes, and pushes to the branch [.github/workflows/typescript-release.yml:114-124]().
4.  **Publishing**: Packages are published to npm using OIDC trusted publishing (no manual tokens required) [.github/workflows/typescript-release.yml:136-144]().
5.  **Artifact Verification**: After publishing, `release-channel.mjs` verifies the published packages and their `dist-tags` on npm, ensuring the artifacts meet expected criteria (e.g., required files and entry points) [libraries/typescript/scripts/release-channel.mjs:75-89](), [libraries/typescript/scripts/release-artifact.mjs:46-64]().
6.  **Tagging**: The workflow runs `pnpm changeset tag` and pushes generated tags listed in `.release-tags` to GitHub [.github/workflows/typescript-release.yml:154-181]().

Sources: [.github/workflows/typescript-release.yml:65-181](), [libraries/typescript/package.json:40-41](), [libraries/typescript/scripts/release-channel.mjs:116-191](), [libraries/typescript/scripts/release-channel.mjs:146-181](), [libraries/typescript/scripts/release-artifact.mjs:46-64]()

### Stable Release Workflow
Stable releases occur on the `main` branch. When changesets are merged into `main`, the workflow:
1.  **Versions**: Runs `pnpm changeset version` which updates `package.json` files and updates `CHANGELOG.md` [.github/workflows/typescript-release.yml:211-216]().
2.  **Publishes**: Executes `pnpm release` (which runs `pnpm build` then `changeset publish`) to release to the `latest` tag on npm [.github/workflows/typescript-release.yml:225-231]().
3.  **GitHub Releases**: Creates official GitHub releases for each tagged package [.github/workflows/typescript-release.yml:247-265]().
4.  **Artifact Verification**: Similar to canary, stable releases also verify the integrity of the published npm artifacts [libraries/typescript/scripts/release-channel.mjs:75-89]().

Sources: [.github/workflows/typescript-release.yml:204-265](), [libraries/typescript/package.json:42-42](), [libraries/typescript/scripts/release-channel.mjs:75-89]()

## Python Release Process

The Python SDK release process is automated via `.github/workflows/python-release.yml`. It relies on version comparison between the local `pyproject.toml` and the latest published git tag.

### Python Release State Machine

```mermaid
stateDiagram-v2
    state "Detect Release Change" as DetectChange
    state "Update Draft Release" as UpdateDraft
    state "Publish Stable Release" as PublishRelease

    [*] --> DetectChange: Push to main
    DetectChange --> UpdateDraft: current_version == latest_version
    DetectChange --> PublishRelease: current_version != latest_version
    
    subgraph UpdateDraft
        GenerateNotesDraft[".github/scripts/generate-python-release-notes.sh (mode=draft)"]
        UpdateGHRelease["softprops/action-gh-release (tag=python-draft)"]
    end
    
    subgraph PublishRelease
        GetDraftNotes["Fetch from python-draft or generate from git history"]
        CheckReleaseExists["Check if python-v{version} tag exists"]
        CreateGHRelease["softprops/action-gh-release (tag=python-v{version})"]
        BuildPythonPackage["Build sdist and wheel"]
        PublishPyPI["Publish to PyPI (OIDC)"]
    end
    
    UpdateDraft --> [*]
    PublishRelease --> [*]
```

Sources: [.github/workflows/python-release.yml:17-80](), [.github/workflows/python-release.yml:82-119](), [.github/workflows/python-release.yml:120-198]()

### Version Detection
The workflow extracts the version from `libraries/python/pyproject.toml` using a Python one-liner with `tomllib` [.github/workflows/python-release.yml:40-43](). It then finds the latest git tag matching `python-v*` to determine if a new version has been declared [.github/workflows/python-release.yml:45-60]().

### Release Note Generation
Release notes are managed by `.github/scripts/generate-python-release-notes.sh`.
- **Draft Mode**: Triggered when `main` is updated but the version in `pyproject.toml` hasn't changed. It updates a persistent "python-draft" release on GitHub [.github/workflows/python-release.yml:82-119]().
- **Publish Mode**: Triggered when a version bump is detected. It fetches the accumulated notes from the `python-draft` release, cleans them up, and uses them for the official `python-v{version}` release [.github/workflows/python-release.yml:133-170]().

Sources: [.github/workflows/python-release.yml:62-80](), [.github/workflows/python-release.yml:120-198](), [.github/scripts/generate-python-release-notes.sh:1-185]()

## Version Bump Automation for `mcp-use` Consumers

The repository provides a reusable GitHub Actions workflow, `.github/workflows/bump-mcp-use-reusable.yml`, to automate bumping the `mcp-use` dependency in consumer repositories.

This workflow can be called by other repositories to:
1.  **Resolve Latest Version**: Determine the latest stable `mcp-use` version from npm [.github/workflows/bump-mcp-use-reusable.yml:16-21]().
2.  **Detect Package Manager**: Identify if the consumer repository uses `pnpm` or `npm` [.github/workflows/bump-mcp-use-reusable.yml:25-31]().
3.  **Bump, Install, and Build**: Update the `mcp-use` dependency in `package.json` to the latest caret version, install dependencies (using `pnpm` or `npm`), and run the `build` script [.github/workflows/bump-mcp-use-reusable.yml:48-78]().
4.  **Commit and Push**: If changes are detected, it commits the updated `package.json` and lockfile, then pushes to the repository [.github/workflows/bump-mcp-use-reusable.yml:80-93]().

This ensures that downstream projects can easily stay up-to-date with the latest stable `mcp-use` releases.

Sources: [.github/workflows/bump-mcp-use-reusable.yml:1-93]()

## Release Lifecycle Summary

| Language | Trigger | Versioning Tool | Registry | Release Notes |
| :--- | :--- | :--- | :--- | :--- |
| **TypeScript** | Push to `main`/`canary` | Changesets | npm | Changeset-based `CHANGELOG.md` |
| **Python** | Version bump in `pyproject.toml` | Manual bump + CI detection | PyPI | Git history via `generate-python-release-notes.sh` |

Sources: [.github/workflows/typescript-release.yml:3-11](), [.github/workflows/python-release.yml:3-9](), [libraries/typescript/package.json:37-43]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-inspector.yml](.github/workflows/sync-inspector.yml)
- [docs/fonts.css](docs/fonts.css)
- [docs/generate_docs.py](docs/generate_docs.py)
- [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx](docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx](docs/python/api-reference/mcp_use_agents_adapters_base.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_google.mdx](docs/python/api-reference/mcp_use_agents_adapters_google.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx](docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx](docs/python/api-reference/mcp_use_agents_adapters_openai.mdx)
- [docs/python/api-reference/mcp_use_agents_base.mdx](docs/python/api-reference/mcp_use_agents_base.mdx)
- [docs/python/api-reference/mcp_use_agents_display.mdx](docs/python/api-reference/mcp_use_agents_display.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_base.mdx](docs/python/api-reference/mcp_use_agents_managers_base.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx](docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx)
- [docs/v2/typescript/client/environments.mdx](docs/v2/typescript/client/environments.mdx)
- [docs/v2/typescript/client/index.mdx](docs/v2/typescript/client/index.mdx)
- [docs/v2/typescript/client/migration.mdx](docs/v2/typescript/client/migration.mdx)
- [docs/v2/typescript/getting-started/quickstart.mdx](docs/v2/typescript/getting-started/quickstart.mdx)
- [docs/v2/typescript/getting-started/templates.mdx](docs/v2/typescript/getting-started/templates.mdx)
- [docs/v2/typescript/getting-started/welcome.mdx](docs/v2/typescript/getting-started/welcome.mdx)
- [docs/v2/typescript/mcp-apps/content-security-policy.mdx](docs/v2/typescript/mcp-apps/content-security-policy.mdx)
- [docs/v2/typescript/server/deployment/mcp-use.mdx](docs/v2/typescript/server/deployment/mcp-use.mdx)
- [docs/v2/typescript/server/deployment/self-hosted.mdx](docs/v2/typescript/server/deployment/self-hosted.mdx)
- [docs/v2/typescript/server/elicitation.mdx](docs/v2/typescript/server/elicitation.mdx)
- [docs/v2/typescript/server/examples.mdx](docs/v2/typescript/server/examples.mdx)
- [docs/v2/typescript/server/index.mdx](docs/v2/typescript/server/index.mdx)
- [docs/v2/typescript/server/migration.mdx](docs/v2/typescript/server/migration.mdx)
- [libraries/python/mcp_use/agents/adapters/base.py](libraries/python/mcp_use/agents/adapters/base.py)
- [libraries/python/mcp_use/agents/display.py](libraries/python/mcp_use/agents/display.py)
- [lychee.toml](lychee.toml)

</details>



This page details the structure and maintenance of the `mcp-use` documentation site, hosted using Mintlify. It covers the organization of documentation files, the versioning strategy for v2 documentation, the automated generation of Python API reference documentation, and the process for ensuring link integrity.

## Documentation Site Structure

The documentation is organized within the `docs/` directory [docs/v2/typescript/server/migration.mdx:1-1](). Mintlify uses a specific file structure and metadata to render the documentation. Each page is an MDX file (e.g., `.mdx`) and includes frontmatter for `title`, `description`, and `icon` [docs/v2/typescript/server/migration.mdx:1-5]().

The `docs/` directory contains:
- **Versioned Documentation**: The `v2/` subdirectory holds the current version of the TypeScript documentation [docs/v2/typescript/getting-started/quickstart.mdx:1-1](). This allows for clear separation and future-proofing as the project evolves.
- **Python Documentation**: Python-specific documentation, including API references, is located under `python/` [docs/python/api-reference/mcp_use_agents_display.mdx:1-1]().
- **Snippets**: Reusable MDX components are stored in `snippets/` [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:9-9]().
- **Assets**: Images and other static assets are typically found in `public/` [docs/v2/typescript/getting-started/quickstart.mdx:75-77]().
- **Configuration**: The `docs.json` file defines the navigation structure and other Mintlify-specific configurations.

### Mintlify MDX Features

Mintlify supports various MDX components and features to enhance documentation:
- **Callouts**: Used for highlighting important information, warnings, or tips [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:11-13]().
- **Code Groups**: Allow displaying code snippets in multiple languages or package managers within a single block [docs/v2/typescript/getting-started/quickstart.mdx:29-42]().
- **Card Groups**: Used to display related links or next steps in a visually appealing card format [docs/v2/typescript/getting-started/quickstart.mdx:248-252]().
- **Visibility**: A custom component to conditionally display content based on a `for` attribute, e.g., `<Visibility for="agents">` [docs/v2/typescript/getting-started/quickstart.mdx:7-10]().
- **Steps**: Used for creating step-by-step guides [docs/v2/typescript/server/migration.mdx:15-36]().

Sources:
- [docs/v2/typescript/server/migration.mdx:1-5]()
- [docs/v2/typescript/getting-started/quickstart.mdx:1-1]()
- [docs/v2/typescript/getting-started/quickstart.mdx:7-10]()
- [docs/v2/typescript/getting-started/quickstart.mdx:29-42]()
- [docs/v2/typescript/getting-started/quickstart.mdx:75-77]()
- [docs/v2/typescript/getting-started/quickstart.mdx:248-252]()
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:9-13]()
- [docs/python/api-reference/mcp_use_agents_display.mdx:1-1]()

## Versioned Documentation (v2)

The documentation for `mcp-use` is versioned, with the current TypeScript documentation residing in the `v2/` directory [docs/v2/typescript/server/migration.mdx:1-1](). This approach ensures that users can access documentation relevant to specific major versions of the library.

For example, the TypeScript server migration guide is located at `docs/v2/typescript/server/migration.mdx` [docs/v2/typescript/server/migration.mdx:1-1](). This path structure helps in organizing content by language and component within a specific version.

Sources:
- [docs/v2/typescript/server/migration.mdx:1-1]()

## Auto-generated Python API Reference

The Python API reference documentation is automatically generated using the `docs/generate_docs.py` script [docs/generate_docs.py:1-1](). This script scans the Python codebase, extracts documentation from docstrings, and formats it into Mintlify-compatible MDX files.

### Generation Process

The `generate_docs.py` script performs the following key steps:
1.  **Module Discovery**: It traverses the `libraries/python/mcp_use` directory to find all Python modules.
2.  **Docstring Extraction**: For each module, it uses Python's `inspect` module to extract classes, functions, and their respective docstrings.
3.  **Signature Parsing**: It parses function and method signatures to extract parameter names, types, and default values.
4.  **Type Hint Resolution**: Attempts to resolve type hints to provide accurate type information in the generated documentation.
5.  **Deprecation Detection**: The script includes logic to detect `@deprecated` decorators on classes and functions [docs/generate_docs.py:16-59]() and generates warnings for deprecated imports [docs/generate_docs.py:62-137]().
6.  **MDX Formatting**: The extracted information is then formatted into MDX files, including Mintlify-specific components like `<Card>` and `<ParamField>` [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:37-41]().
7.  **`docs.json` Update**: The script also updates the `docs.json` file to include the newly generated API reference pages in the navigation structure.

### Deprecation Handling

The script specifically looks for `@deprecated` decorators. If a class or function is marked as deprecated, it will be noted in the generated documentation. For deprecated imports, the script attempts to extract the suggested new path from the deprecation message (e.g., "Use `mcp_use.new.path`") and includes this information in a warning callout [docs/generate_docs.py:91-105]().

```mermaid
graph TD
    A[Start generate_docs.py] --> B{Scan libraries/python/mcp_use};
    B --> C{For each Python file};
    C --> D[Parse AST for classes, functions, decorators];
    D --> E{Detect @deprecated decorators};
    E -- If deprecated --> F[Extract deprecation message and new path];
    E -- If not deprecated --> G[Extract docstrings, signatures, type hints];
    F --> H[Generate MDX with deprecation warning];
    G --> I[Generate MDX for API entry];
    H --> J[Save MDX to docs/python/api-reference/];
    I --> J;
    J --> K{Update docs.json navigation};
    K --> L[End];
```
**Diagram: Python API Documentation Generation Flow**

Sources:
- [docs/generate_docs.py:1-1]()
- [docs/generate_docs.py:16-59]()
- [docs/generate_docs.py:62-137]()
- [docs/generate_docs.py:91-105]()
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:37-41]()

## Link Checking

To maintain the quality and accuracy of the documentation, link checking is performed using `lychee`. The configuration for `lychee` is defined in `lychee.toml` [lychee.toml:1-1]().

### `lychee.toml` Configuration

The `lychee.toml` file specifies:
-   **Accepted Status Codes**: `lychee` is configured to accept `100..=103`, `200..=299`, `302`, and `307` as valid HTTP status codes [lychee.toml:1-2](). This allows for redirects, which are common for external links.
-   **Exclusions**: Certain URLs or patterns are excluded from checking. These include:
    -   `npmjs.com` links, which often return 403 due to rate limiting [lychee.toml:7-10]().
    -   OpenAI platform docs, which may require authentication [lychee.toml:12-13]().
    -   Auth0 and WorkOS dashboards, which might have redirects or network issues in CI [lychee.toml:15-19]().
    -   Self-references to the `lycheeverse/lychee` GitHub repository [lychee.toml:21-22]().
    -   Langfuse Cloud API endpoints, which can return 403 from bot protection in CI [lychee.toml:25-27]().
    -   Example/template URLs [lychee.toml:30-31]().
    -   GitHub stargazers pages, which return 404 to non-browser clients [lychee.toml:33-35]().
    -   `star-history.com` badge API, which intermittently returns 500s [lychee.toml:37-38]().
-   **Path Exclusions**: Specific file paths are excluded from link checking, such as the `inspector/index.html` due to Vite-resolved paths [lychee.toml:41-45]() and generated changelogs to avoid issues with historical URLs [lychee.toml:48-53]().
-   **Loopback and Link-Local Exclusions**: `exclude_loopback` and `exclude_link_local` are set to `true` to ignore local network links [lychee.toml:55-56]().
-   **Maximum Redirects**: A `max_redirects` value of 5 is set to prevent infinite redirect loops [lychee.toml:58-58]().

```mermaid
graph TD
    A[Documentation Build Process] --> B[Run Lychee Link Checker];
    B --> C{Read lychee.toml Configuration};
    C --> D[Scan all documentation files for links];
    D -- Exclude patterns (npmjs.com, openai.com, etc.) --> E[Filter out excluded URLs];
    D -- Exclude paths (inspector/index.html, CHANGELOG.md) --> F[Filter out excluded files];
    E --> G{Check remaining links};
    F --> G;
    G -- HTTP Status 1xx, 2xx, 302, 307 --> H[Mark as Valid];
    G -- Other HTTP Status / Broken --> I[Report as Broken];
    G -- Follows up to 5 redirects --> G;
    H --> J[Generate Link Check Report];
    I --> J;
    J --> K[End Link Checking];
```
**Diagram: Lychee Link Checking Process**

Sources:
- [lychee.toml:1-1]()
- [lychee.toml:1-2]()
- [lychee.toml:7-10]()
- [lychee.toml:12-13]()
- [lychee.toml:15-19]()
- [lychee.toml:21-22]()
- [lychee.toml:25-27]()
- [lychee.toml:30-31]()
- [lychee.toml:33-35]()
- [lychee.toml:37-38]()
- [lychee.toml:41-45]()
- [lychee.toml:48-53]()
- [lychee.toml:55-56]()
- [lychee.toml:58-58]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-inspector.yml](.github/workflows/sync-inspector.yml)
- [docs/generate_docs.py](docs/generate_docs.py)
- [docs/inspector/changelog.mdx](docs/inspector/changelog.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx](docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx](docs/python/api-reference/mcp_use_agents_adapters_base.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_google.mdx](docs/python/api-reference/mcp_use_agents_adapters_google.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx](docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx](docs/python/api-reference/mcp_use_agents_adapters_openai.mdx)
- [docs/python/api-reference/mcp_use_agents_base.mdx](docs/python/api-reference/mcp_use_agents_base.mdx)
- [docs/python/api-reference/mcp_use_agents_display.mdx](docs/python/api-reference/mcp_use_agents_display.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_base.mdx](docs/python/api-reference/mcp_use_agents_managers_base.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx](docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx)
- [docs/typescript/changelog/changelog.mdx](docs/typescript/changelog/changelog.mdx)
- [libraries/python/mcp_use/agents/adapters/base.py](libraries/python/mcp_use/agents/adapters/base.py)
- [libraries/python/mcp_use/agents/display.py](libraries/python/mcp_use/agents/display.py)

</details>



The mcp-use framework provides dual-language implementations in Python and TypeScript. Both SDKs share conceptual parity with parallel APIs for MCP client and agent functionality, though the framework has expanded to include robust server creation capabilities in both languages.

This section provides entry points to detailed API documentation for both implementations:
- **Python API Reference** (page 10.1): Complete documentation of the Python `mcp-use` package.
- **TypeScript API Reference** (page 10.2): Complete documentation of the TypeScript `mcp-use` monorepo packages.

## Package Overview

### Python SDK

The Python SDK is a comprehensive framework for building MCP agents, clients, and servers [libraries/python/pyproject.toml:4](). It leverages LangChain for agent orchestration and Pydantic for schema validation [libraries/python/pyproject.toml:24-27]().

| Package | Version | Description | Install Command |
|---------|---------|-------------|-----------------|
| `mcp-use` | 1.7.0 | Core framework (Agent, Client, Server) [libraries/python/pyproject.toml:2-3]() | `pip install mcp-use` |
| `mcp-use[anthropic]` | - | Anthropic LLM integration [libraries/python/pyproject.toml:49-51]() | `pip install mcp-use[anthropic]` |
| `mcp-use[openai]` | - | OpenAI LLM integration [libraries/python/pyproject.toml:52-54]() | `pip install mcp-use[openai]` |
| `mcp-use[e2b]` | - | E2B sandbox execution [libraries/python/pyproject.toml:58-60]() | `pip install mcp-use[e2b]` |

Sources: [libraries/python/pyproject.toml:1-60](), [docs/python/changelog/changelog.mdx:9-12]()

### TypeScript SDK

The TypeScript SDK is structured as a framework for building, testing, and shipping MCP servers and ChatGPT plugins [README.md:10-12](). It emphasizes a fully typed experience with native View support [README.md:18-19]().

| Package | Description | Install Command |
|---------|-------------|-----------------|
| `mcp-use` | Core framework for servers and React integration [README.md:29-30]() | `npm install mcp-use` |
| `create-mcp-use-app` | Project scaffolding CLI for generating new projects [README.md:71-72]() | `npx create-mcp-use-app` |
| `@mcp-use/react` | Hooks for building interactive MCP App views [README.md:183]() | `npm install @mcp-use/react` |

Sources: [README.md:1-100](), [docs/docs.json:33-40]()

## Conceptual Architecture Comparison

Both SDKs implement a layered architecture. While the Python SDK historically focused on Client/Agent roles, version 1.5.0 introduced a complete `MCPServer` implementation [docs/python/changelog/1_5_0.mdx:22-26]().

**Diagram: Shared Architecture Across Languages**

```mermaid
graph TB
    subgraph "Python SDK (mcp-use)"
        py_agent["MCPAgent<br/>(mcp_use.agents)"]
        py_client["MCPClient<br/>(mcp_use.client)"]
        py_server["MCPServer<br/>(mcp_use.server)"]
        py_router["MCPRouter<br/>(mcp_use.server.router)"]
    end
    
    subgraph "TypeScript SDK (mcp-use)"
        ts_server["MCPServer<br/>(mcp-use)"]
        ts_react["React Hooks<br/>(mcp-use/react)"]
    end
    
    subgraph "Shared MCP Primitives"
        concept_tools["Tools<br/>(Model-called actions)"]
        concept_resources["Resources<br/>(Read-only data)"]
        concept_prompts["Prompts<br/>(User templates)"]
    end
    
    py_server --> concept_tools
    ts_server --> concept_tools
    py_server --> concept_resources
    ts_server --> concept_resources
    
    py_agent --> py_client
    py_server --> py_router
    ts_server --> ts_react
```

Sources: [docs/python/changelog/1_5_0.mdx:57-61](), [README.md:113-167](), [docs/docs.json:129-141]()

## Core Components Mapping

| Concept | Python Implementation | TypeScript Implementation | Notes |
|---------|----------------------|---------------------------|-------|
| **Server** | `MCPServer` [docs/python/changelog/1_5_0.mdx:22]() | `MCPServer` [README.md:114]() | Hosts tools and resources |
| **Agent** | `MCPAgent` [docs/python/changelog/1_4_1.mdx:55]() | `MCPAgent` [docs/docs.json:176]() | Orchestrates LLM tool use |
| **Client** | `MCPClient` [docs/python/changelog/1_4_1.mdx:32]() | `MCPClient` [docs/docs.json:146]() | Connects to external servers |
| **Router** | `MCPRouter` [docs/python/changelog/1_5_0.mdx:57]() | N/A | Modular server organization |
| **Inspector**| Built-in [docs/python/changelog/1_5_0.mdx:188]() | Built-in [README.md:236]() | Web-based debugging UI |

Sources: [docs/python/changelog/1_5_0.mdx:22-61](), [README.md:97-121](), [docs/python/changelog/1_4_1.mdx:32-63]()

## Language-Specific Features

**Diagram: Code Entity Mapping for SDK Features**

```mermaid
graph LR
    subgraph "Python Entities"
        py_server["MCPServer class<br/>(mcp_use.server.MCPServer)"]
        py_router["MCPRouter class<br/>(mcp_use.server.MCPRouter)"]
        py_ctx["Context class<br/>(mcp_use.server.Context)"]
        py_base_adapter["BaseAdapter class<br/>(mcp_use.agents.adapters.base.BaseAdapter)"]
        py_openai_adapter["OpenAIMCPAdapter class<br/>(mcp_use.agents.adapters.openai.OpenAIMCPAdapter)"]
        py_anthropic_adapter["AnthropicMCPAdapter class<br/>(mcp_use.agents.adapters.anthropic.AnthropicMCPAdapter)"]
        py_google_adapter["GoogleMCPAdapter class<br/>(mcp_use.agents.adapters.google.GoogleMCPAdapter)"]
        py_langchain_adapter["LangChainAdapter class<br/>(mcp_use.agents.adapters.langchain_adapter.LangChainAdapter)"]
        py_log_agent_step["log_agent_step function<br/>(mcp_use.agents.display.log_agent_step)"]
        py_log_agent_stream["log_agent_stream function<br/>(mcp_use.agents.display.log_agent_stream)"]
    end
    
    subgraph "TypeScript Entities"
        ts_server["MCPServer class<br/>(mcp-use)"]
        ts_react["useToolContext hook<br/>(mcp-use/react)"]
        ts_zod["z (Zod Schema)<br/>(zod)"]
        ts_cli_servers_list["mcp-use servers list CLI command"]
        ts_cli_servers_env_set["mcp-use servers env set CLI command"]
        ts_cli_client_remove["mcp-use client remove CLI command"]
        ts_cli_screenshot["mcp-use screenshot CLI command"]
        ts_cli_dev["mcp-use dev CLI command"]
        ts_create_ai_sdk_tools["createAiSdkTools function<br/>(@mcp-use/client)"]
        ts_use_mcp["useMcp hook<br/>(@mcp-use/client)"]
        ts_view_renderer["ViewRenderer component<br/>(@mcp-use/client)"]
        ts_oauth_convex_provider["oauthConvexProvider function<br/>(mcp-use/oauth/convex)"]
        ts_list_all_resources["listAllResources function<br/>(@mcp-use/client)"]
        ts_inspector_connection_settings_form["ConnectionSettingsForm component<br/>(@mcp-use/inspector/client)"]
        ts_inspector_use_connection_form_state["useConnectionFormState hook<br/>(@mcp-use/inspector/client)"]
    end
    
    subgraph "System Features"
        feat_sampling["Sampling/Elicitation"]
        feat_modular["Modular Routing"]
        feat_ui["Interactive UI Views"]
        feat_transports["Multi-Transport (Stdio/SSE/HTTP)"]
        feat_llm_adapters["LLM Framework Adapters"]
        feat_cli_management["CLI Management & Debugging"]
        feat_ai_sdk_integration["AI SDK Integration"]
        feat_oauth_providers["OAuth Providers"]
        feat_inspector_extensibility["Inspector Extensibility"]
        feat_agent_display["Agent Output Display"]
    end
    
    py_ctx --> feat_sampling
    py_router --> feat_modular
    ts_react --> feat_ui
    ts_zod --> feat_ui
    py_server --> feat_transports
    ts_server --> feat_transports

    py_base_adapter --> feat_llm_adapters
    py_openai_adapter --> feat_llm_adapters
    py_anthropic_adapter --> feat_llm_adapters
    py_google_adapter --> feat_llm_adapters
    py_langchain_adapter --> feat_llm_adapters

    ts_cli_servers_list --> feat_cli_management
    ts_cli_servers_env_set --> feat_cli_management
    ts_cli_client_remove --> feat_cli_management
    ts_cli_screenshot --> feat_cli_management
    ts_cli_dev --> feat_cli_management

    ts_create_ai_sdk_tools --> feat_ai_sdk_integration
    ts_use_mcp --> feat_ai_sdk_integration
    ts_view_renderer --> feat_ai_sdk_integration

    ts_oauth_convex_provider --> feat_oauth_providers
    ts_list_all_resources --> feat_oauth_providers

    ts_inspector_connection_settings_form --> feat_inspector_extensibility
    ts_inspector_use_connection_form_state --> feat_inspector_extensibility

    py_log_agent_step --> feat_agent_display
    py_log_agent_stream --> feat_agent_display
```

Sources: [docs/python/changelog/1_5_0.mdx:57-162](), [README.md:80-92](), [libraries/typescript/packages/server/README.md:183-188](), [libraries/python/mcp_use/agents/adapters/base.py:22-29](), [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31](), [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_google.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx:22-29](), [docs/python/api-reference/mcp_use_agents_display.mdx:17-20](), [docs/python/api-reference/mcp_use_agents_display.mdx:38-41](), [docs/typescript/changelog/changelog.mdx:22-24](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:57-58](), [docs/typescript/changelog/changelog.mdx:72-73](), [docs/typescript/changelog/changelog.mdx:88-89](), [docs/inspector/changelog.mdx:81-82]()

### Python-Specific Capabilities
- **Modular Routing**: The `MCPRouter` class allows organizing tools and resources into reusable modules, similar to FastAPI's APIRouter [docs/python/changelog/1_5_0.mdx:57-61]().
- **Advanced Context**: The `Context` object provides methods for `sample()` (requesting LLM assistance from the client) and `elicit()` (getting structured input from the user) [docs/python/changelog/1_5_0.mdx:98-133]().
- **Code Mode**: Integration for direct code execution through MCP servers with isolated environments [docs/python/changelog/1_4_1.mdx:16-24]().
- **Middleware Pipeline**: Supports request/response interception, metrics collection, and transformation [docs/python/changelog/1_3_12.mdx:16-21]().
- **LLM Adapters**: `BaseAdapter` and its implementations like `OpenAIMCPAdapter`, `AnthropicMCPAdapter`, `GoogleMCPAdapter`, and `LangChainAdapter` provide a consistent interface for integrating MCP tools with various LLM frameworks [libraries/python/mcp_use/agents/adapters/base.py:22-29](). These adapters handle schema fixing and dynamic loading of tools, resources, and prompts [libraries/python/mcp_use/agents/adapters/base.py:73-95]().
- **Agent Display Utilities**: Functions like `log_agent_step` and `log_agent_stream` provide rich formatting and logging for agent interactions, including JSON and Markdown rendering [libraries/python/mcp_use/agents/display.py:16-183]().

Sources: [docs/python/changelog/1_5_0.mdx:57-162](), [docs/python/changelog/1_4_1.mdx:16-24](), [docs/python/changelog/1_3_12.mdx:16-21](), [libraries/python/mcp_use/agents/adapters/base.py:22-29](), [libraries/python/mcp_use/agents/adapters/base.py:73-95](), [libraries/python/mcp_use/agents/display.py:16-183]()

### TypeScript-Specific Capabilities
- **Native Views**: Bind React Views directly to tools to ship interactive apps within ChatGPT or Claude [README.md:87-89]().
- **Zod-Flow Typing**: Zod schemas flow from tool definitions to structured results and View props [README.md:83-85]().
- **High Throughput**: v2 measured 27% higher median throughput (10,982 ops/s) compared to v1 [benchmark.md:15]().
- **Edge Deployment**: Documentation and support for deploying to Supabase and other edge functions [docs/docs.json:110-112]().
- **AI SDK Adapter**: The `createAiSdkTools` function allows exposing MCP tools as AI SDK dynamic tools (v5–v7) without adding an AI SDK dependency [docs/typescript/changelog/changelog.mdx:38-39]().
- **Client Stability**: `useMcp` hook stabilizes `clientInfo` and `proxyConfig` dependencies to prevent unnecessary reconnections [docs/typescript/changelog/changelog.mdx:22-24](). `ViewRenderer` ensures proper cleanup on unmount [docs/typescript/changelog/changelog.mdx:25-26]().
- **OAuth Enhancements**: `oauthConvexProvider` verifies Convex OAuth Provider JWTs [docs/typescript/changelog/changelog.mdx:72-73](). Node OAuth rebinds the loopback listener after a failed bind [docs/typescript/changelog/changelog.mdx:57-58]().
- **CLI Improvements**: CLI commands like `servers list`, `servers env set`, `client remove`, and `screenshot` have received validation and error handling improvements [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:75-79]().
- **Inspector Extensibility**: The `@mcp-use/inspector/client` package exports `ConnectionSettingsForm` and `useConnectionFormState` for embedding Inspector connection forms and configuration state into other applications [docs/inspector/changelog.mdx:81-82]().

Sources: [README.md:80-92](), [benchmark.md:15](), [docs/docs.json:110-112](), [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:57-58](), [docs/typescript/changelog/changelog.mdx:72-73](), [docs/typescript/changelog/changelog.mdx:75-79](), [docs/inspector/changelog.mdx:81-82]()

## Navigating the API Documentation

The detailed API documentation is split into language-specific sections:

### [Python API Reference](#10.1)
Covers the `mcp-use` package, including:
- `MCPServer`: Production-ready server class with multiple transport support [docs/python/changelog/1_5_0.mdx:22-55]().
- `MCPAgent`: Agent orchestration with LangChain 1.0 support [docs/python/changelog/1_4_0.mdx:98-102]().
- `MCPClient`: Client for managing multi-server connections and SSL verification [docs/python/changelog/1_4_1.mdx:66-77]().
- **Adapters**: `BaseAdapter` and its concrete implementations for various LLM frameworks [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31]().
- **Display Utilities**: Functions for logging and pretty-printing agent steps and streams [docs/python/api-reference/mcp_use_agents_display.mdx:17-20]().

### [TypeScript API Reference](#10.2)
Covers the `mcp-use` library, including:
- `MCPServer`: Typed server implementation using Zod for validation [README.md:114-167]().
- `React Hooks`: `useToolContext` and `useCallTool` for building interactive Views [README.md:183-213]().
- `Deployment`: Guides for deploying to mcp-use, Google, and Supabase [docs/docs.json:105-112]().
- **Client-side Utilities**: `createAiSdkTools`, `useMcp`, `ViewRenderer`, and `listAllResources` for client-side interactions and integrations [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:74-75]().
- **CLI Commands**: Detailed reference for `mcp-use` CLI commands for server management, environment variables, and debugging [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:75-79]().
- **Inspector Components**: `ConnectionSettingsForm` and `useConnectionFormState` for extending the Inspector's UI [docs/inspector/changelog.mdx:81-82]().

For details on the Python implementation, see [Python API Reference](#10.1).
For details on the TypeScript implementation, see [TypeScript API Reference](#10.2).

Sources: [docs/python/changelog/1_5_0.mdx:22-162](), [README.md:32-41](), [docs/docs.json:33-200](), [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31](), [docs/python/api-reference/mcp_use_agents_display.mdx:17-20](), [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:74-75](), [docs/typescript/changelog/changelog.mdx:75-79](), [docs/inspector/changelog.mdx:81-82]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-inspector.yml](.github/workflows/sync-inspector.yml)
- [docs/generate_docs.py](docs/generate_docs.py)
- [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx](docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx](docs/python/api-reference/mcp_use_agents_adapters_base.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_google.mdx](docs/python/api-reference/mcp_use_agents_adapters_google.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx](docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx](docs/python/api-reference/mcp_use_agents_adapters_openai.mdx)
- [docs/python/api-reference/mcp_use_agents_base.mdx](docs/python/api-reference/mcp_use_agents_base.mdx)
- [docs/python/api-reference/mcp_use_agents_display.mdx](docs/python/api-reference/mcp_use_agents_display.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_base.mdx](docs/python/api-reference/mcp_use_agents_managers_base.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx](docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx)
- [docs/python/api-reference/mcp_use_client_client.mdx](docs/python/api-reference/mcp_use_client_client.mdx)
- [docs/python/api-reference/mcp_use_client_config.mdx](docs/python/api-reference/mcp_use_client_config.mdx)
- [docs/python/api-reference/mcp_use_client_connectors_http.mdx](docs/python/api-reference/mcp_use_client_connectors_http.mdx)
- [docs/python/api-reference/mcp_use_client_task_managers_sse.mdx](docs/python/api-reference/mcp_use_client_task_managers_sse.mdx)
- [docs/python/api-reference/mcp_use_client_task_managers_streamable_http.mdx](docs/python/api-reference/mcp_use_client_task_managers_streamable_http.mdx)
- [docs/python/api-reference/mcp_use_server_logging_config.mdx](docs/python/api-reference/mcp_use_server_logging_config.mdx)
- [docs/python/api-reference/mcp_use_server_runner.mdx](docs/python/api-reference/mcp_use_server_runner.mdx)
- [docs/python/api-reference/mcp_use_server_server.mdx](docs/python/api-reference/mcp_use_server_server.mdx)
- [docs/python/server/logging.mdx](docs/python/server/logging.mdx)
- [libraries/python/mcp_use/agents/adapters/base.py](libraries/python/mcp_use/agents/adapters/base.py)
- [libraries/python/mcp_use/agents/display.py](libraries/python/mcp_use/agents/display.py)
- [libraries/python/mcp_use/client/client.py](libraries/python/mcp_use/client/client.py)
- [libraries/python/mcp_use/client/config.py](libraries/python/mcp_use/client/config.py)
- [libraries/python/mcp_use/client/task_managers/sse.py](libraries/python/mcp_use/client/task_managers/sse.py)
- [libraries/python/mcp_use/client/task_managers/streamable_http.py](libraries/python/mcp_use/client/task_managers/streamable_http.py)
- [libraries/python/mcp_use/server/logging/__init__.py](libraries/python/mcp_use/server/logging/__init__.py)
- [libraries/python/mcp_use/server/logging/config.py](libraries/python/mcp_use/server/logging/config.py)
- [libraries/python/mcp_use/server/runner.py](libraries/python/mcp_use/server/runner.py)
- [libraries/python/mcp_use/server/server.py](libraries/python/mcp_use/server/server.py)
- [libraries/python/mcp_use/server/utils/inspector.py](libraries/python/mcp_use/server/utils/inspector.py)
- [libraries/python/tests/unit/server/test_inspector_utils.py](libraries/python/tests/unit/server/test_inspector_utils.py)
- [libraries/python/tests/unit/server/test_mcp_logs_only.py](libraries/python/tests/unit/server/test_mcp_logs_only.py)
- [libraries/python/tests/unit/server/test_server_config.py](libraries/python/tests/unit/server/test_server_config.py)
- [libraries/python/tests/unit/server/test_subscription_cleanup.py](libraries/python/tests/unit/server/test_subscription_cleanup.py)

</details>



This page provides comprehensive API documentation for the Python implementation of `mcp-use`. It covers all public classes, methods, and interfaces for building AI agents and MCP servers.

---

## Core Architecture Overview

The Python API is organized into layers for agent execution (client-side) and server implementation (server-side).

**System Architecture**
```mermaid
graph TB
    subgraph "Agent_Client_Layer" ["Agent / Client Layer"]
        MCPAgent["MCPAgent<br/>(mcp_use.agents.mcpagent)"]
        MCPClient["MCPClient<br/>(mcp_use.client.client)"]
        MCPSession["MCPSession<br/>(mcp_use.client.session)"]
        BaseConnector["BaseConnector<br/>(mcp_use.client.connectors.base)"]
    end

    subgraph "Server_Layer" ["Server Layer"]
        MCPServer["MCPServer<br/>(mcp_use.server.server)"]
        ServerRunner["ServerRunner<br/>(mcp_use.server.runner)"]
        Context["Context<br/>(mcp_use.server.context)"]
        Middleware["Middleware<br/>(mcp_use.server.middleware.base)"]
    end

    MCPAgent -->|uses| MCPClient
    MCPClient -->|creates| MCPSession
    MCPSession -->|wraps| BaseConnector
```
Sources: [libraries/python/mcp_use/server/server.py:75-76]()

---

## Agent and Client APIs

### MCPAgent
The `MCPAgent` class is the primary interface for executing AI agent tasks, integrating MCP tools with various LLM providers through LangChain's agent framework. It supports both local and remote execution.

**MCPAgent Initialization Flow**
```mermaid
graph TD
    A["MCPAgent.__init__"] --> B{"agent_id?"};
    B -- "Yes" --> C["Initialize RemoteAgent"];
    B -- "No" --> D["Validate LLM"];
    D --> E["Initialize MCPClient"];
    E --> F["Set up ObservabilityManager"];
    F --> G["Initialize System Prompt"];
    G --> H["Create LangChain Agent"];
    H --> I["MCPAgent Ready"];
```
Sources: [libraries/python/mcp_use/agents/display.py:1-183]()

#### `MCPAgent` Class
The constructor handles the setup for both local and remote agent execution. If `agent_id` is provided, a `RemoteAgent` is instantiated for API-based execution. Otherwise, it configures the local LLM, MCP client, connectors, system prompts, and observability.

#### Key Methods

| Method | Description |
| :--- | :--- |
| `run` | Executes a query and returns the final result (blocking). |
| `stream` | Async generator yielding reasoning steps and results. |
| `astream_simplified` | Uses LangChain's `astream()` for internal loop handling. |
| `run_v2` | Simplified execution using `CompiledStateGraph`. |
| `add_to_history` | Appends a `BaseMessage` to the conversation history. |
| `close` | Closes MCP connections and cleans up resources. |

---

### RemoteAgent
The `RemoteAgent` class allows for executing agents via an external API, offloading computation to cloud-based deployments.

**Remote Agent Execution Flow**
```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant RA as "RemoteAgent"
    participant API as "MCP Cloud API (/api/v1/chats)"

    App->>RA: Initialize(agent_id, api_key)
    App->>RA: stream(query)
    RA->>API: POST /get-or-create (chat_id)
    API-->>RA: Chat session established
    RA->>API: POST /{chat_id}/stream
    API-->>RA: HTTP Stream (Events)
    RA->>App: Yields parsed events
```
Sources: []()

#### `RemoteAgent` Class
Initializes with `agent_id`, `api_key`, and `base_url`. It uses `httpx.AsyncClient` with custom timeouts (5-minute read timeout for long-running agent tasks).

#### Structured Output Parsing
The `RemoteAgent` includes logic to parse JSON responses into Pydantic models via `_parse_structured_response`. It handles nested results and provides fallback validation if the initial parse fails.

---

### MCPClient
The `MCPClient` is the central manager for server connections.

#### `MCPClient` Class
```python
class MCPClient:
    def __init__(
        self,
        config: str | dict[str, Any] | None = None,
        allowed_servers: list[str] | None = None,
        sandbox: bool = False,
        sandbox_options: SandboxOptions | None = None,
        sampling_callback: SamplingFnT | None = None,
        elicitation_callback: ElicitationFnT | None = None,
        message_handler: MessageHandlerFnT | None = None,
        logging_callback: LoggingFnT | None = None,
        middleware: list[Middleware] | None = None,
        roots: list[Root] | None = None,
        list_roots_callback: ListRootsFnT | None = None,
        code_mode: bool = False,
        verify: bool | None = True,
    ) -> None:
        # ... (implementation details)
```
Initializes a new MCP client. It can load configuration from a dictionary or a file path. It supports sandboxed execution, various callbacks for sampling, elicitation, message handling, and logging, and can enable code execution mode. Middleware can be provided to intercept and process requests. [libraries/python/mcp_use/client/client.py:35-111]()

#### `MCPClient` Initialization
Supports initialization from:
- A dictionary configuration. [libraries/python/mcp_use/client/client.py:112-151]()
- A JSON configuration file path. [libraries/python/mcp_use/client/client.py:153-167]()
- `from_dict()` and `from_config_file()` class methods. [libraries/python/mcp_use/client/client.py:112-167]()

#### Server Management
| Method | Description |
| :--- | :--- |
| `add_server` | Adds a server definition to the client config. |
| `remove_server` | Removes a server and closes its active session if present. |
| `get_server_names` | Returns a list of configured server identifiers. |
Sources: [libraries/python/mcp_use/client/client.py:200-210](), [libraries/python/mcp_use/client/client.py:212-222](), [libraries/python/mcp_use/client/client.py:224-227]()

---

## Server APIs

### MCPServer
`MCPServer` extends `FastMCP` to provide integrated inspector tools, middleware support, and authentication. [libraries/python/mcp_use/server/server.py:75-76]()

#### `MCPServer` Class
```python
class MCPServer(FastMCP):
    """Main MCP Server class with integrated inspector and development tools."""

    def __init__(
        self,
        name: str | None = None,
        version: str | None = None,
        instructions: str | None = None,
        icons: list[Icon] | None = None,
        auth: BearerAuthProvider | None = None,
        middleware: list[Middleware] | None = None,
        debug: bool = False,
        mcp_path: str = "/mcp",
        docs_path: str = "/docs",
        inspector_path: str = "/",
        openmcp_path: str = "/openmcp.json",
        show_inspector_logs: bool = False,
        pretty_print_jsonrpc: bool = False,
        mcp_logs_only: bool = False,
        host: str = "0.0.0.0",
        port: int = 8000,
        dns_rebinding_protection: bool = False,
    ):
        # ... (implementation details)
```
The `MCPServer` class is the main entry point for creating and running an MCP server. It allows configuration of server metadata (name, version, instructions, icons), authentication, middleware, and various debug and logging options. It also defines the paths for the MCP endpoint, documentation, inspector UI, and OpenMCP metadata. [libraries/python/mcp_use/server/server.py:76-130]()

#### `MCPServer` Initialization
The constructor handles the setup of the server, including DNS rebinding protection, default protocol handlers, debug level, route paths, and middleware. It initializes the underlying `FastMCP` instance and injects middleware into the `ServerSession`. [libraries/python/mcp_use/server/server.py:122-180]()

#### Key Properties and Methods

| Member | Description | Source |
| :--- | :--- | :--- |
| `debug` (property) | Indicates if debug mode is enabled. | [libraries/python/mcp_use/server/server.py:181-184]() |
| `include_router` | Includes tools, resources, and prompts from an `MCPRouter` instance, allowing modular server design. | [libraries/python/mcp_use/server/server.py:200-203]() |
| `notify_resource_updated` | Broadcasts a `notifications/resources/updated` message to subscribed sessions for a given resource URI. | [libraries/python/mcp_use/server/server.py:219-222]()
| `run` | Runs the MCP server using the specified transport protocol (e.g., "streamable-http"). | [libraries/python/mcp_use/server/runner.py:93-106]()

#### Middleware Integration
The server uses a `MiddlewareManager` to process requests. By default, `TelemetryMiddleware` is included. Additional middleware can be added during initialization. [libraries/python/mcp_use/server/server.py:164-170]()

#### Logging Configuration
The `MCPServer` provides flexible logging options:
- `debug`: Enables debug mode, adding `/docs`, `/inspector`, and `/openmcp.json` endpoints. [libraries/python/mcp_use/server/server.py:171-173]()
- `show_inspector_logs`: Controls whether inspector-related logs are displayed. [libraries/python/mcp_use/server/server.py:159]()
- `pretty_print_jsonrpc`: Formats JSON-RPC messages in logs for readability. [libraries/python/mcp_use/server/server.py:160]()
- `mcp_logs_only`: Suppresses HTTP access logs, showing only MCP protocol logs. [libraries/python/mcp_use/server/server.py:161]()

The logging behavior is also influenced by the `DEBUG` environment variable, which can override the `debug` parameter. [libraries/python/mcp_use/server/server.py:145-153]()
Sources: [docs/python/server/logging.mdx:25-81]()

### ServerRunner
The `ServerRunner` class is responsible for running the `MCPServer` with different transport types. [libraries/python/mcp_use/server/runner.py:43-46]()

#### `ServerRunner` Class
```python
class ServerRunner:
    """Handles running the server with different transport types."""

    def __init__(self, server: "MCPServer"):
        self.server = server

    async def serve_starlette_app(
        self,
        starlette_app: Starlette,
        host: str = "127.0.0.1",
        port: int = 8000,
        transport: TransportType | None = None,
        reload: bool = False,
    ) -> None:
        # ... (implementation details)

    async def run_streamable_http_async(self, host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
        # ... (implementation details)

    async def run_sse_async(self, host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
        # ... (implementation details)

    def run(
        self,
        transport: TransportType = "streamable-http",
        host: str = "127.0.0.1",
        port: int = 8000,
        reload: bool = False,
    ) -> None:
        # ... (implementation details)
```
The `ServerRunner` takes an `MCPServer` instance and provides methods to serve it using various transport protocols. It handles port availability checks and configures `uvicorn` for the Starlette application. [libraries/python/mcp_use/server/runner.py:43-121]()

#### Key Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `serve_starlette_app` | Configures and runs a Starlette application using `uvicorn`, handling port finding and logging. | [libraries/python/mcp_use/server/runner.py:49-80]() |
| `run_streamable_http_async` | Runs the server using the "streamable-http" transport. | [libraries/python/mcp_use/server/runner.py:82-85]() |
| `run_sse_async` | Runs the server using the "sse" transport (deprecated, use "streamable-http"). | [libraries/python/mcp_use/server/runner.py:87-90]() |
| `run` | Synchronous entry point to run the MCP server with a specified transport, host, and port. | [libraries/python/mcp_use/server/runner.py:93-106]()

Sources: [libraries/python/mcp_use/server/runner.py]()

---

## Connectors and Transports

Connectors implement the communication logic for different transport protocols.

### StreamableHttpConnectionManager
Manages streamable HTTP connections for MCP. It ensures proper task isolation for HTTP streaming to prevent "cancel scope in different task" errors. [libraries/python/mcp_use/client/task_managers/streamable_http.py:1-6]()

#### `StreamableHttpConnectionManager` Class
```python
class StreamableHttpConnectionManager(ConnectionManager[tuple[Any, Any]]):
    """Connection manager for streamable HTTP-based MCP connections.

    This class handles the proper task isolation for HTTP streaming connections
    to prevent the "cancel scope in different task" error. It runs the http_stream_client
    in a dedicated task and manages its lifecycle.
    """

    def __init__(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: float = 5,
        read_timeout: float = 60 * 5,
        auth: httpx.Auth | None = None,
        httpx_client_factory: McpHttpClientFactory | None = None,
    ):
        # ... (implementation details)
```
Initializes with the target URL, optional headers, connection and read timeouts, authentication, and an optional `httpx_client_factory`. It manages the lifecycle of the `httpx.AsyncClient` and the `streamable_http_client` context. [libraries/python/mcp_use/client/task_managers/streamable_http.py:19-55]()

#### Key Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `_establish_connection` | Establishes a streamable HTTP connection, creating and entering the `httpx.AsyncClient` and `streamable_http_client` contexts. | [libraries/python/mcp_use/client/task_managers/streamable_http.py:57-89]() |
| `_close_connection` | Closes the streamable HTTP connection, exiting the `httpx.AsyncClient` and `streamable_http_client` contexts. | [libraries/python/mcp_use/client/task_managers/streamable_http.py:91-110]() |

Sources: [libraries/python/mcp_use/client/task_managers/streamable_http.py]()

### SseConnectionManager
Manages Server-Sent Events (SSE) connections for MCP. [libraries/python/mcp_use/client/task_managers/sse.py:1-6]()

#### `SseConnectionManager` Class
```python
class SseConnectionManager(ConnectionManager[tuple[Any, Any]]):
    """Connection manager for SSE-based MCP connections.

    This class handles the proper task isolation for SSE connections
    to prevent the "cancel scope in different task" error. It runs the sse_client
    in a dedicated task and manages its lifecycle.
    """

    def __init__(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        timeout: float = 5,
        read_timeout: float = 60 * 5,
        auth: httpx.Auth | None = None,
        httpx_client_factory: McpHttpClientFactory | None = None,
    ):
        # ... (implementation details)
```
Initializes with the target URL, optional headers, connection and read timeouts, authentication, and an optional `httpx_client_factory`. It manages the lifecycle of the `httpx.AsyncClient` and the `sse_client` context. [libraries/python/mcp_use/client/task_managers/sse.py:19-55]()

#### Key Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `_establish_connection` | Establishes an SSE connection, creating and entering the `httpx.AsyncClient` and `sse_client` contexts. | [libraries/python/mcp_use/client/task_managers/sse.py:57-89]() |
| `_close_connection` | Closes the SSE connection, exiting the `httpx.AsyncClient` and `sse_client` contexts. | [libraries/python/mcp_use/client/task_managers/sse.py:89]() |

Sources: [libraries/python/mcp_use/client/task_managers/sse.py]()

### BaseAdapter
The `BaseAdapter` class provides an abstract interface for converting MCP tools, resources, and prompts into formats compatible with other frameworks. [libraries/python/mcp_use/agents/adapters/base.py:15-17]()

#### `BaseAdapter` Class
```python
class BaseAdapter(ABC, Generic[T]):
    """Abstract base class for converting MCP tools to other framework formats.

    This class defines the common interface that all adapter implementations
    should follow to ensure consistency across different frameworks.
    """

    framework: str

    def __init__(self, disallowed_tools: list[str] | None = None):
        # ... (implementation details)
```
This abstract base class defines the common interface for all adapter implementations. It includes a `framework` attribute and an initializer that accepts a list of `disallowed_tools`. [libraries/python/mcp_use/agents/adapters/base.py:20-56]()

#### Key Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `create_all` | Creates tools, resources, and prompts from an `MCPClient` instance. | [libraries/python/mcp_use/agents/adapters/base.py:60-71]() |
| `create_prompts` | Creates prompts from the `MCPClient` instance, storing them in `self.prompts`. | [libraries/python/mcp_use/agents/adapters/base.py:73-96]() |
| `create_resources` | Creates resources from the `MCPClient` instance, storing them in `self.resources`. | [libraries/python/mcp_use/agents/adapters/base.py:98-119]() |
| `create_tools` | Creates tools from the `MCPClient` instance, storing them in `self.tools`. | [libraries/python/mcp_use/agents/adapters/base.py:121-142]() |
| `fix_schema` | Converts JSON Schema 'type': ['string', 'null'] to 'anyOf' format and fixes enum handling. | [libraries/python/mcp_use/agents/adapters/base.py:144-161]() |
| `load_prompts_for_connector` | Dynamically loads prompts for a specific connector. | [libraries/python/mcp_use/agents/adapters/base.py:163-182]() |
| `load_resources_for_connector` | Dynamically loads resources for a specific connector. | [libraries/python/mcp_use/agents/adapters/base.py:184-198]() |
| `load_tools_for_connector` | Dynamically loads tools for a specific connector. | [libraries/python/mcp_use/agents/adapters/base.py:200-219]() |
| `parse_result` | Parses the result from any MCP operation into a string. | [libraries/python/mcp_use/agents/adapters/base.py:221-242]()

Sources: [libraries/python/mcp_use/agents/adapters/base.py]()

### Specific Adapters
The `mcp-use` library provides several concrete implementations of `BaseAdapter` for integrating with popular LLM frameworks:
- `GoogleAdapter`: For Google's LLM APIs.
- `OpenAIAdapter`: For OpenAI's LLM APIs.
- `AnthropicAdapter`: For Anthropic's LLM APIs.
- `LangchainAdapter`: For LangChain framework.

Sources: [docs/python/api-reference/mcp_use_agents_adapters_google.mdx](), [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx](), [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx](), [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx]()

---

## Logging Utilities

### InspectorLogFilter
A logging filter that hides inspector-related access logs to keep the console output clean. [libraries/python/mcp_use/server/logging/config.py:17-26]()

#### `InspectorLogFilter` Class
```python
class InspectorLogFilter(logging.Filter):
    """Filter that hides inspector-related access logs."""

    def __init__(self, inspector_path: str = "/inspector"):
        super().__init__()
        self.inspector_path = inspector_path

    def filter(self, record: logging.LogRecord) -> bool:
        # ... (implementation details)
```
Initializes with the `inspector_path` (defaulting to `/inspector`). Its `filter` method checks if a log record's message contains the inspector path and, if so, suppresses it. [libraries/python/mcp_use/server/logging/config.py:17-26]()

Sources: [libraries/python/mcp_use/server/logging/config.py]()

### MCPLogsOnlyFilter
A logging filter that drops all `uvicorn` access log records, ensuring that only MCP protocol logs (which are printed directly by `MCPLoggingMiddleware`) are visible. [libraries/python/mcp_use/server/logging/config.py:46-59]()

#### `MCPLogsOnlyFilter` Class
```python
class MCPLogsOnlyFilter(logging.Filter):
    """Filter that drops all uvicorn access log records.

    MCP protocol logs are printed directly to stdout by MCPLoggingMiddleware,
    bypassing the logging system entirely. This filter drops all uvicorn access
    records so only the MCP: lines remain.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # ... (implementation details)
```
This filter's `filter` method always returns `False` for `uvicorn.access` logs, effectively suppressing them. [libraries/python/mcp_use/server/logging/config.py:46-59]()

Sources: [libraries/python/mcp_use/server/logging/config.py]()

### setup_logging
A function to set up the logging configuration for the MCP server, based on debug level and other options. [libraries/python/mcp_use/server/logging/config.py:86-115]()

#### `setup_logging` Function
```python
def setup_logging(
    debug_level: int = 0,
    log_level: str = "INFO",
    show_inspector_logs: bool = False,
    inspector_path: str = "/inspector",
    mcp_logs_only: bool = False,
) -> dict:
    # ... (implementation details)
```
This function configures the logging system for the MCP server. It takes parameters such as `debug_level`, `log_level`, `show_inspector_logs`, `inspector_path`, and `mcp_logs_only` to customize the logging behavior. It returns a dictionary suitable for `uvicorn`'s `log_config`. [libraries/python/mcp_use/server/logging/config.py:86-115]()

Sources: [libraries/python/mcp_use/server/logging/config.py]()

---

## Deprecation Notice (Migration to v2.0.0)

Several modules have been moved to improve package structure. Using the old import paths will trigger a `DeprecationWarning`.

| Legacy Import | New Import |
| :--- | :--- |
| `mcp_use.client.MCPClient` | `mcp_use.client.client.MCPClient` |
| `mcp_use.session.MCPSession` | `mcp_use.client.session.MCPSession` |
| `mcp_use.connectors.base.BaseConnector` | `mcp_use.client.connectors.base.BaseConnector` |
| `mcp_use.config.load_config_file` | `mcp_use.client.config.load_config_file` |

Sources: [docs/generate_docs.py:63-136]()

---

# Page: TypeScript API Reference

# TypeScript API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2/typescript/api-reference/cli-reference.mdx](docs/v2/typescript/api-reference/cli-reference.mdx)
- [libraries/typescript/packages/client/src/index-browser.ts](libraries/typescript/packages/client/src/index-browser.ts)
- [libraries/typescript/packages/client/src/index.ts](libraries/typescript/packages/client/src/index.ts)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)
- [libraries/typescript/packages/tunnel/README.md](libraries/typescript/packages/tunnel/README.md)
- [libraries/typescript/packages/tunnel/src/cli.ts](libraries/typescript/packages/tunnel/src/cli.ts)
- [libraries/typescript/packages/tunnel/tests/bin.test.ts](libraries/typescript/packages/tunnel/tests/bin.test.ts)

</details>



The TypeScript SDK for `mcp-use` provides a comprehensive framework for building Model Context Protocol (MCP) clients, agents, and servers. The v2 release migrates the stack to the official MCP TypeScript SDK v2 (`@modelcontextprotocol/server` and `@modelcontextprotocol/client`), moving to an ESM-only architecture and introducing automatic protocol negotiation between "legacy" (2025) and "modern" (2026) protocol eras [libraries/typescript/packages/server/tsup.config.ts:58-61]().

## MCPServer

`MCPServer` is the primary entry point for creating MCP servers. It is built on top of the Hono web framework, allowing it to serve MCP primitives over various transports while optionally exposing a web UI or custom HTTP endpoints [libraries/typescript/packages/server/src/server.ts:21-23]().

### Server Architecture

```mermaid
graph TD
    subgraph "MCPServer_Entity [MCPServer]"
        [".tool()"] --> TREG["Tool Registry"]
        [".resource()"] --> RREG["Resource Registry"]
        [".prompt()"] --> PREG["Prompt Registry"]
        
        TREG --> EXEC["Tool Execution Context"]
        RREG --> SUB["Subscription Manager"]
        
        HONO["Hono App"] --> MCPE["/mcp Endpoint"]
        HONO --> UI["Landing Page / Widgets"]
        HONO --> OAUTH["OAuth Adapters"]
    end
    
    CLIENT["MCP Client"] -- "JSON-RPC (SSE/Stdio)" --> MCPE
    USER["Developer/User"] -- "HTTP (HTML)" --> UI
```
Sources: [libraries/typescript/packages/server/src/server.ts:21-21](), [libraries/typescript/packages/server/src/server.ts:84-85](), [libraries/typescript/packages/server/src/server.ts:152-153](), [libraries/typescript/packages/server/src/server.ts:209-210]()

### Key Methods and Configuration

The `MCPServer` is configured via `ServerConfig`, which includes identity, logging, and security settings [libraries/typescript/packages/server/src/config.ts:13-182]().

| Method | Description |
| :--- | :--- |
| `tool(definition, callback)` | Registers a new tool with Zod or Standard Schema validation [libraries/typescript/packages/server/src/server.ts:84-110](). |
| `resource(definition, callback)` | Registers a static or dynamic resource [libraries/typescript/packages/server/src/server.ts:152-174](). |
| `resourceTemplate(definition, callback)` | Registers a URI-templated resource [libraries/typescript/packages/server/src/server.ts:188-207](). |
| `prompt(definition, callback)` | Registers a prompt template for LLM interaction [libraries/typescript/packages/server/src/server.ts:209-231](). |
| `listen(port)` | Starts the standalone Node.js HTTP server [libraries/typescript/packages/server/src/server.ts:31-31](). |
| `fetch(request)` | Web-standard fetch handler for edge/serverless deployment [libraries/typescript/packages/server/src/server.ts:45-47](). |

Sources: [libraries/typescript/packages/server/src/server.ts:84-231](), [libraries/typescript/packages/server/src/config.ts:13-182]()

## Request Context

Every primitive callback receives a `RequestContext`, providing access to the underlying HTTP request, client capabilities, and authentication state [libraries/typescript/packages/server/src/context.ts:172-202]().

### Client Metadata and Capabilities
The `ctx.client` object allows querying the caller's environment [libraries/typescript/packages/server/src/context.ts:56-144]().

*   **`can(capability)`**: Checks for top-level capabilities like `sampling` or `elicitation` [libraries/typescript/packages/server/src/context.ts:71-71]().
*   **`supportsViews()`**: Returns `true` if the client supports MCP Apps / UI rendering [libraries/typescript/packages/server/src/context.ts:143-143]().
*   **`user()`**: Provides normalized hints like `locale`, `location`, and `conversationId` [libraries/typescript/packages/server/src/context.ts:128-128]().

### OAuth Integration
If an OAuth provider is configured, `ctx.user` contains the authenticated identity [libraries/typescript/packages/server/src/context.ts:149-170]().

Sources: [libraries/typescript/packages/server/src/context.ts:56-202]()

## Core Primitives and Types

### Tool Definition
Tools use `StandardSchemaWithJSON` (e.g., Zod) for automatic parameter validation and JSON Schema generation [libraries/typescript/packages/server/src/tools.ts:54-109]().

```typescript
server.tool({
  name: "fetch-weather",
  inputSchema: z.object({
    city: z.string().describe("The city to fetch the weather for")
  }),
  outputSchema: z.object({
    temperature: z.string()
  })
}, async ({ city }) => {
  return {
    structuredContent: { temperature: "22°C" },
    content: [{ type: "text", text: `It is 22°C in ${city}` }]
  };
});
```
Sources: [libraries/typescript/packages/server/tests/mcp-server.test.ts:84-108](), [libraries/typescript/packages/server/src/tools.ts:154-160]()

### Resource Templates
URI templates allow dynamic data exposure using `{variable}` syntax [libraries/typescript/packages/server/src/server.ts:188-192]().

```typescript
server.resourceTemplate({
  name: "greeting",
  uriTemplate: "greeting://{name}"
}, async (uri, params) => ({
  contents: [{
    uri: uri.href,
    text: `Hello, ${params.name}!`
  }]
}));
```
Sources: [libraries/typescript/packages/server/tests/mcp-server.test.ts:188-207]()

## Logging and Observability

The SDK includes a compact HTTP/MCP request logger with three levels: `info`, `debug`, and `trace` [libraries/typescript/packages/server/src/logging.ts:40-40]().

*   **Info**: Default level. Prints summary lines and MCP methods/subjects [libraries/typescript/packages/server/src/logging.ts:20-22]().
*   **Debug**: Adds truncated inline input/output payloads [libraries/typescript/packages/server/src/logging.ts:23-24]().
*   **Trace**: Full header and body dumps [libraries/typescript/packages/server/src/logging.ts:25-26]().

Sources: [libraries/typescript/packages/server/src/logging.ts:1-57](), [libraries/typescript/packages/server/tests/logging.test.ts:103-138]()

## Code Entity Mapping

This diagram bridges system concepts to specific TypeScript entities in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SVR["MCP Server Implementation"]
        TOOL["Tool Validation"]
        LOG["Request Logging"]
        AUTH["User Authentication"]
    end

    subgraph "Code Entity Space"
        SVR -- "defined by" --> MCPS["MCPServer class"]
        TOOL -- "uses" --> SSWJ["StandardSchemaWithJSON interface"]
        LOG -- "handled by" --> RL["requestLogger middleware"]
        AUTH -- "exposed via" --> OAC["OAuthAuth type"]
    end

    MCPS -- "imports" --> RL
    MCPS -- "validates with" --> SSWJ
```
Sources: [libraries/typescript/packages/server/src/server.ts:8-8](), [libraries/typescript/packages/server/src/index.ts:85-86](), [libraries/typescript/packages/server/src/logging.ts:42-42](), [libraries/typescript/packages/server/src/context.ts:149-149]()

## React and View Runtime

The SDK supports "MCP Apps" via the `mcp-use/react` entry point, which provides hooks for managing view state and tool interaction [libraries/typescript/packages/server/tsup.config.ts:108-125]().

| Hook | Purpose |
| :--- | :--- |
| `useViewState` | Manages JSON-serializable state visible to the LLM [libraries/typescript/packages/server/tests/type-level.test.ts:208-211](). |
| `useFiles` | Handles narrow file upload and download contracts [libraries/typescript/packages/server/tests/type-level.test.ts:195-202](). |

Sources: [libraries/typescript/packages/server/tsup.config.ts:108-125](), [libraries/typescript/packages/server/tests/type-level.test.ts:195-215]()

## CLI Commands

The `@mcp-use/cli` package provides the `mcp-use` executable for local development, building, deployment, and client interactions [docs/v2/typescript/api-reference/cli-reference.mdx:7-7]().

### Command Map

```mermaid
graph TD
    A["mcp-use"] --> B["dev: Start development server"]
    A --> C["build: Build production artifacts"]
    A --> D["start: Run built server"]
    A --> E["deploy: Manage cloud resources"]
    A --> F["client: Interact with MCP servers"]
    A --> G["typecheck: Refresh types and run tsc"]
```
Sources: [docs/v2/typescript/api-reference/cli-reference.mdx:14-36]()

### `dev`

**Purpose:** Starts a development server with TypeScript watching, view builds, automatic reloads, and the Inspector [docs/v2/typescript/api-reference/cli-reference.mdx:67-67]().

**Syntax:**
```bash
mcp-use dev [options]
```
**Options:**

| Option | Description | Default |
| :--- | :--- | :--- |
| `--path <path>` | Project root for entry/view discovery, `.env`, `tsconfig.json`. | Current directory |
| `--entry <file>` | MCP server entry file, relative to the project. | Auto-detected |
| `--mcp-dir <dir>` | MCP source directory containing the entry and `views/`. | None |
| `--views-dir <dir>` | View directory, relative to the project root. | `views/` or `<mcp-dir>/views/` |
| `--port <port>` | Server port. | `PORT` or `3000` |
| `--host <host>` | Bind address. Use `0.0.0.0` to listen on all interfaces. | `HOST` or `127.0.0.1` |
| `--no-open` | Do not open the Inspector automatically. | Opens by default |
| `--no-inspector` | Run without loading the project-local Inspector. | Inspector enabled |
| `--tunnel` | Create a public tunnel for the local server. | Disabled |

**Examples:**
```bash
mcp-use dev
mcp-use dev --port 8080
mcp-use dev --host 127.0.0.1 --no-open
mcp-use dev --mcp-dir src/mcp
mcp-use dev --entry src/server.ts --views-dir src/views
mcp-use dev --path apps/web --entry ../mcp/src/server.ts --views-dir ../mcp/src/views
mcp-use dev --tunnel
```
**Notes and behavior:**
*   The MCP endpoint is served at `/mcp` [docs/v2/typescript/api-reference/cli-reference.mdx:103-103]().
*   Address precedence is `--port` / `--host`, then `PORT` / `HOST`, then the defaults [docs/v2/typescript/api-reference/cli-reference.mdx:104-104]().
*   The Inspector is mounted at `/mcp/inspector` and opens automatically unless `--no-open` is set [docs/v2/typescript/api-reference/cli-reference.mdx:105-105]().
*   `--tunnel` exposes the MCP endpoint publicly but returns `404` for `/mcp/inspector` [docs/v2/typescript/api-reference/cli-reference.mdx:106-106]().
*   `NODE_ENV=development`, `PORT`, and `MCP_URL` are set by the command [docs/v2/typescript/api-reference/cli-reference.mdx:107-107]().
*   Source changes reload the exported server without dropping the HTTP listener [docs/v2/typescript/api-reference/cli-reference.mdx:108-108]().
*   Adding the first view requires restarting `mcp-use dev` [docs/v2/typescript/api-reference/cli-reference.mdx:109-109]().
*   Development session metadata is written to `.mcp-use/sessions.json` [docs/v2/typescript/api-reference/cli-reference.mdx:110-110]().

Sources: [docs/v2/typescript/api-reference/cli-reference.mdx:65-112]()

### `typecheck`

**Purpose:** Refreshes the managed `mcp-env.d.ts` declaration for the discovered server entry, then runs the project's installed TypeScript compiler with `--noEmit` [docs/v2/typescript/api-reference/cli-reference.mdx:114-115]().

**Syntax:**
```bash
mcp-use typecheck [options] [-- <tsc-options>]
```
The command accepts `--path`, `--entry`, and `--mcp-dir` with the same meanings as `dev` and `build`. Arguments after `--` are forwarded to TypeScript [docs/v2/typescript/api-reference/cli-reference.mdx:123-123]().

**Examples:**
```bash
mcp-use typecheck
mcp-use typecheck --entry src/server.ts
mcp-use typecheck -- --project tsconfig.check.json --pretty false
```
`mcp-env.d.ts` is scaffolded into new projects, and the command refreshes declarations with an `mcp-use` generated header when the entry changes [docs/v2/typescript/api-reference/cli-reference.mdx:131-132]().

Sources: [docs/v2/typescript/api-reference/cli-reference.mdx:113-132]()

### `build`

**Purpose:** Builds the exported MCP server and its views into `.mcp-use/build/` [docs/v2/typescript/api-reference/cli-reference.mdx:134-134]().

**Syntax:**
```bash
mcp-use build [options]
```
**Options:**

| Option | Description | Default |
| :--- | :--- | :--- |
| `--path <path>` | Project root for entry/view discovery, `.env`, `tsconfig.json`. | Current directory |
| `--entry <file>` | MCP server entry file, relative to the project. | Auto-detected |
| `--mcp-dir <dir>` | MCP source directory containing the entry and `views/`. | None |
| `--views-dir <dir>` | View directory, relative to the project root. | `views/` or `<mcp-dir>/views/` |

Sources: [docs/v2/typescript/api-reference/cli-reference.mdx:133-150]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark.md](benchmark.md)
- [docs/docs.json](docs/docs.json)
- [docs/python/changelog/1_3_11.mdx](docs/python/changelog/1_3_11.mdx)
- [docs/python/changelog/1_3_12.mdx](docs/python/changelog/1_3_12.mdx)
- [docs/python/changelog/1_3_13.mdx](docs/python/changelog/1_3_13.mdx)
- [docs/python/changelog/1_4_0.mdx](docs/python/changelog/1_4_0.mdx)
- [docs/python/changelog/1_4_1.mdx](docs/python/changelog/1_4_1.mdx)
- [docs/python/changelog/1_5_0.mdx](docs/python/changelog/1_5_0.mdx)
- [docs/python/changelog/1_5_2.mdx](docs/python/changelog/1_5_2.mdx)
- [docs/python/changelog/1_7_0.mdx](docs/python/changelog/1_7_0.mdx)
- [docs/python/changelog/changelog.mdx](docs/python/changelog/changelog.mdx)
- [docs/snippets/contributors.jsx](docs/snippets/contributors.jsx)
- [libraries/python/pyproject.toml](libraries/python/pyproject.toml)
- [libraries/typescript/packages/agent/CHANGELOG.md](libraries/typescript/packages/agent/CHANGELOG.md)
- [libraries/typescript/packages/agent/package.json](libraries/typescript/packages/agent/package.json)
- [libraries/typescript/packages/cli/CHANGELOG.md](libraries/typescript/packages/cli/CHANGELOG.md)
- [libraries/typescript/packages/cli/package.json](libraries/typescript/packages/cli/package.json)
- [libraries/typescript/packages/client/CHANGELOG.md](libraries/typescript/packages/client/CHANGELOG.md)
- [libraries/typescript/packages/client/package.json](libraries/typescript/packages/client/package.json)
- [libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md](libraries/typescript/packages/create-mcp-use-app/CHANGELOG.md)
- [libraries/typescript/packages/create-mcp-use-app/package.json](libraries/typescript/packages/create-mcp-use-app/package.json)
- [libraries/typescript/packages/inspector/CHANGELOG.md](libraries/typescript/packages/inspector/CHANGELOG.md)
- [libraries/typescript/packages/inspector/package.json](libraries/typescript/packages/inspector/package.json)
- [libraries/typescript/packages/server/CHANGELOG.md](libraries/typescript/packages/server/CHANGELOG.md)
- [libraries/typescript/packages/server/README.md](libraries/typescript/packages/server/README.md)
- [libraries/typescript/packages/server/package.json](libraries/typescript/packages/server/package.json)
- [static/logo_black.svg](static/logo_black.svg)
- [static/logo_white.svg](static/logo_white.svg)
- [static/python.svg](static/python.svg)
- [static/readme/chatgpt-hello-world.jpg](static/readme/chatgpt-hello-world.jpg)
- [static/readme/inspector-hello-world.jpg](static/readme/inspector-hello-world.jpg)
- [static/typescript.svg](static/typescript.svg)

</details>



This glossary provides definitions for core Model Context Protocol (MCP) primitives, framework-specific concepts, and infrastructure terms used throughout the `mcp-use` repository.

## MCP Protocol Primitives

Core primitives defined by the Model Context Protocol that are implemented across both the Python and TypeScript SDKs.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Tool** | Executable functions exposed by a server to a client (LLM). Tools have a name, description, and input schema. | `MCPServer.tool()` [libraries/typescript/packages/server/README.md:133-164](), `mcp_use.MCPAgent` [libraries/python/pyproject.toml:4-4]() |
| **Resource** | Data or assets exposed by a server, identified by a URI. Can be static text, binary data, or dynamic subscriptions. | `MCPServer.resource()` [libraries/typescript/packages/server/README.md:166-171]() |
| **Prompt** | Pre-defined templates for LLM interactions, allowing servers to guide how models should respond or behave. | `MCPServer.prompt()` [libraries/typescript/packages/server/README.md:173-178]() |
| **Sampling** | A mechanism allowing a server to request completions from the client's LLM during tool execution. | `onSampling` [libraries/typescript/packages/server/README.md:183-188]() |
| **Transport** | The underlying communication layer (e.g., `stdio`, `SSE`, `HTTP`). | `stdio`, `HTTP/SSE`, `WebSocket` [libraries/typescript/packages/cli/CHANGELOG.md:107-108]() |

**Sources:**
- [libraries/typescript/packages/server/package.json:122-125]()
- [libraries/python/pyproject.toml:23-34]()
- [libraries/typescript/packages/cli/CHANGELOG.md:104-110]()
- [libraries/typescript/packages/server/README.md:133-188]()

## Framework-Specific Concepts

Concepts unique to the `mcp-use` implementation that extend the base protocol.

### MCP Apps & UI Widgets
MCP Apps allow servers to return interactive React components that render in supporting clients (like ChatGPT or the Inspector).

*   **Widget**: A React component defined in a server project that can be returned by a tool. Bound via `view.name` on the tool definition. [libraries/typescript/packages/server/README.md:140-146]()
*   **`useCallTool`**: A React hook used to invoke server tools from a UI widget. [libraries/typescript/packages/server/README.md:183-188]()
*   **`useToolContext`**: A React hook to access input, output, and status within a widget. [libraries/typescript/packages/server/README.md:183-187]()
*   **Skills**: Experimental server authoring support for Skills over MCP with automatic `skills/` discovery. [libraries/typescript/packages/server/package.json:30-35]()

### Agentic Concepts
*   **MCPAgent**: A high-level class that orchestrates LLM calls and automatic tool execution. In TypeScript, it is ESM-only as of v2. [libraries/typescript/packages/agent/package.json:25-33]()
*   **Code Mode**: A specialized execution environment for LLM-generated code, often utilizing E2B integration. [libraries/python/pyproject.toml:58-60]()
*   **ServerManager**: A component used for dynamic multi-server orchestration in agents. [libraries/python/pyproject.toml:4-4]()

### Mapping Natural Language to Code Entities (Agent Execution)
The following diagram illustrates how high-level agent concepts map to specific classes and functions in the SDKs.

#### Diagram: "Natural Language to Code: Agent Workflow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Build an AI Agent'"]
        B["'Connect to a Server'"]
        C["'Run a Tool'"]
    end

    subgraph "Code Entity Space"
        A1["Python: mcp_use.agents.mcpagent.MCPAgent"]
        A2["TypeScript: @mcp-use/agent.MCPAgent"]
        B1["Python: mcp_use.client.MCPClient"]
        B2["TypeScript: @mcp-use/client.MCPClient"]
        C1["Python: MCPServer.tool()"]
        C2["TypeScript: MCPServer.tool()"]
        D1["Python: MCPServer.listen()"]
        D2["TypeScript: MCPServer.listen()"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    
    A1 -- "uses" --> B1
    A2 -- "uses" --> B2
    B1 -- "calls" --> C1
    B2 -- "calls" --> C2
    D1 -- "exposes" --> C1
    D2 -- "exposes" --> C2
```

**Sources:**
- [libraries/typescript/packages/server/package.json:119-128]()
- [libraries/typescript/packages/agent/package.json:25-33]()
- [libraries/typescript/packages/server/README.md:113-167]()
- [libraries/python/pyproject.toml:58-60]()

## Infrastructure & Tools

Command-line utilities and services provided for development and deployment.

*   **MCP Inspector**: A web-based debugging tool for testing server primitives. The CLI binary is `mcp-inspect`. [libraries/typescript/packages/inspector/package.json:38-40]()
*   **`mcp-use` CLI**: The primary build and development tool. The executable is `mcp-use`. [libraries/typescript/packages/cli/package.json:22-24]()
*   **`create-mcp-use-app`**: A scaffolding tool for generating new projects from templates. [libraries/typescript/packages/create-mcp-use-app/package.json:28-30]()
*   **`mcp-use dev`**: A CLI command that reconciles server and V2 view changes as coherent project generations. [libraries/typescript/packages/cli/CHANGELOG.md:112-113]()

### System Components and CLI Interactions
This diagram maps the CLI commands to the underlying packages and their roles.

#### Diagram: "System Components: CLI to Package Mapping"
```mermaid
graph LR
    subgraph "CLI Commands"
        CMD1["mcp-use dev"]
        CMD2["mcp-inspect"]
        CMD3["create-mcp-use-app"]
        CMD4["mcp-use start --tunnel"]
    end

    subgraph "Code Packages"
        PKG1["@mcp-use/cli"]
        PKG2["@mcp-use/inspector"]
        PKG3["create-mcp-use-app"]
        PKG4["mcp-use (Core Server)"]
    end

    CMD1 -- "invokes" --> PKG1
    CMD2 -- "invokes" --> PKG2
    CMD3 -- "invokes" --> PKG3
    CMD4 -- "invokes" --> PKG1
    
    PKG1 -- "depends on" --> PKG4
    PKG1 -- "peer dependency" --> PKG2
    PKG3 -- "scaffolds with" --> PKG4
```

**Sources:**
- [libraries/typescript/packages/cli/package.json:52-61]()
- [libraries/typescript/packages/inspector/package.json:38-40]()
- [libraries/typescript/packages/server/package.json:120-121]()
- [libraries/typescript/packages/cli/CHANGELOG.md:104-115]()

## Abbreviations & Jargon

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | A transport protocol for streaming data from server to client. [libraries/typescript/packages/cli/CHANGELOG.md:107-108]() |
| **Stdio** | Standard Input/Output | A common MCP transport for local process communication. [libraries/typescript/packages/cli/CHANGELOG.md:88-88]() |
| **CANARY** | Canary Release | Pre-release versions of the SDKs (e.g., `2.3.1-canary.0`). [libraries/typescript/packages/server/CHANGELOG.md:21-21]() |
| **E2B** | Elements to Business | A provider for sandboxed code execution environments. [libraries/python/pyproject.toml:58-60]() |
| **Zod** | Zod | The TypeScript schema validation library used for tool definitions. [libraries/typescript/packages/server/package.json:157-157]() |
| **Pydantic** | Pydantic | The Python data validation library used for schema management. [libraries/python/pyproject.toml:27-27]() |
| **Tunnel** | WebSocket Tunnel | Authenticated WebSocket forwarding for public access to local servers. [libraries/typescript/packages/cli/CHANGELOG.md:105-108]() |

**Sources:**
- [libraries/typescript/packages/cli/CHANGELOG.md:88-115]()
- [libraries/typescript/packages/server/CHANGELOG.md:21-29]()
- [libraries/python/pyproject.toml:27-60]()
- [libraries/typescript/packages/server/package.json:157-157]()