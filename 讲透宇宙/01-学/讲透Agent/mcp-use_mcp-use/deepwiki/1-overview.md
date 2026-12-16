<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 1 Overview · fetched 2026-11-13 -->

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

