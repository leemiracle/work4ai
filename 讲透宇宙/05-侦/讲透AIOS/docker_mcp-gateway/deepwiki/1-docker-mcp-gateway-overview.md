<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 1 Docker MCP Gateway Overview · fetched 2026-11-16 -->

# Docker MCP Gateway Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)
- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)

</details>



This page introduces the Docker MCP Gateway project, its role as a bridge between AI clients and Model Context Protocol (MCP) servers, and provides a high-level understanding of its architecture and capabilities.

For detailed information about specific subsystems, see:
- System architecture details: [System Architecture](#1.1)
- Core concepts and terminology: [Key Concepts](#1.2)
- Gateway runtime internals: [Gateway System](#3)
- Profile and catalog management: [Profile and Working Set Management](#4), [Catalog Management](#5)

## Purpose and Problem Statement

The Docker MCP Gateway solves the complexity of integrating MCP servers into AI workflows by providing:

- **Lifecycle Management**: Runs MCP servers as isolated Docker containers with controlled privileges [README.md:20-20]().
- **Unified Interface**: Aggregates multiple MCP servers behind a single gateway endpoint [README.md:21-21]().
- **Security Layer**: Manages secrets via Docker Desktop and handles OAuth flows transparently [README.md:22-24]().
- **Dynamic Discovery**: Allows AI clients to discover and activate servers at runtime [README.md:23-23]().
- **Client Compatibility**: Ensures consistent MCP server access across different AI clients like VS Code, Cursor, and Claude Desktop [README.md:23-23]().

**Sources:** [README.md:18-35]()

## High-Level Architecture

The gateway operates as a protocol translation and aggregation layer between AI clients and MCP servers. It uses a `Gateway` struct to manage its internal state and subsystems [pkg/gateway/run.go:57-95]().

### System Component Map
The following diagram maps high-level system components to their corresponding code entities.

```mermaid
graph TB
    subgraph "AI Clients"
        VSCode["VS Code / Cursor"]
        Claude["Claude Desktop"]
    end
    
    subgraph "Gateway Runtime (pkg/gateway/run.go)"
        GatewayStruct["Gateway struct<br/>(pkg/gateway/run.go:57-95)"]
        
        MCPServer["mcp.Server<br/>(vendored MCP SDK)"]
        ClientPoolMgr["clientPool<br/>(pkg/gateway/client_pool.go)"]
        ConfigSys["Configurator Interface<br/>(pkg/gateway/run.go:60)"]
        OAuthMgr["oauth.Provider map<br/>(pkg/gateway/run.go:66)"]
        
        GatewayStruct --> MCPServer
        GatewayStruct --> ClientPoolMgr
        GatewayStruct --> ConfigSys
        GatewayStruct --> OAuthMgr
    end
    
    subgraph "Configuration Layer"
        WSConfig["WorkingSetConfiguration<br/>(pkg/gateway/run.go:100)"]
        FileConfig["FileBasedConfiguration<br/>(pkg/gateway/run.go:102)"]
    end
    
    subgraph "MCP Servers (Backend)"
        Container["Docker Containers"]
        Remote["SSE/Remote Servers"]
    end
    
    VSCode --> MCPServer
    Claude --> MCPServer
    
    MCPServer --> ClientPoolMgr
    ClientPoolMgr --> Container
    ClientPoolMgr --> Remote
    
    ConfigSys --> WSConfig
    ConfigSys --> FileConfig
```

**Key Components:**

| Component | Type/Location | Responsibility |
|-----------|---------------|----------------|
| `Gateway` | `Gateway` [pkg/gateway/run.go:57]() | Main orchestrator containing all subsystems. |
| `mcpServer` | `*mcp.Server` [pkg/gateway/run.go:63]() | MCP protocol handler; registers tools, prompts, and resources. |
| `clientPool` | `*clientPool` [pkg/gateway/run.go:62]() | Manages sessions and connections to backend MCP servers. |
| `configurator` | `Configurator` [pkg/gateway/run.go:60]() | Interface for loading configuration (file-based or profile-based). |
| `oauthProviders` | `map[string]*oauth.Provider` [pkg/gateway/run.go:66]() | Per-server OAuth token managers and refresh loops. |

**Sources:** [pkg/gateway/run.go:57-131]()

## Gateway Lifecycle and Initialization

The gateway's `Run` method orchestrates startup, transport selection, and runtime operations.

### Initialization Sequence
This diagram tracks the execution flow of the `Run` function and the entities it initializes.

```mermaid
sequenceDiagram
    participant G as Gateway.Run (pkg/gateway/run.go:139)
    participant T as telemetry (pkg/telemetry)
    participant C as Configurator (pkg/gateway/run.go:98)
    participant CP as clientPool (pkg/gateway/run.go:128)
    participant TP as Transport (stdio/sse/streaming)

    G->>T: Init() (line 141)
    G->>C: Read() config (line 236)
    G->>G: filterByPolicy() (line 133)
    G->>G: reloadConfiguration() (line 330)
    G->>CP: Close() on defer (line 212)
    
    alt Transport Selection
        G->>TP: startStdioServer() (line 430)
        G->>TP: startSseServer() (line 433)
        G->>TP: startStreamingServer() (line 449)
    end
    
    G->>G: periodicMetricExport() goroutine (line 209)
```

**Initialization Steps:**

1. **Telemetry Setup**: Initializes OpenTelemetry for metrics and tracing [pkg/gateway/run.go:141]().
2. **Policy Client**: Creates policy enforcement client for filtering server actions [pkg/gateway/run.go:144]().
3. **Configuration Load**: Reads configuration via `Configurator.Read()` [pkg/gateway/run.go:236]().
4. **Policy Filtering**: Filters servers and tools based on security policies [pkg/gateway/run.go:133-137]().
5. **Capability Discovery**: Calls `reloadConfiguration` to list tools/prompts/resources from enabled servers [pkg/gateway/run.go:330]().
6. **Transport Start**: Listens on the specified transport (stdio, SSE, or streaming) [pkg/gateway/run.go:427-467]().

**Sources:** [pkg/gateway/run.go:139-468]()

## Configuration Modes

The gateway supports two configuration modes, determined at creation time by the presence of a `WorkingSet` (Profile) ID [pkg/gateway/run.go:99-115]().

- **Legacy Mode**: Uses `FileBasedConfiguration` to watch and load YAML files like `registry.yaml` and `catalog.yaml` [pkg/gateway/run.go:102-114]().
- **Modern Mode**: Uses `WorkingSetConfiguration` (Profiles), which typically interacts with an OCI service and a local database [pkg/gateway/run.go:100]().

**Sources:** [pkg/gateway/run.go:97-116]()

## Dynamic Tool System

When the `DynamicTools` feature is enabled, the Gateway injects internal MCP tools that allow AI clients to manage the gateway itself [pkg/gateway/reload.go:83-159]().

| Tool Name | Definition Location | Purpose |
|-----------|---------------------|---------|
| `mcp-find` | [pkg/gateway/dynamic_mcps.go:20]() | Search the catalog for available servers. |
| `mcp-add` | [pkg/gateway/dynamic_mcps.go:49]() | Enable a server from the catalog in the current session. |
| `mcp-remove` | [pkg/gateway/dynamic_mcps.go:186]() | Disable/remove a server from the registry. |
| `mcp-config-set`| [pkg/gateway/dynamic_mcps.go:78]() | Set configuration values for a specific server. |
| `mcp-create-profile`| [pkg/gateway/dynamic_mcps.go:105]() | Save the current gateway state as a profile. |

**Sources:** [pkg/gateway/dynamic_mcps.go:19-206](), [pkg/gateway/reload.go:83-159]()

## Security and Authentication

The gateway acts as a security proxy, providing:

- **Resource Isolation**: Running servers in Docker containers with limited CPU and Memory [docs/mcp-gateway.md:97-102]().
- **Secret Management**: Resolving secrets via Docker Desktop's secrets API rather than environment variables [pkg/gateway/run.go:105](), [docs/security.md:41-41]().
- **OAuth Lifecycle**: Handling OAuth 2.1 flows and background token refreshes for remote servers [pkg/gateway/run.go:613-726]().
- **Policy Enforcement**: Evaluating actions (like `ActionLoad` or `ActionPrompt`) against a policy client [pkg/gateway/mcpadd.go:70-73](), [pkg/gateway/reload.go:166-168]().

**Sources:** [pkg/gateway/run.go:613-726](), [docs/security.md:31-71](), [pkg/gateway/mcpadd.go:68-89]()

## Transport Mechanisms

The gateway supports three communication methods with AI clients:

1. **stdio**: The default for local CLI integration (e.g., Claude Desktop) [pkg/gateway/run.go:190]().
2. **SSE (Server-Sent Events)**: Enables multi-client support over HTTP [pkg/gateway/run.go:192]().
3. **Streaming**: A stateful HTTP transport mode [pkg/gateway/run.go:449]().

**Sources:** [pkg/gateway/run.go:190-193](), [pkg/gateway/run.go:427-467]()

---

