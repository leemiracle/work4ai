<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 7 Configuration and Deployment · fetched 2026-11-19 -->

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

