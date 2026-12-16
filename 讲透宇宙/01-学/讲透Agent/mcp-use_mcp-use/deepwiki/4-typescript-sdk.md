<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 4 TypeScript SDK · fetched 2026-11-13 -->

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

