<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/ACTOR.md](.actor/ACTOR.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/apify-logo.png](docs/apify-logo.png)
- [docs/apify_mcp_server_dark_background.png](docs/apify_mcp_server_dark_background.png)
- [docs/apify_mcp_server_white_background.png](docs/apify_mcp_server_white_background.png)
- [manifest.json](manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/mcp/utils.ts](src/mcp/utils.ts)

</details>



## Purpose and Scope

The Apify MCP Server is an implementation of the Model Context Protocol (MCP) that exposes thousands of [Apify Actors](https://apify.com/store) as tools for AI agents and assistants. This document provides a high-level introduction to the server's architecture, deployment modes, and key features.

For detailed setup instructions, see [Getting Started](#2). For information about the internal architecture and components, see [Architecture](#3). For details about the tool system and how Actors are exposed as tools, see [Tools System](#4).

**Sources:** [README.md:1-61](), [package.json:1-109](), [manifest.json:1-87]()

## What is the Model Context Protocol?

The Model Context Protocol (MCP) is an open standard that enables AI applications (such as Claude Desktop, VS Code, or ChatGPT) to connect to external tools and data sources. MCP defines a client-server architecture where:

- **MCP Clients** (AI assistants) discover and invoke tools provided by servers
- **MCP Servers** expose capabilities as tools with structured input/output schemas
- **Transport protocols** enable communication between clients and servers (STDIO, SSE, HTTP)

The Apify MCP Server implements this protocol to make Apify's ecosystem of web scraping, data extraction, and automation tools accessible to AI agents.

**Sources:** [README.md:47-60](), [.actor/ACTOR.md:54-60]()

## System Architecture

The following diagram shows the high-level architecture of the Apify MCP Server and how it connects MCP clients to the Apify platform:

```mermaid
graph TB
    subgraph "MCP Clients"
        ClaudeDesktop["Claude Desktop"]
        VSCode["VS Code / Genie"]
        ClaudeWeb["Claude.ai Web"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "Transport Layer"
        STDIO["STDIO Transport<br/>src/stdio.ts"]
        SSE["SSE Transport (Legacy)<br/>src/sse.ts"]
        StreamHTTP["Streamable HTTP<br/>src/main.ts"]
    end
    
    subgraph "Server Core"
        ActorsMcpServer["ActorsMcpServer<br/>src/mcp/server.ts"]
        ToolRegistry["Tool Registry<br/>Map<string, ToolEntry>"]
        processInput["processInput()<br/>src/input.ts"]
        loadToolsFromInput["loadToolsFromInput()<br/>src/utils/tools_loader.ts"]
    end
    
    subgraph "Tool System"
        ActorTools["Actor Tools<br/>type: 'actor'"]
        InternalTools["Internal Tools<br/>type: 'internal'"]
        ActorMcpTools["Actor MCP Tools<br/>type: 'actor-mcp'"]
    end
    
    subgraph "Apify Platform"
        ApifyAPI["Apify Platform API<br/>apify-client"]
        ApifyStore["Apify Store<br/>Actor discovery"]
        AlgoliaSearch["Algolia Search<br/>Documentation"]
    end
    
    ClaudeDesktop --> STDIO
    VSCode --> StreamHTTP
    ClaudeWeb --> StreamHTTP
    OtherClients --> SSE
    
    STDIO --> ActorsMcpServer
    SSE --> ActorsMcpServer
    StreamHTTP --> ActorsMcpServer
    
    ActorsMcpServer --> processInput
    processInput --> loadToolsFromInput
    loadToolsFromInput --> ToolRegistry
    
    ToolRegistry --> ActorTools
    ToolRegistry --> InternalTools
    ToolRegistry --> ActorMcpTools
    
    ActorTools --> ApifyAPI
    InternalTools --> ApifyStore
    InternalTools --> AlgoliaSearch
    ActorMcpTools --> ApifyAPI
```

**Sources:** [src/mcp/server.ts:1-100](), [src/main.ts:1-50](), [src/stdio.ts:1-30](), [src/input.ts:1-50](), [src/utils/tools_loader.ts:1-50]()

## Key Components

### ActorsMcpServer

The `ActorsMcpServer` class in [src/mcp/server.ts]() is the core server implementation. It manages:

- Tool registration and discovery
- Request handling for MCP protocol operations
- Session management
- Task storage for long-running operations
- Telemetry collection

**Sources:** [src/mcp/server.ts:1-100]()

### Tool Types

The server provides three types of tools:

| Tool Type | Code Reference | Description | Examples |
|-----------|---------------|-------------|----------|
| `actor` | `type: 'actor'` | Wraps Apify Actors as MCP tools | `apify/rag-web-browser`, `apify/instagram-scraper` |
| `internal` | `type: 'internal'` | Built-in operations for platform interaction | `search-actors`, `fetch-apify-docs`, `get-dataset` |
| `actor-mcp` | `type: 'actor-mcp'` | Proxies tools from other MCP servers | Tools from Actorized MCP servers |

**Sources:** [src/tools/index.ts:1-50](), [README.md:169-231]()

### Transport Protocols

The server supports three transport mechanisms:

1. **STDIO Transport** ([src/stdio.ts]()): For local CLI usage with clients like Claude Desktop
2. **SSE Transport** ([src/sse.ts]()): Legacy HTTP transport (deprecated, removal planned for April 1, 2026)
3. **Streamable HTTP** ([src/main.ts]()): Modern HTTP transport for hosted deployment at `mcp.apify.com`

**Sources:** [src/stdio.ts:1-30](), [src/main.ts:1-50](), [README.md:74-80]()

## Deployment Modes

The Apify MCP Server can be deployed in three ways:

### 1. Local STDIO Server

Run locally via `npx` for integration with desktop clients:

```bash
npx @apify/actors-mcp-server --tools actors,docs
```

Configuration is done through CLI arguments and environment variables (`APIFY_TOKEN`).

### 2. Hosted Server

The official hosted instance at `https://mcp.apify.com` provides:
- OAuth authentication
- Latest features (e.g., output schema inference)
- No local setup required
- Configuration via URL query parameters

### 3. Actor Standby Mode

Deploy as an Apify Actor running in standby mode with an HTTP server. This mode is used for the hosted service and custom deployments.

**Sources:** [README.md:62-73](), [src/main.ts:1-50](), [.actor/ACTOR.md:121-135]()

## Configuration and Input Processing

The server accepts configuration from multiple sources, which are merged and normalized by the `processInput()` function:

```mermaid
graph LR
    subgraph "Input Sources"
        CLI["CLI Arguments<br/>--tools, --actors"]
        ENV["Environment Variables<br/>APIFY_TOKEN, UI_MODE"]
        URL["URL Parameters<br/>?tools=&ui="]
        ActorInput["Actor Input Schema<br/>.actor/input_schema.json"]
    end
    
    subgraph "Processing"
        processInput["processInput()<br/>src/input.ts"]
        loadTools["loadToolsFromInput()<br/>src/utils/tools_loader.ts"]
    end
    
    subgraph "Output"
        ServerOptions["ActorsMcpServerOptions"]
        ToolRegistry["Tool Registry<br/>Map<string, ToolEntry>"]
    end
    
    CLI --> processInput
    ENV --> processInput
    URL --> processInput
    ActorInput --> processInput
    
    processInput --> loadTools
    loadTools --> ServerOptions
    loadTools --> ToolRegistry
```

**Sources:** [src/input.ts:1-100](), [src/utils/tools_loader.ts:1-50](), [README.md:240-344]()

## Tool Discovery and Dynamic Loading

One of the server's key features is dynamic tool discovery, allowing AI agents to find and add new Actors as needed:

| Tool Name | Category | Purpose |
|-----------|----------|---------|
| `search-actors` | actors | Search the Apify Store for Actors |
| `fetch-actor-details` | actors | Get Actor metadata, input schema, and README |
| `call-actor` | actors | Execute an Actor with given inputs |
| `add-actor` | experimental | Dynamically add an Actor as a tool (clients with dynamic support) |

The server automatically loads Actor input schemas and transforms them into MCP tool schemas, handling:
- Required field marking
- Type inference
- Enum truncation
- Description shortening
- Nested property building

**Sources:** [README.md:189-231](), [src/tools/index.ts:1-50](), [src/utils/schema_processing.ts:1-100]()

## Authentication and Authorization

The server supports multiple authentication methods:

1. **APIFY_TOKEN**: Standard API token authentication
2. **OAuth**: For hosted server at `mcp.apify.com`
3. **Skyfire PAY Tokens**: Agentic payments allowing AI agents to pay for Actor runs
4. **Unauthenticated Mode**: Access to public tools (search, docs) without authentication

Tools are categorized by access requirements:
- **Public Tools**: No authentication required (`search-actors`, `fetch-apify-docs`)
- **Private Tools**: Require valid authentication (`call-actor`, `get-dataset`)
- **Payment Tools**: Require Skyfire PAY tokens when `payment=skyfire` mode is enabled

**Sources:** [README.md:125-162](), [src/tools/index.ts:1-50]()

## OpenAI Widget Mode

When `ui=openai` is configured, the server provides rich UI widgets instead of plain JSON responses. This mode integrates with ChatGPT's `window.openai` API to display:

- **Actor Search Widget**: Browse and search Actors with visual cards
- **Actor Run Widget**: Monitor execution progress with status updates
- **Actor Details Widget**: View comprehensive Actor information

Widgets are built using React and the Apify UI library, with support for theme switching and optimistic UI updates.

**Sources:** [README.md:295-327](), [src/web/src/]()

## Telemetry and Monitoring

The server includes built-in telemetry via Segment Analytics and Sentry error tracking:

- **Tool calls**: Tracked to understand usage patterns
- **Error tracking**: Sentry integration for STDIO transport
- **Opt-out support**: Via `--telemetry-enabled=false` or `TELEMETRY_ENABLED=false`

**Sources:** [README.md:354-395](), [src/mcp/telemetry.ts:1-50]()

## Package and Distribution

The server is distributed as:

- **NPM Package**: `@apify/actors-mcp-server` on npm registry
- **MCPB Package**: `apify-mcp-server.mcpb` for MCP Registry
- **Docker/Actor**: Deployed on Apify platform as an Actor

The package exports:
- Main entry point: `dist/index.js`
- Internals: `dist/index_internals.js` (for advanced usage)
- Binary: `dist/stdio.js` (for CLI invocation)
- Manifest: `manifest.json` (MCP metadata)

**Sources:** [package.json:1-109](), [manifest.json:1-87](), [server.json:1-24]()

## Version and Compatibility

Current version: `0.9.7`

**Requirements:**
- Node.js >= 20.0.0
- Compatible with MCP clients supporting the 2025-12-11 protocol version
- Claude Desktop >= 0.2.16

**Sources:** [package.json:3-8](), [manifest.json:5](), [server.json:9]()

---

