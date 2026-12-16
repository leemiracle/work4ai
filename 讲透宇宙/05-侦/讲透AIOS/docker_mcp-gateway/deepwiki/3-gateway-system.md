<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 3 Gateway System · fetched 2026-11-16 -->

# Gateway System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)

</details>



The Gateway is the central runtime component of the Docker MCP system. It acts as a proxy between AI clients and MCP servers, handling protocol translation, capability aggregation, connection pooling, and configuration management. This page provides an architectural overview of the Gateway system and its major subsystems.

## Overview

The Gateway runtime accepts MCP protocol requests from AI clients and routes them to backend MCP servers. Servers can run as Docker containers, remote HTTP/SSE endpoints, or static stdio processes. The Gateway aggregates capabilities (tools, prompts, resources) from all enabled servers and exposes them as a unified MCP interface.

**Key responsibilities:**

- Accept client connections via stdio, SSE, or streaming HTTP transport (see [3.3]())
- Load configuration from profiles (database) or legacy files (see [3.2]())
- Discover and register capabilities from enabled MCP servers (see [3.5]())
- Route tool/prompt/resource calls to the appropriate backend server via connection pooling (see [3.6]())
- Manage OAuth tokens and refresh server connections when tokens change (see [8.3]())
- Apply policy decisions to control access to servers and tools (see [8.7]())
- Provide dynamic server management tools when `dynamic-tools` is enabled (see [3.4]())

The entry point is `docker mcp gateway run`, which creates a `Gateway` instance and calls `Run(ctx)`.

Sources: [pkg/gateway/run.go:97-131](), [pkg/gateway/run.go:139-468]()

**Gateway System Architecture:**

```mermaid
graph TB
    subgraph "AI_Client_Layer"
        Client["AI Client<br/>(VSCode, Claude, etc.)"]
    end
    
    subgraph "Gateway_Core"
        Run["Gateway.Run()<br/>pkg/gateway/run.go:139-468"]
        Transport["Transport Layer<br/>stdio/SSE/HTTP<br/>see 3.3"]
        MCP["mcp.Server<br/>Protocol Handler"]
        Configurator["Configurator<br/>Config Loading<br/>see 3.2"]
        ClientPool["clientPool<br/>Connection Management<br/>see 3.6"]
        OAuth["oauthProviders<br/>Token Management<br/>see 8.3"]
        Caps["Capability Tracking<br/>serverCapabilities<br/>toolRegistrations<br/>see 3.5"]
    end
    
    subgraph "Backend_Servers"
        Container["Docker Container<br/>MCP Servers"]
        Remote["Remote HTTP/SSE<br/>MCP Servers"]
        Static["Static stdio<br/>MCP Servers"]
    end
    
    Client --> Transport
    Transport --> MCP
    Run --> Configurator
    Run --> Transport
    Run --> OAuth
    MCP --> ClientPool
    ClientPool --> Container
    ClientPool --> Remote
    ClientPool --> Static
    Configurator --> Caps
    OAuth --> ClientPool
```

Sources: [pkg/gateway/run.go:57-95](), [pkg/gateway/run.go:139-468]()

## The Gateway Struct

The `Gateway` struct ([pkg/gateway/run.go:57-95]()) holds all runtime state. It is created by `NewGateway()` ([pkg/gateway/run.go:97-131]()) and initialized by `Run(ctx)`.

**Core Gateway Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `configurator` | `Configurator` | Loads server configuration from profiles or files (see [3.2]()) |
| `configuration` | `Configuration` | Current active configuration snapshot |
| `clientPool` | `*clientPool` | Manages connections to backend MCP servers (see [3.6]()) |
| `mcpServer` | `*mcp.Server` | MCP SDK server that handles protocol requests |
| `policyClient` | `policy.Client` | Policy engine for access control (see [8.7]()) |
| `oauthProviders` | `map[string]*oauth.Provider` | OAuth provider instances per server (see [8.3]()) |
| `sessionCache` | `map[*mcp.ServerSession]*ServerSessionCache` | Per-session state (roots list) |
| `serverCapabilities` | `map[string]*ServerCapabilities` | Currently registered capabilities per server |
| `serverAvailableCapabilities` | `map[string]*Capabilities` | Full available capabilities before filtering |
| `toolRegistrations` | `map[string]ToolRegistration` | All tool handlers for `mcp-exec` tool |
| `embeddingsClient` | `*embeddings.VectorDBClient` | Vector database for semantic tool search |
| `authToken` | `string` | Bearer token for SSE/HTTP transports |

**Configuration Options (embedded `Options` struct):**

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `Transport` | `string` | `"stdio"` | Transport mode: stdio/sse/http (see [3.3]()) |
| `Port` | `int` | `8811` | TCP port for SSE/HTTP modes |
| `DynamicTools` | `bool` | `true` | Enable runtime server management (see [3.4]()) |
| `UseEmbeddings` | `bool` | `false` | Enable vector search for tool discovery |
| `UseProfiles` | `bool` | varies | Enable profile-based configuration (see [4]()) |
| `McpOAuthDcrEnabled` | `bool` | `true` | Enable OAuth DCR flow (see [8.4]()) |
| `OAuthInterceptorEnabled` | `bool` | `false` | Enable automatic OAuth interception (see [8.6]()) |

Sources: [pkg/gateway/run.go:57-95]()

## Gateway Lifecycle

The `Run(ctx)` method ([pkg/gateway/run.go:139-468]()) executes the Gateway's main lifecycle. It initializes telemetry, loads configuration, discovers capabilities, starts OAuth providers, and launches the transport server. For detailed lifecycle information, see Gateway Runtime ([3.1]()).

**High-level Run() Phases:**

```mermaid
sequenceDiagram
    participant CLI as "docker mcp gateway run"
    participant GW as "Gateway.Run()"
    participant CONF as "Configurator.Read()"
    participant CAP as "Capability Discovery"
    participant OAUTH as "OAuth Providers"
    participant TRANSPORT as "Transport Server"

    CLI->>GW: "NewGateway().Run(ctx)"
    GW->>GW: "Initialize telemetry<br/>telemetry.Init()"
    GW->>GW: "Open log file<br/>Setup embeddings client"
    GW->>GW: "Listen on TCP port<br/>(if SSE/HTTP mode)"
    GW->>CONF: "Read(ctx)"
    CONF-->>GW: "Configuration + updates chan"
    GW->>GW: "filterByPolicy()<br/>Create mcp.Server<br/>Add middleware"
    GW->>GW: "pullAndVerify()<br/>(pull Docker images)"
    GW->>CAP: "reloadConfiguration()"
    CAP-->>GW: "Capabilities registered"
    GW->>OAUTH: "startProvider() per OAuth server"
    GW->>GW: "Start config watcher goroutine"
    GW->>TRANSPORT: "startStdioServer() or<br/>startSseServer() or<br/>startStreamingServer()"
    TRANSPORT-->>GW: "Blocks until shutdown"
```

**Key Initialization Steps:**

1. **Telemetry Setup** - Initialize OpenTelemetry and start periodic metric export [pkg/gateway/run.go:141-211]()
2. **Configuration Loading** - Read server list, config, secrets from files or database (see [3.2]()) [pkg/gateway/run.go:235-245]()
3. **Transport Setup** - Listen on TCP port for SSE/HTTP, generate auth token if needed (see [3.3]()) [pkg/gateway/run.go:223-233]()
4. **Image Pulling** - Pull and verify Docker images for container servers [pkg/gateway/run.go:273-281]()
5. **Capability Discovery** - Query all enabled servers and register their capabilities (see [3.5]()) [pkg/gateway/reload.go:18-80]()
6. **OAuth Startup** - Start provider goroutines for servers with OAuth (see [8.3]()) [pkg/gateway/run.go:283-296]()
7. **Configuration Watching** - Start goroutine to watch for config changes and reload [pkg/gateway/run.go:338-413]()
8. **Transport Server** - Start the transport-specific server (blocks until shutdown) [pkg/gateway/run.go:415-467]()

Sources: [pkg/gateway/run.go:139-468](), [pkg/gateway/reload.go:18-80]()

## Configuration Architecture

The Gateway supports two configuration modes: **file-based** (legacy) and **profile-based** (modern). The `Configurator` interface abstracts configuration loading, and `NewGateway()` selects the implementation based on whether a working set name is provided.

For detailed information on configuration loading, file formats, and the profile system, see Configuration System ([3.2]()) and Profile and Working Set Management ([4]()).

**Configuration Mode Selection:**

| Condition | Configurator Implementation | Data Source |
|-----------|---------------------------|-------------|
| `Config.WorkingSet != ""` | `WorkingSetConfiguration` | SQLite database + OCI registries |
| `Config.WorkingSet == ""` | `FileBasedConfiguration` | `~/.docker/mcp/*.yaml` files |

Sources: [pkg/gateway/run.go:97-115]()

**Configuration Data Flow:**

```mermaid
graph LR
    subgraph "Configuration_Sources"
        Files["File-Based<br/>registry.yaml<br/>config.yaml<br/>catalog.yaml"]
        DB["Profile-Based<br/>SQLite Database<br/>OCI Catalogs"]
    end
    
    subgraph "Configurator_Layer"
        FBC["FileBasedConfiguration"]
        WSC["WorkingSetConfiguration"]
    end
    
    subgraph "Gateway_Runtime"
        Conf["Configuration struct<br/>serverNames, servers,<br/>config, tools, secrets"]
        GW["Gateway.Run()"]
    end
    
    Files --> FBC
    DB --> WSC
    FBC --> Conf
    WSC --> Conf
    Conf --> GW
```

The `Configuration` struct is the unified representation of configuration state, regardless of source. It contains enabled server names, server definitions from the catalog, per-server configuration values, tool allowlists, and secrets.

Sources: [pkg/gateway/run.go:97-115](), [pkg/gateway/run.go:57-95]()

## Transport Modes

The Gateway supports three transport modes for client connections. The mode is selected via the `--transport` flag and determines how the Gateway communicates with AI clients. For detailed transport implementation details, see Transport Mechanisms ([3.3]()).

**Supported Transport Modes:**

| Transport | Endpoint | Authentication | Use Case |
|-----------|----------|----------------|----------|
| stdio | stdin/stdout | None | Direct process integration (Claude Desktop) |
| SSE | `GET /sse` | Bearer token | Browser-based clients, long polling |
| Streaming HTTP | `POST /mcp` | Bearer token | Stateful HTTP connections |

**Transport Selection Logic:**

The Gateway's `Run()` method determines the transport from `Options.Transport` (lowercased) and calls the appropriate start function:

- `"stdio"` → `startStdioServer(ctx, os.Stdin, os.Stdout)` [pkg/gateway/run.go:420]()
- `"sse"` → `startSseServer(ctx, ln)` on port `Options.Port` (default 8811) [pkg/gateway/run.go:422]()
- `"http"`, `"streamable"`, `"streaming"`, `"streamable-http"` → `startStreamingServer(ctx, ln)` [pkg/gateway/run.go:424]()

Sources: [pkg/gateway/run.go:415-467]()

## Capability Discovery

The Gateway discovers capabilities (tools, prompts, resources, resource templates) from all enabled MCP servers during startup and configuration reloads. It aggregates these capabilities and registers them with the internal `mcp.Server` instance, presenting a unified interface to AI clients.

For detailed information on capability discovery, refresh mechanisms, and the notification system, see Capabilities Discovery ([3.5]()).

**Capability Discovery Flow:**

```mermaid
graph LR
    subgraph "Backend_Servers"
        S1["Server A<br/>tools, prompts"]
        S2["Server B<br/>resources"]
        S3["Server C<br/>tools"]
    end
    
    subgraph "Gateway_Discovery"
        LIST["listCapabilities()<br/>pkg/gateway/capabilities.go"]
        POOL["clientPool<br/>Connection Management"]
    end
    
    subgraph "Gateway_Registration"
        POLICY["Policy Evaluation<br/>policyClient.EvaluateBatch()"]
        REG["Capability Registration<br/>mcpServer.AddTool()<br/>mcpServer.AddPrompt()"]
        TRACK["Tracking Maps<br/>serverCapabilities<br/>toolRegistrations"]
    end
    
    S1 --> POOL
    S2 --> POOL
    S3 --> POOL
    POOL --> LIST
    LIST --> POLICY
    POLICY --> REG
    REG --> TRACK
```

**Capability Lifecycle:**

1. **Discovery** - `listCapabilities()` queries each enabled server via `clientPool` [pkg/gateway/reload.go:32]()
2. **Policy Filtering** - Batch evaluation of tool/prompt policies (see [8.7]()) [pkg/gateway/reload.go:161-213]()
3. **Registration** - Add allowed capabilities to `mcpServer` [pkg/gateway/reload.go:65-80]()
4. **Tracking** - Store capability metadata in tracking maps for refresh/reload [pkg/gateway/reload.go:42-63]()
5. **Refresh** - Handle capability change notifications from servers (see [3.5]())

Sources: [pkg/gateway/reload.go:18-255](), [pkg/gateway/run.go:50-56](), [pkg/gateway/run.go:74-80]()

## Dynamic Server Management

When the `dynamic-tools` feature flag is enabled (default: `true`), the Gateway registers a set of built-in management tools that allow AI clients to discover, add, configure, and remove MCP servers at runtime without restarting the gateway.

For detailed documentation of the dynamic tools feature, tool schemas, and implementation details, see Dynamic Server Management ([3.4]()).

**Dynamic Management Tools:**

| Tool | Purpose | Source |
|------|---------|--------|
| `mcp-find` | Search catalog for servers by name/description | [pkg/gateway/dynamic_mcps.go:20-47]() |
| `mcp-add` | Add a server to the current session | [pkg/gateway/dynamic_mcps.go:49-75]() |
| `mcp-remove` | Remove a server from the current session | [pkg/gateway/dynamic_mcps.go:186-206]() |
| `mcp-config-set` | Set configuration values for a server | [pkg/gateway/dynamic_mcps.go:78-103]() |
| `mcp-exec` | Execute any registered tool by name | [pkg/gateway/reload.go:118]() |
| `code-mode` | Create JavaScript tool combining multiple servers | [pkg/gateway/dynamic_mcps.go:153-183]() |
| `mcp-create-profile` | Snapshot current state as a profile | [pkg/gateway/dynamic_mcps.go:105-127]() |
| `mcp-activate-profile` | Load a saved profile into session | [pkg/gateway/dynamic_mcps.go:129-151]() |

These tools are registered during `reloadConfiguration()` ([pkg/gateway/reload.go:82-159]()) after all backend server capabilities have been discovered.

Sources: [pkg/gateway/reload.go:82-159](), [pkg/gateway/dynamic_mcps.go:20-206](), [pkg/gateway/mcpadd.go:25-89]()

## OAuth and Token Management

For remote MCP servers that require OAuth authentication, the Gateway manages token lifecycle through per-server `oauth.Provider` goroutines. Each provider monitors token expiry, handles refresh operations, and invalidates cached connections when tokens change.

For comprehensive OAuth documentation including DCR registration, authorization flows, and token refresh mechanisms, see Security and Authentication ([8]()).

**OAuth Provider Lifecycle:**

- **Provider Creation** - `startProvider(ctx, serverName)` creates an `oauth.Provider` and starts its Run() goroutine [pkg/gateway/run.go:283-296]()
- **Connection Invalidation** - When tokens change, cached connections are dropped to force a reconnect with new credentials.
- **Capability Refresh** - After token refresh, the Gateway reconnects to update tools.

Sources: [pkg/gateway/run.go:283-296](), [pkg/gateway/run.go:66-67]()

## Middleware Stack

Before starting the transport server, `Run` adds receiving middleware to `mcpServer` via `AddReceivingMiddleware`. The middleware is built from `interceptors.Callbacks` and, optionally, `profileLoadingMiddleware`.

```mermaid
flowchart LR
  A["AI Client request"]
  A --> M1["interceptors.Callbacks\n(LogCalls, BlockSecrets,\nOAuthInterceptorEnabled)"]
  M1 --> M2["profileLoadingMiddleware\n(if UseProfiles)\nloads profiles.json on initialize"]
  M2 --> M3["mcp.Server handler\n(tool / prompt / resource dispatch)"]
  M3 --> B["Backend MCP Server\n(via clientPool)"]
```

`profileLoadingMiddleware` ([pkg/gateway/run.go:751-775]()) fires on the `initialize` MCP method. If the connecting client is `claude-code`, it reads `profiles.json` from the working directory and calls `ActivateProfile` for each listed profile name.

Sources: [pkg/gateway/run.go:298-308](), [pkg/gateway/run.go:751-775]()

---

