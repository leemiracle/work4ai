<!-- source: DeepWiki mcp.deepwiki.com · repo github/github-mcp-server · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/inventory/builder.go](pkg/inventory/builder.go)
- [pkg/inventory/registry.go](pkg/inventory/registry.go)
- [pkg/inventory/registry_test.go](pkg/inventory/registry_test.go)

</details>



This page provides an overview of the fundamental building blocks that make up the GitHub MCP Server. These components work together to handle MCP protocol requests, authenticate with GitHub APIs, validate parameters, and execute tool operations.

For detailed information on specific aspects:
- Server initialization and MCP protocol handling: see [Server Initialization and MCP Protocol](#2.1)
- Tool organization and registration: see [Toolsets and Tool Organization](#2.2)
- GitHub client selection strategies: see [GitHub Client Management](#2.3)
- Parameter validation details: see [Parameter Validation and Error Handling](#2.4)
- Security features: see [Security and Access Control](#2.5)
- Module dependencies: see [Dependencies and Module Structure](#2.6)

## Server Architecture Overview

The GitHub MCP Server is built on several interconnected components that handle configuration, client management, dependency injection, and request processing.

### Core Component Relationships

```mermaid
graph TB
    subgraph "Entry Point"
        main["main.go<br/>rootCmd, stdioCmd"]
        viper["Viper Config Manager"]
    end
    
    subgraph "Server Construction"
        NewMCPServer["NewMCPServer()<br/>pkg/github/server.go"]
        MCPServerConfig["MCPServerConfig struct<br/>Configuration data"]
        StdioServerConfig["StdioServerConfig struct<br/>CLI configuration"]
    end
    
    subgraph "MCP Server Layer"
        mcpServer["mcp.Server<br/>go-sdk Server instance"]
        NewServer["github.NewServer()<br/>pkg/github/server.go"]
        ServerOptions["mcp.ServerOptions<br/>Instructions, Logger, Handlers"]
    end
    
    subgraph "GitHub Clients"
        githubClients["githubClients struct<br/>Client collection"]
        restClient["gogithub.Client<br/>REST API"]
        gqlClient["githubv4.Client<br/>GraphQL API"]
        rawClient["raw.Client<br/>Raw content"]
        repoAccess["lockdown.RepoAccessCache<br/>Access validation"]
    end
    
    subgraph "Dependencies"
        BaseDeps["BaseDeps struct<br/>Tool dependencies"]
        ToolDependencies["ToolDependencies interface<br/>GetClient, GetGQLClient, etc."]
    end
    
    subgraph "Middleware Stack"
        middleware1["addGitHubAPIErrorToContext<br/>Error context initialization"]
        middleware2["addUserAgentsMiddleware<br/>User agent setup"]
        middleware3["InjectDepsMiddleware<br/>Dependency Injection"]
    end
    
    main --> viper
    viper --> StdioServerConfig
    StdioServerConfig --> NewMCPServer
    NewMCPServer --> MCPServerConfig
    MCPServerConfig --> NewServer
    MCPServerConfig --> githubClients
    
    NewServer --> mcpServer
    ServerOptions --> mcpServer
    
    githubClients --> restClient
    githubClients --> gqlClient
    githubClients --> rawClient
    githubClients --> repoAccess
    
    restClient --> BaseDeps
    gqlClient --> BaseDeps
    rawClient --> BaseDeps
    repoAccess --> BaseDeps
    
    BaseDeps -.implements.-> ToolDependencies
    
    mcpServer --> middleware1
    middleware1 --> middleware2
    middleware2 --> middleware3
    middleware3 --> BaseDeps
```

**Sources:** [pkg/github/server.go:81-129](), [pkg/github/server.go:19-77](), [cmd/github-mcp-server/main.go:31-101](), [internal/ghmcp/server.go:32-39]()

## MCP Server Instance

The `mcp.Server` is the core protocol handler provided by the `modelcontextprotocol/go-sdk` library. The server instance is created through a two-step process:

1.  **Base Server Creation** via `github.NewServer()` [pkg/github/server.go:169-186]()
    -   Creates an `mcp.Server` with implementation metadata (name, title, version)
    -   Accepts `mcp.ServerOptions` for configuration

2.  **Full Server Setup** via `NewMCPServer()` [pkg/github/server.go:86-139]()
    -   Configures the `mcp.ServerOptions` including instructions and completion handlers.
    -   Registers the middleware stack (Dependency injection, error handling).
    -   Triggers the `inventory.RegisterAll` call to populate tools.
    -   Optionally registers dynamic toolset management tools [pkg/github/server.go:134-136]().

### Server Creation Flow

```mermaid
sequenceDiagram
    participant main as "main.go<br/>stdioCmd.RunE"
    participant RunStdioServer as "RunStdioServer()<br/>ghmcp/server.go"
    participant NewStdioMCPServer as "NewStdioMCPServer()<br/>ghmcp/server.go"
    participant NewMCPServer as "NewMCPServer()<br/>pkg/github/server.go"
    participant NewServer as "github.NewServer()<br/>pkg/github/server.go"
    
    main->>RunStdioServer: StdioServerConfig
    RunStdioServer->>NewStdioMCPServer: MCPServerConfig
    
    NewStdioMCPServer->>NewStdioMCPServer: createGitHubClients()
    NewStdioMCPServer->>NewStdioMCPServer: github.NewInventory()
    
    NewStdioMCPServer->>NewMCPServer: ctx, cfg, deps, inventory
    NewMCPServer->>NewServer: version, name, title, opts
    NewServer-->>NewMCPServer: *mcp.Server
    
    NewMCPServer->>NewMCPServer: AddReceivingMiddleware (3x)
    NewMCPServer->>NewMCPServer: inv.RegisterAll()
    
    NewMCPServer-->>NewStdioMCPServer: *mcp.Server
    NewStdioMCPServer-->>RunStdioServer: *mcp.Server
```

**Sources:** [cmd/github-mcp-server/main.go:31-101](), [internal/ghmcp/server.go:136-205](), [pkg/github/server.go:86-139]()

## Configuration System

The server uses a layered configuration system supporting CLI flags, environment variables, and configuration files via `viper`.

### Configuration Structures

| Struct | Purpose | Location |
|--------|---------|----------|
| `StdioServerConfig` | CLI-specific configuration for stdio transport | [internal/ghmcp/server.go:207-245]() |
| `MCPServerConfig` | Core server configuration used for logic initialization | [pkg/github/server.go:19-77]() |

### Key Configuration Parameters

```mermaid
graph LR
    subgraph "Configuration Sources"
        cli["CLI Flags<br/>cobra.Command"]
        env["Environment Variables<br/>GITHUB_ prefix"]
    end
    
    subgraph "Processing Layer"
        viper["Viper Manager<br/>Merges sources"]
        normalize["wordSepNormalizeFunc<br/>_ to - conversion"]
    end
    
    subgraph "Configuration Fields"
        version["Version, Commit, Date"]
        auth["Host, Token"]
        tools["EnabledToolsets[]<br/>EnabledTools[]<br/>ExcludeTools[]"]
        modes["ReadOnly<br/>LockdownMode<br/>InsidersMode<br/>DynamicToolsets"]
        perf["ContentWindowSize<br/>RepoAccessCacheTTL"]
        logging["LogFilePath<br/>EnableCommandLogging"]
    end
    
    cli --> viper
    env --> viper
    normalize --> viper
    viper --> version
    viper --> auth
    viper --> tools
    viper --> modes
    viper --> perf
    viper --> logging
```

**Sources:** [cmd/github-mcp-server/main.go:112-128](), [pkg/github/server.go:19-77](), [internal/ghmcp/server.go:207-245]()

## GitHub Client Architecture

The server maintains a suite of specialized GitHub API clients, initialized via `createGitHubClients` [internal/ghmcp/server.go:42-134]().

### Client Collection Structure

```mermaid
graph TB
    subgraph "Client Creation"
        createGitHubClients["createGitHubClients()<br/>internal/ghmcp/server.go"]
        apiHost["APIHostResolver interface<br/>BaseRESTURL, GraphqlURL, etc."]
    end
    
    subgraph "githubClients struct"
        rest["rest: *gogithub.Client<br/>REST API v3"]
        gql["gql: *githubv4.Client<br/>GraphQL API v4"]
        gqlHTTP["gqlHTTP: *http.Client<br/>GraphQL transport"]
        raw["raw: *raw.Client<br/>Raw content retrieval"]
        repoAccess["repoAccess: *lockdown.RepoAccessCache<br/>Access validation"]
    end
    
    subgraph "Authentication & Transport"
        restAuth["WithAuthToken()<br/>REST token auth"]
        BearerAuthTransport["BearerAuthTransport<br/>GraphQL bearer auth"]
        GraphQLFeaturesTransport["GraphQLFeaturesTransport<br/>Feature header injection"]
    end
    
    createGitHubClients --> apiHost
    apiHost --> rest
    apiHost --> gql
    apiHost --> raw
    
    rest --> restAuth
    gql --> BearerAuthTransport
    BearerAuthTransport --> GraphQLFeaturesTransport
    
    rest --> repoAccess
    gql --> repoAccess
```

**Sources:** [internal/ghmcp/server.go:32-39](), [internal/ghmcp/server.go:42-134]()

### Client Initialization Details

-   **REST Client**: Initialized using `gogithub.NewClient` with a user agent and base/upload URLs derived from the host [internal/ghmcp/server.go:75-88]().
-   **GraphQL Client**: Uses `githubv4.NewEnterpriseClient` with a custom `http.Client` containing `BearerAuthTransport` and `GraphQLFeaturesTransport` [internal/ghmcp/server.go:94-106]().
-   **Raw Client**: A specialized client for fetching raw file contents [internal/ghmcp/server.go:108-111]().
-   **Repo Access Cache**: Manages repository permissions for `LockdownMode`, using both REST and GraphQL clients for validation [internal/ghmcp/server.go:114-124]().

## Tool Dependencies

Tool handlers receive their dependencies through a structured dependency injection system. The `ToolDependencies` interface defines the contract for accessing clients, translators, and feature flags.

### Context Integration

Dependencies are injected into the request context via middleware [pkg/github/server.go:109]().

```mermaid
sequenceDiagram
    participant NewMCPServer as "NewMCPServer()"
    participant Middleware as "InjectDepsMiddleware"
    participant Handler as "Tool Handler"
    
    NewMCPServer->>Middleware: Register with deps
    Note over Middleware: Wraps all handlers
    
    Middleware->>Middleware: ContextWithDeps(ctx, deps)
    Middleware->>Handler: next(enrichedCtx, method, req)
    
    Handler->>Handler: deps := GetDeps(ctx)
    Handler->>Handler: client, err := deps.GetClient(ctx)
```

**Sources:** [pkg/github/server.go:106-110](), [pkg/github/server_test.go:28-38]()

## Middleware Stack

The server uses a middleware stack to process all incoming MCP requests.

### Middleware Execution Order

```mermaid
graph LR
    request["Incoming Request"] --> mw1["Layer 1:<br/>addGitHubAPIErrorToContext<br/>Initialize error context"]
    mw1 --> mw2["Layer 2:<br/>InjectDepsMiddleware<br/>Inject ToolDependencies"]
    mw2 --> mw3["Layer 3:<br/>addUserAgentsMiddleware<br/>Set client user agents"]
    mw3 --> handler["Tool Handler<br/>Execute tool logic"]
```

**Sources:** [pkg/github/server.go:108-110](), [internal/ghmcp/server.go:202]()

### Middleware Layer Details

-   **GitHub API Error Context**: Ensures the context is initialized to capture GitHub-specific API errors [pkg/github/server.go:157-164]().
-   **Dependency Injection**: Attaches the `ToolDependencies` (clients, flags, translator) to the context for use by tool handlers [pkg/github/server.go:109]().
-   **User Agent Middleware**: Injected at the `ghmcp` layer to append client-specific information to outgoing GitHub API requests [internal/ghmcp/server.go:202]().

## Component Integration

The components are orchestrated during the startup sequence to ensure tools are correctly registered and dependencies are available at runtime.

### Component Lifecycle Summary

| Phase | Components Involved | Key Operations |
|-------|---------------------|----------------|
| **Initialization** | `main.go`, `ghmcp.NewStdioMCPServer` | Parse config, resolve API host. |
| **Client Setup** | `createGitHubClients` | Initialize REST, GraphQL, and Raw clients. |
| **Inventory Build** | `github.NewInventory` | Filter toolsets based on `ReadOnly` or `ExcludeTools` settings. |
| **Server Creation** | `github.NewMCPServer` | Apply middleware and register tools from inventory. |
| **Dynamic Setup** | `RegisterUIResources` | Register MCP App UI resources if available [pkg/github/server.go:134-136](). |

**Sources:** [pkg/github/server.go:86-139](), [internal/ghmcp/server.go:136-205](), [internal/ghmcp/server.go:42-134]()

---

