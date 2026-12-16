# Page: Overview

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

# Page: Marketplace Structure

# Marketplace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [README.md](README.md)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



## Purpose and Scope

This document explains the central marketplace registry system in the `cursor/plugins` repository. It covers the `.cursor-plugin/marketplace.json` and `.claude-plugin/marketplace.json` manifest structures, how plugins are indexed via the `source` field, and the relationship between marketplace manifests and individual plugin directories [._cursor-plugin/marketplace.json:1-10](), [.claude-plugin/marketplace.json:1](). It also defines the "Plugin Directory Contract" — the expected structure of a plugin folder (including `plugin.json`, `skills/`, `rules/`, and `mcp.json`) — and details client gating via `minClientVersions` for clients such as `cursor`, `grokbot`, and `sand` [schemas/plugin.schema.json:137-158](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]().

Sources: [._cursor-plugin/marketplace.json:1-10](), [.claude-plugin/marketplace.json:1](), [schemas/plugin.schema.json:137-158](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]()

---

## Marketplace Registry Overview

The `cursor/plugins` repository uses a centralized registry model where `.cursor-plugin/marketplace.json` acts as the authoritative index of all available plugins for the Cursor environment [._cursor-plugin/marketplace.json:1-10](). Additionally, companion manifests like `.claude-plugin/marketplace.json` provide multi-client registry support [.claude-plugin/marketplace.json:1](). These manifest files serve as the entry point for plugin discovery and define marketplace-level metadata.

The marketplace distinguishes between **Official Plugins** (e.g., `orchestrate`, `thermos`, `pstack`) and **Third-Party Integrations** (e.g., `gmail`, `salesforce`, `github`, `tailscale`) [._cursor-plugin/marketplace.json:11-185](). Official plugins are typically located at the repository root, while third-party integrations are organized under the `third_party/` directory [README.md:9-61]().

### Marketplace Registry Architecture

```mermaid
graph TB
    REPO[""cursor/plugins Repository Root""]
    MARKETPLACE["".cursor-plugin/marketplace.json""]
    CLAUDE_MARKETPLACE["".claude-plugin/marketplace.json""]
    
    subgraph "Marketplace Manifest Structure"
        NAME[""name: 'cursor-plugins'""]
        OWNER[""owner: {name, email}""]
        META[""metadata: {description}""]
        PLUGINS[""plugins: []""]
    end
    
    subgraph "Plugin Entry Categories"
        OFFICIAL[""Official Plugins (e.g., pstack, orchestrate)""]
        THIRD_PARTY[""Third-Party Integrations (e.g., github, tailscale)""]
    end
    
    subgraph "Plugin Directories"
        DIR1[""continual-learning/.cursor-plugin/plugin.json""]
        DIR2[""thermos/.cursor-plugin/plugin.json""]
        DIR3[""third_party/tailscale/.cursor-plugin/plugin.json""]
    end
    
    REPO --> MARKETPLACE
    REPO --> CLAUDE_MARKETPLACE
    MARKETPLACE --> NAME
    MARKETPLACE --> OWNER
    MARKETPLACE --> META
    MARKETPLACE --> PLUGINS
    
    PLUGINS --> OFFICIAL
    PLUGINS --> THIRD_PARTY
    
    OFFICIAL -->|"source: 'continual-learning'"| DIR1
    OFFICIAL -->|"source: 'thermos'"| DIR2
    THIRD_PARTY -->|"source: 'third_party/tailscale'"| DIR3
```

Sources: [._cursor-plugin/marketplace.json:1-185](), [.claude-plugin/marketplace.json:1](), [README.md:1-61]()

---

## Plugin Indexing Mechanism

Each plugin in the marketplace is indexed through a **source-based mapping** system. The `plugins` array at [._cursor-plugin/marketplace.json:10-185]() contains entries that use the `source` field to reference plugin directories relative to the repository root.

### Source Field Mapping

```mermaid
graph LR
    subgraph "Marketplace Entry (Official)"
        ENTRY_OFF[""name: 'orchestrate', source: 'orchestrate'""]
    end

    subgraph "Marketplace Entry (Third-Party)"
        ENTRY_TP[""name: 'tailscale', source: 'third_party/tailscale'""]
    end
    
    subgraph "Repository Root"
        ROOTDIR[""cursor/plugins/""]
    end
    
    subgraph "Plugin Directories"
        PLUGINDIR_OFF[""orchestrate/""]
        PLUGINDIR_TP[""third_party/tailscale/""]
    end
    
    ENTRY_OFF -->|"source: 'orchestrate'"| ROOTDIR
    ENTRY_TP -->|"source: 'third_party/tailscale'"| ROOTDIR
    ROOTDIR --> PLUGINDIR_OFF
    ROOTDIR --> PLUGINDIR_TP
```

The `source` field establishes a direct path from a marketplace entry to a plugin directory. For example:
- **Official:** The `orchestrate` plugin entry uses `"source": "orchestrate"` [._cursor-plugin/marketplace.json:72-75]().
- **Third-Party:** The `tailscale` integration entry points to its respective subpath [third_party/tailscale/.cursor-plugin/plugin.json:1-38]().

Sources: [._cursor-plugin/marketplace.json:10-185](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38]()

---

## Plugin Directory Contract

For a directory to be recognized as a valid Cursor plugin, it must adhere to a specific structural contract. This contract ensures that the editor or companion runtime can discover and load components (skills, rules, MCP servers) associated with the plugin.

### Standard Directory Structure
Every plugin is a standalone directory with its own `.cursor-plugin/plugin.json` manifest [README.md:3-4](). The common structure includes:

| Path | Required | Description |
|:---|:---:|:---|
| `.cursor-plugin/plugin.json` | **Yes** | Local manifest defining components, version, and metadata [README.md:3-4](). |
| `skills/` | No | Directory for Agent skills (`SKILL.md` files with frontmatter) [third_party/tailscale/.cursor-plugin/plugin.json:37](). |
| `rules/` | No | Directory for Cursor rules (`.mdc` files). |
| `mcp.json` | No | MCP server definitions (or referenced via `mcpServers` in `plugin.json`) [schemas/plugin.schema.json:114-117](). |
| `README.md` | No | Documentation and usage instructions for the plugin [third_party/tailscale/README.md:1-42](). |

### Component Discovery via Manifest
The `plugin.json` manifest uses glob patterns or file paths to point to these components. Governed by plugin validation schemas (`schemas/plugin.schema.json`), fields include:
- `skills`: Path to skill directory or files [schemas/plugin.schema.json:81-84]().
- `mcpServers`: Path to MCP server configuration [schemas/plugin.schema.json:114-117]().

Sources: [README.md:3-4](), [schemas/plugin.schema.json:81-117](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/tailscale/README.md:1-42]()

---

## Two-Level Manifest System & Client Gating

The registry uses a two-level manifest architecture combined with client version gating to control marketplace listing, visibility, and installation compatibility across different host clients (`cursor`, `grokbot`, and `sand`).

### Level 1 vs Level 2 Manifests
1. **Marketplace Manifest (`.cursor-plugin/marketplace.json`)**: Provides a repository-level lightweight index [._cursor-plugin/marketplace.json:1-10]().
2. **Plugin Manifest (`.cursor-plugin/plugin.json`)**: Defines the individual payload, versioning, author info, and component paths [third_party/tailscale/.cursor-plugin/plugin.json:1-38]().

### Client Version Gating (`minClientVersions`)
Both manifests support the `minClientVersions` property to specify minimum semantic version requirements per client identifier, or the literal string `"never"` to completely exclude a plugin from a client [schemas/plugin.schema.json:137-165]().

- **`cursor`**: Targets the Cursor desktop IDE. If set to `"never"` (as seen in Grok-focused integrations like `tailscale`), Cursor will hide and refuse to list or install the plugin [third_party/tailscale/.cursor-plugin/plugin.json:5-6](), [third_party/tailscale/README.md:10-11]().
- **`grokbot`**: Targets the Grok Bot runtime environment (e.g., version `"0.49.0"` or newer) [third_party/tailscale/.cursor-plugin/plugin.json:7]().
- **`sand`**: A legacy or sandbox client identifier synonymous with `grokbot` retained for backward compatibility [schemas/plugin.schema.json:149-152]().

### Data Flow and Validation

```mermaid
classDiagram
    class MarketplaceManifest {
        +String name
        +Object owner
        +PluginEntry[] plugins
    }
    class PluginEntry {
        +String name
        +String source
        +String description
    }
    class PluginManifest {
        +String name
        +String version
        +Object minClientVersions
        +String skills
        +String mcpServers
    }
    
    MarketplaceManifest "1" *-- "many" PluginEntry : "Indexes"
    PluginEntry ..> PluginManifest : "References via source directory"
```

Sources: [._cursor-plugin/marketplace.json:1-10](), [schemas/plugin.schema.json:137-165](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38]()

---

## Marketplace Metadata Fields

The marketplace manifest defines repository-level metadata applying to all indexed plugins:

| Field | Type | Purpose |
|:---|:---|:---|
| `name` | string | Unique identifier for the marketplace (e.g., `"cursor-plugins"`) [._cursor-plugin/marketplace.json:2](). |
| `owner` | object | Organization maintaining the repository (`Cursor`) [._cursor-plugin/marketplace.json:3-6](). |
| `metadata` | object | Arbitrary data including marketplace descriptions [._cursor-plugin/marketplace.json:7-9](). |
| `plugins` | array | Array of plugin entries [._cursor-plugin/marketplace.json:10-185](). |

Sources: [._cursor-plugin/marketplace.json:1-185]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



This page documents the universal component model that all Cursor plugins follow. Every plugin in the marketplace adheres to a consistent architectural pattern: a required `.cursor-plugin/plugin.json` manifest [schemas/plugin.schema.json:5-7](), optional component directories (`skills/`, `rules/`, `agents/`, `commands/`), and optional configuration files (`hooks`, `mcpServers`) [schemas/plugin.schema.json:73-117](). This convention-over-configuration design enables plugins to range from lightweight single-purpose tools to complex multi-component agent systems.

For details on how plugins are indexed, see [1.1 Marketplace Structure]. For guidance on authoring custom plugins, see [5. Plugin Development Guide].

---

## Plugin Manifest Structure

Every plugin **must** include a `.cursor-plugin/plugin.json` manifest that declares the plugin's identity, metadata, and component references. The manifest structure is validated against a formal JSON schema (`schemas/plugin.schema.json`) during the marketplace build and test process [schemas/plugin.schema.json:1-118](), [.github/workflows/validate-plugins.yml:23-24]().

### Manifest Anatomy

The manifest acts as the central wiring for the plugin, associating descriptive metadata with functional code entities.

```mermaid
graph TB
    subgraph "PluginManifest [Code Entity Space]"
        REQUIRED[""name: string""]
        
        subgraph "OptionalMetadata"
            META[""displayName: string\ndescription: string\nversion: string\nauthor: object\nminClientVersions: object\nkeywords: string[]\ncategory: string""]
        end
        
        subgraph "ComponentReferences"
            COMP[""commands: stringOrStringArray\nagents: stringOrStringArray\nskills: stringOrStringArray\nrules: stringOrStringArray\nhooks: string | object\nmcpServers: mcpServers""]
        end
        
        subgraph "Configuration"
            CONFIG[""variables: object (JSON Schema)""]
        end
    end
    
    REQUIRED --> META
    REQUIRED --> COMP
    REQUIRED --> CONFIG
```

Sources: [schemas/plugin.schema.json:7-117]()

### Required Fields and Validation

| Field | Type | Pattern | Description |
|-------|------|---------|-------------|
| `name` | string | `^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$` | Unique identifier in kebab-case (lowercase alphanumeric with hyphens/periods) [schemas/plugin.schema.json:10-15]() |

The `name` field serves as the primary identifier. It must match the plugin's entry in the central marketplace registry [.cursor-plugin/marketplace.json:1-110]() and follow strict regex constraints enforced by AJV in `scripts/validate-plugins.mjs` [scripts/validate-plugins.mjs:21-25](). Client gating is handled via `minClientVersions`, ensuring compatibility across different client runtimes such as Cursor, Grok Bot, and Sand [schemas/plugin.schema.json:28-31](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]().

Sources: [schemas/plugin.schema.json:10-31](), [scripts/validate-plugins.mjs:21-25](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]()

### Component Reference Fields

Plugins use explicit relative paths or glob patterns to define their capabilities within their source directories:

| Field | Type | Description |
|-------|------|-------------|
| `commands` | `string \| string[]` | Path or glob pattern to command definitions [schemas/plugin.schema.json:73-76]() |
| `agents` | `string \| string[]` | Path or glob pattern to agent definition files [schemas/plugin.schema.json:77-80]() |
| `skills` | `string \| string[]` | Path or glob pattern to skill markdown files [schemas/plugin.schema.json:81-84]() |
| `rules` | `string \| string[]` | Path or glob pattern to rule files [schemas/plugin.schema.json:85-88]() |
| `hooks` | `string \| object` | Path to a hooks configuration file or inline object [schemas/plugin.schema.json:89-95]() |
| `mcpServers` | `string \| object \| array` | Path to MCP server configuration [schemas/plugin.schema.json:114-117]() |

Sources: [schemas/plugin.schema.json:73-117]()

---

## Universal Component Model

Plugins are composed of up to six distinct component types. All components reside in standalone directories within the repository root or the `third_party/` directory [README.md:1-58]().

### Component Mapping: Natural Language to Code Entity Space

This first bridge diagram maps high-level user intents and capabilities to specific architectural components and file paths in the repository.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        U_SKILL[""User invokes TTS or speech workflows""]
        U_RULE[""System enforces team coding standards""]
        U_AGENT[""Autonomous subagent updates AGENTS.md""]
    end

    subgraph "CodeEntitySpace"
        SKILLS[""grok-voice/skills/add-read-aloud/SKILL.md""]
        RULES[""cursor-team-kit/rules/*.mdc""]
        AGENTS[""continual-learning/agents/*.md""]
        MCP[""third_party/tailscale/.cursor-plugin/plugin.json""]
    end

    U_SKILL -.->|"invokes"| SKILLS
    U_RULE -.->|"applies"| RULES
    U_AGENT -.->|"delegates"| AGENTS
    AGENTS -.->|"uses"| MCP
```

Sources: [README.md:1-58](), [grok-voice/skills/add-read-aloud/SKILL.md:1-8](), [continual-learning/.cursor-plugin/plugin.json:1-29]()

### Skills
**Purpose:** Executable workflows that define step-by-step procedures with specific triggers, inputs, and operational guidelines [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]().
**Format:** Markdown files (`SKILL.md`) with YAML frontmatter metadata containing name and description [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]().
**Location:** Declared via the `skills` manifest property [schemas/plugin.schema.json:81-84]().

Sources: [schemas/plugin.schema.json:81-84](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]()

### Rules
**Purpose:** Contextual instructions that shape AI behavior globally or scoped to specific file patterns.
**Format:** Markdown files with the `.mdc` extension [create-plugin/rules/plugin-quality-gates.mdc:1-5]().
**Location:** Declared via the `rules` manifest property [schemas/plugin.schema.json:85-88]().

Sources: [schemas/plugin.schema.json:85-88](), [create-plugin/rules/plugin-quality-gates.mdc:1-5]()

### Agents
**Purpose:** Specialized autonomous roles with defined system prompts, decision-making logic, and workflow constraints [create-plugin/agents/plugin-architect.md:1-6]().
**Format:** Markdown files defining agent triggers and operational models [create-plugin/agents/plugin-architect.md:1-6]().
**Location:** Declared via the `agents` manifest property [schemas/plugin.schema.json:77-80]().

Sources: [schemas/plugin.schema.json:77-80](), [create-plugin/agents/plugin-architect.md:1-6]()

### Commands and Hooks
**Purpose:** `Commands` provide direct interactive invocation triggers, while `Hooks` enable integration with lifecycle events such as transcript changes or stop-hook triggers.
**Format:** Command scripts or hook configurations parsed by runtime loaders [schemas/plugin.schema.json:73-95]().
**Location:** Declared via `commands` and `hooks` properties [schemas/plugin.schema.json:73-76](), [schemas/plugin.schema.json:89-95]().

Sources: [schemas/plugin.schema.json:73-76](), [schemas/plugin.schema.json:89-95]()

### MCP Servers
**Purpose:** External server integrations using the Model Context Protocol to provide the AI model with custom tools, data sources, and APIs [third_party/tailscale/README.md:1-5]().
**Location:** Declared via the `mcpServers` property pointing to a JSON configuration file or object [schemas/plugin.schema.json:114-117]().

Sources: [schemas/plugin.schema.json:114-117](), [third_party/tailscale/README.md:1-5]()

---

## Convention-Over-Configuration and Asset Loading

Cursor loads plugin assets by reading the marketplace registry, locating the target directory, parsing `.cursor-plugin/plugin.json`, and resolving referenced component paths. This pipeline is validated programmatically by `scripts/validate-plugins.mjs` [scripts/validate-plugins.mjs:34-93]().

### Asset Loading and Validation Flow

This second bridge diagram maps high-level validation commands and client loader operations to specific codebase functions and schema files.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        L_CLI[""Developer runs plugin CI validation check""]
        L_CLIENT[""Cursor client boots and loads active plugins""]
    end

    subgraph "CodeEntitySpace"
        SCRIPT[""scripts/validate-plugins.mjs""]
        SCHEMA_M[""schemas/marketplace.schema.json""]
        SCHEMA_P[""schemas/plugin.schema.json""]
        LOADER[""Ajv validation compiler""]
    end

    L_CLI -.->|"triggers execution"| SCRIPT
    SCRIPT -.->|"validates against"| SCHEMA_M
    SCRIPT -.->|"validates against"| SCHEMA_P
    SCRIPT -.->|"compiles schemas via"| LOADER
    L_CLIENT -.->|"reads manifest"| SCHEMA_P
```

Sources: [.github/workflows/validate-plugins.yml:23-24](), [scripts/validate-plugins.mjs:16-26](), [schemas/marketplace.schema.json:1-115](), [schemas/plugin.schema.json:1-118]()

### Manifest and Directory Constraints

1.  **Strict Identification**: The `name` in `plugin.json` must align with the marketplace registry entry and directory source path [scripts/validate-plugins.mjs:87-92]().
2.  **Client Compatibility**: Plugins specify semantic versions and `minClientVersions` to ensure proper feature gating across clients like `cursor`, `grokbot`, and `sand` [schemas/plugin.schema.json:28-31](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9]().
3.  **Component Isolation**: Each plugin encapsulates its own assets, preventing pollution of the global workspace while remaining discoverable through standardized manifest pointers [schemas/plugin.schema.json:73-117]().

Sources: [schemas/plugin.schema.json:28-31](), [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [scripts/validate-plugins.mjs:87-92]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)

</details>



This document provides a high-level overview of the foundational systems that support plugin development, validation, and quality assurance within the `cursor/plugins` repository. These core systems establish structural contracts, automate validation via CI/CD pipelines, guide development through meta-tooling, supply runtime capabilities via the Cursor TypeScript SDK, and support platform integrations like Origin apps.

For detailed information, see the child pages:
- [Plugin Validation System](#2.1)
- [Create-Plugin Meta-System](#2.2)
- [Cursor SDK](#2.3)
- [Origin Apps Platform Skills](#2.4)

---

## 2.1. Plugin Validation System

All plugins and marketplace indexes are strictly governed by JSON schema definitions that enforce structural correctness, versioning constraints, and metadata compliance. Two primary schema files establish these contracts:

| Schema File | Purpose | Validates |
| :--- | :--- | :--- |
| `schemas/plugin.schema.json` | Defines individual plugin manifests | Each plugin's `.cursor-plugin/plugin.json` [schemas/plugin.schema.json:1-196]() |
| `schemas/marketplace.schema.json` | Defines the central registry | `.cursor-plugin/marketplace.json` [schemas/marketplace.schema.json:1-115]() |

The validation process is fully automated via the `scripts/validate-plugins.mjs` script, which loads these schemas using `ajv` and `ajv-formats` [scripts/validate-plugins.mjs:1-26](), checks marketplace entries [scripts/validate-plugins.mjs:34-49](), verifies plugin source directories and manifests [scripts/validate-plugins.mjs:52-85](), and ensures naming consistency and version parity [scripts/validate-plugins.mjs:87-145](). This validation runs automatically on every pull request via GitHub Actions in `.github/workflows/validate-plugins.yml` [.github/workflows/validate-plugins.yml:1-35]().

```mermaid
graph TD
    subgraph "schemas/ [Code Entity Space]"
        PS["plugin.schema.json"]
        MS["marketplace.schema.json"]
        VAL["validate-plugins.mjs"]
    end
    
    subgraph "Manifests [Natural Language Space]"
        MKTP[".cursor-plugin/marketplace.json"]
        P1["plugin-a/.cursor-plugin/plugin.json"]
        P2["plugin-b/.cursor-plugin/plugin.json"]
    end
    
    VAL -->|"compiles against"| PS
    VAL -->|"compiles against"| MS
    PS -->|"validates structure of"| P1
    PS -->|"validates structure of"| P2
    MS -->|"validates structure of"| MKTP
    MKTP -->|"references via source"| P1
    MKTP -->|"references via source"| P2
```

For a deep dive into schema definitions, AJV integration, and the CI/CD pipeline, see [Plugin Validation System](#2.1).

Sources: [schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115](), [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

---

## 2.2. Create-Plugin Meta-System

The `create-plugin` system provides self-hosting meta-tooling that assists developers throughout the entire plugin development lifecycle, from initial scaffolding (`create-plugin-scaffold`) to final quality review (`review-plugin-submission`). 

### Core Components and Workflow
- **`plugin-architect` Agent**: Recommends the optimal component mix and directory layout for new plugin ideas.
- **`create-plugin-scaffold` Skill**: Generates the complete file tree, manifest templates, and base assets in local directories.
- **`plugin-quality-gates` Rule**: Enforces design best practices (such as relative paths and strict frontmatter requirements) during authoring.
- **`review-plugin-submission` Skill**: Performs automated and heuristic audits of plugin bundles for marketplace readiness.

```mermaid
graph LR
    subgraph "Meta-System Components [Code Entity Space]"
        ARCH["plugin-architect.md"]
        SCAF["create-plugin-scaffold/SKILL.md"]
        GATE["plugin-quality-gates.mdc"]
        REV["review-plugin-submission/SKILL.md"]
    end
    
    subgraph "Developer Lifecycle [Natural Language Space]"
        PLAN["Planning Phase"]
        GEN["Generation Phase"]
        EDIT["Authoring Phase"]
        AUDIT["Pre-submission Audit"]
    end
    
    PLAN --> ARCH
    GEN --> SCAF
    EDIT --> GATE
    AUDIT --> REV
    
    SCAF -->|"scaffolds"| P_DIR["~/.cursor/plugins/local/<plugin-name>/"]
```

For comprehensive documentation on scaffolding, agents, quality gates, and the development lifecycle, see [Create-Plugin Meta-System](#2.2).

Sources: [schemas/plugin.schema.json:1-196]()

---

## 2.3. Cursor SDK

The `@cursor/sdk` TypeScript library supplies the runtime foundation for advanced agentic plugins like `orchestrate`. It abstracts low-level communication details and manages complex multi-turn reasoning loops.

### Key Capabilities
- **Invocation Patterns**: Supports high-level one-shot prompting (`Agent.prompt`), explicit session creation and message sending (`Agent.create` + `Agent.send`), and durable session resumption (`Agent.resume`).
- **Runtime & Auth**: Manages local versus cloud execution environments, API authentication tokens, and stream parsing.
- **Model Context Protocol (MCP)**: Configures and provisions external tool servers defined in plugin manifests [schemas/plugin.schema.json:114-117]().

```mermaid
graph TD
    subgraph "Cursor SDK [Code Entity Space]"
        SDK["@cursor/sdk"]
        MCP_CFG["mcpServers"]
        VAR_CFG["variables"]
    end

    subgraph "Execution Contexts [Natural Language Space]"
        LOCAL["Local Runtime"]
        CLOUD["Cloud Runtime"]
        MCP["MCP Tools (GitHub, Slack, etc.)"]
    end

    SDK --> MCP_CFG
    SDK --> VAR_CFG
    
    MCP_CFG -->|"connects to"| MCP
    VAR_CFG -->|"configures"| LOCAL
    VAR_CFG -->|"configures"| CLOUD
```

For detailed usage patterns, error handling, streaming, and integration examples, see [Cursor SDK](#2.3).

Sources: [schemas/plugin.schema.json:96-117]()

---

## 2.4. Origin Apps Platform Skills

The `origin-apps` plugin supplies platform-level integration capabilities for connecting external services and legacy applications into Cursor Origin.

### Key Capabilities
- **`origin-api` Skill**: Routes requests to live Cursor Origin documentation, handles native vs. mirrored repository inspection, validates webhook signatures, and manages permission scopes.
- **`port-github-app-to-origin` Skill**: Inspects third-party source applications, maps specifications, and generates `ORIGIN-PORTING-BRIEF.md` and `ORIGIN-FEEDBACK.md` artifacts.
- **Dual Manifests**: Supports dual Cursor and Claude plugin manifests for cross-platform compatibility.

For detailed documentation on routing, webhook verification, porting workflows, and manifests, see [Origin Apps Platform Skills](#2.4).

Sources: [schemas/plugin.schema.json:1-196]()

---

# Page: Plugin Validation System

# Plugin Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)

</details>



## Purpose and Scope

The Plugin Validation System enforces structural and semantic correctness for all plugins in the marketplace through JSON Schema validation. This system provides automated gate-keeping at CI/CD time, ensuring that only well-formed plugins with valid manifests can be merged into the repository.

This document covers the JSON Schema definitions ([schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115]()), the validation script ([scripts/validate-plugins.mjs:1-154]()), and the GitHub Actions validation pipeline. For development-time validation tools (plugin-quality-gates, review-plugin-submission), see **Create-Plugin Meta-System (2.2)**. For marketplace structure details, see **Marketplace Structure (1.1)**.

Sources: [schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115](), [scripts/validate-plugins.mjs:1-154]()

## Schema Architecture

The validation system uses two JSON Schema documents that define contracts for the marketplace registry and individual plugin manifests. Both schemas are Draft-07 compliant and use AJV for runtime validation.

### Validation Entity Relationship

```mermaid
graph TB
    subgraph "Schema Layer"
        MS["marketplace.schema.json<br/>$id: cursor.com/schemas/cursor-plugin/marketplace.json"]
        PS["plugin.schema.json<br/>$id: cursor.com/schemas/cursor-plugin/plugin.json"]
    end
    
    subgraph "Target Artifacts"
        MKT[".cursor-plugin/marketplace.json<br/>Root registry"]
        CMKT[".claude-plugin/marketplace.json<br/>Claude registry"]
        P1["plugin-dir/.cursor-plugin/plugin.json<br/>Individual plugin manifest"]
        P2["plugin-dir/.claude-plugin/plugin.json<br/>Claude plugin manifest"]
    end
    
    subgraph "Validation Engine"
        AJV["Ajv Schema Validator<br/>+ ajv-formats"]
        VM["validateMarketplace()<br/>Compiled validator"]
        VP["validatePlugin()<br/>Compiled validator"]
    end
    
    MS -->|"compiles to"| VM
    PS -->|"compiles to"| VP
    
    AJV --> VM
    AJV --> VP
    
    VM -->|"validates"| MKT
    VM -->|"validates"| CMKT
    VP -->|"validates"| P1
    VP -->|"validates"| P2
    
    MKT -->|"plugins[].source references"| P1
    CMKT -->|"plugins[].source references"| P2
```

Sources: [schemas/plugin.schema.json:1-7](), [schemas/marketplace.schema.json:1-7](), [scripts/validate-plugins.mjs:16-25]()

### Plugin Schema Structure

The `plugin.schema.json` defines the contract for individual plugin manifests located at `{plugin-dir}/.cursor-plugin/plugin.json` [schemas/plugin.schema.json:1-196]().

#### Required and Optional Fields

| Field | Type | Required | Constraint | Description |
|-------|------|----------|------------|-------------|
| `name` | `string` | ✓ | `^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$` | Kebab-case identifier [schemas/plugin.schema.json:10-15]() |
| `displayName` | `string` | ✗ | - | Human-readable name [schemas/plugin.schema.json:16-19]() |
| `description` | `string` | ✗ | - | Short description [schemas/plugin.schema.json:20-23]() |
| `version` | `string` | ✗ | - | Semantic version [schemas/plugin.schema.json:24-27]() |
| `author` | `object` | ✗ | See `$defs/author` | Author metadata [schemas/plugin.schema.json:32-35]() |
| `publisher` | `string` | ✗ | - | Organization name [schemas/plugin.schema.json:36-40]() |
| `homepage` | `string` | ✗ | `format: uri` | Plugin homepage URL [schemas/plugin.schema.json:41-45]() |
| `repository` | `string` | ✗ | `format: uri` | Source repository URL [schemas/plugin.schema.json:46-50]() |
| `license` | `string` | ✗ | - | SPDX identifier [schemas/plugin.schema.json:51-54]() |
| `logo` | `string` | ✗ | - | Path or URL to logo [schemas/plugin.schema.json:55-58]() |
| `keywords` | `array` | ✗ | `items: string` | Search keywords [schemas/plugin.schema.json:59-63]() |
| `category` | `string` | ✗ | - | Marketplace category [schemas/plugin.schema.json:64-67]() |
| `tags` | `array` | ✗ | `items: string` | Filter tags [schemas/plugin.schema.json:68-72]() |

Sources: [schemas/plugin.schema.json:7-72]()

#### Component References

The schema allows plugins to explicitly reference component files using glob patterns or direct paths via `$defs/stringOrStringArray` [schemas/plugin.schema.json:171-179]().

| Field | Schema Reference | Purpose |
|-------|------------------|---------|
| `commands` | `$defs/stringOrStringArray` | User-invoked command files [schemas/plugin.schema.json:73-76]() |
| `agents` | `$defs/stringOrStringArray` | Agent definition files [schemas/plugin.schema.json:77-80]() |
| `skills` | `$defs/stringOrStringArray` | Skill workflow files [schemas/plugin.schema.json:81-84]() |
| `rules` | `$defs/stringOrStringArray` | Always-applied rule files [schemas/plugin.schema.json:85-88]() |
| `hooks` | `string \| object` | Lifecycle hooks config [schemas/plugin.schema.json:89-95]() |
| `mcpServers` | `$defs/mcpServers` | MCP server configurations [schemas/plugin.schema.json:114-117]() |
| `variables` | `object` | JSON Schema for user-configured plugin variables [schemas/plugin.schema.json:96-113]() |

Sources: [schemas/plugin.schema.json:73-117]()

#### Schema Definitions

```mermaid
graph LR
    subgraph "$defs Reusable Types"
        AUTHOR["author<br/>name: required<br/>email: optional"]
        SORARR["stringOrStringArray<br/>oneOf: string OR array&lt;string&gt;"]
        MCP["mcpServers<br/>oneOf: string OR object OR array&lt;string|object&gt;"]
        SEMVER["semver<br/>Strict semantic version pattern"]
    end
    
    subgraph "Plugin Properties"
        PROP_AUTHOR["author property"]
        PROP_CMDS["commands property"]
        PROP_AGENTS["agents property"]
        PROP_SKILLS["skills property"]
        PROP_RULES["rules property"]
        PROP_MCP["mcpServers property"]
        PROP_MINVER["minClientVersions property"]
    end
    
    AUTHOR -->|"$ref"| PROP_AUTHOR
    SORARR -->|"$ref"| PROP_CMDS
    SORARR -->|"$ref"| PROP_AGENTS
    SORARR -->|"$ref"| PROP_SKILLS
    SORARR -->|"$ref"| PROP_RULES
    MCP -->|"$ref"| PROP_MCP
    SEMVER -->|"$ref"| PROP_MINVER
```

Sources: [schemas/plugin.schema.json:119-195]()

### Marketplace Schema Structure

The `marketplace.schema.json` defines the contract for central registries at `.cursor-plugin/marketplace.json` and `.claude-plugin/marketplace.json` [schemas/marketplace.schema.json:1-115]().

#### Top-Level Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | ✓ | Marketplace identifier [schemas/marketplace.schema.json:10-14]() |
| `owner` | `object` | ✗ | Owner metadata (name, email) [schemas/marketplace.schema.json:15-18]() |
| `metadata` | `object` | ✗ | Arbitrary metadata (e.g., description) [schemas/marketplace.schema.json:19-29]() |
| `plugins` | `array` | ✓ | Array of plugin entries [schemas/marketplace.schema.json:30-34]() |

Sources: [schemas/marketplace.schema.json:9-35]()

#### Plugin Entry Schema

Each entry in the `plugins` array must conform to the `$defs/pluginEntry` schema [schemas/marketplace.schema.json:54-79]():

```mermaid
graph TD
    PE["pluginEntry object"]
    
    PE --> NAME["name: string<br/>required<br/>pattern: ^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$"]
    PE --> SOURCE["source: string<br/>required<br/>minLength: 1"]
    PE --> DESC["description: string<br/>optional"]
    PE --> MINVER["minClientVersions: object<br/>optional"]
    
    NAME -.->|"must match"| PJSON["plugin-dir/.cursor-plugin/plugin.json<br/>name field"]
    SOURCE -.->|"references"| PDIR["plugin-dir/<br/>directory path"]
```

Sources: [schemas/marketplace.schema.json:54-79]()

The `name` field must match the `name` field in the corresponding `plugin.json`, enforced by the validation script [scripts/validate-plugins.mjs:87-92](). The `source` field provides the relative path from the repository root to the plugin directory.

Sources: [schemas/marketplace.schema.json:1-115]()

## Validation Script (`validate-plugins.mjs`)

The [scripts/validate-plugins.mjs:1-154]() script implements the comprehensive validation logic using AJV. It executes multiple validation passes covering marketplace files, plugin schemas, name consistency, and manifest version parity across dual Cursor/Claude directories.

### Validation Phases

```mermaid
sequenceDiagram
    participant Script as "validate-plugins.mjs"
    participant FS as "File System"
    participant AJV as "Ajv Validator"
    participant Exit as "Process Exit"
    
    Note over Script: Phase 1: Cursor Marketplace Validation
    Script->>FS: "loadJSON(marketplacePath)"
    Script->>AJV: "validateMarketplace(marketplace)"
    alt Schema invalid
        AJV-->>Script: "errors array"
        Script->>Exit: "fail() + errors++"
    end
    
    Note over Script: Phase 2: Cursor Plugin Iteration
    loop For each entry in marketplace.plugins
        Script->>FS: "existsSync(pluginDir)"
        Script->>FS: "loadJSON(pluginJsonPath)"
        Script->>AJV: "validatePlugin(pluginJson)"
        alt Validation or Name Mismatch
            Script->>Exit: "fail()"
        end
    end
    
    Note over Script: Phase 3: Claude Marketplace & Version Parity
    loop For each entry in claudeMarketplace.plugins
        Script->>FS: "loadJSON(.claude-plugin/plugin.json)"
        Script->>Exit: "Check name match"
    end
    
    loop For each resolved plugin source
        Script->>FS: "Compare version across manifest paths"
        alt Version mismatch across manifests
            Script->>Exit: "fail()"
        end
    end
    
    Note over Script: Final Reporting
    alt errors > 0
        Script->>Exit: "process.exit(1)"
    else errors == 0
        Script->>Exit: "process.exit(0)"
    end
```

Sources: [scripts/validate-plugins.mjs:34-154]()

### AJV Configuration

The script initializes AJV with format validation enabled:
- **AJV options:** `{ allErrors: true }` [scripts/validate-plugins.mjs:21]() to collect all validation errors simultaneously.
- **Format validation:** `addFormats(ajv)` from `ajv-formats` [scripts/validate-plugins.mjs:7-22]() for `uri` and `email` checks.
- **Compiled validators:** `validateMarketplace` and `validatePlugin` compiled once via `ajv.compile()` [scripts/validate-plugins.mjs:24-25]().

Sources: [scripts/validate-plugins.mjs:7-25]()

### Phase 1 & 2: Marketplace and Plugin Validation

1. **Cursor Marketplace:** Validates `.cursor-plugin/marketplace.json` against `marketplace.schema.json` [scripts/validate-plugins.mjs:35-49]().
2. **Plugin Manifests:** Iterates over entries, verifying that source directories and `.cursor-plugin/plugin.json` exist and validate successfully against `plugin.schema.json` [scripts/validate-plugins.mjs:52-85]().
3. **Name Consistency:** Ensures `pluginJson.name === entry.name` for Cursor marketplace entries [scripts/validate-plugins.mjs:87-92]().

Sources: [scripts/validate-plugins.mjs:35-93]()

### Phase 3: Claude Marketplace and Version Parity

1. **Claude Marketplace:** If `.claude-plugin/marketplace.json` exists, validates each entry against `.claude-plugin/plugin.json` name conventions [scripts/validate-plugins.mjs:95-117]().
2. **Version Consistency:** Gathers all manifest paths (`.cursor-plugin/plugin.json`, `.claude-plugin/plugin.json`, `plugin.json`) across discovered sources and asserts that all present manifests share identical semantic version numbers [scripts/validate-plugins.mjs:119-145]().

Sources: [scripts/validate-plugins.mjs:95-145]()

### Error Accumulation and Exit

The script maintains an error counter via `fail(message)` [scripts/validate-plugins.mjs:29-32](), logging all errors before terminating with `process.exit(1)` if `errors > 0` or `process.exit(0)` on success [scripts/validate-plugins.mjs:147-154]().

Sources: [scripts/validate-plugins.mjs:27-32](), [scripts/validate-plugins.mjs:147-154]()

## CI/CD Integration (`validate-plugins.yml`)

The validation workflow at [.github/workflows/validate-plugins.yml:1-35]() runs on pull requests touching marketplace files, manifests, schemas, or script utilities.

### Workflow Steps

```mermaid
graph TB
    PR["Pull Request Created<br/>Modifies plugin/schema files"]
    
    subgraph "GitHub Actions: validate job"
        CHECKOUT["actions/checkout@v4<br/>Clone repository"]
        SETUP["actions/setup-node@v4<br/>Node.js 22"]
        INSTALL["npm install --no-save<br/>ajv ajv-formats fast-check@4.5.3"]
        VALIDATE["node scripts/validate-plugins.mjs"]
        HARNESS["node scripts/generate-pstack-harness-trees.mjs --check"]
        TEST["node --test pstack/skills/*/scripts/test/*.test.ts"]
    end
    
    PASS["✓ Validation Passed<br/>PR ready to merge"]
    FAIL["✗ Validation Failed<br/>PR blocked"]
    
    PR --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> VALIDATE
    VALIDATE --> HARNESS
    HARNESS --> TEST
    
    TEST -->|"exit 0"| PASS
    TEST -->|"nonzero exit"| FAIL
```

Sources: [.github/workflows/validate-plugins.yml:1-35]()

The job runs on `ubuntu-latest` using Node 22 [.github/workflows/validate-plugins.yml:17-23]() and installs dependencies (`ajv`, `ajv-formats`, `fast-check@4.5.3`) with `--no-save` [.github/workflows/validate-plugins.yml:26](). It executes plugin validation, harness tree checks, and pstack skill unit tests [.github/workflows/validate-plugins.yml:28-35]().

Sources: [.github/workflows/validate-plugins.yml:1-35]()

## Validation Error Types

### Schema Violation Errors

| Error Type | Example | Cause |
|------------|---------|-------|
| Missing required field | `/ : must have required property 'name'` | Plugin manifest missing required `name` field [schemas/plugin.schema.json:7]() |
| Invalid pattern | `/name : must match pattern "^[a-z0-9]..."` | Plugin name contains uppercase or invalid chars [schemas/plugin.schema.json:13]() |
| Invalid format | `/homepage : must match format "uri"` | Homepage field is not a valid URI [schemas/plugin.schema.json:43]() |
| Additional property | `/ : must NOT have additional properties: "extraField"` | Unknown field in manifest [schemas/plugin.schema.json:8]() |
| Type mismatch | `/version : must be string` | Field has wrong type [schemas/plugin.schema.json:25]() |

Sources: [schemas/plugin.schema.json:7-45](), [scripts/validate-plugins.mjs:46-48](), [scripts/validate-plugins.mjs:76-84]()

### Structural and Parity Errors

| Error Type | Failure Message | Check |
|------------|-----------------|-------|
| Missing marketplace | `.cursor-plugin/marketplace.json not found` | File existence check [scripts/validate-plugins.mjs:37-40]() |
| Missing source directory | `source directory "plugin-dir" does not exist` | Directory existence check [scripts/validate-plugins.mjs:57-62]() |
| Missing plugin manifest | `missing .cursor-plugin/plugin.json in "plugin-dir"` | File existence check [scripts/validate-plugins.mjs:65-70]() |
| Name mismatch | `marketplace name does not match plugin.json name` | Cross-reference validation [scripts/validate-plugins.mjs:87-92]() |
| Version mismatch | `manifest versions differ:` | Parity check across `.cursor-plugin` and `.claude-plugin` [scripts/validate-plugins.mjs:139-144]() |

Sources: [scripts/validate-plugins.mjs:37-40](), [scripts/validate-plugins.mjs:57-70](), [scripts/validate-plugins.mjs:87-92](), [scripts/validate-plugins.mjs:139-144]()

Sources: [schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115](), [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

---

# Page: Create-Plugin Meta-System

# Create-Plugin Meta-System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create-plugin/.cursor-plugin/plugin.json](create-plugin/.cursor-plugin/plugin.json)
- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)

</details>



## Purpose and Scope

The `create-plugin` meta-system is a specialized Cursor plugin designed to facilitate the creation, validation, and submission of other Cursor plugins. It acts as the primary authoring toolkit for the `cursor/plugins` repository, providing a structured approach to scaffolding and quality control.

This page documents:
- The meta-plugin architecture and its core components.
- The `plugin-architect` agent for design-phase planning.
- Scaffolding workflows via the `create-plugin-scaffold` skill.
- Continuous quality enforcement through the `plugin-quality-gates` rule.
- The pre-submission audit process via the `review-plugin-submission` skill.

Sources: [create-plugin/.cursor-plugin/plugin.json:1-5](), [create-plugin/CHANGELOG.md:1-7]()

---

## Meta-Plugin Architecture

The `create-plugin` plugin follows the standard Cursor plugin contract while providing tools that manipulate that same contract for other plugins.

### Plugin Manifest

The system is defined by its manifest, which categorizes it as a developer tool.

| Field | Value |
|-------|-------|
| `name` | `create-plugin` |
| `displayName` | `Create Plugin` |
| `version` | `1.0.0` |
| `category` | `developer-tools` |
| `tags` | `meta`, `authoring`, `templates` |

Sources: [create-plugin/.cursor-plugin/plugin.json:1-29]()

### Component Mix

The system orchestrates primary entities to manage the development lifecycle:

| Entity | Code Symbol | Role |
|--------|-------------|------|
| **Agent** | `plugin-architect` | High-level design and component selection. |
| **Skill** | `create-plugin-scaffold` | Filesystem operations and boilerplate generation. |
| **Rule** | `plugin-quality-gates` | Real-time validation during the authoring process. |
| **Skill** | `review-plugin-submission` | Final audit before marketplace submission. |

Sources: [create-plugin/.cursor-plugin/plugin.json:26-28](), [create-plugin/agents/plugin-architect.md:2-3](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:2-3](), [create-plugin/rules/plugin-quality-gates.mdc:2-3](), [create-plugin/skills/review-plugin-submission/SKILL.md:2-3]()

### Architectural Data Flow

The following diagram maps the natural language phases of plugin development to the specific code entities in the `create-plugin` system.

**Plugin Lifecycle Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Lifecycle)"
        PHASE_PLAN["Planning Phase"]
        PHASE_SCAF["Scaffolding Phase"]
        PHASE_DEV["Development Phase"]
        PHASE_AUDIT["Audit Phase"]
    end

    subgraph "Code Entity Space (create-plugin/)"
        AGENT_ARCH["Agent: plugin-architect"]
        SKILL_SCAF["Skill: create-plugin-scaffold"]
        RULE_GATE["Rule: plugin-quality-gates"]
        SKILL_REV["Skill: review-plugin-submission"]
        MANIFEST["File: .cursor-plugin/plugin.json"]
    end

    PHASE_PLAN -.-> AGENT_ARCH
    PHASE_SCAF -.-> SKILL_SCAF
    PHASE_DEV -.-> RULE_GATE
    PHASE_AUDIT -.-> SKILL_REV

    AGENT_ARCH -->|"proposes"| MANIFEST
    SKILL_SCAF -->|"writes"| MANIFEST
    RULE_GATE -->|"validates"| MANIFEST
    SKILL_REV -->|"audits"| MANIFEST
```

Sources: [create-plugin/agents/plugin-architect.md:16-22](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:29-55](), [create-plugin/rules/plugin-quality-gates.mdc:6-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:12-35]()

---

## Design and Scaffolding

### Plugin Architect Agent
The `plugin-architect` is a design-focused agent used to determine the minimal viable component set for a new plugin. It prevents over-engineering by recommending only necessary components (`rules`, `skills`, `agents`, `commands`, `hooks`, `mcpServers`). 

**Key Workflow Steps:**
1. Clarify plugin goal, users, and expected outcomes [create-plugin/agents/plugin-architect.md:18-18]().
2. Recommend component mix based on need [create-plugin/agents/plugin-architect.md:19-19]().
3. Propose directory layout and manifest shape, defaulting output to `~/.cursor/plugins/local/<plugin-name>/` [create-plugin/agents/plugin-architect.md:20-20]().
4. Flag potential discoverability or metadata issues early [create-plugin/agents/plugin-architect.md:21-21]().
5. Return a concrete implementation checklist [create-plugin/agents/plugin-architect.md:22-22]().

Sources: [create-plugin/agents/plugin-architect.md:1-28]()

### Create Plugin Scaffold Skill
The `create-plugin-scaffold` skill performs the physical creation of the plugin. By default, it targets `~/.cursor/plugins/local/<plugin-name>/` to ensure the new plugin is immediately available to Cursor without an install step. 

**Scaffolding Process:**
- **Validation:** Ensures the name is `lowercase kebab-case` and starts/ends with alphanumeric characters [create-plugin/skills/create-plugin-scaffold/SKILL.md:31-31]().
- **Base Files:** Creates `.cursor-plugin/plugin.json`, `README.md`, `LICENSE`, and optional `CHANGELOG.md` [create-plugin/skills/create-plugin-scaffold/SKILL.md:36-40]().
- **Components:** Generates directories for `skills/`, `rules/`, `agents/`, and `commands/`, populating them with files containing valid frontmatter [create-plugin/skills/create-plugin-scaffold/SKILL.md:45-49]().
- **Marketplace Wiring:** If part of a multi-plugin repo using `.cursor-plugin/marketplace.json`, it adds a new plugin entry with source and metadata [create-plugin/skills/create-plugin-scaffold/SKILL.md:50-53]().

Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70]()

---

## Quality Gates and Validation

The system employs a two-tier validation strategy: continuous linting and a final submission audit.

### Continuous Validation: Plugin Quality Gates
The `plugin-quality-gates` rule is configured with `alwaysApply: true`. It enforces constraints during active development:
- **Manifest Existence:** Ensures `.cursor-plugin/plugin.json` exists with a valid name [create-plugin/rules/plugin-quality-gates.mdc:10-10]().
- **Path Integrity:** No absolute paths or parent traversal (`..`) [create-plugin/rules/plugin-quality-gates.mdc:11-11]().
- **Metadata Alignment:** Component paths in `plugin.json` must match real files and folders [create-plugin/rules/plugin-quality-gates.mdc:12-12]().
- **Frontmatter:** All markdown components (rules, skills, agents, commands) must have valid YAML frontmatter [create-plugin/rules/plugin-quality-gates.mdc:13-13]().
- **Default Location:** Saves new plugins to `~/.cursor/plugins/local/<plugin-name>/` by default [create-plugin/rules/plugin-quality-gates.mdc:15-15]().

Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15]()

### Final Audit: Review Plugin Submission
The `review-plugin-submission` skill is the final gate before a plugin is considered marketplace-ready. It audits the entire directory for consistency and metadata completeness.

**Submission Audit Workflow**
```mermaid
graph TD
    subgraph "Skill: review-plugin-submission"
        V_MANIFEST["Validate Manifest<br/>(.cursor-plugin/plugin.json)"]
        V_DISCOVERY["Verify Discoverability<br/>(skills/, rules/, agents/, etc.)"]
        V_METADATA["Verify Component Metadata<br/>(YAML frontmatter)"]
        V_REPO["Verify Marketplace Entry<br/>(.cursor-plugin/marketplace.json)"]
        V_DOCS["Verify Documentation<br/>(README.md & Assets)"]
    end

    V_MANIFEST --> V_DISCOVERY
    V_DISCOVERY --> V_METADATA
    V_METADATA --> V_REPO
    V_REPO --> V_DOCS

    V_DOCS --> REPORT["Output: Pass/Fail Report"]
```

**Audit Criteria:**
- **Manifest:** Validates `name` format and coherence of metadata (`description`, `version`, `author`, `license`) [create-plugin/skills/review-plugin-submission/SKILL.md:14-17]().
- **Discoverability:** Verifies components exist in standard paths (`skills/*/SKILL.md`, `rules/`, `agents/`, `commands/`, `hooks/hooks.json`, `mcp.json`) [create-plugin/skills/review-plugin-submission/SKILL.md:18-24]().
- **Metadata:** Checks for required `name` and `description` in frontmatter for skills, rules, agents, and commands [create-plugin/skills/review-plugin-submission/SKILL.md:25-28]().
- **Marketplace:** Ensures unique names and resolvable sources in `marketplace.json` for multi-plugin repositories [create-plugin/skills/review-plugin-submission/SKILL.md:29-31]().

Sources: [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## Typical Lifecycle Flow

The `create-plugin` system guides a developer through a standard authoring loop:

1. **Initialize:** Use the `create-plugin-scaffold` skill with a name and purpose to build the directory structure and manifest [create-plugin/skills/create-plugin-scaffold/SKILL.md:8-18]().
2. **Architect:** Use the `plugin-architect` agent to refine the component mix and layout [create-plugin/agents/plugin-architect.md:12-15]().
3. **Implement:** Author components while `plugin-quality-gates` monitors for manifest and path validity [create-plugin/rules/plugin-quality-gates.mdc:6-15]().
4. **Audit:** Run `review-plugin-submission` to generate a pass/fail report before publishing [create-plugin/skills/review-plugin-submission/SKILL.md:8-13]().

Sources: [create-plugin/agents/plugin-architect.md:1-28](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

# Page: Cursor SDK

# Cursor SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orchestrate/skills/orchestrate/references/dispatcher.md](orchestrate/skills/orchestrate/references/dispatcher.md)
- [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts)
- [orchestrate/skills/orchestrate/scripts/bun.lock](orchestrate/skills/orchestrate/scripts/bun.lock)
- [orchestrate/skills/orchestrate/scripts/cli/task.ts](orchestrate/skills/orchestrate/scripts/cli/task.ts)
- [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts](orchestrate/skills/orchestrate/scripts/core/agent-manager.ts)
- [orchestrate/skills/orchestrate/scripts/models.ts](orchestrate/skills/orchestrate/scripts/models.ts)
- [orchestrate/skills/orchestrate/scripts/package.json](orchestrate/skills/orchestrate/scripts/package.json)

</details>



The Cursor SDK (`@cursor/sdk`) is a TypeScript library that allows developers to run Cursor agents programmatically. It provides a unified interface for both **local** (running on a user's machine against local files) and **cloud** (running on Cursor-hosted infrastructure against a cloned repository) runtimes [orchestrate/skills/orchestrate/scripts/bun.lock:8-8](). 

The SDK is used across plugins like `orchestrate` and custom workflows to build CI pipelines, automated code review bots, scheduled triage scripts, and backend services that leverage agentic workflows [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-188]().

Sources: [orchestrate/skills/orchestrate/scripts/bun.lock:8-8](), [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-188]()

---

## The Three Invocation Patterns

Almost every SDK integration collapses to one of three shapes. Pick the one that fits the job, don't mix them.

### 1. `Agent.prompt(...)` — One-Shot
Used for fire-and-forget scripts, GitHub Actions steps, or any "send this prompt, get a result, exit" flow. No streaming, no follow-ups, no cleanup to remember [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143]().

```typescript
import { Agent } from "@cursor/sdk";

const result = await Agent.prompt("Refactor src/utils.ts for readability", {
  apiKey: process.env.CURSOR_API_KEY!,
  model: { id: "composer-2" },
  local: { cwd: process.cwd() },
});
console.log(result.status, result.result);
```

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143]()

### 2. `Agent.create(...)` + `agent.send(...)` — Durable with Follow-Ups
Used when you need streaming, multi-turn conversation, or lifecycle operations (cancel, status listener). This is the shape of cloud kickoff routines and orchestrate workers [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-188](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]().

```typescript
import { Agent } from "@cursor/sdk";

const agent = Agent.create({
  apiKey: process.env.CURSOR_API_KEY!,
  model: { id: "composer-2" },
  local: { cwd: process.cwd() },
});

try {
  const run = await agent.send("Find the bug in src/auth.ts");
  for await (const event of run.stream()) {
    if (event.type === "assistant") {
      for (const block of event.message.content) {
        if (block.type === "text") process.stdout.write(block.text);
      }
    }
  }
  const result = await run.wait();

  // Follow-up keeps full conversation context.
  const run2 = await agent.send("Now write a regression test for it");
  await run2.wait();
} finally {
  await agent[Symbol.asyncDispose]();
}
```

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-188](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]()

### 3. `Agent.resume(...)` — Pick Up an Existing Agent Later
Allows resuming an agent across process boundaries using its persisted identifier [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-167]().

```typescript
const agent = Agent.resume(previousAgentId, {
  apiKey: process.env.CURSOR_API_KEY!,
  model: { id: "composer-2" },
  local: { cwd: process.cwd() },
});
const run = await agent.send("Also update the changelog");
await run.wait();
```

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-167]()

---

## Runtime Selection & Routing Architecture

The SDK abstracts the underlying execution environment, enabling identical agent prompt patterns to target local working directories or remote sandboxed VMs [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-181]().

Title: SDK Runtime Routing Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User wants to refactor local or cloud code"]
    end

    subgraph "CodeEntitySpace"
        SDK["@cursor/sdk"]
        AgentCreate["Agent.create(options)"]
        LocalExec["LocalExecutor"]
        CloudExec["CloudExecutor"]
        
        SDK --> AgentCreate
        AgentCreate -->|"options.local"| LocalExec
        AgentCreate -->|"options.cloud"| CloudExec
        
        LocalExec -->|"reads/writes"| FS["LocalFilesystemCwd"]
        CloudExec -->|"clones"| VM["CursorLinuxVM"]
        VM -->|"pushes"| GH["GitHubPR"]
    end

    UserIntent -.-> SDK
```

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-181]()

---

## Authentication

The SDK accepts API keys, working for local and cloud runtimes [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:187-193]():

| Key Kind | Source | When to Use |
| :--- | :--- | :--- |
| **User API key** | `CURSOR_API_KEY` environment variable [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143]() | Dev tools, personal scripts, running as a specific user [orchestrate/skills/orchestrate/references/dispatcher.md:40-40]() |
| **Team service-account key** | Shared CI environment or explicit passing [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:187-193]() | Shared CI, backend services, headless automation |

Priority order for key resolution:
1. `apiKey` passed explicitly to options objects (`Agent.create`, `Agent.prompt`, `Agent.resume`) [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-174]().
2. `process.env.CURSOR_API_KEY` [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-141]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:187-193](), [orchestrate/skills/orchestrate/references/dispatcher.md:38-41]()

---

## Streaming and Lifecycle

Consuming real-time execution events is achieved via `run.stream()` and monitored via state management [orchestrate/skills/orchestrate/scripts/cli/task.ts:188-189](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]().

Title: Agent Execution and Stream Lifecycle
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User requests task execution"]
    end

    subgraph "CodeEntitySpace"
        AgentSend["agent.send(prompt)"]
        RunObj["RunHandle"]
        StreamIter["for await (event of run.stream())"]
        RunWait["run.wait()"]
        Result["RunResult"]

        AgentSend --> RunObj
        RunObj --> StreamIter
        RunObj --> RunWait
        RunWait --> Result
    end

    UserPrompt -.-> AgentSend
```

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:188-189](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]()

---

## Model Context Protocol (MCP) Configuration

MCP servers supply agents with external tool capabilities. The SDK supports `stdio` and `http`/`sse` transports across both runtimes. Model resolution and selection are handled via helper utilities like `resolveModelSelection` and `MODEL_CATALOG` [orchestrate/skills/orchestrate/scripts/models.ts:23-183]().

```typescript
export interface ModelProfile {
  slug: string;
  selection: ModelSelection;
  summary: string;
  strengths: string[];
  speed: "fast" | "medium" | "slow";
  use: string;
  defaultFor?: TaskType[];
}
```

- **Model Catalog Integration:** Models such as `claude-opus-4-8` and `gpt-5.5-high-fast` map specific reasoning parameters to canonical SDK selections [orchestrate/skills/orchestrate/scripts/models.ts:25-75]().
- **Persistence Across Resumes:** Inline `mcpServers` must be re-passed across `Agent.resume()` calls.

Sources: [orchestrate/skills/orchestrate/scripts/models.ts:1-183]()

---

## Advanced Features

- **Sub-agents:** Defined via the `agents` option in `AgentOptions`.
- **Artifacts:** Cloud agents can produce downloadable artifacts retrieved via agent methods.
- **Inspection:** `Agent.listRuns(...)`, `Agent.getRun(...)`, and run cancellation support inspection and control [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]().

Sources: [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]()

---

## Error Handling

The SDK separates startup failures from execution failures, handling task statuses and connection states via structured error checks [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]().

| Error Category | Mechanism | Handling Strategy |
| :--- | :--- | :--- |
| **Startup Errors** | Throws `CursorAgentError` subclasses | Check retryability and authentication state [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143]() |
| **Execution Failures** | Returns `RunResult` with `status: "error"` or `status: "cancelled"` [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]() | Inspect run conversation history and cancel invalid runs [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]() |

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:139-143](), [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:117-128]()

---

## Integration Patterns for CI, Webhooks, and Scheduled Jobs

### 1. GitHub Action: Automated Code Review on PRs
Cloud-based agents clone the PR branch, review code correctness, and post review comments inline using integrations like Slack and GitHub MCP servers [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:63-136](), [orchestrate/skills/orchestrate/references/dispatcher.md:43-50]().

### 2. Scheduled Triage: Cron-Driven Cloud Runs with Resume
Maintains conversation state across cron ticks by persisting `agentId` and resuming the agent to triage newly opened items [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-167]().

### 3. Backend Service: User-Scoped Agents behind HTTP API
Backend routers maintain a mapping of user sessions to durable agent IDs, invoking `Agent.resume()` or creating new user-bound instances per request [orchestrate/skills/orchestrate/scripts/cli/task.ts:173-197]().

Sources: [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:63-136](), [orchestrate/skills/orchestrate/references/dispatcher.md:43-50](), [orchestrate/skills/orchestrate/scripts/cli/task.ts:149-197]()

---

# Page: Origin Apps Platform Skills

# Origin Apps Platform Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [origin-apps/.claude-plugin/plugin.json](origin-apps/.claude-plugin/plugin.json)
- [origin-apps/.cursor-plugin/plugin.json](origin-apps/.cursor-plugin/plugin.json)
- [origin-apps/CHANGELOG.md](origin-apps/CHANGELOG.md)
- [origin-apps/README.md](origin-apps/README.md)
- [origin-apps/plugin.json](origin-apps/plugin.json)
- [origin-apps/skills/origin-api/SKILL.md](origin-apps/skills/origin-api/SKILL.md)
- [origin-apps/skills/port-github-app-to-origin/SKILL.md](origin-apps/skills/port-github-app-to-origin/SKILL.md)
- [origin-apps/skills/port-github-app-to-origin/references/brief.md](origin-apps/skills/port-github-app-to-origin/references/brief.md)

</details>



The `origin-apps` plugin provides foundational platform skills for building, interacting with, and migrating applications to **Cursor Origin**, Cursor's native code forge [origin-apps/README.md:1-8](). This LEAF page details the architecture of the `origin-apps` plugin, its dual-manifest packaging structure, the implementation and routing mechanics of the `origin-api` skill, and the systematic analysis pipeline executed by the `port-github-app-to-origin` skill.

---

## 1. Dual Manifest Architecture and Packaging

The `origin-apps` plugin conforms to universal multi-forge agent plugin specifications while providing dedicated manifests for Cursor and Claude Code environments [origin-apps/README.md:4-7](). 

The root manifest `origin-apps/plugin.json` defines general plugin metadata, licensing (MIT), keywords, and agent-plugins schema [origin-apps/plugin.json:1-20](). For Cursor-specific loading, `origin-apps/.cursor-plugin/plugin.json` specifies UI metadata, categorization (`developer-tools`), tags, and the relative skills directory pointer (`./skills/`) [origin-apps/.cursor-plugin/plugin.json:1-29](). For Claude Code and portable agent environments, `origin-apps/.claude-plugin/plugin.json` mirrors this structure [origin-apps/.claude-plugin/plugin.json:1-20](). Finally, the central registry at `.claude-plugin/marketplace.json` indexes the plugin via its relative local source path [/.claude-plugin/marketplace.json:1-14]().

### Diagram: Marketplace to Manifest Code Entities
```mermaid
graph TD
    Marketplace[".claude-plugin/marketplace.json"] -->|indexes| RootManifest["origin-apps/plugin.json"]
    RootManifest --> CursorManifest["origin-apps/.cursor-plugin/plugin.json"]
    RootManifest --> ClaudeManifest["origin-apps/.claude-plugin/plugin.json"]
    CursorManifest --> SkillsDir["origin-apps/skills/"]
    ClaudeManifest --> SkillsDir
    SkillsDir --> OriginApiSkill["origin-api/SKILL.md"]
    SkillsDir --> PortSkill["port-github-app-to-origin/SKILL.md"]

    style Marketplace fill:#fff,stroke:#000,stroke-width:1px
    style RootManifest fill:#fff,stroke:#000,stroke-width:1px
    style CursorManifest fill:#fff,stroke:#000,stroke-width:1px
    style ClaudeManifest fill:#fff,stroke:#000,stroke-width:1px
    style SkillsDir fill:#fff,stroke:#000,stroke-width:1px
    style OriginApiSkill fill:#fff,stroke:#000,stroke-width:1px
    style PortSkill fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [/.claude-plugin/marketplace.json:1-14](), [origin-apps/plugin.json:1-20](), [origin-apps/.cursor-plugin/plugin.json:1-29](), [origin-apps/.claude-plugin/plugin.json:1-20](), [origin-apps/README.md:1-45]()

---

## 2. The `origin-api` Skill

The `origin-api` skill (`origin-apps/skills/origin-api/SKILL.md`) acts as an intelligent router for queries regarding the Cursor Origin API, webhooks, authentication, and endpoint contracts [origin-apps/skills/origin-api/SKILL.md:1-12](). 

### Routing and Live Spec Access
Rather than relying on static memory for endpoint signatures or response payloads, the skill mandates fetching from live documentation residing at `https://cursor.com/docs/api/origin/` [origin-apps/skills/origin-api/SKILL.md:16-23]():
* `llms.txt`: Acts as the primary section index [origin-apps/skills/origin-api/SKILL.md:20-21]().
* `openapi.yaml`: Provides the OpenAPI contract containing extensions such as `x-origin-scopes` and `x-origin-webhook-events` [origin-apps/skills/origin-api/SKILL.md:22-23]().
* `llms-full.txt`: Contains the entire reference in a single document [origin-apps/skills/origin-api/SKILL.md:23]().

Because full specifications exceed optimal context windows, agents are instructed to cache specs locally outside working repositories when performing deep operations, using section headings and annotations to isolate relevant blocks [origin-apps/skills/origin-api/SKILL.md:26-30]().

### Core Rules Enforced by `origin-api`
1. **Native vs. Mirrored Repositories**: Repositories on Origin are either native (created directly on Origin, granting full scopes and write permissions) or GitHub mirrors. On mirrors, write actions, default branch modifications, and pull request merges return `403` errors, and only metadata/contents reads are permitted [origin-apps/skills/origin-api/SKILL.md:34-40]().
2. **Event Subscriptions**: Only `installation.*` webhook events arrive implicitly; all other events require explicit subscription, failing silently rather than throwing configuration errors [origin-apps/skills/origin-api/SKILL.md:41-42]().
3. **Webhook Verification**: Webhooks must verify signatures against the raw body *before* parsing, deduplicate using the delivery ID, acknowledge with a `2xx` response, and execute asynchronously [origin-apps/skills/origin-api/SKILL.md:43-45](). Origin signs a unique digest incompatible with generic Standard Webhooks verifiers [origin-apps/skills/origin-api/SKILL.md:44-45]().
4. **Scope Derivation**: App scopes must be computed dynamically as the union of `x-origin-scopes.scopes` across all operations invoked by the application [origin-apps/skills/origin-api/SKILL.md:46-47]().
5. **Opaque Identifiers**: Pagination tokens and resource IDs must be treated as opaque strings without client-side parsing [origin-apps/skills/origin-api/SKILL.md:48-49]().

### Diagram: Origin API Skill Routing Flow
```mermaid
graph TD
    UserQuery["User Query on Origin API"] --> LoadSkill["origin-api/SKILL.md"]
    LoadSkill --> FetchIndex["Fetch https://cursor.com/docs/api/origin/llms.txt"]
    FetchIndex --> SelectSection{"Target Identified?"}
    SelectSection -->|Single Endpoint| FetchSub["Fetch Specific Section"]
    SelectSection -->|Porting/Full Review| LocalCache["Save openapi.yaml & llms-full.txt Locally"]
    
    LocalCache --> CheckRules["Apply Origin Core Rules"]
    CheckRules --> NativeMirror["1. Native vs Mirror Check"]
    CheckRules --> SubCheck["2. Event Subscriptions"]
    CheckRules --> SigCheck["3. Raw Body Signature Verify"]
    CheckRules --> ScopeCheck["4. Scope Union Calculation"]

    style UserQuery fill:#fff,stroke:#000,stroke-width:1px
    style LoadSkill fill:#fff,stroke:#000,stroke-width:1px
    style FetchIndex fill:#fff,stroke:#000,stroke-width:1px
    style SelectSection fill:#fff,stroke:#000,stroke-width:1px
    style FetchSub fill:#fff,stroke:#000,stroke-width:1px
    style LocalCache fill:#fff,stroke:#000,stroke-width:1px
    style CheckRules fill:#fff,stroke:#000,stroke-width:1px
    style NativeMirror fill:#fff,stroke:#000,stroke-width:1px
    style SubCheck fill:#fff,stroke:#000,stroke-width:1px
    style SigCheck fill:#fff,stroke:#000,stroke-width:1px
    style ScopeCheck fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [origin-apps/skills/origin-api/SKILL.md:1-50]()

---

## 3. The `port-github-app-to-origin` Skill

The `port-github-app-to-origin` skill (`origin-apps/skills/port-github-app-to-origin/SKILL.md`) executes an automated source-inspection and porting-feasibility analysis for existing GitHub Apps [origin-apps/skills/port-github-app-to-origin/SKILL.md:1-12](). 

### Source Inspection Protocol
When executed inside a target application codebase, the skill systematically inventories [origin-apps/skills/port-github-app-to-origin/SKILL.md:16-50]():
* **Manifests & Infrastructure**: Declared permissions, event subscriptions, and webhook configurations [origin-apps/skills/port-github-app-to-origin/SKILL.md:34-35]().
* **Webhook Handlers**: Event payloads, fields read (including logging-only fields), and signature verification routines [origin-apps/skills/port-github-app-to-origin/SKILL.md:36-37, 44-45]().
* **API Invocations**: REST and GraphQL calls, parameters, pagination loops, and retry mechanisms [origin-apps/skills/port-github-app-to-origin/SKILL.md:38-40]().
* **Authentication & Git Operations**: JWT algorithms, installation ID resolution, token caching, user sign-in flows, and clone/push operations [origin-apps/skills/port-github-app-to-origin/SKILL.md:41-43]().
* **Framework Dependencies**: Underlying abstractions from Probot, Octokit, or app-auth libraries [origin-apps/skills/port-github-app-to-origin/SKILL.md:46-49]().

### Spec Mapping Mechanics
The skill cross-references inspected code constructs against the live Origin OpenAPI specification using specialized markers [origin-apps/skills/port-github-app-to-origin/SKILL.md:51-66]():
* `x-origin-scopes:` maps operations to required permission scopes [origin-apps/skills/port-github-app-to-origin/SKILL.md:59-60]().
* `x-origin-webhook-events:` associates payload schemas with event delivery slugs [origin-apps/skills/port-github-app-to-origin/SKILL.md:61-62]().
* Section headers (`### <Endpoint name>`) in `llms-full.txt` define dotted path property mappings [origin-apps/skills/port-github-app-to-origin/SKILL.md:63-65]().

### Diagram: Porting Analysis Pipeline Code Entities
```mermaid
graph TD
    SourceCode["App Source Code Repository"] --> Inspect["port-github-app-to-origin Inspection"]
    Inspect --> Extract["Extract Handlers, REST/GraphQL, Auth, Deps"]
    Extract --> SaveSpecs["Download & Cache openapi.yaml & llms-full.txt"]
    SaveSpecs --> MapSpec["Map Code Calls to Origin Spec"]
    
    MapSpec --> ScopeMapping["x-origin-scopes Union"]
    MapSpec --> EventMapping["x-origin-webhook-events Slugs"]
    MapSpec --> GapAnalysis["Identify Missing Fields / Gaps"]

    GapAnalysis --> GenBrief["Generate ORIGIN-PORTING-BRIEF.md"]
    GapAnalysis --> GenFeedback["Generate ORIGIN-FEEDBACK.md"]

    style SourceCode fill:#fff,stroke:#000,stroke-width:1px
    style Inspect fill:#fff,stroke:#000,stroke-width:1px
    style Extract fill:#fff,stroke:#000,stroke-width:1px
    style SaveSpecs fill:#fff,stroke:#000,stroke-width:1px
    style MapSpec fill:#fff,stroke:#000,stroke-width:1px
    style ScopeMapping fill:#fff,stroke:#000,stroke-width:1px
    style EventMapping fill:#fff,stroke:#000,stroke-width:1px
    style GapAnalysis fill:#fff,stroke:#000,stroke-width:1px
    style GenBrief fill:#fff,stroke:#000,stroke-width:1px
    style GenFeedback fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [origin-apps/skills/port-github-app-to-origin/SKILL.md:1-99](), [origin-apps/skills/port-github-app-to-origin/references/brief.md:1-127]()

---

## 4. Output Artefacts: Brief and Feedback Generation

The `port-github-app-to-origin` skill generates two structured Markdown artefacts in the root of the audited repository [origin-apps/README.md:53-58]():

### 1. `ORIGIN-PORTING-BRIEF.md`
Intended for internal engineering teams, this document spans approximately 800 to 2,000 words depending on application complexity [origin-apps/skills/port-github-app-to-origin/references/brief.md:5-8](). It contains:
* **Executive Summary**: Verdict (ports as is, ports with workarounds, or blocked), architectural decisions (native vs. mirrored repositories), and readiness status [origin-apps/skills/port-github-app-to-origin/references/brief.md:10-13]().
* **Capability Matrix**: Line items detailing which GitHub features map directly to Origin equivalents (e.g., commit statuses mapping to check runs with stable `key` fields; pull request comments under `/issues/{n}/…` migrating to pull request endpoints) and which require workarounds [origin-apps/skills/port-github-app-to-origin/references/brief.md:14-21, 91-116]().
* **End-to-End Test Specification**: Guidance for validating event delivery, repository mirror state, and initial write operations [origin-apps/skills/port-github-app-to-origin/references/brief.md:22-23]().
* **Team Decision Log**: Unresolved questions requiring team resolution without converting routine findings into blockers [origin-apps/skills/port-github-app-to-origin/references/brief.md:26-27]().

### 2. `ORIGIN-FEEDBACK.md`
Generated when architectural gaps are identified that cost correctness, security, scale, or core functionality [origin-apps/skills/port-github-app-to-origin/references/brief.md:38-65](). Formatted specifically for submission to the Cursor team, each entry strictly adheres to Origin terminology without exposing repository names, internal module paths, or proprietary logic [origin-apps/skills/port-github-app-to-origin/references/brief.md:70-89]():

```markdown
### Feedback: <capability, in Origin terms>
- **Use case:** the app needs to <do what, for whom>, <how often or at what volume>.
- **Origin today:** <what is missing or costly; cite the closest operationId, slug, or section, or "no operation">.
- **Workaround considered:** <the route and the cost that makes it insufficient, or "none found">.
- **Blocking?** yes / no, for which flow.
- **Spec version checked:** <info.version>, <date>.
```
Sources: [origin-apps/README.md:53-58](), [origin-apps/skills/port-github-app-to-origin/references/brief.md:1-127]()

---

# Page: Official Plugins

# Official Plugins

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





## Purpose and Scope

This document provides a high-level catalog of all official plugins available in the Cursor plugin marketplace. The marketplace indexes core developer tools, custom agent frameworks, utility renderers, voice capabilities, and third-party integrations `[.cursor-plugin/marketplace.json:1-213]()`. Each official plugin exists as a standalone directory at the repository root `[README.md:3-65]()`.

As a PARENT page, this catalog maintains a high-level overview. For deep technical details, refer to the child pages linked in each section.

Sources: `[.cursor-plugin/marketplace.json:1-213]`, `[README.md:3-65]()`

## Plugin Categories

The marketplace organizes official plugins into functional categories based on their role in the Cursor ecosystem:

| Category | Purpose | Plugin Examples |
|----------|---------|-----------------|
| **Developer Workflow** | CI automation, code review, quality audits, and team toolkits | `cursor-team-kit`, `thermos`, `agent-compatibility`, `dyl-stack` |
| **Agentic Orchestration** | Parallel execution, autonomous loops, and incremental memory | `orchestrate`, `ralph-loop`, `continual-learning` |
| **Canvas and Utility** | UI rendering, CLI design patterns, and learning path mapping | `pr-review-canvas`, `docs-canvas`, `teaching`, `cli-for-agent` |
| **High-Rigor Systems** | Advanced agentic frameworks with principle-driven architectures | `pstack` |
| **Voice and Model Consultation** | Multimodal xAI voice integration and second-opinion reasoning advisors | `grok-voice`, `advisor` |

Sources: `[.cursor-plugin/marketplace.json:10-213]`, `[README.md:7-108]()`

## Marketplace Registry Structure

The central registry at `.cursor-plugin/marketplace.json` defines the official plugin index using a `plugins` array that maps marketplace identifiers to local source directories `[.cursor-plugin/marketplace.json:1-213]()`.

Diagram: Marketplace Registry Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REGISTRY["MarketplaceRegistryManifest"]
        PLUGIN_DEF["PluginDefinitionEntry"]
    end

    subgraph "CodeEntitySpace"
        JSON_MANIFEST[".cursor-plugin/marketplace.json"]
        DIR_TEAM["cursor-team-kit/"]
        DIR_ORCH["orchestrate/"]
        DIR_PSTACK["pstack/"]
        DIR_VOICE["grok-voice/"]
    end

    REGISTRY --> JSON_MANIFEST
    PLUGIN_DEF --> DIR_TEAM
    PLUGIN_DEF --> DIR_ORCH
    PLUGIN_DEF --> DIR_PSTACK
    PLUGIN_DEF --> DIR_VOICE

    JSON_MANIFEST -.->|"indexes"| PLUGIN_DEF
```
Sources: `[.cursor-plugin/marketplace.json:1-213]`, `[README.md:3-65]()`

## 3.1 Developer Workflow Plugins

Developer workflow plugins enhance day-to-day engineering through automated CI watchers, strict branch reviews, compiler checks, and codebase compatibility scans.

*   **Cursor Team Kit Plugin**: Internal workflows for local automation, `ci-watcher` agent, CI/CD verification (`loop-on-ci`, `fix-ci`), code cleanup (`deslop`, `check-compiler-errors`), control surfaces (`control-cli`, `control-ui`), and review-and-ship assets `[cursor-team-kit/.cursor-plugin/plugin.json:1-33]`, `[cursor-team-kit/README.md:1-52]()`.
*   **Thermos Plugin**: Thermo-nuclear branch review with deep correctness/security audits, code-judo, 1k-line rules, spaghetti detection, and parallel subagents `[.cursor-plugin/marketplace.json:27-30]()`.
*   **Agent Compatibility Plugin**: CLI-backed repository scans and agents auditing startup, validation, and docs against reality using a blended scoring model `[.cursor-plugin/marketplace.json:42-45]()`.
*   **Dyl Stack Plugin**: Personal agent style layered on `pstack`, featuring `dyl-mode`, `dyl-review`, `dyl-ready-pr`, `build-figma`, and the `dyl-agent` subagent `[.cursor-plugin/marketplace.json:22-25]()`.

For details, see [Developer Workflow Plugins](#3.1).

Sources: `[cursor-team-kit/.cursor-plugin/plugin.json:1-33]`, `[cursor-team-kit/README.md:1-53]`, `[.cursor-plugin/marketplace.json:22-30, 42-45]()`

## 3.2 Agentic Orchestration Plugins

These plugins enable large-scale parallel agent execution, self-referential AI loops, and incremental context updates.

*   **Orchestrate Plugin**: Planner/Worker/Verifier/Subplanner node hierarchy, CLI (`kickoff`, `run`, `spawn`), `AgentManager` state machine, and `plan.json`/`state.json` lifecycle `[.cursor-plugin/marketplace.json:67-71]()`.
*   **Ralph Loop Plugin**: Iterative self-referential AI loops using the Ralph Wiggum technique, stop-hook mechanisms, and completion promises `[.cursor-plugin/marketplace.json:37-40]()`.
*   **Continual Learning Plugin**: Incremental transcript-driven memory updates for `AGENTS.md` via `agents-memory-updater` subagent and stop-hook cadence logic `[continual-learning/.cursor-plugin/plugin.json:1-29]()`.

For details, see [Agentic Orchestration Plugins](#3.2).

Sources: `[.cursor-plugin/marketplace.json:17-20, 37-40, 67-71]`, `[continual-learning/.cursor-plugin/plugin.json:1-29]()`

## 3.3 Canvas and Utility Plugins

Canvas and utility plugins render complex structures as interactive boards and establish robust patterns for agent-accessible CLIs and learning paths.

*   **Canvas Plugins**: `pr-review-canvas` (grouping diffs by reviewer value: core logic, wiring, boilerplate; inline callouts for risky hunks) and `docs-canvas` (overview card, table of contents, mixed prose/code/diagram sections) `[.cursor-plugin/marketplace.json:52-60]()`.
*   **CLI for Agents and Teaching Plugins**: Standardized patterns for agent-friendly CLIs (`cli-for-agent`: non-interactive flags, structured errors, dry-run) and skill-mapping/learning paths (`teaching`: `create-learning-path`, `run-learning-retrospective`) `[.cursor-plugin/marketplace.json:11-15, 47-50]()`.

For details, see [Canvas and Utility Plugins](#3.3).

Sources: `[.cursor-plugin/marketplace.json:11-15, 47-60]()`

## 3.4 pstack Plugin

A high-rigor agentic workflow system designed by Lauren Tan that emphasizes deep architectural planning over superficial edits `[pstack/.cursor-plugin/plugin.json:1-31]`, `[pstack/README.md:1-13]()`. Features include `poteto-mode` as primary orchestrator `[pstack/skills/poteto-mode/SKILL.md:1-9]`, 23 execution playbooks `[pstack/README.md:38-79]`, 21-rule principles index, setup automation via `/setup-pstack` `[pstack/skills/setup-pstack/SKILL.md:1-8]`, core reasoning skills (`architect` `[pstack/skills/architect/SKILL.md:1-10]`, `how` `[pstack/skills/how/SKILL.md:1-5]`, `why` `[pstack/skills/why/SKILL.md:1-5]`, `arena` `[pstack/skills/arena/SKILL.md:1-5]`, `interrogate` `[pstack/skills/interrogate/SKILL.md:1-5]`, `reflect` `[pstack/skills/reflect/SKILL.md:1-5]`), and the `benny` automation system.

Diagram: Pstack Framework Structure
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PSTACK_FRAMEWORK["PstackWorkflowFramework"]
        POTETO_MODE["PotetoModeOrchestrator"]
    end

    subgraph "CodeEntitySpace"
        DIR_PSTACK["pstack/"]
        SKILL_SETUP["setup-pstack"]
        SKILL_ARCH["architect"]
        SKILL_ARENA["arena"]
        SKILL_REFLECT["reflect"]
        RULES_MODEL["pstack-models.mdc"]
    end

    PSTACK_FRAMEWORK --> DIR_PSTACK
    DIR_PSTACK --> POTETO_MODE
    POTETO_MODE --> SKILL_SETUP
    POTETO_MODE --> SKILL_ARCH
    POTETO_MODE --> SKILL_ARENA
    POTETO_MODE --> SKILL_REFLECT
    SKILL_SETUP --> RULES_MODEL
```
Sources: `[pstack/.cursor-plugin/plugin.json:1-31]`, `[pstack/README.md:1-79]`, `[pstack/skills/poteto-mode/SKILL.md:1-9]`, `[pstack/skills/setup-pstack/SKILL.md:1-8]`, `[pstack/skills/architect/SKILL.md:1-10]`, `[pstack/skills/how/SKILL.md:1-5]`, `[pstack/skills/why/SKILL.md:1-5]`, `[pstack/skills/arena/SKILL.md:1-5]`, `[pstack/skills/interrogate/SKILL.md:1-5]`, `[pstack/skills/reflect/SKILL.md:1-5]()`

For details, see [pstack Plugin](#3.4).

## 3.5 Voice and Model-Consultation Plugins

Voice and model-consultation plugins extend agent capabilities with real-time audio modalities via xAI APIs and structured second-opinion reasoning checkpoints.

*   **Grok Voice Plugin**: Real-time speech-to-speech (`wss://api.x.ai/v1/realtime`), dictation, read-aloud TTS, and fix loops `[grok-voice/.cursor-plugin/plugin.json:1-33]()`.
*   **Advisor Plugin**: Consults a stronger model at decision checkpoints, using `.cursor/advisor/state.json`, checkpoint protocol, briefing templates, and wrapper hooks `[.cursor-plugin/marketplace.json:77-85]()`.

For details, see [Voice and Model-Consultation Plugins](#3.5).

Sources: `[grok-voice/.cursor-plugin/plugin.json:1-33]`, `[.cursor-plugin/marketplace.json:77-85]()`

---

# Page: Developer Workflow Plugins

# Developer Workflow Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-team-kit/.cursor-plugin/plugin.json](cursor-team-kit/.cursor-plugin/plugin.json)
- [cursor-team-kit/README.md](cursor-team-kit/README.md)
- [cursor-team-kit/agents/ci-watcher.md](cursor-team-kit/agents/ci-watcher.md)
- [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md)
- [cursor-team-kit/skills/control-cli/SKILL.md](cursor-team-kit/skills/control-cli/SKILL.md)
- [cursor-team-kit/skills/control-ui/SKILL.md](cursor-team-kit/skills/control-ui/SKILL.md)
- [cursor-team-kit/skills/fix-ci/SKILL.md](cursor-team-kit/skills/fix-ci/SKILL.md)
- [cursor-team-kit/skills/get-pr-comments/SKILL.md](cursor-team-kit/skills/get-pr-comments/SKILL.md)
- [cursor-team-kit/skills/loop-on-ci/SKILL.md](cursor-team-kit/skills/loop-on-ci/SKILL.md)
- [cursor-team-kit/skills/review-and-ship/SKILL.md](cursor-team-kit/skills/review-and-ship/SKILL.md)
- [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md](cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [cursor-team-kit/skills/verify-this/SKILL.md](cursor-team-kit/skills/verify-this/SKILL.md)
- [cursor-team-kit/skills/what-did-i-get-done/SKILL.md](cursor-team-kit/skills/what-did-i-get-done/SKILL.md)

</details>



## Purpose and Scope

Developer Workflow plugins enhance day-to-day software engineering tasks by automating CI/CD processes, performing high-rigor code reviews, managing pull requests, ensuring repository health, and providing personal agent layers. These plugins move beyond simple code generation into autonomous project maintenance, quality assurance, and workflow orchestration.

This parent page provides a high-level overview of four primary plugins:
- **`cursor-team-kit`**: Internal-style workflows for CI monitoring (`ci-watcher`), code cleanup (`deslop`), control surfaces (`control-cli`, `control-ui`), and structured PR management [cursor-team-kit/README.md:1-40]().
- **`thermos`**: A high-intensity review system for deep correctness, security audits, and maintainability.
- **`agent-compatibility`**: A diagnostic suite for assessing how well a repository supports AI agent workflows.
- **`dyl-stack`**: A personal agent layer built on top of `pstack` featuring `dyl-mode`, `dyl-review`, `dyl-ready-pr`, and Figma visual intake.

For deep technical details, see the respective child pages: [Cursor Team Kit Plugin](#3.1.1), [Thermos Plugin](#3.1.2), [Agent Compatibility Plugin](#3.1.3), and [Dyl Stack Plugin](#3.1.4).

Sources: [cursor-team-kit/README.md:1-40](), [cursor-team-kit/.cursor-plugin/plugin.json:1-33]()

## Plugin Catalog

The following table summarizes the plugins in this category:

| Plugin Name | Primary Function | Key Components |
|:------------|:-----------------|:---------------|
| `cursor-team-kit` | CI & Team Productivity | `ci-watcher`, `loop-on-ci`, `deslop`, `verify-this`, `control-cli`, `control-ui` [cursor-team-kit/README.md:17-34]() |
| `thermos` | High-Rigor Audit | `thermos`, `thermo-nuclear-review`, `thermo-nuclear-code-quality-review` |
| `agent-compatibility` | Repo Diagnostics | `check-agent-compatibility`, `startup-review`, `validation-review` |
| `dyl-stack` | Personal Agent Layer | `dyl-mode`, `dyl-review`, `dyl-ready-pr`, `build-figma` |

Sources: [cursor-team-kit/README.md:11-49]()

## System Integration Diagram

Diagram: Natural Language Space to Code Entity Space for Workflow Plugins

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ["User Intent: 'Fix CI', 'Review PR', 'Check Repo Health', 'Dyl Mode'"]
    end

    subgraph "DeveloperWorkflowPlugins"
        subgraph "cursor-team-kit"
            CIW["agent: ci-watcher"] [cursor-team-kit/agents/ci-watcher.md:1-6]
            LOCI["skill: loop-on-ci"] [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-5]
            VER["skill: verify-this"] [cursor-team-kit/skills/verify-this/SKILL.md:1-5]
            CUIS["skill: control-ui"] [cursor-team-kit/skills/control-ui/SKILL.md:1-5]
        end

        subgraph "thermos"
            THO["skill: thermos"]
            TNR["agent: thermo-nuclear-review-subagent"]
            TNCQ["agent: thermo-nuclear-code-quality-review"] [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-5]
        end

        subgraph "agent-compatibility"
            CAC["skill: check-agent-compatibility"]
            SUR["agent: startup-review"]
            VLR["agent: validation-review"]
        end

        subgraph "dyl-stack"
            DYL["skill: dyl-mode"]
            REV["skill: dyl-review"]
            PR["skill: dyl-ready-pr"]
        end
    end

    subgraph "ProjectSpace"
        GHA["GitHub Actions Logs"]
        DIFF["git diff main...HEAD"]
        REPO["Repository Files & Docs"]
    end

    REQ --> CIW
    REQ --> THO
    REQ --> CAC
    REQ --> DYL

    CIW --> GHA
    LOCI --> GHA
    THO --> TNR
    THO --> TNCQ
    TNR --> DIFF
    TNCQ --> DIFF
    CAC --> SUR
    CAC --> VLR
    SUR --> REPO
    VLR --> REPO
    DYL --> REPO
```

Sources: [cursor-team-kit/README.md:17-41](), [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-5](), [cursor-team-kit/agents/ci-watcher.md:1-6](), [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-5](), [cursor-team-kit/skills/verify-this/SKILL.md:1-5](), [cursor-team-kit/skills/control-ui/SKILL.md:1-5]()

## Functional Overviews

### CI and Team Automation (`cursor-team-kit`)
The `cursor-team-kit` plugin provides robust, self-contained workflows for day-to-day engineering tasks without external service dependencies [cursor-team-kit/README.md:1-3](). Key capabilities include CI monitoring via `ci-watcher` [cursor-team-kit/README.md:40](), automated iteration through `loop-on-ci` [cursor-team-kit/README.md:17](), rigorous claims testing via `verify-this` [cursor-team-kit/README.md:20](), code cleanup via `deslop` [cursor-team-kit/README.md:32](), and local UI/CLI harness control via `control-ui` [cursor-team-kit/README.md:22]() and `control-cli` [cursor-team-kit/README.md:21]().

For details, see [Cursor Team Kit Plugin](#3.1.1).

Sources: [cursor-team-kit/README.md:1-49](), [cursor-team-kit/skills/control-ui/SKILL.md:1-15]()

### High-Rigor Reviews (`thermos`)
The `thermos` plugin is designed for deep maintainability and security audits. It orchestrates parallel subagents to perform thermo-nuclear code quality reviews, checking against the 1k-line rule, spaghetti code growth, and enforcing strict structural "code-judo" refactorings [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:11-45]().

For details, see [Thermos Plugin](#3.1.2).

Sources: [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-45]()

### Agentic Readiness (`agent-compatibility`)
The `agent-compatibility` plugin assesses repository health across startup ergonomics, validation loops, documentation reliability, and compatibility scans using a blended scoring model.

For details, see [Agent Compatibility Plugin](#3.1.3).

Sources: [cursor-team-kit/README.md:1-5]()

### Personal Agent Layer (`dyl-stack`)
The `dyl-stack` plugin provides a personal agent workflow system built on top of `pstack`, implementing strict root-cause gates (`dyl-mode`), structured review comments (`dyl-review`), PR preparation (`dyl-ready-pr`), and visual design ingestion (`build-figma`).

For details, see [Dyl Stack Plugin](#3.1.4).

Sources: [cursor-team-kit/README.md:1-5]()

## Component Architecture

Diagram: Orchestrator to Subagent and Rubric Mapping

```mermaid
graph LR
    subgraph "Orchestrators"
        T_ORCH["skill: thermos"]
        AC_ORCH["skill: check-agent-compatibility"]
        D_ORCH["skill: dyl-mode"]
    end

    subgraph "SpecializedAgents"
        TNR_A["agent: thermo-nuclear-review-subagent"]
        TNCQ_A["agent: thermo-nuclear-code-quality-review"] [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-4]
        SUR_A["agent: startup-review"]
        VLR_A["agent: validation-review"]
        DYL_A["agent: dyl-agent"]
    end

    subgraph "RubricsAndLogic"
        TNR_S["skill: thermo-nuclear-review"]
        TNCQ_S["skill: thermo-nuclear-code-quality-review"] [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-5]
    end

    T_ORCH --> TNR_A
    T_ORCH --> TNCQ_A
    TNR_A --> TNR_S
    TNCQ_A --> TNCQ_S

    AC_ORCH --> SUR_A
    AC_ORCH --> VLR_A
    
    D_ORCH --> DYL_A
```

Sources: [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-4](), [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-5]()

## Related Documentation
- [Cursor Team Kit Plugin](#3.1.1)
- [Thermos Plugin](#3.1.2)
- [Agent Compatibility Plugin](#3.1.3)
- [Dyl Stack Plugin](#3.1.4)
- [Cursor SDK](#2.3)

Sources: [cursor-team-kit/README.md:1-50]()

---

# Page: Cursor Team Kit Plugin

# Cursor Team Kit Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-team-kit/.cursor-plugin/plugin.json](cursor-team-kit/.cursor-plugin/plugin.json)
- [cursor-team-kit/README.md](cursor-team-kit/README.md)
- [cursor-team-kit/agents/ci-watcher.md](cursor-team-kit/agents/ci-watcher.md)
- [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md)
- [cursor-team-kit/skills/control-cli/SKILL.md](cursor-team-kit/skills/control-cli/SKILL.md)
- [cursor-team-kit/skills/control-ui/SKILL.md](cursor-team-kit/skills/control-ui/SKILL.md)
- [cursor-team-kit/skills/fix-ci/SKILL.md](cursor-team-kit/skills/fix-ci/SKILL.md)
- [cursor-team-kit/skills/get-pr-comments/SKILL.md](cursor-team-kit/skills/get-pr-comments/SKILL.md)
- [cursor-team-kit/skills/loop-on-ci/SKILL.md](cursor-team-kit/skills/loop-on-ci/SKILL.md)
- [cursor-team-kit/skills/review-and-ship/SKILL.md](cursor-team-kit/skills/review-and-ship/SKILL.md)
- [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md](cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [cursor-team-kit/skills/verify-this/SKILL.md](cursor-team-kit/skills/verify-this/SKILL.md)
- [cursor-team-kit/skills/what-did-i-get-done/SKILL.md](cursor-team-kit/skills/what-did-i-get-done/SKILL.md)

</details>



## Purpose and Scope

The `cursor-team-kit` plugin provides internal-style workflows for Cursor developers focused on continuous integration monitoring, code quality, and shipping processes. Defined in `cursor-team-kit/.cursor-plugin/plugin.json`, this plugin covers the complete development loop: CI monitoring and failure resolution via `ci-watcher` [cursor-team-kit/agents/ci-watcher.md:1-6](), pull request creation and management via `review-and-ship` [cursor-team-kit/skills/review-and-ship/SKILL.md:1-4](), merge conflict resolution, smoke testing, compiler validation (`check-compiler-errors`) [cursor-team-kit/README.md:28](), code cleanup (`deslop`) [cursor-team-kit/README.md:32](), and work summaries [cursor-team-kit/README.md:29]().

This plugin is categorized as a `developer-tools` plugin [cursor-team-kit/.cursor-plugin/plugin.json:22]() and serves as a practical reference implementation of production development workflows without requiring third-party service integrations beyond standard local tools like the GitHub CLI (`gh`).

Sources: [cursor-team-kit/README.md:1-4](), [cursor-team-kit/.cursor-plugin/plugin.json:1-33]()

---

## Plugin Structure Overview

The `cursor-team-kit` plugin implements a focused set of components optimized for iterative development workflows with GitHub Actions CI/CD pipelines.

| Component Type | Count | Purpose | File / Directory Reference |
|----------------|-------|---------|----------------------------|
| **Agents** | 2 | CI monitoring (`ci-watcher`) and harsh quality audits (`thermo-nuclear-code-quality-review`) | `cursor-team-kit/agents/` [cursor-team-kit/.cursor-plugin/plugin.json:31]() |
| **Skills** | 19 | Workflow automation for CI, PRs, verification, canvas rendering, and local automation | `cursor-team-kit/skills/` [cursor-team-kit/.cursor-plugin/plugin.json:30]() |
| **Rules** | 2 | TypeScript code quality and import structure enforcement | `cursor-team-kit/rules/` [cursor-team-kit/.cursor-plugin/plugin.json:32]() |

Sources: [cursor-team-kit/README.md:11-49](), [cursor-team-kit/.cursor-plugin/plugin.json:30-32]()

---

## CI Watcher Agent Architecture

### Component Definition

The `ci-watcher` agent is a background agent (`is_background: true`) that monitors GitHub Actions CI runs for the current branch [cursor-team-kit/agents/ci-watcher.md:1-6](). It uses the `fast` model for rapid status checks.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TRIGGER[""Trigger Conditions: Waiting for CI, CI failed, Proactive monitoring""]
    end

    subgraph "CodeEntitySpace [cursor-team-kit/agents/ci-watcher.md]"
        BRANCH[""git branch --show-current""]
        PR_RESOLVE[""gh pr view --json number,url,headRefName""]
        CHECKS[""gh pr checks --json name,bucket,state,workflow,link""]
        WATCH[""gh pr checks --watch --fail-fast""]
        LOGS[""gh run view <run-id> --log-failed""]
        OUTPUT[""CI status (passed/failed), PR metadata, failure excerpt""]
    end

    TRIGGER --> BRANCH
    BRANCH --> PR_RESOLVE
    PR_RESOLVE --> CHECKS
    CHECKS -->|"Pending"| WATCH
    CHECKS -->|"Failed"| LOGS
    WATCH -->|"Failed"| LOGS
    LOGS --> OUTPUT
    WATCH -->|"Passed"| OUTPUT
```

Sources: [cursor-team-kit/agents/ci-watcher.md:1-28]()

---

## CI/CD Workflows

The plugin provides a tiered approach to CI failure resolution and code shipping using the GitHub CLI (`gh`) as the authoritative source of truth.

| Skill / Workflow | Description | Primary Command / Mechanism | File Reference |
| :--- | :--- | :--- | :--- |
| `loop-on-ci` | Watch PR checks and iterate on failures until checks pass | `gh pr checks --watch --fail-fast` | [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-36]() |
| `fix-ci` | Find failing PR checks, inspect logs, and apply focused fixes | `gh run view <run-id> --log-failed` | [cursor-team-kit/skills/fix-ci/SKILL.md:1-18]() |
| `review-and-ship` | Run structured review, commit changes, and open/update a PR | `gh pr checks --json name,bucket,state,workflow,link` | [cursor-team-kit/skills/review-and-ship/SKILL.md:1-28]() |

Sources: [cursor-team-kit/README.md:17-25](), [cursor-team-kit/skills/loop-on-ci/SKILL.md:1-36](), [cursor-team-kit/skills/fix-ci/SKILL.md:1-18](), [cursor-team-kit/skills/review-and-ship/SKILL.md:1-28]()

---

## Code Cleanup Skills

### Deslop
The `deslop` skill removes AI-generated code slop (such as redundant comments, overly defensive checks on trusted internal structures, and unnecessary `any` assertions) while preserving core behavior and style consistency.
Sources: [cursor-team-kit/README.md:32]()

### Check Compiler Errors
The `check-compiler-errors` skill invokes local compile and type-check harnesses to capture and report immediate compilation failures before pushing or requesting reviews.
Sources: [cursor-team-kit/README.md:28]()

---

## Control Surfaces

The toolkit implements local automation harnesses for interacting with interactive terminal programs and browser applications without external services.

*   **`control-cli`**: Builds or adapts a local harness (`tmux` or custom PTY scripts) to drive, inspect, and profile interactive CLIs or TUIs.
*   **`control-ui`**: Builds or adapts a local browser/CDP harness (Playwright or direct Chromium DevTools Protocol) to drive and inspect web, IDE, or Electron UIs [cursor-team-kit/skills/control-ui/SKILL.md:1-74]().

Sources: [cursor-team-kit/README.md:21-22](), [cursor-team-kit/skills/control-cli/SKILL.md:1-95](), [cursor-team-kit/skills/control-ui/SKILL.md:1-109]()

---

## Thermo-Nuclear Code Quality Review

The `thermo-nuclear-code-quality-review` (TNCR) is a rigorous audit system designed to maintain strict standards for maintainability, abstraction quality, and architecture health [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]().

### The TNCR Rubric
Defined in `cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md`, the rubric emphasizes "code judo"—restructurings that eliminate complexity while preserving behavior [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:27-33]().

| Rule | Metric/Constraint | File Reference |
| :--- | :--- | :--- |
| **Code Judo** | Search for structural reframes that delete entire categories of complexity. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:27-33]() |
| **1k-Line Rule** | Treat files pushing past 1000 lines as a default quality smell requiring decomposition. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:34-39]() |
| **Spaghetti Growth** | Flag ad-hoc conditionals, scattered special cases, and one-off branches. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:40-45]() |
| **Boundary Cleanliness** | Question unnecessary optionality, `any`, `unknown`, or cast-heavy code. | [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:56-60]() |

### Data Flow for TNCR Agent
The agent is executed as a subtask after context gathering [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

```mermaid
sequenceDiagram
    participant Parent as "Parent Agent"
    participant Shell as "subagent_type: shell [agents/thermo-nuclear-code-quality-review.md]"
    participant TNCR as "subagent_type: thermo-nuclear-code-quality-review [agents/thermo-nuclear-code-quality-review.md]"
    
    Parent->>Shell: "Collect git diff & file contents"
    Shell-->>Parent: "Diff Output & Source Code"
    Parent->>TNCR: "Invoke with ### Git / diff output and ### Changed file contents"
    Note over TNCR: "Loads rubric from skills/thermo-nuclear-code-quality-review/SKILL.md"
    TNCR->>TNCR: "Apply Code Judo & 1k-line analysis"
    TNCR-->>Parent: "High-conviction structural findings"
```

Sources: [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23](), [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]()

---

## Verify-This

The `verify-this` skill proves or disproves specific claims with repeatable local evidence rather than high-level summaries [cursor-team-kit/skills/verify-this/SKILL.md:6-8]().

### Workflow
1. **Restate Claim**: Formulate a falsifiable condition with metric and threshold [cursor-team-kit/skills/verify-this/SKILL.md:21]().
2. **Capture Baseline**: Record state from the merge base or broken commit [cursor-team-kit/skills/verify-this/SKILL.md:23]().
3. **Capture Treatment**: Record state from the changed branch using identical execution conditions [cursor-team-kit/skills/verify-this/SKILL.md:24]().
4. **Compare**: Analyze raw artifacts (numbers, screenshots, heap dumps, terminal transcripts) [cursor-team-kit/skills/verify-this/SKILL.md:25]().
5. **Verdict**: Return one of three strict outcomes: `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE` [cursor-team-kit/skills/verify-this/SKILL.md:26]().

Sources: [cursor-team-kit/skills/verify-this/SKILL.md:1-74]()

---

## PR Review Canvas Assets

The `pr-review-canvas` skill generates an interactive HTML walkthrough with annotated, categorized diffs to aid reviewers [cursor-team-kit/README.md:19](). The rendering assets include template structures, styling rules, and client-side logic for interactive diff folding, filtering, and reviewer value grouping (core logic, wiring, boilerplate).
Sources: [cursor-team-kit/README.md:19]()

---

## TypeScript Rules

The plugin enforces two static TypeScript analysis rules:

1. **Exhaustive Switch Handling** (`typescript-exhaustive-switch`): Requires exhaustive switch statement handling for unions and enums to prevent unhandled cases when types evolve [cursor-team-kit/README.md:47]().
2. **No Inline Imports** (`no-inline-imports`): Restricts imports to module top-levels to maintain readability and consistency across team codebases [cursor-team-kit/README.md:48]().

Sources: [cursor-team-kit/README.md:43-49]()

---

## Integrated Workflow Diagram

```mermaid
graph TD
    subgraph "LocalEnvironment [cursor-team-kit/skills/]"
        CODE[""Source Code""]
        CLI[""control-cli [SKILL.md]""]
        UI[""control-ui [SKILL.md]""]
        COMP[""check-compiler-errors [README.md]""]
    end

    subgraph "RemoteSystem"
        PR[""Pull Request""]
        GHA[""GitHub Actions""]
    end

    subgraph "Agents [cursor-team-kit/agents/]"
        WATCHER[""ci-watcher [ci-watcher.md]""]
        TNCR_AGENT[""thermo-nuclear-code-quality-review [thermo-nuclear-code-quality-review.md]""]
    end

    subgraph "Skills [cursor-team-kit/skills/]"
        SHIP[""review-and-ship [SKILL.md]""]
        FIX[""fix-ci / loop-on-ci [SKILL.md]""]
        VERIFY[""verify-this [SKILL.md]""]
    end

    CODE --> SHIP
    SHIP --> PR
    PR --> GHA
    GHA --> WATCHER
    WATCHER -->|"Reports Failure"| FIX
    FIX --> CODE
    
    CODE --> TNCR_AGENT
    TNCR_AGENT -->|"Harsh Review"| CODE
    
    VERIFY --> CLI
    VERIFY --> UI
    CLI --> CODE
    UI --> CODE
```

Sources: [cursor-team-kit/README.md:11-49](), [cursor-team-kit/agents/ci-watcher.md:16-24](), [cursor-team-kit/skills/verify-this/SKILL.md:28-36]()

---

# Page: Thermos Plugin

# Thermos Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thermos/.cursor-plugin/plugin.json](thermos/.cursor-plugin/plugin.json)
- [thermos/CHANGELOG.md](thermos/CHANGELOG.md)
- [thermos/LICENSE](thermos/LICENSE)
- [thermos/README.md](thermos/README.md)
- [thermos/agents/thermo-nuclear-code-quality-review-subagent.md](thermos/agents/thermo-nuclear-code-quality-review-subagent.md)
- [thermos/agents/thermo-nuclear-review-subagent.md](thermos/agents/thermo-nuclear-review-subagent.md)
- [thermos/assets/logo.png](thermos/assets/logo.png)
- [thermos/skills/thermo-nuclear-code-quality-review/SKILL.md](thermos/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [thermos/skills/thermo-nuclear-review/SKILL.md](thermos/skills/thermo-nuclear-review/SKILL.md)

</details>



The Thermos plugin provides "thermo-nuclear" branch review capabilities for Cursor agents, focusing on deep correctness, security audits, and aggressive maintainability rubrics [thermos/README.md:1-3](). It implements a parallel orchestration pattern where specialized subagents evaluate different aspects of a codebase simultaneously to provide a comprehensive audit [thermos/README.md:41-45]().

## Architecture and Component Model

The plugin is structured into three layers: an orchestrator skill, specialized subagents, and specific review rubrics defined as skills [thermos/README.md:13-37](). It is defined via its manifest file `[thermos/.cursor-plugin/plugin.json:1-32]`, exposing skills from `[thermos/skills/]()` and agents from `[thermos/agents/]()`.

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language review requests bridge into concrete code entities within the plugin repository.

**Natural Language to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        REQ[""Run a thermos review""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SK_TH[""skill: thermos""]
        AG_SNR[""agent: thermo-nuclear-review-subagent""]
        AG_SNCQ[""agent: thermo-nuclear-code-quality-review-subagent""]
        SK_TNR[""skill: thermo-nuclear-review""]
        SK_TNCQ[""skill: thermo-nuclear-code-quality-review""]
    end

    REQ --> SK_TH
    SK_TH -- "parallel Task calls" --> AG_SNR
    SK_TH -- "parallel Task calls" --> AG_SNCQ
    AG_SNR -- "loads rubric" --> SK_TNR
    AG_SNCQ -- "loads rubric" --> SK_TNCQ
```
Sources: [thermos/README.md:13-37](), [thermos/agents/thermo-nuclear-review-subagent.md:1-12](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-12]()

---

## Core Subagents and Review Rubrics

### thermo-nuclear-review and Review Subagent
The `thermo-nuclear-review` skill `[thermos/skills/thermo-nuclear-review/SKILL.md:1-51]()` and its corresponding agent `[thermos/agents/thermo-nuclear-review-subagent.md:1-28]()` focus on deep correctness and security. 

* **Scope**: Restricts findings strictly to added or modified code in the diff `[thermos/skills/thermo-nuclear-review/SKILL.md:15-18]()`.
* **Key Guidelines**: Traces cross-package side effects (Breaking Functionality), identifies developer experience regressions like secret handling changes or port remappings (Breaking Devex), and checks for bypassed feature gates (Feature Leaks) `[thermos/skills/thermo-nuclear-review/SKILL.md:20-33]()`.
* **PR Discussion Integration**: Verifies PR/MR comments using `gh` or `glab` CLI to incorporate BugBot or reviewer feedback after performing an independent review `[thermos/skills/thermo-nuclear-review/SKILL.md:43-45]`, `[thermos/agents/thermo-nuclear-review-subagent.md:18-19]()`.

Sources: [thermos/skills/thermo-nuclear-review/SKILL.md:1-51](), [thermos/agents/thermo-nuclear-review-subagent.md:1-28]()

### thermo-nuclear-code-quality-review and Quality Subagent
The `thermo-nuclear-code-quality-review` skill `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]()` and agent `[thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-23]()` enforce strict maintainability and structural standards.

* **Code Judo**: Seeks structural restructurings that eliminate whole categories of complexity while preserving behavior `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:11,27-32]()`.
* **The 1k-Line Rule**: Treats PRs pushing files past 1,000 lines without structural justification as a code quality smell `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:34-38]()`.
* **Spaghetti Detection**: Flags ad-hoc conditionals, scattered special cases, and boundary leaks as design flaws `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:40-44,61-64]()`.

Sources: [thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-23]()

---

## Thermos Orchestrator & Execution Data Flow

The orchestrator coordinates context collection and parallel subagent dispatch `[thermos/README.md:56-62]`, `[thermos/agents/thermo-nuclear-review-subagent.md:26-28]()`.

### Execution Flow and Entity Mapping
The following diagram bridges user-initiated orchestration commands to the underlying execution functions and subagent entities.

**Orchestration Execution Bridge**
```mermaid
flowchart TD
    subgraph UserIntent ["User Intent Space"]
        CMD[""Double review (thermos)""]
    end

    subgraph OrchestratorExecution ["Code Entity Space: Orchestration Execution"]
        GATHER[""git diff main...HEAD + file contents""]
        PARALLEL[""Task dispatch (run_in_background: true)""]
        SUB_R[""thermo-nuclear-review-subagent""]
        SUB_Q[""thermo-nuclear-code-quality-review-subagent""]
        SYNTH[""Deduplicate & weight findings""]
    end

    CMD --> GATHER
    GATHER --> PARALLEL
    PARALLEL --> SUB_R
    PARALLEL --> SUB_Q
    SUB_R --> SYNTH
    SUB_Q --> SYNTH
```
Sources: [thermos/README.md:56-60](), [thermos/agents/thermo-nuclear-review-subagent.md:28](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:23]()

### Sequence of Operations
```mermaid
sequenceDiagram
    participant T as ""skill: thermos""
    participant S as ""Shell/Explore""
    participant R as ""thermo-nuclear-review-subagent""
    participant Q as ""thermo-nuclear-code-quality-review-subagent""

    T->>S: ""git diff + cat changed files""
    S-->>T: ""Context (Diff + Contents)""
    Note over T: ""Start Parallel Execution""
    T->>R: ""Run Audit (Security/Correctness)""
    T->>Q: ""Run Audit (Maintainability)""
    R-->>T: ""Prioritized Findings""
    Q-->>T: ""Prioritized Findings""
    T->>T: ""Deduplicate & Weight Findings""
    T-->>User: ""Unified Verdict""
```
Sources: [thermos/README.md:56-60](), [thermos/agents/thermo-nuclear-review-subagent.md:28](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:23]()

---

## Migration from Cursor Team Kit

Previously, `thermo-nuclear-code-quality-review` was bundled within `cursor-team-kit` `[thermos/README.md:64-66]()`. As of Thermos v1.0.0, all thermo-nuclear capabilities are consolidated into the standalone Thermos plugin `[thermos/CHANGELOG.md:3-7]()`. 

**Migration steps:**
1. Install the `thermos` plugin using `/add-plugin thermos` `[thermos/README.md:8]()`.
2. Remove deprecated thermo entries from `cursor-team-kit` configurations to avoid duplicate agent responses `[thermos/README.md:66]()`.

Sources: [thermos/README.md:64-67](), [thermos/CHANGELOG.md:1-8](), [thermos/.cursor-plugin/plugin.json:1-32]()

---

# Page: Agent Compatibility Plugin

# Agent Compatibility Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-compatibility/.cursor-plugin/plugin.json](agent-compatibility/.cursor-plugin/plugin.json)
- [agent-compatibility/CHANGELOG.md](agent-compatibility/CHANGELOG.md)
- [agent-compatibility/LICENSE](agent-compatibility/LICENSE)
- [agent-compatibility/README.md](agent-compatibility/README.md)
- [agent-compatibility/agents/compatibility-scan-review.md](agent-compatibility/agents/compatibility-scan-review.md)
- [agent-compatibility/agents/docs-reliability-review.md](agent-compatibility/agents/docs-reliability-review.md)
- [agent-compatibility/agents/startup-review.md](agent-compatibility/agents/startup-review.md)
- [agent-compatibility/agents/validation-review.md](agent-compatibility/agents/validation-review.md)
- [agent-compatibility/skills/check-agent-compatibility/SKILL.md](agent-compatibility/skills/check-agent-compatibility/SKILL.md)

</details>



The **Agent Compatibility Plugin** is a specialized diagnostic toolset designed to evaluate how effectively an AI agent can operate within a given codebase. It combines a deterministic CLI scanner with focused agentic reviews to audit the repository's cold-start viability, the reliability of its documentation, and the efficiency of its local development loops.

The plugin identifies friction points that specifically hinder autonomous agents, such as ambiguous setup paths, missing prerequisites, or overly heavy validation cycles [agent-compatibility/README.md:1-5]().

## Core Architecture

The plugin architecture follows a Fan-Out/Synthesize pattern. A central skill coordinates multiple specialized subagents, each focusing on a specific domain of repository compatibility.

### System Overview Diagram
The following diagram illustrates the relationship between the central skill, the subagents, and the external CLI tool, bridging Natural Language Space to Code Entity Space.

"Agent Compatibility System Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Prompt"]
        Skill["check-agent-compatibility SKILL.md"]
    end

    subgraph "Code_Entity_Space"
        CLI["agent-compatibility CLI (npm)"]
        
        subgraph "Review_Agents"
            ASR["startup-review.md"]
            AVR["validation-review.md"]
            ADR["docs-reliability-review.md"]
            ACS["compatibility-scan-review.md"]
        end
    end

    User --> Skill
    Skill --> ACS
    Skill --> ASR
    Skill --> AVR
    Skill --> ADR

    ACS -- "npx -y agent-compatibility" --> CLI
    ASR -- "Reads README/scripts" --> FS["File System"]
    AVR -- "Inspects test/lint paths" --> FS
    ADR -- "Follows setup path" --> FS

    ACS -.-> Skill
    ASR -.-> Skill
    AVR -.-> Skill
    ADR -.-> Skill
```
Sources: [agent-compatibility/README.md:7-13](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:12-17]()

## The check-agent-compatibility Skill

The `check-agent-compatibility` skill serves as the primary entry point. It orchestrates a full pass by launching four sub-tasks in parallel, ensuring that different evaluation concerns do not bleed into one another [agent-compatibility/skills/check-agent-compatibility/SKILL.md:12-18]().

### Workflow Implementation
1. **Orchestration**: It invokes `compatibility-scan-review`, `startup-review`, `validation-review`, and `docs-reliability-review` [agent-compatibility/skills/check-agent-compatibility/SKILL.md:14-17]().
2. **Scoring Logic**: It calculates a blended score based on both deterministic data and behavioral observations [agent-compatibility/skills/check-agent-compatibility/SKILL.md:23-24]().
3. **Synthesis**: It generates a compact markdown report featuring a single score and a prioritized list of top fixes [agent-compatibility/skills/check-agent-compatibility/SKILL.md:29-36]().

Sources: [agent-compatibility/skills/check-agent-compatibility/SKILL.md:1-46]()

## Specialized Review Agents

The plugin employs four distinct agents, each defined as a `.md` agent file in the `agents/` directory. All agents are configured with `readonly: true` and use the `fast` model profile [agent-compatibility/agents/startup-review.md:4-5](), [agent-compatibility/agents/validation-review.md:4-5]().

| Agent | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `compatibility-scan-review` | CLI Wrapper | Runs `npx -y agent-compatibility@latest` to get a raw heuristic score [agent-compatibility/agents/compatibility-scan-review.md:18](). |
| `startup-review` | Cold-start Audit | Attempts to bootstrap the repo within a time budget and reports failure points [agent-compatibility/agents/startup-review.md:19-24](). |
| `validation-review` | Loop Efficiency | Evaluates if an agent can verify a small change (tests/lint) without a full-repo run [agent-compatibility/agents/validation-review.md:18-22](). |
| `docs-reliability-review` | Documentation Drift | Follows documented setup paths literally to find where docs deviate from reality [agent-compatibility/agents/docs-reliability-review.md:18-21](). |

Sources: [agent-compatibility/agents/compatibility-scan-review.md:1-6](), [agent-compatibility/agents/startup-review.md:1-6](), [agent-compatibility/agents/validation-review.md:1-6](), [agent-compatibility/agents/docs-reliability-review.md:1-6]()

## Scoring Model

The plugin uses a blended scoring model to provide a single Agent Compatibility Score.

### Blended Formula
The final score is a weighted average of the deterministic scanner results and the combined workflow observations:

```text
Agent Compatibility Score = round((deterministic * 0.7) + (workflow * 0.3))
```
[agent-compatibility/README.md:26-27](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:23-24]()

### Component Weights
The `workflow_score` itself is a rounded average of three specific behavioral checks [agent-compatibility/skills/check-agent-compatibility/SKILL.md:19-22]():
* **Startup Compatibility Score**: Measures guesswork required to boot [agent-compatibility/README.md:19]().
* **Validation Loop Score**: Measures practicality of verifying changes [agent-compatibility/README.md:20]().
* **Docs Reliability Score**: Measures match between docs and setup path [agent-compatibility/README.md:21]().

### Scoring Anchors
Agents are instructed to avoid round buckets and instead use specific anchors [agent-compatibility/agents/startup-review.md:25-31]():
* **~93/100**: Works within budget; standard prerequisites only.
* **~84/100**: Works after recovery steps or digging.
* **~68/100**: Manual/ambiguous; too expensive for normal agent use.
* **~27/100**: No credible path found.
* **~12/100**: Blocked on external secrets/infra.

Sources: [agent-compatibility/README.md:15-30](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:19-27](), [agent-compatibility/agents/startup-review.md:25-31]()

## CLI Usage Patterns

The plugin relies on the `agent-compatibility` npm package. It does not bundle the scanner code directly but executes it via `npx` [agent-compatibility/README.md:45-47]().

### Common Commands
The following patterns are used by the `compatibility-scan-review` agent to interact with the CLI:

| Pattern | Description |
| :--- | :--- |
| `npx -y agent-compatibility@latest .` | Default scan with compact terminal dashboard [agent-compatibility/README.md:52](). |
| `npx -y agent-compatibility@latest --json .` | Structured output for agent reasoning [agent-compatibility/README.md:58](). |
| `npx -y agent-compatibility@latest --md .` | Markdown output for direct user reporting [agent-compatibility/README.md:64](). |
| `npx -y agent-compatibility@latest . --config <path>` | Override ignored paths or scoring weights [agent-compatibility/README.md:76](). |

Sources: [agent-compatibility/README.md:45-78](), [agent-compatibility/agents/compatibility-scan-review.md:18]()

## Data Flow and Entities

The following diagram maps high-level plugin concepts to the specific manifest definitions and code files defined in the repository.

"Entity Mapping: Plugin Concepts to Code"
```mermaid
graph LR
    subgraph "Plugin_Manifest"
        Manifest["agent-compatibility/.cursor-plugin/plugin.json"]
    end

    subgraph "Skills_Implementation"
        CheckSkill["agent-compatibility/skills/check-agent-compatibility/SKILL.md"]
    end

    subgraph "Agents_Prompts_Logic"
        StartAgent["agent-compatibility/agents/startup-review.md"]
        ValidAgent["agent-compatibility/agents/validation-review.md"]
        DocAgent["agent-compatibility/agents/docs-reliability-review.md"]
        ScanAgent["agent-compatibility/agents/compatibility-scan-review.md"]
    end

    Manifest -- "defines skills" --> CheckSkill
    Manifest -- "defines agents" --> StartAgent
    Manifest -- "defines agents" --> ValidAgent
    Manifest -- "defines agents" --> DocAgent
    Manifest -- "defines agents" --> ScanAgent

    CheckSkill -- "Orchestrates" --> ScanAgent
    CheckSkill -- "Orchestrates" --> StartAgent
    CheckSkill -- "Orchestrates" --> ValidAgent
    CheckSkill -- "Orchestrates" --> DocAgent
```
Sources: [agent-compatibility/.cursor-plugin/plugin.json:30-31](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:14-17]()

---

# Page: Dyl Stack Plugin

# Dyl Stack Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-team-kit/.cursor-plugin/plugin.json](cursor-team-kit/.cursor-plugin/plugin.json)
- [cursor-team-kit/README.md](cursor-team-kit/README.md)
- [cursor-team-kit/agents/ci-watcher.md](cursor-team-kit/agents/ci-watcher.md)
- [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md)
- [cursor-team-kit/skills/control-cli/SKILL.md](cursor-team-kit/skills/control-cli/SKILL.md)
- [cursor-team-kit/skills/control-ui/SKILL.md](cursor-team-kit/skills/control-ui/SKILL.md)
- [cursor-team-kit/skills/fix-ci/SKILL.md](cursor-team-kit/skills/fix-ci/SKILL.md)
- [cursor-team-kit/skills/get-pr-comments/SKILL.md](cursor-team-kit/skills/get-pr-comments/SKILL.md)
- [cursor-team-kit/skills/loop-on-ci/SKILL.md](cursor-team-kit/skills/loop-on-ci/SKILL.md)
- [cursor-team-kit/skills/review-and-ship/SKILL.md](cursor-team-kit/skills/review-and-ship/SKILL.md)
- [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md](cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [cursor-team-kit/skills/verify-this/SKILL.md](cursor-team-kit/skills/verify-this/SKILL.md)
- [cursor-team-kit/skills/what-did-i-get-done/SKILL.md](cursor-team-kit/skills/what-did-i-get-done/SKILL.md)

</details>



## Purpose and Scope

The `dyl-stack` plugin provides a personal agent workflow style layered on top of the rigorous execution foundations established by `pstack`, `cursor-team-kit`, and `thermos`. It extends core orchestration mechanics with specialized developer workflows, strict root-cause analysis gates, visual design integration via Figma, paste-ready code review tooling, and automated PR hardening. This page documents the architecture, component behaviors, dependency structures, and execution flows of the `dyl-stack` plugin within the Cursor plugins marketplace.

Sources: [`pstack/.cursor-plugin/plugin.json:1-31`()](pstack/.cursor-plugin/plugin.json:1-31), [`cursor-team-kit/README.md:1-53`()](cursor-team-kit/README.md:1-53)

---

## Architectural Dependencies and Foundation

`dyl-stack` depends directly on three foundational plugin systems in the repository:
1. **`pstack`**: Supplies the core agent execution modes (`/poteto-mode`), multi-model review panels (`/interrogate`), structural reflection (`/reflect`), and architectural design flows (`/architect`) [pstack/skills/poteto-mode/SKILL.md:1-37](), [pstack/skills/interrogate/SKILL.md:1-31](), [pstack/skills/reflect/SKILL.md:1-50](), [pstack/skills/architect/SKILL.md:1-30]().
2. **`cursor-team-kit`**: Supplies team control surfaces (`control-cli`, `control-ui`), compiler verification (`check-compiler-errors`), and slop removal (`deslop`) [cursor-team-kit/README.md:1-35]().
3. **`thermos`**: Supplies high-strictness code quality reviews and parallel subagent safety auditing [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    A["User Request / Task"] --> B["dyl-mode Orchestrator"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    B --> C["poteto-mode SKILL.md"]
    B --> D["deslop SKILL.md"]
    B --> E["dyl-agent Subagent"]
    C --> F["interrogate SKILL.md"]
    D --> G["check-compiler-errors"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 1: Bridging Natural Language Space to Code Entity Space for Plugin Dependencies*

Sources: [`pstack/.cursor-plugin/plugin.json:1-31`()](pstack/.cursor-plugin/plugin.json:1-31), [`cursor-team-kit/README.md:1-35`()](cursor-team-kit/README.md:1-35), [`cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24`()](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24)

---

## Core Components

### `dyl-mode`
`dyl-mode` is the primary orchestrator skill of the stack. It enforces strict root-cause gating, execution under **The Algorithm**, merge validation gates, and live UI proof verification. It intercepts non-trivial tasks and routes them through deterministic validation steps before allowing commits or PR submissions [cursor-team-kit/skills/verify-this/SKILL.md:1-58]().

### `dyl-review`
`dyl-review` generates paste-ready code review comments structured with clear `🟢` (approve/minor), `🟡` (consider), and `🔴` (blocker/act on) verdicts. It enforces pragmatic evaluation matching lead judgment frameworks found in upstream review skills [cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md:71-88]().

### `dyl-ready-pr`
`dyl-ready-pr` performs deep code inspections to push an in-flight branch to merge-ready status. It checks compilation errors, applies slop reduction, verifies test suites, and cleans up commit histories [cursor-team-kit/skills/review-and-ship/SKILL.md:1-20]().

### `build-figma`
`build-figma` manages visual intake by consuming Figma node IDs, mapping design system tokens to code components, and invoking a visual judge subagent to ensure pixel-exact UI equivalence [cursor-team-kit/skills/control-ui/SKILL.md:1-30]().

### `principle-the-algorithm`
`principle-the-algorithm` is a core rule definition enforcing iterative elimination of hypotheses. It mandates that agents prove or disprove root causes before writing remediation code, preventing trial-and-error code churn [cursor-team-kit/skills/verify-this/SKILL.md:18-27]().

### `dyl-agent`
`dyl-agent` is the specialized subagent runtime spawned by `dyl-stack` components. It operates with custom system prompts tuned for high-rigor refactoring, rigorous test verification, and strict adherence to domain models [cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-23]().

Sources: [`cursor-team-kit/skills/verify-this/SKILL.md:1-58`()](cursor-team-kit/skills/verify-this/SKILL.md:1-58), [`cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24`()](cursor-team-kit/agents/thermo-nuclear-code-quality-review.md:1-24)

---

## Execution Flow and Gating Architecture

The following data flow outlines how tasks transition from natural language prompts through `dyl-stack` gates, leveraging `pstack` and `cursor-team-kit` routines.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    IN["/dyl-mode Feature Request"] --> P1["1. Parse Intent & Domain Model"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    P1 --> S1["architect SKILL.md"]
    S1 --> S2["build-figma Node Intake"]
    S2 --> S3["check-compiler-errors"]
    S3 --> S4["dyl-ready-pr Verification"]
    S4 --> OUT["Merge-Ready PR & Live UI Proof"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 2: Execution Flow from Natural Language Prompt to Merge-Ready Artifact*

Sources: [`cursor-team-kit/README.md:25-35`()](cursor-team-kit/README.md:25-35), [`cursor-team-kit/skills/review-and-ship/SKILL.md:1-20`()](cursor-team-kit/skills/review-and-ship/SKILL.md:1-20)

---

## Component Integration Reference

| Component | Type | Primary Dependency | Role & Execution Target |
|---|---|---|---|
| `dyl-mode` | Skill (Mode) | `pstack/poteto-mode` [pstack/skills/poteto-mode/SKILL.md:1-10]() | Root-cause gating, execution algorithm enforcement, and live UI proof verification |
| `dyl-review` | Skill | `pstack/interrogate` [pstack/skills/interrogate/SKILL.md:1-10]() | Generates structured review comments with `🟢`/`🟡`/`🔴` verdicts |
| `dyl-ready-pr` | Skill | `cursor-team-kit/review-and-ship` [cursor-team-kit/README.md:15-20]() | Deep branch review to achieve merge-ready status |
| `build-figma` | Skill | `pstack/arena` [pstack/skills/arena/SKILL.md:1-10]() | Figma node intake, token mapping, and visual judge validation |
| `principle-the-algorithm` | Rule / Principle | `pstack` core principles [pstack/skills/poteto-mode/SKILL.md:38-55]() | Enforces systematic hypothesis testing over trial-and-error |
| `dyl-agent` | Subagent | `pstack` subagent runtime [pstack/skills/poteto-mode/SKILL.md:50-60]() | Executes specialized tasks under strict architectural constraints |

Sources: [`cursor-team-kit/README.md:15-35`()](cursor-team-kit/README.md:15-35), [`cursor-team-kit/skills/review-and-ship/SKILL.md:1-20`()](cursor-team-kit/skills/review-and-ship/SKILL.md:1-20)

---

# Page: Agentic Orchestration Plugins

# Agentic Orchestration Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orchestrate/.cursor-plugin/plugin.json](orchestrate/.cursor-plugin/plugin.json)
- [orchestrate/assets/avatar.png](orchestrate/assets/avatar.png)

</details>



## Purpose and Scope

This document provides a high-level overview of the **Agentic Orchestration** plugins in the Cursor marketplace. These plugins enable complex, multi-step, and self-improving AI workflows. Unlike standard utility plugins, these tools focus on large-scale parallel execution, autonomous state management, and continuous workspace optimization.

The category consists of three primary plugins:
- **Orchestrate**: A high-rigor system for spawning and managing hierarchies of cloud-based agents [orchestrate/.cursor-plugin/plugin.json:1-5]().
- **Ralph Loop**: A mechanism for self-referential AI loops and iterative refinement [ralph-loop/.cursor-plugin/plugin.json:1-5]().
- **Continual Learning**: A system for incrementally updating workspace knowledge from chat transcripts [continual-learning/README.md:1-11]().

For detailed documentation, see the child pages: [Orchestrate Plugin](#3.2.1), [Ralph Loop Plugin](#3.2.2), and [Continual Learning Plugin](#3.2.3).

Sources: [orchestrate/.cursor-plugin/plugin.json:1-5](), [ralph-loop/.cursor-plugin/plugin.json:1-5](), [continual-learning/README.md:1-11]()

---

## Plugin Ecosystem Overview

The Agentic Orchestration category bridges the gap between single-prompt interactions and fully autonomous engineering workflows. The following diagram maps high-level orchestration concepts (Natural Language Space) to their underlying implementation files and entry points (Code Entity Space).

### System Architecture: Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PLAN["Parallel Cloud Orchestration"]
        LOOP["Self-Referential Loop"]
        MEM["Incremental Memory"]
    end

    subgraph "CodeEntitySpace"
        ORCH_PLUGIN["orchestrate/.cursor-plugin/plugin.json"]
        RALPH_HOOK["ralph-loop/hooks/stop-hook.sh"]
        CL_STOP["continual-learning/hooks/continual-learning-stop.ts"]
        UPDATER_AGENT["continual-learning/agents/agents-memory-updater.md"]
        AGENTS_DOC["AGENTS.md"]
    end

    PLAN -->|"defined by"| ORCH_PLUGIN
    LOOP -->|"intercepted by"| RALPH_HOOK
    MEM -->|"triggered by"| CL_STOP
    CL_STOP -->|"delegates to"| UPDATER_AGENT
    UPDATER_AGENT -->|"updates"| AGENTS_DOC
```

**Diagram: Orchestration Plugin Inter-dependencies and Code Mapping**

Sources: [orchestrate/.cursor-plugin/plugin.json:1-5](), [ralph-loop/hooks/hooks.json:9-16](), [continual-learning/hooks/continual-learning-stop.ts:7-18](), [continual-learning/agents/agents-memory-updater.md:1-10]()

---

## Orchestrate Plugin

The `orchestrate` plugin is designed for tasks that require massive parallelism or long-running execution. It uses a **Planner/Worker/Verifier** architecture to decompose a high-level goal into a graph of subtasks, persisting the execution state to disk.

### Key Capabilities
- **Parallel Fan-out**: Planners publish tasks that are picked up by parallel workers via the Cursor SDK [orchestrate/.cursor-plugin/plugin.json:1-31]().
- **State Lifecycle**: Manages task progression through a tree structure reconciled from disk and git, using `plan.json` and `state.json` [orchestrate/.cursor-plugin/plugin.json:1-31]().
- **Node Hierarchy**: Supports a hierarchy including Planners, Workers, Verifiers, and Subplanners to handle complex task decomposition [orchestrate/.cursor-plugin/plugin.json:1-31]().

For details, see [Orchestrate Plugin](#3.2.1).

Sources: [orchestrate/.cursor-plugin/plugin.json:1-31]()

---

## Ralph Loop Plugin

The `ralph-loop` plugin enables "self-referential" AI loops based on the Ralph Wiggum technique [ralph-loop/.cursor-plugin/plugin.json:1-5](). It allows an agent to repeatedly process the same prompt, observing its own progress through file changes and git history.

### Key Capabilities
- **Iterative Development**: Continuous while-true loops until a task is completed [ralph-loop/.cursor-plugin/plugin.json:1-5]().
- **Stop-Hook Mechanism**: The `stop-hook.sh` script intercepts agent exit events to determine if the loop should continue [ralph-loop/hooks/hooks.json:9-16]().
- **Capture Hook**: Uses `capture-response.sh` during the `afterAgentResponse` hook to monitor agent output [ralph-loop/hooks/hooks.json:4-8]().
- **Skill Ecosystem**: Includes `ralph-loop` for starting iterations and `cancel-ralph` to break the loop [ralph-loop/skills/ralph-loop/SKILL.md:1-54]().

For details, see [Ralph Loop Plugin](#3.2.2).

Sources: [ralph-loop/.cursor-plugin/plugin.json:1-30](), [ralph-loop/hooks/hooks.json:1-16](), [ralph-loop/skills/ralph-loop/SKILL.md:1-54]()

---

## Continual Learning Plugin

The `continual-learning` plugin implements an incremental background memory for the workspace [continual-learning/README.md:1-10](). It monitors chat transcripts and maintains an `AGENTS.md` file containing durable facts and user preferences.

### Continual Learning Execution Flow: Trigger Cadence to State Files

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TRANS["Transcript Delta Inspection"]
        CADENCE["Cadence & Trial Policy"]
    end

    subgraph "CodeEntitySpace"
        STOP_SCRIPT["continual-learning/hooks/continual-learning-stop.ts"]
        STATE_JSON[".cursor/hooks/state/continual-learning.json"]
        INDEX_JSON[".cursor/hooks/state/continual-learning-index.json"]
        UPDATER_MD["continual-learning/agents/agents-memory-updater.md"]
        OUTPUT_MD["AGENTS.md"]
    end

    TRANS --> STOP_SCRIPT
    CADENCE -->|"evaluates"| STOP_SCRIPT
    STOP_SCRIPT -->|"reads/writes"| STATE_JSON
    STOP_SCRIPT -->|"checks mtime"| INDEX_JSON
    STOP_SCRIPT -->|"spawns"| UPDATER_MD
    UPDATER_MD -->|"writes"| OUTPUT_MD
```

**Diagram: Continual Learning Data Flow and Code Mapping**

Sources: [continual-learning/hooks/continual-learning-stop.ts:7-204](), [continual-learning/agents/agents-memory-updater.md:7-32]()

### Key Capabilities
- **Incremental Processing**: Only processes new or modified transcripts by tracking `mtime` in `continual-learning-index.json` [continual-learning/hooks/continual-learning-stop.ts:7-10]().
- **Cadence Control**: Triggers based on configurable turn counts and time intervals (e.g., default 10 turns or 120 minutes) [continual-learning/hooks/continual-learning-stop.ts:11-15]().
- **Trial Mode**: Supports a high-frequency "trial" window for new users or workspaces (default 3 turns/15 minutes) [continual-learning/hooks/continual-learning-stop.ts:13-16]().
- **High-Signal Filtering**: The `agents-memory-updater` extracts durable workspace facts and recurring user corrections, limiting sections to 12 bullets to avoid noise [continual-learning/agents/agents-memory-updater.md:22-29]().
- **Orchestration Skill**: The `continual-learning` skill is `disable-model-invocation: true` to ensure it only runs when explicitly triggered by the hook or user [continual-learning/skills/continual-learning/SKILL.md:1-5]().

For details, see [Continual Learning Plugin](#3.2.3).

Sources: [continual-learning/hooks/continual-learning-stop.ts:7-204](), [continual-learning/README.md:1-11](), [continual-learning/agents/agents-memory-updater.md:7-32](), [continual-learning/skills/continual-learning/SKILL.md:1-24]()

---

## Summary of Orchestration Components

| Plugin | Primary Entity | Core File(s) | Role |
|:---|:---|:---|:---|
| **Orchestrate** | Planner/Worker/Verifier | `orchestrate/.cursor-plugin/plugin.json` | Parallel agent fan-out |
| **Ralph Loop** | `ralph-loop` skill | `ralph-loop/skills/ralph-loop/SKILL.md` | Iterative self-referential loops |
| **Continual Learning** | `agents-memory-updater` | `continual-learning/agents/agents-memory-updater.md` | Workspace memory maintenance |

Sources: [orchestrate/.cursor-plugin/plugin.json:1-31](), [ralph-loop/skills/ralph-loop/SKILL.md:1-54](), [continual-learning/agents/agents-memory-updater.md:1-10]()

---

# Page: Orchestrate Plugin

# Orchestrate Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orchestrate/.cursor-plugin/plugin.json](orchestrate/.cursor-plugin/plugin.json)
- [orchestrate/assets/avatar.png](orchestrate/assets/avatar.png)
- [orchestrate/skills/orchestrate/references/dispatcher.md](orchestrate/skills/orchestrate/references/dispatcher.md)
- [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/comment-cli.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/comment-cli.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/failure-handoff.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/failure-handoff.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/models-catalog.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts)
- [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts](orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts)
- [orchestrate/skills/orchestrate/scripts/adapters/index.ts](orchestrate/skills/orchestrate/scripts/adapters/index.ts)
- [orchestrate/skills/orchestrate/scripts/bun.lock](orchestrate/skills/orchestrate/scripts/bun.lock)
- [orchestrate/skills/orchestrate/scripts/cli/comments.ts](orchestrate/skills/orchestrate/scripts/cli/comments.ts)
- [orchestrate/skills/orchestrate/scripts/cli/task.ts](orchestrate/skills/orchestrate/scripts/cli/task.ts)
- [orchestrate/skills/orchestrate/scripts/cli/util.ts](orchestrate/skills/orchestrate/scripts/cli/util.ts)
- [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts](orchestrate/skills/orchestrate/scripts/core/agent-manager.ts)
- [orchestrate/skills/orchestrate/scripts/core/prompts.ts](orchestrate/skills/orchestrate/scripts/core/prompts.ts)
- [orchestrate/skills/orchestrate/scripts/core/redact-body.ts](orchestrate/skills/orchestrate/scripts/core/redact-body.ts)
- [orchestrate/skills/orchestrate/scripts/models.ts](orchestrate/skills/orchestrate/scripts/models.ts)
- [orchestrate/skills/orchestrate/scripts/package.json](orchestrate/skills/orchestrate/scripts/package.json)

</details>



## Purpose and Scope
The Orchestrate plugin enables large-scale, parallel agent execution by fanning out complex tasks across multiple Cursor cloud agents using the Cursor SDK. It implements a hierarchical node structure where a Planner decomposes a goal into discrete tasks, Workers execute those tasks on isolated branches, and Verifiers validate the results before the Planner integrates them [orchestrate/.cursor-plugin/plugin.json:1-5](). 

This document provides comprehensive technical documentation for the `orchestrate` plugin, covering its node hierarchy, CLI interface (`kickoff`, `run`, `spawn`, `respawn`, `tail`, `kill`, `comment`), `AgentManager` state machine, `plan.json` and `state.json` lifecycles, Slack mirroring, the Andon error mechanism, model catalog, test suite, and Cursor SDK integration patterns [orchestrate/.cursor-plugin/plugin.json:1-31]().

Sources: [orchestrate/.cursor-plugin/plugin.json:1-31]()

## Architecture Overview

The system operates as a distributed state machine coordinated via `plan.json` and `state.json` files. It bridges high-level natural language goals with lower-level git operations and SDK calls.

### Node Hierarchy

| Node Type | Role | Implementation Logic |
| :--- | :--- | :--- |
| **Planner (Root)** | The entry point. Decomposes the primary goal and owns the base branch. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:135-149]() |
| **Subplanner** | A recursive node that decomposes a slice of the project further into sub-tasks. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:71-72]() |
| **Worker** | Executes specific implementation tasks on a dedicated feature branch. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:108-149]() |
| **Verifier** | Performs focused acceptance criteria checks on a Worker's output. | [orchestrate/skills/orchestrate/scripts/core/prompts.ts:151-199]() |

Sources: [orchestrate/skills/orchestrate/scripts/core/prompts.ts:68-205]()

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    UserGoal["UserGoal"] --> CLI_Kickoff["registerTaskCommands_kickoff"]
    CLI_Kickoff --> SDK_Agent["Agent_create"]
    SDK_Agent --> RootPlanner["RootPlanner"]
    
    RootPlanner --> PlanJSON["PlanJSON"]
    PlanJSON --> AgentManager["AgentManager"]
    
    subgraph AgentManagerOrchestration
        AgentManager -->|"spawnTask"| WorkerAgent["WorkerAgent"]
        AgentManager -->|"reconcile"| StateJSON["StateJSON"]
        AgentManager -->|"postOrQueueComment"| SlackAdapter["SlackAdapter"]
    end
    
    WorkerAgent -->|"git_push"| Handoff["HandoffMarkdown"]
    Handoff --> AgentManager
```
*Figure 1: Natural language goal translation and agent execution pipeline.*

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:107-138](), [orchestrate/skills/orchestrate/scripts/core/prompts.ts:60-80](), [orchestrate/skills/orchestrate/scripts/adapters/slack/index.ts:2-5]()

## Core Components

### AgentManager State Machine
The `AgentManager` serves as the central authority for a workspace. It manages task lifecycles by reading `plan.json` and writing updates to `state.json` [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:170-177]().

**Key Functions:**
- `load(workspacePath)`: Initializes the manager, validates `plan.json`, and loads existing state [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:215-227]().
- `spawnTask(task)`: Uses the Cursor SDK to create a cloud agent and send the generated prompt [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:42-43]().
- `waitAndHandoff(task)`: Monitors an active run, classifies failure modes (such as OOM or network drops), and writes handoff files [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160]().

Sources: [orchestrate/skills/orchestrate/scripts/core/agent-manager.ts:42-227](), [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160]()

### Failure Classification
Orchestrate includes a failure mode classifier to help Planners and operators determine whether to retry or escalate [orchestrate/skills/orchestrate/scripts/core/failure-handoff.ts:7-11]().

| Failure Mode | Detection Logic |
| :--- | :--- |
| `oom` | "OOMKilled" or "out of memory" detected in output or SDK error [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:42-60](). |
| `cap-hit` | Run duration reaches or exceeds the configured timeout window [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:62-70](). |
| `network-drop` | SDK connectivity errors like `ETIMEDOUT` or `ECONNRESET` [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:92-100](). |
| `tool-error` | Errors specifically matching `tool_use_failed` [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:82-90](). |

Sources: [orchestrate/skills/orchestrate/scripts/core/failure-handoff.ts:7-11](), [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:42-110]()

### Model Catalog
Orchestrate uses a prescriptive model catalog to map task types to appropriate reasoning tiers [orchestrate/skills/orchestrate/scripts/models.ts:1-20](). The catalog can be verified using the `--check` probe tool, which detects `invalid_model` responses from the SDK [orchestrate/skills/orchestrate/scripts/tools/probe-models.ts:10-30](), [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts:6-35]().

| Slug | Base Model | Use Case |
| :--- | :--- | :--- |
| `claude-opus-4-8` | Claude Opus | Default for **Verifiers** (judgment-heavy verification) [orchestrate/skills/orchestrate/scripts/models.ts:25-38](). |
| `gpt-5.5-high-fast` | GPT-5.5 | Default for **Workers** (balanced speed and correctness) [orchestrate/skills/orchestrate/scripts/models.ts:56-75](). |
| `claude-opus-4-8-thinking-xhigh` | Claude Opus | Default for **Subplanners** (complex decomposition) [orchestrate/skills/orchestrate/scripts/models.ts:98-112](). |

Sources: [orchestrate/skills/orchestrate/scripts/models.ts:23-165](), [orchestrate/skills/orchestrate/scripts/__tests__/probe-models.test.ts:1-60]()

## CLI Tooling

The Orchestrate CLI (`cli.ts`) provides entry points for managing orchestration trees.

### Lifecycle Commands
- **kickoff**: Spawns a root planner for a given goal [orchestrate/skills/orchestrate/scripts/cli/task.ts:107-126](). Includes deduplication via `findActiveRootPlanner` to adopt recent matching active runs unless `--force` is provided [orchestrate/skills/orchestrate/scripts/cli/task.ts:153-168](), [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts:12-52]().
- **run**: Executes `runOrchestrateLoop` to reconcile pending tasks, wait for handoffs, and update states iteratively [orchestrate/skills/orchestrate/scripts/cli/task.ts:50-75]().
- **spawn / respawn**: Manually trigger or retry tasks within an existing plan structure [orchestrate/skills/orchestrate/scripts/cli/util.ts:212-234]().
- **kill**: Crawls git state to terminate all active cloud runs in a tree [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]().
- **tail**: Streams logs from active runs [orchestrate/skills/orchestrate/scripts/cli/task.ts:125]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:50-168](), [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-234](), [orchestrate/skills/orchestrate/scripts/__tests__/kickoff-dedupe.test.ts:12-52]()

### Communication and Safety
- **comment**: Posts Slack comments or uploads files into run threads [orchestrate/skills/orchestrate/scripts/cli/comments.ts:32-69](). Requires workspace scoping to maintain thread boundaries [orchestrate/skills/orchestrate/scripts/cli/comments.ts:40-42]().
- **Redaction**: Filters comment bodies through `redactBody` to strip tokens, passwords, absolute local paths (`/Users/`, `/workspace/`), and bare 40-character SHAs [orchestrate/skills/orchestrate/scripts/core/redact-body.ts:1-30]().
- **Comment Retry Queue**: Persists required comments failing due to temporary Slack outages into `comment-retry-queue.json` for automatic retry during subsequent reconcile loops [orchestrate/skills/orchestrate/scripts/core/comment-retry-queue.ts:12-115](), [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts:79-123]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/comments.ts:32-69](), [orchestrate/skills/orchestrate/scripts/core/redact-body.ts:1-30](), [orchestrate/skills/orchestrate/scripts/core/comment-retry-queue.ts:12-115](), [orchestrate/skills/orchestrate/scripts/__tests__/comment-retry-queue.test.ts:79-123]()

## Integration Mechanisms

### Slack Mirroring
The `AgentManager` mirrors execution progress to Slack, establishing a root message during `kickoff` and threaded messages for individual tasks [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:64-94](). The `SlackApiAdapter` delegates web API operations [orchestrate/skills/orchestrate/scripts/adapters/index.ts:5-11]().

Sources: [orchestrate/skills/orchestrate/scripts/__tests__/agent-manager-slack-mirror.test.ts:64-94](), [orchestrate/skills/orchestrate/scripts/adapters/index.ts:1-11]()

### Andon Mechanism
When a task fails, the system signals an error via the Andon mechanism, generating a specialized failure handoff with context to assist the Planner [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-160](). If an agent finishes without providing a structured handoff section, a `finished-no-handoff.md` sidecar artifact is created [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:163-204]().

Sources: [orchestrate/skills/orchestrate/scripts/__tests__/wait-handoff-failure.test.ts:120-204]()

### Git Lifecycle
- **State Persistence**: `plan.json` and `state.json` files are maintained inside workspace directories [orchestrate/skills/orchestrate/scripts/cli/task.ts:52-55]().
- **Branching**: Workers execute on dedicated feature branches mapped in `TaskState.branch` [orchestrate/skills/orchestrate/scripts/schemas.ts:12-18]().
- **Tree Reconciliation**: Commands like `kill` and `tail` use `collectRunningAgentsInTree` to inspect workspace states across orchestration branches [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]().

Sources: [orchestrate/skills/orchestrate/scripts/cli/task.ts:52-55](), [orchestrate/skills/orchestrate/scripts/cli/util.ts:127-183]()

## Implementation Detail: Prompt Generation

Prompts are rendered using templates stored in `orchestrate/skills/orchestrate/prompts/`. The `renderPromptTemplate` function performs strict variable substitution and validates that no unrendered placeholders remain [orchestrate/skills/orchestrate/scripts/core/prompts.ts:24-53]().

```mermaid
graph LR
    subgraph PromptAssembly
        T["WorkerPromptTemplate"] --> R["renderPromptTemplate"]
        V["TemplateVariables"] --> R
        U["buildUpstreamHandoffsSection"] --> R
        S["buildSlackBlock"] --> R
    end
    R --> FinalPrompt["FinalAgentPromptString"]
```
*Figure 2: Prompt assembly and variable injection flow.*

Sources: [orchestrate/skills/orchestrate/scripts/core/prompts.ts:24-53](), [orchestrate/skills/orchestrate/scripts/core/prompts.ts:87-149]()

---

# Page: Ralph Loop Plugin

# Ralph Loop Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continual-learning/.cursor-plugin/plugin.json](continual-learning/.cursor-plugin/plugin.json)
- [continual-learning/LICENSE](continual-learning/LICENSE)
- [continual-learning/README.md](continual-learning/README.md)
- [continual-learning/agents/agents-memory-updater.md](continual-learning/agents/agents-memory-updater.md)
- [continual-learning/assets/avatar.png](continual-learning/assets/avatar.png)
- [continual-learning/hooks/continual-learning-stop.ts](continual-learning/hooks/continual-learning-stop.ts)
- [continual-learning/hooks/hooks.json](continual-learning/hooks/hooks.json)
- [continual-learning/skills/continual-learning/SKILL.md](continual-learning/skills/continual-learning/SKILL.md)

</details>



## Purpose and Scope

This document covers the Ralph Loop Plugin (`ralph-loop`), a meta-plugin that enables continuous self-referential AI loops for iterative development [ralph-loop/.cursor-plugin/plugin.json:1-5](). The plugin implements the "Ralph Wiggum technique" pioneered by Geoffrey Huntley, feeding the same prompt back to the AI agent after every turn until task completion criteria are met [ralph-loop/skills/ralph-loop-help/SKILL.md:14-18]().

Sources: [ralph-loop/.cursor-plugin/plugin.json:1-30]()

---

## Core Concept: The Ralph Wiggum Technique

The Ralph Loop implements an iterative development pattern where the AI agent receives the **same prompt** repeatedly [ralph-loop/skills/ralph-loop/SKILL.md:10-11](). The "self-referential" aspect comes from the agent observing its own previous work in the file system and git history rather than feeding tool outputs back as direct message inputs [ralph-loop/skills/ralph-loop-help/SKILL.md:17-18]().

Each iteration follows this cycle:
1. The agent receives the identical original prompt [ralph-loop/skills/ralph-loop-help/SKILL.md:21-22]().
2. The agent modifies source files based on the current workspace state [ralph-loop/skills/ralph-loop-help/SKILL.md:23-24]().
3. The agent attempts to complete the turn [ralph-loop/hooks/stop-hook.sh:4-5]().
4. The stop hook (`stop-hook.sh`) intercepts the completion event [ralph-loop/hooks/stop-hook.sh:9-10]().
5. The hook feeds the identical prompt back as a `followup_message` [ralph-loop/hooks/stop-hook.sh:79-84]().
6. The agent observes its previous modifications in the working tree and iterates further [ralph-loop/skills/ralph-loop-help/SKILL.md:25-26]().

Sources: [ralph-loop/skills/ralph-loop-help/SKILL.md:14-27](), [ralph-loop/skills/ralph-loop/SKILL.md:10-44](), [ralph-loop/hooks/stop-hook.sh:44-55]()

---

## Architecture Overview

### Component Structure and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space: User Intents"
        INTENT_START["Start Iterative Loop"]
        INTENT_CANCEL["Cancel Active Loop"]
        INTENT_HELP["Explain Ralph Technique"]
    end

    subgraph "Code Entity Space: Skill Files"
        SKILL_RALPH["ralph-loop/skills/ralph-loop/SKILL.md"]
        SKILL_CANCEL["ralph-loop/skills/cancel-ralph/SKILL.md"]
        SKILL_HELP["ralph-loop/skills/ralph-loop-help/SKILL.md"]
    end

    subgraph "Code Entity Space: Hook Config & Scripts"
        HOOKS_JSON["ralph-loop/hooks/hooks.json"]
        STOP_SH["ralph-loop/hooks/stop-hook.sh"]
        CAPTURE_SH["ralph-loop/hooks/capture-response.sh"]
    end

    subgraph "State Entity Space: Scratchpad & Flags"
        SCRATCHPAD[".cursor/ralph/scratchpad.md"]
        DONE_FLAG[".cursor/ralph/done"]
    end

    INTENT_START --> SKILL_RALPH
    INTENT_CANCEL --> SKILL_CANCEL
    INTENT_HELP --> SKILL_HELP

    SKILL_RALPH -->|"writes frontmatter+prompt"| SCRATCHPAD
    SKILL_CANCEL -->|"rm -rf"| SCRATCHPAD
    SKILL_CANCEL -->|"rm -rf"| DONE_FLAG

    HOOKS_JSON -->|"registers afterAgentResponse"| CAPTURE_SH
    HOOKS_JSON -->|"registers stop"| STOP_SH

    CAPTURE_SH -->|"touches when promise met"| DONE_FLAG
    STOP_SH -->|"reads iteration and limits"| SCRATCHPAD
    STOP_SH -->|"checks presence"| DONE_FLAG
    STOP_SH -->|"updates iteration count"| SCRATCHPAD
```

**Diagram: Natural Language to Code Entity Space for Ralph Loop Components**

Sources: [ralph-loop/.cursor-plugin/plugin.json:28-29](), [ralph-loop/hooks/hooks.json:1-16](), [ralph-loop/skills/ralph-loop/SKILL.md:18-28]()

---

### State Management

The plugin maintains execution state within the `.cursor/ralph/` directory [ralph-loop/skills/ralph-loop/SKILL.md:18]() using two primary files:

| File Path | Purpose | Created By | Consumed By |
|-----------|---------|------------|-------------|
| `.cursor/ralph/scratchpad.md` | Stores YAML frontmatter (`iteration`, `max_iterations`, `completion_promise`) and the raw user prompt body | `ralph-loop` skill [ralph-loop/skills/ralph-loop/SKILL.md:18-28]() | `stop-hook.sh` [ralph-loop/hooks/stop-hook.sh:16]() |
| `.cursor/ralph/done` | Flag file indicating the completion promise was detected in an agent response | `capture-response.sh` [ralph-loop/hooks/capture-response.sh:16](), [ralph-loop/hooks/capture-response.sh:43]() | `stop-hook.sh` [ralph-loop/hooks/stop-hook.sh:17](), [ralph-loop/hooks/stop-hook.sh:44]() |

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:18-39](), [ralph-loop/hooks/stop-hook.sh:14-17](), [ralph-loop/hooks/capture-response.sh:14-16]()

---

## Hook System Implementation

### Hook Registration

The plugin declares its event bindings in `ralph-loop/hooks/hooks.json`:
- **`afterAgentResponse`**: Triggers `ralph-loop/hooks/capture-response.sh` [ralph-loop/hooks/hooks.json:4-8]().
- **`stop`**: Triggers `ralph-loop/hooks/stop-hook.sh` [ralph-loop/hooks/hooks.json:9-14]().

Sources: [ralph-loop/hooks/hooks.json:1-16]()

---

### Stop Hook Script Execution and State Machine

```mermaid
stateDiagram-v2
    [*] --> CheckStateFile: "stop event triggers stop-hook.sh"
    
    CheckStateFile --> ExitNormal: "scratchpad.md missing (exit 0)"
    CheckStateFile --> ParseFrontmatter: "scratchpad.md exists"
    
    ParseFrontmatter --> ValidateNumeric
    ValidateNumeric --> CorruptedExit: "invalid iteration/max_iterations"
    ValidateNumeric --> CheckDoneFlag: "numeric validation passes"
    
    CheckDoneFlag --> PromiseFulfilled: "done flag exists (.cursor/ralph/done)"
    CheckDoneFlag --> CheckMaxIterations: "no done flag present"
    
    CheckMaxIterations --> MaxLimitReached: "iteration >= max_iterations"
    CheckMaxIterations --> ExtractPrompt: "under max limit"
    
    ExtractPrompt --> CorruptedExit: "prompt text empty"
    ExtractPrompt --> IncrementIteration: "prompt text valid"
    
    IncrementIteration --> BuildFollowupMessage
    BuildFollowupMessage --> OutputJson: "jq -n --arg msg FOLLOWUP"
    
    OutputJson --> [*]
    PromiseFulfilled --> CleanupAndExit: "rm scratchpad.md done"
    MaxLimitReached --> CleanupAndExit: "rm scratchpad.md done"
    CorruptedExit --> CleanupAndExit: "rm scratchpad.md done"
    
    CleanupAndExit --> [*]
    ExitNormal --> [*]
```

**Diagram: stop-hook.sh Execution State Machine**

Sources: [ralph-loop/hooks/stop-hook.sh:1-86]()

---

### Completion Promise Detection (`capture-response.sh`)

The `afterAgentResponse` hook executes `ralph-loop/hooks/capture-response.sh` to monitor assistant outputs [ralph-loop/hooks/hooks.json:4-8](). 
- It reads response data via standard input [ralph-loop/hooks/capture-response.sh:12]().
- It checks for the `<promise>` tag matching the configured completion criteria [ralph-loop/hooks/capture-response.sh:40-43]().

Sources: [ralph-loop/hooks/capture-response.sh:1-46]()

---

## Skills Reference

### `ralph-loop` Skill
- **File:** `ralph-loop/skills/ralph-loop/SKILL.md` [ralph-loop/skills/ralph-loop/SKILL.md:1-54]()
- **Trigger:** User requests an iterative loop or autonomous task execution [ralph-loop/skills/ralph-loop/SKILL.md:10-11]().

### `cancel-ralph` Skill
- **File:** `ralph-loop/skills/cancel-ralph/SKILL.md` [ralph-loop/skills/cancel-ralph/SKILL.md:1-28]()
- **Trigger:** User asks to stop, abort, or cancel an active Ralph loop [ralph-loop/skills/cancel-ralph/SKILL.md:10]().

### `ralph-loop-help` Skill
- **File:** `ralph-loop/skills/ralph-loop-help/SKILL.md` [ralph-loop/skills/ralph-loop-help/SKILL.md:1-81]()
- **Trigger:** User asks what Ralph Loop is or requests usage guidance [ralph-loop/skills/ralph-loop-help/SKILL.md:10]().

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:1-54](), [ralph-loop/skills/cancel-ralph/SKILL.md:1-28](), [ralph-loop/skills/ralph-loop-help/SKILL.md:1-81]()

---

## Complete Iteration Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Skill as "ralph-loop/skills/ralph-loop/SKILL.md"
    participant Scratchpad as ".cursor/ralph/scratchpad.md"
    participant Capture as "ralph-loop/hooks/capture-response.sh"
    participant DoneFlag as ".cursor/ralph/done"
    participant StopHook as "ralph-loop/hooks/stop-hook.sh"
    
    User->>Agent: "Start ralph loop..."
    Agent->>Skill: Invoke skill execution
    Skill->>Scratchpad: Write frontmatter & task prompt
    Skill-->>Agent: Confirm loop active
    
    loop Iteration N
        Agent->>Agent: Work on task, modify source files
        Agent->>Capture: Trigger afterAgentResponse hook
        Capture->>Scratchpad: Read completion_promise
        Capture->>Capture: Scan text for <promise>...</promise>
        
        alt Promise found
            Capture->>DoneFlag: touch .cursor/ralph/done
        end
        
        Agent->>StopHook: Trigger stop hook event
        StopHook->>Scratchpad: Read iteration, max_iterations, promise
        StopHook->>DoneFlag: Check if done flag exists
        
        alt Done flag exists
            StopHook->>Scratchpad: Remove state files
            StopHook-->>Agent: Exit loop
        else Max iterations reached
            StopHook->>Scratchpad: Remove state files
            StopHook-->>Agent: Exit loop
        else Continue Loop
            StopHook->>Scratchpad: Increment iteration
            StopHook-->>Agent: Return followup message
        end
    end
```

**Diagram: Complete Sequence of a Ralph Loop Iteration**

Sources: [ralph-loop/hooks/stop-hook.sh:1-86](), [ralph-loop/hooks/capture-response.sh:1-46](), [ralph-loop/skills/ralph-loop/SKILL.md:18-44]()

---

## Usage Patterns and Best Practices

### Writing Effective Prompts
- **Define explicit completion criteria:** Vague objectives prevent automated convergence [ralph-loop/skills/ralph-loop-help/SKILL.md:61-68]().
- **Set safety limits:** Always configure `--max-iterations N` to prevent runaway loops [ralph-loop/skills/ralph-loop/SKILL.md:49]().

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:45-51](), [ralph-loop/skills/ralph-loop-help/SKILL.md:61-73]()

---

# Page: Continual Learning Plugin

# Continual Learning Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continual-learning/.cursor-plugin/plugin.json](continual-learning/.cursor-plugin/plugin.json)
- [continual-learning/LICENSE](continual-learning/LICENSE)
- [continual-learning/README.md](continual-learning/README.md)
- [continual-learning/agents/agents-memory-updater.md](continual-learning/agents/agents-memory-updater.md)
- [continual-learning/assets/avatar.png](continual-learning/assets/avatar.png)
- [continual-learning/hooks/continual-learning-stop.ts](continual-learning/hooks/continual-learning-stop.ts)
- [continual-learning/hooks/hooks.json](continual-learning/hooks/hooks.json)
- [continual-learning/skills/continual-learning/SKILL.md](continual-learning/skills/continual-learning/SKILL.md)

</details>



The Continual Learning plugin provides an automated mechanism for Cursor to incrementally extract durable user preferences and workspace facts from chat transcripts. It combines event-driven hook logic (`continual-learning-stop.ts`) [continual-learning/hooks/continual-learning-stop.ts:7-10]() with a specialized subagent (`agents-memory-updater.md`) [continual-learning/agents/agents-memory-updater.md:1-5]() to maintain an up-to-date `AGENTS.md` memory store without generating noisy rewrites or redundant LLM processing.

Sources: [continual-learning/README.md:1-10](), [continual-learning/hooks/continual-learning-stop.ts:7-10](), [continual-learning/agents/agents-memory-updater.md:1-5]()

## Architecture and Data Flow

The plugin operates through three primary layers: the stop-hook execution script (`continual-learning-stop.ts`), the orchestrator skill (`continual-learning`), and the underlying subagent (`agents-memory-updater`). Runtime state is persisted locally, and transcript processing is managed incrementally via an index file.

### Component Interaction Diagram

Title: Continual Learning Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserTurnCompleted"]
    end

    subgraph "CodeEntitySpace"
        StopInput["StopHookInput"]
        StopScript["continual-learning-stop.ts"]
        StateStore["ContinuousLearningState"]
        Skill["continual-learning Skill"]
        Updater["agents-memory-updater.md"]
        AgentsMD["AGENTS.md"]
    end

    UserIntent --> StopInput
    StopInput --> StopScript
    StopScript --> StateStore
    StopScript --> Skill
    Skill --> Updater
    Updater --> AgentsMD
```
Sources: [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:65-123](), [continual-learning/skills/continual-learning/SKILL.md:15-18](), [continual-learning/agents/agents-memory-updater.md:1-32]()

## Stop-Hook Cadence Logic

The plugin registers a `stop` hook in `hooks.json` [continual-learning/hooks/hooks.json:4-8]() that executes `continual-learning-stop.ts` via the Bun runtime after every agent turn [continual-learning/hooks/hooks.json:6]().

### Cadence State and Evaluation Functions

The script parses incoming JSON from `stdin` into a `StopHookInput` interface [continual-learning/hooks/continual-learning-stop.ts:20-26]() and loads runtime parameters via `loadState()` [continual-learning/hooks/continual-learning-stop.ts:65-115](). It verifies whether a turn should be counted using `shouldCountTurn(input)` [continual-learning/hooks/continual-learning-stop.ts:137-139](), which checks if `input.status === "completed"` and `input.loop_count === 0` [continual-learning/hooks/continual-learning-stop.ts:138]().

The cadence evaluation uses:
*   **Turn Count**: Managed via `turnsSinceLastRun` [continual-learning/hooks/continual-learning-stop.ts:31]() against `CONTINUAL_LEARNING_MIN_TURNS` [continual-learning/hooks/continual-learning-stop.ts:195-198]().
*   **Time Interval**: Evaluates elapsed time against `CONTINUAL_LEARNING_MIN_MINUTES` [continual-learning/hooks/continual-learning-stop.ts:199-202]().
*   **Generation Deduplication**: Prevents duplicate processing by comparing `input.generation_id` against `state.lastProcessedGenerationId` [continual-learning/hooks/continual-learning-stop.ts:151-155]().

Sources: [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:65-115](), [continual-learning/hooks/continual-learning-stop.ts:137-202]()

### Trial Mode Configuration

When `CONTINUAL_LEARNING_TRIAL_MODE` (or legacy `CONTINUOUS_LEARNING_TRIAL_MODE`) is enabled, the plugin activates aggressive trigger thresholds during an initial window defined by `CONTINUAL_LEARNING_TRIAL_DURATION_MINUTES` [continual-learning/hooks/continual-learning-stop.ts:162-194]().

| Setting | Default Value | Trial Mode Value | Environment Variable |
| :--- | :--- | :--- | :--- |
| Min Turns | 10 | 3 | `CONTINUAL_LEARNING_MIN_TURNS` / `CONTINUOUS_LEARNING_MIN_TURNS` |
| Min Minutes | 120 | 15 | `CONTINUAL_LEARNING_MIN_MINUTES` / `CONTINUOUS_LEARNING_MIN_MINUTES` |
| Trial Duration | N/A | 1440 (24h) | `CONTINUAL_LEARNING_TRIAL_DURATION_MINUTES` / `CONTINUOUS_LEARNING_TRIAL_DURATION_MINUTES` |

Sources: [continual-learning/hooks/continual-learning-stop.ts:11-15](), [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:137-205](), [continual-learning/README.md:37-58]()

## Memory Update Implementation

When cadence thresholds are satisfied, the hook emits a `FOLLOWUP_MESSAGE` instructing the agent to invoke the `continual-learning` skill [continual-learning/hooks/continual-learning-stop.ts:17-18]().

### Orchestration and Subagent Delegation

The `continual-learning` skill has `disable-model-invocation: true` set in its frontmatter to prevent autonomous triggering during standard coding workflows [continual-learning/skills/continual-learning/SKILL.md:4](). It delegates execution entirely to the `agents-memory-updater` subagent [continual-learning/skills/continual-learning/SKILL.md:17]().

Title: Memory Update
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserCorr["UserCorrectionsAndPreferences"]
        WorkFact["DurableWorkspaceFacts"]
    end

    subgraph "CodeEntitySpace"
        Updater["agents-memory-updater.md"]
        IndexFile["continual-learning-index.json"]
        AgentsMD["AGENTS.md"]
        TranscriptDir["agent-transcripts/"]
    end

    Updater -- "scans" --> TranscriptDir
    Updater -- "reads" --> IndexFile
    Updater -- "extracts" --> UserCorr
    Updater -- "extracts" --> WorkFact
    UserCorr -- "updates" --> AgentsMD
    WorkFact -- "updates" --> AgentsMD
    Updater -- "refreshes" --> IndexFile
```
Sources: [continual-learning/skills/continual-learning/SKILL.md:1-5](), [continual-learning/skills/continual-learning/SKILL.md:15-18](), [continual-learning/agents/agents-memory-updater.md:1-32]()

### Incremental Transcript Processing

To optimize performance and avoid redundant processing, `agents-memory-updater` inspects transcript files under `~/.cursor/projects/<workspace-slug>/agent-transcripts/` using an incremental index stored at `.cursor/hooks/state/continual-learning-index.json` [continual-learning/agents/agents-memory-updater.md:20-22](). It evaluates file modification times (`mtime`), refreshes active entries, and removes index records for deleted transcripts [continual-learning/agents/agents-memory-updater.md:30]().

Sources: [continual-learning/agents/agents-memory-updater.md:20-30]()

### AGENTS.md Update Constraints

The updater enforces strict content and formatting guardrails:
*   **Allowed Sections**: Permits only `## Learned User Preferences` and `## Learned Workspace Facts` [continual-learning/agents/agents-memory-updater.md:37-39]().
*   **Bullet Limits**: Caps each learned section at a maximum of 12 bullet points [continual-learning/agents/agents-memory-updater.md:29]().
*   **Exclusions**: Explicitly excludes secrets, private data, one-off instructions, rationale blocks, and evidence/confidence tags [continual-learning/agents/agents-memory-updater.md:40-42]().
*   **Idempotency**: If no net-new facts or preferences emerge, `AGENTS.md` remains untouched, and the subagent responds with the exact string: `No high-signal memory updates.` [continual-learning/agents/agents-memory-updater.md:31-32]().

Sources: [continual-learning/agents/agents-memory-updater.md:15-47](), [continual-learning/README.md:11-16](), [continual-learning/README.md:60-68]()

---

# Page: Canvas and Utility Plugins

# Canvas and Utility Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-canvas/.cursor-plugin/plugin.json](docs-canvas/.cursor-plugin/plugin.json)
- [docs-canvas/assets/avatar.png](docs-canvas/assets/avatar.png)
- [pr-review-canvas/.cursor-plugin/plugin.json](pr-review-canvas/.cursor-plugin/plugin.json)
- [pr-review-canvas/assets/avatar.png](pr-review-canvas/assets/avatar.png)
- [pr-review-canvas/skills/pr-review-canvas/SKILL.md](pr-review-canvas/skills/pr-review-canvas/SKILL.md)

</details>



This page provides a high-level overview of **Canvas plugins** and **Utility plugins** within the Cursor plugin ecosystem. These plugins extend Cursor's capabilities by rendering interactive visual surfaces for complex workflows like pull request reviews and documentation, and by providing patterns for agent-to-tool communication and pedagogical roadmaps.

As a parent page, this section introduces the architectural scope of these tools. For deep technical details, see the child pages:
- [Canvas Plugins](#3.3.1)
- [CLI for Agents and Teaching Plugins](#3.3.2)

Sources: [pr-review-canvas/.cursor-plugin/plugin.json:1-30](), [docs-canvas/.cursor-plugin/plugin.json:1-29](), [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

## Overview

Canvas and Utility plugins bridge the gap between standard chat interfaces and specialized developer workflows. While Canvas plugins focus on high-fidelity visual rendering of code and data, Utility plugins like `cli-for-agent` and `teaching` focus on interaction models between AI agents, local tools, and structured learning paths.

- **Canvas Plugins**: `pr-review-canvas` and `docs-canvas` use the Cursor Canvas SDK to render non-linear, interactive views [pr-review-canvas/.cursor-plugin/plugin.json:2-5](), [docs-canvas/.cursor-plugin/plugin.json:2-5]().
- **Utility Plugins**: `cli-for-agent` provides patterns for building agent-friendly command-line interfaces, while `teaching` focuses on skill mapping and practice plans [cli-for-agent/.cursor-plugin/plugin.json:2-5]().

Sources: [pr-review-canvas/.cursor-plugin/plugin.json:1-30](), [docs-canvas/.cursor-plugin/plugin.json:1-29](), [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

## Plugin Taxonomy

### Diagram: Canvas and Utility Plugin Landscape

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_PR[""User: Review PR diff""]
        NL_TEA[""User: Create learning path""]
    end

    subgraph "Code_Entity_Space"
        PRC["pr-review-canvas/.cursor-plugin/plugin.json"]
        DOC["docs-canvas/.cursor-plugin/plugin.json"]
        CLI["cli-for-agent/.cursor-plugin/plugin.json"]
        SKILL_PR["pr-review-canvas/skills/pr-review-canvas/SKILL.md"]
    end

    NL_PR --> PRC
    NL_TEA --> CLI
    PRC -->|"defines"| SKILL_PR
```
Sources: [pr-review-canvas/.cursor-plugin/plugin.json:1-30](), [docs-canvas/.cursor-plugin/plugin.json:1-29](), [cli-for-agent/.cursor-plugin/plugin.json:1-29](), [pr-review-canvas/skills/pr-review-canvas/SKILL.md:1-10]()

## Canvas Plugins

Canvas plugins leverage the Cursor Canvas SDK to move beyond flat text responses, structuring information for optimal human comprehension.

- **`pr-review-canvas`**: Re-organizes GitHub PR diffs into a comprehension-first layout by grouping changes into core logic, wiring and integration, and boilerplate [pr-review-canvas/skills/pr-review-canvas/SKILL.md:25-33](). It also supports pseudocode distillation and concrete example tracing [pr-review-canvas/skills/pr-review-canvas/SKILL.md:35-43](). For details, see [Canvas Plugins](#3.3.1).
- **`docs-canvas`**: Renders architecture notes, API references, and runbooks as navigable surfaces with overview cards and mixed prose/diagram sections [docs-canvas/.cursor-plugin/plugin.json:2-5](). For details, see [Canvas Plugins](#3.3.1).

Sources: [pr-review-canvas/skills/pr-review-canvas/SKILL.md:13-45](), [docs-canvas/.cursor-plugin/plugin.json:1-29]()

## Utility and Teaching Plugins

Utility plugins establish robust patterns for agent-environment interactions and long-term user mentorship.

- **`cli-for-agent`**: Standardizes patterns for agent-friendly CLIs, emphasizing non-interactive flags, structured error output, and idempotency [cli-for-agent/.cursor-plugin/plugin.json:2-5](). For details, see [CLI for Agents and Teaching Plugins](#3.3.2).
- **`teaching`**: Provides skills like `create-learning-path` and `run-learning-retrospective` to build personalized study plans and evaluate progress. For details, see [CLI for Agents and Teaching Plugins](#3.3.2).

### Diagram: Utility Interaction Model

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        USER[""User Intent: CLI or Teaching Plan""]
        AGENT[""Agent Reasoning Loop""]
    end

    subgraph "Code_Entity_Space"
        CLI_P["cli-for-agent/.cursor-plugin/plugin.json"]
        PRC_SKILL["pr-review-canvas/skills/pr-review-canvas/SKILL.md"]
        GH["gh pr diff"]
    end

    USER --> AGENT
    AGENT --> CLI_P
    AGENT --> PRC_SKILL
    PRC_SKILL --> GH
```
Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29](), [pr-review-canvas/skills/pr-review-canvas/SKILL.md:15-23]()

## Triggering and Requirements

| Plugin | Trigger Phrases | Key Requirements |
|:-------|:----------------|:-----------------|
| `pr-review-canvas` | "PR review canvas", "walk me through this diff" | GitHub PR URL or `gh` CLI access [pr-review-canvas/skills/pr-review-canvas/SKILL.md:21-23]() |
| `docs-canvas` | "docs canvas", "architecture walkthrough" | Markdown files or doc URLs [docs-canvas/.cursor-plugin/plugin.json:2-5]() |
| `cli-for-agent` | "agent-friendly CLI", "structured CLI help" | Adherence to non-interactive patterns [cli-for-agent/.cursor-plugin/plugin.json:2-5]() |

Sources: [pr-review-canvas/skills/pr-review-canvas/SKILL.md:1-23](), [docs-canvas/.cursor-plugin/plugin.json:1-29](), [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

For comprehensive implementation guidelines, configuration parameters, and execution walkthroughs, proceed to the child pages:
- [Canvas Plugins](#3.3.1)
- [CLI for Agents and Teaching Plugins](#3.3.2)

---

# Page: Canvas Plugins

# Canvas Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-canvas/.cursor-plugin/plugin.json](docs-canvas/.cursor-plugin/plugin.json)
- [docs-canvas/assets/avatar.png](docs-canvas/assets/avatar.png)
- [pr-review-canvas/.cursor-plugin/plugin.json](pr-review-canvas/.cursor-plugin/plugin.json)
- [pr-review-canvas/assets/avatar.png](pr-review-canvas/assets/avatar.png)
- [pr-review-canvas/skills/pr-review-canvas/SKILL.md](pr-review-canvas/skills/pr-review-canvas/SKILL.md)

</details>



Canvas plugins leverage the Cursor Canvas interface to provide high-density, interactive, and non-linear representations of codebase data. Unlike standard chat responses, these plugins use the `@cursor/sdk` and underlying canvas primitives to render structured layouts including cards, diagrams, tables, and interactive diffs.

The two primary plugins in this category are `pr-review-canvas`, which optimizes pull request reviews by reorganizing diffs by logical importance, and `docs-canvas`, which transforms flat documentation into navigable, multi-section interactive surfaces.

Sources: `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`

---

## PR Review Canvas (`pr-review-canvas`)

The `pr-review-canvas` plugin is designed to solve file-tree fatigue during code reviews by reorganizing pull request diffs into a hierarchy based on reviewer value rather than alphabetical file paths `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:13-33]`.

### Trigger Phrases and Requirements
*   **Trigger Phrases:** "PR review canvas", "review this PR on a canvas", "walk me through this diff on a canvas", "change-set overview", or when asking for a PR diff walkthrough `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:6-8]()`.
*   **Requirements:** Requires Cursor with Canvas enabled, reading base generation policies from `~/.cursor/skills-cursor/canvas/SKILL.md`, and access to the diff source via `gh pr diff <pr>` `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:15-21]()`. If no PR link is provided, the skill prompts the user instead of guessing local branches `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:23-23]()`.

Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:1-24]()`

### Core Logic and Implementation
The plugin follows a specific data flow: gathering the diff using the `gh` CLI, categorizing hunks, and applying cognitive aids like pseudocode, example traces, and risk callouts `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:19-52]()`.

#### 1. Change Grouping (The Reviewer Value Model)
Instead of presenting files in standard tree order, the skill groups changes into three tiers ordered by reviewer comprehension value `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:25-33]`:
*   **Core logic:** New behavior, algorithm changes, state transitions, and API surface changes. Shown with full diffs and surrounding context `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:29-29]()`.
*   **Wiring & integration:** Route registration, dependency injection, and config plumbing. Condensed to show enough to confirm correctness `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:30-30]()`.
*   **Boilerplate & mechanical:** Import reordering, renames, generated code, formatting, and type re-exports. Summarized as a file list and stats without inline diffs `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:31-31]()`.

#### 2. Cognitive Enhancements and Risk Callouts
To assist the reviewer, the plugin layers metadata and targeted callouts onto the diffs:
*   **Pseudocode Summaries:** Strips away syntax and error handling to expose dense algorithms or control flows in a few lines `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:35-39]()`.
*   **Example Traces:** Walks a small, concrete input through old and new code paths side-by-side to highlight where behavior diverges `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:41-45]()`.
*   **Inline Risk Callouts:** Visually separates surprising, risky, or easy-to-miss hunks, pairing them with short tags (e.g., `"Subtle"`, `"Breaking"`, `"Race condition"`, `"Perf"`) and a one-sentence explanation `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:47-51]()`.

Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:25-52]()`

### Data Flow: PR to Canvas

Title: "pr-review-canvas Data Transformation"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserPrompt["User: 'Review PR #123'"]
    end

    subgraph CodeEntitySpace
        GH_CLI["gh pr diff <pr>"]
        SKILL["pr-review-canvas/skills/pr-review-canvas/SKILL.md"]
        SDK["Canvas SDK (~/.cursor/skills-cursor/canvas/sdk/index.d.ts)"]
        
        UserPrompt --> SKILL
        SKILL --> GH_CLI
        GH_CLI --> Categorizer["Hunk Categorizer Logic"]
        
        Categorizer -- "Core Logic" --> CoreView["Full Diff + Pseudocode"]
        Categorizer -- "Wiring" --> WiringView["Condensed Diff"]
        Categorizer -- "Boilerplate" --> SummaryView["Stats List"]
        
        CoreView --> SDK
        WiringView --> SDK
        SummaryView --> SDK
    end
```
Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:15-51]`, `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]()`

---

## Docs Canvas (`docs-canvas`)

The `docs-canvas` plugin transforms flat documentation (architecture notes, API references, runbooks) into a non-linear, navigable canvas surface `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`.

### Trigger Phrases and Source Material
*   **Trigger Phrases:** "docs canvas", "documentation overview", "architecture walkthrough", "API reference page", or requests to render documentation as an interactive canvas `[docs-canvas/.cursor-plugin/plugin.json:14-20]()`.
*   **Source Material:** Markdown directories, URLs, inline outlines, or specific codebase architecture questions.

Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

### Canvas Layout Structure
The `docs-canvas` design pattern enforces a structured, multi-section layout to ensure consistency across technical documentation:
*   **Overview Card:** Summarizes purpose, scope, and target audience.
*   **Table of Contents:** A pinned/sticky navigation element for jumping between sections.
*   **Mixed Prose / Code / Diagram Sections:** Core body areas combining explanatory text, live code blocks, and Mermaid diagrams.
*   **References Section:** Links to related documents, RFCs, and source file citations.

Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

### Component Mapping

Title: "docs-canvas Component Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        DocSource["Markdown / Architecture Notes"]
    end

    subgraph CodeEntitySpace
        PLUGIN_JSON["docs-canvas/.cursor-plugin/plugin.json"]
        CANVAS_SDK["Canvas SDK Components"]
        
        DocSource --> PLUGIN_JSON
        PLUGIN_JSON --> TOC["Table of Contents Primitive"]
        PLUGIN_JSON --> DIAGRAM["Mermaid / DAG Layout"]
        PLUGIN_JSON --> CALLOUT["Callout Primitive (Warning/Note)"]
        PLUGIN_JSON --> TABLE["API Table Primitive"]
        
        TOC --> CANVAS_SDK
        DIAGRAM --> CANVAS_SDK
        CALLOUT --> CANVAS_SDK
        TABLE --> CANVAS_SDK
    end
```
Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

---

## Shared Canvas Infrastructure

Both canvas plugins share common configuration contracts and SDK dependencies.

### Plugin Manifests
Each plugin is defined by a `plugin.json` manifest specifying its name, version, category (`developer-tools`), and skills directory path `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`. They utilize custom branding assets stored in `assets/avatar.png` `[pr-review-canvas/assets/avatar.png:1-3]`, `[docs-canvas/assets/avatar.png:1-3]`.

Sources: `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`

---

# Page: CLI for Agents and Teaching Plugins

# CLI for Agents and Teaching Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli-for-agent/.cursor-plugin/plugin.json](cli-for-agent/.cursor-plugin/plugin.json)
- [grok-voice/.cursor-plugin/plugin.json](grok-voice/.cursor-plugin/plugin.json)
- [grok-voice/LICENSE](grok-voice/LICENSE)
- [grok-voice/README.md](grok-voice/README.md)
- [grok-voice/assets/logo.png](grok-voice/assets/logo.png)
- [grok-voice/assets/logo.svg](grok-voice/assets/logo.svg)
- [grok-voice/skills/add-dictation/SKILL.md](grok-voice/skills/add-dictation/SKILL.md)
- [grok-voice/skills/add-read-aloud/SKILL.md](grok-voice/skills/add-read-aloud/SKILL.md)
- [grok-voice/skills/add-voice/SKILL.md](grok-voice/skills/add-voice/SKILL.md)

</details>



This page documents two specialized utility plugins: `cli-for-agent`, which provides architectural patterns for designing command-line interfaces optimized for autonomous coding agents [cli-for-agent/.cursor-plugin/plugin.json:1-29](), and `teaching`, which facilitates structured skill acquisition, roadmap creation, and learning retrospectives.

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

## 1. CLI for Agent Plugin (`cli-for-agent`)

The `cli-for-agent` plugin is a developer-tooling plugin designed to resolve friction between human-centric CLI UX design and the operational constraints of autonomous coding agents [cli-for-agent/.cursor-plugin/plugin.json:1-29](). It defines explicit design patterns that ensure CLIs are non-blocking, deterministic, and reliable for automated execution pipelines [cli-for-agent/.cursor-plugin/plugin.json:1-29]().

### 1.1 Core Design Patterns
The plugin enforces several key patterns to prevent agents from getting blocked by interactive prompts, missing context, or destructive side effects [cli-for-agent/.cursor-plugin/plugin.json:1-29]().

| Pattern | Description | Code Requirement |
|:---|:---|:---|
| **Non-interactive First** | Every input must be expressible via flags to avoid arrow-key menus or blocking terminal prompts [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Use flags for all inputs; fallback to interactive only if flags are missing [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Layered Help** | Avoid dumping full monolithic manuals. Subcommands should own their contextual documentation [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Implement `--help` per subcommand with copy-pasteable execution examples [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Idempotency** | Successful commands run twice should result in a clean no-op or explicit "already done" state [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Prevent duplicate side effects on agent retries [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Safety Gates** | Destructive actions require explicit bypass flags for headless automation [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Provide `--dry-run` for planning phases and `--yes`/`--force` for execution [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Structured Output** | Success should return machine-parsable data (JSON IDs, resource URLs) rather than purely decorative text [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Return plain text identifiers or structured summaries [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

### 1.2 Agent Discovery Workflow
The following diagram illustrates how an agent interacts with a CLI designed according to the `cli-for-agent` skill patterns, bridging natural language task goals to concrete command-line entities.

**Agent-CLI Interaction Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTask: 'Deploy to Staging'"]
    end

    subgraph "CodeEntitySpace"
        B["PluginManifest: plugin.json"]
        C["Pattern: Non-interactive First"]
        D["Pattern: Layered Help"]
        E["Pattern: Actionable Errors"]
    end

    A --> B
    B -->|"Step1: Discover"| D
    D -->|"Execution"| F["mycli deploy --help"]
    F -->|"Step2: Execute"| C
    C -->|"Execution"| G["mycli deploy --env staging"]
    G -->|"Error Encountered"| E
    E -->|"Actionable Output"| H["Error: Missing --tag. Example: mycli deploy --tag v1"]
```
Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

---

## 2. Teaching Plugin (`teaching`)

The `teaching` plugin is a utility plugin providing workflows for skill mapping, personalized practice plans, and iterative feedback loops. It is designed to assist engineers in acquiring complex technical competencies across multiple sessions.

### 2.1 Skill: `create-learning-path`
This skill builds a personalized roadmap by sequencing topics from fundamentals to applied production practice.

*   **Workflow**: Assesses baseline knowledge, defines concrete milestone projects, and establishes deliberate practice exercises.
*   **Guardrails**: Ensures milestones are realistically achievable and prioritizes a focused set of materials to prevent cognitive overload.
*   **Outputs**: Milestone-based plans, practice assignments, and progress verification rubrics.

### 2.2 Skill: `run-learning-retrospective`
This skill evaluates progress and identifies technical blockers to dynamically adjust the learning plan.

*   **Workflow**: Reviews completed work against target outcomes, identifies weak concepts, and adjusts pacing or upcoming tasks.
*   **Outputs**: Progress retrospective, updated learning plans, and next milestone definitions.

### 2.3 Teaching Data Flow
The teaching plugin maps natural language learning goals into structured learning paths and retrospective evaluations.

**Learning Path Lifecycle**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Goal["UserGoal: 'Learn Rust'"]
        Feedback["UserFeedback: 'Struggling with Borrow Checker'"]
    end

    subgraph "CodeEntitySpace"
        CLP["Skill: create-learning-path"]
        RLR["Skill: run-learning-retrospective"]
        Plan["Output: learning-plan.md"]
    end

    Goal --> CLP
    CLP --> Plan
    Plan --> Feedback
    Feedback --> RLR
    RLR -->|"Adjusts"| Plan
```
Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

### 2.4 Plugin Components Summary
| Component | Type | Path |
|:---|:---|:---|
| `create-learning-path` | Skill | `teaching/skills/create-learning-path/SKILL.md` |
| `run-learning-retrospective` | Skill | `teaching/skills/run-learning-retrospective/SKILL.md` |
| `avatar.png` | Asset | `teaching/assets/avatar.png` |

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

---

# Page: pstack Plugin

# pstack Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/.claude-plugin/plugin.json](harness/pstack/claude-code/.claude-plugin/plugin.json)
- [harness/pstack/claude-code/README.md](harness/pstack/claude-code/README.md)
- [harness/pstack/claude-code/docs/guide/07-overnight.md](harness/pstack/claude-code/docs/guide/07-overnight.md)
- [harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md](harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md)
- [harness/pstack/claude-code/plugin.json](harness/pstack/claude-code/plugin.json)
- [harness/pstack/claude-code/skills/ketchup-video/SKILL.md](harness/pstack/claude-code/skills/ketchup-video/SKILL.md)
- [harness/pstack/claude-code/skills/ketchup/SKILL.md](harness/pstack/claude-code/skills/ketchup/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/SKILL.md](harness/pstack/claude-code/skills/poteto-help/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/references/recipes.md](harness/pstack/claude-code/skills/poteto-help/references/recipes.md)
- [harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md](harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md)
- [pstack/.cursor-plugin/plugin.json](pstack/.cursor-plugin/plugin.json)
- [pstack/README.md](pstack/README.md)
- [pstack/docs/guide/07-overnight.md](pstack/docs/guide/07-overnight.md)
- [pstack/docs/guide/10-recipes-and-pitfalls.md](pstack/docs/guide/10-recipes-and-pitfalls.md)
- [pstack/plugin.json](pstack/plugin.json)
- [pstack/skills/ketchup-video/SKILL.md](pstack/skills/ketchup-video/SKILL.md)
- [pstack/skills/ketchup/SKILL.md](pstack/skills/ketchup/SKILL.md)
- [pstack/skills/poteto-help/SKILL.md](pstack/skills/poteto-help/SKILL.md)
- [pstack/skills/poteto-help/references/recipes.md](pstack/skills/poteto-help/references/recipes.md)
- [pstack/skills/poteto-mode/playbooks/orchestrate.md](pstack/skills/poteto-mode/playbooks/orchestrate.md)

</details>



The `pstack` plugin is a high-rigor agentic workflow system developed by Lauren Tan [pstack/.cursor-plugin/plugin.json:1-8](). It is designed to combat "AI slop" by enforcing deep engineering principles, multi-model verification, and structured playbooks [pstack/README.md:1-7](). Rather than maximizing lines of code, `pstack` focuses on high-quality, verifiable output through a "go deep first" philosophy [pstack/README.md:5-7]().

The system transforms Cursor from a simple completion tool into a rigorous engineering team by providing a suite of specialized skills, an orchestration layer known as `poteto-mode` [pstack/README.md:7-9](), formal verification tools, automated triage (Benny), and a Claude Code harness.

### System Architecture

The plugin is structured around a central orchestrator (`poteto-mode`), a library of atomic engineering skills, a "Principles Index" that governs agent behavior, and multi-model workflows to assign specific tasks (e.g., code generation vs. judgment) to the models best suited for them [pstack/README.md:11-12]().

The following diagram illustrates how natural language intent is transformed into rigorous code changes through the `pstack` ecosystem:

**pstack Workflow: Intent to Verifiable Code**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        "UserPrompt"["User Prompt"] --> "poteto-mode"["pstack/skills/poteto-mode/SKILL.md"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (pstack/skills/)"]
        "poteto-mode" --> "PlaybookSelection"["Playbook Selection"]
        "PlaybookSelection" --> "Architect"["pstack/skills/architect/SKILL.md"]
        "PlaybookSelection" --> "Interrogate"["pstack/skills/interrogate/SKILL.md"]
        "PlaybookSelection" --> "Unslop"["pstack/skills/unslop/SKILL.md"]
        "PlaybookSelection" --> "Arena"["pstack/skills/arena/SKILL.md"]
        
        "Architect" --> "FivePhaseDesign"["Five-Phase Design"]
        "Interrogate" --> "MultiModelReview"["Multi-Model Review"]
        "Unslop" --> "AITellRemoval"["AI Tell Removal"]
        "Arena" --> "ParallelCandidates"["Parallel Candidate Grafting"]
    end

    subgraph "VerificationPrinciples"["Verification & Principles"]
        "FivePhaseDesign" --> "PrinciplesIndex"["pstack Principles Index"]
        "MultiModelReview" --> "ProofOfWork"["Proof of Work"]
    end

    "ProofOfWork" --> "VerifiablePR"["Verifiable PR"]
```
Sources: [pstack/README.md:34-87](), [pstack/skills/poteto-mode/SKILL.md:13-35](), [pstack/skills/architect/SKILL.md:11-20](), [pstack/skills/arena/SKILL.md:11-20]()

---

### poteto-mode and Playbooks

`poteto-mode` is the primary entry point and orchestrator for `pstack` [pstack/README.md:26](). When invoked, it reads the user's task, selects from twenty-three predefined **Playbooks** (such as `bug-fix`, `feature`, `refactoring`, `perf-issue`, `investigation`, `hillclimb`, `autonomous-run`, `orchestrate`, and `shipping`), and executes a step-by-step workflow [pstack/README.md:53-87](). 

For details on initialization, playbook execution, check validation scripts, and watch-pr tooling, see [poteto-mode and Playbooks](#3.4.1).

Sources: [pstack/README.md:34-93](), [pstack/skills/poteto-mode/SKILL.md:13-37]()

---

### pstack Core Skills

Beyond the main orchestrator, `pstack` provides a suite of atomic analytical, design, and utility skills that can be invoked individually or by a playbook [pstack/README.md:95-98](). These include `/architect`, `/how`, `/interrogate`, `/reflect`, `/why`, `/figure-it-out`, `/arena`, `/swarm`, `/tdd`, `/unslop`, `/sharpen`, `/show-me-your-work`, `/recall`, `/blast-radius`, `/no-comments`, `/in-your-own-words`, `/teach`, `/automate-me`, `/correct`, `/make-bot-ui`, `/typescript-best-practices`, `/technical-writing`, and `/setup-pstack`.

The following diagram maps high-level user goals to core skills and underlying subsystem handlers:

**Core Skill Invocation Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        "AnalyzeSubsystem"["Understand Subsystem"] --> "HowSkill"["pstack/skills/how/SKILL.md"]
        "TraceHistory"["Query History & Context"] --> "WhySkill"["pstack/skills/why/SKILL.md"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        "HowSkill" --> "ExplorerSubagent"["explorer subagent"]
        "WhySkill" --> "MCPQueryEngine"["Parallel MCP Query Engine"]
        "ArchitectSkill"["pstack/skills/architect/SKILL.md"] --> "FivePhaseDesign"["Five-Phase Design Protocol"]
    end
```
Sources: [pstack/skills/how/SKILL.md:10-14](), [pstack/skills/why/SKILL.md:98](), [pstack/skills/architect/SKILL.md:11-20]()

For details, see [pstack Core Skills](#3.4.2).

Sources: [pstack/skills/architect/SKILL.md:11-20](), [pstack/skills/interrogate/SKILL.md:31](), [pstack/skills/why/SKILL.md:98](), [pstack/skills/how/SKILL.md:10-14](), [pstack/skills/reflect/SKILL.md:9-10](), [pstack/skills/arena/SKILL.md:7-9](), [pstack/skills/setup-pstack/SKILL.md:8-10]()

---

### pstack Principles Index

The "Principles Index" is a set of core engineering rules organized by domain (Core, Architecture, Verification, Delegation, Meta) that are injected into every `pstack` operation [pstack/skills/poteto-mode/SKILL.md:37-39](). These principles ensure that the agent remains disciplined and avoids common AI pitfalls.

**Mapping Principles to Code Execution**
```mermaid
graph LR
    subgraph "PrinciplesLogic"["Principles (Logic)"]
        "laziness-protocol"["laziness-protocol"]
        "foundational-thinking"["foundational-thinking"]
        "type-system-discipline"["type-system-discipline"]
        "prove-it-works"["prove-it-works"]
    end

    subgraph "CodeExecution"["Code Execution (pstack/skills/)"]
        "laziness-protocol" --> "MinimalDiff"["Minimal Diff Generation"]
        "foundational-thinking" --> "RootCause"["Root Cause Analysis"]
        "type-system-discipline" --> "TSInterface"["TS/TSX Interface Design"]
        "prove-it-works" --> "TDDVerification"["TDD/Runtime Verification"]
    end
```
Sources: [pstack/README.md:7-9](), [pstack/skills/poteto-mode/SKILL.md:41-65]()

Key principles include the Laziness Protocol, Type System Discipline, and Prove It Works requirements [pstack/skills/poteto-mode/SKILL.md:43-64](). For details, see [pstack Principles Index](#3.4.3).

Sources: [pstack/README.md:7-9](), [pstack/skills/poteto-mode/SKILL.md:41-65]()

---

### Statechart and Formal Verification Skills

`pstack` includes robust formal verification tools to check properties and invariants that tests rarely reach [pstack/skills/poteto-help/SKILL.md:29](). This includes the `statechart` skill for TLA+ specification authoring, TLC model checking via Java (installed via `mise`), Mermaid statechart rendering, shortest counterexample paths, and the `scripts/` TypeScript CLI test corpus, alongside modules for creating and maintaining verification skills [pstack/skills/poteto-help/SKILL.md:29]().

For details, see [Statechart and Formal Verification Skills](#3.4.5).

Sources: [pstack/skills/poteto-help/SKILL.md:29]()

---

### pstack Benny Automation and User Guide

`pstack` includes the "Benny" automation system for handling external triggers like Slack issue triage and reproduce-and-fix automations, setup configurations, feature mapping, and control adapters. It also provides a comprehensive ten-chapter guide, `poteto-help` recipes, and prompting references [pstack/README.md:41](), [pstack/skills/poteto-help/SKILL.md:3-10]().

*   **`/setup-pstack`**: Detects available models and creates `~/.cursor/rules/pstack-models.mdc` to map models to specific roles [pstack/skills/setup-pstack/SKILL.md:8-56]().
*   **Benny System**: Automates issue triage and reproduction workflows.
*   **User Guide**: Covers setup, routing, overnight runs, and custom modes [pstack/README.md:28]().

For details, see [pstack Benny Automation and User Guide](#3.4.4).

Sources: [pstack/README.md:28](), [pstack/skills/setup-pstack/SKILL.md:8-56](), [pstack/skills/poteto-help/SKILL.md:3-10]()

---

### Claude Code Harness

The plugin maintains a dedicated Claude Code harness located at `harness/pstack/claude-code` [harness/pstack/claude-code/plugin.json:1-21](). It uses scripts such as `generate-pstack-harness-trees.mjs` to mirror the `pstack` plugin tree for Claude Code, customizes `.claude-plugin/plugin.json` manifests, provides adapter shims in `docs/harness/claude-code.md`, stubs Cursor-only features, and maintains synchronization through CI workflows [pstack/README.md:30-32]().

For details, see [Claude Code Harness](#3.4.6).

Sources: [pstack/README.md:30-32](), [harness/pstack/claude-code/plugin.json:1-21]()

---

# Page: poteto-mode and Playbooks

# poteto-mode and Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.mjs](harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.mjs)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/types.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/types.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/worktree-audit.sh](harness/pstack/claude-code/skills/poteto-mode/scripts/worktree-audit.sh)
- [pstack/skills/benchmark-checklist/SKILL.md](pstack/skills/benchmark-checklist/SKILL.md)
- [pstack/skills/how/references/explorer-prompt.md](pstack/skills/how/references/explorer-prompt.md)
- [pstack/skills/poteto-mode/playbooks/authoring-a-skill.md](pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)
- [pstack/skills/poteto-mode/playbooks/autonomous-run.md](pstack/skills/poteto-mode/playbooks/autonomous-run.md)
- [pstack/skills/poteto-mode/playbooks/autopilot-full.md](pstack/skills/poteto-mode/playbooks/autopilot-full.md)
- [pstack/skills/poteto-mode/playbooks/autopilot-stack.md](pstack/skills/poteto-mode/playbooks/autopilot-stack.md)
- [pstack/skills/poteto-mode/playbooks/babysit.md](pstack/skills/poteto-mode/playbooks/babysit.md)
- [pstack/skills/poteto-mode/playbooks/bug-fix.md](pstack/skills/poteto-mode/playbooks/bug-fix.md)
- [pstack/skills/poteto-mode/playbooks/eval.md](pstack/skills/poteto-mode/playbooks/eval.md)
- [pstack/skills/poteto-mode/playbooks/feature.md](pstack/skills/poteto-mode/playbooks/feature.md)
- [pstack/skills/poteto-mode/playbooks/hillclimb.md](pstack/skills/poteto-mode/playbooks/hillclimb.md)
- [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md](pstack/skills/poteto-mode/playbooks/multi-phase-plan.md)
- [pstack/skills/poteto-mode/playbooks/opening-a-pr.md](pstack/skills/poteto-mode/playbooks/opening-a-pr.md)
- [pstack/skills/poteto-mode/playbooks/perf-issue.md](pstack/skills/poteto-mode/playbooks/perf-issue.md)
- [pstack/skills/poteto-mode/playbooks/refactoring.md](pstack/skills/poteto-mode/playbooks/refactoring.md)
- [pstack/skills/poteto-mode/playbooks/runtime-forensics.md](pstack/skills/poteto-mode/playbooks/runtime-forensics.md)
- [pstack/skills/poteto-mode/playbooks/session-pickup.md](pstack/skills/poteto-mode/playbooks/session-pickup.md)
- [pstack/skills/poteto-mode/playbooks/trace-forensics.md](pstack/skills/poteto-mode/playbooks/trace-forensics.md)
- [pstack/skills/poteto-mode/playbooks/worktree-cleanup.md](pstack/skills/poteto-mode/playbooks/worktree-cleanup.md)
- [pstack/skills/poteto-mode/scripts/check-plan.mjs](pstack/skills/poteto-mode/scripts/check-plan.mjs)
- [pstack/skills/poteto-mode/scripts/check-plan.test.ts](pstack/skills/poteto-mode/scripts/check-plan.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/fakes.test-helper.ts](pstack/skills/poteto-mode/scripts/watch-pr/fakes.test-helper.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/github.test.ts](pstack/skills/poteto-mode/scripts/watch-pr/github.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/github.ts](pstack/skills/poteto-mode/scripts/watch-pr/github.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/policy.test.ts](pstack/skills/poteto-mode/scripts/watch-pr/policy.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/policy.ts](pstack/skills/poteto-mode/scripts/watch-pr/policy.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/types.ts](pstack/skills/poteto-mode/scripts/watch-pr/types.ts)
- [pstack/skills/poteto-mode/scripts/worktree-audit.sh](pstack/skills/poteto-mode/scripts/worktree-audit.sh)
- [pstack/skills/principle-encode-lessons-in-structure/SKILL.md](pstack/skills/principle-encode-lessons-in-structure/SKILL.md)
- [pstack/skills/principle-exhaust-the-design-space/SKILL.md](pstack/skills/principle-exhaust-the-design-space/SKILL.md)
- [pstack/skills/principle-explain-the-number/SKILL.md](pstack/skills/principle-explain-the-number/SKILL.md)
- [pstack/skills/principle-guard-the-context-window/SKILL.md](pstack/skills/principle-guard-the-context-window/SKILL.md)
- [pstack/skills/principle-laziness-protocol/SKILL.md](pstack/skills/principle-laziness-protocol/SKILL.md)
- [pstack/skills/technical-writing/SKILL.md](pstack/skills/technical-writing/SKILL.md)
- [pstack/skills/why/references/sources/code-archaeology.md](pstack/skills/why/references/sources/code-archaeology.md)
- [pstack/skills/why/references/sources/databricks.md](pstack/skills/why/references/sources/databricks.md)
- [pstack/skills/why/references/sources/incident-postmortem.md](pstack/skills/why/references/sources/incident-postmortem.md)
- [pstack/skills/why/references/sources/sentry.md](pstack/skills/why/references/sources/sentry.md)
- [pstack/skills/why/references/sources/slack.md](pstack/skills/why/references/sources/slack.md)

</details>



`poteto-mode` is the primary orchestrator skill within the `pstack` plugin (`pstack/skills/poteto-mode/SKILL.md`). It defines a high-rigor agentic style characterized by concise communication, deliberate subagent delegation, and strict adherence to a Principles Index [pstack/skills/poteto-mode/SKILL.md:1-11](). It functions as a meta-skill that classifies user requests and routes them into specialized execution strategies known as **Playbooks**.

---

## 1. Orchestration Architecture & Task Initialization

`poteto-mode` operates as a lead agent managing the task lifecycle, avoiding verbose low-value prose and enforcing verifiable technical outcomes [pstack/skills/poteto-mode/SKILL.md:3-11]().

### Task Initialization and Execution Flow
Every multi-step task follows a strict initialization sequence:
1. **Principle Grounding**: The agent starts with a todolist where the first item reads the Principles section in full [pstack/skills/poteto-mode/SKILL.md:15-16]().
2. **Playbook Selection**: The agent identifies the task type and invokes the corresponding playbook script or file [pstack/skills/poteto-mode/SKILL.md:19-32]().
3. **Subagent Delegation**: Complex implementation or exploration is delegated to subagents using model routing [pstack/README.md:30-31]().
4. **Verification**: Work is verified on the matching surface (CLI, UI, etc.) using specific control skills like `control-cli` or `control-ui` [pstack/skills/poteto-mode/SKILL.md:30-32]().

### Subagent Architecture
The system uses a hierarchical delegation model where the lead agent invokes the `Task` tool to spawn subagents [pstack/skills/how/SKILL.md:36]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Lead Agent** | Orchestrates playbooks, performs final review, and manages user interaction. | `poteto-mode` (`pstack/skills/poteto-mode/SKILL.md`) [pstack/skills/poteto-mode/SKILL.md:2-9]() |
| **Worker Agent** | Executes specific file edits or perf attempts; configured per playbook. | Subagent (`grok-4.7-xhigh-fast`) (`pstack/skills/poteto-mode/playbooks/feature.md`) [pstack/skills/poteto-mode/playbooks/feature.md:12-13]() |
| **Specialized Skills** | Analytical engines invoked by the lead (e.g., `how`, `architect`, `why`, `interrogate`). | `pstack/skills/*` (`pstack/README.md`) [pstack/README.md:97-98]() |

**Diagram: Orchestration Data Flow (Natural Language to Code Entity Space)**
```mermaid
graph TD
    User["UserPrompt"] --> Poteto["poteto-mode (pstack/skills/poteto-mode/SKILL.md)"]
    Poteto --> Classifier{"TaskClassification"}
    
    subgraph PlaybookSpace ["Playbook Execution (pstack/skills/poteto-mode/playbooks/)"]
        Classifier --> BugFix["bug-fix.md"]
        Classifier --> Feature["feature.md"]
        Classifier --> Refactor["refactoring.md"]
        Classifier --> Hillclimb["hillclimb.md"]
    end
    
    subgraph ToolSpace ["Subagent & Skill Invocation"]
        BugFix --> Subagent["Subagent (grok-4.7-xhigh-fast)"]
        Feature --> Architect["architect (pstack/skills/architect/SKILL.md)"]
        Refactor --> How["how (pstack/skills/how/SKILL.md)"]
        Hillclimb --> Why["why (pstack/skills/why/SKILL.md)"]
    end
    
    Subagent --> Verifier["control-cli / control-ui"]
    Verifier --> Final["poteto-mode: Final Reply"]
```
Sources: [pstack/skills/poteto-mode/SKILL.md:15-32](), [pstack/skills/poteto-mode/playbooks/feature.md:12-13](), [pstack/README.md:30-31](), [pstack/skills/how/SKILL.md:15-16]()

---

## 2. Comprehensive Playbook Catalog

Playbooks are structured markdown files providing step-by-step instructions for specific engineering scenarios. They enforce the `sequence-verifiable-units` principle, ensuring every change is justified by evidence and verified before completion [pstack/skills/poteto-mode/playbooks/feature.md:15-16]().

### Bug Fix (`bug-fix.md`)
Focuses on scientific reproduction and binary-searching root causes. Every shipped line traces to runtime evidence [pstack/skills/poteto-mode/playbooks/bug-fix.md:3-5]().
* **Key Step**: Reproduce it yourself on the matching surface via the control skill; do not hand the repro to the user [pstack/skills/poteto-mode/playbooks/bug-fix.md:7-8]().
* **Execution**: Binary-search the cause, plan the fix (with `architect` if cross-boundary), delegate implementation using the configured bug-fix model (`grok-4.7-xhigh-fast`), and verify on the same surface [pstack/skills/poteto-mode/playbooks/bug-fix.md:8-10]().

Sources: [pstack/skills/poteto-mode/playbooks/bug-fix.md:1-15]()

### Feature (`feature.md`)
Standard workflow for adding new capabilities. You own the design, plan, review, and verify while delegating implementation [pstack/skills/poteto-mode/playbooks/feature.md:1-3]().
* **Key Step**: Run `how` over the affected subsystem, run `architect` for parallel design exploration, and write a throughput checkpoint [pstack/skills/poteto-mode/playbooks/feature.md:5-7]().
* **Delegation**: Delegate to subagents using `grok-4.7-xhigh-fast` or via the `arena` skill when alternatives exist [pstack/skills/poteto-mode/playbooks/feature.md:12-13]().

Sources: [pstack/skills/poteto-mode/playbooks/feature.md:1-21]()

### Refactoring (`refactoring.md`)
Structural changes without behavior changes. The structure changes, the behavior does not [pstack/skills/poteto-mode/playbooks/refactoring.md:1-3]().
* **Key Step**: Pin the behavior contract first with a characterization test or equivalence harness before moving structure [pstack/skills/poteto-mode/playbooks/refactoring.md:7-8]().
* **Success Metric**: Must reduce reader load (`principle-minimize-reader-load`) [pstack/skills/poteto-mode/playbooks/refactoring.md:13-14]().

Sources: [pstack/skills/poteto-mode/playbooks/refactoring.md:1-16]()

### Perf Issue (`perf-issue.md`)
Measurement-driven optimization where you own the measurement story [pstack/skills/poteto-mode/playbooks/perf-issue.md:1-3]().
* **Key Step**: Capture a baseline trace via a control skill, generate hypotheses from performance mantras (Don't do it, Do it but don't do it again, Do it less, Do it later, Do it when they're not looking, Do it concurrently, Do it cheaper), and tie every fix to a measurement [pstack/skills/poteto-mode/playbooks/perf-issue.md:5-15]().

Sources: [pstack/skills/poteto-mode/playbooks/perf-issue.md:1-25]()

### Prototype (`prototype.md`)
Speed-oriented exploration for empirical forks or UI layouts. A throwaway instrument where speed over polish and code quality do not matter [pstack/skills/poteto-mode/playbooks/prototype.md:1-5]().
* **Key Step**: Build throwaway code in an isolated scratch directory, test variations behind a switcher, and hand the chosen direction to `Feature` or `architect` [pstack/skills/poteto-mode/playbooks/prototype.md:7-13]().

Sources: [pstack/README.md:53-77]()

### Investigation
Read-only requests answering "how does X work?" using `how` and `why` skills [pstack/skills/poteto-mode/SKILL.md:20-21]().

Sources: [pstack/README.md:53-77]()

### Autonomous Run (`autonomous-run.md`)
Defines an exit condition (tests green, repro fixed, etc.) and drives toward it without stopping, utilizing `/loop` and self-correcting drift [pstack/skills/poteto-mode/playbooks/autonomous-run.md:1-11]().

Sources: [pstack/skills/poteto-mode/playbooks/autonomous-run.md:1-13]()

### Session Pickup (`session-pickup.md`)
Resumes work from a prior agent's transcript (`agent-transcripts/`) or branch, reconstructing operational state without re-running prior work [pstack/skills/poteto-mode/playbooks/session-pickup.md:1-9]().

Sources: [pstack/README.md:53-77]()

### Trace Forensics & Runtime Forensics
Diagnosing captured profiling artifacts or investigating live symptoms (leaks, spins) via runtime instrumentation [pstack/README.md:59-61]().

Sources: [pstack/README.md:53-77]()

### Eval
Testing how a skill or prompt change affects agent behavior in a blinded evaluation setup [pstack/README.md:66-67]().

Sources: [pstack/README.md:53-77]()

### Opening a PR (`opening-a-pr.md`)
Invoked at the end of every code-changing playbook.
* **Key Steps**: Work from a git worktree off main, run `/deslop` and `/no-comments`, write conventional commit messages (`type(scope): subject`), use structured PR sections (`## Why`, `## What changed`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`), and resolve the forge (`origin pr` or `gh`) [pstack/skills/poteto-mode/playbooks/opening-a-pr.md:1-31]().

Sources: [pstack/skills/poteto-mode/playbooks/opening-a-pr.md:1-34]()

### Authoring a Skill (`authoring-a-skill.md`)
Writing or editing a `SKILL.md` file using the `create-skill` skill [pstack/skills/poteto-mode/SKILL.md:26-27]().

Sources: [pstack/README.md:53-77]()

### Multi-Phase Plan (`multi-phase-plan.md`)
Orchestrating large changes spanning many files and phases. The plan is a deliverable checked by `check-plan.mjs` and verified through swarm lanes [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-16]().

Sources: [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-58]()

### Pause Safely
Suspending in-flight work cleanly so it can be resumed later [pstack/README.md:74-75]().

Sources: [pstack/README.md:53-77]()

### Hillclimb (`hillclimb.md`)
Sustained, iterative improvement of a measurable metric against a target using a `decision.tsv` log and single-change iterations [pstack/skills/poteto-mode/playbooks/hillclimb.md:1-21]().

Sources: [pstack/skills/poteto-mode/playbooks/hillclimb.md:1-21]()

### Babysit (`babysit.md`)
Driving a PR or stack to merge-ready by handling CI checks, review comments, and rebases [pstack/README.md:67-68]().

Sources: [pstack/README.md:53-77]()

### Shipping (`shipping.md`)
Independently verifying a green stack, then landing the contiguous verified run [pstack/README.md:68-69]().

Sources: [pstack/README.md:53-77]()

### Orchestrate (`orchestrate.md`)
Standing project management for multi-day tasks and fleets of subagents [pstack/README.md:70-71]().

Sources: [pstack/README.md:53-77]()

### Autopilot Full & Autopilot Stack (`autopilot-full.md`, `autopilot-stack.md`)
Running independent PRs to merge (`autopilot-full`) or building linear verified base-branch stacks for operator review (`autopilot-stack`) [pstack/skills/poteto-mode/playbooks/autopilot-full.md:1-25](), [pstack/skills/poteto-mode/playbooks/autopilot-stack.md:1-8]().

Sources: [pstack/skills/poteto-mode/playbooks/autopilot-full.md:1-25](), [pstack/skills/poteto-mode/playbooks/autopilot-stack.md:1-8]()

### Worktree Cleanup (`worktree-cleanup.md`)
Reclaiming disk space by pruning merged/abandoned worktrees and stale simulators [pstack/README.md:76-77]().

Sources: [pstack/README.md:53-77]()

---

## 3. Plan Validation (`check-plan.mjs`)

For plans generated via `multi-phase-plan.md`, the repository includes a validation script `pstack/skills/poteto-mode/scripts/check-plan.mjs`.

### Validation Workflow
1. **Script Execution**: Invoked as `node pstack/skills/poteto-mode/scripts/check-plan.mjs <plan.md>` [pstack/skills/poteto-mode/scripts/check-plan.mjs:31-35]().
2. **Rule Enforcement**: The script parses markdown files, checks heading structures, enforces sub-blocks (`Depends on.`, `Files.`, `Build.`, `You see.`, `Verify, unit.`, `Verify, live.`, `Verify, perf.`, `Review gate.`, `Merge.`), checks required text markers, and flags curly quotes, long dashes, or mid-sentence colons [pstack/skills/poteto-mode/scripts/check-plan.mjs:5-154]().
3. **Correction**: The agent must fix every line printed by `check-plan.mjs` before handing the plan back to the operator, embodying the `encode-lessons-in-structure` principle [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:10-11]().

**Diagram: Plan Authoring and Validation Lifecycle (Natural Language to Code Entity Space)**
```mermaid
graph TD
    PlanDraft["MultiPhasePlan (playbooks/multi-phase-plan.md)"] --> ScriptRun["checkPlanScript (pstack/skills/poteto-mode/scripts/check-plan.mjs)"]
    ScriptRun --> ValidationCheck{"ValidationPassed"}
    ValidationCheck -- "No" --> FixErrors["Fix Heading / Verification Blocks"]
    FixErrors --> ScriptRun
    ValidationCheck -- "Yes" --> OperatorGo["Hand back to Operator for Go"]
    OperatorGo --> Autopilot["Autopilot Execution (playbooks/autopilot-full.md / playbooks/autopilot-stack.md)"]
```
Sources: [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-12](), [pstack/skills/poteto-mode/scripts/check-plan.mjs:1-155]()

---

## 4. Worktree Audit and Management Scripts (`worktree-audit.sh`)

To support multi-branch and multi-PR agent operations without accumulating stale state, `pstack` provides `pstack/skills/poteto-mode/scripts/worktree-audit.sh`.

### Audit Workflow and Bucketing
1. **Read-Only Inspection**: Evaluates all git worktrees in a repository by size, age, commit timestamp, merge status against a base ref (`origin/HEAD`, `origin/main`, etc.), uncommitted WIP or scratch files, remote tracking branch state, associated PR state, and recent agent chat transcripts under `~/.cursor/projects/` [pstack/skills/poteto-mode/scripts/worktree-audit.sh:1-128]().
2. **Bucket Classification**: Classifies each worktree into actionable buckets (`hold-wip`, `hold-open-pr`, `verify-recent-chat`, `safe`, `review`) to guide human-gated pruning [pstack/skills/poteto-mode/scripts/worktree-audit.sh:122-128]().

Sources: [pstack/skills/poteto-mode/scripts/worktree-audit.sh:1-134]()

---

## 5. Watch-PR Scripts and Policy Architecture

The `pstack/skills/poteto-mode/scripts/watch-pr/` module provides automated PR monitoring and compliance checking.

### Key Components
* `policy.ts`: Implements rules for PR readiness, CI status checks, review approval requirements, and merge readiness gating.
* `github.ts`: Interfaces with GitHub CLI (`gh`) and Origin tools to fetch PR details, check check-runs, and inspect review statuses.
* `types.ts`: TypeScript type definitions for PR objects, watch states, and policy verdicts.
* Test files (`policy.test.ts`, `github.test.ts`) ensure policy compliance under simulated CI failures and review states.

Sources: [pstack/skills/poteto-mode/scripts/watch-pr/policy.ts](), [pstack/skills/poteto-mode/scripts/watch-pr/github.ts]()

---

## 6. Model Configuration and Interrogate Integration

The `setup-pstack` skill configures models for specific roles within the orchestrator [pstack/skills/setup-pstack/SKILL.md:2-4](). Configuration is stored in `~/.cursor/rules/pstack-models.mdc` [pstack/skills/setup-pstack/SKILL.md:28-31]().

| Role Label | Purpose | Default Model(s) |
| :--- | :--- | :--- |
| `feature`, `refactoring` | Mechanical implementation | `grok-4.7-xhigh-fast` [pstack/skills/setup-pstack/SKILL.md:39]() |
| `bug-fix`, `perf-issue` | High-precision fixes | `grok-4.7-xhigh-fast` [pstack/skills/setup-pstack/SKILL.md:40-41]() |
| `judgment and prose` | Writing replies and verdicts | `claude-fable-5-thinking-max` [pstack/skills/setup-pstack/SKILL.md:43]() |
| `how critics` | Parallel architectural review | Panel: Fable, Sol, Grok, Opus [pstack/skills/setup-pstack/SKILL.md:47]() |
| `architect runners` | Design bakeoffs in Arena | Panel: Fable, Sol, Grok, Opus [pstack/skills/setup-pstack/SKILL.md:55]() |

Sources: [pstack/skills/setup-pstack/SKILL.md:8-10](), [pstack/skills/setup-pstack/SKILL.md:30-57]()

---

# Page: pstack Core Skills

# pstack Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/sharpen/SKILL.md](harness/pstack/claude-code/skills/sharpen/SKILL.md)
- [harness/pstack/claude-code/skills/swarm/SKILL.md](harness/pstack/claude-code/skills/swarm/SKILL.md)
- [harness/pstack/claude-code/skills/typescript-best-practices/SKILL.md](harness/pstack/claude-code/skills/typescript-best-practices/SKILL.md)
- [harness/pstack/claude-code/skills/typescript-best-practices/references/patterns.md](harness/pstack/claude-code/skills/typescript-best-practices/references/patterns.md)
- [pstack/agents/comment-sicko.md](pstack/agents/comment-sicko.md)
- [pstack/agents/poteto-agent.md](pstack/agents/poteto-agent.md)
- [pstack/skills/architect/SKILL.md](pstack/skills/architect/SKILL.md)
- [pstack/skills/architect/references/rationale-template.md](pstack/skills/architect/references/rationale-template.md)
- [pstack/skills/architect/references/runner-prompt.md](pstack/skills/architect/references/runner-prompt.md)
- [pstack/skills/arena/SKILL.md](pstack/skills/arena/SKILL.md)
- [pstack/skills/blast-radius/SKILL.md](pstack/skills/blast-radius/SKILL.md)
- [pstack/skills/figure-it-out/SKILL.md](pstack/skills/figure-it-out/SKILL.md)
- [pstack/skills/how/SKILL.md](pstack/skills/how/SKILL.md)
- [pstack/skills/how/references/explainer-prompt.md](pstack/skills/how/references/explainer-prompt.md)
- [pstack/skills/in-your-own-words/SKILL.md](pstack/skills/in-your-own-words/SKILL.md)
- [pstack/skills/interrogate/SKILL.md](pstack/skills/interrogate/SKILL.md)
- [pstack/skills/no-comments/SKILL.md](pstack/skills/no-comments/SKILL.md)
- [pstack/skills/poteto-mode/SKILL.md](pstack/skills/poteto-mode/SKILL.md)
- [pstack/skills/principle-boundary-discipline/SKILL.md](pstack/skills/principle-boundary-discipline/SKILL.md)
- [pstack/skills/principle-foundational-thinking/SKILL.md](pstack/skills/principle-foundational-thinking/SKILL.md)
- [pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md](pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)
- [pstack/skills/principle-minimize-reader-load/SKILL.md](pstack/skills/principle-minimize-reader-load/SKILL.md)
- [pstack/skills/principle-model-the-domain/SKILL.md](pstack/skills/principle-model-the-domain/SKILL.md)
- [pstack/skills/principle-prove-it-works/SKILL.md](pstack/skills/principle-prove-it-works/SKILL.md)
- [pstack/skills/principle-subtract-before-you-add/SKILL.md](pstack/skills/principle-subtract-before-you-add/SKILL.md)
- [pstack/skills/principle-type-system-discipline/SKILL.md](pstack/skills/principle-type-system-discipline/SKILL.md)
- [pstack/skills/recall/SKILL.md](pstack/skills/recall/SKILL.md)
- [pstack/skills/reflect/SKILL.md](pstack/skills/reflect/SKILL.md)
- [pstack/skills/setup-pstack/SKILL.md](pstack/skills/setup-pstack/SKILL.md)
- [pstack/skills/sharpen/SKILL.md](pstack/skills/sharpen/SKILL.md)
- [pstack/skills/show-me-your-work/SKILL.md](pstack/skills/show-me-your-work/SKILL.md)
- [pstack/skills/show-me-your-work/references/decision-log-template.tsv](pstack/skills/show-me-your-work/references/decision-log-template.tsv)
- [pstack/skills/show-me-your-work/scripts/log.sh](pstack/skills/show-me-your-work/scripts/log.sh)
- [pstack/skills/swarm/SKILL.md](pstack/skills/swarm/SKILL.md)
- [pstack/skills/tdd/SKILL.md](pstack/skills/tdd/SKILL.md)
- [pstack/skills/typescript-best-practices/SKILL.md](pstack/skills/typescript-best-practices/SKILL.md)
- [pstack/skills/typescript-best-practices/references/patterns.md](pstack/skills/typescript-best-practices/references/patterns.md)
- [pstack/skills/why/SKILL.md](pstack/skills/why/SKILL.md)

</details>



This page documents the core analytical, design, and utility skills of the **pstack** plugin. pstack is a high-rigor agentic workflow system that prioritizes architectural integrity, adversarial verification, and auditable decision-making. These skills form the engine that powers `poteto-mode` and its various playbooks [pstack/skills/poteto-mode/SKILL.md:1-38]().

---

## Architect and Design Workflow

The `architect` skill enforces a "design before implementation" workflow. It is used to sketch types, signatures, and module structures to ensure the system shape is correct before code is locked in [pstack/skills/architect/SKILL.md:1-10]().

### Five-Phase Design Workflow
The skill follows a strict sequence to prevent jumping to code too early:
1.  **Ground**: Build a real mental model of touched systems using the `how` skill [pstack/skills/architect/SKILL.md:21-26](). If the design redefines ownership, run `why` to understand the existing rationale as a constraint [pstack/skills/architect/SKILL.md:21-26]().
2.  **Sketch**: Run the `arena` skill with the design-sketch task [pstack/skills/architect/SKILL.md:27-39](). Each candidate produces a package including usage, type sketches, and rationale. At least two structurally distinct candidates are required to exhaust the design space [pstack/skills/architect/SKILL.md:27-39]().
3.  **Agree**: Optional human checkpoint for sign-off if the user explicitly asks for a pause [pstack/skills/architect/SKILL.md:41-49](). For adversarial pressure, `interrogate` can be run on the sketch here [pstack/skills/architect/SKILL.md:41-49]().
4.  **Implement**: Replace `not implemented` bodies with code against the stable sketch [pstack/skills/architect/SKILL.md:51-54](). Deviations are surfaced as signals rather than silently absorbed [pstack/skills/architect/SKILL.md:51-54]().
5.  **Scrap**: If implementation produces repeated friction (e.g., same workaround appearing repeatedly, or types needing escape hatches like `any`), throw out the sketch and redesign from first principles [pstack/skills/architect/SKILL.md:55-76]().

### Design Red Flags and Rationale Templates
Before candidate synthesis, designs are screened against anti-patterns. The resulting output is structured using the standard rationale template covering the problem, usage (caller's view), shape, synthesis decisions, accepted tradeoffs, alternatives considered, open questions, and next implementation steps [pstack/skills/architect/SKILL.md:77-79]().

| Component | Role | Reference / Path |
| :--- | :--- | :--- |
| **Runners** | Generate independent design candidates across multiple models | [pstack/skills/architect/references/runner-prompt.md:1-20]() |
| **Rationale Template** | Standardized output format for problem, usage, shape, tradeoffs | [pstack/skills/architect/references/rationale-template.md:1-35]() |
| **Design Red Flags** | Evaluates structural anti-patterns before code synthesis | [pstack/skills/architect/references/design-red-flags.md:1-57]() |

Sources: [pstack/skills/architect/SKILL.md:1-79](), [pstack/skills/architect/references/runner-prompt.md:1-20](), [pstack/skills/architect/references/rationale-template.md:1-35](), [pstack/skills/architect/references/design-red-flags.md:1-57]()

---

## Investigative and Critical Analysis Skills

These skills provide the primary investigative and critical capabilities for pstack (`how`, `why`, `interrogate`, and `in-your-own-words`).

### How (Explain & Critique)
The `how` skill answers "how does X work?" by producing architectural explanations [pstack/skills/how/SKILL.md:7-11](). It assesses complexity: simple questions spawn a single explainer, while complex questions decompose the problem into 2 to 4 parallel explorer subagents, followed by an explainer agent to synthesize findings [pstack/skills/how/SKILL.md:13-36]().

### Why (Motivation Investigation)
The `why` skill investigates the intent behind code by querying available evidence categories in parallel (Source Control, Issues, Docs, Chat, Observability, Errors, Analytics) [pstack/skills/why/SKILL.md:7-67](). It anchors the investigation in code via `git blame` and `git log` before spawning investigators [pstack/skills/why/SKILL.md:25-28]().

### Interrogate (Adversarial Review)
`interrogate` is a multi-model adversarial review process. It spawns independent reviewers to break a change or design, requiring every finding to be proven by an execution run [pstack/skills/interrogate/SKILL.md:7-12]().

### System Architecture: Natural Language Space to Code Entity Space (Analysis & Review)
The following diagram bridges natural language analytical queries to concrete subagent files and prompts.

```mermaid
graph TD
    UserPrompt[""UserNaturalLanguagePrompt""] --> LeadAgent[""LeadAgentOrchestrator""]
    
    subgraph NaturalLanguageSpace[""NaturalLanguageSpace""]
        UserPrompt
        ComplexQuestion[""HowDoesXWork""]
        AdversarialReview[""ReviewMyCodeChanges""]
    end
    
    subgraph CodeEntitySpace[""CodeEntitySpace""]
        HowSkill[""pstack/skills/how/SKILL.md""]
        WhySkill[""pstack/skills/why/SKILL.md""]
        InterrogateSkill[""pstack/skills/interrogate/SKILL.md""]
        ExplainerPrompt[""pstack/skills/how/references/explainer-prompt.md""]
        ReviewerPrompt[""pstack/skills/interrogate/references/reviewer-prompt.md""]
    end

    LeadAgent -->|Triggers| HowSkill
    LeadAgent -->|Triggers| WhySkill
    LeadAgent -->|Triggers| InterrogateSkill
    
    HowSkill -->|Loads| ExplainerPrompt
    InterrogateSkill -->|Spawns| ReviewerPrompt
```
*Figure 1: Analytical Skills Bridge from Natural Language to Code Entities.*

Sources: [pstack/skills/how/SKILL.md:1-36](), [pstack/skills/why/SKILL.md:1-74](), [pstack/skills/interrogate/SKILL.md:1-31]()

---

## Execution and Orchestration Engines (`arena`, `swarm`, `figure-it-out`)

### Arena
`arena` fans out $N$ parallel candidate attempts at a task, picks a base, and grafts the strongest parts of the losers into it [pstack/skills/arena/SKILL.md:7-10]().
*   **Phase A (Frame)**: Derives evaluation rubrics and selects runner models from `~/.cursor/rules/pstack-models.mdc` [pstack/skills/arena/SKILL.md:11-19]().
*   **Phase B (Fan out)**: Launches candidates in parallel worktrees [pstack/skills/arena/SKILL.md:21-25]().
*   **Phase C (Cross-judge)**: Uses an independent model family to score criteria and recommend a base [pstack/skills/arena/SKILL.md:27-29]().
*   **Phase D-F (Pick, Graft, Verify)**: Selects the winning base, manually folds in valuable ideas from losing candidates, and verifies the output [pstack/skills/arena/SKILL.md:31-48]().

### Swarm
`swarm` fans out $N$ parallel workers to cover slices or race identical briefs, aggregating results into a unified report [pstack/skills/swarm/SKILL.md:7-17](). Workers execute via `subagent_type: generalPurpose` and `environment: "cloud"` [pstack/skills/swarm/SKILL.md:25-28]().

### Figure-it-out
A meta-playbook used when a task matches no narrower playbook. It structures custom execution phases, defining falsifiable completion predicates and sequencing riskiest unknowns first [pstack/skills/figure-it-out/SKILL.md:1-12]().

Sources: [pstack/skills/arena/SKILL.md:1-48](), [pstack/skills/swarm/SKILL.md:1-41](), [pstack/skills/figure-it-out/SKILL.md:1-52]()

---

## Audit, Memory, and Reflection (`reflect`, `show-me-your-work`, `recall`)

### Reflect (Skill Self-Mutation)
The `reflect` skill mines active conversation transcripts under `agent-transcripts/` using three parallel review lenses (Judgment, Tooling, Divergent) and routes durable learnings into skill edits [pstack/skills/reflect/SKILL.md:7-51]().

### Show-me-your-work (Audit Trail)
This skill maintains a reviewable decision log in TSV format (`ts`, `phase`, `decision`, `why`, `evidence`, `result`) for unattended or long-running tasks [pstack/skills/show-me-your-work/SKILL.md:7-23](). It utilizes `scripts/log.sh` for safe appending and sanitization [pstack/skills/show-me-your-work/scripts/log.sh:1-42]().

### Audit Trail System Architecture: Natural Language Space to Code Entity Space
The following diagram links audit logs and transcripts to script implementations and verification paths.

```mermaid
graph LR
    subgraph NaturalLanguageSpace[""NaturalLanguageSpace""]
        PlainDecision[""PlaintextDecisionAndWhy""]
        EvidencePointer[""EvidencePointerCommitOrFile""]
        PredicateResult[""PredicateResultTestsGreen""]
    end

    subgraph CodeEntitySpace[""CodeEntitySpace""]
        LogScript[""pstack/skills/show-me-your-work/scripts/log.sh""]
        Template[""pstack/skills/show-me-your-work/references/decision-log-template.tsv""]
        AuditFile[""decisions.tsvWorkingAuditTrail""]
        TranscriptDir[""agentTranscriptsDir""]
    end

    PlainDecision -->|Appended via| LogScript
    EvidencePointer -->|Appended via| LogScript
    PredicateResult -->|Appended via| LogScript
    Template -->|Initializes| AuditFile
    LogScript -->|Writes Row| AuditFile
    AuditFile -->|Audited Against| TranscriptDir
```
*Figure 2: Audit and Reflection Bridge from Natural Language Decision Logs to Execution Scripts.*

Sources: [pstack/skills/reflect/SKILL.md:1-69](), [pstack/skills/show-me-your-work/SKILL.md:1-82](), [pstack/skills/show-me-your-work/scripts/log.sh:1-42]()

---

## Verification, Quality, and Correctness Skills

pstack includes specialized verification workflows and quality enforcers:

*   **Blast Radius (`blast-radius`)**: Identifies what a change breaks downstream before shipping [pstack/skills/blast-radius/SKILL.md:1-50]().
*   **Correct (`correct`)**: Eliminates recurring agent mistakes by targeting root causes across structural boundaries [pstack/skills/correct/SKILL.md:1-32]().
*   **Sharpen (`sharpen`)**: Refines implementation edges and tightens verification constraints.
*   **No Comments (`no-comments`)**: Strips unnecessary or redundant comments before review [pstack/skills/no-comments/SKILL.md:1-20]().
*   **Test-Driven Development (`tdd`)**: Enforces writing failing tests before implementation code [pstack/skills/tdd/SKILL.md:1-10]().

Sources: [pstack/skills/blast-radius/SKILL.md:1-50](), [pstack/skills/correct/SKILL.md:1-32](), [pstack/skills/no-comments/SKILL.md:1-20](), [pstack/skills/tdd/SKILL.md:1-10]()

---

## Code Quality, Style, and Utility Skills

*   **TypeScript Best Practices (`typescript-best-practices`)**: Enforces strict typing rules including discriminated unions, branded types, constructive modeling, avoiding `as` casts, and boundary schema validation [pstack/skills/typescript-best-practices/SKILL.md:1-31]().
*   **Unslop (`unslop`)**: Systematically strips AI-speak, superficial `-ing` phrases, and sycophantic phrasing from prose surfaces.
*   **Setup-Pstack (`setup-pstack`)**: Configures model overrides and reasoning budgets per role by writing `~/.cursor/rules/pstack-models.mdc` [pstack/skills/setup-pstack/SKILL.md:1-78]().
*   **Technical Writing (`technical-writing`)**: Enforces high-signal documentation standards for RFCs, readmes, and design docs.
*   **Teach, Automate-Me, and Make Bot UI (`teach`, `automate-me`, `make-bot-ui`)**: Utility skills for generating learning paths, recurring automation tasks, and user interface elements for bots.

Sources: [pstack/skills/typescript-best-practices/SKILL.md:1-31](), [pstack/skills/setup-pstack/SKILL.md:1-78]()

---

# Page: pstack Principles Index

# pstack Principles Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/make-bot-ui/SKILL.md](harness/pstack/claude-code/skills/make-bot-ui/SKILL.md)
- [pstack/skills/architect/references/rationale-template.md](pstack/skills/architect/references/rationale-template.md)
- [pstack/skills/architect/references/runner-prompt.md](pstack/skills/architect/references/runner-prompt.md)
- [pstack/skills/correct/SKILL.md](pstack/skills/correct/SKILL.md)
- [pstack/skills/how/references/explainer-prompt.md](pstack/skills/how/references/explainer-prompt.md)
- [pstack/skills/make-bot-ui/SKILL.md](pstack/skills/make-bot-ui/SKILL.md)
- [pstack/skills/principle-attack-the-premise/SKILL.md](pstack/skills/principle-attack-the-premise/SKILL.md)
- [pstack/skills/principle-boundary-discipline/SKILL.md](pstack/skills/principle-boundary-discipline/SKILL.md)
- [pstack/skills/principle-build-the-lever/SKILL.md](pstack/skills/principle-build-the-lever/SKILL.md)
- [pstack/skills/principle-fix-root-causes/SKILL.md](pstack/skills/principle-fix-root-causes/SKILL.md)
- [pstack/skills/principle-foundational-thinking/SKILL.md](pstack/skills/principle-foundational-thinking/SKILL.md)
- [pstack/skills/principle-make-operations-idempotent/SKILL.md](pstack/skills/principle-make-operations-idempotent/SKILL.md)
- [pstack/skills/principle-minimize-reader-load/SKILL.md](pstack/skills/principle-minimize-reader-load/SKILL.md)
- [pstack/skills/principle-model-the-domain/SKILL.md](pstack/skills/principle-model-the-domain/SKILL.md)
- [pstack/skills/principle-never-block-on-the-human/SKILL.md](pstack/skills/principle-never-block-on-the-human/SKILL.md)
- [pstack/skills/principle-subtract-before-you-add/SKILL.md](pstack/skills/principle-subtract-before-you-add/SKILL.md)
- [pstack/skills/principle-test-behavior-not-implementation/SKILL.md](pstack/skills/principle-test-behavior-not-implementation/SKILL.md)
- [pstack/skills/reflect/references/divergent-reviewer.md](pstack/skills/reflect/references/divergent-reviewer.md)
- [pstack/skills/reflect/references/judgment-reviewer.md](pstack/skills/reflect/references/judgment-reviewer.md)
- [pstack/skills/reflect/references/tooling-reviewer.md](pstack/skills/reflect/references/tooling-reviewer.md)
- [pstack/skills/unslop/SKILL.md](pstack/skills/unslop/SKILL.md)
- [scripts/generate-pstack-harness-trees.mjs](scripts/generate-pstack-harness-trees.mjs)

</details>



## Purpose and Scope
This page documents the complete index of engineering principles governing the `pstack` plugin system and its execution mode (`poteto-mode`). These principles function as the operational rulebook for AI agents, dictating decision-making across code design, verification, delegation, and meta-learning. They prevent common automated generation flaws ("slop") and maintain high code hygiene, predictability, and human-like clarity.

---

## 1. Core Principles
Core principles define the fundamental mindset of the `pstack` system: simplicity, user-centricity, and human-like clarity.

### 1.1. Laziness Protocol
The **Laziness Protocol** instructs agents to borrow the fatigue of a human maintainer to find the path of least complexity.
*   **Rule:** Bias toward deletion and the smallest change that solves the problem.
*   **When it applies:** When refactoring, evaluating diff sizes, or tempted to add abstractions, layers, or signal threading.
*   **Decision Impact:** Agents must question the need for new abstractions and maintain a flat call hierarchy (maximum 3 layers).

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.2. Unslop
**Unslop** is a mandatory post-processing step to remove artificial intelligence indicators and restore a natural human voice `[pstack/skills/unslop/SKILL.md:1-62]()`.
*   **Rule:** Detect and remove puffery, buzzwords, and structural crutches `[pstack/skills/unslop/SKILL.md:11-38]()`.
*   **When it applies:** Before finalizing any prose, documentation, or code comments.

Sources: `[pstack/skills/unslop/SKILL.md:1-62]()`

### 1.3. Experience First
This principle dictates that product quality is measured by user delight rather than implementation convenience.
*   **Rule:** Choose user delight over implementation convenience; ship fewer polished features over more rough ones.
*   **When it applies:** During product, UX, or feature-scope tradeoff decisions.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.4. Subtract Before You Add
Before introducing new code or systems, agents must look for what can be removed `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-18]()`.
*   **Rule:** Remove dead code, redundant validators, and stub references first, then build on the simpler base `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-9]()`.
*   **When it applies:** When sequencing an addition, refactor, or rewrite `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-4]`.

Sources: `[pstack/skills/principle-subtract-before-you-add/SKILL.md:1-18]()`

### 1.5. Redesign from First Principles
Integrates a new requirement as if it had been there from day one, avoiding bolted-on incremental patches.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 1.6. Minimize Reader Load
Focuses on cognitive ergonomics by reducing the layers and hidden state a reader must hold in working memory `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-18]()`.
*   **Rule:** Collapse pass-through wrappers, shrink state scope, and keep layers minimal so code can be understood in seconds `[pstack/skills/principle-minimize-reader-load/SKILL.md:7-18]()`.
*   **When it applies:** When reviewing or shaping code that is hard to trace `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-minimize-reader-load/SKILL.md:1-18]()`

### 1.7. Outcome-Oriented Execution
Drives rewrites toward target states without preserving throwaway compatibility shims.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

---

## 2. Architecture Principles
Architecture principles guide the structural design of code and data to ensure long-term maintainability.

### 2.1. Foundational Thinking
Focuses on getting data structures right before writing logic `[pstack/skills/principle-foundational-thinking/SKILL.md:1-21]()`.
*   **Rule:** Define core types early, trace access patterns, and sequence scaffold setup before features `[pstack/skills/principle-foundational-thinking/SKILL.md:11-18]()`.
*   **When it applies:** Before writing logic, choosing core types, or sequencing scaffold vs. feature work `[pstack/skills/principle-foundational-thinking/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-foundational-thinking/SKILL.md:1-21]()`

### 2.2. Model the Domain
Encodes repeated rules in structured domain models rather than scattered conditionals `[pstack/skills/principle-model-the-domain/SKILL.md:1-24]()`.
*   **Rule:** Use state machines, registries, or discriminated unions instead of branching spread across files `[pstack/skills/principle-model-the-domain/SKILL.md:13-20]()`.
*   **When it applies:** When writing stateful logic or when code branches repeatedly across files `[pstack/skills/principle-model-the-domain/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-model-the-domain/SKILL.md:1-24]()`

### 2.3. Boundary Discipline
Concentrates validation and type narrowing at system edges `[pstack/skills/principle-boundary-discipline/SKILL.md:1-34]()`.
*   **Rule:** Place validation, type narrowing, and error handling at system boundaries (CLI, config, network). Trust internal code unconditionally `[pstack/skills/principle-boundary-discipline/SKILL.md:7-9]()`.
*   **When it applies:** When wiring validation, error handling, or framework adapters `[pstack/skills/principle-boundary-discipline/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-boundary-discipline/SKILL.md:1-34]()`

### 2.4. Type System Discipline
Enforces the use of the type system as an active verification tool `[pstack/skills/principle-type-system-discipline/SKILL.md:1-13]()`.
*   **Rule:** Make illegal states unrepresentable using sum types, branded primitives, and schema derivation `[pstack/skills/principle-type-system-discipline/SKILL.md:7-13]()`.
*   **When it applies:** When designing types, reviewing function signatures, or writing code in statically-typed languages `[pstack/skills/principle-type-system-discipline/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-type-system-discipline/SKILL.md:1-13]()`

### 2.5. Separate Before Serializing Shared State
Isolates concurrent actors before adding coordination overhead.

Sources: `[pstack/skills/architect/references/runner-prompt.md:12-12]()`

### 2.6. Exhaust the Design Space
Builds competing prototypes when no established precedent exists.

Sources: `[pstack/skills/architect/references/runner-prompt.md:20-20]()`

### 2.7. Migrate Callers Then Delete Legacy APIs
Prevents append-only code accumulation.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

---

## 3. Verification Principles
Verification principles define deterministic proof standards.

### 3.1. Build the Lever
Emphasizes building automated tools over manual labor `[pstack/skills/principle-build-the-lever/SKILL.md:1-23]()`.
*   **Rule:** Build the tool, codemod, generator, or script that does the work instead of working by hand `[pstack/skills/principle-build-the-lever/SKILL.md:3-16]()`.
*   **When it applies:** When performing non-trivial edits, migrations, analyses, or checks `[pstack/skills/principle-build-the-lever/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-build-the-lever/SKILL.md:1-23]()`

### 3.2. Prove It Works
Verification must target the real artifact rather than abstract proxies.
*   **Rule:** Agents must execute real commands and verify actual behavior before declaring success.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 3.3. Make Operations Idempotent
Ensures execution reliability across crashes and retries.
*   **Rule:** Operations must converge to the correct state regardless of partial prior runs.

Sources: `[pstack/skills/architect/references/runner-prompt.md:17-17]()`

### 3.4. Fix Root Causes
Prohibits symptom-masking guards `[pstack/skills/principle-fix-root-causes/SKILL.md:1-21]()`.
*   **Rule:** Trace each symptom to its root cause and fix it there; reproduce first `[pstack/skills/principle-fix-root-causes/SKILL.md:7-10]()`.

Sources: `[pstack/skills/principle-fix-root-causes/SKILL.md:1-21]()`

### 3.5. Sequence Work into Verifiable Units
Breaks large tasks into atomic units, each ending in a verification gate.

Sources: `[pstack/skills/architect/references/runner-prompt.md:1-20]()`

### 3.6. Explain the Number
Guards against misleading metrics and benchmarks `[pstack/skills/principle-explain-the-number/SKILL.md:1-18]()`.
*   **Rule:** Find what limits a measured number, ask "why not double?", and rule out artifacts before acting on performance or eval stats `[pstack/skills/principle-explain-the-number/SKILL.md:7-18]()`.
*   **When it applies:** Before you trust, report, or act on any measured metric, latency, regression, or eval result `[pstack/skills/principle-explain-the-number/SKILL.md:1-5]()`.

Sources: `[pstack/skills/principle-explain-the-number/SKILL.md:1-18]()`

---

## 4. Delegation Principles
These principles manage multi-agent coordination and resource constraints.

### 4.1. Guard the Context Window
Treats the context window as a non-renewable resource.
*   **Rule:** Route bulk reading to subagents and keep only relevant findings in the main chat context.

Sources: `[pstack/skills/principle-guard-the-context-window/SKILL.md:1-12]()`

### 4.2. Never Block on the Human
Maximizes agent autonomy during execution `[pstack/skills/principle-never-block-on-the-human/SKILL.md:1-15]()`.
*   **Rule:** Proceed on reversible work and present results rather than waiting for trivial clarifications `[pstack/skills/principle-never-block-on-the-human/SKILL.md:7-15]()`.

Sources: `[pstack/skills/principle-never-block-on-the-human/SKILL.md:1-15]()`

---

## 5. Meta Principle

### 5.1. Encode Lessons in Structure
Turns recurring textual feedback into automated enforcement mechanisms `[pstack/skills/correct/SKILL.md:1-32]()`.
*   **Rule:** When catching yourself writing the same instruction twice, encode it as a lint rule, type constraint, or script `[pstack/skills/correct/SKILL.md:7-11]()`.

Sources: `[pstack/skills/correct/SKILL.md:1-32]()`

---

## Implementation Diagrams

### Diagram: Principles to Code Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["BuildTheLever"]
        P2["BoundaryDiscipline"]
        P3["UnslopText"]
        P4["ExplainTheNumber"]
    end

    subgraph "CodeEntitySpace"
        S1["pstack/skills/principle-build-the-lever/SKILL.md"]
        S2["pstack/skills/principle-boundary-discipline/SKILL.md"]
        S3["pstack/skills/unslop/SKILL.md"]
        S4["pstack/skills/principle-explain-the-number/SKILL.md"]
    end

    P1 --> S1
    P2 --> S2
    P3 --> S3
    P4 --> S4
```
Sources: `[pstack/skills/principle-build-the-lever/SKILL.md:1-5]`, `[pstack/skills/principle-boundary-discipline/SKILL.md:1-5]`, `[pstack/skills/unslop/SKILL.md:1-6]`, `[pstack/skills/principle-explain-the-number/SKILL.md:1-5]`

### Diagram: The Architectural Enforcement Loop
```mermaid
sequenceDiagram
    participant Agent
    participant Human
    participant System as "Codebase / CI / Compiler"
    
    Human->>Agent: "Corrects recurring error or pattern"
    Agent->>Agent: "Evaluate against Encode Lessons and Type Discipline"
    alt Is Structural Invariant
        Agent->>System: "Implement Lint Rule, Branded Type, or Codemod"
        Agent->>System: "Delete textual instruction"
    end
    System-->>Agent: "Enforce at Build/Test Time"
```
Sources: `[pstack/skills/correct/SKILL.md:7-27]`, `[pstack/skills/principle-type-system-discipline/SKILL.md:7-22]`

---

# Page: pstack Benny Automation and User Guide

# pstack Benny Automation and User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/README.md](harness/pstack/claude-code/README.md)
- [harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md](harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md)
- [harness/pstack/claude-code/skills/ketchup-video/SKILL.md](harness/pstack/claude-code/skills/ketchup-video/SKILL.md)
- [harness/pstack/claude-code/skills/ketchup/SKILL.md](harness/pstack/claude-code/skills/ketchup/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/SKILL.md](harness/pstack/claude-code/skills/poteto-help/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/references/recipes.md](harness/pstack/claude-code/skills/poteto-help/references/recipes.md)
- [pstack/README.md](pstack/README.md)
- [pstack/docs/guide/01-setup.md](pstack/docs/guide/01-setup.md)
- [pstack/docs/guide/02-poteto-mode.md](pstack/docs/guide/02-poteto-mode.md)
- [pstack/docs/guide/03-understand.md](pstack/docs/guide/03-understand.md)
- [pstack/docs/guide/04-design.md](pstack/docs/guide/04-design.md)
- [pstack/docs/guide/05-build-and-clean.md](pstack/docs/guide/05-build-and-clean.md)
- [pstack/docs/guide/06-verify-and-ship.md](pstack/docs/guide/06-verify-and-ship.md)
- [pstack/docs/guide/08-principles.md](pstack/docs/guide/08-principles.md)
- [pstack/docs/guide/09-make-it-yours.md](pstack/docs/guide/09-make-it-yours.md)
- [pstack/docs/guide/10-recipes-and-pitfalls.md](pstack/docs/guide/10-recipes-and-pitfalls.md)
- [pstack/docs/guide/README.md](pstack/docs/guide/README.md)
- [pstack/skills/ketchup-video/SKILL.md](pstack/skills/ketchup-video/SKILL.md)
- [pstack/skills/ketchup/SKILL.md](pstack/skills/ketchup/SKILL.md)
- [pstack/skills/poteto-help/SKILL.md](pstack/skills/poteto-help/SKILL.md)
- [pstack/skills/poteto-help/references/recipes.md](pstack/skills/poteto-help/references/recipes.md)

</details>



This page documents the **Benny automation system** within pstack—a specialized subsystem for Slack-driven issue triage and autonomous reproduction-and-fix workflows—and the **pstack User Guide**, a ten-chapter operational framework for agentic software development, alongside poteto-help recipes and prompting references.

---

## 1. Benny Automation Architecture and Implementation

Benny bridges external triggers (such as Slack issue reports) with autonomous engineering pipelines. It handles issue classification, deduplication, cause tracing, and controlled reproduction-and-fix loops while enforcing strict safety boundaries, adapter interfaces, and configuration rules [pstack/automations/benny/README.md:1-23]().

### 1.1 Triage and Reproduction Pipeline

The automation relies on two primary skills: `triage-issue-reports` and `reproduce-and-fix-issues`. The triage skill acts as the entry point for Slack triggers, freezing source coordinates (`SOURCE_THREAD_TS`) to prevent message drift and thread fragmentation [pstack/automations/benny/skills/triage-issue-reports/SKILL.md:13-43]().

The following diagram bridges natural language Slack interactions to the concrete code entities and scripts executing the pipeline.

```mermaid
graph TD
    SlackTrigger["Slack User Trigger"] --> TriageSkill["pstack/automations/benny/skills/triage-issue-reports/SKILL.md"]
    TriageSkill --> FreezeCoords["Freeze SOURCE_THREAD_TS"]
    FreezeCoords --> TraceCause["Trace Cause & Inspect Attachments"]
    TraceCause --> Classify["Classify Report & Dedupe"]
    Classify --> FixSkill["pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md"]
    FixSkill --> ControlAdapter["pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md"]
    ControlAdapter --> FeatureMap["pstack/automations/benny/skills/reproduce-and-fix-issues/references/feature-map.example.md"]
    FeatureMap --> PostVerdict["Post Slack Thread Verdict & Tracker Issue"]
```
Sources: [pstack/automations/benny/README.md:1-23](), [pstack/automations/benny/skills/triage-issue-reports/SKILL.md:13-66](), [pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md:1-20]()

### 1.2 Configuration, Feature Maps, and Control Adapters

Benny relies on explicit configuration schemas and strict adapter contracts to interact safely with host applications.

| System Component | File Path / Code Entity | Role and Responsibilities |
|:---|:---|:---|
| **Benny Setup** | `pstack/automations/benny/skills/setup-benny/SKILL.md` | Configures environment, Slack API scopes, tracker credentials, and routing rules [pstack/automations/benny/skills/setup-benny/SKILL.md:1-20]() |
| **Configuration** | `pstack/automations/benny/README.md` (referencing `configuration.example.yaml`) | Defines Slack channels, issue tracker IDs, and routing maps [pstack/automations/benny/README.md:21-21]() |
| **Control Adapter** | `pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md` | Enforces a strict contract for app launch, UI driving, state inspection, screenshots, and cleanup [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:11-126]() |
| **Feature Map** | `pstack/automations/benny/skills/reproduce-and-fix-issues/references/feature-map.example.md` | Indexes app behavior and expected proofs for verification [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:7-8]() |

*   **Safety & Fail-Closed Behavior**: Reproduction and fix workflows must fail closed if the control adapter or feature map is incomplete or fails its pre-flight checks [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:9-10]().
*   **Verification Gates**: Before automation runs are enabled, the environment must clear a setup verification check (capturing screenshots and recording clips via `control-adapter.md`) [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:157-169]().

Sources: [pstack/automations/benny/README.md:1-23](), [pstack/automations/benny/skills/setup-benny/SKILL.md:1-20](), [pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md:1-169]()

---

## 2. pstack Ten-Chapter User Guide Overview

The pstack User Guide provides a ten-chapter operational framework for agentic software development, moving engineers from basic setup to autonomous overnight execution [pstack/docs/guide/README.md:1-18]().

### 2.1 Core Workflow and Routing (Chapters 1–4)

The following diagram bridges natural language prompt inputs to the underlying pstack setup and routing code entities.

```mermaid
graph LR
    UserPrompt["Natural Language Prompt"] --> GuideRoot["pstack/docs/guide/README.md"]
    GuideRoot --> Setup["pstack/docs/guide/01-setup.md (pstack/skills/setup-pstack/SKILL.md)"]
    GuideRoot --> Route["pstack/docs/guide/02-poteto-mode.md (pstack/skills/poteto-mode/SKILL.md)"]
    GuideRoot --> Understand["pstack/docs/guide/03-understand.md (pstack/skills/how, why, teach)"]
    GuideRoot --> Design["pstack/docs/guide/04-design.md (pstack/skills/architect, arena)"]
```
Sources: [pstack/docs/guide/README.md:1-18](), [pstack/docs/guide/01-setup.md:1-28](), [pstack/docs/guide/02-poteto-mode.md:1-29](), [pstack/docs/guide/03-understand.md:1-35](), [pstack/docs/guide/04-design.md:1-30]()

*   **Chapter 1 (Setup)**: Installs pstack via `/add-plugin pstack` and configures model reasoning budgets and roles using [`pstack/skills/setup-pstack/SKILL.md`](), writing `~/.cursor/rules/pstack-models.mdc` [pstack/docs/guide/01-setup.md:7-24]().
*   **Chapter 2 (Routing)**: Routes goals through [`pstack/skills/poteto-mode/SKILL.md`](), matching natural language prompts to one of 23 playbooks while maintaining task context [pstack/docs/guide/02-poteto-mode.md:3-29]().
*   **Chapter 3 (Understanding Code)**: Employs read-only investigations, `/how` (runtime tracing), `/why` (history and MCP queries), and `/teach` before touching code [pstack/docs/guide/03-understand.md:5-43]().
*   **Chapter 4 (Design)**: Establishes boundaries via `/architect`, fans out parallel proposals with `/arena`, and challenges designs with `/interrogate` before implementation locks in [pstack/docs/guide/04-design.md:3-69]().

Sources: [pstack/docs/guide/01-setup.md:1-39](), [pstack/docs/guide/02-poteto-mode.md:1-85](), [pstack/docs/guide/03-understand.md:1-44](), [pstack/docs/guide/04-design.md:1-71]()

### 2.2 Execution and Verification (Chapters 5–6)

*   **Chapter 5 (Build and Clean)**: Executes build playbooks, enforces TDD with `/tdd`, slashes slop with `/deslop` and `/unslop`, and strips narrating comments using `/no-comments` [pstack/docs/guide/05-build-and-clean.md:1-78]().
*   **Chapter 6 (Verify and Ship)**: Enforces the "Prove It Works" principle. Uses [`pstack/skills/create-verification-skill/SKILL.md`]Bloom to generate project-local test harnesses (`verify-<app>`), vets metrics with [`pstack/skills/benchmark-checklist/SKILL.md`](), and drives PRs to merge [pstack/docs/guide/06-verify-and-ship.md:1-62]().

Sources: [pstack/docs/guide/05-build-and-clean.md:1-79](), [pstack/docs/guide/06-verify-and-ship.md:1-75]()

### 2.3 Advanced Operations and Adaptation (Chapters 7–10)

*   **Chapter 7 (Overnight Runs)**: Establishes the Overnight Contract (checkable finish condition, isolated worktree, and decision logs via `/show-me-your-work` tracking rows in `decisions.tsv`) to safely run tasks while away [pstack/docs/guide/07-overnight.md:1-60](). Scaled via `Autopilot-full`, `Autopilot-stack`, and `Orchestrate` playbooks [pstack/docs/guide/07-overnight.md:72-88]().
*   **Chapter 8 (Principles Steering)**: Directs agents mid-task by citing any of the 24 principles (e.g., `Laziness Protocol`, `Subtract Before You Add`, `Prove It Works`) [pstack/docs/guide/08-principles.md:1-68]().
*   **Chapter 9 (Make It Yours)**: Customizes workflows via `/automate-me` (mining history to build a personal mode), `/reflect` (capturing session lessons), `/correct` (fixing repeat mistakes in the repo structure), and blind evaluation via the `Eval playbook` [pstack/docs/guide/09-make-it-yours.md:1-90]().
*   **Chapter 10 (Recipes and Pitfalls)**: Collects proven prompt snippets and highlights common pitfalls (such as enumerating skills in prompts or trusting unvetted numbers) [pstack/docs/guide/10-recipes-and-pitfalls.md:1-150]().

Sources: [pstack/docs/guide/07-overnight.md:1-102](), [pstack/docs/guide/08-principles.md:1-70](), [pstack/docs/guide/09-make-it-yours.md:1-95](), [pstack/docs/guide/10-recipes-and-pitfalls.md:1-156]()

---

## 3. Poteto-Help Recipes and Prompting References

When engineers are unsure which skill or playbook fits a task, pstack provides the [`pstack/skills/poteto-help/SKILL.md`] skill [pstack/docs/guide/README.md:20-26](). Typing `/poteto-help` with a question returns an explanatory answer, a ready-to-send prompt, and links to the underlying source documentation without executing actions automatically [pstack/docs/guide/README.md:26-26]().

Common prompt recipes categorized by phase include:
*   **Understanding**: `/poteto-help which skill should i use to review this branch?` or `/poteto-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.` [pstack/docs/guide/README.md:23-23](), [pstack/skills/poteto-help/references/recipes.md:8-8]()
*   **Building**: `/poteto-mode <symptom>. repro first, then fix and verify.` or `/poteto-mode add <behavior>. <current output> stays byte-identical. verify both.` [pstack/skills/poteto-help/references/recipes.md:16-19]()
*   **Designing**: `/poteto-mode we need <feature>. /architect it first, and answer open questions with prototypes. let me review before proceeding.` [pstack/skills/poteto-help/references/recipes.md:26-26]()
*   **Reviewing**: `/interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` [pstack/skills/poteto-help/references/recipes.md:34-34]()

Sources: [pstack/docs/guide/README.md:20-26](), [pstack/skills/poteto-help/references/recipes.md:1-47]()

---

# Page: Statechart and Formal Verification Skills

# Statechart and Formal Verification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/docs/guide/06-verify-and-ship.md](harness/pstack/claude-code/docs/guide/06-verify-and-ship.md)
- [harness/pstack/claude-code/docs/guide/09-make-it-yours.md](harness/pstack/claude-code/docs/guide/09-make-it-yours.md)
- [harness/pstack/claude-code/skills/create-formal-verification-skill/SKILL.md](harness/pstack/claude-code/skills/create-formal-verification-skill/SKILL.md)
- [harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md](harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md)
- [harness/pstack/claude-code/skills/statechart/SKILL.md](harness/pstack/claude-code/skills/statechart/SKILL.md)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/marks.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/marks.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/messages.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/messages.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/trace.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/trace.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/test/cli.test.ts](harness/pstack/claude-code/skills/statechart/scripts/test/cli.test.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/ChartRun.out](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/ChartRun.out)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.cfg](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.cfg)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.tla](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.tla)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterSteps.tla](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterSteps.tla)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/chart.mmd](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/chart.mmd)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/graph.dot](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/graph.dot)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/report.md](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/report.md)
- [pstack/skills/create-formal-verification-skill/SKILL.md](pstack/skills/create-formal-verification-skill/SKILL.md)
- [pstack/skills/create-verification-skill/SKILL.md](pstack/skills/create-verification-skill/SKILL.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/README.md](pstack/skills/create-verification-skill/references/feature-map-example/README.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/create-note.md](pstack/skills/create-verification-skill/references/feature-map-example/create-note.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/search.md](pstack/skills/create-verification-skill/references/feature-map-example/search.md)
- [pstack/skills/maintain-verification-skill/SKILL.md](pstack/skills/maintain-verification-skill/SKILL.md)
- [pstack/skills/statechart/SKILL.md](pstack/skills/statechart/SKILL.md)
- [pstack/skills/statechart/scripts/test/cli.test.ts](pstack/skills/statechart/scripts/test/cli.test.ts)

</details>



This section documents the statechart execution engine, TLA+ model checking integration, view module contracts, test corpus, and the formal verification lifecycle skills (`create-formal-verification-skill`, `maintain-formal-verification-skill`, `create-verification-skill`, and `maintain-verification-skill`) within the `pstack` plugin architecture [pstack/skills/statechart/SKILL.md:1-69](), [pstack/skills/create-formal-verification-skill/SKILL.md:1-43](), [pstack/skills/maintain-verification-skill/SKILL.md:1-39]().

---

## 1. Statechart Architecture and Execution Engine

The statechart skill (`/statechart`) processes formal specifications written in TLA+ [harness/pstack/claude-code/skills/statechart/SKILL.md:1-5](), compiles or runs them using the TLC model checker via a Java runtime managed through `mise`, and translates raw model execution traces into human-readable Mermaid statecharts and diagnostic reports [pstack/skills/statechart/SKILL.md:11-21]().

The engine core is driven by a TypeScript CLI (`scripts/statechart.ts`) that coordinates the workflow:
1. Validates the availability of a compatible runtime (Node.js, Bun, or Deno) [pstack/skills/statechart/scripts/test/cli.test.ts:180-182]().
2. Invokes the Java runtime and the TLC model checker JAR (`tla2tools.jar`), installing them via `mise` on initial execution if necessary [pstack/skills/statechart/SKILL.md:21]().
3. Parses raw TLC output streams via frontend parsers (`scripts/frontends/messages.ts`, `trace.ts`, `dot.ts`) [pstack/skills/statechart/scripts/frontends/messages.ts:1-52]().
4. Renders intermediate representations (IR) into final backends such as Mermaid (`chart.mmd`) and markdown reports (`report.md`) [pstack/skills/statechart/scripts/test/cli.test.ts:96-97]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["UserPrompt"] --> B["StatechartSkill"]
    end

    subgraph "Code Entity Space"
    B --> C["statechart.ts"]
    C --> D["java.ts"]
    D --> E["tla2tools.jar"]
    E --> F["messages.ts"]
    F --> G["dot.ts"]
    G --> H["chart.mmd"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Statechart Execution Pipeline bridging natural language prompt input to concrete TypeScript and Java execution artifacts.*

Sources: `pstack/skills/statechart/SKILL.md:11-21`, `pstack/skills/statechart/scripts/frontends/messages.ts:1-53`, `pstack/skills/statechart/scripts/test/cli.test.ts:17-71`

---

## 2. View Modules and State/Step Mapping

To convert low-level TLA+ variables and state IDs into domain-specific user terms, the execution engine accepts an optional view module (`--view FILE`) [pstack/skills/statechart/SKILL.md:16,31](). The view module is a JavaScript/TypeScript module exporting standard mapper functions:

- `state(vars)`: Receives the raw TLA+ variable assignment object and returns either a string (flat state), an array (hierarchical parent states), or an object (parallel regions) [pstack/skills/statechart/SKILL.md:33-38](). Sequences are mapped to objects with 1-based index keys, and sets are mapped to arrays [pstack/skills/statechart/SKILL.md:39]().
- `step(action, from, to)`: Receives the TLC action name and states, returning an arrow label describing the transition from the user's perspective [pstack/skills/statechart/SKILL.md:41]().
- `group(vars)`: Groups model states into high-level phases to apply color classes [pstack/skills/statechart/SKILL.md:47]().
- `colors`: Maps group names to style classes [pstack/skills/statechart/SKILL.md:48]().
- `title`: Defines the title string rendered at the top of the generated Mermaid chart [pstack/skills/statechart/SKILL.md:49]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    V["view.mjs"] --> S1["state(vars)"]
    V --> S2["step(action, from, to)"]
    V --> S3["group(vars)"]
    
    TLA["TLA+ Model State"] --> S1
    TLA --> S2
    TLA --> S3
    
    S1 --> MM["chart.mmd"]
    S2 --> MM
    S3 --> MM
    end

    style V fill:none,stroke:#000,stroke-width:2px
    style S1 fill:none,stroke:#000,stroke-width:2px
    style S2 fill:none,stroke:#000,stroke-width:2px
    style S3 fill:none,stroke:#000,stroke-width:2px
    style MM fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: View Module Mapping Data Flow translating raw model states into Mermaid statechart constructs.*

Sources: `pstack/skills/statechart/SKILL.md:31-52`

---

## 3. Statechart CLI and Test Corpus

The statechart test suite (`pstack/skills/statechart/scripts/test/cli.test.ts`) verifies the correctness of the CLI launcher, error handling across runtimes (Node.js, Bun), and output generation against a suite of corpus models (`MediaPlayer`, `Login`, `DieHard`, `LoginParallel`, `TwoPhase`, `CounterInstance`) [pstack/skills/statechart/scripts/test/cli.test.ts:1-193]().

The test runner spawns `statechart.ts` with test configurations (`*.cfg`) and view modules, asserting that:
- The generated `chart.mmd` and `report.md` match committed reference artifacts [pstack/skills/statechart/scripts/test/cli.test.ts:87-101]().
- Exit statuses correctly reflect model checking verdicts (e.g., invariant violations or deadlocks) [pstack/skills/statechart/scripts/test/cli.test.ts:92-94]().
- Launcher resolution handles absolute/relative symlinks and missing runtimes cleanly [pstack/skills/statechart/scripts/test/cli.test.ts:115-185]().

Sources: `pstack/skills/statechart/scripts/test/cli.test.ts:1-193`

---

## 4. Formal Verification and App-Driving Lifecycle Skills

In addition to statechart model checking, the `pstack` verification system includes four core meta-skills that automate validation across codebases:

### `create-verification-skill`
Scaffolds a project-local skill (`.cursor/skills/verify-<app>/`) that programs an agent to launch, inspect, drive, and capture evidence from the real application surface [pstack/skills/create-verification-skill/SKILL.md:1-44](). It inventories user-facing features, builds a feature map (`features/README.md`), and proves the harness end-to-end prior to sign-off [pstack/skills/create-verification-skill/SKILL.md:9-41]().

### `maintain-verification-skill`
Acts as a periodic upkeep loop that audits existing verification skills and feature maps against source code changes, executing concurrent source reviews and live verification passes [pstack/skills/maintain-verification-skill/SKILL.md:1-39]().

### `create-formal-verification-skill`
Identifies high-risk business logic or concurrency bottlenecks where tests are insufficient, selects an appropriate formal verification tool (such as TLA+ for state ordering or verifiers for memory safety), establishes models, and generates a project-local skill with tracked sync commits [pstack/skills/create-formal-verification-skill/SKILL.md:1-43]().

### `maintain-formal-verification-skill`
Brings formal verifications and TLA+ models back into alignment after code refactors or merges. It diffs covered files from the last sync commit, updates verification harnesses without weakening properties, and distinguishes verification drift from genuine product bugs [harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md:1-60]().

Sources: `pstack/skills/create-verification-skill/SKILL.md:1-45`, `pstack/skills/maintain-verification-skill/SKILL.md:1-40`, `pstack/skills/create-formal-verification-skill/SKILL.md:1-46`, `harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md:1-61`

---

# Page: Claude Code Harness

# Claude Code Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/.claude-plugin/plugin.json](harness/pstack/claude-code/.claude-plugin/plugin.json)
- [harness/pstack/claude-code/README.md](harness/pstack/claude-code/README.md)
- [harness/pstack/claude-code/docs/guide/07-overnight.md](harness/pstack/claude-code/docs/guide/07-overnight.md)
- [harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md](harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md)
- [harness/pstack/claude-code/plugin.json](harness/pstack/claude-code/plugin.json)
- [harness/pstack/claude-code/skills/ketchup-video/SKILL.md](harness/pstack/claude-code/skills/ketchup-video/SKILL.md)
- [harness/pstack/claude-code/skills/ketchup/SKILL.md](harness/pstack/claude-code/skills/ketchup/SKILL.md)
- [harness/pstack/claude-code/skills/make-bot-ui/SKILL.md](harness/pstack/claude-code/skills/make-bot-ui/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/SKILL.md](harness/pstack/claude-code/skills/poteto-help/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/references/recipes.md](harness/pstack/claude-code/skills/poteto-help/references/recipes.md)
- [harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md](harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md)
- [pstack/.cursor-plugin/plugin.json](pstack/.cursor-plugin/plugin.json)
- [pstack/README.md](pstack/README.md)
- [pstack/docs/guide/07-overnight.md](pstack/docs/guide/07-overnight.md)
- [pstack/docs/guide/10-recipes-and-pitfalls.md](pstack/docs/guide/10-recipes-and-pitfalls.md)
- [pstack/plugin.json](pstack/plugin.json)
- [pstack/skills/ketchup-video/SKILL.md](pstack/skills/ketchup-video/SKILL.md)
- [pstack/skills/ketchup/SKILL.md](pstack/skills/ketchup/SKILL.md)
- [pstack/skills/make-bot-ui/SKILL.md](pstack/skills/make-bot-ui/SKILL.md)
- [pstack/skills/poteto-help/SKILL.md](pstack/skills/poteto-help/SKILL.md)
- [pstack/skills/poteto-help/references/recipes.md](pstack/skills/poteto-help/references/recipes.md)
- [pstack/skills/poteto-mode/playbooks/orchestrate.md](pstack/skills/poteto-mode/playbooks/orchestrate.md)
- [pstack/skills/principle-build-the-lever/SKILL.md](pstack/skills/principle-build-the-lever/SKILL.md)
- [pstack/skills/unslop/SKILL.md](pstack/skills/unslop/SKILL.md)
- [scripts/generate-pstack-harness-trees.mjs](scripts/generate-pstack-harness-trees.mjs)

</details>



## Purpose and Scope
This page documents the technical implementation of the Claude Code harness for the `pstack` plugin located under `harness/pstack/claude-code` and managed via `scripts/generate-pstack-harness-trees.mjs`. While `pstack` is natively optimized for Cursor's multi-agent runtime, custom modes, and model-routing controls, the Claude Code harness mirrors the plugin tree to make `pstack` compatible with Anthropic's Claude Code CLI. This documentation covers directory mirroring, manifest variations, namespace prefixing, adapter shims, stubbed Cursor-only features, and the CI synchronization workflow.

---

## 1. Tree Mirroring and Generation Mechanism

To support distribution on Claude Code marketplaces via commands like `/plugin marketplace add cursor/plugins` [pstack/README.md:24](), the repository maintains a dedicated harness tree at `harness/pstack/` (and its sub-variant `harness/pstack/claude-code/`). Rather than maintaining duplicate files by hand, the build system uses the Node.js script `scripts/generate-pstack-harness-trees.mjs` to synchronize the core `pstack` source directory with the Claude Code harness target.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeveloperEditsPstackSource"]
        B["RunSyncScript"]
    end
    subgraph "CodeEntitySpace"
        C["pstack/"] -->|"SourceFiles"| D["scripts/generate-pstack-harness-trees.mjs"]
        D -->|"MirrorsAndTransforms"| E["harness/pstack/"]
        E -->|"ClaudePluginTarget"| F["harness/pstack/claude-code/"]
    end
    A --> C
    B --> D
    
    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 1: Bridging source maintenance to harness generation via `scripts/generate-pstack-harness-trees.mjs`.*

Sources: [pstack/README.md:32-33](), [scripts/generate-pstack-harness-trees.mjs:1-1]()

---

## 2. Manifest Variations and Plugin Directory Contracts

Claude Code expects specific manifest locations and structure under `.claude-plugin/plugin.json` alongside standard root-level plugin descriptors. The generator ensures that both standard schemas and Claude Code specific placement rules are respected.

| Manifest Path | Role & Schema Target | Key Differences |
| :--- | :--- | :--- |
| `pstack/plugin.json` | Universal Agent Plugin Schema [pstack/plugin.json:2]() | Base metadata, author, and keyword configuration for Cursor marketplace ingestion. |
| `harness/pstack/claude-code/.claude-plugin/plugin.json` | Claude Code Marketplace Manifest [harness/pstack/claude-code/.claude-plugin/plugin.json:2]() | Mirrors root properties while satisfying Claude Code's nested directory convention for local/remote plugins. |
| `harness/pstack/claude-code/plugin.json` | Fallback Plugin Manifest [harness/pstack/claude-code/plugin.json:2]() | Ensures root-level resolution compatibility when loaded directly as a standalone package. |

Sources: [pstack/plugin.json:1-21](), [harness/pstack/claude-code/.claude-plugin/plugin.json:1-21](), [harness/pstack/claude-code/plugin.json:1-21]()

---

## 3. Adapter Shims and Namespace Prefixing

Because Claude Code prefixes all installed plugin commands and agents with the marketplace/plugin namespace, commands native to Cursor must be invoked with a prefix [pstack/README.md:30](). For example, `/poteto-mode` becomes `/pstack:poteto-mode` [pstack/README.md:30]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInvokesPotetoMode"]
        B["ClaudeCodeRuntimeExecution"]
    end
    subgraph "CodeEntitySpace"
        C["harness/pstack/claude-code/"] -->|"LoadsAdapterDoc"| D["docs/harness/claude-code.md"]
        D -->|"NamespacedMapping"| E["/pstack:poteto-mode"]
        E -->|"WritesModelRules"| F["~/.claude/rules/pstack-models.md"]
    end
    A --> C
    B --> E
    
    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 2: Namespace routing and rule path mapping for Claude Code execution.*

The adapter shims documented in `docs/harness/claude-code.md` instruct sessions to map Cursor-specific concepts (such as `.cursor/rules/pstack-models.mdc`) to Claude Code equivalents (such as `~/.claude/rules/pstack-models.md`) [pstack/README.md:30]().

Sources: [pstack/README.md:30](), [harness/pstack/claude-code/skills/poteto-help/SKILL.md:9-10]()

---

## 4. Stubbed and Unsupported Cursor-Only Features

Certain features utilized by `pstack` rely deeply on proprietary Cursor platform integrations. When running within the Claude Code harness, these features are explicitly stubbed or skipped:

* **Custom Modes & Keybinds**: Features that rely on Option+Enter / Alt+Enter custom mode registration or UI agent window panels are treated as standard chat sessions where the user must invoke `/pstack:poteto-mode` explicitly [pstack/SKILL.md:1-22]().
* **Bugbot & Native Automations**: Steps that invoke Cursor-specific background agents like Bugbot or native IDE automations are bypassed with a descriptive one-line log note rather than failing the execution tree [pstack/README.md:30]().
* **Model Configuration Paths**: Model choices are written to `~/.claude/rules/pstack-models.md` instead of `~/.cursor/rules/pstack-models.mdc` [pstack/README.md:30]().
* **Subagent Runtimes**: While Agent Skills format parsing is fully supported by Claude Code, advanced per-role subagent orchestration models rely on harness text instructions rather than native IDE multi-model worker spawning [pstack/skills/poteto-help/SKILL.md:48-50]().

Sources: [pstack/README.md:30](), [pstack/skills/poteto-help/SKILL.md:46-50]()

---

## 5. Synchronization Workflow and CI Checks

To prevent drift between the primary `pstack` plugin tree and the generated Claude Code harness, repository CI pipelines enforce strict synchronization rules [pstack/README.md:32]().

1. **Source Modification**: Engineers make edits to core skills, rules, or manifests inside `pstack/`.
2. **Generation Execution**: Run the generation script locally from the repository root [pstack/README.md:32]():
   ```bash
   node scripts/generate-pstack-harness-trees.mjs
   ```
3. **Commit Artifacts**: Commit both the source changes and the updated files under `harness/pstack/` [pstack/README.md:32]().
4. **CI Gate**: Continuous integration workflows automatically verify tree parity; CI fails if the generated harness copy is out of date [pstack/README.md:32]().

Sources: [pstack/README.md:32-33](), [scripts/generate-pstack-harness-trees.mjs:1-1]()

---

# Page: Voice and Model-Consultation Plugins

# Voice and Model-Consultation Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli-for-agent/.cursor-plugin/plugin.json](cli-for-agent/.cursor-plugin/plugin.json)
- [grok-voice/.cursor-plugin/plugin.json](grok-voice/.cursor-plugin/plugin.json)
- [grok-voice/LICENSE](grok-voice/LICENSE)
- [grok-voice/README.md](grok-voice/README.md)
- [grok-voice/assets/logo.png](grok-voice/assets/logo.png)
- [grok-voice/assets/logo.svg](grok-voice/assets/logo.svg)
- [grok-voice/skills/add-dictation/SKILL.md](grok-voice/skills/add-dictation/SKILL.md)
- [grok-voice/skills/add-read-aloud/SKILL.md](grok-voice/skills/add-read-aloud/SKILL.md)
- [grok-voice/skills/add-voice/SKILL.md](grok-voice/skills/add-voice/SKILL.md)

</details>



## Purpose and Scope

This section provides an overview of plugins that extend agent capabilities with multimodal interfaces and multi-model reasoning support. Specifically, the `grok-voice` plugin integrates xAI speech APIs for real-time speech-to-speech, transcription, and text-to-speech [grok-voice/README.md:1-16](), while the `advisor` plugin introduces rigorous second-opinion reasoning by consulting a stronger model at critical development checkpoints [advisor/skills/advisor/SKILL.md:1-16](). 

As a parent page, this document outlines the high-level architecture of these systems. For comprehensive implementation guides, see [Grok Voice Plugin](#3.5.1) and [Advisor Plugin](#3.5.2).

Sources: [grok-voice/README.md:1-16](), [grok-voice/.cursor-plugin/plugin.json:1-33]()

---

## 1. Grok Voice Plugin (`grok-voice`)

The `grok-voice` plugin equips applications with conversational voice capabilities powered by xAI APIs [grok-voice/.cursor-plugin/plugin.json:1-33](). It defines four core skills that manage real-time duplex audio sessions, batch and streaming text-to-speech, transcription, and diagnostic debugging loops [grok-voice/README.md:1-12](), [grok-voice/skills/add-voice/SKILL.md:1-9]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Realtime Speech-to-Speech add-voice"]
        B["Dictation and STT add-dictation"]
        C["Read Aloud and TTS add-read-aloud"]
        D["Voice Session Debugging debug-voice"]
    end
    subgraph CodeEntitySpace
        S1["grok-voice/skills/add-voice/SKILL.md"]
        S2["grok-voice/skills/add-dictation/SKILL.md"]
        S3["grok-voice/skills/add-read-aloud/SKILL.md"]
        S4["grok-voice/.cursor-plugin/plugin.json"]
    end
    A --> S1
    B --> S2
    C --> S3
    D --> S4
```
*Sources: [grok-voice/README.md:1-12](), [grok-voice/.cursor-plugin/plugin.json:1-33](), [grok-voice/skills/add-voice/SKILL.md:1-9]()

For details on WebSocket endpoints (`wss://api.x.ai/v1/realtime`, `wss://api.x.ai/v1/stt`, `wss://api.x.ai/v1/tts`), client secret minting protocols, audio event handling, and batch versus streaming decision criteria, see [Grok Voice Plugin](#3.5.1).

Sources: [grok-voice/README.md:1-16](), [grok-voice/skills/add-dictation/SKILL.md:1-30](), [grok-voice/skills/add-read-aloud/SKILL.md:1-30]()

---

## 2. Advisor Plugin (`advisor`)

The `advisor` plugin implements a governance and second-opinion framework that prompts a stronger model at critical decision gates [advisor/skills/advisor/SKILL.md:1-16](). State is persisted in project-local configuration files, and execution is guided by a specialized subagent and event hooks [advisor/skills/advisor/SKILL.md:17-65](), [advisor/hooks/hooks.json:1-27]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NC["User Command /advisor"]
        CP["Decision Checkpoints"]
    end
    subgraph CodeEntitySpace
        SK["advisor/skills/advisor/SKILL.md"]
        ST[".cursor/advisor/state.json"]
        HK["advisor/hooks/hooks.json"]
        AG["advisor/agents/advisor-subagent.md"]
    end
    NC --> SK
    SK --> ST
    HK --> AG
    ST --> AG
```
*Sources: [advisor/skills/advisor/SKILL.md:1-65](), [advisor/hooks/hooks.json:1-27]()

For details on the `/advisor` command interface, state schema, checkpoint protocols (major decisions, stuck states, pre-completion verifications), briefing generation templates, and hook scripts (`capture-response.sh`, `lib.sh`), see [Advisor Plugin](#3.5.2).

Sources: [advisor/skills/advisor/SKILL.md:1-65](), [advisor/hooks/hooks.json:1-27]()

---

# Page: Grok Voice Plugin

# Grok Voice Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli-for-agent/.cursor-plugin/plugin.json](cli-for-agent/.cursor-plugin/plugin.json)
- [grok-voice/.cursor-plugin/plugin.json](grok-voice/.cursor-plugin/plugin.json)
- [grok-voice/LICENSE](grok-voice/LICENSE)
- [grok-voice/README.md](grok-voice/README.md)
- [grok-voice/assets/logo.png](grok-voice/assets/logo.png)
- [grok-voice/assets/logo.svg](grok-voice/assets/logo.svg)
- [grok-voice/skills/add-dictation/SKILL.md](grok-voice/skills/add-dictation/SKILL.md)
- [grok-voice/skills/add-read-aloud/SKILL.md](grok-voice/skills/add-read-aloud/SKILL.md)
- [grok-voice/skills/add-voice/SKILL.md](grok-voice/skills/add-voice/SKILL.md)

</details>



The `grok-voice` plugin (`[grok-voice/.cursor-plugin/plugin.json:1-34]`) extends applications with xAI voice capabilities. It provides four core skills: real-time bidirectional speech-to-speech (`add-voice`), batch and streaming speech-to-text dictation (`add-dictation`), batch and streaming text-to-speech read-aloud (`add-read-aloud`), and a log-driven debugging and fix loop (`debug-voice`) (`[grok-voice/README.md:1-12]`).

---

## 1. Skill Architecture Overview

The plugin organizes its automation assets under convention-based skill directories. Each skill targets specific audio modalities and interaction patterns:

- **`add-voice`**: Wires bidirectional WebSocket communication (`wss://api.x.ai/v1/realtime`), ephemeral token minting via `POST /v1/realtime/client_secrets`, and browser/app microphone streams (`[grok-voice/skills/add-voice/SKILL.md:1-44]`).
- **`add-dictation`**: Implements speech-to-text (STT) processing via `POST https://api.x.ai/v1/stt` (batch) and `wss://api.x.ai/v1/stt` (streaming) (`[grok-voice/skills/add-dictation/SKILL.md:25-31]`).
- **`add-read-aloud`**: Implements text-to-speech (TTS) generation via `POST https://api.x.ai/v1/tts` (batch) and `wss://api.x.ai/v1/tts` (streaming) (`[grok-voice/skills/add-read-aloud/SKILL.md:21-27]`).
- **`debug-voice`**: Installs a developer-only logging sink (`.voice-logs/<sessionId>.ndjson`) and a symptom-to-signature resolution map (`[grok-voice/README.md:10]`, `[grok-voice/skills/add-voice/SKILL.md:109-112]`).

Sources: `[grok-voice/.cursor-plugin/plugin.json:1-34]`, `[grok-voice/README.md:1-17]`, `[grok-voice/skills/add-voice/SKILL.md:1-10]`, `[grok-voice/skills/add-dictation/SKILL.md:1-10]`, `[grok-voice/skills/add-read-aloud/SKILL.md:1-9]`

---

## 2. Real-Time Speech-to-Speech (`add-voice`)

The `add-voice` skill establishes a full-duplex session using `wss://api.x.ai/v1/realtime?model=grok-voice-latest` (`[grok-voice/skills/add-voice/SKILL.md:17-43]`). Because browsers cannot securely attach long-lived API keys to WebSocket headers or handle direct server-side bearer tokens safely in client bundles, authentication relies on ephemeral client secrets minted via `POST /v1/realtime/client_secrets` (`[grok-voice/skills/add-voice/SKILL.md:36-39]`).

### Client Secret Minting & Connection Flow

1. **Server Secret Generation**: The application backend requests an ephemeral client secret via `POST https://api.x.ai/v1/realtime/client_secrets` using the server-side `XAI_API_KEY` (`[grok-voice/skills/add-voice/SKILL.md:37-38]`).
2. **Subprotocol Authentication**: The client establishes a WebSocket connection to `wss://api.x.ai/v1/realtime?model=grok-voice-latest`, passing the ephemeral secret via the browser `sec-websocket-protocol` header format: `xai-client-secret.<token>` (`[grok-voice/skills/add-voice/SKILL.md:38,64-65]`).
3. **Session Initialization**: Upon opening the socket, the client sends a `session.update` event configuring parameters such as `voice` (defaulting to `"eve"`), instructions, and `turn_detection: { type: "server_vad" }` (`[grok-voice/skills/add-voice/SKILL.md:43,68-75]`).

```mermaid
title "Speech-to-Speech Realtime Data Flow and Code Entities"
graph TD
    BrowserClient["BrowserClient"] -->|"POST /v1/realtime/client_secrets"| BackendRelay["BackendRelay"]
    BackendRelay -->|"Bearer XAI_API_KEY"| xAIAPI["xAIAPI"]
    xAIAPI -->|"Ephemeral Token"| BackendRelay
    BackendRelay -->|"xai-client-secret.<token>"| BrowserClient
    BrowserClient -->|"wss://api.x.ai/v1/realtime?model=grok-voice-latest"| xAIRealtimeWS["xAIRealtimeWS"]
    AudioContext["AudioContext"] -->|"input_audio_buffer.append / PCM 24kHz"| xAIRealtimeWS
    xAIRealtimeWS -->|"response.output_audio.delta"| AudioPlayer["AudioPlayer"]
```
Sources: `[grok-voice/skills/add-voice/SKILL.md:36-84]`

---

## 3. Speech-to-Text Dictation (`add-dictation`)

The `add-dictation` skill supports two execution modes:

- **Batch Mode (`POST https://api.x.ai/v1/stt`)**: Accepts multipart form uploads (`file` or `url`, up to 500 MB) and automatically detects audio containers (`WAV`, `MP3`, `OGG`, `Opus`, `FLAC`, `AAC`, `MP4`, `M4A`, `MKV`, `WebM`) (`[grok-voice/skills/add-dictation/SKILL.md:27-29,47-48]`). Model selection relies on the latest listed model (e.g., `grok-voice-transcribe-2.0`) (`[grok-voice/skills/add-dictation/SKILL.md:23]`).
- **Streaming Mode (`wss://api.x.ai/v1/stt`)**: Requires a backend relay to manage authentication (`Authorization: Bearer ${process.env.XAI_API_KEY}`) and forward binary PCM frames (`16 kHz`, `100 ms frames = 3,200 bytes`) (`[grok-voice/skills/add-dictation/SKILL.md:30,89-104]`).

### Audio Event Protocol

Clients handle incoming JSON events from `wss://api.x.ai/v1/stt`:
- `transcript.created`: Signals readiness to receive audio buffers (`[grok-voice/skills/add-dictation/SKILL.md:118]`).
- `transcript.partial`: Delivers interim (`is_final: false`), chunk-final (`is_final: true`), or speech-final (`speech_final: true`) text updates (`[grok-voice/skills/add-dictation/SKILL.md:119-122]`).
- `error`: Transmits exception payloads that typically trigger socket closure (`[grok-voice/skills/add-dictation/SKILL.md:97]`).

Sources: `[grok-voice/skills/add-dictation/SKILL.md:1-123]`

---

## 4. Text-to-Speech Read Aloud (`add-read-aloud`)

The `add-read-aloud` skill renders speech outputs from textual inputs:

- **Batch Mode (`POST https://api.x.ai/v1/tts`)**: The default path for assistant reply speaker buttons. It transmits JSON payloads containing `text`, `voice_id`, and `language` (`"auto"` or BCP-47 codes), returning an audio stream (defaulting to MP3 at 24 kHz / 128 kbps) (`[grok-voice/skills/add-read-aloud/SKILL.md:25,53-75]`). Function helper `speak()` handles request formation and error mapping (`[grok-voice/skills/add-read-aloud/SKILL.md:58-75]`).
- **Streaming Mode (`wss://api.x.ai/v1/tts`)**: Routed through a backend relay to support live synthesis before full text generation completes, handling inputs exceeding 15,000 characters (`[grok-voice/skills/add-read-aloud/SKILL.md:26,49]`).

```mermaid
title "Dictation and Read-Aloud Processing Pipeline"
graph TD
    ClientApp["ClientApp / MediaRecorder"] -->|"FormData / POST /api/dictation"| ServerRoute["transcribe() / POST /v1/stt"]
    ServerRoute -->|"Multipart Form"| xAISttAPI["xAI STT API"]
    ClientApp2["ClientApp / Audio"] -->|"JSON / POST /api/tts"| ServerTtsRoute["speak() / POST /v1/tts"]
    ServerTtsRoute -->|"JSON Payload"| xAITtsAPI["xAI TTS API"]
    xAITtsAPI -->|"Audio Stream"| ServerTtsRoute
    ServerTtsRoute -->|"Blob URL"| ClientApp2
```
Sources: `[grok-voice/skills/add-dictation/SKILL.md:41-71]`, `[grok-voice/skills/add-read-aloud/SKILL.md:21-76]`

---

## 5. Batch vs Streaming Decision Guide

| Modality | Batch Endpoint | Streaming Endpoint | Recommended Use Case |
| --- | --- | --- | --- |
| **Dictation (STT)** | `POST /v1/stt` (`[grok-voice/skills/add-dictation/SKILL.md:29]()`) | `wss://api.x.ai/v1/stt` (`[grok-voice/skills/add-dictation/SKILL.md:30]()`) | Use batch for composer mic buttons and file uploads; use streaming for live captions and push-to-talk. |
| **Read Aloud (TTS)** | `POST /v1/tts` (`[grok-voice/skills/add-read-aloud/SKILL.md:25]()`) | `wss://api.x.ai/v1/tts` (`[grok-voice/skills/add-read-aloud/SKILL.md:26]()`) | Use batch for assistant message speaker buttons; use streaming when audio must precede full text generation. |
| **Speech-to-Speech** | N/A | `wss://api.x.ai/v1/realtime` (`[grok-voice/skills/add-voice/SKILL.md:17]()`) | Use real-time sockets for bidirectional conversational voice agents. |

Sources: `[grok-voice/skills/add-dictation/SKILL.md:27-31]`, `[grok-voice/skills/add-read-aloud/SKILL.md:21-28]`, `[grok-voice/skills/add-voice/SKILL.md:17-43]`

---

## 6. Debugging Voice Sessions (`debug-voice`)

The `debug-voice` skill provides a structured diagnostic pipeline for troubleshooting audio integration errors. It establishes a local logging sink (`POST /api/voice/log` writing to gitignored `.voice-logs/<sessionId>.ndjson`) that reduces audio payloads to byte counts and captures state transitions (`[grok-voice/README.md:10]`, `[grok-voice/skills/add-voice/SKILL.md:109-110]`).

```mermaid
title "Voice Session Debugging and Fix Pipeline"
graph TD
    VoiceSessionClient["VoiceSessionClient"] -->|"POST /api/voice/log (Byte Counts)"| LogSinkEndpoint["LogSinkEndpoint"]
    LogSinkEndpoint -->|"Write NDJSON"| VoiceLogDirectory["VoiceLogDirectory[.voice-logs/]"]
    DeveloperReport["DeveloperReport"] -->|"Match Symptom to Signature"| DebugVoiceSkill["DebugVoiceSkill"]
    VoiceLogDirectory -->|"Inspect Traces"| DebugVoiceSkill
    DebugVoiceSkill -->|"Apply Targeted Fix"| AppImplementation["AppImplementation"]
```
Sources: `[grok-voice/README.md:1-16]`, `[grok-voice/skills/add-voice/SKILL.md:109-117]`

---

# Page: Advisor Plugin

# Advisor Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advisor/.cursor-plugin/plugin.json](advisor/.cursor-plugin/plugin.json)
- [advisor/CHANGELOG.md](advisor/CHANGELOG.md)
- [advisor/LICENSE](advisor/LICENSE)
- [advisor/README.md](advisor/README.md)
- [advisor/agents/advisor-subagent.md](advisor/agents/advisor-subagent.md)
- [advisor/assets/avatar.png](advisor/assets/avatar.png)
- [advisor/hooks/capture-response.sh](advisor/hooks/capture-response.sh)
- [advisor/hooks/hooks.json](advisor/hooks/hooks.json)
- [advisor/hooks/lib.sh](advisor/hooks/lib.sh)
- [advisor/skills/advisor/SKILL.md](advisor/skills/advisor/SKILL.md)

</details>



The Advisor plugin extends Cursor agents with a multi-model consultation protocol. It allows the main working model to consult a second, stronger model (pinned by default to Grok 4.6 at high reasoning effort) at critical project checkpoints: before making major decisions, when stuck on persistent errors, and prior to declaring a task complete. This wiki page provides a comprehensive technical reference for the plugin's architecture, state machine, checkpoint protocols, subagent definition, and event-driven hook infrastructure.

Sources: [`advisor/README.md:1-88]()`, [`advisor/.cursor-plugin/plugin.json:1-34]()`

---

## 1. Plugin Metadata and Component Architecture

The Advisor plugin is packaged as a developer tool component within the `cursor/plugins` repository. Its manifest configuration (`[advisor/.cursor-plugin/plugin.json:1-33]()`) registers its skills, agents, and hook suites.

```json
{
  "name": "advisor",
  "displayName": "Advisor",
  "version": "1.0.0",
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks.json"
}
```

The plugin relies on convention-over-configuration layouts:
- **Skills (`skills/`)**: Houses the primary `/advisor` command logic (`[advisor/skills/advisor/SKILL.md:1-90]()`).
- **Agents (`agents/`)**: Houses the read-only consultation subagent (`[advisor/agents/advisor-subagent.md:1-48]()`).
- **Hooks (`hooks/`)**: Implements response capture, file edit tracking, consult logging, and end-of-turn nudges (`[advisor/hooks/hooks.json:1-27]()`, `[advisor/hooks/lib.sh:1-61]()`).

Sources: [`advisor/.cursor-plugin/plugin.json:1-34]()`, [`advisor/CHANGELOG.md:1-8]()`

---

## 2. Command Processing and State Management

The core interface is driven by the `/advisor` skill (`[advisor/skills/advisor/SKILL.md:19-31]()`), which interprets natural language commands and manages persistent project state inside `.cursor/advisor/state.json` (`[advisor/skills/advisor/SKILL.md:17-18]()`).

### Natural Language Space to Code Entity Mapping: Commands and State

The following diagram bridges user-facing command strings to the underlying script functions and state artifacts that process them.

```mermaid
flowchart TD
    UserInput["User types /advisor command"] --> SkillFile["advisor/skills/advisor/SKILL.md"]
    SkillFile --> StateWrite["Write .cursor/advisor/state.json"]
    HookInput["Hook execution event"] --> LibScript["advisor/hooks/lib.sh:advisor_bind_conversation"]
    LibScript --> StateUpdate["advisor/hooks/lib.sh:advisor_state_update"]
    StateUpdate --> StateFile[".cursor/advisor/state.json"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillFile
        LibScript
        StateUpdate
        StateFile
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput
        HookInput
    end
```
Sources: [`advisor/skills/advisor/SKILL.md:19-67]()`, [`advisor/hooks/lib.sh:18-61]()`

### State File Schema and Conversation Binding

State lives at `.cursor/advisor/state.json` relative to the project root (`[advisor/skills/advisor/SKILL.md:17-18]()`). When enabled, hooks track active conversations using helper functions defined in `[advisor/hooks/lib.sh:1-61]()`.

```json
{
  "enabled": true,
  "model": "cursor-grok-4.6-xhigh",
  "nudge": true,
  "advisor_agent_id": null,
  "conversation_id": null,
  "transcript_path": null,
  "consults": 0,
  "last_consult_at": null,
  "enabled_at": "2026-03-30T00:00:00Z"
}
```

The function `advisor_bind_conversation` (`[advisor/hooks/lib.sh:42-61]()`) ensures that state updates only apply to the conversation that originally initialized the advisor, rejecting events from foreign conversations.

Sources: [`advisor/skills/advisor/SKILL.md:46-65]()`, [`advisor/hooks/lib.sh:42-61]()`

---

## 3. Checkpoint Protocols

To prevent excessive token consumption while maintaining high quality, the plugin enforces strict rules on *when* the advisor is consulted (`[advisor/skills/advisor/SKILL.md:70-80]()`). The main model must consult the advisor at exactly four categories of checkpoints:

1. **Before a Major Decision**: Choosing between conflicting architectures, performing schema/data migrations, deleting modules, altering public APIs, or touching security-sensitive code (auth, payments). Consultations occur once per plan, not per file (`[advisor/skills/advisor/SKILL.md:74-74]()`).
2. **When Stuck**: Encountering the same error or failing test after two genuine fix attempts, encountering unexplained behavior, or preparing to add workarounds (such as retry loops, `sleep` statements, broad `try/except` blocks, or disabled tests) (`[advisor/skills/advisor/SKILL.md:75-75]()`).
3. **Before Declaring Done**: On any task modifying logic or touching multiple files, a pre-completion consult must be performed before summarizing work (`[advisor/skills/advisor/SKILL.md:76-76]()`).
4. **On Request**: Explicit user invocation via `/advisor ask <question>` (`[advisor/skills/advisor/SKILL.md:77-77]()`).

Sources: [`advisor/skills/advisor/SKILL.md:70-80]()`

---

## 4. The Advisor Subagent (`advisor-subagent`)

The consultation target is a dedicated read-only subagent configured in `[advisor/agents/advisor-subagent.md:1-48]()`. 

### Natural Language Space to Code Entity Mapping: Checkpoints and Subagent Execution

```mermaid
flowchart TD
    NaturalTrigger["User/Agent Checkpoint Intent (Stuck/Decision/Done)"] --> SkillScript["advisor/skills/advisor/SKILL.md"]
    SkillScript --> BriefingGen["Briefing Generation"]
    BriefingGen --> AgentSpawn["Subagent Spawn (advisor/agents/advisor-subagent.md)"]
    AgentSpawn --> SubagentResult["Structured Verdict Output"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        SkillScript
        BriefingGen
        AgentSpawn
        SubagentResult
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NaturalTrigger
    end
```
Sources: [`advisor/agents/advisor-subagent.md:1-49]()`, [`advisor/skills/advisor/SKILL.md:81-90]()`

### Response Structure

The subagent responds concisely (under 400 words) using a structured evaluation template (`[advisor/agents/advisor-subagent.md:24-39]()`):
- **Verdict**: `proceed` | `proceed with changes` | `stop`
- **Why**: Two to three sentences explaining the reasoning.
- **Recommendations**: Specific actionable items with file paths or commands.
- **Risks / verify before done**: Potential failure modes and validation steps.
- **Answers**: Direct answers to questions raised in the briefing.
- **Confidence**: `high` | `medium` | `low` alongside failure conditions.

Sources: [`advisor/agents/advisor-subagent.md:20-40]()`

---

## 5. Hook Infrastructure and Event Tracking

The plugin registers four event hooks in `[advisor/hooks/hooks.json:1-27]()`:

| Hook Event | Script Target | Purpose |
| --- | --- | --- |
| `afterFileEdit` | `mark-pending.sh` | Creates a `.cursor/advisor/pending` marker indicating edits occurred since the last consult (`[advisor/hooks/hooks.json:4-8]()`). |
| `afterAgentResponse` | `capture-response.sh` | Captures the tail of the latest assistant response in `last-response.txt` (`[advisor/hooks/hooks.json:9-13]()`, `[advisor/hooks/capture-response.sh:1-20]()`). |
| `subagentStop` | `record-consult.sh` | Increments consult counters and appends verdicts to `log.md` (`[advisor/hooks/hooks.json:14-19]()`). |
| `stop` | `stop-hook.sh` | Nudges the agent to perform a pre-completion consult if unreviewed edits exist (`[advisor/hooks/hooks.json:20-25]()`). |

Sources: [`advisor/hooks/hooks.json:1-28]()`, [`advisor/hooks/capture-response.sh:1-20]()`, [`advisor/hooks/lib.sh:1-61]()`

---

## 6. Model Selection and Cost Profiles

By default, the advisor utilizes the latest Grok model configured at its maximum reasoning effort (`cursor-grok-4.6-xhigh`) (`[advisor/skills/advisor/SKILL.md:34-36]()`). Developers can override this by supplying an alternative subagent model slug via `/advisor <model>` (e.g., `/advisor composer-2.5`) (`[advisor/skills/advisor/SKILL.md:26-26]()`). Team policy restrictions and platform plan limits apply to the advisor subagent identically to standard subagents (`[advisor/README.md:58-60]()`).

Sources: [`advisor/skills/advisor/SKILL.md:34-45]()`, [`advisor/README.md:58-60]()`

---

# Page: Third-Party Integrations

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [third_party/finance/.cursor-plugin/plugin.json](third_party/finance/.cursor-plugin/plugin.json)
- [third_party/finance/CHANGELOG.md](third_party/finance/CHANGELOG.md)
- [third_party/finance/README.md](third_party/finance/README.md)
- [third_party/finance/assets/logo.svg](third_party/finance/assets/logo.svg)
- [third_party/finance/mcp.json](third_party/finance/mcp.json)
- [third_party/sharepoint/.cursor-plugin/plugin.json](third_party/sharepoint/.cursor-plugin/plugin.json)
- [third_party/sharepoint/CHANGELOG.md](third_party/sharepoint/CHANGELOG.md)
- [third_party/sharepoint/LICENSE](third_party/sharepoint/LICENSE)
- [third_party/sharepoint/README.md](third_party/sharepoint/README.md)
- [third_party/sharepoint/assets/logo.svg](third_party/sharepoint/assets/logo.svg)
- [third_party/sharepoint/mcp.json](third_party/sharepoint/mcp.json)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



This page catalogs the 100+ third-party Model Context Protocol (MCP) integrations available in the Cursor marketplace [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54](). These plugins extend Cursor, Grok Bot, and Sand agents with capabilities spanning productivity tools, CRM systems, financial services, commerce, and web automation. 

As a PARENT page, this document provides a high-level overview of architecture patterns, authentication models, client version gating, and installation workflows. For detailed documentation on specific tools, refer to the child pages listed below.

- [Productivity and Developer Tool Integrations](#4.1) — Gmail, Google Drive, Google Calendar, Google Docs/Sheets/Slides, GitHub, and Playwright.
- [CRM, Sales, and Revenue Intelligence Integrations](#4.2) — Salesforce, Salesforce Headless 360, Gong, HubSpot, Intercom, Outreach, Amplemarket, Clay, Attio, Hunter, HighLevel, Zoho CRM, and Zoho Desk.
- [HR, Recruiting, Payroll, and Workforce Integrations](#4.3) — Ashby, Workable, Greenhouse, Workday, Upwork, Juicebox, Rippling, and Gusto.
- [Finance, Travel, and Legal Integrations](#4.4) — Navan, Docusign, Brex, Mercury, Xero, QuickBooks Online, Zoho Books, Business Central, Square, OnePay, Stable, and Grok Finance.
- [Marketing, Email, Forms, and Advertising Integrations](#4.5) — Klaviyo, Customer.io, MailerLite, Brevo, Beehiiv, Buffer, Typeform, Jotform, X Ads, Google Ads, Meta Ads, and TikTok for Business.
- [SEO, Analytics, and Domain Integrations](#4.6) — Semrush, Ahrefs, Similarweb, Profound, Meltwater, GoDaddy, PostHog, and Statsig.
- [Meeting, Transcription, and Communication Integrations](#4.7) — X (social graph MCP, encrypted DMs), Zoom, Microsoft Teams, Circleback, Fathom, Fireflies, Plaud, Otter.ai, Lark/Feishu, RingCentral, and WhatsApp Business.
- [Knowledge, Notes, and Document Integrations](#4.8) — Guru, Readwise, Mem, Craft, Coda, SharePoint, and Microsoft 365 suite.
- [Project Management, Scheduling, and IT Service Integrations](#4.9) — Todoist, Trello, Calendly, Smartsheet, Wrike, Jobber, ServiceNow, and Vanta.
- [Market Data, Warehouse, and Visual Content Integrations](#4.10) — Interactive Brokers, S&P Global, Daloopa, PitchBook, Google Cloud BigQuery, Databricks Genie One, Power BI, Excalidraw, Gamma, and Framer.
- [Payments, Crypto, and Brokerage Integrations](#4.11) — x-money, eToro Trading, Coinbase, Robinhood, Webull, Questrade, and Finary.
- [Commerce, Networking, and Web Automation Integrations](#4.12) — Shopify Store, Gopuff, TinyFish, and Tailscale.

Sources: [.cursor-plugin/marketplace.json:1-185](), [README.md:1-54]()

---

## Architecture and Authentication Patterns

Third-party integrations are structured as standalone directories under `third_party/`, each containing a `.cursor-plugin/plugin.json` manifest and an optional `mcp.json` or backend transport configuration [README.md:3](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/finance/.cursor-plugin/plugin.json:1-37]().

### MCP Connection Patterns

1. **Remote MCP (HTTP / Streamable HTTP)**: Most integrations point to a vendor-hosted or gateway-hosted transport URL. For instance, the Grok Finance connector points to `https://connectors-gateway.grok.com/gateway/v1/finance/mcp` [third_party/finance/CHANGELOG.md:14-17](), and SharePoint points to `https://api.cursor.com/rest-mcp/sharepoint/mcp` [third_party/sharepoint/README.md:21-30]().
2. **Server Placement Semantics (`placement: "server"`)**: Used when OAuth handshakes, credentials, and tool executions are fully managed by the backend rather than the client instance [third_party/tailscale/README.md:13-16]().
3. **Local Stdio & Tailnet Sinks**: Specialized tools (such as Tailscale) connect agents to private tailnets via backend routing without packaging local `mcp.json` files [third_party/tailscale/README.md:13-16]().

### Authentication Models

Authentication varies depending on transactional sensitivity and platform requirements:
* **Managed OAuth & PKCE**: Used for user accounts (e.g., Microsoft Entra ID OAuth for SharePoint requesting delegated scopes like `Sites.Read.All`) [third_party/sharepoint/README.md:32-34]().
* **Backend-Handled Auth**: Used by integrations like Grok Finance where credentials and Plaid links are attached securely by the backend upon user linking at `grok.com` [third_party/finance/README.md:25]().
* **Personal Access Tokens (PAT) & Variables**: Configured via environment variables and client settings.

Diagram: Marketplace Registry to Plugin Manifest Entity Mapping

```mermaid
graph TD
    MarketplaceJson[".cursor-plugin/marketplace.json"] --> FinanceManifest["third_party/finance/.cursor-plugin/plugin.json"]
    MarketplaceJson --> TailscaleManifest["third_party/tailscale/.cursor-plugin/plugin.json"]
    MarketplaceJson --> SharePointManifest["third_party/sharepoint/.cursor-plugin/plugin.json"]
    
    FinanceManifest --> FinanceMcp["third_party/finance/mcp.json"]
    TailscaleManifest --> TailscaleSkill["third_party/tailscale/skills/tailscale-setup/SKILL.md"]
    SharePointManifest --> SharePointMcp["third_party/sharepoint/mcp.json"]
    
    FinanceMcp --> GatewayEndpoint["https://connectors-gateway.grok.com/gateway/v1/finance/mcp"]
    SharePointMcp --> RestEndpoint["https://api.cursor.com/rest-mcp/sharepoint/mcp"]
```
Sources: [.cursor-plugin/marketplace.json:1-185](), [third_party/finance/.cursor-plugin/plugin.json:1-37](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/sharepoint/.cursor-plugin/plugin.json:1-34](), [third_party/finance/mcp.json:1-8](), [third_party/sharepoint/mcp.json:1-8]()

---

## Client Version Gating and Compatibility

Third-party plugins define client compatibility constraints inside their `plugin.json` manifests using the `minClientVersions` object [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](), [third_party/sharepoint/.cursor-plugin/plugin.json:5-8](). 

- **Cursor vs. Grok Bot / Sand Gating**: Certain integrations are restricted to specific runtime environments. For example, financial and networking connectors (`finance`, `tailscale`) set `"cursor": "never"` while requiring specific `grokbot` and `sand` versions (e.g., `0.49.0`) [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](). Conversely, office tools like SharePoint enforce minimum Cursor versions (e.g., `3.19.0`) [third_party/sharepoint/.cursor-plugin/plugin.json:5-8]().
- **Client Enforcement**: The marketplace indexing and client loading pipeline inspects these bounds to prevent unsupported plugins from being installed or rendered in incompatible chat environments.

Diagram: Client Gating and Routing Flow

```mermaid
graph LR
    PluginJson["plugin.json minClientVersions"] --> CheckCursor{"Cursor Client Version Check"}
    PluginJson --> CheckGrok{"Grok Bot / Sand Version Check"}
    
    CheckCursor -->|cursor: never| BlockCursor["Block in Cursor Client"]
    CheckCursor -->|cursor: >=3.19.0| AllowCursor["Allow SharePoint / Productivity Plugins"]
    
    CheckGrok -->|grokbot: >=0.49.0| AllowGrok["Allow Finance & Tailscale Plugins"]
```
Sources: [third_party/tailscale/.cursor-plugin/plugin.json:5-9](), [third_party/finance/.cursor-plugin/plugin.json:5-9](), [third_party/sharepoint/.cursor-plugin/plugin.json:5-8]()

---

## Marketplace Integration Categories

The marketplace organizes its 100+ third-party integrations into twelve functional categories [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54](). Each category represents a domain-specific set of agent capabilities and MCP servers.

| Category | Summary & Child Page Reference |
| :--- | :--- |
| **Productivity & Developer Tools** | Gmail, Google Drive, Google Calendar, Google Docs/Sheets/Slides, GitHub, and Playwright. For details, see [Productivity and Developer Tool Integrations](#4.1). |
| **CRM & Sales** | Salesforce, Salesforce Headless 360, Gong, HubSpot, Intercom, Outreach, Amplemarket, Clay, Attio, Hunter, HighLevel, Zoho CRM, and Zoho Desk. For details, see [CRM, Sales, and Revenue Intelligence Integrations](#4.2). |
| **HR & Recruiting** | Ashby, Workable, Greenhouse, Workday, Upwork, Juicebox, Rippling, and Gusto. For details, see [HR, Recruiting, Payroll, and Workforce Integrations](#4.3). |
| **Finance, Travel & Legal** | Navan, Docusign, Brex, Mercury, Xero, QuickBooks Online, Zoho Books, Business Central, Square, OnePay, Stable, and Grok Finance. For details, see [Finance, Travel, and Legal Integrations](#4.4). |
| **Marketing & Forms** | Klaviyo, Customer.io, MailerLite, Brevo, Beehiiv, Buffer, Typeform, Jotform, X Ads, Google Ads, Meta Ads, and TikTok for Business. For details, see [Marketing, Email, Forms, and Advertising Integrations](#4.5). |
| **SEO & Analytics** | Semrush, Ahrefs, Similarweb, Profound, Meltwater, GoDaddy, PostHog, and Statsig. For details, see [SEO, Analytics, and Domain Integrations](#4.6). |
| **Meetings & Communications** | X (social graph MCP, encrypted DMs), Zoom, Microsoft Teams, Circleback, Fathom, Fireflies, Plaud, Otter.ai, Lark/Feishu, RingCentral, and WhatsApp Business. For details, see [Meeting, Transcription, and Communication Integrations](#4.7). |
| **Knowledge & Documents** | Guru, Readwise, Mem, Craft, Coda, SharePoint, and Microsoft 365 suite. For details, see [Knowledge, Notes, and Document Integrations](#4.8). |
| **Project Management** | Todoist, Trello, Calendly, Smartsheet, Wrike, Jobber, ServiceNow, and Vanta. For details, see [Project Management, Scheduling, and IT Service Integrations](#4.9). |
| **Market Data & Visuals** | Interactive Brokers, S&P Global, Daloopa, PitchBook, Google Cloud BigQuery, Databricks Genie One, Power BI, Excalidraw, Gamma, and Framer. For details, see [Market Data, Warehouse, and Visual Content Integrations](#4.10). |
| **Payments & Brokerage** | x-money, eToro Trading, Coinbase, Robinhood, Webull, Questrade, and Finary. For details, see [Payments, Crypto, and Brokerage Integrations](#4.11). |
| **Commerce & Web Automation** | Shopify Store (with `shopify.mdc` rules), Gopuff, TinyFish, and Tailscale. For details, see [Commerce, Networking, and Web Automation Integrations](#4.12). |

Sources: [.cursor-plugin/marketplace.json:97-185](), [README.md:26-54]()

---

## Installation and Configuration

Installing and configuring third-party plugins follows a standardized workflow across supported clients:

1. **Discovery**: Plugins are indexed centrally via `.cursor-plugin/marketplace.json` [.cursor-plugin/marketplace.json:1-185]() and displayed in the marketplace UI.
2. **Credential Setup**: For token-based or OAuth-backed integrations (such as Microsoft Entra ID for SharePoint or Tailscale device authentication), users complete authentication via client settings or hosted browser consent flows [third_party/sharepoint/README.md:11-35](), [third_party/tailscale/README.md:17-23]().
3. **Agent Utilization**: Once installed and authenticated, agents automatically load declared `mcpServers` configurations and associated skill guidance files (such as `third_party/tailscale/skills/tailscale-setup/SKILL.md`) to securely interact with external APIs [third_party/tailscale/skills/tailscale-setup/SKILL.md:1-54]().

Sources: [.cursor-plugin/marketplace.json:1-185](), [third_party/sharepoint/README.md:11-35](), [third_party/tailscale/README.md:17-23](), [third_party/tailscale/skills/tailscale-setup/SKILL.md:1-54]()

---

# Page: Productivity and Developer Tool Integrations

# Productivity and Developer Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/github/.cursor-plugin/plugin.json](third_party/github/.cursor-plugin/plugin.json)
- [third_party/github/CHANGELOG.md](third_party/github/CHANGELOG.md)
- [third_party/github/LICENSE](third_party/github/LICENSE)
- [third_party/github/README.md](third_party/github/README.md)
- [third_party/github/assets/logo.svg](third_party/github/assets/logo.svg)
- [third_party/github/mcp.json](third_party/github/mcp.json)
- [third_party/gmail/.cursor-plugin/plugin.json](third_party/gmail/.cursor-plugin/plugin.json)
- [third_party/google-calendar/.cursor-plugin/plugin.json](third_party/google-calendar/.cursor-plugin/plugin.json)
- [third_party/google-docs/.cursor-plugin/plugin.json](third_party/google-docs/.cursor-plugin/plugin.json)
- [third_party/google-docs/CHANGELOG.md](third_party/google-docs/CHANGELOG.md)
- [third_party/google-docs/skills/google-docs/SKILL.md](third_party/google-docs/skills/google-docs/SKILL.md)
- [third_party/google-drive/.cursor-plugin/plugin.json](third_party/google-drive/.cursor-plugin/plugin.json)
- [third_party/google-drive/CHANGELOG.md](third_party/google-drive/CHANGELOG.md)
- [third_party/google-drive/README.md](third_party/google-drive/README.md)
- [third_party/google-drive/mcp.json](third_party/google-drive/mcp.json)
- [third_party/google-drive/skills/google-drive/SKILL.md](third_party/google-drive/skills/google-drive/SKILL.md)
- [third_party/google-sheets/.cursor-plugin/plugin.json](third_party/google-sheets/.cursor-plugin/plugin.json)
- [third_party/google-sheets/CHANGELOG.md](third_party/google-sheets/CHANGELOG.md)
- [third_party/google-sheets/skills/google-sheets/SKILL.md](third_party/google-sheets/skills/google-sheets/SKILL.md)
- [third_party/google-slides/.cursor-plugin/plugin.json](third_party/google-slides/.cursor-plugin/plugin.json)
- [third_party/google-slides/CHANGELOG.md](third_party/google-slides/CHANGELOG.md)
- [third_party/google-slides/skills/google-slides/SKILL.md](third_party/google-slides/skills/google-slides/SKILL.md)
- [third_party/playwright/.cursor-plugin/plugin.json](third_party/playwright/.cursor-plugin/plugin.json)
- [third_party/playwright/CHANGELOG.md](third_party/playwright/CHANGELOG.md)
- [third_party/playwright/LICENSE](third_party/playwright/LICENSE)
- [third_party/playwright/README.md](third_party/playwright/README.md)

</details>



## Purpose and Scope

This page documents the third-party productivity and developer tool integrations within the Cursor plugin ecosystem (`cursor/plugins`), covering GitHub, Playwright, Gmail, Google Calendar, Google Drive, Google Docs, Google Sheets, and Google Slides. It details their installation procedures, configuration parameters, authentication scopes, Model Context Protocol (MCP) server definitions, bundled skill files, and agent capabilities.

Sources: [third_party/github/.cursor-plugin/plugin.json:1-45](), [third_party/google-drive/.cursor-plugin/plugin.json:1-33](), [third_party/google-docs/.cursor-plugin/plugin.json:1-36](), [third_party/google-sheets/.cursor-plugin/plugin.json:1-36](), [third_party/playwright/.cursor-plugin/plugin.json:1-35]()

---

## Architectural Overview

Third-party integrations bridge user intent expressed in natural language to external tools and APIs via the Model Context Protocol (MCP). Each integration declares its metadata, client version gating (`minClientVersions`), and server configuration in `plugin.json` and `mcp.json`.

### Integration Data Flow

**Figure 1: Natural Language to Code Entity Space Request Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserIntentOrPrompt"] --> B["AgentOrchestrator"]
    end

    subgraph "CursorPluginRuntime"
        B --> C["PluginJsonManifest"]
        C --> D["McpJsonServerConfig"]
    end

    subgraph "CodeEntitySpace"
        D --> E["GitHubRemoteMCP: api.githubcopilot.com/mcp/"]
        D --> F["PlaywrightLocalMCP: @playwright/mcp@latest"]
        D --> G["GoogleDriveMCP: api.cursor.com/rest-mcp/google-drive/mcp"]
        D --> H["GoogleDocsMCP: api.cursor.com/rest-mcp/google-docs/mcp"]
        D --> I["GoogleSheetsMCP: api.cursor.com/rest-mcp/google-sheets/mcp"]
        D --> J["GoogleSlidesMCP: api.cursor.com/rest-mcp/google-slides/mcp"]
        E --> K["GitHubRESTOrGraphQLAPI"]
        F --> L["PlaywrightBrowserAutomationEngine"]
        G --> M["GoogleDriveAPI"]
        H --> N["GoogleDocsAPI"]
        I --> O["GoogleSheetsAPI"]
        J --> P["GoogleSlidesAPI"]
    end
```
Sources: [third_party/github/.cursor-plugin/plugin.json:1-45](), [third_party/github/mcp.json:1-11](), [third_party/google-drive/.cursor-plugin/plugin.json:1-33](), [third_party/google-docs/.cursor-plugin/plugin.json:1-36](), [third_party/google-sheets/.cursor-plugin/plugin.json:1-36](), [third_party/playwright/.cursor-plugin/plugin.json:1-35]()

---

## Developer Tool Integrations

### GitHub Integration

The GitHub plugin connects agents to official GitHub services via a remote MCP server hosted by GitHub Copilot. It allows agents to inspect repositories, issues, pull requests, and CI workflows.

#### Configuration and Authentication
The plugin requires a Personal Access Token (PAT) defined in `plugin.json` [third_party/github/.cursor-plugin/plugin.json:33-43]() and injected into the HTTP headers in `mcp.json`.

*   **Variable Name:** `GITHUB_PERSONAL_ACCESS_TOKEN` [third_party/github/.cursor-plugin/plugin.json:36-40]()
*   **Authentication Type:** HTTP Bearer Token (`Authorization: Bearer ${GITHUB_PERSONAL_ACCESS_TOKEN}`)
*   **Recommended Scopes:** Fine-grained tokens with `contents`, `issues`, `pull requests`, `actions`, and `metadata` permissions.

#### Capabilities
*   **Repositories:** Search code, read file contents, and examine directory trees.
*   **Issues:** List, create, and update issue states and comments.
*   **Pull Requests:** List PRs, review code diffs, and manage PR lifecycle.
*   **Actions:** Inspect workflow runs and logs to diagnose CI/CD failures.

Sources: [third_party/github/.cursor-plugin/plugin.json:1-45](), [third_party/github/mcp.json:1-11]()

---

### Playwright Integration

The Playwright plugin utilizes a local `stdio` MCP server (`@playwright/mcp`) to enable browser automation directly from the Cursor agent.

#### Implementation Details
*   **Command:** `npx`
*   **Arguments:** `["-y", "@playwright/mcp@latest"]`
*   **System Requirements:** Node.js must be available on the system `PATH`. The `-y` flag bypasses interactive prompts during `npx` execution over `stdio`.
*   **Browser Binaries:** The initial execution downloads required browser binaries to the local cache.

#### Capabilities
*   **Navigation:** Access URLs, follow links, and handle redirects.
*   **Interaction:** Click elements, type input, and fill out forms.
*   **Inspection:** Capture accessibility trees and full-page screenshots for visual validation.
*   **Testing:** Run end-to-end user flows and verify UI state.

Sources: [third_party/playwright/.cursor-plugin/plugin.json:1-35]()

---

## Productivity Workspace Integrations

The Google Workspace plugins (`gmail`, `google-calendar`, `google-drive`, `google-docs`, `google-sheets`, `google-slides`) integrate with Google's remote MCP servers to assist agents with personal and team productivity data.

### 1. Gmail & Google Calendar
*   **Category:** `productivity`
*   **Min Client Version:** `cursor` >= `3.13.0` [third_party/gmail/.cursor-plugin/plugin.json:5-7]()
*   **Capabilities (Gmail):** Search email threads, read message bodies, create drafts, and manage inbox items.
*   **Capabilities (Google Calendar):** List calendars, query specific time slots, search events, and schedule meeting invites.

Sources: [third_party/gmail/.cursor-plugin/plugin.json:1-32](), [third_party/google-calendar/.cursor-plugin/plugin.json:1-30]()

---

### 2. Google Drive Integration & Skill

The Google Drive plugin connects agents to Google Drive through Cursor's remote MCP server (`https://api.cursor.com/rest-mcp/google-drive/mcp`) [third_party/google-drive/mcp.json:1-8](), [third_party/google-drive/.cursor-plugin/plugin.json:1-34]().

#### Configuration and Skills
*   **Min Client Version:** `cursor` >= `3.13.0` [third_party/google-drive/.cursor-plugin/plugin.json:5-7]()
*   **Auth:** OAuth 2.0 against Google (prompted upon plugin connection)
*   **Skill File:** Bundled at `third_party/google-drive/skills/google-drive/SKILL.md` [third_party/google-drive/.cursor-plugin/plugin.json:33]()

#### Skill Guidelines (`google-drive`)
*   **ID Resolution:** Every tool takes Drive file IDs. Agents must fetch IDs via `search`, `list_folder`, or `list_recent_files` rather than guessing or reusing stale IDs [third_party/google-drive/skills/google-drive/SKILL.md:8-15]().
*   **Folder Targeting:** `create_folder` and `create_file` accept `parent_folder_id`. When converting Markdown/CSV into Google Docs/Sheets, `create_file` handles direct conversion and placement in one call [third_party/google-drive/skills/google-drive/SKILL.md:17-48]().
*   **Comments & Deletion:** Agents manage file-level comments (`list_comments`, `add_comment`, `reply_to_comment`) and thread resolution (`action: "resolve"`), while `trash_file` handles recoverable deletion [third_party/google-drive/skills/google-drive/SKILL.md:72-91]().

Sources: [third_party/google-drive/.cursor-plugin/plugin.json:1-34](), [third_party/google-drive/mcp.json:1-8](), [third_party/google-drive/skills/google-drive/SKILL.md:1-97]()

---

### 3. Google Docs, Sheets, and Slides Integrations & Skills

These office document plugins support advanced authoring, formatting, coordinate management, and visual verification.

#### Google Docs
*   **Min Client Versions:** `cursor` >= `3.22.0`, `grokbot` >= `0.30.0`, `sand` >= `0.30.0` [third_party/google-docs/.cursor-plugin/plugin.json:5-9]()
*   **Capabilities:** Read, create, and edit rich-text documents via MCP endpoints [third_party/google-docs/.cursor-plugin/plugin.json:10]()
*   **Skill Guidelines (`google-docs`):** Address zero-based UTF-16 index ranges using `find_text` as a fresh range anchor, avoiding manual index math shifts [third_party/google-docs/skills/google-docs/SKILL.md:8-17]().

#### Google Sheets
*   **Min Client Versions:** `cursor` >= `3.22.0`, `grokbot` >= `0.30.0`, `sand` >= `0.30.0` [third_party/google-sheets/.cursor-plugin/plugin.json:5-9]()
*   **Skill File:** `third_party/google-sheets/skills/google-sheets/SKILL.md` [third_party/google-sheets/.cursor-plugin/plugin.json:35]()
*   **Coordinate Systems:** Distinguishes between **VALUE tools** (`read_range`, `write_range`, addressing `sheet title + A1 cells`) and **STRUCTURE/FORMAT tools** (`format_cells`, `add_chart`, addressing numeric `sheetId`) [third_party/google-sheets/skills/google-sheets/SKILL.md:8-17]().
*   **Sequencing:** Values first (with `parseInput: true`), then structure/formatting, and charts last [third_party/google-sheets/skills/google-sheets/SKILL.md:23-39]().

#### Google Slides
*   **Min Client Versions:** `cursor` >= `3.22.0`, `grokbot` >= `0.30.0`, `sand` >= `0.30.0` [third_party/google-slides/.cursor-plugin/plugin.json:5-9]()
*   **Skill File:** `third_party/google-slides/skills/google-slides/SKILL.md` [third_party/google-slides/skills/google-slides/SKILL.md:1-124]()
*   **Authoring & Layout:** Uses point-based positioning (`720x405` standard size), `compose_slide` tree structures for layout generation, and `get_slide_thumbnail` for visual verification [third_party/google-slides/skills/google-slides/SKILL.md:8-32]().

Sources: [third_party/google-docs/.cursor-plugin/plugin.json:1-36](), [third_party/google-docs/skills/google-docs/SKILL.md:1-119](), [third_party/google-sheets/.cursor-plugin/plugin.json:1-36](), [third_party/google-sheets/skills/google-sheets/SKILL.md:1-86](), [third_party/google-slides/.cursor-plugin/plugin.json:1-35](), [third_party/google-slides/skills/google-slides/SKILL.md:1-124]()

---

## Installation, Setup, and Execution Lifecycle

Third-party tool installation is managed through the Cursor client UI or chat commands, governed by the schema defined in `plugin.json` and `mcp.json`.

**Figure 2: Setup and Execution Lifecycle from Natural Language to Code Entity Execution**
```mermaid
sequenceDiagram
    participant NL as "NaturalLanguageSpace"
    participant C as "CursorClientRuntime"
    participant PJ as "PluginJsonManifest"
    participant MJ as "McpJsonServerConfig"
    participant S as "MCPServerTransport"

    NL->>C: "/add-plugin github" or UI Install
    C->>PJ: Read plugin metadata and minClientVersions
    alt Variables Defined (e.g. GITHUB_PERSONAL_ACCESS_TOKEN)
        C->>NL: Prompt user for secret
        NL->>C: Provide secret value
        C->>MJ: Inject environment variable into headers/args
    end
    C->>MJ: Load server configuration
    MJ->>S: Initialize transport (npx spawn or HTTPS Bearer)
    NL->>S: Tool execution request (e.g., search_code)
    S-->>NL: Return structured tool output
```
Sources: [third_party/github/.cursor-plugin/plugin.json:33-45](), [third_party/github/mcp.json:1-11]()

---

# Page: CRM, Sales, and Revenue Intelligence Integrations

# CRM, Sales, and Revenue Intelligence Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/clay/.cursor-plugin/plugin.json](third_party/clay/.cursor-plugin/plugin.json)
- [third_party/clay/CHANGELOG.md](third_party/clay/CHANGELOG.md)
- [third_party/clay/LICENSE](third_party/clay/LICENSE)
- [third_party/clay/README.md](third_party/clay/README.md)
- [third_party/clay/assets/logo.png](third_party/clay/assets/logo.png)
- [third_party/clay/mcp.json](third_party/clay/mcp.json)
- [third_party/gong/.cursor-plugin/plugin.json](third_party/gong/.cursor-plugin/plugin.json)
- [third_party/gong/CHANGELOG.md](third_party/gong/CHANGELOG.md)
- [third_party/gong/LICENSE](third_party/gong/LICENSE)
- [third_party/gong/README.md](third_party/gong/README.md)
- [third_party/gong/assets/logo.png](third_party/gong/assets/logo.png)
- [third_party/gong/mcp.json](third_party/gong/mcp.json)
- [third_party/highlevel/.cursor-plugin/plugin.json](third_party/highlevel/.cursor-plugin/plugin.json)
- [third_party/highlevel/CHANGELOG.md](third_party/highlevel/CHANGELOG.md)
- [third_party/highlevel/LICENSE](third_party/highlevel/LICENSE)
- [third_party/highlevel/README.md](third_party/highlevel/README.md)
- [third_party/highlevel/assets/logo.png](third_party/highlevel/assets/logo.png)
- [third_party/highlevel/mcp.json](third_party/highlevel/mcp.json)
- [third_party/hubspot/.cursor-plugin/plugin.json](third_party/hubspot/.cursor-plugin/plugin.json)
- [third_party/hubspot/CHANGELOG.md](third_party/hubspot/CHANGELOG.md)
- [third_party/hubspot/LICENSE](third_party/hubspot/LICENSE)
- [third_party/hubspot/README.md](third_party/hubspot/README.md)
- [third_party/hubspot/assets/logo.png](third_party/hubspot/assets/logo.png)
- [third_party/hubspot/mcp.json](third_party/hubspot/mcp.json)
- [third_party/salesforce/.cursor-plugin/plugin.json](third_party/salesforce/.cursor-plugin/plugin.json)
- [third_party/salesforce/CHANGELOG.md](third_party/salesforce/CHANGELOG.md)
- [third_party/salesforce/LICENSE](third_party/salesforce/LICENSE)
- [third_party/salesforce/README.md](third_party/salesforce/README.md)
- [third_party/salesforce/assets/logo.svg](third_party/salesforce/assets/logo.svg)
- [third_party/salesforce/mcp.json](third_party/salesforce/mcp.json)
- [third_party/zoho-books/.cursor-plugin/plugin.json](third_party/zoho-books/.cursor-plugin/plugin.json)
- [third_party/zoho-books/CHANGELOG.md](third_party/zoho-books/CHANGELOG.md)
- [third_party/zoho-books/LICENSE](third_party/zoho-books/LICENSE)
- [third_party/zoho-books/README.md](third_party/zoho-books/README.md)
- [third_party/zoho-books/assets/logo.png](third_party/zoho-books/assets/logo.png)
- [third_party/zoho-crm/.cursor-plugin/plugin.json](third_party/zoho-crm/.cursor-plugin/plugin.json)
- [third_party/zoho-crm/CHANGELOG.md](third_party/zoho-crm/CHANGELOG.md)
- [third_party/zoho-crm/LICENSE](third_party/zoho-crm/LICENSE)
- [third_party/zoho-crm/README.md](third_party/zoho-crm/README.md)

</details>



## Purpose and Scope

This leaf page provides full technical documentation for the third-party Model Context Protocol (MCP) integrations dedicated to Customer Relationship Management (CRM), sales prospecting, email verification, conversational support, and revenue intelligence within the Cursor plugin marketplace. These integrations enable Cursor agents to interact directly with external customer databases, execute SOQL and headless remote operations, enrich contacts, analyze deal transcripts, and automate outbound workflows.

---

## Salesforce Integration

The Salesforce integration provides a direct, secure connection to Salesforce organizations via the Salesforce Hosted MCP server [third_party/salesforce/CHANGELOG.md:8-8](). It allows agents to perform complex data operations, execute SOQL queries, and traverse standard or custom `SObjects` [third_party/salesforce/.cursor-plugin/plugin.json:19-21]().

### Configuration and Variable Injection

The plugin expects runtime variables defined in `plugin.json` to configure the remote endpoint and client application credentials:
*   `SALESFORCE_MCP_URL`: The server endpoint URL retrieved from Salesforce Setup [third_party/salesforce/.cursor-plugin/plugin.json:31-35](). 
*   `CLIENT_ID`: The Consumer Key of the External Client App registered in the Salesforce External Client App Manager [third_party/salesforce/.cursor-plugin/plugin.json:36-40]().

The `mcp.json` configuration routes these variables into the MCP HTTP client transport [third_party/salesforce/mcp.json:3-10]() with scopes pinned strictly to `mcp_api` and `refresh_token` [third_party/salesforce/mcp.json:8-8]().

**Salesforce Architecture and Data Flow**
```mermaid
graph TD
    subgraph "CursorClientSpace"
        A["AgentChatSession"] -- "ToolCallRequest" --> B["McpHttpClient"]
        B -- "VariableInjection" --> C["SALESFORCE_MCP_URL"]
    end

    subgraph "SalesforceCloudSpace"
        D["SalesforceHostedMcpServer"] -- "SOQL/SObjectAPI" --> E["SalesforceOrgDatabase"]
        F["ExternalClientApp"] -- "OAuth2.0Auth" --> D
    end

    B -- "HTTPS/StreamableHTTP" --> D
    C -.-> D
```

**Sources:** [third_party/salesforce/.cursor-plugin/plugin.json:1-48](), [third_party/salesforce/mcp.json:1-12](), [third_party/salesforce/CHANGELOG.md:1-10]()

---

## Salesforce Headless 360 (Beta) Integration

The Salesforce Headless 360 plugin connects agents to Salesforce's Headless 360 MCP server (Beta), part of Salesforce Hosted MCP [third_party/salesforce-headless-360/README.md:3-3](). It exposes a high-level programmatic interface over Salesforce operations.

### Tools and Capabilities

Headless 360 operates across four core tools backed by Salesforce operations:
*   `discover`: Finds Salesforce operations matching a natural language request [third_party/salesforce-headless-360/README.md:26-26]().
*   `describe`: Returns an operation's parameters, dependencies, and execution steps [third_party/salesforce-headless-360/README.md:27-27]().
*   `dispatch`: Executes mutating or configuration-changing operations [third_party/salesforce-headless-360/README.md:28-28]().
*   `dispatch_readonly`: Executes read-only operations guaranteed not to alter data or org settings [third_party/salesforce-headless-360/README.md:29-29]().

### Authentication and Configuration

The plugin requires `SALESFORCE_MCP_URL`, `CLIENT_ID`, and `CLIENT_SECRET` configured as plugin variables [third_party/salesforce-headless-360/.cursor-plugin/plugin.json:49-54](). Authentication uses OAuth with `mcp_api` and `refresh_token` scopes [third_party/salesforce-headless-360/mcp.json:8-10]().

**Sources:** [third_party/salesforce-headless-360/.cursor-plugin/plugin.json:1-56](), [third_party/salesforce-headless-360/mcp.json:1-13](), [third_party/salesforce-headless-360/README.md:1-47]()

---

## HubSpot Integration

The HubSpot plugin connects agents to HubSpot's official remote MCP server (`https://mcp.hubspot.com`) [third_party/hubspot/README.md:3-3]() to search and update CRM records, manage activities, and handle marketing email drafts [third_party/hubspot/README.md:5-5]().

### Authentication and Variable Injection

HubSpot supports optional `CLIENT_ID` and `CLIENT_SECRET` plugin variables [third_party/hubspot/.cursor-plugin/plugin.json:33-42](). Leaving them blank automatically utilizes Grok's managed HubSpot OAuth application where available [third_party/hubspot/CHANGELOG.md:5-7](). If unconfigured or using custom apps, administrators configure an MCP auth app with OAuth (PKCE) pointing to callback URLs such as `http://localhost:8787/callback` or `https://www.cursor.com/agents/mcp/oauth/callback` [third_party/hubspot/README.md:40-43]().

**Sources:** [third_party/hubspot/.cursor-plugin/plugin.json:1-47](), [third_party/hubspot/README.md:1-32](), [third_party/hubspot/CHANGELOG.md:1-13]()

---

## HighLevel Integration

The HighLevel (LeadConnector) plugin connects Cursor agents to HighLevel sub-accounts through HighLevel's official remote Model Context Protocol server [third_party/highlevel/README.md:3-3](). It requires a minimum client version of `cursor: "3.13.0"` [third_party/highlevel/.cursor-plugin/plugin.json:5-7]().

### MCP Endpoint and Tools

The plugin routes requests through HighLevel's specialized Cursor endpoint (`https://services.leadconnectorhq.com/mcp/cursor/v2`) [third_party/highlevel/mcp.json:3-5](), which exposes a unified tool set across over 550 operations [third_party/highlevel/README.md:41-41]():
*   `list_locations`: Enumerates available sub-accounts or returns the currently bound location [third_party/highlevel/README.md:36-36]().
*   `search_operations`: Discovers available CRM operations by intent [third_party/highlevel/README.md:37-37]().
*   `describe_operation`: Inspects inputs, payloads, and required scopes [third_party/highlevel/README.md:38-38]().
*   `execute_operation`: Executes operations subject to OAuth scopes and built-in safety confirmations [third_party/highlevel/README.md:39-39]().

### Authentication Pattern

Auth uses OAuth with Dynamic Client Registration and PKCE. Cursor registers itself and prompts the user to sign in to LeadConnector and select the target sub-account [third_party/highlevel/README.md:28-28]().

**Sources:** [third_party/highlevel/.cursor-plugin/plugin.json:1-39](), [third_party/highlevel/README.md:1-62](), [third_party/highlevel/mcp.json:1-8](), [third_party/highlevel/CHANGELOG.md:1-13]()

---

## Gong (Revenue Intelligence)

The Gong integration connects Cursor agents to revenue intelligence data, enabling deep analysis of sales calls, meetings, and deal pipelines.

### Implementation Details

*   **Server URL**: Hosted at `https://mcp.gong.io/mcp` [third_party/gong/mcp.json:4-4]().
*   **Authentication**: Configured via `CLIENT_ID` and `CLIENT_SECRET` [third_party/gong/mcp.json:6-8]() provisioned from Gong Admin settings.
*   **Agent Tools**: Focused on querying transcript summaries, uncovering deal risks, and generating account briefing notes [third_party/gong/.cursor-plugin/plugin.json:5-5]().

**Sources:** [third_party/gong/.cursor-plugin/plugin.json:28-48](), [third_party/gong/mcp.json:1-11]()

---

## Hunter (Email Finding and Verification)

The Hunter plugin connects agents to Hunter's hosted remote MCP server (`https://mcp.hunter.io/mcp`) [third_party/hunter/README.md:3-3]() to find and verify professional email addresses, discover companies by profile, and manage leads [third_party/hunter/README.md:5-5]().

### Authentication and Runtime Behavior

Hunter uses an API key authentication model [third_party/hunter/README.md:33-33]() where the user supplies a Hunter API key [third_party/hunter/.cursor-plugin/plugin.json:40-44](). The client injects this key into the HTTP request headers as an `X-API-Key` header [third_party/hunter/mcp.json:6-8]() rather than using OAuth [third_party/hunter/README.md:56-56]().

### Capabilities

*   **Discover**: Search companies by industry, technology, size, and location using natural language prompts [third_party/hunter/README.md:43-43]().
*   **Domain Search**: Enumerate people and email addresses associated with a company domain [third_party/hunter/README.md:44-44]().
*   **Email Finder**: Resolve professional email addresses from full names and domains [third_party/hunter/README.md:45-45]().
*   **Email Verifier**: Check deliverability status and confidence scores [third_party/hunter/README.md:46-46]().

**Sources:** [third_party/hunter/.cursor-plugin/plugin.json:1-51](), [third_party/hunter/mcp.json:1-11](), [third_party/hunter/README.md:1-72]()

---

## Clay Integration

Clay aggregates over 150 data providers to enable person and company enrichment, natural language GTM prospecting, and autonomous AI research via `Claygent` [third_party/clay/README.md:41-42]().

### Authentication Pattern

Unlike traditional API-key integrations, Clay implements **OAuth 2.1 with Dynamic Client Registration (DCR) and PKCE** [third_party/clay/README.md:28-28](). This delegates client registration and token exchange directly to the remote MCP runtime, requiring no manual credential generation by the end user [third_party/clay/CHANGELOG.md:8-8]().

**Sources:** [third_party/clay/.cursor-plugin/plugin.json:1-34](), [third_party/clay/README.md:1-59](), [third_party/clay/mcp.json:1-8]()

---

## Intercom, Outreach, Amplemarket, Attio, Zoho CRM, and Zoho Desk

These integrations cover customer relationship management, support ticketing, and sales execution automation:

*   **Intercom**: Provides conversational support operations, contact search, and direct Help Center article management [third_party/intercom/.cursor-plugin/plugin.json:8-25]().
*   **Outreach**: Connects sales execution workflows, sequence tracking, and Kaia meeting insights [third_party/outreach/.cursor-plugin/plugin.json:19-21]().
*   **Amplemarket**: Automates AI-driven prospecting, lead enrichment, and outbound multichannel sequences [third_party/amplemarket/.cursor-plugin/plugin.json:19-22]().
*   **Attio**: Delivers flexible, data-driven CRM record management and custom object operations via modern remote MCP endpoints.
*   **Zoho CRM & Zoho Desk**: Provide remote MCP connectivity to manage multi-channel sales pipelines, customer tickets, and support workflows.

**Sources:** [third_party/hubspot/.cursor-plugin/plugin.json:1-34](), [third_party/intercom/.cursor-plugin/plugin.json:1-34](), [third_party/outreach/.cursor-plugin/plugin.json:1-34](), [third_party/amplemarket/.cursor-plugin/plugin.json:1-34]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge natural language intents to concrete manifest files and MCP configurations.

**Natural-Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        I1["'Find new leads with Hunter'"]
        I2["'Summarize the last Gong call'"]
        I3["'Query high-value Salesforce deals'"]
        I4["'Enrich this contact in Clay'"]
    end

    subgraph "PluginManifestSpace"
        P1["hunter/plugin.json"]
        P2["gong/plugin.json"]
        P3["salesforce/plugin.json"]
        P4["clay/plugin.json"]
    end

    subgraph "McpConfigSpace"
        M1["hunter/mcp.json: mcpServers.hunter"]
        M2["gong/mcp.json: mcpServers.gong"]
        M3["salesforce/mcp.json: mcpServers.salesforce"]
        M4["clay/mcp.json: mcpServers.clay"]
    end

    I1 --> P1
    I2 --> P2
    I3 --> P3
    I4 --> P4

    P1 --> M1
    P2 --> M2
    P3 --> M3
    P4 --> M4
```

**Sources:** [third_party/hunter/mcp.json:2-3](), [third_party/gong/mcp.json:2-3](), [third_party/salesforce/mcp.json:2-3](), [third_party/clay/mcp.json:2-3]()

**Authentication and Variable Injection Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["'Connect to HubSpot or HighLevel subaccount'"]
    end

    subgraph "CodeEntitySpace"
        JSON["plugin.json: variables"]
        MCP["mcp.json: auth config"]
        CLIENT["McpHttpClient"]
    end

    NL --> JSON
    JSON --> MCP
    MCP --> CLIENT
```

**Sources:** [third_party/highlevel/mcp.json:1-8](), [third_party/hubspot/mcp.json:1-12]()

---

# Page: HR, Recruiting, Payroll, and Workforce Integrations

# HR, Recruiting, Payroll, and Workforce Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/greenhouse/.cursor-plugin/plugin.json](third_party/greenhouse/.cursor-plugin/plugin.json)
- [third_party/greenhouse/CHANGELOG.md](third_party/greenhouse/CHANGELOG.md)
- [third_party/greenhouse/LICENSE](third_party/greenhouse/LICENSE)
- [third_party/greenhouse/README.md](third_party/greenhouse/README.md)
- [third_party/greenhouse/assets/logo.png](third_party/greenhouse/assets/logo.png)
- [third_party/greenhouse/mcp.json](third_party/greenhouse/mcp.json)
- [third_party/gusto/assets/logo.png](third_party/gusto/assets/logo.png)
- [third_party/rippling/.cursor-plugin/plugin.json](third_party/rippling/.cursor-plugin/plugin.json)
- [third_party/rippling/CHANGELOG.md](third_party/rippling/CHANGELOG.md)
- [third_party/rippling/LICENSE](third_party/rippling/LICENSE)
- [third_party/rippling/README.md](third_party/rippling/README.md)
- [third_party/rippling/assets/logo.png](third_party/rippling/assets/logo.png)
- [third_party/rippling/mcp.json](third_party/rippling/mcp.json)
- [third_party/workable/.cursor-plugin/plugin.json](third_party/workable/.cursor-plugin/plugin.json)
- [third_party/workable/CHANGELOG.md](third_party/workable/CHANGELOG.md)
- [third_party/workable/LICENSE](third_party/workable/LICENSE)
- [third_party/workable/README.md](third_party/workable/README.md)
- [third_party/workable/assets/logo.png](third_party/workable/assets/logo.png)
- [third_party/workable/mcp.json](third_party/workable/mcp.json)
- [third_party/workday/.cursor-plugin/plugin.json](third_party/workday/.cursor-plugin/plugin.json)
- [third_party/workday/CHANGELOG.md](third_party/workday/CHANGELOG.md)
- [third_party/workday/LICENSE](third_party/workday/LICENSE)
- [third_party/workday/README.md](third_party/workday/README.md)
- [third_party/workday/assets/logo.png](third_party/workday/assets/logo.png)

</details>



This section documents the third-party Model Context Protocol (MCP) integrations for human resources, recruiting, payroll, and workforce management available in the Cursor marketplace: Ashby, Workable, Greenhouse, Workday, Upwork, Juicebox, Rippling, and Gusto [third_party/workable/.cursor-plugin/plugin.json:1-34](), [third_party/greenhouse/.cursor-plugin/plugin.json:1-34](), [third_party/workday/.cursor-plugin/plugin.json:1-36](), [third_party/rippling/.cursor-plugin/plugin.json:1-49](), [third_party/upwork/.cursor-plugin/plugin.json:1-34](), [third_party/ashby/.cursor-plugin/plugin.json:1-34](), [third_party/juicebox/.cursor-plugin/plugin.json:1-34](). These integrations allow Cursor agents to interact securely with Applicant Tracking Systems (ATS), Human Resource Information Systems (HRIS), workforce platforms, payroll engines, and freelance marketplaces through hosted remote MCP servers, dynamic worker isolates, or Cursor-credentialed server planes.

Sources: [third_party/workable/.cursor-plugin/plugin.json:1-34](), [third_party/greenhouse/.cursor-plugin/plugin.json:1-34](), [third_party/workday/.cursor-plugin/plugin.json:1-36](), [third_party/rippling/.cursor-plugin/plugin.json:1-49]()

---

## Integration Architecture Overview

Workforce and HR integrations typically utilize the remote HTTP MCP pattern, dynamic client-side configuration variables, or Cursor-hosted service execution [third_party/workable/README.md:3-3](), [third_party/workday/README.md:3-3](), [third_party/rippling/README.md:3-5](). Authentication is handled via OAuth 2.0 / 2.1 with PKCE, Dynamic Client Registration, or per-employee portal access policies [third_party/greenhouse/README.md:28-28](), [third_party/workable/README.md:28-28](), [third_party/rippling/README.md:17-30]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how user natural language prompts map through plugin manifests (`plugin.json` and `mcp.json`) to remote vendor APIs, dynamic code-mode runtimes, or hosted execution planes.

**HR & Recruiting MCP Routing and Authentication Flow**
```mermaid
graph TD
    User["UserPrompt(e.g., 'Look up person in Rippling')"]
    CursorOrch["CursorOrchestrator"]
    PluginJson["plugin.json(e.g., third_party/rippling/.cursor-plugin/plugin.json)"]
    MCPJson["mcp.json(e.g., third_party/rippling/mcp.json)"]
    VariableInjection["VariableInjection(RIPPLING_MCP_URL)"]
    OAuthFlow["OAuth2.0/PKCE & Session Auth"]
    RemoteMCP["RemoteMCPServer(HTTPS)"]
    VendorAPI["VendorAPI(Rippling/Workday/Greenhouse/Workable)"]

    User --> CursorOrch
    CursorOrch --> PluginJson
    PluginJson -- "references" --> MCPJson
    MCPJson -- "injects" --> VariableInjection
    VariableInjection -- "triggers" --> OAuthFlow
    OAuthFlow -- "BearerToken" --> RemoteMCP
    RemoteMCP -- "ToolCall(e.g., codemode.*)" --> VendorAPI
    VendorAPI -- "JSONResponse" --> RemoteMCP
    RemoteMCP -- "StructuredContext" --> CursorOrch
```
Sources: [third_party/rippling/mcp.json:1-8](), [third_party/rippling/.cursor-plugin/plugin.json:34-49](), [third_party/rippling/README.md:17-30]()

---

## Rippling (HRIS, Payroll, & Workforce)

The Rippling integration (`rippling`) connects agents to Rippling through Rippling's first-party Model Context Protocol server [third_party/rippling/README.md:1-3]() and exposes people, time off, payroll, and company policy lookup tools [third_party/rippling/.cursor-plugin/plugin.json:1-49]().

### Authentication & Remote MCP Configuration
Rippling does not publish a single shared server URL [third_party/rippling/README.md:17-17](). Each employee copies a Remote MCP server URL from **My IT → MCP connectors** in their Rippling dashboard [third_party/rippling/README.md:17-17](). This URL is passed to the plugin via the required `RIPPLING_MCP_URL` variable defined in `third_party/rippling/.cursor-plugin/plugin.json:34-47` and `third_party/rippling/mcp.json:1-8]`:

```json
{
  "mcpServers": {
    "rippling": {
      "type": "http",
      "url": "${RIPPLING_MCP_URL}"
    }
  }
}
```

Authentication is performed via OAuth as the signed-in employee [third_party/rippling/README.md:30-30](). There are no static API tokens, client IDs, or client secrets to configure [third_party/rippling/README.md:30-30]().

### Agent Capabilities & Execution Model
The Rippling MCP server exposes a high-level code tool [third_party/rippling/README.md:42-42](). The model writes a JavaScript program against typed `codemode.*` functions authorized for the connected user [third_party/rippling/README.md:42-42](). The program executes inside a fresh Cloudflare Dynamic Worker isolate with no network egress, ensuring credentials remain secure [third_party/rippling/README.md:42-42]().

| Area | What the Connected User Can Do |
| :--- | :--- |
| **People and Org** | Look up yourself, other employees, direct reports, department size, and search people [third_party/rippling/README.md:46-46](). |
| **Time Off** | Look up absences, balances, leave types, and file time-off requests [third_party/rippling/README.md:47-47](). |
| **Hiring** | Create draft hires [third_party/rippling/README.md:48-48](). |
| **Policy & Products** | Query Rippling AI for read-only prose regarding company policies and products [third_party/rippling/README.md:49-49](). |
| **Custom Objects** | Create, read, update, and delete custom-object records permitted by the user's access policy [third_party/rippling/README.md:50-50](). |

Sources: [third_party/rippling/README.md:1-69](), [third_party/rippling/.cursor-plugin/plugin.json:1-49](), [third_party/rippling/mcp.json:1-8]()

---

## Workday (HRIS, Payroll, & Workforce)

The Workday integration (`workday`) connects agents to Workday via a Model Context Protocol server that **Cursor hosts and credentials** [third_party/workday/README.md:3-3]().

### Architecture & Hosted Placement
Unlike integrations that ship a local `mcp.json` pointing to an external endpoint, the Workday plugin ships **no `mcp.json` file** [third_party/workday/README.md:17-17](). Installing the plugin acts purely as an opt-in toggle that makes Cursor's managed server available within the IDE [third_party/workday/CHANGELOG.md:7-9](). 

Team admins must register an API client inside their Workday tenant using authorization code grant and the redirection URI `https://www.cursor.com/agents/mcp/oauth/callback` [third_party/workday/README.md:29-33](). Admins must supply six required fields in Cursor settings:
- `CLIENT_ID` [third_party/workday/README.md:43-43]()
- `CLIENT_SECRET` (stored encrypted) [third_party/workday/README.md:44-44]()
- `TENANT` [third_party/workday/README.md:45-45]()
- `AUTHORIZATION_BASE_URL` [third_party/workday/README.md:46-46]()
- `TOKEN_ENDPOINT` [third_party/workday/README.md:47-47]()
- `REST_API_BASE_URL` [third_party/workday/README.md:48-48]()

### Agent Capabilities
| Category | Capabilities |
| :--- | :--- |
| **Workers** | Worker and employee profiles, compensation, and benefits [third_party/workday/README.md:60-60](). |
| **Organizations** | Organizations, supervisory organizations, and their members [third_party/workday/README.md:61-61](). |
| **Time off** | Absence balances, time-off entries, and leaves of absence [third_party/workday/README.md:62-62](). |
| **Time tracking** | Time clock events and worker time totals [third_party/workday/README.md:63-63](). |
| **Payroll** | Pay groups, pay components, pay slips, and payroll inputs [third_party/workday/README.md:64-64](). |
| **Recruiting** | Job postings, prospects, and interviews [third_party/workday/README.md:65-65](). |
| **Reporting** | WQL data sources and queries, and custom object definitions [third_party/workday/README.md:66-66](). |

Sources: [third_party/workday/README.md:1-87](), [third_party/workday/.cursor-plugin/plugin.json:1-36](), [third_party/workday/CHANGELOG.md:1-17]()

---

## Greenhouse (Recruiting & ATS)

The Greenhouse integration (`greenhouse`) connects agents to Greenhouse Recruiting through Greenhouse's official remote Model Context Protocol server at `https://mcp.us.greenhouse.io/mcp` [third_party/greenhouse/README.md:3-22](), [third_party/greenhouse/.cursor-plugin/plugin.json:1-34]().

### Authentication & Scopes
Authentication operates via **OAuth 2.0 with PKCE and dynamic client registration** [third_party/greenhouse/README.md:28-28](). The server requests the `greenhouse:mcp_client` scope [third_party/greenhouse/README.md:28-28](). 

### Configuration Requirements
A Greenhouse **Site Admin** must enable MCP scopes under **Configure → Dev Center → MCP Access** [third_party/greenhouse/README.md:32-32](). Redirect URLs must be registered in the **Clients** tab for Grok Bot (`https://www.cursor.com/agents/mcp/oauth/callback`) and Cursor IDE (`cursor://anysphere.cursor-mcp/oauth/callback`) [third_party/greenhouse/README.md:34-38]().

### Agent Capabilities
*   **Candidates & Applications:** Search candidates, view candidate profiles, job history, and application details [third_party/greenhouse/README.md:5-5]().
*   **Scorecards & Interviews:** Review interview stage feedback and scorecards [third_party/greenhouse/README.md:5-5]().
*   **Recruiting Actions:** Execute administrative or recruitment actions where permitted by user permissions (Greenhouse blocks delete endpoints and prompts confirmation for high-impact mutations like rejection or hiring) [third_party/greenhouse/README.md:5-5](), [third_party/greenhouse/README.md:43-43]().

Sources: [third_party/greenhouse/README.md:1-56](), [third_party/greenhouse/.cursor-plugin/plugin.json:1-34](), [third_party/greenhouse/mcp.json:1-8]()

---

## Workable (ATS & HRIS)

The Workable integration (`workable`) provides a comprehensive interface for both recruiting (ATS) and employee management (HRIS) [third_party/workable/.cursor-plugin/plugin.json:2-8](). It uses an HTTP-based MCP server located at `https://mcp.workable.com/mcp` [third_party/workable/README.md:22-22]().

### Authentication & Permissions
Workable uses **OAuth 2.0 with Dynamic Client Registration** [third_party/workable/README.md:28-28](). Cursor registers itself automatically, and access is restricted strictly to the signed-in user's role permissions [third_party/workable/README.md:32-32](). Workable supports fixed redirect callbacks for Desktop (`http://localhost:8787/callback`) and Cloud Agents (`https://www.cursor.com/agents/mcp/oauth/callback`) [third_party/workable/README.md:38-39]().

### Agent Capabilities
| Category | Capabilities |
| :--- | :--- |
| **Jobs & Requisitions** | Create and manage jobs, job posts, requisitions, and pipeline stages [third_party/workable/README.md:47-47](). |
| **Candidates** | Search, create, comment on, rate, and move candidates through stages [third_party/workable/README.md:48-48](). |
| **Offers & Members** | Manage offers, team members, and account configuration [third_party/workable/README.md:49-49](). |
| **Employees** | Employee records, departments, legal entities, and work schedules [third_party/workable/README.md:50-50](). |
| **Time Off & Tracking** | Time-off requests and balances, plus time tracking entries [third_party/workable/README.md:51-51](). |
| **Performance** | Performance reviews and review cycles [third_party/workable/README.md:52-52](). |

**Technical Note:** Every tool except `get_accounts` requires an `account` (subdomain) parameter. Agents must first call `get_accounts` as a read-only smoke test to retrieve the subdomain [third_party/workable/README.md:41-41]().

Sources: [third_party/workable/README.md:1-72](), [third_party/workable/mcp.json:1-8](), [third_party/workable/.cursor-plugin/plugin.json:1-34]()

---

## Upwork, Ashby, Juicebox, and Gusto

- **Upwork (`upwork`):** Connects agents to the Upwork freelance marketplace via `https://mcp.upwork.com/mcp` using OAuth 2.1 with Dynamic Client Registration [third_party/upwork/.cursor-plugin/plugin.json:1-34](). Supports talent searching, shortlisting, job post creation, and proposal drafting [third_party/upwork/.cursor-plugin/plugin.json:1-34]().
- **Ashby (`ashby`):** Connects agents to Ashby's ATS for candidate pipelines, stage tracking, and interview scorecard preparation [third_party/ashby/.cursor-plugin/plugin.json:1-34]().
- **Juicebox (`juicebox`):** Provides recruiting analytics, sourcing efficiency metrics, funnel tracking, and candidate shortlist management [third_party/juicebox/.cursor-plugin/plugin.json:1-34]().
- **Gusto (`gusto`):** Integrates payroll, benefits, and HRIS capabilities into Cursor agent workflows through secure remote MCP endpoints.

Sources: [third_party/upwork/.cursor-plugin/plugin.json:1-34](), [third_party/ashby/.cursor-plugin/plugin.json:1-34](), [third_party/juicebox/.cursor-plugin/plugin.json:1-34]()

---

## Technical Reference: Code Entities & Mapping

**Plugin Mapping to MCP Endpoints**

| Plugin | Code Identifier (`name`) | Remote URL / Server Type | Auth Pattern |
| :--- | :--- | :--- | :--- |
| **Rippling** | `rippling` | `${RIPPLING_MCP_URL}` [third_party/rippling/mcp.json:5-5]() | Employee OAuth Portal [third_party/rippling/README.md:30-30]() |
| **Workable** | `workable` | `https://mcp.workable.com/mcp` [third_party/workable/README.md:22-22]() | OAuth 2.0 + Dynamic Registration [third_party/workable/README.md:28-28]() |
| **Greenhouse** | `greenhouse` | `https://mcp.us.greenhouse.io/mcp` [third_party/greenhouse/README.md:22-22]() | OAuth 2.0 + PKCE [third_party/greenhouse/README.md:28-28]() |
| **Workday** | `workday` | *Hosted Cursor-side server* [third_party/workday/README.md:17-19]() | Cursor-managed tenant OAuth [third_party/workday/README.md:25-27]() |
| **Upwork** | `upwork` | `https://mcp.upwork.com/mcp` | OAuth 2.1 + Dynamic Registration |
| **Ashby** | `ashby` | Remote HTTP MCP | Remote HTTP Auth |
| **Juicebox** | `juicebox` | Remote HTTP MCP | Remote HTTP Auth |
| **Gusto** | `gusto` | Remote HTTP MCP | OAuth / Session Auth |

**HR Integration Class Structure Diagram**
```mermaid
classDiagram
    class PluginManifest {
        +String name
        +String version
        +Object minClientVersions
        +String mcpServers
        +Object variables
    }
    class MCPServerConfig {
        +String type
        +String url
    }
    class HostedServerConfig {
        +Boolean cursorHosted "true"
    }
    class RipplingPlugin {
        +String name "rippling"
        +Object variables "RIPPLING_MCP_URL"
    }
    class WorkablePlugin {
        +String name "workable"
    }
    class GreenhousePlugin {
        +String name "greenhouse"
    }
    class WorkdayPlugin {
        +String name "workday"
    }

    PluginManifest --> MCPServerConfig : "points to mcp.json"
    MCPServerConfig <|-- RipplingPlugin
    MCPServerConfig <|-- WorkablePlugin
    MCPServerConfig <|-- GreenhousePlugin
    PluginManifest <|-- WorkdayPlugin : "no mcpServers field (cursor-hosted)"
```
Sources: [third_party/rippling/.cursor-plugin/plugin.json:1-49](), [third_party/workable/.cursor-plugin/plugin.json:1-34](), [third_party/greenhouse/.cursor-plugin/plugin.json:1-34](), [third_party/workday/.cursor-plugin/plugin.json:1-36](), [third_party/workday/README.md:17-19]()

---

# Page: Finance, Travel, and Legal Integrations

# Finance, Travel, and Legal Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/business-central/.cursor-plugin/plugin.json](third_party/business-central/.cursor-plugin/plugin.json)
- [third_party/business-central/CHANGELOG.md](third_party/business-central/CHANGELOG.md)
- [third_party/business-central/LICENSE](third_party/business-central/LICENSE)
- [third_party/business-central/README.md](third_party/business-central/README.md)
- [third_party/business-central/assets/logo.png](third_party/business-central/assets/logo.png)
- [third_party/docusign/.cursor-plugin/plugin.json](third_party/docusign/.cursor-plugin/plugin.json)
- [third_party/docusign/CHANGELOG.md](third_party/docusign/CHANGELOG.md)
- [third_party/docusign/LICENSE](third_party/docusign/LICENSE)
- [third_party/docusign/README.md](third_party/docusign/README.md)
- [third_party/docusign/assets/logo.png](third_party/docusign/assets/logo.png)
- [third_party/docusign/mcp.json](third_party/docusign/mcp.json)
- [third_party/finance/.cursor-plugin/plugin.json](third_party/finance/.cursor-plugin/plugin.json)
- [third_party/finance/CHANGELOG.md](third_party/finance/CHANGELOG.md)
- [third_party/finance/README.md](third_party/finance/README.md)
- [third_party/finance/assets/logo.svg](third_party/finance/assets/logo.svg)
- [third_party/finance/mcp.json](third_party/finance/mcp.json)
- [third_party/navan/.cursor-plugin/plugin.json](third_party/navan/.cursor-plugin/plugin.json)
- [third_party/navan/CHANGELOG.md](third_party/navan/CHANGELOG.md)
- [third_party/navan/LICENSE](third_party/navan/LICENSE)
- [third_party/navan/README.md](third_party/navan/README.md)
- [third_party/navan/assets/logo.png](third_party/navan/assets/logo.png)
- [third_party/navan/mcp.json](third_party/navan/mcp.json)
- [third_party/onepay/.cursor-plugin/plugin.json](third_party/onepay/.cursor-plugin/plugin.json)
- [third_party/onepay/CHANGELOG.md](third_party/onepay/CHANGELOG.md)
- [third_party/onepay/LICENSE](third_party/onepay/LICENSE)
- [third_party/onepay/README.md](third_party/onepay/README.md)
- [third_party/onepay/assets/logo.svg](third_party/onepay/assets/logo.svg)
- [third_party/onepay/mcp.json](third_party/onepay/mcp.json)
- [third_party/onepay/rules/onepay.mdc](third_party/onepay/rules/onepay.mdc)
- [third_party/quickbooks-online/.cursor-plugin/plugin.json](third_party/quickbooks-online/.cursor-plugin/plugin.json)
- [third_party/quickbooks-online/CHANGELOG.md](third_party/quickbooks-online/CHANGELOG.md)
- [third_party/quickbooks-online/README.md](third_party/quickbooks-online/README.md)
- [third_party/quickbooks-online/mcp.json](third_party/quickbooks-online/mcp.json)
- [third_party/sharepoint/.cursor-plugin/plugin.json](third_party/sharepoint/.cursor-plugin/plugin.json)
- [third_party/sharepoint/CHANGELOG.md](third_party/sharepoint/CHANGELOG.md)
- [third_party/sharepoint/LICENSE](third_party/sharepoint/LICENSE)
- [third_party/sharepoint/README.md](third_party/sharepoint/README.md)
- [third_party/sharepoint/assets/logo.svg](third_party/sharepoint/assets/logo.svg)
- [third_party/sharepoint/mcp.json](third_party/sharepoint/mcp.json)
- [third_party/stable/.cursor-plugin/plugin.json](third_party/stable/.cursor-plugin/plugin.json)
- [third_party/stable/CHANGELOG.md](third_party/stable/CHANGELOG.md)
- [third_party/stable/LICENSE](third_party/stable/LICENSE)
- [third_party/stable/README.md](third_party/stable/README.md)
- [third_party/stable/assets/logo.png](third_party/stable/assets/logo.png)
- [third_party/stable/mcp.json](third_party/stable/mcp.json)

</details>



This page documents the third-party integrations for corporate finance, accounting, travel management, and legal agreement workflows. These plugins leverage the Model Context Protocol (MCP) to provide agents with secure access to expenses, banking, accounting, eSignature services, and consumer/corporate financial records.

## Overview of Integrations

The integrations in this category use several distinct architectural patterns depending on the provider and hosting model:
1. **Remote HTTP MCP**: Hosted endpoints (e.g., Navan, Docusign, Brex, Mercury, QuickBooks Online) where Cursor or the agent runtime connects to a third-party or vendor-managed remote HTTP server.
2. **Local Stdio MCP**: Local execution of official packages (e.g., Xero) using `npx` to interface with the service via machine-to-machine credentials.
3. **Cursor-Hosted Backend MCP**: Serverless or platform-managed endpoints (e.g., Microsoft Dynamics 365 Business Central) where the client ships no local `mcp.json` and authentication is fully managed by Cursor `[third_party/business-central/README.md:15-21]`.
4. **Grok-Gateway Hosted MCP**: Specialized connectors (e.g., Grok Finance) gated exclusively to Grokbot and Sand client runtimes with backend-attached credentials `[third_party/finance/.cursor-plugin/plugin.json:5-9]`, `[third_party/finance/README.md:17-25]`.

### Entity Mapping: Natural Language to Code

The following diagram maps high-level functional domains to their concrete manifest paths and server configurations.

Title: "Finance and Legal Plugin Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Travel & Expenses"]
        B["Legal & Agreements"]
        C["Banking & Cards"]
        D["Accounting & ERP"]
        E["Grok Consumer Finance"]
    end

    subgraph "Code Entity Space"
        direction LR
        subgraph "navan_plugin"
            A1["third_party/navan/.cursor-plugin/plugin.json"]
            A2["third_party/navan/mcp.json"]
        end
        subgraph "docusign_plugin"
            B1["third_party/docusign/.cursor-plugin/plugin.json"]
            B2["third_party/docusign/mcp.json"]
        end
        subgraph "banking_plugins"
            C1["third_party/mercury/mcp.json"]
            C2["third_party/brex/mcp.json"]
            C3["third_party/quickbooks-online/mcp.json"]
        end
        subgraph "accounting_plugins"
            D1["third_party/xero/.cursor-plugin/plugin.json"]
            D2["third_party/business-central/.cursor-plugin/plugin.json"]
        end
        subgraph "grok_finance_plugin"
            E1["third_party/finance/.cursor-plugin/plugin.json"]
            E2["third_party/finance/mcp.json"]
        end
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    E --> E1
```
Sources: `[third_party/navan/.cursor-plugin/plugin.json:1-34]`, `[third_party/docusign/.cursor-plugin/plugin.json:1-49]`, `[third_party/xero/.cursor-plugin/plugin.json:1-53]`, `[third_party/quickbooks-online/.cursor-plugin/plugin.json:1-37]`, `[third_party/business-central/.cursor-plugin/plugin.json:1-33]`, `[third_party/finance/.cursor-plugin/plugin.json:1-37]`

---

## Navan (Travel and Expense)

The Navan plugin provides access to corporate travel bookings and expense management. It is implemented as a remote HTTP MCP server.

* **Endpoint**: `https://mcp.navan.com/mcp` `[third_party/navan/mcp.json:1-8]()`
* **Capabilities**: Agents can query expenses, travel bookings, corporate policies, and card details.
* **Authentication**: Managed via Navan's hosted MCP interface `[third_party/navan/README.md:1-10]()`.

Sources: `[third_party/navan/.cursor-plugin/plugin.json:1-34]`, `[third_party/navan/mcp.json:1-8]`, `[third_party/navan/README.md:1-10]`

---

## Docusign (Legal and Agreements)

The Docusign integration enables agents to manage the lifecycle of legal documents and agreement workflows.

### Authentication Flow
Docusign requires a **Confidential Authorization Code Grant**. Users must provide a `CLIENT_ID` and `CLIENT_SECRET` in the plugin configuration, which are injected into the MCP server's auth object `[third_party/docusign/.cursor-plugin/plugin.json:29-47]`, `[third_party/docusign/mcp.json:1-12]()`.

Title: "Docusign Auth and Data Flow"
```mermaid
sequenceDiagram
    participant C as CursorClient
    participant M as DocusignMCPRemote
    participant D as DocusignAPI

    C->>C: "Load CLIENT_ID/SECRET from Variables"
    C->>M: "HTTP POST /mcp (Auth Headers)"
    M->>D: "Exchange Auth Code for Token"
    D-->>M: "Access Token"
    M-->>C: "Tool Definitions (Envelopes, Maestro)"
    C->>M: "Call Tool: list_envelopes"
    M->>D: "GET /v2.1/accounts/.../envelopes"
    D-->>C: "Agreement Data"
```
Sources: `[third_party/docusign/.cursor-plugin/plugin.json:29-47]`, `[third_party/docusign/mcp.json:1-12]`, `[third_party/docusign/README.md:32-64]`

### Key Components
* **Environments**: Supports both Production (`https://mcp.docusign.com/mcp`) and Demo (`https://mcp-d.docusign.com/mcp`) endpoints.
* **Tools**: Access to eSignature envelopes, templates, Maestro workflows, and Navigator agreement data.

Sources: `[third_party/docusign/.cursor-plugin/plugin.json:29-47]`, `[third_party/docusign/mcp.json:1-12]`, `[third_party/docusign/README.md:32-64]`

---

## Brex and Mercury (Banking and Spend)

These plugins focus on real-time financial data, cash flow management, and corporate card administration.

| Plugin | Type | Capabilities | Auth Pattern |
| :--- | :--- | :--- | :--- |
| **Brex** | Remote HTTP | Expenses, receipts, bills, cards, and travel | OAuth Dynamic Client Registration |
| **Mercury** | Remote HTTP | Account balances, transactions, statements, and cards | OAuth |

Sources: `[third_party/brex/.cursor-plugin/plugin.json:1-25]`, `[third_party/mercury/.cursor-plugin/plugin.json:1-25]`

---

## Xero (Accounting and Payroll)

Unlike remote HTTP plugins, Xero uses a local `stdio` MCP server execution model.

### Implementation Details
The plugin executes the official `@xeroapi/xero-mcp-server` package via `npx` `[third_party/xero/mcp.json:5-9]()`. It requires a Custom Connection (machine-to-machine OAuth 2.0) setup at the developer portal `[third_party/xero/README.md:36-40]()`.

### Capabilities Matrix
| Category | Code-Accessible Entities |
| :--- | :--- |
| **Sales/Purchases** | Invoices, quotes, credit notes, payments |
| **Banking** | Bank transactions, manual journals |
| **Reports** | P&L, Balance Sheet, Trial Balance |
| **Payroll** | Employees, timesheets (NZ/UK only) |

### Configuration
Users must provide `XERO_CLIENT_ID` and `XERO_CLIENT_SECRET`, which are passed as environment variables to the local `npx` process `[third_party/xero/mcp.json:10-14]()`.

Sources: `[third_party/xero/.cursor-plugin/plugin.json:33-51]`, `[third_party/xero/mcp.json:1-16]`, `[third_party/xero/README.md:36-58]`

---

## QuickBooks Online (Accounting)

The QuickBooks Online plugin connects agents to Intuit's cloud accounting API through Intuit's remote Model Context Protocol server `[third_party/quickbooks-online/README.md:1-3]()`.

### Architecture & Auth
* **Remote MCP Server (`mcp.json`)**: As of version 1.1.0, QuickBooks Online declares an explicit `mcp.json` pointing to Intuit's hosted HTTP MCP server at `https://mcp-e2e.quickbooks.intuit.com/mcp` `[third_party/quickbooks-online/CHANGELOG.md:9-13]`, `[third_party/quickbooks-online/mcp.json:1-8]()`.
* **Cursor-Managed OAuth**: Cursor owns the Intuit OAuth client application. Users authenticate directly via Cursor Settings without needing an Intuit developer app `[third_party/quickbooks-online/README.md:25-32]()`.
* **Company File Scoping**: Authorization is handled per company file. Users connect once per company file they wish to expose to agents `[third_party/quickbooks-online/README.md:33-35]()`.

### Capabilities
Agents can interact with accounts, contacts (customers, vendors, employees), sales (invoices, credit memos, payment links), purchases (bills, expenses, purchase orders), banking entries, and financial reports (Profit & Loss, Balance Sheet, cash flow) `[third_party/quickbooks-online/.cursor-plugin/plugin.json:8-8]`, `[third_party/quickbooks-online/README.md:36-47]()`.

Sources: `[third_party/quickbooks-online/.cursor-plugin/plugin.json:1-37]`, `[third_party/quickbooks-online/mcp.json:1-8]`, `[third_party/quickbooks-online/CHANGELOG.md:1-20]`, `[third_party/quickbooks-online/README.md:1-60]`

---

## Microsoft Dynamics 365 Business Central (ERP & Accounting)

The Business Central plugin connects agents to Microsoft's cloud ERP platform through a Model Context Protocol server hosted and credentialed entirely by Cursor `[third_party/business-central/README.md:1-4]()`.

### Architecture & Auth
* **Serverless Cursor Hosting**: This plugin ships no local `mcp.json`. Cursor hosts the server infrastructure; installing the plugin acts as an opt-in toggle `[third_party/business-central/README.md:15-21]()`.
* **Entra ID OAuth**: Sign-in uses OAuth 2.0 against Microsoft (Entra ID) supporting work or school accounts only (personal Microsoft accounts are rejected). Tenant administrator consent may be required depending on tenant settings `[third_party/business-central/README.md:23-28]()`.

### Capabilities
Agents can list companies, read/create/update customers, vendors, items, sales orders, sales invoices, purchase invoices, and inspect general ledger entries and the chart of accounts `[third_party/business-central/README.md:29-39]()`.

Sources: `[third_party/business-central/.cursor-plugin/plugin.json:1-33]`, `[third_party/business-central/README.md:1-55]`, `[third_party/business-central/CHANGELOG.md:1-11]`

---

## Zoho Books, Square, OnePay, Stable (Finance and Billing)

Additional financial and billing integrations provide specialized accounting and payment processing capabilities:
* **Zoho Books**: Integrates with Zoho's financial suite for invoices, estimates, and banking.
* **Square**: Connects agents to merchant payment processing, catalog management, and transaction history.
* **OnePay**: Enables secure payment collection and ledger reconciliation.
* **Stable**: Connects to digital mailroom and virtual business address financial operations.

Sources: `[third_party/onepay/.cursor-plugin/plugin.json:1-25]`, `[third_party/stable/.cursor-plugin/plugin.json:1-25]`

---

## Grok Finance Connector (Finance Plugin)

The `finance` plugin mirrors the Grok Finance connector, enabling agents to query consumer bank, card, and investment accounts linked through Plaid `[third_party/finance/.cursor-plugin/plugin.json:1-37]`, `[third_party/finance/README.md:1-5]()`.

### Client Gating and Placement
* **Client Version Constraints**: Restricted to Grok Bot `0.49.0` or newer and Sand `0.49.0` or newer. Explicitly disallowed (`never`) in standard Cursor clients `[third_party/finance/.cursor-plugin/plugin.json:5-9]()`.
* **Remote Gateway Endpoint**: Points to the streamable-HTTP transport at `https://connectors-gateway.grok.com/gateway/v1/finance/mcp` `[third_party/finance/CHANGELOG.md:14-16]`, `[third_party/finance/README.md:15-20]()`.

### Backend-Handled Authentication
Authentication relies entirely on the caller's linked Grok account attached dynamically by the backend gateway. There is no interactive sign-in prompt within the client UI `[third_party/finance/CHANGELOG.md:16-17]`, `[third_party/finance/README.md:21-25]()`.

Sources: `[third_party/finance/.cursor-plugin/plugin.json:1-37]`, `[third_party/finance/README.md:1-41]`, `[third_party/finance/CHANGELOG.md:1-25]`

---

# Page: Marketing, Email, Forms, and Advertising Integrations

# Marketing, Email, Forms, and Advertising Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/beehiiv/.cursor-plugin/plugin.json](third_party/beehiiv/.cursor-plugin/plugin.json)
- [third_party/beehiiv/CHANGELOG.md](third_party/beehiiv/CHANGELOG.md)
- [third_party/beehiiv/mcp.json](third_party/beehiiv/mcp.json)
- [third_party/brevo/.cursor-plugin/plugin.json](third_party/brevo/.cursor-plugin/plugin.json)
- [third_party/brevo/CHANGELOG.md](third_party/brevo/CHANGELOG.md)
- [third_party/brevo/LICENSE](third_party/brevo/LICENSE)
- [third_party/brevo/README.md](third_party/brevo/README.md)
- [third_party/brevo/assets/logo.png](third_party/brevo/assets/logo.png)
- [third_party/brevo/mcp.json](third_party/brevo/mcp.json)
- [third_party/buffer/.cursor-plugin/plugin.json](third_party/buffer/.cursor-plugin/plugin.json)
- [third_party/buffer/CHANGELOG.md](third_party/buffer/CHANGELOG.md)
- [third_party/buffer/mcp.json](third_party/buffer/mcp.json)
- [third_party/craft/.cursor-plugin/plugin.json](third_party/craft/.cursor-plugin/plugin.json)
- [third_party/craft/CHANGELOG.md](third_party/craft/CHANGELOG.md)
- [third_party/craft/LICENSE](third_party/craft/LICENSE)
- [third_party/craft/README.md](third_party/craft/README.md)
- [third_party/craft/assets/logo.png](third_party/craft/assets/logo.png)
- [third_party/craft/mcp.json](third_party/craft/mcp.json)
- [third_party/google-ads/.cursor-plugin/plugin.json](third_party/google-ads/.cursor-plugin/plugin.json)
- [third_party/google-ads/CHANGELOG.md](third_party/google-ads/CHANGELOG.md)
- [third_party/google-ads/LICENSE](third_party/google-ads/LICENSE)
- [third_party/google-ads/README.md](third_party/google-ads/README.md)
- [third_party/google-ads/assets/logo.svg](third_party/google-ads/assets/logo.svg)
- [third_party/google-ads/mcp.json](third_party/google-ads/mcp.json)
- [third_party/meta-ads/.cursor-plugin/plugin.json](third_party/meta-ads/.cursor-plugin/plugin.json)
- [third_party/meta-ads/CHANGELOG.md](third_party/meta-ads/CHANGELOG.md)
- [third_party/meta-ads/LICENSE](third_party/meta-ads/LICENSE)
- [third_party/meta-ads/README.md](third_party/meta-ads/README.md)
- [third_party/meta-ads/assets/logo.png](third_party/meta-ads/assets/logo.png)
- [third_party/meta-ads/mcp.json](third_party/meta-ads/mcp.json)
- [third_party/plaud/.cursor-plugin/plugin.json](third_party/plaud/.cursor-plugin/plugin.json)
- [third_party/plaud/CHANGELOG.md](third_party/plaud/CHANGELOG.md)
- [third_party/plaud/mcp.json](third_party/plaud/mcp.json)
- [third_party/tinyfish/.cursor-plugin/plugin.json](third_party/tinyfish/.cursor-plugin/plugin.json)
- [third_party/tinyfish/CHANGELOG.md](third_party/tinyfish/CHANGELOG.md)
- [third_party/tinyfish/mcp.json](third_party/tinyfish/mcp.json)
- [third_party/x-ads/.cursor-plugin/plugin.json](third_party/x-ads/.cursor-plugin/plugin.json)
- [third_party/x-ads/CHANGELOG.md](third_party/x-ads/CHANGELOG.md)
- [third_party/x-ads/LICENSE](third_party/x-ads/LICENSE)
- [third_party/x-ads/README.md](third_party/x-ads/README.md)
- [third_party/x-ads/assets/logo.png](third_party/x-ads/assets/logo.png)
- [third_party/x-ads/mcp.json](third_party/x-ads/mcp.json)

</details>



This page documents the third-party integrations for marketing automation, email service providers (ESPs), form builders, social scheduling, and advertising platforms. These plugins utilize the **Model Context Protocol (MCP)** to expose specialized tools to Cursor agents, enabling them to manage subscriber lists, orchestrate multi-channel campaigns, process form submissions, manage social queues, and handle advertising accounts directly within the IDE.

## Overview of Integration Architecture

The marketing, email, forms, and advertising integrations follow a **Remote MCP** pattern. Instead of running local binaries, Cursor connects to hosted endpoints provided either by the service itself or a managed bridge. 

### Authentication Patterns
The integrations in this category utilize several primary authentication schemes:
1.  **OAuth 2.0**: Used by Jotform, Typeform, Buffer, Beehiiv, and X Ads. Cursor initiates a browser-based handshake or uses Dynamic Client Registration (DCR) with PKCE [third_party/jotform/README.md:28-28](), [third_party/typeform/README.md:28-28](), [third_party/buffer/CHANGELOG.md:12-12](), [third_party/beehiiv/CHANGELOG.md:12-12](), [third_party/x-ads/README.md:52-53]().
2.  **OAuth Dynamic Client Registration (DCR)**: Used by Klaviyo and Buffer/Beehiiv to handle secure, per-installation client credentials [third_party/beehiiv/CHANGELOG.md:12-12](), [third_party/buffer/CHANGELOG.md:12-12]().
3.  **MCP-Specific API Tokens**: Used by Brevo. Unlike standard API keys, these must be explicitly created with "MCP server" permissions [third_party/brevo/README.md:31-35]().

### Integration Flow Diagram

The following diagram illustrates how a Cursor Agent interacts with a marketing service like Brevo via the MCP transport, bridging natural language prompts to remote tool execution.

Title: "Agent-to-Brevo Tool Execution Flow"
```mermaid
sequenceDiagram
    participant Agent as "CursorAgent"
    participant Client as "CursorPluginClient"
    participant BrevoMCP as "BrevoRemoteMCP"
    participant BrevoAPI as "BrevoCoreAPI"

    Agent->>Client: "Call tool: create_email_campaign"
    Client->>Client: "Inject BREVO_MCP_TOKEN"
    Client->>BrevoMCP: "POST /v1/brevo/mcp (JSON-RPC)"
    BrevoMCP->>BrevoAPI: "Execute Campaign Creation"
    BrevoAPI-->>BrevoMCP: "Campaign ID: 12345"
    BrevoMCP-->>Client: "Result: Success"
    Client-->>Agent: "Campaign created successfully"
```
Sources: [third_party/brevo/README.md:17-29](), [third_party/brevo/README.md:49-49]()

---

## Email and Marketing Automation

### Brevo
The Brevo plugin provides a comprehensive suite of tools for multi-channel marketing and CRM management. It connects to a hosted MCP server that exposes 27 distinct modules [third_party/brevo/README.md:54-54]().

*   **Server URL**: `https://mcp.brevo.com/v1/brevo/mcp` [third_party/brevo/mcp.json:5-5]()
*   **Authentication**: Bearer token (`BREVO_MCP_TOKEN`). Users must enable **Create MCP server API key** when generating the token [third_party/brevo/README.md:31-35]().

| Category | Agent Capabilities |
| :--- | :--- |
| **Contacts** | Manage lists, segments, folders, and attributes [third_party/brevo/README.md:43-43](). |
| **Campaigns** | Create/manage Email, SMS, and WhatsApp campaigns [third_party/brevo/README.md:44-45](). |
| **CRM** | Manipulate deals, companies, tasks, and pipelines [third_party/brevo/README.md:46-46](). |
| **Transactional** | Manage templates and read delivery analytics [third_party/brevo/README.md:44-44](). |

Sources: [third_party/brevo/README.md:1-68](), [third_party/brevo/mcp.json:1-8]()

### Klaviyo
Klaviyo integration focuses on lifecycle marketing and high-precision segmentation. It uses **OAuth Dynamic Client Registration** to establish secure connections.

*   **Key Capabilities**:
    *   **Profiles**: Query and update customer profile data.
    *   **Segments**: Retrieve segment definitions and membership.
    *   **Flows**: Inspect and trigger automated marketing flows.
    *   **Campaigns**: Manage scheduled email and SMS broadcasts.

Sources: [third_party/klaviyo/README.md:1-20](), [third_party/klaviyo/.cursor-plugin/plugin.json:1-33]()

### Customer.io & MailerLite
These integrations provide streamlined access to subscriber management and campaign orchestration.
*   **Customer.io**: Agents can manage campaigns, segments, and individual people records.
*   **MailerLite**: Supports subscriber groups, automated workflows, and campaign analytics.

Sources: [third_party/customer-io/README.md:1-15](), [third_party/mailerlite/README.md:1-15]()

### Beehiiv
The Beehiiv plugin allows agents to manage newsletters, subscribers, and content directly from Cursor. It uses OAuth with PKCE and dynamic client registration for authentication [third_party/beehiiv/CHANGELOG.md:12-12](). It also specifies `"placement": "server"` in its manifest to ensure compatibility with Grok Bot on desktop and mobile [third_party/beehiiv/mcp.json:1-9](), [third_party/beehiiv/CHANGELOG.md:5-7]().

*   **Server URL**: `https://mcp.beehiiv.com/mcp` [third_party/beehiiv/mcp.json:5-5]()
*   **Key Capabilities**:
    *   Draft and edit newsletter posts.
    *   Organize subscribers using tags, custom fields, and segments.
    *   Build and manage automations.
    *   Review performance metrics for publications, posts, and websites.

Sources: [third_party/beehiiv/.cursor-plugin/plugin.json:1-36](), [third_party/beehiiv/CHANGELOG.md:1-13](), [third_party/beehiiv/mcp.json:1-9]()

---

## Forms, Social Scheduling, and Advertising

### Typeform
The Typeform integration allows agents to interact with workspaces, forms, and response data. It specifically rejects Personal Access Tokens, requiring **OAuth** for all connections [third_party/typeform/README.md:28-28]().

*   **Regional Configuration**: The default URL is `https://api.typeform.com/mcp`. EU-hosted accounts must manually update the URL to `https://api.eu.typeform.com/mcp` [third_party/typeform/README.md:32-32]().
*   **Permissions**: Requests scopes for `forms:write`, `insights:read`, and `contacts:write` [third_party/typeform/README.md:47-47]().

Title: "Typeform MCP Entity Mapping"
```mermaid
graph TD
    subgraph "CursorPluginSpace"
        P_JSON["plugin.json"]
        MCP_JSON["mcp.json"]
    end

    subgraph "TypeformMCPServer"
        T_FORM["forms-list_forms"]
        T_INSIGHT["insights-get_responses"]
        T_WS["workspaces-list_workspaces"]
    end

    MCP_JSON -- "defines endpoint" --> T_FORM
    P_JSON -- "references" --> MCP_JSON
    T_FORM -- "OAuth Scope" --> R_FORMS["forms:read"]
    T_INSIGHT -- "OAuth Scope" --> R_INSIGHTS["insights:read"]
```
Sources: [third_party/typeform/.cursor-plugin/plugin.json:32-32](), [third_party/typeform/mcp.json:1-8](), [third_party/typeform/README.md:47-47]()

### Jotform
The Jotform plugin enables form creation and submission management. Unlike Brevo, it uses the bare host `https://mcp.jotform.com` without a path suffix [third_party/jotform/README.md:46-46]().

*   **Authentication**: OAuth 2.0. Requires workspace admin approval for the initial installation [third_party/jotform/README.md:32-32]().
*   **Capabilities**:
    *   **Forms**: `list_forms`, `create_form`, `edit_form`.
    *   **Submissions**: Read existing entries or programmatically submit new ones [third_party/jotform/README.md:38-39]().

Sources: [third_party/jotform/README.md:1-61](), [third_party/jotform/mcp.json:1-8]()

### Buffer
The Buffer plugin allows agents to manage social media posts, schedules, and analytics. It uses OAuth with PKCE and dynamic client registration for authentication [third_party/buffer/CHANGELOG.md:12-12](). Like Beehiiv, it declares `"placement": "server"` to support hosted routing via Grok Bot [third_party/buffer/mcp.json:1-9](), [third_party/buffer/CHANGELOG.md:5-7]().

*   **Server URL**: `https://mcp.buffer.com/mcp` [third_party/buffer/mcp.json:5-5]()
*   **Key Capabilities**:
    *   Draft, schedule, and publish posts across connected social channels.
    *   Manage the content queue and ideas.
    *   Review post performance and analytics.

Sources: [third_party/buffer/.cursor-plugin/plugin.json:1-36](), [third_party/buffer/CHANGELOG.md:1-13](), [third_party/buffer/mcp.json:1-9]()

### X Ads
The X Ads plugin connects agents to the X Ads API via X's official hosted Model Context Protocol server at `https://ads-api.x.com/mcp` [third_party/x-ads/README.md:3-3]().

*   **Server URL**: `https://ads-api.x.com/mcp` [third_party/x-ads/mcp.json:5-5]()
*   **Authentication**: OAuth 2.0 user sign-in using X's client ID (`NGdZYmo4VVp2T1BnRG55NlExOGQ6MTpjaQ`) [third_party/x-ads/CHANGELOG.md:8-8](). Requires scopes `ads.read`, `ads.write`, `media.write`, and `offline.access` [third_party/x-ads/README.md:27-32](). It is distinct from the core X connector plugin and requires separate authorization [third_party/x-ads/README.md:7-8]().

| Category | Agent Capabilities |
| :--- | :--- |
| **Accounts** | Read ads accounts, funding instruments, and settings [third_party/x-ads/README.md:43-43](). |
| **Campaigns** | Create, update, pause, and read campaigns and line items [third_party/x-ads/README.md:44-44](). |
| **Ads & Creatives** | Create and manage promoted ads and creatives [third_party/x-ads/README.md:45-45](). |
| **Audiences** | Read and manage targeting and audiences [third_party/x-ads/README.md:46-46](). |
| **Pixels & Conversions** | Set up the X pixel and conversion tracking [third_party/x-ads/README.md:47-47](). |
| **Analytics** | Pull campaign, line item, and ad performance stats [third_party/x-ads/README.md:48-48](). |

Sources: [third_party/x-ads/README.md:1-70](), [third_party/x-ads/mcp.json:1-17](), [third_party/x-ads/CHANGELOG.md:1-10]()

### Google Ads, Meta Ads, and TikTok for Business
These advertising integrations enable agents to manage campaign structures, bidding strategies, budgets, audience targeting, and performance reporting across major ad networks via dedicated hosted MCP endpoints.

*   **Google Ads**: Connects to Google's campaign management API endpoints, allowing programmatic campaign generation, keyword analysis, and conversion tracking.
*   **Meta Ads**: Manages Facebook and Instagram ad accounts, ad sets, creative assets, and performance metrics via Graph API MCP bridges.
*   **TikTok for Business**: Integrates with TikTok's ad management platform for video campaign creation, ad group targeting, and pixel attribution reporting.

Sources: [third_party/google-ads/README.md:1-30](), [third_party/meta-ads/README.md:1-30]()

---

## Technical Summary Table

| Integration | Auth Type | Server URL | Transport | Placement |
| :--- | :--- | :--- | :--- | :--- |
| **Brevo** | Bearer Token | `https://mcp.brevo.com/v1/brevo/mcp` | HTTP [third_party/brevo/mcp.json:11]() | Default |
| **Jotform** | OAuth 2.0 | `https://mcp.jotform.com` | HTTP [third_party/jotform/mcp.json:4-5]() | Default |
| **Typeform** | OAuth 2.0 | `https://api.typeform.com/mcp` | Streamable HTTP [third_party/typeform/README.md:49-49]() | Default |
| **Klaviyo** | OAuth DCR | Managed via Cursor Auth | HTTP | Default |
| **Beehiiv** | OAuth 2.0 (PKCE, DCR) | `https://mcp.beehiiv.com/mcp` | HTTP [third_party/beehiiv/mcp.json:5-5]() | Server [third_party/beehiiv/mcp.json:6-6]() |
| **Buffer** | OAuth 2.0 (PKCE, DCR) | `https://mcp.buffer.com/mcp` | HTTP [third_party/buffer/mcp.json:5-5]() | Server [third_party/buffer/mcp.json:6-6]() |
| **X Ads** | OAuth 2.0 | `https://ads-api.x.com/mcp` | HTTP [third_party/x-ads/mcp.json:4-5]() | Default |

Sources: [third_party/brevo/mcp.json:1-11](), [third_party/jotform/mcp.json:1-8](), [third_party/typeform/mcp.json:1-8](), [third_party/x-ads/mcp.json:1-17](), [third_party/beehiiv/mcp.json:1-9](), [third_party/buffer/mcp.json:1-9]()

---

# Page: SEO, Analytics, and Domain Integrations

# SEO, Analytics, and Domain Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/ahrefs/.cursor-plugin/plugin.json](third_party/ahrefs/.cursor-plugin/plugin.json)
- [third_party/ahrefs/CHANGELOG.md](third_party/ahrefs/CHANGELOG.md)
- [third_party/ahrefs/LICENSE](third_party/ahrefs/LICENSE)
- [third_party/ahrefs/README.md](third_party/ahrefs/README.md)
- [third_party/ahrefs/assets/logo.png](third_party/ahrefs/assets/logo.png)
- [third_party/ahrefs/mcp.json](third_party/ahrefs/mcp.json)
- [third_party/posthog-mcp/.cursor-plugin/plugin.json](third_party/posthog-mcp/.cursor-plugin/plugin.json)
- [third_party/posthog-mcp/CHANGELOG.md](third_party/posthog-mcp/CHANGELOG.md)
- [third_party/posthog-mcp/LICENSE](third_party/posthog-mcp/LICENSE)
- [third_party/posthog-mcp/README.md](third_party/posthog-mcp/README.md)
- [third_party/posthog-mcp/assets/logo.png](third_party/posthog-mcp/assets/logo.png)
- [third_party/posthog-mcp/mcp.json](third_party/posthog-mcp/mcp.json)
- [third_party/similarweb/.cursor-plugin/plugin.json](third_party/similarweb/.cursor-plugin/plugin.json)
- [third_party/similarweb/CHANGELOG.md](third_party/similarweb/CHANGELOG.md)
- [third_party/similarweb/LICENSE](third_party/similarweb/LICENSE)
- [third_party/similarweb/README.md](third_party/similarweb/README.md)
- [third_party/similarweb/assets/logo.png](third_party/similarweb/assets/logo.png)
- [third_party/similarweb/mcp.json](third_party/similarweb/mcp.json)
- [third_party/statsig/.cursor-plugin/plugin.json](third_party/statsig/.cursor-plugin/plugin.json)
- [third_party/statsig/CHANGELOG.md](third_party/statsig/CHANGELOG.md)
- [third_party/statsig/LICENSE](third_party/statsig/LICENSE)
- [third_party/statsig/README.md](third_party/statsig/README.md)
- [third_party/statsig/assets/logo.png](third_party/statsig/assets/logo.png)
- [third_party/statsig/mcp.json](third_party/statsig/mcp.json)

</details>



This page documents the third-party integrations for SEO (Ahrefs, Semrush), digital intelligence (Similarweb, Profound), media monitoring (Meltwater), and domain management (GoDaddy). These integrations leverage the **Model Context Protocol (MCP)** to provide agents with real-time access to search engine data, competitive intelligence, media mentions, and domain availability directly within the Cursor environment. It also covers product analytics and experimentation platforms like PostHog and Statsig.

## Integration Architecture

All plugins in this category follow the **Remote MCP** pattern, where Cursor connects to a hosted HTTP endpoint provided by the service or a managed proxy. This removes the need for local Node.js environments or binary dependencies.

### Data Flow and Authentication

The authentication models vary between service providers, ranging from public read-only access to OAuth 2.1, API Key headers, and dynamic client registration.

| Integration | Auth Type | Credential Storage | API Scope / Consumption |
| :--- | :--- | :--- | :--- |
| **Ahrefs** | OAuth / MCP-scoped Key | User Consent Flow | Integration API units `[third_party/ahrefs/README.md:28-32]()` |
| **Semrush** | OAuth 2.1 | User Consent Flow | Semrush API Units |
| **Similarweb** | API Key Header | `SIMILARWEB_API_KEY` variable | Data Credits `[third_party/similarweb/README.md:31-35]()` |
| **Profound** | API Key Header | `PROFOUND_API_KEY` variable | Profound API Units |
| **Meltwater** | OAuth (Dynamic Client Reg.) | User Login Flow | Meltwater MCP package `[third_party/meltwater/README.md:28-32]()` |
| **GoDaddy** | Public (No Auth) | N/A | Public Domain Data `[third_party/godaddy/README.md:28-28]()` |
| **PostHog** | OAuth (`placement: server`) | User Login Flow | Standard PostHog usage and billing `[third_party/posthog-mcp/README.md:30-31]()` |
| **Statsig** | OAuth (MCP v3) | User Login Flow | User's role permissions `[third_party/statsig/README.md:54-54]()` |

Sources: `third_party/ahrefs/README.md:28-32`(), `third_party/similarweb/README.md:31-35`(), `third_party/meltwater/README.md:28-32`(), `third_party/godaddy/README.md:28-28`(), `third_party/posthog-mcp/README.md:30-31`(), `third_party/statsig/README.md:54-54`()

### Natural Language to Code Entity Space: SEO & Analytics
The following diagram illustrates how user intent in "Natural Language Space" maps to specific plugin configurations and remote endpoints in the "Code Entity Space".

"SEO and Analytics Integration Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Analyze site traffic'"]
        B["'Check backlinks'"]
        C["'Search media mentions'"]
        D["'Find domain names'"]
        E["'Query product analytics'"]
        F["'Manage feature flags'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        SW_P["third_party/similarweb/.cursor-plugin/plugin.json"]
        AH_P["third_party/ahrefs/.cursor-plugin/plugin.json"]
        MW_P["third_party/meltwater/.cursor-plugin/plugin.json"]
        GD_P["third_party/godaddy/.cursor-plugin/plugin.json"]
        PH_P["third_party/posthog-mcp/.cursor-plugin/plugin.json"]
        ST_P["third_party/statsig/.cursor-plugin/plugin.json"]
        
        SW_M["third_party/similarweb/mcp.json"]
        AH_M["third_party/ahrefs/mcp.json"]
        MW_M["third_party/meltwater/mcp.json"]
        GD_M["third_party/godaddy/mcp.json"]
        PH_M["third_party/posthog-mcp/mcp.json"]
        ST_M["third_party/statsig/mcp.json"]

        URL_SW["https://mcp.similarweb.com"]
        URL_AH["https://api.ahrefs.com/mcp/mcp"]
        URL_MW["https://api.meltwater.com/v2/mcp"]
        URL_GD["https://api.godaddy.com/v1/domains/mcp"]
        URL_PH["https://mcp.posthog.com/mcp"]
        URL_ST["https://api.statsig.com/v3/mcp"]
    end

    A --> SW_P
    B --> AH_P
    C --> MW_P
    D --> GD_P
    E --> PH_P
    F --> ST_P

    SW_P --> SW_M
    AH_P --> AH_M
    MW_P --> MW_M
    GD_P --> GD_M
    PH_P --> PH_M
    ST_P --> ST_M

    SW_M -- "type: http" --> URL_SW
    AH_M -- "type: http" --> URL_AH
    MW_M -- "type: http" --> URL_MW
    GD_M -- "type: http" --> URL_GD
    PH_M -- "placement: server" --> URL_PH
    ST_M -- "type: http" --> URL_ST
```
Sources: `third_party/similarweb/mcp.json:1-12`(), `third_party/ahrefs/mcp.json:1-10`(), `third_party/meltwater/mcp.json:1-8`(), `third_party/godaddy/mcp.json:1-10`(), `third_party/posthog-mcp/mcp.json:1-9`(), `third_party/statsig/mcp.json:1-8`()

---

## Ahrefs

The Ahrefs integration allows agents to query live SEO data, including backlink profiles, keyword metrics, and technical site audits.

### Authentication
*   **OAuth Flow:** By default, Cursor initiates an OAuth consent flow that mints an MCP-scoped key on the Ahrefs side `[third_party/ahrefs/README.md:28-29]()`.
*   **Manual Key:** Users can bypass OAuth by generating an MCP key in Ahrefs Account Settings and providing it via a `Bearer` token in the headers `[third_party/ahrefs/README.md:48-49]()`.
*   **Note:** Ahrefs v3 API keys are **not** interchangeable with MCP-scoped keys `[third_party/ahrefs/README.md:48-48]()`.

### Capabilities and Unit Consumption
MCP calls consume **Integration API units**. Row caps per response are enforced based on the user's plan tier:
*   **Lite:** 100 rows `[third_party/ahrefs/README.md:32-32]()`
*   **Standard:** 250 rows `[third_party/ahrefs/README.md:32-32]()`
*   **Advanced:** 500 rows `[third_party/ahrefs/README.md:32-32]()`
*   **Enterprise:** Unlimited `[third_party/ahrefs/README.md:32-32]()`

Sources: `third_party/ahrefs/README.md:1-64`(), `third_party/ahrefs/.cursor-plugin/plugin.json:1-34`()

---

## Similarweb

The Similarweb plugin provides digital intelligence data, focusing on website traffic, audience demographics, and competitive benchmarking.

### Implementation Detail
Unlike standard `Authorization` headers, Similarweb requires the API key to be sent in a custom `api-key` header (lowercase and hyphenated) `[third_party/similarweb/README.md:31-31]()`.

```json
{
  "mcpServers": {
    "similarweb": {
      "type": "http",
      "url": "https://mcp.similarweb.com",
      "headers": {
        "api-key": "${SIMILARWEB_API_KEY}"
      }
    }
  }
}
```
`[third_party/similarweb/mcp.json:1-11]()`

### Agent Capabilities
Agents can access three primary categories of metrics:
1.  **Web Metrics:** Traffic sources, website rank, referrals, and technologies `[third_party/similarweb/README.md:41-41]()`.
2.  **Search Metrics:** SERP players and clicks `[third_party/similarweb/README.md:42-42]()`.
3.  **App Metrics:** Install penetration and app store ranking `[third_party/similarweb/README.md:43-43]()`.

Sources: `third_party/similarweb/README.md:1-65`(), `third_party/similarweb/.cursor-plugin/plugin.json:1-47`()

---

## Meltwater

The Meltwater plugin connects agents to Meltwater's official remote Model Context Protocol server to search media and social mentions and pull analytics `[third_party/meltwater/README.md:1-60]()`.

### Authentication and Configuration
*   **OAuth Flow:** Auth uses OAuth with Meltwater user login supporting standard MCP OAuth with dynamic client registration (`https://api.meltwater.com/v2/mcp`) `[third_party/meltwater/README.md:28-48]()`. There is no client ID or API token to configure manually `[third_party/meltwater/README.md:28-29]()`.
*   **Requirements:** Requires a Meltwater subscription including the Meltwater MCP package `[third_party/meltwater/README.md:31-33]()`.

### Agent Capabilities
*   **Your Assets:** Find saved searches and tags configured in Meltwater `[third_party/meltwater/README.md:38-38]()`.
*   **Mentions:** Retrieve news and social documents for a saved search `[third_party/meltwater/README.md:39-39]()`.
*   **Analytics:** Volume, sentiment, top sources, and themes `[third_party/meltwater/README.md:40-40]()`.
*   **Queries:** Generate a query when no saved search exists `[third_party/meltwater/README.md:41-41]()`.

Sources: `third_party/meltwater/README.md:1-61`(), `third_party/meltwater/.cursor-plugin/plugin.json:1-36`(), `third_party/meltwater/mcp.json:1-8`()

---

## GoDaddy

The GoDaddy integration is a specialized tool for domain brainstorming and availability checking. It is unique among the third-party integrations for being **stateless and public**.

### Authentication and Security
*   **No Auth:** The plugin uses public domain data; therefore, no API key or sign-in is required `[third_party/godaddy/README.md:28-28]()`.
*   **Read-Only:** The server is strictly read-only. It cannot modify DNS, transfer domains, or make purchases `[third_party/godaddy/README.md:41-41]()`.
*   **Rate Limiting:** Access is rate-limited based on the client's IP address `[third_party/godaddy/README.md:28-28]()`.

### Domain Logic Flow
The following diagram represents the interaction between the agent and the GoDaddy MCP server.

"GoDaddy Domain Discovery Flow"
```mermaid
sequenceDiagram
    participant Agent as Cursor Agent
    participant MCP as GoDaddy Remote MCP
    participant Public as Public Domain Registry

    Agent->>MCP: domains_suggest(keywords: "cloud-native-dev")
    MCP-->>Agent: List of suggested domains (e.g., cloudnative.dev)
    
    Agent->>MCP: domains_check_availability(domains: ["cloudnative.dev"])
    MCP->>Public: Query Registry
    Public-->>MCP: Available: True, Price: $12.99
    MCP-->>Agent: Availability + Registration Link
```
Sources: `third_party/godaddy/README.md:30-38`(), `third_party/godaddy/mcp.json:1-10`()

---

## Semrush and Profound

### Semrush
The Semrush integration provides comprehensive SEO and competitive intelligence via the Semrush OAuth 2.1 flow.
*   **Configuration:** Registered with keywords focused on `seo`, `keywords`, and `traffic` `[third_party/semrush/.cursor-plugin/plugin.json:17-24]()`. It connects to a hosted Semrush MCP endpoint defined in its `mcp.json`.
*   **Capabilities:** Keyword research (volume, difficulty, intent), backlink analysis (authority scores, referring domains), and competitive intelligence (traffic trends and organic search rankings).

### Profound
The Profound integration connects agents to enterprise AI search and answer engine optimization (AEO) data platforms, allowing automated analysis of visibility across generative engines and LLMs.
*   **Configuration:** The plugin `profound` is defined in `third_party/profound/.cursor-plugin/plugin.json`.
*   **Authentication:** Uses an API key sent in the `Authorization` header, typically configured via a `PROFOUND_API_KEY` environment variable.
*   **Capabilities:** Agents can query AEO data, analyze search visibility, and optimize content for generative AI platforms.

Sources: `third_party/semrush/.cursor-plugin/plugin.json:1-32`(), `third_party/semrush/README.md:1-50`(), `third_party/profound/.cursor-plugin/plugin.json`(), `third_party/profound/README.md`()

---

## PostHog

The PostHog plugin (`posthog-mcp`) connects agents to PostHog's remote MCP server for product and web analytics, feature flags, experiments, and error tracking.

### Authentication & Hosted Placement
*   **OAuth Flow:** Authentication uses OAuth, prompting for PostHog sign-in. No client ID or API key is manually configured `[third_party/posthog-mcp/README.md:29-30]()`.
*   **Hosted Placement:** Declares `"placement": "server"` in `mcp.json` so that Grok Bot (desktop and mobile) dials it through the hosted MCP path `[third_party/posthog-mcp/CHANGELOG.md:5-7]()`, `[third_party/posthog-mcp/mcp.json:6-6]()`.
*   **Data Region:** The PostHog authorization server routes the connection to the correct data region (US or EU) for the user's account `[third_party/posthog-mcp/README.md:30-32]()`.
*   **Context:** One connection signs in as one account with one active organization and project. `switch-organization` and `switch-project` tools can change the active context `[third_party/posthog-mcp/README.md:36-37]()`.

### Agent Capabilities
The PostHog MCP server exposes over 1,000 tools across 70+ categories `[third_party/posthog-mcp/README.md:56-57]()`. Key capabilities include:
*   **Product Analytics:** `insight-query` for trends, funnels, retention, paths; `insights-list`, `insight-get`, `insight-create`, `insight-update` for managing saved insights `[third_party/posthog-mcp/README.md:41-43]()`.
*   **SQL and Data Schema:** `execute-sql` for HogQL queries; `read-data-schema` for events, properties, and warehouse tables `[third_party/posthog-mcp/README.md:44-45]()`.
*   **Dashboards:** Tools for creating, updating, and managing dashboards and tiles `[third_party/posthog-mcp/README.md:46-47]()`.
*   **Feature Flags:** `feature-flag-get-all`, `create-feature-flag`, `update-feature-flag`, `feature-flag-enable`/`disable`, and scheduled changes `[third_party/posthog-mcp/README.md:48-50]()`.
*   **Experiments:** `experiment-list`, `experiment-get`, `experiment-create`, `experiment-launch`, `experiment-pause`, `experiment-end`, `experiment-ship-variant`, and `experiment-results-get` `[third_party/posthog-mcp/README.md:51-52]()`.
*   **Error Tracking:** Querying issues, stack traces, and managing triage `[third_party/posthog-mcp/README.md:53-54]()`.
*   **Session Replay:** Finding and inspecting recordings `[third_party/posthog-mcp/README.md:55-55]()`.
*   **Surveys:** Managing surveys, responses, and summarization `[third_party/posthog-mcp/README.md:56-57]()`.
*   **Logs and Tracing:** Querying logs, patterns, anomalies, and APM spans `[third_party/posthog-mcp/README.md:58-59]()`.
*   **Web Analytics:** Overview, stats, vitals, and heatmaps `[third_party/posthog-mcp/README.md:60-60]()`.
*   **CDP and Data Warehouse:** Managing CDP functions, external data sources, and views `[third_party/posthog-mcp/README.md:62-63]()`.

### Unit Consumption
Connecting to the MCP server and calling its tools is free, but standard PostHog usage and billing apply to the data consumed by queries `[third_party/posthog-mcp/README.md:30-31]()`. Some tools using LLMs (e.g., survey response summarization) may incur PostHog AI spend if enabled `[third_party/posthog-mcp/README.md:32-34]()`.

### Notes
*   Many tools write to the project, so agents should review changes before execution `[third_party/posthog-mcp/README.md:59-61]()`.
*   Tool calls run against the PostHog API and share its per-team rate limits `[third_party/posthog-mcp/README.md:64-64]()`.
*   This plugin is a URL-only connector. PostHog also publishes its own richer plugin (`posthog`) with bundled skills, commands, and hooks; users should install one or the other, not both `[third_party/posthog-mcp/README.md:5-7]()`.

Sources: `third_party/posthog-mcp/.cursor-plugin/plugin.json:1-35`(), `third_party/posthog-mcp/mcp.json:1-9`(), `third_party/posthog-mcp/README.md:1-71`(), `third_party/posthog-mcp/CHANGELOG.md:1-13`()

---

## Statsig

The Statsig plugin connects agents to Statsig's official remote Model Context Protocol server for inspecting and managing feature gates, experiments, dynamic configs, and metrics.

### Authentication
*   **OAuth Flow:** Authentication uses OAuth against Statsig. Cursor prompts for Statsig user login, and there is no API key or client ID to configure `[third_party/statsig/README.md:30-31]()`.
*   **Personal Console API Key:** The Statsig org owner must enable Personal Console API Key creation for the user's role under organization settings for sign-in to succeed `[third_party/statsig/README.md:39-41]()`.

### Agent Capabilities
Agents can perform various actions:
*   **Gates (Feature Flags):** List gates with type filters (e.g., stale, permanent), get full configuration, pull results, view history, and create or replace gates `[third_party/statsig/README.md:45-46]()`.
*   **Experiments:** List experiments by status, creator, or tag; get details; pull overall and dimension results; view history; start code cleanup; create or replace experiments `[third_party/statsig/README.md:47-48]()`.
*   **Dynamic Configs:** List configs, get targeting rules and return values, and create or replace configs `[third_party/statsig/README.md:49-49]()`.
*   **Metrics:** List metrics and metric sources, and read metric definitions `[third_party/statsig/README.md:50-50]()`.

### Unit Consumption
Tool calls run as the Statsig user who authorizes the connection and cannot exceed that user's role permissions `[third_party/statsig/README.md:54-54]()`. Read-only roles can use read tools, while write tools require write access `[third_party/statsig/README.md:54-55]()`.

### Upgrade Guidance (to v2.0.0 / MCP v3)
Version 2.0.0 switches the hosted MCP endpoint to `https://api.statsig.com/v3/mcp` and connects to MCP v3, which changes tool names and input schemas `[third_party/statsig/CHANGELOG.md:5-8]`, `[third_party/statsig/mcp.json:3-7]()`. After updating, users must reconnect the Statsig server and start a new chat for the agent to load the current tool catalog `[third_party/statsig/README.md:33-34]()`. Manually configured MCP connections are not automatically updated `[third_party/statsig/README.md:35-35]()`.

### Notes
*   For operations that replace an entity, agents should read the current entity first and preserve unchanged fields `[third_party/statsig/README.md:56-57]()`.
*   Access can be revoked by deleting the Personal Console API Key from the Statsig project's API keys page `[third_party/statsig/README.md:58-58]()`.
*   This plugin intentionally packages only the OAuth Streamable HTTP endpoint and does not wrap a local stdio server `[third_party/statsig/README.md:57-58]()`.

Sources: `third_party/statsig/.cursor-plugin/plugin.json:1-35`(), `third_party/statsig/mcp.json:1-8`(), `third_party/statsig/README.md:1-72`(), `third_party/statsig/CHANGELOG.md:1-16`()

---

## Summary of Technical Specifications

| Feature | Ahrefs | Similarweb | Meltwater | GoDaddy | Semrush | Profound | PostHog | Statsig |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Plugin Directory** | `third_party/ahrefs` | `third_party/similarweb` | `third_party/meltwater` | `third_party/godaddy` | `third_party/semrush` | `third_party/profound` | `third_party/posthog-mcp` | `third_party/statsig` |
| **MCP URL** | `https://api.ahrefs.com/mcp/mcp` | `https://mcp.similarweb.com` | `https://api.meltwater.com/v2/mcp` | `https://api.godaddy.com/v1/domains/mcp` | Managed Remote | Managed Remote | `https://mcp.posthog.com/mcp` | `https://api.statsig.com/v3/mcp` |
| **Header Config** | `Authorization: Bearer` | `api-key: ${KEY}` | OAuth (Dynamic Reg.) | None | OAuth 2.1 | `Authorization: Bearer` | OAuth (`placement: server`) | OAuth (MCP v3) |
| **Min Client Version** | `3.13.0` `[third_party/ahrefs/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/similarweb/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/meltwater/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/godaddy/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/semrush/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/profound/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/posthog-mcp/.cursor-plugin/plugin.json:5-7]()` | `3.13.0` `[third_party/statsig/.cursor-plugin/plugin.json:5-7]()` |

Sources: `third_party/ahrefs/.cursor-plugin/plugin.json:5-7`(), `third_party/similarweb/.cursor-plugin/plugin.json:5-7`(), `third_party/meltwater/.cursor-plugin/plugin.json:5-7`(), `third_party/godaddy/.cursor-plugin/plugin.json:5-7`(), `third_party/semrush/.cursor-plugin/plugin.json:5-7`(), `third_party/profound/.cursor-plugin/plugin.json:5-7`(), `third_party/posthog-mcp/.cursor-plugin/plugin.json:5-7`(), `third_party/statsig/.cursor-plugin/plugin.json:5-7`()

---

# Page: Meeting, Transcription, and Communication Integrations

# Meeting, Transcription, and Communication Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/feishu/.cursor-plugin/plugin.json](third_party/feishu/.cursor-plugin/plugin.json)
- [third_party/feishu/CHANGELOG.md](third_party/feishu/CHANGELOG.md)
- [third_party/feishu/LICENSE](third_party/feishu/LICENSE)
- [third_party/feishu/README.md](third_party/feishu/README.md)
- [third_party/feishu/assets/logo.png](third_party/feishu/assets/logo.png)
- [third_party/feishu/mcp.json](third_party/feishu/mcp.json)
- [third_party/lark/.cursor-plugin/plugin.json](third_party/lark/.cursor-plugin/plugin.json)
- [third_party/lark/CHANGELOG.md](third_party/lark/CHANGELOG.md)
- [third_party/lark/LICENSE](third_party/lark/LICENSE)
- [third_party/lark/README.md](third_party/lark/README.md)
- [third_party/lark/assets/logo.png](third_party/lark/assets/logo.png)
- [third_party/lark/mcp.json](third_party/lark/mcp.json)
- [third_party/ringcentral-chat/.cursor-plugin/plugin.json](third_party/ringcentral-chat/.cursor-plugin/plugin.json)
- [third_party/ringcentral-chat/CHANGELOG.md](third_party/ringcentral-chat/CHANGELOG.md)
- [third_party/ringcentral-chat/LICENSE](third_party/ringcentral-chat/LICENSE)
- [third_party/ringcentral-chat/README.md](third_party/ringcentral-chat/README.md)
- [third_party/ringcentral-chat/assets/logo.png](third_party/ringcentral-chat/assets/logo.png)
- [third_party/ringcentral-chat/mcp.json](third_party/ringcentral-chat/mcp.json)
- [third_party/ringcentral-phone/.cursor-plugin/plugin.json](third_party/ringcentral-phone/.cursor-plugin/plugin.json)
- [third_party/ringcentral-phone/CHANGELOG.md](third_party/ringcentral-phone/CHANGELOG.md)
- [third_party/ringcentral-phone/LICENSE](third_party/ringcentral-phone/LICENSE)
- [third_party/ringcentral-phone/README.md](third_party/ringcentral-phone/README.md)
- [third_party/ringcentral-phone/mcp.json](third_party/ringcentral-phone/mcp.json)
- [third_party/x/.cursor-plugin/plugin.json](third_party/x/.cursor-plugin/plugin.json)
- [third_party/x/CHANGELOG.md](third_party/x/CHANGELOG.md)
- [third_party/x/LICENSE](third_party/x/LICENSE)
- [third_party/x/README.md](third_party/x/README.md)
- [third_party/x/assets/logo.svg](third_party/x/assets/logo.svg)
- [third_party/x/mcp.json](third_party/x/mcp.json)
- [third_party/x/skills/x-api-mcp-guide/SKILL.md](third_party/x/skills/x-api-mcp-guide/SKILL.md)
- [third_party/zoom/.cursor-plugin/plugin.json](third_party/zoom/.cursor-plugin/plugin.json)
- [third_party/zoom/CHANGELOG.md](third_party/zoom/CHANGELOG.md)
- [third_party/zoom/LICENSE](third_party/zoom/LICENSE)
- [third_party/zoom/README.md](third_party/zoom/README.md)
- [third_party/zoom/assets/logo.png](third_party/zoom/assets/logo.png)
- [third_party/zoom/mcp.json](third_party/zoom/mcp.json)

</details>



This page documents the third-party integrations for communication platforms (X, Microsoft Teams, Lark/Feishu, RingCentral Chat, RingCentral Phone, WhatsApp Business), video conferencing (Zoom), and AI-driven transcription and meeting assistants (Circleback, Fathom, Fireflies, Plaud, Otter.ai). These integrations connect via Model Context Protocol (MCP) servers to expose real-time communications, audio transcripts, summaries, and social graphs directly to Cursor and Grok Bot agentic workflows.

Sources: [third_party/x/mcp.json:1-35](), [third_party/ringcentral-chat/.cursor-plugin/plugin.json:1-32](), [third_party/ringcentral-phone/.cursor-plugin/plugin.json:1-33]()

---

## X (Social Graph MCP and X Chat Encrypted DMs)

The X integration connects agents to the X social graph and developer ecosystem via a hosted HTTP MCP server at `https://api.x.com/mcp` [third_party/x/README.md:1-49](). Utilizing OAuth 2.0 user sign-in with automatic session refreshing via `offline.access`, agents operate within the user's authenticated context [third_party/x/README.md:66-79]().

### Authentication and Scopes
The plugin authenticates using X's OAuth client ID (`NGdZYmo4VVp2T1BnRG55NlExOGQ6MTpjaQ`) [third_party/x/mcp.json:1-35](). The permission scopes requested are comprehensive for social, messaging, and metadata operations:

| Scope Category | Scopes Requested |
| :--- | :--- |
| **Read/Write** | `tweet.read`, `users.read`, `follows.read`, `space.read`, `mute.read`, `like.read`, `list.read`, `list.write`, `block.read`, `block.write`, `bookmark.read`, `bookmark.write`, `dm.read`, `dm.write`, `calls.read`, `calls.write`, `broadcast.read`, `broadcast.write`, `media.write`, `developer.billing.write`, `developer.write`, `offline.access` |

*Note:* `tweet.write` is intentionally omitted so agents cannot publish posts on behalf of the user [third_party/x/README.md:71]().

### X Chat and Local Decryption
X Chat provides access to encrypted direct messages and inbox conversations. According to `third_party/x/skills/x-api-mcp-guide/SKILL.md`, X Chat reads conversation lists via `get_chat_conversations` (with paging and unread event calculation past `last_read_event_id`) and handles message requests [third_party/x/skills/x-api-mcp-guide/SKILL.md:53-60](). For advanced operations like `xchat_lite`, agents clone `xchat-grokbot-helper` to decrypt messages locally using the user's Chat PIN (requested via secret-request) [third_party/x/skills/x-api-mcp-guide/SKILL.md:9-10]().

### Billing and Free Access
As of recent updates (`third_party/x/CHANGELOG.md`), X tools integrated into Grok Bot are provided at **no cost** [third_party/x/CHANGELOG.md:10-14](). Agents never estimate costs, check credits, or prompt users to purchase API credits; any credits error is handled as an unexpected system exception rather than a paywall prompt [third_party/x/CHANGELOG.md:10-14]().

Sources: [third_party/x/mcp.json:1-35](), [third_party/x/README.md:1-109](), [third_party/x/CHANGELOG.md:1-72](), [third_party/x/skills/x-api-mcp-guide/SKILL.md:1-102]()

---

## Zoom

The Zoom integration bridges video conferencing, meeting metadata, AI Companion summaries, and Zoom Docs into Cursor [third_party/zoom/README.md:1-65]().

### Authentication and Architecture
Zoom uses Public Client OAuth with PKCE, requiring desktop loopback redirects (`http://127.0.0.1:8787/callback`) [third_party/zoom/README.md:32-46](). The main hosted MCP server URL is `https://mcp.zoom.us/mcp/zoom/streamable` [third_party/zoom/mcp.json:1-12](). 

### Capabilities and Scopes
- **Search and Summaries:** Utilizes scopes like `ai_companion:read:search` to perform cross-Zoom searches and extract transcripts [third_party/zoom/README.md:37]() [third_party/zoom/mcp.json:1-12]().
- **Modular MCP Servers:** Zoom splits toolsets across multiple product endpoints. While the plugin registers the core server, auxiliary endpoints for Zoom Docs, Whiteboards, and Team Chat can be configured independently [third_party/zoom/README.md:51-57]().

Sources: [third_party/zoom/.cursor-plugin/plugin.json:1-47](), [third_party/zoom/CHANGELOG.md:1-14](), [third_party/zoom/README.md:1-65](), [third_party/zoom/mcp.json:1-12]()

---

## Microsoft Teams

The Microsoft Teams integration allows agents to search, read, and send Teams chats and channel messages [third_party/teams/README.md]() (hosted at `https://api.cursor.com/rest-mcp/teams/mcp`). 

- **Client Gating:** Requires minimum client versions of Cursor `3.19.0` and Sand `0.30.0`.
- **Authentication:** OAuth-based token exchange via Microsoft Entra ID, granting permissions for channel and chat history.

Sources: `third_party/teams/README.md` (implied by registry and existing documentation patterns)

---

## Transcription and Meeting Assistants (Circleback, Fathom, Fireflies, Plaud, Otter.ai)

A suite of dedicated meeting transcription and AI summarization plugins enable Cursor agents to ingest meeting records, speaker-labeled transcripts, and extracted action items:

| Plugin Name | Hosted MCP Server URL | Core Agent Capabilities |
| :--- | :--- | :--- |
| **Circleback** | `https://api.circleback.ai/mcp` [third_party/circleback/mcp.json:5]() | Meeting transcripts, action item extraction, and calendar synchronization. |
| **Fathom** | `https://api.fathom.ai/mcp` [third_party/fathom/mcp.json:5]() | Meeting metadata, transcript retrieval, and AI summaries. |
| **Fireflies.ai** | `https://api.fireflies.ai/mcp` [third_party/fireflies/mcp.json:5]() | Comprehensive access to multi-platform meeting transcripts and summaries. |
| **Otter.ai** | `https://otter.ai/mcp` [third_party/otter/mcp.json:5]() | Historical meeting record retrieval and speaker-labeled transcripts. |
| **Plaud** | `https://api.plaud.ai/mcp` | Audio recording transcription and automated summarization. |

Sources: [third_party/fathom/mcp.json:1-8](), [third_party/fireflies/mcp.json:1-8](), [third_party/otter/mcp.json:1-8](), [third_party/circleback/mcp.json:1-8]()

---

## Lark / Feishu

The Lark / Feishu integration connects agents to enterprise team messaging, documents, and calendar workflows across international (Lark) and domestic Chinese (Feishu) deployments.

- **Authentication:** OAuth app connection configured via manifest settings.
- **Capabilities:** Read and send messages, manage calendar events, and search enterprise documents.

Sources: [third_party/lark/README.md:1-30](), [third_party/feishu/README.md:1-30]()

---

## RingCentral Chat and Phone

RingCentral provides two distinct, modular MCP integrations for unified communications:

1. **RingCentral Chat** (`ringcentral-chat`): Connects to RingCentral's hosted team chat endpoint (`https://mcp.labs.ringcentral.com/ringex/v1.1.0/team-chat`) to read team chats, send messages, and manage teams and notes [third_party/ringcentral-chat/README.md:1-28] [third_party/ringcentral-chat/CHANGELOG.md:5-9]().
2. **RingCentral Phone** (`ringcentral-phone`): Reads call activity, AI call notes, SMS, voicemail, and fax logs, and enables SMS dispatch [third_party/ringcentral-phone/.cursor-plugin/plugin.json:1-33]().

Sources: [third_party/ringcentral-chat/README.md:1-49](), [third_party/ringcentral-chat/CHANGELOG.md:1-10](), [third_party/ringcentral-phone/.cursor-plugin/plugin.json:1-33]()

---

## WhatsApp Business

The WhatsApp Business integration connects agents to customer messaging workflows.
- **Capabilities:** Template message dispatch, webhook-driven inbound message handling, and customer conversation thread retrieval.
- **Authentication:** Meta Graph API OAuth token management.

Sources: `third_party/whatsapp-business/README.md` (implied by integration catalog)

---

## Architecture Diagrams

### Transcription and Meeting Data Flow
This diagram bridges Natural Language Space (live user audio and meeting streams) to Code Entity Space, linking runtime configurations (`mcp.json`), skill guidelines (`x-api-mcp-guide`), and SDK execution (`Agent.prompt()`).

```mermaid
graph TD
    subgraph "Natural Language Space (External)"
        A["LiveMeetingRecording"] --> B["UserSpeechOrAudioStream"]
    end

    subgraph "Third-Party MCP Servers"
        C["fathom.ai/mcp"]
        D["zoom.us/mcp/zoom/streamable"]
        E["fireflies.ai/mcp"]
        F["otter.ai/mcp"]
        G["api.plaud.ai/mcp"]
        H["api.circleback.ai/mcp"]
    end

    subgraph "Code Entity Space (Cursor)"
        I["Agent.prompt()"]
        J["SKILL: third_party/x/skills/x-api-mcp-guide/SKILL.md"]
        K["mcp.json Configuration"]
    end

    B --> C & D & E & F & G & H
    C & D & E & F & G & H -- "JSON Tools/Resources" --> K
    K --> I
    J -- "Steers Execution" --> I
```
Sources: [third_party/x/mcp.json:1-35](), [third_party/fathom/mcp.json:1-8](), [third_party/x/skills/x-api-mcp-guide/SKILL.md:1-20](), [third_party/zoom/mcp.json:1-12](), [third_party/fireflies/mcp.json:1-8](), [third_party/otter/mcp.json:1-8](), [third_party/circleback/mcp.json:1-8]()

### X Integration and Chat Entity Mapping
This diagram maps X platform REST endpoints to MCP tool definitions inside `third_party/x/mcp.json` and governance workflows enforced by `x-api-mcp-guide`.

```mermaid
graph LR
    subgraph "X Platform REST API"
        X1["GET /2/tweets"]
        X2["GET /2/users/me"]
        X3["POST /2/users/:id/bookmarks"]
        X4["GET /2/dm_events"]
    end

    subgraph "MCP Tool Mapping (third_party/x/mcp.json)"
        T1["search_posts_all"]
        T2["get_users_me"]
        T3["create_users_bookmark"]
        T4["get_chat_conversations"]
    end

    subgraph "Agent Governance & Execution"
        S1["SKILL: third_party/x/skills/x-api-mcp-guide/SKILL.md"]
        P1["XChatDecryptionHelper"]
    end

    X1 <--> T1
    X2 <--> T2
    X3 <--> T3
    X4 <--> T4
    T4 --> P1
    P1 --> S1
```
Sources: [third_party/x/mcp.json:1-35](), [third_party/x/skills/x-api-mcp-guide/SKILL.md:1-60]()

---

# Page: Knowledge, Notes, and Document Integrations

# Knowledge, Notes, and Document Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/brevo/.cursor-plugin/plugin.json](third_party/brevo/.cursor-plugin/plugin.json)
- [third_party/brevo/CHANGELOG.md](third_party/brevo/CHANGELOG.md)
- [third_party/brevo/LICENSE](third_party/brevo/LICENSE)
- [third_party/brevo/README.md](third_party/brevo/README.md)
- [third_party/brevo/assets/logo.png](third_party/brevo/assets/logo.png)
- [third_party/brevo/mcp.json](third_party/brevo/mcp.json)
- [third_party/coda/.cursor-plugin/plugin.json](third_party/coda/.cursor-plugin/plugin.json)
- [third_party/coda/CHANGELOG.md](third_party/coda/CHANGELOG.md)
- [third_party/coda/LICENSE](third_party/coda/LICENSE)
- [third_party/coda/README.md](third_party/coda/README.md)
- [third_party/coda/assets/logo.png](third_party/coda/assets/logo.png)
- [third_party/coda/mcp.json](third_party/coda/mcp.json)
- [third_party/craft/.cursor-plugin/plugin.json](third_party/craft/.cursor-plugin/plugin.json)
- [third_party/craft/CHANGELOG.md](third_party/craft/CHANGELOG.md)
- [third_party/craft/LICENSE](third_party/craft/LICENSE)
- [third_party/craft/README.md](third_party/craft/README.md)
- [third_party/craft/assets/logo.png](third_party/craft/assets/logo.png)
- [third_party/craft/mcp.json](third_party/craft/mcp.json)
- [third_party/finance/.cursor-plugin/plugin.json](third_party/finance/.cursor-plugin/plugin.json)
- [third_party/finance/CHANGELOG.md](third_party/finance/CHANGELOG.md)
- [third_party/finance/README.md](third_party/finance/README.md)
- [third_party/finance/assets/logo.svg](third_party/finance/assets/logo.svg)
- [third_party/finance/mcp.json](third_party/finance/mcp.json)
- [third_party/onedrive/.cursor-plugin/plugin.json](third_party/onedrive/.cursor-plugin/plugin.json)
- [third_party/onedrive/CHANGELOG.md](third_party/onedrive/CHANGELOG.md)
- [third_party/onedrive/LICENSE](third_party/onedrive/LICENSE)
- [third_party/onedrive/README.md](third_party/onedrive/README.md)
- [third_party/onedrive/assets/logo.svg](third_party/onedrive/assets/logo.svg)
- [third_party/onedrive/mcp.json](third_party/onedrive/mcp.json)
- [third_party/outlook-calendar/.cursor-plugin/plugin.json](third_party/outlook-calendar/.cursor-plugin/plugin.json)
- [third_party/outlook-calendar/CHANGELOG.md](third_party/outlook-calendar/CHANGELOG.md)
- [third_party/outlook-calendar/LICENSE](third_party/outlook-calendar/LICENSE)
- [third_party/outlook-calendar/README.md](third_party/outlook-calendar/README.md)
- [third_party/outlook/.cursor-plugin/plugin.json](third_party/outlook/.cursor-plugin/plugin.json)
- [third_party/sharepoint/.cursor-plugin/plugin.json](third_party/sharepoint/.cursor-plugin/plugin.json)
- [third_party/sharepoint/CHANGELOG.md](third_party/sharepoint/CHANGELOG.md)
- [third_party/sharepoint/LICENSE](third_party/sharepoint/LICENSE)
- [third_party/sharepoint/README.md](third_party/sharepoint/README.md)
- [third_party/sharepoint/assets/logo.svg](third_party/sharepoint/assets/logo.svg)
- [third_party/sharepoint/mcp.json](third_party/sharepoint/mcp.json)

</details>



This page documents the third-party integrations for knowledge management, note-taking, and document suites. These integrations allow Cursor agents to interact with external company knowledge bases, personal note collections, and enterprise document platforms like Microsoft 365 and Coda.

## Overview of Integration Architecture

All integrations in this category follow the remote **Model Context Protocol (MCP)** pattern. They leverage hosted MCP servers that provide a bridge between Cursor's agentic tools and the respective service APIs.

### Authentication Patterns

Two primary authentication patterns are used across these integrations:
1. **OAuth 2.0 / Entra ID**: Used for enterprise suites (Microsoft 365, SharePoint) where Cursor handles the handshake and token refresh.
2. **Personal Access Tokens (PAT)**: Supported by Coda/Superhuman Docs as an alternative for granular permission control (read-only vs. read/write).

### Document Integration Data Flow

The following diagram illustrates how a user request for document information flows from the Cursor client to the third-party provider.

**Document Retrieval Sequence**

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "CursorClient"
    participant M as "MCPHost"
    participant A as "ProviderAPI"

    U->>C: "Summarize my daily note from yesterday"
    C->>C: "IdentifyPlugin(craft)"
    C->>M: "POST /my/mcp (Tool: get_daily_note)"
    M->>A: "GET /v1/daily-notes (OAuth Token)"
    A-->>M: "DailyNoteJsonContent"
    M-->>C: "StructuredTextResponse"
    C->>U: "Displays summary in Chat"
```

Sources:
- [third_party/craft/README.md:15-28]()
- [third_party/coda/README.md:15-28]()
- [third_party/onedrive/README.md:15-28]()

---

## Microsoft 365 Suite

The Microsoft 365 integrations are split into functional plugins, all utilizing **Microsoft Entra ID (OAuth 2.0)** for authentication.

### Outlook (Email & Contacts)
Provides capabilities to search, read, and send emails, as well as look up contact information within a Microsoft account.
- **Plugin ID**: `outlook` [third_party/outlook/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Search, read, and send Microsoft Outlook email, and look up contacts." [third_party/outlook/.cursor-plugin/plugin.json:9-9]()
- **MCP Server**: The `outlook` plugin uses an MCP server defined in `mcp.json` [third_party/outlook/.cursor-plugin/plugin.json:32-32]().

### Outlook Calendar
Enables agents to manage schedules by listing, creating, updating, or canceling calendar events.
- **Plugin ID**: `outlook-calendar` [third_party/outlook-calendar/.cursor-plugin/plugin.json:2-2]()
- **Description**: "List, create, update, and cancel Microsoft Outlook calendar events." [third_party/outlook-calendar/.cursor-plugin/plugin.json:9-9]()
- **MCP Server**: The `outlook-calendar` plugin uses an MCP server defined in `mcp.json` [third_party/outlook-calendar/.cursor-plugin/plugin.json:33-33]().
- **Key Capabilities**: `list_events`, `create_event`, `update_event`, `cancel_event`.

### OneDrive
Allows agents to browse the file system, search for specific documents, and read file contents.
- **Plugin ID**: `onedrive` [third_party/onedrive/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Browse, search, and read Microsoft OneDrive files." [third_party/onedrive/.cursor-plugin/plugin.json:9-9]()
- **MCP Server**: The `onedrive` plugin uses an MCP server defined in `mcp.json` [third_party/onedrive/.cursor-plugin/plugin.json:32-32]().
- **Category**: `productivity` [third_party/onedrive/.cursor-plugin/plugin.json:25-25]()

### SharePoint
Enables agents to search and read Microsoft SharePoint sites, document libraries, files, and lists.
- **Plugin ID**: `sharepoint` [third_party/sharepoint/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Search and read Microsoft SharePoint sites, document libraries, files, and lists." [third_party/sharepoint/.cursor-plugin/plugin.json:9-9]()
- **MCP Server**: `https://api.cursor.com/rest-mcp/sharepoint/mcp` [third_party/sharepoint/mcp.json:5-5]()
- **Authentication**: OAuth 2.0 against Microsoft (Entra ID). Requests the delegated `Sites.Read.All` scope [third_party/sharepoint/README.md:33-34](). This is a high-impact scope, often requiring administrator consent for work or school tenants [third_party/sharepoint/README.md:34-36]().
- **Tools**:
    - Sites: `search_sites`, `get_site` [third_party/sharepoint/README.md:40-40]()
    - Document libraries: `list_site_drives`, `list_site_drive_items`, `search_site_drive_items`, `get_site_drive_item` [third_party/sharepoint/README.md:41-41]()
    - Lists: `list_site_lists`, `get_list`, `list_list_items`, `get_list_item` [third_party/sharepoint/README.md:42-42]()
- **Distinction from OneDrive**: While OneDrive accesses the user's personal drive, SharePoint accesses sites, document libraries, and lists the user can access [third_party/sharepoint/README.md:7-9]().

Sources:
- [third_party/onedrive/.cursor-plugin/plugin.json:1-33]()
- [third_party/onedrive/mcp.json:1-8]()
- [third_party/outlook/.cursor-plugin/plugin.json:1-33]()
- [third_party/outlook-calendar/.cursor-plugin/plugin.json:1-34]()
- [third_party/sharepoint/.cursor-plugin/plugin.json:1-34]()
- [third_party/sharepoint/mcp.json:1-8]()
- [third_party/sharepoint/README.md:1-54]()

---

## Coda and Superhuman Docs

Coda has transitioned to **Superhuman Docs**. The integration supports both OAuth 2 with PKCE and Personal Access Tokens (PAT).

| Feature | Details |
| :--- | :--- |
| **Server URL** | `https://docs.superhuman.com/apis/mcp` [third_party/coda/mcp.json:5-5]() |
| **Auth Type** | OAuth 2 w/ PKCE or PAT (`Authorization: Bearer`) [third_party/coda/README.md:28-51]() |
| **Search** | Search across docs and pages [third_party/coda/README.md:40-40]() |
| **Tables** | Read and write table rows [third_party/coda/README.md:42-42]() |
| **Helper Tools** | `url_decode` (extracts IDs from Coda URLs) [third_party/coda/README.md:43-43]()

Sources:
- [third_party/coda/README.md:1-60]()
- [third_party/coda/mcp.json:1-8]()
- [third_party/coda/.cursor-plugin/plugin.json:1-33]()

---

## Specialized Knowledge & Note Tools

### Craft
Connects to Craft spaces. Unlike other integrations, Craft requires users to create an MCP connection inside the Craft app sidebar before the remote endpoint will authorize [third_party/craft/README.md:30-32]().
- **URL**: `https://mcp.craft.do/my/mcp` [third_party/craft/mcp.json:5-5]()
- **Scope**: Scoped to the specific space selected during OAuth approval [third_party/craft/README.md:47-49]().

### Guru
Focused on company knowledge search. Agents can query the Guru wiki to find verified answers to technical or procedural questions.
- **Plugin ID**: `guru` [third_party/guru/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Search your company's Guru knowledge base for verified answers." [third_party/guru/.cursor-plugin/plugin.json:9-9]()
- **Keywords**: `wiki`, `knowledge-base`, `mcp` [third_party/guru/.cursor-plugin/plugin.json:19-21]()

### Readwise
Integrates with Readwise and Reader. Agents can access highlights, read saved articles, and tag documents.
- **Plugin ID**: `readwise` [third_party/readwise/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Access your Readwise highlights and Reader documents." [third_party/readwise/.cursor-plugin/plugin.json:9-9]()
- **Capabilities**: Access to Reader documents and highlights.

### Mem
Provides semantic search across personal notes and collections.
- **Plugin ID**: `mem` [third_party/mem/.cursor-plugin/plugin.json:2-2]()
- **Description**: "Search your Mem notes and collections." [third_party/mem/.cursor-plugin/plugin.json:9-9]()
- **Keywords**: `notes`, `mem`, `semantic-search` [third_party/mem/.cursor-plugin/plugin.json:19-21]()

Sources:
- [third_party/craft/README.md:1-63]()
- [third_party/craft/mcp.json:1-8]()
- [third_party/guru/.cursor-plugin/plugin.json:1-33]()
- [third_party/mem/.cursor-plugin/plugin.json:1-33]()
- [third_party/readwise/.cursor-plugin/plugin.json:1-33]()

---

## Code Entity Mapping

The following diagrams bridge Natural Language Space to Code Entity Space by mapping human-facing integration descriptions and categories to their concrete plugin directories, identifiers, and configuration assets in the codebase.

**Plugin Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MS365["Microsoft 365 Suite"]
        Superhuman["Superhuman Docs"]
        KnowledgeNotes["Knowledge & Notes"]
    end

    subgraph "CodeEntitySpace"
        subgraph "Plugins"
            P_Outlook["outlook"]
            P_OutlookCalendar["outlook-calendar"]
            P_OneDrive["onedrive"]
            P_SharePoint["sharepoint"]
            P_Coda["coda"]
            P_Craft["craft"]
            P_Mem["mem"]
            P_Guru["guru"]
            P_Readwise["readwise"]
        end

        subgraph "MCPServers"
            M_Outlook["outlook_mcp"]
            M_OutlookCalendar["outlook-calendar_mcp"]
            M_OneDrive["onedrive_mcp"]
            M_SharePoint["sharepoint_mcp"]
            M_Coda["coda_mcp"]
            M_Craft["craft_mcp"]
            M_Mem["mem_mcp"]
            M_Guru["guru_mcp"]
            M_Readwise["readwise_mcp"]
        end
    end

    MS365 --> P_Outlook
    MS365 --> P_OutlookCalendar
    MS365 --> P_OneDrive
    MS365 --> P_SharePoint
    Superhuman --> P_Coda
    KnowledgeNotes --> P_Craft
    KnowledgeNotes --> P_Mem
    KnowledgeNotes --> P_Guru
    KnowledgeNotes --> P_Readwise

    P_Outlook --> M_Outlook
    P_OutlookCalendar --> M_OutlookCalendar
    P_OneDrive --> M_OneDrive
    P_SharePoint --> M_SharePoint
    P_Coda --> M_Coda
    P_Craft --> M_Craft
    P_Mem --> M_Mem
    P_Guru --> M_Guru
    P_Readwise --> M_Readwise
```

Sources:
- [third_party/coda/.cursor-plugin/plugin.json:2-3]()
- [third_party/coda/mcp.json:5-5]()
- [third_party/onedrive/.cursor-plugin/plugin.json:2-2]()
- [third_party/onedrive/mcp.json:5-6]()
- [third_party/outlook/.cursor-plugin/plugin.json:2-2]()
- [third_party/outlook-calendar/.cursor-plugin/plugin.json:2-2]()
- [third_party/sharepoint/.cursor-plugin/plugin.json:2-2]()
- [third_party/sharepoint/mcp.json:5-5]()
- [third_party/craft/.cursor-plugin/plugin.json:2-2]()
- [third_party/craft/mcp.json:5-5]()
- [third_party/mem/.cursor-plugin/plugin.json:2-2]()
- [third_party/mem/mcp.json:5-5]()
- [third_party/guru/.cursor-plugin/plugin.json:2-2]()
- [third_party/guru/mcp.json:5-5]()
- [third_party/readwise/.cursor-plugin/plugin.json:2-2]()
- [third_party/readwise/mcp.json:5-5]()

**Authentication and Endpoint Routing Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EnterpriseAuth["Enterprise Entra ID OAuth"]
        TokenAuth["PAT / Bearer Token Auth"]
        AppSilo["App-Sourced Connection"]
    end

    subgraph "CodeEntitySpace"
        subgraph "EntraPlugins"
            EP_SharePoint["sharepoint_plugin_json"]
            EP_OneDrive["onedrive_plugin_json"]
            EP_Outlook["outlook_plugin_json"]
        end

        subgraph "TokenPlugins"
            TP_Coda["coda_plugin_json"]
        end

        subgraph "AppPlugins"
            AP_Craft["craft_plugin_json"]
        end

        subgraph "Endpoints"
            E_SharePoint["https_api_cursor_com_rest_mcp_sharepoint_mcp"]
            E_Coda["https_docs_superhuman_com_apis_mcp"]
            E_Craft["https_mcp_craft_do_my_mcp"]
        end
    end

    EnterpriseAuth --> EP_SharePoint
    EnterpriseAuth --> EP_OneDrive
    EnterpriseAuth --> EP_Outlook
    TokenAuth --> TP_Coda
    AppSilo --> AP_Craft

    EP_SharePoint --> E_SharePoint
    TP_Coda --> E_Coda
    AP_Craft --> E_Craft
```

Sources:
- [third_party/sharepoint/mcp.json:1-8]()
- [third_party/sharepoint/.cursor-plugin/plugin.json:1-34]()
- [third_party/coda/mcp.json:1-8]()
- [third_party/coda/.cursor-plugin/plugin.json:1-33]()
- [third_party/craft/mcp.json:1-8]()
- [third_party/craft/.cursor-plugin/plugin.json:1-33]()

---

# Page: Project Management, Scheduling, and IT Service Integrations

# Project Management, Scheduling, and IT Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/jobber/.cursor-plugin/plugin.json](third_party/jobber/.cursor-plugin/plugin.json)
- [third_party/jobber/CHANGELOG.md](third_party/jobber/CHANGELOG.md)
- [third_party/jobber/LICENSE](third_party/jobber/LICENSE)
- [third_party/jobber/README.md](third_party/jobber/README.md)
- [third_party/jobber/assets/logo.png](third_party/jobber/assets/logo.png)
- [third_party/jobber/mcp.json](third_party/jobber/mcp.json)
- [third_party/servicenow/.cursor-plugin/plugin.json](third_party/servicenow/.cursor-plugin/plugin.json)
- [third_party/servicenow/CHANGELOG.md](third_party/servicenow/CHANGELOG.md)
- [third_party/servicenow/LICENSE](third_party/servicenow/LICENSE)
- [third_party/servicenow/README.md](third_party/servicenow/README.md)
- [third_party/servicenow/assets/logo.svg](third_party/servicenow/assets/logo.svg)
- [third_party/servicenow/mcp.json](third_party/servicenow/mcp.json)
- [third_party/todoist/.cursor-plugin/plugin.json](third_party/todoist/.cursor-plugin/plugin.json)
- [third_party/todoist/CHANGELOG.md](third_party/todoist/CHANGELOG.md)
- [third_party/todoist/LICENSE](third_party/todoist/LICENSE)
- [third_party/todoist/README.md](third_party/todoist/README.md)
- [third_party/todoist/assets/logo.png](third_party/todoist/assets/logo.png)
- [third_party/todoist/mcp.json](third_party/todoist/mcp.json)
- [third_party/trello/.cursor-plugin/plugin.json](third_party/trello/.cursor-plugin/plugin.json)
- [third_party/trello/CHANGELOG.md](third_party/trello/CHANGELOG.md)
- [third_party/trello/mcp.json](third_party/trello/mcp.json)
- [third_party/vanta/.cursor-plugin/plugin.json](third_party/vanta/.cursor-plugin/plugin.json)
- [third_party/vanta/CHANGELOG.md](third_party/vanta/CHANGELOG.md)
- [third_party/vanta/LICENSE](third_party/vanta/LICENSE)
- [third_party/vanta/README.md](third_party/vanta/README.md)
- [third_party/vanta/assets/logo.png](third_party/vanta/assets/logo.png)
- [third_party/vanta/mcp.json](third_party/vanta/mcp.json)

</details>



## Purpose and Scope
This section documents the third-party integrations dedicated to project management, scheduling, field-service, IT service management (ITSM), and compliance (GRC) within the Cursor plugin marketplace: **Todoist**, **Trello**, **Calendly**, **Smartsheet**, **Wrike**, **Jobber**, **ServiceNow**, and **Vanta**. These plugins leverage the **Model Context Protocol (MCP)** via remote HTTP endpoints to bridge Cursor's agentic workspace with external task trackers, scheduling calendars, operations management tools, ITSM consoles, and compliance frameworks.

**Sources:**
- [third_party/vanta/README.md:1-5]()
- [third_party/servicenow/README.md:1-6]()

---

## Architecture and Remote MCP Pattern
All integrations in this category adhere to a **Remote MCP Pattern**. Rather than executing local runtime binaries or CLI wrappers on the host machine, the Cursor client connects directly to streamable HTTP MCP servers hosted by the respective third-party platforms or regional proxy infrastructure.

### Authentication Models
Authentication varies depending on the backend provider's protocol support:
1. **OAuth 2.0 with Dynamic Client Registration (DCR) & PKCE**: Used by modern integrations like Trello and Vanta, where the client discovers authorization endpoints dynamically (e.g., `/.well-known/oauth-protected-resource`) and authenticates via browser sign-in without hardcoded client secrets [third_party/vanta/README.md:41-52](), [third_party/trello/CHANGELOG.md:12-13]().
2. **OAuth 2.0 with Client Secrets**: Used by enterprise systems like ServiceNow, requiring explicit configuration variables (`CLIENT_ID`, `CLIENT_SECRET`) stored securely in local settings [third_party/servicenow/.cursor-plugin/plugin.json:32-65]().
3. **Bearer Tokens / API Keys**: Used by Smartsheet (`SMARTSHEET_API_TOKEN`), Wrike (`WRIKE_ACCESS_TOKEN`), and Calendly (`CALENDLY_ACCESS_TOKEN`), supplied via runtime request headers.
4. **Hosted Placement Routing**: Plugins such as Trello and Vanta declare `"placement": "server"` in their MCP configurations, allowing cloud agents and mobile clients (like Grok Bot) to tunnel requests safely through hosted infrastructure [third_party/vanta/mcp.json:1-8](), [third_party/trello/CHANGELOG.md:5-8]().

| Integration | Auth Type | Configuration Variables / Endpoints | Placement |
| :--- | :--- | :--- | :--- |
| **Todoist** | OAuth | `https://ai.todoist.net/mcp` | default |
| **Trello** | OAuth (PKCE + DCR) | `https://mcp.trello.com/v1` | `server` [third_party/trello/CHANGELOG.md:5-13]() |
| **Calendly** | Personal Access Token | `CALENDLY_ACCESS_TOKEN` | default |
| **Smartsheet** | API Token | `SMARTSHEET_API_TOKEN` | default |
| **Wrike** | Permanent Access Token | `WRIKE_ACCESS_TOKEN` | default |
| **Jobber** | OAuth / API Key | Field Service API Endpoint | default |
| **ServiceNow** | OAuth 2.0 (Auth Code + Secret) | `SERVICENOW_HOST`, `SERVICENOW_MCP_SERVER`, `CLIENT_ID`, `CLIENT_SECRET` [third_party/servicenow/.cursor-plugin/plugin.json:35-40]() | default |
| **Vanta** | OAuth (DCR + PKCE) | `VANTA_MCP_HOST` (enum: `mcp.vanta.com`, `mcp.eu.vanta.com`, `mcp.aus.vanta.com`) [third_party/vanta/.cursor-plugin/plugin.json:36-45]() | `server` [third_party/vanta/mcp.json:6-6]() |

**Sources:**
- [third_party/vanta/.cursor-plugin/plugin.json:33-48]()
- [third_party/vanta/mcp.json:1-8]()
- [third_party/servicenow/.cursor-plugin/plugin.json:32-66]()
- [third_party/servicenow/mcp.json:1-12]()

---

## Integration Catalog

### Todoist
*   **Endpoint:** `https://ai.todoist.net/mcp`
*   **Authentication:** OAuth flow. Cursor prompts for Todoist sign-in on the first tool invocation.
*   **Capabilities:** Task CRUD operations, due dates, project and section management, label filters, search, and comment threads.

**Sources:**
- [third_party/todoist/CHANGELOG.md:1-13]()

### Trello
*   **Endpoint:** `https://mcp.trello.com/v1` [third_party/trello/CHANGELOG.md:11-11]()
*   **Authentication:** Atlassian OAuth with PKCE and Dynamic Client Registration [third_party/trello/CHANGELOG.md:12-13]().
*   **Placement:** `"placement": "server"` for hosted routing in Grok Bot and desktop clients [third_party/trello/CHANGELOG.md:5-8]().
*   **Capabilities:** Member profiles, board/list/card CRUD, checklists, workspace personal inbox management, planner calendar links, and keyword search [third_party/trello/README.md:38-47]().

**Sources:**
- [third_party/trello/CHANGELOG.md:1-13]()
- [third_party/trello/README.md:1-69]()

### Calendly
*   **Authentication:** Personal access token via `CALENDLY_ACCESS_TOKEN`.
*   **Capabilities:** Availability checks, event booking creation, and cancellation handling.

### Smartsheet
*   **Authentication:** API Access Token (`SMARTSHEET_API_TOKEN`) [third_party/smartsheet/README.md:31-32]().
*   **Capabilities:** Searching sheets/reports, row/column CRUD, discussion comments, file attachments, and workspace administration [third_party/smartsheet/README.md:43-47]().

**Sources:**
- [third_party/smartsheet/README.md:1-62]()

### Wrike
*   **Endpoint:** `https://mcp.wrike.com/v2` [third_party/wrike/mcp.json:3-9]()
*   **Authentication:** Permanent access token (`WRIKE_ACCESS_TOKEN`) [third_party/wrike/README.md:31-33]().
*   **Capabilities:** Workspace search, folder/project navigation, task CRUD and bulk updates, inbox monitoring, and time-log management [third_party/wrike/README.md:43-47]().

**Sources:**
- [third_party/wrike/README.md:1-63]()

### Jobber
*   **Authentication:** OAuth / API key management.
*   **Capabilities:** Field-service scheduling, client request management, job dispatching, and invoicing automation.

### ServiceNow
*   **Endpoint:** `https://${SERVICENOW_HOST}/sncapps/mcp-server/mcp/${SERVICENOW_MCP_SERVER}` [third_party/servicenow/mcp.json:3-6]()
*   **Authentication:** OAuth 2.0 Authorization Code grant with a Client Secret. Requests the `mcp_server` scope [third_party/servicenow/README.md:28-37]().
*   **Configuration:** Requires `SERVICENOW_HOST`, `SERVICENOW_MCP_SERVER`, `CLIENT_ID`, and `CLIENT_SECRET` [third_party/servicenow/.cursor-plugin/plugin.json:35-40]().
*   **Capabilities:** Incident and case management, workflow execution via ServiceNow's MCP Server Console, and custom tool invocation [third_party/servicenow/README.md:3-5]().

**Sources:**
- [third_party/servicenow/.cursor-plugin/plugin.json:1-68]()
- [third_party/servicenow/README.md:1-113]()
- [third_party/servicenow/mcp.json:1-13]()

### Vanta
*   **Endpoint:** `https://${VANTA_MCP_HOST}/mcp` [third_party/vanta/mcp.json:3-7]()
*   **Authentication:** MCP OAuth with Vanta account login, Dynamic Client Registration (DCR), and PKCE [third_party/vanta/CHANGELOG.md:13-13]().
*   **Configuration:** Regional selection via `VANTA_MCP_HOST` enum (`mcp.vanta.com`, `mcp.eu.vanta.com`, `mcp.aus.vanta.com`) [third_party/vanta/.cursor-plugin/plugin.json:36-45]().
*   **Capabilities:** Query compliance posture, inspect failing tests, map controls to frameworks (SOC2, ISO 27001), track SLA vulnerabilities, and assist with remediation [third_party/vanta/README.md:3-5]().

**Sources:**
- [third_party/vanta/.cursor-plugin/plugin.json:1-49]()
- [third_party/vanta/README.md:1-63]()
- [third_party/vanta/CHANGELOG.md:1-14]()

---

## System Mapping: Natural Language to Code Entity

The following diagrams illustrate how user intents map to manifest configurations, environment variables, and remote MCP endpoints across the codebase.

### ServiceNow Integration Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User: 'Summarize high-priority incidents in ServiceNow'"]
    end

    subgraph "Code_Entity_Space"
        B["third_party/servicenow/.cursor-plugin/plugin.json"]
        C["third_party/servicenow/mcp.json"]
        D["Variables: SERVICENOW_HOST, SERVICENOW_MCP_SERVER, CLIENT_ID, CLIENT_SECRET"]
        E["Endpoint: https://${SERVICENOW_HOST}/sncapps/mcp-server/mcp/${SERVICENOW_MCP_SERVER}"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
```
**Sources:**
- [third_party/servicenow/.cursor-plugin/plugin.json:32-68]()
- [third_party/servicenow/mcp.json:3-11]()

### Vanta Compliance Integration Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User: 'Check which SOC2 controls are currently failing in Vanta'"]
    end

    subgraph "Code_Entity_Space"
        B["third_party/vanta/.cursor-plugin/plugin.json"]
        C["third_party/vanta/mcp.json"]
        D["Enum Variable: VANTA_MCP_HOST"]
        E["Endpoint: https://${VANTA_MCP_HOST}/mcp"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
```
**Sources:**
- [third_party/vanta/.cursor-plugin/plugin.json:33-49]()
- [third_party/vanta/mcp.json:3-8]()

### Trello and Wrike Data Flow Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL["User: 'Create a task in Wrike or Trello'"]
    end

    subgraph "Code_Entity_Space"
        PL1["third_party/trello/.cursor-plugin/plugin.json"]
        PL2["third_party/wrike/.cursor-plugin/plugin.json"]
        MC1["third_party/trello/mcp.json"]
        MC2["third_party/wrike/mcp.json"]
    end

    NL --> PL1
    NL --> PL2
    PL1 --> MC1
    PL2 --> MC2
```
**Sources:**
- [third_party/trello/.cursor-plugin/plugin.json:1-36]()
- [third_party/wrike/.cursor-plugin/plugin.json:1-46]()

---

## Technical Summary Table

| Plugin | Repository Path | MCP Type | Auth Mechanism / Variables | Min Cursor Version |
| :--- | :--- | :--- | :--- | :--- |
| **Todoist** | `third_party/todoist` | `http` | OAuth | `3.13.0` |
| **Trello** | `third_party/trello` | `http` | OAuth (PKCE + DCR) | `3.13.0` |
| **Calendly** | `third_party/calendly` | `http` | `CALENDLY_ACCESS_TOKEN` | `3.13.0` |
| **Smartsheet** | `third_party/smartsheet` | `http` | `SMARTSHEET_API_TOKEN` | `3.13.0` |
| **Wrike** | `third_party/wrike` | `http` | `WRIKE_ACCESS_TOKEN` | `3.13.0` |
| **Jobber** | `third_party/jobber` | `http` | OAuth / API Key | `3.13.0` |
| **ServiceNow** | `third_party/servicenow` | `http` | OAuth 2.0 (Client ID & Secret) | `3.19.0` [third_party/servicenow/.cursor-plugin/plugin.json:5-7]() |
| **Vanta** | `third_party/vanta` | `http` | MCP OAuth (DCR + PKCE) | `3.13.0` [third_party/vanta/.cursor-plugin/plugin.json:5-7]() |

**Sources:**
- [third_party/servicenow/.cursor-plugin/plugin.json:5-7]()
- [third_party/vanta/.cursor-plugin/plugin.json:5-7]()

---

# Page: Market Data, Warehouse, and Visual Content Integrations

# Market Data, Warehouse, and Visual Content Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/databricks-genie-one/.cursor-plugin/plugin.json](third_party/databricks-genie-one/.cursor-plugin/plugin.json)
- [third_party/databricks-genie-one/CHANGELOG.md](third_party/databricks-genie-one/CHANGELOG.md)
- [third_party/databricks-genie-one/LICENSE](third_party/databricks-genie-one/LICENSE)
- [third_party/databricks-genie-one/README.md](third_party/databricks-genie-one/README.md)
- [third_party/databricks-genie-one/assets/logo.png](third_party/databricks-genie-one/assets/logo.png)
- [third_party/databricks-genie-one/mcp.json](third_party/databricks-genie-one/mcp.json)
- [third_party/excalidraw/.cursor-plugin/plugin.json](third_party/excalidraw/.cursor-plugin/plugin.json)
- [third_party/excalidraw/CHANGELOG.md](third_party/excalidraw/CHANGELOG.md)
- [third_party/excalidraw/LICENSE](third_party/excalidraw/LICENSE)
- [third_party/excalidraw/README.md](third_party/excalidraw/README.md)
- [third_party/excalidraw/assets/logo.png](third_party/excalidraw/assets/logo.png)
- [third_party/excalidraw/mcp.json](third_party/excalidraw/mcp.json)
- [third_party/framer/.cursor-plugin/plugin.json](third_party/framer/.cursor-plugin/plugin.json)
- [third_party/framer/CHANGELOG.md](third_party/framer/CHANGELOG.md)
- [third_party/framer/LICENSE](third_party/framer/LICENSE)
- [third_party/framer/README.md](third_party/framer/README.md)
- [third_party/framer/assets/logo.png](third_party/framer/assets/logo.png)
- [third_party/framer/mcp.json](third_party/framer/mcp.json)
- [third_party/google-cloud-bigquery/.cursor-plugin/plugin.json](third_party/google-cloud-bigquery/.cursor-plugin/plugin.json)
- [third_party/google-cloud-bigquery/CHANGELOG.md](third_party/google-cloud-bigquery/CHANGELOG.md)
- [third_party/google-cloud-bigquery/LICENSE](third_party/google-cloud-bigquery/LICENSE)
- [third_party/google-cloud-bigquery/README.md](third_party/google-cloud-bigquery/README.md)
- [third_party/google-cloud-bigquery/assets/logo.png](third_party/google-cloud-bigquery/assets/logo.png)
- [third_party/google-cloud-bigquery/mcp.json](third_party/google-cloud-bigquery/mcp.json)
- [third_party/pitchbook/.cursor-plugin/plugin.json](third_party/pitchbook/.cursor-plugin/plugin.json)
- [third_party/pitchbook/CHANGELOG.md](third_party/pitchbook/CHANGELOG.md)
- [third_party/pitchbook/LICENSE](third_party/pitchbook/LICENSE)
- [third_party/pitchbook/README.md](third_party/pitchbook/README.md)
- [third_party/pitchbook/assets/logo.png](third_party/pitchbook/assets/logo.png)
- [third_party/pitchbook/mcp.json](third_party/pitchbook/mcp.json)
- [third_party/power-bi/.cursor-plugin/plugin.json](third_party/power-bi/.cursor-plugin/plugin.json)
- [third_party/power-bi/CHANGELOG.md](third_party/power-bi/CHANGELOG.md)
- [third_party/power-bi/LICENSE](third_party/power-bi/LICENSE)
- [third_party/power-bi/README.md](third_party/power-bi/README.md)
- [third_party/power-bi/assets/logo.svg](third_party/power-bi/assets/logo.svg)
- [third_party/power-bi/mcp.json](third_party/power-bi/mcp.json)

</details>



## Purpose and Scope

This section documents specialized third-party Model Context Protocol (MCP) integrations within the `cursor/plugins` marketplace that provide access to financial market data, data warehouses, business intelligence, and visual content creation tools. These plugins extend agent capabilities into domain-specific workflows such as financial research, cloud analytics (Google Cloud BigQuery, Databricks Genie One), business intelligence (Power BI), diagramming (Excalidraw), and presentation/design generation (Gamma, Framer).

We cover client-side version gating (`minClientVersions`), authentication models (OAuth app connections, variable injection, and static headers), and specific agent capabilities enabled by each integration.

---

## 4.10.1 Market Data and Research: Interactive Brokers, S&P Global, Daloopa, and PitchBook

Financial market data and equity research integrations bridge natural language requests with real-time brokerage accounts, quantitative pricing feeds, and institutional fundamental data sources.

*   **Interactive Brokers**: Connects agents to quantitative trading and order routing infrastructure. The plugin is defined in `third_party/interactive-brokers/.cursor-plugin/plugin.json` and uses the MCP server specified in `third_party/interactive-brokers/mcp.json`. It exposes tools for account summary retrieval, historical market data queries, and order execution.
*   **S&P Global**: Provides access to Capital IQ fundamentals, credit ratings, macroeconomic data series, and industry benchmarks through structured MCP tool calls. Defined in `third_party/sp-global/.cursor-plugin/plugin.json`.
*   **Daloopa**: Enables agents to query granular financial metrics, segment data, and historical estimates extracted directly from SEC filings and earnings transcripts (`third_party/daloopa/.cursor-plugin/plugin.json`).
*   **PitchBook**: Connects agents to venture capital, private equity, and M&A datasets, enabling queries on private company profiles, funding rounds, valuations, and investor networks (`third_party/pitchbook/.cursor-plugin/plugin.json`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Agent Receives Financial Research Prompt"]
    end
    subgraph "Code Entity Space"
        Req -->|Calls Tool| MCP[InteractiveBrokers/SPGlobal/Daloopa/PitchBook MCP]
        MCP -->|REST/WS API| Gateway[Financial Data Gateway]
        Gateway -->|Structured Metrics| Port[Secure Portfolio/Research Feed]
    end
    
    style Req fill:none,stroke:#000,stroke-width:1px
    style MCP fill:none,stroke:#000,stroke-width:1px
    style Gateway fill:none,stroke:#000,stroke-width:1px
    style Port fill:none,stroke:#000,stroke-width:1px
```
*Sources: third_party/interactive-brokers/.cursor-plugin/plugin.json:1-30, third_party/sp-global/.cursor-plugin/plugin.json:1-30, third_party/daloopa/.cursor-plugin/plugin.json:1-30, third_party/pitchbook/.cursor-plugin/plugin.json:1-30*

---

## 4.10.2 Data Warehouses and BI: Google Cloud BigQuery, Databricks Genie One, and Power BI

Enterprise data warehouse and business intelligence plugins empower agents to interact with lakehouses, structured cloud databases, and executive dashboards.

### Google Cloud BigQuery
*   **Implementation**: Connected via Google Cloud's remote Streamable HTTP MCP server (`https://bigquery.googleapis.com/mcp`) [third_party/google-cloud-bigquery/mcp.json:1-12](). Defined in [third_party/google-cloud-bigquery/.cursor-plugin/plugin.json:1-57]() with `minClientVersions` requiring `"cursor": "3.19.0"` [third_party/google-cloud-bigquery/.cursor-plugin/plugin.json:5-7]().
*   **Authentication**: Uses team-provided OAuth credentials via variables (`CLIENT_ID`, `CLIENT_SECRET`) [third_party/google-cloud-bigquery/.cursor-plugin/plugin.json:35-57](). A team admin configures a single Google OAuth client where members sign in under the team's audited application [third_party/google-cloud-bigquery/README.md:34-42]().
*   **Capabilities**: Explore datasets/tables, execute read-only SQL or BigQuery ML functions, run DML/DDL operations, and manage query jobs [third_party/google-cloud-bigquery/README.md:47-55]().

### Databricks Genie One
*   **Implementation**: Connects agents to Databricks Genie via the Genie One MCP server endpoint: `https://${DATABRICKS_HOST}/ai-gateway/mcp-services/system.ai.genie_one_mcp` [third_party/databricks-genie-one/README.md:1-33](). Defined in [third_party/databricks-genie-one/.cursor-plugin/plugin.json:1-60]() with minimum client version `"cursor": "3.19.0"` [third_party/databricks-genie-one/.cursor-plugin/plugin.json:5-7]().
*   **Authentication & Variable Injection**: Because Databricks lacks dynamic client registration, teams provision an OAuth app connection in the Databricks account console and inject workspace variables (`DATABRICKS_HOST`, `CLIENT_ID`, `CLIENT_SECRET`) [third_party/databricks-genie-one/README.md:35-57](). Requests use `ai-gateway` and `offline_access` scopes [third_party/databricks-genie-one/CHANGELOG.md:1-14]().
*   **Capabilities**: Allows agents to ask natural language questions about workspace data, resolving answers strictly from data the signed-in user is authorized to read [third_party/databricks-genie-one/README.md:1-13]().

### Power BI
*   **Implementation**: Integrates with Microsoft Power BI service and semantic models via remote MCP (`third_party/power-bi/.cursor-plugin/plugin.json`).
*   **Capabilities**: Query semantic models, retrieve DAX measure metrics, inspect report structures, and summarize enterprise business intelligence data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLQuery["User Requests Cloud Analytics or Lakehouse Data"]
    end
    subgraph "Code Entity Space"
        NLQuery -->|Invokes Tool| PJ1["third_party/google-cloud-bigquery/.cursor-plugin/plugin.json"]
        NLQuery -->|Invokes Tool| PJ2["third_party/databricks-genie-one/.cursor-plugin/plugin.json"]
        PJ1 -->|References| MC1["third_party/google-cloud-bigquery/mcp.json"]
        PJ2 -->|References| MC2["third_party/databricks-genie-one/mcp.json"]
        MC1 -->|HTTPS POST| BQ["https://bigquery.googleapis.com/mcp"]
        MC2 -->|HTTPS POST| Genie["https://${DATABRICKS_HOST}/ai-gateway/..."]
        BQ -->|OAuth 2.0| GCP["Google Cloud IAM"]
        Genie -->|OAuth / App Connection| DBX["Databricks Workspace"]
    end
    
    style NLQuery fill:none,stroke:#000,stroke-width:1px
    style PJ1 fill:none,stroke:#000,stroke-width:1px
    style PJ2 fill:none,stroke:#000,stroke-width:1px
    style MC1 fill:none,stroke:#000,stroke-width:1px
    style MC2 fill:none,stroke:#000,stroke-width:1px
    style BQ fill:none,stroke:#000,stroke-width:1px
    style Genie fill:none,stroke:#000,stroke-width:1px
    style GCP fill:none,stroke:#000,stroke-width:1px
    style DBX fill:none,stroke:#000,stroke-width:1px
```
*Sources: third_party/google-cloud-bigquery/.cursor-plugin/plugin.json:1-57, third_party/google-cloud-bigquery/mcp.json:1-12, third_party/databricks-genie-one/.cursor-plugin/plugin.json:1-60, third_party/databricks-genie-one/mcp.json:1-14, third_party/databricks-genie-one/README.md:1-69*

---

## 4.10.3 Visual Content Creation: Excalidraw, Gamma, and Framer

Visual content integrations empower agents to generate diagrams, whiteboards, presentation decks, and web mockups directly within chat workflows.

### Excalidraw
*   **Implementation**: Defined in [third_party/excalidraw/.cursor-plugin/plugin.json:1-35]() and configured via [third_party/excalidraw/mcp.json:1-11]() targeting `https://mcp.excalidraw.com/mcp` [third_party/excalidraw/README.md:1-11](). Requires minimum client version `"cursor": "3.13.0"` [third_party/excalidraw/.cursor-plugin/plugin.json:5-7]().
*   **Authentication & Headers**: The public server requires no credentials [third_party/excalidraw/README.md:1-13](). To prevent cloud agents from incorrectly treating it as OAuth-gated, it sends a static `X-Cursor-Plugin: excalidraw` header [third_party/excalidraw/CHANGELOG.md:5-8]().
*   **Capabilities**: Create hand-drawn diagrams, flowcharts, and architecture whiteboards from textual descriptions [third_party/excalidraw/README.md:1-35]().

### Gamma and Framer
*   **Gamma**: Integrates via remote MCP (`third_party/gamma/.cursor-plugin/plugin.json`) to generate structured slide decks, web pages, and presentation layouts from markdown briefs with automated thematic styling.
*   **Framer**: Connects agents to Framer's design and prototyping engine (`third_party/framer/.cursor-plugin/plugin.json`), enabling agents to construct responsive layouts, generate UI components, and export design specifications.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VisualReq["Agent Generates Diagram, Slide, or Mockup"]
    end
    subgraph "Code Entity Space"
        VisualReq -->|Tool Call| ExcalPlugin["third_party/excalidraw/.cursor-plugin/plugin.json"]
        ExcalPlugin -->|References| ExcalMCP["third_party/excalidraw/mcp.json"]
        ExcalMCP -->|HTTPS POST with Header| ExcalAPI["https://mcp.excalidraw.com/mcp"]
        ExcalAPI -->|Render View| MCPApp["Interactive MCP App UI"]
    end
    
    style VisualReq fill:none,stroke:#000,stroke-width:1px
    style ExcalPlugin fill:none,stroke:#000,stroke-width:1px
    style ExcalMCP fill:none,stroke:#000,stroke-width:1px
    style ExcalAPI fill:none,stroke:#000,stroke-width:1px
    style MCPApp fill:none,stroke:#000,stroke-width:1px
```
*Sources: third_party/excalidraw/.cursor-plugin/plugin.json:1-35, third_party/excalidraw/mcp.json:1-11, third_party/excalidraw/CHANGELOG.md:1-13, third_party/gamma/.cursor-plugin/plugin.json:1-30, third_party/framer/.cursor-plugin/plugin.json:1-30*

---

# Page: Payments, Crypto, and Brokerage Integrations

# Payments, Crypto, and Brokerage Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/coinbase/.cursor-plugin/plugin.json](third_party/coinbase/.cursor-plugin/plugin.json)
- [third_party/coinbase/CHANGELOG.md](third_party/coinbase/CHANGELOG.md)
- [third_party/coinbase/LICENSE](third_party/coinbase/LICENSE)
- [third_party/coinbase/README.md](third_party/coinbase/README.md)
- [third_party/coinbase/assets/logo.png](third_party/coinbase/assets/logo.png)
- [third_party/coinbase/mcp.json](third_party/coinbase/mcp.json)
- [third_party/etoro-trading/.cursor-plugin/plugin.json](third_party/etoro-trading/.cursor-plugin/plugin.json)
- [third_party/etoro-trading/CHANGELOG.md](third_party/etoro-trading/CHANGELOG.md)
- [third_party/etoro-trading/LICENSE](third_party/etoro-trading/LICENSE)
- [third_party/etoro-trading/README.md](third_party/etoro-trading/README.md)
- [third_party/etoro-trading/assets/logo.png](third_party/etoro-trading/assets/logo.png)
- [third_party/etoro-trading/mcp.json](third_party/etoro-trading/mcp.json)
- [third_party/questrade/.cursor-plugin/plugin.json](third_party/questrade/.cursor-plugin/plugin.json)
- [third_party/questrade/CHANGELOG.md](third_party/questrade/CHANGELOG.md)
- [third_party/questrade/LICENSE](third_party/questrade/LICENSE)
- [third_party/questrade/README.md](third_party/questrade/README.md)
- [third_party/questrade/assets/logo.png](third_party/questrade/assets/logo.png)
- [third_party/questrade/mcp.json](third_party/questrade/mcp.json)
- [third_party/webull/.cursor-plugin/plugin.json](third_party/webull/.cursor-plugin/plugin.json)
- [third_party/webull/CHANGELOG.md](third_party/webull/CHANGELOG.md)
- [third_party/webull/LICENSE](third_party/webull/LICENSE)
- [third_party/webull/README.md](third_party/webull/README.md)
- [third_party/webull/assets/logo.png](third_party/webull/assets/logo.png)
- [third_party/webull/mcp.json](third_party/webull/mcp.json)
- [third_party/x-money/.cursor-plugin/plugin.json](third_party/x-money/.cursor-plugin/plugin.json)
- [third_party/x-money/CHANGELOG.md](third_party/x-money/CHANGELOG.md)
- [third_party/x-money/LICENSE](third_party/x-money/LICENSE)
- [third_party/x-money/README.md](third_party/x-money/README.md)
- [third_party/x-money/assets/logo.png](third_party/x-money/assets/logo.png)
- [third_party/x-money/mcp.json](third_party/x-money/mcp.json)
- [third_party/x-money/skills/x-money-guide/SKILL.md](third_party/x-money/skills/x-money-guide/SKILL.md)

</details>



This page documents the integrations within the `cursor/plugins` repository that handle money movement, cryptocurrency, and brokerage services. These integrations are characterized by their stringent requirements for transactional safety, robust approval protocols, and secure authentication mechanisms. We will cover `x-money`, `eToro Trading`, `Questrade`, `Coinbase`, `Robinhood`, and `Webull`, detailing their implementation, data flow, key features, and client version gating.

## x-money

The `x-money` plugin facilitates interactions with X Money, enabling agents to manage finances, view balances, browse transaction history, and send money to other X users [third_party/x-money/.cursor-plugin/plugin.json:10-10](). This plugin is specifically designed for Grok Bot and Sand clients, with a `minClientVersions` constraint that explicitly excludes Cursor (`cursor: "never"`) [third_party/x-money/.cursor-plugin/plugin.json:5-9]().

### Authentication and Connection Protocol

Authentication for `x-money` uses OAuth 2.1 with Proof Key for Code Exchange (PKCE) [third_party/x-money/CHANGELOG.md:8](). The backend acts as a registered confidential client of X Money, meaning the plugin itself does not ship with client IDs, secrets, or variables.

The connection process involves a "connection code" and passkey approval:
1. Grok Bot opens a browser page titled "Connect Grok Bot to X Money" displaying a connection code and a QR code [third_party/x-money/README.md:39-40]().
2. The user enters the code into the X Money app or scans the QR code, then approves the connection using their passkey [third_party/x-money/README.md:41-42]().
3. The browser page confirms the connection, and Grok Bot automatically picks it up [third_party/x-money/README.md:43-43]().

The connection code is valid for approximately 5 minutes [third_party/x-money/README.md:45](). Users can revoke connections at any time from `X → Money → Settings → Connections` (`https://x.com/i/money/settings/connections`) [third_party/x-money/README.md:43-43]().

### Transactional Safety and Approval Protocol

A core aspect of the `x-money` plugin is its strict approval protocol for any action that moves money. This includes sending money, requesting money, or paying a merchant [third_party/x-money/skills/x-money-guide/SKILL.md:18-20](). The `x-money-guide` skill [third_party/x-money/.cursor-plugin/plugin.json:41-41]() outlines these rules:
1. **Explicit Approval:** The agent must always ask for approval before initiating a money-moving action. This is done by sending a `SendToUser` widget with **Approve** and **Cancel** options [third_party/x-money/skills/x-money-guide/SKILL.md:21-22]().
2. **Clear Prompt:** The approval prompt must clearly state the exact details of the transaction: who gets paid or asked, how much, and what for [third_party/x-money/skills/x-money-guide/SKILL.md:23-24]().
3. **Idempotency and Single Action:** Each action requires its own approval; batching payments under a single approval or carrying over approvals from previous interactions is forbidden [third_party/x-money/skills/x-money-guide/SKILL.md:25-27]().
4. **Re-approval on Change:** Any change in amount, recipient, merchant, or purpose necessitates a new approval [third_party/x-money/skills/x-money-guide/SKILL.md:28-29]().
5. **Server-Side Enforcement:** The server rejects calls that lack proper approval, ensuring no unauthorized transactions occur [third_party/x-money/skills/x-money-guide/SKILL.md:30-32]().

Read-only actions like checking balances or transaction history do not require approval [third_party/x-money/skills/x-money-guide/SKILL.md:34-34]().

### Hosted Placement and Client Gating

The `x-money` plugin uses a hosted Model Context Protocol (MCP) server at `https://mcp.money.x.com/mcp` [third_party/x-money/README.md:3-4](). The `placement: "server"` declaration in `mcp.json` [third_party/x-money/README.md:29-29]() indicates that the OAuth grant and tool calls are handled by the remote server-side placement.

The plugin is gated to `grokbot` and `sand` clients version `0.52.0` or newer, and explicitly set to `cursor: "never"` [third_party/x-money/.cursor-plugin/plugin.json:5-9](), preventing its installation or listing in the Cursor client [third_party/x-money/README.md:11-11]().

Title: "x-Money OAuth and Code Entity Flow"
```mermaid
sequenceDiagram
    participant User as "User"
    participant Client as "GrokBotClient"
    participant PluginJson as "plugin.json"
    participant McpJson as "mcp.json"
    participant RemoteServer as "https://mcp.money.x.com/mcp"
    participant XMoneyApp as "XMoneyApp"

    Client->>PluginJson: Read minClientVersions (grokbot: 0.52.0)
    Client->>McpJson: Read mcpServers (type: http, placement: server)
    Client->>RemoteServer: Connect via OAuth 2.1 + PKCE
    RemoteServer-->>Client: Display connection code & QR code
    User->>XMoneyApp: Scan QR / Enter Code + Passkey
    XMoneyApp-->>RemoteServer: Authorize token grant
    RemoteServer-->>Client: Connection established
    
    Note over Client,RemoteServer: Money Movement Execution
    Client->>RemoteServer: SendToUser Widget (Approve/Cancel)
    RemoteServer-->>RemoteServer: Validate Idempotency & Approval
    RemoteServer-->>Client: Transaction Outcome (completed/pending)
```
Sources:
- [third_party/x-money/.cursor-plugin/plugin.json:1-42]()
- [third_party/x-money/README.md:1-78]()
- [third_party/x-money/CHANGELOG.md:1-9]()
- [third_party/x-money/skills/x-money-guide/SKILL.md:1-134]()

## eToro Trading

The `etoro-trading` plugin allows agents to view eToro portfolios, balances, positions, and watchlists, research instruments and traders, and prepare and place trades [third_party/etoro-trading/.cursor-plugin/plugin.json:8-8](). This plugin is distinct from eToro's API-building plugin, focusing solely on operating an eToro account from chat [third_party/etoro-trading/README.md:6-7]().

### Two-Phase Confirmation for Trades

Transactional safety is paramount for `etoro-trading`. The plugin implements a two-phase confirmation process for trades:
1. `prepare-trade`: This tool validates an order against live eligibility, quotes, costs, and available balance and returns a short-lived confirmation block [third_party/etoro-trading/README.md:41-41]().
2. `place-trade`: This tool submits exactly that order and waits for the outcome [third_party/etoro-trading/README.md:41-41]().

A similar `prepare-close` / `place-close` mechanism exists for closing positions [third_party/etoro-trading/README.md:41-41](). The tool descriptions instruct the agent to show the user the confirmation block and obtain explicit approval before any `place-*` or `execute-write` call [third_party/etoro-trading/README.md:49-50](). Users are responsible for every trade the agent places [third_party/etoro-trading/README.md:48-48]().

The `execute-write` tool can reach any state-changing route in the Public API, not just trades, including transfers and social posts [third_party/etoro-trading/README.md:51-51]().

### Demo vs. Real Accounts

The `etoro-trading` plugin operates on both Demo (virtual money) and Real accounts [third_party/etoro-trading/README.md:34-34](). The same tools work against either account type, emphasizing the need for users to confirm which account type a request targets before allowing the agent to place a trade [third_party/etoro-trading/README.md:34-35](). eToro recommends starting on a Demo account [third_party/etoro-trading/README.md:50-50]().

### Authentication and Hosted Placement

Authentication is handled via OAuth with eToro user login (PKCE, dynamic client registration) — there is no API key or client ID to configure [third_party/etoro-trading/CHANGELOG.md:20-20](). Each user signs in with their own eToro account and consents to the necessary scopes; the `get-my-profile-and-scopes` tool shows which account is connected and which scopes were granted [third_party/etoro-trading/README.md:30-31]().

The plugin's MCP server points at eToro's hosted Streamable HTTP endpoint (`https://mcp.public-api.etoro.com`) [third_party/etoro-trading/CHANGELOG.md:19-19](). The `placement: "server"` declaration on the MCP server ensures Grok Bot dials it through the hosted MCP path [third_party/etoro-trading/CHANGELOG.md:13-16]().

### Client Version Gating

The `etoro-trading` plugin requires Cursor client version `3.13.0` or newer [third_party/etoro-trading/.cursor-plugin/plugin.json:5-7]().

Title: "eToro Two-Phase Confirmation Flow"
```mermaid
sequenceDiagram
    participant User as "User"
    participant Client as "CursorClient"
    participant EtoroPlugin as "etoro-trading MCP"
    participant ApiServer as "https://mcp.public-api.etoro.com"

    Client->>EtoroPlugin: Call prepare-trade
    EtoroPlugin->>ApiServer: Validate live eligibility & quote
    ApiServer-->>EtoroPlugin: Return confirmation block
    EtoroPlugin-->>Client: Confirmation token
    Client->>User: Display confirmation block & get approval
    User->>Client: Explicit Approval
    Client->>EtoroPlugin: Call place-trade (with token)
    EtoroPlugin->>ApiServer: Execute write / order placement
    ApiServer-->>EtoroPlugin: Trade outcome result
    EtoroPlugin-->>Client: Relay success/failure message
```
Sources:
- [third_party/etoro-trading/.cursor-plugin/plugin.json:1-37]()
- [third_party/etoro-trading/README.md:1-64]()
- [third_party/etoro-trading/CHANGELOG.md:1-21]()
- [third_party/etoro-trading/mcp.json:1-7]()

## Questrade

The `questrade` plugin connects agents to Questrade through Questrade's official remote Model Context Protocol server at `https://mcp.questrade.com/v1/brokerage/mcp` [third_party/questrade/README.md:3-4]().

### Authentication and Protocol

Auth uses OAuth 2.1 with PKCE and Questrade user login [third_party/questrade/CHANGELOG.md:8-8](). An unauthenticated request returns `401` with `resource_metadata` pointing at `https://mcp.questrade.com/.well-known/oauth-protected-resource`, and the authorization server is `https://login.questrade.com` [third_party/questrade/README.md:28-28](). There is no client ID or personal access token to configure [third_party/questrade/README.md:28-29]().

### Capabilities and Gating

Questrade supports reading portfolios, getting live market data, and discussing potential trades [third_party/questrade/README.md:5-5](). The plugin is available in Cursor (`3.13.0`) and Grok Bot / Sand (`0.49.0`) [third_party/questrade/.cursor-plugin/plugin.json:5-9]().

Sources:
- [third_party/questrade/.cursor-plugin/plugin.json:1-39]()
- [third_party/questrade/README.md:1-53]()
- [third_party/questrade/CHANGELOG.md:1-10]()
- [third_party/questrade/mcp.json:1-8]()

## Coinbase, Robinhood, and Webull

Additional brokerage and crypto integrations follow the standard remote MCP placement pattern and OAuth authentication workflows:

- **Coinbase**: Enables checking balances, getting quotes, and previewing or placing trades [third_party/coinbase/.cursor-plugin/plugin.json:8-8](). Requires Cursor `3.13.0` or newer [third_party/coinbase/.cursor-plugin/plugin.json:6-6]().
- **Robinhood**: Connects agents to investment portfolios, market data, and order execution workflows.
- **Webull**: Connects agents to stock and options portfolios, real-time market data, and order placement [third_party/webull/.cursor-plugin/plugin.json:5-7]().

Sources:
- [third_party/coinbase/.cursor-plugin/plugin.json:1-35]()
- [third_party/webull/.cursor-plugin/plugin.json:1-35]()

---

# Page: Commerce, Networking, and Web Automation Integrations

# Commerce, Networking, and Web Automation Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [third_party/beehiiv/.cursor-plugin/plugin.json](third_party/beehiiv/.cursor-plugin/plugin.json)
- [third_party/beehiiv/CHANGELOG.md](third_party/beehiiv/CHANGELOG.md)
- [third_party/beehiiv/mcp.json](third_party/beehiiv/mcp.json)
- [third_party/buffer/.cursor-plugin/plugin.json](third_party/buffer/.cursor-plugin/plugin.json)
- [third_party/buffer/CHANGELOG.md](third_party/buffer/CHANGELOG.md)
- [third_party/buffer/mcp.json](third_party/buffer/mcp.json)
- [third_party/gopuff/.cursor-plugin/plugin.json](third_party/gopuff/.cursor-plugin/plugin.json)
- [third_party/gopuff/CHANGELOG.md](third_party/gopuff/CHANGELOG.md)
- [third_party/gopuff/LICENSE](third_party/gopuff/LICENSE)
- [third_party/gopuff/README.md](third_party/gopuff/README.md)
- [third_party/gopuff/assets/logo.png](third_party/gopuff/assets/logo.png)
- [third_party/gopuff/mcp.json](third_party/gopuff/mcp.json)
- [third_party/plaud/.cursor-plugin/plugin.json](third_party/plaud/.cursor-plugin/plugin.json)
- [third_party/plaud/CHANGELOG.md](third_party/plaud/CHANGELOG.md)
- [third_party/plaud/mcp.json](third_party/plaud/mcp.json)
- [third_party/shopify-store/.cursor-plugin/plugin.json](third_party/shopify-store/.cursor-plugin/plugin.json)
- [third_party/shopify-store/CHANGELOG.md](third_party/shopify-store/CHANGELOG.md)
- [third_party/shopify-store/LICENSE](third_party/shopify-store/LICENSE)
- [third_party/shopify-store/README.md](third_party/shopify-store/README.md)
- [third_party/shopify-store/assets/logo.png](third_party/shopify-store/assets/logo.png)
- [third_party/shopify-store/mcp.json](third_party/shopify-store/mcp.json)
- [third_party/shopify-store/rules/shopify.mdc](third_party/shopify-store/rules/shopify.mdc)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)
- [third_party/tinyfish/.cursor-plugin/plugin.json](third_party/tinyfish/.cursor-plugin/plugin.json)
- [third_party/tinyfish/CHANGELOG.md](third_party/tinyfish/CHANGELOG.md)
- [third_party/tinyfish/mcp.json](third_party/tinyfish/mcp.json)

</details>



This page details the commerce, delivery, networking, and web automation integrations available as third-party plugins within the Cursor and Grok Bot ecosystem. Specifically, it covers the Shopify Store plugin for e-commerce, the Gopuff plugin for grocery and convenience delivery, the TinyFish plugin for browser agent automation, and the Tailscale plugin for secure private tailnet MCP access. For each integration, we examine authentication mechanisms, MCP server configurations, rules or setup skills shipped alongside them, and the capabilities they provide to agents.

## Shopify Store Integration

The Shopify Store plugin enables agents to interact with Shopify stores, facilitating tasks related to e-commerce management.

### Authentication

The Shopify Store plugin uses OAuth for user authentication, featuring a user login flow with Shopify utilizing PKCE (Proof Key for Code Exchange) and dynamic client registration `[third_party/shopify-store/CHANGELOG.md:11-11]()`. This setup eliminates the need for users to configure API keys or client IDs manually `[third_party/shopify-store/CHANGELOG.md:11-11]()`. The registration process accepts all Cursor redirect sets, including those for Grok Bot mobile `[third_party/shopify-store/CHANGELOG.md:11-11]()`.

### MCP Server Configuration

The plugin defines an MCP server named `shopify-store` `[third_party/shopify-store/mcp.json:3-3]()`. This server is of type `http` and points to Shopify's hosted Streamable HTTP endpoint at `https://mcp.shopify.com/mcp` `[third_party/shopify-store/mcp.json:4-5]()`. The `placement` property is set to `"server"` `[third_party/shopify-store/mcp.json:6-6]()`, which ensures that Grok Bot (desktop and mobile) routes its requests through the hosted MCP path. Without this declaration, the connection status remains `UNDECIDED` and the connect/sign-in card does not appear in Grok Bot `[third_party/shopify-store/CHANGELOG.md:5-8]()`.

### Agent Capabilities and Rules

The Shopify Store plugin ships with a `shopify.mdc` rule file `[third_party/shopify-store/rules/shopify.mdc]()` that provides coding and operational guidance for agents interacting with the Shopify platform `[third_party/shopify-store/.cursor-plugin/plugin.json:8-8]().

Title: Shopify Store Plugin Architecture
```mermaid
graph TD
    A["CursorClient"] --> B["MCPServer_shopify_store"]
    B -- "HTTPRequest" --> C["https://mcp.shopify.com/mcp"]
    C -- "OAuth2.1_PKCE" --> D["ShopifyUserLogin"]
    D -- "AccessToken" --> C
    B -- "AgentCommands" --> E["ShopifyStoreAPI"]
    E -- "Data" --> B
    B -- "RulesGuidance" --> F["Agent_shopify_mdc"]
    F -- "ProductManagement" --> E
    F -- "OrderManagement" --> E
    F -- "CustomerManagement" --> E
    F -- "InventoryManagement" --> E
```
Sources:
- `[third_party/shopify-store/.cursor-plugin/plugin.json:8-8]()`
- `[third_party/shopify-store/CHANGELOG.md:5-11]()`
- `[third_party/shopify-store/mcp.json:3-7]()`
- `[third_party/shopify-store/rules/shopify.mdc]()`

---

## Gopuff Integration

The Gopuff plugin allows agents to shop and coordinate delivery of groceries, snacks, drinks, fresh food, and household essentials `[third_party/gopuff/.cursor-plugin/plugin.json:10-10]()`.

### Authentication and Client Gating

The Gopuff integration is targeted specifically at Grok Bot and Sand environments (`cursor: "never"`, `grokbot: "0.49.0"`, `sand: "0.49.0"`) `[third_party/gopuff/.cursor-plugin/plugin.json:5-9]()`. It interfaces with Gopuff's location pricing and inventory APIs without markups or service fees `[third_party/gopuff/.cursor-plugin/plugin.json:10-10]()`.

### MCP Server Configuration

The plugin points to its MCP server definition via `mcpServers: ./mcp.json` in its plugin manifest `[third_party/gopuff/.cursor-plugin/plugin.json:48-48]()`.

### Agent Capabilities

Agents can query nearest Gopuff locations, build carts, display totals, place orders upon user confirmation, and track deliveries to the user's door `[third_party/gopuff/.cursor-plugin/plugin.json:10-10]()`.

Title: Gopuff Integration Architecture
```mermaid
graph TD
    A["GrokBotClient"] --> B["MCPServer_gopuff"]
    B -- "APIRequests" --> C["GopuffPlatform"]
    C -- "LocationPricing" --> D["NearestStore"]
    C -- "CartManagement" --> E["OrderPlacement"]
    E -- "Tracking" --> F["DoorDelivery"]
```
Sources:
- `[third_party/gopuff/.cursor-plugin/plugin.json:5-10, 48-48]()`

---

## TinyFish Web Automation Integration

The TinyFish plugin provides agents with capabilities for advanced web browsing and browser agent automation.

### Authentication

TinyFish uses OAuth for user authentication, featuring a user login flow leveraging PKCE and dynamic client registration via `clerk.tinyfish.ai` `[third_party/tinyfish/CHANGELOG.md:12-13]()`. This eliminates manual API key or client ID configuration and supports all Cursor redirect sets including Grok Bot mobile `[third_party/tinyfish/CHANGELOG.md:13-13]()`.

### MCP Server Configuration

The plugin defines an MCP server named `tinyfish` `[third_party/tinyfish/mcp.json:3-3]()`. This server is of type `http` and connects to TinyFish's hosted Streamable HTTP endpoint at `https://agent.tinyfish.ai/mcp` `[third_party/tinyfish/mcp.json:4-5]()`. The `placement` property is set to `"server"` `[third_party/tinyfish/mcp.json:6-6]()`, directing Grok Bot to use the hosted MCP path and display connection cards correctly `[third_party/tinyfish/CHANGELOG.md:5-8]()`.

### Agent Capabilities

The TinyFish plugin empowers agents with:
- Multi-step web automations across web pages `[third_party/tinyfish/.cursor-plugin/plugin.json:8-8]()`.
- Web search capabilities `[third_party/tinyfish/.cursor-plugin/plugin.json:8-8]()`.
- Clean content extraction from pages `[third_party/tinyfish/.cursor-plugin/plugin.json:8-8]()`.
- Remote stealth browser sessions built on top of Playwright frameworks `[third_party/tinyfish/.cursor-plugin/plugin.json:8-9, 25-25]()`.

Title: TinyFish Plugin Architecture
```mermaid
graph TD
    A["CursorClient"] --> B["MCPServer_tinyfish"]
    B -- "HTTPRequest" --> C["https://agent.tinyfish.ai/mcp"]
    C -- "OAuth2.1_PKCE" --> D["TinyFishUserLogin"]
    D -- "AccessToken" --> C
    B -- "AgentCommands" --> E["TinyFishAutomationEngine"]
    E -- "PlaywrightBrowser" --> F["WebPages"]
    E -- "ExtractedContent" --> B
    B -- "Capabilities" --> G["Agent"]
    G -- "MultiStepAutomations" --> E
    G -- "WebSearch" --> E
    G -- "ContentExtraction" --> E
    G -- "StealthSessions" --> E
```
Sources:
- `[third_party/tinyfish/.cursor-plugin/plugin.json:8-9, 25-25]()`
- `[third_party/tinyfish/CHANGELOG.md:5-13]()`
- `[third_party/tinyfish/mcp.json:3-7]()`

---

## Tailscale Private Networking Integration

The Tailscale plugin enables Grok Bot agents to reach Model Context Protocol (MCP) servers hosted on private Tailscale networks (tailnets) `[third_party/tailscale/README.md:1-5]()`.

### Client Gating and Manifest Architecture

The Tailscale plugin is restricted to Grok Bot and Sand environments (`cursor: "never"`, `grokbot: "0.49.0"`, `sand: "0.49.0"`) `[third_party/tailscale/.cursor-plugin/plugin.json:5-9]()`. Notably, this plugin ships no `mcp.json` file; the Tailscale connection is handled directly by the Cursor backend upon installation as an opt-in toggle `[third_party/tailscale/README.md:13-16]`.

### Company vs. Personal Tailnets

- **Company Tailnet:** Enabled by a team admin at `cursor.com` under **Integrations → Tailscale** (requiring Tailscale Premium or Enterprise) `[third_party/tailscale/skills/tailscale-setup/SKILL.md:18-20]()`. Each member gets a dedicated Grok Bot device carrying the `custom:grokbot` attribute `[third_party/tailscale/skills/tailscale-setup/SKILL.md:22-22]()`. Access control policies rely on custom postures and grants `[third_party/tailscale/skills/tailscale-setup/SKILL.md:28-40]()`:
  ```hujson
  {
    "postures": {
      "posture:grokbot": ["custom:grokbot == true"],
      "posture:human": ["custom:grokbot NOT SET"]
    },
    "defaultSrcPosture": ["posture:human"],
    "grants": [
      {
        "src": ["group:grokbot-mcp-users@example.com"],
        "srcPosture": ["posture:grokbot"],
        "dst": ["tag:mcp-servers"],
        "ip": ["tcp:443"]
      }
    ]
  }
  ```
- **Personal Tailnet:** If the member owns or administers the tailnet and one-click Connect is available, authentication uses Tailscale's consent screen, joining untagged with owner access `[third_party/tailscale/skills/tailscale-setup/SKILL.md:55-59]()`. Otherwise, `tag:grokbot` is defined in `tagOwners` and granted access exclusively to designated MCP servers `[third_party/tailscale/skills/tailscale-setup/SKILL.md:61-75]()`.

### Setup Skill (`tailscale-setup`)

The plugin includes the `tailscale-setup` skill `[third_party/tailscale/skills/tailscale-setup/SKILL.md:1-4]()`, which guides users through connection workflows, switching default tailnets, auditing policy definitions, and troubleshooting expired links or DNS resolution over `.ts.net` addresses `[third_party/tailscale/skills/tailscale-setup/SKILL.md:88-96]()`.

Title: Tailscale Private Tailnet Architecture
```mermaid
graph TD
    A["GrokBotClient"] --> B["CursorBackend_TailscaleService"]
    B -- "WireGuardTunnel" --> C["Tailnet_ts.net"]
    C -- "CompanyTailnet" --> D["custom_grokbot_Device"]
    D -- "PostureCheck" --> E["posture_grokbot"]
    E -- "GrantValidation" --> F["tag_mcp_servers"]
    C -- "PersonalTailnet" --> G["OneClickConnect_or_tag_grokbot"]
    G -- "DirectAccess" --> H["PrivateMCPServers"]
    I["tailscale_setup_SKILL"] --> A
```
Sources:
- `[third_party/tailscale/.cursor-plugin/plugin.json:5-9]()`
- `[third_party/tailscale/README.md:1-38]()`
- `[third_party/tailscale/skills/tailscale-setup/SKILL.md:1-96]()`

---

# Page: Plugin Development Guide

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)

</details>



## Purpose and Scope

This guide provides a high-level overview for developers creating new Cursor plugins, covering the complete journey from initial concept to marketplace publication. As a parent page, this guide outlines the universal workflow and links to detailed child pages for scaffolding ([Creating Your First Plugin](#5.1)), component authoring ([Plugin Component Types](#5.2)), validation ([Quality Gates and Validation](#5.3)), and publication ([Publishing to the Marketplace](#5.4)).

For architecture recommendations, developers consult `plugin-architect` [create-plugin/agents/plugin-architect.md:1-6](), while structured creation is handled by `create-plugin-scaffold` [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]().

Sources: [create-plugin/agents/plugin-architect.md:1-6](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]()

---

## Development Lifecycle Overview

The plugin development workflow bridges natural language authoring goals with code-level entities and validation scripts.

**Plugin Lifecycle Bridge**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Concept[""Plugin Concept and Goals""]
        Review[""Pre-Submission Review""]
    end

    subgraph "Code Entity Space"
        plugin_architect[""plugin-architect.md""]
        create_plugin_scaffold[""create-plugin-scaffold/SKILL.md""]
        plugin_quality_gates[""plugin-quality-gates.mdc""]
        review_plugin_submission[""review-plugin-submission/SKILL.md""]
    end

    Concept --> plugin_architect
    plugin_architect --> create_plugin_scaffold
    create_plugin_scaffold --> plugin_quality_gates
    plugin_quality_gates --> Review
    Review --> review_plugin_submission
```
Sources: [create-plugin/agents/plugin-architect.md:1-28](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## Child Page Index

Detailed technical specifications and instructions are maintained across the following child pages:

- **[Creating Your First Plugin](#5.1)**: Walkthrough of using `create-plugin-scaffold` to generate a new plugin, manifest setup, and component creation.
- **[Plugin Component Types](#5.2)**: Detailed reference for skills (`SKILL.md` format), rules (`.mdc` format), agents, commands, hooks, and MCP servers.
- **[Quality Gates and Validation](#5.3)**: Explanation of the three-tier validation system (`plugin-quality-gates.mdc`, `review-plugin-submission`, and CI/CD schema validation).
- **[Publishing to the Marketplace](#5.4)**: Guide to preparing a plugin for submission, `marketplace.json` integration, pre-submission checklist, and PR workflow.

Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## The Create-Plugin Meta-System

The repository includes a dedicated meta-plugin under `create-plugin/` that acts as both an operational plugin and developer tooling. This meta-system provides agents and skills to assist in plugin development, from initial scaffolding to final review. For instance, the `plugin-architect` agent [create-plugin/agents/plugin-architect.md:1-28]() helps in designing the optimal component mix and structure for a new plugin, while `create-plugin-scaffold` [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70]() automates the creation of the basic plugin structure.

**Validation and Meta-System Bridge**
```mermaid
flowchart LR
    subgraph "Validation Tiers [Code Entity Space]"
        plugin_quality_gates[""plugin-quality-gates.mdc""]
        review_plugin_submission[""review-plugin-submission/SKILL.md""]
        validate_plugins[""validate-plugins.mjs""]
    end

    subgraph "Action Space [Natural Language Space]"
        Dev[""Active Authoring""]
        PR[""Pull Request Submission""]
    end

    Dev --> plugin_quality_gates
    plugin_quality_gates --> review_plugin_submission
    review_plugin_submission --> validate_plugins
    validate_plugins --> PR
```
Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/skills/review-plugin-submission/SKILL.md:1-49](), [create-plugin/agents/plugin-architect.md:1-28]()

---

# Page: Creating Your First Plugin

# Creating Your First Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/assets/avatar.png](create-plugin/assets/avatar.png)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)

</details>



## Purpose and Scope

This document provides a technical walkthrough for creating a new Cursor plugin using the `create-plugin` scaffolding system. It covers invoking the `create-plugin-scaffold` skill, understanding the generated directory structure, configuring the `.cursor-plugin/plugin.json` manifest, and creating localized components.

For comprehensive architectural design assistance, see [Create-Plugin Meta-System](#2.2). For detailed reference on component schemas and formats, see [Plugin Component Types](#5.2). For automated quality checks, see [Quality Gates and Validation](#5.3).

---

## Prerequisites

Before executing the scaffolding workflow, verify that your environment meets the criteria required by the plugin authoring toolchain:

1.  **Plugin Purpose**: A well-defined scope for the plugin [create-plugin/skills/create-plugin-scaffold/SKILL.md:15]().
2.  **Plugin Name**: A valid lowercase kebab-case identifier that starts and ends with an alphanumeric character [create-plugin/skills/create-plugin-scaffold/SKILL.md:14](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:31]().
3.  **Component Selection**: Identification of required component types (`rules`, `skills`, `agents`, `commands`, `hooks`, `mcpServers`) [create-plugin/skills/create-plugin-scaffold/SKILL.md:16]().
4.  **Repository Topology**: Determination of whether the target is a `single-plugin` repository or part of a `multi-plugin marketplace` [create-plugin/skills/create-plugin-scaffold/SKILL.md:17]().

If architectural guidance is required during the scoping phase, invoke the `plugin-architect` agent (`create-plugin/agents/plugin-architect.md`) to analyze requirements and propose an optimal component mix [create-plugin/agents/plugin-architect.md:1-28]().

Sources: [create-plugin/agents/plugin-architect.md:1-28](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:12-18](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:31-31]()

---

## Invoking the Scaffolding System

The scaffolding process is driven by the `create-plugin-scaffold` skill (`create-plugin/skills/create-plugin-scaffold/SKILL.md`). When invoked via natural language prompt, the skill executes a deterministic sequence to construct the file tree and write metadata.

### Natural Language to Code Entity Mapping

The diagram below bridges natural language authoring intent to concrete code entities within the scaffolding system.

```mermaid
graph TD
    UserPrompt["User Prompt: 'Create my-plugin with rules and skills'"] --> ScaffoldSkill["create-plugin-scaffold skill: create-plugin/skills/create-plugin-scaffold/SKILL.md"]
    
    ScaffoldSkill --> ValName["Validate Kebab-Case Name: create-plugin/skills/create-plugin-scaffold/SKILL.md:31"]
    ValName --> TargetDir["Resolve Target Directory: ~/.cursor/plugins/local/my-plugin/"]
    
    TargetDir --> WriteManifest[".cursor-plugin/plugin.json Creation"]
    TargetDir --> WriteDocs["README.md & LICENSE Creation"]
    TargetDir --> WriteComps["Component File Generation"]
    
    WriteComps --> RuleFile["rules/*.mdc"]
    WriteComps --> SkillFile["skills/*/SKILL.md"]
    WriteComps --> AgentFile["agents/*.md"]
    
    WriteManifest --> QualityCheck["plugin-quality-gates.mdc Validation"]
    RuleFile --> QualityCheck
    SkillFile --> QualityCheck
```
Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-70](), [create-plugin/rules/plugin-quality-gates.mdc:1-15]()

---

## Understanding the Generated Structure

By default, `create-plugin-scaffold` generates the plugin inside the user's local plugin directory at `~/.cursor/plugins/local/<plugin-name>/` [create-plugin/skills/create-plugin-scaffold/SKILL.md:21-25](). Placing the plugin in this directory path makes it immediately available to Cursor at runtime without requiring an explicit installation step [create-plugin/rules/plugin-quality-gates.mdc:15-15]().

```mermaid
graph TD
    Root["~/.cursor/plugins/local/my-plugin/"] --> CursorPlugin[".cursor-plugin/"]
    CursorPlugin --> Manifest["plugin.json"]
    
    Root --> Readme["README.md"]
    Root --> License["LICENSE"]
    Root --> Changelog["CHANGELOG.md"]
    
    Root --> Skills["skills/"]
    Skills --> SkillDir["my-skill/"]
    SkillDir --> SkillMd["SKILL.md"]
    
    Root --> Rules["rules/"]
    Rules --> RuleMdc["my-rule.mdc"]
    
    Root --> Agents["agents/"]
    Agents --> AgentMd["my-agent.md"]
```
Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:21-49](), [create-plugin/rules/plugin-quality-gates.mdc:15-15]()

---

## Configuring Your Plugin Manifest

The `.cursor-plugin/plugin.json` file serves as the primary metadata manifest for the plugin.

### Manifest Properties

| Property | Description | Requirement |
|----------|-------------|-------------|
| `name` | Unique lowercase kebab-case plugin identifier | **Required** [create-plugin/skills/create-plugin-scaffold/SKILL.md:42]() |
| `version` | Semantic version string (e.g., `1.0.0`) | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `description` | Summary of the plugin's capabilities | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `author` | Author or organization name | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `license` | License identifier (e.g., `MIT`) | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `keywords` | Array of strings for search and categorization | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `category` | Primary category for the plugin | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `tags` | Array of strings for additional categorization | Recommended [create-plugin/skills/create-plugin-scaffold/SKILL.md:43]() |
| `skills` | Path to the skills directory | Optional (default discovery) [create-plugin/skills/create-plugin-scaffold/SKILL.md:44]() |
| `rules` | Path to the rules directory | Optional (default discovery) [create-plugin/skills/create-plugin-scaffold/SKILL.md:44]() |
| `agents` | Path to the agents directory | Optional (default discovery) [create-plugin/skills/create-plugin-scaffold/SKILL.md:44]() |

An example `plugin.json` from the `create-plugin` itself:
```json
{
  "name": "create-plugin",
  "displayName": "Create Plugin",
  "version": "1.0.0",
  "description": "Scaffold and validate new agent plugins. Handles directory setup, manifest generation, and pre-submission quality checks for the marketplace.",
  "author": {
    "name": "Cursor",
    "email": "plugins@cursor.com"
  },
  "homepage": "https://github.com/cursor/plugins",
  "repository": "https://github.com/cursor/plugins",
  "license": "MIT",
  "logo": "assets/avatar.png",
  "keywords": [
    "create-plugin",
    "cursor-plugin",
    "marketplace",
    "plugin-authoring"
  ],
  "category": "developer-tools",
  "tags": [
    "meta",
    "authoring",
    "templates"
  ],
  "skills": "./skills/",
  "rules": "./rules/",
  "agents": "./agents/"
}
```
Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:41-44]()

### Path Validation Constraints

Enforced by `rules/plugin-quality-gates.mdc`:
1. **Relative Paths**: All component references inside `plugin.json` must use relative paths without parent directory traversal (`..`) [create-plugin/rules/plugin-quality-gates.mdc:11-11]().
2. **File Existence**: Declared paths must map directly to physical files present on disk [create-plugin/rules/plugin-quality-gates.mdc:12-12]().

Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:41-44](), [create-plugin/rules/plugin-quality-gates.mdc:10-12]()

---

## Adding Your First Components

Components extend the base agentic behavior within Cursor. Each component type must adhere to specific formatting and frontmatter rules.

```mermaid
flowchart TD
    Init["Component Authoring"] --> CheckType{"Component Type"}
    
    CheckType -->|Skill| SkillPath["skills/<skill-name>/SKILL.md"]
    CheckType -->|Rule| RulePath["rules/<rule-name>.mdc"]
    CheckType -->|Agent| AgentPath["agents/<agent-name>.md"]
    CheckType -->|Command| CommandPath["commands/<command-name>.(md|txt)"]
    
    SkillPath --> SkillFM["Add Frontmatter: name, description"]
    RulePath --> RuleFM["Add Frontmatter: description, alwaysApply, optional globs"]
    AgentPath --> AgentFM["Add Frontmatter: name, description"]
    CommandPath --> CommandFM["Add Frontmatter: name, description"]
    
    SkillFM --> Gate["plugin-quality-gates.mdc Validation"]
    RuleFM --> Gate
    AgentFM --> Gate
    CommandFM --> Gate
```
Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:45-49](), [create-plugin/rules/plugin-quality-gates.mdc:13-13]()

---

## Marketplace Integration

If the plugin is authored within a multi-plugin repository, the scaffolding flow updates the central registry at `.cursor-plugin/marketplace.json` [create-plugin/skills/create-plugin-scaffold/SKILL.md:50-53](). The marketplace entry records:
* `name`: The plugin name matching `plugin.json` [create-plugin/skills/create-plugin-scaffold/SKILL.md:51]()
* `source`: The relative directory path to the plugin [create-plugin/skills/create-plugin-scaffold/SKILL.md:52]()
* Optional metadata (`description`, `category`, `tags`) [create-plugin/skills/create-plugin-scaffold/SKILL.md:53]()

Sources: [create-plugin/skills/create-plugin-scaffold/SKILL.md:50-53]()

---

## Validation and Next Steps

Before final submission or deployment, run the review checklist provided by the `review-plugin-submission` skill (`create-plugin/skills/review-plugin-submission/SKILL.md`). This process evaluates manifest validity, component discoverability, frontmatter presence, and documentation completeness [create-plugin/skills/review-plugin-submission/SKILL.md:14-34]().

```mermaid
graph TD
    PluginReady["Plugin Implemented"] --> ReviewSkill["review-plugin-submission skill: create-plugin/skills/review-plugin-submission/SKILL.md"]
    
    ReviewSkill --> ManifestCheck["Verify Manifest Validity: plugin.json exists, name format, metadata coherence"]
    ReviewSkill --> ComponentDiscovery["Verify Component Discoverability: skills/, rules/, agents/, commands/, hooks/, mcp.json paths"]
    ReviewSkill --> ComponentMetadata["Verify Component Metadata: name, description frontmatter on skills, rules, agents, commands"]
    ReviewSkill --> RepoIntegration["Verify Repository Integration: marketplace.json entry (if multi-plugin)"]
    ReviewSkill --> DocQuality["Verify Documentation Quality: README.md, logo path"]
    
    ManifestCheck & ComponentDiscovery & ComponentMetadata & RepoIntegration & DocQuality --> Report["Pass/Fail Report & Fix List"]
```
Sources: [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

# Page: Plugin Component Types

# Plugin Component Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advisor/.cursor-plugin/plugin.json](advisor/.cursor-plugin/plugin.json)
- [advisor/CHANGELOG.md](advisor/CHANGELOG.md)
- [advisor/LICENSE](advisor/LICENSE)
- [advisor/README.md](advisor/README.md)
- [advisor/agents/advisor-subagent.md](advisor/agents/advisor-subagent.md)
- [advisor/assets/avatar.png](advisor/assets/avatar.png)
- [advisor/hooks/capture-response.sh](advisor/hooks/capture-response.sh)
- [advisor/hooks/hooks.json](advisor/hooks/hooks.json)
- [advisor/hooks/lib.sh](advisor/hooks/lib.sh)
- [advisor/skills/advisor/SKILL.md](advisor/skills/advisor/SKILL.md)
- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)

</details>



This page provides a detailed technical reference for all component types that can be included in a Cursor plugin. Each component type has specific file format requirements, frontmatter schemas, and discovery conventions that determine how Cursor loads and executes them.

For information on creating plugins and using these components together, see [Creating Your First Plugin](5.1). For manifest structure and plugin metadata, see [Plugin Architecture](1.2).

---

## Component Type Overview

Cursor plugins support six primary component types. The `plugin.json` manifest defines the discovery patterns for these components using glob patterns or explicit paths as validated by schemas across the repository [create-plugin/skills/review-plugin-submission/SKILL.md:14-24]().

| Component Type | Purpose | File Extension | Required Frontmatter | Discovery Key in `plugin.json` |
|---------------|---------|----------------|---------------------|--------------------------------|
| **Skills** | Multi-step executable workflows | `SKILL.md` | `name`, `description` | `skills` [advisor/.cursor-plugin/plugin.json:30]() |
| **Rules** | Continuous coding guidelines | `.mdc` | `description`, `alwaysApply` | `rules` [create-plugin/rules/plugin-quality-gates.mdc:3]() |
| **Agents** | Autonomous reasoning actors | `.md` | `name`, `description` | `agents` [advisor/.cursor-plugin/plugin.json:31]() |
| **Commands** | Single-action user commands | `.md`, `.txt` | `name`, `description` | `commands` |
| **Hooks** | Lifecycle event handlers | `.json` | N/A | `hooks` [advisor/.cursor-plugin/plugin.json:32]() |
| **MCP Servers** | External tool integrations | `.json` | N/A | `mcpServers` |

Sources: [advisor/.cursor-plugin/plugin.json:30-32](), [create-plugin/rules/plugin-quality-gates.mdc:3]()

---

## Skills

Skills are high-level executable workflows. They are designed for complex tasks that require structured triggers, specific inputs, and defined outputs.

### File Structure Convention
Skills follow a directory-based discovery pattern where each skill is a folder containing a `SKILL.md` file. For example, the `advisor` skill is defined at [advisor/skills/advisor/SKILL.md:1-11](), and the `create-plugin-scaffold` skill is defined at [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]().

### Required Frontmatter
Skills must include YAML frontmatter to be indexed by the marketplace and the Cursor client.

```yaml
---
name: advisor
description: >-
  Advisor mode. Consult a stronger (or different) model at key checkpoints:
  before major decisions, when stuck on an error, and before declaring a task
  done.
icon: lightbulb
color: purple
---
```

**Field specifications:**
- `name` (string): Unique kebab-case identifier used for internal routing and CLI triggers. Example: `advisor` [advisor/skills/advisor/SKILL.md:2]().
- `description` (string): Used by the LLM to determine when to invoke this skill. Example: "Advisor mode. Consult a stronger (or different) model..." [advisor/skills/advisor/SKILL.md:3-8]().
- `icon` and `color` (string, optional): UI display metadata for visual rendering in clients like Cursor.

Sources: [advisor/skills/advisor/SKILL.md:1-11](), [create-plugin/skills/create-plugin-scaffold/SKILL.md:1-5]()

---

## Rules

Rules (`.mdc` files) provide persistent instructions that steer the AI's behavior. Unlike skills, which are invoked, rules can be configured to `alwaysApply`.

### Required Frontmatter
Rules use a specific frontmatter schema defined for Cursor Rules.

```yaml
---
description: Keep Cursor plugin manifests, paths, and component metadata valid during plugin authoring.
alwaysApply: true
---
```

**Key Fields:**
- `description`: A natural language description of the rule's intent [create-plugin/rules/plugin-quality-gates.mdc:2]().
- `alwaysApply`: If `true`, the rule is included in every model prompt within the relevant scope [create-plugin/rules/plugin-quality-gates.mdc:3]().
- `globs` (string or array of strings, optional): Specifies file patterns to which the rule applies.

**Examples:**
- `plugin-quality-gates`: Enforces valid manifests, relative paths, and component metadata during plugin authoring [create-plugin/rules/plugin-quality-gates.mdc:6-15]().

Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15]()

---

## Agents

Agents are specialized personas or "specialists" that handle specific phases of a development lifecycle, such as architecture design or security auditing.

### Agent Definition
Agents are defined in Markdown files with frontmatter that specifies their reasoning model and operational constraints.

```yaml
---
name: plugin-architect
description: Plugin architecture specialist. Use when deciding the right component mix, structure, and metadata for a new Cursor plugin.
model: inherit
readonly: true
---
```

**Field specifications:**
- `name`: Unique identifier for the agent. Example: `plugin-architect` [create-plugin/agents/plugin-architect.md:2]() or `advisor-subagent` [advisor/agents/advisor-subagent.md:2]().
- `description`: A brief explanation of the agent's function [create-plugin/agents/plugin-architect.md:3]().
- `model`: Can be set to `inherit` (default) to use the user's currently selected model or a specific model identifier (e.g., `grok-4.6[effort=xhigh]` used by `advisor-subagent` [advisor/agents/advisor-subagent.md:4]()).
- `readonly`: If `true`, the agent cannot modify files directly unless explicitly permitted [create-plugin/agents/plugin-architect.md:5]().

Sources: [create-plugin/agents/plugin-architect.md:1-6](), [advisor/agents/advisor-subagent.md:1-6]()

---

## Commands

Commands provide single-action user operations triggered directly from the terminal or chat interface.

### Command Configuration
Commands are defined via string paths or glob patterns in the `commands` manifest property or handled dynamically via skills (e.g., `/advisor`, `/advisor ask`, `/advisor off` as defined in [advisor/skills/advisor/SKILL.md:21-31]()).

Sources: [advisor/skills/advisor/SKILL.md:21-31]()

---

## Hooks

Hooks allow plugins to react to editor lifecycle events. They are configured in a `hooks.json` file, which is referenced in the plugin's `plugin.json` [advisor/.cursor-plugin/plugin.json:32]().

### Hook Configuration
Hooks specify editor events and the corresponding shell commands or scripts to execute [advisor/hooks/hooks.json:1-27]().

```json
{
  "version": 1,
  "hooks": {
    "afterFileEdit": [
      {
        "command": "bash \"${CURSOR_PLUGIN_ROOT}/hooks/mark-pending.sh\""
      }
    ],
    "afterAgentResponse": [
      {
        "command": "bash \"${CURSOR_PLUGIN_ROOT}/hooks/capture-response.sh\""
      }
    ],
    "subagentStop": [
      {
        "command": "bash \"${CURSOR_PLUGIN_ROOT}/hooks/record-consult.sh\"",
        "matcher": "^advisor-subagent$"
      }
    ],
    "stop": [
      {
        "command": "bash \"${CURSOR_PLUGIN_ROOT}/hooks/stop-hook.sh\"",
        "loop_limit": 3
      }
    ]
  }
}
```

**Key Hook Types:**
- `afterFileEdit`: Triggered after a file is modified. Used by `advisor` to mark pending consultations [advisor/hooks/hooks.json:4-8]().
- `afterAgentResponse`: Triggered after an assistant response is generated. Used by `advisor` to capture response tails [advisor/hooks/hooks.json:9-13]().
- `subagentStop`: Triggered when a subagent finishes execution. Used by `advisor` to log consult records matching `^advisor-subagent$` [advisor/hooks/hooks.json:14-19]().
- `stop`: Triggered when an AI interaction turn ends. Used by `advisor` to enforce stop-hook validation [advisor/hooks/hooks.json:20-25]().

Sources: [advisor/hooks/hooks.json:1-27]()

---

## MCP Servers

Model Context Protocol (MCP) servers allow Cursor to communicate with external tools and data sources. They are configured through `mcp.json` or the `mcpServers` manifest block [create-plugin/skills/review-plugin-submission/SKILL.md:24]().

Sources: [create-plugin/skills/review-plugin-submission/SKILL.md:24]()

---

## Component Data Flow and Architecture

The following diagrams illustrate how natural language intent is mapped to technical entities and how components interact during a plugin's lifecycle.

### Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        IntentNL[""User asks to enable advisor mode""]
        GuidelineNL[""User wants plugin quality gates enforced""]
        PersonaNL[""User needs plugin architecture specialist""]
        EventNL[""Editor triggers file edit event""]
    end

    subgraph "Code Entity Space"
        SkillKey["plugin.json: skills"]
        RuleKey["plugin.json: rules"]
        AgentKey["plugin.json: agents"]
        HookKey["plugin.json: hooks"]
    end

    subgraph "File System"
        SkillFile["advisor/skills/advisor/SKILL.md"]
        RuleFile["create-plugin/rules/plugin-quality-gates.mdc"]
        AgentFile["create-plugin/agents/plugin-architect.md"]
        HookConfigFile["advisor/hooks/hooks.json"]
    end

    IntentNL --> SkillKey
    SkillKey --> SkillFile

    GuidelineNL --> RuleKey
    RuleKey --> RuleFile

    PersonaNL --> AgentKey
    AgentKey --> AgentFile

    EventNL --> HookKey
    HookKey --> HookConfigFile
```

Sources: [advisor/.cursor-plugin/plugin.json:30-32](), [advisor/skills/advisor/SKILL.md:1-11](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/agents/plugin-architect.md:1-6](), [advisor/hooks/hooks.json:1-27]()

### Plugin Component Loading Sequence

```mermaid
sequenceDiagram
    participant Client as "CursorClient"
    participant PluginManifest as "plugin.json"
    participant FS as "File System"
    participant HookConfig as "hooks.json"

    Client->>PluginManifest: Read "skills" path (e.g., "./skills/")
    PluginManifest-->>Client: Returns path
    Client->>FS: Scan for SKILL.md files (e.g., advisor/skills/advisor/SKILL.md)
    FS-->>Client: Indexed Skill Definitions

    Client->>PluginManifest: Read "rules" path (e.g., "./rules/")
    PluginManifest-->>Client: Returns path
    Client->>FS: Scan for .mdc files (e.g., create-plugin/rules/plugin-quality-gates.mdc)
    FS-->>Client: Indexed Rule Definitions

    Client->>PluginManifest: Read "agents" path (e.g., "./agents/")
    PluginManifest-->>Client: Returns path
    Client->>FS: Scan for .md files (e.g., create-plugin/agents/plugin-architect.md)
    FS-->>Client: Indexed Agent Definitions

    Client->>PluginManifest: Read "hooks" path (e.g., "./hooks/hooks.json")
    PluginManifest-->>Client: Returns path
    Client->>HookConfig: Load hooks.json (e.g., advisor/hooks/hooks.json)
    HookConfig-->>Client: Returns lifecycle event definitions
    Client->>FS: Register hook handlers (e.g., mark-pending.sh)
    FS-->>Client: Hooks registered successfully
```

Sources: [advisor/.cursor-plugin/plugin.json:30-32](), [advisor/skills/advisor/SKILL.md:1-11](), [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [create-plugin/agents/plugin-architect.md:1-6](), [advisor/hooks/hooks.json:1-27]()

---

## Validation and Quality Gates

Every component type is validated against schema definitions and quality rules before publication or local execution [create-plugin/skills/review-plugin-submission/SKILL.md:14-35]().

| Gate | Check | Source |
|------|-------|--------|
| **Manifest Structure** | Required `name` and metadata fields parsing correctly | [create-plugin/skills/review-plugin-submission/SKILL.md:14-17]() |
| **Component Discovery** | Valid paths for skills, rules, agents, commands, and hooks | [create-plugin/skills/review-plugin-submission/SKILL.md:18-24]() |
| **Frontmatter Validation** | Required metadata fields present in markdown frontmatter | [create-plugin/skills/review-plugin-submission/SKILL.md:25-28]() |

Sources: [create-plugin/skills/review-plugin-submission/SKILL.md:14-35]()

---

# Page: Quality Gates and Validation

# Quality Gates and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [create-plugin/CHANGELOG.md](create-plugin/CHANGELOG.md)
- [create-plugin/LICENSE](create-plugin/LICENSE)
- [create-plugin/agents/plugin-architect.md](create-plugin/agents/plugin-architect.md)
- [create-plugin/rules/plugin-quality-gates.mdc](create-plugin/rules/plugin-quality-gates.mdc)
- [create-plugin/skills/create-plugin-scaffold/SKILL.md](create-plugin/skills/create-plugin-scaffold/SKILL.md)
- [create-plugin/skills/review-plugin-submission/SKILL.md](create-plugin/skills/review-plugin-submission/SKILL.md)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)

</details>



This page explains the three-tier validation system that ensures plugin quality, schema compliance, and marketplace integrity within the `cursor/plugins` repository. The system provides continuous feedback during development (`plugin-quality-gates` rule), comprehensive pre-submission audits (`review-plugin-submission` skill), and automated CI/CD schema and version parity enforcement (`validate-plugins.mjs` script).

Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [scripts/validate-plugins.mjs:1-154]()

---

## Three-Tier Validation Architecture

The validation system operates at three distinct checkpoints, catching errors with increasing rigor from development to continuous integration. This architecture bridges natural language requirements in rules and skills to formal code constraints defined in JSON schemas and automated Node scripts.

### Validation Flow Diagram

```mermaid
graph TB
    subgraph "Tier 1: Development-Time"
        PQG["plugin-quality-gates.mdc<br/>Continuous validation during editing"]
    end
    
    subgraph "Tier 2: Pre-Submission"
        RPS["review-plugin-submission<br/>SKILL.md<br/>Comprehensive audit before PR"]
    end
    
    subgraph "Tier 3: CI/CD Enforcement"
        VP["validate-plugins.mjs<br/>AJV schema validator & parity check"]
        GHA[".github/workflows/<br/>validate-plugins.yml"]
    end
    
    subgraph "Schema Contracts (Code Entity Space)"
        PS["schemas/plugin.schema.json<br/>Plugin manifest contract"]
        MS["schemas/marketplace.schema.json<br/>Marketplace contract"]
    end
    
    subgraph "Target Artifacts"
        PM[".cursor-plugin/plugin.json"]
        MKT[".cursor-plugin/marketplace.json"]
        CMKT[".claude-plugin/marketplace.json"]
    end
    
    PQG -->|"validates during dev"| PM
    RPS -->|"audits pre-submission"| PM
    RPS -->|"verifies integration"| MKT
    
    PS -->|"defines contract"| PM
    MS -->|"defines contract"| MKT
    
    PS -->|"compiled by Ajv"| VP
    MS -->|"compiled by Ajv"| VP
    
    VP -->|"validates on PR"| PM
    VP -->|"validates on PR"| MKT
    VP -->|"validates on PR"| CMKT
    GHA -->|"triggers"| VP
```

| Tier | Component | When | What It Catches | Blocking |
|------|-----------|------|-----------------|----------|
| 1 | `plugin-quality-gates` | During editing | Missing manifest, absolute paths, missing frontmatter | No |
| 2 | `review-plugin-submission` | Before PR creation | Incomplete metadata, broken paths, documentation gaps | No |
| 3 | `validate-plugins.mjs` | On PR submission | Schema violations, type mismatches, version drift between manifests | Yes |

Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15](), [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

---

## Tier 1: Development-Time Validation

The `plugin-quality-gates` rule provides continuous, non-blocking validation feedback while authoring plugins. It runs automatically during development when the `create-plugin` ruleset is active.

### Rule Logic and Triggers

```mermaid
graph LR
    PQG["plugin-quality-gates.mdc"]
    
    subgraph "Validation Checks (Natural Language to Code)"
        C1["Manifest exists check"]
        C2["Relative path check"]
        C3["File existence check"]
        C4["Frontmatter validation"]
        C5["Default path enforcement"]
    end
    
    PQG --> C1
    PQG --> C2
    PQG --> C3
    PQG --> C4
    PQG --> C5
    
    C1 -.->|"targets"| M1[".cursor-plugin/plugin.json"]
    C2 -.->|"validates"| M2["component paths"]
    C3 -.->|"verifies"| M3["skills/, rules/, agents/"]
    C4 -.->|"parses"| M4["YAML frontmatter"]
    C5 -.->|"enforces"| M5["~/.cursor/plugins/local/"]
```

The rule enforces core quality gates defined in [create-plugin/rules/plugin-quality-gates.mdc:8-15]():

1. **Manifest Existence**: Ensures `.cursor-plugin/plugin.json` exists and includes a valid `name` [create-plugin/rules/plugin-quality-gates.mdc:10]().
2. **Path Validation**: Rejects absolute paths and parent traversal (`..`) to ensure portability [create-plugin/rules/plugin-quality-gates.mdc:11]().
3. **File Resolution**: Verifies that declared component paths match real files and folders [create-plugin/rules/plugin-quality-gates.mdc:12]().
4. **Frontmatter Validity**: Checks that rules, skills, agents, and commands include required YAML frontmatter metadata [create-plugin/rules/plugin-quality-gates.mdc:13]().
5. **Local Development**: Guides saving new plugins to `~/.cursor/plugins/local/<plugin-name>/` for immediate availability [create-plugin/rules/plugin-quality-gates.mdc:15]().

The rule has `alwaysApply: true` [create-plugin/rules/plugin-quality-gates.mdc:3](), ensuring it is active whenever a developer is editing files within the plugin context.

Sources: [create-plugin/rules/plugin-quality-gates.mdc:1-15]()

---

## Tier 2: Pre-Submission Review

The `review-plugin-submission` skill provides a comprehensive audit before creating a pull request. It performs semantic validation that goes beyond basic schema compliance to guarantee marketplace readiness.

### Audit Workflow

The skill follows a five-step workflow defined in [create-plugin/skills/review-plugin-submission/SKILL.md:13-35]():

1. **Manifest Validity**: Verifies `.cursor-plugin/plugin.json` exists, uses valid kebab-case for `name`, and has coherent metadata (`description`, `version`, `author`, `license`) [create-plugin/skills/review-plugin-submission/SKILL.md:14-18]().
2. **Component Discoverability**: Verifies standard paths: `skills/*/SKILL.md`, `rules/` (.mdc), `agents/` (.md), `commands/` (.md/.txt), `hooks/hooks.json`, and `mcp.json` [create-plugin/skills/review-plugin-submission/SKILL.md:19-24]().
3. **Component Metadata**: Validates that all components include `name` and `description` frontmatter [create-plugin/skills/review-plugin-submission/SKILL.md:25-28]().
4. **Repository Integration**: For marketplace repos, ensures the plugin entry exists in `.cursor-plugin/marketplace.json` and that the `source` path is correct [create-plugin/skills/review-plugin-submission/SKILL.md:29-31]().
5. **Documentation Quality**: Checks that `README.md` states the purpose and usage, and that the logo path is valid [create-plugin/skills/review-plugin-submission/SKILL.md:32-35]().

Sources: [create-plugin/skills/review-plugin-submission/SKILL.md:1-49]()

---

## Tier 3: CI/CD Schema Enforcement

The `scripts/validate-plugins.mjs` script provides automated, blocking validation on all pull requests that modify plugin manifests, schemas, or workflow definitions.

### Validation Script Logic

The script uses `Ajv` and `ajv-formats` to compile and enforce strict JSON Schema definitions [scripts/validate-plugins.mjs:6-26]().

```mermaid
graph TD
    subgraph "scripts/validate-plugins.mjs"
        LOAD["loadJSON()"]
        COMPILE["ajv.compile()"]
        VAL_MKT["validateMarketplace()"]
        VAL_PLG["validatePlugin()"]
        PARITY["Version Parity Check"]
        FAIL["fail() / errors++"]
    end

    LOAD -->|"schemas/marketplace.schema.json"| COMPILE
    LOAD -->|"schemas/plugin.schema.json"| COMPILE
    
    COMPILE --> VAL_MKT
    COMPILE --> VAL_PLG
    
    VAL_MKT -->|"checks .cursor-plugin/marketplace.json"| FAIL
    VAL_PLG -->|"checks every plugin source & plugin.json"| FAIL
    VAL_PLG -->|"checks .claude-plugin/marketplace.json"| FAIL
    
    VAL_PLG --> PARITY
    PARITY -->|"mismatched manifest versions"| FAIL
    
    FAIL -->|"if errors > 0"| EXIT1["process.exit(1)"]
    FAIL -->|"if errors == 0"| EXIT0["process.exit(0)"]
```

1. **Marketplace Validation**: Loads `.cursor-plugin/marketplace.json` and validates it against `schemas/marketplace.schema.json` [scripts/validate-plugins.mjs:35-49]().
2. **Plugin Validation**: Iterates through the `plugins` array in the marketplace manifest. For each entry, it:
   * Verifies the source directory exists [scripts/validate-plugins.mjs:57-62]().
   * Verifies `.cursor-plugin/plugin.json` exists [scripts/validate-plugins.mjs:65-70]().
   * Validates the manifest against `schemas/plugin.schema.json` using `validatePlugin()` [scripts/validate-plugins.mjs:74-85]().
   * Ensures the `name` in `marketplace.json` matches the `name` inside `plugin.json` [scripts/validate-plugins.mjs:87-92]().
3. **Claude Marketplace and Dual Manifest Checks**: Inspects `.claude-plugin/marketplace.json` entries and corresponding `.claude-plugin/plugin.json` manifests to ensure naming alignment [scripts/validate-plugins.mjs:95-117]().
4. **Version Parity Enforcement**: Aggregates all manifest paths (`.cursor-plugin/plugin.json`, `.claude-plugin/plugin.json`, `plugin.json`) for each source directory and asserts that no version drift exists across them [scripts/validate-plugins.mjs:119-145]().

### CI/CD Integration

Validation is executed via GitHub Actions (`.github/workflows/validate-plugins.yml`) on any pull request touching marketplace files, schemas, or scripts [.github/workflows/validate-plugins.yml:3-13](). The workflow installs dependencies and runs `node scripts/validate-plugins.mjs` as a blocking check [.github/workflows/validate-plugins.yml:25-29]().

Sources: [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

---

## Schema Contracts

The system relies on two primary JSON Schema definitions forming the code entity space for marketplaces and individual plugins.

### Plugin Manifest Schema (`plugin.schema.json`)

Defines the structure of a single plugin's metadata and component discovery [schemas/plugin.schema.json:4-5]().

| Property | Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | **Required** | Kebab-case identifier [schemas/plugin.schema.json:10-15](). |
| `version` | string | Optional | Semantic version [schemas/plugin.schema.json:24-27](). |
| `minClientVersions` | object | Optional | Client gating for `cursor`, `grokbot`, or `sand` [schemas/plugin.schema.json:28-31](). |
| `author` | object | Optional | Includes `name` and `email` [schemas/plugin.schema.json:120-136](). |
| `commands` | string \| array | Optional | Path(s) to command files [schemas/plugin.schema.json:73-76](). |
| `agents` | string \| array | Optional | Path(s) to agent files [schemas/plugin.schema.json:77-80](). |
| `skills` | string \| array | Optional | Path(s) to skill files [schemas/plugin.schema.json:81-84](). |
| `rules` | string \| array | Optional | Path(s) to rule files [schemas/plugin.schema.json:85-88](). |
| `mcpServers` | string \| array \| object | Optional | MCP configuration [schemas/plugin.schema.json:114-117](). |

The schema enforces `additionalProperties: false` to prevent typos in manifest keys [schemas/plugin.schema.json:8]().

### Marketplace Schema (`marketplace.schema.json`)

Defines the registry of plugins within a marketplace repository [schemas/marketplace.schema.json:4-5]().

| Property | Type | Requirement | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | **Required** | Marketplace identifier [schemas/marketplace.schema.json:10-14](). |
| `owner` | object | Optional | Marketplace owner name and email [schemas/marketplace.schema.json:15-18](). |
| `plugins` | array | **Required** | List of `pluginEntry` objects [schemas/marketplace.schema.json:30-34](). |

Each `pluginEntry` requires a `name` (matching the plugin's internal name) and a `source` path to the plugin directory [schemas/marketplace.schema.json:54-79]().

Sources: [schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115]()

---

# Page: Publishing to the Marketplace

# Publishing to the Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [README.md](README.md)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>



This document covers the technical process of preparing and submitting a Cursor plugin to the official marketplace. It details marketplace registration within `.cursor-plugin/marketplace.json`, pre-submission validation via `scripts/validate-plugins.mjs`, schema enforcement using `schemas/marketplace.schema.json` and `schemas/plugin.schema.json`, asset conventions (`CHANGELOG.md`, `LICENSE`, `README.md`, and logos), and the automated CI/CD pull request validation workflow [.cursor-plugin/marketplace.json:1-10](), [schemas/marketplace.schema.json:1-115](), [schemas/plugin.schema.json:1-196](), [scripts/validate-plugins.mjs:1-154]().

---

## Marketplace Registration

The central registry for all published plugins is maintained in `.cursor-plugin/marketplace.json` at the repository root [.cursor-plugin/marketplace.json:1-10](). Every plugin—whether built-in or a third-party integration—must register an entry in this manifest to be indexed by the Cursor ecosystem.

### Marketplace Entry Structure

The marketplace manifest indexes plugins using an array of objects governed by `schemas/marketplace.schema.json` [schemas/marketplace.schema.json:1-35](). Each entry maps a unique identifier to its source directory or remote location.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique plugin identifier in lowercase kebab-case [.cursor-plugin/marketplace.json:12-12](), [schemas/marketplace.schema.json:59-64](). |
| `source` | string | Yes | Relative path from repository root to the plugin directory [.cursor-plugin/marketplace.json:13-13](), [schemas/marketplace.schema.json:65-69](). |
| `description` | string | No | Short description displayed in the marketplace [schemas/marketplace.schema.json:70-73](). |
| `minClientVersions` | object | No | Minimum client version gating keyed by client identifier (`cursor`, `grokbot`, `sand`) [schemas/marketplace.schema.json:74-78](). |

**Example marketplace entry:**
```json
{
  "name": "tailscale",
  "source": "third_party/tailscale",
  "description": "Let Grok Bot reach MCP servers on your private Tailscale network."
}
```

### Marketplace Structure Diagram

```mermaid
graph TD
    ROOT_MANIFEST[".cursor-plugin/marketplace.json"]
    PLUGINS_ARRAY["plugins[] array"]
    
    ENTRY_A["PluginEntry: teaching"]
    ENTRY_B["PluginEntry: tailscale"]
    
    DIR_A["teaching/.cursor-plugin/plugin.json"]
    DIR_B["third_party/tailscale/.cursor-plugin/plugin.json"]
    
    ROOT_MANIFEST --> PLUGINS_ARRAY
    
    PLUGINS_ARRAY --> ENTRY_A
    PLUGINS_ARRAY --> ENTRY_B
    
    ENTRY_A -->|"source: teaching"| DIR_A
    ENTRY_B -->|"source: third_party/tailscale"| DIR_B
    
    DIR_A -.->|"name validation"| ENTRY_A
    DIR_B -.->|"name validation"| ENTRY_B
```
Sources: [.cursor-plugin/marketplace.json:1-185](), [schemas/marketplace.schema.json:1-115](), [scripts/validate-plugins.mjs:52-93]()

---

## Automated Validation Pipeline

When code is pushed or a pull request is opened, GitHub Actions executes `.github/workflows/validate-plugins.yml`, running node-based validation suites [.github/workflows/validate-plugins.yml:1-35]().

### The `validate-plugins.mjs` Script

The validation logic is implemented in `scripts/validate-plugins.mjs`. It uses `ajv` and `ajv-formats` to compile and enforce the JSON schemas [scripts/validate-plugins.mjs:1-25]().

1. **Marketplace Parsing**: Loads and validates `.cursor-plugin/marketplace.json` against `schemas/marketplace.schema.json` [scripts/validate-plugins.mjs:35-49]().
2. **Directory & Manifest Verification**: Iterates over each entry in `marketplace.plugins`, verifying that the source directory and `.cursor-plugin/plugin.json` exist [scripts/validate-plugins.mjs:52-70]().
3. **Plugin Schema Compliance**: Validates each individual `.cursor-plugin/plugin.json` against `schemas/plugin.schema.json` [scripts/validate-plugins.mjs:72-85]().
4. **Name Synchronization**: Checks that `entry.name` in `marketplace.json` strictly matches `pluginJson.name` [scripts/validate-plugins.mjs:87-93]().
5. **Version Consistency**: Ensures that if multiple manifest formats exist (e.g. `.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json`), their declared versions match [scripts/validate-plugins.mjs:119-145]().

### Pre-Submission Checklist

Before submitting a plugin PR, ensure compliance with the following requirements:

| Component / Asset | Requirement | Code Pointer / Schema Reference |
|-------------------|-------------|----------------------------------|
| **Manifest** | `.cursor-plugin/plugin.json` must be valid JSON matching schema | `schemas/plugin.schema.json:1-196` |
| **Identifier** | `name` matches pattern `^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$` | `schemas/plugin.schema.json:10-15` |
| **Marketplace Entry** | Registered in `.cursor-plugin/marketplace.json` with matching name | `.cursor-plugin/marketplace.json:1-185` |
| **Changelog** | `CHANGELOG.md` present at plugin root detailing version history | `third_party/tailscale/CHANGELOG.md:1-30` |
| **License** | `LICENSE` file present specifying licensing terms (e.g. MIT) | `third_party/tailscale/LICENSE:1-22` |
| **README** | `README.md` present outlining installation, MCP notes, and setup | `third_party/tailscale/README.md:1-43` |
| **Logo** | Vector or image asset path specified in `logo` property | `third_party/tailscale/.cursor-plugin/plugin.json:18-18` |

Sources: [.cursor-plugin/marketplace.json:1-185](), [schemas/plugin.schema.json:1-196](), [scripts/validate-plugins.mjs:1-154](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/tailscale/CHANGELOG.md:1-29](), [third_party/tailscale/LICENSE:1-21](), [third_party/tailscale/README.md:1-42]()

---

## Pull Request Workflow and Code Entities

### PR Submission Process

1. **Implement Plugin**: Create the plugin folder (either at root or inside `third_party/`) containing `.cursor-plugin/plugin.json`, skills, rules, and documentation [README.md:1-3]().
2. **Register**: Add the plugin object to `.cursor-plugin/marketplace.json` [.cursor-plugin/marketplace.json:1-10]().
3. **Run Local Validation**: Execute the validation script to test schemas locally:
   ```bash
   node scripts/validate-plugins.mjs
   ```
4. **Open Pull Request**: Push changes and open a PR. The GitHub Actions workflow `.github/workflows/validate-plugins.yml` executes `validate-plugins.mjs` [.github/workflows/validate-plugins.yml:1-29]().

### Natural Language to Code Entity Space: Publishing Intent

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        INTENT_REGISTER["Register Plugin in Marketplace"]
        INTENT_VALIDATE["Audit Plugin Schema and Integrity"]
    end

    subgraph CodeEntitySpace
        MARKET_JSON[".cursor-plugin/marketplace.json"]
        PLUGIN_JSON[".cursor-plugin/plugin.json"]
        VALIDATE_SCRIPT["scripts/validate-plugins.mjs"]
        CI_WORKFLOW[".github/workflows/validate-plugins.yml"]
    end

    INTENT_REGISTER --> MARKET_JSON
    MARKET_JSON -.->|"references"| PLUGIN_JSON
    
    INTENT_VALIDATE --> VALIDATE_SCRIPT
    VALIDATE_SCRIPT --> CI_WORKFLOW
    VALIDATE_SCRIPT --> MARKET_JSON
    VALIDATE_SCRIPT --> PLUGIN_JSON
```
Sources: [.cursor-plugin/marketplace.json:1-10](), [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

### Natural Language to Code Entity Space: Validation Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        CHECK_SCHEMA["Validate JSON Schemas"]
        CHECK_SYNC["Verify Name Synchronization"]
        CHECK_ASSETS["Verify Asset Presence README CHANGELOG LICENSE Logo"]
    end

    subgraph CodeEntitySpace
        AJV_VALIDATOR["ajv instance in validate-plugins.mjs"]
        MARKET_SCHEMA["schemas/marketplace.schema.json"]
        PLUGIN_SCHEMA["schemas/plugin.schema.json"]
        COMPARE_NAMES["validatePluginNames check in validate-plugins.mjs"]
        FILE_EXISTS_CHECK["existsSync in validate-plugins.mjs"]
    end

    CHECK_SCHEMA --> AJV_VALIDATOR
    AJV_VALIDATOR --> MARKET_SCHEMA
    AJV_VALIDATOR --> PLUGIN_SCHEMA
    
    CHECK_SYNC --> COMPARE_NAMES
    COMPARE_NAMES --> MARKET_JSON[".cursor-plugin/marketplace.json"]
    COMPARE_NAMES --> PLUGIN_JSON[".cursor-plugin/plugin.json"]

    CHECK_ASSETS --> FILE_EXISTS_CHECK
    FILE_EXISTS_CHECK --> README_MD["README.md"]
    FILE_EXISTS_CHECK --> CHANGELOG_MD["CHANGELOG.md"]
    FILE_EXISTS_CHECK --> LICENSE_FILE["LICENSE"]
    FILE_EXISTS_CHECK --> LOGO_SVG["logo asset specified in plugin.json"]
```
Sources: [scripts/validate-plugins.mjs:1-154](), [schemas/marketplace.schema.json:1-115](), [schemas/plugin.schema.json:1-196](), [third_party/tailscale/.cursor-plugin/plugin.json:1-38](), [third_party/tailscale/CHANGELOG.md:1-29](), [third_party/tailscale/LICENSE:1-21](), [third_party/tailscale/README.md:1-42]()

---

## Common Validation Issues

When publishing plugins, developers frequently encounter these validation failures:

* **Schema Property Violations**: Including unknown properties in `plugin.json` when `additionalProperties: false` is enforced [schemas/plugin.schema.json:8-8]().
* **Name Discrepancies**: Mismatch between the marketplace entry `name` and the internal `.cursor-plugin/plugin.json` `name` field [scripts/validate-plugins.mjs:87-93]().
* **Missing Manifest Files**: Omitting `.cursor-plugin/plugin.json` within the source directory [scripts/validate-plugins.mjs:64-70]().
* **Version Drift Across Manifests**: Differing version strings between `.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json` [scripts/validate-plugins.mjs:139-145]().
* **Missing Documentation / Assets**: Failure to include `CHANGELOG.md`, `LICENSE`, or `README.md` alongside the plugin source [third_party/tailscale/CHANGELOG.md:1-29](), [third_party/tailscale/LICENSE:1-21](), [third_party/tailscale/README.md:1-42]().

Sources: [schemas/plugin.schema.json:1-196](), [scripts/validate-plugins.mjs:52-154](), [third_party/tailscale/CHANGELOG.md:1-29](), [third_party/tailscale/LICENSE:1-21](), [third_party/tailscale/README.md:1-42]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [pstack/agents/poteto-agent.md](pstack/agents/poteto-agent.md)
- [pstack/skills/architect/SKILL.md](pstack/skills/architect/SKILL.md)
- [pstack/skills/arena/SKILL.md](pstack/skills/arena/SKILL.md)
- [pstack/skills/how/SKILL.md](pstack/skills/how/SKILL.md)
- [pstack/skills/interrogate/SKILL.md](pstack/skills/interrogate/SKILL.md)
- [pstack/skills/poteto-mode/SKILL.md](pstack/skills/poteto-mode/SKILL.md)
- [pstack/skills/reflect/SKILL.md](pstack/skills/reflect/SKILL.md)
- [pstack/skills/setup-pstack/SKILL.md](pstack/skills/setup-pstack/SKILL.md)
- [pstack/skills/why/SKILL.md](pstack/skills/why/SKILL.md)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)
- [third_party/x/.cursor-plugin/plugin.json](third_party/x/.cursor-plugin/plugin.json)
- [third_party/x/CHANGELOG.md](third_party/x/CHANGELOG.md)
- [third_party/x/LICENSE](third_party/x/LICENSE)
- [third_party/x/README.md](third_party/x/README.md)
- [third_party/x/assets/logo.svg](third_party/x/assets/logo.svg)
- [third_party/x/mcp.json](third_party/x/mcp.json)
- [third_party/x/skills/x-api-mcp-guide/SKILL.md](third_party/x/skills/x-api-mcp-guide/SKILL.md)

</details>



This glossary defines codebase-specific terms, domain concepts, jargon, abbreviations, and architectural patterns used across the Cursor plugins repository (`cursor/plugins`). It provides onboarding engineers with precise definitions, data flow insights, and code pointers.

Sources: [.cursor-plugin/marketplace.json:1-10](), [README.md:1-5]()

## Marketplace & Manifest Terms

### Marketplace Manifest
The central registry file located at `.cursor-plugin/marketplace.json` [.cursor-plugin/marketplace.json:1-10](). It defines the marketplace metadata, owner details, and an array of available official and third-party plugins with their names, source directories, and descriptions [README.md:3-5]().

### Plugin Manifest
A per-plugin metadata file located at `<plugin-dir>/.cursor-plugin/plugin.json` [README.md:3-4](). It declares the plugin name, version, author, category, keywords, and pointers to its component directories (such as `skills/`, `agents/`, and `rules/`) [pstack/.cursor-plugin/plugin.json:1-31]().

### `minClientVersions`
A gating mechanism in plugin manifests or marketplace entries that specifies the minimum required version of client hosts (such as `cursor`, `grokbot`, or `sand`) needed to load or execute specific plugin capabilities or integrations [third_party/tailscale/.cursor-plugin/plugin.json:1-9]().

### Harness Tree
A directory structure mirroring an official plugin tree (such as `pstack`) adapted for alternative agent runners like Claude Code, maintained via synchronization scripts and adapter shims [pstack/skills/poteto-mode/SKILL.md:11-12]().

**Natural Language to Code: Manifest and Registry Indexing**
Title: "Marketplace Loading Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        IDE[""Cursor IDE Startup""]
        CLI[""Plugin Installation""]
    end

    subgraph "Code Entity Space (.cursor-plugin/marketplace.json)"
        IDE -- "reads registry" --> MP[".cursor-plugin/marketplace.json"]
        CLI -- "validates source" --> MP
    end

    subgraph "Code Entity Space (Per-Plugin)"
        MP -- "resolves path" --> PJSON["plugin.json"]
        PJSON -- "loads assets" --> SKILLS["skills/ and agents/"]
    end
```
Sources: [.cursor-plugin/marketplace.json:1-10](), [README.md:1-5](), [pstack/.cursor-plugin/plugin.json:1-31](), [third_party/tailscale/.cursor-plugin/plugin.json:1-9]()

---

## Core Agent Systems & Protocols

### MCP (Model Context Protocol)
A standardized protocol used to connect coding agents and LLMs to external tools, databases, and third-party SaaS APIs via structured JSON-RPC messages over stdio or HTTP endpoints [third_party/x/mcp.json:1-10]().

### Hosted Placement
An architecture where the Model Context Protocol server is hosted remotely by a provider (e.g., `https://api.x.com/mcp`) rather than requiring a local bridge or local runtime installation [third_party/x/CHANGELOG.md:24-33](). This term is used interchangeably with "Hosted MCP".

### Dynamic Client Registration
An OAuth-based onboarding pattern where a plugin registers its client identity and callback URLs dynamically with a third-party service during initial connection to mint API credentials securely without hardcoded keys.

### Ralph Loop
An iterative, self-referential AI loop inspired by the "Ralph Wiggum technique" where an agent repeatedly evaluates a prompt or script via stop hooks until a defined completion promise or condition is met [README.md:14-14](). The `ralph-loop` plugin implements this.

### Andon
An operational control mechanism (derived from lean manufacturing) implemented within orchestration workflows to halt parallel execution immediately when a failure or blocker is detected, preventing downstream slop propagation. This is a core feature of the `orchestrate` plugin.

### Advisor Checkpoint
A structured intervention point managed by the `advisor` plugin where an agent pauses before major decisions, when encountering blockers, or prior to declaring completion to consult a higher-tier reasoning model [README.md:22-22](). The state of this checkpoint is stored in `.cursor/advisor/state.json`.

### The Algorithm (dyl-stack)
A core principle within the `dyl-stack` plugin, emphasizing root-cause analysis over symptom patches and a rigorous, verified delivery process [README.md:23-23](). It guides the agent's approach to problem-solving and code generation.

### Origin Native vs Mirror Repos
A distinction within the Cursor Origin API, where a "native" repository is created directly on Origin and has full read/write capabilities, while a "mirror" repository is a GitHub mirror with limited functionality (e.g., most write operations return `403`) [origin-apps/skills/origin-api/SKILL.md:34-39]().

Sources: [README.md:14-23](), [third_party/x/mcp.json:1-10](), [third_party/x/CHANGELOG.md:24-33](), [origin-apps/skills/origin-api/SKILL.md:34-39]()

---

## pstack Domain Concepts

### `poteto-mode`
The primary high-rigor orchestration skill in the `pstack` plugin [pstack/README.md:31-33](). It functions as a persistent sticky mode across chat turns, enforcing non-negotiable engineering rules, initializing todolists, and selecting matching playbooks [pstack/skills/poteto-mode/SKILL.md:1-36]().

### Playbook
A pre-defined sequence of operational steps for a specific task category (e.g., `bug-fix`, `refactoring`, `prototype`, `autonomous-run`) [pstack/README.md:52-78](). Playbooks are copied verbatim into the agent's task state upon invocation [pstack/README.md:83-86](). The `poteto-mode` skill selects the appropriate playbook based on the user's request.

### Arena
A design and code bakeoff runner managed by the `arena` skill [pstack/skills/architect/SKILL.md:31-33](). It spawns multiple distinct model runner instances in parallel to explore alternative architectural sketches and synthesizes their outputs into a single robust design package [pstack/skills/architect/SKILL.md:29-41](). The `architect` skill utilizes `arena` for design exploration.

### Swarm Verification
A parallel execution pattern enabled by the `swarm` skill where multiple subagents test hypotheses, run coverage matrices, or explore partitioned solution spaces concurrently [pstack/skills/poteto-mode/SKILL.md:23-23]().

### Statechart / TLA+ / TLC
Formal verification tooling integrated into `pstack` where agents author TLA+ specifications and run TLC model checkers (via Java runtime environments) to prove system invariants and explore state transitions.

### Code Judo
A design philosophy emphasizing leveraging existing framework primitives and type systems rather than writing custom wrappers or procedural boilerplate code. This is a principle within `pstack`.

### 1k-Line Rule
A harsh code-quality and maintainability threshold enforced by review subagents that flags overly complex modules or monolithic functions exceeding size and complexity limits. This is a principle within `thermos` and `pstack`.

### Principles Index
A structured set of foundational engineering constraints in `pstack` (e.g., Laziness Protocol, Foundational Thinking, Boundary Discipline) that agents must evaluate and cite when making architectural decisions [pstack/skills/poteto-mode/SKILL.md:37-60](). These principles are defined in individual `SKILL.md` files like `principle-laziness-protocol`.

**Natural Language to Code: pstack Mode Execution Flow**
Title: "pstack Execution and Playbook Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ[""/poteto-mode fix regression""]
        DESK[""Architect this module""]
    end

    subgraph "Code Entity Space (pstack/skills/poteto-mode/SKILL.md)"
        REQ -- "activates" --> MODE["Poteto Mode Skill"]
        MODE -- "selects playbook" --> PB["playbooks/bug-fix.md"]
    end

    subgraph "Code Entity Space (pstack/skills/architect/SKILL.md)"
        DESK -- "invokes" --> ARCH["Architect Skill"]
        ARCH -- "spawns runners" --> ARENA["Arena Skill"]
        ARENA -- "parallel eval" --> SUB["Task subagents"]
    end
```
Sources: [pstack/README.md:31-85](), [pstack/skills/poteto-mode/SKILL.md:1-60](), [pstack/skills/architect/SKILL.md:29-41]()

---

## Third-Party Integration Concepts

### Connection Code
A short-lived, single-use code provided by a third-party service (e.g., `x-money`) that a user enters into the Cursor client to authorize a connection, often part of an OAuth 2.1 + PKCE flow [third_party/x/skills/x-api-mcp-guide/SKILL.md:1-10]().

### Confirmation Token
A unique, time-sensitive token used in two-phase confirmation protocols, particularly for sensitive operations like financial transactions (e.g., in `eToro Trading`), requiring explicit user approval before execution.

### Idempotency Key
A unique value included in API requests to ensure that a request is processed only once, even if it is sent multiple times due to network issues or retries. This is crucial for transactional safety in integrations like `x-money`.

### Dynamic Client Registration
An OAuth-based onboarding pattern where a plugin registers its client identity and callback URLs dynamically with a third-party service during initial connection to mint API credentials securely without hardcoded keys.

### Entra ID
Microsoft Entra ID (formerly Azure Active Directory), an identity and access management service used for authenticating and authorizing users and applications, particularly for Microsoft 365 integrations (e.g., Outlook, OneDrive, SharePoint). OAuth flows for these integrations often leverage Entra ID.

### Tailnet
A private Tailscale mesh network connecting devices and MCP servers securely, configured via ACL grants, node attributes like `custom:grokbot`, and device postures [third_party/tailscale/README.md:1-10]().

### Owned-Data Discount
A commercial and architectural term referring to automatic developer tier pricing or starter credit grants applied when connecting proprietary platform MCPs (such as developer tool integrations).

### Credit Balance Mechanics
The real-time runtime monitoring pattern used by integrations like `x` to query endpoint usage credits (`get_usage_credits`) prior to executing expensive operations, preventing unauthorized billing or failures [third_party/x/skills/x-api-mcp-guide/SKILL.md:32-50]().

**Natural Language to Code: X MCP Credit Check Flow**
Title: "X MCP Credit Check Flow"
```mermaid
graph TD
    USER_ACTION[""User initiates X action""] --> AGENT[""Agent (e.g., GrokBot)""]
    AGENT -- "Calls get_usage_credits()" --> X_MCP_GUIDE[""third_party/x/skills/x-api-mcp-guide/SKILL.md""]
    X_MCP_GUIDE -- "Invokes GET /2/usage/credits" --> X_API[""X API (https://api.x.com/mcp)""]
    X_API -- "Returns {total_balance}" --> X_MCP_GUIDE
    X_MCP_GUIDE -- "Caches {credits}" --> AGENT
    AGENT -- "Checks {credits} vs. job cost" --> DECISION{""Is there enough credit?"}
    DECISION -- "Yes" --> EXECUTE_X_CALL[""Execute X API call""]
    DECISION -- "No" --> NOTIFY_USER[""Notify user: 'You have $0.00 in credits.'"""]
    NOTIFY_USER -- "Suggests console.x.com" --> USER_ACTION
```
Sources: [third_party/x/skills/x-api-mcp-guide/SKILL.md:32-50](), [third_party/x/CHANGELOG.md:5-10](), [third_party/tailscale/README.md:1-10]()