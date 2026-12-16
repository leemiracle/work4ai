<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · extra page Memory Workers and Locking · fetched 2026-11-19 -->

# Memory Workers and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/memory-takeover-trace.yml](.github/workflows/memory-takeover-trace.yml)
- [packages/memory-core/src/concurrency/crash-commit-child.ts](packages/memory-core/src/concurrency/crash-commit-child.ts)
- [packages/memory-core/src/concurrency/loop-crash-consistency.mjs](packages/memory-core/src/concurrency/loop-crash-consistency.mjs)
- [packages/memory-core/src/concurrency/loop-harness.mjs](packages/memory-core/src/concurrency/loop-harness.mjs)
- [packages/memory-core/src/concurrency/sigkill-takeover.test.ts](packages/memory-core/src/concurrency/sigkill-takeover.test.ts)
- [packages/memory-core/src/concurrency/takeover-trace.test-support.ts](packages/memory-core/src/concurrency/takeover-trace.test-support.ts)
- [packages/memory-core/src/concurrency/two-process-kit.test-support.ts](packages/memory-core/src/concurrency/two-process-kit.test-support.ts)
- [packages/memory-core/src/concurrency/two-process.test.ts](packages/memory-core/src/concurrency/two-process.test.ts)
- [packages/memory-core/src/concurrency/writer-child.ts](packages/memory-core/src/concurrency/writer-child.ts)
- [packages/memory-core/src/git/lock-scans.ts](packages/memory-core/src/git/lock-scans.ts)
- [packages/memory-core/src/git/no-auto-maintenance.ts](packages/memory-core/src/git/no-auto-maintenance.ts)
- [packages/memory-core/src/git/repo-lock-sweep-indeterminate.test.ts](packages/memory-core/src/git/repo-lock-sweep-indeterminate.test.ts)
- [packages/memory-core/src/git/repo-secret-staging.ts](packages/memory-core/src/git/repo-secret-staging.ts)
- [packages/memory-core/src/locks/lock-record.test.ts](packages/memory-core/src/locks/lock-record.test.ts)
- [packages/memory-core/src/locks/process-liveness.test-support.ts](packages/memory-core/src/locks/process-liveness.test-support.ts)
- [packages/memory-core/src/locks/subprocess-contention.test.ts](packages/memory-core/src/locks/subprocess-contention.test.ts)
- [packages/memory-core/src/locks/subprocess-worker.ts](packages/memory-core/src/locks/subprocess-worker.ts)
- [packages/omo-senpi/src/components/memory/facts-run-cleanup.ts](packages/omo-senpi/src/components/memory/facts-run-cleanup.ts)
- [packages/omo-senpi/src/components/memory/facts-run-prune.test-support.ts](packages/omo-senpi/src/components/memory/facts-run-prune.test-support.ts)
- [packages/omo-senpi/src/components/memory/facts-run-prune.ts](packages/omo-senpi/src/components/memory/facts-run-prune.ts)
- [packages/omo-senpi/src/components/memory/receipts-port.ts](packages/omo-senpi/src/components/memory/receipts-port.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/crash-driver.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/crash-driver.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/dream-audit-child.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/dream-audit-child.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/hold-lock.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/hold-lock.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/reflection-child.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/reflection-child.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-child.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-child.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-incomplete-outcome-then-fail.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-incomplete-outcome-then-fail.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-keepalive.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-keepalive.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-never-publishes.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-never-publishes.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-outcome-then-fail.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-outcome-then-fail.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-outcome-then-linger.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-outcome-then-linger.ts)
- [packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-taskkill.ts](packages/omo-senpi/src/components/memory/worker/__fixtures__/supervisor-taskkill.ts)
- [packages/omo-senpi/src/components/memory/worker/completion.test.ts](packages/omo-senpi/src/components/memory/worker/completion.test.ts)
- [packages/omo-senpi/src/components/memory/worker/completion.ts](packages/omo-senpi/src/components/memory/worker/completion.ts)
- [packages/omo-senpi/src/components/memory/worker/create-run-worktree.ts](packages/omo-senpi/src/components/memory/worker/create-run-worktree.ts)
- [packages/omo-senpi/src/components/memory/worker/dream-dispatch.integration.test.ts](packages/omo-senpi/src/components/memory/worker/dream-dispatch.integration.test.ts)
- [packages/omo-senpi/src/components/memory/worker/hold-lock-lifecycle.test.ts](packages/omo-senpi/src/components/memory/worker/hold-lock-lifecycle.test.ts)
- [packages/omo-senpi/src/components/memory/worker/memory-launch-preflight.test.ts](packages/omo-senpi/src/components/memory/worker/memory-launch-preflight.test.ts)
- [packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ic8.test.ts](packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ic8.test.ts)
- [packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.integration.test.ts](packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.integration.test.ts)
- [packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts](packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts)
- [packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts](packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts)
- [packages/omo-senpi/src/components/memory/worker/process-liveness.test-support.ts](packages/omo-senpi/src/components/memory/worker/process-liveness.test-support.ts)
- [packages/omo-senpi/src/components/memory/worker/run-artifacts.ts](packages/omo-senpi/src/components/memory/worker/run-artifacts.ts)
- [packages/omo-senpi/src/components/memory/worker/run-crash-recovery.e2e.test.ts](packages/omo-senpi/src/components/memory/worker/run-crash-recovery.e2e.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-cleanup.test.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-cleanup.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-crash.test.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-crash.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-git.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-git.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-settlement.test.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-settlement.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-settlement.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-settlement.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization-types.ts](packages/omo-senpi/src/components/memory/worker/run-finalization-types.ts)
- [packages/omo-senpi/src/components/memory/worker/run-finalization.ts](packages/omo-senpi/src/components/memory/worker/run-finalization.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation-prelaunch.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation-prelaunch.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation-sweep.test.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation-sweep.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation-sweep.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation-sweep.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation.test-support.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation.test-support.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts](packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts)
- [packages/omo-senpi/src/components/memory/worker/run-sentinel.test.ts](packages/omo-senpi/src/components/memory/worker/run-sentinel.test.ts)
- [packages/omo-senpi/src/components/memory/worker/run-sentinel.ts](packages/omo-senpi/src/components/memory/worker/run-sentinel.ts)
- [packages/omo-senpi/src/components/memory/worker/runner-execution.ts](packages/omo-senpi/src/components/memory/worker/runner-execution.ts)
- [packages/omo-senpi/src/components/memory/worker/runner-finalization.test.ts](packages/omo-senpi/src/components/memory/worker/runner-finalization.test.ts)
- [packages/omo-senpi/src/components/memory/worker/runner-types.ts](packages/omo-senpi/src/components/memory/worker/runner-types.ts)
- [packages/omo-senpi/src/components/memory/worker/runner.integration.test.ts](packages/omo-senpi/src/components/memory/worker/runner.integration.test.ts)
- [packages/omo-senpi/src/components/memory/worker/runner.test-support.ts](packages/omo-senpi/src/components/memory/worker/runner.test-support.ts)
- [packages/omo-senpi/src/components/memory/worker/runner.ts](packages/omo-senpi/src/components/memory/worker/runner.ts)
- [packages/omo-senpi/src/components/memory/worker/spawn-payload.test.ts](packages/omo-senpi/src/components/memory/worker/spawn-payload.test.ts)
- [packages/omo-senpi/src/components/memory/worker/spawn-supervisor.test.ts](packages/omo-senpi/src/components/memory/worker/spawn-supervisor.test.ts)
- [packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts](packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts)
- [packages/omo-senpi/src/components/memory/worker/supervisor-process-identity.test.ts](packages/omo-senpi/src/components/memory/worker/supervisor-process-identity.test.ts)
- [packages/omo-senpi/src/components/memory/worker/supervisor-process-identity.ts](packages/omo-senpi/src/components/memory/worker/supervisor-process-identity.ts)
- [packages/omo-senpi/src/components/memory/worker/supervisor-test-signals.ts](packages/omo-senpi/src/components/memory/worker/supervisor-test-signals.ts)
- [script/takeover-trace-summary.ts](script/takeover-trace-summary.ts)

</details>



## Purpose and Scope

This page describes the Senpi memory worker path for reflection and dream runs: model resolution and preflight, subprocess launch and supervision, run reconciliation and finalization, and the locking and maintenance concerns visible in the supplied implementation. It also covers what the tests establish about worker cleanup and dead-owner recovery. [packages/omo-senpi/src/components/memory/worker/runner.ts:55-103]()[packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:38-110]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-97]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:94-130]()

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`, `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`, `packages/memory-core/src/concurrency/sigkill-takeover.test.ts`

---

## Memory Worker Subsystem Architecture Overview

`SenpiSubprocessRunner.launch` loads configuration, resolves agent-specific reflection settings and a model, then chooses a launch route and delegates execution to `executeReflectionRun`. The runner settles ordinary execution results or publishes results that have already been finalized. [packages/omo-senpi/src/components/memory/worker/runner.ts:68-104]()

The worker launch path records run metadata in `ledger.json` and `launch.json`, then starts a detached supervisor process. The supervisor launches a bootstrap process, which in turn launches the model child. The bootstrap persists the child exit record; the supervisor publishes the run outcome. [packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:113-172]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:49-106]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:113-178]()

Reconciliation scans run directories, checks for terminal artifacts and matching outcomes, and decides whether to finalize, wait, abandon, or quarantine a run. It also performs temporary-artifact and orphan sweeps. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-97]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:123-149]()

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`, `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`

### Worker lifecycle at a glance

The diagram maps user-facing worker stages to the implementation’s function and file names. [packages/omo-senpi/src/components/memory/worker/runner.ts:68-104]()[packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:38-110]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:49-106]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-97]()

**Diagram: Reflection and dream worker lifecycle**

```mermaid
flowchart TD
  Runner["SenpiSubprocessRunner.launch"]
  Resolve["resolveReflectionModel"]
  Execute["executeReflectionRun"]
  Spawn["runReflectionChild"]
  Supervisor["runSupervisor"]
  Bootstrap["runChildBootstrap"]
  Child["model child"]
  Reconcile["reconcileReflectionRuns"]
  Finalize["finalizeRecordedOutcome"]

  Runner --> Resolve
  Resolve --> Execute
  Execute --> Spawn
  Spawn --> Supervisor
  Supervisor --> Bootstrap
  Bootstrap --> Child
  Child --> Bootstrap
  Bootstrap --> Supervisor
  Supervisor --> Reconcile
  Reconcile --> Finalize
```

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`, `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`

---

## Key Components and Data Flow

### 1. Model Preflight

`preflightMemoryModels` is the worker model-availability preflight entry point, as shown by its tests. A child-visible catalog filters candidate models while preserving their order. If the catalog omits all candidates, preflight returns an `unavailable` result that keeps reactive attempts available and emits a warning rather than failing closed. [packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts:58-77]()[packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts:102-120]()

The tests also demonstrate that model visibility can depend on whether extensions are loaded, and that preflight caches a successful probe for the same launcher and configuration mtime. A negative result is not treated as a permanent denial: after the negative cache TTL expires, preflight probes again and can observe newly available credentials. [packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts:79-100]()[packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts:148-175]()

`SenpiSubprocessRunner.launch` resolves a reflection model from the configured category, loaded configuration, model registry, and optional session model. A `category_unavailable` result is settled as a failed run before execution begins. [packages/omo-senpi/src/components/memory/worker/runner.ts:68-88]()

**Diagram: Model preflight and worker model resolution**

```mermaid
flowchart TD
  Candidates["MemoryModelChain candidates"]
  Preflight["preflightMemoryModels"]
  Catalog["Child-visible model catalog"]
  Filtered["Filtered candidates"]
  Unavailable["Unavailable: preserve reactive attempts and warn"]
  Runner["SenpiSubprocessRunner.launch"]
  Resolve["resolveReflectionModel"]
  Route["chooseLaunchRoute"]
  Execute["executeReflectionRun"]

  Candidates --> Preflight
  Preflight --> Catalog
  Catalog --> Filtered
  Catalog --> Unavailable
  Filtered --> Runner
  Unavailable --> Runner
  Runner --> Resolve
  Resolve --> Route
  Route --> Execute
```

Sources: `packages/omo-senpi/src/components/memory/worker/model-preflight.test.ts`, `packages/omo-senpi/src/components/memory/worker/runner.ts`

---

### 2. Spawn Supervisor

`runReflectionChild` validates the termination grace and output limit, prepares the spawn arguments through the configured sandbox, and requires run metadata. It rejects a non-positive or non-finite hard deadline before handing off to `runSupervisedChild`. [packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:38-60]()

`runSupervisedChild` creates the run directory with mode `0o700`, derives stdout and stderr log paths, and writes a versioned launch manifest and run ledger atomically. The ledger carries run and attempt metadata, model and deadline information, merge policy, worktree identity, and launcher details. The supervisor is spawned detached with hidden Windows window behavior and is unreferenced by the parent. [packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:113-172]()

The supervisor’s bootstrap reads `launch.json` only after receiving a release signal, then spawns the model child with the recorded command, arguments, working directory, and environment. It schedules a graceful deadline and a later hard deadline. On child completion, it atomically writes `child-exit.json` with the run ID, attempt, exit status, finish time, and timeout flag before reporting status to the supervisor. [packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:34-39]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:49-106]()

**Diagram: Durable supervised child launch**

```mermaid
sequenceDiagram
  participant Runner as "SenpiSubprocessRunner"
  participant Spawn as "runReflectionChild"
  participant Supervisor as "runSupervisor"
  participant Bootstrap as "runChildBootstrap"
  participant Model as "model child"
  participant Files as "ledger.json / launch.json / child-exit.json"

  Runner->>Spawn: "execute reflection or dream run"
  Spawn->>Files: "atomic ledger.json and launch.json"
  Spawn->>Supervisor: "spawn detached supervisor"
  Supervisor->>Files: "record supervisor pid and process identity"
  Supervisor->>Bootstrap: "spawn bootstrap"
  Bootstrap->>Model: "spawn manifest command"
  Bootstrap->>Model: "deadline signal, then hard termination if needed"
  Model-->>Bootstrap: "exit status"
  Bootstrap->>Files: "atomic child-exit.json"
  Bootstrap-->>Supervisor: "child status"
  Supervisor-->>Spawn: "publish durable run outcome"
```

Sources: `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`

---

### 3. Run Reconciliation and Finalization

`reconcileReflectionRuns` builds a context with defaults for time and hostname, runs prelaunch reconciliation, sweeps stranded temporary files, and scans the identity’s `reflection/runs` directory. It skips a retired generation during that pass, backfills receipts for runs already marked final, abandoned, or quarantined, and attempts reconciliation for runs with a readable ledger. It then sweeps reflection-run orphans. If configured to defer on scheduler contention, a `LockContentionError` produces an empty result rather than propagating the contention. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-97]()

For an individual run, a matching `outcome.json` is finalized as a recovered outcome. A run still marked `launching` before its hard deadline is left alone. Otherwise reconciliation classifies the supervisor process; when it is alive or unknown, it waits for the outcome until the ledger deadline and re-reads the ledger and outcome. If the supervisor is absent or unknown after that wait, it abandons the reservation; if it is dead, reconciliation follows the dead-supervisor path. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:123-149]()

Terminal-claim unrecoverability is handled separately: the caller reads active reservation state and invokes `quarantineRun` with the `terminal_claim_unrecoverable` reason. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:99-112]()

The integration tests demonstrate recovery of an orphaned successful dream: reconciliation merges its worktree, clears the active reservation, advances the reflection journal, writes a completion record, and publishes `final.json`. They also show that a stale attempt-one outcome does not settle an active attempt-two run. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:71-101]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:103-136]()

**Diagram: Reconciliation decisions**

```mermaid
flowchart TD
  Start["reconcileReflectionRuns"]
  Prelaunch["reconcilePrelaunch"]
  Temp["sweepStrandedRunTemporaries"]
  Scan["Scan reflection/runs"]
  Terminal["final.json / abandoned.json / quarantined.json exists?"]
  Receipt["backfillRunReceipt"]
  Ledger["Read and parse ledger.json"]
  Outcome["Matching outcome.json?"]
  Launching["launching before hardDeadlineAt?"]
  Process["classifyRunProcess"]
  Wait["waitForRunSentinel until ledger.deadlineAt"]
  Finalize["finalizeRecordedOutcome"]
  Abandon["abandonReservationRun"]
  Dead["reconcileDeadSupervisor"]
  Orphan["sweepReflectionRunOrphans"]

  Start --> Prelaunch
  Prelaunch --> Temp
  Temp --> Scan
  Scan --> Terminal
  Terminal -->|"yes"| Receipt
  Terminal -->|"no"| Ledger
  Ledger --> Outcome
  Outcome -->|"yes"| Finalize
  Outcome -->|"no"| Launching
  Launching -->|"yes"| Scan
  Launching -->|"no"| Process
  Process -->|"alive or unknown"| Wait
  Process -->|"dead"| Dead
  Wait -->|"matching outcome"| Finalize
  Wait -->|"absent or unknown supervisor"| Abandon
  Wait -->|"dead supervisor"| Dead
  Receipt --> Orphan
  Finalize --> Orphan
  Abandon --> Orphan
  Dead --> Orphan
```

Sources: `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts`

---

### 4. Lock Acquisition and Dead-Owner Reclaim

The supplied reconciliation implementation accepts an optional `withWriterLock` callback and imports `LockContentionError`. It also has a `deferOnSchedulerContention` option: when enabled, scheduler contention is converted into an empty reconciliation result. The tests verify that this deferral leaves reservation state unchanged while the scheduler lock is held, and that a later reconciliation can proceed after the lock is released. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:37-54]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:91-96]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:44-69]()

The memory-core concurrency test exercises a real multi-process writer takeover. It waits until the holder owns the shared lock, sends `SIGKILL`, verifies that the lock record identifies the holder, and probes until `isLockOwnerProvenDead` proves the owner dead. Only then does the survivor proceed with recovery commits; the test checks repository integrity and a linear commit history. [packages/memory-core/src/concurrency/sigkill-takeover.test.ts:53-64]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:94-130]()

This establishes the tested safety property: takeover follows proof of dead ownership rather than merely observing that the parent process reaped a child. The supplied excerpt does not include the implementation of `acquireLock`, the candidate/dead-owner sweeps, or the lock-record protocol, so their internal algorithms are not specified here. [packages/memory-core/src/concurrency/sigkill-takeover.test.ts:53-64]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:108-128]()

**Diagram: Tested dead-owner takeover path**

```mermaid
sequenceDiagram
  participant Holder as "holder writer"
  participant Lock as "memory writer lock record"
  participant Survivor as "survivor writer"
  participant Test as "SIGKILL takeover test"

  Holder->>Lock: "acquire shared lock"
  Test->>Holder: "wait for kill-ready"
  Test->>Holder: "SIGKILL"
  Test->>Lock: "read memoryWriterLockPath and parseLockRecord"
  Test->>Test: "probe isLockOwnerProvenDead"
  Test-->>Survivor: "begin-recovery after death proof"
  Survivor->>Lock: "take over and commit remaining work"
  Test->>Test: "assert repository integrity and linear commits"
```

Sources: `packages/memory-core/src/concurrency/sigkill-takeover.test.ts`

---

### 5. Health Monitoring and Remediation

`SenpiSubprocessRunner` has per-session guards for category-unavailable and health warnings. When model resolution returns `category_unavailable`, it builds a failure detail that can include missing provider names, invokes category-unavailable notification handling, and settles the run as failed. The runner passes the health warning guard into settlement and finalized-result publication. [packages/omo-senpi/src/components/memory/worker/runner.ts:44-60]()[packages/omo-senpi/src/components/memory/worker/runner.ts:68-88]()[packages/omo-senpi/src/components/memory/worker/runner.ts:129-156]()

The supplied source excerpt does not show the health-record schema or remediation-policy implementation. Accordingly, this page does not infer failure-streak calculations or specific user-facing remediation rules. [packages/omo-senpi/src/components/memory/worker/runner.ts:44-60]()[packages/omo-senpi/src/components/memory/worker/runner.ts:129-156]()

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`

---

### 6. Journal Sweeping and Orphan Cleanup

Each reconciliation pass calls `sweepStrandedRunTemporaries` once for the reflection completions directory and once for each run directory. It also calls `sweepReflectionRunOrphans` after processing the run directory. The function names and call sites establish that temporary and orphan cleanup are part of reconciliation, but the supplied excerpt does not expose sweep thresholds or the full orphan-removal policy. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:67-92]()

For finalized, abandoned, or quarantined run directories, reconciliation attempts receipt backfill before continuing to the next directory. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:79-84]()

Sources: `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`

---

## Detailed Process Liveness Checks and Identity Matching

The test-support liveness utilities account for platform differences. On Linux, `pidAlive` treats a zombie process as not alive by inspecting `/proc/<pid>/stat`; otherwise it uses signal `0`, treating `ESRCH` as absence and other errors such as `EPERM` as evidence that the process exists. [packages/omo-senpi/src/components/memory/worker/process-liveness.test-support.ts:34-54]()

`captureIdentity` snapshots a PID and command line, while `identityMatches` compares the current command line with that snapshot. `pidTerminalWithin` polls until the identity no longer matches or the PID is no longer alive. The tests’ `probeUntil` helper is explicitly bounded and intended for conditions involving foreign processes or files where OS events may be unreliable. [packages/omo-senpi/src/components/memory/worker/process-liveness.test-support.ts:72-103]()

The supervisor records process start identity for both its own PID and the bootstrap child PID in the run ledger. This supplements PID liveness with process identity during recovery. [packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:113-123]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:172-177]()

Sources: `packages/omo-senpi/src/components/memory/worker/process-liveness.test-support.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`

---

## Natural Language to Code Entity Mapping Diagrams

### Memory worker stages mapped to code entities

This diagram connects the named worker responsibilities to their implementation symbols so that each stage can be located by searching for its function or file name. [packages/omo-senpi/src/components/memory/worker/runner.ts:68-104]()[packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:38-60]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:49-106]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-97]()

```mermaid
flowchart LR
  User["Reflection or dream worker run"]
  Model["Model choice: resolveReflectionModel"]
  Launch["Spawn: runReflectionChild"]
  Supervise["Process supervision: runSupervisor"]
  Bootstrap["Child lifecycle: runChildBootstrap"]
  Recover["Crash recovery: reconcileReflectionRuns"]
  Settle["Outcome finalization: finalizeRecordedOutcome"]

  User --> Model
  Model --> Launch
  Launch --> Supervise
  Supervise --> Bootstrap
  Bootstrap --> Recover
  Recover --> Settle
```

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`, `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`

### Lock contention and takeover mapped to code entities

This diagram maps scheduler contention and tested dead-owner recovery to the relevant lock and reconciliation symbols. It distinguishes the reconciliation contention behavior from the separate real-process takeover test. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:37-54]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:91-96]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:44-69]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:53-64]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:108-128]()

```mermaid
flowchart TD
  Scheduler["Reflection scheduler lock"]
  Reconcile["reconcileReflectionRuns"]
  Contention["LockContentionError"]
  Defer["deferOnSchedulerContention returns empty results"]
  WriterLock["memoryWriterLockPath"]
  Record["parseLockRecord"]
  DeathProof["isLockOwnerProvenDead"]
  Survivor["survivor writer recovery commits"]

  Scheduler --> Reconcile
  Reconcile --> Contention
  Contention --> Defer
  WriterLock --> Record
  Record --> DeathProof
  DeathProof --> Survivor
```

Sources: `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts`, `packages/memory-core/src/concurrency/sigkill-takeover.test.ts`

---

## Summary

The memory worker path resolves a model and launch route, starts a detached supervisor, and persists run metadata and child exit information so that outcomes can be inspected after process failure. [packages/omo-senpi/src/components/memory/worker/runner.ts:68-104]()[packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts:113-172]()[packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts:49-106]()

`reconcileReflectionRuns` provides the recovery entry point: it scans run artifacts, validates outcomes against ledgers, waits for live supervisors where appropriate, and routes terminal states through finalization, abandonment, or quarantine. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:59-112]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts:123-149]()

The supplied tests verify scheduler-contention deferral, successful orphaned-run recovery, retry protection against stale outcomes, and real-process lock takeover after proof that the recorded owner is dead. [packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:44-69]()[packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts:71-136]()[packages/memory-core/src/concurrency/sigkill-takeover.test.ts:94-130]()

Sources: `packages/omo-senpi/src/components/memory/worker/runner.ts`, `packages/omo-senpi/src/components/memory/worker/spawn-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/memory-run-supervisor.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.ts`, `packages/omo-senpi/src/components/memory/worker/run-reconciliation.test.ts`, `packages/memory-core/src/concurrency/sigkill-takeover.test.ts`

---

