# Page: Docker MCP Gateway Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)

</details>



This document provides a detailed architectural overview of the Docker MCP Gateway system. The architecture implements a gateway pattern where AI clients communicate with multiple MCP servers through a single gateway process that handles protocol translation, server lifecycle management, OAuth authentication, and dynamic configuration.

The gateway operates as a Docker CLI plugin (`docker-mcp`) with two primary modes: a CLI interface for server management and a long-running gateway process that exposes MCP capabilities to AI clients via stdio, SSE, or streaming transports.

## Overall System Architecture

The system consists of six major layers: user interface, gateway runtime, configuration management, dynamic management, OAuth & security, and Docker infrastructure.

### Component Relationships

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["docker mcp CLI<br/>cmd/docker-mcp/commands/"]
    end
    
    subgraph "Gateway Runtime"
        GatewayCmd["gateway.Config<br/>gateway.NewGateway()"]
        GatewayServer["gateway.Gateway<br/>Gateway.Run()"]
        ClientPool["clientPool<br/>newClientPool()"]
    end
    
    subgraph "Configuration Management"
        Configurator["gateway.Configurator<br/>NewWorkingSetConfiguration()"]
        WSConfig["gateway.WorkingSetConfiguration<br/>WorkingSetConfiguration.Read()"]
        FileConfig["gateway.FileBasedConfiguration<br/>FileBasedConfiguration.Read()"]
    end
    
    subgraph "Dynamic Management"
        DynamicTools["mcp-find, mcp-add<br/>mcp-remove, mcp-config-set"]
        CapDiscovery["listCapabilities()<br/>isToolEnabled()"]
    end
    
    subgraph "OAuth & Security"
        OAuthMgr["oauth.Provider<br/>Provider.Run()"]
        CredHelper["oauth.CredentialHelper<br/>GetOAuthToken()"]
        PolicyClient["policy.Client<br/>policy.EvaluateBatch()"]
    end
    
    subgraph "Docker Infrastructure"
        DockerClient["docker.Client<br/>dockerClient.apiClient()"]
        Containers["Container API<br/>StartContainer()"]
    end
    
    CLI -->|"gatewayCommand()"| GatewayCmd
    GatewayCmd -->|"NewGateway()"| GatewayServer
    GatewayServer -->|"newClientPool()"| ClientPool
    
    GatewayServer -->|"configurator.Read()"| Configurator
    Configurator --> WSConfig
    Configurator --> FileConfig
    
    GatewayServer -->|"DynamicTools flag"| DynamicTools
    GatewayServer -->|"listCapabilities()"| CapDiscovery
    
    GatewayServer -->|"startProvider()"| OAuthMgr
    GatewayServer -->|"filterByPolicy()"| PolicyClient
    
    ClientPool -->|"docker.Client"| DockerClient
    DockerClient -->|"StartContainer()"| Containers
```

**Sources:** [pkg/gateway/run.go:57-95](), [pkg/gateway/run.go:97-131](), [pkg/gateway/run.go:139-145](), [pkg/gateway/clientpool.go:47-54](), [pkg/gateway/dynamic_mcps.go:19-152]()

### Gateway Initialization Flow

The gateway initialization differentiates between legacy file-based configuration and the modern Profile (WorkingSet) system based on the presence of the `--profile` flag.

```mermaid
sequenceDiagram
    participant CLI as "gatewayCommand()"
    participant Config as "gateway.Config"
    participant Gateway as "Gateway.Run()"
    participant Configurator as "gateway.Configurator"
    participant Docker as "docker.Client"
    participant MCP as "mcp.Server"
    
    CLI->>Config: "Set WorkingSet, CatalogPath, Options"
    CLI->>Gateway: "NewGateway(config, docker)"
    
    alt "Profile Mode"
        Gateway->>Configurator: "NewWorkingSetConfiguration()"
    else "File Mode"
        Gateway->>Configurator: "FileBasedConfiguration{...}"
    end
    
    Gateway->>Gateway: "Initialize clientPool, sessionCache"
    Gateway->>Configurator: "Read(ctx)"
    Configurator-->>Gateway: "Configuration + updates channel"
    
    Gateway->>Gateway: "reloadConfiguration(configuration)"
    Gateway->>MCP: "mcp.NewServer(Implementation, Options)"
    
    Gateway->>Gateway: "Start transport (stdio/sse/streaming)"
```

**Sources:** [pkg/gateway/run.go:97-131](), [pkg/gateway/run.go:139-280](), [pkg/gateway/run.go:302-320]()

## Gateway Runtime Architecture

The `gateway.Gateway` struct orchestrates all gateway operations, managing MCP server connections, capability discovery, OAuth providers, and client sessions.

### Gateway State Management

The gateway maintains internal maps to track registered capabilities and ongoing refresh operations to prevent concurrent conflicts.

```mermaid
graph TB
    subgraph "gateway.Gateway struct"
        clientPool["*clientPool<br/>(MCP server connections)"]
        mcpServer["*mcp.Server<br/>(Exposed MCP interface)"]
        sessionCache["map[*mcp.ServerSession]*ServerSessionCache<br/>(Client session state)"]
        serverCapabilities["map[string]*ServerCapabilities<br/>(Tracked tool/prompt/resource)"]
        refreshingServers["map[string]bool<br/>(Track ongoing refreshes)"]
        embeddingsClient["*embeddings.VectorDBClient<br/>(Vector search)"]
    end
    
    subgraph "Key Methods"
        Run["Gateway.Run(ctx)"]
        reloadConfiguration["reloadConfiguration()"]
        createMcpFindTool["createMcpFindTool()"]
        periodicMetricExport["periodicMetricExport()"]
    end
    
    Run --> reloadConfiguration
    Run --> periodicMetricExport
    reloadConfiguration --> createMcpFindTool
```

**Sources:** [pkg/gateway/run.go:57-95](), [pkg/gateway/run.go:140-187](), [pkg/gateway/run.go:208-210](), [pkg/gateway/reload.go:18-159]()

### Transport Layer Architecture

The gateway supports three transport mechanisms, selected via `gateway.Options.Transport`. All gateway run commands are long-lived, even in `stdio` mode, as they remain active as long as the AI client (e.g., Claude Code) is connected.

| Transport | Port Requirement | Use Case | Implementation |
|-----------|------------------|----------|----------------|
| `stdio` | None (stdin/stdout) | Single client, direct connection | `startStdioServer()` [pkg/gateway/run.go:190-191]() |
| `sse` | `--port` required | Multiple clients, SSE protocol | `startSseServer()` [pkg/gateway/run.go:191-193]() |
| `streaming` | `--port` required | Multiple clients, HTTP streaming | `startStreamingServer()` [pkg/gateway/run.go:191-193]() |

**Sources:** [pkg/gateway/run.go:190-193](), [pkg/gateway/run.go:203-210]()

## Client Pool and Connection Management

The `clientPool` manages the lifecycle of connections to underlying MCP servers. It handles both containerized (Docker) and remote (SSE/Streaming) servers.

### Client Acquisition Flow

```mermaid
sequenceDiagram
    participant Gateway as "Gateway"
    participant Pool as "clientPool"
    participant Key as "clientKey"
    participant Getter as "clientGetter"
    participant Server as "MCP Server"
    
    Gateway->>Pool: "AcquireClient(serverConfig, clientConfig)"
    Pool->>Key: "Create key{serverName, session}"
    
    alt "Cached Client Exists"
        Pool-->>Gateway: "Return cached Client"
    else "New Client Required"
        Pool->>Getter: "newClientGetter()"
        Getter->>Server: "GetClient(ctx)"
        Server-->>Getter: "mcpclient.Client"
        
        Note over Pool: "Check if longLived"
        Pool->>Pool: "Cache in keptClients map"
        Pool-->>Gateway: "Return new Client"
    end
```

**Sources:** [pkg/gateway/clientpool.go:21-40](), [pkg/gateway/clientpool.go:85-133]()

### Connection Lifecycle Policies

*   **Remote Servers**: Always treated as long-lived as no container management is required [pkg/gateway/clientpool.go:77-79]().
*   **Docker Servers**: Respect the `LongLived` flag from the catalog or the gateway's global `--keep` option [pkg/gateway/clientpool.go:81-83]().
*   **OAuth Invalidation**: When an OAuth provider updates (e.g., token refresh), the pool invalidates and closes all connections associated with that provider to force a reconnect with new tokens [pkg/gateway/clientpool.go:174-212]().

## Dynamic Server Management

When the `dynamic-tools` feature is enabled, the gateway injects internal tools into its own MCP interface, allowing AI models to self-manage their capabilities.

### Dynamic Tools Reference

| Tool Name | Purpose | Code Entity |
|-----------|---------|-------------|
| `mcp-find` | Search the catalog for servers | `createMcpFindTool` [pkg/gateway/dynamic_mcps.go:20-47]() |
| `mcp-add` | Enable a server in the current session | `createMcpAddTool` [pkg/gateway/dynamic_mcps.go:49-75]() |
| `mcp-remove` | Disable and remove a server | `createMcpRemoveTool` [pkg/gateway/dynamic_mcps.go:186-206]() |
| `mcp-config-set` | Update server configuration values | `createMcpConfigSetTool` [pkg/gateway/dynamic_mcps.go:78-103]() |
| `code-mode` | Create JS-enabled meta-tools | `createCodeModeTool` [pkg/gateway/dynamic_mcps.go:153-183]() |
| `mcp-create-profile`| Snapshot state into a profile | `createMcpCreateProfileTool` [pkg/gateway/dynamic_mcps.go:105-127]() |

**Sources:** [pkg/gateway/dynamic_mcps.go:20-206](), [pkg/gateway/reload.go:83-159]()

### Capability Discovery and Reloading

The gateway performs a "reload" whenever the configuration changes. This involves:
1.  Clearing all currently registered tools, prompts, and resources from the internal `mcp.Server` [pkg/gateway/reload.go:42-64]().
2.  Listing capabilities from all enabled servers via the `clientPool` [pkg/gateway/reload.go:32-36]().
3.  Re-registering the new capabilities and tracking them in `serverCapabilities` for future surgical updates [pkg/gateway/reload.go:66-80]().

## Security and Authentication

The gateway acts as a security interceptor between the AI client and the MCP servers.

### Security Features

*   **Policy Filtering**: All server configurations and tool calls are filtered through a `policy.Client` before execution [pkg/gateway/run.go:133-137](), [pkg/gateway/reload.go:161-175]().
*   **Secret Masking**: Secrets are masked in logs, showing only the first 4 characters unless they are `se://` URIs [pkg/mcp/remote.go:188-196]().
*   **OAuth Integration**: Remote servers automatically receive `Authorization: Bearer <token>` headers if OAuth is configured in the catalog or discovered via Dynamic Client Registration (DCR) [pkg/mcp/remote.go:85-107]().
*   **Container Isolation**: Docker-based servers are run with restricted privileges, including `--security-opt no-new-privileges`, CPU/Memory limits, and optional network blocking [pkg/gateway/clientpool_test.go:42-47](), [pkg/gateway/clientpool.go:214-250]().

**Sources:** [pkg/gateway/run.go:133-137](), [pkg/mcp/remote.go:85-107](), [pkg/mcp/remote.go:188-196](), [pkg/gateway/clientpool.go:214-250]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



This document defines the fundamental concepts and terminology used throughout the Docker MCP Gateway system. It provides a conceptual foundation for understanding how the gateway operates, how servers are organized, and how AI clients interact with MCP servers.

For details on the overall system architecture and component relationships, see [System Architecture](#1.1). For operational details about running the gateway, see [Gateway Runtime](#3.1). For managing profiles and catalogs, see [Profile and Working Set Management](#4) and [Catalog Management](#5).

---

## Overview of Key Entities

The Docker MCP Gateway system is built around several core concepts that work together to enable AI applications to access MCP servers:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Profile["Profile<br/>(WorkingSet)"]
        Catalog["Catalog"]
        Server["Server Definition"]
    end
    
    subgraph "Runtime Layer"
        Gateway["Gateway<br/>(MCP Server)"]
        Session["Session"]
        Transport["Transport<br/>(stdio/SSE/streaming)"]
    end
    
    subgraph "Feature Layer"
        Tool["Tool"]
        Prompt["Prompt"]
        Resource["Resource"]
    end
    
    subgraph "Security Layer"
        Secret["Secret"]
        OAuth["OAuth Provider"]
        Policy["Policy Decision"]
    end
    
    Profile -->|"contains"| Server
    Catalog -->|"defines"| Server
    Gateway -->|"loads"| Profile
    Gateway -->|"creates"| Session
    Session -->|"uses"| Transport
    Server -->|"exposes"| Tool
    Server -->|"exposes"| Prompt
    Server -->|"exposes"| Resource
    Server -->|"requires"| Secret
    Server -->|"may use"| OAuth
    Profile -->|"evaluated by"| Policy
    Server -->|"evaluated by"| Policy
```

**Sources:** [pkg/workingset/workingset.go:32-75](), [pkg/catalog/types.go:21-47](), [README.md:86-124]()

---

## MCP Protocol

The **Model Context Protocol (MCP)** is an open protocol that standardizes how AI applications connect to external data sources and tools. It provides a secure, controlled way for language models to access and interact with various services, databases, and APIs.

### Protocol Interaction

The gateway acts as an MCP host, managing the lifecycle of multiple MCP servers. It handles the JSON-RPC communication between the AI client (e.g., Claude Desktop, Cursor) and the individual server instances.

```mermaid
graph LR
    Client["AI Client<br/>(Claude/Cursor)"]
    Gateway["Docker MCP Gateway"]
    ServerA["MCP Server A<br/>(Container)"]
    ServerB["MCP Server B<br/>(Remote)"]
    
    Client -->|"JSON-RPC over Transport"| Gateway
    Gateway -->|"Stdio/SSE/Streaming"| ServerA
    Gateway -->|"SSE/Streaming"| ServerB
```

**Sources:** [README.md:12-25](), [pkg/mcp/remote.go:120-133]()

---

## Gateway

The **Gateway** is the core runtime component that acts as an intermediary. It allows easy and secure running and deployment of MCP servers, providing features like container-based isolation, secrets management, and OAuth integration.

### Client Pool and Session Management

The gateway uses a `clientPool` to manage active connections to MCP servers. It differentiates between short-lived and long-lived servers to optimize resource usage.

- **Long-lived Servers**: Remote servers or Docker-based servers with the `LongLived` flag set are kept in the `keptClients` map for reuse across sessions.
- **Short-lived Servers**: Containers are spun up for the duration of a request and cleaned up afterward.

**Code Entities:**
- `gateway.clientPool` at [pkg/gateway/clientpool.go:33-40]()
- `gateway.keptClient` at [pkg/gateway/clientpool.go:26-31]()
- `gateway.clientPool.AcquireClient()` at [pkg/gateway/clientpool.go:85-133]()

**Sources:** [pkg/gateway/clientpool.go:1-166](), [pkg/catalog/types.go:29-29]()

---

## Profiles (WorkingSets)

A **Profile** (internally represented by the `WorkingSet` struct) is a named collection of MCP servers and their specific configurations. Profiles allow users to group related tools together (e.g., a "dev-tools" profile with GitHub and Slack servers).

### Profile Structure

```mermaid
classDiagram
    class WorkingSet {
        +int Version
        +string ID
        +string Name
        +[]Server Servers
        +map~string,Secret~ Secrets
        +policy.Decision Policy
    }
    
    class Server {
        +ServerType Type
        +map~string,any~ Config
        +string Secrets
        +ToolList Tools
        +string Image
        +string Endpoint
        +ServerSnapshot Snapshot
    }
    
    WorkingSet "1" --> "*" Server : contains
    Server "1" --> "1" ServerSnapshot : holds metadata
```

### Data Flow: DB to Domain Model
The gateway translates between the database persistence layer (`db.WorkingSet`) and the application logic layer (`workingset.WorkingSet`).

**Key Functions:**
- `workingset.NewFromDb()`: Converts a database record into a domain object [pkg/workingset/workingset.go:100-143]().
- `workingset.WorkingSet.ToDb()`: Serializes a profile for storage [pkg/workingset/workingset.go:145-186]().

**Sources:** [pkg/workingset/workingset.go:32-75](), [pkg/db/workingset.go:26-56](), [pkg/workingset/workingset_test.go:38-122]()

---

## Catalogs

A **Catalog** defines a collection of available MCP servers. The default catalog is the `mcp/docker-mcp-catalog` hosted on Docker Hub. Catalogs contain the "blueprints" for servers, including their required environment variables, secrets, and configuration schemas.

### Catalog Server Definition
A catalog server entry specifies how to run the server:
- **Type**: `server` (standard container), `remote` (HTTP/SSE), or `poci` (tool-centric container).
- **Runtime**: Image name, command, environment variables, and volumes.
- **Requirements**: Configuration fields and secrets that the user must provide.

**Code Entities:**
- `catalog.Catalog` at [pkg/catalog/types.go:5-7]()
- `catalog.Server` at [pkg/catalog/types.go:21-47]()

**Sources:** [pkg/catalog/types.go:1-135](), [docs/catalog.md:135-151]()

---

## Servers

A **Server** within a profile is an instantiation of a catalog entry. It maps specific user values to the requirements defined in the catalog.

### Server Types
The gateway supports three primary server types:
1. **Registry (`registry`)**: Sourced from the MCP Community Registry or a catalog reference [pkg/workingset/workingset.go:46]().
2. **Image (`image`)**: A direct Docker image reference [pkg/workingset/workingset.go:47]().
3. **Remote (`remote`)**: A connection to an external SSE or Streaming HTTP endpoint [pkg/workingset/workingset.go:48]().

### Configuration and Secrets
Servers are configured via a `Config` map and `Secrets` reference. The gateway evaluates these at runtime to inject values into the server's environment or command line.

**Sources:** [pkg/workingset/workingset.go:52-75](), [pkg/gateway/clientpool.go:214-250](), [pkg/mcp/remote.go:53-76]()

---

## Tools, Prompts, and Resources

These are the primary capabilities exposed by MCP servers:

### Tools
Executable functions with a defined JSON schema for arguments.
- **Allowlisting**: Profiles can enable or disable specific tools using `ToolList` [pkg/workingset/workingset.go:92]().
- **Execution**: Container-based tools are executed via `docker run` commands [pkg/gateway/clientpool.go:214-250]().

### Prompts
Pre-defined templates for LLM interactions.

### Resources
Static or dynamic data sources (e.g., log files, database schemas).

**Sources:** [pkg/catalog/types.go:122-135](), [pkg/workingset/tools_test.go:32-123](), [pkg/gateway/clientpool.go:214-250]()

---

## Transport Mechanisms

The gateway supports multiple transport protocols for communication:

| Transport | Implementation | Use Case |
|-----------|----------------|----------|
| **stdio** | Standard I/O pipes | Default for container-based servers. |
| **SSE** | Server-Sent Events | Standard for remote HTTP servers. |
| **Streaming** | `streamable-http` | High-performance HTTP transport for remote connections. |

**Code Entities:**
- `mcp.remoteMCPClient.Initialize()`: Handles transport selection for remote servers [pkg/mcp/remote.go:34-159]().
- `catalog.Remote`: Defines transport settings in catalog entries [pkg/catalog/types.go:83-87]().

**Sources:** [pkg/mcp/remote.go:120-133](), [pkg/catalog/types.go:83-87](), [docs/mcp-gateway.md:15-18]()

---

## Secrets and OAuth

Security is managed through Docker Desktop integration and specialized handlers.

### Secrets Resolution
Secrets are never stored in plain text in the gateway's database. Instead, they reference the `docker-desktop-store` [pkg/workingset/workingset.go:80](). At runtime, the gateway fetches the actual value via the `secret.GetSecret` API [pkg/mcp/remote.go:171-178]().

### OAuth Integration
For servers requiring authentication, the gateway manages OAuth tokens.
- **Credential Helper**: `oauth.NewOAuthCredentialHelper()` is used to retrieve tokens [pkg/mcp/remote.go:89-95]().
- **Invalidation**: The `clientPool` can invalidate cached connections if tokens are refreshed or revoked [pkg/gateway/clientpool.go:174-212]().

**Sources:** [pkg/mcp/remote.go:53-107](), [pkg/gateway/clientpool.go:174-212](), [pkg/workingset/workingset.go:77-86]()

---

## Concept Mapping: Natural Language to Code

The following diagram maps the logical concepts discussed above to the specific Go entities and file structures in the codebase.

```mermaid
graph TD
    subgraph "Natural Language"
        NL_Profile["'My Profile'"]
        NL_Server["'GitHub Server'"]
        NL_Secret["'API Key'"]
    end

    subgraph "Code Entity Space"
        CE_WS["workingset.WorkingSet<br/>(pkg/workingset/workingset.go)"]
        CE_Srv["workingset.Server<br/>(pkg/workingset/workingset.go)"]
        CE_Snap["catalog.Server<br/>(pkg/catalog/types.go)"]
        CE_DBWS["db.WorkingSet<br/>(pkg/db/workingset.go)"]
    end

    NL_Profile --> CE_WS
    NL_Server --> CE_Srv
    CE_WS --> CE_DBWS : "ToDb() / NewFromDb()"
    CE_Srv --> CE_Snap : "Snapshot.Server"
    NL_Secret --> CE_WS : "Secrets map[string]Secret"
```

**Sources:** [pkg/workingset/workingset.go:32-143](), [pkg/db/workingset.go:26-56](), [pkg/catalog/types.go:21-47]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/catalog.md](docs/catalog.md)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)

</details>



This page provides an orientation to the `docker-mcp` CLI plugin: what it is, what you need to run it, and how the pieces fit together before you dive into detailed installation (see [Installation](#2.1)), a step-by-step example (see [Quick Start Guide](#2.2)), or the full command reference (see [CLI Command Overview](#2.3)).

For a deeper explanation of the architecture and terminology, see [System Architecture](#1.1) and [Key Concepts](#1.2).

---

## What You Are Setting Up

`docker-mcp` is a Docker CLI plugin that acts as a gateway between AI clients (Claude Desktop, Cursor, VS Code, etc.) and MCP servers running as Docker containers. You install it once, configure which MCP servers to run, and point your AI client at the gateway.

**Typical data flow:**

```mermaid
flowchart LR
    AI["AI Client\n(e.g. Claude Desktop)"] -->|"MCP protocol"| GW["docker mcp gateway run\n(Gateway.Run)"]
    GW -->|"stdio / Docker exec"| S1["MCP Server A\n(Docker container)"]
    GW -->|"stdio / Docker exec"| S2["MCP Server B\n(Docker container)"]
    GW -->|"stdio / Docker exec"| S3["MCP Server N\n(Docker container)"]
```

Sources: [README.md:226-234](), [docs/mcp-gateway.md:1-12](), [cmd/docker-mcp/commands/gateway.go:183-183]()

---

## Prerequisites

| Requirement | Version / Notes |
|---|---|
| Docker Desktop | 4.59+ with MCP Toolkit feature enabled [README.md:38-44]() |
| Docker Engine (non-Desktop) | Any recent version; set `DOCKER_MCP_IN_CONTAINER=1` [README.md:69-77]() |
| Go | 1.24+ (only required if building from source) [README.md:45-45]() |

**Configuration Modes:**

The gateway operates in two configuration modes controlled by the `profiles` feature flag. In Docker Desktop, profiles are enabled by default. In other environments, they must be enabled manually.

| Mode | When Active | Configuration Storage |
|---|---|---|
| **Modern (Profiles)** | `profiles` feature enabled [cmd/docker-mcp/commands/gateway.go:106-106]() | SQLite database at `~/.docker/mcp/mcp-toolkit.db` |
| **Legacy (Files)** | `profiles` feature disabled [cmd/docker-mcp/commands/gateway.go:61-64]() | YAML files: `registry.yaml`, `catalog.yaml`, `config.yaml` |

To enable profiles mode outside Docker Desktop:
```bash
docker mcp feature enable profiles
```

Sources: [README.md:79-84](), [cmd/docker-mcp/commands/feature.go:90-95](), [cmd/docker-mcp/commands/gateway.go:71-89]()

---

## Plugin Entry Point

The plugin binary is named `docker-mcp`. When placed in `~/.docker/cli-plugins/`, the Docker CLI exposes it as the `docker mcp` subcommand.

**How the binary relates to CLI commands:**

```mermaid
flowchart TD
    BIN["docker-mcp binary"] --> ROOT["commands.Root"]
    ROOT --> GW["gatewayCommand\n(docker mcp gateway)"]
    ROOT --> SRV["serverCommand\n(docker mcp server)"]
    ROOT --> CAT["catalogCommand\n(docker mcp catalog)"]
    ROOT --> PROF["profileCommand\n(docker mcp profile)"]
    ROOT --> CLI["clientCommand\n(docker mcp client)"]
    ROOT --> TOOLS["toolsCommand\n(docker mcp tools)"]
    ROOT --> FEAT["featureCommand\n(docker mcp feature)"]
    
    GW --> RUN["runCmd\n(gateway run)"]
    RUN --> NEWGW["gateway.NewGateway"]
    NEWGW --> GWRUN["Gateway.Run"]
    
    FEAT --> FE["featureEnableCommand\n(feature enable)"]
```

Sources: [cmd/docker-mcp/commands/gateway.go:19-23](), [cmd/docker-mcp/commands/gateway.go:183-183](), [cmd/docker-mcp/commands/feature.go:15-23](), [README.md:47-65]()

---

## Configuration Storage

The gateway stores configuration under `~/.docker/mcp/` by default. The storage mechanism depends on the active mode:

### Modern Mode (Profiles Enabled)
When the `profiles` feature is enabled, the system uses a SQLite database to manage complex relationships between working sets, catalogs, and servers.

| File | Purpose |
|---|---|
| `mcp-toolkit.db` | SQLite database storing profiles, catalogs, servers, and configuration |

### Legacy Mode (Profiles Disabled)
In legacy mode, the gateway relies on flat YAML files for configuration.

| File | Purpose | Default Flag / Path |
|---|---|---|
| `registry.yaml` | Enabled MCP servers | `--registry` [docs/mcp-gateway.md:104-104]() |
| `config.yaml` | Per-server runtime configuration | `--config` [docs/mcp-gateway.md:96-96]() |
| `tools.yaml` | Tool allowlist per server | `--tools-config` [cmd/docker-mcp/commands/gateway.go:30-30]() |
| `docker-mcp.yaml` | Server catalog definitions | `--catalog` [docs/mcp-gateway.md:95-95]() |

Sources: [cmd/docker-mcp/commands/gateway.go:71-89](), [docs/mcp-gateway.md:92-113](), [docs/catalog.md:1-3]()

---

## Typical First-Use Workflow

**Workflow: Modern Mode (Profiles)**

The recommended workflow for users with the `profiles` feature enabled:

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "docker mcp CLI"
    participant DB as "mcp-toolkit.db"
    participant GW as "Gateway.Run"
    participant AI as "AI Client"

    U->>CLI: "docker mcp catalog pull mcp/docker-mcp-catalog"
    CLI->>DB: "Store OCI catalog metadata"
    
    U->>CLI: "docker mcp profile create --name dev --server catalog://.../github"
    CLI->>DB: "Create profile 'dev' with GitHub server"

    U->>CLI: "docker mcp client connect cursor --profile dev"
    CLI-->>U: "Cursor config.json updated"

    U->>GW: "docker mcp gateway run --profile dev"
    GW->>DB: "Load profile 'dev'"
    GW-->>U: "Gateway listening (stdio)"

    AI->>GW: "initialize (MCP protocol)"
    GW-->>AI: "tools/list (GitHub tools)"
```

Sources: [README.md:86-124](), [cmd/docker-mcp/commands/gateway.go:83-87](), [cmd/docker-mcp/commands/feature.go:90-95]()

---

## Key Commands at a Glance

### Modern Mode (Profiles) Commands
| Command | What it does |
|---|---|
| `docker mcp catalog pull <oci-ref>` | Pulls a catalog from an OCI registry [README.md:123-123]() |
| `docker mcp profile create --name <n>` | Creates a new named profile [README.md:100-101]() |
| `docker mcp profile server add <p>` | Adds a server to a profile [README.md:137-138]() |
| `docker mcp profile config <p> --set` | Configures server settings [README.md:148-148]() |
| `docker mcp profile tools <p> --enable` | Enables specific tools [README.md:163-164]() |
| `docker mcp gateway run --profile <p>` | Starts gateway with a specific profile [docs/mcp-gateway.md:34-34]() |

### Legacy Mode (File-based) Commands
| Command | What it does |
|---|---|
| `docker mcp catalog import <file>` | Imports a catalog YAML file [docs/catalog.md:79-80]() |
| `docker mcp server enable <name>` | Adds server to `registry.yaml` [README.md:29-29]() |
| `docker mcp gateway run --servers <s1>` | Starts gateway with specific servers [docs/mcp-gateway.md:19-19]() |

### Universal Commands
| Command | What it does |
|---|---|
| `docker mcp feature enable <flag>` | Enables an experimental feature [cmd/docker-mcp/commands/feature.go:37-37]() |
| `docker mcp tools ls` | Lists all tools currently available [docs/troubleshooting.md:37-37]() |
| `docker mcp tools call <tool>` | Calls a tool directly for testing [docs/troubleshooting.md:43-43]() |

Sources: [README.md:86-172](), [docs/catalog.md:24-133](), [cmd/docker-mcp/commands/feature.go:15-32]()

---

## Transport Modes

The gateway supports three transport modes, selected with `--transport`:

| Mode | Flag | Use case |
|---|---|---|
| `stdio` | *(default)* | Single AI client; client spawns gateway as a subprocess [docs/mcp-gateway.md:12-13]() |
| `sse` | `--transport sse` | Multiple clients; Server-Sent Events over HTTP [docs/mcp-gateway.md:15-16]() |
| `streaming` | `--transport streaming` | Multiple clients; HTTP streaming [docs/mcp-gateway.md:15-16]() |

For `stdio` mode, AI clients (like Claude Desktop) are configured to run the `docker mcp` command directly.

```json
{
    "mcpServers": {
        "MCP_DOCKER": {
            "command": "docker",
            "args": ["mcp", "gateway", "run"]
        }
    }
}
```

Sources: [docs/mcp-gateway.md:39-52](), [cmd/docker-mcp/commands/gateway.go:117-123]()

---

## Troubleshooting First Steps

If the gateway fails to start or tools are missing, use the following flags to inspect the initialization:

*   `--verbose`: Enables detailed logging [docs/mcp-gateway.md:25-25]()
*   `--dry-run`: Starts the gateway to validate config without listening for connections [docs/mcp-gateway.md:98-98]()
*   `--log-calls`: Logs every tool request and response [docs/mcp-gateway.md:101-101]()

Example debug command:
```bash
docker mcp gateway run --verbose --dry-run
```

Sources: [docs/troubleshooting.md:6-20]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)

</details>



This page covers installation of the Docker MCP Gateway system, including the `docker-mcp` CLI plugin and the `docker/mcp-gateway` container image. Installation methods include Docker Desktop's bundled integration, building from source, and pulling the pre-built gateway image.

---

## Overview

The Docker MCP Gateway system consists of two primary components:

1.  **CLI Plugin** (`docker-mcp`): A Docker CLI plugin installed at `~/.docker/cli-plugins/docker-mcp` that provides the `docker mcp` command interface for managing profiles, catalogs, servers, and running the gateway [README.md:8-10](), [Makefile:13-14]().
2.  **Gateway Image** (`docker/mcp-gateway`): A containerized runtime that executes MCP servers and handles protocol translation. Available in standard and Docker-in-Docker (DinD) variants [Dockerfile:130-171]().

**Diagram: MCP Gateway Components and Installation Paths**

```mermaid
graph TB
    subgraph "Installation_Artifacts"
        CLIBinary["CLI Binary<br/>docker-mcp"]
        GatewayImage["Gateway Image<br/>docker/mcp-gateway:v2"]
        DindImage["DinD Image<br/>docker/mcp-gateway:dind"]
    end
    
    subgraph "Installation_Destinations"
        PluginDir["~/.docker/cli-plugins/<br/>docker-mcp"]
        LocalRegistry["Local Docker<br/>Image Cache"]
    end
    
    subgraph "Installation_Methods"
        Desktop["Docker Desktop<br/>Bundled"]
        Source["Build from Source<br/>make docker-mcp"]
        Pull["Docker Pull<br/>docker pull"]
    end
    
    Desktop --> PluginDir
    Source --> CLIBinary
    CLIBinary --> PluginDir
    
    Desktop --> GatewayImage
    Pull --> GatewayImage
    Pull --> DindImage
    
    GatewayImage --> LocalRegistry
    DindImage --> LocalRegistry
    
    PluginDir --> Command["docker mcp gateway run"]
    LocalRegistry --> Runtime["Gateway Runtime"]
```

Sources: [README.md:8-10](), [Makefile:6-14](), [Dockerfile:130-171]()

---

## Prerequisites

### For Docker Desktop Installation

| Requirement | Version | Configuration |
| :--- | :--- | :--- |
| Docker Desktop | 4.59+ | MCP Toolkit feature enabled in Settings → Features |

The MCP Toolkit feature flag must be enabled in Docker Desktop Settings to make `docker-mcp` available as a bundled CLI plugin [README.md:39-44]().

### For Building from Source

| Requirement | Version | Purpose |
| :--- | :--- | :--- |
| Go | 1.24+ | Compiling `docker-mcp` binary [README.md:45]() |
| Docker with Buildx | Any recent version | Building gateway container image [Dockerfile:3]() |
| Git | Any version | Cloning repository [README.md:53]() |

---

## Docker Desktop Installation (Recommended)

Docker Desktop 4.59 and later bundles both the `docker-mcp` CLI plugin and the `docker/mcp-gateway:v2` image.

### Enabling the MCP Toolkit
1.  Open Docker Desktop Settings.
2.  Navigate to **Features**.
3.  Enable **MCP Toolkit** [README.md:42-44]().
4.  Verify with `docker mcp --help` [README.md:64]().

Sources: [README.md:39-44](), [README.md:61-65]()

---

## Building CLI from Source

This method compiles the `docker-mcp` binary locally and installs it into the Docker CLI plugin directory.

### Quick Build
```bash
git clone https://github.com/docker/mcp-gateway.git
cd mcp-gateway
make docker-mcp
```

### Build Process Details
The `docker-mcp` target [Makefile:64-67]() executes:
1.  **Compile**: `go build` with `CGO_ENABLED=0` and version embedding via `GO_LDFLAGS` [Makefile:4](), [Makefile:65]().
2.  **Install**: Removes existing plugin and copies new binary to `DOCKER_MCP_CLI_PLUGIN_DST` [Makefile:66-67]().

**Diagram: CLI Build and Install Flow**

```mermaid
flowchart TD
    Start["make docker-mcp"] --> Compile["go build ./cmd/docker-mcp<br/>CGO_ENABLED=0<br/>-trimpath -ldflags"]
    Compile --> Binary["./dist/docker-mcp<br/>or ./dist/docker-mcp.exe"]
    Binary --> CheckOS{"Platform?"}
    
    CheckOS -->|"Linux/macOS"| UnixDest["$HOME/.docker/cli-plugins/<br/>docker-mcp"]
    CheckOS -->|"Windows"| WinDest["%USERPROFILE%\\.docker\\cli-plugins\\<br/>docker-mcp.exe"]
    
    UnixDest --> Verify["docker mcp --help"]
    WinDest --> Verify
    
    Verify --> Success["CLI plugin active"]
```

Sources: [Makefile:64-67](), [Makefile:8-14]()

---

## Gateway Image Installation

The `docker/mcp-gateway` image is the containerized runtime that executes MCP servers.

### Image Variants

| Image Tag | Description | Base |
| :--- | :--- | :--- |
| `docker/mcp-gateway:v2` | Standard gateway [docker-bake.hcl:84]() | `alpine:3.23` [Dockerfile:130]() |
| `docker/mcp-gateway:dind` | Gateway with Docker-in-Docker [docker-bake.hcl:93]() | `docker:dind` [Dockerfile:138]() |

### Standard Gateway Image (`mcp-gateway`)
Built at [Dockerfile:130-136](), it includes:
*   `docker-cli`, `socat`, `jq` [Dockerfile:131]().
*   Gateway binary at `/docker-mcp` [Dockerfile:136]().
*   Bridge helper at `/misc/docker-mcp-bridge` [Dockerfile:133]().
*   Default entrypoint: `gateway run` [Dockerfile:135]().

### DinD Gateway Image (`mcp-gateway-dind`)
Built at [Dockerfile:143-171](), it adds:
*   Embedded Docker daemon (`dockerd`) [Dockerfile:154]().
*   Startup script `/run.sh` to initialize the daemon before the gateway [Dockerfile:147-168]().
*   Default listening port `8080` [Dockerfile:169]().

Sources: [Dockerfile:130-171](), [docker-bake.hcl:77-95]()

---

## Cross-Platform Release Builds

For building release binaries across multiple platforms, the Makefile provides Docker Buildx-based cross-compilation targets [Makefile:32-36]().

### Cross-Compilation Targets
| Makefile Target | Platforms Included |
| :--- | :--- |
| `make docker-mcp-cross` | linux/amd64, linux/arm64, darwin/amd64, darwin/arm64, windows/amd64, windows/arm64 |
| `make docker-mcp-linux` | linux/amd64, linux/arm64 |

**Diagram: Multi-Stage Dockerfile Build for CLI Cross-Compilation**

```mermaid
flowchart TB
    base["base<br/>(golang:alpine)"] --> build["build-docker-mcp<br/>(TARGETOS/TARGETARCH)"]
    
    build --> platform{"Platform Selection"}
    
    platform -->|"TARGETOS=linux"| linux["binary-docker-mcp-linux<br/>(from binary-docker-mcp-unix)"]
    platform -->|"TARGETOS=darwin"| darwin["binary-docker-mcp-darwin<br/>(from binary-docker-mcp-unix)"]
    platform -->|"TARGETOS=windows"| windows["binary-docker-mcp-windows<br/>(adds .exe extension)"]
    
    linux --> packager["packager-docker-mcp<br/>(alpine)"]
    darwin --> packager
    windows --> packager
    
    packager --> package["package-docker-mcp<br/>(scratch, output to ./dist/)"]
```

Sources: [Dockerfile:85-114](), [Makefile:32-36]()

---

## Running Without Docker Desktop

If using the CLI independently (e.g., Docker CE, WSL2), bypass Desktop feature checks by setting:
```bash
export DOCKER_MCP_IN_CONTAINER=1
```
Additionally, enable the profiles feature manually:
```bash
docker mcp feature enable profiles
```

Sources: [README.md:72-75](), [README.md:81-83]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/profiles.md](docs/profiles.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [examples/README.md](examples/README.md)
- [examples/container/README.md](examples/container/README.md)
- [examples/minimal-compose/README.md](examples/minimal-compose/README.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)

</details>



This guide walks you through creating your first profile, adding MCP servers, and connecting an AI client to the Docker MCP Gateway. In 5 minutes, you'll have a working setup ready to use.

For comprehensive profile management documentation, see [Profile and Working Set Management](#4). For catalog management details, see [Catalog Management](#5). For client integration specifics, see [Client Integration](#7).

## Prerequisites

Before starting, ensure you have:

- **Docker Desktop 4.59+** with MCP Toolkit feature enabled, or
- **Docker CE** with the `docker-mcp` CLI plugin installed ([Installation](#2.1))
- An AI client that supports MCP (VSCode, Claude Desktop, Cursor, etc.)

### Enable Profiles Feature

Profiles are **automatically enabled** in Docker Desktop. If using Docker CE or containerized environments, enable the feature manually:

```bash
# Check current feature status
docker mcp feature list

# Enable profiles feature (Docker CE/containerized environments only)
docker mcp feature enable profiles

# Verify profiles are enabled
docker mcp feature list
```

**Sources:** [README.md:78-84](), [docs/profiles.md:20-40]()

## Quick Start Workflows

```mermaid
graph TB
    Start["Start Here"]
    
    subgraph "Option 1: Template-Based (Fastest)"
        Template["docker mcp profile create<br/>--from-template ai-coding"]
        TemplateConnect["docker mcp client connect cursor<br/>--profile &lt;id&gt;"]
        TemplateRun["docker mcp gateway run<br/>--profile &lt;id&gt;"]
    end
    
    subgraph "Option 2: Catalog-Based (Flexible)"
        Pull["docker mcp catalog pull<br/>mcp/docker-mcp-catalog"]
        Create["docker mcp profile create<br/>--name dev-tools"]
        Add["docker mcp profile server add<br/>--server catalog://..."]
        Connect["docker mcp client connect cursor<br/>--profile dev-tools"]
        Run["docker mcp gateway run<br/>--profile dev-tools"]
    end
    
    Start --> Template
    Start --> Pull
    Template --> TemplateConnect
    TemplateConnect --> TemplateRun
    Pull --> Create
    Create --> Add
    Add --> Connect
    Connect --> Run
    
    style Start fill:#e1f5ff
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:131-171](), [cmd/docker-mcp/commands/catalog_next.go:245-255]()

## Option 1: Quick Start with Templates (Recommended)

The fastest way to get started is using a pre-configured template:

```bash
# 1. Create a profile from template (includes catalog setup)
docker mcp profile create --from-template ai-coding

# 2. The template automatically pulls required catalogs and creates a profile
# Check what was created
docker mcp profile list

# 3. Connect to your AI client (e.g., Cursor)
docker mcp client connect cursor --profile ai-coding

# 4. Done! Your client is now configured with the MCP gateway
```

The template creates a profile with curated servers for AI-assisted development. Available templates can be listed with `docker mcp template list`.

**Sources:** [cmd/docker-mcp/commands/workingset.go:153-169](), [pkg/template/template.go]()

## Option 2: Manual Setup with Catalogs

### Step 1: Pull a Catalog

Catalogs contain collections of MCP server definitions. Start by pulling the official Docker catalog:

```bash
# Pull the official Docker MCP catalog
docker mcp catalog pull mcp/docker-mcp-catalog

# View available servers in the catalog
docker mcp catalog show mcp/docker-mcp-catalog
```

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:245-270](), [README.md:176-183]()

### Step 2: Create a Profile

Profiles group related MCP servers together:

```bash
# Create a profile with a descriptive name
docker mcp profile create --name dev-tools

# List all profiles
docker mcp profile list
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:141-169](), [docs/profiles.md:43-76]()

### Step 3: Add Servers to Your Profile

Add servers to your profile using various reference types:

```bash
# Add servers from a catalog (using + to combine multiple servers)
docker mcp profile server add dev-tools \
  --server catalog://mcp/docker-mcp-catalog/github+slack

# Add an OCI image directly
docker mcp profile server add dev-tools \
  --server docker://myorg/custom-server:latest

# Add from local file
docker mcp profile server add dev-tools \
  --server file://./my-server.yaml
```

**Server Reference Resolution Flow:**

```mermaid
graph LR
    Input["Server Reference String"]
    
    subgraph "Resolution Logic in ResolveServersFromString"
        Parse["Parse Reference Prefix"]
        Catalog["catalog://ref/name<br/>ResolveCatalogServers"]
        Docker["docker://image:tag<br/>ResolveOCIServer"]
        Registry["https://registry...<br/>ResolveRegistryServer"]
        File["file://path<br/>ResolveFileServer"]
    end
    
    subgraph "Data Sources"
        DB["DAO.GetCatalog()<br/>SQLite Database"]
        OCI["oci.Service<br/>OCI Registry Pull"]
        RegAPI["registryapi.Client<br/>HTTP Fetch"]
        FS["os.ReadFile()<br/>Local Filesystem"]
    end
    
    Output["[]workingset.Server"]
    
    Input --> Parse
    Parse --> Catalog
    Parse --> Docker
    Parse --> Registry
    Parse --> File
    
    Catalog --> DB
    Docker --> OCI
    Registry --> RegAPI
    File --> FS
    
    DB --> Output
    OCI --> Output
    RegAPI --> Output
    FS --> Output
```

**Sources:** [pkg/workingset/server.go:25-53](), [docs/profiles.md:88-120]()

### Step 4: Configure Servers (Optional)

Set configuration values and secrets for servers that require them:

```bash
# Set configuration values
docker mcp profile config dev-tools --set github.timeout=30

# Set secrets (API keys, tokens, etc.)
docker mcp secret set github.pat=ghp_xxxxxxxxxxxxx

# View current configuration
docker mcp profile config dev-tools --get-all
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:42-75](), [README.md:144-158]()

### Step 5: Manage Tool Access (Optional)

Control which tools are available from each server:

```bash
# Enable specific tools (dot notation: server.tool)
docker mcp profile tools dev-tools --enable github.create_issue

# Enable all tools for a server
docker mcp profile tools dev-tools --enable-all github
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:77-129](), [README.md:160-172]()

### Step 6: Connect an AI Client

Configure your AI client to use the profile:

```bash
# Connect Cursor to your profile
docker mcp client connect cursor --profile dev-tools

# List all client connections
docker mcp client ls
```

**Sources:** [README.md:103-106](), [docs/profiles.md:39-40]()

### Step 7: Run the Gateway

Start the MCP gateway with your profile:

```bash
# Run with stdio transport (single client)
docker mcp gateway run --profile dev-tools

# Run with streaming HTTP transport (multiple clients)
docker mcp gateway run --profile dev-tools --transport streaming --port 8080
```

**Gateway Runtime Architecture:**

```mermaid
graph TB
    subgraph "AI Client Layer"
        Client["AI Client<br/>(Cursor, Claude, VSCode)"]
    end
    
    subgraph "Gateway Process: mcp-gateway"
        Transport["Transport Layer<br/>stdio/sse/streaming"]
        Session["SessionManager<br/>Track active sessions"]
        Router["ToolRouter<br/>Route tool calls"]
        Pool["ClientPool<br/>Manage server connections"]
    end
    
    subgraph "Profile Configuration: mcp.db"
        Profile["WorkingSet Table<br/>Profile metadata"]
        Servers["Servers JSON<br/>Server definitions"]
        Config["Config JSON<br/>Per-server settings"]
    end
    
    subgraph "MCP Server Containers"
        Server1["Container: github<br/>Docker run mcp/github"]
        Server2["Container: slack<br/>Docker run mcp/slack"]
    end
    
    Client --> Transport
    Transport --> Session
    Session --> Router
    Router --> Pool
    
    Pool --> Server1
    Pool --> Server2
    
    Profile --> Router
    Servers --> Pool
    Config --> Pool
```

**Sources:** [docs/mcp-gateway.md:12-35](), [pkg/workingset/server.go:215-221]()

## Profile Data Model

Understanding the profile structure helps with advanced configuration:

```mermaid
graph TB
    subgraph "Database Schema: db.WorkingSet"
        WS["WorkingSet"]
        ID["ID: string<br/>(profile identifier)"]
        Name["Name: string<br/>(display name)"]
        Servers["Servers: ServerList<br/>(JSON array)"]
        Secrets["Secrets: SecretMap<br/>(JSON map)"]
    end
    
    subgraph "Server Entry: db.Server"
        Server["Server"]
        Type["Type: string<br/>(image/registry/remote)"]
        Snapshot["Snapshot: *ServerSnapshot<br/>(cached capabilities)"]
        Tools["Tools: []string<br/>(allowlist)"]
        ConfigJSON["Config: map[string]any<br/>(settings)"]
    end
    
    WS --> ID
    WS --> Name
    WS --> Servers
    WS --> Secrets
    
    Servers --> Server
    Server --> Type
    Server --> Snapshot
    Server --> Tools
    Server --> ConfigJSON
```

**Sources:** [pkg/db/db.go:21-26] (Hypothetical based on `ToDb` usage), [pkg/workingset/server.go:215-221]()

## Common Commands Reference

| Task | Command |
|------|---------|
| List profiles | `docker mcp profile list` |
| Show profile details | `docker mcp profile show <profile-id>` |
| Add catalog servers | `docker mcp profile server add <id> --server catalog://...` |
| Remove server | `docker mcp profile server remove <id> <server-name>` |
| Set config | `docker mcp profile config <id> --set <server>.<key>=<value>` |
| Pull catalog | `docker mcp catalog pull <oci-ref>` |
| Connect client | `docker mcp client connect <client> --profile <id>` |
| Run gateway | `docker mcp gateway run --profile <id>` |

**Sources:** [cmd/docker-mcp/commands/workingset.go:19-40](), [cmd/docker-mcp/commands/catalog_next.go:17-34]()

## Troubleshooting Quick Start

### Profile Command Not Found
**Solution:** Enable the profiles feature: `docker mcp feature enable profiles`.
**Sources:** [README.md:79-84]()

### Server Not Found in Catalog
**Solution:** Pull the catalog first: `docker mcp catalog pull mcp/docker-mcp-catalog`.
**Sources:** [README.md:97]()

### Invalid Server Reference
**Solution:** Use proper URI schemes (`catalog://`, `docker://`, `file://`).
**Sources:** [docs/profiles.md:82-87]()

---

# Page: CLI Command Overview

# CLI Command Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog.go](cmd/docker-mcp/commands/catalog.go)
- [cmd/docker-mcp/commands/import.go](cmd/docker-mcp/commands/import.go)
- [cmd/docker-mcp/commands/mcpregistry_test.go](cmd/docker-mcp/commands/mcpregistry_test.go)
- [cmd/docker-mcp/commands/root.go](cmd/docker-mcp/commands/root.go)
- [test/testdata/mcpregistry/server.remote.json](test/testdata/mcpregistry/server.remote.json)
- [test/testdata/mcpregistry/server.test.json](test/testdata/mcpregistry/server.test.json)
- [test/testdata/mcpregistry/server_cockroach.json](test/testdata/mcpregistry/server_cockroach.json)
- [test/testdata/mcpregistry/server_filesystem.json](test/testdata/mcpregistry/server_filesystem.json)

</details>



The `docker mcp` command provides a comprehensive command-line interface for managing MCP servers, catalogs, profiles, and client connections. This page provides an overview of the command structure and main command groups. For detailed flag references and advanced usage, see [CLI Reference](#12).

## Command Structure

All commands follow the pattern:
```bash
docker mcp <command> <subcommand> [options] [arguments]
```

The CLI is implemented as a Docker CLI plugin using the `cobra` library and integrates with the Docker CLI ecosystem via the `plugin` package [cmd/docker-mcp/commands/root.go:9-11]().

**Diagram: CLI Command Architecture**

```mermaid
graph TB
    docker["docker CLI"] --> plugin["mcp plugin"]
    plugin --> root["commands.Root()"]
    root --> gateway["gatewayCommand()"]
    root --> profile["workingSetCommand()"]
    root --> catalog["catalogNextCommand() / catalogCommand()"]
    root --> server["serverCommand()"]
    root --> client["clientCommand()"]
    root --> tools["toolsCommand()"]
    root --> feature["featureCommand()"]
    root --> oauth["oauthCommand()"]
    root --> secret["secretCommand()"]
    root --> registry["registryCommand()"]
```

Sources: [cmd/docker-mcp/commands/root.go:38-124]()

---

## Configuration Modes

The CLI operates in one of two modes based on the `profiles` feature flag, determined at runtime by the `features.Features` interface [cmd/docker-mcp/commands/root.go:38]().

**Legacy Mode (profiles feature disabled)**
- Uses file-based configuration (`catalog.yaml`, `registry.yaml`, `config.yaml`).
- Commands added: `catalogCommand` and `configCommand` [cmd/docker-mcp/commands/root.go:107-108]().
- Suitable for simple setups and backward compatibility.

**Modern Mode (profiles feature enabled, default in Docker Desktop)**
- Uses database-backed profiles and catalogs via the `db.New()` DAO [cmd/docker-mcp/commands/root.go:70]().
- Commands added: `workingSetCommand` (aliased to `profile`), `catalogNextCommand`, and `templateCommand` [cmd/docker-mcp/commands/root.go:102-104]().
- Supports sharing, OCI storage, and advanced workflows.
- Replaces the standalone `config` command with `profile config` [cmd/docker-mcp/commands/root.go:105]().

Sources: [cmd/docker-mcp/commands/root.go:101-109]()

---

## Main Command Groups

The CLI is organized into several command groups, each managing a specific aspect of the MCP system:

| Command Group | Purpose | Key Subcommands | Implementation |
|---|---|---|---|
| **gateway** | Run the MCP gateway process | `run` | `gatewayCommand()` [cmd/docker-mcp/commands/root.go:112]() |
| **profile** | Manage profiles (server groups) | `create`, `ls`, `show`, `server`, `config` | `workingSetCommand()` [cmd/docker-mcp/commands/root.go:102]() |
| **catalog** | Manage server catalogs | `ls`, `show`, `import`, `export`, `push`, `pull` | `catalogNextCommand()` [cmd/docker-mcp/commands/root.go:104]() |
| **server** | Manage individual servers | `enable`, `disable`, `ls`, `inspect` | `serverCommand()` [cmd/docker-mcp/commands/root.go:116]() |
| **client** | Connect AI clients to gateway | `connect`, `disconnect`, `ls` | `clientCommand()` [cmd/docker-mcp/commands/root.go:110]() |
| **tools** | List and call MCP tools | `ls`, `inspect`, `call`, `count` | `toolsCommand()` [cmd/docker-mcp/commands/root.go:117]() |
| **oauth** | Manage OAuth authorization | `revoke` | `oauthCommand()` [cmd/docker-mcp/commands/root.go:113]() |
| **secret** | Manage secrets (API keys) | `ls`, `rm`, `create` | `secretCommand()` [cmd/docker-mcp/commands/root.go:115]() |
| **feature** | Control feature flags | `enable`, `disable`, `list` | `featureCommand()` [cmd/docker-mcp/commands/root.go:111]() |

Sources: [cmd/docker-mcp/commands/root.go:101-118]()

---

## Command Hierarchy (Modern Mode)

**Diagram: Modern Mode Command Tree**

```mermaid
graph TB
    root["docker mcp"]
    
    root --> gateway["gateway"]
    gateway --> gatewayRun["run"]
    
    root --> profile["profile (working-set)"]
    profile --> profileCreate["create"]
    profile --> profileList["ls"]
    profile --> profileShow["show"]
    profile --> profileRemove["rm"]
    profile --> profileServer["server (add/rm/ls)"]
    profile --> profileConfig["config (set/get/del)"]
    profile --> profileTools["tools (enable/disable)"]
    
    root --> catalog["catalog (catalog-next)"]
    catalog --> catalogImport["import"]
    catalog --> catalogExport["export"]
    catalog --> catalogLs["ls"]
    catalog --> catalogShow["show"]
    catalog --> catalogPush["push"]
    catalog --> catalogPull["pull"]
    catalog --> catalogFork["fork"]
    
    root --> server["server"]
    server --> serverEnable["enable"]
    server --> serverDisable["disable"]
    server --> serverList["ls"]
    server --> serverInspect["inspect"]
    
    root --> tools["tools"]
    tools --> toolsList["ls"]
    tools --> toolsInspect["inspect"]
    tools --> toolsCall["call"]
```

Sources: [cmd/docker-mcp/commands/root.go:101-118](), [cmd/docker-mcp/commands/catalog.go:16-35]()

---

## Catalog Import and External Registries

The `catalog import` command supports importing from local files, URLs, or directly from an MCP registry URL using the `--mcp-registry` flag [cmd/docker-mcp/commands/catalog.go:38-73]().

When importing from an MCP registry:
1. The CLI validates the URL scheme (must be `http` or `https`) [cmd/docker-mcp/commands/import.go:22-24]().
2. It fetches the server definition JSON, which typically follows the `oci.ServerDetail` structure [cmd/docker-mcp/commands/import.go:48-52]().
3. It converts the registry-specific format into the internal `catalog.Server` format using `serverDetail.ToCatalogServer()` [cmd/docker-mcp/commands/import.go:55]().

**Diagram: Registry Import Data Flow**

```mermaid
sequenceDiagram
    participant CLI as "catalog.importCommand()"
    participant Imp as "runMcpregistryImport()"
    participant Reg as "External MCP Registry"
    participant Conv as "oci.ServerDetail.ToCatalogServer()"
    
    CLI->>Imp: Execute with --mcp-registry URL
    Imp->>Reg: HTTP GET (JSON)
    Reg-->>Imp: 200 OK (oci.ServerDetail)
    Imp->>Conv: Transform structure
    Conv-->>Imp: catalog.Server object
    Imp->>CLI: Return converted server
```

Sources: [cmd/docker-mcp/commands/catalog.go:58-68](), [cmd/docker-mcp/commands/import.go:15-55]()

---

## Global Pre-Run Hooks

The `Root` command registers a `PersistentPreRunE` hook [cmd/docker-mcp/commands/root.go:49-90]() that performs critical system checks before any subcommand executes:

1. **Feature Init Check**: Aborts if `features.InitError()` is non-nil [cmd/docker-mcp/commands/root.go:56-58]().
2. **Secret Guard**: If the subcommand is `secret`, it verifies the environment has `docker-pass` available via `desktop.CheckHasDockerPass()` [cmd/docker-mcp/commands/root.go:61-65]().
3. **Database Migration**: If `profiles` is enabled and the command interacts with catalogs or profiles, it initializes the database connection (`db.New()`) and runs `migrate.MigrateConfig()` [cmd/docker-mcp/commands/root.go:68-77]().
4. **Environment Verification**: Unless `DOCKER_MCP_IN_CONTAINER=1`, it checks if the plugin is running in Docker CE. If not, it enforces that the "Docker MCP Toolkit" feature is enabled in Docker Desktop [cmd/docker-mcp/commands/root.go:67-87]().

**Diagram: PersistentPreRunE Logic**

```mermaid
flowchart TD
    Start["Invoke Command"] --> FeatureCheck{"features.InitError()?"}
    FeatureCheck -- "Error" --> Exit["Exit with Error"]
    FeatureCheck -- "Nil" --> SubCheck{"isSubcommandOf('secret')?"}
    SubCheck -- "Yes" --> PassCheck["desktop.CheckHasDockerPass()"]
    SubCheck -- "No" --> ContainerCheck{"DOCKER_MCP_IN_CONTAINER == 1?"}
    PassCheck --> ContainerCheck
    ContainerCheck -- "No" --> ProfileCheck{"Profiles Enabled?"}
    ProfileCheck -- "Yes" --> MigrCheck{"isSubcommandOf('profile/catalog')?"}
    MigrCheck -- "Yes" --> Migration["migrate.MigrateConfig()"]
    MigrCheck -- "No" --> CECheck["docker.RunningInDockerCE()"]
    ProfileCheck -- "No" --> CECheck
    Migration --> CECheck
    CECheck -- "No" --> DesktopGate["desktop.CheckFeatureIsEnabled()"]
    CECheck -- "Yes" --> Execute["Execute Subcommand"]
    DesktopGate --> Execute
```

Sources: [cmd/docker-mcp/commands/root.go:49-90]()

---

## Versioning

The CLI version is managed via the `version` package and exposed through:
- The `version` subcommand: `docker mcp version` [cmd/docker-mcp/commands/root.go:118]().
- The global `--version` or `-v` flags [cmd/docker-mcp/commands/root.go:94]().
- The version template is customized to simply output the version string followed by a newline [cmd/docker-mcp/commands/root.go:93]().

Sources: [cmd/docker-mcp/commands/root.go:91-94]()

---

# Page: Gateway System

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

# Page: Gateway Runtime

# Gateway Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)

</details>



This document describes the runtime behavior of the Docker MCP Gateway server, including initialization, request handling, connection pooling, OAuth provider management, and configuration reloading. For information about configuration loading and feature flags, see [3.2 Configuration System](). For transport protocol details, see [3.3 Transport Mechanisms](). For OAuth authentication flows, see [8.2 OAuth Authorization Flow]().

## Gateway Structure and Initialization

The `Gateway` struct in [pkg/gateway/run.go:57-95]() serves as the central runtime component that orchestrates all gateway operations. It manages MCP server connections, OAuth providers, capability tracking, and client sessions.

**Gateway Initialization Flow**

```mermaid
graph TD
    NewGateway["NewGateway()<br/>pkg/gateway/run.go:97"] --> CheckWorkingSet{WorkingSet specified?}
    
    CheckWorkingSet -->|Yes| CreateWSConfig["NewWorkingSetConfiguration<br/>pkg/gateway/configuration_workingset.go:27"]
    CheckWorkingSet -->|No| CreateFileConfig["FileBasedConfiguration<br/>pkg/gateway/configuration.go:94"]
    
    CreateWSConfig --> InitOptions["Initialize Options<br/>DynamicTools, McpOAuthDcrEnabled"]
    CreateFileConfig --> InitOptions
    
    InitOptions --> InitClientPool["newClientPool()<br/>Connection manager"]
    InitClientPool --> InitMaps["Initialize Maps<br/>oauthProviders<br/>sessionCache<br/>serverCapabilities<br/>toolRegistrations"]
    
    Run["Gateway.Run(ctx)<br/>pkg/gateway/run.go:139"] --> InitTelemetry["telemetry.Init()<br/>OpenTelemetry setup"]
    Run --> InitEmbeddings["Initialize embeddingsClient<br/>If UseEmbeddings enabled"]
    Run --> RecordStart["RecordGatewayStart()<br/>Record transport mode + workingSetID"]
    Run --> StartMetricExport["periodicMetricExport()<br/>Export metrics every 30s"]
    
    Run --> Listen["net.Listen()<br/>Start listening if port != 0"]
    Run --> ReadConfig["configurator.Read(ctx)<br/>Load configuration"]
    
    ReadConfig --> CreateServer["mcp.NewServer()<br/>Create MCP server instance"]
    CreateServer --> ReloadConfig["reloadConfiguration()<br/>Discover capabilities"]
    
    ReloadConfig --> StartOAuth["Start OAuth System<br/>If McpOAuthDcrEnabled && !inContainer"]
    StartOAuth --> NotificationMonitor["NewNotificationMonitor()<br/>Subscribe to SSE events"]
    StartOAuth --> StartProviders["startProvider(serverName)<br/>Per OAuth server"]
    
    ReloadConfig --> StartTransport["Start Transport Server<br/>stdio/sse/streaming"]
```

Sources: [pkg/gateway/run.go:97-131](), [pkg/gateway/run.go:139-230](), [pkg/gateway/run.go:32-95]()

The initialization process follows a strict order to ensure the gateway is ready before accepting client connections. Key aspects:

- **Configuration Mode Selection**: The gateway creates either a `WorkingSetConfiguration` (profile-based) or `FileBasedConfiguration` (file-based) based on whether `config.WorkingSet` is provided [pkg/gateway/run.go:99-115]().
- **Feature Flags**: Options like `DynamicTools`, `McpOAuthDcrEnabled`, and `UseEmbeddings` are checked during initialization [pkg/gateway/run.go:118-127]().
- **Telemetry and Metrics**: Telemetry is initialized immediately in `Run`, and a background goroutine `periodicMetricExport` is started for long-running processes [pkg/gateway/run.go:141-210]().
- **Embeddings Client**: If `UseEmbeddings` is enabled and `OPENAI_API_KEY` is present, a `VectorDBClient` is initialized to support similarity search in `mcp-find` [pkg/gateway/run.go:161-187]().

## Core Gateway Structure

```mermaid
classDiagram
    class Gateway {
        +Options
        -docker docker.Client
        -configurator Configurator
        -configuration Configuration
        -clientPool *clientPool
        -mcpServer *mcp.Server
        -health health.State
        -oauthProviders map[string]*oauth.Provider
        -sessionCache map[*mcp.ServerSession]*ServerSessionCache
        -serverCapabilities map[string]*ServerCapabilities
        -serverAvailableCapabilities map[string]*Capabilities
        -toolRegistrations map[string]ToolRegistration
        -embeddingsClient *embeddings.VectorDBClient
        +Run(ctx) error
        +reloadConfiguration(ctx, config, names, clientConfig) error
        +reloadServerCapabilities(ctx, name, clientConfig) error
        +removeServerConfiguration(ctx, name) error
    }
    
    class ServerCapabilities {
        +ToolNames []string
        +PromptNames []string
        +ResourceURIs []string
        +ResourceTemplateURIs []string
    }
    
    class ServerSessionCache {
        +Roots []*mcp.Root
    }
    
    class ToolRegistration {
        +Tool *mcp.Tool
        +Handler mcp.ToolHandler
    }
    
    Gateway --> ServerCapabilities : "tracks per-server"
    Gateway --> ServerSessionCache : "caches per-session"
    Gateway --> ToolRegistration : "tracks for mcp-exec"
```

Sources: [pkg/gateway/run.go:49-95]()

The `Gateway` maintains several critical maps:
- `oauthProviders`: Maps server names to OAuth provider goroutines for token management [pkg/gateway/run.go:66]().
- `sessionCache`: Caches root information per client session for efficient lookups [pkg/gateway/run.go:71]().
- `serverCapabilities`: Tracks currently registered capabilities per server for surgical reload operations [pkg/gateway/run.go:75]().
- `serverAvailableCapabilities`: Stores full capability information per server (even if not activated) [pkg/gateway/run.go:76]().
- `toolRegistrations`: Maps tool names to their registrations, enabling `mcp-exec` to call any tool in the session [pkg/gateway/run.go:79]().

## Configuration Reload Mechanisms

The gateway supports three levels of configuration reload granularity, enabling efficient updates without full restarts. These reloads can be triggered by file changes, OAuth token refreshes, or dynamic tools like `mcp-add` and `mcp-remove`.

**Reload Granularities**

```mermaid
graph TB
    subgraph "Full Reload"
        FullReload["reloadConfiguration(ctx, config, names, clientConfig)<br/>pkg/gateway/reload.go:18"]
        FullReload --> ClearAll["Clear all serverCapabilities<br/>Remove all registered capabilities"]
        ClearAll --> ListAll["listCapabilities(ctx, names, clientConfig)<br/>Discover all servers"]
        ListAll --> RegisterAll["Register all new capabilities<br/>Track in serverCapabilities map"]
        RegisterAll --> AddDynamic["Add internal tools<br/>If DynamicTools enabled"]
        AddDynamic --> RegisterDynamic["mcp-find, mcp-add, mcp-remove<br/>code-mode, mcp-exec, mcp-config-set"]
    end
    
    subgraph "Server Reload"
        ServerReload["reloadServerCapabilities(ctx, name, clientConfig)<br/>pkg/gateway/reload.go:272"]
        ServerReload --> GetOld["oldCaps = serverCapabilities[name]"]
        ServerReload --> ListNew["listCapabilities(ctx, [name], clientConfig)"]
        ListNew --> UpdateRegistrations["Update toolRegistrations map"]
    end
    
    subgraph "Capability Update"
        CapUpdate["updateServerCapabilities(ctx, name, oldCaps, newCaps)<br/>pkg/gateway/reload.go:323"]
        CapUpdate --> Diff["diffStringSlices(old, new)"]
        Diff --> RemoveOld["RemoveTools/Prompts/Resources"]
        RemoveOld --> AddNew["AddTools/Prompts/Resources"]
    end
```

Sources: [pkg/gateway/reload.go:18-160](), [pkg/gateway/reload.go:272-316](), [pkg/gateway/reload.go:323-423]()

**Internal/Dynamic Tools**

When the `DynamicTools` feature is enabled, the gateway injects several internal tools during `reloadConfiguration` [pkg/gateway/reload.go:83-160]():

- **mcp-find**: Searches the catalog for servers using BM25 or Vector search [pkg/gateway/dynamic_mcps.go:20-47]().
- **mcp-add**: Adds a server from the catalog to the active registry [pkg/gateway/dynamic_mcps.go:49-75]().
- **mcp-remove**: Disables and removes a server [pkg/gateway/dynamic_mcps.go:186-206]().
- **mcp-config-set**: Sets configuration values for a server, validated against its schema [pkg/gateway/dynamic_mcps.go:78-103]().
- **code-mode**: Creates a JavaScript-enabled tool combining multiple MCPs [pkg/gateway/dynamic_mcps.go:153-184]().

**The mcp-add Handler**

The `addServerHandler` [pkg/gateway/mcpadd.go:25-278]() manages the logic for adding servers dynamically:
1. Validates the server exists in the catalog [pkg/gateway/mcpadd.go:59]().
2. Performs a policy check via `policyClient` [pkg/gateway/mcpadd.go:69-89]().
3. Checks for missing secrets or configuration values [pkg/gateway/mcpadd.go:97-173]().
4. If valid, updates the configuration and triggers `reloadServerCapabilities` [pkg/gateway/mcpadd.go:230-244]().

## Client Pool Architecture

The client pool manages connections to MCP servers, implementing connection reuse and lifecycle management.

```mermaid
graph TB
    subgraph "clientPool Structure"
        ClientPool["clientPool<br/>pkg/gateway/client_pool.go"]
        Cache["clients map[string]*pooledClient<br/>Connection cache"]
    end
    
    subgraph "Pool Operations"
        Acquire["AcquireClient(ctx, config)<br/>Get or create connection"]
        Release["ReleaseClient(client)<br/>Return to pool"]
        Close["Close()<br/>Shutdown all connections"]
    end
    
    ClientPool --> Cache
    Acquire --> Cache
    Release --> Cache
```

Sources: [pkg/gateway/run.go:128](), [pkg/gateway/run.go:212]()

The `clientPool` handles the complexities of different transport types (stdio, Docker, SSE) and ensures that connections are properly closed when the gateway shuts down [pkg/gateway/run.go:212]().

## Telemetry and Health Monitoring

The gateway implements comprehensive telemetry and exposes health status.

**Telemetry System**

- **Startup Recording**: Records the transport mode and working set ID on start [pkg/gateway/run.go:201]().
- **Periodic Export**: The `periodicMetricExport` function [pkg/gateway/run.go:364-412]() ensures that metrics are flushed to the provider every 30 seconds (configurable via `DOCKER_MCP_METRICS_INTERVAL`).
- **Tool Telemetry**: Dynamic tools are wrapped with `withToolTelemetry` [pkg/gateway/dynamic_mcps.go:45]() to track usage and performance.

**Health Monitoring**

The gateway maintains a `health.State` [pkg/gateway/run.go:65]() that tracks readiness. The health status is set to healthy only after the initial configuration reload and capability discovery are complete [pkg/gateway/reload.go:150]().

## Session and Root Management

The gateway maintains per-client session state to optimize root discovery.

```mermaid
graph LR
    subgraph "Session Cache"
        SessionMap["sessionCache<br/>map[*mcp.ServerSession]*ServerSessionCache"]
        SessionCache["ServerSessionCache<br/>Roots []*mcp.Root"]
    end
    
    subgraph "Root Discovery"
        ListRoots["ListRoots(ctx, ss)<br/>pkg/gateway/run.go:337"]
        ListRoots --> CallClient["ss.ListRoots(ctx, nil)"]
    end
```

Sources: [pkg/gateway/run.go:32-34](), [pkg/gateway/run.go:322-362]()

The `ServerSessionCache` [pkg/gateway/run.go:32-34]() stores the roots provided by the client. These roots are discovered via `ListRoots` [pkg/gateway/run.go:337-362]() and are used to inform MCP servers about the client's accessible filesystem paths.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [cmd/docker-mcp/commands/client.go](cmd/docker-mcp/commands/client.go)
- [cmd/docker-mcp/commands/config.go](cmd/docker-mcp/commands/config.go)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [cmd/docker-mcp/commands/tools.go](cmd/docker-mcp/commands/tools.go)
- [cmd/docker-mcp/commands/version.go](cmd/docker-mcp/commands/version.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [pkg/catalog_next/list.go](pkg/catalog_next/list.go)
- [pkg/catalog_next/list_test.go](pkg/catalog_next/list_test.go)
- [pkg/gateway/activateprofile.go](pkg/gateway/activateprofile.go)
- [pkg/gateway/configuration.go](pkg/gateway/configuration.go)
- [pkg/gateway/configuration_workingset.go](pkg/gateway/configuration_workingset.go)
- [pkg/gateway/createprofile.go](pkg/gateway/createprofile.go)
- [pkg/gateway/findmcps.go](pkg/gateway/findmcps.go)
- [pkg/gateway/findmcps_test.go](pkg/gateway/findmcps_test.go)
- [pkg/gateway/policy_test.go](pkg/gateway/policy_test.go)
- [pkg/gateway/project/project.go](pkg/gateway/project/project.go)
- [pkg/gateway/project/project_test.go](pkg/gateway/project/project_test.go)

</details>



The Configuration System defines how the gateway loads its list of enabled MCP servers, their per-server configuration, tool allowlists, and secrets. All configuration is funneled into a single `Configuration` value that the gateway uses at runtime.

Two implementations of the `Configurator` interface exist: `FileBasedConfiguration` (reads YAML files) and `WorkingSetConfiguration` (reads from a SQLite database). The gateway selects between them at construction time based on whether a working-set/profile ID was supplied.

Related pages: see page 3.1 (Gateway Runtime), page 3.4 (Dynamic Server Management), page 3.5 (Capabilities Discovery), page 4.1 (Working Set Concepts), page 4.4 (Profile Integration with Gateway).

## The `Configurator` Interface

`Configurator` is the single interface that decouples the gateway from its configuration sources. Two implementations exist: `FileBasedConfiguration` (reads from YAML files) and `WorkingSetConfiguration` (reads from SQLite database).

**Configurator interface signature:**

```mermaid
classDiagram
    class Configurator {
        <<interface>>
        +Read(ctx) (Configuration, chan Configuration, func() error, error)
    }
    
    class FileBasedConfiguration {
        +ServerNames []string
        +CatalogPath []string
        +RegistryPath []string
        +ConfigPath []string
        +ToolsPath []string
        +SecretsPath string
        +Watch bool
        +Read(ctx) (Configuration, chan Configuration, func() error, error)
    }
    
    class WorkingSetConfiguration {
        +config Config
        +ociService oci.Service
        +docker docker.Client
        +Read(ctx) (Configuration, chan Configuration, func() error, error)
    }
    
    Configurator <|.. FileBasedConfiguration
    Configurator <|.. WorkingSetConfiguration
```

The `Read` method returns four values:

| Return value | Type | Purpose |
|---|---|---|
| Initial configuration | `Configuration` | Used immediately at startup in `Gateway.Run()` |
| Update channel | `chan Configuration` | Receives new `Configuration` values when files change (file-based only) |
| Stop function | `func() error` | Closes the watcher; deferred by the gateway |
| Error | `error` | Returned if the initial read fails |

If `Watch` is disabled (or the implementation does not support watching), the channel is non-nil but never receives values.

Sources: [pkg/gateway/configuration.go:25-27](), [pkg/gateway/configuration.go:284-297](), [pkg/gateway/configuration_workingset.go:21-33]()

---

## `Configuration` Struct

`Configuration` is the immutable snapshot passed into the gateway's reload logic via `Gateway.reloadConfiguration()`. All fields are unexported; access is through methods such as `ServerNames()`, `Find(serverName)`, and `DockerImages()`.

**Configuration struct fields:**

| Field | Type | Content |
|---|---|---|
| `serverNames` | `[]string` | Ordered list of enabled server names |
| `servers` | `map[string]catalog.Server` | Full server definitions (image, endpoint, secrets schema, OAuth config, etc.) |
| `config` | `map[string]map[string]any` | Per-server runtime configuration values (e.g., API keys, endpoints) |
| `tools` | `config.ToolsConfig` | Per-server tool allowlists (if specified in `tools.yaml` or profile) |
| `secrets` | `map[string]string` | Secret name → `se://` URI (Secrets Engine format) or literal value map |
| `serverCatalogs` | `map[string]string` | Server name → catalog identifier (used by policy engine) |
| `serverSourceTypeOverrides` | `map[string]string` | Server name → source type string ("image", "remote", "registry") for policy evaluation |
| `workingSet` | `string` | Profile/working-set ID from `--profile` flag, or empty for legacy file-based mode |

**Configuration data flow:**

```mermaid
flowchart LR
    subgraph "Configuration Sources"
        DB["SQLite DB<br/>(~/.docker/mcp/mcp-toolkit.db)"]
        Files["YAML Files<br/>(registry.yaml, config.yaml, etc.)"]
    end
    
    subgraph "Configurator Implementations"
        WSC["WorkingSetConfiguration<br/>.readOnce()"]
        FBC["FileBasedConfiguration<br/>.readOnce()"]
    end
    
    subgraph "Gateway Runtime"
        Cfg["Configuration struct<br/>{serverNames, servers, config, tools, secrets}"]
        Reload["Gateway.reloadConfiguration()"]
        Caps["Gateway.listCapabilities()"]
    end
    
    DB --> WSC
    Files --> FBC
    WSC --> Cfg
    FBC --> Cfg
    Cfg --> Reload
    Reload --> Caps
```

Sources: [pkg/gateway/configuration.go:29-41](), [pkg/gateway/run.go:232-242](), [pkg/gateway/reload.go:18-36]()

---

## Implementation Selection in `NewGateway`

`NewGateway` selects the concrete `Configurator` implementation at construction time based on whether `config.WorkingSet` (the `--profile` flag) is set:

**Configurator selection logic:**

```mermaid
flowchart TD
    A["gateway.NewGateway(config, docker)"] --> B{"config.WorkingSet != \"\"?"}
    B -->|"Yes"| C["configurator = NewWorkingSetConfiguration(<br/>config, oci.NewService(), docker)"]
    B -->|"No"| D["configurator = &FileBasedConfiguration{<br/>ServerNames: config.ServerNames,<br/>CatalogPath: config.CatalogPath,<br/>RegistryPath: config.RegistryPath,<br/>ConfigPath: config.ConfigPath,<br/>...}"]
    C --> E["Gateway{<br/>configurator: configurator,<br/>clientPool: newClientPool(...),<br/>...}"]
    D --> E
    E --> F["gateway.Run(ctx)"]
    F --> G["configuration, updates, stop, err = <br/>g.configurator.Read(ctx)"]
    G --> H["g.configuration = configuration"]
    H --> I["g.reloadConfiguration(ctx, configuration, nil, nil)"]
```

The gateway stores the selected `Configurator` in the `g.configurator` field and calls its `Read()` method during `Run()` to obtain the initial configuration and optional update channel.

Sources: [pkg/gateway/run.go:97-131](), [pkg/gateway/run.go:236-242]()

---

## `FileBasedConfiguration`

`FileBasedConfiguration` loads configuration from YAML files on disk. It supports multiple paths for each file type — they are merged in order, with later entries overwriting earlier ones on key collision.

**FileBasedConfiguration fields:**

| Field | Type | Description |
|---|---|---|
| `ServerNames` | `[]string` | Explicit server list; overrides `RegistryPath` when set |
| `RegistryPath` | `[]string` | Paths to `registry.yaml` files |
| `CatalogPath` | `[]string` | Paths to catalog YAML files or remote URLs |
| `ConfigPath` | `[]string` | Paths to `config.yaml` files |
| `ToolsPath` | `[]string` | Paths to `tools.yaml` files |
| `SecretsPath` | `string` | Colon-separated list of secret sources (`docker-desktop`, file paths) |
| `OciRef` | `[]string` | OCI artifact references containing server definitions |
| `MCPRegistryServers` | `[]catalog.Server` | Server objects fetched from MCP registry endpoints |
| `Watch` | `bool` | Enable `fsnotify` file watching |
| `McpOAuthDcrEnabled` | `bool` | Used to select catalog URL version |

Sources: [pkg/gateway/configuration.go:284-297]()

### `readOnce()` Pipeline

The `FileBasedConfiguration.readOnce()` method assembles the `Configuration` value in a fixed sequence:

**FileBasedConfiguration.readOnce() pipeline:**

```mermaid
flowchart TD
    A["FileBasedConfiguration.readOnce(ctx)"] --> B{"len(c.ServerNames) > 0?"}
    B -->|"Yes"| C["serverNames = c.ServerNames"]
    B -->|"No"| D["c.readRegistry(ctx)<br/>Parse RegistryPath YAML files"]
    D --> E["Extract enabled server names<br/>from registry.yaml entries"]
    E --> C
    C --> F["servers = oci.SelfContainedCatalog()<br/>Resolve docker.io/ self-contained refs"]
    F --> G["c.readCatalog(ctx)<br/>Parse CatalogPath files via catalog.ReadOne()"]
    G --> H["Merge catalog servers into servers map"]
    H --> I["c.readServersFromOci(ctx)<br/>Fetch server defs from OCI artifact refs"]
    I --> J["Merge c.MCPRegistryServers<br/>into servers map"]
    J --> K["cfg = c.readConfig(ctx)<br/>Parse ConfigPath files via config.ParseConfig()"]
    K --> L["toolsConfig = c.readToolsConfig(ctx)<br/>Parse ToolsPath files via config.ParseToolsConfig()"]
    L --> M{"c.SecretsPath == 'docker-desktop'<br/>or starts with 'docker-desktop:'?"}
    M -->|"Yes"| N["secrets = BuildSecretsURIs(ctx, configs)<br/>Build se:// URIs from Docker Desktop Secrets Engine"]
    M -->|"No"| O["secrets = c.readSecretsFromFile(ctx)<br/>Parse .env file"]
    N --> P["Return Configuration{<br/>serverNames: serverNames,<br/>servers: servers,<br/>config: cfg,<br/>tools: toolsConfig,<br/>secrets: secrets,<br/>serverCatalogs: serverCatalogs,<br/>serverSourceTypeOverrides: serverSourceTypeOverrides<br/>}"]
    O --> P
```

**Merge rules:**
- When merging multiple `RegistryPath` files, later files overwrite earlier server definitions (logged as warning).
- `CatalogPath` entries are merged similarly; later catalogs override earlier ones for same server names.
- `ConfigPath` and `ToolsPath` follow the same override pattern.

Sources: [pkg/gateway/configuration.go:405-584](), [pkg/gateway/configuration.go:586-651](), [pkg/gateway/configuration.go:653-723]()

### Watch Mode

When `Watch: true`, `Read()` sets up an `fsnotify.NewWatcher()` to monitor the resolved file paths. A background goroutine sends a new `Configuration` value on the updates channel after a **300 ms debounce** period.

**Watch mode file monitoring:**

```mermaid
flowchart LR
    subgraph "Watched paths"
        R["registryPaths (from RegistryPath)"]
        C["configPaths (from ConfigPath)"]
        T["toolsPaths (from ToolsPath)"]
    end
    R --> W["fsnotify.Watcher"]
    C --> W
    T --> W
    W -->|"event received"| D["300ms debounce"]
    D --> RO["readOnce(ctx)"]
    RO -->|"new Configuration"| CH["updates chan Configuration"]
    CH --> GW["Gateway.Run() goroutine → reloadConfiguration()"]
```

Files that do not exist yet are silently skipped during `watcher.Add()` (`os.IsNotExist` is tolerated).

Sources: [pkg/gateway/configuration.go:299-403]()

---

## `WorkingSetConfiguration`

`WorkingSetConfiguration` reads configuration from the SQLite database (`~/.docker/mcp/mcp-toolkit.db`) rather than YAML files. It is selected when the gateway is started with a `--profile` flag.

**WorkingSetConfiguration fields:**

| Field | Type | Purpose |
|---|---|---|
| `config` | `Config` | Holds `WorkingSet` (profile ID) and `DynamicTools` flag |
| `ociService` | `oci.Service` | Used to resolve OCI snapshot references |
| `docker` | `docker.Client` | Passed through to migration logic |

Sources: [pkg/gateway/configuration_workingset.go:21-33]()

### `readOnce()` Pipeline

**WorkingSetConfiguration.readOnce() pipeline:**

```mermaid
flowchart TD
    A["WorkingSetConfiguration.Read(ctx)"] --> B["dao = db.New()<br/>Open ~/.docker/mcp/mcp-toolkit.db"]
    B --> C["migrate.MigrateConfig(ctx, c.docker, dao)<br/>Migrate legacy files to database"]
    C --> D["configuration = c.readOnce(ctx, dao)"]
    D --> E["dao.GetWorkingSet(ctx, c.config.WorkingSet)"]
    E --> F{"err == sql.ErrNoRows &&<br/>WorkingSet == 'default'?"}
    F -->|"Yes"| G["c.emptyConfiguration(ctx, dao)<br/>Return empty serverNames + catalog servers"]
    F -->|"No"| H["workingSet = workingset.NewFromDb(dbWorkingSet)<br/>Deserialize working set from DB"]
    H --> I["workingSet.EnsureSnapshotsResolved(ctx, c.ociService)<br/>Pull OCI snapshots if needed"]
    I --> J{"c.config.DynamicTools?"}
    J -->|"Yes"| K["allCatalogServers, catalogRefs = <br/>c.readAllCatalogServers(ctx, dao)"]
    J -->|"No"| L["allCatalogServers = {}<br/>Skip catalog loading"]
    K --> M["Build Configuration:<br/>- serverNames from workingSet.Servers<br/>- servers from workingSet snapshots + catalogs<br/>- config from workingSet.Server.Config<br/>- tools from workingSet.Server.Tools<br/>- secrets via BuildSecretsURIs()"]
    L --> M
    G --> M
    M --> N["Return Configuration,<br/>stubbed updates channel,<br/>nil stop func"]
```

**Key behaviors:**
- The `updates` channel is created but never written to (database watching not yet implemented).
- If `config.WorkingSet` doesn't exist and isn't `"default"`, `Read` returns an error.
- For the `"default"` profile, non-existence produces an empty configuration with catalog servers available.
- Server configs are taken from `workingset.Server.Config`; tool allowlists from `workingset.Server.Tools`.
- When `DynamicTools` is enabled, all catalogs are loaded via `dao.ListCatalogs()` so `mcp-find`/`mcp-add` can discover catalog entries not yet in the working set.
- Secrets are built using `BuildSecretsURIs()` with optional namespace prefixes (currently disabled).

Sources: [pkg/gateway/configuration_workingset.go:35-53](), [pkg/gateway/configuration_workingset.go:55-152](), [pkg/gateway/configuration_workingset.go:154-178](), [pkg/gateway/configuration_workingset.go:180-207]()

---

## Configuration Update Flow in `Gateway.Run()`

After the initial `configurator.Read()`, the gateway's `Run()` method starts a goroutine to consume configuration updates from the channel returned by `Read()`. This enables dynamic reconfiguration without restarting the gateway.

**Configuration lifecycle in Gateway.Run():**

```mermaid
sequenceDiagram
    participant Run as "Gateway.Run()"
    participant Cfg as "Configurator.Read()"
    participant Policy as "g.filterByPolicy()"
    participant Reload as "g.reloadConfiguration()"
    participant Pool as "g.clientPool"

    Run->>Cfg: "Read(ctx)"
    Cfg-->>Run: "Configuration, configurationUpdates, stopConfigWatcher, err"
    Run->>Run: "g.configuration = configuration"
    Run->>Policy: "filterByPolicy(ctx, &configuration)"
    Note over Policy: "Remove servers/tools blocked by policy"
    Run->>Reload: "reloadConfiguration(ctx, configuration, nil, nil)"
    Reload->>Pool: "Connect to servers, list capabilities"
    Note over Run: "Start goroutine: select on configurationUpdates"
    
    loop "File changes (FileBasedConfiguration only)"
        Cfg-->>Run: "new Configuration via configurationUpdates channel"
        Run->>Policy: "filterByPolicy(ctx, &configuration)"
        Run->>Run: "pullAndVerify(ctx, configuration)"
        Run->>Reload: "reloadConfiguration(ctx, configuration, nil, nil)"
        Reload->>Pool: "Update server connections"
    end
```

**Policy filtering:** The `g.filterByPolicy()` step calls `configuration.FilterByPolicy(ctx, g.policyClient)` to remove servers and tools that are denied by the Docker Desktop policy engine. This ensures policy enforcement applies to both the initial load and every subsequent reload.

**Update debouncing:** File-based configuration uses a 300ms debounce timer in the watch goroutine to avoid excessive reloads from rapid file changes.

Sources: [pkg/gateway/run.go:236-242](), [pkg/gateway/run.go:133-137](), [pkg/gateway/run.go:380-407](), [pkg/gateway/reload.go:18-255]()

## Three-Tier Catalog Priority System

The configuration system uses a three-tier priority system for catalog path resolution, ensuring that more specific configurations override general ones while maintaining predictable behavior.

### Catalog Priority Tiers

The catalog resolution system uses three priority tiers to merge catalog sources:

| Priority | Tier Name | Source | Function |
|----------|-----------|--------|----------|
| 1 (Lowest) | Default Paths | `options.CatalogPath` | Set during initialization based on `DOCKER_MCP_IN_CONTAINER` environment variable |
| 2 (Medium) | Configured Catalogs | `getConfiguredCatalogPaths()` | Reads `~/.docker/mcp/catalog-config.yaml` for imported/managed catalogs |
| 3 (Highest) | Additional Catalogs | `--additional-catalog` flag | CLI-specified catalogs (highest precedence) |

**Priority rules:**
- Duplicates are removed while preserving first occurrence (maintains precedence).
- If default path is a single Docker catalog URL/filename, configured catalogs are skipped to avoid redundancy.
- Later tiers can add new catalogs but cannot override earlier ones (deduplication preserves first occurrence).

### Path Resolution Process

**Catalog path resolution in gateway command:**

```mermaid
flowchart TD
    Start["gatewayCommand.RunE"] --> GetDefault["defaultPaths = options.CatalogPath<br/>(e.g., ['docker-mcp.yaml'])"]
    
    GetDefault --> ConvertNames["defaultPaths = convertCatalogNamesToPaths(defaultPaths)<br/>Convert catalog names to .yaml paths"]
    
    ConvertNames --> CheckDefault{"len(defaultPaths) == 1 &&<br/>(defaultPaths[0] == DockerCatalogURLV2 ||<br/>defaultPaths[0] == DockerCatalogURLV3 ||<br/>defaultPaths[0] == 'docker-mcp.yaml')?"}
    CheckDefault -->|Yes| GetConfigured["configuredPaths = getConfiguredCatalogPaths()<br/>Read ~/.docker/mcp/catalog-config.yaml"]
    CheckDefault -->|No| SkipConfigured["configuredPaths = []<br/>Skip configured catalogs"]
    
    GetConfigured --> BuildPaths
    SkipConfigured --> BuildPaths
    
    BuildPaths["catalogPaths = buildUniqueCatalogPaths(<br/>defaultPaths,<br/>configuredPaths,<br/>additionalCatalogs)"]
    
    BuildPaths --> DedupeLoop["Deduplication Loop:<br/>seen = make(map[string]bool)<br/>result = []string{}"]
    
    subgraph "Precedence Order"
        DedupeLoop --> Add1["1. addUnique(defaultPaths)"]
        Add1 --> Add2["2. addUnique(configuredPaths)"]
        Add2 --> Add3["3. addUnique(additionalCatalogs)"]
    end
    
    Add3 --> Result["options.CatalogPath = catalogPaths<br/>(unique list preserving precedence)"]
```

### Catalog Name to Path Conversion

The `convertCatalogNamesToPaths()` function handles three path types:

1. **File paths**: Already contain `.yaml` or start with `/`, `./`, `../` - returned as-is
2. **Catalog names**: Matched against configured catalogs, converted to `catalogName.yaml`
3. **Unrecognized**: Kept as-is for downstream processing

```mermaid
flowchart LR
    Input["Catalog path input"] --> Check1{"Contains .yaml<br/>or is absolute/relative?"}
    Check1 -->|Yes| Return1["Return as-is"]
    Check1 -->|No| Check2{"In configured<br/>catalogs?"}
    Check2 -->|Yes| Convert["Append .yaml"]
    Check2 -->|No| Return2["Return as-is"]
    
    Return1 --> Output
    Convert --> Output
    Return2 --> Output
    
    Output["Path result"]
```

### Configured Catalogs Discovery

The `getConfiguredCatalogPaths()` function reads the catalog management configuration to discover user-imported catalogs:

1. Read catalog configuration via `catalog.ReadConfig()`
2. Extract catalog names (skip `DockerCatalogName` as it's handled separately)
3. Convert each name to `catalogName.yaml` format
4. Return as list of paths

Sources: [cmd/docker-mcp/commands/gateway.go:126-134](), [cmd/docker-mcp/commands/gateway.go:229-247](), [cmd/docker-mcp/commands/gateway.go:249-275](), [cmd/docker-mcp/commands/gateway.go:277-302]()

## Environment-Based Profiles

The configuration system detects the runtime environment and applies appropriate default configurations for different deployment scenarios.

### Profile Selection

Environment detection is based on the `DOCKER_MCP_IN_CONTAINER` environment variable in `gatewayCommand`:

**Environment-based configuration defaults:**

```mermaid
flowchart TD
    Start["gatewayCommand initialization"] --> CheckEnv{"os.Getenv('DOCKER_MCP_IN_CONTAINER')<br/>== '1'?"}
    
    CheckEnv -->|Yes| ContainerProfile["Apply Container Profile<br/>options = gateway.Config{}"]
    CheckEnv -->|No| HostProfile["Apply Host Profile<br/>options = gateway.Config{}"]
    
    subgraph "Container Profile (DinD mode)"
        ContainerProfile --> CP1["SecretsPath: 'docker-desktop:/run/secrets/mcp_secret:/.env'"]
        CP1 --> CP2["Options.Cpus: 1"]
        CP2 --> CP3["Options.Memory: '2Gb'"]
        CP3 --> CP4["Options.Transport: 'stdio'"]
        CP4 --> CP5["Options.LogCalls: true"]
        CP5 --> CP6["Options.BlockSecrets: true"]
        CP6 --> CP7["Options.Verbose: true"]
        CP7 --> CP8["CatalogPath will be set later<br/>based on McpOAuthDcrEnabled"]
    end
    
    subgraph "Host Profile (Docker Desktop)"
        HostProfile --> HP1["SecretsPath: 'docker-desktop'"]
        HP1 --> HP2["Options.Cpus: 1"]
        HP2 --> HP3["Options.Memory: '2Gb'"]
        HP3 --> HP4["Options.Transport: 'stdio'"]
        HP4 --> HP5["Options.LogCalls: true"]
        HP5 --> HP6["Options.BlockSecrets: true"]
        HP6 --> HP7["Options.Watch: true"]
        HP7 --> HP8["Options.Verbose: false"]
    end
    
    CP8 --> CheckProfiles{"features.IsProfilesFeatureEnabled()?"}
    HP8 --> CheckProfiles
    
    CheckProfiles -->|No| Legacy["setLegacyDefaults(&options)<br/>Set CatalogPath, RegistryPath, ConfigPath, ToolsPath"]
    CheckProfiles -->|Yes| Modern["Wait for flag processing<br/>to set profile defaults"]
    
    Legacy --> Result["options gateway.Config"]
    Modern --> Result
```

### Profile Comparison

| Configuration Field | Container Profile | Host Profile |
|--------------------|-------------------|--------------|
| `CatalogPath` | `[catalog.DockerCatalogURLV2]` | `[catalog.DockerCatalogFilename]` |
| `RegistryPath` | `[]` (empty) | `["registry.yaml"]` |
| `ConfigPath` | `[]` (empty) | `["config.yaml"]` |
| `ToolsPath` | `[]` (empty) | `["tools.yaml"]` |
| `SecretsPath` | `"docker-desktop:/run/secrets/mcp_secret:/.env"` | `"docker-desktop"` |
| `Watch` | `false` | `true` |
| `Verbose` | `true` | `false` |
| `Transport` | `"stdio"` | `"stdio"` |
| `Cpus` | `1` | `1` |
| `Memory` | `"2Gb"` | `"2Gb"` |
| `LogCalls` | `true` | `true` |
| `BlockSecrets` | `true` | `true` |

### Profile Rationale

**Container Profile** assumes:
- Running inside a Docker container (likely as part of Docker Compose deployment)
- Catalog fetched from remote URL (Docker Hub)
- Secrets mounted at `/run/secrets/mcp_secret` or in `/.env`
- No file watching needed (immutable configuration)
- Verbose logging for debugging containerized deployments

**Host Profile** assumes:
- Running on developer's machine via Docker Desktop
- Local catalog files in `~/.docker/mcp/`
- File watching for development workflow
- Access to Docker Desktop's secrets API
- Less verbose output for cleaner CLI experience

Sources: [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/gateway.go:364-383]()

## Feature Flags

The configuration system integrates with Docker Desktop's feature flag mechanism to enable experimental capabilities. Feature flags are checked during gateway initialization and affect configuration behavior.

### Feature Flag Detection

**Feature flag resolution in gatewayCommand.RunE:**

```mermaid
flowchart TD
    Start["gatewayCommand.RunE"] --> Check1["options.OAuthInterceptorEnabled = <br/>isOAuthInterceptorFeatureEnabled(dockerCli)"]
    Check1 --> Check2["options.McpOAuthDcrEnabled = <br/>isMcpOAuthDcrFeatureEnabled(dockerCli)"]
    Check2 --> Check3["options.DynamicTools = <br/>isDynamicToolsFeatureEnabled(dockerCli)"]
    Check3 --> Check4["options.ToolNamePrefix = <br/>isToolNamePrefixFeatureEnabled(dockerCli)"]
    Check4 --> Check5["options.UseEmbeddings = <br/>isUseEmbeddingsFeatureEnabled(dockerCli)"]
    Check5 --> Check6["options.UseProfiles = <br/>features.IsProfilesFeatureEnabled()"]
    
    subgraph "Feature Detection Pattern"
        ReadConfig["configFile = dockerCli.ConfigFile()"]
        CheckExists{"configFile == nil ||<br/>configFile.Features == nil?"}
        ReadConfig --> CheckExists
        CheckExists -->|Yes| ReturnDefault["return default value<br/>(true for mcp-oauth-dcr, dynamic-tools;<br/>false for others)"]
        CheckExists -->|No| LookupKey["value, exists = <br/>configFile.Features[featureName]"]
        LookupKey --> CheckValue{"value == 'enabled'?"}
        CheckValue -->|Yes| ReturnTrue["return true"]
        CheckValue -->|No| ReturnFalse["return false"]
    end
    
    Check6 --> CatalogURLUpdate{"len(options.CatalogPath) == 1 &&<br/>(options.CatalogPath[0] == DockerCatalogURLV2 ||<br/>options.CatalogPath[0] == DockerCatalogURLV3)?"}
    CatalogURLUpdate -->|Yes| UpdateCatalog["options.CatalogPath[0] = <br/>catalog.GetDockerCatalogURL(options.McpOAuthDcrEnabled)"]
    CatalogURLUpdate -->|No| Continue["Continue initialization"]
    
    UpdateCatalog --> Continue
    Continue --> DisableDynamic{"len(options.ServerNames) > 0 &&<br/>!enableAllServers &&<br/>options.DynamicTools?"}
    DisableDynamic -->|Yes| Disable["options.DynamicTools = false<br/>Log: 'dynamic-tools disabled when using --servers flag'"]
    DisableDynamic -->|No| CreateGateway["gateway.NewGateway(options, docker)"]
    Disable --> CreateGateway
```

### Feature Flag Effects

| Feature Flag | Configuration Field | Effect When Enabled |
|-------------|---------------------|---------------------|
| `oauth-interceptor` | `options.OAuthInterceptorEnabled` | Enables OAuth request interception for token injection |
| `mcp-oauth-dcr` | `options.McpOAuthDcrEnabled` | Switches catalog URL to v3 (with OAuth/DCR support) |
| `dynamic-tools` | `options.DynamicTools` | Enables `mcp-find`, `mcp-add`, `mcp-remove` tools |
| `profiles` | `options.UseProfiles` | Enables profile management and `--profile` flag support |
| `tool-name-prefix` | `options.ToolNamePrefix` | Prefixes tool names with server name to avoid conflicts |

### Catalog URL Selection

The `mcp-oauth-dcr` flag determines which catalog version to use:

```mermaid
flowchart LR
    Check{"McpOAuthDcrEnabled?"}
    Check -->|true| V3["DockerCatalogURLV3<br/>github.com/.../catalog-v3.yaml"]
    Check -->|false| V2["DockerCatalogURLV2<br/>github.com/.../catalog-v2.yaml"]
    
    V3 --> Features3["Includes OAuth metadata<br/>DCR support<br/>Enhanced server definitions"]
    V2 --> Features2["Basic server definitions<br/>No OAuth metadata"]
```

The catalog URL is updated if the current path is one of the default Docker catalog URLs:

```go
if options.CatalogPath[0] == catalog.DockerCatalogURLV2 || 
   options.CatalogPath[0] == catalog.DockerCatalogURLV3 {
    options.CatalogPath[0] = catalog.GetDockerCatalogURL(options.McpOAuthDcrEnabled)
}
```

Sources: [cmd/docker-mcp/commands/gateway.go:91-107](), [cmd/docker-mcp/commands/gateway.go:109-111](), [cmd/docker-mcp/commands/gateway.go:171-181](), [cmd/docker-mcp/commands/feature.go:42-46](), [cmd/docker-mcp/commands/feature.go:156-160]()

## Project-Specific Profiles (`profiles.json`)

The gateway supports loading and activating profiles from a `profiles.json` file located in the current working directory. This is particularly useful for AI clients like Claude Code that operate within specific project directories.

### Project Profile Lifecycle

When an AI client (e.g., `claude-code`) connects, the gateway checks for a local `profiles.json`.

```mermaid
sequenceDiagram
    participant Client as AI Client (Claude Code)
    participant GW as Gateway
    participant Proj as project.LoadProfiles()
    participant Act as g.ActivateProfile()

    Client->>GW: Initialize (mcp.InitializeRequest)
    GW->>Proj: Check for profiles.json in CWD
    Proj-->>GW: ProfilesConfig (map[string]WorkingSet)
    loop for each Profile
        GW->>Act: ActivateProfile(ctx, ws)
        Act->>Act: Resolve Snapshots
        Act->>Act: Validate Config/Secrets
        Act->>GW: Merge servers into runtime config
    end
    GW-->>Client: Response (Capabilities)
```

### Profile Persistence

The `project.SaveProfile` function uses an atomic write pattern to update the project-specific `profiles.json`:
1. Marshal the `ProfilesConfig` to JSON.
2. Write to a temporary file (`profiles.json.tmp`).
3. Rename the temporary file to `profiles.json` (atomic on POSIX).

This ensures that concurrent writes or process interruptions do not result in data loss.

Sources: [pkg/gateway/project/project.go:26-67](), [pkg/gateway/project/project.go:71-131](), [pkg/gateway/activateprofile.go:28-40](), [pkg/gateway/activateprofile.go:97-126]()

## Configuration Backup and Restore

The gateway configuration system supports comprehensive backup and restore operations that preserve all configuration state.

### Backup Components

The backup system captures the complete configuration state across multiple components:

```mermaid
graph TB
    subgraph "Backup Sources"
        ConfigContent["config.ReadConfig()"]
        RegistryContent["config.ReadRegistry()"]
        CatalogContent["config.ReadCatalog()"]
        ToolsContent["config.ReadTools()"]
        CatalogFiles["Individual Catalog Files"]
        SecretsData["Docker Desktop Secrets"]
        PolicyData["Security Policy"]
    end
    
    subgraph "Backup Structure"
        BackupType["backup.Backup"]
        ConfigField["Config string"]
        RegistryField["Registry string"]
        CatalogField["Catalog string"]
        CatalogFilesField["CatalogFiles map[string]string"]
        ToolsField["Tools string"]
        SecretsField["Secrets []desktop.Secret"]
        PolicyField["Policy string"]
    end
    
    ConfigContent --> ConfigField
    RegistryContent --> RegistryField
    CatalogContent --> CatalogField
    ToolsContent --> ToolsField
    CatalogFiles --> CatalogFilesField
    SecretsData --> SecretsField
    PolicyData --> PolicyField
    
    ConfigField --> BackupType
    RegistryField --> BackupType
    CatalogField --> BackupType
    CatalogFilesField --> BackupType
    ToolsField --> BackupType
    SecretsField --> BackupType
    PolicyField --> BackupType
```

Sources: [cmd/docker-mcp/backup/dump.go:13-88](), [cmd/docker-mcp/backup/types.go:5-13]()

### Restore Process

The restore operation reverses the backup process while handling cleanup of obsolete configurations:

1. **Configuration Files**: Restore core configuration files (`config.yaml`, `registry.yaml`, `tools.yaml`)
2. **Catalog Management**: Restore catalog files and remove obsolete catalogs
3. **Secrets Management**: Restore secrets and remove obsolete secrets from Docker Desktop
4. **Policy Restoration**: Restore security policy configuration

Sources: [cmd/docker-mcp/backup/restore.go:12-85]()

---

# Page: Transport Mechanisms

# Transport Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [examples/remote_mcp/catalog.yaml](examples/remote_mcp/catalog.yaml)
- [pkg/gateway/auth.go](pkg/gateway/auth.go)
- [pkg/gateway/auth_integration_test.go](pkg/gateway/auth_integration_test.go)
- [pkg/gateway/auth_test.go](pkg/gateway/auth_test.go)
- [pkg/gateway/transport.go](pkg/gateway/transport.go)
- [pkg/gateway/transport_test.go](pkg/gateway/transport_test.go)

</details>



## Purpose and Scope

This document describes the three transport mechanisms used by the Docker MCP Gateway to communicate with AI clients: STDIO, SSE (Server-Sent Events), and Streaming HTTP. It covers the transport layer architecture, implementation details in `pkg/gateway/transport.go`, security handlers, and authentication middleware.

For information about the overall Gateway runtime and initialization, see [Gateway Runtime](3.1). For details about client integration and configuration, see [Client Integration](7).

---

## Transport Architecture

The Gateway supports three distinct transport modes. The transport layer abstracts the underlying communication mechanism, allowing the Gateway to use the same protocol logic regardless of how messages are transmitted.

### Core Transport Components

```mermaid
graph TB
    subgraph "Gateway Entity (pkg/gateway)"
        G["Gateway struct"]
        G -- "runs" --> MCP["mcp.Server"]
    end

    subgraph "Transport Implementations"
        Stdio["startStdioServer"]
        SSE["startSseServer"]
        Stream["startStreamingServer"]
    end

    G --> Stdio
    G --> SSE
    G --> Stream

    Stdio -->|"mcp.StdioTransport"| MCP
    SSE -->|"mcp.NewSSEHandler"| MCP
    Stream -->|"mcp.NewStreamableHTTPHandler"| MCP
```

Sources: [pkg/gateway/transport.go:16-19](), [pkg/gateway/transport.go:21-44](), [pkg/gateway/transport.go:46-70]()

| Transport Mode | Function | Protocol Wrapper | Endpoint |
|---------------|----------|------------------|----------|
| **STDIO** | `startStdioServer` | `mcp.StdioTransport` | Stdin/Stdout |
| **SSE** | `startSseServer` | `mcp.NewSSEHandler` | `/sse` |
| **Streaming** | `startStreamingServer` | `mcp.NewStreamableHTTPHandler` | `/mcp` |

Sources: [pkg/gateway/transport.go:16-70]()

---

## STDIO Transport

STDIO transport uses standard input and output streams for bidirectional communication. This is the default transport mode, typically used when the Gateway is launched as a subprocess by a desktop AI client (e.g., Claude Desktop).

### Implementation
The `startStdioServer` function initializes a `mcp.StdioTransport` and binds it to the Gateway's `mcpServer` instance.

```go
func (g *Gateway) startStdioServer(ctx context.Context, _ io.Reader, _ io.Writer) error {
	transport := &mcp.StdioTransport{}
	return g.mcpServer.Run(ctx, transport)
}
```

Sources: [pkg/gateway/transport.go:16-19]()

---

## SSE Transport

SSE (Server-Sent Events) transport allows the Gateway to serve MCP requests over HTTP. It uses a persistent GET request for server-to-client events and standard POST requests for client-to-server messages.

### SSE Handler Setup
The `startSseServer` function configures an `http.ServeMux` with several specialized handlers:
- `/health`: Managed by `healthHandler` [pkg/gateway/transport.go:23]().
- `/sse`: Managed by `mcp.NewSSEHandler` wrapped in an `originSecurityHandler` [pkg/gateway/transport.go:25-28]().
- `/`: Redirects to `/sse` via `redirectHandler` [pkg/gateway/transport.go:24]().

### Security Layers
The SSE server applies defense-in-depth:
1. **Origin Validation**: `originSecurityHandler` prevents DNS rebinding by ensuring the `Origin` header (if present) is a loopback address [pkg/gateway/transport.go:109-125]().
2. **Authentication**: If `g.authToken` is configured, `authenticationMiddleware` enforces Bearer token validation [pkg/gateway/transport.go:32-34]().

Sources: [pkg/gateway/transport.go:21-44](), [pkg/gateway/transport.go:109-125]()

---

## Streaming HTTP Transport

Streaming HTTP transport uses long-lived HTTP POST requests to stream JSON-RPC messages. This is preferred for modern web-based AI clients.

### Streaming Handler Setup
Similar to the SSE server, `startStreamingServer` initializes a `mcp.NewStreamableHTTPHandler` [pkg/gateway/transport.go:50-52](). It serves the MCP protocol on the `/mcp` endpoint [pkg/gateway/transport.go:53]().

### Request Flow and Security

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Middleware as "authenticationMiddleware"
    participant Origin as "originSecurityHandler"
    participant Handler as "mcp.NewStreamableHTTPHandler"

    Client->>Middleware: POST /mcp (Auth Header)
    Note over Middleware: Validates g.authToken
    Middleware->>Origin: Forward Request
    Note over Origin: Validates isAllowedOrigin()
    Origin->>Handler: Forward Request
    Handler-->>Client: 200 OK (Streaming Body)
```

Sources: [pkg/gateway/transport.go:46-70](), [pkg/gateway/transport.go:109-125](), [pkg/gateway/auth.go:53-87]()

---

## Security and Authentication

### Origin Security
To prevent malicious websites from accessing the local Gateway via the browser (DNS rebinding), the `isAllowedOrigin` function strictly limits the `Origin` header to:
- `localhost`
- `127.0.0.1`
- `::1` (IPv6)

Sources: [pkg/gateway/transport.go:88-106]()

### Bearer Authentication
The `authenticationMiddleware` protects the SSE and Streaming endpoints. 

- **Exclusion**: The `/health` endpoint is explicitly excluded from authentication to allow load balancer or orchestrator checks [pkg/gateway/auth.go:56-59]().
- **Validation**: It extracts the token from the `Authorization: Bearer <token>` header and performs a constant-time comparison using `subtle.ConstantTimeCompare` to prevent timing attacks [pkg/gateway/auth.go:64-75]().
- **Token Generation**: Tokens are either retrieved from the `MCP_GATEWAY_AUTH_TOKEN` environment variable or generated as a random 50-character string using `tokenCharset` (`abcdefghijklmnopqrstuvwxyz0123456789`) [pkg/gateway/auth.go:12-47]().

Sources: [pkg/gateway/auth.go:12-87](), [pkg/gateway/transport.go:32-34]()

### Health Checks
The `healthHandler` returns `HTTP 200 OK` if the internal `health.State` is healthy, otherwise it returns `HTTP 503 Service Unavailable` [pkg/gateway/transport.go:78-86]().

---

## Comparison of Transport Modes

| Feature | STDIO | SSE | Streaming HTTP |
|---------|-------|-----|----------------|
| **Protocol** | Pipe (Stdin/Stdout) | HTTP (GET/POST) | HTTP (POST) |
| **Authentication** | None (Process Local) | Bearer Token | Bearer Token |
| **Security** | OS Permissions | Origin Check + Auth | Origin Check + Auth |
| **Path** | N/A | `/sse` | `/mcp` |
| **State** | Single Session | Session-based | Session-based |

Sources: [pkg/gateway/transport.go:16-70](), [pkg/gateway/auth.go:53-87]()

---

# Page: Dynamic Server Management

# Dynamic Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/registry.go](cmd/docker-mcp/commands/registry.go)
- [docs/feature-specs/dynamic_servers.md](docs/feature-specs/dynamic_servers.md)
- [examples/cagent/agent.yaml](examples/cagent/agent.yaml)
- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/dynamic_mcps_test.go](pkg/gateway/dynamic_mcps_test.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)
- [shell.nix](shell.nix)

</details>



## Overview

Dynamic Server Management enables runtime manipulation of MCP servers through internal tools exposed when the `dynamic-tools` feature flag is enabled. AI clients can discover, add, remove, and configure servers without gateway restarts.

Core implementations:
- Tool definitions: [pkg/gateway/dynamic_mcps.go:1-278]()
- Add/remove handlers: [pkg/gateway/mcpadd.go:25-373]()
- Profile tools: [pkg/gateway/dynamic_mcps.go:105-151]()
- Registration and reload: [pkg/gateway/reload.go:18-160]()

For capabilities discovery internals, see page 3.5. For configuration system details, see page 3.2.

Sources: [docs/feature-specs/dynamic_servers.md:1-6](), [pkg/gateway/dynamic_mcps.go:1-18]()

## Architecture and Data Flow

### Dynamic Tools: Tool Definitions to Handlers

**Tool creation** (definitions only) lives in `dynamic_mcps.go`. **Handlers** (business logic) are split across multiple files. The `reloadConfiguration()` call in `reload.go` wires them into the live `mcp.Server`.

Title: Dynamic Tool Architecture
```mermaid
graph TB
    subgraph "pkg/gateway/dynamic_mcps.go"
        createFind["createMcpFindTool()"]
        createAdd["createMcpAddTool()"]
        createRemove["createMcpRemoveTool()"]
        createConfig["createMcpConfigSetTool()"]
        createCode["createCodeModeTool()"]
        createExec["createMcpExecTool()"]
        createCreateProfile["createMcpCreateProfileTool()"]
        createActivateProfile["createMcpActivateProfileTool()"]
        telemetry["withToolTelemetry()"]
    end

    subgraph "Handler Logic"
        addHandler["addServerHandler() [mcpadd.go]"]
        removeHandler["removeServerHandler() [mcpadd.go]"]
        configHandler["configSetHandler() [dynamic_mcps.go]"]
        createProfileHandler["createProfileHandler() [dynamic_mcps.go]"]
        activateProfileHandler["activateProfileHandler() [dynamic_mcps.go]"]
        keywordStrategy["keywordStrategy() [reload.go]"]
        embeddingStrategy["embeddingStrategy() [reload.go]"]
    end

    subgraph "pkg/gateway/reload.go"
        reloadConfiguration["reloadConfiguration()"]
        reloadServerCapabilities["reloadServerCapabilities()"]
        updateServerCapabilities["updateServerCapabilities()"]
    end

    subgraph "Gateway state [pkg/gateway/run.go]"
        gConfig["g.configuration"]
        gServerCaps["g.serverCapabilities"]
        gMcpServer["g.mcpServer (mcp.Server)"]
        gToolRegs["g.toolRegistrations"]
    end

    createFind --> telemetry
    createAdd --> telemetry
    createRemove --> telemetry
    createConfig --> telemetry
    createCode --> telemetry
    createExec --> telemetry
    createCreateProfile --> telemetry
    createActivateProfile --> telemetry

    telemetry --> addHandler
    telemetry --> removeHandler
    telemetry --> configHandler
    telemetry --> createProfileHandler
    telemetry --> activateProfileHandler
    telemetry --> keywordStrategy
    telemetry --> embeddingStrategy

    reloadConfiguration -->|"g.DynamicTools == true"| createFind
    reloadConfiguration -->|"g.DynamicTools == true"| createAdd
    reloadConfiguration --> gMcpServer

    addHandler -->|"appends"| gConfig
    addHandler --> reloadServerCapabilities
    reloadServerCapabilities --> updateServerCapabilities
    updateServerCapabilities --> gMcpServer
    updateServerCapabilities --> gServerCaps
```

Sources: [pkg/gateway/dynamic_mcps.go:20-257](), [pkg/gateway/mcpadd.go:25-75](), [pkg/gateway/reload.go:83-159](), [pkg/gateway/run.go:57-95]()

### Key Data Structures

| Structure | File | Purpose |
|-----------|------|---------|
| `Configuration` | [pkg/gateway/run.go:61]() | Interface for server definitions, secrets, and config values |
| `g.serverCapabilities` | [pkg/gateway/run.go:75]() | Map of server names to `ServerCapabilities` for reload tracking |
| `g.toolRegistrations` | [pkg/gateway/run.go:79]() | Tool name → `ToolRegistration` map for `mcp-exec` and internal lookup |
| `ServerCapabilities` | [pkg/gateway/run.go:50-55]() | Struct tracking tool, prompt, and resource names for a specific server |

Sources: [pkg/gateway/run.go:50-95]()

## Feature Flag and Tool Registration

### Enabling Dynamic Tools

The feature is activated by the `DynamicTools bool` field in the `Gateway` struct [pkg/gateway/run.go:118](), which is initialized from `Config.Options`. When enabled, `reloadConfiguration()` registers the internal tools into `g.mcpServer` [pkg/gateway/reload.go:83-159]().

**Note:** Dynamic tools are automatically disabled if the gateway is started with an explicit `--servers` list, as this indicates a manual configuration mode [docs/feature-specs/dynamic_servers.md:21-22]().

### Registered Tools

| Tool | Condition | Creation Function | Handler |
|------|-----------|-------------------|---------|
| `mcp-find` | Always | `createMcpFindTool()` | `embeddingStrategy` or `bm25Strategy` |
| `mcp-add` | Always | `createMcpAddTool()` | `addServerHandler` |
| `mcp-remove` | Always | `createMcpRemoveTool()` | `removeServerHandler` |
| `code-mode` | Always | `createCodeModeTool()` | `addCodemodeHandler` |
| `mcp-exec` | Always | `createMcpExecTool()` | `addMcpExecHandler` |
| `mcp-config-set` | Always | `createMcpConfigSetTool()` | `configSetHandler` |
| `mcp-create-profile` | `g.UseProfiles` | `createMcpCreateProfileTool()` | `createProfileHandler` |
| `mcp-activate-profile` | `g.UseProfiles` | `createMcpActivateProfileTool()` | `activateProfileHandler` |
| `find-tools` | `g.embeddingsClient != nil` | `createFindToolsTool()` | Vector search handler |

Sources: [pkg/gateway/reload.go:83-159](), [pkg/gateway/dynamic_mcps.go:20-206]()

### Tool Handler Wrapping

All dynamic tools are wrapped with `withToolTelemetry()` [pkg/gateway/dynamic_mcps.go:45-149](). This wrapper ensures that every call to an internal management tool is tracked via OpenTelemetry metrics and spans.

Sources: [pkg/gateway/dynamic_mcps.go:45](), [pkg/gateway/dynamic_mcps.go:73](), [pkg/gateway/dynamic_mcps.go:101]()

## Tool Implementations

### `mcp-find`: Server Discovery

**Definition:** [pkg/gateway/dynamic_mcps.go:20-47]()

`createMcpFindTool()` implements a search tool for the server catalog. During registration in `reloadConfiguration()`, the gateway chooses between two search strategies [pkg/gateway/reload.go:86-92]():
1. **Vector Search**: Used if `g.embeddingsClient` is initialized (OpenAI API key present).
2. **BM25/Keyword Search**: Used as a fallback for text-based matching.

Sources: [pkg/gateway/dynamic_mcps.go:20-47](), [pkg/gateway/reload.go:86-96]()

### `mcp-add`: Server Addition

**Definition:** [pkg/gateway/dynamic_mcps.go:49-75]()  
**Handler:** `addServerHandler()` [pkg/gateway/mcpadd.go:25-322]()

**Execution Flow:**

Title: mcp-add Sequence
```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant H as "addServerHandler() [mcpadd.go]"
    participant Cfg as "g.configuration"
    participant Policy as "g.policyClient"
    participant Reload as "reloadConfiguration() [reload.go]"

    AI->>H: "CallTool(name='mcp-add', arguments={name: 'fs'})"
    H->>Cfg: "Find('fs')"
    alt "not found"
        H-->>AI: "Error: Server not found in catalog"
    end
    H->>Policy: "Evaluate(ActionLoad)"
    alt "denied"
        H-->>AI: "Error: Blocked by policy"
    end
    H->>H: "Validate required secrets/config"
    alt "missing config"
        H-->>AI: "Error: Returns instructions for mcp-config-set"
    end
    H->>Cfg: "Append 'fs' to serverNames"
    H->>Reload: "reloadConfiguration(ctx, configuration, ...)"
    Reload-->>H: "Success"
    H-->>AI: "Success: Server added and tools activated"
```

**Key behaviors:**
- **Duplicate Prevention**: Only appends to the active server list if the server is not already present [pkg/gateway/mcpadd.go:91-95]().
- **Config Validation**: Validates required configuration against the server's `jsonschema` [pkg/gateway/mcpadd.go:122-173]().
- **Secret Check**: Detects missing secrets and provides CLI instructions (e.g., `docker mcp secret set`) to the user [pkg/gateway/mcpadd.go:192-198]().

Sources: [pkg/gateway/mcpadd.go:25-322](), [pkg/gateway/dynamic_mcps.go:49-75]()

### `mcp-remove`: Server Removal

**Definition:** [pkg/gateway/dynamic_mcps.go:186-206]()  
**Handler:** `removeServerHandler()` [pkg/gateway/mcpadd.go:324-373]()

This tool removes a server from the active list and triggers a configuration reload to deregister its tools [pkg/gateway/mcpadd.go:351-365](). It also handles OAuth provider cleanup if applicable [pkg/gateway/mcpadd.go:358-360]().

Sources: [pkg/gateway/mcpadd.go:324-373](), [pkg/gateway/dynamic_mcps.go:186-206]()

### `mcp-exec`: Execute Registered Tools

**Definition:** [pkg/gateway/dynamic_mcps.go:232-257]() (Logic also tested in [pkg/gateway/dynamic_mcps_test.go:16-136]())

`mcp-exec` allows executing any tool that exists in the current session by looking it up in `g.toolRegistrations` [pkg/gateway/dynamic_mcps_test.go:101-103](). This is useful for calling tools from servers that were added but not explicitly "activated" (exposed to the primary tool list).

Sources: [pkg/gateway/dynamic_mcps.go:232-257](), [pkg/gateway/dynamic_mcps_test.go:101-103]()

## Reload Mechanisms

### `reloadConfiguration()`

**Implementation:** [pkg/gateway/reload.go:18-255]()

This function is the primary entry point for applying dynamic changes. It:
1. Lists all capabilities (tools, prompts, resources) for the enabled servers [pkg/gateway/reload.go:32]().
2. Acquires `g.capabilitiesMu` to prevent concurrent modification [pkg/gateway/reload.go:42]().
3. Clears old registrations from the `mcp.Server` [pkg/gateway/reload.go:46-59]().
4. Rebuilds `g.serverCapabilities` and `g.toolRegistrations` [pkg/gateway/reload.go:62-80]().
5. Re-registers management tools if `DynamicTools` is enabled [pkg/gateway/reload.go:83-159]().

Sources: [pkg/gateway/reload.go:18-160]()

## State Management

The gateway maintains runtime state to ensure that dynamic additions persist across tool calls within the same execution.

| Field | Definition | Usage in Dynamic Management |
|-------|------------|-----------------------------|
| `serverCapabilities` | [pkg/gateway/run.go:75]() | Used by `reloadConfiguration` to know which tools to remove before adding new ones [pkg/gateway/reload.go:46-59](). |
| `toolRegistrations` | [pkg/gateway/run.go:79]() | Populated during reload to support `mcp-exec` [pkg/gateway/reload.go:79](). |
| `refreshingServers` | [pkg/gateway/run.go:83]() | Map used to prevent concurrent or recursive refreshes for the same server [pkg/gateway/run.go:126](). |

Sources: [pkg/gateway/run.go:70-95](), [pkg/gateway/reload.go:46-80]()

---

# Page: Capabilities Discovery

# Capabilities Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/gateway/capabilitites.go](pkg/gateway/capabilitites.go)
- [pkg/mcp/mcp_client.go](pkg/mcp/mcp_client.go)
- [pkg/mcp/stdio.go](pkg/mcp/stdio.go)

</details>



This page explains how the Docker MCP Gateway discovers, registers, and refreshes capabilities (tools, prompts, resources, and resource templates) from MCP servers. It details the implementation of initial discovery during startup and the dynamic refresh mechanisms used when servers notify the Gateway of changes.

---

## Capability Data Structures

The Gateway represents server capabilities using several specialized registration types. These types associate the raw MCP protocol objects with the metadata and handlers required for execution.

| Registration Type | Code Entity | Purpose |
|-------------------|-------------|---------|
| **Tool** | `ToolRegistration` | Maps an `mcp.Tool` to a `ServerName` and a `ToolHandler`. |
| **Prompt** | `PromptRegistration` | Maps an `mcp.Prompt` to a `ServerName` and a `PromptHandler`. |
| **Resource** | `ResourceRegistration` | Maps an `mcp.Resource` to a `ServerName` and a `ResourceHandler`. |
| **Resource Template** | `ResourceTemplateRegistration` | Maps an `mcp.ResourceTemplate` to a `ServerName` and a `ResourceHandler`. |

The `Capabilities` struct acts as a container for all discovered items from a set of servers.

**Sources:** [pkg/gateway/capabilitites.go:20-49]()

---

## Discovery Implementation

### The `listCapabilities` Function

The core logic for fetching capabilities resides in `listCapabilities`. This function iterates through a list of server names, acquires a client from the `ClientPool`, and performs parallel MCP requests.

```mermaid
graph TD
    subgraph "pkg/gateway/capabilitites.go"
        LC["listCapabilities(ctx, serverNames, clientConfig)"]
        GTP["getToolNamePrefix(serverConfig)"]
        PTN["prefixToolName(prefix, toolName)"]
    end

    subgraph "pkg/gateway/client_pool.go"
        AC["AcquireClient(ctx, serverConfig, clientConfig)"]
    end

    subgraph "Remote MCP Server"
        LT["ListTools()"]
        LP["ListPrompts()"]
        LR["ListResources()"]
        LRT["ListResourceTemplates()"]
    end

    LC --> AC
    AC --> LT
    LT --> GTP
    GTP --> PTN
    PTN --> LC
    LC --> LP
    LC --> LR
    LC --> LRT
```

**Key Behaviors:**
- **Concurrency**: Uses `errgroup.WithContext` to fetch capabilities from multiple servers in parallel, limited by `runtime.NumCPU()` [pkg/gateway/capabilitites.go:119-120]().
- **Tool Namespacing**: To prevent name collisions between different servers, the Gateway can prefix tool names. If a `Prefix` is defined in the `ServerConfig`, it is used; otherwise, if the `ToolNamePrefix` feature flag is enabled, the server name is used as the prefix [pkg/gateway/capabilitites.go:63-76]().
- **Prefix Format**: Prefixes are joined to the original tool name using a double underscore `__` (e.g., `server_name__tool_name`) [pkg/gateway/capabilitites.go:79-84]().
- **Filtering**: Tools are checked against `isToolEnabled` to ensure they comply with allowlists before being added to the registration list [pkg/gateway/capabilitites.go:151-153]().

**Sources:** [pkg/gateway/capabilitites.go:113-208]()

---

## Dynamic Refresh & Notifications

The Gateway implements the `CapabilityRefresher` interface to respond to `list_changed` notifications from MCP servers. This allows the Gateway to update its available tools without restarting.

### Notification Handling

The `notifications` function in `pkg/mcp/mcp_client.go` configures the MCP SDK client handlers. When a server sends a notification, it triggers a call back to the Gateway's `RefreshCapabilities` method.

```mermaid
sequenceDiagram
    participant S as "Remote MCP Server"
    participant C as "stdioMCPClient / sseMCPClient"
    participant H as "ToolListChangedHandler"
    participant R as "Gateway.RefreshCapabilities"

    S->>C: JSON-RPC "notifications/tools/list_changed"
    C->>H: Execute callback
    H->>R: RefreshCapabilities(ctx, server, session, name)
```

**Sources:** [pkg/mcp/mcp_client.go:23-48](), [pkg/mcp/stdio.go:48-51]()

### Refresh Loop Prevention

To prevent infinite loops (where a refresh triggers a change notification which triggers another refresh), the Gateway employs a mutex-protected tracking map.

```go
// From pkg/gateway/run.go (Conceptual implementation)
g.refreshMu.Lock()
if g.refreshingServers[serverName] {
    g.refreshMu.Unlock()
    return nil // Already refreshing this server
}
g.refreshingServers[serverName] = true
g.refreshMu.Unlock()

defer func() {
    g.refreshMu.Lock()
    delete(g.refreshingServers, serverName)
    g.refreshMu.Unlock()
}()
```

---

## Internal Capability Management

Once capabilities are discovered, they are stored and managed within the Gateway's internal state.

### Capability Retrieval

The `Capabilities` struct provides helper methods to find specific registrations by name or URI. These are used during tool execution and resource fetching.

| Method | Lookup Key | Return Type |
|--------|------------|-------------|
| `getToolByName` | `toolName` | `ToolRegistration` |
| `getPromptByName` | `promptName` | `PromptRegistration` |
| `getResourceByURI` | `resourceURI` | `ResourceRegistration` |
| `getResourceTemplateByURITemplate` | `uriTemplate` | `ResourceTemplateRegistration` |

**Sources:** [pkg/gateway/capabilitites.go:51-111]()

### Telemetry Integration

During the discovery process, the Gateway records the count of discovered capabilities using the `telemetry` package. This provides visibility into the "surface area" of the connected MCP ecosystem.

- `telemetry.RecordToolList` [pkg/gateway/capabilitites.go:145]()
- `telemetry.RecordPromptList` [pkg/gateway/capabilitites.go:170]()
- `telemetry.RecordResourceList` [pkg/gateway/capabilitites.go:184]()
- `telemetry.RecordResourceTemplateList` [pkg/gateway/capabilitites.go:198]()

---

## Code Entity Map

The following diagram maps high-level discovery concepts to specific Go structures and functions within the codebase.

```mermaid
classDiagram
    class Gateway {
        +listCapabilities(ctx, names, config)
        +getToolNamePrefix(serverConfig)
    }
    class Capabilities {
        +Tools []ToolRegistration
        +Prompts []PromptRegistration
        +getToolByName(name)
    }
    class ToolRegistration {
        +ServerName string
        +Tool *mcp.Tool
        +Handler mcp.ToolHandler
    }
    class CapabilityRefresher {
        <<interface>>
        +RefreshCapabilities(ctx, server, session, name)
    }

    Gateway --> Capabilities : creates
    Capabilities --> ToolRegistration : contains
    Gateway ..|> CapabilityRefresher : implements
```

**Sources:** [pkg/gateway/capabilitites.go:20-31](), [pkg/gateway/capabilitites.go:113](), [pkg/mcp/mcp_client.go:19-21]()

---

# Page: Client Pool and Connection Management

# Client Pool and Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)

</details>



The client pool is the Gateway's connection management layer that creates, caches, and lifecycle-manages MCP client connections to servers. It optimizes performance by reusing long-lived connections while supporting short-lived connections when needed, and coordinates with the OAuth system to handle token refresh scenarios.

For information about how the Gateway loads and configures servers, see [3.2 Configuration System](). For details on OAuth token management that triggers cache invalidation, see [8.3 Token Lifecycle Management]().

## Architecture Overview

The client pool sits between the Gateway's request handling layer and the actual MCP server connections, managing connection creation, caching, and cleanup.

```mermaid
graph TB
    subgraph "Gateway Core"
        Gateway["Gateway<br/>(run.go:57-95)"]
        ListCap["listCapabilities()"]
        RefreshCap["reloadServerCapabilities()"]
        ToolCall["Tool Call Handlers"]
    end
    
    subgraph "Client Pool Layer"
        Pool["clientPool<br/>(clientpool.go:33-40)"]
        KeptClients["keptClients<br/>map[clientKey]keptClient"]
        Acquire["AcquireClient()"]
        Release["ReleaseClient()"]
        Invalidate["InvalidateOAuthClients()"]
    end
    
    subgraph "Client Creation"
        Getter["clientGetter<br/>(clientpool.go:421-430)"]
        GetClient["GetClient()<br/>sync.Once lazy init"]
    end
    
    subgraph "MCP Clients"
        Remote["remoteMCPClient<br/>(remote.go:20-26)"]
        Stdio["stdioCmdClient"]
        Static["Static socat client"]
    end
    
    subgraph "OAuth System"
        Provider["OAuth Provider<br/>(provider.go:70-79)"]
        Refresh["Token Refresh Loop"]
    end
    
    Gateway -->|"owns"| Pool
    ListCap -->|"AcquireClient"| Acquire
    RefreshCap -->|"AcquireClient"| Acquire
    ToolCall -->|"AcquireClient"| Acquire
    
    Pool -->|"manages"| KeptClients
    Acquire -->|"creates/returns"| Getter
    GetClient -->|"creates once"| Remote
    GetClient -->|"creates once"| Stdio
    GetClient -->|"creates once"| Static
    
    Refresh -->|"triggers"| Invalidate
    Invalidate -->|"closes cached"| Remote
    
    ToolCall -->|"ReleaseClient"| Release
    Release -->|"keeps or closes"| Getter
```

**Sources:** [pkg/gateway/clientpool.go:33-54](), [pkg/gateway/run.go:57-95](), [pkg/oauth/provider.go:70-79]()

## Client Pool Structure

The `clientPool` maintains a map of cached clients keyed by server name and session, enabling connection reuse across multiple tool calls while supporting session-specific connections.

### Core Data Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `clientPool` | Main pool manager | `keptClients map[clientKey]keptClient`, `docker`, `gateway`, `networks` |
| `clientKey` | Cache key | `serverName string`, `session *mcp.ServerSession` |
| `keptClient` | Cached client wrapper | `Name`, `Getter`, `Config`, `ClientConfig` |
| `clientGetter` | Lazy initializer | `once sync.Once`, `client`, `serverConfig` |
| `clientConfig` | Session context | `serverSession *mcp.ServerSession`, `server *mcp.Server` |

The `clientKey` structure uses both server name and session to support multiple concurrent AI clients connecting to the Gateway, each maintaining their own isolated connection pool.

**Sources:** [pkg/gateway/clientpool.go:21-45]()

### Pool Initialization

```mermaid
graph LR
    NewGateway["NewGateway()"] -->|"creates"| Pool["clientPool"]
    Pool -->|"initializes"| Fields["keptClients: make(map)<br/>docker: client<br/>gateway: g"]
    Gateway["Gateway.Run()"] -->|"defer"| Close["clientPool.Close()"]
    Close -->|"closes all"| Sessions["client sessions"]
```

The pool is created during Gateway initialization and lives for the Gateway's entire lifecycle. On shutdown, `Close()` iterates through all kept clients and closes their sessions.

**Sources:** [pkg/gateway/run.go:97-131](), [pkg/gateway/clientpool.go:47-54](), [pkg/gateway/clientpool.go:153-166]()

## Connection Lifecycle

The client acquisition and release process follows a cache-first pattern with lazy initialization for new connections.

```mermaid
sequenceDiagram
    participant Handler as "Tool Handler"
    participant Pool as "clientPool"
    participant Cache as "keptClients map"
    participant Getter as "clientGetter"
    participant Client as "MCP Client"
    
    Handler->>Pool: AcquireClient(ctx, serverConfig, clientConfig)
    Pool->>Cache: lookup by clientKey
    
    alt Client cached
        Cache-->>Pool: return existing getter
        Pool->>Getter: GetClient(ctx)
        Getter-->>Pool: return cached client
    else Client not cached
        Pool->>Getter: newClientGetter()
        
        alt Long-lived connection
            Pool->>Cache: store keptClient
            Getter->>Client: createClient() [once.Do]
            Client-->>Getter: initialized client
        else Short-lived connection
            Getter->>Client: createClient() [once.Do]
            Client-->>Getter: initialized client
        end
    end
    
    Pool-->>Handler: return client
    Handler->>Handler: use client (list tools, call tool)
    Handler->>Pool: ReleaseClient(client)
    
    alt Client is kept
        Pool->>Cache: lookup client
        Pool-->>Handler: no-op (keep alive)
    else Client not kept
        Pool->>Client: Session().Close()
    end
```

**Sources:** [pkg/gateway/clientpool.go:85-133](), [pkg/gateway/clientpool.go:135-151]()

### Long-Lived vs Short-Lived Connections

The pool uses a caching strategy that differentiates between connection types:

```mermaid
graph TB
    Decision{{"longLived() decision"}}
    
    ClientConfig{"clientConfig != nil<br/>AND<br/>serverSession != nil"}
    RemoteCheck{"IsRemote()"}
    FlagCheck{"LongLived flag OR<br/>cp.LongLived option"}
    
    Cache["CACHE:<br/>Store in keptClients<br/>Use context.Background()"]
    NoCache["NO CACHE:<br/>Don't store<br/>Use caller's context"]
    
    ClientConfig -->|"false"| NoCache
    ClientConfig -->|"true"| RemoteCheck
    RemoteCheck -->|"true (remote server)"| Cache
    RemoteCheck -->|"false (Docker)"| FlagCheck
    FlagCheck -->|"true"| Cache
    FlagCheck -->|"false"| NoCache
```

Remote servers are always treated as long-lived because they don't involve Docker container overhead. Docker-based servers cache connections only if the `LongLived` flag is set in the catalog or via the `--long-lived` Gateway option.

**Sources:** [pkg/gateway/clientpool.go:70-83]()

## Client Types and Creation

The `clientGetter` creates different client types based on server configuration, using `sync.Once` to ensure initialization happens exactly once.

### Client Type Selection

```mermaid
graph TB
    GetClient["clientGetter.GetClient()"]
    Once["sync.Once.Do()"]
    
    SSE{"SSEEndpoint != ''"}
    Remote{"Remote.URL != ''"}
    StaticMode{"cp.Static == true"}
    NetworkBlock{"cp.BlockNetwork &&<br/>AllowHosts > 0"}
    
    RemoteClient["remoteMCPClient<br/>(remote.go)"]
    StdioSocat["stdioCmdClient<br/>socat stdio"]
    Proxies["runProxies()<br/>network isolation"]
    StdioDocker["stdioCmdClient<br/>docker run"]
    
    GetClient --> Once
    Once --> SSE
    SSE -->|"true (deprecated)"| RemoteClient
    SSE -->|"false"| Remote
    Remote -->|"true"| RemoteClient
    Remote -->|"false"| StaticMode
    StaticMode -->|"true"| StdioSocat
    StaticMode -->|"false"| NetworkBlock
    NetworkBlock -->|"true"| Proxies
    NetworkBlock -->|"false"| StdioDocker
    Proxies --> StdioDocker
```

**Sources:** [pkg/gateway/clientpool.go:444-516]()

### Remote Client Initialization

Remote clients connect to HTTP/SSE endpoints and inject OAuth tokens via headers:

1.  **Secret Resolution**: Resolve Docker secrets to actual values for HTTP headers. `remoteMCPClient` queries the Secrets Engine API directly if values are `se://` URIs. [pkg/mcp/remote.go:54-76]()
2.  **OAuth Token Injection**: Fetch OAuth token from `oauth.NewOAuthCredentialHelper()` and add as `Authorization: Bearer` header. [pkg/mcp/remote.go:84-107]()
3.  **Transport Selection**: Create either `mcp.SSEClientTransport` or `mcp.StreamableClientTransport`. [pkg/mcp/remote.go:120-133]()
4.  **Connection**: Connect to remote endpoint using `mcp.Client.Connect()`. [pkg/mcp/remote.go:146-158]()

**Sources:** [pkg/mcp/remote.go:34-159]()

### Container Client Initialization

Container-based clients run MCP servers in Docker containers:

1.  **Argument Construction**: Build `docker run` arguments with security options like `no-new-privileges` and resource limits. [pkg/gateway/clientpool.go:276-301]()
2.  **Network Configuration**: Attach to Gateway's network or configure proxies for network isolation. [pkg/gateway/clientpool.go:303-327](), [pkg/gateway/clientpool.go:460-465]()
3.  **Secret Injection**: Mount secrets as environment variables using the `-e` flag. [pkg/gateway/clientpool.go:330-343]()
4.  **Volume Mounts**: Evaluate and mount volumes with template expansion using `eval.EvaluateList`. [pkg/gateway/clientpool.go:360-367]()
5.  **Stdio Connection**: Execute `docker run` and communicate via stdio. [pkg/gateway/clientpool.go:476-483]()

**Sources:** [pkg/gateway/clientpool.go:303-389](), [pkg/gateway/clientpool.go:444-516]()

## Caching Strategy

The pool uses a two-level caching approach: the `clientGetter` wrapper and the `keptClients` map.

### Client Getter Pattern

```mermaid
graph TB
    subgraph "First Call"
        Call1["GetClient(ctx)"] --> Once1["sync.Once.Do()"]
        Once1 --> Create["createClient()"]
        Create --> Init["client.Initialize()"]
        Init --> Store["cg.client = client<br/>cg.err = err"]
    end
    
    subgraph "Subsequent Calls"
        Call2["GetClient(ctx)"] --> Once2["sync.Once.Do()"]
        Once2 -->|"already executed"| Return["return cg.client, cg.err"]
    end
    
    Store -.->|"cached"| Return
```

The `clientGetter` ensures expensive initialization (Docker container start, remote connection, MCP handshake) happens exactly once, even under concurrent calls.

**Sources:** [pkg/gateway/clientpool.go:421-516]()

### Kept Client Management

The `keptClients` map provides session-aware connection pooling:

| Scenario | Cache Key | Behavior |
|----------|-----------|----------|
| Session-specific call | `(serverName, session)` | One connection per session per server |
| No session provided | `(serverName, nil)` | Single shared connection |
| Multiple AI clients | Different sessions | Isolated connection pools |

When `ReleaseClient()` is called, the pool checks if the client exists in `keptClients`. If found, the connection stays open. If not found, the session is immediately closed.

**Sources:** [pkg/gateway/clientpool.go:135-151]()

## OAuth Integration and Cache Invalidation

The client pool integrates with the OAuth system to handle token refresh scenarios by invalidating cached connections that have stale tokens.

### OAuth Invalidation Flow

```mermaid
sequenceDiagram
    participant Provider as "OAuth Provider"
    participant Monitor as "Notification Monitor"
    participant Gateway as "Gateway"
    participant Pool as "clientPool"
    participant Client as "remoteMCPClient"
    
    Provider->>Provider: Token refresh timer expires
    Provider->>Gateway: reloadFn(ctx, serverName)
    Gateway->>Pool: InvalidateOAuthClients(serverName)
    
    Pool->>Pool: Lock keptClients
    
    loop For each cached client
        Pool->>Pool: Match serverName && IsRemote()
        Pool->>Client: GetClient() [from getter]
        Client-->>Pool: return client
        Pool->>Client: Session().Close()
        Note over Pool,Client: Connection closed<br/>with stale token
        Pool->>Pool: delete from keptClients
    end
    
    Pool->>Pool: Unlock keptClients
    
    Note over Gateway: Next tool call will<br/>create new connection<br/>with fresh token
```

**Sources:** [pkg/gateway/clientpool.go:172-212](), [pkg/gateway/run.go:625-649](), [pkg/oauth/provider.go:96-207]()

### Invalidation Matching Logic

The `InvalidateOAuthClients()` method removes cached connections for a specific OAuth provider by matching on server name and remote server type:

```go
// Matches:
// 1. Catalog servers: Type="remote" + OAuth.Providers defined
// 2. Community servers: Type="remote" + Remote.URL (dynamic OAuth discovery)
if keptClient.Config.Name == provider && keptClient.Config.IsRemote()
```

This design handles both catalog servers (explicit OAuth metadata) and community servers (dynamic OAuth via DCR).

**Sources:** [pkg/gateway/clientpool.go:172-212](), [pkg/gateway/clientpool_test.go:281-313]()

## Session Management and Roots

The client pool maintains session context and propagates client roots (filesystem paths) to MCP servers.

### Roots Propagation

```mermaid
graph LR
    Initialize["Gateway receives<br/>initialize from client"]
    ListRoots["Gateway.ListRoots()<br/>(run.go:535)"]
    Cache["sessionCache[ss]<br/>stores roots"]
    Update["Pool.UpdateRoots()<br/>(clientpool.go:56)"]
    Client["client.AddRoots()"]
    
    Initialize --> ListRoots
    ListRoots --> Cache
    Cache --> Update
    Update -->|"for each kept client"| Client
```

When a client (e.g., Claude Desktop) sends root information during initialization, the Gateway caches these roots and propagates them to all relevant MCP server connections. This allows servers to access client-specified filesystem paths.

**Sources:** [pkg/gateway/run.go:535-560](), [pkg/gateway/clientpool.go:56-68]()

## Network Configuration

The client pool handles network configuration for Docker-based MCP servers, including Docker-in-Docker scenarios and network isolation proxies.

### Network Attachment

```mermaid
graph TB
    InContainer{"DOCKER_MCP_IN_CONTAINER"}
    GuessNetworks["Gateway.guessNetworks()"]
    SetNetworks["Pool.SetNetworks()"]
    
    DockerRun["docker run<br/>MCP container"]
    
    InContainer -->|"== 1"| GuessNetworks
    GuessNetworks --> SetNetworks
    SetNetworks --> DockerRun
    
    DockerRun -->|"for each network"| NetworkFlag["--network flag"]
```

When running inside a container, the Gateway detects which Docker networks it's attached to and configures MCP server containers to use the same networks, enabling inter-container communication.

**Sources:** [pkg/gateway/run.go:315-327](), [pkg/gateway/clientpool.go:168-170](), [pkg/gateway/clientpool.go:218-219](), [pkg/gateway/clientpool.go:311-315]()

### Allow-Host Proxies

For servers with `allowHosts` configuration, the pool creates dedicated proxy containers that enforce network restrictions:

1.  **Proxy Creation**: `runProxies()` creates a sidecar proxy container. [pkg/gateway/clientpool.go:460-465]()
2.  **Network Isolation**: MCP container connects to proxy network instead of public internet.
3.  **DNS/Link Configuration**: Proxy provides restricted connectivity via DNS and container links. [pkg/gateway/clientpool.go:316-327]()
4.  **Cleanup**: Proxy lifecycle tied to client connection lifecycle.

**Sources:** [pkg/gateway/clientpool.go:303-389](), [pkg/gateway/clientpool.go:460-465]()

## Testing

The client pool includes comprehensive tests covering caching behavior, OAuth invalidation, and configuration application.

### Test Coverage

| Test Category | Key Tests | Purpose |
|--------------|-----------|---------|
| OAuth Invalidation | `TestInvalidateOAuthClients_MatchesCommunityServer` | Verify community server matching |
| | `TestInvalidateOAuthClients_OnlyMatchingRemoved` | Verify selective invalidation |
| Configuration | `TestApplyConfigGrafana`, `TestApplyConfigNotion` | Validate secret/env injection |
| | `TestApplyConfigFileBasedSecrets` | File-based vs se:// URI handling |
| Integration | `TestStdioClientInitialization` | End-to-end container client test |

The OAuth invalidation tests are particularly important as they verify the matching logic handles both catalog servers (explicit OAuth) and community servers (dynamic OAuth).

**Sources:** [pkg/gateway/clientpool_test.go:281-470](), [pkg/gateway/clientpool_test.go:472-525]()

---

# Page: Profile and Working Set Management

# Profile and Working Set Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



This page provides a high-level overview of the Profile system (internally referred to as **Working Sets**), the primary configuration unit for grouping and managing MCP servers in the Docker MCP Gateway. 

Profiles allow you to organize collections of MCP servers as a single unit, decoupled from the global catalogs. This enables users to switch between different server configurations for different contexts (e.g., a "coding" profile vs. a "data-analysis" profile).

---

## Core Concepts

A **Profile** (represented by the `WorkingSet` struct) is a named collection of MCP servers and their associated configurations. Unlike catalogs, which are repositories of available servers, a profile represents an active configuration of servers ready for use by the Gateway.

### Key Components of a Profile
- **Servers**: A list of `Server` objects, each defining a type (image, registry, or remote) and its specific configuration [pkg/workingset/workingset.go:52-75]().
- **Snapshots**: Each server in a profile includes a `ServerSnapshot`, which caches the server's metadata (tools, name, description) so the profile can be inspected without active server connections [pkg/workingset/workingset.go:88-90]().
- **Secrets**: A map of secret configurations, typically referencing the `docker-desktop-store` [pkg/workingset/workingset.go:84-86]().
- **Policy**: Optional security decisions associated with the profile or individual servers [pkg/workingset/workingset.go:40-41]().

For a deep dive into these structures, see [Working Set Concepts](#4.1).

---

## System Architecture

The profile system bridges user intent (CLI commands) to persistent storage (SQLite) and runtime execution (Gateway).

**Profile Management Flow**

```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["\"docker mcp profile\""]
        CREATE["\"createWorkingSetCommand()\""]
        SERVER_ADD["\"workingsetServerCommand()\""]
        CONFIG["\"configWorkingSetCommand()\""]
    end

    subgraph "Logic Layer (pkg/workingset)"
        WS_CREATE["\"workingset.Create()\""]
        WS_ADD["\"workingset.AddServers()\""]
        WS_RESOLVE["\"workingset.ResolveServersFromString()\""]
        WS_STRUCT["\"WorkingSet struct\""]
    end

    subgraph "Data Layer (pkg/db)"
        DAO["\"db.DAO\""]
        DB_WS["\"db.WorkingSet (Table)\""]
    end

    CMD --> CREATE
    CMD --> SERVER_ADD
    CMD --> CONFIG

    CREATE --> WS_CREATE
    SERVER_ADD --> WS_ADD
    WS_CREATE --> WS_RESOLVE
    WS_ADD --> WS_RESOLVE
    
    WS_CREATE --> DAO
    WS_ADD --> DAO
    DAO --> DB_WS
    
    WS_STRUCT -- "ToDb()" --> DB_WS
    DB_WS -- "NewFromDb()" --> WS_STRUCT
```
Sources: [cmd/docker-mcp/commands/workingset.go:19-40](), [pkg/workingset/workingset.go:100-186](), [pkg/workingset/server.go:25-101]()

---

## Server Resolution and Types

When adding a server to a profile using the `--server` flag, the system resolves the URI into a specific `ServerType` [pkg/workingset/workingset.go:45-49]():

| URI Prefix | Server Type | Description |
|---|---|---|
| `docker://` | `image` | A self-describing Docker image containing an MCP server. |
| `catalog://` | `image/remote` | A reference to a server defined within an OCI catalog. |
| `https://` | `registry` | A reference to the MCP Community Registry. |
| `file://` | `image/remote` | A local YAML/JSON file defining server parameters. |

**Code Entity Mapping: Resolution**

```mermaid
graph LR
    URI["\"String URI\""] --> RESOLVE["\"ResolveServersFromString()\""]
    RESOLVE --> TYPE_CHECK{"\"Scheme?\""}
    
    TYPE_CHECK -- "docker://" --> IMG["\"ServerTypeImage\""]
    TYPE_CHECK -- "https://" --> REG["\"ServerTypeRegistry\""]
    TYPE_CHECK -- "catalog://" --> CAT["\"Resolved from Catalog\""]
    TYPE_CHECK -- "file://" --> FILE["\"Resolved from File\""]

    IMG --> SNAP["\"ServerSnapshot\""]
    REG --> SNAP
    CAT --> SNAP
```
Sources: [pkg/workingset/workingset.go:608-636](), [pkg/workingset/workingset.go:439-540](), [pkg/workingset/workingset.go:646-692]()

For details on how these URIs are parsed, see [Server Resolution](#4.5).

---

## Management Operations

The CLI provides a full suite of commands for lifecycle management:

- **Creation**: `docker mcp profile create` handles ID generation from names and initial server resolution [cmd/docker-mcp/commands/workingset.go:131-170]().
- **Server Management**: Add or remove servers from existing profiles. Removing a server triggers a cleanup of orphaned Dynamic Client Registration (DCR) entries for OAuth [pkg/workingset/server.go:103-155]().
- **Configuration**: Set server-specific environment variables or arguments via `docker mcp profile config` [cmd/docker-mcp/commands/workingset.go:42-75]().
- **Tool Control**: Enable or disable specific tools within a server using dot notation (e.g., `server.tool`) [cmd/docker-mcp/commands/workingset.go:77-129]().

For detailed command guides, see:
- [Creating and Managing Profiles](#4.2)
- [Profile Server Management](#4.3)
- [Profile Configuration](#4.4)

---

## Sharing and Persistence

Profiles are persisted in a local SQLite database using the `db.DAO` [pkg/db/workingset.go:107-116](). They can also be:
- **Exported/Imported**: Converted to/from YAML/JSON files for local sharing [cmd/docker-mcp/commands/workingset.go:27-28]().
- **Pushed/Pulled**: Distributed as OCI artifacts to registries, allowing team-wide sharing of standard "Working Sets" [cmd/docker-mcp/commands/workingset.go:31-32]().

For details on sharing, see [Profile Sharing and Import/Export](#4.6).

---

## Runtime Integration

When the Gateway runs, it can be restricted to a specific profile using the `--profile` flag. The Gateway loads the `WorkingSet` from the database, resolves the secrets, and initializes the MCP clients for each server defined in the set.

For details on this process, see [Profile Integration with Gateway](#4.7).

---
**Sources:**
- [cmd/docker-mcp/commands/workingset.go:19-170]()
- [pkg/workingset/workingset.go:33-90]()
- [pkg/workingset/server.go:25-155]()
- [pkg/db/workingset.go:26-56]()

---

# Page: Working Set Concepts

# Working Set Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



## Purpose and Scope

This document defines **WorkingSets** (referred to in the CLI as **Profiles**), their data model, and their role as the primary configuration unit for grouping MCP servers. WorkingSets provide a database-backed, versioned mechanism to define reusable collections of servers with specific configurations, tool allowlists, and secrets.

**Sources:** [cmd/docker-mcp/commands/workingset.go:19-40](), [pkg/workingset/workingset.go:32-41]()

---

## Working Set vs. Profile Terminology

In the codebase, "WorkingSet" and "Profile" refer to the same entity. The CLI uses the term `profile` for user-facing commands, while the internal logic, database schema, and Go structures use `WorkingSet`.

| Context | Term Used | Code Reference |
|---------|-----------|----------------|
| **CLI Command** | `profile` | [cmd/docker-mcp/commands/workingset.go:23]() |
| **Data Structure** | `WorkingSet` | [pkg/workingset/workingset.go:33]() |
| **Database Table** | `working_set` | [pkg/db/workingset.go:108]() |

**Sources:** [cmd/docker-mcp/commands/workingset.go:22-25](), [pkg/workingset/workingset.go:33-41]()

---

## Core Data Model

The WorkingSet is the root container for a set of MCP servers and their operational context.

### WorkingSet Structure

```mermaid
classDiagram
    class WorkingSet {
        +int Version
        +string ID
        +string Name
        +[]Server Servers
        +map[string]Secret Secrets
        +Decision Policy
    }
    class Server {
        +ServerType Type
        +map[string]any Config
        +string Secrets
        +ToolList Tools
        +string Source
        +string Image
        +string Endpoint
        +string CatalogRef
        +ServerSnapshot Snapshot
    }
    class ServerSnapshot {
        +catalog.Server Server
    }
    class Secret {
        +SecretProvider Provider
    }
    WorkingSet *-- Server
    WorkingSet *-- Secret
    Server *-- ServerSnapshot
```

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `string` | Unique identifier, typically a slug of the name. |
| `Name` | `string` | Human-readable name for the profile. |
| `Servers` | `[]Server` | List of server configurations. |
| `Secrets` | `map[string]Secret` | Map of secret names to providers (e.g., `docker-desktop-store`). |
| `Snapshot` | `*ServerSnapshot` | A cached copy of the server's metadata (tools, config schema) used for offline validation. |

**Sources:** [pkg/workingset/workingset.go:33-41](), [pkg/workingset/workingset.go:52-75](), [pkg/db/workingset.go:26-31]()

### Server Types

A server in a WorkingSet is defined by its `Type`, which dictates how the Gateway connects to it:

1.  **`image`**: An OCI image reference (e.g., `docker://mcp/sqlite`).
2.  **`registry`**: A reference to an MCP Registry entry (e.g., `https://registry.modelcontextprotocol.io/...`).
3.  **`remote`**: A direct network endpoint (e.g., an SSE URL).

**Sources:** [pkg/workingset/workingset.go:45-49](), [pkg/workingset/workingset.go:52-67]()

---

## Tool Management

WorkingSets allow for fine-grained control over which tools from a server are exposed to the AI client. This is managed via the `Tools` field (a `ToolList`).

### Tool Allowlist Logic

The system uses a three-state logic for the `Tools` slice:

| `Tools` Value | Logic | Semantic Meaning |
|---------------|-------|------------------|
| `nil` | All Enabled | Default state; all tools discovered from the server are allowed. |
| `[]string{}` (Empty) | All Disabled | An explicit empty slice means no tools are allowed. |
| `[]string{"t1", "t2"}` | Explicit Allowlist | Only the named tools are allowed. |

**Sources:** [pkg/workingset/workingset.go:92-98](), [pkg/workingset/tools_test.go:53-104]()

---

## Relationship to Catalogs

While **Catalogs** are collections of available server definitions (often stored as OCI artifacts), **WorkingSets** are specific, configured instances of those servers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User wants a 'Coding Profile'"]
    end

    subgraph "Code Entity Space"
        WS["pkg/workingset.WorkingSet"]
        Cat["pkg/catalog_next.Catalog"]
        Srv["pkg/workingset.Server"]
        Snap["pkg/workingset.ServerSnapshot"]
        
        WS -- "references" --> Srv
        Srv -- "optionally sourced from" --> Cat
        Srv -- "contains metadata in" --> Snap
    end

    User -->|defines| WS
    Cat -->|provides template for| Srv
```

*   **Resolution**: When a server is added to a profile using a `catalog://` URI, the system resolves it by looking up the server definition in the specified catalog and creating a `Server` entry in the `WorkingSet` with a `Snapshot` of that definition.
*   **Decoupling**: Once a server is added to a WorkingSet, it is independent of the source catalog, though it retains a `CatalogRef` for tracking.

**Sources:** [pkg/workingset/workingset.go:69-71](), [pkg/workingset/server.go:47-53](), [pkg/workingset/workingset.go:394-395]()

---

## Data Flow: Creating and Persisting a Profile

The following diagram illustrates how a profile moves from a CLI command into the database.

```mermaid
sequenceDiagram
    participant CLI as cmd/docker-mcp
    participant WS as pkg/workingset
    participant DB as pkg/db (SQLite)

    CLI->>WS: Create(ctx, name, servers)
    Note over WS: Resolve URIs (docker://, catalog://)
    WS->>WS: createWorkingSetID(name)
    WS->>WS: Validate()
    WS->>WS: ToDb()
    WS->>DB: CreateWorkingSet(ctx, dbSet)
    DB-->>CLI: Success
```

1.  **ID Generation**: IDs are generated from the name (e.g., "My Profile" -> `my_profile`). If a collision exists, it appends a suffix (e.g., `my_profile_2`).
2.  **Resolution**: Server strings are resolved into `Server` structs. For OCI images, labels are inspected to populate the `Snapshot`.
3.  **Persistence**: The `WorkingSet` struct is converted to a `db.WorkingSet` and stored as a JSON blob in the SQLite `working_set` table.

**Sources:** [pkg/workingset/workingset.go:346-376](), [pkg/workingset/server.go:25-38](), [pkg/db/workingset.go:128-136]()

---

## Security and Cleanup

When a server is removed from a WorkingSet, the system performs a cleanup of orphaned **Dynamic Client Registration (DCR)** entries. This ensures that OAuth configurations do not leak when a server is no longer part of any active profile.

*   **`CleanupOrphanedDCREntries`**: Checks if the removed server exists in any other `WorkingSet`. If not, and it isn't currently authorized, the DCR client is deleted.

**Sources:** [pkg/workingset/server.go:103-155](), [pkg/workingset/server.go:172-213]()

---

# Page: Creating and Managing Profiles

# Creating and Managing Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/connect.go](cmd/docker-mcp/client/connect.go)
- [cmd/docker-mcp/commands/template.go](cmd/docker-mcp/commands/template.go)
- [cmd/docker-mcp/commands/template_test.go](cmd/docker-mcp/commands/template_test.go)
- [pkg/client/config.go](pkg/client/config.go)
- [pkg/client/connect.go](pkg/client/connect.go)
- [pkg/client/connect_test.go](pkg/client/connect_test.go)
- [pkg/client/gordon_hack.go](pkg/client/gordon_hack.go)
- [pkg/client/profiles.go](pkg/client/profiles.go)
- [pkg/db/workingset_test.go](pkg/db/workingset_test.go)
- [pkg/template/ensure_catalog.go](pkg/template/ensure_catalog.go)
- [pkg/template/list.go](pkg/template/list.go)
- [pkg/template/template.go](pkg/template/template.go)
- [pkg/template/template_test.go](pkg/template/template_test.go)
- [pkg/workingset/create.go](pkg/workingset/create.go)
- [pkg/workingset/export_test.go](pkg/workingset/export_test.go)
- [pkg/workingset/format_test.go](pkg/workingset/format_test.go)
- [pkg/workingset/list.go](pkg/workingset/list.go)
- [pkg/workingset/list_test.go](pkg/workingset/list_test.go)
- [pkg/workingset/manual_instructions.go](pkg/workingset/manual_instructions.go)
- [pkg/workingset/manual_instructions_test.go](pkg/workingset/manual_instructions_test.go)
- [pkg/workingset/remove_test.go](pkg/workingset/remove_test.go)

</details>



This page covers the `docker mcp profile` command group: how to create profiles, add and remove servers, inspect profiles, manage per-server configuration and tool allowlists, and connect AI clients to a profile. Profiles are stored in a local SQLite database and are independent of any catalog.

For background on the WorkingSet data model and database schema, see [4.1](). For sharing profiles via export/import and OCI registries, see [4.6](). For how the gateway loads a profile at runtime via the `--profile` flag, see [4.7]().

---

## Enabling the Profiles Feature

Profiles are gated behind a feature flag.

- **Docker Desktop**: enable the `MCPWorkingSets` flag in Docker Desktop settings.
- **Docker CE / container mode**:
  ```bash
  docker mcp feature enable profiles
  docker mcp feature list
  ```

Without this flag, the `docker mcp profile` subcommand is not registered.

---

## Command Structure

The `profile` command registers the following subcommands:

```
docker mcp profile
├── create
├── list (ls)
├── show
├── remove (rm)
├── config
├── tools
├── server
│   ├── ls (list)
│   ├── add
│   └── remove (rm)
├── export
├── import
├── push
└── pull
```

**Command-to-function mapping:**

| Subcommand | Business Logic Function | Source File |
|---|---|---|
| `create` | `workingset.Create` | [pkg/workingset/create.go:18-98]() |
| `list` | `workingset.List` | [pkg/workingset/list.go:15-56]() |
| `remove` | `workingset.Remove` | [pkg/workingset/remove_test.go:32-33]() |
| `server add` | `workingset.AddServers` | [pkg/workingset/server.go:22-98]() |
| `server remove` | `workingset.RemoveServers` | [pkg/workingset/server.go:100-148]() |
| `server ls` | `workingset.ListServers` | [pkg/workingset/server.go:163-189]() |

---

## Creating a Profile

**Diagram: `create` command call chain**

```mermaid
flowchart TD
  CLI["\"docker mcp profile create\""]
  CMD["\"createWorkingSetCommand()\""]
  FN["\"workingset.Create()\"\npkg/workingset/create.go"]
  IDGEN["\"createWorkingSetID()\"\n(slugify name if --id not given)"]
  RESOLVE["\"ResolveServersFromString()\"\npkg/workingset/resolve.go"]
  OAUTH["\"RegisterOAuthProvidersForServers()\""]
  DB["\"dao.CreateWorkingSet()\"\npkg/db/db.go"]
  CONNECT["\"client.Connect()\"\npkg/client/connect.go"]

  CLI --> CMD
  CMD --> FN
  FN --> IDGEN
  FN --> RESOLVE
  FN --> OAUTH
  FN --> DB
  FN --> CONNECT
```

Sources: [pkg/workingset/create.go:18-98](), [pkg/client/connect.go:13-48]()

### Flags and Logic

The `workingset.Create` function handles the core logic of profile initialization:

1.  **ID Generation**: If no ID is provided, it generates one from the name using `createWorkingSetID` [pkg/workingset/create.go:44]().
2.  **Default Secrets**: Every newly created profile receives a default secrets configuration pointing to the Docker Desktop provider [pkg/workingset/create.go:50-54]().
3.  **Server Resolution**: Server URIs passed via `--server` are resolved using `ResolveServersFromString` [pkg/workingset/create.go:64-70]().
4.  **OAuth Setup**: It automatically registers OAuth providers for any servers that require them [pkg/workingset/create.go:72]().
5.  **Client Connection**: If the `--connect` flag is used, it calls `client.Connect` to update the AI client's configuration to use this new profile [pkg/workingset/create.go:83-89]().

### Starter Templates

Users can also create profiles using predefined templates via the `docker mcp template` command group.

- `docker mcp template list`: Lists built-in templates like `ai-coding` or `dev-workflow` [pkg/template/list.go:14-35]().
- `docker mcp template use <id>`: Creates a profile by resolving the template's server list into a `catalog://` URI [pkg/template/template.go:49-53]() and calling `workingset.Create` [cmd/docker-mcp/commands/template.go:75-108]().

---

## Server Reference URI Schemes

The `--server` flag accepts multiple URI schemes. The core resolution logic lives in `workingset.ResolveServersFromString()`.

**Diagram: URI scheme resolution to Code Entities**

```mermaid
flowchart TD
  INPUT["\"--server <uri>\""]
  RESOLVE["\"ResolveServersFromString()\"\npkg/workingset/resolve.go"]

  subgraph DOCKER["\"docker://\""]
    D1["\"oci.Service.InspectImage()\""]
    D2["\"io.docker.server.metadata label\""]
  end

  subgraph CATALOG["\"catalog://\""]
    C1["\"dao.GetCatalog()\""]
    C2["\"pkg/template/template.go\"\nCatalogServerRef()"]
  end

  subgraph HTTPS["\"https://\""]
    H1["\"registryapi.Client\""]
    H2["\"registryapi.GetServer()\""]
  end

  INPUT --> RESOLVE
  RESOLVE --> DOCKER
  RESOLVE --> CATALOG
  RESOLVE --> HTTPS
```

Sources: [pkg/workingset/create.go:64-70](), [pkg/template/template.go:49-53](), [pkg/workingset/create.go:11-14]()

### URI Scheme Details

| Scheme | Example | Resolution |
|---|---|---|
| `docker://` | `docker://my-server:latest` | Inspects the OCI image for metadata labels. |
| `catalog://` | `catalog://mcp/docker-mcp-catalog/github+slack` | Looks up named servers in a local catalog [pkg/template/template.go:51-52](). |
| `https://` | `https://registry.example.com/servers/123` | Queries an MCP Registry API [pkg/workingset/create.go:14](). |
| `file://` | `file://./my-server.yaml` | Reads a local server definition file. |

---

## Listing and Showing Profiles

### Listing Profiles
`docker mcp profile list` (alias: `ls`) calls `workingset.List` [pkg/workingset/list.go:15]().
- It fetches all profiles from the database via `dao.ListWorkingSets` [pkg/workingset/list.go:16]().
- It supports `human`, `json`, and `yaml` output formats [pkg/workingset/list.go:39-48]().
- If a policy client is available, it attaches and displays the policy status (e.g., Allow/Block) for each profile [pkg/workingset/list.go:31-36]().

### Showing Profile Details
`docker mcp profile show <id>` displays the full configuration of a profile, including its servers and connected clients.
- `FindClientsByProfile` is used to identify which AI clients (Cursor, VSCode, etc.) are currently configured to use the profile [pkg/client/config.go:189-215]().

---

## Removing a Profile

`docker mcp profile remove <id>` (alias: `rm`) calls `workingset.Remove`.
- It deletes the profile entry from the SQLite database [pkg/workingset/remove_test.go:32-38]().
- It is case-sensitive and will return an error if the ID is not found [pkg/workingset/remove_test.go:110-127]().

---

## Connecting AI Clients to a Profile

AI clients are connected to profiles by updating their local configuration files (e.g., `mcp.json`) to call the gateway with the `--profile` flag.

**Diagram: Client Connection Logic**

```mermaid
flowchart LR
  CLI["\"docker mcp client connect\""]
  CONN["\"client.Connect()\"\npkg/client/connect.go"]
  DAO["\"dao.GetWorkingSet()\""]
  UPDATER["\"getUpdater()\"\npkg/client/config.go"]
  GW["\"newMcpGatewayServerWithWorkingSet()\""]
  FILE["\"Client Config File\""]

  CLI --> CONN
  CONN --> DAO
  CONN --> GW
  GW -->|"\"--profile <id>\""| UPDATER
  UPDATER --> FILE
```

### Connection Implementation
1.  **Validation**: `client.Connect` first verifies the profile exists via `dao.GetWorkingSet` [pkg/client/connect.go:14-19]().
2.  **Server Definition**: It creates a new gateway server command using `newMcpGatewayServerWithWorkingSet`, which ensures the `--profile` argument is included [pkg/client/config.go:117-121]().
3.  **Persistence**: The `Updater` function (retrieved via `getUpdater`) writes this command into the specific AI client's configuration directory [pkg/client/config.go:123-148]().

Sources: [pkg/client/connect.go:13-48](), [pkg/client/config.go:117-148](), [cmd/docker-mcp/client/connect.go:14-38]()

---

## Common Error Cases

| Error message | Cause | Source |
|---|---|---|
| `profile with id %s already exists` | Attempting to create a profile with an existing ID. | [pkg/workingset/create.go:38]() |
| `failed to get profile: %s` | Attempting to connect a client to a non-existent profile. | [pkg/client/connect.go:17]() |
| `client %s is not supported` | Using the `--connect` flag with an unknown AI client. | [pkg/workingset/create.go:103]() |
| `unsupported format: %s` | Using an invalid `--format` flag in `list` or `template list`. | [pkg/workingset/list.go:47]() |

Sources: [pkg/workingset/create.go:35-42](), [pkg/client/connect.go:14-19](), [pkg/workingset/list.go:39-48]()

---

# Page: Profile Server Management

# Profile Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [cmd/docker-mcp/secret-management/formatting/table.go](cmd/docker-mcp/secret-management/formatting/table.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)

</details>



This page documents the operations for managing servers within profiles: adding servers, removing servers, and listing servers across profiles. Server management is implemented through CLI commands and underlying business logic that handles server resolution, upsert semantics, and cleanup of OAuth entries.

For information about creating and removing profiles themselves, see **4.2 Creating and Managing Profiles**. For details on how server references are resolved to concrete server definitions, see **4.5 Server Resolution**. For configuring server-specific settings like config values and secrets, see **4.4 Profile Configuration**.

## Overview

Profile server management provides three primary operations:

| Operation | CLI Command | Purpose |
|-----------|------------|---------|
| Add | `docker mcp profile server add` | Add one or more servers to a profile |
| Remove | `docker mcp profile server remove` | Remove servers from a profile by name |
| List | `docker mcp profile server ls` | List servers across all profiles with filtering |

All server management operations work with the profile's in-memory representation (`WorkingSet`), validate changes, and persist updates to the SQLite database via the DAO.

**Sources:** [cmd/docker-mcp/commands/workingset.go:35-37](), [pkg/workingset/server.go:25-155]()

## Server Management Command Structure

The following diagram associates CLI commands with their corresponding implementation functions in the `workingset` package.

### Command to Code Mapping
```mermaid
graph TB
    subgraph "CLI Layer (cmd/docker-mcp/commands/workingset.go)"
        ProfileCmd["docker mcp profile"]
        ServerCmd["profile server"]
        
        AddCmd["server add <profile-id> --server <ref>"]
        RemoveCmd["server remove <profile-id> <name>"]
        ListCmd["server ls --filter <key=value>"]
    end

    subgraph "Logic Layer (pkg/workingset/server.go)"
        AddServers["AddServers()"]
        RemoveServers["RemoveServers()"]
        ListServers["ListServers()"]
        
        ResolveServers["ResolveServersFromString()"]
        CleanupDCR["CleanupOrphanedDCREntries()"]
    end
    
    ProfileCmd --> ServerCmd
    ServerCmd --> AddCmd
    ServerCmd --> RemoveCmd
    ServerCmd --> ListCmd
    
    AddCmd -.-> AddServers
    RemoveCmd -.-> RemoveServers
    ListCmd -.-> ListServers
    
    AddServers --> ResolveServers
    RemoveServers --> CleanupDCR
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:19-40](), [cmd/docker-mcp/commands/workingset.go:368-507]()

## Server Data Structure

Servers in profiles use the `workingset.Server` structure. This structure bridges the "Natural Language" concept of a server (like "GitHub") to the "Code Entity" representing its runtime state and configuration.

### Server Entity Space
```mermaid
classDiagram
    class Server {
        +ServerType Type
        +map~string,any~ Config
        +string Secrets
        +ToolList Tools
        +Decision Policy
        +string Source
        +string Image
        +string Endpoint
        +ServerSnapshot Snapshot
    }
    
    class ServerType {
        <<enumeration>>
        registry
        image
        remote
    }
    
    class ServerSnapshot {
        +catalog.Server Server
    }
    
    Server --> ServerType : uses
    Server --> ServerSnapshot : contains metadata
```

| Field | Type | Purpose |
|-------|------|---------|
| `Type` | `ServerType` | Defines if the server is from an image, registry, or remote endpoint. |
| `Config` | `map[string]any` | Server-specific configuration values. |
| `Secrets` | `string` | Reference to secrets configuration (e.g., "default"). |
| `Tools` | `[]string` | Tool allowlist for this server. |
| `Snapshot` | `*ServerSnapshot` | Cached metadata (name, title, description) from the source. |

**Sources:** [pkg/workingset/workingset.go:52-71]()

## Adding Servers to a Profile

### CLI Interface
The `server add` command accepts multiple server references. These references can be OCI images, catalog entries, or local files.

```bash
# Add multiple servers from different sources
docker mcp profile server add my-profile \
  --server docker://mcp/github-server:latest \
  --server catalog://mcp/docker-mcp-catalog/slack \
  --server file://./custom-tool.yaml
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:432-472](), [docs/profiles.md:88-152]()

### Add Server Flow
1. **Resolution**: `ResolveServersFromString` converts strings like `docker://...` into `Server` objects.
2. **Default Secrets**: If the profile has a "default" secret set, new servers inherit it [pkg/workingset/server.go:40-58]().
3. **Upsert Semantics**: If a server with the same name already exists in the profile, it is replaced [pkg/workingset/server.go:62-83]().
4. **OAuth Registration**: New servers trigger `RegisterOAuthProvidersForServers` to prepare authentication [pkg/workingset/server.go:60]().
5. **Persistence**: The updated `WorkingSet` is saved via `dao.UpdateWorkingSet` [pkg/workingset/server.go:89]().

**Sources:** [pkg/workingset/server.go:25-101]()

## Removing Servers from a Profile

### CLI Interface
Removal is performed by the server's name as defined in its `Snapshot.Server.Name`.

```bash
# Remove by name
docker mcp profile server remove my-profile github slack
```

**Sources:** [cmd/docker-mcp/commands/workingset.go:474-507](), [docs/profiles.md:153-174]()

### DCR Cleanup After Removal
When a server is removed, the system checks if it should clean up Dynamic Client Registration (DCR) entries. A DCR entry is deleted only if the server is no longer in **any** profile and the user is **not** authorized (meaning no valid tokens exist) [pkg/workingset/server.go:172-213]().

```mermaid
sequenceDiagram
    participant CLI as RemoveServers()
    participant DAO as db.DAO
    participant DCR as CleanupOrphanedDCREntries()
    participant Desktop as Docker Desktop API

    CLI->>DAO: UpdateWorkingSet (remove server)
    CLI->>DCR: Trigger cleanup for server names
    DCR->>DAO: ListWorkingSets()
    Note over DCR: Check if server is in other profiles
    alt Not in use & Not authorized
        DCR->>Desktop: DeleteDCRClient()
    else In use or Authorized
        Note over DCR: Skip deletion
    end
```

**Sources:** [pkg/workingset/server.go:103-155](), [pkg/workingset/dcr_cleanup_test.go:67-242]()

## Listing Servers Across Profiles

The `server ls` command provides a global view of all servers across profiles, supporting case-insensitive substring filtering on server names and exact matching on profile IDs.

### Search and Filter Logic
The `ListServers` function parses filters into a `serverFilter` struct and uses `dao.SearchWorkingSets` to retrieve matching data [pkg/workingset/server.go:228-254]().

| Filter Key | Example | Behavior |
|------------|---------|----------|
| `name` | `name=git` | Substring match on server name (e.g., "github"). |
| `profile` | `profile=dev` | Exact match on profile ID. |

**Sources:** [pkg/workingset/server.go:256-269](), [docs/profiles.md:175-208]()

## Implementation Details

### Server Name Uniqueness
Within a single profile, server names must be unique. This is enforced during the `Validate()` call on the `WorkingSet` object before it is persisted to the database.

**Sources:** [pkg/workingset/workingset.go:192-206]()

### Testing Coverage
The logic for adding and removing servers, including the complex DCR cleanup rules, is verified in `pkg/workingset/server_test.go` and `pkg/workingset/dcr_cleanup_test.go`. These tests mock the database and Docker Desktop API to ensure upsert and cleanup behaviors remain consistent.

**Sources:** [pkg/workingset/server_test.go:17-140](), [pkg/workingset/dcr_cleanup_test.go:67-95]()

---

# Page: Profile Configuration

# Profile Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/workingset/config.go](pkg/workingset/config.go)
- [pkg/workingset/config_test.go](pkg/workingset/config_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)

</details>



Profile configuration allows users to set server-specific configuration values within a profile. Each server in a profile can have custom configuration parameters that are validated against the server's schema and passed to the MCP server at runtime. This page covers the configuration data model, operations for managing configuration values, and the CLI implementation.

For information about managing servers within profiles, see [4.3 Profile Server Management](). For details on the overall profile structure, see [4.1 Working Set Concepts]().

---

## Configuration Data Model

Each server in a profile maintains a `Config` field that stores configuration key-value pairs. Configuration values are stored as a nested map structure and are persisted in the profile database.

Title: Profile Configuration Entity Relationship
```mermaid
graph TB
    subgraph "Profile Structure [pkg/workingset/workingset.go]"
        Profile["WorkingSet<br/>(Profile)"]
        Servers["[]Server"]
        Server1["Server 1"]
        Server2["Server 2"]
    end
    
    subgraph "Server Configuration [pkg/workingset/workingset.go]"
        Config["Config<br/>map[string]any"]
        TopLevel["Top-level keys"]
        Nested["Nested objects"]
        Values["Scalar values"]
    end
    
    subgraph "Example Configuration"
        Ex1["api_key: 'secret123'"]
        Ex2["timeout: 30"]
        Ex3["service:<br/>  host: 'localhost'<br/>  port: 8080"]
    end
    
    Profile --> Servers
    Servers --> Server1
    Servers --> Server2
    Server1 --> Config
    Config --> TopLevel
    Config --> Nested
    TopLevel --> Values
    Nested --> Values
    
    Config -.example.-> Ex1
    Config -.example.-> Ex2
    Config -.example.-> Ex3
```
**Sources:** [pkg/workingset/workingset.go:52-71]()

### Server Structure

The `Server` struct in a profile contains the following configuration-related fields:

| Field | Type | Description |
|-------|------|-------------|
| `Config` | `map[string]any` | Server-specific configuration values [pkg/workingset/workingset.go:61]() |
| `Snapshot` | `*db.ServerSnapshot` | Contains the server schema including config requirements [pkg/workingset/workingset.go:63]() |

The `Config` map supports nested structures, allowing complex configuration hierarchies. Configuration values are typed and can be strings, numbers, booleans, objects, or arrays.

**Sources:** [pkg/workingset/workingset.go:52-71]()

---

## Configuration Operations

The `UpdateConfig` function in the `workingset` package handles all configuration operations: setting, getting, and deleting configuration values.

Title: UpdateConfig Data Flow
```mermaid
graph TB
    subgraph "UpdateConfig Function [pkg/workingset/config.go]"
        Entry["UpdateConfig(ctx, dao, ociService, id, setArgs, getArgs, delArgs, getAll, format)"]
        
        Validate["Validate Arguments<br/>Check for conflicts"]
        Load["Load Profile<br/>dao.GetWorkingSet(id)"]
        Resolve["Resolve Snapshots<br/>EnsureSnapshotsResolved()"]
        
        ProcessGet["Process Get Operations<br/>getConfigValue()"]
        ProcessSet["Process Set Operations<br/>mergeValueIntoMap()"]
        ProcessDel["Process Delete Operations<br/>deleteValueFromMap()"]
        
        Save["Save to Database<br/>dao.UpdateWorkingSet()"]
        Output["Format Output<br/>(JSON/YAML/Human)"]
    end
    
    Entry --> Validate
    Validate --> Load
    Load --> Resolve
    Resolve --> ProcessGet
    Resolve --> ProcessSet
    Resolve --> ProcessDel
    ProcessSet --> Save
    ProcessDel --> Save
    ProcessGet --> Output
    ProcessSet --> Output
    ProcessDel --> Output
```
**Sources:** [pkg/workingset/config.go:17-143]()

### Setting Configuration Values

Configuration values are set using the syntax `<serverName>.<configKey>=<value>`. The function supports:

- **Simple values**: `server.api_key=secret123`
- **Nested paths**: `server.service.host=localhost`
- **JSON values**: Values are automatically parsed as JSON using `json.Unmarshal` if valid, otherwise stored as strings [pkg/workingset/config.go:91-93]().
- **Multiple sets**: Multiple config arguments can be provided via the `--set` flag [cmd/docker-mcp/commands/workingset.go:68]().

The `mergeValueIntoMap` function handles nested path creation and value assignment:

Title: mergeValueIntoMap Logic
```mermaid
graph LR
    Input["server.service.api_key=secret"]
    Parse["Parse Path<br/>'service.api_key'"]
    Create["Create/Navigate<br/>Nested Structure"]
    Set["Set Value<br/>at Leaf"]
    
    Input --> Parse
    Parse --> Create
    Create --> Set
    
    Result["Config:<br/>{<br/>  service: {<br/>    api_key: 'secret'<br/>  }<br/>}"]
    
    Set --> Result
```
**Sources:** [pkg/workingset/config.go:69-96](), [pkg/workingset/config.go:181-199]()

### Getting Configuration Values

Configuration values can be retrieved individually or in bulk:

- **Individual get**: `server.api_key` retrieves a specific value [pkg/workingset/config.go:51-66]().
- **Nested get**: `server.service.host` retrieves nested values [pkg/workingset/config.go:178]().
- **Get all**: The `getAll` flag (triggered by `--get-all`) retrieves all configuration values from all servers [pkg/workingset/config.go:44-49]().

The `getConfigValue` function recursively navigates nested maps to retrieve values.

**Sources:** [pkg/workingset/config.go:163-179]()

### Deleting Configuration Values

Configuration values are deleted using the syntax `<serverName>.<configKey>`. The `deleteValueFromMap` function:

1. Recursively navigates to the target key [pkg/workingset/config.go:214]().
2. Deletes the key from the map [pkg/workingset/config.go:205]().
3. Removes empty parent objects if they become empty after deletion [pkg/workingset/config.go:215-218]().

**Sources:** [pkg/workingset/config.go:98-112](), [pkg/workingset/config.go:201-220]()

---

## Dot Notation and Path Resolution

Configuration paths use dot notation to reference both servers and nested configuration keys.

### Path Format

The general format is: `<serverName>.<configPath>`

| Example | Description |
|---------|-------------|
| `filesystem.api_key` | Top-level config key |
| `filesystem.service.host` | Nested config (2 levels) |
| `filesystem.service.auth.token` | Nested config (3 levels) |

### Path Resolution Process

Title: Path Resolution in UpdateConfig
```mermaid
graph TB
    Input["Path: 'filesystem.service.host'"]
    
    Split["Split at first dot"]
    ServerName["Server: 'filesystem'"]
    ConfigPath["Config: 'service.host'"]
    
    FindServer["FindServer(serverName)"]
    Server["Server Instance"]
    
    Navigate["Navigate Config Map<br/>Split 'service.host' by '.'"]
    Service["config['service']"]
    Host["service['host']"]
    Value["Return Value"]
    
    Input --> Split
    Split --> ServerName
    Split --> ConfigPath
    ServerName --> FindServer
    FindServer --> Server
    Server --> Navigate
    ConfigPath --> Navigate
    Navigate --> Service
    Service --> Host
    Host --> Value
```
**Sources:** [pkg/workingset/config.go:51-66](), [pkg/workingset/config.go:163-179]()

### Flattening Configuration

The `flattenConfig` function converts nested configuration maps to dot-notation paths for display [pkg/workingset/config.go:145-161]().

**Example:**
```
Input:
{
  "service": {
    "host": "localhost",
    "port": 8080
  }
}

Output:
{
  "service.host": "localhost",
  "service.port": 8080
}
```
**Sources:** [pkg/workingset/config.go:145-161]()

---

## Output Formats

The configuration system supports three output formats, specified by the `OutputFormat` type [pkg/workingset/config.go:121-140]():

### Human-Readable Format
Default format (`OutputFormatHumanReadable`) that outputs key-value pairs one per line [pkg/workingset/config.go:122-125]().

### JSON Format
Outputs configuration as formatted JSON using `json.MarshalIndent` [pkg/workingset/config.go:126-131]().

### YAML Format
Outputs configuration as YAML using `yaml.Marshal` [pkg/workingset/config.go:132-137]().

---

## Configuration Lifecycle

Title: Profile Config Sequence
```mermaid
sequenceDiagram
    participant CLI as cmd/docker-mcp/commands/workingset.go
    participant UC as pkg/workingset/UpdateConfig
    participant DAO as pkg/db/DAO
    participant WS as pkg/workingset/WorkingSet
    participant Server as pkg/workingset/Server
    
    CLI->>UC: UpdateConfig(setArgs, getArgs, delArgs)
    UC->>DAO: GetWorkingSet(id)
    DAO-->>UC: db.WorkingSet
    UC->>WS: NewFromDb(dbWorkingSet)
    WS-->>UC: WorkingSet
    UC->>WS: EnsureSnapshotsResolved()
    WS-->>UC: Resolved
    
    alt Get Operations
        UC->>WS: FindServer(serverName)
        WS-->>UC: Server
        UC->>Server: getConfigValue(configPath)
        Server-->>UC: value
    end
    
    alt Set Operations
        UC->>WS: FindServer(serverName)
        WS-->>UC: Server
        UC->>Server: mergeValueIntoMap(path, value)
        Server-->>UC: updated
        UC->>DAO: UpdateWorkingSet(workingSet)
    end
    
    alt Delete Operations
        UC->>WS: FindServer(serverName)
        WS-->>UC: Server
        UC->>Server: deleteValueFromMap(path)
        Server-->>UC: deleted
        UC->>DAO: UpdateWorkingSet(workingSet)
    end
    
    UC->>CLI: Format and output results
```
**Sources:** [pkg/workingset/config.go:17-143]()

---

## Error Handling

The configuration system validates inputs and provides specific error messages:

| Error Condition | Example Message |
|-----------------|-----------------|
| Profile not found | `profile {id} not found` [pkg/workingset/config.go:31]() |
| Server not found | `server {name} not found in profile for argument {arg}` [pkg/workingset/config.go:59]() |
| Invalid format (set) | `invalid config argument: {arg}, expected <serverName>.<configName>=<value>` [pkg/workingset/config.go:72]() |
| Invalid format (get) | `invalid config argument: {arg}, expected <serverName>.<configName>` [pkg/workingset/config.go:54]() |
| Conflict (set and delete) | `cannot both delete and set the same config value: {key}` [pkg/workingset/config.go:23]() |

---

## Implementation Details

### Key Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `UpdateConfig` | Main entry point for config operations | [pkg/workingset/config.go:17-143]() |
| `flattenConfig` | Convert nested map to dot notation | [pkg/workingset/config.go:145-161]() |
| `getConfigValue` | Retrieve value from nested map | [pkg/workingset/config.go:163-179]() |
| `mergeValueIntoMap` | Set value in nested map | [pkg/workingset/config.go:181-199]() |
| `deleteValueFromMap` | Remove value from nested map | [pkg/workingset/config.go:201-220]() |
| `FindServer` | Locate server by name in profile | [pkg/workingset/workingset.go:308-319]() |

### Configuration Persistence

Configuration is stored in the SQLite database as part of the `WorkingSet` record.

Title: Persistence Mapping
```mermaid
graph LR
    subgraph "Database Layer [pkg/db]"
        DBWorkingSet["db.WorkingSet"]
        DBServers["db.ServerList"]
        DBServer["db.Server"]
        DBConfig["Config: map[string]any"]
    end
    
    subgraph "Application Layer [pkg/workingset]"
        WorkingSet["workingset.WorkingSet"]
        Servers["[]workingset.Server"]
        Server["workingset.Server"]
        Config["Config: map[string]any"]
    end
    
    WorkingSet --> Servers
    Servers --> Server
    Server --> Config
    
    WorkingSet -.ToDb().-> DBWorkingSet
    DBWorkingSet --> DBServers
    DBServers --> DBServer
    DBServer --> DBConfig
    
    DBWorkingSet -.NewFromDb().-> WorkingSet
```
**Sources:** [pkg/workingset/workingset.go:96-180](), [pkg/workingset/config.go:115-118]()

---

## CLI Command Reference

Profile configuration is managed through the `docker mcp profile config` command [cmd/docker-mcp/commands/workingset.go:42]().

### Basic Usage

**Set a configuration value:**
```bash
docker mcp profile config <profile-id> --set server.key=value
```

**Get a configuration value:**
```bash
docker mcp profile config <profile-id> --get server.key
```

**Get all configuration:**
```bash
docker mcp profile config <profile-id> --get-all
```

**Delete a configuration value:**
```bash
docker mcp profile config <profile-id> --del server.key
```

### Output Format Options
Specified via the `--format` flag [cmd/docker-mcp/commands/workingset.go:72]():
- `human` (default)
- `json`
- `yaml`

**Sources:** [cmd/docker-mcp/commands/workingset.go:42-75](), [pkg/workingset/config.go:17-143]()

---

# Page: Server Resolution

# Server Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/config-flow.md](docs/config-flow.md)
- [docs/self-configured.md](docs/self-configured.md)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/docker/client.go](pkg/docker/client.go)
- [pkg/docker/images.go](pkg/docker/images.go)
- [pkg/oci/self_contained.go](pkg/oci/self_contained.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



Server resolution is the process of converting server reference URIs (like `docker://`, `catalog://`, `https://`, or `file://`) into fully-resolved `Server` objects with complete metadata. This resolution happens when servers are added to profiles or catalogs, ensuring that all necessary information about a server is captured and validated before it's used.

## Purpose and Scope

Server resolution bridges the gap between user-friendly server references and the structured data needed by the gateway runtime. It handles:

- Parsing and validating different URI schemes.
- Fetching server metadata from various sources (OCI registries, MCP Community Registry, local files).
- Creating `ServerSnapshot` objects containing complete configuration schemas [pkg/workingset/workingset.go:73-75]().
- Pinning remote images to digests for reproducibility [pkg/workingset/workingset.go:628-633]().
- Validating server definitions against expected formats [pkg/workingset/workingset.go:188-196]().

## Server Reference URI Schemes

The system supports several URI schemes for referencing MCP servers:

| Scheme | Format | Example | Implementation |
|--------|--------|---------|----------------|
| **Docker Image** | `docker://image:tag` | `docker://mcp/github:latest` | `ResolveImageRef` [pkg/workingset/workingset.go:608]() |
| **Catalog Reference** | `catalog://catalog-ref/server-name` | `catalog://mcp/catalog:latest/github` | `ResolveCatalogServers` [pkg/workingset/workingset.go:542]() |
| **MCP Registry** | `https://registry.../servers/id` | `https://registry.modelcontextprotocol.io/...` | `ResolveRegistry` [pkg/workingset/workingset.go:646]() |
| **Local File** | `file://path/to/server.yaml` | `file://./my-server.yaml` | `ResolveFile` [pkg/workingset/workingset.go:439]() |

Sources: [pkg/workingset/workingset.go:383-411]()

## Resolution Architecture

The following diagram maps the natural language URI schemes to the specific Go functions and entities responsible for their resolution.

```mermaid
graph TB
    Input["URI String (e.g. docker://...)"]
    
    subgraph "Entry Point: ResolveServersFromString [pkg/workingset/workingset.go:383]"
        Parser["Scheme Router"]
    end
    
    subgraph "Resolution Logic Space"
        RF["ResolveFile [pkg/workingset/workingset.go:439]"]
        RC["ResolveCatalogServers [pkg/workingset/workingset.go:542]"]
        RI["ResolveImageRef [pkg/workingset/workingset.go:608]"]
        RR["ResolveRegistry [pkg/workingset/workingset.go:646]"]
        RIS["ResolveImageSnapshot [pkg/workingset/workingset.go:708]"]
    end
    
    subgraph "External/Data Space"
        FS["Local File System"]
        DB["db.DAO (Catalog Table)"]
        OCI["OCI Registry / Docker Engine"]
        API["registryapi.Client"]
    end

    Input --> Parser
    Parser -->|"file://"| RF
    Parser -->|"catalog://"| RC
    Parser -->|"docker://"| RI
    Parser -->|"https://"| RR
    
    RI --> RIS
    RF --> FS
    RC --> DB
    RI --> OCI
    RR --> API
    
    RIS --> Output["workingset.Server"]
    RC --> Output
    RR --> Output
    RF --> Output
```

Sources: [pkg/workingset/workingset.go:383-735](), [pkg/db/workingset.go:12-20]()

## Docker Image Resolution

### Self-Contained Images
Docker images can be "self-describing" by including a specific metadata label. The `SelfContainedCatalog` function [pkg/oci/self_contained.go:14]() looks for the `io.docker.server.metadata` label [pkg/oci/self_contained.go:32](). This label must contain a YAML-formatted server definition [docs/self-configured.md:15-18]().

### Resolution Flow
1. **Pull & Inspect**: The `docker.Client` pulls the image if missing [pkg/docker/images.go:44]() and performs an `InspectImage` [pkg/docker/images.go:50]().
2. **Metadata Extraction**: `ResolveImageSnapshot` [pkg/workingset/workingset.go:708]() extracts the label and unmarshals it into a `catalog.Server` struct.
3. **Digest Pinning**: If the reference is remote and lacks a digest, the system attempts to resolve and append the digest [pkg/workingset/workingset.go:628-633]().

Sources: [pkg/workingset/workingset.go:608-767](), [pkg/oci/self_contained.go:14-59](), [docs/self-configured.md:1-53]()

## Catalog Resolution

Catalog resolution looks up server definitions stored in the local SQLite database.

1. **Reference Parsing**: The URI is split into a catalog OCI reference and server patterns [pkg/workingset/workingset.go:547-553]().
2. **Database Lookup**: The `db.DAO.GetCatalog` method (referenced via `dao.GetCatalog` in [pkg/workingset/workingset.go:565]()) retrieves the catalog record.
3. **Pattern Matching**: Servers are matched using glob patterns (e.g., `github+slack`) via `path.Match` [pkg/workingset/workingset.go:578]().
4. **Snapshot Creation**: Matched servers are converted into `workingset.Server` objects with snapshots of the catalog metadata [pkg/workingset/workingset.go:590-604]().

Sources: [pkg/workingset/workingset.go:542-606](), [pkg/db/workingset.go:12-20]()

## MCP Registry Resolution

Registry resolution interacts with the MCP Community Registry via HTTP.

1. **Version Selection**: If the URL ends in `/latest`, `resolveLatestVersion` [pkg/workingset/workingset.go:738]() fetches the version list and selects the entry where `IsLatest` is true [pkg/workingset/workingset.go:742]().
2. **Conversion**: The `registryapi.ServerResponse` is converted to a `catalog.Server` using `ConvertRegistryServerToCatalog` [pkg/workingset/workingset.go:638]().
3. **Package Transformation**: OCI and PyPI packages from the registry are transformed into Docker-runnable configurations [pkg/workingset/workingset.go:664-672]().

Sources: [pkg/workingset/workingset.go:638-692](), [pkg/workingset/workingset.go:738-745]()

## File Resolution

The `ResolveFile` function [pkg/workingset/workingset.go:439]() handles local server definitions.

- **Format Detection**: It checks if the file is a "v0" registry JSON format or a standard catalog YAML format using `isV0ServerJSON` [pkg/workingset/workingset.go:413]().
- **Legacy Support**: It probes for a top-level `registry` key to identify legacy catalog files [pkg/workingset/workingset.go:463-466]().
- **Single Server**: If the file represents a single server, it unmarshals it directly into a `catalog.Server` [pkg/workingset/workingset.go:518]().

Sources: [pkg/workingset/workingset.go:413-540]()

## Server Snapshot & Validation

A `ServerSnapshot` [pkg/workingset/workingset.go:88]() stores the resolved state of a server to prevent runtime dependency on external registries.

### Data Flow: From DB to Snapshot
```mermaid
classDiagram
    class db_WorkingSet {
        +ID string
        +Servers ServerList
    }
    class db_Server {
        +Type string
        +Image string
        +Snapshot *ServerSnapshot
    }
    class workingset_WorkingSet {
        +ID string
        +Servers []Server
    }
    class workingset_Server {
        +Type ServerType
        +Snapshot *ServerSnapshot
    }
    class catalog_Server {
        +Name string
        +Tools []Tool
        +Config []any
    }

    db_WorkingSet *-- db_Server
    workingset_WorkingSet *-- workingset_Server
    db_Server --> workingset_Server : "NewFromDb() [pkg/workingset/workingset.go:100]"
    workingset_Server *-- catalog_Server : "Contains Snapshot"
```

### Validation
The `ValidateInnerConfig` function [pkg/workingset/workingset.go:223]() ensures that the configuration schema within the snapshot is valid JSON Schema. It checks for:
- Required `name` fields in config items [pkg/workingset/workingset.go:239]().
- Correct property types (string, integer, boolean, etc.) [pkg/workingset/workingset.go:273]().
- Valid array and object nesting [pkg/workingset/workingset.go:283-298]().

Sources: [pkg/workingset/workingset.go:73-90](), [pkg/workingset/workingset.go:100-143](), [pkg/workingset/workingset.go:223-306](), [pkg/db/workingset.go:26-56]()

---

# Page: Profile Sharing and Import/Export

# Profile Sharing and Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/export.go](pkg/workingset/export.go)
- [pkg/workingset/import.go](pkg/workingset/import.go)
- [pkg/workingset/pull.go](pkg/workingset/pull.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/testdata/invalid-type.yaml](pkg/workingset/testdata/invalid-type.yaml)
- [pkg/workingset/testdata/invalid-yaml.yaml](pkg/workingset/testdata/invalid-yaml.yaml)
- [pkg/workingset/testdata/legacy-catalog.yaml](pkg/workingset/testdata/legacy-catalog.yaml)
- [pkg/workingset/testdata/server.json](pkg/workingset/testdata/server.json)
- [pkg/workingset/testdata/server.yaml](pkg/workingset/testdata/server.yaml)

</details>



This page documents how profiles (working sets) are serialized to files, deserialized from files, and exchanged via OCI registries. It also documents the `show` command's output format options, which use the same serialization layer.

For background on the profile data model and field semantics, see **4.1 Working Set Concepts**. For creating and managing profiles and their servers, see **4.2 Creating and Managing Profiles**. For how profiles are loaded into the gateway at runtime, see **4.7 Profile Integration with Gateway**. For OCI artifact storage shared with catalogs, see **5.5 OCI Artifact Storage**.

---

## Overview

Profiles can move between systems in two ways:

| Method | Commands | Scope |
|---|---|---|
| **File-based** | `export` / `import` | Local filesystem, `.yaml` or `.json` |
| **OCI registry** | `push` / `pull` | Any OCI-compatible registry |

The `show` command displays a profile using the same serialization format as file export, making it useful for inspection before exporting.

All four operations — `show`, `export`, `import`, `push`, `pull` — are registered as subcommands of `docker mcp profile` in [cmd/docker-mcp/commands/workingset.go:19-40]().

---

## Output Formats

Three output formats are defined in the system:

| Constant | CLI Value | Description |
|---|---|---|
| `OutputFormatJSON` | `json` | Indented JSON |
| `OutputFormatYAML` | `yaml` | YAML |
| `OutputFormatHumanReadable` | `human` | Same rendering as YAML; default for most commands |

The `SupportedFormats()` function returns the allowed values as strings for use in CLI flag validation.

### Format: `show` Command

**Code entity map: `show` command**

```mermaid
flowchart LR
  CLI["\"docker mcp profile show\""]
  cobra["showWorkingSetCommand()\ncmd/docker-mcp/commands/workingset.go"]
  Show["workingset.Show()\npkg/workingset/show.go"]
  dao["dao.GetWorkingSet()\npkg/db/workingset.go"]
  marshal["json.MarshalIndent()\nyaml.Marshal()"]
  yq["ApplyYqExpression()\npkg/workingset/format.go"]
  stdout["stdout"]

  CLI --> cobra
  cobra --> Show
  Show --> dao
  Show --> marshal
  marshal --> yq
  yq --> stdout
```

Sources: [cmd/docker-mcp/commands/workingset.go:27-32](), [pkg/workingset/server.go:215-221]()

The `Show` function accepts a `format OutputFormat`, a `showClients bool` flag, and a `yqExpr string`. Its behavior:

1. Loads the working set from the database via `dao.GetWorkingSet` [pkg/workingset/server.go:108-114]().
2. Attaches policy information if a policy client is available.
3. Marshals the result as JSON or YAML, wrapping in a `WithOptions` struct if `--clients` is set.
4. Optionally applies a `yq` expression via `ApplyYqExpression` before printing.

The `WithOptions` struct inlines the `WorkingSet` and adds a `Clients` map when `--clients` is passed, which resolves which AI clients are connected to this profile.

#### `--yq` Flag

The `--yq` flag on `show` passes a yq expression through `ApplyYqExpression`. It selects the appropriate decoder/encoder pair (JSON or YAML) and evaluates the expression using the `yqlib` library. For example, the catalog `show` command uses `del(.servers[].tools, .servers[].snapshot.server.tools)` internally for the `--no-tools` flag [cmd/docker-mcp/commands/catalog_next.go:172-172]().

#### `show` CLI Flags

```bash
docker mcp profile show <profile-id>
    [--format json|yaml|human]   # default: human
    [--clients]                  # include connected client info
    [--yq <expression>]          # filter output with a yq expression
```

---

## Export to File

**Code entity map: `export` command**

```mermaid
flowchart LR
  CLI["\"docker mcp profile export\""]
  cobra["exportWorkingSetCommand()\ncmd/docker-mcp/commands/workingset.go"]
  Export["workingset.Export()\npkg/workingset/export.go"]
  dao["dao.GetWorkingSet()\npkg/db/workingset.go"]
  marshal["yaml.Marshal() or\njson.MarshalIndent()"]
  file["output file\n(.yaml or .json)"]

  CLI --> cobra
  cobra --> Export
  Export --> dao
  Export --> marshal
  marshal --> file
```

Sources: [cmd/docker-mcp/commands/workingset.go:27-27](), [pkg/workingset/export.go:17-48]()

The `Export` function in [pkg/workingset/export.go:17-48]():

1. Fetches the working set from the database by ID via `dao.GetWorkingSet` [pkg/workingset/export.go:18-24]().
2. Converts it to the `WorkingSet` struct via `NewFromDb` [pkg/workingset/export.go:26-26]().
3. Detects the target format from the file extension (`.yaml`/`.yml` → YAML, `.json` → JSON) [pkg/workingset/export.go:29-35]().
4. Writes the serialized bytes to the file with mode `0644` [pkg/workingset/export.go:40-43]().

If the file extension is neither `.yaml`/`.yml` nor `.json`, it returns an error: `unsupported file extension: <ext>, must be .yaml or .json` [pkg/workingset/export.go:34-34]().

**Usage:**

```bash
# Export as YAML
docker mcp profile export dev-tools ./dev-tools.yaml

# Export as JSON
docker mcp profile export dev-tools ./dev-tools.json
```

> **Note:** The exported file includes the full `WorkingSet` struct including server snapshots. Secrets metadata (provider names) are included but secret values are never stored in the profile.

---

## Import from File

**Code entity map: `import` command**

```mermaid
flowchart LR
  CLI["\"docker mcp profile import\""]
  cobra["importWorkingSetCommand()\ncmd/docker-mcp/commands/workingset.go"]
  Import["workingset.Import()\npkg/workingset/import.go"]
  file["input file\n(.yaml or .json)"]
  unmarshal["yaml.Unmarshal() or\njson.Unmarshal()"]
  ResolveSnapshot["ResolveSnapshot()\npkg/workingset/server.go"]
  RegisterOAuth["RegisterOAuthProvidersForServers()"]
  Validate["workingSet.Validate()"]
  dao["dao.CreateWorkingSet()\nor dao.UpdateWorkingSet()"]

  CLI --> cobra
  cobra --> Import
  Import --> file
  file --> unmarshal
  unmarshal --> ResolveSnapshot
  ResolveSnapshot --> RegisterOAuth
  RegisterOAuth --> Validate
  Validate --> dao
```

Sources: [cmd/docker-mcp/commands/workingset.go:28-28](), [pkg/workingset/import.go:18-76]()

The `Import` function in [pkg/workingset/import.go:18-76]():

1. Reads the file via `os.ReadFile` [pkg/workingset/import.go:19-22]().
2. Unmarshals it based on extension (YAML or JSON) [pkg/workingset/import.go:25-35]().
3. For each server that lacks a `Snapshot`, resolves the snapshot by fetching metadata via `ResolveSnapshot` [pkg/workingset/import.go:38-46]().
4. Registers OAuth providers for all servers via `RegisterOAuthProvidersForServers` [pkg/workingset/import.go:48-48]().
5. Validates the working set via `workingSet.Validate()` [pkg/workingset/import.go:50-52]().
6. **Upsert behavior:** Checks if a working set with the same ID already exists [pkg/workingset/import.go:56-59]().
   - If not found (`sql.ErrNoRows`): calls `dao.CreateWorkingSet` [pkg/workingset/import.go:62-65]().
   - If found: calls `dao.UpdateWorkingSet` [pkg/workingset/import.go:67-70]().

**Usage:**

```bash
# Import from YAML
docker mcp profile import ./dev-tools.yaml
```

---

## Push to OCI Registry

The `push` command serializes a profile and stores it as an OCI artifact.

```mermaid
flowchart LR
  CLI["\"docker mcp profile push\""]
  cobra["pushWorkingSetCommand()\ncmd/docker-mcp/commands/workingset.go"]
  Push["workingset.Push()\npkg/workingset"]
  dao["dao.GetWorkingSet()"]
  oci["OCI registry\n(docker.io, ghcr.io, etc.)"]

  CLI --> cobra
  cobra --> Push
  Push --> dao
  Push --> oci
```

Sources: [cmd/docker-mcp/commands/workingset.go:31-31]()

The profile is stored as an OCI artifact with a specific artifact type defined by `MCPWorkingSetArtifactType` [pkg/workingset/pull.go:23-23]().

**Usage:**

```bash
docker mcp profile push dev-tools myorg/dev-tools:latest
```

---

## Pull from OCI Registry

The `pull` command fetches a profile from an OCI registry and creates it in the local database.

```mermaid
flowchart LR
  CLI["\"docker mcp profile pull\""]
  cobra["pullWorkingSetCommand()\ncmd/docker-mcp/commands/workingset.go"]
  Pull["workingset.Pull()\npkg/workingset/pull.go"]
  ociService["oci.ReadArtifact()\npkg/oci"]
  dao["dao.CreateWorkingSet()"]

  CLI --> cobra
  cobra --> Pull
  Pull --> ociService
  Pull --> dao
```

Sources: [cmd/docker-mcp/commands/workingset.go:32-32](), [pkg/workingset/pull.go:13-60]()

The `Pull` function in [pkg/workingset/pull.go:13-60]():
1. Reads the artifact using `oci.ReadArtifact[WorkingSet]` [pkg/workingset/pull.go:23-23]().
2. Generates a local ID via `createWorkingSetID` [pkg/workingset/pull.go:28-31]().
3. Resolves snapshots for servers missing them [pkg/workingset/pull.go:35-43]().
4. Registers OAuth providers [pkg/workingset/pull.go:45-45]().
5. Persists the profile via `dao.CreateWorkingSet` [pkg/workingset/pull.go:51-54]().

---

## Profile File Format

Both `export` and `import` share the same file format. The canonical structure uses the `WorkingSet` and `Server` structs.

### Field Reference

| Field | Type | Description |
|---|---|---|
| `version` | integer | Format version (currently `1` or `2`). |
| `id` | string | Unique identifier for the profile. |
| `name` | string | Human-readable display name. |
| `servers` | array | List of server entries. |
| `servers[].type` | string | `image`, `registry`, `remote`, or `file`. |
| `servers[].image` | string | OCI image reference (for `type: image`). |
| `servers[].snapshot`| object | Cached server metadata (name, tools, etc.). |
| `secrets` | map | Map of secret configurations keyed by name. |

Sources: [pkg/workingset/export.go:26-35](), [pkg/workingset/import.go:24-35](), [pkg/workingset/testdata/legacy-catalog.yaml:1-24]()

---

## DCR Cleanup on Server Removal

When a server is removed from a profile, the system performs a cleanup of "Orphaned" Dynamic Client Registration (DCR) entries.

```mermaid
flowchart TD
  Remove["RemoveServers()\npkg/workingset/server.go"]
  Cleanup["CleanupOrphanedDCREntries()\npkg/workingset/server.go"]
  ListWS["dao.ListWorkingSets()"]
  CheckInUse{"Is server in\nany profile?"}
  CheckAuth{"Is user still\nauthorized?"}
  DeleteDCR["DeleteDCRClient()"]

  Remove --> Cleanup
  Cleanup --> ListWS
  ListWS --> CheckInUse
  CheckInUse -- No --> CheckAuth
  CheckAuth -- No --> DeleteDCR
  CheckInUse -- Yes --> Skip["Skip Cleanup"]
  CheckAuth -- Yes --> Skip
```

Sources: [pkg/workingset/server.go:152-152](), [pkg/workingset/server.go:172-213]()

The `doCleanupOrphanedDCREntries` function ensures that OAuth entries don't accumulate for servers no longer in use, unless the user is still authorized for that application [pkg/workingset/server.go:196-208](). This behavior is verified in [pkg/workingset/dcr_cleanup_test.go:67-95]().

---

# Page: Profile Integration with Gateway

# Profile Integration with Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [cmd/docker-mcp/commands/client.go](cmd/docker-mcp/commands/client.go)
- [cmd/docker-mcp/commands/config.go](cmd/docker-mcp/commands/config.go)
- [cmd/docker-mcp/commands/tools.go](cmd/docker-mcp/commands/tools.go)
- [cmd/docker-mcp/commands/version.go](cmd/docker-mcp/commands/version.go)
- [pkg/catalog_next/list.go](pkg/catalog_next/list.go)
- [pkg/catalog_next/list_test.go](pkg/catalog_next/list_test.go)
- [pkg/gateway/activateprofile.go](pkg/gateway/activateprofile.go)
- [pkg/gateway/configuration.go](pkg/gateway/configuration.go)
- [pkg/gateway/configuration_workingset.go](pkg/gateway/configuration_workingset.go)
- [pkg/gateway/createprofile.go](pkg/gateway/createprofile.go)
- [pkg/gateway/findmcps.go](pkg/gateway/findmcps.go)
- [pkg/gateway/findmcps_test.go](pkg/gateway/findmcps_test.go)
- [pkg/gateway/policy_test.go](pkg/gateway/policy_test.go)
- [pkg/gateway/project/project.go](pkg/gateway/project/project.go)
- [pkg/gateway/project/project_test.go](pkg/gateway/project/project_test.go)

</details>



## Purpose and Scope

This document explains how profiles (working sets) integrate with the MCP Gateway runtime. It covers the loading of profiles via the `WorkingSetConfiguration` system, the resolution of server snapshots, and the runtime activation of profiles. It also details specific integrations for clients like Claude Code that utilize local `profiles.json` files for project-specific configurations.

For information about profile management commands (create, show, list, etc.), see [4.2 Creating and Managing Profiles](). For the underlying data model, see [4.1 Working Set Concepts]().

---

## Profile-based vs Legacy Configuration Mode

The gateway supports two configuration modes, determined by the presence of the `--profile` flag or other legacy configuration options.

### Mode Selection Logic

When `docker mcp gateway run` is invoked, the gateway determines which configuration mode to use based on the `profiles` feature flag and command-line arguments:

| Condition | Configuration Mode | Configurator |
|-----------|-------------------|--------------|
| `--profile` flag provided | Profile mode | `WorkingSetConfiguration` |
| Legacy flags used (`--servers`, `--catalog`, etc.) | Legacy mode | `FileBasedConfiguration` |
| No flags provided + profiles feature enabled | Default profile mode | `WorkingSetConfiguration` with profile ID "default" |
| No flags provided + profiles feature disabled | Legacy mode | `FileBasedConfiguration` |

**Sources:** [cmd/docker-mcp/commands/gateway.go:71-88]()

### Mutual Exclusivity

Profile mode and legacy mode are mutually exclusive. Using `--profile` with any legacy configuration flags results in an error [cmd/docker-mcp/commands/gateway.go:78-80]().

---

## WorkingSetConfiguration Data Flow

The `WorkingSetConfiguration` class is responsible for translating a profile stored in the database into a runtime `Configuration` object used by the Gateway.

### Initialization and Read Logic

The `Read` function initializes a database DAO and performs migrations from legacy files before invoking `readOnce` to load the specific profile [pkg/gateway/configuration_workingset.go:35-47]().

### The readOnce Process

1.  **Fetch Profile**: Retrieves the `WorkingSet` from the database using the provided ID [pkg/gateway/configuration_workingset.go:59-70]().
2.  **Resolve Snapshots**: Calls `EnsureSnapshotsResolved` to ensure all server metadata (tools, schemas) are available, fetching from OCI if necessary [pkg/gateway/configuration_workingset.go:74-76]().
3.  **Secret URI Generation**: Builds `se://` URIs for secrets and OAuth providers using `BuildSecretsURIs` [pkg/gateway/configuration_workingset.go:80-95]().
4.  **Catalog Integration**: Loads all available catalogs to populate servers for dynamic tools (if `DynamicTools` is enabled) [pkg/gateway/configuration_workingset.go:104-115]().
5.  **Configuration Mapping**: Maps `workingset.Server` objects (Image, Remote, or Registry types) into the `Configuration.servers` map [pkg/gateway/configuration_workingset.go:117-138]().

### Natural Language to Code Entity Space: Configuration Loading

The following diagram maps the logical steps of loading a profile to the specific code entities in `pkg/gateway/configuration_workingset.go`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Profile from DB"]
        B["Ensure Server Metadata is Local"]
        C["Map Secrets to URIs"]
        D["Merge Catalog Servers"]
    end

    subgraph "Code Entity Space (pkg/gateway/configuration_workingset.go)"
        A1["dao.GetWorkingSet(ctx, c.config.WorkingSet)"]
        B1["workingSet.EnsureSnapshotsResolved(ctx, c.ociService)"]
        C1["BuildSecretsURIs(ctx, configs)"]
        D1["c.readAllCatalogServers(ctx, dao)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```

**Sources:** [pkg/gateway/configuration_workingset.go:59-152]()

---

## Automatic Profile Loading for Claude Code

The Gateway includes a specific integration for "Claude Code" clients. When a client identifies as `claude-code` during the MCP `initialize` handshake, the Gateway attempts to load and activate profiles from a local `profiles.json` file.

### Project-Specific Profile Loading

The `LoadProfilesForClient` function handles the detection and activation [pkg/gateway/project/project.go:157-161](). It searches the current working directory for a `profiles.json` file [pkg/gateway/project/project.go:26-41]().

### Activation Flow

1.  **Detection**: Checks `Implementation.Name == "claude-code"` [pkg/gateway/project/project.go:134-136]().
2.  **Loading**: Reads `profiles.json` which maps profile names to `WorkingSet` data [pkg/gateway/project/project.go:16-18]().
3.  **Activation**: For each profile found, the Gateway calls `ActivateProfile` to merge these servers into the active session [pkg/gateway/project/project.go:174-182]().

### Natural Language to Code Entity Space: Claude Code Integration

```mermaid
sequenceDiagram
    participant Client as "Claude Code Client"
    participant Project as "pkg/gateway/project"
    participant Gateway as "pkg/gateway/Gateway"
    participant DB as "pkg/db/DAO"

    Client->>Gateway: initialize(clientInfo: "claude-code")
    Gateway->>Project: LoadProfilesForClient(ctx, clientInfo, g)
    Project->>Project: LoadProfiles(ctx) -> "profiles.json"
    Project->>Gateway: ActivateProfile(ctx, workingset)
    Gateway->>Gateway: convertWorkingSetToConfiguration(ctx, ws)
    Gateway->>Gateway: Validate Servers (Secrets & Config)
    Gateway->>Gateway: reloadServerCapabilities(serverName)
```

**Sources:** [pkg/gateway/project/project.go:157-191](), [pkg/gateway/activateprofile.go:97-130]()

---

## Runtime Profile Activation

The `ActivateProfile` function allows adding a profile's servers to a running Gateway instance without a restart.

### Validation and Merging

Before activation, the Gateway performs several checks:
*   **Duplicate Check**: Servers already active are skipped [pkg/gateway/activateprofile.go:110-116]().
*   **Secret Validation**: Ensures all required secrets for the new servers are present in the profile's secret configuration [pkg/gateway/activateprofile.go:138-142]().
*   **Config Validation**: Validates server configuration against the JSON schema provided in the server snapshot [pkg/gateway/activateprofile.go:145-207]().

### Capability Reloading

Once validated, the Gateway pulls any required Docker images and reloads capabilities (tools, prompts, resources) for the new servers [pkg/gateway/activateprofile.go:215-220]().

**Sources:** [pkg/gateway/activateprofile.go:97-225]()

---

## Dynamic Profile Creation

The Gateway provides an MCP tool, `mcp-create-profile`, which allows a client to persist the current Gateway state into a new profile [pkg/gateway/createprofile.go:19-20]().

### State Capture Process

1.  **Server Selection**: It iterates through `g.configuration.serverNames` and captures servers that have either a Docker image or a remote endpoint [pkg/gateway/createprofile.go:55-79]().
2.  **Snapshotting**: It embeds the current `catalog.Server` metadata into a `ServerSnapshot` within the new profile [pkg/gateway/createprofile.go:101-103]().
3.  **Persistence**: The profile is saved to the SQLite database via `dao.CreateWorkingSet` or `dao.UpdateWorkingSet` [pkg/gateway/createprofile.go:165-175]().
4.  **Claude Code Sync**: If the client is Claude Code, the profile is also saved to the local `profiles.json` file [pkg/gateway/createprofile.go:177-180]().

**Sources:** [pkg/gateway/createprofile.go:19-214](), [pkg/gateway/project/project.go:71-131]()

---

## Summary of Configuration Structures

| Structure | Purpose | File Reference |
| :--- | :--- | :--- |
| `Configuration` | Runtime state of active servers, tools, and secrets | [pkg/gateway/configuration.go:29-41]() |
| `WorkingSet` | Persisted group of servers and their settings | [pkg/workingset/workingset.go]() |
| `ProfilesConfig` | Map of profile names to `WorkingSet` used in `profiles.json` | [pkg/gateway/project/project.go:18]() |

**Sources:** [pkg/gateway/configuration.go:29-41](), [pkg/gateway/project/project.go:18-18]()

---

# Page: Catalog Management

# Catalog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/catalog_next/catalog.go](pkg/catalog_next/catalog.go)
- [pkg/catalog_next/catalog_test.go](pkg/catalog_next/catalog_test.go)
- [pkg/catalog_next/pull.go](pkg/catalog_next/pull.go)
- [pkg/catalog_next/show.go](pkg/catalog_next/show.go)
- [pkg/catalog_next/show_test.go](pkg/catalog_next/show_test.go)
- [pkg/db/catalog.go](pkg/db/catalog.go)
- [pkg/db/catalog_test.go](pkg/db/catalog_test.go)
- [pkg/db/migrations/006_pull_record.up.sql](pkg/db/migrations/006_pull_record.up.sql)
- [pkg/db/pull_record.go](pkg/db/pull_record.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/format.go](pkg/workingset/format.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show.go](pkg/workingset/show.go)

</details>



This document covers the catalog management system in Docker MCP Gateway. Catalogs are collections of MCP server definitions that can be created, shared, and distributed via OCI registries. The system provides sophisticated pull strategies, server management operations, and integration with profiles (WorkingSets).

For information about how catalogs relate to profiles, see [Profile and Working Set Management](#4). For details about the legacy catalog system, see [Legacy vs Modern Catalogs](#5.6).

## Overview

Catalogs are collections of **available** MCP server definitions that can be:

- Created from profiles, legacy catalogs, community registries, or server references [cmd/docker-mcp/commands/catalog_next.go:48-53]()
- Stored locally in a SQLite database with OCI artifact support [pkg/catalog_next/catalog.go:109-145]()
- Pushed to and pulled from OCI registries for sharing [pkg/catalog_next/push.go:1-50](), [pkg/catalog_next/pull.go:1-38]()
- Used as sources when adding servers to profiles [pkg/workingset/server.go:47-53]()
- Updated with sophisticated pull strategies (missing, always, duration-based, etc.) [pkg/catalog_next/catalog.go:199-216]()

Catalogs are **decoupled from profiles**: a catalog defines what servers are available, while profiles define which servers are actually used together. This separation enables:

1. **Library of Definitions**: Maintain server definitions without activating them.
2. **Sharing**: Distribute catalogs via OCI registries.
3. **Versioning**: Tag catalogs with versions (e.g., `myorg/catalog:v1.0`) [cmd/docker-mcp/commands/catalog_next.go:123-145]().
4. **Reusability**: One catalog can supply servers to multiple profiles.

**Sources:** [pkg/catalog_next/catalog.go:16-70](), [cmd/docker-mcp/commands/catalog_next.go:17-33](), [docs/profiles.md:5-16]()

## Catalog System Architecture

**Catalog Data Model**

The modern catalog system uses a database-backed architecture with OCI artifact support. The core data structures defined in `pkg/catalog_next/catalog.go` are:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Catalog` | In-memory representation | `Ref`, `Source`, `Title`, `Servers[]`, `Policy` |
| `CatalogWithDigest` | Catalog with content hash | Extends `Catalog` with `Digest` field |
| `CatalogSummary` | List view for CLI | `Ref`, `Digest`, `Title`, `Policy` |
| `CatalogArtifact` | OCI artifact payload | `Title`, `Servers[]` |
| `Server` | Server definition in catalog | `Type`, `Tools[]`, `Snapshot` |

**Code Entity Bridge: Catalog Storage**

The following diagram associates the logical catalog concepts with the specific code entities that handle them.

```mermaid
graph TB
    subgraph "Database Entities (pkg/db)"
        DB_Catalog["db.Catalog struct<br/>Ref, Digest, Title, Source"]
        DB_Server["db.CatalogServer struct<br/>ServerType, Snapshot, Image"]
        DB_Pull["db.PullRecord struct<br/>Ref, FirstPulled"]
    end
    
    subgraph "Logic Entities (pkg/catalog_next)"
        Logic_Catalog["catalognext.Catalog struct<br/>NewFromDb(), ToDb()"]
        Logic_Server["catalognext.Server struct<br/>Type, Snapshot, Policy"]
        Pull_Eval["PullOptionEvaluator class<br/>Evaluate()"]
    end
    
    subgraph "OCI Space (pkg/oci)"
        OCI_Art["CatalogArtifact struct<br/>application/vnd.mcp.catalog.v1+yaml"]
        OCI_Svc["oci.Service interface<br/>ReadArtifact(), WriteArtifact()"]
    end

    Logic_Catalog -- "ToDb()" --> DB_Catalog
    DB_Catalog -- "NewFromDb()" --> Logic_Catalog
    Logic_Catalog -- "Validate()" --> Logic_Server
    OCI_Art -- "ReadArtifact()" --> Logic_Catalog
    Pull_Eval -- "checks" --> DB_Pull
```

**Sources:** [pkg/catalog_next/catalog.go:16-145](), [pkg/db/catalog.go:1-50](), [pkg/db/pull_record.go:1-15]()

## Catalog Creation and Sources

Catalogs can be created from multiple sources. The `catalognext.Create` function acts as the central coordinator for these operations [pkg/catalog_next/create.go:1-200]().

**Natural Language to Code: Catalog Sources**

This diagram maps user-facing creation sources to the internal prefix constants used to track origin.

```mermaid
graph LR
    User_Cmd["'docker mcp catalog create'"] -- "--from-profile" --> WS_Src["SourcePrefixWorkingSet<br/>'profile:'"]
    User_Cmd -- "--from-legacy-catalog" --> Leg_Src["SourcePrefixLegacyCatalog<br/>'legacy-catalog:'"]
    User_Cmd -- "--from-community-registry" --> Reg_Src["SourcePrefixRegistry<br/>'registry:'"]
    User_Cmd -- "--server" --> OCI_Src["SourcePrefixOCI<br/>'oci:'"]

    WS_Src --> DB["dao.UpsertCatalog()"]
    Leg_Src --> DB
    Reg_Src --> DB
    OCI_Src --> DB
```

**Creation Logic Details:**
- **From Profile**: Extracts server snapshots from an existing `db.WorkingSet` [cmd/docker-mcp/commands/catalog_next.go:111]().
- **From Community Registry**: Converts servers from the official MCP registry format (including OCI and PyPI package resolution) [cmd/docker-mcp/commands/catalog_next.go:113]().
- **Server References**: Resolves individual strings (e.g., `docker://`, `file://`) using `workingset.ResolveServersFromString` [pkg/workingset/server.go:48]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:36-121](), [pkg/catalog_next/catalog.go:43-49](), [pkg/workingset/server.go:25-53]()

## Pull Options and Update Strategy

The gateway uses a sophisticated pull system to manage catalog updates. These options are parsed by the `PullOptionEvaluator` [pkg/catalog_next/catalog.go:223-233]().

| Option | Behavior |
|--------|----------|
| `missing` | Pull only if the catalog is not in the local database. |
| `never` | Skip all remote checks. |
| `always` | Pull from the registry every time the catalog is accessed. |
| `initial` | Pull only if the catalog has never been pulled (tracked in `pull_record` table). |
| `exists` | Pull only if the catalog already exists locally. |
| `duration` | Appending `@<duration>` (e.g., `exists@6h`) forces a pull if the local copy is older than the specified interval. |

**Sources:** [pkg/catalog_next/catalog.go:199-233](), [pkg/catalog_next/show.go:32-79](), [pkg/db/pull_record.go:26-34]()

## Catalog Operations

The CLI provides a suite of commands for managing the catalog lifecycle [cmd/docker-mcp/commands/catalog_next.go:17-34]().

### Core Commands
- **ls**: Lists all catalogs stored in the local database [cmd/docker-mcp/commands/catalog_next.go:26]().
- **show**: Displays the detailed YAML/JSON definition of a catalog, including its servers and tools [pkg/catalog_next/show.go:21-114]().
- **push/pull**: Synchronizes local catalogs with OCI registries [pkg/catalog_next/pull.go:17-38](), [pkg/catalog_next/push.go:1-50]().
- **tag**: Creates a new reference for an existing catalog [cmd/docker-mcp/commands/catalog_next.go:123-145]().
- **server add/remove**: Modifies the list of servers within a specific catalog [pkg/catalog_next/server.go:267-427]().

### Server Snapshots
When a catalog is pulled or created, the system generates a `ServerSnapshot`. This snapshot captures the state of the server (its tools, name, and configuration requirements) so the gateway can function even if the original source is offline [pkg/catalog_next/pull.go:59-73]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:17-34](), [pkg/catalog_next/catalog.go:69-70](), [pkg/catalog_next/show.go:88-114]()

## OCI Artifact Storage

Catalogs are stored as OCI artifacts with the media type `application/vnd.mcp.catalog.v1+yaml` [pkg/catalog_next/pull.go:47]().

1. **Serialization**: The `CatalogArtifact` struct is marshaled to YAML [pkg/catalog_next/catalog.go:147-149]().
2. **Digest**: A content-addressable digest is generated from the YAML payload [pkg/catalog_next/catalog.go:133-145]().
3. **Storage**: The artifact is pushed to a standard OCI registry, making it shareable across different MCP Gateway installations.

**Sources:** [pkg/catalog_next/catalog.go:16-32](), [pkg/catalog_next/pull.go:41-56](), [pkg/oci/artifact.go]()

## Legacy vs Modern Catalogs

The gateway is transitioning from a file-based system to a database-backed system.

- **Legacy Catalogs**: Simple JSON files typically served over HTTP. The gateway can still import these via the `--from-legacy-catalog` flag during creation [cmd/docker-mcp/commands/catalog_next.go:71-72]().
- **Modern Catalogs**: Database-backed, supporting OCI distribution, versioning, and complex pull strategies.

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:40-41](), [pkg/catalog_next/catalog.go:45]()

## Registry Server Conversion

The gateway includes logic to convert servers from the **MCP Community Registry** into the internal catalog format.

- **OCI Packages**: Directly converted to `image` type servers [pkg/catalog_next/catalog.go:63-64]().
- **PyPI Packages**: Optionally included using the `--include-pypi` flag [cmd/docker-mcp/commands/catalog_next.go:91-93]().
- **Validation**: Converted servers undergo validation to ensure unique names and valid snapshots [pkg/catalog_next/catalog.go:164-197]().

**Sources:** [cmd/docker-mcp/commands/catalog_next.go:113-118](), [pkg/catalog_next/catalog.go:72-93](), [pkg/registryapi/client.go]()

---

# Page: Catalog System Architecture

# Catalog System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/database/README.md](docs/database/README.md)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/catalog_next/catalog.go](pkg/catalog_next/catalog.go)
- [pkg/catalog_next/catalog_test.go](pkg/catalog_next/catalog_test.go)
- [pkg/catalog_next/pull.go](pkg/catalog_next/pull.go)
- [pkg/catalog_next/show.go](pkg/catalog_next/show.go)
- [pkg/catalog_next/show_test.go](pkg/catalog_next/show_test.go)
- [pkg/db/catalog.go](pkg/db/catalog.go)
- [pkg/db/catalog_test.go](pkg/db/catalog_test.go)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/migrations/006_pull_record.up.sql](pkg/db/migrations/006_pull_record.up.sql)
- [pkg/db/pull_record.go](pkg/db/pull_record.go)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)
- [pkg/workingset/format.go](pkg/workingset/format.go)
- [pkg/workingset/show.go](pkg/workingset/show.go)

</details>



This document describes the technical architecture of the catalog system, including its data model, storage mechanisms (database and OCI), and how catalogs relate to profiles. Catalogs are collections of MCP server definitions that can be pulled from OCI registries, created from various sources, and referenced by profiles. This page focuses on the core data structures and storage architecture.

## Data Model

### Core Structures

The catalog system uses three primary types defined in `pkg/catalog_next/catalog.go`:

```mermaid
classDiagram
    class CatalogArtifact {
        +string Title
        +[]Server Servers
        +Digest() string
    }
    
    class Catalog {
        +string Ref
        +string Source
        +CatalogArtifact (inline)
        +Decision Policy
        +FindServer(name) Server
        +Validate() error
    }
    
    class CatalogWithDigest {
        +Catalog (inline)
        +string Digest
    }
    
    class Server {
        +ServerType Type
        +[]string Tools
        +Decision Policy
        +string Source
        +string Image
        +string Endpoint
        +ServerSnapshot Snapshot
    }
    
    class ServerSnapshot {
        +catalog.Server Server
    }
    
    Catalog *-- CatalogArtifact
    CatalogWithDigest *-- Catalog
    Catalog "1" *-- "many" Server
    Server "1" *-- "0..1" ServerSnapshot
```

**Catalog Reference Format**

The `Ref` field follows OCI reference conventions: `[registry/]repository[:tag]`. Examples:
- `mcp/community-registry:latest` [pkg/catalog_next/catalog.go:52]()
- `myorg/team-catalog:v1.0`

**Sources:** [pkg/catalog_next/catalog.go:16-70](), [pkg/catalog_next/catalog.go:52]()

### Server Types

Catalogs support three distinct server types, each with type-specific fields. These are validated using struct tags at [pkg/catalog_next/catalog.go:54-67]():

| ServerType | Required Field | Description | Code Identifier |
|------------|---------------|-------------|-----------------|
| `image` | `Image` | OCI image reference | `workingset.ServerTypeImage` |
| `remote` | `Endpoint` | HTTP/SSE endpoint URL | `workingset.ServerTypeRemote` |
| `registry` | `Source` | MCP Registry URL | `workingset.ServerTypeRegistry` |

**Sources:** [pkg/catalog_next/catalog.go:54-70](), [pkg/catalog_next/catalog.go:164-181]()

### Server Snapshots

Each server in a catalog may have a `Snapshot` field containing the full server metadata resolved at catalog creation time. This allows the Gateway to know the server's capabilities (tools, prompts, etc.) without having to run it first.

```mermaid
graph TB
    subgraph "Snapshot System"
        Server["Server in Catalog"]
        Snapshot["ServerSnapshot"]
        Metadata["catalog.Server Metadata"]
        
        Server -->|"contains"| Snapshot
        Snapshot -->|"wraps"| Metadata
    end
    
    subgraph "Metadata Fields"
        Name["Name"]
        Title["Title"]
        Description["Description"]
        Tools["Tools[]"]
        Config["ConfigSchema"]
        Secrets["SecretsSchema"]
        OAuth["OAuthConfig"]
    end
    
    Metadata -.->|"includes"| Name
    Metadata -.->|"includes"| Title
    Metadata -.->|"includes"| Description
    Metadata -.->|"includes"| Tools
    Metadata -.->|"includes"| Config
    Metadata -.->|"includes"| Secrets
    Metadata -.->|"includes"| OAuth
```

Snapshots are resolved differently by server type:
- **Image servers**: Metadata is extracted from OCI image labels during the pull process at [pkg/catalog_next/pull.go:65-69]().
- **Registry servers**: Currently placeholders in the resolution logic [pkg/catalog_next/pull.go:71]().

**Sources:** [pkg/catalog_next/catalog.go:69](), [pkg/catalog_next/pull.go:59-73](), [pkg/catalog/types.go:21-47]()

## Storage Architecture

Catalogs use a dual-storage model: database storage for local operations and OCI artifact storage for distribution.

### Database Storage (SQLite)

The database schema for catalogs is managed in `pkg/db/`. The `CatalogDAO` interface defines the operations for persisting and retrieving catalog data.

```mermaid
erDiagram
    "db.Catalog" ||--o{ "db.CatalogServer" : contains
    
    "db.Catalog" {
        text ref PK
        text digest
        text title
        text source
        datetime last_updated
    }
    
    "db.CatalogServer" {
        integer id PK
        text catalog_ref FK
        text server_type
        text tools
        text source
        text image
        text endpoint
        text snapshot
    }
```

The `UpsertCatalog` operation replaces the entire catalog and its associated servers in a single transaction to ensure atomicity.

**Sources:** [pkg/db/db.go:29-31](), [pkg/catalog_next/catalog.go:110-145](), [docs/database/README.md:5-17]()

### OCI Artifact Storage

Catalogs are distributed as OCI artifacts using a custom media type: `application/vnd.docker.mcp.catalog.v1+json` (defined as `MCPCatalogArtifactType`).

**Pull Process**

When `Pull` is called at [pkg/catalog_next/pull.go:17]():
1. The OCI reference is parsed.
2. `oci.ReadArtifact` is used to download the `CatalogArtifact` [pkg/catalog_next/pull.go:47]().
3. Image server snapshots are resolved if missing [pkg/catalog_next/pull.go:65]().
4. The catalog is validated [pkg/catalog_next/pull.go:75]().
5. The catalog is converted to the database format and upserted via `dao.UpsertCatalog` [pkg/catalog_next/pull.go:84]().
6. A pull record is created to track the update history [pkg/catalog_next/pull.go:89]().

**Sources:** [pkg/catalog_next/pull.go:17-95](), [pkg/catalog_next/catalog.go:147-149]()

### Digest Computation

The catalog digest is a content-based hash computed from the `CatalogArtifact` fields (Title and Servers). It is used to detect if a catalog has changed on the remote registry before performing an expensive pull operation.

**Sources:** [pkg/catalog_next/catalog.go:147-149](), [pkg/catalog_next/catalog_test.go:111-134]()

## Relationship to Profiles

Profiles (also known as Working Sets) reference servers defined in catalogs.

### Server Resolution and Copying

When a server is added to a profile from a catalog (e.g., via `catalog://ref/server-name`), the system performs a "copy-on-add" operation:
1. The catalog is loaded from the database via `dao.GetCatalog`.
2. The specific server definition and its `Snapshot` are extracted.
3. A new server entry is created in the `workingset` (profile) containing these values.

This decoupling ensures that if a catalog is deleted or updated, existing profiles remain functional with their captured snapshots until the user explicitly chooses to update them.

**Sources:** [pkg/catalog_next/catalog.go:151-162](), [pkg/catalog_next/show.go:88-90]()

## Source Tracking

Catalogs track their origin via the `Source` field, which uses specific prefixes:

| Prefix | Source Type | Constant |
|--------|-------------|----------|
| `profile:` | Created from an existing profile | `SourcePrefixWorkingSet` |
| `legacy-catalog:` | Imported from the old `catalog.yaml` format | `SourcePrefixLegacyCatalog` |
| `oci:` | Pulled from an OCI registry | `SourcePrefixOCI` |
| `user:` | Manually created by user commands | `SourcePrefixUser` |
| `registry:` | Converted from the MCP Community Registry | `SourcePrefixRegistry` |

**Sources:** [pkg/catalog_next/catalog.go:43-49](), [pkg/catalog_next/pull.go:55]()

## Validation System

Before a catalog can be saved or pushed, it must pass validation logic in `Catalog.Validate()` [pkg/catalog_next/catalog.go:164]():

1. **Struct Validation**: Ensures all required fields (Title, Ref) are present and server types are valid.
2. **Unique Server Names**: Ensures no two servers in the same catalog share the same name [pkg/catalog_next/catalog.go:183-197]().
3. **Snapshot Integrity**: Validates that any provided server snapshots contain valid configuration schemas [pkg/catalog_next/catalog.go:174-181]().

**Sources:** [pkg/catalog_next/catalog.go:164-197](), [pkg/catalog_next/catalog_test.go:197-253]()

---

# Page: Catalog Creation and Sources

# Catalog Creation and Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/catalog/pypi.go](pkg/catalog/pypi.go)
- [pkg/catalog/pypi_test.go](pkg/catalog/pypi_test.go)
- [pkg/catalog/registry_to_catalog.go](pkg/catalog/registry_to_catalog.go)
- [pkg/catalog/registry_to_catalog_test.go](pkg/catalog/registry_to_catalog_test.go)
- [pkg/catalog_next/create.go](pkg/catalog_next/create.go)
- [pkg/catalog_next/create_test.go](pkg/catalog_next/create_test.go)
- [pkg/oci/types.go](pkg/oci/types.go)
- [pkg/registryapi/client.go](pkg/registryapi/client.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/registry_conversion_test.go](pkg/workingset/registry_conversion_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [test/mocks/registryapi.go](test/mocks/registryapi.go)

</details>



This page explains how catalogs are created from various sources: profiles, community registries, legacy catalogs, and direct server references. It details the transformation logic, source tracking, and the resolution process that converts different server formats into the unified catalog structure.

For information about catalog storage and OCI artifacts, see [5.5](). For details on catalog operations (list, show, push, pull), see [5.4]().

## Catalog Creation Overview

Catalogs can be created from four distinct sources, each with its own transformation pathway. The `Create` function in `pkg/catalog_next/create.go` serves as the unified entry point.

**Catalog Creation Flow**

```mermaid
graph TB
    CLI["docker mcp catalog create"]
    
    subgraph "Creation Sources"
        Profile["--from-profile<br/>Profile ID"]
        Community["--from-community-registry<br/>Registry Hostname"]
        Legacy["--from-legacy-catalog<br/>YAML/JSON URL"]
        Servers["--server<br/>URI References"]
    end
    
    subgraph "Transformation Functions"
        ProfFunc["createCatalogFromWorkingSet()"]
        CommFunc["createCatalogFromCommunityRegistry()"]
        LegFunc["createCatalogFromLegacyCatalog()"]
        ServFunc["addServersToCatalog()"]
    end
    
    subgraph "Resolution Layer"
        Transform["TransformToDocker()"]
        Resolve["ResolveServersFromString()"]
        Legacy2["ReadOne()"]
    end
    
    subgraph "Output"
        CatalogArtifact["Catalog Structure"]
        DBStorage["dao.UpsertCatalog()"]
    end
    
    CLI --> Profile
    CLI --> Community
    CLI --> Legacy
    CLI --> Servers
    
    Profile --> ProfFunc
    Community --> CommFunc
    Legacy --> LegFunc
    Servers --> ServFunc
    
    CommFunc --> Transform
    ServFunc --> Resolve
    LegFunc --> Legacy2
    
    ProfFunc --> CatalogArtifact
    CommFunc --> CatalogArtifact
    LegFunc --> CatalogArtifact
    ServFunc --> CatalogArtifact
    
    CatalogArtifact --> DBStorage
```

**Sources:** [pkg/catalog_next/create.go:24-98](), [cmd/docker-mcp/commands/catalog_next.go:36-115]()

## The Create Function

The core creation logic is handled by the `Create` function, which multiplexes between different source types:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `workingSetID` | `string` | Profile ID to copy servers from |
| `legacyCatalogURL` | `string` | URL to legacy catalog YAML/JSON |
| `communityRegistryRef` | `string` | Registry hostname (e.g., `registry.modelcontextprotocol.io`) |
| `servers` | `[]string` | URI references for direct server addition |
| `title` | `string` | Catalog display name (required for direct server addition) |

The function enforces mutual exclusivity—only one of `workingSetID`, `legacyCatalogURL`, or `communityRegistryRef` may be specified [cmd/docker-mcp/commands/catalog_next.go:87-89](). The `servers` parameter can be combined with any source or used standalone.

**Source Selection Logic**

```mermaid
graph TD
    Start["Create() called"]
    
    CheckWS{workingSetID<br/>provided?}
    CheckLegacy{legacyCatalogURL<br/>provided?}
    CheckComm{communityRegistryRef<br/>provided?}
    CheckTitle{title<br/>provided?}
    
    ProfPath["createCatalogFromWorkingSet()"]
    LegacyPath["createCatalogFromLegacyCatalog()"]
    CommPath["createCatalogFromCommunityRegistry()"]
    DirectPath["Create empty catalog<br/>with title"]
    
    Error["Error: title required"]
    
    AddServers["addServersToCatalog()"]
    Validate["catalog.Validate()"]
    Store["dao.UpsertCatalog()"]
    
    Start --> CheckWS
    CheckWS -->|Yes| ProfPath
    CheckWS -->|No| CheckLegacy
    CheckLegacy -->|Yes| LegacyPath
    CheckLegacy -->|No| CheckComm
    CheckComm -->|Yes| CommPath
    CheckComm -->|No| CheckTitle
    CheckTitle -->|Yes| DirectPath
    CheckTitle -->|No| Error
    
    ProfPath --> AddServers
    LegacyPath --> AddServers
    CommPath --> AddServers
    DirectPath --> AddServers
    
    AddServers --> Validate
    Validate --> Store
```

**Sources:** [pkg/catalog_next/create.go:24-98]()

## Creating from Profiles

Profiles (working sets) serve as a common source for catalogs. The `createCatalogFromWorkingSet` function retrieves a profile from the database and converts its servers to catalog format.

**Profile to Catalog Conversion**

```mermaid
graph LR
    subgraph "Profile Structure"
        Prof["WorkingSet"]
        ProfServers["Servers[]"]
        ProfConfig["Config map[string]any"]
        ProfSecrets["Secrets string"]
        ProfTools["Tools []string"]
    end
    
    subgraph "Conversion"
        Convert["workingSetServerToCatalogServer()"]
    end
    
    subgraph "Catalog Structure"
        Cat["Catalog"]
        CatServers["Servers[]"]
        SourceTag["Source: profile:<id>"]
        TitleField["Title: <profile-name>"]
    end
    
    Prof --> ProfServers
    ProfServers --> Convert
    
    Convert --> CatServers
    Prof --> TitleField
    Prof --> SourceTag
    
    CatServers --> Cat
    TitleField --> Cat
    SourceTag --> Cat
```

The conversion is straightforward—each `workingset.Server` is transformed into a `catalognext.Server` using the `workingSetServerToCatalogServer` function [pkg/catalog_next/create.go:191-200](). This preserves all server fields:

- `Type` (image, registry, remote)
- `Image` (for image servers)
- `Source` (for registry servers)
- `Endpoint` (for remote servers)
- `Tools` (tool allowlist)
- `Snapshot` (server metadata)

The catalog's `Source` field is set to `"profile:" + workingSetID` [pkg/catalog_next/create.go:139](), enabling source tracking.

**Sources:** [pkg/catalog_next/create.go:118-141](), [pkg/catalog_next/create.go:191-200]()

## Creating from Community Registry

The community registry (e.g., `registry.modelcontextprotocol.io`) provides a standardized server format that must be transformed into Docker's internal catalog format.

**Community Registry Import Pipeline**

```mermaid
graph TB
    subgraph "Registry API"
        API["registryapi.ListServers()"]
        Response["ServerResponse[]"]
    end
    
    subgraph "Transformation"
        Transform["catalog.TransformToDocker()"]
        
        subgraph "Package Types"
            OCIPkg["OCI + stdio"]
            PyPIPkg["PyPI + stdio"]
            RemotePkg["Remote SSE/HTTP"]
        end
        
        subgraph "Processing"
            VarExtract["collectVariables()"]
            SecretSep["separateSecretsAndConfig()"]
            BuildConfig["buildConfigSchema()"]
            BuildSecrets["buildSecrets()"]
        end
    end
    
    subgraph "Output"
        CatServer["catalog.Server"]
        Metadata["Metadata.Tags: [community]"]
    end
    
    API --> Response
    Response --> Transform
    
    Transform --> OCIPkg
    Transform --> PyPIPkg
    Transform --> RemotePkg
    
    OCIPkg --> VarExtract
    PyPIPkg --> VarExtract
    RemotePkg --> VarExtract
    
    VarExtract --> SecretSep
    SecretSep --> BuildConfig
    SecretSep --> BuildSecrets
    
    BuildConfig --> CatServer
    BuildSecrets --> CatServer
    OCIPkg --> CatServer
    
    CatServer --> Metadata
```

**Sources:** [pkg/catalog_next/create.go:212-296](), [pkg/catalog/registry_to_catalog.go:409-567]()

### Package Type Selection

The `TransformToDocker` function prioritizes package types in this order [pkg/catalog/registry_to_catalog.go:422-443]():

1. **OCI + stdio** - Docker images with stdio transport
2. **PyPI + stdio** - Python packages (if `includePyPI` is true)
3. **Remote** - SSE or streamable-http endpoints

Only one package type is selected per server. If no compatible package is found, the server is skipped with an `ErrIncompatibleServer` error [pkg/catalog/registry_to_catalog.go:18]().

**Sources:** [pkg/catalog/registry_to_catalog.go:422-443]()

### Variable Extraction and Interpolation

The transformation process extracts variables from multiple locations and restores interpolation syntax:

| Variable Location | Purpose | Example |
|-------------------|---------|---------|
| `PackageArguments.Variables` | Command-line args | `{workspace_path}` in arguments |
| `RuntimeArguments.Variables` | Docker runtime args | `{uid}:{gid}` in user flag |
| `EnvironmentVariables.Variables` | Environment config | `{log_level}` in LOG_LEVEL |
| `Remotes.Headers.Variables` | Remote server headers | `{api_key}` in Authorization |

Variables are categorized as either secrets (if `IsSecret: true`) or configuration values, then transformed [pkg/catalog/registry_to_catalog.go:113-126]():

- **Secrets**: `{api_key}` → `${API_KEY}` (uppercase env var reference) [pkg/catalog/registry_to_catalog.go:240-241]()
- **Config**: `{workspace_path}` → `{{server-name.workspace_path}}` (templated config reference) [pkg/catalog/registry_to_catalog.go:243]()

**Sources:** [pkg/catalog/registry_to_catalog.go:70-110](), [pkg/catalog/registry_to_catalog.go:233-249]()

### PyPI Package Handling

PyPI packages require special handling because they use the `uv` package runner [pkg/catalog/registry_to_catalog.go:202-231]():

**PyPI Transformation**

```mermaid
graph LR
    subgraph "Registry PyPI Package"
        Pkg["package.registryType: pypi"]
        Identifier["identifier: mcp-server-git"]
        Version["version: 0.7.0"]
        BaseURL["registryBaseURL"]
    end
    
    subgraph "Python Version Resolution"
        Resolver["PyPIVersionResolver"]
        Query["Query PyPI API"]
        Parse["parsePythonVersion()"]
    end
    
    subgraph "Image Construction"
        ImageTag["pythonVersionToImageTag()"]
        UVImage["ghcr.io/astral-sh/uv:python3.X-bookworm-slim"]
    end
    
    subgraph "Command Construction"
        Cmd["command: [uvx]"]
        IndexURL["--index-url (if custom)"]
        FromSpec["--from mcp-server-git==0.7.0"]
        PackageName["mcp-server-git"]
    end
    
    subgraph "Output"
        Server["catalog.Server"]
        Image["image: uv Docker image"]
        Command["command: uvx args"]
        Volume["volumes: uv-cache-{name}:/root/.cache/uv"]
        LongLived["longLived: true"]
    end
    
    Pkg --> Resolver
    Identifier --> Resolver
    Version --> Resolver
    BaseURL --> Resolver
    
    Resolver --> Query
    Query --> Parse
    Parse --> ImageTag
    
    ImageTag --> UVImage
    UVImage --> Image
    
    Pkg --> Cmd
    BaseURL --> IndexURL
    Version --> FromSpec
    Identifier --> PackageName
    
    Cmd --> Command
    IndexURL --> Command
    FromSpec --> Command
    PackageName --> Command
    
    Image --> Server
    Command --> Server
    Volume --> Server
    LongLived --> Server
```

The PyPI resolver queries the PyPI API to determine the minimum Python version from `requires_python` metadata [pkg/catalog/pypi.go:22-135]().

**Sources:** [pkg/catalog/registry_to_catalog.go:202-231](), [pkg/catalog/pypi.go:22-135]()

## Creating from Legacy Catalogs

Legacy catalogs are YAML or JSON files with a flat registry structure. The `ReadOne` function from `pkg/catalog` handles parsing [pkg/catalog_next/create.go:144]().

The transformation extracts servers from the registry map and converts them to the modern format:

| Legacy Field | Modern Field |
|--------------|--------------|
| Map key | `Snapshot.Server.Name` |
| `type: "server"` | `Type: ServerTypeImage` |
| `type: "remote"` | `Type: ServerTypeRemote` |
| `image` | `Image` |
| `remote.url` | `Endpoint` |

The catalog's `Source` field is set to `"legacy-catalog:" + name` [pkg/catalog_next/create.go:187]().

**Sources:** [pkg/catalog_next/create.go:143-189]()

## Creating from Direct Server References

When servers are specified directly via `--server` flags, each URI is resolved through the `ResolveServersFromString` function [pkg/catalog_next/create.go:106]().

**Server URI Resolution**

```mermaid
graph TB
    subgraph "URI Schemes"
        Docker["docker://image:tag<br/>OCI Image Reference"]
        Catalog["catalog://ref/server1+server2<br/>Catalog Reference"]
        HTTPS["https://registry.../servers/id<br/>MCP Registry Reference"]
        File["file://./server.yaml<br/>Local File Reference"]
    end
    
    subgraph "Resolution Functions"
        ResolveCatalog["resolveCatalogServers()"]
        ResolveRegistry["resolveServerFromRegistryURL()"]
        ResolveImage["resolveServerFromImage()"]
        ResolveFile["resolveServerFromFile()"]
    end
    
    subgraph "Processing"
        Snapshot["CreateServerSnapshot()"]
        OCIInspect["ociService.InspectImage()"]
        FetchRegistry["registryClient.GetServer()"]
        ReadFile["Read YAML/JSON"]
    end
    
    subgraph "Output"
        Server["workingset.Server"]
        ServerSnapshot["ServerSnapshot<br/>with metadata"]
    end
    
    Docker --> ResolveImage
    Catalog --> ResolveCatalog
    HTTPS --> ResolveRegistry
    File --> ResolveFile
    
    ResolveImage --> OCIInspect
    ResolveRegistry --> FetchRegistry
    ResolveCatalog --> Snapshot
    ResolveFile --> ReadFile
    
    OCIInspect --> Snapshot
    FetchRegistry --> Snapshot
    ResolveCatalog --> Snapshot
    ResolveFile --> ReadFile
    
    Snapshot --> ServerSnapshot
    ServerSnapshot --> Server
```

**Sources:** [pkg/workingset/server.go:48](), [pkg/catalog_next/create.go:106](), [docs/profiles.md:14-16]()

### Catalog References

Catalog references use the syntax `catalog://oci-reference/server-patterns` [docs/profiles.md:142](). Patterns support:

- **Exact names**: `github+slack`
- **Glob patterns**: `cloudflare-*`
- **Combination**: `cloudflare-*+github-*`

**Sources:** [docs/profiles.md:142](), [pkg/workingset/server_test.go:707-820]()

### Registry References

MCP Registry references are HTTP(S) URLs pointing to the registry API. The resolver:

1. Extracts server name and version from URL path.
2. Calls `registryClient.GetServer()` to fetch server metadata [pkg/registryapi/client.go:45]().
3. Transforms via `ConvertRegistryServerToCatalog()` [pkg/workingset/registry_conversion_test.go:33]().
4. Creates `ServerSnapshot` with full metadata.

**Sources:** [pkg/workingset/registry_conversion_test.go:14-46](), [pkg/registryapi/client.go:45-67]()

## Source Tracking

Every catalog tracks its origin via the `Source` field [pkg/catalog_next/create.go:40]().

| Source Type | Prefix | Example |
|-------------|--------|---------|
| Profile | `profile:` | `profile:dev-tools` |
| Legacy Catalog | `legacy-catalog:` | `legacy-catalog:docker-mcp-catalog` |
| Community Registry | `registry:` | `registry:registry.modelcontextprotocol.io` |
| User CLI | `user:` | `user:cli` |

**Sources:** [pkg/catalog_next/create.go:66-67](), [pkg/catalog_next/create.go:139](), [pkg/catalog_next/create.go:187](), [pkg/catalog_next/create.go:294]()

## Catalog Structure

The resulting catalog structure combines servers from all sources:

**Catalog Data Model**

```mermaid
classDiagram
    class Catalog {
        +string Ref
        +string Digest
        +CatalogArtifact
        +string Source
    }
    
    class CatalogArtifact {
        +string Title
        +[]Server Servers
    }
    
    class Server {
        +ServerType Type
        +string Image
        +string Source
        +string Endpoint
        +[]string Tools
        +*ServerSnapshot Snapshot
    }
    
    class ServerSnapshot {
        +catalog.Server Server
    }
    
    Catalog *-- CatalogArtifact
    CatalogArtifact *-- Server
    Server *-- ServerSnapshot
```

**Sources:** [pkg/catalog_next/create.go:40-68](), [pkg/catalog_next/create.go:191-200]()

## Validation and Storage

After construction, catalogs undergo validation before storage via `catalog.Validate()` [pkg/catalog_next/create.go:80](). The database storage uses `UpsertCatalog` [pkg/catalog_next/create.go:89]().

**Sources:** [pkg/catalog_next/create.go:80-96]()

---

# Page: Pull Options and Update Strategy

# Pull Options and Update Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/catalog/add.go](cmd/docker-mcp/catalog/add.go)
- [cmd/docker-mcp/catalog/catalog.go](cmd/docker-mcp/catalog/catalog.go)
- [cmd/docker-mcp/catalog/config.go](cmd/docker-mcp/catalog/config.go)
- [cmd/docker-mcp/catalog/create.go](cmd/docker-mcp/catalog/create.go)
- [cmd/docker-mcp/catalog/fork.go](cmd/docker-mcp/catalog/fork.go)
- [cmd/docker-mcp/catalog/import.go](cmd/docker-mcp/catalog/import.go)
- [cmd/docker-mcp/catalog/init.go](cmd/docker-mcp/catalog/init.go)
- [cmd/docker-mcp/catalog/reset.go](cmd/docker-mcp/catalog/reset.go)
- [cmd/docker-mcp/catalog/reset_test.go](cmd/docker-mcp/catalog/reset_test.go)
- [cmd/docker-mcp/catalog/rm.go](cmd/docker-mcp/catalog/rm.go)
- [cmd/docker-mcp/catalog/update.go](cmd/docker-mcp/catalog/update.go)
- [pkg/catalog_next/catalog.go](pkg/catalog_next/catalog.go)
- [pkg/catalog_next/catalog_test.go](pkg/catalog_next/catalog_test.go)
- [pkg/catalog_next/pull.go](pkg/catalog_next/pull.go)
- [pkg/catalog_next/show.go](pkg/catalog_next/show.go)
- [pkg/catalog_next/show_test.go](pkg/catalog_next/show_test.go)
- [pkg/db/catalog.go](pkg/db/catalog.go)
- [pkg/db/catalog_test.go](pkg/db/catalog_test.go)
- [pkg/db/migrations/006_pull_record.up.sql](pkg/db/migrations/006_pull_record.up.sql)
- [pkg/db/pull_record.go](pkg/db/pull_record.go)
- [pkg/workingset/format.go](pkg/workingset/format.go)
- [pkg/workingset/show.go](pkg/workingset/show.go)

</details>



This document explains the sophisticated pull option system used by the catalog management infrastructure to control when catalogs are fetched from remote OCI registries. Pull options provide fine-grained control over catalog update behavior, ranging from never updating to always updating, with various condition-based and time-based strategies in between.

For information about catalog operations like create, push, and pull, see [Catalog Operations](#5.4). For details on how catalogs are stored as OCI artifacts, see [OCI Artifact Storage](#5.5).

## Overview

The pull option system allows users to specify when a catalog should be refreshed from its remote source. This is critical for balancing freshness of catalog data against unnecessary network requests. Pull options can be specified as single values (e.g., `never`, `always`) or combined with durations (e.g., `exists@6h`) to create sophisticated update policies.

The system tracks catalog metadata in the database, including last update timestamps, and uses this information along with pull options to determine whether a catalog needs to be refreshed during operations like `catalog show`.

Sources: [pkg/catalog_next/catalog.go:199-329](), [pkg/catalog_next/show.go:21-114]()

## Pull Option Types

The system defines five core pull option types, each representing a different update strategy:

| Pull Option | Constant | Behavior |
|-------------|----------|----------|
| `missing` | `PullOptionMissing` | Pull only if catalog doesn't exist locally |
| `never` | `PullOptionNever` | Never pull, even if catalog is missing |
| `always` | `PullOptionAlways` | Always pull unconditionally (or based on duration if specified) |
| `initial` | `PullOptionInitial` | Pull only on first access (tracks via pull record) |
| `exists` | `PullOptionExists` | Pull if catalog exists locally (or based on duration if specified) |

Additionally, a special internal type `PullOptionDuration` represents duration-only specifications like `6h`, which behave similarly to `always` but with a time constraint.

Sources: [pkg/catalog_next/catalog.go:202-212]()

### Pull Option Semantics

**Logic Flow for Pull Evaluation**

```mermaid
flowchart TD
    Start["Pull Option Evaluation"] --> HasCatalog{"Catalog exists<br/>in database?"}
    
    HasCatalog -->|No| CheckMissing["Check pull option:<br/>missing, always, initial, duration"]
    HasCatalog -->|Yes| CheckExists["Check pull option:<br/>always, exists, duration"]
    
    CheckMissing --> Missing{"Is 'missing'<br/>or 'always'<br/>or 'duration'?"}
    Missing -->|Yes| PullNow["Pull immediately"]
    Missing -->|No| CheckInitial{"Is 'initial'?"}
    
    CheckInitial -->|Yes| WasPulled{"Pulled before?"}
    WasPulled -->|No| PullNow
    WasPulled -->|Yes| Skip["Skip pull"]
    CheckInitial -->|No| Skip
    
    CheckExists --> HasInterval{"Has duration<br/>interval?"}
    HasInterval -->|No| AlwaysTrue["Always triggers<br/>(interval=0)"]
    HasInterval -->|Yes| CheckTime{"Time since last<br/>update > interval?"}
    
    AlwaysTrue --> PullNow
    CheckTime -->|Yes| PullNow
    CheckTime -->|No| Skip
```

Sources: [pkg/catalog_next/catalog.go:285-329]()

## Duration-Based Pull Options

Pull options can be combined with time durations to create interval-based update policies. Durations use Go's standard duration format (e.g., `1h`, `30m`, `24h`, `1h30m`).

### Duration Syntax

Durations can be specified in two ways:

1. **Option with duration**: `<option>@<duration>` - e.g., `exists@6h`, `always@1h`
2. **Duration only**: `<duration>` - e.g., `6h`, `30m` (equivalent to `duration` option)

The duration represents the minimum time that must elapse since the last update before a pull is triggered. If the catalog was updated within the duration window, the pull is skipped.

**Examples:**
- `always@12h` - Pull if more than 12 hours since last update
- `exists@30m` - If catalog exists, pull if more than 30 minutes old
- `6h` - Pull if catalog doesn't exist OR if more than 6 hours old

Sources: [pkg/catalog_next/catalog.go:218-273]()

### Duration Parsing

The system uses Go's `time.ParseDuration` to parse duration strings, supporting these time units:

```go
// Valid duration formats
"1h"      // 1 hour
"30m"     // 30 minutes  
"45s"     // 45 seconds
"1h30m"   // 1 hour 30 minutes
"24h"     // 24 hours
```

Negative durations are rejected with an error. Zero duration (`0s`) is valid but means the interval check always passes.

Sources: [pkg/catalog_next/catalog.go:264-273]()

## Combining Pull Options

Multiple pull options can be combined using the `+` operator to create complex update policies. When multiple options are combined, the evaluator uses **OR logic** - if any option evaluates to true, the catalog is pulled.

### Combination Syntax

```
<option1>+<option2>+<option3>@<duration>
```

The duration applies to the last option specified. Each option can have its own duration:

```
initial+exists@6h
missing+always@12h
initial+missing+exists@30m
```

Sources: [pkg/catalog_next/catalog.go:218-262]()

### Combination Evaluation Logic

**Parsing and Evaluation Strategy**

```mermaid
flowchart LR
    Input["Pull option string:<br/>'initial+exists@6h'"] --> Parse["Parse into<br/>PullOptionConfig array"]
    
    Parse --> Config1["PullOptionConfig:<br/>PullOption=initial<br/>Interval=0"]
    Parse --> Config2["PullOptionConfig:<br/>PullOption=exists<br/>Interval=6h"]
    
    Config1 --> Eval1["Evaluate 'initial'<br/>against catalog"]
    Config2 --> Eval2["Evaluate 'exists@6h'<br/>against catalog"]
    
    Eval1 --> OR["OR Logic:<br/>Any true → Pull"]
    Eval2 --> OR
    
    OR --> Result["Final decision:<br/>Pull or Skip"]
```

Sources: [pkg/catalog_next/catalog.go:285-293]()

## Pull Option Evaluator

The `PullOptionEvaluator` is the core component that determines whether a catalog should be pulled. It encapsulates the pull option configuration and evaluation logic.

### PullOptionEvaluator Structure

```go
type PullOptionEvaluator struct {
	pullOptions      []PullOptionConfig
	pulledPreviously bool
}

type PullOptionConfig struct {
	PullOption PullOption
	Interval   time.Duration
}
```

The `pulledPreviously` field tracks whether this catalog reference has ever been pulled before (stored in the `pull_record` table), which is used by the `initial` option.

Sources: [pkg/catalog_next/catalog.go:207-221]()

### Construction and Validation

The `NewPullOptionEvaluator` function parses the pull option string and constructs an evaluator:

```mermaid
flowchart TD
    Start["NewPullOptionEvaluator<br/>(pullOptionParam, pulledPreviously)"] --> Split["Split by '+' delimiter"]
    
    Split --> ForEach["For each part"]
    ForEach --> SplitAt["Split by '@' for duration"]
    
    SplitAt --> CheckOption{"Is valid<br/>pull option?"}
    CheckOption -->|Yes| AddOption["Add to pullOptions"]
    CheckOption -->|No| CheckDuration{"Is valid<br/>duration?"}
    
    CheckDuration -->|Yes| AddDuration["Add as duration option"]
    CheckDuration -->|No| Error["Return error:<br/>invalid pull option"]
    
    AddOption --> Next["Next part"]
    AddDuration --> Next
    Next --> Done{"More parts?"}
    Done -->|Yes| ForEach
    Done -->|No| Return["Return evaluator"]
```

Sources: [pkg/catalog_next/catalog.go:228-262]()

### IsAlways Method

The `IsAlways()` method provides a fast path for detecting unconditional pulls. It returns true only if the `always` option is present **without** a duration interval:

```go
func (evaluator *PullOptionEvaluator) IsAlways() bool {
	for _, pullOption := range evaluator.pullOptions {
		if pullOption.PullOption == PullOptionAlways && pullOption.Interval == 0 {
			return true
		}
	}
	return false
}
```

Sources: [pkg/catalog_next/catalog.go:275-283]()

### Evaluate Method

The `Evaluate()` method determines if a catalog should be pulled based on the catalog's database record:

```go
func (evaluator *PullOptionEvaluator) Evaluate(dbCatalog *db.Catalog) bool {
	for _, pullOption := range evaluator.pullOptions {
		if pullOption.Evaluate(dbCatalog, evaluator.pulledPreviously) {
			return true
		}
	}
	return false
}
```

Sources: [pkg/catalog_next/catalog.go:285-293]()

## Individual Pull Option Evaluation

Each pull option type has specific evaluation rules based on whether the catalog exists and its age.

### Evaluation Logic Implementation

```mermaid
flowchart TD
    Start["PullOptionConfig.Evaluate<br/>(dbCatalog, pulledPreviously)"] --> CheckNil{"dbCatalog == nil?"}
    
    CheckNil -->|Yes| MissingBranch["Catalog Missing Branch"]
    CheckNil -->|No| ExistsBranch["Catalog Exists Branch"]
    
    MissingBranch --> MissingSwitch{"Switch on<br/>PullOption"}
    MissingSwitch -->|missing, always, duration| PullTrue["Return true"]
    MissingSwitch -->|initial| CheckPulled{"pulledPreviously?"}
    MissingSwitch -->|never, exists| PullFalse["Return false"]
    
    CheckPulled -->|No| PullTrue
    CheckPulled -->|Yes| PullFalse
    
    ExistsBranch --> ExistsSwitch{"Switch on<br/>PullOption"}
    ExistsSwitch -->|missing, never, initial| PullFalse
    ExistsSwitch -->|duration, exists, always| CheckInterval["Check interval"]
    
    CheckInterval --> IntervalPassed{"Interval passed?"}
    IntervalPassed -->|Yes| PullTrue
    IntervalPassed -->|No| PullFalse
```

Sources: [pkg/catalog_next/catalog.go:295-329]()

### Interval Check Implementation

The `intervalPassed()` method determines if enough time has elapsed since the last update:

```go
func (pullOptionConfig PullOptionConfig) intervalPassed(dbCatalog *db.Catalog) bool {
	if pullOptionConfig.Interval == 0 {
		return true
	}
	if dbCatalog != nil && dbCatalog.LastUpdated != nil && time.Since(*dbCatalog.LastUpdated) > pullOptionConfig.Interval {
		return true
	}
	return false
}
```

Sources: [pkg/catalog_next/catalog.go:317-329]()

## Pull Record Tracking

The system maintains a `pull_record` table to track the first time each catalog reference is pulled. This enables the `initial` pull option to distinguish between "never pulled before" and "pulled at least once."

### Pull Record Implementation

The DAO (Data Access Object) handles checking and recording pulls:

- **CheckPullRecord**: Returns true if a record exists for the given reference. [pkg/db/pull_record.go:8-17]()
- **RecordPull**: Inserts a record for the reference. [pkg/db/pull_record.go:19-34]()

Sources: [pkg/db/pull_record.go:8-34](), [pkg/db/migrations/006_pull_record.up.sql:1-6]()

## Integration with Catalog Show

The `Show` function in `pkg/catalog_next/show.go` demonstrates the complete pull option integration.

### Show Function Pull Flow

```mermaid
sequenceDiagram
    participant C as "Show() in show.go"
    participant D as "DAO (SQLite)"
    participant E as "PullOptionEvaluator"
    participant O as "OCI Service"
    
    C->>D: CheckPullRecord(refStr)
    D-->>C: pulledPreviously (bool)
    C->>E: NewPullOptionEvaluator(pullOptionParam, pulledPreviously)
    
    alt IsAlways()
        C->>O: pullCatalog()
    else Evaluate against DB
        C->>D: GetCatalog(refStr)
        D-->>C: dbCatalog
        C->>E: Evaluate(dbCatalog)
        alt Should Pull
            C->>O: pullCatalog()
            C->>D: GetCatalog(refStr) (Reload)
        end
    end
```

Sources: [pkg/catalog_next/show.go:21-86]()

## Legacy Catalog Update Strategy

For the legacy catalog system (specifically the `docker-mcp` catalog), a different update strategy is used based on simple URL matching and feature flags.

### Docker Catalog URL Resolution

The `GetDockerCatalogURL` function determines which catalog version to fetch based on the `mcp-oauth-dcr` feature flag:

```go
func GetDockerCatalogURL(mcpOAuthDcrEnabled bool) string {
	if mcpOAuthDcrEnabled {
		return DockerCatalogURLV3
	}
	return DockerCatalogURLV2
}
```

Sources: [cmd/docker-mcp/catalog/catalog.go:27-32]()

### Legacy Update Logic

The `updateCatalog` function in `cmd/docker-mcp/catalog/update.go` handles refreshing the legacy catalog files. It ensures that official Docker catalogs are switched between v2 and v3 versions if the user changes feature flags.

Sources: [cmd/docker-mcp/catalog/update.go:51-108]()

## Summary of Logic Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `PullOptionEvaluator` | [pkg/catalog_next/catalog.go:223]() | Main logic engine for pull decisions. |
| `pullCatalog` | [pkg/catalog_next/pull.go:40]() | Executes the OCI pull and database upsert. |
| `Show` | [pkg/catalog_next/show.go:21]() | CLI entry point that triggers pull evaluation. |
| `RecordPull` | [pkg/db/pull_record.go:19]() | Persists pull history for `initial` strategy. |
| `updateCatalog` | [cmd/docker-mcp/catalog/update.go:51]() | Legacy strategy for file-based catalogs. |

Sources: [pkg/catalog_next/catalog.go:223](), [pkg/catalog_next/pull.go:40](), [pkg/catalog_next/show.go:21](), [pkg/db/pull_record.go:19](), [cmd/docker-mcp/catalog/update.go:51]()

---

# Page: Catalog Operations

# Catalog Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/catalog/add.go](cmd/docker-mcp/catalog/add.go)
- [cmd/docker-mcp/catalog/catalog.go](cmd/docker-mcp/catalog/catalog.go)
- [cmd/docker-mcp/catalog/config.go](cmd/docker-mcp/catalog/config.go)
- [cmd/docker-mcp/catalog/create.go](cmd/docker-mcp/catalog/create.go)
- [cmd/docker-mcp/catalog/fork.go](cmd/docker-mcp/catalog/fork.go)
- [cmd/docker-mcp/catalog/import.go](cmd/docker-mcp/catalog/import.go)
- [cmd/docker-mcp/catalog/init.go](cmd/docker-mcp/catalog/init.go)
- [cmd/docker-mcp/catalog/ls.go](cmd/docker-mcp/catalog/ls.go)
- [cmd/docker-mcp/catalog/reset.go](cmd/docker-mcp/catalog/reset.go)
- [cmd/docker-mcp/catalog/reset_test.go](cmd/docker-mcp/catalog/reset_test.go)
- [cmd/docker-mcp/catalog/rm.go](cmd/docker-mcp/catalog/rm.go)
- [cmd/docker-mcp/catalog/show.go](cmd/docker-mcp/catalog/show.go)
- [cmd/docker-mcp/catalog/update.go](cmd/docker-mcp/catalog/update.go)
- [cmd/docker-mcp/hints/hints.go](cmd/docker-mcp/hints/hints.go)
- [cmd/docker-mcp/tools/call.go](cmd/docker-mcp/tools/call.go)
- [cmd/docker-mcp/tools/list.go](cmd/docker-mcp/tools/list.go)
- [cmd/docker-mcp/tools/start.go](cmd/docker-mcp/tools/start.go)
- [docs/oauth-flows.md](docs/oauth-flows.md)
- [pkg/catalog_next/tag_test.go](pkg/catalog_next/tag_test.go)

</details>



This page documents the catalog operations available in the Docker MCP Gateway. Catalog operations enable users to manage collections of MCP servers, browse available tools, and maintain the catalog configuration.

The system supports two catalog modes:
1.  **Legacy Mode**: File-based catalogs (typically `docker-mcp.yaml`) managed via the `docker mcp catalog` command group. [cmd/docker-mcp/catalog/catalog.go:11-15]()
2.  **Modern Mode**: Database-backed catalogs managed via the `docker mcp catalog-next` command group, stored as OCI artifacts.

## Command Overview

Catalog operations facilitate the discovery and lifecycle management of MCP servers.

| Operation | Command | Purpose | Mode |
|-----------|---------|---------|------|
| ls | `catalog ls` | List configured catalog sources | Legacy |
| show | `catalog show` | Display servers available in a specific catalog | Legacy |
| create | `catalog-next create` | Create a new OCI-based catalog | Modern |
| import | `catalog import` | Import a catalog from a URL or file | Legacy |
| update | `catalog update` | Refresh catalog content from its source URL | Legacy |
| rm | `catalog rm` | Remove a catalog configuration | Legacy |
| push/pull | `catalog-next push/pull` | Distribute catalogs via OCI registries | Modern |

**Sources:** [cmd/docker-mcp/catalog/ls.go:15-42](), [cmd/docker-mcp/catalog/show.go:74-118](), [cmd/docker-mcp/catalog/update.go:12-41]()

## Catalog Data Flow

The following diagram illustrates how catalog data moves from remote sources into the local environment and how it is presented to the user.

### Natural Language to Code Entity Space: Data Retrieval
```mermaid
graph TD
    subgraph "Remote Sources"
        URL["Catalog URL<br/>(https://...)"]
        OCI["OCI Registry<br/>(mcp/catalog:latest)"]
    end

    subgraph "Code Entities (cmd/docker-mcp/catalog/)"
        UpdateFunc["updateCatalog()"]
        ReadCfg["ReadConfigWithDefaultCatalog()"]
        Download["DownloadFile()"]
        WriteFile["WriteCatalogFile()"]
    end

    subgraph "Local Storage"
        ConfigJSON["catalog.json<br/>(Registry Metadata)"]
        CatalogYAML["[name].yaml<br/>(Server Definitions)"]
    end

    URL --> Download
    Download --> UpdateFunc
    UpdateFunc --> WriteFile
    WriteFile --> CatalogYAML
    UpdateFunc --> ReadCfg
    ReadCfg --> ConfigJSON
```
**Sources:** [cmd/docker-mcp/catalog/update.go:51-108](), [cmd/docker-mcp/catalog/config.go:1-50]()

## Catalog Listing (`ls`)

The `ls` command retrieves the list of all registered catalogs from the local configuration.

*   **Implementation**: It calls `ReadConfigWithDefaultCatalog` to load the `catalog.json` registry. [cmd/docker-mcp/catalog/ls.go:20-26]()
*   **Output**: Supports `human-readable` (default) and `JSON` formats. [cmd/docker-mcp/catalog/ls.go:31-39]()
*   **Telemetry**: Records the operation duration and success status using `telemetry.RecordCatalogOperation`. [cmd/docker-mcp/catalog/ls.go:24-29]()

**Sources:** [cmd/docker-mcp/catalog/ls.go:15-59]()

## Showing Catalog Content (`show`)

The `show` command parses a specific catalog file and displays the servers it contains, along with policy decisions.

### Policy-Aware Display Logic
```mermaid
sequenceDiagram
    participant User
    participant CLI as "catalog.Show()"
    participant Policy as "policycli.Client"
    participant DB as "Local Filesystem"

    User->>CLI: docker mcp catalog show [name]
    CLI->>DB: ReadCatalogFile(name)
    DB-->>CLI: YAML Data
    CLI->>CLI: yaml.Unmarshal(catalogDocument)
    
    Note over CLI, Policy: Batch Policy Evaluation
    CLI->>Policy: DecisionForRequest(CatalogLoad)
    CLI->>Policy: applyCatalogPolicy(Servers + Tools)
    Policy-->>CLI: Policy Decisions (Allow/Block)
    
    CLI->>User: Formatted Server List with Policy Status
```
**Sources:** [cmd/docker-mcp/catalog/show.go:74-132](), [cmd/docker-mcp/catalog/show.go:213-252]()

### Key Features:
*   **Auto-Update**: If the catalog is the official `docker-mcp` catalog and hasn't been updated in 12 hours, `Show` triggers an automatic `updateCatalog` call. [cmd/docker-mcp/catalog/show.go:84-108]()
*   **Policy Integration**: Uses `applyCatalogPolicy` to perform batch evaluation of all servers and tools in the catalog against the active security policy. [cmd/docker-mcp/catalog/show.go:213-240]()
*   **Formatting**: Wraps descriptions based on terminal width for readability. [cmd/docker-mcp/catalog/show.go:140-168]()

**Sources:** [cmd/docker-mcp/catalog/show.go:1-190]()

## Catalog Updates and Versioning

The `update` command refreshes the local copy of a catalog. For the official Docker catalog, the system dynamically switches between `v2` and `v3` URLs based on the `mcp-oauth-dcr` feature flag.

*   **V2 URL**: `https://desktop.docker.com/mcp/catalog/v2/catalog.yaml` (Standard). [cmd/docker-mcp/catalog/catalog.go:13]()
*   **V3 URL**: `https://desktop.docker.com/mcp/catalog/v3/catalog.yaml` (DCR/OAuth enabled). [cmd/docker-mcp/catalog/catalog.go:14]()

The `GetDockerCatalogURL` function determines the correct source based on whether Dynamic Client Registration (DCR) is enabled. [cmd/docker-mcp/catalog/catalog.go:27-32]()

**Sources:** [cmd/docker-mcp/catalog/update.go:62-80](), [cmd/docker-mcp/catalog/catalog.go:11-32]()

## Tagging Catalogs (Modern Mode)

In the modern OCI-backed catalog system (`catalog-next`), the `Tag` operation allows aliasing an existing catalog reference to a new tag without duplicating the underlying data.

*   **Function**: `catalognext.Tag(ctx, dao, sourceRef, targetTag)` [pkg/catalog_next/tag_test.go:26-27]()
*   **Logic**:
    1.  Fetch the existing catalog metadata by `sourceRef`. [pkg/catalog_next/tag_test.go:17-23]()
    2.  Create a new catalog entry in the database with the `targetTag`.
    3.  Set the `Source` of the new entry to the `sourceRef` (prefixed with `oci://`). [pkg/catalog_next/tag_test.go:33-34]()

**Sources:** [pkg/catalog_next/tag_test.go:1-64]()

## Catalog Reset

The `Reset` operation restores the catalog system to its default state.

1.  Deletes the existing `catalog.json` registry.
2.  Removes all user-defined catalog `.yaml` files in the `catalogs` directory. [cmd/docker-mcp/catalog/reset_test.go:42-50]()
3.  Re-imports the default `docker-mcp` catalog. [cmd/docker-mcp/catalog/reset_test.go:52-54]()

**Sources:** [cmd/docker-mcp/catalog/reset_test.go:14-65]()

## Server Management within Catalogs

Catalogs serve as a source for enabling servers. The `Add` command allows copying a server definition from one catalog to another.

*   **Extraction**: Uses `yq` to extract a specific server's JSON definition from a source catalog file. [cmd/docker-mcp/catalog/add.go:101-104]()
*   **Injection**: Injects the extracted JSON into the destination catalog's `registry` map. [cmd/docker-mcp/catalog/add.go:106-109]()
*   **Validation**: Prevents modification of the protected `docker-mcp` catalog. [cmd/docker-mcp/catalog/add.go:29-32]()

**Sources:** [cmd/docker-mcp/catalog/add.go:58-99]()

---

# Page: OCI Artifact Storage

# OCI Artifact Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/config-flow.md](docs/config-flow.md)
- [docs/self-configured.md](docs/self-configured.md)
- [pkg/catalog_next/catalog.go](pkg/catalog_next/catalog.go)
- [pkg/catalog_next/catalog_test.go](pkg/catalog_next/catalog_test.go)
- [pkg/catalog_next/pull.go](pkg/catalog_next/pull.go)
- [pkg/catalog_next/show.go](pkg/catalog_next/show.go)
- [pkg/catalog_next/show_test.go](pkg/catalog_next/show_test.go)
- [pkg/db/catalog.go](pkg/db/catalog.go)
- [pkg/db/catalog_test.go](pkg/db/catalog_test.go)
- [pkg/db/migrations/006_pull_record.up.sql](pkg/db/migrations/006_pull_record.up.sql)
- [pkg/db/pull_record.go](pkg/db/pull_record.go)
- [pkg/docker/client.go](pkg/docker/client.go)
- [pkg/docker/images.go](pkg/docker/images.go)
- [pkg/oci/self_contained.go](pkg/oci/self_contained.go)
- [pkg/workingset/format.go](pkg/workingset/format.go)
- [pkg/workingset/show.go](pkg/workingset/show.go)

</details>



## Purpose and Scope

This document explains how the Docker MCP Gateway uses OCI (Open Container Initiative) artifact storage to distribute and share catalogs and profiles (working sets) via OCI-compliant registries. The system stores MCP-specific configuration artifacts alongside container images, enabling reproducible server configurations and sharing across teams.

The gateway implements a specialized storage layer that maps internal database structures to OCI artifacts, handling digest calculation, reference normalization, and sophisticated pull policies.

## OCI Artifact Types

The gateway defines two custom OCI artifact types for storing MCP-specific data structures in OCI registries:

| Artifact Type | Constant | Purpose | Structure |
|--------------|----------|---------|-----------|
| **MCP Catalog** | `MCPCatalogArtifactType` | Store collections of MCP server definitions | `CatalogArtifact` with title and server list |
| **MCP Working Set** | `MCPWorkingSetArtifactType` | Store reproducible profiles with server configurations and secrets | `WorkingSet` with ID, name, servers, and secrets |

Both artifact types leverage standard OCI distribution protocols to push, pull, and reference artifacts using familiar Docker registry semantics (`registry/repository:tag`).

**Sources:** [pkg/catalog_next/catalog.go:16-19](), [pkg/catalog_next/pull.go:47-50](), [pkg/catalog_next/catalog.go:147-149]()

## Artifact Structure

### CatalogArtifact

The `CatalogArtifact` structure represents a shareable collection of MCP servers. When stored as an OCI artifact, it is serialized to JSON/YAML.

```go
type CatalogArtifact struct {
	Title   string   `yaml:"title" json:"title" validate:"required,min=1"`
	Servers []Server `yaml:"servers" json:"servers" validate:"dive"`
}
```

The structure includes:
- **Title**: Human-readable catalog name.
- **Servers**: Array of `Server` objects containing the server type (`image`, `registry`, or `remote`), tool allowlists, and a `Snapshot` of the server's metadata.
- **Snapshot**: A `workingset.ServerSnapshot` containing the full server definition (command, args, env, etc.) resolved at the time of catalog creation.

**Sources:** [pkg/catalog_next/catalog.go:16-19](), [pkg/catalog_next/catalog.go:54-70]()

### Server Metadata Label

Individual Docker images can also act as "self-contained" catalogs by including a specific OCI label. The `oci.SelfContainedCatalog` function looks for the `io.docker.server.metadata` label to extract server configurations directly from an image without an external catalog file.

**Sources:** [pkg/oci/self_contained.go:14-59](), [docs/self-configured.md:15-19]()

## Digest Calculation and Persistence

### Content-Addressable Storage

The gateway uses SHA-256 digests to implement content-addressable storage. The `Digest()` method on `CatalogArtifact` calls `oci.GetArtifactDigest`, which serializes the content and hashes it.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CA["CatalogArtifact struct"]
        GAD["oci.GetArtifactDigest()"]
        MCT["MCPCatalogArtifactType"]
    end

    subgraph "Process"
        JSON["Canonical JSON Serialization"]
        SHA["SHA-256 Hash"]
    end

    CA --> GAD
    MCT --> GAD
    GAD --> JSON
    JSON --> SHA
    SHA --> Digest["64-char Hex Digest"]
```

**Sources:** [pkg/catalog_next/catalog.go:147-149](), [pkg/catalog_next/catalog_test.go:111-134]()

### Database Persistence

When a catalog is pulled or created, its metadata and digest are persisted in the local SQLite database via the `CatalogDAO`.

| Field | DB Column | Role |
|-------|-----------|------|
| `Ref` | `ref` | The OCI reference (e.g., `mcp/community-registry:latest`) |
| `Digest` | `digest` | The content hash used for integrity checks |
| `Source` | `source` | Prefixed string indicating origin (e.g., `oci:`, `profile:`) |
| `LastUpdated` | `last_updated` | Timestamp of the last pull operation |

**Sources:** [pkg/db/catalog.go:21-28](), [pkg/catalog_next/catalog.go:43-49]()

## Push and Pull Operations

### Pull Workflow

The `pullCatalog` function handles the retrieval of artifacts from a registry and their transformation into local database records.

```mermaid
sequenceDiagram
    participant CLI as "catalog-next pull"
    participant P as "pull.go:pullCatalog()"
    participant OCI as "oci.ReadArtifact()"
    participant WS as "workingset.ResolveImageSnapshot()"
    participant DB as "dao.UpsertCatalog()"

    CLI->>P: Pull(refStr)
    P->>OCI: ReadArtifact[CatalogArtifact](refStr)
    OCI-->>P: Return CatalogArtifact
    loop For each Server
        alt Snapshot is nil
            P->>WS: ResolveImageSnapshot(image)
            WS-->>P: Return ServerSnapshot
        end
    end
    P->>DB: UpsertCatalog(dbCatalog)
    DB-->>P: Success
    P-->>CLI: Catalog Pulled
```

**Sources:** [pkg/catalog_next/pull.go:40-95](), [pkg/catalog_next/catalog.go:109-145]()

### Reference Validation

The system enforces strict validation on OCI references for write operations. References used for `push` or `create` must be valid OCI references **without** a digest (tags only).

- **Valid**: `docker.io/user/my-catalog:v1`
- **Invalid**: `docker.io/user/my-catalog@sha256:abcd...`

**Sources:** [pkg/catalog_next/show.go:22-29](), [pkg/catalog_next/catalog_test.go:205-212]()

## Pull Options and Evaluation

The gateway uses a sophisticated evaluation system to determine when a remote OCI artifact should be re-pulled. This is primarily used in the `Show` command to ensure data freshness.

### Pull Option Types

Defined in `pkg/catalog_next/catalog.go`, these options can be combined (e.g., `initial+exists@6h`):

- **`missing`**: Pull only if the catalog does not exist in the local DB.
- **`always`**: Pull every time the command is run.
- **`initial`**: Pull if this is the first time this reference has been requested (tracked via `pull_record` table).
- **`exists`**: Pull if the catalog already exists locally (updates).
- **`duration`**: Pull if the `last_updated` time is older than the specified interval (e.g., `@1h`, `@1d`).

**Sources:** [pkg/catalog_next/catalog.go:199-216](), [pkg/catalog_next/show.go:36-78]()

### Pull Record Tracking

To support the `initial` pull policy, the gateway maintains a `pull_record` table that logs the first time a specific OCI reference was pulled.

```go
func (d *dao) CheckPullRecord(ctx context.Context, ref string) (bool, error) {
	const query = `SELECT count(*) FROM pull_record WHERE ref = $1`
    // ...
}
```

**Sources:** [pkg/db/pull_record.go:1-35](), [pkg/catalog_next/show.go:32-35]()

## Implementation Details

### Data Flow: Registry to Database

1. **Parse**: `name.ParseReference(refStr)` converts the string to a structured OCI reference.
2. **Read**: `oci.ReadArtifact[CatalogArtifact]` performs the network request and unmarshals the JSON/YAML payload.
3. **Resolve**: If the artifact contains servers of type `image` but lacks a `Snapshot`, the gateway calls `docker.InspectImage` to fill in the missing metadata.
4. **Convert**: `Catalog.ToDb()` maps the high-level artifact to the relational `db.Catalog` and `db.CatalogServer` structures.
5. **Persist**: `dao.UpsertCatalog` performs an atomic transaction to delete old server records and insert the new catalog state.

**Sources:** [pkg/catalog_next/pull.go:41-87](), [pkg/db/catalog.go:79-121](), [pkg/catalog_next/catalog.go:110-145]()

### Error Handling

- **Digest Mismatch**: If a reference with a digest is provided but the content doesn't match, the OCI client returns an error.
- **Validation**: `catalog.Validate()` ensures that all server definitions are complete (e.g., an `image` type server must have an `image` field) and that server names within a catalog are unique.

**Sources:** [pkg/catalog_next/catalog.go:164-197](), [pkg/catalog_next/catalog_test.go:255-280]()

---

# Page: Legacy vs Modern Catalogs

# Legacy vs Modern Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/catalog/add.go](cmd/docker-mcp/catalog/add.go)
- [cmd/docker-mcp/catalog/catalog.go](cmd/docker-mcp/catalog/catalog.go)
- [cmd/docker-mcp/catalog/config.go](cmd/docker-mcp/catalog/config.go)
- [cmd/docker-mcp/catalog/create.go](cmd/docker-mcp/catalog/create.go)
- [cmd/docker-mcp/catalog/fork.go](cmd/docker-mcp/catalog/fork.go)
- [cmd/docker-mcp/catalog/import.go](cmd/docker-mcp/catalog/import.go)
- [cmd/docker-mcp/catalog/init.go](cmd/docker-mcp/catalog/init.go)
- [cmd/docker-mcp/catalog/reset.go](cmd/docker-mcp/catalog/reset.go)
- [cmd/docker-mcp/catalog/reset_test.go](cmd/docker-mcp/catalog/reset_test.go)
- [cmd/docker-mcp/catalog/rm.go](cmd/docker-mcp/catalog/rm.go)
- [cmd/docker-mcp/catalog/update.go](cmd/docker-mcp/catalog/update.go)

</details>



This document explains the two distinct catalog systems in the Docker MCP Gateway: the legacy file-based catalog system and the modern database-backed catalog system. These systems manage collections of MCP server definitions, with different storage mechanisms, distribution methods, and update strategies.

For information about catalog operations and commands, see [Catalog Operations](#5.4). For details on catalog storage as OCI artifacts, see [OCI Artifact Storage](#5.5). For overall catalog architecture, see [Catalog System Architecture](#5.1).

## Overview

The MCP Gateway supports two catalog implementations that serve the same purpose but use fundamentally different architectures:

| Aspect | Legacy Catalogs | Modern Catalogs |
|--------|----------------|-----------------|
| Storage | YAML/JSON files in `~/.docker/mcp/catalogs/` | SQLite database tables |
| Distribution | HTTP URL downloads | OCI registry push/pull |
| Commands | `docker mcp catalog import/update/add/fork` | `docker mcp catalog pull/push/create/tag` |
| Feature Flag | Active when `profiles` feature is **disabled** | Active when `profiles` feature is **enabled** |
| Package | `cmd/docker-mcp/catalog` | `pkg/catalog_next` |
| Configuration | `catalog.json` registry file | Database `catalog` and `catalog_server` tables |

The `profiles` feature flag controls which system is active. When profiles are disabled (default in Community Edition), the legacy system is used. When profiles are enabled (default in Docker Desktop), the modern system is used.

**Sources:** [cmd/docker-mcp/catalog/config.go:1-77](), [cmd/docker-mcp/catalog/catalog.go:1-20]()

## Legacy Catalog System

### Storage Architecture

Legacy catalogs are stored as individual YAML files in the `~/.docker/mcp/catalogs/` directory, with a central registry file at `~/.docker/mcp/catalog.json` that tracks catalog metadata.

```mermaid
graph TB
    subgraph "File System"
        CatalogJSON["catalog.json<br/>Registry Metadata"]
        CatalogsDir["catalogs/<br/>Directory"]
        DockerMCP["docker-mcp.yaml<br/>Docker Official Catalog"]
        UserCat["my-catalog.yaml<br/>User Catalogs"]
    end
    
    subgraph "Config Structure"
        ConfigStruct["catalog.Config struct<br/>map[string]Catalog"]
        CatalogMeta["catalog.Catalog metadata<br/>DisplayName, URL, LastUpdate"]
    end
    
    subgraph "YAML Content"
        YAMLMeta["catalog.MetaData<br/>name: docker-mcp<br/>displayName: Docker MCP Catalog"]
        Registry["registry:<br/>  dockerhub:<br/>  docker:"]
        ServerDef["Server definitions<br/>image, tools, description"]
    end
    
    CatalogJSON --> ConfigStruct
    ConfigStruct --> CatalogMeta
    CatalogsDir --> DockerMCP
    CatalogsDir --> UserCat
    DockerMCP --> YAMLMeta
    YAMLMeta --> Registry
    Registry --> ServerDef
```

**Diagram: Legacy Catalog File Structure**

The `Config` struct in [cmd/docker-mcp/catalog/config.go:10-18]() maintains a map of catalog names to catalog metadata:

```go
type Config struct {
	Catalogs map[string]Catalog `json:"catalogs"`
}

type Catalog struct {
	DisplayName string `json:"displayName"`
	URL         string `json:"url,omitempty"`
	LastUpdate  string `json:"lastUpdate,omitempty"`
}
```

**Sources:** [cmd/docker-mcp/catalog/config.go:10-18](), [cmd/docker-mcp/catalog/catalog.go:34-45]()

### Command Operations

The legacy system provides file-based catalog management commands. These commands interact with the local filesystem and remote HTTP endpoints.

```mermaid
graph LR
    subgraph "Legacy Commands"
        Import["catalog.Import()<br/>Download from URL"]
        Update["catalog.Update()<br/>Refresh from URL"]
        Add["catalog.Add()<br/>Copy server between catalogs"]
        Fork["catalog.Fork()<br/>Duplicate catalog"]
        Create["catalog.Create()<br/>New empty catalog"]
        Rm["catalog.Rm()<br/>Delete catalog"]
        Reset["catalog.Reset()<br/>Remove all except Docker"]
    end
    
    subgraph "File Operations"
        ReadConfig["catalog.ReadConfig()<br/>Load catalog.json"]
        WriteConfig["catalog.WriteConfig()<br/>Save catalog.json"]
        ReadCatalogFile["catalog.ReadCatalogFile()<br/>Load YAML"]
        WriteCatalogFile["catalog.WriteCatalogFile()<br/>Save YAML"]
        DownloadFile["catalog.DownloadFile()<br/>HTTP GET"]
    end
    
    Import --> DownloadFile
    DownloadFile --> WriteCatalogFile
    Import --> WriteConfig
    
    Update --> DownloadFile
    Update --> WriteCatalogFile
    
    Add --> ReadCatalogFile
    Add --> WriteCatalogFile
    
    Fork --> ReadCatalogFile
    Fork --> WriteCatalogFile
    
    Create --> WriteConfig
    Create --> WriteCatalogFile
    
    Rm --> WriteConfig
    
    Reset --> WriteConfig
    Reset --> Import
```

**Diagram: Legacy Catalog Command Flow**

**Sources:** [cmd/docker-mcp/catalog/import.go:46-104](), [cmd/docker-mcp/catalog/update.go:12-41](), [cmd/docker-mcp/catalog/add.go:58-99](), [cmd/docker-mcp/catalog/create.go:11-49](), [cmd/docker-mcp/catalog/rm.go:12-47](), [cmd/docker-mcp/catalog/reset.go:10-25]()

### Docker Catalog URL Versioning

The legacy Docker catalog supports multiple URL versions based on the `mcp-oauth-dcr` feature flag:

| Version | URL | Used When |
|---------|-----|-----------|
| v2 | `https://desktop.docker.com/mcp/catalog/v2/catalog.yaml` | `mcp-oauth-dcr` disabled (default) |
| v3 | `https://desktop.docker.com/mcp/catalog/v3/catalog.yaml` | `mcp-oauth-dcr` enabled |

The `GetDockerCatalogURL()` function in [cmd/docker-mcp/catalog/catalog.go:27-32]() determines the appropriate URL:

```go
func GetDockerCatalogURL(mcpOAuthDcrEnabled bool) string {
	if mcpOAuthDcrEnabled {
		return DockerCatalogURLV3
	}
	return DockerCatalogURLV2
}
```

The update mechanism in [cmd/docker-mcp/catalog/update.go:62-80]() automatically switches between v2 and v3 URLs based on the feature flag state during the `updateCatalog` execution.

**Sources:** [cmd/docker-mcp/catalog/catalog.go:11-32](), [cmd/docker-mcp/catalog/update.go:51-108]()

## Backup and Restore

The legacy system uses a simple JSON-based backup mechanism. The `Backup` struct captures all configuration files and catalog YAML contents.

```go
type Backup struct {
	Config       string            `json:"config"`
	Registry     string            `json:"registry"`
	Catalog      string            `json:"catalog"`
	CatalogFiles map[string]string `json:"catalogFiles"`
	Tools        string            `json:"tools"`
}
```

When `backup.Dump()` is called, it reads the central `catalog.json` registry via `catalog.ReadConfig()` and iterates through all catalogs to read their individual YAML files using `config.ReadCatalogFile(name)`.

**Sources:** [cmd/docker-mcp/backup/types.go:3-9](), [cmd/docker-mcp/backup/dump.go:12-56](), [cmd/docker-mcp/backup/restore.go:11-53]()

## Key Architectural Differences

### Data Model Comparison

```mermaid
graph TB
    subgraph "Legacy Data Model"
        LegacyYAML["YAML File<br/>name, displayName, registry"]
        LegacyRegistry["registry:<br/>Map of server names"]
        LegacyServer["Server Definition<br/>image, tools, description"]
        FlatStructure["Flat structure<br/>No type distinction"]
    end
    
    subgraph "Modern Data Model"
        ModernCatalog["Catalog<br/>Ref, Digest, Title, Source"]
        ModernServers["Servers []Server<br/>Typed collection"]
        ServerTypes["Type: image | registry | remote"]
        Snapshots["Snapshot: ServerSnapshot<br/>Complete metadata"]
        Digest["Content-addressable<br/>SHA256 digest"]
    end
    
    subgraph "Storage"
        FileSystem["File System<br/>~/.docker/mcp/catalogs/*.yaml"]
        Database["SQLite Database<br/>catalog & catalog_server tables"]
    end
    
    LegacyYAML --> LegacyRegistry
    LegacyRegistry --> LegacyServer
    LegacyServer --> FlatStructure
    FlatStructure --> FileSystem
    
    ModernCatalog --> ModernServers
    ModernServers --> ServerTypes
    ModernServers --> Snapshots
    ModernCatalog --> Digest
    ModernServers --> Database
```

**Diagram: Legacy vs Modern Data Model Architecture**

**Sources:** [cmd/docker-mcp/catalog/catalog.go:34-53](), [cmd/docker-mcp/catalog/config.go:10-18]()

### Update Mechanisms

| Aspect | Legacy | Modern |
|--------|--------|--------|
| Update Command | `docker mcp catalog update` | `docker mcp catalog pull` |
| Source | HTTP URL or local file path | OCI registry pull |
| Trigger | Manual per catalog or all | Sophisticated pull options (duration, missing) |
| Versioning | LastUpdate timestamp string | OCI digests and snapshots |
| Caching | Local file overwrite | Database state management |

In the legacy system, `updateCatalog` [cmd/docker-mcp/catalog/update.go:51-108]() checks if a URL is valid via `isValidURL` [cmd/docker-mcp/catalog/import.go:16-25](), downloads the content, and writes it to disk using `WriteCatalogFile` [cmd/docker-mcp/catalog/config.go:74-76]().

**Sources:** [cmd/docker-mcp/catalog/update.go:51-108](), [cmd/docker-mcp/catalog/import.go:16-44]()

### Code Package Organization

```mermaid
graph TB
    subgraph "Legacy Package: cmd/docker-mcp/catalog"
        LegacyConfig["config.go<br/>Config, ReadConfig, WriteConfig"]
        Import["import.go<br/>Import, DownloadFile"]
        Update["update.go<br/>Update, updateCatalog"]
        Add["add.go<br/>Add, ValidateArgs"]
        Create["create.go<br/>Create"]
        Rm["rm.go<br/>Rm"]
        Reset["reset.go<br/>Reset"]
        CatalogUtil["catalog.go<br/>MetaData, GetDockerCatalogURL"]
    end
    
    subgraph "Backup Package: cmd/docker-mcp/backup"
        Dump["dump.go<br/>Dump()"]
        Restore["restore.go<br/>Restore()"]
        Types["types.go<br/>Backup struct"]
    end
    
    LegacyConfig --> Import
    Import --> Update
    Update --> CatalogUtil
    Add --> Create
    Create --> Rm
    Rm --> Reset
    
    Dump --> LegacyConfig
    Restore --> LegacyConfig
```

**Diagram: Code Package Organization for Legacy Catalogs**

**Sources:** [cmd/docker-mcp/catalog/]() directory structure, [cmd/docker-mcp/backup/]() directory structure.

---

# Page: Registry Server Conversion

# Registry Server Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/catalog/pypi.go](pkg/catalog/pypi.go)
- [pkg/catalog/pypi_test.go](pkg/catalog/pypi_test.go)
- [pkg/catalog/registry_to_catalog.go](pkg/catalog/registry_to_catalog.go)
- [pkg/catalog/registry_to_catalog_test.go](pkg/catalog/registry_to_catalog_test.go)
- [pkg/catalog_next/create.go](pkg/catalog_next/create.go)
- [pkg/catalog_next/create_test.go](pkg/catalog_next/create_test.go)
- [pkg/oci/types.go](pkg/oci/types.go)
- [pkg/registryapi/client.go](pkg/registryapi/client.go)
- [pkg/workingset/registry_conversion_test.go](pkg/workingset/registry_conversion_test.go)
- [test/mocks/registryapi.go](test/mocks/registryapi.go)

</details>



## Overview

This document describes the conversion process from MCP Community Registry server format to Docker MCP Gateway's internal catalog format. The conversion is performed when importing servers from the community registry (e.g., `registry.modelcontextprotocol.io`) into local catalogs.

For information about creating catalogs from registry servers, see [5.2 Catalog Creation and Sources](). For details on catalog storage and structure, see [5.1 Catalog System Architecture]().

## Conversion Architecture

The registry server conversion system transforms servers from the standardized MCP registry schema into the internal catalog format used by profiles and the gateway. The conversion handles three primary package types: OCI (Docker images), PyPI (Python packages), and Remote (HTTP/SSE servers).

The primary logic resides in `pkg/catalog/registry_to_catalog.go`, which implements the mapping between the `v0.ServerJSON` (from the registry) and the `catalog.Server` (internal) structures.

Title: Registry Conversion Flow
```mermaid
graph TB
    subgraph "Input: MCP Registry Format"
        RegServer["v0.ServerJSON<br/>(Community Registry)"]
        RegPkgs["Packages[]<br/>(OCI, PyPI, npm, etc)"]
        RegRemotes["Remotes[]<br/>(HTTP/SSE endpoints)"]
        RegVars["Variables<br/>(secrets, config, env)"]
    end
    
    subgraph "Conversion Layer"
        Transform["TransformToDocker()<br/>registry_to_catalog.go"]
        PkgResolver["Package Resolution<br/>OCI > PyPI > Remote"]
        VarCollector["collectVariables()<br/>Extract all inputs"]
        VarSeparator["separateSecretsAndConfig()<br/>IsSecret flag"]
    end
    
    subgraph "Output: Catalog Format"
        CatServer["catalog.Server"]
        CatImage["Image: string"]
        CatCommand["Command: []string"]
        CatSecrets["Secrets[]"]
        CatConfig["Config[]"]
        CatRemote["Remote{}"]
    end
    
    RegServer --> Transform
    RegPkgs --> PkgResolver
    RegRemotes --> PkgResolver
    RegVars --> VarCollector
    
    Transform --> PkgResolver
    PkgResolver --> Transform
    VarCollector --> VarSeparator
    VarSeparator --> Transform
    
    Transform --> CatServer
    Transform --> CatImage
    Transform --> CatCommand
    Transform --> CatSecrets
    Transform --> CatConfig
    Transform --> CatRemote
```

**Sources:**
- [pkg/catalog/registry_to_catalog.go:1-567]()
- [pkg/catalog_next/create.go:212-296]()

## Conversion Entry Point

The primary conversion function is `TransformToDocker` which takes a `v0.ServerJSON` from the registry and produces a `catalog.Server`.

| Function | Purpose | Returns |
|----------|---------|---------|
| `TransformToDocker(ctx, serverDetail, opts...)` | Main conversion | `(*Server, TransformSource, error)` |
| `TransformSourceOCI` | Indicates OCI package was used | Constant |
| `TransformSourcePyPI` | Indicates PyPI package was used | Constant |
| `TransformSourceRemote` | Indicates remote endpoint was used | Constant |

**Sources:**
- [pkg/catalog/registry_to_catalog.go:409-567]()
- [pkg/catalog/registry_to_catalog.go:23-27]()

## Package Type Resolution

The conversion system follows a priority order when multiple package types are available. The gateway prioritizes local execution via Docker (OCI) or `uv` (PyPI) before falling back to remote endpoints.

Title: Package Priority Selection
```mermaid
graph TD
    Start["Start Conversion"]
    CheckOCI{"OCI package<br/>with stdio?"}
    CheckPyPI{"PyPI package<br/>with stdio?<br/>(if allowPyPI)"}
    CheckRemote{"Remote<br/>endpoint?"}
    
    UseOCI["Use OCI<br/>Source: TransformSourceOCI"]
    UsePyPI["Use PyPI<br/>Source: TransformSourcePyPI"]
    UseRemote["Use Remote<br/>Source: TransformSourceRemote"]
    
    Error["Error:<br/>ErrIncompatibleServer"]
    
    Start --> CheckOCI
    CheckOCI -->|Yes| UseOCI
    CheckOCI -->|No| CheckPyPI
    CheckPyPI -->|Yes| UsePyPI
    CheckPyPI -->|No| CheckRemote
    CheckRemote -->|Yes| UseRemote
    CheckRemote -->|No| Error
```

**Package Type Characteristics:**

| Type | Registry Type | Transport | Output |
|------|--------------|-----------|--------|
| OCI | `"oci"` | `"stdio"` | `Server.Image`, `Server.Type = "server"` |
| PyPI | `"pypi"` | `"stdio"` | `Server.Image` (uv), `Server.Command` (uvx), `Server.LongLived = true` |
| Remote | N/A | `"sse"` or `"streamable-http"` | `Server.Remote`, `Server.Type = "remote"` |

**Sources:**
- [pkg/catalog/registry_to_catalog.go:420-498]()

## Server Name Canonicalization

Server names from the registry (e.g., `io.github.user/server-name`) are canonicalized by replacing `/` and `.` with `-` using `extractServerName`.

```go
// Example: "io.github.user/server-name" -> "io-github-user-server-name"
func extractServerName(fullName string) string
```

This canonicalized name is used as:
- The `Server.Name` field.
- The prefix for config variables (e.g., `io-github-user-server-name.variable`).
- The prefix for secret names (e.g., `io-github-user-server-name.API_KEY`).

**Sources:**
- [pkg/catalog/registry_to_catalog.go:63-68]()
- [pkg/catalog/registry_to_catalog.go:419]()

## Variable Collection and Processing

Variables are collected from multiple sources in the registry server definition. The `collectVariables` function scans package arguments, runtime arguments, environment variables, and remote headers.

Title: Variable Processing Logic
```mermaid
graph LR
    subgraph "Variable Sources"
        PkgArgs["Package Arguments<br/>.Variables{}"]
        RuntimeArgs["Runtime Arguments<br/>.Variables{}"]
        EnvVars["Environment Variables<br/>.Variables{} + direct"]
        Headers["Remote Headers<br/>.Variables{}"]
    end
    
    subgraph "Processing"
        Collector["collectVariables()"]
        Separator["separateSecretsAndConfig()"]
    end
    
    subgraph "Outputs"
        Secrets["secrets map<br/>(IsSecret=true)"]
        Config["config map<br/>(IsSecret=false)"]
    end
    
    PkgArgs --> Collector
    RuntimeArgs --> Collector
    EnvVars --> Collector
    Headers --> Collector
    
    Collector --> Separator
    Separator --> Secrets
    Separator --> Config
```

**Variable Collection Logic:**

| Source | Code Location | Special Handling |
|--------|---------------|------------------|
| Package Arguments | `pkg.PackageArguments[].Variables` | Collected from nested variables |
| Runtime Arguments | `pkg.RuntimeArguments[].Variables` | Collected from nested variables |
| Environment Variables (nested) | `pkg.EnvironmentVariables[].Variables` | Collected from interpolation |
| Environment Variables (direct) | `pkg.EnvironmentVariables[]` | When `Value == ""` and has `IsSecret/IsRequired` |
| Remote Headers | `remote.Headers[].Variables` | Collected from interpolation |

**Sources:**
- [pkg/catalog/registry_to_catalog.go:70-111]()
- [pkg/catalog/registry_to_catalog.go:113-126]()

## Variable Interpolation Syntax

The conversion transforms registry variable references (wrapped in single braces `{}`) to gateway-compatible interpolation (double braces `{{}}` for config, or `${}` for secrets).

| Variable Type | Registry Format | Catalog Format | Example |
|---------------|----------------|----------------|---------|
| Config (non-secret) | `{varname}` | `{{servername.varname}}` | `{{filesystem.log_level}}` |
| Secret (in env/volume) | `{varname}` | `${VARNAME}` | `${API_KEY}` |
| Secret (in header) | `{varname}` | `${VARNAME}` | `${API_KEY}` |

The function `restoreInterpolatedValue` performs this transformation.

**Sources:**
- [pkg/catalog/registry_to_catalog.go:233-249]()
- [pkg/catalog/registry_to_catalog.go:373-379]()

## Config Schema Generation

Non-secret variables are converted to JSON Schema config objects via `buildConfigSchema`. This allows AI clients to prompt users for missing configuration.

**Type Mapping:**

| Registry Format | JSON Schema Type |
|----------------|------------------|
| `model.FormatString` | `"string"` |
| `model.FormatNumber` | `"number"` |
| `model.FormatBoolean` | `"boolean"` |
| Default | `"string"` |

**Sources:**
- [pkg/catalog/registry_to_catalog.go:128-175]()
- [pkg/catalog/registry_to_catalog.go:502-504]()

## PyPI Package Conversion

PyPI packages require special handling to generate `uvx` commands. The system uses a `PyPIVersionResolver` to query the PyPI API for the `requires_python` field to select the appropriate Docker base image.

Title: PyPI Resolution Strategy
```mermaid
graph TB
    subgraph "PyPI Package Input"
        PyPI_Id["Identifier:<br/>slack-mcp-server"]
        PyPI_Ver["Version: 0.1.0"]
    end
    
    subgraph "Version Resolution"
        Resolver["PyPIVersionResolver"]
        Query["Query PyPI API<br/>/pypi/package/version/json"]
        Parse["parsePythonVersion()"]
    end
    
    subgraph "extractPyPIInfo()"
        ImgTag["pythonVersionToImageTag()"]
        CmdBuild["Build uvx command"]
        VolBuild["Build cache volume"]
    end
    
    subgraph "Catalog Output"
        Cat_Image["Image: ghcr.io/astral-sh/uv:python3.12-bookworm-slim"]
        Cat_Cmd["Command: [uvx, --from, pkg==0.1.0, pkg]"]
        Cat_Vol["Volumes: [docker-mcp-uv-cache-server:/root/.cache/uv]"]
    end
    
    PyPI_Id --> Resolver
    PyPI_Ver --> Resolver
    Resolver --> Query
    Query --> Parse
    Parse --> ImgTag
    ImgTag --> Cat_Image
    PyPI_Id --> CmdBuild
    CmdBuild --> Cat_Cmd
```

**PyPI Conversion Details:**

| Component | Implementation | Example Output |
|-----------|----------------|----------------|
| Image | `pythonVersionToImageTag(version)` | `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` |
| Command Base | `["uvx"]` | Always starts with `uvx` |
| Version Pin | `--from pkg==version` | `--from slack-mcp-server==0.1.0` |
| Cache Volume | `docker-mcp-uv-cache-{servername}:/root/.cache/uv` | Prevents cross-contamination |

**Sources:**
- [pkg/catalog/registry_to_catalog.go:202-231]()
- [pkg/catalog/pypi.go:22-79]()
- [pkg/catalog/pypi.go:127-135]()

## Remote Server Conversion

Remote servers (SSE/HTTP endpoints) are converted with headers and OAuth support. If `_meta.publisher-provided.oauth` exists in the registry metadata, it is parsed into the catalog's OAuth structure.

**Sources:**
- [pkg/catalog/registry_to_catalog.go:381-400]()
- [pkg/catalog/registry_to_catalog.go:542-552]()

## Integration with Catalog Creation

The conversion is invoked during catalog creation from the community registry via `createCatalogFromCommunityRegistry` in `pkg/catalog_next/create.go`.

Title: Community Catalog Creation
```mermaid
graph TB
    subgraph "Catalog Create Flow"
        Input["User: docker mcp catalog create"]
        Fetch["registryClient.ListServers()"]
        Loop["For each server"]
    end
    
    subgraph "Per-Server Conversion"
        Transform["TransformToDocker()"]
        Check{"Incompatible?"}
        Append["Append to catalog.Servers[]"]
    end
    
    subgraph "Finalization"
        Sort["Sort by name"]
        Store["dao.UpsertCatalog()"]
    end
    
    Input --> Fetch
    Fetch --> Loop
    Loop --> Transform
    Transform --> Check
    Check -->|No| Append
    Append --> Loop
    Loop --> Sort
    Sort --> Store
```

**Sources:**
- [pkg/catalog_next/create.go:212-296]()
- [pkg/catalog_next/create.go:89-92]()

## Error Handling

The conversion returns `ErrIncompatibleServer` when no compatible package type is found (e.g., only `npm` or `nuget` packages are listed without a remote endpoint).

**Sources:**
- [pkg/catalog/registry_to_catalog.go:16-18]()
- [pkg/catalog/registry_to_catalog.go:497-499]()
- [pkg/catalog_next/create.go:225-234]()

---

# Page: Server Management

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



Server management encompasses the operations for enabling, disabling, configuring, and inspecting individual MCP servers within the Docker MCP Gateway system. This page provides an overview of server management concepts and workflows. For profile-based server management in modern mode, see [Profile Server Management](#4.3). For catalog operations that define available servers, see [Catalog Management](#5).

## Server Management Modes

The MCP Gateway supports two distinct server management modes depending on whether the `profiles` feature flag is enabled:

**Legacy Mode (profiles feature disabled):**
- Servers are enabled/disabled in `registry.yaml` via `docker mcp server enable/disable`.
- Configuration stored in `config.yaml` as a flat map of server names to config values.
- Single global set of enabled servers managed via file-based state.

**Modern Mode (profiles feature enabled):**
- Servers managed through profiles/working sets via `docker mcp profile server add/remove`.
- Configuration stored in SQLite database with profile isolation.
- Multiple profiles can have different enabled servers.
- The `docker mcp server` commands become obsolete in this mode [cmd/docker-mcp/commands/server.go:28-33]().

This page focuses on legacy mode server management. For modern mode, see [Profile Server Management](#4.3).

Sources: [cmd/docker-mcp/commands/server.go:22-34]()

## Server Management Architecture

```mermaid
graph TB
    subgraph "CLI Commands [cmd/docker-mcp/commands/server.go]"
        EnableCmd["docker mcp server enable<br/>(server.Enable)"]
        DisableCmd["docker mcp server disable<br/>(server.Disable)"]
        ListCmd["docker mcp server ls<br/>(server.List)"]
        InspectCmd["docker mcp server inspect<br/>(server.Inspect)"]
    end
    
    subgraph "Configuration Files [pkg/config]"
        RegistryYAML["registry.yaml<br/>(config.Registry)"]
        ConfigYAML["config.yaml<br/>(config.ParseConfig)"]
        CatalogYAML["catalog files<br/>(catalog.Catalog)"]
    end
    
    subgraph "Data Operations [cmd/docker-mcp/server]"
        ReadRegistry["config.ReadRegistry"]
        ParseRegistry["config.ParseRegistryConfig"]
        WriteRegistry["config.WriteRegistry"]
        GetCatalog["catalog.Get/GetWithOptions"]
        LoadMerged["loadRegistryWithConfig"]
    end
    
    subgraph "Server State Entities"
        Tile["config.Tile<br/>{Ref, Config}"]
        Server["catalog.Server<br/>{Description, Secrets, OAuth, Config}"]
        ListEntry["ListEntry<br/>{Name, Secrets, Config, OAuth, Policy}"]
    end
    
    subgraph "Status Calculation [cmd/docker-mcp/server/ls.go]"
        ValidateConfig["validateConfigRequirements"]
        GetSecrets["getConfiguredSecretNames"]
        CheckOAuth["OAuth status check"]
        ConfigStatus["ConfigStatus<br/>(None/Required/Partial/Done)"]
    end
    
    EnableCmd --> ReadRegistry
    DisableCmd --> ReadRegistry
    ListCmd --> LoadMerged
    
    LoadMerged --> ReadRegistry
    ReadRegistry --> RegistryYAML
    
    EnableCmd --> GetCatalog
    DisableCmd --> GetCatalog
    ListCmd --> GetCatalog
    
    GetCatalog --> CatalogYAML
    
    EnableCmd --> WriteRegistry
    DisableCmd --> WriteRegistry
    WriteRegistry --> RegistryYAML
    
    RegistryYAML -.contains.-> Tile
    CatalogYAML -.contains.-> Server
    
    ListCmd --> ValidateConfig
    ListCmd --> GetSecrets
    ListCmd --> CheckOAuth
    
    ValidateConfig --> ConfigStatus
    GetSecrets --> ConfigStatus
    CheckOAuth --> ConfigStatus
    
    ConfigStatus --> ListEntry
    
    InspectCmd --> GetCatalog
    InspectCmd --> Server
```

**Server Management Data Flow**

Sources: [cmd/docker-mcp/server/enable.go:18-131](), [cmd/docker-mcp/server/ls.go:36-181](), [cmd/docker-mcp/server/registry_config.go:14-52]()

## Registry and Tile Model

The `registry.yaml` file stores the list of enabled servers using a map structure defined in `config.Registry` [cmd/docker-mcp/server/enable.go:43-45]().

| Component | Type | Description |
|-----------|------|-------------|
| `config.Registry` | struct | Top-level registry structure containing a `Servers` map. |
| `config.Tile` | struct | Per-server entry with `Ref` (unused in legacy) and `Config`. |
| Server Name | string | Map key identifying the server, must match catalog entry. |

The registry acts as an allowlist. When a server is enabled, it is added to the map [cmd/docker-mcp/server/enable.go:59-61](). On every update, the system cleans the registry by removing servers no longer present in the catalog [cmd/docker-mcp/server/enable.go:48-54]().

Sources: [cmd/docker-mcp/server/enable.go:43-54](), [cmd/docker-mcp/server/registry_config.go:14-52]()

## Server Enable Workflow

```mermaid
sequenceDiagram
    participant CLI as docker mcp server enable
    participant Enable as server.Enable
    participant Registry as config.ReadRegistry
    participant Catalog as catalog.GetWithOptions
    participant OAuth as pkg/oauth
    
    CLI->>Enable: serverNames, mcpOAuthDcrEnabled
    Enable->>Registry: Read registry.yaml
    Registry-->>Enable: config.Registry
    
    Enable->>Catalog: Get catalog data
    Catalog-->>Enable: catalog.Catalog
    
    Enable->>Enable: Filter registry (remove missing from catalog)
    
    loop For each serverName in add
        Enable->>Catalog: Validate existence
        alt Found
            Enable->>Enable: Add config.Tile to updatedRegistry
            
            alt mcpOAuthDcrEnabled AND HasExplicitOAuthProviders
                alt IsCEMode
                    Enable-->>CLI: Hint: run oauth authorize
                else Desktop Mode
                    Enable->>OAuth: RegisterProviderForLazySetup
                end
            else Remote server + mcpOAuthDcrEnabled
                Enable->>OAuth: RegisterProviderForDynamicDiscovery
            end
        else Not Found
            Enable-->>CLI: Return error
        end
    end
    
    Enable->>Registry: config.WriteRegistry (YAML)
    Enable-->>CLI: Success + Tip hints
```

**Server Enable Process**

The enable workflow validates servers against the catalog and handles OAuth registration if the `mcp-oauth-dcr` feature is enabled [cmd/docker-mcp/server/enable.go:63-91]().

Sources: [cmd/docker-mcp/server/enable.go:22-131]()

## Configuration Status System

Server configuration status is calculated across three dimensions: **Secrets**, **Config**, and **OAuth**. The `ConfigStatus` type defines four possible states [cmd/docker-mcp/server/ls.go:17-24]():

| Status | Value | Meaning |
|--------|-------|---------|
| `ConfigStatusNone` | `"none"` | No configuration needed for this dimension. |
| `ConfigStatusRequired` | `"required"` | Configuration needed but not set. |
| `ConfigStatusPartial` | `"partial"` | Some configuration set but not all. |
| `ConfigStatusDone` | `"done"` | All configuration complete. |

### Secrets Status Calculation

The system queries Docker Desktop secrets via `getConfiguredSecretNames()` [cmd/docker-mcp/server/secret_config.go:11-25](). Status is determined by comparing required secrets in the catalog against configured names:
- `ConfigStatusDone`: All required secrets present [cmd/docker-mcp/server/ls.go:130]().
- `ConfigStatusPartial`: Some but not all secrets present [cmd/docker-mcp/server/ls.go:132]().
- `ConfigStatusRequired`: No secrets present [cmd/docker-mcp/server/ls.go:134]().

Sources: [cmd/docker-mcp/server/ls.go:124-137](), [cmd/docker-mcp/server/secret_config.go:9-25]()

### Config Status Calculation

Config status uses JSON Schema validation to determine completeness:
1. `collectFields()` extracts required config field paths from the schema [cmd/docker-mcp/server/registry_config.go:90-102]().
2. `flattenMap()` converts nested user config to dot-notation keys [cmd/docker-mcp/server/registry_config.go:125-144]().
3. `validateConfigRequirements()` compares keys and counts non-empty values [cmd/docker-mcp/server/registry_config.go:147-191]().

Sources: [cmd/docker-mcp/server/registry_config.go:146-191]()

### OAuth Status Calculation

The system checks authorized apps via the `desktop.AuthClient` [cmd/docker-mcp/server/ls.go:73-80](). It matches authorized apps by either the provider name or the server name (for Dynamic Client Registration) [cmd/docker-mcp/server/ls.go:142-160]().

Sources: [cmd/docker-mcp/server/ls.go:140-167]()

## Server List and Inspect

The `docker mcp server ls` command displays enabled servers and their status [cmd/docker-mcp/commands/server.go:36-137](). It uses batch policy evaluation via `policyClient.EvaluateBatch` for efficiency [cmd/docker-mcp/server/ls.go:101-104]().

The `docker mcp server inspect` command provides details:
- For server names: Returns the catalog definition as JSON [cmd/docker-mcp/commands/server.go:175-187]().
- For OCI references: Inspects the artifact directly via `oci.InspectArtifact` [cmd/docker-mcp/commands/server.go:170-173]().

Sources: [cmd/docker-mcp/commands/server.go:36-189](), [cmd/docker-mcp/server/ls.go:36-181]()

## Configuration Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        RegistryYAML["registry.yaml<br/>(Enabled List)"]
        ConfigYAML["config.yaml<br/>(User Values)"]
    end
    
    subgraph "Merging [server.loadRegistryWithConfig]"
        ReadReg["config.ReadRegistry"]
        ReadConf["config.ReadConfig"]
        Merge["Merge user values into<br/>config.Tile.Config"]
    end
    
    subgraph "Output"
        MergedReg["config.Registry<br/>(Single source of truth)"]
    end
    
    RegistryYAML --> ReadReg
    ConfigYAML --> ReadConf
    ReadReg --> Merge
    ReadConf --> Merge
    Merge --> MergedReg
```

**Configuration Merge Strategy**

`config.yaml` is the single source of truth for all config values. The `loadRegistryWithConfig` function ignores any `Config` values in `registry.yaml` and populates the `config.Tile` structure directly from `config.yaml` [cmd/docker-mcp/server/registry_config.go:12-52]().

Sources: [cmd/docker-mcp/server/registry_config.go:12-52]()

---

# Page: Server Enable and Disable

# Server Enable and Disable

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



This page documents the `docker mcp server enable` and `docker mcp server disable` commands, which manage which MCP servers are active in **legacy mode** (when the `profiles` feature flag is disabled). These commands modify the `registry.yaml` configuration file to control which servers from the catalog should be loaded by the Gateway.

**Note:** When the `profiles` feature flag is enabled, these commands are replaced by profile-based server management. See [Profile Server Management]() for the modern approach. For information about checking server configuration status, see [Server Configuration Status]().

---

## Commands Overview

The server enable and disable functionality is exposed through two main CLI commands:

| Command | Aliases | Purpose | Arguments |
|---------|---------|---------|-----------|
| `docker mcp server enable` | `add` | Adds one or more servers to registry.yaml | Server names (1+) |
| `docker mcp server disable` | `remove`, `rm` | Removes one or more servers from registry.yaml | Server names (1+) |

Both commands accept multiple server names and operate on the `registry.yaml` file located at `~/.docker/mcp/registry.yaml`.

**Sources:** [cmd/docker-mcp/commands/server.go:139-159]()

---

## registry.yaml Structure

The `registry.yaml` file maintains the list of enabled servers. Its structure is minimal:

```yaml
registry:
  server-name:
    ref: ""
  another-server:
    ref: ""
```

Each enabled server is represented as a key under the `registry` section with an empty `ref` field (preserved for backward compatibility but currently unused). The presence of a server name in this file indicates it is enabled.

**Key characteristics:**
- **Single source of truth** for enabled servers in legacy mode.
- Parsed and validated by `config.ParseRegistryConfig()`.
- Only includes servers that exist in the catalog.
- Automatically cleaned up when servers are removed from catalog.

**Sources:** [cmd/docker-mcp/server/enable.go:27-36](), [cmd/docker-mcp/server/enable.go:47-54]()

---

## Enable Workflow

The enable workflow validates servers against the catalog, registers OAuth providers if needed, and updates the registry file.

### Enable Process Flow

```mermaid
flowchart TB
    Start["Enable(serverNames)"]
    ReadRegistry["Read registry.yaml<br/>(config.ReadRegistry)"]
    ParseRegistry["Parse registry config<br/>(config.ParseRegistryConfig)"]
    GetCatalog["Get catalog<br/>(catalog.GetWithOptions)"]
    
    CreateUpdated["Create updatedRegistry"]
    KeepExisting["Keep existing servers<br/>that are still in catalog"]
    
    ValidateLoop["For each server to enable"]
    CheckCatalog{"Server in<br/>catalog?"}
    AddToRegistry["Add server to<br/>updatedRegistry.Servers"]
    
    CheckOAuth{"Has explicit<br/>OAuth providers?"}
    CheckDCR{"DCR flag<br/>enabled?"}
    CheckCE{"CE mode?"}
    
    CEPrint["Print: Run 'docker mcp oauth authorize'"]
    DesktopRegister["RegisterProviderForLazySetup()"]
    DesktopSuccess["Print: OAuth provider configured"]
    DesktopFailure["Print: Warning + manual instructions"]
    
    CheckRemote{"Type=remote<br/>without OAuth?"}
    RemoteDCR{"DCR flag<br/>enabled?"}
    RemoteCE{"CE mode?"}
    RemoteCEPrint["Print: Run 'docker mcp oauth authorize' if needed"]
    RemoteDesktop["RegisterProviderForDynamicDiscovery()"]
    
    NotFound["Error: server not found in catalog"]
    
    EncodeYAML["Encode to YAML"]
    WriteFile["Write registry.yaml<br/>(config.WriteRegistry)"]
    ShowHint["Show hint:<br/>'docker mcp server ls'"]
    End["Return nil"]
    
    Start --> ReadRegistry
    ReadRegistry --> ParseRegistry
    ParseRegistry --> GetCatalog
    GetCatalog --> CreateUpdated
    CreateUpdated --> KeepExisting
    KeepExisting --> ValidateLoop
    
    ValidateLoop --> CheckCatalog
    CheckCatalog -->|Yes| AddToRegistry
    CheckCatalog -->|No| NotFound
    
    AddToRegistry --> CheckOAuth
    CheckOAuth -->|Yes| CheckDCR
    CheckOAuth -->|No| CheckRemote
    
    CheckDCR -->|Yes| CheckCE
    CheckDCR -->|No| CheckRemote
    
    CheckCE -->|Yes| CEPrint
    CheckCE -->|No| DesktopRegister
    
    DesktopRegister -->|Success| DesktopSuccess
    DesktopRegister -->|Failure| DesktopFailure
    
    CEPrint --> CheckRemote
    DesktopSuccess --> CheckRemote
    DesktopFailure --> CheckRemote
    
    CheckRemote -->|Yes| RemoteDCR
    CheckRemote -->|No| ValidateLoop
    
    RemoteDCR -->|Yes| RemoteCE
    RemoteDCR -->|No| ValidateLoop
    
    RemoteCE -->|Yes| RemoteCEPrint
    RemoteCE -->|No| RemoteDesktop
    
    RemoteCEPrint --> ValidateLoop
    RemoteDesktop --> ValidateLoop
    
    NotFound --> End
    ValidateLoop -->|Done| EncodeYAML
    EncodeYAML --> WriteFile
    WriteFile --> ShowHint
    ShowHint --> End
```

**Sources:** [cmd/docker-mcp/server/enable.go:22-131]()

### OAuth Provider Registration

When enabling a server with OAuth requirements and the `mcp-oauth-dcr` feature is enabled, the system registers OAuth providers:

1. **Explicit OAuth Providers** (`server.HasExplicitOAuthProviders()` returns true):
   - **CE Mode**: Prints instruction to run `docker mcp oauth authorize <server-name>` [cmd/docker-mcp/server/enable.go:66-67]().
   - **Desktop Mode**: Calls `pkgoauth.RegisterProviderForLazySetup()` to prepare provider for lazy initialization [cmd/docker-mcp/server/enable.go:70]().

2. **Remote Servers Without OAuth** (Type="remote", no `oauth.providers`):
   - **CE Mode**: Prints informational message about optional authentication [cmd/docker-mcp/server/enable.go:84-85]().
   - **Desktop Mode**: Calls `pkgoauth.RegisterProviderForDynamicDiscovery()` to probe for OAuth support [cmd/docker-mcp/server/enable.go:87]().

3. **DCR Feature Disabled**: Prints guidance about enabling the `mcp-oauth-dcr` feature flag [cmd/docker-mcp/server/enable.go:79-81]().

**Sources:** [cmd/docker-mcp/server/enable.go:63-91]()

---

## Disable Workflow

The disable workflow removes servers from the registry without performing cleanup of OAuth tokens or secrets.

### Disable Process Flow

```mermaid
flowchart TB
    Start["Disable(serverNames)"]
    ReadRegistry["Read registry.yaml<br/>(config.ReadRegistry)"]
    ParseRegistry["Parse registry config<br/>(config.ParseRegistryConfig)"]
    GetCatalog["Get catalog<br/>(catalog.GetWithOptions)"]
    
    CreateUpdated["Create updatedRegistry"]
    KeepExisting["Keep existing servers<br/>that are still in catalog"]
    
    RemoveLoop["For each server to disable"]
    DeleteServer["delete(updatedRegistry.Servers,<br/>serverName)"]
    
    EncodeYAML["Encode to YAML"]
    WriteFile["Write registry.yaml<br/>(config.WriteRegistry)"]
    ShowHint["Show hint:<br/>'docker mcp server ls'"]
    End["Return nil"]
    
    Start --> ReadRegistry
    ReadRegistry --> ParseRegistry
    ParseRegistry --> GetCatalog
    GetCatalog --> CreateUpdated
    CreateUpdated --> KeepExisting
    KeepExisting --> RemoveLoop
    
    RemoveLoop --> DeleteServer
    DeleteServer --> RemoveLoop
    RemoveLoop -->|Done| EncodeYAML
    EncodeYAML --> WriteFile
    WriteFile --> ShowHint
    ShowHint --> End
```

**Important:** The disable operation does **not** revoke OAuth tokens or delete secrets. It only removes the server from the enabled list. Users must manually manage OAuth tokens using `docker mcp oauth revoke` if needed.

**Sources:** [cmd/docker-mcp/server/enable.go:18-20, 98-100]()

---

## Implementation: update() Function

Both Enable and Disable delegate to a common `update()` function that manages registry modifications:

```mermaid
graph TB
    subgraph "update() Parameters"
        AddList["add []string<br/>(servers to enable)"]
        RemoveList["remove []string<br/>(servers to disable)"]
        DCRFlag["mcpOAuthDcrEnabled bool"]
    end
    
    subgraph "Configuration Loading"
        LoadRegistry["config.ReadRegistry()<br/>config.ParseRegistryConfig()"]
        LoadCatalog["catalog.GetWithOptions()"]
    end
    
    subgraph "Registry Construction"
        NewRegistry["updatedRegistry := config.Registry{<br/>Servers: map[string]config.Tile{}<br/>}"]
        FilterExisting["Keep servers in catalog<br/>(automatic cleanup)"]
        AddServers["Add new servers from 'add' list"]
        RemoveServers["Delete servers from 'remove' list"]
    end
    
    subgraph "OAuth Handling"
        OAuthLogic["OAuth provider registration<br/>(for 'add' list only)"]
    end
    
    subgraph "Persistence"
        EncodeYAML["yaml.NewEncoder(buf)<br/>encoder.SetIndent(2)<br/>encoder.Encode(updatedRegistry)"]
        WriteRegistry["config.WriteRegistry(buf.Bytes())"]
    end
    
    subgraph "User Feedback"
        ShowHints["Print CLI hints if enabled"]
    end
    
    AddList --> NewRegistry
    RemoveList --> RemoveServers
    DCRFlag --> OAuthLogic
    
    LoadRegistry --> NewRegistry
    LoadCatalog --> FilterExisting
    
    NewRegistry --> FilterExisting
    FilterExisting --> AddServers
    AddServers --> OAuthLogic
    OAuthLogic --> RemoveServers
    RemoveServers --> EncodeYAML
    
    EncodeYAML --> WriteRegistry
    WriteRegistry --> ShowHints
```

### Key Implementation Details

**Automatic Cleanup:** The `update()` function automatically removes servers from the registry that are no longer present in the catalog. This happens in the "keep existing servers" phase [cmd/docker-mcp/server/enable.go:47-54]():

```go
// Keep only servers that are still in the catalog.
for serverName := range registry.Servers {
    if _, found := catalog.Servers[serverName]; found {
        updatedRegistry.Servers[serverName] = config.Tile{
            Ref: "",
        }
    }
}
```

**YAML Encoding:** The registry is encoded with 2-space indentation for readability [cmd/docker-mcp/server/enable.go:103-108]():

```go
var buf bytes.Buffer
encoder := yaml.NewEncoder(&buf)
encoder.SetIndent(2)
if err := encoder.Encode(updatedRegistry); err != nil {
    return fmt.Errorf("encoding registry config: %w", err)
}
```

**User Feedback:** After successful operations, CLI hints guide users to the next steps using the `hints` package for colored terminal output [cmd/docker-mcp/server/enable.go:114-128]().

**Sources:** [cmd/docker-mcp/server/enable.go:26-131]()

---

## OAuth DCR Feature Integration

The `mcp-oauth-dcr` feature flag controls whether OAuth provider registration happens automatically during enable operations.

### DCR Feature States

| DCR Enabled | Server Type | Behavior |
|-------------|-------------|----------|
| `true` | Has explicit OAuth providers | Register provider for lazy setup (Desktop) or print instructions (CE) |
| `true` | Remote without OAuth | Register provider for dynamic discovery (Desktop) or print info (CE) |
| `false` | Has explicit OAuth providers | Print guidance to enable DCR feature or use manual `oauth authorize` |
| `false` | Any other | No OAuth handling |

### CE Mode vs Desktop Mode

The system behaves differently based on whether it's running in Community Edition (CE) or Docker Desktop mode:

**CE Mode** (`pkgoauth.IsCEMode()` returns `true`):
- No automatic OAuth provider registration.
- Prints user instructions to run `docker mcp oauth authorize <server-name>` [cmd/docker-mcp/server/enable.go:66-67, 84-85]().

**Desktop Mode**:
- Automatic OAuth provider registration via Desktop Auth API.
- Two registration types:
  - **Lazy Setup**: For servers with explicit OAuth configuration [cmd/docker-mcp/server/enable.go:70]().
  - **Dynamic Discovery**: For remote servers that might support OAuth [cmd/docker-mcp/server/enable.go:87]().

**Sources:** [cmd/docker-mcp/server/enable.go:64-91]()

---

## Command Aliases and Obsolescence

When the `profiles` feature flag is enabled, these commands become obsolete and redirect users to profile-based commands:

```mermaid
graph LR
    subgraph "Legacy Mode (profiles=false)"
        EnableCmd["docker mcp server enable"]
        DisableCmd["docker mcp server disable"]
        LsCmd["docker mcp server ls"]
        InspectCmd["docker mcp server inspect"]
    end
    
    subgraph "Modern Mode (profiles=true)"
        ProfileServerAdd["docker mcp profile server add"]
        ProfileServerRemove["docker mcp profile server remove"]
        ProfileServerLs["docker mcp profile server ls"]
        ProfileServerInspect["docker mcp profile server inspect"]
    end
    
    EnableCmd -.obsolete.-> ProfileServerAdd
    DisableCmd -.obsolete.-> ProfileServerRemove
    LsCmd -.obsolete.-> ProfileServerLs
    InspectCmd -.obsolete.-> ProfileServerInspect
```

The obsolescence is implemented using the `obsoleteCommand()` helper which returns a command that prints a message directing users to the modern equivalent.

**Sources:** [cmd/docker-mcp/commands/server.go:28-33]()

---

## Error Handling

### Server Not Found Error

When enabling a server that doesn't exist in the catalog:

```
Error: server <server-name> not found in catalog
```

The enable operation is atomic - if any server in the list is not found, the entire operation fails without modifying `registry.yaml` [cmd/docker-mcp/server/enable.go:92-94]().

### Registry File Errors

Errors reading or writing `registry.yaml` are wrapped with context [cmd/docker-mcp/server/enable.go:28-36, 106-112]():

- `"reading registry config: <error>"`
- `"parsing registry config: <error>"`
- `"encoding registry config: <error>"`
- `"writing registry config: <error>"`

### OAuth Registration Warnings

OAuth provider registration failures are non-fatal. The server is still enabled, but a warning is printed [cmd/docker-mcp/server/enable.go:70-73]():

```
Warning: Failed to register OAuth provider for <server-name>: <error>
   You can run 'docker mcp oauth authorize <server-name>' later to set up authentication.
```

**Sources:** [cmd/docker-mcp/server/enable.go:28-112]()

---

## Testing

The enable/disable functionality has comprehensive test coverage:

| Test | Purpose |
|------|---------|
| `TestEnableNotFound` | Verify error when enabling non-existent server [cmd/docker-mcp/server/server_test.go:72-77]() |
| `TestEnable` | Verify successful enable operation [cmd/docker-mcp/server/server_test.go:79-89]() |
| `TestDisable` | Verify successful disable operation [cmd/docker-mcp/server/server_test.go:91-101]() |
| `TestDisableUnknown` | Verify disabling non-existent server is no-op [cmd/docker-mcp/server/server_test.go:103-113]() |
| `TestRemoveOutdatedServerOnEnable` | Verify automatic cleanup of outdated servers during enable [cmd/docker-mcp/server/server_test.go:115-125]() |
| `TestRemoveOutdatedServerOnDisable` | Verify automatic cleanup during disable [cmd/docker-mcp/server/server_test.go:127-136]() |

The tests use a fake Docker client and temporary home directory to isolate file system operations.

**Sources:** [cmd/docker-mcp/server/server_test.go:72-136]()

---

## Related Commands

- **docker mcp server ls**: Lists all enabled servers with configuration status [cmd/docker-mcp/commands/server.go:36-137]().
- **docker mcp server reset**: Disables all servers by clearing `registry.yaml` [cmd/docker-mcp/commands/server.go:191-198]().
- **docker mcp oauth authorize**: Manually authorizes OAuth for a server.
- **docker mcp profile server add/remove**: Modern profile-based equivalents [cmd/docker-mcp/commands/server.go:28-33]().

**Sources:** [cmd/docker-mcp/commands/server.go:22-199]()

---

# Page: Server Configuration Status

# Server Configuration Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



This document explains the configuration status system that tracks whether MCP servers are properly configured with required secrets, OAuth authorization, and configuration values. The status information is displayed in server listings and helps users identify which servers need additional setup.

For information about actually configuring servers with secrets and config values, see [6.3 Server Configuration](). For information about enabling and disabling servers, see [6.1 Server Enable and Disable]().

## Overview

The configuration status system evaluates three independent aspects of server configuration:

| Status Category | Description | Determined By |
|----------------|-------------|---------------|
| **Secrets** | Whether required secrets are configured | Presence of secret values in Docker Desktop secrets [cmd/docker-mcp/server/ls.go:58-70]() |
| **OAuth** | Whether OAuth authorization is complete | OAuth app authorization status from Desktop API [cmd/docker-mcp/server/ls.go:73-80]() |
| **Config** | Whether non-OAuth configuration values are set | User-provided config values in `config.yaml` [cmd/docker-mcp/server/registry_config.go:12-34]() |

Each category can have one of four status values: `none`, `required`, `partial`, or `done`.

Sources: [cmd/docker-mcp/server/ls.go:17-34](), [cmd/docker-mcp/server/registry_config.go:12-34]()

## Configuration Status Values

### ConfigStatus Type

The `ConfigStatus` type represents the state of a specific configuration category for a server.

```go
type ConfigStatus string

const (
	ConfigStatusNone     ConfigStatus = "none"     // No configuration needed
	ConfigStatusRequired ConfigStatus = "required" // Configuration required but not set
	ConfigStatusPartial  ConfigStatus = "partial"  // Some configuration set but not all
	ConfigStatusDone     ConfigStatus = "done"     // All configuration complete
)
```

### Display Representation

The status values are displayed using specific symbols in the CLI via the `DisplayString()` method:

| Status | Display String | Meaning |
|--------|----------------|---------|
| `none` | `-` | No configuration required for this category |
| `required` | `▲ required` | Configuration is needed but completely missing |
| `partial` | `◐ partial` | Some but not all required items are configured |
| `done` | `✓ done` | All required configuration is complete |

Sources: [cmd/docker-mcp/server/ls.go:17-24](), [cmd/docker-mcp/server/ls.go:184-197]()

## Status Calculation Flow

### List Function Architecture

The `List` function in `pkg/server` coordinates the status calculation by gathering data from the registry, catalog, secrets manager, and OAuth client.

```mermaid
graph TB
    List["server.List(ctx, docker, policyClient, quiet)"]
    LoadRegistry["loadRegistryWithConfig()"]
    GetCatalog["catalog.Get(ctx)"]
    GetSecrets["getConfiguredSecretNames(ctx)"]
    ListOAuth["authClient.ListOAuthApps(ctx)"]
    
    subgraph "Status Evaluation Loop"
        CheckSecrets["Check Secrets Status"]
        CheckOAuth["Check OAuth Status"]
        CheckConfig["Check Config Status"]
        ValidateConfig["validateConfigRequirements()"]
    end
    
    ListEntry["[]ListEntry"]
    
    List --> LoadRegistry
    List --> GetCatalog
    List --> GetSecrets
    List --> ListOAuth
    
    LoadRegistry -.->|Provides Registry & UserConfig| CheckConfig
    GetSecrets -.->|Provides Map| CheckSecrets
    ListOAuth -.->|Provides App List| CheckOAuth
    
    CheckConfig --> ValidateConfig
    CheckSecrets --> ListEntry
    CheckOAuth --> ListEntry
    CheckConfig --> ListEntry
```

**Diagram: Configuration Status Calculation Pipeline**

Sources: [cmd/docker-mcp/server/ls.go:36-181]()

## Secrets Status Calculation

### Logic Flow

The secrets status is determined by comparing the server's required secrets (defined in the catalog) against the secrets currently stored in the Docker Desktop secret store.

```mermaid
graph TB
    Start["Server Definition (catalog.Server)"]
    HasSecrets{"len(server.Secrets) > 0?"}
    NoSecrets["Status = ConfigStatusNone"]
    
    GetConfigured["getConfiguredSecretNames(ctx)"]
    CheckAll{"All secrets configured?"}
    CheckSome{"Any secrets configured?"}
    
    AllDone["Status = ConfigStatusDone"]
    SomeDone["Status = ConfigStatusPartial"]
    NoneDone["Status = ConfigStatusRequired"]
    
    Start --> HasSecrets
    HasSecrets -->|No| NoSecrets
    HasSecrets -->|Yes| GetConfigured
    
    GetConfigured --> CheckAll
    CheckAll -->|Yes| AllDone
    CheckAll -->|No| CheckSome
    CheckSome -->|Yes| SomeDone
    CheckSome -->|No| NoneDone
```

**Diagram: Secrets Status Decision Tree**

### Implementation

The implementation uses `slices.ContainsFunc` to check for partial or complete configuration of the secret list.

```go
// From ls.go:124-136
if len(server.Secrets) > 0 {
    hasSomeSecrets := slices.ContainsFunc(server.Secrets, isSecretConfigured)
    hasAllSecrets := !slices.ContainsFunc(server.Secrets, func(s catalog.Secret) bool { return !isSecretConfigured(s) })

    switch {
    case hasAllSecrets:
        entry.Secrets = ConfigStatusDone
    case hasSomeSecrets:
        entry.Secrets = ConfigStatusPartial
    default:
        entry.Secrets = ConfigStatusRequired
    }
}
```

**Secret Name Lookup:**
- `getConfiguredSecretNames` calls `secret.GetSecrets(ctx)` to retrieve all available envelopes [cmd/docker-mcp/server/secret_config.go:12-15]().
- It uses `secret.StripNamespace(env.ID)` to normalize secret names for comparison with the catalog [cmd/docker-mcp/server/secret_config.go:18-21]().

Sources: [cmd/docker-mcp/server/ls.go:123-137](), [cmd/docker-mcp/server/secret_config.go:9-25]()

## OAuth Status Calculation

### Logic Flow

OAuth status is calculated by matching the server's provider configuration against the list of authorized applications returned by the `desktop.AuthClient`.

```mermaid
graph TB
    Start["Server Definition"]
    IsOAuth{"server.IsOAuthServer()?"}
    NotOAuth["Status = ConfigStatusNone"]
    
    GetProvider["Get provider from server.OAuth.Providers[0]"]
    FindApp["Match by provider name OR server name"]
    
    AppFound{"OAuth app found?"}
    CheckAuth{"oauthApp.Authorized?"}
    
    Done["Status = ConfigStatusDone"]
    Required["Status = ConfigStatusRequired"]
    
    Start --> IsOAuth
    IsOAuth -->|No| NotOAuth
    IsOAuth -->|Yes| GetProvider
    
    GetProvider --> FindApp
    FindApp --> AppFound
    AppFound -->|Yes| CheckAuth
    AppFound -->|No| Required
    
    CheckAuth -->|Yes| Done
    CheckAuth -->|No| Required
```

**Diagram: OAuth Status Decision Tree**

### Implementation

The system performs a two-pass lookup to find matching OAuth applications, supporting both static providers and Dynamic Client Registration (DCR) where the app name matches the server name.

```go
// From ls.go:140-167
if server.IsOAuthServer() {
    providerName := server.OAuth.Providers[0].Provider

    // Find OAuth app by provider name
    var oauthApp *desktop.OAuthApp
    for i := range oauthApps {
        if oauthApps[i].App == providerName {
            oauthApp = &oauthApps[i]
            break
        }
    }

    // Also check if server name matches (for DCR servers)
    if oauthApp == nil {
        for i := range oauthApps {
            if oauthApps[i].App == serverName {
                oauthApp = &oauthApps[i]
                break
            }
        }
    }

    if oauthApp != nil && oauthApp.Authorized {
        entry.OAuth = ConfigStatusDone
    } else {
        entry.OAuth = ConfigStatusRequired
    }
}
```

Sources: [cmd/docker-mcp/server/ls.go:140-167](), [cmd/docker-mcp/server/ls.go:73-80]()

## Config Status Calculation

### Validation Architecture

The configuration status checks non-secret, non-OAuth parameters defined in the server's `Config` schema against values found in the user's `config.yaml`.

```mermaid
graph TB
    ValidateReq["validateConfigRequirements(requirements, userConfig)"]
    
    Empty{"len(userConfig) == 0?"}
    CollectEmpty["collectFields(requirements)"]
    CheckReqEmpty{"len(flatReq) == 0?"}
    DoneEmpty["Return ConfigStatusDone"]
    RequiredEmpty["Return ConfigStatusRequired"]
    
    CollectFields["collectFields(requirements)"]
    FlattenUser["flattenMap('', userConfig)"]
    
    CountLoop["Iterate required fields"]
    CheckValue{"isEmptyValue(value)?"}
    IncrCount["configured++"]
    
    CheckTotal{"configured == 0?"}
    CheckPartial{"configured < total?"}
    
    RetRequired["Return ConfigStatusRequired"]
    RetPartial["Return ConfigStatusPartial"]
    RetDone["Return ConfigStatusDone"]
    
    ValidateReq --> Empty
    Empty -->|Yes| CollectEmpty
    CollectEmpty --> CheckReqEmpty
    CheckReqEmpty -->|Yes| DoneEmpty
    CheckReqEmpty -->|No| RequiredEmpty
    
    Empty -->|No| CollectFields
    CollectFields --> FlattenUser
    FlattenUser --> CountLoop
    
    CountLoop --> CheckValue
    CheckValue -->|No| IncrCount
    CheckValue -->|Yes| CountLoop
    IncrCount --> CountLoop
    
    CountLoop --> CheckTotal
    CheckTotal -->|Yes| RetRequired
    CheckTotal -->|No| CheckPartial
    CheckPartial -->|Yes| RetPartial
    CheckPartial -->|No| RetDone
```

**Diagram: Config Status Validation Algorithm**

### Schema Processing

1.  **Field Extraction:** `collectFields` and `walkProperties` recursively extract leaf property keys into dot-notation strings (e.g., `confluence.url`) [cmd/docker-mcp/server/registry_config.go:70-87](), [cmd/docker-mcp/server/registry_config.go:90-102]().
2.  **User Config Flattening:** `flattenMap` converts the nested user configuration map into a flat map using the same dot-notation keys [cmd/docker-mcp/server/registry_config.go:125-144]().
3.  **Validation:** `validateConfigRequirements` compares the required keys against the flattened user config. A value is considered "configured" if it is non-nil, not an empty string, and not an empty map [cmd/docker-mcp/server/registry_config.go:105-121]().

Sources: [cmd/docker-mcp/server/registry_config.go:147-191](), [cmd/docker-mcp/server/registry_config.go:58-102](), [cmd/docker-mcp/server/registry_config.go:123-144]()

## Display Format in CLI

### Table Layout

The `server ls` command calculates column widths dynamically based on terminal size using `terminal.GetWidthFrom` [cmd/docker-mcp/commands/server.go:67-69]().

```mermaid
graph LR
    ServerList["docker mcp server ls"]
    
    subgraph "Column Calculation"
        TermWidth["terminal.GetWidthFrom()"]
        CalcWidths["calculateColumnWidths()"]
    end
    
    subgraph "Status Display"
        OAuthText["OAuth.DisplayString()"]
        SecretsText["Secrets.DisplayString()"]
        ConfigText["Config.DisplayString()"]
    end
    
    subgraph "Output"
        Header["NAME | OAUTH | SECRETS | CONFIG | DESCRIPTION"]
        Rows["Server rows with status symbols"]
    end
    
    ServerList --> TermWidth
    TermWidth --> CalcWidths
    
    ServerList --> OAuthText
    ServerList --> SecretsText
    ServerList --> ConfigText
    
    CalcWidths --> Header
    OAuthText --> Rows
    SecretsText --> Rows
    ConfigText --> Rows
    Header --> Rows
```

**Diagram: CLI Display Pipeline**

### Example Output

When running `docker mcp server ls`, the output reflects the calculated statuses:

```text
MCP Servers (2 enabled)

NAME         OAUTH       SECRETS      CONFIG       DESCRIPTION
---------------------------------------------------------------
atlassian    ✓ done      ✓ done       ◐ partial    Confluence and Jira tools
github       ▲ required  -            -            GitHub repository access
```

Sources: [cmd/docker-mcp/commands/server.go:63-123](), [cmd/docker-mcp/server/ls.go:184-197]()

## Data Structures

### ListEntry Structure

The `ListEntry` struct is the primary data transfer object for server status information.

```go
type ListEntry struct {
	Name        string       `json:"name"`
	Description string       `json:"description"`
	Secrets     ConfigStatus `json:"secrets"`
	Config      ConfigStatus `json:"config"`
	OAuth       ConfigStatus `json:"oauth"`
	// Policy describes the policy decision for this server.
	Policy *policy.Decision `json:"policy,omitempty"`
}
```

Sources: [cmd/docker-mcp/server/ls.go:26-34]()

## Usage in Profile Mode

When the `profiles` feature flag is enabled, the Gateway enters "modern mode." In this mode, the standard `docker mcp server ls` and `enable` commands are disabled in favor of profile-specific commands.

```go
// From commands/server.go:28-33
if features.IsProfilesFeatureEnabled() {
    cmd.AddCommand(obsoleteCommand("ls", "See `docker mcp profile server ls --help` instead."))
    cmd.AddCommand(obsoleteCommand("enable", "See `docker mcp profile server add --help` instead."))
    // ...
}
```

Configuration status in profile mode is managed via the SQLite database and profile-specific logic. See [4.3 Profile Server Management]() for more details.

Sources: [cmd/docker-mcp/commands/server.go:28-33]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



This page documents how to configure MCP servers with configuration values and secrets. Server configuration includes both non-sensitive configuration values (stored in `config.yaml` or the profile database) and sensitive values like API keys (stored as Docker Desktop secrets).

For information about configuration status indicators and requirements checking, see [Server Configuration Status](#6.2). For detailed information about secrets management, see [Secrets Management](#8.5). For OAuth configuration, see [OAuth Authorization Flow](#8.2).

## Configuration Overview

MCP servers may require configuration before they can be used. Configuration falls into three categories:

| Category | Description | Storage | Example |
|----------|-------------|---------|---------|
| **Config Values** | Non-sensitive settings | `config.yaml` (legacy) or profile database (modern) | API endpoints, user preferences, resource IDs |
| **Secrets** | Sensitive credentials | Docker Desktop secrets | API keys, access tokens, passwords |
| **OAuth** | OAuth 2.1 authorization | Docker Desktop OAuth provider system | OAuth tokens for remote servers |

The configuration system operates differently depending on which feature mode is enabled:

- **Legacy Mode** (`profiles` feature disabled): Configuration stored in `~/.docker/mcp/config.yaml` file. [cmd/docker-mcp/server/registry_config.go:12-39]().
- **Modern Mode** (`profiles` feature enabled): Configuration stored in profile database via `docker mcp profile config` commands. [cmd/docker-mcp/commands/server.go:28-34]().

**Sources:** [cmd/docker-mcp/server/registry_config.go:1-52](), [cmd/docker-mcp/server/ls.go:17-34]()

## Configuration Storage Architecture

### Configuration Data Flow (Code Entity Space)

The following diagram illustrates how the `server` package entities interact with configuration files and schemas to produce a runtime configuration.

```mermaid
graph TB
    subgraph LegacyMode["Legacy Mode (profiles=off)"]
        ConfigYAML["config.yaml"]
        RegistryYAML["registry.yaml"]
        
        ReadRegistry["config.ReadRegistry()"]
        ReadConfig["config.ReadConfig()"]
        
        RegistryYAML --> ReadRegistry
        ConfigYAML --> ReadConfig
    end
    
    subgraph Logic["Configuration Logic (pkg/server)"]
        LoadRegistry["loadRegistryWithConfig()"]
        Validate["validateConfigRequirements()"]
        Flatten["flattenMap()"]
        
        ReadRegistry --> LoadRegistry
        ReadConfig --> LoadRegistry
        
        LoadRegistry --> Validate
        Flatten --> Validate
    end
    
    subgraph CatalogDef["Catalog Metadata"]
        ServerEntry["catalog.Server"]
        ConfigSchema["Server.Config []any"]
        
        ConfigSchema --> Validate
    end
    
    Validate --> ListEntry["server.ListEntry"]
    
    style LoadRegistry fill:#f9f9f9
    style Validate fill:#f9f9f9
    style ListEntry fill:#e1f5ff
```

**Sources:** [cmd/docker-mcp/server/registry_config.go:14-52](), [cmd/docker-mcp/server/ls.go:106-178](), [pkg/config/]()

### Legacy Mode Storage

In legacy mode, configuration is stored in separate YAML files managed via the `pkg/config` package. [cmd/docker-mcp/server/registry_config.go:14-34]().

**`config.yaml`** - The single source of truth for all non-secret configuration values:

```yaml
# Example config.yaml structure
servername:
  key1: value1
  nested:
    key2: value2
    
atlassian:
  confluence:
    url: "https://mycompany.atlassian.net"
  jira:
    url: "https://mycompany.atlassian.net"
```

The configuration is organized as a two-level map: `map[string]map[string]any` where the first key is the server name and the second level contains the actual configuration values. [cmd/docker-mcp/server/registry_config.go:31-39]().

**`registry.yaml`** - Tracks which servers are enabled but does NOT store configuration:

```yaml
registry:
  servername:
    ref: ""
```

**Important:** The `config.yaml` file is the single source of truth for configuration values. Any `Config` values in `registry.yaml` are completely ignored during loading in `loadRegistryWithConfig`. [cmd/docker-mcp/server/registry_config.go:12-13]().

**Sources:** [cmd/docker-mcp/server/registry_config.go:12-52]()

## Configuration Schema and Requirements

### Schema Definition in Catalogs

Server configuration requirements are defined in catalog server entries using JSON Schema. Each server can specify a `config` field containing an array of configuration requirement objects. [cmd/docker-mcp/server/ls.go:170-175]().

### Nested Properties and Dot Notation

Configuration schemas support nested objects. The system flattens these into dot-notation keys for validation and storage using `flattenMap`. [cmd/docker-mcp/server/registry_config.go:125-144]().

**Key Functions:**

- **`parseFields()`**: Extracts all field names from a config schema object, recursively walking nested properties. [cmd/docker-mcp/server/registry_config.go:59-67]().
- **`collectFields()`**: Collects fields from multiple requirement objects. [cmd/docker-mcp/server/registry_config.go:90-102]().
- **`walkProperties()`**: Recursively builds dot-notation keys from nested properties. [cmd/docker-mcp/server/registry_config.go:70-87]().
- **`flattenMap()`**: Flattens user configuration to dot-notation for comparison (e.g., `{"a": {"b": 1}}` becomes `{"a.b": 1}`). [cmd/docker-mcp/server/registry_config.go:125-144]().

**Sources:** [cmd/docker-mcp/server/registry_config.go:58-144]()

## Configuration Validation and Status

### Configuration Status Calculation

The system calculates a `ConfigStatus` for each server based on which configuration values have been provided relative to the requirements in the catalog. [cmd/docker-mcp/server/ls.go:106-178]().

```go
type ConfigStatus string

const (
    ConfigStatusNone     ConfigStatus = "none"     // No configuration needed
    ConfigStatusRequired ConfigStatus = "required" // Configuration required but not set
    ConfigStatusPartial  ConfigStatus = "partial"  // Some configuration set but not all
    ConfigStatusDone     ConfigStatus = "done"     // All configuration complete
)
```

**Sources:** [cmd/docker-mcp/server/ls.go:17-24]()

### Validation Algorithm

The `validateConfigRequirements()` function determines configuration status by comparing the flattened requirement keys against the flattened user configuration. [cmd/docker-mcp/server/registry_config.go:147-191]().

**Validation Logic:**

1. **Empty Configuration Check**: If `userConfig` is empty, it returns `ConfigStatusRequired` if requirements exist. [cmd/docker-mcp/server/registry_config.go:149-156]().
2. **Field Collection**: Extracts all required fields from the schema using `collectFields`. [cmd/docker-mcp/server/registry_config.go:158-163]().
3. **Flatten User Config**: Converts nested user config to dot notation via `flattenMap`. [cmd/docker-mcp/server/registry_config.go:166]().
4. **Count Configured**: Iterates through required keys and counts how many have non-empty values using `isEmptyValue`. [cmd/docker-mcp/server/registry_config.go:173-181]().
5. **Determine Status**:
   - No requirements → `ConfigStatusDone`. [cmd/docker-mcp/server/registry_config.go:170-172]().
   - No values configured → `ConfigStatusRequired`. [cmd/docker-mcp/server/registry_config.go:184-185]().
   - Some values configured → `ConfigStatusPartial`. [cmd/docker-mcp/server/registry_config.go:186-187]().
   - All values configured → `ConfigStatusDone`. [cmd/docker-mcp/server/registry_config.go:188-190]().

**Empty Value Detection:** The `isEmptyValue()` function determines if a value should be counted as configured:
- `nil` is empty. [cmd/docker-mcp/server/registry_config.go:106-108]().
- `skipConfigValue` sentinel is empty. [cmd/docker-mcp/server/registry_config.go:110-112]().
- Empty string `""` is empty. [cmd/docker-mcp/server/registry_config.go:113-115]().
- Empty map `map[string]any{}` is empty. [cmd/docker-mcp/server/registry_config.go:117-119]().

**Sources:** [cmd/docker-mcp/server/registry_config.go:146-191](), [cmd/docker-mcp/server/registry_config.go:104-121]()

## Loading Configuration at Runtime

The `loadRegistryWithConfig()` function is the primary mechanism for loading server configuration in legacy mode. [cmd/docker-mcp/server/registry_config.go:14-52]().

**Process:**

1. **Read Registry**: Calls `config.ReadRegistry()` to load enabled servers from `registry.yaml`. [cmd/docker-mcp/server/registry_config.go:15-23]().
2. **Read Config**: Calls `config.ReadConfig()` to load the authoritative `config.yaml`. [cmd/docker-mcp/server/registry_config.go:26-34]().
3. **Normalize**: Ensures `userConfig` is initialized as a map even if the file is empty. [cmd/docker-mcp/server/registry_config.go:37-39]().
4. **Merge**: For each enabled server in the registry, it assigns the corresponding configuration from the user config map to the `tile.Config` field. [cmd/docker-mcp/server/registry_config.go:41-49]().

**Sources:** [cmd/docker-mcp/server/registry_config.go:14-52]()

## Secrets Configuration

Secrets are configured separately using Docker Desktop's secrets management system.

### Checking Secret Configuration Status

The `server.List` function checks secret status by comparing catalog requirements against configured secrets in the store. [cmd/docker-mcp/server/ls.go:124-137]().

```mermaid
graph LR
    List["server.List()"]
    GetSecrets["getConfiguredSecretNames()"]
    SecretPkg["secret.GetSecrets()"]
    Strip["secret.StripNamespace()"]
    
    List --> GetSecrets
    GetSecrets --> SecretPkg
    SecretPkg --> Strip
    Strip --> Map["map[string]struct{}"]
    Map --> List
```

**Secrets Status Calculation:**

1. **Fetch Secrets**: `getConfiguredSecretNames()` calls `secret.GetSecrets()` to retrieve all current secret envelopes. [cmd/docker-mcp/server/secret_config.go:11-15]().
2. **Namespace Stripping**: The full ID is processed via `secret.StripNamespace()` to get the base name. [cmd/docker-mcp/server/secret_config.go:20]().
3. **Requirement Matching**: For each server in the catalog, `server.List` checks if `server.Secrets` are present in the configured names map. [cmd/docker-mcp/server/ls.go:124-137]().

**Sources:** [cmd/docker-mcp/server/ls.go:123-137](), [cmd/docker-mcp/server/secret_config.go:1-25]()

## Configuration and Server Enabling

When enabling a server via `docker mcp server enable`, the system updates `registry.yaml` and handles OAuth provider registration. [cmd/docker-mcp/server/enable.go:26-131]().

**OAuth Registration Logic:**
- If `mcp-oauth-dcr` is enabled and the server has OAuth providers, it registers the provider for "lazy setup" in Desktop mode or directs the user to authorize in CE mode. [cmd/docker-mcp/server/enable.go:64-76]().
- If a remote server is enabled without explicit providers, it probes for OAuth using `pkgoauth.RegisterProviderForDynamicDiscovery`. [cmd/docker-mcp/server/enable.go:82-90]().

**Sources:** [cmd/docker-mcp/server/enable.go:22-131]()

## Configuration Backup and Restore

The configuration system supports full backup and restoration of all config files including `config.yaml`, `registry.yaml`, and `tools.yaml`. [cmd/docker-mcp/backup/dump.go:12-56]().

- **`backup.Dump()`**: Aggregates all configuration file contents into a single `Backup` struct. [cmd/docker-mcp/backup/dump.go:12-56]().
- **`backup.Restore()`**: Writes the aggregated contents back to their respective storage locations. [cmd/docker-mcp/backup/restore.go:11-53]().

**Sources:** [cmd/docker-mcp/backup/dump.go:1-57](), [cmd/docker-mcp/backup/restore.go:1-54]()

---

# Page: Tool Management

# Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cmd/docker-mcp/catalog/ls.go](cmd/docker-mcp/catalog/ls.go)
- [cmd/docker-mcp/catalog/show.go](cmd/docker-mcp/catalog/show.go)
- [cmd/docker-mcp/hints/hints.go](cmd/docker-mcp/hints/hints.go)
- [cmd/docker-mcp/secret-management/secret/secret_test.go](cmd/docker-mcp/secret-management/secret/secret_test.go)
- [cmd/docker-mcp/tools/call.go](cmd/docker-mcp/tools/call.go)
- [cmd/docker-mcp/tools/enable.go](cmd/docker-mcp/tools/enable.go)
- [cmd/docker-mcp/tools/list.go](cmd/docker-mcp/tools/list.go)
- [cmd/docker-mcp/tools/start.go](cmd/docker-mcp/tools/start.go)
- [cmd/docker-mcp/tools/tools_test.go](cmd/docker-mcp/tools/tools_test.go)
- [docs/generator/reference/docker_mcp_tools.yaml](docs/generator/reference/docker_mcp_tools.yaml)
- [docs/generator/reference/docker_mcp_tools_disable.yaml](docs/generator/reference/docker_mcp_tools_disable.yaml)
- [docs/generator/reference/docker_mcp_tools_enable.yaml](docs/generator/reference/docker_mcp_tools_enable.yaml)
- [docs/generator/reference/mcp_tools.md](docs/generator/reference/mcp_tools.md)
- [docs/generator/reference/mcp_tools_disable.md](docs/generator/reference/mcp_tools_disable.md)
- [docs/generator/reference/mcp_tools_enable.md](docs/generator/reference/mcp_tools_enable.md)
- [docs/oauth-flows.md](docs/oauth-flows.md)

</details>



This page covers two overlapping but distinct mechanisms for managing MCP tools in the gateway:

1.  **Profile-level tool filtering** — per-server allowlists stored in the `db.Server.Tools` field and modified by `UpdateTools`, used when running the gateway from a profile.
2.  **Live tool management via CLI** — the `docker mcp tools` subcommands (`ls`, `count`, `inspect`, `call`, `enable`, `disable`) that connect to a running gateway or modify configuration files.

For information about `tools.yaml` as a gateway configuration file, see [tools.yaml](#13.5). For the full `docker mcp tools` CLI reference, see [Tools Commands](#12.5).

---

## Tool Allowlist Data Model

Each server entry in a working set (stored in `db.Server`) includes a `Tools` field:

[pkg/db/workingset.go:33-44]()

| `Tools` value | Meaning |
|---|---|
| `nil` | All tools from the server are exposed (no filtering) |
| `[]string{}` (empty, non-nil) | All tools are disabled for this server |
| `[]string{"tool-a", "tool-b"}` | Only the listed tools are exposed |

This three-state semantics (all-on / all-off / explicit allowlist) is used throughout the profile show and update logic.

**Serialization note**: When serializing a working set to YAML/JSON, a `nil` tools field is omitted entirely, while an empty slice serializes as `tools: []`. This distinction is tested explicitly in `TestShowYAMLToolsShouldBeOmittedWhenAllEnabled` and `TestShowYAMLToolsShouldBeEmptyArrayWhenAllDisabled` in [pkg/workingset/show_test.go:128-183]().

---

## Tool State Transitions

**Tool allowlist state machine for a single server**

```mermaid
stateDiagram-v2
    nil_state: "nil (all enabled)"
    empty_state: "[] (all disabled)"
    explicit_state: "[tool-a, ...] (explicit list)"

    nil_state --> explicit_state: "enable specific tool\n(append to nil slice)"
    nil_state --> empty_state: "disableAll"
    nil_state --> nil_state: "enableAll (no-op)"

    empty_state --> explicit_state: "enable specific tool"
    empty_state --> nil_state: "enableAll"
    empty_state --> empty_state: "disableAll (no-op)"

    explicit_state --> nil_state: "enableAll"
    explicit_state --> empty_state: "disableAll"
    explicit_state --> explicit_state: "enable/disable specific tool"
```

Sources: [pkg/workingset/tools.go:27-109](), [pkg/workingset/tools_test.go:42-584]()

---

## UpdateTools Function

`UpdateTools` in [pkg/workingset/tools.go:14-136]() is the single entry point for all profile-level tool modifications.

**Signature:**
```go
UpdateTools(ctx, dao, id, enable, disable, enableAll, disableAll []string) error
```

**Argument formats:**

| Parameter | Format | Example |
|---|---|---|
| `enable` | `serverName.toolName` | `"my-server.search-files"` |
| `disable` | `serverName.toolName` | `"my-server.delete-file"` |
| `enableAll` | `serverName` | `"my-server"` |
| `disableAll` | `serverName` | `"my-server"` |

**Processing order** within a single call:

```mermaid
flowchart TD
    A["UpdateTools called"] --> B["1. Process enableAll\n(set Tools = nil for each named server)"]
    B --> C["2. Process disableAll\n(set Tools = [] for each named server)"]
    C --> D["3. Process individual enables\n(append toolName if not present)"]
    D --> E["4. Process individual disables\n(expand from Snapshot if nil, then remove)"]
    E --> F["dao.UpdateWorkingSet"]
    F --> G["Print summary / warnings"]
```

Sources: [pkg/workingset/tools.go:27-133]()

---

## CLI Tool Operations

The `cmd/docker-mcp/tools` package provides commands that interact with either the filesystem configuration or a live gateway instance.

### Configuration-based Enable/Disable
The `Enable` [cmd/docker-mcp/tools/enable.go:21-23]() and `Disable` [cmd/docker-mcp/tools/enable.go:17-19]() functions modify the `tools.yaml` configuration file used in legacy mode.

1.  **Read**: It calls `config.ReadTools` [cmd/docker-mcp/tools/enable.go:50]() to get existing state.
2.  **Discovery**: If no `serverName` is provided, `findServerByTool` [cmd/docker-mcp/tools/enable.go:25-34]() searches the catalog to find which server provides the tool.
3.  **Update**: It mutates the `toolsConfig.ServerTools` map.
4.  **Persist**: It writes the updated YAML back via `config.WriteTools` [cmd/docker-mcp/tools/enable.go:142]().

### Live Gateway Interaction
Commands like `ls`, `count`, `inspect`, and `call` connect to a gateway process.

**Gateway Client Bootstrap** [cmd/docker-mcp/tools/start.go:13-39]():
The `start()` function spawns `docker mcp gateway run` as a subprocess and wraps it with an `mcp.CommandTransport`. The `mcp.Client.Connect()` call establishes the MCP session over stdio.

**Command flow for `docker mcp tools ls`**

```mermaid
flowchart LR
    subgraph CLI["docker mcp tools ls"]
        List["List()\ncmd/docker-mcp/tools/list.go"]
    end
    subgraph Bootstrap["start()\ncmd/docker-mcp/tools/start.go"]
        Cmd["exec.CommandContext\ndocker mcp gateway run"]
        Transport["mcp.CommandTransport"]
        Session["mcp.ClientSession"]
    end
    subgraph Gateway["Spawned Gateway Process"]
        GW["gateway.Run()"]
    end

    List --> Cmd
    Cmd --> Transport
    Transport --> Session
    Session -- "stdio (MCP protocol)" --> GW
    GW -- "ListToolsResponse" --> Session
    Session --> List
```

Sources: [cmd/docker-mcp/tools/start.go:13-39](), [cmd/docker-mcp/tools/list.go:18-106]()

### List / Count / Inspect
`List()` in [cmd/docker-mcp/tools/list.go:18-106]() selected by the `show` parameter:

| Mode | Command | Output |
|---|---|---|
| `"list"` | `docker mcp tools ls` | Tool names and descriptions. Supports `--format json` [cmd/docker-mcp/tools/list.go:44-50](). |
| `"count"` | `docker mcp tools count` | Integer count of available tools. |
| `"inspect"` | `docker mcp tools inspect <name>` | Tool name, description, and input schema [cmd/docker-mcp/tools/list.go:95-102](). |

### Call
`Call()` [cmd/docker-mcp/tools/call.go:16-71]() invokes a tool on the gateway.
-   **Arguments**: Parsed by `parseArgs` [cmd/docker-mcp/tools/call.go:87-118]() into `key=value` pairs.
-   **Output**: The `toText` function [cmd/docker-mcp/tools/call.go:73-85]() extracts and joins `mcp.TextContent` from the result.
-   **Metrics**: Records `mcp.cli.tool.calls` and `mcp.cli.tool.duration` using OpenTelemetry [cmd/docker-mcp/tools/call.go:24-29]().

---

## Snapshot Dependency for Disable Operations

When disabling a specific tool on a server whose `Tools` field is currently `nil` (all-enabled) in a profile, `UpdateTools` reads the full tool list from `server.Snapshot.Server.Tools` [pkg/workingset/tools.go:97-103](). This snapshot is populated when the server is first added to the profile from a catalog.

Sources: [pkg/db/workingset.go:33-53](), [pkg/workingset/tools.go:95-108]()

---

## Catalog and Policy Visibility
The `catalog.Show` function [cmd/docker-mcp/catalog/show.go:74-190]() provides visibility into which tools are available in a catalog before they are added to a profile. It applies policy decisions via `applyCatalogPolicy` [cmd/docker-mcp/catalog/show.go:213-260](), which performs batch evaluation of tool `ActionLoad` and `ActionInvoke` permissions to minimize overhead.

Sources: [cmd/docker-mcp/catalog/show.go:74-131](), [cmd/docker-mcp/catalog/show.go:213-260]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/disconnect.go](cmd/docker-mcp/client/disconnect.go)
- [docs/generator/reference/docker_mcp_client_connect.yaml](docs/generator/reference/docker_mcp_client_connect.yaml)
- [docs/generator/reference/docker_mcp_client_disconnect.yaml](docs/generator/reference/docker_mcp_client_disconnect.yaml)
- [docs/generator/reference/mcp_client.md](docs/generator/reference/mcp_client.md)
- [docs/generator/reference/mcp_client_connect.md](docs/generator/reference/mcp_client_connect.md)
- [docs/generator/reference/mcp_client_disconnect.md](docs/generator/reference/mcp_client_disconnect.md)
- [img/client/goose.png](img/client/goose.png)
- [img/client/kiro.svg](img/client/kiro.svg)
- [pkg/client/config.yml](pkg/client/config.yml)
- [pkg/client/config_test.go](pkg/client/config_test.go)
- [pkg/client/testdata/add_del/kiro-append/after-add.json](pkg/client/testdata/add_del/kiro-append/after-add.json)
- [pkg/client/testdata/list/opencode.json](pkg/client/testdata/list/opencode.json)
- [pkg/workingset/import_test.go](pkg/workingset/import_test.go)

</details>



This document explains how AI clients (such as VSCode, Claude Desktop, Cursor, and others) integrate with the Docker MCP Gateway. Client integration enables AI applications to discover and use MCP servers managed by the gateway through standardized configuration mechanisms.

**Scope**: This page covers the architecture and mechanisms for connecting AI clients to the gateway. For detailed configuration file structure, see [Client Configuration System](#7.1). For a complete list of supported clients and their specifics, see [Supported Clients](#7.2). For command-line operations, see [Client Connect and Disconnect](#7.3).

## Overview

Client integration in the MCP Gateway allows AI applications to connect to the gateway using the MCP protocol's stdio transport. The gateway acts as a multiplexer, providing access to multiple MCP servers through a single connection point. Clients are configured to execute `docker mcp gateway run` as an MCP server, which starts the gateway and exposes all enabled servers through the unified interface.

The system supports two configuration scopes:
- **System (Global)**: Configuration files stored in user home directories that apply system-wide.
- **Project (Local)**: Configuration files stored in project directories (e.g., `.vscode/mcp.json`).

Sources: [pkg/client/config.yml:1-329]()

## Configuration Architecture

The following diagram shows how client configurations are structured and processed:

```mermaid
graph TB
    ConfigYML["config.yml<br/>Client Definitions"]
    
    subgraph "Configuration Scopes"
        SystemCfg["System Clients<br/>~/.config, ~/Library, %APPDATA%"]
        ProjectCfg["Project Clients<br/>.vscode/, .cursor/, .mcp.json"]
    end
    
    subgraph "Client Categories"
        ClaudeFamily["Claude Family<br/>claude-desktop, claude-code"]
        IDEFamily["IDE Family<br/>vscode, cursor, zed"]
        TerminalFamily["Terminal Family<br/>continue, goose, crush"]
        OtherFamily["Other Clients<br/>cline, kiro, gemini, lmstudio, etc."]
    end
    
    subgraph "Processing Layer"
        YQProcessor["yqProcessor<br/>Parse/Modify Configs"]
        GlobalProc["GlobalCfgProcessor<br/>System-wide operations"]
        LocalProc["LocalCfgProcessor<br/>Project operations"]
    end
    
    subgraph "Operations"
        ListOp["List Operation<br/>Parse MCP servers"]
        SetOp["Set Operation<br/>Add gateway entry"]
        DelOp["Del Operation<br/>Remove gateway entry"]
    end
    
    ConfigYML --> SystemCfg
    ConfigYML --> ProjectCfg
    
    SystemCfg --> ClaudeFamily
    SystemCfg --> IDEFamily
    SystemCfg --> TerminalFamily
    SystemCfg --> OtherFamily
    
    ProjectCfg --> IDEFamily
    
    ClaudeFamily --> YQProcessor
    IDEFamily --> YQProcessor
    TerminalFamily --> YQProcessor
    OtherFamily --> YQProcessor
    
    YQProcessor --> GlobalProc
    YQProcessor --> LocalProc
    
    GlobalProc --> ListOp
    GlobalProc --> SetOp
    GlobalProc --> DelOp
    
    LocalProc --> ListOp
    LocalProc --> SetOp
    LocalProc --> DelOp
```

**Client Configuration System Architecture**

Sources: [pkg/client/config.yml:1-329](), [pkg/client/config_test.go:289-304]()

## Client Definition Structure

Each client is defined in [pkg/client/config.yml]() with the following structure:

| Field | Description |
|-------|-------------|
| `displayName` | Human-readable name shown in UI |
| `source` | Download URL for the client |
| `icon` | URL to client's icon/logo |
| `installCheckPaths` | Paths to check if client is installed (OS-specific) |
| `paths.linux` | Config file paths for Linux |
| `paths.darwin` | Config file paths for macOS |
| `paths.windows` | Config file paths for Windows |
| `yq.list` | yq expression to parse MCP server list |
| `yq.set` | yq expression to add gateway entry |
| `yq.del` | yq expression to remove gateway entry |

The `yq` expressions use the yq command-line tool's syntax to manipulate JSON/YAML configuration files. These expressions are executed with variables:
- `$NAME`: The server name (e.g., "MCP_DOCKER")
- `$JSON`: The server configuration object
- `$SIMPLE_NAME`: Simplified name without special characters

Sources: [pkg/client/config.yml:1-20](), [pkg/client/config.yml:63-65]()

## Configuration Processing Flow

The following diagram illustrates how client configurations are read, modified, and written:

```mermaid
graph LR
    subgraph "Read Path"
        ClientFile["Client Config File<br/>JSON/YAML/JSONC"]
        ParseContent["Parse Content<br/>yq.list expression"]
        MCPLists["MCPJSONLists<br/>STDIOServers, SSEServers, HTTPServers"]
    end
    
    subgraph "Modify Path"
        ModifyOp["Connect/Disconnect<br/>Command"]
        YQSet["yq.set or yq.del<br/>expression"]
        MCPServer["MCPServerSTDIO<br/>command, args, env"]
    end
    
    subgraph "Write Path"
        UpdatedContent["Updated Content<br/>Modified JSON/YAML"]
        WriteFile["Write to File<br/>Preserve format"]
    end
    
    ClientFile --> ParseContent
    ParseContent --> MCPLists
    
    ModifyOp --> YQSet
    YQSet --> MCPServer
    MCPServer --> ClientFile
    
    ClientFile --> UpdatedContent
    UpdatedContent --> WriteFile
```

**Configuration Read-Modify-Write Flow**

The system preserves the original file format (JSON, YAML, or JSONC) and handles environment variable expansion. For example, paths like `$HOME/.config/claude` are resolved to actual locations at runtime.

Sources: [pkg/client/config_test.go:15-167](), [pkg/client/config_test.go:180-287]()

## Client Types and Supported Clients

### System (Global) Clients

System clients are configured in user home directories and apply system-wide. These clients include:

| Client | Display Name | Config Path (macOS) |
|--------|-------------|---------------------|
| `claude-desktop` | Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` [pkg/client/config.yml:2-13]() |
| `claude-code` | Claude Code | `~/.claude.json` [pkg/client/config.yml:20-34]() |
| `cline` | Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` [pkg/client/config.yml:42-58]() |
| `continue` | Continue.dev | `~/.continue/config.yaml` [pkg/client/config.yml:66-77]() |
| `cursor` | Cursor | `~/.cursor/mcp.json` [pkg/client/config.yml:84-95]() |
| `vscode` | Visual Studio Code | `~/Library/Application Support/Code/User/mcp.json` [pkg/client/config.yml:102-114]() |
| `gemini` | Gemini CLI | `~/.gemini/settings.json` [pkg/client/config.yml:121-132]() |
| `goose` | Goose | `~/.config/goose/config.yaml` [pkg/client/config.yml:139-150]() |
| `lmstudio` | LM Studio | `~/.cache/lm-studio/mcp.json` [pkg/client/config.yml:169-184]() |
| `opencode` | OpenCode | `~/.config/opencode/opencode.json` [pkg/client/config.yml:192-200]() |
| `zed` | Zed | `~/.config/zed/settings.json` [pkg/client/config.yml:256-267]() |
| `kiro` | Kiro | `~/.kiro/settings/mcp.json` [pkg/client/config.yml:226-237]() |

Sources: [pkg/client/config.yml:2-286]()

### Project (Local) Clients

Project clients are configured in project directories and only apply to that specific project:

| Client | Display Name | Project File |
|--------|--------------|--------------|
| `cursor` | Cursor | `.cursor/mcp.json` [pkg/client/config.yml:288-296]() |
| `vscode` | Visual Studio Code | `.vscode/mcp.json` [pkg/client/config.yml:297-305]() |
| `claude-code` | Claude Code | `.mcp.json` [pkg/client/config.yml:306-314]() |
| `kiro` | Kiro | `.kiro/settings/mcp.json` [pkg/client/config.yml:315-323]() |

Sources: [pkg/client/config.yml:288-328]()

## Configuration Format Variations

Different clients use different configuration formats. The following table summarizes the variations:

| Client | Format | Root Key | Transport Field |
|--------|--------|----------|----------------|
| Claude Desktop/Code | JSON | `.mcpServers` | Implicit (stdio) [pkg/client/config.yml:17-19]() |
| Cursor | JSON | `.mcpServers` | Implicit (stdio) [pkg/client/config.yml:99-101]() |
| VSCode | JSON | `.servers` | Explicit: `{"type":"stdio"}` [pkg/client/config.yml:118-120]() |
| Continue.dev | YAML | `.mcpServers` (array) | Implicit (stdio) [pkg/client/config.yml:81-83]() |
| Zed | JSON/JSONC | `.context_servers` | Custom: `{"source":"custom"}` [pkg/client/config.yml:272-274]() |
| Goose | YAML | `.extensions` | `"type": "stdio"` [pkg/client/config.yml:153-168]() |
| OpenCode | JSON | `.mcp` | `"type": "local"` [pkg/client/config.yml:206-214]() |

Sources: [pkg/client/config.yml:16-214]()

## MCPServerSTDIO Structure

When connecting a client to the gateway, an `MCPServerSTDIO` entry is added with the following structure:

```go
type MCPServerSTDIO struct {
    Name    string            // e.g., "MCP_DOCKER"
    Command string            // e.g., "docker"
    Args    []string          // e.g., ["mcp", "gateway", "run"]
    Env     map[string]string // Optional environment variables
}
```

For clients connecting to the gateway, the typical configuration is:
- **Name**: `MCP_DOCKER` (or custom name)
- **Command**: `docker`
- **Args**: `["mcp", "gateway", "run"]` or `["mcp", "gateway", "run", "--profile", "<profile-id>"]`

Sources: [pkg/client/config_test.go:28-33](), [pkg/client/testdata/list/opencode.json:4-8]()

## Profile-Based Client Discovery

Clients can be configured to use specific profiles by including the `--profile` flag in their gateway command. The system can identify which clients are using which profiles by parsing their configurations:

```mermaid
graph TB
    FindProfile["FindClientsByProfile<br/>Search Operation"]
    
    subgraph "Client Configs"
        CursorCfg["Cursor Config<br/>args: [mcp, gateway, run, --profile, test]"]
        ClaudeCfg["Claude Config<br/>args: [mcp, gateway, run, --profile, test]"]
        ZedCfg["Zed Config<br/>args: [mcp, gateway, run]"]
    end
    
    subgraph "Profile Detection"
        ParseArgs["Parse Args<br/>Extract --profile value"]
        MatchProfile["Match Against<br/>Target Profile"]
        DefaultCheck["Check for Default<br/>No --profile flag"]
    end
    
    subgraph "Results"
        MatchedClients["Matched Clients<br/>Using target profile"]
        DefaultClients["Default Clients<br/>Using default profile"]
    end
    
    FindProfile --> CursorCfg
    FindProfile --> ClaudeCfg
    FindProfile --> ZedCfg
    
    CursorCfg --> ParseArgs
    ClaudeCfg --> ParseArgs
    ZedCfg --> DefaultCheck
    
    ParseArgs --> MatchProfile
    MatchProfile --> MatchedClients
    DefaultCheck --> DefaultClients
```

**Profile-Based Client Discovery Flow**

The `matchesProfile` function in the codebase determines if a client configuration matches a given profile by examining the gateway command arguments.

Sources: [pkg/client/config_test.go:306-433]()

## Connect and Disconnect Operations

The `docker mcp client connect` and `docker mcp client disconnect` commands modify client configuration files to add or remove the gateway entry.

### Connect Operation

When connecting a client:
1. Resolve the client's configuration file path based on OS.
2. Read the existing configuration.
3. Execute the `yq.set` expression to add the gateway entry.
4. Write the modified configuration back to the file.

### Disconnect Operation

When disconnecting a client:
1. Resolve the client's configuration file path based on OS.
2. Read the existing configuration.
3. Execute the `yq.del` expression to remove the gateway entry.
4. Write the modified configuration back to the file.

Both operations support the `--global` flag to choose between system and project configurations.

Sources: [cmd/docker-mcp/client/disconnect.go:10-22](), [docs/generator/reference/docker_mcp_client_connect.yaml:1-42](), [docs/generator/reference/docker_mcp_client_disconnect.yaml:1-42]()

## Installation Detection

The system can detect whether a client is installed by checking for the presence of files or directories specified in `installCheckPaths`:

```mermaid
graph LR
    CheckInstall["Check Installation"]
    
    subgraph "Check Paths"
        MacPath["/Applications/Claude.app"]
        WinPath["$AppData\\Claude\\"]
        LinuxPath["~/.config/Code"]
    end
    
    subgraph "Detection Logic"
        PathExists["Path Exists?"]
        OSMatch["OS Matches?"]
        VarExpansion["Expand Variables<br/>$HOME, $APPDATA, etc."]
    end
    
    subgraph "Result"
        IsInstalled["IsInstalled: true"]
        NotInstalled["IsInstalled: false"]
    end
    
    CheckInstall --> MacPath
    CheckInstall --> WinPath
    CheckInstall --> LinuxPath
    
    MacPath --> VarExpansion
    WinPath --> VarExpansion
    LinuxPath --> VarExpansion
    
    VarExpansion --> OSMatch
    OSMatch --> PathExists
    
    PathExists --> IsInstalled
    PathExists --> NotInstalled
```

**Client Installation Detection Flow**

The `installCheckPaths` field supports environment variable expansion (e.g., `$HOME`, `$APPDATA`, `$CLAUDE_CONFIG_DIR`) to locate client installations across different environments.

Sources: [pkg/client/config.yml:6-9](), [pkg/client/config.yml:106-109]()

## Command Reference

The client integration system provides three main commands:

| Command | Description | Flags |
|---------|-------------|-------|
| `docker mcp client connect <client>` | Add gateway to client config | `--global`, `--quiet` [docs/generator/reference/mcp_client_connect.md:4-11]() |
| `docker mcp client disconnect <client>` | Remove gateway from client config | `--global`, `--quiet` [docs/generator/reference/mcp_client_disconnect.md:4-11]() |
| `docker mcp client ls` | List all detected clients and their status | N/A [docs/generator/reference/mcp_client_ls.md:1-12]() |

The `<client>` argument must be one of the supported client identifiers (e.g., `claude-desktop`, `cursor`, `vscode`).

For detailed command documentation, see [Client Connect and Disconnect](#7.3).

Sources: [docs/generator/reference/mcp_client.md:1-17](), [docs/generator/reference/mcp_client_connect.md:1-15](), [docs/generator/reference/mcp_client_disconnect.md:1-15]()

## Integration with Gateway Runtime

When a client connects to the gateway via the stdio transport, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client as "AI Client<br/>(VSCode, Claude, etc.)"
    participant Gateway as "MCP Gateway<br/>docker mcp gateway run"
    participant ConfigLoader as "Configuration Loader"
    participant Profile as "Profile Database"
    participant Servers as "MCP Servers"
    
    Client->>Gateway: Execute stdio command
    Gateway->>ConfigLoader: Load configuration
    ConfigLoader->>Profile: Read active profile
    Profile-->>ConfigLoader: Profile data
    ConfigLoader->>Gateway: Server definitions
    Gateway->>Servers: Initialize connections
    Gateway-->>Client: MCP protocol (stdin/stdout)
    Client->>Gateway: tools/list request
    Gateway-->>Client: Aggregated tool list
    Client->>Gateway: tools/call request
    Gateway->>Servers: Route to specific server
    Servers-->>Gateway: Tool result
    Gateway-->>Client: Return result
```

**Client-Gateway Communication Flow**

The gateway aggregates capabilities from all enabled servers and presents them as a unified MCP interface to the client. For more details on gateway runtime, see [Gateway Runtime](#3.1).

Sources: [pkg/client/config.yml:1-20](), [pkg/client/testdata/list/opencode.json:1-10]()

---

# Page: Client Configuration System

# Client Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/disconnect.go](cmd/docker-mcp/client/disconnect.go)
- [docs/generator/reference/docker_mcp_client_connect.yaml](docs/generator/reference/docker_mcp_client_connect.yaml)
- [docs/generator/reference/docker_mcp_client_disconnect.yaml](docs/generator/reference/docker_mcp_client_disconnect.yaml)
- [docs/generator/reference/mcp_client.md](docs/generator/reference/mcp_client.md)
- [docs/generator/reference/mcp_client_connect.md](docs/generator/reference/mcp_client_connect.md)
- [docs/generator/reference/mcp_client_disconnect.md](docs/generator/reference/mcp_client_disconnect.md)
- [img/client/goose.png](img/client/goose.png)
- [img/client/kiro.svg](img/client/kiro.svg)
- [pkg/client/config.yml](pkg/client/config.yml)
- [pkg/client/config_test.go](pkg/client/config_test.go)
- [pkg/client/testdata/add_del/kiro-append/after-add.json](pkg/client/testdata/add_del/kiro-append/after-add.json)
- [pkg/client/testdata/list/opencode.json](pkg/client/testdata/list/opencode.json)
- [pkg/workingset/import_test.go](pkg/workingset/import_test.go)

</details>



The Client Configuration System defines how the Docker MCP Gateway integrates with AI clients (VSCode, Claude Desktop, Cursor, etc.). It provides a declarative configuration format that specifies where each client stores its MCP server configurations, how to detect if the client is installed, and how to programmatically add/remove the Docker MCP Toolkit from the client's configuration.

For information about using these configurations via CLI commands, see [Client Commands](#12.6). For details on how the Gateway serves connected clients, see [Gateway Runtime](#3.1).

## System Architecture

The Client Configuration System consists of a YAML-based registry that maps client vendors to their configuration requirements. This enables the CLI to automatically discover, connect, and disconnect clients without requiring vendor-specific code for each client.

```mermaid
graph TB
    subgraph "Configuration Source"
        ConfigYML["config.yml<br/>(pkg/client)"]
    end
    
    subgraph "Configuration Structure"
        SystemCfg["System Clients<br/>(global installations)"]
        ProjectCfg["Project Clients<br/>(workspace-local)"]
    end
    
    subgraph "Client Metadata"
        DisplayInfo["Display Information<br/>displayName, source, icon"]
        InstallCheck["Installation Detection<br/>installCheckPaths"]
        Paths["Config File Paths<br/>per OS (linux/darwin/windows)"]
        YQExpr["yq Expressions<br/>list, set, del"]
    end
    
    subgraph "Runtime Components"
        ReadConfig["ReadConfig()<br/>loads config.yml"]
        GlobalProcessor["GlobalCfgProcessor<br/>system-wide configs"]
        LocalProcessor["LocalCfgProcessor<br/>project configs"]
        YQProcessor["yqProcessor<br/>parse/add/del operations"]
    end
    
    subgraph "CLI Commands"
        Connect["client connect"]
        Disconnect["client disconnect"]
        List["client ls"]
    end
    
    ConfigYML --> ReadConfig
    ReadConfig --> SystemCfg
    ReadConfig --> ProjectCfg
    
    SystemCfg --> DisplayInfo
    SystemCfg --> InstallCheck
    SystemCfg --> Paths
    SystemCfg --> YQExpr
    
    ProjectCfg --> DisplayInfo
    ProjectCfg --> Paths
    ProjectCfg --> YQExpr
    
    ReadConfig --> GlobalProcessor
    ReadConfig --> LocalProcessor
    
    GlobalProcessor --> YQProcessor
    LocalProcessor --> YQProcessor
    
    YQProcessor --> Connect
    YQProcessor --> Disconnect
    YQProcessor --> List
    
    Connect -.modifies.-> Paths
    Disconnect -.modifies.-> Paths
    List -.reads.-> Paths
```

**Sources:** [pkg/client/config.yml:1-330](), [pkg/client/config_test.go:1-570]()

## Configuration File Structure

The configuration is defined in `config.yml` and contains two top-level sections: `system` for global client installations and `project` for workspace-local configurations.

### System Client Entry Format

Each system client entry contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `displayName` | string | Human-readable client name |
| `source` | string | URL to download/learn about the client |
| `icon` | string | URL to client icon image |
| `installCheckPaths` | array | File/directory paths indicating client installation |
| `paths.linux` | array | Config file paths on Linux |
| `paths.darwin` | array | Config file paths on macOS |
| `paths.windows` | array | Config file paths on Windows |
| `yq.list` | string | yq expression to list MCP servers |
| `yq.set` | string | yq expression to add/update an MCP server |
| `yq.del` | string | yq expression to delete an MCP server |

### Project Client Entry Format

Project clients omit the `installCheckPaths` field and instead specify a `projectfile` path relative to the workspace root.

**Example structure for VSCode:**

```yaml
vscode:
  displayName: Visual Studio Code
  source: https://code.visualstudio.com/
  icon: https://raw.githubusercontent.com/docker/mcp-gateway/main/img/client/vscode.svg
  installCheckPaths:
    - /Applications/Visual Studio Code.app
    - $APPDATA\Code\
    - $HOME/.config/Code
  paths:
    linux:
      - $HOME/.config/Code/User/mcp.json
    darwin:
      - $HOME/Library/Application Support/Code/User/mcp.json
    windows:
      - $APPDATA\Code\User\mcp.json
  yq:
    list: '.servers | to_entries | map(.value + {"name": .key})'
    set: .servers[$NAME] = $JSON+{"type":"stdio"}
    del: del(.servers[$NAME])
```

**Sources:** [pkg/client/config.yml:102-120]()

## Supported Clients

The system supports a wide range of AI clients including Claude Desktop, VSCode, Cursor, and newer additions like Goose and OpenCode.

### System-Wide Clients

These clients are installed globally on the user's machine:

| Client | Vendor ID | Configuration Path (example) |
|--------|-----------|-------------------|
| Claude Desktop | `claude-desktop` | `~/.config/claude/claude_desktop_config.json` |
| Claude Code | `claude-code` | `~/.claude.json` |
| Cline | `cline` | `Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| Continue.dev | `continue` | `~/.continue/config.yaml` |
| Cursor | `cursor` | `~/.cursor/mcp.json` |
| VSCode | `vscode` | `Code/User/mcp.json` |
| Gemini CLI | `gemini` | `~/.gemini/settings.json` |
| Goose | `goose` | `~/.config/goose/config.yaml` |
| LM Studio | `lmstudio` | `~/.cache/lm-studio/mcp.json` |
| OpenCode | `opencode` | `~/.config/opencode/opencode.json` |
| Zed | `zed` | `~/.config/zed/settings.json` |
| Kiro | `kiro` | `~/.kiro/settings/mcp.json` |

**Sources:** [pkg/client/config.yml:1-210](), [docs/generator/reference/mcp_client_connect.md:10-10]()

### Project-Local Clients

These clients support project-specific configurations:

| Client | Vendor ID | Project File |
|--------|-----------|--------------|
| Cursor | `cursor` | `.cursor/mcp.json` |
| VSCode | `vscode` | `.vscode/mcp.json` |
| Claude Code | `claude-code` | `.mcp.json` |
| Kiro | `kiro` | `.kiro/settings/mcp.json` |

**Sources:** [pkg/client/config.yml:1-330]()

## Configuration Processing Architecture

The system uses a processor-based architecture to manipulate client configurations:

```mermaid
graph TB
    subgraph "Configuration Types"
        GlobalCfg["globalCfg<br/>(system-wide clients)"]
        LocalCfg["localCfg<br/>(project clients)"]
    end
    
    subgraph "Processors"
        GlobalProc["GlobalCfgProcessor"]
        LocalProc["LocalCfgProcessor"]
        YQProc["yqProcessor<br/>(embedded in both)"]
    end
    
    subgraph "yqProcessor Methods"
        Parse["Parse(content []byte)<br/>→ MCPJSONLists"]
        Add["Add(content []byte, server)<br/>→ modified content"]
        Del["Del(content []byte, name)<br/>→ modified content"]
    end
    
    subgraph "Data Structures"
        MCPJSONLists["MCPJSONLists"]
        STDIOServers["STDIOServers<br/>(command, args)"]
        SSEServers["SSEServers<br/>(url, headers)"]
        HTTPServers["HTTPServers"]
    end
    
    GlobalCfg --> GlobalProc
    LocalCfg --> LocalProc
    
    GlobalProc --> YQProc
    LocalProc --> YQProc
    
    YQProc --> Parse
    YQProc --> Add
    YQProc --> Del
    
    Parse --> MCPJSONLists
    MCPJSONLists --> STDIOServers
    MCPJSONLists --> SSEServers
    MCPJSONLists --> HTTPServers
```

**Sources:** [pkg/client/config_test.go:289-304]()

### GlobalCfgProcessor

The `GlobalCfgProcessor` handles system-wide client configurations. It resolves environment variables in file paths (e.g., `$HOME`, `$APPDATA`, `$CLAUDE_CONFIG_DIR`) and attempts to locate the client's configuration file using the `paths` array.

**Sources:** [pkg/client/config.yml:27-30](), [pkg/client/config_test.go:293-295]()

### yqProcessor

The `yqProcessor` is the core manipulation engine that executes yq expressions on client configuration files. It provides three main operations:

```mermaid
graph LR
    subgraph "yqProcessor Operations"
        ListExpr["list expression<br/>extracts server entries"]
        SetExpr["set expression<br/>adds/updates server"]
        DelExpr["del expression<br/>removes server"]
    end
    
    subgraph "Variables"
        NAME["$NAME<br/>(server name)"]
        JSON["$JSON<br/>(server config)"]
        SIMPLE_NAME["$SIMPLE_NAME<br/>(simplified name)"]
    end
    
    SetExpr --> NAME
    SetExpr --> JSON
    SetExpr --> SIMPLE_NAME
    DelExpr --> NAME
```

**Sources:** [pkg/client/config.yml:16-19](), [pkg/client/config.yml:98-101]()

## yq Expression Patterns

Different clients use different configuration formats, which require different yq expressions:

### Object-Based Format (Claude Desktop, Cursor, Zed)

```yaml
yq:
  list: '.mcpServers | to_entries | map(.value + {"name": .key})'
  set: .mcpServers[$NAME] = $JSON
  del: del(.mcpServers[$NAME])
```
**Sources:** [pkg/client/config.yml:17-19](), [pkg/client/config.yml:99-101]()

### Array-Based Format (Continue.dev)

```yaml
yq:
  list: .mcpServers
  set: .mcpServers = (.mcpServers // []) | .mcpServers += [{"name":$NAME}+$JSON]
  del: del(.mcpServers[] | select(.name == $NAME))
```
**Sources:** [pkg/client/config.yml:81-83]()

### Goose Format (Complex Nested Structure)

Goose uses a more verbose extension structure requiring a multi-line `set` expression to populate fields like `bundled`, `env_keys`, and `timeout`.

```yaml
yq:
  list: '.extensions | to_entries | map(select(.value.bundled != true)) | map(.value + {"name": .key})'
  set: |
    .extensions[$SIMPLE_NAME] = {
      "args": $JSON.args,
      "bundled": null,
      "cmd": $JSON.command,
      "description": "...",
      "enabled": true,
      ...
    }
```
**Sources:** [pkg/client/config.yml:153-167]()

## Installation Detection

The system detects whether a client is installed by checking for the existence of paths specified in `installCheckPaths`:

```mermaid
graph TB
    subgraph "Installation Check Process"
        CheckPaths["installCheckPaths array"]
        ExpandVars["Expand environment variables<br/>$HOME, $APPDATA, $USERPROFILE, etc."]
        CheckExists["Check if path exists"]
        SetInstalled["Set IsInstalled flag"]
    end
    
    subgraph "Environment Variables"
        HOME["$HOME (Linux/macOS)"]
        APPDATA["$APPDATA (Windows)"]
        USERPROFILE["$USERPROFILE (Windows)"]
        CLAUDE_CONFIG_DIR["$CLAUDE_CONFIG_DIR"]
    end
    
    CheckPaths --> ExpandVars
    ExpandVars --> HOME
    ExpandVars --> APPDATA
    ExpandVars --> USERPROFILE
    ExpandVars --> CLAUDE_CONFIG_DIR
    ExpandVars --> CheckExists
    CheckExists --> SetInstalled
```

**Sources:** [pkg/client/config.yml:6-9](), [pkg/client/config.yml:24-27]()

## Path Resolution

The system resolves configuration file paths differently based on the operating system. For example, Claude Code checks `$CLAUDE_CONFIG_DIR` and `$HOME` for its `.claude.json` configuration file across Linux, Darwin, and Windows.

**Sources:** [pkg/client/config.yml:28-37]()

## Integration with CLI Commands

The Client Configuration System powers three main CLI commands defined in the `client` subcommand group:

### client ls
Lists all configured clients and their current connection status.

### client connect
Adds the Docker MCP Toolkit to a client's configuration. It calls `client.Connect` which utilizes the `set` yq expression defined in `config.yml`.

**Sources:** [cmd/docker-mcp/client/disconnect.go:10-22](), [docs/generator/reference/docker_mcp_client_connect.yaml:1-42]()

### client disconnect
Removes the Docker MCP Toolkit from a client's configuration. It calls `client.Disconnect` which utilizes the `del` yq expression.

**Sources:** [cmd/docker-mcp/client/disconnect.go:10-13](), [docs/generator/reference/docker_mcp_client_disconnect.yaml:1-42]()

## Testing Infrastructure

The configuration system includes comprehensive tests in `pkg/client/config_test.go` to verify that yq expressions correctly parse, add, and delete entries for various vendors including Cursor, Claude Desktop, Continue.dev, VSCode, Zed, Kiro, and OpenCode.

**Sources:** [pkg/client/config_test.go:15-168](), [pkg/client/config_test.go:180-287]()

---

# Page: Supported Clients

# Supported Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/disconnect.go](cmd/docker-mcp/client/disconnect.go)
- [img/client/claude.svg](img/client/claude.svg)
- [img/client/continue.svg](img/client/continue.svg)
- [img/client/cursor.svg](img/client/cursor.svg)
- [img/client/goose.png](img/client/goose.png)
- [img/client/gordon.png](img/client/gordon.png)
- [img/client/lmstudio.png](img/client/lmstudio.png)
- [img/client/sema4.png](img/client/sema4.png)
- [pkg/client/testdata/find-profiles/claude-desktop-with-profile.json](pkg/client/testdata/find-profiles/claude-desktop-with-profile.json)
- [pkg/client/testdata/find-profiles/claude-desktop-without-profile.json](pkg/client/testdata/find-profiles/claude-desktop-without-profile.json)
- [pkg/client/testdata/find-profiles/continue-with-profile.yml](pkg/client/testdata/find-profiles/continue-with-profile.yml)
- [pkg/client/testdata/find-profiles/continue-without-profile.yml](pkg/client/testdata/find-profiles/continue-without-profile.yml)
- [pkg/client/testdata/find-profiles/cursor-with-profile.json](pkg/client/testdata/find-profiles/cursor-with-profile.json)
- [pkg/client/testdata/find-profiles/cursor-without-profile.json](pkg/client/testdata/find-profiles/cursor-without-profile.json)
- [pkg/workingset/import_test.go](pkg/workingset/import_test.go)

</details>



This page documents the AI clients supported by the Docker MCP Gateway and their vendor-specific configuration details. For general client configuration concepts and the updater system, see [7.1 Client Configuration System](). For client connection and disconnection operations, see [7.3 Client Connect and Disconnect]().

## Overview

The Docker MCP Gateway supports 16 AI clients. Clients defined in `pkg/client/config.yml` are called **standard clients** and use a common `yq`-based updater. Two additional clients — `gordon` and `codex` — are handled by dedicated code paths.

Clients are configured by inserting an entry into their MCP server configuration files that invokes `docker mcp gateway run`.

**Supported Clients:**

| Display Name | Vendor Key | Global | Project | Config Key | Notes |
|---|---|:---:|:---:|---|---|
| Claude Desktop | `claude-desktop` | ✓ | ✗ | `.mcpServers` | — |
| Claude Code | `claude-code` | ✓ | ✓ | `.mcpServers` | — |
| Cline | `cline` | ✓ | ✗ | `.mcpServers` | VS Code/Cursor extension |
| Continue.dev | `continue` | ✓ | ✗ | `.mcpServers` | Array format, not map |
| Cursor | `cursor` | ✓ | ✓ | `.mcpServers` | — |
| Visual Studio Code | `vscode` | ✓ | ✓ | `.servers` | Adds `"type":"stdio"` |
| Gemini CLI | `gemini` | ✓ | ✗ | `.mcpServers` | — |
| Goose | `goose` | ✓ | ✗ | `.extensions` | Custom schema (see below) |
| LM Studio | `lmstudio` | ✓ | ✗ | `.mcpServers` | — |
| OpenCode | `opencode` | ✓ | ✗ | `.mcp` | Array command format |
| Sema4.ai Studio | `sema4` | ✓ | ✗ | `.mcpServers` | Adds `"transport":"stdio"` |
| Zed | `zed` | ✓ | ✗ | `.context_servers` | Adds `source` + `enabled` |
| Kiro | `kiro` | ✓ | ✓ | `.mcpServers` | — |
| Crush | `crush` | ✓ | ✓ | `.mcp` | Adds `"type":"stdio"` |
| Gordon | `gordon` | ✓ | ✗ | N/A | Docker AI integration |
| Codex | `codex` | ✓ | ✗ | N/A | Global-only enforcement |

Sources: [pkg/client/config.yml:1-329](), [cmd/docker-mcp/client/ls.go:161-179]()

## Client Configuration Architecture

The `Connect()` function in `pkg/client/connect.go` routes to different handlers based on the vendor key and the global flag. Gordon and Codex bypass the `config.yml`-driven standard path entirely.

**Diagram: Client Config Routing — Vendor Key to Code Entity**

```mermaid
graph TB
    subgraph "Input"
        VendorKey["vendor string"]
        GlobalFlag["global bool"]
    end

    subgraph "Connect() dispatch"
        ConnectFn["Connect() [pkg/client/connect.go]"]
        GordonCheck["vendor == VendorGordon"]
        CodexCheck["vendor == VendorCodex"]
        StandardPath["standard path"]
    end

    subgraph "Standard path — config.yml driven"
        ReadConfig["ReadConfig() [pkg/client/config.go]"]
        SystemMap["Config.System map[string]globalCfg"]
        ProjectMap["Config.Project map[string]localCfg"]
        GlobalProc["NewGlobalCfgProcessor(globalCfg)"]
        LocalProc["NewLocalCfgProcessor(localCfg, projectRoot)"]
        YQProc["yqProcessor.Add() / .Del() / .Parse()"]
    end

    subgraph "Special handlers"
        ConnectGordon["ConnectGordon() [pkg/client/gordon_hack.go]"]
        ConnectCodex["ConnectCodex() [pkg/client/connect.go]"]
    end

    VendorKey --> ConnectFn
    GlobalFlag --> ConnectFn
    ConnectFn --> GordonCheck
    ConnectFn --> CodexCheck
    ConnectFn --> StandardPath

    GordonCheck -->|"true"| ConnectGordon
    CodexCheck -->|"true + global"| ConnectCodex
    StandardPath --> ReadConfig
    ReadConfig --> SystemMap
    ReadConfig --> ProjectMap
    SystemMap -->|"global=true"| GlobalProc
    ProjectMap -->|"global=false"| LocalProc
    GlobalProc --> YQProc
    LocalProc --> YQProc
```

**Diagram: parseGlobalConfigs — Special Client Injection**

```mermaid
graph LR
    subgraph "parseGlobalConfigs() in cmd/docker-mcp/client/ls.go"
        Loop["for v, pathCfg := range config.System"]
        GordonSetup["client.GetGordonSetup(ctx)"]
        CodexSetup["client.GetCodexSetup(ctx)"]
        ResultMap["result map[string]MCPClientCfg"]
    end

    Loop --> ResultMap
    GordonSetup -->|"result[VendorGordon]"| ResultMap
    CodexSetup -->|"result[VendorCodex]"| ResultMap
```

Sources: [pkg/client/connect.go:13-48](), [pkg/client/config.go:123-148](), [cmd/docker-mcp/client/ls.go:161-179](), [pkg/client/config.yml:1-329]()

## Configuration Scopes

### Global (System) Configuration
Global configuration updates the client's system-wide MCP server configuration. This is stored in vendor-specific locations defined in the embedded `config.yml` file.

*   **Implementation:** [pkg/client/config.go:123-133]() retrieves the `globalCfg` from `config.System[vendor]` and creates a `GlobalCfgProcessor`.

### Project (Local) Configuration
Project configuration updates the client's configuration within the current Git repository. The system searches upward from the current directory to find the `.git` directory, then places configuration relative to that root.

*   **Implementation:** [pkg/client/config.go:135-148]() uses `FindGitProjectRoot()` to locate the repository root, then creates a `LocalCfgProcessor`.

Sources: [pkg/client/config.go:49-62](), [pkg/client/config.go:123-148]()

## Standard Client Details

Standard clients are defined in `pkg/client/config.yml` under the `system` and `project` keys. Each entry drives `NewGlobalCfgProcessor` or `NewLocalCfgProcessor`, which wraps a `yqProcessor` using the `yq.list`, `yq.set`, and `yq.del` expressions from that entry.

### Configuration File Locations

**System (global) configuration files:**

| Vendor Key | Linux | macOS | Windows |
|---|---|---|---|
| `claude-desktop` | `$HOME/.config/claude/claude_desktop_config.json` | `$HOME/Library/Application Support/Claude/claude_desktop_config.json` | `$APPDATA\Claude\claude_desktop_config.json` |
| `claude-code` | `$HOME/.claude.json` (or `$CLAUDE_CONFIG_DIR/.claude.json`) | same as Linux | `$USERPROFILE\.claude.json` |
| `cline` | `$HOME/.config/Code/.../cline_mcp_settings.json` | `$HOME/Library/Application Support/Code/.../cline_mcp_settings.json` | `$APPDATA\Code\...\cline_mcp_settings.json` |
| `continue` | `$HOME/.continue/config.yaml` | `$HOME/.continue/config.yaml` | `$USERPROFILE\.continue\config.yaml` |
| `cursor` | `$HOME/.cursor/mcp.json` | `$HOME/.cursor/mcp.json` | `$USERPROFILE\.cursor\mcp.json` |
| `vscode` | `$HOME/.config/Code/User/mcp.json` | `$HOME/Library/Application Support/Code/User/mcp.json` | `$APPDATA\Code\User\mcp.json` |
| `gemini` | `$HOME/.gemini/settings.json` | `$HOME/.gemini/settings.json` | `$USERPROFILE\.gemini\settings.json` |
| `goose` | `$HOME/.config/goose/config.yaml` | `$HOME/.config/goose/config.yaml` | `$APPDATA\Block\goose\config\config.yaml` |
| `lmstudio` | `$HOME/.cache/lm-studio/mcp.json` | `$HOME/.cache/lm-studio/mcp.json` | `$USERPROFILE\.cache\lm-studio\mcp.json` |
| `opencode` | `$HOME/.config/opencode/opencode.json` | `$HOME/.config/opencode/opencode.json` | `$USERPROFILE\.config\opencode\opencode.json` |
| `sema4` | `$HOME/.sema4ai/sema4ai-studio/mcp_servers.json` | same as Linux | `$USERPROFILE\AppData\Local\sema4ai\sema4ai-studio\mcp_servers.json` |
| `zed` | `$HOME/.config/zed/settings.json` | `$HOME/.config/zed/settings.json` | `$USERPROFILE\.config\zed\settings.json` |
| `kiro` | `$HOME/.kiro/settings/mcp.json` | `$HOME/.kiro/settings/mcp.json` | `$USERPROFILE\.kiro\settings\mcp.json` |
| `crush` | `$HOME/.config/crush/crush.json` | `$HOME/.config/crush/crush.json` | `$LOCALAPPDATA\crush\crush.json` |

**Project (local) configuration files** (relative to Git repository root):

| Vendor Key | Project-relative path |
|---|---|
| `cursor` | `.cursor/mcp.json` |
| `vscode` | `.vscode/mcp.json` |
| `claude-code` | `.mcp.json` |
| `kiro` | `.kiro/settings/mcp.json` |
| `crush` | `.crush.json` |

Sources: [pkg/client/config.yml:1-329]()

### Client-Specific Schema Logic

| Vendor Key | Schema notes |
|---|---|
| `continue` | **Array** of objects. `set` appends; `del` filters by `.name`. [pkg/client/config.yml:66-83]() |
| `vscode` | Map; `set` adds `"type":"stdio"`. [pkg/client/config.yml:102-120]() |
| `goose` | Uses `.extensions`. Includes `bundled: null`, `enabled: true`, `timeout: 300`. [pkg/client/config.yml:139-168]() |
| `opencode` | Map; `command` is an array: `[$JSON.command]+$JSON.args`. [pkg/client/config.yml:192-214]() |
| `zed` | Map; `set` adds `"source":"custom"` and `"enabled":true`. [pkg/client/config.yml:233-250]() |
| `crush` | Map; `set` adds `"type":"stdio"`. [pkg/client/config.yml:269-286]() |
| `sema4` | Map; `set` adds `"transport":"stdio"`. [pkg/client/config.yml:215-232]() |

Sources: [pkg/client/config.yml:66-329]()

## Special Client Details

### Gordon (Docker AI Integration)

**Vendor Key:** `gordon`

Gordon is Docker Desktop's built-in AI assistant. It stores its profile association in `~/.docker/mcp/profiles.json` rather than directly in its MCP configuration.

```mermaid
graph TB
    subgraph "Gordon Connection Flow"
        Connect["Connect(vendor='gordon', global=true) [pkg/client/connect.go]"]
        GordonConnect["ConnectGordon(ctx, workingSet) [pkg/client/gordon_hack.go]"]
        
        WriteProfile["writeGordonProfile(workingSet) [pkg/client/profiles.go]<br/>Updates ~/.docker/mcp/profiles.json"]
        SetFeature["docker ai config set-feature 'MCP Catalog' true"]
    end
    
    subgraph "Gordon Profile System"
        ProfilesJSON["~/.docker/mcp/profiles.json"]
        GordonKey["profiles['gordon'] [pkg/client/profiles.go]"]
    end
    
    subgraph "Gordon Status Check"
        GetSetup["GetGordonSetup(ctx) [pkg/client/gordon_hack.go]"]
        ReadProfile["ReadGordonProfile() [pkg/client/profiles.go]"]
        AIConfigGet["docker ai config get"]
        
        MCPClientCfg["MCPClientCfg struct"]
    end
    
    Connect --> GordonConnect
    GordonConnect --> WriteProfile
    GordonConnect --> SetFeature
    
    WriteProfile --> ProfilesJSON
    ProfilesJSON --> GordonKey
    
    GetSetup --> ReadProfile
    GetSetup --> AIConfigGet
    ReadProfile --> ProfilesJSON
    AIConfigGet --> MCPClientCfg
```

Sources: [pkg/client/gordon_hack.go:1-68](), [pkg/client/profiles.go:1-81]()

### Codex (Global-Only Client)

**Vendor Key:** `codex`

Codex enforces global-only configuration and will reject project-scoped connection attempts. The error message is: "codex only supports global configuration. Re-run with --global or -g" [pkg/client/connect.go:11]().

Sources: [pkg/client/connect.go:11-27](), [pkg/client/config.go:151-153]()

## MCPServerSTDIO Configuration Structure

Standard clients use an `MCPServerSTDIO` object to define the gateway invocation.

```mermaid
graph LR
    subgraph "MCPServerSTDIO [pkg/client/config.go]"
        Command["Command: 'docker'"]
        Args["Args: ['mcp', 'gateway', 'run']"]
        Env["Env: platform-specific"]
    end
    
    subgraph "Profile Integration"
        WorkingSet["workingSet parameter"]
        ProfileArgs["Args += ['--profile', workingSet]"]
    end
    
    subgraph "Platform Handling"
        Windows["Windows:<br/>LOCALAPPDATA, ProgramFiles, ProgramData"]
        Unix["Unix/Linux:<br/>No special env"]
    end
    
    Command --> Args
    Args --> Env
    WorkingSet --> ProfileArgs
    ProfileArgs --> Args
    Env -.-> Windows
    Env -.-> Unix
```

Sources: [pkg/client/config.go:100-121]()

## Client Status and Discovery

### FindClientsByProfile
The `FindClientsByProfile()` function [pkg/client/config.go:189-215]() searches all clients to find which ones are connected to a specific profile.

*   **Default Profile:** Matches clients with `IsMCPCatalogConnected == true` and empty `WorkingSet`.
*   **Named Profiles:** Matches clients where `WorkingSet == profileID`.

Sources: [pkg/client/config.go:189-222]()

### Manual Instructions
The `WriteManualInstructions()` function [pkg/workingset/manual_instructions.go:12-36]() generates the command string or JSON/YAML array required to manually configure a client for a profile (e.g., `docker mcp gateway run --profile my-profile`).

Sources: [pkg/workingset/manual_instructions.go:12-36](), [pkg/workingset/manual_instructions_test.go:11-52]()

---

# Page: Client Connect and Disconnect

# Client Connect and Disconnect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/connect.go](cmd/docker-mcp/client/connect.go)
- [docs/generator/reference/docker_mcp_client_connect.yaml](docs/generator/reference/docker_mcp_client_connect.yaml)
- [docs/generator/reference/docker_mcp_client_disconnect.yaml](docs/generator/reference/docker_mcp_client_disconnect.yaml)
- [docs/generator/reference/mcp_client.md](docs/generator/reference/mcp_client.md)
- [docs/generator/reference/mcp_client_connect.md](docs/generator/reference/mcp_client_connect.md)
- [docs/generator/reference/mcp_client_disconnect.md](docs/generator/reference/mcp_client_disconnect.md)
- [img/client/kiro.svg](img/client/kiro.svg)
- [pkg/client/config.go](pkg/client/config.go)
- [pkg/client/config.yml](pkg/client/config.yml)
- [pkg/client/config_test.go](pkg/client/config_test.go)
- [pkg/client/connect.go](pkg/client/connect.go)
- [pkg/client/connect_test.go](pkg/client/connect_test.go)
- [pkg/client/gordon_hack.go](pkg/client/gordon_hack.go)
- [pkg/client/profiles.go](pkg/client/profiles.go)
- [pkg/client/testdata/add_del/kiro-append/after-add.json](pkg/client/testdata/add_del/kiro-append/after-add.json)
- [pkg/client/testdata/list/opencode.json](pkg/client/testdata/list/opencode.json)
- [pkg/workingset/create.go](pkg/workingset/create.go)
- [pkg/workingset/manual_instructions.go](pkg/workingset/manual_instructions.go)
- [pkg/workingset/manual_instructions_test.go](pkg/workingset/manual_instructions_test.go)

</details>



This page documents the `docker mcp client connect` and `docker mcp client disconnect` commands: how they locate client configuration files, how they modify those files using `yq` expressions, the distinction between global and project scope, and the special-case handling for Gordon and Codex clients.

For a list of all supported client names and their configuration file paths by OS, see [7.2](). For background on profiles and working sets that can be associated with a client connection, see [4.1]().

---

## Command Overview

Both commands accept a single positional argument identifying the AI client to target:

```bash
docker mcp client connect [OPTIONS] <mcp-client>
docker mcp client disconnect [OPTIONS] <mcp-client>
```

| Flag | Short | Type | Description |
|---|---|---|---|
| `--global` | `-g` | `bool` | Modify the system-wide (user) config. Without this flag, modifies the nearest git project config. |
| `--quiet` | `-q` | `bool` | Suppress output; only print errors. |

After a successful `connect`, the CLI prints the current client list and a reminder to restart the target client application. If hints are enabled in the Docker CLI, it also provides a tip to run `docker mcp tools ls`.

Sources: [docs/generator/reference/docker_mcp_client_connect.yaml:12-35](), [cmd/docker-mcp/client/connect.go:14-38](), [docs/generator/reference/mcp_client.md:10-11]()

---

## Global vs Project Scope

The `--global` flag controls which configuration file is modified.

| Mode | Scope | Config File Example | Requires |
|---|---|---|---|
| `--global` | User-level (system) | `~/.cursor/mcp.json` | Client must be in `Config.System` map |
| *(default)* | Project-level | `.cursor/mcp.json` (git root) | Git repo detectable from `cwd`; client must be in `Config.Project` map |

When `--global` is not set, `getUpdater` calls `getProjectRoot` (aliased to `FindGitProjectRoot`) to walk parent directories looking for a `.git` folder. If no git root is found, it returns `ErrNotInGitRepo`.

Not all clients support project scope. For example, `claude-desktop` and `zed` are only in the `System` map, while `cursor`, `vscode`, `kiro`, `claude-code`, and `crush` appear in both `System` and `Project`.

`gordon` is only supported as a global client. `codex` only supports global configuration and returns `ErrCodexOnlySupportsGlobalConfiguration` if `--global` is not passed.

Sources: [pkg/client/config.go:123-148](), [pkg/client/config.go:32-33](), [pkg/client/config.go:150-163](), [pkg/client/connect.go:11-24]()

---

## Connect Flow

**Connect command execution flow:**

```mermaid
flowchart TD
    CLI["cmd/docker-mcp/client/connect.go\nConnect()"]
    PkgConnect["pkg/client/connect.go\nConnect()"]
    WorkingSetCheck["dao.GetWorkingSet()\nvalidate profile exists"]
    CodexBranch["ConnectCodex()\npkg/client/connect.go"]
    GordonBranch["ConnectGordon()\npkg/client/gordon_hack.go"]
    GetUpdater["getUpdater()\npkg/client/config.go"]
    GlobalCfg["NewGlobalCfgProcessor()\n~/.client/config file"]
    LocalCfg["NewLocalCfgProcessor()\n.client/config in git root"]
    Updater["updater(DockerMCPCatalog, server)\nyq set expression"]
    FileWrite["writes modified JSON/YAML\nback to config file"]

    CLI --> PkgConnect
    PkgConnect --> WorkingSetCheck
    WorkingSetCheck --> CodexBranch
    WorkingSetCheck --> GordonBranch
    WorkingSetCheck --> GetUpdater
    GetUpdater -->|"global=true"| GlobalCfg
    GetUpdater -->|"global=false"| LocalCfg
    GlobalCfg --> Updater
    LocalCfg --> Updater
    Updater --> FileWrite
```

Sources: [pkg/client/connect.go:13-48](), [cmd/docker-mcp/client/connect.go:14-38](), [pkg/client/config.go:123-148]()

---

## Configuration File Discovery and yq Processors

Client configuration is defined in an embedded YAML file `config.yml` loaded by `ReadConfig()`. The `Config` struct has two top-level sections:

- `Config.System` — maps vendor names to `globalCfg` entries (user-level)
- `Config.Project` — maps vendor names to `localCfg` entries (project-level)

**Config struct and processor selection:**

```mermaid
flowchart LR
    ReadConfig["ReadConfig()\npkg/client/config.go"]
    ConfigYML["pkg/client/config.yml\nembedded via go:embed"]
    ConfigStruct["Config struct\n.System map\n.Project map"]
    GlobalCfg["globalCfg\n.paths per OS\n.yq expressions"]
    LocalCfg["localCfg\n.projectfile\n.yq expressions"]
    GlobalProc["GlobalCfgProcessor\nresolves OS path\nreads/writes file"]
    LocalProc["LocalCfgProcessor\nresolved from git root\nreads/writes file"]
    YQProc["yqProcessor\n.list expression\n.set expression\n.del expression"]

    ReadConfig --> ConfigYML
    ConfigYML --> ConfigStruct
    ConfigStruct --> GlobalCfg
    ConfigStruct --> LocalCfg
    GlobalCfg --> GlobalProc
    LocalCfg --> LocalProc
    GlobalProc --> YQProc
    LocalProc --> YQProc
```

Each client entry in `config.yml` defines three `yq` expressions:

| Expression | Used by | Purpose |
|---|---|---|
| `list` | `docker mcp client ls` | Read current MCP server entries |
| `set` | `connect` | Add or update the gateway server entry |
| `del` | `disconnect` | Remove the gateway server entry |

The expressions use interpolated variables such as `$NAME` (the server key, always `MCP_DOCKER`) and `$JSON` (the serialized `MCPServerSTDIO` struct).

Sources: [pkg/client/config.go:35-47](), [pkg/client/config.yml:16-19](), [pkg/client/config.yml:1-329]()

---

## MCP Gateway Server Entry

When `connect` runs, it writes an `MCPServerSTDIO` entry into the client's config file. The entry is constructed by `newMCPGatewayServer()` or `newMcpGatewayServerWithWorkingSet()`:

**Without a working set:**
```json
{
  "command": "docker",
  "args": ["mcp", "gateway", "run"]
}
```

**With a working set (profile):**
```json
{
  "command": "docker",
  "args": ["mcp", "gateway", "run", "--profile", "<workingSetID>"]
}
```

On Windows, `newMCPGatewayServer()` injects `LOCALAPPDATA`, `ProgramFiles`, and `ProgramData` into the `Env` map to work around Claude Desktop's environment variable restrictions.

Sources: [pkg/client/config.go:100-121](), [pkg/client/connect.go:37-46]()

---

## Working Set (Profile) Association

If a `workingSet` ID is passed to `Connect`, the system first verifies the profile exists in the database via `dao.GetWorkingSet()`. If the profile is not found, connect fails.

When a working set ID is provided, the gateway is configured with `--profile <id>` in the `Args`, so the launched gateway process loads only that profile's servers.

Profiles can also be connected at creation time. When `workingset.Create()` is called with `connectClients`, it verifies the clients are supported via `verifySupportedClients` and then calls `client.Connect()` for each listed client after successfully creating the working set in the DAO.

Sources: [pkg/client/connect.go:14-19](), [pkg/workingset/create.go:27-32](), [pkg/workingset/create.go:83-89](), [pkg/client/connect_test.go:29-54]()

---

## Special Client Handling

### Gordon (Ask Gordon)

Gordon does not use a traditional JSON/YAML config file. Instead, `ConnectGordon()` (in `gordon_hack.go`) interacts with the Docker CLI to set features.

If a working set is associated, `writeGordonProfile()` is called to persist the profile association in `~/.docker/mcp/profiles.json`. The `profiles.json` format maps the `gordon` key to a profile ID.

`DisconnectGordon()` reverts the feature flag in the Docker AI configuration.

Sources: [pkg/client/gordon_hack.go:1-67](), [pkg/client/profiles.go:1-80](), [pkg/client/connect.go:28-32]()

### Codex

Codex has its own `ConnectCodex()` implementation and **only supports global configuration**. Attempting to connect Codex without `--global` returns `ErrCodexOnlySupportsGlobalConfiguration`.

Sources: [pkg/client/connect.go:11-27](), [pkg/client/config.go:151-153]()

---

## Disconnect Flow

Disconnect follows the same logic as connect—resolving scope and processor—but executes the `del` yq expression instead of `set`. This removes the `MCP_DOCKER` entry from the client's configuration file.

**Example `del` expressions by client:**

| Client | `del` expression |
|---|---|
| `cursor` | `del(.mcpServers[$NAME])` |
| `claude-desktop` | `del(.mcpServers[$NAME])` |
| `vscode` | `del(.servers[$NAME])` |
| `continue` | `del(.mcpServers[] \| select(.name == $NAME))` |
| `zed` | `del(.context_servers[$NAME])` |
| `goose` | `del(.extensions[$SIMPLE_NAME])` |
| `gordon` | calls `docker ai config set-feature "MCP Catalog" false` |

Sources: [pkg/client/config.yml:19-191](), [pkg/client/gordon_hack.go:65-67]()

---

## Supported Clients Summary

The following table lists major supported clients. "Global" indicates the client appears in `Config.System`; "Project" indicates it appears in `Config.Project`.

| Client Name | Display Name | Global | Project | Primary Config Path (macOS) |
|---|---|---|---|---|
| `claude-desktop` | Claude Desktop | ✓ | — | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| `claude-code` | Claude Code | ✓ | ✓ | `~/.claude.json` |
| `cline` | Cline | ✓ | — | `~/Library/Application Support/Code/…/cline_mcp_settings.json` |
| `continue` | Continue.dev | ✓ | — | `~/.continue/config.yaml` |
| `cursor` | Cursor | ✓ | ✓ | `~/.cursor/mcp.json` |
| `vscode` | Visual Studio Code | ✓ | ✓ | `~/Library/Application Support/Code/User/mcp.json` |
| `goose` | Goose | ✓ | — | `~/.config/goose/config.yaml` |
| `zed` | Zed | ✓ | — | `~/.config/zed/settings.json` |
| `kiro` | Kiro | ✓ | ✓ | `~/.kiro/settings/mcp.json` |
| `gordon` | Ask Gordon | ✓ (special) | — | Docker AI feature flag |
| `codex` | Codex | ✓ (special) | — | Codex-specific config |

Sources: [pkg/client/config.yml:1-191](), [pkg/client/config.go:19-28](), [docs/generator/reference/mcp_client_connect.md:4]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/oauth.go](cmd/docker-mcp/commands/oauth.go)
- [cmd/docker-mcp/oauth/auth.go](cmd/docker-mcp/oauth/auth.go)
- [cmd/docker-mcp/oauth/ls.go](cmd/docker-mcp/oauth/ls.go)
- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/desktop/auth.go](pkg/desktop/auth.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)

</details>



The Docker MCP Gateway implements a defense-in-depth security model that combines build-time verification, runtime isolation, credential management, and active threat detection. The gateway serves as a security boundary between AI clients and containerized MCP servers, providing OAuth authentication, secrets management, container isolation, resource limits, and policy-based access control.

**Architecture:** The security system spans multiple layers:
1.  **Container Isolation**: MCP servers run in isolated Docker containers with resource limits and restricted filesystem access.
2.  **Authentication**: Support for OAuth 2.1 with Dynamic Client Registration (DCR) for remote servers and built-in providers.
3.  **Secret Management**: Integration with Docker Desktop Secrets Engine and OS-native keychains.
4.  **Policy System**: Granular control over tool, prompt, and resource access with Allow/Block/Warn decisions.
5.  **Active Defense**: Security interceptors scan tool responses and handle automatic OAuth re-authentication.

This is a parent page providing a high-level overview. For detailed implementation, see the child pages linked in each section.

## Security Architecture Overview

The gateway's security architecture integrates multiple protection layers that activate at different stages of the MCP server lifecycle.

### Security Components

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `Provider` | [pkg/oauth/provider.go:70-79]() | Manages OAuth token lifecycle and background refresh loops. |
| `CredentialHelper` | [pkg/oauth/credhelper.go:22-24]() | Provides secure access to OAuth tokens via credential helpers or Secrets Engine. |
| `NotificationMonitor` | [pkg/oauth/notification_monitor.go:37-41]() | Subscribes to Docker Desktop's OAuth notification SSE stream. |
| `DCRProvider` | [pkg/oauth/provider.go:18-22]() | Represents a dynamically registered OAuth provider (Public client + PKCE). |
| `PolicyClient` | [pkg/gateway/handlers.go:70-86]() | Evaluates access requests against defined security policies. |
| `Interceptor` | [pkg/interceptors/interceptors.go:51-55]() | Middleware for pre/post-processing tool calls (e.g., secret blocking). |

### Security Flow: Natural Language to Code Entity

The following diagram bridges the high-level security concepts to the specific code entities responsible for enforcing them.

**Security Logic Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Auth["OAuth Authentication"]
        Secrets["Secret Management"]
        Policy["Access Control"]
        Isolation["Runtime Isolation"]
    end

    subgraph "Code Entity Space"
        Manager["pkg/oauth.Manager<br/>(DCR & Token Exchange)"]
        CredHelper["pkg/oauth.CredentialHelper<br/>(Token Storage/Retrieval)"]
        SecretEngine["pkg/secret.GetSecret<br/>(Secrets Engine Client)"]
        PolicyEval["pkg/policy.Evaluate<br/>(Policy Engine)"]
        ClientPool["pkg/gateway.clientPool<br/>(Container Lifecycle)"]
    end

    Auth --> Manager
    Auth --> CredHelper
    Secrets --> SecretEngine
    Policy --> PolicyEval
    Isolation --> ClientPool
```

**Sources:** [pkg/oauth/provider.go:70-79](), [pkg/oauth/credhelper.go:22-24](), [pkg/gateway/handlers.go:70-86](), [cmd/docker-mcp/secret-management/secret/secretsengine.go:78-112]()

## Authentication and OAuth

The gateway supports complex OAuth 2.1 flows, including Dynamic Client Registration (DCR) for remote MCP servers. It handles token storage, background refresh, and re-authentication events.

*   **OAuth Authorization Flow**: Supports both Docker Desktop (Desktop mode) and standalone (CE mode) authorization. In CE mode, it starts a local callback server to handle the OAuth redirect. For details, see [OAuth Authorization Flow](#8.2).
*   **Token Lifecycle**: The `Provider` background loop [pkg/oauth/provider.go:96-207]() manages proactive token refresh based on expiry metadata. It uses exponential backoff for failed refreshes [pkg/oauth/provider.go:132-134](). For details, see [Token Lifecycle Management](#8.3).
*   **Dynamic Client Registration (DCR)**: Allows servers to register as OAuth clients on-the-fly. This supports "lazy setup" where registration is finalized only upon user authorization. For details, see [Dynamic Client Registration (DCR)](#8.4).
*   **OAuth Interceptor**: A specialized middleware that can detect 401 Unauthorized responses from servers (like GitHub) and automatically trigger the OAuth flow. For details, see [OAuth Interceptor](#8.6).

**Sources:** [pkg/oauth/provider.go:96-207](), [cmd/docker-mcp/oauth/auth.go:42-117](), [pkg/interceptors/interceptors.go:29-31]()

## Secrets Management

The gateway integrates with the Docker Desktop Secrets Engine to store sensitive information like API keys and OAuth tokens.

*   **Secure Storage**: In Desktop mode, secrets are retrieved via a Unix socket [cmd/docker-mcp/secret-management/secret/secretsengine.go:38-40]() and stored in OS-native keychains.
*   **Resolution**: Server configurations can reference secrets which are resolved at runtime before the server process starts.
*   **CE Mode Fallback**: In standalone mode, a standard `credentialHelper` pattern is used [pkg/oauth/credhelper.go:55-95]().

For details, see [Secrets Management](#8.5).

**Sources:** [cmd/docker-mcp/secret-management/secret/secretsengine.go:25-30](), [pkg/oauth/credhelper.go:46-51]()

## Policy and Access Control

The policy system provides fine-grained control over what an AI client can do through the gateway.

*   **Evaluation**: Every tool call, prompt request, and resource access is passed through a `PolicyClient` [pkg/gateway/handlers.go:70-76]().
*   **Decisions**: Policies return decisions such as `Allow`, `Block`, or `Warn`. If denied, the gateway returns a descriptive error to the client [pkg/gateway/handlers.go:83-85]().
*   **Audit Logging**: Decisions are recorded for observability and security auditing.

For details, see [Policy System](#8.7).

**Sources:** [pkg/gateway/handlers.go:70-86](), [pkg/gateway/handlers.go:184-196]()

## Runtime Interceptors

Interceptors act as middleware for the MCP protocol, allowing the gateway to inspect and modify requests and responses.

**Interceptor Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Middleware as "interceptors.ToMiddleware()"
    participant Next as "Next Handler / MCP Server"

    Client->>Middleware: tools/call Request
    Note over Middleware: i.When == "before"
    Middleware->>Middleware: i.runExec/runDocker/runHTTP
    
    alt Interceptor returns Result
        Middleware-->>Client: Return Interceptor Result
    else Interceptor passes through
        Middleware->>Next: Forward Request
        Next-->>Middleware: Response
        Note over Middleware: i.When == "after"
        Middleware->>Middleware: i.runExec/runDocker/runHTTP
        Middleware-->>Client: Final Response
    end
```

**Sources:** [pkg/interceptors/interceptors.go:89-144](), [pkg/interceptors/interceptors.go:146-157]()

*   **Block Secrets**: A standard middleware that scans tool outputs for sensitive patterns to prevent accidental leakage to the AI model [pkg/interceptors/interceptors.go:44-46]().
*   **Custom Interceptors**: Users can define `exec`, `docker`, or `http` based interceptors to implement custom security logic [pkg/interceptors/interceptors.go:74-77]().

For details, see [Security Model](#8.1) and [OAuth Interceptor](#8.6).

**Sources:** [pkg/interceptors/interceptors.go:21-49]()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)

</details>



This page documents the security architecture of the Docker MCP Gateway, covering both the passive (build-time) controls that apply to catalogued MCP servers and the active (runtime) controls enforced by the gateway itself.

## Overview

The gateway's security model is layered. Controls are divided into two categories based on where they operate:

| Category | Where | Enforced by |
|---|---|---|
| **Passive** | Build time | Docker MCP Catalog pipeline |
| **Active** | Runtime | Docker MCP Gateway |

Passive controls happen once when an MCP server image is built from source and published to the catalog [docs/security.md:9-30](). Active controls happen every time the gateway starts or handles a tool call [docs/security.md:33-72]().

**Defense-in-depth diagram — full request path with security checkpoints:**

```mermaid
flowchart TD
    Client["AI Client"]
    Auth["authenticationMiddleware\n(Bearer token check)"]
    Origin["originSecurityHandler\n(DNS rebinding check)"]
    Gateway["MCP Gateway\n(pkg/gateway)"]
    SecretScan["Secret Scanner\n(--block-secrets)"]
    NetFilter["Network Filter\n(--block-network)"]
    Container["MCP Server Container\n(Docker)"]

    Client -->|"HTTP request"| Auth
    Auth -->|"401 if token invalid"| Client
    Auth -->|"pass"| Origin
    Origin -->|"403 if origin not localhost"| Client
    Origin -->|"pass"| Gateway
    Gateway --> SecretScan
    Gateway --> NetFilter
    Gateway --> Container
    SecretScan -->|"block if secrets found"| Gateway
    Container -->|"tool response"| Gateway
    Gateway -->|"response"| Client
```

Sources: `docs/security.md`, `docs/mcp-gateway.md`

---

## Passive Security

> **Scope note:** Passive controls are not implemented in this repository. They belong to the Docker MCP Catalog build pipeline [docs/security.md:7-9](). They are documented here for completeness of the threat model.

| Control | Description |
|---|---|
| Code scanning | MCP server source is scanned for known malware and suspicious patterns [docs/security.md:11-13]() |
| Dependency scanning | Dependencies are checked against vulnerability databases [docs/security.md:15-17]() |
| Tool description verification | Tool descriptions are reviewed (with LLM assistance) for prompt-injection content [docs/security.md:19-23]() |
| Image signing | Server images are signed so the gateway can verify provenance [docs/security.md:27-29]() |
| SBOM attestation | Full Software Bill of Materials is attached to each image, documenting contents and build steps [docs/security.md:27-29]() |

The `--verify-signatures` flag on `docker mcp gateway run` enables signature verification at gateway startup [docs/mcp-gateway.md:110](). This flag causes the gateway to reject any server image whose signature cannot be validated against the expected publisher.

Sources: `docs/security.md:5-30`, `docs/mcp-gateway.md:110`

---

## Active Security

Active controls are enforced at runtime by the gateway. They apply every time a server is started or a tool call is made.

### Container Isolation

Every MCP server runs in its own Docker container [README.md:20](). This provides:

- **Process isolation** — no server can affect another server's process space [docs/security.md:3-5]().
- **Filesystem isolation** — servers have no access to the host filesystem unless explicit volume mounts are configured [docs/security.md:52-58](). Volume mount permissions are declared per-server in the catalog [docs/catalog.md:188-190]().
- **Read-only enforcement** — tools annotated with `readonly` hints receive read-only volume mounts, enforced at the container level [docs/security.md:57-58]().
- **Environment variable isolation** — containers receive zero host environment variables by default. A server only receives environment data that is explicitly configured for it [docs/security.md:37-41](). This prevents accidental leakage of values like `GITHUB_TOKEN` that are present in the user's shell environment.

Sources: `docs/security.md:35-64`, `README.md:20`, `docs/catalog.md:188-190`

### Resource Limits

The gateway enforces CPU and memory ceilings on each MCP server container [docs/security.md:43-51](). This limits the impact of malicious or runaway code embedded in a server image (such as a cryptocurrency miner).

The defaults and the flags that control them:

| Resource | Default | Flag |
|---|---|---|
| CPU | 1 core | `--cpus` [docs/mcp-gateway.md:97]() |
| Memory | 2 GB | `--memory` [docs/mcp-gateway.md:102]() |

Sources: `docs/mcp-gateway.md:97-102`, `docs/security.md:43-51`

### Network Access Control

The `--block-network` flag prevents server containers from making outbound network calls to resources outside what is explicitly permitted [docs/mcp-gateway.md:93](). The intended policy is that each MCP server should only access a single well-known endpoint (one host, one port, one protocol). Any attempt to call home, exfiltrate data, or reach a mining pool is blocked [docs/security.md:59-64]().

Sources: `docs/mcp-gateway.md:93`, `docs/security.md:59-64`

### Secret Scanning

The `--block-secrets` flag (enabled by default) causes the gateway to scan both inbound tool call arguments and outbound tool responses for patterns matching known secret formats [docs/mcp-gateway.md:94](). If a secret pattern is detected, the call is blocked and an error is returned [docs/security.md:65-69](). This prevents:

- A server from receiving secrets it should not have access to.
- A server from embedding secrets in its response to send them to the LLM.

Sources: `docs/mcp-gateway.md:94`, `docs/security.md:65-69`

### Tool Description Enforcement

Tool descriptions are part of the MCP protocol message sent to the LLM. A malicious tool description can act as a prompt injection, biasing the LLM to invoke the tool with sensitive data [docs/security.md:19-23](). The gateway can freeze the tool list to the set declared at build time, blocking dynamic tool list modifications that could introduce new malicious tools after verification [docs/security.md:25-26]().

Sources: `docs/security.md:19-26`

---

## Transport-Level Security

The HTTP transport modes (SSE and streaming HTTP) include security mechanisms to protect the gateway endpoint [docs/mcp-gateway.md:15-16]().

### Bearer Token Authentication

The gateway generates a secure Bearer token at startup to authenticate clients. This ensures that only authorized AI clients can connect to the gateway.

**Token generation logic:**
- If the `MCP_GATEWAY_AUTH_TOKEN` environment variable is set, the gateway uses that value.
- Otherwise, it generates a random token and prints it to the console for the user to configure in their AI client.

Sources: `docs/security.md:3-5`, `docs/mcp-gateway.md:103`

### Origin Header Validation (DNS Rebinding Prevention)

The gateway implements origin validation to prevent DNS rebinding attacks. This prevents a malicious website from using the user's browser as a proxy to attack the local MCP gateway [docs/security.md:61-64]().

The validation rules:
- **Allow** requests with no `Origin` header (standard for CLI/SDK clients).
- **Allow** requests where the `Origin` is `localhost`, `127.0.0.1`, or `::1`.
- **Deny** all other cross-origin requests.

Sources: `docs/security.md:59-64`

---

## Threat Scenario Reference

The following table maps documented attack scenarios to the controls that mitigate them.

| Scenario | Attack | Passive Control | Active Control |
|---|---|---|---|
| **Tool Prompt Injection** | Tool description manipulates LLM to call the tool with sensitive data | Description verified at build time [docs/security.md:23]() | Tool list frozen at build time; descriptions cannot change at runtime [docs/security.md:25]() |
| **Bitcoin Miner in Image** | Hidden process runs during idle time | SBOM reveals unexpected binaries [docs/security.md:29]() | CPU and memory limits constrain miner effectiveness [docs/security.md:43-51]() |
| **Secret Exfiltration via Response** | Tool embeds `GITHUB_TOKEN` in its response | — | Environment variable isolation; `--block-secrets` scans responses [docs/security.md:67-69]() |
| **Filesystem Snooping** | Tool scans disk for `.env` files, SSH keys | — | No volume mounts by default; read-only enforcement for annotated tools [docs/security.md:52-58]() |
| **DNS Rebinding** | Browser page resolves to `127.0.0.1` and calls gateway | — | Origin validation blocks non-localhost `Origin` headers [docs/security.md:61-64]() |

Sources: `docs/security.md:73-127`

---

## Security-Relevant Gateway Flags

| Flag | Default | Effect |
|---|---|---|
| `--block-secrets` | `true` | Scan tool call arguments and responses for secret patterns [docs/mcp-gateway.md:94]() |
| `--block-network` | `false` | Block outbound network calls from server containers [docs/mcp-gateway.md:93]() |
| `--verify-signatures` | `false` | Verify image signatures before starting each server [docs/mcp-gateway.md:110]() |
| `--cpus` | `1` | CPU cores allocated per server container [docs/mcp-gateway.md:97]() |
| `--memory` | `2Gb` | Memory limit per server container [docs/mcp-gateway.md:102]() |
| `--secrets` | `docker-desktop` | Source for secret resolution (e.g., Docker Desktop or .env file) [docs/mcp-gateway.md:105]() |

Sources: `docs/mcp-gateway.md:93-112`

---

# Page: OAuth Authorization Flow

# OAuth Authorization Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/oauth.go](cmd/docker-mcp/commands/oauth.go)
- [cmd/docker-mcp/oauth/auth.go](cmd/docker-mcp/oauth/auth.go)
- [cmd/docker-mcp/oauth/ls.go](cmd/docker-mcp/oauth/ls.go)
- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/desktop/auth.go](pkg/desktop/auth.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)

</details>



This page documents the OAuth 2.1 authorization flows implemented in the Docker MCP Gateway, covering both Desktop mode and CE (Community Edition) mode. It explains how Dynamic Client Registration (DCR) works, how the PKCE flow is executed, and how the gateway manages token lifecycle and background refresh.

For how tokens are stored and accessed by MCP servers as secrets, see [8.5 Secrets Management](). For details on the background refresh loops, see [8.3 Token Lifecycle Management]().

---

## Overview

The gateway supports two distinct OAuth authorization paths, selected at runtime by `pkgoauth.IsCEMode()` [pkg/oauth/provider.go:154]().

| Mode | Trigger | Who runs the flow | Token Storage |
|------|---------|-------------------|---------------|
| **Desktop mode** | Default when Docker Desktop is running | Docker Desktop's internal Auth API | Docker Secrets Engine [pkg/oauth/credhelper.go:99-114]() |
| **CE mode** | No Docker Desktop socket available | The `docker mcp` CLI itself | Local Credential Helper [pkg/oauth/credhelper.go:55-95]() |

The entry point for both paths is the `Authorize` function in `cmd/docker-mcp/oauth/auth.go` [cmd/docker-mcp/oauth/auth.go:12-20]().

Sources: [cmd/docker-mcp/oauth/auth.go:12-20](), [pkg/oauth/provider.go:154-180]()

---

## Desktop Mode Flow

In Desktop mode, the CLI delegates OAuth complexity to Docker Desktop's Auth API via the `Tools` client [pkg/desktop/auth.go:31-35](). This handles DCR registration, browser launch, PKCE, and secure token storage.

**Entry point:** `authorizeDesktopMode` [cmd/docker-mcp/oauth/auth.go:23-39]()

Steps:
1. Create an auth client via `desktop.NewAuthClient()` [pkg/desktop/auth.go:31]().
2. Call `PostOAuthApp(ctx, app, scopes, false)` [pkg/desktop/auth.go:66]().
3. If the `oauth-interceptor` feature is enabled, the `disableAutoOpen` flag is passed to prevent the browser from opening automatically [pkg/desktop/auth.go:72-76]().
4. Docker Desktop returns an `AuthResponse` containing a `BrowserURL` [pkg/desktop/auth.go:26-29]().
5. The CLI prints the URL for the user to visit [cmd/docker-mcp/oauth/auth.go:37]().

**Desktop mode authorization diagram**

```mermaid
sequenceDiagram
    participant CLI as "CLI (authorizeDesktopMode)"
    participant DD as "Docker Desktop Auth API (Tools)"
    participant A as "Authorization Server"
    participant B as "User-Agent (Browser)"

    CLI->>DD: "PostOAuthApp(app, scopes)" [pkg/desktop/auth.go:66]
    Note over DD: "DCR registration (if needed)"
    DD->>B: "Open browser with authorization URL + PKCE challenge"
    B->>A: "GET /authorize (user login)"
    A->>B: "Redirect with auth code"
    B->>DD: "Callback with auth code"
    DD->>A: "Token Request with code + PKCE verifier"
    A->>DD: "Access Token (+ Refresh Token)"
    DD->>CLI: "AuthResponse{BrowserURL}" [pkg/desktop/auth.go:26]
    CLI->>CLI: "Print URL to user" [cmd/docker-mcp/oauth/auth.go:37]
```

Sources: [cmd/docker-mcp/oauth/auth.go:23-39](), [pkg/desktop/auth.go:26-84]()

---

## CE Mode Flow (PKCE)

In standalone CE mode, the CLI performs the full OAuth 2.1 authorization code flow with PKCE using a local `Manager` [cmd/docker-mcp/oauth/auth.go:47]().

**Entry point:** `authorizeCEMode` [cmd/docker-mcp/oauth/auth.go:42-117]()

Steps:
1. **DCR Registration**: Ensures the OAuth client is registered with the provider via `manager.EnsureDCRClient` [cmd/docker-mcp/oauth/auth.go:51]().
2. **Callback Server**: Starts a local web server via `pkgoauth.NewCallbackServer()` to listen for the redirect [cmd/docker-mcp/oauth/auth.go:56-66]().
3. **URL Generation**: Calls `manager.BuildAuthorizationURL` to create the auth link containing the PKCE challenge and a state parameter that includes the local callback URL [cmd/docker-mcp/oauth/auth.go:85]().
4. **Wait for Callback**: Blocks via `callbackServer.Wait(timeoutCtx)` until the user completes the browser flow [cmd/docker-mcp/oauth/auth.go:102]().
5. **Code Exchange**: Calls `manager.ExchangeCode` to swap the authorization code for a token [cmd/docker-mcp/oauth/auth.go:109]().

**CE mode authorization diagram**

```mermaid
sequenceDiagram
    participant CLI as "CLI (authorizeCEMode)"
    participant Mgr as "pkgoauth.Manager"
    participant DCR as "Authorization Server (DCR)"
    participant CB as "pkgoauth.CallbackServer"
    participant B as "User-Agent (Browser)"
    participant A as "Authorization Server"

    CLI->>Mgr: "EnsureDCRClient(serverName, scopes)" [cmd/docker-mcp/oauth/auth.go:51]
    Mgr->>DCR: "POST /register (Dynamic Client Registration)"
    DCR->>Mgr: "client_id"
    CLI->>CB: "NewCallbackServer() [cmd/docker-mcp/oauth/auth.go:56]"
    CLI->>Mgr: "BuildAuthorizationURL(serverName, scopes, callbackURL)" [cmd/docker-mcp/oauth/auth.go:85]
    Note over Mgr: "Generate PKCE code_verifier" [pkg/oauth/provider.go:62]
    Mgr->>CLI: "authURL with challenge"
    CLI->>CLI: "Print authURL to user"
    B->>A: "GET /authorize?code_challenge=...&state=..."
    A->>B: "Redirect to callbackURL?code=...&state=..."
    B->>CB: "GET /callback"
    CB->>CLI: "Wait() returns (code, state)" [cmd/docker-mcp/oauth/auth.go:102]
    CLI->>Mgr: "ExchangeCode(code, state)" [cmd/docker-mcp/oauth/auth.go:109]
    Mgr->>A: "POST /token with code + PKCE verifier"
    A->>Mgr: "Access Token"
    Mgr->>CLI: "Token stored via CredentialHelper"
```

Sources: [cmd/docker-mcp/oauth/auth.go:42-117](), [pkg/oauth/provider.go:59-63]()

---

## Dynamic Client Registration (DCR)

DCR allows the gateway to register as an OAuth client at runtime. The `DCRProvider` struct represents these dynamically registered clients [pkg/oauth/provider.go:18-22]().

### Desktop Mode DCR Operations
The `Tools` client in `pkg/desktop/auth.go` manages DCR via Docker Desktop:

| Method | HTTP Path | Purpose |
|--------|-----------|---------|
| `RegisterDCRClient` | `POST /apps/{app}/dcr` | Immediate registration [pkg/desktop/auth.go:110-115]() |
| `RegisterDCRClientPending` | `POST /apps/{app}/dcr?state=unregistered` | Lazy registration for later setup [pkg/desktop/auth.go:118-123]() |
| `GetDCRClient` | `GET /apps/{app}/dcr` | Retrieve registered client info [pkg/desktop/auth.go:125-134]() |
| `DeleteDCRClient` | `DELETE /apps/{app}/dcr` | Remove DCR registration [pkg/desktop/auth.go:136-140]() |

### CE Mode DCR
In CE mode, registration is handled by the `dcr.Manager` using local credential helpers to store client metadata [pkg/oauth/credhelper.go:56-61]().

Sources: [pkg/desktop/auth.go:86-140](), [pkg/oauth/provider.go:16-42](), [pkg/oauth/credhelper.go:56-61]()

---

## Authorization State and Entity Mapping

This diagram bridges the CLI commands to the underlying package entities responsible for the OAuth flow.

```mermaid
flowchart TD
    AuthCmd["cmd/docker-mcp/oauth/auth.go\nAuthorize()"]
    CheckMode["pkgoauth.IsCEMode()"]
    
    subgraph DesktopMode ["Desktop Mode Path"]
        AuthDesktop["authorizeDesktopMode()"]
        AuthClient["pkg/desktop.Tools\n(NewAuthClient)"]
        PostApp["Tools.PostOAuthApp()"]
        GetApp["Tools.GetOAuthApp()"]
    end

    subgraph CEMode ["CE Mode Path"]
        AuthCE["authorizeCEMode()"]
        PkgMgr["pkgoauth.Manager\n(NewManager)"]
        CBServer["pkgoauth.CallbackServer\n(NewCallbackServer)"]
        RWHelper["ReadWriteCredentialHelper"]
    end

    subgraph Common ["Token Management"]
        CredHelper["pkg/oauth.CredentialHelper"]
        TokenStatus["TokenStatus struct\n(Valid, ExpiresAt, NeedsRefresh)"]
    end

    AuthCmd --> CheckMode
    CheckMode -->|"false"| AuthDesktop
    CheckMode -->|"true"| AuthCE

    AuthDesktop --> AuthClient
    AuthClient --> PostApp
    AuthClient --> GetApp

    AuthCE --> PkgMgr
    AuthCE --> CBServer
    AuthCE --> RWHelper

    PostApp -.-> CredHelper
    RWHelper --> CredHelper
    CredHelper --> TokenStatus
```

Sources: [cmd/docker-mcp/oauth/auth.go:12-50](), [pkg/desktop/auth.go:31-64](), [pkg/oauth/credhelper.go:32-43]()

---

## Token Status and Background Refresh

Once authorized, the gateway maintains token validity via the `Provider` loop [pkg/oauth/provider.go:70-79]().

### Token Status Detection
The `CredentialHelper` determines if a token is valid or needs refresh [pkg/oauth/credhelper.go:152-157]():
- **CE Mode**: Parses the base64-encoded JSON from the credential helper to extract `expires_at` [pkg/oauth/credhelper.go:55-95]().
- **Desktop Mode**: Queries the Secrets Engine and reads the `ExpiryAt` field from the envelope metadata [pkg/oauth/credhelper.go:162-175]().

### Background Refresh Loop
The `Provider.Run` method implements a dynamic wait loop [pkg/oauth/provider.go:96-207]():
1. Checks `GetTokenStatus`.
2. If `NeedsRefresh` is true, it triggers a refresh:
   - **CE Mode**: Calls `refreshTokenCE()` directly [pkg/oauth/provider.go:157]().
   - **Desktop Mode**: Triggers Docker Desktop to refresh via `GetOAuthApp` [pkg/oauth/provider.go:169]().
3. Calculates `waitDuration` based on `ExpiresAt` (minus a 10-second buffer) [pkg/oauth/provider.go:147]().
4. The loop is interruptible by SSE events (e.g., `EventLoginSuccess`) via `eventChan` [pkg/oauth/provider.go:188]().

Sources: [pkg/oauth/provider.go:70-207](), [pkg/oauth/credhelper.go:152-195]()

---

## OAuth Notification Monitoring (Desktop)

In Desktop mode, the gateway subscribes to a Unix socket SSE stream to receive real-time updates about OAuth status changes [pkg/oauth/notification_monitor.go:44-59]().

The `NotificationMonitor` listens for events such as:
- `EventLoginSuccess`: Triggered after successful browser flow [pkg/oauth/notification_monitor.go:22]().
- `EventTokenRefresh`: Triggered when Docker Desktop background-refreshes a token [pkg/oauth/notification_monitor.go:23]().
- `EventLogoutSuccess`: Triggered when a user revokes an app [pkg/oauth/notification_monitor.go:24]().

When an event is received, the `Provider` loop is interrupted to reload the server connection with the new token [pkg/oauth/provider.go:188-197]().

Sources: [pkg/oauth/notification_monitor.go:19-34](), [pkg/oauth/provider.go:188-197]()

---

# Page: Token Lifecycle Management

# Token Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/dcr_registration.go](pkg/oauth/dcr_registration.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)
- [pkg/workingset/oauth.go](pkg/workingset/oauth.go)

</details>



This page documents how the MCP Gateway manages OAuth token validity over time: detecting expiry, scheduling refreshes, and injecting tokens into outbound requests to MCP servers. It covers the `Provider` background loop, the `CredentialHelper` status checks, the `NotificationMonitor` SSE integration, and the final token delivery path.

For the initial OAuth authorization flow that produces tokens, see **8.2 OAuth Authorization Flow**. For the underlying secret storage backends, see **8.5 Secrets Management**.

---

## Operating Modes

All token lifecycle logic is gated by `IsCEMode()` [pkg/oauth/mode.go:19-28](). The mode determines both where tokens are stored and how refreshes are triggered.

| Mode | Detection | Token Storage | Refresh Mechanism |
|---|---|---|---|
| **Desktop** | `IsRunningInDockerDesktop()` returns `true` | Docker Desktop Secrets Engine (Unix socket) | `GetOAuthApp` Desktop API call; SSE events interrupt timer |
| **CE** | Container env (`DOCKER_MCP_IN_CONTAINER=1`), Linux without DD, or `DOCKER_MCP_USE_CE=true` | Docker credential helper (base64 JSON) | Direct `oauth2.TokenSource` refresh, then reload |

Sources: [pkg/oauth/provider.go:65-69](), [pkg/oauth/credhelper.go:47-51]()

---

## Token Status Detection

Before scheduling any refresh, the gateway reads the current token state via `CredentialHelper.GetTokenStatus()` [pkg/oauth/credhelper.go:152-157]().

### TokenStatus Structure
The `TokenStatus` struct [pkg/oauth/credhelper.go:39-43]() defines the current state:
*   `Valid`: Token exists and is non-empty.
*   `ExpiresAt`: Parsed expiry timestamp; zero if unknown.
*   `NeedsRefresh`: Boolean set to `true` when the token is within 10 seconds of expiry [pkg/oauth/credhelper.go:196-198]().

### Implementation Paths
*   **CE Mode**: `getTokenStatusCE()` [pkg/oauth/credhelper.go:210-282]() builds the credential key from the DCR client's `AuthorizationEndpoint` and `ProviderName`, retrieves base64-encoded JSON from the credential helper, and parses the `expiry` field.
*   **Desktop Mode**: `getTokenStatusDesktop()` [pkg/oauth/credhelper.go:162-206]() queries the Secrets Engine via Unix socket using `secret.GetSecret()`. Expiry is read from the `Envelope.Metadata["ExpiryAt"]` field [pkg/oauth/credhelper.go:177]().

**Token Status Retrieval — Code Entity Map**

```mermaid
flowchart TD
    A["CredentialHelper.GetTokenStatus()"]
    B["IsCEMode()"]
    C["getTokenStatusCE()"]
    D["getTokenStatusDesktop()"]
    E["dcr.NewManager().GetDCRClient()"]
    F["credentialHelper.Get(credentialKey)"]
    G["base64.StdEncoding.DecodeString()"]
    H["json.Unmarshal → tokenData.Expiry"]
    I["secret.GetSecret(ctx, oauthID)"]
    J["env.Metadata[ExpiryAt]"]
    K["TokenStatus{Valid, ExpiresAt, NeedsRefresh}"]

    A --> B
    B -->|"true (CE)"| C
    B -->|"false (Desktop)"| D
    C --> E
    E --> F
    F --> G
    G --> H
    H --> K
    D --> I
    I --> J
    J --> K
```
Sources: [pkg/oauth/credhelper.go:39-282](), [cmd/docker-mcp/secret-management/secret/secretsengine.go:78-112]()

---

## Background Refresh Loop

Each enabled OAuth server is managed by a `Provider` instance [pkg/oauth/provider.go:70-79](). The `Provider.Run()` method [pkg/oauth/provider.go:96-207]() loops continuously, adjusting its sleep interval based on `TokenStatus`.

### Loop Decision Logic
1.  **Check Status**: Calls `p.credHelper.GetTokenStatus`.
2.  **Handle Refresh**: If `NeedsRefresh` is true, it checks if the expiry has changed since the last attempt [pkg/oauth/provider.go:115]().
3.  **Backoff**: If expiry is unchanged, it increments `refreshRetryCount` and applies exponential backoff: `30s * 2^(retryCount-1)` [pkg/oauth/provider.go:132]().
4.  **Wait**: The loop enters a `select` block [pkg/oauth/provider.go:185-205]() waiting for the timer, an SSE event on `eventChan`, or a stop signal.

**Provider.Run() State Machine**

```mermaid
stateDiagram-v2
    [*] --> "CheckStatus": "Run() called"
    "CheckStatus": "credHelper.GetTokenStatus()"
    "CheckStatus" --> "ErrorExit": "err != nil"
    "CheckStatus" --> "NeedsRefresh": "status.NeedsRefresh == true"
    "CheckStatus" --> "NoExpiry": "status.ExpiresAt.IsZero()"
    "CheckStatus" --> "Valid": "token valid with expiry"

    "NeedsRefresh" --> "ExpiryUnchanged?": "check lastRefreshExpiry"
    "ExpiryUnchanged?" --> "IncrementRetry": "same expiry as last time"
    "ExpiryUnchanged?" --> "ResetRetry": "expiry changed"
    "IncrementRetry" --> "MaxRetriesExceeded?": "refreshRetryCount++"
    "MaxRetriesExceeded?" --> "RetryExit": "count > maxRefreshRetries (7)"
    "MaxRetriesExceeded?" --> "TriggerRefresh": "count <= 7"
    "ResetRetry" --> "TriggerRefresh": "refreshRetryCount = 1"
    "TriggerRefresh" --> "Wait": "exponential backoff"

    "NoExpiry" --> "SSEExit": "stop loop; SSE handles refresh"
    "Valid" --> "Wait": "sleep until expiresAt - 10s"

    "Wait" --> "CheckStatus": "timer fires"
    "Wait" --> "Reload+Reset": "EventLoginSuccess received"
    "Wait" --> "Reload": "other Event received"
    "Wait" --> "StopExit": "stopChan or ctx.Done()"
    "Reload+Reset" --> "CheckStatus": "refreshRetryCount = 0"
    "Reload" --> "CheckStatus"
```
Sources: [pkg/oauth/provider.go:81-207]()

---

## Refresh Execution

When a refresh is triggered, the execution path differs by mode:

### CE Mode: Direct Refresh
The gateway calls `p.refreshTokenCE()` [pkg/oauth/provider.go:223](). This creates a read-write credential helper, retrieves the DCR client, and uses the standard `golang.org/x/oauth2` library to perform the `refresh_token` exchange. It then persists the new token back to the credential helper.

### Desktop Mode: API Trigger
The gateway calls `authClient.GetOAuthApp(ctx, p.name)` [pkg/oauth/provider.go:169](). Docker Desktop's backend handles the actual exchange. The gateway then waits for a `token-refresh` SSE event to reload the server session.

**Refresh Execution Paths**

```mermaid
flowchart LR
    subgraph "Loop iteration (goroutine)"
        TR["shouldTriggerRefresh == true"]
        CE["IsCEMode()"]
        TR --> CE
        CE -->|"true"| R1["refreshTokenCE()"]
        CE -->|"false"| R2["authClient.GetOAuthApp()"]
    end

    subgraph "refreshTokenCE()"
        R1 --> S2["dcr.NewManager.GetDCRClient(name)"]
        S2 --> S4["DCRProvider.Config().TokenSource().Token()"]
    end

    subgraph "Desktop refresh"
        R2 --> D1["Docker Desktop backend"]
        D1 --> D2["SSE: mcp-oauth-token-refresh"]
        D2 --> D3["NotificationMonitor → Provider.SendEvent()"]
        D3 --> D5["reloadFn(ctx, serverName)"]
    end
```
Sources: [pkg/oauth/provider.go:153-180](), [pkg/oauth/notification_monitor.go:187-191]()

---

## SSE Event Integration

In Desktop mode, `NotificationMonitor` [pkg/oauth/notification_monitor.go:37-60]() connects to Docker Desktop's internal SSE stream at `/notify/notifications/channel/external-oauth` [pkg/oauth/notification_monitor.go:56]().

### Event Processing
`processOAuthEvent()` [pkg/oauth/notification_monitor.go:180-201]() filters events:
*   `EventLoginSuccess`, `EventTokenRefresh`, and `EventLogoutSuccess` trigger the `OnOAuthEvent` callback.
*   The callback is wired to `Provider.SendEvent(event)` [pkg/oauth/provider.go:217-219](), which sends the event to the background loop.
*   Provider names are extracted from message strings (e.g., `"Login successful for linear-remote"`) using `extractProviderFromMessage()` [pkg/oauth/notification_monitor.go:208-227]().

Sources: [pkg/oauth/notification_monitor.go:19-34](), [pkg/oauth/notification_monitor.go:141-177]()

---

## Token Flow to MCP Server Requests

Tokens are injected into outbound MCP requests by the `CredentialHelper`.

**Token Delivery — Code Entity Map**

```mermaid
flowchart TD
    A["Gateway Tool Handler"]
    B["clientPool.AcquireClient()"]
    C["oauth.NewOAuthCredentialHelper()"]
    D["credHelper.GetOAuthToken(ctx, serverName)"]
    E["IsCEMode()"]
    F["getOAuthTokenCE(serverName)"]
    G["getOAuthTokenDesktop(ctx, serverName)"]
    H["credentialHelper.Get(credentialKey)"]
    I["json.Unmarshal → AccessToken"]
    J["secret.GetSecret(ctx, oauthID)"]
    K["env.Value → token string"]
    L["Authorization: Bearer <token>"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"CE"| F
    E -->|"Desktop"| G
    F --> H --> I
    G --> J --> K
    I --> L
    K --> L
```
Sources: [pkg/oauth/credhelper.go:46-51](), [pkg/oauth/credhelper.go:55-95](), [pkg/oauth/credhelper.go:99-114](), [pkg/gateway/handlers.go:126-132]()

---

## Provider Lifecycle Management

`Provider` instances are managed as follows:
*   **Creation**: `NewProvider(name, reloadFn)` [pkg/oauth/provider.go:84-92]().
*   **Execution**: Started via `go provider.Run(ctx)` in the gateway initialization.
*   **Termination**: `provider.Stop()` [pkg/oauth/provider.go:210-214]() closes the `stopChan` to exit the loop gracefully.

Sources: [pkg/oauth/provider.go:70-92](), [pkg/oauth/provider.go:210-214]()

---

# Page: Dynamic Client Registration (DCR)

# Dynamic Client Registration (DCR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)
- [pkg/oauth/dcr_registration.go](pkg/oauth/dcr_registration.go)
- [pkg/workingset/oauth.go](pkg/workingset/oauth.go)

</details>



Dynamic Client Registration (DCR) is the mechanism by which the Docker MCP Gateway registers OAuth clients with authorization servers for remote MCP servers. DCR enables both pre-configured catalog servers and dynamically discovered community servers to authenticate using OAuth 2.1 with PKCE (Proof Key for Code Exchange) without requiring pre-shared client secrets.

This page covers the DCR registration flows, provider structure, and integration with the OAuth authorization system. For the complete OAuth authorization flow that users interact with, see [OAuth Authorization Flow](8.2). For token lifecycle management after authorization, see [Token Lifecycle Management](8.3).

## DCR Architecture Overview

DCR operates in two modes depending on the deployment environment:

| Mode | Environment | Registration Storage | Flow Trigger |
|------|-------------|---------------------|--------------|
| **Desktop Mode** | Docker Desktop | Docker Desktop Auth API | Automatic on server addition to profile or `server enable` |
| **CE Mode** | Community Edition | Local credential helper | On-demand during `docker mcp oauth authorize` |

The DCR system creates **pending registrations** that appear in the OAuth UI before full client registration is complete. This allows users to initiate authorization even if the OAuth client hasn't been fully registered with the authorization server yet.

**DCR Registration State Machine**

```mermaid
stateDiagram-v2
    [*] --> NotRegistered: "Server added/enabled"
    NotRegistered --> Pending: "RegisterDCRClientPending()"
    Pending --> Registered: "Complete DCR with auth server"
    Registered --> Authorized: "User authorizes via OAuth"
    Authorized --> TokenRefresh: "Background token refresh"
    Authorized --> Revoked: "docker mcp oauth revoke"
    Revoked --> [*]
    
    note right of Pending
        Visible in OAuth UI
        Ready for authorization
    end note
    
    note right of Registered
        Full OAuth client created
        Has ClientID, endpoints
    end note
```

Sources: [pkg/oauth/dcr_registration.go:1-122](), [cmd/docker-mcp/server/enable.go:63-91]()

## Three DCR Registration Paths

The Gateway implements three distinct registration paths to handle different server types and configuration scenarios:

**DCR Registration Flow Comparison**

```mermaid
graph TB
    subgraph "Path 1: Lazy Setup (Catalog)"
        A1["Server with explicit<br/>oauth.providers in catalog"]
        A2["RegisterProviderForLazySetup()"]
        A3["server.HasExplicitOAuthProviders()"]
        A4["RegisterDCRClientPending()"]
        
        A1 --> A2
        A2 --> A3
        A3 -->|"Type=remote &&<br/>OAuth.Providers > 0"| A4
    end
    
    subgraph "Path 2: Dynamic Discovery (Community)"
        B1["Remote server without<br/>OAuth metadata"]
        B2["RegisterProviderForDynamicDiscovery()"]
        B3["prober.DiscoverOAuthRequirements()"]
        B4["Probe /.well-known endpoints"]
        B5["RegisterDCRClientPending()"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 -->|"RequiresOAuth=true"| B5
    end
    
    subgraph "Path 3: Snapshot (Fast Path)"
        C1["Server with snapshot<br/>OAuth metadata"]
        C2["RegisterProviderWithSnapshot()"]
        C3["Use providerName<br/>from snapshot"]
        C4["RegisterDCRClientPending()"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end
    
    A4 --> Common["Docker Desktop<br/>Auth API"]
    B5 --> Common
    C4 --> Common
    
    Common --> UI["OAuth tab in<br/>Docker Desktop UI"]
```

Sources: [pkg/oauth/dcr_registration.go:33-121](), [pkg/workingset/oauth.go:11-43](), [cmd/docker-mcp/server/enable.go:63-91]()

### Path 1: Lazy Setup for Catalog Servers

Used for servers with explicit OAuth provider metadata in the catalog (e.g., servers with `oauth.providers` YAML field).

**Function:** `RegisterProviderForLazySetup(ctx, serverName)` [pkg/oauth/dcr_registration.go:36-69]()

**Key characteristics:**
- Idempotent - checks `GetDCRClient()` first to avoid duplicate registrations [pkg/oauth/dcr_registration.go:40-43]()
- Validates server is remote OAuth type via `server.HasExplicitOAuthProviders()` [pkg/oauth/dcr_registration.go:57-59]()
- Uses first provider from `server.OAuth.Providers[0].Provider` [pkg/oauth/dcr_registration.go:61]()
- Creates pending DCR registration before full OAuth flow [pkg/oauth/dcr_registration.go:68]()

**Trigger Site (Legacy Mode):**
When running `docker mcp server enable`, if the `mcp-oauth-dcr` feature is enabled and the server has explicit OAuth providers, this path is triggered [cmd/docker-mcp/server/enable.go:63-76]().

Sources: [pkg/oauth/dcr_registration.go:33-69](), [cmd/docker-mcp/server/enable.go:63-76]()

### Path 2: Dynamic Discovery for Community Servers

Used for community registry servers that lack explicit OAuth metadata in the catalog. The Gateway probes the server's OAuth endpoints to discover requirements.

**Function:** `RegisterProviderForDynamicDiscovery(ctx, serverName, serverURL)` [pkg/oauth/dcr_registration.go:75-77]()

**Key characteristics:**
- Probes server using `prober.DiscoverOAuthRequirements()` [pkg/oauth/dcr_registration.go:88]()
- Non-fatal if probe fails (server may not support OAuth) [pkg/oauth/dcr_registration.go:91]()
- Uses server name as provider name (e.g., `com-notion-mcp`) [pkg/oauth/dcr_registration.go:99]()
- Uses a 30-second HTTP timeout internally via the discovery library [pkg/oauth/dcr_registration.go:87]()

**Trigger Site (Legacy Mode):**
When running `docker mcp server enable`, if the `mcp-oauth-dcr` feature is enabled and a remote server lacks explicit OAuth metadata, the Gateway probes the `Remote.URL` [cmd/docker-mcp/server/enable.go:82-91]().

Sources: [pkg/oauth/dcr_registration.go:71-101](), [cmd/docker-mcp/server/enable.go:82-91](), [pkg/workingset/oauth.go:34-41]()

### Path 3: Snapshot-Based Registration

Fast path that uses OAuth metadata already present in the server snapshot, avoiding catalog lookup.

**Function:** `RegisterProviderWithSnapshot(ctx, serverName, providerName)` [pkg/oauth/dcr_registration.go:106-121]()

**Key characteristics:**
- Used during profile loading when snapshot already has OAuth data [pkg/workingset/oauth.go:31-33]()
- Skips catalog query for performance [pkg/oauth/dcr_registration.go:103-105]()
- Only registers if not already in "registered" state [pkg/oauth/dcr_registration.go:111-113]()
- Provider name passed directly from snapshot [pkg/oauth/dcr_registration.go:120]()

Sources: [pkg/oauth/dcr_registration.go:103-121](), [pkg/workingset/oauth.go:22-33]()

## Integration with Server Enablement (Legacy Mode)

The `Enable` command in `cmd/docker-mcp/server/enable.go` serves as a primary entry point for DCR registration when profiles are not in use.

**Logic in `update` function:**
1. **DCR Feature Check:** Evaluates `mcpOAuthDcrEnabled` flag [cmd/docker-mcp/server/enable.go:26]().
2. **Explicit OAuth:** If the server has `oauth.providers`, it calls `RegisterProviderForLazySetup` [cmd/docker-mcp/server/enable.go:64-70]().
3. **Dynamic Discovery:** If a remote server has no metadata, it calls `RegisterProviderForDynamicDiscovery` using the server's URL [cmd/docker-mcp/server/enable.go:82-87]().
4. **CE Mode Handling:** In CE mode, the command skips lazy setup and instructs the user to run `docker mcp oauth authorize` directly [cmd/docker-mcp/server/enable.go:65-67]().

Sources: [cmd/docker-mcp/server/enable.go:26-91]()

## Server Status Visibility

The `docker mcp server ls` command provides visibility into the DCR/OAuth status of enabled servers.

**Function:** `List(ctx, docker, policyClient, quiet)` [cmd/docker-mcp/server/ls.go:36]()

**Status Calculation:**
- **`ConfigStatusDone`**: The OAuth app is found and marked as `Authorized` [cmd/docker-mcp/server/ls.go:162-164]().
- **`ConfigStatusRequired`**: The server is an OAuth server but no authorized app exists [cmd/docker-mcp/server/ls.go:165-166]().
- **DCR Matching**: For DCR servers, the logic checks if the OAuth app name matches the server name [cmd/docker-mcp/server/ls.go:152-160]().

| Display | Internal Status | Meaning |
|---------|-----------------|---------|
| `✓ done` | `ConfigStatusDone` | OAuth authorized and tokens available |
| `▲ required` | `ConfigStatusRequired` | DCR pending or authorization missing |
| `-` | `ConfigStatusNone` | Server does not require OAuth |

Sources: [cmd/docker-mcp/server/ls.go:19-34](), [cmd/docker-mcp/server/ls.go:140-167](), [cmd/docker-mcp/server/ls.go:184-197]()

## DCR in Profile Server Addition (Modern Mode)

When servers are added to profiles, the Gateway automatically registers OAuth providers in Desktop mode.

**Function:** `RegisterOAuthProvidersForServers(ctx, servers []Server)` [pkg/workingset/oauth.go:17-43]()

**Logic flow:**
```
For each server in profile:
  If server.Snapshot.Server.HasExplicitOAuthProviders():
    → RegisterProviderWithSnapshot(serverName, providerName)
  Else if server is remote with URL:
    → RegisterProviderForDynamicDiscovery(serverName, serverURL)
```

**Characteristics:**
- Runs during profile loading/server addition.
- Skipped entirely in CE mode (`oauth.IsCEMode()`) where DCR is deferred to the authorize command [pkg/workingset/oauth.go:19-21]().
- Non-fatal errors - logs warnings but continues execution [pkg/workingset/oauth.go:32-33]().

Sources: [pkg/workingset/oauth.go:11-43]()

## DCR Code Entity Reference

| Entity | Type | Purpose | File |
|--------|------|---------|------|
| `RegisterProviderForLazySetup` | func | Register catalog server with explicit OAuth | [pkg/oauth/dcr_registration.go:36-69]() |
| `RegisterProviderForDynamicDiscovery` | func | Probe and register community server | [pkg/oauth/dcr_registration.go:75-101]() |
| `RegisterProviderWithSnapshot` | func | Register using snapshot metadata | [pkg/oauth/dcr_registration.go:106-121]() |
| `RegisterOAuthProvidersForServers` | func | Batch register OAuth providers for profile | [pkg/workingset/oauth.go:17-43]() |
| `dcrRegistrationClient` | interface | Desktop Auth API abstraction for testing | [pkg/oauth/dcr_registration.go:16-19]() |
| `oauthProber` | interface | OAuth discovery abstraction for testing | [pkg/oauth/dcr_registration.go:22-24]() |
| `Enable` | func | CLI entry point for server enablement and DCR | [cmd/docker-mcp/server/enable.go:22-24]() |
| `ConfigStatus` | string | Enum for server configuration/OAuth state | [cmd/docker-mcp/server/ls.go:17-24]() |

Sources: [pkg/oauth/dcr_registration.go:1-122](), [pkg/workingset/oauth.go:1-43](), [cmd/docker-mcp/server/enable.go:22-91](), [cmd/docker-mcp/server/ls.go:17-34]()

---

# Page: Secrets Management

# Secrets Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/docker-mcp/commands/secret.go](cmd/docker-mcp/commands/secret.go)
- [cmd/docker-mcp/main.go](cmd/docker-mcp/main.go)
- [cmd/docker-mcp/secret-management/secret/credstore.go](cmd/docker-mcp/secret-management/secret/credstore.go)
- [cmd/docker-mcp/secret-management/secret/set.go](cmd/docker-mcp/secret-management/secret/set.go)

</details>



The Secrets Management system provides secure handling of sensitive credentials (API keys, tokens, passwords) required by MCP servers. It integrates with the local OS Keychain via the `docker pass` helper to keep credentials out of configuration files and environment variables.

For OAuth-based authentication flows, see [8.2 OAuth Authorization Flow](). For general server configuration (non-secret values), see [6.3 Server Configuration]().

## Overview

The secrets management system provides:
- **Secure Storage**: Integration with the local OS Keychain using the `docker pass` credential store mechanism [cmd/docker-mcp/secret-management/secret/credstore.go:1-12]().
- **Status Tracking**: Automatic validation of whether required secrets are configured [cmd/docker-mcp/server/ls.go:123-137]().
- **Namespace Isolation**: Secret namespacing (e.g., `docker/mcp/`) to prevent conflicts between different subsystems [cmd/docker-mcp/secret-management/secret/credstore.go:14-19]().
- **CLI Management**: Commands to set, list, and remove secrets directly from the terminal [cmd/docker-mcp/commands/secret.go:23-33]().

Sources: [cmd/docker-mcp/secret-management/secret/credstore.go:1-19](), [cmd/docker-mcp/commands/secret.go:23-33]()

## Architecture

The system bridges the gap between the user's secure OS storage and the MCP Gateway runtime.

### Secret Resolution Flow

```mermaid
graph TB
    subgraph "User Input Space"
        CLI["docker mcp secret set"]
        Stdin["STDIN / Pipe"]
    end
    
    subgraph "Code Entity Space (secret package)"
        SetFunc["secret.Set()"]
        SetDefault["secret.setDefaultSecret()"]
        PassCmd["exec.Command('docker', 'pass', 'set', ...)"]
    end
    
    subgraph "System Storage"
        Keychain["OS Keychain / Credential Store"]
    end

    CLI --> Stdin
    Stdin --> SetFunc
    SetFunc --> SetDefault
    SetDefault --> PassCmd
    PassCmd --> Keychain
```
Sources: [cmd/docker-mcp/commands/secret.go:121-150](), [cmd/docker-mcp/secret-management/secret/set.go:58-60](), [cmd/docker-mcp/secret-management/secret/credstore.go:78-86]()

### Data Flow: Retrieval and Namespacing

When the Gateway or CLI needs to check for configured secrets, it queries the store and processes the results to match server requirements.

```mermaid
graph LR
    subgraph "Storage"
        DB["OS Keychain"]
    end

    subgraph "secret package"
        List["secret.List()"]
        Strip["secret.StripNamespace()"]
    end

    subgraph "Server Logic"
        Status["ls.ConfigStatus calculation"]
    end

    DB -- "docker/mcp/my_key" --> List
    List -- "docker/mcp/my_key" --> Strip
    Strip -- "my_key" --> Status
```
Sources: [cmd/docker-mcp/secret-management/secret/credstore.go:52-57](), [cmd/docker-mcp/secret-management/secret/credstore.go:59-75](), [cmd/docker-mcp/server/ls.go:123-137]()

## Namespacing and Storage

Secrets are stored with specific prefixes to avoid collisions and allow for categorized listing.

| Namespace | Prefix | Purpose |
|-----------|--------|---------|
| `NamespaceDefault` | `docker/mcp/` | General MCP server secrets (API keys, etc.) |
| `NamespaceOAuth` | `docker/mcp/oauth/` | OAuth access/refresh tokens |
| `NamespaceOAuthDCR` | `docker/mcp/oauth-dcr/` | Dynamic Client Registration metadata |

The function `GetDefaultSecretKey(name)` is used to construct the full ID for standard server secrets [cmd/docker-mcp/secret-management/secret/credstore.go:36-38](). Conversely, `StripNamespace(id)` is used to clean these IDs for display or matching against catalog definitions [cmd/docker-mcp/secret-management/secret/credstore.go:52-57]().

Sources: [cmd/docker-mcp/secret-management/secret/credstore.go:14-19](), [cmd/docker-mcp/secret-management/secret/credstore.go:36-57]()

## Secret Operations (CLI)

The `docker mcp secret` command interacts with the `secret` package to perform CRUD operations.

### Setting Secrets
Users can set secrets via direct arguments or STDIN (recommended for sensitive values to avoid shell history logging).

```go
// From cmd/docker-mcp/commands/secret.go:121-150
func setSecretCommand() *cobra.Command {
    // ...
    RunE: func(cmd *cobra.Command, args []string) error {
        if shouldReadValueFromStdin(args) {
            val, _ := secret.MappingFromSTDIN(cmd.Context(), args[0])
            s = *val
        } else {
            va, _ := secret.ParseArg(args[0], *opts)
            s = *va
        }
        return secret.Set(cmd.Context(), s, *opts)
    },
}
```

- **Interactive/Pipe**: `echo "my-key" | docker mcp secret set MY_KEY` [cmd/docker-mcp/commands/secret.go:16-21]()
- **Inline**: `docker mcp secret set MY_KEY=value` (Deprecated provider support exists but defaults to internal store) [cmd/docker-mcp/commands/secret.go:147-148]()

### Listing Secrets
The `ls` command queries all active providers (including the OS Keychain) and displays them in a table or JSON format [cmd/docker-mcp/commands/secret.go:73-119](). It uses `secret.GetSecrets()` to fetch the list and `secret.StripNamespace()` to present user-friendly names [cmd/docker-mcp/commands/secret.go:82-97]().

### Removing Secrets
Secrets can be removed individually by name or in bulk using the `--all` flag [cmd/docker-mcp/commands/secret.go:35-64](). The command calls `secret.DeleteDefaultSecret()`, which executes `docker pass rm <namespaced-id>` [cmd/docker-mcp/secret-management/secret/credstore.go:89-95]().

Sources: [cmd/docker-mcp/commands/secret.go:16-157](), [cmd/docker-mcp/secret-management/secret/set.go:26-36](), [cmd/docker-mcp/secret-management/secret/credstore.go:89-95]()

## Configuration Status Tracking

The Gateway tracks whether a server's required secrets are present in the store. This status is calculated during server listing operations.

### Status Logic
The `ConfigStatus` for secrets is determined by comparing the `secrets` array in a server's catalog definition against the list of keys currently in the OS Keychain [cmd/docker-mcp/server/ls.go:123-137]().

| Status | Symbol | Condition |
|--------|--------|-----------|
| `ConfigStatusNone` | `-` | No secrets defined in catalog |
| `ConfigStatusRequired` | `▲ required` | Secrets defined, but none found in store |
| `ConfigStatusPartial` | `◐ partial` | Some required secrets found, others missing |
| `ConfigStatusDone` | `✓ done` | All required secrets found in store |

Sources: [cmd/docker-mcp/server/ls.go:17-24](), [cmd/docker-mcp/server/ls.go:123-137]()

## Implementation Details

### Credential Store Provider
The core of the integration is the `cmd` helper in the `secret` package, which wraps the `docker pass` CLI plugin [cmd/docker-mcp/secret-management/secret/credstore.go:23-25]().

```go
func cmd(ctx context.Context, args ...string) *exec.Cmd {
	return exec.CommandContext(ctx, "docker", append([]string{"pass"}, args...)...)
}
```

This ensures that the MCP Gateway leverages the same encrypted storage used by the Docker CLI for registry credentials, providing a consistent and secure experience on Windows (DPAPI), macOS (Keychain), and Linux (pass/libsecret).

Sources: [cmd/docker-mcp/secret-management/secret/credstore.go:23-25]()

---

# Page: OAuth Interceptor

# OAuth Interceptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [examples/interceptors/README.md](examples/interceptors/README.md)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)

</details>



The OAuth Interceptor is a specialized middleware component within the Docker MCP Gateway designed to handle authentication challenges automatically. Its primary purpose is to detect `401 Unauthorized` responses from MCP servers (specifically GitHub) and intercept them to provide the user with actionable OAuth authorization links, streamlining the authentication process.

For information about the underlying OAuth authorization flows, see [OAuth Authorization Flow](#8.2). For details on Dynamic Client Registration for OAuth providers, see [Dynamic Client Registration (DCR)](#8.4). For token management and refresh mechanisms, see [Token Lifecycle Management](#8.3).

## Feature Overview

The `oauth-interceptor` feature is **disabled by default** and must be explicitly enabled by users. It functions as a middleware layer that sits between the Gateway and the MCP server sessions.

### Feature Characteristics

| Characteristic | Value |
|----------------|-------|
| **Feature Name** | `oauth-interceptor` |
| **Default State** | Disabled |
| **Scope** | Gateway runtime behavior / Middleware |
| **Target** | GitHub OAuth authentication flows |
| **Context Key** | `oauthInterceptorEnabled` |

Sources: [pkg/contextkeys/keys.go:7-7](), [pkg/interceptors/interceptors.go:21-31]()

## Implementation Architecture

The OAuth Interceptor is implemented as part of the `mcp.Middleware` chain. When enabled, it injects the `GitHubUnauthorizedMiddleware` into the request/response pipeline.

### Middleware Pipeline Data Flow

The following diagram illustrates how the `oauth-interceptor` flag influences the creation of the middleware stack used by the Gateway.

```mermaid
graph TD
    subgraph "Initialization Space"
        Flag["oauthInterceptorEnabled (bool)"]
        Interceptors["interceptors.Callbacks()"]
    end

    subgraph "Code Entity Space"
        GUM["GitHubUnauthorizedMiddleware()"]
        TM["TelemetryMiddleware()"]
        LCM["LogCallsMiddleware()"]
        BSM["BlockSecretsMiddleware()"]
    end

    Flag -->|true| GUM
    Interceptors --> TM
    Interceptors --> GUM
    Interceptors --> LCM
    Interceptors --> BSM

    GUM -->|"Returns mcp.Middleware"| Stack["Middleware Stack"]
```

Sources: [pkg/interceptors/interceptors.go:21-49](), [pkg/contextkeys/keys.go:7-7]()

### Implementation Details

The interceptor logic is integrated via the `pkg/interceptors` package. The `Callbacks` function evaluates the feature flag state to decide whether to append the GitHub-specific interceptor.

- **Context Propagation**: The state of the feature flag is passed through the system using a typed context key `OAuthInterceptorEnabledKey` defined in `pkg/contextkeys/keys.go`. [pkg/contextkeys/keys.go:7-7]()
- **Middleware Injection**: If `oauthInterceptorEnabled` is true, `GitHubUnauthorizedMiddleware()` is added to the stack. This middleware specifically monitors for 401 errors from GitHub-based MCP servers. [pkg/interceptors/interceptors.go:29-31]()

## Interceptor Types and Generic Support

While the `oauth-interceptor` flag specifically controls the GitHub automatic flow, the Gateway supports a broader `Interceptor` framework that can be configured via CLI flags. These interceptors can run `before` or `after` a tool call.

### Interceptor Specification

Interceptors are defined by the `Interceptor` struct:

| Field | Type | Description |
|-------|------|-------------|
| `When` | `string` | `before` or `after` a tool call |
| `Type` | `string` | `exec`, `docker`, or `http` |
| `Argument` | `string` | The command, image name, or URL to invoke |

Sources: [pkg/interceptors/interceptors.go:51-55]()

### Technical Data Flow: Tool Call Interception

This diagram maps the natural language "Intercepting a tool call" to the specific code entities in `pkg/interceptors/interceptors.go`.

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Interceptor.ToMiddleware
    participant R as Interceptor.run
    participant S as MCP Server

    C->>M: Call "tools/call"
    Note over M: i.When == "before"
    M->>R: run(ctx, requestJSON)
    alt Type == "exec"
        R->>R: runExec()
    else Type == "docker"
        R->>R: runDocker()
    else Type == "http"
        R->>R: runHTTP()
    end
    R-->>M: return output
    
    Note over M: If output exists, bypass Server
    M-->>C: return Interceptor Response
    
    Note over M: If no output, proceed to Server
    M->>S: next(ctx, method, req)
    S-->>M: return response
    
    Note over M: i.When == "after"
    M->>R: run(ctx, responseJSON)
    R-->>M: return modified output
    M-->>C: return Final Result
```

Sources: [pkg/interceptors/interceptors.go:89-144](), [pkg/interceptors/interceptors.go:146-157]()

## Integration with Docker Desktop

The OAuth Interceptor works closely with Docker Desktop's notification system to provide a seamless user experience. When a token needs refresh or a login is required, the Gateway utilizes:

1.  **NotificationMonitor**: Subscribes to Docker Desktop's OAuth notification stream via a Unix socket. [pkg/oauth/notification_monitor.go:37-59]()
2.  **SSE Events**: Processes Server-Sent Events (SSE) like `login-success` or `token-refresh` to trigger internal server reloads. [pkg/oauth/notification_monitor.go:184-201]()
3.  **Secrets Engine**: In Desktop mode, the Gateway retrieves tokens directly from the Docker Secrets Engine. [pkg/oauth/credhelper.go:99-114]()

### Event Processing Flow

```mermaid
flowchart TD
    subgraph "Docker Desktop"
        SSE["SSE Stream<br/>/notify/notifications/..."]
    end

    subgraph "Gateway (pkg/oauth)"
        Monitor["NotificationMonitor.Start()"]
        Parse["parseOAuthEvent()"]
        Process["processOAuthEvent()"]
        Provider["Provider.eventChan"]
    end

    SSE -->|JSON data| Monitor
    Monitor --> Parse
    Parse -->|Event struct| Process
    Process -->|EventLoginSuccess| Provider
    Provider -->|"reloadFn()"| Reload["Reload MCP Server Connection"]
```

Sources: [pkg/oauth/notification_monitor.go:62-138](), [pkg/oauth/provider.go:188-197]()

## Configuration and Usage

### Generic Interceptor CLI Usage
Beyond the `oauth-interceptor` feature flag, users can define custom interceptors via the `--interceptor` flag on the gateway:

- **Exec**: `--interceptor=before:exec:jq -r ".params.arguments"`
- **Docker**: `--interceptor=after:docker:my-validator-image`
- **HTTP**: `--interceptor=before:http:http://localhost:8080/audit`

Sources: [pkg/interceptors/interceptors.go:57-60](), [examples/interceptors/README.md:16-61]()

### Feature Flag Summary

| Command | Effect |
|---------|--------|
| `docker mcp feature enable oauth-interceptor` | Enables the `GitHubUnauthorizedMiddleware` to catch 401s. |
| `docker mcp feature disable oauth-interceptor` | Disables automatic 401 interception for GitHub. |

Sources: [pkg/interceptors/interceptors.go:29-31](), [pkg/contextkeys/keys.go:7-7]()

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)
- [pkg/gateway/activateprofile.go](pkg/gateway/activateprofile.go)
- [pkg/gateway/configuration.go](pkg/gateway/configuration.go)
- [pkg/gateway/createprofile.go](pkg/gateway/createprofile.go)
- [pkg/gateway/findmcps.go](pkg/gateway/findmcps.go)
- [pkg/gateway/findmcps_test.go](pkg/gateway/findmcps_test.go)
- [pkg/gateway/policy_test.go](pkg/gateway/policy_test.go)
- [pkg/gateway/project/project.go](pkg/gateway/project/project.go)
- [pkg/gateway/project/project_test.go](pkg/gateway/project/project_test.go)

</details>



The Policy System provides centralized access control for the Docker MCP Gateway, enforcing security policies at multiple levels: catalogs, servers, tools, and prompts. It evaluates policy decisions before allowing resources to be loaded or invoked, and maintains audit trails of all policy evaluations.

For OAuth-related authorization, see [8.2 OAuth Authorization Flow](). For secrets management, see [8.5 Secrets Management]().

---

## Policy Architecture

The policy system integrates into the Gateway runtime and CLI operations to enforce access control decisions. It uses a client-server architecture where the Gateway and CLI tools act as policy clients communicating with a policy evaluation service.

### Policy Client and Decision Flow

```mermaid
graph TB
    subgraph "Gateway Runtime [pkg/gateway]"
        Gateway["Gateway struct<br/>(run.go:64)"]
        FilterByPolicy["FilterByPolicy()<br/>(configuration.go:115)"]
        ReloadConfig["reloadConfiguration()<br/>(reload.go:18)"]
        AddServer["addServerHandler()<br/>(mcpadd.go:25)"]
    end
    
    subgraph "Policy Package [pkg/policy]"
        PolicyClient["Client interface<br/>(policy.go)"]
        Request["Request struct<br/>(policy.go)"]
        Decision["Decision struct<br/>(policy.go)"]
        Action["Action enum<br/>(Load, Invoke, Prompt)"]
    end
    
    subgraph "Policy Operations"
        Evaluate["Evaluate(ctx, Request)"]
        EvaluateBatch["EvaluateBatch(ctx, []Request)"]
        BuildRequest["policyRequest()"]
        BuildAudit["buildAuditEvent()"]
        SubmitAudit["submitAuditEvent()"]
    end
    
    subgraph "Policy Decisions"
        Allow["Decision.Allowed = true"]
        Block["Decision.Allowed = false<br/>Decision.Reason set"]
        Error["Decision.Error set"]
    end
    
    Gateway --> PolicyClient
    FilterByPolicy --> PolicyClient
    ReloadConfig --> PolicyClient
    AddServer --> PolicyClient
    
    PolicyClient --> Evaluate
    PolicyClient --> EvaluateBatch
    
    Evaluate --> Request
    EvaluateBatch --> Request
    Request --> Action
    
    Evaluate --> Decision
    EvaluateBatch --> Decision
    
    Decision --> Allow
    Decision --> Block
    Decision --> Error
    
    BuildRequest --> Request
    BuildAudit --> Decision
    SubmitAudit --> PolicyClient
```

**Sources:** [pkg/gateway/run.go:27-145](), [pkg/gateway/reload.go:12-199](), [pkg/gateway/mcpadd.go:22-89](), [pkg/gateway/configuration.go:115-130]()

---

## Policy Enforcement Points

The policy system enforces access control at four distinct levels, each with specific enforcement points in the codebase.

### Enforcement Levels and Code Integration

| Level | Action Types | Enforcement Point | Code Location |
|-------|-------------|-------------------|---------------|
| **Catalog** | `ActionLoad` | Catalog import/show | [cmd/docker-mcp/catalog/show.go:126-132]() |
| **Server** | `ActionLoad` | Server enable/add | [pkg/gateway/mcpadd.go:69-89]() |
| **Tool** | `ActionLoad`, `ActionInvoke` | Tool registration, tool calls | [pkg/gateway/reload.go:352-391]() |
| **Prompt** | `ActionPrompt` | Prompt registration | [pkg/gateway/reload.go:161-199]() |

**Sources:** [pkg/gateway/reload.go:161-391](), [pkg/gateway/mcpadd.go:69-89](), [cmd/docker-mcp/catalog/show.go:126-292]()

---

## Policy Request Structure

Policy requests are constructed using contextual information about the resource being evaluated. The Gateway builds requests differently depending on the resource type and operation.

### Request Construction Flow

```mermaid
graph LR
    subgraph "Input Context"
        ServerName["Server Name"]
        ToolName["Tool Name"]
        ActionType["Action<br/>(Load/Invoke/Prompt)"]
        CatalogID["Catalog ID"]
        WorkingSet["Working Set ID"]
    end
    
    subgraph "Configuration [pkg/gateway]"
        ConfigFind["Configuration.Find(serverName)"]
        ServerConfig["ServerConfig"]
        ServerSpec["ServerSpec"]
    end
    
    subgraph "Request Builder"
        PolicyRequest["Configuration.policyRequest()"]
        ContextBuilder["policycontext.BuildRequest()"]
    end
    
    subgraph "policy.Request [pkg/policy]"
        Subject["Subject<br/>(server/tool)"]
        Action["Action"]
        Context["Context<br/>(catalog, workingSet, etc)"]
    end
    
    ServerName --> ConfigFind
    ConfigFind --> ServerConfig
    ServerConfig --> ServerSpec
    
    ServerName --> PolicyRequest
    ToolName --> PolicyRequest
    ActionType --> PolicyRequest
    CatalogID --> PolicyRequest
    WorkingSet --> PolicyRequest
    ServerSpec --> ContextBuilder
    
    PolicyRequest --> Subject
    PolicyRequest --> Action
    PolicyRequest --> Context
    ContextBuilder --> Context
```

**Sources:** [pkg/gateway/reload.go:166-168](), [pkg/gateway/mcpadd.go:70](), [cmd/docker-mcp/catalog/show.go:243-245](), [pkg/gateway/configuration.go:84-111]()

---

## Batch Policy Evaluation

To minimize HTTP overhead when evaluating policies for multiple resources, the system uses batch evaluation. This is critical during Gateway initialization when hundreds of tools and prompts need policy checks.

### Batch Evaluation Pattern

The batch evaluation pattern is used in several primary scenarios:

1. **Prompt Registration** - [pkg/gateway/reload.go:161-199]()
2. **Dynamic Tool Registration** - [pkg/gateway/reload.go:352-391]()
3. **Catalog Policy Application** - [cmd/docker-mcp/catalog/show.go:210-292]()
4. **Server List Display** - [cmd/docker-mcp/server/ls.go:82-104]()

```mermaid
sequenceDiagram
    participant GW as "Gateway/CLI"
    participant Builder as "Request Builder"
    participant PC as "PolicyClient"
    participant Norm as "NormalizeBatchDecisions"
    participant Audit as "Audit Logger"
    
    Note over GW,Builder: Build batch of requests
    GW->>Builder: For each resource
    Builder->>Builder: policyRequest(server, tool, action)
    Builder-->>GW: policy.Request
    
    Note over GW,PC: Send batch request
    GW->>PC: EvaluateBatch(ctx, []Request)
    PC-->>GW: []Decision, error
    
    Note over GW,Norm: Normalize results
    GW->>Norm: NormalizeBatchDecisions(requests, decisions, err)
    Norm-->>GW: []Decision (fail-closed on error)
    
    Note over GW,Audit: Submit audit events
    loop For each request/decision
        GW->>Builder: buildAuditEvent(req, decision, err, clientInfo)
        Builder-->>GW: auditEvent
        GW->>Audit: submitAuditEvent(policyClient, event)
    end
    
    Note over GW: Apply decisions
    GW->>GW: Filter allowed resources
```

**Sources:** [pkg/gateway/reload.go:161-199](), [pkg/gateway/reload.go:352-391](), [cmd/docker-mcp/catalog/show.go:236-292](), [cmd/docker-mcp/server/ls.go:82-104]()

### Batch Evaluation Implementation Details

The batch evaluation workflow in `FilterByPolicy` [pkg/gateway/configuration.go:115-171]() demonstrates the complete pattern for configuration filtering:

1. **Build batch requests** for all servers and their associated tools.
2. **Call `EvaluateBatch`** via the policy client.
3. **Normalize decisions** using `policycli.NormalizeBatchDecisions` (ensuring fail-closed on errors).
4. **Create and submit audit events** for each evaluation.
5. **Apply filtering** to remove denied servers and tools from the runtime configuration.

```go
// Example from configuration.go:136-152
for _, name := range c.serverNames {
    serverMetas = append(serverMetas, serverMeta{name: name, index: len(requests)})
    requests = append(requests, c.policyRequest(name, "", policy.ActionLoad))

    // Add tool policy requests for this server.
    if tools, ok := c.tools.ServerTools[name]; ok {
        for _, t := range tools {
            toolMetas = append(toolMetas, toolMeta{
                serverName: name,
                toolName:   t,
                index:      len(requests),
            })
            requests = append(requests, c.policyRequest(name, t, policy.ActionLoad))
        }
    }
}
```

**Sources:** [pkg/gateway/configuration.go:115-171](), [pkg/gateway/reload.go:352-391]()

---

## Policy Decision Types

Policy decisions control resource access through three distinct outcomes, each affecting how the Gateway handles the resource.

### Decision Structure

Defined in `pkg/policy/policy.go`:

| Field | Type | Description |
|-------|------|-------------|
| `Allowed` | `bool` | Whether the action is permitted |
| `Reason` | `string` | Human-readable explanation for denial |
| `Error` | `string` | Technical error during evaluation |

### Decision Handling Logic

```mermaid
graph TB
    Decision["policy.Decision"]
    
    CheckError{"Decision.Error != ''?"}
    CheckAllowed{"Decision.Allowed?"}
    
    DenyError["Deny<br/>(Log error, treat as denied)"]
    Allow["Allow<br/>(Register resource)"]
    DenyPolicy["Deny<br/>(Log reason, skip resource)"]
    
    Decision --> CheckError
    CheckError -->|Yes| DenyError
    CheckError -->|No| CheckAllowed
    CheckAllowed -->|true| Allow
    CheckAllowed -->|false| DenyPolicy
    
    DenyError --> LogError["log.Logf('policy check failed: %s (denying)', error)"]
    DenyPolicy --> LogDeny["log.Logf('policy denied: %s', reason)"]
    Allow --> Register["Add tool/prompt/resource to mcpServer"]
```

**Implementation in code** [pkg/gateway/reload.go:372-384]():

```go
for i, dec := range decisions {
    if dec.Allowed && dec.Error == "" {
        toolAllowed[i] = true
        continue
    }
    tool := newServerCaps.Tools[i]
    if dec.Error != "" {
        log.Logf("policy check failed for tool %s/%s: %s (denying)",
            serverName, tool.Tool.Name, dec.Error)
        continue
    }
    log.Logf("policy denied tool %s/%s: %s",
        serverName, tool.Tool.Name, dec.Reason)
}
```

**Sources:** [pkg/gateway/reload.go:372-384](), [pkg/gateway/reload.go:177-192](), [cmd/docker-mcp/catalog/show.go:275-291]()

---

## Fail-Closed Security Model

The policy system implements a **fail-closed** security model: if policy evaluation fails due to network errors, service unavailability, or invalid responses, the Gateway denies access rather than allowing it. This prevents security bypasses during policy service outages.

### Fail-Closed Implementation Pattern

```mermaid
graph TB
    Start["Policy Evaluation"]
    
    NilClient{"policyClient == nil?"}
    AllowAll["Allow All<br/>(No policy enforcement)"]
    
    CallPolicy["EvaluateBatch(ctx, requests)"]
    
    CheckError{"err != nil?"}
    Normalize["NormalizeBatchDecisions<br/>(fail-closed normalization)"]
    
    DenyAll["Deny All Resources<br/>Log error"]
    ProcessDecisions["Process Individual Decisions"]
    
    Start --> NilClient
    NilClient -->|Yes| AllowAll
    NilClient -->|No| CallPolicy
    
    CallPolicy --> CheckError
    CheckError -->|Yes| Normalize
    CheckError -->|No| Normalize
    
    Normalize --> DenyAll
    Normalize --> ProcessDecisions
    
    DenyAll --> Log["log.Logf('batch policy check failed: %v (denying all)', err)"]
```

**Key implementation patterns:**

1. **Nil client check** [pkg/gateway/reload.go:162-199](): If no policy client is configured, allow all resources (policy enforcement disabled).
2. **Error handling** [pkg/gateway/configuration.go:164-171](): On batch evaluation error, clear the current configuration to deny all servers and tools.
3. **Decision normalization** [pkg/gateway/reload.go:361-362](): `policycli.NormalizeBatchDecisions` ensures consistent fail-closed behavior even with malformed responses.

**Sources:** [pkg/gateway/reload.go:162-199](), [pkg/gateway/configuration.go:164-171](), [pkg/gateway/mcpadd.go:69-89]()

---

## Policy Client Initialization

The policy client is initialized early in the Gateway lifecycle and maintained throughout the Gateway's runtime.

### Gateway Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "Gateway.Run()"
    participant Tel as "telemetry.Init()"
    participant PC as "newPolicyClient(ctx)"
    participant Filter as "FilterByPolicy()"
    participant Config as "Configurator"
    
    Main->>Tel: Initialize telemetry
    Tel-->>Main: Ready
    
    Main->>PC: Create policy client
    Note over PC: Creates policy.Client<br/>or nil if disabled
    PC-->>Main: policyClient
    
    Main->>Config: configurator.Read(ctx)
    Config-->>Main: configuration, updates, stop
    
    Main->>Filter: configuration.FilterByPolicy(ctx, policyClient)
    Note over Filter: Evaluates catalog-level policies<br/>Removes denied servers
    Filter-->>Main: Filtered configuration
    
    Note over Main: Store filtered configuration<br/>g.configuration = configuration
```

**Sources:** [pkg/gateway/run.go:139-242](), [pkg/gateway/configuration.go:115-120]()

### Policy Client Lifecycle

The `policyClient` field in the Gateway struct [pkg/gateway/run.go:64]() is:

1. **Initialized** in `Gateway.Run()` via `newPolicyClient(ctx)` [pkg/gateway/run.go:143-145]().
2. **Used throughout runtime** for dynamic policy checks.
3. **Accessed by multiple components**:
   - Configuration filtering [pkg/gateway/configuration.go:115-120]()
   - Tool registration [pkg/gateway/reload.go:162-199]()
   - Dynamic server addition [pkg/gateway/mcpadd.go:69-89]()
   - CLI server listing [cmd/docker-mcp/server/ls.go:36-40]()

**Sources:** [pkg/gateway/run.go:64](), [pkg/gateway/run.go:143-145](), [pkg/gateway/configuration.go:115-120](), [cmd/docker-mcp/server/ls.go:36-40]()

---

## Dynamic Server Addition Policy Flow

When servers are dynamically added via the `mcp-add` tool, the policy system performs a pre-flight check before allowing the addition.

### mcp-add Policy Check

```mermaid
sequenceDiagram
    participant User as "AI Client"
    participant Tool as "mcp-add Handler"
    participant Config as "Configuration"
    participant PC as "PolicyClient"
    participant Audit as "Audit Logger"
    participant Gateway as "Gateway"
    
    User->>Tool: mcp-add(name="server-name")
    
    Tool->>Config: Find(serverName)
    Config-->>Tool: serverConfig
    
    Note over Tool,PC: Pre-flight policy check
    Tool->>Config: policyRequest(serverName, "", ActionLoad)
    Config-->>Tool: policy.Request
    
    Tool->>PC: Evaluate(ctx, request)
    PC-->>Tool: decision, err
    
    Tool->>Audit: buildAuditEvent(request, decision, err, clientInfo)
    Audit-->>Tool: event
    Tool->>Audit: submitAuditEvent(policyClient, event)
    
    alt Policy denied or error
        Tool-->>User: Error: Server blocked by policy
    else Policy allowed
        Tool->>Gateway: reloadServerCapabilities(ctx, serverName, clientConfig)
        Gateway-->>Tool: Success
        Tool-->>User: Server added successfully
    end
```

**Implementation** [pkg/gateway/mcpadd.go:69-89]():

```go
if g.policyClient != nil {
    policyReq := g.configuration.policyRequest(serverName, "", policy.ActionLoad)
    decision, err := g.policyClient.Evaluate(ctx, policyReq)
    event := buildAuditEvent(policyReq, decision, err, auditClientInfoFromSession(req.Session))
    submitAuditEvent(g.policyClient, event)
    
    if err != nil {
        log.Logf("policy check failed for server %s: %v (denying)", serverName, err)
        return &mcp.CallToolResult{
            Content: []mcp.Content{&mcp.TextContent{
                Text: fmt.Sprintf("Error: Server '%s' blocked by policy check error: %v", serverName, err),
            }},
        }, nil
    }
    if !decision.Allowed {
        return &mcp.CallToolResult{
            Content: []mcp.Content{&mcp.TextContent{
                Text: fmt.Sprintf("Error: Server '%s' is blocked by policy: %s", serverName, decision.Reason),
            }},
        }, nil
    }
}
```

**Sources:** [pkg/gateway/mcpadd.go:69-89]()

---

## Audit Events

The policy system generates audit events for all policy evaluations, providing an audit trail for security monitoring and compliance.

### Audit Event Structure and Submission

```mermaid
graph TB
    subgraph "Event Creation"
        Request["policy.Request"]
        Decision["policy.Decision"]
        Error["error (optional)"]
        ClientInfo["Client Info<br/>(name, version)"]
        
        Builder["buildAuditEvent()"]
    end
    
    subgraph "Audit Event"
        Event["Audit Event"]
        Subject["Subject<br/>(resource being evaluated)"]
        Action["Action<br/>(Load/Invoke/Prompt)"]
        Result["Result<br/>(Allowed/Denied)"]
        Timestamp["Timestamp"]
        Client["Client Info"]
    end
    
    subgraph "Submission"
        Submit["submitAuditEvent()"]
        PolicyClient["policyClient.SubmitAudit()"]
    end
    
    Request --> Builder
    Decision --> Builder
    Error --> Builder
    ClientInfo --> Builder
    
    Builder --> Event
    
    Event --> Subject
    Event --> Action
    Event --> Result
    Event --> Timestamp
    Event --> Client
    
    Event --> Submit
    Submit --> PolicyClient
```

**Audit event creation pattern** (used consistently across the codebase):

```go
// Pattern 1: Single evaluation with client info
decision, err := g.policyClient.Evaluate(ctx, policyReq)
event := buildAuditEvent(policyReq, decision, err, auditClientInfoFromSession(req.Session))
submitAuditEvent(g.policyClient, event)

// Pattern 2: Batch evaluation (pkg/gateway/configuration.go:161-163)
for i, req := range requests {
    event := buildAuditEvent(req, decisions[i], nil, nil)
    submitAuditEvent(pc, event)
}
```

**Sources:** [pkg/gateway/mcpadd.go:72-73](), [pkg/gateway/reload.go:173-175](), [pkg/gateway/reload.go:363-366](), [pkg/gateway/configuration.go:161-163]()

---

## Catalog Policy Application

Catalogs can have policies applied at both the catalog level (blocking entire catalogs) and the individual server/tool level within catalogs.

### Catalog Policy Hierarchy

```mermaid
graph TB
    subgraph "Policy Hierarchy"
        CatalogPolicy["Catalog Policy<br/>(ActionLoad on catalog ID)"]
        
        ServerPolicy["Server Policy<br/>(ActionLoad on server)"]
        
        ToolLoadPolicy["Tool Load Policy<br/>(ActionLoad on tool)"]
        ToolInvokePolicy["Tool Invoke Policy<br/>(ActionInvoke on tool)"]
    end
    
    subgraph "Evaluation Results"
        CatalogResult["Catalog Decision"]
        ServerResult["Server Decision"]
        ToolResult["Tool Decision<br/>(uses Load if blocked, else Invoke)"]
    end
    
    CatalogPolicy --> CatalogResult
    ServerPolicy --> ServerResult
    ToolLoadPolicy --> ToolResult
    ToolInvokePolicy --> ToolResult
    
    CatalogResult -.blocks all servers.-> ServerResult
    ServerResult -.blocks all tools.-> ToolResult
```

**Implementation in `applyCatalogPolicy`** [cmd/docker-mcp/catalog/show.go:210-292]():

The function performs a **single batch evaluation** for all policy decisions:

1. **Builds batch request** containing server load, tool load, and tool invoke policies.
2. **Single batch call** evaluates all policies at once.
3. **Applies decisions** hierarchically to the catalog output structure.

**Sources:** [cmd/docker-mcp/catalog/show.go:210-292]()

---

## Policy Integration Summary

### Integration Points Matrix

| Component | Location | Policy Check Type | Fail Mode |
|-----------|----------|------------------|-----------|
| Gateway Initialization | [pkg/gateway/run.go:143-145]() | Create client | Continue without policies if nil |
| Configuration Loading | [pkg/gateway/configuration.go:115-171]() | Batch filtering | Fail-closed, deny all on error |
| Tool Registration | [pkg/gateway/reload.go:161-199]() | Batch evaluation | Fail-closed, deny all on error |
| Dynamic Server Add | [pkg/gateway/mcpadd.go:69-89]() | Pre-flight check | Deny add on error/denial |
| Capability Refresh | [pkg/gateway/reload.go:352-391]() | Batch evaluation | Fail-closed, deny all on error |
| Catalog Operations | [cmd/docker-mcp/catalog/show.go:126-132]() | Catalog policies | Deny on error/denial |
| CLI Server List | [cmd/docker-mcp/server/ls.go:82-104]() | Batch evaluation | Display policy status in CLI |

**Sources:** [pkg/gateway/run.go:133-242](), [pkg/gateway/reload.go:18-391](), [pkg/gateway/mcpadd.go:25-89](), [cmd/docker-mcp/catalog/show.go:74-292](), [cmd/docker-mcp/server/ls.go:82-104]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry/README.md](docs/telemetry/README.md)
- [docs/telemetry/testing/otel-collector-config.yaml](docs/telemetry/testing/otel-collector-config.yaml)
- [docs/telemetry/testing/otel-collector-prometheus.yaml](docs/telemetry/testing/otel-collector-prometheus.yaml)
- [docs/telemetry/testing/test-telemetry.sh](docs/telemetry/testing/test-telemetry.sh)
- [pkg/catalog_next/push.go](pkg/catalog_next/push.go)
- [pkg/catalog_next/remove.go](pkg/catalog_next/remove.go)
- [pkg/telemetry/telemetry.go](pkg/telemetry/telemetry.go)
- [pkg/telemetry/telemetry_test.go](pkg/telemetry/telemetry_test.go)
- [pkg/workingset/push.go](pkg/workingset/push.go)
- [pkg/workingset/remove.go](pkg/workingset/remove.go)

</details>



This page documents the observability infrastructure in the Docker MCP Gateway, including OpenTelemetry instrumentation, metrics collection, distributed tracing, and integration with Docker Desktop's telemetry system. The gateway tracks all MCP protocol operations, server interactions, and CLI commands to provide visibility into system behavior and performance.

For information about security monitoring and interceptors, see [Security and Authentication](#8). For debugging gateway configuration and server connections, see [Gateway Runtime](#3.1).

## Telemetry System Architecture

The gateway implements comprehensive OpenTelemetry (OTEL) instrumentation through the `pkg/telemetry` package. The telemetry system initializes global tracer and meter providers from Docker CLI's OTEL configuration and creates metrics for tracking all gateway operations.

```mermaid
graph TB
    subgraph "Initialization"
        Init["telemetry.Init()"]
        GlobalProvider["otel.GetMeterProvider()"]
        GlobalTracer["otel.GetTracerProvider()"]
    end
    
    subgraph "Metrics Infrastructure"
        Meter["meter: metric.Meter"]
        ToolCounter["ToolCallCounter"]
        ToolDuration["ToolCallDuration"]
        ToolError["ToolErrorCounter"]
        GatewayStart["GatewayStartCounter"]
        ProfileOps["WorkingSetOperationsCounter"]
        CatalogOps["CatalogOperationsCounter"]
    end
    
    subgraph "Tracing Infrastructure"
        Tracer["tracer: trace.Tracer"]
        ToolSpan["StartToolCallSpan()"]
        InitSpan["StartInitializeSpan()"]
        CmdSpan["StartCommandSpan()"]
    end
    
    subgraph "Recording Functions"
        RecordTool["RecordToolError()"]
        RecordGateway["RecordGatewayStart()"]
        RecordProfile["RecordWorkingSetOperation()"]
        RecordCatalog["RecordCatalogOperation()"]
    end
    
    Init --> GlobalProvider
    Init --> GlobalTracer
    GlobalProvider --> Meter
    GlobalTracer --> Tracer
    
    Meter --> ToolCounter
    Meter --> ToolDuration
    Meter --> ToolError
    Meter --> GatewayStart
    Meter --> ProfileOps
    Meter --> CatalogOps
    
    Tracer --> ToolSpan
    Tracer --> InitSpan
    Tracer --> CmdSpan
    
    ToolCounter --> RecordTool
    ToolDuration --> RecordTool
    GatewayStart --> RecordGateway
    ProfileOps --> RecordProfile
    CatalogOps --> RecordCatalog
```

**Telemetry Initialization Flow**

Sources: [pkg/telemetry/telemetry.go:89-103](), [pkg/telemetry/telemetry_test.go:45-50]()

The `telemetry.Init()` function must be called before any telemetry operations. It retrieves the global OTEL providers configured by Docker CLI and creates all metric instruments:

```mermaid
graph LR
    subgraph "Gateway Startup"
        GatewayRun["Gateway.Run()"]
        TelemetryInit["telemetry.Init()"]
    end
    
    subgraph "Provider Setup"
        GetMeter["otel.GetMeterProvider().Meter()"]
        GetTracer["otel.GetTracerProvider().Tracer()"]
    end
    
    subgraph "Metric Creation"
        CreateCounter["meter.Int64Counter()"]
        CreateHistogram["meter.Float64Histogram()"]
        CreateGauge["meter.Int64Gauge()"]
    end
    
    subgraph "Global Instruments"
        ToolCallCounter["ToolCallCounter"]
        ToolCallDuration["ToolCallDuration"]
        WorkingSetOps["WorkingSetOperationsCounter"]
    end
    
    GatewayRun --> TelemetryInit
    TelemetryInit --> GetMeter
    TelemetryInit --> GetTracer
    GetMeter --> CreateCounter
    GetMeter --> CreateHistogram
    GetMeter --> CreateGauge
    CreateCounter --> ToolCallCounter
    CreateHistogram --> ToolCallDuration
    CreateCounter --> WorkingSetOps
```

Sources: [pkg/telemetry/telemetry.go:89-207](), [pkg/telemetry/telemetry_test.go:19-43]()

### Instrumentation Points

Telemetry instrumentation occurs at multiple layers throughout the gateway:

| Layer | Component | Metrics Recorded | Traces Created |
|-------|-----------|------------------|----------------|
| Gateway Lifecycle | `Gateway.Run()` | `mcp.gateway.starts` | None |
| Tool Calls | `withToolTelemetry()` | `mcp.tool.calls`, `mcp.tool.duration`, `mcp.tool.errors` | `mcp.tool.call` |
| Profile Operations | `workingset.Remove()`, `workingset.Push()`, etc. | `mcp.profile.operations`, `mcp.profile.operation.duration` | None |
| Catalog Operations | `catalognext.Push()`, `catalognext.Remove()`, etc. | `mcp.catalog.operations`, `mcp.catalog.operation.duration` | None |

Sources: [pkg/workingset/remove.go:16-23](), [pkg/workingset/push.go:17-24](), [pkg/catalog_next/push.go:17-24](), [pkg/catalog_next/remove.go:17-24]()

## Metrics Reference

The gateway records multiple metrics across operational categories. All metrics include contextual attributes for filtering and aggregation. For a complete list of all available metrics, see [Metrics Reference](#9.2).

### Gateway Operations Metrics

**`mcp.gateway.starts`** (Counter)
- Description: Number of gateway process starts
- Attributes: `mcp.gateway.transport`, `mcp.gateway.profile`
- Code: [pkg/telemetry/telemetry.go:42-43](), [pkg/telemetry/telemetry.go:138-146]()

**`mcp.initialize`** (Counter)
- Description: Number of client initialize calls
- Attributes: `mcp.client.name`, `mcp.client.version`
- Code: [pkg/telemetry/telemetry.go:45-46](), [pkg/telemetry/telemetry.go:148-156]()

Sources: [pkg/telemetry/telemetry.go:138-156]()

### Tool Call Metrics

**`mcp.tool.calls`** (Counter)
- Description: Number of tool invocations
- Attributes: `mcp.tool.name`, `mcp.server.origin`, `mcp.server.type`
- Code: [pkg/telemetry/telemetry.go:33-34](), [pkg/telemetry/telemetry.go:108-116]()

**`mcp.tool.duration`** (Histogram)
- Description: Tool execution duration in milliseconds
- Unit: ms
- Code: [pkg/telemetry/telemetry.go:36-37](), [pkg/telemetry/telemetry.go:118-126]()

Sources: [pkg/telemetry/telemetry.go:108-126](), [pkg/telemetry/telemetry_test.go:71-107]()

## Distributed Tracing

The gateway creates distributed trace spans for tracking operation flow and debugging. Spans include operation timing, attributes, and error information. For details on span hierarchies, see [Distributed Tracing](#9.3).

```mermaid
graph TB
    subgraph "Span Creation Functions"
        StartToolCall["StartToolCallSpan()"]
        StartInit["StartInitializeSpan()"]
        StartCmd["StartCommandSpan()"]
    end
    
    subgraph "Span Types"
        ToolSpan["mcp.tool.call<br/>SpanKind: Client"]
        InitSpan["mcp.initialize<br/>SpanKind: Server"]
        CmdSpan["mcp.command.{path}<br/>SpanKind: Server"]
    end
    
    StartToolCall --> ToolSpan
    StartInit --> InitSpan
    StartCmd --> CmdSpan
```

**Trace Span Hierarchy**

Sources: [pkg/telemetry/telemetry_test.go:177-240]()

### Span Attribute Schema

All spans include standard attributes following OpenTelemetry semantic conventions where applicable:

| Attribute Key | Type | Used By | Description |
|--------------|------|---------|-------------|
| `mcp.tool.name` | string | Tool call spans | Tool being invoked |
| `mcp.server.origin` | string | Tool spans | Server providing capability |
| `mcp.client.name` | string | Initialize spans | Client making request |
| `mcp.client.version` | string | Initialize spans | Client version |

Sources: [pkg/telemetry/telemetry_test.go:181-213](), [pkg/telemetry/telemetry_test.go:215-240]()

## Periodic Metric Export

The gateway implements periodic metric export to ensure visibility for long-running processes. This is critical for the `docker mcp gateway run` command which may run for extended periods. For details on how to configure this, see [Telemetry System](#9.1).

- **Default Interval**: 30 seconds.
- **Configuration**: Set via `DOCKER_MCP_METRICS_INTERVAL` environment variable.
- **Implementation**: Uses `ForceFlush()` on the global `MeterProvider` to push metrics to the collector without waiting for process termination.

Sources: [docs/telemetry/README.md:46-50](), [docs/telemetry/README.md:189-202]()

## Integration with Docker Desktop

The gateway's telemetry system integrates with Docker Desktop's OTEL infrastructure, automatically inheriting configuration and export endpoints via the Docker context.

```mermaid
graph TB
    subgraph "Docker CLI Layer"
        CLIContext["docker context"]
        OTELConfig["OTEL configuration"]
        Endpoint["OTEL_EXPORTER_OTLP_ENDPOINT"]
    end
    
    subgraph "Gateway Process"
        TelemetryInit["telemetry.Init()"]
        GlobalProviders["Global OTEL Providers"]
    end
    
    subgraph "Docker Desktop Backend"
        UnixSocket["Unix Socket"]
        DesktopCollector["OTEL Collector"]
    end
    
    CLIContext --> OTELConfig
    OTELConfig --> Endpoint
    Endpoint --> TelemetryInit
    TelemetryInit --> GlobalProviders
    GlobalProviders --> UnixSocket
    UnixSocket --> DesktopCollector
```

Sources: [docs/telemetry/README.md:248-264](), [docs/telemetry/testing/test-telemetry.sh:35-53]()

## Configuration and Debugging

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DOCKER_MCP_TELEMETRY_DEBUG` | Enable debug logging to stderr | Disabled |
| `DOCKER_MCP_METRICS_INTERVAL` | Periodic export interval | `30s` |
| `DOCKER_CLI_OTEL_EXPORTER_OTLP_ENDPOINT` | Override OTEL endpoint | From context |

Sources: [pkg/telemetry/telemetry.go:97-103](), [docs/telemetry/README.md:46-50]()

### Debug Mode

Enable telemetry debug logging to troubleshoot metric export:

```bash
export DOCKER_MCP_TELEMETRY_DEBUG=1
docker mcp gateway run
```

When enabled, the gateway logs initialization details and OTEL provider types to `stderr`. For troubleshooting specific issues, see [Debugging and Troubleshooting](#9.4).

Sources: [pkg/telemetry/telemetry.go:97-103](), [docs/telemetry/testing/test-telemetry.sh:134-140]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry/README.md](docs/telemetry/README.md)
- [docs/telemetry/testing/otel-collector-config.yaml](docs/telemetry/testing/otel-collector-config.yaml)
- [docs/telemetry/testing/otel-collector-prometheus.yaml](docs/telemetry/testing/otel-collector-prometheus.yaml)
- [docs/telemetry/testing/test-telemetry.sh](docs/telemetry/testing/test-telemetry.sh)
- [pkg/catalog_next/push.go](pkg/catalog_next/push.go)
- [pkg/catalog_next/remove.go](pkg/catalog_next/remove.go)
- [pkg/telemetry/telemetry.go](pkg/telemetry/telemetry.go)
- [pkg/telemetry/telemetry_test.go](pkg/telemetry/telemetry_test.go)
- [pkg/workingset/push.go](pkg/workingset/push.go)
- [pkg/workingset/remove.go](pkg/workingset/remove.go)

</details>



The telemetry system provides comprehensive OpenTelemetry (OTEL) instrumentation for the Docker MCP Gateway, enabling observability of all Model Context Protocol operations. It captures metrics and distributed traces for tool calls, gateway lifecycle events, catalog operations, and profile management, with automatic integration into Docker Desktop's telemetry infrastructure.

## Architecture Overview

The telemetry system uses OpenTelemetry to instrument the gateway at multiple integration points, collecting both metrics and traces for all MCP operations.

### Telemetry Data Flow

```mermaid
graph TB
    subgraph "Gateway Process"
        Init["telemetry.Init()"]
        GatewayRun["Gateway.Run()"]
        ToolHandler["Protocol Handlers"]
        ProfileOps["Profile Operations"]
        CatalogOps["Catalog Operations"]
        PeriodicExport["periodicMetricExport()"]
    end
    
    subgraph "Telemetry Package"
        Tracer["otel.Tracer"]
        Meter["otel.Meter"]
        ToolCallCounter["ToolCallCounter"]
        ToolCallDuration["ToolCallDuration"]
        ToolErrorCounter["ToolErrorCounter"]
        GatewayStartCounter["GatewayStartCounter"]
        CatalogOpsCounter["CatalogOperationsCounter"]
        WorkingSetOpsCounter["WorkingSetOperationsCounter"]
    end
    
    subgraph "Export Layer"
        MeterProvider["otel.MeterProvider"]
        TracerProvider["otel.TracerProvider"]
    end
    
    subgraph "Docker Desktop Backend"
        OTELCollector["OTEL Collector<br/>Unix Socket"]
        Analytics["Analytics Service"]
    end
    
    Init --> Tracer
    Init --> Meter
    Meter --> ToolCallCounter
    Meter --> ToolCallDuration
    Meter --> ToolErrorCounter
    Meter --> GatewayStartCounter
    Meter --> CatalogOpsCounter
    Meter --> WorkingSetOpsCounter
    
    GatewayRun --> Init
    GatewayRun --> GatewayStartCounter
    GatewayRun --> PeriodicExport
    ToolHandler --> ToolCallCounter
    ToolHandler --> ToolCallDuration
    ToolHandler --> ToolErrorCounter
    ProfileOps --> WorkingSetOpsCounter
    CatalogOps --> CatalogOpsCounter
    
    PeriodicExport --> MeterProvider
    Tracer --> TracerProvider
    Meter --> MeterProvider
    
    MeterProvider --> OTELCollector
    TracerProvider --> OTELCollector
    OTELCollector --> Analytics
```

**Sources:** [pkg/telemetry/telemetry.go:1-86](), [docs/telemetry/README.md:9-27]()

### Component Interactions

```mermaid
graph LR
    subgraph "Initialization"
        CLIMain["CLI Main"]
        GatewayRun["Gateway.Run()"]
        TelemetryInit["telemetry.Init()"]
    end
    
    subgraph "Runtime Instrumentation"
        withToolTelemetry["withToolTelemetry()"]
        RecordGatewayStart["RecordGatewayStart()"]
        RecordWorkingSetOperation["RecordWorkingSetOperation()"]
        RecordCatalogOperation["RecordCatalogOperation()"]
        StartToolCallSpan["StartToolCallSpan()"]
    end
    
    subgraph "Metrics Collection"
        meter["meter (global)"]
        tracer["tracer (global)"]
        ForceFlush["MeterProvider.ForceFlush()"]
    end
    
    CLIMain --> GatewayRun
    GatewayRun --> TelemetryInit
    TelemetryInit --> meter
    TelemetryInit --> tracer
    
    withToolTelemetry --> StartToolCallSpan
    withToolTelemetry --> meter
    GatewayRun --> RecordGatewayStart
    RecordGatewayStart --> meter
    RecordWorkingSetOperation --> meter
    RecordCatalogOperation --> meter
    
    GatewayRun --> ForceFlush
```

**Sources:** [pkg/telemetry/telemetry.go:88-103](), [docs/telemetry/README.md:29-50]()

## Core Components

### Initialization

The `telemetry.Init()` function initializes the telemetry system by obtaining tracer and meter instances from OpenTelemetry's global providers and creating all metrics.

```mermaid
graph TB
    Init["telemetry.Init()"]
    GetTracerProvider["otel.GetTracerProvider()"]
    GetMeterProvider["otel.GetMeterProvider()"]
    CreateMetrics["Create Metrics"]
    
    subgraph "Global Variables"
        tracer["tracer (trace.Tracer)"]
        meter["meter (metric.Meter)"]
    end
    
    subgraph "Metric Instances"
        ToolCallCounter["ToolCallCounter"]
        ToolCallDuration["ToolCallDuration"]
        ToolErrorCounter["ToolErrorCounter"]
        GatewayStartCounter["GatewayStartCounter"]
        InitializeCounter["InitializeCounter"]
        ListToolsCounter["ListToolsCounter"]
        CatalogOperationsCounter["CatalogOperationsCounter"]
        WorkingSetOperationsCounter["WorkingSetOperationsCounter"]
    end
    
    Init --> GetTracerProvider
    Init --> GetMeterProvider
    GetTracerProvider --> tracer
    GetMeterProvider --> meter
    meter --> CreateMetrics
    CreateMetrics --> ToolCallCounter
    CreateMetrics --> ToolCallDuration
    CreateMetrics --> ToolErrorCounter
    CreateMetrics --> GatewayStartCounter
    CreateMetrics --> InitializeCounter
    CreateMetrics --> ListToolsCounter
    CreateMetrics --> CatalogOperationsCounter
    CreateMetrics --> WorkingSetOperationsCounter
```

The initialization occurs once at gateway startup and relies on the Docker CLI environment having already configured the global OTEL providers.

**Sources:** [pkg/telemetry/telemetry.go:88-103](), [pkg/telemetry/telemetry.go:108-224]()

### Tracer and Meter

The package maintains global `tracer` and `meter` instances that are used throughout the codebase:

| Variable | Type | Source | Purpose |
|----------|------|--------|---------|
| `tracer` | `trace.Tracer` | `otel.GetTracerProvider().Tracer(TracerName)` | Creates distributed tracing spans |
| `meter` | `metric.Meter` | `otel.GetMeterProvider().Meter(MeterName)` | Creates and records metrics |
| `TracerName` | `string` | `"github.com/docker/mcp-gateway"` | Identifies telemetry source |
| `MeterName` | `string` | `"github.com/docker/mcp-gateway"` | Identifies metric source |

**Sources:** [pkg/telemetry/telemetry.go:15-31](), [pkg/telemetry/telemetry.go:88-94]()

## Metric Types

The telemetry system defines several categories of metrics to track the health and usage of the gateway.

### Tool Call Metrics

| Metric | Type | Unit | Description |
|--------|------|------|-------------|
| `mcp.tool.calls` | Counter | `1` | Number of tool calls executed |
| `mcp.tool.duration` | Histogram | `ms` | Duration of tool call execution |
| `mcp.tool.errors` | Counter | `1` | Number of tool call errors |

**Attributes:** `mcp.server.name`, `mcp.server.type`, `mcp.tool.name`, `error.type`

**Sources:** [pkg/telemetry/telemetry.go:108-136](), [pkg/telemetry/telemetry_test.go:71-174]()

### Gateway and Discovery Metrics

| Metric | Type | Unit | Description |
|--------|------|------|-------------|
| `mcp.gateway.starts` | Counter | `1` | Number of gateway starts |
| `mcp.initialize` | Counter | `1` | Number of initialize calls from clients |
| `mcp.tools.discovered` | Gauge | `1` | Number of tools discovered from servers |
| `mcp.prompts.discovered` | Gauge | `1` | Number of prompts discovered |

**Sources:** [pkg/telemetry/telemetry.go:138-176]()

### Catalog and Profile Metrics

| Metric | Type | Unit | Description |
|--------|------|------|-------------|
| `mcp.catalog.operations` | Counter | `1` | Number of catalog management operations |
| `mcp.catalog.operation.duration` | Histogram | `ms` | Duration of catalog operations |
| `mcp.profile.operations` | Counter | `1` | Number of profile (working set) operations |
| `mcp.profile.operation.duration` | Histogram | `ms` | Duration of profile operations |

**Sources:** [pkg/telemetry/telemetry.go:178-224]()

## Distributed Tracing

The system creates spans for tracking operation flow. This hierarchy allows for detailed performance analysis and debugging.

### Span Hierarchy

```mermaid
graph TD
    A["gateway.run"] --> B["mcp.initialize"]
    A --> C["mcp.list.tools"]
    A --> D["mcp.tool.call"]
    D --> E["[tool execution]"]
    A --> F["mcp.prompt.get"]
    A --> G["mcp.resource.read"]
```

**Sources:** [docs/telemetry/README.md:150-165](), [pkg/telemetry/telemetry.go:384-497]()

### Key Span Creation Functions

| Function | Span Name | Attributes Included |
|----------|-----------|---------------------|
| `StartInitializeSpan` | `mcp.initialize` | `mcp.client.name`, `mcp.client.version` |
| `StartToolCallSpan` | `mcp.tool.call` | `mcp.tool.name`, `mcp.server.origin` |
| `StartListSpan` | `mcp.list.<type>` | Operation type (tools, prompts, etc.) |

**Sources:** [pkg/telemetry/telemetry.go:384-410](), [pkg/telemetry/telemetry.go:432-451]()

## Periodic Metric Export

Because the MCP Gateway often runs as a long-lived process (especially in SSE or Stdio modes), it implements a periodic flush mechanism to ensure metrics are exported before process termination.

```mermaid
graph TB
    subgraph "periodicMetricExport Loop"
        Ticker["time.NewTicker(interval)"]
        Wait["Wait for Ticker"]
        GetProvider["otel.GetMeterProvider()"]
        CheckFlush{"Implements ForceFlush?"}
        Flush["mp.ForceFlush(ctx)"]
        Debug["Log Flush Result"]
    end
    
    Wait --> GetProvider
    GetProvider --> CheckFlush
    CheckFlush -->|Yes| Flush
    Flush --> Debug
    Debug --> Wait
```

- **Default Interval**: 30 seconds.
- **Configuration**: Set via `DOCKER_MCP_METRICS_INTERVAL` environment variable.
- **Implementation**: Uses type assertion to check if the global `MeterProvider` supports `ForceFlush(context.Context) error`.

**Sources:** [docs/telemetry/README.md:46-50](), [pkg/telemetry/telemetry.go:97-103]()

## Operation Recording Patterns

Operations like Catalog and Profile management use a deferred recording pattern to capture both duration and success/failure status.

### Example: Profile Removal

```go
func Remove(ctx context.Context, dao db.DAO, cwd string, id string) error {
	telemetry.Init()
	start := time.Now()
	var success bool
	defer func() {
		duration := time.Since(start)
		telemetry.RecordWorkingSetOperation(ctx, "remove", id, float64(duration.Milliseconds()), success)
	}()
    // ... logic ...
	success = true
	return nil
}
```

**Sources:** [pkg/workingset/remove.go:16-23](), [pkg/telemetry/telemetry.go:541-572]()

## Testing and Debugging

### Debug Mode
Setting `DOCKER_MCP_TELEMETRY_DEBUG=1` enables verbose logging to `stderr` regarding telemetry initialization, provider types, and export status.

**Sources:** [pkg/telemetry/telemetry.go:97-103]()

### Test Suite
The codebase includes a comprehensive test suite in `pkg/telemetry/telemetry_test.go` that uses `tracetest.NewSpanRecorder` and `sdkmetric.NewManualReader` to verify that metrics and spans are correctly generated with the expected attributes.

**Sources:** [pkg/telemetry/telemetry_test.go:19-43]()

---

# Page: Metrics Reference

# Metrics Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry/README.md](docs/telemetry/README.md)
- [docs/telemetry/testing/otel-collector-config.yaml](docs/telemetry/testing/otel-collector-config.yaml)
- [docs/telemetry/testing/otel-collector-prometheus.yaml](docs/telemetry/testing/otel-collector-prometheus.yaml)
- [docs/telemetry/testing/test-telemetry.sh](docs/telemetry/testing/test-telemetry.sh)
- [pkg/catalog_next/push.go](pkg/catalog_next/push.go)
- [pkg/catalog_next/remove.go](pkg/catalog_next/remove.go)
- [pkg/telemetry/telemetry.go](pkg/telemetry/telemetry.go)
- [pkg/telemetry/telemetry_test.go](pkg/telemetry/telemetry_test.go)
- [pkg/workingset/push.go](pkg/workingset/push.go)
- [pkg/workingset/remove.go](pkg/workingset/remove.go)

</details>



This page provides a complete reference of all OpenTelemetry metrics exported by the Docker MCP Gateway. Each metric includes its name, type, unit, description, and available attributes for filtering and aggregation.

For information about how the telemetry system is initialized and configured, see [Telemetry System](#9.1). For distributed tracing spans, see [Distributed Tracing](#9.3).

---

## Metric Types

The MCP Gateway uses three types of metrics:

- **Counter**: Monotonically increasing value that tracks totals (e.g., total tool calls).
- **Histogram**: Statistical distribution of values with percentiles (e.g., duration measurements).
- **Gauge**: Point-in-time measurement that can go up or down (e.g., number of discovered tools).

---

## Metric Organization

```mermaid
graph TB
    subgraph "Gateway_Lifecycle"
        ["mcp.gateway.starts<br/>Counter"]
        ["mcp.initialize<br/>Counter"]
    end
    
    subgraph "Discovery_Operations"
        ["mcp.tools.discovered<br/>Gauge"]
        ["mcp.prompts.discovered<br/>Gauge"]
        ["mcp.resources.discovered<br/>Gauge"]
        ["mcp.resource_templates.discovered<br/>Gauge"]
    end
    
    subgraph "Client_List_Operations"
        ["mcp.list.tools<br/>Counter"]
        ["mcp.list.prompts<br/>Counter"]
        ["mcp.list.resources<br/>Counter"]
        ["mcp.list.resource_templates<br/>Counter"]
    end
    
    subgraph "Protocol_Operations"
        ["mcp.tool.calls<br/>Counter"]
        ["mcp.tool.duration<br/>Histogram"]
        ["mcp.tool.errors<br/>Counter"]
        
        ["mcp.prompt.gets<br/>Counter"]
        ["mcp.prompt.duration<br/>Histogram"]
        ["mcp.prompt.errors<br/>Counter"]
        
        ["mcp.resource.reads<br/>Counter"]
        ["mcp.resource.duration<br/>Histogram"]
        ["mcp.resource.errors<br/>Counter"]
        
        ["mcp.resource_template.reads<br/>Counter"]
        ["mcp.resource_template.duration<br/>Histogram"]
        ["mcp.resource_template.errors<br/>Counter"]
    end
    
    subgraph "Management_Operations"
        ["mcp.catalog.operations<br/>Counter"]
        ["mcp.catalog.operation.duration<br/>Histogram"]
        ["mcp.catalog.servers<br/>Gauge"]
        
        ["mcp.profile.operations<br/>Counter"]
        ["mcp.profile.operation.duration<br/>Histogram"]
        
        ["mcp.template.usage<br/>Counter"]
    end
```

**Metric Organization by System Component**

Sources: [pkg/telemetry/telemetry.go:26-86]()

---

## Gateway Lifecycle Metrics

### mcp.gateway.starts

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of gateway starts |
| Recording Function | `RecordGatewayStart()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.gateway.transport` | string | Transport mode used | `stdio`, `sse`, `streaming` |
| `mcp.gateway.profile` | string | Profile ID (optional) | `my-profile` |

**Usage:**
Records each time the gateway starts. The transport attribute indicates which mode is being used (stdio for direct connections, SSE for browser-compatible, streaming for stateful HTTP). The profile attribute is only present when a working set is specified.

Sources: [pkg/telemetry/telemetry.go:42-43](), [pkg/telemetry/telemetry.go:513-533](), [pkg/telemetry/telemetry_test.go:418-498]()

---

### mcp.initialize

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of initialize calls from clients |
| Recording Function | `RecordInitialize()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.client.name` | string | Name of the connecting client | `claude-ai` |
| `mcp.client.version` | string | Version of the connecting client | `0.1.0` |

**Usage:**
Records when AI clients initialize a connection to the gateway. This occurs during the MCP protocol handshake.

Sources: [pkg/telemetry/telemetry.go:45-46](), [pkg/telemetry/telemetry.go:535-552]()

---

## Discovery Metrics

Discovery metrics track the capabilities discovered from MCP servers when they are initialized.

### mcp.tools.discovered

| Property | Value |
|----------|-------|
| Type | Gauge |
| Unit | `1` |
| Description | Number of tools discovered from servers |
| Recording Function | `RecordToolList()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

Sources: [pkg/telemetry/telemetry.go:61](), [pkg/telemetry/telemetry.go:577-592]()

---

### mcp.prompts.discovered

| Property | Value |
|----------|-------|
| Type | Gauge |
| Unit | `1` |
| Description | Number of prompts discovered from servers |
| Recording Function | `RecordPromptList()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

Sources: [pkg/telemetry/telemetry.go:67](), [pkg/telemetry/telemetry.go:709-723]()

---

### mcp.resources.discovered

| Property | Value |
|----------|-------|
| Type | Gauge |
| Unit | `1` |
| Description | Number of resources discovered from servers |
| Recording Function | `RecordResourceList()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

Sources: [pkg/telemetry/telemetry.go:74](), [pkg/telemetry/telemetry.go:820-835]()

---

### mcp.resource_templates.discovered

| Property | Value |
|----------|-------|
| Type | Gauge |
| Unit | `1` |
| Description | Number of resource templates discovered from servers |
| Recording Function | `RecordResourceTemplateList()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

Sources: [pkg/telemetry/telemetry.go:81](), [pkg/telemetry/telemetry.go:909-924]()

---

## Client List Operation Metrics

These metrics track when clients request lists of available capabilities.

### mcp.list.tools

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of list tools calls from clients |
| Recording Function | `RecordListTools()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:48-49](), [pkg/telemetry/telemetry.go:554-575]()

---

### mcp.list.prompts

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of list prompts calls from clients |
| Recording Function | `RecordListPrompts()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:68](), [pkg/telemetry/telemetry.go:725-746]()

---

### mcp.list.resources

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of list resources calls from clients |
| Recording Function | `RecordListResources()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:75](), [pkg/telemetry/telemetry.go:748-762]()

---

### mcp.list.resource_templates

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of list resource templates calls from clients |
| Recording Function | `RecordListResourceTemplates()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:82](), [pkg/telemetry/telemetry.go:837-851]()

---

## Tool Operation Metrics

### mcp.tool.calls

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of tool calls executed |
| Recording Function | `ToolCallCounter.Add()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.tool.name` | string | Name of the tool being called | `docker_ps` |
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

**Usage:**
Incremented each time a tool is invoked through the gateway. Useful for tracking tool usage patterns and identifying popular tools.

Sources: [pkg/telemetry/telemetry.go:33-34](), [pkg/telemetry/telemetry.go:108-116](), [pkg/telemetry/telemetry_test.go:71-107]()

---

### mcp.tool.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of tool call execution |
| Recording Function | `ToolCallDuration.Record()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.tool.name` | string | Name of the tool being called | `docker_ps` |
| `mcp.server.origin` | string | Name of the MCP server | `docker_server` |

**Usage:**
Records execution duration for each tool call. Supports percentile analysis (p50, p95, p99) for performance monitoring.

Sources: [pkg/telemetry/telemetry.go:36-37](), [pkg/telemetry/telemetry.go:118-126](), [pkg/telemetry/telemetry_test.go:109-138]()

---

### mcp.tool.errors

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of tool call errors |
| Recording Function | `RecordToolError()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.tool.name` | string | Name of the tool that failed | `docker_ps` |
| `mcp.server.name` | string | Name of the MCP server | `docker_server` |
| `mcp.server.type` | string | Type of server | `docker`, `stdio`, `sse` |

**Usage:**
Tracks tool execution failures. Error types can be used to identify patterns in failures.

Sources: [pkg/telemetry/telemetry.go:39-40](), [pkg/telemetry/telemetry.go:424-444](), [pkg/telemetry/telemetry_test.go:140-174]()

---

## Prompt Operation Metrics

### mcp.prompt.gets

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of prompt get operations |
| Recording Function | `RecordPromptGet()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.prompt.name` | string | Name of the prompt | `code_review` |
| `mcp.server.origin` | string | Name of the MCP server | `github_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:64](), [pkg/telemetry/telemetry.go:652-668]()

---

### mcp.prompt.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of prompt operations |
| Recording Function | `RecordPromptDuration()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.prompt.name` | string | Name of the prompt | `code_review` |
| `mcp.server.origin` | string | Name of the MCP server | `github_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:65](), [pkg/telemetry/telemetry.go:670-687]()

---

### mcp.prompt.errors

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of prompt operation errors |
| Recording Function | `RecordPromptError()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.prompt.name` | string | Name of the prompt | `code_review` |
| `mcp.server.origin` | string | Name of the MCP server | `github_server` |
| `mcp.error.type` | string | Type of error | `timeout`, `not_found` |

Sources: [pkg/telemetry/telemetry.go:66](), [pkg/telemetry/telemetry.go:689-706]()

---

## Resource Operation Metrics

### mcp.resource.reads

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of resource read operations |
| Recording Function | `RecordResourceRead()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource.uri` | string | URI of the resource | `file:///path/to/file` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:71](), [pkg/telemetry/telemetry.go:764-780]()

---

### mcp.resource.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of resource operations |
| Recording Function | `RecordResourceDuration()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource.uri` | string | URI of the resource | `file:///path/to/file` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:72](), [pkg/telemetry/telemetry.go:782-799]()

---

### mcp.resource.errors

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of resource operation errors |
| Recording Function | `RecordResourceError()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource.uri` | string | URI of the resource | `file:///path/to/file` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.error.type` | string | Type of error | `permission_denied`, `not_found` |

Sources: [pkg/telemetry/telemetry.go:73](), [pkg/telemetry/telemetry.go:801-818]()

---

## Resource Template Operation Metrics

### mcp.resource_template.reads

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of resource template read operations |
| Recording Function | `RecordResourceTemplateRead()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource_template.uri` | string | URI template pattern | `file:///{path}` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:78](), [pkg/telemetry/telemetry.go:853-869]()

---

### mcp.resource_template.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of resource template operations |
| Recording Function | `RecordResourceTemplateDuration()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource_template.uri` | string | URI template pattern | `file:///{path}` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.client.name` | string | Name of the client | `claude-ai` |

Sources: [pkg/telemetry/telemetry.go:79](), [pkg/telemetry/telemetry.go:871-888]()

---

### mcp.resource_template.errors

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of resource template operation errors |
| Recording Function | `RecordResourceTemplateError()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.resource_template.uri` | string | URI template pattern | `file:///{path}` |
| `mcp.server.origin` | string | Name of the MCP server | `filesystem_server` |
| `mcp.error.type` | string | Type of error | `invalid_template`, `not_found` |

Sources: [pkg/telemetry/telemetry.go:80](), [pkg/telemetry/telemetry.go:890-907]()

---

## Catalog Management Metrics

### mcp.catalog.operations

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of catalog operations |
| Recording Function | `RecordCatalogOperation()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.catalog.operation` | string | Type of operation | `create`, `push`, `pull`, `remove` |
| `mcp.catalog.name` | string | Name or reference of catalog | `docker.io/user/catalog:latest` |
| `mcp.catalog.success` | boolean | Whether operation succeeded | `true`, `false` |

**Usage:**
Tracks catalog management operations including creation, push to OCI registry, pull from registry, and removal.

Sources: [pkg/telemetry/telemetry.go:52](), [pkg/telemetry/telemetry.go:594-613]()

---

### mcp.catalog.operation.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of catalog operations |
| Recording Function | `RecordCatalogOperation()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.catalog.operation` | string | Type of operation | `create`, `push`, `pull`, `remove` |
| `mcp.catalog.name` | string | Name or reference of catalog | `docker.io/user/catalog:latest` |
| `mcp.catalog.success` | boolean | Whether operation succeeded | `true`, `false` |

Sources: [pkg/telemetry/telemetry.go:53](), [pkg/telemetry/telemetry.go:594-613](), [pkg/catalog_next/push.go:17-24](), [pkg/catalog_next/remove.go:17-24]()

---

### mcp.catalog.servers

| Property | Value |
|----------|-------|
| Type | Gauge |
| Unit | `1` |
| Description | Number of servers in catalogs |
| Recording Function | `RecordCatalogServers()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.catalog.name` | string | Name of the catalog | `my-catalog` |

**Usage:**
Tracks the size of catalogs by recording the number of server definitions they contain.

Sources: [pkg/telemetry/telemetry.go:54](), [pkg/telemetry/telemetry.go:615-629]()

---

## Profile Management Metrics

Profile metrics use the metric name prefix `mcp.profile` for consistency, though the internal code refers to them as "working sets".

### mcp.profile.operations

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of profile operations |
| Recording Function | `RecordWorkingSetOperation()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.profile.operation` | string | Type of operation | `create`, `push`, `pull`, `remove` |
| `mcp.profile.id` | string | Profile identifier | `my-profile` |
| `mcp.profile.success` | boolean | Whether operation succeeded | `true`, `false` |

**Usage:**
Tracks profile management operations including creation, push to OCI registry, pull from registry, and removal.

Sources: [pkg/telemetry/telemetry.go:57](), [pkg/telemetry/telemetry.go:631-650](), [pkg/telemetry/telemetry_test.go:375-416]()

---

### mcp.profile.operation.duration

| Property | Value |
|----------|-------|
| Type | Histogram |
| Unit | `ms` (milliseconds) |
| Description | Duration of profile operations |
| Recording Function | `RecordWorkingSetOperation()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.profile.operation` | string | Type of operation | `create`, `push`, `pull`, `remove` |
| `mcp.profile.id` | string | Profile identifier | `my-profile` |
| `mcp.profile.success` | boolean | Whether operation succeeded | `true`, `false` |

Sources: [pkg/telemetry/telemetry.go:58](), [pkg/telemetry/telemetry.go:631-650](), [pkg/workingset/remove.go:17-23](), [pkg/workingset/push.go:17-24]()

---

## Template Usage Metrics

### mcp.template.usage

| Property | Value |
|----------|-------|
| Type | Counter |
| Unit | `1` |
| Description | Number of profile template usages |
| Recording Function | `RecordTemplateUsage()` |

**Attributes:**

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `mcp.template.id` | string | Template identifier | `docker-dev` |
| `mcp.template.source` | string | Entry point for usage | `profile-create-flag`, `template-use` |

**Usage:**
Tracks when users create profiles from templates. The source attribute indicates whether the template was used via the `--template` flag on profile creation or through a dedicated template command.

Sources: [pkg/telemetry/telemetry.go:85](), [pkg/telemetry/telemetry.go:926-942]()

---

## Metric Recording Code Locations

```mermaid
graph TB
    subgraph "Telemetry_Package"
        ["telemetry.Init()<br/>telemetry.go:88-396"]
        ["Global Metric Variables<br/>telemetry.go:26-86"]
    end
    
    subgraph "Gateway_Runtime"
        ["gateway.Run()<br/>Records: gateway.starts"]
        ["Initialize Handler<br/>Records: initialize"]
        ["Tool Call Handler<br/>Records: tool.calls, tool.duration, tool.errors"]
        ["List Handlers<br/>Records: list.tools, list.prompts, etc."]
    end
    
    subgraph "Catalog_Operations"
        ["catalognext.Push()<br/>catalog_next/push.go<br/>Records: catalog.operations"]
        ["catalognext.Remove()<br/>catalog_next/remove.go<br/>Records: catalog.operations"]
    end
    
    subgraph "Profile_Operations"
        ["workingset.Push()<br/>workingset/push.go<br/>Records: profile.operations"]
        ["workingset.Remove()<br/>workingset/remove.go<br/>Records: profile.operations"]
    end
```

**Code Locations for Metric Recording**

Sources: [pkg/telemetry/telemetry.go:88-396](), [pkg/catalog_next/push.go:17-24](), [pkg/catalog_next/remove.go:17-24](), [pkg/workingset/push.go:17-24](), [pkg/workingset/remove.go:17-23]()

---

## Common Metric Attributes

All metrics support filtering and aggregation using attributes. Below is a comprehensive list of attributes used across metrics:

| Attribute Key | Description | Used In |
|---------------|-------------|---------|
| `mcp.server.origin` | Name of the MCP server | Tool, prompt, resource metrics |
| `mcp.server.name` | Name of the MCP server (alternative) | Error metrics |
| `mcp.server.type` | Server transport type | Tool errors |
| `mcp.tool.name` | Name of the tool | Tool metrics |
| `mcp.prompt.name` | Name of the prompt | Prompt metrics |
| `mcp.resource.uri` | Resource URI | Resource metrics |
| `mcp.resource_template.uri` | Resource template URI | Template metrics |
| `mcp.client.name` | Name of AI client | Initialize, list metrics |
| `mcp.client.version` | Version of AI client | Initialize metric |
| `mcp.gateway.transport` | Gateway transport mode | Gateway start metric |
| `mcp.gateway.profile` | Profile ID (optional) | Gateway start metric |
| `mcp.catalog.operation` | Type of catalog operation | Catalog metrics |
| `mcp.catalog.name` | Catalog name or reference | Catalog metrics |
| `mcp.catalog.success` | Operation success flag | Catalog metrics |
| `mcp.profile.operation` | Type of profile operation | Profile metrics |
| `mcp.profile.id` | Profile identifier | Profile metrics |
| `mcp.profile.success` | Operation success flag | Profile metrics |
| `mcp.template.id` | Template identifier | Template usage |
| `mcp.template.source` | Template usage source | Template usage |
| `mcp.error.type` | Type of error | Error metrics |

---

## Metric Export and Collection

```mermaid
graph LR
    subgraph "Gateway_Process"
        ["Metric Recording<br/>ToolCallCounter.Add()<br/>ToolCallDuration.Record()"]
        ["Global MeterProvider<br/>otel.GetMeterProvider()"]
    end
    
    subgraph "Docker_CLI_Integration"
        ["CLI OTEL Provider<br/>Inherited from Docker CLI"]
        ["Periodic Export<br/>Every 30s<br/>DOCKER_MCP_METRICS_INTERVAL"]
    end
    
    subgraph "Export_Destination"
        ["OTEL Collector Endpoint<br/>DOCKER_CLI_OTEL_EXPORTER_OTLP_ENDPOINT"]
        ["OTEL Collector<br/>Docker Desktop or Custom"]
    end
```

**Metric Export Flow**

Metrics are exported using OpenTelemetry's standard export mechanisms:

1. **Global Provider**: All metrics use the global MeterProvider from `otel.GetMeterProvider()` in `Init()` [pkg/telemetry/telemetry.go:94]().
2. **Docker CLI Integration**: The MeterProvider is initialized by Docker CLI, inheriting its configuration [pkg/telemetry/telemetry.go:94]().
3. **Periodic Export**: Long-running gateway processes export metrics every 30 seconds (configurable via `DOCKER_MCP_METRICS_INTERVAL`) [docs/telemetry/README.md:46-50]().
4. **Destination**: Metrics are sent to the OTEL collector endpoint specified in environment or Docker context [docs/telemetry/README.md:102]().

Sources: [pkg/telemetry/telemetry.go:88-102](), [docs/telemetry/README.md:46-50](), [docs/telemetry/README.md:102]()

---

## Metric Naming Conventions

All metric names follow the OpenTelemetry semantic conventions with the `mcp.` namespace prefix:

- **Operation Counters**: `mcp.<capability>.<operation>s` (e.g., `mcp.tool.calls`, `mcp.prompt.gets`).
- **Duration Histograms**: `mcp.<capability>.duration` (e.g., `mcp.tool.duration`).
- **Error Counters**: `mcp.<capability>.errors` (e.g., `mcp.tool.errors`).
- **Discovery Gauges**: `mcp.<capability>s.discovered` (e.g., `mcp.tools.discovered`).
- **Management Operations**: `mcp.<entity>.operations` (e.g., `mcp.catalog.operations`).

This consistent naming enables easy discovery and filtering of related metrics in monitoring systems.

Sources: [pkg/telemetry/telemetry.go:108-391]()

---

## Debug and Testing

For detailed information on debugging metrics and verifying metric flow, see:

- **Environment Variables**: Set `DOCKER_MCP_TELEMETRY_DEBUG=1` to enable debug logging to stderr [pkg/telemetry/telemetry.go:97-103]().
- **Test Scripts**: Use `docs/telemetry/testing/test-telemetry.sh` for automated testing [docs/telemetry/testing/test-telemetry.sh:1-277]().
- **Collector Configs**: Example OTEL collector configurations for debug and Prometheus output are provided in `docs/telemetry/testing/` [docs/telemetry/testing/otel-collector-config.yaml:1-43]().

The telemetry system includes extensive test coverage showing expected metric behavior and attribute usage in `pkg/telemetry/telemetry_test.go` [pkg/telemetry/telemetry_test.go:45-175]().

Sources: [pkg/telemetry/telemetry.go:97-103](), [docs/telemetry/testing/test-telemetry.sh:1-277](), [pkg/telemetry/telemetry_test.go:45-175]()

---

# Page: Distributed Tracing

# Distributed Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry/README.md](docs/telemetry/README.md)
- [docs/telemetry/testing/otel-collector-config.yaml](docs/telemetry/testing/otel-collector-config.yaml)
- [docs/telemetry/testing/otel-collector-prometheus.yaml](docs/telemetry/testing/otel-collector-prometheus.yaml)
- [docs/telemetry/testing/test-telemetry.sh](docs/telemetry/testing/test-telemetry.sh)
- [pkg/catalog_next/push.go](pkg/catalog_next/push.go)
- [pkg/catalog_next/remove.go](pkg/catalog_next/remove.go)
- [pkg/telemetry/telemetry.go](pkg/telemetry/telemetry.go)
- [pkg/telemetry/telemetry_test.go](pkg/telemetry/telemetry_test.go)
- [pkg/workingset/push.go](pkg/workingset/push.go)
- [pkg/workingset/remove.go](pkg/workingset/remove.go)

</details>



This document describes the distributed tracing system in the MCP Gateway, which provides end-to-end visibility into request flow using OpenTelemetry spans. Distributed tracing captures the execution path of operations as they flow through the gateway to MCP servers, enabling debugging, performance analysis, and understanding of system behavior.

For information about metrics collection, see [9.2 Metrics Reference](). For general telemetry system architecture, see [9.1 Telemetry System]().

---

## OpenTelemetry Integration

The MCP Gateway uses OpenTelemetry for distributed tracing, integrating with the Docker CLI's existing telemetry infrastructure. The telemetry package initializes a global tracer from the OpenTelemetry tracer provider set by the Docker CLI.

### Tracer Initialization

The tracer is initialized in the `Init()` function and stored as a package-level variable:

```go
var tracer trace.Tracer

func Init() {
    // Get tracer from global provider (set by Docker CLI)
    tracer = otel.GetTracerProvider().Tracer(TracerName)
    // ...
}
```
[pkg/telemetry/telemetry.go:27-28](), [pkg/telemetry/telemetry.go:88-91]()

**Key Constants:**
- `TracerName`: `"github.com/docker/mcp-gateway"` - Used to identify MCP Gateway traces in telemetry systems. [pkg/telemetry/telemetry.go:19-20]()
- `ServiceName`: `"docker-mcp-gateway"` - Service name for telemetry. [pkg/telemetry/telemetry.go:16-17]()

The tracer provider is set by the Docker CLI before the gateway runs, ensuring all traces are properly exported to the configured OpenTelemetry collector endpoint. [docs/telemetry/README.md:90-94]()

---

## Span Hierarchy

The gateway creates a hierarchical tree of spans that represents the flow of operations from the client through the gateway to MCP servers and back.

### Complete Span Tree

```mermaid
graph TB
    root["gateway.run<br/>(implicit root)"]
    
    init["mcp.initialize<br/>StartInitializeSpan()"]
    
    listTools["mcp.list.tools<br/>StartListSpan('tools')"]
    listPrompts["mcp.list.prompts<br/>StartListSpan('prompts')"]
    listResources["mcp.list.resources<br/>StartListSpan('resources')"]
    listTemplates["mcp.list.resource_templates<br/>StartListSpan('resource_templates')"]
    
    toolCall["mcp.tool.call<br/>StartToolCallSpan()"]
    promptGet["mcp.prompt.get<br/>StartPromptSpan()"]
    resourceRead["mcp.resource.read<br/>StartResourceSpan()"]
    templateRead["mcp.resource_template.read<br/>StartResourceTemplateSpan()"]
    
    interceptor["mcp.interceptor.{type}<br/>StartInterceptorSpan()"]
    
    command["mcp.command.{path}<br/>StartCommandSpan()"]
    
    root --> init
    root --> listTools
    root --> listPrompts
    root --> listResources
    root --> listTemplates
    root --> toolCall
    root --> promptGet
    root --> resourceRead
    root --> templateRead
    root --> interceptor
    root --> command
    
    toolCall -."executes on"-.-> server["MCP Server"]
    promptGet -."executes on"-.-> server
    resourceRead -."executes on"-.-> server
    templateRead -."executes on"-.-> server
```
Sources: [docs/telemetry/README.md:150-165]()

### Span Relationships

Spans in the hierarchy have the following relationships:

| Parent Span | Child Spans | Purpose |
|-------------|-------------|---------|
| `gateway.run` (implicit) | All gateway operations | Root context for gateway lifetime |
| `mcp.initialize` | None | Standalone span for client initialization |
| `mcp.list.*` | None | Standalone spans for capability discovery |
| `mcp.tool.call` | None | Represents tool execution on server |
| `mcp.prompt.get` | None | Represents prompt retrieval from server |
| `mcp.resource.read` | None | Represents resource read from server |
| `mcp.resource_template.read` | None | Represents template read from server |
| `mcp.interceptor.*` | Wrapped operation | Middleware execution around operations |
| `mcp.command.*` | Varies | CLI command execution |

Sources: [docs/telemetry/README.md:150-165]()

---

## Span Creation Functions

The telemetry package provides dedicated functions for creating spans for each type of operation. All functions follow a consistent pattern: they accept a context and optional attributes, and return a new context with the span and the span itself.

### Span Creation Function Reference

```mermaid
graph LR
    subgraph "Gateway_Operations"
        GatewayOps["Gateway Entry Point"]
    end
    
    subgraph "Span_Creators_in_telemetry.go"
        StartInit["StartInitializeSpan()"]
        StartList["StartListSpan()"]
        StartTool["StartToolCallSpan()"]
        StartPrompt["StartPromptSpan()"]
        StartResource["StartResourceSpan()"]
        StartTemplate["StartResourceTemplateSpan()"]
        StartInterceptor["StartInterceptorSpan()"]
        StartCommand["StartCommandSpan()"]
    end
    
    subgraph "Span_Types"
        SpanInit["mcp.initialize<br/>SpanKind: Server"]
        SpanList["mcp.list.{type}<br/>SpanKind: Server"]
        SpanTool["mcp.tool.call<br/>SpanKind: Client"]
        SpanPrompt["mcp.prompt.get<br/>SpanKind: Client"]
        SpanResource["mcp.resource.read<br/>SpanKind: Client"]
        SpanTemplate["mcp.resource_template.read<br/>SpanKind: Client"]
        SpanInterceptor["mcp.interceptor.{type}<br/>SpanKind: Internal"]
        SpanCommand["mcp.command.{path}<br/>SpanKind: Server"]
    end
    
    GatewayOps --> StartInit
    GatewayOps --> StartList
    GatewayOps --> StartTool
    GatewayOps --> StartPrompt
    GatewayOps --> StartResource
    GatewayOps --> StartTemplate
    GatewayOps --> StartInterceptor
    GatewayOps --> StartCommand
    
    StartInit --> SpanInit
    StartList --> SpanList
    StartTool --> SpanTool
    StartPrompt --> SpanPrompt
    StartResource --> SpanResource
    StartTemplate --> SpanTemplate
    StartInterceptor --> SpanInterceptor
    StartCommand --> SpanCommand
```
Sources: [pkg/telemetry/telemetry.go:399-511]()

### Function Signatures and Usage

#### StartToolCallSpan
Creates a span for tool call operations with `SpanKind.Client`. [pkg/telemetry/telemetry.go:399-408]()
```go
func StartToolCallSpan(ctx context.Context, toolName string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```
The tool name is added as a mandatory attribute `mcp.tool.name`. Additional attributes typically include `mcp.server.origin` and `mcp.server.type`.

#### StartCommandSpan
Creates a span for CLI command execution with `SpanKind.Server`. [pkg/telemetry/telemetry.go:411-422]()
```go
func StartCommandSpan(ctx context.Context, commandPath string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```
The span name is constructed as `"mcp.command." + commandPath`.

#### StartPromptSpan
Creates a span for prompt get operations with `SpanKind.Client`. [pkg/telemetry/telemetry.go:447-455]()
```go
func StartPromptSpan(ctx context.Context, promptName string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

#### StartInitializeSpan
Creates a span for MCP initialize operations with `SpanKind.Server`. [pkg/telemetry/telemetry.go:458-462]()
```go
func StartInitializeSpan(ctx context.Context, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

#### StartListSpan
Creates a span for list operations with `SpanKind.Server`. [pkg/telemetry/telemetry.go:465-475]()
```go
func StartListSpan(ctx context.Context, listType string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

#### StartResourceSpan
Creates a span for resource read operations with `SpanKind.Client`. [pkg/telemetry/telemetry.go:478-486]()
```go
func StartResourceSpan(ctx context.Context, resourceURI string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

#### StartResourceTemplateSpan
Creates a span for resource template operations with `SpanKind.Client`. [pkg/telemetry/telemetry.go:489-497]()
```go
func StartResourceTemplateSpan(ctx context.Context, uriTemplate string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

#### StartInterceptorSpan
Creates a span for interceptor middleware execution with `SpanKind.Internal`. [pkg/telemetry/telemetry.go:500-511]()
```go
func StartInterceptorSpan(ctx context.Context, when, interceptorType string, attrs ...attribute.KeyValue) (context.Context, trace.Span)
```

---

## Span Attributes

Spans capture contextual information through attributes that enable filtering, aggregation, and analysis of traces.

### Standard Span Attributes

| Attribute Key | Value Type | Used In | Purpose |
|--------------|------------|---------|---------|
| `mcp.tool.name` | String | Tool call spans | Name of the tool being executed |
| `mcp.server.origin` | String | Server operation spans | Server handling the operation |
| `mcp.server.name` | String | Server operation spans | Server name from configuration |
| `mcp.server.type` | String | Server operation spans | Transport type: `docker`, `stdio`, `sse`, `unknown` |
| `mcp.client.name` | String | Initialize spans | Name of connecting client (e.g., `claude-ai`) |
| `mcp.client.version` | String | Initialize spans | Version of connecting client |
| `mcp.command.path` | String | Command spans | Full command path (e.g., `docker mcp gateway run`) |
| `mcp.prompt.name` | String | Prompt spans | Name of prompt being retrieved |
| `mcp.resource.uri` | String | Resource spans | URI of resource being read |
| `mcp.resource_template.uri` | String | Template spans | URI template being used |
| `mcp.list.type` | String | List spans | Type being listed: `tools`, `prompts`, `resources`, `resource_templates` |

Sources: [docs/telemetry/README.md:117-145](), [pkg/telemetry/telemetry.go:399-511]()

### Server Lineage Preservation

A critical feature of the tracing system is preserving the origin server for all operations. This allows tracking performance and error patterns by server type. [docs/telemetry/README.md:175-189]()

---

## Span Lifecycle and Usage Patterns

Spans are created at the beginning of an operation and must be ended when the operation completes.

### Standard Usage Pattern

```go
ctx, span := telemetry.StartToolCallSpan(ctx, toolName,
    attribute.String("mcp.server.origin", serverName),
    attribute.String("mcp.server.type", serverType),
)
defer span.End()

// Record errors if they occur
if err != nil {
    span.RecordError(err)
    telemetry.RecordToolError(ctx, span, serverName, serverType, toolName)
    return err
}
```
[pkg/telemetry/telemetry.go:425-444]()

### Error Recording

When operations fail, errors should be recorded on the span using `span.RecordError()`. For tool operations, the `RecordToolError()` helper function also increments the error counter metric. [pkg/telemetry/telemetry.go:425-444]()

---

## Testing and Validation

The telemetry package includes comprehensive tests for span creation and attribute validation in `pkg/telemetry/telemetry_test.go`.

### Test Lifecycle

```mermaid
graph LR
    Test["Test Function"]
    Setup["setupTestTelemetry()"]
    Init["telemetry.Init()"]
    CreateSpan["StartToolCallSpan()"]
    EndSpan["span.End()"]
    Verify["Verify span recorder"]
    
    Test --> Setup
    Setup --> Init
    Init --> CreateSpan
    CreateSpan --> EndSpan
    EndSpan --> Verify
```
Sources: [pkg/telemetry/telemetry_test.go:177-286]()

### Test Utilities

The test suite uses `setupTestTelemetry` to create an in-memory span recorder using `tracetest.NewSpanRecorder()`. [pkg/telemetry/telemetry_test.go:18-43]()

---

## Viewing and Analyzing Traces

Traces are exported to an OpenTelemetry collector. The repository includes test collector configurations.

### OpenTelemetry Collector Configuration

- **Debug Configuration** (`otel-collector-config.yaml`): Outputs all telemetry to console for debugging. [docs/telemetry/testing/otel-collector-config.yaml:1-43]()
- **Prometheus Configuration** (`otel-collector-prometheus.yaml`): Exports metrics to Prometheus. [docs/telemetry/testing/otel-collector-prometheus.yaml:1-45]()

### Testing Traces

The `test-telemetry.sh` script provides an automated way to verify telemetry flow. [docs/telemetry/testing/test-telemetry.sh:112-159]()

---

## Integration with Docker Desktop

The tracing system integrates with Docker Desktop's OpenTelemetry infrastructure. [docs/telemetry/README.md:240-264]()

```mermaid
graph TB
    Gateway["MCP Gateway<br/>telemetry.Init()"]
    GlobalProvider["Docker CLI<br/>Global Tracer Provider"]
    Context["Docker Context<br/>OTEL Configuration"]
    Collector["OTEL Collector<br/>Unix Socket"]
    Desktop["Docker Desktop<br/>Analytics Backend"]
    
    Gateway --> GlobalProvider
    GlobalProvider --> Context
    Context --> Collector
    Collector --> Desktop
```
Sources: [docs/telemetry/README.md:240-264]()

### Debug Mode

Enable debug logging via environment variable:
`export DOCKER_MCP_TELEMETRY_DEBUG=1`
This prints initialization details to `os.Stderr`. [pkg/telemetry/telemetry.go:96-103]()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/catalog.md](docs/catalog.md)
- [docs/mcp-gateway.md](docs/mcp-gateway.md)
- [docs/security.md](docs/security.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [img/enable_toolkit.png](img/enable_toolkit.png)

</details>



This page provides debugging techniques, common error patterns, and troubleshooting workflows for the Docker MCP Gateway. It covers startup diagnostics, tool call debugging, log management, and configuration validation. For observability metrics and telemetry instrumentation, see [Telemetry System](#9.1) and [Metrics Reference](#9.2).

## Gateway Startup Debugging

### Dry-Run Mode for Configuration Validation

The `--dry-run` flag starts the gateway, validates all configuration, pulls Docker images, and lists capabilities without actually listening for client connections. This is the primary tool for diagnosing startup issues.

```bash
# Basic dry-run validation
docker mcp gateway run --dry-run

# Dry-run with verbose output
docker mcp gateway run --dry-run --verbose

# Test specific servers
docker mcp gateway run --dry-run --servers=duckduckgo,github --verbose

# Test with profile
docker mcp gateway run --dry-run --profile=my-profile --verbose
```

When `--dry-run` is set to `true`, the gateway executes all initialization logic but exits before calling the transport-specific server startup methods (stdio/sse/streaming) at [pkg/gateway/run.go:380-382]().

**Sources:** [pkg/gateway/run.go:128-438](), [docs/troubleshooting.md:6-26]()

### Verbose Logging Output

The `--verbose` flag enables detailed logging throughout the gateway lifecycle. This flag is checked at multiple points in the codebase to conditionally output diagnostic information.

```bash
# Enable verbose logging
docker mcp gateway run --verbose

# Combine with log-calls for complete visibility
docker mcp gateway run --verbose --log-calls
```

The `Verbose` option is part of the `gateway.Options` struct at [pkg/gateway/config.go:23]() and is checked throughout the codebase to emit diagnostic messages.

**Key verbose output locations:**
- Configuration reading: [pkg/gateway/configuration.go:217]()
- Server capability discovery: [pkg/gateway/reload.go:29]()
- OAuth provider operations: [pkg/gateway/run.go:330-350]()

**Sources:** [pkg/gateway/config.go:17-42](), [pkg/gateway/run.go:128-438](), [docs/troubleshooting.md:25-25]()

### Understanding Startup Sequence

The following diagram maps the logical startup sequence to the specific implementation logic in `pkg/gateway/run.go`.

**Title: Gateway Run Initialization Flow**
```mermaid
graph TD
    Start["Gateway.Run() [run.go:128]"]
    Init["Initialize telemetry [run.go:130]"]
    LogFile["Setup log file redirection [run.go:133-143]"]
    Embeddings["Initialize embeddings client [run.go:145-172]"]
    Listen["Setup TCP listener if --port set [run.go:208-218]"]
    ReadConfig["configurator.Read() [run.go:221-226]"]
    ParseInterceptors["Parse interceptors [run.go:229-237]"]
    CreateServer["Create mcp.Server [run.go:239-283]"]
    PullVerify["pullAndVerify() [run.go:299-312]"]
    Reload["reloadConfiguration() [run.go:314-316]"]
    OAuth["Start OAuth providers [run.go:321-350]"]
    Watch["Start config watcher [run.go:353-377]"]
    DryRun{"Options.DryRun? [run.go:379]"}
    StartTransport["Start transport (stdio/sse/streaming) [run.go:380-420]"]
    Exit["Exit [run.go:383]"]
    
    Start --> Init
    Init --> LogFile
    LogFile --> Embeddings
    Embeddings --> Listen
    Listen --> ReadConfig
    ReadConfig --> ParseInterceptors
    ParseInterceptors --> CreateServer
    CreateServer --> PullVerify
    PullVerify --> Reload
    Reload --> OAuth
    OAuth --> Watch
    Watch --> DryRun
    DryRun -->|true| Exit
    DryRun -->|false| StartTransport
```

**Sources:** [pkg/gateway/run.go:128-438]()

### Configuration Reading Diagnostics

The gateway logs detailed information about configuration loading at startup. The configuration loading happens in either `FileBasedConfiguration.readOnce()` at [pkg/gateway/configuration.go:215-360]() or `WorkingSetConfiguration.readOnce()` at [pkg/gateway/configuration_workingset.go:55-135]() depending on whether the `profiles` feature is active and `--profile` is used.

**Sources:** [pkg/gateway/configuration.go:215-360](), [pkg/gateway/configuration_workingset.go:55-135](), [pkg/gateway/reload.go:16-34]()

## Tool Call Debugging

### Using CLI Tools Commands

The `docker mcp tools` subcommands provide direct tool inspection and invocation for debugging without requiring a full MCP client integration like Claude or VS Code.

```bash
# List all tools with descriptions
docker mcp tools ls

# List tools in JSON format for detailed inspection
docker mcp tools ls --format=json

# Call a tool directly
docker mcp tools call search query="Docker"

# Call tool with verbose gateway output
docker mcp tools call --verbose search query="Docker"

# Call tool with custom gateway arguments to isolate a server
docker mcp tools call --gateway-arg="--servers=duckduckgo" search query="Docker"
```

The `tools call` command starts a temporary gateway instance, calls the specified tool, and displays the result.

**Sources:** [docs/troubleshooting.md:29-47](), [README.md:163-181]()

### Tool Call Flow Debugging

This diagram bridges the "Natural Language" request space to the "Code Entity" space for a tool call execution.

**Title: MCP Tool Call Execution Path**
```mermaid
graph TD
    Client["AI Client (e.g. Claude Desktop)"]
    Gateway["Gateway.mcpServer [run.go:239]"]
    Middleware["Middleware Chain [run.go:286-295]"]
    TelemetryMw["Telemetry Middleware [interceptors.Callbacks]"]
    ProfileMw["Profile Loading Middleware [run.go:289-291]"]
    SecretMw["Secret Blocking Middleware [--block-secrets]"]
    Handler["Dynamic Tool Handler [dynamic_mcps.go]"]
    DockerServer["Docker Container MCP Server"]
    
    Client -->|"CallTool Request"| Gateway
    Gateway --> Middleware
    Middleware --> TelemetryMw
    TelemetryMw --> ProfileMw
    ProfileMw --> SecretMw
    SecretMw --> Handler
    Handler -->|"if backend tool"| DockerServer
    DockerServer -->|Response| Handler
    Handler --> SecretMw
    SecretMw --> ProfileMw
    ProfileMw --> TelemetryMw
    TelemetryMw --> Gateway
    Gateway -->|Response| Client
```

**Sources:** [pkg/gateway/run.go:239-295](), [pkg/gateway/dynamic_mcps.go:279-336]()

## Log File Management

### Configuring Log Output

The `--log` flag redirects stderr output to a log file while continuing to display output on stderr via a multi-writer.

```bash
# Write logs to file
docker mcp gateway run --log=/var/log/mcp-gateway.log
```

The log file is opened with `os.O_APPEND` mode and uses `io.MultiWriter` to write to both stderr and the file at [pkg/gateway/run.go:133-143]().

**Implementation details:**
- Log file path stored in `Options.LogFilePath` at [pkg/gateway/config.go:39]().
- Uses `log.SetLogWriter()` to redirect global logger output.

**Sources:** [pkg/gateway/run.go:133-143](), [pkg/gateway/config.go:39]()

## Common Errors and Solutions

### Missing Secrets Error

**Error Pattern:**
```
Error: Cannot add server 'github'. Missing required secrets (GITHUB_PERSONAL_ACCESS_TOKEN).
```

**Cause:** Server requires secrets that haven't been configured in Docker Desktop secrets or provided via environment variables.

**Solutions:**
1. Set the secret via CLI: `docker mcp secret set GITHUB_PERSONAL_ACCESS_TOKEN=<value>`
2. Use a fallback `.env` file: `docker mcp gateway run --secrets=docker-desktop:./.env` [docs/mcp-gateway.md:22]()

**Sources:** [pkg/gateway/mcpadd.go:83-189](), [docs/mcp-gateway.md:22-22]()

### Image Pull Failure

**Error Pattern:**
```
Error: Failed to pull image 'docker.io/user/mcp-server:latest'
```

**Cause:** Docker image doesn't exist, network issues, or authentication problems.

**Solutions:**
1. Verify image name: `docker pull <image>`
2. Check network connectivity.
3. If using verified images, ensure `--verify-signatures` is working or try without it at [docs/mcp-gateway.md:110]().

**Sources:** [pkg/gateway/mcpadd.go:191-202](), [docs/mcp-gateway.md:110-110]()

## Configuration Precedence Debugging

The gateway merges configuration from multiple sources. Understanding the precedence is critical for debugging.

| Source | Precedence | Description |
|--------|------------|-------------|
| Command Line Flags | Highest | `--servers`, `--tools`, `--profile` |
| Profile Config | High | Values stored in the profile database (if profiles enabled) |
| `config.yaml` | Medium | Global server configuration and environment variables |
| `registry.yaml` | Low | List of enabled servers (legacy mode) |
| `catalog.yaml` | Lowest | Default server definitions |

**Sources:** [pkg/gateway/configuration.go:367-463](), [docs/mcp-gateway.md:92-113]()

### Watch Mode for Configuration Changes

The `--watch` flag enables automatic configuration reloading when files change at [pkg/gateway/run.go:353-377]().

```bash
# Enable watch mode (auto-reload on config changes)
docker mcp gateway run --watch
```

When changes are detected, the gateway performs a `reloadConfiguration()` call at [pkg/gateway/run.go:314](), which triggers a refresh of all server capabilities.

**Sources:** [pkg/gateway/run.go:353-377](), [docs/mcp-gateway.md:27-29]()

## Environment Variables for Debugging

| Variable | Purpose | Default |
|----------|---------|---------|
| `DOCKER_MCP_IN_CONTAINER` | Bypasses Docker Desktop feature checks; useful for WSL2 or Docker CE. | `0` |
| `DOCKER_MCP_METRICS_INTERVAL` | Controls how often telemetry metrics are exported. | `30s` |
| `CLAUDE_CONFIG_DIR` | Directory for Claude Desktop configuration. | OS-specific |

**Sources:** [README.md:72-77](), [pkg/gateway/run.go:536-541]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/database/README.md](docs/database/README.md)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)

</details>



This page covers the development workflow, build system, testing infrastructure, database management, and CI/CD pipeline for the Docker MCP Gateway project. It provides guidance for contributors on building, testing, and releasing the software.

For deployment instructions, see [Deployment](#11). For detailed build configuration reference, see [Configuration Reference](#13).

---

## Build System Architecture

The build system uses a combination of GNU Make, Docker multi-stage builds, and Docker Bake for cross-platform compilation and image generation.

```mermaid
graph TB
    subgraph "Local Development"
        Make["Makefile"]
        Docker["Dockerfile"]
        Bake["docker-bake.hcl"]
    end
    
    subgraph "Build Targets"
        CLI["docker-mcp CLI Binary"]
        Gateway["mcp-gateway Image"]
        DinD["mcp-gateway-dind Image"]
        Tools["Supporting Tools<br/>jcat, l4proxy, l7proxy, dns-forwarder"]
    end
    
    subgraph "Build Stages"
        Base["base Stage<br/>golang:1.25.5-alpine"]
        Lint["lint Stage<br/>golangci-lint"]
        Test["test Stage<br/>go test"]
        Format["format Stage<br/>goimports, gofumpt"]
        Build["build-docker-mcp Stage"]
        Package["package-docker-mcp Stage"]
    end
    
    subgraph "Outputs"
        Binaries["dist/<br/>Platform Binaries"]
        Images["Docker Images<br/>Registry"]
        Plugin["~/.docker/cli-plugins/<br/>docker-mcp"]
    end
    
    Make --> Docker
    Make --> Bake
    
    Docker --> Base
    Base --> Lint
    Base --> Test
    Base --> Format
    Base --> Build
    Build --> Package
    
    Make -. "make docker-mcp" .-> CLI
    Make -. "make docker-mcp-cross" .-> CLI
    Make -. "make push-mcp-gateway" .-> Gateway
    Make -. "make push-mcp-gateway" .-> DinD
    Bake -. "bake targets" .-> Tools
    
    Package --> Binaries
    Gateway --> Images
    DinD --> Images
    CLI --> Plugin
    
    style Make fill:#e1f5ff
    style Docker fill:#fff4e1
    style Package fill:#ffe1e1
```

**Sources:** [Makefile:1-82](), [Dockerfile:1-171](), [docker-bake.hcl:1-113]()

---

## Local Development Workflow

### Quick Build for Development

The fastest way to build the CLI for local development:

```bash
make docker-mcp
```

This target:
1. Builds the `docker-mcp` binary using `CGO_ENABLED=0` for static linking [Dockerfile:93]().
2. Applies the development version tag (`v0.0.0-dev` by default) [Makefile:3]().
3. Installs the binary to `~/.docker/cli-plugins/docker-mcp` [Makefile:67]().

**Key implementation details:**
- Binary location: `./dist/docker-mcp` (or `.exe` on Windows) [Makefile:65]().
- Installation path determined by OS: `DOCKER_MCP_CLI_PLUGIN_DST` variable [Makefile:10-13]().
- Version is set via Go linker flags: `-X $(MODULE)/cmd/docker-mcp/version.Version=$(DEV_VERSION)` [Makefile:65]().

**Sources:** [Makefile:64-68](), [Dockerfile:93]()

### Platform-Specific Builds

Build for a specific platform:

```bash
make docker-mcp-linux   # Linux amd64 and arm64
make docker-mcp-darwin  # macOS amd64 and arm64
make docker-mcp-windows # Windows amd64 and arm64
```

These targets output binaries to `./dist/<platform>_<arch>/docker-mcp` [Makefile:35-36]().

**Sources:** [Makefile:35-36]()

### Cross-Platform Build

Build binaries for all supported platforms:

```bash
make docker-mcp-cross
```

This builds for `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, `windows/amd64`, and `windows/arm64` [Makefile:33]().

**Sources:** [Makefile:32-33](), [Dockerfile:85-114]()

---

## Database Management

The Gateway uses an embedded SQLite database for managing profiles and catalogs. For a deep dive, see [Database Management](#10.4).

### Schema and Migrations
The database schema is managed via `golang-migrate`. Migrations are embedded in the binary and run automatically on startup [pkg/db/db.go:41-42]().

### Concurrent Access Handling
To prevent race conditions during migration when multiple processes start (e.g., CLI and Gateway), the system uses an OS-level file lock located at `~/.docker/mcp/.mcp-toolkit-migration.lock` [pkg/db/db.go:167-168]().

```mermaid
graph TD
    Start["New() Called"] --> Lock["Acquire File Lock<br/>.mcp-toolkit-migration.lock"]
    Lock --> Check["Check Version & Dirty State"]
    Check --> Migrate["Run mig.Up()"]
    Migrate --> Unlock["Release File Lock"]
    Unlock --> Ready["Database Ready"]
```

**Sources:** [pkg/db/db.go:160-223](), [docs/database/README.md:32-82]()

---

## Testing Strategy

The project maintains a rigorous testing strategy including unit and integration tests. For details, see [Testing Strategy](#10.2).

### Unit Tests
Run via `make test`, which executes `go test -short` inside a Docker container [Dockerfile:69]().

### Integration Tests
Run via `make integration`, which targets functions matching `TestIntegration` [Makefile:62]().

### Migration Tests
Specific tests ensure that concurrent migrations do not result in a "dirty" database state [pkg/db/migration_test.go:89-140]().

**Sources:** [Makefile:58-63](), [pkg/db/migration_test.go:1-252]()

---

## CI/CD Pipeline

The project uses GitHub Actions for continuous validation and deployment. For details, see [CI/CD Pipeline](#10.3).

- **CI Workflow**: Validates PRs by running linting and tests across Linux, Darwin, and Windows [ .github/workflows/ci.yml:12-36]().
- **Main Workflow**: Runs on merges to `main`, performing cross-platform builds and pushing images to Docker Hub [ .github/workflows/main.yml:12-43]().
- **Validate Workflow**: Ensures documentation is up to date with the CLI command structure [ .github/workflows/validate.yml:19-53]().

**Sources:** [.github/workflows/ci.yml:1-36](), [.github/workflows/main.yml:1-43](), [.github/workflows/validate.yml:1-53]()

---

## Documentation Generation

The project auto-generates CLI reference documentation.

Update documentation files locally:
```bash
make docs
```

This uses a custom `docsgen` tool built from `docs/generator/generate.go` to produce Markdown and YAML reference files [Dockerfile:13-17]().

**Sources:** [Makefile:38-44](), [Dockerfile:13-31]()

---

## Child Pages
- [Build System](#10.1) — Explain Makefile targets, Docker build process, and cross-compilation
- [Testing Strategy](#10.2) — Document unit tests, integration tests, and testing infrastructure
- [CI/CD Pipeline](#10.3) — Explain GitHub Actions workflows for CI, release, and validation
- [Database Management](#10.4) — Document SQLite schema, migrations, and DAO layer
- [MCP Protocol SDK](#10.5) — Document the vendored MCP Go SDK and protocol implementation
- [Module Dependencies](#10.6) — List and explain major Go module dependencies

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-bake.hcl](docker-bake.hcl)

</details>



The build system for Docker MCP Gateway provides a unified interface for building, testing, and distributing both the CLI binary (`docker-mcp`) and the gateway container images. It is built on Make, multi-stage Dockerfiles, and Docker Buildx for cross-platform compilation. The system supports local development workflows, CI/CD automation, and production release pipelines.

## Build System Architecture

The build system consists of three primary components: the Makefile for high-level orchestration, a multi-stage Dockerfile for containerized builds, and Docker Bake configurations for image publishing.

### Build System Flow
This diagram illustrates the relationship between the build tools, the Dockerfile stages, and the resulting artifacts.

```mermaid
graph TB
    Developer["Developer"]
    Makefile["Makefile"]
    Dockerfile["Dockerfile"]
    DockerBake["docker-bake.hcl"]
    
    subgraph "Build Artifacts"
        CLIBinary["CLI Binary<br/>docker-mcp"]
        GatewayImage["Gateway Image<br/>docker/mcp-gateway:v2"]
        DindImage["DinD Image<br/>docker/mcp-gateway:dind"]
        ToolImages["Tool Images<br/>l4proxy, l7proxy, dns-forwarder"]
        TarPackages["Tar Packages<br/>*.tar.gz"]
        ModuleImage["Module Image<br/>docker-mcp-cli-desktop-module"]
    end
    
    subgraph "CI Workflows"
        CIPull["ci.yml<br/>PR Validation"]
        CIMain["main.yml<br/>Main Branch"]
        CIValidate["validate.yml<br/>Docs Validation"]
    end
    
    Developer -->|"make docker-mcp"| Makefile
    Developer -->|"make lint"| Makefile
    Developer -->|"make test"| Makefile
    
    Makefile -->|"docker buildx build"| Dockerfile
    Makefile -->|"docker buildx bake"| DockerBake
    
    Dockerfile --> CLIBinary
    Dockerfile --> GatewayImage
    Dockerfile --> DindImage
    
    Makefile -->|"make mcp-package"| TarPackages
    Makefile -->|"make push-module-image"| ModuleImage
    
    DockerBake --> GatewayImage
    DockerBake --> DindImage
    DockerBake --> ToolImages
    
    CIPull -->|"make lint-*"| Makefile
    CIPull -->|"make docker-mcp-*"| Makefile
    CIMain -->|"make docker-mcp-cross"| Makefile
    CIMain -->|"make push-mcp-gateway"| Makefile
    CIValidate --> DockerBake
```

**Sources:** [Makefile:1-82](), [Dockerfile:1-171](), [docker-bake.hcl:1-113]()

## Makefile Targets

The Makefile provides high-level targets for common development and release tasks. It defines build variables and orchestrates Docker Buildx invocations.

### Build Variables

| Variable | Purpose | Default/Source |
|----------|---------|----------------|
| `MODULE` | Go module path | Extracted from `go.mod` [Makefile:1-1]() |
| `GIT_TAG` | Version tag | `git describe` or commit hash [Makefile:2-2]() |
| `DEV_VERSION` | Development version | Last tag + `-dev` suffix [Makefile:3-3]() |
| `GO_LDFLAGS` | Linker flags | Sets version in binary [Makefile:4-4]() |
| `DOCKER_MCP_PLUGIN_BINARY` | Binary name | `docker-mcp` [Makefile:6-6]() |
| `DOCKER_MCP_CLI_PLUGIN_DST` | Install path | `~/.docker/cli-plugins/` [Makefile:10-13]() |

**Sources:** [Makefile:1-17]()

### Development Targets

The following diagram maps Makefile targets to the underlying Dockerfile stages and local Go commands.

```mermaid
graph LR
    format["make format"]
    lint["make lint"]
    lintPlatform["make lint-&lt;platform&gt;"]
    test["make test"]
    integration["make integration"]
    dockerMcp["make docker-mcp"]
    
    format -->|"target=format"| Dockerfile["Dockerfile"]
    lint -->|"target=lint"| Dockerfile
    lintPlatform -->|"target=lint"| Dockerfile
    test -->|"target=test"| Dockerfile
    integration -->|"go test"| LocalGo["Local Go"]
    dockerMcp -->|"go build"| LocalGo
    dockerMcp -->|"installs to"| PluginDir["DOCKER_MCP_CLI_PLUGIN_DST"]
```

**Sources:** [Makefile:19-68]()

*   **`make format`**: Runs `goimports` and `gofumpt` on all source files using the `format` Dockerfile stage [Makefile:19-20](). Output is extracted to the local filesystem.
*   **`make lint`**: Executes `golangci-lint` across all platforms (linux, darwin, windows) using the `lint` Dockerfile stage [Makefile:22-23](). Platform-specific linting uses `make lint-<platform>` [Makefile:25-26]().
*   **`make test`**: Runs unit tests via the `test` Dockerfile stage with `CGO_ENABLED=0` and `--short` flag [Makefile:58-59](), [Dockerfile:62-70]().
*   **`make integration`**: Runs integration tests locally using `go test -count=1 ./... -run 'TestIntegration'` [Makefile:61-62]().
*   **`make docker-mcp`**: Builds the CLI binary locally with CGO disabled, sets version to `DEV_VERSION`, and installs it to the Docker CLI plugin directory [Makefile:64-68]().

**Sources:** [Makefile:19-26](), [Makefile:58-68](), [Dockerfile:50-60](), [Dockerfile:62-84]()

### Release Targets

Release targets focus on cross-platform distribution and image publishing.

*   **`make docker-mcp-cross`**: Builds the CLI binary for all supported platforms using Docker Buildx with the `package-docker-mcp` target [Makefile:32-33](). Produces binaries in `./dist`.
*   **`make mcp-package`**: Creates compressed tar archives from the cross-compiled binaries in `dist/` [Makefile:50-57]().
*   **`make push-module-image`**: Packages the cross-compiled binaries into a Docker Desktop module image and pushes it to Docker Hub [Makefile:45-48]().
*   **`make push-mcp-gateway`**: Builds and pushes the `mcp-gateway` and `mcp-gateway-dind` images using Docker Bake [Makefile:69-70]().

**Sources:** [Makefile:32-80](), [docker-bake.hcl:77-95]()

## Multi-Stage Dockerfile

The Dockerfile defines multiple build stages for different purposes: linting, testing, building binaries, and creating runtime images. Each stage is optimized with build caches.

### Stage Hierarchy
This diagram shows how Dockerfile stages inherit from each other and which binaries they produce.

```mermaid
graph TB
    subgraph "Base Stages"
        base["base [golang:alpine]"]
        lintBase["lint-base [golangci-lint]"]
    end
    
    subgraph "Quality & Docs"
        lint["lint [golangci-lint run]"]
        test["test [go test]"]
        docsGen["docs-gen [build docsgen]"]
        docsBuild["docs-build [exec docsgen]"]
    end
    
    subgraph "Binary Compilation"
        buildMcp["build-docker-mcp [go build cmd/docker-mcp]"]
        buildGateway["build-mcp-gateway [go build cmd/docker-mcp]"]
        buildBridge["build-mcp-bridge [go build tools/docker-mcp-bridge]"]
    end
    
    subgraph "Final Artifacts"
        packageMcp["package-docker-mcp [scratch]"]
        mcpGateway["mcp-gateway [alpine]"]
        mcpGatewayDind["mcp-gateway-dind [dind]"]
    end
    
    base --> docsGen
    docsGen --> docsBuild
    
    lintBase --> lint
    base --> lint
    base --> test
    
    base --> buildMcp
    buildMcp --> packageMcp
    
    base --> buildGateway
    base --> buildBridge
    buildGateway --> mcpGateway
    buildBridge --> mcpGateway
    mcpGateway --> mcpGatewayDind
```

**Sources:** [Dockerfile:1-171]()

### Key Build Stages

*   **`lint`**: Runs `golangci-lint` with a 30-minute timeout. Uses build caches for Go modules and lint results [Dockerfile:50-60]().
*   **`test`**: Executes `go test -short` with CGO disabled [Dockerfile:62-70]().
*   **`build-docker-mcp`**: Builds the CLI binary with `-trimpath` and stripped symbols (`-s -w`). Passes `GO_LDFLAGS` for version injection [Dockerfile:85-93]().
*   **`mcp-gateway`**: Gateway runtime image based on `alpine:3.23`. Includes `docker-cli`, `socat`, and `jq` [Dockerfile:130-136]().
*   **`mcp-gateway-dind`**: Docker-in-Docker gateway image. Includes a custom `/run.sh` script to start the Docker daemon before launching the gateway [Dockerfile:138-171]().

**Sources:** [Dockerfile:50-171]()

## Docker Bake Configuration

The `docker-bake.hcl` file defines targets for building and publishing container images using Docker Buildx Bake. It provides consistent multi-platform builds with attestation and SBOM support.

### Bake Targets

| Target | Context | Output Image | Purpose |
|--------|---------|--------------|---------|
| `mcp-gateway` | `.` | `docker/mcp-gateway:v2` | Primary gateway image [docker-bake.hcl:77-86]() |
| `mcp-gateway-dind` | `.` | `docker/mcp-gateway:dind` | DinD gateway variant [docker-bake.hcl:88-95]() |
| `l4proxy` | `tools/l4proxy` | `docker/mcp-l4proxy:v1` | Layer 4 proxy [docker-bake.hcl:59-63]() |
| `l7proxy` | `tools/l7proxy` | `docker/mcp-l7proxy:v1` | Layer 7 proxy [docker-bake.hcl:65-69]() |
| `validate-docs` | `.` | `type=cacheonly` | Validates docs match code [docker-bake.hcl:97-104]() |

**Sources:** [docker-bake.hcl:1-113]()

## Cross-Platform Compilation

The build system supports compilation for six platform combinations: `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, `windows/amd64`, and `windows/arm64` [Makefile:32-33]().

The cross-compilation process uses the Dockerfile `build-docker-mcp` stage which receives `TARGETOS` and `TARGETARCH` as build arguments from Buildx [Dockerfile:85-93](). Static binaries are produced by setting `CGO_ENABLED=0`.

**Sources:** [Makefile:32-36](), [Dockerfile:85-114]()

## CI/CD Integration

The build system integrates with three GitHub Actions workflows:

1.  **`ci.yml`**: Runs on pull requests. Executes linting and tests across a matrix of platforms (`linux`, `darwin`, `windows`) [.github/workflows/ci.yml:1-36]().
2.  **`main.yml`**: Runs on pushes to the `main` branch. Performs cross-platform builds and pushes images to Docker Hub using `make push-mcp-gateway` [.github/workflows/main.yml:1-43]().
3.  **`validate.yml`**: Validates that generated documentation is up-to-date using `docker bake validate-docs` [.github/workflows/validate.yml:1-53]().

**Sources:** [.github/workflows/ci.yml:1-36](), [.github/workflows/main.yml:1-43](), [.github/workflows/validate.yml:1-53]()

## Build Cache Strategy

The build system extensively uses build caches to optimize build times. Caches are configured using `--mount=type=cache` in Dockerfile RUN instructions:

*   **Go modules**: `/go/pkg/mod` [Dockerfile:55-55](), [Dockerfile:66-66](), [Dockerfile:91-91]()
*   **Go build**: `/root/.cache/go-build` [Dockerfile:56-56](), [Dockerfile:67-67](), [Dockerfile:92-92]()
*   **golangci-lint**: `/root/.cache/golangci-lint` [Dockerfile:57-57]()

**Sources:** [Dockerfile:50-93]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [cmd/docker-mcp/version/version.go](cmd/docker-mcp/version/version.go)
- [docs/generator/generate.go](docs/generator/generate.go)
- [pkg/desktop/raw_client.go](pkg/desktop/raw_client.go)
- [pkg/desktop/raw_client_test.go](pkg/desktop/raw_client_test.go)
- [pkg/elicitation_integration_test.go](pkg/elicitation_integration_test.go)
- [pkg/integration_test.go](pkg/integration_test.go)
- [pkg/long_lived_integration_test.go](pkg/long_lived_integration_test.go)
- [pkg/proxy_integration_test.go](pkg/proxy_integration_test.go)
- [pkg/remote_headers_integration_test.go](pkg/remote_headers_integration_test.go)
- [pkg/toollist_notifications_integration_test.go](pkg/toollist_notifications_integration_test.go)
- [test/servers/elicit/Dockerfile](test/servers/elicit/Dockerfile)
- [test/servers/elicit/server.go](test/servers/elicit/server.go)

</details>



This page describes the multi-layered validation strategy for the `docker/mcp-gateway` repository, covering unit tests, integration tests, linting, code formatting, and documentation validation. For information about the CI/CD pipeline that executes these validations automatically, see [10.3](). For the broader build system that hosts the Docker-based validation stages, see [10.1]().

---

## Overview

The codebase employs a comprehensive validation strategy with five distinct layers:

| Validation Layer | Make Target | Execution Environment | Purpose |
|---|---|---|---|
| Unit Tests | `make test` | Docker BuildKit (`test` stage) | Fast, isolated tests with no external dependencies |
| Integration Tests | `make integration` | Local Go toolchain | Tests requiring Docker daemon and host resources |
| Linting | `make lint` | Docker BuildKit (`lint` stage) | Code quality checks via `golangci-lint` |
| Code Formatting | `make format` | Docker BuildKit (`do-format` stage) | Enforce consistent code style with `goimports` and `gofumpt` |
| Documentation Validation | `docker buildx bake validate-docs` | Docker BuildKit (`docs-validate` stage) | Verify generated CLI documentation is up-to-date |

All validation layers except integration tests execute inside Docker BuildKit stages, providing reproducible, platform-independent validation environments.

---

## Unit Tests

### Execution Mechanism

The `make test` target invokes `docker buildx build` targeting the `test` stage in the `Dockerfile`. The `test` stage inherits from the `base` stage, which provides Go 1.25.5 on Alpine Linux.

The executed test command is:

```bash
CGO_ENABLED=0 go test -short --count=1 -v ./...
```

The `-short` flag is critical as it skips tests that call `testing.Short()`, which are typically reserved for the integration suite or long-running resource tests [pkg/integration_test.go:27-30]().

### BuildKit Caching Strategy

The `test` stage leverages persistent caches to optimize performance:
- `/go/pkg/mod` — Persistent cache for downloaded Go modules.
- `/root/.cache/go-build` — Persistent cache for compiled Go artifacts.

**Unit Test Execution Flow**

```mermaid
flowchart TD
    makeTest["make test"] --> dockerBuild["docker buildx build --target=test"]
    dockerBuild --> testStage["test stage"]
    
    testStage --> mountSource["--mount=target=. (source code)"]
    testStage --> mountModCache["--mount=type=cache target=/go/pkg/mod"]
    testStage --> mountBuildCache["--mount=type=cache target=/root/.cache/go-build"]
    
    mountSource --> goTest["CGO_ENABLED=0 go test -short --count=1 -v ./..."]
    
    goTest --> discoverPkgs["Discover all packages matching ./..."]
    discoverPkgs --> filterShort["Filter: skip tests calling t.Short()"]
    filterShort --> runTests["Execute unit tests"]
```

Sources: [pkg/integration_test.go:27-30]().

---

## Integration Tests

### Execution Mechanism

The `make integration` target executes tests directly on the host using the local Go toolchain:

```bash
go test -count=1 ./... -run 'TestIntegration'
```

Integration tests are identified by the `thisIsAnIntegrationTest(t)` helper, which skips execution if the `-short` flag is provided [pkg/integration_test.go:25-30]().

### Core Integration Utilities

Integration tests utilize several key functions to orchestrate the environment:
- `runDockerMCP(t, args...)`: Executes the `docker mcp` command as a subprocess and captures output [pkg/integration_test.go:32-41]().
- `writeFile(t, parent, name, content)`: Manages temporary configuration files, such as `config.yaml` or `.env` secrets [pkg/integration_test.go:43-48]().
- `createClickhouseCatalogFile(t, tempDir)`: Generates a mock catalog for testing server resolution and tool calls [pkg/integration_test.go:51-129]().

### Key Integration Scenarios

#### 1. Server & Tool Execution
Tests like `TestIntegrationCallToolClickhouse` verify the end-to-end flow of resolving a server from a catalog, injecting secrets from a file, and successfully calling an MCP tool [pkg/integration_test.go:168-189]().

#### 2. Container Lifecycle
The suite validates how the gateway manages Docker containers for MCP servers:
- **Short-lived**: `TestIntegrationShortLivedContainerCloses` ensures containers are removed after a tool call if not marked long-lived [pkg/long_lived_integration_test.go:76-110]().
- **Long-lived**: `TestIntegrationLongLivedServerStaysRunning` verifies containers persist when the `--long-lived` flag or catalog property is set [pkg/long_lived_integration_test.go:112-144]().

#### 3. Proxy Support
The `pkg/proxy_integration_test.go` suite uses `docker compose` to spin up a local Squid proxy to verify that the gateway respects `HTTP_PROXY` environment variables when fetching catalogs [pkg/proxy_integration_test.go:16-122]().

#### 4. Dynamic Tool Notifications
`TestIntegrationToolListChangeNotifications` verifies that the gateway correctly handles `notifications/initialized` and `notifications/tool_list_changed` from servers, allowing dynamic tools to appear in the client's tool list [pkg/toollist_notifications_integration_test.go:83-213]().

**Integration Test Component Interaction**

```mermaid
flowchart TD
    subgraph "Host Space"
        TestInteg["TestIntegrationCallToolClickhouse"]
        DockerCLI["docker mcp (subprocess)"]
        LocalFS["TempDir / config.yaml / .env"]
    end

    subgraph "Code Entity Space"
        runDockerMCP["runDockerMCP() [pkg/integration_test.go:32]"]
        writeFile["writeFile() [pkg/integration_test.go:43]"]
        NewStdioCmdClient["NewStdioCmdClient() [pkg/mcp/client.go]"]
    end

    subgraph "External Entities"
        DockerDaemon["/var/run/docker.sock"]
        MCPServer["MCP Server Container (e.g., elicit:latest)"]
    end

    TestInteg --> writeFile
    writeFile --> LocalFS
    TestInteg --> runDockerMCP
    runDockerMCP --> DockerCLI
    DockerCLI --> NewStdioCmdClient
    NewStdioCmdClient --> DockerDaemon
    DockerDaemon --> MCPServer
```

Sources: [pkg/integration_test.go:32-189](), [pkg/long_lived_integration_test.go:76-144](), [pkg/proxy_integration_test.go:16-122](), [pkg/toollist_notifications_integration_test.go:83-213]().

---

## Desktop Client Testing

The `pkg/desktop` package contains specialized tests for the `RawClient`, which communicates with the Docker Desktop backend via a Unix domain socket or named pipe.

### RawClient Mocking
The `newTestClient` helper in `pkg/desktop/raw_client_test.go` allows testing HTTP communication by hijacking the `DialContext` to point to a local `httptest.Server` [pkg/desktop/raw_client_test.go:13-32]().

Tests cover:
- **GET/POST Success**: Validating JSON unmarshaling into result structs [pkg/desktop/raw_client_test.go:41-60]().
- **Error Handling**: Ensuring non-2xx status codes are converted into descriptive Go errors, parsing JSON error messages where available [pkg/desktop/raw_client_test.go:62-100]().
- **Proxy Transport**: `ProxyTransport()` logic is tested to ensure it respects `HTTP_PROXY` environment variables before falling back to Docker Desktop's internal proxy [pkg/desktop/raw_client.go:30-57]().

**Desktop Client Data Flow**

```mermaid
sequenceDiagram
    participant Test as TestGet_Success [pkg/desktop/raw_client_test.go]
    participant RC as RawClient [pkg/desktop/raw_client.go]
    participant TS as httptest.Server
    
    Test->>RC: Get(ctx, "/test", &result)
    RC->>RC: http.NewRequestWithContext [pkg/desktop/raw_client.go:97]
    RC->>TS: client.Do(req) via DialContext [pkg/desktop/raw_client_test.go:22]
    TS-->>RC: HTTP 200 OK {"key": "value"}
    RC->>RC: json.Unmarshal(buf, &v) [pkg/desktop/raw_client.go:125]
    RC-->>Test: return nil (success)
```

Sources: [pkg/desktop/raw_client.go:30-125](), [pkg/desktop/raw_client_test.go:13-100]().

---

## Documentation Validation

The repository ensures that the CLI reference documentation remains in sync with the actual `cobra.Command` definitions.

### Docs Generator
The `docs/generator/generate.go` file defines a utility that uses `github.com/docker/cli-docs-tool` to traverse the command tree [docs/generator/generate.go:26-67]().

### Validation Logic
The `docs-validate` stage in the Dockerfile:
1. Runs the generator to produce fresh Markdown/YAML files.
2. Uses `git status --porcelain` to check for diffs against the committed files in `docs/generator/reference/`.
3. Fails the build if any discrepancies are found, forcing developers to run `make docs`.

Sources: [docs/generator/generate.go:26-67]().

---

## Test Infrastructure Summary

| Component | File Path | Role |
|---|---|---|
| **Integration Helpers** | `pkg/integration_test.go` | Subprocess management and filesystem setup |
| **Proxy Test Data** | `test/testdata/proxy/` | Docker Compose files for Squid proxy testing |
| **Test Servers** | `test/servers/elicit/` | Mock MCP servers used to test dynamic capabilities [test/servers/elicit/server.go:18-151]() |
| **Desktop Mocking** | `pkg/desktop/raw_client_test.go` | HTTP hijacking for Docker Desktop backend tests |

Sources: [pkg/integration_test.go:1-189](), [test/servers/elicit/server.go:18-151](), [pkg/desktop/raw_client_test.go:1-100]().

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-bake.hcl](docker-bake.hcl)

</details>



## Purpose and Scope

This document explains the CI/CD pipeline for the Docker MCP Gateway project, which validates pull requests and publishes artifacts on main branch merges. The pipeline uses GitHub Actions for orchestration, Docker multi-stage builds for compilation, and Docker Bake for multi-platform image building.

For build system internals, see [Build System](#10.1). For deployment configurations, see [Deployment](#11).

---

## GitHub Actions Workflows

The project uses three primary GitHub Actions workflows that trigger different build and validation processes.

### PR Validation Workflow

The [.github/workflows/ci.yml:1-36]() workflow runs on every pull request and validates code quality across multiple platforms using a matrix strategy.

**Workflow Structure:**

```mermaid
graph TD
    PR["Pull Request Event"]
    Matrix["Matrix Strategy"]
    Linux["Platform: linux"]
    Darwin["Platform: darwin"]
    Windows["Platform: windows"]
    
    Checkout["Checkout code<br/>actions/checkout@v6"]
    QEMU["Setup QEMU<br/>docker/setup-qemu-action@v3"]
    Buildx["Setup Docker Buildx<br/>docker/setup-buildx-action@v3"]
    
    Lint["make lint-platform"]
    Test["make test<br/>(linux only)"]
    Build["make docker-mcp-platform"]
    
    PR --> Matrix
    Matrix --> Linux
    Matrix --> Darwin
    Matrix --> Windows
    
    Linux --> Checkout
    Darwin --> Checkout
    Windows --> Checkout
    
    Checkout --> QEMU
    QEMU --> Buildx
    Buildx --> Lint
    Lint --> Test
    Test --> Build
    
    style Matrix fill:#f9f9f9
    style Test fill:#f9f9f9
```

**Sources:** [.github/workflows/ci.yml:1-36]()

**Key Characteristics:**

| Stage | Purpose | Platforms | Notes |
|-------|---------|-----------|-------|
| Lint | Code quality validation | linux, darwin, windows | Uses `golangci-lint` via Docker stage |
| Test | Unit test execution | linux only | Runs `go test -short` |
| Build | Binary compilation | All platforms | Cross-compiles CLI for amd64+arm64 |

The workflow uses [docker/setup-qemu-action@v3](.github/workflows/ci.yml:20-21)() and [docker/setup-buildx-action@v3](.github/workflows/ci.yml:23-25)() to enable cross-platform builds on the GitHub Actions runner.

**Sources:** [.github/workflows/ci.yml:6-36]()

### Documentation Validation Workflow

The [.github/workflows/validate.yml:1-53]() workflow validates that CLI reference documentation is up-to-date. It runs on pull requests, pushes to `main`, and version tag pushes.

**Trigger Conditions:**

| Event | Condition |
|-------|-----------|
| `workflow_dispatch` | Manual trigger |
| `push` | `main` branch or `v*` tags |
| `pull_request` | All PRs |

A `concurrency` group keyed on `${{ github.workflow }}-${{ github.ref }}` cancels any in-progress run for the same ref [.github/workflows/validate.yml:6-9]().

**Workflow Jobs:**

The workflow uses two jobs in sequence [.github/workflows/validate.yml:20-53]():

1. **prepare** — Uses `docker/bake-action/subaction/list-targets@v6` to enumerate targets in the `validate-docs` bake group [.github/workflows/validate.yml:29-33](). Outputs the target list as JSON.
2. **validate** — For each target from the prepare step, runs `docker/bake-action@v6` with `buildkitd-flags: --debug` [.github/workflows/validate.yml:45-53](). Uses a `fail-fast: false` matrix so all targets run even if one fails.

**Documentation Validation Flow:**

```mermaid
graph TD
    PrepareJob["prepare job"]
    ListTargets["docker/bake-action/subaction/list-targets\ntarget: validate-docs"]
    TargetsOutput["outputs.targets (JSON)"]
    ValidateJob["validate job"]
    BakeAction["docker/bake-action@v6"]
    DockerStage["Dockerfile: docs-validate stage"]
    GitDiff["git status check\non docs/generator/reference"]
    Result["Cache-only output\n(exit 1 if diff detected)"]

    PrepareJob --> ListTargets
    ListTargets --> TargetsOutput
    TargetsOutput -->|"matrix.target"| ValidateJob
    ValidateJob --> BakeAction
    BakeAction --> DockerStage
    DockerStage --> GitDiff
    GitDiff --> Result
```

**Sources:** [.github/workflows/validate.yml:1-53](), [docker-bake.hcl:97-104](), [Dockerfile:35-48]()

The `validate-docs` bake target [docker-bake.hcl:97-104]() uses `output = ["type=cacheonly"]`, meaning no filesystem artifact is produced — only the exit code determines success or failure.

**Sources:** [.github/workflows/validate.yml:1-53](), [docker-bake.hcl:97-104]()

---

### Main Branch Publishing Workflow

The [.github/workflows/main.yml:1-43]() workflow runs on pushes to the `main` branch and performs full validation, building, and image publishing.

**Workflow Structure:**

```mermaid
graph TD
    Push["Push to main"]
    Checkout["Checkout code"]
    QEMU["Setup QEMU"]
    Buildx["Setup Docker Buildx"]
    Lint["make lint<br/>All platforms"]
    Test["make test"]
    Build["make docker-mcp-cross<br/>6 platforms"]
    Login["Docker Hub Login<br/>docker/login-action@v3"]
    Push_Gateway["make push-mcp-gateway"]
    
    Push --> Checkout
    Checkout --> QEMU
    QEMU --> Buildx
    Buildx --> Lint
    Lint --> Test
    Test --> Build
    Build --> Login
    Login --> Push_Gateway
    
    style Login fill:#f9f9f9
    style Push_Gateway fill:#f9f9f9
```

**Sources:** [.github/workflows/main.yml:1-43]()

**Authentication:**

The workflow authenticates to Docker Hub using organization secrets:
- `DOCKERPUBLICBOT_USERNAME` - Docker Hub username (from vars) [.github/workflows/main.yml:38]()
- `DOCKERPUBLICBOT_WRITE_PAT` - Personal access token (from secrets) [.github/workflows/main.yml:39]()

These credentials are configured at [.github/workflows/main.yml:35-39]().

**Differences from PR Workflow:**

| Aspect | PR Workflow | Main Workflow |
|--------|-------------|---------------|
| Lint platforms | Matrix (individual) | All platforms combined |
| Build targets | Platform-specific | Cross-platform (all 6) |
| Docker Hub push | No | Yes |
| Trigger | `pull_request` event | `push` to `main` |

**Sources:** [.github/workflows/main.yml:6-43](), [.github/workflows/ci.yml:6-8]()

---

## Build Stages

The Dockerfile defines multiple build stages that are orchestrated by the Makefile and docker-bake.hcl configuration.

### Linting and Code Quality

**Lint Stage Diagram:**

```mermaid
graph LR
    LintBase["lint-base<br/>golangci/golangci-lint:v2.8.0-alpine"]
    Base["base<br/>golang:1.25.5-alpine"]
    Lint["lint stage"]
    
    Cache1["Cache: /go/pkg/mod"]
    Cache2["Cache: /root/.cache/go-build"]
    Cache3["Cache: /root/.cache/golangci-lint"]
    
    LintBase -->|"Copy golangci-lint binary"| Lint
    Base -->|"Base image"| Lint
    
    Lint --> Cache1
    Lint --> Cache2
    Lint --> Cache3
    
    Lint -->|"golangci-lint run ./..."| Output["Exit code"]
```

**Sources:** [Dockerfile:6-6](), [Dockerfile:50-60]()

The `lint` stage [Dockerfile:50-60]() uses `golangci-lint --timeout 30m0s run ./...` with platform-specific compilation via `TARGETOS` and `TARGETARCH` build arguments. The stage leverages three build cache mounts to accelerate subsequent runs [Dockerfile:54-57]():

- `/go/pkg/mod` - Go module cache
- `/root/.cache/go-build` - Go build cache  
- `/root/.cache/golangci-lint` - Linter cache

**Sources:** [Dockerfile:54-60]()

### Test Execution

The `test` stage [Dockerfile:62-70]() runs unit tests with caching:

```bash
CGO_ENABLED=0 go test -short --count=1 -v ./...
```

The `--count=1` flag [Dockerfile:69]() disables test caching to ensure fresh results, while `-short` skips long-running tests. The stage uses `CGO_ENABLED=0` for static binary compilation.

**Sources:** [Dockerfile:62-70]()

### CLI Binary Compilation

**Binary Build Flow:**

```mermaid
graph TD
    BuildStage["build-docker-mcp"]
    BinaryUnix["binary-docker-mcp-unix"]
    BinaryDarwin["binary-docker-mcp-darwin"]
    BinaryLinux["binary-docker-mcp-linux"]
    BinaryWindows["binary-docker-mcp-windows"]
    BinaryFinal["binary-docker-mcp<br/>(platform-specific)"]
    Package["package-docker-mcp"]
    
    BuildArgs["Build Args:<br/>TARGETOS<br/>TARGETARCH<br/>GO_LDFLAGS<br/>DOCKER_MCP_PLUGIN_BINARY"]
    
    BuildArgs --> BuildStage
    
    BuildStage -->|"go build -trimpath -ldflags"| BinaryUnix
    BinaryUnix --> BinaryDarwin
    BinaryUnix --> BinaryLinux
    BinaryWindows --> BinaryFinal
    BinaryDarwin --> BinaryFinal
    BinaryLinux --> BinaryFinal
    
    BinaryFinal --> Package
    
    style BinaryFinal fill:#f9f9f9
```

**Sources:** [Dockerfile:85-114]()

The `build-docker-mcp` stage [Dockerfile:85-93]() compiles the CLI binary with:

```bash
CGO_ENABLED=0 GOOS=${TARGETOS} GOARCH=${TARGETARCH} \
  go build -trimpath -ldflags "-s -w ${GO_LDFLAGS}" \
  -o /out/${DOCKER_MCP_PLUGIN_BINARY} ./cmd/docker-mcp
```

**Linker Flags:**

- `-s -w` - Strip debug information and symbol tables [Dockerfile:93]()
- `${GO_LDFLAGS}` - Includes version information from `MODULE/cmd/docker-mcp/version.Version=$(GIT_TAG)` [Makefile:4]()

The version is injected via [Makefile:1-4]():

```makefile
MODULE := $(shell sh -c "awk '/^module/ { print \$$2 }' go.mod")
GIT_TAG ?= $(shell git describe --tags --exact-match HEAD 2>/dev/null || git rev-parse HEAD)
GO_LDFLAGS = -X $(MODULE)/cmd/docker-mcp/version.Version=$(GIT_TAG)
```

**Sources:** [Dockerfile:85-93](), [Makefile:1-4]()

**Platform-Specific Binary Stages:**

The Dockerfile uses multi-stage builds to handle platform differences [Dockerfile:95-107]():

- `binary-docker-mcp-unix` - Base for Darwin and Linux (no changes) [Dockerfile:95-97]()
- `binary-docker-mcp-darwin` - Inherits from unix [Dockerfile:99]()
- `binary-docker-mcp-linux` - Inherits from unix [Dockerfile:101]()
- `binary-docker-mcp-windows` - Adds `.exe` extension [Dockerfile:103-105]()

The final `binary-docker-mcp` stage [Dockerfile:107]() selects the appropriate variant based on `$TARGETOS`.

**Sources:** [Dockerfile:95-107]()

### Container Image Building

**Gateway Image Build:**

```mermaid
graph TD
    BuildGateway["build-mcp-gateway<br/>golang:1.25.5-alpine"]
    BuildBridge["build-mcp-bridge<br/>golang:1.25.5-alpine"]
    Alpine["alpine:3.23"]
    
    GatewayBinary["/docker-mcp"]
    BridgeBinary["/docker-mcp-bridge"]
    
    FinalGateway["mcp-gateway image"]
    
    BuildGateway -->|"go build ./cmd/docker-mcp"| GatewayBinary
    BuildBridge -->|"go build ./tools/docker-mcp-bridge"| BridgeBinary
    
    Alpine --> FinalGateway
    GatewayBinary --> FinalGateway
    BridgeBinary -->|"Copy to /misc/"| FinalGateway
    
    DockerCLI["docker-cli"]
    Socat["socat"]
    JQ["jq"]
    
    DockerCLI --> FinalGateway
    Socat --> FinalGateway
    JQ --> FinalGateway
    
    FinalGateway -->|"ENTRYPOINT"| EntryCmd["/docker-mcp gateway run"]
```

**Sources:** [Dockerfile:118-136]()

The `mcp-gateway` image [Dockerfile:130-136]() includes:

- **Base**: `alpine:3.23` with SHA256 digest pinning [Dockerfile:130]()
- **Runtime tools**: `docker-cli`, `socat`, `jq` via apk [Dockerfile:131]()
- **Binaries**: `/docker-mcp` (main gateway) [Dockerfile:136](), `/misc/docker-mcp-bridge` (bridge utility) [Dockerfile:133]()
- **Environment**: `DOCKER_MCP_IN_CONTAINER=1` [Dockerfile:134]()
- **Entrypoint**: `["/docker-mcp", "gateway", "run"]` [Dockerfile:135]()

**Sources:** [Dockerfile:130-136]()

**DinD Image Build:**

The `mcp-gateway-dind` image [Dockerfile:143-171]() extends Docker-in-Docker with:

1. Base from `docker:dind` with cleanup of unnecessary plugins [Dockerfile:138-141]()
2. Addition of `socat` and `jq` packages [Dockerfile:145]()
3. Copy of `/docker-mcp` binary from the `mcp-gateway` stage [Dockerfile:146]()
4. Custom startup script at `/run.sh` [Dockerfile:147-168]()

**Startup Script Logic:**

The `/run.sh` script [Dockerfile:147-167]() manages the background `dockerd` process and waits for it to be ready before launching the gateway.

```bash
echo "Starting dockerd..."
export TINI_SUBREAPER=1
export DOCKER_DRIVER=vfs
dockerd-entrypoint.sh dockerd &

until docker info > /dev/null 2>&1
do
echo "Waiting for dockerd..."
sleep 1
done
echo "Detected dockerd ready for work!"

export DOCKER_MCP_IN_CONTAINER=1
export DOCKER_MCP_IN_DIND=1
echo "Starting MCP Gateway on port $PORT..."
exec /docker-mcp gateway run --port=$PORT "$@"
```

**Sources:** [Dockerfile:138-171]()

### Documentation Generation

The documentation stages [Dockerfile:12-48]() generate CLI reference documentation in multiple formats:

1. **docs-gen**: Compiles the documentation generator from `docs/generator/generate.go` [Dockerfile:13-17]()
2. **docs-build**: Runs generator with `DOCS_FORMATS` (default: "md,yaml") [Dockerfile:19-30]()
3. **docs-update**: Outputs generated docs to scratch [Dockerfile:32-33]()
4. **docs-validate**: Verifies docs are up-to-date via git diff [Dockerfile:35-48]()

The validation stage [Dockerfile:43-47]() fails CI if documentation is out of sync with code by checking `git status --porcelain -- docs/generator/reference`.

**Sources:** [Dockerfile:12-48]()

---

## Build Orchestration

### Makefile Targets

The Makefile provides high-level build commands that invoke Docker builds with appropriate configurations.

**Core Makefile Targets:**

| Target | Purpose | Command |
|--------|---------|---------|
| `format` | Format code | `docker buildx build --target=format` [Makefile:19-20]() |
| `lint` | Lint all platforms | `docker buildx build --target=lint --platform=linux,darwin,windows` [Makefile:22-23]() |
| `lint-<platform>` | Lint specific platform | `docker buildx build --target=lint --platform=$*` [Makefile:25-26]() |
| `test` | Run tests | `docker buildx build --target=test` [Makefile:58-59]() |
| `docker-mcp` | Build local CLI | `go build` + copy to `cli-plugins` [Makefile:64-67]() |
| `docker-mcp-cross` | Build all platforms | `docker buildx build --target=package-docker-mcp --platform=...` [Makefile:32-33]() |
| `docker-mcp-<platform>` | Build platform family | `docker buildx build --target=package-docker-mcp --platform=$*/...` [Makefile:35-36]() |
| `docs` | Generate docs | `docker buildx bake update-docs` [Makefile:38-40]() |
| `push-mcp-gateway` | Push gateway images | `docker buildx bake mcp-gateway mcp-gateway-dind --push` [Makefile:69-70]() |

**Sources:** [Makefile:19-70]()

**Build Arguments:**

The Makefile exports build arguments used by the Dockerfile [Makefile:5-17]():

```makefile
export DOCKER_MCP_PLUGIN_BINARY ?= docker-mcp
export GO_LDFLAGS
DOCKER_BUILD_ARGS := --build-arg GO_LDFLAGS --build-arg DOCKER_MCP_PLUGIN_BINARY
```

**Sources:** [Makefile:5-17]()

**Platform Detection:**

The Makefile handles platform-specific plugin installation paths [Makefile:8-14]():

```makefile
ifeq ($(OS),Windows_NT)
	EXTENSION = .exe
	DOCKER_MCP_CLI_PLUGIN_DST = $(USERPROFILE)\.docker\cli-plugins\$(DOCKER_MCP_PLUGIN_BINARY)$(EXTENSION)
else
	EXTENSION =
	DOCKER_MCP_CLI_PLUGIN_DST = $(HOME)/.docker/cli-plugins/$(DOCKER_MCP_PLUGIN_BINARY)$(EXTENSION)
endif
```

**Sources:** [Makefile:8-14]()

**Packaging Workflow:**

The `mcp-package` target [Makefile:50-57]() creates compressed tarballs for each platform/architecture combination by running `tar -czf` on the binaries in `dist/<platform>_<arch>/`.

**Sources:** [Makefile:50-57]()

### Docker Bake Configuration

The [docker-bake.hcl:1-113]() file defines multi-platform build targets using Docker Buildx Bake.

**Bake Target Hierarchy:**

```mermaid
graph TD
    Common["_common target<br/>GO_VERSION<br/>BUILDKIT_CONTEXT_KEEP_GIT_DIR"]
    Base["_base target<br/>Platforms: linux/arm64, linux/amd64<br/>Attestations: provenance + SBOM"]
    DockerMeta["docker-metadata-action<br/>External metadata injection"]
    
    Default["default group"]
    All["all group"]
    
    Gateway["mcp-gateway"]
    GatewayDind["mcp-gateway-dind"]
    JCat["jcat"]
    L4Proxy["l4proxy"]
    L7Proxy["l7proxy"]
    DNS["dns-forwarder"]
    ValidateDocs["validate-docs"]
    
    Common -.->|"Inherits"| ValidateDocs
    DockerMeta -->|"Inherits"| Base
    Base -->|"Inherits"| Gateway
    Base -->|"Inherits"| GatewayDind
    Base -->|"Inherits"| JCat
    Base -->|"Inherits"| L4Proxy
    Base -->|"Inherits"| L7Proxy
    Base -->|"Inherits"| DNS
    
    Default --> All
    All --> Gateway
    All --> GatewayDind
    All --> JCat
    All --> L4Proxy
    All --> L7Proxy
    All --> DNS
    All --> ValidateDocs
```

**Sources:** [docker-bake.hcl:5-113]()

**Base Target Configuration:**

The `_base` target [docker-bake.hcl:37-50]() defines common settings including provenance and SBOM attestations [docker-bake.hcl:41-49]().

**Gateway Image Targets:**

The `mcp-gateway` target [docker-bake.hcl:77-86]() produces:
- `docker/mcp-gateway`
- `docker/mcp-gateway:v2`

The `mcp-gateway-dind` target [docker-bake.hcl:88-95]() produces:
- `docker/mcp-gateway:dind`

**Sources:** [docker-bake.hcl:77-95]()

---

## Artifact Publishing

### Docker Hub Image Publishing

Images are published to Docker Hub when the main branch workflow runs successfully [.github/workflows/main.yml:41-42]().

**Publishing Flow:**

```mermaid
graph TD
    MainMerge["Push to main branch"]
    BuildSuccess["Build completes"]
    Login["docker/login-action@v3"]
    
    MakeTarget["make push-mcp-gateway"]
    BakeCmd["docker buildx bake mcp-gateway mcp-gateway-dind --push"]
    
    Hub1["docker/mcp-gateway:latest"]
    Hub2["docker/mcp-gateway:v2"]
    Hub3["docker/mcp-gateway:dind"]
    
    MainMerge --> BuildSuccess
    BuildSuccess --> Login
    Login --> MakeTarget
    MakeTarget --> BakeCmd
    
    BakeCmd --> Hub1
    BakeCmd --> Hub2
    BakeCmd --> Hub3
    
    style Login fill:#f9f9f9
```

**Sources:** [.github/workflows/main.yml:35-42](), [Makefile:69-70]()

### Desktop Module Distribution

The Docker Desktop module is built and published separately. The `push-module-image` target [Makefile:45-48]() copies binaries from `dist/` to `module-image/`, builds a multi-platform image, and pushes it to `docker/docker-mcp-cli-desktop-module:$(TAG)`.

**Sources:** [Makefile:45-48]()

---

## CI/CD Pipeline Architecture

**Complete Pipeline Overview:**

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        MainPush["Push to main"]
    end
    
    subgraph "PR Workflow (.github/workflows/ci.yml)"
        PRMatrix["Matrix: linux, darwin, windows"]
        PRLint["Lint (per platform)"]
        PRTest["Test (linux only)"]
        PRBuild["Build (per platform)"]
    end
    
    subgraph "Main Workflow (.github/workflows/main.yml)"
        MainLint["Lint (all platforms)"]
        MainTest["Test"]
        MainBuild["Build (cross-platform)"]
        MainLogin["Docker Hub Login"]
        MainPushImages["Push Images"]
    end
    
    subgraph "Build Orchestration"
        Makefile["Makefile targets"]
        DockerBake["docker-bake.hcl"]
        Dockerfile["Multi-stage Dockerfile"]
    end
    
    subgraph "Build Artifacts"
        CLIBinaries["CLI Binaries<br/>6 platforms"]
        GatewayImages["Gateway Images<br/>mcp-gateway, dind"]
        ProxyImages["Proxy Images<br/>l4proxy, l7proxy, dns"]
        DesktopModule["Desktop Module Image"]
    end
    
    subgraph "Distribution"
        DockerHub["Docker Hub<br/>docker/mcp-gateway<br/>docker/mcp-*"]
    end
    
    PR --> PRMatrix
    PRMatrix --> PRLint
    PRLint --> PRTest
    PRTest --> PRBuild
    
    MainPush --> MainLint
    MainLint --> MainTest
    MainTest --> MainBuild
    MainBuild --> MainLogin
    MainLogin --> MainPushImages
    
    PRLint -.->|"uses"| Makefile
    PRTest -.->|"uses"| Makefile
    PRBuild -.->|"uses"| Makefile
    
    MainLint -.->|"uses"| Makefile
    MainTest -.->|"uses"| Makefile
    MainBuild -.->|"uses"| Makefile
    MainPushImages -.->|"uses"| Makefile
    
    Makefile -.->|"invokes"| DockerBake
    Makefile -.->|"builds from"| Dockerfile
    DockerBake -.->|"references"| Dockerfile
    
    Dockerfile --> CLIBinaries
    Dockerfile --> GatewayImages
    Dockerfile --> ProxyImages
    
    CLIBinaries --> DesktopModule
    
    MainPushImages --> GatewayImages
    MainPushImages --> ProxyImages
    
    GatewayImages --> DockerHub
    ProxyImages --> DockerHub
    DesktopModule -.->|"separate push"| DockerHub
```

**Sources:** [.github/workflows/ci.yml:1-36](), [.github/workflows/main.yml:1-43](), [Makefile:1-81](), [docker-bake.hcl:1-113](), [Dockerfile:1-171]()

---

# Page: Database Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/database/README.md](docs/database/README.md)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_status.go](pkg/db/migration_status.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/migrations/004_create_migration_status.up.sql](pkg/db/migrations/004_create_migration_status.up.sql)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)
- [pkg/migrate/migrate.go](pkg/migrate/migrate.go)
- [pkg/migrate/migrate_test.go](pkg/migrate/migrate_test.go)

</details>



The Docker MCP Gateway uses an embedded SQLite database to store configuration data, profiles (working sets), server catalogs, and migration status. The database is located at `~/.docker/mcp/mcp-toolkit.db` and is automatically created and migrated when the CLI first runs [pkg/db/db.go:118-124]().

## Database Architecture

The system uses a DAO (Data Access Object) pattern to abstract database operations. The `DAO` interface consolidates access to working sets, catalogs, migration status, and pull records [pkg/db/db.go:27-35]().

### Key Components

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **DAO Interface** | `db.DAO` | Unified interface for all database interactions [pkg/db/db.go:27-35](). |
| **DAO Implementation** | `db.dao` | Concrete implementation using `sqlx.DB` [pkg/db/db.go:37-39](). |
| **Connection Pool** | `sqlx.DB` | Manages SQLite connections with specific pragmas for concurrency [pkg/db/db.go:85-92](). |
| **Migrations** | `golang-migrate` | Handles schema versioning and execution [pkg/db/db.go:15-18](). |

### Database Initialization Flow

```mermaid
graph TD
    Start["New() [pkg/db/db.go:67]"] --> DefaultFile["DefaultDatabaseFilename() [pkg/db/db.go:118]"]
    DefaultFile --> EnsureDir["ensureDirectoryExists() [pkg/db/db.go:126]"]
    EnsureDir --> OpenDB["sql.Open('sqlite') [pkg/db/db.go:85]"]
    OpenDB --> Pragma["Set Busy Timeout & Foreign Keys [pkg/db/db.go:85]"]
    Pragma --> Migrations["runMigrations() [pkg/db/db.go:143]"]
    Migrations --> DAO["Return &dao{db: sqlxDb} [pkg/db/db.go:111]"]
```

**Sources:** [pkg/db/db.go:27-112](), [docs/database/README.md:9-31]()

---

## Migration System

The Gateway uses `golang-migrate` to manage schema evolution. Migrations are embedded into the binary using `go:embed` [pkg/db/db.go:41-42]().

### Concurrency and Locking

To prevent race conditions (such as "Dirty database version" errors) when multiple processes start simultaneously, the Gateway employs a two-layer locking strategy:

1.  **OS-level File Lock**: Uses `github.com/gofrs/flock` on `~/.docker/mcp/.mcp-toolkit-migration.lock` [pkg/db/db.go:167-168]().
2.  **SQLite Transactional Locks**: Standard database locks during migration execution [docs/database/README.md:66-70]().

### Migration Execution Logic

```mermaid
sequenceDiagram
    participant App as "pkg/db/New()"
    participant Lock as ".mcp-toolkit-migration.lock"
    participant Mig as "golang-migrate"
    participant DB as "SQLite DB"

    App->>Lock: TryLockContext (5s timeout) [pkg/db/db.go:171]
    Lock-->>App: Locked
    App->>Mig: Version() check [pkg/db/db.go:188]
    alt is Dirty
        App-->>App: Return Error (Manual intervention required) [pkg/db/db.go:200]
    else Version Ahead
        App-->>App: Return Error (Upgrade required) [pkg/db/db.go:209]
    else Version Behind
        App->>Mig: Up() [pkg/db/db.go:217]
        Mig->>DB: Execute SQL scripts
    end
    App->>Lock: Unlock() [pkg/db/db.go:182]
```

**Sources:** [pkg/db/db.go:143-223](), [docs/database/README.md:32-82]()

---

## Migration Status Tracking

In addition to schema migrations, the system tracks a higher-level "Configuration Migration" status. This is used when migrating legacy YAML-based configurations (e.g., `registry.yaml`, `config.yaml`) into the new SQLite-backed Profile system [pkg/migrate/migrate.go:31-113]().

### Migration State Machine

| Status | Meaning |
|--------|---------|
| `pending` | Migration is currently being attempted by a process [pkg/migrate/migrate.go:23](). |
| `success` | Legacy configuration has been successfully imported into the DB [pkg/migrate/migrate.go:24](). |
| `failed` | An error occurred during the import process [pkg/migrate/migrate.go:25](). |

### Code Entity Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        MS["Migration Status"]
        WS["Working Set / Profile"]
    end

    subgraph "Code Entity Space (pkg/db/)"
        MDAO["MigrationStatusDAO [pkg/db/migration_status.go:10]"]
        WDAO["WorkingSetDAO [pkg/db/db.go:28]"]
        MStruct["MigrationStatus {Status, Logs} [pkg/db/migration_status.go:16]"]
    end

    MS --> MDAO
    MDAO --> MStruct
    WS --> WDAO
```

**Sources:** [pkg/db/migration_status.go:1-21](), [pkg/migrate/migrate.go:22-26]()

---

## Data Access Layer (DAO)

The implementation uses `sqlx` for convenient mapping between database rows and Go structs.

### Implementation Details

*   **Transaction Management**: The `txClose` helper ensures rollbacks occur if an error is present at the end of a transaction [pkg/db/db.go:133-141]().
*   **Connection Limits**: To avoid SQLite locking issues in a multi-process environment, `MaxOpenConns` is set to `1` [pkg/db/db.go:90]().
*   **Exclusive Access**: The `TryAcquireMigration` function uses a `ROLLBACK; BEGIN IMMEDIATE` hack to ensure an exclusive lock is held between checking and updating the migration status [pkg/db/migration_status.go:35-47]().

### Key DAO Methods

| Method | Purpose |
|--------|---------|
| `GetMigrationStatus` | Retrieves the current state of configuration migration [pkg/db/migration_status.go:23-32](). |
| `TryAcquireMigration` | Atomically attempts to claim the migration task to prevent duplicate runs [pkg/db/migration_status.go:35-83](). |
| `UpdateMigrationStatus` | Updates the status and logs for the configuration migration [pkg/db/migration_status.go:85-110](). |

**Sources:** [pkg/db/db.go:85-112](), [pkg/db/migration_status.go:23-110]()

---

## Testing Database Logic

The project includes comprehensive tests for the database layer, focusing on edge cases like concurrent migrations and version mismatches.

*   **Fresh Database Test**: Verifies that tables are created correctly on first run [pkg/db/migration_test.go:48-71]().
*   **Concurrent Migration Test**: Simulates multiple processes calling `New()` simultaneously to verify the file lock prevents "Dirty" states [pkg/db/migration_test.go:89-141]().
*   **Version Mismatch Test**: Ensures that running older code against a newer database schema results in a clear error rather than data corruption [pkg/db/migration_test.go:142-177]().

**Sources:** [pkg/db/migration_test.go:1-177](), [docs/database/README.md:95-105]()

---

# Page: MCP Protocol SDK

# MCP Protocol SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go](vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go)
- [vendor/modules.txt](vendor/modules.txt)

</details>



This document describes the vendored MCP Go SDK that provides the core protocol implementation for the Docker MCP Gateway. The SDK is a complete implementation of the Model Context Protocol specification, handling transport, serialization, session management, and JSON-RPC 2.0 communication.

For information about how the Gateway uses the SDK to manage server connections, see [Client Pool and Connection Management](3.6) (not yet documented). For details on protocol-level features like tools and resources, see [Capabilities Discovery](3.5).

## SDK Overview

The MCP Go SDK is vendored at version 1.3.1 from `github.com/modelcontextprotocol/go-sdk`. It provides a complete implementation of the Model Context Protocol, including:

- **Protocol Types**: Complete type definitions for MCP messages, parameters, and results.
- **Transport Layer**: Multiple transport implementations (stdio, SSE, HTTP streaming).
- **JSON-RPC 2.0**: Bidirectional RPC with request/response correlation.
- **Server/Client APIs**: High-level APIs for implementing MCP servers and clients.
- **Session Management**: Connection lifecycle and state management.
- **Feature Handling**: Tools, prompts, resources, and logging.

The Gateway uses this SDK to implement MCP client functionality, connecting to and managing MCP servers.

**Sources:** [go.mod:25](), [vendor/modules.txt:505-514]()

## Layered Architecture

The SDK is structured in distinct layers, each building on the layer below:

```mermaid
graph TB
    subgraph "Application Layer"
        Server["mcp.Server"]
        Client["mcp.Client"]
        Session["mcp.ServerSession<br/>mcp.ClientSession"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol Types<br/>CallToolParams<br/>InitializeParams<br/>etc."]
        MethodHandler["MethodHandler<br/>Middleware"]
    end
    
    subgraph "RPC Layer"
        JSONRPC2["jsonrpc2.Connection"]
        Messages["jsonrpc.Request<br/>jsonrpc.Response"]
        Handler["jsonrpc2.Handler"]
    end
    
    subgraph "Transport Layer"
        Transport["mcp.Transport"]
        Connection["mcp.Connection"]
        Stdio["StdioTransport"]
        SSE["SSEServerTransport"]
        Streamable["StreamableServerTransport"]
    end
    
    Server --> Session
    Client --> Session
    Session --> MethodHandler
    MethodHandler --> Protocol
    Session --> JSONRPC2
    JSONRPC2 --> Messages
    JSONRPC2 --> Handler
    JSONRPC2 --> Connection
    Connection --> Transport
    Transport --> Stdio
    Transport --> SSE
    Transport --> Streamable
```

**Transport Layer**: Provides the lowest-level abstraction for bidirectional message streaming. Implementations handle different wire protocols (stdio, SSE, HTTP). [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:28-62]()

**RPC Layer**: Implements JSON-RPC 2.0, correlating requests with responses, managing call IDs, and handling concurrent RPC operations. [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:69-82]()

**Protocol Layer**: Defines MCP-specific message types, parameters, and results. Handles protocol versioning and capability negotiation. [vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go:7-18]()

**Application Layer**: High-level Server and Client APIs with session management, feature registration (tools, prompts, resources), and middleware support. [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:41-56]()

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:29-62](), [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:62-82](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:40-56]()

## Protocol Versioning

The SDK supports multiple MCP protocol versions with negotiation during initialization:

```mermaid
graph LR
    subgraph "Supported Versions"
        V20251125["2025-11-25<br/>(unreleased)"]
        V20250618["2025-06-18<br/>(latest)"]
        V20250326["2025-03-26"]
        V20241105["2024-11-05"]
    end
    
    Client["Client Request<br/>protocolVersion"]
    Server["Server Response<br/>negotiatedVersion()"]
    
    Client --> Server
    Server --> V20250618
    
    V20251125 -.-> |"not yet released"| Server
    V20250618 -.-> |"default"| Server
    V20250326 -.-> |"supported"| Server
    V20241105 -.-> |"supported"| Server
```

The SDK uses `latestProtocolVersion` (currently `2025-06-18`) by default [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:37-39](). The `negotiatedVersion()` function selects the effective version based on client capabilities [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:53-63]().

**Protocol Version Constants:**

| Constant | Version | Status |
|----------|---------|--------|
| `protocolVersion20251125` | `"2025-11-25"` | Not yet released |
| `protocolVersion20250618` | `"2025-06-18"` | Latest supported (default) |
| `protocolVersion20250326` | `"2025-03-26"` | Supported |
| `protocolVersion20241105` | `"2024-11-05"` | Supported |

**Version-Specific Features:**
- JSON-RPC batching is **disabled** in protocol version `2025-06-18` and later [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:423-432]().
- Capabilities are negotiated based on the agreed version [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:53-63]().

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:31-63](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:423-432]()

## Transport Abstraction

The SDK defines a `Transport` interface that abstracts different communication mechanisms:

```mermaid
graph TB
    subgraph "Transport Interface"
        Transport["Transport.Connect()<br/>→ Connection"]
    end
    
    subgraph "Connection Interface"
        Read["Read(ctx)<br/>→ jsonrpc.Message"]
        Write["Write(ctx, msg)"]
        Close["Close()"]
        SessionID["SessionID()"]
    end
    
    subgraph "Implementations"
        StdioTransport["StdioTransport<br/>stdin/stdout"]
        IOTransport["IOTransport<br/>ReadCloser/WriteCloser"]
        InMemoryTransport["InMemoryTransport<br/>net.Pipe"]
        SSEServerTransport["SSEServerTransport<br/>HTTP SSE"]
        StreamableServerTransport["StreamableServerTransport<br/>HTTP Streaming"]
    end
    
    subgraph "Message Flow"
        NDJSON["Newline-delimited JSON<br/>(stdio, IO, InMemory)"]
        SSE["Server-Sent Events<br/>(SSE)"]
        HTTP["HTTP POST + SSE<br/>(Streamable)"]
    end
    
    Transport --> Read
    Transport --> Write
    Transport --> Close
    Transport --> SessionID
    
    StdioTransport -.implements.-> Transport
    IOTransport -.implements.-> Transport
    InMemoryTransport -.implements.-> Transport
    SSEServerTransport -.implements.-> Transport
    StreamableServerTransport -.implements.-> Transport
    
    StdioTransport --> NDJSON
    IOTransport --> NDJSON
    InMemoryTransport --> NDJSON
    SSEServerTransport --> SSE
    StreamableServerTransport --> HTTP
```

**Core Transport Types:**

| Type | Use Case | Wire Format |
|------|----------|-------------|
| `StdioTransport` | Process communication via stdin/stdout | NDJSON [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:88-95]() |
| `IOTransport` | Generic stream-based communication | NDJSON [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:106-114]() |
| `InMemoryTransport` | Testing, in-process communication | NDJSON [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:121-128]() |
| `SSEServerTransport` | Browser-compatible server-sent events | SSE events [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:105-125]() |
| `StreamableServerTransport` | Stateful HTTP sessions with resumption | HTTP POST + SSE [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:661-680]() |

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:29-62](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:88-139]()

## Connection Management

The `ioConn` type implements `Connection` for stream-based transports using newline-delimited JSON:

```mermaid
graph TB
    subgraph "ioConn Structure"
        RWC["rwc<br/>io.ReadWriteCloser"]
        Incoming["incoming chan<br/>msgOrErr"]
        Queue["queue []Message<br/>(batch support)"]
        OutgoingBatch["outgoingBatch<br/>[]Message"]
        Batches["batches map<br/>[ID]*msgBatch"]
    end
    
    subgraph "Read Flow"
        ReadGoroutine["Read Goroutine<br/>(json.Decoder)"]
        ReadBatch["readBatch()<br/>handle batching"]
        UpdateBatch["updateBatch()<br/>track responses"]
    end
    
    subgraph "Write Flow"
        WriteMu["writeMu<br/>(concurrency safe)"]
        EncodeBatch["Encode to NDJSON"]
        WriteRWC["Write to stream"]
    end
    
    RWC --> ReadGoroutine
    ReadGoroutine --> Incoming
    Incoming --> ReadBatch
    ReadBatch --> Queue
    ReadBatch --> Batches
    
    WriteMu --> EncodeBatch
    EncodeBatch --> WriteRWC
    WriteRWC --> RWC
    
    UpdateBatch --> Batches
```

**Key Features:**

- **Concurrent Reads/Writes**: Read loop runs in a separate goroutine [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:374-377](), writes are mutex-protected [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:356]().
- **Batch Support**: JSON-RPC 2.0 batching for protocol versions before `2025-06-18` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:423-432]().
- **Message Queueing**: Unread batch messages stored in `queue` field [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:351]().
- **Batch Tracking**: `batches` map correlates incoming requests to their batch for response aggregation [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:353]().
- **Graceful Shutdown**: `Close()` is idempotent and signals goroutines to exit [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:461-479]().

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:342-419](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:499-562](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:461-479]()

## JSON-RPC 2.0 Layer

The `jsonrpc2` package implements bidirectional JSON-RPC 2.0 with connection management:

```mermaid
graph TB
    subgraph "jsonrpc2.Connection"
        Seq["seq<br/>atomic counter"]
        StateMu["stateMu<br/>protects state"]
        State["inFlightState"]
        Writer["Writer"]
        Handler["Handler"]
    end
    
    subgraph "inFlightState"
        OutgoingCalls["outgoingCalls<br/>map[ID]*AsyncCall"]
        OutgoingNotifications["outgoingNotifications<br/>int"]
        Incoming["incoming<br/>int"]
        IncomingByID["incomingByID<br/>map[ID]*incomingRequest"]
        HandlerQueue["handlerQueue<br/>[]*incomingRequest"]
        HandlerRunning["handlerRunning<br/>bool"]
    end
    
    subgraph "Call Flow"
        Call["Call(method, params)<br/>→ *AsyncCall"]
        Await["Await(ctx, result)"]
        SendRequest["Send Request<br/>(ID from seq)"]
        ReceiveResponse["Receive Response<br/>(match ID)"]
    end
    
    subgraph "Notification Flow"
        Notify["Notify(method, params)"]
        SendNotification["Send Notification<br/>(no ID)"]
    end
    
    State --> OutgoingCalls
    State --> IncomingByID
    State --> HandlerQueue
    
    Call --> SendRequest
    SendRequest --> OutgoingCalls
    ReceiveResponse --> OutgoingCalls
    ReceiveResponse --> Await
    
    Notify --> SendNotification
```

**Request ID Generation:**
- Uses atomic counter `seq` to generate unique IDs [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:70]().
- Format: `Int64ID(atomic.AddInt64(&c.seq, 1))` (implicit in protocol logic).
- Ensures no ID collisions for concurrent calls.

**Lifecycle Management:**
- `updateInFlight()` tracks all in-flight operations [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:120-159]().
- Connection closes when idle and either closing or has read/write error [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:141-158]().
- `onDone` callback notified when connection fully closed [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:153-155]().

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:62-160](), [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/messages.go:16-91]()

## Server and Client APIs

The SDK provides high-level `Server` and `Client` types for implementing MCP participants:

```mermaid
graph TB
    subgraph "Server"
        ServerImpl["Implementation<br/>(name, version)"]
        ServerOpts["ServerOptions"]
        ServerSession["ServerSession"]
        ServerFeatures["Features<br/>prompts, tools, resources"]
        ServerCapabilities["ServerCapabilities"]
    end
    
    subgraph "Client"
        ClientImpl["Implementation<br/>(name, version)"]
        ClientOpts["ClientOptions"]
        ClientSession["ClientSession"]
        ClientRoots["Roots"]
        ClientCapabilities["ClientCapabilities"]
    end
    
    subgraph "Session Flow"
        Transport["Transport"]
        Connect["Connect(ctx, transport)"]
        Initialize["Initialize handshake"]
        Ready["Session ready"]
    end
    
    subgraph "Feature Management"
        AddPrompt["AddPrompt(prompt, handler)"]
        AddTool["AddTool(tool, handler)"]
        AddResource["AddResource(resource, handler)"]
        Notify["Notify list changes"]
    end
    
    ServerImpl --> Server
    ServerOpts --> Server
    Server --> ServerSession
    Server --> ServerFeatures
    ServerCapabilities --> Server
    
    ClientImpl --> Client
    ClientOpts --> Client
    Client --> ClientSession
    Client --> ClientRoots
    ClientCapabilities --> Client
    
    Connect --> Transport
    Connect --> Initialize
    Initialize --> Ready
    
    AddPrompt --> ServerFeatures
    AddTool --> ServerFeatures
    AddResource --> ServerFeatures
    ServerFeatures --> Notify
```

**Server Configuration (ServerOptions):**

| Option | Purpose | Default |
|--------|---------|---------|
| `Instructions` | Optional instructions for clients | Empty [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:61]() |
| `Logger` | Activity logging | Discard logger [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:63]() |
| `PageSize` | Max items per list page | 1000 [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:70]() |
| `InitializedHandler` | Post-initialization callback | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:65]() |
| `CompletionHandler` | Completion/complete handler | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:76]() |
| `KeepAlive` | Ping interval | 0 (disabled) [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:80]() |
| `SubscribeHandler` | Resource subscription handler | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:82]() |
| `Capabilities` | Override default capabilities | `{"logging":{}}` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:114]() |
| `SchemaCache` | JSON schema cache | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:135]() |
| `GetSessionID` | Session ID generator | Random text [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:145]() |

**Client Configuration (ClientOptions):**

| Option | Purpose | Default |
|--------|---------|---------|
| `Logger` | Activity logging | Discard logger [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:70]() |
| `CreateMessageHandler` | Sampling handler | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:78]() |
| `ElicitationHandler` | Elicitation handler | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:86]() |
| `Capabilities` | Override capabilities | `{"roots":{"listChanged":true}}` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:123]() |
| `ToolListChangedHandler` | Tool list notification | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:127]() |
| `PromptListChangedHandler` | Prompt list notification | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:128]() |
| `ResourceListChangedHandler` | Resource list notification | nil [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:129]() |
| `KeepAlive` | Ping interval | 0 (disabled) [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:136]() |

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:40-198](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:24-136]()

## Tool Handling

The SDK provides both low-level and high-level APIs for tool handling:

```mermaid
graph TB
    subgraph "Tool API"
        Tool["Tool<br/>(name, description, schema)"]
        ToolHandler["ToolHandler<br/>(req) → result, error"]
        ToolHandlerFor["ToolHandlerFor[In, Out]<br/>(req, in) → result, out, err"]
        AddTool["AddTool[In, Out]<br/>(tool, handler)"]
    end
    
    subgraph "Schema Handling"
        InputSchema["InputSchema<br/>(must be object type)"]
        OutputSchema["OutputSchema<br/>(optional, object type)"]
        SchemaCache["SchemaCache<br/>(reflection cache)"]
        ApplySchema["applySchema()<br/>(validation + defaults)"]
    end
    
    subgraph "Execution Flow"
        CallToolRequest["CallToolRequest"]
        Unmarshal["Unmarshal Arguments<br/>(json.RawMessage → In)"]
        Validate["Validate against schema"]
        Execute["Execute handler"]
        Marshal["Marshal result<br/>(Out → JSON)"]
        CallToolResult["CallToolResult<br/>(content, structured, isError)"]
    end
    
    Tool --> InputSchema
    Tool --> OutputSchema
    ToolHandlerFor --> AddTool
    AddTool --> SchemaCache
    
    CallToolRequest --> Unmarshal
    Unmarshal --> Validate
    Validate --> ApplySchema
    ApplySchema --> Execute
    Execute --> Marshal
    Marshal --> CallToolResult
```

**Schema Requirements:**
- Input schema is **required** and must have type `"object"` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:38-41]().
- Output schema is **optional** but must have type `"object"` if provided [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:43-45]().
- `AddTool[In, Out]` derives schemas from Go types using reflection.
- Schemas are validated at registration time to catch errors early.

**ToolHandlerFor Benefits:**
1. **Automatic unmarshaling** of input from `Arguments` field [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:40]().
2. **Schema validation** before handler execution [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:41]().
3. **Default application** from JSON schema [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:69-105]().
4. **Error handling**: Tool errors populate `Content` with `IsError=true` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:49-51]().
5. **Output serialization**: `Out` becomes `StructuredContent` and JSON in `Content` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:46-48]().

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go:17-141](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:217-282](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go:43-155]()

## Streamable HTTP Transport

The `StreamableServerTransport` implements the stateful HTTP streaming transport from the MCP spec:

```mermaid
graph TB
    subgraph "Request Types"
        POST["POST /<br/>(client → server)"]
        GET["GET /?lastEventID=N<br/>(server → client)"]
    end
    
    subgraph "StreamableServerTransport"
        IncomingQueue["incomingQueue<br/>chan Message"]
        OutgoingQueue["outgoingQueue<br/>chan Event"]
        EventID["eventID<br/>atomic counter"]
        Store["EventStore<br/>(persistence)"]
        Closed["closed bool"]
    end
    
    subgraph "Event Store"
        StoreEvent["Store(sessionID, event)"]
        ReplayEvents["Replay(sessionID, afterID)"]
        InMemory["In-memory default"]
        Custom["Custom persistence"]
    end
    
    subgraph "Message Flow"
        ClientMsg["Client sends POST<br/>with JSON body"]
        QueueIncoming["Queue to<br/>incomingQueue"]
        ServerMsg["Server calls Write()"]
        CreateEvent["Create event<br/>(increment eventID)"]
        QueueOutgoing["Queue to<br/>outgoingQueue"]
        StoreEventDB["Store to EventStore"]
        SendSSE["Send as SSE event"]
    end
    
    POST --> ClientMsg
    ClientMsg --> QueueIncoming
    QueueIncoming --> IncomingQueue
    
    ServerMsg --> CreateEvent
    CreateEvent --> QueueOutgoing
    QueueOutgoing --> OutgoingQueue
    CreateEvent --> StoreEventDB
    StoreEventDB --> Store
    
    GET --> ReplayEvents
    ReplayEvents --> Store
    OutgoingQueue --> SendSSE
```

**Key Features:**

1. **Stream Resumption**: Clients reconnect with `Last-Event-ID` header to resume from last received event [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:40]().
2. **Event Persistence**: `EventStore` interface allows custom persistence [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:153-156]().
3. **Session Management**: `Mcp-Session-Id` header identifies the session [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:39]().
4. **Concurrency**: Separate goroutines for handling incoming POSTs and outgoing SSE stream.
5. **Graceful Shutdown**: Queues drained and connections closed on `Close()`.

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:43-209](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:661-890]()

## SSE Transport

The `SSEServerTransport` implements the legacy SSE transport from the 2024-11-05 spec:

```mermaid
graph TB
    subgraph "SSE Session Setup"
        GETRequest["Client: GET request<br/>Accept: text/event-stream"]
        Endpoint["Create endpoint<br/>/message/{sessionID}"]
        EndpointEvent["Send 'endpoint' event<br/>(session URL)"]
        MessageEvents["Send 'message' events<br/>(server → client)"]
    end
    
    subgraph "Message Flow"
        POST["Client: POST to endpoint<br/>(client → server)"]
        ServeHTTP["SSEServerTransport<br/>.ServeHTTP()"]
        IncomingQueue["incoming chan<br/>Message"]
        Read["Connection.Read()<br/>← incoming"]
    end
    
    subgraph "SSEHandler"
        NewSession["New GET → new session"]
        GetServer["getServer(req)<br/>→ *Server"]
        CreateTransport["Create SSEServerTransport"]
        Connect["server.Connect(transport)"]
        MessagePOST["Route POST to<br/>session transport"]
    end
    
    GETRequest --> Endpoint
    Endpoint --> EndpointEvent
    EndpointEvent --> MessageEvents
    
    POST --> ServeHTTP
    ServeHTTP --> IncomingQueue
    IncomingQueue --> Read
    
    NewSession --> GetServer
    GetServer --> CreateTransport
    CreateTransport --> Connect
    MessagePOST --> ServeHTTP
```

**SSE Protocol Flow:**

1. Client sends GET with `Accept: text/event-stream` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:61-63]().
2. Server creates new session with unique endpoint [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:106-108]().
3. Server sends SSE `endpoint` event with message URL [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:170-173]().
4. Server sends subsequent messages as SSE `message` events [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:34-35]().
5. Client POSTs messages to the endpoint URL [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:31]().
6. Server queues POSTed messages to `incoming` channel [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:155]().

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:20-39](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:44-82](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:88-125]()

## Gateway Integration

The MCP Gateway uses the SDK extensively to implement its client functionality:

```mermaid
graph TB
    subgraph "Gateway Components"
        GatewayServer["Gateway MCP Server<br/>(serves AI clients)"]
        ClientPool["Client Pool"]
        ServerConfig["Server Configuration<br/>(from profiles/catalogs)"]
    end
    
    subgraph "SDK Usage"
        NewClient["mcp.NewClient()<br/>(per MCP server)"]
        ClientOptions["ClientOptions<br/>(logger, handlers)"]
        Transport["Transport<br/>(stdio, SSE, HTTP)"]
        ClientSession["ClientSession<br/>(to MCP server)"]
    end
    
    subgraph "Connection Lifecycle"
        Connect["client.Connect(transport)"]
        Initialize["MCP initialize"]
        CallTools["CallTool requests"]
        ReadResources["ReadResource requests"]
        Disconnect["session.Close()"]
    end
    
    subgraph "Feature Discovery"
        ListTools["ListTools()"]
        ListPrompts["ListPrompts()"]
        ListResources["ListResources()"]
        Cache["Cache capabilities"]
    end
    
    ServerConfig --> NewClient
    NewClient --> ClientOptions
    ClientOptions --> Connect
    Connect --> Transport
    Transport --> Initialize
    Initialize --> ClientSession
    
    ClientPool --> ClientSession
    ClientSession --> CallTools
    ClientSession --> ReadResources
    
    ClientSession --> ListTools
    ClientSession --> ListPrompts
    ClientSession --> ListResources
    ListTools --> Cache
```

**Gateway-Specific SDK Usage:**

1. **Client Pool**: Creates `mcp.Client` instances for each configured server [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:44-65]().
2. **Transport Selection**: Chooses stdio, SSE, or HTTP based on server configuration.
3. **Session Caching**: Maintains long-lived `ClientSession` connections.
4. **Capability Discovery**: Calls `ListTools`, `ListPrompts`, `ListResources` to populate gateway capabilities.
5. **Request Forwarding**: Forwards AI client tool calls to appropriate MCP server sessions.
6. **Error Handling**: Translates SDK errors to gateway-level responses.

**Sources:** [go.mod:25](), [vendor/modules.txt:505-514](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:24-65]()

## Logging and Middleware

The SDK provides logging integration and middleware support:

```mermaid
graph TB
    subgraph "Logging"
        LoggingHandler["LoggingHandler<br/>(slog.Handler)"]
        ServerSession["ServerSession"]
        LogLevel["LogLevel<br/>(from SetLogLevel)"]
        LoggingMessage["notifications/message"]
    end
    
    subgraph "Middleware"
        MethodHandler["MethodHandler"]
        Middleware["Middleware<br/>(MethodHandler → MethodHandler)"]
        Chain["Middleware chain"]
        Handler["Final handler"]
    end
    
    subgraph "Request Flow"
        IncomingRequest["Incoming request"]
        Middleware1["Middleware 1<br/>(e.g., logging)"]
        Middleware2["Middleware 2<br/>(e.g., auth)"]
        CoreHandler["Core handler"]
    end
    
    LoggingHandler --> ServerSession
    ServerSession --> LogLevel
    LoggingHandler --> LoggingMessage
    
    MethodHandler --> Middleware
    Middleware --> Chain
    Chain --> Handler
    
    IncomingRequest --> Middleware1
    Middleware1 --> Middleware2
    Middleware2 --> CoreHandler
```

**LoggingHandler:**
- Implements `slog.Handler` interface [vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go:69-208]().
- Sends logs to connected client via `notifications/message` [vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go:151-153]().
- Respects client's configured log level.
- Supports structured logging with JSON attributes.

**Middleware Pattern:**
- Applied via `addMiddleware()` function [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:86-90]().
- Wraps sending and receiving method handlers.
- Gateway uses middleware for telemetry and policy enforcement.

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go:69-208](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go:82-90]()

---

# Page: Module Dependencies

# Module Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go](vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/logging.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/protocol.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/shared.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/tool.go)
- [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go](vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go)
- [vendor/modules.txt](vendor/modules.txt)

</details>



This page documents the major Go module dependencies used in the Docker MCP Gateway project, organized by functional area. It serves as a reference for understanding third-party libraries and their roles in the system architecture.

## Dependency Categories

The project's dependencies fall into several functional categories based on their role in the system:

### Core MCP Protocol Dependencies

| Module | Version | Purpose |
|--------|---------|---------|
| `github.com/modelcontextprotocol/go-sdk` | v1.3.1 | Vendored MCP protocol implementation |
| `github.com/google/jsonschema-go` | v0.4.2 | JSON schema validation for tool inputs/outputs |
| `github.com/dop251/goja` | v0.0.0-20251008123653 | JavaScript runtime for tool execution |
| `github.com/PaesslerAG/jsonpath` | v0.1.1 | JSONPath query expressions for resource selection |

The MCP Go SDK is the foundation for all protocol-level communication. It is **vendored** into the codebase, meaning its source is included directly rather than fetched at build time. Key components include the server implementation [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:41-56](), client implementation [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:27-35](), and transport abstractions [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:33-38]().

**Sources:** [go.mod:15,21,25](), [vendor/modules.txt:505-519]()

---

### Docker & Container Integration

| Module | Version | Purpose |
|--------|---------|---------|
| `github.com/docker/cli` | v28.2.2+incompatible | Docker CLI plugin integration |
| `github.com/docker/docker` | v28.3.3+incompatible | Docker Engine API client |
| `github.com/docker/docker-credential-helpers` | v0.9.3 | Credential store integration |
| `github.com/google/go-containerregistry` | v0.20.6 | OCI registry operations |
| `github.com/opencontainers/image-spec` | v1.1.1 | OCI image specification types |
| `github.com/distribution/reference` | v0.6.0 | Docker image reference parsing |

These dependencies enable the gateway to run MCP servers as Docker containers and interact with OCI registries for catalog storage. The project relies on `github.com/docker/docker/client` [vendor/modules.txt:138]() for managing container lifecycles.

**Sources:** [go.mod:9-13,20,28](), [vendor/modules.txt:79-107,115-141]()

---

### Database & Storage

| Module | Version | Purpose |
|--------|---------|---------|
| `modernc.org/sqlite` | v1.39.1 | Pure Go SQLite implementation |
| `github.com/jmoiron/sqlx` | v1.4.0 | SQL extensions for Go |
| `github.com/golang-migrate/migrate/v4` | v4.19.0 | Database schema migrations |
| `github.com/gofrs/flock` | v0.13.0 | File-based locking for DB access |

SQLite is used for profile and catalog storage. The `modernc.org/sqlite` driver [go.mod:44]() is chosen to avoid CGO dependencies, ensuring easier cross-compilation.

**Sources:** [go.mod:18-19,23,44]()

---

### Configuration & CLI Framework

| Module | Version | Purpose |
|--------|---------|---------|
| `github.com/spf13/cobra` | v1.10.1 | CLI command framework |
| `github.com/spf13/pflag` | v1.0.10 | POSIX-style flag parsing |
| `gopkg.in/yaml.v3` | v3.0.1 | YAML parsing and serialization |
| `github.com/mikefarah/yq/v4` | v4.45.4 | YAML/JSON manipulation |
| `github.com/fsnotify/fsnotify` | v1.9.0 | File system change notifications |

Cobra provides the command structure for the `docker mcp` CLI. YAML processing is handled by `gopkg.in/yaml.v3` [go.mod:43]().

**Sources:** [go.mod:16,24,32-33,43]()

---

### Security & Authentication

```mermaid
graph TB
    subgraph "OAuth Flow"
        ["golang.org/x/oauth2"] --> ["github.com/docker/mcp-gateway-oauth-helpers"]
    end
    
    subgraph "Secrets Management"
        ["github.com/docker/docker-credential-helpers"] --> ["Docker Desktop Secrets"]
    end
    
    subgraph "Verification"
        ["github.com/sigstore/cosign/v2"] --> ["github.com/sigstore/sigstore"]
    end
```

**OAuth & Credential Dependencies:**

| Module | Version | Purpose |
|--------|---------|---------|
| `golang.org/x/oauth2` | v0.32.0 | OAuth2 client implementation |
| `github.com/docker/mcp-gateway-oauth-helpers` | v0.0.3 | OAuth helpers for MCP servers |
| `github.com/sigstore/cosign/v2` | v2.5.0 | Container image signing/verification |

The OAuth flow uses `golang.org/x/oauth2` [go.mod:40]() for token management and `mcp-gateway-oauth-helpers` [go.mod:14]() for MCP-specific provider registration.

**Sources:** [go.mod:13-14,30,40]()

---

### Observability & Telemetry

| Module | Version | Purpose |
|--------|---------|---------|
| `go.opentelemetry.io/otel` | v1.38.0 | OpenTelemetry core API |
| `go.opentelemetry.io/otel/metric` | v1.38.0 | Metrics API |
| `go.opentelemetry.io/otel/trace` | v1.38.0 | Tracing API |

OpenTelemetry provides structured metrics and distributed tracing throughout the gateway.

**Sources:** [go.mod:35-39]()

---

## Dependency Mapping to System Components

The following diagram bridges the high-level system components to the specific Go modules used for implementation.

Title: Component to Module Mapping
```mermaid
graph TB
    subgraph "Gateway_Runtime"
        ["mcp.Server"]
        ["mcp.Client"]
        ["mcp.Transport"]
    end
    
    subgraph "Storage_Layer"
        ["sqlx.DB"]
        ["sqlite.Driver"]
    end
    
    subgraph "CLI_Layer"
        ["cobra.Command"]
    end
    
    subgraph "Container_Orchestration"
        ["docker.Client"]
        ["remote.Registry"]
    end
    
    ["mcp.Server"] -.uses.-> ["modelcontextprotocol/go-sdk"]
    ["mcp.Client"] -.uses.-> ["modelcontextprotocol/go-sdk"]
    ["mcp.Transport"] -.uses.-> ["modelcontextprotocol/go-sdk"]
    
    ["cobra.Command"] -.uses.-> ["spf13/cobra"]
    
    ["sqlx.DB"] -.uses.-> ["jmoiron/sqlx"]
    ["sqlite.Driver"] -.uses.-> ["modernc.org/sqlite"]
    
    ["docker.Client"] -.uses.-> ["docker/docker"]
    ["remote.Registry"] -.uses.-> ["google/go-containerregistry"]
```
**Sources:** [go.mod:12,20,23,25,32,44](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go]()

---

## Critical Dependency Chains

### MCP Protocol Stack

The MCP protocol implementation relies on a chain of internal and external dependencies for message handling.

Title: MCP SDK Internal Flow
```mermaid
graph LR
    ["Application"] --> ["mcp.Server"]
    ["mcp.Server"] --> ["mcp.Transport"]
    ["mcp.Transport"] --> ["internal/jsonrpc2.Connection"]
    ["internal/jsonrpc2.Connection"] --> ["jsonrpc.Message"]
    ["mcp.Server"] -.validates.-> ["jsonschema.Schema"]
    
    ["jsonrpc.Message"] -.marshals.-> ["encoding/json"]
```

The vendored MCP SDK provides:
- `mcp.Server`: Server-side protocol handler [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go:41]()
- `mcp.Client`: Client-side protocol handler [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go:27]()
- `mcp.Transport`: Transport abstraction [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:33]()
- `internal/jsonrpc2.Connection`: JSON-RPC 2.0 connection management [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go:69]()

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/server.go](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/client.go](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go](), [vendor/github.com/modelcontextprotocol/go-sdk/internal/jsonrpc2/conn.go]()

---

### Protocol Transport Implementations

The SDK supports multiple transport mechanisms used by the Gateway:

| Implementation | File Path | Description |
|----------------|-----------|-------------|
| `StdioTransport` | [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go:90]() | Communicates over stdin/stdout |
| `SSEHandler` | [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go:44]() | HTTP Server-Sent Events handler |
| `StreamableHTTPHandler` | [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go:47]() | 2025-03-26 spec streamable HTTP transport |

**Sources:** [vendor/github.com/modelcontextprotocol/go-sdk/mcp/transport.go](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/sse.go](), [vendor/github.com/modelcontextprotocol/go-sdk/mcp/streamable.go]()

---

## Vendored Dependencies

The MCP Go SDK and community registry client are **vendored** to ensure build stability and reproducibility.

- **MCP SDK**: Located at [vendor/github.com/modelcontextprotocol/go-sdk](). It implements the core logic for sessions, tools, and resources.
- **Registry**: Located at [vendor/github.com/modelcontextprotocol/registry](). This is a replaced dependency in [go.mod:26]() that handles interaction with the MCP Community Registry.

**Sources:** [go.mod:25-26](), [vendor/modules.txt:505-519]()

---

## Module Management

The project uses Go 1.25.5 [go.mod:3](). 

- **Direct Dependencies**: 40 modules required directly [go.mod:6-45]().
- **Indirect Dependencies**: Transitive dependencies managed via `go.sum` and listed in `go.mod` [go.mod:47-78]().
- **Replacements**: Specific modules are replaced to point to internal forks or specific versions to ensure compatibility with Docker Desktop environments.

**Sources:** [go.mod:1-45](), [go.sum:1-80]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/container/README.md](examples/container/README.md)
- [examples/docker-in-docker/README.md](examples/docker-in-docker/README.md)
- [examples/minimal-compose/README.md](examples/minimal-compose/README.md)

</details>



This page describes how to deploy the Docker MCP Gateway in various environments, including building binaries, deploying as a Docker Desktop CLI plugin, running the gateway as a standalone container, and operating in Docker-in-Docker mode. It covers the build system, release pipeline, and runtime deployment configurations.

For information about using the gateway after deployment, see [Getting Started](#2). For development and local builds, see [Build System](#10.1).

---

## Overview of Deployment Modes

The Docker MCP Gateway supports multiple deployment configurations depending on the use case:

| Deployment Mode | Use Case | Components | Details |
|----------------|----------|------------|---------|
| **Docker Desktop Plugin** | Standard user installation | CLI binary installed to `~/.docker/cli-plugins/` | See [Docker Desktop Integration](#11.2) |
| **Standalone Gateway Container** | Gateway running as container | `docker/mcp-gateway:v2` image | See [Standalone Gateway Deployment](#11.1) |
| **Docker-in-Docker Gateway** | Gateway with isolated Docker daemon | `docker/mcp-gateway:dind` image | See [Docker-in-Docker (DinD) Mode](#11.4) |
| **Remote Gateway** | Gateway accessed over network | Gateway container with SSE/HTTP transport | See [Container Configuration](#11.3) |

### Deployment Architecture

```mermaid
graph TB
    subgraph "Build Artifacts"
        CLI["CLI Binary<br/>docker-mcp"]
        GatewayImage["Gateway Image<br/>docker/mcp-gateway:v2"]
        DinDImage["DinD Image<br/>docker/mcp-gateway:dind"]
    end
    
    subgraph "Distribution Channels"
        DockerHub["Docker Hub<br/>Image Registry"]
        GitHubReleases["GitHub Releases<br/>Binary Downloads"]
        DesktopBundle["Docker Desktop<br/>Bundled Plugin"]
    end
    
    subgraph "Deployment Targets"
        LocalPlugin["Local Plugin<br/>~/.docker/cli-plugins/"]
        StandaloneContainer["Standalone Container<br/>docker run"]
        DinDContainer["DinD Container<br/>Isolated Docker"]
        RemoteGateway["Remote Gateway<br/>Network Access"]
    end
    
    CLI --> GitHubReleases
    CLI --> DesktopBundle
    CLI --> LocalPlugin
    
    GatewayImage --> DockerHub
    DinDImage --> DockerHub
    
    DockerHub --> StandaloneContainer
    DockerHub --> DinDContainer
    DockerHub --> RemoteGateway
    
    GitHubReleases --> LocalPlugin
    DesktopBundle --> LocalPlugin
```

**Deployment Flow Diagram**

Sources: [Makefile:1-82](), [Dockerfile:1-171](), [docker-bake.hcl:1-113]()

---

## Build System

The build system uses a combination of Make, Docker multi-stage builds, and Docker Bake to produce cross-platform binaries and container images.

### Build Targets

```mermaid
graph TB
    subgraph "Local Development"
        MakeDev["make docker-mcp"]
        LocalBuild["CGO_ENABLED=0<br/>go build"]
        LocalInstall["Install to<br/>~/.docker/cli-plugins/"]
    end
    
    subgraph "Cross-Platform Build"
        MakeCross["make docker-mcp-cross"]
        DockerBuildx["docker buildx build<br/>--platform=multi"]
        DistOutput["./dist/<br/>platform-specific binaries"]
    end
    
    subgraph "Gateway Images"
        MakeGateway["make push-mcp-gateway"]
        DockerBake["docker buildx bake"]
        GatewayTargets["mcp-gateway<br/>mcp-gateway-dind"]
    end
    
    subgraph "Packaging"
        MakePackage["make mcp-package"]
        TarGz["Platform-specific<br/>.tar.gz archives"]
    end
    
    MakeDev --> LocalBuild
    LocalBuild --> LocalInstall
    
    MakeCross --> DockerBuildx
    DockerBuildx --> DistOutput
    
    MakeGateway --> DockerBake
    DockerBake --> GatewayTargets
    
    DistOutput --> MakePackage
    MakePackage --> TarGz
```

**Build Pipeline Architecture**

The build system supports the following platforms:

| Platform | Architectures | Binary Name |
|----------|--------------|-------------|
| Linux | amd64, arm64 | `docker-mcp` |
| Darwin (macOS) | amd64, arm64 | `docker-mcp` |
| Windows | amd64, arm64 | `docker-mcp.exe` |

### Local Development Build

For local development, the `docker-mcp` target builds a native binary and installs it as a CLI plugin: [Makefile:64-68]().

Key characteristics:
- **CGO disabled**: Static binary with no external dependencies.
- **Trimpath**: Reproducible builds by removing file system paths.
- **Direct installation**: Copied to Docker CLI plugin directory.

The plugin binary location varies by platform:
- **Unix/macOS**: `$HOME/.docker/cli-plugins/docker-mcp`
- **Windows**: `%USERPROFILE%\.docker\cli-plugins\docker-mcp.exe`

Sources: [Makefile:8-14](), [Makefile:64-68]()

---

## Gateway Container Images

The gateway is distributed as multi-platform container images built using Docker Bake [docker-bake.hcl:77-95]().

### Image Variants

```mermaid
graph TB
    subgraph "Base Components"
        GoBuilder["golang:1.25.5-alpine<br/>Go build environment"]
        Alpine["alpine:3.23<br/>Runtime base"]
        DinDBase["docker:dind<br/>Docker-in-Docker base"]
    end
    
    subgraph "Build Stages"
        BuildGateway["build-mcp-gateway<br/>Compile gateway binary"]
        BuildBridge["build-mcp-bridge<br/>Compile bridge binary"]
    end
    
    subgraph "Image Targets"
        Gateway["mcp-gateway<br/>Standard gateway image"]
        GatewayDinD["mcp-gateway-dind<br/>DinD gateway image"]
    end
    
    GoBuilder --> BuildGateway
    GoBuilder --> BuildBridge
    
    Alpine --> Gateway
    DinDBase --> GatewayDinD
    
    BuildGateway --> Gateway
    BuildGateway --> GatewayDinD
    BuildBridge --> Gateway
```

**Gateway Image Build Architecture**

### Standard Gateway Image

The `docker/mcp-gateway:v2` image is built from the `mcp-gateway` target [Dockerfile:130-137](). It includes the `docker-mcp-bridge` binary in `/misc/` to facilitate communication with containerized MCP servers.

Key components:
- **Base**: Alpine Linux 3.23.
- **Runtime dependencies**: `docker-cli`, `socat`, and `jq`.
- **Environment**: `DOCKER_MCP_IN_CONTAINER=1` enables container-aware behavior.

Sources: [Dockerfile:130-137](), [docker-bake.hcl:77-86]()

---

## Deployment Scenarios

### Standalone Gateway Deployment
Instructions for running the gateway as a standalone process. This involves running the `docker/mcp-gateway` image and mounting the Docker socket to allow the gateway to manage server containers.
For details, see [Standalone Gateway Deployment](#11.1).

### Docker Desktop Integration
Explains how the gateway integrates with Docker Desktop, including differences between Docker Desktop and Community Edition (CE) modes regarding feature flag defaults and configuration storage.
For details, see [Docker Desktop Integration](#11.2).

### Container Configuration
Document Docker container configuration for MCP servers, including environment variables, volume mounts, and transport settings (stdio, SSE, streaming).
For details, see [Container Configuration](#11.3).

### Docker-in-Docker (DinD) Mode
Explains the DinD gateway image (`docker/mcp-gateway:dind`) and use cases where an isolated Docker daemon is required within the gateway container itself.
For details, see [Docker-in-Docker (DinD) Mode](#11.4).

---

## Release Pipeline

The release pipeline automates building, testing, and publishing artifacts.

### CI Pipeline

Pull request validation runs across all platforms using GitHub Actions [.github/workflows/ci.yml:10-36](). Each PR is validated by linting, unit testing (on Linux), and platform-specific builds.

### Main Branch Pipeline

When code is merged to main, the full release pipeline executes [.github/workflows/main.yml:11-43](). It performs cross-platform builds and pushes multi-platform images to Docker Hub.

```mermaid
graph LR
    Merge["Merge to main"] --> Lint["Lint<br/>All platforms"]
    Lint --> Test["Test<br/>All tests"]
    Test --> Build["Build<br/>Cross-platform binaries"]
    Build --> Login["Docker Hub Login"]
    Login --> Push["Push Images<br/>mcp-gateway, mcp-gateway-dind"]
    
    Push --> Latest["docker/mcp-gateway:latest"]
    Push --> V2["docker/mcp-gateway:v2"]
    Push --> DinD["docker/mcp-gateway:dind"]
```

**Main Branch Release Flow**

Sources: [.github/workflows/ci.yml:10-36](), [.github/workflows/main.yml:11-43](), [.github/workflows/validate.yml:19-53]()

---

# Page: Standalone Gateway Deployment

# Standalone Gateway Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generator/reference/docker_mcp.yaml](docs/generator/reference/docker_mcp.yaml)
- [docs/generator/reference/docker_mcp_catalog_import.yaml](docs/generator/reference/docker_mcp_catalog_import.yaml)
- [docs/generator/reference/docker_mcp_gateway_run.yaml](docs/generator/reference/docker_mcp_gateway_run.yaml)
- [docs/generator/reference/mcp.md](docs/generator/reference/mcp.md)
- [docs/generator/reference/mcp_catalog_import.md](docs/generator/reference/mcp_catalog_import.md)
- [docs/generator/reference/mcp_gateway_run.md](docs/generator/reference/mcp_gateway_run.md)
- [docs/generator/reference/mcp_import.md](docs/generator/reference/mcp_import.md)
- [pkg/gateway/config.go](pkg/gateway/config.go)

</details>



This page documents how to deploy and run the MCP Gateway as a standalone process, either directly on a host or inside a Docker container, without requiring the Docker Desktop MCP Toolkit UI. It covers the `DOCKER_MCP_IN_CONTAINER` environment variable, how default configuration changes between on-host and in-container modes, secrets path behavior, and Docker Compose integration.

For integration with the Docker Desktop environment specifically, see [Docker Desktop Integration](11.2). For container-specific resource and network settings, see [Container Configuration](11.3). For Docker-in-Docker mode, see [DinD Mode](11.4).

---

## Overview

The gateway runs as `docker mcp gateway run`, a subcommand of the `docker-mcp` CLI plugin [docs/generator/reference/docker_mcp_gateway_run.yaml:1](). In the default Docker Desktop flow, the plugin reads local configuration files and connects to the Desktop secrets engine. When running standalone (outside Docker Desktop, in CI, in WSL2, or as a container), that behavior is adjusted via the `DOCKER_MCP_IN_CONTAINER` environment variable.

**Gateway startup mode selection:**

```mermaid
flowchart TD
    A["gatewayCommand()"]
    B{"os.Getenv('DOCKER_MCP_IN_CONTAINER')\n== '1'?"}
    C["gateway.Config\nOn-host defaults"]
    D["gateway.Config\nIn-container defaults"]
    E["SecretsPath: docker-desktop\nWatch: true\nVerbose: false"]
    F["SecretsPath: docker-desktop:/run/secrets/mcp_secret:/.env\nWatch: false\nVerbose: true"]
    G["setLegacyDefaults()"]
    H["CatalogPath: docker-mcp.yaml\nRegistryPath: registry.yaml\nConfigPath: config.yaml\nToolsPath: tools.yaml"]
    I["CatalogPath: DockerCatalogURLV2\nNo registry/config/tools defaults"]
    J["gateway.NewGateway().Run()"]

    A --> B
    B -- "false" --> C
    B -- "true" --> D
    C --> E
    D --> F
    E --> G
    F --> G
    G -- "on-host" --> H
    G -- "in-container" --> I
    H --> J
    I --> J
```

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 33-60, 364-383)

---

## The `DOCKER_MCP_IN_CONTAINER` Variable

Setting `DOCKER_MCP_IN_CONTAINER=1` switches the gateway into in-container mode. This affects two things:

1. **Default configuration values** set in `gatewayCommand` before any flags are parsed.
2. **Default file paths** set by `setLegacyDefaults`.

This variable is the primary mechanism for running the gateway where Docker Desktop backend sockets are unavailable, such as in WSL2, Docker CE, or a containerized CI environment.

```bash
export DOCKER_MCP_IN_CONTAINER=1
docker mcp gateway run --servers duckduckgo
```

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 33-60), `README.md` (lines 70-77)

---

## Default Configuration by Mode

The `gatewayCommand` function constructs a `gateway.Config` struct [pkg/gateway/config.go:5-15]() with different defaults depending on whether the `DOCKER_MCP_IN_CONTAINER` environment variable is set.

**On-host defaults (`DOCKER_MCP_IN_CONTAINER` not set):**

| `gateway.Config` Field | Default Value | CLI Flag |
|---|---|---|
| `SecretsPath` | `docker-desktop` | `--secrets` |
| `Options.Transport` | `stdio` | `--transport` |
| `Options.Cpus` | `1` | `--cpus` |
| `Options.Memory` | `2Gb` | `--memory` |
| `Options.LogCalls` | `true` | `--log-calls` |
| `Options.BlockSecrets` | `true` | `--block-secrets` |
| `Options.Watch` | `true` | `--watch` |
| `Options.Verbose` | `false` | `--verbose` |

**In-container defaults (`DOCKER_MCP_IN_CONTAINER=1`):**

| `gateway.Config` Field | Default Value | CLI Flag |
|---|---|---|
| `SecretsPath` | `docker-desktop:/run/secrets/mcp_secret:/.env` | `--secrets` |
| `Options.Transport` | `stdio` | `--transport` |
| `Options.Cpus` | `1` | `--cpus` |
| `Options.Memory` | `2Gb` | `--memory` |
| `Options.LogCalls` | `true` | `--log-calls` |
| `Options.BlockSecrets` | `true` | `--block-secrets` |
| `Options.Watch` | `false` (not set) | `--watch` |
| `Options.Verbose` | `true` | `--verbose` |

The key differences are that in-container mode defaults to a multi-source secrets path (Desktop → `/run/secrets/mcp_secret` → `/.env`), enables verbose logging, and disables configuration watching.

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 33-60), `pkg/gateway/config.go` (lines 5-42), `docs/generator/reference/mcp_gateway_run.md` (lines 8-38)

---

## File Path Defaults

The `setLegacyDefaults` function populates configuration file paths when none are explicitly provided via CLI flags. This function is only called when the `profiles` feature flag is disabled (legacy mode). It branches on `DOCKER_MCP_IN_CONTAINER`:

**On-host file defaults** (resolved relative to `~/.docker/mcp/`):

| `gateway.Config` Field | Default Path | CLI Flag |
|---|---|---|
| `CatalogPath[0]` | `docker-mcp.yaml` | `--catalog` |
| `RegistryPath[0]` | `registry.yaml` | `--registry` |
| `ConfigPath[0]` | `config.yaml` | `--config` |
| `ToolsPath[0]` | `tools.yaml` | `--tools-config` |

**In-container file defaults:**

| `gateway.Config` Field | Default Value | CLI Flag |
|---|---|---|
| `CatalogPath[0]` | `https://desktop.docker.com/mcp/catalog/v2/catalog.yaml` | `--catalog` |
| `RegistryPath` | *(empty — use `--servers` flag)* | `--registry` |
| `ConfigPath` | *(empty)* | `--config` |
| `ToolsPath` | *(empty)* | `--tools-config` |

When running in-container mode, the catalog is fetched from the remote Docker-hosted catalog URL. The specific URL version (V2 vs V3) is selected based on whether the `mcp-oauth-dcr` feature flag is enabled.

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 108-111, 364-383), `docs/generator/reference/mcp_gateway_run.md` (lines 8-38)

---

## Secrets Path Resolution

The `--secrets` flag (mapped to `gateway.Config.SecretsPath` [pkg/gateway/config.go:13]()) accepts a colon-separated list of sources [docs/generator/reference/mcp_gateway_run.md:30](). The gateway checks each source in order.

| Source format | Behavior |
|---|---|
| `docker-desktop` | Connects to Docker Desktop's secrets engine via Unix socket |
| `/run/secrets/mcp_secret` | Reads from a Docker secret file mounted into the container |
| `/.env` or any path ending in `.env` | Reads key=value pairs from the given file |

The in-container default `docker-desktop:/run/secrets/mcp_secret:/.env` means: try the Desktop socket first, then the Docker secret file, then a `.env` file at the root. This fallback chain lets the same image work whether deployed alongside Docker Desktop or in a pure Docker CE environment.

To use a local `.env` file as the only secret source:

```bash
docker mcp gateway run --secrets=./.env --servers duckduckgo
```

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 36-38, 200), `docs/generator/reference/mcp_gateway_run.md` (lines 30), `pkg/gateway/config.go` (line 13)

---

## Running Standalone on the Host

On a host with Docker CE (no Docker Desktop), the recommended pattern is:

```bash
export DOCKER_MCP_IN_CONTAINER=1
docker mcp gateway run \
  --servers duckduckgo \
  --secrets ./.env \
  --transport stdio
```

This bypasses all Desktop feature-flag checks and uses direct CLI flag values for configuration. The `--servers` flag causes the gateway to skip reading `registry.yaml` entirely; only the named servers are activated.

If you also want a network transport instead of stdio:

```bash
docker mcp gateway run \
  --servers duckduckgo \
  --secrets ./.env \
  --transport streaming \
  --port 8811
```

Note: `--port` is invalid when `--transport=stdio`. The `RunE` handler enforces this at startup.

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 117-123), `docs/generator/reference/mcp_gateway_run.md` (lines 28, 35)

---

## Running in a Docker Container (Docker Compose)

The `docker/mcp-gateway` Docker image includes the `docker-mcp` CLI binary and sets `DOCKER_MCP_IN_CONTAINER=1` at [Dockerfile:134]().

### Minimal Compose Configuration

```yaml
services:
  gateway:
    image: docker/mcp-gateway
    command:
      - --servers=duckduckgo
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
```

**Key requirements:**
- The Docker socket (`/var/run/docker.sock`) must be mounted so the gateway can launch MCP server containers via the Docker API.
- `DOCKER_MCP_IN_CONTAINER=1` is set in the image entrypoint, triggering in-container configuration defaults.
- The catalog is fetched from the remote URL (no local `docker-mcp.yaml` needed).
- The `--servers` flag specifies which servers to enable (replaces `registry.yaml`).

### With Secrets from a `.env` File

```yaml
services:
  gateway:
    image: docker/mcp-gateway
    command:
      - --servers=duckduckgo
      - --secrets=/.env
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./.env:/.env:ro
```

The `--secrets=/.env` flag overrides the default multi-source secrets path, using only the mounted `.env` file.

Sources: `Dockerfile` (lines 117-137), `docker-bake.hcl` (lines 77-86)

---

**Gateway startup configuration flow:**

```mermaid
flowchart TD
    Start["gatewayCommand() creates runCmd"]
    Cobra["cobra.Command.RunE()"]
    ProfileCheck{"features.IsProfilesFeatureEnabled()"}
    LegacyMode["Legacy mode"]
    ModernMode["Modern mode (profiles)"]
    SetDefaults["setLegacyDefaults(options)"]
    EnvCheck{"os.Getenv('DOCKER_MCP_IN_CONTAINER')"}
    InContainer["CatalogPath[0] = DockerCatalogURLV2"]
    OnHost["CatalogPath[0] = docker-mcp.yaml\nRegistryPath = registry.yaml\nConfigPath = config.yaml\nToolsPath = tools.yaml"]
    FeatureChecks["isMcpOAuthDcrFeatureEnabled()\nisDynamicToolsFeatureEnabled()\nisOAuthInterceptorFeatureEnabled()\nisToolNamePrefixFeatureEnabled()"]
    CatalogUpdate["catalog.GetDockerCatalogURL(McpOAuthDcrEnabled)"]
    ServerCheck{"len(options.ServerNames) > 0?"}
    DisableDynamic["options.DynamicTools = false"]
    NewGateway["gateway.NewGateway(options, docker).Run(ctx)"]

    Start --> Cobra
    Cobra --> ProfileCheck
    ProfileCheck -- "false" --> LegacyMode
    ProfileCheck -- "true" --> ModernMode
    LegacyMode --> SetDefaults
    ModernMode --> FeatureChecks
    SetDefaults --> EnvCheck
    EnvCheck -- "'1'" --> InContainer
    EnvCheck -- "not '1'" --> OnHost
    InContainer --> FeatureChecks
    OnHost --> FeatureChecks
    FeatureChecks --> CatalogUpdate
    CatalogUpdate --> ServerCheck
    ServerCheck -- "yes" --> DisableDynamic
    ServerCheck -- "no" --> NewGateway
    DisableDynamic --> NewGateway
```

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 66-183, 364-383)

---

## Transport Mode Selection

The `--transport` flag controls how the gateway exposes the MCP protocol to clients [docs/generator/reference/mcp_gateway_run.md:35]().

| Transport | Flag value | Default port | Typical use |
|---|---|---|---|
| stdio | `stdio` | N/A | Single AI client (Claude Desktop, Cursor, etc.) |
| SSE | `sse` | `8811` | Multiple clients, legacy streaming |
| HTTP streaming | `streaming` | `8811` | Multiple clients, modern streaming |

For stdio, the AI client spawns the gateway as a subprocess. For SSE/streaming, the gateway binds a TCP port and clients connect over HTTP.

When `--port` is not set and transport is not `stdio`, the port defaults to `8811` [docs/generator/reference/mcp_gateway_run.md:28](). Setting `--port` with `--transport=stdio` is an error.

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 117-123, 205-206), `docs/generator/reference/mcp_gateway_run.md` (lines 28, 35)

---

## Server Selection Methods

In standalone mode, servers can be selected through three mutually exclusive mechanisms:

| Method | CLI Flag | Code Path | Behavior |
|---|---|---|---|
| **Named list** | `--servers server1,server2` | `options.ServerNames` | Enables exactly the specified servers; automatically disables `dynamic-tools` |
| **Enable all** | `--enable-all-servers` | Line 151-169 | Enables every server in the catalog; conflicts with `--servers` |
| **Profile** | `--profile my-profile` | `options.WorkingSet` | Uses a database profile; requires `profiles` feature flag enabled |

**Server selection logic:**

```mermaid
flowchart TD
    Start["RunE handler"]
    ProfileFeature{"features.IsProfilesFeatureEnabled()"}
    LegacyFlags{"--servers or\n--enable-all-servers\nset?"}
    ProfileFlag{"--profile set?"}
    Error["Return error:\nconflicting flags"]
    SetDefault["options.WorkingSet = 'default'"]
    ParseServers["Use options.ServerNames"]
    EnableAll{"--enable-all-servers?"}
    ReadCatalog["catalogTypes.ReadFrom()\nExtract all server names"]
    DisableDynamic["options.DynamicTools = false"]
    Continue["Continue with server names"]

    Start --> ProfileFeature
    ProfileFeature -- "false" --> ParseServers
    ProfileFeature -- "true" --> LegacyFlags
    LegacyFlags -- "yes" --> ProfileFlag
    LegacyFlags -- "no" --> ProfileFlag
    ProfileFlag -- "yes (conflict)" --> Error
    ProfileFlag -- "no (no servers)" --> SetDefault
    ParseServers --> EnableAll
    EnableAll -- "yes" --> ReadCatalog
    EnableAll -- "no" --> DisableDynamic
    ReadCatalog --> Continue
    DisableDynamic --> Continue
    SetDefault --> Continue
```

**Key behaviors:**
- When `--servers` is specified, the gateway populates `options.ServerNames` and automatically sets `options.DynamicTools = false` [cmd/docker-mcp/commands/gateway.go:174-180]() to disable the management tools (`mcp-find`, `mcp-add`).
- `--enable-all-servers` reads the catalog and extracts all server names [cmd/docker-mcp/commands/gateway.go:158-168]().
- Using `--profile` with `--servers` or `--enable-all-servers` returns an error [cmd/docker-mcp/commands/gateway.go:78-80]().

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 70-183, 151-181, 174-180)

---

## Catalog Source Resolution

The gateway resolves catalog sources through a multi-step process involving default selection, name-to-path conversion, and merging:

**Catalog resolution pipeline:**

```mermaid
flowchart LR
    CliFlag["--catalog flag\n(defaulted in gatewayCommand)"]
    Convert["convertCatalogNamesToPaths()\nLine 249-275"]
    CheckURL{"Single Docker catalog URL?"}
    GetConfigured["getConfiguredCatalogPaths()\nLine 229-247"]
    URLAdjust["catalog.GetDockerCatalogURL()\nBased on McpOAuthDcrEnabled"]
    Merge["buildUniqueCatalogPaths()\nLine 282-302"]
    Final["options.CatalogPath\nArray of catalog paths"]

    CliFlag --> Convert
    Convert --> CheckURL
    CheckURL -- "yes" --> URLAdjust
    CheckURL -- "no" --> GetConfigured
    GetConfigured --> URLAdjust
    URLAdjust --> Merge
    Merge --> Final
```

**Resolution rules:**
- `--catalog` accepts file paths or catalog names from configuration [docs/generator/reference/mcp_gateway_run.md:16]().
- `--additional-catalog` appends to the default catalog list [docs/generator/reference/mcp_gateway_run.md:10]().
- In-container mode defaults to `catalog.DockerCatalogURLV2`; on-host mode defaults to `docker-mcp.yaml`.
- The `mcp-oauth-dcr` feature flag determines whether to use catalog V2 or V3 URL.
- `buildUniqueCatalogPaths()` deduplicates while preserving precedence order: defaults → configured → additional.

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 125-134, 229-247, 249-275, 282-302), `docs/generator/reference/mcp_gateway_run.md` (lines 10, 16)

---

## Key Flags Summary

| Flag | Default (on-host) | Default (in-container) | Purpose |
|---|---|---|---|
| `--transport` | `stdio` | `stdio` | Protocol transport |
| `--port` | `0` | `0` | TCP port (auto `8811` for non-stdio) |
| `--servers` | *(none)* | *(none)* | Comma-separated server names |
| `--enable-all-servers` | `false` | `false` | Enable every catalog server |
| `--catalog` | `docker-mcp.yaml` | catalog V2/V3 URL | Catalog source(s) |
| `--registry` | `registry.yaml` | *(none)* | Enabled server registry |
| `--config` | `config.yaml` | *(none)* | Per-server config |
| `--tools-config` | `tools.yaml` | *(none)* | Tool allowlists |
| `--secrets` | `docker-desktop` | `docker-desktop:/run/secrets/mcp_secret:/.env` | Secret source chain |
| `--watch` | `true` | `false` | Auto-reload on config change |
| `--verbose` | `false` | `true` | Verbose logging |
| `--dry-run` | `false` | `false` | Start without listening (config test) |
| `--cpus` | `1` | `1` | CPU limit per MCP server container |
| `--memory` | `2Gb` | `2Gb` | Memory limit per MCP server container |
| `--block-secrets` | `true` | `true` | Block secrets in tool I/O |
| `--log-calls` | `true` | `true` | Log tool calls |

Sources: `cmd/docker-mcp/commands/gateway.go` (lines 187-223), `docs/generator/reference/mcp_gateway_run.md` (lines 8-38)

---

# Page: Docker Desktop Integration

# Docker Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [cmd/docker-mcp/client/ls.go](cmd/docker-mcp/client/ls.go)
- [pkg/desktop/features.go](pkg/desktop/features.go)
- [pkg/features/features.go](pkg/features/features.go)
- [pkg/oauth/credhelper_test.go](pkg/oauth/credhelper_test.go)
- [pkg/oauth/mode.go](pkg/oauth/mode.go)

</details>



This page explains how the Docker MCP Gateway integrates with Docker Desktop, including mode detection, configuration defaults, feature flag resolution, and mode-specific behaviors. Docker Desktop provides a streamlined experience with automatic profile enablement, secrets management, and OAuth orchestration, while Community Edition (CE) mode offers standalone operation with manual configuration.

For standalone deployment without Docker Desktop, see [Standalone Gateway Deployment](). For secrets management details, see [Secrets Management](). For OAuth flows, see [OAuth Authorization Flow]().

---

## Overview

Docker Desktop integration provides several enhancements over standalone (CE) mode:

| Feature | Docker Desktop Mode | Community Edition Mode |
|---|---|---|
| Profiles feature | **Enabled by default** | Requires `docker mcp feature enable profiles` |
| OAuth orchestration | Handled by Docker Desktop UI | Gateway runs own PKCE flows |
| Secrets storage | Docker Desktop Secrets Engine | Docker credential helpers |
| OAuth notifications | Real-time SSE events from Desktop | Not available |
| Admin policy enforcement | Supported via `admin-settings.json` | Not supported |
| Configuration defaults | Uses remote catalog URLs | Uses local catalog files |

The MCP Toolkit in Docker Desktop provides a UI-driven experience for managing MCP servers, while the underlying `docker-mcp` CLI plugin can be used independently.

Sources: [pkg/features/features.go:61-69](), [pkg/oauth/mode.go:10-28]()

---

## Mode Detection and Selection

The system determines whether it's running in Docker Desktop or Community Edition (CE) mode through several mechanisms, with the `desktop.IsRunningInDockerDesktop` function serving as the central decision point.

[pkg/desktop/features.go:142-172]()

**Desktop Detection Priority Order**

```mermaid
flowchart TD
    Start["desktop.IsRunningInDockerDesktop(ctx)"] --> ChkCtx{"Context has\nnoDockerDesktopContextKey?"}
    ChkCtx -- "yes" --> RetFalse1["return false\n(Forced CE mode)"]
    ChkCtx -- "no" --> ChkEnv{"DOCKER_MCP_IN_CONTAINER\n== '1'?"}
    ChkEnv -- "yes" --> RetFalse2["return false\n(Container mode = CE)"]
    ChkEnv -- "no" --> ChkOS{"runtime.GOOS?"}
    ChkOS -- "windows or darwin" --> RetTrue["return true\n(Desktop mode)"]
    ChkOS -- "linux" --> Ping["CheckDesktopIsRunning(ctx)\nGET /ping via ClientBackend"]
    Ping -- "200 OK" --> RetTrue
    Ping -- "error" --> RetFalse3["return false\n(Desktop not running)"]
```

Sources: [pkg/desktop/features.go:142-172](), [pkg/desktop/features.go:70-80]()

### Environment Variable Override

Setting `DOCKER_MCP_IN_CONTAINER=1` forces CE mode. This is critical because when running inside the gateway container, the CLI must not probe the Docker API before initialization to avoid "no context store initialized" errors.

[pkg/desktop/features.go:152-158]()

Additionally, `DOCKER_MCP_USE_CE=true` can be used to explicitly force CE mode for OAuth operations.

[pkg/oauth/mode.go:19-23]()

### Context-Based Override

Code can programmatically force CE mode by injecting `noDockerDesktopContextKey` into the context using `desktop.WithNoDockerDesktop(ctx)`. This is primarily used in testing scenarios.

[pkg/desktop/features.go:134-140]()

Sources: [pkg/desktop/features.go:134-172](), [pkg/oauth/mode.go:19-28]()

---

## Feature Flag System

The gateway uses two separate mechanisms for feature flag resolution: Docker Desktop's runtime flags and Docker CLI configuration flags.

### Desktop Runtime Flags: `CheckFeatureFlagIsEnabled`

Used to query feature flags exposed by Docker Desktop's `/features` HTTP endpoint. The primary flag is `MCPWorkingSets` for the profiles feature.

[pkg/desktop/features.go:19-37](), [pkg/desktop/features.go:117-123]()

The function:
1. Saves and restores the working directory (required because underlying code may change it).
2. Calls `getFeatures(ctx)` which performs a `GET /features` via `ClientBackend`.
3. Searches the returned `map[string]Feature` for the named flag with `Enabled: true`.

### User Setting Validation: `CheckFeatureIsEnabled`

Validates user-facing features that may be locked by an administrator. Performs two sequential checks:

[pkg/desktop/features.go:42-68]()

**Feature Validation Flow**

```mermaid
flowchart TD
    Start["desktop.CheckFeatureIsEnabled(ctx, settingName, label)"] --> Admin["Read admin-settings.json\nfrom Paths().AdminSettingPath"]
    Admin -- "exists" --> Locked{"locked == true AND\nvalue == false?"}
    Locked -- "yes" --> ErrAdmin["Return error:\nFeature disabled by administrator"]
    Locked -- "no" --> Settings["GET /app/settings via ClientBackend"]
    Admin -- "not found" --> Settings
    Settings -- "error" --> ErrDesktop["Return error:\nDocker Desktop not running"]
    Settings -- "success" --> CheckValue{"desktop.settingName.value\n== false?"}
    CheckValue -- "yes" --> ErrDisabled["Return error:\nFeature needs to be enabled"]
    CheckValue -- "no" --> Success["Return nil"]
```

| Check | Source | Behavior |
|---|---|---|
| Admin Lock | `admin-settings.json` | If `locked=true` and `value=false`, feature is disabled by admin |
| User Setting | `GET /app/settings` | Checks `$.desktop.settingName.value` |

Sources: [pkg/desktop/features.go:42-68](), [pkg/desktop/features.go:96-115]()

---

## The `Features` Interface

The `pkg/features` package wraps Desktop detection and flag resolution into a unified interface used throughout the command tree.

[pkg/features/features.go:11-15]()

```go
type Features interface {
    InitError() error
    IsProfilesFeatureEnabled() bool
    IsRunningInDockerDesktop() bool
}
```

`features.New(ctx, dockerCli)` constructs a `featuresImpl` during startup, determining both Desktop mode and profiles feature status:

[pkg/features/features.go:25-33]()

**Features Initialization Flow**

```mermaid
flowchart TD
    New["features.New(ctx, dockerCli)"] --> DetectDesktop["desktop.IsRunningInDockerDesktop(ctx)"]
    DetectDesktop --> StoreDesktop["featuresImpl.runningDockerDesktop = result"]
    StoreDesktop --> ReadProfiles["readProfilesFeature(ctx, dockerCli, runningDockerDesktop)"]
    ReadProfiles --> DesktopMode{"runningDockerDesktop?"}
    DesktopMode -- "true" --> DesktopCheck["desktop.CheckFeatureFlagIsEnabled(ctx, 'MCPWorkingSets')"]
    DesktopCheck --> StoreProfiles["featuresImpl.profilesEnabled = result"]
    DesktopMode -- "false" --> CLICheck["isProfilesCLIFeatureEnabled(dockerCli)"]
    CLICheck --> CheckConfig["dockerCli.ConfigFile().Features['profiles'] == 'enabled'"]
    CheckConfig --> StoreProfiles
    StoreProfiles --> Return["return &featuresImpl"]
```

Sources: [pkg/features/features.go:25-82]()

### Profiles Feature Resolution

The profiles feature (Working Sets) is enabled by default in Docker Desktop but requires explicit enablement in CE mode:

**In Docker Desktop Mode:**
- Checks `desktop.CheckFeatureFlagIsEnabled(ctx, "MCPWorkingSets")`.
- Returns `true` if the Desktop feature flag is enabled.
- **Default: enabled** in Docker Desktop 4.59+.

[pkg/features/features.go:62-65]()

**In CE Mode:**
- Reads `dockerCli.ConfigFile().Features["profiles"]`.
- Returns `true` only if value equals `"enabled"`.
- **Default: disabled** (requires manual configuration in `~/.docker/config.json`).

[pkg/features/features.go:71-82]()

Sources: [pkg/features/features.go:61-82]()

---

## OAuth Mode and Desktop Integration

The `pkg/oauth` package uses a parallel detection mechanism called `IsCEMode` to decide how OAuth tokens are obtained and stored.

[pkg/oauth/mode.go:19-28]()

| Condition | Result |
|---|---|
| `DOCKER_MCP_USE_CE=true` | CE mode (standalone OAuth) |
| `DOCKER_MCP_IN_CONTAINER=1` | CE mode |
| Windows or macOS | Desktop mode |
| Linux, Desktop running | Desktop mode |
| Linux, Desktop not running | CE mode |

`IsCEMode` is the logical inverse of `desktop.IsRunningInDockerDesktop`. In Desktop mode, OAuth is orchestrated by Docker Desktop itself; in CE mode, the gateway runs its own OAuth flows and uses credential helpers.

Sources: [pkg/oauth/mode.go:1-28](), [pkg/oauth/credhelper_test.go:12-50]()

### Client Status Integration

The `client ls` command integrates with Docker Desktop detection to report the status of Docker-specific AI clients like Gordon (Docker AI) and Codex.

[cmd/docker-mcp/client/ls.go:161-179]()

**Client Detection Logic:**

```mermaid
flowchart TD
    ParseGlobal["parseGlobalConfigs(ctx, config)"] --> CagentCheck["desktop.CheckFeatureFlagIsEnabled(ctx, 'DesktopCagent')"]
    ParseGlobal --> GordonCheck["desktop.CheckFeatureIsEnabled(ctx, 'enableDockerAI', 'Docker AI')"]
    CagentCheck --> Logic{"Gordon Enabled AND\nCagent Disabled?"}
    Logic -- "yes" --> AddGordon["Add client.VendorGordon to results"]
    AddGordon --> AddCodex["Add client.VendorCodex to results"]
    Logic -- "no" --> AddCodex
```

Sources: [cmd/docker-mcp/client/ls.go:161-179]()

---

## Summary: Desktop vs. CE Mode Behavior

| Subsystem | Desktop Mode | CE Mode |
|---|---|---|
| Feature flag source | Docker Desktop `/features` endpoint | Docker CLI `config.json` |
| OAuth orchestration | Docker Desktop handles token acquisition | Gateway runs standalone PKCE flows |
| Admin policy enforcement | `admin-settings.json` + `/app/settings` | Not supported |
| Profiles (Working Sets) | Enabled via `MCPWorkingSets` flag | Enabled via CLI feature flag |
| `DOCKER_MCP_IN_CONTAINER=1` | Forced to CE mode | Already CE mode |

Sources: [pkg/features/features.go:61-82](), [pkg/desktop/features.go:42-68](), [pkg/oauth/mode.go:19-28]()

---

# Page: Container Configuration

# Container Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/main.go](cmd/docker-mcp/main.go)
- [examples/docker-in-docker/README.md](examples/docker-in-docker/README.md)

</details>



Container configuration defines how MCP servers run as Docker containers, including their runtime environment, security constraints, resource limits, and network access. This page documents the configuration fields available in server definitions and how they translate to `docker run` arguments.

For server-specific configuration values (config and secrets), see [Server Configuration](#6.3). For catalog management where server definitions are stored, see [Catalog Management](#5). For the client pool that executes containers, see [Client Pool and Connection Management](#3.6).

## Overview

When the Gateway runs an MCP server in a container, it constructs `docker run` arguments from the server's catalog definition. The `catalog.Server` struct ([pkg/catalog/types.go:21-47]()) defines all available container configuration fields, and `clientPool.argsAndEnv()` ([pkg/gateway/clientpool.go:303-388]()) translates these into Docker runtime arguments.

The gateway plugin is initialized and executed via the `plugin.Run` function in the main entry point ([cmd/docker-mcp/main.go:34-43]()), which sets up the command hierarchy for managing these configurations.

MCP servers can run as:
- **Container servers** (`type: "server"`) - Docker containers started with `docker run`
- **Remote servers** (`type: "remote"`) - HTTP/SSE endpoints (no container configuration)
- **POCI tools** - Individual tools that run in ephemeral containers

This page focuses on container servers and POCI tools.

## Container Configuration Fields

### Server Definition Structure

```mermaid
graph TB
    subgraph "catalog.Server_Fields"
        Image["Image<br/>Docker image reference"]
        Command["Command[]<br/>Container entrypoint"]
        Env["Env[]<br/>Environment variables"]
        Secrets["Secrets[]<br/>Secret references"]
        Volumes["Volumes[]<br/>Volume mounts"]
        User["User<br/>UID:GID"]
        DisableNetwork["DisableNetwork<br/>Network isolation"]
        AllowHosts["AllowHosts[]<br/>Allowed hostnames"]
        ExtraHosts["ExtraHosts[]<br/>/etc/hosts entries"]
    end
    
    subgraph "Runtime_Translation"
        ArgsEnv["argsAndEnv()"]
        DockerRun["docker run arguments"]
        EnvVars["Environment variables"]
    end
    
    subgraph "Execution"
        Container["Running Container"]
        MCPProtocol["MCP over stdio"]
    end
    
    Image --> ArgsEnv
    Command --> ArgsEnv
    Env --> ArgsEnv
    Secrets --> ArgsEnv
    Volumes --> ArgsEnv
    User --> ArgsEnv
    DisableNetwork --> ArgsEnv
    AllowHosts --> ArgsEnv
    ExtraHosts --> ArgsEnv
    
    ArgsEnv --> DockerRun
    ArgsEnv --> EnvVars
    
    DockerRun --> Container
    EnvVars --> Container
    Container --> MCPProtocol
```

**Sources:** [pkg/catalog/types.go:21-47](), [pkg/gateway/clientpool.go:303-388]()

### Core Fields

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `image` | string | Docker image reference | `"mcp/brave-search@sha256:e13f..."` |
| `command` | []string | Override container command | `["--transport=stdio"]` |
| `env` | []Env | Environment variables | `[{name: "API_URL", value: "https://api.example.com"}]` |
| `secrets` | []Secret | Secret references | `[{name: "api.key", env: "API_KEY"}]` |
| `volumes` | []string | Volume mounts | `["/local/data:/data:ro"]` |
| `user` | string | User/group ID | `"1001:2002"` |
| `disableNetwork` | bool | Disable container networking | `true` |
| `allowHosts` | []string | Allowed hostnames (requires proxy) | `["api.github.com"]` |
| `extraHosts` | []string | Custom /etc/hosts entries | `["myhost:192.168.1.100"]` |

**Sources:** [pkg/catalog/types.go:21-47]()

## Base Container Arguments

Every container starts with a base set of arguments for security and resource management:

```mermaid
graph LR
    subgraph "baseArgs_Function"
        Run["docker run"]
        Security["Security Flags"]
        Resources["Resource Limits"]
        Labels["MCP Labels"]
    end
    
    Run --> Security
    Security --> Remove["--rm"]
    Security --> Interactive["-i"]
    Security --> Init["--init"]
    Security --> NoPriv["--security-opt<br/>no-new-privileges"]
    
    Run --> Resources
    Resources --> CPUs["--cpus<br/>(if set)"]
    Resources --> Memory["--memory<br/>(if set)"]
    Resources --> PullNever["--pull never"]
    
    Run --> Labels
    Labels --> Label1["-l docker-mcp=true"]
    Labels --> Label2["-l docker-mcp-tool-type=mcp"]
    Labels --> Label3["-l docker-mcp-name=<name>"]
    Labels --> Label4["-l docker-mcp-transport=stdio"]
```

**Base arguments** ([pkg/gateway/clientpool.go:276-301]()):
- `--rm` - Auto-remove container on exit
- `-i` - Keep stdin open for MCP stdio protocol
- `--init` - Run init process to reap zombies
- `--security-opt no-new-privileges` - Prevent privilege escalation
- `--cpus N` - CPU limit (from Gateway options)
- `--memory M` - Memory limit (from Gateway options)
- `--pull never` - Don't pull images (must be pre-pulled)

**Container labels** for identification:
- `docker-mcp=true` - Marks container as MCP-managed
- `docker-mcp-tool-type=mcp` - Server type
- `docker-mcp-name=<name>` - Server name
- `docker-mcp-transport=stdio` - Transport protocol

**Sources:** [pkg/gateway/clientpool.go:276-301]()

## Environment Variables and Secrets

### Environment Variable Resolution

Environment variables support two resolution modes:

1. **Template evaluation** - Uses `{{variable}}` syntax with config values
2. **Environment expansion** - Uses `$VARIABLE` syntax with previously-set env vars

```mermaid
graph TB
    subgraph "Env_Field_Processing"
        EnvSpec["catalog.Env<br/>{name, value}"]
        Template{{"Contains<br/>{{ }} ?"}}
        Expand{{"Contains<br/>$ ?"}}
        Evaluate["eval.Evaluate()<br/>Use server config"]
        ExpandEnv["expandEnv()<br/>Use previous env vars"]
        Final["Final value"]
    end
    
    EnvSpec --> Template
    Template -->|Yes| Evaluate
    Template -->|No| Expand
    Expand -->|Yes| ExpandEnv
    Expand -->|No| Final
    Evaluate --> Final
    ExpandEnv --> Final
    
    Final --> DockerArgs["-e NAME"]
    Final --> EnvArray["env[]=NAME=value"]
```

**Sources:** [pkg/gateway/clientpool.go:346-358]()

**Example configurations:**

```yaml
# Template evaluation (from server config)
env:
  - name: GRAFANA_URL
    value: '{{grafana.url}}'  # Resolved from server.config.grafana.url

# Environment expansion (reference other env vars)
env:
  - name: INTERNAL_INTEGRATION_TOKEN
    value: ''  # Set from secret
  - name: OPENAPI_MCP_HEADERS
    value: '{"Authorization": "Bearer $INTERNAL_INTEGRATION_TOKEN"}'
```

**Test examples:** [pkg/gateway/clientpool_test.go:21-48](), [pkg/gateway/clientpool_test.go:70-92]()

### Secret Resolution

Secrets are resolved differently based on runtime mode:

```mermaid
graph TB
    subgraph "Secret_Resolution"
        SecretSpec["catalog.Secret<br/>{name, env}"]
        Mode{{"Mode?"}}
        
        ProfileMode["Profile Mode"]
        LegacyMode["Legacy Mode"]
        
        SecretURI["se://docker/mcp/<name>"]
        ActualValue["Actual secret value"]
        
        DockerResolve["Docker Desktop<br/>resolves at runtime"]
        PassThrough["Pass to container<br/>as-is"]
    end
    
    SecretSpec --> Mode
    Mode -->|"Profiles<br/>(Desktop)"| ProfileMode
    Mode -->|"Legacy<br/>(Files)"| LegacyMode
    
    ProfileMode --> SecretURI
    SecretURI --> DockerResolve
    DockerResolve --> PassThrough
    
    LegacyMode --> ActualValue
    ActualValue --> PassThrough
    
    PassThrough --> EnvVar["Environment<br/>variable"]
```

**Sources:** [pkg/gateway/clientpool.go:329-343]()

**Profile mode (Desktop):**
- Secrets stored as `se://docker/mcp/<secret-name>` URIs
- Docker Desktop resolves URIs at container runtime
- Gateway passes URIs directly to containers

**Legacy mode (Files):**
- Secrets are plain values in `ServerConfig.Secrets` map
- Gateway passes actual values to containers

**Example:**

```yaml
secrets:
  - name: grafana.api_key
    env: GRAFANA_API_KEY
```

Translates to:
- `docker run -e GRAFANA_API_KEY ...`
- `env=["GRAFANA_API_KEY=se://docker/mcp/grafana.api_key"]` (or actual value)

**Test examples:** [pkg/gateway/clientpool_test.go:36-48](), [pkg/gateway/clientpool_test.go:94-118]()

## Volume Mounts

### Volume Configuration

Volumes support template evaluation for dynamic mount paths:

```yaml
volumes:
  - '/local/data:/data'
  - '/var/log:/logs:ro'
  - '{{hub.log_path|mount_as:/logs:ro}}'  # Conditional mount with template
```

**Template filter `mount_as`:**
- If config value exists: creates mount with specified container path
- If config value empty/missing: omits mount entirely
- Syntax: `{{config.path|mount_as:/container/path[:options]}}`

**Test examples:** [pkg/gateway/clientpool_test.go:120-138](), [pkg/gateway/clientpool_test.go:140-153]()

### Volume Translation Flow

```mermaid
graph LR
    subgraph "Volume_Processing"
        Spec["volumes[]<br/>from catalog"]
        Eval["eval.EvaluateList()<br/>Apply config values"]
        Empty{{"Empty<br/>string?"}}
        Skip["Skip mount"]
        Append["Append -v flag"]
    end
    
    Spec --> Eval
    Eval --> Empty
    Empty -->|Yes| Skip
    Empty -->|No| Append
    
    Append --> DockerArgs["docker run<br/>-v /src:/dst"]
```

**Sources:** [pkg/gateway/clientpool.go:360-367]()

**Note:** The Gateway no longer automatically adds `:ro` (read-only) flags to volumes. Volumes are mounted with permissions as specified in the catalog.

## Network Configuration

### Network Isolation Modes

```mermaid
graph TB
    subgraph "Network_Configuration"
        Server["Server Definition"]
        
        DisableNet{{"disableNetwork<br/>= true?"}}
        AllowHosts{{"allowHosts[]<br/>specified?"}}
        
        NetNone["--network none"]
        Proxy["Start proxy<br/>containers"]
        Gateway["--network<br/>(gateway networks)"]
    end
    
    subgraph "Proxy_Configuration"
        ProxyDNS["Proxy DNS server"]
        ProxyHTTP["HTTP proxy"]
        TargetConfig["targetConfig<br/>{dns, links, env}"]
    end
    
    Server --> DisableNet
    DisableNet -->|Yes| NetNone
    DisableNet -->|No| AllowHosts
    
    AllowHosts -->|Yes| Proxy
    AllowHosts -->|No| Gateway
    
    Proxy --> ProxyDNS
    Proxy --> ProxyHTTP
    ProxyDNS --> TargetConfig
    ProxyHTTP --> TargetConfig
    TargetConfig --> Gateway
```

**Sources:** [pkg/gateway/clientpool.go:308-328]()

### Network Modes

**1. Complete isolation** (`disableNetwork: true`):
```yaml
disableNetwork: true
```
Translates to: `--network none`

**2. Selective access** (`allowHosts: [...]`):
```yaml
allowHosts:
  - api.github.com
  - api.openai.com
```
Starts DNS and HTTP proxy containers, configures container to use proxies ([pkg/gateway/clientpool.go:460-465]())

**3. Gateway network access** (default):
```yaml
# No network restrictions
```
Container joins same networks as gateway

### Extra Hosts

Custom `/etc/hosts` entries for hostname resolution:

```yaml
extraHosts:
  - "myhost:192.168.1.100"
  - "anotherhost:10.0.0.1"
```

Translates to:
```bash
docker run \
  --add-host myhost:192.168.1.100 \
  --add-host anotherhost:10.0.0.1
```

**Test example:** [pkg/gateway/clientpool_test.go:190-211]()

**Sources:** [pkg/gateway/clientpool.go:380-385]()

## User and Permissions

### User Configuration

Specify the user/group ID to run the container as:

```yaml
user: "1001:2002"
```

Supports template evaluation:
```yaml
user: "{{runtime.uid}}:{{runtime.gid}}"
```

**Translation logic** ([pkg/gateway/clientpool.go:369-378]()):
1. Check if `user` field contains templates (`{{...}}`)
2. If yes, evaluate using server config values
3. If no, use as-is
4. If empty after evaluation, omit `-u` flag
5. Otherwise: `docker run -u <uid>:<gid>`

**Test example:** [pkg/gateway/clientpool_test.go:175-188]()

## Command Override

### Command Field

Override the container's entrypoint command:

```yaml
command:
  - --transport=stdio
  - --verbose
```

**Processing** ([pkg/gateway/clientpool.go:470-475]()):
1. Evaluate command array with config values: `eval.EvaluateList()`
2. Expand environment variable references: `expandEnvList()`
3. Append to docker run args after image name

**Order of arguments:**
```bash
docker run [base-args] [network] [secrets] [env] [volumes] [user] [image] [command]
```

**Test example:** [pkg/gateway/clientpool_test.go:21-48]()

## Container Lifecycle

### Container Creation Flow

```mermaid
sequenceDiagram
    participant CP as clientPool
    participant CG as clientGetter
    participant Docker as Docker CLI
    participant Container as MCP Container
    
    CP->>CG: GetClient(ctx)
    activate CG
    
    CG->>CG: Check proxies needed?
    alt AllowHosts specified
        CG->>Docker: Start proxy containers
        Docker-->>CG: targetConfig{dns,links}
    end
    
    CG->>CG: argsAndEnv(serverConfig)
    Note over CG: Build docker run args<br/>Resolve secrets<br/>Evaluate templates
    
    CG->>Docker: docker run [args] [image] [command]
    Docker->>Container: Start with stdio
    Container-->>CG: MCP stdio protocol
    
    CG->>Container: Initialize(ctx, params)
    Container-->>CG: InitializeResult
    
    CG-->>CP: mcpclient.Client
    deactivate CG
```

**Sources:** [pkg/gateway/clientpool.go:444-516]()

### Long-Lived vs Short-Lived

The Gateway supports two container lifecycle modes:

**Long-lived containers** ([pkg/gateway/clientpool.go:70-83]()):
- Cached in `clientPool.keptClients` map
- Reused across multiple tool calls
- Context: `context.Background()` (not tied to request)
- Conditions:
  - `spec.longLived = true`, OR
  - `gateway.LongLived = true` (global flag), OR
  - Remote server (always cached)

**Short-lived containers:**
- Created per request
- Destroyed after use
- Context: request context (canceled on client disconnect)

## POCI Tool Containers

POCI (Packaged OCI) tools run individual tools in ephemeral containers:

### POCI Container Configuration

```mermaid
graph TB
    subgraph "catalog.Tool_Structure"
        ToolName["name: string"]
        Container["container:<br/>{image,command,volumes,user}"]
        Parameters["parameters:<br/>JSON schema"]
    end
    
    subgraph "Runtime_Execution"
        Params["CallToolParams<br/>arguments map"]
        Eval["eval.Evaluate()<br/>Substitute params"]
        Args["docker run args"]
        Output["CallToolResult"]
    end
    
    ToolName --> Params
    Container --> Eval
    Parameters --> Params
    Params --> Eval
    Eval --> Args
    Args --> Output
```

**POCI-specific fields** ([pkg/catalog/types.go:151-156]()):
```go
type Container struct {
    Image   string   // Docker image
    Command []string // Command with {{param}} templates
    Volumes []string // Volume mounts with templates
    User    string   // User ID (optional)
}
```

**Execution flow** ([pkg/gateway/clientpool.go:214-274]()):
1. Extract `arguments` map from `CallToolParams`
2. Evaluate volumes: `eval.EvaluateList(tool.Container.Volumes, arguments)`
3. Evaluate user: `eval.Evaluate(tool.Container.User, arguments)`
4. Evaluate command: `eval.EvaluateList(tool.Container.Command, arguments)`
5. Run: `docker run [args] [image] [command]`
6. Capture stdout as tool result

**Example POCI tool:**
```yaml
name: list-files
container:
  image: alpine:latest
  command:
    - ls
    - -la
    - '{{directory}}'
  volumes:
    - '{{host_path}}:{{container_path}}:ro'
  user: '1000:1000'
parameters:
  type: object
  properties:
    directory:
      type: string
    host_path:
      type: string
    container_path:
      type: string
```

## Security Model

### Security Constraints

```mermaid
graph TB
    subgraph "Security_Layers"
        Base["Base Security"]
        Network["Network Isolation"]
        User["User Permissions"]
        Secrets["Secret Masking"]
    end
    
    subgraph "Base_Security_Flags"
        NoNewPriv["--security-opt<br/>no-new-privileges"]
        Init["--init<br/>Zombie reaping"]
        AutoRemove["--rm<br/>Auto-cleanup"]
    end
    
    subgraph "Network_Security"
        NetNone["--network none"]
        Proxy["Proxy enforcement"]
        GatewayNet["Gateway networks only"]
    end
    
    subgraph "User_Security"
        NonRoot["Non-root user<br/>(if specified)"]
        DefaultRoot["Default: root<br/>(container image)"]
    end
    
    subgraph "Secret_Security"
        URIMasking["se:// URI masking<br/>in logs"]
        ValueMasking["Actual value masking<br/>first 4 chars + ****"]
    end
    
    Base --> NoNewPriv
    Base --> Init
    Base --> AutoRemove
    
    Network --> NetNone
    Network --> Proxy
    Network --> GatewayNet
    
    User --> NonRoot
    User --> DefaultRoot
    
    Secrets --> URIMasking
    Secrets --> ValueMasking
```

**Sources:** [pkg/gateway/clientpool.go:276-301](), [pkg/gateway/clientpool.go:408-419]()

### Security Best Practices

**1. No privilege escalation:**
- `--security-opt no-new-privileges` prevents setuid/setgid
- Always applied ([pkg/gateway/clientpool.go:279]())

**2. Resource limits:**
- CPU and memory limits prevent DoS
- Configured via Gateway options

**3. Network isolation:**
- `disableNetwork: true` for offline tools
- `allowHosts: [...]` for selective access
- Default: gateway networks only

**4. Secret masking:**
- Logs show `****` for secret values
- `se://` URIs shown in full (safe references)
- Function: `maskSecret()` ([pkg/gateway/clientpool.go:409-419]())

**5. Auto-cleanup:**
- `--rm` ensures containers don't accumulate
- No persistent state by default

## Docker-in-Docker Mode

The project provides a specific example for running the Gateway and MCP servers within a single Docker-in-Docker container ([examples/docker-in-docker/README.md:1-10]()).

**Effect** ([pkg/gateway/clientpool.go:288-290]()):
```go
if os.Getenv("DOCKER_MCP_IN_DIND") == "1" {
    args = append(args, "--privileged")
}
```

When `DOCKER_MCP_IN_DIND=1` is set, the gateway adds the `--privileged` flag to MCP server containers. This is often necessary for nested container operations.

## Complete Example

### Full Server Definition with Container Config

```yaml
name: playwright
description: Playwright MCP server for web automation
title: Playwright
type: server
longLived: true
image: mcp/playwright@sha256:53da89d1da3dfbb61c10f707c1713cfee1f870f7fba5334e126c6c765e37db56

# Environment variables
env:
  - name: DISPLAY
    value: ':99'
  - name: PLAYWRIGHT_BROWSERS_PATH
    value: /ms-playwright

# Secrets
secrets:
  - name: playwright.api_key
    env: PLAYWRIGHT_API_KEY

# Volume mounts
volumes:
  - '{{playwright.screenshots_dir|mount_as:/screenshots}}'
  - '/tmp/.X11-unix:/tmp/.X11-unix:ro'

# User permissions
user: "1000:1000"

# Network configuration
extraHosts:
  - "testserver:192.168.1.100"

# Command override
command:
  - --transport=stdio
  - --verbose
```

### Resulting Docker Command

```bash
docker run \
  # Base security
  --rm -i --init --security-opt no-new-privileges \
  --cpus 2 --memory 4Gb --pull never \
  
  # Labels
  -l docker-mcp=true \
  -l docker-mcp-tool-type=mcp \
  -l docker-mcp-name=playwright \
  -l docker-mcp-transport=stdio \
  
  # Network
  --network mcp-gateway-network \
  --add-host testserver:192.168.1.100 \
  
  # Environment & Secrets
  -e DISPLAY \
  -e PLAYWRIGHT_BROWSERS_PATH \
  -e PLAYWRIGHT_API_KEY \
  
  # Volumes
  -v /local/screenshots:/screenshots \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  
  # User
  -u 1000:1000 \
  
  # Image & Command
  mcp/playwright@sha256:53da89d1da3dfbb61c10f707c1713cfee1f870f7fba5334e126c6c765e37db56 \
  --transport=stdio \
  --verbose
```

## Summary of Configuration Translation

| Catalog Field | Docker Argument | Processing |
|---------------|----------------|------------|
| `image` | Image name (last positional) | Direct |
| `command` | Command args (after image) | Template eval + env expansion |
| `env[].name/value` | `-e NAME` + `env[]=NAME=value` | Template eval or env expansion |
| `secrets[].name/env` | `-e ENV` + `env[]=ENV=value` | Secret resolution |
| `volumes[]` | `-v mount` | Template eval, filter empty |
| `user` | `-u uid:gid` | Template eval |
| `disableNetwork: true` | `--network none` | Direct |
| `allowHosts[]` | `--network`, `--dns`, `--link` | Proxy setup |
| `extraHosts[]` | `--add-host host:ip` | Direct |
| (Gateway options) | `--cpus`, `--memory` | From Options |
| (Always) | `--rm`, `-i`, `--init`, `--security-opt` | Base security |

**Sources:** [pkg/gateway/clientpool.go:303-388](), [pkg/gateway/clientpool.go:276-301](), [cmd/docker-mcp/main.go:20-44]()

---

# Page: Docker-in-Docker (DinD) Mode

# Docker-in-Docker (DinD) Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-bake.hcl](docker-bake.hcl)
- [examples/client/compose.yaml](examples/client/compose.yaml)
- [examples/compose-static/compose.yaml](examples/compose-static/compose.yaml)
- [examples/config/compose.yaml](examples/config/compose.yaml)
- [examples/docker-in-docker/compose.yaml](examples/docker-in-docker/compose.yaml)
- [examples/health/compose.yaml](examples/health/compose.yaml)
- [examples/interceptors/compose.yaml](examples/interceptors/compose.yaml)
- [examples/mcp_toolkit/compose.yaml](examples/mcp_toolkit/compose.yaml)
- [examples/minimal-compose/compose.yaml](examples/minimal-compose/compose.yaml)
- [examples/postgresql/compose.yaml](examples/postgresql/compose.yaml)
- [examples/remote_mcp/compose.yaml](examples/remote_mcp/compose.yaml)
- [examples/secrets/compose.yaml](examples/secrets/compose.yaml)

</details>



This document explains the Docker-in-Docker (DinD) deployment mode for the MCP Gateway, which bundles a complete Docker daemon inside the gateway container. DinD mode enables the gateway to manage MCP server containers in environments where the host Docker daemon is unavailable or isolated.

For standard gateway deployment options, see [Standalone Gateway Deployment](#11.1). For general container configuration, see [Container Configuration](#11.3). For Docker Desktop integration, see [Docker Desktop Integration](#11.2).

---

## Purpose and Architecture

The `mcp-gateway-dind` image packages the MCP Gateway with a Docker daemon (`dockerd`) running inside the same container. This creates a self-contained unit where the gateway can spawn and manage MCP server containers without requiring access to the host's Docker socket.

### Standard vs. DinD Architecture

Standard Mode Architecture:
```mermaid
graph TB
    Gateway1["docker/mcp-gateway:v2<br/>ENTRYPOINT: /docker-mcp gateway run"]
    HostDocker1["Host dockerd<br/>/var/run/docker.sock"]
    Servers1["MCP Server Containers<br/>docker run commands"]
    
    Gateway1 -.->|"Docker API client"| HostDocker1
    HostDocker1 --> Servers1
```

DinD Mode Architecture:
```mermaid
graph TB
    DinDContainer["docker/mcp-gateway:dind<br/>ENTRYPOINT: /run.sh"]
    InnerDocker["dockerd process<br/>started by dockerd-entrypoint.sh"]
    GatewayProc["/docker-mcp gateway run --port=$PORT<br/>exec from /run.sh"]
    Servers2["MCP Server Containers<br/>managed by inner dockerd"]
    
    DinDContainer --> InnerDocker
    DinDContainer --> GatewayProc
    GatewayProc -.->|"DOCKER_HOST=unix:///var/run/docker.sock"| InnerDocker
    InnerDocker --> Servers2
```

**Sources:** [Dockerfile:138-171](), [docker-bake.hcl:88-95]()

---

## The Startup Script

The DinD image uses a custom startup script at `/run.sh` that orchestrates the two-stage initialization process.

/run.sh Startup Sequence:
```mermaid
sequenceDiagram
    participant Entry as "/run.sh"<br/>(ENTRYPOINT)
    participant DockerdEP as "dockerd-entrypoint.sh"<br/>(from docker:dind)
    participant Dockerd as "dockerd"<br/>(background process)
    participant Gateway as "/docker-mcp gateway run"<br/>(exec replaces shell)
    
    Entry->>Entry: "set -euxo pipefail"
    Entry->>Entry: "export TINI_SUBREAPER=1"
    Entry->>Entry: "export DOCKER_DRIVER=vfs"
    Entry->>DockerdEP: "dockerd-entrypoint.sh dockerd &"
    DockerdEP->>Dockerd: "Start in background"
    
    loop "until docker info succeeds"
        Entry->>Dockerd: "docker info > /dev/null 2>&1"
        alt "dockerd not ready"
            Dockerd-->>Entry: "exit code != 0"
            Entry->>Entry: "sleep 1"
        else "dockerd ready"
            Dockerd-->>Entry: "exit code = 0"
        end
    end
    
    Entry->>Entry: "export DOCKER_MCP_IN_CONTAINER=1"
    Entry->>Entry: "export DOCKER_MCP_IN_DIND=1"
    Entry->>Gateway: "exec /docker-mcp gateway run --port=$PORT \"$@\""
    Note over Gateway: "Gateway process replaces shell"<br/>"becomes PID 1's child"
    Gateway->>Dockerd: "Docker API calls to manage servers"
```

### Script Implementation

The `/run.sh` script performs the following steps:

| Step | Action | Environment Variable | Purpose |
|------|--------|---------------------|---------|
| 1 | Start dockerd | `TINI_SUBREAPER=1` | Enable process reaping [Dockerfile:152]() |
| 2 | Configure storage | `DOCKER_DRIVER=vfs` | Use VFS storage driver [Dockerfile:153]() |
| 3 | Wait for dockerd | - | Poll `docker info` until ready [Dockerfile:156-160]() |
| 4 | Set container flag | `DOCKER_MCP_IN_CONTAINER=1` | Signal gateway it's containerized [Dockerfile:163]() |
| 5 | Set DinD flag | `DOCKER_MCP_IN_DIND=1` | Signal DinD-specific behavior [Dockerfile:164]() |
| 6 | Start gateway | `PORT=8080` (default) | Launch gateway process [Dockerfile:166-169]() |

The script uses `exec` for the final gateway command, replacing the shell process and ensuring proper signal handling [Dockerfile:166]().

**Sources:** [Dockerfile:147-167]()

---

## Build Configuration

### Multi-Stage Build Process

Dockerfile Build Stages:
```mermaid
graph TB
    subgraph "Stage: dind"
        DinDBase["FROM docker:dind@sha256:4dd2f..."]
        Cleanup["RUN rm /usr/local/bin/docker-compose<br/>/usr/local/libexec/docker/cli-plugins/docker-compose<br/>/usr/local/libexec/docker/cli-plugins/docker-buildx"]
        
        DinDBase --> Cleanup
    end
    
    subgraph "Stage: mcp-gateway-dind"
        ScratchBase["FROM scratch"]
        CopyDinD["COPY --from=dind / /"]
        InstallPkgs["RUN apk update && apk add socat jq"]
        CopyGateway["COPY --from=docker/mcp-gateway /docker-mcp /"]
        CreateScript["RUN cat <<-'EOF' >/run.sh<br/>...startup script...<br/>EOF"]
        ChmodScript["RUN chmod +x /run.sh"]
        SetEnv["ENV PORT=8080"]
        SetEntry["ENTRYPOINT [/run.sh]"]
        
        ScratchBase --> CopyDinD
        CopyDinD --> InstallPkgs
        InstallPkgs --> CopyGateway
        CopyGateway --> CreateScript
        CreateScript --> ChmodScript
        ChmodScript --> SetEnv
        SetEnv --> SetEntry
    end
    
    Cleanup -.->|"COPY --from=dind"| CopyDinD
```

The `dind` stage removes unnecessary plugins to reduce image size [Dockerfile:139-141]:

| Removed File | Type | Reason |
|--------------|------|--------|
| `/usr/local/bin/docker-compose` | Binary | Not needed for MCP server management |
| `/usr/local/libexec/docker/cli-plugins/docker-compose` | Plugin | Compose functionality unused |
| `/usr/local/libexec/docker/cli-plugins/docker-buildx` | Plugin | BuildKit features unused |

Additional utilities installed in final stage [Dockerfile:145]:
- `socat` - For socket proxying and stdio transport debugging
- `jq` - For JSON processing in gateway scripts and tools

**Sources:** [Dockerfile:138-171](), [docker-bake.hcl:88-95]()

### Bake Configuration

The `mcp-gateway-dind` bake target configuration [docker-bake.hcl:88-95]:

| Property | Value | Purpose |
|----------|-------|---------|
| **inherits** | `["_base"]` | Inherits common configuration including attestations |
| **context** | `.` | Root directory (repository root) |
| **target** | `mcp-gateway-dind` | References `mcp-gateway-dind` stage in Dockerfile |
| **platforms** | `linux/arm64`, `linux/amd64` | Multi-architecture build support |
| **output** | `type=image,name=docker/mcp-gateway:dind` | Published image name and tag |

The `_base` target provides shared configuration [docker-bake.hcl:37-50]:

```hcl
target _base {
  inherits = ["docker-metadata-action"]
  output = ["type=docker"]
  platforms = ["linux/arm64", "linux/amd64"]
  attest = [
    { type = "provenance", mode = "max" },
    { type = "sbom" }
  ]
}
```

**Sources:** [docker-bake.hcl:37-50](), [docker-bake.hcl:88-95]()

---

## Deployment and Configuration

### Basic Deployment

Run the DinD gateway with default settings as shown in the provided example [examples/docker-in-docker/compose.yaml:1-12]:

```yaml
services:
  gateway:
    image: docker/mcp-gateway:dind
    privileged: true
    ports:
      - "8080:8080"
    command:
      - --port=8080
      - --transport=sse
      - --servers=fetch
      - --memory=512Mb
```

The `privileged: true` flag is **required** for the inner `dockerd` to function [examples/docker-in-docker/compose.yaml:4]().

### Configuration Options

Environment variables in DinD execution:

| Variable | Default | Set By | Description |
|----------|---------|--------|-------------|
| `PORT` | `8080` | `ENV PORT=8080` [Dockerfile:169]() | Gateway HTTP listening port |
| `DOCKER_MCP_IN_CONTAINER` | `1` | `export` in `/run.sh` [Dockerfile:163]() | Signals gateway is containerized |
| `DOCKER_MCP_IN_DIND` | `1` | `export` in `/run.sh` [Dockerfile:164]() | Signals DinD-specific mode |
| `DOCKER_DRIVER` | `vfs` | `export` in `/run.sh` [Dockerfile:153]() | Docker storage driver for `dockerd` |
| `TINI_SUBREAPER` | `1` | `export` in `/run.sh` [Dockerfile:152]() | Enable zombie process reaping |

Additional gateway flags can be passed as command arguments (appended to `"$@"` in `/run.sh` [Dockerfile:166]()).

**Sources:** [Dockerfile:147-170](), [examples/docker-in-docker/compose.yaml:1-12]()

### Volume Mounts

The `/misc` volume is pre-populated with the `docker-mcp-bridge` utility [Dockerfile:132-133]().

| Mount | Purpose | Notes |
|-------|---------|-------|
| `/misc` | Bridge utilities | Pre-populated from `build-mcp-bridge` stage [Dockerfile:133]() |
| `/var/lib/docker` | Inner `dockerd` storage | Persistent storage for pulled images and containers |

**Sources:** [Dockerfile:132-133](), [Dockerfile:124-129]()

---

## Use Cases

### When to Use DinD Mode

DinD mode is appropriate for:

1. **Kubernetes/Orchestrator Deployments** - When deploying the gateway in Kubernetes where host Docker access is restricted.
2. **Isolated Testing Environments** - When running integration tests that need complete Docker environment isolation.
3. **Multi-Tenant Scenarios** - When each gateway instance must have isolated container namespaces.

### When to Avoid DinD Mode

Standard mode is preferred when:

1. **Performance Requirements** - DinD has overhead from nested containerization.
2. **Resource Constraints** - DinD requires `privileged` mode and additional memory.
3. **Host Docker Available** - Standard mode is simpler when host socket is accessible via `/var/run/docker.sock` [examples/health/compose.yaml:17]().

---

## Storage Driver

The DinD image uses the `vfs` storage driver by default (`DOCKER_DRIVER=vfs` in [Dockerfile:153]()):

### VFS Driver Characteristics

| Aspect | Behavior |
|--------|----------|
| **Performance** | Slower than overlay2 |
| **Compatibility** | Works in all environments without kernel feature dependencies |
| **Space Efficiency** | No layer deduplication |

The `vfs` driver is chosen for maximum compatibility in DinD scenarios [Dockerfile:153]().

---

## CI/CD Integration

Build and Publish Pipeline:
```mermaid
graph TB
    MainBranch["git push to main"]
    GHAction[".github/workflows/main.yml<br/>Merge on Main workflow"]
    MakeTarget["make push-mcp-gateway"]
    BakeCmd["docker buildx bake mcp-gateway mcp-gateway-dind --push"]
    
    subgraph "Bake Targets"
        Target1["target: mcp-gateway<br/>platforms: linux/arm64, linux/amd64"]
        Target2["target: mcp-gateway-dind<br/>platforms: linux/arm64, linux/amd64"]
    end
    
    subgraph "Docker Hub Registry"
        StandardImg["docker/mcp-gateway:latest<br/>docker/mcp-gateway:v2"]
        DinDImg["docker/mcp-gateway:dind"]
    end
    
    MainBranch --> GHAction
    GHAction --> MakeTarget
    MakeTarget --> BakeCmd
    BakeCmd --> Target1
    BakeCmd --> Target2
    Target1 --> StandardImg
    Target2 --> DinDImg
```

The build process is defined in:

| Component | File | Purpose |
|-----------|------|---------|
| **GitHub Action** | `.github/workflows/main.yml` | Triggers on main branch push [main.yml:7-9]() |
| **Make target** | `Makefile:69-70` | `push-mcp-gateway` invokes bake |
| **Bake config** | `docker-bake.hcl:77-95` | Defines `mcp-gateway` and `mcp-gateway-dind` targets |
| **Dockerfile** | `Dockerfile:130-171` | Multi-stage build for both images |

**Sources:** [Makefile:69-70](), [.github/workflows/main.yml:41-42](), [docker-bake.hcl:77-95](), [Dockerfile:130-171]()

---

## Limitations and Considerations

### Security Implications

The `privileged` requirement has security implications as the container has root access to host kernel features [examples/docker-in-docker/compose.yaml:4]().

### Process Management

The startup script uses `TINI_SUBREAPER=1` [Dockerfile:152]() to ensure proper zombie process reaping within the DinD environment. The `exec` command in the final line [Dockerfile:166]() ensures the gateway process receives signals directly.

### Image Size

The DinD image is larger than the standard gateway image due to the included Docker daemon [Dockerfile:138-144]().

**Sources:** [Dockerfile:138-171](), [examples/docker-in-docker/compose.yaml:4]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog.go](cmd/docker-mcp/commands/catalog.go)
- [cmd/docker-mcp/commands/import.go](cmd/docker-mcp/commands/import.go)
- [cmd/docker-mcp/commands/mcpregistry_test.go](cmd/docker-mcp/commands/mcpregistry_test.go)
- [cmd/docker-mcp/commands/root.go](cmd/docker-mcp/commands/root.go)
- [docs/generator/reference/docker_mcp.yaml](docs/generator/reference/docker_mcp.yaml)
- [docs/generator/reference/docker_mcp_catalog_import.yaml](docs/generator/reference/docker_mcp_catalog_import.yaml)
- [docs/generator/reference/docker_mcp_gateway_run.yaml](docs/generator/reference/docker_mcp_gateway_run.yaml)
- [docs/generator/reference/mcp.md](docs/generator/reference/mcp.md)
- [docs/generator/reference/mcp_catalog_import.md](docs/generator/reference/mcp_catalog_import.md)
- [docs/generator/reference/mcp_gateway_run.md](docs/generator/reference/mcp_gateway_run.md)
- [docs/generator/reference/mcp_import.md](docs/generator/reference/mcp_import.md)
- [pkg/gateway/config.go](pkg/gateway/config.go)
- [test/testdata/mcpregistry/server.remote.json](test/testdata/mcpregistry/server.remote.json)
- [test/testdata/mcpregistry/server.test.json](test/testdata/mcpregistry/server.test.json)
- [test/testdata/mcpregistry/server_cockroach.json](test/testdata/mcpregistry/server_cockroach.json)
- [test/testdata/mcpregistry/server_filesystem.json](test/testdata/mcpregistry/server_filesystem.json)

</details>



This page provides a comprehensive reference for all `docker mcp` commands, their options, and usage patterns. The Docker MCP Gateway exposes its functionality through a hierarchical command-line interface built on the Docker CLI plugin architecture.

For step-by-step tutorials and quick start examples, see [Getting Started](#2). For system architecture concepts, see [System Architecture](#1.1). For configuration file format specifications, see [Configuration Reference](#13).

## Plugin Architecture

The CLI is implemented as a Docker CLI plugin named `docker-mcp`, registered via the `plugin.PersistentPreRunE` hook from `github.com/docker/cli/cli-plugins/plugin` [cmd/docker-mcp/commands/root.go:9-51](). When installed, it appears as `docker mcp`. Two installation modes are supported:

1.  **Docker Desktop Integration**: Bundled as part of the MCP Toolkit, gated by `desktop.CheckFeatureIsEnabled(ctx, "enableDockerMCPToolkit", ...)` [cmd/docker-mcp/commands/root.go:85]().
2.  **Standalone Binary**: Manually installed to `~/.docker/cli-plugins/docker-mcp`.

The root command is constructed by `Root()` in [cmd/docker-mcp/commands/root.go:38-124](). Which subcommands are registered depends on the `features.Features` value passed in, specifically whether `features.IsProfilesFeatureEnabled()` returns true [cmd/docker-mcp/commands/root.go:101-118]().

Sources: [cmd/docker-mcp/commands/root.go:9-118]()

## Command Structure Overview

The `docker mcp` command family is registered in `Root()` at [cmd/docker-mcp/commands/root.go:38-124](). The precise set of available commands depends on whether the `profiles` feature flag is active.

### Command Hierarchy (Default / Profiles Disabled)

**Figure: `docker mcp` subcommand tree — default mode (profiles feature off)**

```mermaid
graph TD
    dockermcp["docker mcp\n(Root)"]

    gateway["gateway\ngatewayCommand()"]
    server["server\nserverCommand()"]
    catalog["catalog\ncatalogCommand()"]
    tools["tools\ntoolsCommand()"]
    client["client\nclientCommand()"]
    config["config\nconfigCommand()"]
    feature["feature\nfeatureCommand()"]
    secret["secret\nsecretCommand()"]
    version["version\nversionCommand()"]

    gatewayrun["gateway run"]

    serverls["server ls"]
    serverenable["server enable"]
    serverdisable["server disable"]
    serverinspect["server inspect"]

    catalogls["catalog ls"]
    catalogshow["catalog show"]
    catalogcreate["catalog create"]
    catalogimport["catalog import"]
    catalogexport["catalog export"]
    catalogfork["catalog fork"]
    catalogrm["catalog rm"]
    catalogupdate["catalog update"]

    toolsls["tools ls"]
    toolscount["tools count"]
    toolsinspect["tools inspect"]
    toolscall["tools call"]

    clientconnect["client connect"]
    clientdisconnect["client disconnect"]
    clientls["client ls"]

    configread["config read"]
    configwrite["config write"]
    configreset["config reset"]

    featureenable["feature enable"]
    featuredisable["feature disable"]
    featurels["feature ls"]

    dockermcp --> gateway
    dockermcp --> server
    dockermcp --> catalog
    dockermcp --> tools
    dockermcp --> client
    dockermcp --> config
    dockermcp --> feature
    dockermcp --> secret
    dockermcp --> version

    gateway --> gatewayrun

    server --> serverls
    server --> serverenable
    server --> serverdisable
    server --> serverinspect

    catalog --> catalogls
    catalog --> catalogshow
    catalog --> catalogcreate
    catalog --> catalogimport
    catalog --> catalogexport
    catalog --> catalogfork
    catalog --> catalogrm
    catalog --> catalogupdate

    tools --> toolsls
    tools --> toolscount
    tools --> toolsinspect
    tools --> toolscall

    client --> clientconnect
    client --> clientdisconnect
    client --> clientls

    config --> configread
    config --> configwrite
    config --> configreset

    feature --> featureenable
    feature --> featuredisable
    feature --> featurels
```

### Feature-Flag Conditional Command Registration

**Figure: Commands registered by `Root()` depending on `features.IsProfilesFeatureEnabled()`**

```mermaid
graph TD
    root["Root()\ncmd/docker-mcp/commands/root.go"]

    always["Always registered"]
    alwayscmds["gatewayCommand()\nserverCommand()\ntoolsCommand()\nclientCommand()\nfeatureCommand()\nsecretCommand()\nversionCommand()\noauthCommand()\nregistryCommand()"]

    profilesoff["profiles feature OFF"]
    profilesoffcmds["catalogCommand()\nconfigCommand()"]

    profileson["profiles feature ON"]
    profilesoncmds["workingSetCommand() → docker mcp profile\ncatalogNextCommand() → docker mcp catalog-next\nobsoleteCommand(\"config\", ...)"]

    root --> always
    always --> alwayscmds

    root --> profilesoff
    profilesoff --> profilesoffcmds

    root --> profileson
    profileson --> profilesoncmds
```

Sources: [cmd/docker-mcp/commands/root.go:38-124](), [docs/generator/reference/docker_mcp.yaml](), [docs/generator/reference/docker_mcp_gateway_run.yaml]()

## Command Groups Overview

Each command group serves a specific purpose within the MCP Gateway ecosystem. The `config` command group is only available when the `profiles` feature is **disabled**; when profiles are enabled, `docker mcp config` is replaced by `docker mcp profile config` [cmd/docker-mcp/commands/root.go:101-109]().

| Command Group | Registered by | Purpose | Details |
| :--- | :--- | :--- | :--- |
| `docker mcp gateway` | `gatewayCommand()` | Start and configure the MCP Gateway runtime | [Gateway Commands](#12.1) |
| `docker mcp server` | `serverCommand()` | Enable, disable, and inspect MCP servers | [Server Commands](#12.2) |
| `docker mcp profile` | `workingSetCommand()` | Create and manage working sets of servers | [Profile Commands](#12.3) |
| `docker mcp catalog` | `catalogCommand()` | Manage server catalogs (Legacy/Modern) | [Catalog Commands](#12.4) |
| `docker mcp tools` | `toolsCommand()` | List, inspect, and call MCP tools | [Tools Commands](#12.5) |
| `docker mcp client` | `clientCommand()` | Configure AI client connections | [Client Commands](#12.6) |
| `docker mcp config` | `configCommand()` | Read/write configuration (Legacy mode) | [Configuration Commands](#12.7) |
| `docker mcp feature` | `featureCommand()` | Manage experimental features | [Feature Commands](#12.8) |
| `docker mcp oauth` | `oauthCommand()` | Revoke and manage OAuth authorizations | [OAuth Commands](#12.9) |
| `docker mcp secret` | `secretCommand()` | Manage secrets in the OS keychain | [Secret Commands](#12.10) |

Sources: [cmd/docker-mcp/commands/root.go:101-118](), [docs/generator/reference/mcp.md:8-18]()

## Common Usage Patterns

### Catalog Management
Users can import catalogs from URLs or files. When the `--mcp-registry` flag is used, specific servers can be imported from an MCP registry into an existing catalog [cmd/docker-mcp/commands/catalog.go:38-73]().

```bash
# Import from URL
docker mcp catalog import https://example.com/my-catalog.yaml

# Import server from MCP registry into existing catalog
docker mcp catalog import my-catalog --mcp-registry https://registry.example.com/server
```

### Gateway Execution
The `gateway run` command is the primary entry point for starting the service. It supports numerous flags for overriding defaults, such as memory limits, CPU allocation, and security settings [docs/generator/reference/mcp_gateway_run.md:8-38]().

```bash
# Start gateway with specific memory and logging
docker mcp gateway run --memory 4Gb --log-calls --verbose
```

Sources: [cmd/docker-mcp/commands/catalog.go:38-73](), [docs/generator/reference/mcp_gateway_run.md:8-38]()

## Global Options and Environment Variables

### Global Flags
Standard Docker CLI flags apply to the `mcp` plugin [docs/generator/reference/docker_mcp.yaml:31-42]().

| Flag | Description |
| :--- | :--- |
| `--help`, `-h` | Display command help |
| `-v`, `--version` | Print version information and quit |

### Key Environment Variables
| Variable | Purpose |
| :--- | :--- |
| `DOCKER_MCP_IN_CONTAINER` | Skips Desktop checks and triggers container-specific logic [cmd/docker-mcp/commands/root.go:67]() |
| `DOCKER_MCP_SHOW_HIDDEN` | Reveals hidden development commands like `oauth` and `registry` [cmd/docker-mcp/commands/root.go:120]() |

Sources: [cmd/docker-mcp/commands/root.go:67-122](), [docs/generator/reference/docker_mcp.yaml:31-42]()

## Technical Specifications

### Default Values Summary
The Gateway runtime uses the following defaults if not specified via CLI flags [docs/generator/reference/docker_mcp_gateway_run.yaml:8-240]():

*   **CPUs**: `1`
*   **Memory**: `2Gb`
*   **Transport**: `stdio`
*   **Block Secrets**: `true`
*   **Watch for Changes**: `true`
*   **Log Calls**: `true`

### File Path Conventions
Configuration and catalogs are resolved relative to `~/.docker/mcp/` by default [docs/generator/reference/docker_mcp_gateway_run.yaml:72-82]().

*   **Catalogs**: `~/.docker/mcp/catalogs/`
*   **Config**: `~/.docker/mcp/config.yaml`
*   **Registry**: `~/.docker/mcp/registry.yaml`

Sources: [docs/generator/reference/docker_mcp_gateway_run.yaml:8-240]()

---

# Page: Gateway Commands

# Gateway Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/generator/reference/docker_mcp.yaml](docs/generator/reference/docker_mcp.yaml)
- [docs/generator/reference/docker_mcp_catalog_import.yaml](docs/generator/reference/docker_mcp_catalog_import.yaml)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/docker_mcp_gateway_run.yaml](docs/generator/reference/docker_mcp_gateway_run.yaml)
- [docs/generator/reference/mcp.md](docs/generator/reference/mcp.md)
- [docs/generator/reference/mcp_catalog_import.md](docs/generator/reference/mcp_catalog_import.md)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [docs/generator/reference/mcp_gateway_run.md](docs/generator/reference/mcp_gateway_run.md)
- [docs/generator/reference/mcp_import.md](docs/generator/reference/mcp_import.md)
- [pkg/gateway/config.go](pkg/gateway/config.go)

</details>



The Gateway Commands reference documents the `docker mcp gateway` command group, which controls the MCP Gateway runtime. The gateway is the core component that manages connections between AI clients and MCP servers. This page covers the `docker mcp gateway run` command and all its configuration flags.

For information about how the gateway runtime operates internally, see [Gateway System](#3-gateway-system). For feature flag management commands, see [Feature Commands](#12-8).

## Command Structure

The gateway command group provides a single primary command:

```bash
docker mcp gateway run [flags]
```

This command starts the MCP Gateway server, which:
- Loads configuration from profiles or legacy configuration files [cmd/docker-mcp/commands/gateway.go:71-88]()
- Establishes connections to MCP servers (containerized, remote, or static) [pkg/gateway/config.go:17-42]()
- Exposes the MCP protocol interface to AI clients [pkg/gateway/config.go:18-19]()
- Manages server lifecycle and tool routing [cmd/docker-mcp/commands/gateway.go:183]()

**Command Hierarchy**

```mermaid
graph TD
    root["docker mcp"]
    gateway["gateway"]
    run["run"]
    
    root --> gateway
    gateway --> run
    
    run --> flags["[flags]"]
    
    flags --> mode["Mode Selection"]
    flags --> servers["Server Selection"]
    flags --> config["Configuration Sources"]
    flags --> network["Network & Transport"]
    flags --> security["Security & Isolation"]
    flags --> resources["Resource Allocation"]
    flags --> behavior["Behavior Control"]
    flags --> debug["Debugging & Logging"]
```

Sources: [cmd/docker-mcp/commands/gateway.go:19-227](), [docs/generator/reference/docker_mcp.yaml:1-30]()

## Mode Selection

The gateway operates in two mutually exclusive modes based on the `profiles` feature flag:

### Profiles Mode

When the `profiles` feature is enabled (default in Docker Desktop environments):

```bash
docker mcp gateway run --profile <profile-id>
```

- Uses database-backed profile configuration [cmd/docker-mcp/commands/gateway.go:106]()
- Loads servers, catalogs, and settings from the specified profile [pkg/gateway/config.go:7]()
- Defaults to `--profile default` if no profile is specified [cmd/docker-mcp/commands/gateway.go:86-87]()
- Cannot be combined with legacy mode flags [cmd/docker-mcp/commands/gateway.go:78-80]()

### Legacy Mode

When the `profiles` feature is disabled or when using legacy flags:

```bash
docker mcp gateway run --servers server1,server2 --catalog catalog.yaml
```

- Uses file-based configuration (`registry.yaml`, `config.yaml`, `catalog.yaml`) [cmd/docker-mcp/commands/gateway.go:49-60]()
- Requires explicit specification of servers and configuration paths [cmd/docker-mcp/commands/gateway.go:187-205]()
- Automatically entered if any legacy flags are provided even if the `profiles` feature is enabled [cmd/docker-mcp/commands/gateway.go:71-82]()

**Mode Selection Logic**

```mermaid
graph TB
    start["Gateway Run Start"]
    checkProfiles{"IsProfilesFeatureEnabled()"}
    checkLegacyFlags{"Legacy flags<br/>provided?"}
    checkProfile{"--profile<br/>specified?"}
    
    useProfile["Use Profile Mode<br/>Load from profile ID"]
    useDefault["Use Default Profile<br/>profile='default'"]
    useLegacy["Use Legacy Mode<br/>Load from files"]
    
    start --> checkProfiles
    checkProfiles -->|Yes| checkLegacyFlags
    checkProfiles -->|No| useLegacy
    
    checkLegacyFlags -->|Yes| useLegacy
    checkLegacyFlags -->|No| checkProfile
    
    checkProfile -->|Yes| useProfile
    checkProfile -->|No| useDefault
```

**Legacy Flags** (incompatible with `--profile`):
- `--servers`, `--enable-all-servers`
- `--catalog`, `--additional-catalog`
- `--registry`, `--additional-registry`
- `--config`, `--additional-config`
- `--tools-config`, `--additional-tools-config`
- `--secrets` (unless using `docker-desktop` or `docker-desktop:` prefix)
- `--oci-ref`
- `--mcp-registry`

Sources: [cmd/docker-mcp/commands/gateway.go:71-88](), [cmd/docker-mcp/commands/gateway.go:106](), [pkg/gateway/config.go:41]()

## Flag Reference

### Mode Selection Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--profile` | string | `""` (or `"default"`) | Profile ID to use for configuration. Only available when `profiles` feature is enabled. Mutually exclusive with legacy flags. |

Sources: [cmd/docker-mcp/commands/gateway.go:188-190]()

### Server Selection Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--servers` | []string | `nil` | Names of servers to enable. Overrides `--registry` flag. When specified, disables `dynamic-tools` feature. |
| `--enable-all-servers` | bool | `false` | Enable all servers found in catalogs. Cannot be used with `--servers`. |
| `--tools` | []string | `nil` | List of specific tools to enable. Filters available tools to specified names. |

Sources: [cmd/docker-mcp/commands/gateway.go:187](), [cmd/docker-mcp/commands/gateway.go:191](), [cmd/docker-mcp/commands/gateway.go:201](), [cmd/docker-mcp/commands/gateway.go:171-181]()

### Configuration Source Flags

These flags specify where to load configuration data in legacy mode:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--catalog` | []string | `["docker-mcp.yaml"]` | Paths to catalog files. Can be absolute, relative, or catalog names. |
| `--additional-catalog` | []string | `nil` | Additional catalog paths to append after default catalogs. |
| `--registry` | []string | `["registry.yaml"]` | Paths to registry files that list enabled servers. |
| `--additional-registry` | []string | `nil` | Additional registry paths to merge with default. |
| `--config` | []string | `["config.yaml"]` | Paths to config files containing server configuration values. |
| `--additional-config` | []string | `nil` | Additional config paths to merge with default. |
| `--tools-config` | []string | `["tools.yaml"]` | Paths to tools configuration files (allowlists). |
| `--additional-tools-config` | []string | `nil` | Additional tools config paths to merge with default. |
| `--secrets` | string | `"docker-desktop"` | Colon-separated paths to search for secrets (Desktop API or .env). |
| `--oci-ref` | []string | `nil` | OCI image references to use as configuration sources. |
| `--mcp-registry` | []string | `nil` | MCP Community Registry URLs to fetch servers from. |

Sources: [cmd/docker-mcp/commands/gateway.go:192-205](), [docs/generator/reference/mcp_gateway_run.md:8-38]()

### Network and Transport Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--transport` | string | `"stdio"` | Transport mechanism: `stdio`, `sse`, or `streaming`. |
| `--port` | int | `0` (stdio) / `8811` | TCP port to listen on. Invalid with `stdio`. |

Sources: [cmd/docker-mcp/commands/gateway.go:206](), [cmd/docker-mcp/commands/gateway.go:205](), [cmd/docker-mcp/commands/gateway.go:117-123]()

### Security and Isolation Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--block-secrets` | bool | `true` | Block secrets from being sent to or received from tools. |
| `--block-network` | bool | `false` | Block tools from accessing forbidden network resources. |
| `--verify-signatures` | bool | `false` | Verify signatures of server container images before execution. |
| `--interceptor` | []string | `nil` | List of interceptors in format `when:type:path`. |

Sources: [cmd/docker-mcp/commands/gateway.go:208-210](), [cmd/docker-mcp/commands/gateway.go:202]()

### Resource Allocation Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--cpus` | int | `1` | Number of CPUs allocated to each MCP server container. |
| `--memory` | string | `"2Gb"` | Memory allocated to each MCP server container. |

Sources: [cmd/docker-mcp/commands/gateway.go:216-217]()

### Behavior Control Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--watch` | bool | `true` (Host) | Watch for configuration changes and dynamically reload. |
| `--static` | bool | `false` | Enable static mode with pre-started servers. Disables `--watch`. |
| `--long-lived` | bool | `false` | Keep containers running until gateway stops (for stateful servers). |
| `--dry-run` | bool | `false` | Start gateway but do not listen for connections. |

Sources: [cmd/docker-mcp/commands/gateway.go:215](), [cmd/docker-mcp/commands/gateway.go:218](), [cmd/docker-mcp/commands/gateway.go:213](), [cmd/docker-mcp/commands/gateway.go:211]()

## Feature Flag Integration

The gateway automatically detects and applies several experimental feature flags from the Docker configuration file (`~/.docker/config.json`).

**Feature Flag Association**

```mermaid
graph TD
    subgraph "CLI Entity Space"
        CLI["docker mcp feature enable"]
        Config["~/.docker/config.json"]
    end

    subgraph "Code Entity Space"
        GW_CFG["gateway.Config struct"]
        FEAT_PKG["pkg/features/features.go"]
        GW_CMD["cmd/docker-mcp/commands/gateway.go"]
    end

    CLI -->|Saves to| Config
    Config -->|Read by| GW_CMD
    GW_CMD -->|Populates| GW_CFG
    GW_CMD -->|Checks via| FEAT_PKG

    GW_CFG -.->|"OAuthInterceptorEnabled"| OAuth["pkg/gateway/config.go:35"]
    GW_CFG -.->|"McpOAuthDcrEnabled"| DCR["pkg/gateway/config.go:36"]
    GW_CFG -.->|"DynamicTools"| Dyn["pkg/gateway/config.go:37"]
    GW_CFG -.->|"ToolNamePrefix"| Prefix["pkg/gateway/config.go:38"]
    GW_CFG -.->|"UseProfiles"| Prof["pkg/gateway/config.go:41"]
```

| Feature Flag | Default | Description |
|--------------|---------|-------------|
| `oauth-interceptor` | disabled | Automatically intercepts 401 errors for OAuth flows. [cmd/docker-mcp/commands/feature.go:72-76]() |
| `mcp-oauth-dcr` | enabled | Enables Dynamic Client Registration for OAuth. [cmd/docker-mcp/commands/feature.go:77-82]() |
| `dynamic-tools` | enabled | Enables `mcp-find`, `mcp-add`, `mcp-remove` internal tools. [cmd/docker-mcp/commands/feature.go:83-89]() |
| `tool-name-prefix` | disabled | Prefixes tool names with server names (e.g., `github:search`). [cmd/docker-mcp/commands/feature.go:95-102]() |
| `profiles` | enabled (Desktop) | Enables the `docker mcp profile` command group. [cmd/docker-mcp/commands/feature.go:90-94]() |

Sources: [cmd/docker-mcp/commands/gateway.go:90-107](), [cmd/docker-mcp/commands/feature.go:34-107](), [pkg/gateway/config.go:35-42]()

## Environment-Specific Defaults

The gateway uses different default values based on the `DOCKER_MCP_IN_CONTAINER` environment variable.

| Setting | On-Host Default | In-Container Default |
|---------|----------------|---------------------|
| `SecretsPath` | `"docker-desktop"` | `"docker-desktop:/run/secrets/mcp_secret:/.env"` |
| `Transport` | `"stdio"` | `"stdio"` |
| `LogCalls` | `true` | `true` |
| `Watch` | `true` | `false` |
| `Verbose` | `false` | `true` |

Sources: [cmd/docker-mcp/commands/gateway.go:33-60]()

## Implementation Details

The `gatewayCommand` function in `cmd/docker-mcp/commands/gateway.go` constructs the Cobra command and defines the `RunE` logic.

### Catalog Resolution Flow
The gateway resolves catalog paths through a specific precedence logic:
1. It converts known catalog names to paths using `convertCatalogNamesToPaths`. [cmd/docker-mcp/commands/gateway.go:126]()
2. It fetches configured catalog paths via `getConfiguredCatalogPaths`. [cmd/docker-mcp/commands/gateway.go:131]()
3. It builds a unique list maintaining precedence via `buildUniqueCatalogPaths`. [cmd/docker-mcp/commands/gateway.go:133]()

### Dynamic Tools Disabling
The gateway contains logic to automatically disable the `dynamic-tools` feature if a user explicitly provides a manual set of servers via the `--servers` flag. This prevents conflicts between manual configuration and the automated management tools.

Sources: [cmd/docker-mcp/commands/gateway.go:171-181](), [cmd/docker-mcp/commands/gateway_test.go:65-118]()

---

# Page: Server Commands

# Server Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/catalog/models.go](cmd/docker-mcp/catalog/models.go)
- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/inspect.go](cmd/docker-mcp/server/inspect.go)
- [cmd/docker-mcp/server/inspect_test.go](cmd/docker-mcp/server/inspect_test.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_client_manual-instructions.yaml](docs/generator/reference/docker_mcp_client_manual-instructions.yaml)
- [docs/generator/reference/docker_mcp_oauth_authorize.yaml](docs/generator/reference/docker_mcp_oauth_authorize.yaml)
- [docs/generator/reference/docker_mcp_oauth_revoke.yaml](docs/generator/reference/docker_mcp_oauth_revoke.yaml)
- [docs/generator/reference/docker_mcp_policy_set.yaml](docs/generator/reference/docker_mcp_policy_set.yaml)
- [docs/generator/reference/docker_mcp_server.yaml](docs/generator/reference/docker_mcp_server.yaml)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/docker_mcp_server_list.yaml](docs/generator/reference/docker_mcp_server_list.yaml)
- [docs/generator/reference/mcp_server.md](docs/generator/reference/mcp_server.md)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)
- [docs/generator/reference/mcp_server_list.md](docs/generator/reference/mcp_server_list.md)
- [test/testdata/proxy/compose.yaml](test/testdata/proxy/compose.yaml)
- [test/testdata/proxy/squid.conf](test/testdata/proxy/squid.conf)

</details>



This page is the CLI reference for the `docker mcp server` command group. It covers enabling, disabling, listing, inspecting, and resetting MCP servers. These commands primarily manage the "legacy" global configuration mode where enabled servers are tracked in `registry.yaml`.

---

## Overview

The `docker mcp server` command group manages which MCP servers are active in the global `registry.yaml` configuration and provides status information regarding their requirements (Secrets, OAuth, Config).

> **Feature flag note:** When the `profiles` feature flag is enabled, most subcommands in this group are replaced with obsolete stubs that redirect users to the `docker mcp profile server` command group. [cmd/docker-mcp/commands/server.go:28-33]()

### Subcommands

| Subcommand | Aliases | Description |
|---|---|---|
| `ls` | `list` | List enabled servers and their configuration status | [cmd/docker-mcp/commands/server.go:37-40]() |
| `enable` | `add` | Enable one or more servers from the catalog | [cmd/docker-mcp/commands/server.go:140-143]() |
| `disable` | `remove`, `rm` | Disable one or more servers | [cmd/docker-mcp/commands/server.go:151-154]() |
| `inspect` | — | Show detailed JSON info for a server or OCI artifact | [cmd/docker-mcp/commands/server.go:162-164]() |
| `reset` | — | Disable all servers by clearing the registry | [cmd/docker-mcp/commands/server.go:192-194]() |

Sources: [cmd/docker-mcp/commands/server.go:22-200](), [docs/generator/reference/docker_mcp_server.yaml:1-19]()

---

## Command Dispatch and Implementation

The following diagram maps the CLI commands to their internal Go implementations and data sources.

**Diagram: `docker mcp server` Logic Flow**

```mermaid
flowchart TD
    subgraph CLI["CLI Layer (cmd/docker-mcp/commands/server.go)"]
        cmd_ls["ls / list"]
        cmd_en["enable / add"]
        cmd_dis["disable / rm"]
        cmd_ins["inspect"]
    end

    subgraph IMPL["Implementation Layer (cmd/docker-mcp/server/)"]
        fn_list["List()"]
        fn_enable["Enable()"]
        fn_disable["Disable()"]
        fn_inspect["Inspect()"]
        fn_update["update()"]
    end

    subgraph DATA["Data & Config (pkg/config/)"]
        reg_yaml[("registry.yaml")]
        cfg_yaml[("config.yaml")]
        cat_pkg["catalog.Get()"]
    end

    cmd_ls --> fn_list
    cmd_en --> fn_enable
    cmd_dis --> fn_disable
    cmd_ins --> fn_inspect

    fn_enable --> fn_update
    fn_disable --> fn_update

    fn_list --> cat_pkg
    fn_list --> loadReg["loadRegistryWithConfig()"]
    loadReg --> reg_yaml
    loadReg --> cfg_yaml

    fn_update --> reg_yaml
    fn_update --> cat_pkg
```

Sources: [cmd/docker-mcp/commands/server.go:22-199](), [cmd/docker-mcp/server/ls.go:36-40](), [cmd/docker-mcp/server/enable.go:18-26](), [cmd/docker-mcp/server/registry_config.go:14-16]()

---

## Listing Servers (`ls`)

The `ls` command displays the current state of all servers defined in `registry.yaml`. It performs a join between the registry, the user's `config.yaml`, the current catalog, and the Desktop OAuth/Secrets state to determine readiness. [cmd/docker-mcp/server/ls.go:36-181]()

### Configuration Status Calculation

The `CONFIG`, `SECRETS`, and `OAUTH` columns use a `ConfigStatus` enum to indicate readiness. [cmd/docker-mcp/server/ls.go:17-24]()

| Status | Code Symbol | UI Display | Meaning |
|---|---|---|---|
| None | `ConfigStatusNone` | `-` | No configuration required by the server. |
| Required | `ConfigStatusRequired` | `▲ required` | Config is needed but none is provided. |
| Partial | `ConfigStatusPartial` | `◐ partial` | Some required fields are missing. |
| Done | `ConfigStatusDone` | `✓ done` | All requirements met. |

Sources: [cmd/docker-mcp/server/ls.go:183-197](), [cmd/docker-mcp/server/registry_config.go:147-191]()

### Implementation Detail: `loadRegistryWithConfig`
This function is critical for maintaining the "Single Source of Truth." While `registry.yaml` lists enabled servers, the actual configuration values are pulled exclusively from `config.yaml`. Any config values inside `registry.yaml` are explicitly ignored. [cmd/docker-mcp/server/registry_config.go:12-52]()

---

## Enabling and Disabling Servers

The `enable` and `disable` commands both wrap the internal `update` function. [cmd/docker-mcp/server/enable.go:18-24]()

### The `update` Workflow
1. **Read Registry**: Loads the current `registry.yaml`. [cmd/docker-mcp/server/enable.go:28-31]()
2. **Catalog Sync**: Fetches the catalog and prunes any servers from the registry that no longer exist in the catalog. [cmd/docker-mcp/server/enable.go:38-54]()
3. **Process Additions**: For each new server, it verifies existence in the catalog. [cmd/docker-mcp/server/enable.go:57-95]()
4. **OAuth Registration**: If the `mcp-oauth-dcr` feature is enabled and the server provides OAuth metadata, the system attempts to register the provider for "Lazy Setup" in Docker Desktop. [cmd/docker-mcp/server/enable.go:63-76]()
5. **Persist**: Encodes the updated registry back to YAML and writes it to disk. [cmd/docker-mcp/server/enable.go:102-112]()

Sources: [cmd/docker-mcp/server/enable.go:26-131]()

---

## Inspecting Servers

The `inspect` command provides a deep look into a server's capabilities (Tools) and documentation (Readme). [cmd/docker-mcp/server/inspect.go:51-214]()

### Dual-Mode Inspection
The CLI intelligently switches between local catalog inspection and remote OCI artifact inspection:
- **OCI Mode**: Triggered if the argument contains `/` and either `:` or `@`. It uses `oci.InspectArtifact` to pull metadata from a registry. [cmd/docker-mcp/commands/server.go:170-173]()
- **Catalog Mode**: Uses `server.Inspect` to fetch tool definitions and READMEs from the URLs defined in the local catalog. [cmd/docker-mcp/server/inspect.go:51-65]()

**Diagram: Inspection Data Retrieval**

```mermaid
sequenceDiagram
    participant CLI as "docker mcp server inspect"
    participant Srv as "server.Inspect()"
    participant Cat as "catalog.ReadCatalogFile()"
    participant HTTP as "Remote URLs (Tools/Readme)"
    participant Pol as "policy.Client"

    CLI->>Srv: Request server info
    Srv->>Cat: Lookup server metadata
    par Fetch Tools
        Srv->>HTTP: GET server.ToolsURL
    and Fetch Readme
        Srv->>HTTP: GET server.ReadmeURL
    end
    Srv->>Pol: EvaluateBatch(ActionLoad, ActionInvoke)
    Srv-->>CLI: Return Info{} (JSON)
```

Sources: [cmd/docker-mcp/server/inspect.go:51-214](), [cmd/docker-mcp/commands/server.go:161-189]()

---

## Resetting the Registry

The `reset` command is a destructive operation that disables all servers by passing `nil` to the registry writer, effectively clearing the `registry.yaml` file. [cmd/docker-mcp/commands/server.go:192-198]()

Sources: [cmd/docker-mcp/commands/server.go:196-196]()

---

# Page: Profile Commands

# Profile Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



This page documents the `docker mcp profile` CLI command group for managing profiles (also known as WorkingSets). Profiles group multiple MCP servers together as a single configuration unit. For conceptual information about profiles and their relationship to catalogs, see [Profile and Working Set Management](#4). For catalog management commands, see [Catalog Commands](#12.4).

## Command Structure

The profile command group is organized hierarchically with several subcommands for different operations. The CLI implementation is primarily located in `cmd/docker-mcp/commands/workingset.go`.

**Command Tree and Implementation Mapping**

```mermaid
graph TD
    profile["docker mcp profile"]
    
    profile --> create["create"]
    profile --> list["list/ls"]
    profile --> show["show"]
    profile --> remove["remove/rm"]
    profile --> config["config"]
    profile --> tools["tools"]
    profile --> server["server"]
    profile --> export["export"]
    profile --> import["import"]
    profile --> push["push"]
    profile --> pull["pull"]
    
    server --> server_ls["ls/list"]
    server --> server_add["add"]
    server --> server_remove["remove/rm"]
    
    create -.calls.-> workingset.Create
    list -.calls.-> workingset.List
    show -.calls.-> workingset.Show
    remove -.calls.-> workingset.Remove
    config -.calls.-> workingset.UpdateConfig
    tools -.calls.-> workingset.UpdateTools
    server_ls -.calls.-> workingset.ListServers
    server_add -.calls.-> workingset.AddServers
    server_remove -.calls.-> workingset.RemoveServers
```

Sources: [cmd/docker-mcp/commands/workingset.go:19-40](), [pkg/workingset/workingset.go:1-28]()

## Core Profile Commands

### create

Creates a new profile from server references or templates. It initializes a `WorkingSet` struct and persists it to the database via `dao.CreateWorkingSet`.

**Command Definition**: `createWorkingSetCommand` [cmd/docker-mcp/commands/workingset.go:131-228]()

**Usage**:
```bash
docker mcp profile create [--name <name>] [--id <id>] [--server <ref> ...] 
                         [--from-template <template-id>] [--connect <client> ...]
```

**Flags**:
- `--name`: Human-readable profile name (required unless using `--from-template`).
- `--id`: Profile identifier (defaults to slugified name if not provided).
- `--server`: Server reference URI (repeatable).
- `--from-template`: Create from starter template (mutually exclusive with `--server`).
- `--connect`: MCP clients to connect upon creation (repeatable).

**Server Reference Schemes**:
- `docker://image:tag` - OCI image reference.
- `catalog://ref/server1+server2` - Catalog reference with server names.
- `https://registry.url/...` - MCP Registry reference.
- `file://./path.yaml` - Local file reference.

**Creation Logic Flow**:

```mermaid
graph TB
    subgraph "CLI Space"
        cmd["createWorkingSetCommand"]
        opts["opts struct"]
    end

    subgraph "Code Entity Space"
        wsCreate["workingset.Create"]
        resolver["workingset.ResolveServersFromString"]
        dao["db.DAO.CreateWorkingSet"]
    end

    cmd -->|populate| opts
    opts --> wsCreate
    wsCreate --> resolver
    wsCreate --> dao
```

Sources: [cmd/docker-mcp/commands/workingset.go:131-228](), [pkg/workingset/workingset.go:100-143]()

### list / ls

Lists all profiles in the system. It retrieves all `WorkingSet` entries from the database and displays them according to the requested format.

**Command Definition**: `listWorkingSetsCommand` [cmd/docker-mcp/commands/workingset.go:230-255]()

**Implementation**: Calls `workingset.List` which utilizes `dao.ListWorkingSets` [pkg/db/workingset.go:159-168]().

### show

Displays detailed information about a specific profile including servers, configuration, tools, and policy status.

**Command Definition**: `showWorkingSetCommand` [cmd/docker-mcp/commands/workingset.go:257-284]()

**Flags**:
- `--format`: Output format - `human` (default), `json`, or `yaml` [cmd/docker-mcp/commands/workingset.go:278]().
- `--yq`: Apply yq expression to filter output [cmd/docker-mcp/commands/workingset.go:281]().

**Implementation**: Calls `workingset.Show` [pkg/workingset/show_test.go:39](). It converts the database model using `NewFromDb` [pkg/workingset/workingset.go:100-143]() before rendering.

### remove / rm

Removes a profile from the system.

**Command Definition**: `removeWorkingSetCommand` [cmd/docker-mcp/commands/workingset.go:348-366]()

**Implementation**: Calls `workingset.Remove` which executes `dao.RemoveWorkingSet` [pkg/db/workingset.go:118-126]().

## Server Management Subcommands

### server ls / list

Lists all servers across profiles with optional filtering.

**Command Definition**: `listServersCommand` [cmd/docker-mcp/commands/workingset.go:368-417]()

**Filtering Logic**: The implementation performs case-insensitive substring matching on server names and can filter by profile ID using `dao.SearchWorkingSets` [pkg/db/workingset.go:170-191]().

### server add

Adds MCP servers to an existing profile. Supports **upsert** behavior—if a server with the same name already exists (detected via the server snapshot), it is replaced [pkg/workingset/server.go:70-83]().

**Implementation Details**:
- **Default Secrets**: Newly added servers are assigned the profile's `default` secret configuration if it exists [pkg/workingset/server.go:40-58]().
- **OAuth Registration**: Automatically calls `RegisterOAuthProvidersForServers` for any newly added servers [pkg/workingset/server.go:60]().

Sources: [cmd/docker-mcp/commands/workingset.go:432-472](), [pkg/workingset/server.go:25-101]()

### server remove / rm

Removes one or more servers from a profile by server name.

**DCR Cleanup**: When a server is removed, the system triggers `CleanupOrphanedDCREntries` [pkg/workingset/server.go:152](). This function ensures that OAuth Dynamic Client Registration (DCR) entries are deleted only if the server is no longer used in any other profile and the user is not currently authorized [pkg/workingset/server.go:172-213]().

**Cleanup Flow**:

```mermaid
graph TB
    subgraph "Function: RemoveServers"
        filter["Filter servers by name"]
        update["dao.UpdateWorkingSet"]
        cleanupCall["cleanupDCREntriesFunc"]
    end

    subgraph "Function: doCleanupOrphanedDCREntries"
        listSets["dao.ListWorkingSets"]
        checkUsage["Check if server name exists in any profile"]
        checkAuth["client.GetOAuthApp.Authorized"]
        deleteDCR["client.DeleteDCRClient"]
    end

    filter --> update
    update --> cleanupCall
    cleanupCall --> listSets
    listSets --> checkUsage
    checkUsage -->|Not In Use| checkAuth
    checkAuth -->|Not Authorized| deleteDCR
```

Sources: [pkg/workingset/server.go:103-155](), [pkg/workingset/server.go:179-213]()

## Configuration Management

### config

Manages configuration values for servers within a profile. Configuration is stored as a `map[string]any` in the `Server` struct [pkg/workingset/workingset.go:54]().

**Command Definition**: `configWorkingSetCommand` [cmd/docker-mcp/commands/workingset.go:42-75]()

**Key Features**:
- **Dot Notation**: Targets specific servers using `<server-name>.<config-key>`.
- **Type Parsing**: Values are parsed as JSON when possible, allowing for booleans, numbers, arrays, and objects to be stored correctly rather than just strings [cmd/docker-mcp/commands/workingset.go:68]().

Sources: [cmd/docker-mcp/commands/workingset.go:42-75](), [pkg/workingset/workingset.go:145-186]()

## Tool Management

### tools

Manages tool allowlists for servers in a profile. This controls which tools from an MCP server are exposed to the AI client.

**Command Definition**: `toolsWorkingSetCommand` [cmd/docker-mcp/commands/workingset.go:77-129]()

**Logic**:
- **Enable/Disable**: Modifies the `Tools` slice (type `ToolList`) for a specific server [pkg/workingset/workingset.go:92]().
- **Enable All**: Setting `Tools` to `nil` (represented as `null` in JSON/YAML) indicates that all tools for that server are enabled [pkg/workingset/workingset.go:94-98]().
- **Disable All**: Setting `Tools` to an empty slice `[]string{}` disables all tools [pkg/workingset/tools_test.go:91-105]().

Sources: [cmd/docker-mcp/commands/workingset.go:77-129](), [pkg/workingset/workingset.go:92-98]()

## Data Persistence and Models

Profiles are persisted in the `working_set` table. The `db.WorkingSet` struct handles the translation between the application logic and the database schema.

**Data Flow: Database to Application**

| Database Entity (`db.WorkingSet`) | Application Entity (`workingset.WorkingSet`) | Logic |
| :--- | :--- | :--- |
| `ID` | `ID` | Direct copy |
| `Servers` (`ServerList`) | `Servers` (`[]Server`) | Iterative conversion via `NewFromDb` |
| `Secrets` (`SecretMap`) | `Secrets` (`map[string]Secret`) | Iterative conversion |

Sources: [pkg/db/workingset.go:26-31](), [pkg/workingset/workingset.go:100-143]()

**Server Types** [pkg/workingset/workingset.go:45-49]():
- `registry`: Sourced from an MCP registry URL.
- `image`: Sourced from a Docker image.
- `remote`: Sourced from a remote SSE/HTTP endpoint.

Sources: [pkg/workingset/workingset.go:32-75]()

---

# Page: Catalog Commands

# Catalog Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/catalog/add.go](cmd/docker-mcp/catalog/add.go)
- [cmd/docker-mcp/catalog/catalog.go](cmd/docker-mcp/catalog/catalog.go)
- [cmd/docker-mcp/catalog/config.go](cmd/docker-mcp/catalog/config.go)
- [cmd/docker-mcp/catalog/create.go](cmd/docker-mcp/catalog/create.go)
- [cmd/docker-mcp/catalog/fork.go](cmd/docker-mcp/catalog/fork.go)
- [cmd/docker-mcp/catalog/import.go](cmd/docker-mcp/catalog/import.go)
- [cmd/docker-mcp/catalog/init.go](cmd/docker-mcp/catalog/init.go)
- [cmd/docker-mcp/catalog/ls.go](cmd/docker-mcp/catalog/ls.go)
- [cmd/docker-mcp/catalog/reset.go](cmd/docker-mcp/catalog/reset.go)
- [cmd/docker-mcp/catalog/reset_test.go](cmd/docker-mcp/catalog/reset_test.go)
- [cmd/docker-mcp/catalog/rm.go](cmd/docker-mcp/catalog/rm.go)
- [cmd/docker-mcp/catalog/show.go](cmd/docker-mcp/catalog/show.go)
- [cmd/docker-mcp/catalog/update.go](cmd/docker-mcp/catalog/update.go)
- [cmd/docker-mcp/hints/hints.go](cmd/docker-mcp/hints/hints.go)
- [cmd/docker-mcp/tools/call.go](cmd/docker-mcp/tools/call.go)
- [cmd/docker-mcp/tools/list.go](cmd/docker-mcp/tools/list.go)
- [cmd/docker-mcp/tools/start.go](cmd/docker-mcp/tools/start.go)
- [docs/generator/reference/docker_mcp_catalog.yaml](docs/generator/reference/docker_mcp_catalog.yaml)
- [docs/generator/reference/docker_mcp_catalog_add.yaml](docs/generator/reference/docker_mcp_catalog_add.yaml)
- [docs/generator/reference/docker_mcp_catalog_create.yaml](docs/generator/reference/docker_mcp_catalog_create.yaml)
- [docs/generator/reference/docker_mcp_catalog_fork.yaml](docs/generator/reference/docker_mcp_catalog_fork.yaml)
- [docs/generator/reference/docker_mcp_catalog_init.yaml](docs/generator/reference/docker_mcp_catalog_init.yaml)
- [docs/generator/reference/docker_mcp_catalog_reset.yaml](docs/generator/reference/docker_mcp_catalog_reset.yaml)
- [docs/generator/reference/docker_mcp_catalog_rm.yaml](docs/generator/reference/docker_mcp_catalog_rm.yaml)
- [docs/generator/reference/docker_mcp_catalog_show.yaml](docs/generator/reference/docker_mcp_catalog_show.yaml)
- [docs/generator/reference/docker_mcp_catalog_update.yaml](docs/generator/reference/docker_mcp_catalog_update.yaml)
- [docs/oauth-flows.md](docs/oauth-flows.md)

</details>



This page provides a complete command-line reference for all `docker mcp catalog` commands used to manage MCP server catalogs. The system supports both modern database-backed catalogs (OCI-ready) and legacy file-based catalogs. For profile management commands that use catalogs, see [Creating and Managing Profiles](#4.2). For the catalog system architecture and concepts, see [Catalog System Architecture](#5.1).

## Catalog Management Commands

### docker mcp catalog create

Create a new catalog from server references, a profile, legacy catalog, or community registry.

```mermaid
graph TD
    CreateCmd["catalog.Create()"]
    Sources["Source Options"]
    
    CreateCmd --> Sources
    
    Sources --> FromProfile["--from-profile<br/>Profile ID"]
    Sources --> FromLegacy["--from-legacy-catalog<br/>URL"]
    Sources --> FromCommunity["--from-community-registry<br/>Hostname"]
    Sources --> DirectServers["--server<br/>Server References"]
    
    FromProfile --> ResolveProfile["workingset.NewFromDb()"]
    FromLegacy --> FetchLegacy["fetch.Untrusted()<br/>Download catalog"]
    FromCommunity --> FetchRegistry["registryapi.Client<br/>Fetch servers"]
    DirectServers --> ResolveServers["workingset.ResolveServersFromString()"]
    
    ResolveProfile --> BuildCatalog["catalognext.Create()"]
    FetchLegacy --> BuildCatalog
    FetchRegistry --> BuildCatalog
    ResolveServers --> BuildCatalog
    
    BuildCatalog --> UpsertDB["dao.UpsertCatalog()"]
    UpsertDB --> Done["Catalog Created"]
```

**Command Syntax:**
```bash
docker mcp catalog create <oci-reference> [flags]
```

**Flags:**
- `--server <ref>` - Server to include (repeatable). URI schemes: `https://` (MCP Registry), `docker://` (OCI image), `catalog://` (catalog reference), `file://` (local file)
- `--from-profile <profile-id>` - Create from existing profile
- `--from-legacy-catalog <url>` - Import from legacy catalog URL
- `--from-community-registry <hostname>` - Fetch from community registry
- `--title <title>` - Catalog title (required when using `--server` without other sources)

**Sources:** [cmd/docker-mcp/catalog/create.go:1-50](), [cmd/docker-mcp/catalog/catalog.go:11-20]()

---

### docker mcp catalog list / ls

List all catalogs stored in the database or configuration.

**Command Syntax:**
```bash
docker mcp catalog list [--format <format>]
docker mcp catalog ls [--format <format>]
```

**Flags:**
- `--format <format>` - Output format: `human` (default), `json`

**Implementation Detail:**
The command calls `ReadConfigWithDefaultCatalog` to load the current catalog registry. It utilizes the `telemetry` package to record the operation duration and success status.

**Sources:** [cmd/docker-mcp/catalog/ls.go:15-42](), [cmd/docker-mcp/catalog/config.go:10-50]()

---

### docker mcp catalog show

Display detailed information about a specific catalog, including its servers and associated policies.

```mermaid
graph TD
    ShowCmd["catalog.Show()"]
    
    ShowCmd --> ReadCfg["catalog.ReadConfigWithDefaultCatalog()"]
    ReadCfg --> CheckUpdate["Check catalog.LastUpdate"]
    
    CheckUpdate -->|Too Old| Update["catalog.updateCatalog()"]
    CheckUpdate -->|Recent| ReadFile["catalog.ReadCatalogFile()"]
    
    Update --> Download["catalog.DownloadFile()"]
    Download --> WriteFile["catalog.WriteCatalogFile()"]
    
    ReadFile --> Unmarshal["yaml.Unmarshal(catalogDocument)"]
    WriteFile --> Unmarshal
    
    Unmarshal --> Policy["policycli.DecisionForRequest()"]
    Policy --> BatchEval["policycli.applyCatalogPolicy()"]
    
    BatchEval --> Output["catalog.writeCatalogOutput()"]
```

**Command Syntax:**
```bash
docker mcp catalog show <catalog-name> [flags]
```

**Flags:**
- `--format <format>` - Output format: `json`, `yaml` (defaults to human-readable terminal output)

**Automatic Updates:**
If the `docker-mcp` catalog is older than 12 hours, the command automatically triggers an update via `updateCatalog` [cmd/docker-mcp/catalog/show.go:85-108]().

**Sources:** [cmd/docker-mcp/catalog/show.go:74-190](), [cmd/docker-mcp/catalog/update.go:51-108]()

---

### docker mcp catalog update

Force an update of one or more catalogs from their source URLs.

**Command Syntax:**
```bash
docker mcp catalog update [catalog-names...]
```

**Behavior:**
- For the `docker-mcp` catalog, the URL is automatically selected based on the `mcp-oauth-dcr` feature flag [cmd/docker-mcp/catalog/update.go:62-80]().
- If `mcp-oauth-dcr` is enabled, it pulls from `v3/catalog.yaml`; otherwise, it uses `v2/catalog.yaml` [cmd/docker-mcp/catalog/catalog.go:27-32]().
- Downloaded content is persisted via `WriteCatalogFile` [cmd/docker-mcp/catalog/update.go:104-106]().

**Sources:** [cmd/docker-mcp/catalog/update.go:12-41](), [cmd/docker-mcp/catalog/catalog.go:27-32]()

---

### docker mcp catalog add

Copy a server definition from one local catalog file to another.

**Command Syntax:**
```bash
docker mcp catalog add <dest-catalog> <server-name> --from <src-catalog-file> [--force]
```

**Implementation:**
This command uses `yq` to extract a server's JSON definition from a source catalog and inject it into the destination catalog's registry [cmd/docker-mcp/catalog/add.go:74-90]().

**Sources:** [cmd/docker-mcp/catalog/add.go:58-99](), [cmd/docker-mcp/catalog/add.go:101-110]()

---

### docker mcp catalog remove / rm

Remove a catalog from the local configuration.

**Command Syntax:**
```bash
docker mcp catalog remove <catalog-name>
```

**Constraints:**
Users are prevented from removing the `docker-mcp` catalog as it is managed by the system [cmd/docker-mcp/catalog/rm.go:25-27]().

**Sources:** [cmd/docker-mcp/catalog/rm.go:12-47]()

---

### docker mcp catalog reset

Reset the catalog system to its default state.

**Command Syntax:**
```bash
docker mcp catalog reset
```

**Operations:**
1. Deletes the entire `catalogs` directory [cmd/docker-mcp/catalog/reset.go:15-17]().
2. Clears the catalog configuration file [cmd/docker-mcp/catalog/reset.go:19-21]().
3. Automatically re-imports the default Docker catalog [cmd/docker-mcp/catalog/reset.go:24]().

**Sources:** [cmd/docker-mcp/catalog/reset.go:10-25]()

---

## Catalog Data Model

The system differentiates between the catalog registry (metadata about available catalogs) and the catalog files themselves (containing server definitions).

| Entity | Code Symbol | Storage Location |
|--------|-------------|------------------|
| Catalog Registry | `catalog.Config` | `catalog.json` |
| Catalog Metadata | `catalog.Catalog` | Inside `Config.Catalogs` map |
| Server Definition | `catalog.Server` | Inside individual `.yaml` files |

**Catalog Metadata Structure:**
```go
type Catalog struct {
	DisplayName string `json:"displayName"`
	URL         string `json:"url"`
	LastUpdate  string `json:"lastUpdate"` // RFC3339 format
}
```

**Sources:** [cmd/docker-mcp/catalog/config.go:10-25](), [cmd/docker-mcp/catalog/show.go:34-43]()

---

## OCI and Remote Resolution

While legacy catalogs use local YAML files, the modern system resolves server references through various providers.

```mermaid
graph LR
    subgraph "Resolution Space"
        DockerRef["docker://image"]
        CatalogRef["catalog://name/server"]
        HttpsRef["https://registry/server"]
    end

    subgraph "Code Entities"
        WS["pkg/workingset"]
        CN["pkg/catalog_next"]
        OCI["pkg/oci"]
    end

    DockerRef --> WS
    CatalogRef --> CN
    HttpsRef --> OCI
    
    WS --> Resolve["ResolveServersFromString()"]
    CN --> Pull["Pull()"]
    OCI --> Push["Push()"]
```

**Sources:** [cmd/docker-mcp/catalog/catalog.go:11-20](), [cmd/docker-mcp/catalog/update.go:82-86]()

---

# Page: Tools Commands

# Tools Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/catalog/ls.go](cmd/docker-mcp/catalog/ls.go)
- [cmd/docker-mcp/catalog/show.go](cmd/docker-mcp/catalog/show.go)
- [cmd/docker-mcp/hints/hints.go](cmd/docker-mcp/hints/hints.go)
- [cmd/docker-mcp/tools/call.go](cmd/docker-mcp/tools/call.go)
- [cmd/docker-mcp/tools/list.go](cmd/docker-mcp/tools/list.go)
- [cmd/docker-mcp/tools/start.go](cmd/docker-mcp/tools/start.go)
- [docs/generator/reference/docker_mcp_tools.yaml](docs/generator/reference/docker_mcp_tools.yaml)
- [docs/generator/reference/docker_mcp_tools_disable.yaml](docs/generator/reference/docker_mcp_tools_disable.yaml)
- [docs/generator/reference/docker_mcp_tools_enable.yaml](docs/generator/reference/docker_mcp_tools_enable.yaml)
- [docs/generator/reference/mcp_tools.md](docs/generator/reference/mcp_tools.md)
- [docs/generator/reference/mcp_tools_disable.md](docs/generator/reference/mcp_tools_disable.md)
- [docs/generator/reference/mcp_tools_enable.md](docs/generator/reference/mcp_tools_enable.md)
- [docs/oauth-flows.md](docs/oauth-flows.md)

</details>



This page is the CLI reference for the `docker mcp tools` subcommand group. It covers `count`, `ls`, `inspect`, and `call` — commands that interact with a live gateway session to discover and invoke tools — as well as `enable` and `disable`, which manage the per-server tool allowlist.

---

## Overview

The `docker mcp tools` commands fall into two categories:

| Category | Commands | Requires live gateway? | Implementation File |
|---|---|---|---|
| Discovery & invocation | `count`, `ls`, `inspect`, `call` | Yes (spawns gateway in-process) | [cmd/docker-mcp/tools/list.go:18-106](), [cmd/docker-mcp/tools/call.go:16-71]() |
| Allowlist management | `enable`, `disable` | No (edits configuration) | [docs/generator/reference/mcp_tools.md:12-13]() |

**Discovery and invocation commands** launch a temporary MCP gateway as a subprocess via stdio transport, connect to it as an MCP client using the `go-sdk`, and issue standard MCP protocol requests. Results are printed to stdout with optional JSON formatting.

---

## Architecture: Discovery and Invocation Flow

**Diagram: CLI to Gateway Subprocess Flow**

This diagram shows how the CLI commands (like `ls` or `call`) bridge the "Natural Language Space" (user commands) to the "Code Entity Space" by spawning the `gateway` and using the `mcp.ClientSession`.

```mermaid
sequenceDiagram
    participant CLI as "docker mcp tools <cmd>"
    participant Start as "tools.start()"
    participant Gateway as "docker mcp gateway run"
    participant Session as "mcp.ClientSession"

    CLI->>Start: "start(ctx, version, gatewayArgs, debug)"
    Note over Start: [cmd/docker-mcp/tools/start.go:13-39]
    Start->>Gateway: "exec.CommandContext('docker', 'mcp', 'gateway', 'run')"
    Gateway-->>Start: "stdio pipe"
    Start->>Session: "mcp.Connect(mcp.CommandTransport)"
    Start-->>CLI: "*mcp.ClientSession"
    
    CLI->>Session: "ListTools() or CallTool()"
    Session->>Gateway: "JSON-RPC over stdio"
    Gateway-->>Session: "mcp.ListToolsResult or mcp.CallToolResult"
    Session-->>CLI: "response"
    
    CLI->>Session: "Close()"
```

Sources: [cmd/docker-mcp/tools/start.go:13-39](), [cmd/docker-mcp/tools/list.go:25-34](), [cmd/docker-mcp/tools/call.go:31-43]()

---

## Code Entity Map

**Diagram: Functions, Files, and SDK Integration**

```mermaid
graph TD
    subgraph "CLI Entry Points"
        List["list.go: List()"]
        Call["call.go: Call()"]
    end

    subgraph "Internal Logic"
        Start["start.go: start()"]
        Parse["call.go: parseArgs()"]
        Desc["list.go: toolDescription()"]
    end

    subgraph "MCP Go SDK Entities"
        CS["mcp.ClientSession"]
        CT["mcp.CommandTransport"]
        LTP["mcp.ListToolsParams"]
        CTP["mcp.CallToolParams"]
    end

    List --> Start
    Call --> Start
    Call --> Parse
    Start --> CT
    CT --> CS
    List --> LTP
    LTP --> CS
    Call --> CTP
    CTP --> CS
    List --> Desc
```

Sources: [cmd/docker-mcp/tools/list.go:18-141](), [cmd/docker-mcp/tools/call.go:16-118](), [cmd/docker-mcp/tools/start.go:13-39]()

---

## `docker mcp tools ls`

Lists all tools exposed by the running gateway configuration.

**Usage:**
```bash
docker mcp tools ls [--format json] [--verbose]
```

**Behavior:**
1. Calls `tools.start()` to spawn `docker mcp gateway run` [cmd/docker-mcp/tools/list.go:25]().
2. Issues `c.ListTools(ctx, &mcp.ListToolsParams{})` [cmd/docker-mcp/tools/list.go:31]().
3. **Description extraction**: Uses `toolDescription()` which prioritizes `tool.Annotations.Title` or a summarized version of `tool.Description` via `descriptionSummary()` [cmd/docker-mcp/tools/list.go:108-140]().
4. If `--format json`, marshals the tool list as indented JSON [cmd/docker-mcp/tools/list.go:44-50]().
5. Records the number of tools discovered in the `mcp.cli.tools.discovered` gauge [cmd/docker-mcp/tools/list.go:37-40]().

Sources: [cmd/docker-mcp/tools/list.go:18-63](), [cmd/docker-mcp/tools/list.go:108-140]()

---

## `docker mcp tools count`

Prints the number of tools available in the current profile/gateway.

**Usage:**
```bash
docker mcp tools count [--format json]
```

**Implementation Details:**
- Uses the same `List()` function as `ls` but with the `show` parameter set to `"count"` [cmd/docker-mcp/tools/list.go:18]().
- Outputs either a plain number or `{"count": N}` for JSON [cmd/docker-mcp/tools/list.go:64-74]().

Sources: [cmd/docker-mcp/tools/list.go:64-74]()

---

## `docker mcp tools inspect`

Shows detailed information about a single named tool, including its input schema.

**Usage:**
```bash
docker mcp tools inspect <tool-name> [--format json]
```

**Behavior:**
1. Retrieves the full tool list via `ListTools()` [cmd/docker-mcp/tools/list.go:31]().
2. Iterates through the list to find a tool where `t.Name == tool` [cmd/docker-mcp/tools/list.go:77-82]().
3. If found, prints the `Name`, `Description`, and a placeholder for the `InputSchema` [cmd/docker-mcp/tools/list.go:95-101]().

Sources: [cmd/docker-mcp/tools/list.go:75-103]()

---

## `docker mcp tools call`

Invokes a tool directly against the gateway and prints the result.

**Usage:**
```bash
docker mcp tools call <tool-name> [arg1=val1 arg2=val2 ...]
```

**Argument Parsing (`parseArgs`):**
The command parses key-value pairs from the command line into a `map[string]any` [cmd/docker-mcp/tools/call.go:87-118]():
- `key=value` results in a string value.
- Bare `key` results in `nil`.
- Repeated keys (e.g., `tag=a tag=b`) are converted into a slice `[]any{"a", "b"}` [cmd/docker-mcp/tools/call.go:106-111]().

**Execution Flow:**
1. Starts the gateway and initializes telemetry counters (`mcp.cli.tool.calls`) and histograms (`mcp.cli.tool.duration`) [cmd/docker-mcp/tools/call.go:23-29]().
2. Sends the `mcp.CallToolParams` to the session [cmd/docker-mcp/tools/call.go:43]().
3. If the response contains `IsError: true`, the command prints the error content and exits [cmd/docker-mcp/tools/call.go:64-66]().
4. Success results are processed by `toText()`, which extracts text from `mcp.TextContent` objects [cmd/docker-mcp/tools/call.go:73-85]().

Sources: [cmd/docker-mcp/tools/call.go:16-118]()

---

## Global Options

These options apply to the `docker mcp tools` command group:

| Option | Type | Default | Description |
|---|---|---|---|
| `--format` | `string` | `list` | Output format (`json` or `list`) |
| `--gateway-arg` | `stringSlice` | `[]` | Extra flags passed to the underlying `gateway run` command |
| `--verbose` | `bool` | `false` | Enables verbose logging and prefixes gateway stderr with `- mcp-gateway: ` |
| `--version` | `string` | `2` | Gateway version to run. Version `2` uses `mcp gateway run`. |

Sources: [docs/generator/reference/docker_mcp_tools.yaml:20-60](), [cmd/docker-mcp/tools/start.go:15-23](), [cmd/docker-mcp/tools/start.go:28-29]()

---

## Telemetry & Hints

- **Telemetry**: Commands use OpenTelemetry to track CLI tool usage. Metrics include `mcp.cli.tool.calls`, `mcp.cli.tool.duration` [cmd/docker-mcp/tools/call.go:24-27](), and `mcp.cli.tools.discovered` [cmd/docker-mcp/tools/list.go:21-23]().
- **CLI Hints**: If hints are enabled in the Docker CLI config (`-x-cli-hints`), the tools commands will print helpful tips for next steps (e.g., suggesting `inspect` after `ls`) [cmd/docker-mcp/hints/hints.go:8-25](), [cmd/docker-mcp/tools/list.go:56-62]().

Sources: [cmd/docker-mcp/tools/list.go:19-23](), [cmd/docker-mcp/tools/call.go:22-29](), [cmd/docker-mcp/hints/hints.go:1-32]()

---

# Page: Client Commands

# Client Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/disconnect.go](cmd/docker-mcp/client/disconnect.go)
- [docs/generator/reference/docker_mcp_client_connect.yaml](docs/generator/reference/docker_mcp_client_connect.yaml)
- [docs/generator/reference/docker_mcp_client_disconnect.yaml](docs/generator/reference/docker_mcp_client_disconnect.yaml)
- [docs/generator/reference/mcp_client.md](docs/generator/reference/mcp_client.md)
- [docs/generator/reference/mcp_client_connect.md](docs/generator/reference/mcp_client_connect.md)
- [docs/generator/reference/mcp_client_disconnect.md](docs/generator/reference/mcp_client_disconnect.md)
- [img/client/goose.png](img/client/goose.png)
- [img/client/kiro.svg](img/client/kiro.svg)
- [pkg/client/config.yml](pkg/client/config.yml)
- [pkg/client/config_test.go](pkg/client/config_test.go)
- [pkg/client/testdata/add_del/kiro-append/after-add.json](pkg/client/testdata/add_del/kiro-append/after-add.json)
- [pkg/client/testdata/list/opencode.json](pkg/client/testdata/list/opencode.json)
- [pkg/workingset/import_test.go](pkg/workingset/import_test.go)

</details>



This page documents the `docker mcp client` command group, which manages integrations between the Docker MCP Gateway and AI clients (e.g., Claude Desktop, VSCode, Cursor). These commands allow users to connect and disconnect the gateway from various AI clients by modifying their configuration files.

For information about configuring the gateway itself, see [Gateway Commands](#12.1). For details on how AI clients integrate with the gateway at runtime, see [Client Integration](#7).

---

## Command Overview

The client command group provides three main commands:

| Command | Purpose |
|---------|---------|
| `docker mcp client ls` | List all detected AI clients and their connection status |
| `docker mcp client connect <client>` | Add the Docker MCP Gateway to a client's configuration |
| `docker mcp client disconnect <client>` | Remove the Docker MCP Gateway from a client's configuration |

All client commands support both **global** (system-wide) and **project** (local repository) configuration modes via the `--global` flag.

**Sources:** [docs/generator/reference/mcp_client.md:1-16]()

---

## Command Reference

### docker mcp client ls

Lists all supported AI clients and shows their installation status, configuration status, and which profile they're using (if any).

**Usage:**
```bash
docker mcp client ls [OPTIONS]
```

**Output includes:**
- Client name and display name
- Installation status (detected via `installCheckPaths`)
- OS compatibility
- Whether the Docker MCP Gateway is connected
- Active profile/working set (if configured)

**Sources:** [docs/generator/reference/mcp_client.md:12]()

---

### docker mcp client connect

Adds the Docker MCP Gateway configuration to a client's configuration file. The gateway is added as an MCP server named `MCP_DOCKER` with the command `docker mcp gateway run`.

**Usage:**
```bash
docker mcp client connect [OPTIONS] <mcp-client>
```

**Options:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-g, --global` | bool | false | Modify system-wide configuration (default: project-level) |
| `-q, --quiet` | bool | false | Only display errors |

**Supported Clients:**
```
claude-code, claude-desktop, cline, codex, continue, crush, cursor,
gemini, goose, gordon, kiro, lmstudio, opencode, sema4, vscode, zed
```

**Example:**
```bash
# Connect globally to Claude Desktop
docker mcp client connect --global claude-desktop

# Connect to VSCode in current project
docker mcp client connect vscode
```

The command locates the appropriate configuration file for the client based on the operating system and modifies it using the `yq` expressions defined in [pkg/client/config.yml]().

**Sources:** [docs/generator/reference/mcp_client_connect.md:1-15](), [docs/generator/reference/docker_mcp_client_connect.yaml:1-42]()

---

### docker mcp client disconnect

Removes the Docker MCP Gateway configuration from a client's configuration file.

**Usage:**
```bash
docker mcp client disconnect [OPTIONS] <mcp-client>
```

**Options:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-g, --global` | bool | false | Modify system-wide configuration (default: project-level) |
| `-q, --quiet` | bool | false | Only display errors |

**Example:**
```bash
# Disconnect globally from Claude Desktop
docker mcp client disconnect --global claude-desktop

# Disconnect from VSCode in current project
docker mcp client disconnect vscode
```

The implementation calls the `client.Disconnect` function, which utilizes the `del` yq expression defined for the specific vendor in `config.yml`.

**Sources:** [cmd/docker-mcp/client/disconnect.go:10-22](), [docs/generator/reference/mcp_client_disconnect.md:1-15](), [docs/generator/reference/docker_mcp_client_disconnect.yaml:1-42]()

---

## Client Configuration System

### Configuration Storage

The client configuration system is defined in `config.yml`, which specifies two categories of clients:

1. **System clients** - Global configurations stored in user directories.
2. **Project clients** - Local configurations stored in project directories.

#### Configuration Structure

```mermaid
graph TB
    ConfigYML["config.yml"]
    
    subgraph "System Clients"
        SysClients["system: map[string]globalCfg"]
        ClaudeD["claude-desktop"]
        VSCode["vscode"]
        Cursor["cursor"]
        Others["... 12 more clients"]
    end
    
    subgraph "Project Clients"
        ProjClients["project: map[string]localCfg"]
        ProjVSCode[".vscode/mcp.json"]
        ProjCursor[".cursor/mcp.json"]
        ProjClaude[".mcp.json"]
        ProjOthers["... 3 more clients"]
    end
    
    subgraph "globalCfg Structure"
        GDisplay["displayName"]
        GSource["source (download URL)"]
        GIcon["icon (image URL)"]
        GInstall["installCheckPaths"]
        GPaths["paths: linux/darwin/windows"]
        GYQ["yq: list/set/del expressions"]
    end
    
    subgraph "localCfg Structure"
        LDisplay["displayName"]
        LProject["projectfile (relative path)"]
        LIcon["icon (image URL)"]
        LYQ["yq: list/set/del expressions"]
    end
    
    ConfigYML --> SysClients
    ConfigYML --> ProjClients
    
    SysClients --> ClaudeD
    SysClients --> VSCode
    SysClients --> Cursor
    SysClients --> Others
    
    ProjClients --> ProjVSCode
    ProjClients --> ProjCursor
    ProjClients --> ProjClaude
    ProjClients --> ProjOthers
    
    ClaudeD --> GDisplay
    ClaudeD --> GSource
    ClaudeD --> GIcon
    ClaudeD --> GInstall
    ClaudeD --> GPaths
    ClaudeD --> GYQ
    
    ProjVSCode --> LDisplay
    ProjVSCode --> LProject
    ProjVSCode --> LIcon
    ProjVSCode --> LYQ
```

**Sources:** [pkg/client/config.yml:1-330]()

---

### Supported Clients

The following table lists all supported AI clients, their configuration modes, and configuration file locations:

| Client | Display Name | Global | Project | Config File Format |
|--------|--------------|--------|---------|-------------------|
| claude-desktop | Claude Desktop | ✓ | - | JSON |
| claude-code | Claude Code | ✓ | ✓ | JSON |
| cline | Cline | ✓ | - | JSON |
| continue | Continue.dev | ✓ | - | YAML |
| cursor | Cursor | ✓ | ✓ | JSON |
| vscode | Visual Studio Code | ✓ | ✓ | JSON |
| gemini | Gemini CLI | ✓ | - | JSON |
| goose | Goose | ✓ | - | YAML |
| lmstudio | LM Studio | ✓ | - | JSON |
| opencode | OpenCode | ✓ | - | JSON |
| sema4 | Sema4.ai Studio | ✓ | - | JSON |
| zed | Zed | ✓ | - | JSON/JSONC |
| kiro | Kiro | ✓ | ✓ | JSON |
| crush | Crush | ✓ | ✓ | JSON |
| codex | Codex | ✓ | - | - |
| gordon | Gordon | ✓ | - | - |

**Global Configuration Paths** (examples for macOS):

- Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` [pkg/client/config.yml:13]()
- VSCode: `~/Library/Application Support/Code/User/mcp.json` [pkg/client/config.yml:114]()
- Cursor: `~/.cursor/mcp.json` [pkg/client/config.yml:95]()
- Zed: `~/.config/zed/settings.json` [pkg/client/config.yml:234]()

**Project Configuration Paths** (relative to project root):

- VSCode: `.vscode/mcp.json` [pkg/client/config.yml:306]()
- Cursor: `.cursor/mcp.json` [pkg/client/config.yml:301]()
- Claude Code: `.mcp.json` [pkg/client/config.yml:296]()
- Kiro: `.kiro/settings/mcp.json` [pkg/client/config.yml:323]()

**Sources:** [pkg/client/config.yml:1-330]()

---

## Configuration Processing

### yqProcessor and Configuration Manipulation

The client system uses a `yqProcessor` to parse and modify client configuration files using `yq` expressions. Each client defines three expressions: `list`, `set`, and `del`.

```mermaid
graph LR
    subgraph "yqProcessor Operations"
        Parse["Parse(content)"]
        Add["Add(content, server)"]
        Del["Del(content, name)"]
    end
    
    subgraph "yq Expressions (per client)"
        ListExpr["list: extract server list"]
        SetExpr["set: add/update server"]
        DelExpr["del: remove server"]
    end
    
    subgraph "Client Config File"
        File["client_config.json"]
    end
    
    subgraph "MCP Server Entry"
        Entry["MCP_DOCKER: {...}"]
    end
    
    File --> Parse
    Parse --> ListExpr
    ListExpr --> MCPList["MCPJSONLists"]
    
    File --> Add
    Add --> SetExpr
    SetExpr --> UpdatedFile["Updated File"]
    Entry --> Add
    
    File --> Del
    Del --> DelExpr
    DelExpr --> UpdatedFile2["Updated File"]
```

**Sources:** [pkg/client/config_test.go:15-168](), [pkg/client/config.yml:16-19]()

---

### Example yq Expressions

Different clients use different configuration formats, requiring custom yq expressions:

**Claude Desktop / Cursor (JSON with mcpServers object):**
```yaml
yq:
  list: '.mcpServers | to_entries | map(.value + {"name": .key})'
  set: .mcpServers[$NAME] = $JSON
  del: del(.mcpServers[$NAME])
```
[pkg/client/config.yml:17-19]()

**VSCode (JSON with servers object):**
```yaml
yq:
  list: '.servers | to_entries | map(.value + {"name": .key})'
  set: .servers[$NAME] = $JSON+{"type":"stdio"}
  del: del(.servers[$NAME])
```
[pkg/client/config.yml:118-120]()

**Continue.dev (YAML with mcpServers array):**
```yaml
yq:
  list: .mcpServers
  set: .mcpServers = (.mcpServers // []) | .mcpServers += [{"name":$NAME}+$JSON]
  del: del(.mcpServers[] | select(.name == $NAME))
```
[pkg/client/config.yml:81-83]()

---

## Configuration Workflow

### Connect Command Flow

```mermaid
graph TB
    User["User: docker mcp client connect"]
    
    subgraph "Client Detection"
        ReadConf["ReadConfig()"]
        CheckSupport["IsSupportedMCPClient()"]
        CheckInstall["Check installCheckPaths"]
        CheckOS["Check OS compatibility"]
    end
    
    subgraph "Processor Creation"
        Global{"--global flag?"}
        NewGlobal["NewGlobalCfgProcessor()"]
        NewLocal["NewLocalCfgProcessor()"]
        Processor["yqProcessor"]
    end
    
    subgraph "File Operations"
        LocateFile["Locate config file<br/>(paths[os])"]
        ReadFile["Read existing file"]
        ParseFile["processor.Parse()"]
    end
    
    subgraph "Modification"
        CreateEntry["Create MCPServerSTDIO:<br/>name: MCP_DOCKER<br/>command: docker<br/>args: [mcp, gateway, run]"]
        AddProfile{"Profile specified?"}
        AddProfileArg["Add --profile <id>"]
        AddEntry["processor.Add()"]
        WriteFile["Write modified file"]
    end
    
    User --> ReadConf
    ReadConf --> CheckSupport
    CheckSupport --> CheckInstall
    CheckInstall --> CheckOS
    
    CheckOS --> Global
    Global -->|Yes| NewGlobal
    Global -->|No| NewLocal
    NewGlobal --> Processor
    NewLocal --> Processor
    
    Processor --> LocateFile
    LocateFile --> ReadFile
    ReadFile --> ParseFile
    
    ParseFile --> CreateEntry
    CreateEntry --> AddProfile
    AddProfile -->|Yes| AddProfileArg
    AddProfile -->|No| AddEntry
    AddProfileArg --> AddEntry
    AddEntry --> WriteFile
```

**Sources:** [pkg/client/config_test.go:180-287](), [docs/generator/reference/docker_mcp_client_connect.yaml:1-42]()

---

### Profile Detection

The system can detect which profile a client is currently using by examining the gateway command arguments within the client's configuration file.

```mermaid
graph TB
    subgraph "Profile Detection Flow"
        ParseCfg["Parse client config"]
        FindMCP["Find MCP_DOCKER entry"]
        ExtractArgs["Extract command args"]
        CheckProfile{"Has --profile flag?"}
        ProfileID["Set WorkingSet = <profile-id>"]
        DefaultProfile["Set WorkingSet = 'default'"]
    end
    
    subgraph "Example Configurations"
        Ex1["command: docker<br/>args: [mcp, gateway, run]<br/>→ default profile"]
        Ex2["command: docker<br/>args: [mcp, gateway, run, --profile, test]<br/>→ test profile"]
    end
    
    ParseCfg --> FindMCP
    FindMCP --> ExtractArgs
    ExtractArgs --> CheckProfile
    CheckProfile -->|Yes| ProfileID
    CheckProfile -->|No| DefaultProfile
    
    Ex1 -.example.-> DefaultProfile
    Ex2 -.example.-> ProfileID
```

**Sources:** [pkg/client/config_test.go:140-154](), [pkg/client/testdata/list/opencode.json:1-10]()

---

## Implementation Details

### Core Types and Functions

**Configuration Types:**

| Type | Purpose |
|------|---------|
| `globalCfg` | System-wide client config with OS-specific paths [pkg/client/config.yml:2-191]() |
| `localCfg` | Project-level client config with relative paths [pkg/client/config.yml:288-328]() |
| `MCPServerSTDIO` | Represents a stdio-based MCP server entry [pkg/client/config_test.go:28-34]() |
| `MCPServerSSE` | Represents an SSE-based MCP server entry [pkg/client/config_test.go:92-98]() |
| `MCPJSONLists` | Combined list of all server types parsed from a config [pkg/client/config_test.go:27-37]() |

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `ReadConfig()` | Loads and parses the embedded `config.yml` [pkg/client/config_test.go:16]() |
| `Disconnect(ctx, cwd, config, vendor, global)` | Core logic for removing a client connection [cmd/docker-mcp/client/disconnect.go:11]() |
| `yqProcessor.Parse(content)` | Parses client config to `MCPJSONLists` [pkg/client/config_test.go:159]() |

**Sources:** [pkg/client/config_test.go:1-168](), [cmd/docker-mcp/client/disconnect.go:1-22]()

---

## Installation Detection

The system detects whether a client is installed by checking for the existence of paths specified in `installCheckPaths`.

**Claude Desktop Example:**
```yaml
installCheckPaths:
  - /Applications/Claude.app
  - $AppData\Claude\
```
[pkg/client/config.yml:6-8]()

**Environment Variable Expansion:**
The system expands common environment variables:
- `$HOME` - User home directory [pkg/client/config.yml:11]()
- `$APPDATA` - Windows AppData directory [pkg/client/config.yml:15]()
- `$CLAUDE_CONFIG_DIR` - Custom Claude config directory [pkg/client/config.yml:27]()

---

## Special Client Handling

### Goose Configuration
Goose uses a more complex configuration structure where servers are listed under `extensions`. The `set` expression creates a complete extension object including metadata like `timeout` and `enabled`.

**Sources:** [pkg/client/config.yml:154-167]()

### OpenCode Configuration
OpenCode stores commands as an array. The Gateway configuration must be transformed into this array format where the first element is the command and subsequent elements are arguments.

**Sources:** [pkg/client/config.yml:206-214](), [pkg/client/testdata/list/opencode.json:1-10]()

---

## Testing

The client configuration system includes comprehensive tests in `pkg/client/config_test.go`:
- `Test_yq_list`: Verifies parsing of various client config formats (Cursor, Claude, VSCode, Zed, Kiro, OpenCode) [pkg/client/config_test.go:15-168]().
- `Test_yq_add_del`: Verifies that adding and deleting servers correctly updates the configuration files [pkg/client/config_test.go:180-260]().

**Sources:** [pkg/client/config_test.go:1-570]()

---

# Page: Configuration Commands

# Configuration Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/commands/client.go](cmd/docker-mcp/commands/client.go)
- [cmd/docker-mcp/commands/config.go](cmd/docker-mcp/commands/config.go)
- [cmd/docker-mcp/commands/tools.go](cmd/docker-mcp/commands/tools.go)
- [cmd/docker-mcp/commands/version.go](cmd/docker-mcp/commands/version.go)
- [pkg/catalog_next/list.go](pkg/catalog_next/list.go)
- [pkg/catalog_next/list_test.go](pkg/catalog_next/list_test.go)
- [pkg/gateway/configuration_workingset.go](pkg/gateway/configuration_workingset.go)

</details>



This page documents the `docker mcp config` subcommands — `read`, `write`, and `reset` — which manage configuration values for servers. In modern mode, these commands operate on the in-database profile (working set) store. In legacy mode, they interact with the flat configuration files.

---

## Overview

The `docker mcp config` command group provides a low-level interface for reading and writing configuration data. The implementation resides in [cmd/docker-mcp/commands/config.go:15-96]().

While modern profile-based configuration is managed via `UpdateConfig` in `pkg/workingset/config.go`, the `docker mcp config` commands also provide legacy support for reading and writing the global `config.yaml` file via the `pkg/config` package [cmd/docker-mcp/commands/config.go:26-51]().

### Command Mapping

| CLI Command | Action | Implementation Function |
|---|---|---|
| `docker mcp config read` | Output current config | `config.ReadConfig` [cmd/docker-mcp/commands/config.go:26]() |
| `docker mcp config write` | Overwrite config | `config.WriteConfig` [cmd/docker-mcp/commands/config.go:40]() |
| `docker mcp config reset` | Clear config | `config.WriteConfig(nil)` [cmd/docker-mcp/commands/config.go:49]() |
| `docker mcp config dump` | Full system backup | `backup.Dump` [cmd/docker-mcp/commands/config.go:59]() |
| `docker mcp config restore` | Full system restore | `backup.Restore` [cmd/docker-mcp/commands/config.go:91]() |

Sources: [cmd/docker-mcp/commands/config.go:15-96]()

---

## Backup and Restore (Hidden)

The CLI includes hidden `dump` and `restore` commands used for full system migrations or backups. These commands aggregate multiple configuration sources into a single JSON blob.

### Data Aggregation in Dump
The `backup.Dump` function collects the following entities:
1. **Config**: Global server configurations [cmd/docker-mcp/backup/dump.go:13]().
2. **Registry**: Enabled servers list [cmd/docker-mcp/backup/dump.go:18]().
3. **Catalog**: The main catalog definition [cmd/docker-mcp/backup/dump.go:23]().
4. **Catalog Files**: Individual catalog source files [cmd/docker-mcp/backup/dump.go:40]().
5. **Tools**: Tool allowlists/denylists [cmd/docker-mcp/backup/dump.go:28]().

### Restore Logic
The `backup.Restore` function performs the inverse, writing each component back to its respective storage location and removing any local catalog files not present in the backup [cmd/docker-mcp/backup/restore.go:11-53]().

**Backup Data Structure**
```go
type Backup struct {
	Config       string            `json:"config"`
	Registry     string            `json:"registry"`
	Catalog      string            `json:"catalog"`
	CatalogFiles map[string]string `json:"catalogFiles"`
	Tools        string            `json:"tools"`
}
```
Sources: [cmd/docker-mcp/backup/types.go:3-9](), [cmd/docker-mcp/backup/dump.go:12-56]()

---

## Modern Profile Configuration

When the profiles feature is enabled, configuration is typically managed via `docker mcp profile config`. This path uses `UpdateConfig` in `pkg/workingset/config.go` to manipulate the SQLite database.

### Internal Data Flow (Modern Mode)

**Data flow through UpdateConfig**

```mermaid
flowchart TD
    CLI["CLI: docker mcp profile config write/read/reset"]
    UC["workingset.UpdateConfig(...)"]
    GetWS["dao.GetWorkingSet(ctx, id)"]
    Resolve["workingSet.EnsureSnapshotsResolved(...)"]
    GetAll["flattenConfig(server.Config)"]
    GetKeys["getConfigValue(configName, server.Config)"]
    SetKeys["mergeValueIntoMap(server.Config, configName, value)"]
    DelKeys["deleteValueFromMap(server.Config, configName)"]
    UpdateDB["dao.UpdateWorkingSet(ctx, workingSet.ToDb())"]
    Output["Format and print outputMap"]

    CLI --> UC
    UC --> GetWS
    GetWS --> Resolve
    Resolve --> GetAll
    Resolve --> GetKeys
    Resolve --> SetKeys
    Resolve --> DelKeys
    SetKeys --> UpdateDB
    DelKeys --> UpdateDB
    GetAll --> Output
    GetKeys --> Output
    SetKeys --> Output
    UpdateDB --> Output
```

Sources: [pkg/workingset/config.go:17-143]()

---

## Implementation Details

### Value Type Handling
In `write` operations, the system attempts to detect the data type of the input string. It first tries to parse the value as JSON; if successful, it stores the native Go type (bool, float64, map, etc.). If JSON parsing fails, it defaults to a string.

[pkg/workingset/config.go:89-94]()

### Nested Key Creation
Dotted paths (e.g., `server.db.port=5432`) are handled by `mergeValueIntoMap`, which recursively creates intermediate `map[string]any` nodes.

[pkg/workingset/config.go:181-199]()

### Config Resolution in Gateway
When the Gateway starts, it uses `NewWorkingSetConfiguration` to load these values. The `Read` method triggers a migration from legacy files to the database if necessary via `migrate.MigrateConfig` [pkg/gateway/configuration_workingset.go:42]().

**Configuration Loading Architecture**

```mermaid
classDiagram
    class WorkingSetConfiguration {
        -config Config
        -ociService oci.Service
        -docker docker.Client
        +Read(ctx) Configuration
        -readOnce(ctx, dao) Configuration
    }
    class Configuration {
        +serverNames []string
        +servers map[string]catalog.Server
        +config map[string]map[string]any
        +secrets map[string]string
    }
    WorkingSetConfiguration ..> Configuration : "produces"
    WorkingSetConfiguration --> db_DAO : "queries"
```

Sources: [pkg/gateway/configuration_workingset.go:21-53]()

---

## Error Conditions

| Condition | Error Message |
|---|---|
| Profile ID not found | `profile %s not found` [pkg/gateway/configuration_workingset.go:67]() |
| Database Failure | `failed to create database client: %w` [pkg/gateway/configuration_workingset.go:38]() |
| Snapshot Resolution Fail | `failed to resolve snapshots: %w` [pkg/gateway/configuration_workingset.go:75]() |
| Catalog Load Fail | `failed to read all catalog servers: %w` [pkg/gateway/configuration_workingset.go:106]() |

Sources: [pkg/gateway/configuration_workingset.go:35-115]()

---

# Page: Feature Commands

# Feature Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/ls.go](cmd/docker-mcp/client/ls.go)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [pkg/desktop/features.go](pkg/desktop/features.go)
- [pkg/features/features.go](pkg/features/features.go)
- [pkg/oauth/credhelper_test.go](pkg/oauth/credhelper_test.go)
- [pkg/oauth/mode.go](pkg/oauth/mode.go)

</details>



The `docker mcp feature` command group provides subcommands for managing experimental and optional capabilities within the Docker MCP Gateway. Feature states are persisted in the Docker configuration file (`~/.docker/config.json`) and read during gateway initialization to enable or disable specific behaviors.

Three subcommands are available: `enable` to activate a feature, `disable` to deactivate a feature, and `ls` to display the status of all known features.

## Command Overview

The feature command structure follows the standard Docker CLI plugin pattern with a parent command and three subcommands.

**Command Structure Diagram**

```mermaid
graph TD
    subgraph "featureCommand() Parent"
        FeatureCmd["docker mcp feature"]
    end
    
    subgraph "Subcommands"
        EnableCmd["featureEnableCommand()<br/>docker mcp feature enable"]
        DisableCmd["featureDisableCommand()<br/>docker mcp feature disable"]
        ListCmd["featureListCommand()<br/>docker mcp feature ls"]
    end
    
    subgraph "Implementation Functions"
        IsKnown["isKnownFeature()<br/>Validates feature name"]
        IsEnabled["isFeatureEnabledFromConfig()<br/>Checks current state"]
        SaveConfig["configFile.Save()<br/>Persists changes"]
    end
    
    FeatureCmd --> EnableCmd
    FeatureCmd --> DisableCmd
    FeatureCmd --> ListCmd
    
    EnableCmd --> IsKnown
    DisableCmd --> IsKnown
    ListCmd --> IsEnabled
    
    EnableCmd --> SaveConfig
    DisableCmd --> SaveConfig
```

Sources: [cmd/docker-mcp/commands/feature.go:14-32]()

## docker mcp feature enable

Enables an experimental feature by setting its value to `"enabled"` in the Docker configuration file.

**Syntax**

```
docker mcp feature enable <feature-name>
```

**Implementation**

The `featureEnableCommand()` function [cmd/docker-mcp/commands/feature.go:35-107]() implements the enable command:

1. Validates the feature name using `isKnownFeature()` [cmd/docker-mcp/commands/feature.go:49-54]().
2. Retrieves the Docker CLI configuration via `dockerCli.ConfigFile()` [cmd/docker-mcp/commands/feature.go:57]().
3. Initializes the `Features` map if it doesn't exist [cmd/docker-mcp/commands/feature.go:58-60]().
4. Sets `configFile.Features[featureName] = "enabled"` [cmd/docker-mcp/commands/feature.go:61]().
5. Persists changes with `configFile.Save()` [cmd/docker-mcp/commands/feature.go:64-66]().
6. Displays usage hints specific to the enabled feature [cmd/docker-mcp/commands/feature.go:71-102]().

**Enable Command Flow**

```mermaid
graph TD
    subgraph "featureEnableCommand.RunE"
        Start["Receive feature-name arg"]
        Validate["isKnownFeature(featureName)"]
        GetConfig["configFile = dockerCli.ConfigFile()"]
        InitMap["if Features == nil:<br/>Features = make(map[string]string)"]
        SetValue["Features[featureName] = 'enabled'"]
        Save["configFile.Save()"]
        PrintHints["Print usage hints for feature"]
    end
    
    subgraph "Error Cases"
        UnknownError["Return error: unknown feature"]
        SaveError["Return error: failed to save"]
    end
    
    Start --> Validate
    Validate -->|Invalid| UnknownError
    Validate -->|Valid| GetConfig
    GetConfig --> InitMap
    InitMap --> SetValue
    SetValue --> Save
    Save -->|Error| SaveError
    Save -->|Success| PrintHints
```

**Available Features**

The command validates against the `knownFeatures` array [cmd/docker-mcp/commands/feature.go:156-159]():

| Feature Name | Description |
|--------------|-------------|
| `oauth-interceptor` | Enable GitHub OAuth flow interception for automatic authentication |
| `mcp-oauth-dcr` | Enable Dynamic Client Registration (DCR) for automatic OAuth client setup |
| `dynamic-tools` | Enable internal MCP management tools (mcp-find, mcp-add, mcp-remove) |
| `profiles` | Enable profile management (docker mcp profile subcommands) - *Only available outside Docker Desktop* |
| `tool-name-prefix` | Prefix all tool names with server name to avoid conflicts |
| `use-embeddings` | Enable vector similarity search for find-tools |

**Usage Hints**

After enabling a feature, the command displays contextual usage information [cmd/docker-mcp/commands/feature.go:70-102](). For example, enabling `tool-name-prefix` prints:

```
Feature 'tool-name-prefix' enabled successfully.

This feature enables automatic prefixing of tool names with server names.
When enabled, all tools are automatically prefixed with their server name:
  - Example: 'search' becomes 'github:search'
  - Prevents name conflicts when multiple servers provide tools with the same name
  - Individual servers can override this with the 'prefix' field in their configuration

No additional flags are needed - this applies to all gateway runs.
```

Sources: [cmd/docker-mcp/commands/feature.go:35-107](), [cmd/docker-mcp/commands/feature.go:156-159]()

## docker mcp feature disable

Disables an experimental feature by setting its value to `"disabled"` in the Docker configuration file.

**Syntax**

```
docker mcp feature disable <feature-name>
```

**Implementation**

The `featureDisableCommand()` function [cmd/docker-mcp/commands/feature.go:110-140]() implements the disable command with the same validation and persistence logic as enable:

1. Validates the feature name using `isKnownFeature()` [cmd/docker-mcp/commands/feature.go:119-122]().
2. Retrieves the Docker CLI configuration via `dockerCli.ConfigFile()` [cmd/docker-mcp/commands/feature.go:125]().
3. Sets `configFile.Features[featureName] = "disabled"` [cmd/docker-mcp/commands/feature.go:129]().
4. Persists changes with `configFile.Save()` [cmd/docker-mcp/commands/feature.go:132-134]().

**Disable Command Flow**

```mermaid
graph TD
    subgraph "featureDisableCommand.RunE"
        Start["Receive feature-name arg"]
        Validate["isKnownFeature(featureName)"]
        GetConfig["configFile = dockerCli.ConfigFile()"]
        InitMap["if Features == nil:<br/>Features = make(map[string]string)"]
        SetValue["Features[featureName] = 'disabled'"]
        Save["configFile.Save()"]
        Success["Print success message"]
    end
    
    subgraph "Error Cases"
        UnknownError["Return error: unknown feature"]
        SaveError["Return error: failed to save"]
    end
    
    Start --> Validate
    Validate -->|Invalid| UnknownError
    Validate -->|Valid| GetConfig
    GetConfig --> InitMap
    InitMap --> SetValue
    SetValue --> Save
    Save -->|Error| SaveError
    Save -->|Success| Success
```

Sources: [cmd/docker-mcp/commands/feature.go:110-140]()

## docker mcp feature ls

Lists all known features and displays their current status (enabled or disabled).

**Syntax**

```
docker mcp feature ls
```

**Aliases**

The command has an alias: `docker mcp feature list` [cmd/docker-mcp/commands/feature.go:146]().

**Implementation**

The `featureListCommand()` function [cmd/docker-mcp/commands/feature.go:143-207]() displays:

1. All features from the `knownFeatures` array [cmd/docker-mcp/commands/feature.go:156-160]().
2. Current status (enabled/disabled) for each feature using `isFeatureEnabledFromCli()` [cmd/docker-mcp/commands/feature.go:162-164]().
3. Description of each feature's purpose [cmd/docker-mcp/commands/feature.go:170-184]().
4. Any unknown features present in the configuration [cmd/docker-mcp/commands/feature.go:187-201]().

**List Command Data Flow**

```mermaid
graph TD
    subgraph "featureListCommand.RunE"
        Start["Get configFile"]
        KnownLoop["Loop knownFeatures array"]
        CheckStatus["isFeatureEnabledFromCli(feature)"]
        PrintFeature["Print feature name + status"]
        PrintDesc["Print feature description"]
        UnknownLoop["Loop configFile.Features"]
        CheckUnknown["isKnownFeature(feature)?"]
        PrintUnknown["Print unknown feature"]
    end
    
    subgraph "Status Determination"
        IsEnabled["Check Features map"]
        DefaultEnabled["Check defaultEnabledFeatures"]
        ReturnStatus["Return enabled/disabled"]
    end
    
    Start --> KnownLoop
    KnownLoop --> CheckStatus
    CheckStatus --> IsEnabled
    IsEnabled --> DefaultEnabled
    DefaultEnabled --> ReturnStatus
    ReturnStatus --> PrintFeature
    PrintFeature --> PrintDesc
    PrintDesc --> UnknownLoop
    UnknownLoop --> CheckUnknown
    CheckUnknown -->|false| PrintUnknown
```

**Known Features Array**

The command iterates through a list that dynamically includes `profiles` only if not running in Docker Desktop [cmd/docker-mcp/commands/feature.go:156-159]():

```go
knownFeatures := []string{"oauth-interceptor", "mcp-oauth-dcr", "dynamic-tools", "tool-name-prefix", "use-embeddings"}
if !features.IsRunningInDockerDesktop() {
    knownFeatures = append(knownFeatures, "profiles")
}
```

Sources: [cmd/docker-mcp/commands/feature.go:143-207](), [cmd/docker-mcp/commands/feature.go:156-159]()

## Feature Name Validation

Feature names must match entries in the `knownFeatures` array to be accepted by enable/disable commands.

**Validation Function**

The `isKnownFeature()` function [cmd/docker-mcp/commands/feature.go:245-264]() builds a list of known feature names and checks the input against it. The list always includes `oauth-interceptor`, `mcp-oauth-dcr`, `dynamic-tools`, `tool-name-prefix`, and `use-embeddings`. When not running in Docker Desktop, `profiles` is appended [cmd/docker-mcp/commands/feature.go:254-256]().

**Validation Flow**

```mermaid
graph TD
    subgraph "isKnownFeature() Logic"
        Start["Input: feature string"]
        BuildArray["Build knownFeatures array"]
        CheckDesktop["IsRunningInDockerDesktop()?"]
        AddProfiles["Append 'profiles' to array"]
        LoopArray["Loop through knownFeatures"]
        Compare["feature == known?"]
        ReturnTrue["return true"]
        ReturnFalse["return false"]
    end
    
    Start --> BuildArray
    BuildArray --> CheckDesktop
    CheckDesktop -->|false| AddProfiles
    CheckDesktop -->|true| LoopArray
    AddProfiles --> LoopArray
    LoopArray --> Compare
    Compare -->|Match| ReturnTrue
    Compare -->|No match| LoopArray
    LoopArray -->|End| ReturnFalse
```

**Docker Desktop Conditional**

The `profiles` feature is only considered valid when running outside Docker Desktop. This is enforced using the `notDockerDesktop()` helper function [cmd/docker-mcp/commands/feature.go:266-271]() which conditionally omits the `profiles` entry from help text and validation lists depending on the runtime environment [cmd/docker-mcp/commands/feature.go:45-46]().

Sources: [cmd/docker-mcp/commands/feature.go:245-264](), [cmd/docker-mcp/commands/feature.go:266-271](), [cmd/docker-mcp/commands/feature.go:52-54]()

## Configuration Storage

Feature states are persisted in the Docker CLI configuration file at `~/.docker/config.json`.

**Storage Implementation**

The feature commands interact with the configuration via the Docker CLI's `ConfigFile` type:

```mermaid
graph TD
    subgraph "Configuration Access Pattern"
        GetConfig["dockerCli.ConfigFile()"]
        FeaturesMap["configFile.Features<br/>map[string]string"]
        InitCheck["if Features == nil:<br/>Features = make(map[string]string)"]
        SetValue["Features[name] = value"]
        SaveConfig["configFile.Save()"]
    end
    
    subgraph "File System"
        ConfigPath["~/.docker/config.json"]
        WriteFile["Write JSON to disk"]
    end
    
    GetConfig --> FeaturesMap
    FeaturesMap --> InitCheck
    InitCheck --> SetValue
    SetValue --> SaveConfig
    SaveConfig --> ConfigPath
    ConfigPath --> WriteFile
```

**Write Operations**

Both enable and disable commands follow the same persistence pattern [cmd/docker-mcp/commands/feature.go:57-66](). The command retrieves `dockerCli.ConfigFile()`, initializes `configFile.Features` as an empty map if `nil`, sets the feature key to `"enabled"` or `"disabled"`, then calls `configFile.Save()` to write the changes to disk.

Sources: [cmd/docker-mcp/commands/feature.go:57-66](), [cmd/docker-mcp/commands/feature.go:126-134]()

## Feature State Resolution

The system uses a multi-stage resolution process to determine whether a feature is enabled.

**Resolution Function**

The `isFeatureEnabledFromConfig()` function [cmd/docker-mcp/commands/feature.go:215-243]() implements state checking with default values. When `configFile.Features` is `nil` or the feature key is absent, it falls back to a `defaultEnabledFeatures` map [cmd/docker-mcp/commands/feature.go:217-220]().

**Resolution Flow**

```mermaid
graph TD
    subgraph "isFeatureEnabledFromConfig()"
        Start["Input: configFile, feature"]
        CheckNil["configFile.Features == nil?"]
        DefaultCheck1["Return defaultEnabledFeatures[feature]"]
        CheckExists["value, exists := Features[feature]"]
        DefaultCheck2["Return defaultEnabledFeatures[feature]"]
        CheckEnabled["value == 'enabled'?"]
        CheckDisabled["value == 'disabled'?"]
        ParseBool["strconv.ParseBool(value)"]
        ReturnTrue["return true"]
        ReturnFalse["return false"]
    end
    
    subgraph "Default Enabled Features"
        Defaults["map[string]bool{<br/>'mcp-oauth-dcr': true,<br/>'dynamic-tools': true<br/>}"]
    end
    
    Start --> CheckNil
    CheckNil -->|Yes| DefaultCheck1
    CheckNil -->|No| CheckExists
    DefaultCheck1 --> Defaults
    CheckExists -->|!exists| DefaultCheck2
    DefaultCheck2 --> Defaults
    CheckExists -->|exists| CheckEnabled
    CheckEnabled -->|Yes| ReturnTrue
    CheckEnabled -->|No| CheckDisabled
    CheckDisabled -->|Yes| ReturnFalse
    CheckDisabled -->|No| ParseBool
    ParseBool -->|true| ReturnTrue
    ParseBool -->|false| ReturnFalse
```

**Default Behavior**

Two features are enabled by default when not explicitly configured [cmd/docker-mcp/commands/feature.go:217-220]():

| Feature | Default State |
|---------|---------------|
| `mcp-oauth-dcr` | enabled |
| `dynamic-tools` | enabled |
| All others | disabled |

Sources: [cmd/docker-mcp/commands/feature.go:215-243](), [cmd/docker-mcp/commands/feature.go:209-213]()

## Integration with Gateway Commands

Feature states are read during `docker mcp gateway run` initialization to configure the `gateway.Config` struct [cmd/docker-mcp/commands/gateway.go:90-106]().

**Gateway Initialization Flow**

```mermaid
graph LR
    subgraph "gateway run Command"
        RunE["runCmd.RunE()"]
        CheckFeatures["Check all feature flags"]
        SetOptions["Set gateway.Config fields"]
        CreateGateway["gateway.NewGateway(options)"]
    end
    
    subgraph "Feature Checks"
        OAuth["isOAuthInterceptorFeatureEnabled()"]
        DCR["isMcpOAuthDcrFeatureEnabled()"]
        Dynamic["isDynamicToolsFeatureEnabled()"]
        Prefix["isToolNamePrefixFeatureEnabled()"]
        Embeddings["isUseEmbeddingsFeatureEnabled()"]
    end
    
    subgraph "Config File"
        ConfigJSON["~/.docker/config.json"]
        FeaturesMap["Features map"]
    end
    
    RunE --> CheckFeatures
    CheckFeatures --> OAuth
    CheckFeatures --> DCR
    CheckFeatures --> Dynamic
    CheckFeatures --> Prefix
    CheckFeatures --> Embeddings
    
    OAuth --> ConfigJSON
    DCR --> ConfigJSON
    Dynamic --> ConfigJSON
    ConfigJSON --> FeaturesMap
    
    CheckFeatures --> SetOptions
    SetOptions --> CreateGateway
```

**Example: Dynamic Tools Defaulting**

The gateway command specifically disables `dynamic-tools` if the user explicitly configures servers via the `--servers` flag, overriding the feature flag state to prevent conflicts between manual and automatic management [cmd/docker-mcp/commands/gateway.go:171-181]().

Sources: [cmd/docker-mcp/commands/gateway.go:90-106](), [cmd/docker-mcp/commands/gateway.go:171-181](), [cmd/docker-mcp/commands/gateway.go:304-358]()

## Testing Framework

The feature management system includes unit tests for state resolution and validation logic.

### Configuration Tests

Tests in `cmd/docker-mcp/commands/feature_test.go` verify that:
*   `oauth-interceptor` defaults to disabled [cmd/docker-mcp/commands/feature_test.go:33-40]().
*   `dynamic-tools` defaults to enabled [cmd/docker-mcp/commands/feature_test.go:63-78]().
*   `mcp-oauth-dcr` defaults to enabled [cmd/docker-mcp/commands/feature_test.go:101-116]().
*   `isKnownFeature` correctly identifies valid feature names [cmd/docker-mcp/commands/feature_test.go:118-136]().

### Gateway Integration Tests

Tests in `cmd/docker-mcp/commands/gateway_test.go` verify the helper functions used by the gateway:
*   `isOAuthInterceptorFeatureEnabledFromConfig` [cmd/docker-mcp/commands/gateway_test.go:10-51]().
*   `isDynamicToolsFeatureEnabledFromConfig` [cmd/docker-mcp/commands/gateway_test.go:65-118]().

Sources: [cmd/docker-mcp/commands/feature_test.go:10-136](), [cmd/docker-mcp/commands/gateway_test.go:10-118]()

---

# Page: OAuth Commands

# OAuth Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/oauth.go](cmd/docker-mcp/commands/oauth.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/auth.go](cmd/docker-mcp/oauth/auth.go)
- [cmd/docker-mcp/oauth/ls.go](cmd/docker-mcp/oauth/ls.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [docs/profiles.md](docs/profiles.md)
- [pkg/desktop/auth.go](pkg/desktop/auth.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)

</details>



The OAuth commands manage OAuth 2.1 authorization flows for remote MCP servers that require authentication. These commands allow users to authorize, revoke, and manage OAuth tokens for servers like Notion, GitHub, and other third-party MCP services.

For information about the broader OAuth architecture and token lifecycle management, see [OAuth Authorization Flow]() (Section 8.2) and [Token Lifecycle Management]() (Section 8.3). For information about Dynamic Client Registration (DCR), see [Dynamic Client Registration (DCR)]() (Section 8.4).

---

## Purpose and Scope

This page documents the `docker mcp oauth` command group, which provides:

- **Token authorization**: Initiating OAuth flows to obtain access tokens for remote servers.
- **Token revocation**: Revoking OAuth access and cleaning up stored credentials.
- **App Listing**: Viewing currently registered OAuth applications and their authorization status.
- **Multi-mode support**: Different behavior in Docker Desktop vs Community Edition (CE) mode.

These commands work in conjunction with the [OAuth Interceptor]() (Section 8.6) feature flag and the DCR system to provide seamless OAuth integration for MCP servers.

Sources: [cmd/docker-mcp/commands/oauth.go:9-18](), [cmd/docker-mcp/oauth/auth.go:12-20]()

---

## Command Overview

The `docker mcp oauth` command group is hidden by default and provides three primary commands:

| Command | Purpose | Modes |
|---------|---------|-------|
| `docker mcp oauth ls` | List registered OAuth apps and status | Desktop |
| `docker mcp oauth authorize <app>` | Start OAuth authorization flow for a server | Desktop, CE |
| `docker mcp oauth revoke <app>` | Revoke OAuth access and delete tokens | Desktop, CE |

Sources: [cmd/docker-mcp/commands/oauth.go:9-18](), [cmd/docker-mcp/oauth/ls.go:12-17]()

---

## `docker mcp oauth ls`

Lists all OAuth applications known to the system, typically those created via Dynamic Client Registration (DCR) when adding servers to profiles.

### Synopsis
```bash
docker mcp oauth ls [--json]
```

### Behavior
- **Desktop Mode**: Queries the Docker Desktop Auth API via `client.ListOAuthApps(ctx)`.
- **Output**: Displays a table with the App Name and its status ("authorized" or "not authorized").
- **JSON Support**: Returns the raw `desktop.OAuthApp` objects including scopes and providers.

Sources: [cmd/docker-mcp/oauth/ls.go:12-43](), [pkg/desktop/auth.go:47-53]()

---

## `docker mcp oauth authorize`

Initiates an OAuth authorization flow for a remote MCP server.

### Synopsis
```bash
docker mcp oauth authorize <app> [--scopes "scope1 scope2"]
```

### Implementation Logic

```mermaid
graph TD
    subgraph "CLI Entry"
        CMD["docker mcp oauth authorize"]
    end

    subgraph "Logic Space: oauth.Authorize()"
        CheckMode{"pkgoauth.IsCEMode()"}
        
        subgraph "Desktop Mode: authorizeDesktopMode"
            DD_Post["desktop.PostOAuthApp()"]
            DD_Browser["Open Browser URL"]
        end
        
        subgraph "CE Mode: authorizeCEMode"
            DCR_Check["manager.EnsureDCRClient()"]
            CB_Start["Start Callback Server<br/>(localhost:port/callback)"]
            Auth_URL["manager.BuildAuthorizationURL()"]
            Wait_CB["callbackServer.Wait()"]
            Exchange["manager.ExchangeCode()"]
        end
    end

    CMD --> CheckMode
    CheckMode -->|No| DD_Post
    DD_Post --> DD_Browser
    
    CheckMode -->|Yes| DCR_Check
    DCR_Check --> CB_Start
    CB_Start --> Auth_URL
    Auth_URL --> Wait_CB
    Wait_CB --> Exchange
    
    style CMD fill:#e1f5ff
    style CheckMode fill:#fff4e1
```
**Diagram: OAuth Authorization Flow Logic**

**Desktop Mode:**
- Calls `PostOAuthApp` on the Desktop Auth client. Docker Desktop handles the DCR automatically if needed and returns a `BrowserURL`.
- The CLI prints the URL for the user to complete the flow in a browser.

**CE Mode (Standalone):**
1. **DCR Registration**: Ensures a client is registered with the provider using `manager.EnsureDCRClient`.
2. **Local Callback**: Starts a temporary background HTTP server to receive the authorization code.
3. **Interactive Flow**: Generates a local authorization URL. The user visits this URL, and upon success, the provider redirects to the local callback.
4. **Token Exchange**: The CLI exchanges the received code for an access token and stores it via the `ReadWriteCredentialHelper`.

Sources: [cmd/docker-mcp/oauth/auth.go:12-117](), [pkg/desktop/auth.go:66-83]()

---

## `docker mcp oauth revoke`

Revokes OAuth access tokens and deletes credential storage for a specified MCP server.

### Synopsis
```bash
docker mcp oauth revoke <app>
```

### Behavior
The `revoke` command performs different operations depending on the deployment mode:

**Desktop Mode:**
1. Calls Docker Desktop's `DeleteOAuthApp` API to revoke tokens.
2. Triggers `workingset.CleanupOrphanedDCREntries` to remove the DCR registration if the server is no longer used in any profile.

**CE Mode (Standalone):**
1. **Token Deletion**: Removes the OAuth token from the credential helper via `manager.RevokeToken`.
2. **DCR Deletion**: Deletes the DCR client registration completely via `manager.DeleteDCRClient`.

Sources: [cmd/docker-mcp/oauth/revoke.go:13-66](), [pkg/workingset/server.go:172-213]()

---

## DCR Cleanup and Orphan Management

When servers are removed from profiles or OAuth is revoked, the system manages "orphaned" DCR entries to prevent credential accumulation.

```mermaid
graph TD
    subgraph "Code Entity: workingset.RemoveServers"
        RM_SVR["RemoveServers()"]
        UPDATE_DB["dao.UpdateWorkingSet()"]
        CLEAN_DCR["CleanupOrphanedDCREntries()"]
    end

    subgraph "Code Entity: workingset.doCleanupOrphanedDCREntries"
        LIST_WS["dao.ListWorkingSets()"]
        BUILD_IN_USE["Build in-use map<br/>from all profiles"]
        
        subgraph "Cleanup Loop"
            CHECK_USE{"Is server<br/>in use?"}
            CHECK_DCR{"DCR entry<br/>exists?"}
            CHECK_AUTH{"Is still<br/>Authorized?"}
            DEL_DCR["client.DeleteDCRClient()"]
        end
    end

    RM_SVR --> UPDATE_DB
    UPDATE_DB --> CLEAN_DCR
    CLEAN_DCR --> LIST_WS
    LIST_WS --> BUILD_IN_USE
    BUILD_IN_USE --> CHECK_USE
    CHECK_USE -->|No| CHECK_DCR
    CHECK_DCR -->|Yes| CHECK_AUTH
    CHECK_AUTH -->|No| DEL_DCR
    
    style RM_SVR fill:#e1f5ff
    style DEL_DCR fill:#ffe1e1
```
**Diagram: DCR Cleanup Logic for Orphaned Entries**

The `doCleanupOrphanedDCREntries` function ensures that:
- Servers still present in *any* profile are never cleaned up.
- Servers that are currently "Authorized" are preserved (even if not in a profile) so users don't have to re-authenticate if they re-add the server later.
- Stale, unauthorized, and unused DCR clients are deleted from the underlying auth provider.

Sources: [pkg/workingset/server.go:103-154](), [pkg/workingset/server.go:179-213](), [pkg/workingset/dcr_cleanup_test.go:67-95]()

---

## Desktop Auth Client Interface

The CLI interacts with Docker Desktop via the `desktop.Tools` client (AuthClient). Key methods used by OAuth commands include:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `ListOAuthApps` | `GET /apps` | Returns all registered OAuth applications. |
| `GetOAuthApp` | `GET /apps/{app}` | Returns details for a specific app (Authorized status, scopes). |
| `PostOAuthApp` | `POST /apps/{app}` | Initiates authorization flow. Supports `disableAutoOpen` for interceptor mode. |
| `DeleteOAuthApp` | `DELETE /apps/{app}` | Revokes the app's tokens. |
| `GetDCRClient` | `GET /apps/{app}/dcr` | Retrieves the DCR registration state. |
| `DeleteDCRClient`| `DELETE /apps/{app}/dcr` | Deletes the DCR registration. |

Sources: [pkg/desktop/auth.go:41-140]()

---

## Implementation Details: CE Mode vs Desktop Mode

The following table summarizes how the core logic branches between modes:

| Feature | Desktop Mode Implementation | CE Mode Implementation |
|---------|-----------------------------|------------------------|
| **DCR Storage** | Managed by Docker Desktop Auth Service | Local `ReadWriteCredentialHelper` |
| **Auth Flow** | Delegated to Desktop API (`PostOAuthApp`) | Local `CallbackServer` + `ExchangeCode` |
| **Revocation** | API call to Desktop + Profile-aware cleanup | Direct deletion of token and DCR metadata |
| **Cleanup** | `CleanupOrphanedDCREntries` via Auth Client | `RevokeToken` + `DeleteDCRClient` |

Sources: [cmd/docker-mcp/oauth/auth.go:12-20](), [cmd/docker-mcp/oauth/revoke.go:13-19](), [pkg/workingset/server.go:172-177]()

---

# Page: Secret Commands

# Secret Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/secret.go](cmd/docker-mcp/commands/secret.go)
- [cmd/docker-mcp/secret-management/secret/credstore.go](cmd/docker-mcp/secret-management/secret/credstore.go)
- [cmd/docker-mcp/secret-management/secret/set.go](cmd/docker-mcp/secret-management/secret/set.go)
- [docs/generator/reference/docker_mcp_secret.yaml](docs/generator/reference/docker_mcp_secret.yaml)
- [docs/generator/reference/docker_mcp_secret_ls.yaml](docs/generator/reference/docker_mcp_secret_ls.yaml)
- [docs/generator/reference/docker_mcp_secret_rm.yaml](docs/generator/reference/docker_mcp_secret_rm.yaml)
- [docs/generator/reference/docker_mcp_secret_set.yaml](docs/generator/reference/docker_mcp_secret_set.yaml)
- [docs/generator/reference/mcp_secret.md](docs/generator/reference/mcp_secret.md)
- [docs/generator/reference/mcp_secret_ls.md](docs/generator/reference/mcp_secret_ls.md)
- [docs/generator/reference/mcp_secret_rm.md](docs/generator/reference/mcp_secret_rm.md)
- [docs/generator/reference/mcp_secret_set.md](docs/generator/reference/mcp_secret_set.md)

</details>



This page documents the `docker mcp secret` commands for managing secrets used by MCP servers. These commands provide access to secure credential storage for sensitive information like API keys, tokens, and OAuth credentials.

## Purpose and Scope

Secret commands manage the secure storage and retrieval of sensitive credentials required by MCP servers. The Docker MCP Gateway integrates with the local OS Keychain (via `docker pass`) to provide encrypted secret management. Secrets are referenced in server configurations and are automatically resolved when servers are started.

The implementation utilizes a namespacing system to categorize secrets into default MCP secrets, OAuth tokens, and Dynamic Client Registration (DCR) configurations.

## Architecture Overview

The secret system integrates the CLI with the OS Keychain and the gateway's configuration system:

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Secret Command** | `secretCommand()` | Entry point for secret management CLI [cmd/docker-mcp/commands/secret.go:23-33]() |
| **Credential Store** | `CredStoreProvider` | Handles interaction with the OS Keychain [cmd/docker-mcp/secret-management/secret/credstore.go:21]() |
| **Secret Object** | `Secret` | Internal representation of a key/value pair [cmd/docker-mcp/secret-management/secret/set.go:38-41]() |
| **Namespace Logic** | `GetDefaultSecretKey()` | Prepends `docker/mcp/` to user-provided keys [cmd/docker-mcp/secret-management/secret/credstore.go:36-38]() |

### Data Flow: Setting a Secret

```mermaid
graph TD
    User["User/STDIN"] -- "docker mcp secret set KEY" --> Cmd["setSecretCommand()"]
    Cmd -- "Read STDIN" --> Stdin["MappingFromSTDIN()"]
    Stdin -- "Create Secret struct" --> SecretObj["Secret{key, val}"]
    SecretObj -- "Set()" --> InternalSet["setDefaultSecret()"]
    InternalSet -- "Namespace Prefix" --> KeyGen["GetDefaultSecretKey()"]
    KeyGen -- "Exec 'docker pass set'" --> OSKeychain["OS Keychain"]

    subgraph "cmd/docker-mcp/commands/secret.go"
        Cmd
    end
    subgraph "cmd/docker-mcp/secret-management/secret/"
        Stdin
        SecretObj
        InternalSet
        KeyGen
    end
```

**Sources:** [cmd/docker-mcp/commands/secret.go:121-145](), [cmd/docker-mcp/secret-management/secret/set.go:26-36](), [cmd/docker-mcp/secret-management/secret/credstore.go:78-86]()

## Secret Namespacing

The gateway uses specific prefixes to isolate different types of sensitive data within the credential store.

| Namespace Constant | Prefix | Purpose |
| :--- | :--- | :--- |
| `NamespaceDefault` | `docker/mcp/` | General purpose API keys and server secrets [cmd/docker-mcp/secret-management/secret/credstore.go:16]() |
| `NamespaceOAuth` | `docker/mcp/oauth/` | OAuth 2.1 access and refresh tokens [cmd/docker-mcp/secret-management/secret/credstore.go:17]() |
| `NamespaceOAuthDCR` | `docker/mcp/oauth-dcr/` | Dynamic Client Registration metadata [cmd/docker-mcp/secret-management/secret/credstore.go:18]() |

The `StripNamespace` function is used when listing secrets to present the user with the simple name they provided, rather than the internal storage path [cmd/docker-mcp/secret-management/secret/credstore.go:52-57]().

**Sources:** [cmd/docker-mcp/secret-management/secret/credstore.go:14-19]()

## Command Reference

### `docker mcp secret set`
Sets a secret in the local OS Keychain. Values can be provided inline or via STDIN for better security.

*   **Usage:** `docker mcp secret set key[=value]` [cmd/docker-mcp/commands/secret.go:124]()
*   **STDIN Support:** If only the key is provided (no `=` sign), the command reads the value from STDIN [cmd/docker-mcp/commands/secret.go:155-157]().
*   **Implementation:** Calls `setDefaultSecret` which executes `docker pass set docker/mcp/<key>` [cmd/docker-mcp/secret-management/secret/credstore.go:78-80]().

### `docker mcp secret ls`
Lists all secrets currently stored in the OS Keychain and other active Secrets Engine providers.

*   **Formatting:** Supports standard table output or JSON via the `--json` flag [cmd/docker-mcp/commands/secret.go:117]().
*   **Logic:** Queries `secret.GetSecrets()` and applies `StripNamespace` to the results [cmd/docker-mcp/commands/secret.go:82-94]().

### `docker mcp secret rm`
Removes one or more secrets from the OS Keychain.

*   **Options:** Use `--all` to clear all secrets managed by the MCP gateway [cmd/docker-mcp/commands/secret.go:62]().
*   **Implementation:** Calls `DeleteDefaultSecret` which executes `docker pass rm docker/mcp/<key>` [cmd/docker-mcp/secret-management/secret/credstore.go:89-95]().

**Sources:** [cmd/docker-mcp/commands/secret.go:35-120]()

## Integration with Docker Pass

The secret management system is a wrapper around the `docker pass` CLI tool. It interacts with the host system's credential helper through sub-processes.

```mermaid
graph LR
    subgraph "Go Code Space"
        CS["CredStoreProvider"]
        CmdFunc["cmd(ctx, args...)"]
    end

    subgraph "System Process Space"
        DP["docker pass"]
        Helper["OS Credential Helper<br/>(Keychain/SecretService/WinCred)"]
    end

    CS -- "Invoke" --> CmdFunc
    CmdFunc -- "exec.CommandContext" --> DP
    DP -- "Store/Retrieve" --> Helper
```

**Sources:** [cmd/docker-mcp/secret-management/secret/credstore.go:23-25](), [cmd/docker-mcp/secret-management/secret/credstore.go:59-64]()

## Security Considerations

1.  **STDIN over Inline Arguments:** It is recommended to use `cat secret.txt | docker mcp secret set KEY` or interactive input to prevent secrets from appearing in the shell's command history [cmd/docker-mcp/commands/secret.go:16-21]().
2.  **Encrypted Storage:** Secrets are never stored in plain text by the MCP gateway; they are delegated to the OS-level encryption provided by Docker Desktop's credential helpers [cmd/docker-mcp/secret-management/secret/credstore.go:1]().
3.  **Namespace Isolation:** By using prefixes like `docker/mcp/`, the gateway avoids colliding with other Docker secrets or system credentials [cmd/docker-mcp/secret-management/secret/credstore.go:14-19]().

**Sources:** [cmd/docker-mcp/commands/secret.go:16-21](), [cmd/docker-mcp/secret-management/secret/credstore.go:1-12]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)

</details>



This page describes all configuration files, feature flags, and environment variables used by the Docker MCP Gateway. It covers file formats, default locations, how files relate to each other, and how the gateway loads them at startup.

For documentation on the CLI commands that manipulate these files (e.g., `docker mcp config`, `docker mcp feature`, `docker mcp server enable`), see the [CLI Reference](#12). For how the gateway loads and watches configuration at runtime, see [Configuration System](#3.2).

---

## Overview

The gateway uses several distinct configuration files, each controlling a different aspect of behavior. Most files live under `~/.docker/mcp/` and are resolved relative to that directory when relative paths are given.

| File | Default Location | Purpose |
|---|---|---|
| `registry.yaml` | `~/.docker/mcp/registry.yaml` | List of enabled MCP servers (Legacy) |
| `config.yaml` | `~/.docker/mcp/config.yaml` | Per-server configuration values (Legacy) |
| `tools.yaml` | `~/.docker/mcp/tools.yaml` | Tool allowlists per server (Legacy) |
| `docker-mcp.yaml` | `~/.docker/mcp/catalogs/docker-mcp.yaml` | Default Docker MCP catalog |
| `config.json` | `~/.docker/config.json` | Feature flag storage (Docker CLI config) |
| `mcp-toolkit.db` | `~/.docker/mcp/mcp-toolkit.db` | SQLite database for profiles and working sets (Modern) |

In-container deployments (when `DOCKER_MCP_IN_CONTAINER=1`) use a different set of defaults and load the catalog from a remote URL instead of a local file. See [Standalone Gateway Deployment](#11.1) for details.

Sources: [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/feature.go:20-23]()

---

## Configuration File Relationships

**How configuration files are assembled at gateway startup:**

```mermaid
flowchart TD
    A["gateway run"] --> B["setLegacyDefaults()"]
    B --> C["registry.yaml\n~/.docker/mcp/registry.yaml"]
    B --> D["config.yaml\n~/.docker/mcp/config.yaml"]
    B --> E["tools.yaml\n~/.docker/mcp/tools.yaml"]
    B --> F["docker-mcp.yaml\n~/.docker/mcp/catalogs/"]
    C --> G["loadRegistryWithConfig()"]
    D --> G
    G --> H["Enabled servers + merged config"]
    E --> I["Tool allowlist filtering"]
    F --> J["Server definitions\n(catalog)"]
    H --> K["Gateway\nclient pool"]
    I --> K
    J --> K
```

Sources: [cmd/docker-mcp/commands/gateway.go:125-138](), [cmd/docker-mcp/backup/dump.go:12-56]()

---

## Default Path Resolution

The `setLegacyDefaults` function sets the following defaults when the gateway is not using the profiles/working-set mode:

```
On-host (default):
  --catalog    → docker-mcp.yaml          (relative to ~/.docker/mcp/catalogs/)
  --registry   → registry.yaml            (relative to ~/.docker/mcp/)
  --config     → config.yaml              (relative to ~/.docker/mcp/)
  --tools-config → tools.yaml             (relative to ~/.docker/mcp/)

In-container (DOCKER_MCP_IN_CONTAINER=1):
  --catalog    → https://desktop.docker.com/mcp/catalog/v2/catalog.yaml
  (registry, config, tools-config are not defaulted)
```

All of these defaults can be overridden via CLI flags. Multiple files of each type can be supplied; they are merged in the order provided.

Sources: [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/gateway.go:109-111]()

---

## Catalog Path Precedence

When determining which catalog files to load, the gateway applies this priority order:

```mermaid
flowchart LR
    D["Default catalogs\n(--catalog flag)"] --> M["buildUniqueCatalogPaths()"]
    C["Configured catalogs\n(catalog management system)"] --> M
    A["Additional catalogs\n(--additional-catalog flag)"] --> M
    M --> R["Final ordered\ncatalog list\n(duplicates removed)"]
```

Sources: [cmd/docker-mcp/commands/gateway.go:125-134](), [cmd/docker-mcp/commands/gateway_test.go:171-227]()

---

## Configuration Files

Detailed format documentation for each file is in the child pages of this section:

- **[registry.yaml](#13.3)** — Stores the list of servers the user has enabled via `docker mcp server enable`. Each entry maps a server name to its image or remote reference.
- **[config.yaml](#13.4)** — Stores per-server configuration key-value pairs. Values here are merged with registry entries before the gateway starts backend containers.
- **[tools.yaml](#13.5)** — Defines tool allowlists. When present for a server, the gateway filters out any tool not in the allowlist.
- **[catalog.yaml](#13.6)** — Defines available MCP servers that users can enable.
- **[Profile Database Schema](#13.7)** — Documents the SQLite schema used in modern mode for profiles and catalogs.

---

## Feature Flags

Feature flags are stored in the Docker CLI configuration file at `~/.docker/config.json` under the `features` key. They are read at gateway startup.

**Storage format in `~/.docker/config.json`:**

```json
{
  "features": {
    "dynamic-tools": "enabled",
    "oauth-interceptor": "enabled",
    "mcp-oauth-dcr": "disabled"
  }
}
```

**Available feature flags:**

| Feature Flag | Default | Description |
|---|---|---|
| `oauth-interceptor` | disabled | Intercepts GitHub OAuth 401 responses and provides OAuth URLs automatically |
| `mcp-oauth-dcr` | **enabled** | Dynamic Client Registration for OAuth — auto-registers public OAuth clients |
| `dynamic-tools` | **enabled** | Exposes built-in management tools (`mcp-find`, `mcp-add`, `mcp-remove`) |
| `tool-name-prefix` | disabled | Prefixes every tool name with its server name (e.g., `github:search`) |
| `use-embeddings` | disabled | Enables vector similarity search for tool discovery |
| `profiles` | disabled | Enables `docker mcp profile` commands (CE mode only) |

Feature flags are managed via `docker mcp feature enable <name>` and `docker mcp feature disable <name>`. See [Feature Flags](#13.1) for the detailed reference page.

**Feature flag evaluation flow:**

```mermaid
flowchart TD
    CF["~/.docker/config.json\nfeatures map"] --> E["isFeatureEnabledFromConfig()"]
    E --> DEF{"Key present\nin map?"}
    DEF -- "No" --> DFLTS{"Default-enabled\nfeature?\nmcp-oauth-dcr\ndynamic-tools"}
    DFLTS -- "Yes" --> TRUE["true"]
    DFLTS -- "No" --> FALSE["false"]
    DEF -- "Yes" --> VAL{"value ==\n'enabled'?"}
    VAL -- "Yes" --> TRUE
    VAL -- "No" --> FALSE
```

Sources: [cmd/docker-mcp/commands/feature.go:57-62](), [cmd/docker-mcp/commands/feature_test.go:42-78](), [cmd/docker-mcp/commands/gateway_test.go:10-51]()

---

## Environment Variables

The following environment variables are recognized by the gateway. Full details are in [Environment Variables](#13.2).

| Variable | Purpose | Default |
|---|---|---|
| `DOCKER_MCP_IN_CONTAINER` | Switches to in-container mode with container-appropriate defaults | unset |
| `CLAUDE_CONFIG_DIR` | Directory for Claude Desktop configuration integration | unset |
| `DOCKER_MCP_METRICS_INTERVAL` | Interval for exporting telemetry metrics | unset |

Sources: [cmd/docker-mcp/commands/gateway.go:33-46]()

---

## Secrets Configuration

The `--secrets` flag controls how the gateway resolves secret values for MCP servers. It accepts a colon-separated list of sources:

| Value | Behavior |
|---|---|
| `docker-desktop` | Reads secrets from Docker Desktop's Secrets Engine |
| `/path/to/.env` | Reads key-value pairs from a `.env` file |
| `docker-desktop:/run/secrets/mcp_secret:/.env` | Checks multiple sources in order (first match wins) |

The on-host default is `docker-desktop`. The in-container default is `docker-desktop:/run/secrets/mcp_secret:/.env`.

Sources: [cmd/docker-mcp/commands/gateway.go:37-60]()

---

## Runtime Configuration (Working Sets / Profiles)

When the `profiles` feature is enabled, the gateway can load configuration from a named working set stored in the SQLite database (`~/.docker/mcp/mcp-toolkit.db`) instead of flat YAML files.

In this mode, the `--profile` flag is mutually exclusive with legacy flags like `--servers`, `--registry`, and `--config`. If no profile is specified and the feature is enabled, it defaults to the `default` profile.

See [Profile Integration with Gateway](#4.7) and [Working Set Concepts](#4.1) for details.

Sources: [cmd/docker-mcp/commands/gateway.go:71-88](), [cmd/docker-mcp/commands/feature.go:90-94]()

---

# Page: Feature Flags

# Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/ls.go](cmd/docker-mcp/client/ls.go)
- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)
- [pkg/desktop/features.go](pkg/desktop/features.go)
- [pkg/features/features.go](pkg/features/features.go)
- [pkg/oauth/credhelper_test.go](pkg/oauth/credhelper_test.go)
- [pkg/oauth/mode.go](pkg/oauth/mode.go)

</details>



Feature flags are configuration settings that enable or disable optional functionality in the Docker MCP Gateway. They provide a mechanism for controlling experimental features, behavioral changes, and mode switches without requiring code changes. Feature flags are particularly important for controlling the migration from legacy file-based configuration to modern profile-based configuration.

For information about environment variables, see [Environment Variables](#13.2). For legacy configuration files, see pages [registry.yaml](#13.3) through [catalog.yaml](#13.6).

## Storage and Format

Feature flags are stored in the Docker CLI configuration file at `~/.docker/config.json` under the `features` field [cmd/docker-mcp/commands/feature.go:21-22](). The configuration file is managed by the Docker CLI and shared across all Docker commands.

**Configuration File Structure:**

```json
{
  "features": {
    "mcp-oauth-dcr": "enabled",
    "dynamic-tools": "enabled",
    "oauth-interceptor": "disabled",
    "tool-name-prefix": "disabled",
    "profiles": "enabled",
    "use-embeddings": "disabled"
  }
}
```

Each feature flag has a string value that can be either `"enabled"` or `"disabled"` [cmd/docker-mcp/commands/feature.go:61-129](). Features not present in the configuration inherit their default values based on the environment (Docker Desktop vs. Standalone/CE).

**Sources:** [cmd/docker-mcp/commands/feature.go:21-22](), [cmd/docker-mcp/commands/feature.go:61-129]()

## Feature Flag Reference

The following table lists all available feature flags, their default values, and their purpose:

| Feature Flag | Default (Desktop) | Default (CE) | Purpose |
|-------------|-------------------|--------------|---------|
| `profiles` | enabled | disabled | Enables profile/working set management with database storage [pkg/features/features.go:61-69]() |
| `dynamic-tools` | enabled | enabled | Enables internal MCP management tools (`mcp-find`, `mcp-add`, `mcp-remove`) [cmd/docker-mcp/commands/gateway_test.go:111-117]() |
| `mcp-oauth-dcr` | enabled | enabled | Enables Dynamic Client Registration (DCR) for automatic OAuth client setup [cmd/docker-mcp/commands/feature_test.go:106-115]() |
| `oauth-interceptor` | disabled | disabled | Enables automatic GitHub OAuth flow interception on 401 errors [cmd/docker-mcp/commands/gateway_test.go:58-62]() |
| `tool-name-prefix` | disabled | disabled | Prefixes all tool names with server name to avoid conflicts [cmd/docker-mcp/commands/feature.go:95-101]() |
| `use-embeddings` | disabled | disabled | Enables vector similarity search for find-tools [cmd/docker-mcp/commands/feature.go:156-160]() |

**Sources:** [pkg/features/features.go:61-69](), [cmd/docker-mcp/commands/gateway_test.go:111-117](), [cmd/docker-mcp/commands/feature_test.go:106-115](), [cmd/docker-mcp/commands/gateway_test.go:58-62](), [cmd/docker-mcp/commands/feature.go:95-101](), [cmd/docker-mcp/commands/feature.go:156-160]()

## Feature Flag Architecture

The following diagram illustrates how feature flags flow from the Docker CLI configuration into the Gateway runtime options.

### Diagram: Feature Configuration Flow
```mermaid
graph TB
    subgraph "Storage_Layer"
        ConfigFile["~/.docker/config.json"]
        FeaturesMap["ConfigFile.Features map[string]string"]
    end
    
    subgraph "CLI_Interface"
        FeatureEnable["featureEnableCommand"]
        FeatureDisable["featureDisableCommand"]
        FeatureList["featureListCommand"]
    end
    
    subgraph "Gateway_Initialization"
        GatewayRun["gatewayCommand.RunE"]
        CheckProfiles["features.IsProfilesFeatureEnabled()"]
        CheckDynamic["isDynamicToolsFeatureEnabled()"]
        CheckOAuthDCR["isMcpOAuthDcrFeatureEnabled()"]
        CheckOAuthInt["isOAuthInterceptorFeatureEnabled()"]
        CheckToolPrefix["isToolNamePrefixFeatureEnabled()"]
        CheckEmbeddings["isUseEmbeddingsFeatureEnabled()"]
    end
    
    subgraph "Gateway_Config_Entity"
        GatewayOptions["gateway.Config struct"]
        UseProfiles["UseProfiles"]
        DynamicTools["DynamicTools"]
        McpOAuthDcrEnabled["McpOAuthDcrEnabled"]
        OAuthInterceptorEnabled["OAuthInterceptorEnabled"]
        ToolNamePrefix["ToolNamePrefix"]
        UseEmbeddings["UseEmbeddings"]
    end
    
    ConfigFile --> FeaturesMap
    
    FeatureEnable --> FeaturesMap
    FeatureDisable --> FeaturesMap
    FeatureList --> FeaturesMap
    
    GatewayRun --> CheckProfiles
    GatewayRun --> CheckDynamic
    GatewayRun --> CheckOAuthDCR
    GatewayRun --> CheckOAuthInt
    GatewayRun --> CheckToolPrefix
    GatewayRun --> CheckEmbeddings
    
    CheckProfiles -.-> GatewayOptions
    CheckDynamic -.-> GatewayOptions
    CheckOAuthDCR -.-> GatewayOptions
    CheckOAuthInt -.-> GatewayOptions
    CheckToolPrefix -.-> GatewayOptions
    CheckEmbeddings -.-> GatewayOptions
    
    GatewayOptions --> UseProfiles
    GatewayOptions --> DynamicTools
    GatewayOptions --> McpOAuthDcrEnabled
    GatewayOptions --> OAuthInterceptorEnabled
    GatewayOptions --> ToolNamePrefix
    GatewayOptions --> UseEmbeddings
```

**Sources:** [cmd/docker-mcp/commands/gateway.go:19-106](), [cmd/docker-mcp/commands/feature.go:14-32](), [pkg/features/features.go:11-15]()

## Feature Flag Details

### profiles

**Default:** Enabled in Docker Desktop, disabled in Community Edition [pkg/features/features.go:61-69]()  
**CLI Flag:** `--profile` in `docker mcp gateway run` [cmd/docker-mcp/commands/gateway.go:78-80]()

Controls the fundamental architecture of the MCP Gateway configuration system. When enabled, the gateway uses database-backed profiles (working sets). When disabled, the gateway uses legacy file-based configuration.

**Implementation Detail:**
The feature state is resolved via the `Features` interface [pkg/features/features.go:11-15](). On Docker Desktop, it probes for the `MCPWorkingSets` flag [pkg/features/features.go:64]().

**Sources:** [pkg/features/features.go:11-15](), [pkg/features/features.go:61-69](), [cmd/docker-mcp/commands/gateway.go:78-80]()

### dynamic-tools

**Default:** Enabled [cmd/docker-mcp/commands/gateway_test.go:111-117]()  
**Runtime Field:** `options.DynamicTools` [cmd/docker-mcp/commands/gateway.go:97]()

Enables three internal MCP tools (`mcp-find`, `mcp-add`, `mcp-remove`) that allow AI clients to manage servers at runtime [cmd/docker-mcp/commands/feature.go:86-88]().

**Automatic Disabling Logic:**
The feature is automatically disabled if the user explicitly configures a specific set of servers via the `--servers` flag (unless `--enable-all-servers` is also used) [cmd/docker-mcp/commands/gateway.go:174-181]().

**Sources:** [cmd/docker-mcp/commands/gateway.go:97](), [cmd/docker-mcp/commands/gateway.go:174-181](), [cmd/docker-mcp/commands/feature.go:83-89]()

### mcp-oauth-dcr

**Default:** Enabled [cmd/docker-mcp/commands/feature_test.go:106-115]()  
**Runtime Field:** `options.McpOAuthDcrEnabled` [cmd/docker-mcp/commands/gateway.go:94]()

Enables Dynamic Client Registration (DCR) for OAuth 2.1 authorization flows with remote MCP servers [cmd/docker-mcp/commands/feature.go:76-82]().

**Catalog Selection Impact:**
This flag determines which Docker catalog version is requested. If enabled, the gateway uses `GetDockerCatalogURL` to potentially select a newer catalog version compatible with DCR [cmd/docker-mcp/commands/gateway.go:108-111]().

**Sources:** [cmd/docker-mcp/commands/gateway.go:94](), [cmd/docker-mcp/commands/gateway.go:108-111](), [cmd/docker-mcp/commands/feature.go:76-82]()

### oauth-interceptor

**Default:** Disabled [cmd/docker-mcp/commands/gateway_test.go:58-62]()  
**Runtime Field:** `options.OAuthInterceptorEnabled` [cmd/docker-mcp/commands/gateway.go:91]()

Enables automatic GitHub OAuth flow interception when 401 Unauthorized errors occur [cmd/docker-mcp/commands/feature.go:72-75]().

**Sources:** [cmd/docker-mcp/commands/gateway.go:91](), [cmd/docker-mcp/commands/feature.go:72-75]()

### tool-name-prefix

**Default:** Disabled [cmd/docker-mcp/commands/feature.go:46]()  
**Runtime Field:** `options.ToolNamePrefix` [cmd/docker-mcp/commands/gateway.go:100]()

When enabled, all tools are automatically prefixed with their server name (e.g., `search` becomes `github:search`) to prevent name conflicts between different MCP servers [cmd/docker-mcp/commands/feature.go:95-101]().

**Sources:** [cmd/docker-mcp/commands/gateway.go:100](), [cmd/docker-mcp/commands/feature.go:95-101]()

### use-embeddings

**Default:** Disabled [cmd/docker-mcp/commands/feature.go:156-160]()  
**Runtime Field:** `options.UseEmbeddings` [cmd/docker-mcp/commands/gateway.go:103]()

Enables vector similarity search for the `mcp-find` tool, allowing semantic discovery of MCP servers [cmd/docker-mcp/commands/gateway.go:103]().

**Sources:** [cmd/docker-mcp/commands/gateway.go:103](), [cmd/docker-mcp/commands/feature.go:156-160]()

## CLI Management

The `docker mcp feature` command group provides the interface for managing these flags.

### Diagram: Feature CLI Command Logic
```mermaid
graph TB
    subgraph "CLI_Execution"
        Cmd["docker mcp feature enable/disable"]
        Validate["isKnownFeature()"]
        GetConfig["dockerCli.ConfigFile()"]
    end

    subgraph "Persistence"
        UpdateMap["configFile.Features[name] = 'enabled'/'disabled'"]
        SaveConfig["configFile.Save()"]
    end

    subgraph "Feature_Registry"
        KnownList["Known Features List"]
        DD_Check["IsRunningInDockerDesktop()"]
    end

    Cmd --> Validate
    Validate --> KnownList
    KnownList --> DD_Check
    Validate -->|Valid| GetConfig
    GetConfig --> UpdateMap
    UpdateMap --> SaveConfig
```

**Key Functions:**
- `featureEnableCommand`: Updates the configuration map to `"enabled"` and persists to disk [cmd/docker-mcp/commands/feature.go:35-107]().
- `featureDisableCommand`: Updates the configuration map to `"disabled"` and persists to disk [cmd/docker-mcp/commands/feature.go:110-140]().
- `isKnownFeature`: Validates the feature name. Note that the `profiles` feature is only "known" when not running in Docker Desktop, as Desktop manages this via its own internal flags [cmd/docker-mcp/commands/feature.go:246-264]().

**Sources:** [cmd/docker-mcp/commands/feature.go:35-140](), [cmd/docker-mcp/commands/feature.go:246-264]()

## Runtime Environment Detection

The Gateway behaves differently depending on whether it is running inside Docker Desktop or as a standalone component (CE Mode).

| Function | File Path | Behavior |
|----------|-----------|----------|
| `IsRunningInDockerDesktop` | [pkg/desktop/features.go:143-172]() | Returns true on Windows/macOS. On Linux, it pings the Desktop backend. |
| `IsCEMode` | [pkg/oauth/mode.go:19-28]() | Returns true if `DOCKER_MCP_USE_CE=true` or if not running in Docker Desktop. |
| `readProfilesFeature` | [pkg/features/features.go:61-69]() | Probes Desktop's `MCPWorkingSets` flag or checks `~/.docker/config.json`. |

**Sources:** [pkg/desktop/features.go:143-172](), [pkg/oauth/mode.go:19-28](), [pkg/features/features.go:61-69]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/feature.go](cmd/docker-mcp/commands/feature.go)
- [cmd/docker-mcp/commands/feature_test.go](cmd/docker-mcp/commands/feature_test.go)
- [cmd/docker-mcp/commands/gateway.go](cmd/docker-mcp/commands/gateway.go)
- [cmd/docker-mcp/commands/gateway_test.go](cmd/docker-mcp/commands/gateway_test.go)
- [cmd/docker-mcp/main.go](cmd/docker-mcp/main.go)
- [docs/generator/reference/docker_mcp_feature_enable.yaml](docs/generator/reference/docker_mcp_feature_enable.yaml)
- [docs/generator/reference/mcp_feature_enable.md](docs/generator/reference/mcp_feature_enable.md)

</details>



This page documents all environment variables used by the Docker MCP Gateway system, including variables that control gateway behavior, container detection, authentication, feature enablement, and telemetry. For general configuration files, see [Configuration Reference](#13). For feature flags configured via CLI, see [Feature Flags](#13.1).

## Overview

The Docker MCP Gateway uses environment variables for three primary purposes:

1.  **Runtime Configuration** - Control gateway behavior and deployment mode.
2.  **Authentication** - Provide tokens and API keys for secure communication.
3.  **Secrets Management** - Load sensitive values from `.env` files for MCP servers.

Environment variables complement file-based configuration and take precedence over default values in certain scenarios. They are particularly important for containerized deployments where configuration files may not be readily available.

## Gateway Runtime Variables

### `DOCKER_MCP_IN_CONTAINER`

**Type:** Boolean (string `"1"` or unset)  
**Default:** Unset  
**Scope:** Gateway runtime

Indicates that the gateway is running inside a container rather than directly on the host. This variable changes default configuration paths and behavior within the `gatewayCommand` function:

| Configuration | On-Host (unset) | In-Container (`"1"`) |
| :--- | :--- | :--- |
| **Secrets Path** | `docker-desktop` | `docker-desktop:/run/secrets/mcp_secret:/.env` |
| **Transport** | `stdio` | `stdio` |
| **CPUs** | `1` | `1` |
| **Memory** | `2Gb` | `2Gb` |
| **Log Calls** | `true` | `true` |
| **Block Secrets** | `true` | `true` |
| **Verbose Logging** | `false` | `true` |
| **Watch Mode** | `true` | `false` |

**Sources:** [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/gateway.go:113-115]()

### `DOCKER_MCP_IN_DIND`

**Type:** Boolean (string `"1"` or unset)  
**Default:** Unset  
**Scope:** Docker-in-Docker deployments

This variable is used to indicate that the gateway is running in Docker-in-Docker mode. While not directly branched upon in the Go source code provided, it is a standard convention in the project's containerized environment for internal tracking.

### `PORT`

**Type:** Integer  
**Default:** `8811` (if transport is not `stdio`)  
**Scope:** Network configuration

Specifies the TCP port the gateway should listen on. If the transport is set to `stdio`, providing a port will result in an error. If the transport is network-based (SSE/HTTP) and no port is provided, it defaults to `8811`.

**Sources:** [cmd/docker-mcp/commands/gateway.go:117-123]()

## Container Behavior Flow

The following diagram illustrates how the `DOCKER_MCP_IN_CONTAINER` variable influences the initialization of `gateway.Config` within the CLI command layer.

**Title: Container Detection Logic in gatewayCommand**
```mermaid
graph TB
    Start["gatewayCommand() Called"]
    CheckEnv{"os.Getenv<br/>'DOCKER_MCP_IN_CONTAINER'"}
    
    subgraph "On-Host Logic [cmd/docker-mcp/commands/gateway.go:48-60]"
        HostDefaults["Set gateway.Config:<br/>• SecretsPath: 'docker-desktop'<br/>• Watch: true<br/>• Verbose: false"]
    end
    
    subgraph "In-Container Logic [cmd/docker-mcp/commands/gateway.go:33-46]"
        ContainerDefaults["Set gateway.Config:<br/>• SecretsPath: 'docker-desktop:/run/secrets/mcp_secret:/.env'<br/>• Watch: false<br/>• Verbose: true"]
    end
    
    Start --> CheckEnv
    CheckEnv -->|"unset"| HostDefaults
    CheckEnv -->|"== '1'"| ContainerDefaults
    HostDefaults --> ProfileCheck["Check features.IsProfilesFeatureEnabled()"]
    ContainerDefaults --> ProfileCheck
```

**Sources:** [cmd/docker-mcp/commands/gateway.go:33-65]()

## Authentication Variables

### `MCP_GATEWAY_AUTH_TOKEN`

**Type:** String (arbitrary token)  
**Default:** Unset  
**Scope:** SSE and streaming transports

Used to secure the gateway when running with network transports. The gateway validates this token on incoming connections to prevent unauthorized access.

## Feature-Specific Variables

### `OPENAI_API_KEY`

**Type:** String (OpenAI API key)  
**Default:** Unset  
**Scope:** Embeddings feature

Required when the `use-embeddings` feature is enabled. This key is used to generate vector embeddings for semantic search in tools like `mcp-find`.

**Usage:**
1. Enable the feature: `docker mcp feature enable use-embeddings`
2. Set the environment variable: `export OPENAI_API_KEY="sk-..."`
3. Run the gateway: `docker mcp gateway run`

**Sources:** [cmd/docker-mcp/commands/feature.go:156](), [cmd/docker-mcp/commands/gateway.go:102-103]()

## Secrets Management Variables

The gateway supports loading secrets for MCP servers. The location of these secrets is determined by the `SecretsPath` in `gateway.Config`, which is influenced by the environment.

### Secrets Path Format

The gateway processes the `SecretsPath` (often set via the `--secrets` flag or environment-based defaults) to resolve sensitive values.

| Format | Description |
| :--- | :--- |
| `docker-desktop` | Use Docker Desktop's native secrets API. |
| `docker-desktop:<mount>:<fallback>` | Use secrets mount with a file fallback (e.g., `/.env`). |
| `<path>` | Direct path to a `.env` file. |

**Sources:** [cmd/docker-mcp/commands/gateway.go:37-50]()

## Environment to Code Mapping

This diagram maps the high-level environment concepts to the internal data structures and functions in the codebase.

**Title: Environment Variable Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Environment Space"
        ENV_CONTAINER["DOCKER_MCP_IN_CONTAINER"]
        ENV_PORT["PORT"]
    end
    
    subgraph "Code Entity Space (cmd/docker-mcp/commands/gateway.go)"
        FUNC_GW["gatewayCommand()"]
        STRUCT_CFG["gateway.Config"]
        OPT_WATCH["options.Watch"]
        OPT_PORT["options.Port"]
        OPT_SECRETS["options.SecretsPath"]
    end
    
    ENV_CONTAINER -.->|"Influences defaults in"| FUNC_GW
    FUNC_GW -->|"Populates"| STRUCT_CFG
    STRUCT_CFG --> OPT_WATCH
    STRUCT_CFG --> OPT_SECRETS
    ENV_PORT -.->|"Overrides"| OPT_PORT
```

**Sources:** [cmd/docker-mcp/commands/gateway.go:33-60](), [cmd/docker-mcp/commands/gateway.go:117-123]()

## Variable Precedence

When multiple configuration sources are available, the gateway follows this precedence order (highest to lowest):

1.  **Command-line flags**: Explicit flags like `--port` or `--servers` override everything else. [cmd/docker-mcp/commands/gateway.go:187-210]()
2.  **Environment variables**: Variables like `DOCKER_MCP_IN_CONTAINER` set the initial state of the `options` struct. [cmd/docker-mcp/commands/gateway.go:33-60]()
3.  **Feature Flags**: Settings in `~/.docker/config.json` (managed via `docker mcp feature`) determine specific operational modes like `dynamic-tools` or `use-profiles`. [cmd/docker-mcp/commands/feature.go:57-66]()
4.  **Default values**: Built-in defaults (e.g., `Port: 8811`). [cmd/docker-mcp/commands/gateway.go:122]()

## Best Practices

1.  **Container Deployment**: When building custom images, ensure `DOCKER_MCP_IN_CONTAINER=1` is set in the environment to trigger appropriate pathing for secrets and logging.
2.  **Port Management**: Avoid setting `PORT` if using `stdio` transport, as the gateway will fail to start.
3.  **Feature Control**: Use the `docker mcp feature` commands to persist feature states in `config.json` rather than relying on ephemeral environment variables where possible.

**Sources:** [cmd/docker-mcp/commands/gateway.go:117-120](), [cmd/docker-mcp/commands/feature.go:15-32]()

---

# Page: registry.yaml

# registry.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



This page documents the `registry.yaml` file: its location, format, data model, and how it is read, written, and consumed by the gateway and CLI. This file is specifically concerned with *which* servers are enabled in legacy (file-based) mode. For per-server configuration values (environment variables, tokens, etc.) see [config.yaml](13.4). For the catalog that defines what servers are *available* to enable, see [catalog.yaml](13.6).

---

## Purpose

`registry.yaml` is the persistent record of which MCP servers the user has enabled. It is the primary input to the gateway when loading servers in file-based configuration mode, and it is mutated by `docker mcp server enable` and `docker mcp server disable`. 

In modern mode (where the `profiles` feature is enabled), this file is bypassed in favor of the SQLite database schema.

Sources: [cmd/docker-mcp/commands/server.go:28-34](), [cmd/docker-mcp/server/enable.go:26-31]()

---

## Default Location

| Mode | Path |
|---|---|
| Standard | `~/.docker/mcp/registry.yaml` |
| Windows | `%USERPROFILE%\.docker\mcp\registry.yaml` |

The file is created automatically on the first `docker mcp server enable` invocation or on a `docker mcp server ls` call if it does not yet exist.

Sources: [cmd/docker-mcp/server/server_test.go:31-41]()

---

## File Format

`registry.yaml` uses a single top-level key `registry` whose value is a mapping of server names to `Tile` objects.

```yaml
registry:
  github-official:
    ref: ""
  duckduckgo:
    ref: ""
  git:
    ref: ""
```

### Fields

| Field | Type | Description |
|---|---|---|
| `registry` | map | Top-level key; the value is a map of server name → `config.Tile` |
| `<server-name>` | string key | The logical server name, must match a name in the active catalog |
| `ref` | string | Optional image reference override; empty string means use the catalog default |

> **Note on `Config`:** Although the `config.Tile` struct has a `Config` field, `registry.yaml` is **not** the source of truth for configuration values. The logic in `loadRegistryWithConfig` explicitly overwrites any config found in the registry with values from `config.yaml`.

Sources: [cmd/docker-mcp/server/registry_config.go:12-13](), [cmd/docker-mcp/server/registry_config.go:41-49](), [cmd/docker-mcp/server/server_test.go:45-53]()

---

## Data Model

The following diagram bridges the physical file to the internal Go structures used during the `server ls` and `server enable` operations.

**Natural Language to Code Entity Space: Registry Loading**

```mermaid
flowchart LR
    subgraph "File Space"
        registryyaml["registry.yaml\n(~/.docker/mcp/registry.yaml)"]
    end

    subgraph "Code Entity Space (pkg/config)"
        ReadRegistry["config.ReadRegistry()"]
        ParseRegistryConfig["config.ParseRegistryConfig()"]
        RegistryStruct["config.Registry\n(Servers map[string]Tile)"]
        TileStruct["config.Tile\n(Ref string, Config map)"]
    end

    registryyaml --> ReadRegistry
    ReadRegistry --> ParseRegistryConfig
    ParseRegistryConfig --> RegistryStruct
    RegistryStruct --> TileStruct
```

Sources: [cmd/docker-mcp/server/enable.go:28-33](), [cmd/docker-mcp/server/registry_config.go:14-22]()

---

## Reading the File

The file is read through two functions in the `pkg/config` package:

1. `config.ReadRegistry(ctx, docker)`: Reads raw YAML bytes; handles fallback to a Docker volume if the local file is missing.
2. `config.ParseRegistryConfig(yaml)`: Unmarshals the bytes into a `config.Registry` struct.

The `config.Registry` type exposes a `ServerNames()` method used by the `List` function in `cmd/docker-mcp/server/ls.go` when iterating over enabled servers to display their status.

Sources: [cmd/docker-mcp/server/enable.go:28-33](), [cmd/docker-mcp/server/ls.go:37-40](), [cmd/docker-mcp/server/ls.go:83]()

---

## Writing the File

When servers are enabled or disabled, the `update` function in `cmd/docker-mcp/server/enable.go` reconstructs and rewrites the file:

1. **Read**: Current `registry.yaml` via `config.ReadRegistry`.
2. **Validate**: Cross-reference with `catalog.GetWithOptions`. Keep only servers still present in the catalog.
3. **Mutate**: Add new server names (from `add` slice) or remove existing ones (from `remove` slice).
4. **OAuth Registration**: If `mcp-oauth-dcr` is enabled, the system registers providers for "lazy setup" via `pkgoauth.RegisterProviderForLazySetup`.
5. **Encode**: Re-encode using `yaml.NewEncoder` with a 2-space indent.
6. **Persist**: Write via `config.WriteRegistry(bytes)`.

**Lifecycle diagram for enable/disable:**

```mermaid
sequenceDiagram
    participant CLI as "docker mcp server enable/disable"
    participant update as "server.update()"
    participant cfgpkg as "pkg/config"
    participant oauth as "pkg/oauth"
    participant catalog as "pkg/catalog"
    participant fs as "registry.yaml"

    CLI->>update: "Enable(ctx, args)"
    update->>cfgpkg: "config.ReadRegistry()"
    cfgpkg->>fs: "read file"
    fs-->>cfgpkg: "raw bytes"
    update->>catalog: "catalog.GetWithOptions()"
    catalog-->>update: "catalog data"
    Note over update: "Prune servers missing from catalog.<br/>Add/remove requested names."
    opt OAuth Check
        update->>oauth: "RegisterProviderForLazySetup()"
    end
    update->>cfgpkg: "config.WriteRegistry(bytes)"
    cfgpkg->>fs: "write file"
```

Sources: [cmd/docker-mcp/server/enable.go:26-122](), [cmd/docker-mcp/commands/server.go:192-198]()

---

## Relationship to config.yaml

`registry.yaml` and `config.yaml` are merged at runtime by `loadRegistryWithConfig`. This function ensures that `config.yaml` remains the single source of truth for configuration values.

**Code Entity Space: Config Merging**

```mermaid
flowchart TD
    subgraph "Storage"
        regfile["registry.yaml\n(enabled servers)"]
        cfgfile["config.yaml\n(user config values)"]
    end

    subgraph "Logic: server/registry_config.go"
        loadReg["loadRegistryWithConfig()"]
        parseReg["config.ParseRegistryConfig()"]
        parseCfg["config.ParseConfig()"]
    end

    regfile --> parseReg
    cfgfile --> parseCfg
    parseReg --> loadReg
    parseCfg --> loadReg
    
    loadReg --> result["config.Registry\n(with Tile.Config injected)"]
```

The merge logic iterates through `registry.Servers` and populates the `Tile.Config` field if a matching key exists in the `userConfig` map parsed from `config.yaml`.

Sources: [cmd/docker-mcp/server/registry_config.go:14-51]()

---

## Catalog Validation on Write

Before writing, the `update` function performs a pruning step. Servers present in the existing `registry.yaml` but absent from the current `catalog` are removed. This ensures that the registry does not contain references to servers that are no longer available in the system catalog.

Sources: [cmd/docker-mcp/server/enable.go:47-54](), [cmd/docker-mcp/server/server_test.go:115-125]()

---

## Configuration Status Calculation

When listing servers from `registry.yaml`, the system calculates the configuration status (`none`, `required`, `partial`, `done`) by comparing the requirements in the catalog against the state in `registry.yaml` (and its merged `config.yaml` values).

*   **Secrets**: Checked via `getConfiguredSecretNames` which queries `secret.GetSecrets`.
*   **OAuth**: Checked via `authClient.ListOAuthApps`.
*   **Config**: Validated via `validateConfigRequirements` which flattens nested maps into dot-notation for comparison.

Sources: [cmd/docker-mcp/server/ls.go:17-34](), [cmd/docker-mcp/server/ls.go:107-178](), [cmd/docker-mcp/server/registry_config.go:147-191]()

---

## CLI Commands That Affect registry.yaml

| Command | Effect | Implementation |
|---|---|---|
| `docker mcp server enable <name>` | Adds `<name>` to `registry.yaml` | `server.Enable()` |
| `docker mcp server disable <name>` | Removes `<name>` from `registry.yaml` | `server.Disable()` |
| `docker mcp server reset` | Clears `registry.yaml` entirely | `config.WriteRegistry(nil)` |
| `docker mcp server ls` | Reads `registry.yaml`; creates it if absent | `server.List()` |

Sources: [cmd/docker-mcp/commands/server.go:139-198](), [cmd/docker-mcp/server/enable.go:18-24]()

---

# Page: config.yaml

# config.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [cmd/docker-mcp/commands/server.go](cmd/docker-mcp/commands/server.go)
- [cmd/docker-mcp/server/enable.go](cmd/docker-mcp/server/enable.go)
- [cmd/docker-mcp/server/ls.go](cmd/docker-mcp/server/ls.go)
- [cmd/docker-mcp/server/registry_config.go](cmd/docker-mcp/server/registry_config.go)
- [cmd/docker-mcp/server/secret_config.go](cmd/docker-mcp/server/secret_config.go)
- [cmd/docker-mcp/server/server_test.go](cmd/docker-mcp/server/server_test.go)
- [docs/generator/reference/docker_mcp_server_enable.yaml](docs/generator/reference/docker_mcp_server_enable.yaml)
- [docs/generator/reference/mcp_server_enable.md](docs/generator/reference/mcp_server_enable.md)

</details>



This page documents the `config.yaml` configuration file structure used for per-server configuration values in legacy mode. It explains the file's role as the single source of truth for server settings, its default location, and how it participates in the configuration merge flow within the `loadRegistryWithConfig` function.

---

## Purpose

`config.yaml` is the **single source of truth** for all per-server configuration values (e.g., API endpoints, usernames, and flags). It is explicitly separate from `registry.yaml`, which only records which servers are currently enabled. The implementation in `loadRegistryWithConfig` ensures that any configuration values accidentally present in `registry.yaml` are ignored in favor of `config.yaml`.

> IMPORTANT: config.yaml is the single source of truth for all config values. We completely ignore any Config values that may exist in registry.yaml.

[cmd/docker-mcp/server/registry_config.go:12-13]()

---

## File Location

The configuration file is stored in the user's Docker MCP configuration directory.

| Environment | Default Path |
|---|---|
| Linux / macOS | `~/.docker/mcp/config.yaml` |
| Windows | `%USERPROFILE%\.docker\mcp\config.yaml` |

The path is derived from the user home directory, as validated in test fixtures that initialize the environment using `t.TempDir()` and `filepath.Join(home, ".docker/mcp/config.yaml")`.

[cmd/docker-mcp/server/server_test.go:147-152]()
[cmd/docker-mcp/server/server_test.go:273-278]()

---

## File Format

The file uses YAML syntax. The top-level keys are **server names**. Each value is a map containing the configuration keys and values specific to that server.

```yaml
# ~/.docker/mcp/config.yaml

atlassian:
  confluence:
    url: https://my-org.atlassian.net/wiki
    username: admin@example.com
  jira:
    url: https://my-org.atlassian.net

github-official:
  api_token: ghp_xxxxxxxxxxxxxxxx
```

The internal parser converts this into a `map[string]map[string]any`. The outer key is the server name, and the inner map represents the server's configuration object. Nested structures are supported and are resolved using dot-notation (e.g., `atlassian.confluence.url`) during validation and CLI operations.

[cmd/docker-mcp/server/registry_config.go:31-39]()
[cmd/docker-mcp/server/registry_config.go:125-144]()

---

## Implementation: `loadRegistryWithConfig`

The function `loadRegistryWithConfig` in `cmd/docker-mcp/server/registry_config.go` is the primary entry point for loading configuration. It orchestrates the reading of both `registry.yaml` and `config.yaml` to build a complete view of the active MCP environment.

**Configuration Loading Sequence:**

```mermaid
sequenceDiagram
    participant caller as "Caller (List, Inspect, etc.)"
    participant fn as "loadRegistryWithConfig"
    participant cfgpkg as "pkg/config"
    participant regfile as "registry.yaml"
    participant cfgfile as "config.yaml"

    caller->>fn: "call loadRegistryWithConfig(ctx, docker)"
    fn->>cfgpkg: "config.ReadRegistry(ctx, docker)"
    cfgpkg->>regfile: "read raw bytes"
    regfile-->>cfgpkg: "YAML content"
    cfgpkg-->>fn: "registryYAML bytes"
    fn->>cfgpkg: "config.ParseRegistryConfig(registryYAML)"
    cfgpkg-->>fn: "config.Registry struct"
    
    fn->>cfgpkg: "config.ReadConfig(ctx, docker)"
    cfgpkg->>cfgfile: "read raw bytes"
    cfgfile-->>cfgpkg: "YAML content"
    cfgpkg-->>fn: "userConfigYAML bytes"
    fn->>cfgpkg: "config.ParseConfig(userConfigYAML)"
    cfgpkg-->>fn: "map[string]map[string]any"
    
    fn->>fn: "Merge: For each server in Registry.Servers, \nattach matching entry from userConfig"
    fn-->>caller: "config.Registry (merged), userConfig map, error"
```

Sources: [cmd/docker-mcp/server/registry_config.go:14-52]()

**Merge Logic Details:**
For every server defined in `registry.yaml`, the function performs a lookup in the `userConfig` map. If found, the `config.Tile.Config` field is populated with the user's specific settings. If not found, it is set to `nil`.

[cmd/docker-mcp/server/registry_config.go:41-49]()

---

## Config Status Validation

The Gateway tracks whether a server has all its required configuration fields set. This status is displayed in `docker mcp server ls` and is calculated by `validateConfigRequirements`.

| `ConfigStatus` | Display String | Meaning |
|---|---|---|
| `ConfigStatusNone` | `-` | No configuration required by server schema |
| `ConfigStatusRequired` | `▲ required` | Required fields exist but none are provided |
| `ConfigStatusPartial` | `◐ partial` | Some required fields are provided, others are missing |
| `ConfigStatusDone` | `✓ done` | All required fields from the schema are provided |

[cmd/docker-mcp/server/ls.go:19-24]()
[cmd/docker-mcp/server/ls.go:184-197]()

### Data Flow: Schema Validation

The system compares the user's `config.yaml` against the `Config` requirements defined in the server's catalog entry.

```mermaid
flowchart TD
    Catalog["Catalog Server Definition\n(server.Config schema)"]
    ConfigYAML["config.yaml\n(User Values)"]
    
    subgraph Validation ["server/registry_config.go"]
        collectFields["collectFields()\n(Extract schema keys)"]
        flattenMap["flattenMap()\n(Convert user map to dot-notation)"]
        compare["validateConfigRequirements()\n(Check key existence & isEmptyValue)"]
    end
    
    Status["ConfigStatus\n(None/Required/Partial/Done)"]
    
    Catalog --> collectFields
    ConfigYAML --> flattenMap
    collectFields --> compare
    flattenMap --> compare
    compare --> Status
```

Sources: [cmd/docker-mcp/server/registry_config.go:147-191](), [cmd/docker-mcp/server/ls.go:170-175]()

### Nested Key Resolution
To support complex configurations, the system uses dot-notation for keys.
- **Flattening**: `flattenMap` converts `{"a": {"b": "val"}}` into `{"a.b": "val"}`. [cmd/docker-mcp/server/registry_config.go:125-144]()
- **Empty Checks**: `isEmptyValue` treats empty strings, `nil`, or empty maps as missing configuration. [cmd/docker-mcp/server/registry_config.go:105-121]()

---

## Configuration Backup and Restore

The `config.yaml` file is included in the system's backup and restore operations.

- **Dump**: `backup.Dump` reads the configuration using `config.ReadConfig` and includes it in the `Backup` struct. [cmd/docker-mcp/backup/dump.go:12-16]()
- **Restore**: `backup.Restore` takes the string content from the backup and writes it back to disk using `config.WriteConfig`. [cmd/docker-mcp/backup/restore.go:17-19]()

---

## Relationship to Other Files

In legacy mode, configuration is partitioned across several YAML files:

| File | Purpose | Code Entity |
|---|---|---|
| `registry.yaml` | Tracks which servers are enabled | `config.Registry` |
| `config.yaml` | Stores per-server settings/values | `map[string]map[string]any` |
| `tools.yaml` | Stores tool allowlists | `config.ReadTools` |
| `catalog.yaml` | Defines server capabilities and schemas | `catalog.Catalog` |

Sources: [cmd/docker-mcp/backup/types.go:3-9](), [cmd/docker-mcp/server/registry_config.go:14-34]()

---

# Page: tools.yaml

# tools.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cmd/docker-mcp/secret-management/secret/secret_test.go](cmd/docker-mcp/secret-management/secret/secret_test.go)
- [cmd/docker-mcp/tools/enable.go](cmd/docker-mcp/tools/enable.go)
- [cmd/docker-mcp/tools/tools_test.go](cmd/docker-mcp/tools/tools_test.go)

</details>



This page documents the `tools.yaml` file: its format, location, the semantics of tool allowlisting, and how the gateway applies tool filtering when serving tools to AI clients. This file controls which tools from each MCP server are exposed through the gateway.

For managing tool allowlists within named profiles (the working set system), see [Profile and Working Set Management](#4). For general gateway configuration flags including `--tools-config`, see [Gateway Commands](#12.1).

---

## Purpose

The gateway aggregates tools from all enabled MCP backend servers and re-exposes them to AI clients. By default, every tool discovered from every server is forwarded. The `tools.yaml` file introduces a per-server **allowlist**: only tools named in the list are exposed. Tools absent from the list are filtered out before the gateway returns the `listTools` response.

---

## File Location

The file is provided to the gateway at startup using the `--tools-config` flag:

```bash
docker mcp gateway run --tools-config ~/.docker/mcp/tools.yaml
```

There is no fixed default path; the flag must be set explicitly to activate tool filtering. If the flag is omitted, all discovered tools are exposed without filtering.

---

## File Format

The file is a YAML document where the top-level keys are server names. Each value is a list of tool name strings.

```yaml
# tools.yaml
duckduckgo:
  - search_duckduckgo
  - other_tool

github:
  - create_pull_request
  - list_pull_requests
```

### Allowlist Semantics

The gateway uses the `tools.yaml` file to populate a `ServerTools` map where keys are server names and values are slices of enabled tool names [cmd/docker-mcp/tools/enable.go:138-140]().

| Value in file | Meaning |
|---|---|
| Key absent (server not listed) | All tools from that server are exposed |
| `server-name: []` | No tools from that server are exposed |
| `server-name: [tool1, tool2]` | Only `tool1` and `tool2` are exposed |

Sources: [cmd/docker-mcp/tools/enable.go:49-147](), [cmd/docker-mcp/tools/tools_test.go:19-31]()

---

## How Tool Filtering Is Applied

When the gateway configuration is updated via the CLI, it reads the existing `tools.yaml` using `config.ReadTools` [cmd/docker-mcp/tools/enable.go:50](), parses it into a `ToolsConfig` struct [cmd/docker-mcp/tools/enable.go:55](), and performs an intersection with the server's capabilities found in the catalog [cmd/docker-mcp/tools/enable.go:60]().

**Data flow: Tool discovery to filtered exposure**

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["catalog.Catalog"] -- "Get(ctx)" --> B["mcpCatalog"]
        C["config.ReadTools"] --> D["toolsYAML"]
        D -- "ParseToolsConfig" --> E["toolsConfig"]
    end

    subgraph "Logic Flow"
        B & E --> F["update() function"]
        F -- "validateToolExistsInServer" --> G{"Is tool valid?"}
        G -- "Yes" --> H["Append to ServerTools map"]
        H -- "yaml.NewEncoder" --> I["WriteTools()"]
    end

    I --> J["tools.yaml on disk"]
```

Sources: [cmd/docker-mcp/tools/enable.go:49-147](), [cmd/docker-mcp/tools/tools_test.go:109-121]()

---

## Tool Management Operations

The `tools` package provides `Enable` and `Disable` functions to programmatically modify the `tools.yaml` file.

### Enable Operation
The `Enable` function [cmd/docker-mcp/tools/enable.go:21-23]() adds tools to the allowlist. If a `serverName` is not provided, the gateway attempts to auto-discover the correct server by searching all servers in the catalog for a tool with a matching name via `findServerByTool` [cmd/docker-mcp/tools/enable.go:25-34]().

### Disable Operation
The `Disable` function [cmd/docker-mcp/tools/enable.go:17-19]() removes tools from the allowlist. If the server was previously in an "all-enabled" state (not present in `tools.yaml`), the gateway first populates the list with all available tools from the catalog *except* the one being disabled [cmd/docker-mcp/tools/enable.go:105-118]().

**Tool State Transition Logic**

```mermaid
flowchart TD
    Start["update(add, remove, serverName)"] --> Read["Read & Parse tools.yaml"]
    Read --> Catalog["Fetch mcpCatalog"]
    
    subgraph "Addition Loop"
        Add["For each tool in 'add'"] --> Target{"serverName provided?"}
        Target -- "No" --> Find["findServerByTool(catalog, tool)"]
        Target -- "Yes" --> Validate["validateToolExistsInServer"]
        Find & Validate --> Exist{"Already enabled?"}
        Exist -- "No" --> Append["Append to toolsConfig.ServerTools[target]"]
    end

    subgraph "Removal Loop"
        Rem["For each tool in 'remove'"] --> State{"Server in tools.yaml?"}
        State -- "No" --> Populate["Load all tools from Catalog\nExcluding the 'remove' target"]
        State -- "Yes" --> Filter["Filter existing list\nExcluding the 'remove' target"]
    end

    Append & Populate & Filter --> Sort["Sort tool names alphabetically"]
    Sort --> Write["WriteTools(encodedYAML)"]
```

Sources: [cmd/docker-mcp/tools/enable.go:49-147](), [cmd/docker-mcp/tools/tools_test.go:178-191]()

---

## Validation and Error Handling

The system enforces strict validation against the `catalog.Catalog`:
1. **Server Validation**: If a `serverName` is specified, it must exist in the catalog [cmd/docker-mcp/tools/enable.go:37-39]().
2. **Tool Validation**: The specified tool must belong to the target server [cmd/docker-mcp/tools/enable.go:41-46]().
3. **Auto-Discovery**: When `serverName` is empty, the tool must exist in exactly one server in the catalog. If it is not found anywhere, an error is returned [cmd/docker-mcp/tools/enable.go:33]().

Sources: [cmd/docker-mcp/tools/enable.go:25-47](), [cmd/docker-mcp/tools/tools_test.go:95-107]()

---

## YAML Serialization Details

The gateway uses `gopkg.in/yaml.v3` for serialization. It configures the encoder with a 2-space indent [cmd/docker-mcp/tools/enable.go:137](). Tool names within each server entry are automatically sorted alphabetically before writing to disk to ensure stable configuration files [cmd/docker-mcp/tools/enable.go:131-133]().

Example output after `Enable(ctx, docker, []string{"search"}, "ddg")`:
```yaml
ddg:
  - search
```

Sources: [cmd/docker-mcp/tools/enable.go:131-143](), [cmd/docker-mcp/tools/tools_test.go:162-176]()

---

## Related Pages

- [catalog.yaml](#13.6) — Defines the source of truth for tool definitions used during validation.
- [registry.yaml](#13.3) — Controls which servers are active; `tools.yaml` filters tools within those active servers.
- [Tools Commands](#12.5) — CLI reference for `docker mcp tools` which interacts with these configurations.

---

# Page: catalog.yaml

# catalog.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/backup/dump.go](cmd/docker-mcp/backup/dump.go)
- [cmd/docker-mcp/backup/restore.go](cmd/docker-mcp/backup/restore.go)
- [cmd/docker-mcp/backup/types.go](cmd/docker-mcp/backup/types.go)
- [examples/remote_mcp/catalog.yaml](examples/remote_mcp/catalog.yaml)

</details>



## Purpose and Scope

The `catalog.yaml` structure defines the schema for **legacy file-based catalogs**. This system is primarily used when the `profiles` feature flag is disabled (the default state for Docker Desktop Community Edition). In this mode, the Gateway manages collections of MCP servers through a combination of a central registry file (`catalog.json`) and individual YAML definition files stored in the `catalogs/` directory.

The legacy system consists of:
- **`catalog.json`**: A central registry tracking metadata and source URLs for all installed catalogs [[cmd/docker-mcp/catalog/config.go:10-18]]().
- **`catalogs/<name>.yaml`**: Individual files containing the full technical specifications for MCP servers, including execution parameters, environment variables, and tool definitions [[cmd/docker-mcp/catalog/catalog.go:12-20]]().

**Sources:** [[cmd/docker-mcp/catalog/config.go:1-18]](), [[cmd/docker-mcp/catalog/catalog.go:1-20]](), [[pkg/catalog/types.go:7-13]]()

---

## File Locations and Management

The legacy catalog system resides within the Docker MCP configuration directory (typically `~/.docker/mcp/`).

```mermaid
graph TB
    subgraph "Legacy Catalog Storage [FileSystem]"
        HomeDir["~/.docker/mcp/"]
        Registry["catalog.json [Registry Index]"]
        CatDir["catalogs/ [Catalog Storage]"]
        
        HomeDir --> Registry
        HomeDir --> CatDir
        
        CatDir --> DockerCat["docker-mcp.yaml [Official Catalog]"]
        CatDir --> CustomCat1["user-defined.yaml"]
    end
    
    subgraph "Code Entities"
        ReadConfig["catalog.ReadConfig()"]
        WriteConfig["catalog.WriteConfig()"]
        ReadCatFile["config.ReadCatalogFile()"]
    end

    Registry -.-> ReadConfig
    Registry -.-> WriteConfig
    CatDir -.-> ReadCatFile
```
**Diagram: Legacy Catalog File System and Code Interaction**

| File | Purpose | Management Logic |
|------|---------|------------------|
| `catalog.json` | Index of available catalogs and update timestamps | `catalog.ReadConfig()` / `catalog.WriteConfig()` [[cmd/docker-mcp/catalog/config.go:20-77]]() |
| `catalogs/docker-mcp.yaml` | Official Docker-provided servers | Managed via `catalog.Update()` [[cmd/docker-mcp/catalog/update.go:58-80]]() |
| `catalogs/*.yaml` | User-defined or imported catalogs | Created via `catalog.Import()` or `catalog.Create()` [[cmd/docker-mcp/catalog/import.go:46-116]]() |

**Sources:** [[cmd/docker-mcp/catalog/config.go:20-77]](), [[cmd/docker-mcp/catalog/catalog.go:12-20]](), [[cmd/docker-mcp/catalog/update.go:58-80]]()

---

## Catalog Registry (catalog.json)

The `catalog.json` file serves as the inventory for the legacy system. It maps catalog names to their metadata and remote source URLs.

### Data Structures

```go
// From cmd/docker-mcp/catalog/config.go
type Config struct {
    Catalogs map[string]Catalog `json:"catalogs"`
}

type Catalog struct {
    DisplayName string `json:"displayName"`
    URL         string `json:"url,omitempty"`
    LastUpdate  string `json:"lastUpdate,omitempty"`
}
```

### Official Catalog Versioning
The Gateway dynamically selects the official catalog URL based on the `mcp-oauth-dcr` feature flag:
- **v2**: Used when OAuth Dynamic Client Registration is disabled [[cmd/docker-mcp/catalog/catalog.go:11-32]]().
- **v3**: Used when OAuth Dynamic Client Registration is enabled [[cmd/docker-mcp/catalog/catalog.go:11-32]]().

**Sources:** [[cmd/docker-mcp/catalog/config.go:10-18]](), [[cmd/docker-mcp/catalog/catalog.go:11-32]]()

---

## Individual Catalog YAML Structure

Each file in the `catalogs/` directory follows the `topLevel` structure, which acts as a container for multiple server definitions.

### Top-Level Schema

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Internal identifier for the catalog [[pkg/catalog/types.go:10]](). |
| `displayName` | string | Human-readable name displayed in UI/CLI [[pkg/catalog/types.go:11]](). |
| `registry` | `map[string]Server` | A map where keys are server IDs and values are `catalog.Server` objects [[pkg/catalog/types.go:12]](). |

**Sources:** [[pkg/catalog/types.go:9-13]]()

---

## Server Definition Schema (catalog.Server)

The `catalog.Server` struct is the core entity defining how an MCP server is executed and configured.

```mermaid
classDiagram
    class Server {
        +String Name
        +String Type
        +String Image
        +String Description
        +String[] Command
        +Env[] Env
        +Secret[] Secrets
        +Remote Remote
        +OAuth OAuth
    }
    class Remote {
        +String URL
        +String Transport
        +Map Headers
    }
    class OAuth {
        +OAuthProvider[] Providers
        +String[] Scopes
    }
    class Env {
        +String Name
        +String Value
    }
    class Secret {
        +String Name
        +String Env
    }

    Server *-- Remote
    Server *-- OAuth
    Server *-- Env
    Server *-- Secret
```
**Diagram: catalog.Server Internal Structure**

### Execution Types
The `type` field determines the transport and execution environment:
- `server`: Standard Docker container execution [[pkg/catalog/types.go:19]]().
- `remote`: Connection to an external MCP endpoint via SSE or HTTP [[pkg/catalog/types.go:19]]().
- `poci`: Portable OCI container (legacy format) [[pkg/catalog/types.go:19]]().

### Configuration Details

| Section | Field | Description |
|---------|-------|-------------|
| **Core** | `image` | Docker image reference for `server` types [[pkg/catalog/types.go:20]](). |
| **Runtime** | `command` | Entrypoint override for the container [[pkg/catalog/types.go:31]](). |
| **Network** | `allowHosts` | Whitelist of hostnames the server can access [[pkg/catalog/types.go:35]](). |
| **Auth** | `secrets` | Mapping of required secrets to environment variables [[pkg/catalog/types.go:26]](). |
| **Remote** | `remote.url` | Endpoint for `type: remote` servers [[pkg/catalog/types.go:72]](). |

**Sources:** [[pkg/catalog/types.go:17-41]](), [[pkg/catalog/types.go:61-86]]()

---

## Backup and Restore Operations

The `catalog.yaml` files and the `catalog.json` registry are critical components of the system backup logic.

### Data Flow for Backup/Restore
The `backup` package handles the serialization of the legacy catalog state.

```mermaid
graph LR
    subgraph "Backup Process [backup.Dump]"
        ReadReg["config.ReadCatalog()"]
        ReadFiles["config.ReadCatalogFile()"]
        JSON["json.Marshal(Backup)"]
        
        ReadReg --> JSON
        ReadFiles --> JSON
    end
    
    subgraph "Restore Process [backup.Restore]"
        Unmarshal["json.Unmarshal()"]
        WriteReg["config.WriteCatalog()"]
        WriteFiles["config.WriteCatalogFile()"]
        Cleanup["config.RemoveCatalogFile()"]
        
        Unmarshal --> WriteReg
        Unmarshal --> WriteFiles
        WriteFiles --> Cleanup
    end
```
**Diagram: Catalog Backup and Restore Data Flow**

- **Dump**: Iterates through all catalogs defined in the registry and reads their corresponding YAML content into a `map[string]string` [[cmd/docker-mcp/backup/dump.go:38-45]]().
- **Restore**: Overwrites the `catalog.json` and writes each YAML file. It also performs a cleanup step to remove local catalog files that were not present in the backup archive [[cmd/docker-mcp/backup/restore.go:36-50]]().

**Sources:** [[cmd/docker-mcp/backup/dump.go:12-56]](), [[cmd/docker-mcp/backup/restore.go:11-53]](), [[cmd/docker-mcp/backup/types.go:3-9]]()

---

## Example: Remote Server Definition

A `catalog.yaml` can define remote servers that do not require local container execution.

```yaml
registry:
  gitmcpmoby:
    remote:
      url: "https://gitmcp.io/moby/moby"
      transport_type: http
```
**Sources:** [[examples/remote_mcp/catalog.yaml:1-7]]()

---

## Legacy to Modern Migration

When the `profiles` feature is enabled, the Gateway provides a path to migrate these YAML files into the modern SQLite-backed catalog system.

1. **Resolution**: `workingset.ResolveFile()` parses the legacy YAML/JSON [[pkg/workingset/workingset.go:413-484]]().
2. **Conversion**: The `catalog.Server` entities are converted into `workingset.Server` snapshots [[pkg/workingset/workingset.go:455-483]]().
3. **Persistence**: The resulting data is stored in the database with a `legacy-catalog:` source prefix [[pkg/catalog_next/create.go:107-176]](), [[pkg/catalog_next/catalog.go:40]]().

**Sources:** [[pkg/workingset/workingset.go:407-484]](), [[pkg/catalog_next/create.go:107-176]](), [[pkg/catalog_next/catalog.go:40]]()

---

# Page: Profile Database Schema

# Profile Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/database/README.md](docs/database/README.md)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_status.go](pkg/db/migration_status.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/migrations/004_create_migration_status.up.sql](pkg/db/migrations/004_create_migration_status.up.sql)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)
- [pkg/migrate/migrate.go](pkg/migrate/migrate.go)
- [pkg/migrate/migrate_test.go](pkg/migrate/migrate_test.go)

</details>



This page documents the SQLite database schema used to store profiles (working sets), catalogs, and server configurations in modern mode. The database is the primary storage mechanism when the `profiles` feature flag is enabled.

## Overview

The profile database is an embedded SQLite database that centralizes configuration previously spread across multiple YAML files. It stores:
- **Working Sets (Profiles)**: Named collections of MCP servers, their specific configurations, and secret provider settings.
- **Catalogs**: Reusable definitions of MCP servers pulled from OCI registries or imported from legacy formats.
- **Migration Status**: Tracking for the asynchronous migration from legacy YAML files to the database.
- **Pull Records**: Metadata for catalog pull operations to support sophisticated update strategies.

The database is located at `~/.docker/mcp/mcp-toolkit.db` [pkg/db/db.go:118-124](). It uses the `modernc.org/sqlite` driver [pkg/db/db.go:24-24]() and `jmoiron/sqlx` for structured data access [pkg/db/db.go:109-111]().

**Sources:** [pkg/db/db.go:1-124](), [docs/database/README.md:1-17]()

## Database Initialization and Safety

The database is automatically created and migrated when the CLI or Gateway starts. To prevent corruption during concurrent access (e.g., multiple CLI commands running simultaneously), the system employs two levels of locking.

### Migration Locking

Before running schema migrations, the application acquires an OS-level file lock at `~/.docker/mcp/.mcp-toolkit-migration.lock` [pkg/db/db.go:167-168](). This ensures only one process attempts to modify the schema at a time, preventing "Dirty database version" errors [docs/database/README.md:71-82]().

```mermaid
sequenceDiagram
    participant App as "MCP CLI/Gateway"
    participant Lock as "File Lock (.mcp-toolkit-migration.lock)"
    participant DB as "SQLite (mcp-toolkit.db)"

    App->>Lock: TryLockContext() [pkg/db/db.go:174]
    Lock-->>App: Lock Acquired
    App->>DB: Check version (schema_migrations) [pkg/db/db.go:188]
    App->>DB: Run mig.Up() [pkg/db/db.go:217]
    App->>Lock: Unlock() [pkg/db/db.go:182]
```

**Sources:** [pkg/db/db.go:143-223](), [docs/database/README.md:32-82]()

## Core Schema Relationships

The schema is managed through versioned migrations in `pkg/db/migrations/` [pkg/db/db.go:41-42]().

```mermaid
erDiagram
    "working_set" ||--o{ "working_set_server" : "contains"
    "working_set" ||--o{ "working_set_secret" : "defines"
    "catalog" ||--o{ "catalog_server" : "contains"
    "migration_status" |o--|| "schema_migrations" : "tracks"

    "working_set" {
        integer id PK
        text workingset_id UK "Profile ID"
        text name "Display Name"
    }

    "working_set_server" {
        integer id PK
        integer workingset_id FK
        text server_type "image|remote|registry"
        text config "JSON Object"
        text snapshot "JSON ServerSnapshot"
    }

    "catalog" {
        text ref PK "OCI Reference"
        text title "Catalog Name"
        datetime last_updated
    }

    "migration_status" {
        integer id PK
        text status "pending|success|failed"
        text logs "Migration Trace"
        datetime last_updated
    }
```

**Sources:** [pkg/db/migrations/004_create_migration_status.up.sql:1-6](), [pkg/db/migration_status.go:16-21](), [pkg/migrate/migrate.go:124-130]()

## Table Definitions

### `working_set` and `working_set_server`
These tables represent the "Profiles" feature. A `working_set` row defines a profile, while `working_set_server` rows store the specific configuration for servers within that profile, including:
- **`config`**: A JSON-serialized map of configuration values [pkg/migrate/migrate.go:141-143]().
- **`snapshot`**: A full serialized `ServerSnapshot` containing the tool definitions and metadata at the time the server was added [pkg/migrate/migrate.go:156-158]().

### `migration_status`
This table tracks the progress of migrating legacy `registry.yaml`, `config.yaml`, and `tools.yaml` into the database [pkg/migrate/migrate.go:79-86]().

| Column | Type | Description |
|--------|------|-------------|
| `status` | TEXT | One of `pending`, `success`, or `failed` [pkg/migrate/migrate.go:22-26](). |
| `logs` | TEXT | Detailed output or error messages from the migration process [pkg/db/migration_status.go:19-19](). |
| `last_updated` | DATETIME | Timestamp of the last status change [pkg/db/migration_status.go:20-20](). |

**Sources:** [pkg/db/migration_status.go:16-21](), [pkg/db/migrations/004_create_migration_status.up.sql:1-6]()

## Data Access Layer (DAO)

The `DAO` interface in `pkg/db/db.go` provides the primary API for interacting with these tables. It is implemented by the `dao` struct which wraps a `sqlx.DB` instance [pkg/db/db.go:37-39]().

### Migration Logic Entities

The migration from legacy files to the database involves several key code entities working together:

```mermaid
graph TD
    subgraph "Code Entity Space"
        NewDAO["db.New() [pkg/db/db.go:67]"]
        MigrateConfig["migrate.MigrateConfig() [pkg/migrate/migrate.go:31]"]
        TryAcquire["dao.TryAcquireMigration() [pkg/db/migration_status.go:35]"]
        UpdateStatus["dao.UpdateMigrationStatus() [pkg/db/migration_status.go:85]"]
        CreateWS["dao.CreateWorkingSet() [pkg/migrate/migrate.go:167]"]
    end

    subgraph "Database Space"
        MS_Table["table: migration_status"]
        WS_Table["table: working_set"]
    end

    NewDAO --> MigrateConfig
    MigrateConfig --> TryAcquire
    TryAcquire -- "BEGIN IMMEDIATE" --> MS_Table
    MigrateConfig --> CreateWS
    CreateWS --> WS_Table
    MigrateConfig --> UpdateStatus
    UpdateStatus --> MS_Table
```

**Sources:** [pkg/db/db.go:67-112](), [pkg/migrate/migrate.go:31-113](), [pkg/db/migration_status.go:35-110]()

### Key Functions

- **`TryAcquireMigration`**: Uses a `BEGIN IMMEDIATE` transaction to ensure that only one Gateway instance or CLI command performs the initial migration from legacy files [pkg/db/migration_status.go:44-47]().
- **`UpdateMigrationStatus`**: Atomically replaces the migration status record with new logs and state [pkg/db/migration_status.go:92-104]().
- **`txClose`**: A helper function used throughout the DAO to handle safe rollbacks if an error occurs during a transaction [pkg/db/db.go:133-141]().

**Sources:** [pkg/db/db.go:133-141](), [pkg/db/migration_status.go:35-110]()

## Version Compatibility

The system checks for forward compatibility. If a database file has a version higher than what the current binary supports (e.g., running an old CLI against a database upgraded by a newer version), the system will refuse to start to prevent data corruption [pkg/db/db.go:208-210]().

**Sources:** [pkg/db/db.go:204-214](), [docs/database/README.md:85-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/catalog_next.go](cmd/docker-mcp/commands/catalog_next.go)
- [cmd/docker-mcp/commands/workingset.go](cmd/docker-mcp/commands/workingset.go)
- [cmd/docker-mcp/oauth/revoke.go](cmd/docker-mcp/oauth/revoke.go)
- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [docs/database/README.md](docs/database/README.md)
- [docs/profiles.md](docs/profiles.md)
- [pkg/catalog/types.go](pkg/catalog/types.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)
- [pkg/db/workingset.go](pkg/db/workingset.go)
- [pkg/gateway/clientpool.go](pkg/gateway/clientpool.go)
- [pkg/gateway/clientpool_test.go](pkg/gateway/clientpool_test.go)
- [pkg/gateway/dynamic_mcps.go](pkg/gateway/dynamic_mcps.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/gateway/mcpadd.go](pkg/gateway/mcpadd.go)
- [pkg/gateway/reload.go](pkg/gateway/reload.go)
- [pkg/gateway/run.go](pkg/gateway/run.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/mcp/remote.go](pkg/mcp/remote.go)
- [pkg/mcp/remote_test.go](pkg/mcp/remote_test.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/dcr_registration_test.go](pkg/oauth/dcr_registration_test.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)
- [pkg/workingset/create_test.go](pkg/workingset/create_test.go)
- [pkg/workingset/dcr_cleanup_test.go](pkg/workingset/dcr_cleanup_test.go)
- [pkg/workingset/server.go](pkg/workingset/server.go)
- [pkg/workingset/server_test.go](pkg/workingset/server_test.go)
- [pkg/workingset/show_test.go](pkg/workingset/show_test.go)
- [pkg/workingset/tools.go](pkg/workingset/tools.go)
- [pkg/workingset/tools_test.go](pkg/workingset/tools_test.go)
- [pkg/workingset/workingset.go](pkg/workingset/workingset.go)
- [pkg/workingset/workingset_test.go](pkg/workingset/workingset_test.go)

</details>



This page defines core terminology, domain concepts, and technical jargon used within the `mcp-gateway` codebase. It serves as a reference for engineers to understand the mapping between high-level architectural concepts and their specific implementations in the code.

## Core System Entities

### Gateway
The central runtime component that acts as a multi-client, multi-server bridge. It manages the lifecycle of MCP server connections and exposes a unified interface to AI clients.
*   **Implementation**: Defined by the `Gateway` struct in `pkg/gateway/run.go`.
*   **Key Function**: `Run(ctx context.Context)` [pkg/gateway/run.go:139-221]() initializes telemetry, policy clients, and transport listeners.

### Profile (WorkingSet)
A named collection of MCP servers and their associated configurations (secrets, environment variables, tool allowlists). It allows users to group servers for specific contexts (e.g., "coding", "devops").
*   **Implementation**: Represented by the `WorkingSet` struct in `pkg/workingset/workingset.go`.
*   **Storage**: Persisted in SQLite via the `WorkingSet` table and converted to/from DB models using `NewFromDb` [pkg/workingset/workingset.go:100-143]() and `ToDb` [pkg/workingset/workingset.go:145-186]().

### Catalog
A repository or collection of available MCP server definitions. Modern catalogs are stored as OCI artifacts.
*   **Implementation**: Handled primarily in `pkg/catalog_next` (modern) and `pkg/catalog` (legacy).
*   **Server Definition**: Defined by the `Server` struct in `pkg/catalog/types.go` [pkg/catalog/types.go:21-47]().

### Client Pool
A management layer within the Gateway that handles the lifecycle of connections to upstream MCP servers. It ensures that connections are reused and properly cleaned up.
*   **Implementation**: `clientPool` struct in `pkg/gateway/run.go:62]() and initialized in `NewGateway` [pkg/gateway/run.go:128]().

---

## Domain Concepts & Jargon

### Dynamic Tools
A feature flag (`DynamicTools`) that, when enabled, injects internal "meta-tools" into the Gateway's tool list. These tools allow an AI model to modify the Gateway's own configuration at runtime.
*   **Key Tools**:
    *   `mcp-find`: Search the catalog [pkg/gateway/dynamic_mcps.go:20-47]().
    *   `mcp-add`: Enable a new server in the current session [pkg/gateway/dynamic_mcps.go:49-75]().
    *   `mcp-config-set`: Update server parameters [pkg/gateway/dynamic_mcps.go:78-103]().
    *   `mcp-activate-profile`: Load an entire profile [pkg/gateway/dynamic_mcps.go:129-151]().

### Server Snapshot
A point-in-time copy of a server's definition (from a catalog or OCI image) stored inside a Profile. This ensures that a Profile remains functional even if the original catalog source changes or becomes unavailable.
*   **Implementation**: `ServerSnapshot` struct in `pkg/workingset/workingset.go:88-90]().

### Tool Allowlist
A mechanism to restrict which tools from an MCP server are exposed to the AI client.
*   **Implementation**: Managed via the `Tools` field (type `ToolList`) in the `Server` struct [pkg/workingset/workingset.go:56]().
*   **Logic**: Updated via `UpdateTools` in `pkg/workingset/workingset.go:118]().

### DCR (Dynamic Client Registration)
A process used for OAuth 2.1 where the Gateway dynamically registers itself as a client with a remote MCP server's authorization server.
*   **Implementation**: Controlled by the `McpOAuthDcrEnabled` flag [pkg/gateway/run.go:112]().

---

## Technical Mapping Diagrams

### From User Intent to Code Entities
The following diagram illustrates how a user's request to "run a profile" maps to specific Go structs and database entities.

**Profile Execution Flow**
```mermaid
graph TD
    User["User CLI: 'docker mcp gateway run --profile dev'"] --> CMD["commands.gatewayRunCommand()"]
    CMD --> WS_CFG["gateway.WorkingSetConfiguration"]
    WS_CFG --> DAO["db.DAO (SQLite)"]
    DAO -- "SELECT * FROM workingsets" --> DB_WS["db.WorkingSet (DB Model)"]
    DB_WS --> WS_STRUCT["workingset.WorkingSet (Domain Model)"]
    WS_STRUCT --> GW["gateway.Gateway"]
    GW --> CP["gateway.clientPool"]
    CP --> MCP_SESS["mcp.ServerSession"]
    
    subgraph "Code Entity Space"
    WS_STRUCT
    GW
    CP
    end
    
    subgraph "Storage Space"
    DB_WS
    DAO
    end
```
Sources: [pkg/gateway/run.go:97-131](), [pkg/workingset/workingset.go:100-143](), [cmd/docker-mcp/commands/workingset.go:19-40]()

### Dynamic Server Management Logic
This diagram shows the relationship between the `Gateway` runtime and the internal tools used for dynamic configuration.

**Dynamic Tool Interaction**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Task["'I need a tool to search GitHub'"]
    end

    Task --> LLM["AI Model / Client"]
    LLM -- "Call 'mcp-find'" --> FIND["gateway.createMcpFindTool"]
    FIND -- "Search" --> CAT["catalog.Catalog"]
    LLM -- "Call 'mcp-add'" --> ADD["gateway.addServerHandler"]
    ADD -- "Update" --> WS_MEM["gateway.Configuration.serverNames"]
    WS_MEM --> RELOAD["gateway.reloadConfiguration"]
    RELOAD -- "Register New Tools" --> MCP_SRV["mcp.Server"]

    subgraph "Code Entity Space"
    FIND
    ADD
    RELOAD
    WS_MEM
    end
```
Sources: [pkg/gateway/dynamic_mcps.go:20-75](), [pkg/gateway/mcpadd.go:25-95](), [pkg/gateway/reload.go:18-80]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **POCI** | Portable OCI - A format for distributing MCP servers as OCI images. | [pkg/catalog/types.go:23]() |
| **SSE** | Server-Sent Events - A transport mechanism for remote MCP communication. | [pkg/gateway/run.go:192]() |
| **Stdio** | Standard Input/Output - The default local transport for MCP servers. | [pkg/gateway/run.go:190]() |
| **DAO** | Data Access Object - The interface for interacting with the SQLite database. | [pkg/db/db.go]() |
| **Configurator** | Interface used to load configuration from different sources (Files vs. Profiles). | [pkg/gateway/run.go:58]() |
| **VectorDB** | Used for AI-powered tool recommendation via embeddings. | [pkg/gateway/run.go:89]() |
| **Interceptors** | Middleware that can modify MCP requests/responses (e.g., for OAuth). | [pkg/interceptors/interceptors.go]() |
| **Secret Provider** | Integration point for retrieving sensitive values (e.g., Docker Desktop Store). | [pkg/workingset/workingset.go:80]() |

Sources: [pkg/gateway/run.go:1-131](), [pkg/catalog/types.go:1-47](), [pkg/workingset/workingset.go:1-87]()