<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 5 Sub-Agents, RLM & Skills · fetched 2026-11-19 -->

# Sub-Agents, RLM & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [docs/MODES.md](docs/MODES.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)

</details>



CodeWhale provides three primary mechanisms for extending its capabilities and delegating complex tasks: **Sub-Agents** for parallel background orchestration, **RLM (Recursive Language Model)** for processing massive context via Python-managed sessions, and **Skills** for modular, instruction-based plugin extension.

## Sub-Agent Orchestration

Sub-agents are persistent background instances of the agent loop. A parent agent can delegate focused tasks to a sub-agent, receiving an `agent_id` immediately while the parent continues its own work [docs/SUBAGENTS.md:3-6](). Sub-agents run with a filtered toolset and inherit the workspace configuration from the main session [crates/tui/src/tools/subagent/mod.rs:4-6]().

### Role Taxonomy
The system uses a taxonomy of roles to define how a sub-agent approaches a task. These roles define the system-prompt posture [docs/SUBAGENTS.md:36-38]() and include:
*   **`general`**: Flexible, general-purpose tasks [docs/SUBAGENTS.md:55]().
*   **`explore`**: Read-only reconnaissance to map codebases [docs/SUBAGENTS.md:56]().
*   **`plan`**: Analysis and strategy production without execution [docs/SUBAGENTS.md:57]().
*   **`review`**: Read-and-grade existing changes [docs/SUBAGENTS.md:58]().
*   **`implementer`**: Tightly scoped code changes and rewrites [docs/SUBAGENTS.md:59]().
*   **`verifier`**: Focused on running tests and reporting outcomes [docs/SUBAGENTS.md:60]().
*   **`custom`**: Explicitly constrained tool allowlist [docs/SUBAGENTS.md:61]().

### Key Orchestration Surface
The primary model-facing surface is the single `agent` tool [crates/tui/src/tools/subagent/mod.rs:7-9]().
*   **Context Forking**: Supports `fork_context: true` to preserve DeepSeek prefix-cache reuse while giving the child the parent's current request prefix [docs/SUBAGENTS.md:69-77]().
*   **Mailbox**: Sub-agents communicate events (progress, completion, token usage) via a `Mailbox` event stream [crates/tui/src/tools/subagent/mailbox.rs:30-75]().
*   **Durable State**: The `SubAgentManager` maintains state across restarts using `subagents.v1.json` [crates/tui/src/tools/subagent/mod.rs:134-135]().
*   **Worktree Isolation**: Supports `worktree: true` to launch children in isolated git checkouts under `.codewhale-worktrees/` [docs/SUBAGENTS.md:91-97]().
*   **Concurrency**: Managed via `MAX_SUBAGENTS` [crates/tui/src/tools/subagent/mod.rs:28-28]() and launch slots [crates/tui/src/tools/subagent/mod.rs:138-138]().

For details, see [Sub-Agent Orchestration](#5.1).

**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-135](), [docs/SUBAGENTS.md:1-140](), [crates/tui/src/tools/subagent/mailbox.rs:1-75]()

---

## RLM (Recursive Language Model) Sessions

RLM sessions provide a persistent Python REPL environment designed to handle inputs that exceed the standard context window (e.g., massive document corpora or RAG-heavy tasks) [docs/TOOL_SURFACE.md:30](). Instead of loading the entire text into the prompt, RLM keeps the data as symbolic state in a Python environment.

### Operational Flow
1.  **`rlm_open`**: Loads a large file, URL, or string into a named Python context [docs/MODES.md:58]().
2.  **`rlm_eval`**: Executes Python code to perform deterministic analysis or semantic sub-queries [docs/MODES.md:58]().
3.  **`handle_read`**: Projects specific slices of data from a `VarHandle` (symbolic reference) back into the main transcript [docs/TOOL_SURFACE.md:30](), [crates/tui/src/tools/subagent/mod.rs:36-36]().
4.  **`rlm_configure`**: Adjusts runtime feedback for the RLM session [docs/MODES.md:58]().
5.  **`rlm_close`**: Releases the session resources [docs/MODES.md:58]().

The RLM bridge manages the turn loop between the LLM and the persistent Python process, supporting bounded projections to avoid context overflow.

For details, see [RLM (Recursive Language Model) Sessions](#5.2).

**Sources:** [docs/TOOL_SURFACE.md:30-31](), [crates/tui/src/tools/subagent/mod.rs:36-36](), [docs/MODES.md:54-58]()

---

## Skills System

Skills are modular plugins defined by `SKILL.md` files. They allow users to install curated sets of instructions and tool-use patterns without modifying the core codebase [crates/tui/src/skills/mod.rs:1-4]().

### Skill Discovery & Registry
*   **`SkillRegistry`**: Discovers skills recursively in directories like `~/.codewhale/skills` or `<workspace>/.agents/skills` [crates/tui/src/skills/mod.rs:31-42]().
*   **`SKILL.md`**: A markdown file containing frontmatter (name, description) and the instruction body [crates/tui/src/skills/mod.rs:69-85]().
*   **`load_skill`**: A dedicated tool to fetch a skill's body and its companion files into the context [crates/tui/src/tools/skill.rs:1-25]().
*   **Built-in Skills**: Includes system skills like `skill-creator`, `plugin-creator`, and `mcp-builder` [crates/tui/src/skills/mod.rs:15-15]().

### Management Commands
*   **/skill <name>**: Invokes a specific skill using the command dispatch pipeline.
*   **Localization**: Skills support `description_<tag>` frontmatter for locale-specific descriptions (e.g., `description_zh`) [crates/tui/src/skills/mod.rs:72-78]().

For details, see [Skills System](#5.3).

**Sources:** [crates/tui/src/skills/mod.rs:1-120](), [crates/tui/src/tools/skill.rs:1-100]()

---

## Agent Fleet & WhaleFlow

The **Agent Fleet** is a local-first control plane for durable multi-worker runs. It uses a `fleet.jsonl` ledger to track worker lifecycle states (queued, running, completed, failed) [docs/SUBAGENTS.md:8-13]().

*   **Fleet Commands**: Managed via `codewhale fleet` CLI commands.
*   **WhaleFlow**: A Starlark-based workflow orchestration layer that sits above Fleet, allowing for programmable, multi-agent pipelines [docs/MODES.md:7-9]().
*   **Worker Records**: The `SubAgentManager` tracks `AgentWorkerRecord` entries which include usage metrics, event history, and recommended actions [crates/tui/src/tools/subagent/tests.rs:99-128]().
*   **Cost Tracking**: Background usage is reported via a process-wide cost-accrual side-channel [crates/tui/src/cost_status.rs:1-21]().

For details, see [Agent Fleet & WhaleFlow](#5.4).

**Sources:** [docs/SUBAGENTS.md:8-22](), [crates/tui/src/tools/subagent/tests.rs:68-155](), [docs/MODES.md:7-20](), [crates/tui/src/cost_status.rs:1-40]()

---

## Architecture: Delegation & Extension

The following diagram illustrates how the `Engine` delegates work to Sub-Agents and background tasks, and how the UI reflects these states.

### System Delegation Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message / Turn"]
    end

    subgraph "Code Entity Space (codewhale-tui)"
        Engine["Engine Loop (handle_deepseek_turn)"]
        SubAgentManager["SubAgentManager (crates/tui/src/tools/subagent/mod.rs)"]
        AgentWorkerRecord["AgentWorkerRecord (struct)"]
        SubAgentStateFile["SUBAGENT_STATE_FILE (subagents.v1.json)"]
        Mailbox["Mailbox (crates/tui/src/tools/subagent/mailbox.rs)"]
    end

    UserMsg --> Engine
    
    Engine -- "Tool Call: agent" --> SubAgentManager
    SubAgentManager -- "Spawns" --> SubAgentRuntime["SubAgentRuntime (Child)"]
    SubAgentManager -- "Persists" --> SubAgentStateFile
    SubAgentRuntime -- "Publishes" --> Mailbox
    
    SubAgentManager -- "Tracks" --> AgentWorkerRecord
    AgentWorkerRecord -- "Status" --> AgentStatus["AgentWorkerStatus (Queued/Running/etc)"]
```
**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-135](), [crates/tui/src/tools/subagent/tests.rs:99-110](), [crates/tui/src/tools/subagent/mailbox.rs:30-62]()

### Tool Surface Mapping
```mermaid
graph LR
    subgraph "Sub-Agent Tools (crates/tui/src/tools/subagent/mod.rs)"
        T1["agent (open/eval/close)"]
    end

    subgraph "RLM & Handle Tools (docs/TOOL_SURFACE.md)"
        R1["rlm_open"]
        R2["handle_read (projections)"]
        R3["retrieve_tool_result"]
    end

    subgraph "Durable Task Interface (docs/TOOL_SURFACE.md)"
        F1["task_shell_start"]
        F2["task_shell_wait"]
        F3["checklist_write"]
    end

    subgraph "Skill Interface (crates/tui/src/tools/skill.rs)"
        S1["load_skill"]
    end

    T1 --> SubAgentManager["SubAgentManager"]
    R2 --> VarHandle["VarHandle (symbolic ref)"]
    F1 --> FleetLedger["fleet.jsonl (Durable Primitive)"]
    S1 --> SkillRegistry["SkillRegistry (crates/tui/src/skills/mod.rs)"]
```
**Sources:** [crates/tui/src/tools/subagent/mod.rs:7-9](), [docs/TOOL_SURFACE.md:29-30](), [docs/SUBAGENTS.md:8-13](), [docs/TOOL_SURFACE.md:56-57](), [crates/tui/src/tools/skill.rs:40-45]()

---

