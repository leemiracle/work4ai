<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page Engine Graduation & Custody Transfer · fetched 2026-11-19 -->

# Engine Graduation & Custody Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-persistence-graduation.md](docs/architecture/key-files/core-persistence-graduation.md)
- [docs/architecture/key-files/memory-purge.md](docs/architecture/key-files/memory-purge.md)
- [src/cli/subcommands.ts](src/cli/subcommands.ts)
- [src/commands/pages.ts](src/commands/pages.ts)
- [src/core/deletion-inventory.ts](src/core/deletion-inventory.ts)
- [src/core/eligibility/scan.ts](src/core/eligibility/scan.ts)
- [src/core/facts/purge-verify.ts](src/core/facts/purge-verify.ts)
- [src/core/facts/purge.ts](src/core/facts/purge.ts)
- [src/core/page-body/derivations.ts](src/core/page-body/derivations.ts)
- [src/core/page-body/schema.ts](src/core/page-body/schema.ts)
- [src/core/page-body/segment-derive.ts](src/core/page-body/segment-derive.ts)
- [src/core/persistence/engine-graduation.ts](src/core/persistence/engine-graduation.ts)
- [src/core/persistence/graduation-custody.ts](src/core/persistence/graduation-custody.ts)
- [src/core/persistence/graduation-errors.ts](src/core/persistence/graduation-errors.ts)
- [src/core/persistence/graduation-inventory.ts](src/core/persistence/graduation-inventory.ts)
- [src/core/persistence/graduation-schema.ts](src/core/persistence/graduation-schema.ts)
- [src/core/persistence/page-purge.ts](src/core/persistence/page-purge.ts)
- [src/core/persistence/purge-deleted.ts](src/core/persistence/purge-deleted.ts)
- [src/core/persistence/rebuildable-cache.ts](src/core/persistence/rebuildable-cache.ts)
- [src/core/repair/missing-tables.ts](src/core/repair/missing-tables.ts)
- [src/core/schema-missing-tables.ts](src/core/schema-missing-tables.ts)
- [src/core/write-gate-schema.ts](src/core/write-gate-schema.ts)
- [test/agent-journey-tier2-json.serial.test.ts](test/agent-journey-tier2-json.serial.test.ts)
- [test/agent-journey-tier2.serial.test.ts](test/agent-journey-tier2.serial.test.ts)
- [test/fixtures/graduation-liveness-probe.ts](test/fixtures/graduation-liveness-probe.ts)
- [test/graduation-custody-probes.test.ts](test/graduation-custody-probes.test.ts)
- [test/graduation-custody.test.ts](test/graduation-custody.test.ts)
- [test/graduation-errors.test.ts](test/graduation-errors.test.ts)
- [test/graduation-inventory.test.ts](test/graduation-inventory.test.ts)
- [test/graduation-rollback.test.ts](test/graduation-rollback.test.ts)
- [test/graduation-serve-guard.serial.test.ts](test/graduation-serve-guard.serial.test.ts)
- [test/graduation-state.test.ts](test/graduation-state.test.ts)
- [test/helpers/agent-journey-tier2.ts](test/helpers/agent-journey-tier2.ts)
- [test/helpers/derivation-purge-cases.ts](test/helpers/derivation-purge-cases.ts)
- [test/helpers/graduation-harness.ts](test/helpers/graduation-harness.ts)
- [test/purge-missing-cache-6911.test.ts](test/purge-missing-cache-6911.test.ts)
- [test/schema-missing-tables.test.ts](test/schema-missing-tables.test.ts)

</details>



## 1. Purpose and Scope

Engine graduation manages the zero-downtime or safely-quiesced migration of a GBrain persistence layer from a local, file-backed PGLite engine (`PGLiteEngine`) to a durable, multi-tenant or self-hosted Postgres instance (`PostgresEngine`). The orchestrator coordinates 8 strict transactional and locking phases—quiescing, recording, draining, fencing the target, copying, verifying, cutting over authority, and flipping routing—while ensuring that exactly one engine accepts writes at any single instant [src/core/persistence/engine-graduation.ts:1-17]().

Graduation is strictly a CLI-driven command sequence (`gbrain migrate-graduation`) with manifest tracking and state recovery. It prevents split-brain conditions via kernel-level file locking (`src/core/pglite-lock.ts`) and database-level migration fences (`src/core/persistence/graduation-schema.ts`).

Sources: `[src/core/persistence/engine-graduation.ts:1-17]`, `[src/core/pglite-lock.ts]()`, `[src/core/persistence/graduation-schema.ts]()`

---

## 2. Graduation Inventory & Schema Classification

Every relation in the public schema on either engine must be explicitly mapped to a classification category in `GRADUATION_INVENTORY` [src/core/persistence/graduation-inventory.ts:29-31]() (`src/core/persistence/graduation-inventory.ts`). The classification defines how the migration engine handles data transfer:

- `carry`: Migrated verbatim with primary keys and foreign key constraints preserved [src/core/persistence/graduation-inventory.ts:24]().
- `rebind`: Re-validated or re-keyed for the target host environment.
- `rebuild`: Regenerated fresh on the target from source invariants.
- `discard`: Transient cache tables left behind or emptied.
- `schema_owned`: Managed directly by the target engine's bootstrap or migration schema runner.

The `test/graduation-inventory.test.ts` suite ensures that every relation in a fresh schema has an inventory row, and that the FK graph is acyclic (apart from known self-references) and correctly ordered for copying [test/graduation-inventory.test.ts:1-14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Inv["GraduationInventory"] --> Class["InventoryClass"]
        Class -->|"Verbatim"| Carry["carry"]
        Class -->|"Re-keyed"| Rebind["rebind"]
        Class -->|"Regenerated"| Rebuild["rebuild"]
        Class -->|"Dropped"| Discard["discard"]
        Class -->|"Engine-managed"| SchemaOwned["schema_owned"]
    end

    subgraph "Code Entity Space"
        GI["GRADUATION_INVENTORY"] -- "src/core/persistence/graduation-inventory.ts" --> InvEnt["InventoryEntry"]
        InvEnt -- "assertRelationSet()" --> ARS["assertRelationSet"]
        InvEnt -- "copyOrder()" --> CO["copyOrder"]
        InvEnt -- "fkClosure()" --> FKC["fkClosure"]
        InvEnt -- "entry()" --> EntryFn["entry"]
    end

    Carry -.-> GI
    Rebind -.-> GI
    Rebuild -.-> GI
    Discard -.-> GI
    SchemaOwned -.-> GI
```
*Figure 2.2.1-1: Bridging Natural Language inventory classifications to `graduation-inventory.ts` code entities.*

Sources: `[src/core/persistence/graduation-inventory.ts:1-81]`, `[test/graduation-inventory.test.ts:1-72]()`, `[src/core/persistence/engine-graduation.types.ts]()`

---

## 3. Target Selection, Probing & Routes

Before initiating data movement, the target engine URI is parsed, redacted for user display, and probed for server compatibility, vector extensions, and connection parameters via `resolveTargetRoutes()` and `probeTarget()` [src/core/persistence/engine-graduation.ts:58-60]() (`src/core/persistence/graduation-target.ts`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TargetConfig["TargetURLInput"] --> Parse["ParsePostgresURL"]
        Parse --> Redact["RedactPassword"]
        Parse --> Probe["ProbeServerCapabilities"]
        Probe --> CheckEmpty["CheckTargetEmptiness"]
        Probe --> CheckPgVector["CheckPgVectorExtension"]
        Probe --> CheckPrivileges["CheckDDLPrivileges"]
    end

    subgraph "Code Entity Space"
        RTR["resolveTargetRoutes()"] -- "src/core/persistence/graduation-target.ts" --> PPR["parsePostgresUrl()"]
        PPR --> RTU["redactTargetUrl()"]
        RTR --> PTR["probeTarget()"]
        PTR --> TE["targetEmptiness()"]
        PTR --> PV["pgVectorPresent()"]
        PTR --> CP["checkPrivileges()"]
    end

    Redact -.-> RTU
    CheckEmpty -.-> TE
    CheckPgVector -.-> PV
    CheckPrivileges -.-> CP
```
*Figure 2.2.1-2: Mapping target connection validation concepts to `graduation-target.ts` routing functions.*

The probe verifies that the remote database is empty or safe, that `pgvector` (along with `halfvec` capability) is present, and that the connection possesses sufficient privileges to install triggers and alter session replication roles [src/core/persistence/graduation-target.ts:119-161]().

Sources: `[src/core/persistence/graduation-target.ts]()`, `[src/core/persistence/engine-graduation.ts:58-60]()`

---

## 4. Copy, Verify, and Digest Engine

Once targets are validated, data copying and verification occur through a coordinated pipeline.

```mermaid
flowchart TD
    Start["Start Graduation Copy"] --> Defer["deferIndexes()"]
    Defer --> CopySeq["copySequences()"]
    CopySeq --> CopyTbl["copyTable() per Batch"]
    CopyTbl --> Digest["digestTable() & Verify"]
    Digest --> Check{"Verification Passes?"}
    Check -->|"Yes"| BuildIdx["buildDeferredIndexes()"]
    Check -->|"No"| Fail["verifyFailedError()"]
    BuildIdx --> Reenable["reenableTriggers()"]
    Reenable --> End["Copy Complete"]
```
*Figure 2.2.1-3: Copy and verification execution pipeline.*

- `copyTable()` streams rows in ordered batches matching the topological dependency graph (`copyOrder()`) [src/core/persistence/engine-graduation.ts:100]() (`src/core/persistence/graduation-copy.ts`).
- `digestTable()` computes cryptographic checksums (`rootSha256`) of ordered rows to guarantee byte-for-byte fidelity [src/core/persistence/engine-graduation.ts:88]() (`src/core/persistence/graduation-digest.ts`).
- `verifyGraduation()` compares source digests against target table states, applying allowed transformations [src/core/persistence/engine-graduation.ts:89]() (`src/core/persistence/graduation-verify.ts`).

Sources: `[src/core/persistence/engine-graduation.ts:100-116]`, `[src/core/persistence/graduation-copy.ts]()`, `[src/core/persistence/graduation-digest.ts]()`, `[src/core/persistence/graduation-verify.ts]()`

---

## 5. Drain, Fences & Custody Protocol

The orchestrator acquires a strict kernel lock on the local PGLite data directory (`src/core/pglite-lock.ts`) to prevent concurrent modification by agent loops or MCP servers.

1.  **Quiesce**: Autopilot loops and background sync worker jobs are paused (`quiesceAutopilot()`) [src/core/persistence/engine-graduation.ts:31]().
2.  **Drain**: Pending transactional write requests and log queues are drained to quiescence (`drainForGraduation()`) [src/core/persistence/engine-graduation.ts:96]() (`src/core/persistence/graduation-drain.ts`).
3.  **Fence**: Target and source databases receive transaction fencing triggers via `installGraduationFence()` to reject uncoordinated writes (`src/core/persistence/graduation-schema.ts`).
4.  **Manifest State**: State changes are written durably to `<GBRAIN_HOME>/graduation-manifest.json` and tracked against allowable state machines defined in `MANIFEST_TRANSITIONS` [src/core/persistence/engine-graduation.types.ts:33-34](). The manifest is the only file holding target URLs [docs/architecture/key-files/core-persistence-graduation.md:13]().

Sources: `[src/core/persistence/engine-graduation.ts:1-16]`, `[src/core/pglite-lock.ts]()`, `[src/core/persistence/graduation-drain.ts]()`, `[src/core/persistence/graduation-schema.ts]()`, `[src/core/persistence/engine-graduation.types.ts:33-34]`, `[docs/architecture/key-files/core-persistence-graduation.md:13]()`

---

## 6. Rollback Mechanics

If verification fails or an explicit rollback is requested before final clean-up, the rollback subsystem (`src/core/persistence/graduation-losses.ts`) computes potential data loss metrics (`LossKind`: `user_data`, `operational`, `security`) and reverses the routing switch.

The source engine's write authority is restored by lifting the graduation fence (`dropGraduationFence()`), releasing the target database state to `rolled_back` or `abandoned`, and re-enabling local PGLite operations. Rollback before cutover abandons the target; after cutover, it requires the retained copy of the source data [docs/architecture/key-files/core-persistence-graduation.md:13]().

Sources: `[src/core/persistence/engine-graduation.ts:70-75]`, `[src/core/persistence/graduation-losses.ts]()`, `[src/core/persistence/graduation-schema.ts]()`, `[docs/architecture/key-files/core-persistence-graduation.md:13]()`

---

## 7. CLI Interface: `gbrain migrate-graduation`

The CLI entrypoint for orchestrating graduation is implemented in `src/cli/subcommands.ts` and `src/commands/migrate-engine.ts`. It accepts subcommands to inspect status, plan migrations, execute the run sequence, resume from checkpoints, or trigger rollbacks. The command `gbrain migrate-engine` is an alias for `gbrain migrate-graduation`.

```bash
# Plan a graduation to a remote Postgres instance
gbrain migrate-engine --to postgres --url-env GBRAIN_TARGET_URL --plan

# Execute graduation run
gbrain migrate-engine --to postgres --url-env GBRAIN_TARGET_URL --run --yes --expect-plan-hash <hash>

# Check graduation progress/status
gbrain migrate-engine --status

# Resume a paused or interrupted graduation
gbrain migrate-engine --resume --yes

# Rollback a graduation
gbrain migrate-engine --rollback --yes
```

Sources: `[src/cli/subcommands.ts]()`, `[src/commands/migrate-engine.ts]()`, `[src/core/persistence/graduation-errors.ts:45-48]()`

---

