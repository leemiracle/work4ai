<!-- source: DeepWiki mcp.deepwiki.com · repo github/github-mcp-server · page 1 Overview · fetched 2026-11-19 -->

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

