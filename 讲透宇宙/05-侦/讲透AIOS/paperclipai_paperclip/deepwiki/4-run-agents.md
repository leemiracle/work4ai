<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 4 Run Agents · fetched 2026-11-16 -->

# Run Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/adapters/registry.ts](cli/src/adapters/registry.ts)
- [doc/plans/2026-10-09-task-workspaces.md](doc/plans/2026-10-09-task-workspaces.md)
- [docs/deploy/secrets.md](docs/deploy/secrets.md)
- [packages/adapter-utils/src/index.ts](packages/adapter-utils/src/index.ts)
- [packages/adapter-utils/src/types.ts](packages/adapter-utils/src/types.ts)
- [packages/adapter-utils/src/workspace-seed-cache.test.ts](packages/adapter-utils/src/workspace-seed-cache.test.ts)
- [packages/adapter-utils/src/workspace-seed-cache.ts](packages/adapter-utils/src/workspace-seed-cache.ts)
- [packages/adapter-utils/src/workspace-seed-reuse.test.ts](packages/adapter-utils/src/workspace-seed-reuse.test.ts)
- [packages/adapters/claude-local/src/server/index.ts](packages/adapters/claude-local/src/server/index.ts)
- [packages/adapters/claude-local/src/server/parse.test.ts](packages/adapters/claude-local/src/server/parse.test.ts)
- [packages/adapters/claude-local/src/server/parse.ts](packages/adapters/claude-local/src/server/parse.ts)
- [packages/adapters/codex-local/src/server/index.ts](packages/adapters/codex-local/src/server/index.ts)
- [server/src/__tests__/adapter-registry.test.ts](server/src/__tests__/adapter-registry.test.ts)
- [server/src/__tests__/adapter-routes.test.ts](server/src/__tests__/adapter-routes.test.ts)
- [server/src/__tests__/heartbeat-execution-configuration.test.ts](server/src/__tests__/heartbeat-execution-configuration.test.ts)
- [server/src/__tests__/heartbeat-project-repositories.test.ts](server/src/__tests__/heartbeat-project-repositories.test.ts)
- [server/src/__tests__/native-workspace-sync-history.test.ts](server/src/__tests__/native-workspace-sync-history.test.ts)
- [server/src/__tests__/native-workspace-sync.test.ts](server/src/__tests__/native-workspace-sync.test.ts)
- [server/src/__tests__/run-output-secret-env-redaction.test.ts](server/src/__tests__/run-output-secret-env-redaction.test.ts)
- [server/src/__tests__/run-trust-preset.test.ts](server/src/__tests__/run-trust-preset.test.ts)
- [server/src/adapters/index.ts](server/src/adapters/index.ts)
- [server/src/adapters/registry.ts](server/src/adapters/registry.ts)
- [server/src/adapters/types.ts](server/src/adapters/types.ts)
- [server/src/routes/adapters.ts](server/src/routes/adapters.ts)
- [server/src/services/agent-identity-redaction.test.ts](server/src/services/agent-identity-redaction.test.ts)
- [server/src/services/agent-identity-redaction.ts](server/src/services/agent-identity-redaction.ts)
- [server/src/services/execution-preparation-timing.test.ts](server/src/services/execution-preparation-timing.test.ts)
- [server/src/services/execution-preparation-timing.ts](server/src/services/execution-preparation-timing.ts)
- [server/src/services/heartbeat/execution-configuration.ts](server/src/services/heartbeat/execution-configuration.ts)
- [server/src/services/heartbeat/run-output.test.ts](server/src/services/heartbeat/run-output.test.ts)
- [server/src/services/heartbeat/run-output.ts](server/src/services/heartbeat/run-output.ts)
- [server/src/services/heartbeat/runtime-execution.test.ts](server/src/services/heartbeat/runtime-execution.test.ts)
- [server/src/services/heartbeat/runtime-execution.ts](server/src/services/heartbeat/runtime-execution.ts)
- [server/src/services/heartbeat/runtime-selection.test.ts](server/src/services/heartbeat/runtime-selection.test.ts)
- [server/src/services/heartbeat/runtime-selection.ts](server/src/services/heartbeat/runtime-selection.ts)
- [server/src/services/native-runtime/native-workspace-sync.ts](server/src/services/native-runtime/native-workspace-sync.ts)
- [server/src/services/run-secret-redaction.ts](server/src/services/run-secret-redaction.ts)
- [ui/src/adapters/dynamic-loader.ts](ui/src/adapters/dynamic-loader.ts)
- [ui/src/adapters/registry.ts](ui/src/adapters/registry.ts)
- [ui/src/adapters/sandboxed-parser-worker.test.ts](ui/src/adapters/sandboxed-parser-worker.test.ts)
- [ui/src/adapters/sandboxed-parser-worker.ts](ui/src/adapters/sandboxed-parser-worker.ts)
- [ui/src/adapters/use-adapter-capabilities.ts](ui/src/adapters/use-adapter-capabilities.ts)
- [ui/src/api/adapters.ts](ui/src/api/adapters.ts)
- [ui/src/lib/honeycomb-run-link.test.ts](ui/src/lib/honeycomb-run-link.test.ts)
- [ui/src/lib/honeycomb-run-link.ts](ui/src/lib/honeycomb-run-link.ts)
- [ui/src/pages/AdapterManager.tsx](ui/src/pages/AdapterManager.tsx)

</details>



This section provides a high-level overview of how Paperclip manages *run agents* — the runtime components responsible for executing agent tasks during a *run*. It explains how the system selects and configures these runtime agents, manages their lifecycle, and keeps execution concerns separate from business workflow authorization and control. Detailed technical aspects of each subsystem are covered in dedicated child pages:

- [Direct Adapters and Custom Runtimes](#4.1)
- [Paperclip Runner and PRP](#4.2)
- [Sessions, Context, and Live Events](#4.3)
- [Workspaces, Environments, and Sandboxes](#4.4)
- [Agent Roster, Configuration, and Onboarding](#4.5)

---

## Purpose and Scope

The *run agents* subsystem orchestrates the execution of agent code or processes that perform the actual work — such as issuing prompt completions, running code, or interacting with external APIs. This subsystem is distinct from the control plane that manages task ownership, workflow gating, scheduling, or authorization. It provides a clean boundary that shields business logic from runtime complexity and platform variance, enabling flexible runtime selection and robust run lifecycle management.

Run agents:

- Choose an execution environment according to policy and configuration.
- Launch and manage the lifecycle of runtime processes reading from and writing to the system.
- Integrate with transient or persistent *sessions* that capture conversational or incremental state.
- Inject required *skills* for the agent to access domain-specific capabilities.
- Provide diagnostic telemetry and logs for execution activities.

This parent page introduces these responsibilities and the key coordination concepts. For implementation details and code-level insights, refer to the child pages linked above.

Sources:
`server/src/adapters/registry.ts:1-152`
`server/src/services/heartbeat/runtime-selection.ts:1-136`

---

## Runtime Selection: Direct Adapters vs. Paperclip Runner

Paperclip supports multiple runtime execution models, chosen per run based on adapter configuration, experimental flags, and runtime environment targeting.

- **Direct Adapters**: These are traditional runtime agents, implemented as external processes or libraries (e.g., `adapter-codex-local`, `adapter-claude-local`). They form a defined adapter boundary and provide full integration surfaces for direct runtime interactions, authentication, skill management, and execution orchestration [server/src/adapters/registry.ts:1-140]().

- **Paperclip Runner (PRP)**: An experimental, source-backed, protocol-driven agent execution service introduced to support advanced extension mechanisms. It runs agent code with enhanced modularity and security postures.

The runtime selection mechanism evaluates the adapter type, client configuration, run policies, and system state to determine which execution model to activate for a given run [server/src/services/heartbeat/runtime-selection.ts:106-136]().

> For details, see [Direct Adapters and Custom Runtimes](#4.1) and [Paperclip Runner and PRP](#4.2).

Title: Runtime Selection Architecture
```mermaid
flowchart TB
  subgraph Natural_Language_Space
    UI["AgentRuntimeSettings"]
    Config["AdapterConfig"]
    Policy["RuntimeSelectionPolicy"]
  end

  subgraph Code_Entity_Space
    Registry["server/src/adapters/registry.ts"]
    Adapters["packages/adapters/*/src/server/execute.ts"]
    RunnerProvider["server/src/services/native-runtime/provider-profile.ts"]
    PaperclipRunner["@paperclipai/paperclip-runner"]
    SelectRuntime["server/src/services/heartbeat/runtime-selection.ts"]
  end

  UI --> Config
  Config --> SelectRuntime
  Policy --> SelectRuntime
  SelectRuntime --> Registry
  SelectRuntime --> RunnerProvider
  Registry --> Adapters
  RunnerProvider --> PaperclipRunner
```

Sources:
`server/src/adapters/registry.ts:1-140`
`server/src/services/heartbeat/runtime-selection.ts:106-136`

---

## Run Lifecycle and Sessions

A *run* in Paperclip represents an instance of agent execution tied to a user task but separated from the task's workflow lifecycle. Run agents operate within this lifecycle to:

- Initialize runtime state.
- Inject domain *skills* directly into the agent runtime's environment for capability extension.
- Manage *sessions* capturing dialogue turns, run context, and live interaction state.
- Handle process spawning, environment preparation, timeout and signal management [packages/adapter-utils/src/types.ts:102-115]().
- Capture execution artifacts, logs, and telemetry with traceability.

The core run execution logic is encapsulated in `executeHeartbeatRuntime` [server/src/services/heartbeat/runtime-execution.ts:1-120](). Session management and live events streaming are crucial for introspection and recovery:

- Sessions correlate runtime state with persisted records.
- Live events emitted by agents enrich board transcripts and the run record.
- Workspace and environment setups ensure authorized, sandboxed execution contexts [server/src/services/native-runtime/native-workspace-sync.ts:56-117]().

> For details, see [Sessions, Context, and Live Events](#4.3), [Workspaces, Environments, and Sandboxes](#4.4), and [Agent Roster, Configuration, and Onboarding](#4.5).

Title: Run Lifecycle and Execution Flow
```mermaid
flowchart TB
  subgraph Natural_Language_Space
    RunLifecycle["RunLifecycleAndHeartbeat"]
    Sessions["RunSessions"]
    Events["LiveExecutionEvents"]
    Workspace["WorkspaceAndEnvironmentSetup"]
  end

  subgraph Code_Entity_Space
    ExecuteRuntime["server/src/services/heartbeat/runtime-execution.ts"]
    SessionPreparation["server/src/services/heartbeat/session-preparation.ts"]
    WorkspacePreparation["server/src/services/native-runtime/native-workspace-sync.ts"]
    RunLifecycleService["server/src/services/heartbeat/run-lifecycle.ts"]
  end

  RunLifecycle --> ExecuteRuntime
  Sessions --> SessionPreparation
  Workspace --> WorkspacePreparation
  ExecuteRuntime --> RunLifecycleService
  SessionPreparation --> ExecuteRuntime
  WorkspacePreparation --> ExecuteRuntime
```

Sources:
`server/src/services/heartbeat/runtime-execution.ts:1-120`
`packages/adapter-utils/src/types.ts:102-115`
`server/src/services/native-runtime/native-workspace-sync.ts:56-117`

---

## Separation of Execution from Business Workflow Authority

Paperclip enforces a strict boundary between:

- **Business workflow authority**: Task ownership, permissions, checkout status, concurrency, approvals, and human decisions that gate task progress.
- **Execution runtime**: The actual agent runs performing work, which are authorized tokens scoped to a run, ephemeral sessions, and constrained environments [server/src/services/heartbeat/runtime-execution.ts:1-50]().

This separation ensures that agent executions do not gain implicit control over task state or company resources beyond what business logic allows. The runtime environment is furnished only with scoped credentials and environment variables that enable safe operation without exposing broader system or company secrets.

Sources:
`server/src/services/heartbeat/runtime-execution.ts:1-50`

---

## Where to Change Behavior

| Responsibility | Source Location | Tests & Validation | Notes |
|---|---|---|---|
| Runtime adapter selection | `server/src/services/heartbeat/runtime-selection.ts` | `server/src/services/heartbeat/runtime-selection.test.ts` | Determines which adapter (direct or Runner) to use for a run. |
| Direct adapter runtime execution | `server/src/adapters/registry.ts` | `server/__tests__/adapter-registry.test.ts` | Implements lifecycle, skill injection, environment shaping, session tracking. |
| Paperclip Runner execution | `server/src/services/heartbeat/runtime-execution.ts` | `server/src/services/heartbeat/runtime-execution.test.ts` | Handles protocol, provider drivers, and server authority boundary. |
| Workspace synchronization | `server/src/services/native-runtime/native-workspace-sync.ts` | `server/__tests__/native-workspace-sync.test.ts` | Manages local/remote execution workspace setup. |

Sources:
`server/src/services/heartbeat/runtime-selection.ts`
`server/src/services/heartbeat/runtime-selection.test.ts`
`server/src/adapters/registry.ts`
`server/src/services/heartbeat/runtime-execution.ts`
`server/src/services/heartbeat/runtime-execution.test.ts`
`server/src/services/native-runtime/native-workspace-sync.ts`

---

## Investigating Failures in Run Agents

When runtime execution anomalies occur:

- Start by examining the run logs and live events collected during the run.
- Verify skill injection succeeded and that the runtime environment contained correct `PAPERCLIP_` variables.
- Check if the execution environment (local, SSH remote, sandbox, etc.) was reachable and correctly prepared.
- Review session state records for mismatches or session recovery failures.
- Confirm adapter runtime commands were resolved and installed correctly [server/routes/adapters.ts:16-60]().
- Verify authorization tokens scoped to the run did not expire or get revoked.

Sources:
`server/routes/adapters.ts:16-60`

---

## Child Pages for Details

- **4.1 Direct Adapters and Custom Runtimes**
  Explains the adapter boundary and the full set of integration surfaces needed to add or change a direct runtime.
  See [Direct Adapters and Custom Runtimes](#4.1)

- **4.2 Paperclip Runner and PRP**
  Explains the experimental Runner process, protocol, provider drivers, and server authority boundary with source-backed extension guidance.
  See [Paperclip Runner and PRP](#4.2)

- **4.3 Sessions, Context, and Live Events**
  Traces context into an agent turn and execution events back into persisted records and the board transcript.
  See [Sessions, Context, and Live Events](#4.3)

- **4.4 Workspaces, Environments, and Sandboxes**
  Explains how a project repository becomes an execution workspace with managed runtime services and an authorized local or remote environment.
  See [Workspaces, Environments, and Sandboxes](#4.4)

- **4.5 Agent Roster, Configuration, and Onboarding**
  Explains how an agent is created and configured: onboarding wizard, agent config forms and validators, runner selection/qualification, and environment test probes that decide where an agent can run.
  See [Agent Roster, Configuration, and Onboarding](#4.5)

---

