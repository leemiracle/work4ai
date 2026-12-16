<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/settings.json](.claude/settings.json)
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
- [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html](presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html)
- [presentation/assets/concepts/context/context-window.jpeg](presentation/assets/concepts/context/context-window.jpeg)
- [presentation/assets/concepts/context/context.jpg](presentation/assets/concepts/context/context.jpg)
- [presentation/assets/concepts/context/lost-in-the-middle.png](presentation/assets/concepts/context/lost-in-the-middle.png)
- [presentation/assets/concepts/skills/skill-created.jpg](presentation/assets/concepts/skills/skill-created.jpg)
- [presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg](presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the Claude Code ecosystem. It serves as a reference for onboarding engineers to understand the implementation details and architectural patterns of the codebase.

## Terminology

### Agentic Engineering
The transition from "Vibe Coding" (unstructured prompting) to a systematic, multi-agent approach for software development. It involves defining specialized roles, validation gates, and structured memory management to ensure reliability at scale [README.md:2-2](), [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html:120-140]().

### Agent Dumb Zone
A phenomenon where a model's performance degrades as the context window nears its limit (often around 80-90% of the 1M token capacity). Claude Code mitigates this via the `/compact` command and auto-compaction settings [best-practice/claude-settings.md:74-74](), [best-practice/claude-commands.md:63-63]().

### Agent Teams
A pattern where multiple independent Claude Code sessions coordinate via a shared task list or environment. This is contrasted with single-session subagents and can be configured via `teammateMode` (auto, in-process, or tmux) [README.md:65-65](), [changelog/best-practice/claude-settings/changelog.md:37-37](), [changelog/best-practice/concepts/changelog.md:20-20]().

### Auto-Compaction
The automated process of summarizing the conversation history to free up context window space. It is triggered when token usage hits a specific threshold, configurable via settings and environment variables like `CLAUDE_CODE_MAX_OUTPUT_TOKENS` [best-practice/claude-settings.md:74-74](), [changelog/best-practice/claude-settings/changelog.md:39-39]().

### Bash Patterns
The use of the `Bash` tool to execute terminal commands. Claude Code includes specialized handling for these, and security is managed via `permissions.ask` for dangerous commands. Managed settings can also restrict bash via `sandbox.filesystem.allowWrite` [best-practice/claude-settings.md:81-81](), [changelog/best-practice/claude-settings/changelog.md:21-21]().

### bypassPermissions
A high-privilege `permissionMode` that allows a subagent or skill to execute tools without requesting user approval [best-practice/claude-subagents.md:26-26]().

### Checkpointing
An automatic, git-based system that tracks file edits. It allows users to "rewind" the state of the codebase to a previous turn using the `/rewind` command [README.md:34-34](), [best-practice/claude-commands.md:66-66](), [changelog/best-practice/concepts/changelog.md:25-25]().

### Claude Code
The CLI-based agentic environment (`claude.ai/code`) that orchestrates LLMs, tools, and local filesystem access [README.md:1-4]().

### CLAUDE.md
The primary persistent memory file used to provide project-specific instructions, coding standards, and architectural overviews. It is recommended to keep these files under 200 lines to maintain context efficiency [README.md:33-33](), [best-practice/claude-settings.md:81-81]().

### Codex CLI
A complementary tool used in the "Cross-Model Development Workflow" for QA reviews and verification, while Claude Code handles planning and implementation [README.md:36-36](), [changelog/development-workflows/changelog.md:69-69]().

### Command
Simple, user-invoked prompt templates defined in `.claude/commands/*.md`. They are used for workflow orchestration and injecting knowledge into the current context [README.md:25-25](), [best-practice/claude-commands.md:17-35]().

### Context Engineering
The practice of managing the LLM's context window through hierarchical `CLAUDE.md` files, modular rules in `.claude/rules/`, and efficient tool usage to prevent "context bloat" [README.md:33-33]().

### Context Fork
An isolation pattern where a skill or command runs in a fresh, isolated subagent context to prevent polluting the main session's history [best-practice/claude-skills.md:31-31](), [best-practice/claude-commands.md:32-32]().

### Effort Level
A setting that controls the model's reasoning depth (e.g., `low`, `medium`, `high`, `xhigh`, `max`). It can be set globally via `/effort` or overridden per agent/command [best-practice/claude-commands.md:31-31](), [best-practice/claude-subagents.md:33-33](), [best-practice/claude-commands.md:74-74](), [changelog/best-practice/claude-settings/changelog.md:19-19]().

### Extra Usage
A pay-as-you-go billing mechanism that allows users to continue using Claude Code after exhausting their subscription's base capacity, managed via the `/extra-usage` command [best-practice/claude-commands.md:63-63]().

### Fast Mode
A performance-optimized mode for quicker responses, which can be toggled in settings via `fastModePerSessionOptIn` or the `/fast` command [best-practice/claude-settings.md:88-88](), [README.md:52-52](), [changelog/best-practice/concepts/changelog.md:28-28]().

### Goal Command
A long-running task command `/goal` (introduced v2.1.80) that allows Claude to work autonomously toward a specific condition-based objective [best-practice/claude-commands.md:72-72]().

### Harness
The deterministic execution layer comprising agents, skills, hooks, and commands that provides leverage beyond simple prompting [README.md:22-35]().

### Hooks
User-defined handlers (scripts, commands, or agents) that trigger on 17+ lifecycle events such as `PreToolUse`, `SessionStart`, or `SubagentStart`. They run outside the agentic loop [README.md:30-30](), [best-practice/claude-settings.md:20-20]().

### Isolation (Worktree)
A feature that allows subagents to run in a temporary git worktree, preventing them from interfering with the user's active working directory [best-practice/claude-subagents.md:34-34]().

### MCP (Model Context Protocol)
An open protocol that enables Claude Code to connect to external tools, databases, and APIs (e.g., Playwright, Tavily) via a standardized interface [README.md:31-31](), [best-practice/claude-settings.md:21-21]().

### MEMORY.md
Files used for persistent agent memory, typically stored in `~/.claude/projects/<project>/memory/` or project-local directories to maintain state across sessions [README.md:35-35](), [best-practice/claude-subagents.md:31-31]().

### permissionMode
A configuration field defining the safety level for tool execution. Modes include `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, and `plan` [best-practice/claude-subagents.md:26-26](), [changelog/best-practice/claude-subagents/changelog.md:147-147]().

### Plugin
Distributable packages containing bundles of skills, subagents, hooks, and MCP servers. Managed via the `/plugin` command [README.md:32-32](), [best-practice/claude-commands.md:77-77]().

### Power-ups
Interactive lessons (introduced in v2.1.90) that teach Claude Code features like file references, background tasks, and model dialing through the `/powerup` command [README.md:51-51]().

### Programmatic Tool Calling (PTC)
Advanced tool use patterns released with Opus/Sonnet 4.6 that allow for more efficient tool interactions and token savings [best-practice/claude-settings.md:6-6]().

### Progressive Disclosure
An architectural pattern where complex capabilities are hidden behind subagents or skills, only being "disclosed" (loaded into context) when specifically required for a task [best-practice/claude-subagents.md:22-22]().

### Ralph Wiggum Loop
A community-named pattern for autonomous development loops, often associated with the `/loop` command or specialized autonomous plugins [README.md:51-51](), [best-practice/claude-skills.md:46-46]().

### Rolling Window
The 5-hour time frame used to calculate rate limits for subscription plans (Pro/Team) [README.md:60-60]().

### RPI Workflow
A structured Research → Plan → Implement methodology involving validation gates and multi-agent team coordination [README.md:29-29]().

### Rules
Modular, path-scoped instructions stored in `.claude/rules/` that extend the global instructions found in `CLAUDE.md` [README.md:35-35](), [changelog/best-practice/concepts/changelog.md:24-24]().

### Sandbox
A security layer that isolates the LLM's execution environment, restricting filesystem and network access based on `settings.json` configurations [best-practice/claude-settings.md:22-22](), [best-practice/claude-commands.md:55-55]().

### Skill
Configurable, auto-discoverable units of knowledge stored in `.claude/skills/<name>/SKILL.md`. Unlike commands, skills can be preloaded into agents or auto-activated based on file paths [README.md:28-28](), [best-practice/claude-skills.md:17-35]().

### Stochastic Parrot
A term used in AI theory to describe LLMs that predict the next token based on probability without true "understanding"; Claude Code's harness is designed to provide the deterministic grounding needed to overcome this [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html:150-165]().

### Subagent
An autonomous actor running in an isolated context with its own tools, permissions, and memory. Spawned via the `Agent` tool (formerly `Task` tool) [README.md:26-26](), [best-practice/claude-subagents.md:23-23]().

### Task Tool
The legacy name for the `Agent` tool, used to spawn subagents. It remains supported as an alias [best-practice/claude-subagents.md:23-23]().

### Teleport
A concept related to moving context or sessions, specifically the `/desktop` command which allows continuing a session in the Claude Code Desktop app [best-practice/claude-commands.md:83-83]().

### Vibe Coding
Unstructured, prompt-based development without formal engineering constraints. Claude Code encourages moving beyond this toward Agentic Engineering [README.md:2-2]().

### Worktree
A git feature used by Claude Code to create isolated environments for agents to work in, preventing uncommitted changes from being affected [best-practice/claude-subagents.md:34-34]().

---

## Architectural Diagrams

### Context and Memory Flow
This diagram illustrates how Natural Language instructions in `CLAUDE.md` and `Rules` are ingested into the LLM's "Code Entity Space" during a session.

**Instruction Ingestion Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CLAUDE.md"] -- "Global Instructions" --> C["SystemPrompt"]
        B[".claude/rules/*.md"] -- "Path-scoped Rules" --> C
        D["UserPrompt"] -- "Task Description" --> E["ContextWindow"]
    end

    subgraph "CodeEntitySpace"
        C --> E
        E -- "Triggers" --> F["Agent()Tool"]
        E -- "Triggers" --> G["Skill()Tool"]
        F -- "Spawns" --> H["SubagentContext"]
        G -- "Injects" --> I["CurrentContext"]
    end
    
    subgraph "Persistence"
        H -- "Writes" --> J["MEMORY.md"]
        E -- "Checkpoint" --> K["GitRef(Rewind)"]
    end
```
**Sources:** [README.md:24-34](), [best-practice/claude-subagents.md:31-31](), [best-practice/claude-skills.md:17-35](), [changelog/best-practice/concepts/changelog.md:25-25]()

### Orchestration: Command to Agent
The following diagram bridges the user's intent (Slash Command) to the execution of code via specialized agents and tools.

**Orchestration Logic**
```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "/weather-orchestrator(Command)"
    participant A as "weather-agent(Agent)"
    participant S as "weather-fetcher(Skill)"
    participant T as "WebFetch(Tool)"

    U->>C: "Invokes slash command"
    C->>A: "Agent(subagent_type='weather-agent')"
    Note over A: "Preloads Skills via Frontmatter"
    A->>S: "Accesses preloaded instructions"
    S->>T: "WebFetch(url='api.open-meteo.com')"
    T-->>A: "Returns temperature data"
    A-->>C: "Returns summarized result"
    C-->>U: "Displays final output"
```
**Sources:** [best-practice/claude-subagents.md:28-28](), [best-practice/claude-commands.md:33-33](), [best-practice/claude-skills.md:32-32](), [.claude/commands/weather-orchestrator.md:1-20]()

---

## Configuration Reference Table

| Term | Code Pointer | Scope |
| :--- | :--- | :--- |
| **Settings Hierarchy** | [best-practice/claude-settings.md:32-42]() | Managed > CLI > Local > Project > User |
| **Permission Rules** | [best-practice/claude-settings.md:19-19]() | allow, ask, deny |
| **Lifecycle Hooks** | [best-practice/claude-settings.md:20-20]() | PreToolUse, SessionStart, SubagentStart, etc. |
| **Official Agents** | [best-practice/claude-subagents.md:40-49]() | general-purpose, Explore, Plan, statusline-setup, claude-code-guide |
| **Official Skills** | [best-practice/claude-skills.md:38-51]() | simplify, batch, debug, loop, claude-api, fewer-permission-prompts, run, verify |

**Sources:** [best-practice/claude-settings.md:32-51](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:38-51]()