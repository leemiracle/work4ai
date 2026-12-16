# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/github/tools.go](pkg/github/tools.go)

</details>



## Purpose and Scope

This document provides a high-level introduction to the GitHub MCP Server, explaining what it is, why it exists, and its key capabilities. The GitHub MCP Server is a bridge that connects AI tools to GitHub's platform through the Model Context Protocol (MCP), enabling natural language interactions with repositories, issues, pull requests, workflows, and other GitHub resources.

For detailed information about:
- System architecture and component interactions, see [Architecture](#1.1)
- Deployment options and configuration, see [Deployment Models](#1.2)
- Configuration flags and environment variables, see [Configuration](#1.3)
- Core implementation components, see [Core Components](#2)
- Individual toolsets and tools, see [GitHub Toolsets](#3)

## What is the GitHub MCP Server?

The GitHub MCP Server is an implementation of the Model Context Protocol that exposes GitHub's capabilities as MCP tools. It allows AI agents, assistants, and chatbots to interact with GitHub through natural language by translating MCP requests into GitHub API calls.

**Key Characteristics:**

| Characteristic | Description |
|---------------|-------------|
| **Protocol** | Implements MCP (Model Context Protocol) for AI tool integration |
| **Tool Count** | 162+ tools organized into logical toolsets |
| **APIs Used** | GitHub REST API (v3), GraphQL API (v4), Raw Content API |
| **Deployment** | Remote (GitHub-hosted) or Local (Docker/binary) |
| **Transports** | HTTP (remote) and stdio/JSON-RPC (local) |
| **Authentication** | OAuth (remote) or Personal Access Token (local/remote) |

Sources: [README.md:3-15](), [pkg/github/tools.go:174-204]()

## Core Concepts

### MCP Protocol Bridge

The server acts as a translation layer between MCP clients (VS Code, Claude Desktop, Cursor) and GitHub's APIs. It receives MCP `CallToolRequest` messages, executes the corresponding GitHub API operations, and returns `CallToolResult` responses.

```mermaid
graph LR
    subgraph "MCP Space"
        Client["MCP Client<br/>(VS Code, Claude, etc)"]
        Server["github-mcp-server<br/>mcp.Server instance"]
    end

    subgraph "Code Entity Space"
        REST["github.Client<br/>(go-github/v89)"]
        GQL["githubv4.Client<br/>(shurcooL/githubv4)"]
        Raw["raw.Client<br/>(pkg/raw)"]
    end
    
    Client -->|"mcp.CallToolRequest"| Server
    Server -->|"mcp.CallToolResult"| Client
    Server -->|"REST Calls"| REST
    Server -->|"GraphQL Queries"| GQL
    Server -->|"File Content"| Raw
```

**MCP Protocol Bridge: Natural Language to GitHub API Calls**

Sources: [internal/ghmcp/server.go:32-39](), [internal/ghmcp/server.go:106-162](), [README.md:3-15]()

### Tool and Toolset Organization

The server organizes its 162+ tools into logical groupings called **toolsets**. Each toolset represents a functional area of GitHub (repositories, issues, pull requests, etc.). This organization helps control which capabilities are exposed and reduces context size for LLMs.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AllTools["AllTools()<br/>pkg/github/tools.go:174"]
    end

    subgraph "Code Entity Space"
        Inventory["inventory.Inventory<br/>(pkg/inventory)"]
        Context["ToolsetMetadataContext<br/>(pkg/github/tools.go:31)"]
        Repos["ToolsetMetadataRepos<br/>(pkg/github/tools.go:41)"]
        Issues["ToolsetMetadataIssues<br/>(pkg/github/tools.go:52)"]
        PRs["ToolsetMetadataPullRequests<br/>(pkg/github/tools.go:59)"]
        Actions["ToolsetMetadataActions<br/>(pkg/github/tools.go:77)"]
    end
    
    AllTools -->|"Returns []inventory.ServerTool"| Inventory
    Inventory -->|"Categorizes"| Context
    Inventory -->|"Categorizes"| Repos
    Inventory -->|"Categorizes"| Issues
    Inventory -->|"Categorizes"| PRs
    Inventory -->|"Categorizes"| Actions
```

**Tool Organization: From AllTools() to Toolset Metadata**

**Default Toolsets** (enabled when no configuration specified):
- `context` - User and team information [pkg/github/tools.go:31-39]()
- `repos` - Repository operations [pkg/github/tools.go:41-45]()
- `issues` - Issue management [pkg/github/tools.go:52-58]()
- `pull_requests` - PR management [pkg/github/tools.go:59-65]()
- `users` - User search [pkg/github/tools.go:68-72]()
- `copilot` - Copilot related tools [pkg/github/tools.go:139-144]()

**Special Keywords:**
- `all` - Enables all available toolsets [pkg/github/tools.go:21-25]()
- `default` - Enables the default toolsets listed above [pkg/github/tools.go:26-30]()

Sources: [pkg/github/tools.go:20-148](), [pkg/github/tools.go:174-204](), [cmd/github-mcp-server/main.go:164-168]()

### Communication Transports

The server supports two transport mechanisms depending on deployment mode:

| Transport | Command | Protocol | Use Case |
|-----------|---------|----------|----------|
| **stdio** | `stdio` | JSON-RPC over stdin/stdout | Docker containers, local binaries [cmd/github-mcp-server/main.go:38-40]() |
| **HTTP** | `http` | HTTP/HTTPS | GitHub-hosted service [cmd/github-mcp-server/main.go:164-166]() |

Both transports carry the same MCP protocol messages but use different underlying mechanisms for communication.

Sources: [cmd/github-mcp-server/main.go:31-154](), [internal/ghmcp/server.go:106-162]()

## Key Capabilities

The GitHub MCP Server enables AI tools to perform operations across GitHub's platform:

### Repository Management
- Browse and query code across any accessible repository
- Read file contents, analyze commits, understand project structure
- Create branches, push files, manage repository settings

**Primary Tools:** `get_file_contents`, `push_files`, `create_branch`, `search_code`, `get_commit` [pkg/github/tools.go:182-198]()

### Issue & PR Automation
- Create, update, and manage issues and pull requests
- Add comments, request reviews, merge PRs
- Assign GitHub Copilot agents to issues

**Primary Tools:** `issue_read`, `issue_write`, `pull_request_read`, `create_pull_request`, `assign_copilot_to_issue` [pkg/github/tools.go:174-204]()

### CI/CD & Workflow Intelligence
- Monitor GitHub Actions workflow runs
- Analyze build failures and retrieve job logs
- Trigger workflow runs with custom inputs

**Primary Tools:** `actions_list`, `actions_get`, `actions_run_trigger` [pkg/github/tools.go:77-81]()

### Code Analysis & Security
- Review code scanning alerts (CodeQL, third-party tools)
- Monitor Dependabot security advisories
- Check secret scanning alerts

**Primary Tools:** `list_code_scanning_alerts`, `get_dependabot_alert`, `list_secret_scanning_alerts` [pkg/github/tools.go:82-96]()

Sources: [README.md:7-14](), [pkg/github/tools.go:174-204]()

## System Components Overview

```mermaid
graph TB
    subgraph "Entry Points"
        StdioCmd["stdioCmd<br/>(cmd/github-mcp-server/main.go:38)"]
        HTTPCmd["httpCmd<br/>(cmd/github-mcp-server/main.go:164)"]
    end
    
    subgraph "Core Server Logic"
        MCPServer["NewMCPServer()<br/>(pkg/github/server.go:86)"]
        InventoryInstance["Inventory<br/>(pkg/inventory)"]
    end
    
    subgraph "GitHub API Clients"
        RESTClient["gogithub.Client<br/>(internal/ghmcp/server.go:36)"]
        GQLClient["githubv4.Client<br/>(internal/ghmcp/server.go:37)"]
        RawClient["raw.Client<br/>(internal/ghmcp/server.go:38)"]
    end
    
    subgraph "Dependencies"
        BaseDeps["BaseDeps<br/>(pkg/github/deps.go)"]
    end
    
    StdioCmd -->|"ghmcp.RunStdioServer"| MCPServer
    HTTPCmd -->|"ghhttp.RunHTTPServer"| MCPServer
    
    MCPServer --> InventoryInstance
    InventoryInstance -->|"Calls"| AllToolsFunc["AllTools()<br/>(pkg/github/tools.go:174)"]
    
    AllToolsFunc -->|"Injected with"| BaseDeps
    BaseDeps --> RESTClient
    BaseDeps --> GQLClient
    BaseDeps --> RawClient
```

**System Component Hierarchy: Linking Code Entities**

Sources: [cmd/github-mcp-server/main.go:31-154](), [internal/ghmcp/server.go:42-104](), [internal/ghmcp/server.go:125-138]()

## Authentication and Security

The server supports two authentication modes with multiple security layers:

| Mode | Authentication | Scope Detection | Security Features |
|------|---------------|-----------------|-------------------|
| **Remote** | OAuth or PAT | Automatic from OAuth token | Token scope filtering, read-only mode, lockdown mode |
| **Local** | PAT only | Manual token creation | Read-only mode, lockdown mode, tool exclusion |

**Security Mechanisms:**

1. **Token Scope Filtering** - Automatically hides tools requiring scopes not present in token [internal/ghmcp/server.go:188-190]()
2. **Read-Only Mode** (`--read-only`) - Restricts the server to read-only operations [cmd/github-mcp-server/main.go:119]()
3. **Lockdown Mode** (`--lockdown-mode`) - Restricts access via `RepoAccessCache` [internal/ghmcp/server.go:124]()
4. **Tool Exclusion** (`--exclude-tools`) - Explicit blocklist of tools to disable [cmd/github-mcp-server/main.go:126]()

Sources: [cmd/github-mcp-server/main.go:163-177](), [internal/ghmcp/server.go:86-95](), [internal/ghmcp/server.go:150-152]()

## Next Steps

This overview introduced the GitHub MCP Server's purpose, architecture, and capabilities. For deeper understanding:

- **[Architecture](#1.1)** — Detailed explanation of the system architecture and MCP protocol integration.
- **[Deployment Models](#1.2)** — Covers remote vs local deployment options and authentication.
- **[Configuration](#1.3)** — Comprehensive guide to configuring the server via CLI flags and environment variables.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [internal/ghmcp/oauth.go](internal/ghmcp/oauth.go)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [internal/oauth/manager.go](internal/oauth/manager.go)
- [internal/oauth/manager_test.go](internal/oauth/manager_test.go)
- [pkg/github/dependencies.go](pkg/github/dependencies.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/http/handler.go](pkg/http/handler.go)
- [pkg/http/handler_test.go](pkg/http/handler_test.go)
- [pkg/http/server.go](pkg/http/server.go)
- [pkg/http/server_test.go](pkg/http/server_test.go)
- [pkg/inventory/builder.go](pkg/inventory/builder.go)
- [pkg/inventory/registry.go](pkg/inventory/registry.go)
- [pkg/inventory/registry_test.go](pkg/inventory/registry_test.go)
- [pkg/inventory/server_tool.go](pkg/inventory/server_tool.go)
- [pkg/inventory/server_tool_test.go](pkg/inventory/server_tool_test.go)

</details>



## Purpose and Scope

This document describes the technical architecture of the GitHub MCP Server, covering the system's core components, tool definition system, request execution pipeline, and configuration mechanisms. It explains how the server implements the Model Context Protocol (MCP) to expose GitHub API functionality through 162+ tools organized into logical toolsets.

The server is designed to be extensible, supporting both **stdio** and **HTTP** transports, and features a sophisticated tool inventory system that manages access control, feature flags, and dynamic discovery.

---

## High-Level System Architecture

The GitHub MCP Server functions as a protocol bridge, translating MCP requests from AI clients into GitHub API calls and returning structured responses. The system supports dual deployment modes (remote and local) with different transport mechanisms (HTTP and stdio).

### System Component Diagram

```mermaid
graph TB
    subgraph "MCP Client Layer"
        VSCode["VS Code Agent Mode"]
        Claude["Claude Desktop/Code CLI"]
        Cursor["Cursor IDE"]
    end
    
    subgraph "GitHub MCP Server Core"
        Server["mcp.Server (go-sdk)"]
        
        subgraph "Middleware Stack"
            InjectDeps["InjectDepsMiddleware [pkg/github/dependencies.go:33]"]
            ErrorCtx["addGitHubAPIErrorToContext [pkg/github/server.go:157]"]
        end
        
        subgraph "Tool System"
            Inventory["inventory.Inventory [pkg/inventory/registry.go]"]
            AllTools["AllTools() [pkg/github/tools.go:174]"]
        end
        
        subgraph "Execution Layer"
            ToolHandler["Tool Handler Functions"]
            ParamValidation["Parameter Validation (RequiredParam/OptionalParam)"]
        end
    end
    
    subgraph "GitHub API Layer"
        Deps["ToolDependencies Interface [pkg/github/dependencies.go:76]"]
        RESTClient["gogithub.Client (REST API v3)"]
        GQLClient["githubv4.Client (GraphQL API v4)"]
        RawClient["raw.Client [pkg/raw]"]
    end
    
    VSCode -->|"HTTP/stdio JSON-RPC"| Server
    Claude -->|"stdio JSON-RPC"| Server
    Cursor -->|"HTTP/stdio JSON-RPC"| Server
    
    Server --> InjectDeps
    InjectDeps --> ErrorCtx
    ErrorCtx --> ToolHandler
    
    Inventory -.registers.-> Server
    AllTools -.provides.-> Inventory
    
    ToolHandler --> ParamValidation
    ParamValidation --> Deps
    
    Deps -->|"GetClient()"| RESTClient
    Deps -->|"GetGQLClient()"| GQLClient
    Deps -->|"GetRawClient()"| RawClient
```

**Sources:** [pkg/github/server.go:106-111](), [pkg/github/server.go:157-164](), [pkg/github/dependencies.go:33-38](), [pkg/github/dependencies.go:76-108](), [pkg/inventory/registry.go:27-63]()

---

## Core Architectural Components

### MCP Server Instance

The `mcp.Server` from the `modelcontextprotocol/go-sdk` package serves as the protocol implementation layer. The server is created by `NewServer()` and configured with implementation metadata, optional instructions, logger, and capabilities.

```mermaid
graph LR
    NewServer["NewServer() [pkg/github/server.go:169]"]
    ServerOpts["mcp.ServerOptions [pkg/github/server.go:84]"]
    Implementation["mcp.Implementation (github-mcp-server)"]
    
    ServerOpts --> NewServer
    Implementation --> NewServer
    NewServer --> Server["mcp.Server"]
    
    Server -->|"AddReceivingMiddleware"| Middleware["Middleware Stack"]
    Server -->|"AddTool"| Tools["Registered Tools"]
    Server -->|"AddResource"| Resources["Registered Resources"]
    Server -->|"AddPrompt"| Prompts["Registered Prompts"]
```

**Key Functions:**
- **`NewMCPServer()`** [pkg/github/server.go:86-139]() - High-level server constructor that creates the MCP server, applies middleware, and registers tools from the inventory.
- **`NewServer()`** [pkg/github/server.go:169-186]() - Low-level constructor that creates the base `mcp.Server` with implementation metadata.

**Sources:** [pkg/github/server.go:86-139](), [pkg/github/server.go:169-186]()

### Tool Inventory System

The `inventory.Inventory` type serves as the central registry. It applies filtering based on configuration (toolsets, read-only mode, token scopes) and manages runtime enablement in dynamic mode.

**Key Configuration Methods:**
- **`WithToolsets()`** [pkg/inventory/builder.go:100-114]() - Filters tools by toolset IDs (e.g., "repos", "issues").
- **`WithTools()`** [pkg/inventory/builder.go:116-128]() - Includes specific tools by name (additive to toolsets).
- **`WithReadOnly()`** [pkg/inventory/builder.go:94-98]() - Removes all write operations.
- **`WithFilter()`** [pkg/inventory/builder.go:160-164]() - Custom filtering function (e.g., `CreateToolScopeFilter` for PAT scope enforcement).

**Sources:** [pkg/inventory/registry.go:27-63](), [pkg/inventory/builder.go:100-114](), [pkg/inventory/builder.go:116-128](), [pkg/inventory/builder.go:94-98](), [pkg/inventory/builder.go:160-164]()

### Dependency Injection

The `ToolDependencies` interface [pkg/github/dependencies.go:76-108]() provides dependency injection for tool handlers. The `InjectDepsMiddleware` [pkg/github/dependencies.go:33-38]() injects these into the context.

```mermaid
graph TB
    subgraph "Clients Creation [internal/ghmcp/server.go:42]"
        REST["gogithub.NewClient"]
        GQL["githubv4.NewEnterpriseClient"]
        RAW["raw.NewClient"]
        RepoAccess["lockdown.NewRepoAccessCache"]
    end
    
    subgraph "ToolDependencies [pkg/github/dependencies.go:110]"
        BaseDeps["BaseDeps struct"]
    end
    
    REST --> BaseDeps
    GQL --> BaseDeps
    RAW --> BaseDeps
    RepoAccess --> BaseDeps
```

**Sources:** [internal/ghmcp/server.go:42-134](), [pkg/github/dependencies.go:33-38](), [pkg/github/dependencies.go:76-108](), [pkg/github/dependencies.go:110-133]()

---

## Tool Definition and Registration System

### Tool Structure

Each tool is defined as an `inventory.ServerTool` struct [pkg/inventory/server_tool.go:57-104](). This includes the MCP Tool definition and metadata for the inventory builder.

**Key Toolset Metadata Constants:**
Toolsets are defined in [pkg/github/tools.go:17-148]().
- `ToolsetMetadataRepos` (ID: "repos")
- `ToolsetMetadataIssues` (ID: "issues")
- `ToolsetMetadataPullRequests` (ID: "pull_requests")
- `ToolsetMetadataContext` (ID: "context")

### AllTools Registry

The `AllTools()` function [pkg/github/tools.go:174-274]() serves as the canonical registry of all tools.

```mermaid
graph TB
    AllTools["AllTools() [pkg/github/tools.go:174]"]
    
    subgraph "Context Tools"
        GetMe["GetMe(t) [pkg/github/tools.go:177]"]
        GetTeams["GetTeams(t) [pkg/github/tools.go:178]"]
    end
    
    subgraph "Repository Tools"
        SearchRepos["SearchRepositories(t) [pkg/github/tools.go:182]"]
        GetFile["GetFileContents(t) [pkg/github/tools.go:183]"]
        PushFiles["PushFiles(t) [pkg/github/tools.go:197]"]
    end
    
    subgraph "Issue Tools"
        IssueRead["IssueRead(t) [pkg/github/tools.go:210]"]
        IssueWrite["IssueWrite(t) [pkg/github/tools.go:211]"]
    end
    
    AllTools --> GetMe
    AllTools --> GetTeams
    AllTools --> SearchRepos
    AllTools --> GetFile
    AllTools --> PushFiles
    AllTools --> IssueRead
    AllTools --> IssueWrite
```

**Sources:** [pkg/github/tools.go:17-148](), [pkg/github/tools.go:174-274](), [pkg/inventory/server_tool.go:57-104]()

---

## Request Execution Pipeline

### Middleware Stack

Middleware functions wrap tool handlers. They are applied in order [pkg/github/server.go:115-117]():
1. **`middleware...`** (External/Custom)
2. **`InjectDepsMiddleware(deps)`** [pkg/github/dependencies.go:33-38]() - Injects `ToolDependencies` into request context.
3. **`addGitHubAPIErrorToContext`** [pkg/github/server.go:157-164]() - Initializes GitHub error tracking context.

### Response Construction
The server uses `MarshalledTextResult()` to convert tool-specific types into MCP-compliant JSON results.

**Sources:** [pkg/github/server.go:115-117](), [pkg/github/server.go:157-164](), [pkg/github/dependencies.go:33-38]()

---

## Transport Layer Architecture

The server supports a dual-transport model, enabling it to run as a local process or a hosted service.

| Transport | Command | Protocol | Authentication | Use Case |
|-----------|---------|----------|----------------|----------|
| **stdio** | `stdio` | JSON-RPC over Pipe | PAT (Env Var) | Local (Docker/Binary) |
| **HTTP**  | `http`  | JSON-RPC over HTTP | OAuth / PAT (Header) | Remote (GitHub Hosted) |

### stdio Transport (Local)
Managed via `ghmcp.RunStdioServer` [cmd/github-mcp-server/main.go:160](). It creates a server communicating via `stdin`/`stdout`.

### HTTP Transport (Remote)
Managed via `ghhttp.RunHTTPServer` [cmd/github-mcp-server/main.go:168](). It uses `chi.Router` [pkg/http/server.go:196]() to handle requests. It supports URL-based toolset filtering (e.g., `/x/{toolset}`) [pkg/http/handler.go:156]().

**Sources:** [cmd/github-mcp-server/main.go:36-161](), [cmd/github-mcp-server/main.go:164-176](), [pkg/http/handler.go:156-161](), [pkg/http/server.go:114-236]()

---

## Configuration and Initialization Flow

### Initialization Sequence

The server initialization follows a deterministic sequence:

```mermaid
graph TB
    Start["Start"]
    
    subgraph "1. Configuration [cmd/github-mcp-server/main.go]"
        ParseConfig["Viper/Cobra Parse Config"]
        MCPConfig["MCPServerConfig [pkg/github/server.go:19]"]
    end
    
    subgraph "2. Client Creation [internal/ghmcp/server.go:42]"
        CreateClients["createGitHubClients()"]
        REST["REST Client"]
        GQL["GraphQL Client"]
    end
    
    subgraph "3. Inventory [internal/ghmcp/server.go:178]"
        InvBuilder["NewInventory() Builder"]
        ResolvedToolsets["ResolvedEnabledToolsets() [pkg/github/server.go:141]"]
        BuildInv["inventory.Build()"]
    end
    
    subgraph "4. Server Ready [pkg/github/server.go:86]"
        NewMCP["NewMCPServer()"]
        RegisterTools["RegisterAll()"]
    end
    
    Start --> ParseConfig
    ParseConfig --> MCPConfig
    MCPConfig --> CreateClients
    CreateClients --> REST
    CreateClients --> GQL
    REST --> InvBuilder
    GQL --> InvBuilder
    InvBuilder --> ResolvedToolsets
    ResolvedToolsets --> BuildInv
    BuildInv --> NewMCP
    NewMCP --> RegisterTools
```

**Sources:** [cmd/github-mcp-server/main.go:36-161](), [internal/ghmcp/server.go:42-134](), [internal/ghmcp/server.go:178-195](), [pkg/github/server.go:19-82](), [pkg/github/server.go:86-139](), [pkg/github/server.go:141-155]()

---

## Dynamic Toolset Discovery

The `inventory.Inventory` provides the `ForMCPRequest` method [pkg/inventory/registry.go:103-157]() to optimize the registered tools for specific MCP requests. This is particularly useful for remote servers that create a new server instance per request, allowing them to register only the necessary tools, resources, or prompts.

**Key Components:**
- **`ForMCPRequest(method string, itemName string)`** [pkg/inventory/registry.go:103-157]() - Returns a new `Inventory` instance containing only items relevant to the specified MCP method and item name.
- **`MCPMethodInitialize`, `MCPMethodDiscover`**: Return an empty set of items, relying on `mcp.ServerOptions` for capabilities and preserving server identity.
- **`MCPMethodToolsList`**: Returns all available tools.
- **`MCPMethodToolsCall`**: Returns only the named tool.
- **`MCPMethodResourcesList`, `MCPMethodResourcesTemplatesList`**: Returns all available resources.
- **`MCPMethodPromptsList`**: Returns all available prompts.
- **`MCPMethodPromptsGet`**: Returns only the named prompt.

**Sources:** [pkg/inventory/registry.go:103-157]()

---

# Page: Deployment Models

# Deployment Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/registry-releaser.yml](.github/workflows/registry-releaser.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/installation-guides/README.md](docs/installation-guides/README.md)
- [docs/installation-guides/install-antigravity.md](docs/installation-guides/install-antigravity.md)
- [docs/installation-guides/install-claude.md](docs/installation-guides/install-claude.md)
- [docs/installation-guides/install-cline.md](docs/installation-guides/install-cline.md)
- [docs/installation-guides/install-codex.md](docs/installation-guides/install-codex.md)
- [docs/installation-guides/install-copilot-cli.md](docs/installation-guides/install-copilot-cli.md)
- [docs/installation-guides/install-cursor.md](docs/installation-guides/install-cursor.md)
- [docs/installation-guides/install-gemini-cli.md](docs/installation-guides/install-gemini-cli.md)
- [docs/installation-guides/install-other-copilot-ides.md](docs/installation-guides/install-other-copilot-ides.md)
- [docs/installation-guides/install-roo-code.md](docs/installation-guides/install-roo-code.md)
- [docs/installation-guides/install-windsurf.md](docs/installation-guides/install-windsurf.md)
- [docs/installation-guides/install-xcode.md](docs/installation-guides/install-xcode.md)
- [docs/remote-server.md](docs/remote-server.md)
- [e2e/README.md](e2e/README.md)
- [e2e/e2e_test.go](e2e/e2e_test.go)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [pkg/github/__toolsnaps__/assign_copilot_to_issue.snap](pkg/github/__toolsnaps__/assign_copilot_to_issue.snap)
- [pkg/github/__toolsnaps__/assign_copilot_to_issue_with_intent.snap](pkg/github/__toolsnaps__/assign_copilot_to_issue_with_intent.snap)
- [pkg/github/copilot.go](pkg/github/copilot.go)
- [pkg/github/copilot_test.go](pkg/github/copilot_test.go)
- [pkg/github/tools.go](pkg/github/tools.go)
- [server.json](server.json)

</details>



## Purpose and Scope

This document describes the two deployment models for the GitHub MCP Server: **remote** (GitHub-hosted) and **local** (self-hosted). It covers the architectural differences, authentication methods, configuration approaches, and deployment considerations for each model. For information about specific configuration options and values, see [Configuration](#1.3). For details about the server initialization and request handling, see [Server Initialization and MCP Protocol](#2.1).

---

## Overview

The GitHub MCP Server supports two distinct deployment models that share the same underlying tool functionality but differ significantly in their hosting, authentication, and configuration approaches:

| Aspect | Remote Deployment | Local Deployment |
|--------|------------------|------------------|
| **Hosting** | GitHub-managed at `api.githubcopilot.com/mcp/` | Self-hosted Docker container or binary |
| **Transport** | HTTP (streamable) | stdio |
| **Authentication** | OAuth or GitHub PAT | GitHub PAT only |
| **Configuration** | URL paths + HTTP headers | CLI flags + environment variables |
| **Setup Complexity** | One-click install | Requires Docker or Go build |
| **GitHub Enterprise Server** | Not supported | Supported via `--gh-host` flag |
| **Exclusive Tools** | `copilot`, `copilot_spaces`, `github_support_docs_search` toolsets | None |

**Sources:** [README.md:19-172](), [docs/remote-server.md:1-142](), [pkg/github/tools.go:136-152]()

---

## Remote Deployment Model

### Architecture

The remote deployment is hosted by GitHub at `https://api.githubcopilot.com/mcp/` and provides a zero-installation experience for MCP clients. The server is built from this repository as a library and integrated into GitHub's infrastructure [docs/remote-server.md:9-14]().

```mermaid
graph TB
    subgraph "MCP_Clients"
        VSCode["VS Code (version 1.101+)"]
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Windsurf["Windsurf IDE"]
        OtherHTTPClients["Other HTTP MCP Clients"]
    end
    
    subgraph "GitHub_Infrastructure"
        RemoteServer["api.githubcopilot.com/mcp/ HTTP Transport"]
        
        subgraph "Authentication_Layer"
            OAuth["OAuth Flow (GitHub App/OAuth App)"]
            PATAuth["PAT Authentication (Authorization: Bearer header)"]
        end
        
        subgraph "Configuration_Processing"
            URLParser["URL Path Parser /x/{toolset} /readonly /insiders"]
            HeaderParser["HTTP Header Parser X-MCP-Toolsets X-MCP-Tools X-MCP-Readonly X-MCP-Lockdown X-MCP-Insiders"]
        end
        
        subgraph "Tool_Inventory"
            StandardTools["Standard Toolsets repos, issues, pull_requests, etc."]
            RemoteOnlyTools["Remote-Only Toolsets copilot copilot_spaces github_support_docs_search"]
        end
    end
    
    subgraph "GitHub_APIs"
        RESTAPI["GitHub REST API"]
        GraphQLAPI["GitHub GraphQL API"]
    end
    
    VSCode -->|HTTPS| RemoteServer
    Claude -->|HTTPS| RemoteServer
    Cursor -->|HTTPS| RemoteServer
    Windsurf -->|HTTPS| RemoteServer
    OtherHTTPClients -->|HTTPS| RemoteServer
    
    RemoteServer --> OAuth
    RemoteServer --> PATAuth
    
    RemoteServer --> URLParser
    RemoteServer --> HeaderParser
    
    URLParser --> StandardTools
    URLParser --> RemoteOnlyTools
    HeaderParser --> StandardTools
    HeaderParser --> RemoteOnlyTools
    
    StandardTools --> RESTAPI
    StandardTools --> GraphQLAPI
    RemoteOnlyTools --> RESTAPI
    RemoteOnlyTools --> GraphQLAPI
```

**Remote Deployment Architecture**: Shows the hosted service at `api.githubcopilot.com/mcp/` with HTTP transport, dual authentication options, and configuration via URL paths and headers. Remote-only toolsets are only available in this deployment model.

**Sources:** [README.md:19-97](), [docs/remote-server.md:1-142](), [server.json:36-47]()

### Authentication Methods

The remote server supports two authentication approaches:

#### OAuth Authentication

Recommended for interactive clients with OAuth capability. MCP host applications must configure a GitHub App or OAuth App to enable this flow [README.md:92-93]().

```json
{
  "servers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/"
    }
  }
}
```

**OAuth support requirements:**
- MCP host must support remote servers (HTTP transport) [README.md:46-47]()
- MCP host must implement OAuth flow [README.md:92-93]()
- Supported in VS Code 1.101+, and other compatible clients [README.md:32-38]()

**Sources:** [README.md:42-51](), [README.md:91]()

#### Personal Access Token (PAT) Authentication

Universal authentication method compatible with all MCP hosts supporting remote servers. The PAT is provided via the `Authorization` header [server.json:40-46]().

```json
{
  "servers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": {
        "Authorization": "Bearer ${input:github_mcp_pat}"
      }
    }
  }
}
```

**Sources:** [README.md:56-78](), [server.json:40-45]()

### Configuration Mechanisms

Remote deployment configuration uses two parallel mechanisms that can be combined:

#### URL Path Configuration

The URL path determines the toolset selection and operational mode [docs/remote-server.md:17-30]():

| URL Pattern | Description | Example |
|-------------|-------------|---------|
| `/` | Default toolsets | `https://api.githubcopilot.com/mcp/` |
| `/readonly` | Default toolsets, read-only mode | `https://api.githubcopilot.com/mcp/readonly` |
| `/insiders` | Default toolsets, insiders mode | `https://api.githubcopilot.com/mcp/insiders` |
| `/x/{toolset}` | Single specific toolset | `https://api.githubcopilot.com/mcp/x/issues` |
| `/x/{toolset}/readonly` | Single toolset, read-only | `https://api.githubcopilot.com/mcp/x/repos/readonly` |
| `/x/all` | All available toolsets | `https://api.githubcopilot.com/mcp/x/all` |

**Path limitations:**
- `{toolset}` must be a single toolset ID (not comma-separated)
- Multiple toolsets require using the `X-MCP-Toolsets` header [docs/remote-server.md:17-18]()
- Path modifiers (`/readonly`, `/insiders`) can be combined with headers [docs/remote-server.md:102-143]()

**Sources:** [docs/remote-server.md:17-143](), [README.md:102-141]()

#### HTTP Header Configuration

Headers provide fine-grained control over server behavior:

| Header | Equivalent Local Config | Description | Value Format |
|--------|------------------------|-------------|--------------|
| `X-MCP-Toolsets` | `GITHUB_TOOLSETS` env | Comma-separated toolset IDs | `"repos,issues,pull_requests"` |
| `X-MCP-Tools` | `GITHUB_TOOLS` env | Comma-separated tool names | `"get_file_contents,issue_read"` |
| `X-MCP-Readonly` | `GITHUB_READ_ONLY` env | Enable read-only mode | `"true"` / `"false"` |
| `X-MCP-Lockdown` | `GITHUB_LOCKDOWN_MODE` env | Enable lockdown mode | `"true"` / `"false"` |
| `X-MCP-Insiders` | `X-MCP-Insiders` header | Enable insiders mode | `"true"` / `"false"` |

**Sources:** [docs/remote-server.md:54-88](), [README.md:131-133]()

### GitHub Enterprise Cloud Support

GitHub Enterprise Cloud instances with data residency (`.ghe.com` domains) can use the remote server via subdomain routing [README.md:147-152]():

```json
{
  "type": "http",
  "url": "https://copilot-api.octocorp.ghe.com/mcp",
  "headers": {
    "Authorization": "Bearer ${input:github_mcp_pat}"
  }
}
```

**GitHub Enterprise Server:** Not supported for remote deployment. Must use local deployment instead [README.md:169-170]().

**Sources:** [README.md:144-170]()

### Remote-Only Toolsets

The remote deployment includes toolsets not available in local deployment [pkg/github/tools.go:158-159]():

| Toolset ID | Description | Metadata Reference |
|------------|-------------|--------------------|
| `copilot` | Copilot related tools | `ToolsetMetadataCopilot` [pkg/github/tools.go:137-142]() |
| `copilot_spaces` | Copilot Spaces tools | `ToolsetMetadataCopilotSpaces` [pkg/github/tools.go:160-164]() |
| `github_support_docs_search` | Search GitHub product documentation | `ToolsetMetadataSupportSearch` [pkg/github/tools.go:165-169]() |

**Sources:** [pkg/github/tools.go:136-170](), [docs/remote-server.md:13-14]()

---

## Local Deployment Model

### Architecture

Local deployment runs as a self-hosted process communicating via stdio transport. Two primary options exist: Docker container (recommended) or built binary [docs/installation-guides/README.md:46-59]().

```mermaid
graph TB
    subgraph "MCP_Clients"
        VSCode["VS Code / Copilot"]
        Claude["Claude Desktop / Code"]
        Cursor["Cursor IDE"]
        Windsurf["Windsurf IDE"]
        Gemini["Gemini CLI"]
        Others["Other stdio MCP Clients"]
    end
    
    subgraph "Local_Execution_Environment"
        subgraph "Docker_Option"
            DockerContainer["ghcr.io/github/github-mcp-server Docker Container"]
            DockerRuntime["Container Runtime -e GITHUB_PERSONAL_ACCESS_TOKEN"]
            DockerContainer --> DockerRuntime
        end
        
        subgraph "Binary_Option"
            BinaryExec["github-mcp-server stdio Built Executable"]
            BinaryEnv["Environment Variables GITHUB_PERSONAL_ACCESS_TOKEN GITHUB_TOOLSETS GITHUB_HOST"]
            BinaryExec --> BinaryEnv
        end
    end
    
    subgraph "GitHub_APIs"
        RESTAPI["GitHub REST API"]
        GraphQLAPI["GitHub GraphQL API"]
        GHES["GitHub Enterprise Server (optional)"]
    end
    
    VSCode -->|stdio| DockerContainer
    VSCode -->|stdio| BinaryExec
    Claude -->|stdio| DockerContainer
    Claude -->|stdio| BinaryExec
    Cursor -->|stdio| DockerContainer
    Cursor -->|stdio| BinaryExec
    Windsurf -->|stdio| DockerContainer
    Windsurf -->|stdio| BinaryExec
    Gemini -->|stdio| DockerContainer
    Gemini -->|stdio| BinaryExec
    Others -->|stdio| DockerContainer
    Others -->|stdio| BinaryExec
    
    DockerRuntime --> RESTAPI
    BinaryEnv --> RESTAPI
    RESTAPI --> GraphQLAPI
    RESTAPI --> GHES
```

**Local Deployment Architecture**: Shows both Docker and binary execution options with stdio transport. Both options support GitHub Enterprise Server via `GITHUB_HOST`.

**Sources:** [Dockerfile:32-47](), [docs/installation-guides/README.md:42-63](), [docs/installation-guides/install-copilot-cli.md:94-141]()

### Authentication

Local deployment uses a single authentication method: GitHub Personal Access Token provided via the `GITHUB_PERSONAL_ACCESS_TOKEN` environment variable [Dockerfile:41-47](), [server.json:23-31]().

**Sources:** [docs/installation-guides/README.md:71-75](), [server.json:23-31]()

### Deployment Options

#### Docker Container Deployment (Recommended)

The Docker image is built using a multi-stage process and published to `ghcr.io/github/github-mcp-server` [Dockerfile:1-47]().

**Dockerfile structure:**
- **UI build stage:** Uses `node:26-alpine` to build the frontend [Dockerfile:1-8]().
- **Go build stage:** Uses `golang:1.25.13-alpine` with build caching [Dockerfile:10-30]().
- **Runtime stage:** Uses `gcr.io/distroless/base-debian12` for minimal attack surface [Dockerfile:33-47]().
- **Default command:** `["stdio"]` [Dockerfile:47]().
- **MCP annotation:** `io.modelcontextprotocol.server.name="io.github.github/github-mcp-server"` [Dockerfile:41]().

**Sources:** [Dockerfile:1-47](), [.github/workflows/docker-publish.yml:1-134]()

#### Binary Deployment

Users can build from source using Go and run the binary directly [docs/installation-guides/README.md:58-63]().

**Build process:**

```bash
# Build with version information
go build -ldflags="-s -w -X main.version=${VERSION} -X main.commit=$(git rev-parse HEAD) -X main.date=$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  -o /bin/github-mcp-server ./cmd/github-mcp-server
```

**Sources:** [Dockerfile:27-30](), [docs/installation-guides/README.md:62]()

---

## Transport Comparison

```mermaid
graph LR
    subgraph "Remote_Deployment_Transport"
        ClientHTTP["MCP Client"]
        HTTPRequest["HTTP Request POST /mcp"]
        JSONRPCOverHTTP["JSON-RPC 2.0 over HTTP"]
        RemoteServerHTTP["Remote Server api.githubcopilot.com"]
        
        ClientHTTP -->|"Authorization: Bearer TOKEN"| HTTPRequest
        HTTPRequest --> JSONRPCOverHTTP
        JSONRPCOverHTTP --> RemoteServerHTTP
    end
    
    subgraph "Local_Deployment_Transport"
        ClientStdio["MCP Client"]
        StdioStream["stdin/stdout byte streams"]
        JSONRPCOverStdio["JSON-RPC 2.0 over stdio"]
        LocalServerStdio["Local Process github-mcp-server stdio"]
        
        ClientStdio -->|"process spawn"| StdioStream
        StdioStream --> JSONRPCOverStdio
        JSONRPCOverStdio --> LocalServerStdio
    end
```

**Transport Layer Comparison**: Remote deployment uses HTTP transport with Bearer token authentication [server.json:36-47](). Local deployment uses stdio transport with process spawning [Dockerfile:47]().

**Sources:** [server.json:36-47](), [Dockerfile:47](), [docs/installation-guides/install-claude.md:29-79]()

---

## CI/CD and Distribution

### Build Pipeline

```mermaid
graph LR
    subgraph "Source_Control"
        GitRepo["GitHub Repository github/github-mcp-server"]
        Tags["Git Tags v*.*.*"]
    end
    
    subgraph "GitHub_Actions"
        DockerWorkflow["docker-publish.yml Multi-platform build"]
        RegistryWorkflow["registry-releaser.yml MCP Registry publish"]
        
        BuildStage["Build Stage golang:1.25.13-alpine"]
        RuntimeStage["Runtime Stage distroless/base-debian12"]
        
        DockerWorkflow --> BuildStage
        BuildStage --> RuntimeStage
    end
    
    subgraph "Artifact_Signing"
        Cosign["Cosign Image Signing OIDC + Rekor"]
    end
    
    subgraph "Distribution"
        GHCR["ghcr.io/github/ github-mcp-server"]
        MCPRegistry["MCP Registry server.json metadata"]
    end
    
    GitRepo --> DockerWorkflow
    GitRepo --> RegistryWorkflow
    Tags --> DockerWorkflow
    Tags --> RegistryWorkflow
    
    RuntimeStage --> Cosign
    Cosign --> GHCR
    
    RegistryWorkflow --> MCPRegistry
```

**Build and Distribution Pipeline**: Shows the automated build process triggered by git tags, producing signed multi-platform Docker images published to ghcr.io [ .github/workflows/docker-publish.yml:1-134]().

**Multi-platform support:** Builds for `linux/amd64` and `linux/arm64` [ .github/workflows/docker-publish.yml:117]().

**Image signing:** All published images are signed with Cosign using OIDC authentication [ .github/workflows/docker-publish.yml:126-134]().

**Sources:** [.github/workflows/docker-publish.yml:1-134](), [.github/workflows/registry-releaser.yml:1-83](), [Dockerfile:1-47]()

### Version Management

**Version injection during build:**

```go
// Injected via ldflags at build time
-X main.version=${VERSION}
-X main.commit=$(git rev-parse HEAD)
-X main.date=$(date -u +%Y-%m-%dT%H:%M:%SZ)
```

**MCP Registry metadata** in `server.json` [server.json:1-49]():
- Template uses `${VERSION}` placeholder [server.json:10]().
- Replaced with actual version during publish workflow [ .github/workflows/registry-releaser.yml:57-68]().

**Sources:** [Dockerfile:29](), [server.json:10](), [.github/workflows/docker-publish.yml:76-88](), [.github/workflows/registry-releaser.yml:57-68]()

---

## Summary

The GitHub MCP Server's dual deployment model provides flexibility for different use cases:

**Remote deployment** offers:
- Zero-installation setup with one-click install [README.md:21-23]().
- OAuth or PAT authentication [README.md:37-78]().
- Access to remote-only Copilot toolsets [pkg/github/tools.go:158-170]().

**Local deployment** offers:
- GitHub Enterprise Server support [README.md:169-170]().
- Docker or binary execution options [docs/installation-guides/README.md:46-63]().
- Configuration via environment variables [server.json:18-33]().

**Sources:** [README.md:1-172](), [docs/remote-server.md:1-142](), [pkg/github/tools.go:1-170]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/github-mcp-server/generate_docs.go](cmd/github-mcp-server/generate_docs.go)
- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [docs/feature-flags.md](docs/feature-flags.md)
- [docs/insiders-features.md](docs/insiders-features.md)
- [docs/server-configuration.md](docs/server-configuration.md)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [pkg/github/__toolsnaps__/create_pull_request.snap](pkg/github/__toolsnaps__/create_pull_request.snap)
- [pkg/github/__toolsnaps__/issue_write.snap](pkg/github/__toolsnaps__/issue_write.snap)
- [pkg/github/feature_flags.go](pkg/github/feature_flags.go)
- [pkg/github/feature_flags_test.go](pkg/github/feature_flags_test.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/github/tools.go](pkg/github/tools.go)
- [pkg/github/ui_capability.go](pkg/github/ui_capability.go)
- [pkg/github/ui_capability_test.go](pkg/github/ui_capability_test.go)

</details>



This document describes all configuration options available for the GitHub MCP Server, including toolset selection, feature flags, security modes, and environment-specific settings. Configuration applies to both local and remote deployment models, though the mechanisms differ between them.

For information about choosing between deployment models, see [Deployment Models](). For details on the server architecture that processes these configurations, see [Architecture]().

## Configuration Overview

The GitHub MCP Server supports extensive configuration to control which tools are available, how they behave, and what security restrictions apply. Configuration can be provided through multiple sources depending on deployment model:

| Deployment | Configuration Sources | Priority |
|------------|----------------------|----------|
| **Local** | CLI flags (`--toolsets`), Environment variables (`GITHUB_TOOLSETS`), Defaults | Env vars override CLI flags |
| **Remote** | URL path (`/x/{toolset}`), HTTP headers (`X-MCP-Toolsets`), Defaults | Headers override URL path |

### Configuration Processing Flow

The server uses `viper` for local configuration and custom header/path parsing for HTTP transport.

```mermaid
graph TB
    subgraph LocalSources["Local Configuration Sources (main.go)"]
        CLI["cobra.Command Flags<br/>--toolsets, --tools, --features<br/>--read-only, --lockdown-mode"]
        ENV["Environment Variables<br/>GITHUB_TOOLSETS, GITHUB_TOOLS<br/>GITHUB_READ_ONLY, GITHUB_LOCKDOWN_MODE"]
    end
    
    subgraph RemoteSources["Remote Configuration Sources (ghhttp)"]
        URLPath["URL Path Parameters<br/>/x/repos, /readonly, /insiders"]
        HTTPHeaders["HTTP Headers<br/>X-MCP-Toolsets, X-MCP-Tools<br/>X-MCP-Readonly, X-MCP-Lockdown"]
    end
    
    subgraph Processing["Configuration Processing"]
        Viper["viper.Viper<br/>Config Manager"]
        ConfigStructs["StdioServerConfig / ServerConfig"]
    end
    
    subgraph Resolution["Inventory Resolution (ghmcp/server.go)"]
        ResolveToolsets["ResolvedEnabledToolsets()<br/>Handles 'all', 'default' keywords"]
        CleanTools["CleanTools()<br/>Deduplication & Sanitization"]
        InventoryBuilder["github.NewInventory().Build()<br/>Final tool registry"]
    end
    
    subgraph Output["Final MCP Server"]
        MCPServer["github.MCPServer struct"]
    end
    
    CLI --> Viper
    ENV --> Viper
    Viper --> ConfigStructs
    
    URLPath --> ConfigStructs
    HTTPHeaders --> ConfigStructs
    
    ConfigStructs --> ResolveToolsets
    ConfigStructs --> CleanTools
    
    ResolveToolsets --> InventoryBuilder
    CleanTools --> InventoryBuilder
    InventoryBuilder --> MCPServer
```

Sources: [cmd/github-mcp-server/main.go:81-98](), [cmd/github-mcp-server/main.go:131-150](), [internal/ghmcp/server.go:140-154](), [docs/server-configuration.md:5-19]()

## Configuration Sources by Deployment

### Local Server Configuration

The local server uses the **Viper** configuration library to merge CLI flags and environment variables. Environment variables take precedence when both are provided.

```mermaid
graph LR
    subgraph CLIFlags["CLI Flags (main.go)"]
        F1["--toolsets"]
        F2["--tools"]
        F3["--features"]
        F4["--read-only"]
        F5["--lockdown-mode"]
        F6["--insiders"]
        F7["--host"]
        F8["--log-file"]
        F9["--content-window-size"]
        F10["--repo-access-cache-ttl"]
        F11["--exclude-tools"]
    end
    
    subgraph EnvVars["Environment Variables"]
        E1["GITHUB_TOOLSETS"]
        E2["GITHUB_TOOLS"]
        E3["GITHUB_FEATURES"]
        E4["GITHUB_READ_ONLY"]
        E5["GITHUB_LOCKDOWN_MODE"]
        E6["GITHUB_INSIDERS"]
        E7["GITHUB_HOST"]
        E8["GITHUB_LOG_FILE"]
        E9["GITHUB_CONTENT_WINDOW_SIZE"]
        E10["GITHUB_REPO_ACCESS_CACHE_TTL"]
        E11["GITHUB_EXCLUDE_TOOLS"]
    end
    
    subgraph ViperMerge["Viper Configuration Merge"]
        BindFlags["viper.BindPFlag()"]
        AutoEnv["viper.AutomaticEnv()"]
        Replacer["SetEnvKeyReplacer('-' → '_')"]
    end
    
    subgraph ConfigStruct["ghmcp.StdioServerConfig"]
        Field1["EnabledToolsets []string"]
        Field2["EnabledTools []string"]
        Field3["EnabledFeatures []string"]
        Field4["ReadOnly bool"]
        Field5["LockdownMode bool"]
        Field6["InsidersMode bool"]
        Field7["Host string"]
        Field8["LogFilePath string"]
        Field9["ContentWindowSize int"]
        Field10["RepoAccessCacheTTL *time.Duration"]
        Field11["ExcludeTools []string"]
    end
    
    F1 --> BindFlags
    E1 --> AutoEnv
    
    BindFlags --> ViperMerge
    AutoEnv --> ViperMerge
    Replacer --> ViperMerge

    ViperMerge --> Field1
    ViperMerge --> Field2
    ViperMerge --> Field3
    ViperMerge --> Field4
    ViperMerge --> Field5
    ViperMerge --> Field6
    ViperMerge --> Field7
    ViperMerge --> Field8
    ViperMerge --> Field9
    ViperMerge --> Field10
    ViperMerge --> Field11
```

Sources: [cmd/github-mcp-server/main.go:111-128](), [cmd/github-mcp-server/main.go:172-177](), [internal/ghmcp/server.go:207-227]()

### Remote Server Configuration

The remote server extracts configuration from URL paths and HTTP headers. Headers take precedence over URL path parameters.

| Configuration | Remote Header | Remote URL Path |
|---------------|---------------|-----------------|
| Toolsets | `X-MCP-Toolsets` | `/x/{toolset}` |
| Individual Tools | `X-MCP-Tools` | N/A |
| Exclude Tools | `X-MCP-Exclude-Tools` | N/A |
| Read-Only Mode | `X-MCP-Readonly` | `/readonly` |
| Lockdown Mode | `X-MCP-Lockdown` | N/A |
| Insiders Mode | `X-MCP-Insiders` | `/insiders` |
| Feature Flags | `X-MCP-Features` | N/A |

Sources: [docs/server-configuration.md:5-19](), [docs/insiders-features.md:10-18]()

## Toolset and Tool Selection

### Toolset Resolution
Toolsets group related tools. The server resolves toolsets using `github.ResolvedEnabledToolsets` [pkg/github/server.go:141-155](). If no toolsets are specified and no individual tools are enabled, it defaults to `context`, `issues`, `pull_requests`, `repos`, and `users`. If individual tools are specified without toolsets, no default toolsets are enabled [pkg/github/server.go:147-150]().

Sources: [internal/ghmcp/server.go:143](), [docs/server-configuration.md:21-21](), [pkg/github/server.go:141-155]()

### Exclude Tools
The `ExcludeTools` configuration takes absolute precedence. Any tool listed in `exclude-tools` (CLI) or `X-MCP-Exclude-Tools` (Header) will be removed from the inventory even if it is explicitly enabled via the `tools` list or a toolset [internal/ghmcp/server.go:145]().

Sources: [internal/ghmcp/server.go:145](), [docs/server-configuration.md:31-31]()

## Feature Flags

Feature flags control experimental behavior or specific tool implementations.

### Feature Resolution Logic
The function `github.ResolveFeatureFlags` [pkg/github/feature_flags.go:84-97]() computes the effective set of flags:
1. **Explicit Flags:** Passed via `--features` or `X-MCP-Features`. These are filtered against `github.AllowedFeatureFlags` [pkg/github/feature_flags.go:86-89]().
2. **Insiders Expansion:** If `InsidersMode` is true, flags in `github.InsidersFeatureFlags` [pkg/github/feature_flags.go:90-94]() (e.g., `remote_mcp_ui_apps`) are automatically enabled.
3. **Allowlist Validation:** All flags must exist in `github.AllowedFeatureFlags` [pkg/github/feature_flags.go:41-51]().

```mermaid
graph LR
    subgraph Inputs["Inputs"]
        ExplicitFlags[("EnabledFeatures []string")]
        InsidersMode[("InsidersMode bool")]
    end
    
    subgraph Resolution["github.ResolveFeatureFlags()"]
        AllowedFeatureFlags["github.AllowedFeatureFlags<br/>(MCPAppsFeatureFlag,<br/>FeatureFlagIssuesGranular,<br/>FeatureFlagPullRequestsGranular,<br/>FeatureFlagFileBlame,<br/>FeatureFlagIssueDependencies,<br/>FeatureFlagDuplicateDetection)"]
        InsidersFeatureFlags["github.InsidersFeatureFlags<br/>(MCPAppsFeatureFlag,<br/>FeatureFlagCSVOutput,<br/>FeatureFlagFileBlame,<br/>FeatureFlagIssueDependencies)"]
        
        FilterExplicit["Filter Explicit Flags<br/>(against AllowedFeatureFlags)"]
        ApplyInsiders["Apply Insiders Flags<br/>(union with InsidersFeatureFlags)"]
    end
    
    subgraph Result["Effective Flags"]
        EffectiveFlagSet["map[string]bool"]
    end
    
    ExplicitFlags --> FilterExplicit
    AllowedFeatureFlags --> FilterExplicit
    
    InsidersMode --> ApplyInsiders
    InsidersFeatureFlags --> ApplyInsiders
    
    FilterExplicit --> ApplyInsiders
    ApplyInsiders --> EffectiveFlagSet
```

Sources: [pkg/github/feature_flags.go:1-56](), [internal/ghmcp/server.go:118-118](), [pkg/github/feature_flags.go:84-97]()

### Insiders Mode
Insiders mode provides access to experimental features. For example, it enables the `remote_mcp_ui_apps` feature flag [pkg/github/feature_flags.go:58]() which exposes interactive UI forms for tools like `issue_write` [pkg/github/__toolsnaps__/issue_write.snap:1-9]() and `create_pull_request` [pkg/github/__toolsnaps__/create_pull_request.snap:1-9]().
- **Flag:** `remote_mcp_ui_apps` [pkg/github/feature_flags.go:6]()
- **Activation:** `--insiders` (local) [cmd/github-mcp-server/main.go:125]() or `/insiders` (remote) [README.md:118]().

Sources: [docs/insiders-features.md:1-22](), [pkg/github/feature_flags.go:1-63](), [README.md:118](), [cmd/github-mcp-server/main.go:125](), [pkg/github/__toolsnaps__/issue_write.snap:1-9](), [pkg/github/__toolsnaps__/create_pull_request.snap:1-9]()

## Security and Access Control

### Read-Only Mode
When `ReadOnly` is enabled [pkg/github/server.go:43](), the `inventory.Builder` filters the toolset to include only tools with the `ReadOnlyHint: true` annotation. This takes precedence over all other configurations to ensure no write operations are exposed [internal/ghmcp/server.go:142]().

Sources: [internal/ghmcp/server.go:142](), [docs/server-configuration.md:29-29](), [pkg/github/server.go:43]()

### Lockdown Mode
Lockdown mode restricts repository access based on the authenticated user's permissions.
- **Implementation:** Uses `lockdown.RepoAccessCache` [internal/ghmcp/server.go:115]() to verify push access.
- **Configuration:** Enabled via `--lockdown-mode` [cmd/github-mcp-server/main.go:124](). The cache TTL is configurable via `--repo-access-cache-ttl` [cmd/github-mcp-server/main.go:111]() (default 5 minutes).

Sources: [internal/ghmcp/server.go:87-96](), [cmd/github-mcp-server/main.go:175-177](), [cmd/github-mcp-server/main.go:111](), [cmd/github-mcp-server/main.go:124]()

### PAT Scope Filtering
For Classic Personal Access Tokens (`ghp_`), the server performs **Scope Filtering**:
1. It makes a HEAD request to the GitHub API to discover scopes from the `X-OAuth-Scopes` header.
2. It uses `github.CreateToolScopeFilter` [internal/ghmcp/server.go:150]() to hide tools that require scopes the token lacks.
3. Read-only repository tools (e.g., `get_file_contents`) are exempt from filtering to allow public repository access.

Sources: [docs/scope-filtering.md:1-70](), [internal/ghmcp/server.go:150-152]()

## Operational Settings

### GitHub Host
The `--host` flag [cmd/github-mcp-server/main.go:113]() allows targeting GitHub Enterprise Server (GHES) or GitHub Enterprise Cloud (GHEC) with data residency. The server uses `utils.NewAPIHost` [internal/ghmcp/server.go:137]() to resolve appropriate REST, GraphQL, and Raw content URLs.

Sources: [internal/ghmcp/server.go:42-61](), [cmd/github-mcp-server/main.go:173-173](), [cmd/github-mcp-server/main.go:113](), [internal/ghmcp/server.go:137]()

### Content Window Size
The `--content-window-size` flag [cmd/github-mcp-server/main.go:123]() (default 5000) limits the amount of text returned by file reading or log retrieval tools to prevent context window overflow in LLMs.

Sources: [cmd/github-mcp-server/main.go:174-174](), [internal/ghmcp/server.go:135-135](), [cmd/github-mcp-server/main.go:123]()

---

# Page: Core Components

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

# Page: Server Initialization and MCP Protocol

# Server Initialization and MCP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [docs/streamable-http.md](docs/streamable-http.md)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [internal/ghmcp/server_test.go](internal/ghmcp/server_test.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/github/tools_test.go](pkg/github/tools_test.go)
- [pkg/http/handler.go](pkg/http/handler.go)
- [pkg/http/handler_test.go](pkg/http/handler_test.go)
- [pkg/http/oauth/oauth.go](pkg/http/oauth/oauth.go)
- [pkg/http/oauth/oauth_test.go](pkg/http/oauth/oauth_test.go)
- [pkg/http/server.go](pkg/http/server.go)
- [pkg/http/server_test.go](pkg/http/server_test.go)
- [pkg/utils/api.go](pkg/utils/api.go)
- [pkg/utils/api_test.go](pkg/utils/api_test.go)

</details>



## Purpose and Scope

This document covers the server initialization process, MCP (Model Context Protocol) implementation, middleware stack, and request routing mechanisms in the GitHub MCP Server. It explains how the server starts up, processes JSON-RPC messages, and routes requests to tool handlers.

For configuration options and feature flags, see [Configuration](#1.3). For tool registration and inventory management, see [Toolsets and Tool Organization](#2.2). For GitHub API client usage, see [GitHub Client Management](#2.3).

## Server Initialization Flow

The server initialization follows a multi-stage process that sets up configuration, clients, inventory, and middleware.

### CLI Entry Point and Configuration

The server starts from the `main()` function which uses Cobra for command-line parsing and Viper for configuration management.

```mermaid
graph TB
    main["main()<br/>cmd/github-mcp-server/main.go"]
    rootCmd["rootCmd.Execute()"]
    stdioCmd["stdioCmd.RunE"]
    httpCmd["httpCmd.RunE"]
    initConfig["initConfig()<br/>Viper setup"]
    viper["Viper Configuration<br/>Merges CLI flags + Env vars"]
    config["StdioServerConfig / ServerConfig<br/>Parsed configuration"]
    runServer["ghmcp.RunStdioServer() / ghhttp.RunHTTPServer()"]
    
    main --> rootCmd
    main --> initConfig
    initConfig --> viper
    rootCmd --> stdioCmd
    rootCmd --> httpCmd
    stdioCmd --> viper
    httpCmd --> viper
    viper --> config
    config --> runServer
    
    style main fill:#f9f9f9
    style config fill:#f9f9f9
```

**Figure 1: CLI Entry Point and Configuration Flow**

The CLI initialization happens in stages:
1. `init()` function [cmd/github-mcp-server/main.go:157-177]() registers all global flags and binds them to Viper.
2. `initConfig()` [cmd/github-mcp-server/main.go:210-215]() sets up Viper with environment variable prefix `GITHUB_` and automatic env binding.
3. `stdioCmd.RunE` [cmd/github-mcp-server/main.go:37-161]() or `httpCmd.RunE` [cmd/github-mcp-server/main.go:164-200]() parses configuration values from Viper.
4. Configuration is passed to `RunStdioServer()` or `RunHTTPServer()`.

**Key Configuration Processing:**

| Configuration Item | CLI Flag | Environment Variable | Notes |
|-------------------|----------|---------------------|-------|
| Token | N/A | `GITHUB_PERSONAL_ACCESS_TOKEN` | Required for stdio [cmd/github-mcp-server/main.go:43-44]() |
| Toolsets | `--toolsets` | `GITHUB_TOOLSETS` | Comma-separated, parsed via `UnmarshalKey` [cmd/github-mcp-server/main.go:79-84]() |
| Tools | `--tools` | `GITHUB_TOOLS` | Comma-separated, additive to toolsets [cmd/github-mcp-server/main.go:88-93]() |
| Features | `--features` | `GITHUB_FEATURES` | Feature flag names [cmd/github-mcp-server/main.go:104-109]() |
| Read-Only | `--read-only` | `GITHUB_READ_ONLY` | Boolean flag [cmd/github-mcp-server/main.go:119]() |
| Lockdown Mode | `--lockdown-mode` | `GITHUB_LOCKDOWN_MODE` | Boolean flag [cmd/github-mcp-server/main.go:124]() |
| Insider Mode | `--insiders` | `GITHUB_INSIDERS` | Boolean flag [cmd/github-mcp-server/main.go:125]() |

Sources: [cmd/github-mcp-server/main.go:31-200](), [cmd/github-mcp-server/main.go:157-177]()

### NewMCPServer Construction

The core initialization happens in `NewStdioMCPServer()` which orchestrates client creation, inventory building, and middleware setup.

```mermaid
graph TD
    NewStdioMCPServer["NewStdioMCPServer()<br/>internal/ghmcp/server.go:136"]
    createGitHubClients["createGitHubClients()<br/>internal/ghmcp/server.go:42"]
    createFeatureChecker["createFeatureChecker()<br/>internal/ghmcp/server.go:153"]
    
    inventoryBuilder["github.NewInventory()<br/>internal/ghmcp/server.go:178"]
    applyFilters["WithDeprecatedAliases()<br/>WithReadOnly()<br/>WithToolsets()<br/>WithTools()<br/>WithFeatureChecker()"]
    buildInventory["inventoryBuilder.Build()<br/>internal/ghmcp/server.go:192"]
    
    createBaseDeps["github.NewBaseDeps()<br/>internal/ghmcp/server.go:161"]
    createMCPServer["github.NewMCPServer()<br/>pkg/github/server.go:86"]
    addMiddleware["AddReceivingMiddleware<br/>pkg/github/server.go:115"]
    registerTools["inv.RegisterAll()<br/>pkg/github/server.go:120"]
    registerUIResources["RegisterUIResources()<br/>pkg/github/server.go:135"]
    
    NewStdioMCPServer --> createGitHubClients
    NewStdioMCPServer --> createFeatureChecker
    NewStdioMCPServer --> inventoryBuilder
    inventoryBuilder --> applyFilters
    applyFilters --> buildInventory
    
    NewStdioMCPServer --> createBaseDeps
    NewStdioMCPServer --> createMCPServer
    createMCPServer --> addMiddleware
    createMCPServer --> registerTools
    createMCPServer --> registerUIResources
    
    style NewStdioMCPServer fill:#f9f9f9
    style buildInventory fill:#f9f9f9
```

**Figure 2: NewMCPServer Construction Flow**

Sources: [internal/ghmcp/server.go:136-205](), [pkg/github/server.go:86-139]()

### GitHub Clients Creation

The `createGitHubClients()` function creates all required GitHub API clients:

```mermaid
graph TD
    createGitHubClients["createGitHubClients()<br/>internal/ghmcp/server.go:42"]
    
    apiHostResolver["utils.APIHostResolver<br/>(e.g., utils.APIHost)"]
    
    restURL["apiHost.BaseRESTURL()"]
    uploadURL["apiHost.UploadURL()"]
    graphQLURL["apiHost.GraphqlURL()"]
    rawURL["apiHost.RawURL()"]
    
    restUATransport["transport.UserAgentTransport"]
    bearerAuthTransportRest["transport.BearerAuthTransport<br/>(if TokenProvider)"]
    restClient["gogithub.NewClient()<br/>REST API v3"]
    
    graphQLFeaturesTransport["transport.GraphQLFeaturesTransport"]
    bearerAuthTransportGQL["transport.BearerAuthTransport"]
    gqlHTTPClient["http.Client"]
    gqlClient["githubv4.NewEnterpriseClient()<br/>GraphQL API v4"]
    
    rawClient["raw.NewClient()<br/>Raw content downloads"]
    
    repoAccessCache["lockdown.RepoAccessCache<br/>if LockdownMode enabled"]
    
    githubClients["githubClients struct<br/>internal/ghmcp/server.go:33"]
    
    createGitHubClients --> apiHostResolver
    apiHostResolver --> restURL
    apiHostResolver --> uploadURL
    apiHostResolver --> graphQLURL
    apiHostResolver --> rawURL
    
    restURL & uploadURL --> restUATransport
    restUATransport --> bearerAuthTransportRest
    bearerAuthTransportRest --> restClient
    
    graphQLURL --> graphQLFeaturesTransport
    graphQLFeaturesTransport --> bearerAuthTransportGQL
    bearerAuthTransportGQL --> gqlHTTPClient
    gqlHTTPClient --> gqlClient
    
    rawURL --> rawClient
    
    gqlClient & restClient --> repoAccessCache
    
    restClient --> githubClients
    gqlClient --> githubClients
    rawClient --> githubClients
    repoAccessCache --> githubClients
    
    style createGitHubClients fill:#f9f9f9
    style githubClients fill:#f9f9f9
```

**Figure 3: GitHub Clients Creation**

The `githubClients` struct [internal/ghmcp/server.go:33-39]() holds all API clients:

```go
type githubClients struct {
	rest         *gogithub.Client
	restUATransp *transport.UserAgentTransport
	gql          *githubv4.Client
	gqlHTTP      *http.Client // retained for middleware to modify transport
	raw          *raw.Client
	repoAccess   *lockdown.RepoAccessCache
}
```

**Client Configuration Details:**

1. **REST Client** [internal/ghmcp/server.go:70-89](): 
   - Created via `gogithub.NewClient()`
   - Uses `transport.UserAgentTransport` to set `User-Agent` to `github-mcp-server/{version}`.
   - If `TokenProvider` is configured, it uses `transport.BearerAuthTransport` for dynamic token provision. Otherwise, `gogithub.WithAuthToken(cfg.Token)` is used.
2. **GraphQL Client** [internal/ghmcp/server.go:94-106]():
   - Uses `http.Client` with `transport.BearerAuthTransport` and `transport.GraphQLFeaturesTransport`.
   - Created via `githubv4.NewEnterpriseClient()`.
3. **Raw Client** [internal/ghmcp/server.go:108-112]():
   - Created via `raw.NewClient()`, sharing the REST client's underlying HTTP transport.
4. **RepoAccessCache** [internal/ghmcp/server.go:115-124]():
   - Initialized if `LockdownMode` is enabled.
   - Manages TTL-based caching for repository access checks, configurable via `RepoAccessTTL`.

Sources: [internal/ghmcp/server.go:42-134](), [pkg/utils/api.go:30-59]()

### Toolset Resolution

The `ResolvedEnabledToolsets()` function determines which toolsets should be enabled based on configuration:

| Configuration State | Result | Explanation |
|-------------------|--------|-------------|
| `EnabledToolsets` specified | As configured | Uses the explicit list [pkg/github/server.go:143-145]() |
| Only `EnabledTools` specified | `[]string{}` | When specific tools are requested but no toolsets, no default toolsets are used [pkg/github/server.go:146-151]() |
| Default (nothing specified) | `nil` | Indicates "use defaults" in inventory [pkg/github/server.go:153-154]() |

Sources: [pkg/github/server.go:141-154]()

## MCP Protocol Implementation

The MCP protocol implementation is provided by the `go-sdk` from modelcontextprotocol.

### Server Creation

The `NewMCPServer()` function creates an MCP server instance using `mcp.ServerOptions`:

```go
serverOpts := &mcp.ServerOptions{
    Instructions:      inv.Instructions(),
    Logger:            cfg.Logger,
    CompletionHandler: CompletionsHandler(deps.GetClient),
    Capabilities: &mcp.ServerCapabilities{ // Explicitly declare capabilities
        Tools:     &mcp.ToolCapabilities{},
        Prompts:   &mcp.PromptCapabilities{},
        Resources: &mcp.ResourceCapabilities{},
    },
}
```

The `Capabilities` field is explicitly set to avoid the SDK inferring `listChanged:true` for tools, prompts, and resources. The GitHub MCP server has a static set of these items and does not mutate them at runtime, so it never emits `list_changed` notifications [pkg/github/server.go:96-103]().

Sources: [pkg/github/server.go:86-109]()

## Middleware Stack

The server uses a middleware stack applied via `AddReceivingMiddleware()`.

```mermaid
graph TD
    Request["Incoming MCP Request"]
    
    Layer1["Layer 1: addUserAgentsMiddleware<br/>internal/ghmcp/server.go:202"]
    Layer2["Layer 2: InjectDepsMiddleware<br/>pkg/github/server.go:116"]
    Layer3["Layer 3: addGitHubAPIErrorToContext<br/>pkg/github/server.go:117"]
    
    Handler["Tool Handler"]
    
    Request --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Handler
    
    style Layer1 fill:#f9f9f9
    style Layer2 fill:#f9f9f9
    style Layer3 fill:#f9f9f9
```

**Figure 4: Middleware Stack Execution Order**

The order of middleware application is crucial. Middleware added first runs "further out" from the handler, meaning it processes the request first and the response last.

### User-Agent Middleware

The `addUserAgentsMiddleware` [internal/ghmcp/server.go:202]() sets the User-Agent header for GitHub API requests. This middleware is applied first to ensure all subsequent API calls carry the correct User-Agent.

### Dependency Injection

The `InjectDepsMiddleware` [pkg/github/server.go:116]() injects tool dependencies into the context. This allows tool handlers to access clients and configuration via `github.DepsFromContext(ctx)`.

### GitHub API Error Context

The `addGitHubAPIErrorToContext` middleware [pkg/github/server.go:170-177]() ensures the context is prepared for error tracking. It clears any previous errors and provides a fresh context for `gherrors.ContextWithGitHubErrors`. This middleware is applied last in the `github.NewMCPServer` chain so that it runs closest to the tool handler, ensuring all errors are captured.

Sources: [pkg/github/server.go:115-117](), [pkg/github/server.go:170-177](), [internal/ghmcp/server.go:202]()

## Request Processing and Tool Registration

Tools are registered into the server from the inventory:

1. **Inventory Registration**: `inv.RegisterAll(ctx, ghServer, deps, cfg.ToolHandlerMiddleware...)` [pkg/github/server.go:120]() iterates through enabled toolsets and registers their tools. It also applies any `ToolHandlerMiddleware` defined in the server configuration.
2. **App UI Resources**: If `UIAssetsAvailable()` is true, static HTML resources for MCP App UIs are registered via `RegisterUIResources()` [pkg/github/server.go:134-136](). This ensures both HTTP and stdio servers can serve these resources.

Sources: [pkg/github/server.go:116-126](), [pkg/github/server.go:134-136]()

## HTTP Server Specifics

When running in HTTP mode, additional middleware and routing are configured.

```mermaid
graph TD
    HTTP_Request["Incoming HTTP Request"]
    
    SetCorsHeaders["middleware.SetCorsHeaders"]
    ExtractUserToken["middleware.ExtractUserToken"]
    WithRequestConfig["middleware.WithRequestConfig"]
    WithMCPParse["middleware.WithMCPParse"]
    WithPATScopes["middleware.WithPATScopes"]
    WithScopeChallenge["middleware.WithScopeChallenge<br/>(if ScopeChallenge enabled)"]
    
    InventoryFactory["inventoryFactoryFunc(r)<br/>pkg/http/handler.go:188"]
    GitHubMCPServerFactory["githubMcpServerFactory(r, deps, inv, cfg)<br/>pkg/http/handler.go:207"]
    
    MCP_Server_ServeHTTP["mcp.Server.ServeHTTP"]
    
    HTTP_Request --> SetCorsHeaders
    SetCorsHeaders --> ExtractUserToken
    ExtractUserToken --> WithRequestConfig
    WithRequestConfig --> WithMCPParse
    WithMCPParse --> WithPATScopes
    WithPATScopes --> WithScopeChallenge
    WithScopeChallenge --> InventoryFactory
    InventoryFactory --> GitHubMCPServerFactory
    GitHubMCPServerFactory --> MCP_Server_ServeHTTP
```

**Figure 5: HTTP Request Processing Flow**

The `http.Handler` [pkg/http/handler.go:31-44]() manages the HTTP request lifecycle.

1. **Middleware Registration**: `handler.RegisterMiddleware(r chi.Router)` [pkg/http/handler.go:133-144]() applies several HTTP-specific middlewares:
   - `middleware.ExtractUserToken`: Extracts authentication tokens from headers.
   - `middleware.WithRequestConfig`: Populates request context with configuration details.
   - `middleware.WithMCPParse`: Parses incoming MCP JSON-RPC requests.
   - `middleware.WithPATScopes`: Fetches and injects PAT scopes into the context for filtering.
   - `middleware.WithScopeChallenge`: If enabled, handles OAuth scope challenges.
2. **Route Registration**: `handler.RegisterRoutes(r chi.Router)` [pkg/http/handler.go:146-160]() sets up various routes, including `/`, `/readonly`, `/insiders`, and `/x/{toolset}`. These routes use `chi` middleware to inject specific configuration (e.g., read-only mode, toolset selection) into the request context.
3. **Inventory and Server Creation per Request**: For each HTTP request, `handler.ServeHTTP` [pkg/http/handler.go:187-200]() dynamically creates an `inventory.Inventory` and a `mcp.Server` instance. This allows request-specific configurations (like `ReadOnly` mode, `EnabledToolsets`, `EnabledFeatures`, `TokenScopes`) to be applied.
   - `inventoryFactoryFunc(r)` [pkg/http/handler.go:188]() builds the inventory based on request context.
   - `githubMcpServerFactory(r, h.deps, invToUse, &github.MCPServerConfig{...})` [pkg/http/handler.go:207-219]() creates the MCP server instance with the request-specific inventory and configuration.

Sources: [pkg/http/handler.go:31-219](), [pkg/http/server.go:203-211]()

## Testing Infrastructure

The server initialization is tested using `stubDeps` [pkg/github/server_test.go:28-38]() which implements the `ToolDependencies` interface.

```go
func TestNewMCPServer_CreatesSuccessfully(t *testing.T) {
    // ... config setup ...
    server, err := NewMCPServer(context.Background(), &cfg, deps, inv)
    require.NoError(t, err)
    require.NotNil(t, server)
}
```

This ensures that the middleware stack and tool registration logic are correctly wired during startup [pkg/github/server_test.go:153-193]().

HTTP handler tests use mock tools and simulate various request contexts to verify correct filtering and routing behavior [pkg/http/handler_test.go:70-166]().

Sources: [pkg/github/server_test.go:28-74](), [pkg/github/server_test.go:153-193](), [pkg/http/handler_test.go:70-166]()

---

# Page: Toolsets and Tool Organization

# Toolsets and Tool Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [internal/ghmcp/oauth.go](internal/ghmcp/oauth.go)
- [internal/oauth/manager.go](internal/oauth/manager.go)
- [internal/oauth/manager_test.go](internal/oauth/manager_test.go)
- [pkg/github/__toolsnaps__/search_issues.snap](pkg/github/__toolsnaps__/search_issues.snap)
- [pkg/github/__toolsnaps__/search_pull_requests.snap](pkg/github/__toolsnaps__/search_pull_requests.snap)
- [pkg/github/dependencies.go](pkg/github/dependencies.go)
- [pkg/github/inventory.go](pkg/github/inventory.go)
- [pkg/github/search_semantic_test.go](pkg/github/search_semantic_test.go)
- [pkg/github/search_utils.go](pkg/github/search_utils.go)
- [pkg/github/tools.go](pkg/github/tools.go)
- [pkg/inventory/builder.go](pkg/inventory/builder.go)
- [pkg/inventory/filters.go](pkg/inventory/filters.go)
- [pkg/inventory/instructions.go](pkg/inventory/instructions.go)
- [pkg/inventory/instructions_test.go](pkg/inventory/instructions_test.go)
- [pkg/inventory/prompts.go](pkg/inventory/prompts.go)
- [pkg/inventory/registry.go](pkg/inventory/registry.go)
- [pkg/inventory/registry_test.go](pkg/inventory/registry_test.go)
- [pkg/inventory/resources.go](pkg/inventory/resources.go)
- [pkg/inventory/server_tool.go](pkg/inventory/server_tool.go)
- [pkg/inventory/server_tool_test.go](pkg/inventory/server_tool_test.go)

</details>



The Toolsets System organizes the 100+ GitHub API tools into logical functional groups called toolsets. This modular architecture enables selective tool enablement through configuration, allowing users to control which GitHub capabilities are exposed to AI assistants.

This document covers the toolset organization system, inventory management, tool metadata, feature flags, and registration modes.

## Overview

The system provides three layers of organization:

1.  **Toolset Metadata**: Descriptive information (ID, description, icon, default status) defined in `ToolsetMetadata` [pkg/inventory/server_tool.go:23-37]().
2.  **Tool Inventory**: A collection of tools, resources, and prompts managed by the `Inventory` struct [pkg/inventory/registry.go:27-63]().
3.  **Tool Inventory Builder**: A builder pattern implementation used to construct and filter the inventory based on server configuration [pkg/inventory/builder.go:42-56]().

Tools are statically defined in `AllTools()` [pkg/github/inventory.go:18]() with embedded toolset associations, then filtered and organized by the `Inventory` builder.

## Core Components

### ServerTool Structure

The `ServerTool` struct represents an MCP tool with its associated metadata and handler logic.

```mermaid
classDiagram
    class ServerTool {
        +mcp.Tool Tool
        +ToolsetMetadata Toolset
        +HandlerFunc HandlerFunc
        +string FeatureFlagEnable
        +string[] FeatureFlagDisable
        +func Enabled(ctx) (bool, error)
        +string MinimumProtocolVersion
        +ElicitationMode RequiredElicitationMode
        +string[] RequiredScopes
        +string[] AcceptedScopes
        +[][]string RequiredScopeGroups
        +IsReadOnly() bool
        +HasHandler() bool
        +Handler(deps any) mcp.ToolHandler
        +RegisterFunc(s *mcp.Server, deps any, middleware ...ToolHandlerMiddleware)
    }
    
    class ToolsetMetadata {
        +ToolsetID ID
        +string Description
        +bool Default
        +string Icon
        +func InstructionsFunc(inv *Inventory) string
        +Icons() mcp.Icon[]
    }

    ServerTool *-- ToolsetMetadata
```

Sources: [pkg/inventory/server_tool.go:50-104](), [pkg/inventory/server_tool.go:23-44]()

### Toolset Metadata and Inventory Management

Toolsets are defined using `ToolsetMetadata` constants in `pkg/github/tools.go`. These constants specify whether a toolset is enabled by default and which icon represents it.

**Inventory to Code Entity Mapping:**

```mermaid
graph TB
    subgraph "Natural Language Space (Toolsets)"
        NL_Repos["'repos' toolset"]
        NL_Issues["'issues' toolset"]
        NL_Default["'default' collection"]
    end

    subgraph "Code Entity Space (pkg/github/tools.go)"
        MD_Repos["ToolsetMetadataRepos"]
        MD_Issues["ToolsetMetadataIssues"]
        MD_Default["ToolsetMetadataDefault"]
    end

    subgraph "Logic (pkg/inventory/registry.go)"
        INV["Inventory struct"]
        INV_TOOLS["Inventory.tools []ServerTool"]
        INV_FILTER["isToolEnabled(ctx, tool)"]
    end

    NL_Repos --> MD_Repos
    NL_Issues --> MD_Issues
    NL_Default --> MD_Default

    MD_Repos --> INV
    MD_Issues --> INV
    INV --> INV_TOOLS
    INV_TOOLS --> INV_FILTER
```

Sources: [pkg/github/tools.go:20-148](), [pkg/inventory/registry.go:27-63](), [pkg/inventory/filters.go:61-101]()

## AllTools Function

The `AllTools()` function is the central registry for all available tools in the GitHub MCP server. It returns a slice of `inventory.ServerTool` objects.

| Toolset ID | Metadata Constant | Example Tools |
| :--- | :--- | :--- |
| `context` | `ToolsetMetadataContext` | `get_me`, `get_teams` |
| `repos` | `ToolsetMetadataRepos` | `get_file_contents`, `push_files`, `search_code` |
| `issues` | `ToolsetMetadataIssues` | `issue_read`, `issue_write`, `add_issue_comment` |
| `pull_requests` | `ToolsetMetadataPullRequests` | `pull_request_read`, `merge_pull_request` |
| `actions` | `ToolsetMetadataActions` | `actions_list`, `actions_get`, `actions_run_trigger` |
| `projects` | `ToolsetMetadataProjects` | `projects_list`, `projects_get`, `projects_write` |

Sources: [pkg/github/inventory.go:18](), [pkg/github/tools.go:31-125]()

## Inventory Builder and Filtering

The `Inventory` is constructed using a `Builder` [pkg/inventory/builder.go:42-56](). This builder applies several layers of filtering to determine which tools are ultimately exposed to the MCP client.

### Data Flow: Natural Language Request to Code Filtering

```mermaid
graph LR
    subgraph "Natural Language Config"
        Req["--toolsets=repos,issues<br/>--read-only=true"]
    end

    subgraph "Builder Configuration (pkg/inventory/builder.go)"
        B_Sets["WithToolsets(['repos', 'issues'])"]
        B_RO["WithReadOnly(true)"]
        B_Exclude["WithExcludeTools(['tool_to_exclude'])"]
        B_Additional["WithTools(['additional_tool'])"]
        B_FeatureChecker["WithFeatureChecker(checker)"]
    end

    subgraph "Inventory Filtering (pkg/inventory/filters.go)"
        F_Loop["AvailableTools(ctx)"]
        F_Check["isToolEnabled(ctx, tool)"]
        
        F_Check --> C1{"Tool.Enabled()?"}
        C1 -->|Yes| C2{"Read Only?"}
        C2 -->|Allowed| C3{"Builder Filters (e.g., ExcludeTools, Feature Flags)?"}
        C3 -->|Allowed| C4{"Additional Tools (bypasses toolset filter)?"}
        C4 -->|Yes| Final["Include Tool"]
        C4 -->|No| C5{"Toolset Enabled?"}
        C5 -->|Yes| Final
    end

    Req --> B_Sets
    Req --> B_RO
    Req --> B_Exclude
    Req --> B_Additional
    Req --> B_FeatureChecker

    B_Sets --> F_Loop
    B_RO --> F_Loop
    B_Exclude --> F_Loop
    B_Additional --> F_Loop
    B_FeatureChecker --> F_Loop

    F_Loop --> F_Check
```

The `isToolEnabled` function [pkg/inventory/filters.go:85-121]() orchestrates the filtering process:
1.  **Tool's `Enabled` function**: Allows a tool to self-determine its availability based on arbitrary logic [pkg/inventory/filters.go:87-96]().
2.  **Read-only filter**: Excludes write-capable tools if the inventory is configured for read-only mode [pkg/inventory/filters.go:98-101]().
3.  **Builder filters**: A pipeline of `ToolFilter` functions, including the `CreateExcludeToolsFilter` [pkg/inventory/builder.go:173-184]() and the feature flag filter [pkg/inventory/filters.go:72-75]().
4.  **Additional tools**: Tools specified via `WithTools` [pkg/inventory/builder.go:123-127]() are included regardless of their toolset status, but still respect read-only and other filters [pkg/inventory/filters.go:112-115]().
5.  **Toolset filter**: Checks if the tool's associated toolset is enabled [pkg/inventory/filters.go:117-119]().

Sources: [pkg/inventory/builder.go:112-116](), [pkg/inventory/builder.go:93-96](), [pkg/inventory/filters.go:61-101](), [pkg/inventory/filters.go:106-124](), [pkg/inventory/builder.go:123-127](), [pkg/inventory/builder.go:160-170]()

### Feature Flags

Feature flags provide granular control over tool availability.
*   A tool can specify `FeatureFlagEnable` [pkg/inventory/server_tool.go:70-72]() to require a flag to be active.
*   A tool can specify `FeatureFlagDisable` [pkg/inventory/server_tool.go:74-77]() to be excluded if any listed flag is active.
*   The `WithFeatureChecker` builder option [pkg/inventory/builder.go:129-145]() installs a `FeatureFlagChecker` [pkg/inventory/filters.go:13-15]() which is used by the `createFeatureFlagFilter` [pkg/inventory/filters.go:72-75]() to gate tools.

Sources: [pkg/inventory/server_tool.go:70-77](), [pkg/inventory/builder.go:129-145](), [pkg/inventory/filters.go:13-15](), [pkg/inventory/filters.go:72-75]()

### Special Toolset Keywords

The system supports special keywords during initialization:
*   **`all`**: Enables every registered toolset [pkg/github/tools.go:21-25]().
*   **`default`**: Expands to toolsets where `Default: true` (Context, Repos, Issues, PRs, Users, Copilot) [pkg/github/tools.go:26-30]().

Sources: [pkg/github/tools.go:21-30](), [pkg/inventory/registry_test.go:31-37]()

## Dynamic Toolset Discovery

Dynamic discovery allows clients to browse and enable toolsets at runtime using the `dynamic` toolset [pkg/github/tools.go:126-130]().

*   **`list_available_toolsets`**: Lists all toolsets, their descriptions, and current enablement status.
*   **`get_toolset_tools`**: Lists the tools contained within a specific toolset.
*   **`enable_toolset`**: Dynamically enables a toolset for the current session.

Implementation of these tools resides in `pkg/github/dynamic_tools.go`.

Sources: [pkg/github/tools.go:126-130](), [pkg/github/inventory.go:18]() (referenced by purpose).

## Tool Inventory Management for Requests

To optimize performance, especially in the remote server where new instances may be created per request, the `Inventory` provides `ForMCPRequest` [pkg/inventory/registry.go:102-153]().

This function creates a shallow copy of the inventory containing only the items relevant to the specific MCP method being called:
*   **`tools/list`**: Returns all filtered tools [pkg/inventory/registry.go:134-135]().
*   **`tools/call`**: Returns only the specific tool being invoked [pkg/inventory/registry.go:136-140]().
*   **`resources/list`**: Returns only resource templates [pkg/inventory/registry.go:141-142]().

Sources: [pkg/inventory/registry.go:102-153]()

---

# Page: GitHub Client Management

# GitHub Client Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [internal/ghmcp/oauth.go](internal/ghmcp/oauth.go)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [internal/oauth/manager.go](internal/oauth/manager.go)
- [internal/oauth/manager_test.go](internal/oauth/manager_test.go)
- [pkg/github/dependencies.go](pkg/github/dependencies.go)
- [pkg/github/dependencies_test.go](pkg/github/dependencies_test.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/inventory/server_tool.go](pkg/inventory/server_tool.go)
- [pkg/inventory/server_tool_test.go](pkg/inventory/server_tool_test.go)
- [pkg/observability/metrics/metrics.go](pkg/observability/metrics/metrics.go)
- [pkg/observability/metrics/noop_sink.go](pkg/observability/metrics/noop_sink.go)
- [pkg/observability/metrics/noop_sink_test.go](pkg/observability/metrics/noop_sink_test.go)

</details>



This page documents the multi-client architecture used by the GitHub MCP Server to interact with GitHub's APIs. The system maintains three parallel GitHub API clients (REST, GraphQL, and Raw) with different authentication and configuration strategies, providing tools with the appropriate client based on their operational requirements.

For information about how these clients are accessed by tool handlers, see [Parameter Validation and Error Handling](#2.4). For server initialization and middleware configuration, see [Server Initialization and MCP Protocol](#2.1).

---

## Multi-Client Architecture

The GitHub MCP Server maintains three distinct API clients simultaneously, each optimized for different types of operations:

**Natural Language to Code Entity Space: Client Structure**

```mermaid
graph TB
    subgraph "githubClients Structure [internal/ghmcp/server.go:33-39]"
        GHC["githubClients"]
        REST["rest: *gogithub.Client"]
        RESTUATransp["restUATransp: *transport.UserAgentTransport"]
        GQL["gql: *githubv4.Client"]
        GQLHTTP["gqlHTTP: *http.Client"]
        RAW["raw: *raw.Client"]
        CACHE["repoAccess: *lockdown.RepoAccessCache"]
    end
    
    subgraph "Client Responsibilities"
        REST_OPS["REST Operations<br/>- CRUD operations<br/>- List/Get/Create/Update<br/>- Search operations"]
        GQL_OPS["GraphQL Operations<br/>- Complex nested queries<br/>- Project operations<br/>- Specific mutations"]
        RAW_OPS["Raw Content Operations<br/>- File downloads<br/>- Workflow logs<br/>- Streaming"]
    end
    
    subgraph "External APIs"
        GITHUB_REST["GitHub REST API v3"]
        GITHUB_GQL["GitHub GraphQL API v4"]
        GITHUB_RAW["GitHub Raw Content"]
    end
    
    GHC --> REST
    GHC --> RESTUATransp
    GHC --> GQL
    GHC --> GQLHTTP
    GHC --> RAW
    GHC --> CACHE
    
    REST --> REST_OPS
    GQL --> GQL_OPS
    RAW --> RAW_OPS
    
    REST_OPS --> GITHUB_REST
    GQL_OPS --> GITHUB_GQL
    RAW_OPS --> GITHUB_RAW
```

**Sources:** [internal/ghmcp/server.go:33-39](), [pkg/github/dependencies.go:76-108]()

### Client Types

| Client | Type | Purpose | Primary Use Cases |
|--------|------|---------|-------------------|
| `rest` | `*gogithub.Client` | Standard REST API v3 operations | Repository CRUD, issues, PRs, branches, commits [internal/ghmcp/server.go:34]() |
| `restUATransp` | `*transport.UserAgentTransport` | HTTP transport for REST client | Manages User-Agent header for REST requests [internal/ghmcp/server.go:35]() |
| `gql` | `*githubv4.Client` | GraphQL API v4 operations | Projects v2, review threads, complex nested queries [internal/ghmcp/server.go:36]() |
| `gqlHTTP` | `*http.Client` | HTTP client for GraphQL | Retained for middleware transport modifications [internal/ghmcp/server.go:37]() |
| `raw` | `*raw.Client` | Raw content downloads | File contents, workflow logs, efficient streaming [internal/ghmcp/server.go:38]() |
| `repoAccess` | `*lockdown.RepoAccessCache` | Repository access verification | Lockdown mode filtering and permission caching [internal/ghmcp/server.go:39]() |

**Sources:** [internal/ghmcp/server.go:33-39]()

---

## Client Creation and Initialization

All GitHub clients are created during server initialization through the `createGitHubClients` function.

**Natural Language to Code Entity Space: Initialization Flow**

```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant Server as "NewStdioMCPServer [internal/ghmcp/server.go:136]"
    participant Factory as "createGitHubClients [internal/ghmcp/server.go:42]"
    participant APIHost as "utils.APIHostResolver"
    participant Clients as "githubClients [internal/ghmcp/server.go:33]"
    
    Main->>Server: StdioServerConfig
    Server->>APIHost: NewAPIHost(cfg.Host)
    
    Server->>Factory: cfg, apiHost
    
    Factory->>Factory: Resolve URLs (REST, Upload, GraphQL, Raw)
    
    Factory->>Factory: Create REST client<br/>gogithub.NewClient()
    Note over Factory: Configure `UserAgentTransport`<br/>and `BearerAuthTransport` (if `TokenProvider` is set)
    
    Factory->>Factory: Create GraphQL client<br/>githubv4.NewEnterpriseClient()
    Note over Factory: Wrap with `BearerAuthTransport`<br/>and `GraphQLFeaturesTransport`
    
    Factory->>Factory: Create Raw client<br/>raw.NewClient()
    
    Factory->>Factory: Create RepoAccessCache<br/>lockdown.NewRepoAccessCache() (if `LockdownMode` enabled)
    
    Factory->>Clients: Return githubClients struct
    Clients->>Server: Client references
    
    Server->>Server: Create BaseDeps [pkg/github/dependencies.go:139]
    Server->>Main: *mcp.Server
```

**Sources:** [internal/ghmcp/server.go:42-134](), [internal/ghmcp/server.go:136-205](), [pkg/github/dependencies.go:139-161]()

### API Host Resolution

The `createGitHubClients` function utilizes an `apiHost` resolver to determine deployment-specific URLs for REST, GraphQL, and Raw content.

| Operation | Resolver Method | Use Case |
|-----------|-----------------|----------|
| **REST API** | `BaseRESTURL` | Primary endpoint for `gogithub.Client` [internal/ghmcp/server.go:43]() |
| **Uploads** | `UploadURL` | Asset uploads for releases [internal/ghmcp/server.go:48]() |
| **GraphQL** | `GraphqlURL` | Endpoint for `githubv4.Client` [internal/ghmcp/server.go:53]() |
| **Raw Content** | `RawURL` | Endpoint for `raw.Client` [internal/ghmcp/server.go:58]() |

**Sources:** [internal/ghmcp/server.go:42-61]()

---

## REST Client Configuration

The REST client uses the `google/go-github` library. It is initialized with a token and deployment-specific URLs.

- **User Agent**: A `transport.UserAgentTransport` is created with the server's version [internal/ghmcp/server.go:70-73]().
- **Authentication**:
    - If `cfg.TokenProvider` is set (e.g., for GitHub App authentication), a `transport.BearerAuthTransport` is used, which dynamically fetches the token for each request [internal/ghmcp/server.go:75-82]().
    - Otherwise, `gogithub.WithAuthToken(cfg.Token)` is used for static PATs [internal/ghmcp/server.go:83-87]().
- **Endpoints**: `BaseURL` and `UploadURL` are set using `gogithub.WithEnterpriseURLs` based on the resolved host [internal/ghmcp/server.go:81-82](), [internal/ghmcp/server.go:86-87]().

**Sources:** [internal/ghmcp/server.go:66-92]()

---

## GraphQL Client Configuration

The GraphQL client uses the `shurcooL/githubv4` library with a custom HTTP transport chain.

```mermaid
graph TB
    subgraph "GraphQL Client Transport Chain [internal/ghmcp/server.go:96-103]"
        DefaultHTTPTransport["http.DefaultTransport"]
        GraphQLFeaturesTransport["transport.GraphQLFeaturesTransport"]
        BearerAuthTransport["transport.BearerAuthTransport"]
        GQLHTTPClient["gqlHTTPClient: *http.Client"]
        GitHubV4Client["githubv4.Client"]
    end
    
    DefaultHTTPTransport --> GraphQLFeaturesTransport
    GraphQLFeaturesTransport --> BearerAuthTransport
    BearerAuthTransport --> GQLHTTPClient
    GQLHTTPClient --> GitHubV4Client
    
    subgraph "Transport Responsibilities"
        GraphQLFeaturesTransport_Role["Adds GraphQL-specific feature headers"]
        BearerAuthTransport_Role["Adds Authorization: Bearer {token}<br/>Supports dynamic token provider"]
    end
    
    GraphQLFeaturesTransport --> GraphQLFeaturesTransport_Role
    BearerAuthTransport --> BearerAuthTransport_Role
```

The `gqlHTTPClient` is configured with a `BearerAuthTransport` that wraps a `GraphQLFeaturesTransport` [internal/ghmcp/server.go:96-103](). The client is then constructed using `githubv4.NewEnterpriseClient(graphQLURL.String(), gqlHTTPClient)` [internal/ghmcp/server.go:106]().

**Sources:** [internal/ghmcp/server.go:94-106]()

---

## Raw Client Configuration

The Raw client is a specialized client for downloading raw content (files, logs) without JSON overhead.

- **Initialization**: Created via `raw.NewClient(restClient, rawURL)` [internal/ghmcp/server.go:109]().
- **Transport Sharing**: It shares the underlying HTTP transport of the REST client but targets the `rawURL` endpoint [internal/ghmcp/server.go:109]().

**Sources:** [internal/ghmcp/server.go:108-111]()

---

## Lockdown and Repo Access Cache

When `LockdownMode` is enabled in the `MCPServerConfig`, the server initializes a `lockdown.RepoAccessCache` to manage and cache repository permissions.

- **Initialization**: `lockdown.NewRepoAccessCache` is called with the GraphQL and REST clients [internal/ghmcp/server.go:126]().
- **Configuration**: Options like `lockdown.WithLogger` and `lockdown.WithTTL` can be applied [internal/ghmcp/server.go:118-123](). The `RepoAccessTTL` can be overridden via `MCPServerConfig` [pkg/github/server.go:58-59]().
- **Purpose**: This cache is used to determine if a user has sufficient access to a repository, particularly in lockdown mode, to prevent unauthorized operations.

**Sources:** [internal/ghmcp/server.go:115-127](), [pkg/github/server.go:58-59]()

---

## Client Access via ToolDependencies

Tool handlers do not interact with the `githubClients` struct directly. Instead, they use the `ToolDependencies` interface.

### ToolDependencies Interface

```go
type ToolDependencies interface {
	GetClient(ctx context.Context) (*gogithub.Client, error)
	GetGQLClient(ctx context.Context) (*githubv4.Client, error)
	GetRawClient(ctx context.Context) (*raw.Client, error)
	GetRepoAccessCache(ctx context.Context) (*lockdown.RepoAccessCache, error)
	// ... other methods
}
```

**Sources:** [pkg/github/dependencies.go:76-108]()

### BaseDeps Implementation

The `BaseDeps` struct is the standard implementation of `ToolDependencies` for the local server, storing the pre-created clients.

- **Construction**: `NewBaseDeps` takes the initialized clients and wraps them [pkg/github/dependencies.go:139-161]().
- **Context Injection**: The `InjectDepsMiddleware` ensures that these dependencies are available in the request context via `ContextWithDeps` [pkg/github/dependencies.go:33-49](). This allows tool handlers to retrieve clients using `MustDepsFromContext(ctx).GetClient(ctx)` [pkg/github/dependencies.go:60-68]().

**Sources:** [pkg/github/dependencies.go:113-161](), [pkg/github/dependencies.go:33-49](), [pkg/github/dependencies.go:60-68]()

---

## Testing Infrastructure

The codebase provides specialized helpers for mocking these clients in tests.

- **`stubDeps`**: A test implementation of `ToolDependencies` that allows providing mock client functions for `GetClient`, `GetGQLClient`, and `GetRawClient` [pkg/github/server_test.go:28-60](). This enables isolated testing of tool handlers without making actual network requests.
- **`stubClientFnFromHTTP`**: A helper to create a `stubDeps.clientFn` from a mock `http.Client` [pkg/github/server_test.go:84-89]().
- **`mockRESTPermissionServer`**: Creates a mock `gogithub.Client` that simulates repository permission responses for testing lockdown mode [pkg/github/server_test.go:113-128]().
- **`TestNewMCPServer_CreatesSuccessfully`**: Verifies that the server can be created and dependencies are correctly injected, ensuring that tool calls would not panic due to missing dependencies [pkg/github/server_test.go:152-193]().

**Sources:** [pkg/github/server_test.go:28-60](), [pkg/github/server_test.go:84-89](), [pkg/github/server_test.go:113-128](), [pkg/github/server_test.go:152-193]()

---

# Page: Parameter Validation and Error Handling

# Parameter Validation and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/streamable-http.md](docs/streamable-http.md)
- [pkg/errors/error.go](pkg/errors/error.go)
- [pkg/errors/error_test.go](pkg/errors/error_test.go)
- [pkg/github/params.go](pkg/github/params.go)
- [pkg/github/params_test.go](pkg/github/params_test.go)
- [pkg/http/oauth/oauth.go](pkg/http/oauth/oauth.go)
- [pkg/http/oauth/oauth_test.go](pkg/http/oauth/oauth_test.go)
- [pkg/utils/api.go](pkg/utils/api.go)
- [pkg/utils/api_test.go](pkg/utils/api_test.go)

</details>



This document covers the parameter extraction utilities and error management strategies used throughout the GitHub MCP Server toolsets. For information about tool registration and execution, see [Toolsets and Tool Organization (2.2)](). For details on GitHub client management and API communication, see [GitHub Client Management (2.3)]().

## Overview

The parameter handling system provides type-safe extraction of tool request arguments with comprehensive validation. The error management strategy distinguishes between validation errors (returned as tool results) and internal failures (propagated as Go errors), ensuring clients receive appropriate error information.

**Sources:** [pkg/github/params.go:1-220](), [pkg/errors/error.go:1-188]()

## Parameter Extraction System

### Core Extraction Functions

The system provides generic parameter extraction functions that handle type checking and presence validation. These utilities are primarily located in `pkg/github/params.go`.

```mermaid
graph TD
    Request["mcp.CallToolRequest"]
    GetArgs["map[string]any"]
    
    subgraph "Required Parameters"
        ReqParam["RequiredParam[T]"]
        ReqInt["RequiredInt"]
        ReqBigInt["RequiredBigInt"]
    end
    
    subgraph "Optional Parameters"
        OptParam["OptionalParam[T]"]
        OptParamOK["OptionalParamOK[T, A]"]
        OptNullableString["OptionalNullableStringParam"]
        OptInt["OptionalIntParam"]
        OptIntDef["OptionalIntParamWithDefault"]
    end
    
    subgraph "Type Conversion Logic"
        ToInt["toInt()"]
        ToInt64["toInt64()"]
    end
    
    Request --> GetArgs
    GetArgs --> ReqParam
    GetArgs --> ReqInt
    GetArgs --> ReqBigInt
    GetArgs --> OptParam
    GetArgs --> OptParamOK
    GetArgs --> OptNullableString
    GetArgs --> OptInt
    GetArgs --> OptIntDef
    
    ReqInt --> ToInt
    OptInt --> ToInt
    ReqBigInt --> ToInt64
    
    ToInt --> ValCheck["Finite/Integer Check"]
    ToInt64 --> PrecisionCheck["Precision Loss Check"]
```
**Diagram Title: Parameter Extraction Flow**
Sources: [pkg/github/params.go:13-174]()

### Required Parameter Extraction

`RequiredParam[T]` performs three validation checks:
1. **Presence Check**: Verifies the parameter exists in the request [pkg/github/params.go:131-133]().
2. **Type Check**: Validates the parameter is of type `T` [pkg/github/params.go:136-139]().
3. **Zero-Value Check**: Ensures the parameter is not a zero value (empty string, 0, etc.) [pkg/github/params.go:141-143]().

**Numeric Variants:**
- `RequiredInt`: Handles `float64` and numeric `string` (common in some MCP clients), rejecting NaN, infinity, and non-integer values [pkg/github/params.go:154-170]().
- `RequiredBigInt`: Converts to `int64` with round-trip validation to detect precision loss from `float64` conversion [pkg/github/params.go:178-194]().

**Sources:** [pkg/github/params.go:128-194]()

### Optional Parameter Extraction

`OptionalParam[T]` provides lenient extraction for optional parameters:
1. Returns zero value if parameter is absent (no error) [pkg/github/params.go:203-205]().
2. Returns error only if parameter exists but has the wrong type [pkg/github/params.go:208-210]().

**Variant with Existence Flag:**
`OptionalParamOK[T, A]` returns the value, a boolean `ok` flag, and an error, allowing handlers to distinguish between an absent parameter and a present zero-value [pkg/github/params.go:15-35]().

`OptionalNullableStringParam` specifically handles string parameters that can be omitted, `null`, or a non-empty string. It returns `nil` for omitted or `null` values, and an error if the value is an empty string or of the wrong type [pkg/github/params.go:38-55]().

**Sources:** [pkg/github/params.go:15-35](), [pkg/github/params.go:38-55](), [pkg/github/params.go:196-214]()

## Error Management Strategy

### Error Flow Architecture

The system uses a dual-path error strategy to distinguish between expected validation/API failures and unexpected internal errors.

```mermaid
graph TD
    Handler["Tool Handler Function"]
    
    subgraph "Parameter Validation"
        ReqP["RequiredParam(...)"]
        OptP["OptionalParam(...)"]
        ValidErr["Validation Error"]
    end
    
    subgraph "GitHub API Interaction"
        Client["getClient(ctx)"]
        REST["client.Repositories..."]
        GQL["client.Query..."]
        RawAPI["client.Raw..."]
    end
    
    subgraph "Error Response Formatting"
        APIErrResp["NewGitHubAPIErrorResponse"]
        GQLErrResp["NewGitHubGraphQLErrorResponse"]
        RawAPIErrResp["NewGitHubRawAPIErrorResponse"]
        StatusErrResp["NewGitHubAPIStatusErrorResponse"]
    end
    
    subgraph "Error Context Accumulation"
        CtxWithErrors["ContextWithGitHubErrors"]
        AddAPIErrToCtx["addGitHubAPIErrorToContext"]
        AddGQLErrToCtx["addGitHubGraphQLErrorToContext"]
        AddRawAPIErrToCtx["addRawAPIErrorToContext"]
    end

    subgraph "Return Types"
        ToolResult["mcp.CallToolResult<br/>(IsError: true)"]
        GoErr["Go error<br/>(Internal Failure)"]
    end

    Handler --> ReqP
    ReqP -->|Invalid Parameter| ValidErr
    ValidErr --> ToolResult

    Handler --> Client
    Client -->|Internal Failure (e.g., client init)| GoErr
    
    Client --> REST
    REST -->|GitHub API Error (e.g., 404, 500)| APIErrResp
    APIErrResp --> AddAPIErrToCtx
    APIErrResp --> ToolResult
    
    Client --> GQL
    GQL -->|GraphQL Error| GQLErrResp
    GQLErrResp --> AddGQLErrToCtx
    GQLErrResp --> ToolResult

    Client --> RawAPI
    RawAPI -->|Raw API Error| RawAPIErrResp
    RawAPIErrResp --> AddRawAPIErrToCtx
    RawAPIErrResp --> ToolResult

    REST -->|Unexpected HTTP Status (no Go error)| StatusErrResp
    StatusErrResp --> AddAPIErrToCtx
    StatusErrResp --> ToolResult

    CtxWithErrors -- "Initializes" --> AddAPIErrToCtx
    CtxWithErrors -- "Initializes" --> AddGQLErrToCtx
    CtxWithErrors -- "Initializes" --> AddRawAPIErrToCtx
```
**Diagram Title: Error Handling Data Flow**
Sources: [pkg/github/search_utils.go:40-117](), [pkg/errors/error.go:157-181](), [pkg/errors/error.go:186-188]()

### Tool Result Errors vs Go Errors

- **Tool Result Errors** (`mcp.CallToolResult` with `IsError: true`): Used for parameter validation failures and GitHub API errors (4xx, 5xx). These are returned with a `nil` Go error so the MCP server sends the message to the LLM/Client rather than crashing the request [pkg/github/search_utils.go:48-50](), [pkg/github/search_utils.go:98-100]().
- **Go Errors** (Go `error` type): Used for internal failures like failing to initialize a GitHub client or JSON marshaling errors [pkg/github/search_utils.go:94-96](), [pkg/github/search_utils.go:112-114]().

**Sources:** [pkg/github/search_utils.go:40-117](), [pkg/utils/result.go:26-35]()

### Specialized Error Types

The `pkg/errors` package defines specific structures for tracking GitHub-related errors, which are stored in the request context for observability and middleware access.

| Error Type | Purpose | Source |
|------------|---------|--------|
| `GitHubAPIError` | Wraps standard REST API errors and `*github.Response` | [pkg/errors/error.go:16-20]() |
| `GitHubGraphQLError` | Wraps GraphQL-specific failures | [pkg/errors/error.go:35-38]() |
| `GitHubRawAPIError` | Wraps errors from raw content downloads | [pkg/errors/error.go:51-55]() |

**Sources:** [pkg/errors/error.go:16-20](), [pkg/errors/error.go:35-38](), [pkg/errors/error.go:51-55]()

### Context-Based Error Accumulation

The server uses a pointer-sharing strategy in the context (`GitHubCtxErrors`) that allows middleware to inspect errors added during tool execution, even if the context isn't explicitly propagated back [pkg/errors/error.go:70-74]().

**Key Functions:**
- `ContextWithGitHubErrors`: Initializes the error tracking in context [pkg/errors/error.go:77-92]().
- `NewGitHubAPIErrorResponse`: Creates a tool error result AND adds the error to the context for logging/tracking [pkg/errors/error.go:160-166](). This function also handles specific rate limit errors (`github.RateLimitError`, `github.AbuseRateLimitError`) to provide more informative messages to the user [pkg/errors/error.go:167-192]().
- `NewGitHubGraphQLErrorResponse`: Similar to `NewGitHubAPIErrorResponse` but for GraphQL errors [pkg/errors/error.go:198-204]().
- `NewGitHubRawAPIErrorResponse`: Similar to `NewGitHubAPIErrorResponse` but for raw API errors [pkg/errors/error.go:206-212]().
- `NewGitHubAPIStatusErrorResponse`: Specifically handles cases where the API call technically "succeeds" (no Go error) but returns an unexpected HTTP status code [pkg/errors/error.go:214-220]().

**Sources:** [pkg/errors/error.go:69-220](), [pkg/errors/error_test.go:137-181]()

## Implementation Patterns

### HTTP Status Code Validation

Tools must explicitly check the status code even if the client library does not return an error. The `searchHandler` utility demonstrates this pattern:

```go
if resp.StatusCode != http.StatusOK {
    body, err := io.ReadAll(resp.Body)
    if err != nil {
        return utils.NewToolResultErrorFromErr(errorPrefix+": failed to read response body", err), nil
    }
    return ghErrors.NewGitHubAPIStatusErrorResponse(ctx, errorPrefix, resp, body), nil
}
```
**Sources:** [pkg/github/search_utils.go:103-109]()

### AcceptedError Handling

GitHub's API occasionally returns `202 Accepted` for background operations (like fork creation). The `isAcceptedError` utility checks for this specific type using `errors.As` to allow handlers to return a "processing" message instead of a failure [pkg/github/params.go:58-61]().

**Sources:** [pkg/github/params.go:57-61](), [pkg/github/params_test.go:12-46]()

### Search Query Filtering

The `search_utils.go` provides regex-based helpers to validate and inject mandatory filters (like `is:issue` or `is:pr`) into search queries provided by the user, ensuring the LLM doesn't accidentally search across the wrong resource types [pkg/github/search_utils.go:17-38]().

**Sources:** [pkg/github/search_utils.go:17-38]()

---

# Page: Security and Access Control

# Security and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github-app-auth.md](docs/github-app-auth.md)
- [docs/oauth-login.md](docs/oauth-login.md)
- [docs/scope-filtering.md](docs/scope-filtering.md)
- [internal/ghmcp/oauth_test.go](internal/ghmcp/oauth_test.go)
- [internal/githubapp/githubapp.go](internal/githubapp/githubapp.go)
- [internal/githubapp/githubapp_test.go](internal/githubapp/githubapp_test.go)
- [pkg/context/token.go](pkg/context/token.go)
- [pkg/github/lockdown.go](pkg/github/lockdown.go)
- [pkg/github/lockdown_test.go](pkg/github/lockdown_test.go)
- [pkg/github/scope_filter.go](pkg/github/scope_filter.go)
- [pkg/github/scope_filter_test.go](pkg/github/scope_filter_test.go)
- [pkg/http/middleware/pat_scope.go](pkg/http/middleware/pat_scope.go)
- [pkg/http/middleware/pat_scope_test.go](pkg/http/middleware/pat_scope_test.go)
- [pkg/http/middleware/scope_challenge.go](pkg/http/middleware/scope_challenge.go)
- [pkg/http/middleware/token.go](pkg/http/middleware/token.go)
- [pkg/http/transport/bearer.go](pkg/http/transport/bearer.go)
- [pkg/ifc/ifc.go](pkg/ifc/ifc.go)
- [pkg/ifc/ifc_test.go](pkg/ifc/ifc_test.go)
- [pkg/lockdown/lockdown.go](pkg/lockdown/lockdown.go)
- [pkg/lockdown/lockdown_test.go](pkg/lockdown/lockdown_test.go)
- [pkg/scopes/scopes.go](pkg/scopes/scopes.go)
- [pkg/scopes/scopes_test.go](pkg/scopes/scopes_test.go)

</details>



## Purpose and Overview

The GitHub MCP Server implements a multi-layered security architecture designed for "defense-in-depth." Security controls are applied at multiple stages: during server initialization (tool filtering), at the transport layer (middleware), and during tool execution (runtime checks). This architecture ensures that access is restricted based on authentication type, user-provided configuration, and real-time repository permissions.

---

## Authentication Mechanisms

The server supports multiple authentication models, primarily distinguished by how they handle permissions and tool visibility.

### Personal Access Tokens (PAT)

PATs are the standard for local deployments. The server distinguishes between token types to determine if proactive filtering is possible.

*   **Classic PATs (`ghp_` prefix):** Support OAuth scope detection. The server performs a `HEAD` request to the GitHub API to read the `X-OAuth-Scopes` header [pkg/http/middleware/pat_scope.go:40-54]().
*   **Fine-grained PATs (`github_pat_` prefix):** Do not support scope detection. The server skips proactive filtering and relies on the GitHub API to enforce permissions at runtime [docs/scope-filtering.md:79-84]().

### OAuth Authentication (HTTP Mode)

In HTTP/Remote mode, the server can use OAuth. This enables **Scope Challenges**: if a tool requires a scope not currently granted, the server returns a challenge, prompting the client to authorize additional permissions [pkg/http/middleware/scope_challenge.go:25-45]().

### GitHub App Authentication (Server-to-Server)

The local `stdio` server can authenticate as a GitHub App installation. This method does not involve a browser or device flow. Instead, the server signs a short-lived JSON Web Token (JWT) using the app's private key, exchanges it for an installation access token, and automatically refreshes this token before it expires [docs/github-app-auth.md:3-6]().

This authentication method is configured via `--app-id`, `--app-installation-id`, and `--app-private-key-path` (or environment variables) [docs/github-app-auth.md:22-26](). The `githubapp.Provider` [internal/githubapp/githubapp.go:182-187]() handles the JWT minting [internal/githubapp/githubapp.go:83-110]() and token refreshing [internal/githubapp/githubapp.go:125-178]().

```mermaid
graph TD
    subgraph "GitHub App Authentication Flow"
        Start[("github-mcp-server stdio")]
        Config[("Configuration: App ID, Installation ID, Private Key")]
        Provider["githubapp.NewProvider()<br/>internal/githubapp/githubapp.go"]
        MintJWT["githubapp.mintJWT()<br/>internal/githubapp/githubapp.go"]
        RequestToken["HTTP POST to /app/installations/{id}/access_tokens"]
        GitHubAPI["GitHub API"]
        AccessToken["Installation Access Token (ghs_)"]
        Cache["githubapp.Provider Cache"]
        Refresh["Token Refresh Logic"]

        Start --> Config
        Config --> Provider
        Provider --> MintJWT
        MintJWT --> RequestToken
        RequestToken --> GitHubAPI
        GitHubAPI --> AccessToken
        AccessToken --> Cache
        Cache --> Refresh
        Refresh --> RequestToken
    end
```
**Sources:** [docs/github-app-auth.md:3-6](), [docs/github-app-auth.md:22-26](), [internal/githubapp/githubapp.go:182-187](), [internal/githubapp/githubapp.go:83-110](), [internal/githubapp/githubapp.go:125-178](), [internal/githubapp/githubapp_test.go:188-197]()

### Token Scope Detection and Filtering

For Classic PATs, the server automatically filters the tool inventory so users only see what they can actually use.

```mermaid
graph TD
    subgraph "Scope Detection & Filtering"
        Init["NewHTTPMcpHandler()<br/>pkg/http/handler.go"]
        Fetch["scopes.Fetcher.FetchTokenScopes()<br/>pkg/http/middleware/pat_scope.go"]
        Expand["scopes.ExpandScopes()<br/>pkg/scopes/scopes.go"]
        Filter["github.CreateToolScopeFilter()<br/>pkg/github/scope_filter.go"]
        Apply["inventory.Builder.WithFilter()<br/>pkg/inventory/builder.go"]
    end

    Init --> Fetch
    Fetch -->|"X-OAuth-Scopes"| Expand
    Expand --> Filter
    Filter --> Apply
```

**Sources:** [pkg/http/handler.go:81-126](), [pkg/http/middleware/pat_scope.go:40-54](), [pkg/scopes/scopes.go:123-151](), [pkg/github/scope_filter.go:12-25]()

---

## Configuration-Based Security Controls

Security policies can be enforced globally via CLI flags or per-request via HTTP headers.

### Read-Only Mode
**Flag:** `--read-only` | **Header:** `X-MCP-Readonly` | **URL:** `/readonly`

Read-only mode acts as a strict filter. When enabled, the `InventoryBuilder` excludes any tool that does not have the `ReadOnlyHint` annotation [pkg/http/handler.go:158-163]().

### Lockdown Mode
**Flag:** `--lockdown-mode` | **Header:** `X-MCP-Lockdown`

Lockdown mode restricts access to content in public repositories. It ensures that an LLM only sees content (issues, PRs, comments) created by "safe" authors—typically repository collaborators or the user themselves [pkg/lockdown/lockdown.go:130-157]().

### Tool and Toolset Filtering
Users can restrict the server to specific toolsets (e.g., `issues` only) or exclude specific sensitive tools (e.g., `delete_file`) [docs/server-configuration.md:179-199]().

| Configuration | Source (Local) | Source (Remote) |
| :--- | :--- | :--- |
| **Read-Only** | `--read-only` | `X-MCP-Readonly` |
| **Lockdown** | `--lockdown-mode` | `X-MCP-Lockdown` |
| **Toolsets** | `--toolsets` | `X-MCP-Toolsets` |
| **Exclude Tools**| `--exclude-tools` | `X-MCP-Exclude-Tools` |

**Sources:** [pkg/http/server.go:59-72](), [pkg/http/handler.go:146-154](), [docs/server-configuration.md:8-19]()

---

## Runtime Access Control

### RepoAccessCache

The `RepoAccessCache` is the core engine for **Lockdown Mode**. It caches repository metadata and collaborator status to minimize API calls while enforcing security.

```mermaid
graph TD
    subgraph "RepoAccessCache (pkg/lockdown/lockdown.go)"
        Entry["repoAccessCacheEntry"]
        CacheTable["cache2go.CacheTable"]
        IsSafe["IsSafeContent()"]
        Query["queryRepoAccessInfo()"]
    end

    subgraph "Security Logic"
        CheckBot["isTrustedBot()"]
        CheckPrivate["info.IsPrivate"]
        CheckPush["info.HasPushAccess"]
        CheckViewer["viewerLogin == author"]
    end

    IsSafe --> CheckBot
    CheckBot -->|"False"| CacheTable
    CacheTable -->|"Miss"| Query
    Query --> CheckPrivate
    CheckPrivate -->|"False"| CheckPush
    CheckPush -->|"False"| CheckViewer
```

**Implementation Details:**
*   **Safe Authors:** Content is "safe" if the author is a trusted bot (e.g., `github-actions[bot]`), has push access, or is the current viewer [pkg/lockdown/lockdown.go:130-157]().
*   **Caching:** Uses `cache2go` with a default TTL of 20 minutes [pkg/lockdown/lockdown.go:41-44]().

**Sources:** [pkg/lockdown/lockdown.go:18-44](), [pkg/lockdown/lockdown.go:130-157](), [pkg/lockdown/lockdown.go:221-233]()

### Scope-Based Filtering (Proactive)

The server uses a `ScopeHierarchy` to understand that a broad scope (like `repo`) implicitly grants narrower ones (like `public_repo`) [pkg/scopes/scopes.go:113-123]().

```go
// pkg/scopes/scopes.go
var ScopeHierarchy = map[Scope][]Scope{
	Repo:          {PublicRepo, SecurityEvents},
	AdminOrg:      {WriteOrg, ReadOrg},
	WriteOrg:      {ReadOrg},
}
```

The `CreateToolScopeFilter` function [pkg/github/scope_filter.go:56-66]() generates a filter that checks if the provided `tokenScopes` satisfy the `AcceptedScopes` or `RequiredScopeGroups` of a tool. It also has special handling for read-only tools that only require `repo` or `public_repo` scopes, making them always visible as they work on public repositories without explicit token scopes [pkg/github/scope_filter.go:59-61]().

**Sources:** [pkg/scopes/scopes.go:113-123](), [pkg/github/scope_filter.go:56-66](), [pkg/github/scope_filter.go:59-61](), [pkg/github/scope_filter_test.go:166-210]()

### Information Flow Control (IFC) Labels

The `pkg/ifc` package defines `SecurityLabel`s that annotate MCP tool outputs with `Integrity` and `Confidentiality` information [pkg/ifc/ifc.go:20-23](). These labels are used by a separate IFC enforcement engine to make egress decisions, ensuring sensitive data is not leaked.

*   **Integrity:** Can be `IntegrityTrusted` or `IntegrityUntrusted` [pkg/ifc/ifc.go:7-10](). For example, content from public repositories is often `Untrusted` because it can be authored by arbitrary outsiders [pkg/ifc/ifc.go:93-97]().
*   **Confidentiality:** Can be `ConfidentialityPublic` or `ConfidentialityPrivate` [pkg/ifc/ifc.go:15-18](). `Private` data is restricted to collaborators of the originating repository [pkg/ifc/ifc.go:41-49]().

Tools like `LabelGetMe` [pkg/ifc/ifc.go:61-74](), `LabelListIssues` [pkg/ifc/ifc.go:76-85](), and `LabelGetFileContents` [pkg/ifc/ifc.go:100-109]() assign appropriate labels based on the content's source and visibility. For multi-repository search results, a single joined label is applied to the entire payload, representing the "meet" of all individual item labels to ensure sound security [pkg/ifc/ifc.go:135-139]().

**Sources:** [pkg/ifc/ifc.go:20-23](), [pkg/ifc/ifc.go:7-10](), [pkg/ifc/ifc.go:15-18](), [pkg/ifc/ifc.go:93-97](), [pkg/ifc/ifc.go:41-49](), [pkg/ifc/ifc.go:61-74](), [pkg/ifc/ifc.go:76-85](), [pkg/ifc/ifc.go:100-109](), [pkg/ifc/ifc.go:135-139]()

---

## Tool Execution Security

### Parameter Validation
Tools use a set of utility functions to extract and validate parameters from the MCP request. This prevents type-mismatch errors and ensures required fields are present before calling the GitHub API [pkg/github/dependencies.go:76-108]().

### Content Sanitization
To protect the MCP host (the UI/Client), the server sanitizes text content returned from GitHub. This is especially critical for issue and PR bodies which may contain malicious HTML or scripts [pkg/github/issues.go:370-376]().

### SHA Validation
For write operations (like `create_or_update_file`), the server enforces SHA-based optimistic locking. This prevents "lost updates" where the LLM might accidentally overwrite changes made by a human in the GitHub UI [pkg/github/dependencies.go:76-108]().

---

## Security Architecture Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Update the README'"]
    end

    subgraph "Code Entity Space (Security Layer)"
        Handler["Handler.ServeHTTP()<br/>pkg/http/handler.go"]
        MW_Token["middleware.ExtractUserToken()<br/>pkg/http/middleware/token.go"]
        MW_PAT_Scopes["middleware.WithPATScopes()<br/>pkg/http/middleware/pat_scope.go"]
        MW_OAuth_Challenge["middleware.WithOAuthScopeChallenge()<br/>pkg/http/middleware/scope_challenge.go"]
        Inv["inventory.Inventory.ForMCPRequest()<br/>pkg/inventory/inventory.go"]
        Tool["ToolHandler (e.g., CreateOrUpdateFile)<br/>pkg/github/repos.go"]
        Lockdown["RepoAccessCache.IsSafeContent()<br/>pkg/lockdown/lockdown.go"]
        IFC["ifc.LabelRepoUserContent()<br/>pkg/ifc/ifc.go"]
    end

    UserIntent --> Handler
    Handler --> MW_Token
    MW_Token --> MW_PAT_Scopes
    MW_Token --> MW_OAuth_Challenge
    MW_PAT_Scopes --> Inv
    MW_OAuth_Challenge --> Inv
    Inv --> Tool
    Tool --> Lockdown
    Tool --> IFC
```

**Sources:** [pkg/http/handler.go:128-139](), [pkg/http/handler.go:182-202](), [pkg/lockdown/lockdown.go:130-157](), [pkg/github/dependencies.go:33-39](), [pkg/http/middleware/pat_scope.go:20-29](), [pkg/http/middleware/scope_challenge.go:25-45](), [pkg/ifc/ifc.go:93-97]()

---

# Page: Dependencies and Module Structure

# Dependencies and Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/sanitize/sanitize.go](pkg/sanitize/sanitize.go)
- [pkg/sanitize/sanitize_test.go](pkg/sanitize/sanitize_test.go)
- [script/licenses](script/licenses)
- [script/licenses-check](script/licenses-check)
- [third-party-licenses.darwin.md](third-party-licenses.darwin.md)
- [third-party-licenses.linux.md](third-party-licenses.linux.md)
- [third-party-licenses.windows.md](third-party-licenses.windows.md)

</details>



This document describes the Go module structure and external dependencies used by the `github-mcp-server`. It catalogs all direct and indirect dependencies, their purposes, versions, and licenses. For information about how these dependencies are integrated into the server initialization process, see [Server Initialization and MCP Protocol](#2.1). For details on GitHub API client usage, see [GitHub Client Management](#2.3).

## Module Definition

The `github-mcp-server` is defined as a Go module with the following characteristics:

| Property | Value | Location |
|----------|-------|----------|
| Module Path | `github.com/github/github-mcp-server` | [go.mod:1]() |
| Go Version | `1.25.12` | [go.mod:3]() |
| Direct Dependencies | 17 packages | [go.mod:5-22]() |
| Indirect Dependencies | 24+ packages | [go.mod:24-48]() |

**Sources:** [go.mod:1-48]()

## Dependency Architecture

The following diagram illustrates how external dependencies map to functional areas within the server:

### Natural Language to Code Entity Mapping: Dependency Usage

```mermaid
graph TB
    subgraph "github.com/github/github-mcp-server"
        Main["cmd/github-mcp-server/main.go"]
        Server["internal/ghmcp/server.go"]
        Tools["pkg/github/tools.go"]
        Sanitize["pkg/sanitize/sanitize.go"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPGoSDK["github.com/modelcontextprotocol/go-sdk<br/>v1.7.0<br/>Protocol Implementation"]
    end
    
    subgraph "GitHub API Clients"
        GoGitHub89["github.com/google/go-github/v89<br/>v89.0.1<br/>REST API"]
        GitHubV4["github.com/shurcooL/githubv4<br/>v0.0.0-20240727222349<br/>GraphQL API"]
        GraphQL["github.com/shurcooL/graphql<br/>v0.0.0-20230722043721<br/>GraphQL Core"]
        URITemplate["github.com/yosida95/uritemplate/v3<br/>v3.0.2<br/>URL Templates"]
    end
    
    subgraph "CLI and Configuration"
        Cobra["github.com/spf13/cobra<br/>v1.10.2<br/>CLI Framework"]
        Viper["github.com/spf13/viper<br/>v1.21.0<br/>Config Management"]
        PFlags["github.com/spf13/pflag<br/>v1.0.10<br/>POSIX Flags"]
    end
    
    subgraph "Data Processing"
        Bluemonday["github.com/microcosm-cc/bluemonday<br/>v1.0.27<br/>HTML Sanitization"]
        JSONSchema["github.com/google/jsonschema-go<br/>v0.4.3<br/>Schema Generation"]
        Mapstructure["github.com/go-viper/mapstructure/v2<br/>v2.5.0<br/>Struct Mapping"]
    end
    
    subgraph "Testing"
        Testify["github.com/stretchr/testify<br/>v1.12.0<br/>Test Assertions"]
        JD["github.com/josephburnett/jd/v2<br/>v2.5.0<br/>JSON Diff"]
    end
    
    Main --> Cobra
    Main --> Viper
    Server --> MCPGoSDK
    Server --> GoGitHub89
    Server --> GitHubV4
    Tools --> GoGitHub89
    Tools --> GitHubV4
    Sanitize --> Bluemonday
    
    GoGitHub89 --> URITemplate
    GitHubV4 --> GraphQL
    Cobra --> PFlags
```

**Sources:** [go.mod:1-48](), [pkg/sanitize/sanitize.go:1-12]()

## Direct Dependencies

The following table catalogs key direct dependencies explicitly required by the module:

| Package | Version | Purpose | Import Locations |
|---------|---------|---------|------------------|
| `github.com/google/go-github/v89` | v89.0.1 | GitHub REST API v3 client | [go.mod:8]() |
| `github.com/modelcontextprotocol/go-sdk` | v1.7.0 | Model Context Protocol implementation | [go.mod:13]() |
| `github.com/microcosm-cc/bluemonday` | v1.0.27 | HTML/text sanitization | [pkg/sanitize/sanitize.go:8]() |
| `github.com/spf13/cobra` | v1.10.2 | CLI command framework | [go.mod:17]() |
| `github.com/spf13/viper` | v1.21.0 | Configuration management | [go.mod:19]() |
| `github.com/stretchr/testify` | v1.12.0 | Testing assertions and mocks | [pkg/sanitize/sanitize_test.go:6]() |
| `github.com/go-viper/mapstructure/v2` | v2.5.0 | Decode generic maps to Go structs | [go.mod:7]() |
| `github.com/shurcooL/githubv4` | v0.0.0-20240727222349 | GitHub GraphQL API v4 client | [go.mod:15]() |
| `github.com/google/jsonschema-go` | v0.4.3 | JSON Schema reflection | [go.mod:9]() |

**Sources:** [go.mod:5-22](), [pkg/sanitize/sanitize.go:8](), [pkg/sanitize/sanitize_test.go:6]()

## Dependency Categories

### MCP Protocol Implementation

The server utilizes the official `github.com/modelcontextprotocol/go-sdk` for its core protocol operations. This includes defining tools, handling requests, and managing the transport layer.

```mermaid
graph LR
    subgraph "MCP SDK Integration"
        SDK["github.com/modelcontextprotocol/go-sdk"]
        ServerCore["internal/ghmcp/server.go"]
    end
    
    ServerCore -->|Uses| SDK
```

**Sources:** [go.mod:13]()

### GitHub API Clients

The server uses a multi-client strategy to interact with GitHub's various interfaces:

| Package | API Type | Version | Usage |
|---------|----------|---------|-------|
| `google/go-github/v89` | REST API v3 | v89.0.1 | Primary CRUD operations (Issues, PRs, Repos) |
| `shurcooL/githubv4` | GraphQL v4 | 2024-07-27 | Complex queries (Projects V2, Sub-issues) |
| `shurcooL/graphql` | GraphQL Core | 2023-07-22 | Underlying GraphQL transport |

**Sources:** [go.mod:8](), [go.mod:15-16]()

### Data Processing and Sanitization

The `pkg/sanitize` package provides robust protection against malicious input and ensures clean output for LLMs.

| Package | Purpose | Implementation Detail |
|---------|---------|-----------------------|
| `microcosm-cc/bluemonday` | HTML sanitization | Implements `StrictPolicy` for element whitelisting [pkg/sanitize/sanitize.go:148-174]() |
| `google/jsonschema-go` | Schema generation | Used for reflecting Go structs into MCP tool parameters |
| `lithammer/fuzzysearch` | Search | Provides fuzzy matching for tool discovery and resource mapping |

The sanitization logic in `pkg/sanitize/sanitize.go` uses `bluemonday` to filter HTML tags [pkg/sanitize/sanitize.go:38-43]() and custom logic to strip invisible characters [pkg/sanitize/sanitize.go:176-209]().

**Sources:** [go.mod:11-12](), [pkg/sanitize/sanitize.go:14-174]()

### Testing Infrastructure

The testing stack is built on `testify` and specialized mocking utilities.

| Package | Purpose | Used In |
|---------|---------|---------|
| `stretchr/testify` | Assertions and Mocks | `pkg/sanitize/sanitize_test.go` [pkg/sanitize/sanitize_test.go:6]() |
| `josephburnett/jd/v2` | JSON Diffing | Comparing complex API response snapshots |
| `muesli/cache2go` | In-memory caching | Used for temporary test data or state caching |

**Sources:** [go.mod:10](), [go.mod:14](), [go.mod:20](), [pkg/sanitize/sanitize_test.go:6]()

## License Compliance

The project maintains strict license compliance by generating platform-specific dependency reports. The script `script/licenses` [script/licenses:1-172]() automates the generation of these files using `go-licenses`.

### License Distribution Summary

Based on `third-party-licenses.linux.md`, `third-party-licenses.darwin.md`, and `third-party-licenses.windows.md`:

| License Type | Key Packages |
|--------------|--------------|
| **MIT** | `go-chi/chi`, `github-mcp-server`, `jsonschema-go`, `githubv4`, `viper`, `sanitize` |
| **BSD-3-Clause** | `go-github/v89`, `go-querystring`, `bluemonday`, `oauth2`, `uritemplate` |
| **Apache-2.0** | `go-sdk` (MCP), `afero`, `cobra`, `mousetrap` |

Complete license information is available in:
- [third-party-licenses.linux.md:1-51]()
- [third-party-licenses.darwin.md:1-51]()
- [third-party-licenses.windows.md:1-52]()

**Sources:** [third-party-licenses.linux.md:1-51](), [third-party-licenses.darwin.md:1-51](), [third-party-licenses.windows.md:1-52](), [script/licenses:1-23]()

## Module Structure in Repository

The Go module is organized to separate protocol handling, GitHub domain logic, and utility functions.

### Code Entity Space: Module Organization

```mermaid
graph TD
    Root["/ (github.com/github/github-mcp-server)"]
    Root --> GoMod["go.mod"]
    Root --> Cmd["cmd/github-mcp-server/"]
    Root --> Internal["internal/ghmcp/"]
    Root --> Pkg["pkg/"]
    Root --> Scripts["script/"]
    
    Pkg --> GitHubPkg["pkg/github/"]
    Pkg --> SanitizePkg["pkg/sanitize/"]
    
    SanitizePkg --> SanitizeGo["sanitize.go"]
    
    Scripts --> LicenseScript["licenses"]
    Scripts --> LicenseCheck["licenses-check"]
```

The `go.mod` file defines the module identity and tracks all requirements [go.mod:1-48](). The `pkg/github` directory contains the core tool implementations, while `pkg/sanitize` provides data cleaning services [pkg/sanitize/sanitize.go:1-12]().

**Sources:** [go.mod:1-48](), [pkg/sanitize/sanitize.go:1-12](), [script/licenses:1-23]()

---

# Page: GitHub Toolsets

# GitHub Toolsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/github/__toolsnaps__/search_issues.snap](pkg/github/__toolsnaps__/search_issues.snap)
- [pkg/github/__toolsnaps__/search_pull_requests.snap](pkg/github/__toolsnaps__/search_pull_requests.snap)
- [pkg/github/inventory.go](pkg/github/inventory.go)
- [pkg/github/search_semantic_test.go](pkg/github/search_semantic_test.go)
- [pkg/github/search_utils.go](pkg/github/search_utils.go)
- [pkg/github/tools.go](pkg/github/tools.go)

</details>



This document provides an overview of the toolset system in the GitHub MCP Server. Toolsets are logical groupings of related tools that expose GitHub functionality through the MCP protocol. This page covers toolset organization, configuration, and the available categories. For detailed information about individual tools within each toolset, see the child pages linked throughout this document.

For information about how toolsets are filtered based on security settings and token scopes, see [Security and Access Control](#2.5). For details on the overall tool organization and registration system, see [Toolsets and Tool Organization](#2.2).

## Toolset Concept and Purpose

Toolsets provide a hierarchical organization system for the tools available in the GitHub MCP Server. Instead of enabling all tools at once (which can overwhelm LLMs with too many options), toolsets allow users to enable only the functionality they need. Each toolset groups related tools by GitHub domain area such as repositories, issues, pull requests, or CI/CD workflows.

The toolset system serves three key purposes:

1.  **Scoped functionality**: Enable only the GitHub APIs relevant to the current task.
2.  **Improved tool selection**: Reduce context size to help LLMs make better tool choices.
3.  **Security control**: Limit available operations through configuration rather than code changes.

Toolsets are defined as metadata constants in [pkg/github/tools.go:20-155](), where each toolset declares its ID, description, icon, and whether it's enabled by default. Tools declare their toolset membership during registration in the `AllTools()` function [pkg/github/tools.go:180-280]().

**Sources**: [pkg/github/tools.go:17-155](), [pkg/github/tools.go:180-280]()

## Toolset Metadata Structure

Toolset definitions rely on the `inventory.ToolsetMetadata` struct.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'I want to manage my GitHub Issues'"]
    end

    subgraph "Code Entity Space"
        Struct["inventory.ToolsetMetadata"]
        ID["ID: 'issues'"]
        Desc["Description: 'GitHub Issues related tools'"]
        Default["Default: true"]
        Icon["Icon: 'issue-opened'"]
        Instr["InstructionsFunc: generateIssuesToolsetInstructions"]
        
        Tool["inventory.ServerTool"]
        IssueRead["IssueRead(t)"]
        
        IssueRead -- "associates with" --> Struct
        Struct --> ID
        Struct --> Desc
        Struct --> Default
        Struct --> Icon
        Struct --> Instr
    end
    
    UserIntent -- "matches description in" --> Desc
```

Each toolset is defined by a `ToolsetMetadata` constant declared in [pkg/github/tools.go:20-155](). The metadata includes:

| Field | Purpose | Example |
|-------|---------|---------|
| `ID` | Unique toolset identifier used in configuration | `"repos"`, `"issues"`, `"actions"` |
| `Description` | Human-readable explanation of the toolset's purpose | `"GitHub Repository related tools"` |
| `Default` | Whether this toolset is enabled when no configuration is provided | `true` for context, repos, issues, pull_requests, users |
| `Icon` | Octicon icon name for UI display | `"repo"`, `"issue-opened"`, `"workflow"` |
| `InstructionsFunc` | Optional function that generates context-aware instructions | Used by context, issues, pull_requests, discussions, projects |

**Sources**: [pkg/github/tools.go:20-155]()

## Default and Optional Toolsets

The GitHub MCP Server distinguishes between default and optional toolsets through the `Default: true` field in `ToolsetMetadata`.

### Default Toolsets

These toolsets are enabled automatically when no `--toolsets` flag or `GITHUB_TOOLSETS` environment variable is provided:

| Toolset | Purpose | Key Tools |
|---------|---------|-------------|
| `context` | User and team information | `get_me`, `get_teams` |
| `repos` | Repository operations | `get_file_contents`, `list_commits`, `push_files` |
| `issues` | Issue management | `issue_read`, `issue_write`, `add_issue_comment` |
| `pull_requests` | Pull request management | `pull_request_read`, `merge_pull_request` |
| `users` | User search and information | `search_users` |
| `copilot` | Copilot-specific interactions | `assign_copilot_to_issue` |

The default toolsets represent the most commonly used GitHub operations. See [Repository Toolset](#3.1), [Issues Toolset](#3.2), and [Pull Requests Toolset](#3.3) for details.

### Optional Toolsets

All other toolsets require explicit enablement. Notable optional toolsets include:

-   **actions**: GitHub Actions workflows and CI/CD operations (see [Actions Toolset](#3.5)).
-   **code_security**: Code scanning alerts and security tools (see [Search and Code Security Toolsets](#3.4)).
-   **projects**: GitHub Projects V2 board management (see [Projects Toolset](#3.6)).
-   **git**: Low-level Git API operations (blobs, trees).
-   **discussions**: GitHub Discussions forum tools.
-   **gists**: GitHub Gist creation and management.

**Sources**: [pkg/github/tools.go:31-155](), [pkg/github/tools_test.go:23-31]()

## Special Toolset Keywords

Three special keywords control toolset enablement:

### The "all" Keyword
The `all` keyword enables every available toolset except remote-only toolsets. This is handled by `ToolsetMetadataAll` [pkg/github/tools.go:23-27]().

### The "default" Keyword
The `default` keyword explicitly enables the default toolsets. The `AddDefaultToolset()` function [pkg/github/tools_test.go:10-86]() handles the expansion of this keyword into the standard set of default IDs.

### The "dynamic" Keyword
The `dynamic` toolset enables runtime tool discovery, allowing the MCP host to enable toolsets on-demand. This is defined by `ToolsetMetadataDynamic` [pkg/github/tools.go:126-130](). For details, see [Context and Dynamic Toolsets](#3.7).

**Sources**: [pkg/github/tools.go:23-32](), [pkg/github/tools.go:126-130](), [pkg/github/tools_test.go:10-86]()

## Configuration and Toolset Mapping

```mermaid
graph LR
    subgraph "Natural Language Input"
        Input["'Enable the actions and repos toolsets'"]
    end

    subgraph "Code Execution Flow"
        Config["--toolsets=actions,repos"]
        InvBuilder["inventory.NewInventory(t)"]
        WithTS["WithToolsets([]string{'actions', 'repos'})"]
        AllTools["github.AllTools(t)"]
        Filter["Filter tools where toolset ID matches"]
        FinalInv["inventory.Inventory"]

        InvBuilder --> WithTS
        WithTS --> AllTools
        AllTools --> Filter
        Filter --> FinalInv
    end

    Input -- "parsed into" --> Config
```

Toolsets are configured via CLI flags or environment variables. The server processes these during initialization to build the final tool inventory.

### Individual Tool Configuration
Tools and toolsets are additive. You can specify both to get precise control:
- `--toolsets repos,issues`
- `--tools get_file_contents,issue_read`

The `CleanTools()` function in the codebase processes these inputs to ensure a unique, trimmed list of tool names.

**Sources**: [README.md:96-101](), [pkg/github/tools.go:180-280]()

## Available Toolset Categories

| Icon | Toolset ID | Description | Default | Details |
|------|------------|-------------|---------|---------|
| 👤 | `context` | User and GitHub context information | ✓ | [Context and Dynamic Toolsets](#3.7) |
| 📁 | `repos` | Repository operations, files, branches | ✓ | [Repository Toolset](#3.1) |
| 🔧 | `issues` | Issue management and comments | ✓ | [Issues Toolset](#3.2) |
| 🔀 | `pull_requests` | Pull request operations and reviews | ✓ | [Pull Requests Toolset](#3.3) |
| 👥 | `users` | User search | ✓ | [Search and Code Security Toolsets](#3.4) |
| ⚡ | `actions` | GitHub Actions workflows and CI/CD | | [Actions Toolset](#3.5) |
| 🔒 | `code_security` | Code scanning alerts | | [Search and Code Security Toolsets](#3.4) |
| 📊 | `projects` | GitHub Projects V2 boards | | [Projects Toolset](#3.6) |
| 🌳 | `git` | Low-level Git operations | | [Additional Toolsets](#3.8) |
| 💬 | `discussions` | GitHub Discussions forums | | [Additional Toolsets](#3.8) |
| 🏷️ | `labels` | Repository labels | | [Additional Toolsets](#3.8) |

### Remote-Only Toolsets
The remote GitHub-hosted MCP Server (api.githubcopilot.com/mcp/) includes additional toolsets defined in [pkg/github/tools.go:170-180]():
- `copilot_spaces`: Copilot Spaces operations.
- `github_support_docs_search`: GitHub documentation search.

**Sources**: [pkg/github/tools.go:31-155](), [pkg/github/tools.go:170-180](), [README.md:100-101]()

## Summary

Toolsets provide the primary mechanism for organizing the GitHub MCP Server's capabilities. By grouping tools into logical domains like `repos`, `issues`, and `actions`, the server allows users to balance functionality and LLM performance. For deep dives into the tools within these groups, please refer to the specific child pages.

-   [Repository Toolset](#3.1)
-   [Issues Toolset](#3.2)
-   [Pull Requests Toolset](#3.3)
-   [Search and Code Security Toolsets](#3.4)
-   [Actions Toolset](#3.5)
-   [Projects Toolset](#3.6)
-   [Context and Dynamic Toolsets](#3.7)
-   [Additional Toolsets](#3.8)

**Sources**: [pkg/github/tools.go:1-280](), [README.md:1-15]()

---

# Page: Repository Toolset

# Repository Toolset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/requeststate/sealer.go](internal/requeststate/sealer.go)
- [internal/requeststate/sealer_test.go](internal/requeststate/sealer_test.go)
- [pkg/github/__toolsnaps__/create_branch.snap](pkg/github/__toolsnaps__/create_branch.snap)
- [pkg/github/__toolsnaps__/create_or_update_file.snap](pkg/github/__toolsnaps__/create_or_update_file.snap)
- [pkg/github/__toolsnaps__/create_repository.snap](pkg/github/__toolsnaps__/create_repository.snap)
- [pkg/github/__toolsnaps__/delete_file.snap](pkg/github/__toolsnaps__/delete_file.snap)
- [pkg/github/__toolsnaps__/delete_repository.snap](pkg/github/__toolsnaps__/delete_repository.snap)
- [pkg/github/__toolsnaps__/dismiss_notification.snap](pkg/github/__toolsnaps__/dismiss_notification.snap)
- [pkg/github/__toolsnaps__/get_code_scanning_alert.snap](pkg/github/__toolsnaps__/get_code_scanning_alert.snap)
- [pkg/github/__toolsnaps__/get_commit.snap](pkg/github/__toolsnaps__/get_commit.snap)
- [pkg/github/__toolsnaps__/get_file_contents.snap](pkg/github/__toolsnaps__/get_file_contents.snap)
- [pkg/github/__toolsnaps__/list_commits.snap](pkg/github/__toolsnaps__/list_commits.snap)
- [pkg/github/__toolsnaps__/list_pull_requests.snap](pkg/github/__toolsnaps__/list_pull_requests.snap)
- [pkg/github/__toolsnaps__/list_releases.snap](pkg/github/__toolsnaps__/list_releases.snap)
- [pkg/github/__toolsnaps__/search_code.snap](pkg/github/__toolsnaps__/search_code.snap)
- [pkg/github/__toolsnaps__/search_repositories.snap](pkg/github/__toolsnaps__/search_repositories.snap)
- [pkg/github/__toolsnaps__/search_users.snap](pkg/github/__toolsnaps__/search_users.snap)
- [pkg/github/git.go](pkg/github/git.go)
- [pkg/github/helper_test.go](pkg/github/helper_test.go)
- [pkg/github/repositories.go](pkg/github/repositories.go)
- [pkg/github/repositories_test.go](pkg/github/repositories_test.go)
- [pkg/github/repository_resource.go](pkg/github/repository_resource.go)
- [pkg/github/repository_resource_completions.go](pkg/github/repository_resource_completions.go)
- [pkg/github/repository_resource_completions_test.go](pkg/github/repository_resource_completions_test.go)
- [pkg/github/repository_resource_test.go](pkg/github/repository_resource_test.go)
- [pkg/github/search.go](pkg/github/search.go)
- [pkg/github/search_test.go](pkg/github/search_test.go)

</details>



The Repository Toolset provides comprehensive tools for interacting with GitHub repositories, including file operations, branch management, commit history, tags, releases, and repository metadata. This toolset contains 25+ tools organized into logical categories covering the full lifecycle of repository management.

For issue and pull request operations, see [Issues Toolset](#3.2) and [Pull Requests Toolset](#3.3). For organization-level repository management, see [Additional Toolsets](#3.8).

## Overview

The Repository Toolset is implemented in [pkg/github/repositories.go:1-26]() and follows the standard tool factory pattern used throughout the codebase. Each tool is defined by a factory function that returns an `inventory.ServerTool` (which wraps `mcp.Tool`) and an execution handler.

**Key characteristics:**
- Uses both REST API (`github.Client`) and Raw Content API (`raw.Client`) for optimal performance [pkg/github/repositories_helper.go:95-125]().
- Implements Git Data API patterns for automatic commit signing [pkg/github/repositories.go:849-1036]().
- Returns minimal data structures to reduce token consumption [pkg/github/repositories.go:118-118]().
- Supports flexible reference resolution (branches, tags, SHAs, PRs) [pkg/github/repositories_helper.go:178-260]().
- Provides comprehensive pagination support where applicable [pkg/github/repositories.go:90-93]().

Sources: [pkg/github/repositories.go:1-26](), [pkg/github/repositories_helper.go:1-260]()

## Tool Categories

The repository toolset organizes tools into functional categories:

```mermaid
graph TB
    subgraph "Repository Toolset"
        FileOps["File Operations"]
        BranchOps["Branch & Ref Operations"]
        CommitOps["Commit History"]
        TagOps["Tag Management"]
        ReleaseOps["Release Management"]
        RepoMeta["Repository Metadata"]
    end
    
    FileOps --> |"create_or_update_file<br/>delete_file<br/>push_files<br/>get_file_contents<br/>get_repository_tree"| RESTAPI["GitHub REST API"]
    FileOps --> |"get_file_contents"| RawAPI["Raw Content API"]
    FileOps --> |"delete_file<br/>push_files"| GitDataAPI["Git Data API"]
    
    BranchOps --> |"list_branches<br/>create_branch"| RESTAPI
    
    CommitOps --> |"get_commit<br/>list_commits"| RESTAPI
    
    TagOps --> |"list_tags<br/>get_tag"| RESTAPI
    
    ReleaseOps --> |"list_releases<br/>get_latest_release<br/>get_release_by_tag"| RESTAPI
    
    RepoMeta --> |"create_repository<br/>fork_repository<br/>list_starred_repositories<br/>star_repository<br/>unstar_repository"| RESTAPI
```

Sources: [pkg/github/repositories.go:21-2116]()

## File Operations

### Single File Manipulation

The toolset provides tools for creating, updating, and deleting individual files:

| Tool | Purpose | Key Parameters | Return Type |
|------|---------|---------------|-------------|
| `create_or_update_file` | Create or update a single file | owner, repo, path, content, message, branch, sha? | RepositoryContentResponse |
| `delete_file` | Delete a file using Git Data API | owner, repo, path, message, branch | Commit response |
| `get_file_contents` | Get file or directory contents | owner, repo, path?, ref?, sha? | ResourceContents or JSON |

**CreateOrUpdateFile** ([pkg/github/repositories.go:310-432]()):
- Uses `client.Repositories.CreateFile()` which handles both create and update [pkg/github/repositories.go:406-406]().
- Requires SHA parameter when updating existing files [pkg/github/__toolsnaps__/create_or_update_file.snap:32-35]().
- Automatically base64-encodes content [pkg/github/repositories.go:401-401]().
- Supports automatic commit signing when used with GitHub App or github-actions user.

**DeleteFile** ([pkg/github/repositories.go:849-1036]()):
- Uses Git Data API instead of simple delete endpoint to support signed commits.
- Flow: `GetRef` → `GetCommit` → `CreateTree` (SHA=nil) → `CreateCommit` → `UpdateRef`.
- Sets TreeEntry SHA to nil to indicate deletion [pkg/github/repositories.go:946-946]().

Sources: [pkg/github/repositories.go:310-432](), [pkg/github/repositories.go:849-1036](), [pkg/github/__toolsnaps__/create_or_update_file.snap:1-50]()

### Batch File Operations

**PushFiles** ([pkg/github/repositories.go:1150-1331]()) enables atomic multi-file commits:

```mermaid
sequenceDiagram
    participant Client as push_files Tool Handler
    participant GitAPI as client.Git
    participant Repo as GitHub Repository
    
    Client->>GitAPI: GetRef(ctx, owner, repo, "refs/heads/" + branch)
    GitAPI-->>Client: *github.Reference
    
    Client->>GitAPI: GetCommit(ctx, owner, repo, SHA)
    GitAPI-->>Client: *github.Commit (with Tree SHA)
    
    Client->>GitAPI: CreateTree(ctx, owner, repo, baseTree, entries[])
    Note over Client,GitAPI: github.TreeEntry with path and content
    GitAPI-->>Client: *github.Tree
    
    Client->>GitAPI: CreateCommit(ctx, owner, repo, commitObj)
    GitAPI-->>Client: *github.Commit
    
    Client->>GitAPI: UpdateRef(ctx, owner, repo, refObj, force)
    GitAPI-->>Client: *github.Reference
```

The `push_files` tool accepts a `files` array parameter where each file object contains `path` and `content` [pkg/github/__toolsnaps__/push_files.snap:12-33]().

Sources: [pkg/github/repositories.go:1150-1331](), [pkg/github/__toolsnaps__/push_files.snap:1-57]()

### Content Retrieval Strategy

**GetFileContents** ([pkg/github/repositories.go:539-755]()) implements a three-tier fallback strategy:

```mermaid
graph TD
    Start["GetFileContents(owner, repo, path, ref?, sha?)"] --> ResolveRef["resolveGitReference()"]
    ResolveRef --> CheckPath{Path ends with '/'?}
    
    CheckPath -->|No| TryRaw["Try Raw Content API (raw.Client.GetContent)"]
    TryRaw --> RawSuccess{Status 200?}
    RawSuccess -->|Yes| ReturnResource["Return mcp.ResourceContents<br/>(Text or Blob)"]
    RawSuccess -->|No| TryDir
    
    CheckPath -->|Yes| TryDir["Try Contents API<br/>(client.Repositories.GetContents)"]
    TryDir --> DirSuccess{Status 200?}
    DirSuccess -->|Yes| ReturnJSON["Return JSON array<br/>of directory contents"]
    DirSuccess -->|No| TreeSearch
    
    TreeSearch["Search Git Tree<br/>matchFiles()"]
    TreeSearch --> TreeMatch{Matches found?}
    TreeMatch -->|Yes| ReturnError["Return error with<br/>potential matches"]
    TreeMatch -->|No| NotFound["Return 'file not found'"]
```

Key implementation details:
1. **Raw Content API**: Fetches content directly for efficiency [pkg/github/repositories.go:648-648]().
2. **Directory handling**: Paths ending with `/` or failing raw fetch are treated as directory requests [pkg/github/repositories.go:611-611]().
3. **Fuzzy matching**: Uses `matchFiles` and `filterPaths` helpers to find similar paths when exact match fails [pkg/github/repositories_helper.go:95-162]().
4. **Resource URI format**: `repo://owner/repo/[ref|sha/sha]/contents/path` [pkg/github/repositories.go:683-683]().

Sources: [pkg/github/repositories.go:539-755](), [pkg/github/repositories_helper.go:95-162]()

## Reference Resolution

### Git Reference Handling

The `resolveGitReference()` helper ([pkg/github/repositories_helper.go:178-260]()) provides flexible reference resolution:

```mermaid
graph TD
    Start["resolveGitReference(ctx, client, owner, repo, ref, sha)"] --> CheckSHA{SHA provided?}
    
    CheckSHA -->|Yes| ReturnSHA["Return raw.ContentOpts{SHA: sha}"]
    CheckSHA -->|No| CheckRef{ref format?}
    
    CheckRef -->|Empty| GetDefault["Get repository default branch<br/>client.Repositories.Get()"]
    GetDefault --> SetDefault["ref = refs/heads/default_branch"]
    
    CheckRef -->|"refs/..."| FullyQualified["Already fully qualified"]
    
    CheckRef -->|"heads/..." or "tags/..."| AddPrefix["Prepend 'refs/'"]
    
    CheckRef -->|Short name| TryBranch["Try refs/heads/ref"]
    TryBranch --> BranchExists{Exists?}
    BranchExists -->|Yes| UseBranch["ref = refs/heads/ref"]
    BranchExists -->|No - 404| TryTag["Try refs/tags/ref"]
    TryTag --> TagExists{Exists?}
    TagExists -->|Yes| UseTag["ref = refs/tags/ref"]
    TagExists -->|No| RefError["Error: could not resolve"]
    
    FinalLookup["client.Git.GetRef(ctx, owner, repo, ref)"] --> ExtractSHA["Extract commit SHA"]
    ExtractSHA --> ReturnBoth["Return raw.ContentOpts{Ref: ref, SHA: sha}"]
```

Sources: [pkg/github/repositories_helper.go:178-260]()

## Branch Operations

### Branch Management Tools

| Tool | Method | Parameters | Return Type |
|------|--------|-----------|-------------|
| `list_branches` | GET | owner, repo, page?, perPage? | MinimalBranch[] |
| `create_branch` | POST | owner, repo, branch, from_branch? | Reference |

**ListBranches** ([pkg/github/repositories.go:224-308]()):
- Returns minimal branch data: name, commit SHA, and protected status [pkg/github/repositories.go:297-301]().
- Supports pagination via `page` and `perPage` parameters.

**CreateBranch** ([pkg/github/repositories.go:1038-1148]()):
- Creates branch from specified source or repository default.
- Uses `client.Git.CreateRef` to initialize the new pointer [pkg/github/repositories.go:1130-1133]().

Sources: [pkg/github/repositories.go:224-308](), [pkg/github/repositories.go:1038-1148]()

## Commit Operations

### Commit History Tools

**GetCommit** ([pkg/github/repositories.go:28-134]()):
- Retrieves detailed commit information via `client.Repositories.GetCommit` [pkg/github/repositories.go:99-99]().
- `detail` parameter controls the level of detail for changed files, including `none`, `stats`, or `full_patch` [pkg/github/repositories.go:53-57]().

**ListCommits** ([pkg/github/repositories.go:138-222]()):
- Lists commits for a branch via `client.Repositories.ListCommits` [pkg/github/repositories.go:214-214]().
- Supports filtering by `author`, `path`, `since`, and `until` [pkg/github/__toolsnaps__/list_commits.snap:9-47]().

Sources: [pkg/github/repositories.go:28-222](), [pkg/github/__toolsnaps__/list_commits.snap:1-56]()

## Repository Metadata Operations

### Repository Creation and Forking

**CreateRepository** ([pkg/github/repositories.go:434-537]()):
- Creates repository in authenticated user's account or specified organization [pkg/github/repositories.go:509-513]().
- Parameters: `name` (required), `description`, `organization`, `private`, `autoInit` [pkg/github/__toolsnaps__/create_repository.snap:7-27]().

**ForkRepository** ([pkg/github/repositories.go:757-847]()):
- Forks repository via `client.Repositories.CreateFork` [pkg/github/repositories.go:819-819]().
- Handles HTTP 202 Accepted status (fork in progress) specially using `isAcceptedError` [pkg/github/repositories.go:821-824]().

Sources: [pkg/github/repositories.go:434-537](), [pkg/github/repositories.go:757-847](), [pkg/github/__toolsnaps__/create_repository.snap:1-35]()

## Testing

The repository toolset has comprehensive test coverage in [pkg/github/repositories_test.go]().

### Test Structure

Tests follow a consistent pattern:
1. **Tool definition verification**: Uses `toolsnaps.Test` to ensure the tool schema matches the snapshot [pkg/github/repositories_test.go:31-32]().
2. **Mocking**: Uses `MockHTTPClientWithHandlers` to simulate GitHub API responses [pkg/github/repositories_test.go:83-101]().
3. **Execution**: Calls the tool handler with specific arguments and asserts on the `mcp.CallToolResult` [pkg/github/repositories_test.go:134-137]().

Sources: [pkg/github/repositories_test.go:29-180]()

---

# Page: Issues Toolset

# Issues Toolset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main_test.go](cmd/github-mcp-server/main_test.go)
- [docs/remote-server.md](docs/remote-server.md)
- [e2e/README.md](e2e/README.md)
- [e2e/e2e_test.go](e2e/e2e_test.go)
- [pkg/github/__toolsnaps__/add_issue_comment.snap](pkg/github/__toolsnaps__/add_issue_comment.snap)
- [pkg/github/__toolsnaps__/add_issue_comment_reaction.snap](pkg/github/__toolsnaps__/add_issue_comment_reaction.snap)
- [pkg/github/__toolsnaps__/add_issue_reaction.snap](pkg/github/__toolsnaps__/add_issue_reaction.snap)
- [pkg/github/__toolsnaps__/add_pull_request_review_comment_reaction.snap](pkg/github/__toolsnaps__/add_pull_request_review_comment_reaction.snap)
- [pkg/github/__toolsnaps__/add_reply_to_pull_request_comment.snap](pkg/github/__toolsnaps__/add_reply_to_pull_request_comment.snap)
- [pkg/github/__toolsnaps__/add_sub_issue.snap](pkg/github/__toolsnaps__/add_sub_issue.snap)
- [pkg/github/__toolsnaps__/assign_copilot_to_issue.snap](pkg/github/__toolsnaps__/assign_copilot_to_issue.snap)
- [pkg/github/__toolsnaps__/assign_copilot_to_issue_with_intent.snap](pkg/github/__toolsnaps__/assign_copilot_to_issue_with_intent.snap)
- [pkg/github/__toolsnaps__/find_duplicate_ff_duplicate_detection.snap](pkg/github/__toolsnaps__/find_duplicate_ff_duplicate_detection.snap)
- [pkg/github/__toolsnaps__/issue_dependency_read_ff_issue_dependencies.snap](pkg/github/__toolsnaps__/issue_dependency_read_ff_issue_dependencies.snap)
- [pkg/github/__toolsnaps__/issue_dependency_write_ff_issue_dependencies.snap](pkg/github/__toolsnaps__/issue_dependency_write_ff_issue_dependencies.snap)
- [pkg/github/__toolsnaps__/issue_read.snap](pkg/github/__toolsnaps__/issue_read.snap)
- [pkg/github/__toolsnaps__/list_issue_fields.snap](pkg/github/__toolsnaps__/list_issue_fields.snap)
- [pkg/github/__toolsnaps__/list_issues.snap](pkg/github/__toolsnaps__/list_issues.snap)
- [pkg/github/__toolsnaps__/pull_request_read.snap](pkg/github/__toolsnaps__/pull_request_read.snap)
- [pkg/github/__toolsnaps__/remove_sub_issue.snap](pkg/github/__toolsnaps__/remove_sub_issue.snap)
- [pkg/github/__toolsnaps__/reprioritize_sub_issue.snap](pkg/github/__toolsnaps__/reprioritize_sub_issue.snap)
- [pkg/github/__toolsnaps__/request_pull_request_reviewers.snap](pkg/github/__toolsnaps__/request_pull_request_reviewers.snap)
- [pkg/github/__toolsnaps__/set_issue_fields.snap](pkg/github/__toolsnaps__/set_issue_fields.snap)
- [pkg/github/__toolsnaps__/sub_issue_write.snap](pkg/github/__toolsnaps__/sub_issue_write.snap)
- [pkg/github/__toolsnaps__/update_issue_labels.snap](pkg/github/__toolsnaps__/update_issue_labels.snap)
- [pkg/github/__toolsnaps__/update_issue_type.snap](pkg/github/__toolsnaps__/update_issue_type.snap)
- [pkg/github/__toolsnaps__/update_pull_request.snap](pkg/github/__toolsnaps__/update_pull_request.snap)
- [pkg/github/copilot.go](pkg/github/copilot.go)
- [pkg/github/copilot_test.go](pkg/github/copilot_test.go)
- [pkg/github/csv_output_test.go](pkg/github/csv_output_test.go)
- [pkg/github/find_duplicate.go](pkg/github/find_duplicate.go)
- [pkg/github/find_duplicate_test.go](pkg/github/find_duplicate_test.go)
- [pkg/github/granular_tools_test.go](pkg/github/granular_tools_test.go)
- [pkg/github/issue_dependencies.go](pkg/github/issue_dependencies.go)
- [pkg/github/issue_dependencies_test.go](pkg/github/issue_dependencies_test.go)
- [pkg/github/issue_fields.go](pkg/github/issue_fields.go)
- [pkg/github/issue_fields_test.go](pkg/github/issue_fields_test.go)
- [pkg/github/issues.go](pkg/github/issues.go)
- [pkg/github/issues_granular.go](pkg/github/issues_granular.go)
- [pkg/github/issues_test.go](pkg/github/issues_test.go)

</details>



This document describes the Issues toolset, which provides comprehensive tools for managing GitHub Issues through the MCP server. This includes CRUD operations, commenting, sub-issue hierarchy management, searching, filtering, and GitHub Copilot assignment capabilities.

For pull request management, see [Pull Requests Toolset](#3.3). For repository operations, see [Repository Toolset](#3.1).

## Overview

The Issues toolset is implemented in [pkg/github/issues.go]() and [pkg/github/issues_granular.go](). It exposes tools for issue management using a hybrid API strategy, combining GitHub's REST and GraphQL APIs to optimize performance and enable advanced features like closing issues as duplicates and cursor-based pagination.

**Sources:** [pkg/github/issues.go:1-22](), [pkg/github/issues_granular.go:1-19]()

## Tool Inventory

The toolset provides the following tools, all registered under `ToolsetMetadataIssues`. Note that granular tools are enabled via the `issues-granular` feature flag.

| Tool Name | Purpose | Read-Only | API Used | Feature Flag |
|-----------|---------|-----------|----------|--------------|
| `issue_read` | Get issue details, comments, sub-issues, or labels | Yes | REST + GraphQL | None |
| `issue_write` | Create or update issues (supports multi-field updates) | No | REST + GraphQL | None |
| `add_issue_comment` | Add comments to issues | No | REST | None |
| `sub_issue_write` | Manage sub-issue hierarchy | No | REST | None |
| `list_issues` | List and filter repository issues | Yes | GraphQL | None |
| `search_issues` | Search issues across repositories | Yes | REST | None |
| `list_issue_types` | List available issue types for organization | Yes | REST | None |
| `assign_copilot_to_issue` | Assign GitHub Copilot to an issue | No | GraphQL | None |
| `create_issue` | Create a new issue (Granular) | No | REST | `issues-granular` |
| `update_issue_title` | Update an issue's title (Granular) | No | REST | `issues-granular` |
| `update_issue_body` | Update an issue's body (Granular) | No | REST | `issues-granular` |
| `update_issue_assignees` | Update an issue's assignees (Granular) | No | REST | `issues-granular` |
| `update_issue_labels` | Update an issue's labels (Granular) | No | REST | `issues-granular` |
| `update_issue_milestone` | Update an issue's milestone (Granular) | No | REST | `issues-granular` |
| `update_issue_type` | Update an issue's type (Granular) | No | GraphQL | `issues-granular` |
| `update_issue_state` | Update an issue's state (Granular) | No | GraphQL | `issues-granular` |
| `add_sub_issue` | Add a sub-issue to an issue (Granular) | No | REST | `issues-granular` |
| `remove_sub_issue` | Remove a sub-issue from an issue (Granular) | No | REST | `issues-granular` |
| `reprioritize_sub_issue` | Reprioritize a sub-issue (Granular) | No | REST | `issues-granular` |
| `set_issue_fields` | Set custom field values (Granular) | No | GraphQL | `issues-granular` |
| `add_issue_reaction` | Add a reaction to an issue (Granular) | No | GraphQL | `issues-granular` |
| `add_issue_comment_reaction` | Add a reaction to an issue comment (Granular) | No | GraphQL | `issues-granular` |
| `find_duplicate` | Find duplicate issues | Yes | GraphQL | `duplicate-detection` |
| `issue_dependency_read` | Read issue dependencies | Yes | GraphQL | `issue-dependencies` |
| `issue_dependency_write` | Write issue dependencies | No | GraphQL | `issue-dependencies` |
| `list_issue_fields` | List custom issue fields | Yes | GraphQL | `issue-fields` |

**Sources:** [pkg/github/issues.go:234-2033](), [pkg/github/issues_granular.go:111-192](), [pkg/github/granular_tools_test.go:64-91](), [pkg/github/find_duplicate.go:1-10](), [pkg/github/issue_dependencies.go:1-10](), [pkg/github/issue_fields.go:1-10]()

## Read Operations Architecture

```mermaid
graph TB
    IssueRead["issue_read tool<br/>[pkg/github/issues.go:234]"]
    
    subgraph "Method Router"
        Router["method parameter"]
    end
    
    subgraph "Read Methods"
        GetIssue["GetIssue<br/>[pkg/github/issues.go:330]<br/>REST API"]
        GetComments["GetIssueComments<br/>[pkg/github/issues.go:379]<br/>REST API"]
        GetSubIssues["GetSubIssues<br/>[pkg/github/issues.go:433]<br/>REST API"]
        GetParent["GetParentIssue<br/>[pkg/github/issues.go:509]<br/>REST API"]
        GetLabels["GetIssueLabels<br/>[pkg/github/issues.go:493]<br/>GraphQL API"]
    end
    
    subgraph "Security Layer"
        LockdownCheck["Lockdown Mode Check<br/>RepoAccessCache"]
    end
    
    subgraph "GitHub APIs"
        RESTIssues["client.Issues.Get"]
        RESTComments["client.Issues.ListComments"]
        RESTSubIssues["client.SubIssue.ListByIssue"]
        RESTParent["client.SubIssue.GetParent"]
        GraphQLLabels["GraphQL Query<br/>labels(first: 100)"]
    end
    
    IssueRead --> Router
    Router -->|"method=get"| GetIssue
    Router -->|"method=get_comments"| GetComments
    Router -->|"method=get_sub_issues"| GetSubIssues
    Router -->|"method=get_parent"| GetParent
    Router -->|"method=get_labels"| GetLabels
    
    GetIssue --> LockdownCheck
    GetComments --> LockdownCheck
    GetSubIssues --> LockdownCheck
    GetParent --> LockdownCheck
    
    GetIssue --> RESTIssues
    GetComments --> RESTComments
    GetSubIssues --> RESTSubIssues
    GetParent --> RESTParent
    GetLabels --> GraphQLLabels
```

The `issue_read` tool uses a method-based routing pattern where a single tool entry point dispatches to specialized handler functions. Lockdown mode filtering is applied to issue details, comments, and sub-issues based on user repository permissions.

**Sources:** [pkg/github/issues.go:234-544]()

## Write Operations and State Management

```mermaid
graph TB
    IssueWrite["issue_write tool<br/>[pkg/github/issues.go:997]"]
    
    subgraph "UI Gate (Insiders Mode)"
        UICheck["clientSupportsUI check<br/>[pkg/github/issues.go:1106]"]
        UISubmitted["_ui_submitted parameter<br/>[pkg/github/issues.go:1104]"]
    end
    
    subgraph "Method Router"
        WriteRouter["method parameter"]
    end
    
    subgraph "Write Operations"
        CreateIssue["CreateIssue<br/>[pkg/github/issues.go:1203]"]
        UpdateIssue["UpdateIssue<br/>[pkg/github/issues.go:1256]"]
    end
    
    subgraph "State Management"
        StateRouter["state parameter check"]
        ReopenMutation["ReopenIssue GraphQL<br/>[pkg/github/issues.go:1316]"]
        CloseMutation["CloseIssue GraphQL<br/>[pkg/github/issues.go:1336]"]
        FetchIDs["fetchIssueIDs<br/>[pkg/github/issues.go:46]"]
        GetStateReason["getCloseStateReason<br/>[pkg/github/issues.go:94]"]
    end
    
    subgraph "REST Operations"
        RESTCreate["client.Issues.Create"]
        RESTEdit["client.Issues.Edit"]
    end
    
    subgraph "GraphQL Mutations"
        GQLReopen["reopenIssue mutation"]
        GQLClose["closeIssue mutation<br/>with stateReason<br/>and duplicateIssueId"]
    end
    
    IssueWrite --> UICheck
    UICheck -->|"InsidersMode + UI client<br/>+ no _ui_submitted"| FormMessage["Return form message<br/>[pkg/github/issues.go:1112]"]
    UICheck -->|"Direct execution"| WriteRouter
    
    WriteRouter -->|"method=create"| CreateIssue
    WriteRouter -->|"method=update"| UpdateIssue
    
    CreateIssue --> RESTCreate
    UpdateIssue --> RESTEdit
    UpdateIssue --> StateRouter
    
    StateRouter -->|"state=open"| ReopenMutation
    StateRouter -->|"state=closed"| CloseMutation
    
    ReopenMutation --> FetchIDs
    CloseMutation --> FetchIDs
    CloseMutation --> GetStateReason
    
    FetchIDs --> GQLReopen
    FetchIDs --> GQLClose
```

The `issue_write` tool handles both creation and updates. When insiders mode is enabled and the client supports MCP Apps UI, the tool returns a form message instead of directly executing unless the `_ui_submitted` parameter is present. State changes require GraphQL mutations because the REST API doesn't support state reasons or duplicate linking.

**UI Resource Support**: The tool exposes a UI resource at `ui://github-mcp-server/issue-write` ([pkg/github/issues.go:995]()) for interactive form-based issue creation/updates.

### State Reasons

Issues can be closed with three state reasons:

| State Reason | GraphQL Enum | Usage |
|--------------|--------------|-------|
| `completed` | `COMPLETED` | Default - issue resolved |
| `not_planned` | `NOT_PLANNED` | Won't be implemented |
| `duplicate` | `DUPLICATE` | Requires `duplicate_of` parameter |

**Sources:** [pkg/github/issues.go:27-44, 46-103, 997-1379]()

## Granular Issue Tools

Granular tools allow models to perform specific updates without needing to provide the full issue object. These are implemented using the `issueUpdateTool` helper function.

```mermaid
graph TD
    subgraph "Granular Issue Tools (Feature Flag: issues-granular)"
        CreateIssue["create_issue<br/>[pkg/github/issues_granular.go:111]"]
        UpdateIssueTitle["update_issue_title<br/>[pkg/github/issues_granular.go:195]"]
        UpdateIssueBody["update_issue_body<br/>[pkg/github/issues_granular.go:215]"]
        UpdateIssueAssignees["update_issue_assignees<br/>[pkg/github/issues_granular.go:235]"]
        UpdateIssueLabels["update_issue_labels<br/>[pkg/github/issues_granular.go:260]"]
        UpdateIssueMilestone["update_issue_milestone<br/>[pkg/github/issues_granular.go:285]"]
        UpdateIssueType["update_issue_type<br/>[pkg/github/issues_granular.go:310]"]
        UpdateIssueState["update_issue_state<br/>[pkg/github/issues_granular.go:390]"]
        AddSubIssue["add_sub_issue<br/>[pkg/github/issues_granular.go:500]"]
        RemoveSubIssue["remove_sub_issue<br/>[pkg/github/issues_granular.go:560]"]
        ReprioritizeSubIssue["reprioritize_sub_issue<br/>[pkg/github/issues_granular.go:620]"]
        SetIssueFields["set_issue_fields<br/>[pkg/github/issues_granular.go:431]"]
        AddIssueReaction["add_issue_reaction<br/>[pkg/github/issues_granular.go:700]"]
        AddIssueCommentReaction["add_issue_comment_reaction<br/>[pkg/github/issues_granular.go:740]"]
    end

    subgraph "Implementation Details"
        IssueUpdateToolHelper["issueUpdateTool<br/>[pkg/github/issues_granular.go:27]"]
        RESTAPI["GitHub REST API<br/>client.Issues.Update"]
        GraphQLAPI["GitHub GraphQL API<br/>githubv4.Client.Mutate"]
    end

    CreateIssue --> RESTAPI
    UpdateIssueTitle --> IssueUpdateToolHelper
    UpdateIssueBody --> IssueUpdateToolHelper
    UpdateIssueAssignees --> IssueUpdateToolHelper
    UpdateIssueLabels --> IssueUpdateToolHelper
    UpdateIssueMilestone --> IssueUpdateToolHelper
    UpdateIssueState --> GraphQLAPI
    UpdateIssueType --> GraphQLAPI
    AddSubIssue --> RESTAPI
    RemoveSubIssue --> RESTAPI
    ReprioritizeSubIssue --> RESTAPI
    SetIssueFields --> GraphQLAPI
    AddIssueReaction --> GraphQLAPI
    AddIssueCommentReaction --> GraphQLAPI

    IssueUpdateToolHelper --> RESTAPI
```

The `issueUpdateTool` ([pkg/github/issues_granular.go:27]()) is a helper function that streamlines the creation of single-field issue update tools. Most granular updates leverage the GitHub REST API's `client.Issues.Update` method, while others like `update_issue_type`, `update_issue_state`, `set_issue_fields`, and reaction tools utilize GraphQL mutations for more specific functionality.

**Sources:** [pkg/github/issues_granular.go:27-108](), [pkg/github/issues_granular.go:111-779](), [pkg/github/granular_tools_test.go:73-96]()

## Sub-Issues Management

Sub-issues enable hierarchical task breakdown. The `sub_issue_write` tool supports:

- **Add**: `method=add`. Optionally replace existing parent with `replace_parent` flag.
- **Remove**: `method=remove`. Detach sub-issue from parent.
- **Reprioritize**: `method=reprioritize`. Reorder using `after_id` or `before_id`.

The granular tools `add_sub_issue`, `remove_sub_issue`, and `reprioritize_sub_issue` provide more focused operations for sub-issue management.

**Sources:** [pkg/github/issues.go:685-929](), [pkg/github/__toolsnaps__/add_sub_issue.snap:1-41](), [pkg/github/issues_granular.go:500-697]()

## List and Search Operations

### List Issues with GraphQL

The `list_issues` tool uses GraphQL for efficient cursor-based pagination. It selects one of four query structures (`ListIssuesQuery`, `ListIssuesQueryTypeWithLabels`, etc.) based on whether `labels` or `since` filters are provided.

**Sources:** [pkg/github/issues.go:147-204, 1382-1621]()

### Search Issues with REST

The `search_issues` tool delegates to the generic `searchHandler` and automatically prepends `is:issue` to search queries.

**Sources:** [pkg/github/issues.go:932-991]()

## Copilot Assignment

The `assign_copilot_to_issue` tool enables autonomous coding agent assignment with polling for pull request creation.

```mermaid
graph TD
    AssignTool["assign_copilot_to_issue<br/>[pkg/github/issues.go:1751]"]
    
    subgraph "Discovery Phase"
        FindCopilot["Search suggestedActors<br/>[pkg/github/issues.go:1848]"]
    end
    
    subgraph "Assignment Mutation"
        UpdateMutation["updateIssue mutation<br/>[pkg/github/issues.go:1942]"]
    end
    
    subgraph "Pull Request Polling"
        PollLoop["Poll loop<br/>[pkg/github/issues.go:1977]"]
        FindLinkedPR["findLinkedCopilotPR<br/>[pkg/github/issues.go:1992]"]
        TimelineQuery["Query timeline items<br/>[pkg/github/issues.go:1690]"]
    end
    
    AssignTool --> FindCopilot
    FindCopilot --> UpdateMutation
    UpdateMutation --> PollLoop
    PollLoop --> FindLinkedPR
    FindLinkedPR --> TimelineQuery
```

The tool paginates through `suggestedActors` to find the `copilot-swe-agent` bot. After assignment, it polls the issue timeline for `CrossReferencedEvent` items to identify the PR created by the agent.

**Sources:** [pkg/github/issues.go:1662-2033](), [pkg/github/__toolsnaps__/assign_copilot_to_issue.snap:1-50]()

## Feature-Flagged Tools

Several advanced issue management tools are enabled via feature flags.

### Find Duplicate Issues (`find_duplicate`)

The `find_duplicate` tool, enabled by the `duplicate-detection` feature flag, uses GraphQL to search for potential duplicate issues. It takes an issue number, owner, and repository as input and returns a list of issues that might be duplicates.

**Sources:** [pkg/github/find_duplicate.go:12-100](), [pkg/github/__toolsnaps__/find_duplicate_ff_duplicate_detection.snap:1-46]()

### Issue Dependencies (`issue_dependency_read`, `issue_dependency_write`)

The `issue_dependency_read` and `issue_dependency_write` tools, enabled by the `issue-dependencies` feature flag, allow for managing dependencies between issues. These tools use GraphQL mutations to establish or remove "blocks" relationships between issues.

**Sources:** [pkg/github/issue_dependencies.go:12-170](), [pkg/github/__toolsnaps__/issue_dependency_read_ff_issue_dependencies.snap:1-49](), [pkg/github/__toolsnaps__/issue_dependency_write_ff_issue_dependencies.snap:1-50]()

### Issue Fields (`list_issue_fields`)

The `list_issue_fields` tool, enabled by the `issue-fields` feature flag, retrieves a list of custom fields configured for issues within a repository. This tool is useful for dynamically discovering available fields for use with `set_issue_fields`.

**Sources:** [pkg/github/issue_fields.go:12-100](), [pkg/github/__toolsnaps__/list_issue_fields.snap:1-25]()

## Lockdown Mode and Security

When lockdown mode is enabled, the toolset filters issue content to prevent exposure of content from external contributors in public repositories.

- **GetIssue**: Checks if the issue author has push access ([pkg/github/issues.go:351]()).
- **GetIssueComments**: Filters the comment list ([pkg/github/issues.go:414]()).
- **GetSubIssues**: Filters the sub-issue list ([pkg/github/issues.go:474]()).
- **GetParentIssue**: Checks if the parent issue author has push access ([pkg/github/issues.go:529]()).

**Sources:** [pkg/github/issues.go:332-508](), [pkg/github/issues_test.go:205-223]()

## Input Sanitization

All issue titles and bodies are sanitized using `sanitize.Sanitize()` to prevent malicious HTML/script injection. This occurs both when reading from GraphQL fragments ([pkg/github/issues.go:220, 228]()) and when returning REST responses ([pkg/github/issues.go:370-376]()).

**Sources:** [pkg/github/issues.go:206-231, 332-382]()

---

# Page: Pull Requests Toolset

# Pull Requests Toolset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/github-mcp-server/main_test.go](cmd/github-mcp-server/main_test.go)
- [pkg/github/__toolsnaps__/get_commit.snap](pkg/github/__toolsnaps__/get_commit.snap)
- [pkg/github/__toolsnaps__/get_file_contents.snap](pkg/github/__toolsnaps__/get_file_contents.snap)
- [pkg/github/__toolsnaps__/issue_read.snap](pkg/github/__toolsnaps__/issue_read.snap)
- [pkg/github/__toolsnaps__/list_commits.snap](pkg/github/__toolsnaps__/list_commits.snap)
- [pkg/github/__toolsnaps__/list_pull_requests.snap](pkg/github/__toolsnaps__/list_pull_requests.snap)
- [pkg/github/__toolsnaps__/list_releases.snap](pkg/github/__toolsnaps__/list_releases.snap)
- [pkg/github/__toolsnaps__/pull_request_read.snap](pkg/github/__toolsnaps__/pull_request_read.snap)
- [pkg/github/__toolsnaps__/request_pull_request_reviewers.snap](pkg/github/__toolsnaps__/request_pull_request_reviewers.snap)
- [pkg/github/__toolsnaps__/search_code.snap](pkg/github/__toolsnaps__/search_code.snap)
- [pkg/github/__toolsnaps__/search_repositories.snap](pkg/github/__toolsnaps__/search_repositories.snap)
- [pkg/github/__toolsnaps__/search_users.snap](pkg/github/__toolsnaps__/search_users.snap)
- [pkg/github/__toolsnaps__/set_issue_fields.snap](pkg/github/__toolsnaps__/set_issue_fields.snap)
- [pkg/github/__toolsnaps__/sub_issue_write.snap](pkg/github/__toolsnaps__/sub_issue_write.snap)
- [pkg/github/__toolsnaps__/update_issue_labels.snap](pkg/github/__toolsnaps__/update_issue_labels.snap)
- [pkg/github/__toolsnaps__/update_issue_type.snap](pkg/github/__toolsnaps__/update_issue_type.snap)
- [pkg/github/__toolsnaps__/update_pull_request.snap](pkg/github/__toolsnaps__/update_pull_request.snap)
- [pkg/github/granular_tools_test.go](pkg/github/granular_tools_test.go)
- [pkg/github/issues_granular.go](pkg/github/issues_granular.go)
- [pkg/github/minimal_types.go](pkg/github/minimal_types.go)
- [pkg/github/pullrequests.go](pkg/github/pullrequests.go)
- [pkg/github/pullrequests_granular.go](pkg/github/pullrequests_granular.go)
- [pkg/github/pullrequests_test.go](pkg/github/pullrequests_test.go)

</details>



The Pull Requests Toolset provides comprehensive tools for managing GitHub pull requests, including creating, reading, updating, merging, and reviewing PRs. This toolset is one of the core toolsets in the GitHub MCP Server. It employs a hybrid REST and GraphQL API approach, using REST for most CRUD operations and GraphQL for operations that require state transitions not available in REST (such as draft status changes or thread resolution) or for complex relationship queries.

For information about issue management, see [Issues Toolset](#3.2). For repository file operations, see [Repository Toolset](#3.1).

## Tool Overview

The toolset contains multiple tool functions that expose pull request functionality through the `inventory.ServerTool` interface:

| Tool Name | Type | Primary API | Purpose |
|-----------|------|-------------|---------|
| `pull_request_read` | Read | REST + GraphQL | Multi-method tool for retrieving PR data (9 methods) |
| `list_pull_requests` | Read | REST | List PRs with filtering and sorting |
| `search_pull_requests` | Read | REST | Search PRs using GitHub's search syntax |
| `create_pull_request` | Write | REST | Create new pull requests |
| `update_pull_request` | Write | REST + GraphQL | Update PR fields and draft status |
| `merge_pull_request` | Write | REST | Merge a pull request |
| `update_pull_request_branch` | Write | REST | Update PR branch with base branch changes |
| `pull_request_review_write` | Write | GraphQL | Create, submit, or delete reviews; resolve threads |
| `add_comment_to_pending_review` | Write | GraphQL | Add comments to pending reviews |
| `request_pull_request_reviewers` | Write | REST | Request reviewers for a pull request |
| `create_pull_request_review` | Write | GraphQL | Create a pull request review |
| `submit_pending_pull_request_review` | Write | GraphQL | Submit a pending pull request review |
| `delete_pending_pull_request_review` | Write | GraphQL | Delete a pending pull request review |
| `add_pull_request_review_comment` | Write | GraphQL | Add a comment to a pull request review |
| `resolve_review_thread` | Write | GraphQL | Resolve a pull request review thread |
| `unresolve_review_thread` | Write | GraphQL | Unresolve a pull request review thread |
| `add_pull_request_review_comment_reaction` | Write | GraphQL | Add a reaction to a pull request review comment |
| `request_copilot_review` | Write | REST | Request automated Copilot code review |

Sources: [pkg/github/pullrequests.go:1-1744](), [pkg/github/pullrequests_granular.go:1-841](), [pkg/github/__toolsnaps__/pull_request_read.snap:1-62](), [pkg/github/__toolsnaps__/update_pull_request.snap:1-64](), [pkg/github/__toolsnaps__/request_pull_request_reviewers.snap:1-42]()

## Multi-Method Read Tool Pattern

The `PullRequestRead` tool implements a method-based dispatch pattern, consolidating nine related read operations into a single tool interface. This reduces the total number of tools an LLM must manage while providing granular access to PR data.

```mermaid
graph TD
    Client["MCP Client Request"]
    Tool["PullRequestRead Tool Handler<br/>[pkg/github/pullrequests.go:83-160]"]
    MethodParam["method parameter<br/>(string enum)"]
    
    GetPR["GetPullRequest()<br/>[pkg/github/pullrequests.go:162-205]<br/>client.PullRequests.Get()"]
    GetDiff["GetPullRequestDiff()<br/>[pkg/github/pullrequests.go:207-235]<br/>client.PullRequests.GetRaw()"]
    GetStatus["GetPullRequestStatus()<br/>[pkg/github/pullrequests.go:237-281]<br/>client.Repositories.GetCombinedStatus()"]
    GetFiles["GetPullRequestFiles()<br/>[pkg/github/pullrequests.go:283-312]<br/>client.PullRequests.ListFiles()"]
    GetCommits["GetPullRequestCommits()<br/>[pkg/github/pullrequests.go:440-465]<br/>client.PullRequests.ListCommits()"]
    GetRevComments["GetPullRequestReviewComments()<br/>[pkg/github/pullrequests.go:314-371]<br/>GraphQL Query"]
    GetReviews["GetPullRequestReviews()<br/>[pkg/github/pullrequests.go:373-398]<br/>client.PullRequests.ListReviews()"]
    GetComments["GetIssueComments()<br/>[pkg/github/pullrequests.go:467-492]"]
    GetCheckRuns["GetPullRequestCheckRuns()<br/>[pkg/github/pullrequests.go:400-438]"]
    
    Client --> Tool
    Tool --> MethodParam
    
    MethodParam -->|"get"| GetPR
    MethodParam -->|"get_diff"| GetDiff
    MethodParam -->|"get_status"| GetStatus
    MethodParam -->|"get_files"| GetFiles
    MethodParam -->|"get_commits"| GetCommits
    MethodParam -->|"get_review_comments"| GetRevComments
    MethodParam -->|"get_reviews"| GetReviews
    MethodParam -->|"get_comments"| GetComments
    MethodParam -->|"get_check_runs"| GetCheckRuns
```

The tool handler extracts the `method` parameter and dispatches to the appropriate internal function [pkg/github/pullrequests.go:83-160](). The `get_diff` method returns raw unified diff output [pkg/github/pullrequests.go:207-235](), while other methods return JSON-serialized GitHub API responses. Notably, `get_review_comments` uses the GraphQL client to retrieve nested thread data, including metadata like `isResolved` and `isOutdated` [pkg/github/pullrequests.go:314-371]().

Sources: [pkg/github/pullrequests.go:26-160](), [pkg/github/pullrequests.go:162-492](), [pkg/github/__toolsnaps__/pull_request_read.snap:1-62]()

## Write Operations: Create and Merge

### CreatePullRequest

Creates a new pull request. The tool constructs a `github.NewPullRequest` struct and calls `client.PullRequests.Create()` [pkg/github/pullrequests.go:530](). On success, it returns a `MinimalResponse` containing only the PR ID and URL to minimize context window usage for AI agents [pkg/github/pullrequests.go:551-561]().

Sources: [pkg/github/pullrequests.go:494-563]()

### MergePullRequest

Merges a pull request using one of three methods: `merge`, `squash`, or `rebase`. The implementation calls `client.PullRequests.Merge()` [pkg/github/pullrequests.go:1014]() and returns the full `github.PullRequestMergeResult` containing the merged status and commit SHA [pkg/github/pullrequests.go:1028-1038]().

Sources: [pkg/github/pullrequests.go:954-1045]()

## Dual REST/GraphQL Update Architecture

The `UpdatePullRequest` tool demonstrates the system's hybrid API approach, using both REST and GraphQL within a single tool operation to handle fields that REST cannot modify (like draft status).

```mermaid
graph TD
    Handler["UpdatePullRequest Handler<br/>[pkg/github/pullrequests.go:566-840]"]
    
    ParamCheck["Parameter Extraction<br/>[pkg/github/pullrequests.go:605-650]"]
    
    RESTUpdate["REST API Update<br/>client.PullRequests.Edit()<br/>[pkg/github/pullrequests.go:680]"]
    RestFields["Field Updates:<br/>• title<br/>• body<br/>• state (open/closed)<br/>• base<br/>• maintainer_can_modify"]
    
    GQLUpdate["GraphQL Mutation<br/>[pkg/github/pullrequests.go:718-772]"]
    DraftQuery["Query PR ID and<br/>current draft status<br/>[pkg/github/pullrequests.go:729]"]
    ConvertToDraft["ConvertPullRequestToDraft<br/>[pkg/github/pullrequests.go:750]"]
    MarkReady["MarkPullRequestReadyForReview<br/>[pkg/github/pullrequests.go:761]"]
    
    ReviewersUpdate["REST API Update<br/>client.PullRequests.RequestReviewers()<br/>[pkg/github/pullrequests.go:790]"]
    
    FinalGet["Final REST GET<br/>client.PullRequests.Get()<br/>[pkg/github/pullrequests.go:816]"]
    
    Handler --> ParamCheck
    
    ParamCheck -->|"REST fields provided"| RESTUpdate
    RESTUpdate --> RestFields
    RestFields --> FinalGet
    
    ParamCheck -->|"draft parameter provided"| GQLUpdate
    GQLUpdate --> DraftQuery
    DraftQuery -->|"current != desired"| ConvertToDraft
    DraftQuery -->|"current != desired"| MarkReady
    ConvertToDraft --> FinalGet
    MarkReady --> FinalGet
    
    ParamCheck -->|"reviewers provided"| ReviewersUpdate
    ReviewersUpdate --> FinalGet
```

The REST API's `PATCH /repos/{owner}/{repo}/pulls/{pull_number}` endpoint does not support changing draft status. This requires GraphQL mutations `ConvertPullRequestToDraft` and `MarkPullRequestReadyForReview`. The tool queries the PR's current status via GraphQL first to avoid redundant mutations [pkg/github/pullrequests.go:729]().

Sources: [pkg/github/pullrequests.go:566-840]()

## Review Management with GraphQL

Pull request review operations (creating, submitting, and thread resolution) are implemented primarily with GraphQL to provide a more cohesive experience than the segmented REST endpoints.

```mermaid
graph TD
    subgraph "PullRequestReviewWrite [pkg/github/pullrequests.go:1184-1251]"
        Handler["Handler Dispatch"]
        
        Create["method='create'<br/>CreatePullRequestReview()<br/>[pkg/github/pullrequests.go:1253-1309]"]
        Submit["method='submit_pending'<br/>SubmitPendingPullRequestReview()<br/>[pkg/github/pullrequests.go:1311-1367]"]
        Resolve["method='resolve_thread'<br/>ResolveReviewThread()<br/>[pkg/github/pullrequests.go:1369-1425]"]
        Unresolve["method='unresolve_thread'<br/>UnresolveReviewThread()<br/>[pkg/github/pullrequests.go:1427-1483]"]
    end
    
    subgraph "GraphQL Operations"
        AddReview["Mutation: addPullRequestReview<br/>[pkg/github/pullrequests.go:1279]"]
        SubmitReview["Mutation: submitPullRequestReview<br/>[pkg/github/pullrequests.go:1337]"]
        ResolveMut["Mutation: resolveReviewThread<br/>[pkg/github/pullrequests.go:1395]"]
        UnresolveMut["Mutation: unresolveReviewThread<br/>[pkg/github/pullrequests.go:1453]"]
    end
    
    Handler --> Create
    Create --> AddReview
    Handler --> Submit
    Submit --> SubmitReview
    Handler --> Resolve
    Resolve --> ResolveMut
    Handler --> Unresolve
    Unresolve --> UnresolveMut
```

### Review Workflow

1.  **Create Review**: The `create` method in `pull_request_review_write` accepts optional `event` and `body`. If `event` is provided (`APPROVE`, `REQUEST_CHANGES`, or `COMMENT`), the review is immediately submitted. If omitted, a pending review is created [pkg/github/pullrequests.go:1253-1309]().
2.  **Add Comments**: The `AddCommentToPendingReview` tool adds line-level or file-level comments to the authenticated user's latest pending review [pkg/github/pullrequests.go:1485-1640]().
3.  **Resolve Threads**: The `resolve_thread` and `unresolve_thread` methods in `pull_request_review_write` allow managing the resolution status of specific review threads using their GraphQL Node IDs [pkg/github/pullrequests.go:1369-1483]().

Sources: [pkg/github/pullrequests.go:1184-1640](), [pkg/github/__toolsnaps__/pull_request_review_write.snap:1-62]()

## Granular Pull Request Update Tools

The Pull Requests Toolset also includes granular tools for updating specific aspects of a pull request, similar to the granular issue update tools. These tools are enabled by the `FeatureFlagPullRequestsGranular` feature flag [pkg/github/granular_tools_test.go:141]().

```mermaid
graph TD
    subgraph "Granular Pull Request Tools"
        UpdateTitle["GranularUpdatePullRequestTitle<br/>[pkg/github/pullrequests_granular.go:100-119]"]
        UpdateBody["GranularUpdatePullRequestBody<br/>[pkg/github/pullrequests_granular.go:121-140]"]
        UpdateState["GranularUpdatePullRequestState<br/>[pkg/github/pullrequests_granular.go:142-161]"]
        UpdateDraftState["GranularUpdatePullRequestDraftState<br/>[pkg/github/pullrequests_granular.go:163-182]"]
        RequestReviewers["GranularRequestPullRequestReviewers<br/>[pkg/github/pullrequests_granular.go:184-240]"]
        CreateReview["GranularCreatePullRequestReview<br/>[pkg/github/pullrequests_granular.go:242-300]"]
        SubmitReview["GranularSubmitPendingPullRequestReview<br/>[pkg/github/pullrequests_granular.go:302-360]"]
        DeleteReview["GranularDeletePendingPullRequestReview<br/>[pkg/github/pullrequests_granular.go:362-418]"]
        AddComment["GranularAddPullRequestReviewComment<br/>[pkg/github/pullrequests_granular.go:420-480]"]
        ResolveThread["GranularResolveReviewThread<br/>[pkg/github/pullrequests_granular.go:482-538]"]
        UnresolveThread["GranularUnresolveReviewThread<br/>[pkg/github/pullrequests_granular.go:540-596]"]
        AddCommentReaction["GranularAddPullRequestReviewCommentReaction<br/>[pkg/github/pullrequests_granular.go:598-656]"]
    end

    UpdateTitle --> "Update PR Title"
    UpdateBody --> "Update PR Body"
    UpdateState --> "Update PR State (open/closed)"
    UpdateDraftState --> "Toggle PR Draft Status"
    RequestReviewers --> "Request Reviewers"
    CreateReview --> "Create PR Review"
    SubmitReview --> "Submit Pending Review"
    DeleteReview --> "Delete Pending Review"
    AddComment --> "Add Review Comment"
    ResolveThread --> "Resolve Review Thread"
    UnresolveThread --> "Unresolve Review Thread"
    AddCommentReaction --> "Add Reaction to Review Comment"
```

These tools provide fine-grained control over specific pull request attributes and review actions. For example, `GranularUpdatePullRequestTitle` [pkg/github/pullrequests_granular.go:100-119]() allows updating only the title, while `GranularRequestPullRequestReviewers` [pkg/github/pullrequests_granular.go:184-240]() specifically handles reviewer requests.

Sources: [pkg/github/pullrequests_granular.go:1-656](), [pkg/github/granular_tools_test.go:110-144]()

## Copilot Integration

The `RequestCopilotReview` tool requests an automated code review from GitHub Copilot by adding the special bot account `copilot-pull-request-reviewer[bot]` as a reviewer [pkg/github/pullrequests.go:1642-1716]().

Sources: [pkg/github/pullrequests.go:1642-1716]()

## Implementation Patterns

### Sanitization and Lockdown
The `GetPullRequest` function includes logic to sanitize the title and body of the PR using the `sanitize.Sanitize` utility. Additionally, if `LockdownMode` is enabled, the tool checks the `RepoAccessCache` to ensure the content is "safe" (i.e., not from a blocked user) before returning it to the LLM [pkg/github/pullrequests.go:166-187]().

Sources: [pkg/github/pullrequests.go:166-187]()

### Minimal Response Pattern
Write operations return a `MinimalResponse` struct containing only the ID and HTML URL. This pattern is used in `CreatePullRequest` [pkg/github/pullrequests.go:551-561](), `UpdatePullRequest` [pkg/github/pullrequests.go:828-838](), and `MergePullRequest` [pkg/github/pullrequests.go:1028-1038]() to reduce the payload size.

Sources: [pkg/github/pullrequests.go:551-561](), [pkg/github/pullrequests.go:828-838](), [pkg/github/pullrequests.go:1028-1038]()

### GraphQL Helpers
The toolset uses helper functions like `newGQLStringlike` and `newGQLIntPtr` to handle the conversion of primitive Go types to the pointer-based types required by the `shurcooL/githubv4` library [pkg/github/pullrequests.go:1718-1744]().

Sources: [pkg/github/pullrequests.go:1718-1744]()

---

# Page: Search and Code Security Toolsets

# Search and Code Security Toolsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/toolsets-and-icons.md](docs/toolsets-and-icons.md)
- [pkg/github/__toolsnaps__/get_code_quality_finding.snap](pkg/github/__toolsnaps__/get_code_quality_finding.snap)
- [pkg/github/__toolsnaps__/get_commit.snap](pkg/github/__toolsnaps__/get_commit.snap)
- [pkg/github/__toolsnaps__/get_file_contents.snap](pkg/github/__toolsnaps__/get_file_contents.snap)
- [pkg/github/__toolsnaps__/list_commits.snap](pkg/github/__toolsnaps__/list_commits.snap)
- [pkg/github/__toolsnaps__/list_pull_requests.snap](pkg/github/__toolsnaps__/list_pull_requests.snap)
- [pkg/github/__toolsnaps__/list_releases.snap](pkg/github/__toolsnaps__/list_releases.snap)
- [pkg/github/__toolsnaps__/search_code.snap](pkg/github/__toolsnaps__/search_code.snap)
- [pkg/github/__toolsnaps__/search_issues.snap](pkg/github/__toolsnaps__/search_issues.snap)
- [pkg/github/__toolsnaps__/search_pull_requests.snap](pkg/github/__toolsnaps__/search_pull_requests.snap)
- [pkg/github/__toolsnaps__/search_repositories.snap](pkg/github/__toolsnaps__/search_repositories.snap)
- [pkg/github/__toolsnaps__/search_users.snap](pkg/github/__toolsnaps__/search_users.snap)
- [pkg/github/code_quality.go](pkg/github/code_quality.go)
- [pkg/github/code_quality_test.go](pkg/github/code_quality_test.go)
- [pkg/github/code_scanning.go](pkg/github/code_scanning.go)
- [pkg/github/code_scanning_test.go](pkg/github/code_scanning_test.go)
- [pkg/github/gists.go](pkg/github/gists.go)
- [pkg/github/helper_test.go](pkg/github/helper_test.go)
- [pkg/github/inventory.go](pkg/github/inventory.go)
- [pkg/github/notifications.go](pkg/github/notifications.go)
- [pkg/github/repositories.go](pkg/github/repositories.go)
- [pkg/github/repositories_test.go](pkg/github/repositories_test.go)
- [pkg/github/search.go](pkg/github/search.go)
- [pkg/github/search_semantic_test.go](pkg/github/search_semantic_test.go)
- [pkg/github/search_test.go](pkg/github/search_test.go)
- [pkg/github/search_utils.go](pkg/github/search_utils.go)
- [pkg/github/secret_scanning.go](pkg/github/secret_scanning.go)
- [pkg/octicons/icons/code-square-dark.png](pkg/octicons/icons/code-square-dark.png)
- [pkg/octicons/icons/code-square-light.png](pkg/octicons/icons/code-square-light.png)
- [pkg/octicons/required_icons.txt](pkg/octicons/required_icons.txt)

</details>



## Purpose and Scope

This document covers two related but distinct toolsets that enable discovery and security operations across GitHub:

- **Search Toolset**: Provides tools for searching repositories, code, users, and organizations using GitHub's native search engine.
- **Code Security Toolset**: Provides tools for retrieving and filtering code scanning alerts from GitHub Advanced Security.
- **Code Quality Toolset**: Provides tools for retrieving and filtering code quality findings.
- **Secret Scanning Toolset**: Provides tools for retrieving and filtering secret scanning alerts.

These toolsets are part of the default-enabled capabilities and belong to the `repos` (for search), `code_security` (for code scanning alerts), `code_quality` (for code quality findings), and `secret_protection` (for secret scanning alerts) toolset categories. For information about repository file operations, see [Repository Toolset](). For information about other security features like Dependabot, see [Additional Toolsets]().

**Sources:** [pkg/github/search.go:1-18](), [pkg/github/code_scanning.go:1-17](), [pkg/github/code_quality.go:1-17](), [pkg/github/secret_scanning.go:1-19]()

---

## Search Toolset Overview

The search toolset exposes GitHub's powerful search API through four specialized tools. All search tools support pagination and advanced query syntax, and are marked as read-only operations.

| Tool Name | Purpose | Primary Use Case | Minimal Output |
|-----------|---------|------------------|----------------|
| `search_repositories` | Search for repositories by name, description, topics, metadata | Discovering projects, finding examples, locating specific repositories | Yes (default) |
| `search_code` | Search for code across all GitHub repositories | Finding exact symbols, functions, classes, or code patterns | No |
| `search_users` | Search for GitHub users by username, name, profile info | Locating developers, contributors, team members | Yes (always) |
| `search_orgs` | Search for GitHub organizations by name, location, metadata | Discovering companies, open source foundations, teams | Yes (always) |

All search tools are registered under `ToolsetMetadataRepos` and require the `scopes.Repo` OAuth scope (except `search_users` and `search_orgs` which require `scopes.User` and `scopes.ReadOrg` respectively).

**Sources:** [pkg/github/search.go:21-59](), [pkg/github/search.go:170-202](), [pkg/github/search.go:351-390](), [pkg/github/search.go:393-432]()

---

## Search Tool Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["User Search Intent"]
    end

    subgraph "Code Entity Space"
        SearchReposTool["SearchRepositories()<br/>pkg/github/search.go:21"]
        SearchCodeTool["SearchCode()<br/>pkg/github/search.go:170"]
        SearchUsersTool["SearchUsers()<br/>pkg/github/search.go:351"]
        SearchOrgsTool["SearchOrgs()<br/>pkg/github/search.go:393"]
        
        RepoHandler["Repository Handler Closure<br/>pkg/github/search.go:61"]
        CodeHandler["Code Handler Closure<br/>pkg/github/search.go:204"]
        UserOrgHandler["userOrOrgHandler()<br/>pkg/github/search.go:264"]
        
        SearchAPI["client.Search<br/>github.com/google/go-github/v89/github"]
    end
    
    UserQuery -.->|"mcp.CallToolRequest"| SearchReposTool
    UserQuery -.->|"mcp.CallToolRequest"| SearchCodeTool
    UserQuery -.->|"mcp.CallToolRequest"| SearchUsersTool
    UserQuery -.->|"mcp.CallToolRequest"| SearchOrgsTool
    
    SearchReposTool --> RepoHandler
    SearchCodeTool --> CodeHandler
    SearchUsersTool --> UserOrgHandler
    SearchOrgsTool --> UserOrgHandler
    
    RepoHandler -->|"client.Search.Repositories"| SearchAPI
    CodeHandler -->|"client.Search.Code"| SearchAPI
    UserOrgHandler -->|"client.Search.Users or client.Search.Organizations"| SearchAPI
```

**Tool Registration Flow**: Each search tool is created using the `NewTool` factory pattern, which wraps tool metadata (`mcp.Tool`), required OAuth scopes, and a handler function. The handler extracts parameters using helpers like `RequiredParam` and `OptionalPaginationParams`, calls the appropriate GitHub API method, and converts responses.

**Sources:** [pkg/github/search.go:49-61](), [pkg/github/search.go:192-204](), [pkg/github/search.go:264-270]()

---

## Repository Search

The `search_repositories` tool searches for GitHub repositories using GitHub's repository search API. It supports advanced search syntax and optional minimal output mode.

### Input Schema

The tool accepts a `query`, `sort`, `order`, and a `minimal_output` flag [pkg/github/search.go:22-46](). It also includes pagination parameters via `WithPagination` [pkg/github/search.go:47]().

### Minimal vs Full Output

By default, `search_repositories` returns a `MinimalRepository` structure to reduce token usage. When `minimal_output=false`, it returns the full GitHub API `Repository` object.

**Minimal Response Structure:**
```go
type MinimalSearchRepositoriesResult struct {
	TotalCount        int
	IncompleteResults bool
	Items             []MinimalRepository
}
```

The conversion happens at [pkg/github/search.go:115-145](), where each `github.Repository` from the API response is transformed into `MinimalRepository` fields like `ID`, `FullName`, `Stars`, and `Topics`.

**Sources:** [pkg/github/search.go:113-162](), [pkg/github/search_test.go:171-229]()

---

## Code Search

The `search_code` tool performs fast, precise code search across all GitHub repositories using GitHub's native code search engine. Unlike repository search, this always returns full API responses.

### Input Schema

```
query (required, string): Code search query with GitHub syntax
sort (optional, string): Sort field (only "indexed" supported)
order (optional, string): Sort order - "asc" or "desc"
page, perPage (optional, number): Pagination parameters
```

The handler implementation at [pkg/github/search.go:204-261]() extracts these parameters and calls `client.Search.Code`.

**Sources:** [pkg/github/search.go:171-190](), [pkg/github/search.go:237-237]()

---

## User and Organization Search

Both `search_users` and `search_orgs` share a common handler function `userOrOrgHandler` [pkg/github/search.go:264]() that automatically scopes queries to the appropriate account type.

### Shared Handler Implementation

The `userOrOrgHandler` check prevents duplicate type qualifiers if the user already specified `type:user` or `type:org` in their query [pkg/github/search.go:296-299]().

```go
searchQuery := query
if !hasTypeFilter(query) {
    searchQuery = "type:" + accountType + " " + query
}
```

### Minimal Output Structure

Both tools always return minimal user information defined in `MinimalUser` [pkg/github/search.go:275-280](), which includes `Login`, `ID`, `ProfileURL`, and `AvatarURL`.

**Sources:** [pkg/github/search.go:264-348](), [pkg/github/search.go:351-432]()

---

## Code Security Toolset Overview

The code security toolset provides access to GitHub Advanced Security code scanning alerts. These tools enable retrieval and filtering of security vulnerabilities detected by code analysis tools like CodeQL.

| Tool Name | Purpose | Filtering Options |
|-----------|---------|-------------------|
| `get_code_scanning_alert` | Get details of a specific alert by number | None (retrieves single alert) |
| `list_code_scanning_alerts` | List alerts for a repository with filtering | state, ref, severity, tool_name |

Both tools are registered under `ToolsetMetadataCodeSecurity` [pkg/github/code_scanning.go:21](), [pkg/github/code_scanning.go:98]() and require the `scopes.SecurityEvents` OAuth scope [pkg/github/code_scanning.go:48](), [pkg/github/code_scanning.go:140]().

**Sources:** [pkg/github/code_scanning.go:19-197]()

---

## Code Security Tool Implementation

```mermaid
graph TB
    subgraph "Natural Language Space"
        AlertRequest["Security Alert Inquiry"]
    end

    subgraph "Code Entity Space"
        GetAlert["GetCodeScanningAlert()<br/>pkg/github/code_scanning.go:19"]
        ListAlerts["ListCodeScanningAlerts()<br/>pkg/github/code_scanning.go:96"]
        
        GetMethod["client.CodeScanning.GetAlert()<br/>pkg/github/code_scanning.go:68"]
        ListMethod["client.CodeScanning.ListAlertsForRepo()<br/>pkg/github/code_scanning.go:171"]
        
        GitHubClient["github.Client<br/>github.com/google/go-github/v89/github"]
    end
    
    AlertRequest -.->|"mcp.CallToolRequest"| GetAlert
    AlertRequest -.->|"mcp.CallToolRequest"| ListAlerts
    
    GetAlert --> GetMethod
    ListAlerts --> ListMethod
    
    GetMethod --> GitHubClient
    ListMethod --> GitHubClient
```

**Tool Flow**: Both code security tools follow a simple pattern: extract parameters using `RequiredParam` or `OptionalParam`, call the appropriate `CodeScanning` API method, and return the full GitHub API response as JSON.

**Sources:** [pkg/github/code_scanning.go:49-93](), [pkg/github/code_scanning.go:141-196]()

---

## Getting Individual Code Scanning Alerts

The `get_code_scanning_alert` tool retrieves details of a specific code scanning alert by its alert number.

### Input Schema

The tool requires `owner`, `repo`, and `alertNumber` [pkg/github/code_scanning.go:31-46]().

### Implementation Details

The handler at [pkg/github/code_scanning.go:49-93]() performs these steps:
1. **Parameter Extraction**: Uses `RequiredParam` for strings and `RequiredInt` for the alert number [pkg/github/code_scanning.go:50-61]().
2. **API Call**: Invokes `client.CodeScanning.GetAlert(ctx, owner, repo, int64(alertNumber))` [pkg/github/code_scanning.go:68]().
3. **Response Handling**: Marshals the resulting `github.Alert` object to JSON [pkg/github/code_scanning.go:86-89]().

**Sources:** [pkg/github/code_scanning.go:19-94](), [pkg/github/code_scanning_test.go:17-121]()

---

## Listing Code Scanning Alerts with Filtering

The `list_code_scanning_alerts` tool retrieves a filtered list of code scanning alerts for a repository.

### Input Schema

The tool accepts `owner`, `repo`, and optional filters for `state`, `ref`, `severity`, and `tool_name` [pkg/github/code_scanning.go:107-138]().

### Default Behavior

At [pkg/github/code_scanning.go:117-122](), the tool schema specifies:
- Default state is `"open"`.
- All other filters are optional.

### Implementation Details

The handler at [pkg/github/code_scanning.go:141-196]():
1. **Parameter Extraction**: Extracts optional parameters using `OptionalParam` [pkg/github/code_scanning.go:150-165]().
2. **Options Construction**: Builds `github.AlertListOptions` with provided filters [pkg/github/code_scanning.go:171]().
3. **API Call**: Invokes `client.CodeScanning.ListAlertsForRepo` [pkg/github/code_scanning.go:171]().

**Sources:** [pkg/github/code_scanning.go:96-197](), [pkg/github/code_scanning_test.go:123-249]()

---

## Code Quality Toolset

The code quality toolset provides access to GitHub Advanced Security code quality findings.

### Getting Individual Code Quality Findings

The `get_code_quality_finding` tool retrieves details of a specific code quality finding by its finding number.

#### Input Schema

The tool requires `owner`, `repo`, and `findingNumber` [pkg/github/code_quality.go:31-46]().

#### Implementation Details

The handler at [pkg/github/code_quality.go:49-93]() performs these steps:
1. **Parameter Extraction**: Uses `RequiredParam` for strings and `RequiredInt` for the finding number [pkg/github/code_quality.go:50-61]().
2. **API Call**: Invokes `client.CodeScanning.GetFinding(ctx, owner, repo, int64(findingNumber))` [pkg/github/code_quality.go:68]().
3. **Response Handling**: Marshals the resulting `github.CodeScanningFinding` object to JSON [pkg/github/code_quality.go:86-89]().

**Sources:** [pkg/github/code_quality.go:19-94](), [pkg/github/code_quality_test.go:17-121]()

---

## Secret Scanning Toolset

The secret scanning toolset provides access to GitHub Advanced Security secret scanning alerts.

### Getting Individual Secret Scanning Alerts

The `get_secret_scanning_alert` tool retrieves details of a specific secret scanning alert by its alert number.

#### Input Schema

The tool requires `owner`, `repo`, and `alertNumber` [pkg/github/secret_scanning.go:31-46]().

#### Implementation Details

The handler at [pkg/github/secret_scanning.go:49-99]() performs these steps:
1. **Parameter Extraction**: Uses `RequiredParam` for strings and `RequiredInt` for the alert number [pkg/github/secret_scanning.go:50-63]().
2. **API Call**: Invokes `client.SecretScanning.GetAlert(ctx, owner, repo, int64(alertNumber))` [pkg/github/secret_scanning.go:70]().
3. **Response Handling**: Marshals the resulting `github.SecretScanningAlert` object to JSON [pkg/github/secret_scanning.go:88-91]().

**Sources:** [pkg/github/secret_scanning.go:21-101]()

### Listing Secret Scanning Alerts with Filtering

The `list_secret_scanning_alerts` tool retrieves a filtered list of secret scanning alerts for a repository.

#### Input Schema

The tool accepts `owner`, `repo`, and optional filters for `state`, `secret_type`, and `resolution` [pkg/github/secret_scanning.go:107-128]().

#### Implementation Details

The handler at [pkg/github/secret_scanning.go:145-209]() performs these steps:
1. **Parameter Extraction**: Extracts optional parameters using `OptionalParam` [pkg/github/secret_scanning.go:147-166]().
2. **Options Construction**: Builds `github.SecretScanningAlertListOptions` with provided filters [pkg/github/secret_scanning.go:177]().
3. **API Call**: Invokes `client.SecretScanning.ListAlertsForRepo` [pkg/github/secret_scanning.go:177]().

**Sources:** [pkg/github/secret_scanning.go:103-211]()

---

## Common Search Patterns

### Pagination Support

All search tools support pagination through the `WithPagination(schema)` helper [pkg/github/search.go:47](), [pkg/github/search.go:190](). Pagination is extracted using `OptionalPaginationParams(args)` [pkg/github/search.go:74](), which returns a struct with `Page` and `PerPage` fields.

### Error Handling

Search and security tools use consistent error handling:
1. **Parameter Validation Errors**: Return `utils.NewToolResultError(err.Error())` [pkg/github/search.go:64]().
2. **API Call Errors**: Use `ghErrors.NewGitHubAPIErrorResponse(ctx, message, resp, err)` [pkg/github/search.go:97-102]().
3. **Status Code Errors**: Use `ghErrors.NewGitHubAPIStatusErrorResponse(ctx, message, resp, body)` [pkg/github/search.go:110]().

**Sources:** [pkg/github/search.go:62-111](), [pkg/github/code_scanning.go:49-93]()

---

## Testing Infrastructure

### Mock HTTP Client Pattern

Tests use `MockHTTPClientWithHandlers` to simulate GitHub API responses and verify query parameters:

```go
mockedClient := MockHTTPClientWithHandlers(map[string]http.HandlerFunc{
    GetSearchRepositories: expectQueryParams(t, map[string]string{
        "q":        "golang test",
        "page":     "2",
        "per_page": "10",
    }).andThen(
        mockResponse(t, http.StatusOK, mockSearchResult),
    ),
})
```

This pattern ensures that the MCP tool correctly translates its input arguments into the appropriate GitHub REST API request.

**Sources:** [pkg/github/search_test.go:69-79](), [pkg/github/code_scanning_test.go:51-53]()

---

# Page: Actions Toolset

# Actions Toolset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/toolsnaps/toolsnaps.go](internal/toolsnaps/toolsnaps.go)
- [internal/toolsnaps/toolsnaps_test.go](internal/toolsnaps/toolsnaps_test.go)
- [pkg/github/__toolsnaps__/actions_get.snap](pkg/github/__toolsnaps__/actions_get.snap)
- [pkg/github/__toolsnaps__/actions_list.snap](pkg/github/__toolsnaps__/actions_list.snap)
- [pkg/github/__toolsnaps__/actions_run_trigger.snap](pkg/github/__toolsnaps__/actions_run_trigger.snap)
- [pkg/github/__toolsnaps__/create_gist.snap](pkg/github/__toolsnaps__/create_gist.snap)
- [pkg/github/actions.go](pkg/github/actions.go)
- [pkg/github/actions_test.go](pkg/github/actions_test.go)
- [pkg/github/security_advisories_test.go](pkg/github/security_advisories_test.go)
- [pkg/raw/raw.go](pkg/raw/raw.go)
- [pkg/raw/raw_test.go](pkg/raw/raw_test.go)

</details>



This document describes the GitHub Actions toolset, which provides comprehensive control over GitHub Actions workflows, runs, jobs, artifacts, and logs. The toolset supports both individual granular tools and consolidated multi-method tools, controlled by the `FeatureFlagConsolidatedActions` feature flag.

For information about other toolsets, see [GitHub Toolsets](#3). For CI/CD pipeline details, see [CI/CD Pipeline and Docker Build](#4.1).

## Purpose and Scope

The Actions toolset enables MCP clients to:
- List and retrieve workflows, workflow runs, jobs, and artifacts.
- Trigger, rerun, and cancel workflow runs.
- Retrieve and manage workflow logs with optimized memory handling (ring buffer).
- Access workflow run usage/billing information.
- Delete workflow run logs.

All tools require the `repo` OAuth scope and interact exclusively with the GitHub REST API via the `google/go-github` client [pkg/github/actions.go:20]().

## Tool Organization Architecture

The Actions toolset implements a dual-architecture pattern where identical functionality is exposed through either 15 individual tools or 4 consolidated tools. Only one set is active at a time, determined by `FeatureFlagConsolidatedActions`.

```mermaid
graph TB
    subgraph "Feature Flag System"
        FF["FeatureFlagConsolidatedActions"]
    end
    
    subgraph "Individual Tools (e.g.)"
        IW["ListWorkflows()"]
        IWR["ListWorkflowRuns()"]
        IGL["GetJobLogs()"]
    end
    
    subgraph "Consolidated Tools"
        CAL["ActionsList()"]
        CAG["ActionsGet()"]
        CART["ActionsRunTrigger()"]
        CAGL["ActionsGetJobLogs()"]
    end
    
    subgraph "Tool Registration"
        TM["ToolsetMetadataActions"]
        NT["NewTool()"]
        ST["inventory.ServerTool"]
    end
    
    FF -->|"FeatureFlagDisable"| IW
    FF -->|"FeatureFlagEnable"| CAL
    
    IW --> NT
    CAL --> NT
    
    NT -->|"creates"| ST
    TM -->|"associated with"| ST
```

**Sources:** [pkg/github/actions.go:30-46](), [pkg/github/actions.go:1148]()

### Feature Flag Control

| Configuration | Active Tools | Tool Count | Use Case |
|--------------|--------------|------------|----------|
| `FeatureFlagConsolidatedActions` = false | Individual tools | 15 | Legacy compatibility, granular discovery |
| `FeatureFlagConsolidatedActions` = true | Consolidated tools | 4 | Reduced tool count, method-based interface |

**Sources:** [pkg/github/actions.go:30-46](), [pkg/github/actions.go:1148]()

## Individual Tools Reference

### Workflow Discovery Tools

Discovery tools allow for the navigation of the Actions hierarchy from the repository level down to specific runs.

#### actions_list (Consolidated) / list_workflows (Individual)

Lists all workflows in a repository.

**Parameters:**
- `owner` (string, required): Repository owner [pkg/github/actions.go:27]()
- `repo` (string, required): Repository name [pkg/github/actions.go:28]()
- `page` (number, optional): Page number for pagination
- `per_page` (number, optional): Results per page (max 100)

**Implementation:** The handler calls `client.Actions.ListWorkflows(ctx, owner, repo, opts)` [pkg/github/actions.go:106]().

**Sources:** [pkg/github/actions.go:52-122](), [pkg/github/__toolsnaps__/actions_list.snap:1-128]()

#### list_workflow_runs

Lists workflow runs for a specific workflow with advanced filtering.

**Parameters:**
- `owner`, `repo` (string, required)
- `workflow_id` (string, optional): Workflow ID (numeric) or filename (e.g., `ci.yml`). If omitted, lists all runs in the repo [pkg/github/__toolsnaps__/actions_list.snap:39]().
- `workflow_runs_filter` (object, optional): Includes `actor`, `branch`, `event`, and `status` [pkg/github/__toolsnaps__/actions_list.snap:56-117]().

**Sources:** [pkg/github/actions.go:124-277](), [pkg/github/__toolsnaps__/actions_list.snap:56-117]()

### Workflow Run Management Tools

These tools handle lifecycle operations for workflow runs.

#### run_workflow

Triggers a workflow run via the `workflow_dispatch` event.

**Flexible ID Handling:** The server automatically detects if `workflow_id` is a numeric ID or a filename using `strconv.ParseInt()` [pkg/github/actions.go:357-363]().

**Sources:** [pkg/github/actions.go:279-390](), [pkg/github/__toolsnaps__/actions_run_trigger.snap:9-52]()

#### rerun_failed_jobs

Re-runs only the failed jobs in a workflow run. This is a common debugging operation.

**Implementation:** Calls `client.Actions.RerunFailedJobsByID(ctx, owner, repo, runID)` [pkg/github/actions.go:1034]().

**Sources:** [pkg/github/actions.go:983-1057]()

### Job and Log Retrieval

Retrieving logs is a high-bandwidth operation optimized for performance.

#### get_job_logs

Retrieves logs for workflow jobs with two operating modes: single job or aggregated failed jobs.

**Modes:**
1. **Single Job:** Provide `job_id` to get logs for that specific job [pkg/github/actions.go:656]().
2. **Failed Jobs:** Set `failed_only=true` and provide `run_id` to aggregate logs for all jobs with a `failure` conclusion [pkg/github/actions.go:664-668]().

**Log Processing Logic:**

```mermaid
graph TD
    A["get_job_logs invoked"] --> B{"failed_only == true?"}
    B -->|Yes| C["handleFailedJobLogs()"]
    B -->|No| D["handleSingleJobLogs()"]
    
    C --> E["client.Actions.ListWorkflowJobs()"]
    E --> F["Filter for Conclusion == 'failure'"]
    F --> G["Loop: getJobLogData()"]
    
    D --> G
    
    G --> H{"return_content == true?"}
    H -->|Yes| I["downloadLogContent()"]
    H -->|No| J["Return logs_url"]
    
    I --> K["buffer.ProcessResponseAsRingBufferToEnd()"]
```

**Sources:** [pkg/github/actions.go:49-111](), [pkg/github/actions.go:114-126](), [pkg/github/actions.go:129-165]()

## Advanced Features

### Ring Buffer Log Processing

To prevent OOM (Out of Memory) errors when processing massive log files, the server uses a streaming ring buffer.

1. **Sizing:** The buffer size is calculated as `min(tailLines, contentWindowSize)` [pkg/github/actions.go:182]().
2. **Streaming:** The `buffer.ProcessResponseAsRingBufferToEnd` function reads the HTTP response stream without loading the full file into memory [pkg/github/actions.go:184]().
3. **Tail Extraction:** Only the last `N` lines requested are returned to the client [pkg/github/actions.go:184]().

**Sources:** [pkg/github/actions.go:167-200](), [pkg/github/actions.go:182-184]()

### Consolidated Tool Methods

The consolidated tools (`actions_list`, `actions_get`, `actions_run_trigger`) use a `method` parameter to route requests.

| Tool | Methods | Source |
|------|---------|--------|
| `actions_list` | `list_workflows`, `list_workflow_runs`, `list_workflow_jobs`, `list_workflow_run_artifacts` | [pkg/github/__toolsnaps__/actions_list.snap:11-16]() |
| `actions_get` | `get_workflow`, `get_workflow_run`, `get_workflow_job`, `download_workflow_run_artifact`, `get_workflow_run_usage`, `get_workflow_run_logs_url` | [pkg/github/__toolsnaps__/actions_get.snap:11-18]() |
| `actions_run_trigger` | `run_workflow`, `rerun_workflow_run`, `rerun_failed_jobs`, `cancel_workflow_run`, `delete_workflow_run_logs` | [pkg/github/__toolsnaps__/actions_run_trigger.snap:15-21]() |

## Testing Infrastructure

Actions tools are verified using `toolsnaps`, which ensures the JSON schemas exposed to MCP clients remain consistent.

- **Snapshot Testing:** `toolsnaps.Test` compares the current tool definition against stored `.snap` files [pkg/github/actions_test.go:22]().
- **Mocking:** Tests use `MockHTTPClientWithHandlers` to simulate GitHub API responses, such as `GetReposActionsWorkflowsByOwnerByRepo` [pkg/github/actions_test.go:47]().

**Sources:** [pkg/github/actions_test.go:19-31](), [internal/toolsnaps/toolsnaps.go:21-67]()

## API Interaction Summary

The toolset interacts with the following primary GitHub REST endpoints:

| Operation | Endpoint | Client Method |
|-----------|----------|---------------|
| List Workflows | `GET /repos/{owner}/{repo}/actions/workflows` | `ListWorkflows` |
| List Runs | `GET /repos/{owner}/{repo}/actions/runs` | `ListWorkflowRuns` |
| Trigger Run | `POST /repos/{owner}/{repo}/actions/workflows/{id}/dispatches` | `CreateWorkflowDispatchEventByFileName` |
| Get Job Logs | `GET /repos/{owner}/{repo}/actions/jobs/{id}/logs` | `GetWorkflowJobLogs` |

**Sources:** [pkg/github/actions.go:51](), [pkg/github/actions.go:131](), [pkg/github/actions_test.go:47](), [pkg/github/actions_test.go:123]()

---

# Page: Projects Toolset

# Projects Toolset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/github/__toolsnaps__/projects_get.snap](pkg/github/__toolsnaps__/projects_get.snap)
- [pkg/github/__toolsnaps__/projects_list.snap](pkg/github/__toolsnaps__/projects_list.snap)
- [pkg/github/__toolsnaps__/projects_write.snap](pkg/github/__toolsnaps__/projects_write.snap)
- [pkg/github/projects.go](pkg/github/projects.go)
- [pkg/github/projects_batch.go](pkg/github/projects_batch.go)
- [pkg/github/projects_batch_mutation.go](pkg/github/projects_batch_mutation.go)
- [pkg/github/projects_batch_mutation_test.go](pkg/github/projects_batch_mutation_test.go)
- [pkg/github/projects_batch_test.go](pkg/github/projects_batch_test.go)
- [pkg/github/projects_resolver.go](pkg/github/projects_resolver.go)
- [pkg/github/projects_resolver_test.go](pkg/github/projects_resolver_test.go)
- [pkg/github/projects_test.go](pkg/github/projects_test.go)
- [pkg/github/projects_v2_test.go](pkg/github/projects_v2_test.go)
- [pkg/github/toolset_instructions.go](pkg/github/toolset_instructions.go)

</details>



## Purpose and Scope

This document describes the **Projects Toolset**, which provides tools for managing GitHub Projects V2 (project boards). The toolset exposes functionality for listing projects, managing project fields and items, and creating status updates. It uses a dual REST/GraphQL API strategy to leverage the strengths of each API type.

For issue tracking functionality, see [Issues Toolset](#3.2). For pull request management, see [Pull Requests Toolset](#3.3). For general repository operations, see [Repository Toolset](#3.1).

## Overview

The Projects Toolset consolidates GitHub Projects V2 operations into three primary tools, each supporting multiple methods. This design reduces the total tool count while maintaining clear separation between read and write operations.

| Tool | Purpose | Scopes Required | Methods |
|------|---------|----------------|---------|
| `projects_list` | List projects and their resources | `project:read` | 5 list methods |
| `projects_get` | Get individual resource details | `project:read` | 5 get methods |
| `projects_write` | Modify project items and create status updates | `project` | 10 write methods |

The toolset handles projects owned by both users and organizations, with automatic owner type detection to simplify usage.

**Sources:** [pkg/github/projects.go:45-66]()

## Tool Structure and Methods

The Projects Toolset uses a consolidated tool pattern where each tool supports multiple methods specified via a `method` parameter. This reduces tool proliferation while maintaining clear operation boundaries.

### Tool Method Mapping

Title: Project Tool Method Distribution
```mermaid
graph TB
    subgraph "projects_list Tool"
        PL["projects_list"]
        PL_LP["projectsMethodListProjects<br/>List user/org projects"]
        PL_LF["projectsMethodListProjectFields<br/>List field definitions"]
        PL_LI["projectsMethodListProjectItems<br/>List items with field values"]
        PL_LSU["projectsMethodListProjectStatusUpdates<br/>List status updates"]
        PL_LV["projectsMethodListProjectViews<br/>List project views"]
        
        PL --> PL_LP
        PL --> PL_LF
        PL --> PL_LI
        PL --> PL_LSU
        PL --> PL_LV
    end
    
    subgraph "projects_get Tool"
        PG["projects_get"]
        PG_GP["projectsMethodGetProject<br/>Get project details"]
        PG_GF["projectsMethodGetProjectField<br/>Get field details"]
        PG_GI["projectsMethodGetProjectItem<br/>Get item with fields"]
        PG_GSU["projectsMethodGetProjectStatusUpdate<br/>Get status update by ID"]
        PG_GV["projectsMethodGetProjectView<br/>Get project view by ID"]
        
        PG --> PG_GP
        PG --> PG_GF
        PG --> PG_GI
        PG --> PG_GSU
        PG --> PG_GV
    end
    
    subgraph "projects_write Tool"
        PW["projects_write"]
        PW_CP["projectsMethodCreateProject<br/>Create a new project"]
        PW_AI["projectsMethodAddProjectItem<br/>Add issue/PR to project"]
        PW_UI["projectsMethodUpdateProjectItem<br/>Update field values"]
        PW_UIS["projectsMethodUpdateProjectItems<br/>Bulk update field values"]
        PW_DI["projectsMethodDeleteProjectItem<br/>Remove item from project"]
        PW_CSU["projectsMethodCreateProjectStatusUpdate<br/>Create status update"]
        PW_CIV["projectsMethodCreateProjectView<br/>Create project view"]
        PW_UIV["projectsMethodUpdateProjectView<br/>Update project view"]
        PW_DIV["projectsMethodDeleteProjectView<br/>Delete project view"]
        PW_CIF["projectsMethodCreateIterationField<br/>Create iteration field"]
        
        PW --> PW_CP
        PW --> PW_AI
        PW --> PW_UI
        PW --> PW_UIS
        PW --> PW_DI
        PW --> PW_CSU
        PW --> PW_CIV
        PW --> PW_UIV
        PW --> PW_DIV
        PW --> PW_CIF
    end
```

**Sources:** [pkg/github/projects.go:45-66](), [pkg/github/__toolsnaps__/projects_list.snap:34-40](), [pkg/github/__toolsnaps__/projects_get.snap:34-40](), [pkg/github/__toolsnaps__/projects_write.snap:153-165]()

## Dual API Strategy

The Projects Toolset strategically uses both REST and GraphQL APIs based on their strengths. REST APIs are used for standard CRUD operations with pagination, while GraphQL is used for operations requiring node ID resolution and complex nested queries.

### API Entity Mapping

Title: Natural Language to Code Entity Mapping (API Strategy)
```mermaid
graph TD
    subgraph "Natural Language Request"
        Req1["'List status updates'"]
        Req2["'Add issue to project'"]
        Req3["'Update project item'"]
        Req4["'Create a new project'"]
        Req5["'Create an iteration field'"]
    end

    subgraph "Code Entity Space (GraphQL)"
        GQL1["statusUpdatesUserQuery"]
        GQL2["statusUpdatesOrgQuery"]
        GQL3["addProjectV2ItemById (mutation)"]
        GQL4["createProjectV2 (mutation)"]
        GQL5["createProjectV2IterationField (mutation)"]
        GQL6["updateProjectV2ItemFieldValue (mutation)"]
        GQL7["clearProjectV2ItemFieldValue (mutation)"]
    end

    subgraph "Code Entity Space (REST)"
        REST1["ListUserProjects / ListOrganizationProjects"]
        REST2["UpdateUserProjectItem / UpdateOrganizationProjectItem"]
    end

    Req1 --> GQL1
    Req1 --> GQL2
    Req2 --> GQL3
    Req3 --> GQL6
    Req3 --> GQL7
    Req4 --> GQL4
    Req5 --> GQL5
```

**Sources:** [pkg/github/projects.go:102-111](), [pkg/github/projects.go:1065-1120](), [pkg/github/projects.go:1201-1278](), [pkg/github/projects.go:1280-1368]()

### GraphQL-Only Operations

Status updates, item addition, project creation, and iteration field creation require GraphQL because:
1.  **Status Updates**: No REST API equivalent exists for ProjectV2 status updates. The server implements `statusUpdatesUserQuery` and `statusUpdatesOrgQuery` for this purpose [pkg/github/projects.go:102-111]().
2.  **Item Addition**: Requires converting issue/PR numbers to node IDs before adding to project using the `addProjectV2ItemById` mutation [pkg/github/projects.go:1065-1120]().
3.  **Project Creation**: Uses the `createProjectV2` mutation [pkg/github/projects.go:1201-1278]().
4.  **Iteration Field Creation**: Uses the `createProjectV2IterationField` mutation [pkg/github/projects.go:1280-1368]().
5.  **Bulk Item Updates**: The `update_project_items` method leverages GraphQL's aliased mutations to update multiple project items in a single API call, significantly improving efficiency compared to individual REST calls [pkg/github/projects_batch.go:173-179](). This involves dynamically building GraphQL mutation types [pkg/github/projects_batch_mutation.go:121-132]() and executing them [pkg/github/projects_batch_mutation.go:132]().

**Sources:** [pkg/github/projects.go:102-111](), [pkg/github/projects.go:1065-1120](), [pkg/github/projects.go:1201-1278](), [pkg/github/projects.go:1280-1368](), [pkg/github/projects_batch.go:173-179](), [pkg/github/projects_batch_mutation.go:121-132](), [pkg/github/projects_batch_mutation.go:132]()

## Owner Type Detection

Projects can be owned by users or organizations. The toolset implements automatic owner type detection to improve usability when the caller doesn't know the owner type.

### Detection Flow

Title: Owner Type Detection Logic
```mermaid
graph TD
    Input["Input: owner, project_number"]
    
    Input --> OwnerTypeProvided{"owner_type provided?"}
    
    OwnerTypeProvided -->|Yes| UseProvided["Use provided owner_type"]
    OwnerTypeProvided -->|No| Detect["detectOwnerType"]
    
    Detect --> TryUser["client.Projects.GetUserProject"]
    TryUser --> UserSuccess{"HTTP 200?"}
    UserSuccess -->|Yes| ReturnUser["Return 'user'"]
    UserSuccess -->|No| TryOrg["client.Projects.GetOrganizationProject"]
    
    TryOrg --> OrgSuccess{"HTTP 200?"}
    OrgSuccess -->|Yes| ReturnOrg["Return 'org'"]
    OrgSuccess -->|No| Error["Error: ProjectResolveIDFailedError"]
    
    UseProvided --> ExecuteOp["Execute operation"]
    ReturnUser --> ExecuteOp
    ReturnOrg --> ExecuteOp
```

**Sources:** [pkg/github/projects.go:1453-1477](), [pkg/github/projects.go:30-30](), [pkg/github/projects.go:365-371](), [pkg/github/projects.go:520-526]()

## Project Operations

### Listing Projects

The `list_projects` method retrieves projects for a user or organization with optional filtering.

**Parameters:**
- `method`: `"list_projects"`
- `owner`: User or organization login.
- `owner_type` (optional): `"user"` or `"org"`.
- `query` (optional): Filter string (e.g., `"roadmap is:open"`).
- `per_page` (optional): Results per page (max 50).

**Sources:** [pkg/github/projects.go:158-181](), [pkg/github/projects.go:608-733]()

### Project Items Operations

Project items are issues or pull requests added to a project board, with custom field values.

#### Listing Items

The `list_project_items` method is critical for retrieving project content with custom field values.

**Parameters:**
- `method`: `"list_project_items"`
- `owner`, `owner_type`, `project_number`: Project identification.
- `fields` (array, **recommended**): Array of field IDs to include (e.g., `["102589", "985201"]`).
- `query` (optional): Advanced filter using GitHub's project filtering syntax.

**Important:** The `fields` parameter is essential. Without it, only item titles are returned.

**Sources:** [pkg/github/projects.go:182-191](), [pkg/github/projects.go:781-844](), [pkg/github/toolset_instructions.go:40-48]()

#### Adding Items to Project

The `add_project_item` method adds an issue or pull request to a project. This operation requires GraphQL because it must resolve repository issue/PR numbers to global node IDs.

**Process:**
1. Resolve issue/PR number to GraphQL node ID via `resolveIssueNodeID` or `resolvePullRequestNodeID` [pkg/github/projects.go:1405-1427](), [pkg/github/projects.go:1429-1451]().
2. Resolve project number to GraphQL node ID via `resolveProjectNodeID` [pkg/github/projects.go:1453-1477]().
3. Execute `addProjectV2ItemById` mutation with both node IDs [pkg/github/projects.go:1065-1120]().

**Sources:** [pkg/github/projects.go:1065-1120](), [pkg/github/projects.go:1405-1427](), [pkg/github/projects.go:1429-1451](), [pkg/github/projects.go:1453-1477]()

#### Bulk Updating Project Items

The `update_project_items` method allows updating a specific field for multiple project items in a single call. This is more efficient than calling `update_project_item` in a loop.

**Parameters:**
- `method`: `"update_project_items"`
- `owner`, `owner_type`, `project_number`: Project identification.
- `items`: An array of objects, each identifying a project item by `node_id`, `item_id`, or a combination of `item_owner`, `item_repo`, and `issue_number`. The maximum number of items per call is 50 [pkg/github/projects.go:42]().
- `updated_field`: An object specifying the field to update and its new value.

**Implementation Details:**
The `updateProjectItemsBatch` function [pkg/github/projects_batch.go:66-182]() orchestrates the batch update. It performs the following steps:
1.  Parses and validates input items and the `updated_field` specification [pkg/github/projects_batch.go:68-90]().
2.  Resolves the project's GraphQL node ID [pkg/github/projects_batch.go:113-116]().
3.  Resolves the `updated_field` to its GraphQL node ID and data type [pkg/github/projects_batch.go:118-132]().
4.  Resolves project items identified by numeric `item_id` or issue references (`item_owner`, `item_repo`, `issue_number`) to their GraphQL node IDs [pkg/github/projects_batch.go:134-143](). This involves concurrent lookups for issue references [pkg/github/projects_batch.go:143]().
5.  Constructs a list of `resolvedBatchItem` objects, ensuring no duplicate targets [pkg/github/projects_batch.go:145-171]().
6.  Executes the batch writes using `executeBatchWrites` [pkg/github/projects_batch.go:173-179](), which dynamically builds and executes aliased GraphQL mutations [pkg/github/projects_batch_mutation.go:132]().

**Sources:** [pkg/github/__toolsnaps__/projects_write.snap:54-111](), [pkg/github/projects.go:42](), [pkg/github/projects_batch.go:66-182](), [pkg/github/projects_batch.go:68-90](), [pkg/github/projects_batch.go:113-116](), [pkg/github/projects_batch.go:118-132](), [pkg/github/projects_batch.go:134-143](), [pkg/github/projects_batch.go:145-171](), [pkg/github/projects_batch.go:173-179](), [pkg/github/projects_batch_mutation.go:132]()

## Project Status Updates

Status updates are project-level progress reports. All status update operations use GraphQL exclusively.

### GraphQL Type Definitions

The toolset defines custom GraphQL types for status updates:

```go
type statusUpdateNode struct {
	ID         githubv4.ID
	Body       *githubv4.String
	Status     *githubv4.String
	CreatedAt  githubv4.DateTime
	StartDate  *githubv4.String
	TargetDate *githubv4.String
	Creator    struct {
		Login githubv4.String
	}
}
```

**Sources:** [pkg/github/projects.go:71-81]()

### Creating Status Update

**Parameters:**
- `method`: `"create_project_status_update"`
- `status`: One of `INACTIVE`, `ON_TRACK`, `AT_RISK`, `OFF_TRACK`, `COMPLETE`.
- `body`: Markdown body text.
- `start_date` / `target_date`: Date in `YYYY-MM-DD` format.

**Sources:** [pkg/github/projects.go:1130-1199](), [pkg/github/__toolsnaps__/projects_write.snap:11-14]()

## Parameter Handling

The Projects Toolset uses type-safe parameter extraction with specific helpers for project-related types.

| Function | Purpose |
|----------|---------|
| `RequiredBigInt` | Extract required `int64` (for project IDs) |
| `OptionalBigIntArrayParam` | Extract array of `int64` (for field lists) |
| `extractPaginationOptionsFromArgs` | Build pagination options from MCP arguments |

**Sources:** [pkg/github/projects.go:1370-1403](), [pkg/github/projects.go:529-532](), [pkg/github/projects.go:543-546]()

## Error Handling

The toolset defines specific error constants for consistent error reporting:

| Constant | Usage |
|----------|-------|
| `ProjectUpdateFailedError` | "failed to update a project item" |
| `ProjectAddFailedError` | "failed to add a project item" |
| `ProjectStatusUpdateCreateFailedError` | "failed to create project status update" |
| `ProjectResolveIDFailedError` | "failed to resolve project ID" |

**Sources:** [pkg/github/projects.go:28-32]()

---

# Page: Context and Dynamic Toolsets

# Context and Dynamic Toolsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/github/__toolsnaps__/get_me.snap](pkg/github/__toolsnaps__/get_me.snap)
- [pkg/github/context_tools.go](pkg/github/context_tools.go)
- [pkg/github/context_tools_test.go](pkg/github/context_tools_test.go)
- [pkg/github/repository_resource.go](pkg/github/repository_resource.go)
- [pkg/github/repository_resource_test.go](pkg/github/repository_resource_test.go)
- [pkg/github/ui_resources.go](pkg/github/ui_resources.go)
- [pkg/github/ui_resources_test.go](pkg/github/ui_resources_test.go)
- [pkg/github/ui_tools.go](pkg/github/ui_tools.go)
- [pkg/github/ui_tools_test.go](pkg/github/ui_tools_test.go)
- [pkg/github/workflow_prompts.go](pkg/github/workflow_prompts.go)
- [ui/src/apps/get-me/App.tsx](ui/src/apps/get-me/App.tsx)
- [ui/src/apps/issue-write/App.tsx](ui/src/apps/issue-write/App.tsx)
- [ui/src/apps/pr-edit/App.tsx](ui/src/apps/pr-edit/App.tsx)
- [ui/src/apps/pr-write/App.tsx](ui/src/apps/pr-write/App.tsx)
- [ui/src/components/AppProvider.tsx](ui/src/components/AppProvider.tsx)
- [ui/src/components/FeedbackFooter.tsx](ui/src/components/FeedbackFooter.tsx)
- [ui/src/hooks/useMcpApp.ts](ui/src/hooks/useMcpApp.ts)

</details>



This document covers two special-purpose toolsets in the GitHub MCP Server: the **context** toolset and the **dynamic** toolset. The context toolset provides tools for retrieving information about the authenticated user and their team memberships, enabling contextual awareness for other GitHub operations. The dynamic toolset provides runtime toolset management capabilities, allowing clients to discover and enable additional toolsets on-demand.

Additionally, this page documents **Repository Resources** (repo:// URIs), **MCP App UI Resources** (interactive HTML interfaces), and **Workflow Prompts**.

## Overview

The context and dynamic toolsets serve fundamentally different purposes in the MCP Server architecture:

- **Context Toolset**: Provides identity and membership information to help establish the user's GitHub context (who they are, what teams they belong to, who their teammates are).
- **Dynamic Toolset**: Provides meta-level operations for discovering and enabling other toolsets at runtime.
- **Repository Resources**: Exposes GitHub repository contents (files, branches, PR diffs) as standard MCP resources.
- **MCP App UI**: Provides rich, interactive React-based interfaces for tools like `get_me`, `issue_write`, and `pr_write`.

```mermaid
graph TB
    subgraph "Context Toolset"
        GetMe["GetMe<br/>pkg/github/context_tools.go:44"]
        GetTeams["GetTeams<br/>pkg/github/context_tools.go:126"]
        GetTeamMembers["GetTeamMembers<br/>pkg/github/context_tools.go:221"]
    end
    
    subgraph "Dynamic Toolset"
        ListToolsets["ListAvailableToolsets<br/>pkg/github/dynamic_tools.go:116"]
        GetToolsetTools["GetToolsetsTools<br/>pkg/github/dynamic_tools.go:159"]
        EnableToolset["EnableToolset<br/>pkg/github/dynamic_tools.go:61"]
    end
    
    subgraph "GitHub APIs"
        RestAPI["REST API<br/>google/go-github"]
        GraphQLAPI["GraphQL API<br/>shurcooL/githubv4"]
    end
    
    subgraph "Inventory Management"
        Inventory["Inventory<br/>pkg/inventory/inventory.go"]
        MCPServer["mcp.Server<br/>go-sdk/mcp"]
    end
    
    GetMe --> RestAPI
    GetTeams --> RestAPI
    GetTeams --> GraphQLAPI
    GetTeamMembers --> GraphQLAPI
    
    ListToolsets --> Inventory
    GetToolsetTools --> Inventory
    EnableToolset --> Inventory
    EnableToolset --> MCPServer
```

Sources: [pkg/github/context_tools.go:1-250](), [pkg/github/dynamic_tools.go:1-180](), [pkg/github/ui_resources.go:1-90]()

## Context Toolset

The context toolset provides three tools for retrieving user and team information. These tools are marked as read-only operations and are commonly used to establish identity.

### Tool: get_me
Retrieves detailed information about the authenticated GitHub user.
- **Implementation**: `GetMe` in [pkg/github/context_tools.go:44-113]()
- **Returns**: `MinimalUser` with embedded `UserDetails` [pkg/github/context_tools.go:23-42]().
- **UI Integration**: Links to the `GetMeUIResourceURI` ("ui://github-mcp-server/get-me") for MCP App UI rendering [pkg/github/context_tools.go:20]().

### Tool: get_teams
Retrieves teams the user is a member of across accessible organizations.
- **Implementation**: `GetTeams` in [pkg/github/context_tools.go:126-219]()
- **API usage**: Executes a GraphQL query [pkg/github/context_tools.go:178-193]() to fetch nested organization and team data in a single request.

### Tool: get_team_members
Retrieves member usernames for a specific team.
- **Implementation**: `GetTeamMembers` in [pkg/github/context_tools.go:221-283]()
- **Parameters**: `org` and `team_slug`.

Sources: [pkg/github/context_tools.go:44-283]()

## Dynamic Toolset Discovery

Dynamic tools allow the server to start with a minimal toolset and allow the LLM to enable more capabilities as needed.

### Dynamic Toolset Management
- **list_available_toolsets**: Lists all toolsets defined in the `Inventory` and their current enabled status [pkg/github/dynamic_tools.go:116-157]().
- **get_toolset_tools**: Lists specific tools within a toolset to help the LLM decide if it should enable it [pkg/github/dynamic_tools.go:159-204]().
- **enable_toolset**: Transitions a toolset from "available" to "enabled". It calls `st.RegisterFunc(deps.Server, deps.ToolDeps)` for every tool in the set [pkg/github/dynamic_tools.go:61-114]().

### Dynamic Dependency Flow
Dynamic tools use `DynamicToolDependencies` [pkg/github/dynamic_tools.go:18-27]() which wraps the `mcp.Server` and the `Inventory` to allow runtime modification of the server's tool list.

Sources: [pkg/github/dynamic_tools.go:1-204]()

## Repository Resources (repo:// URIs)

The server exposes repository content through URI templates. These allow MCP clients to "read" files or PR contents as resources.

### Resource Templates
The following templates are defined in [pkg/github/repository_resource.go:25-31]():
- `repo://{owner}/{repo}/contents{/path*}`: Default branch content.
- `repo://{owner}/{repo}/refs/heads/{branch}/contents{/path*}`: Specific branch.
- `repo://{owner}/{repo}/sha/{sha}/contents{/path*}`: Specific commit.
- `repo://{owner}/{repo}/refs/tags/{tag}/contents{/path*}`: Specific tag.
- `repo://{owner}/{repo}/refs/pull/{prNumber}/head/contents{/path*}`: PR head content.

### Content Handling
The `RepositoryResourceContentsHandler` [pkg/github/repository_resource.go:112-215]() resolves these URIs. It uses `raw.GetContent` to fetch the data. If the MIME type is text-based, it returns `Text` content; otherwise, it returns `Blob` content [pkg/github/repository_resource.go:197-214]().

Sources: [pkg/github/repository_resource.go:1-215]()

## MCP App UI Resources

The server supports the `io.modelcontextprotocol/ui` capability [pkg/github/ui_capability.go:12](). This allows tools to provide an interactive HTML/React interface instead of or alongside text results.

### UI Registration
UI resources are registered in `RegisterUIResources` [pkg/github/ui_resources.go:16-137](). They serve HTML files built from the `ui/` directory.
- **MIME Type**: `text/html;profile=mcp-app` [pkg/github/ui_capability.go:15]().
- **Assets**: Assets are loaded via `MustGetUIAsset` [pkg/github/ui_resources.go:27]().

### Available UIs
| Resource URI | Tool Association | Description |
|--------------|------------------|-------------|
| `ui://github-mcp-server/get-me` | `get_me` | User profile view with avatar support [pkg/github/ui_resources.go:20]() |
| `ui://github-mcp-server/issue-write` | `issue_write` | Form for creating/updating issues [pkg/github/ui_resources.go:53]() |
| `ui://github-mcp-server/pr-write` | `pull_request_write` | Form for creating PRs [pkg/github/ui_resources.go:87]() |
| `ui://github-mcp-server/pr-edit` | `pull_request_edit` | Form for editing PRs [pkg/github/ui_resources.go:113]() |

### UI Technology Stack
The UI is a React application using GitHub's **Primer** design system [ui/package-lock.json:10-19](). It includes a custom `AppProvider` for theme synchronization [ui/src/components/AppProvider.tsx:10-30](). The `useMcpApp` hook [ui/src/hooks/useMcpApp.ts:46-136]() provides an interface to the MCP App host, handling tool calls, result processing, and host context changes.

Sources: [pkg/github/ui_capability.go:1-35](), [pkg/github/ui_resources.go:1-137](), [ui/src/components/AppProvider.tsx:1-31](), [ui/src/hooks/useMcpApp.ts:1-136]()

## Workflow Prompts

The server provides guided "Prompts" to orchestrate complex multi-step workflows.

### Issue to Fix Workflow
The `issue_to_fix_workflow` prompt [pkg/github/workflow_prompts.go:13-110]() guides the LLM through:
1. Creating a well-structured issue.
2. Assigning it to the Copilot coding agent.
3. Monitoring PR creation.

It generates a sequence of `mcp.PromptMessage` objects that set the persona and goals for the session [pkg/github/workflow_prompts.go:68-104]().

Sources: [pkg/github/workflow_prompts.go:1-110]()

## Implementation Diagrams

### Dynamic Tool Registration Flow
This diagram shows how the `DynamicToolDependencies` bridges the gap between the `Inventory` and the live `mcp.Server`.

```mermaid
sequenceDiagram
    participant LLM as "MCP Client"
    participant ET as "enable_toolset Tool"
    participant Inv as "Inventory (pkg/inventory)"
    participant Srv as "mcp.Server"

    LLM->>ET: CallTool(toolset="actions")
    ET->>Inv: EnableToolset("actions")
    Inv-->>ET: Success
    ET->>Inv: ToolsForToolset("actions")
    Inv-->>ET: []ServerTool
    loop For each ServerTool
        ET->>Srv: RegisterFunc(Server, ToolDeps)
    end
    ET-->>LLM: Result: "Toolset actions enabled"
```

Sources: [pkg/github/dynamic_tools.go:61-114](), [pkg/inventory/inventory.go]()

### Repository Resource Resolution
Mapping URI templates to GitHub API calls.

```mermaid
graph LR
    subgraph "Natural Language Space"
        URI["repo://owner/repo/contents/path"]
    end

    subgraph "Code Entity Space"
        Template["repositoryResourceContentURITemplate<br/>pkg/github/repository_resource.go:26"]
        Handler["RepositoryResourceContentsHandler<br/>pkg/github/repository_resource.go:112"]
        RawClient["raw.GetContent<br/>pkg/raw/raw.go"]
    end

    URI --> Template
    Template --> Handler
    Handler --> RawClient
```

Sources: [pkg/github/repository_resource.go:25-31](), [pkg/github/repository_resource.go:112-140]()

---

# Page: Additional Toolsets

# Additional Toolsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/github/__toolsnaps__/add_comment_to_pending_review.snap](pkg/github/__toolsnaps__/add_comment_to_pending_review.snap)
- [pkg/github/__toolsnaps__/get_discussion_comments.snap](pkg/github/__toolsnaps__/get_discussion_comments.snap)
- [pkg/github/__toolsnaps__/get_label.snap](pkg/github/__toolsnaps__/get_label.snap)
- [pkg/github/__toolsnaps__/label_write.snap](pkg/github/__toolsnaps__/label_write.snap)
- [pkg/github/__toolsnaps__/list_dependabot_alerts.snap](pkg/github/__toolsnaps__/list_dependabot_alerts.snap)
- [pkg/github/__toolsnaps__/list_discussions.snap](pkg/github/__toolsnaps__/list_discussions.snap)
- [pkg/github/__toolsnaps__/list_label.snap](pkg/github/__toolsnaps__/list_label.snap)
- [pkg/github/__toolsnaps__/pull_request_review_write.snap](pkg/github/__toolsnaps__/pull_request_review_write.snap)
- [pkg/github/code_scanning.go](pkg/github/code_scanning.go)
- [pkg/github/code_scanning_test.go](pkg/github/code_scanning_test.go)
- [pkg/github/dependabot.go](pkg/github/dependabot.go)
- [pkg/github/dependabot_test.go](pkg/github/dependabot_test.go)
- [pkg/github/discussions.go](pkg/github/discussions.go)
- [pkg/github/discussions_test.go](pkg/github/discussions_test.go)
- [pkg/github/gists.go](pkg/github/gists.go)
- [pkg/github/gists_test.go](pkg/github/gists_test.go)
- [pkg/github/labels.go](pkg/github/labels.go)
- [pkg/github/labels_test.go](pkg/github/labels_test.go)
- [pkg/github/notifications.go](pkg/github/notifications.go)
- [pkg/github/notifications_test.go](pkg/github/notifications_test.go)
- [pkg/github/secret_scanning.go](pkg/github/secret_scanning.go)
- [pkg/github/secret_scanning_test.go](pkg/github/secret_scanning_test.go)
- [pkg/github/security_advisories.go](pkg/github/security_advisories.go)

</details>



This document covers the smaller, specialized toolsets that provide focused functionality for specific GitHub features. These toolsets are often opt-in (not included in the default toolset) and target specific use cases such as Git operations, discussions, gists, notifications, security scanning, and more.

For information about the core default toolsets (repositories, issues, pull requests), see [Repository Toolset](#3.1), [Issues Toolset](#3.2), and [Pull Requests Toolset](#3.3). For security-focused toolsets like code scanning, see [Search and Code Security Toolsets](#3.4). For the context and dynamic discovery toolsets, see [Context and Dynamic Toolsets](#3.7).

---

## Overview

The GitHub MCP Server provides specialized toolsets beyond the core default toolsets. These toolsets are typically disabled by default and must be explicitly enabled via configuration. Each toolset focuses on a specific GitHub feature area and contains tools that map to specific GitHub API endpoints.

All toolset metadata is defined using `inventory.ToolsetMetadata` structures. The toolsets are registered through the `AllTools` function, which aggregates the tool factory functions.

---

## Toolset Organization

The following diagram shows the organization of specialized toolsets and their primary purposes:

```mermaid
graph TB
    subgraph "Version Control"
        Git["git<br/>Low-level Git Operations"]
        Stargazers["stargazers<br/>Star Management"]
    end
    
    subgraph "Communication"
        Discussions["discussions<br/>Forum Discussions"]
        Notifications["notifications<br/>User Notifications"]
    end
    
    subgraph "Code Sharing"
        Gists["gists<br/>Code Snippets"]
    end
    
    subgraph "Security"
        Dependabot["dependabot<br/>Dependency Alerts"]
        SecretProt["secret_protection<br/>Secret Scanning"]
        SecAdv["security_advisories<br/>Security Advisories"]
    end
    
    subgraph "Organization"
        Orgs["orgs<br/>Organizations"]
        Labels["labels<br/>Label Operations"]
    end
    
    Git -.->|"GetRepositoryTree"| GitTool["get_repository_tree"]
    Discussions -.->|"ListDiscussions"| DiscTool["list_discussions"]
    Gists -.->|"CRUD operations"| GistTool["create_gist<br/>get_gist<br/>list_gists<br/>update_gist"]
    Notifications -.->|"Manage notifications"| NotifTool["list_notifications<br/>manage_notification_subscription"]
    Dependabot -.->|"Alert management"| DepTool["get_dependabot_alert<br/>list_dependabot_alerts"]
    SecretProt -.->|"Secret scanning"| SecTool["get_secret_scanning_alert<br/>list_secret_scanning_alerts"]
    SecAdv -.->|"Advisory lookup"| AdvTool["list_global_security_advisories<br/>list_repository_security_advisories"]
    Labels -.->|"Label CRUD"| LabelTool["get_label<br/>label_write<br/>list_label"]
```

**Sources:** [pkg/github/git.go:42-177](), [pkg/github/discussions.go:126-267](), [pkg/github/gists.go:21-255](), [pkg/github/dependabot.go:20-186](), [pkg/github/labels.go:20-213]()

---

## Code Entity Mapping

This diagram maps the natural language toolset names to their code representations and tool factory functions:

```mermaid
graph LR
    subgraph "Toolset Metadata Constants"
        GitMeta["ToolsetMetadataGit"]
        DiscMeta["ToolsetMetadataDiscussions"]
        GistMeta["ToolsetMetadataGists"]
        NotifMeta["ToolsetMetadataNotifications"]
        DepMeta["ToolsetMetadataDependabot"]
        SecProtMeta["ToolsetMetadataSecretProtection"]
        SecAdvMeta["ToolsetMetadataSecurityAdvisories"]
        LabelMeta["ToolsetLabels"]
    end
    
    subgraph "Tool Factory Functions"
        GitTool["GetRepositoryTree()"]
        DiscTools["ListDiscussions()"]
        GistTools["ListGists()<br/>GetGist()<br/>CreateGist()<br/>UpdateGist()"]
        NotifTools["ListNotifications()<br/>DismissNotification()"]
        DepTools["GetDependabotAlert()<br/>ListDependabotAlerts()"]
        SecProtTools["GetSecretScanningAlert()<br/>ListSecretScanningAlerts()"]
        SecAdvTools["ListGlobalSecurityAdvisories()<br/>ListRepositorySecurityAdvisories()"]
        LabelTools["GetLabelForLabelsToolset()<br/>ListLabels()<br/>LabelWrite()"]
    end
    
    GitMeta --> GitTool
    DiscMeta --> DiscTools
    GistMeta --> GistTools
    NotifMeta --> NotifTools
    DepMeta --> DepTools
    SecProtMeta --> SecProtTools
    SecAdvMeta --> SecAdvTools
    LabelMeta --> LabelTools
```

**Sources:** [pkg/github/git.go:42](), [pkg/github/discussions.go:126](), [pkg/github/gists.go:21](), [pkg/github/dependabot.go:20](), [pkg/github/labels.go:115-122](), [pkg/github/notifications.go:29](), [pkg/github/notifications.go:166]()

---

## Git Toolset

The `git` toolset provides low-level Git API operations for working with repository trees.

### Tools

#### get_repository_tree
Retrieves the Git tree structure for a repository, optionally filtered by path prefix and with recursive expansion [pkg/github/git.go:42-177]().

**Implementation Details:**
- Uses `client.Git.GetTree` to fetch data [pkg/github/git.go:122]().
- Supports `path_filter` to prune the resulting tree entries [pkg/github/git.go:134-141]().
- Returns a `TreeResponse` containing the tree SHA and a slice of `TreeEntryResponse` [pkg/github/git.go:30-39]().

---

## Discussions Toolset

The `discussions` toolset provides tools for managing GitHub Discussions via the GraphQL API.

### Tools

#### list_discussions
Lists discussions in a repository or organization with optional filtering by category and ordering [pkg/github/discussions.go:126-267]().

**Implementation Details:**
- Dynamically selects a GraphQL query struct (e.g., `BasicNoOrder`, `WithCategoryAndOrder`) based on provided parameters [pkg/github/discussions.go:113-124]().
- If `repo` is omitted, it defaults to the `.github` repository to query organization-level discussions [pkg/github/discussions.go:177-179]().
- Supports cursor-based pagination [pkg/github/discussions.go:197-204]().

---

## Gists Toolset

The `gists` toolset provides CRUD operations for GitHub Gists.

### Tools

- **list_gists**: Lists gists for a specific user or the authenticated user [pkg/github/gists.go:21-105]().
- **get_gist**: Retrieves the content of an existing gist by ID [pkg/github/gists.go:108-163]().
- **create_gist**: Creates a new gist with specified filename and content [pkg/github/gists.go:166-255]().
- **update_gist**: Updates an existing gist's content or description [pkg/github/gists.go:258-356]().

**Implementation Details:**
- Uses the REST client's `Gists` service [pkg/github/gists.go:83]().
- Creation and updates require the `gist` OAuth scope [pkg/github/gists.go:200]().

---

## Notifications Toolset

The `notifications` toolset provides tools for managing user notifications.

### Tools

- **list_notifications**: Lists all GitHub notifications for the authenticated user, with options to filter by read status, participation, time, and repository [pkg/github/notifications.go:29-163]().
- **dismiss_notification**: Marks a specific notification as read or done using its thread ID [pkg/github/notifications.go:166-221]().

**Implementation Details:**
- `ListNotifications` uses `client.Activity.ListNotifications` or `client.Activity.ListRepositoryNotifications` based on whether `owner` and `repo` are provided [pkg/github/notifications.go:133-135]().
- `DismissNotification` uses `client.Activity.MarkThreadRead` [pkg/github/notifications.go:209]().
- Both tools require the `notifications` OAuth scope [pkg/github/notifications.go:66](), [pkg/github/notifications.go:193]().

**Sources:** [pkg/github/notifications.go:29-221]()

---

## Dependabot Toolset

The `dependabot` toolset provides tools for retrieving Dependabot security alerts.

### Tools

- **get_dependabot_alert**: Retrieves details of a specific alert by number [pkg/github/dependabot.go:20-95]().
- **list_dependabot_alerts**: Lists alerts for a repository, filterable by `state` and `severity` [pkg/github/dependabot.go:97-186]().

**Implementation Details:**
- Requires the `security_events` scope [pkg/github/dependabot.go:49]().
- Includes specialized error handling in `dependabotErrMsg` to provide hints about missing permissions for 403/404 responses [pkg/github/dependabot.go:191-199]().

---

## Secret Protection Toolset

The `secret_protection` toolset (mapped to `secret_scanning` in the GitHub API) tracks exposed secrets.

### Tools

- **get_secret_scanning_alert**: Retrieves a specific secret scanning alert [pkg/github/secret_scanning.go:21-100]().
- **list_secret_scanning_alerts**: Lists alerts for a repository, filterable by `state`, `resolution`, and `secret_type` [pkg/github/secret_scanning.go:103-210]().

**Implementation Details:**
- Both tools require the `security_events` scope [pkg/github/secret_scanning.go:50](), [pkg/github/secret_scanning.go:149]().
- `GetSecretScanningAlert` uses `client.SecretScanning.GetAlert` [pkg/github/secret_scanning.go:70]().
- `ListSecretScanningAlerts` uses `client.SecretScanning.ListAlertsForRepo` [pkg/github/secret_scanning.go:177]().

**Sources:** [pkg/github/secret_scanning.go:21-210]()

---

## Security Advisories Toolset

The `security_advisories` toolset allows querying global and repository-specific security advisories.

### Tools

- **list_global_security_advisories**: Lists global advisories with extensive filters like `ecosystem`, `severity`, and `cveId` [pkg/github/security_advisories.go:20-209]().
- **list_repository_security_advisories**: Lists advisories specific to a repository [pkg/github/security_advisories.go:211-306]().

**Implementation Details:**
- Maps to the `SecurityAdvisories` service in the Go-GitHub client [pkg/github/security_advisories.go:187]().

---

## Labels Toolset

The `labels` toolset provides operations for managing repository labels.

### Tools

- **get_label**: Retrieves a label by name [pkg/github/labels.go:20-111]().
- **list_label**: Lists all labels in a repository [pkg/github/labels.go:122-210]().
- **label_write**: Handles creation, updates (including renames), and deletion of labels [pkg/github/labels.go:213-353]().

**Implementation Details:**
- Uses GraphQL for reading labels [pkg/github/labels.go:66-75]().
- `LabelWrite` uses the REST API and branches logic based on the `method` parameter (`create`, `update`, `delete`) [pkg/github/labels.go:275-334]().

---

## Summary Table

| Toolset | Key Functions | API Type | Primary Scopes |
|---------|---------------|----------|----------------|
| `git` | `GetRepositoryTree` | REST | `repo` |
| `discussions` | `ListDiscussions` | GraphQL | `repo` |
| `gists` | `CreateGist`, `ListGists` | REST | `gist` |
| `dependabot` | `ListDependabotAlerts` | REST | `security_events` |
| `labels` | `LabelWrite`, `ListLabels` | Mixed | `repo` |
| `notifications` | `ListNotifications`, `DismissNotification` | REST | `notifications` |

**Sources:** [pkg/github/git.go:80](), [pkg/github/discussions.go:165](), [pkg/github/gists.go:200](), [pkg/github/dependabot.go:49](), [pkg/github/labels.go:49](), [pkg/github/notifications.go:66](), [pkg/github/notifications.go:193]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/code-scanning.yml](.github/workflows/code-scanning.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs-check.yml](.github/workflows/docs-check.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/mcp-diff.yml](.github/workflows/mcp-diff.yml)
- [.github/workflows/moderator.yml](.github/workflows/moderator.yml)
- [.github/workflows/registry-releaser.yml](.github/workflows/registry-releaser.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/tool-renaming.md](docs/tool-renaming.md)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [pkg/github/deprecated_tool_aliases.go](pkg/github/deprecated_tool_aliases.go)
- [server.json](server.json)

</details>



This document covers the development, build, and deployment processes for the GitHub MCP Server. It explains the CI/CD pipeline architecture, multi-stage Docker build process, MCP Registry publication workflow, and local development setup. For information about server initialization and configuration, see [Configuration](#1.3). For details about the remote GitHub-hosted deployment, see [Deployment Models](#1.2).

## Overview

The GitHub MCP Server uses a sophisticated build and deployment pipeline that supports multiple distribution channels:

- **Docker images**: Multi-platform (`linux/amd64`, `linux/arm64`) images published to `ghcr.io/github/github-mcp-server`.
- **MCP Registry**: Metadata published to the MCP Registry for client discovery.
- **Local builds**: Direct Go compilation for development.
- **Signed artifacts**: All published images are signed with Sigstore `cosign`.

The build process incorporates a multi-stage Docker build that compiles both the UI (Node.js/Vite) and the server (Go), then packages them into a minimal distroless runtime image.

**Sources:** [Dockerfile:1-48](), [server.json:1-49](), [.github/workflows/docker-publish.yml:1-135]()

## CI/CD Pipeline Architecture

The deployment pipeline consists of two primary GitHub Actions workflows that execute in sequence: `docker-publish.yml` builds and publishes Docker images, while `registry-releaser.yml` publishes metadata to the MCP Registry.

```mermaid
graph TB
    subgraph "Trigger Events"
        TagPush["Git Tag Push<br/>(v*.*.*)"]
        BranchPush["Branch Push<br/>(main, next)"]
        Schedule["Daily Schedule<br/>(0:27 UTC)"]
        Manual["Manual Dispatch<br/>(workflow_dispatch)"]
    end
    
    subgraph "docker-publish.yml Workflow"
        Checkout1["Checkout<br/>actions/checkout@v7"]
        CosignInstall["Install Cosign<br/>sigstore/cosign-installer"]
        BuildxSetup["Setup Docker Buildx<br/>docker/setup-buildx-action"]
        Login["Login to ghcr.io<br/>docker/login-action"]
        Metadata["Extract Metadata<br/>docker/metadata-action"]
        Cache["Setup Go Build Cache<br/>actions/cache@v6"]
        CacheDance["Inject Cache<br/>buildkit-cache-dance"]
        Build["Build Multi-Platform Image<br/>docker/build-push-action"]
        Sign["Sign with Cosign<br/>cosign sign --yes"]
    end
    
    subgraph "registry-releaser.yml Workflow"
        Checkout2["Checkout<br/>actions/checkout@v7"]
        GoSetup["Setup Go<br/>actions/setup-go@v7"]
        FetchTags["Fetch Git Tags<br/>git fetch --tags"]
        WaitDocker["Wait for Docker Image<br/>docker manifest inspect"]
        InstallPublisher["Install MCP Publisher<br/>Clone & Build"]
        UpdateVersion["Update server.json<br/>sed VERSION substitution"]
        Validate["Validate JSON<br/>python3 -m json.tool"]
        OIDCLogin["OIDC Login<br/>mcp-publisher login"]
        Publish["Publish to Registry<br/>mcp-publisher publish"]
    end
    
    subgraph "Artifacts"
        DockerImage["ghcr.io/github/github-mcp-server<br/>Tags: latest, semver, sha, branch"]
        Signature["Cosign Signature<br/>Rekor Transparency Log"]
        RegistryEntry["MCP Registry Entry<br/>io.github.github/github-mcp-server"]
    end
    
    TagPush --> Checkout1
    BranchPush --> Checkout1
    Schedule --> Checkout1
    Manual --> Checkout1
    
    Checkout1 --> CosignInstall
    CosignInstall --> BuildxSetup
    BuildxSetup --> Login
    Login --> Metadata
    Metadata --> Cache
    Cache --> CacheDance
    CacheDance --> Build
    Build --> Sign
    
    Sign --> DockerImage
    Sign --> Signature
    
    TagPush --> Checkout2
    Manual --> Checkout2
    
    Checkout2 --> GoSetup
    GoSetup --> FetchTags
    FetchTags --> WaitDocker
    WaitDocker --> InstallPublisher
    InstallPublisher --> UpdateVersion
    UpdateVersion --> Validate
    Validate --> OIDCLogin
    OIDCLogin --> Publish
    
    Publish --> RegistryEntry
    
    DockerImage -.->|waits for| WaitDocker
```

**Diagram: CI/CD Pipeline Workflow Orchestration**

### Docker Build Workflow

The `docker-publish.yml` workflow [.github/workflows/docker-publish.yml:1-135]() handles the complete Docker image build, push, and signing process:

| Stage | Action | Purpose |
|-------|--------|---------|
| **Checkout** | `actions/checkout@v7` | Retrieve source code |
| **Cosign Installation** | `sigstore/cosign-installer` | Install image signing tool (skipped on PRs) [.github/workflows/docker-publish.yml:47-51]() |
| **Buildx Setup** | `docker/setup-buildx-action` | Enable multi-platform builds [.github/workflows/docker-publish.yml:56-57]() |
| **Registry Login** | `docker/login-action` | Authenticate to `ghcr.io` [.github/workflows/docker-publish.yml:61-67]() |
| **Metadata Extraction** | `docker/metadata-action` | Generate Docker tags and labels [.github/workflows/docker-publish.yml:71-87]() |
| **Cache Setup** | `actions/cache@v6` + `buildkit-cache-dance` | Persist Go build cache across builds [.github/workflows/docker-publish.yml:89-103]() |
| **Build & Push** | `docker/build-push-action` | Build for `linux/amd64` and `linux/arm64` [.github/workflows/docker-publish.yml:107-117]() |
| **Signing** | `cosign sign --yes` | Sign image with ephemeral certificate [.github/workflows/docker-publish.yml:126-134]() |

For details, see [CI/CD Pipeline and Docker Build](#4.1).

**Sources:** [.github/workflows/docker-publish.yml:1-135]()

### MCP Registry Publication Workflow

The `registry-releaser.yml` workflow [.github/workflows/registry-releaser.yml:1-83]() publishes server metadata to the MCP Registry for client-side discovery. It includes a critical synchronization step [.github/workflows/registry-releaser.yml:32-49]() that waits for the Docker image to become available before publishing metadata.

The `server.json` template [server.json:1-49]() uses `${VERSION}` placeholders that are replaced during publication [.github/workflows/registry-releaser.yml:57-68]().

For details, see [CI/CD Pipeline and Docker Build](#4.1).

**Sources:** [.github/workflows/registry-releaser.yml:1-83](), [server.json:1-49]()

## Multi-Stage Docker Build

The Dockerfile [Dockerfile:1-48]() implements a three-stage build process that separates UI compilation, Go compilation, and runtime packaging:

```mermaid
graph TB
    subgraph "Stage 1: ui-build (Node.js)"
        NodeBase["node:26-alpine<br/>Base Image"]
        UIWorkdir["WORKDIR /app"]
        CopyPackage["COPY ui/package*.json<br/>./ui/"]
        NPMInstall["RUN npm ci<br/>Install dependencies"]
        CopyUI["COPY ui/<br/>./ui/"]
        MkdirDist["RUN mkdir -p<br/>pkg/github/ui_dist"]
        ViteBuild["RUN npm run build<br/>Vite compilation"]
    end
    
    subgraph "Stage 2: build (Go)"
        GoBase["golang:1.25.13-alpine<br/>Base Image"]
        BuildWorkdir["WORKDIR /build"]
        ApkGit["RUN apk add git<br/>with cache mount"]
        CopySource["COPY .<br/>Copy all source"]
        CopyUIArtifacts["COPY --from=ui-build<br/>/app/pkg/github/ui_dist/*<br/>./pkg/github/ui_dist/"]
        GoBuild["RUN go build<br/>CGO_ENABLED=0<br/>-ldflags with version info<br/>-o /bin/github-mcp-server"]
    end
    
    subgraph "Stage 3: runtime (Distroless)"
        DistrolessBase["gcr.io/distroless/base-debian12<br/>Minimal runtime"]
        MCPLabel["LABEL io.modelcontextprotocol.server.name"]
        RuntimeWorkdir["WORKDIR /server"]
        CopyBinary["COPY --from=build<br/>/bin/github-mcp-server<br/>."]
        ExposePort["EXPOSE 8082"]
        EntryPoint["ENTRYPOINT ['/server/github-mcp-server']<br/>CMD ['stdio']"]
    end
    
    NodeBase --> UIWorkdir
    UIWorkdir --> CopyPackage
    CopyPackage --> NPMInstall
    NPMInstall --> CopyUI
    CopyUI --> MkdirDist
    MkdirDist --> ViteBuild
    
    GoBase --> BuildWorkdir
    BuildWorkdir --> ApkGit
    ApkGit --> CopySource
    CopySource --> CopyUIArtifacts
    ViteBuild -.->|artifacts| CopyUIArtifacts
    CopyUIArtifacts --> GoBuild
    
    DistrolessBase --> MCPLabel
    MCPLabel --> RuntimeWorkdir
    RuntimeWorkdir --> CopyBinary
    GoBuild -.->|binary| CopyBinary
    CopyBinary --> ExposePort
    ExposePort --> EntryPoint
```

**Diagram: Multi-Stage Docker Build Process**

The final runtime stage [Dockerfile:38-52]() creates a minimal production image using `gcr.io/distroless/base-debian12`. It includes the required MCP server annotation `io.modelcontextprotocol.server.name` [Dockerfile:41]().

**Sources:** [Dockerfile:1-52]()

## Local Development and Testing

The project requires Go and `golangci-lint` for local development [CONTRIBUTING.md:28-33](). Developers should follow the submission process which includes running tests and the linter [CONTRIBUTING.md:35-47]().

### Testing Infrastructure

The server uses a comprehensive testing strategy including unit tests and snapshot testing for tool definitions.
- **Tool Snapshots**: The `UPDATE_TOOLSNAPS=true` environment variable is used to update snapshots of tool definitions [CONTRIBUTING.md:43](). These snapshots (e.g., `pkg/github/__toolsnaps__/get_me.snap`) verify the schema and metadata exposed by tools.
- **Linter**: Scripts like `script/lint` ensure code quality [CONTRIBUTING.md:42]().
- **MCP Server Diff**: The `.github/workflows/mcp-diff.yml` workflow [.github/workflows/mcp-diff.yml:1-140]() automatically runs `mcp-server-diff` to detect changes in the server's exposed capabilities between branches. This includes both `stdio` and `http` transports.

For details, see [Testing Infrastructure](#4.3).

**Sources:** [CONTRIBUTING.md:1-58](), [.github/workflows/mcp-diff.yml:1-140]()

### Tool Management

When modifying existing tools, developers must follow specific procedures to maintain backward compatibility.
- **Renaming**: If a tool is renamed, a deprecation alias must be added to `pkg/github/deprecated_tool_aliases.go` [CONTRIBUTING.md:45](). This ensures that older configurations using the deprecated name continue to function by silently resolving to the new canonical name [docs/tool-renaming.md:6-11](). The `DeprecatedToolAliases` map [docs/tool-renaming.md:16-19]() facilitates this process.

For details, see [Tool Deprecation and Renaming](#4.4).

**Sources:** [CONTRIBUTING.md:45](), [docs/tool-renaming.md:1-74]()

### Local Setup

Developers can run the server locally using the binary or Docker.
- **Binary**: `go build -o github-mcp-server ./cmd/github-mcp-server` [Dockerfile:34-35]().
- **Docker**: Build the image using the provided `Dockerfile` [Dockerfile:1-52]().

For details, see [Local Development Setup](#4.2).

**Sources:** [CONTRIBUTING.md:1-58](), [Dockerfile:1-52]()

---

# Page: CI/CD Pipeline and Docker Build

# CI/CD Pipeline and Docker Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/build-ui/action.yml](.github/actions/build-ui/action.yml)
- [.github/workflows/code-scanning.yml](.github/workflows/code-scanning.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs-check.yml](.github/workflows/docs-check.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mcp-diff.yml](.github/workflows/mcp-diff.yml)
- [.github/workflows/moderator.yml](.github/workflows/moderator.yml)
- [.github/workflows/registry-releaser.yml](.github/workflows/registry-releaser.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [Dockerfile](Dockerfile)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [server.json](server.json)
- [ui/scripts/build.mjs](ui/scripts/build.mjs)

</details>





This document describes the continuous integration and deployment infrastructure for the GitHub MCP Server, including the multi-stage Docker build process, GitHub Actions workflows, image signing, and MCP Registry publication. It covers how source code and assets are compiled, packaged into container images, published to registries, and made discoverable through the MCP ecosystem.

For information about local development setup and manual builds, see [Local Development Setup](). For testing infrastructure, see [Testing Infrastructure]().

---

## Multi-stage Docker Build Architecture

The GitHub MCP Server uses a three-stage Docker build process to compile UI assets, build the Go binary, and produce a minimal runtime image. The build is defined in `Dockerfile` and orchestrates Node.js, Go, and distroless base images.

### Build Stage Flow

```mermaid
graph TB
    subgraph "Stage 1: ui-build"
        NodeBase["node:26-alpine<br/>FROM node:26-alpine"]
        UIPackages["npm ci<br/>ui/package.json"]
        UIBuild["npm run build<br/>Vite compilation"]
        UIArtifacts["pkg/github/ui_dist/<br/>Built JavaScript assets"]
    end
    
    subgraph "Stage 2: build"
        GoBase["golang:1.25.13-alpine<br/>FROM golang:1.25.13-alpine"]
        GitInstall["apk add git<br/>Git for version info"]
        SourceCopy["COPY . .<br/>Source code"]
        UIAssetsOverwrite["COPY --from=ui-build<br/>Overwrite placeholder"]
        GoBuild["go build -ldflags<br/>CGO_ENABLED=0"]
        Binary["/bin/github-mcp-server<br/>Static binary"]
    end
    
    subgraph "Stage 3: Runtime"
        DistrolessBase["gcr.io/distroless/base-debian12<br/>Minimal runtime"]
        BinaryCopy["COPY --from=build<br/>Binary only"]
        MCPLabel["LABEL io.modelcontextprotocol<br/>MCP server annotation"]
        Entrypoint["ENTRYPOINT github-mcp-server<br/>CMD stdio"]
    end
    
    NodeBase --> UIPackages
    UIPackages --> UIBuild
    UIBuild --> UIArtifacts
    
    GoBase --> GitInstall
    GitInstall --> SourceCopy
    SourceCopy --> UIAssetsOverwrite
    UIArtifacts -.->|stage copy| UIAssetsOverwrite
    UIAssetsOverwrite --> GoBuild
    GoBuild --> Binary
    
    DistrolessBase --> BinaryCopy
    Binary -.->|stage copy| BinaryCopy
    BinaryCopy --> MCPLabel
    MCPLabel --> Entrypoint
```

**Sources:** [Dockerfile:1-48]()

### Stage 1: UI Asset Build (`ui-build`)

The first stage compiles the web UI assets using Node.js and Vite. This stage uses the `node:26-alpine` base image and performs npm package installation followed by a production build.

| Step | Operation | Output |
|------|-----------|--------|
| Base Image | `node:26-alpine@sha256:e88a35be...` [Dockerfile:1]() | Alpine Linux with Node.js 26 |
| Dependency Install | `cd ui && npm ci` [Dockerfile:4]() | node_modules directory |
| Build Execution | `npm run build` [Dockerfile:8]() | Compiled assets |
| Output Directory | `pkg/github/ui_dist/` [Dockerfile:7]() | JavaScript bundles, HTML, CSS |

The UI build creates a separate output directory that matches the Go embed target location. This allows the second stage to overwrite the placeholder `ui_dist` directory with actual compiled assets.

**Sources:** [Dockerfile:1-8]()

### Stage 2: Go Binary Build (`build`)

The second stage compiles the Go server binary with embedded version information and build metadata. It uses the `golang:1.25.13-alpine` base image and leverages Docker layer caching for Go modules and build cache.

```mermaid
graph LR
    subgraph "Build Arguments"
        VERSION["VERSION ARG<br/>Default: 'dev'"]
    end
    
    subgraph "Build Process"
        CopySource["COPY . .<br/>Source code"]
        CopyUI["COPY --from=ui-build<br/>UI assets"]
        BuildCmd["go build<br/>CGO_ENABLED=0"]
    end
    
    subgraph "ldflags Injection"
        VersionFlag["-X main.version"]
        CommitFlag["-X main.commit<br/>git rev-parse HEAD"]
        DateFlag["-X main.date<br/>ISO 8601 timestamp"]
        OAuthClientIDFlag["-X github.com/github/github-mcp-server/internal/buildinfo.OAuthClientID"]
        OAuthClientSecretFlag["-X github.com/github/github-mcp-server/internal/buildinfo.OAuthClientSecret"]
        OptFlags["-s -w<br/>Strip symbols"]
    end
    
    subgraph "Cache Mounts"
        ModCache["/go/pkg/mod<br/>Go module cache"]
        BuildCache["/root/.cache/go-build<br/>Build artifact cache"]
    end
    
    subgraph "Secret Mounts"
        OAuthClientIDSecret["oauth_client_id<br/>Build secret"]
        OAuthClientSecretSecret["oauth_client_secret<br/>Build secret"]
    end
    
    VERSION --> BuildCmd
    CopySource --> BuildCmd
    CopyUI --> BuildCmd
    BuildCmd --> VersionFlag
    BuildCmd --> CommitFlag
    BuildCmd --> DateFlag
    BuildCmd --> OAuthClientIDFlag
    BuildCmd --> OAuthClientSecretFlag
    BuildCmd --> OptFlags
    
    ModCache -.->|RUN --mount| BuildCmd
    BuildCache -.->|RUN --mount| BuildCmd
    OAuthClientIDSecret -.->|RUN --mount| BuildCmd
    OAuthClientSecretSecret -.->|RUN --mount| BuildCmd
```

**Sources:** [Dockerfile:10-35]()

The build command from [Dockerfile:34-35]() uses several optimization flags:

- `CGO_ENABLED=0` - Produces a static binary with no C dependencies.
- `-ldflags="-s -w"` - Strips debug symbols to reduce binary size.
- `-X main.version=${VERSION}` - Injects version from build argument.
- `-X main.commit=$(git rev-parse HEAD)` - Injects Git commit hash.
- `-X main.date=$(date -u +%Y-%m-%dT%H:%M:%SZ)` - Injects build timestamp.
- `-X github.com/github/github-mcp-server/internal/buildinfo.OAuthClientID=${OAUTH_CLIENT_ID}` - Injects OAuth Client ID.
- `-X github.com/github/github-mcp-server/internal/buildinfo.OAuthClientSecret=${OAUTH_CLIENT_SECRET}` - Injects OAuth Client Secret.

The build also mounts two cache directories using Docker BuildKit's cache mount feature:
- `/go/pkg/mod` from [Dockerfile:28]() - Persists downloaded Go modules.
- `/root/.cache/go-build` from [Dockerfile:29]() - Persists compiled artifacts.
OAuth credentials are injected as build secrets from [Dockerfile:30-31]() to prevent them from being baked into image history.

**Sources:** [Dockerfile:10-35]()

### Stage 3: Runtime Image

The final stage produces a minimal runtime image using Google's distroless base.

| Component | Source | Purpose |
|-----------|--------|---------|
| Base Image | `gcr.io/distroless/base-debian12@sha256:76b3162a...` [Dockerfile:38]() | Minimal Debian runtime |
| Binary | `COPY --from=build /bin/github-mcp-server .` [Dockerfile:45]() | Server executable |
| MCP Label | `io.modelcontextprotocol.server.name` [Dockerfile:41]() | Registry identification |
| Entrypoint | `["/server/github-mcp-server"]` [Dockerfile:49]() | Binary path |
| Default Command | `["stdio"]` [Dockerfile:51]() | Default transport mode |

The MCP label follows the Model Context Protocol specification for server identification: `io.modelcontextprotocol.server.name="io.github.github/github-mcp-server"`.

**Sources:** [Dockerfile:38-52]()

---

## GitHub Actions Workflows

The project uses several GitHub Actions workflows to orchestrate building, testing, and distributing the server.

### Docker Build and Publish Workflow

The `docker-publish.yml` workflow handles multi-platform image building, signing, and publishing to GitHub Container Registry (GHCR).

```mermaid
graph TB
    subgraph "Trigger Events"
        Schedule["Schedule<br/>Cron: 27 0 * * *"]
        Push["Push<br/>main, next branches"]
        Tag["Tag Push<br/>v*.*.* pattern"]
        PR["Pull Request<br/>main, next branches"]
        Manual["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Build Job Steps"
        Checkout["actions/checkout@v7<br/>Clone repository"]
        Cosign["sigstore/cosign-installer@v4.1.2<br/>Install signing tool"]
        Buildx["docker/setup-buildx-action@v4.2.0<br/>Setup BuildKit"]
        Login["docker/login-action@v4.6.0<br/>Authenticate GHCR"]
        Metadata["docker/metadata-action@v6.2.0<br/>Extract tags/labels"]
        Cache["actions/cache@v6<br/>Go build cache"]
        CacheDance["buildkit-cache-dance@v3.4.0<br/>Inject cache mounts"]
        BuildPush["docker/build-push-action@v7.3.0<br/>Build multi-platform"]
        Sign["cosign sign<br/>Sign image digest"]
    end
    
    Schedule --> Checkout
    Push --> Checkout
    Tag --> Checkout
    PR --> Checkout
    Manual --> Checkout
    
    Checkout --> Cosign
    Cosign --> Buildx
    Buildx --> Login
    Login --> Metadata
    Metadata --> Cache
    Cache --> CacheDance
    CacheDance --> BuildPush
    BuildPush --> Sign
```

**Sources:** [.github/workflows/docker-publish.yml:1-135]()

#### Workflow Triggers

The workflow from [.github/workflows/docker-publish.yml:8-24]() activates on:

| Trigger Type | Pattern | Behavior |
|-------------|---------|----------|
| **Schedule** | `cron: "27 0 * * *"` | Daily builds at 00:27 UTC |
| **Push** | `branches: ["main", "next"]` | Builds and pushes images |
| **Tag** | `tags: ["v*.*.*"]` | Release builds with semantic versions |
| **Pull Request** | `branches: ["main", "next"]` | Build-only validation (no push) |
| **Manual** | `workflow_dispatch` | Allows manual triggering with an optional description |

**Sources:** [.github/workflows/docker-publish.yml:8-24]()

#### Build Optimization with Cache Dance

The workflow employs a caching strategy using `reproducible-containers/buildkit-cache-dance@5422eac04292c961a382e0f584ea0f03ad9da723` from [.github/workflows/docker-publish.yml:95-103]() to persist build artifacts:

| Cache Target | Container Path | Purpose |
|-------------|----------------|---------|
| `go-build-cache/apk` | `/var/cache/apk` | Alpine package cache |
| `go-build-cache/pkg` | `/go/pkg/mod` | Go module downloads |
| `go-build-cache/build` | `/root/.cache/go-build` | Compiled Go artifacts |

**Sources:** [.github/workflows/docker-publish.yml:89-103]()

#### Multi-platform Build and Signing

The `docker/build-push-action@53b7df96c91f9c12dcc8a07bcb9ccacbed38856a` from [.github/workflows/docker-publish.yml:107-120]() builds images for:
- `linux/amd64`
- `linux/arm64`

Images are signed using `cosign` from [.github/workflows/docker-publish.yml:126-134]() via OIDC keyless signing, providing cryptographic proof of provenance.

**Sources:** [.github/workflows/docker-publish.yml:107-134]()

---

## Quality Assurance Workflows

Several workflows ensure code quality and documentation consistency.

### Validation Workflows

| Workflow | Purpose | Key Actions |
|----------|---------|-------------|
| `go.yml` | Unit testing and cross-platform build validation | `go mod tidy -diff`, `script/test`, `go build` [.github/workflows/go.yml:37-44]() |
| `lint.yml` | Static analysis | `golangci/golangci-lint-action@v9` [.github/workflows/lint.yml:23-26]() |
| `license-check.yml` | Dependency license auditing | `script/licenses`, `script/licenses-check` [.github/workflows/license-check.yml:46-57]() |
| `code-scanning.yml` | Security analysis | CodeQL initialization and analysis [.github/workflows/code-scanning.yml:46-97]() |
| `docs-check.yml` | Documentation consistency | `github-mcp-server generate-docs`, `git diff README.md` [.github/workflows/docs-check.yml:31-35]() |
| `mcp-diff.yml` | MCP Interface validation | `SamMorrowDrums/mcp-server-diff@40d992e0a220e5b63378758f9a40d6a8982898d2` with various toolset configurations [.github/workflows/mcp-diff.yml:57-68]() |

**Sources:** [.github/workflows/go.yml:1-44](), [.github/workflows/lint.yml:1-26](), [.github/workflows/license-check.yml:1-116](), [.github/workflows/code-scanning.yml:1-103](), [.github/workflows/docs-check.yml:1-50](), [.github/workflows/mcp-diff.yml:1-140]()

---

## MCP Registry Publication

The `registry-releaser.yml` workflow publishes server metadata to the Model Context Protocol Registry.

### Publication Process

```mermaid
graph TB
    subgraph "Preparation"
        WaitDocker["Wait for Docker image<br/>docker manifest inspect"]
        InstallPub["Install MCP Publisher<br/>clone registry & build"]
    end
    
    subgraph "Configuration"
        UpdateJSON["Update server.json<br/>Substitute VERSION"]
        ValidateJSON["Validate JSON<br/>python3 -m json.tool"]
    end
    
    subgraph "Publication"
        OIDCLogin["Login OIDC<br/>mcp-publisher login github-oidc"]
        Publish["Publish<br/>mcp-publisher publish"]
    end
    
    WaitDocker --> InstallPub
    InstallPub --> UpdateJSON
    UpdateJSON --> ValidateJSON
    ValidateJSON --> OIDCLogin
    OIDCLogin --> Publish
```

**Sources:** [.github/workflows/registry-releaser.yml:1-83]()

The workflow includes a wait loop from [.github/workflows/registry-releaser.yml:32-49]() that checks `docker manifest inspect` for up to 5 minutes to ensure the container image is available in GHCR before publishing the registry entry.

**Sources:** [.github/workflows/registry-releaser.yml:32-49]()

### Registry Metadata (`server.json`)

The `server.json` file defines how the server is identified and deployed:

- **OCI Package**: References `ghcr.io/github/github-mcp-server:${VERSION}` with `stdio` transport [server.json:11-35]().
- **Remote Endpoint**: Defines a `streamable-http` remote at `https://api.githubcopilot.com/mcp/` [server.json:48-60]().
- **Runtime Arguments**: Specifies the requirement for `GITHUB_PERSONAL_ACCESS_TOKEN` as a secret [server.json:35-46]().

**Sources:** [server.json:1-61]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.golangci.yml](.golangci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [cmd/mcpcurl/README.md](cmd/mcpcurl/README.md)
- [cmd/mcpcurl/main.go](cmd/mcpcurl/main.go)
- [cmd/mcpcurl/main_test.go](cmd/mcpcurl/main_test.go)
- [docs/installation-guides/README.md](docs/installation-guides/README.md)
- [docs/installation-guides/install-claude.md](docs/installation-guides/install-claude.md)
- [docs/installation-guides/install-xcode.md](docs/installation-guides/install-xcode.md)
- [docs/tool-renaming.md](docs/tool-renaming.md)
- [pkg/github/deprecated_tool_aliases.go](pkg/github/deprecated_tool_aliases.go)
- [pkg/github/tools.go](pkg/github/tools.go)
- [pkg/translations/translations.go](pkg/translations/translations.go)
- [script/lint](script/lint)
- [script/test](script/test)

</details>



This document guides developers through setting up a local development environment for the GitHub MCP Server, building from source, running the server locally, and using development tools. For information about the CI/CD pipeline and container builds, see [CI/CD Pipeline and Docker Build](). For testing patterns and infrastructure, see [Testing Infrastructure]().

---

## Prerequisites

### Required Software

The GitHub MCP Server requires the following software to be installed:

| Software | Version | Purpose |
|----------|---------|---------|
| Go | 1.24.0+ | Language runtime and build toolchain |
| Docker | Recent | Required for E2E tests and containerized execution |
| golangci-lint | v2 | Code quality and linting |
| GitHub PAT | Classic or fine-grained | Authentication for local testing and E2E tests |

### Go Installation Verification

The Go version requirement is specified in `go.mod`:

```bash
go version  # Should output go1.24.0 or higher
```

Sources: [CONTRIBUTING.md:25-30]()

---

## Repository Structure

The codebase follows a standard Go project layout, separating the main server entry point from the testing utility `mcpcurl`.

```mermaid
graph TB
    subgraph "Repository Root"
        subgraph "cmd/"
            ServerMain["github-mcp-server/<br/>Main MCP server entry point"]
            MCPCurl["mcpcurl/<br/>Dynamic CLI testing utility"]
        end
        
        subgraph "pkg/"
            GithubPkg["github/<br/>GitHub API MCP tools implementation"]
            ToolsetPkg["toolsets/<br/>Toolset configuration & management"]
            TransPkg["translations/<br/>i18n translation support"]
            ErrorPkg["errors/<br/>Error handling utilities"]
        end
        
        subgraph "internal/"
            GHMCP["ghmcp/<br/>GitHub MCP server core logic"]
            Toolsnaps["toolsnaps/<br/>Toolschema validation system"]
        end

        subgraph "e2e/"
            E2ETests["e2e_test.go<br/>End-to-end integration tests"]
        end
        
        Scripts["script/<br/>Build and maintenance scripts"]
    end
    
    ServerMain --> GHMCP
    GHMCP --> GithubPkg
    GithubPkg --> ToolsetPkg
    MCPCurl -.->|Tests| ServerMain
```

**Diagram: Repository directory structure and key package relationships**

Sources: [cmd/mcpcurl/README.md:1-15]()

---

## Building from Source

### Basic Build

The server and the `mcpcurl` utility can be built as standalone Go binaries:

```bash
# Build the server binary
go build -o github-mcp-server ./cmd/github-mcp-server

# Build the mcpcurl utility
cd cmd/mcpcurl
go build -o mcpcurl
```

### Scripted Maintenance

The repository provides several scripts in the `script/` directory to automate common development tasks:

| Script | Purpose |
|--------|---------|
| `script/lint` | Runs `gofmt -s -w .` and `golangci-lint` |
| `script/test` | Runs the full test suite with `-race` |
| `script/generate-docs` | Updates README.md and tool documentation |
| `script/licenses` | Updates third-party license files |

Sources: [script/lint:1-15](), [CONTRIBUTING.md:39-41]()

---

## Running Locally

### stdio Transport (Local Development)

The server communicates via the MCP protocol over standard I/O. You can run it directly from the terminal or via Docker.

```bash
# Set GitHub PAT
export GITHUB_PERSONAL_ACCESS_TOKEN="ghp_your_token_here"

# Run the server binary
./github-mcp-server stdio
```

### Configuration via Environment Variables

The server uses environment variables for configuration, which are also used by the E2E tests and Docker setup:

| Variable | Description |
|----------|-------------|
| `GITHUB_PERSONAL_ACCESS_TOKEN` | Required for GitHub API authentication |
| `GITHUB_HOST` | Custom GitHub Enterprise host (optional) |
| `GITHUB_TOOLSETS` | Comma-separated list of toolsets to enable (default: "all") |

Sources: [cmd/mcpcurl/README.md:54-57]()

---

## Development Tools: mcpcurl

`mcpcurl` is a specialized CLI tool that dynamically builds commands based on schemas retrieved from the MCP server. It is the recommended way to test tool implementations locally without a full AI agent.

### Using mcpcurl

`mcpcurl` requires the `--stdio-server-cmd` flag to know how to spawn the MCP server.

```bash
# List available tools
./mcpcurl --stdio-server-cmd "./github-mcp-server stdio" tools --help

# Call a specific tool (e.g., get_issue)
./mcpcurl --stdio-server-cmd "./github-mcp-server stdio" tools get_issue \
  --owner golang --repo go --issue_number 1
```

### Implementation Logic

`mcpcurl` uses the `tools/list` MCP method to discover capabilities and `tools/call` to execute them.

```mermaid
sequenceDiagram
    participant CLI as mcpcurl
    participant Server as github-mcp-server
    
    CLI->>Server: JSON-RPC: "tools/list"
    Server-->>CLI: Returns JSON Schema of all tools
    CLI->>CLI: Dynamically builds Cobra commands/flags
    Note over CLI: User executes: tools get_issue --owner...
    CLI->>Server: JSON-RPC: "tools/call" { name: "get_issue", arguments: {...} }
    Server-->>CLI: Returns tool output (text/json)
    CLI->>CLI: Pretty-prints result to stdout
```

**Diagram: mcpcurl dynamic command generation and execution flow**

Sources: [cmd/mcpcurl/main.go:119-145](), [cmd/mcpcurl/main.go:205-230](), [cmd/mcpcurl/README.md:134-150]()

---

## Local Testing Setup

### Unit and Snapshot Testing

The project uses "Toolsnaps" to ensure tool schemas do not change unexpectedly. These are JSON snapshots stored in `pkg/github/__toolsnaps__/`.

```bash
# Update snapshots after modifying tool definitions
UPDATE_TOOLSNAPS=true go test ./...
```

Sources: [CONTRIBUTING.md:40]()

### End-to-End (E2E) Testing

E2E tests verify the "black box" behavior by building the Docker image and running requests against the live GitHub API.

```bash
# Run E2E tests (requires token)
GITHUB_MCP_SERVER_E2E_TOKEN=<token> go test -v --tags e2e ./e2e
```

**E2E Test Configuration:**
- **Docker Mode:** By default, E2E tests build a local image tagged `github/e2e-github-mcp-server` and run it using `docker run -i`.
- **Debug Mode:** Setting `GITHUB_MCP_SERVER_E2E_DEBUG=true` runs the server in-process, allowing for breakpoints.

```mermaid
graph LR
    subgraph "E2E Test Environment"
        E2E_Runner["e2e/e2e_test.go"]
        subgraph "Transport"
            CmdTrans["mcp.CommandTransport"]
            DockerCmd["docker run -i ..."]
        end
        Server["github-mcp-server<br/>(Inside Container)"]
        LiveAPI["GitHub API"]
    end

    E2E_Runner --> CmdTrans
    CmdTrans --> DockerCmd
    DockerCmd --> Server
    Server --> LiveAPI
```

**Diagram: E2E test execution flow using Docker transport**

Sources: [docs/installation-guides/README.md:24-42]()

---

## Internationalization and Configuration

The server supports a translation/override system for tool descriptions and other strings using `viper`.

### github-mcp-server-config.json

Developers can provide a `github-mcp-server-config.json` file in the root directory to override default strings or provide translations.

```go
// Implementation in translations package
func TranslationHelper() (TranslationHelperFunc, func()) {
    v := viper.New()
    v.SetConfigName("github-mcp-server-config")
    v.AddConfigPath(".")
    // ...
}
```

Sources: [pkg/translations/translations.go:19-33](), [pkg/translations/translations.go:59-79]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [internal/githubv4mock/githubv4mock.go](internal/githubv4mock/githubv4mock.go)
- [internal/githubv4mock/local_round_tripper.go](internal/githubv4mock/local_round_tripper.go)
- [internal/githubv4mock/objects_are_equal_values.go](internal/githubv4mock/objects_are_equal_values.go)
- [internal/githubv4mock/objects_are_equal_values_test.go](internal/githubv4mock/objects_are_equal_values_test.go)
- [internal/githubv4mock/query.go](internal/githubv4mock/query.go)
- [internal/toolsnaps/toolsnaps.go](internal/toolsnaps/toolsnaps.go)
- [internal/toolsnaps/toolsnaps_test.go](internal/toolsnaps/toolsnaps_test.go)
- [pkg/github/__toolsnaps__/actions_get.snap](pkg/github/__toolsnaps__/actions_get.snap)
- [pkg/github/__toolsnaps__/actions_list.snap](pkg/github/__toolsnaps__/actions_list.snap)
- [pkg/github/__toolsnaps__/actions_run_trigger.snap](pkg/github/__toolsnaps__/actions_run_trigger.snap)
- [pkg/github/__toolsnaps__/create_gist.snap](pkg/github/__toolsnaps__/create_gist.snap)
- [pkg/github/tools_static_validation_test.go](pkg/github/tools_static_validation_test.go)
- [pkg/toolvalidation/readonlyhint.go](pkg/toolvalidation/readonlyhint.go)
- [pkg/toolvalidation/readonlyhint_test.go](pkg/toolvalidation/readonlyhint_test.go)

</details>



## Purpose and Scope

This document describes the testing infrastructure used throughout the GitHub MCP Server codebase. The testing framework provides comprehensive HTTP mocking capabilities for GitHub API interactions, tool schema snapshotting, and end-to-end verification. The infrastructure ensures that tool definitions remain stable and that the server handles GitHub API responses correctly across REST and GraphQL interfaces.

---

## HTTP Mocking Architecture

The testing infrastructure centers around a custom HTTP mocking system that intercepts GitHub API calls and returns predetermined responses without making actual network requests.

### MockRoundTripper

The `MockRoundTripper` struct implements `http.RoundTripper` and provides the foundation for HTTP mocking by matching incoming requests against registered patterns.

```mermaid
graph TB
    subgraph "Code Entity Space"
        MockRT["MockRoundTripper (pkg/github/helper_test.go)"]
        HandlerMap["handlers map[string]http.HandlerFunc"]
        MatchFn["matchPattern(req)"]
        ExtractFn["extractParams(req, pattern)"]
    end

    subgraph "Natural Language Space"
        Request["Incoming HTTP Request"]
        Pattern["API Endpoint Pattern (e.g., 'GET /repos/{owner}/{repo}')"]
        Handler["Mock Response Logic"]
        Response["HTTP Response (JSON/Status)"]
    end

    Request --> MockRT
    MockRT --> MatchFn
    MatchFn --> HandlerMap
    HandlerMap --> Pattern
    MatchFn --> ExtractFn
    ExtractFn --> Handler
    Handler --> Response
```

**Core Mocking Components**

| Component | File Pointer | Description |
|-----------|--------------|-------------|
| `MockRoundTripper` | [pkg/github/helper_test.go:275-280]() | Implements `RoundTrip` to route requests to handlers based on URL patterns. |
| `MockHTTPClientWithHandlers` | [pkg/github/helper_test.go:344-349]() | Factory function that returns an `*http.Client` configured with the mock transport. |
| `mockResponse` | [pkg/github/helper_test.go:260-273]() | Helper to create a standard handler that returns a specific status code and JSON body. |

Sources: [pkg/github/helper_test.go:260-349]()

---

## Endpoint Pattern Constants

The testing infrastructure defines over 100 endpoint pattern constants that represent GitHub API endpoints. These constants serve as keys in the handler map and enable type-safe endpoint references in tests.

| Constant | Pattern | Purpose |
|----------|---------|---------|
| `GetUser` | `GET /user` | [pkg/github/helper_test.go:23-23]() |
| `GetReposByOwnerByRepo` | `GET /repos/{owner}/{repo}` | [pkg/github/helper_test.go:31-31]() |
| `GetReposIssuesByOwnerByRepoByIssueNumber` | `GET /repos/{owner}/{repo}/issues/{issue_number}` | [pkg/github/helper_test.go:57-57]() |
| `PostReposGitTreesByOwnerByRepo` | `POST /repos/{owner}/{repo}/git/trees` | [pkg/github/helper_test.go:51-51]() |
| `GetReposPullsByOwnerByRepoByPullNumber` | `GET /repos/{owner}/{repo}/pulls/{pull_number}` | [pkg/github/helper_test.go:69-69]() |

The patterns support parameter extraction via braces `{}` and regex matching for complex paths like git references `{ref:.*}` [pkg/github/helper_test.go:45-45]().

Sources: [pkg/github/helper_test.go:20-172]()

---

## toolsnaps: Snapshot Testing

The `toolsnaps` package provides utilities for ensuring tool JSON schemas do not change unexpectedly. This is critical for maintaining compatibility with MCP clients that rely on stable tool definitions.

### Snapshot Workflow

```mermaid
sequenceDiagram
    participant Test as Unit Test
    participant TS as toolsnaps.Test (internal/toolsnaps/toolsnaps.go)
    participant FS as File System (__toolsnaps__/*.snap)

    Test->>TS: Test(toolName, toolStruct)
    TS->>TS: Marshal tool to JSON
    TS->>TS: sortJSONKeys() for consistency
    
    alt UPDATE_TOOLSNAPS == "true"
        TS->>FS: writeSnap()
    else Snapshot Exists
        FS->>TS: Read snapJSON
        TS->>TS: jd.Diff(toolJSON, snapJSON)
        alt Diff found
            TS-->>Test: Return Error with Diff
        else No Diff
            TS-->>Test: Success
        end
    else Snapshot Missing
        alt GITHUB_ACTIONS == "true" (CI)
            TS-->>Test: Error (Snapshot must be committed)
        else Local
            TS->>FS: writeSnap() (Auto-create)
        end
    end
```

**Key Implementation Details**
- **JSON Sorting**: The `sortJSONKeys` function recursively sorts object keys alphabetically using Go's JSON encoder to ensure consistent snapshots regardless of struct field order [internal/toolsnaps/toolsnaps.go:94-101]().
- **Diffing**: Uses the `jd` library to perform semantic JSON diffing, allowing arrays to be compared without order sensitivity using `jd.SET` [internal/toolsnaps/toolsnaps.go:48-64]().
- **CI Enforcement**: If `GITHUB_ACTIONS` is set, missing snapshots trigger a failure to ensure developers commit snapshots alongside code changes [internal/toolsnaps/toolsnaps.go:40-42]().

Sources: [internal/toolsnaps/toolsnaps.go:1-101](), [docs/testing.md:22-30]()

---

## GraphQL and Specialized Mocking

### GraphQL Mocking
For tools using the v4 API, `githubv4mock` is used to match queries against expected structures and variables.

- **QueryMatcher**: Matches GraphQL queries based on the provided struct template and variable map [internal/githubv4mock/githubv4mock.go:1-30]().
- **DataResponse**: Helper to generate valid GraphQL response payloads [internal/githubv4mock/githubv4mock.go:40-50]().
- **`objectsAreEqualValues`**: A modified version of `testify`'s `objectsAreEqual` that handles typed nils correctly, even if their types differ [internal/githubv4mock/objects_are_equal_values.go:36-78](). This is crucial for comparing GraphQL query variables where nil values might have different underlying types.
- **`constructQuery` / `constructMutation`**: Functions to build minified GraphQL query/mutation strings from Go structs and variables, used internally by the mock to compare against incoming requests [internal/githubv4mock/query.go:39-53]().

### RepoAccessCache Mocking
Specialized mocks are used to test security features like Lockdown Mode. The `repoAccessMockTransport` allows tests to simulate repository privacy settings and user permissions [pkg/github/issues_test.go:25-120]().

Sources: [internal/githubv4mock/githubv4mock.go:1-50](), [pkg/github/issues_test.go:25-120](), [internal/githubv4mock/objects_are_equal_values.go:36-78](), [internal/githubv4mock/query.go:39-53]()

---

## Static Analysis for Tool Validation

The `pkg/toolvalidation` package provides static analysis tools to enforce critical properties of `mcp.Tool` registrations at compile time, preventing common errors that runtime checks might miss.

### ReadOnlyHint Validation

The `ScanReadOnlyHint` function performs an Abstract Syntax Tree (AST) scan of Go source files to ensure that every `mcp.Tool` composite literal explicitly sets the `Annotations.ReadOnlyHint` field [pkg/toolvalidation/readonlyhint.go:59-95]().

```mermaid
graph TD
    A[Go Source File] --> B{AST Parser (go/parser)}
    B --> C{Filter: Non-test files, MCP imports}
    C --> D[Iterate AST Nodes]
    D --> E{Is Node an "mcp.Tool" Composite Literal?}
    E -- Yes --> F{Check "Annotations" field}
    F -- Missing --> G[Violation: Missing Annotations]
    F -- Not Literal --> H[Violation: Annotations not a literal]
    F -- Literal --> I{Check "ReadOnlyHint" field in Annotations}
    I -- Missing --> J[Violation: ReadOnlyHint not explicitly set]
    I -- Set --> K[No Violation]
    E -- No --> D
    G & H & J --> L[Collect Violations]
    L --> M[Report Violations (toolvalidation.FormatReadOnlyHintViolations)]
```

**Purpose**: Go's runtime cannot distinguish an unset boolean field from one explicitly set to `false`. This static check prevents `ReadOnlyHint` from silently defaulting to `false`, which could lead to downstream agents incorrectly prompting for human approval on safe read operations [pkg/toolvalidation/readonlyhint.go:49-53]().

**Usage**: This check is integrated into the `pkg/github` test suite via `TestAllToolRegistrationsExplicitlySetReadOnlyHint` [pkg/github/tools_static_validation_test.go:27-36]().

Sources: [pkg/toolvalidation/readonlyhint.go:1-17](), [pkg/toolvalidation/readonlyhint.go:59-95](), [pkg/github/tools_static_validation_test.go:11-36]()

---

## End-to-End (e2e) Infrastructure

The E2E suite provides "black box" verification by running the server in a real container and interacting with the live GitHub API.

### E2E Test Components

| Component | Role | File Pointer |
|-----------|------|--------------|
| `ensureDockerImageBuilt` | Builds the local Dockerfile into an image for testing. | [e2e/e2e_test.go:113-127]() |
| `setupMCPClient` | Initializes an MCP client using `CommandTransport` to talk to the Docker container. | [e2e/e2e_test.go:146-214]() |
| `waitForRateLimit` | Checks GitHub API rate limits before execution to prevent flaky failures. | [e2e/e2e_test.go:84-110]() |
| `GITHUB_MCP_SERVER_E2E_DEBUG` | Flag to run the server in-process for debugging instead of Docker. | [e2e/e2e_test.go:215-223]() |

### E2E Execution Flow
1. **Build**: The suite builds the `github/e2e-github-mcp-server` image [e2e/e2e_test.go:116-116]().
2. **Transport**: Uses `mcp.CommandTransport` to execute `docker run` with the `GITHUB_PERSONAL_ACCESS_TOKEN` environment variable [e2e/e2e_test.go:172-207]().
3. **Session**: Connects an MCP `ClientSession` to the container's stdio [e2e/e2e_test.go:213-214]().

Sources: [e2e/e2e_test.go:1-223](), [e2e/README.md:1-20]()

---

## Test Helpers and Assertions

The codebase uses `testify` for standard assertions and provides custom helpers for MCP-specific results.

| Helper | Purpose | File Pointer |
|--------|---------|--------------|
| `getTextResult` | Extracts `mcp.TextContent` from a tool result. | [pkg/github/helper_test.go:380-394]() |
| `getErrorResult` | Verifies and extracts error text from a result. | [pkg/github/helper_test.go:411-426]() |
| `expectRequestBody` | Chained helper to validate JSON bodies in mock handlers. | [pkg/github/helper_test.go:216-230]() |
| `createMCPRequest` | Utility to build `mcp.CallToolRequest` from a map. | [pkg/github/helper_test.go:463-468]() |

Sources: [pkg/github/helper_test.go:380-468](), [docs/testing.md:7-17]()

---

# Page: Tool Deprecation and Renaming

# Tool Deprecation and Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/tool-renaming.md](docs/tool-renaming.md)
- [pkg/github/__toolsnaps__/search_issues.snap](pkg/github/__toolsnaps__/search_issues.snap)
- [pkg/github/__toolsnaps__/search_pull_requests.snap](pkg/github/__toolsnaps__/search_pull_requests.snap)
- [pkg/github/deprecated_tool_aliases.go](pkg/github/deprecated_tool_aliases.go)
- [pkg/github/inventory.go](pkg/github/inventory.go)
- [pkg/github/search_semantic_test.go](pkg/github/search_semantic_test.go)
- [pkg/github/search_utils.go](pkg/github/search_utils.go)

</details>



## Purpose and Scope

This document explains the tool deprecation and renaming system that maintains backward compatibility when tools are renamed. The system uses the `DeprecatedToolAliases` map to silently resolve old tool names to their new canonical names, preventing breaking changes for users who have hard-coded tool references in their configurations.

For information about tool organization and registration, see **2.2. Toolsets and Tool Organization**. For configuration options that use tool names, see **1.3. Configuration**.

Sources: [docs/tool-renaming.md:1-11]()

---

## Problem and Solution

When tools are renamed in the GitHub MCP Server, users who reference the old tool name in their configuration face breaking changes:
- **Local deployments**: Users specify tools via `--tools` CLI flag or `GITHUB_TOOLS` environment variable.
- **Remote deployments**: Users specify tools via `X-MCP-Tools` HTTP header.
- **MCP configurations**: Client applications may store tool names in their MCP configuration files.

Without a deprecation system, renaming a tool from `get_issue` to `issue_read` would cause errors for any user configuration that references `get_issue` [docs/tool-renaming.md:7-10]().

The `DeprecatedToolAliases` map provides a simple, maintainable solution: it maps old tool names to their new canonical names, allowing the server to silently resolve deprecated names during tool inventory construction [pkg/github/deprecated_tool_aliases.go:4-6]().

Sources: [docs/tool-renaming.md:1-10](), [pkg/github/deprecated_tool_aliases.go:1-12]()

---

## The DeprecatedToolAliases Map

The deprecation system is implemented as a single global map in `pkg/github/deprecated_tool_aliases.go` [pkg/github/deprecated_tool_aliases.go:12]().

### Current Structure

The map contains entries for two major tool consolidation efforts (Actions and Projects):

| Category | Old Tools | New Consolidated Tool |
|----------|-----------|----------------------|
| **Actions List Operations** | `list_workflows`, `list_workflow_runs`, `list_workflow_jobs`, `list_workflow_run_artifacts` | `actions_list` |
| **Actions Get Operations** | `get_workflow`, `get_workflow_run`, `get_workflow_job`, `get_workflow_run_usage`, `get_workflow_run_logs`, `get_workflow_job_logs`, `download_workflow_run_artifact` | `actions_get` |
| **Actions Trigger Operations** | `run_workflow`, `rerun_workflow_run`, `rerun_failed_jobs`, `cancel_workflow_run`, `delete_workflow_run_logs` | `actions_run_trigger` |
| **Projects List Operations** | `list_projects`, `list_project_fields`, `list_project_items` | `projects_list` |
| **Projects Get Operations** | `get_project`, `get_project_field`, `get_project_item` | `projects_get` |
| **Projects Write Operations** | `add_project_item`, `update_project_item`, `delete_project_item` | `projects_write` |

The map currently contains **23 deprecation aliases** [pkg/github/deprecated_tool_aliases.go:12-42]().

Sources: [pkg/github/deprecated_tool_aliases.go:12-42](), [docs/tool-renaming.md:44-74]()

---

## Deprecation Resolution Flow

The following diagram shows how deprecated tool names are resolved during server initialization and inventory construction.

### Diagram: Deprecation Resolution Pipeline

```mermaid
graph TB
    subgraph "ConfigurationSources"
        CLITools["--tools flag<br/>Comma-separated tool names"]
        EnvTools["GITHUB_TOOLS env<br/>Comma-separated tool names"]
        HTTPHeader["X-MCP-Tools header<br/>Remote server only"]
    end
    
    subgraph "ConfigurationProcessing"
        ToolsList["Tool Names List<br/>[]string"]
        AliasLookup["Alias Resolution<br/>Check DeprecatedToolAliases"]
        CanonicalNames["Canonical Tool Names<br/>Old names replaced"]
    end
    
    subgraph "InventoryConstruction"
        AllToolsFunc["AllTools()<br/>pkg/github/tools.go<br/>Returns all available tools"]
        InventoryBuilder["inventory.Builder<br/>SetTools() method"]
        FilteredInventory["Filtered Tool Inventory<br/>Only requested tools"]
    end
    
    subgraph "ToolRegistration"
        MCPServer["mcp.Server<br/>RegisterAll()"]
        AvailableTools["Available Tools<br/>Canonical names only"]
    end
    
    CLITools --> ToolsList
    EnvTools --> ToolsList
    HTTPHeader --> ToolsList
    
    ToolsList --> AliasLookup
    AliasLookup --> CanonicalNames
    
    CanonicalNames --> InventoryBuilder
    AllToolsFunc --> InventoryBuilder
    InventoryBuilder --> FilteredInventory
    
    FilteredInventory --> MCPServer
    MCPServer --> AvailableTools
```

Sources: [docs/tool-renaming.md:1-23](), [pkg/github/deprecated_tool_aliases.go:4-6](), [pkg/github/inventory.go:14-17]()

---

## Tool Renaming Process

The process for safely renaming a tool involves three steps [docs/tool-renaming.md:12-23]():

### Step 1: Rename the Tool in Code
Perform the standard tool renaming process:
1. Update tool registration in `pkg/github/tools.go`.
2. Update tool factory function name.
3. Update test files and `toolsnap` files (snapshot tests) [CONTRIBUTING.md:41]().
4. Update any documentation that references the tool.

### Step 2: Add Deprecation Alias
Add an entry to the `DeprecatedToolAliases` map in `pkg/github/deprecated_tool_aliases.go` [pkg/github/deprecated_tool_aliases.go:12-42]():

```go
var DeprecatedToolAliases = map[string]string{
    "old_tool_name": "new_tool_name",
    // ... existing entries
}
```

**Key constraints:**
- The key is the old (deprecated) tool name.
- The value is the new (canonical) tool name.
- Multiple old names can map to the same new name (many-to-one relationship) [pkg/github/deprecated_tool_aliases.go:15-18]().
- Old names cannot chain through multiple aliases (no transitive resolution).

### Step 3: Update User-Facing Documentation
Update all user-facing documentation to reference the new canonical name:
- `README.md` tool listings.
- `docs/tool-renaming.md` automated deprecation table [docs/tool-renaming.md:44-74]().

Sources: [docs/tool-renaming.md:12-23](), [pkg/github/deprecated_tool_aliases.go:12-42](), [CONTRIBUTING.md:41]()

---

## Technical Implementation Details

### Alias Resolution Algorithm
The deprecation resolution operates on tool name strings before tool lookup:
1. Input: List of tool names (may include deprecated names).
2. For each tool name in list:
    - If name exists in `DeprecatedToolAliases`, replace with `DeprecatedToolAliases[name]`.
    - Else, keep name unchanged.
3. Output: List of canonical tool names.

### Resolution Timing
Alias resolution occurs **during inventory construction**, not during tool execution [docs/tool-renaming.md:7-11](). This means:
- Resolution happens once at server startup.
- No runtime performance impact for tool execution.
- Deprecation is transparent to tool handlers.
- Users never see the old tool names in the registered tool list.

### Scope of Support
The deprecation system works across all configuration mechanisms [docs/tool-renaming.md:23]():
- **CLI flags**: `--tools old_tool_name,another_tool`
- **Environment variables**: `GITHUB_TOOLS=old_tool_name,another_tool`
- **HTTP headers**: `X-MCP-Tools: old_tool_name,another_tool` (remote server)

Sources: [docs/tool-renaming.md:7-11](), [docs/tool-renaming.md:23]()

---

## Example: Actions Tool Consolidation

The following diagram illustrates how the Actions toolset consolidation uses deprecation aliases to map specific legacy tools to generic handlers.

### Diagram: Actions Tool Deprecation Example

```mermaid
graph LR
    subgraph "UserConfiguration"
        OldConfig["User specifies:<br/>list_workflows<br/>get_workflow_run<br/>run_workflow"]
    end
    
    subgraph "DeprecatedToolAliasesMap"
        Alias1["list_workflows → actions_list"]
        Alias2["get_workflow_run → actions_get"]
        Alias3["run_workflow → actions_run_trigger"]
    end
    
    subgraph "ResolvedTools"
        NewTools["Canonical tools:<br/>actions_list<br/>actions_get<br/>actions_run_trigger"]
    end
    
    subgraph "ToolHandlers"
        Handler1["actions_list handler<br/>Lists workflows, runs, jobs, artifacts"]
        Handler2["actions_get handler<br/>Gets workflows, runs, jobs, logs"]
        Handler3["actions_run_trigger handler<br/>Runs, reruns, cancels workflows"]
    end
    
    OldConfig --> Alias1
    OldConfig --> Alias2
    OldConfig --> Alias3
    
    Alias1 --> NewTools
    Alias2 --> NewTools
    Alias3 --> NewTools
    
    NewTools --> Handler1
    NewTools --> Handler2
    NewTools --> Handler3
```

**Before consolidation (example):**
- `list_workflows` → Returns list of workflows.
- `get_workflow_run` → Returns single workflow run details.
- `run_workflow` → Triggers a workflow run.

**After consolidation (via `DeprecatedToolAliases`):**
- `actions_list` [pkg/github/deprecated_tool_aliases.go:15]()
- `actions_get` [pkg/github/deprecated_tool_aliases.go:19]()
- `actions_run_trigger` [pkg/github/deprecated_tool_aliases.go:26]()

Sources: [pkg/github/deprecated_tool_aliases.go:14-30](), [docs/tool-renaming.md:25-42]()

---

## Backward Compatibility Guarantees

The deprecation system provides the following compatibility guarantees:

| Scenario | Behavior |
|----------|----------|
| User specifies only old tool names | All tools resolve to canonical names, no errors. |
| User specifies mix of old and new names | Old names resolve, new names pass through unchanged. |
| User specifies non-existent tool name | Standard "tool not found" error (not affected by deprecation). |
| Old name maps to a tool not in enabled toolsets | Standard toolset filtering applies. |
| Old name maps to a tool excluded by `--exclude-tools` | Tool is excluded as expected. |

Once a deprecation alias is added to `DeprecatedToolAliases`, it is maintained to ensure permanent backward compatibility [docs/tool-renaming.md:8-10]().

Sources: [docs/tool-renaming.md:1-10](), [pkg/github/deprecated_tool_aliases.go:1-12]()

---

## Code Entity Reference Map

The following diagram maps natural language concepts to specific code entities within the repository.

### Diagram: Code Entity Mapping

```mermaid
graph TB
    subgraph "DocumentationSpace"
        DocFile["docs/tool-renaming.md<br/>User guide"]
        AliasTable["Automated aliases table<br/>Lines 44-74"]
    end
    
    subgraph "ImplementationSpace"
        AliasesFile["pkg/github/deprecated_tool_aliases.go"]
        AliasesMap["var DeprecatedToolAliases<br/>map[string]string<br/>Line 12"]
    end
    
    subgraph "InventorySystem"
        ToolsFile["pkg/github/inventory.go"]
        NewInventoryFunc["NewInventory() function<br/>Line 14"]
        InventoryBuilderType["inventory.Builder type<br/>SetTools() method"]
    end
    
    subgraph "ConfigurationSystem"
        ViperConfig["Viper configuration<br/>--tools flag processing"]
        EnvVars["GITHUB_TOOLS env"]
        HTTPHeaders["X-MCP-Tools header"]
    end
    
    DocFile -.references.-> AliasTable
    AliasTable -.generated from.-> AliasesMap
    
    AliasesFile --> AliasesMap
    
    ViperConfig --> InventoryBuilderType
    EnvVars --> InventoryBuilderType
    HTTPHeaders --> InventoryBuilderType
    
    NewInventoryFunc --> InventoryBuilderType
    InventoryBuilderType -.consults.-> AliasesMap
```

**Key Files and Entities:**
- **`pkg/github/deprecated_tool_aliases.go`**: Contains the `DeprecatedToolAliases` map [pkg/github/deprecated_tool_aliases.go:12]().
- **`docs/tool-renaming.md`**: User-facing guide and automated deprecation table [docs/tool-renaming.md:1]().
- **`NewInventory()`**: Function in `pkg/github/inventory.go` that creates an `inventory.Builder` and sets tools using `AllTools()` [pkg/github/inventory.go:14-17]().

Sources: [pkg/github/deprecated_tool_aliases.go:1-42](), [docs/tool-renaming.md:1-74](), [pkg/github/inventory.go:14-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/github-mcp-server/generate_docs.go](cmd/github-mcp-server/generate_docs.go)
- [cmd/github-mcp-server/main.go](cmd/github-mcp-server/main.go)
- [cmd/github-mcp-server/main_test.go](cmd/github-mcp-server/main_test.go)
- [docs/feature-flags.md](docs/feature-flags.md)
- [docs/insiders-features.md](docs/insiders-features.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/ghmcp/server.go](internal/ghmcp/server.go)
- [pkg/github/__toolsnaps__/create_pull_request.snap](pkg/github/__toolsnaps__/create_pull_request.snap)
- [pkg/github/__toolsnaps__/issue_write.snap](pkg/github/__toolsnaps__/issue_write.snap)
- [pkg/github/__toolsnaps__/request_pull_request_reviewers.snap](pkg/github/__toolsnaps__/request_pull_request_reviewers.snap)
- [pkg/github/__toolsnaps__/set_issue_fields.snap](pkg/github/__toolsnaps__/set_issue_fields.snap)
- [pkg/github/__toolsnaps__/update_issue_labels.snap](pkg/github/__toolsnaps__/update_issue_labels.snap)
- [pkg/github/__toolsnaps__/update_issue_type.snap](pkg/github/__toolsnaps__/update_issue_type.snap)
- [pkg/github/__toolsnaps__/update_pull_request.snap](pkg/github/__toolsnaps__/update_pull_request.snap)
- [pkg/github/granular_tools_test.go](pkg/github/granular_tools_test.go)
- [pkg/github/issues_granular.go](pkg/github/issues_granular.go)
- [pkg/github/scope_filter.go](pkg/github/scope_filter.go)
- [pkg/github/scope_filter_test.go](pkg/github/scope_filter_test.go)
- [pkg/github/server.go](pkg/github/server.go)
- [pkg/github/server_test.go](pkg/github/server_test.go)
- [pkg/github/tools.go](pkg/github/tools.go)
- [pkg/ifc/ifc.go](pkg/ifc/ifc.go)
- [pkg/ifc/ifc_test.go](pkg/ifc/ifc_test.go)
- [pkg/inventory/builder.go](pkg/inventory/builder.go)
- [pkg/inventory/registry.go](pkg/inventory/registry.go)
- [pkg/inventory/registry_test.go](pkg/inventory/registry_test.go)
- [pkg/lockdown/lockdown.go](pkg/lockdown/lockdown.go)
- [pkg/lockdown/lockdown_test.go](pkg/lockdown/lockdown_test.go)
- [pkg/scopes/scopes.go](pkg/scopes/scopes.go)
- [pkg/scopes/scopes_test.go](pkg/scopes/scopes_test.go)
- [third-party-licenses.darwin.md](third-party-licenses.darwin.md)
- [third-party-licenses.linux.md](third-party-licenses.linux.md)
- [third-party-licenses.windows.md](third-party-licenses.windows.md)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the GitHub MCP Server.

## Core Concepts

### Model Context Protocol (MCP)
The underlying protocol that enables the connection between AI models (clients) and the GitHub API (server). The server implements the MCP spec to expose GitHub functionality as "tools", "resources", and "prompts".
*   **Implementation**: Utilizes the `github.com/modelcontextprotocol/go-sdk/mcp` package [go.mod:13-13]().
*   **Server Entry Point**: `NewMCPServer` in [pkg/github/server.go:86-139]().

### Toolset
A logical grouping of related GitHub functionalities (e.g., `repos`, `issues`, `pull_requests`). Toolsets allow users to enable or disable groups of tools rather than individual functions.
*   **Metadata Structure**: Defined by `inventory.ToolsetMetadata` [pkg/github/tools.go:23-27]().
*   **Default Toolsets**: A predefined set of toolsets (Context, Repos, Issues, PullRequests, Users, Copilot) enabled when no specific configuration is provided [pkg/github/tools.go:31-68]().

### Dynamic Toolset Discovery
A feature allowing the AI to enable or disable toolsets at runtime based on the task at hand. This reduces the prompt overhead by only loading necessary tool definitions.
*   **Logic**: The `inventory.Inventory` builder dynamically includes toolsets based on configuration [internal/ghmcp/server.go:178-186]().
*   **Metadata**: `ToolsetMetadataCopilotSpaces` and `ToolsetMetadataSupportSearch` are examples of remote-only toolsets [pkg/github/tools.go:171-182]().

### Lockdown Mode
A security state where the server restricts access to private repository content unless the authenticated user has explicit `push` (write) access. This prevents "indirect prompt injection" or data exfiltration from private repos via the AI.
*   **Configuration**: `LockdownMode` flag in `MCPServerConfig` [pkg/github/server.go:51-52]().
*   **Enforcement**: The `RepoAccessCache` is initialized when `LockdownMode` is enabled [internal/ghmcp/server.go:115-124]().

---

## Technical Components

### Inventory
The central registry for all tools, resources, and prompts available to the MCP server. It manages the mapping between toolsets and their constituent functions.
*   **Class**: `inventory.Inventory` [pkg/inventory/registry.go:20-20]().
*   **Registration**: `inv.RegisterAll` [pkg/github/server.go:124-124]().

### ToolDependencies
An interface used to inject GitHub clients (REST and GraphQL), configuration flags, and caches into tool handlers.
*   **Definition**: `ToolDependencies` interface (implied by usage in [internal/ghmcp/server.go:160-172]()).
*   **Middleware Injection**: `InjectDepsMiddleware` [pkg/github/server.go:116-116]().

### Minimal Types
Optimized versions of standard GitHub API responses designed to reduce token consumption by stripping unnecessary metadata (like long lists of URLs or internal IDs) before sending data back to the AI model.
*   **Example**: `MinimalPullRequest` is used in the `pull_request_read` tool [pkg/github/pullrequests.go:141-185]().

---

## System Diagrams

### Natural Language to Code Entity Mapping
The following diagram illustrates how a natural language request from an AI model traverses the system to reach specific code entities.

**Request Flow: Natural Language to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User: 'Show me PR #42'"] --> B["AI Model (MCP Client)"]
    end

    subgraph "MCP Protocol Space"
        B --> C["JSON-RPC: callTool('pull_request_read', {pullNumber: 42})"]
    end

    subgraph "Code Entity Space"
        C --> D["pkg/github/server.go: NewMCPServer"]
        D --> E["pkg/github/pullrequests.go: PullRequestRead"]
        E --> F["pkg/github/pullrequests.go: GetPullRequest"]
        F --> G["google/go-github: client.PullRequests.Get"]
    end
    
    subgraph "GitHub API Space"
        G --> H["REST API: /repos/{owner}/{repo}/pulls/42"]
    end
```
**Sources**: [pkg/github/server.go:86-139](), [pkg/github/pullrequests.go:26-139](), [pkg/github/pullrequests.go:141-185]()

### Data Flow and Security Interception
This diagram shows how `LockdownMode` and the `RepoAccessCache` intercept data flow to protect sensitive content.

**Security Interception Flow**
```mermaid
graph TD
    subgraph "Tool Execution"
        Request["Call Tool Request"] --> Handler["pkg/github/pullrequests.go: PullRequestRead.Handler"]
        Handler --> Fetch["pkg/github/pullrequests.go: client.PullRequests.Get"]
    end

    subgraph "Security Layer"
        Fetch --> LockdownCheck{"cfg.LockdownMode == true?"}
        LockdownCheck -- "Yes" --> CacheCheck["pkg/lockdown/lockdown.go: RepoAccessCache.IsSafeContent"]
        CacheCheck -- "Unsafe/No Push Access" --> Deny["Return Security Error"]
        CacheCheck -- "Safe/Public" --> Sanitize["pkg/sanitize: Sanitize(body)"]
        LockdownCheck -- "No" --> Sanitize
    end

    subgraph "Response Transformation"
        Sanitize --> Transform["pkg/github/pullrequests.go: convertToMinimalPullRequest"]
        Transform --> Result["mcp.CallToolResult"]
    end
```
**Sources**: [pkg/github/pullrequests.go:176-188](), [pkg/github/pullrequests.go:166-174](), [pkg/github/server.go:51-52](), [pkg/lockdown/lockdown.go:100-100]()

---

## Domain Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **REST Client** | The standard `google/go-github` client for most GitHub operations. | [internal/ghmcp/server.go:75-89]() |
| **GQL Client** | The `shurcooL/githubv4` client used for complex queries (e.g., Projects V2, Sub-issues). | [internal/ghmcp/server.go:94-106]() |
| **Pagination** | MCP-standardized parameter extraction for `page` and `perPage`. | [pkg/ifc/ifc.go:100-100]() |
| **TranslationHelper** | A function that provides localized strings for tool descriptions and UI titles. | [pkg/translations/translations.go:14-14]() |
| **Feature Flags** | Granular toggles (e.g., `issues_granular`) that change tool behavior or availability. | [pkg/github/tools.go:157-158]() |
| **MIMEType** | Metadata attached to `get_file_contents` results to help the AI interpret binary vs text. | [pkg/ifc/ifc.go:100-100]() |

**Sources**: [internal/ghmcp/server.go:75-106](), [pkg/ifc/ifc.go:100-100](), [pkg/github/tools.go:157-158](), [pkg/translations/translations.go:14-14]()