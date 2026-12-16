<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page Repair & Remediation Subsystem · fetched 2026-11-19 -->

# Repair & Remediation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/key-files/canonical-reconciliation.md](docs/architecture/key-files/canonical-reconciliation.md)
- [docs/architecture/pack-upgrade-mechanism.md](docs/architecture/pack-upgrade-mechanism.md)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/doctor/checks/unbound-source.ts](src/commands/doctor/checks/unbound-source.ts)
- [src/commands/doctor/remediate.ts](src/commands/doctor/remediate.ts)
- [src/commands/onboard.ts](src/commands/onboard.ts)
- [src/commands/repair-content.ts](src/commands/repair-content.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/commands/source-reconcile.ts](src/commands/source-reconcile.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/cycle/content-repair.ts](src/core/cycle/content-repair.ts)
- [src/core/cycle/fence-repair.ts](src/core/cycle/fence-repair.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/extract-ner.ts](src/core/extract-ner.ts)
- [src/core/onboard/checks.ts](src/core/onboard/checks.ts)
- [src/core/onboard/impact-capture.ts](src/core/onboard/impact-capture.ts)
- [src/core/onboard/mcp-onboarding.ts](src/core/onboard/mcp-onboarding.ts)
- [src/core/onboard/render.ts](src/core/onboard/render.ts)
- [src/core/persistence/drift-conflicts.ts](src/core/persistence/drift-conflicts.ts)
- [src/core/persistence/mirror-read-only.ts](src/core/persistence/mirror-read-only.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/persistence/reconcile-audit.ts](src/core/persistence/reconcile-audit.ts)
- [src/core/persistence/reconcile-backup.ts](src/core/persistence/reconcile-backup.ts)
- [src/core/persistence/reconcile-merge.ts](src/core/persistence/reconcile-merge.ts)
- [src/core/persistence/reconcile-prepare.ts](src/core/persistence/reconcile-prepare.ts)
- [src/core/persistence/reconcile-state.ts](src/core/persistence/reconcile-state.ts)
- [src/core/persistence/reconcile.ts](src/core/persistence/reconcile.ts)
- [src/core/persistence/unbound-pages.ts](src/core/persistence/unbound-pages.ts)
- [src/core/remediation/plan.ts](src/core/remediation/plan.ts)
- [src/core/remediation/repairs.ts](src/core/remediation/repairs.ts)
- [src/core/remediation/run.ts](src/core/remediation/run.ts)
- [src/core/remediation/types.ts](src/core/remediation/types.ts)
- [src/core/repair/content-lane.ts](src/core/repair/content-lane.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/file-drift.ts](src/core/repair/file-drift.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [test/doctor-graph-coverage-inbound.test.ts](test/doctor-graph-coverage-inbound.test.ts)
- [test/doctor-graph-coverage-soft-deleted.test.ts](test/doctor-graph-coverage-soft-deleted.test.ts)
- [test/doctor-remediation-plan-render.test.ts](test/doctor-remediation-plan-render.test.ts)
- [test/e2e/keep-db-pass-admission-postgres.test.ts](test/e2e/keep-db-pass-admission-postgres.test.ts)
- [test/e2e/onboard-full-flow.test.ts](test/e2e/onboard-full-flow.test.ts)
- [test/e2e/reconcile-private-hold-7897-postgres.test.ts](test/e2e/reconcile-private-hold-7897-postgres.test.ts)
- [test/entity-coverage-small-n-floor.test.ts](test/entity-coverage-small-n-floor.test.ts)
- [test/fix-wave-3-recovery-run.test.ts](test/fix-wave-3-recovery-run.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/helpers/wave-fixture.ts](test/helpers/wave-fixture.ts)
- [test/init-nudge.test.ts](test/init-nudge.test.ts)
- [test/keep-db-consumer-retired.test.ts](test/keep-db-consumer-retired.test.ts)
- [test/keep-db-pass-admission.test.ts](test/keep-db-pass-admission.test.ts)
- [test/mcp-onboarding.test.ts](test/mcp-onboarding.test.ts)
- [test/onboard-coverage-invariants.test.ts](test/onboard-coverage-invariants.test.ts)
- [test/onboard-entity-types-pack-4772.test.ts](test/onboard-entity-types-pack-4772.test.ts)
- [test/onboard-pack-upgrade-checks.test.ts](test/onboard-pack-upgrade-checks.test.ts)
- [test/onboard-phantom-rec-gates.test.ts](test/onboard-phantom-rec-gates.test.ts)
- [test/pathological/a45-repair-all-kinds.test.ts](test/pathological/a45-repair-all-kinds.test.ts)
- [test/pathological/a46-content-lane-kinds.test.ts](test/pathological/a46-content-lane-kinds.test.ts)
- [test/persistence-reconcile-additive-5974.test.ts](test/persistence-reconcile-additive-5974.test.ts)
- [test/persistence-reconcile-git-dirty-6138.test.ts](test/persistence-reconcile-git-dirty-6138.test.ts)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/reconcile-audit.test.ts](test/reconcile-audit.test.ts)
- [test/reconcile-private-hold-7897.test.ts](test/reconcile-private-hold-7897.test.ts)
- [test/reconcile-stored-type-5521.test.ts](test/reconcile-stored-type-5521.test.ts)
- [test/reconcile-unbound-collision.test.ts](test/reconcile-unbound-collision.test.ts)
- [test/remediation-impact-capture.test.ts](test/remediation-impact-capture.test.ts)
- [test/remediation-run-extras.serial.test.ts](test/remediation-run-extras.serial.test.ts)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)
- [test/repair-file-drift-held-window-gbra133.test.ts](test/repair-file-drift-held-window-gbra133.test.ts)
- [test/sources-mirror-read-only.test.ts](test/sources-mirror-read-only.test.ts)
- [test/sync-holds-wave-gbra133.test.ts](test/sync-holds-wave-gbra133.test.ts)
- [test/unbound-pages-6670.test.ts](test/unbound-pages-6670.test.ts)
- [test/unbound-source-6536.test.ts](test/unbound-source-6536.test.ts)
- [test/unify-types-managed-refusal.test.ts](test/unify-types-managed-refusal.test.ts)

</details>



The Repair & Remediation Subsystem is responsible for restoring and maintaining the integrity and consistency of the GBrain knowledge base by running targeted repair operations (`gbrain repair`). These operations remediate specific data issues identified by health checks and diagnostic reports. This page covers the repair registry, defined repair kinds (such as `stale-atoms`, `extractor-facts`, `captured-facts`, and `loop-facts`), explicit-only command semantics, the preview/approval workflow, remediation plan computation, and the remediation run loop.

---

## 1. Repair Registry

At the core of the subsystem is a registry mapping repair categories to their implementation handlers. 

The master list of repair kinds is defined in `REPAIR_KINDS` [src/core/repair/core.ts:52-53](), which determines the execution order for bulk runs (`--all`). Each specification is declared as a `RepairKindSpec` [src/core/repair/registry.ts:87-112]() containing handlers, summaries, embedding policies (`embeds`), associated doctor check IDs (`checks`), and execution constraints like `explicit_only` or `preview_bound`.

```ts
export const REPAIR_KINDS = ['timeline', 'visibility', 'safe-chunks', 'contextual-mode', 'connector-checkpoints', 'request-indexes', 'connector-fences', 'take-supersession', 'accepted-takes', 'orphan-bindings', 'embedding-effects', 'attribution-backfill', 'planner-stats', 'google-file-modes', 'stale-atoms', 'atoms-restore', 'extractor-facts', 'conversation-labels', 'captured-facts', 'redacted-facts', 'loop-facts', 'ontology-facts', 'facts-rehome', 'consolidate-ties', 'orphan-children', 'failed-writes', 'split-facts', 'frontmatter', 'fences', 'slug-conflicts', 'timeline-comments', 'managed-sync-orphans', 'content-receipt-root', 'frontmatter-keys', 'file-drift', 'stuck-recovery', 'ghost-pages', 'origin-twins', 'receipt-compaction', 'aliases', 'rename-identity', 'overwritten-edits', 'legacy-twins', 'missing-tables', 'url-clone-fences', 'segmented-mirror', 'uncommitted-deletions'] as const;
```

### Registry Properties & Classification
- **`embeds`**: Determines how a kind spends on embeddings (`effect`, `inline`, or `none`). Effect kinds publish writes whose embedding effects are run by the persistence consumer [src/core/repair/registry.ts:92-93]().
- **`explicit_only`**: Kinds that only run when named explicitly on the CLI [src/core/repair/registry.ts:96-97]() (e.g., `extractor-facts`, `captured-facts`). They are excluded from `--all` and automated remediation plans to prevent unintended destructive actions.
- **`preview_bound`**: Requires a preview hash check (`--expect <hash>`) during application [src/core/repair/registry.ts:98-99]().
- **`spends: 'llm'`**: Indicates that the kind may call a paid chat model, with its spend metered by a daily USD ledger [src/core/repair/registry.ts:104-105]().
- **`consent: 'destructive'`**: Marks repairs that rewrite user files or retire stored rows, requiring explicit user consent (`--yes` with the preview hash) [src/core/repair/registry.ts:100-101]().

Sources: [src/core/repair/core.ts:52-53](), [src/core/repair/registry.ts:87-112]()

---

## 2. Key Repair Kinds

The repair subsystem implements specialized handlers conforming to the `RepairHandler` interface [src/core/repair/registry.ts:88](). Four primary repair kinds illustrate these patterns:

### 2.1 Stale Atoms Repair (`stale-atoms`)
- Identifies knowledge graph atoms that are out of date or inconsistent with current entity references.
- Runs via coordinated page mutations to refresh or purge stale atoms.
- Clears the corresponding doctor checks without requiring manual intervention.
- Registered as `explicit_only` [src/core/repair/registry.ts:199]().

### 2.2 Extractor Facts Repair (`extractor-facts`)
- Restores conversation-extractor facts that were improperly expired by a historical canonical projection bug prior to version `0.60.11.0` [src/core/repair/extractor-facts.ts:2-9]().
- **Classification (`ExtractorFactClass`)**: Candidates are categorized as `evidenced`, `ambiguous`, or `excluded` [src/core/repair/extractor-facts.ts:76]() based on write receipts, consumer versions, and active duplicates.
- **Execution**: Managed brains publish database-only maintenance requests (`managed_maintenance_restore_extractor_facts`), while unmanaged brains write directly under page locks [src/core/repair/extractor-facts.ts:38-40]().
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:205]().

### 2.3 Captured Facts Repair (`captured-facts`)
- Addresses obsolete captured facts generated by internal `claude-cli` sessions and pasted content prior to `0.60.30.0`.
- Scans session directories and corpus fixtures, expiring matching facts by striking out fenced rows on entity pages.
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:217]().

### 2.4 Loop Facts Repair (`loop-facts`)
- Cleans up closed commitment loops that remain active and retirable within the knowledge graph.
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:229]().

### 2.5 File Drift Repair (`file-drift`)
- Resolves discrepancies between a page's canonical file on disk and its database copy [docs/guides/write-refusals.md:54](). This typically occurs when the file is edited outside a coordinated write.
- The repair process involves previewing the changes and allowing the user to choose whether to prefer the file's content or the database's content [docs/guides/write-refusals.md:54]().
- The `file-drift` repair is implemented in `src/core/repair/file-drift.ts` and uses `reconcileState` [src/core/repair/file-drift.ts:10-11]() to determine the differences.
- It is registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:307]().

Sources: [src/core/repair/registry.ts:88](), [src/core/repair/extractor-facts.ts:2-48](), [src/core/repair/registry.ts:199](), [src/core/repair/registry.ts:205](), [src/core/repair/registry.ts:217](), [src/core/repair/registry.ts:229](), [src/core/repair/file-drift.ts:10-11](), [src/core/repair/registry.ts:307](), [docs/guides/write-refusals.md:54]()

---

## 3. Explicit-Only Semantics

High-risk or sensitive repairs (`stale-atoms`, `extractor-facts`, `captured-facts`, `loop-facts`, `google-file-modes`, `file-drift`) enforce **explicit-only semantics** [src/core/repair/registry.ts:96-97]():
- They are registered with `explicit_only: true` [src/core/repair/registry.ts:97]() in `src/core/repair/registry.ts`.
- They **only execute when explicitly invoked** by an operator via `gbrain repair <kind>` [src/commands/repair.ts:9]().
- Bulk operations (`gbrain repair --all`), post-upgrade banners, and automated remediation plans list them with their respective preview commands but refuse to execute them automatically [src/commands/repair.ts:82-83](), [test/repair-explicit-only.test.ts:105-108]().
- The `runRepair` function explicitly refuses an `explicit_only` handler if it was not named [test/repair-explicit-only.test.ts:74-82]().

Sources: [src/core/repair/registry.ts:96-97](), [src/commands/repair.ts:1-102](), [test/repair-explicit-only.test.ts:74-82](), [test/repair-explicit-only.test.ts:105-108]()

---

## 4. Preview / Approval Flow

To guarantee safety and prevent unintended data modifications, preview-bound and explicit-only repairs follow a strict two-phase workflow:

```mermaid
graph TD
  A["gbrain repair <kind>"] -->|Calls plan()| B["RepairPlan Computation"]
  B -->|Generates Items & preview_hash| C["Preview Output Display"]
  C -->|Operator Review| D["gbrain repair <kind> --apply --expect <preview_hash>"]
  D -->|Validates hash & rechecks items| E["repairRunner Execution"]
  E -->|Committed via Coordinated Writes| F["op_checkpoints Cursor Update"]

  style B fill:#f9f,stroke:#333,stroke-width:2px
  style D fill:#cff,stroke:#333,stroke-width:2px
  style E fill:#ffc,stroke:#333,stroke-width:2px
```
*Figure 1: Bridge from CLI Operation to `RepairHandler` and Persistence Execution.*

1. **Plan Computation**: The handler's `plan()` method computes candidate items, computes residuals, and generates a cryptographic `preview_hash` [src/core/repair/core.ts:72-81](). This hash is a SHA-256 over the key-sorted JSON of everything the preview showed [src/core/persistence/preview-approval.ts:69-71]().
2. **Preview**: The CLI prints items grouped by classification along with operational warnings [src/core/repair/core.ts:72-77](). The `saveApprovedSet` function stores the approved items in `op_checkpoints` [src/core/persistence/preview-approval.ts:83-87]().
3. **Approval**: The operator executes the apply phase passing the expected hash (`--expect <hash>`), which protects against race conditions if underlying data changed since the preview [src/commands/repair.ts:100-101](). The `loadApprovedSet` function retrieves the saved items, or refuses with `preview_changed` if the set is missing, malformed, or too old [src/core/persistence/preview-approval.ts:95-109]().
4. **Execution & Resumability**: Items are applied transactionally. Progress is tracked via cursors stored in `op_checkpoints` under a fingerprint of the repair kind, brain ID, and source scope [src/core/repair/core.ts:10-21](). After successful application, `clearApprovedSet` removes the set from `op_checkpoints` [src/core/persistence/preview-approval.ts:111-113]().

Sources: [src/core/repair/core.ts:10-21](), [src/core/repair/core.ts:72-81](), [src/commands/repair.ts:100-101](), [src/core/persistence/preview-approval.ts:69-71](), [src/core/persistence/preview-approval.ts:83-87](), [src/core/persistence/preview-approval.ts:95-109](), [src/core/persistence/preview-approval.ts:111-113]()

---

## 5. Remediation Plan Computation and Run Loop

The repair subsystem integrates with `gbrain doctor` and autonomous maintenance cycles via remediation planners and execution loops [src/core/remediation/run.ts:137-141]().

```mermaid
graph TD
  subgraph Remediation Planning
    AC["computeRecommendations()"] -->|Triages checks| BC["RemediationStep[] Plan"]
  end
  
  subgraph Execution Loop
    BC -->|runRemediation()| CC["BudgetTracker Enforcement"]
    CC --> DC["planJobSteps() / stepWaiter()"]
    DC -->|Executes step sequentially| EC["runRepairSteps() / Minion Queue"]
  end

  style AC fill:#f9f,stroke:#333,stroke-width:2px
  style CC fill:#cff,stroke:#333,stroke-width:2px
  style EC fill:#ffc,stroke:#333,stroke-width:2px
```
*Figure 2: Architecture of `computeRecommendations` and `runRemediation` orchestration.*

- **Remediation Plan Computation**: `computeRemediationPlan()` (called by `computeRecommendations` [src/core/remediation/run.ts:19-21]()) triages doctor checks into `remediable`, `human_only`, or `blocked` categories, generating an ordered sequence of `RemediationStep` items with stable content-hash idempotency keys [src/core/remediation/plan.ts:10-11]().
- **Remediation Run Loop**: `runRemediation()` wraps the execution sequence with budget tracking (`BudgetTracker`), checkpoint resume logic, dependency cascades (failing dependent steps if a parent step fails), and per-step rechecks [src/core/remediation/run.ts:6-12](). It handles manual-only steps by skipping them and recording them in `manual_only_skipped` [src/core/remediation/run.ts:70-98](). Steps can be executed inline if no background worker is available (e.g., PGLite) [src/core/remediation/run.ts:106-135]().

Sources: [src/core/remediation/run.ts:6-12](), [src/core/remediation/run.ts:19-21](), [src/core/remediation/run.ts:70-98](), [src/core/remediation/run.ts:106-135](), [src/core/remediation/run.ts:137-141](), [src/core/remediation/plan.ts:10-11]()

---

## 6. Onboarding Checks

The `gbrain onboard` command includes checks that can identify issues requiring remediation. These checks are defined in `src/core/onboard/checks.ts`. For example, `checkPackUpgrade` [src/core/onboard/checks.ts:10-11]() verifies if a schema pack upgrade is needed, which might trigger various repair operations. The `onboard` command itself can be run with `--fix` to attempt automatic remediation of identified issues [src/commands/onboard.ts:10]().

Sources: [src/core/onboard/checks.ts:10-11](), [src/commands/onboard.ts:10]()

---

