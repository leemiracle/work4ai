<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Version Cohorts and Activation Guard · fetched 2026-11-19 -->

# Version Cohorts and Activation Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/daemon/version_cohort.c](src/daemon/version_cohort.c)
- [src/daemon/version_cohort.h](src/daemon/version_cohort.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [src/main.c](src/main.c)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_cli.c](tests/test_cli.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_version_cohort.c](tests/test_version_cohort.c)

</details>



This page documents the `version_cohort.c` module, which implements the version cohort coordination mechanism and the activation guard protocol used by the codebase-memory-mcp daemon. This subsystem is responsible for coordinating multiple daemon processes and managing safe binary activation, leveraging leases, quiescence detection, activation transactions, event logs for conflict and activation events, and a robust, staged binary replacement protocol.

---

## Purpose and Scope

The version cohort subsystem provides strict control over binary version installation and activation for the MCP daemon to ensure safe concurrent operation and atomic upgrades. It manages transient leases called version cohort leases that coordinate ownership and transitions between daemon versions during startup and runtime.

Key responsibilities include:

- Leasing and quiescence coordination enabling safe binary swaps without disrupting active processing.
- Activation transaction support for atomic staged replacement of binaries.
- Conflict and activation event logging to diagnose version clashes and activation failures.
- Enforcement of the safe install/update protocol, preventing concurrent incompatible daemons from running.

This leaf-level module is central to the per-user daemon lifecycle and ensures smooth multi-version coexistence without races or corruption during updates.

---

## Core Concepts

### Version Cohort Leases

The version cohort mechanism implements leases represented by file locks within a private directory in a secure user-specific runtime folder. The leases use POSIX flock (or equivalent on Windows) to create shared (SH) or exclusive (EX) locks:

- **Admission Lease**: Short-lived. Controls admission timing of processes into the cohort.
- **Lifetime Lease**: Held for the entire lifetime of a daemon process as a shared lock.
- **Maintenance Lease**: Held exclusively during maintenance operations like updates or rollbacks.

Leases provide a short transition lock and process-lifetime shared/exclusive barrier to guard daemon state transitions.

### Quiescence Detection

Before upgrading or activating a new binary version, the daemon requires all other active sessions to quiesce (drain) their activities. The cohort uses the leases to detect quiescence: when no conflicting locks remain, the upgrade may proceed safely.

### Activation Transactions and Staged Binary Replacement

The binary upgrade is performed as a transactional activation, with a staged replacement file written to disk, verified, and then atomically swapped into place using activation transaction operations.

The process leverages:

- File system atomic rename semantics.
- Backup and deferred cleanup to recover from failures.
- Strong security predicates and ownership checks prior to replacement.

### Conflict and Activation Event Logs

To facilitate debugging of leases, activation refusals, and conflicts (e.g., multiple versions racing to activate), event logs record:

- Lease acquisition/release attempts.
- Activation conflicts and reasons for refusal.
- Success/failure of replacement transactions.

These logs provide traceability of version cohort activity, critical in multi-process or concurrent scenarios.

### Safe Install/Update Protocol

In the CLI update and install flows, the version cohort APIs enforce safe sequencing to check for active processes, acquire leases, drain sessions, perform transactional replacement, and update configuration atomically with zero downtime or corruption risk.

---

## Implementation Overview

The core implementation data structures and their relationships:

```mermaid
classDiagram
    class cbm_version_cohort_manager {
        - cbm_private_lock_directory_t *directory
        - cbm_mutex_t mutex
        - size_t lease_count
        - uint64_t owner_pid
        - bool closing
    }

    class cbm_version_cohort_lease {
        - cbm_version_cohort_manager_t *manager
        - cbm_private_file_lock_t *maintenance
        - cbm_private_file_lock_t *admission
        - cbm_private_file_lock_t *lifetime
        - bool registered
    }

    class cbm_version_cohort_daemon_claim {
        - cbm_version_cohort_manager_t *manager
        - cbm_private_file_lock_t *marker
        - bool registered
    }

    cbm_version_cohort_lease "1" --> "1" cbm_version_cohort_manager
    cbm_version_cohort_daemon_claim "1" --> "1" cbm_version_cohort_manager
```

- `cbm_version_cohort_manager_t` manages the cohort leases and state.
- `cbm_version_cohort_lease_t` represents an individual process lease with admission, lifetime, and maintenance locks.
- `cbm_version_cohort_daemon_claim_t` manages a daemon lifetime claim with a lock marker.

---

## File Locking and Lease Acquisition

The leasing protocol uses private file locks residing in a secured directory:

- Admission lease is acquired non-blocking to coordinate group admission.
- Lifetime lease is taken and held for the duration of the daemon process to signal active membership.
- Maintenance lease is acquired exclusively before state changes needing quiescence.

Leases are acquired and released with retry and jitter strategies to avoid starvation due to kernel lock queuing semantics (see retry sleep logic). When releasing, the code repeatedly attempts to drop the lock until success or timeout.

```c
static void version_cohort_retry_sleep(void) {
    uint64_t mix = (cbm_now_ms() + version_cohort_current_pid()) * 2654435761ULL;
    cbm_usleep(VERSION_COHORT_RETRY_US / 2U + (uint32_t)(mix % VERSION_COHORT_RETRY_US));
}
```

---

## Version Identity and Compatibility Checks

Each cohort record encodes build and cache fingerprints, daemon version strings, protocol levels, and feature flags. The code validates the cohort identity before granting locks to ensure version compatibility. Invalid or malformed identities prevent admission.

The identity validation ensures only compatible daemon versions coexist within a cohort, avoiding inconsistent protocol operation or graph store corruption.

---

## Event and Conflict Logging

The module maintains append-only logs capped at 1MB to record:

- Activation attempts.
- Conflicts between simultaneous binaries.
- Guard acquisition and release failures.

Log entries include timestamps, process IDs, version identities, and error details.

---

## Integration Points and Data Flow

```mermaid
flowchart LR
    CLI_Update_Install["CLI: install/update command"]
    VersionCohort_Manager["cbm_version_cohort_manager_t"]
    Lease["cbm_version_cohort_lease_t"]
    ActivationTransaction["Activation Transaction"]
    BinaryFiles["Staged Binary Files"]
    EventLog["Conflict/Activation Event Logs"]
    MCP_Daemon["MCP Daemon Process"]

    CLI_Update_Install --> VersionCohort_Manager
    VersionCohort_Manager --> Lease
    Lease --> ActivationTransaction
    ActivationTransaction --> BinaryFiles
    ActivationTransaction --> EventLog
    Lease --> MCP_Daemon
    MCP_Daemon --> EventLog
```

- The CLI commands for installing or updating binaries coordinate with the version cohort manager.
- The manager acquires the necessary leases to ensure no active conflicting sessions.
- Activation transactions perform a staged binary replacement on disk.
- Conflicts and activations are logged for diagnostics.
- The MCP daemon process life cycle honors these leases to prevent version conflicts.

---

## Key Functions and API Highlights

- `cbm_version_cohort_manager_new(...)` / `cbm_version_cohort_manager_free(...)`:
  Creates and destroys a manager owning the runtime lease directory.

- `cbm_version_cohort_lease_new(...)` / `cbm_version_cohort_lease_free(...)`:
  Create and destroy a lease handle for the current process.

- `cbm_version_cohort_lease_acquire_admission(lease, timeout_ms)`:
  Acquire the short admission lease controlling transition entry.

- `cbm_version_cohort_lease_acquire_lifetime(lease, timeout_ms)`:
  Acquire and hold the lifetime shared lease signaling active daemon presence.

- `cbm_version_cohort_lease_acquire_maintenance(lease, timeout_ms)`:
  Acquire exclusive maintenance lease to perform binary replacement.

- `cbm_version_cohort_lease_release(lease)`:
  Release all held leases gracefully.

- `cbm_version_cohort_daemon_claim_new(...)` / `cbm_version_cohort_daemon_claim_free(...)`:
  Manage a daemon claim lifetime to guard exclusive activation.

- `cbm_version_cohort_log_conflict(...)` and `cbm_version_cohort_log_activation(...)`:
  Append conflict or activation event records to the log.

See the full implementation in `src/daemon/version_cohort.c:1-1052` for detailed logic and error handling.

---

## Activation Guard and Staged Binary Replacement Overview

The activation guard relies on the version cohort to ensure no active conflicting sessions exist before performing a binary swap. The staged replacement uses:

- Temporary files (`staged_path`), kept detached from the active binary.
- Backup files for rollback in case of failure.
- Atomic rename and removal operations guarded by security predicate checks and ownership validation.

Activation states tracked include:

- `ACTIVATION_STAGED`
- `ACTIVATION_COMMITTED`
- `ACTIVATION_ROLLED_BACK`
- `ACTIVATION_FINALIZED`
- `ACTIVATION_RECOVERY_NEEDED`

Transitioning between states is managed carefully with error handling to ensure no partial or inconsistent binary state.

The activation transaction API, defined in `src/cli/activation_transaction.c`, integrates tightly with the version cohort guards to coordinate exclusive maintenance operations safely.

---

## Detailed Module Interaction Diagram

```mermaid
stateDiagram-v2
    [*] --> Idle : Daemon running normally
    Idle --> AcquireAdmissionLease : Start install/update
    AcquireAdmissionLease --> AcquireLifetimeLease : Admission granted
    AcquireLifetimeLease --> QuiesceSessions : Wait for quiescence
    QuiesceSessions --> AcquireMaintenanceLease : No active sessions remain
    AcquireMaintenanceLease --> StageBinaryReplacement : Prepare new binary
    StageBinaryReplacement --> CommitActivation : Atomic swap
    CommitActivation --> ReleaseMaintenanceLease : Done
    ReleaseMaintenanceLease --> ReportActivation : Log success/failure event
    ReportActivation --> [*]

    QuiesceSessions --> ConflictDetected : Sessions still active
    ConflictDetected --> ReportConflict : Log conflict event
    ReportConflict --> [*]
```

---

## Summary

The version cohort subsystem and activation guard are vital to the robust, multi-version-safe operation of the codebase-memory-mcp daemon and CLI tooling. Through careful leasing protocols, identity validation, staged binary activation transactions, and thorough event logging, the system enforces safe, atomic upgrades and protects running MCP daemon instances from version conflicts or unsafe concurrent operations.

This subsystem forms the backbone of the daemon coordination and upgrade safety model, supporting the per-user background daemon's lifecycle and self-update mechanism.

---

## References and Sources

- `src/daemon/version_cohort.c:1-1052` — Core version cohort implementation, lease management, retry and cleanup.
- `src/cli/activation_transaction.c:1-202` — Activation transaction state machine, binary replacement protocol.
- `src/cli/cli.c:1-183` — Activation guard error messaging and CLI integration points.
- `src/cli/cli.h:1-147` — CLI API declarations relevant to activation and version coordination.
- `src/main.c:1-186` — Main entry points and lifecycle hooks integrating version cohort locking.
- `src/daemon/ipc.c:1-193` and `src/daemon/ipc.h:1-127` — IPC layer that relies on version cohort for lock coordination and isolation.
- `tests/test_cli.c:1-16576` — Test coverage for CLI commands interacting with activation and version cohort.
- `tests/test_daemon_ipc.c` — Tests for IPC and coordination, relevant to version cohort interactions.

---

This completes the detailed technical documentation of the "Version Cohorts and Activation Guard" subsystem.

---

