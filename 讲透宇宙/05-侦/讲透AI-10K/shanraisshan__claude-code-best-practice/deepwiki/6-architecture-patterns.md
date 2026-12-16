<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 6 Architecture Patterns · fetched 2026-11-19 -->

# Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/how-to-implement.svg](!/tags/how-to-implement.svg)
- [!/tags/how-to-use.svg](!/tags/how-to-use.svg)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [implementation/claude-commands-implementation.md](implementation/claude-commands-implementation.md)
- [implementation/claude-skills-implementation.md](implementation/claude-skills-implementation.md)
- [implementation/claude-subagents-implementation.md](implementation/claude-subagents-implementation.md)
- [orchestration-workflow/orchestration-workflow.gif](orchestration-workflow/orchestration-workflow.gif)
- [orchestration-workflow/orchestration-workflow.svg](orchestration-workflow/orchestration-workflow.svg)

</details>



This page documents the advanced architectural patterns and real-world implementation examples demonstrated in the `claude-code-best-practice` repository. These patterns represent battle-tested approaches for building maintainable, context-efficient Claude Code workflows.

The repository showcases seven primary architectural patterns:

1.  **Command → Agent → Skill Orchestration** — The core three-tier pattern for complex workflows.
2.  **Agent Memory Architecture** — Persistent learning across sessions via memory scopes (user/project/local).
3.  **Weather Orchestration Example** — The canonical implementation of the orchestration pattern.
4.  **Self-Evolution and Documentation Maintenance** — A meta-pattern where agents maintain the repository's own documentation.
5.  **Presentation Curator System** — A specialized agent system with structure validation and self-evolution.
6.  **Agent Teams** — Coordination between multiple independent Claude Code sessions via shared task lists.
7.  **The Harness Architecture** — The deterministic execution layer (agents, skills, hooks, commands) that provides leverage beyond simple prompting.

Sources: [CLAUDE.md:9-18](), [CLAUDE.md:49-56](), [README.md:22-39]()

## System Architecture Overview

The repository demonstrates a layered architecture where orchestration patterns sit at the core, supported by configuration, memory, and automation systems. The following diagram bridges the natural language concepts to the specific code entities used in the system.

```mermaid
graph TB
    subgraph "Interface_Space"
        CLI["claude_CLI"]
        Slash["/weather-orchestrator<br/>(Slash_Command)"]
    end
    
    subgraph "Code_Entity_Space_(Orchestration)"
        Commands[".claude/commands/weather-orchestrator.md<br/>(Entry_Point)"]
        Agents[".claude/agents/weather-agent.md<br/>(Execution_Context)"]
        Skills[".claude/skills/weather-fetcher/SKILL.md<br/>(Domain_Knowledge)"]
        
        Commands -->|"delegates_via<br/>Agent()_tool"| Agents
        Commands -->|"invokes_via<br/>Skill()_tool"| SkillSVG[".claude/skills/weather-svg-creator/SKILL.md"]
        Agents -->|"preloads_via<br/>'skills'_frontmatter"| Skills
    end
    
    subgraph "Supporting_Systems"
        Memory["CLAUDE.md<br/>MEMORY.md"]
        Config[".claude/settings.json<br/>(Permissions/Hooks)"]
        Hooks[".claude/hooks/scripts/hooks.py<br/>(Event_Handler)"]
    end
    
    CLI --> Slash
    Slash --> Commands
    
    Memory -.provides_context.-> Commands
    Memory -.provides_context.-> Agents
    Config -.configures.-> Commands
    Config -.configures.-> Agents
    Hooks -.triggers_on.-> Commands
    Hooks -.triggers_on.-> Agents
```

**Figure: High-Level Architecture Layers**

| Layer | File Locations | Purpose |
| :--- | :--- | :--- |
| **Interface** | CLI, slash commands | User interaction entry points |
| **Orchestration** | `.claude/commands/`, `.claude/agents/`, `.claude/skills/` | Core workflow execution |
| **Supporting** | `CLAUDE.md`, `.claude/settings.json`, `.claude/hooks/` | Context, configuration, and automation |

Sources: [CLAUDE.md:11-16](), [CLAUDE.md:20-32](), [CLAUDE.md:37-43](), [CLAUDE.md:75-82]()

## 6.1 Command → Agent → Skill Orchestration

The foundational architecture of this repository is the three-tier orchestration pattern. It separates user interaction (Commands) from autonomous execution (Agents) and specialized domain knowledge (Skills).

*   **Commands**: Entry points defined in `.claude/commands/` that handle user input and coordinate sub-tasks using the `AskUserQuestion` and `Agent` tools [[.claude/commands/weather-orchestrator.md:1-59]]().
*   **Agents**: Autonomous actors defined in `.claude/agents/` that execute in isolated contexts using the `Agent` tool (formerly `Task`) [[CLAUDE.md:49-56]]().
*   **Skills**: Reusable instruction units in `.claude/skills/` that can be preloaded into agents or invoked directly via the `Skill` tool [[CLAUDE.md:20-32]]().

For details, see [Command → Agent → Skill Orchestration](#6.1).

Sources: [CLAUDE.md:49-56](), [CLAUDE.md:11-18]()

## 6.2 Agent Memory Architecture

Agent memory provides subagents with a persistent markdown-based knowledge store (`MEMORY.md`). This allows agents to "remember" patterns and decisions across different sessions [[CLAUDE.md:69]](). The system supports different scopes to manage how knowledge is shared or isolated.

| Scope | Location | Version Controlled | Best For |
| :--- | :--- | :--- | :--- |
| `user` | `~/.claude/agent-memory/` | No | Cross-project knowledge |
| `project` | `.claude/agent-memory/` | Yes | Team-shared project knowledge |
| `local` | `.claude/agent-memory-local/` | No | Personal project knowledge |

For details, see [Agent Memory Architecture](#6.2).

Sources: [CLAUDE.md:69](), [README.md:35]()

## 6.3 Weather Orchestration Example

The weather system is the primary reference implementation for the Command → Agent → Skill pattern [[CLAUDE.md:11-18]](). It demonstrates how a single command can orchestrate an agent with preloaded skills to fetch data and then use a standalone skill to generate visual output.

```mermaid
sequenceDiagram
    participant User
    participant Cmd as ".claude/commands/weather-orchestrator.md"
    participant Agent as ".claude/agents/weather-agent.md"
    participant SkillF as ".claude/skills/weather-fetcher/SKILL.md"
    participant SkillS as ".claude/skills/weather-svg-creator/SKILL.md"
    
    User->>Cmd: Invoke /weather-orchestrator
    Cmd->>User: AskUserQuestion (Celsius or Fahrenheit?)
    User-->>Cmd: Celsius
    Cmd->>Agent: Agent(subagent_type="weather-agent")
    Note over Agent,SkillF: Agent has weather-fetcher preloaded
    Agent->>SkillF: Follow instructions to fetch from Open-Meteo
    SkillF-->>Agent: 26.2°C
    Agent-->>Cmd: Return temperature=26.2, unit=Celsius
    Cmd->>SkillS: Skill(skill="weather-svg-creator")
    SkillS->>SkillS: Write weather.svg & output.md
    SkillS-->>Cmd: Success
    Cmd-->>User: Display Output Summary
```

For details, see [Weather Orchestration Example](#6.3).

Sources: [.claude/commands/weather-orchestrator.md:24-50](), [CLAUDE.md:11-18](), [implementation/claude-subagents-implementation.md:86-99]()

## 6.4 Self-Evolution and Documentation Maintenance

This pattern ensures that `CLAUDE.md` and related rules stay updated as the tool evolves. Specialized agents are instructed to update their own knowledge (Skills and Agent definitions) after every execution to prevent knowledge drift [[.claude/agents/presentation-claude-gemini.md:96-104]](). This is facilitated by multi-phase research workflows that verify codebase changes against documentation.

For details, see [Self-Evolution and Documentation Maintenance](#6.4).

Sources: [CLAUDE.md:86-89](), [.claude/agents/presentation-claude-gemini.md:96-104](), [.claude/agents/presentation-vibe-coding.md:76-107]()

## 6.5 Presentation Curator System

The presentation curation system uses specialized agents to maintain interactive slide decks [[.claude/rules/presentation.md:1-31]](). The system routes requests based on the target path to ensure specialized handling for different presentation types (e.g., `presentation-vibe-coding` vs `presentation-claude-gemini`). These agents follow a rigorous workflow:
1. **Understand Current State**: Read existing structure and level systems [[.claude/agents/presentation-claude-gemini.md:68-75]]().
2. **Apply Changes**: Modify content while maintaining sequential slide numbering [[.claude/agents/presentation-claude-gemini.md:77-83]]().
3. **Verify Integrity**: Validate `data-slide` sequences and level transitions [[.claude/agents/presentation-claude-gemini.md:85-95]]().
4. **Self-Evolution**: Update their own "Learnings" section to maintain internal state [[.claude/agents/presentation-claude-gemini.md:96-112]]().

For details, see [Presentation Curator System](#6.5).

Sources: [.claude/rules/presentation.md:8-27](), [.claude/agents/presentation-claude-gemini.md:1-112](), [.claude/agents/presentation-vibe-coding.md:1-120]()

## 6.6 Agent Teams

The Agent Teams pattern involves multiple independent Claude Code sessions coordinating via a shared task list [[CLAUDE.md:99-101]](). This differs from single-session subagents by allowing true parallel execution and long-running task management. The pattern is implemented through a human-gated task list workflow for multi-step engineering tasks, ensuring that large tasks are broken down into subtasks small enough to complete under context limits [[CLAUDE.md:99-102]]().

For details, see [Agent Teams](#6.6).

Sources: [CLAUDE.md:99-102](), [README.md:26]()

## 6.7 The Harness Architecture

The Harness Architecture explains why Claude Code's ecosystem (agents, skills, hooks, commands) is not just "prompts in disguise." It represents a deterministic execution layer that provides leverage prompts alone cannot replicate [[README.md:22-39]](). By combining a 1M context window with structured tools and lifecycle hooks, the harness creates a stable environment for agentic engineering [[best-practice/claude-settings.md:6-28]]().

For details, see [The Harness Architecture](#6.7).

Sources: [README.md:22-39](), [best-practice/claude-settings.md:6-68](), [CLAUDE.md:47-84]()

---

