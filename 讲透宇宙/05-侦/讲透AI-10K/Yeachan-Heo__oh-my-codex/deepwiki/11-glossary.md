<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents.html](docs/agents.html)
- [docs/getting-started.html](docs/getting-started.html)
- [docs/index.html](docs/index.html)
- [omx-capabilities.lock.json](omx-capabilities.lock.json)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [skills/team/SKILL.md](skills/team/SKILL.md)
- [skills/worker/SKILL.md](skills/worker/SKILL.md)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/team/__tests__/worker-bootstrap.test.ts](src/team/__tests__/worker-bootstrap.test.ts)
- [src/team/worker-bootstrap.ts](src/team/worker-bootstrap.ts)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the **oh-my-codex (OMX)** codebase. It serves as a reference for onboarding engineers to understand internal nomenclature, data models, and implementation details.

## Core Concepts

### AGENTS.md
The top-level operating contract for an OMX-managed workspace [templates/AGENTS.md:8-11](). It defines the authority model, delegation rules, and operating principles that govern all agent behavior. It uses XML-like tags to structure guidance for the LLM, including sections for `<operating_principles>` and `<delegation_rules>` [templates/AGENTS.md:22-47](). During setup, OMX ensures user-authored guidance in this file is managed safely.
- **Sources:** [templates/AGENTS.md:1-47]()

### Team Mode
A multi-agent execution environment where a leader agent coordinates multiple worker agents across parallel `tmux` panes [skills/team/SKILL.md:3-10](). Team mode uses a file-based state system to track tasks, claims, and worker heartbeats [skills/team/SKILL.md:25-26](). It supports isolation through git worktrees to prevent workspace contamination and coordinate parallel progress.
- **Sources:** [skills/team/SKILL.md:1-35]()

### MCP (Model Context Protocol)
A standardized protocol used by OMX to provide tools and resources to agents. OMX implements several MCP servers, including the State Server for managing workflow persistence and the Team Server for programmatic worker spawning and status monitoring. Servers are managed via a bootstrap system that handles lifecycle and process cleanup.
- **Sources:** [docs/index.html:68-68]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Auto-Nudge** | A background mechanism that detects when an agent is stalling and injects commands to proceed. | [src/team/__tests__/worker-bootstrap.test.ts:1-30]() |
| **Claim** | An exclusive lock on a `TeamTask` acquired by a worker to prevent concurrent execution. | [src/team/worker-bootstrap.ts:86-90]() |
| **Dispatch** | Routing a message or instruction to a specific worker's inbox or mailbox via `tmux`. | [src/team/worker-bootstrap.ts:75-84]() |
| **HUD (Heads-Up Display)** | A dedicated `tmux` pane showing real-time status of the team, managed by `omx hud`. | [docs/index.html:75-77]() |
| **Madmax** | A launch flag (`--madmax`) that maps to Codex CLI approval bypass for high-velocity execution. | [README.md:77-78]() |
| **Ralph** | A persistence-first workflow mode (`omx ralph`) that ensures task completion through iteration. | [docs/getting-started.html:55-58]() |
| **Ralplan** | A planning-first gate that redirects underspecified prompts to a consensus planning phase. | [templates/AGENTS.md:59-61]() |
| **Sparkshell** | A native utility (`omx sparkshell`) used to summarize large outputs for agent consumption. | [omx-capabilities.lock.json:141-142]() |
| **Ultragoal** | A mode (`$ultragoal`) that turns launches into durable Codex goals with validation ledgers. | [skills/team/SKILL.md:37-43]() |
| **Worktree Mode** | A team strategy where workers operate in isolated git worktrees to prevent workspace pollution. | [src/team/worker-bootstrap.ts:136-147]() |

**Sources:** [README.md:70-78](), [templates/AGENTS.md:56-68](), [src/team/worker-bootstrap.ts:51-117]()

---

## System Architecture Diagrams

### From Natural Language to Code Entities (Team Execution Launch)
This diagram illustrates how high-level team natural language requests map to specific functions and state initialization routines in the TypeScript layer.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""$team implement auth workflow"""]
        B[""omx team 3:executor 'task'"""]
    end

    subgraph "CodeEntitySpace"
        C["teamCommand()"]
        D["writeTeamWorkerInstructionsFile()"]
        E["generateWorkerRootAgentsContent()"]
        F["writeWorkerWorktreeRootAgentsFile()"]
    end

    subgraph "PersistenceSpace"
        G[".omx/state/team/config.json"]
        H[".omx/state/team/manifest.v2.json"]
        I[".omx/state/team/tasks/task-1.json"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** [skills/team/SKILL.md:14-26](), [src/team/worker-bootstrap.ts:51-157]()

### From Natural Language to Code Entities (Worker Claim and Task Lifecycle)
This diagram shows how worker instructions and natural language signals translate into claim-safe API calls and task transitions within the worker runtime.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A[""worker reads inbox"""]
        B[""worker claims task"""]
    end

    subgraph "CodeEntitySpace"
        C["generateWorkerRootAgentsContent()"]
        D["buildWorkerRootAgentsContent()"]
        E["omx team api claim-task"]
        F["omx team api transition-task-status"]
    end

    subgraph "PersistenceSpace"
        G["workers/worker-1/inbox.md"]
        H["tasks/task-<id>.json"]
        I["workers/worker-1/status.json"]
    end

    A --> C
    C --> D
    D --> G
    B --> E
    E --> H
    H --> F
    F --> I
```
**Sources:** [src/team/worker-bootstrap.ts:51-117](), [skills/worker/SKILL.md:19-44]()

---

## State & Data Objects

### TeamTask
The atomic unit of work in Team Mode.
- **Implementation:** Managed via task JSON files in the team state root [src/team/worker-bootstrap.ts:25-26]().
- **Key Fields:** Tracked via `task_id`, `status` (e.g., `pending`, `in_progress`, `completed`, `failed`), `claim_token`, and result evidence [src/team/worker-bootstrap.ts:86-90]().
- **Sources:** [src/team/worker-bootstrap.ts:25-36]()

### TeamConfig
The metadata and configuration schema for an active multi-agent session.
- **Implementation:** Stored in team configuration files and resolved through environment variables like `OMX_TEAM_STATE_ROOT` [src/team/worker-bootstrap.ts:17-18]().
- **Key Fields:** Contains worker mappings, team name, leader current working directory (`leaderCwd`), and worktree root paths [src/team/worker-bootstrap.ts:58-70]().
- **Sources:** [src/team/worker-bootstrap.ts:51-70]()

### TeamPhase
The operational state of the team orchestrator and workers.
- **Values:** Governed by lifecycle states such as initialization, ACK, task claiming, execution loop, verification, and shutdown [skills/worker/SKILL.md:21-43]().
- **Sources:** [skills/worker/SKILL.md:19-47]()

---

## Native Components

| Component | Description | Source |
|:---|:---|:---|
| `omx-explore-harness` | A Rust-based harness for high-speed codebase exploration and sandboxed shell execution. | [omx-capabilities.lock.json:53-53]() |
| `omx-sparkshell` | A native utility for summarizing terminal output and executing shell commands. | [omx-capabilities.lock.json:141-142]() |
| `omx-runtime-core` | Core primitives for authority management and team orchestration. | [README.md:1-10]() |

**Sources:** [README.md:1-42](), [omx-capabilities.lock.json:50-145]()