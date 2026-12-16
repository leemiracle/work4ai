<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [cmd/server/main.go](cmd/server/main.go)
- [configs/config.yaml](configs/config.yaml)
- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel.go](internal/channel/websocket/channel.go)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/prompt/helpers.go](internal/engine/prompt/helpers.go)
- [internal/engine/prompt/output.go](internal/engine/prompt/output.go)
- [internal/engine/prompt/registry.go](internal/engine/prompt/registry.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/skill/loader.go](internal/skill/loader.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the `harnessclaw-engine` codebase.

## Core Architectural Tiers

The engine employs a three-tier agent architecture to separate concerns, manage prompt budgets, and enforce security boundaries [CHANGELOG.md:47-48]().

| Term | Tier | Description | Code Entities |
| :--- | :--- | :--- | :--- |
| **Emma** | L1 | The user-facing primary agent. Responsible for high-level reasoning, clarification, and delegation. [CHANGELOG.md:47-47]() | `L1Engine`, `MainAgentProfile` |
| **Specialist** | L2 | Domain-specific coordinators or orchestrators. They manage complex multi-step plans using ReAct or Plan modes. [CHANGELOG.md:9-12]() | `SpecialistsTool`, `OrchestrateTool`, `PlanCoordinator` |
| **Worker** | L3 | Leaf-node executors (e.g., `developer`, `researcher`). They operate in a strict ReAct loop with functional identities and specific output contracts. [CHANGELOG.md:48-50]() | `TierSubAgent`, `runSubAgentDriver` |

### System Architecture Flow
This diagram bridges the system names to the internal code packages and entities.

```mermaid
graph TD
    subgraph "ChannelSpace" [Channel Space (Natural Language / Wire)]
        A["WebSocket/Feishu"] -- "user.message" --> B["internal/router"]
    end

    subgraph "CodeEntitySpace" [Code Entity Space]
        B -- "MiddlewareChain" --> C["internal/engine.QueryEngine"]
        C -- "5-PhaseLoop" --> D["internal/provider.Provider"]
        C -- "ToolInvocation" --> E["internal/tool.Registry"]
        
        subgraph "AgentTiers" [Agent Tiers]
            L1["Emma_L1"] -- "SpawnSync" --> L2["Specialist_L2"]
            L2 -- "Orchestrate" --> L3["Worker_L3"]
        end
        
        C -.-> L1
    end

    subgraph "Persistence" [Persistence]
        F[("SQLite:artifacts.db")]
        G[("SQLite:sessions.db")]
    end

    E --> F
    C --> G
```
Sources: [README.md:9-32](), [cmd/server/main.go:122-155](), [internal/engine/subagent.go:49-51]()

---

## Engine & Execution Terms

### 5-Phase Query Loop
The lifecycle of a single request-response turn within the `QueryEngine`.
1.  **Preprocess**: Context compaction and prompt assembly.
2.  **LLM Call**: Streaming interaction with the provider via Bifrost.
3.  **Error Recovery**: Handling timeouts or model failures with exponential backoff.
4.  **Tool Execution**: Running requested tools (parallel or serial).
5.  **Continuation**: Deciding if the loop needs another turn based on tool results or `max_turns`.
Sources: [README.md:38-38](), [internal/config/config.go:116-120]()

### Context Compaction
The process of summarizing long conversation histories using an LLM to stay within token limits. It is triggered by the `auto_compact_threshold` (default 0.8) [README.md:146-146]().
*   **Code Pointer**: `internal/engine/compact` [cmd/server/main.go:40-40]()

### Nudge / Reject Cap
Safety limits in the L3 `runSubAgentDriver` to prevent infinite loops or repetitive failures.
*   **Nudge Cap**: Max 3 attempts to push an agent to provide a valid tool call if it outputs plain text when a tool is expected [CHANGELOG.md:49-49]().
*   **Reject Cap**: Max 3 attempts to recover from invalid tool inputs before failing the task [CHANGELOG.md:49-49]().

### Coordinator Mode
A per-turn setting that selects between `react` (fast, iterative) and `plan` (structured DAG execution) for L2 Specialists [CHANGELOG.md:9-12]().
*   **Plan Mode**: Emits `plan.proposed` for user review and blocks until `plan.response` is received [CHANGELOG.md:10-10]().

---

## Artifact System Terms

The Artifact system implements a "pass-by-reference" model to prevent context bloat by storing large outputs in SQLite instead of the LLM prompt [CHANGELOG.md:54-55]().

### ArtifactRef
A wire-protocol shape representing metadata about a stored object.
*   **Fields**: `artifact_id`, `name`, `type`, `mime_type`, `size_bytes`, `preview_text`, `uri`, `role` [docs/protocols/websocket.md:8-8]().
*   **Hallucination Defense**: The `ArtifactRead` tool detects UUID-shaped fabrications and instructs the LLM to escalate rather than retry [CHANGELOG.md:72-73]().

### SubmitTaskResult
A tool used by L3 agents to signal task completion. It enforces a "Task Contract" by validating that required artifacts were produced according to the `ExpectedOutputs` schema [CHANGELOG.md:51-51]().
*   **Validation**: Server-side checks for lineage, temporal windows, and `OutputSchema` [CHANGELOG.md:51-51]().
*   **Code Pointer**: `internal/tool/submittool` [cmd/server/main.go:59-59]()

---

## Tool & Skill Terms

### Skill
A "prompt command" defined in `SKILL.md` files using YAML frontmatter. Skills are discovered in directories and transformed into tools [internal/skill/loader.go:155-190]().
*   **Variable Substitution**: Supports `${CLAUDE_SKILL_DIR}` and `${CLAUDE_SESSION_ID}` injection [internal/skill/loader.go:215-225]().

### Permission Modes
The `6-Step Permission Pipeline` determines if a tool can execute based on the session's current mode.
*   **Modes**: `default`, `plan`, `bypass`, `acceptEdits`, `dontAsk` [internal/config/config.go:28-32]().
*   **InheritedChecker**: Logic that allows sub-agents to inherit permissions from their parent session [cmd/server/main.go:45-45]().

### Tool Execution Logic
The following diagram maps the flow from an LLM's `tool_use` request to the actual Go code execution.

```mermaid
sequenceDiagram
    participant LLM as "BifrostProvider"
    participant QE as "QueryEngine"
    participant TP as "ToolPool"
    participant TE as "ToolExecutor"
    participant T as "ConcreteTool(Bash/FileRead)"

    LLM->>QE: StreamEventToolUse
    QE->>TP: GetTool(name)
    QE->>TE: executeSingle(ctx, tool, input)
    TE->>QE: EngineEventAgentIntent
    TE->>T: Execute(ctx, input)
    T-->>TE: ToolResult
    TE-->>QE: EngineEventToolEnd
```
Sources: [pkg/types/event.go:29-49](), [internal/engine/subagent.go:158-164](), [internal/config/config.go:167-173]()

---

## Communication & Observability

### Emit System
A structured lifecycle event protocol (v1.11+) used to track the execution tree. Events carry `envelope`, `display`, and `metrics` metadata [CHANGELOG.md:11-11]().
*   **Trace**: A single user-request round [pkg/types/event.go:82-84]().
*   **Plan/Step**: Lifecycle events for orchestration (`plan.created`, `step.dispatched`, etc.) [pkg/types/event.go:89-107]().

### Agent Intent
A mandatory field in tool schemas (`intent`) that forces the model to describe what it is doing *before* the tool runs, providing real-time progress sentences to the user [docs/protocols/websocket.md:9-9]().
*   **Event**: `EngineEventAgentIntent` [pkg/types/event.go:49-49]().

### Render Hint
A metadata field in `ToolResult` that tells the UI how to display output (e.g., `artifact`, `artifact_view`, `task_submission`) [docs/protocols/websocket.md:8-8]().
Sources: [docs/protocols/websocket.md:12-12](), [pkg/types/event.go:116-129]()