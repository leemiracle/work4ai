<!-- source: DeepWiki mcp.deepwiki.com · repo apify/apify-mcp-server · page 2 Getting Started · fetched 2026-11-19 -->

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

