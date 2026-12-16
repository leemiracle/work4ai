<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 8 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The Plugin System provides a distribution mechanism for bundling and installing collections of agents, skills, hooks, instructions, and configurations as cohesive packages. This page covers plugin architecture, the marketplace registry, manifest format, build pipeline, and distribution channels.

For information about individual resource types that plugins bundle, see [Custom Agents](#2), [Agent Skills](#3), [Custom Instructions](#4), and [Hooks and Event-Driven Automation](#7).

---

## Plugin Architecture and Composition

Plugins are **curated bundles** that package multiple resource types together for installation via GitHub Copilot CLI or VS Code. Each plugin is a directory containing a `plugin.json` manifest and references to bundled resources.

### Plugin Manifest Structure

Every plugin must include a `.github/plugin/plugin.json` file that defines its metadata and contents:

```mermaid
graph TB
    subgraph "Plugin Directory Structure"
        PluginRoot["plugins/{plugin-name}/"]
        PluginManifest["plugins/{plugin-name}/.github/plugin/plugin.json"]
        AgentsDir["plugins/{plugin-name}/agents/*.agent.md"]
        SkillsDir["plugins/{plugin-name}/skills/*/SKILL.md"]
        InstructionsDir["plugins/{plugin-name}/instructions/*.instructions.md"]
        HooksDir["plugins/{plugin-name}/hooks/"]
        README["plugins/{plugin-name}/README.md"]
    end

    subgraph "Manifest Contents (plugin.json)"
        Name["name: string"]
        Description["description: string"]
        Version["version: semver"]
        Author["author: {name, url}"]
        Keywords["keywords: string[]"]
        AgentsArray["agents: string[]"]
        SkillsArray["skills: string[]"]
        CommandsArray["commands: string[]"]
    end

    PluginRoot --> PluginManifest
    PluginRoot --> AgentsDir
    PluginRoot --> SkillsDir
    PluginRoot --> InstructionsDir
    PluginRoot --> HooksDir
    PluginRoot --> README

    PluginManifest --> Name
    PluginManifest --> Description
    PluginManifest --> Version
    PluginManifest --> Author
    PluginManifest --> Keywords
    PluginManifest --> AgentsArray
    PluginManifest --> SkillsArray
    PluginManifest --> CommandsArray
```

**Plugin Manifest Fields**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique plugin identifier, must match folder name [AGENTS.md:123-123]() |
| `description` | string | Short description of plugin purpose [AGENTS.md:124-124]() |
| `version` | string | Semantic version (e.g., "1.0.0") [AGENTS.md:125-125]() |
| `agents` | string[] | Relative paths to agent files or directories [AGENTS.md:126-126]() |
| `skills` | string[] | Relative paths to skill folders [AGENTS.md:126-126]() |

### Local vs External Plugins

The marketplace supports two plugin source types:

**Local Plugins** have their source code in the `plugins/` directory of the repository [AGENTS.md:120-120]().

**External Plugins** reference other repositories (GitHub, npm, pip) and are defined in `plugins/external.json` [plugins/external.json:1-131]().

Sources: [AGENTS.md:120-129](), [.github/plugin/marketplace.json:11-171](), [plugins/external.json:1-131]()

For details, see [Plugin Architecture and Marketplace](#8.1).

---

## Marketplace Registry

The `marketplace.json` file serves as the central registry for all available plugins. It is automatically generated from all plugins during the build process [AGENTS.md:127-127]().

### Marketplace Structure

```mermaid
graph LR
    subgraph "marketplace.json Schema"
        Root["marketplace.json"]
        Metadata["metadata: {description, version}"]
        Owner["owner: {name, email}"]
        PluginsArray["plugins: Plugin[]"]

        Root --> Metadata
        Root --> Owner
        Root --> PluginsArray
    end

    subgraph "Plugin Entry Example"
        PluginName["name: 'acreadiness-cockpit'"]
        PluginSource["source: 'plugins/acreadiness-cockpit'"]
        PluginDesc["description: 'Drive Microsoft AgentRC...'"]
        PluginVersion["version: '1.0.0'"]
    end

    PluginsArray --> PluginName
    PluginsArray --> PluginSource
    PluginsArray --> PluginDesc
    PluginsArray --> PluginVersion
```

**Marketplace Metadata**

Sources: [.github/plugin/marketplace.json:1-11]()

```json
{
  "name": "awesome-copilot",
  "metadata": {
    "description": "Community-driven collection of GitHub Copilot plugins, agents, prompts, and skills",
    "version": "1.0.0"
  },
  "owner": {
    "name": "GitHub",
    "email": "copilot@github.com"
  },
  "plugins": [...]
}
```

### Plugin Discovery and Installation

The Awesome Copilot marketplace is a default plugin source, enabling discovery in CLI and VS Code [docs/README.plugins.md:5-5]().

**Copilot CLI Installation**
```bash
copilot plugin install <plugin-name>@awesome-copilot
```

**VS Code Installation**
- Search view: `@agentPlugins` [docs/README.plugins.md:23-23]()
- Command Palette: `Chat: Plugins` [docs/README.plugins.md:24-24]()

For details, see [Plugin Architecture and Marketplace](#8.1).

---

## Marketplace Generation Pipeline

The `generate-marketplace.mjs` script (orchestrated via `npm run build`) automates marketplace creation by scanning local plugins and merging external plugin definitions [AGENTS.md:36-43]().

### Generation Process

```mermaid
graph TB
    subgraph "Input Sources"
        LocalManifests["plugins/*/.github/plugin/plugin.json"]
        ExternalJSON["plugins/external.json"]
    end

    subgraph "Build Logic (eng/generate-website-data.mjs)"
        Scanner["readExternalPlugins()"]
        Parser["parseFrontmatter()"]
        Validator["validate-plugins.mjs"]
    end

    subgraph "Output"
        Marketplace[".github/plugin/marketplace.json"]
    end

    LocalManifests --> Parser
    ExternalJSON --> Scanner
    Parser --> Validator
    Scanner --> Validator
    Validator --> Marketplace
```

**Generation Workflow**

1.  **Scan Local Plugins**: Iterate through the `plugins/` directory [AGENTS.md:120-120]().
2.  **Merge External Plugins**: Incorporate definitions from `plugins/external.json` [eng/generate-website-data.mjs:28-28]().
3.  **Validate**: Ensure manifests follow naming and structure rules [AGENTS.md:39-40]().
4.  **Write Output**: Generate consolidated `marketplace.json` [AGENTS.md:42-43]().

Sources: [AGENTS.md:36-43](), [eng/generate-website-data.mjs:23-28]()

---

## Plugin Manifest Format (`plugin.json`)

The `plugin.json` file defines all metadata and resource references for a plugin. It is located at `.github/plugin/plugin.json` within the plugin folder [AGENTS.md:122-122]().

### Manifest Requirements

| Requirement | Description |
|-------------|-------------|
| **name** | Must match folder name (lowercase with hyphens) [AGENTS.md:123-123]() |
| **description** | Clear description of plugin purpose [AGENTS.md:124-124]() |
| **version** | Semantic version string [AGENTS.md:125-125]() |
| **Resource Arrays** | `agents`, `commands`, and `skills` fields define content [AGENTS.md:126-126]() |

Sources: [AGENTS.md:120-129]()

For details, see [Plugin Manifest Format](#8.2).

---

## External Plugin Integration

External plugins reference resources hosted in other repositories, enabling the marketplace to serve as an aggregator for the broader ecosystem.

### `external.json` Structure

External plugins are defined in `plugins/external.json`. They include a `source` object specifying the repository and reference [plugins/external.json:1-27]().

```json
{
  "name": "agent-council",
  "description": "A runtime-portable 5-agent quality gate...",
  "version": "0.1.3",
  "source": {
    "source": "github",
    "repo": "Avyayalaya/agent-council",
    "ref": "v0.1.3"
  }
}
```

Sources: [plugins/external.json:1-131]()

For details, see [External Plugins Integration](#8.3).

---

## Creating and Publishing Plugins

### Directory Structure

A plugin requires a specific folder structure to be recognized by the build system:

```
plugins/
└── my-plugin/
    ├── .github/
    │   └── plugin/
    │       └── plugin.json          # Required manifest
    ├── agents/                      # Optional agents
    ├── skills/                      # Optional skills
    └── README.md                    # Plugin documentation
```

Sources: [AGENTS.md:120-129]()

### Creation Workflow

1.  **Create folder**: Use `npm run plugin:create -- --name <plugin-name>` [AGENTS.md:45-46]().
2.  **Define Manifest**: Edit `.github/plugin/plugin.json` [AGENTS.md:122-122]().
3.  **Add Resources**: Place agents in `agents/` and skills in `skills/` [AGENTS.md:126-126]().
4.  **Validate**: Run `npm run plugin:validate` [AGENTS.md:39-40]().
5.  **Build**: Run `npm run build` to update `marketplace.json` [AGENTS.md:36-37]().

Sources: [AGENTS.md:30-53](), [CONTRIBUTING.md:141-150]()

For details, see [Creating and Publishing Plugins](#8.4).

---

## Website Integration

The plugin system integrates with the documentation website for browsing and discovery. Metadata is extracted by `eng/generate-website-data.mjs` [eng/generate-website-data.mjs:4-7]().

### Website Data Flow

```mermaid
graph LR
    subgraph "Build Pipeline"
        GenWebsite["generate-website-data.mjs"]
        Marketplace["marketplace.json"]
    end

    subgraph "Website UI"
        PluginsPage["website/src/pages/extensions.astro"]
        Renderer["website/src/scripts/pages/extensions-render.ts"]
    end

    GenWebsite --> Marketplace
    Marketplace --> Renderer
    Renderer --> PluginsPage
```

Sources: [eng/generate-website-data.mjs:4-34](), [website/src/scripts/pages/extensions-render.ts:1-54]()

---

## Summary of `npm` Scripts

| Script | Command | Description |
|--------|---------|-------------|
| **Build** | `npm run build` | Generates README.md and marketplace.json [AGENTS.md:36-37]() |
| **Validate** | `npm run plugin:validate` | Validates all plugin manifests [AGENTS.md:39-40]() |
| **Create** | `npm run plugin:create` | Scaffolds a new plugin directory [AGENTS.md:45-46]() |
| **Marketplace** | `npm run plugin:generate-marketplace` | Generates marketplace.json only [AGENTS.md:42-43]() |

Sources: [AGENTS.md:30-53]()

---

