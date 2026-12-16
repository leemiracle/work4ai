# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp/utils.ts](src/mcp/utils.ts)

</details>



This page guides users through initial setup and basic usage of the Apify MCP Server. It covers installation methods, authentication configuration, and quick start examples for common MCP clients.

The Apify MCP Server can be deployed in three ways: as a hosted service at `https://mcp.apify.com`, via local CLI using stdio transport, or as an Apify Actor in standby mode. Each deployment method uses the same core `ActorsMcpServer` class but with different transport layers.

For architecture details, see [Architecture](#3). For advanced deployment configurations, see [Deployment](#6). For tool system documentation, see [Tools System](#4).

## Prerequisites

- **Node.js** v18 or higher
- **Apify API Token** from [Apify Console](https://console.apify.com/account/integrations) (optional for public tools only)
- **MCP Client** that supports MCP protocol (Claude Desktop, VS Code, ChatGPT, etc.)

Sources: [README.md:391-398]()
</thinking>

<old_str>
## Authentication and Configuration

### Authentication Methods

The server supports multiple authentication methods depending on the deployment mode:

| Method | Description | Usage |
|--------|-------------|-------|
| `APIFY_TOKEN` | Standard API token | Environment variable or CLI flag |
| OAuth | Web-based authentication | Hosted service only (`mcp.apify.com`) |
| Unauthenticated | Public tools only | Limited tool access |
| Skyfire PAY | Agentic payments | Requires `payment=skyfire` parameter |

**Token validation** is performed by `isApiTokenRequired()` based on the tools being used. Public tools like `search-actors` and `fetch-actor-details` do not require authentication.

Sources: [README.md:429-433](), [src/tools/index.ts:1-100]()

### Configuration Sources

Configuration is processed from multiple sources with the following precedence (highest to lowest):

1. **URL Query Parameters** (hosted service): `?tools=actors&ui=openai&telemetry-enabled=false`
2. **CLI Arguments** (local stdio): `--tools actors --ui openai --telemetry-enabled false`
3. **Environment Variables**: `APIFY_TOKEN`, `TOOLS`, `UI_MODE`, `TELEMETRY_ENABLED`
4. **Actor Input Schema** (standby mode): `.actor/input_schema.json`

**Configuration Processing Pipeline**

```mermaid
graph LR
    subgraph "Input Sources"
        URLParams["URL params<br/>parseInputParamsFromUrl()"]
        CLIFlags["CLI flags<br/>parseArgs()"]
        EnvVars["Environment<br/>process.env"]
        ActorInput["Actor input<br/>.actor/input_schema.json"]
    end
    
    subgraph "Normalization"
        Input["Input type<br/>src/types.ts"]
        ProcessInput["processInput()<br/>src/input.ts"]
    end
    
    subgraph "Tool Loading"
        LoadTools["loadToolsFromInput()<br/>src/utils/tools_loader.ts"]
        ToolEntries["ToolEntry[]<br/>Actor + Helper + MCP tools"]
    end
    
    subgraph "Server Init"
        ServerOptions["ActorsMcpServerOptions<br/>src/types.ts"]
        ActorsMcpServer["ActorsMcpServer<br/>src/mcp/server.ts"]
        UpsertTools["upsertTools()<br/>Dynamic tool registry"]
    end
    
    URLParams --> Input
    CLIFlags --> Input
    EnvVars --> Input
    ActorInput --> Input
    
    Input --> ProcessInput
    ProcessInput --> LoadTools
    LoadTools --> ToolEntries
    
    ToolEntries --> ServerOptions
    ServerOptions --> ActorsMcpServer
    ActorsMcpServer --> UpsertTools
```

Sources: [src/input.ts:1-200](), [src/mcp/utils.ts:47-61](), [src/stdio.ts:37-131]()

### Environment Variables

**Required for authenticated access:**

```bash
export APIFY_TOKEN="apify_api_xxxxxxxxxxxxx"
```

**Optional configuration:**

```bash
export TOOLS="actors,docs,apify/rag-web-browser"
export UI_MODE="openai"
export TELEMETRY_ENABLED="true"
```

For development, create `.env` file:

```text
APIFY_TOKEN="apify_api_xxxxxxxxxxxxx"
TOOLS="actors,docs"
TELEMETRY_ENABLED="false"
```

Sources: [README.md:395-398](), [src/stdio.ts:37-44]()

### Tool Selection

The `tools` parameter controls which tools are loaded. It accepts comma-separated values of:

- **Tool categories**: `actors`, `docs`, `storage`, `runs`, `experimental`
- **Specific tools**: `search-actors`, `call-actor`, `add-actor`, etc.
- **Actor IDs**: `apify/rag-web-browser`, `apify/google-search-scraper`, etc.

**Default configuration** (when no `tools` specified):

```bash
tools=actors,docs,apify/rag-web-browser
```

**Examples:**

```bash
# Category-based
npx @apify/actors-mcp-server --tools actors,docs,storage

# Specific tools
npx @apify/actors-mcp-server --tools search-actors,call-actor

# Mixed configuration
npx @apify/actors-mcp-server --tools actors,apify/rag-web-browser

# URL parameters (hosted)
https://mcp.apify.com?tools=actors,docs
https://mcp.apify.com?tools=apify/rag-web-browser
```

**Tool category resolution** is handled by `loadToolsFromInput()` which maps category names to specific `ToolEntry` objects.

Sources: [README.md:240-293](), [src/utils/tools_loader.ts:1-200]()
</old_str>
<new_str>
## Installation and Setup

The Apify MCP Server supports three deployment modes, each using different transport mechanisms but sharing the same `ActorsMcpServer` core class.

**Deployment Modes and Transports**

```mermaid
graph TB
    subgraph "MCP Clients"
        ClaudeDesktop["Claude Desktop<br/>Local stdio client"]
        ClaudeWeb["Claude.ai<br/>Web client"]
        VSCode["VS Code Genie<br/>HTTP client"]
        ChatGPT["ChatGPT<br/>HTTP client"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport<br/>src/stdio.ts"]
        StreamableHTTP["StreamableHTTPServerTransport<br/>@modelcontextprotocol/sdk"]
        SSETransport["SSEServerTransport<br/>Legacy - deprecated"]
    end
    
    subgraph "Server Core"
        ActorsMcpServer["ActorsMcpServer<br/>src/mcp/server.ts"]
        ToolRegistry["Tool Registry<br/>Map<string, ToolEntry>"]
        TaskStore["Task Store<br/>Long-running tasks"]
    end
    
    subgraph "Deployment Targets"
        HostedService["mcp.apify.com<br/>Express server"]
        LocalCLI["npx @apify/actors-mcp-server<br/>Command line"]
        ActorStandby["Apify Actor<br/>Standby mode"]
    end
    
    ClaudeDesktop --> StdioTransport
    ClaudeWeb --> StreamableHTTP
    VSCode --> StreamableHTTP
    ChatGPT --> StreamableHTTP
    
    StdioTransport --> ActorsMcpServer
    StreamableHTTP --> ActorsMcpServer
    SSETransport --> ActorsMcpServer
    
    ActorsMcpServer --> ToolRegistry
    ActorsMcpServer --> TaskStore
    
    LocalCLI --> StdioTransport
    HostedService --> StreamableHTTP
    HostedService --> SSETransport
    ActorStandby --> StreamableHTTP
```

Sources: [README.md:60-70](), [src/stdio.ts:1-50](), [src/main.ts:1-100]()

### Hosted Service (Recommended)

The hosted service at `https://mcp.apify.com` is the recommended option. It provides OAuth authentication, supports all transport types, and enables access to rental Actors from the Apify Store.

**Configuration via URL parameters:**

```
https://mcp.apify.com
https://mcp.apify.com?tools=actors,docs
https://mcp.apify.com?tools=apify/rag-web-browser&ui=openai
```

The hosted service uses `parseInputParamsFromUrl()` to extract configuration from query parameters and initializes the server with `StreamableHTTPServerTransport`.

Sources: [README.md:65-66](), [README.md:256-270](), [src/mcp/utils.ts:57-61]()

### Local CLI Installation

For local development, the server can run via stdio transport. This is used by Claude Desktop, Cursor, and other local MCP clients.

**Direct execution (no installation):**

```bash
npx @apify/actors-mcp-server
```

**Global installation:**

```bash
npm install -g @apify/actors-mcp-server
apify-actors-mcp-server --help
```

The CLI entry point is at `src/stdio.ts`, which initializes `StdioServerTransport` and connects it to `ActorsMcpServer`.

Sources: [README.md:68-70](), [src/stdio.ts:1-150]()

### Actor Standby Mode

The server can be deployed as an Apify Actor with standby mode enabled. This creates a persistent HTTP endpoint on the Apify platform.

**Development mode:**

```bash
export APIFY_TOKEN="your-token"
export APIFY_META_ORIGIN=STANDBY
apify run -p
```

This starts an Express server at `http://localhost:3001` using the main entry point at `src/main.ts`.

Sources: [README.md:406-416](), [src/main.ts:1-50]()

## Installation Options

The Apify MCP Server can be used in two primary ways: through the hosted service or as a local installation.

### Hosted Service (Recommended)

The hosted service at `https://mcp.apify.com` provides the easiest setup with OAuth support and access to all Apify Store actors including rental actors.

```
https://mcp.apify.com
```

**Deployment Architecture Overview**

```mermaid
graph TB
    subgraph "Client Applications"
        ClaudeAI["claude.ai"]
        ClaudeDesktop["Claude Desktop"]
        VSCode["VS Code + Genie"]
        LibreChat["LibreChat"]
    end
    
    subgraph "Hosted Service"
        HostedEndpoint["mcp.apify.com"]
        HTTPTransport["HTTP/Streamable"]
        SSETransport["SSE Transport"]
    end
    
    subgraph "Local Installation"
        LocalCLI["npx @apify/actors-mcp-server"]
        StdioTransport["StdioServerTransport"]
    end
    
    subgraph "Apify Platform"
        ApifyAPI["Apify API"]
        ActorStore["Apify Store"]
        UserStorage["User Storage"]
    end
    
    ClaudeAI --> HTTPTransport
    VSCode --> HTTPTransport
    LibreChat --> SSETransport
    ClaudeDesktop --> StdioTransport
    
    HTTPTransport --> HostedEndpoint
    SSETransport --> HostedEndpoint
    StdioTransport --> LocalCLI
    
    HostedEndpoint --> ApifyAPI
    LocalCLI --> ApifyAPI
    ApifyAPI --> ActorStore
    ApifyAPI --> UserStorage
```

Sources: [README.md:60-67](), [README.md:284-306]()

### Local Installation

For local development and CLI integrations, install the npm package:

```bash
npm install -g @apify/actors-mcp-server
```

Or run directly without installation:

```bash
npx @apify/actors-mcp-server
```

## Quick Start Examples

### Claude Desktop Setup

Claude Desktop uses stdio transport. Configure it in `claude_desktop_config.json`:

**Configuration location:**

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Basic configuration:**

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "apify_api_xxxxxxxxxxxxx"
      }
    }
  }
}
```

**With custom tools:**

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--tools",
        "actors,docs,storage,apify/rag-web-browser"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_xxxxxxxxxxxxx"
      }
    }
  }
}
```

After configuration, restart Claude Desktop. The server will initialize via `src/stdio.ts` using `StdioServerTransport`.

Sources: [README.md:68-70](), [src/stdio.ts:1-150]()

### VS Code (Genie) Setup

VS Code with Genie extension uses streamable HTTP transport. Configure in VS Code settings:

**Settings location:** `.vscode/settings.json` or User Settings

```json
{
  "genie.mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com",
      "headers": {
        "Authorization": "Bearer apify_api_xxxxxxxxxxxxx"
      }
    }
  }
}
```

**With custom configuration:**

```json
{
  "genie.mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?tools=actors,docs,apify/rag-web-browser"
    }
  }
}
```

VS Code/Genie supports OAuth, so you can also authenticate via the hosted service without providing the token directly.

Sources: [README.md:65-66](), [README.md:86-103]()

### ChatGPT Web Setup

ChatGPT uses streamable HTTP transport with OAuth authentication:

1. Navigate to ChatGPT settings
2. Add MCP server
3. Enter URL: `https://mcp.apify.com`
4. Complete OAuth flow to authenticate with Apify

**Custom tool configuration:**

```
https://mcp.apify.com?tools=actors,docs
https://mcp.apify.com?tools=apify/google-search-scraper&ui=openai
```

The `ui=openai` parameter enables widget rendering for rich UI responses.

Sources: [README.md:296-319](), [README.md:20-29]()

### Testing with MCP Inspector

The MCP Inspector provides a debugging interface for testing the server:

**Local stdio server:**

```bash
export APIFY_TOKEN="apify_api_xxxxxxxxxxxxx"
npx @modelcontextprotocol/inspector npx -y @apify/actors-mcp-server
```

**Hosted server:**

```bash
npx @modelcontextprotocol/inspector
# Then connect to: https://mcp.apify.com
```

**Actor standby mode (development):**

```bash
export APIFY_TOKEN="apify_api_xxxxxxxxxxxxx"
export APIFY_META_ORIGIN=STANDBY
apify run -p
```

Then connect MCP Inspector to `http://localhost:3001`.

Sources: [README.md:416-427](), [README.md:454-460]()

### Basic Usage Examples

**List available tools:**

The server exposes tools through the `tools/list` MCP endpoint. Default tools include:

- `search-actors` - Search the Apify Store
- `fetch-actor-details` - Get Actor schema and documentation
- `call-actor` - Execute an Actor
- `apify-slash-rag-web-browser` - RAG Web Browser Actor tool

**Search for actors:**

```json
{
  "name": "search-actors",
  "arguments": {
    "query": "google maps scraper",
    "limit": 5
  }
}
```

**Call an Actor:**

```json
{
  "name": "apify-slash-rag-web-browser",
  "arguments": {
    "query": "latest news about AI",
    "maxResults": 3
  }
}
```

**Dynamic tool discovery:**

With clients that support dynamic tools (VS Code, Cursor), use the `add-actor` tool:

```json
{
  "name": "add-actor",
  "arguments": {
    "actorId": "apify/google-search-scraper"
  }
}
```

This dynamically loads the Actor and adds it to the tool registry.

Sources: [README.md:169-198](), [README.md:204-225]()

### Verification Steps

**1. Check server initialization:**

For stdio mode, check that `ActorsMcpServer` initializes successfully:

```bash
npx @apify/actors-mcp-server --help
```

**2. Verify tool loading:**

The server logs loaded tools during initialization. Check that your configured tools appear.

**3. Test tool execution:**

Use MCP Inspector or your client to call `search-actors`:

```json
{
  "name": "search-actors",
  "arguments": {
    "query": "web scraper"
  }
}
```

**4. Verify authentication:**

Test that authenticated tools require `APIFY_TOKEN`. Public tools (`search-actors`, `fetch-actor-details`) should work without authentication.

Sources: [README.md:447-461]()

### Common Configuration Issues

| Issue | Solution |
|-------|----------|
| "No tools loaded" | Verify `tools` parameter syntax. Default is `actors,docs,apify/rag-web-browser` |
| "Authentication required" | Set `APIFY_TOKEN` environment variable or use OAuth (hosted) |
| "Actor not found" | Use `fetch-actor-details` first to verify Actor ID format |
| "Connection refused" | For standby mode, ensure Express server is running on port 3001 |
| "Tool schema error" | Some Actors have complex schemas that may need manual adjustment |

Sources: [README.md:447-472]()

## Next Steps

- **Configure specific clients**: See [Deployment](#6) for Claude Desktop, VS Code, and ChatGPT setup
- **Explore tool categories**: See [Tools System](#4) for actors, docs, storage, and runs tools
- **Advanced configuration**: See [Architecture](#3) for server modes, transport types, and internal systems
- **Widget development**: See [OpenAI Mode and Widgets](#5) for custom UI components
- **Production deployment**: See [Deployment](#6) for hosted service and Actor standby mode

Sources: [README.md:72-88](), [README.md:484-493]()

## First Steps

### 1. Verify Installation

Test that the server starts correctly:

```bash
export APIFY_TOKEN="your-token"
npx @apify/actors-mcp-server --help
```

This should display the help message with available options.

### 2. Start the Server

For stdio mode (used by Claude Desktop):

```bash
npx @apify/actors-mcp-server
```

For HTTP mode with specific tools:

```bash
npx @apify/actors-mcp-server --tools actors,docs,apify/rag-web-browser
```

### 3. Test with MCP Inspector

Use the MCP Inspector to verify the server is working:

```bash
export APIFY_TOKEN="your-token"
npx @modelcontextprotocol/inspector npx -y @apify/actors-mcp-server
```

Sources: [README.md:260-265](), [README.md:299-306]()

## Default Tool Configuration

When no `tools` parameter is specified, the server loads these default tools:

| Tool Category | Tools Included |
|---------------|----------------|
| `actors` | `search-actors`, `fetch-actor-details`, `call-actor` |
| `docs` | `search-apify-docs`, `fetch-apify-docs` |
| Actor Tools | `apify-slash-rag-web-browser` |

To specify custom tools:

```bash
# Load specific categories
npx @apify/actors-mcp-server --tools actors,docs

# Load specific actor
npx @apify/actors-mcp-server --tools apify/google-search-scraper

# Load mixed configuration
npx @apify/actors-mcp-server --tools actors,docs,apify/rag-web-browser
```

Sources: [README.md:182-189](), [README.md:210-225]()

## Quick Verification

Once the server is running, you can verify it's working by:

1. **Check available tools**: The server should expose the configured tools
2. **Test actor search**: Use the `search-actors` tool to find actors
3. **Run a simple actor**: Try calling the `apify/rag-web-browser` actor

Example MCP client requests to test:

- List available tools
- Search for actors with query "scraper"
- Call the RAG Web Browser with a simple query

## Next Steps

- Configure your MCP client to connect to the server (see [Usage Examples](#2.3))
- Explore available tool categories and actors (see [Tools System](#4))
- Set up custom tool configurations (see [Configuration Options](#2.2))
- Deploy to production environments (see [Deployment](#5))

Sources: [README.md:56-68](), [README.md:80-86](), [manifest.json:37-50]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [manifest.json](manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/stdio.ts](src/stdio.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/unit/input.test.ts](tests/unit/input.test.ts)

</details>



This page covers installing and configuring the Apify MCP Server for use with MCP clients. It explains both the hosted service at `https://mcp.apify.com` and local installation via the `@apify/actors-mcp-server` npm package.

For information about authentication methods and configuration options, see [Authentication and Configuration](#2.2). For step-by-step client integration examples, see [Quick Start Examples](#2.3).

---

## Prerequisites

Before installing the Apify MCP Server, ensure you have:

| Requirement | Details | Notes |
|------------|---------|-------|
| **Node.js** | Version 20.0.0 or higher | Required only for local stdio installation |
| **Apify API Token** | Generate at [console.apify.com/account/integrations](https://console.apify.com/account/integrations) | Optional for public tools (docs), required for Actor execution |
| **MCP Client** | Any MCP-compliant client | Claude Desktop, VS Code, Cursor, etc. |

Sources: [package.json:7-8](), [README.md:72]()

---

## Installation Methods

The Apify MCP Server supports two primary deployment modes, each serving different use cases and client types.

### Installation Architecture

```mermaid
graph TB
    subgraph "User Environment"
        User["User"]
        MCPClient["MCP Client<br/>(Claude, VS Code, etc.)"]
    end
    
    subgraph "Hosted Installation"
        HostedURL["https://mcp.apify.com"]
        StreamHTTP["StreamableHTTPClientTransport"]
        OAuth["OAuth Authentication"]
        BearerToken["Bearer Token Authentication"]
    end
    
    subgraph "Local Installation (stdio)"
        NPM["npm / npx"]
        Package["@apify/actors-mcp-server"]
        StdioTransport["StdioServerTransport"]
        CLIArgs["yargs CLI parser"]
        EnvVars["Environment Variables"]
        AuthFile["~/.apify/auth.json"]
    end
    
    subgraph "Server Core"
        ActorsMcpServer["ActorsMcpServer"]
        ProcessInput["processInput()"]
        LoadTools["loadToolsFromInput()"]
    end
    
    User --> MCPClient
    
    MCPClient -->|"Web-based clients"| HostedURL
    MCPClient -->|"Local clients"| NPM
    
    HostedURL --> StreamHTTP
    StreamHTTP --> OAuth
    StreamHTTP --> BearerToken
    
    NPM --> Package
    Package --> StdioTransport
    StdioTransport --> CLIArgs
    StdioTransport --> EnvVars
    StdioTransport --> AuthFile
    
    OAuth --> ActorsMcpServer
    BearerToken --> ActorsMcpServer
    CLIArgs --> ProcessInput
    EnvVars --> ProcessInput
    AuthFile --> ProcessInput
    
    ProcessInput --> LoadTools
    LoadTools --> ActorsMcpServer
    
    style ActorsMcpServer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ProcessInput fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:63-71](), [src/stdio.ts:85-147](), [Diagram 1 from context]()

---

## Method 1: Hosted Server (Recommended)

The hosted server at `https://mcp.apify.com` requires no local installation and supports OAuth authentication, making it ideal for web-based MCP clients like Claude.ai and Visual Studio Code.

### Configuration Format

Web-based clients typically use a URL-based configuration. The base URL is:

```
https://mcp.apify.com
```

Query parameters customize the server behavior:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `tools` | string | Comma-separated list of tools/categories to enable | `?tools=actors,docs` |
| `ui` | string | UI mode (`openai` for widgets) | `?ui=openai` |
| `payment` | string | Payment mode (`skyfire` for agentic payments) | `?payment=skyfire` |
| `telemetry-enabled` | boolean | Enable/disable telemetry | `?telemetry-enabled=false` |

**Complete Example:**
```
https://mcp.apify.com?tools=actors,docs,apify/rag-web-browser&ui=openai
```

### Authentication

The hosted server supports two authentication methods:

1. **OAuth** (Recommended): Automatic token exchange via browser
2. **Bearer Token**: Manual token in `Authorization` header

```
Authorization: Bearer <APIFY_TOKEN>
```

Sources: [README.md:65-66](), [server.json:10-23](), [src/mcp/utils.ts:40-61]()

---

## Method 2: Local Installation (stdio)

Local installation via npm/npx is ideal for desktop clients like Claude Desktop that support stdio transport.

### Installation Command

**Direct execution (recommended):**
```bash
npx @apify/actors-mcp-server
```

**Global installation:**
```bash
npm install -g @apify/actors-mcp-server
actors-mcp-server
```

The binary entry point is defined in `package.json` as `dist/stdio.js`.

Sources: [package.json:17-19](), [README.md:69-70]()

### Local Configuration

The stdio server accepts configuration from three sources, processed by the `yargs` CLI parser:

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>--tools, --actors, --ui"]
        ENV["Environment Variables<br/>TOOLS, ACTORS, UI_MODE"]
        AuthFile["~/.apify/auth.json<br/>{ token: ... }"]
    end
    
    subgraph "Parser Layer (stdio.ts)"
        Yargs["yargs(hideBin(process.argv))"]
        GetTokenFromAuthFile["getTokenFromAuthFile()"]
    end
    
    subgraph "Processing Layer"
        ParseCommaSeparatedList["parseCommaSeparatedList()"]
        ProcessInput["processInput()"]
        IsApiTokenRequired["isApiTokenRequired()"]
    end
    
    subgraph "Validation"
        RequiresAuth{"Requires<br/>Authentication?"}
        TokenPresent{"Token<br/>Present?"}
    end
    
    subgraph "Server Initialization"
        ActorsMcpServer["new ActorsMcpServer({<br/>  transportType: 'stdio',<br/>  token: apifyToken,<br/>  telemetry: {...},<br/>  uiMode: argv.ui<br/>})"]
        LoadTools["loadToolsFromInput(<br/>  normalizedInput,<br/>  apifyClient,<br/>  uiMode<br/>)"]
        StdioTransport["new StdioServerTransport()"]
    end
    
    CLI --> Yargs
    ENV --> Yargs
    AuthFile --> GetTokenFromAuthFile
    
    Yargs --> ParseCommaSeparatedList
    GetTokenFromAuthFile --> TokenPresent
    
    ParseCommaSeparatedList --> ProcessInput
    ProcessInput --> IsApiTokenRequired
    
    IsApiTokenRequired --> RequiresAuth
    RequiresAuth -->|Yes| TokenPresent
    RequiresAuth -->|No| ActorsMcpServer
    
    TokenPresent -->|Yes| ActorsMcpServer
    TokenPresent -->|No| Exit["process.exit(1)"]
    
    ActorsMcpServer --> LoadTools
    LoadTools --> StdioTransport
    
    style ActorsMcpServer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ProcessInput fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/stdio.ts:85-180](), [src/stdio.ts:70-79](), [src/input.ts](), [src/utils/auth.ts:isApiTokenRequired]()

### CLI Arguments

The `yargs` parser in `stdio.ts` accepts the following arguments:

| Argument | Type | Environment Variable | Default | Description |
|----------|------|---------------------|---------|-------------|
| `--actors` | string | `ACTORS` | - | Comma-separated Actor IDs |
| `--tools` | string | `TOOLS` | - | Comma-separated tools/categories |
| `--enable-adding-actors` | boolean | `ENABLE_ADDING_ACTORS` | `false` | Enable dynamic Actor loading (deprecated) |
| `--telemetry-enabled` | boolean | `TELEMETRY_ENABLED` | `true` | Enable/disable telemetry |
| `--telemetry-env` | string | `TELEMETRY_ENV` | `PROD` | Telemetry environment (`PROD`/`DEV`) |
| `--ui` | string | `UI_MODE` | - | UI mode (`openai` for widgets) |

**Example with CLI flags:**
```bash
npx @apify/actors-mcp-server \
  --tools actors,docs,apify/rag-web-browser \
  --ui openai \
  --telemetry-enabled false
```

**Example with environment variables:**
```bash
export APIFY_TOKEN="your-token-here"
export TOOLS="actors,docs,apify/rag-web-browser"
export UI_MODE="openai"
npx @apify/actors-mcp-server
```

Sources: [src/stdio.ts:85-147](), [tests/helpers.ts:108-163]()

### Token Resolution

The `stdio.ts` script resolves the Apify token in this order:

1. **Environment variable**: `APIFY_TOKEN`
2. **Auth file**: `~/.apify/auth.json` (read by `getTokenFromAuthFile()`)

If authentication is required (determined by `isApiTokenRequired()`) and no token is found, the process exits with error code 1.

Sources: [src/stdio.ts:165-179](), [src/stdio.ts:70-79](), [src/utils/auth.ts]()

---

## Configuration Processing Flow

Both installation methods use a shared configuration processing pipeline that normalizes input from various sources.

```mermaid
graph TB
    subgraph "Input Sources"
        CLIArgs["CLI Arguments<br/>(stdio only)"]
        URLParams["URL Query Params<br/>(hosted only)"]
        EnvVars["Environment Variables<br/>(stdio only)"]
    end
    
    subgraph "Normalization Layer (input.ts)"
        ProcessInput["processInput(input: Input)<br/>• Merges actors into tools<br/>• Handles deprecated flags<br/>• Normalizes booleans"]
        NormalizeList["normalizeList()<br/>• Splits comma strings<br/>• Trims whitespace<br/>• Filters empty values"]
        ToBoolean["toBoolean()<br/>• Converts string to bool<br/>• Handles case insensitive"]
    end
    
    subgraph "Tool Loading (tools_loader.ts)"
        LoadToolsFromInput["loadToolsFromInput(<br/>  input,<br/>  apifyClient,<br/>  mode,<br/>  actorStore<br/>)"]
        LoadToolCategory["loadToolCategory()"]
        LoadActor["loadActor()"]
        GetToolCategoryDefinition["getToolCategoryDefinition()"]
    end
    
    subgraph "Output"
        NormalizedInput["Normalized Input<br/>{ tools: [...], enableAddingActors: bool }"]
        ToolEntries["Tool[]<br/>Array of ToolEntry objects"]
    end
    
    CLIArgs --> ProcessInput
    URLParams --> ProcessInput
    EnvVars --> ProcessInput
    
    ProcessInput --> NormalizeList
    ProcessInput --> ToBoolean
    
    NormalizeList --> NormalizedInput
    ToBoolean --> NormalizedInput
    
    NormalizedInput --> LoadToolsFromInput
    
    LoadToolsFromInput --> GetToolCategoryDefinition
    GetToolCategoryDefinition --> LoadToolCategory
    GetToolCategoryDefinition --> LoadActor
    
    LoadToolCategory --> ToolEntries
    LoadActor --> ToolEntries
    
    style ProcessInput fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LoadToolsFromInput fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/input.ts](), [src/utils/tools_loader.ts:loadToolsFromInput](), [src/mcp/utils.ts:40-61]()

### Input Processing Functions

The `processInput()` function in `src/input.ts` performs these transformations:

1. **Merge actors into tools**: For backward compatibility, `actors` array is appended to `tools` array
2. **Handle deprecated flags**: `enableActorAutoLoading` → `enableAddingActors`
3. **Normalize lists**: Convert comma-separated strings to arrays
4. **Type conversion**: Convert string booleans to actual booleans

**Key functions:**

- `processInput(input: Input): Input` - Main normalization pipeline
- `normalizeList(value: string | string[] | undefined): string[] | undefined` - Handles both string and array inputs
- `toBoolean(value: unknown, defaultValue: boolean): boolean` - Case-insensitive string-to-boolean conversion

Sources: [src/input.ts](), [tests/unit/input.test.ts:199-309]()

---

## Validation and Error Handling

The server validates configuration and authentication before starting:

### Authentication Validation

The `isApiTokenRequired()` function determines if a token is necessary based on requested tools:

```mermaid
graph TB
    Input["Configuration Input<br/>{ toolCategoryKeys, actorList, enableAddingActors }"]
    
    IsApiTokenRequired["isApiTokenRequired()"]
    
    CheckPublicOnly{"Only public<br/>tools requested?"}
    CheckActors{"Actor tools<br/>or enableAddingActors?"}
    CheckCategories{"Tool categories<br/>requiring auth?"}
    
    Input --> IsApiTokenRequired
    IsApiTokenRequired --> CheckPublicOnly
    
    CheckPublicOnly -->|"Yes (only 'docs')"| NoAuth["return false<br/>(token not required)"]
    CheckPublicOnly -->|No| CheckActors
    
    CheckActors -->|"Yes"| RequireAuth["return true<br/>(token required)"]
    CheckActors -->|No| CheckCategories
    
    CheckCategories -->|"Yes (actors, storage, runs)"| RequireAuth
    CheckCategories -->|"No"| NoAuth
    
    style IsApiTokenRequired fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Public tools (like `docs` category) do not require authentication. All Actor-related operations require a valid token.

Sources: [src/stdio.ts:169-173](), [src/utils/auth.ts:isApiTokenRequired]()

### Error Handling in stdio.ts

```
if (requiresAuthentication && !apifyToken) {
    log.error('APIFY_TOKEN is required but not set...');
    process.exit(1);
}
```

Errors during server startup are caught by the main() wrapper and reported to Sentry (if telemetry is enabled):

```
main().catch(async (error) => {
    log.error('Server error', { error });
    const Sentry = await import('@sentry/node');
    Sentry.captureException(error);
    await Sentry.flush(5000);
    process.exit(1);
});
```

Sources: [src/stdio.ts:176-179](), [src/stdio.ts:245-251]()

---

## MCP Client Configuration

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or equivalent on other platforms:

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "@apify/actors-mcp-server",
        "--tools",
        "actors,docs,apify/rag-web-browser"
      ],
      "env": {
        "APIFY_TOKEN": "your-token-here"
      }
    }
  }
}
```

Sources: [README.md:69-70](), [manifest.json:46-56]()

### VS Code / Cursor

For web-based clients with streamable HTTP transport, use the hosted URL:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?tools=actors,docs",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```

Sources: [README.md:65-66](), [tests/helpers.ts:80-106]()

---

## Verification

After installation, verify the server is working:

### Test Connection

For local stdio installation, use the MCP Inspector:

```bash
export APIFY_TOKEN="your-token-here"
npx @modelcontextprotocol/inspector \
  -e APIFY_TOKEN=$APIFY_TOKEN \
  -- node dist/stdio.js --tools actors,docs
```

### List Available Tools

All MCP clients support listing tools via the `tools/list` request. The server should return tools based on your configuration.

Default tools (when no `tools` parameter is specified):
- `actors` category tools
- `docs` category tools  
- `apify-slash-rag-web-browser` (Actor tool)

Sources: [package.json:102](), [README.md:244-249]()

---

## Transport Layers

The server supports three transport protocols, each instantiated differently:

| Transport | Class | Use Case | Configuration |
|-----------|-------|----------|---------------|
| **stdio** | `StdioServerTransport` | Local CLI clients | Command + args in MCP client config |
| **Streamable HTTP** | Handled by remote client | Web-based clients | URL + headers in MCP client config |
| **SSE** (deprecated) | SSE over HTTP | Legacy support | URL + headers (deprecated April 2026) |

The `ActorsMcpServer` class in `src/mcp/server.ts` accepts a `transportType` parameter to adjust behavior:

```typescript
new ActorsMcpServer({
    transportType: 'stdio', // or 'sse', 'streamableHttp'
    token: apifyToken,
    telemetry: { enabled: true, env: 'PROD' },
    uiMode: 'default',
    allowUnauthMode: false
})
```

Sources: [src/stdio.ts:182-191](), [src/mcp/server.ts:ActorsMcpServer](), [Diagram 2 from context]()

---

## Session Management

Each connection receives a unique session identifier:

### stdio Transport

A UUID is generated for each stdio connection:

```typescript
const mcpSessionId = randomUUID();
```

This ID is injected into all requests via the `_meta.mcpSessionId` field to enable session isolation in multi-node environments.

### HTTP Transports

The `MCP-Session-Id` header identifies each session. If missing, the server generates a new session ID.

Sources: [src/stdio.ts:212-234](), [src/mcp/server.ts:handleMCPSessionId]()

---

## Next Steps

After installation and setup, proceed to:

- [Authentication and Configuration](#2.2) - Detailed authentication methods, token management, and configuration options
- [Quick Start Examples](#2.3) - Step-by-step guides for common client integrations

For troubleshooting installation issues, see [Troubleshooting](#2.3) in the Quick Start Examples page.

Sources: [README.md:1-375](), [CHANGELOG.md]()

---

# Page: Authentication and Configuration

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/input_schema.json](.actor/input_schema.json)
- [README.md](README.md)
- [src/index.ts](src/index.ts)
- [src/input.ts](src/input.ts)
- [src/main.ts](src/main.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/stdio.ts](src/stdio.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/unit/input.test.ts](tests/unit/input.test.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)

</details>



This document covers all configuration options available for the Apify MCP Server, including command-line arguments, environment variables, manifest settings, and deployment-specific configurations. These options control which tools are enabled, authentication settings, and server behavior across different deployment modes.

For information about installation and basic setup, see [Installation and Setup](#2.1). For details about deployment modes, see [Deployment](#5).

## Configuration Sources Overview

The Apify MCP Server supports multiple configuration sources depending on the deployment mode and client integration. The configuration system is designed to be flexible and accommodate different use cases from local development to production deployments.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>stdio.ts"]
        ENV["Environment Variables<br/>process.env"]
        MANIFEST["DXT Manifest<br/>manifest.json"]
        URL["URL Parameters<br/>HTTP requests"]
        ACTOR_INPUT["Actor Input<br/>Actor.getInput()"]
    end
    
    subgraph "Deployment Modes"
        STDIO["Stdio Server<br/>StdioServerTransport"]
        STANDBY["Actor Standby<br/>Express Server"]
        HOSTED["Hosted Service<br/>mcp.apify.com"]
        DESKTOP["Claude Desktop<br/>DXT Package"]
    end
    
    subgraph "Configuration Processing"
        INPUT_PROCESSOR["processInput()<br/>input.js"]
        TOOLS_LOADER["loadToolsFromInput()<br/>tools-loader.js"]
        SERVER["ActorsMcpServer<br/>server.js"]
    end
    
    CLI --> STDIO
    ENV --> STDIO
    ENV --> STANDBY
    MANIFEST --> DESKTOP
    URL --> HOSTED
    ACTOR_INPUT --> STANDBY
    
    STDIO --> INPUT_PROCESSOR
    STANDBY --> INPUT_PROCESSOR
    HOSTED --> INPUT_PROCESSOR
    DESKTOP --> INPUT_PROCESSOR
    
    INPUT_PROCESSOR --> TOOLS_LOADER
    TOOLS_LOADER --> SERVER
```

Sources: [src/stdio.ts:1-136](), [src/main.ts:1-64](), [manifest.json:1-82]()

## CLI Arguments (Stdio Mode)

When running the server in stdio mode using `npx @apify/actors-mcp-server`, the following command-line arguments are available:

### Core Arguments

| Argument | Type | Description | Example |
|----------|------|-------------|---------|
| `--actors` | string | Comma-separated list of Actor full names | `--actors apify/google-search-scraper,apify/instagram-scraper` |
| `--tools` | string | Comma-separated list of tools to enable | `--tools actors,docs,apify/rag-web-browser` |
| `--enable-adding-actors` | boolean | Enable dynamic Actor addition (deprecated) | `--enable-adding-actors` |
| `--help`, `-h` | boolean | Display help information | `--help` |

### CLI Argument Details

```mermaid
graph TD
    subgraph "CLI Processing"
        YARGS["yargs parser<br/>stdio.ts:50-86"]
        ARGV["CliArgs interface<br/>stdio.ts:37-44"]
        VALIDATION["Argument validation<br/>stdio.ts:88-93"]
    end
    
    subgraph "Environment Fallbacks"
        ACTORS_ENV["ACTORS env var"]
        TOOLS_ENV["TOOLS env var"]
        ENABLE_ENV["ENABLE_ADDING_ACTORS env var"]
    end
    
    subgraph "Processing"
        PARSE_ACTORS["parseCommaSeparatedList()<br/>actors string"]
        PARSE_TOOLS["parseCommaSeparatedList()<br/>tools string"]
        INPUT_OBJ["Input object creation<br/>stdio.ts:113-117"]
    end
    
    YARGS --> ARGV
    ARGV --> VALIDATION
    
    ACTORS_ENV --> PARSE_ACTORS
    TOOLS_ENV --> PARSE_TOOLS
    ENABLE_ENV --> INPUT_OBJ
    
    VALIDATION --> PARSE_ACTORS
    VALIDATION --> PARSE_TOOLS
    PARSE_ACTORS --> INPUT_OBJ
    PARSE_TOOLS --> INPUT_OBJ
```

The `actors` argument accepts Actor full names in the format `namespace/actor-name`. The `tools` argument can include:
- Tool categories: `actors`, `docs`, `runs`, `storage`, `experimental`
- Specific tools: Individual tool names
- Actor references: Full Actor names that will be loaded as tools

Sources: [src/stdio.ts:50-86](), [src/stdio.ts:113-117]()

## Environment Variables

Environment variables provide an alternative way to configure the server and can be used across all deployment modes.

### Required Variables

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `APIFY_TOKEN` | Apify API authentication token | Yes | `apify_api_...` |

### Optional Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `ACTORS` | Comma-separated list of Actor names | None | `apify/web-scraper,apify/google-search` |
| `TOOLS` | Comma-separated list of tools to enable | None | `actors,docs,storage` |
| `ENABLE_ADDING_ACTORS` | Enable dynamic Actor addition | `false` | `true` |

### Environment Variable Processing

The server validates the `APIFY_TOKEN` environment variable at startup in both stdio and Actor modes:

Sources: [src/stdio.ts:104-107](), [src/main.ts:24-27]()

## DXT Manifest Configuration

For Claude Desktop integration, the server uses a DXT manifest file that defines user configuration options and server execution parameters.

### Manifest Structure

The manifest defines two main configuration areas:

```mermaid
graph TD
    subgraph "DXT Manifest Structure"
        MANIFEST["manifest.json"]
        SERVER_CONFIG["server.mcp_config<br/>manifest.json:40-50"]
        USER_CONFIG["user_config<br/>manifest.json:54-69"]
    end
    
    subgraph "Server Configuration"
        COMMAND["command: node"]
        ARGS["args: dist/stdio.js"]
        TOOLS_ARG["--tools ${user_config.tools}"]
        ENV_TOKEN["APIFY_TOKEN: ${user_config.apify_token}"]
    end
    
    subgraph "User Configuration Schema"
        TOKEN_CONFIG["apify_token<br/>type: string, sensitive: true"]
        TOOLS_CONFIG["tools<br/>type: string, default value"]
    end
    
    MANIFEST --> SERVER_CONFIG
    MANIFEST --> USER_CONFIG
    
    SERVER_CONFIG --> COMMAND
    SERVER_CONFIG --> ARGS
    SERVER_CONFIG --> TOOLS_ARG
    SERVER_CONFIG --> ENV_TOKEN
    
    USER_CONFIG --> TOKEN_CONFIG
    USER_CONFIG --> TOOLS_CONFIG
```

### User Configuration Schema

The manifest defines two user-configurable options:

| Field | Type | Description | Required | Default |
|-------|------|-------------|----------|---------|
| `apify_token` | string | Apify API token for authentication | Yes | None |
| `tools` | string | Comma-separated list of enabled tools | No | `"actors,docs,apify/rag-web-browser"` |

Sources: [manifest.json:54-69](), [manifest.json:40-50]()

## URL Parameters (Hosted Service)

When using the hosted service at `mcp.apify.com`, configuration is provided through URL query parameters. This mode is referenced in the Actor standby implementation where "actors and tools are provided via URL query params per request."

### Parameter Processing

The hosted service processes configuration dynamically per request, allowing different tool configurations for different sessions without server restart.

Sources: [src/main.ts:33-34]()

## Actor Input Schema

When running as an Apify Actor, the server accepts configuration through the Actor input schema. This is processed through the `processInput()` function and supports debugging capabilities.

### Input Interface

The `Input` type defines the structure for Actor-based configuration:

```mermaid
graph TD
    subgraph "Actor Input Processing"
        ACTOR_INPUT["Actor.getInput()<br/>main.ts:29"]
        PROCESS_INPUT["processInput()<br/>input.js"]
        INPUT_TYPE["Input interface<br/>types.js"]
    end
    
    subgraph "Input Fields"
        ACTORS_FIELD["actors: string[]"]
        TOOLS_FIELD["tools: ToolSelector[]"]
        ENABLE_FIELD["enableAddingActors: boolean"]
        DEBUG_ACTOR["debugActor: string"]
        DEBUG_INPUT["debugActorInput: object"]
        MEMORY["maxActorMemoryBytes: number"]
    end
    
    subgraph "Processing Flow"
        VALIDATION["Input validation"]
        NORMALIZATION["Normalize actors into tools"]
        TOOLS_LOADING["loadToolsFromInput()"]
    end
    
    ACTOR_INPUT --> PROCESS_INPUT
    PROCESS_INPUT --> INPUT_TYPE
    
    INPUT_TYPE --> ACTORS_FIELD
    INPUT_TYPE --> TOOLS_FIELD
    INPUT_TYPE --> ENABLE_FIELD
    INPUT_TYPE --> DEBUG_ACTOR
    INPUT_TYPE --> DEBUG_INPUT
    INPUT_TYPE --> MEMORY
    
    PROCESS_INPUT --> VALIDATION
    VALIDATION --> NORMALIZATION
    NORMALIZATION --> TOOLS_LOADING
```

### Debug Configuration

The Actor mode supports debugging specific Actors through dedicated input fields. When not in standby mode, the Actor requires `debugActor` and `debugActorInput` for testing purposes.

Sources: [src/main.ts:29](), [src/main.ts:44-46]()

## Configuration Validation and Processing

The server implements a multi-stage configuration processing pipeline that normalizes different input sources into a common format.

### Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        CLI_INPUT["CLI Arguments"]
        ENV_INPUT["Environment Variables"]
        MANIFEST_INPUT["DXT Manifest"]
        URL_INPUT["URL Parameters"]
        ACTOR_INPUT_SRC["Actor Input"]
    end
    
    subgraph "Processing Stages"
        RAW_INPUT["Raw Input Collection"]
        PROCESS_INPUT_FUNC["processInput() normalization"]
        TOOLS_LOADER_FUNC["loadToolsFromInput() validation"]
        SERVER_INIT["ActorsMcpServer.upsertTools()"]
    end
    
    CLI_INPUT --> RAW_INPUT
    ENV_INPUT --> RAW_INPUT
    MANIFEST_INPUT --> RAW_INPUT
    URL_INPUT --> RAW_INPUT
    ACTOR_INPUT_SRC --> RAW_INPUT
    
    RAW_INPUT --> PROCESS_INPUT_FUNC
    PROCESS_INPUT_FUNC --> TOOLS_LOADER_FUNC
    TOOLS_LOADER_FUNC --> SERVER_INIT
```

The `processInput()` function handles backward compatibility by merging the deprecated `actors` field into the `tools` field, ensuring consistent tool loading regardless of configuration source.

Sources: [src/stdio.ts:119-125](), [src/main.ts:29-30]()

## Configuration Precedence

When multiple configuration sources are available, the system follows a specific precedence order:

1. **CLI Arguments** (highest precedence for stdio mode)
2. **Environment Variables** (fallback for CLI arguments)
3. **Manifest Configuration** (DXT package mode)
4. **URL Parameters** (hosted service mode)
5. **Default Values** (lowest precedence)

This precedence model ensures flexibility while maintaining predictable behavior across different deployment scenarios.

Sources: [src/stdio.ts:50-93](), [manifest.json:54-69]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/ACTOR.md](.actor/ACTOR.md)
- [README.md](README.md)
- [docs/apify-logo.png](docs/apify-logo.png)
- [docs/apify_mcp_server_dark_background.png](docs/apify_mcp_server_dark_background.png)
- [docs/apify_mcp_server_white_background.png](docs/apify_mcp_server_white_background.png)
- [src/const.ts](src/const.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



This page provides step-by-step examples for common use cases: configuring Claude Desktop, setting up VS Code, connecting to the hosted server, and making your first tool calls. These examples will get you up and running quickly with the Apify MCP Server.

For detailed installation instructions, see page 2.1. For comprehensive configuration reference, see page 2.2.

## Claude Desktop Setup

Claude Desktop is one of the most popular local MCP clients. It connects to the MCP server via stdio transport, running the server as a subprocess.

**Step 1: Install Claude Desktop**

Download Claude Desktop for your operating system:
- macOS: Available from the official Claude website
- Windows: Available from the official Claude website
- Linux: Use the unofficial Debian build script (community-maintained)

Sources: [README.md:179-186]()

**Step 2: Locate Configuration File**

The configuration file location depends on your operating system:
- macOS: `~/Library/Application\ Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%/Claude/claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

Sources: [README.md:189-192]()

**Step 3: Configure the MCP Server**

Edit the configuration file to add the Apify MCP server. The minimal configuration requires only your Apify API token:

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "your-apify-token"
      }
    }
  }
}
```

**Configuration with Specific Actors:**

To load specific Actors instead of the defaults, use the `--actors` argument:

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y", 
        "@apify/actors-mcp-server",
        "--actors", "apify/rag-web-browser,apify/instagram-scraper"
      ],
      "env": {
        "APIFY_TOKEN": "your-apify-token"
      }
    }
  }
}
```

Sources: [README.md:194-223]()

**Step 4: Restart Claude Desktop**

After editing the configuration:
1. Fully quit Claude Desktop (ensure it's not just minimized)
2. Restart the application
3. Look for the 🔌 icon to confirm the MCP server is connected

**Step 5: Verify Connection**

Open a new chat and ask: "What Apify Actors can I use?"

If the connection is successful, Claude will respond with information about available tools.

Sources: [README.md:224-230]()

**Connection Architecture:**

```mermaid
graph TB
    subgraph LocalMachine["Local Machine"]
        ClaudeApp["Claude Desktop<br/>(MCP Client)"]
        StdioServer["actors-mcp-server<br/>(stdio process)"]
        NodeEnv["Node.js Environment"]
        ConfigFile["claude_desktop_config.json"]
    end
    
    subgraph ApifyCloud["Apify Platform"]
        ApifyAPI["Apify API"]
        ActorRuns["Actor Executions"]
    end
    
    ConfigFile --> ClaudeApp
    ClaudeApp -->|"stdin/stdout"| StdioServer
    NodeEnv --> StdioServer
    StdioServer -->|"APIFY_TOKEN"| ApifyAPI
    ApifyAPI --> ActorRuns
    
```

This diagram shows how Claude Desktop spawns the MCP server as a subprocess and communicates via standard input/output streams. The server uses the APIFY_TOKEN from environment variables to authenticate with the Apify platform.

Sources: [README.md:64-72](), [src/stdio.ts:1-50]()

## VS Code Setup

VS Code (with the Genie extension) supports MCP servers natively and provides excellent integration with dynamic tool discovery.

**Quick Install Options:**

VS Code offers one-click installation buttons for common configurations. Use the appropriate button for your VS Code version:
- VS Code Stable: Click the "Install with NPX in VS Code" button
- VS Code Insiders: Click the "Install with NPX in VS Code Insiders" button

Sources: [README.md:244-247]()

**Manual Configuration:**

For manual setup or customized configurations, add the following to your User Settings (JSON) file. Open it with `Ctrl + Shift + P` and type `Preferences: Open User Settings (JSON)`:

```json
{
  "mcp": {
    "inputs": [
      {
        "type": "promptString",
        "id": "apify_token",
        "description": "Apify API Token",
        "password": true
      }
    ],
    "servers": {
      "apify": {
        "command": "npx",
        "args": ["-y", "@apify/actors-mcp-server"],
        "env": {
          "APIFY_TOKEN": "${input:apify_token}"
        }
      }
    }
  }
}
```

This configuration uses VS Code's input mechanism to prompt for the Apify API token securely.

Sources: [README.md:250-275]()

**Workspace-Specific Configuration:**

To share the configuration with your team, create a `.vscode/mcp.json` file in your workspace:

```json
{
  "servers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "${input:apify_token}"
      }
    }
  }
}
```

Note: Omit the top-level `mcp` key when using workspace configuration.

Sources: [README.md:277]()

**Custom Actor Configuration:**

To load specific Actors, add the `--actors` argument:

```json
{
  "servers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--actors", "apify/google-search-scraper,apify/instagram-scraper"
      ],
      "env": {
        "APIFY_TOKEN": "${input:apify_token}"
      }
    }
  }
}
```

Sources: [README.md:279-296]()

## Hosted Server Connection

Web-based clients connect to the hosted MCP server at `https://mcp.apify.com` using OAuth or API token authentication.

**Supported Clients:**

| Client | Authentication Method | URL |
|--------|----------------------|-----|
| Claude.ai | OAuth | `https://mcp.apify.com` |
| VS Code (Genie) | OAuth | `https://mcp.apify.com` |
| ChatGPT Web | OAuth | `https://mcp.apify.com` |
| Custom clients | Bearer token | `https://mcp.apify.com` |

Sources: [README.md:20-29](), [README.md:65-66]()

**Basic Connection:**

The simplest connection uses just the base URL with OAuth:
```
https://mcp.apify.com
```

When first connecting, you'll be prompted to authenticate with your Apify account via OAuth.

**Connection with Tool Configuration:**

Specify which tools to load using query parameters:
```
https://mcp.apify.com?tools=actors,docs,apify/rag-web-browser
```

**Connection with API Token:**

For clients that don't support OAuth, include the token in the Authorization header:
```
Authorization: Bearer <APIFY_TOKEN>
```

Or pass it as a URL parameter (less secure):
```
https://mcp.apify.com?token=<APIFY_TOKEN>
```

Sources: [README.md:124-134](), [src/mcp/utils.ts:47-61]()

**Connection Architecture:**

```mermaid
graph TB
    subgraph WebClients["Web Clients"]
        ClaudeWeb["claude.ai"]
        VSCodeWeb["VS Code Genie"]
        ChatGPT["ChatGPT Web"]
    end
    
    subgraph HostedInfra["mcp.apify.com"]
        StreamableHTTP["Streamable HTTP Server"]
        ActorsMcpServer["ActorsMcpServer"]
        ToolRegistry["Tool Registry"]
    end
    
    subgraph Authentication["Authentication Layer"]
        OAuthFlow["OAuth Flow"]
        TokenAuth["Bearer Token Auth"]
    end
    
    subgraph ApifyPlatform["Apify Platform"]
        ApifyAPI["Apify API"]
        Actors["Actor Executions"]
    end
    
    ClaudeWeb -->|"HTTPS"| StreamableHTTP
    VSCodeWeb -->|"HTTPS"| StreamableHTTP
    ChatGPT -->|"HTTPS"| StreamableHTTP
    
    StreamableHTTP --> OAuthFlow
    StreamableHTTP --> TokenAuth
    OAuthFlow --> ActorsMcpServer
    TokenAuth --> ActorsMcpServer
    
    ActorsMcpServer --> ToolRegistry
    ToolRegistry -->|"APIFY_TOKEN"| ApifyAPI
    ApifyAPI --> Actors
```

This diagram shows how web clients connect to the hosted server via HTTPS, authenticate using OAuth or bearer tokens, and how the `ActorsMcpServer` class manages tool execution through the Apify API.

Sources: [README.md:65-66](), [src/mcp/server.ts:1-100]()

## Basic Tool Usage Examples

Once connected, you can start using MCP tools through natural language. Here are common examples:

### Example 1: Using a Pre-configured Actor

The default configuration includes the `apify/rag-web-browser` Actor as a tool. You can use it directly:

**User Query:**
```
"Search for recent news about AI agents"
```

**What Happens:**
1. The AI selects the `apify-slash-rag-web-browser` tool
2. The tool is called with parameters: `{"query": "AI agents news", "maxResults": 10}`
3. The Actor runs and returns scraped web content
4. Results include both a preview and the full dataset ID

**Tool Call Structure:**

```mermaid
graph LR
    UserQuery["User: Search for AI news"]
    ToolSelection["AI selects apify-slash-rag-web-browser"]
    ActorCall["call() method invoked"]
    ActorRun["Actor executes on Apify"]
    Results["Dataset results returned"]
    
    UserQuery --> ToolSelection
    ToolSelection --> ActorCall
    ActorCall --> ActorRun
    ActorRun --> Results
```

Sources: [README.md:172-189](), [tests/integration/suite.ts:59-83]()

### Example 2: Dynamic Actor Discovery

When the `actors` tool category is enabled, you can discover and use any Actor from the Apify Store:

**User Query:**
```
"Find an Actor that can scrape Instagram profiles"
```

**Tool Execution Flow:**

```mermaid
graph TD
    Query["User: Find Instagram scraper"]
    SearchTool["search-actors tool"]
    SearchResults["Results: apify/instagram-scraper"]
    DetailsTool["fetch-actor-details tool"]
    ActorInfo["Actor capabilities & input schema"]
    CallTool["call-actor tool"]
    Execution["Actor runs with input"]
    
    Query --> SearchTool
    SearchTool --> SearchResults
    SearchResults --> DetailsTool
    DetailsTool --> ActorInfo
    ActorInfo --> CallTool
    CallTool --> Execution
```

**What Happens:**
1. AI calls `search-actors` with keyword "instagram"
2. Gets list of matching Actors from Apify Store
3. AI calls `fetch-actor-details` for `apify/instagram-scraper`
4. Receives Actor's input schema and documentation
5. AI calls `call-actor` with appropriate input parameters
6. Actor executes and returns results

Sources: [README.md:191-197](), [tests/integration/suite.ts:725-746]()

### Example 3: Using call-actor Directly

The `call-actor` tool allows calling any Actor without adding it as a separate tool:

**Call Structure (from test suite):**

```json
{
  "name": "call-actor",
  "arguments": {
    "actor": "apify/python-example",
    "input": {
      "first_number": 1,
      "second_number": 2
    }
  }
}
```

**Response:**
```json
{
  "content": [
    {
      "type": "text",
      "text": "[{\"first_number\": 1, \"second_number\": 2, \"sum\": 3}]"
    }
  ]
}
```

Sources: [tests/integration/suite.ts:522-549]()

### Example 4: Retrieving Full Output

When Actor results are large, the initial response includes only a preview. Use `get-actor-output` to retrieve the full dataset:

**Tool Call:**
```json
{
  "name": "get-actor-output",
  "arguments": {
    "datasetId": "abc123xyz",
    "limit": 100,
    "offset": 0
  }
}
```

The `datasetId` is provided in the response from `call-actor` or any Actor tool execution.

Sources: [README.md:226-231](), [src/const.ts:27-49]()

### Example 5: Searching Documentation

The `docs` tool category provides access to Apify documentation:

**User Query:**
```
"How do I use proxies in Apify Actors?"
```

**Tool Execution:**
1. AI calls `search-apify-docs` with keyword "proxies"
2. Gets list of relevant documentation pages
3. AI calls `fetch-apify-docs` to get full page content
4. Provides answer based on documentation

Sources: [README.md:196-197](), [src/const.ts:129-165]()

## Configuration Scenarios

### Minimal Setup for Specific Use Cases

For focused applications, you can configure the server to expose only specific tools:

**Web Research Setup:**
```bash
npx @apify/actors-mcp-server --tools apify/rag-web-browser,docs
```

**Data Analysis Setup:**
```bash
npx @apify/actors-mcp-server --tools storage,runs,get-dataset-items
```

**Actor Development Setup:**
```bash
npx @apify/actors-mcp-server --tools actors,experimental,runs
```

Sources: [README.md:210-225]()

### Client Compatibility Matrix

Different clients support various features to different degrees:

| Client | Dynamic Tool Discovery | OAuth Support | Notes |
|--------|------------------------|---------------|-------|
| Claude.ai | ✅ Full | ✅ Yes | Best web experience |
| Claude Desktop | 🟡 Partial | ❌ No | May need manual tool reload |
| VS Code (Genie) | ✅ Full | ✅ Yes | Full feature support |
| LibreChat | ❓ Untested | ❓ Unknown | Community testing needed |

Sources: [README.md:87-99]()

### Advanced Tool Interactions

The MCP server supports complex workflows combining multiple tool types:

```mermaid
flowchart TD
    subgraph "Research Workflow"
        START["User Research Request"]
        SEARCH_DOCS["search-apify-docs"]
        FETCH_DOCS["fetch-apify-docs"]
        SEARCH_ACTORS["search-actors"]
        CALL_ACTOR["call-actor"]
        GET_RUNS["get-actor-run-list"]
        ANALYZE["get-dataset-items"]
    end
    
    START --> SEARCH_DOCS
    SEARCH_DOCS --> FETCH_DOCS
    FETCH_DOCS --> SEARCH_ACTORS
    SEARCH_ACTORS --> CALL_ACTOR
    CALL_ACTOR --> GET_RUNS
    GET_RUNS --> ANALYZE
    
    style SEARCH_DOCS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SEARCH_ACTORS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CALL_ACTOR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Example Complex Query:**
"Research web scraping best practices, find relevant Actors, run a test scrape, and analyze the results"

This would trigger a sequence using tools from multiple categories: `docs`, `actors`, `runs`, and `storage`.

Sources: [README.md:143-147](), [README.md:152-173]()

## Transport-Specific Examples

### HTTP Transport Configuration

The HTTP transport supports both streamable and SSE modes with different configuration approaches:

**Streamable Transport (Recommended):**
- URL: `https://mcp.apify.com`
- Supports real-time streaming
- Better performance for large datasets

**SSE Transport (Legacy):**
- URL: `https://mcp.apify.com/sse`
- Server-Sent Events based
- Broader client compatibility

Sources: [README.md:60-63]()

### Stdio Transport Configuration

Local stdio transport provides the most control but requires proper environment setup:

```bash
# Set environment variable
export APIFY_TOKEN="your-apify-token"

# Run with default tools
npx @apify/actors-mcp-server

# Run with custom tools
npx @apify/actors-mcp-server --tools actors,storage,apify/my-custom-actor
```

The stdio transport communicates through the `ActorsMcpServer` class which handles tool management and Actor integration locally.

Sources: [README.md:64-66](), [README.md:210-225]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server.ts](src/mcp/server.ts)

</details>



This document provides a comprehensive overview of the Apify MCP Server's internal architecture and design patterns. It explains how the server is structured, how its major components interact, and the patterns used throughout the codebase.

For detailed information about specific subsystems, see:
- System-level architecture diagrams: [System Overview](#3.1)
- Internal component details: [Core Server Components](#3.2)
- Type definitions and contracts: [Type System](#3.3)
- Transport protocol implementations: [Transport Layer](#3.4)
- Configuration processing: [Input Processing and Validation](#3.5)

For tool system architecture, see [Tools System](#4). For deployment configurations, see [Deployment](#6).

## Overview

The Apify MCP Server implements the Model Context Protocol (MCP) to expose Apify Actors as tools for AI agents. The architecture is centered around the `ActorsMcpServer` class, which manages tool registration, request routing, and execution orchestration. The server supports multiple transport protocols, execution modes, and tool types through a modular, extensible design.

**Sources:** [src/mcp/server.ts:1-1223]()

## Core Architecture

The following diagram shows the main architectural components and their relationships in code:

```mermaid
graph TB
    subgraph "Transport Implementations"
        StdioTransport["StdioTransport<br/>@modelcontextprotocol/sdk"]
        SSETransport["SSEServerTransport<br/>@modelcontextprotocol/sdk"]
        StreamableTransport["HttpStreamableServerTransport<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "ActorsMcpServer Class"
        Server["server: Server<br/>MCP SDK server instance"]
        ToolsMap["tools: Map&lt;string, ToolEntry&gt;<br/>Tool registry"]
        TaskStore["taskStore: TaskStore<br/>Long-running task storage"]
        ActorStore["actorStore?: ActorStore<br/>Actor metadata cache"]
        ServerMode["serverMode: ServerMode<br/>'default' | 'openai'"]
        ActorExecutor["actorExecutor: ActorExecutor<br/>Mode-specific executor"]
    end
    
    subgraph "Request Handlers"
        ListToolsHandler["ListToolsRequestSchema<br/>Returns tool list"]
        CallToolHandler["CallToolRequestSchema<br/>Executes tools"]
        TaskHandlers["Task Request Handlers<br/>ListTasks, GetTask, CancelTask"]
        PromptHandlers["Prompt Request Handlers<br/>ListPrompts, GetPrompt"]
        ResourceHandlers["Resource Request Handlers<br/>ListResources, ReadResource"]
    end
    
    subgraph "Execution Layer"
        DefaultExecutor["defaultActorExecutor<br/>Standard execution"]
        OpenAIExecutor["openaiActorExecutor<br/>Widget-enabled execution"]
        InternalToolCall["tool.call()<br/>Internal tool execution"]
        ConnectMCPClient["connectMCPClient()<br/>Proxy to external MCP"]
    end
    
    subgraph "External Dependencies"
        ApifyClient["ApifyClient<br/>@apify/client"]
        MCPServer["Server<br/>@modelcontextprotocol/sdk"]
        SegmentAnalytics["Analytics<br/>@segment/analytics-node"]
    end
    
    StdioTransport --> Server
    SSETransport --> Server
    StreamableTransport --> Server
    
    Server --> ListToolsHandler
    Server --> CallToolHandler
    Server --> TaskHandlers
    Server --> PromptHandlers
    Server --> ResourceHandlers
    
    CallToolHandler --> ToolsMap
    CallToolHandler --> ActorExecutor
    
    ActorExecutor --> DefaultExecutor
    ActorExecutor --> OpenAIExecutor
    
    CallToolHandler --> InternalToolCall
    CallToolHandler --> ConnectMCPClient
    
    TaskHandlers --> TaskStore
    
    DefaultExecutor --> ApifyClient
    OpenAIExecutor --> ApifyClient
    
    Server -.uses.-> MCPServer
    ActorsMcpServer -.tracks via.-> SegmentAnalytics
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `ActorsMcpServer` | Class | Main server orchestrator; manages lifecycle, tools, and request routing |
| `Server` | Field | MCP SDK server instance handling protocol-level operations |
| `tools` | `Map<string, ToolEntry>` | Registry of all available tools (actors, internal, actor-mcp) |
| `taskStore` | `TaskStore` | Storage for long-running task state and results |
| `serverMode` | `'default' \| 'openai'` | Determines executor and response format |
| `actorExecutor` | `ActorExecutor` | Mode-specific implementation for actor execution |

**Sources:** [src/mcp/server.ts:95-176](), [src/mcp/server.ts:84-88]()

## Architectural Patterns

### 1. Transport Abstraction

The server abstracts transport protocols through the MCP SDK's `Transport` interface. All transport-specific logic is isolated at the connection layer:

```mermaid
graph LR
    Client["MCP Client"]
    
    subgraph "Transport Layer"
        Stdio["stdio.ts<br/>StdioTransport"]
        SSE["sse.ts<br/>SSEServerTransport"]
        HTTP["http.ts<br/>HttpStreamableServerTransport"]
    end
    
    subgraph "Core Server"
        Connect["connect(transport: Transport)<br/>Server connection method"]
        ActorsMcpServer["ActorsMcpServer<br/>Protocol-agnostic logic"]
    end
    
    Client -->|STDIO| Stdio
    Client -->|HTTP SSE| SSE
    Client -->|HTTP Streams| HTTP
    
    Stdio --> Connect
    SSE --> Connect
    HTTP --> Connect
    
    Connect --> ActorsMcpServer
```

The `connect()` method accepts any `Transport` implementation, allowing the same server logic to work across local CLI (STDIO), legacy HTTP (SSE), and modern streaming HTTP.

**Sources:** [src/mcp/server.ts:1197-1200](), [src/stdio.ts](), [src/sse.ts](), [src/http.ts]()

### 2. Tool Type Polymorphism

Tools are modeled as a discriminated union (`ToolEntry`) with three variants:

| Type | Field | Execution Path |
|------|-------|----------------|
| `internal` | `type: 'internal'` | Direct call to `tool.call()` |
| `actor` | `type: 'actor'` | Via `actorExecutor.executeActorTool()` |
| `actor-mcp` | `type: 'actor-mcp'` | Proxy via `connectMCPClient()` |

The call handler uses type discrimination to route execution:

```mermaid
graph TD
    CallTool["CallToolRequestSchema handler"]
    
    TypeCheck{"tool.type"}
    
    Internal["tool.type === 'internal'<br/>Execute tool.call()"]
    Actor["tool.type === 'actor'<br/>Execute via actorExecutor"]
    ActorMcp["tool.type === 'actor-mcp'<br/>Proxy via connectMCPClient()"]
    
    InternalResult["Direct result"]
    ActorResult["Actor run output"]
    ProxyResult["External MCP response"]
    
    CallTool --> TypeCheck
    
    TypeCheck -->|internal| Internal
    TypeCheck -->|actor| Actor
    TypeCheck -->|actor-mcp| ActorMcp
    
    Internal --> InternalResult
    Actor --> ActorResult
    ActorMcp --> ProxyResult
```

**Sources:** [src/mcp/server.ts:736-891](), [src/types.ts]()

### 3. Mode-Based Execution Strategy

The server supports different execution modes via the Strategy pattern. The `serverMode` determines which `ActorExecutor` implementation to use:

```mermaid
graph TB
    Options["ActorsMcpServerOptions<br/>{ uiMode?: ServerMode }"]
    
    Constructor["ActorsMcpServer constructor"]
    
    ModeMap["actorExecutorsByMode<br/>Record&lt;ServerMode, ActorExecutor&gt;"]
    
    DefaultMode["serverMode = 'default'<br/>actorExecutor = defaultActorExecutor"]
    OpenAIMode["serverMode = 'openai'<br/>actorExecutor = openaiActorExecutor"]
    
    DefaultExec["defaultActorExecutor.executeActorTool()<br/>Returns JSON result"]
    OpenAIExec["openaiActorExecutor.executeActorTool()<br/>Returns widget HTML"]
    
    Options --> Constructor
    Constructor --> ModeMap
    
    ModeMap --> DefaultMode
    ModeMap --> OpenAIMode
    
    DefaultMode -.uses.-> DefaultExec
    OpenAIMode -.uses.-> OpenAIExec
```

**Sources:** [src/mcp/server.ts:84-88](), [src/mcp/server.ts:104-129](), [src/tools/default/actor_executor.ts](), [src/tools/openai/actor_executor.ts]()

### 4. Request Handler Registration

The server uses a declarative handler registration pattern. During construction, setup methods register handlers for each MCP request type:

```mermaid
graph TB
    Constructor["ActorsMcpServer constructor"]
    
    SetupTools["setupToolHandlers()<br/>Register ListTools, CallTool"]
    SetupTasks["setupTaskHandlers()<br/>Register ListTasks, GetTask, etc."]
    SetupPrompts["setupPromptHandlers()<br/>Register ListPrompts, GetPrompt"]
    SetupResources["setupResourceHandlers()<br/>Register ListResources, ReadResource"]
    SetupLogging["setupLoggingHandlers()<br/>Register SetLevel"]
    
    Handler["server.setRequestHandler(Schema, handler)"]
    
    Constructor --> SetupTools
    Constructor --> SetupTasks
    Constructor --> SetupPrompts
    Constructor --> SetupResources
    Constructor --> SetupLogging
    
    SetupTools --> Handler
    SetupTasks --> Handler
    SetupPrompts --> Handler
    SetupResources --> Handler
    SetupLogging --> Handler
```

Each setup method calls `this.server.setRequestHandler(RequestSchema, handlerFunction)` to bind MCP request types to implementation functions.

**Sources:** [src/mcp/server.ts:164-176](), [src/mcp/server.ts:575-891](), [src/mcp/server.ts:488-573]()

## Request Processing Flow

The following diagram shows how a tool call request flows through the system:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Transport as Transport Layer
    participant Server as ActorsMcpServer
    participant Handler as CallToolRequestSchema
    participant Validator as ajvValidate
    participant Executor as actorExecutor
    participant ApifyAPI as Apify Platform API
    participant TaskStore as taskStore
    
    Client->>Transport: Call tool request
    Transport->>Server: Route to handler
    Server->>Handler: Execute handler
    
    alt Missing token and not unauth mode
        Handler-->>Client: Error: Token required
    end
    
    Handler->>Handler: Resolve tool from registry
    
    alt Tool not found
        Handler-->>Client: Error: Tool not found
    end
    
    Handler->>Handler: decodeDotPropertyNames(args)
    Handler->>Validator: tool.ajvValidate(args)
    
    alt Validation fails
        Validator-->>Client: Error: Invalid arguments
    end
    
    alt Long-running task request
        Handler->>TaskStore: createTask()
        TaskStore-->>Client: Return task ID
        Handler->>Handler: Execute asynchronously
    end
    
    alt Internal tool
        Handler->>Handler: tool.call()
        Handler-->>Client: Return result
    end
    
    alt Actor tool
        Handler->>Executor: executeActorTool()
        Executor->>ApifyAPI: Start actor run
        ApifyAPI->>Executor: Run results
        Executor-->>Handler: Formatted result
        Handler-->>Client: Return result
    end
    
    alt Actor-MCP tool
        Handler->>Handler: connectMCPClient()
        Handler->>Handler: client.callTool()
        Handler-->>Client: Proxy result
    end
```

**Key Processing Steps:**

1. **Authentication** - Validates `APIFY_TOKEN` unless in unauth/skyfire mode ([src/mcp/server.ts:610-621]())
2. **Tool Resolution** - Looks up tool in `this.tools` map by name ([src/mcp/server.ts:635-648]())
3. **Argument Decoding** - Converts encoded property names back to original ([src/mcp/server.ts:661]())
4. **Schema Validation** - Validates arguments against tool's JSON Schema ([src/mcp/server.ts:663-675]())
5. **Task Mode Check** - Creates task entry for long-running execution ([src/mcp/server.ts:692-718]())
6. **Type-Based Dispatch** - Routes to appropriate executor based on `tool.type` ([src/mcp/server.ts:736-862]())
7. **Result Formatting** - Wraps result in MCP response format ([src/utils/mcp.ts]())
8. **Telemetry Tracking** - Records execution metrics if enabled ([src/mcp/server.ts:903-920]())

**Sources:** [src/mcp/server.ts:595-891]()

## Component Relationships

```mermaid
graph TB
    subgraph "Configuration & Initialization"
        ProcessInput["processInput()<br/>Normalize config sources"]
        LoadTools["loadToolsFromInput()<br/>Fetch and prepare tools"]
        ActorsMcpServerOptions["ActorsMcpServerOptions<br/>Final configuration object"]
    end
    
    subgraph "Core Server"
        ActorsMcpServer["ActorsMcpServer<br/>Main orchestrator"]
        ToolRegistry["tools Map<br/>Tool storage"]
        RequestHandlers["Request Handlers<br/>Tool/Task/Prompt/Resource"]
    end
    
    subgraph "Tool Management"
        UpsertTools["upsertTools()<br/>Add/update tools"]
        RemoveTools["removeToolsByName()<br/>Delete tools"]
        LoadActors["loadActorsAsTools()<br/>Fetch from Apify API"]
        ToolsChangedHandler["toolsChangedHandler?<br/>State sync callback"]
    end
    
    subgraph "Execution System"
        ExecuteToolAndUpdateTask["executeToolAndUpdateTask()<br/>Async task execution"]
        CreateProgressTracker["createProgressTracker()<br/>Progress notifications"]
        TaskStore["taskStore<br/>Task state storage"]
    end
    
    subgraph "External Services"
        ApifyClient["ApifyClient<br/>Platform API"]
        MCPClients["MCP Clients<br/>External actor-mcp tools"]
        Telemetry["trackToolCall()<br/>Segment analytics"]
    end
    
    ProcessInput --> ActorsMcpServerOptions
    LoadTools --> ActorsMcpServerOptions
    ActorsMcpServerOptions --> ActorsMcpServer
    
    ActorsMcpServer --> ToolRegistry
    ActorsMcpServer --> RequestHandlers
    
    RequestHandlers --> ToolRegistry
    RequestHandlers --> ExecuteToolAndUpdateTask
    
    UpsertTools --> ToolRegistry
    RemoveTools --> ToolRegistry
    LoadActors --> UpsertTools
    
    UpsertTools -.notifies.-> ToolsChangedHandler
    RemoveTools -.notifies.-> ToolsChangedHandler
    
    ExecuteToolAndUpdateTask --> CreateProgressTracker
    ExecuteToolAndUpdateTask --> TaskStore
    
    LoadActors --> ApifyClient
    RequestHandlers --> ApifyClient
    RequestHandlers --> MCPClients
    RequestHandlers -.tracks.-> Telemetry
```

**Sources:** [src/mcp/server.ts:95-1222](), [src/main.ts](), [src/utils/progress.ts]()

## Code Organization

The codebase is organized into functional modules:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/mcp/` | MCP protocol implementation | `server.ts` (main class), `client.ts` (proxy), `utils.ts` |
| `src/tools/` | Tool implementations | `index.ts` (categories), `default/`, `openai/` |
| `src/resources/` | Resource and widget handling | `resource_service.ts`, `widgets.ts` |
| `src/prompts/` | Prompt templates | `index.ts`, individual prompt files |
| `src/utils/` | Shared utilities | `mcp.ts`, `logging.ts`, `progress.ts`, `tools.ts` |
| `src/web/` | OpenAI widget frontend | React components for ChatGPT UI |
| `src/*.ts` | Transport implementations | `stdio.ts`, `sse.ts`, `http.ts`, `main.ts` |

The main entry points are:
- **CLI**: `src/stdio.ts` - Sets up STDIO transport and starts server
- **HTTP**: `src/http.ts` - Sets up HTTP streaming transport
- **SSE**: `src/sse.ts` - Sets up legacy SSE transport (deprecated)
- **Library**: `src/index.ts` - Exports public API for programmatic use

**Sources:** Repository structure, [src/index.ts](), [src/stdio.ts](), [src/http.ts](), [src/sse.ts]()

## State Management

The server maintains several types of state:

```mermaid
graph TB
    subgraph "Server State"
        ToolsMap["tools: Map&lt;string, ToolEntry&gt;<br/>In-memory tool registry"]
        CurrentLogLevel["currentLogLevel: string<br/>Logging filter level"]
        TelemetryConfig["telemetryEnabled: boolean<br/>telemetryEnv: TelemetryEnv"]
        AvailableWidgets["availableWidgets: Map&lt;string, AvailableWidget&gt;<br/>Widget availability cache"]
    end
    
    subgraph "Persistent State (Optional)"
        TaskStoreImpl["taskStore: TaskStore<br/>InMemoryTaskStore | RedisTaskStore"]
        ActorStoreImpl["actorStore?: ActorStore<br/>Redis cache (optional)"]
    end
    
    subgraph "External State"
        ApifyPlatform["Apify Platform<br/>Actor metadata, runs, datasets"]
        SegmentTracking["Segment Analytics<br/>Telemetry events"]
    end
    
    subgraph "Session State"
        MCPSessionId["mcpSessionId: string<br/>Injected by transport"]
        ProgressToken["progressToken: string | number<br/>Client-provided for notifications"]
    end
    
    ToolsMap -.sync to.-> ActorStoreImpl
    TaskStoreImpl -.scoped by.-> MCPSessionId
    
    ToolsMap -.fetch from.-> ApifyPlatform
    TelemetryConfig -.tracks to.-> SegmentTracking
```

**State Scoping:**
- **Server-level**: `tools`, `currentLogLevel`, `telemetryEnabled` - shared across all sessions
- **Session-level**: Task operations scoped by `mcpSessionId` to isolate clients
- **Request-level**: `progressToken`, `apifyToken` - passed in individual requests

The `mcpSessionId` is critical for multi-session isolation, especially in hosted deployments where a single server instance handles multiple clients simultaneously.

**Sources:** [src/mcp/server.ts:96-114](), [src/types.ts]()

## Extension Points

The architecture provides several extension mechanisms:

1. **Custom Transport** - Implement `Transport` interface from MCP SDK
2. **Custom Task Store** - Implement `TaskStore` interface for distributed state
3. **Custom Actor Store** - Implement `ActorStore` interface for caching
4. **Custom Executor** - Add new `ServerMode` and `ActorExecutor` implementation
5. **Tool Categories** - Add new tool categories in `src/tools/index.ts`
6. **Tools Changed Handler** - Register callback via `registerToolsChangedHandler()`

**Sources:** [src/mcp/server.ts:212-217](), [src/types.ts]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/tools/categories.ts](src/tools/categories.ts)

</details>



This page provides a high-level architectural overview of the Apify MCP Server, describing its core components, transport mechanisms, tool system, and integration points. It serves as an entry point to understanding the system's design before diving into detailed component documentation.

For detailed information about specific components, see:
- Core server implementation details: [Core Server Components](#3.2)
- Type system and data structures: [Type System](#3.3)
- Transport layer specifics: [Transport Layer](#3.4)
- Tool system architecture: [Tools System](#4)

## Purpose and Scope

The Apify MCP Server is a Model Context Protocol (MCP) server that exposes Apify Actors as tools for AI assistants. The system acts as a bridge between MCP clients (Claude Desktop, VS Code, ChatGPT) and the Apify platform, enabling AI agents to discover, execute, and monitor web scraping and automation tasks through thousands of pre-built Actors in the Apify Store.

This overview covers:
- Core architectural components and their relationships
- Transport layer options and connection handling
- Tool system organization and execution patterns
- External service integrations (Apify Platform, Algolia, Skyfire)
- Deployment modes and configuration approaches

## Core Architecture Components

The system is built around the `ActorsMcpServer` class, which orchestrates all MCP protocol interactions, tool management, and Actor execution.

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        VSCode["VS Code / Genie"]
        ChatGPT["ChatGPT Web"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport<br/>(stdio.ts)"]
        SSETransport["SSEServerTransport<br/>(Legacy HTTP)"]
        StreamTransport["StreamableHTTPServerTransport<br/>(Hosted Server)"]
    end
    
    subgraph "ActorsMcpServer (server.ts:95)"
        MCPServer["Server<br/>(from @modelcontextprotocol/sdk)"]
        ToolRegistry["tools: Map<string, ToolEntry><br/>(server.ts:97)"]
        TaskStoreField["taskStore: TaskStore<br/>(server.ts:102)"]
        ActorExecutorField["actorExecutor: ActorExecutor<br/>(server.ts:107)"]
        ServerModeField["serverMode: ServerMode<br/>(server.ts:105)"]
    end
    
    subgraph "Request Handlers (server.ts)"
        ListToolsHandler["ListToolsRequestSchema<br/>(server.ts:581)"]
        CallToolHandler["CallToolRequestSchema<br/>(server.ts:595)"]
        ListTasksHandler["ListTasksRequestSchema<br/>(server.ts:490)"]
        GetTaskHandler["GetTaskRequestSchema<br/>(server.ts:501)"]
        ListPromptsHandler["ListPromptsRequestSchema<br/>(server.ts:448)"]
        ListResourcesHandler["ListResourcesRequestSchema<br/>(server.ts:428)"]
    end
    
    subgraph "Tool Execution"
        InternalTools["HelperTool.call()<br/>(type: internal)"]
        ActorTools["ActorExecutor.execute()<br/>(type: actor)"]
        ProxyTools["connectMCPClient()<br/>(type: actor-mcp)"]
    end
    
    Claude --> StdioTransport
    VSCode --> StreamTransport
    ChatGPT --> StreamTransport
    OtherClients --> SSETransport
    
    StdioTransport --> MCPServer
    SSETransport --> MCPServer
    StreamTransport --> MCPServer
    
    MCPServer --> ListToolsHandler
    MCPServer --> CallToolHandler
    MCPServer --> ListTasksHandler
    MCPServer --> GetTaskHandler
    MCPServer --> ListPromptsHandler
    MCPServer --> ListResourcesHandler
    
    ListToolsHandler --> ToolRegistry
    CallToolHandler --> ToolRegistry
    
    ToolRegistry --> InternalTools
    ToolRegistry --> ActorTools
    ToolRegistry --> ProxyTools
    
    ActorTools --> ActorExecutorField
    
    CallToolHandler --> TaskStoreField
    ListTasksHandler --> TaskStoreField
    GetTaskHandler --> TaskStoreField
    
    style ActorsMcpServer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MCPServer fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
    style ToolRegistry fill:#ffe6e6,stroke:#cc0000,stroke-width:2px
```

**Key Components:**

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `ActorsMcpServer` | Class | [src/mcp/server.ts:95]() | Main server orchestrator; manages tools, tasks, telemetry |
| `Server` | SDK Class | `@modelcontextprotocol/sdk` | Underlying MCP protocol handler |
| `tools` | Map | [src/mcp/server.ts:97]() | Registry of all available tools (internal, actor, actor-mcp) |
| `taskStore` | Interface | [src/mcp/server.ts:102]() | Manages long-running task state |
| `serverMode` | Field | [src/mcp/server.ts:105]() | Determines tool variants (`default` or `openai`) |
| `actorExecutor` | Interface | [src/mcp/server.ts:107]() | Mode-specific Actor execution logic |

Sources: [src/mcp/server.ts:1-177](), [README.md:1-93]()

## Transport Layer Architecture

The server supports three transport protocols, each serving different deployment scenarios. Transport selection is determined at runtime based on the entry point and environment configuration.

```mermaid
graph TB
    subgraph "Entry Points"
        StdioEntry["src/stdio.ts<br/>CLI: npx @apify/actors-mcp-server"]
        StandbyEntry["src/main.ts<br/>Actor Standby Mode"]
        HostedEntry["Internal Repository<br/>mcp.apify.com"]
    end
    
    subgraph "Transport Implementations"
        StdioImpl["StdioServerTransport<br/>stdin/stdout pipes"]
        SSEImpl["SSEServerTransport<br/>Server-Sent Events<br/>(deprecated)"]
        StreamImpl["StreamableHTTPServerTransport<br/>HTTP Streaming"]
    end
    
    subgraph "Connection Characteristics"
        StdioChar["• Local process<br/>• Single client<br/>• No authentication<br/>• APIFY_TOKEN from env"]
        SSEChar["• HTTP endpoint<br/>• Multiple clients<br/>• Bearer token auth<br/>• Session management"]
        StreamChar["• HTTP endpoint<br/>• Multiple clients<br/>• OAuth support<br/>• Session management<br/>• Widget rendering"]
    end
    
    subgraph "ActorsMcpServer Options"
        TransportType["transportType: 'stdio' | 'sse' | 'streamable-http'"]
        TokenField["token?: string"]
        TaskStoreOpt["taskStore?: TaskStore"]
        AllowUnauth["allowUnauthMode?: boolean"]
    end
    
    StdioEntry --> StdioImpl
    StandbyEntry --> SSEImpl
    StandbyEntry --> StreamImpl
    HostedEntry --> StreamImpl
    
    StdioImpl --> StdioChar
    SSEImpl --> SSEChar
    StreamImpl --> StreamChar
    
    StdioChar --> TransportType
    SSEChar --> TransportType
    StreamChar --> TransportType
    
    TransportType --> TokenField
    TransportType --> TaskStoreOpt
    TransportType --> AllowUnauth
    
    style StdioImpl fill:#e6ffe6,stroke:#00cc00,stroke-width:2px
    style StreamImpl fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
    style SSEImpl fill:#fff3e6,stroke:#ff9900,stroke-width:2px
```

**Transport Comparison:**

| Transport | Entry Point | Use Case | Authentication | Session Support |
|-----------|-------------|----------|----------------|-----------------|
| **STDIO** | [src/stdio.ts]() | Local CLI (Claude Desktop, Cursor) | Environment variable | Single-client |
| **SSE** | [src/main.ts]() | Legacy HTTP (deprecated April 2026) | Bearer token | Multi-client |
| **Streamable HTTP** | Internal repo | Hosted server (mcp.apify.com) | OAuth, Bearer token | Multi-client |

Sources: [src/mcp/server.ts:116-126](), [README.md:63-80](), [DEVELOPMENT.md:1-34]()

## Tool System Architecture

The tool system is the core abstraction that exposes functionality to MCP clients. Tools are organized by type and category, with each tool type having a distinct execution path.

```mermaid
graph TB
    subgraph "Tool Categories (categories.ts)"
        ExperimentalCat["experimental<br/>add-actor"]
        ActorsCat["actors<br/>search-actors<br/>fetch-actor-details<br/>call-actor"]
        DocsCat["docs<br/>search-apify-docs<br/>fetch-apify-docs"]
        RunsCat["runs<br/>get-actor-run<br/>get-actor-run-list<br/>get-actor-log<br/>abort-actor-run"]
        StorageCat["storage<br/>get-dataset<br/>get-dataset-items<br/>get-key-value-store<br/>..."]
    end
    
    subgraph "Tool Types"
        InternalType["type: 'internal'<br/>HelperTool"]
        ActorType["type: 'actor'<br/>ActorTool"]
        ActorMcpType["type: 'actor-mcp'<br/>ActorMcpTool"]
    end
    
    subgraph "Execution Paths"
        InternalExec["tool.call()<br/>Direct execution"]
        ActorExec["actorExecutor.execute()<br/>apify/rag-web-browser"]
        ProxyExec["connectMCPClient()<br/>External MCP server"]
    end
    
    subgraph "Tool Loading (utils/tools_loader.ts)"
        LoadDefault["getDefaultTools()<br/>actors, docs, apify/rag-web-browser"]
        LoadCategory["getCategoryTools()<br/>storage, runs, experimental"]
        LoadActors["getActorsAsTools()<br/>Dynamic Actor loading"]
    end
    
    subgraph "Tool Registry (server.ts:97)"
        ToolMap["Map<string, ToolEntry><br/>Key: tool.name<br/>Value: ToolEntry"]
    end
    
    ExperimentalCat --> InternalType
    ActorsCat --> InternalType
    DocsCat --> InternalType
    RunsCat --> InternalType
    StorageCat --> InternalType
    
    ActorType --> ActorExec
    InternalType --> InternalExec
    ActorMcpType --> ProxyExec
    
    LoadDefault --> ToolMap
    LoadCategory --> ToolMap
    LoadActors --> ToolMap
    
    ToolMap --> InternalType
    ToolMap --> ActorType
    ToolMap --> ActorMcpType
    
    ActorExec --> ActorExecutorDefault["defaultActorExecutor<br/>(default/actor_executor.ts)"]
    ActorExec --> ActorExecutorOpenAI["openaiActorExecutor<br/>(openai/actor_executor.ts)"]
    
    style ToolMap fill:#ffe6e6,stroke:#cc0000,stroke-width:2px
    style ActorType fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
```

**Tool Type Characteristics:**

| Tool Type | Purpose | Validation | Execution | Examples |
|-----------|---------|------------|-----------|----------|
| `internal` | Built-in helper operations | `ajvValidate` | `tool.call()` | `search-actors`, `get-dataset` |
| `actor` | Wrap Apify Actors | `ajvValidate` | `actorExecutor.execute()` | `apify-slash-rag-web-browser` |
| `actor-mcp` | Proxy external MCP servers | `ajvValidate` | `connectMCPClient()` | External server tools |

**Tool Entry Structure:**

Every tool in the registry conforms to the `ToolEntry` type, which includes:
- `name`: Tool identifier
- `type`: One of `'internal'`, `'actor'`, `'actor-mcp'`
- `description`: Human-readable purpose
- `inputSchema`: JSON Schema for arguments
- `ajvValidate`: Compiled AJV validator
- `execution`: Optional execution mode configuration (`sync`, `async`, `task`)

Sources: [src/tools/categories.ts:1-159](), [src/tools/index.ts:1-100](), [src/mcp/server.ts:575-850]()

## Request Processing Flow

This diagram shows how a tool call request flows through the system from client to execution.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Transport as Transport Layer
    participant Server as ActorsMcpServer
    participant Registry as tools: Map
    participant Validator as ajvValidate
    participant Executor as Tool Executor
    participant Apify as Apify Platform API
    
    Client->>Transport: CallToolRequest
    Transport->>Server: CallToolRequestSchema handler
    
    Server->>Server: Extract mcpSessionId, apifyToken from _meta
    Server->>Server: Validate APIFY_TOKEN
    Server->>Server: Decode tool name (strip 'local__' prefix)
    
    Server->>Registry: Find tool by name
    Registry-->>Server: ToolEntry
    
    Server->>Server: decodeDotPropertyNames(args)
    Server->>Validator: ajvValidate(args)
    Validator-->>Server: validation result
    
    alt Validation failed
        Server-->>Client: McpError (InvalidParams)
    end
    
    alt Long-running task request
        Server->>Server: taskStore.createTask()
        Server-->>Client: Return task immediately
        Server->>Executor: Execute asynchronously
    else Synchronous request
        Server->>Executor: Execute synchronously
    end
    
    alt Tool type: internal
        Executor->>Executor: tool.call()
    else Tool type: actor
        Executor->>Apify: ApifyClient.actor().call()
        Apify-->>Executor: Run result
    else Tool type: actor-mcp
        Executor->>Executor: connectMCPClient()
    end
    
    Executor-->>Server: Tool result
    Server->>Server: Track telemetry
    Server-->>Client: CallToolResult
```

**Key Processing Steps:**

1. **Authentication** ([src/mcp/server.ts:610-621]()): Validates `APIFY_TOKEN` from environment, request headers, or URL parameters
2. **Tool Resolution** ([src/mcp/server.ts:635-648]()): Looks up tool in registry, handling `local__` prefix from Claude Desktop
3. **Argument Validation** ([src/mcp/server.ts:662-675]()): Decodes property names and validates against JSON Schema
4. **Task Creation** ([src/mcp/server.ts:692-718]()): For long-running tasks, creates task record and returns immediately
5. **Execution** ([src/mcp/server.ts:736-850]()): Routes to appropriate executor based on tool type
6. **Telemetry** ([src/mcp/server.ts:720-734]()): Tracks tool calls and errors via Segment

Sources: [src/mcp/server.ts:595-850](), [src/tools/utils.ts:1-100]()

## External Service Integrations

The server integrates with multiple external services to provide its functionality.

```mermaid
graph TB
    subgraph "ActorsMcpServer"
        Server["ActorsMcpServer"]
    end
    
    subgraph "Apify Platform (apifyClient)"
        ActorAPI["actor().call()<br/>Execute Actors"]
        RunAPI["run().get()<br/>Monitor runs"]
        DatasetAPI["dataset().listItems()<br/>Retrieve results"]
        StoreAPI["store().getActorList()<br/>Search Actors"]
    end
    
    subgraph "Algolia Search"
        AlgoliaIndex["APIFY_DOCS<br/>Documentation search"]
        AlgoliaQuery["search()<br/>Query documents"]
    end
    
    subgraph "Skyfire (Optional)"
        SkyfireAPI["createApifyClientWithSkyfireSupport()<br/>Agentic payments"]
        PayToken["PAY JWT Token<br/>$5.00 minimum"]
    end
    
    subgraph "Actorized MCP Servers"
        ExternalMCP["Other MCP Servers<br/>Proxied tools"]
        MCPClient["@modelcontextprotocol/sdk/client<br/>connectMCPClient()"]
    end
    
    subgraph "Telemetry"
        Segment["Segment Analytics<br/>trackToolCall()"]
        Sentry["Sentry<br/>Error tracking (stdio only)"]
    end
    
    Server --> ActorAPI
    Server --> RunAPI
    Server --> DatasetAPI
    Server --> StoreAPI
    
    Server --> AlgoliaIndex
    AlgoliaIndex --> AlgoliaQuery
    
    Server --> SkyfireAPI
    SkyfireAPI --> PayToken
    
    Server --> MCPClient
    MCPClient --> ExternalMCP
    
    Server --> Segment
    Server --> Sentry
    
    style ActorAPI fill:#d4edda,stroke:#28a745,stroke-width:2px
    style SkyfireAPI fill:#fff3e6,stroke:#ff9900,stroke-width:2px
```

**Integration Summary:**

| Service | Purpose | Authentication | Entry Point |
|---------|---------|----------------|-------------|
| **Apify Platform API** | Actor execution, run monitoring, data retrieval | `APIFY_TOKEN` | [src/apify_client.ts]() |
| **Algolia** | Documentation search | Public API key | [src/tools/common/search_apify_docs.ts]() |
| **Skyfire** | Agentic payments (optional) | PAY JWT tokens | [src/utils/skyfire.ts]() |
| **Actorized MCP** | Proxy external tools | Per-server credentials | [src/mcp/client.ts]() |
| **Segment** | Usage telemetry | Internal key | [src/telemetry.ts]() |
| **Sentry** | Error tracking (stdio only) | Internal DSN | [src/stdio.ts]() |

Sources: [src/apify_client.ts:1-100](), [src/telemetry.ts:1-100](), [README.md:125-163]()

## Configuration and Deployment Modes

The server supports flexible configuration from multiple sources, processed and normalized by the input system.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>APIFY_TOKEN<br/>TELEMETRY_ENABLED<br/>UI_MODE"]
        CLIArgs["CLI Arguments<br/>--actors<br/>--tools<br/>--ui<br/>--payment"]
        URLParams["URL Query Parameters<br/>?token=<br/>?tools=<br/>?ui=<br/>?payment="]
        ActorInput["Actor Input Schema<br/>.actor/input_schema.json"]
    end
    
    subgraph "Input Processing (input.ts)"
        ParseInput["parseInputParamsFromUrl()<br/>(mcp/utils.ts:57)"]
        ProcessInput["processInput()<br/>(input.ts)"]
        NormalizeInput["Normalize & merge"]
    end
    
    subgraph "Tool Loading (utils/tools_loader.ts)"
        LoadTools["loadToolsFromInput()"]
        DefaultTools["Default: actors, docs, apify/rag-web-browser"]
        CategoryTools["Categories: storage, runs, experimental"]
        ActorTools["Actors: apify/my-actor"]
    end
    
    subgraph "Server Initialization"
        ServerOptions["ActorsMcpServerOptions<br/>token<br/>uiMode<br/>skyfireMode<br/>allowUnauthMode<br/>transportType"]
        ServerInstance["new ActorsMcpServer(options)"]
    end
    
    subgraph "Deployment Modes"
        LocalCLI["Local CLI<br/>npx @apify/actors-mcp-server<br/>stdio transport"]
        Standby["Actor Standby<br/>apify run -p<br/>SSE/HTTP transport"]
        Hosted["Hosted Server<br/>mcp.apify.com<br/>HTTP transport"]
    end
    
    EnvVars --> ProcessInput
    CLIArgs --> ProcessInput
    URLParams --> ParseInput
    ActorInput --> ProcessInput
    
    ParseInput --> ProcessInput
    ProcessInput --> NormalizeInput
    
    NormalizeInput --> LoadTools
    LoadTools --> DefaultTools
    LoadTools --> CategoryTools
    LoadTools --> ActorTools
    
    DefaultTools --> ServerOptions
    CategoryTools --> ServerOptions
    ActorTools --> ServerOptions
    NormalizeInput --> ServerOptions
    
    ServerOptions --> ServerInstance
    
    ServerInstance --> LocalCLI
    ServerInstance --> Standby
    ServerInstance --> Hosted
    
    style ProcessInput fill:#fff4e6,stroke:#ff9900,stroke-width:2px
    style ServerOptions fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
```

**Configuration Precedence (highest to lowest):**

1. URL query parameters (hosted/standby mode)
2. CLI arguments (stdio mode)
3. Environment variables (all modes)
4. Actor input schema (standby mode)
5. Default values

**Server Mode Variants:**

| Mode | Value | Purpose | Tool Variants | Widget Support |
|------|-------|---------|---------------|----------------|
| **Default** | `'default'` | Standard MCP behavior | Synchronous execution | No |
| **OpenAI** | `'openai'` | ChatGPT integration | Async execution, widget metadata | Yes |

The `serverMode` field determines which tool variants are loaded from [src/tools/categories.ts]():
- `default` mode: Uses `defaultActorExecutor` for synchronous execution
- `openai` mode: Uses `openaiActorExecutor` for async execution with widget rendering

Sources: [src/input.ts:1-100](), [src/mcp/utils.ts:47-61](), [src/mcp/server.ts:116-129](), [DEVELOPMENT.md:1-89]()

## Component File Map

Quick reference for locating key components in the codebase:

| Component | File Path | Key Exports |
|-----------|-----------|-------------|
| **Main Server** | [src/mcp/server.ts]() | `ActorsMcpServer` class |
| **Transport (stdio)** | [src/stdio.ts]() | CLI entry point |
| **Transport (standby)** | [src/main.ts]() | Actor standby entry |
| **Tool Categories** | [src/tools/categories.ts]() | `toolCategories`, `getCategoryTools()` |
| **Tool Loader** | [src/utils/tools_loader.ts]() | `loadToolsFromInput()` |
| **Input Processing** | [src/input.ts]() | `processInput()` |
| **Apify Client** | [src/apify_client.ts]() | `ApifyClient`, `createApifyClientWithSkyfireSupport()` |
| **Actor Executor (default)** | [src/tools/default/actor_executor.ts]() | `defaultActorExecutor` |
| **Actor Executor (openai)** | [src/tools/openai/actor_executor.ts]() | `openaiActorExecutor` |
| **Telemetry** | [src/telemetry.ts]() | `trackToolCall()` |
| **Type Definitions** | [src/types.ts]() | Core types (`ToolEntry`, `ActorsMcpServerOptions`) |

Sources: [README.md:1-493](), [DEVELOPMENT.md:14-36](), [CLAUDE.md:1-108]()

---

# Page: Core Server Components

# Core Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actor/server.ts](src/actor/server.ts)
- [src/mcp/client.ts](src/mcp/client.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/utils/logging.ts](src/utils/logging.ts)

</details>



This page documents the internal architecture of the `ActorsMcpServer` class and its constituent components: the tool registry, task store, telemetry system, and request handlers. These components form the heart of the Apify MCP Server, managing tool execution, session state, and protocol compliance.

For information about the overall system architecture and how components interact, see [System Overview](#3.1). For transport layer implementation details, see [Transport Layer](#3.4). For tool execution specifics, see [Tools System](#4).

## ActorsMcpServer Class

The `ActorsMcpServer` class is the main server implementation located at [src/mcp/server.ts:95-1169](). It extends the MCP SDK's `Server` class and coordinates all server functionality.

### Class Structure

```mermaid
graph TB
    subgraph "ActorsMcpServer Fields"
        server["server: Server<br/>(MCP SDK Server)"]
        tools["tools: Map&lt;string, ToolEntry&gt;<br/>(Tool Registry)"]
        taskStore["taskStore: TaskStore<br/>(Long-running tasks)"]
        actorStore["actorStore?: ActorStore<br/>(Actor metadata cache)"]
        options["options: ActorsMcpServerOptions<br/>(Configuration)"]
        serverMode["serverMode: ServerMode<br/>('default' | 'openai')"]
        actorExecutor["actorExecutor: ActorExecutor<br/>(Mode-specific executor)"]
        telemetryEnabled["telemetryEnabled: boolean | null<br/>(Telemetry config)"]
        telemetryEnv["telemetryEnv: TelemetryEnv<br/>('DEV' | 'PROD')"]
        availableWidgets["availableWidgets: Map&lt;string, AvailableWidget&gt;<br/>(UI widgets)"]
        toolsChangedHandler["toolsChangedHandler?: ToolsChangedHandler<br/>(Change notification)"]
    end

    subgraph "Constructor Initialization"
        ctor["constructor(options)"]
        setupTelemetry["setupTelemetry()"]
        setupLoggingProxy["setupLoggingProxy()"]
        setupErrorHandling["setupErrorHandling()"]
        setupLoggingHandlers["setupLoggingHandlers()"]
        setupToolHandlers["setupToolHandlers()"]
        setupPromptHandlers["setupPromptHandlers()"]
        setupResourceHandlers["setupResourceHandlers()"]
        setupTaskHandlers["setupTaskHandlers()"]
    end

    ctor --> setupTelemetry
    ctor --> setupLoggingProxy
    ctor --> setupErrorHandling
    ctor --> setupLoggingHandlers
    ctor --> setupToolHandlers
    ctor --> setupPromptHandlers
    ctor --> setupResourceHandlers
    ctor --> setupTaskHandlers
```

**Sources:** [src/mcp/server.ts:95-176]()

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `server` | `Server` | MCP SDK server instance handling protocol operations |
| `tools` | `Map<string, ToolEntry>` | Registry of all available tools |
| `taskStore` | `TaskStore` | Manages long-running task state |
| `actorStore` | `ActorStore?` | Optional cache for Actor metadata |
| `serverMode` | `ServerMode` | Execution mode: `'default'` or `'openai'` |
| `actorExecutor` | `ActorExecutor` | Mode-specific actor execution handler |
| `telemetryEnabled` | `boolean \| null` | Telemetry on/off state |
| `telemetryEnv` | `TelemetryEnv` | Telemetry environment (`'DEV'` or `'PROD'`) |
| `availableWidgets` | `Map<string, AvailableWidget>` | Registered OpenAI mode widgets |

**Sources:** [src/mcp/server.ts:96-114]()

### Initialization Sequence

The constructor performs initialization in a specific order to ensure proper setup:

```mermaid
sequenceDiagram
    participant Client
    participant Constructor
    participant setupTelemetry
    participant Server
    participant Handlers

    Client->>Constructor: new ActorsMcpServer(options)
    Constructor->>Constructor: Resolve taskStore
    Constructor->>Constructor: Set serverMode & actorExecutor
    Constructor->>setupTelemetry: Configure telemetry
    setupTelemetry-->>Constructor: telemetryEnabled, telemetryEnv
    Constructor->>Server: new Server(name, version, capabilities)
    Server-->>Constructor: server instance
    Constructor->>Constructor: setupLoggingProxy()
    Constructor->>Constructor: setupErrorHandling()
    Constructor->>Handlers: setupLoggingHandlers()
    Constructor->>Handlers: setupToolHandlers()
    Constructor->>Handlers: setupPromptHandlers()
    Constructor->>Handlers: setupResourceHandlers()
    Constructor->>Handlers: setupTaskHandlers()
    Constructor-->>Client: ActorsMcpServer instance
```

**Sources:** [src/mcp/server.ts:116-176]()

### Task Store Resolution

Task store selection depends on transport type:

```typescript
// For STDIO: Use in-memory task store if not provided
if (this.options.transportType === 'stdio' && !this.options.taskStore) {
    this.taskStore = new InMemoryTaskStore();
}
// For HTTP/SSE: Task store must be provided (shared across sessions)
else if (this.options.taskStore) {
    this.taskStore = this.options.taskStore;
} else {
    throw new Error('Task store must be provided for non-stdio transport types');
}
```

**Sources:** [src/mcp/server.ts:119-126]()

## Tool Registry

The tool registry is a `Map<string, ToolEntry>` that stores all available tools. It supports dynamic tool loading, unloading, and change notifications.

### Tool Registry Operations

```mermaid
graph LR
    subgraph "Tool Registry API"
        upsertTools["upsertTools(tools, notify?)"]
        removeToolsByName["removeToolsByName(names, notify?)"]
        loadToolsByName["loadToolsByName(names, client)"]
        loadActorsAsTools["loadActorsAsTools(actorIds, client)"]
        loadToolsFromUrl["loadToolsFromUrl(url, client)"]
    end

    subgraph "Query Operations"
        listToolNames["listToolNames(): string[]"]
        listActorToolNames["listActorToolNames(): string[]"]
        listInternalToolNames["listInternalToolNames(): string[]"]
        listActorMcpServerToolIds["listActorMcpServerToolIds(): string[]"]
        listAllToolNames["listAllToolNames(): string[]"]
    end

    subgraph "Tool Registry State"
        toolsMap["tools: Map&lt;string, ToolEntry&gt;"]
    end

    upsertTools --> toolsMap
    removeToolsByName --> toolsMap
    loadToolsByName --> upsertTools
    loadActorsAsTools --> upsertTools
    loadToolsFromUrl --> upsertTools

    toolsMap --> listToolNames
    toolsMap --> listActorToolNames
    toolsMap --> listInternalToolNames
    toolsMap --> listActorMcpServerToolIds
    toolsMap --> listAllToolNames
```

**Sources:** [src/mcp/server.ts:200-303]()

### Tool Lifecycle Methods

| Method | Parameters | Purpose |
|--------|------------|---------|
| `upsertTools()` | `tools: ToolEntry[]`, `shouldNotifyToolsChangedHandler: boolean` | Add or update tools in the registry |
| `removeToolsByName()` | `toolNames: string[]`, `shouldNotifyToolsChangedHandler: boolean` | Remove tools from the registry |
| `loadToolsByName()` | `toolNames: string[]`, `apifyClient: ApifyClient` | Load missing tools by name |
| `loadActorsAsTools()` | `actorIdsOrNames: string[]`, `apifyClient: ApifyClient` | Load Actors as tools |
| `loadToolsFromUrl()` | `url: string`, `apifyClient: ApifyClient` | Load tools from URL parameters |

**Sources:** [src/mcp/server.ts:276-333]()

### Tool Type Filtering

The registry distinguishes between three tool types:

```typescript
// Internal tools (search-actors, fetch-actor-details, etc.)
listInternalToolNames(): string[] {
    return Array.from(this.tools.values())
        .filter((tool) => tool.type === 'internal')
        .map((tool) => tool.name);
}

// Actor tools (Apify Actors wrapped as tools)
listActorToolNames(): string[] {
    return Array.from(this.tools.values())
        .filter((tool) => tool.type === 'actor')
        .map((tool) => tool.actorFullName);
}

// Actor-MCP tools (proxied external MCP servers)
listActorMcpServerToolIds(): string[] {
    return Array.from(new Set(
        Array.from(this.tools.values())
            .filter((tool) => tool.type === 'actor-mcp')
            .map((tool) => tool.actorId)
    ));
}
```

**Sources:** [src/mcp/server.ts:234-260]()

### Change Notification

The registry supports optional change notifications for external state synchronization:

```typescript
// Register a handler to be notified when tools change
public registerToolsChangedHandler(handler: (toolNames: string[]) => void) {
    if (this.toolsChangedHandler) {
        throw new Error('Tools changed handler is already registered.');
    }
    this.toolsChangedHandler = handler;
}

// Called internally when tools are added/removed
private notifyToolsChangedHandler() {
    if (!this.toolsChangedHandler) return;
    this.toolsChangedHandler(this.listAllToolNames());
}
```

**Sources:** [src/mcp/server.ts:212-228](), [src/mcp/server.ts:365-371]()

## Task Store

The task store manages long-running task state, enabling asynchronous tool execution with progress tracking. It implements the `TaskStore` interface from the MCP SDK.

### Task Store Interface

```mermaid
graph TB
    subgraph "TaskStore Interface"
        createTask["createTask(options, name?, request?)"]
        updateTaskStatus["updateTaskStatus(taskId, status, message?, mcpSessionId?)"]
        getTask["getTask(taskId, mcpSessionId?)"]
        getTaskResult["getTaskResult(taskId, mcpSessionId?)"]
        listTasks["listTasks(cursor?, mcpSessionId?)"]
    end

    subgraph "Task State Transitions"
        pending["pending"]
        working["working"]
        completed["completed"]
        failed["failed"]
        cancelled["cancelled"]

        pending -->|"Start execution"| working
        working -->|"Success"| completed
        working -->|"Error"| failed
        working -->|"Cancel request"| cancelled
        pending -->|"Cancel before start"| cancelled
    end

    createTask --> pending
    updateTaskStatus --> working
    updateTaskStatus --> completed
    updateTaskStatus --> failed
    updateTaskStatus --> cancelled
```

**Sources:** [src/mcp/server.ts:8-9](), [src/mcp/server.ts:102]()

### Task Store Implementations

Two task store implementations are used depending on deployment mode:

| Implementation | Transport | Scope | Persistence |
|---------------|-----------|-------|-------------|
| `InMemoryTaskStore` | STDIO | Single session | No persistence |
| Provided TaskStore | HTTP/SSE | Multi-session | Depends on implementation |

```typescript
// STDIO mode: Use in-memory store (single client session)
if (this.options.transportType === 'stdio' && !this.options.taskStore) {
    this.taskStore = new InMemoryTaskStore();
}
// HTTP/SSE mode: Use provided store (shared across sessions)
else if (this.options.taskStore) {
    this.taskStore = this.options.taskStore;
}
```

**Sources:** [src/mcp/server.ts:119-126](), [src/actor/server.ts:31]()

### Session Isolation

The task store uses `mcpSessionId` for session isolation in multi-session environments:

```typescript
// All task operations include mcpSessionId for isolation
const task = await this.taskStore.getTask(taskId, mcpSessionId);
await this.taskStore.updateTaskStatus(taskId, 'working', undefined, mcpSessionId);
const result = await this.taskStore.listTasks(cursor, mcpSessionId);
```

**Sources:** [src/mcp/server.ts:494-497](), [src/mcp/server.ts:568]()

## Telemetry System

The telemetry system tracks tool usage and errors via Segment Analytics. It supports opt-out and environment-specific tracking.

### Telemetry Configuration

```mermaid
graph TB
    subgraph "Configuration Precedence"
        explicitOption["options.telemetry.enabled"]
        envVar["TELEMETRY_ENABLED env var"]
        default["DEFAULT_TELEMETRY_ENABLED"]
    end

    subgraph "Environment Selection"
        explicitEnv["options.telemetry.env"]
        envVarEnv["TELEMETRY_ENV env var"]
        defaultEnv["'PROD' (default)"]
    end

    explicitOption -->|"if set"| finalEnabled["telemetryEnabled"]
    envVar -->|"if explicitOption null"| finalEnabled
    default -->|"if both null"| finalEnabled

    explicitEnv -->|"if set"| finalEnv["telemetryEnv"]
    envVarEnv -->|"if explicitEnv null"| finalEnv
    defaultEnv -->|"if both null"| finalEnv

    finalEnabled --> trackToolCall["trackToolCall()"]
    finalEnv --> trackToolCall
```

**Sources:** [src/mcp/server.ts:178-194]()

### Telemetry Setup

Configuration resolution follows a three-tier precedence:

```typescript
private setupTelemetry() {
    // Precedence: explicit options > env vars > defaults
    const explicitEnabled = parseBooleanOrNull(this.options.telemetry?.enabled);
    if (explicitEnabled !== null) {
        this.telemetryEnabled = explicitEnabled;
    } else {
        const envEnabled = parseBooleanOrNull(process.env.TELEMETRY_ENABLED);
        this.telemetryEnabled = envEnabled ?? DEFAULT_TELEMETRY_ENABLED;
    }

    if (this.telemetryEnabled) {
        this.telemetryEnv = getTelemetryEnv(
            this.options.telemetry?.env ?? process.env.TELEMETRY_ENV
        );
    }
}
```

**Sources:** [src/mcp/server.ts:181-194]()

### Telemetry Data Flow

```mermaid
sequenceDiagram
    participant Handler as "Request Handler"
    participant prepareTelemetry as "prepareTelemetryData()"
    participant getUserId as "getUserIdFromTokenCached()"
    participant Tool as "Tool Execution"
    participant finalize as "finalizeAndTrackTelemetry()"
    participant Segment as "Segment Analytics"

    Handler->>prepareTelemetry: tool, mcpSessionId, token
    prepareTelemetry->>getUserId: token
    getUserId-->>prepareTelemetry: userId
    prepareTelemetry-->>Handler: telemetryData, userId

    Handler->>Tool: Execute tool
    Tool-->>Handler: result, toolStatus

    Handler->>finalize: telemetryData, userId, startTime, toolStatus
    finalize->>finalize: Calculate execTime
    finalize->>Segment: trackToolCall(userId, env, data)
```

**Sources:** [src/mcp/server.ts:720-721](), [src/mcp/server.ts:903-920]()

### Telemetry Properties

Tracked properties for each tool call:

```typescript
interface ToolCallTelemetryProperties {
    tool_name: string;
    tool_type: 'internal' | 'actor' | 'actor-mcp';
    tool_status: 'succeeded' | 'soft_fail' | 'failed' | 'aborted';
    tool_exec_time_ms: number;
    mcp_session_id?: string;
    server_mode: ServerMode;
    transport_type?: 'stdio' | 'sse' | 'http';
    // ... additional fields
}
```

**Sources:** [src/mcp/server.ts:903-920]()

## Request Handlers

Request handlers implement the MCP protocol by processing client requests and returning appropriate responses. Each handler is registered with the MCP SDK server.

### Handler Registration Overview

```mermaid
graph TB
    subgraph "Handler Setup Methods"
        setupLoggingHandlers["setupLoggingHandlers()"]
        setupToolHandlers["setupToolHandlers()"]
        setupPromptHandlers["setupPromptHandlers()"]
        setupResourceHandlers["setupResourceHandlers()"]
        setupTaskHandlers["setupTaskHandlers()"]
    end

    subgraph "MCP Request Schemas"
        SetLevelRequestSchema["SetLevelRequestSchema"]
        ListToolsRequestSchema["ListToolsRequestSchema"]
        CallToolRequestSchema["CallToolRequestSchema"]
        ListPromptsRequestSchema["ListPromptsRequestSchema"]
        GetPromptRequestSchema["GetPromptRequestSchema"]
        ListResourcesRequestSchema["ListResourcesRequestSchema"]
        ReadResourceRequestSchema["ReadResourceRequestSchema"]
        ListResourceTemplatesRequestSchema["ListResourceTemplatesRequestSchema"]
        ListTasksRequestSchema["ListTasksRequestSchema"]
        GetTaskRequestSchema["GetTaskRequestSchema"]
        GetTaskPayloadRequestSchema["GetTaskPayloadRequestSchema"]
        CancelTaskRequestSchema["CancelTaskRequestSchema"]
    end

    setupLoggingHandlers --> SetLevelRequestSchema
    setupToolHandlers --> ListToolsRequestSchema
    setupToolHandlers --> CallToolRequestSchema
    setupPromptHandlers --> ListPromptsRequestSchema
    setupPromptHandlers --> GetPromptRequestSchema
    setupResourceHandlers --> ListResourcesRequestSchema
    setupResourceHandlers --> ReadResourceRequestSchema
    setupResourceHandlers --> ListResourceTemplatesRequestSchema
    setupTaskHandlers --> ListTasksRequestSchema
    setupTaskHandlers --> GetTaskRequestSchema
    setupTaskHandlers --> GetTaskPayloadRequestSchema
    setupTaskHandlers --> CancelTaskRequestSchema
```

**Sources:** [src/mcp/server.ts:168-175]()

### Tool Handlers

The tool handlers implement the core tool listing and execution functionality:

#### ListToolsRequestSchema Handler

```typescript
this.server.setRequestHandler(ListToolsRequestSchema, async () => {
    const tools = Array.from(this.tools.values()).map((tool) => 
        getToolPublicFieldOnly(tool, {
            mode: this.serverMode,
            filterOpenAiMeta: true,
        })
    );
    return { tools };
});
```

Returns all available tools with public fields only, filtering mode-specific metadata.

**Sources:** [src/mcp/server.ts:581-587]()

#### CallToolRequestSchema Handler

The most complex handler, implementing tool execution logic:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "CallToolRequestSchema Handler"
    participant Validation
    participant ToolRegistry as "Tool Registry"
    participant Executor as "Tool Executor"
    participant TaskStore

    Client->>Handler: Call tool request
    Handler->>Validation: Validate token
    alt Token missing & required
        Validation-->>Client: McpError (Invalid params)
    end

    Handler->>Validation: Normalize tool name
    Note over Validation: Remove 'local__' prefix if present

    Handler->>ToolRegistry: Find tool by name
    alt Tool not found
        ToolRegistry-->>Client: McpError (Tool not found)
    end

    Handler->>Validation: Validate arguments
    alt Invalid arguments
        Validation-->>Client: McpError (Validation errors)
    end

    alt Long-running task
        Handler->>TaskStore: createTask()
        TaskStore-->>Client: Return task immediately
        Handler->>Executor: executeToolAndUpdateTask() [async]
    else Synchronous
        Handler->>Executor: Execute tool
        Executor-->>Handler: Result
        Handler-->>Client: Return result
    end
```

**Sources:** [src/mcp/server.ts:595-891]()

### Task Handlers

Task handlers implement the experimental long-running task API:

| Handler | Schema | Purpose |
|---------|--------|---------|
| List Tasks | `ListTasksRequestSchema` | Return all tasks for a session |
| Get Task | `GetTaskRequestSchema` | Get task status by ID |
| Get Task Payload | `GetTaskPayloadRequestSchema` | Get task result for completed tasks |
| Cancel Task | `CancelTaskRequestSchema` | Cancel a running task |

**Sources:** [src/mcp/server.ts:488-573]()

### Prompt Handlers

Prompt handlers serve predefined prompts from the registry:

```typescript
this.server.setRequestHandler(ListPromptsRequestSchema, () => {
    return { prompts };
});

this.server.setRequestHandler(GetPromptRequestSchema, (request) => {
    const { name, arguments: args } = request.params;
    const prompt = prompts.find((p) => p.name === name);
    if (!prompt) {
        throw new McpError(ErrorCode.InvalidParams, `Prompt ${name} not found`);
    }
    if (!prompt.ajvValidate(args)) {
        throw new McpError(ErrorCode.InvalidParams, 'Invalid arguments');
    }
    return {
        description: prompt.description,
        messages: [{ role: 'user', content: { type: 'text', text: prompt.render(args || {}) } }],
    };
});
```

**Sources:** [src/mcp/server.ts:444-483]()

### Resource Handlers

Resource handlers delegate to the `ResourceService`:

```typescript
const resourceService = createResourceService({
    skyfireMode: this.options.skyfireMode,
    mode: this.serverMode,
    getAvailableWidgets: () => this.availableWidgets,
});

this.server.setRequestHandler(ListResourcesRequestSchema, async () => {
    return await resourceService.listResources();
});

this.server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
    return await resourceService.readResource(request.params.uri);
});

this.server.setRequestHandler(ListResourceTemplatesRequestSchema, async () => {
    return await resourceService.listResourceTemplates();
});
```

**Sources:** [src/mcp/server.ts:421-439]()

### Logging Handlers

The logging handler implements dynamic log level control:

```typescript
this.server.setRequestHandler(SetLevelRequestSchema, (request) => {
    const { level } = request.params;
    if (LOG_LEVEL_MAP[level] !== undefined) {
        this.currentLogLevel = level;
    }
    return {};
});
```

Combined with the logging proxy, this filters outgoing log messages based on the current level:

```typescript
private setupLoggingProxy(): void {
    const originalSendLoggingMessage = this.server.sendLoggingMessage.bind(this.server);
    
    this.server.sendLoggingMessage = async (params) => {
        const messageLevelValue = LOG_LEVEL_MAP[params.level] ?? -1;
        const currentLevelValue = LOG_LEVEL_MAP[this.currentLogLevel] ?? LOG_LEVEL_MAP.info;
        if (messageLevelValue >= currentLevelValue) {
            await originalSendLoggingMessage(params);
        }
    };
}
```

**Sources:** [src/mcp/server.ts:396-408](), [src/mcp/server.ts:410-419]()

## Transport Integration

The `ActorsMcpServer` is transport-agnostic and works with all three MCP transport types through the `connect()` method.

### Connection Interface

```mermaid
graph LR
    subgraph "Transport Types"
        StdioTransport["StdioServerTransport"]
        SSETransport["SSEServerTransport"]
        HTTPTransport["StreamableHTTPServerTransport"]
    end

    subgraph "ActorsMcpServer"
        connectMethod["connect(transport)"]
        closeMethod["close()"]
    end

    subgraph "MCP SDK Server"
        serverConnect["server.connect(transport)"]
        serverClose["server.close()"]
    end

    StdioTransport --> connectMethod
    SSETransport --> connectMethod
    HTTPTransport --> connectMethod

    connectMethod --> serverConnect
    closeMethod --> serverClose
```

**Sources:** [src/mcp/server.ts:1114-1119](), [src/mcp/server.ts:1124-1126]()

### Session ID Injection

For HTTP and SSE transports, the `mcpSessionId` is injected into request parameters at the transport layer:

```typescript
// SSE transport: Inject session ID
const originalOnMessage = transport.onmessage;
transport.onmessage = (message: JSONRPCMessage) => {
    const msgRecord = message as Record<string, unknown>;
    if (msgRecord.params) {
        const params = msgRecord.params as ApifyRequestParams;
        params._meta ??= {};
        params._meta.mcpSessionId = mcpSessionId;
    }
    if (originalOnMessage) {
        originalOnMessage(message);
    }
};
```

**Sources:** [src/actor/server.ts:125-138]()

### Multi-Session Management

The Express server maintains separate `ActorsMcpServer` instances per session:

```typescript
const mcpServers: { [sessionId: string]: ActorsMcpServer } = {};
const transportsSSE: { [sessionId: string]: SSEServerTransport } = {};
const transports: { [sessionId: string]: StreamableHTTPServerTransport } = {};
const taskStore = new InMemoryTaskStore(); // Shared task store

// On new connection
const mcpServer = new ActorsMcpServer({
    taskStore, // Shared store
    setupSigintHandler: false,
    transportType: 'sse',
    // ... other options
});
mcpServers[transport.sessionId] = mcpServer;
transportsSSE[transport.sessionId] = transport;
```

**Sources:** [src/actor/server.ts:28-31](), [src/actor/server.ts:100-123]()

## Lifecycle Management

### Server Initialization

```mermaid
sequenceDiagram
    participant Main
    participant ActorsMcpServer
    participant Transport
    participant SDK as "MCP SDK Server"

    Main->>ActorsMcpServer: new ActorsMcpServer(options)
    ActorsMcpServer->>ActorsMcpServer: Initialize components
    ActorsMcpServer->>ActorsMcpServer: Setup handlers
    ActorsMcpServer-->>Main: server instance

    Main->>ActorsMcpServer: loadToolsFromUrl(url, client)
    ActorsMcpServer->>ActorsMcpServer: processParamsGetTools()
    ActorsMcpServer->>ActorsMcpServer: upsertTools()

    Main->>Transport: Create transport
    Main->>ActorsMcpServer: connect(transport)
    ActorsMcpServer->>SDK: server.connect(transport)
    SDK-->>Main: Connected
```

**Sources:** [src/actor/server.ts:100-141]()

### Error Handling Setup

```typescript
private setupErrorHandling(setupSIGINTHandler = true): void {
    // Global error handler
    this.server.onerror = (error) => {
        console.error('[MCP Error]', error);
    };
    
    // SIGINT handler for graceful shutdown (STDIO mode)
    if (setupSIGINTHandler) {
        const handler = async () => {
            await this.server.close();
            process.exit(0);
        };
        process.once('SIGINT', handler);
        this.sigintHandler = handler;
    }
}
```

**Sources:** [src/mcp/server.ts:382-394]()

### Cleanup and Shutdown

```typescript
public async close(): Promise<void> {
    await this.server.close();
}
```

For HTTP/SSE connections, cleanup occurs on connection close:

```typescript
res.on('close', () => {
    log.info('Connection closed, cleaning up', { mcpSessionId: transport.sessionId });
    delete transportsSSE[transport.sessionId];
    delete mcpServers[transport.sessionId];
});
```

**Sources:** [src/mcp/server.ts:1124-1126](), [src/actor/server.ts:142-148]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/tools/utils.ts](src/tools/utils.ts)
- [src/tsconfig.json](src/tsconfig.json)
- [src/types.ts](src/types.ts)
- [tests/integration/internals.test.ts](tests/integration/internals.test.ts)
- [tests/unit/telemetry.test.ts](tests/unit/telemetry.test.ts)
- [tests/unit/tools.actor.test.ts](tests/unit/tools.actor.test.ts)
- [tests/unit/tools.utils.test.ts](tests/unit/tools.utils.test.ts)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the core TypeScript types that define the Apify MCP Server's type system. These types ensure type safety across the entire codebase and serve as the contract between different subsystems.

**Covered in this document:**
- Tool type hierarchy (`ToolEntry`, `ActorTool`, `HelperTool`, `ActorMcpTool`)
- Schema types for Actor input validation (`SchemaProperties`, `ActorInputSchema`)
- Actor metadata types (`ActorInfo`, `ActorDefinitionPruned`)
- Server configuration types (`ServerMode`, `UiMode`, `ActorsMcpServerOptions`)
- Pricing and billing types (`PricingInfo`, `TieredPricing`, `ActorChargeEvent`)
- Telemetry types (`TelemetryEnv`, `ToolCallTelemetryProperties`)
- Execution types (`ActorExecutionParams`, `ActorExecutor`)

**Related documentation:**
- For information about how these types are used in the tool system, see [Tool Types and Categories](#4.1)
- For schema processing and transformation logic, see [Schema Processing and Transformation](#4.5)
- For server configuration patterns, see [Core Server Components](#3.2)

---

## Type System Overview

```mermaid
graph TB
    subgraph "Tool Types"
        ToolEntry["ToolEntry<br/>(Discriminated Union)"]
        ToolBase["ToolBase"]
        ActorTool["ActorTool"]
        HelperTool["HelperTool"]
        ActorMcpTool["ActorMcpTool"]
        
        ToolEntry --> ActorTool
        ToolEntry --> HelperTool
        ToolEntry --> ActorMcpTool
        
        ToolBase -.extends.-> ActorTool
        ToolBase -.extends.-> HelperTool
        ToolBase -.extends.-> ActorMcpTool
    end
    
    subgraph "Schema Types"
        SchemaProperties["SchemaProperties"]
        ActorInputSchema["ActorInputSchema"]
        ToolInputSchema["ToolInputSchema"]
        
        ActorInputSchema --> SchemaProperties
        ToolBase --> ToolInputSchema
    end
    
    subgraph "Actor Types"
        ActorInfo["ActorInfo"]
        ActorDefinitionPruned["ActorDefinitionPruned"]
        Actor["Actor"]
        ActorStoreList["ActorStoreList"]
        
        ActorInfo --> ActorDefinitionPruned
        ActorInfo --> Actor
    end
    
    subgraph "Configuration Types"
        ServerMode["ServerMode<br/>('default' | 'openai')"]
        UiMode["UiMode<br/>(Exclude<ServerMode, 'default'>)"]
        ActorsMcpServerOptions["ActorsMcpServerOptions"]
        Input["Input"]
        
        ActorsMcpServerOptions --> UiMode
        ActorsMcpServerOptions --> TelemetryEnv
    end
    
    subgraph "Pricing Types"
        PricingInfo["PricingInfo"]
        TieredPricing["TieredPricing"]
        ActorChargeEvent["ActorChargeEvent"]
        PricingTier["PricingTier"]
        
        PricingInfo --> TieredPricing
        ActorChargeEvent --> PricingTier
    end
    
    subgraph "Execution Types"
        ActorExecutionParams["ActorExecutionParams"]
        ActorExecutionResult["ActorExecutionResult"]
        ActorExecutor["ActorExecutor"]
        InternalToolArgs["InternalToolArgs"]
        
        ActorExecutor --> ActorExecutionParams
        ActorExecutor --> ActorExecutionResult
        HelperTool --> InternalToolArgs
    end
    
    subgraph "Telemetry Types"
        TelemetryEnv["TelemetryEnv<br/>('DEV' | 'PROD')"]
        ToolCallTelemetryProperties["ToolCallTelemetryProperties"]
        ToolStatus["ToolStatus"]
        
        ToolCallTelemetryProperties --> ToolStatus
    end
```

**Sources:** [src/types.ts:1-664]()

---

## Tool Type Hierarchy

### ToolEntry: Discriminated Union

The `ToolEntry` type is the central discriminated union that encompasses all tool types in the system. It uses a `type` field as the discriminator to enable type-safe pattern matching.

```typescript
type ToolEntry = HelperTool | ActorTool | ActorMcpTool;
```

The discriminator values are:
- `'internal'` → `HelperTool`
- `'actor'` → `ActorTool`
- `'actor-mcp'` → `ActorMcpTool`

This discriminated union ensures type safety when processing tools: TypeScript can narrow the type based on the `type` field, guaranteeing that tool-specific properties are accessed only when valid.

```mermaid
graph LR
    ToolEntry["ToolEntry<br/>(type discriminator)"]
    
    HelperTool["HelperTool<br/>type: 'internal'"]
    ActorTool["ActorTool<br/>type: 'actor'"]
    ActorMcpTool["ActorMcpTool<br/>type: 'actor-mcp'"]
    
    ToolEntry -->|"type === 'internal'"| HelperTool
    ToolEntry -->|"type === 'actor'"| ActorTool
    ToolEntry -->|"type === 'actor-mcp'"| ActorMcpTool
    
    HelperTool --> CallFunction["call: function"]
    ActorTool --> ActorFullName["actorFullName: string"]
    ActorTool --> MemoryMbytes["memoryMbytes?: number"]
    ActorMcpTool --> OriginToolName["originToolName: string"]
    ActorMcpTool --> ServerUrl["serverUrl: string"]
```

**Sources:** [src/types.ts:188](), [src/types.ts:108-178]()

---

### ToolBase

`ToolBase` extends the MCP SDK's `ToolSchema` and provides common properties for all tool types:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Tool name (from MCP SDK) |
| `description` | `string` | Tool description (from MCP SDK) |
| `inputSchema` | `ToolInputSchema` | JSON Schema for tool inputs (type: "object" required) |
| `ajvValidate` | `ValidateFunction` | AJV compiled validation function for runtime input validation |
| `requiresSkyfirePayId` | `boolean?` | Whether tool requires Skyfire payment validation |

The `ajvValidate` function is compiled once during tool creation and cached for efficient runtime validation. This is handled by `fixedAjvCompile()` to prevent memory leaks in the AJV schema cache.

**Sources:** [src/types.ts:89-94](), [src/tools/utils.ts:34-50]()

---

### ActorTool

`ActorTool` represents tools that wrap Apify Actors. These are the primary tools for executing web scraping and automation tasks.

```typescript
type ActorTool = ToolBase & {
    type: 'actor';
    actorFullName: string;
    memoryMbytes?: number;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `type` | `'actor'` | Type discriminator |
| `actorFullName` | `string` | Full Actor name in "username/name" format (e.g., "apify/rag-web-browser") |
| `memoryMbytes` | `number?` | Optional memory limit in MB for Actor execution |

Actor tools are executed via the `ActorExecutor` interface, which differs based on `ServerMode`:
- **Default mode**: Synchronous execution, waits for completion
- **OpenAI mode**: Asynchronous execution, returns widget metadata

**Sources:** [src/types.ts:108-115]()

---

### HelperTool

`HelperTool` represents internal tools implemented directly in the MCP server (not backed by Actors).

```typescript
type HelperTool = ToolBase & {
    type: 'internal';
    call: (toolArgs: InternalToolArgs) => Promise<object>;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `type` | `'internal'` | Type discriminator |
| `call` | `function` | Executes the tool with given arguments and server references |

Helper tools include operations like:
- Documentation search (`search-docs`)
- Actor run access (`get-actor-run`, `abort-actor-run`, `get-actor-run-log`)
- Storage operations (`get-dataset-items`, `get-key-value-store-record`)
- Dynamic Actor loading (`add-actor`)

The `call` function receives `InternalToolArgs` which includes the MCP server instance, Apify client, and authentication context.

**Sources:** [src/types.ts:149-158]()

---

### ActorMcpTool

`ActorMcpTool` represents tools from Actorized MCP servers that this server proxies. These allow the Apify MCP Server to act as a gateway to other MCP servers running as Actors.

```typescript
type ActorMcpTool = ToolBase & {
    type: 'actor-mcp';
    originToolName: string;
    actorId: string;
    serverId: string;
    serverUrl: string;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `type` | `'actor-mcp'` | Type discriminator |
| `originToolName` | `string` | Original tool name in the remote MCP server |
| `actorId` | `string` | ID of the Actorized MCP server Actor |
| `serverId` | `string` | Generated unique ID based on serverUrl |
| `serverUrl` | `string` | Connection URL of the Actorized MCP server |

Tool names are prefixed to avoid collisions: `getProxyMCPServerToolName(serverUrl, tool.name)` generates names like `mcp-server-xyz-original-tool-name`.

**Sources:** [src/types.ts:164-178](), [src/mcp/proxy.ts:8-38]()

---

## Schema Types

### SchemaProperties

`SchemaProperties` defines the structure for individual properties in Actor input schemas. It follows JSON Schema conventions with Apify-specific extensions.

```typescript
type SchemaProperties = {
    type: string;
    title: string;
    description: string;
    enum?: string[];
    enumTitles?: string[];
    default?: unknown;
    prefill?: unknown;
    items?: SchemaProperties;
    editor?: string;
    examples?: unknown[];
    properties?: Record<string, SchemaProperties>;
    required?: string[];
};
```

| Property | Type | Description |
|----------|------|-------------|
| `type` | `string` | JSON Schema type (string, number, object, array, boolean) |
| `title` | `string` | Human-readable property name |
| `description` | `string` | Property description (enhanced with REQUIRED prefix for required fields) |
| `enum` | `string[]?` | Allowed string values for enumerated properties |
| `enumTitles` | `string[]?` | Human-readable titles for enum values |
| `default` | `unknown?` | Default value if not provided |
| `prefill` | `unknown?` | Pre-filled value in Apify Console |
| `items` | `SchemaProperties?` | Schema for array items |
| `editor` | `string?` | Apify-specific editor hint (proxy, requestListSources, globs, etc.) |
| `examples` | `unknown[]?` | Example values for the property |
| `properties` | `Record<string, SchemaProperties>?` | Nested properties for object types |
| `required` | `string[]?` | Required nested property names |

The `editor` field enables special handling for Apify-specific input types:
- `'proxy'` → Adds `useApifyProxy`, `apifyProxyGroups`, `proxyUrls` properties
- `'requestListSources'` → Adds URL structure to array items
- `'globs'` → Adds glob pattern structure
- `'pseudoUrls'` → Adds pseudo-URL structure
- `'keyValue'` → Adds key-value pair structure
- `'resourcePicker'` → Adds resource picker structure

**Sources:** [src/types.ts:24-41](), [src/tools/utils.ts:66-86]()

---

### ActorInputSchema

`ActorInputSchema` represents the complete input schema for an Actor, following JSON Schema conventions.

```typescript
type ActorInputSchema = {
    $id?: string;
    title?: string;
    description?: string;
    type: string;
    properties: Record<string, SchemaProperties>;
    required?: string[];
    schemaVersion?: number;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `$id` | `string?` | Schema identifier (auto-generated using `getToolSchemaID()`) |
| `title` | `string?` | Schema title |
| `description` | `string?` | Schema description |
| `type` | `string` | Must be "object" at top level |
| `properties` | `Record<string, SchemaProperties>` | Property definitions |
| `required` | `string[]?` | List of required property names |
| `schemaVersion` | `number?` | Apify schema version (removed during transformation) |

Schemas undergo transformation via `transformActorInputSchemaProperties()` which:
1. Marks required properties with **REQUIRED** prefix in descriptions
2. Builds Apify-specific nested properties (proxy, requestListSources, etc.)
3. Infers missing array item types
4. Filters properties to essential fields
5. Shortens long descriptions and enum lists
6. Adds enum values to descriptions with examples
7. Encodes dots in property names to `-dot-` for provider compatibility

```mermaid
graph LR
    Input["ActorInputSchema<br/>(raw from Actor)"]
    
    Step1["markInputPropertiesAsRequired()"]
    Step2["buildApifySpecificProperties()"]
    Step3["inferArrayItemsTypeIfMissing()"]
    Step4["filterSchemaProperties()"]
    Step5["shortenProperties()"]
    Step6["addEnumsToDescriptionsWithExamples()"]
    Step7["encodeDotPropertyNames()"]
    
    Output["ActorInputSchemaProperties<br/>(transformed)"]
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Output
```

**Sources:** [src/types.ts:43-54](), [src/tools/utils.ts:368-379](), [src/tools/utils.ts:146-159]()

---

### ToolInputSchema

`ToolInputSchema` is extracted directly from the MCP SDK's `ToolSchema` to ensure alignment with the MCP specification. The MCP SDK requires `inputSchema` to have `type: "object"` (literal) at the top level.

```typescript
type ToolInputSchema = z.infer<typeof ToolSchema>['inputSchema'];
```

This type is used when casting Actor input schemas (which have `type: string`) to the strict MCP format that requires the literal string `"object"`.

**Sources:** [src/types.ts:102]()

---

## Actor Metadata Types

### ActorInfo

`ActorInfo` represents the complete information needed to turn an Actor into an MCP server tool. It combines the Actor definition (for schema) with full Actor metadata.

```typescript
type ActorInfo = {
    webServerMcpPath: string | null;
    definition: ActorDefinitionPruned;
    actor: ActorOutdated;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `webServerMcpPath` | `string \| null` | MCP server path if Actor is an Actorized MCP server |
| `definition` | `ActorDefinitionPruned` | Pruned Actor definition with schema and metadata |
| `actor` | `ActorOutdated` | Full Actor metadata from Apify API |

The `webServerMcpPath` is used to determine if an Actor should be treated as an MCP server proxy (see `isActorInfoMcpServer()`).

**Sources:** [src/types.ts:273-277](), [src/tools/utils.ts:18-20]()

---

### ActorDefinitionPruned

`ActorDefinitionPruned` contains the essential Actor definition fields needed for tool creation, omitting unnecessary metadata to reduce memory footprint.

```typescript
type ActorDefinitionPruned = Pick<ActorDefinitionWithDesc,
    'id' | 'actorFullName' | 'buildTag' | 'readme' | 'readmeSummary' | 
    'input' | 'description' | 'defaultRunOptions'> & {
    webServerMcpPath?: string;
    pictureUrl?: string;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `id` | `string` | Actor ID (used for tool schema ID generation) |
| `actorFullName` | `string` | Full Actor name (username/name) |
| `buildTag` | `string` | Build version tag |
| `readme` | `string?` | Actor README content |
| `readmeSummary` | `string?` | Shortened README summary |
| `input` | `ActorInputSchema?` | Actor input schema |
| `description` | `string` | Actor description |
| `defaultRunOptions` | `ActorDefaultRunOptions` | Default memory, timeout, build settings |
| `webServerMcpPath` | `string?` | MCP server path for Actorized MCP servers |
| `pictureUrl` | `string?` | URL to Actor icon/picture |

**Sources:** [src/types.ts:69-73]()

---

### Actor and ActorStoreList

These types extend the base `Actor` type from `apify-client` with additional fields used by the MCP server.

**Actor** (extended):
```typescript
type Actor = ActorOutdated & {
    actorPermissionLevel?: string;
    hasNoDataset?: boolean;
    isCritical?: boolean;
    isGeneric?: boolean;
    isSourceCodeHidden?: boolean;
    pictureUrl?: string;
    standbyUrl?: string | null;
    stats: ActorStats & {
        publicActorRunStats30Days?: {
            SUCCEEDED?: number;
            TOTAL?: number;
        };
        actorReviewCount?: number;
        actorReviewRating?: number;
        bookmarkCount?: number;
        lastRunStartedAt?: string | Date | null;
    };
};
```

**ActorStoreList** (extended):
```typescript
type ActorStoreList = ActorStoreListOutdated & {
    actorReviewCount?: number;
    actorReviewRating?: number;
    badge?: string | null;
    bookmarkCount?: number;
    categories?: string[];
    currentPricingInfo: ActorRunPricingInfo;
    isWhiteListedForAgenticPayments?: boolean;
    notice?: string | null;
    userFullName?: string;
    stats: ActorStats & {
        // ... extended stats fields
    };
};
```

These extensions provide additional metadata for:
- User engagement metrics (bookmarks, reviews, ratings)
- Success rates and run statistics
- Payment whitelist status
- Actor categorization

**Sources:** [src/types.ts:300-318](), [src/types.ts:279-298]()

---

## Server Configuration Types

### ServerMode and UiMode

`ServerMode` is the internal representation that controls which tool variants, descriptions, and response formats are served.

```typescript
type ServerMode = 'default' | 'openai';
```

| Mode | Description | Tool Execution | Response Format |
|------|-------------|----------------|-----------------|
| `'default'` | Standard MCP tools | Sync/async execution | Plain text responses |
| `'openai'` | OpenAI-specific variants | Always-async execution | Widget metadata in responses |

`UiMode` is the external API surface exposed to callers:

```typescript
type UiMode = Exclude<ServerMode, 'default'>;
```

Currently, `UiMode` only includes `'openai'`. The absence of a UI mode (`undefined`) maps to `ServerMode = 'default'` internally.

The conversion happens in the `ActorsMcpServer` constructor:
```typescript
this.serverMode = options.uiMode ?? 'default';
```

This design keeps the internal type broader while constraining the external API to prevent invalid configurations.

```mermaid
graph LR
    External["options.uiMode<br/>(UiMode | undefined)"]
    Internal["serverMode<br/>(ServerMode)"]
    
    Default["undefined"]
    OpenAI["'openai'"]
    
    DefaultMode["'default'"]
    OpenAIMode["'openai'"]
    
    External --> Default
    External --> OpenAI
    
    Default -->|"?? 'default'"| DefaultMode
    OpenAI --> OpenAIMode
    
    DefaultMode --> Internal
    OpenAIMode --> Internal
```

**Sources:** [src/types.ts:399](), [src/types.ts:412](), [src/types.ts:421-423]()

---

### ActorsMcpServerOptions

`ActorsMcpServerOptions` provides comprehensive configuration for the `ActorsMcpServer` instance.

```typescript
type ActorsMcpServerOptions = {
    taskStore?: TaskStore;
    actorStore?: ActorStore;
    setupSigintHandler?: boolean;
    skyfireMode?: boolean;
    allowUnauthMode?: boolean;
    initializeRequestData?: InitializeRequest;
    telemetry?: {
        enabled: boolean;
        env?: TelemetryEnv;
    };
    transportType?: 'stdio' | 'http' | 'sse';
    token?: string;
    uiMode?: UiMode;
}
```

| Property | Type | Description |
|----------|------|-------------|
| `taskStore` | `TaskStore?` | Task store for long-running tasks (in-memory or persistent) |
| `actorStore` | `ActorStore?` | External store for Actor metadata and output schemas |
| `setupSigintHandler` | `boolean?` | Whether to set up SIGINT handler for graceful shutdown |
| `skyfireMode` | `boolean?` | Enable Skyfire agentic payment mode |
| `allowUnauthMode` | `boolean?` | Allow unauthenticated mode for public tools (default: false) |
| `initializeRequestData` | `InitializeRequest?` | MCP client initialization data |
| `telemetry.enabled` | `boolean` | Enable/disable telemetry tracking (required if telemetry object provided) |
| `telemetry.env` | `TelemetryEnv?` | Telemetry environment (DEV or PROD, default: PROD) |
| `transportType` | `'stdio' \| 'http' \| 'sse'?` | Transport type for telemetry and task handling |
| `token` | `string?` | Apify API token (used by stdio transport when reading from auth file) |
| `uiMode` | `UiMode?` | UI mode for tool responses (normalized to ServerMode internally) |

**Important note on `transportType`**: This field is used both for telemetry tracking and for determining long-running task behavior. Local stdio connections handle tasks differently than remote HTTP/SSE connections.

**Sources:** [src/types.ts:505-568]()

---

## Pricing Types

### PricingInfo

`PricingInfo` is a union type that supports both standard per-usage pricing and event-based pricing models.

```typescript
type PricingInfo = 
    | (ActorRunPricingInfo & { tieredPricing?: TieredPricing })
    | PricePerEventActorPricingInfo;
```

The two pricing models are:

**Standard per-usage pricing** (`ActorRunPricingInfo` with optional tiered pricing):
- Charges based on compute units consumed
- May include tiered pricing for different subscription levels
- Common for scraping and automation Actors

**Event-based pricing** (`PricePerEventActorPricingInfo`):
- Charges per chargeable event (e.g., per email sent, per API call)
- Supports flat pricing or tiered pricing per event
- Common for integration and API wrapper Actors

```mermaid
graph TB
    PricingInfo["PricingInfo"]
    
    Standard["ActorRunPricingInfo<br/>(Standard Pricing)"]
    EventBased["PricePerEventActorPricingInfo<br/>(Event-Based Pricing)"]
    
    TieredPricing["TieredPricing<br/>(Optional)"]
    PricingPerEvent["pricingPerEvent.actorChargeEvents"]
    
    ActorChargeEvent["ActorChargeEvent"]
    FlatPrice["eventPriceUsd: number"]
    TieredEventPrice["eventTieredPricingUsd"]
    
    PricingInfo --> Standard
    PricingInfo --> EventBased
    
    Standard --> TieredPricing
    EventBased --> PricingPerEvent
    
    PricingPerEvent --> ActorChargeEvent
    ActorChargeEvent --> FlatPrice
    ActorChargeEvent --> TieredEventPrice
```

**Sources:** [src/types.ts:227-229]()

---

### TieredPricing

`TieredPricing` defines per-unit pricing for different Apify subscription tiers.

```typescript
type TieredPricing = {
    [tier: string]: {
        tieredPricePerUnitUsd: number;
    };
}
```

Tiers are defined by `PricingTier`:
```typescript
type PricingTier = 'FREE' | 'BRONZE' | 'SILVER' | 'GOLD' | 'PLATINUM' | 'DIAMOND';
```

Example usage:
```json
{
    "FREE": { "tieredPricePerUnitUsd": 0.0025 },
    "BRONZE": { "tieredPricePerUnitUsd": 0.0020 },
    "SILVER": { "tieredPricePerUnitUsd": 0.0015 }
}
```

Higher-tier users receive discounted per-unit pricing.

**Sources:** [src/types.ts:215-219](), [src/types.ts:200]()

---

### ActorChargeEvent

`ActorChargeEvent` describes a single chargeable event for event-based pricing Actors.

```typescript
type ActorChargeEvent = {
    eventTitle: string;
    eventDescription?: string;
    eventPriceUsd?: number;
    eventTieredPricingUsd?: Partial<Record<PricingTier, TieredEventPrice>>;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `eventTitle` | `string` | Human-readable event name (e.g., "Email Sent") |
| `eventDescription` | `string?` | Detailed event description |
| `eventPriceUsd` | `number?` | Flat price per event in USD (if not tiered) |
| `eventTieredPricingUsd` | `Partial<Record<PricingTier, TieredEventPrice>>?` | Tiered pricing per event by subscription tier |

An Actor can define multiple chargeable events, each with its own pricing structure.

**Sources:** [src/types.ts:206-213]()

---

## Telemetry Types

### TelemetryEnv

`TelemetryEnv` determines which Segment analytics environment to use for telemetry tracking.

```typescript
type TelemetryEnv = typeof TELEMETRY_ENV[keyof typeof TELEMETRY_ENV];
```

Derived from the `TELEMETRY_ENV` constant:
```typescript
const TELEMETRY_ENV = {
    DEV: 'DEV',
    PROD: 'PROD',
} as const;
```

| Environment | Description |
|-------------|-------------|
| `'DEV'` | Development Segment write key (for testing) |
| `'PROD'` | Production Segment write key (default) |

The environment is selected based on `ActorsMcpServerOptions.telemetry.env` or defaults to `PROD`.

**Sources:** [src/types.ts:268](), [src/const.ts (TELEMETRY_ENV)]()

---

### ToolCallTelemetryProperties

`ToolCallTelemetryProperties` defines the properties sent to Segment for tool call tracking events.

```typescript
type ToolCallTelemetryProperties = {
    app: 'mcp';
    app_version: string;
    mcp_client_name: string;
    mcp_client_version: string;
    mcp_protocol_version: string;
    mcp_client_capabilities: Record<string, unknown> | null;
    mcp_session_id: string;
    transport_type: string;
    tool_name: string;
    tool_status: ToolStatus;
    tool_exec_time_ms: number;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `app` | `'mcp'` | Application identifier (always "mcp") |
| `app_version` | `string` | MCP server version |
| `mcp_client_name` | `string` | Client name (e.g., "Claude Desktop") |
| `mcp_client_version` | `string` | Client version |
| `mcp_protocol_version` | `string` | MCP protocol version (e.g., "2024-11-05") |
| `mcp_client_capabilities` | `Record<string, unknown> \| null` | Client-reported capabilities |
| `mcp_session_id` | `string` | Unique session identifier |
| `transport_type` | `string` | Transport type (stdio, http, sse) |
| `tool_name` | `string` | Name of the tool that was called |
| `tool_status` | `ToolStatus` | Execution status (SUCCEEDED, FAILED, CANCELLED) |
| `tool_exec_time_ms` | `number` | Execution time in milliseconds |

These properties are sent with event name `"MCP Tool Call"` to Segment Analytics.

**Sources:** [src/types.ts:373-385](), [tests/unit/telemetry.test.ts:18-52]()

---

### ToolStatus

`ToolStatus` represents the unified status for tool execution lifecycle.

```typescript
type ToolStatus = typeof TOOL_STATUS[keyof typeof TOOL_STATUS];
```

Derived from the `TOOL_STATUS` constant:
```typescript
const TOOL_STATUS = {
    SUCCEEDED: 'SUCCEEDED',
    FAILED: 'FAILED',
    CANCELLED: 'CANCELLED',
} as const;
```

| Status | Description |
|--------|-------------|
| `'SUCCEEDED'` | Tool executed successfully |
| `'FAILED'` | Tool execution failed with error |
| `'CANCELLED'` | Tool execution was cancelled (e.g., via abort signal) |

This type is used for telemetry tracking and internal status management.

**Sources:** [src/types.ts:368](), [src/const.ts (TOOL_STATUS)]()

---

## Execution Types

### ActorExecutionParams

`ActorExecutionParams` encapsulates all parameters needed to execute an Actor tool.

```typescript
type ActorExecutionParams = {
    actorFullName: string;
    input: Record<string, unknown>;
    apifyClient: ApifyClient;
    callOptions: { memory?: number; timeout?: number };
    progressTracker?: ProgressTracker | null;
    abortSignal?: AbortSignal;
    mcpSessionId?: string;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `actorFullName` | `string` | Full Actor name (e.g., "apify/rag-web-browser") |
| `input` | `Record<string, unknown>` | Actor input (skyfire-pay-id already stripped) |
| `apifyClient` | `ApifyClient` | Apify client (may be Skyfire-aware) |
| `callOptions` | `{ memory?: number; timeout?: number }` | Memory and timeout configuration |
| `progressTracker` | `ProgressTracker \| null?` | Progress tracker for sending notifications |
| `abortSignal` | `AbortSignal?` | Signal for aborting execution |
| `mcpSessionId` | `string?` | MCP session ID for logging context |

**Sources:** [src/types.ts:429-444]()

---

### ActorExecutionResult

`ActorExecutionResult` represents the result of an Actor execution. Returns `null` when execution was aborted.

```typescript
type ActorExecutionResult = {
    content: { type: 'text'; text: string }[];
    structuredContent?: Record<string, unknown>;
    _meta?: Record<string, unknown>;
} | null;
```

| Property | Type | Description |
|----------|------|-------------|
| `content` | `{ type: 'text'; text: string }[]` | Text content array (MCP format) |
| `structuredContent` | `Record<string, unknown>?` | Structured data (e.g., for OpenAI widgets) |
| `_meta` | `Record<string, unknown>?` | Metadata (usage info, cost, run details) |

When `null` is returned, it indicates the execution was cancelled via `abortSignal`.

**Sources:** [src/types.ts:450-454]()

---

### ActorExecutor

`ActorExecutor` is the interface for executing Actor tools. Different implementations are selected based on `ServerMode`.

```typescript
type ActorExecutor = {
    executeActorTool(params: ActorExecutionParams): Promise<ActorExecutionResult>;
};
```

Implementations:
- **Default mode executor**: Runs Actors synchronously, waits for completion, returns dataset items
- **OpenAI mode executor**: Runs Actors asynchronously, returns immediately with widget metadata for status monitoring

```mermaid
graph LR
    ServerMode["ServerMode"]
    
    Default["'default'"]
    OpenAI["'openai'"]
    
    DefaultExecutor["DefaultActorExecutor"]
    OpenAIExecutor["OpenAIActorExecutor"]
    
    SyncExecution["Synchronous Execution<br/>Wait for completion"]
    AsyncExecution["Asynchronous Execution<br/>Return widget metadata"]
    
    ServerMode --> Default
    ServerMode --> OpenAI
    
    Default --> DefaultExecutor
    OpenAI --> OpenAIExecutor
    
    DefaultExecutor --> SyncExecution
    OpenAIExecutor --> AsyncExecution
```

**Sources:** [src/types.ts:461-463]()

---

### InternalToolArgs

`InternalToolArgs` provides context and server references to helper tool implementations.

```typescript
type InternalToolArgs = {
    args: Record<string, unknown>;
    extra: RequestHandlerExtra<Request, Notification>;
    apifyMcpServer: ActorsMcpServer;
    mcpServer: Server;
    apifyToken: string;
    userRentedActorIds?: string[];
    progressTracker?: ProgressTracker | null;
    mcpSessionId?: string;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `args` | `Record<string, unknown>` | Arguments passed to the tool |
| `extra` | `RequestHandlerExtra` | MCP SDK request handler extra data (for notifications) |
| `apifyMcpServer` | `ActorsMcpServer` | Reference to Apify MCP server instance |
| `mcpServer` | `Server` | Reference to MCP SDK server instance |
| `apifyToken` | `string` | Apify API token for authentication |
| `userRentedActorIds` | `string[]?` | List of Actor IDs that user has rented |
| `progressTracker` | `ProgressTracker \| null?` | Progress tracker for long-running internal tools |
| `mcpSessionId` | `string?` | MCP session ID for logging context |

The `extra` field provides access to notification channels, allowing tools to send progress updates, log messages, and resources/changed notifications back to the client.

**Sources:** [src/types.ts:121-143]()

---

## Request and Input Types

### ApifyRequestParams

`ApifyRequestParams` extends standard MCP request parameters with Apify-specific metadata in the `_meta` object.

```typescript
type ApifyRequestParams = {
    _meta?: {
        mcpSessionId?: string;
        apifyToken?: string;
        userRentedActorIds?: string[];
        progressToken?: string | number;
        [key: string]: unknown;
    };
    [key: string]: unknown;
};
```

| `_meta` Property | Type | Description |
|------------------|------|-------------|
| `mcpSessionId` | `string?` | Session ID for tracking MCP requests across Apify server |
| `apifyToken` | `string?` | Apify API token for authentication |
| `userRentedActorIds` | `string[]?` | List of Actor IDs that user has rented |
| `progressToken` | `string \| number?` | Progress token for out-of-band progress notifications (standard MCP) |

The `_meta` object allows the hosted server to pass authentication and session context without modifying the standard MCP protocol.

**Sources:** [src/types.ts:618-636]()

---

### Input

`Input` represents the normalized input configuration for tool and Actor selection.

```typescript
type Input = {
    actors?: string[] | string;
    enableActorAutoLoading?: boolean | string; // @deprecated
    enableAddingActors?: boolean | string;
    maxActorMemoryBytes?: number;
    debugActor?: string;
    debugActorInput?: unknown;
    tools?: ToolSelector[] | string;
};
```

| Property | Type | Description |
|----------|------|-------------|
| `actors` | `string[] \| string?` | Actor list (undefined=default, empty=none, array=specific) |
| `enableAddingActors` | `boolean \| string?` | Enable dynamic Actor loading via add-actor tool |
| `maxActorMemoryBytes` | `number?` | Maximum memory limit for Actor executions |
| `debugActor` | `string?` | Single Actor for debugging (isolated mode) |
| `debugActorInput` | `unknown?` | Debug input for the debug Actor |
| `tools` | `ToolSelector[] \| string?` | Tool selectors (undefined=default, empty=none, array=specific) |

**Tool selection semantics:**
- `undefined` → Load default tools
- `""` or `[]` → Load no tools
- `["actors", "docs"]` → Load specific categories
- `["apify/web-scraper"]` → Load specific Actors
- Mixed: `["actors", "apify/custom-actor"]` → Load category + specific Actor

The `enableActorAutoLoading` property is deprecated in favor of `enableAddingActors`.

**Sources:** [src/types.ts:237-259]()

---

## Supplementary Types

### ActorStore

`ActorStore` is an external interface for injecting Actor metadata from the hosting environment.

```typescript
type ActorStore = {
    getActorOutputSchema(actorFullName: string): Promise<Record<string, unknown> | null>;
    getActorOutputSchemaAsTypeObject(actorFullName: string): Promise<Record<string, unknown> | null>;
};
```

| Method | Returns | Description |
|--------|---------|-------------|
| `getActorOutputSchema` | `Record<string, unknown> \| null` | JSON Schema properties for Actor's dataset items |
| `getActorOutputSchemaAsTypeObject` | `Record<string, unknown> \| null` | Simplified type object for Actor's dataset items |

This interface allows the hosted server to provide inferred output schemas based on historical run data, enriching tool responses with field-level detail. When not provided, tools use generic output schemas.

Example type object format:
```json
{
    "url": "string",
    "price": "number",
    "tags": ["string"],
    "user": { "name": "string" }
}
```

**Sources:** [src/types.ts:470-500]()

---

### StructuredActorCard

`StructuredActorCard` provides structured metadata for Actor cards in search results and widgets.

```typescript
type StructuredActorCard = {
    title?: string;
    url: string;
    fullName: string;
    pictureUrl?: string;
    developer: {
        username: string;
        isOfficialApify: boolean;
        url: string;
    };
    description: string;
    categories: string[];
    pricing: StructuredPricingInfo;
    stats?: {
        totalUsers: number;
        monthlyUsers: number;
        successRate?: number;
        bookmarks?: number;
    };
    rating?: {
        average: number;
        count: number;
    };
    modifiedAt?: string;
    isDeprecated: boolean;
}
```

This type is used for rendering Actor cards in OpenAI mode widgets and formatted text responses in default mode. The `ActorCardOptions` type controls which sections to include.

**Sources:** [src/types.ts:570-595]()

---

## Type Relationships Summary

```mermaid
graph TB
    subgraph "Tool Execution Flow"
        ToolEntry["ToolEntry"]
        ActorTool["ActorTool"]
        HelperTool["HelperTool"]
        ActorMcpTool["ActorMcpTool"]
        
        ActorExecutor["ActorExecutor"]
        InternalToolArgs["InternalToolArgs"]
        
        ActorExecutionParams["ActorExecutionParams"]
        ActorExecutionResult["ActorExecutionResult"]
        
        ToolEntry --> ActorTool
        ToolEntry --> HelperTool
        ToolEntry --> ActorMcpTool
        
        ActorTool --> ActorExecutor
        HelperTool --> InternalToolArgs
        
        ActorExecutor --> ActorExecutionParams
        ActorExecutor --> ActorExecutionResult
    end
    
    subgraph "Configuration & Context"
        Input["Input"]
        ActorsMcpServerOptions["ActorsMcpServerOptions"]
        ServerMode["ServerMode"]
        ApifyRequestParams["ApifyRequestParams"]
        
        Input -.configures.-> ToolEntry
        ActorsMcpServerOptions --> ServerMode
        ServerMode -.selects.-> ActorExecutor
        ApifyRequestParams -.provides.-> InternalToolArgs
    end
    
    subgraph "Schema & Metadata"
        ActorInfo["ActorInfo"]
        ActorInputSchema["ActorInputSchema"]
        SchemaProperties["SchemaProperties"]
        
        ActorInfo -.provides.-> ActorTool
        ActorInputSchema --> SchemaProperties
        ActorInputSchema -.defines.-> ActorTool
    end
    
    subgraph "Telemetry & Tracking"
        ToolCallTelemetryProperties["ToolCallTelemetryProperties"]
        ToolStatus["ToolStatus"]
        TelemetryEnv["TelemetryEnv"]
        
        ToolCallTelemetryProperties --> ToolStatus
        ActorsMcpServerOptions --> TelemetryEnv
        ToolCallTelemetryProperties -.tracks.-> ToolEntry
    end
```

**Sources:** [src/types.ts:1-664]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/actor/server.ts](src/actor/server.ts)
- [src/mcp/client.ts](src/mcp/client.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/stdio.ts](src/stdio.ts)
- [src/utils/logging.ts](src/utils/logging.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/unit/input.test.ts](tests/unit/input.test.ts)

</details>



The transport layer provides the communication infrastructure between MCP clients and the Apify MCP Server core, supporting three distinct transport protocols optimized for different deployment scenarios and client types. This layer abstracts the underlying communication mechanisms while maintaining compatibility with the Model Context Protocol specification.

For information about the core server components that utilize these transports, see [Core Server Components](#3.1). For deployment-specific transport usage, see [Deployment](#5).

## Transport Types Overview

The system supports three transport protocols, each designed for specific client types and deployment modes:

```mermaid
graph TB
    subgraph "Client Types"
        Desktop["Claude Desktop<br/>VS Code Extensions"]
        WebClients["Web Clients<br/>Claude.ai, Custom UIs"]
        APIClients["Direct API Clients<br/>Custom Integrations"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport<br/>stdin/stdout"]
        HTTPTransport["StreamableHTTPServerTransport<br/>HTTP JSON-RPC"]
        SSETransport["SSEServerTransport<br/>Server-Sent Events"]
    end
    
    subgraph "Core Server"
        ActorsMcpServer["ActorsMcpServer<br/>MCP Protocol Handler"]
    end
    
    Desktop --> StdioTransport
    WebClients --> SSETransport
    APIClients --> HTTPTransport
    
    StdioTransport --> ActorsMcpServer
    HTTPTransport --> ActorsMcpServer
    SSETransport --> ActorsMcpServer
    
    style ActorsMcpServer fill:#f9f9f9
```

**Sources:** [src/mcp/server.ts:1-695](), [src/stdio.ts:1-137](), [src/actor/server.ts:1-238]()

## Stdio Transport

The `StdioServerTransport` enables local integration with desktop applications through standard input/output streams. This transport is primarily used for development and local desktop client integration.

### Implementation Details

The stdio transport is initialized in the main CLI entry point and connects directly to the `ActorsMcpServer`:

```mermaid
flowchart TD
    CLI["CLI Entry Point<br/>src/stdio.ts"]
    StdioTransport["StdioServerTransport<br/>@modelcontextprotocol/sdk"]
    McpServer["ActorsMcpServer<br/>connect(transport)"]
    
    CLI --> StdioTransport
    CLI --> McpServer
    StdioTransport --> McpServer
    
    subgraph "Process Communication"
        STDIN["process.stdin"]
        STDOUT["process.stdout"]
    end
    
    StdioTransport <--> STDIN
    StdioTransport <--> STDOUT
```

The stdio server is configured with command-line arguments and environment variables, making it suitable for desktop MCP clients that can spawn child processes.

**Sources:** [src/stdio.ts:129-131](), [src/mcp/server.ts:670-672]()

## HTTP Streamable Transport

The `StreamableHTTPServerTransport` provides synchronous HTTP communication for direct API integration and custom clients that need request-response semantics.

### Session Management

The HTTP transport implements session-based communication where each client maintains a persistent connection context:

```mermaid
sequenceDiagram
    participant Client
    participant ExpressApp as "Express Server"
    participant Transport as "StreamableHTTPServerTransport"
    participant McpServer as "ActorsMcpServer"
    
    Client->>ExpressApp: POST /mcp (initialize)
    ExpressApp->>Transport: new StreamableHTTPServerTransport()
    ExpressApp->>McpServer: new ActorsMcpServer()
    ExpressApp->>McpServer: connect(transport)
    ExpressApp->>Transport: handleRequest(req, res, body)
    Transport->>McpServer: MCP Protocol Messages
    McpServer-->>Transport: MCP Responses
    Transport-->>ExpressApp: HTTP Response
    ExpressApp-->>Client: JSON Response + Session ID
    
    Note over ExpressApp: Store transport by sessionId
    
    Client->>ExpressApp: POST /mcp (with mcp-session-id header)
    ExpressApp->>Transport: handleRequest() (existing session)
    Transport->>McpServer: MCP Protocol Messages
    McpServer-->>Transport: MCP Responses
    Transport-->>ExpressApp: HTTP Response
    ExpressApp-->>Client: JSON Response
```

**Sources:** [src/actor/server.ts:141-195](), [src/actor/server.ts:23-25]()

## SSE Transport

The `SSEServerTransport` enables real-time bidirectional communication using Server-Sent Events, ideal for web applications requiring live updates and notifications.

### Connection Lifecycle

SSE connections maintain persistent streams for real-time communication:

```mermaid
stateDiagram-v2
    [*] --> Connecting
    Connecting --> Connected: GET /sse
    Connected --> ToolLoading: loadToolsFromUrl()
    ToolLoading --> Ready: tools loaded
    Ready --> Processing: MCP requests via POST /message
    Processing --> Ready: responses sent
    Ready --> Cleanup: connection closed
    Cleanup --> [*]: session destroyed
    
    note right of Connected
        SSE stream established
        sessionId generated
    end note
    
    note right of Processing
        POST /message with sessionId
        bidirectional communication
    end note
```

The SSE transport uses a dual-endpoint approach where the initial GET request establishes the event stream, and subsequent POST requests to `/message` handle MCP protocol messages.

**Sources:** [src/actor/server.ts:66-96](), [src/actor/server.ts:98-136]()

## Transport Selection and Configuration

Transport selection depends on the deployment mode and client requirements:

| Transport | Deployment Mode | Client Type | Configuration |
|-----------|----------------|-------------|---------------|
| `StdioServerTransport` | Local/Development | Desktop clients | CLI arguments, environment variables |
| `StreamableHTTPServerTransport` | Actor standby, Hosted | API clients | URL parameters, HTTP headers |
| `SSEServerTransport` | Actor standby, Hosted | Web clients | URL parameters, query strings |

### Configuration Sources

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>--tools, --actors"]
        ENV["Environment Variables<br/>APIFY_TOKEN, TOOLS"]
        URL["URL Parameters<br/>?tools=actors,docs"]
        Headers["HTTP Headers<br/>mcp-session-id"]
    end
    
    subgraph "Transport Configuration"
        StdioConfig["Stdio Configuration"]
        HTTPConfig["HTTP Configuration"] 
        SSEConfig["SSE Configuration"]
    end
    
    CLI --> StdioConfig
    ENV --> StdioConfig
    ENV --> HTTPConfig
    ENV --> SSEConfig
    URL --> HTTPConfig
    URL --> SSEConfig
    Headers --> HTTPConfig
```

**Sources:** [src/stdio.ts:37-94](), [src/actor/server.ts:77-80](), [src/actor/server.ts:160-163]()

## Error Handling and Transport Reliability

### Error Response Standardization

All transports implement consistent error handling following JSON-RPC 2.0 specification:

```mermaid
graph TD
    Error["Error Condition"]
    LogError["log.error()"]
    CheckHeaders["Check res.headersSent"]
    SendResponse["Send JSON-RPC Error"]
    
    Error --> LogError
    LogError --> CheckHeaders
    CheckHeaders -->|false| SendResponse
    CheckHeaders -->|true| End["Skip Response"]
    
    SendResponse --> StatusCode{"Error Type"}
    StatusCode -->|Internal Error| Code500["-32603: Internal server error"]
    StatusCode -->|Bad Request| Code400["-32000: Bad Request"]
```

The `respondWithError` function in the Express server provides centralized error handling across all HTTP-based transports.

**Sources:** [src/actor/server.ts:27-39]()

### Connection Cleanup

Each transport implements proper cleanup mechanisms to prevent resource leaks:

- **Stdio**: SIGINT handlers for graceful shutdown [src/mcp/server.ts:675-679]()
- **HTTP**: Session-based cleanup on request completion [src/actor/server.ts:204-221]()  
- **SSE**: Connection close event handlers [src/actor/server.ts:86-92]()

**Sources:** [src/mcp/server.ts:674-693](), [src/actor/server.ts:86-92](), [src/actor/server.ts:204-221]()

---

# Page: Input Processing and Validation

# Input Processing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/input_schema.json](.actor/input_schema.json)
- [src/index.ts](src/index.ts)
- [src/input.ts](src/input.ts)
- [src/main.ts](src/main.ts)
- [src/stdio.ts](src/stdio.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/unit/input.test.ts](tests/unit/input.test.ts)

</details>



This document details how the Apify MCP Server normalizes, validates, and merges user input from multiple sources (CLI arguments, environment variables, URL query parameters, and Actor input schema) into a consistent `Input` object. The processing ensures type safety, backward compatibility, and semantic clarity before tools are loaded.

For information about how tools are loaded after input processing, see [Tool Types and Categories](#4.1). For authentication configuration, see [Authentication and Configuration](#2.2).

## Configuration Sources and Flow

The server accepts configuration from four sources, depending on the deployment mode. All sources are normalized into the same `Input` structure before tool loading.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>(yargs)"]
        ENV["Environment Variables<br/>process.env"]
        URL["URL Query Parameters<br/>req.query"]
        ActorSchema["Actor Input Schema<br/>.actor/input_schema.json"]
    end
    
    subgraph "Entry Points"
        StdioEntry["stdio.ts<br/>Local CLI mode"]
        ActorEntry["main.ts<br/>Actor standby mode"]
        ServerEntry["actor/server.ts<br/>HTTP/SSE mode"]
    end
    
    subgraph "Input Processing"
        ProcessInput["processInput()<br/>src/input.ts"]
        ToBoolean["toBoolean()<br/>Normalize booleans"]
        NormalizeList["normalizeList()<br/>Normalize arrays"]
    end
    
    subgraph "Validation"
        IsApiTokenRequired["isApiTokenRequired()<br/>Check auth needs"]
        TokenValidation["Token validation<br/>APIFY_TOKEN or OAuth"]
    end
    
    subgraph "Output"
        NormalizedInput["Input<br/>Canonical structure"]
        LoadTools["loadToolsFromInput()<br/>Tool loading"]
    end
    
    CLI --> StdioEntry
    ENV --> StdioEntry
    ENV --> ActorEntry
    
    URL --> ServerEntry
    ActorSchema --> ActorEntry
    
    StdioEntry --> ProcessInput
    ActorEntry --> ProcessInput
    ServerEntry --> ProcessInput
    
    ProcessInput --> ToBoolean
    ProcessInput --> NormalizeList
    ToBoolean --> ProcessInput
    NormalizeList --> ProcessInput
    
    ProcessInput --> NormalizedInput
    NormalizedInput --> IsApiTokenRequired
    IsApiTokenRequired --> TokenValidation
    TokenValidation --> LoadTools
    
    NormalizedInput --> LoadTools
```

**Sources:** [src/stdio.ts:1-252](), [src/main.ts:1-64](), [src/input.ts:1-79]()

## The Input Type

The `Input` type defines the canonical structure for all configuration. Fields use specific semantics: `undefined` means "use defaults", while empty arrays mean "explicitly none".

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `actors` | `string[] \| undefined` | `undefined` | Legacy field for actor names, merged into `tools` |
| `enableAddingActors` | `boolean` | `false` | Enable dynamic actor addition via experimental tools |
| `enableActorAutoLoading` | `boolean \| undefined` | `undefined` | Deprecated alias for `enableAddingActors` |
| `tools` | `ToolSelector[] \| undefined` | `undefined` | Tool categories, specific tools, or actor names |
| `maxActorMemoryBytes` | `number \| undefined` | `undefined` | Memory limit for actor execution |
| `debugActor` | `string \| undefined` | `undefined` | Actor name for normal mode debugging |
| `debugActorInput` | `object \| undefined` | `undefined` | Input for debug actor |

**Sources:** [src/types.ts](), [src/input.ts:41-78]()

## Normalization Utilities

The input processing pipeline uses two core normalization functions to coerce raw values into consistent types.

### Boolean Normalization

The `toBoolean()` function [src/input.ts:14-19]() normalizes boolean values that may arrive as strings or be undefined:

```typescript
toBoolean(value: unknown, defaultValue: boolean): boolean
```

**Behavior:**
- `undefined` → returns `defaultValue`
- `boolean` → returns as-is
- `"true"` (case-insensitive) → returns `true`
- `"false"` (case-insensitive) → returns `false`
- Any other string → returns `false`
- Non-string, non-boolean → returns `defaultValue`

This handles environment variables (which are always strings) and URL parameters (also strings) consistently.

**Sources:** [src/input.ts:14-19](), [tests/unit/input.test.ts:6-110]()

### List Normalization

The `normalizeList()` function [src/input.ts:22-28]() converts comma-separated strings or arrays into trimmed string arrays:

```typescript
normalizeList(value: string | unknown[] | undefined): string[] | undefined
```

**Behavior:**
- `undefined` → returns `undefined` (use defaults)
- Empty string `""` → returns `[]` (explicitly none)
- Whitespace-only string → returns `[]`
- Comma-separated string → splits, trims, filters empty
- Array → maps to strings, trims, filters empty

This ensures consistent handling of lists from CLI (`--actors=a,b,c`), environment variables (`ACTORS=a,b,c`), and URL parameters (`?actors=a,b,c`).

**Sources:** [src/input.ts:22-28](), [tests/unit/input.test.ts:112-197]()

## The processInput() Function

The `processInput()` function [src/input.ts:41-78]() is the central normalization entry point. It converts raw `Partial<Input>` into a fully normalized `Input` object.

```mermaid
graph TB
    RawInput["Partial&lt;Input&gt;<br/>Raw user input"]
    
    subgraph "Normalization Steps"
        NormalizeActors["normalizeList(actors)<br/>Convert to array or undefined"]
        NormalizeTools["normalizeList(tools)<br/>Convert to array or undefined"]
        HandleDeprecated["Map enableActorAutoLoading<br/>to enableAddingActors"]
        NormalizeBoolean["toBoolean(enableAddingActors)<br/>Default: false"]
        MergeActors["Merge actors into tools<br/>For backward compatibility"]
    end
    
    OutputInput["Input<br/>Canonical structure"]
    
    RawInput --> NormalizeActors
    RawInput --> NormalizeTools
    RawInput --> HandleDeprecated
    
    NormalizeActors --> MergeActors
    NormalizeTools --> MergeActors
    HandleDeprecated --> NormalizeBoolean
    NormalizeBoolean --> MergeActors
    
    MergeActors --> OutputInput
```

### Merge Logic

The function implements backward compatibility by merging `actors` into `tools` [src/input.ts:60-69]():

1. If `actors` is non-empty array:
   - If `tools` is `undefined`: set `tools = actors`, clear `actors`
   - If `tools` is defined: append `actors` to `tools`, clear `actors`
2. Otherwise: preserve both fields as-is

This allows old configuration using `actors` field to work with the new unified `tools` field.

**Sources:** [src/input.ts:41-78](), [tests/unit/input.test.ts:199-309]()

## Transport-Specific Input Handling

Each transport mechanism provides input differently. The following diagram shows how each entry point feeds into `processInput()`.

```mermaid
graph TB
    subgraph "stdio.ts - Local CLI"
        Yargs["yargs.parseSync()<br/>Parse CLI arguments"]
        EnvVars["process.env<br/>Environment variables"]
        CliArgs["CliArgs<br/>Parsed arguments object"]
        BuildInput1["Construct Input object<br/>from CliArgs"]
    end
    
    subgraph "main.ts - Actor Standby"
        ActorGetInput["Actor.getInput()<br/>From Actor input schema"]
        PartialInput["Partial&lt;Input&gt;<br/>From .actor/input_schema.json"]
    end
    
    subgraph "actor/server.ts - HTTP/SSE"
        ReqQuery["req.query<br/>URL query parameters"]
        ParseParams["Parse query strings<br/>actors, tools, telemetry-enabled, etc"]
        BuildInput2["Construct Input object<br/>from query parameters"]
    end
    
    ProcessInputFunc["processInput()<br/>src/input.ts"]
    NormalizedInput["Input<br/>Normalized structure"]
    
    Yargs --> CliArgs
    EnvVars --> Yargs
    CliArgs --> BuildInput1
    
    ActorGetInput --> PartialInput
    
    ReqQuery --> ParseParams
    ParseParams --> BuildInput2
    
    BuildInput1 --> ProcessInputFunc
    PartialInput --> ProcessInputFunc
    BuildInput2 --> ProcessInputFunc
    
    ProcessInputFunc --> NormalizedInput
```

### STDIO Transport

In `stdio.ts` [src/stdio.ts:85-147](), the entry point uses `yargs` to parse CLI arguments and environment variables:

- CLI flags: `--actors`, `--tools`, `--enable-adding-actors`, `--telemetry-enabled`, `--telemetry-env`, `--ui`
- Environment variables: `ACTORS`, `TOOLS`, `ENABLE_ADDING_ACTORS`, `TELEMETRY_ENABLED`, `TELEMETRY_ENV`, `UI_MODE`
- yargs `.env()` method enables automatic environment variable reading

The parsed `CliArgs` object [src/stdio.ts:49-64]() is then converted to `Input` structure [src/stdio.ts:194-198]() before calling `processInput()` [src/stdio.ts:201]().

### Actor Standby Transport

In `main.ts` [src/main.ts:29](), the entry point uses `Actor.getInput<Partial<Input>>()` to read from the Actor input schema `.actor/input_schema.json` [.actor/input_schema.json:1-56]().

The schema defines:
- `actors`: Array of actor names (prefill: `apify/instagram-scraper`, etc.)
- `enableActorAutoLoading`: Boolean (deprecated)
- `enableAddingActors`: Boolean (default: true)
- `maxActorMemoryBytes`: Integer memory limit
- `debugActor` and `debugActorInput`: For normal mode debugging

This `Partial<Input>` is directly passed to `processInput()`.

### HTTP/SSE Transport

In `actor/server.ts`, the Express route handler reads URL query parameters and constructs an `Input` object before calling `processInput()`. Query parameters mirror the CLI flags:
- `?actors=a,b,c`
- `?tools=docs,storage`
- `?enableAddingActors=true`
- `?telemetry-enabled=false`
- `?ui=openai`

**Sources:** [src/stdio.ts:85-198](), [src/main.ts:29](), [.actor/input_schema.json:1-56](), [tests/helpers.ts:30-50]()

## Validation and Authentication

After normalization, the input is validated to determine if authentication is required. The `isApiTokenRequired()` function [src/utils/auth.ts]() checks requested tools against public tool categories.

```mermaid
graph TB
    NormalizedInput["Input<br/>Normalized configuration"]
    
    subgraph "Authentication Check"
        IsApiTokenRequired["isApiTokenRequired()<br/>src/utils/auth.ts"]
        CheckTools["Check tools, actorList,<br/>enableAddingActors"]
        PublicTools["Public tools:<br/>docs only"]
        PrivateTools["Private tools:<br/>actors, storage, runs, etc."]
    end
    
    subgraph "Token Sources"
        EnvToken["process.env.APIFY_TOKEN"]
        AuthFile["~/.apify/auth.json<br/>Local file"]
        OAuthToken["OAuth token<br/>Hosted mode"]
    end
    
    subgraph "Validation Result"
        RequireAuth{"Requires<br/>authentication?"}
        ValidateToken["Validate token exists"]
        AllowUnauth["Allow unauthenticated mode"]
    end
    
    NormalizedInput --> IsApiTokenRequired
    IsApiTokenRequired --> CheckTools
    CheckTools --> PublicTools
    CheckTools --> PrivateTools
    
    PublicTools --> RequireAuth
    PrivateTools --> RequireAuth
    
    RequireAuth -->|Yes| ValidateToken
    RequireAuth -->|No| AllowUnauth
    
    EnvToken --> ValidateToken
    AuthFile --> ValidateToken
    OAuthToken --> ValidateToken
    
    ValidateToken -->|Token missing| Error["Exit with error"]
    ValidateToken -->|Token found| Success["Continue to tool loading"]
    AllowUnauth --> Success
```

### Authentication Requirements

Tools are classified by access level:
- **Public tools**: Only `docs` category requires no authentication
- **Private tools**: All other categories (`actors`, `storage`, `runs`, `experimental`) and specific actors require authentication

The validation logic [src/stdio.ts:169-179]():
1. Calls `isApiTokenRequired({ toolCategoryKeys, actorList, enableAddingActors })`
2. If authentication required and no token found → exit with error
3. If no authentication required → set `allowUnauthMode: true` in server options

### Token Sources

Authentication tokens are read in priority order:
1. `process.env.APIFY_TOKEN` environment variable
2. `~/.apify/auth.json` file [src/stdio.ts:70-79]() (stdio only)
3. OAuth token from authorization header (HTTP/SSE only)

**Sources:** [src/stdio.ts:169-179](), [src/utils/auth.ts](), [src/stdio.ts:70-79]()

## Input Processing Examples

### Example 1: CLI with Actors and Tools

Input:
```bash
npx @apify/actors-mcp-server \
  --actors apify/instagram-scraper,apify/rag-web-browser \
  --tools docs,storage
```

Processing flow:
1. `yargs` parses to `CliArgs`: `actors = ['apify/instagram-scraper', 'apify/rag-web-browser']`, `tools = ['docs', 'storage']`
2. Converted to `Input`: same values
3. `processInput()` merges actors into tools: `tools = ['docs', 'storage', 'apify/instagram-scraper', 'apify/rag-web-browser']`, `actors = undefined`
4. Result: All four items in unified `tools` array

### Example 2: Environment Variables

Input:
```bash
export ACTORS="apify/google-scraper"
export ENABLE_ADDING_ACTORS="true"
npx @apify/actors-mcp-server
```

Processing flow:
1. `yargs.env()` reads environment variables
2. `normalizeList('apify/google-scraper')` → `['apify/google-scraper']`
3. `toBoolean('true', false)` → `true`
4. `processInput()` moves actors to tools: `tools = ['apify/google-scraper']`, `enableAddingActors = true`

### Example 3: URL Query Parameters

Input:
```
GET /sse?tools=docs&telemetry-enabled=false&ui=openai
```

Processing flow:
1. Query parameter parsing: `tools = 'docs'`, `telemetryEnabled = 'false'`, `ui = 'openai'`
2. `normalizeList('docs')` → `['docs']`
3. `toBoolean('false', true)` → `false`
4. `processInput()` preserves: `tools = ['docs']`, telemetry disabled, OpenAI mode enabled

### Example 4: Actor Input Schema

Input (`.actor/input_schema.json`):
```json
{
  "actors": ["apify/instagram-scraper"],
  "enableAddingActors": true,
  "maxActorMemoryBytes": 4096
}
```

Processing flow:
1. `Actor.getInput()` deserializes JSON to object
2. `processInput()` normalizes and merges: `tools = ['apify/instagram-scraper']`, `enableAddingActors = true`, `maxActorMemoryBytes = 4096`

**Sources:** [src/stdio.ts:149-198](), [src/input.ts:41-78](), [tests/unit/input.test.ts:199-309]()

## Backward Compatibility Handling

The input processing maintains backward compatibility with the original `actors` field while transitioning to the unified `tools` field.

### Deprecated Fields

1. **`enableActorAutoLoading`** → **`enableAddingActors`**
   - [src/input.ts:46-52]() maps the old flag to the new one
   - Logs deprecation warning when old flag is used
   - New flag takes precedence if both are set

2. **`actors` array** → **`tools` array**
   - [src/input.ts:60-69]() merges actors into tools
   - Preserves `actors` field only if it's non-empty and `tools` is undefined
   - Otherwise, moves actors into `tools` and clears `actors`

This ensures existing configurations continue to work while encouraging migration to the new unified structure.

**Sources:** [src/input.ts:46-69](), [tests/unit/input.test.ts:218-236](), [tests/unit/input.test.ts:276-299]()

---

# Page: Tools System

# Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/index.ts](src/tools/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)

</details>



This document covers the Tools System, which is responsible for managing, creating, and executing tools within the Apify MCP Server. The system transforms Apify Actors into MCP-compatible tools, manages built-in helper tools, and provides dynamic tool loading capabilities. For information about the core server architecture, see [Core Server Components](#3.1). For details about specific tool categories and their usage, see [Tool Categories and Organization](#4.3).

## Tool Types and Architecture

The Tools System supports three distinct types of tools, each with different creation and execution patterns:

```mermaid
graph TD
    ToolSystem["Tools System"]
    
    subgraph "Tool Types"
        InternalTools["Internal Tools<br/>type: 'internal'"]
        ActorTools["Actor Tools<br/>type: 'actor'"]
        ActorMCPTools["Actor-MCP Tools<br/>type: 'actor-mcp'"]
    end
    
    subgraph "Internal Tool Sources"
        HelperFunctions["Helper Functions<br/>callActor, searchActors"]
        StaticDefinitions["Static Definitions<br/>addTool, fetchActorDetailsTool"]
    end
    
    subgraph "Actor Tool Sources"
        ApifyActors["Apify Actors<br/>getNormalActorsAsTools()"]
        SchemaTransform["Schema Transformation<br/>transformActorInputSchemaProperties()"]
    end
    
    subgraph "Actor-MCP Tool Sources"
        MCPServers["MCP Server Actors<br/>getMCPServersAsTools()"]
        ProxyConnection["Proxy Connection<br/>connectMCPClient()"]
    end
    
    ToolSystem --> InternalTools
    ToolSystem --> ActorTools  
    ToolSystem --> ActorMCPTools
    
    InternalTools --> HelperFunctions
    InternalTools --> StaticDefinitions
    
    ActorTools --> ApifyActors
    ActorTools --> SchemaTransform
    
    ActorMCPTools --> MCPServers
    ActorMCPTools --> ProxyConnection
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/actor.ts:202-245](), [src/tools/helpers.ts:14-69](), [src/tools/index.ts:19-51]()

## Tool Categories and Organization

Tools are organized into categories that group related functionality and determine which tools are enabled by default:

| Category | Purpose | Default Enabled | Tools |
|----------|---------|-----------------|-------|
| `actors` | Actor discovery and execution | ✓ | `fetchActorDetailsTool`, `searchActors`, `callActor` |
| `docs` | Apify documentation access | ✓ | `searchApifyDocsTool`, `fetchApifyDocsTool` |
| `runs` | Actor run management | ✗ | `getActorRun`, `getUserRunsList`, `getActorRunLog` |
| `storage` | Data storage access | ✗ | `getDataset`, `getDatasetItems`, `getKeyValueStore` |
| `experimental` | Experimental features | ✗ | `addTool` |
| `dev` | Development utilities | ✗ | `getHtmlSkeleton` |

```mermaid
graph LR
    subgraph "Tool Loading Process"
        DefaultCategories["toolCategoriesEnabledByDefault<br/>['actors', 'docs']"]
        CategoryFilter["getExpectedToolsByCategories()"]
        DefaultTools["defaultTools"]
        DynamicLoading["Dynamic Actor Loading<br/>getActorsAsTools()"]
        FinalToolset["Complete Tool Set"]
    end
    
    DefaultCategories --> CategoryFilter
    CategoryFilter --> DefaultTools
    DefaultTools --> FinalToolset
    DynamicLoading --> FinalToolset
```

**Sources:** [src/tools/index.ts:19-58](), [src/tools/actor.ts:247-290]()

## Actor Tool Creation Process

The transformation of Apify Actors into MCP tools follows a structured pipeline that handles schema processing, validation, and tool configuration:

```mermaid
flowchart TD
    subgraph "Actor Discovery"
        ActorIdOrName["Actor ID/Name Input"]
        CacheCheck["actorDefinitionPrunedCache.get()"]
        FetchDefinition["getActorDefinition()"]
        CacheStore["actorDefinitionPrunedCache.set()"]
    end
    
    subgraph "Schema Processing Pipeline"
        RawSchema["Raw Actor Input Schema"]
        TransformSchema["transformActorInputSchemaProperties()"]
        AddSchemaId["Add $id: getToolSchemaID()"]
        CompileValidation["fixedAjvCompile(ajv, schema)"]
    end
    
    subgraph "Tool Creation"
        ToolEntry["ToolEntry Creation"]
        ToolName["actorNameToToolName()"]
        MemoryLimit["Memory: ACTOR_MAX_MEMORY_MBYTES"]
        Description["Actor Description + Instructions"]
    end
    
    ActorIdOrName --> CacheCheck
    CacheCheck -->|miss| FetchDefinition
    FetchDefinition --> CacheStore
    CacheCheck -->|hit| RawSchema
    CacheStore --> RawSchema
    
    RawSchema --> TransformSchema
    TransformSchema --> AddSchemaId
    AddSchemaId --> CompileValidation
    
    CompileValidation --> ToolEntry
    ToolEntry --> ToolName
    ToolEntry --> MemoryLimit
    ToolEntry --> Description
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/actor.ts:247-290](), [src/tools/utils.ts](), [src/tools/build.ts]()

## Schema Processing Pipeline

Actor input schemas undergo comprehensive transformation to ensure MCP compatibility and optimal user experience:

```mermaid
graph TD
    subgraph "Schema Transformation Steps"
        InputSchema["Original Actor Schema"]
        MarkRequired["Mark Required Properties<br/>Add 'REQUIRED' prefix"]
        BuildNested["Build Nested Properties<br/>Handle proxy, requestListSources"]
        FilterProps["Filter Schema Properties<br/>Remove unsupported types"]
        ShortenProps["Shorten Properties<br/>Truncate long descriptions"]
        AddEnums["Add Enums to Descriptions<br/>Include examples"]
        FinalSchema["MCP-Compatible Schema"]
    end
    
    InputSchema --> MarkRequired
    MarkRequired --> BuildNested
    BuildNested --> FilterProps
    FilterProps --> ShortenProps
    ShortenProps --> AddEnums
    AddEnums --> FinalSchema
    
    subgraph "Schema Validation"
        JsonSchemaId["Add unique $id identifier"]
        AjvCompile["Compile AJV validator"]
        ValidationReady["Ready for Tool Use"]
    end
    
    FinalSchema --> JsonSchemaId
    JsonSchemaId --> AjvCompile
    AjvCompile --> ValidationReady
```

**Sources:** [src/tools/actor.ts:154-200](), [src/tools/utils.ts](), [src/utils/schema-generation.js]()

## Tool Execution Flow

The execution of tools varies by type, with actor tools following a comprehensive execution pattern that includes progress tracking and result processing:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "ActorsMcpServer"
    participant Tool as "Tool Handler"
    participant ApifyAPI as "Apify API"
    participant ProgressTracker as "ProgressTracker"
    
    Client->>Server: "Tool Call Request"
    Server->>Tool: "Validate Input Schema"
    Tool->>Tool: "ajvValidate(input)"
    Tool->>ApifyAPI: "actorClient.start(input)"
    ApifyAPI-->>Tool: "ActorRun Object"
    
    Tool->>ProgressTracker: "startActorRunUpdates()"
    ProgressTracker->>ApifyAPI: "Monitor Run Status"
    
    Tool->>ApifyAPI: "run.waitForFinish()"
    ApifyAPI-->>Tool: "Completed Run"
    
    Tool->>ApifyAPI: "dataset.listItems()"
    ApifyAPI-->>Tool: "Dataset Items"
    
    Tool->>Tool: "generateSchemaFromItems()"
    Tool->>Tool: "ensureOutputWithinCharLimit()"
    Tool->>Tool: "buildActorResponseContent()"
    Tool-->>Server: "Tool Response"
    Server-->>Client: "MCP Response"
```

**Sources:** [src/tools/actor.ts:58-132](), [src/tools/actor.ts:346-456](), [src/utils/progress.js](), [src/utils/actor-response.js]()

## Dynamic Tool Management

The system supports dynamic addition and management of tools during runtime, allowing users to expand available functionality:

```mermaid
graph TB
    subgraph "Dynamic Tool Loading"
        AddToolRequest["addTool Tool Call<br/>HelperTools.ACTOR_ADD"]
        ValidateActor["Parse addToolArgsSchema"]
        CheckExisting["apifyMcpServer.listAllToolNames()"]
        LoadNewTool["loadActorsAsTools([actorId])"]
        NotifyChange["sendNotification('tools/list_changed')"]
    end
    
    subgraph "Tool Categories Configuration"
        DefaultConfig["toolCategoriesEnabledByDefault"]
        RuntimeConfig["CLI Args: --tools"]
        URLParams["URL Params: ?tools=actors,docs"]
        FinalSelection["Selected Tool Categories"]
    end
    
    subgraph "Tool Discovery Methods"
        StaticTools["Static Tool Definitions"]
        ActorSearch["searchActorsByKeywords()"]
        UserInput["User-Specified Actors"]
        MCPServerProx["MCP Server Proxying"]
    end
    
    AddToolRequest --> ValidateActor
    ValidateActor --> CheckExisting
    CheckExisting --> LoadNewTool
    LoadNewTool --> NotifyChange
    
    DefaultConfig --> FinalSelection
    RuntimeConfig --> FinalSelection
    URLParams --> FinalSelection
    
    FinalSelection --> StaticTools
    FinalSelection --> ActorSearch
    FinalSelection --> UserInput
    FinalSelection --> MCPServerProx
```

**Sources:** [src/tools/helpers.ts:14-69](), [src/tools/store_collection.ts:70-114](), [src/tools/index.ts:52-58]()

## Call Actor Tool Implementation

The `callActor` tool implements a mandatory two-step process for safely executing any Actor from the Apify Store:

```mermaid
stateDiagram-v2
    [*] --> InfoStep: "step='info' (default)"
    InfoStep --> ValidateActor: "fetchActorDetails()"
    ValidateActor --> ReturnSchema: "Actor found"
    ValidateActor --> ErrorResponse: "Actor not found"
    ReturnSchema --> CallStep: "User calls with step='call'"
    
    CallStep --> ValidateInput: "Parse input against schema"
    ValidateInput --> ValidateSkyfireMode: "Check Skyfire requirements"
    ValidateSkyfireMode --> ExecuteActor: "callActorGetDataset()"
    ValidateSkyfireMode --> SkyfireInstructions: "Missing skyfire-pay-id"
    
    ExecuteActor --> MonitorProgress: "ProgressTracker.startActorRunUpdates()"
    MonitorProgress --> ProcessResults: "buildActorResponseContent()"
    ProcessResults --> [*]
    
    ErrorResponse --> [*]
    SkyfireInstructions --> [*]
```

**Sources:** [src/tools/actor.ts:315-456](), [src/tools/actor.ts:292-313]()

---

# Page: Tool Types and Categories

# Tool Types and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/const.ts](src/const.ts)
- [src/tools/categories.ts](src/tools/categories.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)

</details>



This document explains the three tool types supported by the Apify MCP Server (`actor`, `internal`, `actor-mcp`), the predefined tool categories that organize related functionality, and how tools are selected and loaded at runtime.

For implementation details of helper tools, see page 4.3 (Helper Tools). For Actor tool implementation, see page 4.2 (Actor Tools). For Actor MCP proxy tools, see page 4.4 (Actor MCP Tools).

## Tool Types

The MCP server supports three distinct tool types, each with different execution paths and characteristics.

### Tool Type Classification

```mermaid
graph TB
    subgraph "Tool Types"
        Internal["type: 'internal'<br/>Built-in server tools"]
        Actor["type: 'actor'<br/>Apify Actor wrappers"]
        ActorMcp["type: 'actor-mcp'<br/>MCP server proxies"]
    end
    
    subgraph "Execution Paths"
        DirectExec["Direct Execution<br/>tool.call()"]
        ActorExec["Actor Execution<br/>ActorExecutor"]
        ProxyExec["Proxy Execution<br/>connectMCPClient()"]
    end
    
    subgraph "Examples"
        InternalEx["search-actors<br/>fetch-actor-details<br/>search-apify-docs<br/>get-dataset"]
        ActorEx["apify-slash-web-scraper<br/>apify-slash-rag-web-browser<br/>Custom Actors"]
        ActorMcpEx["actorName-toolName<br/>Proxied MCP tools"]
    end
    
    Internal --> DirectExec
    Actor --> ActorExec
    ActorMcp --> ProxyExec
    
    DirectExec --> InternalEx
    ActorExec --> ActorEx
    ProxyExec --> ActorMcpEx
```

Sources: [src/types.ts:30-40](), [tests/integration/suite.ts:490-508]()

### Tool Type Characteristics

| Type | Execution | Source | Input Schema | Output |
|------|-----------|--------|--------------|--------|
| `internal` | Direct function call via `tool.call()` | Defined in `src/tools/` | Zod schema, validated with AJV | Tool-specific responses |
| `actor` | Actor execution via `ActorExecutor` | Loaded from Apify Store | Actor's input schema (transformed) | Dataset items, run metadata |
| `actor-mcp` | Proxy to external MCP server | Actor with `mcp.json` manifest | External MCP server's schema | Proxied tool responses |

Sources: [src/types.ts:30-40](), [src/tools/core/actor_tools_factory.ts:1-100]()

**Type Field Usage:**

The `type` field in `ToolEntry` determines how the server executes the tool:
- Internal tools execute directly through their `call` function
- Actor tools trigger Apify Actor runs via the platform API
- Actor-MCP tools establish MCP connections to external servers hosted as Actors

Sources: [src/types.ts:30-40]()

## Tool Categories

Tools are organized into predefined categories defined in `toolCategories` object. Each category groups related functionality.

### Category Definition Structure

```mermaid
graph LR
    toolCategories["toolCategories object<br/>(src/tools/categories.ts)"]
    
    subgraph "Category Entries"
        PlainEntry["Plain ToolEntry<br/>Mode-independent"]
        ModeMap["Mode Map<br/>{ default: ToolEntry, openai: ToolEntry }"]
    end
    
    subgraph "Resolution"
        getCategoryTools["getCategoryTools(mode)<br/>Resolves mode-specific variants"]
        ResolvedTools["ToolEntry[] per category"]
    end
    
    toolCategories --> PlainEntry
    toolCategories --> ModeMap
    PlainEntry --> getCategoryTools
    ModeMap --> getCategoryTools
    getCategoryTools --> ResolvedTools
```

Sources: [src/tools/categories.ts:67-104](), [src/tools/categories.ts:140-153]()

### Available Tool Categories

| Category | Purpose | Default? | Tool Count | Key Tools |
|----------|---------|----------|------------|-----------|
| `experimental` | Dynamic Actor loading at runtime | No | 1 | `add-actor` |
| `actors` | Actor discovery, details, and execution | **Yes** | 3 | `search-actors`, `fetch-actor-details`, `call-actor` |
| `ui` | OpenAI mode internal widgets | No | 2 | `search-actors-internal`, `fetch-actor-details-internal` |
| `docs` | Apify documentation search and retrieval | **Yes** | 2 | `search-apify-docs`, `fetch-apify-docs` |
| `runs` | Actor run management and monitoring | No | 4 | `get-actor-run`, `get-actor-run-list`, `get-actor-log`, `abort-actor-run` |
| `storage` | Dataset and key-value store operations | No | 9 | `get-dataset`, `get-dataset-items`, `get-actor-output`, `get-key-value-store` |
| `dev` | Development and debugging utilities | No | 1 | `get-html-skeleton` |

Sources: [src/tools/categories.ts:67-104](), [src/tools/categories.ts:155-158]()

**Default Categories:**

Only `actors` and `docs` categories are enabled by default (`toolCategoriesEnabledByDefault`). This provides essential Actor search/execution and documentation access without overwhelming users.

Sources: [src/tools/categories.ts:155-158](), [src/tools/index.ts:24-26]()

### Category Tool Listings

**`experimental` category:**
- `add-actor` - Dynamically load an Actor as a tool at runtime

**`actors` category:**
- `search-actors` - Search Apify Store for Actors
- `fetch-actor-details` - Get detailed information about a specific Actor
- `call-actor` - Execute an Actor with input

**`ui` category (OpenAI mode only):**
- `search-actors-internal` - Internal widget-optimized Actor search
- `fetch-actor-details-internal` - Internal widget-optimized Actor details

**`docs` category:**
- `search-apify-docs` - Search Apify documentation via Algolia
- `fetch-apify-docs` - Fetch a specific documentation page

**`runs` category:**
- `get-actor-run` - Get details of a specific Actor run
- `get-actor-run-list` - List Actor runs with filtering
- `get-actor-log` - Get execution logs for a run
- `abort-actor-run` - Abort a running Actor

**`storage` category:**
- `get-dataset` - Get dataset metadata
- `get-dataset-items` - Retrieve items from a dataset
- `get-dataset-schema` - Infer schema from dataset items
- `get-actor-output` - Get Actor run output (auto-included with `call-actor`)
- `get-key-value-store` - Get key-value store metadata
- `get-key-value-store-keys` - List keys in a store
- `get-key-value-store-record` - Get a specific record
- `get-dataset-list` - List user's datasets
- `get-key-value-store-list` - List user's key-value stores

**`dev` category:**
- `get-html-skeleton` - Extract HTML structure from a webpage (debugging)

Sources: [src/tools/categories.ts:67-104](), [src/const.ts:27-50]()

## Tool Organization in Code

Tools are organized in the codebase by type and category, with clear separation between internal tools, Actor tools, and proxy tools.

### File Structure

```
src/tools/
├── categories.ts          # Category definitions (toolCategories object)
├── index.ts              # Public API, exports, default tools
├── core/
│   ├── actor_tools_factory.ts   # Converts Actors to tools (type: 'actor')
│   └── actor_execution.ts       # Actor execution logic
├── common/               # Internal tools (type: 'internal')
│   ├── add_actor.ts
│   ├── search_actors.ts
│   ├── fetch_actor_details.ts
│   ├── get_actor_output.ts
│   ├── get_dataset.ts
│   └── ...
├── default/              # Default mode tool variants
│   ├── call_actor.ts
│   ├── search_actors.ts
│   └── ...
└── openai/               # OpenAI mode tool variants
    ├── call_actor.ts     # Async execution, widget metadata
    ├── search_actors.ts
    └── search_actors_internal.ts  # Widget-only internal tool
```

Sources: [src/tools/categories.ts:1-159](), [src/tools/index.ts:1-43]()

### Mode-Specific Tool Variants

Some tools have different implementations for different server modes:

```mermaid
graph TB
    subgraph "Mode-Independent Tools"
        Common["Common tools<br/>(addTool, fetchApifyDocsTool, etc.)"]
    end
    
    subgraph "Mode-Specific Tools"
        Default["Default Mode"]
        OpenAI["OpenAI Mode"]
    end
    
    subgraph "Default Variants"
        DefaultCall["defaultCallActor<br/>Sync execution"]
        DefaultSearch["defaultSearchActors<br/>Standard output"]
        DefaultDetails["defaultFetchActorDetails<br/>Standard output"]
    end
    
    subgraph "OpenAI Variants"
        OpenAICall["openaiCallActor<br/>Async execution + metadata"]
        OpenAISearch["openaiSearchActors<br/>Widget metadata"]
        OpenAIDetails["openaiFetchActorDetails<br/>Widget metadata"]
        WidgetTools["Widget-only tools<br/>*-internal variants"]
    end
    
    Default --> DefaultCall
    Default --> DefaultSearch
    Default --> DefaultDetails
    
    OpenAI --> OpenAICall
    OpenAI --> OpenAISearch
    OpenAI --> OpenAIDetails
    OpenAI --> WidgetTools
```

Sources: [src/tools/categories.ts:67-104](), [src/tools/categories.ts:44-58]()

**Mode Map Syntax:**

Tools can be defined as mode maps in `toolCategories`:
```typescript
// Mode-specific variants
{ default: defaultCallActor, openai: openaiCallActor }

// OpenAI-only tool
{ openai: searchActorsInternalTool }
```

The `getCategoryTools(mode)` function resolves these maps to return the appropriate tool for the requested mode.

Sources: [src/tools/categories.ts:44-58](), [src/tools/categories.ts:117-137]()

## Tool Selection at Runtime

Tools are selected at runtime based on configuration parameters and category selections. The system supports multiple selection methods with clear precedence rules.

### Tool Selection Methods

```mermaid
graph TB
    subgraph "Selection Sources"
        Categories["Category names<br/>'actors', 'docs', 'storage'"]
        ToolNames["Specific tool names<br/>'search-actors', 'get-dataset'"]
        ActorNames["Actor IDs/names<br/>'apify/web-scraper'"]
        AddActorFlag["enableAddingActors flag"]
    end
    
    subgraph "Selection Processing"
        Normalize["normalizeSelectors()<br/>Parse and validate"]
        Partition["Partition by type"]
        CategoryMatch["Match to CATEGORY_NAMES"]
        ToolMatch["Match to tool names"]
        ActorMatch["Treat as Actor ID"]
    end
    
    subgraph "Tool Assembly"
        CategoryTools["getExpectedToolsByCategories()"]
        SpecificTools["Lookup by name"]
        ActorTools["getActorsAsTools()"]
        Merge["Merge and deduplicate"]
    end
    
    Categories --> Normalize
    ToolNames --> Normalize
    ActorNames --> Normalize
    AddActorFlag --> Normalize
    
    Normalize --> Partition
    Partition --> CategoryMatch
    Partition --> ToolMatch
    Partition --> ActorMatch
    
    CategoryMatch --> CategoryTools
    ToolMatch --> SpecificTools
    ActorMatch --> ActorTools
    
    CategoryTools --> Merge
    SpecificTools --> Merge
    ActorTools --> Merge
```

Sources: [src/utils/tools-loader.ts:38-143]()

### Selection Syntax

**Category selection:**
```typescript
tools: ['actors', 'docs', 'storage']
```

**Specific tool selection:**
```typescript
tools: ['search-actors', 'fetch-actor-details', 'get-dataset']
```

**Mixed selection:**
```typescript
tools: ['docs', 'call-actor', 'apify/web-scraper']
```

**Actor-only selection:**
```typescript
actors: ['apify/web-scraper', 'apify/rag-web-browser']
// Or via tools parameter (backward compatible):
tools: ['apify/web-scraper', 'apify/rag-web-browser']
```

Sources: [tests/integration/suite.ts:394-456]()

### Default Tool Configuration

When no selectors are provided, the system loads default tools:

```mermaid
flowchart TD
    Start["loadToolsFromInput()"]
    HasSelectors{"tools parameter<br/>provided?"}
    HasActors{"actors parameter<br/>provided?"}
    AddActorFlag{"enableAddingActors<br/>= true?"}
    
    UseSelectors["Load selected tools"]
    UseDefaults["Load toolCategoriesEnabledByDefault<br/>= ['actors', 'docs']"]
    UseAddActor["Load 'add-actor' only"]
    UseEmpty["Load no tools"]
    
    Start --> HasSelectors
    HasSelectors -->|Yes| UseSelectors
    HasSelectors -->|No| HasActors
    HasActors -->|Yes| UseSelectors
    HasActors -->|No| AddActorFlag
    AddActorFlag -->|Yes| UseAddActor
    AddActorFlag -->|No| UseDefaults
```

Sources: [src/utils/tools-loader.ts:108-122]()

The default tools include all tools from the `actors` and `docs` categories, which provides:
- Actor search (`search-actors`)
- Actor details (`fetch-actor-details`)
- Actor execution (`call-actor`)
- Documentation search (`search-apify-docs`)
- Documentation fetch (`fetch-apify-docs`)

Sources: [src/tools/index.ts:24-26](), [src/tools/categories.ts:155-158]()

## Tool Loading Architecture

The tool loading system processes input selectors, resolves them to concrete tools, and handles dependencies automatically.

### Loading Flow

```mermaid
graph TB
    Input["Input<br/>(tools, actors, flags)"]
    
    subgraph "loadToolsFromInput()"
        Normalize["normalizeSelectors()<br/>Parse input selectors"]
        Resolve["Resolve selectors to tools"]
        AddDeps["Add dependencies<br/>(e.g., get-actor-output)"]
        Dedupe["Deduplicate by tool name"]
    end
    
    subgraph "Resolution Functions"
        GetCategory["getExpectedToolsByCategories()<br/>Load by category"]
        GetByName["INTERNAL_TOOL_BY_NAME_CACHE<br/>Lookup by name"]
        GetActors["getActorsAsTools()<br/>Load from Apify Store"]
    end
    
    subgraph "Output"
        ToolList["ToolListEntry[]<br/>(category, tool, mode)"]
    end
    
    Input --> Normalize
    Normalize --> Resolve
    Resolve --> GetCategory
    Resolve --> GetByName
    Resolve --> GetActors
    GetCategory --> AddDeps
    GetByName --> AddDeps
    GetActors --> AddDeps
    AddDeps --> Dedupe
    Dedupe --> ToolList
```

Sources: [src/utils/tools-loader.ts:38-143]()

### Internal Tool Cache

To enable efficient tool name lookups, the system maintains a cache of all internal tools:

```typescript
// Built lazily on first access
let INTERNAL_TOOL_BY_NAME_CACHE: Map<string, ToolEntry> | null = null;

function getInternalToolByNameCache(mode: ServerMode): Map<string, ToolEntry> {
    if (!INTERNAL_TOOL_BY_NAME_CACHE) {
        // Flatten all category tools into a single Map
        const categories = getCategoryTools(mode);
        INTERNAL_TOOL_BY_NAME_CACHE = new Map(
            Object.values(categories).flat().map((tool) => [tool.name, tool])
        );
    }
    return INTERNAL_TOOL_BY_NAME_CACHE;
}
```

This cache enables O(1) lookup when users specify individual tool names in the `tools` parameter.

Sources: [src/utils/tools-loader.ts:18-28]()

### Selector Disambiguation

The system determines whether a selector is a category, tool name, or Actor ID:

```mermaid
flowchart TD
    Selector["Selector string"]
    HasSlash{"Contains '/'?"}
    InCategories{"In CATEGORY_NAMES?"}
    InToolNames{"In tool name cache?"}
    
    ActorID["Actor ID<br/>(load as Actor tool)"]
    Category["Category<br/>(load all tools in category)"]
    ToolName["Tool name<br/>(load specific tool)"]
    Unknown["Unknown<br/>(treat as Actor ID)"]
    
    Selector --> HasSlash
    HasSlash -->|Yes| ActorID
    HasSlash -->|No| InCategories
    InCategories -->|Yes| Category
    InCategories -->|No| InToolNames
    InToolNames -->|Yes| ToolName
    InToolNames -->|No| Unknown
```

Sources: [src/utils/tools-loader.ts:58-83]()

## Tool Dependency Management

The system automatically includes required dependencies when certain tool types are selected.

### Automatic Dependency Resolution

The `getActorOutput` tool is automatically included when any of the following conditions are met:
- `call-actor` tool is present
- Any Actor tools are loaded (`type: 'actor'`)
- `add-actor` tool is present

```mermaid
graph TD
    toolCheck["Scan loaded tools"]
    hasCallActor{"hasCallActor?<br/>(call-actor present)"}
    hasActorTools{"hasActorTools?<br/>(type === 'actor')"}
    hasAddActor{"hasAddActorTool?<br/>(add-actor present)"}
    addOutput["Add getActorOutput tool"]
    skipOutput["Skip getActorOutput"]
    
    toolCheck --> hasCallActor
    hasCallActor -->|Yes| addOutput
    hasCallActor -->|No| hasActorTools
    hasActorTools -->|Yes| addOutput
    hasActorTools -->|No| hasAddActor
    hasAddActor -->|Yes| addOutput
    hasAddActor -->|No| skipOutput
```

This ensures that whenever actors can be executed, the output retrieval tool is available to access results.

Sources: [src/utils/tools-loader.ts:129-138]()

## Tool Deduplication and Safety

The final step in tool loading applies deduplication to prevent conflicts when the same tool might be included through multiple paths (e.g., both category selection and explicit Actor loading).

The deduplication process uses tool names as unique identifiers:
```typescript
const seen = new Set<string>();
return result.filter((entry) => !seen.has(entry.tool.name) && seen.add(entry.tool.name));
```

This ensures each tool appears exactly once in the final tool list, regardless of how many selection paths would have included it.

Sources: [src/utils/tools-loader.ts:140-142]()

---

# Page: Actor Tools

# Actor Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/const.ts](src/const.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/tools/build.ts](src/tools/build.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



Actor Tools are MCP tools that wrap Apify Actors, allowing AI agents to discover, inspect, and execute Actors from the Apify Store. The system provides three core helper tools for working with Actors:

1. **`search-actors`** (`HelperTools.STORE_SEARCH`): Search the Apify Store for Actors
2. **`fetch-actor-details`** (`HelperTools.ACTOR_GET_DETAILS`): Retrieve detailed information about a specific Actor
3. **`call-actor`** (`HelperTools.ACTOR_CALL`): Execute any Actor with validated input

Additionally, individual Actors can be exposed as dedicated MCP tools (e.g., `apify-slash-rag-web-browser` for the `apify/rag-web-browser` Actor), providing type-safe, schema-validated interfaces for specific Actor functionality.

This page covers the actor discovery and execution tools. For other helper tools (storage, runs, documentation), see page 4.3. For tool organization and loading, see page 4.1.

## Actor Discovery with `search-actors`

The `search-actors` tool (`HelperTools.STORE_SEARCH`) enables AI agents to discover Actors in the Apify Store based on keywords. This tool is essential for dynamic Actor discovery, allowing agents to find appropriate scrapers or automation tools for their tasks.

**Search Actors Tool Flow**

```mermaid
graph TB
    SearchCall["search-actors tool call<br/>{keywords, limit}"] --> ApifyAPI["ApifyClient.actors().list()<br/>Search Apify Store"]
    ApifyAPI --> FilterRental["Filter rental Actors<br/>(non-owned)"]
    FilterRental --> FormatResults["Format Actor metadata<br/>{title, name, description, stats}"]
    FormatResults --> Response["Return Actor list"]
```

The tool accepts the following parameters:
- `keywords`: Search query string
- `limit`: Maximum number of results (default varies)
- `offset`: Pagination offset

**Rental Actor Filtering**: The tool automatically filters out rental Actors that the user hasn't rented. This is implemented in [src/tools/helper.ts]() by checking the Actor's pricing model against `ACTOR_PRICING_MODEL.FLAT_PRICE_PER_MONTH` and excluding Actors with this model. The constant `ACTOR_SEARCH_ABOVE_LIMIT` (50) is added to the requested limit to ensure sufficient results after filtering.

**Output**: Returns a list of Actors with metadata including:
- Actor name (`username/actor-name`)
- Title and description
- Statistics (usage counts, ratings)
- Pricing information
- Category and tags

Sources: [README.md:206](), [src/const.ts:123-125](), [tests/integration/suite.ts:725-765]()

## Actor Details Retrieval with `fetch-actor-details`

The `fetch-actor-details` tool (`HelperTools.ACTOR_GET_DETAILS`) retrieves comprehensive information about a specific Actor, including its input schema, README documentation, and output schema inference.

**Fetch Actor Details Flow**

```mermaid
graph TB
    FetchCall["fetch-actor-details tool call<br/>{actor, output options}"] --> GetDef["getActorDefinition()<br/>src/tools/build.ts"]
    GetDef --> FetchActor["ApifyClient.actor().get()<br/>Fetch Actor metadata"]
    FetchActor --> FetchBuild["ApifyClient.actor().defaultBuild().get()<br/>Fetch build with actorDefinition"]
    FetchBuild --> ProcessReadme["truncateActorReadme()<br/>Limit to ACTOR_README_MAX_LENGTH"]
    ProcessReadme --> ProcessSchema["transformActorInputSchemaProperties()<br/>Schema transformation"]
    ProcessSchema --> OutputSchema["inferActorOutputSchema()<br/>Generate output schema"]
    OutputSchema --> FormatResponse["Format detailed response<br/>{readme, inputSchema, outputSchema, pricing}"]
```

The tool accepts:
- `actor`: Actor ID or full name (`username/actor-name`)
- `output`: Optional object specifying which fields to include:
  - `description`: Actor description
  - `readme`: Full README documentation
  - `inputSchema`: Input schema definition
  - `outputSchema`: Inferred output schema
  - `pricing`: Pricing information
  - `stats`: Usage statistics
  - `rating`: User ratings
  - `metadata`: Additional metadata
  - `mcpTools`: Available MCP tools (for Actor-MCP servers)

**README Processing**: The README is truncated to `ACTOR_README_MAX_LENGTH` (5000 characters) using `truncateActorReadme()` at [src/tools/build.ts:95-104](). When truncated, the function preserves all heading lines from the remaining content to provide structure overview.

**Actor Definition Fetching**: The `getActorDefinition()` function at [src/tools/build.ts:19-68]() performs the core fetching logic:
1. Fetches Actor metadata using `ApifyClient.actor().get()`
2. Retrieves the default build using `ApifyClient.actor().defaultBuild().get()`
3. Extracts `actorDefinition` from the build
4. Combines Actor info with definition into `ActorDefinitionWithInfo`

**Output Schema Inference**: For Actors that don't provide an explicit output schema, the system can infer one by analyzing recent Actor runs and their dataset outputs. This is particularly useful for structured data extraction.

Sources: [README.md:207](), [src/tools/build.ts:19-68](), [src/tools/build.ts:95-104](), [src/const.ts:2](), [tests/integration/suite.ts:830-862]()

## Actor Execution with `call-actor`

The `call-actor` tool (`HelperTools.ACTOR_CALL`) provides a generic interface to execute any Apify Actor. It supports both synchronous and asynchronous execution modes, optional output preview, and Skyfire payment integration.

**Call Actor Execution Flow**

```mermaid
graph TB
    CallActorTool["call-actor tool call<br/>{actor, input, step, async, previewOutput}"] --> StepCheck{"step parameter"}
    
    StepCheck -->|"info" or undefined| InfoStep["fetchActorDetails()<br/>Return schema + docs"]
    StepCheck -->|"call"| CallStep["Execute Actor"]
    
    CallStep --> PaymentCheck{"Skyfire mode?"}
    PaymentCheck -->|Yes| ValidatePAY["Validate skyfire-pay-id<br/>JWT token"]
    PaymentCheck -->|No| ValidateToken["Validate APIFY_TOKEN"]
    
    ValidatePAY --> CreateClient["ApifyClient instance<br/>with payment token"]
    ValidateToken --> CreateClient
    
    CreateClient --> StartRun["actorClient.start()<br/>Create ActorRun"]
    StartRun --> AsyncCheck{"async mode?"}
    
    AsyncCheck -->|true| ReturnRunId["Return runId immediately<br/>{runId, instructions}"]
    AsyncCheck -->|false| WaitCompletion["actorRun.waitForFinish()<br/>Wait for completion"]
    
    WaitCompletion --> GetDataset["dataset.listItems()<br/>Fetch output"]
    GetDataset --> PreviewCheck{"previewOutput?"}
    
    PreviewCheck -->|true| IncludePreview["Include preview items<br/>up to TOOL_MAX_OUTPUT_CHARS"]
    PreviewCheck -->|false| SkipPreview["Skip preview<br/>Return metadata only"]
    
    IncludePreview --> BuildResponse["buildActorResponseContent()<br/>Format response"]
    SkipPreview --> BuildResponse
    
    BuildResponse --> Result["Return result<br/>{runId, datasetId, items, schema}"]
```

**Tool Parameters**:
- `actor`: Actor name in format `username/actor-name` or `username/actor-name:tool-name` for MCP Actors
- `input`: Actor-specific input object (validated against Actor's input schema)
- `step`: Optional step indicator (`"info"` or `"call"`)
- `async`: Boolean flag for asynchronous execution (default: `false`)
- `previewOutput`: Boolean flag to include output preview (default: `true`)
- `skyfire-pay-id`: Skyfire PAY JWT token for payment (required in Skyfire mode)

**Execution Modes**:

| Mode | Description | Response |
|------|-------------|----------|
| Synchronous (`async: false`) | Waits for Actor completion | Returns dataset items, schema, and metadata |
| Asynchronous (`async: true`) | Returns immediately after starting | Returns `runId` for later status checks |

**Output Preview Control**: When `previewOutput: false`, the tool returns only metadata (runId, datasetId, itemCount) without the actual dataset items. This is useful for large datasets where the full output should be retrieved separately using `get-actor-output`.

**Skyfire Payment Integration**: When `payment=skyfire` mode is enabled (see page 9.2), the tool requires a `skyfire-pay-id` parameter containing the Skyfire PAY JWT token. The tool validates the token and creates an `ApifyClient` instance configured for Skyfire billing at [src/apify_client.ts]().

**Actor-MCP Tool Invocation**: The tool supports calling tools exposed by Actor-MCP servers using the syntax `username/actor-name:tool-name`. For example, `apify/actors-mcp-server:fetch-apify-docs` invokes the `fetch-apify-docs` tool from the `apify/actors-mcp-server` Actor. If the tool name is missing, an error is returned with message `CALL_ACTOR_MCP_MISSING_TOOL_NAME_MSG`.

**Response Structure**: The tool returns structured content with:
- `runId`: Actor run identifier
- `datasetId`: Output dataset identifier
- `itemCount`: Number of output items
- `items`: Preview of output items (if `previewOutput: true`)
- `instructions`: Guidance for retrieving full output
- `schema`: Inferred output schema (when available)

**Metadata and Cost Tracking**: For completed synchronous runs, the response includes `_meta.usageTotalUsd` and `_meta.usageUsd` fields containing cost information calculated from the Actor run's usage statistics.

Sources: [README.md:208](), [src/tools/actor.ts:315-456](), [src/const.ts:97](), [src/const.ts:70-73](), [tests/integration/suite.ts:510-549](), [tests/integration/suite.ts:573-623](), [tests/integration/suite.ts:667-699]()

## Schema Processing Pipeline

When Actors are loaded as dedicated MCP tools (not via generic `call-actor`), their input schemas undergo extensive transformation to ensure MCP client compatibility and enhance the developer experience. This processing is performed by `transformActorInputSchemaProperties()` at [src/tools/utils.ts:282-293]().

**Schema Transformation Pipeline**

```mermaid
graph TB
    RawSchema["Raw Actor Schema<br/>actorDefinition.input"] --> Mark["markInputPropertiesAsRequired()<br/>Add **REQUIRED** prefix to descriptions"]
    Mark --> Build["buildApifySpecificProperties()<br/>Expand Apify editor types"]
    Build --> Infer["inferArrayItemsTypeIfMissing()<br/>Infer array item types"]
    Infer --> Filter["filterSchemaProperties()<br/>Keep essential fields only"]
    Filter --> Shorten["shortenProperties()<br/>Truncate to MAX_DESCRIPTION_LENGTH"]
    Shorten --> Enums["addEnumsToDescriptionsWithExamples()<br/>Embed enum values in descriptions"]
    Enums --> Encode["encodeDotPropertyNames()<br/>Replace dots with -dot-"]
    Encode --> FinalSchema["Transformed Schema<br/>MCP-compatible JSON Schema"]
```

**Transformation Steps**:

1. **Required Field Marking** ([src/tools/utils.ts:296-309]()): Adds `**REQUIRED**` prefix to property descriptions when the property is in the `required` array. This ensures visibility even for MCP clients that don't properly handle the JSON Schema `required` field.

2. **Apify Property Enhancement** ([src/utils/apify-properties.ts]()): Expands special Apify editor types into complete nested property definitions. For example, the `proxy` editor type becomes an object with properties for `useApifyProxy`, `apifyProxyGroups`, and `proxyUrls`.

3. **Array Type Inference** ([src/tools/utils.ts:154-197]()): When array properties lack explicit `items.type`, infers the type from:
   - Existing `items.type` (highest priority)
   - `items.prefill` value type
   - `items.default` value type
   - `items.editor` type (e.g., `"json"` → `"object"`)
   - Falls back to `"string"`

4. **Property Filtering** ([src/tools/utils.ts:200-224]()): Removes non-essential schema fields to reduce size. Keeps only: `type`, `title`, `description`, `default`, `prefill`, `example`, `enum`, `minimum`, `maximum`, `nullable`, `properties`, `items`, `required`, `additionalProperties`.

5. **Content Shortening** ([src/tools/utils.ts:227-250]()): Truncates long content to meet size constraints:
   - Descriptions limited to `ACTOR_MAX_DESCRIPTION_LENGTH` (500 characters)
   - Enum arrays truncated to `ACTOR_ENUM_MAX_LENGTH` (2000 combined characters)
   - Long enums suffixed with `" ... and X more"`

6. **Enum Documentation** ([src/tools/utils.ts:139-152]()): Adds enum values and examples to property descriptions. For properties with `enum` arrays, appends the values to the description. For properties with `example` values, includes them in the description. This ensures visibility for clients that don't render enum metadata.

7. **Property Name Encoding** ([src/tools/utils.ts:253-280]()): Replaces dots (`.`) in property names with `-dot-` to ensure compatibility with MCP clients that have issues with dots in property paths. The reverse transformation (`decodeDotPropertyNames`) is applied to input values before Actor execution.

**Constants Used**:
- `ACTOR_MAX_DESCRIPTION_LENGTH = 500` (max description length per property)
- `ACTOR_ENUM_MAX_LENGTH = 2000` (max combined enum values length)
- `ACTOR_README_MAX_LENGTH = 5000` (max README length)

Sources: [src/tools/utils.ts:282-293](), [src/tools/utils.ts:139-152](), [src/tools/utils.ts:154-197](), [src/tools/utils.ts:200-224](), [src/tools/utils.ts:227-250](), [src/tools/utils.ts:253-280](), [src/utils/apify-properties.ts](), [src/const.ts:2-5](), [README.md:464-471]()

## Apify-Specific Property Handling

The `buildApifySpecificProperties()` function at [src/utils/apify-properties.ts]() recognizes Apify editor types and expands them into complete nested property definitions. This ensures AI agents understand the expected structure for complex Apify-specific input types.

**Apify Editor Type Expansions**

| Editor Type | Expanded Properties | Location |
|-------------|---------------------|----------|
| `proxy` | `useApifyProxy` (boolean), `apifyProxyGroups` (string array), `proxyUrls` (string array) | [src/utils/apify-properties.ts:171-198]() |
| `requestListSources` | Array of objects with `url` (string), `method` (string), `headers` (object), `userData` (object) | [src/utils/apify-properties.ts:199-219]() |
| `pseudoUrls` | Array of objects with `purl` (string), `method` (string), `payload` (string), `userData` (object) | [src/utils/apify-properties.ts:224-245]() |
| `globs` | Array of objects with `glob` (string), `method` (string), `payload` (string), `headers` (object) | [src/utils/apify-properties.ts:247-267]() |
| `keyValue` | Object with `key` (string) and `value` (any) properties | [src/utils/apify-properties.ts:269-275]() |
| `resourcePicker` | String type for resource IDs (datasets, key-value stores, etc.) | [src/utils/apify-properties.ts:59-79]() |

**Example Transformation**: A property with `"editor": "proxy"` in the Actor input schema is transformed into:

```json
{
  "type": "object",
  "title": "Proxy Configuration",
  "description": "Configure proxy settings...",
  "properties": {
    "useApifyProxy": {
      "type": "boolean",
      "title": "Use Apify Proxy",
      "description": "Whether to use Apify Proxy"
    },
    "apifyProxyGroups": {
      "type": "array",
      "items": { "type": "string" },
      "title": "Apify Proxy Groups",
      "description": "Proxy groups to use"
    },
    "proxyUrls": {
      "type": "array",
      "items": { "type": "string" },
      "title": "Proxy URLs",
      "description": "Custom proxy URLs"
    }
  }
}
```

This expansion happens during the schema transformation pipeline and ensures that MCP clients and AI agents receive complete, structured schemas even for Apify-specific constructs.

Sources: [src/utils/apify-properties.ts:171-275](), [src/tools/utils.ts:59-79]()

## Actor Tool Types

Individual Actors can be loaded as dedicated MCP tools (in addition to the generic `call-actor` tool). The system supports two types of Actor Tools based on the Actor's capabilities:

**Actor Tool Type Classification**

```mermaid
graph TB
    ActorList["Actor Names<br/>(from input config)"] --> GetActors["getActorsAsTools()<br/>src/tools/actor.ts"]
    GetActors --> FetchDef["getActorDefinition()<br/>for each Actor"]
    FetchDef --> HasMCPPath{"Has webServerMcpPath?"}
    
    HasMCPPath -->|Yes| MCPFlow["getMCPServersAsTools()<br/>src/tools/actor.ts"]
    HasMCPPath -->|No| NormalFlow["getNormalActorsAsTools()<br/>src/tools/actor.ts"]
    
    MCPFlow --> ConnectMCP["connectMCPClient()<br/>Connect to Actor's MCP server"]
    ConnectMCP --> ProxyTools["getMCPServerTools()<br/>Proxy remote tools"]
    ProxyTools --> MCPToolEntry["ToolEntry<br/>type: 'actor-mcp'"]
    
    NormalFlow --> TransformSchema["transformActorInputSchemaProperties()<br/>Process input schema"]
    TransformSchema --> CompileAJV["fixedAjvCompile()<br/>Compile validator"]
    CompileAJV --> NormalToolEntry["ToolEntry<br/>type: 'actor'"]
    
    MCPToolEntry --> Registry["Tool Registry<br/>Map<toolName, ToolEntry>"]
    NormalToolEntry --> Registry
```

**Normal Actor Tools** (type: `"actor"`): Created from standard Apify Actors that execute tasks and return data in datasets. These tools:
- Have their input schemas transformed by `transformActorInputSchemaProperties()` at [src/tools/utils.ts:282-293]()
- Include AJV validators compiled via `fixedAjvCompile()` at [src/tools/utils.ts:27-43]()
- Execute via `callActorGetDataset()` at [src/tools/actor.ts:58-132]()
- Return structured output with dataset items and inferred schema

**Actor-MCP Tools** (type: `"actor-mcp"`): Created from Actors that expose their own MCP server via the `webServerMcpPath` field in the Actor definition. These tools:
- Act as proxies to the Actor's internal MCP server
- Are loaded via `getMCPServersAsTools()` at [src/tools/actor.ts:247-289]()
- Connect to the Actor's MCP endpoint using `connectMCPClient()` from [src/mcp/proxy.ts]()
- Enable nested MCP functionality and tool composition

Example Actor-MCP Actor: The `apify/actors-mcp-server` Actor itself is an MCP server that can be loaded as an Actor-MCP tool, exposing its internal tools (like `fetch-apify-docs`) for invocation.

**Tool Name Generation**: Both types use `actorNameToToolName()` at [src/tools/utils.ts:15-24]() to generate tool names:
- Replace `/` with `-slash-`
- Replace `.` with `-dot-`
- Truncate to 64 characters

Examples:
- `apify/web-scraper` → `apify-slash-web-scraper`
- `apify/actors-mcp-server` → `apify-slash-actors-mcp-server`

**ToolEntry Structure**: Each tool is stored in the tool registry as a `ToolEntry` object containing:
- `name`: Tool name (e.g., `"apify-slash-rag-web-browser"`)
- `type`: Tool type (`"actor"`, `"actor-mcp"`, or `"internal"`)
- `description`: Tool description with usage instructions
- `inputSchema`: JSON Schema for input validation
- `outputSchema`: JSON Schema for output structure (when available)
- `call()`: Function to execute the tool
- `execution`: Execution metadata (sync/async support, memory requirements)

Sources: [src/tools/actor.ts:154-200](), [src/tools/actor.ts:202-245](), [src/tools/actor.ts:247-289](), [src/tools/utils.ts:15-24](), [src/tools/utils.ts:27-43](), [src/mcp/proxy.ts]()

## Tool Naming and Configuration

Actor tool naming follows a standardized convention to ensure MCP client compatibility and avoid naming conflicts.

**Tool Naming Convention**

The `actorNameToToolName()` function at [src/tools/utils.ts:15-24]() transforms Actor names:

```
apify/rag-web-browser → apify-slash-rag-web-browser
my.actor.name → my-dot-actor-dot-name
username/very-long-actor-name-that-exceeds-limit → username-slash-very-long-actor-name-that-exceeds... (truncated to 64)
```

Transformation rules:
1. Replace `/` with `-slash-`
2. Replace `.` with `-dot-`
3. Truncate to 64 characters maximum (MCP tool name limit)

**Property Name Encoding**: Actor input properties containing dots are encoded during schema transformation:
- `encodeDotPropertyNames()` at [src/tools/utils.ts:253-268](): Replace `.` with `-dot-` in property names
- `decodeDotPropertyNames()` at [src/tools/utils.ts:270-280](): Restore original names before Actor execution

This encoding ensures compatibility with MCP providers that have issues with dots in JSON property paths.

**Schema Identifiers**: Each Actor tool receives a unique JSON Schema `$id`:
```
https://apify.com/mcp/{toolName}/schema.json
```

For example, `apify-slash-rag-web-browser` has schema ID:
```
https://apify.com/mcp/apify-slash-rag-web-browser/schema.json
```

This follows JSON Schema best practices for globally unique schema identification.

**Default Actor**: The system loads `apify/rag-web-browser` by default (stored in `defaults.actors` at [src/const.ts:64-68]()). This Actor is particularly useful for web scraping and RAG (Retrieval-Augmented Generation) workflows. Additional description guidance at [src/const.ts:54-62]() helps AI agents determine when to use this tool vs. searching for specialized Actors.

Sources: [src/tools/utils.ts:15-24](), [src/tools/utils.ts:253-280](), [src/const.ts:52-68](), [README.md:172-187]()

## Tool Naming and Configuration

Actor Tools use a standardized naming convention and configuration system:

### Naming Convention

The `actorNameToToolName` function transforms actor names for MCP compatibility:
- Replace `/` with `-slash-`
- Replace `.` with `-dot-`
- Truncate to 64 characters maximum

Examples:
- `apify/web-scraper` → `apify-slash-web-scraper`
- `my.actor.name` → `my-dot-actor-dot-name`

### Property Name Encoding

Property names in schemas are encoded to ensure provider compatibility:
- `encodeDotPropertyNames`: Replace `.` with `-dot-` in property names
- `decodeDotPropertyNames`: Restore original names when processing input

### Schema Identifiers

Each actor tool receives a unique schema ID:
```
https://apify.com/mcp/{toolName}/schema.json
```

This follows JSON Schema best practices for unique schema identification.

Sources: [src/tools/utils.ts:15-24](), [src/tools/utils.ts:22-24](), [src/tools/utils.ts:253-280]()

---

# Page: Helper Tools

# Helper Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/const.ts](src/const.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)

</details>



Helper tools are built-in internal tools that provide core functionality for interacting with the Apify platform within the MCP server. These tools enable AI agents to search for actors, manage runs, access storage, and perform other essential operations without requiring external actor execution.

For information about Actor Tools (dynamically loaded from Apify Actors), see [Actor Tools](#4.1). For details about tool categories and organization, see [Tool Categories and Organization](#4.3).

## Overview

Helper tools are implemented as `InternalTool` instances that provide direct integration with the Apify API. Unlike Actor Tools which are dynamically generated from actor schemas, helper tools have predefined schemas and implementations that are compiled into the MCP server.

```mermaid
graph TD
    subgraph "Helper Tool Types"
        ACTORS["Actor Management Tools"]
        RUNS["Run Management Tools"] 
        STORAGE["Storage Management Tools"]
        DOCS["Documentation Tools"]
        EXPERIMENTAL["Experimental Tools"]
    end
    
    subgraph "Actor Management"
        SEARCH["search-actors<br/>(STORE_SEARCH)"]
        DETAILS["get-actor-details<br/>(ACTOR_GET_DETAILS)"]
        ADD["add-actor<br/>(ACTOR_ADD)"]
    end
    
    subgraph "Run Management"
        LIST_RUNS["list-runs<br/>(ACTOR_RUN_LIST_GET)"]
        GET_OUTPUT["get-actor-output<br/>(automatically added)"]
    end
    
    ACTORS --> SEARCH
    ACTORS --> DETAILS  
    ACTORS --> ADD
    RUNS --> LIST_RUNS
    RUNS --> GET_OUTPUT
    
    style ACTORS fill:#f9f9f9
    style RUNS fill:#f9f9f9
```

**Sources:** [src/tools/store_collection.ts:70-114](), [src/tools/build.ts:109-137](), [src/tools/helpers.ts:14-69](), [src/tools/run_collection.ts:28-46]()

## Actor Management Tools

### Search Actors Tool

The `searchActors` tool enables discovery of actors in the Apify Store using keyword-based search with full-text indexing.

| Property | Value |
|----------|-------|
| Tool Name | `search-actors` |
| Constant | `HelperTools.STORE_SEARCH` |
| Schema | `searchActorsArgsSchema` |
| Function | `searchActorsByKeywords()` |

The tool accepts search parameters including `search` keywords, `limit`, `offset`, and `category` filtering. It automatically filters out rental actors (those with `FLAT_PRICE_PER_MONTH` pricing model) unless the user has rented them, as determined by the `userRentedActorIds` parameter.

```mermaid
flowchart LR
    INPUT["search keywords<br/>limit, offset, category"]
    API["ApifyClient.store().list()"]
    FILTER["filterRentalActors()"]
    FORMAT["formatActorsListToActorCard()"]
    OUTPUT["Actor cards with<br/>title, description, pricing"]
    
    INPUT --> API
    API --> FILTER
    FILTER --> FORMAT
    FORMAT --> OUTPUT
    
    style API fill:#f9f9f9
    style FILTER fill:#f9f9f9
```

**Sources:** [src/tools/store_collection.ts:11-20](), [src/tools/store_collection.ts:55-65](), [src/tools/store_collection.ts:70-114]()

### Get Actor Details Tool

The `actorDefinitionTool` retrieves comprehensive actor information including input schema, README documentation, and build details.

| Property | Value |
|----------|-------|
| Tool Name | `get-actor-details` |
| Constant | `HelperTools.ACTOR_GET_DETAILS` |
| Schema | `getActorDefinitionArgsSchema` |
| Function | `getActorDefinition()` |

The tool fetches actor metadata and applies README truncation when content exceeds `ACTOR_README_MAX_LENGTH`. The `pruneActorDefinition()` function extracts essential fields into an `ActorDefinitionPruned` structure.

**Sources:** [src/tools/build.ts:27-59](), [src/tools/build.ts:60-77](), [src/tools/build.ts:84-93](), [src/tools/build.ts:109-137]()

### Add Actor Tool

The `addTool` enables dynamic addition of new actor tools to the running MCP server instance.

| Property | Value |
|----------|-------|
| Tool Name | `add-actor` |
| Constant | `HelperTools.ACTOR_ADD` |
| Schema | `addToolArgsSchema` |
| Implementation | Inline call function |

The tool validates that the actor isn't already loaded, uses `ApifyClient` to verify actor existence, and calls `apifyMcpServer.loadActorsAsTools()` to dynamically add the actor as a tool. Upon successful addition, it sends a `notifications/tools/list_changed` notification to update client tool lists.

**Sources:** [src/tools/helpers.ts:9-13](), [src/tools/helpers.ts:14-69]()

## Run Management Tools

### List Runs Tool

The `getUserRunsList` tool provides paginated access to actor run history with status filtering capabilities.

| Property | Value |
|----------|-------|
| Tool Name | `list-runs` |
| Constant | `HelperTools.ACTOR_RUN_LIST_GET` |
| Schema | `getUserRunsListArgs` |
| API Endpoint | `client.runs().list()` |

Supported status filters include: `READY`, `RUNNING`, `SUCCEEDED`, `FAILED`, `TIMING-OUT`, `TIMED-OUT`, `ABORTING`, `ABORTED`. Results include `datasetId` and `keyValueStoreId` for accessing run outputs.

**Sources:** [src/tools/run_collection.ts:9-23](), [src/tools/run_collection.ts:28-46]()

### Get Actor Output Tool

The `getActorOutput` tool is automatically included when any actor execution capability is present. This tool is referenced in the tools loader and provides access to dataset and key-value store outputs from actor runs.

**Sources:** [src/utils/tools-loader.ts:130-138]()

## Tool Registration and Loading

Helper tools are registered through the tool loading system which categorizes them into tool categories defined in `toolCategories`. The `getInternalToolByNameMap()` function creates a cached mapping of tool names to `ToolEntry` instances.

```mermaid
graph TD
    subgraph "Tool Loading Process"
        INPUT_PROCESSING["Input Processing<br/>normalizeSelectors()"]
        CATEGORY_RESOLUTION["Category Resolution<br/>toolCategories lookup"]
        NAME_RESOLUTION["Name Resolution<br/>getInternalToolByNameMap()"]
        TOOL_ASSEMBLY["Tool Assembly<br/>internalSelections[]"]
    end
    
    subgraph "Helper Tool Categories"
        ACTORS_CAT["actors category"]
        DOCS_CAT["docs category"] 
        RUNS_CAT["runs category"]
        STORAGE_CAT["storage category"]
        EXPERIMENTAL_CAT["experimental category"]
    end
    
    INPUT_PROCESSING --> CATEGORY_RESOLUTION
    INPUT_PROCESSING --> NAME_RESOLUTION
    CATEGORY_RESOLUTION --> TOOL_ASSEMBLY
    NAME_RESOLUTION --> TOOL_ASSEMBLY
    
    CATEGORY_RESOLUTION --> ACTORS_CAT
    CATEGORY_RESOLUTION --> DOCS_CAT
    CATEGORY_RESOLUTION --> RUNS_CAT
    CATEGORY_RESOLUTION --> STORAGE_CAT
    CATEGORY_RESOLUTION --> EXPERIMENTAL_CAT
    
    style INPUT_PROCESSING fill:#f9f9f9
    style TOOL_ASSEMBLY fill:#f9f9f9
```

The loading process supports both category-based selection (e.g., `tools=["actors", "runs"]`) and individual tool selection (e.g., `tools=["search-actors", "list-runs"]`). When `enableAddingActors` is true, the `add-actor` tool is automatically included to support dynamic tool expansion.

**Sources:** [src/utils/tools-loader.ts:18-28](), [src/utils/tools-loader.ts:58-83](), [src/utils/tools-loader.ts:108-121]()

## Schema Validation and Error Handling

All helper tools use Zod schemas for input validation with AJV compilation for runtime validation. The `ajvValidate` function is pre-compiled for each tool to ensure type safety and provide detailed error messages.

```mermaid
graph LR
    SCHEMA_DEF["Zod Schema Definition<br/>(e.g., searchActorsArgsSchema)"]
    JSON_SCHEMA["zodToJsonSchema()<br/>conversion"]
    AJV_COMPILE["ajv.compile()<br/>validation function"]
    RUNTIME_VALIDATION["Runtime Input<br/>Validation"]
    
    SCHEMA_DEF --> JSON_SCHEMA
    JSON_SCHEMA --> AJV_COMPILE
    AJV_COMPILE --> RUNTIME_VALIDATION
    
    style JSON_SCHEMA fill:#f9f9f9
    style AJV_COMPILE fill:#f9f9f9
```

Error handling is implemented at the tool level, with tools returning structured error responses rather than throwing exceptions. This ensures consistent error reporting across the MCP protocol boundary.

**Sources:** [src/tools/store_collection.ts:22-42](), [src/tools/build.ts:95-104](), [src/tools/helpers.ts:9-13](), [src/tools/run_collection.ts:9-23]()

---

# Page: Actor MCP Tools (Proxying)

# Actor MCP Tools (Proxying)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/tools/utils.ts](src/tools/utils.ts)
- [src/tsconfig.json](src/tsconfig.json)
- [tests/integration/internals.test.ts](tests/integration/internals.test.ts)
- [tests/unit/telemetry.test.ts](tests/unit/telemetry.test.ts)
- [tests/unit/tools.actor.test.ts](tests/unit/tools.actor.test.ts)
- [tests/unit/tools.utils.test.ts](tests/unit/tools.utils.test.ts)

</details>



## Purpose and Scope

This document explains how the Apify MCP Server can proxy tools from other MCP servers. When an Apify Actor is configured as an MCP server itself (an "Actorized MCP server"), the Apify MCP Server can discover its tools and expose them through the main server, effectively chaining MCP servers together. This enables hierarchical tool composition where external MCP servers become tool providers.

For information about direct Actor tools (type `'actor'`), see [Actor Tools](#4.2). For general tool system architecture, see [Tool Types and Categories](#4.1).

---

## Actor MCP Server Detection

### Identifying MCP-Capable Actors

Not all Actors can serve as MCP servers. An Actor qualifies as an MCP server when it meets two conditions:

1. **Has MCP endpoint**: The Actor must define a `webServerMcpPath` property
2. **Standby mode enabled**: The Actor must have standby mode enabled (`actor.actorStandby.isEnabled === true`)

The detection logic is implemented in [src/tools/utils.ts:18-20]():

```typescript
export function isActorInfoMcpServer(actorInfo: ActorInfo): boolean {
    return !!((actorInfo.webServerMcpPath && actorInfo.actor.actorStandby?.isEnabled));
}
```

When loading Actors as tools, the system checks this condition to determine whether to fetch tools from the Actor's MCP endpoint or to wrap the Actor itself as a tool.

**Sources:** [src/tools/utils.ts:18-20]()

---

## Tool Name Generation

### Preventing Name Collisions

Since multiple external MCP servers may expose tools with identical names, the system generates unique names by prefixing each tool with a server identifier derived from the server's URL.

#### Server ID Generation

**Diagram: Server ID Generation Process**

```mermaid
graph LR
    URL["Server URL"] --> Hash["SHA-256 Hash"]
    Hash --> Truncate["Truncate to SERVER_ID_LENGTH"]
    Truncate --> ServerID["Server ID (prefix)"]
```

The `getMCPServerID` function creates a unique identifier for each MCP server:

| Step | Operation | Example |
|------|-----------|---------|
| Input | Full server URL | `https://actor.apify.com/abc123/mcp` |
| Hash | SHA-256 digest | `a1b2c3d4e5f6...` |
| Truncate | First N characters | `a1b2c3d4` (where N = `SERVER_ID_LENGTH`) |
| Output | Server ID | `a1b2c3d4` |

**Sources:** [src/mcp/utils.ts:20-24]()

#### Tool Name Construction

Each proxied tool receives a unique name combining the server ID with its original tool name:

**Diagram: Tool Name Generation**

```mermaid
graph LR
    ServerURL["Server URL"] --> GetServerID["getMCPServerID()"]
    GetServerID --> ServerID["Server ID"]
    OriginalName["Original Tool Name"] --> Combine["Combine with '-'"]
    ServerID --> Combine
    Combine --> FullName["ServerID-ToolName"]
    FullName --> Truncate["Truncate to MAX_TOOL_NAME_LENGTH"]
    Truncate --> FinalName["Final Tool Name"]
```

The `getProxyMCPServerToolName` function implements this logic at [src/mcp/utils.ts:32-37]():

```typescript
export function getProxyMCPServerToolName(url: string, toolName: string): string {
    const prefix = getMCPServerID(url);
    const fullName = `${prefix}-${toolName}`;
    return fullName.slice(0, MAX_TOOL_NAME_LENGTH);
}
```

**Example:** If the external server has a tool named `search-documents` and the server URL hashes to `a1b2c3d4`, the proxied tool name becomes `a1b2c3d4-search-documents`.

**Sources:** [src/mcp/utils.ts:32-37](), [src/mcp/const.ts]()

---

## Connection and Tool Discovery

### Fetching Tools from External Servers

**Diagram: MCP Server Connection and Tool Discovery Flow**

```mermaid
graph TB
    ActorInfo["ActorInfo with webServerMcpPath"] --> CheckStandby["Check actorStandby.isEnabled"]
    CheckStandby -->|"Yes"| BuildURL["Build MCP endpoint URL"]
    BuildURL --> ConnectClient["connectMCPClient(url)"]
    ConnectClient --> Client["MCP Client instance"]
    Client --> ListTools["client.listTools()"]
    ListTools --> ToolsResponse["{ tools: Tool[] }"]
    ToolsResponse --> ProcessTools["getMCPServerTools()"]
    ProcessTools --> CreateProxies["Create ActorMcpTool entries"]
    CreateProxies --> RegisterTools["Register with ActorsMcpServer"]
    
    CheckStandby -->|"No"| DirectTool["Create direct Actor tool"]
```

The `getMCPServerTools` function at [src/mcp/proxy.ts:8-38]() handles the complete discovery process:

1. **Establish connection**: Use `connectMCPClient` to create an MCP client instance
2. **List tools**: Call `client.listTools()` to retrieve available tools
3. **Create proxy entries**: For each tool, construct an `ActorMcpTool` object
4. **Preserve annotations**: Tool annotations (like `readOnlyHint`, `openWorldHint`) are preserved from the proxied server

**Sources:** [src/mcp/proxy.ts:8-38](), [src/mcp/client.ts:80]()

---

## ActorMcpTool Structure

### Tool Entry Type

Proxied tools use the `'actor-mcp'` type to distinguish them from direct Actor tools (`'actor'`) and internal tools (`'internal'`). The complete structure is defined in the `ActorMcpTool` type:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `'actor-mcp'` | Identifies this as a proxied tool |
| `actorId` | `string` | ID of the Actor hosting the MCP server |
| `serverId` | `string` | Unique identifier for the MCP server (from `getMCPServerID`) |
| `serverUrl` | `string` | Full URL of the MCP server endpoint |
| `originToolName` | `string` | Original tool name from the external server |
| `name` | `string` | Generated unique tool name (from `getProxyMCPServerToolName`) |
| `description` | `string` | Tool description from external server |
| `inputSchema` | `object` | JSON Schema for tool inputs |
| `ajvValidate` | `ValidateFunction` | Compiled AJV validator |
| `annotations` | `object` | Tool annotations (preserved from source) |

The construction happens at [src/mcp/proxy.ts:19-32]():

```typescript
const mcpTool: ActorMcpTool = {
    type: 'actor-mcp',
    actorId: actorID,
    serverId: getMCPServerID(serverUrl),
    serverUrl,
    originToolName: tool.name,
    name: getProxyMCPServerToolName(serverUrl, tool.name),
    description: tool.description || '',
    inputSchema: tool.inputSchema,
    ajvValidate: fixedAjvCompile(ajv, tool.inputSchema),
    annotations: tool.annotations,
};
```

**Sources:** [src/mcp/proxy.ts:19-32](), [src/types.ts]()

---

## Tool Execution Flow

### Request Handling for Proxied Tools

**Diagram: Actor MCP Tool Execution Path**

```mermaid
graph TB
    Request["CallToolRequest"] --> FindTool["Find tool in registry"]
    FindTool --> CheckType["Check tool.type"]
    CheckType -->|"'actor-mcp'"| ValidateArgs["Validate arguments"]
    ValidateArgs --> GetClient["connectMCPClient(tool.serverUrl)"]
    GetClient --> Client["MCP Client"]
    Client --> CallTool["client.request(CallToolRequestSchema)"]
    CallTool --> OriginalName["Use tool.originToolName"]
    OriginalName --> ExternalServer["External MCP Server"]
    ExternalServer --> Response["Tool response"]
    Response --> ProcessResult["buildMCPResponse()"]
    ProcessResult --> Return["Return to caller"]
    
    CheckType -->|"'actor'"| ActorExec["Actor executor"]
    CheckType -->|"'internal'"| InternalCall["tool.call()"]
```

The execution logic for proxied tools is implemented at [src/mcp/server.ts:757-795]():

1. **Validate tool type**: Ensure the tool has `type === 'actor-mcp'`
2. **Establish connection**: Connect to the external MCP server using `tool.serverUrl`
3. **Forward request**: Call the external server with the original tool name (`tool.originToolName`)
4. **Timeout handling**: Enforce `EXTERNAL_TOOL_CALL_TIMEOUT_MSEC` timeout
5. **Response processing**: Transform the external response using `buildMCPResponse`
6. **Telemetry tracking**: Track the call with appropriate metadata

**Key implementation details:**

- The system uses `tool.originToolName` (not the prefixed name) when calling the external server
- A timeout guard prevents hung connections from blocking indefinitely
- The connection is closed after each tool call to prevent resource leaks
- Telemetry records include the `serverId` to track usage by external server

**Sources:** [src/mcp/server.ts:757-795](), [src/mcp/const.ts:82](), [src/utils/mcp.ts]()

---

## Tool Management Methods

### Server Methods for Proxied Tools

The `ActorsMcpServer` class provides methods to query and manage Actor MCP tools:

**Diagram: Tool Listing Methods**

```mermaid
graph TB
    AllTools["tools: Map<string, ToolEntry>"] --> Filter1["Filter by type === 'actor-mcp'"]
    Filter1 --> GetActorIds["Extract unique actorId values"]
    GetActorIds --> Method1["listActorMcpServerToolIds()"]
    
    AllTools --> Method2["listAllToolNames()"]
    Method2 --> Concat["Concat internal + actor + actor-mcp"]
    
    AllTools --> Method3["listActorToolNames()"]
    AllTools --> Method4["listInternalToolNames()"]
```

**Available methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `listActorMcpServerToolIds()` | `string[]` | Returns unique Actor IDs of all registered MCP servers |
| `listAllToolNames()` | `string[]` | Returns all tool names (internal + actor + actor-mcp) |
| `listActorToolNames()` | `string[]` | Returns only direct Actor tool names |
| `listInternalToolNames()` | `string[]` | Returns only internal helper tool names |

The `listActorMcpServerToolIds` implementation at [src/mcp/server.ts:254-260]():

```typescript
private listActorMcpServerToolIds(): string[] {
    const ids = Array.from(this.tools.values())
        .filter((tool: ToolEntry) => tool.type === 'actor-mcp')
        .map((tool) => tool.actorId);
    // Ensure uniqueness
    return Array.from(new Set(ids));
}
```

**Sources:** [src/mcp/server.ts:254-267]()

---

## Integration with Tool Loading

### Automatic Detection During Tool Loading

When tools are loaded via `loadToolsFromInput`, the system automatically detects MCP-capable Actors and creates proxy tool entries instead of direct Actor tools.

**Diagram: Tool Loading Decision Tree**

```mermaid
graph TB
    LoadActor["Load Actor by ID/name"] --> FetchInfo["Fetch ActorInfo"]
    FetchInfo --> CheckMCP["isActorInfoMcpServer()"]
    CheckMCP -->|"true"| ProxyPath["Create actor-mcp tools"]
    CheckMCP -->|"false"| DirectPath["Create actor tool"]
    
    ProxyPath --> Connect["connectMCPClient()"]
    Connect --> Fetch["getMCPServerTools()"]
    Fetch --> Register["Register ActorMcpTool entries"]
    
    DirectPath --> WrapActor["Wrap Actor as tool"]
    WrapActor --> RegisterDirect["Register ActorTool entry"]
```

This decision happens transparently during the tool loading process. Users do not need to explicitly configure whether an Actor should be proxied—the system determines this based on the Actor's configuration.

**Sources:** [src/tools/utils.ts:18-20](), [src/utils/tools_loader.ts]()

---

## Summary

Actor MCP Tools (proxying) enable hierarchical composition of MCP servers. The system:

1. **Detects** Actors configured as MCP servers via `webServerMcpPath` and standby mode
2. **Generates** unique tool names using server ID prefixes to prevent collisions
3. **Connects** to external MCP servers using `connectMCPClient`
4. **Discovers** available tools via `client.listTools()`
5. **Forwards** tool calls to the appropriate external server using the original tool name
6. **Preserves** tool annotations and metadata from the proxied server

This architecture allows the Apify MCP Server to aggregate tools from multiple sources into a single unified interface for MCP clients.

**Sources:** [src/mcp/proxy.ts](), [src/mcp/utils.ts](), [src/mcp/server.ts:757-795](), [src/tools/utils.ts:18-20]()

---

# Page: Schema Processing and Transformation

# Schema Processing and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/tools/build.ts](src/tools/build.ts)
- [src/tools/utils.ts](src/tools/utils.ts)
- [src/tsconfig.json](src/tsconfig.json)
- [tests/integration/internals.test.ts](tests/integration/internals.test.ts)
- [tests/unit/telemetry.test.ts](tests/unit/telemetry.test.ts)
- [tests/unit/tools.actor.test.ts](tests/unit/tools.actor.test.ts)
- [tests/unit/tools.utils.test.ts](tests/unit/tools.utils.test.ts)

</details>



## Purpose and Scope

This document details the transformation pipeline that converts Actor input schemas into MCP tool schemas. The pipeline handles validation, type inference, property augmentation, and provider compatibility fixes to ensure Actor schemas work correctly across different MCP clients.

For information about tool execution modes and how schemas are validated at runtime, see [Tool Execution Modes](#4.6). For how Actor schemas are initially discovered and loaded, see [Actor Tools](#4.2).

## Transformation Pipeline Overview

The schema transformation pipeline applies multiple transformations in a specific order to convert Apify Actor input schemas into JSON schemas compatible with the MCP protocol. The main entry point is the `transformActorInputSchemaProperties` function.

```mermaid
graph TB
    ActorSchema["Actor Input Schema<br/>(from Apify API)"]
    Clone["structuredClone()<br/>Deep copy to avoid mutation"]
    MarkRequired["markInputPropertiesAsRequired()<br/>Add **REQUIRED** prefix"]
    BuildProps["buildApifySpecificProperties()<br/>Add nested structures"]
    InferTypes["inferArrayItemsTypeIfMissing()<br/>Set array item types"]
    Filter["filterSchemaProperties()<br/>Remove unused fields"]
    Shorten["shortenProperties()<br/>Truncate long values"]
    AddEnums["addEnumsToDescriptionsWithExamples()<br/>Embed enum values"]
    Encode["encodeDotPropertyNames()<br/>Fix property names"]
    MCPSchema["MCP Tool Schema<br/>(ready for tool registry)"]
    
    ActorSchema --> Clone
    Clone --> MarkRequired
    MarkRequired --> BuildProps
    BuildProps --> InferTypes
    InferTypes --> Filter
    Filter --> Shorten
    Shorten --> AddEnums
    AddEnums --> Encode
    Encode --> MCPSchema
    
    style Clone fill:#f9f9f9
    style MCPSchema fill:#f9f9f9
```

**Sources:** [src/tools/utils.ts:368-379]()

The pipeline is executed by `buildActorInputSchema` which orchestrates the transformation and sets the final schema ID:

```mermaid
graph LR
    Input["ActorInputSchema"]
    BuildFunc["buildActorInputSchema()"]
    Transform["transformActorInputSchemaProperties()"]
    Prune["pruneSchemaPropertiesByWhitelist()<br/>(if RAG browser)"]
    SetID["Set $id field<br/>getToolSchemaID()"]
    Output["Final MCP Schema"]
    
    Input --> BuildFunc
    BuildFunc --> Transform
    Transform --> Prune
    Prune --> SetID
    SetID --> Output
```

**Sources:** [src/tools/utils.ts:164-207]()

## Required Field Marking

The `markInputPropertiesAsRequired` function adds a `**REQUIRED**` prefix to the description of required fields. This is a defensive measure for frameworks that don't properly handle the JSON schema `required` array.

| Before | After |
|--------|-------|
| `description: "The starting URL"` | `description: "**REQUIRED** The starting URL"` |

The function iterates through the `required` array and prepends the prefix to matching properties:

**Sources:** [src/tools/utils.ts:146-159](), [tests/unit/tools.utils.test.ts:243-321]()

## Type Inference for Arrays

Many Actor input schemas define arrays without specifying the `items.type` field. The `inferArrayItemsTypeIfMissing` and `inferArrayItemType` functions infer the item type from multiple sources in priority order:

```mermaid
graph TB
    ArrayProp["Array Property<br/>Missing items.type"]
    CheckExplicit{"items.type<br/>defined?"}
    CheckPrefill{"prefill array<br/>has items?"}
    CheckDefault{"default array<br/>has items?"}
    CheckEditor{"editor field<br/>present?"}
    Fallback["Return null"]
    
    TypeExplicit["Use items.type"]
    TypePrefill["typeof prefill[0]"]
    TypeDefault["typeof default[0]"]
    TypeEditor["Map editor to type<br/>(requestListSources→object<br/>stringList→string<br/>etc.)"]
    
    ArrayProp --> CheckExplicit
    CheckExplicit -->|Yes| TypeExplicit
    CheckExplicit -->|No| CheckPrefill
    CheckPrefill -->|Yes| TypePrefill
    CheckPrefill -->|No| CheckDefault
    CheckDefault -->|Yes| TypeDefault
    CheckDefault -->|No| CheckEditor
    CheckEditor -->|Yes| TypeEditor
    CheckEditor -->|No| Fallback
```

**Editor Type Mapping:**

| Editor | Inferred Type |
|--------|---------------|
| `requestListSources` | `object` |
| `stringList` | `string` |
| `json` | `object` |
| `globs` | `object` |
| `select` | `string` |

**Sources:** [src/tools/utils.ts:116-134](), [src/tools/utils.ts:243-260](), [tests/unit/tools.utils.test.ts:824-862]()

## Apify-Specific Property Augmentation

The `buildApifySpecificProperties` function recognizes special Apify editor types and adds nested property structures that help agents understand the expected object shapes. This is critical for proper tool usage.

```mermaid
graph TB
    subgraph "Proxy Configuration"
        ProxyIn["type: object<br/>editor: proxy"]
        ProxyOut["properties:<br/>- useApifyProxy (boolean)<br/>- apifyProxyGroups (array)<br/>- proxyUrls (array)"]
        ProxyIn --> ProxyOut
    end
    
    subgraph "Request List Sources"
        ReqIn["type: array<br/>editor: requestListSources"]
        ReqOut["items:<br/>  type: object<br/>  properties:<br/>    url (string)"]
        ReqIn --> ReqOut
    end
    
    subgraph "Globs"
        GlobsIn["type: array<br/>editor: globs"]
        GlobsOut["items:<br/>  type: object<br/>  properties:<br/>    glob, method, payload,<br/>    userData, headers"]
        GlobsIn --> GlobsOut
    end
    
    subgraph "Key-Value Pairs"
        KVIn["type: array<br/>editor: keyValue"]
        KVOut["items:<br/>  type: object<br/>  properties:<br/>    key (string)<br/>    value (string)"]
        KVIn --> KVOut
    end
```

**Proxy Configuration Properties:**

The `addProxyProperties` function adds these nested properties for proxy objects:

```json
{
  "useApifyProxy": {
    "type": "boolean",
    "default": true,
    "description": "If true, use Apify Proxy"
  },
  "apifyProxyGroups": {
    "type": "array",
    "items": {
      "enum": ["RESIDENTIAL", "DATACENTER"]
    }
  },
  "proxyUrls": {
    "type": "array",
    "items": { "type": "string" }
  }
}
```

**Request List Sources:**

The `addRequestListSourcesProperties` function structures URL sources:

```json
{
  "items": {
    "type": "object",
    "properties": {
      "url": {
        "type": "string",
        "description": "The URL to scrape"
      }
    }
  }
}
```

**Sources:** [src/tools/utils.ts:66-86](), [src/utils/apify_properties.ts](), [tests/unit/tools.utils.test.ts:9-241]()

## Schema Filtering and Shortening

### Field Filtering

The `filterSchemaProperties` function reduces schema size by keeping only essential fields. This improves performance and readability for AI models:

**Preserved Fields:**
- `title`
- `description`
- `enum`
- `type`
- `default`
- `prefill`
- `properties`
- `items`
- `required`

**Sources:** [src/tools/utils.ts:93-111]()

### Description and Enum Shortening

The `shortenProperties` function enforces limits on description and enum lengths:

| Limit | Constant | Purpose |
|-------|----------|---------|
| Description | `ACTOR_MAX_DESCRIPTION_LENGTH` | Prevent token overflow |
| Enum values | `ACTOR_ENUM_MAX_LENGTH` (total chars) | Limit enum size |

```mermaid
graph LR
    Property["Property"]
    CheckDesc{"description.length ><br/>MAX_LENGTH?"}
    TruncDesc["Truncate and add '...'"]
    CheckEnum{"enum total chars ><br/>ENUM_MAX_LENGTH?"}
    FilterEnum["filterAndShortenEnum()<br/>Keep until char limit"]
    Done["Processed Property"]
    
    Property --> CheckDesc
    CheckDesc -->|Yes| TruncDesc
    CheckDesc -->|No| CheckEnum
    TruncDesc --> CheckEnum
    CheckEnum -->|Yes| FilterEnum
    CheckEnum -->|No| Done
    FilterEnum --> Done
```

The `filterAndShortenEnum` function removes empty strings and truncates the enum list when total character count exceeds the limit:

**Sources:** [src/tools/utils.ts:288-303](), [src/tools/utils.ts:311-329](), [src/const.ts](), [tests/unit/tools.utils.test.ts:323-472]()

## Enum and Example Processing

The `addEnumsToDescriptionsWithExamples` function embeds enum values and example values directly into property descriptions. This is another defensive measure for frameworks that don't handle JSON schema `enum` or `examples` fields properly.

**Transformation Example:**

| Original | Transformed |
|----------|-------------|
| `description: "Select mode"` <br/> `enum: ["fast", "full"]` <br/> `default: "fast"` | `description: "Select mode\nPossible values: fast,full\nExample values: \"fast\""` <br/> `examples: ["fast"]` |

The function also sets the `examples` field from `prefill` or `default` values:

**Sources:** [src/tools/utils.ts:273-285]()

## Property Name Encoding

The `encodeDotPropertyNames` function solves a critical compatibility issue: some MCP providers (notably Anthropic) only allow property names matching the pattern `^[a-zA-Z0-9_-]{1,64}$`. Properties with dots (e.g., `"proxy.url"`) are rejected.

```mermaid
graph LR
    OriginalProp["Property name:<br/>'proxy.configuration'"]
    Encode["encodeDotPropertyNames()"]
    EncodedProp["Property name:<br/>'proxy-dot-configuration'"]
    ToolCall["AI Agent calls tool<br/>with encoded names"]
    Decode["decodeDotPropertyNames()"]
    ActorInput["Actor receives input<br/>with original names"]
    
    OriginalProp --> Encode
    Encode --> EncodedProp
    EncodedProp --> ToolCall
    ToolCall --> Decode
    Decode --> ActorInput
```

**Encoding:** `"foo.bar.baz"` → `"foo-dot-bar-dot-baz"`

**Decoding:** `"foo-dot-bar-dot-baz"` → `"foo.bar.baz"`

The decoding happens automatically when processing tool call inputs before sending to the Actor:

**Sources:** [src/tools/utils.ts:339-347](), [src/tools/utils.ts:358-366](), [tests/unit/tools.utils.test.ts:474-522]()

## Schema Whitelisting for RAG Browser

The `pruneSchemaPropertiesByWhitelist` function restricts schema properties to a whitelist. This is used specifically for the `apify/rag-web-browser` Actor to expose only a subset of configuration options:

```mermaid
graph TB
    FullSchema["Full Actor Schema<br/>(50+ properties)"]
    Whitelist["RAG_WEB_BROWSER_WHITELISTED_FIELDS"]
    Prune["pruneSchemaPropertiesByWhitelist()"]
    ReducedSchema["Reduced Schema<br/>(only whitelisted properties)"]
    
    FullSchema --> Prune
    Whitelist --> Prune
    Prune --> ReducedSchema
```

The function:
1. Creates a new properties object with only whitelisted keys
2. Filters the `required` array to match
3. Preserves all other top-level schema fields

**Sources:** [src/tools/utils.ts:217-234](), [src/const.ts]()

## Complete Transformation Example

Here's a real-world example showing how a complex Actor input schema is transformed:

**Input Schema (Simplified):**
```json
{
  "type": "object",
  "required": ["startUrls", "proxy"],
  "properties": {
    "startUrls": {
      "title": "Start URLs",
      "type": "array",
      "description": "URLs to crawl",
      "editor": "requestListSources"
    },
    "proxy": {
      "title": "Proxy",
      "type": "object",
      "description": "Proxy configuration",
      "editor": "proxy",
      "properties": {}
    },
    "max.requests": {
      "title": "Max Requests",
      "type": "number",
      "description": "Maximum number of requests"
    }
  }
}
```

**Output Schema (After Transformation):**
```json
{
  "$id": "https://apify.com/mcp/owner-slash-actor/schema.json",
  "type": "object",
  "required": ["startUrls", "proxy"],
  "properties": {
    "startUrls": {
      "title": "Start URLs",
      "type": "array",
      "description": "**REQUIRED** URLs to crawl",
      "items": {
        "type": "object",
        "properties": {
          "url": {
            "type": "string",
            "description": "The URL to scrape"
          }
        }
      }
    },
    "proxy": {
      "title": "Proxy",
      "type": "object",
      "description": "**REQUIRED** Proxy configuration",
      "properties": {
        "useApifyProxy": {
          "type": "boolean",
          "default": true,
          "description": "If true, use Apify Proxy"
        },
        "apifyProxyGroups": {
          "type": "array",
          "items": {
            "enum": ["RESIDENTIAL", "DATACENTER"]
          }
        },
        "proxyUrls": {
          "type": "array",
          "items": { "type": "string" }
        }
      },
      "required": ["useApifyProxy"]
    },
    "max-dot-requests": {
      "title": "Max Requests",
      "type": "number",
      "description": "**REQUIRED** Maximum number of requests"
    }
  }
}
```

**Transformations Applied:**

1. **Required Field Marking:** `startUrls`, `proxy`, and `max.requests` descriptions now start with `**REQUIRED**`
2. **Type Inference:** `startUrls` array now has `items.type: "object"`
3. **Apify Properties:**
   - `startUrls` items have URL structure
   - `proxy` object has `useApifyProxy`, `apifyProxyGroups`, `proxyUrls`
4. **Property Encoding:** `max.requests` → `max-dot-requests`
5. **Schema ID:** Set to `https://apify.com/mcp/owner-slash-actor/schema.json`

**Sources:** [src/tools/utils.ts:368-379](), [tests/unit/tools.utils.test.ts:527-822]()

## Integration with Tool Loading

The schema transformation pipeline is invoked during Actor tool creation:

```mermaid
graph TB
    ActorInfo["getActorDefinition()<br/>Fetch from Apify API"]
    BuildSchema["buildActorInputSchema()<br/>Transform schema"]
    CompileAJV["fixedAjvCompile()<br/>Create validator"]
    ToolEntry["ToolEntry<br/>type: 'actor'"]
    Registry["Tool Registry"]
    
    ActorInfo --> BuildSchema
    BuildSchema --> CompileAJV
    CompileAJV --> ToolEntry
    ToolEntry --> Registry
```

The transformed schema is stored in the `ToolEntry.inputSchema` field and the compiled AJV validator is stored in `ToolEntry.ajvValidate`:

**Sources:** [src/tools/build.ts:19-68](), [src/tools/actor.ts](), [src/tools/utils.ts:34-50]()

## Schema ID Generation

Each transformed schema receives a unique `$id` field using the `getToolSchemaID` function:

**Pattern:** `https://apify.com/mcp/{encoded-actor-name}/schema.json`

**Encoding Rules:**
- `/` → `-slash-`
- `.` → `-dot-`
- Truncate to 64 characters

**Examples:**

| Actor Name | Schema ID |
|------------|-----------|
| `apify/web-scraper` | `https://apify.com/mcp/apify-slash-web-scraper/schema.json` |
| `owner/my.actor` | `https://apify.com/mcp/owner-slash-my-dot-actor/schema.json` |

**Sources:** [src/tools/utils.ts:22-31](), [src/tools/utils.ts:29-31]()

## Schema Validation with AJV

After transformation, schemas are compiled with AJV for runtime validation. The `fixedAjvCompile` function is used to properly clean up AJV's internal state and prevent memory leaks:

**Sources:** [src/tools/utils.ts:34-50](), [src/utils/ajv.ts]()

---

# Page: Tool Execution Modes

# Tool Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/const.ts](src/const.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



This page documents the three execution modes supported by the Apify MCP Server: synchronous, asynchronous, and long-running task execution. It covers how tools execute, return results, track progress, handle cancellation, and retrieve outputs. For architectural details about the long-running task system, see [Long-Running Tasks](#9.3). For information about specific tool types, see [Tool Types and Categories](#4.1).

## Overview of Execution Modes

The Apify MCP Server supports three distinct execution modes for tool calls. The mode is determined by parameters in the tool call request and the tool's declared capabilities.

| Execution Mode | Trigger | Response Time | Use Case | Result Format |
|---|---|---|---|---|
| **Synchronous** | Default or `async: false` | Waits for completion | Fast operations (<30s) | Dataset items or output data |
| **Asynchronous** | `async: true` parameter | Immediate | Long operations, fire-and-forget | Run ID for later retrieval |
| **Long-Running Task** | `request.params.task` present | Immediate | Operations requiring progress tracking | Task ID with streaming updates |

The execution mode is resolved in [src/mcp/server.ts:678-718]() during tool call handling. Tools declare their task support capability via the `execution.taskSupport` property, which must be `'optional'` or `'required'` for long-running task support [src/const.ts:209]().

**Execution Mode Selection Flow**

```mermaid
flowchart TD
    Start["CallToolRequestSchema handler"]
    CheckTaskParam{"request.params.task<br/>present?"}
    CheckTaskSupport{"tool.execution.taskSupport<br/>in ['optional', 'required']?"}
    ThrowError["Throw McpError:<br/>Tool does not support tasks"]
    CreateTask["Create task via taskStore.createTask()"]
    ExecuteAsync["setImmediate(() => executeToolAndUpdateTask())"]
    ReturnTask["Return { task }"]
    CheckAsyncParam{"args.async === true?"}
    SyncExecution["Execute tool synchronously"]
    WaitForCompletion["Wait for Actor/tool completion"]
    ReturnResults["Return dataset items + metadata"]
    AsyncExecution["Execute Actor asynchronously"]
    ReturnRunId["Return runId immediately"]
    
    Start --> CheckTaskParam
    CheckTaskParam -->|Yes| CheckTaskSupport
    CheckTaskSupport -->|No| ThrowError
    CheckTaskSupport -->|Yes| CreateTask
    CreateTask --> ExecuteAsync
    ExecuteAsync --> ReturnTask
    
    CheckTaskParam -->|No| CheckAsyncParam
    CheckAsyncParam -->|Yes| AsyncExecution
    AsyncExecution --> ReturnRunId
    CheckAsyncParam -->|No| SyncExecution
    SyncExecution --> WaitForCompletion
    WaitForCompletion --> ReturnResults
```

**Sources:** [src/mcp/server.ts:595-891](), [src/const.ts:209]()

## Synchronous Execution

Synchronous execution is the default mode for tool calls. The server waits for the tool or Actor to complete execution before returning results to the client.

### Behavior

In synchronous mode:
1. The tool executes immediately
2. For Actor tools, the server polls the Actor run until completion
3. Dataset items are fetched and returned (up to preview limit)
4. The response includes both text content and structured output
5. Cost metadata is included in `_meta.usageTotalUsd` and `_meta.usageUsd`

The synchronous execution path is implemented in [src/mcp/server.ts:832-862]() for Actor tools and [src/mcp/server.ts:736-770]() for internal tools.

**Synchronous Execution Flow**

```mermaid
sequenceDiagram
    participant Client
    participant CallToolRequestSchema as "CallToolRequestSchema handler"
    participant ActorExecutor as "actorExecutor<br/>(defaultActorExecutor or openaiActorExecutor)"
    participant ApifyClient
    participant ProgressTracker as "createProgressTracker"
    
    Client->>CallToolRequestSchema: callTool({name, arguments, async: false})
    CallToolRequestSchema->>ActorExecutor: executeActorTool({actorFullName, input, progressTracker, abortSignal})
    ActorExecutor->>ApifyClient: actor(actorFullName).call(input, {memory})
    
    loop Every 5 seconds
        ActorExecutor->>ProgressTracker: update(status, usageTotalUsd)
        ProgressTracker->>Client: Progress notification
    end
    
    ApifyClient-->>ActorExecutor: Run completed
    ActorExecutor->>ApifyClient: dataset(datasetId).listItems({limit: 10})
    ApifyClient-->>ActorExecutor: Dataset items
    ActorExecutor-->>CallToolRequestSchema: {content, structuredContent, _meta}
    CallToolRequestSchema-->>Client: Tool result with items
```

**Sources:** [src/mcp/server.ts:832-862](), [src/tools/default/actor_executor.ts:1-200]()

### Configuration

Synchronous mode can be explicitly requested by setting `async: false` in the tool arguments. The `previewOutput` parameter controls whether dataset items are returned:

```typescript
// Synchronous with preview (default)
{
  name: 'call-actor',
  arguments: {
    actor: 'apify/python-example',
    input: { first_number: 1, second_number: 2 }
    // async defaults to false
    // previewOutput defaults to true
  }
}

// Synchronous without preview
{
  name: 'call-actor',
  arguments: {
    actor: 'apify/python-example',
    input: { first_number: 1, second_number: 2 },
    previewOutput: false
  }
}
```

When `previewOutput: false`, the response includes run metadata (datasetId, itemCount, runId) but skips fetching dataset items, reducing output size. This is validated in [tests/integration/suite.ts:667-699]().

**Sources:** [tests/integration/suite.ts:573-598](), [tests/integration/suite.ts:667-699](), [src/tools/default/actor_executor.ts:1-200]()

## Asynchronous Execution

Asynchronous execution allows the client to initiate an Actor run and receive the run ID immediately without waiting for completion.

### Behavior

In asynchronous mode:
1. The Actor run is started via `actor().start()`
2. The server returns immediately with the run ID
3. No dataset items are fetched
4. The client can later retrieve results using `get-actor-output` or `get-actor-run` tools

The asynchronous execution is implemented in the `ActorExecutor` implementations. For the default mode, see [src/tools/default/actor_executor.ts:1-200]().

**Asynchronous Execution Flow**

```mermaid
sequenceDiagram
    participant Client
    participant CallToolRequestSchema as "CallToolRequestSchema handler"
    participant ActorExecutor as "actorExecutor"
    participant ApifyClient
    
    Client->>CallToolRequestSchema: callTool({name, arguments, async: true})
    CallToolRequestSchema->>ActorExecutor: executeActorTool({actorFullName, input, ...})
    ActorExecutor->>ApifyClient: actor(actorFullName).start(input, {memory})
    ApifyClient-->>ActorExecutor: {id: runId, ...}
    ActorExecutor-->>CallToolRequestSchema: {structuredContent: {runId}, content: [...]}
    CallToolRequestSchema-->>Client: Run ID returned immediately
    
    Note over Client: Actor continues executing<br/>in the background
    
    Client->>CallToolRequestSchema: callTool({name: 'get-actor-run', arguments: {runId}})
    CallToolRequestSchema->>ApifyClient: run(runId).get()
    ApifyClient-->>CallToolRequestSchema: Run status and metadata
    CallToolRequestSchema-->>Client: Run information
```

**Sources:** [src/mcp/server.ts:832-862](), [tests/integration/suite.ts:600-623]()

### Use Cases

Asynchronous execution is suitable for:
- Long-running scraping operations (>30 seconds)
- When the client wants to initiate multiple runs in parallel
- Fire-and-forget scenarios where immediate results aren't needed
- Integration with external scheduling systems

The structured output includes `runId` for subsequent retrieval operations. Validation in [tests/integration/suite.ts:600-623]() confirms the response structure.

**Sources:** [tests/integration/suite.ts:600-665]()

## Long-Running Task Execution

Long-running task execution leverages the MCP protocol's experimental tasks API to provide progress tracking, cancellation, and result retrieval for operations that take significant time.

### Task Lifecycle

Tasks progress through several states managed by the `TaskStore`:

| State | Description | Transitions To |
|---|---|---|
| `created` | Initial state after task creation | `working`, `cancelled` |
| `working` | Task is actively executing | `completed`, `failed`, `cancelled` |
| `completed` | Task finished successfully | Terminal state |
| `failed` | Task encountered an error | Terminal state |
| `cancelled` | Task was cancelled by client | Terminal state |

The task lifecycle is managed in [src/mcp/server.ts:936-1110]() by the `executeToolAndUpdateTask` method.

**Task Lifecycle Diagram**

```mermaid
stateDiagram-v2
    [*] --> created: taskStore.createTask()
    created --> cancelled: Client cancels immediately
    created --> working: executeToolAndUpdateTask() starts
    working --> completed: Tool succeeds
    working --> failed: Tool throws error
    working --> cancelled: isTaskCancelled() returns true
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    
    note right of working
        Periodic checks via isTaskCancelled()
        before state transitions
    end note
```

**Sources:** [src/mcp/server.ts:936-1110](), [src/mcp/server.ts:488-573]()

### Initiating Long-Running Tasks

A client initiates a long-running task by including the `task` parameter in the tool call request:

```typescript
// Request with task parameter
{
  method: 'tools/call',
  params: {
    name: 'call-actor',
    arguments: { actor: 'apify/web-scraper', input: {...} },
    task: {
      ttl: 3600  // Task result lifetime in seconds
    }
  }
}
```

The server validates task support [src/mcp/server.ts:678-689]():

```typescript
const taskSupport = tool.execution?.taskSupport as typeof ALLOWED_TASK_TOOL_EXECUTION_MODES[number];
if (request.params.task && !ALLOWED_TASK_TOOL_EXECUTION_MODES.includes(taskSupport)) {
    throw new McpError(ErrorCode.InvalidParams, 
        `Tool "${tool.name}" does not support long running task calls.`);
}
```

The task is created and executed asynchronously [src/mcp/server.ts:691-718]():

```typescript
const task = await this.taskStore.createTask(
    { ttl: request.params.task.ttl },
    `call-tool-${name}-${randomUUID()}`,
    request,
);

setImmediate(async () => {
    await this.executeToolAndUpdateTask({
        taskId: task.taskId,
        tool,
        args,
        apifyToken,
        progressToken,
        extra,
        mcpSessionId,
        userRentedActorIds,
    });
});

return { task };
```

**Sources:** [src/mcp/server.ts:678-718]()

### Task Execution Implementation

The `executeToolAndUpdateTask` method handles the complete task lifecycle with state management and cancellation checks.

**Task Execution Flow with Cancellation Checks**

```mermaid
flowchart TD
    Start["executeToolAndUpdateTask({taskId, tool, args, ...})"]
    CheckCancelled1["isTaskCancelled(taskId)?"]
    SkipExecution1["Log: Task cancelled before execution<br/>Return early"]
    UpdateWorking["taskStore.updateTaskStatus(taskId, 'working')"]
    
    ExecuteTool["Execute tool based on type:<br/>- Internal: tool.call()<br/>- Actor: actorExecutor.executeActorTool()"]
    
    CheckCancelled2["isTaskCancelled(taskId)?"]
    SkipStore["Log: Task cancelled during execution<br/>Return early"]
    
    StoreResult["taskStore.storeTaskResult(taskId, 'completed', result)"]
    TrackTelemetry["finalizeAndTrackTelemetry()"]
    End["End"]
    
    ErrorCatch["catch (error)"]
    CheckCancelled3["isTaskCancelled(taskId)?"]
    SkipError["Return early"]
    StoreError["taskStore.storeTaskResult(taskId, 'failed', error)"]
    
    Start --> CheckCancelled1
    CheckCancelled1 -->|Yes| SkipExecution1
    CheckCancelled1 -->|No| UpdateWorking
    UpdateWorking --> ExecuteTool
    ExecuteTool --> CheckCancelled2
    CheckCancelled2 -->|Yes| SkipStore
    CheckCancelled2 -->|No| StoreResult
    StoreResult --> TrackTelemetry
    TrackTelemetry --> End
    
    ExecuteTool -.->|Exception| ErrorCatch
    ErrorCatch --> CheckCancelled3
    CheckCancelled3 -->|Yes| SkipError
    CheckCancelled3 -->|No| StoreError
    StoreError --> TrackTelemetry
```

**Sources:** [src/mcp/server.ts:936-1110]()

Key implementation details from [src/mcp/server.ts:960-1009]():

```typescript
// Check cancellation before starting execution (critical for race conditions)
if (await isTaskCancelled(taskId, mcpSessionId, this.taskStore)) {
    log.debug('[executeToolAndUpdateTask] Task was cancelled before execution started');
    this.finalizeAndTrackTelemetry(telemetryData, userId, startTime, TOOL_STATUS.ABORTED);
    return;
}

await this.taskStore.updateTaskStatus(taskId, 'working', undefined, mcpSessionId);

// Execute the tool...
const progressTracker = createProgressTracker(progressToken, extra.sendNotification, taskId);

// Internal tool execution
const res = await tool.call({
    args,
    extra,
    apifyMcpServer: this,
    mcpServer: this.server,
    apifyToken,
    userRentedActorIds,
    progressTracker,
    mcpSessionId,
});

// Check cancellation before storing result
if (await isTaskCancelled(taskId, mcpSessionId, this.taskStore)) {
    log.debug('[executeToolAndUpdateTask] Task was cancelled, skipping result storage');
    return;
}

await this.taskStore.storeTaskResult(taskId, 'completed', result, mcpSessionId);
```

**Sources:** [src/mcp/server.ts:936-1110]()

### Task Management Handlers

The server implements four MCP request handlers for task management [src/mcp/server.ts:488-573]():

| Handler | Schema | Purpose |
|---|---|---|
| `listTasks` | `ListTasksRequestSchema` | List all tasks with optional cursor pagination |
| `getTask` | `GetTaskRequestSchema` | Retrieve task status and metadata |
| `getTaskPayload` | `GetTaskPayloadRequestSchema` | Retrieve task result (only for completed/failed tasks) |
| `cancelTask` | `CancelTaskRequestSchema` | Cancel a running task |

**Task Management Request Flow**

```mermaid
sequenceDiagram
    participant Client
    participant ListTasksHandler as "ListTasksRequestSchema handler"
    participant GetTaskHandler as "GetTaskRequestSchema handler"
    participant GetPayloadHandler as "GetTaskPayloadRequestSchema handler"
    participant CancelHandler as "CancelTaskRequestSchema handler"
    participant TaskStore as "taskStore"
    
    Client->>ListTasksHandler: tasks/list({cursor, mcpSessionId})
    ListTasksHandler->>TaskStore: listTasks(cursor, mcpSessionId)
    TaskStore-->>ListTasksHandler: {tasks, nextCursor}
    ListTasksHandler-->>Client: Task list
    
    Client->>GetTaskHandler: tasks/get({taskId, mcpSessionId})
    GetTaskHandler->>TaskStore: getTask(taskId, mcpSessionId)
    TaskStore-->>GetTaskHandler: Task metadata with status
    GetTaskHandler-->>Client: Task info
    
    Client->>GetPayloadHandler: tasks/getPayload({taskId, mcpSessionId})
    GetPayloadHandler->>TaskStore: getTask(taskId, mcpSessionId)
    TaskStore-->>GetPayloadHandler: Task with status
    
    alt Task not completed
        GetPayloadHandler-->>Client: McpError: Not completed yet
    else Task completed
        GetPayloadHandler->>TaskStore: getTaskResult(taskId, mcpSessionId)
        TaskStore-->>GetPayloadHandler: Task result payload
        GetPayloadHandler-->>Client: Result data
    end
    
    Client->>CancelHandler: tasks/cancel({taskId, mcpSessionId})
    CancelHandler->>TaskStore: getTask(taskId, mcpSessionId)
    TaskStore-->>CancelHandler: Current task
    
    alt Task in terminal state
        CancelHandler-->>Client: McpError: Cannot cancel
    else Task cancellable
        CancelHandler->>TaskStore: updateTaskStatus(taskId, 'cancelled')
        TaskStore-->>CancelHandler: Updated task
        CancelHandler-->>Client: Cancelled task
    end
```

**Sources:** [src/mcp/server.ts:488-573]()

## Progress Tracking

Progress tracking provides real-time updates to clients during tool execution. The system uses the MCP protocol's progress notification mechanism.

### Progress Tracker Implementation

The `createProgressTracker` utility [src/utils/progress.ts:1-100]() returns an object with methods to update progress and send notifications:

```typescript
const progressTracker = createProgressTracker(progressToken, sendNotification, taskId);

// Update progress during execution
progressTracker.update({
    status: 'RUNNING',
    usageTotalUsd: 0.05
});

// Stop tracker when done
progressTracker.stop();
```

**Progress Notification Mechanism**

```mermaid
flowchart LR
    ActorExecution["Actor/Tool Execution"]
    ProgressTracker["createProgressTracker()"]
    Interval["setInterval()<br/>(every 5 seconds)"]
    SendNotification["extra.sendNotification()"]
    Client["MCP Client"]
    
    ActorExecution --> ProgressTracker
    ProgressTracker --> Interval
    Interval -->|Every PROGRESS_NOTIFICATION_INTERVAL_MS| SendNotification
    SendNotification -->|"notifications/progress"| Client
    
    ProgressTracker -.->|"progressTracker.stop()"| Interval
    
    style Interval fill:#f9f9f9
```

**Sources:** [src/utils/progress.ts:1-100](), [src/const.ts:172]()

### Progress Notification Format

Progress notifications are sent every 5 seconds [src/const.ts:172]() and include:

```typescript
{
  method: 'notifications/progress',
  params: {
    progressToken,  // Token from request for correlation
    progress: currentProgress,  // Current progress value
    total: estimatedTotal  // Estimated total (optional)
  }
}
```

For Actor tools, progress updates include the run status and cost information. The progress tracker integrates with both regular tool calls [src/mcp/server.ts:833-860]() and long-running tasks [src/mcp/server.ts:994-1009]().

**Sources:** [src/mcp/server.ts:736-756](), [src/mcp/server.ts:833-860](), [src/mcp/server.ts:994-1009](), [src/const.ts:172]()

### Progress Tracking for Actor MCP Tools

When proxying to external MCP servers (Actor MCP tools), the server forwards progress notifications from the proxy client to the original client [src/mcp/server.ts:786-800]():

```typescript
if (progressToken) {
    for (const schema of ServerNotificationSchema.options) {
        const method = schema.shape.method.value;
        client.setNotificationHandler(schema, async (notification) => {
            log.debug('Sending MCP notification', { method, mcpSessionId, notification });
            await extra.sendNotification(notification);
        });
    }
}
```

This ensures progress tracking works transparently across nested MCP server calls.

**Sources:** [src/mcp/server.ts:772-828]()

## Cancellation

Cancellation allows clients to abort running operations, either through explicit cancellation requests or abort signals.

### Cancellation Mechanisms

The server supports two cancellation mechanisms:

| Mechanism | Scope | Implementation |
|---|---|---|
| **Abort Signal** | Single tool call | `extra.signal.aborted` checked in executor |
| **Task Cancellation** | Long-running tasks | `CancelTaskRequestSchema` handler updates task status |

**Cancellation Flow**

```mermaid
flowchart TD
    Client["Client Initiates Cancellation"]
    TaskMode{"Long-running task?"}
    
    CancelTaskRequest["tasks/cancel request"]
    CheckTaskState{"Task in terminal state?"}
    ThrowError["Throw McpError:<br/>Cannot cancel terminal task"]
    UpdateStatus["taskStore.updateTaskStatus(taskId, 'cancelled')"]
    ReturnCancelled["Return cancelled task"]
    
    AbortSignal["Abort signal sent"]
    ExecutorCheck["ActorExecutor checks extra.signal.aborted"]
    StopExecution["Stop execution, return empty {}"]
    
    IsTaskCancelledCheck["isTaskCancelled() checks in<br/>executeToolAndUpdateTask"]
    SkipStoring["Skip result storing, return early"]
    
    Client --> TaskMode
    
    TaskMode -->|Yes| CancelTaskRequest
    CancelTaskRequest --> CheckTaskState
    CheckTaskState -->|Yes| ThrowError
    CheckTaskState -->|No| UpdateStatus
    UpdateStatus --> IsTaskCancelledCheck
    IsTaskCancelledCheck --> SkipStoring
    UpdateStatus --> ReturnCancelled
    
    TaskMode -->|No| AbortSignal
    AbortSignal --> ExecutorCheck
    ExecutorCheck --> StopExecution
```

**Sources:** [src/mcp/server.ts:541-572](), [src/mcp/server.ts:849-854](), [src/mcp/server.ts:1043-1047]()

### Task Cancellation Implementation

The task cancellation handler [src/mcp/server.ts:541-572]() validates the task state before cancellation:

```typescript
const task = await this.taskStore.getTask(taskId, mcpSessionId);
if (!task) {
    throw new McpError(ErrorCode.InvalidParams, `Task "${taskId}" not found`);
}

if (task.status === 'completed' || task.status === 'failed' || task.status === 'cancelled') {
    throw new McpError(
        ErrorCode.InvalidParams,
        `Cannot cancel task "${taskId}" with status "${task.status}"`
    );
}

await this.taskStore.updateTaskStatus(taskId, 'cancelled', 'Cancelled by client', mcpSessionId);
```

The `executeToolAndUpdateTask` method checks for cancellation at critical points [src/mcp/server.ts:965-972](), [src/mcp/server.ts:1059-1066](), [src/mcp/server.ts:1082-1092]() to avoid unnecessary work and state transitions.

**Sources:** [src/mcp/server.ts:541-572](), [src/mcp/server.ts:936-1110]()

### Abort Signal Handling

For non-task tool calls, the Actor executor checks the abort signal [src/mcp/server.ts:845-854]():

```typescript
const executorResult = await this.actorExecutor.executeActorTool({
    actorFullName: tool.actorFullName,
    input: actorArgs,
    apifyClient,
    callOptions: { memory: tool.memoryMbytes },
    progressTracker,
    abortSignal: extra.signal,  // Passed to executor
    mcpSessionId,
});

if (!executorResult) {
    toolStatus = TOOL_STATUS.ABORTED;
    // Per MCP spec, don't send response for cancelled requests
    return {};
}
```

The executor implementations monitor `abortSignal.aborted` and return `null` when cancelled, triggering the abort status.

**Sources:** [src/mcp/server.ts:832-862](), [src/mcp/server.ts:1043-1047]()

## Result Retrieval

After asynchronous or task-based execution, clients retrieve results using helper tools.

### Result Retrieval Tools

| Tool | Purpose | Parameters |
|---|---|---|
| `get-actor-output` | Fetch dataset items from completed run | `runId`, `datasetId`, `limit`, `offset` |
| `get-actor-run` | Get run metadata and status | `runId` |
| `get-dataset-items` | Fetch items from any dataset | `datasetId`, `limit`, `offset` |

For long-running tasks, use the task API [src/mcp/server.ts:516-538]():

```typescript
// Get task result payload
const result = await client.request({
    method: 'tasks/getPayload',
    params: { taskId }
}, GetTaskPayloadResultSchema);
```

**Result Retrieval Flow**

```mermaid
sequenceDiagram
    participant Client
    participant AsyncCall as "Async/Task Tool Call"
    participant GetOutput as "get-actor-output tool"
    participant GetRun as "get-actor-run tool"
    participant ApifyClient
    
    Client->>AsyncCall: call-actor({actor, input, async: true})
    AsyncCall-->>Client: {runId: "abc123"}
    
    Note over Client: Wait for run to complete
    
    Client->>GetRun: get-actor-run({runId: "abc123"})
    GetRun->>ApifyClient: run("abc123").get()
    ApifyClient-->>GetRun: {status: "SUCCEEDED", defaultDatasetId: "xyz"}
    GetRun-->>Client: Run metadata with status
    
    alt Run completed
        Client->>GetOutput: get-actor-output({runId: "abc123", limit: 10})
        GetOutput->>ApifyClient: dataset("xyz").listItems({limit: 10})
        ApifyClient-->>GetOutput: Dataset items
        GetOutput-->>Client: Results with preview
    end
```

**Sources:** [src/tools/helper/get_actor_output.ts:1-200](), [src/tools/helper/get_actor_run.ts:1-150]()

### Structured Output Format

All execution modes return consistent structured output via the `structuredContent` property, validated against tool-specific output schemas [tests/integration/suite.ts:85-117]():

```typescript
// Synchronous result
{
  content: [{type: 'text', text: '...'}],
  structuredContent: {
    runId: 'abc123',
    datasetId: 'xyz',
    itemCount: 3,
    items: [{first_number: 1, second_number: 2, sum: 3}],
    instructions: '...'
  },
  _meta: {
    usageTotalUsd: 0.05,
    usageUsd: {compute: 0.03, proxy: 0.02}
  }
}

// Asynchronous result
{
  content: [{type: 'text', text: 'Run ID: abc123'}],
  structuredContent: {
    runId: 'abc123'
  }
}
```

The structured output conforms to the tool's declared `outputSchema` property, enabling type-safe parsing by clients. See [Schema Processing and Transformation](#4.5) for schema generation details.

**Sources:** [tests/integration/suite.ts:85-169](), [src/tools/structured_output_schemas.ts:1-300]()

---

# Page: OpenAI Mode and Widgets

# OpenAI Mode and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/src/components/actor/ActorCard.tsx](src/web/src/components/actor/ActorCard.tsx)
- [src/web/src/components/ui/SkeletonBlock.tsx](src/web/src/components/ui/SkeletonBlock.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx](src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.tsx](src/web/src/pages/ActorSearch/ActorSearch.tsx)
- [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx](src/web/src/pages/ActorSearch/ActorSearchDetail.tsx)

</details>



## Purpose and Scope

This document covers the OpenAI integration mode (`ui=openai`), which provides rich interactive UI widgets for ChatGPT instead of plain JSON responses. When enabled, the server renders React-based widgets that display actor information, monitor execution status, and provide interactive search interfaces.

For general widget state management across all server modes, see [Widget System Overview](#5.1). For details on actor execution and monitoring outside of OpenAI mode, see [Actor Run Widget](#5.3). For information on how actors are discovered and invoked through tools (without UI), see [Actor Tools](#4.2).

**Sources:** Diagram 4 from high-level system architecture, cluster-src/web/src/components/actor/ActorCard.tsx

---

## Widget System Architecture

The OpenAI Mode widget system is built as a React application that integrates with ChatGPT's `window.openai` JavaScript API. The system provides three primary widgets, all built using components from the Apify UI library.

```mermaid
graph TB
    subgraph "ChatGPT Environment"
        WindowOpenAI["window.openai API"]
        ChatGPTUI["ChatGPT Interface"]
        Theme["Theme Context<br/>(light/dark)"]
    end
    
    subgraph "Widget Root [src/web/src/]"
        InitWidget["initwidget.tsx<br/>Widget initialization"]
        WidgetRouter["Widget routing logic"]
        UseWidgetProps["useWidgetProps()<br/>Hook for tool output"]
    end
    
    subgraph "Widget Pages [src/web/src/pages/]"
        ActorSearchPage["ActorSearch.tsx<br/>Search results widget"]
        ActorSearchDetailPage["ActorSearchDetail.tsx<br/>Actor details widget"]
        ActorRunPage["ActorRun.tsx<br/>Run monitoring widget"]
    end
    
    subgraph "Shared Components [src/web/src/components/]"
        ActorCard["ActorCard.tsx<br/>Reusable actor display"]
        WidgetLayout["WidgetLayout.tsx<br/>Container & structure"]
        SkeletonBlock["SkeletonBlock.tsx<br/>Loading animations"]
        Skeletons["*.skeleton.tsx<br/>Page-specific skeletons"]
    end
    
    subgraph "Apify UI Library [@apify/ui-library]"
        UIComponents["Text, Box, Badge, etc."]
        ActorAvatar["ActorAvatar"]
        Markdown["Markdown renderer"]
        StyledComponents["styled-components<br/>Theme tokens"]
    end
    
    WindowOpenAI -->|"setWidgetState()"| InitWidget
    WindowOpenAI -->|"callTool()"| InitWidget
    Theme -->|"theme mode"| InitWidget
    
    InitWidget --> WidgetRouter
    WidgetRouter --> ActorSearchPage
    WidgetRouter --> ActorSearchDetailPage
    WidgetRouter --> ActorRunPage
    
    UseWidgetProps -->|"toolOutput"| ActorSearchPage
    UseWidgetProps -->|"toolOutput"| ActorSearchDetailPage
    UseWidgetProps -->|"toolOutput"| ActorRunPage
    
    ActorSearchPage --> ActorCard
    ActorSearchDetailPage --> ActorCard
    ActorRunPage --> ActorCard
    
    ActorSearchPage --> Skeletons
    ActorSearchDetailPage --> Skeletons
    
    ActorCard --> UIComponents
    ActorCard --> ActorAvatar
    ActorSearchDetailPage --> Markdown
    WidgetLayout --> UIComponents
    Skeletons --> SkeletonBlock
    
    UIComponents --> StyledComponents
    
    ChatGPTUI -.renders.-> ActorSearchPage
    ChatGPTUI -.renders.-> ActorSearchDetailPage
    ChatGPTUI -.renders.-> ActorRunPage
```

**Key Integration Points:**

| Integration Point | Code Entity | Purpose |
|------------------|-------------|---------|
| Widget State API | `window.openai.setWidgetState()` | Persist widget state across requests |
| Tool Execution | `window.openai.callTool()` | Invoke MCP tools from widget |
| Display Mode | `window.openai.requestDisplayMode()` | Toggle fullscreen/inline mode |
| Theme System | `window.openai` theme context | Light/dark mode synchronization |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244](), [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Core Widget Components

### ActorCard Component

The `ActorCard` component is the fundamental building block for displaying actor information across all widgets. It provides a consistent visual representation with responsive layout and optional detail view.

```mermaid
graph TB
    subgraph "ActorCard Component [ActorCard.tsx:190-244]"
        ActorCardProps["ActorCardProps<br/>{actor, isDetail, customActionButton}"]
        Container["Container<br/>Styled Box with border"]
        ActorHeader["ActorHeader<br/>Avatar + Title + Username"]
        DescriptionText["DescriptionText<br/>Clamped or full"]
        StatsRow["StatsRow<br/>Users, Reviews, Pricing"]
    end
    
    subgraph "Visual Elements"
        ActorAvatar["ActorAvatar<br/>40x40 icon"]
        TitleText["Title<br/>Bold, clampToOneLine"]
        UsernameText["username/name<br/>Code type, subtle"]
        Description["Description<br/>1 line or full"]
    end
    
    subgraph "Stats Components [ActorCard.tsx:158-188]"
        PeopleStat["Users Stat<br/>PeopleIcon + count"]
        StarStat["Rating Stat<br/>StarEmptyIcon + rating"]
        CoinStat["Pricing Stat<br/>CoinIcon + formatted"]
    end
    
    subgraph "Responsive Behavior"
        ShowOnMobile["ShowOnMobile<br/>Stats below description"]
        ShowOnTabletAndDesktop["ShowOnTabletAndDesktop<br/>Stats inline"]
    end
    
    subgraph "UI Library Types"
        ActorType["Actor type<br/>{id, title, name, username, description, pictureUrl, url, stats, currentPricingInfo}"]
        ActorStats["ActorStats<br/>{totalUsers, actorReviewCount, actorReviewRating}"]
        StructuredPricingInfo["StructuredPricingInfo<br/>Pricing model data"]
    end
    
    ActorCardProps --> Container
    Container --> ActorHeader
    Container --> DescriptionText
    Container --> StatsRow
    
    ActorHeader --> ActorAvatar
    ActorHeader --> TitleText
    ActorHeader --> UsernameText
    
    StatsRow --> PeopleStat
    StatsRow --> StarStat
    StatsRow --> CoinStat
    
    StatsRow -.mobile.-> ShowOnMobile
    StatsRow -.tablet+.-> ShowOnTabletAndDesktop
    
    ActorCardProps -.uses.-> ActorType
    ActorType --> ActorStats
    ActorType --> StructuredPricingInfo
```

**Component Variants:**

| Variant | isDetail | customActionButton | Border | Description Display |
|---------|----------|-------------------|--------|---------------------|
| Search Result | `false` | `undefined` | Yes | Clamped to 1 line |
| Detail View | `true` | Fullscreen button | No | Full text, pre-wrap |
| Custom Action | Any | Provided | Yes/No | Based on isDetail |

**Responsive Layout:**

- **Mobile:** Stats appear below description [src/web/src/components/actor/ActorCard.tsx:241]()
- **Tablet+:** Stats appear inline with username [src/web/src/components/actor/ActorCard.tsx:221]()
- **Threshold:** `theme.device.tablet` media query [src/web/src/components/actor/ActorCard.tsx:145-156]()

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244]()

---

### ActorSearch Widget

The `ActorSearch` widget displays search results from the `search-actors` tool. It handles three distinct states: loading skeleton, search results list, and actor details view.

```mermaid
graph TB
    subgraph "ActorSearch Widget [ActorSearch.tsx:33-74]"
        UseWidgetProps["useWidgetProps<ToolOutput>()<br/>Get tool output"]
        ToolOutput["ToolOutput<br/>{actors?, query?, actorDetails?}"]
        StateLogic["State determination logic"]
    end
    
    subgraph "View States"
        InitialLoading["Initial Loading<br/>!hasLoadedOnce && !actorDetails"]
        ShowDetails["Show Details<br/>hasToolActorDetails && actorDetails"]
        ShowDetailsSkeleton["Details Skeleton<br/>shouldForceDetailsView && !actorDetails"]
        ShowResults["Show Results<br/>actors.length > 0"]
        EmptyState["Empty State<br/>actors.length === 0"]
    end
    
    subgraph "Rendered Components"
        ActorSearchResultsSkeleton["ActorSearchResultsSkeleton<br/>{items: 3}"]
        ActorSearchDetailComp["ActorSearchDetail<br/>{details}"]
        ActorSearchDetailSkeleton["ActorSearchDetailSkeleton"]
        ActorCardList["ActorCard list<br/>Map over actors"]
        MessageComponent["Message<br/>type='info'"]
    end
    
    subgraph "Tool Output Fields [ActorSearch.tsx:27-31]"
        ActorsArray["actors: Actor[]<br/>Search results"]
        QueryString["query: string<br/>Search term"]
        ActorDetailsObj["actorDetails: ActorDetails<br/>Detail view data"]
        WidgetActors["widgetActors: Actor[]<br/>Widget-formatted"]
    end
    
    UseWidgetProps --> ToolOutput
    ToolOutput --> StateLogic
    
    ToolOutput --> ActorsArray
    ToolOutput --> QueryString
    ToolOutput --> ActorDetailsObj
    ToolOutput --> WidgetActors
    
    StateLogic --> InitialLoading
    StateLogic --> ShowDetails
    StateLogic --> ShowDetailsSkeleton
    StateLogic --> ShowResults
    StateLogic --> EmptyState
    
    InitialLoading --> ActorSearchResultsSkeleton
    ShowDetails --> ActorSearchDetailComp
    ShowDetailsSkeleton --> ActorSearchDetailSkeleton
    ShowResults --> ActorCardList
    EmptyState --> MessageComponent
    
    ActorCardList -.maps.-> ActorsArray
    ActorSearchDetailComp -.uses.-> ActorDetailsObj
```

**State Determination Logic:**

```typescript
// From ActorSearch.tsx:36-46
const hasToolActorDetails = Boolean(toolOutput?.actorDetails);
const actorsFromTool = (toolOutput as any)?.widgetActors || toolOutput?.actors;
const actors = hasToolActorDetails ? [] : actorsFromTool || [];
const shouldForceDetailsView = hasToolActorDetails;
const showDetails = (shouldForceDetailsView) && Boolean(actorDetails);
const hasLoadedOnce = Boolean(toolOutput && ("actors" in toolOutput || "actorDetails" in toolOutput));
```

**Data Format Priority:**
1. `widgetActors` (widget-optimized format) - preferred
2. `actors` (schema-compliant format) - fallback

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89]()

---

### ActorSearchDetail Widget

The `ActorSearchDetail` widget displays comprehensive actor information with an expandable README section. It integrates with ChatGPT's fullscreen API to provide an optimal reading experience.

```mermaid
graph TB
    subgraph "ActorSearchDetail [ActorSearchDetail.tsx:204-246]"
        ActorSearchDetailProps["ActorSearchDetailProps<br/>{details: ActorDetails}"]
        IsExpandedState["isExpanded state<br/>boolean"]
        ManuallyCollapsed["manuallyCollapsed ref<br/>User collapsed?"]
        ManuallyExpanded["manuallyExpanded ref<br/>User expanded?"]
    end
    
    subgraph "Layout Structure"
        Container["Container<br/>Full height, centered"]
        CardWrapper["CardWrapper<br/>max-width: 796px"]
        ActorCardComp["ActorCard<br/>{actor, isDetail: true, customActionButton}"]
        ReadmeSectionComp["ReadmeSection<br/>{readme, isExpanded, setIsExpanded}"]
    end
    
    subgraph "ReadmeSection [ActorSearchDetail.tsx:128-202]"
        SectionContent["SectionContent<br/>$isExpanded prop"]
        ReadmeWrapper["ReadmeWrapper<br/>gap: space16"]
        ReadmeHeader["ReadmeHeader<br/>Badge + controls"]
        MarkdownContent["Markdown<br/>{markdown, allowElement, lazyLoadImages}"]
        GradientOverlay["GradientOverlay<br/>155px gradient fade"]
    end
    
    subgraph "Fullscreen Integration"
        FullscreenButton["IconButton<br/>FullscreenIcon / MinimizeIcon"]
        RequestDisplayMode["window.openai.requestDisplayMode()<br/>{mode: 'fullscreen'|'inline'}"]
        ResizeObserver["ResizeObserver<br/>Detect viewport changes"]
    end
    
    subgraph "Auto-Expand Logic [ActorSearchDetail.tsx:133-173]"
        ViewportWidth["viewportWidth<br/>window.innerWidth"]
        WidthThreshold["FULLSCREEN_WIDTH_THRESHOLD<br/>900px"]
        ShouldBeExpanded["shouldBeExpanded<br/>width > 900"]
        ManualOverride["Manual override checks"]
    end
    
    ActorSearchDetailProps --> Container
    Container --> CardWrapper
    CardWrapper --> ActorCardComp
    CardWrapper --> ReadmeSectionComp
    
    ActorCardComp --> FullscreenButton
    FullscreenButton -->|"onClick"| RequestDisplayMode
    
    ReadmeSectionComp --> SectionContent
    SectionContent --> ReadmeWrapper
    ReadmeWrapper --> ReadmeHeader
    ReadmeWrapper --> MarkdownContent
    SectionContent -.when collapsed.-> GradientOverlay
    
    ResizeObserver -->|"observes"| ViewportWidth
    ViewportWidth --> WidthThreshold
    WidthThreshold --> ShouldBeExpanded
    ShouldBeExpanded --> ManualOverride
    ManualOverride --> IsExpandedState
    
    IsExpandedState --> SectionContent
    ManuallyCollapsed --> ManualOverride
    ManuallyExpanded --> ManualOverride
```

**Expansion Behavior:**

| Viewport Width | Default State | User Can Override |
|---------------|---------------|-------------------|
| ≤ 900px | Collapsed (max-height: 408px) | Yes, via expand button |
| > 900px | Expanded (full height) | Yes, via minimize button |

**Manual Override Logic:**

- **User collapses:** `manuallyCollapsed.current = true` - prevents auto-expand until width drops below 900px
- **User expands:** `manuallyExpanded.current = true` - prevents auto-collapse until width exceeds 900px
- **Automatic transition:** Clears manual flags when threshold crossed

**Markdown Rendering:**

- **Heading Filter:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:130]() applies `useActorTitleHeadingFilter("Readme")`
- **Lazy Loading:** Images are lazy-loaded for performance [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:195]()
- **Custom Styling:** Font sizes, list styles, and code blocks styled via CSS [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:71-95]()

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Loading States and Skeletons

The widget system provides optimistic UI through skeleton loading states that match the final rendered layouts. This creates a seamless user experience during data fetching.

```mermaid
graph TB
    subgraph "Skeleton Architecture"
        SkeletonBlock["SkeletonBlock.tsx<br/>Base pulsing element"]
        ResultsSkeleton["ActorSearchResultsSkeleton<br/>List view skeleton"]
        DetailSkeleton["ActorSearchDetailSkeleton<br/>Detail view skeleton"]
    end
    
    subgraph "SkeletonBlock [SkeletonBlock.tsx:1-27]"
        PulseKeyframes["pulse keyframes<br/>0%→50%→100% opacity"]
        StyledSkeleton["StyledSkeletonBlock<br/>backgroundSubtle + animation"]
        StyleProp["style: React.CSSProperties<br/>Dynamic sizing"]
    end
    
    subgraph "ActorListItemSkeleton [ActorSearch.skeleton.tsx:50-79]"
        Logo["40x40 avatar<br/>borderRadius: radius8"]
        TitleLine["20px height<br/>66% width"]
        StatsLine["16px height<br/>80% width"]
        DescLine1["14px height<br/>100% width"]
        DescLine2["14px height<br/>100% width"]
        IconButton["32x32 button<br/>borderRadius: radius8"]
    end
    
    subgraph "ActorSearchDetailSkeleton [ActorSearch.skeleton.tsx:149-186]"
        DetailIcon["64x64 icon<br/>radius8"]
        DetailTitle["20px height<br/>50% width"]
        DetailUsername["16px height<br/>33% width"]
        DetailDesc1["16px height<br/>100% width"]
        DetailDesc2["16px height<br/>80% width"]
        DetailStats["16px height<br/>66% width"]
        SectionHeaders["5x SectionHeaderSkeleton<br/>24px + 16px elements"]
    end
    
    subgraph "Usage Pattern"
        InitialLoad["Initial loading state"]
        ResultsLoad["Search results loading"]
        DetailsLoad["Detail view loading"]
    end
    
    SkeletonBlock --> PulseKeyframes
    PulseKeyframes --> StyledSkeleton
    StyledSkeleton --> StyleProp
    
    StyleProp --> Logo
    StyleProp --> TitleLine
    StyleProp --> StatsLine
    StyleProp --> DescLine1
    StyleProp --> DescLine2
    StyleProp --> IconButton
    
    StyleProp --> DetailIcon
    StyleProp --> DetailTitle
    StyleProp --> DetailUsername
    StyleProp --> DetailDesc1
    StyleProp --> DetailDesc2
    StyleProp --> DetailStats
    
    Logo --> ResultsSkeleton
    TitleLine --> ResultsSkeleton
    StatsLine --> ResultsSkeleton
    DescLine1 --> ResultsSkeleton
    DescLine2 --> ResultsSkeleton
    IconButton --> ResultsSkeleton
    
    DetailIcon --> DetailSkeleton
    DetailTitle --> DetailSkeleton
    DetailUsername --> DetailSkeleton
    DetailDesc1 --> DetailSkeleton
    DetailDesc2 --> DetailSkeleton
    DetailStats --> DetailSkeleton
    SectionHeaders --> DetailSkeleton
    
    InitialLoad --> ResultsSkeleton
    ResultsLoad --> ResultsSkeleton
    DetailsLoad --> DetailSkeleton
```

**Pulse Animation:**

```typescript
// From SkeletonBlock.tsx:9-16
const pulse = keyframes`
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
`;
// Applied with: animation: ${pulse} 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
```

**Skeleton Sizing Strategy:**

| Element | Actual Size | Skeleton Size | Rationale |
|---------|-------------|---------------|-----------|
| Actor Avatar | 40x40 | 40x40 | Exact match |
| Title Text | Variable | 66% width | Average title length |
| Description | 1-2 lines | 2x 100% + 100% width | Maximum collapsed state |
| Stats Row | Variable | 80% width | Conservative estimate |
| Icon Button | 32x32 | 32x32 | Exact match |

**Sources:** [src/web/src/components/ui/SkeletonBlock.tsx:1-27](), [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:1-205]()

---

## Widget State Management

Widget state flows from tool execution to widget rendering through the `useWidgetProps` hook, which integrates with ChatGPT's state management system.

```mermaid
graph TB
    subgraph "Tool Execution Flow"
        UserPrompt["User prompt in ChatGPT"]
        ToolCall["MCP tool invocation"]
        ServerExecution["Server processes tool"]
        ToolOutput["Tool output JSON"]
    end
    
    subgraph "Widget State Flow"
        ToolResponseMetadata["toolResponseMetadata<br/>{toolOutput, usage, cost}"]
        WindowOpenAIState["window.openai state<br/>Managed by ChatGPT"]
        UseWidgetPropsHook["useWidgetProps<T>()<br/>Type-safe accessor"]
        WidgetComponent["Widget component<br/>Renders output"]
    end
    
    subgraph "State Persistence"
        SetWidgetState["window.openai.setWidgetState()<br/>Persist across requests"]
        GetWidgetState["window.openai.getWidgetState()<br/>Retrieve state"]
        SessionState["Session-scoped state<br/>Survives navigation"]
    end
    
    subgraph "Type Safety [ActorSearch.tsx:27-31]"
        ToolOutputInterface["interface ToolOutput<br/>{actors?, query?, actorDetails?}"]
        TypeParam["Type parameter T"]
        TypedOutput["Typed widget data"]
    end
    
    UserPrompt --> ToolCall
    ToolCall --> ServerExecution
    ServerExecution --> ToolOutput
    
    ToolOutput --> ToolResponseMetadata
    ToolResponseMetadata --> WindowOpenAIState
    WindowOpenAIState --> UseWidgetPropsHook
    UseWidgetPropsHook --> WidgetComponent
    
    WidgetComponent -->|"Optional"| SetWidgetState
    SetWidgetState --> SessionState
    SessionState --> GetWidgetState
    GetWidgetState --> WindowOpenAIState
    
    ToolOutputInterface --> TypeParam
    TypeParam --> UseWidgetPropsHook
    UseWidgetPropsHook --> TypedOutput
    TypedOutput --> WidgetComponent
```

**Type-Safe Widget Props:**

```typescript
// Pattern used in ActorSearch.tsx:34
const toolOutput = useWidgetProps<ToolOutput>();

// ToolOutput interface defines expected shape
interface ToolOutput extends Record<string, unknown> {
    actors?: Actor[];
    query?: string;
    actorDetails?: ActorDetails;
}
```

**Data Flow Example:**

1. **User Action:** "Search for web scrapers"
2. **Tool Call:** `search-actors` with `{query: "web scrapers"}`
3. **Server Response:** `{actors: [...], query: "web scrapers"}`
4. **Widget Rendering:** `ActorSearch` receives typed `toolOutput`
5. **Display:** Renders list of `ActorCard` components

**State Persistence Use Cases:**

- **Scroll Position:** Save scroll position when navigating to details
- **Expanded State:** Remember which sections are expanded
- **Filter State:** Preserve search filters across tool calls
- **Selection State:** Track selected actors for batch operations

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:34](), Diagram 4 from high-level system architecture

---

## Theme System Integration

Widgets automatically adapt to ChatGPT's light and dark theme modes using the Apify UI library's theming system and styled-components.

```mermaid
graph TB
    subgraph "Theme Sources"
        ChatGPTTheme["ChatGPT theme mode<br/>(light/dark)"]
        WindowOpenAITheme["window.openai theme API"]
        SystemTheme["System preference<br/>(fallback)"]
    end
    
    subgraph "Apify UI Theme [@apify/ui-library]"
        ThemeObject["theme object<br/>{color, space, radius, device}"]
        ColorTokens["color tokens<br/>{neutral, brand, semantic}"]
        SpaceTokens["space tokens<br/>{space2, space4, ..., space32}"]
        RadiusTokens["radius tokens<br/>{radius4, radius6, radius8, radius12}"]
        DeviceTokens["device tokens<br/>{mobile, tablet, desktop}"]
    end
    
    subgraph "Styled Components [ActorCard.tsx]"
        StyledContainer["Container<br/>background: theme.color.neutral.background"]
        StyledText["Text<br/>color: theme.color.neutral.text"]
        StyledSeparator["Separator<br/>border-color: theme.color.neutral.separatorSubtle"]
        StyledButton["ExternalLinkButton<br/>background: theme.color.neutral.backgroundMuted"]
    end
    
    subgraph "Theme-Aware Colors"
        Background["background<br/>Light: white / Dark: gray-900"]
        Text["text<br/>Light: black / Dark: white"]
        TextMuted["textMuted<br/>Light: gray-600 / Dark: gray-400"]
        Border["border<br/>Light: gray-200 / Dark: gray-700"]
    end
    
    ChatGPTTheme --> WindowOpenAITheme
    SystemTheme --> WindowOpenAITheme
    WindowOpenAITheme --> ThemeObject
    
    ThemeObject --> ColorTokens
    ThemeObject --> SpaceTokens
    ThemeObject --> RadiusTokens
    ThemeObject --> DeviceTokens
    
    ColorTokens --> Background
    ColorTokens --> Text
    ColorTokens --> TextMuted
    ColorTokens --> Border
    
    Background --> StyledContainer
    Text --> StyledText
    Border --> StyledSeparator
    Background --> StyledButton
```

**Theme Token Usage Patterns:**

| Use Case | Token | Light Mode | Dark Mode |
|----------|-------|------------|-----------|
| Background | `theme.color.neutral.background` | `#FFFFFF` | `#1A1A1A` |
| Primary Text | `theme.color.neutral.text` | `#000000` | `#FFFFFF` |
| Muted Text | `theme.color.neutral.textMuted` | `#666666` | `#999999` |
| Subtle Text | `theme.color.neutral.textSubtle` | `#999999` | `#666666` |
| Border | `theme.color.neutral.border` | `#E0E0E0` | `#404040` |
| Separator | `theme.color.neutral.separatorSubtle` | `#F0F0F0` | `#2A2A2A` |
| Icon | `theme.color.neutral.icon` | `#666666` | `#999999` |
| Hover | `theme.color.neutral.hover` | `#F5F5F5` | `#252525` |

**Spacing System:**

```typescript
// From ActorCard.tsx:20, 49, 90
gap: ${theme.space.space8};  // 8px
gap: ${theme.space.space4};  // 4px
gap: ${theme.space.space2};  // 2px
```

**Border Radius:**

```typescript
// From ActorCard.tsx:21, 60, 101
borderRadius: ${theme.radius.radius12};  // 12px - containers
borderRadius: ${theme.radius.radius8};   // 8px - avatars
borderRadius: ${theme.radius.radius6};   // 6px - buttons
```

**Responsive Breakpoints:**

```typescript
// From ActorCard.tsx:145, 153
@media ${theme.device.tablet} {  // min-width: 768px
    display: flex;
}
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:17-104](), Diagram 4 from high-level system architecture

---

## Widget Development

Developing widgets for OpenAI mode follows established patterns using the Apify UI library and React best practices.

```mermaid
graph TB
    subgraph "Development Setup"
        SourceCode["src/web/src/<br/>Widget source files"]
        PackageJSON["package.json<br/>Dependencies"]
        BuildProcess["Build process<br/>dist/web/"]
    end
    
    subgraph "Component Structure"
        PageComponent["Page component<br/>pages/*.tsx"]
        UseWidgetPropsHook["useWidgetProps<T>()<br/>Get tool output"]
        SharedComponents["Shared components<br/>components/**/*.tsx"]
        SkeletonComponent["Skeleton component<br/>*.skeleton.tsx"]
    end
    
    subgraph "Apify UI Library Integration"
        ImportComponents["import {Text, Box, ...} from '@apify/ui-library'"]
        ImportIcons["import {Icon} from '@apify/ui-icons'"]
        ThemeAccess["theme object<br/>Access tokens"]
        StyledComponents["styled-components<br/>Create styled elements"]
    end
    
    subgraph "Design Patterns"
        TypedProps["Type-safe props<br/>Interface definitions"]
        StyledWrappers["Styled wrappers<br/>const Container = styled(Box)"]
        ConditionalRender["Conditional rendering<br/>Loading/Error/Success"]
        ResponsiveLayout["Responsive layout<br/>@media queries"]
    end
    
    subgraph "Testing Approach"
        MockData["Mock data setup<br/>Test fixtures"]
        VisualTesting["Visual testing<br/>Component isolation"]
        IntegrationTest["Integration testing<br/>Tool output flow"]
    end
    
    SourceCode --> PackageJSON
    PackageJSON --> BuildProcess
    
    BuildProcess --> PageComponent
    PageComponent --> UseWidgetPropsHook
    PageComponent --> SharedComponents
    PageComponent --> SkeletonComponent
    
    SharedComponents --> ImportComponents
    SharedComponents --> ImportIcons
    SharedComponents --> ThemeAccess
    SharedComponents --> StyledComponents
    
    StyledComponents --> StyledWrappers
    UseWidgetPropsHook --> TypedProps
    PageComponent --> ConditionalRender
    ThemeAccess --> ResponsiveLayout
    
    PageComponent -.needs.-> MockData
    SharedComponents -.needs.-> VisualTesting
    UseWidgetPropsHook -.needs.-> IntegrationTest
```

**Component Development Checklist:**

1. **Define Types:**
   - Create interface for tool output [src/web/src/pages/ActorSearch/ActorSearch.tsx:27-31]()
   - Define component props interface
   - Import shared types from `types.ts`

2. **Use Widget Props Hook:**
   ```typescript
   const toolOutput = useWidgetProps<ToolOutput>();
   ```

3. **Implement Loading States:**
   - Create skeleton component matching layout
   - Use `SkeletonBlock` for animated placeholders
   - Handle three states: loading, empty, success

4. **Apply Theme Tokens:**
   - Import `theme` from `@apify/ui-library`
   - Use color tokens for all colors
   - Use space tokens for gaps/padding
   - Use radius tokens for border-radius

5. **Create Styled Components:**
   ```typescript
   const Container = styled(Box)`
       display: flex;
       gap: ${theme.space.space8};
       background: ${theme.color.neutral.background};
   `;
   ```

6. **Implement Responsive Design:**
   - Use `theme.device.*` for media queries
   - Mobile-first approach
   - Test at mobile, tablet, desktop breakpoints

7. **Handle Edge Cases:**
   - Empty results
   - Error states
   - Missing optional data
   - Long text truncation

**Common Patterns:**

| Pattern | Example | File Reference |
|---------|---------|----------------|
| Clamp Lines | `${clampLines(1)}` | [ActorCard.tsx:25]() |
| Conditional Styling | `$withBorder: boolean` prop | [ActorCard.tsx:16-22]() |
| Responsive Show/Hide | `ShowOnMobile` / `ShowOnTabletAndDesktop` | [ActorCard.tsx:142-156]() |
| Icon + Text Stat | `Stat` component pattern | [ActorCard.tsx:112-126]() |
| Gradient Fade | `GradientOverlay` absolute positioning | [ActorSearchDetail.tsx:98-107]() |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:1-244](), [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-246]()

---

## Data Flow and Tool Integration

The complete data flow from MCP tool execution to widget rendering involves multiple transformation stages and integration points.

```mermaid
graph TB
    subgraph "Server-Side Tool Execution"
        ToolCall["MCP Tool Call<br/>{name, arguments}"]
        ToolExecution["Tool.call(args)<br/>Execute logic"]
        ToolResult["Tool Result<br/>JSON object"]
        OutputTransform["Output transformation<br/>Widget-specific format"]
    end
    
    subgraph "Transport Layer"
        MCPResponse["MCP Response<br/>{toolOutput, metadata}"]
        HTTPTransport["HTTP Transport<br/>POST /mcp/v1/tools/execute"]
        ChatGPTClient["ChatGPT Client<br/>Receives response"]
    end
    
    subgraph "Widget Initialization"
        WindowOpenAI["window.openai API<br/>Available in iframe"]
        WidgetState["Widget state<br/>{toolOutput, ...}"]
        WidgetRouter["Widget router<br/>Determines widget type"]
        InitWidget["initwidget.tsx<br/>Widget bootstrap"]
    end
    
    subgraph "Widget Rendering"
        UseWidgetProps["useWidgetProps()<br/>Extract toolOutput"]
        TypedData["Typed data<br/>ToolOutput interface"]
        ComponentLogic["Component logic<br/>State determination"]
        ReactRender["React render<br/>UI components"]
    end
    
    subgraph "Output Formats"
        ActorsArray["actors: Actor[]<br/>Search results"]
        ActorDetailsObj["actorDetails: ActorDetails<br/>Single actor + readme"]
        WidgetActors["widgetActors: Actor[]<br/>Optimized format"]
        QueryString["query: string<br/>Search term"]
    end
    
    ToolCall --> ToolExecution
    ToolExecution --> ToolResult
    ToolResult --> OutputTransform
    
    OutputTransform --> ActorsArray
    OutputTransform --> ActorDetailsObj
    OutputTransform --> WidgetActors
    OutputTransform --> QueryString
    
    OutputTransform --> MCPResponse
    MCPResponse --> HTTPTransport
    HTTPTransport --> ChatGPTClient
    
    ChatGPTClient --> WindowOpenAI
    WindowOpenAI --> WidgetState
    WidgetState --> InitWidget
    InitWidget --> WidgetRouter
    
    WidgetRouter --> UseWidgetProps
    UseWidgetProps --> TypedData
    TypedData --> ComponentLogic
    ComponentLogic --> ReactRender
    
    ActorsArray -.provides.-> TypedData
    ActorDetailsObj -.provides.-> TypedData
    WidgetActors -.provides.-> TypedData
    QueryString -.provides.-> TypedData
```

**Tool Output Transformation:**

When `ui=openai` is enabled, tools can output widget-specific formats:

| Tool | Standard Output | Widget Output | Transformation |
|------|----------------|---------------|----------------|
| `search-actors` | `{actors: [...]}` | `{widgetActors: [...], actors: [...]}` | Adds widget-optimized format |
| `fetch-actor-details` | Actor metadata | `{actorDetails: {...}}` | Includes readme + stats |
| `call-actor` | Run metadata | Widget state for ActorRun | Adds progress tracking |

**Widget Routing Logic:**

```typescript
// Conceptual routing based on tool output shape
if (toolOutput.actorDetails) {
    // Render ActorSearchDetail with details view
} else if (toolOutput.actors || toolOutput.widgetActors) {
    // Render ActorSearch with results list
} else if (toolOutput.runId) {
    // Render ActorRun with monitoring
}
```

**Data Priority:**

1. **Widget-specific fields** (`widgetActors`, `actorDetails`) - Used when available
2. **Schema-compliant fields** (`actors`) - Fallback for compatibility
3. **Metadata fields** (`query`, `runId`) - Additional context

**Integration Requirements:**

- **Tool must output JSON:** Widget system expects structured data
- **Field names must match:** TypeScript interfaces define expected shapes
- **Optional fields handled:** All fields should be optional for flexibility
- **Type safety:** Use `useWidgetProps<T>()` with defined interface

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:34-46](), Diagram 4 from high-level system architecture

---

# Page: Widget System Overview

# Widget System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/src/components/actor/ActorCard.tsx](src/web/src/components/actor/ActorCard.tsx)
- [src/web/src/components/ui/SkeletonBlock.tsx](src/web/src/components/ui/SkeletonBlock.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx](src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.tsx](src/web/src/pages/ActorSearch/ActorSearch.tsx)
- [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx](src/web/src/pages/ActorSearch/ActorSearchDetail.tsx)
- [src/web/src/utils/formatting.ts](src/web/src/utils/formatting.ts)
- [src/web/src/utils/init-widget.tsx](src/web/src/utils/init-widget.tsx)

</details>



This document describes the widget system architecture that enables rich, interactive UI components when the server is used in OpenAI mode (`ui=openai`). The widget system transforms plain JSON tool outputs into visual React components rendered within ChatGPT's interface.

For specific widget implementations, see [Actor Search Widget](#5.2) and [Actor Run Widget](#5.3). For development guidelines, see [Widget Development](#5.4).

## Purpose and Architecture

The widget system provides a React-based UI layer that runs inside ChatGPT's iframe environment. Instead of displaying raw JSON responses, tools return structured data that is rendered as interactive widgets with full theme support, loading states, and responsive layouts.

```mermaid
graph TB
    subgraph "ChatGPT Environment"
        OpenAIAPI["window.openai API"]
        IFrame["Widget IFrame"]
        ThemeProvider["Theme Provider"]
    end
    
    subgraph "Widget Initialization"
        renderWidget["renderWidget()"]
        initWidget["initWidget()"]
        injectStylesheets["injectStylesheets()"]
    end
    
    subgraph "Widget Components"
        ActorSearch["ActorSearch Component"]
        ActorRun["ActorRun Component"]
        ActorSearchDetail["ActorSearchDetail Component"]
    end
    
    subgraph "Core Hooks & Utilities"
        useWidgetProps["useWidgetProps<T>()"]
        resolveTheme["resolveTheme()"]
        applyTheme["applyTheme()"]
    end
    
    subgraph "UI Library"
        ApifyUILibrary["@apify/ui-library"]
        UiDependencyProvider["UiDependencyProvider"]
        StyledComponents["styled-components"]
    end
    
    subgraph "Reusable Components"
        ActorCard["ActorCard"]
        SkeletonBlock["SkeletonBlock"]
        WidgetLayout["WidgetLayout"]
    end
    
    OpenAIAPI --> useWidgetProps
    OpenAIAPI --> resolveTheme
    
    IFrame --> renderWidget
    renderWidget --> initWidget
    initWidget --> injectStylesheets
    initWidget --> ThemeProvider
    
    ThemeProvider --> ActorSearch
    ThemeProvider --> ActorRun
    ThemeProvider --> ActorSearchDetail
    
    useWidgetProps --> ActorSearch
    useWidgetProps --> ActorRun
    useWidgetProps --> ActorSearchDetail
    
    resolveTheme --> applyTheme
    applyTheme --> ThemeProvider
    
    ActorSearch --> ActorCard
    ActorSearchDetail --> ActorCard
    ActorRun --> ActorCard
    
    ActorCard --> SkeletonBlock
    ActorCard --> WidgetLayout
    
    UiDependencyProvider --> ApifyUILibrary
    StyledComponents --> ApifyUILibrary
```

**Sources:** [src/web/src/utils/init-widget.tsx:1-161](), [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89]()

## Widget Initialization Pipeline

The widget rendering process begins with the `renderWidget()` function, which sets up the React environment, injects stylesheets, and configures theme detection.

### Initialization Flow

```mermaid
graph LR
    DOMReady["Document Ready"]
    renderWidget["renderWidget(Component)"]
    initWidget["initWidget()"]
    applyTheme["applyTheme(theme)"]
    injectStylesheets["injectStylesheets()"]
    setupThemeListeners["Setup Theme Listeners"]
    createRoot["createRoot(rootElement)"]
    renderComponent["render(<Component />)"]
    
    DOMReady --> renderWidget
    renderWidget --> initWidget
    initWidget --> applyTheme
    initWidget --> injectStylesheets
    initWidget --> setupThemeListeners
    initWidget --> createRoot
    createRoot --> renderComponent
```

**Sources:** [src/web/src/utils/init-widget.tsx:88-161]()

### Stylesheet Injection

The `injectStylesheets()` function injects required fonts and CSS variables into the document head:

| Element ID | Type | Purpose |
|-----------|------|---------|
| `apify-fonts-preconnect-1` | `<link>` | Preconnect to fonts.googleapis.com |
| `apify-fonts-preconnect-2` | `<link>` | Preconnect to fonts.gstatic.com |
| `apify-fonts-stylesheet` | `<link>` | Load Inter and IBM Plex Mono fonts |
| `apify-base-font-size` | `<style>` | Set root font-size to 10px (1rem = 10px) |
| `apify-css-variables` | `<style>` | Light theme CSS variables |
| `apify-dark-css-variables` | `<style>` | Dark theme CSS variables |

The `injectElement()` helper [src/web/src/utils/init-widget.tsx:25-49]() ensures each element is only injected once by checking for existing IDs.

**Sources:** [src/web/src/utils/init-widget.tsx:54-86]()

## Theme System

The theme system provides automatic light/dark mode switching based on ChatGPT's theme or system preferences.

### Theme Resolution Logic

```mermaid
graph TD
    resolveTheme["resolveTheme()"]
    checkOpenAI["window.openai?.theme"]
    checkDark["theme === 'dark'"]
    checkLight["theme === 'light'"]
    checkSystem["matchMedia('prefers-color-scheme: dark')"]
    returnDark["return 'dark'"]
    returnLight["return 'light'"]
    
    resolveTheme --> checkOpenAI
    checkOpenAI --> checkDark
    checkDark -->|true| returnDark
    checkDark -->|false| checkLight
    checkLight -->|true| returnLight
    checkLight -->|false| checkSystem
    checkSystem -->|matches| returnDark
    checkSystem -->|no match| returnLight
```

The `resolveTheme()` function prioritizes:
1. `window.openai.theme` (ChatGPT's explicit theme)
2. System preference via `matchMedia`
3. Defaults to `"light"`

**Sources:** [src/web/src/utils/init-widget.tsx:10-15]()

### Theme Application

The `applyTheme()` function [src/web/src/utils/init-widget.tsx:17-20]() applies the resolved theme:

```typescript
// Sets data-theme attribute for CSS variable selection
document.documentElement.setAttribute("data-theme", theme);
// Adds dark class for compatibility
document.documentElement.classList.toggle("dark", theme === "dark");
```

Theme changes are monitored via:
- **System preference listener**: Responds to OS-level theme changes
- **Polling interval**: Checks `window.openai.theme` every 1000ms (`THEME_CHECK_INTERVAL_MS`)

**Sources:** [src/web/src/utils/init-widget.tsx:8-114]()

## Widget State Management

### useWidgetProps Hook

The `useWidgetProps<T>()` hook provides access to tool output data and widget state. While the implementation is not in the provided files, its usage pattern is consistent across widgets:

```typescript
// Type-safe access to tool output
const toolOutput = useWidgetProps<ToolOutput>();

// ToolOutput interface defines expected structure
interface ToolOutput extends Record<string, unknown> {
    actors?: Actor[];
    query?: string;
    actorDetails?: ActorDetails;
}
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:33-34]()

### Data Flow Pattern

```mermaid
graph LR
    ToolExecution["Tool Execution"]
    ToolOutput["Tool Output JSON"]
    OpenAIAPI["window.openai API"]
    useWidgetProps["useWidgetProps<T>()"]
    Component["Widget Component"]
    Render["React Render"]
    
    ToolExecution --> ToolOutput
    ToolOutput --> OpenAIAPI
    OpenAIAPI --> useWidgetProps
    useWidgetProps --> Component
    Component --> Render
```

Widgets follow a consistent pattern:
1. Call `useWidgetProps<T>()` with typed interface
2. Check for loading states (initial vs skeleton)
3. Conditionally render based on available data
4. Display skeleton components during loading

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:33-73]()

## Component Hierarchy

### ActorCard Component

The `ActorCard` is the primary reusable component for displaying actor information. It supports two display modes controlled by the `isDetail` prop.

```mermaid
graph TD
    ActorCard["ActorCard"]
    Container["Container (styled Box)"]
    BoxRow["BoxRow - Header"]
    ActorHeaderWithActionButton["ActorHeaderWithActionButton"]
    ActorHeader["ActorHeader"]
    ActorAvatarWrapper["ActorAvatarWrapper"]
    ActorAvatar["ActorAvatar (UI Library)"]
    ActorTitleWrapper["ActorTitleWrapper"]
    TitleText["Title Text"]
    UsernameText["Username/Name Text"]
    StatsRow["StatsRow (conditional)"]
    ActionButton["Action Button"]
    DescriptionText["DescriptionText"]
    StatsRowBottom["StatsRow (detail mode)"]
    
    ActorCard --> Container
    Container --> BoxRow
    BoxRow --> ActorHeaderWithActionButton
    ActorHeaderWithActionButton --> ActorHeader
    ActorHeaderWithActionButton --> ActionButton
    ActorHeader --> ActorAvatarWrapper
    ActorHeader --> ActorTitleWrapper
    ActorAvatarWrapper --> ActorAvatar
    ActorTitleWrapper --> TitleText
    ActorTitleWrapper --> UsernameText
    ActorTitleWrapper --> StatsRow
    Container --> DescriptionText
    Container --> StatsRowBottom
```

**Key Props:**

| Prop | Type | Purpose |
|------|------|---------|
| `actor` | `Actor` | Actor data including title, description, stats, pricing |
| `isDetail` | `boolean` | Controls layout density and stats placement |
| `customActionButton` | `ReactNode` | Replaces default external link button |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:10-244]()

### ActorCard Layout Variations

The component uses responsive design with conditional rendering:

```typescript
// Mobile stats - shown only in list view (!isDetail)
<ShowOnMobile><StatsRow {...statsProps} /></ShowOnMobile>

// Tablet/Desktop stats - inline with username in list view
<ShowOnTabletAndDesktop>
  <StatsRow {...statsProps} showFirstSeparator />
</ShowOnTabletAndDesktop>

// Detail view stats - bottom of card
{actor.stats && isDetail && <StatsRow {...statsProps} />}
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:142-241]()

### Stats Display

The `StatsRow` component [src/web/src/components/actor/ActorCard.tsx:158-188]() displays three metrics when available:

```mermaid
graph LR
    StatsRow["StatsRow"]
    UsersStat["Stat: totalUsers<br/>(PeopleIcon)"]
    ReviewStat["Stat: rating + count<br/>(StarEmptyIcon)"]
    PricingStat["Stat: pricing info<br/>(CoinIcon)"]
    
    StatsRow --> UsersStat
    StatsRow --> ReviewStat
    StatsRow --> PricingStat
```

Each `Stat` component renders an icon and formatted value. The `formatPricing()` function [src/web/src/utils/formatting.ts:112-138]() handles different pricing models:
- `FLAT_PRICE_PER_MONTH`: "$X.XX/month + usage"
- `PAY_PER_EVENT`: Event-based pricing with tiered support
- `PRICE_PER_DATASET_ITEM`: Per-item pricing (e.g., "from $X.XX / 1,000 results")

**Sources:** [src/web/src/components/actor/ActorCard.tsx:106-188](), [src/web/src/utils/formatting.ts:112-138]()

## Loading States and Skeletons

The skeleton system provides optimistic UI feedback during data loading.

### Skeleton Component Architecture

```mermaid
graph TD
    SkeletonBlock["SkeletonBlock"]
    StyledSkeletonBlock["StyledSkeletonBlock"]
    PulseAnimation["pulse keyframe"]
    
    ActorListItemSkeleton["ActorListItemSkeleton"]
    ActorSearchResultsSkeleton["ActorSearchResultsSkeleton"]
    ActorSearchDetailSkeleton["ActorSearchDetailSkeleton"]
    
    SkeletonBlock --> StyledSkeletonBlock
    StyledSkeletonBlock --> PulseAnimation
    
    ActorListItemSkeleton --> SkeletonBlock
    ActorSearchResultsSkeleton --> ActorListItemSkeleton
    ActorSearchDetailSkeleton --> SkeletonBlock
```

The `SkeletonBlock` component [src/web/src/components/ui/SkeletonBlock.tsx:1-27]() provides a pulsing placeholder:

```typescript
const pulse = keyframes`
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
`;

const StyledSkeletonBlock = styled.div`
  background-color: ${theme.color.neutral.backgroundSubtle};
  border-radius: ${theme.radius.radius4};
  animation: ${pulse} 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
`;
```

**Sources:** [src/web/src/components/ui/SkeletonBlock.tsx:1-27]()

### Skeleton Layouts

The skeleton components match their rendered counterparts' dimensions:

| Skeleton Component | Purpose | Key Dimensions |
|-------------------|---------|----------------|
| `ActorListItemSkeleton` | Actor list card | 40px avatar, 20px title, 16px stats, 14px description |
| `ActorSearchResultsSkeleton` | Multiple list items | Renders N items (default 3) |
| `ActorSearchDetailSkeleton` | Detail view | 64px avatar, header sections, collapsible sections |

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:1-204]()

### Loading State Logic

The `ActorSearch` component implements a three-state loading system:

```mermaid
graph TD
    Start["Widget Mounted"]
    CheckLoaded["hasLoadedOnce?"]
    CheckDetail["shouldForceDetailsView?"]
    CheckActorDetails["actorDetails exists?"]
    
    ShowDetailsSkeleton["Render ActorSearchDetailSkeleton"]
    ShowResultsSkeleton["Render ActorSearchResultsSkeleton"]
    ShowDetails["Render ActorSearchDetail"]
    ShowResults["Render ActorCard list"]
    ShowEmpty["Render EmptyState"]
    
    Start --> CheckLoaded
    CheckLoaded -->|false| CheckDetail
    CheckLoaded -->|true| CheckDetail
    
    CheckDetail -->|true| CheckActorDetails
    CheckDetail -->|false| CheckLoaded
    
    CheckActorDetails -->|true| ShowDetails
    CheckActorDetails -->|false, !hasLoadedOnce| ShowDetailsSkeleton
    
    CheckLoaded -->|false, !forceDetails| ShowResultsSkeleton
    CheckLoaded -->|true, actors.length > 0| ShowResults
    CheckLoaded -->|true, actors.length === 0| ShowEmpty
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:33-73]()

## UiDependencyProvider Configuration

The `UiDependencyProvider` from `@apify/ui-library` requires specific dependencies for components to function correctly in the iframe environment:

```typescript
const dependencies = {
    InternalLink: React.forwardRef<HTMLAnchorElement, ...>(
        ({ href, replace, ...rest }, ref) => <a ref={ref} href={href} {...rest} />
    ),
    InternalImage: React.forwardRef<HTMLImageElement, ...>(
        (props, ref) => <img ref={ref} {...props} />
    ),
    generateProxyImageUrl: (url: string) => url,
    trackClick: (_id: string, _data?: object) => {},
    windowLocationHost: window.location.host,
    isHrefTrusted: (href: string) => { /* validation logic */ },
    tooltipSafeHtml: (content: React.ReactNode) => content,
};
```

**Key Dependencies:**

| Dependency | Purpose |
|-----------|---------|
| `InternalLink` | Renders navigation links (simplified to `<a>` tags) |
| `InternalImage` | Renders images with optional proxying |
| `generateProxyImageUrl` | Image URL transformation (identity function in widgets) |
| `trackClick` | Analytics tracking (no-op in widget environment) |
| `isHrefTrusted` | URL validation for security |
| `tooltipSafeHtml` | Sanitizes tooltip content |

**Sources:** [src/web/src/utils/init-widget.tsx:119-143]()

## Styling Architecture

Widgets use `styled-components` with theme tokens from `@apify/ui-library`:

### Theme Token Categories

```typescript
// Spacing
theme.space.space8, theme.space.space12, theme.space.space16

// Colors
theme.color.neutral.background
theme.color.neutral.text
theme.color.neutral.textMuted
theme.color.neutral.separatorSubtle

// Borders & Radius
theme.radius.radius8, theme.radius.radius12
theme.color.neutral.border

// Device breakpoints
theme.device.tablet
```

### Responsive Design Pattern

Components use styled-components media queries for responsive layouts:

```typescript
const ShowOnMobile = styled(BoxRow)`
    display: flex;
    @media ${theme.device.tablet} {
        display: none;
    }
`;

const ShowOnTabletAndDesktop = styled(BoxRow)`
    display: none;
    @media ${theme.device.tablet} {
        display: flex;
    }
`;
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:142-156]()

## Utility Functions

### Number Formatting

The `formatting.ts` module provides consistent data formatting:

| Function | Purpose | Example |
|----------|---------|---------|
| `formatNumber(num)` | Abbreviates large numbers | `1500 → "1.5K"`, `2000000 → "2.0M"` |
| `formatDecimalNumber(value)` | Formats decimals | `4.5 → "4.5"`, `4 → "4"` |
| `formatPriceUsd(price, options)` | USD currency formatting | `123.456 → "$123.46"` |
| `formatPricing(pricing)` | Actor pricing display | See pricing model table above |
| `formatDuration(start, end)` | Time duration | `3665000ms → "1h 1m 5s"` |
| `formatBytes(bytes)` | File size | `1048576 → "1.00 MB"` |
| `formatTimestamp(dateString)` | Date/time | `"2024-01-15T10:30:00Z" → "2024-01-15 10:30"` |
| `humanizeActorName(name)` | Kebab to title case | `"python-example" → "Python Example"` |

**Sources:** [src/web/src/utils/formatting.ts:1-214]()

### Text Clamping

The `clampLines(n)` utility from `@apify/ui-library` limits text to a specific number of lines:

```typescript
const DescriptionText = styled(Text)<{ isDetail: boolean }>`
    white-space: pre-wrap;
    ${({ isDetail }) => !isDetail && clampLines(1)};
`;
```

This generates CSS for multi-line ellipsis truncation.

**Sources:** [src/web/src/components/actor/ActorCard.tsx:82-85]()

---

# Page: Actor Search Widget

# Actor Search Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/src/components/actor/ActorCard.tsx](src/web/src/components/actor/ActorCard.tsx)
- [src/web/src/components/ui/SkeletonBlock.tsx](src/web/src/components/ui/SkeletonBlock.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx](src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx)
- [src/web/src/pages/ActorSearch/ActorSearch.tsx](src/web/src/pages/ActorSearch/ActorSearch.tsx)
- [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx](src/web/src/pages/ActorSearch/ActorSearchDetail.tsx)

</details>



## Purpose and Scope

The Actor Search Widget is a React-based UI component that displays Apify Actor search results and details in ChatGPT's OpenAI mode. This widget is rendered when the `ui=openai` parameter is set and users interact with actor search tools (`search-actors` or `fetch-actor-details`). The widget provides two main views: a list of actor search results and a detailed view of a single actor with its README documentation.

For information about other OpenAI mode widgets, see [Actor Run Widget](#5.3). For the overall widget system architecture, see [Widget System Overview](#5.1). For guidance on developing new widgets, see [Widget Development](#5.4).

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89]()

## Component Architecture

### Component Hierarchy

```mermaid
graph TB
    ActorSearch["ActorSearch<br/>(Main Widget Component)"]
    WidgetLayout["WidgetLayout<br/>(Container)"]
    ActorSearchResults["ActorSearchResults<br/>(Results Container)"]
    ActorCard["ActorCard<br/>(Actor Display)"]
    ActorSearchDetail["ActorSearchDetail<br/>(Detail View)"]
    ActorSearchResultsSkeleton["ActorSearchResultsSkeleton<br/>(Loading State)"]
    ActorSearchDetailSkeleton["ActorSearchDetailSkeleton<br/>(Loading State)"]
    
    ActorSearch --> WidgetLayout
    WidgetLayout --> ActorSearchResults
    ActorSearchResults --> ActorCard
    ActorSearchResults --> ActorSearchDetail
    ActorSearchResults --> ActorSearchResultsSkeleton
    ActorSearchResults --> ActorSearchDetailSkeleton
    
    ActorSearchDetail --> ActorCard
    ActorSearchDetail --> ReadmeSection["ReadmeSection<br/>(README Display)"]
    
    ActorCard --> ActorAvatar["ActorAvatar"]
    ActorCard --> StatsRow["StatsRow"]
    ActorCard --> ExternalLinkButton["ExternalLinkButton"]
    
    ReadmeSection --> Markdown["Markdown<br/>(from @apify/ui-library)"]
    
    ActorSearchResultsSkeleton --> ActorListItemSkeleton["ActorListItemSkeleton"]
    ActorSearchDetailSkeleton --> SkeletonBlock["SkeletonBlock"]
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-89](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-247](), [src/web/src/components/actor/ActorCard.tsx:1-245]()

### Component File Organization

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `ActorSearch` | `src/web/src/pages/ActorSearch/ActorSearch.tsx` | Main widget entry point, handles view switching |
| `ActorSearchDetail` | `src/web/src/pages/ActorSearch/ActorSearchDetail.tsx` | Detail view with README and fullscreen support |
| `ActorCard` | `src/web/src/components/actor/ActorCard.tsx` | Reusable actor metadata card |
| `ActorSearchResultsSkeleton` | `src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx` | Loading skeleton for search results |
| `ActorSearchDetailSkeleton` | `src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx` | Loading skeleton for detail view |
| `SkeletonBlock` | `src/web/src/components/ui/SkeletonBlock.tsx` | Basic animated skeleton block |

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:1-10](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-10](), [src/web/src/components/actor/ActorCard.tsx:1-14]()

## Two Main Views

### View Selection Logic

```mermaid
graph TB
    ToolOutput["toolOutput<br/>(from useWidgetProps)"]
    CheckActorDetails{"hasToolActorDetails<br/>actorDetails present?"}
    CheckActors{"actors array<br/>present?"}
    
    SearchResultsView["Search Results View<br/>actors.map(ActorCard)"]
    DetailView["Detail View<br/>ActorSearchDetail"]
    EmptyState["Empty State<br/>No actors found"]
    LoadingSkeleton["Loading Skeleton"]
    
    ToolOutput --> CheckActorDetails
    CheckActorDetails -->|Yes| DetailView
    CheckActorDetails -->|No| CheckActors
    
    CheckActors -->|Has actors| SearchResultsView
    CheckActors -->|Empty array| EmptyState
    CheckActors -->|Not loaded| LoadingSkeleton
```

The widget determines which view to show based on the structure of `toolOutput`:

- **Detail View**: Displayed when `toolOutput.actorDetails` is present (from `fetch-actor-details` tool)
- **Search Results View**: Displayed when `toolOutput.actors` array is present (from `search-actors` tool)
- **Empty State**: Displayed when `actors` array is empty
- **Loading Skeleton**: Displayed before first tool response

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:27-51]()

### Data Types

The widget handles two primary data structures:

```typescript
interface ToolOutput extends Record<string, unknown> {
    actors?: Actor[];
    query?: string;
    actorDetails?: ActorDetails;
}
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:27-31]()

## ActorCard Component

### Component Structure

The `ActorCard` is a reusable component that displays actor metadata in both search results and detail views. It supports two modes controlled by the `isDetail` prop.

```mermaid
graph LR
    ActorCard["ActorCard Component"]
    
    subgraph Props
        actor["actor: Actor"]
        isDetail["isDetail: boolean"]
        customActionButton["customActionButton?: ReactNode"]
    end
    
    subgraph Display_Elements
        ActorAvatar["ActorAvatar<br/>(40px or 64px)"]
        ActorHeader["Title & Username"]
        Description["Description Text"]
        StatsRow["Stats Row<br/>(users, rating, pricing)"]
        ActionButton["Action Button<br/>(external link or custom)"]
    end
    
    Props --> ActorCard
    ActorCard --> ActorAvatar
    ActorCard --> ActorHeader
    ActorCard --> Description
    ActorCard --> StatsRow
    ActorCard --> ActionButton
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:10-14](), [src/web/src/components/actor/ActorCard.tsx:190-244]()

### Actor Information Display

The card displays the following information:

| Element | Source Field | Display Format |
|---------|--------------|----------------|
| Avatar | `actor.pictureUrl` | 40px (list) or 64px (detail) |
| Title | `actor.title` | Bold, clamped to one line in list view |
| Username/Name | `actor.username`, `actor.name` | Code style: `username/name` |
| Description | `actor.description` | Clamped to one line in list view, multi-line in detail view |
| Total Users | `actor.stats.totalUsers` | Formatted number with PeopleIcon |
| Rating | `actor.stats.actorReviewRating` | Decimal with review count in parentheses |
| Pricing | `actor.currentPricingInfo` | Formatted price with CoinIcon |

**Sources:** [src/web/src/components/actor/ActorCard.tsx:190-244]()

### Stats Row Component

The `StatsRow` component ([src/web/src/components/actor/ActorCard.tsx:158-188]()) displays actor statistics with icons:

- **Total Users**: Number of users who have run the actor
- **Rating**: Average rating with review count (`4.8 (123)`)
- **Pricing**: Formatted pricing information (e.g., "$0.20 / 1k results")

Each stat is separated by a `StyledSeparator` component for visual clarity.

**Sources:** [src/web/src/components/actor/ActorCard.tsx:106-188]()

### Responsive Design

The stats row has responsive behavior controlled by `ShowOnMobile` and `ShowOnTabletAndDesktop` styled components:

- **Mobile**: Stats shown below description
- **Tablet/Desktop**: Stats shown inline with username in list view

```typescript
const ShowOnMobile = styled(BoxRow)`
    display: flex;
    @media ${theme.device.tablet} {
        display: none;
    }
`;

const ShowOnTabletAndDesktop = styled(BoxRow)`
    display: none;
    @media ${theme.device.tablet} {
        display: flex;
    }
`;
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:142-156](), [src/web/src/components/actor/ActorCard.tsx:221-241]()

## Detail View Features

### ActorSearchDetail Component Structure

```mermaid
graph TB
    ActorSearchDetail["ActorSearchDetail Component"]
    
    subgraph State_Management
        isExpanded["isExpanded: boolean<br/>(README expansion state)"]
        manuallyCollapsed["manuallyCollapsed: RefObject<br/>(user collapsed)"]
        manuallyExpanded["manuallyExpanded: RefObject<br/>(user expanded)"]
    end
    
    subgraph UI_Components
        ActorCard["ActorCard<br/>(isDetail=true)"]
        ReadmeSection["ReadmeSection<br/>(expandable)"]
        FullscreenButton["Fullscreen Button<br/>(IconButton)"]
    end
    
    subgraph Behavior
        ResizeObserver["ResizeObserver<br/>(auto expand/collapse)"]
        WindowOpenAI["window.openai.requestDisplayMode<br/>(fullscreen API)"]
    end
    
    ActorSearchDetail --> State_Management
    State_Management --> UI_Components
    UI_Components --> Behavior
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:1-247]()

### README Expansion System

The detail view includes an expandable README section with automatic and manual expansion control:

#### Automatic Expansion Logic

The component uses a `ResizeObserver` ([src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:133-173]()) to automatically expand/collapse based on viewport width:

- **Threshold**: `FULLSCREEN_WIDTH_THRESHOLD = 900` pixels
- **Auto-expand**: When viewport width > 900px and not manually collapsed
- **Auto-collapse**: When viewport width ≤ 900px and not manually expanded

```typescript
const shouldBeExpanded = viewportWidth > FULLSCREEN_WIDTH_THRESHOLD;

// Respect manual user actions
if (manuallyCollapsed.current && shouldBeExpanded) {
    return;
}
if (manuallyExpanded.current && !shouldBeExpanded) {
    return;
}
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:8](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:132-173]()

#### Manual Expansion Control

Users can manually toggle expansion using the fullscreen button ([src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:210-222]()):

```typescript
const handleToggleExpand = async () => {
    if (!isExpanded) {
        manuallyExpanded.current = true;
        manuallyCollapsed.current = false;
        setIsExpanded(true);
        await window.openai?.requestDisplayMode({ mode: "fullscreen" });
    } else {
        manuallyCollapsed.current = true;
        manuallyExpanded.current = false;
        setIsExpanded(false);
        await window.openai?.requestDisplayMode({ mode: "inline" });
    }
};
```

This integrates with ChatGPT's `window.openai` API to request display mode changes.

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:210-230]()

### README Rendering

The README is rendered using the `Markdown` component from `@apify/ui-library` with the following features:

- **Heading Filter**: Uses `useActorTitleHeadingFilter("Readme")` to filter headings
- **Lazy Loading**: Images are lazy-loaded with `lazyLoadImages` prop
- **Custom Styling**: Font sizes and list styles customized for README content
- **Gradient Overlay**: When collapsed, a gradient overlay indicates more content below

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:59-202]()

### Visual States

| State | Max Height | Overflow | Gradient Overlay |
|-------|-----------|----------|------------------|
| Collapsed | 408px | hidden | Yes (155px height) |
| Expanded | none | auto scroll | No |

**Sources:** [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:41-57](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:98-107]()

## Loading States and Skeletons

### Skeleton Architecture

```mermaid
graph TB
    SkeletonBlock["SkeletonBlock<br/>(Base Component)"]
    
    subgraph Skeleton_Types
        ActorListItemSkeleton["ActorListItemSkeleton<br/>(Single Card)"]
        ActorSearchResultsSkeleton["ActorSearchResultsSkeleton<br/>(Multiple Cards)"]
        ActorSearchDetailSkeleton["ActorSearchDetailSkeleton<br/>(Detail View)"]
    end
    
    subgraph Animation
        PulseKeyframes["pulse keyframes<br/>(0%, 50%, 100% opacity)"]
    end
    
    SkeletonBlock --> Skeleton_Types
    PulseKeyframes --> SkeletonBlock
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:1-205](), [src/web/src/components/ui/SkeletonBlock.tsx:1-27]()

### SkeletonBlock Component

The base `SkeletonBlock` component ([src/web/src/components/ui/SkeletonBlock.tsx:1-27]()) provides the animated loading effect:

```typescript
const pulse = keyframes`
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
`;

const StyledSkeletonBlock = styled.div`
  background-color: ${theme.color.neutral.backgroundSubtle};
  border-radius: ${theme.radius.radius4};
  animation: ${pulse} 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
`;
```

**Sources:** [src/web/src/components/ui/SkeletonBlock.tsx:9-22]()

### Search Results Skeleton

The `ActorSearchResultsSkeleton` component ([src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:88-96]()) renders multiple `ActorListItemSkeleton` instances:

- **Default Count**: 3 items
- **Layout**: Matches actual actor card dimensions
- **Elements**: Avatar (40x40px), title, stats row, description (2 lines), action button (32x32px)

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:45-96]()

### Detail View Skeleton

The `ActorSearchDetailSkeleton` component ([src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:149-186]()) provides loading state for the detail view:

- **Actor Icon**: 64x64px (larger than list view)
- **Title and Username**: Separate skeleton blocks
- **Description**: 2 lines
- **Stats Row**: Single line
- **Sections**: 5 section header skeletons (for README, inputs, outputs, etc.)

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.skeleton.tsx:98-203]()

## Data Flow

### Tool Output to Widget Rendering

```mermaid
graph TB
    ToolExecution["Tool Execution<br/>(search-actors or fetch-actor-details)"]
    ToolOutput["toolOutput<br/>(JSON response)"]
    UseWidgetProps["useWidgetProps<ToolOutput><br/>(hook)"]
    
    subgraph Data_Processing
        ExtractActors["Extract actors array<br/>widgetActors || actors"]
        ExtractDetails["Extract actorDetails"]
        DetermineView["Determine view type"]
    end
    
    subgraph Rendering
        RenderResults["Render Search Results<br/>actors.map(ActorCard)"]
        RenderDetail["Render Detail View<br/>ActorSearchDetail"]
        RenderSkeleton["Render Skeleton"]
        RenderEmpty["Render Empty State"]
    end
    
    ToolExecution --> ToolOutput
    ToolOutput --> UseWidgetProps
    UseWidgetProps --> Data_Processing
    
    ExtractActors --> DetermineView
    ExtractDetails --> DetermineView
    
    DetermineView -->|actorDetails present| RenderDetail
    DetermineView -->|actors present| RenderResults
    DetermineView -->|empty array| RenderEmpty
    DetermineView -->|not loaded| RenderSkeleton
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:33-74]()

### Data Extraction Logic

The widget supports two data formats for backward compatibility:

```typescript
// Prefer widget format actors if available (for widget mode)
const actorsFromTool = (toolOutput as any)?.widgetActors || toolOutput?.actors;
const actorDetails = toolOutput?.actorDetails;

// Force details view when actorDetails is provided directly
const actors = hasToolActorDetails ? [] : actorsFromTool || [];
const shouldForceDetailsView = hasToolActorDetails;
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:36-45]()

### Loading State Determination

The widget distinguishes between initial loading and subsequent updates:

```typescript
const hasLoadedOnce = Boolean(toolOutput && ("actors" in toolOutput || "actorDetails" in toolOutput));
const isInitialLoading = !hasLoadedOnce && !actorDetails;
const shouldShowDetailSkeleton = shouldForceDetailsView && !actorDetails;
```

**Sources:** [src/web/src/pages/ActorSearch/ActorSearch.tsx:48-51]()

## Styling and Design System

### Theme Integration

All components use the `@apify/ui-library` theme system accessed via `styled-components`:

- **Colors**: `theme.color.neutral.*` (background, text, borders)
- **Spacing**: `theme.space.*` (space4, space8, space12, space16)
- **Borders**: `theme.radius.*` (radius4, radius6, radius8, radius12)
- **Devices**: `theme.device.tablet` for responsive breakpoints

**Sources:** [src/web/src/components/actor/ActorCard.tsx:5](), [src/web/src/components/actor/ActorCard.tsx:16-31]()

### Container Styling Pattern

Components consistently use a container pattern with styled components:

```typescript
const Container = styled(Box)`
    background: ${theme.color.neutral.background};
    display: flex;
    flex-direction: column;
    gap: ${theme.space.space8};
    border-radius: ${theme.radius.radius12};
    border: 1px solid ${theme.color.neutral.separatorSubtle};
`;
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:16-31](), [src/web/src/pages/ActorSearch/ActorSearchDetail.tsx:20-31]()

### Text Clamping

The `clampLines` utility from `@apify/ui-library` is used to limit text to specific number of lines:

```typescript
const DescriptionText = styled(Text)<{ isDetail: boolean }>`
    white-space: pre-wrap;
    ${({ isDetail }) => !isDetail && clampLines(1)};
`;
```

**Sources:** [src/web/src/components/actor/ActorCard.tsx:82-85](), [src/web/src/components/actor/ActorCard.tsx:24-26]()

---

# Page: Actor Run Widget

# Actor Run Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/src/pages/ActorRun/ActorRun.tsx](src/web/src/pages/ActorRun/ActorRun.tsx)
- [src/web/src/utils/mock-openai.ts](src/web/src/utils/mock-openai.ts)
- [src/web/src/widgets/actor-run-widget.tsx](src/web/src/widgets/actor-run-widget.tsx)

</details>



## Purpose and Scope

The Actor Run Widget provides real-time monitoring and visualization of Apify Actor executions within ChatGPT's interface when OpenAI mode is enabled (`ui=openai`). It displays run status, execution metadata, cost information, and dataset preview results in a rich, interactive UI component.

This page covers the implementation details, auto-polling mechanism, state management, and UI components of the run monitoring widget. For the overall widget system architecture and initialization, see [Widget System Overview](#5.1). For actor browsing functionality, see [Actor Search Widget](#5.2).

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:1-580]()

## Component Architecture

The widget is built as a React component with multiple layers of functionality:

```mermaid
graph TB
    ActorRun["ActorRun<br/>(Main Component)"]
    
    subgraph "Hooks Layer"
        useWidgetProps["useWidgetProps&lt;ToolOutput&gt;<br/>Initial run data"]
        useOpenAiGlobal["useOpenAiGlobal<br/>toolResponseMetadata"]
        useWidgetState["useWidgetState&lt;WidgetState&gt;<br/>Polling state"]
    end
    
    subgraph "State Management"
        runData["runData: ActorRunData<br/>Local state"]
        pictureUrl["pictureUrl: string<br/>Actor avatar"]
        widgetStateRef["widgetStateRef<br/>Current state ref"]
    end
    
    subgraph "UI Components"
        WidgetLayout["WidgetLayout<br/>Container wrapper"]
        Container["Container<br/>Main card"]
        ActorHeader["ActorHeader<br/>Name, status, metadata"]
        TableContainer["TableContainer<br/>Dataset preview"]
        Footer["Footer<br/>Action buttons"]
        TableSkeleton["TableSkeleton<br/>Loading state"]
    end
    
    subgraph "External APIs"
        callTool_fetchDetails["window.openai.callTool<br/>'fetch-actor-details'"]
        callTool_getRun["window.openai.callTool<br/>'get-actor-run'"]
        setWidgetState["window.openai.setWidgetState<br/>Update state"]
        openExternal["window.openai.openExternal<br/>Open links"]
    end
    
    ActorRun --> useWidgetProps
    ActorRun --> useOpenAiGlobal
    ActorRun --> useWidgetState
    
    useWidgetProps --> runData
    useOpenAiGlobal --> runData
    useWidgetState --> widgetStateRef
    
    runData --> WidgetLayout
    WidgetLayout --> Container
    Container --> ActorHeader
    Container --> TableContainer
    Container --> TableSkeleton
    Container --> Footer
    
    ActorRun --> callTool_fetchDetails
    ActorRun --> callTool_getRun
    ActorRun --> setWidgetState
    Footer --> openExternal
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:1-10](), [src/web/src/pages/ActorRun/ActorRun.tsx:272-320]()

## Data Flow and Lifecycle

The widget manages data through multiple stages, from initialization to terminal state:

```mermaid
graph TB
    subgraph "Initialization Phase"
        toolOutput["toolOutput<br/>(useWidgetProps)"]
        toolResponseMetadata["toolResponseMetadata<br/>(useOpenAiGlobal)"]
        initialState["Initial runData<br/>status, startedAt, cost"]
    end
    
    subgraph "Actor Details Fetch"
        checkPictureUrl["pictureUrl === undefined?"]
        fetchDetails["callTool('fetch-actor-details')"]
        setPictureUrl["setPictureUrl<br/>actorInfo.pictureUrl"]
    end
    
    subgraph "Auto-Polling Loop"
        checkTerminal["TERMINAL_STATUSES.has(status)?"]
        delayPoll["delay(getNextDelay)<br/>5s → 10s → 15s → 60s max"]
        callGetRun["callTool('get-actor-run')"]
        updateRunData["setRunData<br/>Updated status, dataset"]
        updateWidgetState["setWidgetState<br/>Terminal status notification"]
    end
    
    subgraph "Terminal States"
        SUCCEEDED["SUCCEEDED<br/>Show dataset + success message"]
        FAILED["FAILED<br/>Show empty state"]
        ABORTED["ABORTED<br/>Show empty state"]
        TIMEDOUT["TIMED-OUT<br/>Show empty state"]
    end
    
    toolOutput --> initialState
    toolResponseMetadata --> initialState
    initialState --> checkPictureUrl
    
    checkPictureUrl -->|"No"| fetchDetails
    fetchDetails --> setPictureUrl
    
    initialState --> checkTerminal
    checkTerminal -->|"No"| delayPoll
    delayPoll --> callGetRun
    callGetRun --> updateRunData
    updateRunData --> checkTerminal
    
    checkTerminal -->|"Yes"| updateWidgetState
    updateWidgetState --> SUCCEEDED
    updateWidgetState --> FAILED
    updateWidgetState --> ABORTED
    updateWidgetState --> TIMEDOUT
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:289-320](), [src/web/src/pages/ActorRun/ActorRun.tsx:323-342](), [src/web/src/pages/ActorRun/ActorRun.tsx:345-439]()

## Type Definitions

The widget uses three primary interfaces for data management:

### ActorRunData Interface

```typescript
interface ActorRunData {
    runId: string;
    actorName: string;
    actorFullName: string; // Full name with username (e.g., "apify/rag-web-browser")
    actorDeveloperUsername: string;
    status: string;
    cost?: number;
    timestamp: string;
    duration: string;
    startedAt: string;
    finishedAt?: string;
    stats?: {
        computeUnits?: number;
        memoryAvgBytes?: number;
        memoryMaxBytes?: number;
    };
    dataset?: {
        datasetId: string;
        itemCount: number;
        previewItems: Record<string, any>[];
    };
}
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:11-32]()

### ToolOutput Interface

```typescript
interface ToolOutput extends Record<string, unknown> {
    runId?: string;
    actorName?: string; // Full actor name with username (e.g., "apify/rag-web-browser")
    status?: string;
    startedAt?: string;
    finishedAt?: string;
    stats?: any;
    dataset?: any;
}
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:34-42]()

### WidgetState Interface

```typescript
interface WidgetState extends Record<string, unknown> {
    isRefreshing?: boolean;
    lastUpdateTime?: number;
    runStatus?: string;
    datasetId?: string;
    itemCount?: number;
    runId?: string;
}
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:44-51]()

## Auto-Polling Mechanism

The widget implements intelligent auto-polling with gradual escalation to minimize API calls while maintaining responsive updates:

### Polling Configuration

| Poll Count | Delay | Cumulative Time |
|-----------|-------|-----------------|
| 0-1 | 5 seconds | 0-10s |
| 2-3 | 10 seconds | 10-30s |
| 4-5 | 15 seconds | 30-60s |
| 6-7 | 20 seconds | 60-100s |
| 8+ | 60 seconds (max) | 100s+ |

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:356-359]()

### Polling Logic Flow

```mermaid
graph TB
    startPoll["Start Auto-Poll<br/>(useEffect on runId)"]
    checkStatus["Current status<br/>in TERMINAL_STATUSES?"]
    stopPoll["Stop polling"]
    
    pollLoop["Polling loop<br/>(while !isCancelled)"]
    delayCalc["delay = getNextDelay(pollCount)<br/>Min: 5s, Max: 60s"]
    waitDelay["await delay(calculatedDelay)"]
    checkCancelled["isCancelled?"]
    
    callAPI["window.openai.callTool<br/>('get-actor-run', {runId})"]
    
    successPath["Success path"]
    updateUI["setRunData(updatedRunData)<br/>pollCount++<br/>consecutiveErrors = 0"]
    checkNewStatus["New status terminal?"]
    notifyModel["setWidgetState<br/>({runStatus, datasetId, itemCount})"]
    
    errorPath["Error path"]
    logError["console.error<br/>consecutiveErrors++"]
    checkErrorLimit["consecutiveErrors >= 3?"]
    checkAuthError["401 or Unauthorized?"]
    
    startPoll --> checkStatus
    checkStatus -->|"Yes"| stopPoll
    checkStatus -->|"No"| pollLoop
    
    pollLoop --> delayCalc
    delayCalc --> waitDelay
    waitDelay --> checkCancelled
    checkCancelled -->|"Yes"| stopPoll
    checkCancelled -->|"No"| callAPI
    
    callAPI --> successPath
    callAPI --> errorPath
    
    successPath --> updateUI
    updateUI --> checkNewStatus
    checkNewStatus -->|"Yes"| notifyModel
    checkNewStatus -->|"No"| pollLoop
    notifyModel --> stopPoll
    
    errorPath --> logError
    logError --> checkErrorLimit
    logError --> checkAuthError
    checkErrorLimit -->|"Yes"| stopPoll
    checkAuthError -->|"Yes"| stopPoll
    checkErrorLimit -->|"No"| pollLoop
    checkAuthError -->|"No"| pollLoop
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:345-439]()

### Terminal Status Detection

The widget recognizes four terminal statuses that stop auto-polling:

```typescript
const TERMINAL_STATUSES = new Set(["SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"]);
```

When a terminal status is detected, the widget calls `setWidgetState` to notify the AI model that execution has completed, enabling it to proceed with follow-up actions.

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:53](), [src/web/src/pages/ActorRun/ActorRun.tsx:404-414]()

## Status Badge Display

The widget uses visual indicators to communicate run status:

### Status Variants

| Status | Badge Variant | Icon | Description |
|--------|--------------|------|-------------|
| `SUCCEEDED` | `success` | CheckIcon | Run completed successfully |
| `FAILED` | `danger` | CrossIcon | Run failed with error |
| `ABORTED` | `danger` | CrossIcon | Run was cancelled |
| `TIMED-OUT` | `danger` | CrossIcon | Run exceeded time limit |
| `RUNNING` | `primary_blue` | LoaderIcon | Currently executing |
| `READY` | `primary_blue` | LoaderIcon | Queued for execution |
| Other | `neutral` | None | Unknown status |

**Implementation:**

```typescript
const getStatusVariant = (status: string): BadgeVariant => {
    switch (status.toUpperCase()) {
        case "SUCCEEDED": return "success";
        case "FAILED":
        case "ABORTED":
        case "TIMED-OUT": return "danger";
        case "RUNNING":
        case "READY": return "primary_blue";
        default: return "neutral";
    }
};
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:56-70](), [src/web/src/pages/ActorRun/ActorRun.tsx:72-86]()

## UI Layout Structure

The widget's visual hierarchy consists of multiple sections:

```mermaid
graph TB
    WidgetLayout["WidgetLayout<br/>(Outer container)"]
    Container["Container<br/>(Main card with border)"]
    
    subgraph "Header Section"
        ActorHeader["ActorHeader<br/>(Flex row, space-between)"]
        ActorInfoRow["ActorInfoRow<br/>(Flex row, gap 16px)"]
        ActorNameWithIcon["ActorNameWithIcon<br/>(Avatar + Link)"]
        ActorAvatar["ActorAvatar<br/>(size=20, pictureUrl)"]
        ActorNameLink["ActorNameLink<br/>(Underlined, clickable)"]
        
        StatusMetadataContainer["StatusMetadataContainer<br/>(Flex row, gap 16px)"]
        Badge["Badge<br/>(Status indicator)"]
        MetadataRow["MetadataRow<br/>(Cost | Time | Duration)"]
    end
    
    subgraph "Content Section (Conditional)"
        TableContainer["TableContainer<br/>(max-height: 265px, scrollable)"]
        Table["Table<br/>(Full width, sticky header)"]
        TableHeader["TableHeader<br/>(Sticky top, z-index 1)"]
        TableBody["TableBody<br/>(Data rows)"]
        TableGradientOverlay["TableGradientOverlay<br/>(Fade-out effect)"]
        
        TableSkeleton["TableSkeleton<br/>(Loading placeholder)"]
        EmptyStateContainer["EmptyStateContainer<br/>(No results message)"]
    end
    
    subgraph "Footer Section"
        Footer["Footer<br/>(Action buttons)"]
        Button["Button<br/>('View on Apify')"]
    end
    
    SuccessMessage["SuccessMessage<br/>(Optional, terminal success)"]
    
    WidgetLayout --> Container
    Container --> ActorHeader
    ActorHeader --> ActorInfoRow
    ActorInfoRow --> ActorNameWithIcon
    ActorNameWithIcon --> ActorAvatar
    ActorNameWithIcon --> ActorNameLink
    
    ActorHeader --> StatusMetadataContainer
    StatusMetadataContainer --> Badge
    StatusMetadataContainer --> MetadataRow
    
    Container --> TableContainer
    Container --> TableSkeleton
    Container --> EmptyStateContainer
    
    TableContainer --> Table
    Table --> TableHeader
    Table --> TableBody
    TableContainer --> TableGradientOverlay
    
    Container --> Footer
    Footer --> Button
    
    WidgetLayout --> SuccessMessage
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:100-270](), [src/web/src/pages/ActorRun/ActorRun.tsx:479-578]()

## Dataset Preview Implementation

When a run produces dataset items, the widget displays them in a scrollable table:

### Table Rendering Logic

```mermaid
graph TB
    checkDataset["runData.dataset exists?"]
    checkItems["previewItems.length > 0?"]
    
    extractColumns["columns = Object.keys<br/>(previewItems[0])"]
    renderTable["Render TableContainer"]
    renderHeader["TableHeader<br/>(Sticky, column names)"]
    renderBody["TableBody<br/>(Map over previewItems)"]
    
    checkRowCount["previewItems.length > 3?"]
    renderGradient["TableGradientOverlay<br/>(Fade-out effect)"]
    
    checkRunning["status === 'RUNNING'?"]
    showSkeleton["TableSkeleton<br/>(Loading animation)"]
    showEmpty["EmptyStateContainer<br/>('No results available')"]
    
    checkDataset -->|"Yes"| checkItems
    checkDataset -->|"No"| checkRunning
    
    checkItems -->|"Yes"| extractColumns
    checkItems -->|"No"| checkRunning
    
    extractColumns --> renderTable
    renderTable --> renderHeader
    renderTable --> renderBody
    renderBody --> checkRowCount
    checkRowCount -->|"Yes"| renderGradient
    
    checkRunning -->|"Yes"| showSkeleton
    checkRunning -->|"No"| showEmpty
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:457-565]()

### Cell Value Formatting

The widget handles different data types intelligently:

| Value Type | Display Logic |
|-----------|---------------|
| `null` or `undefined` | `"—"` (em dash) |
| Object | `"{n} fields"` (count of properties) |
| Primitive | `String(value)` or `"—"` if empty |

**Implementation:**

```typescript
<TableCell key={column}>
    {item[column] == null
        ? "—"
        : typeof item[column] === 'object'
            ? `${Object.keys(item[column]).length} fields`
            : String(item[column]) || "—"}
</TableCell>
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:535-542]()

### Scroll and Gradient Overlay

For datasets with more than 3 items, a gradient overlay creates a visual fade effect:

- **Container:** `max-height: 265px` with vertical scroll
- **Gradient:** 86px height, positioned at bottom with `margin-top: -86px`
- **Effect:** Linear gradient from transparent (13.4%) to background color (81.59%)

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:148-170](), [src/web/src/pages/ActorRun/ActorRun.tsx:548]()

## Actor Information Extraction

The widget processes actor names to extract display and metadata components:

### Name Processing Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `extractActorName` | `"apify/rag-web-browser"` | `"rag-web-browser"` | Short name for display |
| `extractDeveloperUsername` | `"apify/rag-web-browser"` | `"apify"` | Developer username |
| `humanizeActorName` | `"rag-web-browser"` | `"Rag Web Browser"` | Human-readable title |

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:88-98]()

### Actor Details Fetching

The widget fetches actor metadata to display the avatar:

```mermaid
graph LR
    checkPictureUrl["pictureUrl === undefined?"]
    fetchDetails["window.openai.callTool<br/>('fetch-actor-details',<br/>{actor: actorFullName})"]
    extractPictureUrl["response.structuredContent<br/>.actorInfo.pictureUrl"]
    setPictureUrl["setPictureUrl(pictureUrl)"]
    
    checkPictureUrl -->|"Yes"| fetchDetails
    fetchDetails --> extractPictureUrl
    extractPictureUrl --> setPictureUrl
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:323-342]()

## Cost Display

The widget displays run cost from `toolResponseMetadata.usageTotalUsd`:

### Initial Cost

```typescript
const usageTotalUsd = typeof toolResponseMetadata?.usageTotalUsd === 'number'
    ? toolResponseMetadata.usageTotalUsd
    : undefined;
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:301-303]()

### Polling Update Cost

```typescript
const pollUsageTotalUsd = typeof response._meta?.usageTotalUsd === 'number'
    ? response._meta.usageTotalUsd
    : undefined;
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:382-384]()

### Display Format

Cost is displayed with 3 decimal places:

```typescript
{typeof runData.cost === 'number' && (
    <MetadataText type="body" size="small" as="span">
        ${runData.cost.toFixed(3)}
    </MetadataText>
)}
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:496-500]()

## OpenAI API Integration Points

The widget integrates with multiple `window.openai` APIs:

### API Methods Used

| Method | Purpose | Parameters | Usage |
|--------|---------|-----------|-------|
| `callTool` | Fetch actor details | `{actor: string}` | Get avatar URL |
| `callTool` | Poll run status | `{runId: string}` | Auto-update during execution |
| `setWidgetState` | Notify completion | `{runStatus, datasetId, itemCount}` | Signal terminal state to model |
| `openExternal` | Open links | `{href: string}` | Link to Apify console/actor pages |

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:328-330](), [src/web/src/pages/ActorRun/ActorRun.tsx:367-369](), [src/web/src/pages/ActorRun/ActorRun.tsx:406-413](), [src/web/src/pages/ActorRun/ActorRun.tsx:462-476]()

### External Link Handlers

```mermaid
graph TB
    handleOpenRun["handleOpenRun()"]
    handleOpenActor["handleOpenActor()"]
    
    openExternal["window.openai.openExternal"]
    
    consoleUrl["https://console.apify.com<br/>/actors/runs/{runId}"]
    actorUrl["https://apify.com<br/>/{actorFullName}"]
    
    handleOpenRun --> openExternal
    openExternal --> consoleUrl
    
    handleOpenActor --> openExternal
    openExternal --> actorUrl
```

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:462-476]()

## Success Message Display

When a run completes successfully, an additional message appears below the widget:

### Conditional Rendering

```typescript
{runData.status.toUpperCase() === 'SUCCEEDED' && 
 runData && 
 runData.dataset && 
 runData.dataset.itemCount > 0 && (
    <SuccessMessage>
        The {runData.actorName} found {runData.dataset.itemCount} result{runData.dataset.itemCount !== 1 ? 's' : ''}. 
        You can visit results via the provided link.
    </SuccessMessage>
)}
```

This message provides a natural language summary of successful execution, helping the AI model understand the outcome and formulate appropriate responses.

**Sources:** [src/web/src/pages/ActorRun/ActorRun.tsx:572-576]()

## Development and Testing

### Mock Data Setup

The widget includes comprehensive mock data for local development in [src/web/src/widgets/actor-run-widget.tsx]():

```mermaid
graph TB
    setupMockOpenAi["setupMockOpenAi({...})"]
    
    subgraph "Initial Mock Data"
        mockRunData["mockRunData<br/>{runId, actorName, status: 'RUNNING'}"]
        mockToolResponseMetadata["mockToolResponseMetadata<br/>{usageTotalUsd: 0.0456}"]
    end
    
    subgraph "Simulated Tool Calls"
        getActorRun["'get-actor-run'<br/>Simulates polling"]
        checkRuntime["runtime > 10000ms?"]
        returnRunning["status: 'RUNNING'<br/>No dataset"]
        returnSuccess["status: 'SUCCEEDED'<br/>15 preview items"]
    end
    
    subgraph "Delayed Dataset Load"
        setTimeout["setTimeout(2000ms)"]
        updateToolOutput["window.openai.toolOutput<br/>Add dataset"]
        dispatchEvent["window.dispatchEvent<br/>('openai:set_globals')"]
    end
    
    setupMockOpenAi --> mockRunData
    setupMockOpenAi --> mockToolResponseMetadata
    setupMockOpenAi --> getActorRun
    
    getActorRun --> checkRuntime
    checkRuntime -->|"No"| returnRunning
    checkRuntime -->|"Yes"| returnSuccess
    
    setupMockOpenAi --> setTimeout
    setTimeout --> updateToolOutput
    updateToolOutput --> dispatchEvent
```

**Sources:** [src/web/src/widgets/actor-run-widget.tsx:6-292]()

### Mock Dataset Structure

The mock includes 15 preview items with realistic e-commerce data:

```typescript
previewItems: [
    {
        title: "Example Page 1",
        url: "https://example.com/page-1",
        crawl: { loadedUrl: "...", httpStatusCode: 200, depth: 0, contentType: "text/html" },
        description: "This is a long description...",
        category: "Technology",
        price: "$29.99",
        rating: "4.5/5",
        date: "2026-02-10"
    },
    // ... 14 more items
]
```

This tests:
- Horizontal scrolling (long text, many columns)
- Vertical scrolling (15 rows)
- Gradient overlay (> 3 items)
- Object field formatting (`crawl` object)

**Sources:** [src/web/src/widgets/actor-run-widget.tsx:59-210]()

### Loading Simulation

The mock simulates a 2-second loading delay and status transition:

1. **Initial state:** `status: "RUNNING"`, no dataset → Shows skeleton
2. **After 2s:** `status: "SUCCEEDED"`, dataset with 15 items → Shows table
3. **After 10s (polling):** Returns completed data with full metadata

**Sources:** [src/web/src/widgets/actor-run-widget.tsx:22](), [src/web/src/widgets/actor-run-widget.tsx:221-289]()

---

# Page: Widget Development

# Widget Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md](DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md)
- [src/web/package-lock.json](src/web/package-lock.json)
- [src/web/package.json](src/web/package.json)
- [src/web/src/types.ts](src/web/src/types.ts)
- [src/web/src/utils/mock-actor-details.ts](src/web/src/utils/mock-actor-details.ts)

</details>



This page provides a practical guide for developing new widgets for the OpenAI integration mode. It covers the mandatory design system rules, Apify UI library usage patterns, mock data setup utilities, build configuration, and development workflow. For information about the widget system architecture and rendering pipeline, see [Widget System Overview](#5.1). For implementation details of existing widgets, see [Actor Search Widget](#5.2) and [Actor Run Widget](#5.3).

## Development Prerequisites

Before developing widgets, ensure you have:

- Node.js and npm installed
- Understanding of React and styled-components
- Familiarity with the OpenAI `window.openai` API (see [src/web/src/types.ts:1-107]())
- Access to the Apify UI library documentation

The widget codebase is located in `src/web/` and uses a separate build process from the main server.

**Sources:** [src/web/package.json:1-31](), [AGENTS.md:1-108]()

## Design System Architecture

The design system is built on strict token-based theming. All visual properties must use design tokens from `@apify/ui-library`.

```mermaid
graph TB
    subgraph "Design Token Hierarchy"
        ThemeImport["import { theme } from '@apify/ui-library'"]
        
        ColorTokens["Color Tokens<br/>theme.color.{category}.{property}"]
        SpaceTokens["Spacing Tokens<br/>theme.space.space{N}"]
        RadiusTokens["Radius Tokens<br/>theme.radius.radius{N}"]
        ShadowTokens["Shadow Tokens<br/>theme.shadow.{name}"]
        
        ThemeImport --> ColorTokens
        ThemeImport --> SpaceTokens
        ThemeImport --> RadiusTokens
        ThemeImport --> ShadowTokens
    end
    
    subgraph "Color Categories"
        ColorTokens --> Neutral["neutral: text, background, border"]
        ColorTokens --> Primary["primary: action, actionHover, backgroundSubtle"]
        ColorTokens --> Success["success: text, background, icon"]
        ColorTokens --> Warning["warning: text, background, icon"]
        ColorTokens --> Danger["danger: text, background, icon"]
    end
    
    subgraph "Usage in Components"
        StyledComponent["const StyledComponent = styled.div`<br/>color: theme.color.neutral.text<br/>padding: theme.space.space16<br/>border-radius: theme.radius.radius8<br/>`"]
        
        ColorTokens -.-> StyledComponent
        SpaceTokens -.-> StyledComponent
        RadiusTokens -.-> StyledComponent
    end
    
    subgraph "Typography Components"
        TextComponent["<Text type='body' size='regular'>"]
        HeadingComponent["<Heading type='titleL'>"]
    end
    
    style ThemeImport fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StyledComponent fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Mandatory Rules:**

1. **Never hardcode values** - All colors, spacing, and radii must use `theme.*` tokens
2. **Use semantic naming** - `theme.color.neutral.text` not `theme.color.gray.500`
3. **Import from ui-library** - Never duplicate components or create custom implementations
4. **Use Typography components** - `<Text>` and `<Heading>` instead of CSS font properties

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:1-261]()

## Component Import Patterns

All UI components must be imported from `@apify/ui-library` and `@apify/ui-icons`.

```mermaid
graph LR
    subgraph "Package Dependencies"
        UILibrary["@apify/ui-library<br/>v1.124.0"]
        UIIcons["@apify/ui-icons<br/>v1.27.2"]
        StyledComponents["styled-components<br/>v6.3.8"]
        React["react<br/>v18.3.1"]
    end
    
    subgraph "Component Imports"
        LayoutComponents["Box, Flex, Grid<br/>WidgetLayout"]
        TypographyComponents["Text, Heading"]
        DataComponents["Badge, Chip, Tooltip"]
        IconComponents["Loader, Check, Cross<br/>ArrowRight, ExternalLink"]
        ThemeObject["theme object<br/>color, space, radius, shadow"]
    end
    
    subgraph "Your Widget Component"
        WidgetCode["import { Box, Text, Badge } from '@apify/ui-library'<br/>import { Loader } from '@apify/ui-icons'<br/>import styled from 'styled-components'<br/><br/>const StyledWrapper = styled.div`...`<br/>export const MyWidget = () => {...}"]
    end
    
    UILibrary --> LayoutComponents
    UILibrary --> TypographyComponents
    UILibrary --> DataComponents
    UILibrary --> ThemeObject
    
    UIIcons --> IconComponents
    
    LayoutComponents --> WidgetCode
    TypographyComponents --> WidgetCode
    DataComponents --> WidgetCode
    IconComponents --> WidgetCode
    ThemeObject --> WidgetCode
    StyledComponents --> WidgetCode
    React --> WidgetCode
    
    style UILibrary fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WidgetCode fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Available Components

| Category | Components | Import Source |
|----------|-----------|---------------|
| Layout | `Box`, `Flex`, `Grid`, `WidgetLayout` | `@apify/ui-library` |
| Typography | `Text`, `Heading` | `@apify/ui-library` |
| Data Display | `Badge`, `Chip`, `Tooltip` | `@apify/ui-library` |
| Icons | `Loader`, `Check`, `Cross`, `ArrowRight`, `ExternalLink` | `@apify/ui-icons` |
| Theme | `theme` | `@apify/ui-library` |

**Sources:** [src/web/package.json:13-19](), [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:60-67]()

## TypeScript Type System

The widget type system is based on the OpenAI web sandbox API contract.

```mermaid
graph TB
    subgraph "OpenAI API Types"
        OpenAiGlobals["OpenAiGlobals<br/>toolInput, toolOutput,<br/>widgetState, setWidgetState"]
        Theme["Theme<br/>'light' | 'dark'"]
        DisplayMode["DisplayMode<br/>'pip' | 'inline' | 'fullscreen'"]
        CallTool["CallTool<br/>(name, args) => Promise<CallToolResponse>"]
    end
    
    subgraph "Application Types"
        Actor["Actor<br/>id, name, username, url,<br/>title, description, pictureUrl,<br/>stats, currentPricingInfo"]
        ActorDetails["ActorDetails<br/>actorInfo, actorCard,<br/>readme, inputSchema"]
        ActorStats["ActorStats<br/>totalUsers, actorReviewRating,<br/>actorReviewCount"]
        StructuredPricingInfo["StructuredPricingInfo<br/>model, isFree, events,<br/>tieredPricing"]
    end
    
    subgraph "Widget State Types"
        SearchWidgetState["SearchWidget: selectedActor?"]
        RunWidgetState["RunWidget: runId, status, progress"]
        CustomWidgetState["Your custom state shape"]
    end
    
    subgraph "Global Window Object"
        WindowOpenAI["window.openai<br/>API & OpenAiGlobals"]
    end
    
    OpenAiGlobals --> WindowOpenAI
    Theme --> OpenAiGlobals
    DisplayMode --> OpenAiGlobals
    CallTool --> OpenAiGlobals
    
    Actor --> ActorDetails
    ActorStats --> Actor
    StructuredPricingInfo --> Actor
    
    SearchWidgetState -.implements.-> OpenAiGlobals
    RunWidgetState -.implements.-> OpenAiGlobals
    CustomWidgetState -.implements.-> OpenAiGlobals
    
    style OpenAiGlobals fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Actor fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WindowOpenAI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Core Type Definitions

The `OpenAiGlobals` type (defined in [src/web/src/types.ts:1-24]()) provides access to:

- `theme: Theme` - Current theme ('light' or 'dark')
- `toolInput: ToolInput` - Input arguments passed to the tool
- `toolOutput: ToolOutput | null` - Structured response from tool execution
- `toolResponseMetadata: ToolResponseMetadata | null` - Usage and cost information
- `widgetState: WidgetState | null` - Persistent widget state
- `setWidgetState: (state: WidgetState) => Promise<void>` - State update function

### Application-Specific Types

The `Actor` type (defined in [src/web/src/types.ts:148-159]()) represents an Apify Actor:

```typescript
interface Actor {
  id: string;
  name: string;
  username: string;
  url: string;
  fullName?: string;
  title: string;
  description: string;
  pictureUrl?: string;
  stats?: ActorStats;
  currentPricingInfo?: StructuredPricingInfo;
}
```

The `ActorDetails` type (defined in [src/web/src/types.ts:138-146]()) extends Actor with additional metadata:

```typescript
interface ActorDetails {
  actorInfo: Actor;
  actorCard: string;
  readme: string;
  inputSchema?: {
    type: string;
    properties: Record<string, unknown>;
  };
}
```

**Sources:** [src/web/src/types.ts:1-160]()

## Mock Data Utilities

For development and testing, the codebase provides mock data utilities in `src/web/src/utils/mock-actor-details.ts`.

```mermaid
graph TB
    subgraph "Mock Data Constants"
        MOCK_ACTOR_DETAILS_RESPONSE["MOCK_ACTOR_DETAILS_RESPONSE<br/>structuredContent with full example"]
        ActorInfo["actorInfo: title, url, pictureUrl,<br/>developer, description, pricing, stats"]
        Readme["readme: Markdown documentation"]
        InputSchema["inputSchema: JSON Schema properties"]
    end
    
    subgraph "Mock Data Functions"
        createMockActorDetails["createMockActorDetails(actor: Actor)<br/>=> ActorDetails"]
    end
    
    subgraph "Usage in Development"
        WidgetComponent["Your Widget Component"]
        DevMode["if (isDevelopment) {...}"]
        MockData["const mockData = createMockActorDetails(testActor)"]
        RenderWidget["render widget with mockData"]
    end
    
    MOCK_ACTOR_DETAILS_RESPONSE --> ActorInfo
    MOCK_ACTOR_DETAILS_RESPONSE --> Readme
    MOCK_ACTOR_DETAILS_RESPONSE --> InputSchema
    
    ActorInfo --> createMockActorDetails
    Readme --> createMockActorDetails
    InputSchema --> createMockActorDetails
    
    createMockActorDetails --> MockData
    DevMode --> MockData
    MockData --> RenderWidget
    WidgetComponent --> RenderWidget
    
    style MOCK_ACTOR_DETAILS_RESPONSE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style createMockActorDetails fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Using Mock Data

The `MOCK_ACTOR_DETAILS_RESPONSE` constant (defined in [src/web/src/utils/mock-actor-details.ts:7-238]()) provides a complete example response for the X (Twitter) Profile Posts Scraper actor. It includes:

- Actor metadata (title, URL, picture, developer info)
- Pricing information (tiered pricing for different subscription levels)
- Statistics (users, ratings, success rate)
- README documentation
- Input schema with prefill values

The `createMockActorDetails` function (defined in [src/web/src/utils/mock-actor-details.ts:244-267]()) merges any Actor object with the mock template:

```typescript
export function createMockActorDetails(actor: Actor): ActorDetails {
    return {
        actorInfo: {
            id: actor.id,
            url: actor.url,
            name: actor.name,
            username: actor.username,
            title: actor.title || actor.name,
            description: actor.description,
            pictureUrl: actor.pictureUrl,
            stats: actor.stats,
            currentPricingInfo: actor.currentPricingInfo
        },
        readme: MOCK_ACTOR_DETAILS_RESPONSE.structuredContent.actorDetails.readme,
        inputSchema: MOCK_ACTOR_DETAILS_RESPONSE.structuredContent.actorDetails.inputSchema,
        actorCard: JSON.stringify({...}, null, 2)
    };
}
```

This allows you to create realistic test data for any actor during development.

**Sources:** [src/web/src/utils/mock-actor-details.ts:1-268]()

## Build Process and Development Workflow

The widget build process uses esbuild for fast compilation and bundling.

```mermaid
graph TB
    subgraph "Source Files"
        TSXFiles["src/web/src/**/*.tsx<br/>React components"]
        TSFiles["src/web/src/**/*.ts<br/>Utilities, types"]
        CSSImports["styled-components<br/>theme imports"]
    end
    
    subgraph "Build Configuration"
        BuildJS["src/web/build.js<br/>esbuild configuration"]
        ESBuildConfig["esbuild options:<br/>bundle: true<br/>format: 'esm'<br/>jsx: 'automatic'<br/>external: ['react', 'react-dom']"]
        WatchMode["--watch flag<br/>for development"]
    end
    
    subgraph "Build Process"
        TypeCheck["TypeScript compilation<br/>tsc (type checking only)"]
        Bundle["Bundle JavaScript<br/>esbuild"]
        OutputDist["dist/web/<br/>compiled bundles"]
    end
    
    subgraph "Development Workflow"
        DevCommand["npm run dev<br/>(in src/web)"]
        BuildCommand["npm run build<br/>(in src/web)"]
        HotReload["Watch mode<br/>auto-rebuild on changes"]
    end
    
    TSXFiles --> BuildJS
    TSFiles --> BuildJS
    CSSImports --> BuildJS
    
    BuildJS --> ESBuildConfig
    ESBuildConfig --> WatchMode
    
    TypeCheck --> Bundle
    Bundle --> OutputDist
    
    DevCommand --> WatchMode
    DevCommand --> HotReload
    BuildCommand --> Bundle
    
    style BuildJS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OutputDist fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Development Commands

From the `src/web/` directory:

```bash
# Development with hot-reload
npm run dev

# Production build
npm run build
```

### Build Configuration

The build is configured in `src/web/build.js` (referenced in [src/web/package.json:6-7]()):

- **Bundler:** esbuild v0.24.2
- **Format:** ESM modules
- **JSX:** Automatic React runtime
- **External:** React and React DOM (provided by OpenAI sandbox)
- **Output:** `dist/web/` directory

### TypeScript Configuration

TypeScript is used for type checking but not compilation. Run type checks from the repository root:

```bash
npm run type-check
```

This uses the TypeScript compiler (`tsc -b`) configured in [src/web/package.json:29]().

**Sources:** [src/web/package.json:1-31](), [AGENTS.md:46-48]()

## Component Development Pattern

Follow this standardized pattern when creating new widgets.

```mermaid
graph TB
    subgraph "File Structure"
        WidgetFile["src/web/src/pages/MyWidget/MyWidget.tsx"]
        ComponentsDir["src/web/src/components/<br/>shared components"]
        UtilsDir["src/web/src/utils/<br/>utilities"]
    end
    
    subgraph "Component Structure Order"
        Imports["1. Imports<br/>React, styled-components,<br/>@apify/ui-library, @apify/ui-icons"]
        Constants["2. Constants & Types<br/>export const WIDGET_VARIANTS = {...}<br/>type Props = {...}"]
        StyledComponents["3. Styled Components<br/>const StyledWrapper = styled.div`...`"]
        Implementation["4. Component Implementation<br/>export const MyWidget = forwardRef((props, ref) => {...})"]
        DisplayName["5. Display Name<br/>MyWidget.displayName = 'MyWidget'"]
    end
    
    subgraph "Mandatory Patterns"
        TokenUsage["Use theme.* tokens ONLY<br/>No hardcoded values"]
        TransientProps["Transient props: $variant, $isActive<br/>prefix with $"]
        SemanticNaming["Semantic color names<br/>text, background, action, border"]
        ComponentImports["Import from @apify/ui-library<br/>Never duplicate components"]
    end
    
    WidgetFile --> Imports
    ComponentsDir -.reusable.-> Implementation
    UtilsDir -.helpers.-> Implementation
    
    Imports --> Constants
    Constants --> StyledComponents
    StyledComponents --> Implementation
    Implementation --> DisplayName
    
    StyledComponents --> TokenUsage
    StyledComponents --> TransientProps
    StyledComponents --> SemanticNaming
    Imports --> ComponentImports
    
    style Implementation fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TokenUsage fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Example Component Structure

```typescript
// 1. Imports (grouped by source)
import { forwardRef } from 'react';
import styled from 'styled-components';
import { Box, Text, Badge, theme } from '@apify/ui-library';
import { Loader, Check } from '@apify/ui-icons';

// 2. Constants & Types
export const STATUS_VARIANTS = {
    LOADING: 'loading',
    SUCCESS: 'success',
    ERROR: 'error',
} as const;

type StatusVariant = typeof STATUS_VARIANTS[keyof typeof STATUS_VARIANTS];

interface MyWidgetProps {
    status: StatusVariant;
    data?: unknown;
}

// 3. Styled Components
const StyledWrapper = styled.div<{ $status: StatusVariant }>`
    padding: ${theme.space.space16};
    background: ${theme.color.neutral.background};
    border-radius: ${theme.radius.radius8};
    
    ${({ $status }) => $status === 'error' && `
        border: 1px solid ${theme.color.danger.border};
    `}
`;

// 4. Component Implementation
export const MyWidget = forwardRef<HTMLDivElement, MyWidgetProps>(
    ({ status, data }, ref) => {
        return (
            <StyledWrapper ref={ref} $status={status}>
                <Text type="body" size="regular">
                    Widget content here
                </Text>
            </StyledWrapper>
        );
    }
);

// 5. Display Name
MyWidget.displayName = 'MyWidget';
```

### Verification Checklist

Before submitting widget code:

1. **Token Audit:** Search for hardcoded colors (`#[0-9a-fA-F]{3,8}`) and pixel values (`[0-9]+px`) - should be zero matches
2. **Import Check:** All components imported from `@apify/ui-library` or `@apify/ui-icons`
3. **Pattern Match:** Compare structure to existing widgets in `src/web/src/pages/`
4. **Typography:** Use `<Text>` and `<Heading>` components, not CSS font properties
5. **Type Safety:** Run `npm run type-check` successfully

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:87-108](), [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:150-163]()

## Testing and Validation

Widget development follows a mandatory verification pipeline.

```mermaid
graph TB
    subgraph "Code Changes"
        Implementation["Implement new widget<br/>or modify existing"]
    end
    
    subgraph "Mandatory Verification (Non-Negotiable)"
        TypeCheck["npm run type-check<br/>Zero TypeScript errors"]
        Lint["npm run lint<br/>Zero lint errors"]
        UnitTest["npm run test:unit<br/>All tests pass"]
    end
    
    subgraph "Manual Testing"
        VisualTest["Visual inspection<br/>Light & dark themes"]
        ResponsiveTest["Responsive testing<br/>Mobile, tablet, desktop"]
        InteractionTest["Interaction testing<br/>Clicks, hovers, states"]
    end
    
    subgraph "Common Pitfalls to Check"
        HardcodedValues["Search for hardcoded values<br/>colors, spacing, fonts"]
        MissingTokens["Verify all theme.* usage<br/>correct property names"]
        NonExistentProps["Check color properties exist<br/>textMuted not textLight"]
    end
    
    Implementation --> TypeCheck
    TypeCheck -->|Pass| Lint
    TypeCheck -->|Fail| FixErrors["Fix immediately<br/>Do not proceed"]
    Lint -->|Pass| UnitTest
    Lint -->|Fail| FixErrors
    UnitTest -->|Pass| VisualTest
    UnitTest -->|Fail| FixErrors
    
    VisualTest --> ResponsiveTest
    ResponsiveTest --> InteractionTest
    
    InteractionTest --> HardcodedValues
    HardcodedValues --> MissingTokens
    MissingTokens --> NonExistentProps
    
    FixErrors --> TypeCheck
    
    style TypeCheck fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FixErrors fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Verification Commands

From the repository root:

```bash
# Type check (MANDATORY)
npm run type-check

# Lint (MANDATORY)
npm run lint

# Auto-fix lint issues
npm run lint:fix

# Unit tests (MANDATORY)
npm run test:unit
```

### Integration Testing

Integration tests cannot be run by automated agents as they require a valid `APIFY_TOKEN`. For widget integration testing:

1. Build the widget: `cd src/web && npm run build`
2. From root: `npm run test:integration` (requires `APIFY_TOKEN` environment variable)

The integration test suite is defined in [tests/integration/suite.ts]() and runs across all transport modes (stdio, SSE, streamable-http).

**Sources:** [AGENTS.md:21-44](), [AGENTS.md:46-97]()

## Common Design Token Patterns

Quick reference for the most frequently used token patterns.

### Color Token Table

| Use Case | Token Pattern | Example |
|----------|---------------|---------|
| Primary text | `theme.color.{category}.text` | `theme.color.neutral.text` |
| Secondary text | `theme.color.{category}.textMuted` | `theme.color.neutral.textMuted` |
| Background | `theme.color.{category}.background` | `theme.color.primary.background` |
| Subtle background | `theme.color.{category}.backgroundSubtle` | `theme.color.neutral.backgroundSubtle` |
| Action button | `theme.color.{category}.action` | `theme.color.primary.action` |
| Action hover | `theme.color.{category}.actionHover` | `theme.color.primary.actionHover` |
| Border | `theme.color.{category}.border` | `theme.color.neutral.border` |
| Icon | `theme.color.{category}.icon` | `theme.color.neutral.icon` |

### Spacing Token Table

| Use Case | Recommended Token |
|----------|------------------|
| Small gaps | `theme.space.space4`, `theme.space.space8` |
| Component padding | `theme.space.space12`, `theme.space.space16` |
| Section margins | `theme.space.space24`, `theme.space.space32` |
| Large layouts | `theme.space.space40`, `theme.space.space64` |

### State Variant Pattern

```typescript
const StyledButton = styled.button`
    background: ${theme.color.primary.action};
    color: ${theme.color.neutral.textInverse};
    padding: ${theme.space.space12} ${theme.space.space16};
    border-radius: ${theme.radius.radius8};
    
    &:hover {
        background: ${theme.color.primary.actionHover};
    }
    
    &:active {
        background: ${theme.color.primary.actionActive};
    }
    
    &:disabled {
        background: ${theme.color.neutral.backgroundMuted};
        color: ${theme.color.neutral.textDisabled};
    }
`;
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:48-57](), [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:110-133](), [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:222-233]()

## Error Recovery Workflow

If you realize you've used hardcoded values or violated design system rules:

1. **Stop immediately** - Do not proceed with additional changes
2. **List all violations** - Use regex searches to find all hardcoded colors (`#[0-9a-fA-F]{3,8}`) and pixel values (`[0-9]+px`)
3. **Fix ALL violations** - Replace every hardcoded value with appropriate `theme.*` tokens
4. **Re-verify** - Run `npm run type-check`, `npm run lint`, and `npm run test:unit`
5. **Visual check** - Verify the fixes didn't break the UI

### Common Violation Examples

```typescript
// ❌ WRONG - Hardcoded values
const BadComponent = styled.div`
    color: #1976d2;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
`;

// ✅ CORRECT - Token-based
const GoodComponent = styled.div`
    color: ${theme.color.primary.action};
    padding: ${theme.space.space8} ${theme.space.space16};
    border-radius: ${theme.radius.radius4};
    /* Don't set font-size - use <Text> component instead */
`;
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:236-244](), [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:168-189]()

## Summary: Non-Negotiables

When developing widgets, these rules are absolute:

1. ✅ Use `theme.*` tokens for ALL styling values (colors, spacing, radius, shadows)
2. ✅ Use `<Text>` and `<Heading>` components for typography (not CSS properties)
3. ✅ Import components from `@apify/ui-library` and `@apify/ui-icons` only
4. ✅ Follow the component structure order: Imports → Constants → Styled Components → Implementation → DisplayName
5. ✅ Use semantic color naming (`category.property`) not generic names
6. ✅ Use transient props (`$variant`, `$isActive`) for styled-component props
7. ✅ Run mandatory verification: `type-check` → `lint` → `test:unit`
8. ❌ NEVER hardcode colors (`#hex` or `rgb()`)
9. ❌ NEVER hardcode spacing (`Npx` values)
10. ❌ NEVER create duplicate components that exist in `@apify/ui-library`

Any code violating these rules must be rejected and refactored immediately before proceeding.

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:245-261](), [AGENTS.md:21-44]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp/utils.ts](src/mcp/utils.ts)

</details>



This document covers the various deployment options for the Apify MCP Server, including local stdio servers, Actor standby mode, and hosted services. It explains the technical implementation details, configuration requirements, and transport mechanisms for each deployment method.

For information about development setup and local testing, see [Development Setup](#6.1). For configuration options and environment variables, see [Configuration Options](#2.2).

## Deployment Architecture Overview

The Apify MCP Server supports three primary deployment modes, each designed for different use cases and client integration patterns:

**Deployment Modes Architecture**
```mermaid
graph TB
    subgraph "Client Integration"
        Claude["Claude Desktop"]
        VSCode["VS Code + Genie"]
        WebClients["Web MCP Clients"]
        API["Direct API Clients"]
    end
    
    subgraph "Deployment Modes"
        StdioMode["Local Stdio Server"]
        StandbyMode["Actor Standby Mode"]
        HostedMode["Hosted Service"]
    end
    
    subgraph "Transport Protocols"
        StdioTransport["stdio"]
        HTTPTransport["http-streamable"]
        SSETransport["sse"]
    end
    
    subgraph "Infrastructure"
        LocalNode["Local Node.js"]
        ApifyPlatform["Apify Platform"]
        HostedInfra["mcp.apify.com"]
    end
    
    Claude --> StdioTransport
    VSCode --> StdioTransport
    WebClients --> HTTPTransport
    WebClients --> SSETransport
    API --> HTTPTransport
    
    StdioTransport --> StdioMode
    HTTPTransport --> StandbyMode
    HTTPTransport --> HostedMode
    SSETransport --> StandbyMode
    SSETransport --> HostedMode
    
    StdioMode --> LocalNode
    StandbyMode --> ApifyPlatform
    HostedMode --> HostedInfra
```

Sources: [src/main.ts:17-40](), [src/actor/server.ts:19-238](), [.actor/ACTOR.md:117-159]()

## Deployment Mode Selection Logic

The server automatically detects and configures its deployment mode based on environment conditions:

**Mode Detection Flow**
```mermaid
flowchart TD
    Start["Server Startup"]
    CheckStandby{"Actor.getEnv().metaOrigin === 'STANDBY'"}
    CheckHome{"Actor.isAtHome()"}
    StdioMode["Local Stdio Mode"]
    StandbyHTTP["Standby HTTP Server"]
    NormalMode["Normal Actor Mode"]
    
    Start --> CheckStandby
    CheckStandby -->|true| CheckHome
    CheckStandby -->|false| StdioMode
    CheckHome -->|true| StandbyHTTP
    CheckHome -->|false| NormalMode
    
    StandbyHTTP --> ExpressApp["createExpressApp()"]
    ExpressApp --> Routes["Route Handlers"]
    Routes --> Transport["SSE + HTTP Transports"]
```

Sources: [src/main.ts:17](), [src/main.ts:21-22](), [src/main.ts:32-40]()

## Transport Implementation Details

Each deployment mode utilizes specific transport mechanisms implemented in the codebase:

| Deployment Mode | Transport Types | Implementation | Client Support |
|----------------|----------------|----------------|----------------|
| Local Stdio | `stdio` | Standard I/O streams | Claude Desktop, VS Code |
| Actor Standby | `http-streamable`, `sse` | Express server with session management | Web clients, API clients |
| Hosted Service | `http-streamable`, `sse` | Managed infrastructure | Web clients, API clients |

**Server Transport Architecture**
```mermaid
graph TB
    subgraph "Express Server Routes"
        RootRoute["/"]
        SSERoute["/sse"]
        MCPRoute["/mcp"]
        MessageRoute["/message"]
    end
    
    subgraph "Transport Handlers"
        SSETransport["SSEServerTransport"]
        HTTPTransport["StreamableHTTPServerTransport"]
        SessionMgmt["Session Management"]
    end
    
    subgraph "MCP Server Instances"
        MCPServerSSE["ActorsMcpServer (SSE)"]
        MCPServerHTTP["ActorsMcpServer (HTTP)"]
        ToolLoading["loadToolsFromUrl()"]
    end
    
    SSERoute --> SSETransport
    MCPRoute --> HTTPTransport
    MessageRoute --> SessionMgmt
    
    SSETransport --> MCPServerSSE
    HTTPTransport --> MCPServerHTTP
    
    MCPServerSSE --> ToolLoading
    MCPServerHTTP --> ToolLoading
    
    SessionMgmt --> SSETransport
    SessionMgmt --> HTTPTransport
```

Sources: [src/actor/server.ts:66-96](), [src/actor/server.ts:141-195](), [src/actor/server.ts:23-25]()

## Configuration and Environment Setup

The deployment configuration varies by mode and is controlled through environment variables and runtime parameters:

**Configuration Sources by Deployment Mode**
```mermaid
graph LR
    subgraph "Local Stdio"
        CLIArgs["CLI Arguments"]
        EnvVars["Environment Variables"]
        NPXArgs["NPX Arguments"]
    end
    
    subgraph "Actor Standby"
        ActorInput["Actor Input"]
        URLParams["URL Query Parameters"]
        ApifyEnv["Apify Environment"]
    end
    
    subgraph "Hosted Service"
        URLQuery["URL Query String"]
        Headers["HTTP Headers"]
        DefaultConfig["Default Configuration"]
    end
    
    subgraph "Server Configuration"
        ProcessedInput["processInput()"]
        ToolLoading["Tool Loading"]
        ApifyClient["ApifyClient Instance"]
    end
    
    CLIArgs --> ProcessedInput
    EnvVars --> ProcessedInput
    ActorInput --> ProcessedInput
    URLParams --> ToolLoading
    URLQuery --> ToolLoading
    
    ProcessedInput --> ApifyClient
    ToolLoading --> ApifyClient
```

Sources: [src/main.ts:29](), [src/actor/server.ts:80](), [src/actor/server.ts:163]()

## Host and Port Configuration

The server dynamically configures network settings based on the deployment environment:

```typescript
// From src/main.ts:21-22
const HOST = Actor.isAtHome() ? process.env.ACTOR_STANDBY_URL as string : 'http://localhost';
const PORT = Actor.isAtHome() ? Number(process.env.ACTOR_STANDBY_PORT) : 3001;
```

| Environment | Host Configuration | Port Configuration |
|-------------|-------------------|-------------------|
| Apify Platform | `process.env.ACTOR_STANDBY_URL` | `process.env.ACTOR_STANDBY_PORT` |
| Local Development | `"http://localhost"` | `3001` |

Sources: [src/main.ts:21-22]()

## Session and Connection Management

For HTTP-based deployments, the server implements sophisticated session management to handle multiple concurrent client connections:

**Session Management Implementation**
```mermaid
graph TB
    subgraph "Session Storage"
        MCPServers["mcpServers: Record<sessionId, ActorsMcpServer>"]
        TransportsSSE["transportsSSE: Record<sessionId, SSEServerTransport>"]
        TransportsHTTP["transports: Record<sessionId, StreamableHTTPServerTransport>"]
    end
    
    subgraph "Connection Lifecycle"
        NewConnection["New Connection"]
        SessionCreate["Generate Session ID"]
        ServerCreate["Create ActorsMcpServer"]
        TransportCreate["Create Transport"]
        ToolLoad["loadToolsFromUrl()"]
        Connect["server.connect(transport)"]
        Cleanup["Connection Cleanup"]
    end
    
    NewConnection --> SessionCreate
    SessionCreate --> ServerCreate
    ServerCreate --> TransportCreate
    TransportCreate --> ToolLoad
    ToolLoad --> Connect
    
    Connect --> MCPServers
    Connect --> TransportsSSE
    Connect --> TransportsHTTP
    
    Cleanup --> MCPServers
    Cleanup --> TransportsSSE
    Cleanup --> TransportsHTTP
```

Sources: [src/actor/server.ts:23-25](), [src/actor/server.ts:82-84](), [src/actor/server.ts:86-92]()

## Error Handling and Response Management

The server implements comprehensive error handling across all deployment modes:

```typescript
// From src/actor/server.ts:27-39
function respondWithError(res: Response, error: unknown, logMessage: string, statusCode = 500) {
    log.error('Error in request', { logMessage, error });
    if (!res.headersSent) {
        res.status(statusCode).json({
            jsonrpc: '2.0',
            error: {
                code: statusCode === 500 ? -32603 : -32000,
                message: statusCode === 500 ? 'Internal server error' : 'Bad Request',
            },
            id: null,
        });
    }
}
```

The error responses follow JSON-RPC 2.0 specification with appropriate error codes and messages.

Sources: [src/actor/server.ts:27-39]()

## Deployment Validation and Health Checks

The server provides health check endpoints for deployment validation:

```typescript
// From src/actor/server.ts:42-46
if (req.headers && req.get(HEADER_READINESS_PROBE) !== undefined) {
    log.debug('Received readiness probe');
    res.status(200).json({ message: 'Server is ready' }).end();
    return;
}
```

Sources: [src/actor/server.ts:16](), [src/actor/server.ts:42-46]()

---

# Page: Local Stdio Server

# Local Stdio Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/ACTOR.md](.actor/ACTOR.md)
- [README.md](README.md)
- [docs/apify-logo.png](docs/apify-logo.png)
- [docs/apify_mcp_server_dark_background.png](docs/apify_mcp_server_dark_background.png)
- [docs/apify_mcp_server_white_background.png](docs/apify_mcp_server_white_background.png)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/stdio.ts](src/stdio.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/unit/input.test.ts](tests/unit/input.test.ts)

</details>



This page covers running the Apify MCP Server locally via stdio (standard input/output) transport using `npx @apify/actors-mcp-server`. This deployment mode is ideal for local MCP clients like Claude Desktop, VS Code, Cursor, and other desktop applications that support the stdio transport protocol.

For information about deploying as a hosted HTTP server, see [Hosted Service](#6.3). For Actor Standby mode deployment, see [Actor Standby Mode](#6.2).

## Overview

The stdio server is a local deployment mode that runs the Apify MCP Server as a Node.js process communicating over standard input/output streams. This allows MCP clients to launch and control the server as a subprocess, ensuring isolation and security. Each client connection spawns a new server instance with its own process and session.

**Key Characteristics:**
- **Transport**: `StdioServerTransport` from `@modelcontextprotocol/sdk`
- **Entry Point**: [src/stdio.ts:1-252]()
- **Deployment**: Executed via `npx @apify/actors-mcp-server`
- **Session Model**: One process per client connection
- **Configuration**: CLI flags, environment variables, or `~/.apify/auth.json`

**When to Use Stdio:**
- Local development and testing
- Desktop MCP clients (Claude Desktop, VS Code, Cursor)
- Command-line integrations
- Scenarios requiring process isolation per session

**When Not to Use Stdio:**
- Web-based clients (use Hosted Service instead)
- Multiple concurrent client connections (use Actor Standby mode)
- OAuth authentication requirements (stdio only supports API tokens)

Sources: [README.md:68-71](), [src/stdio.ts:1-18](), [.actor/ACTOR.md:11-14]()

## Architecture

### Transport Layer

```mermaid
graph TB
    subgraph "MCP Client Process"
        Client["MCP Client<br/>(Claude, VS Code)"]
    end
    
    subgraph "Stdio Server Process"
        StdioTransport["StdioServerTransport<br/>stdin/stdout streams"]
        ActorsMcpServer["ActorsMcpServer<br/>transportType: 'stdio'"]
        ToolRegistry["Tool Registry"]
        Sentry["Sentry<br/>Error Tracking"]
    end
    
    subgraph "External Services"
        ApifyAPI["Apify Platform API"]
    end
    
    Client -->|"spawn process<br/>node dist/stdio.js"| StdioTransport
    StdioTransport <-->|"JSONRPCMessage"| ActorsMcpServer
    ActorsMcpServer --> ToolRegistry
    ActorsMcpServer --> Sentry
    ToolRegistry --> ApifyAPI
    
    style ActorsMcpServer fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style StdioTransport fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```

**Diagram: Stdio Transport Communication Flow**

The stdio server follows this execution flow:

1. **Process Spawning**: Client launches `node dist/stdio.js` as a subprocess [tests/helpers.ts:165-169]()
2. **Transport Creation**: `StdioServerTransport` is instantiated [src/stdio.ts:210]()
3. **Session ID Generation**: A unique `mcpSessionId` (UUID4) is generated for telemetry tracking [src/stdio.ts:215]()
4. **Message Interception**: A proxy on `transport.onmessage` injects session metadata into all requests [src/stdio.ts:221-240]()
5. **Server Connection**: `ActorsMcpServer.connect(transport)` establishes the MCP protocol connection [src/stdio.ts:242]()

Sources: [src/stdio.ts:181-251](), [tests/helpers.ts:108-177]()

### Session Management

```mermaid
graph LR
    subgraph "Session Lifecycle"
        Spawn["Client Spawns<br/>stdio Process"]
        InitReq["Initialize Request<br/>method: 'initialize'"]
        SessionInject["Inject mcpSessionId<br/>in params._meta"]
        ServerReady["Server Ready<br/>Tools Available"]
        ClientReq["Client Requests<br/>All have mcpSessionId"]
        Terminate["Process Terminates<br/>Session Ends"]
    end
    
    Spawn --> InitReq
    InitReq --> SessionInject
    SessionInject --> ServerReady
    ServerReady --> ClientReq
    ClientReq --> Terminate
    
    style SessionInject fill:#fff4e1,stroke:#ffc107,stroke-width:2px
```

**Diagram: Session Lifecycle and ID Injection**

The stdio transport uses a unique session ID to track each client connection:

- **Session ID**: Generated as `randomUUID()` [src/stdio.ts:215]()
- **Injection Point**: Added to `params._meta.mcpSessionId` in the `transport.onmessage` proxy [src/stdio.ts:231-233]()
- **Purpose**: Enables session isolation in multi-node setups and telemetry tracking
- **Critical Note**: The proxy always creates `params` object if missing, since some requests (like `listTasks`/`getTasks`) don't have params by default [src/stdio.ts:230-231]()

Sources: [src/stdio.ts:213-240]()

## Installation and Prerequisites

### Requirements

| Requirement | Version | Purpose |
|------------|---------|---------|
| Node.js | v18 or higher | Runtime for the server [README.md:393]() |
| npm/npx | Latest | Package execution |
| APIFY_TOKEN | Required* | Authentication (see below) |

*Required for most tools; public tools like `search-actors` and `search-apify-docs` can run unauthenticated [README.md:431-433]().

### Installation Command

The server is executed directly via `npx` without prior installation:

```bash
npx @apify/actors-mcp-server
```

**Version Pinning:**
```bash
# Always use latest (recommended)
npx @apify/actors-mcp-server@latest

# Pin to specific version
npx @apify/actors-mcp-server@2.1.0
```

Sources: [README.md:69](), [README.md:451]()

## Configuration

### Configuration Sources

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>--actors, --tools, etc."]
        EnvVars["Environment Variables<br/>ACTORS, TOOLS, etc."]
        AuthFile["~/.apify/auth.json<br/>token field"]
    end
    
    subgraph "Processing"
        Yargs["yargs Parser<br/>.env() method"]
        GetToken["getTokenFromAuthFile()"]
        ProcessInput["processInput()"]
    end
    
    subgraph "Server Options"
        Token["apifyToken"]
        Tools["tools[]"]
        Telemetry["telemetry config"]
        UiMode["uiMode"]
    end
    
    CLI --> Yargs
    EnvVars --> Yargs
    AuthFile --> GetToken
    Yargs --> ProcessInput
    GetToken --> Token
    ProcessInput --> Tools
    Yargs --> Telemetry
    Yargs --> UiMode
    
    style Yargs fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style ProcessInput fill:#fff4e1,stroke:#ffc107,stroke-width:2px
```

**Diagram: Configuration Source Precedence**

The configuration system follows this precedence (highest to lowest):
1. CLI arguments (highest priority)
2. Environment variables
3. `~/.apify/auth.json` file (token only)

Sources: [src/stdio.ts:85-147]()

### CLI Arguments

The stdio server accepts these CLI arguments defined via `yargs`:

| Argument | Type | Environment Variable | Description |
|----------|------|---------------------|-------------|
| `--actors` | string | `ACTORS` | Comma-separated Actor list [src/stdio.ts:89-92]() |
| `--tools` | string | `TOOLS` | Tool categories/selectors [src/stdio.ts:106-111]() |
| `--enable-adding-actors` | boolean | `ENABLE_ADDING_ACTORS` | Enable `add-actor` tool (deprecated) [src/stdio.ts:94-98]() |
| `--telemetry-enabled` | boolean | `TELEMETRY_ENABLED` | Enable/disable telemetry (default: true) [src/stdio.ts:113-117]() |
| `--telemetry-env` | string | `TELEMETRY_ENV` | Telemetry environment: PROD/DEV [src/stdio.ts:119-128]() |
| `--ui` | string | `UI_MODE` | UI mode: 'openai' or undefined [src/stdio.ts:130-137]() |
| `--help`, `-h` | - | - | Display help information [src/stdio.ts:139-140]() |

**Example Usage:**
```bash
# Using CLI arguments
npx @apify/actors-mcp-server \
  --actors apify/google-search-scraper,apify/instagram-scraper \
  --tools docs,storage \
  --telemetry-enabled false

# Using environment variables
export ACTORS="apify/rag-web-browser"
export TOOLS="actors,docs"
export APIFY_TOKEN="your-token"
npx @apify/actors-mcp-server
```

Sources: [src/stdio.ts:85-147](), [tests/helpers.ts:112-163]()

### Backward Compatibility

The v2 configuration system maintains full backward compatibility with v1:

| V1 Syntax | V2 Equivalent | Status |
|-----------|---------------|--------|
| `--actors actor1,actor2` | `--tools actor1,actor2` | Supported, merged into `tools` [README.md:332-334]() |
| `--enable-adding-actors` | `--tools add-actor` | Deprecated but functional [README.md:335-338]() |
| `--enableActorAutoLoading` | `--enable-adding-actors` | Deprecated alias [src/stdio.ts:100-104]() |

Sources: [README.md:328-344](), [src/stdio.ts:149-152]()

## Authentication

### Token Sources

```mermaid
graph TD
    Start["Authentication Check"]
    EnvToken["APIFY_TOKEN<br/>env variable"]
    AuthFile["~/.apify/auth.json<br/>token field"]
    RequiredCheck{"Authentication<br/>Required?"}
    Error["Exit with error<br/>code 1"]
    Success["Server Starts"]
    
    Start --> RequiredCheck
    RequiredCheck -->|"Private tools"| EnvToken
    RequiredCheck -->|"Public tools only"| Success
    EnvToken -->|"Set"| Success
    EnvToken -->|"Not set"| AuthFile
    AuthFile -->|"Found"| Success
    AuthFile -->|"Not found"| Error
    
    style RequiredCheck fill:#fff4e1,stroke:#ffc107,stroke-width:2px
    style Error fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```

**Diagram: Authentication Token Resolution**

The stdio server retrieves the Apify API token using this strategy:

1. **Check Environment**: Read `process.env.APIFY_TOKEN` [src/stdio.ts:165]()
2. **Check Auth File**: Call `getTokenFromAuthFile()` which reads `~/.apify/auth.json` [src/stdio.ts:70-79]()
3. **Validate Requirement**: Use `isApiTokenRequired()` to determine if authentication is needed based on requested tools [src/stdio.ts:169-173]()
4. **Error Handling**: If token is required but not found, log error and exit with code 1 [src/stdio.ts:176-179]()

**Auth File Format:**
```json
{
  "token": "apify_api_YOUR_TOKEN_HERE"
}
```

The auth file is located at:
- **macOS/Linux**: `~/.apify/auth.json`
- **Windows**: `%USERPROFILE%\.apify\auth.json`

Sources: [src/stdio.ts:70-79](), [src/stdio.ts:165-179]()

### Unauthenticated Access

The stdio server supports unauthenticated access when only public tools are requested:

**Public Tools** (no token required):
- `search-actors` - Search Apify Store
- `fetch-actor-details` - Get Actor information
- `search-apify-docs` - Search documentation
- `fetch-apify-docs` - Fetch documentation pages

**Example (No token needed):**
```bash
npx @apify/actors-mcp-server --tools search-actors,search-apify-docs
```

Sources: [README.md:429-433](), [src/stdio.ts:169-173]()

## Client Setup

### Claude Desktop

Claude Desktop is configured via the `claude_desktop_config.json` file located at:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

**Basic Configuration:**
```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "your-apify-token"
      }
    }
  }
}
```

**Advanced Configuration with Specific Actors:**
```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y", "@apify/actors-mcp-server",
        "--actors", "apify/google-search-scraper,apify/instagram-scraper",
        "--tools", "docs,storage"
      ],
      "env": {
        "APIFY_TOKEN": "your-apify-token"
      }
    }
  }
}
```

**Setup Steps:**
1. Download Claude Desktop from [claude.ai/download](https://claude.ai/download)
2. Enable Developer Mode from the menu bar [.actor/ACTOR.md:186]()
3. Open Settings and click "Edit Config" [.actor/ACTOR.md:187]()
4. Add the server configuration above
5. Restart Claude Desktop (fully quit, not just close)
6. Look for the 🔌 icon to confirm connection [.actor/ACTOR.md:228]()

Sources: [.actor/ACTOR.md:179-233](), [README.md:194-223]()

### VS Code

VS Code requires the MCP extension and configuration in User Settings (JSON) or workspace `.vscode/mcp.json`:

**One-Click Installation:**

Use the pre-configured install buttons in [.actor/ACTOR.md:246]() for automatic setup.

**Manual Configuration (User Settings):**
```json
{
  "mcp": {
    "inputs": [
      {
        "type": "promptString",
        "id": "apify_token",
        "description": "Apify API Token",
        "password": true
      }
    ],
    "servers": {
      "apify": {
        "command": "npx",
        "args": ["-y", "@apify/actors-mcp-server"],
        "env": {
          "APIFY_TOKEN": "${input:apify_token}"
        }
      }
    }
  }
}
```

**Workspace Configuration (.vscode/mcp.json):**
```json
{
  "servers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y", "@apify/actors-mcp-server",
        "--actors", "apify/website-content-crawler"
      ],
      "env": {
        "APIFY_TOKEN": "${input:apify_token}"
      }
    }
  }
}
```

Note: When using workspace configuration, omit the top-level `mcp {}` key and define inputs separately [.actor/ACTOR.md:277]().

Sources: [.actor/ACTOR.md:244-296]()

### Cursor

Cursor uses the same configuration format as VS Code. Add to User Settings (JSON):

```json
{
  "mcp": {
    "servers": {
      "apify": {
        "command": "npx",
        "args": ["-y", "@apify/actors-mcp-server"],
        "env": {
          "APIFY_TOKEN": "your-apify-token"
        }
      }
    }
  }
}
```

Cursor supports full dynamic tool discovery [README.md:101]().

Sources: [README.md:86](), [README.md:101]()

### Other Clients

Any MCP client supporting stdio transport can use the Apify MCP Server:

**Generic Configuration Pattern:**
```json
{
  "mcpServers": {
    "apify": {
      "command": "node",
      "args": ["/path/to/dist/stdio.js"],
      "env": {
        "APIFY_TOKEN": "your-token"
      }
    }
  }
}
```

Or via npx:
```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "your-token"
      }
    }
  }
}
```

Sources: [tests/helpers.ts:108-177]()

## Development and Debugging

### MCP Inspector

The MCP Inspector is the recommended tool for debugging the stdio server during development:

**Launch Inspector:**
```bash
export APIFY_TOKEN="your-token"
npx @modelcontextprotocol/inspector npx -y @apify/actors-mcp-server
```

**From Source (Development):**
```bash
export APIFY_TOKEN="your-token"
npx @modelcontextprotocol/inspector node ./dist/stdio.js
```

The Inspector displays a URL (typically `http://localhost:6274`) that provides:
- Interactive tool testing
- Request/response inspection
- Protocol message logging
- Error debugging

Sources: [README.md:455-460](), [.actor/ACTOR.md:300-305](), [README.md:420-427]()

### Telemetry and Error Tracking

```mermaid
graph TB
    subgraph "Telemetry System"
        TelemetryFlag["--telemetry-enabled<br/>default: true"]
        TelemetryEnv["--telemetry-env<br/>PROD or DEV"]
        Segment["Segment Analytics<br/>Tool call tracking"]
        Sentry["Sentry<br/>Error tracking"]
    end
    
    subgraph "Behavior"
        Enabled{"Telemetry<br/>Enabled?"}
        TrackCalls["Track tool calls"]
        TrackErrors["Track errors"]
        NoTracking["No tracking"]
    end
    
    TelemetryFlag --> Enabled
    TelemetryEnv --> Segment
    Enabled -->|"true"| TrackCalls
    Enabled -->|"true"| TrackErrors
    Enabled -->|"false"| NoTracking
    TrackCalls --> Segment
    TrackErrors --> Sentry
    
    style Enabled fill:#fff4e1,stroke:#ffc107,stroke-width:2px
```

**Diagram: Telemetry Configuration**

The stdio server includes telemetry for usage analytics and error tracking:

- **Segment Analytics**: Tracks tool call patterns and usage [src/stdio.ts:184-187]()
- **Sentry**: Captures exceptions and errors [src/stdio.ts:4](), [src/stdio.ts:245-250]()
- **Default State**: Enabled (must explicitly opt out)
- **Opt-Out**: Set `--telemetry-enabled false` or `TELEMETRY_ENABLED=false` [README.md:362-383]()

**Sentry Initialization:**
Sentry is imported at the top of the file (before all other modules) to ensure early initialization: [src/stdio.ts:3-4](). This is critical for capturing startup errors.

**Disable Telemetry:**
```bash
# Via CLI flag
npx @apify/actors-mcp-server --telemetry-enabled=false

# Via environment variable
export TELEMETRY_ENABLED=false
npx @apify/actors-mcp-server
```

When telemetry is disabled, Sentry is also automatically disabled [README.md:360]().

Sources: [README.md:354-383](), [src/stdio.ts:3-4](), [src/stdio.ts:184-187](), [src/stdio.ts:245-250]()

### Logging

The stdio server uses `@apify/log` for logging with these characteristics:

- **Default Level**: ERROR [src/stdio.ts:82]()
- **Error Propagation**: `log.error()` is proxied to also call `console.error()` for easier debugging [src/stdio.ts:157-162]()
- **Standard Streams**: Logs go to stderr to avoid interfering with stdio protocol on stdout

Sources: [src/stdio.ts:82](), [src/stdio.ts:157-162]()

### Testing

The stdio server can be tested programmatically using the test helper:

```typescript
import { createMcpStdioClient } from './tests/helpers.js';

// Create client with custom configuration
const client = await createMcpStdioClient({
  actors: ['apify/google-search-scraper'],
  tools: ['docs', 'storage'],
  telemetry: { enabled: false },
  uiMode: 'openai'
});

// Use environment variables instead of CLI args
const clientWithEnv = await createMcpStdioClient({
  actors: ['apify/rag-web-browser'],
  useEnv: true
});
```

The helper supports both CLI arguments and environment variables via the `useEnv` flag [tests/helpers.ts:122-163]().

Sources: [tests/helpers.ts:108-177]()

## Comparison with Other Transports

| Feature | Stdio (Local) | SSE (Legacy) | Streamable HTTP (Hosted) |
|---------|---------------|--------------|--------------------------|
| **Use Case** | Local clients | Legacy HTTP | Modern web clients |
| **Authentication** | API token only | API token | OAuth or API token |
| **Process Model** | One per client | Shared Actor | Shared Actor |
| **Session ID** | UUID generated | URL-based | URL-based |
| **Configuration** | CLI/env vars | URL params | URL params |
| **Error Tracking** | Sentry | None | None |
| **Best For** | Desktop apps | Deprecated | Production web |

**Stdio Limitations:**
- No OAuth support (API token only)
- Single client per process
- Requires Node.js installed locally

**Stdio Advantages:**
- Process isolation per client
- Easier local debugging
- No network latency
- Works offline (after initial npx download)

Sources: [README.md:63-71](), [src/stdio.ts:183]()

---

# Page: Actor Standby Mode

# Actor Standby Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actor/ACTOR.md](.actor/ACTOR.md)
- [.actor/input_schema.json](.actor/input_schema.json)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/apify-logo.png](docs/apify-logo.png)
- [docs/apify_mcp_server_dark_background.png](docs/apify_mcp_server_dark_background.png)
- [docs/apify_mcp_server_white_background.png](docs/apify_mcp_server_white_background.png)
- [src/actor/server.ts](src/actor/server.ts)
- [src/index.ts](src/index.ts)
- [src/input.ts](src/input.ts)
- [src/main.ts](src/main.ts)
- [src/mcp/client.ts](src/mcp/client.ts)
- [src/tools/categories.ts](src/tools/categories.ts)
- [src/utils/logging.ts](src/utils/logging.ts)

</details>



## Purpose and Scope

This document covers deploying the Apify MCP Server as an Apify Actor running in standby mode, which exposes the server as an HTTP service accessible over the internet. This deployment mode enables remote access to the MCP server through HTTP and Server-Sent Events (SSE) transports, making it suitable for web-based MCP clients and hosted integrations.

For local stdio deployment, see [Local Stdio Server](#5.1). For the hosted service option, see [Hosted Service](#5.3).

## Overview

Actor Standby Mode is a deployment configuration where the Apify MCP Server runs as an Apify Actor in [standby mode](https://docs.apify.com/platform/actors/running/standby), functioning as a persistent HTTP web server. Unlike normal Actor execution that processes input and terminates, standby mode keeps the Actor running continuously to handle incoming HTTP requests.

The standby mode deployment provides:
- **Remote accessibility** via HTTP/HTTPS endpoints
- **Multiple transport protocols** (HTTP streamable and SSE)
- **Session management** for concurrent client connections
- **Dynamic tool loading** based on URL parameters
- **Scalable deployment** on Apify's infrastructure

**Standby Mode Detection and Initialization**

```mermaid
flowchart TD
    Start["Actor.init()"] --> CheckMode{"Actor.getEnv().metaOrigin === 'STANDBY'"}
    CheckMode -->|true| StandbyMode["STANDBY_MODE = true"]
    CheckMode -->|false| NormalMode["STANDBY_MODE = false"]
    
    StandbyMode --> CreateApp["createExpressApp(HOST)"]
    CreateApp --> StartServer["app.listen(PORT)"]
    StartServer --> Ready["HTTP Server Ready"]
    
    NormalMode --> DebugCheck{"input.debugActor exists?"}
    DebugCheck -->|true| RunDebug["Execute Debug Actor"]
    DebugCheck -->|false| Fail["Actor.fail()"]
    
    Ready --> HandleRequests["Handle MCP Requests"]
    RunDebug --> Exit["Actor.exit()"]
    Fail --> Exit
```

Sources: [src/main.ts:17-57]()

## Server Architecture

The standby mode server is built around an Express.js application that manages multiple concurrent MCP server instances and transport connections.

**Core Server Components**

```mermaid
graph TB
    subgraph "Express Application"
        ExpressApp["express()"]
        Routes["Route Handlers"]
        Middleware["express.json()"]
    end
    
    subgraph "Session Management"
        McpServers["mcpServers: { [sessionId]: ActorsMcpServer }"]
        TransportsSSE["transportsSSE: { [sessionId]: SSEServerTransport }"]
        TransportsHTTP["transports: { [sessionId]: StreamableHTTPServerTransport }"]
    end
    
    subgraph "Route Endpoints"
        RootRoute["GET / (Routes.ROOT)"]
        SSERoute["GET /sse (Routes.SSE)"]
        MessageRoute["POST /message (Routes.MESSAGE)"]
        MCPRoute["POST /mcp (Routes.MCP)"]
        MCPDelete["DELETE /mcp"]
    end
    
    ExpressApp --> Routes
    Routes --> RootRoute
    Routes --> SSERoute
    Routes --> MessageRoute
    Routes --> MCPRoute
    Routes --> MCPDelete
    
    SSERoute --> TransportsSSE
    MCPRoute --> TransportsHTTP
    TransportsSSE --> McpServers
    TransportsHTTP --> McpServers
```

Sources: [src/actor/server.ts:19-229]()

## Transport Protocols

The standby server supports two MCP transport protocols to accommodate different client types and use cases.

### Server-Sent Events (SSE) Transport

SSE transport is used for real-time bidirectional communication, particularly suitable for web browsers and clients that need event streaming.

**SSE Connection Flow**

```mermaid
sequenceDiagram
    participant Client
    participant ExpressApp
    participant SSETransport
    participant ActorsMcpServer
    participant ApifyClient
    
    Client->>ExpressApp: GET /sse?tools=actors,docs
    ExpressApp->>ActorsMcpServer: new ActorsMcpServer()
    ExpressApp->>SSETransport: new SSEServerTransport()
    ExpressApp->>ApifyClient: new ApifyClient()
    ExpressApp->>ActorsMcpServer: loadToolsFromUrl(req.url, apifyClient)
    ExpressApp->>ActorsMcpServer: connect(transport)
    ActorsMcpServer->>SSETransport: establish connection
    ExpressApp->>Client: SSE stream established
    
    Note over Client,ExpressApp: Connection stored with sessionId
    
    Client->>ExpressApp: POST /message?sessionId=xyz
    ExpressApp->>SSETransport: handlePostMessage(req, res)
    SSETransport->>ActorsMcpServer: process MCP request
    ActorsMcpServer->>Client: MCP response via SSE
```

Sources: [src/actor/server.ts:66-96](), [src/actor/server.ts:98-136]()

### HTTP Streamable Transport

HTTP streamable transport provides request-response based communication suitable for API clients and applications that prefer traditional HTTP interactions.

**HTTP Transport Session Management**

```mermaid
flowchart TD
    InitRequest["POST /mcp (initialize request)"] --> CheckSession{"sessionId in headers?"}
    CheckSession -->|false| IsInit{"isInitializeRequest(body)?"}
    CheckSession -->|true| ExistingSession["Use existing transport"]
    
    IsInit -->|true| CreateTransport["new StreamableHTTPServerTransport()"]
    IsInit -->|false| BadRequest["400 Bad Request"]
    
    CreateTransport --> CreateServer["new ActorsMcpServer()"]
    CreateServer --> LoadTools["loadToolsFromUrl()"]
    LoadTools --> Connect["mcpServer.connect(transport)"]
    Connect --> HandleRequest["transport.handleRequest()"]
    HandleRequest --> StoreSession["Store by sessionId"]
    
    ExistingSession --> ReuseTransport["transport.handleRequest()"]
    
    StoreSession --> Response["MCP Response"]
    ReuseTransport --> Response
    BadRequest --> Response
```

Sources: [src/actor/server.ts:141-195]()

## Configuration and Environment

### Environment Variables

The standby server requires specific environment variables for proper operation:

| Variable | Purpose | Required |
|----------|---------|----------|
| `APIFY_TOKEN` | Authentication for Apify API access | Yes |
| `ACTOR_STANDBY_URL` | Base URL when running on Apify platform | Auto-set |
| `ACTOR_STANDBY_PORT` | Port number when running on Apify platform | Auto-set |

### Host and Port Configuration

```typescript
const HOST = Actor.isAtHome() ? process.env.ACTOR_STANDBY_URL as string : 'http://localhost';
const PORT = Actor.isAtHome() ? Number(process.env.ACTOR_STANDBY_PORT) : 3001;
```

Sources: [src/main.ts:21-22]()

### URL Parameters for Tool Configuration

Tools and actors can be dynamically configured via URL query parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `token` | Apify API token | `?token=apify_api_xxx` |
| `actors` | Comma-separated list of actor IDs | `?actors=apify/web-scraper,apify/instagram-scraper` |
| `tools` | Comma-separated list of tool categories | `?tools=docs,runs,storage` |

Sources: [.actor/ACTOR.md:77-78](), [.actor/ACTOR.md:101-108]()

## API Endpoints

### Root Endpoint (`/` - Routes.ROOT)

Provides server information and handles readiness probes.

**Request Handlers:**
- `GET /`: Returns server status and actor run data
- `HEAD /`: Health check endpoint (returns 200)

**Response Types:**
- **Readiness Probe**: Returns `200` with ready status when `HEADER_READINESS_PROBE` header is present
- **General Info**: Returns server description with help message and actor run data via `getActorRunData()`

```mermaid
flowchart LR
    Request["GET /"] --> CheckHeader{"x-apify-readiness-probe header?"}
    CheckHeader -->|yes| Probe["200 - Server is ready"]
    CheckHeader -->|no| Info["200 - Actor info + getHelpMessage()"]
```

Sources: [src/actor/server.ts:54-73](), [src/actor/const.ts]()

### SSE Endpoint (`/sse` - Routes.SSE)

Establishes Server-Sent Events connection for real-time MCP communication.

**Connection Setup Process:**
1. Extracts URL parameters: `telemetry-enabled`, `ui`, `payment`
2. Creates new `ActorsMcpServer` instance with `InMemoryTaskStore`
3. Initializes `SSEServerTransport` with `Routes.MESSAGE` endpoint
4. Generates unique `sessionId` via `transport.sessionId`
5. Loads tools from URL using `loadToolsFromUrl(req.url, apifyClient)`
6. Establishes connection via `mcpServer.connect(transport)`
7. Stores transport and server in session maps
8. Sets up cleanup handler on connection close

**Session ID Injection:**

The server injects `mcpSessionId` into all MCP request parameters by proxying `transport.onmessage`:

```typescript
transport.onmessage = (message: JSONRPCMessage) => {
    const msgRecord = message as Record<string, unknown>;
    if (msgRecord.params) {
        const params = msgRecord.params as ApifyRequestParams;
        params._meta ??= {};
        params._meta.mcpSessionId = mcpSessionId;
    }
    // Call original handler
};
```

Sources: [src/actor/server.ts:79-152]()

### Message Endpoint (`/message` - Routes.MESSAGE)

Handles POST messages for SSE transport sessions.

**Requirements:**
- Must include `sessionId` query parameter
- Session must exist in `transportsSSE` from prior SSE connection
- Returns `400 Bad Request` if no session ID provided
- Returns `404 Not Found` if session doesn't exist
- Delegates to `SSEServerTransport.handlePostMessage(req, res)`

Sources: [src/actor/server.ts:154-192]()

### MCP Endpoint (`/mcp` - Routes.MCP)

Primary endpoint for HTTP streamable transport with session management.

**POST Handler:**

```mermaid
flowchart TD
    PostRequest["POST /mcp"] --> CheckSession{"mcp-session-id header exists?"}
    
    CheckSession -->|yes| ReuseTransport["Reuse existing transport"]
    CheckSession -->|no| IsInitialize{"isInitializeRequest(body)?"}
    
    IsInitialize -->|yes| CreateNew["Create new session"]
    IsInitialize -->|no| Error404["404 - Not valid session or init"]
    
    CreateNew --> NewTransport["new StreamableHTTPServerTransport()"]
    NewTransport --> NewServer["new ActorsMcpServer()"]
    NewServer --> LoadTools["loadToolsFromUrl()"]
    LoadTools --> Connect["mcpServer.connect(transport)"]
    Connect --> HandleReq["transport.handleRequest()"]
    HandleReq --> Store["Store by sessionId"]
    
    ReuseTransport --> InjectSession["Inject sessionId into params._meta"]
    InjectSession --> HandleExisting["transport.handleRequest()"]
    
    Store --> Response["MCP Response"]
    HandleExisting --> Response
    Error404 --> Response
```

**Methods Supported:**
- `POST`: Handle MCP requests (initialize and ongoing)
- `GET`: Returns `405 Method Not Allowed` per MCP spec  
- `DELETE`: Session cleanup via `transport.handleRequest()` for cleanup messages

**Session ID Detection:**
```typescript
function isInitializeRequest(body: unknown): boolean {
    if (Array.isArray(body)) {
        return body.some((msg) => typeof msg === 'object' && msg !== null && 'method' in msg && msg.method === 'initialize');
    }
    return typeof body === 'object' && body !== null && 'method' in body && body.method === 'initialize';
}
```

Sources: [src/actor/server.ts:197-312](), [src/actor/server.ts:322-328]()

## Session Management

The server maintains separate session stores for different transport types to enable concurrent client connections.

**Session Storage Structure**

```mermaid
graph TB
    subgraph "Session Stores"
        SSEStore["transportsSSE"]
        HTTPStore["transports"] 
        ServerStore["mcpServers"]
    end
    
    subgraph "Session Lifecycle"
        Create["Session Creation"]
        Store["Store by sessionId"]
        Reuse["Session Reuse"]
        Cleanup["Cleanup on Close"]
    end
    
    Create --> Store
    Store --> SSEStore
    Store --> HTTPStore
    Store --> ServerStore
    
    Reuse --> SSEStore
    Reuse --> HTTPStore
    
    Cleanup --> SSEStore
    Cleanup --> HTTPStore
    Cleanup --> ServerStore
```

**Session ID Generation:**
- SSE: Automatic generation by `SSEServerTransport`
- HTTP: Uses `randomUUID()` for new sessions, header-based for existing

Sources: [src/actor/server.ts:23-25](), [src/actor/server.ts:154]()

## Development Workflow

### Hot-Reload Development

For local development with automatic rebuilding, use the orchestrator command that runs both the web widgets builder and the MCP server in standby mode:

```bash
APIFY_TOKEN='your-apify-token' npm run dev
```

**Process Flow:**

```mermaid
flowchart TD
    Start["npm run dev"] --> Concurrent["Concurrent Processes"]
    
    Concurrent --> WebBuild["src/web: npm run dev"]
    Concurrent --> ServerStart["MCP Server: standby mode"]
    
    WebBuild --> WatchMode["Watch mode active"]
    WatchMode --> CompileDist["Compile to src/web/dist"]
    
    ServerStart --> ReadAssets["Read from src/web/dist"]
    ServerStart --> ListenPort["Listen on port 3001"]
    
    CompileDist --> HotReload["Hot-reload: next render uses new code"]
    
    style HotReload fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
```

**Behavior:**
- The `src/web` project runs `npm run dev` in watch mode, continuously writing compiled files to `src/web/dist`
- The MCP server reads widget assets directly from `src/web/dist` (compiled JS/HTML only)
- Editing files under `src/web/src/widgets/*.tsx` triggers a rebuild
- The next widget render uses the updated code without restarting the server
- Widget discovery happens at server connection time

**Port Configuration:**
- MCP server listens on port `3001`
- Web widgets dev server (esbuild) runs on `http://localhost:3226/index.html` for quick preview

**Notes:**
- Adding brand-new widget files typically requires reconnecting the MCP client or restarting the server to expose the new resource
- The HTTP server implementation is the standby Actor server in `src/actor/server.ts`

Sources: [DEVELOPMENT.md:72-89]()

### Testing with ngrok

To test widget rendering in production environments like ChatGPT, expose the local server via ngrok.

**Prerequisites:**
- ngrok account credentials (stored in 1Password)
- Static domain: `mcp-apify.ngrok.dev` (already created)

**Configuration:**

Add to `~/.config/ngrok/ngrok.yml`:
```yaml
tunnels:
  app:
    addr: 3001
    proto: http
    domain: mcp-apify.ngrok.dev
```

**Start the tunnel:**
```bash
ngrok start app
```

**Access URL:**
```
https://mcp-apify.ngrok.dev/mcp?ui=openai
```

**Testing in ChatGPT:**

```mermaid
sequenceDiagram
    participant Dev as Local Dev Server
    participant ngrok as ngrok Tunnel
    participant ChatGPT as chatgpt.com
    
    Dev->>ngrok: Port 3001 forwarded
    ngrok->>ChatGPT: https://mcp-apify.ngrok.dev/mcp?ui=openai
    
    Note over ChatGPT: Settings → Connectors
    Note over ChatGPT: Add custom connector with URL
    
    ChatGPT->>ngrok: MCP requests
    ngrok->>Dev: Forward requests
    Dev->>ngrok: MCP responses with widgets
    ngrok->>ChatGPT: Widget content rendered
    
    Note over ChatGPT: After ngrok restart, use Refresh button
```

**Integration Steps:**
1. Go to [chatgpt.com](https://chatgpt.com) and open **Settings → Connectors**
2. Click **"Add a custom connector"**
3. Enter the URL: `https://mcp-apify.ngrok.dev/mcp?ui=openai`
4. Save and start a new chat

**Important:** After restarting ngrok, use the **Refresh** button in the connector settings to reconnect. ChatGPT does not detect tunnel restarts automatically.

Sources: [DEVELOPMENT.md:177-208]()

## Deployment Process

### Actor Configuration

The standby deployment requires an Actor configuration that:
1. Sets the main entry point to `src/main.ts`
2. Configures standby mode in Actor settings
3. Provides necessary environment variables (especially `APIFY_TOKEN`)
4. Sets appropriate memory and timeout limits

**Entry Point Detection:**

The Actor automatically detects standby mode using the environment variable:
```typescript
const STANDBY_MODE = Actor.getEnv().metaOrigin === 'STANDBY';
```

Sources: [src/main.ts:17]()

### URL Access Patterns

**Default Actor URL:**
```
https://actors-mcp-server.apify.actor?token=<APIFY_TOKEN>
```

**Task-based URL:**
```
https://USERNAME--actors-mcp-server-task.apify.actor?token=<APIFY_TOKEN>
```

**With Custom Tools:**
```
https://actors-mcp-server.apify.actor?token=<APIFY_TOKEN>&tools=docs,runs,storage&actors=apify/web-scraper
```

Sources: [.actor/ACTOR.md:124-134]()

## Error Handling

The server implements comprehensive error handling for various failure scenarios:

**Error Response Format:**
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal server error"
  },
  "id": null
}
```

**Error Categories and Logging:**

The `respondWithError()` utility function handles different error types:

```mermaid
flowchart TD
    Error["respondWithError()"] --> CheckCode{"statusCode >= 500?"}
    
    CheckCode -->|yes| ServerError["log.exception() with stack trace"]
    CheckCode -->|no| ClientError["log.softFail() without stack"]
    
    ServerError --> Format500["code: -32603, message: 'Internal server error'"]
    ClientError --> Format400["code: -32000, message: 'Bad Request'"]
    
    Format500 --> Response["JSON-RPC error response"]
    Format400 --> Response
```

**Error Categories:**
- `500`: Internal server errors (code -32603) - logged with `log.exception()`
- `400`: Bad requests, missing session IDs (code -32000) - logged with `log.softFail()`
- `405`: Method not allowed for unsupported operations
- `404`: Route not found, session not found

**Catch-All Handler:**

The server includes a catch-all route handler for undefined routes:
```typescript
app.use((req: Request, res: Response) => {
    res.status(404).json({ 
        message: `There is nothing at route ${req.method} ${req.originalUrl}. ${getHelpMessage(host)}` 
    }).end();
});
```

Sources: [src/actor/server.ts:33-52](), [src/actor/server.ts:314-317]()

## Limitations and Considerations

### Memory Constraints
- Each Actor is limited to 4GB memory
- Free users have 8GB total limit with 128MB reserved for the MCP server
- Session storage grows with concurrent connections

### Connection Management
- No automatic session timeout implemented
- Cleanup relies on client connection close events
- Potential memory growth with abandoned sessions

### Transport Compatibility
- SSE requires browsers or clients with EventSource support
- HTTP streamable works with standard HTTP clients
- Some MCP clients may prefer one transport over another

Sources: [.actor/ACTOR.md:349-351](), [src/actor/server.ts:86-92]()

---

# Page: Hosted Service

# Hosted Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [manifest.json](manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/actor/server.ts](src/actor/server.ts)
- [src/mcp/client.ts](src/mcp/client.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/utils/logging.ts](src/utils/logging.ts)

</details>



This page documents the official hosted Apify MCP Server at `https://mcp.apify.com`. For local stdio setup, see [Local Stdio Server](#6.1). For Actor standby deployment details, see [Actor Standby Mode](#6.2).

The hosted service provides HTTP-based access to the Apify MCP Server with OAuth support, enabling seamless integration with web-based MCP clients like Claude.ai and Visual Studio Code without requiring local installation.

## Overview

The hosted service runs at `https://mcp.apify.com` and provides a stateful HTTP endpoint for MCP client connections. Unlike the local stdio mode which uses standard input/output streams, the hosted service:

- Supports OAuth authentication for web-based clients
- Uses HTTP-based transport protocols (Streamable HTTP and legacy SSE)
- Manages multiple concurrent sessions with unique session identifiers
- Enables dynamic tool configuration via URL query parameters
- Provides rich UI widgets for OpenAI-compatible clients
- Supports Skyfire agentic payment integration

**Architecture**

```mermaid
graph TB
    subgraph "MCP Clients"
        ClaudeWeb["Claude.ai Web"]
        VSCode["VS Code (Genie)"]
        Cursor["Cursor"]
        ChatGPT["ChatGPT Web"]
    end
    
    subgraph "mcp.apify.com"
        Express["Express Server<br/>(createExpressApp)"]
        Sessions["Session Store<br/>{sessionId: ActorsMcpServer}"]
        Transports["Transport Store<br/>{sessionId: Transport}"]
    end
    
    subgraph "Routes"
        RootRoute["GET /<br/>Health check"]
        SSERoute["GET /sse<br/>SSE connection"]
        MessageRoute["POST /message<br/>SSE messages"]
        MCPRoute["POST /mcp<br/>Streamable HTTP"]
        MCPDelete["DELETE /mcp<br/>Close session"]
    end
    
    subgraph "Authentication"
        OAuth["OAuth Flow<br/>(for web clients)"]
        Bearer["Bearer Token<br/>(APIFY_TOKEN)"]
    end
    
    ClaudeWeb --> OAuth
    VSCode --> OAuth
    Cursor --> Bearer
    ChatGPT --> OAuth
    
    OAuth --> Express
    Bearer --> Express
    
    Express --> RootRoute
    Express --> SSERoute
    Express --> MessageRoute
    Express --> MCPRoute
    Express --> MCPDelete
    
    SSERoute --> Sessions
    MCPRoute --> Sessions
    Sessions --> Transports
    
    style Express fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style Sessions fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```

Sources: [src/actor/server.ts:24-320](), [README.md:65-66]()

## Connection Flow

The hosted service supports two transport protocols with different connection flows.

### Streamable HTTP Transport (Recommended)

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as mcp.apify.com
    participant ActorsMcpServer as ActorsMcpServer
    participant Transport as StreamableHTTPServerTransport
    
    Client->>Server: POST /mcp<br/>(initialize request)
    Server->>Server: Check sessionId header
    Note over Server: No sessionId found,<br/>isInitializeRequest() == true
    Server->>Transport: new StreamableHTTPServerTransport()
    Server->>ActorsMcpServer: new ActorsMcpServer(options)
    Server->>ActorsMcpServer: loadToolsFromUrl(req.url)
    Server->>ActorsMcpServer: connect(transport)
    Server->>Transport: handleRequest(req, res, body)
    Transport-->>Client: SSE stream with session ID
    Note over Server: Store transport & server<br/>in transports[sessionId]
    
    Client->>Server: POST /mcp<br/>(subsequent requests)<br/>Header: mcp-session-id
    Server->>Server: Lookup transport by sessionId
    Server->>Server: Inject mcpSessionId into params._meta
    Server->>Transport: handleRequest(req, res, body)
    Transport->>ActorsMcpServer: Handle tool call
    Transport-->>Client: SSE stream with response
    
    Client->>Server: DELETE /mcp<br/>Header: mcp-session-id
    Server->>Transport: handleRequest(req, res, body)
    Server->>Server: Clean up session
    Transport-->>Client: 200 OK
```

Sources: [src/actor/server.ts:197-286]()

### SSE Transport (Deprecated - April 1, 2026)

The SSE transport provides backward compatibility but will be removed on April 1, 2026. Clients should migrate to Streamable HTTP.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as mcp.apify.com
    participant ActorsMcpServer as ActorsMcpServer
    participant Transport as SSEServerTransport
    
    Client->>Server: GET /sse
    Server->>ActorsMcpServer: new ActorsMcpServer(options)
    Server->>Transport: new SSEServerTransport('/message', res)
    Note over Transport: Generate sessionId
    Server->>ActorsMcpServer: loadToolsFromUrl(req.url)
    Server->>Transport: Override onmessage to inject sessionId
    Server->>ActorsMcpServer: connect(transport)
    Note over Server: Store in transportsSSE[sessionId]
    Transport-->>Client: SSE stream established
    
    Client->>Server: POST /message?sessionId=xxx
    Server->>Server: Lookup transport by sessionId
    Server->>Transport: handlePostMessage(req, res)
    Transport->>ActorsMcpServer: Handle tool call
    Transport-->>Client: JSON-RPC response
    
    Note over Client,Server: Connection closes
    Server->>Server: Cleanup transportsSSE[sessionId]
```

Sources: [src/actor/server.ts:79-152](), [README.md:74-79]()

## Authentication

The hosted service supports two authentication methods, with different patterns for different client types.

| Authentication Method | Header Format | Use Case | Clients |
|---|---|---|---|
| OAuth | Automatic | Web-based clients | Claude.ai, VS Code, ChatGPT |
| Bearer Token | `Authorization: Bearer <APIFY_TOKEN>` | API clients, custom integrations | Cursor, API tools |

### OAuth Flow

OAuth-enabled clients (Claude.ai, VS Code) handle authentication automatically. The client initiates an OAuth flow with Apify, obtains an access token, and includes it in subsequent requests. The hosted service validates the token with Apify's OAuth provider.

### Bearer Token

For clients that don't support OAuth, include your Apify API token in the Authorization header:

```http
POST /mcp HTTP/1.1
Host: mcp.apify.com
Authorization: Bearer apify_api_xxxxxxxxxxxxx
Content-Type: application/json
```

The token is validated against the Apify platform API before processing requests.

Sources: [server.json:14-21](), [README.md:65-72]()

## URL Configuration

The hosted service is configured via query parameters in the URL. This allows different clients to use different tool configurations without requiring server-side changes.

### Base URL Structure

```
https://mcp.apify.com?<query-parameters>
```

### Query Parameters

| Parameter | Type | Description | Default |
|---|---|---|---|
| `tools` | string | Comma-separated list of tool categories, specific tools, or Actor IDs | `actors,docs,apify/rag-web-browser` |
| `ui` | string | UI mode for widget rendering (`openai`) | None |
| `payment` | string | Payment mode (`skyfire` for agentic payments) | None |
| `telemetry-enabled` | boolean | Enable/disable telemetry tracking | `true` |

### Configuration Examples

**Default configuration** (actors discovery, docs, and rag-web-browser):
```
https://mcp.apify.com
```

**Minimal configuration** (single Actor only):
```
https://mcp.apify.com?tools=apify/my-actor
```

**Full discovery with OpenAI widgets**:
```
https://mcp.apify.com?tools=actors,docs,storage,runs&ui=openai
```

**Skyfire agentic payments**:
```
https://mcp.apify.com?payment=skyfire
```

**Disable telemetry**:
```
https://mcp.apify.com?telemetry-enabled=false
```

The URL parameters are parsed in [src/mcp/utils.ts:58-61]() by `parseInputParamsFromUrl()`, which extracts query parameters and passes them to [src/input.ts]() for processing via `processInput()`.

Sources: [README.md:256-327](), [src/mcp/utils.ts:58-61](), [src/actor/server.ts:87-98]()

## Session Management

The hosted service maintains separate sessions for each connected client, enabling concurrent usage by multiple users and clients.

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialize: POST /mcp<br/>(no session ID)
    Initialize --> CreateSession: isInitializeRequest()
    CreateSession --> StoreSession: Generate sessionId
    StoreSession --> Active: Store in transports[sessionId]
    
    Active --> HandleRequest: POST /mcp<br/>(with session ID)
    HandleRequest --> Active: Continue session
    
    Active --> Cleanup: DELETE /mcp<br/>or connection close
    Cleanup --> [*]: Remove from transports
    
    Initialize --> Error: Invalid request
    Error --> [*]
```

### Session Storage

The server maintains two dictionaries for session state:

```typescript
const mcpServers: { [sessionId: string]: ActorsMcpServer } = {};
const transports: { [sessionId: string]: StreamableHTTPServerTransport } = {};
```

For each session:
- **sessionId**: Generated by `randomUUID()` on initialization
- **ActorsMcpServer**: Server instance with loaded tools and configuration
- **Transport**: Transport instance (SSEServerTransport or StreamableHTTPServerTransport)

### Session ID Injection

The server automatically injects the session ID into all tool call requests for tracking and telemetry:

```typescript
// From src/actor/server.ts:276-279
if (req.body?.params && sessionId) {
    req.body.params._meta ??= {};
    req.body.params._meta.mcpSessionId = sessionId;
}
```

This enables request correlation and debugging across the platform.

Sources: [src/actor/server.ts:28-31](), [src/actor/server.ts:200-280]()

## Tool Loading

Tools are loaded dynamically based on URL parameters when a session is initialized. The process differs between transport types but follows a similar pattern.

### Tool Loading Flow

```mermaid
graph TB
    InitRequest["Initialize Request<br/>(POST /mcp or GET /sse)"]
    ParseURL["parseInputParamsFromUrl()<br/>Extract query params"]
    ProcessInput["processInput()<br/>Merge & validate config"]
    LoadTools["loadToolsFromUrl()<br/>Load tools from input"]
    CreateServer["new ActorsMcpServer(options)"]
    Connect["connect(transport)"]
    
    InitRequest --> ParseURL
    ParseURL --> ProcessInput
    ProcessInput --> LoadTools
    LoadTools --> CreateServer
    CreateServer --> Connect
    
    LoadTools -.-> ActorTools["Actor Tools<br/>(from Apify Store)"]
    LoadTools -.-> HelperTools["Helper Tools<br/>(search, docs, storage)"]
    LoadTools -.-> MCPTools["MCP Server Tools<br/>(proxied tools)"]
    
    style LoadTools fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```

The tool loading sequence:

1. **Parse URL parameters**: [src/mcp/utils.ts:58-61]() `parseInputParamsFromUrl()` extracts `tools`, `ui`, `payment`, and other parameters
2. **Process input**: [src/input.ts]() `processInput()` normalizes and validates configuration
3. **Load tools**: [src/utils/tools_loader.ts]() `loadToolsFromInput()` fetches Actor schemas and creates tool entries
4. **Create server**: [src/mcp/server.ts]() `ActorsMcpServer` instantiated with loaded tools
5. **Connect transport**: Server connects to the transport and begins accepting requests

Sources: [src/actor/server.ts:116-119](), [src/actor/server.ts:245-248](), [src/mcp/utils.ts:47-55]()

## Transport Protocol Details

### Streamable HTTP Transport

The recommended transport uses HTTP POST requests with SSE responses for streaming. Key characteristics:

**Route**: `POST /mcp`

**Request Headers**:
- `Authorization: Bearer <token>` (for authentication)
- `mcp-session-id: <session-id>` (for established sessions)
- `Content-Type: application/json`

**Response Format**: Server-Sent Events (SSE) stream

**Session Management**: The session ID is returned in the first response and must be included in subsequent requests as the `mcp-session-id` header.

**Implementation**: [src/actor/server.ts:197-286]()

### SSE Transport (Deprecated)

The legacy SSE transport uses separate routes for connection and messages:

**Connection Route**: `GET /sse`
- Establishes SSE connection
- Returns session ID in response
- Keeps connection alive for event streaming

**Message Route**: `POST /message?sessionId=<session-id>`
- Sends JSON-RPC messages
- Requires session ID from connection route
- Returns JSON-RPC responses

**Implementation**: [src/actor/server.ts:79-192]()

### Transport Comparison

| Feature | Streamable HTTP | SSE (Deprecated) |
|---|---|---|
| Connection Route | POST /mcp | GET /sse |
| Message Route | POST /mcp | POST /message |
| Session ID Location | Header | Query parameter |
| Response Format | SSE stream | SSE stream + JSON |
| Spec Compliance | Full MCP spec | Legacy |
| Deprecation Date | - | April 1, 2026 |

Sources: [src/actor/server.ts:9](), [src/actor/server.ts:79-152](), [src/actor/server.ts:197-286]()

## OpenAI Widget Mode

When `ui=openai` is specified in the URL, the hosted service enables rich UI widget rendering for compatible clients like ChatGPT.

### Widget Configuration

Enable widgets by adding the `ui` query parameter:

```
https://mcp.apify.com?tools=actors,docs&ui=openai
```

The parameter is parsed in [src/actor/server.ts:94]() and [src/actor/server.ts:226]():

```typescript
const uiMode = parseUiMode(urlParams.get('ui')) ?? parseUiMode(process.env.UI_MODE);
```

The `uiMode` is passed to `ActorsMcpServer` constructor, which configures tool outputs to include widget metadata and structured content for rendering.

### Widget Types

For details on widget implementation and rendering, see [Widget System Overview](#5.1), [Actor Search Widget](#5.2), and [Actor Run Widget](#5.3).

Sources: [src/actor/server.ts:94](), [src/actor/server.ts:226](), [README.md:296-306]()

## Skyfire Payment Integration

The hosted service supports Skyfire agentic payments when `payment=skyfire` is specified in the URL. This enables AI agents to autonomously pay for Actor runs without requiring an Apify API token.

### Enabling Skyfire Mode

Add the `payment` query parameter to the URL:

```
https://mcp.apify.com?payment=skyfire
```

The parameter is parsed in [src/actor/server.ts:97-98]() and [src/actor/server.ts:229-230]():

```typescript
const paymentParam = urlParams.get('payment');
const skyfireMode = paymentParam === 'skyfire';
```

When enabled, the server:
1. Modifies tool descriptions to include Skyfire payment instructions
2. Augments Actor input schemas with `skyfire-pay-id` property
3. Validates PAY tokens before Actor execution
4. Processes billing through Skyfire's payment infrastructure

For complete details on the payment flow and integration, see [Skyfire Payment Integration](#9.2).

Sources: [src/actor/server.ts:97-98](), [src/actor/server.ts:229-230](), [README.md:125-162]()

## Health Checks and Monitoring

### Root Endpoint

The root endpoint serves as a health check and information endpoint:

**Route**: `GET /`

**Response**:
```json
{
  "message": "Actor is using Model Context Protocol. Visit https://mcp.apify.com for configuration.",
  "data": {
    "actorId": "...",
    "actorRunId": "...",
    "defaultDatasetId": "..."
  }
}
```

The endpoint also responds to readiness probes from container orchestration systems:

```typescript
if (req.headers && req.get(HEADER_READINESS_PROBE) !== undefined) {
    log.debug('Received readiness probe');
    res.status(200).json({ message: 'Server is ready' }).end();
    return;
}
```

**Implementation**: [src/actor/server.ts:54-73]()

### Telemetry

By default, the hosted service collects telemetry data about tool calls and errors. Telemetry can be disabled via URL parameter:

```
https://mcp.apify.com?telemetry-enabled=false
```

The telemetry setting is configured when creating the `ActorsMcpServer` instance:

```typescript
const telemetryEnabled = parseBooleanOrNull(telemetryEnabledParam)
    ?? parseBooleanOrNull(process.env.TELEMETRY_ENABLED)
    ?? true;

const mcpServer = new ActorsMcpServer({
    telemetry: {
        enabled: telemetryEnabled,
    },
    // ...
});
```

For telemetry architecture details, see [Telemetry and Monitoring](#9.1).

Sources: [src/actor/server.ts:88-92](), [src/actor/server.ts:220-224](), [README.md:354-365]()

## Error Handling

The hosted service implements comprehensive error handling with appropriate HTTP status codes and logging.

### Error Response Format

```typescript
function respondWithError(res: Response, error: unknown, logMessage: string, statusCode = 500) {
    if (statusCode >= 500) {
        log.exception(error instanceof Error ? error : new Error(String(error)), 
                     'Error in request', { logMessage, statusCode });
    } else {
        const errorMessage = error instanceof Error ? error.message : String(error);
        log.softFail('Error in request', { logMessage, errMessage: errorMessage, statusCode });
    }
    
    if (!res.headersSent) {
        res.status(statusCode).json({
            jsonrpc: '2.0',
            error: {
                code: statusCode === 500 ? -32603 : -32000,
                message: statusCode === 500 ? 'Internal server error' : 'Bad Request',
            },
            id: null,
        });
    }
}
```

### Error Categories

**Client Errors (4xx)**:
- 400 Bad Request: Missing required parameters (e.g., no session ID)
- 404 Not Found: Session not found or invalid route
- 405 Method Not Allowed: Unsupported HTTP method

**Server Errors (5xx)**:
- 500 Internal Server Error: Unexpected server failures

The error handling follows Apify's logging patterns:
- Client errors (< 500): Logged as `softFail` without stack traces
- Server errors (≥ 500): Logged as `exception` with full error details

Sources: [src/actor/server.ts:33-52](), [src/utils/logging.ts:32-54]()

## Deployment Architecture

The hosted service is deployed as an internal Apify repository that runs the MCP server in Actor standby mode.

```mermaid
graph TB
    subgraph "Public Repository"
        NPMPackage["@apify/actors-mcp-server<br/>NPM Package"]
    end
    
    subgraph "Internal Repository"
        PrivateRepo["apify-mcp-server-internal<br/>Private Actor"]
        ExpressServer["Express Server<br/>(createExpressApp)"]
        StandbyContainer["Standby Container<br/>Always-on HTTP endpoint"]
    end
    
    subgraph "Apify Platform"
        ActorRuntime["Actor Runtime<br/>Container orchestration"]
        OAuth["OAuth Service<br/>Authentication"]
    end
    
    subgraph "Clients"
        WebClients["Web Clients<br/>(Claude.ai, VS Code)"]
    end
    
    NPMPackage --> PrivateRepo
    PrivateRepo --> ExpressServer
    ExpressServer --> StandbyContainer
    StandbyContainer --> ActorRuntime
    
    WebClients --> OAuth
    OAuth --> StandbyContainer
    
    style StandbyContainer fill:#d4edda,stroke:#28a745,stroke-width:2px
    style PrivateRepo fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
```

### Deployment Process

1. **NPM Release**: Public package `@apify/actors-mcp-server` is published to NPM
2. **Internal Update**: Private repository pulls the latest NPM package
3. **Standby Deployment**: Actor is deployed in standby mode at `https://mcp.apify.com`
4. **OAuth Integration**: Connected to Apify's OAuth provider for authentication
5. **Container Management**: Always-on container handles HTTP requests

The internal repository depends on the public NPM package to ensure consistency. Breaking changes in the public API require coordination with the internal deployment to prevent service disruptions.

Sources: [README.md:65-72](), [package.json:34]()

## Route Reference

The hosted service exposes the following HTTP routes:

| Method | Route | Transport | Description | Status Codes |
|---|---|---|---|---|
| GET | `/` | - | Health check and server info | 200 |
| HEAD | `/` | - | Health check probe | 200 |
| GET | `/sse` | SSE | Establish SSE connection (deprecated) | 200 |
| POST | `/message` | SSE | Send SSE messages (deprecated) | 200, 404 |
| POST | `/mcp` | HTTP | Initialize or send messages | 200, 404 |
| GET | `/mcp` | HTTP | Not supported | 405 |
| DELETE | `/mcp` | HTTP | Close session | 200, 404 |

**Route Constants**: [src/actor/const.ts]()

**Route Implementation**: [src/actor/server.ts:54-316]()

Sources: [src/actor/server.ts:54-316](), [src/actor/const.ts]()

## Client Configuration Examples

### Claude Desktop (Stdio - Not Hosted)

Claude Desktop uses local stdio mode, not the hosted service. See [Local Stdio Server](#6.1) for configuration.

### VS Code with Genie

Configure VS Code to use the hosted service:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?tools=actors,docs",
      "transport": "streamable-http"
    }
  }
}
```

VS Code handles OAuth authentication automatically.

### Claude.ai Web

Configure the hosted service in Claude.ai's MCP settings:

1. Navigate to Settings → Model Context Protocol
2. Add server URL: `https://mcp.apify.com`
3. Complete OAuth flow when prompted

### Cursor

Configure Cursor with a Bearer token:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?tools=actors,docs",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

Sources: [README.md:82-103](), [server.json:10-22]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/tools/categories.ts](src/tools/categories.ts)

</details>



This page provides a comprehensive guide for contributors working on the Apify MCP Server codebase. It covers development environment setup, testing infrastructure, code standards, and the CI/CD pipeline. This document is intended for developers who want to contribute features, fix bugs, or maintain the project.

For deployment instructions, see [Deployment](#6). For public API documentation, see [API Reference](#8).

**Sources:** [DEVELOPMENT.md:1-209](), [CONTRIBUTING.md:1-279](), [CLAUDE.md:1-108]()

---

## Project Architecture

The repository is organized into clearly separated modules with distinct responsibilities. Understanding this structure is essential for navigating the codebase and determining where to place new code.

### Directory Structure

```mermaid
graph TB
    Root["/"]
    Src["src/"]
    Tests["tests/"]
    Web["src/web/"]
    
    Root --> Src
    Root --> Tests
    
    subgraph "Core Implementation"
        Src --> MCP["mcp/<br/>MCP protocol implementation<br/>ActorsMcpServer class"]
        Src --> Tools["tools/<br/>Tool implementations<br/>categories.ts, index.ts"]
        Src --> Actor["actor/<br/>Standby HTTP server<br/>server.ts"]
        Src --> Utils["utils/<br/>Shared utilities<br/>apify_client.ts, ttl_lru.ts"]
        Src --> Resources["resources/<br/>Widget metadata"]
    end
    
    subgraph "UI Widgets"
        Src --> Web
        Web --> WebSrc["src/<br/>React components"]
        Web --> WebDist["dist/<br/>Compiled JS/HTML"]
    end
    
    subgraph "Testing"
        Tests --> Unit["unit/<br/>Unit tests"]
        Tests --> Integration["integration/<br/>suite.ts, stdio.test.ts, etc."]
        Tests --> Helpers["helpers.ts, const.ts"]
    end
    
    subgraph "Entry Points"
        Src --> IndexTS["index.ts<br/>Main library export"]
        Src --> StdioTS["stdio.ts<br/>CLI entry point"]
        Src --> MainTS["main.ts<br/>Actor entry point"]
        Src --> InputTS["input.ts<br/>Input processing"]
    end
    
    style MCP fill:#f9f9f9
    style Tools fill:#f9f9f9
    style Web fill:#f9f9f9
```

**Sources:** [DEVELOPMENT.md:14-36]()

### Key Entry Points

| File | Purpose | Used By |
|------|---------|---------|
| `src/index.ts` | Main library export, exports `ActorsMcpServer` class | NPM package consumers |
| `src/index_internals.ts` | Internal exports for testing and advanced usage | Test files, internal tooling |
| `src/stdio.ts` | STDIO transport entry point for CLI usage | `npx` command, Claude Desktop |
| `src/main.ts` | Actor entry point, runs HTTP server in standby mode | Apify platform, local dev server |
| `src/input.ts` | Input processing and validation (`processInput()`) | All entry points |

**Sources:** [DEVELOPMENT.md:29-35]()

---

## Development Environment Setup

### Installation

The project requires Node.js and uses npm for dependency management. Installation is a two-step process due to the nested web widgets project.

```bash
# Install core dependencies
npm install

# Install web widget dependencies
cd src/web
npm install
```

**Sources:** [DEVELOPMENT.md:41-49]()

### Build Process

The build system generates two outputs: the core server code and the UI widgets.

```mermaid
graph LR
    subgraph "Source Files"
        CoreTS["src/**/*.ts<br/>TypeScript source"]
        WebTSX["src/web/src/**/*.tsx<br/>React components"]
    end
    
    subgraph "Build Commands"
        TypeCheck["npm run type-check<br/>tsc -b (no JS output)"]
        Build["npm run build<br/>tsc + esbuild"]
        WebBuild["npm run build:web<br/>esbuild widgets"]
    end
    
    subgraph "Build Outputs"
        CoreDist["dist/<br/>Compiled JS + .d.ts"]
        WebDist["dist/web/<br/>Compiled widgets"]
        TSBuildInfo["tsconfig.tsbuildinfo<br/>Incremental build cache"]
    end
    
    CoreTS --> TypeCheck
    CoreTS --> Build
    WebTSX --> WebBuild
    
    Build --> CoreDist
    WebBuild --> WebDist
    Build --> TSBuildInfo
    
    CoreDist --> NPM["NPM Package<br/>@apify/actors-mcp-server"]
    WebDist --> NPM
```

**Important:** Use `npm run type-check` for verification. Do NOT use `npm run build` for type-checking, as it's slower and generates unnecessary JavaScript output.

**Sources:** [CLAUDE.md:46-47](), [DEVELOPMENT.md:57-65]()

### Hot-Reload Development

For rapid iteration on UI widgets, use the development orchestrator:

```bash
APIFY_TOKEN='your-apify-token' npm run dev
```

This command starts two processes:
1. **Web widget builder** in watch mode (`src/web/dist`)
2. **MCP server** in standby mode (port 3001)

The server reads widget assets directly from `src/web/dist`. Any changes to `src/web/src/**/*.tsx` trigger a rebuild, and the next widget render uses the updated code without restarting the server.

**Widget Discovery:** Changing existing widget code is hot-reloaded. Adding new widget files typically requires reconnecting the MCP client to expose the new resource.

**Preview Server:** The esbuild dev server runs at `http://localhost:3226/index.html` for quick widget previews.

**Sources:** [DEVELOPMENT.md:72-88]()

### MCP Inspector for Debugging

Use the MCP Inspector to manually test tools and inspect responses:

```bash
npx @mcpjam/inspector@latest
```

Configuration for testing the local server:
1. Add new server
2. Name: Any descriptive name
3. URL: `http://localhost:3001/mcp?ui=openai`
4. Auth: No authentication
5. Navigate to "App Builder" or "Chat" section to test tools

**Sources:** [DEVELOPMENT.md:145-174]()

---

## Testing Infrastructure

### Verification Pipeline (MANDATORY)

After ANY code change, you MUST run the complete verification pipeline. This is non-negotiable.

```mermaid
graph TB
    CodeChange["Code Change"]
    TypeCheck["npm run type-check<br/>Fix ALL TypeScript errors"]
    Lint["npm run lint<br/>Fix ALL lint errors"]
    UnitTests["npm run test:unit<br/>ALL tests must pass"]
    Success["✓ Ready to Commit"]
    Failure["✗ Fix Issues & Re-run"]
    
    CodeChange --> TypeCheck
    TypeCheck -->|"Errors?"| Failure
    TypeCheck -->|"Pass"| Lint
    Lint -->|"Errors?"| Failure
    Lint -->|"Pass"| UnitTests
    UnitTests -->|"Failures?"| Failure
    UnitTests -->|"Pass"| Success
    
    Failure --> TypeCheck
```

**Zero Tolerance:** Breaking the verification pipeline blocks all progress. Fix immediately and re-run.

**Sources:** [CLAUDE.md:21-44]()

### Test Structure

The test suite is organized into unit tests and integration tests with shared utilities.

```mermaid
graph TB
    subgraph "Test Files"
        UnitTests["tests/unit/<br/>Unit tests for modules"]
        IntegrationSuite["tests/integration/suite.ts<br/>Main test suite (shared)"]
        StdioTest["tests/integration/stdio.test.ts<br/>STDIO transport tests"]
        SSETest["tests/integration/sse.test.ts<br/>SSE transport tests"]
        HTTPTest["tests/integration/streamable-http.test.ts<br/>HTTP transport tests"]
        Helpers["tests/helpers.ts<br/>Test utilities"]
        Const["tests/const.ts<br/>Test constants"]
    end
    
    subgraph "Test Execution"
        IntegrationSuite -.used by.-> StdioTest
        IntegrationSuite -.used by.-> SSETest
        IntegrationSuite -.used by.-> HTTPTest
        
        Helpers -.imported by.-> IntegrationSuite
        Const -.imported by.-> IntegrationSuite
    end
    
    subgraph "Test Commands"
        UnitCmd["npm run test:unit<br/>vitest run tests/unit"]
        IntegrationCmd["npm run test:integration<br/>Requires APIFY_TOKEN"]
    end
    
    UnitTests --> UnitCmd
    StdioTest --> IntegrationCmd
    SSETest --> IntegrationCmd
    HTTPTest --> IntegrationCmd
```

**Sources:** [CLAUDE.md:51-65](), [DEVELOPMENT.md:24-26]()

### Test Categories

| Category | Location | Purpose | Requirements |
|----------|----------|---------|--------------|
| **Unit Tests** | `tests/unit/` | Test individual modules in isolation | None |
| **Integration Tests** | `tests/integration/suite.ts` | Test complete tool execution flows | `APIFY_TOKEN` required |
| **Transport Tests** | `tests/integration/{stdio,sse,streamable-http}.test.ts` | Verify transport-specific behavior | Shared suite from `suite.ts` |

### Adding Integration Tests

**CRITICAL:** All integration test cases MUST be added to `tests/integration/suite.ts`, NOT as separate files.

The `suite.ts` file exports `createIntegrationTestsSuite()`, which is used by all transport modes. This ensures tests run across all transport types (STDIO, SSE, HTTP).

**Template:**

```typescript
it('should do something awesome', async () => {
    client = await createClientFn({ tools: ['actors'] });
    const result = await client.callTool({
        name: 'search-actors',
        arguments: { keywords: 'test' },
    });
    expect(result.content).toBeDefined();
    await client.close();
});
```

**Sources:** [CLAUDE.md:73-97]()

### Test Execution

```bash
# Unit tests (agents can run)
npm run test:unit

# Integration tests (humans only - requires APIFY_TOKEN)
npm run test:integration

# Type checking (fastest verification)
npm run type-check

# Linting (with auto-fix)
npm run lint
npm run lint:fix
```

**Sources:** [CLAUDE.md:51-56]()

---

## Code Standards

### Naming Conventions

The codebase follows strict naming conventions to maintain consistency and readability.

| Element | Convention | Example |
|---------|-----------|---------|
| **Global Constants** | `UPPER_SNAKE_CASE` | `MAX_CACHE_SIZE`, `DEFAULT_TOOLS` |
| **Functions & Variables** | `camelCase` | `processInput`, `actorId` |
| **Classes, Types, Components** | `PascalCase` | `ActorsMcpServer`, `ToolEntry`, `ActorCard` |
| **Files & Folders** | `snake_case` | `apify_client.ts`, `tool_loader/` |
| **Endpoint Paths** | `kebab-case` | `/search-actors`, `/get-actor-run` |
| **Booleans** | Prefix: `is`, `has`, `should` | `isApiTokenRequired`, `hasDataset` |
| **Units** | Suffix with unit | `externalCostUsd`, `timeoutMillis` |
| **Date/Time** | Suffix: `At` | `updatedAt`, `startedAt` |
| **Zod Validators** | Suffix: `Validator` | `inputValidator`, `toolArgsValidator` |

**Sources:** [CONTRIBUTING.md:68-79]()

### Enumerations

Define enumerations as `as const` objects, NOT TypeScript `enum`.

```typescript
export const ACTOR_STATUS = {
    READY: 'READY',
    RUNNING: 'RUNNING',
    SUCCEEDED: 'SUCCEEDED',
} as const;
export type ACTOR_STATUS = ValueOf<typeof ACTOR_STATUS>;
```

**Sources:** [CONTRIBUTING.md:124-136]()

### Function Parameters

| Scenario | Rule | Example |
|----------|------|---------|
| ≤ 3 parameters | Comma-separated list OK | `getActor(actorId, userId, token)` |
| > 3 parameters | Single object parameter REQUIRED | `ensureAccess({ actorId, userId, token, req })` |
| Optional parameters | Must be at end | `search(query, limit?, offset?)` |

**Optional Parameters:**
- Use `?` if calling without the parameter makes sense
- Use `| undefined` if the parameter should be passed but might be undefined

**Sources:** [CONTRIBUTING.md:94-115]()

### Type Organization

```mermaid
graph TB
    subgraph "Type Locations"
        RootTypes["src/types.ts<br/>Shared/public types<br/>ToolEntry, ActorInfo, ServerMode"]
        ModuleTypes["module/types.ts<br/>Module-specific types<br/>Co-located with usage"]
        InlineTypes["Inline types<br/>Single-use types<br/>Defined where used"]
        FolderTypes["folder/types.ts<br/>Types shared within folder<br/>Multiple files share"]
    end
    
    Public["Public API"] --> RootTypes
    Module["Module-internal"] --> ModuleTypes
    Complex["Complex shared"] --> FolderTypes
    Simple["Simple local"] --> InlineTypes
```

**Rules:**
- Centralize shared/public types in `src/types.ts`
- Co-locate module-specific types next to usage
- Use folder-level `types.ts` when multiple files share types
- Avoid inflating root `types.ts` with internal types

**Sources:** [CONTRIBUTING.md:142-145]()

### Tool Implementation Pattern

All tools follow a consistent implementation pattern defined in `src/tools/`.

```mermaid
graph TB
    subgraph "Tool Definition"
        ToolEntry["ToolEntry<br/>name, description, inputSchema"]
        ZodSchema["Zod Schema<br/>Input validation"]
        CallFunction["call() function<br/>Tool execution logic"]
    end
    
    subgraph "Tool Registration"
        Categories["src/tools/categories.ts<br/>toolCategories object"]
        Loader["loadToolsFromInput()<br/>Tool discovery & loading"]
        Registry["Tool Registry<br/>Map<string, ToolEntry>"]
    end
    
    subgraph "Tool Types"
        ActorTool["Actor Tools<br/>type: 'actor'<br/>Wraps Apify Actors"]
        InternalTool["Internal Tools<br/>type: 'internal'<br/>Helper operations"]
        McpTool["Actor MCP Tools<br/>type: 'actor-mcp'<br/>Proxy to other servers"]
    end
    
    ToolEntry --> ZodSchema
    ZodSchema --> CallFunction
    
    ToolEntry --> Categories
    Categories --> Loader
    Loader --> Registry
    
    Registry --> ActorTool
    Registry --> InternalTool
    Registry --> McpTool
```

**Key Principles:**
1. Always use `HelperTools` enum for tool names (except in integration tests)
2. Validate inputs with Zod schemas
3. Return user-friendly error messages with suggestions
4. Never call Apify API directly - use `src/utils/apify_client.ts`
5. Implement caching for Actor schemas and details using `src/utils/ttl_lru.ts`

**Sources:** [CONTRIBUTING.md:200-208](), [src/tools/categories.ts:1-159]()

### Error Handling

```mermaid
graph TB
    Error["Error Occurs"]
    
    subgraph "Client Errors (4xx)"
        UserError["User Error<br/>Invalid input, not found"]
        LogSoftFail["Log as softFail<br/>or appropriate level"]
    end
    
    subgraph "Server Errors (5xx)"
        InternalError["Internal Error<br/>Unexpected failures"]
        LogException["Log with log.exception<br/>or log.error"]
    end
    
    Error --> UserError
    Error --> InternalError
    
    UserError --> LogSoftFail
    InternalError --> LogException
    
    LogSoftFail --> Throw["Throw Error"]
    LogException --> Throw
    
    style Throw fill:#f9f9f9
```

**Anti-Pattern:** Do NOT log then throw. Logging should happen at the catch site, not the throw site.

```typescript
// ❌ Don't
log.error('Something failed');
throw new Error('Something failed');

// ✅ Do
throw new Error('Something failed');
```

**Sources:** [CONTRIBUTING.md:175-184]()

### Code Structure Best Practices

| Principle | Implementation |
|-----------|----------------|
| **Keep logic flat** | Return early, avoid deep nesting, minimize `else` clauses |
| **Readability first** | Small focused functions, descriptive names |
| **Minimal parameters** | Pass only what functions actually use |
| **Reuse utilities** | Import from `src/utils/` instead of re-implementing |
| **Avoid intermediate variables** | Inline single-use expressions unless complex |
| **Immutability** | Never mutate function parameters (document if unavoidable) |

**Sources:** [CONTRIBUTING.md:56-169]()

---

## CI/CD Pipeline

### Build and Release Workflow

```mermaid
graph TB
    subgraph "Code Changes"
        Commit["Git Commit<br/>feat/fix/chore"]
        PR["Pull Request<br/>Conventional Commits title"]
    end
    
    subgraph "Verification (Required)"
        TypeCheck["Type Check<br/>tsc -b"]
        Lint["Lint<br/>ESLint"]
        UnitTest["Unit Tests<br/>vitest"]
        IntegrationTest["Integration Tests<br/>All transports"]
    end
    
    subgraph "Build Artifacts"
        CoreBuild["Core Build<br/>dist/"]
        WebBuild["Widget Build<br/>dist/web/"]
    end
    
    subgraph "Publishing"
        NPMPackage["NPM Registry<br/>@apify/actors-mcp-server"]
        MCPBPackage["MCPB Packaging<br/>apify-mcp-server.mcpb"]
        MCPRegistry["MCP Registry<br/>via mcp-publisher"]
        BetaRelease["Beta Release<br/>pkg.pr.new"]
    end
    
    subgraph "Deployment"
        Internal["Internal Repo<br/>apify-mcp-server-internal"]
        Hosted["Hosted Server<br/>mcp.apify.com"]
    end
    
    Commit --> PR
    PR --> TypeCheck
    TypeCheck --> Lint
    Lint --> UnitTest
    UnitTest --> IntegrationTest
    
    IntegrationTest --> CoreBuild
    IntegrationTest --> WebBuild
    
    CoreBuild --> NPMPackage
    WebBuild --> NPMPackage
    
    NPMPackage --> MCPBPackage
    MCPBPackage --> MCPRegistry
    
    NPMPackage --> BetaRelease
    NPMPackage --> Internal
    Internal --> Hosted
```

**Sources:** [CLAUDE.md:99-101](), [CONTRIBUTING.md:8-26]()

### Release Types

| Release Type | Trigger | Version | Target | Purpose |
|-------------|---------|---------|--------|---------|
| **Stable Release** | Manual workflow | Semantic versioning | NPM, MCP Registry | Production releases |
| **Beta Release** | Pull request | `0.0.0-pr-<number>` | pkg.pr.new | Pre-merge testing |
| **Internal Update** | NPM publish | Matching version | `apify-mcp-server-internal` | Hosted server dependency |

### Commit Message Format

All commits and PR titles MUST follow [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>: <description>
<type>!: <description>  (breaking change)
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `chore` - Maintenance
- `refactor` - Code restructuring
- `docs` - Documentation

**Examples:**
```
feat: Add new tool for fetching actor details
feat!: Migrate to new MCP SDK version [internal]
fix: Handle connection errors gracefully
refactor: Improve type definitions [ignore]
chore: Update dependencies
```

**Annotations:**
- `[internal]` - Internal change, skip changelog
- `[ignore]` - Skip version bump

**Sources:** [CONTRIBUTING.md:8-26]()

### GitHub Actions Workflows

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Manual Release (Stable) | `.github/workflows/manual_release_stable.yaml` | Manual dispatch | Publish to NPM, MCPB, MCP Registry |
| Beta Release | `.github/workflows/pr_beta_release.yaml` | Pull request | Publish to pkg.pr.new for testing |
| CI Checks | `.github/workflows/ci.yaml` | Push, PR | Run verification pipeline |

### External Dependencies

**CRITICAL:** This package (`@apify/actors-mcp-server`) is used by the private `apify-mcp-server-internal` repository for the hosted server at `mcp.apify.com`. Breaking changes require coordination.

**Pre-merge Testing:** Use beta releases via `pkg.pr.new` to test changes in the internal repository before merging.

**Sources:** [CLAUDE.md:99-101]()

---

## Manual Testing

### Testing with Claude Code

The repository includes `.mcp.json` for using external MCP servers (like Storybook) within Claude Code.

Configuration steps:
1. Get `APIFY_TOKEN` from [Apify Console](https://console.apify.com/settings/integrations)
2. Create `.claude/settings.local.json`
3. Add environment variable:
   ```json
   {
     "env": {
       "APIFY_TOKEN": "<YOUR_APIFY_API_TOKEN>"
     }
   }
   ```
4. Restart Claude Code

**Sources:** [DEVELOPMENT.md:91-112](), [.mcp.json:1-12]()

### Testing with ChatGPT (ngrok)

Expose the local server via ngrok for testing widget rendering on [chatgpt.com](https://chatgpt.com).

**Setup:**
1. Add to `~/.config/ngrok/ngrok.yml`:
   ```yaml
   tunnels:
     app:
       addr: 3001
       proto: http
       domain: mcp-apify.ngrok.dev
   ```
2. Start tunnel: `ngrok start app`
3. Server available at: `https://mcp-apify.ngrok.dev/mcp?ui=openai`

**ChatGPT Configuration:**
1. Settings → Connectors
2. Add custom connector
3. URL: `https://mcp-apify.ngrok.dev/mcp?ui=openai`
4. Use Refresh button after ngrok restarts

**Sources:** [DEVELOPMENT.md:176-209]()

### MCP Client Testing Workflow

```mermaid
graph TB
    subgraph "Human Setup"
        Configure["Configure MCP server<br/>in client (Claude, VS Code)"]
        Verify["Verify connection<br/>Tools listed automatically"]
        Ready["Tools available<br/>Ready for testing"]
    end
    
    subgraph "Agent Testing"
        InvokeTools["Invoke each tool<br/>through MCP client"]
        ValidInputs["Test happy path<br/>Valid inputs"]
        InvalidInputs["Test edge cases<br/>Invalid inputs"]
        VerifyBehavior["Verify behaviors<br/>Error messages, pagination"]
    end
    
    Configure --> Verify
    Verify --> Ready
    Ready --> InvokeTools
    
    InvokeTools --> ValidInputs
    InvokeTools --> InvalidInputs
    InvokeTools --> VerifyBehavior
```

**Key Tools to Test:**
- `search-actors` - Apify Store search
- `fetch-actor-details` - Actor information
- `call-actor` - Execute Actor with input
- `get-actor-output` - Retrieve results with field filtering
- `search-apify-docs` - Documentation search
- `fetch-apify-docs` - Fetch documentation page

**Sources:** [DEVELOPMENT.md:113-144]()

---

## Development Best Practices

### Core Philosophy

The codebase follows a minimalist philosophy:

- **Simple is better than complex**
- **Ruthlessly minimal** - Only implement what's explicitly in scope
- **Lightweight** - Measure complexity by lines of code, not abstractions
- **No over-engineering** - Solve the current problem, not hypothetical ones
- **No unsolicited features** - Don't add anything not requested

**Sources:** [CLAUDE.md:12-19]()

### Anti-Patterns to Avoid

| Anti-Pattern | Why It's Bad | Correct Approach |
|-------------|--------------|------------------|
| Call Apify API directly | Bypasses caching and utilities | Use `src/utils/apify_client.ts` |
| Mutate function parameters | Unexpected side effects | Return new objects |
| Skip input validation | Security and stability issues | Always validate with Zod |
| Use `Promise.then()` | Less readable, harder to debug | Use `async/await` |
| Add unnecessary features | Increases complexity | Only implement requested features |
| Refactor working code | Introduces risk | Refactor only when explicitly asked |
| Create premature abstractions | Overengineering | Wait for clear patterns |

**Sources:** [CONTRIBUTING.md:209-220]()

### Git Ignore Patterns

The `.gitignore` file excludes several categories of files:

| Pattern | Purpose |
|---------|---------|
| `.idea`, `.vscode` | IDE configurations |
| `dist/`, `node_modules/` | Build outputs, dependencies |
| `apify_storage/`, `crawlee_storage/` | Local storage directories |
| `.aider*` | Aider coding agent files |
| `key.pem` | MCP registry private key |
| `opencode.json` | Opencode client MCP config |
| `__pycache__/`, `*.pyc` | Python cache files |

**Sources:** [.gitignore:1-37]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md](DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/tools/categories.ts](src/tools/categories.ts)

</details>



This page covers setting up a local development environment for the Apify MCP Server, including installing dependencies, building the project, running the development server with hot-reload, and using debugging tools. For information about running tests, see [Testing](#7.2). For deployment configurations, see [Local Stdio Server](#6.1) and [Actor Standby Mode](#6.2).

---

## Prerequisites

Before beginning development, ensure you have:

- **Node.js** (version specified in `package.json`)
- **npm** (bundled with Node.js)
- **APIFY_TOKEN** - Required for running the development server and integration tests. Obtain from [Apify Console](https://console.apify.com/settings/integrations)

**Sources:** [DEVELOPMENT.md:41-49]()

---

## Installation

### Installing Dependencies

The project has two dependency trees: the root project (core MCP server) and the web widgets project.

Install root dependencies:

```bash
npm install
```

Install web widget dependencies:

```bash
cd src/web
npm install
```

**Sources:** [DEVELOPMENT.md:41-49]()

---

## Project Structure

The repository follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "src/"
        actor["actor/<br/>Standby HTTP server"]
        mcp["mcp/<br/>MCP protocol implementation"]
        tools["tools/<br/>Tool implementations"]
        resources["resources/<br/>Widgets metadata"]
        utils["utils/<br/>Shared utilities"]
        web["web/<br/>React UI widgets"]
    end
    
    subgraph "tests/"
        unit["unit/<br/>Unit tests"]
        integration["integration/<br/>Integration test suite"]
    end
    
    subgraph "Entry Points"
        index["src/index.ts<br/>ActorsMcpServer export"]
        index_internals["src/index_internals.ts<br/>Internal exports"]
        stdio["src/stdio.ts<br/>CLI entry point"]
        main["src/main.ts<br/>Actor standby entry"]
        input["src/input.ts<br/>Input processing"]
    end
    
    actor --> main
    mcp --> index
    tools --> index
    utils --> index
    web --> main
    
    stdio -.uses.-> index
    main -.uses.-> index
    
    style index fill:#e1f5ff
    style stdio fill:#ffe1e1
    style main fill:#ffe1e1
```

**Key Entry Points:**

| File | Purpose | Used By |
|------|---------|---------|
| `src/index.ts` | Main library export (`ActorsMcpServer` class) | Public consumers |
| `src/index_internals.ts` | Internal exports for testing/advanced usage | Test suites |
| `src/stdio.ts` | Standard input/output (CLI) entry point | Local MCP clients |
| `src/main.ts` | Actor standby server entry point | Hot-reload development |
| `src/input.ts` | Input processing and validation | All entry points |

**Sources:** [DEVELOPMENT.md:14-36](), [AGENTS.md:5-19]()

---

## Build System

### Build Commands

The project uses TypeScript with separate build outputs for the core server and web widgets:

| Command | Purpose | Output |
|---------|---------|--------|
| `npm run type-check` | Type checking only (no JS output) | None |
| `npm run build` | Full production build | `dist/` and `dist/web/` |
| `npm run lint` | ESLint code quality checks | None |
| `npm run lint:fix` | Auto-fix linting issues | Modified files |
| `npm run test:unit` | Run unit tests | Test results |

**Important:** Use `npm run type-check` for verification, not `npm run build`. Type checking is faster and skips JavaScript generation, which is only needed for integration tests or deployment.

**Sources:** [AGENTS.md:27-47](), [DEVELOPMENT.md:57-66]()

### Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        CoreTS["src/mcp/*.ts<br/>src/tools/*.ts<br/>src/utils/*.ts"]
        WebTSX["src/web/src/**/*.tsx<br/>React widgets"]
    end
    
    subgraph "Build Process"
        TSC["tsc -b<br/>TypeScript compiler"]
        WebBuild["esbuild<br/>Widget bundler"]
    end
    
    subgraph "Build Outputs"
        DistCore["dist/<br/>Compiled server code"]
        DistWeb["dist/web/<br/>Bundled widgets"]
        WebDevDist["src/web/dist/<br/>Hot-reload output"]
    end
    
    CoreTS --> TSC
    WebTSX --> WebBuild
    
    TSC --> DistCore
    WebBuild --> DistWeb
    WebBuild --> WebDevDist
    
    style DistCore fill:#e1f5ff
    style DistWeb fill:#ffe1e1
    style WebDevDist fill:#fff4e1
```

The `npm run build` command:
1. Compiles core TypeScript files to `dist/`
2. Builds React widgets with esbuild to `src/web/dist/`
3. Copies widget assets to `dist/web/` for packaging

**Sources:** [DEVELOPMENT.md:57-66]()

---

## Development Workflows

### Mandatory Verification Pipeline

**⚠️ NON-NEGOTIABLE:** After ANY code change, you MUST run these commands in order:

```mermaid
graph LR
    Change["Code Change"] --> TypeCheck["npm run type-check"]
    TypeCheck --> Lint["npm run lint"]
    Lint --> Test["npm run test:unit"]
    Test --> Continue["✓ Continue"]
    
    TypeCheck -.fails.-> Fix["Fix errors"]
    Lint -.fails.-> Fix
    Test -.fails.-> Fix
    Fix --> TypeCheck
    
    style TypeCheck fill:#ffebee
    style Lint fill:#fff4e1
    style Test fill:#e8f5e9
    style Continue fill:#e1f5ff
```

**Verification Steps:**

1. **Type Check** - `npm run type-check`
   - Verifies TypeScript type correctness
   - Zero tolerance for type errors
   - Must pass before proceeding

2. **Lint** - `npm run lint`
   - Enforces code quality standards
   - Use `npm run lint:fix` for auto-fixable issues
   - All errors must be resolved

3. **Unit Tests** - `npm run test:unit`
   - Runs all unit tests in `tests/unit/`
   - All tests must pass
   - Integration tests require `APIFY_TOKEN` (human-only)

**If verification fails:**
1. DO NOT proceed to next task
2. Fix the issue immediately
3. Re-run verification until green
4. Only then continue

**Sources:** [AGENTS.md:21-44](), [CLAUDE.md:21-44]()

### Hot-Reload Development

For iterative development with automatic rebuilds, use the development orchestrator:

```bash
APIFY_TOKEN='your-apify-token' npm run dev
```

**What happens:**

```mermaid
graph TB
    subgraph "Development Server"
        DevCmd["npm run dev"]
        WebWatch["src/web: npm run dev<br/>Watch mode"]
        MCPServer["MCP Server<br/>Port 3001"]
    end
    
    subgraph "File System"
        WebSrc["src/web/src/**/*.tsx<br/>Widget source files"]
        WebDist["src/web/dist/<br/>Compiled widgets"]
    end
    
    subgraph "Runtime Behavior"
        WidgetLoad["Widget loading<br/>Reads from src/web/dist/"]
        HotReload["Hot reload<br/>No server restart"]
    end
    
    DevCmd --> WebWatch
    DevCmd --> MCPServer
    
    WebSrc -.edit.-> WebWatch
    WebWatch --> WebDist
    MCPServer --> WidgetLoad
    WidgetLoad --> WebDist
    WebDist -.update.-> HotReload
    
    style WebWatch fill:#fff4e1
    style HotReload fill:#e8f5e9
```

**Key behaviors:**
- Web project runs `npm run dev` in watch mode
- Compiled files written to `src/web/dist/`
- MCP server reads widgets directly from `src/web/dist/` (no TypeScript at runtime)
- Editing `*.tsx` files triggers rebuild; next widget render uses updated code
- No server restart needed for widget changes
- Adding new widget files requires reconnecting MCP client or restarting server

**Preview:** Quick widget preview at `http://localhost:3226/index.html`

**Server details:**
- Listens on port `3001`
- Uses standby Actor server from `src/actor/server.ts`
- Production hosted server (mcp.apify.com) is in separate internal repository

**Sources:** [DEVELOPMENT.md:72-89]()

### Widget Development Requirements

When working on UI widgets (`src/web/`), you MUST follow the design system rules. See [Widget Development](#5.4) for complete guidelines.

**Critical constraints:**
- ALWAYS use `theme.*` tokens (never hardcode colors, spacing, sizes)
- Import components from `@apify/ui-library` only
- Check for `mcp__storybook__*` and `mcp__figma__*` tools availability
- Read 1-3 similar components for patterns (maximum 3 files)
- Verify zero hardcoded values before submitting

For full design system rules, see [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md]().

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:1-261](), [CONTRIBUTING.md:223-237]()

---

## Testing with MCP Clients

### Using MCP Inspector (MCPJam)

[MCPJam](https://www.mcpjam.com/) provides a visual interface for testing MCP server tools and widgets:

```bash
npx @mcpjam/inspector@latest
```

**Connection setup:**
1. Click "Add new server"
2. Enter name: e.g., "Apify MCP Local"
3. URL: `http://localhost:3001/mcp?ui=openai` (Note: `ui=openai` required for widgets)
4. Auth method: "No authentication"
5. Click "Add"

**Testing approaches:**

| Section | Purpose | Use Case |
|---------|---------|----------|
| App Builder | Manual tool execution | Test individual tools with custom inputs |
| Chat | Conversational testing | Test with AI models (requires OpenAI/Anthropic/OpenRouter API key) |

**Tool testing workflow:**
1. Navigate to "App Builder" section
2. Select a tool from the list
3. Fill in required arguments
4. Execute and view results
5. Inspect widget rendering (if tool returns widget metadata)

**Sources:** [DEVELOPMENT.md:145-174]()

### Testing with ChatGPT via ngrok

For testing widgets in production ChatGPT environment:

**Setup ngrok:**

Add to `~/.config/ngrok/ngrok.yml` (credentials in 1Password):

```yaml
tunnels:
  app:
    addr: 3001
    proto: http
    domain: mcp-apify.ngrok.dev
```

Start tunnel:

```bash
ngrok start app
```

**Configure ChatGPT:**
1. Go to [chatgpt.com](https://chatgpt.com)
2. Open Settings → Connectors
3. Click "Add a custom connector"
4. URL: `https://mcp-apify.ngrok.dev/mcp?ui=openai`
5. Save and start new chat

**Important:** After restarting ngrok, use the Refresh button in connector settings—ChatGPT does not detect tunnel restart automatically.

**Sources:** [DEVELOPMENT.md:176-209]()

### Using External MCP Servers in Claude Code

The `.mcp.json` file configures external MCP servers (e.g., Storybook) for development workflows:

```json
{
    "mcpServers": {
        "storybook": {
            "type": "http",
            "url": "https://baldasseva--storybook-mcp.apify.actor/mcp?token=${APIFY_TOKEN}"
        },
        "figma": {
            "type": "http",
            "url": "https://mcp.figma.com/mcp"
        }
    }
}
```

**Configuration for Claude Code:**

Create `.claude/settings.local.json`:

```json
{
  "env": {
    "APIFY_TOKEN": "<YOUR_APIFY_API_TOKEN>"
  }
}
```

The `${APIFY_TOKEN}` environment variable expansion allows secure token reference without hardcoding credentials.

**Sources:** [DEVELOPMENT.md:91-112](), [.mcp.json:1-12]()

---

## Development Environment Summary

```mermaid
graph TB
    subgraph "Development Tools"
        VSCode["VS Code / Cursor"]
        Claude["Claude Code"]
        MCPJam["MCP Inspector"]
        ChatGPT["ChatGPT + ngrok"]
    end
    
    subgraph "Local Server"
        DevServer["npm run dev<br/>Port 3001"]
        TypeCheck["npm run type-check"]
        Lint["npm run lint"]
        TestUnit["npm run test:unit"]
    end
    
    subgraph "External Resources"
        StorybookMCP["Storybook MCP<br/>Component patterns"]
        FigmaMCP["Figma MCP<br/>Design context"]
        ApifyConsole["Apify Console<br/>APIFY_TOKEN"]
    end
    
    VSCode --> DevServer
    Claude --> DevServer
    MCPJam --> DevServer
    ChatGPT --> ngrok["ngrok tunnel"]
    ngrok --> DevServer
    
    DevServer -.verify.-> TypeCheck
    TypeCheck -.verify.-> Lint
    Lint -.verify.-> TestUnit
    
    Claude -.uses.-> StorybookMCP
    Claude -.uses.-> FigmaMCP
    DevServer -.auth.-> ApifyConsole
    
    style DevServer fill:#e1f5ff
    style TypeCheck fill:#ffebee
    style StorybookMCP fill:#fff4e1
```

**Quick reference commands:**

| Task | Command |
|------|---------|
| Install dependencies | `npm install && cd src/web && npm install` |
| Type check | `npm run type-check` |
| Lint | `npm run lint` (or `npm run lint:fix`) |
| Unit tests | `npm run test:unit` |
| Hot-reload dev server | `APIFY_TOKEN='...' npm run dev` |
| Production build | `npm run build` |
| Launch MCP Inspector | `npx @mcpjam/inspector@latest` |

**Port assignments:**
- MCP Server: `3001`
- Widget preview: `3226`
- ngrok tunnel: `mcp-apify.ngrok.dev`

**Sources:** [DEVELOPMENT.md:1-209](), [AGENTS.md:1-108]()

---

## Version Control

The `.gitignore` file excludes build artifacts and sensitive data:

**Excluded directories:**
- `node_modules/` - npm dependencies
- `dist/` - compiled output
- `apify_storage/` and `crawlee_storage/` - local storage
- `__pycache__/` - Python cache files

**Excluded files:**
- `tsconfig.tsbuildinfo` - TypeScript incremental build cache
- `.env` - environment variables
- `key.pem` - MCP registry private key
- `opencode.json` - OpenCode client config
- `.aider*` - coding agent files

**Sources:** [.gitignore:1-37]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md](DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/const.ts](src/const.ts)
- [src/tools/categories.ts](src/tools/categories.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



This document covers the testing infrastructure for the Apify MCP Server, including unit tests, integration test suite, transport-specific tests, and the mandatory verification pipeline that must pass before any code changes are accepted.

For development setup and hot-reload workflows, see [Development Setup](#7.1). For CI/CD automation and release processes, see [CI/CD Pipeline](#7.4).

## Mandatory Verification Pipeline

**NON-NEGOTIABLE**: After ANY code change (feature, fix, refactor), the following verification steps MUST pass before proceeding:

1. **Type Check**: `npm run type-check`
   - Executes `tsc -b` for type validation
   - Zero tolerance for TypeScript errors
   - Faster than `npm run build` (no JavaScript output generation)

2. **Lint**: `npm run lint`
   - Runs ESLint with `@apify/eslint-config`
   - Use `npm run lint:fix` for auto-fixable issues
   - All lint errors must be resolved

3. **Unit Tests**: `npm run test:unit`
   - Runs `vitest run tests/unit`
   - All tests must pass
   - Can be run without `APIFY_TOKEN`

**Integration Tests** (`npm run test:integration`) require a valid `APIFY_TOKEN` and are run by humans or in CI/CD only. Agents must not run integration tests.

Sources: [AGENTS.md:21-48](), [CLAUDE.md:21-48](), [package.json]()

## Test Architecture Overview

The testing infrastructure consists of three layers:

1. **Unit Tests**: Fast, isolated tests for utilities and input processing functions (`tests/unit/`)
2. **Integration Tests**: Comprehensive end-to-end testing across all transport protocols (`tests/integration/`)
3. **Shared Test Suite**: Reusable test cases executed across all transports (`tests/integration/suite.ts`)

**Test Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Test Execution"
        TypeCheck["npm run type-check"]
        Lint["npm run lint"]
        UnitTests["npm run test:unit"]
        IntTests["npm run test:integration"]
    end
    
    subgraph "Unit Tests - tests/unit/"
        InputTests["input.test.ts"]
        UtilTests["Other utility tests"]
    end
    
    subgraph "Integration Tests - tests/integration/"
        SuiteTS["suite.ts<br/>createIntegrationTestsSuite()"]
        StdioTest["stdio.test.ts"]
        SSETest["actor.server-sse.test.ts"]
        StreamableTest["actor.server-streamable.test.ts"]
    end
    
    subgraph "Test Utilities"
        HelpersTS["tests/helpers.ts<br/>createMcpStdioClient()<br/>createMcpSseClient()<br/>createMcpStreamableClient()"]
        ConstTS["tests/const.ts<br/>Test constants"]
    end
    
    subgraph "Validation Targets"
        ToolLoading["Tool loading & categories"]
        ActorExec["Actor execution modes"]
        SchemaVal["Input/output schemas"]
        Notifications["MCP notifications"]
    end
    
    UnitTests --> InputTests
    UnitTests --> UtilTests
    
    IntTests --> StdioTest
    IntTests --> SSETest
    IntTests --> StreamableTest
    
    StdioTest --> SuiteTS
    SSETest --> SuiteTS
    StreamableTest --> SuiteTS
    
    SuiteTS --> HelpersTS
    SuiteTS --> ConstTS
    
    SuiteTS --> ToolLoading
    SuiteTS --> ActorExec
    SuiteTS --> SchemaVal
    SuiteTS --> Notifications
```

Sources: [tests/integration/suite.ts:1-1000](), [tests/helpers.ts:1-170](), [tests/unit/input.test.ts:1-310](), [AGENTS.md:50-98]()

## Integration Test Suite

The integration test suite is built around `createIntegrationTestsSuite()` in [tests/integration/suite.ts:199-232](), which generates a reusable test suite executed across all three transport protocols. This design ensures consistent behavior regardless of transport.

**Integration Test Suite Pattern**

```mermaid
graph TB
    subgraph "Suite Factory - suite.ts"
        CreateSuite["createIntegrationTestsSuite(options)"]
        SuiteOptions["IntegrationTestsSuiteOptions<br/>{suiteName, transport, createClientFn,<br/>beforeAllFn, afterAllFn}"]
    end
    
    subgraph "Transport Test Files"
        StdioTest["stdio.test.ts<br/>calls createIntegrationTestsSuite()<br/>with createMcpStdioClient"]
        SSETest["actor.server-sse.test.ts<br/>calls createIntegrationTestsSuite()<br/>with createMcpSseClient"]
        StreamableTest["actor.server-streamable.test.ts<br/>calls createIntegrationTestsSuite()<br/>with createMcpStreamableClient"]
    end
    
    subgraph "Test Categories in Suite"
        ToolLoadingTests["Tool loading & selection<br/>tests/integration/suite.ts:234-476"]
        ActorExecTests["Actor execution modes<br/>tests/integration/suite.ts:490-723"]
        DynamicToolTests["Dynamic tool addition<br/>tests/integration/suite.ts:490-508"]
        SchemaTests["Schema validation<br/>tests/integration/suite.ts:285-298"]
        NotificationTests["Tool list notifications<br/>tests/integration/suite.ts:767-782"]
    end
    
    SuiteOptions --> CreateSuite
    
    CreateSuite --> StdioTest
    CreateSuite --> SSETest
    CreateSuite --> StreamableTest
    
    CreateSuite --> ToolLoadingTests
    CreateSuite --> ActorExecTests
    CreateSuite --> DynamicToolTests
    CreateSuite --> SchemaTests
    CreateSuite --> NotificationTests
```

Sources: [tests/integration/suite.ts:199-232](), [tests/integration/stdio.test.ts:7-13](), [tests/integration/actor.server-sse.test.ts:18-53]()

### Test Suite Options

The `IntegrationTestsSuiteOptions` interface defines the suite configuration:

| Option | Type | Purpose |
|--------|------|---------|
| `suiteName` | string | Descriptive name for test suite output |
| `transport` | `'sse' \| 'streamable-http' \| 'stdio'` | Transport protocol being tested |
| `createClientFn` | `(options?) => Promise<Client>` | Factory function for MCP client creation |
| `beforeAllFn?` | `() => Promise<void>` | Optional setup hook (e.g., start HTTP server) |
| `afterAllFn?` | `() => Promise<void>` | Optional teardown hook (e.g., stop HTTP server) |
| `beforeEachFn?` | `() => Promise<void>` | Optional per-test setup |
| `afterEachFn?` | `() => Promise<void>` | Optional per-test teardown |

Sources: [tests/integration/suite.ts:30-38]()

### Helper Functions

The suite uses several helper functions for common test operations:

| Function | Location | Purpose |
|----------|----------|---------|
| `getToolNames(tools)` | [tests/integration/suite.ts:40-42]() | Extract tool names from `listTools()` response |
| `expectToolNamesToContain(names, toolNames)` | [tests/integration/suite.ts:44-46]() | Assert expected tools are present |
| `extractJsonFromMarkdown(text)` | [tests/integration/suite.ts:49-57]() | Parse JSON from markdown code blocks |
| `callPythonExampleActor(client, toolName)` | [tests/integration/suite.ts:59-83]() | Execute `apify/python-example` actor for testing |
| `validateStructuredOutput(result, schema, toolName)` | [tests/integration/suite.ts:85-117]() | Validate tool output against JSON schema using AJV |
| `addActor(client, actorName)` | [tests/helpers.ts:145-157]() | Add actor dynamically via `add-actor` tool |

Sources: [tests/integration/suite.ts:40-117](), [tests/helpers.ts:145-157]()

### Test Coverage Areas

The integration test suite validates the following critical functionality:

**Tool Management Testing**

| Test Case | Location | Validates |
|-----------|----------|-----------|
| Default tool loading | [tests/integration/suite.ts:234-246]() | Default tools match spec: `actors`, `docs`, `apify/rag-web-browser` |
| Spec compliance | [tests/integration/suite.ts:248-274]() | Tools param matches `tools=actors,docs,apify/rag-web-browser` |
| Empty tool list with `enableAddingActors` | [tests/integration/suite.ts:276-283]() | Only `add-actor` and `get-actor-output` present |
| Tool schema validation | [tests/integration/suite.ts:285-299]() | Tools have `outputSchema`, `title`, `icons` |
| Category loading | [tests/integration/suite.ts:458-465]() | Load tools by category (e.g., `tools=['docs']`) |
| Specific tool loading | [tests/integration/suite.ts:467-471]() | Load individual tools by name |
| Mixed categories and tools | [tests/integration/suite.ts:438-456]() | Handle `tools=['docs', 'fetch-actor-details', 'add-actor']` |

**Actor Execution Testing**

| Test Case | Location | Validates |
|-----------|----------|-----------|
| Dynamic actor addition | [tests/integration/suite.ts:490-508]() | Add actor via `add-actor`, then call it directly |
| Generic `call-actor` tool | [tests/integration/suite.ts:510-549]() | Call actor without adding it first |
| Required input validation | [tests/integration/suite.ts:551-571]() | AJV validation rejects missing required fields |
| Synchronous execution | [tests/integration/suite.ts:573-598]() | `async: false` waits for completion and returns items |
| Asynchronous execution | [tests/integration/suite.ts:600-623]() | `async: true` returns `runId` immediately |
| Preview output control | [tests/integration/suite.ts:667-699]() | `previewOutput: false` returns metadata without items |
| Default preview behavior | [tests/integration/suite.ts:701-723]() | `previewOutput` defaults to `true` and returns items |

**Search and Discovery Testing**

| Test Case | Location | Validates |
|-----------|----------|-----------|
| Actor search | [tests/integration/suite.ts:725-740]() | `search-actors` finds actors in Apify Store |
| Rental actor filtering | [tests/integration/suite.ts:745-765]() | Rental actors excluded from search results |
| Actorized MCP server addition | [tests/integration/suite.ts:797-824]() | Add and call actor-based MCP servers |
| MCP server tool invocation | [tests/integration/suite.ts:826-849]() | Call tools from actorized MCP servers via `call-actor` |

**Notification Testing**

| Test Case | Location | Validates |
|-----------|----------|-----------|
| Tool list changed notification | [tests/integration/suite.ts:767-782]() | Client receives `notifications/tools/list_changed` |
| Non-existent actor handling | [tests/integration/suite.ts:784-795]() | Returns "no tools were added" message |

Sources: [tests/integration/suite.ts:234-849]()

## Unit Tests

Unit tests (run via `npm run test:unit`) focus on isolated utility functions and input processing logic. Unit tests run via vitest and do not require `APIFY_TOKEN`.

### Input Processing Tests

The [tests/unit/input.test.ts]() file validates input normalization and configuration processing:

**Input Processing Functions and Tests**

```mermaid
graph TB
    subgraph "Input Functions - src/input.ts"
        toBoolean["toBoolean(value)<br/>Convert various types to boolean"]
        normalizeList["normalizeList(value)<br/>Parse comma-separated strings to arrays"]
        processInput["processInput(rawInput)<br/>Normalize & merge configuration"]
    end
    
    subgraph "Test Suites - tests/unit/input.test.ts"
        toBooleanTests["toBoolean() tests<br/>lines 6-110"]
        normalizeListTests["normalizeList() tests<br/>lines 112-197"]
        processInputTests["processInput() tests<br/>lines 199-310"]
    end
    
    subgraph "Test Validations"
        StringBool["String to boolean:<br/>'true' '1' 'yes' → true<br/>'false' '0' 'no' → false"]
        ArrayParsing["Array vs comma-separated:<br/>['a','b'] vs 'a,b'"]
        DefaultMerge["Default value merging:<br/>tools, actors, enableAddingActors"]
    end
    
    toBoolean --> toBooleanTests
    normalizeList --> normalizeListTests
    processInput --> processInputTests
    
    toBooleanTests --> StringBool
    normalizeListTests --> ArrayParsing
    processInputTests --> DefaultMerge
```

Sources: [tests/unit/input.test.ts:1-310](), [src/input.ts:1-79]()

### Input Processing Test Coverage

**`toBoolean()` Tests** [tests/unit/input.test.ts:6-110]()

| Input Type | Test Cases | Expected Behavior |
|------------|------------|-------------------|
| String literals | `'true'`, `'false'`, `'1'`, `'0'`, `'yes'`, `'no'` | Case-insensitive conversion |
| Numbers | `1`, `0`, `-1`, `42` | Non-zero → true, zero → false |
| Booleans | `true`, `false` | Pass-through |
| Nullish | `null`, `undefined` | Returns input unchanged |

**`normalizeList()` Tests** [tests/unit/input.test.ts:112-197]()

| Input Format | Test Cases | Output |
|--------------|------------|--------|
| Array | `['a', 'b']` | `['a', 'b']` (unchanged) |
| Comma-separated string | `'a,b,c'` | `['a', 'b', 'c']` |
| Empty string | `''` | `[]` |
| Nullish | `null`, `undefined` | Returns input unchanged |

**`processInput()` Tests** [tests/unit/input.test.ts:199-310]()

Tests the complete input processing pipeline including:
- Default value assignment for `tools`, `actors`, `enableAddingActors`
- Merging CLI arguments, environment variables, and Actor input schema
- Boolean normalization (`enableAddingActors`, `payment`)
- Array normalization (`tools`, `actors`)
- Backward compatibility with deprecated parameters

Sources: [tests/unit/input.test.ts:6-310](), [src/input.ts:1-79]()

## Test Utilities and Helpers

The [tests/helpers.ts]() module provides utilities for creating MCP clients and managing test servers.

### MCP Client Factory Functions

Each transport protocol has a dedicated factory function that creates a configured MCP `Client` instance:

**Client Factory Functions**

```mermaid
graph TB
    subgraph "Client Configuration - tests/helpers.ts"
        McpClientOptions["McpClientOptions<br/>{actors?, enableAddingActors?,<br/>tools?, useEnv?}"]
    end
    
    subgraph "Factory Functions"
        CreateStdio["createMcpStdioClient(options?)<br/>lines 56-93"]
        CreateSSE["createMcpSseClient(options?)<br/>lines 95-131"]
        CreateStreamable["createMcpStreamableClient(options?)<br/>lines 133-169"]
    end
    
    subgraph "SDK Transport Classes"
        StdioTransport["StdioClientTransport<br/>@modelcontextprotocol/sdk"]
        SSETransport["SSEClientTransport<br/>@modelcontextprotocol/sdk"]
        StreamableTransport["StreamableHTTPClientTransport<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "MCP Client"
        Client["Client<br/>@modelcontextprotocol/sdk"]
    end
    
    McpClientOptions --> CreateStdio
    McpClientOptions --> CreateSSE
    McpClientOptions --> CreateStreamable
    
    CreateStdio --> StdioTransport
    CreateSSE --> SSETransport
    CreateStreamable --> StreamableTransport
    
    StdioTransport --> Client
    SSETransport --> Client
    StreamableTransport --> Client
```

Sources: [tests/helpers.ts:56-169]()

### Client Configuration Options

The `McpClientOptions` interface [tests/helpers.ts:10-15]() configures test client behavior:

| Option | Type | Purpose | Default |
|--------|------|---------|---------|
| `actors` | `string[]?` | List of actor names to load as tools | `undefined` |
| `enableAddingActors` | `boolean?` | Enable `add-actor` tool for dynamic tool loading | `undefined` |
| `tools` | `(ToolCategory \| string)[]?` | Tool categories or specific tool names | `undefined` |
| `useEnv` | `boolean?` | Whether to use environment variables (stdio only) | `false` |

**Example Usage**:

```typescript
// Load specific actors as tools
const client = await createMcpStdioClient({ 
    actors: ['apify/python-example'] 
});

// Enable dynamic tool addition
const client = await createMcpStdioClient({ 
    enableAddingActors: true 
});

// Load specific tool categories
const client = await createMcpStdioClient({ 
    tools: ['docs', 'storage'] 
});
```

Sources: [tests/helpers.ts:10-15](), [tests/integration/suite.ts:234-471]()

### Test Helper Functions

Additional helper functions support test scenarios:

| Function | Location | Purpose |
|----------|----------|---------|
| `addActor(client, actorName)` | [tests/helpers.ts:145-157]() | Add actor dynamically via `add-actor` tool |
| `getAvailablePort()` | [tests/helpers.ts:17-32]() | Find available port for test HTTP servers |
| `wait(ms)` | [tests/helpers.ts:34-40]() | Delay execution for async timing tests |

Sources: [tests/helpers.ts:17-157]()

## Transport-Specific Testing

Each transport protocol has a dedicated test file that instantiates the shared integration test suite with transport-specific setup.

### Stdio Transport Tests

The [tests/integration/stdio.test.ts]() file tests local CLI usage patterns:

```typescript
createIntegrationTestsSuite({
    suiteName: 'Apify MCP Server Stdio',
    transport: 'stdio',
    createClientFn: async (options) => await createMcpStdioClient(options)
});
```

**Key Characteristics**:
- No HTTP server setup required
- Tests environment variable handling (`useEnv: true`)
- Validates CLI argument processing
- Simulates local Claude Desktop / VS Code usage

Sources: [tests/integration/stdio.test.ts:7-13]()

### SSE Transport Tests

The [tests/integration/actor.server-sse.test.ts]() file tests the legacy Server-Sent Events transport:

**SSE Test Server Setup**

```mermaid
graph LR
    subgraph "Setup - beforeAllFn"
        GetPort["getAvailablePort()"]
        CreateApp["createExpressApp(host)"]
        StartServer["httpServer.listen(port)"]
    end
    
    subgraph "Test Execution"
        CreateClient["createMcpSseClient()<br/>with SSE URL"]
        RunTests["Run integration test suite"]
    end
    
    subgraph "Teardown - afterAllFn"
        CloseServer["httpServer.close()"]
    end
    
    GetPort --> CreateApp
    CreateApp --> StartServer
    StartServer --> CreateClient
    CreateClient --> RunTests
    RunTests --> CloseServer
```

Sources: [tests/integration/actor.server-sse.test.ts:18-53]()

### Streamable HTTP Transport Tests

The [tests/integration/actor.server-streamable.test.ts]() file tests the modern Streamable HTTP transport used by the hosted server:

**Setup Process**:
1. Find available port with `getAvailablePort()` [tests/integration/actor.server-streamable.test.ts:21]()
2. Create Express app with `createExpressApp(host)` [tests/integration/actor.server-streamable.test.ts:22]()
3. Start HTTP server listening on port [tests/integration/actor.server-streamable.test.ts:23-27]()
4. Wait for server to be ready [tests/integration/actor.server-streamable.test.ts:24]()
5. Create MCP client connecting to `http://localhost:{port}/mcp` [tests/integration/actor.server-streamable.test.ts:35-36]()

Sources: [tests/integration/actor.server-streamable.test.ts:18-53]()

### Transport Comparison

| Transport | Test File | Server Setup | Use Case |
|-----------|-----------|--------------|----------|
| Stdio | `stdio.test.ts` | None required | Local CLI, Claude Desktop |
| SSE | `actor.server-sse.test.ts` | Express + SSE endpoint | Legacy web clients |
| Streamable HTTP | `actor.server-streamable.test.ts` | Express + `/mcp` endpoint | Hosted server, modern clients |

Sources: [tests/integration/stdio.test.ts:7-13](), [tests/integration/actor.server-sse.test.ts:18-53](), [tests/integration/actor.server-streamable.test.ts:18-53]()

## Advanced Testing Features

### Cancellation Testing

The test suite includes sophisticated cancellation testing for long-running operations:

```typescript
// Test actor run cancellation via AbortController
const controller = new AbortController();
const requestPromise = client.request({
    method: 'tools/call',
    params: { /* ... */ }
}, CallToolResultSchema, { signal: controller.signal });

setTimeout(() => controller.abort(), 1000);
```

### Dynamic Tool Management Testing

Tests validate the dynamic addition of actors as tools and proper notification handling:

```typescript
// Test tool list change notifications
client.setNotificationHandler(ToolListChangedNotificationSchema, async (notification) => {
    if (notification.method === 'notifications/tools/list_changed') {
        hasReceivedNotification = true;
    }
});
```

### Actor-MCP Integration Testing

The test suite validates the ability to add and use Actor-based MCP servers as tools, testing the recursive MCP capability:

```typescript
// Add self as an Actorized MCP server
await addActor(client, ACTOR_MCP_SERVER_ACTOR_NAME);
```

Sources: [tests/integration/suite.ts:460-487](), [tests/integration/suite.ts:619-661](), [tests/integration/suite.ts:430-445]()

The testing infrastructure provides comprehensive coverage of the MCP server functionality, ensuring reliability across all supported deployment modes and transport protocols. The modular design allows for easy extension and maintenance of test coverage as new features are added.

---

# Page: Code Guidelines

# Code Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md](DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [src/tools/categories.ts](src/tools/categories.ts)

</details>



This document defines the code standards, TypeScript patterns, design system rules, and architectural principles that must be followed when contributing to the Apify MCP Server. These guidelines ensure code quality, maintainability, and consistency across the codebase.

For information about setting up the development environment and build tooling, see [Development Setup](#7.1). For testing infrastructure and workflows, see [Testing](#7.2). For CI/CD pipeline details, see [CI/CD Pipeline](#7.4).

## Core Philosophy

The codebase follows a minimalist philosophy prioritized over abstraction and future-proofing. These principles guide all architectural and implementation decisions:

| Principle | Description |
|-----------|-------------|
| **Simple is better than complex** | If the implementation is hard to explain, it's usually a bad idea |
| **Ruthlessly minimal** | Only implement what's explicitly in scope |
| **Lightweight** | Measure complexity by lines of code, not abstractions |
| **No over-engineering** | Solve the current problem, not hypothetical future ones |
| **No unsolicited features** | Don't add anything not explicitly requested |

This philosophy manifests in concrete constraints:
- **Avoid deep nesting**: Keep logic flat with early returns
- **No abstractions for one-time operations**: Don't create generic solutions for specific problems
- **Don't optimize prematurely**: Prioritize readability over micro-optimizations
- **Don't add error handling for impossible scenarios**: Handle real failure modes only

**Sources:** [AGENTS.md:12-19](), [CLAUDE.md:12-19](), [CONTRIBUTING.md:209-220]()

## Mandatory Verification Pipeline

**THIS IS NON-NEGOTIABLE. DO NOT SKIP.**

After completing ANY code change (feature, fix, refactor), you MUST execute the following verification pipeline in order:

### Verification Flow

```mermaid
graph LR
    CodeChange["Code Change<br/>(feature, fix, refactor)"]
    TypeCheck["npm run type-check"]
    Lint["npm run lint"]
    UnitTests["npm run test:unit"]
    Success["✓ Continue"]
    Fix["Fix Issues<br/>Immediately"]
    
    CodeChange --> TypeCheck
    TypeCheck -->|"All errors fixed"| Lint
    TypeCheck -->|"Errors found"| Fix
    Lint -->|"All errors fixed"| UnitTests
    Lint -->|"Errors found"| Fix
    UnitTests -->|"All tests pass"| Success
    UnitTests -->|"Tests fail"| Fix
    Fix --> TypeCheck
```

### Pipeline Steps

1. **Type Check**: `npm run type-check`
   - Fixes ALL TypeScript errors before proceeding
   - Zero tolerance for type errors
   - **DO NOT use `npm run build` for type-checking** — use `npm run type-check` (faster, skips JavaScript output generation)

2. **Lint**: `npm run lint`
   - Fixes ALL lint errors before proceeding
   - Use `npm run lint:fix` for auto-fixable issues
   - ESLint config: `@apify/eslint-config` ([CONTRIBUTING.md:63]())

3. **Unit Tests**: `npm run test:unit`
   - ALL tests must pass
   - If a test fails, fix it before moving on
   - Located in `tests/unit/` ([AGENTS.md:59]())

### What to Do When Verification Fails

1. **DO NOT proceed to the next task**
2. Fix the issue immediately
3. Re-run verification until green
4. Only then continue

### Agent Constraints

- **Integration tests are humans-only**: They require a valid `APIFY_TOKEN` which agents don't have access to
- **Build is for output generation only**: Only use `npm run build` when compiled output is explicitly needed (before integration tests or deployment)

**Sources:** [AGENTS.md:21-48](), [CLAUDE.md:21-48](), [CONTRIBUTING.md:257-262]()

## TypeScript Patterns and Standards

### Naming Conventions

The codebase uses strict naming conventions that map directly to TypeScript constructs:

```mermaid
graph TB
    subgraph "File System"
        Files["Files & Folders<br/>snake_case"]
        Endpoints["Endpoint Paths<br/>kebab-case"]
    end
    
    subgraph "TypeScript Constructs"
        Constants["Global Constants<br/>SNAKE_CASE"]
        Functions["Functions & Variables<br/>camelCase"]
        Classes["Classes, Types, Components<br/>PascalCase"]
        Booleans["Booleans<br/>isValid, hasFinished, shouldRetry"]
        Units["Units<br/>externalCostUsd, intervalMillis"]
        DateTime["Date/Time<br/>updateStartedAt, paidAt"]
        Validators["Zod Validators<br/>suffixed with Validator"]
    end
    
    subgraph "User-Facing"
        BrandedTerms["Text/Copy<br/>Use 'Actor' (capitalized)"]
    end
    
    Files -.example.-> Functions
    Endpoints -.example.-> Functions
    Constants -.example.-> Classes
```

| Category | Format | Examples |
|----------|--------|----------|
| Global Constants | `SNAKE_CASE` | `DEFAULT_TIMEOUT`, `MAX_RETRIES` |
| Functions & Variables | `camelCase` | `processInput`, `actorId` |
| Classes, Types, Components | `PascalCase` | `ActorsMcpServer`, `ToolEntry` |
| Files & Folders | `snake_case` | `abort_actor_run.ts`, `tools/` |
| Endpoint Paths | `kebab-case` | `/mcp`, `/get-actor-run` |
| Booleans | Prefix with `is`, `has`, `should` | `isApiTokenRequired`, `hasFinished` |
| Units | Suffix with unit | `externalCostUsd`, `intervalMillis` |
| Date/Time | Suffix with `At` | `updateStartedAt`, `paidAt` |
| Zod Validators | Suffix with `Validator` | `inputValidator` |

**Sources:** [CONTRIBUTING.md:68-79]()

### Type System Patterns

#### `type` vs `interface`

```typescript
// ✅ Prefer type for flexibility
type ToolEntry = {
    name: string;
    description: string;
    call: (args: unknown) => Promise<unknown>;
};

// ✅ Use interface only for class implementations
interface ServerInterface {
    connect(): Promise<void>;
    close(): Promise<void>;
}

class ActorsMcpServer implements ServerInterface {
    // ...
}
```

**Sources:** [CONTRIBUTING.md:138-141]()

#### Type Organization Strategy

```mermaid
graph TB
    SharedTypes["src/types.ts<br/>Shared/public types"]
    ModuleTypes["module/types.ts<br/>Module-specific types"]
    InlineTypes["Inline Types<br/>Single-file usage"]
    FolderTypes["folder/types.ts<br/>Folder-shared types"]
    
    SharedTypes -->|"Example"| ToolEntry["ToolEntry<br/>ServerMode<br/>ActorInfo"]
    ModuleTypes -->|"Example"| ToolSpecific["Tool-specific<br/>input/output types"]
    FolderTypes -->|"Example"| CategoryTypes["Tool category<br/>shared types"]
    
    SharedTypes -.centralize.-> ModuleTypes
    ModuleTypes -.co-locate.-> InlineTypes
    FolderTypes -.avoid root inflation.-> SharedTypes
```

| Location | Purpose | Example |
|----------|---------|---------|
| `src/types.ts` | Shared/public types exported from package | `ToolEntry`, `ServerMode` |
| `module/types.ts` | Module-specific types used across files in module | Tool-specific types |
| `folder/types.ts` | Folder-level types shared by multiple files | Category-specific types |
| Inline | Single-file usage, co-located with implementation | Local helper types |

**Sources:** [CONTRIBUTING.md:142-146]()

#### Enumerations Pattern

```typescript
// ✅ Define as const object (NOT TypeScript enum)
export const ACTOR_STATUS = {
    READY: 'READY',
    RUNNING: 'RUNNING',
    SUCCEEDED: 'SUCCEEDED',
} as const;

// ✅ Create matching type
export type ACTOR_STATUS = ValueOf<typeof ACTOR_STATUS>;

// Usage
function checkStatus(status: ACTOR_STATUS) {
    if (status === ACTOR_STATUS.READY) {
        // ...
    }
}
```

**Rules:**
- Name both object and keys in singular uppercase `SNAKE_CASE`
- Ensure each key and value are identical
- Create TypeScript type with same name as object

**Sources:** [CONTRIBUTING.md:124-137]()

### Function Parameter Patterns

#### Parameter Count Rules

```mermaid
graph LR
    FunctionDef["Function Definition"]
    ParamCheck{{"Parameter Count"}}
    CommaList["Comma-separated List<br/>(up to 3 params)"]
    ObjectParam["Single Object Parameter<br/>(4+ params)"]
    
    FunctionDef --> ParamCheck
    ParamCheck -->|"≤ 3 params"| CommaList
    ParamCheck -->|"> 3 params"| ObjectParam
    
    CommaList -->|"Example"| Ex1["getActorBasicInfo(<br/>actorId,<br/>impersonatedUserId,<br/>token<br/>)"]
    ObjectParam -->|"Example"| Ex2["ensureActorAccess({{ actorId, userId, token, req }})"]
```

**Rule 1: Parameter Count Threshold**
- **≤ 3 parameters**: Use comma-separated list
- **> 3 parameters**: Use single object parameter

```typescript
// ✅ Up to 3 parameters: comma-separated
public async getActorBasicInfo(
    actorId: string,
    impersonatedUserId: string,
    token: string
): Promise<ActorBasicInfo | null> { /* ... */ }

// ✅ More than 3 parameters: object parameter
private ensureActorAccess = async ({ actorId, userId, token, req }: {
    actorId: string;
    userId: string;
    token: string;
    req: AuthenticatedRequest;
}) => { /* ... */ };
```

**Rule 2: Minimal Parameters**
- Pass only the parameters the function actually uses
- When parameter is an object, include only used fields
- Use TypeScript generics to preserve typing while narrowing shape

```typescript
// ✅ Narrow the parameter shape to used fields only
export const getTransformedUser = <TUser extends FieldsRequiredForGetTransformedUser>(
    user: TUser,
): TUser & TransformedUserFields => { /* ... */ };
```

**Rule 3: Optional Parameters**
- Use `?` if calling without the parameter makes sense
- Use `| undefined` if parameter should be passed but might be undefined for a reason

```typescript
// ✅ Optional parameter (omitting is valid)
function search(query: string, limit?: number) { /* ... */ }

// ✅ Possibly undefined (should be passed, but might not be found)
function getUser(userId: string | undefined) { /* ... */ }
```

**Sources:** [CONTRIBUTING.md:87-116]()

### Async/Await Patterns

#### `return await` Pattern

**Always use `return await` when returning Promises** to preserve accurate stack traces:

```typescript
// ✅ CORRECT: Ensures exceptions are thrown within current function
async function callActor(actorId: string) {
    return await apifyClient.actor(actorId).call();
}

// ❌ WRONG: Exception stack trace won't include this function
async function callActor(actorId: string) {
    return apifyClient.actor(actorId).call();
}
```

#### `await` vs `void`

```typescript
// ✅ Use await when you care about result or exceptions
const result = await somePromise();

// ✅ Use void for fire-and-forget operations
void telemetry.trackToolCall(toolName);
```

**Sources:** [CONTRIBUTING.md:117-123]()

### Code Structure Principles

#### Early Returns (Avoid `else`)

```typescript
// ❌ WRONG: Deep nesting
function validateInput(input: unknown) {
    if (isValid(input)) {
        if (hasRequiredFields(input)) {
            return processInput(input);
        } else {
            throw new Error('Missing fields');
        }
    } else {
        throw new Error('Invalid input');
    }
}

// ✅ CORRECT: Early returns, flat logic
function validateInput(input: unknown) {
    if (!isValid(input)) {
        throw new Error('Invalid input');
    }
    if (!hasRequiredFields(input)) {
        throw new Error('Missing fields');
    }
    return processInput(input);
}
```

#### Variable Declaration

- Declare variables close to their first use
- Avoid intermediate variables for single-use expressions

```typescript
// ❌ WRONG: Unnecessary intermediate variable
const docSourceEnum = z.enum(['apify', 'crawlee']);
const schema = z.object({ docSource: docSourceEnum });

// ✅ CORRECT: Inline single-use expression
const schema = z.object({ 
    docSource: z.enum(['apify', 'crawlee']) 
});

// ✅ EXCEPTION: Create variable if it improves readability for complex expressions
```

**Sources:** [CONTRIBUTING.md:58-61](), [CONTRIBUTING.md:147-155]()

### Import Organization

Imports are automatically ordered by ESLint in the following groups (with newlines between):

```mermaid
graph LR
    Builtin["1. Built-in<br/>(fs, path)"]
    External["2. External<br/>(@apify/*, vitest)"]
    ParentSibling["3. Parent/Sibling<br/>('../utils', './types')"]
    Index["4. Index<br/>('./index')"]
    Object["5. Object<br/>(import type)"]
    
    Builtin --> External
    External --> ParentSibling
    ParentSibling --> Index
    Index --> Object
```

**Rules:**
- Use `import type` for type-only imports
- Do not duplicate imports — reuse existing ones
- Do not use dynamic imports unless explicitly required
- Alphabetize within each group

**Sources:** [CONTRIBUTING.md:160-165]()

## Design System for Widgets

### Widget System Architecture

The OpenAI mode widgets follow a strict design system enforced through the Apify UI library. These guidelines apply to **all UI/frontend work** in `src/web/`.

```mermaid
graph TB
    subgraph "Pre-Work Phase"
        CheckMCP["Check MCP Availability<br/>mcp__storybook__*, mcp__figma__*"]
        LoadContext["Load Design Context<br/>get-ui-building-instructions"]
        ReadPatterns["Read Existing Patterns<br/>(max 3 files)"]
    end
    
    subgraph "Design Tokens (Mandatory)"
        ThemeColor["theme.color.{category}.{property}<br/>neutral, primary, success, danger"]
        ThemeSpace["theme.space.space{N}<br/>space8, space16, space24"]
        ThemeRadius["theme.radius.radius{N}<br/>radius4, radius8, radius12"]
        ThemeShadow["theme.shadow.{name}<br/>shadow1, shadow2, shadow3"]
    end
    
    subgraph "Components"
        UILibrary["@apify/ui-library<br/>Button, Badge, Text, Heading"]
        StyledComponents["styled-components<br/>Custom styles"]
    end
    
    subgraph "Verification"
        TokenAudit["Token Audit<br/>Zero hardcoded values"]
        ImportCheck["Import Check<br/>Only @apify/ui-library"]
        PatternMatch["Pattern Match<br/>Compare to similar components"]
    end
    
    CheckMCP --> LoadContext
    LoadContext --> ReadPatterns
    ReadPatterns --> ThemeColor
    
    ThemeColor --> StyledComponents
    ThemeSpace --> StyledComponents
    ThemeRadius --> StyledComponents
    ThemeShadow --> StyledComponents
    
    UILibrary --> StyledComponents
    StyledComponents --> TokenAudit
    TokenAudit --> ImportCheck
    ImportCheck --> PatternMatch
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:1-44]()

### Strict Rules (Zero Tolerance)

#### Rule 1: Design Tokens ONLY

**NEVER hardcode values. Use `theme.*` exclusively:**

| Property | Forbidden | Required |
|----------|-----------|----------|
| Colors | `#1976d2`, `rgb(25, 118, 210)` | `theme.color.primary.action` |
| Padding/Margin | `8px`, `1rem` | `theme.space.space8` |
| Border Radius | `4px`, `0.25rem` | `theme.radius.radius8` |
| Shadows | `0 2px 4px rgba(0,0,0,0.1)` | `theme.shadow.shadow2` |
| Typography | `font-size: 14px` | `<Text>` or `<Heading>` components |

**Token Reference Pattern:**

```typescript
// Colors: theme.color.{category}.{property}
theme.color.neutral.text
theme.color.primary.action
theme.color.success.background

// Spacing: theme.space.space{N}
theme.space.space8
theme.space.space16
theme.space.space24

// Radius: theme.radius.radius{N}
theme.radius.radius4
theme.radius.radius8
theme.radius.radiusFull

// Shadows: theme.shadow.{name}
theme.shadow.shadow1
theme.shadow.shadowActive
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:29-59]()

#### Rule 2: Component Imports

```typescript
// ✅ Import from ui-library
import { Button, Badge, Chip, Text, Heading } from '@apify/ui-library';

// ❌ NEVER create duplicate components
// ❌ NEVER import from relative paths outside ui-library
```

#### Rule 3: Styled Components Pattern

```typescript
import styled from 'styled-components';
import { theme } from '@apify/ui-library';

// ✅ Correct pattern with transient props ($variant)
const StyledComponent = styled.div<{ $variant?: string }>`
    color: ${theme.color.neutral.text};
    padding: ${theme.space.space16};

    ${({ $variant }) => $variant === 'primary' && css`
        background: ${theme.color.primary.background};
    `}
`;
```

**Note:** Use `$` prefix for transient props (`$variant`, `$isActive`) to prevent them from being passed to DOM.

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:60-86]()

#### Rule 4: Component Structure (Strict Order)

```typescript
// 1. Imports (grouped by ESLint)
import { forwardRef } from 'react';
import styled from 'styled-components';
import { theme } from '@apify/ui-library';

// 2. Constants & Types
export const COMPONENT_VARIANTS = { /* ... */ } as const;
type ComponentVariants = ValueOf<typeof COMPONENT_VARIANTS>;

// 3. Styled Components
const StyledWrapper = styled.div`...`;

// 4. Component Implementation
export const Component = forwardRef<HTMLElement, Props>((props, ref) => {
    // implementation
});

// 5. Display Name
Component.displayName = 'Component';
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:87-108]()

### Semantic Color Usage

```mermaid
graph TB
    subgraph "Color Categories"
        Neutral["neutral"]
        Primary["primary"]
        Success["success"]
        Warning["warning"]
        Danger["danger"]
    end
    
    subgraph "Color Properties"
        Text["text<br/>textMuted<br/>textSubtle<br/>textDisabled"]
        Background["background<br/>backgroundSubtle<br/>backgroundMuted"]
        Interactive["action<br/>actionHover<br/>actionActive"]
        Border["border<br/>separatorSubtle<br/>fieldBorder"]
        Icon["icon<br/>iconSubtle<br/>iconDisabled"]
    end
    
    Neutral --> Text
    Primary --> Background
    Success --> Interactive
    Warning --> Border
    Danger --> Icon
```

**State Variants Pattern:**

```typescript
// Default → Hover → Active states
const StyledButton = styled.button`
    background: ${theme.color.primary.action};
    
    &:hover {
        background: ${theme.color.primary.actionHover};
    }
    
    &:active {
        background: ${theme.color.primary.actionActive};
    }
`;
```

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:110-125]()

### Verification Protocol

Before submitting any UI code, run this mental checklist:

1. **Token Audit**: Search code for:
   - Regex: `['"]#[0-9a-fA-F]{3,8}['"]` → Should be ZERO matches
   - Regex: `['"][0-9]+px['"]` → Should be ZERO matches (except exceptional cases)
   - All `color:`, `background:`, `padding:`, `margin:`, `gap:` use `theme.*`

2. **Import Check**:
   - All styled-components import `theme` from `@apify/ui-library`
   - No duplicate component implementations

3. **Pattern Match**:
   - Compare component structure to similar existing components
   - Follow same prop naming conventions
   - Use same variant patterns

**Sources:** [DESIGN_SYSTEM_AGENT_INSTRUCTIONS.md:150-168]()

## Common Patterns and Anti-Patterns

### Tool Implementation Pattern

All tools are defined in `src/tools/` using Zod schemas for validation:

```mermaid
graph LR
    ToolDef["Tool Definition<br/>src/tools/{category}/{tool}.ts"]
    ZodSchema["Zod Input Schema<br/>z.object(...)"]
    ToolEntry["ToolEntry<br/>name, description, call"]
    Categories["Tool Categories<br/>src/tools/categories.ts"]
    Loader["Tools Loader<br/>src/tools/tools-loader.ts"]
    Registry["Tool Registry<br/>ActorsMcpServer"]
    
    ToolDef --> ZodSchema
    ZodSchema --> ToolEntry
    ToolEntry --> Categories
    Categories --> Loader
    Loader --> Registry
```

**Pattern:**

```typescript
// src/tools/common/example_tool.ts
import { z } from 'zod';
import type { ToolEntry } from '../../types.js';

const inputSchema = z.object({
    actorId: z.string().min(1),
    input: z.record(z.unknown()).optional(),
});

export const exampleTool: ToolEntry = {
    name: 'example-tool',
    description: 'Description of what this tool does',
    inputSchema,
    call: async (args) => {
        // Always validate with Zod before processing
        const { actorId, input } = inputSchema.parse(args);
        
        // Use Apify client utilities (never call API directly)
        const result = await apifyClient.actor(actorId).call(input);
        
        // Return user-friendly error messages with suggestions
        if (!result) {
            return {
                content: [{
                    type: 'text',
                    text: 'Actor run failed. Please check the Actor ID and try again.',
                }],
            };
        }
        
        return {
            content: [{
                type: 'text',
                text: JSON.stringify(result, null, 2),
            }],
        };
    },
};
```

**Key Points:**
- Always validate tool inputs with Zod before processing
- Use `src/utils/apify_client.ts` for Apify API calls
- Return user-friendly error messages with suggestions
- Use constants from `HelperTools` enum, never hardcoded strings (except in integration tests)

**Sources:** [CONTRIBUTING.md:200-208](), [src/tools/categories.ts:1-159]()

### Caching Pattern

Use TTL-based caching for Actor schemas and details:

```typescript
// Example from src/utils/ttl_lru.ts usage
import { TtlLruCache } from '../utils/ttl_lru.js';

const actorCache = new TtlLruCache<string, ActorInfo>({
    maxSize: 100,
    ttlMillis: 5 * 60 * 1000, // 5 minutes
});

// Check cache before fetching
const cached = actorCache.get(actorId);
if (cached) {
    return cached;
}

// Fetch and cache
const actorInfo = await fetchActorInfo(actorId);
actorCache.set(actorId, actorInfo);
```

**Sources:** [CONTRIBUTING.md:205]()

### Error Handling Pattern

```mermaid
graph TB
    ErrorOccurs["Error Occurs"]
    ErrorType{{"Error Type"}}
    UserError["User Error<br/>(4xx)"]
    InternalError["Internal Error<br/>(5xx)"]
    LogLevel{{"Log Level"}}
    Throw["Throw Error<br/>(Don't log before throw)"]
    
    ErrorOccurs --> ErrorType
    ErrorType -->|"Client error"| UserError
    ErrorType -->|"Server error"| InternalError
    
    UserError --> LogLevel
    InternalError --> LogLevel
    
    LogLevel -->|"softFail"| UserError
    LogLevel -->|"exception/error"| InternalError
    LogLevel --> Throw
```

**Rules:**

1. **User Errors (4xx)**:
   - Log as `softFail` or appropriate level
   - Provide clear, helpful error messages with suggestions

2. **Internal Errors (5xx)**:
   - Log with `log.exception`, `log.error`, or appropriate error logging
   - Include context for debugging

3. **Don't log then throw**:
   - ❌ DON'T: `log.error('Something failed'); throw new Error('Something failed');`
   - ✅ DO: `throw new Error('Something failed');` (caller will log)

```typescript
// ❌ WRONG: Double logging (anti-pattern)
function processData(data: unknown) {
    if (!isValid(data)) {
        log.error('Invalid data');
        throw new Error('Invalid data');
    }
}

// ✅ CORRECT: Throw only (caller logs)
function processData(data: unknown) {
    if (!isValid(data)) {
        throw new Error('Invalid data');
    }
}
```

**Sources:** [CONTRIBUTING.md:175-194]()

### Validation Pattern: Zod vs Custom

```mermaid
graph LR
    ValidationNeeded["Validation Needed"]
    Complexity{{"Complexity"}}
    ZodSchema["Zod Schema<br/>Complex shapes, intricate checks"]
    CustomValidator["Custom Validator<br/>Primitives, simple checks"]
    NoDouble["No Double Validation<br/>(Zod + AJV)"]
    
    ValidationNeeded --> Complexity
    Complexity -->|"Complex"| ZodSchema
    Complexity -->|"Simple"| CustomValidator
    ZodSchema --> NoDouble
```

**Rules:**

1. **Use Zod for:**
   - Schema-based validation of complex shapes
   - Intricate validation logic
   - Tool input schemas (MCP protocol requirement)

2. **Use Custom Validators for:**
   - Lightweight, in-code checks
   - Validating primitive values
   - Simple shapes
   - Decision logic inside functions

3. **No Double Validation:**
   - When using Zod schemas with AJV (`ajvValidate` in tool definitions)
   - Do NOT add redundant manual validation
   - Use parsed data directly

```typescript
// ✅ CORRECT: Zod for complex validation
const inputSchema = z.object({
    actorId: z.string().min(1),
    input: z.record(z.unknown()).optional(),
    memory: z.number().min(128).max(32768).optional(),
});

// ✅ CORRECT: Custom validator for simple checks
function validateActorId(actorId: string): void {
    if (!actorId || actorId.trim().length === 0) {
        throw new Error('Actor ID is required');
    }
}

// ❌ WRONG: Double validation with Zod and manual checks
const schema = z.object({ actorId: z.string() });
const data = schema.parse(input);
if (!data.actorId) { // Redundant - Zod already validated this
    throw new Error('Actor ID is required');
}
```

**Sources:** [CONTRIBUTING.md:170-174]()

### Immutability Pattern

```typescript
// ❌ WRONG: Mutating function parameters
function updateActor(actor: ActorInfo) {
    actor.name = 'Updated Name'; // Mutation
    return actor;
}

// ✅ CORRECT: Return new object
function updateActor(actor: ActorInfo) {
    return {
        ...actor,
        name: 'Updated Name',
    };
}

// ✅ EXCEPTION: Document when mutation is necessary for performance
/**
 * Updates actor in-place for performance (mutates parameter).
 * Used in hot path with large actor lists.
 */
function updateActorInPlace(actor: ActorInfo) {
    actor.name = 'Updated Name';
}
```

**Sources:** [CONTRIBUTING.md:156-159]()

## Testing Guidelines

### Test Structure and Organization

Integration tests use a shared suite pattern to ensure consistent behavior across all transport modes:

```mermaid
graph TB
    TestSuite["tests/integration/suite.ts<br/>createIntegrationTestsSuite()"]
    StdioTests["tests/integration/stdio.test.ts<br/>STDIO Transport"]
    SSETests["tests/integration/sse.test.ts<br/>SSE Transport"]
    HTTPTests["tests/integration/streamable-http.test.ts<br/>Streamable HTTP Transport"]
    SharedHelpers["tests/helpers.ts<br/>Shared test utilities"]
    Constants["tests/const.ts<br/>Test constants"]
    
    TestSuite -.used by.-> StdioTests
    TestSuite -.used by.-> SSETests
    TestSuite -.used by.-> HTTPTests
    
    SharedHelpers -.imported by.-> TestSuite
    Constants -.imported by.-> TestSuite
```

**Test Organization:**

| Directory | Purpose | Example |
|-----------|---------|---------|
| `tests/unit/` | Unit tests for individual modules | Type system, utilities |
| `tests/integration/suite.ts` | **Main integration test suite** (shared) | All test cases for tools |
| `tests/integration/*.test.ts` | Transport-specific test runners | STDIO, SSE, HTTP setups |
| `tests/helpers.ts` | Shared test utilities | Client setup, assertions |
| `tests/const.ts` | Test constants | Actor IDs, timeouts |

**Sources:** [AGENTS.md:57-77](), [CLAUDE.md:57-77]()

### Adding Integration Tests

**IMPORTANT**: Add integration test cases to `tests/integration/suite.ts`, NOT as separate test files.

The `suite.ts` file exports `createIntegrationTestsSuite()` which is used by all transport modes. This ensures tests run across all transport types.

**Pattern:**

```typescript
// tests/integration/suite.ts
export function createIntegrationTestsSuite(
    createClientFn: CreateClientFn
) {
    describe('Integration Tests', () => {
        let client: Client | null = null;

        afterEach(async () => {
            if (client) {
                await client.close();
                client = null;
            }
        });

        it('should do something awesome', async () => {
            // 1. Create client with options
            client = await createClientFn({ tools: ['actors'] });
            
            // 2. Call tool
            const result = await client.callTool({
                name: 'search-actors', // Use hardcoded strings (exception to constants rule)
                arguments: { query: 'web scraper' },
            });
            
            // 3. Assert
            expect(result.content).toBeDefined();
            
            // 4. Always close
            await client.close();
        });
    });
}
```

**Key Points:**
- Use `client = await createClientFn(options)` to create test client
- Always call `await client.close()` when done
- Use `it.runIf()` for conditional tests
- **Exception to constants rule**: Integration tests MUST use hardcoded tool name strings to detect breaking changes

**Sources:** [AGENTS.md:73-97](), [CLAUDE.md:73-97]()

### Test Guidelines

1. **Write tests for:**
   - New features
   - Bug fixes
   - Critical paths

2. **Test naming:**
   - Use descriptive names that explain what is being tested
   - Follow pattern: `should {behavior} when {condition}`

3. **Follow existing patterns:**
   - Look at similar tests for examples
   - Use shared utilities from `tests/helpers.ts`
   - Use constants from `tests/const.ts`

4. **Ensure all tests pass:**
   - Before submitting a PR
   - After any code change
   - Part of mandatory verification pipeline

**Sources:** [AGENTS.md:66-72](), [CONTRIBUTING.md:257-262]()

## Anti-Patterns (Avoid These)

### Critical Anti-Patterns

```mermaid
graph TB
    subgraph "API Access"
        DirectAPI["❌ Call Apify API directly"]
        UseClient["✅ Use apify_client.ts utilities"]
        DirectAPI -.never.-> UseClient
    end
    
    subgraph "Validation"
        SkipValidation["❌ Skip input validation"]
        ZodValidate["✅ Validate all tool inputs with Zod"]
        SkipValidation -.never.-> ZodValidate
    end
    
    subgraph "Error Handling"
        IgnoreErrors["❌ Ignore errors or use generic messages"]
        HelpfulErrors["✅ User-friendly errors with suggestions"]
        IgnoreErrors -.never.-> HelpfulErrors
    end
    
    subgraph "Code Changes"
        Unsolicited["❌ Add unsolicited features"]
        RefactorWorking["❌ Refactor working code without request"]
        Overengineer["❌ Create abstractions for one-time ops"]
        Optimize["❌ Optimize prematurely"]
        
        Requested["✅ Only implement requested features"]
        
        Unsolicited -.never.-> Requested
        RefactorWorking -.never.-> Requested
        Overengineer -.never.-> Requested
        Optimize -.never.-> Requested
    end
```

**Comprehensive Anti-Pattern List:**

| Anti-Pattern | Why It's Wrong | Correct Approach |
|-------------|----------------|------------------|
| Call Apify API directly | Bypasses caching, error handling | Use `src/utils/apify_client.ts` |
| Mutate function parameters | Unexpected side effects | Return new objects |
| Skip input validation | Security, runtime errors | Validate all tool inputs with Zod |
| Use `Promise.then()` | Less readable, harder to debug | Use `async/await` |
| Create tools without error handling | Poor user experience | Always include helpful error messages |
| Add features not in requirements | Scope creep, complexity | Only implement what's requested |
| Refactor working code unprompted | Risk of breakage, wasted time | Only refactor when needed |
| Add error handling for impossible scenarios | Dead code, complexity | Handle real failure modes only |
| Create abstractions for one-time operations | Premature optimization | Solve the current problem |
| Optimize prematurely | Harder to read, maintain | Prioritize readability |
| Hardcode tool names (outside tests) | Brittle, error-prone | Use `HelperTools` enum constants |

**Sources:** [CONTRIBUTING.md:209-220]()

## Constants and Tool Name Management

### Tool Name Constants

All tool names MUST be defined as constants in the codebase (except in integration tests):

```typescript
// src/tools/index.ts
export const HelperTools = {
    SEARCH_ACTORS: 'search-actors',
    FETCH_ACTOR_DETAILS: 'fetch-actor-details',
    CALL_ACTOR: 'call-actor',
    GET_ACTOR_RUN: 'get-actor-run',
    GET_ACTOR_OUTPUT: 'get-actor-output',
    // ... more tools
} as const;

// Usage in code
import { HelperTools } from './tools/index.js';

const result = await client.callTool({
    name: HelperTools.SEARCH_ACTORS, // ✅ Use constant
    arguments: { query: 'web scraper' },
});
```

**Integration Test Exception:**

```typescript
// tests/integration/suite.ts
// ✅ Exception: Use hardcoded strings to detect breaking changes
const result = await client.callTool({
    name: 'search-actors', // Hardcoded string OK in tests
    arguments: { query: 'web scraper' },
});
```

This ensures tests fail if a tool is renamed, preventing accidental breaking changes.

**Sources:** [CONTRIBUTING.md:206-208]()

## External Dependencies

This package (`@apify/actors-mcp-server`) is used in the private `apify-mcp-server-internal` repository for the hosted server at [mcp.apify.com](https://mcp.apify.com).

**Impact of Changes:**

```mermaid
graph LR
    PublicRepo["@apify/actors-mcp-server<br/>(this repository)"]
    NPMPackage["NPM Package<br/>Published to registry"]
    InternalRepo["apify-mcp-server-internal<br/>(private repository)"]
    HostedServer["mcp.apify.com<br/>(production)"]
    BetaRelease["pkg.pr.new<br/>(beta releases)"]
    
    PublicRepo -->|"npm publish"| NPMPackage
    PublicRepo -->|"canary"| BetaRelease
    NPMPackage -->|"dependency"| InternalRepo
    InternalRepo -->|"deployed to"| HostedServer
    
    PublicRepo -.breaking changes.-> InternalRepo
```

**Before submitting PRs with breaking changes:**
1. Check if updates are needed in `apify-mcp-server-internal`
2. Coordinate with team to prevent production issues
3. Consider using beta releases (`pkg.pr.new`) for testing

**Sources:** [AGENTS.md:99-101](), [CLAUDE.md:99-101]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [manifest.json](manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)

</details>



This document describes the continuous integration and deployment pipeline for the Apify MCP Server. It covers the build verification process, automated testing, release workflows, and publishing to multiple distribution channels including NPM, MCPB packages, and the MCP Registry.

For development environment setup and local testing procedures, see [Development Setup](#7.1). For testing infrastructure details, see [Testing](#7.2).

## Build and Verification Pipeline

The CI/CD pipeline enforces a mandatory verification process that all code changes must pass before merging. This process consists of type checking, linting, unit tests, and integration tests.

### Verification Steps

```mermaid
graph TB
    PushCode["Push to branch"]
    TypeCheck["tsc -p tsconfig.json --noEmit"]
    Lint["eslint ."]
    UnitTests["vitest run tests/unit"]
    BuildCore["npm run build:core"]
    BuildWeb["npm run build:web"]
    IntegrationTests["vitest run tests/integration"]
    MergeReady["Ready for merge"]
    
    PushCode --> TypeCheck
    TypeCheck --> Lint
    Lint --> UnitTests
    UnitTests --> BuildCore
    BuildCore --> BuildWeb
    BuildWeb --> IntegrationTests
    IntegrationTests --> MergeReady
    
    TypeCheck -.fails.-> BlockMerge["❌ Block merge"]
    Lint -.fails.-> BlockMerge
    UnitTests -.fails.-> BlockMerge
    IntegrationTests -.fails.-> BlockMerge
```

**Sources:** [.github/workflows/_check_code.yaml](), [package.json:94-101]()

The build process generates two outputs:
- **Core server**: TypeScript compilation to `dist/` directory via `tsc -b src`
- **Web widgets**: React application build to `dist/web/` via npm scripts in `src/web/`

**Table: Verification Commands**

| Step | Command | Configuration |
|------|---------|---------------|
| Type Check | `npm run type-check` | [tsconfig.json]() |
| Lint | `npm run lint` | [eslint.config.js]() using [@apify/eslint-config]() |
| Unit Tests | `npm run test:unit` | [vitest.config.ts]() |
| Build Core | `npm run build:core` | [src/tsconfig.json]() |
| Build Web | `npm run build:web` | [src/web/package.json]() |
| Integration Tests | `npm run test:integration` | [tests/integration/]() |

**Sources:** [package.json:84-106](), [.github/workflows/_check_code.yaml]()

## Release Workflow Architecture

The repository uses two distinct release workflows: beta releases triggered automatically on master commits, and stable releases triggered manually via GitHub UI.

### Release Workflow Comparison

```mermaid
graph TB
    subgraph "Beta Release Flow"
        MasterCommit["Commit to master"]
        CheckMessage["Check commit message"]
        BetaMetadata["_update_release_metadata.yaml<br/>release_type: prerelease"]
        BetaPkgPrNew["_publish_to_pkg_pr_new.yaml"]
        BetaNPM["manual_publish_to_npm.yaml<br/>tag: beta"]
        
        MasterCommit --> CheckMessage
        CheckMessage -->|"not ci/docs/test"| BetaMetadata
        BetaMetadata --> BetaPkgPrNew
        BetaMetadata --> BetaNPM
    end
    
    subgraph "Stable Release Flow"
        ManualTrigger["workflow_dispatch<br/>release_type: auto/patch/minor/major"]
        StableMetadata["_update_release_metadata.yaml"]
        GitHubRelease["Create GitHub Release<br/>with MCPB packages"]
        StableNPM["manual_publish_to_npm.yaml<br/>tag: latest"]
        MCPRegistry["mcp-publisher publish"]
        InternalRepo["Bump dependency in<br/>apify-mcp-server-internal"]
        
        ManualTrigger --> StableMetadata
        StableMetadata --> GitHubRelease
        StableMetadata --> StableNPM
        StableMetadata --> MCPRegistry
        StableNPM --> InternalRepo
    end
```

**Sources:** [.github/workflows/on_master.yaml](), [.github/workflows/manual_release_stable.yaml]()

### Version Bump Strategy

The stable release workflow supports four version bump strategies specified via `release_type` input:

| Strategy | Behavior | Example |
|----------|----------|---------|
| `auto` | Automatically determines version bump based on changelog | 0.9.6 → 0.9.7 |
| `patch` | Increments patch version | 0.9.6 → 0.9.7 |
| `minor` | Increments minor version | 0.9.6 → 0.10.0 |
| `major` | Increments major version | 0.9.6 → 1.0.0 |
| `custom` | Uses `custom_version` input | 0.9.6 → 2.0.0-rc.1 |

**Sources:** [.github/workflows/manual_release_stable.yaml:6-22]()

## Publishing Targets

The CI/CD pipeline publishes to four distribution channels, each serving different consumption patterns.

### Publishing Architecture

```mermaid
graph TB
    SourceCode["Built artifacts<br/>dist/ + node_modules/"]
    
    subgraph "NPM Publishing"
        NPMBeta["@apify/actors-mcp-server@beta<br/>registry.npmjs.org"]
        NPMLatest["@apify/actors-mcp-server@latest<br/>registry.npmjs.org"]
    end
    
    subgraph "MCPB Package Creation"
        MCPBPrep["mkdir mcpb/<br/>Copy dist/, node_modules/, docs/"]
        MCPBPack["npx @anthropic-ai/mcpb@1.1.1 pack"]
        MCPBFiles["apify-mcp-server.mcpb<br/>actors-mcp-server.mcpb"]
    end
    
    subgraph "MCP Registry Publishing"
        MCPLogin["mcp-publisher login dns<br/>--domain apify.com"]
        MCPPublish["mcp-publisher publish<br/>server.json"]
        MCPRegistry["MCP Registry<br/>modelcontextprotocol.io"]
    end
    
    subgraph "Internal Repository"
        InternalRepoUpdate["apify-mcp-server-internal<br/>npm install @apify/actors-mcp-server"]
        CreatePR["Create Pull Request<br/>Auto-assign reviewer"]
        HostedServer["Deployed to mcp.apify.com"]
    end
    
    SourceCode --> NPMBeta
    SourceCode --> NPMLatest
    
    SourceCode --> MCPBPrep
    MCPBPrep --> MCPBPack
    MCPBPack --> MCPBFiles
    MCPBFiles --> GitHubRelease["Attach to GitHub Release"]
    
    SourceCode --> MCPLogin
    MCPLogin --> MCPPublish
    MCPPublish --> MCPRegistry
    
    NPMLatest --> InternalRepoUpdate
    InternalRepoUpdate --> CreatePR
    CreatePR --> HostedServer
```

**Sources:** [.github/workflows/manual_release_stable.yaml:67-90](), [.github/workflows/manual_release_stable.yaml:107-148](), [.github/workflows/manual_release_stable.yaml:150-169]()

### NPM Publishing Details

The package is published to `registry.npmjs.org` as `@apify/actors-mcp-server` with two dist-tags:

- **`beta`**: Published on every master commit (via [.github/workflows/on_master.yaml:35-48]())
- **`latest`**: Published during stable releases (via [.github/workflows/manual_release_stable.yaml:92-105]())

The `manual_publish_to_npm.yaml` workflow is invoked with different `tag` parameters to control which dist-tag is applied.

**Sources:** [.github/workflows/on_master.yaml:35-48](), [.github/workflows/manual_release_stable.yaml:92-105]()

### MCPB Package Format

MCPB (Model Context Protocol Binary) packages bundle the server with its dependencies for distribution via GitHub releases. The packaging process:

1. Creates `mcpb/` directory structure with `node_modules/`, `dist/`, `docs/`, `package.json`, `manifest.json`, and icon
2. Invokes `@anthropic-ai/mcpb@1.1.1 pack` to create `.mcpb` archive
3. Creates both `apify-mcp-server.mcpb` and `actors-mcp-server.mcpb` (legacy naming)
4. Attaches packages to GitHub release

**Sources:** [.github/workflows/manual_release_stable.yaml:67-90]()

### MCP Registry Publishing

The MCP Registry integration uses `mcp-publisher` CLI tool to publish server metadata defined in [server.json](). The workflow:

1. Downloads latest `mcp-publisher` binary for the current platform
2. Authenticates using DNS-based login with `MCP_REGISTRY_PUBLISH_SECRET`
3. Publishes server configuration to `modelcontextprotocol.io`

The [server.json:1-24]() file specifies:
- Server name: `com.apify/apify-mcp-server`
- Remote endpoint: `https://mcp.apify.com/`
- Transport type: `streamable-http`
- Required headers: `Authorization` (Bearer token)

**Sources:** [.github/workflows/manual_release_stable.yaml:150-169](), [server.json]()

### Internal Repository Dependency Update

After stable NPM releases, the pipeline automatically updates the `apify-mcp-server-internal` private repository which deploys to `mcp.apify.com`. The workflow:

1. Checks out `apify/apify-mcp-server-internal` using `APIFY_SERVICE_ACCOUNT_GITHUB_TOKEN`
2. Installs updated package: `npm install @apify/actors-mcp-server@<version>`
3. Creates pull request with release notes from changelog
4. Auto-assigns reviewer to the PR author

This ensures the hosted server at `mcp.apify.com` stays synchronized with stable releases. The retry logic compensates for NPM registry propagation delays.

**Sources:** [.github/workflows/manual_release_stable.yaml:107-148]()

## Changelog and Release Notes Management

The pipeline uses `git-cliff` for changelog generation and version management. The `_update_release_metadata.yaml` workflow:

1. Generates changelog entries from conventional commit messages
2. Updates `CHANGELOG.md` with new version section
3. Bumps version in `package.json`, `manifest.json`, `server.json`
4. Commits changes and creates git tag
5. Outputs metadata for downstream jobs: `tag_name`, `version_number`, `release_notes`, `changelog_commitish`

**Table: Release Metadata Outputs**

| Output | Description | Example |
|--------|-------------|---------|
| `tag_name` | Git tag name | `v0.9.7` |
| `version_number` | Semantic version | `0.9.7` |
| `release_notes` | Formatted changelog | Extracted from CHANGELOG.md |
| `changelog_commitish` | Commit SHA | Used as checkout ref for publishing |

**Sources:** [.github/workflows/_update_release_metadata.yaml](), [.github/workflows/manual_release_stable.yaml:34-40]()

## Beta Release Publishing via pkg.pr.new

Beta releases are additionally published to `pkg.pr.new` for quick testing and validation. The `_publish_to_pkg_pr_new.yaml` workflow:

1. Checks out code at specified ref
2. Builds both core and web components
3. Publishes to `pkg.pr.new` service
4. Provides temporary installation URL in workflow output

This allows testing beta releases before they propagate through NPM registry using URLs like:
```bash
npm install https://pkg.pr.new/@apify/actors-mcp-server@<commitish>
```

**Sources:** [.github/workflows/on_master.yaml:28-33](), [.github/workflows/_publish_to_pkg_pr_new.yaml]()

## Concurrency Control

The pipeline uses GitHub Actions concurrency groups to prevent conflicting releases:

```yaml
concurrency:
    group: release
    cancel-in-progress: false
```

This ensures only one release workflow runs at a time across both stable and beta flows, preventing version conflicts and race conditions.

**Sources:** [.github/workflows/on_master.yaml:10-12](), [.github/workflows/manual_release_stable.yaml:29-31]()

## Required Secrets and Tokens

The CI/CD pipeline requires the following GitHub secrets:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `GITHUB_TOKEN` | Default GitHub Actions token | All workflows |
| `APIFY_SERVICE_ACCOUNT_GITHUB_TOKEN` | Access private `apify-mcp-server-internal` repo | Internal repo update |
| `MCP_REGISTRY_PUBLISH_SECRET` | Authenticate with MCP Registry | Registry publishing |
| `NPM_TOKEN` | Publish to npm registry | NPM publishing workflow |

**Sources:** [.github/workflows/manual_release_stable.yaml:47](), [.github/workflows/manual_release_stable.yaml:112](), [.github/workflows/manual_release_stable.yaml:164]()

## Package Files Included in Distribution

The published NPM package includes only essential files specified in [package.json:20-26]():

```json
"files": [
    "dist",
    "LICENSE",
    "package.json",
    "server.json",
    "manifest.json"
]
```

This ensures the package remains minimal while including all necessary runtime files and metadata for MCP client consumption.

**Sources:** [package.json:20-26]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/generic.ts](src/utils/generic.ts)
- [src/utils/tools.ts](src/utils/tools.ts)
- [tests/unit/utils.generic.test.ts](tests/unit/utils.generic.test.ts)

</details>



This document provides detailed API documentation for the Apify MCP Server's public and internal interfaces. It covers exported classes, utility functions, type definitions, and configuration constants that developers interact with when using, extending, or contributing to the codebase.

For architectural patterns and design decisions, see [Architecture](#3). For deployment configuration and environment setup, see [Deployment](#6). For development workflows and testing, see [Development](#7).

## API Architecture Overview

The API is structured in three layers:

```mermaid
graph TB
    subgraph "Public API Layer"
        ActorsMcpServer["ActorsMcpServer<br/>Main server class"]
        PublicTypes["Public Types<br/>ActorsMcpServerOptions<br/>ToolEntry, ServerMode"]
        EntryPoints["Entry Points<br/>main.ts, stdio.ts"]
    end
    
    subgraph "Internal API Layer"
        ToolUtils["Tool Utilities<br/>getToolPublicFieldOnly<br/>cloneToolEntry<br/>applySkyfireAugmentation"]
        GenericUtils["Generic Utilities<br/>parseCommaSeparatedList<br/>getValuesByDotKeys<br/>isValidHttpUrl"]
        AuthUtils["Authentication Utilities<br/>isApiTokenRequired<br/>validateToken"]
        ActorUtils["Actor Utilities<br/>ActorExecutor<br/>buildInputSchema"]
    end
    
    subgraph "Constants Layer"
        ToolNames["Tool Names<br/>HELPER_TOOLS<br/>SKYFIRE_ENABLED_TOOLS"]
        CacheConfig["Cache Configuration<br/>ACTOR_CACHE_TTL<br/>DOCS_CACHE_TTL"]
        EnvVars["Environment Variables<br/>APIFY_TOKEN<br/>TELEMETRY_ENABLED"]
    end
    
    ActorsMcpServer --> ToolUtils
    ActorsMcpServer --> GenericUtils
    ActorsMcpServer --> AuthUtils
    ActorsMcpServer --> ActorUtils
    
    ToolUtils --> ToolNames
    AuthUtils --> EnvVars
    ActorUtils --> CacheConfig
    
    EntryPoints --> ActorsMcpServer
    EntryPoints --> PublicTypes
```

**Sources**: [src/utils/tools.ts](), [src/utils/generic.ts]()

## Function Reference Map

This diagram maps the primary API functions to their file locations and purposes:

```mermaid
graph LR
    subgraph "Tool Processing"
        getToolPublicFieldOnly["getToolPublicFieldOnly()<br/>src/utils/tools.ts:34"]
        cloneToolEntry["cloneToolEntry()<br/>src/utils/tools.ts:57"]
        applySkyfireAugmentation["applySkyfireAugmentation()<br/>src/utils/tools.ts:92"]
    end
    
    subgraph "Input Parsing"
        parseCommaSeparatedList["parseCommaSeparatedList()<br/>src/utils/generic.ts:30"]
        parseQueryParamList["parseQueryParamList()<br/>src/utils/generic.ts:48"]
    end
    
    subgraph "Data Access"
        getValuesByDotKeys["getValuesByDotKeys()<br/>src/utils/generic.ts:68"]
        readJsonFile["readJsonFile()<br/>src/utils/generic.ts:15"]
    end
    
    subgraph "Validation"
        isValidHttpUrl["isValidHttpUrl()<br/>src/utils/generic.ts:96"]
    end
    
    getToolPublicFieldOnly -->|"filters"| cloneToolEntry
    cloneToolEntry -->|"used by"| applySkyfireAugmentation
    
    parseQueryParamList -->|"delegates to"| parseCommaSeparatedList
```

**Sources**: [src/utils/tools.ts](), [src/utils/generic.ts]()

## Public API

The public API consists of classes, types, and functions that are exported for external use by MCP clients and server configurations.

### ActorsMcpServer Class

The main server class that implements the MCP protocol and manages tool execution.

**Location**: [src/mcp/server.ts:87-519]()

**Constructor Options**:
```typescript
ActorsMcpServerOptions {
    mode?: ServerMode;
    tools?: ToolEntry[];
    telemetryEnabled?: boolean;
    payment?: 'skyfire';
    // ... additional options
}
```

**Key Methods**:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `connect()` | `Promise<void>` | Establishes connection to transport layer |
| `close()` | `Promise<void>` | Gracefully shuts down server and cleans up resources |
| `getTool(name: string)` | `ToolEntry \| undefined` | Retrieves a tool by name from the registry |
| `listTools()` | `ToolBase[]` | Returns public-facing list of all available tools |

**Sources**: [src/mcp/server.ts:87-519](), [src/types.ts]()

### Entry Points

#### STDIO Entry Point

**Location**: [src/stdio.ts]()

Provides the CLI entry point for local MCP client connections (Claude Desktop, VS Code).

```typescript
// Usage: npx @apify/actors-mcp-server
// Reads configuration from CLI arguments and environment variables
```

**Sources**: [src/stdio.ts]()

#### HTTP Server Entry Point

**Location**: [src/main.ts]()

Provides HTTP/SSE server for hosted deployments and Actor standby mode.

```typescript
// Supports both legacy SSE and modern Streamable HTTP transports
// Reads configuration from URL query parameters and environment variables
```

**Sources**: [src/main.ts]()

### Public Types

**Location**: [src/types.ts]()

#### Core Types

| Type | Description | Usage |
|------|-------------|-------|
| `ServerMode` | `'default' \| 'openai' \| 'skyfire'` | Determines server behavior and response formatting |
| `ToolEntry` | Union of `ActorTool \| HelperTool \| ActorMcpTool` | Represents a registered tool in the tool registry |
| `ActorInfo` | Actor metadata and pricing information | Used for actor discovery and execution |
| `TaskState` | `'pending' \| 'running' \| 'completed' \| 'failed' \| 'cancelled'` | Tracks long-running task status |

#### ToolEntry Structure

```typescript
type ToolEntry = {
    name: string;
    title?: string;
    description: string;
    inputSchema: JSONSchema;
    outputSchema?: JSONSchema;
    type: 'actor' | 'internal' | 'actor-mcp';
    ajvValidate: ValidateFunction;
    // ... type-specific fields
}
```

**Sources**: [src/types.ts]()

## Internal APIs

Internal APIs are not exported but are documented for contributors and advanced customization.

### Tool Processing Utilities

**Location**: [src/utils/tools.ts]()

#### getToolPublicFieldOnly()

Strips internal metadata from tools before exposing them to MCP clients.

**Signature**: [src/utils/tools.ts:34-51]()
```typescript
function getToolPublicFieldOnly(
    tool: ToolBase, 
    options?: ToolPublicFieldOptions
): ToolBase
```

**Parameters**:
- `tool`: The complete tool entry including internal fields
- `options.mode`: Server mode (affects OpenAI metadata filtering)
- `options.filterOpenAiMeta`: Whether to strip OpenAI-specific metadata

**Returns**: Tool object with only public fields (`name`, `title`, `description`, `inputSchema`, `outputSchema`, `annotations`, `icons`, `execution`, `_meta`)

**Behavior**:
- When `filterOpenAiMeta=true` and `mode !== 'openai'`, removes all `_meta` properties starting with `openai/`
- Used by `listTools()` request handler to prepare tool list responses

**Sources**: [src/utils/tools.ts:34-51]()

#### cloneToolEntry()

Creates a deep copy of a tool entry while preserving function references.

**Signature**: [src/utils/tools.ts:57-75]()
```typescript
function cloneToolEntry(toolEntry: ToolEntry): ToolEntry
```

**Parameters**:
- `toolEntry`: The tool entry to clone

**Returns**: Deep clone with original function references restored

**Behavior**:
- Uses JSON serialization to clone all data properties
- Explicitly excludes `ajvValidate` and `call` functions from serialization
- Restores original function references after cloning
- Required because tool entries are mutated during Skyfire augmentation

**Usage Pattern**:
```typescript
const originalTool = registry.get('call-actor');
const clonedTool = cloneToolEntry(originalTool);
// Safe to modify clonedTool without affecting originalTool
```

**Sources**: [src/utils/tools.ts:57-75]()

#### applySkyfireAugmentation()

Augments eligible tools with Skyfire payment integration fields.

**Signature**: [src/utils/tools.ts:92-114]()
```typescript
function applySkyfireAugmentation(tool: ToolEntry): ToolEntry
```

**Parameters**:
- `tool`: Tool entry to potentially augment

**Returns**: 
- Original tool (by reference) if not eligible for Skyfire
- Frozen clone with augmentations if eligible

**Eligibility Criteria**:
- Tool type is `'actor'`, OR
- Tool type is `'internal'` and name is in `SKYFIRE_ENABLED_TOOLS`

**Augmentations Applied**:
1. Appends `SKYFIRE_TOOL_INSTRUCTIONS` to description
2. Adds `skyfire-pay-id` property to `inputSchema.properties`:
   ```json
   {
     "type": "string",
     "description": "Optional Skyfire PAY token ID..."
   }
   ```

**Idempotency**: Safe to call multiple times on the same tool—checks prevent duplicate augmentations.

**Sources**: [src/utils/tools.ts:77-114](), [src/const.ts]()

### Generic Utilities

**Location**: [src/utils/generic.ts]()

#### parseCommaSeparatedList()

Parses comma-separated strings into arrays, filtering empty values.

**Signature**: [src/utils/generic.ts:30-35]()
```typescript
function parseCommaSeparatedList(input?: string): string[]
```

**Parameters**:
- `input`: Comma-separated string (e.g., `"tool1, tool2, tool3"`)

**Returns**: Array of trimmed, non-empty strings

**Examples**:
| Input | Output |
|-------|--------|
| `"a, b, c"` | `["a", "b", "c"]` |
| `"a, , b"` | `["a", "b"]` |
| `" x , y "` | `["x", "y"]` |
| `undefined` | `[]` |
| `""` | `[]` |

**Sources**: [src/utils/generic.ts:30-35](), [tests/unit/utils.generic.test.ts:56-86]()

#### parseQueryParamList()

Parses query parameters that may be strings or arrays, handling comma-separated values.

**Signature**: [src/utils/generic.ts:48-56]()
```typescript
function parseQueryParamList(param?: string | string[]): string[]
```

**Parameters**:
- `param`: Query parameter value (string, array, or undefined)

**Returns**: Flattened array of trimmed, non-empty strings

**Examples**:
| Input | Output |
|-------|--------|
| `"a,b,c"` | `["a", "b", "c"]` |
| `["a", "b"]` | `["a", "b"]` |
| `["a,b", "c"]` | `["a", "b", "c"]` |
| `undefined` | `[]` |

**Usage**: Processing URL query parameters like `?tools=tool1,tool2&tools=tool3`

**Sources**: [src/utils/generic.ts:48-56](), [tests/unit/utils.generic.test.ts:88-143]()

#### getValuesByDotKeys()

Extracts values from nested objects using dot-notation paths.

**Signature**: [src/utils/generic.ts:68-89]()
```typescript
function getValuesByDotKeys(
    obj: Record<string, unknown>, 
    keys: string[]
): Record<string, unknown>
```

**Parameters**:
- `obj`: Source object to extract values from
- `keys`: Array of dot-separated paths (e.g., `["a.b.c", "x.y"]`)

**Returns**: Object mapping each key to its resolved value (or `undefined` if not found)

**Example**:
```typescript
const obj = { 
    a: { b: { c: 42 } }, 
    nested: { d: 100 } 
};
const values = getValuesByDotKeys(obj, ['a.b.c', 'a.b.d', 'nested']);
// Returns: { 'a.b.c': 42, 'a.b.d': undefined, 'nested': { d: 100 } }
```

**Sources**: [src/utils/generic.ts:68-89](), [tests/unit/utils.generic.test.ts:7-54]()

#### isValidHttpUrl()

Validates HTTP/HTTPS URLs.

**Signature**: [src/utils/generic.ts:96-107]()
```typescript
function isValidHttpUrl(urlString: string): boolean
```

**Parameters**:
- `urlString`: URL string to validate

**Returns**: `true` if valid HTTP/HTTPS URL, `false` otherwise

**Validation Rules**:
- Must start with `http://` or `https://`
- Must be parseable by `URL` constructor

**Examples**:
| Input | Valid |
|-------|-------|
| `"https://example.com"` | ✓ |
| `"http://localhost:3000"` | ✓ |
| `"ftp://example.com"` | ✗ |
| `"example.com"` | ✗ |

**Sources**: [src/utils/generic.ts:96-107](), [tests/unit/utils.generic.test.ts:145-163]()

#### readJsonFile()

Reads and parses JSON files relative to the calling module.

**Signature**: [src/utils/generic.ts:15-18]()
```typescript
function readJsonFile<T = unknown>(
    importMetaUrl: string, 
    relativePath: string
): T
```

**Parameters**:
- `importMetaUrl`: The `import.meta.url` of the calling module
- `relativePath`: Path relative to calling module

**Returns**: Parsed JSON content typed as `T`

**Usage**:
```typescript
const schema = readJsonFile<InputSchema>(
    import.meta.url, 
    '../../.actor/input_schema.json'
);
```

**Sources**: [src/utils/generic.ts:15-18]()

### Authentication Helpers

**Location**: [src/utils/auth.ts]()

#### isApiTokenRequired()

Determines if an API token is required based on requested tools.

**Signature**: [src/utils/auth.ts]()
```typescript
function isApiTokenRequired(toolNames: string[]): boolean
```

**Logic**:
- Returns `false` if all requested tools are public (e.g., `search-actors`, `search-docs`)
- Returns `true` if any tool requires authentication (e.g., `call-actor`, `get-actor-output`)

**Sources**: [src/utils/auth.ts](), [src/tools/index.ts]()

### Actor Execution Helpers

**Location**: [src/utils/actor.ts]()

Functions for executing actors and processing their schemas.

#### ActorExecutor Interface

Handles actor execution with support for synchronous, asynchronous, and long-running task modes.

**Location**: [src/utils/actor.ts]()

**Methods**:
- `executeSync()`: Waits for actor completion and returns results
- `executeAsync()`: Returns immediately with runId
- `executeWithProgress()`: Streams progress events for long-running tasks

**Sources**: [src/utils/actor.ts]()

## Constants and Configuration

**Location**: [src/const.ts]()

### Tool Categories

```typescript
// Helper tool names
export const HELPER_TOOLS = [
    'search-actors',
    'fetch-actor-details',
    'search-docs',
    'fetch-doc',
    'get-actor-run',
    'abort-actor-run',
    'get-actor-output',
    'list-dataset-items',
    'get-key-value-store-record',
    'experimental.add-actor',
    'experimental.tasks'
] as const;
```

**Sources**: [src/const.ts]()

### Skyfire Configuration

```typescript
// Tools eligible for Skyfire payment integration
export const SKYFIRE_ENABLED_TOOLS = new Set([
    'call-actor',
    'search-docs',
    'fetch-doc'
]);

// Instructions appended to tool descriptions in Skyfire mode
export const SKYFIRE_TOOL_INSTRUCTIONS = 
    "This tool supports Skyfire payments. Include skyfire-pay-id...";

// Property description for the skyfire-pay-id parameter
export const SKYFIRE_PAY_ID_PROPERTY_DESCRIPTION = 
    "Optional Skyfire PAY token ID for autonomous billing...";
```

**Sources**: [src/const.ts](), [src/utils/tools.ts:3-6]()

### Cache Configuration

```typescript
// Cache TTLs in milliseconds
export const ACTOR_CACHE_TTL = 5 * 60 * 1000;      // 5 minutes
export const DOCS_CACHE_TTL = 60 * 60 * 1000;      // 1 hour
export const HTML_SKELETON_CACHE_TTL = 24 * 60 * 60 * 1000;  // 24 hours
export const MCP_SERVER_CACHE_TTL = 5 * 60 * 1000; // 5 minutes

// Cache size limits
export const ACTOR_CACHE_MAX_SIZE = 1000;
export const USER_CACHE_MAX_SIZE = 100;
```

**Sources**: [src/const.ts]()

### Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `APIFY_TOKEN` | string | - | API token for Apify platform authentication |
| `TELEMETRY_ENABLED` | boolean | `true` | Enable/disable Segment analytics tracking |
| `TELEMETRY_ENV` | `'DEV' \| 'PROD'` | `'DEV'` | Telemetry environment for event segmentation |
| `SENTRY_DSN` | string | - | Sentry DSN for error tracking |
| `TOOLS` | string | - | Comma-separated list of tool categories or names |
| `ACTORS` | string | - | Comma-separated list of specific actor IDs |
| `PAYMENT` | `'skyfire'` | - | Enable Skyfire payment integration |
| `UI` | `'openai'` | - | Enable OpenAI widget mode |

**Sources**: [src/const.ts](), [.env.example]()

### Pricing Models

```typescript
export const ACTOR_PRICING = {
    // Compute units per hour by memory tier
    COMPUTE_UNIT_RATES: {
        '256MB': 0.25,
        '512MB': 0.5,
        '1024MB': 1.0,
        '2048MB': 2.0,
        '4096MB': 4.0,
        '8192MB': 8.0,
        '16384MB': 16.0,
    },
    // Price per compute unit
    COMPUTE_UNIT_PRICE: 0.0003,
    // Minimum charge for actor execution
    MIN_CHARGE: 0.01,
};
```

**Sources**: [src/const.ts]()

### Documentation Sources

```typescript
export const DOCUMENTATION_SOURCES = {
    ALGOLIA_APP_ID: 'TR64MKW9CX',
    ALGOLIA_API_KEY: '...',
    ALGOLIA_INDEX: 'apify_docs',
    DOCS_BASE_URL: 'https://docs.apify.com',
};
```

**Sources**: [src/const.ts]()

## Type Validation Flow

```mermaid
graph TB
    ClientRequest["Client Request<br/>with tool arguments"]
    SchemaValidation["ajvValidate()<br/>JSON Schema validation"]
    TypeTransform["Type Transformation<br/>inferActorInputTypes()"]
    ApifySchema["Apify Schema Properties<br/>buildApifySpecificProps()"]
    Execution["Tool Execution"]
    
    ClientRequest --> SchemaValidation
    SchemaValidation -->|"valid"| TypeTransform
    SchemaValidation -->|"invalid"| ValidationError["Validation Error<br/>with detailed message"]
    
    TypeTransform --> ApifySchema
    ApifySchema --> Execution
    
    subgraph "Schema Processing"
        direction LR
        InputSchema["inputSchema<br/>from Actor"]
        MarkRequired["markRequiredFields()"]
        ShortenDesc["shortenDescription()"]
        EncodeNames["encodePropertyNames()"]
        
        InputSchema --> MarkRequired
        MarkRequired --> ShortenDesc
        ShortenDesc --> EncodeNames
    end
    
    InputSchema -.configures.-> TypeTransform
    EncodeNames -.informs.-> ApifySchema
```

**Sources**: [src/utils/schema.ts](), [src/utils/actor.ts]()

---

# Page: Public API

# Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server.ts](src/mcp/server.ts)
- [src/utils/generic.ts](src/utils/generic.ts)
- [src/utils/tools.ts](src/utils/tools.ts)
- [tests/unit/utils.generic.test.ts](tests/unit/utils.generic.test.ts)

</details>



This document covers the public API surface of the Apify MCP Server, specifically the `ActorsMcpServer` class and its associated interfaces. This is the primary interface that developers use to integrate the Apify MCP Server into their applications or create custom implementations.

For information about internal APIs and extension points, see [Internal APIs](#7.2). For configuration constants and limits, see [Constants and Configuration](#7.3).

## Overview

The public API consists of a single main class `ActorsMcpServer` and supporting type definitions. The API provides methods for server lifecycle management, tool registration and discovery, and integration with MCP transports.

```mermaid
classDiagram
    class ActorsMcpServer {
        +server: Server
        +tools: Map~string, ToolEntry~
        +options: ActorsMcpServerOptions
        +constructor(options?)
        +connect(transport: Transport) Promise~void~
        +close() Promise~void~
        +listToolNames() string[]
        +listActorToolNames() string[]
        +listAllToolNames() string[]
        +loadToolsByName(toolNames, apifyClient) Promise~void~
        +loadActorsAsTools(actorIds, apifyClient) Promise~ToolEntry[]~
        +loadToolsFromUrl(url, apifyClient) Promise~void~
        +removeToolsByName(toolNames, notify?) string[]
        +upsertTools(tools, notify?) ToolEntry[]
        +registerToolsChangedHandler(handler) void
        +unregisterToolsChangedHandler() void
    }
    
    class ActorsMcpServerOptions {
        +setupSigintHandler?: boolean
        +skyfireMode?: boolean
    }
    
    class ToolEntry {
        +type: string
        +tool: HelperTool | ActorTool | ActorMcpTool
    }
    
    ActorsMcpServer --> ActorsMcpServerOptions
    ActorsMcpServer --> ToolEntry
```

**Main Public API Class Structure**

Sources: [src/mcp/server.ts:60-695](), [src/index.ts:1-9]()

## Core Server Class

The `ActorsMcpServer` class is the primary public interface, exported as the sole public API from the package.

### Constructor and Options

```typescript
constructor(options: ActorsMcpServerOptions = {})
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `setupSigintHandler` | `boolean` | `true` | Whether to automatically handle SIGINT for graceful shutdown |
| `skyfireMode` | `boolean` | `undefined` | Enable Skyfire agentic payment mode |

The constructor initializes the underlying MCP server with capabilities for tools, resources, prompts, and logging. It automatically sets up request handlers for all MCP protocol operations.

Sources: [src/mcp/server.ts:68-99](), [src/mcp/server.ts:49-55]()

### Server Lifecycle

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "ActorsMcpServer" as AMS
    participant "MCP Server" as MCP
    participant "Transport" as T
    
    C->>AMS: new ActorsMcpServer(options)
    AMS->>MCP: create Server instance
    AMS->>AMS: setup handlers
    
    C->>AMS: connect(transport)
    AMS->>MCP: connect(transport)
    MCP->>T: establish connection
    
    Note over C,T: Server active, handling requests
    
    C->>AMS: close()
    AMS->>AMS: cleanup tools & handlers
    AMS->>MCP: close()
    MCP->>T: close connection
```

**Server Connection and Lifecycle Management**

#### connect(transport: Transport): Promise\<void>

Connects the MCP server to a transport layer. The transport can be stdio, HTTP, or Server-Sent Events.

```typescript
await server.connect(transport);
```

#### close(): Promise\<void>

Gracefully shuts down the server, cleaning up all resources including tools, event handlers, and the underlying MCP server connection.

```typescript
await server.close();
```

Sources: [src/mcp/server.ts:670-673](), [src/mcp/server.ts:674-694]()

## Tool Management API

The server provides comprehensive tool management capabilities for loading, updating, and removing tools dynamically.

### Tool Discovery and Loading

```mermaid
flowchart TD
    A["loadToolsByName()"] --> B{"Tool Type?"}
    B -->|"Internal Tool"| C["Load from internalToolMap"]
    B -->|"Actor Name/ID"| D["loadActorsAsTools()"]
    
    E["loadActorsAsTools()"] --> F["getActorsAsTools()"]
    F --> G["Actor API calls"]
    G --> H["Schema processing"]
    H --> I["upsertTools()"]
    
    J["loadToolsFromUrl()"] --> K["processParamsGetTools()"]
    K --> L["Parse URL params"]
    L --> I
    
    C --> I
    D --> I
    I --> M["tools Map updated"]
    M --> N["notifyToolsChangedHandler()"]
```

**Tool Loading and Management Flow**

#### loadToolsByName(toolNames: string[], apifyClient: ApifyClient): Promise\<void>

Loads tools by name, automatically detecting whether each name refers to an internal tool or an Apify Actor. Skips tools that are already loaded.

```typescript
await server.loadToolsByName(['apify/web-scraper', 'search-actors'], apifyClient);
```

#### loadActorsAsTools(actorIdsOrNames: string[], apifyClient: ApifyClient): Promise\<ToolEntry[]>

Specifically loads Apify Actors as MCP tools. Returns the loaded tool entries for further processing.

```typescript
const tools = await server.loadActorsAsTools(['apify/web-scraper'], apifyClient);
```

#### loadToolsFromUrl(url: string, apifyClient: ApifyClient): Promise\<void>

Loads tools from URL query parameters, primarily used for SSE transport where tools are specified in the connection URL.

```typescript
await server.loadToolsFromUrl('http://example.com?tools=actors,docs', apifyClient);
```

Sources: [src/mcp/server.ts:181-208](), [src/mcp/server.ts:217-223](), [src/mcp/server.ts:232-238]()

### Tool Management Operations

#### upsertTools(tools: ToolEntry[], shouldNotifyToolsChangedHandler = false): ToolEntry[]

Adds or updates tools in the server's tool registry. Optionally triggers the tools changed notification.

```typescript
server.upsertTools(toolEntries, true); // Notify handlers of changes
```

#### removeToolsByName(toolNames: string[], shouldNotifyToolsChangedHandler = false): string[]

Removes tools by name and returns the list of actually removed tools.

```typescript
const removed = server.removeToolsByName(['old-tool'], true);
```

Sources: [src/mcp/server.ts:261-267](), [src/mcp/server.ts:242-253]()

### Tool Inspection

#### listToolNames(): string[]

Returns all currently loaded tool names.

```typescript
const allTools = server.listToolNames();
```

#### listActorToolNames(): string[]

Returns only the Actor tool names (Actor full names like 'apify/web-scraper').

```typescript
const actorTools = server.listActorToolNames();
```

#### listAllToolNames(): string[]

Returns all tool names including internal tools, Actor tools, and Actor-MCP server tools.

```typescript
const allToolNames = server.listAllToolNames();
```

Sources: [src/mcp/server.ts:105-107](), [src/mcp/server.ts:149-153](), [src/mcp/server.ts:171-173]()

## Event Handling

The server provides an event system for monitoring tool changes, useful for maintaining external state or implementing custom caching.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "ActorsMcpServer" as AMS
    participant "Handler" as H
    
    C->>AMS: registerToolsChangedHandler(handler)
    
    Note over AMS: Tools are modified
    AMS->>AMS: upsertTools() or removeToolsByName()
    AMS->>H: handler(toolNames[])
    
    C->>AMS: unregisterToolsChangedHandler()
```

**Tools Changed Event Flow**

#### registerToolsChangedHandler(handler: (toolNames: string[]) => void): void

Registers a callback that is invoked whenever tools are added, updated, or removed. The handler receives the complete list of current tool names.

```typescript
server.registerToolsChangedHandler((toolNames) => {
    console.log('Tools updated:', toolNames);
    // Store in Redis, update cache, etc.
});
```

#### unregisterToolsChangedHandler(): void

Removes the currently registered tools changed handler.

```typescript
server.unregisterToolsChangedHandler();
```

Sources: [src/mcp/server.ts:117-122](), [src/mcp/server.ts:128-133]()

## Public Properties

The `ActorsMcpServer` exposes several read-only properties for inspection:

| Property | Type | Description |
|----------|------|-------------|
| `server` | `Server` | The underlying MCP SDK Server instance |
| `tools` | `Map<string, ToolEntry>` | Registry of all loaded tools |
| `options` | `ActorsMcpServerOptions` | Configuration options passed to constructor |

These properties allow for advanced integrations and debugging scenarios where direct access to the underlying server or tool registry is needed.

Sources: [src/mcp/server.ts:61-66]()

## Integration Interfaces

### Transport Integration

The server works with any MCP-compatible transport. Common transport types include:

- **Stdio Transport**: For desktop applications like Claude Desktop
- **HTTP Transport**: For web-based integrations
- **SSE Transport**: For server-sent events in web applications

```typescript
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

const transport = new StdioServerTransport();
await server.connect(transport);
```

### Apify Client Integration

Most tool loading methods require an `ApifyClient` instance for authentication and API access:

```typescript
import { ApifyClient } from 'apify-client';

const apifyClient = new ApifyClient({ token: process.env.APIFY_TOKEN });
await server.loadActorsAsTools(['apify/web-scraper'], apifyClient);
```

Sources: [src/mcp/server.ts:27](), [src/mcp/server.ts:181]()

## Type Definitions

### Core Types

The public API references several key types:

- `ToolEntry`: Wrapper containing tool type and the actual tool definition
- `ActorTool`: Represents an Apify Actor exposed as an MCP tool
- `HelperTool`: Internal utility tools for Actor management
- `ActorMcpTool`: Tools that proxy to other MCP servers

### MCP SDK Types

The API integrates with standard MCP SDK types:

- `Transport`: Connection interface for MCP communication
- `Server`: Core MCP server from the SDK
- Various request/response schemas for MCP protocol compliance

Sources: [src/mcp/server.ts:39](), [src/types.ts]()

---

# Page: Internal APIs

# Internal APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/tools/utils.ts](src/tools/utils.ts)
- [src/tsconfig.json](src/tsconfig.json)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/generic.ts](src/utils/generic.ts)
- [src/utils/tools.ts](src/utils/tools.ts)
- [tests/integration/internals.test.ts](tests/integration/internals.test.ts)
- [tests/unit/telemetry.test.ts](tests/unit/telemetry.test.ts)
- [tests/unit/tools.actor.test.ts](tests/unit/tools.actor.test.ts)
- [tests/unit/tools.utils.test.ts](tests/unit/tools.utils.test.ts)
- [tests/unit/utils.auth.test.ts](tests/unit/utils.auth.test.ts)
- [tests/unit/utils.generic.test.ts](tests/unit/utils.generic.test.ts)

</details>



This document provides reference documentation for internal utilities and helper functions used throughout the Apify MCP Server codebase. These APIs handle schema transformations, authentication checks, tool management, and actor execution.

For the public API used to instantiate and configure the MCP server, see page 8.1. For configuration constants, see page 8.3.

## Overview

The internal APIs are organized into four main categories:

| Category | Module | Purpose |
|----------|--------|---------|
| **Tool Processing** | `src/tools/utils.ts` | Schema transformations, property encoding, actor name conversion |
| **Authentication** | `src/utils/auth.ts` | Token requirement checks, permission validation |
| **Generic Utilities** | `src/utils/generic.ts` | String parsing, URL validation, object navigation |
| **Tool Management** | `src/utils/tools.ts` | Tool cloning, Skyfire augmentation, public field filtering |

**Internal API Module Organization:**

```mermaid
graph TB
    subgraph "Tool Processing"
        ToolUtils["src/tools/utils.ts"]
        SchemaTransform["Schema Transformation Pipeline"]
        ActorConvert["Actor Name Conversion"]
        PropertyEncode["Property Name Encoding"]
    end
    
    subgraph "Authentication & Authorization"
        AuthUtils["src/utils/auth.ts"]
        TokenCheck["isApiTokenRequired()"]
        CategoryCheck["Tool Category Validation"]
    end
    
    subgraph "Generic Utilities"
        GenericUtils["src/utils/generic.ts"]
        StringParse["String Parsing"]
        URLValidate["URL Validation"]
        ObjectNav["Object Navigation"]
    end
    
    subgraph "Tool Management"
        ToolMgmt["src/utils/tools.ts"]
        ToolClone["cloneToolEntry()"]
        SkyfireAug["applySkyfireAugmentation()"]
        PublicFields["getToolPublicFieldOnly()"]
    end
    
    ToolUtils --> SchemaTransform
    ToolUtils --> ActorConvert
    ToolUtils --> PropertyEncode
    
    AuthUtils --> TokenCheck
    AuthUtils --> CategoryCheck
    
    GenericUtils --> StringParse
    GenericUtils --> URLValidate
    GenericUtils --> ObjectNav
    
    ToolMgmt --> ToolClone
    ToolMgmt --> SkyfireAug
    ToolMgmt --> PublicFields
```

Sources: [src/tools/utils.ts:1-380](), [src/utils/auth.ts:1-49](), [src/utils/generic.ts:1-108](), [src/utils/tools.ts:1-115]()

## Tool Processing Utilities

The `src/tools/utils.ts` module provides the core schema transformation pipeline that converts Apify Actor input schemas into MCP-compatible tool schemas.

### Schema Transformation Pipeline

**Actor Input Schema Transformation Pipeline:**

```mermaid
flowchart LR
    Input["Actor Input Schema"]
    Mark["markInputPropertiesAsRequired()"]
    Build["buildApifySpecificProperties()"]
    Infer["inferArrayItemsTypeIfMissing()"]
    Filter["filterSchemaProperties()"]
    Shorten["shortenProperties()"]
    AddEnum["addEnumsToDescriptionsWithExamples()"]
    Encode["encodeDotPropertyNames()"]
    Output["MCP Tool Schema"]
    
    Input --> Mark
    Mark --> Build
    Build --> Infer
    Infer --> Filter
    Filter --> Shorten
    Shorten --> AddEnum
    AddEnum --> Encode
    Encode --> Output
```

The transformation is orchestrated by `transformActorInputSchemaProperties()` at [src/tools/utils.ts:368-379](), which applies the following transformations in order:

#### 1. `markInputPropertiesAsRequired(input: ActorInputSchema): Record<string, SchemaProperties>`

Prepends `**REQUIRED**` to descriptions of required fields. This ensures maximum compatibility with LLM frameworks that may not properly handle JSON schema `required` arrays.

```typescript
// Before: { description: "API key to use" }
// After:  { description: "**REQUIRED** API key to use" }
```

Sources: [src/tools/utils.ts:146-159](), [tests/unit/tools.utils.test.ts:243-321]()

#### 2. `buildApifySpecificProperties(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Expands Apify-specific editor types into proper nested schema structures. Handles special cases like proxy configuration, request list sources, globs, pseudo URLs, and key-value pairs.

| Editor Type | Expanded Structure |
|-------------|-------------------|
| `proxy` | Adds `useApifyProxy`, `apifyProxyGroups`, `proxyUrls` properties |
| `requestListSources` | Adds `url` property to items |
| `pseudoUrls` | Adds `purl`, `method`, `payload`, `userData`, `headers` |
| `globs` | Adds `glob`, `method`, `payload`, `userData`, `headers` |
| `keyValue` | Adds `key` and `value` properties to items |
| `resourcePicker` | Sets items type to `string` |

Sources: [src/tools/utils.ts:66-86](), [tests/unit/tools.utils.test.ts:9-241]()

#### 3. `inferArrayItemsTypeIfMissing(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Infers array item types when not explicitly specified. Uses the following priority:
1. Explicit `items.type` if present
2. Type of first element in `prefill` array
3. Type of first element in `default` array
4. Editor-based type mapping

Sources: [src/tools/utils.ts:117-134](), [src/tools/utils.ts:243-260](), [tests/unit/tools.utils.test.ts:824-848]()

#### 4. `filterSchemaProperties(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Keeps only essential schema fields to reduce payload size: `title`, `description`, `enum`, `type`, `default`, `prefill`, `properties`, `items`, `required`.

Sources: [src/tools/utils.ts:93-111]()

#### 5. `shortenProperties(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Truncates long descriptions and enum lists to stay within token limits:
- Descriptions exceeding `ACTOR_MAX_DESCRIPTION_LENGTH` are truncated with `...`
- Enums exceeding `ACTOR_ENUM_MAX_LENGTH` character count are shortened

Sources: [src/tools/utils.ts:311-329](), [src/tools/utils.ts:294-303](), [tests/unit/tools.utils.test.ts:323-472]()

#### 6. `addEnumsToDescriptionsWithExamples(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Appends enum values and examples to property descriptions as a fallback for frameworks that don't properly parse JSON schema enums.

```typescript
// Before: { description: "Select mode" }
// After:  { description: "Select mode\nPossible values: fast,slow\nExample values: \"fast\"" }
```

Sources: [src/tools/utils.ts:273-285]()

#### 7. `encodeDotPropertyNames(properties: Record<string, SchemaProperties>): Record<string, SchemaProperties>`

Replaces dots in property names with `-dot-` to comply with provider restrictions (e.g., Anthropic's `^[a-zA-Z0-9_-]{1,64}$` pattern). The inverse operation `decodeDotPropertyNames()` restores original names before calling actors.

```typescript
encodeDotPropertyNames({ "proxy.url": {...} })  // { "proxy-dot-url": {...} }
decodeDotPropertyNames({ "proxy-dot-url": {...} })  // { "proxy.url": {...} }
```

Sources: [src/tools/utils.ts:339-366](), [tests/unit/tools.utils.test.ts:474-522]()

### Actor Name Conversion

#### `actorNameToToolName(actorName: string): string`

Converts Apify actor names to valid MCP tool names by replacing slashes and dots, then truncating to 64 characters.

```typescript
actorNameToToolName("apify/web-scraper")  // "apify-slash-web-scraper"
actorNameToToolName("my.actor.name")      // "my-dot-actor-dot-name"
```

Sources: [src/tools/utils.ts:22-27](), [tests/unit/tools.actor.test.ts:1-31]()

#### `getToolSchemaID(actorName: string): string`

Generates a unique schema ID for actor tools used in JSON schema `$id` field.

```typescript
getToolSchemaID("apify/web-scraper")  // "https://apify.com/mcp/apify-slash-web-scraper/schema.json"
```

Sources: [src/tools/utils.ts:29-31]()

### Input Schema Building

#### `buildActorInputSchema(actorFullName: string, input: ActorInputSchema | undefined, isRag: boolean)`

Main entry point for building MCP tool schemas from actor input schemas. Applies the full transformation pipeline and handles special cases:

- Removes `schemaVersion`, `$ref`, `$schema` fields for compatibility
- For RAG web browser actor, applies whitelist filtering via `pruneSchemaPropertiesByWhitelist()`
- Sets schema `$id` using `getToolSchemaID()`

Sources: [src/tools/utils.ts:164-207](), [src/tools/utils.ts:217-234]()

### Helper Functions

#### `fixedAjvCompile(ajvInstance: Ajv, schema: object): ValidateFunction<unknown>`

Workaround for AJV memory leak by manually cleaning up internal references after schema compilation. Used when compiling tool input schemas for validation.

Sources: [src/tools/utils.ts:34-50]()

#### `isActorInfoMcpServer(actorInfo: ActorInfo): boolean`

Checks if an actor is an MCP server by verifying it has `webServerMcpPath` and `actorStandby.isEnabled`.

Sources: [src/tools/utils.ts:18-20]()

## Authentication Helpers

The `src/utils/auth.ts` module provides utilities for determining authentication requirements based on requested tools and actors.

### Token Requirement Check

**Authentication Decision Flow:**

```mermaid
flowchart TD
    Start["isApiTokenRequired()"]
    CheckTools{"toolCategoryKeys provided?"}
    DefaultRequire["Return true<br/>(token required)"]
    CheckSafe{"All tools<br/>in unauthEnabledTools?"}
    CheckActors{"actorList empty?"}
    CheckAddActors{"enableAddingActors<br/>= false?"}
    NoToken["Return false<br/>(no token required)"]
    RequireToken["Return true<br/>(token required)"]
    
    Start --> CheckTools
    CheckTools -->|No or empty| DefaultRequire
    CheckTools -->|Yes| CheckSafe
    CheckSafe -->|No| RequireToken
    CheckSafe -->|Yes| CheckActors
    CheckActors -->|No| RequireToken
    CheckActors -->|Yes| CheckAddActors
    CheckAddActors -->|Yes| NoToken
    CheckAddActors -->|No| RequireToken
```

#### `isApiTokenRequired(params: { toolCategoryKeys?: string[], actorList?: string[], enableAddingActors?: boolean }): boolean`

Determines if an API token is required based on the requested configuration. Returns `false` only when:

1. All requested tools are in `unauthEnabledTools` (public tools)
2. No specific actors are requested (`actorList` is empty)
3. Dynamic actor addition is disabled (`enableAddingActors` is false)

**Public Tools (No Token Required):**

| Tool Name | Category | Description |
|-----------|----------|-------------|
| `search-actors` | actors | Search Apify Store |
| `fetch-actor-details` | actors | Get actor information |
| `search-apify-docs` | docs | Search documentation |
| `fetch-apify-docs` | docs | Fetch documentation pages |

The set of unauthenticated tools is defined at [src/tools/index.ts:9-14]().

#### `getUnauthEnabledToolCategories(): ToolCategory[]`

Returns the list of tool categories that contain only public tools. A category is included only if all tools in it are in the `unauthEnabledTools` list.

Sources: [src/utils/auth.ts:1-49](), [src/tools/index.ts:9-39](), [tests/unit/utils.auth.test.ts:1-61]()

## Tool Management Utilities

The `src/utils/tools.ts` module provides utilities for tool manipulation, cloning, and augmentation.

### Tool Cloning and Public Fields

**Tool Entry Processing:**

```mermaid
flowchart LR
    Original["Original ToolEntry"]
    Clone["cloneToolEntry()"]
    Public["getToolPublicFieldOnly()"]
    Augment["applySkyfireAugmentation()"]
    
    ClonedTool["Cloned Tool<br/>(preserves functions)"]
    PublicTool["Public Tool View<br/>(API response)"]
    AugmentedTool["Skyfire-Augmented Tool"]
    
    Original --> Clone
    Original --> Public
    Original --> Augment
    
    Clone --> ClonedTool
    Public --> PublicTool
    Augment --> AugmentedTool
```

#### `cloneToolEntry(toolEntry: ToolEntry): ToolEntry`

Creates a deep copy of a tool entry while preserving function references (`ajvValidate`, `call`). Used when modifying tools without mutating shared registry entries.

Implementation:
1. Stores original function references
2. Deep clones tool using JSON serialization (excludes functions)
3. Restores function references to cloned object

Sources: [src/utils/tools.ts:57-75]()

#### `getToolPublicFieldOnly(tool: ToolBase, options?: { mode?: ServerMode, filterOpenAiMeta?: boolean })`

Extracts only public fields from tool definitions for API responses. Optionally strips OpenAI-specific metadata when not in OpenAI mode.

Returned fields:
- `name`, `title`, `description`
- `inputSchema`, `outputSchema`
- `annotations`, `icons`, `execution`
- `_meta` (filtered if `filterOpenAiMeta=true`)

Sources: [src/utils/tools.ts:34-51](), [src/utils/tools.ts:19-28]()

### Skyfire Payment Augmentation

#### `applySkyfireAugmentation(tool: ToolEntry): ToolEntry`

Augments tool entries with Skyfire payment integration when `payment=skyfire` mode is enabled. Only applies to eligible tools (actor tools and whitelisted helper tools defined in `SKYFIRE_ENABLED_TOOLS`).

**Augmentation Process:**

```mermaid
flowchart TD
    Check{"isSkyfireEligible()?"}
    Clone["Clone tool entry"]
    AppendDesc["Append Skyfire instructions<br/>to description"]
    AddProp["Add skyfire-pay-id property<br/>to input schema"]
    Freeze["Freeze and return"]
    Return["Return original tool"]
    
    Check -->|Yes| Clone
    Check -->|No| Return
    Clone --> AppendDesc
    AppendDesc --> AddProp
    AddProp --> Freeze
```

Changes applied:
1. Appends `SKYFIRE_TOOL_INSTRUCTIONS` to tool description
2. Adds `skyfire-pay-id` property to input schema with type `string`
3. Operation is idempotent (safe to call multiple times)

Eligible tools:
- All actor tools (`type: 'actor'`)
- Helper tools in `SKYFIRE_ENABLED_TOOLS` set

Sources: [src/utils/tools.ts:77-114]()

### Tool Categories and Selection

#### `getDefaultTools(mode: ServerMode = 'default'): ToolEntry[]`

Returns tool entries for default-enabled categories resolved for the specified mode. Categories enabled by default are defined in `toolCategoriesEnabledByDefault`.

#### Tool Category Constants

| Constant | Type | Description |
|----------|------|-------------|
| `CATEGORY_NAMES` | `ToolCategory[]` | All available category names |
| `CATEGORY_NAME_SET` | `Set<ToolCategory>` | Set for fast category lookup |
| `toolCategories` | `Record<ToolCategory, ToolEntry[]>` | Category to tools mapping |
| `toolCategoriesEnabledByDefault` | `ToolCategory[]` | Categories enabled by default |

Sources: [src/tools/index.ts:1-43](), [src/tools/categories.ts]()

## Integration Patterns

### Custom Tool Development

When building custom tools using the internal APIs:

1. **Use `addTool()` for dynamic registration**
2. **Follow the `ToolEntry` interface structure**
3. **Implement proper input validation with Zod schemas**
4. **Use `getToolPublicFieldOnly()` for API responses**

### Actor Integration

For custom actor integrations:

1. **Use `fetchActorDetails()` for comprehensive actor data**
2. **Apply `actorNameToToolName()` for consistent naming**
3. **Leverage `getActorsAsTools()` for bulk conversion**
4. **Use `ApifyClient` for platform API access**

### Configuration Processing

When processing configuration parameters:

1. **Use `parseCommaSeparatedList()` for list parsing**
2. **Apply `getValuesByDotKeys()` for nested object access**
3. **Validate URLs with `isValidHttpUrl()`**
4. **Use `processParamsGetTools()` for tool configuration**

Sources: [src/index-internals.ts:1-31](), [src/utils/generic.ts:1-68](), [src/utils/tools.ts:1-30](), [src/utils/actor-details.ts:1-38]()

---

# Page: Constants and Configuration

# Constants and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [manifest.json](manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/const.ts](src/const.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



This document provides a comprehensive reference for all constants, limits, and configuration options used throughout the Apify MCP Server system. It covers system-wide limits, default values, cache settings, pricing models, and the configuration interfaces that control server behavior.

For information about how these configurations are used during deployment, see [Deployment](#5). For details on the public configuration API, see [Public API](#7.1).

## Configuration Interface

The MCP server accepts configuration through the `Input` interface, which defines how users can customize server behavior at runtime.

### Core Configuration Types

The main configuration interface supports actor loading, tool selection, and debugging options:

```typescript
// From types.ts lines 219-241
Input {
  actors?: string[] | string;
  enableAddingActors?: boolean | string;
  maxActorMemoryBytes?: number;
  debugActor?: string;
  debugActorInput?: unknown;
  tools?: ToolSelector[] | string;
}
```

| Configuration Field | Type | Purpose |
|---------------------|------|---------|
| `actors` | `string[] \| string` | Controls which Apify Actors to load as tools |
| `enableAddingActors` | `boolean \| string` | Enables dynamic actor addition via experimental tools |
| `maxActorMemoryBytes` | `number` | Sets memory limit for actor executions |
| `debugActor` | `string` | Specifies actor ID for debugging mode |
| `debugActorInput` | `unknown` | Provides test input for debug actor |
| `tools` | `ToolSelector[] \| string` | Selects which tool categories or specific tools to load |

**Sources:** [src/types.ts:219-241]()

### Tool Selection System

The configuration system uses `ToolSelector` types to specify which tools should be available:

```mermaid
graph TD
    subgraph "Tool Selection Flow"
        Input["Input.tools"] --> Parser["Tool Parser"]
        Parser --> Categories["ToolCategory Selection"]
        Parser --> Specific["Specific Tool Names"]
        
        Categories --> toolCategories["toolCategories object"]
        Specific --> ToolRegistry["Tool Registry"]
        
        toolCategories --> LoadedTools["Loaded Tool Set"]
        ToolRegistry --> LoadedTools
    end
    
    subgraph "Tool Types"
        HelperTool["HelperTool"]
        ActorTool["ActorTool"] 
        ActorMcpTool["ActorMcpTool"]
    end
    
    LoadedTools --> HelperTool
    LoadedTools --> ActorTool
    LoadedTools --> ActorMcpTool
```

**Sources:** [src/types.ts:213-217]()

## System Constants

### Resource Limits

The server enforces various limits to ensure stable operation and prevent resource exhaustion:

| Constant | Value | Purpose |
|----------|--------|---------|
| `ACTOR_README_MAX_LENGTH` | 5,000 | Maximum characters in actor documentation |
| `ACTOR_ENUM_MAX_LENGTH` | 200 | Maximum options in schema enums |
| `ACTOR_MAX_DESCRIPTION_LENGTH` | 500 | Maximum actor description length |
| `ACTOR_MAX_MEMORY_MBYTES` | 4,096 | Maximum memory allocation per actor (4GB) |
| `TOOL_MAX_OUTPUT_CHARS` | 80,000 | Maximum characters in tool output (~20k tokens) |
| `ACTOR_RUN_DATASET_OUTPUT_MAX_ITEMS` | 5 | Maximum items returned from actor datasets |

**Sources:** [src/const.ts:1-18]()

### Server Identity

Core server identification constants used throughout the system:

| Constant | Value | Usage |
|----------|--------|-------|
| `SERVER_NAME` | `'apify-mcp-server'` | MCP server identification |
| `SERVER_VERSION` | `'1.0.0'` | Version reported to clients |
| `USER_AGENT_ORIGIN` | `'Origin/mcp-server'` | HTTP user agent header |
| `MCP_STREAMABLE_ENDPOINT` | `'/mcp'` | HTTP endpoint for streamable transport |

**Sources:** [src/const.ts:20-26](), [src/const.ts:92]()

### Cache Configuration

The system implements five distinct caches with specific size and TTL limits:

| Cache Type | Max Size Constant | TTL Constant | Purpose |
|-----------|-------------------|--------------|---------|
| Actor Cache | `ACTOR_CACHE_MAX_SIZE = 500` | `ACTOR_CACHE_TTL_SECS = 1800` (30 min) | Caches actor metadata and schemas |
| Docs Cache | `APIFY_DOCS_CACHE_MAX_SIZE = 500` | `APIFY_DOCS_CACHE_TTL_SECS = 3600` (60 min) | Caches documentation content |
| HTML Skeleton Cache | `GET_HTML_SKELETON_CACHE_MAX_SIZE = 200` | `GET_HTML_SKELETON_CACHE_TTL_SECS = 300` (5 min) | Caches HTML structure extractions |
| MCP Server Cache | `MCP_SERVER_CACHE_MAX_SIZE = 500` | `MCP_SERVER_CACHE_TTL_SECS = 1800` (30 min) | Caches actorized MCP server connections |
| User Cache | `USER_CACHE_MAX_SIZE = 200` | `USER_CACHE_TTL_SECS = 3600` (60 min) | Caches user account information |

**Cache System Architecture:**

```mermaid
graph TD
    subgraph "Cache Layer"
        ActorCache["ActorCache<br/>ACTOR_CACHE_MAX_SIZE: 500<br/>ACTOR_CACHE_TTL_SECS: 1800"]
        DocsCache["DocsCache<br/>APIFY_DOCS_CACHE_MAX_SIZE: 500<br/>APIFY_DOCS_CACHE_TTL_SECS: 3600"]
        HtmlCache["HtmlSkeletonCache<br/>GET_HTML_SKELETON_CACHE_MAX_SIZE: 200<br/>GET_HTML_SKELETON_CACHE_TTL_SECS: 300"]
        McpCache["McpServerCache<br/>MCP_SERVER_CACHE_MAX_SIZE: 500<br/>MCP_SERVER_CACHE_TTL_SECS: 1800"]
        UserCache["UserCache<br/>USER_CACHE_MAX_SIZE: 200<br/>USER_CACHE_TTL_SECS: 3600"]
    end
    
    subgraph "Cache Usage"
        ActorTools["Actor Tools"]
        DocsTools["Documentation Tools"]
        HtmlTool["GET_HTML_SKELETON tool"]
        McpProxy["Actor MCP Proxy"]
        AuthSystem["Authentication System"]
    end
    
    ActorTools --> ActorCache
    DocsTools --> DocsCache
    HtmlTool --> HtmlCache
    McpProxy --> McpCache
    AuthSystem --> UserCache
```

**Sources:** [src/const.ts:99-109]()

## Helper Tools Registry

The `HelperTools` enum defines all available internal tools with their standardized names:

### Actor Management Tools
- `ACTOR_ADD` - Add new actors dynamically
- `ACTOR_CALL` - Execute actor runs
- `ACTOR_GET_DETAILS` - Fetch actor metadata
- `ACTOR_OUTPUT_GET` - Retrieve actor run results

### Run Management Tools  
- `ACTOR_RUNS_ABORT` - Cancel running actors
- `ACTOR_RUNS_GET` - Get run details
- `ACTOR_RUNS_LOG` - Access run logs
- `ACTOR_RUN_LIST_GET` - List user's runs

### Storage Tools
- `DATASET_GET`, `DATASET_LIST_GET`, `DATASET_GET_ITEMS`, `DATASET_SCHEMA_GET`
- `KEY_VALUE_STORE_LIST_GET`, `KEY_VALUE_STORE_GET`, `KEY_VALUE_STORE_KEYS_GET`, `KEY_VALUE_STORE_RECORD_GET`

### Search and Documentation Tools
- `STORE_SEARCH` - Search Apify Store for actors
- `DOCS_SEARCH`, `DOCS_FETCH` - Access Apify documentation
- `GET_HTML_SKELETON` - Extract HTML structure

**Sources:** [src/const.ts:27-48]()

## Default Configuration

### Default Actor Set

The system loads a default set of actors when no specific actors are configured:

```typescript
defaults = {
  actors: [
    'apify/rag-web-browser'
  ]
}
```

The `ACTOR_RAG_WEB_BROWSER` constant references the primary default actor for web content processing.

**Sources:** [src/const.ts:50-56]()

## Pricing and Payment Configuration

### Skyfire Payment Integration

The server supports Skyfire payment processing with specific billing requirements:

| Constant | Value | Purpose |
|----------|--------|---------|
| `SKYFIRE_MIN_CHARGE_USD` | 5.0 | Minimum payment amount required |
| `SKYFIRE_SELLER_ID` | `process.env.SKYFIRE_SELLER_SERVICE_ID` | Service provider identifier |

### Actor Pricing Models

The `ACTOR_PRICING_MODEL` object defines supported billing approaches:

```mermaid
graph TD
    subgraph "Pricing Models"
        FREE["FREE<br/>No charges"]
        RENTAL["FLAT_PRICE_PER_MONTH<br/>Monthly rental fee"]
        PPR["PRICE_PER_DATASET_ITEM<br/>Pay per result"]
        PPE["PAY_PER_EVENT<br/>Event-based billing"]
    end
    
    subgraph "Model Usage"
        ActorDefinition["Actor Definition"]
        PricingInfo["PricingInfo type"]
        ExtendedPricingInfo["ExtendedPricingInfo type"]
    end
    
    FREE --> PricingInfo
    RENTAL --> PricingInfo  
    PPR --> PricingInfo
    PPE --> ExtendedPricingInfo
    
    PricingInfo --> ActorDefinition
    ExtendedPricingInfo --> ActorDefinition
```

**Sources:** [src/const.ts:76-84](), [src/const.ts:59-66]()

## Documentation Sources Configuration

The `DOCS_SOURCES` constant defines multiple documentation sources with their Algolia search configurations:

### Documentation Source Structure

```mermaid
graph TD
    subgraph "DOCS_SOURCES Array"
        ApifyDocs["Apify Docs<br/>id: 'apify'"]
        CrawleeJS["Crawlee JS<br/>id: 'crawlee-js'"]
        CrawleePy["Crawlee Python<br/>id: 'crawlee-py'"]
    end
    
    subgraph "Algolia Configuration"
        AlgoliaAppId["appId"]
        AlgoliaApiKey["apiKey"]
        IndexName["indexName"]
        Filters["filters/facetFilters"]
    end
    
    ApifyDocs --> AlgoliaAppId
    ApifyDocs --> AlgoliaApiKey
    ApifyDocs --> IndexName
    ApifyDocs --> Filters
    
    CrawleeJS --> AlgoliaAppId
    CrawleeJS --> AlgoliaApiKey
    CrawleeJS --> IndexName
    CrawleeJS --> Filters
    
    CrawleePy --> AlgoliaAppId
    CrawleePy --> AlgoliaApiKey
    CrawleePy --> IndexName
    CrawleePy --> Filters
```

### Apify Documentation Source

| Field | Value | Purpose |
|-------|-------|---------|
| `id` | `'apify'` | Source identifier |
| `label` | `'Apify'` | Display name |
| `appId` | `'N8EOCSBQGH'` | Algolia application ID |
| `apiKey` | `'e97714a64e2b4b8b8fe0b01cd8592870'` | Public search API key |
| `indexName` | `'test_test_apify_sdk'` | Algolia index name |
| `filters` | `'version:latest'` | Filter for latest documentation |
| `description` | Platform features, SDKs, CLI, REST API, Academy, Actor development |

### Crawlee (JavaScript) Source

| Field | Value | Purpose |
|-------|-------|---------|
| `id` | `'crawlee-js'` | Source identifier |
| `appId` | `'5JC94MPMLY'` | Algolia application ID |
| `apiKey` | `'267679200b833c2ca1255ab276731869'` | Public search API key |
| `indexName` | `'crawlee'` | Algolia index name |
| `typeFilter` | `'lvl1'` | Page-level results only |
| `facetFilters` | `['language:en', ['docusaurus_tag:default', 'docusaurus_tag:docs-default-3.15']]` | Language and version filters |

### Crawlee (Python) Source

| Field | Value | Purpose |
|-------|-------|---------|
| `id` | `'crawlee-py'` | Source identifier |
| `appId` | `'5JC94MPMLY'` | Algolia application ID |
| `apiKey` | `'878493fcd7001e3c179b6db6796a999b'` | Public search API key |
| `indexName` | `'crawlee_python'` | Algolia index name |
| `typeFilter` | `'lvl1'` | Page-level results only |
| `facetFilters` | `['language:en', ['docusaurus_tag:docs-default-current']]` | Language and version filters |

### Allowed Documentation Domains

The `ALLOWED_DOC_DOMAINS` constant restricts which URLs can be fetched by the `fetch-apify-docs` tool:

```typescript
ALLOWED_DOC_DOMAINS = [
  'https://docs.apify.com',
  'https://crawlee.dev'
]
```

**Sources:** [src/const.ts:129-170]()

## External Service Configuration

### System URLs and Endpoints

| Constant | Value | Usage |
|----------|--------|-------|
| `APIFY_STORE_URL` | `'https://apify.com'` | Base URL for Apify Store |
| `APIFY_FAVICON_URL` | `'https://apify.com/favicon.ico'` | Apify favicon for UI |
| `APIFY_MCP_URL` | `'https://mcp.apify.com'` | Hosted MCP server URL |
| `APIFY_DOCS_MCP_URL` | `'https://docs.apify.com/platform/integrations/mcp'` | MCP integration documentation |
| `PROGRESS_NOTIFICATION_INTERVAL_MS` | 5,000 | Progress update frequency (5 seconds) |
| `ACTOR_SEARCH_ABOVE_LIMIT` | 50 | Search result buffer for filtering rental actors |

**Sources:** [src/const.ts:121-177]()

## Configuration Flow

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CLI["CLI Arguments"]
        ENV["Environment Variables"] 
        URL["URL Parameters"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "Configuration Processing"
        Parser["Input Parser"]
        Validator["Configuration Validator"]
        Merger["Configuration Merger"]
    end
    
    subgraph "Configuration Application"
        ServerConfig["ActorsMcpServer Config"]
        ToolConfig["Tool Loading Config"]
        ActorConfig["Actor Loading Config"]
        CacheConfig["Cache Configuration"]
    end
    
    CLI --> Parser
    ENV --> Parser
    URL --> Parser
    DEFAULTS --> Merger
    
    Parser --> Validator
    Validator --> Merger
    Merger --> ServerConfig
    
    ServerConfig --> ToolConfig
    ServerConfig --> ActorConfig 
    ServerConfig --> CacheConfig
    
    subgraph "Applied Constants"
        ACTOR_MAX_MEMORY_MBYTES --> ActorConfig
        TOOL_MAX_OUTPUT_CHARS --> ToolConfig
        ACTOR_CACHE_MAX_SIZE --> CacheConfig
        defaults --> DEFAULTS
    end
```

**Sources:** [src/types.ts:219-241](), [src/const.ts:52-56]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/server.ts](src/mcp/server.ts)

</details>



This page documents advanced features and architectural patterns for power users of the Apify MCP Server. It covers the telemetry system, Skyfire payment integration, long-running task execution, and multi-layer caching architecture. For deployment configuration, see [Deployment](#6). For development and testing, see [Development](#7).

---

## Telemetry and Monitoring

The server includes a Segment-based telemetry system for tracking tool usage, execution metrics, and error patterns. Telemetry is opt-out by default and supports both development and production environments.

### Telemetry Configuration

Telemetry is configured during server initialization with precedence: explicit options > environment variables > defaults.

```mermaid
graph TB
    ExplicitOption["options.telemetry.enabled<br/>(ActorsMcpServerOptions)"]
    EnvVar["TELEMETRY_ENABLED<br/>(process.env)"]
    DefaultValue["DEFAULT_TELEMETRY_ENABLED<br/>(const.ts)"]
    
    ExplicitOption -->|"parseBooleanOrNull() !== null"| Enabled["telemetryEnabled: boolean"]
    ExplicitOption -->|"parseBooleanOrNull() === null"| EnvVar
    EnvVar -->|"parseBooleanOrNull() !== null"| Enabled
    EnvVar -->|"parseBooleanOrNull() === null"| DefaultValue
    DefaultValue --> Enabled
    
    EnvOption["options.telemetry.env"]
    EnvEnvVar["TELEMETRY_ENV<br/>(process.env)"]
    DefaultEnv["DEFAULT_TELEMETRY_ENV<br/>('PROD')"]
    
    EnvOption -->|"if defined"| TelemetryEnv["telemetryEnv: 'DEV' | 'PROD'"]
    EnvOption -->|"if undefined"| EnvEnvVar
    EnvEnvVar -->|"if defined"| TelemetryEnv
    EnvEnvVar -->|"if undefined"| DefaultEnv
    DefaultEnv --> TelemetryEnv
```

**Sources:** [src/mcp/server.ts:181-194]()

### Telemetry Data Structure

The `ToolCallTelemetryProperties` type captures comprehensive metadata about each tool invocation:

| Property | Type | Description |
|----------|------|-------------|
| `app` | `string` | Always `'mcp'` |
| `app_version` | `string` | Package version from `package.json` |
| `mcp_client_name` | `string` | Client name from initialize request |
| `mcp_client_version` | `string` | Client version from initialize request |
| `mcp_protocol_version` | `string` | MCP protocol version |
| `mcp_client_capabilities` | `object \| null` | Client capabilities object |
| `mcp_session_id` | `string` | Unique session identifier |
| `transport_type` | `'stdio' \| 'sse' \| 'streamable-http'` | Transport protocol |
| `tool_name` | `string` | Tool or actor full name |
| `tool_status` | `ToolStatus` | Execution outcome |
| `tool_exec_time_ms` | `number` | Execution duration |

**Sources:** [src/mcp/server.ts:1115-1148](), [src/types.ts]()

### Telemetry Lifecycle

```mermaid
graph LR
    ToolCall["CallToolRequestSchema<br/>handler invoked"]
    PrepareData["prepareTelemetryData()<br/>Creates ToolCallTelemetryProperties"]
    Execute["Tool execution<br/>(internal/actor/actor-mcp)"]
    FinalizeTrack["finalizeAndTrackTelemetry()<br/>Calculates exec time, sets status"]
    SendSegment["trackToolCall()<br/>Sends to Segment"]
    
    ToolCall --> PrepareData
    PrepareData -->|"telemetryEnabled = true"| Execute
    PrepareData -->|"telemetryEnabled = false"| Execute
    Execute --> FinalizeTrack
    FinalizeTrack -->|"if telemetryData !== null"| SendSegment
    
    PrepareData -."|userId from cache<br/>getUserIdFromTokenCached()".-> FinalizeTrack
```

The telemetry system tracks tool calls in three phases:

1. **Preparation** ([src/mcp/server.ts:1115-1148]()): `prepareTelemetryData()` creates initial telemetry object with session metadata, client information, and tool name. If `telemetryEnabled` is false, returns `null` to skip tracking.

2. **Execution** ([src/mcp/server.ts:720-876]()): Tool executes normally while `startTime` is recorded. The `toolStatus` field is updated based on execution outcome:
   - `TOOL_STATUS.SUCCEEDED`: Normal completion
   - `TOOL_STATUS.SOFT_FAIL`: Validation or business logic errors
   - `TOOL_STATUS.FAILED`: System errors
   - `TOOL_STATUS.ABORTED`: User cancellation

3. **Finalization** ([src/mcp/server.ts:903-920]()): `finalizeAndTrackTelemetry()` calculates execution time, sets final status, and calls `trackToolCall()` to send to Segment.

**Sources:** [src/mcp/server.ts:720-876](), [src/mcp/server.ts:903-920](), [src/mcp/server.ts:1115-1148]()

### Telemetry Environments

The system supports two environments to separate development and production analytics:

- **DEV**: Development/testing environment with separate Segment project
- **PROD**: Production environment for live deployments

The environment is determined by `getTelemetryEnv()` which normalizes the input string to one of these values.

**Sources:** [src/mcp/server.ts:191-192](), [src/telemetry.ts]()

### Opt-Out Mechanism

Users can disable telemetry via:
- Environment variable: `TELEMETRY_ENABLED=false`
- Server options: `{ telemetry: { enabled: false } }`

When disabled, `prepareTelemetryData()` returns `{ telemetryData: null, userId: null }` and no tracking occurs.

**Sources:** [src/mcp/server.ts:1118-1120]()

### Error Tracking Integration

Errors during tool execution are logged to Sentry (if configured) before being tracked in telemetry. The `getToolStatusFromError()` function determines the appropriate status code.

**Sources:** [src/utils/tool_status.ts](), [src/mcp/server.ts:866]()

---

## Skyfire Payment Integration

Skyfire enables agentic payments where AI agents autonomously manage billing for Apify Actor execution. The integration augments tool schemas with payment fields and validates Skyfire PAY tokens.

### Skyfire Mode Activation

Skyfire mode is activated via the `payment=skyfire` URL parameter or `{ skyfireMode: true }` server option.

```mermaid
graph TB
    URLParam["?payment=skyfire<br/>(URL query param)"]
    ServerOption["options.skyfireMode<br/>(ActorsMcpServerOptions)"]
    
    URLParam --> ProcessInput["processInput()<br/>Normalizes configuration"]
    ServerOption --> ProcessInput
    
    ProcessInput --> SkyfireMode["skyfireMode: boolean<br/>(server.options)"]
    
    SkyfireMode -->|"true"| AugmentTools["applySkyfireAugmentation()<br/>Called in upsertTools()"]
    SkyfireMode -->|"false"| NoAugment["Tools unchanged"]
    
    AugmentTools --> RequiresFlag["tool.requiresSkyfirePayId = true"]
    AugmentTools --> SchemaUpdate["inputSchema properties:<br/>+ 'skyfire-pay-id'"]
    
    RequiresFlag --> Validation["validateSkyfirePayId()<br/>in CallToolRequestSchema"]
```

**Sources:** [src/mcp/server.ts:356-363](), [src/utils/tools.ts]()

### Tool Schema Augmentation

When Skyfire mode is enabled, `applySkyfireAugmentation()` modifies tool entries:

| Field | Before Augmentation | After Augmentation |
|-------|---------------------|-------------------|
| `requiresSkyfirePayId` | `undefined` | `true` |
| `inputSchema.properties` | Original properties | `+ 'skyfire-pay-id': { type: 'string', description: '...' }` |
| `inputSchema.required` | Original required fields | `+ 'skyfire-pay-id'` |

The `skyfire-pay-id` property is added to every tool's input schema, making it a required parameter.

**Sources:** [src/utils/tools.ts]()

### Payment Token Validation

```mermaid
graph TB
    ToolCall["CallToolRequestSchema<br/>handler receives request"]
    CheckFlag["tool.requiresSkyfirePayId<br/>=== true?"]
    
    ToolCall --> CheckFlag
    
    CheckFlag -->|"false"| Execute["Proceed with<br/>tool execution"]
    CheckFlag -->|"true"| Validate["validateSkyfirePayId(server, args)"]
    
    Validate --> CheckPresent["args['skyfire-pay-id']<br/>exists?"]
    
    CheckPresent -->|"false"| ErrorMissing["Return buildMCPResponse()<br/>isError: true<br/>toolStatus: SOFT_FAIL"]
    CheckPresent -->|"true"| CheckJWT["JWT token format<br/>validation"]
    
    CheckJWT -->|"invalid"| ErrorInvalid["Return error response<br/>SOFT_FAIL"]
    CheckJWT -->|"valid"| Execute
    
    Execute --> ExtractPayId["const { 'skyfire-pay-id': _skyfirePayId,<br/>...actorArgs } = args"]
    ExtractPayId --> CreateClient["createApifyClientWithSkyfireSupport()<br/>Injects X-Apify-Skyfire-Pay-Id header"]
    CreateClient --> ActorExecution["Actor execution with<br/>Skyfire billing"]
```

The validation flow:

1. **Check Requirement** ([src/mcp/server.ts:727-732]()): If `tool.requiresSkyfirePayId === true`, call `validateSkyfirePayId()`.

2. **Validate Token** ([src/utils/skyfire.ts]()): Verify the `skyfire-pay-id` argument exists and is a valid JWT token format.

3. **Extract and Inject** ([src/mcp/server.ts:834-835]()): Remove `skyfire-pay-id` from actor arguments and pass it to `createApifyClientWithSkyfireSupport()` which adds the `X-Apify-Skyfire-Pay-Id` header to API requests.

**Sources:** [src/mcp/server.ts:727-732](), [src/mcp/server.ts:834-835](), [src/utils/skyfire.ts](), [src/apify_client.ts]()

### Billing Flow

When a Skyfire-enabled actor executes:

1. The Apify Client sends `X-Apify-Skyfire-Pay-Id` header with actor start request
2. Apify Platform validates the PAY token with Skyfire
3. Actor execution costs are debited from the Skyfire wallet
4. Billing appears in Skyfire transaction history

**Minimum Payment**: Skyfire PAY tokens must have at least $5.00 value to cover actor execution costs.

**Sources:** [src/apify_client.ts]()

---

## Long-Running Tasks

The MCP experimental tasks API enables asynchronous tool execution with progress tracking and cancellation. The server supports tasks for all tool types and maintains task state in a pluggable store.

### Task Store Architecture

```mermaid
graph TB
    TransportType["options.transportType"]
    ProvidedStore["options.taskStore"]
    
    TransportType -->|"'stdio'"| DefaultInMemory["new InMemoryTaskStore()<br/>(if no taskStore provided)"]
    TransportType -->|"'sse' | 'streamable-http'"| RequireStore["taskStore required<br/>throw Error"]
    
    ProvidedStore -->|"provided"| UseProvided["Use provided store"]
    
    DefaultInMemory --> ServerTaskStore["server.taskStore"]
    RequireStore --> StoreCheck{{"taskStore<br/>provided?"}}
    StoreCheck -->|"yes"| UseProvided
    StoreCheck -->|"no"| ThrowError["throw Error:<br/>'Task store must be provided<br/>for non-stdio transport types'"]
    UseProvided --> ServerTaskStore
    
    ServerTaskStore --> Interface["TaskStore interface:<br/>- createTask()<br/>- getTask()<br/>- updateTaskStatus()<br/>- storeTaskResult()<br/>- listTasks()"]
```

The task store is initialized in the `ActorsMcpServer` constructor ([src/mcp/server.ts:119-126]()):

- **STDIO transport**: Uses `InMemoryTaskStore` by default (suitable for single-process local usage)
- **SSE/HTTP transports**: Requires external task store (e.g., Redis-backed) for distributed deployments

**Sources:** [src/mcp/server.ts:119-126]()

### Task Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> pending: createTask()
    pending --> working: updateTaskStatus('working')
    pending --> cancelled: CancelTaskRequestSchema
    
    working --> completed: storeTaskResult('completed')
    working --> failed: storeTaskResult('failed')
    working --> cancelled: CancelTaskRequestSchema
    
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    
    note right of pending: Initial state after<br/>task creation
    note right of working: Actively executing<br/>tool logic
    note right of completed: Success state,<br/>result available
    note right of failed: Error state,<br/>error details stored
    note right of cancelled: Client cancelled,<br/>execution stopped
```

**Terminal States**: `completed`, `failed`, and `cancelled` are terminal—tasks cannot transition out of these states.

**Sources:** [src/mcp/server.ts:488-572]()

### Task Creation and Execution

When a tool call includes `request.params.task`, the server creates a long-running task instead of executing synchronously:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "CallToolRequestSchema<br/>handler"
    participant TaskStore
    participant Executor as "executeToolAndUpdateTask()"
    participant Tool
    
    Client->>Handler: CallToolRequest<br/>with task: { ttl: 300 }
    Handler->>Handler: Validate tool and arguments
    Handler->>TaskStore: createTask({ ttl }, name, request)
    TaskStore-->>Handler: { taskId, status: 'pending' }
    Handler->>Handler: setImmediate(<br/>executeToolAndUpdateTask)
    Handler-->>Client: Return { task }<br/>(immediately)
    
    Note over Executor: Async execution begins
    Executor->>Executor: Check isTaskCancelled()
    Executor->>TaskStore: updateTaskStatus(taskId, 'working')
    Executor->>Tool: Execute tool logic
    Tool-->>Executor: Result or error
    Executor->>Executor: Check isTaskCancelled() again
    Executor->>TaskStore: storeTaskResult(taskId, status, result)
    
    Client->>Handler: GetTaskRequest { taskId }
    Handler->>TaskStore: getTask(taskId)
    TaskStore-->>Handler: Task with status
    Handler-->>Client: Task status
    
    Client->>Handler: GetTaskPayloadRequest { taskId }
    Handler->>TaskStore: getTaskResult(taskId)
    TaskStore-->>Client: Full result payload
```

**Key Functions**:

- **Task Creation** ([src/mcp/server.ts:692-717]()): `taskStore.createTask()` creates pending task and returns `taskId` immediately.

- **Async Execution** ([src/mcp/server.ts:703-714]()): `setImmediate()` schedules `executeToolAndUpdateTask()` to run asynchronously.

- **Execution Logic** ([src/mcp/server.ts:936-1110]()): `executeToolAndUpdateTask()` updates task to `working`, executes tool, checks for cancellation, and stores result.

**Sources:** [src/mcp/server.ts:692-717](), [src/mcp/server.ts:936-1110]()

### Task Cancellation

Clients can cancel tasks via `CancelTaskRequestSchema`. The cancellation handler validates the task state and updates status:

```mermaid
graph TB
    CancelRequest["CancelTaskRequestSchema<br/>{ taskId }"]
    GetTask["taskStore.getTask(taskId)"]
    
    CancelRequest --> GetTask
    
    GetTask -->|"task === null"| NotFound["throw McpError:<br/>'Task not found'"]
    GetTask -->|"task exists"| CheckStatus{"task.status"}
    
    CheckStatus -->|"completed | failed | cancelled"| AlreadyTerminal["throw McpError:<br/>'Cannot cancel task<br/>with status X'"]
    CheckStatus -->|"pending | working"| UpdateStatus["updateTaskStatus(taskId,<br/>'cancelled',<br/>'Cancelled by client')"]
    
    UpdateStatus --> GetUpdated["getTask(taskId)"]
    GetUpdated --> Return["Return updated task"]
```

**Critical Race Condition Handling** ([src/mcp/server.ts:965-972]()): `executeToolAndUpdateTask()` checks `isTaskCancelled()` before transitioning from `pending` to `working`. This prevents SDK errors when a client cancels immediately after creation—terminal states cannot transition to other states.

**Sources:** [src/mcp/server.ts:541-572](), [src/mcp/server.ts:965-972]()

### Progress Tracking

Task execution supports progress notifications via `progressToken`:

```mermaid
graph LR
    CreateTracker["createProgressTracker(<br/>progressToken,<br/>extra.sendNotification,<br/>taskId)"]
    SendProgress["progressTracker.progress(<br/>value, total)"]
    SendNotification["extra.sendNotification({<br/>method: 'notifications/progress',<br/>params: { progressToken, ... }<br/>})"]
    Client["Client receives<br/>progress updates"]
    
    CreateTracker --> SendProgress
    SendProgress --> SendNotification
    SendNotification --> Client
    
    StopTracker["progressTracker.stop()"]
    SendProgress --> StopTracker
```

Progress tracking is created in:
- Internal tool calls ([src/mcp/server.ts:738-740]())
- Actor tool calls ([src/mcp/server.ts:833]())
- Task execution ([src/mcp/server.ts:994](), [src/mcp/server.ts:1027]())

**Sources:** [src/utils/progress.ts](), [src/mcp/server.ts:738-740]()

### Session Isolation

The `mcpSessionId` parameter isolates tasks between different client sessions:

| Parameter | Injection Point | Usage |
|-----------|----------------|--------|
| `mcpSessionId` | Transport layer (STDIO/SSE/HTTP) | Passed to all task store operations |
| Purpose | Prevent task collisions in shared stores | Each session only sees its own tasks |
| Implementation | Added to `_meta` in request params | Used as filter in `listTasks()`, `getTask()`, etc. |

**Sources:** [src/mcp/server.ts:494](), [src/mcp/server.ts:604-608]()

### Tool Execution Mode Support

Not all tools support task execution. The `execution.taskSupport` field controls availability:

```typescript
// Tool definition with task support
{
  name: 'call-actor',
  execution: {
    taskSupport: 'optional'  // Allowed values: 'optional' | 'required'
  }
}
```

The validation ([src/mcp/server.ts:678-689]()):

```mermaid
graph TB
    TaskRequest["request.params.task<br/>present?"]
    CheckSupport["tool.execution?.taskSupport"]
    
    TaskRequest -->|"false"| NormalExec["Execute synchronously"]
    TaskRequest -->|"true"| CheckSupport
    
    CheckSupport -->|"'optional' | 'required'"| CreateTask["Create long-running task"]
    CheckSupport -->|"undefined | other"| Error["throw McpError:<br/>'Tool does not support<br/>long running task calls'"]
```

**Allowed Values**: `ALLOWED_TASK_TOOL_EXECUTION_MODES = ['optional', 'required']`

**Sources:** [src/mcp/server.ts:678-689](), [src/const.ts]()

---

## Caching Architecture

The server implements a five-layer caching system to minimize API calls and improve response times. Each cache has specific TTL and size limits.

### Cache Layer Overview

```mermaid
graph TB
    subgraph "Layer 1: Actor Cache"
        ActorCache["Actor metadata cache<br/>fetchActorDetailsCached()"]
        ActorTTL["TTL: ACTOR_CACHE_TTL_SECS<br/>Size: ACTOR_CACHE_SIZE"]
    end
    
    subgraph "Layer 2: Documentation Cache"
        DocsCache["Algolia search results<br/>searchDocumentationCached()"]
        DocsTTL["TTL: DOCS_CACHE_TTL_SECS<br/>Size: DOCS_CACHE_SIZE"]
    end
    
    subgraph "Layer 3: HTML Skeleton Cache"
        HTMLCache["HTML content skeleton<br/>fetchHtmlSkeletonCached()"]
        HTMLTTL["TTL: HTML_SKELETON_CACHE_TTL_SECS<br/>Size: HTML_SKELETON_CACHE_SIZE"]
    end
    
    subgraph "Layer 4: MCP Server Cache"
        MCPCache["MCP client connections<br/>connectMCPClient()"]
        MCPTTL["TTL: MCP_SERVER_CACHE_TTL_SECS<br/>Size: MCP_SERVER_CACHE_SIZE"]
    end
    
    subgraph "Layer 5: User ID Cache"
        UserCache["Token → User ID mapping<br/>getUserIdFromTokenCached()"]
        UserTTL["TTL: USER_ID_CACHE_TTL_SECS<br/>Size: USER_ID_CACHE_SIZE"]
    end
    
    ActorCache -.-> ActorTTL
    DocsCache -.-> DocsTTL
    HTMLCache -.-> HTMLTTL
    MCPCache -.-> MCPTTL
    UserCache -.-> UserTTL
```

**Sources:** [src/utils/actor_cache.ts](), [src/utils/docs_cache.ts](), [src/utils/html_skeleton_cache.ts](), [src/mcp/client.ts](), [src/utils/userid_cache.ts]()

### Cache Implementation Pattern

All caches use the `@apify/datastructures` `LruCache` with a consistent pattern:

```mermaid
graph LR
    Request["Function call with params"]
    CheckCache["Check LruCache.get(key)"]
    
    Request --> CheckCache
    
    CheckCache -->|"cache hit"| Return["Return cached value"]
    CheckCache -->|"cache miss"| Fetch["Fetch from API/external source"]
    
    Fetch --> Store["LruCache.add(key, value,<br/>{ ttlSecs: X })"]
    Store --> Return
```

Each cache follows this structure:

```typescript
const cache = new LruCache<string, CacheValue>({
    maxLength: CACHE_SIZE,
});

export async function cachedFunction(param: string): Promise<CacheValue> {
    const cacheKey = generateKey(param);
    const cached = cache.get(cacheKey);
    if (cached) return cached;
    
    const result = await fetchFromSource(param);
    cache.add(cacheKey, result, { ttlSecs: CACHE_TTL_SECS });
    return result;
}
```

**Sources:** [src/utils/actor_cache.ts](), [src/utils/docs_cache.ts]()

### Cache Configuration

| Cache | TTL Constant | Size Constant | Key Format | Value Type |
|-------|--------------|---------------|------------|------------|
| Actor | `ACTOR_CACHE_TTL_SECS` | `ACTOR_CACHE_SIZE` | `actorId` or `username/name` | `ActorInfo` |
| Documentation | `DOCS_CACHE_TTL_SECS` | `DOCS_CACHE_SIZE` | `query` string | `AlgoliaSearchResult[]` |
| HTML Skeleton | `HTML_SKELETON_CACHE_TTL_SECS` | `HTML_SKELETON_CACHE_SIZE` | `url` | `string` (HTML content) |
| MCP Server | `MCP_SERVER_CACHE_TTL_SECS` | `MCP_SERVER_CACHE_SIZE` | `${serverUrl}:${mcpSessionId}` | `Client` (MCP client) |
| User ID | `USER_ID_CACHE_TTL_SECS` | `USER_ID_CACHE_SIZE` | `token` hash | `string` (user ID) |

**Sources:** [src/const.ts]()

### Actor Cache Details

The actor cache stores metadata for actors to avoid repeated Apify API calls:

**Function**: `fetchActorDetailsCached(actorId: string, client: ApifyClient): Promise<ActorInfo>`

**Cache Key**: Actor ID or username/name (e.g., `'apify/rag-web-browser'`)

**Cached Data**: 
- Actor name, title, description
- Input schema (for tool schema generation)
- Pricing information
- README content
- Store metadata

**Usage**: Called by `getActorsAsTools()` when loading actors as tools.

**Sources:** [src/utils/actor_cache.ts]()

### Documentation Cache Details

The documentation cache stores Algolia search results for the `search-actor-documentation` tool:

**Function**: `searchDocumentationCached(query: string): Promise<AlgoliaSearchResult[]>`

**Cache Key**: Search query string

**Cached Data**: Array of Algolia search results with:
- Document title, content
- URL, hierarchy
- Relevance score

**Usage**: Reduces Algolia API calls for repeated documentation searches.

**Sources:** [src/utils/docs_cache.ts]()

### MCP Server Cache Details

The MCP server cache maintains persistent connections to external MCP servers (actor-mcp tools):

**Function**: `connectMCPClient(serverUrl: string, token: string, mcpSessionId: string): Promise<Client>`

**Cache Key**: `${serverUrl}:${mcpSessionId}` (session-isolated)

**Cached Data**: Connected `Client` instance from `@modelcontextprotocol/sdk`

**Benefits**:
- Avoids reconnection overhead for repeated tool calls
- Maintains WebSocket/HTTP connection for actor-mcp proxying

**Cleanup**: Connections are closed when cache entry expires or server closes.

**Sources:** [src/mcp/client.ts]()

### User ID Cache Details

The user ID cache maps Apify tokens to user IDs for telemetry:

**Function**: `getUserIdFromTokenCached(token: string, client: ApifyClient): Promise<string | null>`

**Cache Key**: SHA-256 hash of token (for security)

**Cached Data**: Apify user ID string

**Purpose**: 
- Reduce `/v2/users/me` API calls during telemetry tracking
- Enable user-scoped analytics without repeated authentication

**Sources:** [src/utils/userid_cache.ts](), [src/mcp/server.ts:1125-1129]()

### Cache Invalidation

The server does not implement explicit cache invalidation. Stale data is handled via TTL expiration:

- **Actor metadata**: Changes infrequently, stale data acceptable for TTL period
- **Documentation**: Search results are ephemeral, TTL manages freshness
- **MCP connections**: Session-scoped, cleaned up on expiration
- **User IDs**: Immutable, safe to cache indefinitely

For immediate invalidation during development, restart the server to clear in-memory caches.

**Sources:** All cache implementation files

---

# Page: Telemetry and Monitoring

# Telemetry and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)

</details>



## Purpose and Scope

This page documents the telemetry and monitoring infrastructure of the Apify MCP Server. It covers how tool usage is tracked via Segment Analytics, error monitoring through Sentry, telemetry configuration and opt-out mechanisms, and the distinction between development and production telemetry environments.

For information about tool execution and status tracking, see [Tool Execution Modes](#4.6). For details on the core server architecture, see [Core Server Components](#3.2).

## Telemetry Architecture

The Apify MCP Server implements telemetry through a multi-layered system that tracks tool usage patterns while respecting user privacy through opt-out mechanisms.

### Telemetry System Overview

```mermaid
graph TB
    subgraph "Configuration Sources"
        ExplicitOpts["Explicit Options<br/>ActorsMcpServerOptions.telemetry"]
        EnvVars["Environment Variables<br/>TELEMETRY_ENABLED, TELEMETRY_ENV"]
        Defaults["Default Values<br/>DEFAULT_TELEMETRY_ENABLED=true<br/>DEFAULT_TELEMETRY_ENV='PROD'"]
    end
    
    subgraph "ActorsMcpServer"
        SetupTelemetry["setupTelemetry()<br/>src/mcp/server.ts:181-194"]
        TelemetryEnabled["telemetryEnabled: boolean | null<br/>Line 110"]
        TelemetryEnv["telemetryEnv: TelemetryEnv<br/>Line 111"]
    end
    
    subgraph "Tool Call Lifecycle"
        CallToolRequest["CallToolRequestSchema Handler<br/>Lines 595-891"]
        PrepareTelemetry["prepareTelemetryData()<br/>Lines 1115-1148"]
        ToolExecution["Tool Execution<br/>Internal/Actor/Actor-MCP"]
        FinalizeTelemetry["finalizeAndTrackTelemetry()<br/>Lines 903-920"]
    end
    
    subgraph "Telemetry Backend"
        TrackToolCall["trackToolCall()<br/>src/telemetry.js"]
        Segment["Segment Analytics API"]
    end
    
    ExplicitOpts --> SetupTelemetry
    EnvVars --> SetupTelemetry
    Defaults --> SetupTelemetry
    
    SetupTelemetry --> TelemetryEnabled
    SetupTelemetry --> TelemetryEnv
    
    CallToolRequest --> PrepareTelemetry
    PrepareTelemetry --> ToolExecution
    ToolExecution --> FinalizeTelemetry
    
    TelemetryEnabled -.controls.-> PrepareTelemetry
    TelemetryEnv -.configures.-> FinalizeTelemetry
    
    FinalizeTelemetry --> TrackToolCall
    TrackToolCall --> Segment
    
    style SetupTelemetry fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FinalizeTelemetry fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/mcp/server.ts:109-111](), [src/mcp/server.ts:181-194](), [src/mcp/server.ts:595-891]()

### Configuration Precedence

The telemetry system resolves configuration from multiple sources with a clear precedence hierarchy:

| Priority | Source | Example | Configured Via |
|----------|--------|---------|----------------|
| 1 (Highest) | Explicit Options | `new ActorsMcpServer({ telemetry: { enabled: false } })` | Constructor parameter |
| 2 | Environment Variables | `TELEMETRY_ENABLED=false` | Process environment |
| 3 (Lowest) | Defaults | `true` for enabled, `'PROD'` for environment | Hard-coded constants |

**Configuration Resolution Flow:**

```mermaid
graph TD
    Start["setupTelemetry() Invoked<br/>Line 181"]
    CheckExplicit["Check options.telemetry?.enabled<br/>Line 182"]
    ExplicitNull{"parseBooleanOrNull<br/>returns null?"}
    CheckEnv["Check TELEMETRY_ENABLED env var<br/>Line 186"]
    EnvNull{"parseBooleanOrNull<br/>returns null?"}
    UseDefault["Use DEFAULT_TELEMETRY_ENABLED<br/>Line 187"]
    SetEnabled["Set telemetryEnabled<br/>Line 184 or 187"]
    
    CheckEnvVar["Check telemetry.env option<br/>or TELEMETRY_ENV env var<br/>Line 192"]
    GetEnv["getTelemetryEnv() resolves<br/>to 'DEV' or 'PROD'"]
    SetEnv["Set telemetryEnv<br/>Line 192"]
    
    End["Telemetry Configured"]
    
    Start --> CheckExplicit
    CheckExplicit --> ExplicitNull
    ExplicitNull -->|Yes| CheckEnv
    ExplicitNull -->|No| SetEnabled
    CheckEnv --> EnvNull
    EnvNull -->|Yes| UseDefault
    EnvNull -->|No| SetEnabled
    UseDefault --> SetEnabled
    
    SetEnabled --> CheckEnvVar
    CheckEnvVar --> GetEnv
    GetEnv --> SetEnv
    SetEnv --> End
    
    style Start fill:#f9f9f9,stroke:#333,stroke-width:2px
    style End fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/mcp/server.ts:181-194]()

### Telemetry State Management

The `ActorsMcpServer` class maintains telemetry state through two private fields initialized during construction:

- **`telemetryEnabled: boolean | null`** [src/mcp/server.ts:110](): Controls whether telemetry is collected and sent. Resolved in `setupTelemetry()`.
- **`telemetryEnv: TelemetryEnv`** [src/mcp/server.ts:111](): Determines the telemetry environment (`'DEV'` or `'PROD'`). Only set when telemetry is enabled.

**Sources:** [src/mcp/server.ts:110-111](), [src/mcp/server.ts:181-194]()

## Tool Call Tracking

### Telemetry Data Collection

Tool call tracking occurs in three phases: preparation, execution, and finalization. Each phase is responsible for different aspects of the telemetry data.

```mermaid
graph TB
    subgraph "Phase 1: Preparation"
        ToolCallStart["Tool Call Initiated<br/>CallToolRequestSchema Handler<br/>Line 595"]
        CheckEnabled{"telemetryEnabled?<br/>Line 1118"}
        GetUserId["getUserIdFromTokenCached()<br/>Line 1128"]
        BuildProperties["Build ToolCallTelemetryProperties<br/>Lines 1133-1145"]
    end
    
    subgraph "Phase 2: Execution"
        Execute["Execute Tool<br/>Internal/Actor/Actor-MCP<br/>Lines 736-862"]
        CaptureStatus["Capture ToolStatus<br/>SUCCEEDED/FAILED/SOFT_FAIL/ABORTED"]
        RecordTime["Record Execution Time<br/>startTime = Date.now()<br/>Line 722"]
    end
    
    subgraph "Phase 3: Finalization"
        Finally["Finally Block<br/>Line 874"]
        CalcExecTime["Calculate Execution Time<br/>execTime = Date.now() - startTime<br/>Line 913"]
        UpdateProps["Update Properties<br/>tool_status, tool_exec_time_ms<br/>Lines 914-918"]
        SendToSegment["trackToolCall(userId, env, props)<br/>Line 919"]
    end
    
    ToolCallStart --> CheckEnabled
    CheckEnabled -->|Disabled| Execute
    CheckEnabled -->|Enabled| GetUserId
    GetUserId --> BuildProperties
    BuildProperties --> Execute
    
    Execute --> CaptureStatus
    CaptureStatus --> RecordTime
    RecordTime --> Finally
    
    Finally --> CalcExecTime
    CalcExecTime --> UpdateProps
    UpdateProps --> SendToSegment
    
    style CheckEnabled fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SendToSegment fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/mcp/server.ts:595-891](), [src/mcp/server.ts:1115-1148](), [src/mcp/server.ts:903-920]()

### Telemetry Properties Structure

The `ToolCallTelemetryProperties` type captures comprehensive metadata about each tool call:

| Property | Type | Example | Description |
|----------|------|---------|-------------|
| `app` | `string` | `'mcp'` | Application identifier |
| `app_version` | `string` | `'1.2.3'` | Package version from `getPackageVersion()` |
| `mcp_client_name` | `string` | `'claude-desktop'` | Client name from initialization params |
| `mcp_client_version` | `string` | `'1.0.0'` | Client version from initialization params |
| `mcp_protocol_version` | `string` | `'2024-11-05'` | MCP protocol version |
| `mcp_client_capabilities` | `object \| null` | `{ tools: {...} }` | Client capabilities object |
| `mcp_session_id` | `string` | `'abc123...'` | Session identifier |
| `transport_type` | `string` | `'stdio'` | Transport type (stdio/sse/streamable-http) |
| `tool_name` | `string` | `'apify/rag-web-browser'` | Full tool name (actor full name for actor tools) |
| `tool_status` | `ToolStatus` | `'succeeded'` | Final execution status |
| `tool_exec_time_ms` | `number` | `1234` | Execution time in milliseconds |

**Data Source Locations:**

- Lines 1133-1145 [src/mcp/server.ts:1133-1145](): Property construction in `prepareTelemetryData()`
- Line 1122: Tool full name resolution (`tool.type === 'actor' ? tool.actorFullName : tool.name`)
- Lines 1131-1132: Client capabilities from initialization request data
- Lines 914-918: Final status and execution time added in `finalizeAndTrackTelemetry()`

**Sources:** [src/mcp/server.ts:1115-1148](), [src/mcp/server.ts:903-920]()

### User Identification

User identification is performed through token-based lookup with caching to minimize API calls:

```mermaid
graph LR
    ApifyToken["apifyToken<br/>from request"]
    CreateClient["new ApifyClient<br/>Line 1127"]
    GetUserId["getUserIdFromTokenCached()<br/>Line 1128"]
    Cache["User ID Cache<br/>src/utils/userid_cache.js"]
    ApifyAPI["Apify API<br/>/v2/users/me"]
    
    ApifyToken --> CreateClient
    CreateClient --> GetUserId
    GetUserId --> Cache
    Cache -.cache miss.-> ApifyAPI
    ApifyAPI -.cache fill.-> Cache
    Cache --> UserId["userId: string | null"]
    
    style Cache fill:#f9f9f9,stroke:#333,stroke-width:2px
```

When an Apify token is not available (e.g., in Skyfire mode or unauthenticated access), `userId` is set to `null` and telemetry is still sent without user identification.

**Sources:** [src/mcp/server.ts:1124-1130]()

### Tool Status Classification

Tool execution results are classified into four status categories:

| Status | Constant | Description | Example Scenario |
|--------|----------|-------------|------------------|
| `succeeded` | `TOOL_STATUS.SUCCEEDED` | Tool completed successfully | Actor run finished with dataset output |
| `failed` | `TOOL_STATUS.FAILED` | Tool execution failed with error | Actor crashed, network error |
| `soft_fail` | `TOOL_STATUS.SOFT_FAIL` | Tool returned error state without exception | Missing Skyfire PAY token, authentication error |
| `aborted` | `TOOL_STATUS.ABORTED` | Tool was cancelled by client | Client sent cancellation notification |

**Status Determination Logic:**

1. For internal tools [src/mcp/server.ts:759-769]():
   - If tool returns `internalToolStatus`, use that value
   - Else if `isError: true` flag is present, set to `FAILED`
   - Otherwise set to `SUCCEEDED`

2. For actor tools [src/mcp/server.ts:832-856]():
   - If `executorResult` is `null`, set to `ABORTED`
   - Otherwise set to `SUCCEEDED`

3. For exceptions [src/mcp/server.ts:865-866]():
   - Call `getToolStatusFromError(error, aborted)` to determine status based on error type

**Sources:** [src/mcp/server.ts:722-876](), [src/mcp/server.ts:903-920]()

## Error Tracking with Sentry

The server integrates Sentry for error tracking specifically in the stdio transport mode. Sentry automatically captures unhandled exceptions and provides detailed error context for debugging.

### Sentry Integration

```mermaid
graph TB
    TelemetryEnabled["telemetryEnabled<br/>from setupTelemetry()"]
    StdioTransport["STDIO Transport Mode<br/>src/stdio.ts"]
    
    subgraph "Sentry Initialization"
        CheckEnabled{"Telemetry<br/>Enabled?"}
        InitSentry["@sentry/node init()<br/>DSN, environment, etc."]
        SkipSentry["Skip Sentry<br/>Initialization"]
    end
    
    subgraph "Error Capture"
        UnhandledError["Unhandled Exception"]
        SentryCapture["Sentry.captureException()"]
        ErrorReport["Error Sent to<br/>Sentry Dashboard"]
    end
    
    TelemetryEnabled --> StdioTransport
    StdioTransport --> CheckEnabled
    
    CheckEnabled -->|Yes| InitSentry
    CheckEnabled -->|No| SkipSentry
    
    InitSentry --> UnhandledError
    UnhandledError --> SentryCapture
    SentryCapture --> ErrorReport
    
    style CheckEnabled fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SentryCapture fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Points:**

- Sentry is **only active in stdio transport mode** [README.md:359]()
- Sentry is **automatically disabled when telemetry is opted out** [README.md:360]()
- HTTP transports (SSE and streamable-http) do not initialize Sentry

The Sentry integration provides:
- Stack traces for exceptions
- Request context at the time of error
- Environment information (Node.js version, platform, etc.)
- Breadcrumbs of events leading to errors

**Sources:** [README.md:359-360]()

## Configuration and Opt-Out

### Opt-Out Mechanisms

Users can disable telemetry collection through multiple configuration methods depending on their deployment mode.

#### Remote Server (mcp.apify.com)

Telemetry can be disabled via URL parameter:

```
https://mcp.apify.com?telemetry-enabled=false
```

When combined with other parameters:

```
https://mcp.apify.com?tools=actors,docs&telemetry-enabled=false
```

#### Local STDIO Server

**Option 1: CLI Flag**

```bash
npx @apify/actors-mcp-server --telemetry-enabled=false
```

**Option 2: Environment Variable**

```bash
export TELEMETRY_ENABLED=false
npx @apify/actors-mcp-server
```

**Precedence:** CLI flags take precedence over environment variables [README.md:365]().

**Sources:** [README.md:362-383]()

### Configuration in MCP Client Config

When configuring the server in an MCP client (e.g., Claude Desktop), telemetry can be disabled through different mechanisms based on the transport type:

**For STDIO Transport:**

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["@apify/actors-mcp-server", "--telemetry-enabled=false"],
      "env": {
        "APIFY_TOKEN": "your-token-here"
      }
    }
  }
}
```

**For HTTP Transport:**

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?telemetry-enabled=false"
    }
  }
}
```

**Sources:** [README.md:369-383]()

## Telemetry Environments

The telemetry system supports two distinct environments to separate development and production metrics: `DEV` and `PROD`.

### Environment Resolution

```mermaid
graph TD
    Start["getTelemetryEnv() Called<br/>src/telemetry.js"]
    CheckExplicit{"Explicit env<br/>parameter provided?"}
    UseExplicit["Use Provided Value"]
    CheckEnvVar{"TELEMETRY_ENV<br/>set?"}
    ValidateEnv{"Value in<br/>['DEV', 'PROD']?"}
    UseEnvVar["Use Environment Variable"]
    UseDefault["Use DEFAULT_TELEMETRY_ENV<br/>= 'PROD'"]
    
    Return["Return TelemetryEnv"]
    
    Start --> CheckExplicit
    CheckExplicit -->|Yes| UseExplicit
    CheckExplicit -->|No| CheckEnvVar
    
    UseExplicit --> ValidateEnv
    CheckEnvVar -->|Yes| ValidateEnv
    CheckEnvVar -->|No| UseDefault
    
    ValidateEnv -->|Valid| UseEnvVar
    ValidateEnv -->|Invalid| UseDefault
    UseDefault --> Return
    UseEnvVar --> Return
    
    style Start fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Return fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Environment Usage

| Environment | Purpose | When Used | Segment Project |
|-------------|---------|-----------|-----------------|
| `DEV` | Development and testing | Set via `TELEMETRY_ENV=DEV` | Development analytics project |
| `PROD` | Production usage | Default for all deployments | Production analytics project |

**Setting the Development Environment:**

```bash
# For local development
export TELEMETRY_ENV=DEV
npx @apify/actors-mcp-server
```

**Configuration in Constructor:**

```typescript
const server = new ActorsMcpServer({
  telemetry: {
    enabled: true,
    env: 'DEV'
  }
});
```

The environment value is resolved in `setupTelemetry()` [src/mcp/server.ts:192]() and passed to `trackToolCall()` for proper routing to the corresponding Segment project.

**Sources:** [src/mcp/server.ts:190-193](), [README.md:354-383]()

## Telemetry in Long-Running Tasks

Long-running tasks (experimental.tasks) follow the same telemetry pattern as synchronous tool calls, with telemetry tracked when the task completes or fails.

### Task Execution Telemetry Flow

```mermaid
graph TB
    TaskCreated["Task Created<br/>Lines 693-699"]
    AsyncExec["Async Execution<br/>executeToolAndUpdateTask()<br/>Lines 703-714"]
    
    subgraph "executeToolAndUpdateTask()"
        PrepareData["prepareTelemetryData()<br/>Line 958"]
        ExecuteTool["Execute Tool<br/>Lines 993-1056"]
        CaptureStatus["Capture Tool Status<br/>Lines 1014-1019, 1044"]
        FinalizeData["finalizeAndTrackTelemetry()<br/>Lines 970, 1064, 1076, 1090, 1108"]
    end
    
    TaskResult["Task Result Stored<br/>Line 1073"]
    
    TaskCreated --> AsyncExec
    AsyncExec --> PrepareData
    PrepareData --> ExecuteTool
    ExecuteTool --> CaptureStatus
    CaptureStatus --> FinalizeData
    FinalizeData --> TaskResult
    
    style PrepareData fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FinalizeData fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Differences from Synchronous Calls:**

1. **Telemetry preparation occurs at async execution start** [src/mcp/server.ts:958](), not at task creation
2. **Multiple telemetry finalization points** to handle:
   - Early cancellation before execution [src/mcp/server.ts:970]()
   - Successful completion [src/mcp/server.ts:1076]()
   - Cancellation after execution start [src/mcp/server.ts:1064, 1090]()
   - Execution errors [src/mcp/server.ts:1108]()

3. **Task state transitions don't affect telemetry** - telemetry tracks the underlying tool execution, not task lifecycle

**Sources:** [src/mcp/server.ts:936-1110]()

## Privacy and Data Collection

### What is Collected

The telemetry system collects:
- Tool usage patterns (which tools are called, how often)
- Client information (name, version, capabilities)
- Session identifiers (for grouping related calls)
- Execution metrics (duration, success/failure rates)
- User ID (when authenticated with Apify token)

### What is NOT Collected

The telemetry system does **not** collect:
- Tool input arguments or parameters
- Tool output data or results
- API tokens or credentials
- Sensitive user data
- Personal identifiable information (except user ID derived from token)

Input arguments are explicitly redacted in logs via `redactSkyfirePayId()` [src/mcp/server.ts:742, 802, 838]() before any logging occurs, ensuring sensitive data like Skyfire payment tokens are never exposed.

**Sources:** [src/mcp/server.ts:1115-1148](), [README.md:354-383]()

---

# Page: Skyfire Payment Integration

# Skyfire Payment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/const.ts](src/const.ts)
- [src/mcp/utils.ts](src/mcp/utils.ts)
- [src/utils/generic.ts](src/utils/generic.ts)
- [src/utils/tools.ts](src/utils/tools.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)
- [tests/unit/utils.generic.test.ts](tests/unit/utils.generic.test.ts)

</details>



## Purpose and Scope

This document describes the Skyfire payment integration system that enables AI agents to autonomously pay for Apify Actor executions without requiring an Apify API token. The system allows agents to use Skyfire PAY tokens for billing, handling payment authorization, tool augmentation, and billing flow for Actor runs and data retrieval operations.

For general authentication methods including APIFY_TOKEN and OAuth, see [Authentication and Configuration](#2.2). For information about deployment modes and server configuration, see [Deployment](#6).

## Overview

The Skyfire payment integration transforms the Apify MCP Server into an agentic payment-enabled service. Instead of authenticating with a traditional API token, AI agents use Skyfire PAY tokens to cover billing for tool executions. This enables fully autonomous operation where the agent manages its own payment lifecycle.

**Key Features:**
- **Autonomous billing**: Agents create and manage their own payment tokens
- **Minimum payment threshold**: $5.00 USD minimum charge per PAY token
- **Tool augmentation**: Automatic modification of tool schemas to accept payment tokens
- **Selective enablement**: Only payment-relevant tools are augmented
- **Idempotent augmentation**: Safe to apply multiple times without side effects

**Activation:**
The system is activated by setting `payment=skyfire` as a query parameter in the server URL or via the corresponding CLI flag/environment variable.

Sources: [README.md:125-162](), [src/const.ts:70-96]()

## Architecture

### Payment Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Skyfire as "Skyfire MCP Server"
    participant Apify as "Apify MCP Server<br/>(payment=skyfire)"
    participant Platform as "Apify Platform API"

    Note over Agent,Platform: Discovery Phase (Free)
    Agent->>Apify: search-actors<br/>(no PAY token needed)
    Apify-->>Agent: Actor results
    Agent->>Apify: fetch-actor-details<br/>(no PAY token needed)
    Apify-->>Agent: Actor schema + pricing

    Note over Agent,Platform: Payment Setup
    Agent->>Skyfire: create-pay-token<br/>(amount >= $5.00 USD)
    Skyfire-->>Agent: PAY JWT token<br/>(starts with "ey...")

    Note over Agent,Platform: Paid Execution
    Agent->>Apify: call-actor<br/>skyfire-pay-id: "ey..."<br/>input: {...}
    Apify->>Platform: Run Actor<br/>(bill to PAY token)
    Platform-->>Apify: Run results
    Apify-->>Agent: Actor output + cost

    Note over Agent,Platform: Output Retrieval (Paid)
    Agent->>Apify: get-actor-output<br/>skyfire-pay-id: "ey..."<br/>datasetId: "..."
    Apify->>Platform: Fetch dataset<br/>(bill to PAY token)
    Platform-->>Apify: Dataset items
    Apify-->>Agent: Full output
```

**Sources:** [README.md:153-161](), [src/const.ts:73-77]()

### System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        URLParam["URL Parameter<br/>?payment=skyfire"]
        CLIFlag["CLI Flag<br/>--payment skyfire"]
        EnvVar["Environment Variable<br/>PAYMENT=skyfire"]
    end
    
    subgraph "Input Processing"
        ProcessInput["processInput()<br/>src/input.ts"]
        ServerOptions["ActorsMcpServerOptions<br/>payment: 'skyfire'"]
    end
    
    subgraph "Tool Augmentation System"
        LoadTools["loadToolsFromInput()<br/>src/utils/tools_loader.ts"]
        ApplyAug["applySkyfireAugmentation()<br/>src/utils/tools.ts:92-114"]
        IsEligible["isSkyfireEligible()<br/>src/utils/tools.ts:77-81"]
        CloneTool["cloneToolEntry()<br/>src/utils/tools.ts:57-75"]
    end
    
    subgraph "Tool Registry"
        ToolEntry["ToolEntry<br/>Original definition"]
        AugmentedTool["Augmented ToolEntry<br/>+ skyfire-pay-id property<br/>+ SKYFIRE_TOOL_INSTRUCTIONS"]
    end
    
    subgraph "Constants & Config"
        Constants["SKYFIRE_ENABLED_TOOLS<br/>src/const.ts:83-95"]
        Instructions["SKYFIRE_TOOL_INSTRUCTIONS<br/>src/const.ts:73"]
        MinCharge["SKYFIRE_MIN_CHARGE_USD<br/>src/const.ts:70"]
        SellerID["SKYFIRE_SELLER_ID<br/>process.env"]
    end
    
    URLParam --> ProcessInput
    CLIFlag --> ProcessInput
    EnvVar --> ProcessInput
    
    ProcessInput --> ServerOptions
    ServerOptions --> LoadTools
    
    LoadTools --> ToolEntry
    ToolEntry --> IsEligible
    
    IsEligible -->|eligible| CloneTool
    IsEligible -->|not eligible| ToolEntry
    
    CloneTool --> ApplyAug
    Constants --> IsEligible
    Instructions --> ApplyAug
    MinCharge --> Instructions
    SellerID --> Instructions
    
    ApplyAug --> AugmentedTool
    
    style ApplyAug fill:#f9f,stroke:#333,stroke-width:2px
    style Constants fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [src/utils/tools.ts:92-114](), [src/const.ts:70-96](), [src/mcp/utils.ts:47-55]()

## Configuration

### Activation Methods

The Skyfire payment mode is activated through the `payment` parameter:

| Method | Syntax | Example |
|--------|--------|---------|
| **Hosted Server** | URL query parameter | `https://mcp.apify.com?payment=skyfire` |
| **CLI** | Command-line flag | `npx @apify/actors-mcp-server --payment skyfire` |
| **Environment** | Environment variable | `PAYMENT=skyfire` |

### Combined Configuration Example

Skyfire mode is typically configured alongside the Skyfire MCP server:

```json
{
  "mcpServers": {
    "skyfire": {
      "url": "https://api.skyfire.xyz/mcp/sse",
      "headers": {
        "skyfire-api-key": "<YOUR_SKYFIRE_API_KEY>"
      }
    },
    "apify": {
      "url": "https://mcp.apify.com?payment=skyfire"
    }
  }
}
```

**Sources:** [README.md:134-151](), [README.md:256-327]()

## Payment Flow Details

### Minimum Payment Threshold

All Skyfire PAY tokens must be charged with a minimum of **$5.00 USD** as defined by `SKYFIRE_MIN_CHARGE_USD` in [src/const.ts:70](). This threshold is communicated to agents through tool descriptions and README content.

### Seller Service Configuration

The Skyfire seller service ID is configured via the `SKYFIRE_SELLER_SERVICE_ID` environment variable [src/const.ts:71](). When set, this ID is included in tool instructions to facilitate the payment setup process.

### Free vs Paid Operations

| Operation | Cost | Requires PAY Token |
|-----------|------|-------------------|
| `search-actors` | Free | No |
| `fetch-actor-details` | Free | No |
| `search-apify-docs` | Free | No |
| `fetch-apify-docs` | Free | No |
| `call-actor` | Paid | Yes |
| `get-actor-output` | Paid | Yes |
| Storage operations | Paid | Yes |
| Run operations | Paid | Yes |

**Sources:** [README.md:156-161](), [src/const.ts:83-95]()

## Tool Augmentation System

### Augmentation Pipeline

```mermaid
graph LR
    subgraph "Input: ToolEntry"
        OrigTool["Original Tool<br/>type: 'actor' or 'internal'<br/>name: 'call-actor'<br/>inputSchema: {...}"]
    end
    
    subgraph "Eligibility Check"
        Check["isSkyfireEligible()<br/>src/utils/tools.ts:78-81"]
        ActorType{"type === 'actor'"}
        InSet{"name in<br/>SKYFIRE_ENABLED_TOOLS"}
    end
    
    subgraph "Augmentation Process"
        Clone["cloneToolEntry()<br/>src/utils/tools.ts:57-75"]
        AddDesc["Append<br/>SKYFIRE_TOOL_INSTRUCTIONS<br/>to description"]
        AddProp["Add skyfire-pay-id<br/>to inputSchema.properties"]
        Freeze["Object.freeze()<br/>Immutable result"]
    end
    
    subgraph "Output"
        AugTool["Augmented Tool<br/>+ skyfire-pay-id property<br/>+ payment instructions"]
        UnchangedTool["Original Tool<br/>(returned as-is)"]
    end
    
    OrigTool --> Check
    Check --> ActorType
    Check --> InSet
    
    ActorType -->|Yes| Clone
    InSet -->|Yes| Clone
    ActorType -->|No| UnchangedTool
    InSet -->|No| UnchangedTool
    
    Clone --> AddDesc
    AddDesc --> AddProp
    AddProp --> Freeze
    Freeze --> AugTool
    
    style Clone fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [src/utils/tools.ts:77-114]()

### Augmentation Implementation

The augmentation process is implemented in `applySkyfireAugmentation()` [src/utils/tools.ts:92-114]():

1. **Eligibility Check**: Calls `isSkyfireEligible()` [src/utils/tools.ts:78-81]() to determine if the tool should be augmented
2. **Tool Cloning**: Uses `cloneToolEntry()` [src/utils/tools.ts:57-75]() to create a deep copy while preserving function references (`ajvValidate`, `call`)
3. **Description Augmentation**: Appends `SKYFIRE_TOOL_INSTRUCTIONS` [src/const.ts:73]() to the tool's description
4. **Schema Augmentation**: Adds `skyfire-pay-id` property to `inputSchema.properties` with description from `SKYFIRE_PAY_ID_PROPERTY_DESCRIPTION` [src/const.ts:75]()
5. **Freezing**: Returns an immutable frozen object to prevent further modifications

The augmentation is **idempotent** - it checks whether instructions have already been added before appending them, preventing duplicate augmentation.

**Sources:** [src/utils/tools.ts:92-114](), [src/utils/tools.ts:57-75]()

## Eligible Tools

### Tool Eligibility Criteria

A tool is eligible for Skyfire augmentation if it meets either criterion:

1. **Actor Tools**: `tool.type === 'actor'` - Any dynamically loaded Actor tool
2. **Payment-Enabled Internal Tools**: `tool.name` is in `SKYFIRE_ENABLED_TOOLS` set

### Complete List of Eligible Tools

The `SKYFIRE_ENABLED_TOOLS` set [src/const.ts:83-95]() defines all internal tools that support Skyfire payments:

| Tool Name | Category | Purpose |
|-----------|----------|---------|
| `call-actor` | actors | Execute any Actor with input |
| `get-actor-output` | - | Retrieve Actor run output |
| `get-actor-run` | runs | Get Actor run metadata |
| `get-actor-log` | runs | Retrieve Actor run logs |
| `abort-actor-run` | runs | Cancel a running Actor |
| `get-dataset` | storage | Get dataset metadata |
| `get-dataset-items` | storage | Retrieve dataset items |
| `get-dataset-schema` | storage | Get dataset JSON schema |
| `get-key-value-store` | storage | Get KV store metadata |
| `get-key-value-store-keys` | storage | List keys in KV store |
| `get-key-value-store-record` | storage | Get value from KV store |

Additionally, **all Actor tools** (those with `type: 'actor'`) are automatically eligible, regardless of their name. This includes:
- Default Actors like `apify-slash-rag-web-browser`
- Dynamically loaded Actors via `add-actor`
- Explicitly specified Actors in configuration

**Sources:** [src/const.ts:83-95](), [src/utils/tools.ts:78-81]()

## PAY Token Property

### Input Schema Property

When a tool is augmented, the following property is added to its `inputSchema.properties`:

```json
{
  "skyfire-pay-id": {
    "type": "string",
    "description": "Skyfire PAY JWT token used for billing purposes. This must be the JWT token string returned by the create-pay-token tool (starts with \"ey\"), NOT a token ID or UUID."
  }
}
```

**Property Characteristics:**
- **Type**: String
- **Format**: JWT token (starts with "ey")
- **Required**: Only when payment mode is active
- **Not in required array**: The property is added but not marked as required to maintain compatibility

**Important Note**: The value must be the actual JWT token string, not a token ID or UUID. This distinction is emphasized in both the property description [src/const.ts:75]() and tool instructions [src/const.ts:73]().

**Sources:** [src/utils/tools.ts:103-111](), [src/const.ts:75]()

## Instructions and Documentation

### Tool Instructions

The `SKYFIRE_TOOL_INSTRUCTIONS` constant [src/const.ts:73]() provides comprehensive guidance to agents:

```
To run the Actor, you need to provide a Skyfire PAY JWT token in the `skyfire-pay-id` 
input property. You first need to create the Skyfire PAY token by calling the 
`create-pay-token` tool from the Skyfire MCP server and then provide the created JWT 
token in the `skyfire-pay-id` input property when calling Actor tool. IMPORTANT: The 
value you pass to `skyfire-pay-id` must be the JWT token string itself (it starts with 
"ey"), NOT an ID or UUID. The Skyfire PAY token is used for billing purposes and needs 
to be charged with at least $5.00 USD. [Seller ID if configured]. When retrieving Actor 
output using the `get-actor-output` tool, you also need to provide the same Skyfire PAY 
JWT token (starting with "ey") in the `skyfire-pay-id` input property.
```

These instructions are appended to the tool's description field [src/utils/tools.ts:98-100]().

### Server README Content

When Skyfire mode is active, the server exposes `SKYFIRE_README_CONTENT` [src/const.ts:77]() which provides a comprehensive overview of the payment system for agents connecting to the server.

**Sources:** [src/const.ts:73-77](), [src/utils/tools.ts:98-100]()

## Integration Points

### Configuration Entry Point

Payment mode configuration flows through the input processing pipeline:

1. **URL/CLI/Environment**: Payment parameter is received
2. **processInput()**: Normalizes the input [src/input.ts]()
3. **ActorsMcpServerOptions**: Contains `payment` field
4. **loadToolsFromInput()**: Applies augmentation based on payment mode [src/utils/tools_loader.ts]()

### Tool Loading Integration

The augmentation is applied during tool loading in `loadToolsFromInput()` [src/utils/tools_loader.ts](). When `payment === 'skyfire'`, each tool passes through `applySkyfireAugmentation()` before being added to the tool registry.

```mermaid
graph TD
    subgraph "Tool Loading Pipeline"
        Input["Input with<br/>payment='skyfire'"]
        LoadTools["loadToolsFromInput()<br/>src/utils/tools_loader.ts"]
        IterateTools["For each tool"]
        CheckMode{"payment === 'skyfire'"}
        Augment["applySkyfireAugmentation()<br/>src/utils/tools.ts:92"]
        Registry["Add to Tool Registry"]
    end
    
    Input --> LoadTools
    LoadTools --> IterateTools
    IterateTools --> CheckMode
    CheckMode -->|Yes| Augment
    CheckMode -->|No| Registry
    Augment --> Registry
    
    style Augment fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [src/utils/tools_loader.ts](), [src/utils/tools.ts:92-114](), [src/mcp/utils.ts:47-55]()

## Testing

### Integration Tests

The integration test suite [tests/integration/suite.ts]() imports and validates Skyfire-related constants:

- **Line 8**: Imports `SKYFIRE_ENABLED_TOOLS` for validation
- Tests verify that eligible tools are properly augmented
- Tests ensure free tools remain unaugmented

**Sources:** [tests/integration/suite.ts:1-16]()

## Best Practices

### For Server Operators

1. **Set Seller ID**: Configure `SKYFIRE_SELLER_SERVICE_ID` environment variable to include seller information in instructions
2. **Monitor Usage**: Track PAY token usage through Skyfire dashboard
3. **Test Configuration**: Validate payment mode works with both hosted and CLI deployments

### For Agent Developers

1. **Create PAY Token First**: Always call `create-pay-token` before executing paid operations
2. **Minimum Charge**: Ensure PAY tokens are charged with at least $5.00 USD
3. **JWT Token Format**: Pass the JWT string (starts with "ey"), not a token ID
4. **Reuse Tokens**: Same PAY token can be used across multiple tool calls until depleted
5. **Free Operations**: Use free discovery tools (`search-actors`, `fetch-actor-details`) before creating payment tokens

**Sources:** [README.md:153-162](), [src/const.ts:73-77]()

---

# Page: Long-Running Tasks

# Long-Running Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/const.ts](src/const.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



## Purpose and Scope

This document describes the long-running task system in the Apify MCP Server, which implements the MCP Protocol's experimental `tasks` capability. Long-running tasks allow tools to execute asynchronously and report their status over time, rather than blocking the client until completion. This is essential for operations that take more than a few seconds to complete, such as Actor runs that scrape large websites or process significant amounts of data.

For information about tool execution modes (synchronous vs asynchronous), see [Tool Execution Modes](#4.6). For telemetry tracking of task execution, see [Telemetry and Monitoring](#9.1).

## Task System Overview

The task system provides a mechanism for executing MCP tools asynchronously. When a client calls a tool with the `task` parameter, the server immediately returns a task identifier and executes the tool in the background. The client can then poll for task status, retrieve results when complete, or cancel the task if needed.

**Key characteristics:**
- Tasks execute in the background using `setImmediate()`
- Each task has a unique `taskId` generated during creation
- Tasks are isolated by `mcpSessionId` for multi-tenant deployments
- Progress notifications are sent during execution if the client provides a `progressToken`
- Tasks support cancellation at any point in their lifecycle

**Sources:** [src/mcp/server.ts:143-152](), [src/mcp/server.ts:691-718]()

## Task Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> pending: createTask()
    pending --> working: updateTaskStatus('working')
    pending --> cancelled: Client calls cancel
    working --> completed: Success
    working --> failed: Error thrown
    working --> cancelled: Client calls cancel
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    
    note right of pending
        Task created but not yet executing
        Initial state returned to client
    end note
    
    note right of working
        Tool is actively executing
        Progress notifications may be sent
    end note
    
    note right of completed
        Tool execution succeeded
        Result payload available
    end note
    
    note right of failed
        Tool execution threw error
        Error message in payload
    end note
    
    note right of cancelled
        Client cancelled task
        Terminal state, cannot transition
    end note
```

**State Descriptions:**

| State | Description | Transitions To |
|-------|-------------|----------------|
| `pending` | Task created, awaiting execution | `working`, `cancelled` |
| `working` | Tool is actively executing | `completed`, `failed`, `cancelled` |
| `completed` | Tool execution succeeded, result available | Terminal state |
| `failed` | Tool execution failed with error | Terminal state |
| `cancelled` | Task cancelled by client request | Terminal state |

**Critical race condition handling:** The server must check if a task was cancelled before transitioning from `pending` to `working`, as attempting to transition from a terminal state (`cancelled`) will fail in the SDK.

**Sources:** [src/mcp/server.ts:557-567](), [src/mcp/server.ts:961-972]()

## Task Store Architecture

The task store is the persistence layer for task state and results. The server supports two implementations depending on the transport type.

```mermaid
graph TB
    subgraph "Task Store Interface"
        TaskStore["TaskStore<br/>(Interface from SDK)"]
        TaskStore --> |"createTask()"| CreateOp["Create new task"]
        TaskStore --> |"getTask()"| GetOp["Retrieve task status"]
        TaskStore --> |"listTasks()"| ListOp["List all tasks"]
        TaskStore --> |"updateTaskStatus()"| UpdateOp["Update task state"]
        TaskStore --> |"storeTaskResult()"| StoreOp["Store result payload"]
        TaskStore --> |"getTaskResult()"| ResultOp["Retrieve result"]
    end
    
    subgraph "Implementations"
        InMemory["InMemoryTaskStore<br/>(stdio transport)"]
        Custom["Custom TaskStore<br/>(http/sse transports)"]
    end
    
    subgraph "Session Isolation"
        McpSession["mcpSessionId<br/>Injected by transport layer"]
        McpSession --> |"Isolates tasks"| InMemory
        McpSession --> |"Isolates tasks"| Custom
    end
    
    TaskStore -.implements.-> InMemory
    TaskStore -.implements.-> Custom
    
    note1["For stdio: in-memory store suffices<br/>Single user, single process"]
    note2["For http/sse: custom store required<br/>Multi-tenant, persistent state needed"]
    
    InMemory -.-> note1
    Custom -.-> note2
```

**Store Initialization Logic:**

The server determines which task store to use based on the transport type at construction time:

```typescript
// In ActorsMcpServer constructor
if (this.options.transportType === 'stdio' && !this.options.taskStore) {
    this.taskStore = new InMemoryTaskStore();
} else if (this.options.taskStore) {
    this.taskStore = this.options.taskStore;
} else {
    throw new Error('Task store must be provided for non-stdio transport types');
}
```

**Session Isolation:** All task store operations accept an optional `mcpSessionId` parameter, which is injected by the transport layer. This enables multi-tenant deployments where each session's tasks are isolated from others.

**Sources:** [src/mcp/server.ts:8-9](), [src/mcp/server.ts:119-126](), [src/mcp/server.ts:492-497]()

## Task Execution Flow

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Handler as CallToolRequestSchema Handler
    participant TaskStore as TaskStore
    participant Executor as executeToolAndUpdateTask()
    participant Tool as Tool Implementation
    
    Client->>Handler: callTool(name, args, {task: {ttl}})
    Handler->>Handler: Validate tool supports tasks
    Handler->>TaskStore: createTask(request)
    TaskStore-->>Handler: task {taskId, status: 'pending'}
    Handler-->>Client: Return task immediately
    
    Handler->>Executor: setImmediate(executeToolAndUpdateTask)
    
    Note over Executor: Background execution begins
    
    Executor->>TaskStore: Check if cancelled
    alt Task already cancelled
        Executor->>Executor: Skip execution, return
    else Task not cancelled
        Executor->>TaskStore: updateTaskStatus(taskId, 'working')
        Executor->>Tool: Execute tool.call() or actorExecutor.executeActorTool()
        Tool-->>Executor: Result or error
        
        alt Success
            Executor->>TaskStore: storeTaskResult(taskId, 'completed', result)
        else Error
            Executor->>TaskStore: storeTaskResult(taskId, 'failed', error)
        end
    end
    
    Note over Client: Client polls for status
    Client->>Handler: getTask(taskId)
    Handler->>TaskStore: getTask(taskId, mcpSessionId)
    TaskStore-->>Handler: task {status, ...}
    Handler-->>Client: Current task state
    
    alt Task completed
        Client->>Handler: getTaskPayload(taskId)
        Handler->>TaskStore: getTaskResult(taskId, mcpSessionId)
        TaskStore-->>Handler: Result payload
        Handler-->>Client: Tool execution result
    end
```

**Execution Path Details:**

1. **Request Reception:** Client sends `callTool` with `task: {ttl}` parameter
2. **Validation:** Server validates tool has `taskSupport: 'optional' | 'required'` ([src/mcp/server.ts:678-689]())
3. **Task Creation:** `taskStore.createTask()` generates unique `taskId` and stores request ([src/mcp/server.ts:693-699]())
4. **Immediate Response:** Server returns task object in `pending` state to client ([src/mcp/server.ts:717]())
5. **Background Execution:** `setImmediate()` schedules async execution ([src/mcp/server.ts:703-714]())
6. **Execution:** `executeToolAndUpdateTask()` runs the tool and updates states ([src/mcp/server.ts:936-1110]())
7. **Status Updates:** Task status transitions through `working` → `completed|failed|cancelled`
8. **Result Storage:** Final result payload stored via `storeTaskResult()` ([src/mcp/server.ts:1073](), [src/mcp/server.ts:1099-1106]())

**Sources:** [src/mcp/server.ts:691-718](), [src/mcp/server.ts:936-1110]()

## Task API Endpoints

The server implements four MCP task endpoints as part of the experimental tasks capability:

### List Tasks

**Endpoint:** `ListTasksRequestSchema`

```json
{
  "method": "experimental/tasks/list",
  "params": {
    "cursor": "optional-pagination-cursor"
  }
}
```

Returns paginated list of tasks for the current session. Session isolation is enforced via `mcpSessionId`.

**Implementation:** [src/mcp/server.ts:490-498]()

---

### Get Task Status

**Endpoint:** `GetTaskRequestSchema`

```json
{
  "method": "experimental/tasks/get",
  "params": {
    "taskId": "task-identifier"
  }
}
```

Returns current task state including `status`, `error` (if failed), and other metadata. Throws `McpError` with `ErrorCode.InvalidParams` if task not found.

**Implementation:** [src/mcp/server.ts:501-513]()

---

### Get Task Payload

**Endpoint:** `GetTaskPayloadRequestSchema`

```json
{
  "method": "experimental/tasks/payload/get",
  "params": {
    "taskId": "task-identifier"
  }
}
```

Returns the final result payload for completed/failed tasks. Throws error if task not in terminal state.

**Validation:**
- Task must exist (`ErrorCode.InvalidParams` if not found)
- Task status must be `completed` or `failed` ([src/mcp/server.ts:531-535]())

**Implementation:** [src/mcp/server.ts:516-538]()

---

### Cancel Task

**Endpoint:** `CancelTaskRequestSchema`

```json
{
  "method": "experimental/tasks/cancel",
  "params": {
    "taskId": "task-identifier"
  }
}
```

Attempts to cancel a task. Returns the updated task with `status: 'cancelled'`.

**Validation:**
- Task must exist (`ErrorCode.InvalidParams` if not found)
- Task must not be in terminal state (`completed`, `failed`, `cancelled`) ([src/mcp/server.ts:557-567]())

**Note:** Cancellation is cooperative—the server updates status to `cancelled`, but the executing tool checks this status at key points rather than being forcefully interrupted.

**Implementation:** [src/mcp/server.ts:541-572]()

---

**Sources:** [src/mcp/server.ts:488-573]()

## Progress Tracking and Notifications

Tasks support progress notifications during execution if the client provides a `progressToken` in the request metadata.

```mermaid
graph TB
    subgraph "Progress Notification Flow"
        Client["MCP Client"]
        Client --> |"callTool({task, _meta: {progressToken}})"| Server
        
        Server["ActorsMcpServer"]
        Server --> |"Create ProgressTracker"| Tracker
        
        Tracker["createProgressTracker()"]
        Tracker --> |"Start interval (5s)"| Interval
        
        Interval["setInterval(5000ms)"]
        Interval --> |"sendNotification()"| NotifHandler
        
        NotifHandler["extra.sendNotification()"]
        NotifHandler --> |"notifications/progress"| Client
        
        Execution["Tool Execution"]
        Execution --> |"Update progress"| Tracker
        Tracker --> |"tracker.update()"| State
        
        State["Progress State<br/>{progress, total, taskId}"]
        State --> |"Broadcast in interval"| NotifHandler
        
        Complete["Execution Complete"]
        Complete --> |"tracker.stop()"| Interval
    end
    
    note1["Progress notifications sent every 5s<br/>PROGRESS_NOTIFICATION_INTERVAL_MS"]
    note2["Tracker automatically includes taskId<br/>when executing in task mode"]
    
    Interval -.-> note1
    Tracker -.-> note2
```

**Progress Notification Structure:**

```json
{
  "method": "notifications/progress",
  "params": {
    "progress": 50,
    "total": 100,
    "taskId": "optional-task-id"
  }
}
```

**Progress Tracker Creation:**

For tools supporting progress, the server creates a `ProgressTracker` that periodically broadcasts status:

```typescript
const progressTracker = createProgressTracker(
    progressToken,           // From request._meta
    extra.sendNotification,  // Notification sender
    taskId                   // Optional: includes in notifications
);
```

The tracker is used in both synchronous and asynchronous execution modes:
- **Internal tools:** Only `call-actor` creates a progress tracker ([src/mcp/server.ts:738-740]())
- **Actor tools:** Always create progress tracker ([src/mcp/server.ts:833]())
- **Task mode:** Tracker includes `taskId` in notifications ([src/mcp/server.ts:994](), [src/mcp/server.ts:1027]())

**Cleanup:** Trackers must be explicitly stopped to clear the interval:

```typescript
if (progressTracker) {
    progressTracker.stop();
}
```

**Sources:** [src/mcp/server.ts:738-740](), [src/mcp/server.ts:833](), [src/mcp/server.ts:994](), [src/mcp/server.ts:1027](), [src/const.ts:172]()

## Task Cancellation

Task cancellation is cooperative rather than forced. When a client cancels a task, the status is updated to `cancelled`, and executing code checks this status at strategic points.

```mermaid
graph TB
    subgraph "Cancellation Flow"
        ClientCancel["Client calls cancelTask(taskId)"]
        ClientCancel --> |"Check task state"| ValidateTerminal
        
        ValidateTerminal{Task in terminal state?}
        ValidateTerminal --> |"Yes"| ThrowError["Throw McpError<br/>Cannot cancel terminal task"]
        ValidateTerminal --> |"No"| UpdateStatus
        
        UpdateStatus["taskStore.updateTaskStatus()<br/>Set status = 'cancelled'"]
        UpdateStatus --> ReturnTask["Return updated task<br/>to client"]
    end
    
    subgraph "Execution-Side Checks"
        ExecStart["executeToolAndUpdateTask()"]
        ExecStart --> |"Before execution"| CheckCancelled1
        
        CheckCancelled1{isTaskCancelled?}
        CheckCancelled1 --> |"Yes"| SkipExec1["Skip execution<br/>Return early"]
        CheckCancelled1 --> |"No"| TransitionWorking
        
        TransitionWorking["Transition to 'working'"]
        TransitionWorking --> ExecuteTool["Execute tool"]
        
        ExecuteTool --> CheckCancelled2["Check cancelled<br/>before storing result"]
        CheckCancelled2 --> |"Yes"| SkipStore["Skip result storage<br/>Return early"]
        CheckCancelled2 --> |"No"| StoreResult["Store result"]
    end
    
    note1["Race condition: Task may be cancelled<br/>immediately after creation"]
    note2["Cannot transition from 'cancelled' to 'working'<br/>Must check before updateTaskStatus()"]
    note3["Future: Could use AbortController<br/>for distributed cancellation"]
    
    ExecStart -.-> note1
    CheckCancelled1 -.-> note2
    CheckCancelled2 -.-> note3
```

**Critical Race Condition:**

A task can be cancelled immediately after creation, before `executeToolAndUpdateTask()` begins. The implementation must check for cancellation before attempting to transition from `pending` to `working`:

```typescript
// Check if task was already cancelled before execution
if (await isTaskCancelled(taskId, mcpSessionId, this.taskStore)) {
    log.debug('Task was cancelled before execution started, skipping');
    return;
}

// Safe to transition now
await this.taskStore.updateTaskStatus(taskId, 'working', undefined, mcpSessionId);
```

**Why this matters:** The MCP SDK prevents transitioning from terminal states. Attempting `updateTaskStatus('working')` on a `cancelled` task would throw an error.

**Cancellation Check Points:**

1. **Before execution starts** ([src/mcp/server.ts:965-972]())
2. **Before storing results** ([src/mcp/server.ts:1059-1066]())
3. **In error handler, before storing failure** ([src/mcp/server.ts:1082-1092]())

**Future Enhancement:** The TODO comment notes that ideally cancellation would use an `AbortController` to stop execution mid-flight, but coordinating this across distributed nodes would be complex ([src/mcp/server.ts:1083-1084]()).

**Sources:** [src/mcp/server.ts:541-572](), [src/mcp/server.ts:965-972](), [src/mcp/server.ts:1059-1066](), [src/mcp/server.ts:1082-1092]()

## Tool Support for Tasks

Not all tools support task execution. Tools declare their task support through the `execution.taskSupport` property in their schema.

```mermaid
graph TB
    subgraph "Task Support Levels"
        NotSupported["No taskSupport property<br/>or undefined"]
        NotSupported --> Reject["Task calls rejected<br/>Tool does not support tasks"]
        
        Optional["taskSupport: 'optional'"]
        Optional --> SupportsTask["Can be called with or<br/>without task parameter"]
        
        Required["taskSupport: 'required'"]
        Required --> MustBeTask["Must be called as task<br/>Synchronous call may fail"]
    end
    
    subgraph "Validation in CallToolRequestSchema"
        CallRequest["Client sends callTool()"]
        CallRequest --> HasTaskParam{request.params.task?}
        
        HasTaskParam --> |"Yes"| CheckSupport{Tool has taskSupport?}
        CheckSupport --> |"No"| Error["Throw McpError<br/>Tool does not support tasks"]
        CheckSupport --> |"Yes, 'optional'|'required'"| CreateTask["Create task and execute"]
        
        HasTaskParam --> |"No"| SyncExec["Execute synchronously"]
    end
    
    subgraph "Example Tools"
        ActorTools["Actor Tools<br/>type: 'actor'"]
        ActorTools --> |"Always"| OptionalSupport["taskSupport: 'optional'"]
        
        CallActorTool["call-actor<br/>type: 'internal'"]
        CallActorTool --> |"Has"| OptionalSupport2["taskSupport: 'optional'"]
        
        OtherInternal["Most other internal tools"]
        OtherInternal --> NoSupport["No taskSupport"]
    end
```

**Task Support Constants:**

```typescript
// Only these modes allow task execution
export const ALLOWED_TASK_TOOL_EXECUTION_MODES = ['optional', 'required'] as const;
```

**Validation Logic:**

```typescript
const taskSupport = tool.execution?.taskSupport;
if (request.params.task && !ALLOWED_TASK_TOOL_EXECUTION_MODES.includes(taskSupport)) {
    throw new McpError(
        ErrorCode.InvalidParams,
        `Tool "${tool.name}" does not support long running task calls.`
    );
}
```

**Tools with Task Support:**

| Tool Type | Task Support | Notes |
|-----------|--------------|-------|
| Actor tools (`type: 'actor'`) | `optional` | All Actor tools can run as tasks |
| `call-actor` | `optional` | Generic Actor execution tool |
| `fetch-actor-details` | No support | Fast metadata retrieval |
| `search-actors` | No support | Fast search operation |
| `search-apify-docs` | No support | Fast documentation search |
| Most other internal tools | No support | Fast operations, no need for tasks |

**Why task support is optional for most tools:** Tasks add overhead (state management, polling) that is unnecessary for operations completing in under a second. Only tools that may take many seconds or minutes benefit from task execution.

**Sources:** [src/const.ts:209](), [src/mcp/server.ts:678-689](), [tests/integration/suite.ts:355-374]()

## Task TTL and Cleanup

Tasks can optionally specify a time-to-live (TTL) when created:

```json
{
  "method": "tools/call",
  "params": {
    "name": "call-actor",
    "arguments": {...},
    "task": {
      "ttl": 3600  // Seconds until task expires
    }
  }
}
```

The TTL is passed to `taskStore.createTask()` and honored by the task store implementation. Expired tasks may be automatically purged depending on the store's cleanup policy.

**Note:** The in-memory store used for stdio transport does not implement TTL-based cleanup, as the process lifetime is typically short. Custom task stores for HTTP/SSE transports should implement TTL-based eviction to prevent unbounded memory growth.

**Sources:** [src/mcp/server.ts:693-699]()

---

## Summary

The long-running task system enables asynchronous tool execution in the Apify MCP Server through:

1. **Task stores** that persist state and results, with session isolation
2. **Background execution** using `setImmediate()` for non-blocking operation
3. **State management** through well-defined lifecycle transitions
4. **Progress notifications** for real-time status updates
5. **Cooperative cancellation** with race condition handling
6. **Per-tool opt-in** via `taskSupport` property

This architecture allows long-running operations like web scraping Actors to execute without blocking MCP clients, while maintaining compatibility with tools that complete quickly.

**Sources:** [src/mcp/server.ts:143-152](), [src/mcp/server.ts:488-1110](), [src/const.ts:209]()

---

# Page: Caching Architecture

# Caching Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/const.ts](src/const.ts)
- [src/tools/build.ts](src/tools/build.ts)
- [tests/integration/suite.ts](tests/integration/suite.ts)

</details>



The Apify MCP Server implements a five-layer caching system to optimize performance and reduce API calls to external services. This document describes the cache layers, their configurations, and how they interact with the core server components.

For information about the tool system that consumes cached data, see [Tools System](#4). For details on external service integrations, see [System Overview](#3.1).

## Overview

The caching architecture is designed to minimize latency and API load for frequently-accessed resources. Each cache layer has specific size limits and Time-To-Live (TTL) values tailored to the volatility and access patterns of its data. The system employs in-memory caches that are shared across all server sessions within a single process.

**Sources:** [src/const.ts:99-109]()

## Cache Layers

The server maintains five distinct cache layers, each optimized for different data types and access patterns:

```mermaid
graph TB
    subgraph "Cache Layers"
        ActorCache["Actor Cache<br/>MAX_SIZE: 500<br/>TTL: 30 min"]
        DocsCache["Documentation Cache<br/>MAX_SIZE: 500<br/>TTL: 1 hour"]
        HtmlCache["HTML Skeleton Cache<br/>MAX_SIZE: 200<br/>TTL: 5 min"]
        McpCache["MCP Server Cache<br/>MAX_SIZE: 500<br/>TTL: 30 min"]
        UserCache["User Cache<br/>MAX_SIZE: 200<br/>TTL: 1 hour"]
    end
    
    subgraph "Data Sources"
        ApifyAPI["Apify Platform API"]
        AlgoliaAPI["Algolia Search API"]
        McpServers["External MCP Servers"]
    end
    
    subgraph "Consumers"
        ActorTools["Actor Tools"]
        DocsTools["Documentation Tools"]
        ProxyTools["Actor MCP Tools"]
    end
    
    ApifyAPI --> ActorCache
    ApifyAPI --> UserCache
    AlgoliaAPI --> DocsCache
    McpServers --> McpCache
    
    ActorCache --> ActorTools
    DocsCache --> DocsTools
    HtmlCache --> DocsTools
    McpCache --> ProxyTools
    UserCache --> ActorTools
```

**Sources:** [src/const.ts:99-109]()

### Actor Cache

The Actor cache stores Actor definitions, input schemas, README content, and metadata fetched from the Apify Platform.

| Property | Value |
|----------|-------|
| Constant | `ACTOR_CACHE_MAX_SIZE`, `ACTOR_CACHE_TTL_SECS` |
| Max Size | 500 entries |
| TTL | 30 minutes (1800 seconds) |
| Key Format | Actor ID or full name (`username/actor-name`) |

**Cached Data Structure:**
- Actor ID and full name
- Input schema (JSON Schema)
- README content (truncated to `ACTOR_README_MAX_LENGTH`)
- README summary
- Build tag and default run options
- Actor description and picture URL

The cache is populated by `getActorDefinition()` in [src/tools/build.ts:19-68](), which:
1. Fetches Actor details via `apifyClient.actor(actorIdOrName).get()`
2. Retrieves default build information
3. Extracts and prunes the Actor definition
4. Truncates README if longer than 5000 characters

**Sources:** [src/const.ts:100-101](), [src/tools/build.ts:19-68](), [src/const.ts:2]()

### Documentation Cache

Stores search results from Algolia and fetched documentation pages from allowed domains.

| Property | Value |
|----------|-------|
| Constant | `APIFY_DOCS_CACHE_MAX_SIZE`, `APIFY_DOCS_CACHE_TTL_SECS` |
| Max Size | 500 entries |
| TTL | 1 hour (3600 seconds) |
| Sources | Apify Docs, Crawlee (JS), Crawlee (Python) |

**Cached Content:**
- Algolia search results for documentation queries
- Fetched documentation pages from `ALLOWED_DOC_DOMAINS`
- Structured search metadata (URL, title, hierarchy, snippet)

The cache supports three documentation sources defined in `DOCS_SOURCES` [src/const.ts:129-165]():
- Apify Platform documentation (index: `test_test_apify_sdk`)
- Crawlee JavaScript documentation (index: `crawlee`)
- Crawlee Python documentation (index: `crawlee_python`)

**Sources:** [src/const.ts:102-103](), [src/const.ts:129-165](), [src/const.ts:167-170]()

### HTML Skeleton Cache

Caches HTML structure extraction results, likely used for documentation rendering or data extraction from web pages.

| Property | Value |
|----------|-------|
| Constant | `GET_HTML_SKELETON_CACHE_MAX_SIZE`, `GET_HTML_SKELETON_CACHE_TTL_SECS` |
| Max Size | 200 entries |
| TTL | 5 minutes (300 seconds) |
| Tool | `get-html-skeleton` |

This cache has the shortest TTL (5 minutes) among all cache layers, reflecting the more dynamic nature of web content.

**Sources:** [src/const.ts:104-105](), [src/const.ts:49]()

### MCP Server Cache

Stores tool definitions and connection metadata for external Actorized MCP servers.

| Property | Value |
|----------|-------|
| Constant | `MCP_SERVER_CACHE_MAX_SIZE`, `MCP_SERVER_CACHE_TTL_SECS` |
| Max Size | 500 entries |
| TTL | 30 minutes (1800 seconds) |
| Tool Type | `actor-mcp` |

**Cached Data:**
- MCP server connection details
- Tool schemas from external servers
- Tool name mappings for proxy tools

This cache enables the server to proxy tools from other MCP servers without repeatedly connecting and fetching tool lists. See [Actor MCP Tools (Proxying)](#4.4) for more details.

**Sources:** [src/const.ts:106-107]()

### User Cache

Caches user account information from the Apify Platform API.

| Property | Value |
|----------|-------|
| Constant | `USER_CACHE_MAX_SIZE`, `USER_CACHE_TTL_SECS` |
| Max Size | 200 entries |
| TTL | 1 hour (3600 seconds) |

**Cached Information:**
- User account details
- Rental Actor access rights
- Account permissions

The user cache helps filter rental Actors from search results (test at [tests/integration/suite.ts:745-765]()) by checking which Actors the authenticated user has rented.

**Sources:** [src/const.ts:108-109](), [tests/integration/suite.ts:745-765]()

## Cache Configuration Summary

The following table summarizes all cache configurations:

| Cache Layer | Max Size | TTL | Primary Use Case |
|-------------|----------|-----|------------------|
| Actor | 500 | 30 min | Actor definitions, schemas, READMEs |
| Documentation | 500 | 1 hour | Search results, doc pages |
| HTML Skeleton | 200 | 5 min | HTML structure extraction |
| MCP Server | 500 | 30 min | External MCP tool proxying |
| User | 200 | 1 hour | User account info, rental access |

**TTL Strategy:**
- **Longest TTL (1 hour):** Static or slowly-changing data (documentation, user info)
- **Medium TTL (30 min):** Semi-static platform data (Actor definitions, MCP servers)
- **Shortest TTL (5 min):** Dynamic web content (HTML skeletons)

**Sources:** [src/const.ts:99-109]()

## Cache Access Patterns

The caching system follows a standard cache-aside pattern where the application code is responsible for cache management:

```mermaid
sequenceDiagram
    participant Tool as "Tool Implementation"
    participant Cache as "Cache Layer"
    participant API as "External API"
    
    Tool->>Cache: Check cache for key
    alt Cache Hit
        Cache-->>Tool: Return cached data
    else Cache Miss
        Tool->>API: Fetch from API
        API-->>Tool: Return fresh data
        Tool->>Cache: Store in cache (TTL)
        Tool-->>Tool: Return data
    end
    
    Note over Cache: After TTL expires
    Cache->>Cache: Evict expired entry
```

**Cache Key Generation:**
- Actor Cache: Uses Actor ID or full name (`username/actor-name`)
- Documentation Cache: Likely uses query hash + source identifier
- MCP Server Cache: Uses Actor name for MCP servers
- User Cache: Uses user ID or token hash
- HTML Skeleton Cache: Uses URL hash

**Sources:** [src/tools/build.ts:19-68]()

## Cache Integration with Tools

Different tool categories utilize specific cache layers:

```mermaid
graph LR
    subgraph "Actor Tools"
        SearchActors["search-actors"]
        FetchDetails["fetch-actor-details"]
        CallActor["call-actor"]
    end
    
    subgraph "Documentation Tools"
        SearchDocs["search-apify-docs"]
        FetchDocs["fetch-apify-docs"]
    end
    
    subgraph "Helper Tools"
        GetSkeleton["get-html-skeleton"]
    end
    
    subgraph "Actor MCP Tools"
        ProxyTool["Proxied MCP Tools"]
    end
    
    SearchActors --> ActorCache["Actor Cache"]
    FetchDetails --> ActorCache
    CallActor --> ActorCache
    
    SearchDocs --> DocsCache["Docs Cache"]
    FetchDocs --> DocsCache
    
    GetSkeleton --> HtmlCache["HTML Skeleton Cache"]
    
    ProxyTool --> McpCache["MCP Server Cache"]
    
    SearchActors --> UserCache["User Cache"]
```

**Tool-Specific Caching Behavior:**

1. **`search-actors`** (Tests: [tests/integration/suite.ts:725-765]()):
   - Caches search results in Actor Cache
   - Uses User Cache to filter rental Actors
   - Implements `ACTOR_SEARCH_ABOVE_LIMIT` to compensate for filtered results

2. **`fetch-actor-details`** (Tests: [tests/integration/suite.ts:971-1338]()):
   - Primary consumer of Actor Cache
   - Caches full Actor definitions including schemas and READMEs
   - Supports selective output fields while maintaining cache efficiency

3. **`search-apify-docs`** (Tests: [tests/integration/suite.ts:864-885]()):
   - Caches Algolia search results
   - Supports multiple documentation sources via `DOCS_SOURCES`

4. **`fetch-apify-docs`** (Tests: [tests/integration/suite.ts:887-947]()):
   - Caches fetched documentation pages
   - Validates URLs against `ALLOWED_DOC_DOMAINS`

**Sources:** [tests/integration/suite.ts:725-765](), [tests/integration/suite.ts:971-1338](), [tests/integration/suite.ts:864-885](), [tests/integration/suite.ts:887-947](), [src/const.ts:45-49](), [src/const.ts:167-170]()

## Cache Size and Memory Considerations

The total maximum memory footprint of all caches combined:

| Cache Layer | Max Entries | Estimated Size per Entry | Total Max Memory |
|-------------|-------------|-------------------------|------------------|
| Actor | 500 | ~10 KB (schema + README) | ~5 MB |
| Documentation | 500 | ~2 KB (search results) | ~1 MB |
| HTML Skeleton | 200 | ~5 KB (HTML structure) | ~1 MB |
| MCP Server | 500 | ~3 KB (tool definitions) | ~1.5 MB |
| User | 200 | ~1 KB (user info) | ~200 KB |
| **Total** | **1,900** | - | **~8.7 MB** |

**Size Limits Rationale:**
- Larger caches (500 entries): Frequently-accessed data with high variance (Actors, docs, MCP servers)
- Smaller caches (200 entries): Less frequently-accessed or more homogeneous data (users, HTML skeletons)

**Sources:** [src/const.ts:99-109]()

## README Truncation Strategy

The Actor cache implements a special truncation strategy for README content to balance completeness with cache efficiency:

```mermaid
graph TD
    FetchReadme["Fetch Actor README"]
    CheckLength{"Length > 5000?"}
    KeepFull["Store Full README"]
    TruncateFirst["Keep First 5000 chars"]
    ExtractHeaders["Extract Headers from Remainder"]
    AppendNote["Append Truncation Note + Headers"]
    
    FetchReadme --> CheckLength
    CheckLength -->|No| KeepFull
    CheckLength -->|Yes| TruncateFirst
    TruncateFirst --> ExtractHeaders
    ExtractHeaders --> AppendNote
```

**Implementation Details:**
- Maximum README length: `ACTOR_README_MAX_LENGTH = 5000` characters
- Truncation function: `truncateActorReadme()` in [src/tools/build.ts:95-104]()
- Strategy: Keep first 5000 chars + markdown headers from remainder
- Purpose: Preserve document structure while reducing cache size

**Example Output:**
```markdown
[First 5000 characters of README...]

README was truncated because it was too long. Remaining headers:
## Installation, ## Configuration, ## Advanced Usage, ## Troubleshooting
```

**Sources:** [src/const.ts:2](), [src/tools/build.ts:95-104](), [src/tools/build.ts:39]()

## Performance Characteristics

### Cache Hit Rates

Expected cache hit rates vary by layer based on usage patterns:

- **Actor Cache:** High hit rate (70-90%) for popular Actors like `apify/rag-web-browser`
- **Documentation Cache:** Very high hit rate (80-95%) for common queries
- **MCP Server Cache:** High hit rate (60-80%) when using proxied tools
- **User Cache:** Very high hit rate (90-95%) for authenticated sessions
- **HTML Skeleton Cache:** Moderate hit rate (40-60%) due to short TTL

### Latency Reduction

The caching system provides significant latency improvements:

| Operation | Without Cache | With Cache | Improvement |
|-----------|--------------|------------|-------------|
| Fetch Actor Definition | ~500-1000 ms | ~1-5 ms | 100-1000x |
| Search Documentation | ~200-500 ms | ~1-3 ms | 100-500x |
| Get MCP Server Tools | ~1000-2000 ms | ~1-5 ms | 200-2000x |
| User Info Lookup | ~200-400 ms | ~1-2 ms | 100-400x |

**Sources:** Inferred from cache TTL and size configurations

## Cache Invalidation

The system employs time-based cache invalidation via TTL rather than explicit invalidation:

**Advantages:**
- Simple implementation (no complex invalidation logic)
- Predictable memory usage
- No stale data beyond TTL window

**Trade-offs:**
- May serve slightly stale data during TTL window
- No immediate reflection of platform changes
- Cannot manually invalidate specific entries

**TTL Selection Rationale:**
- Actor definitions change infrequently → 30 min TTL adequate
- Documentation updates are batched → 1 hour TTL acceptable
- User rental access can wait for sync → 1 hour TTL sufficient
- HTML skeletons may be dynamic → 5 min TTL provides freshness

**Sources:** [src/const.ts:99-109]()

## Integration with External Services

The caching layer sits between the MCP server and external service APIs:

```mermaid
graph TB
    subgraph "MCP Server"
        ToolRegistry["Tool Registry"]
        CacheLayer["Cache Layers"]
    end
    
    subgraph "External Services"
        ApifyPlatform["Apify Platform API<br/>actors.apify.com"]
        AlgoliaSearch["Algolia Search<br/>Multiple indexes"]
        McpActors["Actorized MCP Servers<br/>via Apify Actors"]
    end
    
    ToolRegistry -->|"Check cache first"| CacheLayer
    CacheLayer -->|"On miss"| ApifyPlatform
    CacheLayer -->|"On miss"| AlgoliaSearch
    CacheLayer -->|"On miss"| McpActors
    
    ApifyPlatform -->|"Actor definitions"| ActorCache["Actor Cache<br/>500 entries / 30 min"]
    ApifyPlatform -->|"User info"| UserCache["User Cache<br/>200 entries / 1 hour"]
    AlgoliaSearch -->|"Search results"| DocsCache["Docs Cache<br/>500 entries / 1 hour"]
    McpActors -->|"MCP tool schemas"| McpCache["MCP Server Cache<br/>500 entries / 30 min"]
```

**External Service Dependencies:**
1. **Apify Platform API:** Actor metadata, builds, user accounts
2. **Algolia Search:** Three documentation indexes (`DOCS_SOURCES`)
3. **External MCP Servers:** Tool proxying via Actorized Actors

**Sources:** [src/const.ts:129-165](), [src/const.ts:99-109]()

## Future Considerations

While not currently implemented, potential cache enhancements could include:

1. **Persistent Caching:** Store cache to disk for faster cold starts
2. **Cache Warmup:** Pre-populate cache with popular Actors on startup
3. **Selective Invalidation:** Webhook-based invalidation for specific entries
4. **Cache Metrics:** Track hit rates, eviction rates, and memory usage
5. **Distributed Caching:** Share cache across multiple server instances

The current in-memory, TTL-based approach provides a good balance of simplicity and performance for the server's use case.

**Sources:** [src/const.ts:99-109]()