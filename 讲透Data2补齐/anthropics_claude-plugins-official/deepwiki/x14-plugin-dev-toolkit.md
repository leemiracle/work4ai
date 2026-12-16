<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page plugin-dev Toolkit · fetched 2026-11-22 -->

# plugin-dev Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/hookify/skills/writing-rules/SKILL.md](plugins/hookify/skills/writing-rules/SKILL.md)
- [plugins/plugin-dev/.claude-plugin/plugin.json](plugins/plugin-dev/.claude-plugin/plugin.json)
- [plugins/plugin-dev/README.md](plugins/plugin-dev/README.md)
- [plugins/plugin-dev/skills/hook-development/SKILL.md](plugins/plugin-dev/skills/hook-development/SKILL.md)
- [plugins/plugin-dev/skills/mcp-integration/references/server-types.md](plugins/plugin-dev/skills/mcp-integration/references/server-types.md)
- [plugins/plugin-dev/skills/plugin-settings/SKILL.md](plugins/plugin-dev/skills/plugin-settings/SKILL.md)
- [plugins/plugin-dev/skills/plugin-structure/SKILL.md](plugins/plugin-dev/skills/plugin-structure/SKILL.md)
- [plugins/plugin-dev/skills/skill-development/SKILL.md](plugins/plugin-dev/skills/skill-development/SKILL.md)
- [plugins/ralph-loop/.claude-plugin/plugin.json](plugins/ralph-loop/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The `plugin-dev` toolkit provides guidance and utilities for developing Claude Code plugins. Its documented scope includes an eight-phase `/plugin-dev:create-plugin` workflow, seven specialized skills, AI-assisted agent generation, validation utilities, testing guidance, and distribution preparation [plugins/plugin-dev/README.md:1-41](). The plugin manifest identifies the package as `plugin-dev`, describes its plugin-development focus, and lists version `0.1.2` [plugins/plugin-dev/.claude-plugin/plugin.json:1-9]().

This page describes the toolkit’s documented workflow, skills, and development support. Component-specific implementation guidance is provided by the skills themselves; this page does not describe the internal implementation of agents or commands for which source files are not included in the available material.

Sources: [plugins/plugin-dev/README.md:1-41](), [plugins/plugin-dev/.claude-plugin/plugin.json:1-9]()

## Toolkit Architecture

The toolkit combines a guided workflow command with seven specialized skills. The README states that the workflow loads relevant skills automatically, uses `agent-creator` for AI-assisted agent generation, and runs validation utilities such as `validate-agent.sh` and `validate-hook-schema.sh` [plugins/plugin-dev/README.md:19-41](). Skill documentation follows a progressive-disclosure pattern: concise core guidance is supported by detailed references, examples, and utility scripts [plugins/plugin-dev/README.md:7-17]().

Title: Natural Language to Code Entity Mapping for plugin-dev Toolkit

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_CREATE["Create a plugin from an idea"]
        NL_COMPONENT["Develop a hook, MCP integration, command, agent, or skill"]
        NL_SETTINGS["Configure per-project plugin settings"]
        NL_VALIDATE["Validate generated plugin components"]
    end

    subgraph "Code Entity Space"
        CMD["/plugin-dev:create-plugin"]
        SK_HOOK["plugins/plugin-dev/skills/hook-development/SKILL.md"]
        SK_MCP["plugins/plugin-dev/skills/mcp-integration/SKILL.md"]
        SK_STRUCTURE["plugins/plugin-dev/skills/plugin-structure/SKILL.md"]
        SK_SETTINGS["plugins/plugin-dev/skills/plugin-settings/SKILL.md"]
        SK_COMMAND["plugins/plugin-dev/skills/command-development/SKILL.md"]
        SK_AGENT["plugins/plugin-dev/skills/agent-development/SKILL.md"]
        SK_SKILL["plugins/plugin-dev/skills/skill-development/SKILL.md"]
        AGENT_CREATOR["agent-creator"]
        VALIDATE_AGENT["validate-agent.sh"]
        VALIDATE_HOOK["validate-hook-schema.sh"]
    end

    NL_CREATE --> CMD
    NL_COMPONENT --> SK_HOOK
    NL_COMPONENT --> SK_MCP
    NL_COMPONENT --> SK_STRUCTURE
    NL_COMPONENT --> SK_COMMAND
    NL_COMPONENT --> SK_AGENT
    NL_COMPONENT --> SK_SKILL
    NL_SETTINGS --> SK_SETTINGS
    NL_VALIDATE --> VALIDATE_AGENT
    NL_VALIDATE --> VALIDATE_HOOK
    CMD --> AGENT_CREATOR
```

Sources: [plugins/plugin-dev/README.md:7-41](), [plugins/plugin-dev/README.md:56-161]()

## The 8-Phase Workflow Command

### `/plugin-dev:create-plugin` Command

`/plugin-dev:create-plugin` is the documented end-to-end workflow for creating a plugin from scratch. It can be invoked with an optional description, which provides an initial description of the plugin to create [plugins/plugin-dev/README.md:19-23](), [plugins/plugin-dev/README.md:43-50](). The README describes an eight-phase process and says the command asks clarifying questions, loads relevant skills automatically, uses `agent-creator` for agent generation, runs validation utilities, and guides the developer through testing and verification [plugins/plugin-dev/README.md:25-41]().

Title: create-plugin Workflow Phases

```mermaid
stateDiagram-v2
    [*] --> Discovery
    Discovery --> ComponentPlanning
    ComponentPlanning --> DetailedDesign
    DetailedDesign --> StructureCreation
    StructureCreation --> ComponentImplementation
    ComponentImplementation --> Validation
    Validation --> Testing
    Testing --> Documentation
    Documentation --> [*]
```

**Phase breakdown:**

| Phase | Name | Documented activity |
|---|---|---|
| 1 | Discovery | Understand the plugin’s purpose and requirements [plugins/plugin-dev/README.md:25-27]() |
| 2 | Component Planning | Determine which skills, commands, agents, hooks, and MCP integrations are needed [plugins/plugin-dev/README.md:26-28]() |
| 3 | Detailed Design | Specify each component and resolve ambiguities [plugins/plugin-dev/README.md:27-29]() |
| 4 | Structure Creation | Set up directories and the manifest [plugins/plugin-dev/README.md:28-30]() |
| 5 | Component Implementation | Create components using AI-assisted agents [plugins/plugin-dev/README.md:29-31]() |
| 6 | Validation | Run `plugin-validator` and component-specific checks [plugins/plugin-dev/README.md:30-32]() |
| 7 | Testing | Verify that the plugin works in Claude Code [plugins/plugin-dev/README.md:31-33]() |
| 8 | Documentation | Finalize the README and prepare the plugin for distribution [plugins/plugin-dev/README.md:32-33]() |

The workflow is intended to take a plugin from initial requirements through implementation, validation, testing, and distribution preparation [plugins/plugin-dev/README.md:21-52]().

Sources: [plugins/plugin-dev/README.md:19-52]()

## The Seven Specialized Skills

The toolkit provides seven skills for plugin structure, settings, and component development [plugins/plugin-dev/README.md:7-15](). Each skill is described as using progressive disclosure, with lean core documentation supported by detailed references, examples, and utility scripts [plugins/plugin-dev/README.md:17]().

Title: Skill Content Architecture

```mermaid
graph TB
    META["Skill metadata"]
    SKILL["SKILL.md core guidance"]

    subgraph "Optional or supporting skill resources"
        REF["references/"]
        EX["examples/"]
        SCR["scripts/"]
        ASSETS["assets/"]
    end

    META --> SKILL
    SKILL --> REF
    SKILL --> EX
    SKILL --> SCR
    SKILL --> ASSETS
```

A skill’s `SKILL.md` has required YAML frontmatter and Markdown instructions. Optional resources can include executable scripts, reference material loaded as needed, and assets used in generated output [plugins/plugin-dev/skills/skill-development/SKILL.md:25-40](). The skill-development guidance describes three disclosure levels: metadata, the skill body, and bundled resources [plugins/plugin-dev/skills/skill-development/SKILL.md:77-85]().

Sources: [plugins/plugin-dev/README.md:7-17](), [plugins/plugin-dev/skills/skill-development/SKILL.md:25-40](), [plugins/plugin-dev/skills/skill-development/SKILL.md:77-85]()

### 1. `hook-development` Skill

- **Location:** `plugins/plugin-dev/skills/hook-development/SKILL.md` [plugins/plugin-dev/README.md:56-74]()
- **Coverage:** Prompt-based hooks, command hooks, hook events, output formats, JSON schemas, security practices, input validation, and portable paths using `${CLAUDE_PLUGIN_ROOT}` [plugins/plugin-dev/README.md:60-66]().
- **Resources:** The README lists a core `SKILL.md`, three example hook scripts, three reference documents, and three utility scripts: `validate-hook-schema.sh`, `test-hook.sh`, and `hook-linter.sh` [plugins/plugin-dev/README.md:68-72]().
- **Use when:** Developing event-driven automation, validating operations, or enforcing plugin policies [plugins/plugin-dev/README.md:74]().

Sources: [plugins/plugin-dev/README.md:56-74]()

### 2. `mcp-integration` Skill

- **Location:** `plugins/plugin-dev/skills/mcp-integration/SKILL.md` [plugins/plugin-dev/README.md:76-93]()
- **Coverage:** `.mcp.json` versus `plugin.json` configuration, server types (`stdio`, SSE, HTTP, and WebSocket), environment-variable expansion, MCP tool naming and use, authentication, integration patterns, and performance optimization [plugins/plugin-dev/README.md:80-86]().
- **Resources:** The README lists a core `SKILL.md`, example configurations for `stdio`, SSE, and HTTP, and reference documents on server types, authentication, and tool usage [plugins/plugin-dev/README.md:88-91]().
- **Use when:** Integrating external services, APIs, databases, or tools into a plugin [plugins/plugin-dev/README.md:93]().

The supplied server-types reference describes `stdio` servers as local child processes communicating over stdin/stdout using JSON-RPC, with a lifecycle tied to the Claude Code session [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:5-43](). It describes SSE servers as hosted connections with streaming and HTTP POST tool calls, and HTTP servers as stateless request/response integrations [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:101-139](), [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:203-241](). The reference also covers WebSocket as a real-time server type, but the supplied excerpt does not include its detailed configuration [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:301-304]().

Sources: [plugins/plugin-dev/README.md:76-93](), [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:5-43](), [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:101-139](), [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:203-241](), [plugins/plugin-dev/skills/mcp-integration/references/server-types.md:301-304]()

### 3. `plugin-structure` Skill

- **Location:** `plugins/plugin-dev/skills/plugin-structure/SKILL.md` [plugins/plugin-dev/README.md:95-112]()
- **Coverage:** Standard plugin directory structure, manifest format, component organization, `${CLAUDE_PLUGIN_ROOT}` usage, naming conventions, and minimal, standard, and advanced plugin patterns [plugins/plugin-dev/README.md:99-105]().
- **Resources:** The README lists three example structures and two references covering component patterns and the manifest [plugins/plugin-dev/README.md:107-110]().
- **Use when:** Starting a plugin, organizing components, or configuring its manifest [plugins/plugin-dev/README.md:112]().

The skill describes `.claude-plugin/plugin.json` as the manifest location and lists root-level component directories including `commands/`, `agents/`, `skills/`, and `hooks/` [plugins/plugin-dev/skills/plugin-structure/SKILL.md:20-44](). It also describes default component discovery and optional custom component paths in the manifest [plugins/plugin-dev/skills/plugin-structure/SKILL.md:86-106]().

Sources: [plugins/plugin-dev/README.md:95-112](), [plugins/plugin-dev/skills/plugin-structure/SKILL.md:20-44](), [plugins/plugin-dev/skills/plugin-structure/SKILL.md:86-106]()

### 4. `plugin-settings` Skill

- **Location:** `plugins/plugin-dev/skills/plugin-settings/SKILL.md` [plugins/plugin-dev/README.md:114-133]()
- **Coverage:** The `.claude/plugin-name.local.md` configuration pattern, YAML frontmatter plus Markdown body, bash parsing patterns, temporarily active hooks, atomic updates, validation, and Git-ignore/lifecycle considerations [plugins/plugin-dev/README.md:118-125]().
- **Resources:** The README lists examples for reading settings, creating settings, and templates; references on parsing and real-world examples; and the `validate-settings.sh` and `parse-frontmatter.sh` utilities [plugins/plugin-dev/README.md:127-131]().
- **Use when:** Making plugin behavior configurable or storing per-project settings and state [plugins/plugin-dev/README.md:133]().

The skill describes these files as user-managed per-project configuration and state, read by hooks, commands, or agents; it recommends keeping them out of Git [plugins/plugin-dev/skills/plugin-settings/SKILL.md:9-18](). Its parsing guidance includes checking for file existence, extracting YAML frontmatter between `---` markers, and reading individual fields [plugins/plugin-dev/skills/plugin-settings/SKILL.md:60-95](). It also documents a settings-file pattern for enabling or disabling hook behavior without editing `hooks.json` [plugins/plugin-dev/skills/plugin-settings/SKILL.md:175-200]().

Sources: [plugins/plugin-dev/README.md:114-133](), [plugins/plugin-dev/skills/plugin-settings/SKILL.md:9-18](), [plugins/plugin-dev/skills/plugin-settings/SKILL.md:60-95](), [plugins/plugin-dev/skills/plugin-settings/SKILL.md:175-200]()

### 5. `command-development` Skill

- **Location:** `plugins/plugin-dev/skills/command-development/SKILL.md` [plugins/plugin-dev/README.md:135-152]()
- **Coverage:** Slash-command Markdown structure, YAML frontmatter fields including `description`, `argument-hint`, and `allowed-tools`, dynamic arguments, file references, bash execution, and command organization [plugins/plugin-dev/README.md:139-145]().
- **Resources:** The README lists examples and reference documentation for command development [plugins/plugin-dev/README.md:147-150]().
- **Use when:** Creating slash commands, defining their arguments, or organizing plugin commands [plugins/plugin-dev/README.md:152]().

Sources: [plugins/plugin-dev/README.md:135-152]()

### 6. `agent-development` Skill

- **Location:** `plugins/plugin-dev/skills/agent-development/SKILL.md` [plugins/plugin-dev/README.md:154-174]()
- **Coverage:** Agent file structure, YAML frontmatter and system prompts, frontmatter fields such as `name`, `description`, `model`, `color`, and `tools`, and description formatting with `<example>` blocks [plugins/plugin-dev/README.md:158-161]().
- **Use when:** Creating an autonomous agent or subagent, or designing agent metadata and descriptions [plugins/plugin-dev/README.md:154-160]().

Sources: [plugins/plugin-dev/README.md:154-161]()

### 7. `skill-development` Skill

- **Location:** `plugins/plugin-dev/skills/skill-development/SKILL.md` [plugins/plugin-dev/README.md:176-194]()
- **Coverage:** Skill structure, progressive disclosure, trigger descriptions, and skill creation practices [plugins/plugin-dev/README.md:176-194]().
- **Use when:** Creating or improving a skill and its organization or triggering description [plugins/plugin-dev/skills/skill-development/SKILL.md:7-17](), [plugins/plugin-dev/skills/skill-development/SKILL.md:42-45]().

The skill describes bundled scripts as useful for deterministic or repeatedly performed tasks, references as supporting documentation loaded when needed, and assets as files used in generated output [plugins/plugin-dev/skills/skill-development/SKILL.md:46-75](). Its creation process begins by understanding concrete use cases and then planning reusable scripts, references, and assets [plugins/plugin-dev/skills/skill-development/SKILL.md:87-114]().

Sources: [plugins/plugin-dev/README.md:176-194](), [plugins/plugin-dev/skills/skill-development/SKILL.md:7-17](), [plugins/plugin-dev/skills/skill-development/SKILL.md:42-75](), [plugins/plugin-dev/skills/skill-development/SKILL.md:87-114]()

## Development Agents

The README identifies `agent-creator` as the agent used for AI-assisted agent generation during the workflow. It also names `plugin-validator` in the validation phase and lists validation utilities including `validate-agent.sh` and `validate-hook-schema.sh` [plugins/plugin-dev/README.md:30-39]().

Title: Natural Language to Code Architecture Mapping for Development Support

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_AGENT["Generate an agent for a plugin"]
        NL_PLUGIN["Validate a plugin"]
        NL_HOOK["Check hook configuration"]
    end

    subgraph "Code Entity Space"
        AGENT_CREATOR["agent-creator"]
        PLUGIN_VALIDATOR["plugin-validator"]
        VALIDATE_AGENT["validate-agent.sh"]
        VALIDATE_HOOK["validate-hook-schema.sh"]
    end

    NL_AGENT --> AGENT_CREATOR
    NL_PLUGIN --> PLUGIN_VALIDATOR
    NL_PLUGIN --> VALIDATE_AGENT
    NL_HOOK --> VALIDATE_HOOK
```

The available README documents these agent and utility names and their roles at workflow level; the agent definition files and detailed utility implementations are not included in the supplied file contents [plugins/plugin-dev/README.md:30-39]().

Sources: [plugins/plugin-dev/README.md:30-39]()

## Integration and Usage Patterns

### Progressive Disclosure System

The `skill-development` guide describes a three-level loading model: metadata is always in context, the `SKILL.md` body is loaded when a skill triggers, and bundled resources are loaded as needed [plugins/plugin-dev/skills/skill-development/SKILL.md:77-85]().

| Level | Content | Documented loading behavior |
|---|---|---|
| 1 | Skill metadata (`name` and `description`) | Always in context [plugins/plugin-dev/skills/skill-development/SKILL.md:79-82]() |
| 2 | `SKILL.md` body | Loaded when the skill triggers [plugins/plugin-dev/skills/skill-development/SKILL.md:81-83]() |
| 3 | Bundled resources such as scripts, references, and assets | Used as needed [plugins/plugin-dev/skills/skill-development/SKILL.md:83-85]() |

The guidance recommends keeping core instructions in `SKILL.md` and moving detailed reference material to separate files so it can be loaded as needed [plugins/plugin-dev/skills/skill-development/SKILL.md:57-66]().

Sources: [plugins/plugin-dev/skills/skill-development/SKILL.md:57-66](), [plugins/plugin-dev/skills/skill-development/SKILL.md:77-85]()

### Installation and Usage

The supplied toolkit README documents how to invoke the workflow command, including an optional description argument [plugins/plugin-dev/README.md:43-50](). It does not provide an installation command in the supplied excerpt.

Sources: [plugins/plugin-dev/README.md:43-50]()

---

