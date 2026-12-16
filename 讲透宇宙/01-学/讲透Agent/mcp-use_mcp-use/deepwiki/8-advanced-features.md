<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 8 Advanced Features · fetched 2026-11-13 -->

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

