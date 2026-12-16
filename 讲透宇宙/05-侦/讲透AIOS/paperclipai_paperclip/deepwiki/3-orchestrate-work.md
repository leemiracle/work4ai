<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 3 Orchestrate Work · fetched 2026-11-16 -->

# Orchestrate Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maps/agent-access-map/tasks.md](maps/agent-access-map/tasks.md)
- [maps/feature-map/tasks.md](maps/feature-map/tasks.md)
- [server/src/__tests__/assigned-work-invariant.test.ts](server/src/__tests__/assigned-work-invariant.test.ts)
- [server/src/__tests__/assigned-work-sweep-round-trips.test.ts](server/src/__tests__/assigned-work-sweep-round-trips.test.ts)
- [server/src/__tests__/failed-continuation-continues-again.test.ts](server/src/__tests__/failed-continuation-continues-again.test.ts)
- [server/src/__tests__/heartbeat-process-recovery.test.ts](server/src/__tests__/heartbeat-process-recovery.test.ts)
- [server/src/__tests__/heartbeat-retry-scheduling.test.ts](server/src/__tests__/heartbeat-retry-scheduling.test.ts)
- [server/src/__tests__/heartbeat-workspace-branch-containment.test.ts](server/src/__tests__/heartbeat-workspace-branch-containment.test.ts)
- [server/src/__tests__/helpers/heartbeat-queue.ts](server/src/__tests__/helpers/heartbeat-queue.ts)
- [server/src/__tests__/issue-monitor-scheduler.test.ts](server/src/__tests__/issue-monitor-scheduler.test.ts)
- [server/src/__tests__/legacy-workspace-restore-recovery.test.ts](server/src/__tests__/legacy-workspace-restore-recovery.test.ts)
- [server/src/__tests__/native-session-resumption.test.ts](server/src/__tests__/native-session-resumption.test.ts)
- [server/src/services/fresh-continuation-fallback.test.ts](server/src/services/fresh-continuation-fallback.test.ts)
- [server/src/services/fresh-continuation-fallback.ts](server/src/services/fresh-continuation-fallback.ts)
- [server/src/services/heartbeat.ts](server/src/services/heartbeat.ts)
- [server/src/services/heartbeat/retries.test.ts](server/src/services/heartbeat/retries.test.ts)
- [server/src/services/heartbeat/retries.ts](server/src/services/heartbeat/retries.ts)
- [server/src/services/heartbeat/run-completion.test.ts](server/src/services/heartbeat/run-completion.test.ts)
- [server/src/services/heartbeat/run-completion.ts](server/src/services/heartbeat/run-completion.ts)
- [server/src/services/heartbeat/run-lifecycle.ts](server/src/services/heartbeat/run-lifecycle.ts)
- [server/src/services/heartbeat/scheduling.test.ts](server/src/services/heartbeat/scheduling.test.ts)
- [server/src/services/heartbeat/scheduling.ts](server/src/services/heartbeat/scheduling.ts)
- [server/src/services/heartbeat/stalled-queued-run.ts](server/src/services/heartbeat/stalled-queued-run.ts)
- [server/src/services/legacy-execution-recovery.test.ts](server/src/services/legacy-execution-recovery.test.ts)
- [server/src/services/legacy-execution-recovery.ts](server/src/services/legacy-execution-recovery.ts)
- [server/src/services/native-runtime/native-finalization-reconciler.ts](server/src/services/native-runtime/native-finalization-reconciler.ts)
- [server/src/services/native-runtime/native-terminal-status-projection.test.ts](server/src/services/native-runtime/native-terminal-status-projection.test.ts)
- [server/src/services/recovery/assigned-work-invariant.test.ts](server/src/services/recovery/assigned-work-invariant.test.ts)
- [server/src/services/recovery/assigned-work-invariant.ts](server/src/services/recovery/assigned-work-invariant.ts)
- [server/src/services/recovery/assigned-work-sweep.ts](server/src/services/recovery/assigned-work-sweep.ts)
- [server/src/services/recovery/continuation-ledger.ts](server/src/services/recovery/continuation-ledger.ts)
- [server/src/services/recovery/service.pause-durability.test.ts](server/src/services/recovery/service.pause-durability.test.ts)
- [server/src/services/recovery/service.ts](server/src/services/recovery/service.ts)
- [server/src/services/recovery/stranded-notice.test.ts](server/src/services/recovery/stranded-notice.test.ts)
- [server/src/services/recovery/stranded-notice.ts](server/src/services/recovery/stranded-notice.ts)
- [server/src/services/recovery/sweep-saved-work-continuation.ts](server/src/services/recovery/sweep-saved-work-continuation.ts)
- [server/src/services/recovery/task-automatic-attempts.ts](server/src/services/recovery/task-automatic-attempts.ts)
- [ui/src/components/IssueMonitorBanner.test.tsx](ui/src/components/IssueMonitorBanner.test.tsx)
- [ui/src/components/IssueMonitorBanner.tsx](ui/src/components/IssueMonitorBanner.tsx)
- [ui/src/lib/issue-monitor.test.tsx](ui/src/lib/issue-monitor.test.tsx)
- [ui/src/lib/issue-monitor.ts](ui/src/lib/issue-monitor.ts)

</details>



## Purpose and scope

This parent page explains the control-plane question behind task orchestration: **who owns the next action, and what makes that action proceed or wait?** In Paperclip’s implementation language, a task is often an issue. Assignment, status, execution, and task relationships describe different things; keeping them distinct helps contributors find the right policy to change. [doc/execution-semantics.md:7-20]()

This page is a route through the orchestration subsystem, not a detailed policy reference. Use the child pages below for assignment and execution gates, durable scheduling, completion and review, or cancellation and recovery. [server/src/services/heartbeat.ts:1-17]()

Sources: [doc/execution-semantics.md:7-20](), [server/src/services/heartbeat.ts:1-17]()

## Mental model: ownership is not execution

An issue has at most one assignee: an agent or a human user. That ownership answers who is responsible for the next action; it does not, by itself, prove that an agent run is active. Issue status also signals expectations: for example, agent-owned `in_progress` work is execution-backed, while user-owned `in_progress` represents human ownership. [doc/execution-semantics.md:57-65](), [doc/execution-semantics.md:78-113]()

Paperclip separately tracks issue structure, blocker dependencies, ownership, and execution. Parentage is not a blocker, and a successful run is not the same decision as completing the issue. For an issue to wait safely, the system needs a routable waiting path rather than prose alone. [doc/execution-semantics.md:13-20](), [doc/execution-semantics.md:115-134]()

Sources: [doc/execution-semantics.md:13-20](), [doc/execution-semantics.md:57-65](), [doc/execution-semantics.md:78-113](), [doc/execution-semantics.md:115-134]()

## From ownership to the next action

A practical way to investigate a task is to ask, in order: **Who is assigned? What status and blockers govern it? Is there an execution run or a durable wake? If execution stopped, what evidence and recovery action are recorded?** The orchestration entry point, `server/src/services/heartbeat.ts`, composes scheduling, dispatch, run control, lifecycle, and recovery responsibilities; the specific decisions are implemented in their narrower services. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

The diagram maps product concepts to code entities. It is an orientation map, not a claim that every task follows one synchronous path: scheduling, gating, completion, and recovery are distinct policies. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101](), [doc/execution-semantics.md:13-20]()

### Diagram: Task ownership and orchestration entities

```mermaid
flowchart LR
  User["User or board operator"] -->|"assigns"| Issue["issues: assigneeAgentId or assigneeUserId"]
  Issue -->|"has status and dependencies"| Policy["Issue status and blocker policy"]
  Policy -->|"may admit work"| Wake["agentWakeupRequests and scheduling"]
  Wake -->|"dispatches"| Heartbeat["server/src/services/heartbeat.ts"]
  Heartbeat -->|"creates or controls"| Run["heartbeatRuns"]
  Run -->|"result is assessed"| Finalizer["native-run-finalizer.ts"]
  Finalizer -->|"commits a status decision"| Decision["statusDecisions and statusDecisionEffects"]
  Run -->|"interruption is reconciled"| Recovery["server/src/services/recovery/service.ts"]
```

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101](), [server/src/services/native-runtime/native-run-finalizer.ts:14-65](), [server/src/services/recovery/service.ts:24-33](), [server/src/services/recovery/service.ts:65-89](), [doc/execution-semantics.md:57-65]()

### How the child pages fit together

The child pages divide the lifecycle by the policy question being answered: whether work has an owner and may start, whether it should be scheduled for later, how a result becomes a task decision, and how an interruption is handled. The heartbeat service registers dispatch and recovery work alongside separate completion, review, and scheduling work, illustrating why these are related but distinct concerns. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

| Policy question | Read next |
|---|---|
| Who owns the task, and may an execution start? | [Assignment, Checkout, and Execution Gates](#3.1) |
| How is future work represented and resumed? | [Scheduling, Routines, and Continuations](#3.2) |
| What turns a run result into a task disposition or human decision? | [Completion, Review, and Human Decisions](#3.3) |
| How is a stop verified, and what happens after interruption? | [Cancellation and Recovery](#3.4) |

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

## Child pages

### 3.1 Assignment, Checkout, and Execution Gates

Start here when the question is whether a task has the right owner and whether policy permits a run to execute. The assignment invariant is single-assignee; execution and issue status are separate concerns, so inspect both ownership and the relevant gate rather than inferring a live run from assignment alone. [doc/execution-semantics.md:57-76](), [doc/execution-semantics.md:78-113]()

For details, see [Assignment, Checkout, and Execution Gates](#3.1).

Sources: [doc/execution-semantics.md:57-76](), [doc/execution-semantics.md:78-113]()

### 3.2 Scheduling, Routines, and Continuations

Start here when work is eligible later, deferred, or needs a continuation. The heartbeat orchestration registers dispatch and recovery work separately from scheduling, so a queued or scheduled wake should be investigated as a durable admission path—not treated as proof that an execution run has started. [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

For details, see [Scheduling, Routines, and Continuations](#3.2).

Sources: [server/src/services/heartbeat.ts:1-17](), [server/src/services/heartbeat.ts:53-101]()

### 3.3 Completion, Review, and Human Decisions

Start here when an agent has returned a result but the task’s final status or next owner is unclear. The implementation separates run-result handling, status decisions, and review-related work; do not infer task completion from successful execution alone. [server/src/services/native-runtime/native-run-finalizer.ts:14-25](), [server/src/services/native-runtime/native-run-finalizer.ts:53-65]()

For details, see [Completion, Review, and Human Decisions](#3.3).

Sources: [server/src/services/native-runtime/native-run-finalizer.ts:14-25](), [server/src/services/native-runtime/native-run-finalizer.ts:53-65]()

### 3.4 Cancellation and Recovery

Start here when a run is interrupted, cancellation is pending, or a task appears stranded. Recovery considers run and task state and includes reconciliation paths; a retry acknowledgement alone should not be mistaken for evidence that execution resumed. [server/src/services/recovery/service.ts:24-33](), [maps/feature-map/recovery.md:7-10]()

For details, see [Cancellation and Recovery](#3.4).

Sources: [server/src/services/recovery/service.ts:24-33](), [maps/feature-map/recovery.md:7-10]()

## Tracing a stalled task

Use persisted ownership, status, run, wake, and recovery evidence to locate the decision boundary. If the issue is `blocked`, check that it has a routable wait—such as a blocker, pending interaction or linked approval, or a structured unblock descriptor. Prose that merely names an owner or action is not itself a routable wait. [doc/execution-semantics.md:115-134]()

Then follow the matching child page: admission and ownership in [Assignment, Checkout, and Execution Gates](#3.1); future eligibility in [Scheduling, Routines, and Continuations](#3.2); task disposition in [Completion, Review, and Human Decisions](#3.3); or stop evidence and repair in [Cancellation and Recovery](#3.4). The heartbeat orchestration service brings these work categories together, while recovery has its own service. [server/src/services/heartbeat.ts:1-17](), [server/src/services/recovery/service.ts:24-33]()

Sources: [doc/execution-semantics.md:115-134](), [server/src/services/heartbeat.ts:1-17](), [server/src/services/recovery/service.ts:24-33]()

---

