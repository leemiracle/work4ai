<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/windows-runtime-triage.yml](.github/workflows/windows-runtime-triage.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/pa-cli/tests/installer_platform_map.rs](crates/pa-cli/tests/installer_platform_map.rs)
- [crates/pa-cli/tests/release_workflow.rs](crates/pa-cli/tests/release_workflow.rs)
- [crates/pa-core/Cargo.toml](crates/pa-core/Cargo.toml)
- [crates/pa-daemon/Cargo.toml](crates/pa-daemon/Cargo.toml)
- [crates/pa-daemon/src/rlm_children.rs](crates/pa-daemon/src/rlm_children.rs)
- [crates/pa-daemon/src/rlm_children/host.rs](crates/pa-daemon/src/rlm_children/host.rs)
- [crates/pa-daemon/src/rlm_children/lifecycle.rs](crates/pa-daemon/src/rlm_children/lifecycle.rs)
- [crates/pa-daemon/src/rlm_children/registry.rs](crates/pa-daemon/src/rlm_children/registry.rs)
- [crates/pa-daemon/src/rlm_children/usage_emit_tests.rs](crates/pa-daemon/src/rlm_children/usage_emit_tests.rs)
- [crates/pa-daemon/src/rlm_children/watch_tests.rs](crates/pa-daemon/src/rlm_children/watch_tests.rs)
- [crates/pa-tui/Cargo.toml](crates/pa-tui/Cargo.toml)
- [install.ps1](install.ps1)
- [scripts/release/fold_changelog.py](scripts/release/fold_changelog.py)
- [scripts/release/test_windows_channel_fallback.ps1](scripts/release/test_windows_channel_fallback.ps1)
- [scripts/release/test_windows_install.ps1](scripts/release/test_windows_install.ps1)

</details>



## Purpose and Scope

This page defines Prime Agent terms and maps them to code entities where the supplied source excerpts provide a verifiable pointer. It focuses on the daemon-backed worker model, RLM child sessions, durable harness state, and related session concepts. The available excerpts do not include definitions for every subsystem named in the glossary, so some entries identify the term’s role without asserting implementation details that cannot be verified here. [README.md:36-68]()

Sources: [README.md:36-68]()

---

## Daemon Topology and Worker Lifecycle

These terms describe the background execution model and RLM child-session lifecycle. Prime Agent documents daemon-backed sessions as continuing after terminal disconnection and being available for later reattachment. [README.md:59-67]()

### Supervisor

The **supervisor** is the daemon-side coordination surface used to create and address sessions. In the RLM child-session implementation, `SupervisorChildSessions` implements `RlmSubagentHost`; its host operations use a `SupervisorLink` and daemon commands to create and manage child sessions. [crates/pa-daemon/src/rlm_children.rs:1-5]()

### Worker

A **worker** is the process that runs a session. RLM child sessions run in separate supervised worker processes in the Rust implementation, rather than in-process inside the parent worker. Child creation sends a `DaemonCommand::Create` with resident lifecycle metadata through the supervisor. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-86]()

### Resident worker

A **resident worker** is a worker associated with a resident session lifecycle. RLM child creation sets `lifecycle: Some(DaemonSessionLifecycle::Resident)` when issuing the create command. The available excerpts do not define the full worker registry or residency state machine. [crates/pa-daemon/src/rlm_children/lifecycle.rs:135-149]()

### Passivation

**Passivation** is the transition that releases a worker while retaining a durable way to address its session. The RLM child code explicitly distinguishes a spawn-time live session ID, which stops resolving after worker passivation, from a durable selector based on the persisted session ID or RLM child ID. The supplied excerpts do not show the passivation implementation itself. [crates/pa-daemon/src/rlm_children.rs:125-131]()

### Adoption

**Adoption** refers to a supervisor recovering or taking responsibility for existing worker/session state. The supplied source excerpts do not include the adoption implementation, so they do not establish its exact startup procedure or recovery rules.

### Lease

A **lease** is a coordination term for time-bounded ownership or liveness. The supplied source excerpts do not include a lease type or implementation, so no code-level behavior is asserted here.

### Descriptor

A **descriptor** is a term for a persisted record describing a worker or session. The supplied excerpts do not include a descriptor definition or persistence path, so this page does not specify its fields or lifecycle.

### Code entity map: daemon child-session creation

This diagram connects the RLM child-session flow described in the implementation to its code entities. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/host.rs:80-153]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

```mermaid
flowchart LR
    "rlm.spawn" --> "RlmSubagentHost"
    "RlmSubagentHost" --> "SupervisorChildSessions::spawn"
    "SupervisorChildSessions::spawn" --> "create_child"
    "create_child" --> "DaemonCommand::Create"
    "DaemonCommand::Create" --> "DaemonSessionLifecycle::Resident"
    "DaemonCommand::Create" --> "supervised child worker"
```

Sources: [crates/pa-daemon/src/rlm_children.rs:1-5](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

---

## Turn Execution and Context Management

These terms concern how an agent receives work, manages context, and carries progress across turns. Prime Agent describes automatic compaction and persistent goals as mechanisms for long-running work, but the supplied excerpts do not include the turn queue or compaction implementation. [README.md:59-68]()

### Steering vs. follow-up

**Steering** and **follow-up** are distinct input lanes: steering redirects or interrupts active work, while follow-up input is deferred for later execution. The supplied excerpts do not show the queue types or admission rules, so this glossary does not specify their ordering or turn-boundary behavior.

### Compaction

**Compaction** is context management that summarizes or reduces conversation history to help work continue within model context limits. Prime Agent identifies automatic compaction as a long-running-work capability. The supplied excerpts do not show compaction functions, cut points, or session-window behavior. [README.md:65-68]()

### Semantic edges

**Semantic edges** are recorded relationships between meaningful session events or entities. The RLM child implementation imports `SemanticEdgeIdentity`, `SemanticEdgeLedgerEvent`, and `SemanticEdgeRecorder` in its watcher tests, and uses `ChildCancelledReason` in child lifecycle and registry code. The supplied excerpts establish those code-level names, but not the complete edge schema or recording rules. [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:1-5]()[crates/pa-daemon/src/rlm_children/registry.rs:12-13]()

### Refine (`/refine`)

**Refine** is the harness-improvement workflow that reviews a trajectory and may apply small, evidence-backed updates to supplemental harness state. It does not rewrite the immutable base system prompt, and recorded snapshots support rollback. [README.md:61-64]()

Sources: [README.md:61-68](), [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:1-5](), [crates/pa-daemon/src/rlm_children/registry.rs:12-13]()

---

## Subagents and Protocols (RLM & Harness)

This group covers recursive subagents, durable harness state, and adjacent protocol and session vocabulary.

### RLM (Recursive Language Model)

A **Recursive Language Model (RLM)** treats context as a variable and invokes tools such as subagents programmatically from a persistent REPL. In Prime Agent, `rlm.spawn(...)` creates child agents whose results can be collected programmatically. [README.md:36-39]()[README.md:59-63]()

On the Rust daemon side, `RlmSubagentHost` is the host seam for operations including `spawn`, `create_session`, `list_subagents`, `delete_subagent`, `collect`, and `rename`. `SupervisorChildSessions` implements that trait. [crates/pa-daemon/src/rlm_children.rs:1-5]()[crates/pa-daemon/src/rlm_children/host.rs:1-4]()[crates/pa-daemon/src/rlm_children/host.rs:80-83]()

### Continual Harness

The **Continual Harness** is durable supplemental state: prompts, memories, skill descriptions, and reusable subagent specifications that can be refined through small, evidence-backed updates. That state is local to the session by default. [README.md:36-40]()

### Ledger

In the RLM child-session implementation, a **ledger** records semantic events associated with child activity; the child host comments that its spawn record reads a run tag from runtime metadata. The available excerpts do not show the ledger’s complete event schema or persistence behavior. [crates/pa-daemon/src/rlm_children/host.rs:125-135]()

### Quiescence barrier

A **quiescence barrier** is a coordination condition used to avoid treating child work as fully settled while terminal notices or other owed work remain. `ChildRecord` documents that its `settled` flag is set only after terminal-notice delivery, and that the quiescence predicate waits out that notice window. The supplied excerpt does not include the full predicate. [crates/pa-daemon/src/rlm_children.rs:150-166]()

### ACP

**ACP** is listed in the broader project vocabulary as an agent-client protocol. The supplied source excerpts do not include ACP transport code or wire definitions, so this page does not describe its message flow or implementation.

### MCP

**MCP** is listed in the broader project vocabulary as the Model Context Protocol for external tool and plugin integration. The supplied excerpts do not include MCP manager or transport code, so this page does not assert its implementation details.

### Scoped models

A **scoped model** is a model selection constrained to a particular execution context or policy. For RLM child creation, the host resolves the child model while enforcing the daemon’s `allowedModels` allowlist; a refused model can also be recorded through refusal telemetry. [crates/pa-daemon/src/rlm_children/host.rs:16-52]()

### Heartbeat

A **heartbeat** is a periodic wake-up mechanism associated with background or scheduled work. Prime Agent identifies heartbeats and schedules as capabilities for keeping long-running work moving. The supplied excerpts do not show the heartbeat scheduler implementation. [README.md:65-68]()

### Roster

A **roster** is the view of tracked child agents and their activity. The child-session code maintains `ChildRecord` entries, uses roster-oriented status, and documents roster rows as carrying a compact answer preview. The supplied excerpts do not show the complete roster protocol or all roster consumers. [crates/pa-daemon/src/rlm_children.rs:150-172]()[crates/pa-daemon/src/rlm_children/registry.rs:25-46]()

### Session tree

A **session tree** is the lineage of sessions and branches, including parent-child relationships. For RLM child creation, the child’s runtime metadata can include `parentSessionId` and `parentSessionFile`; its configuration can include `parentSessionPath`. The supplied excerpts do not define general session-tree navigation. [crates/pa-daemon/src/rlm_children/lifecycle.rs:87-123]()

### Code entity map: RLM child admission, tracking, and results

The diagram maps user-facing RLM concepts to the concrete host and child-record entities shown in the supplied excerpts. [README.md:36-39]()[crates/pa-daemon/src/rlm_children.rs:13-22]()[crates/pa-daemon/src/rlm_children/host.rs:80-153]()[crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

```mermaid
flowchart TD
    "prompt-as-a-variable" --> "persistent Python REPL"
    "rlm.spawn" --> "RlmSpawnRequest"
    "RlmSpawnRequest" --> "SupervisorChildSessions::spawn"
    "SupervisorChildSessions::spawn" --> "resolve_child_model_allowlisted"
    "SupervisorChildSessions::spawn" --> "create_child"
    "create_child" --> "DaemonCommand::Create"
    "create_child" --> "runtime_metadata"
    "DaemonCommand::Create" --> "CreatedChild"
    "CreatedChild" --> "ChildRecord"
    "ChildRecord" --> "collect result and roster status"
```

Sources: [README.md:36-39](), [crates/pa-daemon/src/rlm_children.rs:13-22](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:17-45](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157]()

Sources: [README.md:36-68](), [crates/pa-daemon/src/rlm_children.rs:1-22](), [crates/pa-daemon/src/rlm_children.rs:115-172](), [crates/pa-daemon/src/rlm_children/host.rs:16-52](), [crates/pa-daemon/src/rlm_children/host.rs:80-153](), [crates/pa-daemon/src/rlm_children/lifecycle.rs:57-157](), [crates/pa-daemon/src/rlm_children/registry.rs:25-46](), [crates/pa-daemon/src/rlm_children/watch_tests.rs:1-5]()