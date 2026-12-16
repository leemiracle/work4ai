<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 8 Audit Trail and Rollback · fetched 2026-11-16 -->

# Audit Trail and Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/audit_attestation.rs](crates/nono-cli/src/audit_attestation.rs)
- [crates/nono-cli/src/audit_commands.rs](crates/nono-cli/src/audit_commands.rs)
- [crates/nono-cli/src/audit_integrity.rs](crates/nono-cli/src/audit_integrity.rs)
- [crates/nono-cli/src/audit_ledger.rs](crates/nono-cli/src/audit_ledger.rs)
- [crates/nono-cli/src/audit_session.rs](crates/nono-cli/src/audit_session.rs)
- [crates/nono-cli/src/rollback_runtime.rs](crates/nono-cli/src/rollback_runtime.rs)
- [crates/nono-cli/src/rollback_session.rs](crates/nono-cli/src/rollback_session.rs)
- [crates/nono-cli/src/state_paths.rs](crates/nono-cli/src/state_paths.rs)
- [crates/nono-cli/src/supervised_runtime.rs](crates/nono-cli/src/supervised_runtime.rs)
- [crates/nono-proxy/src/audit.rs](crates/nono-proxy/src/audit.rs)
- [crates/nono/src/audit.rs](crates/nono/src/audit.rs)
- [docs/cli/features/audit.mdx](docs/cli/features/audit.mdx)
- [docs/cli/internals/security-model.mdx](docs/cli/internals/security-model.mdx)

</details>



The Audit Trail and Rollback subsystems provide a tamper-evident record of agent activity and a mechanism for recovering filesystem state. These systems ensure that even if a sandboxed agent performs unauthorized or destructive actions, those actions are recorded in a verifiable log and can be reverted using content-addressable snapshots.

For deep technical details, see the child pages:
- [Audit Trail and Integrity](#8.1)
- [Filesystem Rollback](#8.2)

## System Overview

Nono implements a layered integrity model where the trusted supervisor process records events that the untrusted child process cannot modify [docs/cli/internals/security-model.mdx:93-96](). The supervisor is responsible for recording session metadata, observed events, and managing filesystem snapshots [docs/cli/internals/security-model.mdx:19-21](). The system consists of two primary components:

1.  **Audit Trail**: A tamper-evident log of supervisor decisions, network activity, and session metadata [crates/nono/src/audit.rs:1-6]().
2.  **Filesystem Rollback**: A content-addressable snapshot system that allows reverting changes made by the agent [crates/nono/src/undo/snapshot.rs:1-5]().

### Integrity Architecture

The following diagram illustrates the relationship between the trusted supervisor, the audit log, and the filesystem state, bridging natural language domain concepts to underlying code entities (`AuditRecorder`, `SnapshotManager`, `ObjectStore`, `AuditSigner`).

**Audit and Rollback Data Flow**
```mermaid
graph TD
    subgraph SupervisorDomain["SupervisedRuntimeContext"]
        A["AuditRecorder"] -- "records" --> B["audit-events.ndjson"]
        C["SnapshotManager"] -- "hashes" --> D["ObjectStore"]
        E["AuditSigner"] -- "signs" --> F["audit-attestation.bundle"]
    end

    subgraph AuditStorage["~/.local/state/nono/audit/"]
        B
        F
        G["session.json (SessionMetadata)"]
        H["ledger.ndjson (Global Ledger)"]
    end

    subgraph SnapshotStorage["~/.local/state/nono/rollbacks/"]
        D
        I["snapshots/ (Manifests)"]
    end

    A -- "finalizes" --> G
    G -- "appends to" --> H
```
Sources: [crates/nono-cli/src/supervised_runtime.rs:27-44](), [crates/nono-cli/src/audit_ledger.rs:15-21](), [crates/nono-cli/src/rollback_runtime.rs:112-113](), [docs/cli/features/audit.mdx:109-121]()

---

## Audit Trail and Integrity

The Audit Trail subsystem records every significant event during a `nono run` session. By default, Nono protects the recorded event log with an integrity layer consisting of a rolling hash chain and a Merkle tree [crates/nono/src/audit.rs:3-6]().

### Key Components
*   **`AuditRecorder`**: Manages the append-only `audit-events.ndjson` file and calculates the rolling hash chain [crates/nono/src/audit.rs:26-32]().
*   **Merkle Integrity**: Each event is treated as a leaf in a Merkle tree. A final `AuditIntegritySummary` commits to the event count and Merkle root [crates/nono/src/audit.rs:3-6]().
*   **Session Ledger**: A global `ledger.ndjson` file tracks all sessions on the host, providing a secondary chain of custody [crates/nono-cli/src/audit_ledger.rs:15-21]().
*   **Attestation**: Using `--audit-sign-key`, the supervisor can generate a DSSE/in-toto bundle (`audit-attestation.bundle`) to cryptographically sign the session results [crates/nono/src/audit.rs:43-47](), [docs/cli/features/audit.mdx:123-138]().

For implementation details on hash domains, rolling chain hashes, Merkle roots, session digests, and the three-point `verify` command, see [Audit Trail and Integrity](#8.1).

Sources: [crates/nono-cli/src/audit_commands.rs:31-40](), [crates/nono-cli/src/audit_ledger.rs:52-54](), [docs/cli/features/audit.mdx:140-153]()

---

## Filesystem Rollback

The Rollback subsystem allows users to "undo" filesystem modifications. It uses an `ObjectStore` to store file contents indexed by their SHA-256 hashes, ensuring that identical files across different sessions are only stored once.

### Key Components
*   **`SnapshotManager`**: Orchestrates the capture of baseline and incremental snapshots [crates/nono/src/undo/snapshot.rs:62-73]().
*   **`WalkBudget`**: Prevents runaway filesystem walks by enforcing limits on the number of entries and total bytes scanned [crates/nono/src/undo/snapshot.rs:28-42]().
*   **`ExclusionFilter`**: Implements `.gitignore` semantics to skip temporary files or large build artifacts during snapshots [crates/nono/src/undo/snapshot.rs:64-69]().
*   **Automatic Pruning**: Enforces storage limits by removing old sessions based on `max_sessions` and `max_storage_gb` configurations [crates/nono-cli/src/rollback_runtime.rs:115-141]().

**Rollback Command to Code Association**
```mermaid
graph LR
    subgraph CLICommandSpace["CLI Command Space"]
        CMD_LIST["nono audit list"]
        CMD_SHOW["nono audit show"]
        CMD_VERIFY["nono audit verify"]
        CMD_ROLLBACK["nono rollback restore"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S_DISC["discover_sessions"]
        S_LOAD["load_session"]
        V_LOG["verify_audit_log"]
        V_LEDG["verify_session_in_ledger"]
        R_REST["SnapshotManager::restore"]
    end

    CMD_LIST --> S_DISC
    CMD_SHOW --> S_LOAD
    CMD_VERIFY --> V_LOG
    CMD_VERIFY --> V_LEDG
    CMD_ROLLBACK --> R_REST
```
Sources: [crates/nono-cli/src/audit_commands.rs:31-40](), [crates/nono-cli/src/audit_ledger.rs:52-54](), [crates/nono-cli/src/audit_integrity.rs:1-5]()

For details on incremental diffing, content-addressable storage trees, walk budgets, gitignore semantics, and atomic restore with symlink protection, see [Filesystem Rollback](#8.2).

Sources: [crates/nono-cli/src/rollback_runtime.rs:19-26](), [crates/nono-cli/src/audit_commands.rs:19-20]()

---

## Redaction and Privacy

To prevent sensitive data from leaking into audit logs or snapshots, Nono applies a `ScrubPolicy` to all recorded command lines and environment variables [crates/nono-cli/src/supervised_runtime.rs:92-93]().

*   **Redaction Policy**: Automatically scrubs common secret patterns like `--password` or `Authorization` headers [crates/nono-cli/src/audit_integrity.rs:51-66]().
*   **Policy Diffs**: If a session uses a non-default redaction policy, the diff (added flags, removed query keys) is recorded in the audit trail [crates/nono-cli/src/audit_integrity.rs:77-103]().

Sources: [docs/cli/features/audit.mdx:41-52](), [crates/nono-cli/src/supervised_runtime.rs:92-93](), [crates/nono-cli/src/audit_integrity.rs:77-103]()

---

