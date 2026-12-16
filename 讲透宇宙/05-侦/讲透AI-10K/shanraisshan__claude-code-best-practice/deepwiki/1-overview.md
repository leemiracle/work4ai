<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



## Purpose

This wiki documents the **claude-code-best-practice** repository, a comprehensive reference implementation demonstrating production-grade patterns, configurations, and workflows for Claude Code development [README.md:1-7](). The repository serves as both a learning resource and a working example of the Command → Agent → Skill orchestration pattern, hierarchical configuration management, and extensibility mechanisms [README.md:22-37](), [CLAUDE.md:5-7]().

For quick setup instructions, see **Getting Started**. For deep dives into individual concepts, see **Core Concepts**, **Configuration System**, and **Architecture Patterns**.

**Sources:** [README.md:1-8](), [CLAUDE.md:5-7]()

## What This Repository Provides

The `claude-code-best-practice` repository is a fully functional Claude Code project that demonstrates:

- **80+ built-in slash commands** and custom command implementations for workflow orchestration [best-practice/claude-commands.md:39-41](), [README.md:27]().
- **5 official agent types** (including `general-purpose`, `Explore`, `Plan`, `statusline-setup`, and `claude-code-guide`) plus custom agents with isolated contexts and persistent memory [best-practice/claude-subagents.md:40-49](), [README.md:26]().
- **9 official bundled skills** (including `simplify`, `batch`, `debug`, `loop`, `claude-api`, `fewer-permission-prompts`, `run`, `verify`, and `run-skill-generator`) [best-practice/claude-skills.md:39-51]().
- **Hierarchical settings** with a 5-level precedence model (Managed > CLI > local > project > user) [best-practice/claude-settings.md:32-43]().
- **Hooks system** with 17+ lifecycle events (such as `PreToolUse`, `SessionStart`, `PostToolUse`) for deterministic automation [best-practice/claude-settings.md:6](), [CLAUDE.md:43]().
- **MCP server integration** connecting to external tools via `.claude/settings.json` and `.mcp.json` [README.md:31]().
- **Memory systems** using `CLAUDE.md` files, `.claude/rules/` for path-scoped instructions, and agent-specific memory [README.md:35](), [CLAUDE.md:94-95]().
- **Real-world workflows** including the Weather Orchestrator, Presentation Curator, and self-evolution patterns [CLAUDE.md:11-18](), [CLAUDE.md:33-35]().

The repository is actively maintained with self-evolving documentation agents that detect drift and maintain accuracy across versions [best-practice/claude-settings.md:3-6](), [changelog/best-practice/claude-settings/changelog.md:13-64]().

**Sources:** [README.md:22-53](), [best-practice/claude-settings.md:3-51](), [CLAUDE.md:5-82](), [best-practice/claude-commands.md:39-41](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:39-51]()

## Repository Architecture

### Directory Structure Mapping

The following diagram maps conceptual systems to their physical locations in the repository:

**Repository Map: Logic to Code Entities**

```mermaid
graph TB
    subgraph [".claude/_Directory"]
        commands["commands/<br/>weather-orchestrator.md<br/>Custom workflow commands"]
        agents["agents/<br/>presentation-vibe-coding.md<br/>Sub-agent definitions"]
        skills["skills/<br/>weather-fetcher/SKILL.md<br/>Knowledge modules"]
        hooks["hooks/<br/>scripts/hooks.py<br/>Event-driven handlers"]
        settings["settings.json<br/>Project configuration"]
        settingsLocal["settings.local.json<br/>Personal overrides"]
        rules["rules/<br/>presentation.md<br/>Modular instructions"]
    end
    
    subgraph ["Root_Directory"]
        claudemd["CLAUDE.md<br/>Project memory"]
        mcpjson[".mcp.json<br/>MCP server config"]
        readme["README.md<br/>Entry point"]
    end
    
    subgraph ["Best_Practice_Docs"]
        bpSettings["best-practice/claude-settings.md"]
        bpMemory["best-practice/claude-memory.md"]
        bpCommands["best-practice/claude-commands.md"]
        bpAgents["best-practice/claude-subagents.md"]
        bpSkills["best-practice/claude-skills.md"]
    end
    
    subgraph ["Workflow_Examples"]
        orchestration["orchestration-workflow/<br/>weather.svg<br/>output.md"]
        presentation["presentation/<br/>vibe-coding-to-agentic-engineering/"]
    end
    
    commands --> orchestration
    agents --> presentation
    skills --> orchestration
    settings --> bpSettings
    claudemd --> bpMemory
    rules --> agents
    
    readme --> commands
    readme --> agents
    readme --> skills
```

**Sources:** [README.md:22-37](), [CLAUDE.md:9-46](), [.claude/rules/presentation.md:1-16]()

### Configuration Hierarchy

The repository demonstrates the complete 5-level settings precedence model [best-practice/claude-settings.md:32-43](), [CLAUDE.md:75-82]():

| Precedence | File/Source | Scope | Git Tracked | Description |
|------------|-------------|-------|-------------|-------------|
| 1 (Highest) | **Managed settings** | Organization | N/A | `managed-settings.json`, MDM profiles (plist), or Registry policies. Cannot be overridden [best-practice/claude-settings.md:38-51](). |
| 2 | **CLI arguments** | Session | N/A | Temporary single-session overrides (e.g., `--model`, `--agent`) [best-practice/claude-settings.md:39](). |
| 3 | `.claude/settings.local.json` | Project | No | Personal project-specific settings (git-ignored) [best-practice/claude-settings.md:40](). |
| 4 | `.claude/settings.json` | Project | Yes | Team-shared settings committed to the repo [best-practice/claude-settings.md:41](). |
| 5 (Lowest) | `~/.claude/settings.json` | User | N/A | Global personal defaults for the user [best-practice/claude-settings.md:42](). |

**Sources:** [best-practice/claude-settings.md:32-51](), [CLAUDE.md:75-82]()

## Core Orchestration Pattern

### Command → Agent → Skill Flow

The repository demonstrates the fundamental orchestration pattern where commands coordinate agents and skills [CLAUDE.md:11-18]():

**Workflow Entity Interaction Diagram**

```mermaid
graph LR
    User["User types<br/>/weather-orchestrator"]
    Cmd["weather-orchestrator.md<br/>Command<br/>(.claude/commands/)"]
    Agent["weather-agent.md<br/>Agent<br/>(.claude/agents/)"]
    AgentSkill["weather-fetcher/SKILL.md<br/>Agent Skill<br/>(preloaded into agent)"]
    StandaloneSkill["weather-svg-creator/SKILL.md<br/>Standalone Skill<br/>(invoked via Skill tool)"]
    API["Open-Meteo API"]
    Output["weather.svg<br/>output.md"]
    
    User --> Cmd
    Cmd -->|"1. AskUserQuestion tool"| User
    Cmd -->|"2. Agent tool<br/>(spawn subagent)"| Agent
    Cmd -->|"3. Skill tool<br/>(invoke skill)"| StandaloneSkill
    
    Agent -.->|"Preloaded via skills: field"| AgentSkill
    Agent -->|"WebFetch tool"| API
    StandaloneSkill -->|"Write tool"| Output
```

**Execution Flow:**

1. **Command** ([.claude/commands/weather-orchestrator.md:1-59]()) orchestrates the workflow, handling user interaction and positional arguments.
2. **Agent** ([.claude/agents/presentation-claude-gemini.md:1-112]()) executes domain-specific tasks in an isolated context. In v2.1.63, the `Task` tool was renamed to `Agent` [changelog/best-practice/claude-subagents/changelog.md:29-30]().
3. **Agent Skill** provides domain knowledge, preloaded into the agent context via the `skills:` frontmatter field [best-practice/claude-subagents.md:28]().
4. **Standalone Skill** ([.claude/skills/weather-svg-creator/SKILL.md]()) performs atomic functions, invoked via the `Skill` tool [CLAUDE.md:16]().

**Sources:** [CLAUDE.md:11-18](), [best-practice/claude-subagents.md:19-37](), [.claude/commands/weather-orchestrator.md:1-59](), [changelog/best-practice/claude-subagents/changelog.md:29-30]()

## Extension Mechanisms

The repository demonstrates four primary extension points [README.md:22-37]():

```mermaid
graph TB
    subgraph ["Core_System"]
        Core["Claude Code CLI"]
    end
    
    subgraph ["Extension_Point_1:_Hooks"]
        Hooks[".claude/hooks/"]
        HookDesc["17+ lifecycle events<br/>scripts/hooks.py<br/>PreToolUse, SessionStart"]
    end
    
    subgraph ["Extension_Point_2:_MCP_Servers"]
        MCP[".mcp.json<br/>playwright<br/>tavily<br/>context7"]
        MCPDesc["stdio & http types<br/>External tool integration<br/>mcp__server__tool syntax"]
    end
    
    subgraph ["Extension_Point_3:_Settings"]
        Settings[".claude/settings.json<br/>permissions<br/>modelOverrides<br/>sandbox"]
        SettingsDesc["5-level hierarchy<br/>Managed settings.d/<br/>Power-ups system"]
    end
    
    subgraph ["Extension_Point_4:_Plugins"]
        Plugins["Plugin bundles<br/>Skills + Agents +<br/>Hooks + MCP"]
        PluginsDesc["/plugin command<br/>Marketplace support"]
    end
    
    Core --> Hooks
    Core --> MCP
    Core --> Settings
    Core --> Plugins
    
    Hooks --> HookDesc
    MCP --> MCPDesc
    Settings --> SettingsDesc
    Plugins --> PluginsDesc
```

### Hooks System

Event-driven scripts that execute outside the agentic loop [CLAUDE.md:37-46](). Events are configured in `.claude/settings.json` and include triggers like `PreToolUse`, `Notification`, and `SessionEnd` [CLAUDE.md:43]().

### MCP Servers

Model Context Protocol integrations for external systems [README.md:31](). Configuration is managed in `.claude/settings.json` or `.mcp.json`, allowing Claude to access tools via the `mcp__*` prefix [best-practice/claude-settings.md:21-22]().

### Settings and Permissions

Hierarchical configuration controlling `permissions.allow/deny` rules, `modelOverrides` for cloud providers, and `sandbox` isolation [best-practice/claude-settings.md:15-28]().

### Plugins

Bundled distributions combining commands, agents, skills, hooks, and MCP servers, manageable via the `/plugin` command [README.md:32](), [best-practice/claude-commands.md:26]().

**Sources:** [README.md:22-37](), [best-practice/claude-settings.md:15-28](), [CLAUDE.md:37-46](), [best-practice/claude-commands.md:26]()

## Memory and Context Management

The repository demonstrates three memory systems [README.md:35]():

### CLAUDE.md and Rules Hierarchy

```mermaid
graph TB
    Global["~/.claude/CLAUDE.md<br/>Global user context<br/>Always loaded"]
    Root["CLAUDE.md<br/>Repository root<br/>Loaded at startup"]
    Component["component/CLAUDE.md<br/>Component-specific<br/>Lazy loaded"]
    Rules[".claude/rules/*.md<br/>Modular instructions<br/>Path-scoped via YAML"]
    
    Session["Session Context"]
    
    Global --> Session
    Root --> Session
    Component -.->|"When accessed"| Session
    Rules -.->|"Matching path access"| Session
```

- **Global**: `~/.claude/CLAUDE.md` - Always loaded for all sessions.
- **Root**: `CLAUDE.md` - Project-wide overview and critical patterns [CLAUDE.md:1-120]().
- **Rules**: `.claude/rules/` - Modular instructions with `paths:` YAML frontmatter for lazy-loading [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]().

### Agent Memory

Agents maintain persistent knowledge in memory files (scopes: `user`, `project`, or `local`) via the `memory` frontmatter field [best-practice/claude-subagents.md:31]().

### Auto-Memory

System-learned patterns stored in `~/.claude/projects/<project>/memory/` [README.md:35]().

**Sources:** [README.md:35](), [CLAUDE.md:1-120](), [.claude/rules/presentation.md:1-4](), [best-practice/claude-subagents.md:31]()

## Key Concepts Summary

### Commands vs Agents vs Skills

| Concept | File Pattern | Context | Invocation | Purpose |
|---------|--------------|---------|------------|---------|
| **Commands** | `.claude/commands/<name>.md` | Existing session | User types `/name` [README.md:27](). | Workflow orchestration |
| **Agents** | `.claude/agents/<name>.md` | Isolated context | `Agent(agent_type)` [best-practice/claude-subagents.md:23](). | Autonomous execution |
| **Skills** | `.claude/skills/<name>/SKILL.md` | Preloaded or Forked | `/name` or `Skill` tool [best-practice/claude-skills.md:31-32](). | Knowledge injection |

**Sources:** [README.md:26-28](), [best-practice/claude-subagents.md:23](), [best-practice/claude-skills.md:31-32]()

---

