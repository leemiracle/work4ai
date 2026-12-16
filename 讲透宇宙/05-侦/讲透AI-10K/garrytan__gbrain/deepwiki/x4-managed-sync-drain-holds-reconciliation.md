<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page Managed Sync Drain, Holds & Reconciliation · fetched 2026-11-19 -->

# Managed Sync Drain, Holds & Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/canonical-reconciliation.md](docs/architecture/key-files/canonical-reconciliation.md)
- [docs/guides/concurrent-writes.md](docs/guides/concurrent-writes.md)
- [scripts/bench/sync-convergence-seeded.ts](scripts/bench/sync-convergence-seeded.ts)
- [src/commands/doctor/checks/maintenance-drift.ts](src/commands/doctor/checks/maintenance-drift.ts)
- [src/commands/doctor/checks/persistence-compaction.ts](src/commands/doctor/checks/persistence-compaction.ts)
- [src/commands/doctor/checks/unbound-source.ts](src/commands/doctor/checks/unbound-source.ts)
- [src/commands/source-reconcile.ts](src/commands/source-reconcile.ts)
- [src/commands/sync-delegate.ts](src/commands/sync-delegate.ts)
- [src/commands/sync/args.ts](src/commands/sync/args.ts)
- [src/commands/sync/perform.ts](src/commands/sync/perform.ts)
- [src/commands/sync/run.ts](src/commands/sync/run.ts)
- [src/core/context/sync-ipc.ts](src/core/context/sync-ipc.ts)
- [src/core/error-catalogue.ts](src/core/error-catalogue.ts)
- [src/core/persistence/bounded-reads.ts](src/core/persistence/bounded-reads.ts)
- [src/core/persistence/compaction-pass.ts](src/core/persistence/compaction-pass.ts)
- [src/core/persistence/drift-conflicts.ts](src/core/persistence/drift-conflicts.ts)
- [src/core/persistence/embedding-noop-settle.ts](src/core/persistence/embedding-noop-settle.ts)
- [src/core/persistence/mirror-read-only.ts](src/core/persistence/mirror-read-only.ts)
- [src/core/persistence/reconcile-audit.ts](src/core/persistence/reconcile-audit.ts)
- [src/core/persistence/reconcile-backup.ts](src/core/persistence/reconcile-backup.ts)
- [src/core/persistence/reconcile-merge.ts](src/core/persistence/reconcile-merge.ts)
- [src/core/persistence/reconcile-prepare.ts](src/core/persistence/reconcile-prepare.ts)
- [src/core/persistence/reconcile-state.ts](src/core/persistence/reconcile-state.ts)
- [src/core/persistence/reconcile.ts](src/core/persistence/reconcile.ts)
- [src/core/persistence/sync-administration.ts](src/core/persistence/sync-administration.ts)
- [src/core/persistence/sync-blobs.ts](src/core/persistence/sync-blobs.ts)
- [src/core/persistence/sync-drain.ts](src/core/persistence/sync-drain.ts)
- [src/core/persistence/sync-group.ts](src/core/persistence/sync-group.ts)
- [src/core/persistence/sync-lanes.ts](src/core/persistence/sync-lanes.ts)
- [src/core/persistence/sync-prescreen.ts](src/core/persistence/sync-prescreen.ts)
- [src/core/persistence/sync-waivers.ts](src/core/persistence/sync-waivers.ts)
- [src/core/persistence/sync-window.ts](src/core/persistence/sync-window.ts)
- [src/core/persistence/sync-wire.ts](src/core/persistence/sync-wire.ts)
- [src/core/persistence/unbound-pages.ts](src/core/persistence/unbound-pages.ts)
- [src/core/pglite-engine/checkpoint-guard.ts](src/core/pglite-engine/checkpoint-guard.ts)
- [src/core/repair/file-drift.ts](src/core/repair/file-drift.ts)
- [src/core/repair/keep-db-policy.ts](src/core/repair/keep-db-policy.ts)
- [src/core/serve-sync-runner.ts](src/core/serve-sync-runner.ts)
- [test/context/sync-ipc-validation.test.ts](test/context/sync-ipc-validation.test.ts)
- [test/doctor-persistence-compaction.test.ts](test/doctor-persistence-compaction.test.ts)
- [test/e2e/keep-db-pass-admission-postgres.test.ts](test/e2e/keep-db-pass-admission-postgres.test.ts)
- [test/e2e/reconcile-private-hold-7897-postgres.test.ts](test/e2e/reconcile-private-hold-7897-postgres.test.ts)
- [test/e2e/segmented-switch-off-write-role.test.ts](test/e2e/segmented-switch-off-write-role.test.ts)
- [test/e2e/sync-convergence-seeded-6712-postgres.test.ts](test/e2e/sync-convergence-seeded-6712-postgres.test.ts)
- [test/export-publication-native.test.ts](test/export-publication-native.test.ts)
- [test/file-drift-bulk-reconcile.test.ts](test/file-drift-bulk-reconcile.test.ts)
- [test/fixtures/pglite-autocommit-wal-worker.ts](test/fixtures/pglite-autocommit-wal-worker.ts)
- [test/hold-action-chain-6712.test.ts](test/hold-action-chain-6712.test.ts)
- [test/keep-db-consumer-retired.test.ts](test/keep-db-consumer-retired.test.ts)
- [test/keep-db-pass-admission.test.ts](test/keep-db-pass-admission.test.ts)
- [test/maintenance-file-drift-6643.test.ts](test/maintenance-file-drift-6643.test.ts)
- [test/managed-sync-lanes.test.ts](test/managed-sync-lanes.test.ts)
- [test/managed-sync-pinned-reads.test.ts](test/managed-sync-pinned-reads.test.ts)
- [test/page-purge-journal-timeout-6511.test.ts](test/page-purge-journal-timeout-6511.test.ts)
- [test/persistence-bounded-read-session.test.ts](test/persistence-bounded-read-session.test.ts)
- [test/persistence-bounded-reads.test.ts](test/persistence-bounded-reads.test.ts)
- [test/persistence-drain-latency.serial.test.ts](test/persistence-drain-latency.serial.test.ts)
- [test/persistence-embedding-noop-settle.test.ts](test/persistence-embedding-noop-settle.test.ts)
- [test/persistence-file-import.test.ts](test/persistence-file-import.test.ts)
- [test/persistence-maintenance-yield.test.ts](test/persistence-maintenance-yield.test.ts)
- [test/persistence-managed-sync.test.ts](test/persistence-managed-sync.test.ts)
- [test/persistence-reconcile-additive-5974.test.ts](test/persistence-reconcile-additive-5974.test.ts)
- [test/persistence-reconcile-git-dirty-6138.test.ts](test/persistence-reconcile-git-dirty-6138.test.ts)
- [test/persistence-reconcile.test.ts](test/persistence-reconcile.test.ts)
- [test/persistence-sync-failures.serial.test.ts](test/persistence-sync-failures.serial.test.ts)
- [test/persistence-sync-options.serial.test.ts](test/persistence-sync-options.serial.test.ts)
- [test/persistence-sync-origin-native.test.ts](test/persistence-sync-origin-native.test.ts)
- [test/persistence-sync-stdio-owner.test.ts](test/persistence-sync-stdio-owner.test.ts)
- [test/pglite-checkpoint-guard.test.ts](test/pglite-checkpoint-guard.test.ts)
- [test/receipt-compaction-newest-sync-gbra130.test.ts](test/receipt-compaction-newest-sync-gbra130.test.ts)
- [test/reconcile-audit.test.ts](test/reconcile-audit.test.ts)
- [test/reconcile-private-hold-7897.test.ts](test/reconcile-private-hold-7897.test.ts)
- [test/reconcile-stored-type-5521.test.ts](test/reconcile-stored-type-5521.test.ts)
- [test/reconcile-unbound-collision.test.ts](test/reconcile-unbound-collision.test.ts)
- [test/repair-fences-during-catchup.test.ts](test/repair-fences-during-catchup.test.ts)
- [test/repair-file-drift-held-window-gbra133.test.ts](test/repair-file-drift-held-window-gbra133.test.ts)
- [test/repair-managed-sync-orphans.test.ts](test/repair-managed-sync-orphans.test.ts)
- [test/sources-mirror-read-only.test.ts](test/sources-mirror-read-only.test.ts)
- [test/sync-blobs-pinned-order.test.ts](test/sync-blobs-pinned-order.test.ts)
- [test/sync-convergence-seeded-6712.test.ts](test/sync-convergence-seeded-6712.test.ts)
- [test/sync-delegate-ladder.test.ts](test/sync-delegate-ladder.test.ts)
- [test/sync-delegated-options-6696.serial.test.ts](test/sync-delegated-options-6696.serial.test.ts)
- [test/sync-drain-claims.test.ts](test/sync-drain-claims.test.ts)
- [test/sync-full-untracked-import-5459.test.ts](test/sync-full-untracked-import-5459.test.ts)
- [test/sync-holds-wave-gbra133.test.ts](test/sync-holds-wave-gbra133.test.ts)
- [test/sync-owner-lane-processing-6696.test.ts](test/sync-owner-lane-processing-6696.test.ts)
- [test/sync-prescreen-both-delta-6712.test.ts](test/sync-prescreen-both-delta-6712.test.ts)
- [test/sync-prescreen-drift-6712.test.ts](test/sync-prescreen-drift-6712.test.ts)
- [test/sync-status-unblock.test.ts](test/sync-status-unblock.test.ts)
- [test/sync-waiver-budget.test.ts](test/sync-waiver-budget.test.ts)
- [test/sync-waiver-run-imports.test.ts](test/sync-waiver-run-imports.test.ts)
- [test/unbound-pages-6670.test.ts](test/unbound-pages-6670.test.ts)
- [test/unbound-source-6536.test.ts](test/unbound-source-6536.test.ts)

</details>



## Purpose and Scope

This section documents the managed-sync execution engine in `gbrain`, implemented across `src/core/persistence/` and `src/commands/sync/`. The managed sync system handles high-throughput, crash-resumable synchronization of Git repositories or local folder sources into the brain's data store. It covers the end-to-end pipeline: level-triggered pass discovery, semantic screening and preparation, bulk groups and execution lanes, the admit-ahead sliding window, drain outcomes and stall detection, sync holds and waivers, canonical reconciliation, and automated file repair.

---

## 1. Discovery & Prepare/Screen Pipeline

The managed sync engine operates via a level-triggered pass architecture (`src/core/persistence/sync-pass-run.ts`, `src/core/persistence/sync-pass.ts`) [src/core/persistence/sync-pass-run.ts:1-15](). Under the source's drain lease, the engine pins the target commit (`HEAD`), determines the pass kind (`idle`, `hold_only`, or `full`), and executes bounded evaluation rounds [src/core/persistence/sync-pass-run.ts:8-14]().

Discovery reads the committed tree (`T`), index (`X`), working tree untracked files (`U`), and database state (`I⋈P` pages, holds `H`, open requests `U_db`, and deletion markers) concurrently or inside bounded repeatable read transactions [src/core/persistence/sync-pass.ts:8-15]().

```mermaid
graph TD
    subgraph "Level-Triggered Discovery Space"
      A["syncPassKind"] --> B["readShadowLevel"]
      B --> C["ManagedSyncContext"]
    end
    subgraph "Preparation & Screening Space"
      C --> D["sync-prepare.ts:prepareManagedSyncMutation"]
      D --> E["screenImportContent"]
      E --> F["importFromContent"]
    end
    C -->|"shadow level delta"| D
    F -->|"PreparedMutation"| G["coordinator.ts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
*Figure 1: Level-Triggered Discovery to Preparation Pipeline Flow (`sync-pass-run.ts`, `sync-pass.ts`, `sync-prepare.ts`)*

Sources: [src/core/persistence/sync-pass-run.ts:1-15](), [src/core/persistence/sync-pass.ts:1-16](), [src/core/persistence/sync-prepare.ts:57-100]()

---

## 2. Bulk Groups, Lanes & The Admit-Ahead Window

To maximize throughput without overwhelming SQLite or PostgreSQL connection limits, managed sync groups consecutive operations into bulk publication batches (`PAGE_BATCH_GROUP_MAX = 8`) [src/core/persistence/group-publish.ts:75-75]().

Execution lanes (`src/core/persistence/sync-lanes.ts`) manage parallel transaction streams for distinct worktrees. During a live pass, candidates are admitted in batches of up to 10,000 (`PASS_BATCH_MAX`) across at most four rounds (`PASS_MAX_ROUNDS = 4`) before stopping as `not_converged` [src/core/persistence/sync-pass-run.ts:66-70](). The admit-ahead sliding window (`src/core/persistence/sync-window.ts`) controls concurrency, tracking group dependencies and predecessor failure states [src/core/persistence/group-publish.ts:40-41]().

```mermaid
graph TD
    subgraph "Bulk & Lane Orchestration"
      H["sync-group.ts:resolveBulkSettings"] --> I["sync-lanes.ts:laneClaim"]
      I --> J["group-publish.ts:PAGE_BATCH_GROUP_MAX"]
      J --> K["sync-window.ts:windowPredecessor"]
    end
    subgraph "Pass Execution Loop"
      K --> L["sync-pass-run.ts:PASS_BATCH_MAX"]
      L --> M["BrainEngine.executeRaw"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class H,I,J,K,L,M default;
```
*Figure 2: Bulk Groups and Pass Lanes Architecture (`sync-group.ts`, `sync-lanes.ts`, `sync-pass-run.ts`)*

Sources: [src/core/persistence/sync-pass-run.ts:66-72](), [src/core/persistence/group-publish.ts:75-92](), [src/core/persistence/sync-lanes.ts:1-20](), [src/core/persistence/sync-window.ts:1-30]()

---

## 3. Drain Outcomes, Stalls & Error Models

The managed sync drain (`src/core/persistence/sync-drain.ts`) executes a synchronization run to completion or until a terminal condition is reached [src/core/persistence/sync-drain.ts:1-13]().

### Drain Outcomes & Pass Endings
Every drain concludes with an outcome defined by `DrainOutcome` [src/core/persistence/sync-drain.ts:31-31]():
* `synced`: All discovered changes were successfully prepared, published, and reconciled.
* `resumable`: The sync stopped due to a transient condition (deadline, soft timeout, connection drop, or lane contention) but can be resumed from its current cursor.
* `blocked`: A hard validation failure or systemic refusal halted progress.

### Stop Reasons
`DrainStopReason` enumerates why a drain ended short of completion [src/core/persistence/sync-drain.ts:33-48]():

| Reason Code | Description | Source |
| :--- | :--- | :--- |
| `deadline` | Wall-clock or run timeout exceeded. | [src/core/persistence/sync-drain.ts:33]() |
| `drain_stalled` | No progress detected for the duration of the no-progress window. | [src/core/persistence/sync-drain.ts:33]() |
| `database_contention` | Database-level contention prevented progress. | [src/core/persistence/sync-drain.ts:33]() |
| `recovery_required` | A recovery operation is needed. | [src/core/persistence/sync-drain.ts:33]() |
| `owner_unavailable` | The sync owner process is not available. | [src/core/persistence/sync-drain.ts:33]() |
| `unexpected_file_bytes` | File content changed unexpectedly. | [src/core/persistence/sync-drain.ts:33]() |
| `unexpected_staging_bytes` | Staging content changed unexpectedly. | [src/core/persistence/sync-drain.ts:33]() |
| `blocked_by_failures` | Progress is blocked by existing failures. | [src/core/persistence/sync-drain.ts:33]() |
| `preparation_abandoned` | A preparation this process owned outran its budget and allowance. | [src/core/persistence/sync-drain.ts:35-36]() |
| `preparation_systemic` | The run's breaker tripped on `preparation_stalled` receipts. | [src/core/persistence/sync-drain.ts:37]() |
| `write_capacity` | The sync's next admission was refused for the whole no-progress window because other requests held the writer's outstanding-request cap. | [src/core/persistence/sync-drain.ts:38-39]() |
| `connection_lost` | The database connection dropped `CONNECTION_STRIKES` times in a row with no page committed. | [src/core/persistence/sync-drain.ts:40-41]() |
| `capacity_paused` | A cumulative write cap or background pause line refused the next admission. | [src/core/persistence/sync-drain.ts:42]() |
| `drain_lease_held` | Another drainer holds the source's drain lease. | [src/core/persistence/sync-drain.ts:43]() |
| `not_converged` | The live pass did not converge. | [src/core/persistence/sync-drain.ts:45]() |
| `admission_paused` | Admission was paused. | [src/core/persistence/sync-drain.ts:45]() |
| `grant_scope` | Grant scope issues. | [src/core/persistence/sync-drain.ts:45]() |
| `reconcile_host_required` | Reconciliation requires a host. | [src/core/persistence/sync-drain.ts:45]() |
| `reconcile_read_incomplete` | Reconciliation read was incomplete. | [src/core/persistence/sync-drain.ts:45]() |

Sources: [src/core/persistence/sync-drain.ts:1-48]()

---

## 4. Sync Holds, Retries & Waivers

When content cannot be parsed or fails deterministic screening (e.g., malformed frontmatter, slug conflicts, oversized files), gbrain writes a Git sync hold (`src/core/persistence/sync-holds.ts`) rather than failing the entire synchronization pass [src/core/persistence/sync-holds.ts:1-34]().

### Hold Structures and Metadata
Holds are stored using an `op_checkpoints` row per hold (`sync-hold`, with fingerprint `source:incarnation:path`) and durable failure records managed via `src/core/persistence/sync-failures.ts` [docs/architecture/key-files/managed-sync-bookkeeping.md:12-16](). Orphaned cursors and historical records are cleaned via `src/core/persistence/managed-sync-orphans.ts` [docs/architecture/key-files/managed-sync-bookkeeping.md:14-15]().

### Sync Waivers
The `sync-waivers.ts` module implements no-op screens for frozen managed-sync entries [src/core/persistence/sync-waivers.ts:1-7](). An entry whose publication would change nothing advances the cursor without an admission. This decision commits in one transaction that takes the page guard and then the cursor row, re-reads the page, and refuses while any unfinished request names the page, ensuring a waiver never overtakes queued work [src/core/persistence/sync-waivers.ts:4-7]().

The `raceSyncBudget` function [src/core/persistence/sync-waivers.ts:83-93]() is used to race a sync preparation against a budget and the run's signal. If the budget is exceeded, it rejects with `SyncPreparationBudgetExceeded`, causing the caller to fail open (nothing is waived).

Sources: [src/core/persistence/sync-holds.ts:1-34](), [docs/architecture/key-files/managed-sync-bookkeeping.md:1-16](), [src/core/persistence/sync-waivers.ts:1-93]()

---

## 5. Canonical Reconciliation & File Repair

When sources drift or files are modified outside the normal sync lifecycle, the canonical reconciliation layer (`src/core/persistence/reconcile*.ts`) and file repair subsystem restore consistency [docs/architecture/key-files/canonical-reconciliation.md:1-10]().

### Reconciliation Process
The reconciliation engine (`src/core/persistence/reconcile.ts`, `src/core/persistence/reconcile-state.ts`, `src/core/persistence/reconcile-additive.ts`) performs trusted-local exact-page reconciliation [docs/architecture/key-files/canonical-reconciliation.md:3-8]().

Key aspects include:
*   **Loss-preserving semantic preview**: Provides a detailed view of changes without immediate application.
*   **Explicit JSON Pointer choices**: Allows granular control over merge decisions.
*   **Pinned identity/revision/raw-file/policy checks**: Ensures data integrity and adherence to policies.
*   **Durable private preimages**: Stores original states for recovery and audit.
*   **Database-only pages**: Pages marked `isDatabaseOnlyPage` (no file at its slug-derived path) are treated as `database_only` and do not trigger drift suggestions [docs/architecture/key-files/canonical-reconciliation.md:5-8]().
*   **Git-dirty status**: `hardened-git.ts` is used to check if the canonical file differs from its last commit, returning `git_dirty` without performing a commit [docs/architecture/key-files/canonical-reconciliation.md:7-8]().
*   **Additive reconciliation**: `src/core/persistence/reconcile-additive.ts` classifies structural drift, suggesting `auto` for append-only changes and `review` for policy/privacy/identity/tag changes [docs/architecture/key-files/canonical-reconciliation.md:9-10]().

### File Repair
The `gbrain repair file-drift` command (`src/core/repair/file-drift.ts`) resolves pages where the canonical file differs from the database row (`source_changed` / `file_database_drift` refusal) by preferring one side [src/core/repair/file-drift.ts:1-5]().

The repair process involves:
*   **Preference**: `--prefer file` or `--prefer database` dictates which side wins for ordinary fields, while protected metadata (provenance, trust, source) remains from the database [src/core/repair/file-drift.ts:7-11]().
*   **Explicit-only and preview-bound**: Repairs are previewed and stored in private artifacts (`repair-previews/file-drift/<hash>.json`) before application [src/core/repair/file-drift.ts:13-19]().
*   **Selection**: `--all-drifted`, `--class <name>`, `--only`, `--skip`, and `--since` flags allow precise selection of pages to repair [src/core/repair/file-drift.ts:25-35]().
*   **Handling missing files**: `--prefer database` recreates a missing file from the page, and `--prefer file` soft-deletes the page [src/core/repair/file-drift.ts:38-42]().
*   **Held drift**: `--held` options allow resolving held `file_drift` pages based on their decision side and state [src/core/repair/file-drift.ts:45-53]().

```mermaid
graph TD
    subgraph "Reconciliation & Repair Flow"
        A["User/System Action"] --> B{Drift Detected?};
        B -- Yes --> C["src/core/persistence/reconcile-state.ts:readReconcileState"];
        C --> D{File Gone?};
        D -- Yes --> E["src/core/persistence/reconcile-state.ts:canonicalDeletionState"];
        D -- No --> F["src/core/persistence/reconcile-additive.ts:classifyDrift"];
        F --> G["ReconcilePreview (JSON Artifact)"];
        G --> H{User Review & Decisions?};
        H -- Yes --> I["src/core/persistence/reconcile-merge.ts:reconcileCanonical"];
        I --> J["src/core/repair/file-drift.ts:submitManagedFileRepair"];
        J --> K["Database & File System Update"];
        B -- No --> L["No Action"];
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I,J,K,L default;
```
*Figure 3: Canonical Reconciliation and File Repair Process*

Sources: [docs/architecture/key-files/canonical-reconciliation.md:1-10](), [src/core/persistence/reconcile-state.ts:1-109](), [src/core/repair/file-drift.ts:1-88](), [src/commands/source-reconcile.ts]()

---

