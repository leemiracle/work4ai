<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 5 Agent Internals · fetched 2026-11-16 -->

# Agent Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/loop/ironclaw_agent_loop/src/executor.rs](crates/loop/ironclaw_agent_loop/src/executor.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/assistant_reply.rs](crates/loop/ironclaw_agent_loop/src/executor/assistant_reply.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/canonical.rs](crates/loop/ironclaw_agent_loop/src/executor/canonical.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/capabilities.rs](crates/loop/ironclaw_agent_loop/src/executor/capabilities.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/tests.rs](crates/loop/ironclaw_agent_loop/src/executor/tests.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/tests/failure_matrix.rs](crates/loop/ironclaw_agent_loop/src/executor/tests/failure_matrix.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/tests/support.rs](crates/loop/ironclaw_agent_loop/src/executor/tests/support.rs)
- [crates/loop/ironclaw_agent_loop/src/executor/turn_stop.rs](crates/loop/ironclaw_agent_loop/src/executor/turn_stop.rs)
- [crates/loop/ironclaw_agent_loop/src/families/mod.rs](crates/loop/ironclaw_agent_loop/src/families/mod.rs)
- [crates/loop/ironclaw_agent_loop/src/families/subagent.rs](crates/loop/ironclaw_agent_loop/src/families/subagent.rs)
- [crates/loop/ironclaw_agent_loop/src/state.rs](crates/loop/ironclaw_agent_loop/src/state.rs)
- [crates/loop/ironclaw_agent_loop/src/state/slots.rs](crates/loop/ironclaw_agent_loop/src/state/slots.rs)
- [crates/loop/ironclaw_agent_loop/src/strategies/mod.rs](crates/loop/ironclaw_agent_loop/src/strategies/mod.rs)
- [crates/loop/ironclaw_agent_loop/src/strategies/stop.rs](crates/loop/ironclaw_agent_loop/src/strategies/stop.rs)
- [crates/loop/ironclaw_agent_loop/src/test_support/mod.rs](crates/loop/ironclaw_agent_loop/src/test_support/mod.rs)
- [crates/loop/ironclaw_turn_runner/src/app_loop_family.rs](crates/loop/ironclaw_turn_runner/src/app_loop_family.rs)
- [docs/internal/plans/2026-09-01-agent-loop-cleanup-followups.md](docs/internal/plans/2026-09-01-agent-loop-cleanup-followups.md)
- [tests/integration/support/doubles/recording_test_capability_port.rs](tests/integration/support/doubles/recording_test_capability_port.rs)
- [tests/integration/terminal_warning.rs](tests/integration/terminal_warning.rs)

</details>



This document covers the core agent execution engine in the IronClaw Reborn architecture. The agent is the core reasoning and orchestration engine that manages user interactions, message processing, tool execution, and autonomous reasoning loops.

**Scope**: This page provides a high-level parent overview of the agent's internal architecture, turn-based execution flow, and reasoning pipelines. For deep technical details, see the following child pages:
- [Agent Loop and Message Processing](#5.1) — Core agent loop: executor pipeline stages, message consumption, submission parsing, hook execution, assistant reply generation.
- [Job Scheduling and Parallel Execution](#5.2) — Process journal as single lifecycle authority (`ironclaw_processes`), state machine, parallel execution, active lock, lease expiry, and `ironclaw_turns` process projection.
- [Worker Execution and Reasoning](#5.3) — Agentic loop implementation: executor pipeline, reasoning, tool selection, strategy system (stop, recovery, compaction, batch), iteration limits.
- [Session and Thread Management](#5.4) — Thread lifecycle: `FilesystemSessionThreadService`, thread scope, transcripts, idempotency records, summaries, checkpoint/resume.
- [Tool Execution Pipeline](#5.5) — Three-phase tool execution: preflight (validation, hooks, approval gates), parallel execution via `CapabilityHost`, post-flight (recording, auth intercepts, obligations).
- [Subagent Spawn System](#5.6) — `builtin.spawn_subagent`: blocking vs background modes, `LoopFamily` taxonomy, flavors, attenuated capability surface, depth limits, await-edge resolution and delivery durability.
- [Progressive Tool Disclosure and Tool Search](#5.7) — `ToolDisclosureCapabilityDecorator`, `CapabilityCatalog`, disclosure modes (Bridged/Compact/Namespaces/Off), bridge meta-tools (`tool_search`/`tool_describe`/`tool_call`), relevance and scale benchmarks.

---

## Core Execution Components

The agent system is built around the `AgentLoopExecutor` trait and the `TurnCoordinator`. The Reborn architecture uses a decoupled "Port and Adapter" pattern to separate reasoning logic from host side-effects.

### Architecture-to-Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentCore["Agent Reasoning Core"]
        JobManager["Job & Turn Scheduler"]
        CapabilityDispatcher["Tool & Capability Dispatcher"]
    end

    subgraph "Code Entity Space"
        Executor["AgentLoopExecutor [crates/loop/ironclaw_agent_loop/src/executor.rs:90-107]()"]
        Pipeline["DefaultExecutorPipeline [crates/loop/ironclaw_agent_loop/src/executor/pipeline.rs]()"]
        Planner["LoopFamily [crates/loop/ironclaw_agent_loop/src/family.rs]()"]
        State["LoopExecutionState [crates/loop/ironclaw_agent_loop/src/state.rs:55-66]()"]
        Coordinator["TurnCoordinator [crates/kernel/ironclaw_turns/src/lib.rs]()"]
        Store["ProcessJournalStore [crates/kernel/ironclaw_processes/src/lib.rs]()"]
        CapHost["CapabilityHost [crates/kernel/ironclaw_capabilities/src/lib.rs]()"]
    end

    AgentCore --> Executor
    AgentCore --> Pipeline
    AgentCore --> Planner
    AgentCore --> State
    JobManager --> Coordinator
    JobManager --> Store
    CapabilityDispatcher --> CapHost
```
**Sources**: [crates/loop/ironclaw_agent_loop/src/executor.rs:90-107](), [crates/loop/ironclaw_agent_loop/src/state.rs:55-66](), [crates/kernel/ironclaw_turns/src/lib.rs](), [crates/kernel/ironclaw_processes/src/lib.rs]()

| Component | Role / Code Symbol |
|-----------|--------------------|
| `AgentLoopExecutor` | Trait defining the core reasoning loop execution contract [crates/loop/ironclaw_agent_loop/src/executor.rs:90-107](). |
| `TurnCoordinator` | Manages turn submission, queuing, and lifecycle transitions in the kernel [crates/kernel/ironclaw_turns/src/lib.rs](). |
| `LoopExecutionState` | Durable, serializable state tracking iterations, messages, and pending tool calls [crates/loop/ironclaw_agent_loop/src/state.rs:55-66](). |
| `LoopFamily` | Defines strategy composition and configuration profiles for agent execution [crates/loop/ironclaw_agent_loop/src/families/mod.rs:59-65](). |

---

## Turn Lifecycle and Job Scheduling

IronClaw processes work in transactional "Turns". A turn represents a single user intent or autonomous goal. Each turn can have multiple runs if interrupted by authorization gates, approval workflows, or recoverable failures.

### Turn State Machine Flow

```mermaid
stateDiagram-v2
    [*] --> Queued : "submit_turn"
    Queued --> Running : "claim_next_processes (Lease Issued)"
    Running --> Blocked : "Block (Gate Encountered)"
    Blocked --> Running : "resume_turn"
    Running --> Completed : "LoopExit::Completed"
    Running --> Failed : "LoopExit::Failed"
    Running --> RecoveryRequired : "lease_expired / Protocol Violation"
    
    RecoveryRequired --> Running : "recover_expired_leases"
    Failed --> [*]
    Completed --> [*]
```
**Sources**: [crates/loop/ironclaw_agent_loop/src/executor/turn_stop.rs](), [crates/loop/ironclaw_agent_loop/src/executor/canonical.rs]()

- **Active Lock**: Only one run can be `Running` per thread at a time, preventing concurrency conflicts across shared resources.
- **Lease Expiry**: If a worker crashes or hangs, the lease expires, allowing the background reaper to move the run to `RecoveryRequired`.

For complete details on job scheduling, state machines, and parallel execution, see [Job Scheduling and Parallel Execution](#5.2).

---

## Reasoning Loop and Worker Execution

The agentic execution loop is driven by the executor pipeline, orchestrating model interactions, input collection, prompt compilation, and tool calls. 

### Pipeline Execution Flow

```mermaid
graph LR
    Input["InputStage"] --> Prompt["PromptStage"]
    Prompt --> Model["ModelStage"]
    Model --> Capability["CapabilityStage"]
    Capability --> Stop["StopStage"]
    Stop -->|"Continue"| Input
    Stop -->|"Exit"| Terminal["LoopExit"]
```
**Sources**: [crates/loop/ironclaw_agent_loop/src/executor/canonical.rs:16-164]()

For details on pipeline stages, submission parsing, hook execution, strategy systems (stop, recovery, compaction, batch), and iteration limits, see:
- [Agent Loop and Message Processing](#5.1)
- [Worker Execution and Reasoning](#5.3)

---

## Session, Thread Management, and Persistence

Sessions and threads maintain historical continuity across agent runs. Transcripts, idempotency tokens, and compaction markers are durably persisted to ensure crash recovery and session resumption.

For details on thread scopes, transcript storage, idempotency records, checkpoints, and resume mechanisms, see [Session and Thread Management](#5.4).

---

## Tool Execution and Progressive Disclosure

Tool execution follows a strict pipeline: preflight validation, parallel execution via capability hosts, and post-flight recording and obligation handling. Additionally, large tool catalogs are managed using progressive disclosure strategies.

For details on capability dispatch, pre/post-flight hooks, subagents, and tool search, see:
- [Tool Execution Pipeline](#5.5)
- [Subagent Spawn System](#5.6)
- [Progressive Tool Disclosure and Tool Search](#5.7)

---

