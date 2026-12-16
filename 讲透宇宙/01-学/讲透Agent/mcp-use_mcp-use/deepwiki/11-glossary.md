<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 11 Glossary · fetched 2026-11-13 -->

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