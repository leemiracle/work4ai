<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/deepseek-harness · page 3 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)

</details>



The Agent System is the core orchestration layer of DeepSeek Harness (`dsh`) `[packages/core/agent/src/types.ts:15-46]()`. It manages the lifecycle, creation, driving, conversation turn progression, and tool execution of autonomous agents within the modular, plugin-driven Cordis framework `[packages/core/agent-loop/src/agent.ts:70-160]()`. This system operates by composing durable session logs, live agent handles, scoped contexts, and event-driven workflows `[docs/architecture.md:74-87]()`.

This page provides a high-level overview of the key components and their relationships in the agent system. As a parent page, it summarizes subsystems and links to child pages for deep technical dives:
- [Agent Loop & Lifecycle](#3.1) — Deep dive into `ReactLoopAgent`: turn/step state machine, inbox management, cancellation, epoch headers, maintenance mode, and publication transactions.
- [Tool Registry & Execution Pipeline](#3.2) — Covers `ToolRuntime`: tool registration, pre/execute/post waterfall, Code Mode (`run_code` + SDK generation), scheduling, and SDK rendering.
- [Session Log & Persistence](#3.3) — Explains the append-only `SessionEvent` log, Surface projection, `deriveMessages()`, forking/lineage, and persistence backends.
- [Subagent Orchestration](#3.4) — How parent agents delegate to child agents: one-shot vs. continuable, in-process vs. out-of-process drivers (ACP, Codex, Claude Code, DSH SDK).
- [LLM Adapters & Streaming](#3.5) — The `LlmRuntime` seam, adapter registration, streaming protocol, retry policies, and token metering.
- [Context Compaction, Spill & Storage](#3.6) — Strategies for long conversations, compaction, spill subsystem, and the domain key-value layer.

---

## Core Components & Entity Mapping

At the heart of the agent system are agents modeled as turn-based state machines `[packages/core/agent-loop/src/agent.ts:18-37]()`. A **Turn** may consist of zero or more **Steps**, where each step typically corresponds to an LLM request and tool-call execution `[packages/core/agent-loop/README.md:11-94]()`. This flow is recorded in the durable session log and projected live for UI, plugins, and orchestrators `[docs/architecture.md:59-64]()`.

Key packages and services orchestrate the agent lifecycle and execution:

| Service / Class | Context Key | Responsibility |
|-----------------|-------------|----------------|
| `AgentRegistry` (`@deepseek-ai/dsh-agent`) `[packages/core/agent/src/types.ts:15-46]()` | `ctx.agents` | Provides live agent handles and registry. Manages creation, resuming, cancellation, and event observability for agents. |
| `AgentLoop` (`@deepseek-ai/dsh-agent-loop`) `[packages/core/agent-loop/README.md:26-38]()` | `ctx.agentLoop` | Implements the default agent driver—the event loop driving turns, steps, and requests. |
| `ReactLoopAgent` (`@deepseek-ai/dsh-agent-loop/src/agent.ts`) `[packages/core/agent-loop/src/agent.ts:98-138]()` | N/A | Concrete `Agent` implementation driving turn/step state machine, inbox management, and interaction with system prompt and runtime context projections. |
| `ReactLoopInbox` | N/A | Manages pending message queues (`next-turn` and `next-step`) for the agent `[packages/core/agent-loop/src/agent.ts:132-132]()`. |
| `Scope` (`@deepseek-ai/dsh-scope`) | Library, no key | Agent-scoped registrations and lifecycles supporting per-agent isolated registrations of tools, prompt sections, and listeners `[docs/architecture.md:64-64]()`. |

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentInstance["Agent Instance"]
        AgentLifecycle["Agent Lifecycle Turn Step"]
        AgentInbox["Agent Inbox pending messages"]
        ExecutionScope["Execution Scope Scoped Registrations"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ReactLoopAgent["ReactLoopAgent"]
        AgentRegistry["AgentRegistry"]
        AgentEventDispatch["AgentEventDispatch"]
        AgentHandle["AgentHandle"]
        ReactLoopInbox["ReactLoopInbox"]
        ScopeInstance["Scope"]
    end

    AgentInstance --- ReactLoopAgent
    AgentInstance --- AgentRegistry
    AgentLifecycle --- AgentEventDispatch
    AgentLifecycle --- AgentHandle
    AgentInbox --- ReactLoopInbox
    ExecutionScope --- ScopeInstance
```
Sources: `[packages/core/agent-loop/src/agent.ts:98-169]()`, `[packages/core/agent/src/types.ts:15-46]()`, `[packages/core/agent/README.md:28-67]()`, `[docs/architecture.md:74-87]()`

---

## 3.1 Agent Loop & Lifecycle

The `@deepseek-ai/dsh-agent-loop` package implements the default agent lifecycle driver, realized primarily by the `ReactLoopAgent` class `[packages/core/agent-loop/src/agent.ts:98-138]()`. This driver manages session creation/resumption, turn/step state machines, pending inputs in per-agent inboxes (`next-turn` and `next-step`), prompt assemblies, and lifecycle execution flows `[packages/core/agent-loop/README.md:59-71]()`.

For detailed implementation specifics, see [Agent Loop & Lifecycle](#3.1).

Sources: `[docs/architecture.md:74-101]()`, `[packages/core/agent-loop/src/agent.ts:70-160]()`, `[packages/core/agent-loop/README.md:11-94]()`

---

## 3.2 Tool Registry & Execution Pipeline

Central to agent capabilities is the tool execution pipeline managed by the `ToolRuntime` service (`ctx.tools`) `[docs/architecture.md:61-61]()`. It provides tool scoping, a guarded pre/execute/post waterfall hook lifecycle, parallel execution limits (`maxParallelToolCalls`), and "Code Mode" capabilities `[packages/core/agent-loop/tests/contract-regressions.spec.ts:99-105]()`.

For full functional and configuration details, see [Tool Registry & Execution Pipeline](#3.2).

Sources: `[docs/architecture.md:65-65]()`, `[packages/core/agent-loop/README.md:73-74]()`, `[packages/core/agent-loop/tests/contract-regressions.spec.ts:99-105]()`

---

## 3.3 Session Log & Persistence

The session log, managed by the `SessionStore` (`ctx.sessions`), acts as the single source of truth for conversation state and tool outcomes `[docs/architecture.md:59-59]()`. It records an append-only log of `SessionEvent` items and projects live views via `deriveMessages()` `[packages/core/agent/src/types.ts:89-104]()`.

See [Session Log & Persistence](#3.3) for persistence backends (JSONL, SQLite) and lineage management.

Sources: `[docs/architecture.md:61-64]()`, `[docs/architecture.md:68-71]()`, `[packages/core/agent-loop/src/inbox.ts:10-40]()`

---

## 3.4 Subagent Orchestration

Delegation and teamwork are handled through the subagent orchestration subsystem, allowing agents to manage child agents with flexible lifecycles, whether one-shot or continuable across in-process or out-of-process drivers (ACP, Codex, Claude Code, DSH SDK) `[packages/core/agent/README.md:30-33]()`.

For a deeper understanding, see [Subagent Orchestration](#3.4).

Sources: `[packages/core/agent/README.md:28-35]()`

---

## 3.5 LLM Adapters & Streaming

The `LlmRuntime` seam (`ctx.llm`) abstracts model heterogeneity `[docs/architecture.md:65-65]()`. It manages adapter registration, prompt preparation, streaming chunk/block assembly, retry policies, and token metering `[packages/core/agent-loop/tests/loop.spec.ts:103-111]()`.

Consult [LLM Adapters & Streaming](#3.5) for detailed adapter lifecycles.

Sources: `[docs/architecture.md:60-62]()`, `[packages/core/agent-loop/src/agent.ts:19-28]()`, `[packages/core/agent-loop/tests/loop.spec.ts:103-111]()`

---

## 3.6 Context Compaction, Spill & Storage

To keep long conversations within context window limits, the agent system incorporates compaction strategies (`basic`, `image-offload`, `tool-result-pruner`), the `/compact` command, spill subsystems for oversized payloads, and a domain key-value storage layer `[docs/architecture.md:59-65]()`.

For full details, see [Context Compaction, Spill & Storage](#3.6).

Sources: `[docs/architecture.md:59-65]()`

---

## Service Interaction & Execution Mapping

Diagram: Execution Flow to Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Execution Concept Space"]
        PromptAssembly["Prompt & Context Assembly"]
        HistoryDerivation["Conversation History Derivation"]
        ModelStreaming["Model Response Streaming"]
        ToolExecution["Tool Guarded Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SystemPromptProjection["SystemPromptProjection"]
        SessionStore["SessionStore"]
        LlmRuntime["LlmRuntime"]
        ToolRuntime["ToolRuntime"]
        ReactLoopAgent["ReactLoopAgent"]
    end

    PromptAssembly --- SystemPromptProjection
    HistoryDerivation --- SessionStore
    ModelStreaming --- LlmRuntime
    ToolExecution --- ToolRuntime
    ReactLoopAgent --- SystemPromptProjection
    ReactLoopAgent --- SessionStore
    ReactLoopAgent --- LlmRuntime
    ReactLoopAgent --- ToolRuntime
```
Sources: `[packages/core/agent-loop/src/agent.ts:18-37]()`, `[packages/core/agent-loop/README.md:11-76]()`, `[docs/architecture.md:74-102]()`

---

# See Also

- [Agent Loop & Lifecycle](#3.1)
- [Tool Registry & Execution Pipeline](#3.2)
- [Session Log & Persistence](#3.3)
- [Subagent Orchestration](#3.4)
- [LLM Adapters & Streaming](#3.5)
- [Context Compaction, Spill & Storage](#3.6)

---
Sources:
- `docs/architecture.md:3-102`
- `packages/core/agent-loop/src/agent.ts:1-171`
- `packages/core/agent-loop/README.md:1-94`
- `packages/core/agent/src/types.ts:1-56`

---

