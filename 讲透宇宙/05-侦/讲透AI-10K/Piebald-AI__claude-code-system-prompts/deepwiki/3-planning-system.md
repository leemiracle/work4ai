<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 3 Planning System · fetched 2026-11-19 -->

# Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/skill-debugging.md](system-prompts/skill-debugging.md)
- [system-prompts/system-prompt-agent-summary-generation.md](system-prompts/system-prompt-agent-summary-generation.md)
- [system-prompts/system-prompt-git-status.md](system-prompts/system-prompt-git-status.md)
- [system-prompts/system-reminder-plan-mode-is-active-5-phase.md](system-prompts/system-reminder-plan-mode-is-active-5-phase.md)
- [system-prompts/system-reminder-plan-mode-is-active-subagent.md](system-prompts/system-reminder-plan-mode-is-active-subagent.md)
- [system-prompts/system-reminder-plan-mode-is-active.md](system-prompts/system-reminder-plan-mode-is-active.md)
- [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md](system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md)
- [system-prompts/tool-description-exitplanmode.md](system-prompts/tool-description-exitplanmode.md)
- [system-prompts/tool-description-websearch.md](system-prompts/tool-description-websearch.md)

</details>



The Planning System enables Claude Code to perform structured architectural design and exploration before implementation. It provides distinct planning workflows that operate in a restricted **READ-ONLY** mode to prevent system modifications during the design phase. The system enforces a strict approval gate where users must review and approve plans via specialized tools before execution begins.

For information about agent coordination during plan execution, see [Team Coordination and Multi-Agent System](#4). For verification of completed implementations, see [Verification and Testing System](#5).

## Plan Mode Constraints

Plan mode enforces READ-ONLY restrictions that prevent all system modifications except to the plan file itself. When plan mode is active, the agent:

- **Cannot** use `Edit` or `Write` tools on any file except the designated plan file [system-prompts/system-reminder-plan-mode-is-active-subagent.md:11-15]().
- **Cannot** run `Bash` commands that modify state (non-readonly tools) [system-prompts/system-reminder-plan-mode-is-active-subagent.md:11]().
- **Cannot** create commits, modify configurations, or change any system state [system-prompts/system-reminder-plan-mode-is-active-subagent.md:11]().
- **Can** use read-only tools to explore the codebase to understand existing patterns [system-prompts/system-reminder-plan-mode-is-active.md:13-14]().
- **Can** launch read-only sub-agents (Explore agents) [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:10]().
- **Can** use `AskUserQuestion` to clarify requirements [system-prompts/system-reminder-plan-mode-is-active.md:16]().

The READ-ONLY constraint is absolute and supersedes all other instructions [system-prompts/system-reminder-plan-mode-is-active-subagent.md:11]().

Sources: [system-prompts/system-reminder-plan-mode-is-active.md:12-20](), [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:9-10](), [system-prompts/system-reminder-plan-mode-is-active-subagent.md:11-17]()

## Five-Phase Planning Workflow

The five-phase workflow follows a structured progression from exploration through design to plan finalization. It is optimized for complex tasks where architectural design is required before any code is written.

### Phase 1: Initial Understanding
The goal is to gain a comprehensive understanding of the request by reading code and asking questions. In this phase, only the `EXPLORE_SUBAGENT` type is permitted [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:9-10]().

- **Parallel Exploration**: Launch up to `PLAN_V2_EXPLORE_AGENT_COUNT` agents in parallel to search for existing functions, utilities, and patterns [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:14-17]().
- **Search Focus**: Each agent is provided a specific area to explore (e.g., one for implementations, one for related components, one for testing patterns) [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:18-19]().

For details, see [Five-Phase Planning Workflow](#3.2).

Sources: [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:9-19]()

## Plan Mode Tools

The Planning System relies on specific tools to manage the lifecycle of a plan and ensure user oversight.

### EnterPlanMode and ExitPlanMode
Planning is initiated via `EnterPlanMode` and finalized using `ExitPlanMode`.

- **`ExitPlanMode`**: This tool is used when the agent has finished writing the plan to the plan file and is ready for user approval [system-prompts/tool-description-exitplanmode.md:8]().
- **Approval Mechanism**: `ExitPlanMode` does not take plan content as a parameter; it reads the plan from the file previously written by the agent [system-prompts/tool-description-exitplanmode.md:11-12]().
- **Constraint**: The agent must NOT use `AskUserQuestion` to ask "Is this plan okay?"—`ExitPlanMode` is the dedicated mechanism for requesting plan approval [system-prompts/tool-description-exitplanmode.md:24]().

### Plan File Management
Agents must build their plan incrementally by writing to or editing a specific plan file [system-prompts/system-reminder-plan-mode-is-active-subagent.md:14-15]().

- **File Path**: The path is defined in `SYSTEM_REMINDER.planFilePath` [system-prompts/system-reminder-plan-mode-is-active-subagent.md:14]().
- **Tooling**: Use the `WRITE_TOOL` to create the plan and `EDIT_TOOL` for incremental updates [system-prompts/system-reminder-plan-mode-is-active-subagent.md:14]().

For details, see [Plan Mode Tools](#3.4).

Sources: [system-prompts/tool-description-exitplanmode.md:8-30](), [system-prompts/system-reminder-plan-mode-is-active-subagent.md:13-17]()

## Planning Entity Mapping

The following diagram bridges the high-level planning phases to the specific tools and agents defined in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Planning Phases)"
        P1["Phase 1: Explore"]
        P2["Phase 2: Design"]
        P3["Phase 3: Finalize"]
        P4["Phase 4: Approval"]
    end

    subgraph "Code Entity Space (Tools & Agents)"
        EXPLORE["EXPLORE_SUBAGENT"]
        ASK["AskUserQuestion"]
        EXIT["ExitPlanMode"]
        PLAN_FILE["planFilePath (Markdown)"]
        WRITE["WRITE_TOOL / EDIT_TOOL"]
    end

    P1 --> EXPLORE
    P1 --> WRITE
    P2 --> WRITE
    P2 --> ASK
    P3 --> PLAN_FILE
    P4 --> EXIT

    style EXPLORE stroke-dasharray: 5 5
    style EXIT stroke-width:4px
```

Sources: [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:9-19](), [system-prompts/tool-description-exitplanmode.md:8-13](), [system-prompts/system-reminder-plan-mode-is-active-subagent.md:14-15]()

## Integration with Git and PR Workflows

Once a plan is approved and executed, the system transitions to implementation, which often involves Git operations. While planning is READ-ONLY, the resulting implementation strategy must adhere to strict safety protocols.

### Git Safety Protocol
Implementation plans must account for the following constraints when generating commits:
- **No Interactive Flags**: Never use `-i` (e.g., `git add -i`) as it is not supported [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:19]().
- **Specific Staging**: Prefer naming specific files over `git add .` to avoid committing secrets like `.env` [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:20, 36]().
- **No Force Pushing**: `NEVER` run force push to main/master [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:34]().
- **Commit Format**: Use HEREDOCs for commit messages to ensure correct formatting [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:63-71]().

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant P as Plan File
    participant U as User
    participant G as Git/Bash Tool

    Note over C, G: Planning Phase (Read-Only)
    C->>P: Write implementation strategy
    C->>U: ExitPlanMode (Request Approval)
    U->>C: Approve Plan

    Note over C, G: Implementation Phase
    C->>G: git status & git diff
    C->>G: git add [specific_files]
    C->>G: git commit -m "$(cat <<'EOF'...)"
    Note right of G: Follows Git Safety Protocol
```

Sources: [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:18-71](), [system-prompts/tool-description-exitplanmode.md:8-13]()

---

