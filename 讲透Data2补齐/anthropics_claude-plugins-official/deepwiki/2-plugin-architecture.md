<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 2 Plugin Architecture · fetched 2026-11-22 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-dev/.claude-plugin/plugin.json](plugins/plugin-dev/.claude-plugin/plugin.json)
- [plugins/plugin-dev/README.md](plugins/plugin-dev/README.md)
- [plugins/plugin-dev/skills/mcp-integration/references/server-types.md](plugins/plugin-dev/skills/mcp-integration/references/server-types.md)
- [plugins/ralph-loop/.claude-plugin/plugin.json](plugins/ralph-loop/.claude-plugin/plugin.json)

</details>



This page gives a high-level overview of Claude Code plugin architecture: how plugin metadata and component types fit together, and how plugin-development guidance relates user intent to plugin files and workflows. Detailed component behavior belongs on the child pages listed below. [plugins/plugin-dev/README.md:3-17]()

Sources: [plugins/plugin-dev/README.md:3-17]()

## Core Plugin Structure

The repository’s plugin-development toolkit describes plugins as combinations of components such as commands, agents, skills, hooks, and MCP integrations. Components are selected to suit a plugin’s purpose; the toolkit’s guided workflow covers planning them, creating the structure, implementing and validating components, testing, and documentation. [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/README.md:21-41]()

For details on directory layout and manifests, see [Plugin Structure and Manifest](#2.1). For component-specific guidance, see [Commands](#2.2), [Agents and Subagents](#2.3), [Skills System](#2.4), [Hooks System](#2.5), [MCP Server Integration](#2.6), and [Plugin Settings and Configuration](#2.7).

Sources: [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/README.md:21-41]()

### Plugin Metadata and Components

The `plugin-dev` plugin includes a `.claude-plugin/plugin.json` manifest with a name, description, version, and author. The development toolkit also identifies component types and provides a specialized skill for each of the seven areas listed below. [plugins/plugin-dev/.claude-plugin/plugin.json:1-9](), [plugins/plugin-dev/README.md:7-17]()

| Area | Role in the architecture | Details |
|---|---|---|
| Plugin structure | Organization and manifest guidance | [Plugin Structure and Manifest](#2.1) |
| Commands | Slash-command creation and organization | [Commands](#2.2) |
| Agents | Autonomous agents and subagents | [Agents and Subagents](#2.3) |
| Skills | Modular capabilities and progressive disclosure | [Skills System](#2.4) |
| Hooks | Event-driven automation | [Hooks System](#2.5) |
| MCP integration | Connecting Model Context Protocol servers | [MCP Server Integration](#2.6) |
| Plugin settings | Configuration using `.claude/plugin-name.local.md` files | [Plugin Settings and Configuration](#2.7) |

Sources: [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/README.md:95-133]()

## Bridging Natural Language to Code

The development workflow starts with a plugin goal expressed in ordinary language, then guides the developer through planning, implementation, validation, testing, and documentation. The workflow is exposed as `/plugin-dev:create-plugin`; its implementation and supporting guidance are part of the `plugin-dev` plugin. [plugins/plugin-dev/README.md:19-41]()

### Plugin Goal to Development Workflow

Title: "Plugin Goal to Code Entities"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        GOAL["Plugin purpose or requirements"]
        REQUEST["/plugin-dev:create-plugin"]
    end

    subgraph "Code Entity Space"
        TOOLKIT["plugins/plugin-dev/README.md"]
        COMMAND["/plugin-dev:create-plugin"]
        MANIFEST["plugins/plugin-dev/.claude-plugin/plugin.json"]
    end

    GOAL --> REQUEST
    REQUEST --> COMMAND
    COMMAND --> TOOLKIT
    TOOLKIT --> MANIFEST
```

Sources: [plugins/plugin-dev/README.md:19-41](), [plugins/plugin-dev/.claude-plugin/plugin.json:1-9]()

### Component Need to Development Guidance

The workflow’s component-planning phase determines which components a plugin needs. The toolkit maps those needs to specialized development skills, including `hook-development`, `mcp-integration`, `plugin-structure`, `plugin-settings`, `command-development`, `agent-development`, and `skill-development`. [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/README.md:25-33]()

Title: "Component Needs to Development Skills"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        NEED["Need a plugin capability"]
        HOOK_NEED["Need event-driven automation"]
        MCP_NEED["Need an external service"]
        COMMAND_NEED["Need a slash command"]
    end

    subgraph "Code Entity Space"
        PLAN["Component Planning"]
        HOOK_SKILL["hook-development"]
        MCP_SKILL["mcp-integration"]
        COMMAND_SKILL["command-development"]
        README["plugins/plugin-dev/README.md"]
    end

    NEED --> PLAN
    HOOK_NEED --> HOOK_SKILL
    MCP_NEED --> MCP_SKILL
    COMMAND_NEED --> COMMAND_SKILL
    PLAN --> README
    HOOK_SKILL --> README
    MCP_SKILL --> README
    COMMAND_SKILL --> README
```

Sources: [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/README.md:25-33](), [plugins/plugin-dev/README.md:56-93](), [plugins/plugin-dev/README.md:135-152]()

## Architectural Patterns

### Guided, Component-Based Development

The `/plugin-dev:create-plugin` workflow organizes development into eight phases, from discovery and component planning through implementation, validation, testing, and documentation. It can load relevant skills, use `agent-creator` for agent generation, and run validation utilities. See [Plugin Structure and Manifest](#2.1) and the component child pages for details. [plugins/plugin-dev/README.md:19-41]()

Sources: [plugins/plugin-dev/README.md:19-41]()

### Component-Specific Guidance

The toolkit separates guidance by component type. Its skills cover component organization and manifests, slash commands, agents, skills, hooks, MCP integration, and plugin settings. The README describes progressive disclosure in the toolkit’s own skill materials: lean core documentation accompanied by detailed references, examples, and utility scripts. [plugins/plugin-dev/README.md:7-17]()

Sources: [plugins/plugin-dev/README.md:7-17]()

### Plugin Metadata and Settings

The `plugin-dev` and `ralph-loop` plugins both include `.claude-plugin/plugin.json` manifests with plugin metadata. Separately, the toolkit documents `.claude/plugin-name.local.md` as a settings pattern, with YAML frontmatter and a Markdown body; this is configuration guidance, not a replacement for plugin metadata. See [Plugin Structure and Manifest](#2.1) and [Plugin Settings and Configuration](#2.7). [plugins/plugin-dev/.claude-plugin/plugin.json:1-9](), [plugins/ralph-loop/.claude-plugin/plugin.json:1-9](), [plugins/plugin-dev/README.md:114-133]()

Sources: [plugins/plugin-dev/.claude-plugin/plugin.json:1-9](), [plugins/ralph-loop/.claude-plugin/plugin.json:1-9](), [plugins/plugin-dev/README.md:114-133]()

---

