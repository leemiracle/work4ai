<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 2 Getting Started · fetched 2026-11-19 -->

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

