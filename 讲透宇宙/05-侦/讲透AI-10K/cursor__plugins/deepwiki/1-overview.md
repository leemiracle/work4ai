<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



This document introduces the `cursor/plugins` repository, a multi-plugin marketplace hosting official Cursor plugins and over 100 third-party integrations [.cursor-plugin/marketplace.json:1-185](), [README.md:1-4](). The repository uses a centralized registry model where `[.cursor-plugin/marketplace.json:1-10]()` indexes all available plugins, each living in its own standalone directory (for official plugins) or pointing to remote Model Context Protocol (MCP) servers (for third-party integrations) [README.md:1-4]().

For detailed information about specific systems within the repository:
- Marketplace indexing, directory contracts, and client version gating: see [Marketplace Structure](#1.1)
- Universal plugin component model and loading conventions: see [Plugin Architecture](#1.2)
- Official plugin catalog and categories: see [Official Plugins](#3)
- Third-party MCP integrations and authentication models: see [Third-Party Integrations](#4)
- Plugin development workflows and scaffolding: see [Plugin Development Guide](#5)

Sources: [README.md:1-58](), [.cursor-plugin/marketplace.json:1-10]()

## Repository Purpose

The `cursor/plugins` repository serves as the official marketplace for Cursor plugins, providing:

1. **Official Plugin Distribution**: A curated collection of plugins for developer workflows, from agentic orchestration (`orchestrate`, `pstack`) to developer tools (`cursor-team-kit`, `thermos`) [README.md:9-25]().
2. **Third-Party Integrations**: Over 100 official integrations for popular SaaS platforms (Gmail, Salesforce, GitHub, X Money, Tailscale, etc.) powered by remote MCP servers [.cursor-plugin/marketplace.json:97-185](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38]().
3. **Plugin Registry**: A single source of truth in `[.cursor-plugin/marketplace.json:1-10]()` that indexes all available plugins.
4. **Multi-Plugin Structure**: A repository layout that allows each official plugin to be a standalone directory with its own skills, rules, and manifests [README.md:3-4]().
5. **Meta-Tooling**: The `create-plugin` plugin provides scaffolding and validation for developing new plugins [README.md:13]().

Sources: [README.md:1-58](), [.cursor-plugin/marketplace.json:1-10]()

## Multi-Plugin Repository Architecture

### Repository Structure

The repository follows a strict directory contract for official plugins. The root contains the marketplace manifest and individual plugin folders. Third-party integrations are grouped under the `third_party/` directory (e.g., `third_party/tailscale/.cursor-plugin/plugin.json` [third_party/tailscale/.cursor-plugin/plugin.json:1-38]()).

```
cursor/plugins/
├── .cursor-plugin/
│   └── marketplace.json          # Central registry indexing all plugins
├── third_party/                  # Third-party MCP integrations
│   ├── gmail/
│   ├── github/
│   └── tailscale/
│       └── .cursor-plugin/
│           └── plugin.json       # Third-party per-plugin manifest
├── plugin-name/                  # Official plugin directory (e.g., orchestrate/)
│   ├── .cursor-plugin/
│   │   └── plugin.json           # Per-plugin manifest
│   ├── skills/                   # Agent skills (SKILL.md files)
│   ├── rules/                    # Cursor rules (.mdc files)
│   ├── mcp.json                  # MCP server definitions
│   └── README.md
└── ...                           
```

Sources: [README.md:3-4](), [.cursor-plugin/marketplace.json:10-40](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38]()

### Marketplace Registry to Plugin Entity Mapping

The following diagram bridges the abstract marketplace metadata space to the concrete code entities (`plugin.json` manifests and source directories) across official and third-party plugins.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Marketplace Manifest"]
        MP["marketplace.json<br/>name: cursor-plugins"]
    end
    
    subgraph PluginEntries["Plugin Registry Entries"]
        E1["pluginEntry: orchestrate<br/>source: orchestrate"]
        E2["pluginEntry: pstack<br/>source: pstack"]
        E3["pluginEntry: tailscale<br/>source: third_party/tailscale"]
    end
    
    subgraph CodeEntitySpace["Plugin Manifest Entities"]
        D1["orchestrate/.cursor-plugin/plugin.json"]
        D2["pstack/.cursor-plugin/plugin.json"]
        D3["third_party/tailscale/.cursor-plugin/plugin.json"]
    end
    
    MP -->|"plugins array"| E1
    MP -->|"plugins array"| E2
    MP -->|"plugins array"| E3
    
    E1 -->|"source path"| D1
    E2 -->|"source path"| D2
    E3 -->|"source path"| D3
```

Sources: [.cursor-plugin/marketplace.json:10-185](), [README.md:3-25]()

## Plugin Catalog Summary

The marketplace is divided into official Cursor plugins and third-party integrations.

### Official Plugins
These plugins are maintained by Cursor and provide deep integration with the IDE's agentic capabilities. For details, see [Official Plugins](#3).

| Category | Description | Key Plugins |
| :--- | :--- | :--- |
| **Agentic Orchestration** | Large-scale parallel execution and self-referential loops. | `orchestrate`, `pstack`, `ralph-loop`, `continual-learning` |
| **Developer Workflow** | CI automation, code review, and team productivity. | `cursor-team-kit`, `thermos`, `agent-compatibility`, `advisor` |
| **Canvas & Utility** | Specialized rendering and agent-friendly interfaces. | `pr-review-canvas`, `docs-canvas`, `cli-for-agent`, `grok-voice` |
| **Meta & SDK** | Tooling for building and learning about plugins. | `create-plugin`, `cursor-sdk`, `teaching` |

### Third-Party Integrations (100+)
These integrations connect Cursor and Grok Bot to external SaaS platforms via the Model Context Protocol (MCP), supporting clients with gated minimum client versions (e.g., `minClientVersions` gating in [third_party/tailscale/.cursor-plugin/plugin.json:5-9]()). For details, see [Third-Party Integrations](#4).

| Category | Key Integrations |
| :--- | :--- |
| **Productivity & Docs** | `gmail`, `google-drive`, `google-calendar`, `google-docs`, `google-sheets`, `google-slides` |
| **Developer & SEO** | `github`, `playwright`, `semrush`, `ahrefs`, `similarweb`, `profound` |
| **CRM & Revenue** | `salesforce`, `gong`, `hubspot`, `outreach`, `amplemarket`, `clay`, `attio` |
| **HR & Finance** | `ashby`, `greenhouse`, `workday`, `navan`, `docusign`, `brex`, `mercury`, `xero` |
| **Payments & Crypto** | `x-money`, `coinbase`, `robinhood`, `etoro`, `tailscale` |
| **Communication** | `intercom`, `x`, `zoom`, `circleback`, `fireflies`, `otter` |

Sources: [.cursor-plugin/marketplace.json:97-185](), [README.md:26-55](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]()

## Universal Plugin Component Model

Every plugin follows a standardized component model. The `plugin.json` manifest declares identity, versioning, client gating, and component paths.

### Component Architecture

```mermaid
graph TD
    subgraph ManifestSpace["Manifest Definition"]
        PLUGIN_JSON["plugin.json<br/>minClientVersions"]
    end
    
    subgraph ComponentSpace["Plugin Asset Directories"]
        SKILLS["skills/<br/>SKILL.md"]
        RULES["rules/<br/>.mdc files"]
        AGENTS["agents/<br/>agent definitions"]
        MCP["mcp.json<br/>MCP servers"]
        HOOKS["hooks/<br/>lifecycle scripts"]
    end
    
    PLUGIN_JSON -->|"skills property"| SKILLS
    PLUGIN_JSON -->|"rules property"| RULES
    PLUGIN_JSON -->|"agents property"| AGENTS
    PLUGIN_JSON -->|"mcpServers property"| MCP
    PLUGIN_JSON -->|"hooks property"| HOOKS
```

Sources: [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [README.md:3-4]()

For detailed component specifications and how Cursor loads these assets, see [Plugin Architecture](#1.2). For marketplace indexing mechanics, see [Marketplace Structure](#1.1).

Sources: [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [README.md:3-4]()

---

