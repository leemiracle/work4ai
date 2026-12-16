<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · extra page Sub-agents, Tasks & Parallel Fleets · fetched 2026-11-13 -->

# Sub-agents, Tasks & Parallel Fleets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/state/fold.ts](desktop/frontend-next/src/state/fold.ts)
- [desktop/frontend-next/src/state/fold_nested.test.ts](desktop/frontend-next/src/state/fold_nested.test.ts)
- [desktop/frontend-next/src/state/subagent_progress.test.ts](desktop/frontend-next/src/state/subagent_progress.test.ts)
- [desktop/frontend-next/src/ui/DeckChips.test.tsx](desktop/frontend-next/src/ui/DeckChips.test.tsx)
- [desktop/frontend-next/src/ui/DeckChips.tsx](desktop/frontend-next/src/ui/DeckChips.tsx)
- [desktop/frontend-next/src/ui/agent-transcript.interaction.test.tsx](desktop/frontend-next/src/ui/agent-transcript.interaction.test.tsx)
- [desktop/frontend-next/src/ui/delegation.ts](desktop/frontend-next/src/ui/delegation.ts)
- [desktop/frontend-next/src/ui/panels/AgentTranscript.tsx](desktop/frontend-next/src/ui/panels/AgentTranscript.tsx)
- [desktop/frontend-next/src/ui/panels/Agents.test.tsx](desktop/frontend-next/src/ui/panels/Agents.test.tsx)
- [desktop/frontend-next/src/ui/panels/Agents.tsx](desktop/frontend-next/src/ui/panels/Agents.tsx)
- [docs/DELEGATION_PANIC_OUTCOME_SECURITY.md](docs/DELEGATION_PANIC_OUTCOME_SECURITY.md)
- [docs/ISOLATION_NATIVE_CI.md](docs/ISOLATION_NATIVE_CI.md)
- [docs/JOB_PANIC_RESULT_SECURITY.md](docs/JOB_PANIC_RESULT_SECURITY.md)
- [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md](docs/JOB_RESOURCE_FINALIZATION_SECURITY.md)
- [internal/assembly/boot/boot.go](internal/assembly/boot/boot.go)
- [internal/assembly/boot/delegation.go](internal/assembly/boot/delegation.go)
- [internal/assembly/boot/effect_delegate_named_image_test.go](internal/assembly/boot/effect_delegate_named_image_test.go)
- [internal/assembly/boot/effect_job_no_launch_test.go](internal/assembly/boot/effect_job_no_launch_test.go)
- [internal/assembly/boot/effect_profile_panic_test.go](internal/assembly/boot/effect_profile_panic_test.go)
- [internal/assembly/boot/effect_root_token_budget_test.go](internal/assembly/boot/effect_root_token_budget_test.go)
- [internal/assembly/boot/effort_provider_audit_effect_test.go](internal/assembly/boot/effort_provider_audit_effect_test.go)
- [internal/assembly/boot/effort_switch_audit_effect_test.go](internal/assembly/boot/effort_switch_audit_effect_test.go)
- [internal/assembly/boot/skill_subagent.go](internal/assembly/boot/skill_subagent.go)
- [internal/assembly/boot/subagent_config.go](internal/assembly/boot/subagent_config.go)
- [internal/assembly/boot/subagent_effort_effect_test.go](internal/assembly/boot/subagent_effort_effect_test.go)
- [internal/assembly/boot/subagent_effort_models_test.go](internal/assembly/boot/subagent_effort_models_test.go)
- [internal/assembly/boot/subagent_model_test.go](internal/assembly/boot/subagent_model_test.go)
- [internal/base/testenv/ci_workflow_test.go](internal/base/testenv/ci_workflow_test.go)
- [internal/runtime/agent/root_token_budget_test.go](internal/runtime/agent/root_token_budget_test.go)
- [internal/runtime/agent/root_token_scope_test.go](internal/runtime/agent/root_token_scope_test.go)
- [internal/runtime/agent/task_images.go](internal/runtime/agent/task_images.go)
- [internal/runtime/agent/task_images_test.go](internal/runtime/agent/task_images_test.go)
- [internal/runtime/delegation/delegation_lifecycle.go](internal/runtime/delegation/delegation_lifecycle.go)
- [internal/runtime/delegation/delegation_liveness_binding_test.go](internal/runtime/delegation/delegation_liveness_binding_test.go)
- [internal/runtime/delegation/fleet.go](internal/runtime/delegation/fleet.go)
- [internal/runtime/delegation/job_finalization.go](internal/runtime/delegation/job_finalization.go)
- [internal/runtime/delegation/panic_outcome_test.go](internal/runtime/delegation/panic_outcome_test.go)
- [internal/runtime/delegation/profile_completion.go](internal/runtime/delegation/profile_completion.go)
- [internal/runtime/delegation/subagent_liveness.go](internal/runtime/delegation/subagent_liveness.go)
- [internal/runtime/delegation/subagent_liveness_test.go](internal/runtime/delegation/subagent_liveness_test.go)
- [internal/runtime/delegation/subagent_progress.go](internal/runtime/delegation/subagent_progress.go)
- [internal/runtime/delegation/subagent_progress_ran.go](internal/runtime/delegation/subagent_progress_ran.go)
- [internal/runtime/delegation/task.go](internal/runtime/delegation/task.go)
- [internal/runtime/delegation/task_description_test.go](internal/runtime/delegation/task_description_test.go)
- [internal/runtime/delegation/task_profile_test.go](internal/runtime/delegation/task_profile_test.go)
- [internal/runtime/delegation/task_schema.go](internal/runtime/delegation/task_schema.go)
- [internal/runtime/delegation/writer_no_launch_test.go](internal/runtime/delegation/writer_no_launch_test.go)
- [internal/runtime/usecap/testdata/capability_list.json](internal/runtime/usecap/testdata/capability_list.json)
- [internal/session/control/attachment_named.go](internal/session/control/attachment_named.go)
- [internal/session/control/attachment_named_test.go](internal/session/control/attachment_named_test.go)
- [internal/session/control/turn_config_reads_test.go](internal/session/control/turn_config_reads_test.go)
- [internal/session/control/turn_images.go](internal/session/control/turn_images.go)
- [internal/tools/jobs/concurrency_stress_test.go](internal/tools/jobs/concurrency_stress_test.go)
- [internal/tools/jobs/finalization.go](internal/tools/jobs/finalization.go)
- [internal/tools/jobs/finalization_test.go](internal/tools/jobs/finalization_test.go)
- [internal/tools/jobs/jobs.go](internal/tools/jobs/jobs.go)
- [internal/tools/jobs/liveness_test.go](internal/tools/jobs/liveness_test.go)
- [internal/tools/jobs/panic_recovery.go](internal/tools/jobs/panic_recovery.go)
- [internal/tools/jobs/panic_result_test.go](internal/tools/jobs/panic_result_test.go)
- [internal/tools/jobs/run.go](internal/tools/jobs/run.go)
- [scripts/ci-platform-scope.sh](scripts/ci-platform-scope.sh)
- [scripts/ci-platform-scope.test.mjs](scripts/ci-platform-scope.test.mjs)

</details>



## Purpose and Scope

This page documents the sub-agent architecture, task delegation tools (`delegation.TaskTool`), parallel execution fleets (`delegation.FleetTool`), profile specifications, write claims (`writeclaim.SubagentScheduler`), background job management (`jobs.Manager`), and frontend status tracking in DeepSeek-Reasonix. Reasonix delegates complex or isolated sub-problems to child agents via specialised tools (`task`, `read_only_task`, and `fleet`), isolating context windows while preserving secure transcripts, progress event streaming, and file system safety.

Sources: `internal/runtime/delegation/task.go:30-64` [internal/runtime/delegation/task.go:30-64](), `internal/runtime/delegation/fleet.go:28-44` [internal/runtime/delegation/fleet.go:28-44]()

---

## TaskTool & Sub-Agent Registry

The `delegation.TaskTool` struct implements the core sub-agent execution mechanism [internal/runtime/delegation/task.go:64-120](). When invoked, it instantiates an isolated sub-agent session with a designated system prompt (`DefaultTaskSystemPrompt` or `DefaultReadOnlyTaskSystemPrompt`), an isolated temporary directory manager via workspace leases, and a filtered tool registry.

To prevent infinite delegation and runaway resource usage, the sub-agent registry filters out certain meta-tools and background job control tools using the `ParentRegistry` configuration [internal/runtime/delegation/task.go:67]().

```mermaid
graph TD
    ParentAgent["Agent.runToolLoop()"] -->|"Calls task / read_only_task"| TaskTool["delegation.TaskTool"]
    TaskTool -->|"Uses WorkspaceLease"| WorkspaceLease["workspacelease.Owner"]
    TaskTool -->|"Uses ParentRegistry"| FilteredReg["tool.Registry (Filtered)"]
    FilteredReg -->|"Excludes meta-tools and background job tools"| HiddenTools["Filtered Tool Registry"]
    TaskTool -->|"Executes sub-loop"| SubAgent["Isolated Sub-agent Run"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: TaskTool Invocation and Registry Filtering Data Flow (`delegation.TaskTool`).*

Sources: `internal/runtime/delegation/task.go:30-120` [internal/runtime/delegation/task.go:30-120]()

---

## Sub-Agent Store & Transcripts

Persisted sub-agent transcripts are managed by `delegation.SubagentStore`, storing records under the project session directory (`<sessionDir>/subagents`). Each sub-agent run maintains a `SubagentMeta` sidecar capturing its execution status (`running`, `completed`, `failed`, `interrupted`), model, effort profile, tool scope, and content capsule hash.

`delegation.SubagentRun` handles active execution state, holding references to the session DAG, its ref string, and a release function. Callers can continue prior transcripts using `PrepareContinue` or fork them. The boot assembly ensures that stale running references are cleaned up when a new store is initialized, marking them as interrupted.

Sources: `internal/runtime/delegation/task.go:81` [internal/runtime/delegation/task.go:81](), `internal/assembly/boot/subagent_model_test.go:165-201` [internal/assembly/boot/subagent_model_test.go:165-201]()

---

## Parallel Task Fleets & `FleetTool`

The `delegation.FleetTool` dispatches multiple profile-aware sub-agent tasks in parallel under the session scheduler [internal/runtime/delegation/fleet.go:28-34](). Tasks can specify dependencies (`depends_on`), forming a small dependency graph where dependent tasks start from the final answers of their dependencies (e.g., research → implement → review) [internal/runtime/delegation/fleet.go:43]().

The `WithScheduler` option integrates a `writeclaim.SubagentScheduler` [internal/runtime/delegation/task.go:93](). This scheduler manages concurrency limits (`MaxSubagentConcurrency`) and write claims (`MaxParallelWriters`) for sub-agents, ensuring that non-overlapping write paths execute concurrently while overlapping paths are serialized [internal/assembly/boot/subagent_config.go:95-97, 124]().

```mermaid
graph TD
    Fleet["delegation.FleetTool"] -->|"Validates tasks & dependencies"| Preflight["Preflight & Dependency Check"]
    Preflight -->|"Queues items"| Scheduler["writeclaim.SubagentScheduler"]
    Scheduler -->|"Enforces concurrency limit"| ConcurrentWorkers["Parallel Sub-agent Executions"]
    Scheduler -->|"Enforces write claims"| WritePathCheck["Workspace Write Claims"]
    ConcurrentWorkers -->|"Streams results"| EventSink["event.Sink"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Fleet Dispatch and Concurrency Coordination (`delegation.FleetTool`).*

Sources: `internal/runtime/delegation/fleet.go:28-78` [internal/runtime/delegation/fleet.go:28-78](), `internal/assembly/boot/subagent_config.go:95-124` [internal/assembly/boot/subagent_config.go:95-124]()

---

## Profile Specs & Write Claims

Sub-agents and parallel tasks rely on profile specifications to resolve model overrides and reasoning effort parameters dynamically. The `subagentConfig` struct, initialized by `boot.newSubagentConfig`, holds functions for resolving providers, identifying sub-agent models and efforts, and looking up skill profiles [internal/assembly/boot/subagent_config.go:22-34]().

Write claims (`internal/runtime/writeclaim`) coordinate file system write access across concurrent tasks and sub-agents. In optimistic mode (`write_lease = optimistic`), sub-agents reserve nothing up front and hold only the specific path being written, preventing deadlocks while safeguarding workspace integrity [internal/runtime/delegation/task.go:83]().

```mermaid
graph TD
    Config["config.Config"] -->|"Agent.SubagentModels"| SubagentConfig["boot.subagentConfig"]
    Skill["skill.Skill"] --> SubagentConfig
    SubagentConfig -->|"resolveProvider()"| Provider["provider.Provider"]
    SubagentConfig -->|"identity()"| ModelEffort["Model & Effort Identity"]
    SubagentConfig -->|"scheduler"| SubagentScheduler["writeclaim.SubagentScheduler"]
    SubagentScheduler -->|"Manages write claims"| WorkspaceLease["workspacelease.Owner"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Profile Resolution and Write Claim Coordination (`boot.subagentConfig`).*

Sources: `internal/assembly/boot/subagent_config.go:22-34` [internal/assembly/boot/subagent_config.go:22-34](), `internal/runtime/delegation/task.go:83` [internal/runtime/delegation/task.go:83]()

---

## Background Jobs, Guardian, and Recovery

Background jobs, initiated by tools like `bash` or `task` with `run_in_background=true`, are managed by `jobs.Manager` [internal/tools/jobs/jobs.go:131-160](). The Manager owns a context whose lifetime spans the entire session rather than a single turn, ensuring jobs continue running across turns until explicitly killed or closed.

Resource finalization and cleanup are handled at the Manager's execution boundary via `SessionTeardown` and finalizer callbacks [internal/tools/jobs/jobs.go:81-86, 178-181](). The Manager guarantees that once a managed closure returns (or is proven unlaunchable), cleanup resources are released before completing the job channel [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:26-30]().

Sources: `internal/tools/jobs/jobs.go:81-181` [internal/tools/jobs/jobs.go:81-181](), `docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:15-45` [docs/JOB_RESOURCE_FINALIZATION_SECURITY.md:15-45]()

---

## Frontend Status & Panel Integration

Frontends (such as the desktop UI in `desktop/frontend-next`) render delegation and background job statuses through dedicated components. The `Agents` panel uses `delegateStatus` and `delegateStatusLabel` to track running, done, failed, or refused sub-agents [desktop/frontend-next/src/ui/panels/Agents.tsx:33-49](), relying on helper functions in `desktop/frontend-next/src/ui/delegation.ts` [desktop/frontend-next/src/ui/delegation.ts:1-50]().

Sources: `desktop/frontend-next/src/ui/panels/Agents.tsx:1-70` [desktop/frontend-next/src/ui/panels/Agents.tsx:1-70](), `desktop/frontend-next/src/ui/delegation.ts:1-50` [desktop/frontend-next/src/ui/delegation.ts:1-50]()

---

