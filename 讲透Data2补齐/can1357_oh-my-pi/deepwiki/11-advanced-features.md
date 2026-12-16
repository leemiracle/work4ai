<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 11 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/task-agent-discovery.md](docs/task-agent-discovery.md)
- [docs/tools/task.md](docs/tools/task.md)
- [packages/coding-agent/src/prompts/tools/task.md](packages/coding-agent/src/prompts/tools/task.md)
- [packages/coding-agent/src/sdk.ts](packages/coding-agent/src/sdk.ts)
- [packages/coding-agent/src/session/agent-session-types.ts](packages/coding-agent/src/session/agent-session-types.ts)
- [packages/coding-agent/src/session/agent-session.ts](packages/coding-agent/src/session/agent-session.ts)
- [packages/coding-agent/src/task/executor.ts](packages/coding-agent/src/task/executor.ts)
- [packages/coding-agent/src/task/index.ts](packages/coding-agent/src/task/index.ts)
- [packages/coding-agent/src/task/model-approval.ts](packages/coding-agent/src/task/model-approval.ts)
- [packages/coding-agent/src/task/persisted-revive.ts](packages/coding-agent/src/task/persisted-revive.ts)
- [packages/coding-agent/src/task/settings.ts](packages/coding-agent/src/task/settings.ts)
- [packages/coding-agent/src/task/structured-subagent.ts](packages/coding-agent/src/task/structured-subagent.ts)
- [packages/coding-agent/src/task/types.ts](packages/coding-agent/src/task/types.ts)
- [packages/coding-agent/src/tools/index.ts](packages/coding-agent/src/tools/index.ts)
- [packages/coding-agent/test/task/executor-pass-through.test.ts](packages/coding-agent/test/task/executor-pass-through.test.ts)
- [packages/coding-agent/test/task/model-approval.test.ts](packages/coding-agent/test/task/model-approval.test.ts)
- [packages/coding-agent/test/task/persisted-revive.test.ts](packages/coding-agent/test/task/persisted-revive.test.ts)
- [packages/coding-agent/test/task/structured-subagent.test.ts](packages/coding-agent/test/task/structured-subagent.test.ts)
- [packages/coding-agent/test/task/task-batch.test.ts](packages/coding-agent/test/task/task-batch.test.ts)
- [packages/coding-agent/test/task/task-schema.test.ts](packages/coding-agent/test/task/task-schema.test.ts)
- [packages/coding-agent/test/task/wire-schema.test.ts](packages/coding-agent/test/task/wire-schema.test.ts)

</details>



## Purpose and Scope

This page introduces advanced capabilities and workflows for power users of the `oh-my-pi` coding agent. These features extend core capabilities with structured planning workflows, asynchronous job management, persistent autonomous memory, secrets protection for safe exports, GitHub triage automation, and benchmarking infrastructure.

These advanced features facilitate safer, scalable, and automated workflows essential for complex software development and continuous integration scenarios. Technical details and usage instructions reside in the dedicated child pages linked below.

For foundational concepts such as tool usage, session management, and extension development, please see [Tool System](#6), [Agent Sessions](#3), and [Extension System](#10).

Sources: `[packages/coding-agent/src/session/prewalk.ts:1-140]`, `[docs/prewalk.md:1-93]()`

---

## 11.1. Plan Mode

Plan Mode provides a controlled two-phase workflow where the agent drafts an explicit action plan before performing any state-changing operations. This safeguards against accidental destructive changes by requiring explicit plan review and approval.

Key elements include:

- **Plan-mode system prompts** and prewalk coordination (`[packages/coding-agent/src/session/prewalk.ts:129-140]()`) that steer agent behavior during planning and execution handoffs.
- A **PlanGuard** within the `AgentSession` (`[packages/coding-agent/src/session/agent-session.ts:1-180]()`) that ensures execution pauses pending approval.
- Durable storage and retrieval of approved plans (`[packages/coding-agent/src/session/prewalk.ts:8-10]()`).
- An interactive plan review overlay UI facilitating detailed examination and user consent.

After user approval, the session atomically executes the approved batch of steps, coordinating tightly with the session state and tools. This workflow enhances auditable, safe automation in complex tasks.

### Plan Mode Lifecycle Diagram

```mermaid
graph TD
    UserInput["UserInput Plan Command"] --> PlanState["PlanModeState State Management"]
    PlanState --> PlanGuard["PlanGuard Execution Gate in AgentSession"]
    PlanGuard --> ApprovedPlans["resolveApprovedPlan Storage"]
    ApprovedPlans --> AgentSession["AgentSession Executes Approved Plan"]
```

Sources: `[packages/coding-agent/src/session/prewalk.ts:1-140]`, `[packages/coding-agent/src/session/agent-session.ts:1-180]()`

For full details, see [Plan Mode](#11.1).

---

## 11.2. Async Jobs and Background Execution

The agent supports launching and managing asynchronous jobs via `AsyncJobManager` (`[packages/coding-agent/src/async.ts:1-50]()`). This allows long-running tasks, delegated subagents, or background shell commands to execute without blocking the main agent interaction.

Features include:

- Job snapshotting to persist job state for reliability (`[packages/coding-agent/src/session/agent-session-types.ts:125-139]()`).
- Safe delivery and injection of asynchronous results into active sessions (`[packages/coding-agent/src/task/executor.ts:95-100]()`).
- Concurrency control through semaphores preventing overload (`[packages/coding-agent/src/task/parallel.ts:1-50]()`).
- User monitoring and interaction through the `hub/jobs` tool.
- Support for persisted agent revival after restarts or crashes (`[packages/coding-agent/src/registry/agent-lifecycle.ts:1-50]()`).

This subsystem enables scalable, non-blocking workflows critical for complex or resource-heavy operations.

### Async Jobs Architecture Diagram

```mermaid
graph TD
    AgentExecution["Agent Execution Loop"] --> AsyncJobManager["AsyncJobManager"]
    AsyncJobManager --> AsyncJobSnapshot["AsyncJobSnapshot Persistence"]
    AsyncJobSnapshot --> AsyncResultDelivery["Inject ASYNC_RESULT_MESSAGE_TYPE into session"]
    AsyncResultDelivery --> HubJobsTool["User Interface hub/jobs Tool"]
```

Sources: `[packages/coding-agent/src/session/agent-session-types.ts:125-139]`, `[packages/coding-agent/src/task/executor.ts:95-100]()`

For comprehensive documentation, see [Async Jobs and Background Execution](#11.2).

---

## 11.3. Autonomous Memory

Autonomous Memory extracts and manages durable knowledge automatically from interactions and system signals. This system is orchestrated by the `AutoLearnController` (`[packages/coding-agent/src/autolearn/controller.ts:1-50]()`), which manages extraction pipelines and memory consolidation.

Core components include:

- Embedding and beam stores for vectorized knowledge representation (`[packages/coding-agent/src/mnemopi/state.ts:1-50]()`).
- Multi-modal memory capabilities integrated into session context.
- Flexible Memory Backends accessible via standard protocol URLs (`[packages/coding-agent/src/memory-backend/tool-names.ts:1-2]()`).
- Features such as autolearn (automatic knowledge absorbing), hindsight updates, and query memory tools (`/memory`).

This memory system enhances agent intelligence and continuity across sessions.

### Autonomous Memory Pipeline Diagram

```mermaid
graph TD
    UserAgentActivity["User and Agent Activity"] --> AutoLearnController["AutoLearnController"]
    AutoLearnController --> MnemopiSessionState["MnemopiSessionState Embeddings and Beam Store"]
    MnemopiSessionState --> MemoryBackend["Memory Backend Implementations"]
    MemoryBackend --> MemoryProtocolUrls["Memory Protocol URLs for Persistence and Access"]
```

Sources: `[packages/coding-agent/src/autolearn/controller.ts:1-50]`, `[packages/coding-agent/src/mnemopi/state.ts:1-50]()`

For in-depth coverage, see [Autonomous Memory](#11.3).

---

## 11.4. Secrets and Export Safety

The agent integrates a rigorous secrets detection and obfuscation pipeline to prevent leakage of sensitive information.

Highlights:

- The `SecretObfuscator` (`[packages/coding-agent/src/secrets/obfuscator.ts:1-50]()`) detects secrets in messages, tool calls, and session context using heuristic and provider-specific rules.
- Secrets are redacted before session export or sharing to protect confidentiality.
- Export formats like HTML share viewers respect these redactions for safe external distribution.
- The secrets pipeline applies uniformly during real-time operation and offline processing.

This system is crucial for safely exporting or sharing session data without risking accidental secret disclosure.

### Secrets Detection and Redaction Flow Diagram

```mermaid
graph TD
    RawSessionContext["Raw Session Context Messages, Tools, Args"] --> SecretObfuscatorPipeline["SecretObfuscator and Secrets Detection Pipeline"]
    SecretObfuscatorPipeline --> RedactedSession["Secrets Redacted Session Output"]
    RedactedSession --> SafeExport["Safe HTML Export and Session Share Viewer"]
```

Sources: `[packages/coding-agent/src/secrets/obfuscator.ts:1-50]()`

For full details and configuration, see [Secrets and Export Safety](#11.4).

---

## 11.5. roboomp — GitHub Triage Bot

`roboomp` is a Python-based self-hosted GitHub triage bot that orchestrates issue and pull request automation via the `omp` agent running in RPC mode.

Architecture components:

- **FastAPI** server handles GitHub webhook events and web requests.
- **SQLite** database stores state and task information.
- **WorkerPool** manages concurrent processing of triage workflows.
- The **omp RPC subprocess** provides AI-powered triage logic.
- A web UI for manual triage operations and monitoring.
- Docker Compose configurations for deployment.
- A **gh-proxy** trust boundary for secured GitHub API proxying.

This bot demonstrates practical self-hosted deployment of the `oh-my-pi` assistant for CI automation.

### roboomp Architecture Diagram

```mermaid
graph TD
    GitHubWebhooks["GitHub Webhook Events"] --> FastAPI["FastAPI Server"]
    FastAPI --> WorkerPool["WorkerPool Concurrent Processing"]
    WorkerPool --> OmpRpcSubprocess["OMP RPC Subprocess AI Triage"]
    OmpRpcSubprocess --> SQLiteDB["SQLite Database"]
    FastAPI --> WebUI["roboomp Web UI"]
```

Sources: `[python/robomp/main.py:1-50]()`

For deployment and usage, see [roboomp — GitHub Triage Bot](#11.5).

---

## 11.6. Benchmarks and Harnesses

The benchmarking ecosystem orchestrates reproducible, traceable performance experiments.

Features include:

- The `metaharness` framework managing benchmark orchestration and experiment definitions.
- SQLite-based trace storage for experiment results.
- REST and SSE APIs for trace data access and visualization.
- The harbor runner to execute workload scenarios.
- Benchmarks such as `typescript-edit-benchmark`.
- The `snapcompact` corpus for research and evaluation (`[packages/snapcompact/src/index.ts:1]()`).
- `omptype` metadata tools for coding and analysis (`[packages/omptype/src/index.ts:1-14]()`).
- A stats dashboard presenting benchmark results and usage analytics (`[packages/coding-agent/scripts/session-stats.ts:1-50]()`).

This infrastructure supports continuous measurement and improvement of AI-powered coding agents.

### Benchmark Orchestration Diagram

```mermaid
graph TD
    ExperimentSpec["Benchmark Experiment Specification"] --> MetaharnessRunner["MetaharnessRunner"]
    MetaharnessRunner --> SQLiteTraceStore["SQLite Trace Store"]
    SQLiteTraceStore --> StatsDashboard["Stats Usage Dashboard"]
    StatsDashboard --> MetricsPanel["Benchmark Metrics Presentation"]
```

Sources: `[packages/coding-agent/scripts/session-stats.ts:1-50]`, `[packages/snapcompact/src/index.ts:1]()`

See [Benchmarks and Harnesses](#11.6) for full documentation.

---

# Overview Diagrams Bridging Natural Language to Code Entities

### Natural Language Features to Codebase Components

```mermaid
graph TB
    subgraph Natural_Language_Space
      NL_PlanMode["Plan Mode"]
      NL_AsyncJobs["Async Jobs and Background Execution"]
      NL_Memory["Autonomous Memory"]
      NL_Secrets["Secrets and Export Safety"]
      NL_roboomp["roboomp GitHub Triage Bot"]
      NL_Benchmarks["Benchmarks and Harnesses"]
    end

    subgraph Code_Entity_Space
      Code_AgentSession["AgentSession packages/coding-agent/src/session/agent-session.ts"]
      Code_PrewalkCoordinator["Prewalk packages/coding-agent/src/session/prewalk.ts"]
      Code_AsyncManager["AsyncJobManager packages/coding-agent/src/async/job-manager.ts"]
      Code_SecretObfuscator["SecretObfuscator packages/coding-agent/src/secrets/obfuscator.ts"]
      Code_WorkerPool["WorkerPool python/robomp/worker_pool.py"]
      Code_SessionStats["SessionStats packages/coding-agent/scripts/session-stats.ts"]
    end

    NL_PlanMode --> Code_PrewalkCoordinator
    NL_PlanMode --> Code_AgentSession
    NL_AsyncJobs --> Code_AsyncManager
    NL_Memory --> Code_AgentSession
    NL_Secrets --> Code_SecretObfuscator
    NL_roboomp --> Code_WorkerPool
    NL_Benchmarks --> Code_SessionStats
```

Sources: `[packages/coding-agent/src/session/prewalk.ts:129-140]`, `[packages/coding-agent/src/session/agent-session.ts:1-180]`, `[packages/coding-agent/src/secrets/obfuscator.ts:1-50]`, `[packages/coding-agent/scripts/session-stats.ts:1-50]()`

---

### Core AgentSession Interactions with Advanced Features

```mermaid
graph LR
    PrewalkCoordinator["Prewalk packages/coding-agent/src/session/prewalk.ts"]
    AsyncJobManager["AsyncJobManager packages/coding-agent/src/async/job-manager.ts"]
    AutoLearnController["AutoLearnController packages/coding-agent/src/autolearn/controller.ts"]
    SecretObfuscator["SecretObfuscator packages/coding-agent/src/secrets/obfuscator.ts"]
    TaskTool["TaskTool packages/coding-agent/src/task/executor.ts"]

    PrewalkCoordinator --> AsyncJobManager
    AsyncJobManager --> AutoLearnController
    AutoLearnController --> SecretObfuscator
    SecretObfuscator --> TaskTool
```

Sources: `[packages/coding-agent/src/session/prewalk.ts:75-106]`, `[packages/coding-agent/src/secrets/obfuscator.ts:1-50]`, `[packages/coding-agent/src/task/executor.ts:1-50]()`

---

This overview emphasizes the modular yet interconnected architecture of advanced systems within the `oh-my-pi` ecosystem. Each advanced feature augments core agent functionality for enhanced safety, scalability, automation, and intelligence in software development workflows.

For comprehensive technical details, examples, and development notes, please refer to the respective child pages listed in the sidebar.

Sources:
`[packages/coding-agent/src/session/prewalk.ts:1-140]`,
`[packages/coding-agent/src/session/agent-session.ts:1-180]`,
`[packages/coding-agent/src/secrets/obfuscator.ts:1-50]`,
`[packages/coding-agent/src/task/executor.ts:1-50]`,
`[docs/prewalk.md:1-93]()`

---

