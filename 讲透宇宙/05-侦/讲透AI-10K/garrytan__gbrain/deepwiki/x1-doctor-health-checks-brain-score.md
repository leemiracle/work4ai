<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page Doctor Health Checks & Brain Score · fetched 2026-11-19 -->

# Doctor Health Checks & Brain Score

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-pglite-embedded.sh](scripts/check-pglite-embedded.sh)
- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/commands/autopilot-probes.ts](src/commands/autopilot-probes.ts)
- [src/commands/doctor/bounded-unknown.ts](src/commands/doctor/bounded-unknown.ts)
- [src/commands/doctor/checks/calibration.ts](src/commands/doctor/checks/calibration.ts)
- [src/commands/doctor/checks/consolidation-cycle.ts](src/commands/doctor/checks/consolidation-cycle.ts)
- [src/commands/doctor/checks/conversation-outcomes.ts](src/commands/doctor/checks/conversation-outcomes.ts)
- [src/commands/doctor/checks/extraction-sync.ts](src/commands/doctor/checks/extraction-sync.ts)
- [src/commands/doctor/checks/git-convergence.ts](src/commands/doctor/checks/git-convergence.ts)
- [src/commands/doctor/checks/graph-embedding.ts](src/commands/doctor/checks/graph-embedding.ts)
- [src/commands/doctor/checks/graph-health.ts](src/commands/doctor/checks/graph-health.ts)
- [src/commands/doctor/checks/missing-recorded-files.ts](src/commands/doctor/checks/missing-recorded-files.ts)
- [src/commands/doctor/checks/routing-federation.ts](src/commands/doctor/checks/routing-federation.ts)
- [src/commands/doctor/checks/search-eval.ts](src/commands/doctor/checks/search-eval.ts)
- [src/commands/doctor/registry.ts](src/commands/doctor/registry.ts)
- [src/commands/doctor/report-remote.ts](src/commands/doctor/report-remote.ts)
- [src/commands/doctor/schema-pack-checks.ts](src/commands/doctor/schema-pack-checks.ts)
- [src/commands/doctor/sync-outcome.ts](src/commands/doctor/sync-outcome.ts)
- [src/commands/doctor/wave-checks.ts](src/commands/doctor/wave-checks.ts)
- [src/core/audit-parser-probe.ts](src/core/audit-parser-probe.ts)
- [src/core/audit-quality-probe.ts](src/core/audit-quality-probe.ts)
- [src/core/cross-modal-eval/aggregate.ts](src/core/cross-modal-eval/aggregate.ts)
- [src/core/cycle/nightly-probe-fixtures.ts](src/core/cycle/nightly-probe-fixtures.ts)
- [src/core/doctor-categories.ts](src/core/doctor-categories.ts)
- [src/core/multi-source-drift.ts](src/core/multi-source-drift.ts)
- [src/core/persistence/detached-pages.ts](src/core/persistence/detached-pages.ts)
- [test/audit-parser-probe.serial.test.ts](test/audit-parser-probe.serial.test.ts)
- [test/doctor-bound-unknown-7145.test.ts](test/doctor-bound-unknown-7145.test.ts)
- [test/doctor-extract-health.test.ts](test/doctor-extract-health.test.ts)
- [test/doctor-git-convergence-5063.test.ts](test/doctor-git-convergence-5063.test.ts)
- [test/doctor-routing-skill-pack-source.test.ts](test/doctor-routing-skill-pack-source.test.ts)
- [test/fixtures/goldens/doctor/content-pglite-human.json](test/fixtures/goldens/doctor/content-pglite-human.json)
- [test/fixtures/goldens/doctor/content-pglite-json.json](test/fixtures/goldens/doctor/content-pglite-json.json)
- [test/fixtures/goldens/doctor/hot-checks-pglite-json.json](test/fixtures/goldens/doctor/hot-checks-pglite-json.json)
- [test/fixtures/goldens/doctor/hot-checks-postgres-json.json](test/fixtures/goldens/doctor/hot-checks-postgres-json.json)
- [test/fixtures/goldens/doctor/json-pglite-degraded.json](test/fixtures/goldens/doctor/json-pglite-degraded.json)
- [test/fixtures/goldens/doctor/json-pglite-fresh.json](test/fixtures/goldens/doctor/json-pglite-fresh.json)
- [test/fixtures/goldens/doctor/json-postgres-fresh.json](test/fixtures/goldens/doctor/json-postgres-fresh.json)
- [test/fixtures/goldens/doctor/registry-build-checks.json](test/fixtures/goldens/doctor/registry-build-checks.json)
- [test/junk-entity-guards.test.ts](test/junk-entity-guards.test.ts)
- [test/multi-source-drift.test.ts](test/multi-source-drift.test.ts)
- [test/nightly-quality-probe.test.ts](test/nightly-quality-probe.test.ts)
- [test/restore-detach-6609.test.ts](test/restore-detach-6609.test.ts)
- [test/smoke-test-worker.test.ts](test/smoke-test-worker.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of GBrain's health checking and doctor diagnostics system, focusing on the `buildChecks` and `computeDoctorReport` logic. It explains the categorization of doctor checks across `brain`, `skill`, `ops`, and `meta` dimensions, the handling of silent-death checks, remote report generation, and Brain Score calculation with recommendations. Also covered are the advisor and backup-coverage collectors that monitor operational risks. This is a LEAF-level page going into full technical detail with data flow and key functions/classes.

---

## 1. Doctor Checks Categories & Check Building

### Doctor Check Categories

GBrain classifies every doctor check (`Check.name`) into exactly one of four categories, centralizing this discipline in `src/core/doctor-categories.ts`:

-   **brain**: Data integrity signals such as embedding coverage, page health, sync freshness, facts/takes/calibration quality, contradictions, content-sanity audits. These answer "Is my brain's data healthy?" [src/core/doctor-categories.ts:54-174]()
-   **skill**: Agent skill dispatcher/configuration health — RESOLVER.md conformance, skill routing, filing audit, whoknows expert routing. These answer "Is my agent's skill dispatcher configured?" [src/core/doctor-categories.ts:177-260]()
-   **ops**: Infrastructure liveness signals including DB connections, queue depth, RLS policy health, supervisor status, OAuth clients, reachability of providers and rerankers. These answer "Is the machinery running?" [src/core/doctor-categories.ts:263-360]()
-   **meta**: Schema versions, migration health, upgrade trails, slug fallbacks, schema pack drift ensure "Is gbrain itself coherent?" [src/core/doctor-categories.ts:363-409]()

This category separation allows the doctor to report meaningful sub-scores (`brain_checks_score`, category scores) instead of one flat health score that treats all failures equally. For example, `brain_checks_score` reflects how many brain-category doctor checks failed, which is distinct from `BrainHealth.brain_score` that measures data composition health [src/core/doctor-categories.ts:28-36]().

All checks are guaranteed membership via a drift-guard test and runtime fallback, enforcing naming discipline and adding warnings if any new checks go uncategorized [src/core/doctor-categories.ts:38-48]().

### Building Checks with `buildChecks`

The `gbrain doctor` command executes checks defined in `src/commands/doctor/registry.ts`. This registry dictates the run order and output order of checks. Checks are grouped into execution phases:
1.  Filesystem-first entries: run with or without an engine and under `--fast`.
2.  Connection lane: synthesized `connection` check, then stops if `--fast` or no engine.
3.  Live connection check: stops if it fails.
4.  Database entries: each reads `connectedEngine(ctx)`. [src/commands/doctor/registry.ts:9-16]()

Each entry in the registry is an object with `name`, `emits`, and `run` properties. The `run` function performs the actual check and returns `Check` objects.

### Example Doctor Checks and Sources

Key checks include:

-   `brain_score`: Aggregated brain health score from structural, embedding, timeline, link, and orphan signals [src/core/doctor-categories.ts:97]().
-   `embedding_state`: Embedding completeness and stitching health [test/fixtures/goldens/doctor/content-pglite-human.json:65]().
-   `skill_conformance`: Skill package presence and correctness [test/fixtures/goldens/doctor/json-postgres-fresh.json:67-69]().
-   `sync_freshness`: Staleness of content syncs [test/fixtures/goldens/doctor/content-pglite-human.json:18]().
-   `schema_version`: Postgres schema and migrations [src/commands/doctor/registry.ts:48]().

See the doctor registry in `src/commands/doctor/registry.ts` and the categorization sets in `src/core/doctor-categories.ts` for the complete list [src/commands/doctor/registry.ts:21-142](), [src/core/doctor-categories.ts:54-409]().

Sources: `[src/core/doctor-categories.ts:1-409]()`, `[src/commands/doctor/registry.ts:1-142]()`, `[test/fixtures/goldens/doctor/json-postgres-fresh.json:67-69]()`, `[test/fixtures/goldens/doctor/content-pglite-human.json:18](), [test/fixtures/goldens/doctor/content-pglite-human.json:65]()`

---

## 2. Silent-Death Checks and Structural Drift

Some defects, notably schema changes or index issues, cause silent failures known as *silent-death* problems, which are subtle and do not immediately throw exceptions:

-   **Timeline Dedup Index Shape**: The timeline deduplication index on timeline entries requires a 4-column uniqueness constraint (`page_id`, `date`, `md5(summary)`, `source`) to avoid partial constraint violations on concurrent inserts to snapshot the timeline. If corrupted, timeline entries fail silently or delay ingestion. Verified by `checkTimelineDedupIndex` [src/commands/doctor/checks/schema-health.ts:200-203]().

-   **Upsert Arbiter Checks**: Verify that the `pages` table enforces uniqueness on `(source_id, slug)` via exclusion constraints and indexes. Missing constraints cause silent overwrites and duplication. Verified by `pagesUpsertArbiterCheck` [src/commands/doctor/checks/schema-health.ts:205-208]().

-   **Multi-Source Drift**: Pre-v0.30.3 brains stored pages under the default source regardless of file location. Drift is detected by scanning local source directories and comparing with DB ownership stored in `sources.local_path` configs. Misrouted pages reside outside their isolated source namespace in the DB. The check prompts for migration or backups to prevent data loss [src/core/multi-source-drift.ts:1-74]().

Silent-death checks run both locally and remotely, and their signals surface prominently in doctor reports and remediation plans.

Sources: `[src/commands/doctor/checks/schema-health.ts:200-208]()`, `[src/core/multi-source-drift.ts:1-74]()`

---

## 3. Remote Doctor Report: `doctorReportRemote`

The remote doctor report enables diagnostics from thin clients or remote MCP agents without needing full admin rights or local environment details. It aggregates multiple lightweight queries and checks using the passed `BrainEngine` instance:

-   It calls `engine.getStats()` to obtain brain health numeric metrics (including `brain_score`, embed coverage, timeline coverage).
-   It fetches engine schema version info.
-   It performs silent-death structural checks remotely (`checkTimelineDedupIndex` and `pagesUpsertArbiterCheck`).
-   It includes multi-source drift status and other scoped signals suitable for remote calls.

The results synthesize into a comprehensive `DoctorReport` JSON payload suitable for UI and programmatic consumption [src/commands/doctor/report-remote.ts:67-110]().

### Remote Doctor Data Flow

```mermaid
graph TD
  ClientRequest["MCP Client Request"] --> RemoteReport["doctorReportRemote"]
  RemoteReport --> GetStats["engine.getStats()"]
  RemoteReport --> GetConfig["engine.getConfig()"]
  RemoteReport --> CheckTimeline["checkTimelineDedupIndex()"]
  RemoteReport --> CheckUpsert["pagesUpsertArbiterCheck()"]
  RemoteReport --> DriftCheck["multiSourceDriftCheck()"]
  GetStats --> Aggregate["Aggregate Metrics"]
  GetConfig --> Aggregate
  CheckTimeline --> Aggregate
  CheckUpsert --> Aggregate
  DriftCheck --> Aggregate
  Aggregate --> BuildReport["buildDoctorReport()"]
  BuildReport --> ReturnPayload["Return DoctorReport JSON"]

  subgraph Code Entities
    RemoteReport["src/commands/doctor/report-remote.ts:doctorReportRemote"]
    GetStats["src/core/engine.ts:getStats"]
    GetConfig["src/core/config.ts:loadConfig"]
    CheckTimeline["src/commands/doctor/checks/schema-health.ts:checkTimelineDedupIndex"]
    CheckUpsert["src/commands/doctor/checks/schema-health.ts:pagesUpsertArbiterCheck"]
    DriftCheck["src/core/multi-source-drift.ts:multiSourceDriftCheck"]
    BuildReport["src/commands/doctor/report-remote.ts:buildDoctorReport"]
  end
```

Sources: `[src/commands/doctor/report-remote.ts:67-110](), [src/core/multi-source-drift.ts:1-74](), [src/commands/doctor/checks/schema-health.ts:200-208](), [src/core/engine.ts:920-950]()`

---

## 4. Brain Score: Computation and Recommendations

### Brain Score Overview

The Brain Score is a composite numeric score out of 100 designed to summarize the overall "healthiness" of a brain's data and indexing integrity. The score is derived from weighted sub-scores including:

| Sub-score           | Weight (%) | Description                                            |
| :------------------ | :--------- | :----------------------------------------------------- |
| Embedding Coverage  | 35         | Completeness and quality of embedding coverage         |
| Link Density        | 25         | Graph link coverage and backlink integrity             |
| Timeline Coverage   | 15         | Density and health of timeline entries                 |
| Orphan Ratio        | 15         | Fraction of orphaned pages or assets                   |
| Dead Links          | 10         | Absence or presence of dead/outdated links             |

The calculation is performed inside `engine.getStats()` and surfaced as `brain_score` and sub-scores. The score is presented as a doctor check item with status `ok` if ≥70, `warn` if below [test/fixtures/goldens/doctor/json-pglite-degraded.json:11]().

### Brain Score Check Emission

The `graphCoverageEntry` emits both the `graph_coverage` check and the crucial `brain_score` check that aggregates above sub-scores. This anchoring check informs users about overall structural health [src/commands/doctor/checks/graph-health.ts:123-127]().

Sources: `[src/commands/doctor/checks/graph-health.ts:123-127]()`, `[test/fixtures/goldens/doctor/json-pglite-degraded.json:11]()`

---

## 5. Remediation Runner and Recommendations

When doctor detects degradations or falling brain score, it outputs prioritized remediation steps with impact ratings, instructions, and CLI commands to fix or mitigate issues.

The remediation runner invoked by `runRemediation` supports:
- Loading recommendations and current plan context,
- Verifying target brain reachability,
- Resuming interrupted remediation via checkpoint hashes,
- Sequentially executing remediation steps while respecting budget and safety stop conditions,
- Emitting progress and rechecking health between steps [src/core/remediation/run.ts:40-188]().

### Remediation Execution Flow

```mermaid
graph TD
  Start["runRemediation()"] --> LoadContext["loadRecommendationContext()"]
  LoadContext --> ComputePlan["computeRemediationPlan()"]
  ComputePlan --> CheckReach{"Target Reachable?"}
  CheckReach -- No --> ReturnUnreachable["Return Unreachable Result"]
  CheckReach -- Yes --> LoadCheckpoint["loadRemediationCheckpoint()"]
  LoadCheckpoint --> ExecSteps["Execute Remediation Steps"]
  ExecSteps --> BudgetCheck["BudgetTracker Validation"]
  BudgetCheck --> HealthRecheck["Recheck Health State"]
  HealthRecheck --> FinalStatus["Return Final Remediation Status"]

  subgraph Code Entities
    Start["src/core/remediation/run.ts:runRemediation"]
    LoadContext["src/core/remediation/context.ts:loadRecommendationContext"]
    ComputePlan["src/core/remediation/plan.ts:computeRemediationPlan"]
    LoadCheckpoint["src/core/remediation-checkpoint.ts:loadRemediationCheckpoint"]
    BudgetCheck["src/core/budget/budget-tracker.ts:BudgetTracker"]
  end
```

Sources: `[src/core/remediation/run.ts:40-188]()`

---

## 6. Advisor and Backup Coverage Collectors

### Advisor Subsystem

GBrain runs background collectors to advise operators on operational risk and backup coverage.

### Backup Coverage Collector

Implemented in `src/core/advisor/collect-backup-coverage.ts`, this collector evaluates three backup categories:
1.  **Source Repository Backup** — Whether local source directories have a configured *push* git remote and are currently pushed upstream.
2.  **Bootstrap Workspace Backup** — Checks consistency of bootstrap workspace directories with maintenance pets and push remotes.
3.  **Database-Only Content Backup** — Detects whether any data exists in the database not committed or backed up locally.

A key design point is restricting git probes (`git remote get-url`, `git status --porcelain`, `git rev-list --count`) to trusted local git contexts (`localGitProbes: true`) to avoid side effects during remote runs [src/core/backup/coverage.ts:54-104](). The collector throttles notifications via a nag-state machine (`backupNagGate`) [src/core/advisor/collect-backup-coverage.ts:50-55]().

### Backup Collector Data Flow

```mermaid
graph TD
  Job["Background Advisor Job"] --> Collect["collectBackupCoverage()"]
  Collect --> ScanRepo["Check Git Push Status"]
  Collect --> CheckBootstrap["Check Bootstrap Remotes"]
  Collect --> InspectDB["Inspect DB for Local-Only Data"]
  ScanRepo --> LocalProbes["localGitProbes Enforcement"]
  CheckBootstrap --> LocalProbes
  InspectDB --> ReportSummary["Report Coverage Summary"]
  ReportSummary --> UpdateHealth["Update Advisor Health Scores"]

  subgraph Code Entities
    Collect["src/core/advisor/collect-backup-coverage.ts:collectBackupCoverage"]
    ScanRepo["src/core/backup/coverage.ts:checkGitPushStatus"]
    LocalProbes["src/core/backup/coverage.ts:localGitProbes"]
  end
```

Sources: `[src/core/advisor/collect-backup-coverage.ts:19-123](), [src/core/backup/coverage.ts:54-168]()`

---

## Summary Table of Key Code Entities and Concepts

| Concept / Component            | Code Entity / Location                                         | Description                                                              |
| :----------------------------- | :------------------------------------------------------------- | :----------------------------------------------------------------------- |
| Doctor Check Categories        | `src/core/doctor-categories.ts`                                | Defines brain/skill/ops/meta check sets and categorization rules         |
| Remote Doctor Report           | `src/commands/doctor/report-remote.ts:doctorReportRemote`      | Aggregates remote-friendly health check report                           |
| Silent-Death Checks            | `src/commands/doctor/checks/schema-health.ts`                  | Includes `checkTimelineDedupIndex`, `pagesUpsertArbiterCheck`            |
| Multi-Source Drift Check       | `src/core/multi-source-drift.ts:multiSourceDriftCheck`         | Detects pre-v0.30.3 source misrouting of page writes                     |
| Brain Score & Graph Health     | `src/commands/doctor/checks/graph-health.ts:graphCoverageEntry`| Computes brain_score and related link/timeline coverage scores           |
| Remediation Runner             | `src/core/remediation/run.ts:runRemediation`                   | Executes prioritized remediation plans with budget & resumption          |
| Backup Coverage Advisor        | `src/core/advisor/collect-backup-coverage.ts`                  | Collects and reports backup state for source repos and DB data           |
| Git Probes Enforcement         | `src/core/backup/coverage.ts`                                  | Contains logic restricting git commands to trusted local probes          |

Sources:
`[src/core/doctor-categories.ts:1-409]()`
`[src/commands/doctor/report-remote.ts:67-160]()`
`[src/core/multi-source-drift.ts:1-74]()`
`[src/commands/doctor/checks/schema-health.ts:200-208]()`
`[src/core/engine.ts:920-950]()`
`[src/commands/doctor/checks/graph-health.ts:15-127]()`
`[src/core/remediation/run.ts:40-188]()`
`[src/core/advisor/collect-backup-coverage.ts:19-123]()`
`[src/core/backup/coverage.ts:54-168]()`

---

