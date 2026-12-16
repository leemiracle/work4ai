<!-- source: DeepWiki mcp.deepwiki.com · repo github/github-mcp-server · page 3 GitHub Toolsets · fetched 2026-11-19 -->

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

