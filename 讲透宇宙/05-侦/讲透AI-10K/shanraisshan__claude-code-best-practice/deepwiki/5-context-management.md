<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 5 Context Management · fetched 2026-11-19 -->

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



Context management in Claude Code controls how project-specific information, instructions, and memory are loaded into the AI's working memory. This system determines what Claude "knows" about your codebase, team conventions, and ongoing work at any given time, balancing persistent knowledge with the constraints of the 1M token context window.

This page covers the overall context management architecture. For detailed information about specific subsystems, see:
- **CLAUDE.md loading mechanics** → [CLAUDE.md Files](#5.1)
- **Context budget optimization** → [Context Budget Management](#5.2)  
- **Monorepo-specific patterns** → [Monorepo Support](#5.3)
- **Agent-specific memory** → [Agent Memory Architecture](#6.2)

---

## Context Types

Claude Code maintains several distinct types of context, each serving different purposes and scopes:

| Context Type | Location | Scope | Loading | Purpose |
|--------------|----------|-------|---------|---------|
| **CLAUDE.md** | `CLAUDE.md`, `~/.claude/CLAUDE.md` | Project-wide instructions | Hierarchical (ancestor + descendant) | Team conventions, coding standards, architecture patterns |
| **Rules** | `.claude/rules/*.md`, `~/.claude/rules/` | Path-scoped instructions | Modular (on-demand via `paths:`) | Organized instruction modules that extend CLAUDE.md |
| **Agent Memory** | `~/.claude/projects/<project>/memory/` | Agent-scoped persistent storage | Automatic / Project-scoped | Learned patterns, agent-specific knowledge |
| **Auto-memory** | `~/.claude/projects/*/memory/` | Session-specific learned patterns | Automatic | Accumulated insights from past sessions |
| **Main Context** | In-session conversation | Current session only | Real-time | Active conversation, command executions, skill invocations |

**Sources:** [README.md:35](), [best-practice/claude-settings.md:32-42](), [CLAUDE.md:69-70]()

---

## Context Loading Architecture

### Hierarchical Loading Flow

```mermaid
graph TB
    subgraph "Session Startup"
        Start["claude command executed"]
        CWD["Identify Current Working Directory"]
        Start --> CWD
    end
    
    subgraph "Ancestor Loading (UP)"
        Global["~/.claude/CLAUDE.md"]
        Parent["Parent directory CLAUDE.md"]
        Root["Project root CLAUDE.md"]
        Current["CWD CLAUDE.md"]
        
        CWD -->|"Walk UP tree"| Current
        Current --> Root
        Root --> Parent
        Parent --> Global
    end
    
    subgraph "Rules Loading"
        GlobalRules["~/.claude/rules/*.md"]
        ProjectRules[".claude/rules/*.md"]
        
        Global --> GlobalRules
        Root --> ProjectRules
    end
    
    subgraph "Descendant Loading (Lazy)"
        FileAccess["File read/edit in subdirectory"]
        SubdirCLAUDE["subdirectory/CLAUDE.md"]
        
        FileAccess -->|"Triggers"| SubdirCLAUDE
    end
    
    subgraph "Context Assembly"
        MainCtx["Main Context"]
        
        Current --> MainCtx
        Root --> MainCtx
        Parent --> MainCtx
        Global --> MainCtx
        ProjectRules --> MainCtx
        GlobalRules --> MainCtx
        SubdirCLAUDE -.->|"When accessed"| MainCtx
    end
```

**Diagram: Context Loading Hierarchy During Session Startup**

The loading process follows a two-phase strategy:

1. **Startup Phase (Ancestor Loading)**: Claude Code walks UP from the current working directory to the filesystem root, loading every `CLAUDE.md` file it encounters. This ensures that project-root and global instructions are always available. [best-practice/claude-settings.md:32-42]()

2. **Runtime Phase (Descendant Loading)**: `CLAUDE.md` files and rules in subdirectories BELOW the current working directory are loaded lazily—only when Claude reads or edits files in those subdirectories. [CLAUDE.md:95]()

Users can explicitly exclude specific `CLAUDE.md` files from this loading process using the `claudeMdExcludes` setting in `settings.json`. [best-practice/claude-settings.md:81]()

**Sources:** [README.md:35](), [best-practice/claude-settings.md:32-43](), [best-practice/claude-settings.md:81](), [CLAUDE.md:95]()

---

## Context Budget and the 1M Token Window

Claude Code operates with a 1 million token context window. Context consumption is managed through a hierarchy of system instructions, project files, and conversation history.

```mermaid
graph LR
    subgraph "Context Budget Allocation"
        Total["1M Token Window"]
        
        System["System Instructions<br/>(Claude Code internals)"]
        CLAUDE["CLAUDE.md Files<br/>(Ancestor + Descendant)"]
        Rules["Rules Files<br/>(.claude/rules/)"]
        Memory["Auto-memory<br/>(Learned patterns)"]
        Conversation["Active Conversation<br/>(Messages + Tool Results)"]
        
        Total --> System
        Total --> CLAUDE
        Total --> Rules
        Total --> Memory
        Total --> Conversation
    end
    
    subgraph "Compaction Strategy"
        Monitor["/usage command"]
        Threshold["50% usage threshold"]
        Manual["/compact command"]
        Auto["Auto-compaction"]
        
        Monitor --> Threshold
        Threshold -->|"Recommended"| Manual
        Threshold -->|"Automatic at higher %"| Auto
    end
```

**Diagram: Context Budget Allocation and Compaction Flow**

### Context Usage Thresholds

| Usage Level | Behavior | Recommendation |
|-------------|----------|----------------|
| 0-50% | Normal operation | Continue working |
| 50-75% | **Manual compaction recommended** | Run `/compact` at ~50% context usage [CLAUDE.md:98]() |
| 75-90% | Performance degradation begins | `/compact` or `/clear` required |
| 90-100% | **Agent dumb zone** — quality degrades significantly | `/clear` to start fresh session |

The **agent dumb zone** phenomenon occurs when context usage exceeds ~75%. Claude's responses become less accurate and may ignore critical instructions as the context window fills up.

**Sources:** [README.md:52](), [CLAUDE.md:98](), [changelog/best-practice/claude-settings/changelog.md:39]()

---

## Main Context vs Isolated Context

Claude Code maintains two distinct context environments to ensure task focus and prevent history pollution.

### Main Context (Shared)

Used by **Commands** and **Skills** executed in the primary session. 
- **Commands**: Prompt templates that run within the main conversation context. [README.md:27](), [.claude/commands/weather-orchestrator.md:1-8]()
- **Skills**: Preloadable knowledge units that extend the primary context. [README.md:28](), [CLAUDE.md:21-32]()

### Isolated Context (Per-Agent)

Used by **Subagents** spawned via the `Agent` tool (formerly `Task`). [README.md:26](), [CLAUDE.md:50]()
- **Fresh context**: Subagents run in isolated contexts with specific permissions and models. [README.md:26]()
- **Agent Memory**: Persistent memory scope can be configured for agents (`user`, `project`, or `local`). [CLAUDE.md:69]()
- **Tooling**: Subagents can be restricted to specific tools using the `allowedTools` or `disallowedTools` fields in their frontmatter. [CLAUDE.md:61-62](), [.claude/agents/presentation-claude-gemini.md:4-15]()
- **Isolation Mode**: Setting `isolation: "worktree"` forces the agent to run in a temporary git worktree, isolating filesystem changes. [CLAUDE.md:72]()

```mermaid
graph TB
    subgraph "Subagent Environment"
        AGENT["Agent(...) Tool Call"]
        
        subgraph "Isolated Context Assembly"
            AMEM["MEMORY.md<br/>(Persistent Scope)"]
            ACLAUDE["CLAUDE.md<br/>(CWD Context)"]
            ASKILLS["skills: field<br/>(Preloaded)"]
            AMODEL["model: field<br/>(Override)"]
            AWORK["isolation: worktree<br/>(Filesystem Isolation)"]
        end
        
        AGENT --> AMEM
        AGENT --> ACLAUDE
        AGENT --> ASKILLS
        AGENT --> AMODEL
        AGENT --> AWORK
        
        AMEM --> RUN["Autonomous Execution"]
        ACLAUDE --> RUN
        ASKILLS --> RUN
        AMODEL --> RUN
        AWORK --> RUN
    end
```

**Diagram: Isolated Context Assembly for Subagents**

**Sources:** [README.md:26](), [CLAUDE.md:50-73](), [.claude/agents/presentation-claude-gemini.md:1-18](), [.claude/agents/presentation-vibe-coding.md:1-22]()

---

## Context Engineering Best Practices

### CLAUDE.md Size Limits

| Recommendation | Limit | Reason |
|----------------|-------|--------|
| **Per-file size** | < 150-200 lines | Ensures reliable instruction-following; prevents instruction dilution [CLAUDE.md:94]() |
| **Total CLAUDE.md count** | Minimize | Each additional file increases context consumption |
| **Rules vs CLAUDE.md** | Use `.claude/rules/` | Modularize path-scoped guidelines to keep CLAUDE.md lean [README.md:35]() |

**Sources:** [README.md:35](), [CLAUDE.md:94]()

### When to Use Each Context Mechanism

| Use Case | Mechanism | Example |
|----------|-----------|---------|
| **Project-wide conventions** | Root `CLAUDE.md` | Commit formats, PR templates [README.md:35]() |
| **Component-specific patterns** | Subdir `CLAUDE.md` | Frontend vs Backend standards |
| **Organized instruction modules** | `.claude/rules/` | Path-scoped modular instructions via `paths:` YAML [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]() |
| **Persistent agent knowledge** | `MEMORY.md` | Agent-learned patterns [CLAUDE.md:69]() |
| **One-off workflows** | `.claude/commands/` | Custom slash commands [README.md:27](), [.claude/commands/weather-orchestrator.md:10-22]() |

**Sources:** [README.md:27-35](), [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]()

---

## Context Management Commands

Claude Code provides several slash commands for context management:

| Command | Purpose | Usage |
|---------|---------|-------|
| `/usage` | View current context usage breakdown | Monitor consumption by source |
| `/compact` | Manually compact conversation history | Recommended at 50% usage [CLAUDE.md:98]() |
| `/clear` | Reset context mid-session | Start fresh when switching tasks |
| `/rewind` | Undo recent changes and conversation | Recover from checkpointing [README.md:36]() |
| `/status` | View agent and task status | Track background context execution |

**Sources:** [README.md:36, 52](), [best-practice/claude-settings.md:28](), [CLAUDE.md:98]()

---

## Memory Limitations and Non-Determinism

A critical reality of working with Claude Code's context management is that the presence of files like `MEMORY.md` or `CLAUDE.md` does not guarantee perfect adherence.

- Instructions are **probabilistic suggestions**, not hard constraints.
- Context overload (approaching the 1M token limit) directly reduces instruction adherence.
- Critical constraints should be verified with **Plan Mode** (`/plan`) and explicit verification steps. [CLAUDE.md:99]()

**Sources:** [README.md:48](), [CLAUDE.md:99](), [changelog/best-practice/claude-settings/changelog.md:59]()

---

