<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/bump-tracking.json](.github/bump-tracking.json)
- [.github/scripts/plugin-dirs.sh](.github/scripts/plugin-dirs.sh)
- [.github/scripts/validate-frontmatter.ts](.github/scripts/validate-frontmatter.ts)
- [.github/scripts/validate-plugin-folders.ts](.github/scripts/validate-plugin-folders.ts)
- [.github/workflows/check-mcp-urls.yml](.github/workflows/check-mcp-urls.yml)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [README.md](README.md)
- [plugins/security-guidance/.claude-plugin/plugin.json](plugins/security-guidance/.claude-plugin/plugin.json)
- [plugins/security-guidance/hooks/ensure_agent_sdk.py](plugins/security-guidance/hooks/ensure_agent_sdk.py)
- [plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py](plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py)
- [plugins/security-guidance/tests/test_interp_reparse_metric.py](plugins/security-guidance/tests/test_interp_reparse_metric.py)
- [plugins/security-guidance/tests/test_sdk_install_timeout.py](plugins/security-guidance/tests/test_sdk_install_timeout.py)

</details>



## Purpose and Scope

The `claude-plugins-official` repository is both a home for Anthropic-developed Claude plugins and a marketplace catalog for Claude Code extensions [README.md:1-3](). Plugins extend Claude Code with components such as commands, agents, skills, and MCP server integrations [README.md:38-51](). The repository also includes Anthropic’s channel plugins in `external_plugins/` [README.md:15-18]().

Third-party plugin submissions have moved to Claude’s directory management system. The repository’s `.claude-plugin/marketplace.json` is being phased out for third-party plugins and is intended to focus on Anthropic’s own plugins [README.md:7-11](). For installation and discovery, see [Getting Started](#1.1). For the registry and its entries, see [Plugin Marketplace](#1.2).

Sources: [README.md:1-18](), [README.md:38-51]()

## Repository Purpose and Ecosystem Structure

The repository brings together a marketplace registry, plugin implementations, and a reference implementation for plugin development. The `plugins/` directory contains Anthropic-developed plugins; `external_plugins/` contains third-party plugins added before submissions moved and Anthropic’s channel plugins [README.md:15-18](). The README points plugin developers to `plugins/example-plugin` as a reference implementation [README.md:28-36]().

| Repository element | Role |
|---|---|
| `.claude-plugin/marketplace.json` | Marketplace metadata and plugin catalog [`.claude-plugin/marketplace.json:1-22`]() |
| `plugins/` | Anthropic-developed plugins [README.md:15-18]() |
| `external_plugins/` | Earlier third-party plugins and Anthropic channel plugins [README.md:15-18]() |
| `plugins/example-plugin` | Reference implementation for Anthropic plugin development [README.md:34-36]() |

The repository cautions users to trust a plugin before installing or using it, noting that plugins may include MCP servers, files, or other software that Anthropic does not control [README.md:13-13]().

Sources: [README.md:13-18](), [README.md:28-36](), [.claude-plugin/marketplace.json:1-22]()

## Central Registry System

The marketplace registry connects plugin discovery and installation in Claude Code to entries in `.claude-plugin/marketplace.json`. The README documents installation by plugin name and browsing through the discovery interface [README.md:20-26](). Registry entries include plugin names and descriptions, and can identify local or external sources; the catalog also has a top-level `renames` map [`.claude-plugin/marketplace.json:9-37](). For registry details, see [Plugin Marketplace](#1.2).

**Registry: Discovery Intent to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Discover["Browse for a plugin"]
        Install["Install a named plugin"]
    end

    subgraph "Code Entity Space"
        Marketplace[".claude-plugin/marketplace.json"]
        Plugins["plugins array"]
        Renames["renames map"]
        Entry["plugin entry: name, description, source"]
        LocalSource["source: ./plugins/..."]
        ExternalSource["source: url or git-subdir"]
    end

    Discover -->|" /plugin > Discover "| Marketplace
    Install -->|" /plugin install {plugin-name}@claude-plugins-official "| Marketplace
    Marketplace --> Plugins
    Marketplace --> Renames
    Plugins --> Entry
    Entry --> LocalSource
    Entry --> ExternalSource
```

Sources: [README.md:20-26](), [.claude-plugin/marketplace.json:9-37]()

## Plugin Component Architecture

A plugin can combine a manifest with optional component directories and configuration files. The repository’s documented layout includes `.claude-plugin/plugin.json`, optional `.mcp.json`, and optional `commands/`, `agents/`, and `skills/` directories [README.md:38-51](). The repository’s validation tooling also recognizes `hooks/hooks.json` as a plugin configuration file [`.github/scripts/validate-plugin-folders.ts:30-34](). Component-specific implementation details belong in the child pages under Plugin Architecture.

| Component | Repository path or file | High-level role |
|---|---|---|
| Plugin metadata | `.claude-plugin/plugin.json` | Required plugin metadata file [README.md:42-46]() |
| Commands | `commands/` | Optional plugin component directory [README.md:46-49]() |
| Agents | `agents/` | Optional plugin component directory [README.md:46-49]() |
| Skills | `skills/` | Optional plugin component directory [README.md:46-50]() |
| MCP configuration | `.mcp.json` | Optional MCP server configuration [README.md:46-50]() |
| Hook configuration | `hooks/hooks.json` | JSON configuration file checked by repository validation [`.github/scripts/validate-plugin-folders.ts:30-34`]() |

**Plugin Concepts: Natural Language Requests to Repository Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["Ask Claude to perform a task"]
        Extend["Add a capability to Claude Code"]
        Connect["Connect an MCP server"]
    end

    subgraph "Code Entity Space"
        Manifest[".claude-plugin/plugin.json"]
        Commands["commands/"]
        Agents["agents/"]
        Skills["skills/"]
        MCP[".mcp.json"]
        Hooks["hooks/hooks.json"]
    end

    Extend --> Manifest
    Request --> Commands
    Request --> Agents
    Request --> Skills
    Connect --> MCP
    Manifest --> Commands
    Manifest --> Agents
    Manifest --> Skills
    Manifest --> MCP
    Manifest --> Hooks
```

Sources: [README.md:38-51](), [.github/scripts/validate-plugin-folders.ts:30-34]()

For plugin component architecture and implementation details, see the child pages under [Plugin Architecture](#2). For quick start instructions on installing and discovering plugins, see [Getting Started](#1.1).

---

