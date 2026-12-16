<!-- source: DeepWiki mcp.deepwiki.com · repo github/github-mcp-server · page 5 Glossary · fetched 2026-11-19 -->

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