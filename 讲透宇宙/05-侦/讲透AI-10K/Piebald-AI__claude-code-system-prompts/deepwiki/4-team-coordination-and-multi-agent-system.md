<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 4 Team Coordination and Multi-Agent System · fetched 2026-11-19 -->

# Team Coordination and Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/data-managed-agents-endpoint-reference.md](system-prompts/data-managed-agents-endpoint-reference.md)
- [system-prompts/skill-building-llm-powered-applications-with-claude.md](system-prompts/skill-building-llm-powered-applications-with-claude.md)
- [system-prompts/skill-model-migration-guide.md](system-prompts/skill-model-migration-guide.md)
- [system-prompts/system-prompt-coordinator-mode-orchestration.md](system-prompts/system-prompt-coordinator-mode-orchestration.md)
- [system-prompts/system-prompt-teammate-communication.md](system-prompts/system-prompt-teammate-communication.md)
- [system-prompts/system-reminder-team-coordination.md](system-prompts/system-reminder-team-coordination.md)
- [system-prompts/tool-description-taskcreate.md](system-prompts/tool-description-taskcreate.md)
- [system-prompts/tool-description-tasklist.md](system-prompts/tool-description-tasklist.md)
- [system-prompts/tool-description-taskupdate.md](system-prompts/tool-description-taskupdate.md)

</details>



## Purpose and Scope

This document describes Claude Code's multi-agent swarm coordination architecture, which enables multiple AI agents to collaborate autonomously on complex tasks through shared task queues and peer-to-peer messaging. The system supports both coordinator-teammate hierarchies and peer-to-peer collaboration patterns.

For information about specialized subagents (Explore, Plan, Security Monitor, etc.), see [Agent Architecture](#2.2). For planning workflows, see [Planning System](#3). For verification workflows, see [Verification and Testing System](#5).

---

## Team Coordination Overview
Claude Code's team coordination system implements a shared-resource model where a coordinator agent spawns teammate agents that work autonomously by claiming tasks from a shared queue and communicating via direct or broadcast messages.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Request"]
        Goal["Project Goal"]
    end

    subgraph "Code Entity Space: Coordination"
        Coordinator["Coordinator (team-lead)"]
        TeamCreate["TeamCreate Tool"]
        AgentTool["Agent Tool (spawn)"]
        
        subgraph "Shared Resources (.claude/teams/)"
            TaskList["task-list.json"]
            TeamConfig["team-config.json"]
            SharedMemory["memory/*.md"]
        end
    end

    User --> Coordinator
    Coordinator --> TeamCreate
    TeamCreate --> TeamConfig
    TeamCreate --> TaskList
    Coordinator --> AgentTool
    AgentTool --> Teammate["Teammate Agent"]
    
    Teammate -- "Reads Identity" --> TeamConfig
    Teammate -- "Claims Work" --> TaskList
    Teammate -- "Shares Context" --> SharedMemory
```

**Key Principles:**
1.  **Shared State**: All agents read from and write to the same task list file [system-prompts/system-reminder-team-coordination.md:16-18]().
2.  **Autonomous Claiming**: Agents independently claim tasks without coordinator assignment [system-prompts/tool-description-tasklist.md:14-17]().
3.  **Named Identity**: Agents are addressed by human-readable names (e.g., `team-lead`, `researcher`), not UUIDs [system-prompts/system-reminder-team-coordination.md:24-32]().

For details, see [Team Coordination Overview](#4.1).

**Sources:** [system-prompts/system-reminder-team-coordination.md:8-33](), [system-prompts/tool-description-tasklist.md:10-30]()

---

## Task Management System
The `Task` toolset provides a structured way to organize complex engineering work. It moves beyond simple chat by creating a trackable state machine for every unit of work.

### Task Workflow
Tasks progress through a standard lifecycle: `pending` → `in_progress` → `completed` [system-prompts/tool-description-taskupdate.md:46](). Agents use `TaskUpdate` to transition these states and `TaskList` to discover available work.

| Tool | Role | Key Fields |
| :--- | :--- | :--- |
| `TaskCreate` | Initialization | `subject`, `description`, `activeForm` |
| `TaskUpdate` | State Management | `status`, `owner`, `addBlocks`, `addBlockedBy` |
| `TaskList` | Discovery | `status: 'pending'`, `blockedBy: []` |

### Dependency Management
The system supports complex workflows through `addBlocks` and `addBlockedBy` fields [system-prompts/tool-description-taskupdate.md:41-42](). This ensures that foundational research (e.g., "Search codebase") is completed before implementation begins [system-prompts/tool-description-tasklist.md:18-27]().

For details, see [Task Management System](#4.2).

**Sources:** [system-prompts/tool-description-taskcreate.md:35-42](), [system-prompts/tool-description-taskupdate.md:6-48](), [system-prompts/tool-description-tasklist.md:10-30]()

---

## Multi-Agent Communication
Communication in the swarm is explicit. Agents do not "hear" each other's internal thoughts; they must use the `SendMessage` tool to interact [system-prompts/system-prompt-teammate-communication.md:9-12]().

```mermaid
graph LR
    subgraph "Agent A (analyzer)"
        A_Internal["Internal Reasoning"]
        A_Tool["SendMessage Tool"]
    end

    subgraph "Agent B (team-lead)"
        B_Input["<task-notification> XML"]
        B_Internal["Internal Reasoning"]
    end

    A_Internal --> A_Tool
    A_Tool -- "target_agent_id: 'team-lead'" --> B_Input
    B_Input --> B_Internal
```

### Communication Patterns
-   **Direct Messaging**: Using a specific teammate's name in the `to` field [system-prompts/system-reminder-team-coordination.md:24-32]().
-   **Cross-Session Peers**: Claude instances from other sessions appear as peers with names like `name [ref]`. These are treated as inputs, not subordinate workers [system-prompts/system-prompt-coordinator-mode-orchestration.md:33]().
-   **Idle-Wake Pattern**: Agents go idle after completing a task turn and wake up when they receive a `SendMessage` or a new task assignment [system-prompts/system-prompt-coordinator-mode-orchestration.md:41]().
-   **Task Notifications**: Results from workers arrive to the coordinator as `user-role` messages wrapped in `<task-notification>` XML tags, containing `status`, `summary`, and `result` [system-prompts/system-prompt-coordinator-mode-orchestration.md:45-60]().

For details, see [Multi-Agent Communication](#4.3).

**Sources:** [system-prompts/system-reminder-team-coordination.md:20-32](), [system-prompts/system-prompt-teammate-communication.md:7-14](), [system-prompts/system-prompt-coordinator-mode-orchestration.md:27-61]()

---

