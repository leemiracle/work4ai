<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Backup & Restore · fetched 2026-11-17 -->

# Backup & Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/backup-verify-stream.txt](config/test-lines-allocations/backup-verify-stream.txt)
- [config/test-lines-allocations/kk-stale-captures.txt](config/test-lines-allocations/kk-stale-captures.txt)
- [docs/cli/backup.md](docs/cli/backup.md)
- [docs/cli/update/repair-and-recovery.md](docs/cli/update/repair-and-recovery.md)
- [scripts/perf/backup-verify-fixture.mjs](scripts/perf/backup-verify-fixture.mjs)
- [scripts/perf/backup-verify-measure.mjs](scripts/perf/backup-verify-measure.mjs)
- [scripts/perf/backup-verify-rusage.c](scripts/perf/backup-verify-rusage.c)
- [src/agents/embedded-agent-subscribe.commentary-display.test.ts](src/agents/embedded-agent-subscribe.commentary-display.test.ts)
- [src/agents/embedded-agent-subscribe.provider-events.test-support.ts](src/agents/embedded-agent-subscribe.provider-events.test-support.ts)
- [src/channels/plugins/contracts/test-helpers/registry-plugin.ts](src/channels/plugins/contracts/test-helpers/registry-plugin.ts)
- [src/cli/program/error-output.test.ts](src/cli/program/error-output.test.ts)
- [src/cli/program/register.agent.test.ts](src/cli/program/register.agent.test.ts)
- [src/cli/program/register.backup.offsite.test.ts](src/cli/program/register.backup.offsite.test.ts)
- [src/cli/program/register.maintenance.test.ts](src/cli/program/register.maintenance.test.ts)
- [src/cli/program/register.onboard.test.ts](src/cli/program/register.onboard.test.ts)
- [src/cli/program/register.status-health-sessions.test.ts](src/cli/program/register.status-health-sessions.test.ts)
- [src/cli/program/root-command-descriptions.test.ts](src/cli/program/root-command-descriptions.test.ts)
- [src/cli/security-cli.ts](src/cli/security-cli.ts)
- [src/cli/update-cli/status.recovery.test.ts](src/cli/update-cli/status.recovery.test.ts)
- [src/cli/update-cli/status.ts](src/cli/update-cli/status.ts)
- [src/cli/update-cli/update-command-capture-cleanup.test.ts](src/cli/update-cli/update-command-capture-cleanup.test.ts)
- [src/cli/update-cli/update-command-filesystem-snapshot.test-support.ts](src/cli/update-cli/update-command-filesystem-snapshot.test-support.ts)
- [src/commands/backup-git.test.ts](src/commands/backup-git.test.ts)
- [src/commands/backup-git.ts](src/commands/backup-git.ts)
- [src/commands/backup-legacy-hardlinks.test.ts](src/commands/backup-legacy-hardlinks.test.ts)
- [src/commands/backup-outcome.test.ts](src/commands/backup-outcome.test.ts)
- [src/commands/backup-record.ts](src/commands/backup-record.ts)
- [src/commands/backup-remote.ts](src/commands/backup-remote.ts)
- [src/commands/backup-restore.test.ts](src/commands/backup-restore.test.ts)
- [src/commands/backup-restore.ts](src/commands/backup-restore.ts)
- [src/commands/backup-schedule.test.ts](src/commands/backup-schedule.test.ts)
- [src/commands/backup-schedule.ts](src/commands/backup-schedule.ts)
- [src/commands/backup-shared.test.ts](src/commands/backup-shared.test.ts)
- [src/commands/backup-shared.ts](src/commands/backup-shared.ts)
- [src/commands/backup-sqlite.test.ts](src/commands/backup-sqlite.test.ts)
- [src/commands/backup-verify-completeness.test.ts](src/commands/backup-verify-completeness.test.ts)
- [src/commands/backup-verify-manifest.ts](src/commands/backup-verify-manifest.ts)
- [src/commands/backup-verify-spool.ts](src/commands/backup-verify-spool.ts)
- [src/commands/backup-verify.test.ts](src/commands/backup-verify.test.ts)
- [src/commands/backup-verify.ts](src/commands/backup-verify.ts)
- [src/commands/backup.create-verify.test.ts](src/commands/backup.create-verify.test.ts)
- [src/commands/backup.test-support.ts](src/commands/backup.test-support.ts)
- [src/commands/backup.test.ts](src/commands/backup.test.ts)
- [src/commands/backup.ts](src/commands/backup.ts)
- [src/commands/channels/status.runtime.ts](src/commands/channels/status.runtime.ts)
- [src/commands/doctor-maintenance.settlement.test-support.ts](src/commands/doctor-maintenance.settlement.test-support.ts)
- [src/commands/doctor-original-capture.test.ts](src/commands/doctor-original-capture.test.ts)
- [src/commands/doctor-original-capture.ts](src/commands/doctor-original-capture.ts)
- [src/commands/doctor-sqlite-nocow.test.ts](src/commands/doctor-sqlite-nocow.test.ts)
- [src/commands/doctor-update-schema-guard.test.ts](src/commands/doctor-update-schema-guard.test.ts)
- [src/commands/update-capture-cleanup.ts](src/commands/update-capture-cleanup.ts)
- [src/commands/update-cleanup-unmanifested.ts](src/commands/update-cleanup-unmanifested.ts)
- [src/config/sessions/session-accessor.transcript-owner.test.ts](src/config/sessions/session-accessor.transcript-owner.test.ts)
- [src/flows/doctor-health.update-schema.test.ts](src/flows/doctor-health.update-schema.test.ts)
- [src/gateway/gateway-acp-bind.live.test.ts](src/gateway/gateway-acp-bind.live.test.ts)
- [src/infra/backup-create.ts](src/infra/backup-create.ts)
- [src/infra/doctor-capture-reuse.ts](src/infra/doctor-capture-reuse.ts)
- [src/infra/update-database-backup.test.ts](src/infra/update-database-backup.test.ts)
- [src/infra/update-database-backup.ts](src/infra/update-database-backup.ts)
- [src/infra/update-recovery-backup-reader.ts](src/infra/update-recovery-backup-reader.ts)
- [src/infra/update-recovery-backup-status.ts](src/infra/update-recovery-backup-status.ts)
- [src/infra/update-recovery-baseline-capture.ts](src/infra/update-recovery-baseline-capture.ts)
- [src/plugins/plugin-state-operation-source.test.ts](src/plugins/plugin-state-operation-source.test.ts)
- [src/plugins/plugin-state-operation-source.ts](src/plugins/plugin-state-operation-source.ts)
- [src/snapshot/export-envelope.test.ts](src/snapshot/export-envelope.test.ts)
- [src/snapshot/git-backup.test.ts](src/snapshot/git-backup.test.ts)
- [src/snapshot/local-repository.ts](src/snapshot/local-repository.ts)
- [src/state/openclaw-state-db-readonly.source-identity.test.ts](src/state/openclaw-state-db-readonly.source-identity.test.ts)
- [src/state/openclaw-state-db-readonly.test.ts](src/state/openclaw-state-db-readonly.test.ts)
- [src/state/openclaw-state.worker.summary.test.ts](src/state/openclaw-state.worker.summary.test.ts)

</details>



## Purpose & Scope
This page documents the backup, recovery, and persistence maintenance subsystems within OpenClaw. It covers the backup CLI interface (`openclaw backup`), archive creation and verification pipelines, SQLite database snapshotting and journaling (`[docs/cli/backup.md:1-54](), [src/infra/update-database-backup.ts:1-107]()`), resource inventory discovery, integrity verification protocols (`[src/commands/backup-verify.ts:1-58](), [src/infra/update-database-backup.ts:1-76]()`), maintenance and space reclamation, and storage-change handling across schema upgrades (`[src/cli/update/repair-and-recovery.md:13-118](), [src/infra/update-recovery-baseline-capture.ts:112-168]()`). OpenClaw relies on robust persistence for control-plane state (the shared state database `state/openclaw.sqlite`), per-agent runtime stores (`agent/openclaw-agent.sqlite`), configuration files, and authentication profiles.

Sources: `[docs/cli/backup.md:1-54](), [src/infra/update-database-backup.ts:1-107](), [src/commands/backup-verify.ts:1-58](), [src/cli/update/repair-and-recovery.md:13-118](), [src/infra/update-recovery-baseline-capture.ts:112-168]()`

---

## Backup CLI & Archive Creation
The backup subsystem is driven via the CLI interface implemented around `openclaw backup create` and related subcommands. Archive creation packages the active configuration, authentication profiles, credential stores, SQLite state databases, and optional agent workspaces into a standardized `.tar.gz` archive (`[docs/cli/backup.md:1-22](), [src/infra/update-database-backup.ts:29-107]()`).

When `createUpdateDatabaseBackup` or corresponding backup routines execute, they generate unique archive roots and paths using timestamped structures `[src/infra/update-database-backup.ts:62-97]()`. Source paths are encoded into traversal-safe archive payload paths using path validation policies (`[src/commands/backup-verify.ts:7-15]`).

Volatile runtime artifacts—such as active transport sockets, PID files, logs, and temporary caches—are dynamically filtered out. The archive embeds a schema-version manifest containing resolved source paths, configured agent roots, and asset metadata (`[docs/cli/backup.md:107-109]`, `[src/commands/backup-verify-manifest.ts:31-39]()`). PostgreSQL stores are exported from a `REPEATABLE READ READ ONLY` snapshot when the Gateway is running, or under offline maintenance custody when stopped (`[docs/cli/backup.md:68-88]()`).

### Diagram: Backup Archive Creation Pipeline
```mermaid
graph TD
    A["openclaw backup create"] --> B["createUpdateDatabaseBackup"]
    B --> C["discoverUpdateStateSchemaInspectionInProcess"]
    C --> D["createUpdateDatabaseBackupInProcess"]
    D --> E["writeTarArchiveWithRetry"]
    E --> F["manifest.json + payload"]

    subgraph "Code Entities"
    B -.-> S1["src/infra/update-database-backup.ts:29-31"]
    C -.-> S2["src/infra/update-candidate-state.ts:43-45"]
    D -.-> S3["src/infra/update-database-backup.ts:29-31"]
    E -.-> S4["src/commands/backup-verify.ts:4-46"]
    end
```

Sources: `[docs/cli/backup.md:1-109](), [src/infra/update-database-backup.ts:29-107](), [src/commands/backup-verify.ts:4-46](), [src/infra/update-candidate-state.ts:43-45]()`

---

## Archive Verification & Restoration
The backup verification step ensures integrity before extraction or extraction deployment. The `openclaw backup verify` command executes `verifyBackupArchive` to validate structural invariants (`[docs/cli/backup.md:41-43](), [src/commands/backup-verify.ts:30-46]()`).

Verification performs the following checks:
1. Confirms the archive contains root manifest declarations (`[docs/cli/backup.md:107-109]`, `[src/commands/backup-verify.ts:30-39]()`).
2. Rejects traversal-style paths, unsafe symbolic links, and malicious sidecars (`[docs/cli/backup.md:107-109]`, `[src/commands/backup-verify.ts:7-15]()`).
3. Confirms every manifest-declared payload file exists on disk within the tarball (`[docs/cli/backup.md:107-109](), [src/commands/backup-verify.ts:30-39]()`).
4. Validates individual SQLite snapshot file headers and runs full integrity checks on canonical databases (`[docs/cli/backup.md:41-43]`, `[src/commands/backup-verify.ts:19-23]()`).

Restoring an archive is handled by `openclaw backup restore`, which extracts files into a fresh staging directory (`[docs/cli/backup.md:43-52]()`). The target directory must not exist or must be empty, preventing accidental overwrites of live state.

<Warning>
  Restoring an archive rolls back application state. Cryptographic credentials with ratchet states (such as WhatsApp sessions) may desynchronize and require relinking. Plugin package contents in `node_modules` are omitted and must be reinstalled (`[docs/cli/backup.md:68-88]()`).
</Warning>

Sources: `[docs/cli/backup.md:41-109](), [src/commands/backup-verify.ts:7-46]()`

---

## SQLite Snapshotting & Dedicated Backups
Beyond full tarball archives, OpenClaw supports dedicated SQLite database snapshots via `openclaw backup sqlite create` (`[docs/cli/backup.md:46-51]()`).

The classification and snapshotting pipeline inspects database files, handles WAL (Write-Ahead Log) synchronization, and strips volatile or ephemeral table pages when appropriate (`[src/infra/update-database-backup.ts:140-173]`). Snapshots can be independently listed (`openclaw backup sqlite list`), verified against scratch databases (`openclaw backup sqlite verify --scratch`), and restored (`openclaw backup sqlite restore`) (`[docs/cli/backup.md:46-51](), [src/commands/backup-verify.ts:16-23]()`).

### Diagram: SQLite Snapshotting Architecture
```mermaid
graph TD
    A["openclaw backup sqlite create"] --> B["inspectRestorableDatabaseFiles"]
    B --> C["createUpdateDatabaseBackupInProcess"]
    C --> D["Snapshot Repository"]
    D --> E["openclaw backup sqlite verify"]
    E --> F["assertSqliteIntegrity"]

    subgraph "Code Entity Mapping"
    B -.-> C1["src/infra/update-database-backup.ts:140-173"]
    C -.-> C2["src/infra/update-database-backup.ts:29-31"]
    E -.-> C3["src/commands/backup-verify.ts:19-23"]
    F -.-> C4["src/commands/backup-verify.ts:23"]
    end
```

Sources: `[docs/cli/backup.md:46-62](), [src/infra/update-database-backup.ts:29-31, 140-173](), [src/commands/backup-verify.ts:19-23]()`

---

## Resource Inventory Discovery
Backup planning requires discovering state directories, active agent roots, and regenerable files. Inventory capture routines such as `collectUpdateCaptureInventory` and `collectCaptureRootInventory` define traversal rules to scope what gets included in an archive or update recovery snapshot (`[src/commands/update-capture-cleanup.ts:104-124]()`).

Agent roots and database bindings are dynamically queried via state schema inspection routines (`[src/infra/update-database-backup.ts:43-49]()`), ensuring custom agent data locations configured outside the primary state directory are correctly inventoried and backed up or skipped according to exclusion policies.

Sources: `[src/commands/update-capture-cleanup.ts:104-124](), [src/infra/update-database-backup.ts:43-49]()`

---

## Maintenance, Reclamation & Integrity Verification
OpenClaw manages database integrity and disk reclamation via admission checks, clean-close seals, and explicit maintenance routines.

### Admission and Integrity Checks
Admission validates SQLite format, schema, required indexes, and required integrity once per physical database per process load. Each owned database uses recovery baseline validation to verify that manifests and payloads match their cryptographic hashes (`[src/infra/update-recovery-backup-reader.ts:48-82]()`).

Integrity verification flows check for WAL corruption, mismatched inventory entries, or process death indicators and execute database integrity checks accordingly (`[src/commands/backup-verify.ts:19-23](), [src/infra/update-recovery-backup-reader.ts:60-78]()`).

Sources: `[src/infra/update-recovery-backup-reader.ts:48-82](), [src/commands/backup-verify.ts:19-23]()`

---

## Storage-Change Handling Across Upgrades & Recovery
When OpenClaw upgrades across database schema versions, strict runtime safety rules apply.

### Session Writer Validation and Schema Migrations
Session writer validation ensures that per-agent session writes conform to accepted column-promotion and serialization rules. Older binaries refuse new database schemas, requiring recovery from a verified pre-upgrade backup paired with its matching binary (`[docs/cli/update/repair-and-recovery.md:74-82]()`).

When updates fail or migrations encounter errors, `openclaw update repair` and `openclaw triage` facilitate diagnosis, service inspection, and verified rollback (`[docs/cli/update/repair-and-recovery.md:13-118]()`). The capture of original pre-upgrade states via `captureUpdateRecoveryBaseline` (`[src/infra/update-recovery-baseline-capture.ts:112-168]()`) ensures that manual recovery paths remain viable without compromising active database leases.

Sources: `[docs/cli/update/repair-and-recovery.md:13-118](), [src/infra/update-recovery-baseline-capture.ts:112-168]()`

---

