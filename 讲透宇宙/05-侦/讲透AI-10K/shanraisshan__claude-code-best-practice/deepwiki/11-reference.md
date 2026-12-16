<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 11 Reference · fetched 2026-11-19 -->

# Reference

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



This section provides comprehensive reference documentation for all Claude Code components. The reference is organized into six subsections covering commands, agents, skills, hooks, settings, and advanced tool patterns.

## Reference Subsections

| Page | Title | Contents |
|------|-------|----------|
| 11.1 | [Commands Reference](#11.1) | Complete listing of all 80+ built-in commands with descriptions, aliases, and categories |
| 11.2 | [Agents Reference](#11.2) | Catalog of official agent types with all 16 frontmatter fields documented |
| 11.3 | [Skills Reference](#11.3) | Nine official skills plus frontmatter field reference and invocation patterns |
| 11.4 | [Hooks Events Reference](#11.4) | Complete listing of 17+ hook events with trigger conditions and example use cases |
| 11.5 | [Settings Fields Reference](#11.5) | Alphabetical reference of all `settings.json` fields with types, defaults, and examples |
| 11.6 | [Advanced Tool Use Patterns](#11.6) | API-level features like Programmatic Tool Calling, Dynamic Filtering, and Tool Search |

This page provides an overview of how components are organized in the file system and demonstrates the orchestration patterns used in this repository.

**Sources:** [README.md:22-37](), [best-practice/claude-settings.md:15-28]()

---

## File System Organization

### Component Types to File Paths

Claude Code components are organized in the `.claude/` directory following a standardized structure:

Title: Mapping Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph "Natural Language Space"
        Commands["Slash Commands"]
        Agents["Subagents"]
        Skills["Knowledge Units"]
        Hooks["Lifecycle Handlers"]
        Rules["Modular Instructions"]
        Settings["Configuration"]
    end
    
    subgraph "Code Entity Space (.claude/)"
        CmdDir[".claude/commands/"]
        AgentDir[".claude/agents/"]
        SkillDir[".claude/skills/"]
        HookDir[".claude/hooks/"]
        RuleDir[".claude/rules/"]
        SettingsFile[".claude/settings.json"]
    end
    
    subgraph "Implementation Examples"
        WOCmd["weather-orchestrator.md"]
        WAAgent["weather-agent.md"]
        WFSkill["weather-fetcher/SKILL.md"]
        WSSkill["weather-svg-creator/SKILL.md"]
        HooksPy["scripts/hooks.py"]
        HooksConfig["config/hooks-config.json"]
        PresentRule["presentation.md"]
    end
    
    Commands --> CmdDir
    Agents --> AgentDir
    Skills --> SkillDir
    Hooks --> HookDir
    Rules --> RuleDir
    Settings --> SettingsFile
    
    CmdDir --> WOCmd
    AgentDir --> WAAgent
    SkillDir --> WFSkill
    SkillDir --> WSSkill
    HookDir --> HooksPy
    HookDir --> HooksConfig
    RuleDir --> PresentRule
```

**File Naming Conventions:**
- **Commands**: `.claude/commands/<name>.md` [best-practice/claude-commands.md:21]()
- **Agents**: `.claude/agents/<name>.md` [README.md:26]()
- **Skills**: `.claude/skills/<name>/SKILL.md` [README.md:28]()
- **Hooks**: `.claude/hooks/` [README.md:30]()
- **Rules**: `.claude/rules/*.md` [README.md:35]()
- **Settings**: `.claude/settings.json` (shared) and `.claude/settings.local.json` (personal) [best-practice/claude-settings.md:40-41]()

**Sources:** [README.md:22-35](), [best-practice/claude-settings.md:32-51]()

---

## Components in This Repository

This repository demonstrates Claude Code's component system through working examples. The following tables catalog the custom components implemented in this repository.

### Commands

| Command | File | Purpose |
|---------|------|---------|
| `/weather-orchestrator` | `.claude/commands/weather-orchestrator.md` | Demonstrates Command → Agent → Skill orchestration pattern |
| `/workflow-claude-settings` | `.claude/commands/workflow-claude-settings.md` | Documentation maintenance workflow for settings reference |
| `/workflow-claude-subagents` | `.claude/commands/workflow-claude-subagents.md` | Documentation maintenance workflow for agents reference |
| `/workflow-claude-commands` | `.claude/commands/workflow-claude-commands.md` | Documentation maintenance workflow for commands reference |
| `/workflow-claude-skills` | `.claude/commands/workflow-claude-skills.md` | Documentation maintenance workflow for skills reference |
| `/workflow-concepts` | `.claude/commands/workflow-concepts.md` | Documentation maintenance workflow for core concepts |

**Sources:** [README.md:27-29](), [changelog/best-practice/claude-commands/changelog.md:23-28]()

### Agents

| Agent | Model | Tools | Purpose |
|-------|-------|-------|---------|
| `weather-agent` | sonnet | Read, Write, WebFetch | Fetches temperature data from Open-Meteo API |
| `presentation-curator` | opus | Read, Write, Edit, Bash | Maintains Vibe to Agentic presentation slides |
| `workflow-claude-settings-agent` | opus | Inherits all | Multi-phase research for settings.json documentation |
| `workflow-claude-subagents-agent` | opus | Inherits all | Multi-phase research for subagents documentation |
| `workflow-claude-commands-agent` | opus | Inherits all | Multi-phase research for commands documentation |
| `workflow-claude-skills-agent` | opus | Inherits all | Multi-phase research for skills documentation |
| `workflow-concepts-agent` | opus | Inherits all | Multi-phase research for core concepts documentation |

**Sources:** [README.md:26](), [changelog/best-practice/claude-subagents/changelog.md:33-34](), [best-practice/claude-subagents.md:42-48]()

### Skills

| Skill | Type | Location |
|-------|------|----------|
| `weather-fetcher` | Agent Skill | `.claude/skills/weather-fetcher/SKILL.md` |
| `weather-svg-creator` | Standalone Skill | `.claude/skills/weather-svg-creator/SKILL.md` |

**Skill Type Definitions:**
- **Agent Skill**: Preloaded via `skills:` frontmatter; instructions available immediately when agent starts [best-practice/claude-subagents.md:28]()
- **Standalone Skill**: Invoked on-demand via `Skill` tool; instructions loaded only when called [README.md:28]()

**Sources:** [README.md:28](), [best-practice/claude-skills.md:25]()

---

## Component Invocation Patterns

### Weather Orchestration Example

The weather orchestration system demonstrates how components invoke each other using Claude Code's built-in tools:

Title: Bridging Weather Workflow to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        UserReq["User Prompt"]
        Orchestration["Workflow Orchestration"]
        DataFetch["Autonomous Data Retrieval"]
        Visual["Specialized Generation"]
    end

    subgraph "Code Entities"
        WOCmd["weather-orchestrator.md<br/>(Command)"]
        WAAgent["weather-agent.md<br/>(Agent)"]
        WFSkill["weather-fetcher/SKILL.md<br/>(Agent Skill)"]
        WSSkill["weather-svg-creator/SKILL.md<br/>(Standalone Skill)"]
    end
    
    UserReq -->|"types /weather-orchestrator"| WOCmd
    Orchestration --> WOCmd
    WOCmd -->|"Agent tool"| WAAgent
    DataFetch --> WAAgent
    WAAgent -.->|"preloaded via skills: field"| WFSkill
    WOCmd -->|"Skill tool"| WSSkill
    Visual --> WSSkill
    WSSkill -->|"Write tool"| Output["weather.svg"]
```

**Tool Invocation Syntax:**
- **Agent tool**: `Agent(agent_type="weather-agent", prompt="Get current temp")` [best-practice/claude-subagents.md:23]()
- **Skill tool**: `Skill(skill="weather-svg-creator")` [README.md:28]()
- **AskUserQuestion tool**: Used for interactive parameters [best-practice/claude-commands.md:24]()
- **WebFetch tool**: Called by agent to retrieve API data [best-practice/claude-subagents.md:48]()

**Sources:** [README.md:26-29](), [best-practice/claude-subagents.md:23]()

---

## Frontmatter Structure

All Claude Code components use YAML frontmatter to define their configuration.

### Command Frontmatter Fields (15)

Commands support comprehensive configuration for workflow orchestration:

| Field | Description |
|-------|-------------|
| `name` | Display name and slash-command identifier [best-practice/claude-commands.md:21]() |
| `description` | Shown in autocomplete and used for auto-discovery [best-practice/claude-commands.md:22]() |
| `when_to_use` | Additional context for auto-discovery and listing [best-practice/claude-commands.md:23]() |
| `arguments` | Named positional arguments for substitution in content [best-practice/claude-commands.md:25]() |
| `model` | Model to use when command runs (haiku/sonnet/opus) [best-practice/claude-commands.md:30]() |
| `effort` | Override model effort level (low/medium/high/max) [best-practice/claude-commands.md:31]() |
| `context` | Set to `fork` to run in an isolated subagent context [best-practice/claude-commands.md:32]() |
| `paths` | Glob patterns that limit when this command is activated [best-practice/claude-commands.md:28]() |

**Sources:** [best-practice/claude-commands.md:17-35]()

### Agent Frontmatter Fields (16)

Agents support comprehensive configuration for autonomous actors:

| Field | Description |
|-------|-------------|
| `tools` | Comma-separated allowlist (e.g., `Read, Write, Agent(name)`) [best-practice/claude-subagents.md:23]() |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan` [best-practice/claude-subagents.md:26]() |
| `skills` | List of skill names to preload into agent context [best-practice/claude-subagents.md:28]() |
| `memory` | Persistent memory scope: `user`, `project`, or `local` [best-practice/claude-subagents.md:31]() |
| `isolation` | Set to `"worktree"` to run in a temporary git worktree [best-practice/claude-subagents.md:34]() |
| `initialPrompt` | Auto-submitted as first user turn for main session agents [best-practice/claude-subagents.md:35]() |
| `effort` | Effort level override when subagent is active [best-practice/claude-subagents.md:33]() |

**Sources:** [best-practice/claude-subagents.md:17-37]()

### Skill Frontmatter Fields (15)

Skills support fields for invocation control and context management:

| Field | Description |
|-------|-------------|
| `user-invocable` | Set `false` to hide from `/` menu (agent-only skills) [best-practice/claude-skills.md:27]() |
| `when_to_use` | Trigger phrases and context for Claude auto-invocation [best-practice/claude-skills.md:23]() |
| `arguments` | Named positional arguments for substitution in content [best-practice/claude-skills.md:25]() |
| `disable-model-invocation` | Prevent Claude from automatically invoking this skill [best-practice/claude-skills.md:26]() |
| `context` | Set to `fork` to run in an isolated subagent context [best-practice/claude-skills.md:31]() |
| `hooks` | Lifecycle hooks scoped to this skill [best-practice/claude-skills.md:33]() |
| `shell` | Shell for `!command` blocks (`bash` or `powershell`) [best-practice/claude-skills.md:35]() |

**Sources:** [best-practice/claude-skills.md:17-35]()

---

## Configuration Hierarchy

Claude Code uses a five-level configuration system where settings from different sources are merged with defined precedence rules.

### Settings Precedence

Title: Configuration Precedence Hierarchy
```mermaid
graph TB
    Managed["1. Managed settings<br/>(IT Policy/MDM)"]
    CLI["2. CLI Arguments<br/>(--model, --agent)"]
    LocalProj["3. .claude/settings.local.json<br/>(Git-ignored Project)"]
    SharedProj["4. .claude/settings.json<br/>(Committed Project)"]
    GlobalUser["5. ~/.claude/settings.json<br/>(Global User)"]
    
    Result["Merged Configuration"]
    
    Managed -->|"Highest Priority"| Result
    CLI --> Result
    LocalProj --> Result
    SharedProj --> Result
    GlobalUser -->|"Lowest Priority"| Result
```

**Merge Behavior:**
- **Precedence**: Higher levels override lower levels [best-practice/claude-settings.md:34-42]()
- **Arrays**: Concatenated and deduplicated (e.g., `permissions.allow`) [best-practice/claude-settings.md:67]()
- **Managed Tier**: Precedence is Server > MDM > file-based (`managed-settings.json` + drop-in directory) [best-practice/claude-settings.md:51]()

**Sources:** [best-practice/claude-settings.md:32-61]()

---

## Navigation to Detailed References

For comprehensive tables and field descriptions, see:

- **[Commands Reference](#11.1)** — Complete listing of all 80+ commands with descriptions, aliases, and categories [best-practice/claude-commands.md:39]()
- **[Agents Reference](#11.2)** — Catalog of official agent types with all 16 frontmatter fields documented [best-practice/claude-subagents.md:17]()
- **[Skills Reference](#11.3)** — Nine official skills (including `run`, `verify`, and `fewer-permission-prompts`) plus frontmatter field reference and invocation patterns [best-practice/claude-skills.md:39-51]()
- **[Hooks Events Reference](#11.4)** — Complete listing of 17+ hook events with trigger conditions and examples [README.md:30]()
- **[Settings Fields Reference](#11.5)** — Alphabetical reference of all `settings.json` fields with types, defaults, and examples [best-practice/claude-settings.md:71]()
- **[Advanced Tool Use Patterns](#11.6)** — Document API-level advanced tool use features (Programmatic Tool Calling, Dynamic Filtering, Tool Search Tool) released with Opus/Sonnet 4.6 [best-practice/claude-settings.md:33]()

---

