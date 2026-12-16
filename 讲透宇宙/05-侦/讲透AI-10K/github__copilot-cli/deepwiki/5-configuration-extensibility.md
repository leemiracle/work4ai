<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 5 Configuration & Extensibility · fetched 2026-11-19 -->

# Configuration & Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page provides a high-level overview of the mechanisms available to configure and extend the GitHub Copilot CLI. The CLI is designed to be highly customizable, ranging from simple environment variables and command-line flags to complex multi-agent plugins, Language Server Protocol (LSP) integrations, and Model Context Protocol (MCP) servers.

For detailed information on specific areas, please refer to the child pages linked in each section.

## Configuration System Overview

The CLI employs a hierarchical configuration system that resolves settings from multiple sources, overriding defaults based on precedence. Configuration can be applied globally for the user, specifically for a repository, or via workspace overrides.

### Configuration Resolution Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["UserPreferences"]
        RepoConfig["RepositorySettings"]
        EnvOverrides["EnvironmentOverrides"]
    end

    subgraph "CodeEntitySpace"
        ConfigManager["ConfigManager"]
        LoadConfig["loadConfig()"]
        GetSetting["getSetting()"]
        FolderTrust["FolderTrustCheck"]
    end

    UserConfig -.->|"settings.json"| LoadConfig
    RepoConfig -.->|"copilot.json"| FolderTrust
    EnvOverrides -.->|"EnvironmentVariables"| ConfigManager
    FolderTrust -->|"IfTrusted"| LoadConfig
    ConfigManager -->|"Resolves"| GetSetting
    LoadConfig -->|"Populates"| GetSetting
```
*Sources: [README.md:39-65](), [changelog.md:17-48]()*

The configuration pipeline is managed by configuration loading logic that respects user settings stored in local configuration files and repository-level configurations [README.md:39-65](). Users can also modify configurations interactively using commands like `/config` and `/settings` [changelog.md:17-48]().

For details, see [Configuration System Overview](#5.1).

*Sources: [README.md:39-65](), [changelog.md:17-48]()*

## Environment Variables

Environment variables serve as the primary method for system-level configuration, proxy management, and CI/CD integration. They dictate authentication credentials, custom installation target paths, version constraints, and networking behaviors.

Critical variables include authentication tokens such as `GH_TOKEN` and `GITHUB_TOKEN` [README.md:109-117](), custom installation prefixes like `PREFIX` [README.md:55-57](), version pin targets like `VERSION` [README.md:58-59](), and proxy configurations [changelog.md:43-43]().

For a complete list and usage guidelines, see [Environment Variables](#5.2).

*Sources: [README.md:55-59](), [README.md:109-117](), [changelog.md:43-43]()*

## MCP Server Configuration

The CLI acts as a powerful host for Model Context Protocol (MCP) servers, empowering the underlying AI agent to interact with external tools, APIs, and data sources. It supports connection types including `STDIO`, `SSE`, and authenticated endpoints [changelog.md:10-12]().

### MCP Extensibility and Tool Pipeline

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ExtServer["ExternalMCPService"]
        LocalBinary["LocalBinaryTool"]
    end

    subgraph "CodeEntitySpace"
        McpClient["McpClient"]
        ToolRegistry["ToolRegistry"]
        PluginRegistry["PluginRegistry"]
        LoadPlugins["loadPlugins()"]
    end

    ExtServer -.->|"SSEOrOAuth"| McpClient
    LocalBinary -.->|"STDIO"| McpClient
    McpClient -->|"Registers"| ToolRegistry
    PluginRegistry -->|"ManagedPolicy"| LoadPlugins
    LoadPlugins -->|"InitsInventory"| ToolRegistry
```
*Sources: [changelog.md:10-12](), [changelog.md:68-68]()*

Server configurations are declared in workspace configuration files, and the tool execution registry handles inventory loading and lifecycle management.

For details, see [MCP Server Configuration](#5.3).

*Sources: [changelog.md:10-12](), [changelog.md:68-68]()*

## LSP Server Configuration

To provide rich code intelligence features such as go-to-definition, symbol search, hover information, and workspace diagnostics, the CLI integrates directly with Language Server Protocol (LSP) servers. 

LSP servers are configured through dedicated configuration files at the user level or repository level [README.md:158-159](). Users must install external language servers independently [README.md:141-151]().

For details, see [LSP Server Configuration](#5.4).

*Sources: [README.md:141-159]()*

## Plugin System & Skills

The plugin system allows the CLI to be extended with custom agents, skills, and hooks sourced from local directories, git subdirectories, or remote marketplaces [changelog.md:20-20](). 

Plugins can be installed using package commands, and their lifecycle (enabling, disabling, updating, and uninstalling) is managed via the extension framework [changelog.md:74-74](). Path-sourced plugins allow rapid local testing upon restart [changelog.md:52-52]().

For details, see [Plugin System & Skills](#5.5).

*Sources: [changelog.md:20-20](), [changelog.md:52-52](), [changelog.md:74-74]()*

## Command-Line Flags Reference

Command-line flags allow users to modify runtime behavior on a per-session basis without altering persistent configuration files. 

Key flags include operational modifiers like `--yolo` and `--experimental` [README.md:141-151](), UI controls like `--banner` [README.md:105-106](), workspace trust overrides, telemetry controls, and output formatters.

For a complete reference, see [Command-Line Flags Reference](#5.6).

*Sources: [README.md:105-106](), [README.md:141-151]()*

---

