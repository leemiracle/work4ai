<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page State Databases & Migrations · fetched 2026-11-19 -->

# State Databases & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/ci-transcript-predicate-closure.txt](config/test-lines-allocations/ci-transcript-predicate-closure.txt)
- [config/test-lines-allocations/compatibility-binding-type-batches.txt](config/test-lines-allocations/compatibility-binding-type-batches.txt)
- [config/test-lines-allocations/database-port-preparation-diagnostics.txt](config/test-lines-allocations/database-port-preparation-diagnostics.txt)
- [config/test-lines-allocations/database-worker-symbol-queries.txt](config/test-lines-allocations/database-worker-symbol-queries.txt)
- [config/test-lines-allocations/derived-index-admission.txt](config/test-lines-allocations/derived-index-admission.txt)
- [config/test-lines-allocations/postgres-credential-env-isolation.txt](config/test-lines-allocations/postgres-credential-env-isolation.txt)
- [docs/gateway/postgresql.md](docs/gateway/postgresql.md)
- [docs/install/backups.md](docs/install/backups.md)
- [docs/reference/database-engines.md](docs/reference/database-engines.md)
- [docs/reference/database-schemas.md](docs/reference/database-schemas.md)
- [docs/reference/database-schemas/integrity-and-recovery.md](docs/reference/database-schemas/integrity-and-recovery.md)
- [docs/reference/database-schemas/layout.md](docs/reference/database-schemas/layout.md)
- [docs/reference/database-schemas/worker-access-inventory.md](docs/reference/database-schemas/worker-access-inventory.md)
- [docs/reference/session-management-compaction/maintenance.md](docs/reference/session-management-compaction/maintenance.md)
- [packages/worker-runtime/src/index.ts](packages/worker-runtime/src/index.ts)
- [scripts/check-database-worker-ratchet.mts](scripts/check-database-worker-ratchet.mts)
- [scripts/database-worker-inventory.mjs](scripts/database-worker-inventory.mjs)
- [scripts/lib/database-worker-compat.mts](scripts/lib/database-worker-compat.mts)
- [scripts/lib/database-worker-inventory-cache.mts](scripts/lib/database-worker-inventory-cache.mts)
- [scripts/lib/native-typescript.mts](scripts/lib/native-typescript.mts)
- [scripts/lib/postgres-agent-conformance.mts](scripts/lib/postgres-agent-conformance.mts)
- [scripts/perf/agent-db-inspection-close-measure.mjs](scripts/perf/agent-db-inspection-close-measure.mjs)
- [scripts/perf/agent-prepare-write-measure.mjs](scripts/perf/agent-prepare-write-measure.mjs)
- [scripts/perf/archive-record-framing-measure.mjs](scripts/perf/archive-record-framing-measure.mjs)
- [scripts/perf/archive-worker-retention-measure.ts](scripts/perf/archive-worker-retention-measure.ts)
- [scripts/perf/derived-index-admission-measure.ts](scripts/perf/derived-index-admission-measure.ts)
- [scripts/perf/inspection-read-admission.ts](scripts/perf/inspection-read-admission.ts)
- [scripts/perf/pg-pool-lifecycle.mts](scripts/perf/pg-pool-lifecycle.mts)
- [scripts/perf/pg-pool-topology.mts](scripts/perf/pg-pool-topology.mts)
- [scripts/perf/session-archive-staging-measure.ts](scripts/perf/session-archive-staging-measure.ts)
- [scripts/perf/session-cold-restore-memory.ts](scripts/perf/session-cold-restore-memory.ts)
- [scripts/perf/session-cost-usage-cold-read.ts](scripts/perf/session-cost-usage-cold-read.ts)
- [scripts/perf/worker-cold-fixture.ts](scripts/perf/worker-cold-fixture.ts)
- [scripts/perf/worker-creation-preload.mjs](scripts/perf/worker-creation-preload.mjs)
- [src/agents/cli-runner/session-history.async.test.ts](src/agents/cli-runner/session-history.async.test.ts)
- [src/agents/embedded-agent-runner/delivery-evidence.test.ts](src/agents/embedded-agent-runner/delivery-evidence.test.ts)
- [src/agents/embedded-agent-runner/delivery-evidence.ts](src/agents/embedded-agent-runner/delivery-evidence.ts)
- [src/agents/embedded-agent-runner/message-visibility.ts](src/agents/embedded-agent-runner/message-visibility.ts)
- [src/agents/embedded-agent-runner/run/attempt-stream-prepare.reply-promotion.test-support.ts](src/agents/embedded-agent-runner/run/attempt-stream-prepare.reply-promotion.test-support.ts)
- [src/agents/harness/context-engine-turn-attempt.test.ts](src/agents/harness/context-engine-turn-attempt.test.ts)
- [src/agents/sandbox/sanitize-env-vars.ts](src/agents/sandbox/sanitize-env-vars.ts)
- [src/auto-reply/reply/conversation-turn-capture.test.ts](src/auto-reply/reply/conversation-turn-capture.test.ts)
- [src/cli/database-ownership.process.test.ts](src/cli/database-ownership.process.test.ts)
- [src/cli/program/register.database.ts](src/cli/program/register.database.ts)
- [src/commands/__snapshots__/doctor-database-diagnostics.postgres.test.ts.snap](src/commands/__snapshots__/doctor-database-diagnostics.postgres.test.ts.snap)
- [src/commands/__snapshots__/doctor-database-diagnostics.test.ts.snap](src/commands/__snapshots__/doctor-database-diagnostics.test.ts.snap)
- [src/commands/doctor-agent-deletion-journal.test.ts](src/commands/doctor-agent-deletion-journal.test.ts)
- [src/commands/doctor-database-diagnostics.test-support.ts](src/commands/doctor-database-diagnostics.test-support.ts)
- [src/commands/doctor-database-port-context.ts](src/commands/doctor-database-port-context.ts)
- [src/commands/doctor-database-port-memory-concurrency.test.ts](src/commands/doctor-database-port-memory-concurrency.test.ts)
- [src/commands/doctor-database-port-memory-concurrency.ts](src/commands/doctor-database-port-memory-concurrency.ts)
- [src/commands/doctor-database-port-memory.test.ts](src/commands/doctor-database-port-memory.test.ts)
- [src/commands/doctor-database-port-memory.ts](src/commands/doctor-database-port-memory.ts)
- [src/commands/doctor-database-port-migrations.ts](src/commands/doctor-database-port-migrations.ts)
- [src/commands/doctor-database-port-state.ts](src/commands/doctor-database-port-state.ts)
- [src/commands/doctor-database-port.test.ts](src/commands/doctor-database-port.test.ts)
- [src/commands/doctor-database-port.ts](src/commands/doctor-database-port.ts)
- [src/commands/doctor-session-incognito-key-repair-state.ts](src/commands/doctor-session-incognito-key-repair-state.ts)
- [src/config/sessions/session-accessor.sqlite-archive-read.ts](src/config/sessions/session-accessor.sqlite-archive-read.ts)
- [src/config/sessions/session-accessor.sqlite-archive-session.ts](src/config/sessions/session-accessor.sqlite-archive-session.ts)
- [src/config/sessions/session-accessor.sqlite-archive-stream.ts](src/config/sessions/session-accessor.sqlite-archive-stream.ts)
- [src/config/sessions/session-accessor.sqlite-archive-timeout.test-support.mjs](src/config/sessions/session-accessor.sqlite-archive-timeout.test-support.mjs)
- [src/config/sessions/session-accessor.sqlite-archive-types.ts](src/config/sessions/session-accessor.sqlite-archive-types.ts)
- [src/config/sessions/session-accessor.sqlite-archive.byte-limit.test.ts](src/config/sessions/session-accessor.sqlite-archive.byte-limit.test.ts)
- [src/config/sessions/session-accessor.sqlite-archive.ts](src/config/sessions/session-accessor.sqlite-archive.ts)
- [src/config/sessions/session-accessor.sqlite-archive.worker.ts](src/config/sessions/session-accessor.sqlite-archive.worker.ts)
- [src/config/sessions/session-accessor.sqlite-reclamation-reuse.test.ts](src/config/sessions/session-accessor.sqlite-reclamation-reuse.test.ts)
- [src/config/sessions/session-accessor.sqlite-reclamation-worker.test.ts](src/config/sessions/session-accessor.sqlite-reclamation-worker.test.ts)
- [src/config/sessions/session-accessor.sqlite-reset.ts](src/config/sessions/session-accessor.sqlite-reset.ts)
- [src/config/sessions/session-accessor.sqlite-transcript-metadata-read.ts](src/config/sessions/session-accessor.sqlite-transcript-metadata-read.ts)
- [src/config/sessions/session-accessor.sqlite-worker-coordination.ts](src/config/sessions/session-accessor.sqlite-worker-coordination.ts)
- [src/config/sessions/session-cold-storage-chunks.ts](src/config/sessions/session-cold-storage-chunks.ts)
- [src/config/sessions/session-cold-storage-codec.ts](src/config/sessions/session-cold-storage-codec.ts)
- [src/config/sessions/session-cold-storage-prepare.ts](src/config/sessions/session-cold-storage-prepare.ts)
- [src/config/sessions/session-cold-storage-selection.ts](src/config/sessions/session-cold-storage-selection.ts)
- [src/config/sessions/session-cold-storage-worker.test.ts](src/config/sessions/session-cold-storage-worker.test.ts)
- [src/config/sessions/session-cold-storage-worker.ts](src/config/sessions/session-cold-storage-worker.ts)
- [src/config/sessions/session-cold-storage.chunks.test.ts](src/config/sessions/session-cold-storage.chunks.test.ts)
- [src/config/sessions/session-cold-storage.lifecycle.test.ts](src/config/sessions/session-cold-storage.lifecycle.test.ts)
- [src/config/sessions/session-cold-storage.ts](src/config/sessions/session-cold-storage.ts)
- [src/config/sessions/session-cold-storage.types.ts](src/config/sessions/session-cold-storage.types.ts)
- [src/config/sessions/session-transcript-assistant-read.ts](src/config/sessions/session-transcript-assistant-read.ts)
- [src/config/sessions/session-transcript-events.ts](src/config/sessions/session-transcript-events.ts)
- [src/config/sessions/session-transcript-match.worker.test.ts](src/config/sessions/session-transcript-match.worker.test.ts)
- [src/config/zod-schema.database.ts](src/config/zod-schema.database.ts)
- [src/gateway/server-database-engine.credentials.test.ts](src/gateway/server-database-engine.credentials.test.ts)
- [src/gateway/server-database-engine.ts](src/gateway/server-database-engine.ts)
- [src/gateway/server-methods/sessions-read-visibility.test.ts](src/gateway/server-methods/sessions-read-visibility.test.ts)
- [src/gateway/server.roles-allowlist-update.test.ts](src/gateway/server.roles-allowlist-update.test.ts)
- [src/infra/client-credential-restore.ts](src/infra/client-credential-restore.ts)
- [src/infra/database-engine/admission-scope.ts](src/infra/database-engine/admission-scope.ts)
- [src/infra/database-engine/admitted-diagnostics.test.ts](src/infra/database-engine/admitted-diagnostics.test.ts)
- [src/infra/database-engine/admitted-diagnostics.ts](src/infra/database-engine/admitted-diagnostics.ts)
- [src/infra/database-engine/agent-port-projections.ts](src/infra/database-engine/agent-port-projections.ts)
- [src/infra/database-engine/agent-port.postgres.test.ts](src/infra/database-engine/agent-port.postgres.test.ts)
- [src/infra/database-engine/bridge-prestart.test.ts](src/infra/database-engine/bridge-prestart.test.ts)
- [src/infra/database-engine/bridge-prestart.ts](src/infra/database-engine/bridge-prestart.ts)
- [src/infra/database-engine/config.test.ts](src/infra/database-engine/config.test.ts)
- [src/infra/database-engine/config.ts](src/infra/database-engine/config.ts)
- [src/infra/database-engine/context.ts](src/infra/database-engine/context.ts)
- [src/infra/database-engine/diagnostics.test.ts](src/infra/database-engine/diagnostics.test.ts)
- [src/infra/database-engine/diagnostics.ts](src/infra/database-engine/diagnostics.ts)
- [src/infra/database-engine/matrix-roots.postgres.test.ts](src/infra/database-engine/matrix-roots.postgres.test.ts)
- [src/infra/database-engine/memory-public.postgres.test.ts](src/infra/database-engine/memory-public.postgres.test.ts)
- [src/infra/database-engine/physical-facts-contract.ts](src/infra/database-engine/physical-facts-contract.ts)
- [src/infra/database-engine/port-command-refusals.postgres.test.ts](src/infra/database-engine/port-command-refusals.postgres.test.ts)
- [src/infra/database-engine/port-command.credentials-local.test.ts](src/infra/database-engine/port-command.credentials-local.test.ts)
- [src/infra/database-engine/port-command.integration.test.ts](src/infra/database-engine/port-command.integration.test.ts)
- [src/infra/database-engine/port-command.mixed.integration.test.ts](src/infra/database-engine/port-command.mixed.integration.test.ts)
- [src/infra/database-engine/port-command.test.ts](src/infra/database-engine/port-command.test.ts)
- [src/infra/database-engine/port-command.worker.ts](src/infra/database-engine/port-command.worker.ts)
- [src/infra/database-engine/port-descriptor.ts](src/infra/database-engine/port-descriptor.ts)
- [src/infra/database-engine/port-provider.ts](src/infra/database-engine/port-provider.ts)
- [src/infra/database-engine/port-types.ts](src/infra/database-engine/port-types.ts)
- [src/infra/database-engine/port.worker.ts](src/infra/database-engine/port.worker.ts)
- [src/infra/database-engine/reserved-incognito.conformance.test.ts](src/infra/database-engine/reserved-incognito.conformance.test.ts)
- [src/infra/database-engine/state-port-descriptor.ts](src/infra/database-engine/state-port-descriptor.ts)
- [src/infra/database-engine/types.ts](src/infra/database-engine/types.ts)
- [src/infra/database-port-recovery.ts](src/infra/database-port-recovery.ts)
- [src/infra/host-env-security.ts](src/infra/host-env-security.ts)
- [src/infra/postgres-sync/bridge-prestart.test.ts](src/infra/postgres-sync/bridge-prestart.test.ts)
- [src/infra/postgres-sync/bridge-prestart.ts](src/infra/postgres-sync/bridge-prestart.ts)
- [src/infra/postgres-sync/bridge.worker.ts](src/infra/postgres-sync/bridge.worker.ts)
- [src/infra/postgres-sync/connection.test.ts](src/infra/postgres-sync/connection.test.ts)
- [src/infra/postgres-sync/connection.ts](src/infra/postgres-sync/connection.ts)
- [src/infra/postgres-sync/idle-bridges.ts](src/infra/postgres-sync/idle-bridges.ts)
- [src/infra/postgres-sync/pool.ts](src/infra/postgres-sync/pool.ts)
- [src/infra/postgres-sync/protocol.ts](src/infra/postgres-sync/protocol.ts)
- [src/infra/postgres-sync/reuse.postgres.test.ts](src/infra/postgres-sync/reuse.postgres.test.ts)
- [src/infra/sqlite-file-generation-worker.ts](src/infra/sqlite-file-generation-worker.ts)
- [src/infra/sqlite-handle-lifecycle.ts](src/infra/sqlite-handle-lifecycle.ts)
- [src/infra/sqlite-index-schema.ts](src/infra/sqlite-index-schema.ts)
- [src/infra/sqlite-integrity.ts](src/infra/sqlite-integrity.ts)
- [src/infra/sqlite-store.worker.ts](src/infra/sqlite-store.worker.ts)
- [src/infra/sqlite-terminal-open-latch.test.ts](src/infra/sqlite-terminal-open-latch.test.ts)
- [src/infra/sqlite-terminal-open-latch.ts](src/infra/sqlite-terminal-open-latch.ts)
- [src/infra/sqlite-wal.agent-admission.test.ts](src/infra/sqlite-wal.agent-admission.test.ts)
- [src/infra/sqlite-worker-contract.ts](src/infra/sqlite-worker-contract.ts)
- [src/infra/sqlite-worker-store.ts](src/infra/sqlite-worker-store.ts)
- [src/infra/sqlite-worker-terminal-admission.test.ts](src/infra/sqlite-worker-terminal-admission.test.ts)
- [src/infra/worker-task-server.test.ts](src/infra/worker-task-server.test.ts)
- [src/infra/worker-task-server.ts](src/infra/worker-task-server.ts)
- [src/infra/worker-task-transport.ts](src/infra/worker-task-transport.ts)
- [src/state/agent-database-admission.ts](src/state/agent-database-admission.ts)
- [src/state/agent-database-startup-integrity.ts](src/state/agent-database-startup-integrity.ts)
- [src/state/agent-deletion-journal-recovery.test.ts](src/state/agent-deletion-journal-recovery.test.ts)
- [src/state/agent-deletion-journal-recovery.ts](src/state/agent-deletion-journal-recovery.ts)
- [src/state/openclaw-agent-db-borrower.ts](src/state/openclaw-agent-db-borrower.ts)
- [src/state/openclaw-agent-db-close.ts](src/state/openclaw-agent-db-close.ts)
- [src/state/openclaw-agent-db-lease-provenance.ts](src/state/openclaw-agent-db-lease-provenance.ts)
- [src/state/openclaw-agent-db-lease.test.ts](src/state/openclaw-agent-db-lease.test.ts)
- [src/state/openclaw-agent-db-lease.ts](src/state/openclaw-agent-db-lease.ts)
- [src/state/openclaw-agent-db-lifecycle.ts](src/state/openclaw-agent-db-lifecycle.ts)
- [src/state/openclaw-agent-db-resources.ts](src/state/openclaw-agent-db-resources.ts)
- [src/state/openclaw-agent-db.integrity-cache.test.ts](src/state/openclaw-agent-db.integrity-cache.test.ts)
- [src/state/openclaw-agent-db.integrity-lease.test.ts](src/state/openclaw-agent-db.integrity-lease.test.ts)
- [src/state/openclaw-agent-db.integrity-recovery.test.ts](src/state/openclaw-agent-db.integrity-recovery.test.ts)
- [src/state/openclaw-agent-db.lease-owner.test.ts](src/state/openclaw-agent-db.lease-owner.test.ts)
- [src/state/openclaw-agent-db.postgres.test-support.ts](src/state/openclaw-agent-db.postgres.test-support.ts)
- [src/state/openclaw-agent-db.postgres.test.ts](src/state/openclaw-agent-db.postgres.test.ts)
- [src/state/openclaw-agent-db.test.ts](src/state/openclaw-agent-db.test.ts)
- [src/state/openclaw-agent-db.ts](src/state/openclaw-agent-db.ts)
- [src/state/openclaw-agent-db.wal.ts](src/state/openclaw-agent-db.wal.ts)
- [src/state/openclaw-agent-execution-native.ts](src/state/openclaw-agent-execution-native.ts)
- [src/state/openclaw-agent-execution.idle.test.ts](src/state/openclaw-agent-execution.idle.test.ts)
- [src/state/openclaw-agent-execution.integrity.test.ts](src/state/openclaw-agent-execution.integrity.test.ts)
- [src/state/openclaw-agent-execution.schema-admission.test.ts](src/state/openclaw-agent-execution.schema-admission.test.ts)
- [src/state/openclaw-agent-execution.ts](src/state/openclaw-agent-execution.ts)
- [src/state/openclaw-agent-execution.worker.ts](src/state/openclaw-agent-execution.worker.ts)
- [src/state/openclaw-agent-operation-context.ts](src/state/openclaw-agent-operation-context.ts)
- [src/state/openclaw-agent-session-transcript-archive-schema.ts](src/state/openclaw-agent-session-transcript-archive-schema.ts)
- [src/state/openclaw-agent-worker-store.test.ts](src/state/openclaw-agent-worker-store.test.ts)
- [src/state/openclaw-database-verify.test.ts](src/state/openclaw-database-verify.test.ts)
- [src/state/openclaw-state-db-schema-additive.ts](src/state/openclaw-state-db-schema-additive.ts)
- [test/scripts/check-database-worker-ratchet.test.ts](test/scripts/check-database-worker-ratchet.test.ts)
- [test/scripts/database-worker-compat.test.ts](test/scripts/database-worker-compat.test.ts)
- [test/sqlite-test-lifecycle.ts](test/sqlite-test-lifecycle.ts)

</details>



## Purpose and Scope

This document details OpenClaw's state management infrastructure, encompassing the global control-plane database (`openclaw-state-db`), per-agent data-plane databases (`openclaw-agent-db`), worker-only SQLite access tiers, worker pools and broker architecture, schema admission, integrity verification, leasing models, PostgreSQL engine support, and the database schema reference.

Sources: [src/state/openclaw-state-db.ts:1-113](), [docs/reference/database-schemas.md:1-22]()

---

## Global Control-Plane Database (`openclaw-state-db`)

The global control-plane database manages shared configuration state, registries, operator approvals, plugin state, update run ledgers, meeting transcripts, and cross-cutting runtime state. It resides by default at `~/.openclaw/state/openclaw.sqlite` [docs/reference/database-schemas.md:16-18]().

The primary entrypoint is defined in `src/state/openclaw-state-db.ts`, which coordinates database opening, permission checks, strict schema enforcement, and maintenance hooks [src/state/openclaw-state-db.ts:1-113]().

Key subsystems interacting with the global database include:
- **Schema Metadata & Versioning:** Tracks schema versions via `schema_meta` tables and SQLite `user_version` pragmas [src/state/openclaw-state-db.ts:1-120]().
- **Quarantine & Integrity:** Supports file integrity checks and quarantine lifecycles for corrupted files [src/state/openclaw-state-db.ts:46-48]().
- **Caching & Locking:** Manages single-connection caching (`openClawStateDatabaseCache`) and busy timeouts (`OPENCLAW_SQLITE_BUSY_TIMEOUT_MS`) [src/state/openclaw-state-db.ts:99-114]().

Sources: [src/state/openclaw-state-db.ts:1-120](), [docs/reference/database-schemas.md:1-22]()

---

## Per-Agent Database (`openclaw-agent-db`)

Agent-scoped persistent runtime state is isolated into individual SQLite databases, one per agent, located by default at `~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite` [docs/reference/database-schemas.md:16-19](). These databases store session transcripts, memory indices, conversation states, and auth tokens.

Managed via `src/state/openclaw-agent-db.ts`, the agent database infrastructure incorporates:
- **Registry & Lifecycle:** Tracks registered agent databases via `src/state/openclaw-agent-db-registry.ts` and handles handle caching, LRU eviction, and asynchronous cleanup.
- **Leasing & Concurrency:** Enforces exclusive maintenance and operational leases using `claimOpenClawAgentDatabaseLease` and `assertOpenClawAgentDatabaseLease` to prevent split-brain access across workers [src/state/openclaw-agent-db-lease.ts:146-170]().
- **Validation Caching:** Caches schema validation checks to eliminate redundant startup scans.

Sources: [src/state/openclaw-agent-db.ts:1-103](), [src/state/openclaw-agent-db-lease.ts:146-170](), [docs/reference/database-schemas.md:1-22]()

---

## Worker-Only SQLite Access Tiers & Worker Pools

To eliminate main-thread lock contention and ensure thread safety across concurrent gateway operations, OpenClaw classifies SQLite access into strict tiers and routes operations through dedicated worker processes (`src/state/openclaw-state-read.worker.ts`, `src/state/openclaw-state-worker-runtime.ts`) [docs/reference/database-schemas/worker-access-inventory.md:15-20]().

### Access Tiers
- **T1 (Runtime Exposure):** Request, event, or timer-driven access where callers require tracing or transaction synchronization [docs/reference/database-schemas/worker-access-inventory.md:17]().
- **T2 (Startup & Migration):** Boot, migration, or named lock/lease exception candidates [docs/reference/database-schemas/worker-access-inventory.md:17]().
- **T3 (CLI & Diagnostics):** CLI, Doctor, or developer one-shot commands [docs/reference/database-schemas/worker-access-inventory.md:17]().
- **W (Worker Implementations):** Worker-internal code where synchronous SQL execution is fully isolated [docs/reference/database-schemas/worker-access-inventory.md:17]().

The Gateway main thread owns live projections, caches, and caller authority, while actual query execution is offloaded to worker pools via `serveOwnedWorkerTasks` [src/state/openclaw-state-read.worker.ts:125-132]().

Diagram: Worker-Only Dispatch Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
      A["ClientRequest"] --> B["GatewayMainThread"]
      B --> C["WorkerDispatcher"]
    end
    subgraph CodeEntitySpace
      C --> D["serveOwnedWorkerTasks src/infra/worker-task-server.ts:77"]
      D --> E["prepareSharedStateCommand src/state/openclaw-state-worker-runtime.ts:69"]
      D --> F["executeSharedStateCommand src/state/openclaw-state-worker-runtime.ts:73"]
      F --> G["runOpenClawStateWriteTransaction src/state/openclaw-state-db.ts:58"]
    end
```

Sources: [docs/reference/database-schemas/worker-access.md:21-28](), [docs/reference/database-schemas/worker-access-inventory.md:15-39](), [src/state/openclaw-state-worker-runtime.ts:69-80](), [src/state/openclaw-state-read.worker.ts:125-132]()

---

## Schema Admission, Repair, & Integrity Verification

When databases open, OpenClaw validates structural integrity and schema versions once per physical database per process load using generators like `sqliteIntegrityCheckSteps` [src/infra/sqlite-integrity.ts:61-134]().

- **Physical Identity Verification:** Uses volume, inode, and stable birthtime checked via `fstat` to prevent race conditions or stale descriptor reuse [docs/reference/database-schemas/worker-access.md:34-42]().
- **Missing-Receipt Classes:**
  - *No verification receipt:* Validates owner, schema, and canonical indexes without a full-file scan if a background verifier is active [docs/reference/database-schemas/integrity-and-recovery.md:81-91]().
  - *Process death:* Skips synchronous page scans if the recorded lease belongs to a dead PID on the same host/boot, relying on SQLite WAL crash recovery [docs/reference/database-schemas/integrity-and-recovery.md:92-103]().
  - *Corruption risk:* Requires full integrity and foreign-key verification when provenance is unknown or foreign [docs/reference/database-schemas/integrity-and-recovery.md:104-107]().
- **Index Repair:** Missing or malformed canonical index definitions trigger an atomic DDL repair in the SQLite worker prior to agent admission [docs/reference/database-schemas/integrity-and-recovery.md:47-56]().

Sources: [docs/reference/database-schemas/worker-access.md:17-43](), [docs/reference/database-schemas/integrity-and-recovery.md:10-78](), [src/infra/sqlite-integrity.ts:61-134]()

---

## Leases & Concurrency Control

Cross-process ownership, update coordination, and maintenance locks are managed through robust lease stores and process verification checks such as `claimOpenClawAgentDatabaseLease` [src/state/openclaw-agent-db-lease.ts:146-170]().

- **Lock Payloads & Process Validation:** `assertPersistedStateDatabaseAccessAllowed` reads lease lock files and validates holder PIDs and process namespaces [src/infra/gateway-state-owner-record.ts:84-143]().
- **Stale Lock Detection:** `isGatewayStateOwnerDefinitelyStale` checks whether an owner process has exited or experienced a start-time collision before allowing recovery [src/infra/gateway-state-owner-record.ts:57-68]().
- **Write Scope Retention:** `retainSqliteDatabaseWriteScope` manages scoped write tokens and ensures thread safety for isolated write transactions [src/infra/sqlite-database-admission-record.ts:85-104]().

Sources: [src/state/openclaw-agent-db-lease.ts:146-170](), [src/infra/gateway-state-owner-record.ts:57-143](), [src/infra/sqlite-database-admission-record.ts:85-131]()

---

## PostgreSQL Engine Support & Migration

OpenClaw supports PostgreSQL 16–18 as an alternative database engine for the five configurable store families (`state`, `agent`, `workboard`, `logbook`, and `team-reports`), while SQLite remains the default [docs/gateway/postgresql.md:11-15]().

- **Connection Configuration:** Configured via `database.engine` and `database.postgres` settings, utilizing `SecretRef` objects for secure DSN resolution [docs/reference/database-engines.md:48-57]().
- **Connection Adapter:** `PostgresSyncConnection` provides a synchronous-compatible query abstraction over PostgreSQL connections, backed by dedicated statement caches and worker bridges (`src/infra/postgres-sync/bridge.worker.ts`) [src/infra/postgres-sync/connection.ts:1-50](), [src/infra/postgres-sync/bridge.worker.ts:1-189]().
- **Support Boundaries:** Daemon runtime pins (`control/services.sqlite`) always remain local to SQLite regardless of the shared-state engine configuration [docs/reference/database-engines.md:24-28]().

Sources: [docs/gateway/postgresql.md:11-46](), [docs/reference/database-engines.md:11-37](), [src/infra/postgres-sync/connection.ts:1-50](), [src/infra/postgres-sync/bridge.worker.ts:1-189]()

---

## Canonical Writer Validation & Storage Lifecycle

Under schema 25, the per-agent session writer owns exact row validity under a single Gateway writer contract, removing trigger-driven pending bookkeeping from canonical writes [docs/reference/database-schemas/storage-changes.md:10-18]().

- **Canonical Session Writers:** Validate the serialized node they already hold and persist its final validity directly with the entry [docs/reference/database-schemas/worker-access.md:11-13]().
- **Migration & Doctor Repair:** Offline import, Doctor repair, and main-key policy changes explicitly queue validation and revoke the shared readiness cell [docs/reference/database-schemas/worker-access.md:13-16]().
- **Committed Facts:** Commit receipts are process-local publication evidence, ensuring a confirmed write remains committed even if downstream delivery fails [docs/reference/database-schemas/storage-changes.md:35-42]().

Sources: [docs/reference/database-schemas/worker-access.md:11-16](), [docs/reference/database-schemas/storage-changes.md:10-42]()

---

## Database Schema Reference

The following table summarizes the key SQLite databases, default paths, and primary logical tables maintained by OpenClaw:

| Scope | Default Path | Primary Tables | Purpose |
| :--- | :--- | :--- | :--- |
| **Global Control Plane** | `~/.openclaw/state/openclaw.sqlite` | `schema_meta`, `update_runs`, `meeting_transcript_sessions`, `meeting_transcript_utterances`, `meeting_transcript_summaries`, `plugin_state_entries` | Shared configuration state, registries, approvals, plugin key-values, update records, and meeting transcript captures. |
| **Per-Agent Data Plane** | `~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite` | `schema_meta`, `session_conversations`, `memory_index_sources`, `diagnostic_events` | Agent-scoped session transcripts, memory indices, conversation states, and runtime logs. |

Diagram: Database Engine Adapter Routing Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
      A["EngineDatabaseRouter"] --> B["DatabaseStoreSelection"]
    end
    subgraph CodeEntitySpace
      B --> C["PostgresSyncConnection src/infra/postgres-sync/connection.ts:1"]
      B --> D["withEngineStoreAdmission src/infra/database-engine/admission-scope.ts:1"]
      C --> E["DatabaseSync node:sqlite"]
    end
```

Sources: [docs/reference/database-schemas.md:1-88](), [src/state/openclaw-state-db.ts:1-113](), [src/infra/postgres-sync/connection.ts:1-50]()

---

