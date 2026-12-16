<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document explains the fundamental building blocks of the Claude Code architecture. It introduces the three primary user-facing constructs (Commands, Agents, Skills) and two supporting systems (Memory, Rules) that form the foundation of all Claude Code workflows.

For detailed configuration of these systems, see [Configuration System](#4). For implementation patterns and examples, see [Architecture Patterns](#6).

---

## Overview

Claude Code is built around five core concepts that work together to enable sophisticated AI-assisted development workflows:

```mermaid
graph TB
    Commands["[.claude/commands/]<br/>Commands"]
    Agents["[.claude/agents/]<br/>Sub-Agents"]
    Skills["[.claude/skills/]<br/>Skills"]
    Memory["[CLAUDE.md]<br/>Memory"]
    Rules["[.claude/rules/]<br/>Rules"]
    
    Commands -->|"orchestrates"| Agents
    Commands -->|"invokes"| Skills
    Agents -->|"preloads"| Skills
    Memory -->|"provides context"| Commands
    Memory -->|"provides context"| Agents
    Rules -->|"extends"| Memory
    Agents -->|"writes to"| AgentMemory["Agent MEMORY.md"]
```

**Sources:** [README.md:22-35](), [best-practice/claude-commands.md:32-33]()

---

## The Three Primary Constructs

### Commands
**Location:** `.claude/commands/<name>.md` [best-practice/claude-commands.md:21]()

**Purpose:** User-invoked prompt templates that orchestrate workflows in the existing conversation context [best-practice/claude-commands.md:6]().

Commands are markdown files containing instructions and frontmatter configuration. When invoked with `/command-name`, the command's content is injected into the current context. They are the primary entry point for user-defined automated workflows.

**Key Characteristics:**
- **Execution:** Runs in the main conversation context [best-practice/claude-commands.md:6]().
- **Orchestration:** Can coordinate multiple agents and skills using the `Agent` and `Skill` tools [best-practice/claude-commands.md:32-33]().
- **Interface:** User-invocable via `/` prefix in the CLI [best-practice/claude-commands.md:21]().
- **Built-ins:** 80 official built-in commands available for system management, including `/login`, `/config`, and `/permissions` [best-practice/claude-commands.md:39-65]().

For complete documentation, see [Commands](#3.1).

**Sources:** [best-practice/claude-commands.md:1-65]()

### Sub-Agents
**Location:** `.claude/agents/<name>.md` [best-practice/claude-subagents.md:26]()

**Purpose:** Autonomous actors that execute tasks in fresh, isolated contexts with custom tools, permissions, models, and persistent memory [best-practice/claude-subagents.md:6]().

Agents run in separate contexts from the main conversation. Each agent has its own configuration, tool allowlist, model selection, and optional persistent memory (`MEMORY.md`). Agents can maintain knowledge across sessions via their own memory scopes [best-practice/claude-subagents.md:31]().

**Key Characteristics:**
- **Isolated Context:** Does not share the main conversation history [best-practice/claude-subagents.md:6]().
- **Custom Permissions:** Restricted tool access via `tools` and `disallowedTools` fields [best-practice/claude-subagents.md:23-24]().
- **Persistence:** Can maintain a `MEMORY.md` file in `user`, `project`, or `local` scopes [best-practice/claude-subagents.md:31]().
- **Advanced Execution:** Can run in the background (`background: true`), within temporary git worktrees (`isolation: "worktree"`), or with specific `effort` levels (`low`, `medium`, `high`, `max`) [best-practice/claude-subagents.md:32-34]().

For complete documentation, see [Agents and Subagents](#3.2).

**Sources:** [best-practice/claude-subagents.md:1-37](), [README.md:26]()

### Skills
**Location:** `.claude/skills/<name>/SKILL.md` [README.md:28]()

**Purpose:** Configurable, preloadable, and auto-discoverable knowledge units [best-practice/claude-skills.md:6]().

Skills provide domain expertise or reusable capabilities. They are specifically designed for **progressive disclosure**, loading detailed instructions only when the specific skill is relevant to the task at hand [best-practice/claude-skills.md:28]().

**Key Characteristics:**
- **Two Patterns:** Can be preloaded into agent contexts via the `skills` field or invoked as standalone commands [best-practice/claude-skills.md:27-28]().
- **Auto-Discovery:** Claude can automatically discover and invoke skills based on the `description` and `paths` glob patterns [best-practice/claude-skills.md:22-34]().
- **Context Forking:** Can be configured to run in an isolated subagent context via `context: fork` [best-practice/claude-skills.md:31]().

For complete documentation, see [Skills](#3.3).

**Sources:** [best-practice/claude-skills.md:1-48](), [README.md:28]()

---

## Supporting Systems

### Memory Systems
**Locations:** `CLAUDE.md`, `.claude/rules/`, `~/.claude/rules/`, `~/.claude/projects/<project>/memory/` [README.md:35]()

**Purpose:** Persistent context management providing project-specific knowledge, coding conventions, and learned patterns.

Memory systems maintain context across sessions through hierarchical loading. This includes manually maintained `CLAUDE.md` files for project standards and "Auto Memory" which tracks session history and project-specific learnings automatically in the project-specific memory directory [README.md:35]().

For complete documentation, see [Memory Systems](#3.4).

**Sources:** [README.md:35](), [changelog/best-practice/concepts/changelog.md:23]()

### Rules
**Location:** `.claude/rules/` [README.md:35]()

**Purpose:** Modular, path-scoped instructions that extend `CLAUDE.md`.

Rules allow for better organization by splitting instructions into focused modules. They are particularly powerful because they can be **path-scoped**, applying only when Claude is working within specific directories of a project, effectively extending the base memory provided by `CLAUDE.md` [README.md:35]().

For complete documentation, see [Rules](#3.5).

**Sources:** [README.md:35]()

---

## Directory Structure

The `.claude/` directory is the central hub for custom configurations and definitions.

```mermaid
graph TB
    subgraph ".claude/"
        commands["[commands/]<br/>weather-orchestrator.md"]
        agents["[agents/]<br/>weather-agent.md<br/>presentation-curator.md"]
        skills["[skills/]<br/>simplify/SKILL.md"]
        rules["[rules/]<br/>api-conventions.md"]
        hooks["[hooks/]<br/>audio-feedback.py"]
        settings["settings.json<br/>settings.local.json"]
    end
    
    root["Project Root"]
    claudemd["CLAUDE.md"]
    
    root --> commands
    root --> agents
    root --> skills
    root --> rules
    root --> hooks
    root --> settings
    root --> claudemd
```

**Sources:** [README.md:26-35](), [best-practice/claude-settings.md:40-42]()

---

## The Orchestration Pattern

The fundamental workflow pattern in Claude Code bridges user intent to autonomous execution: **Command → Agent → Skill**.

```mermaid
graph TB
    User["User Types<br/>/weather-orchestrator"]
    
    subgraph "Command Layer"
        Cmd["[.claude/commands/weather-orchestrator.md]<br/>model: haiku<br/>Orchestrates workflow"]
    end
    
    subgraph "Agent Layer"
        Agent["[.claude/agents/weather-agent.md]<br/>model: inherit<br/>tools: Read, Edit, Bash<br/>skills: [weather-fetcher]"]
    end
    
    subgraph "Skill Layer"
        AgentSkill["[.claude/skills/weather-fetcher/SKILL.md]<br/>user-invocable: false<br/>Preloaded at agent startup"]
        StandaloneSkill["[.claude/skills/simplify/SKILL.md]<br/>Invoked via Skill tool"]
    end
    
    User -->|"1. Invokes"| Cmd
    Cmd -->|"2. Agent tool"| Agent
    Cmd -->|"3. Skill tool"| StandaloneSkill
    Agent -.->|"Preloaded context"| AgentSkill
```

**Execution Flow:**
1. **Command Execution:** The command runs in the main context, often using a specific model effort level to plan the orchestration [best-practice/claude-commands.md:30-31]().
2. **Agent Spawning:** The command uses the `Agent` tool (formerly `Task`) to spawn a specialized subagent (e.g., `weather-agent`) with specific tools and model [best-practice/claude-subagents.md:23]().
3. **Skill Application:** The agent starts with preloaded domain knowledge from its `skills` list [best-practice/claude-subagents.md:28](), while the command can invoke additional standalone skills via the `Skill` tool.

**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:17-36]()

---

## Comparison Matrix

| Aspect | Commands | Agents | Skills |
|--------|----------|--------|--------|
| **Location** | `.claude/commands/<name>.md` | `.claude/agents/<name>.md` | `.claude/skills/<name>/SKILL.md` |
| **Context** | Existing conversation | Fresh isolated context | Existing or isolated |
| **Invocation** | User via `/command` | `Agent` tool / Proactive | `Skill` tool / Preloaded |
| **Purpose** | Workflow orchestration | Autonomous task execution | Domain knowledge injection |
| **Persistence** | Session-based | Optional `MEMORY.md` | No dedicated persistence |
| **Model** | Session default / Override | Explicit override / Inherit | Session default / Override |

**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:17-36]()

---

## Built-in Components

Claude Code includes numerous pre-configured components that implement these concepts:

- **Built-in Commands:** 80 official commands including `/login`, `/config`, `/context`, `/permissions`, and `/rewind` [best-practice/claude-commands.md:39-65]().
- **Official Agents:** 5 types including `general-purpose`, `Explore` (haiku, read-only), `Plan`, `statusline-setup`, and `claude-code-guide` [best-practice/claude-subagents.md:40-49]().
- **Bundled Skills:** 9 core skills including `simplify` (refactoring), `batch` (bulk ops), `debug`, `loop` (recurring tasks), `claude-api`, `fewer-permission-prompts`, `run`, `verify`, and `run-skill-generator` [best-practice/claude-skills.md:39-51]().

**Sources:** [best-practice/claude-commands.md:39-65](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:39-51](), [changelog/best-practice/claude-skills/changelog.md:185]()

---

