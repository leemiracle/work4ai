<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 9 Troubleshooting and Recovery · fetched 2026-11-12 -->

# Troubleshooting and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/archive/architecture/narrative-intelligence-roadmap-2026-06-10.md
- docs/guides/commands.md
- docs/operations/operations.md
- docs/superpowers/plans/2026-06-10-audit-fix-plan.md
- webnovel-writer/dashboard/app.py
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/backup_manager.py
- webnovel-writer/scripts/run_behavior_evals.py
- webnovel-writer/scripts/tests/test_backup_manager.py
- webnovel-writer/scripts/tests/test_dashboard_security.py

</details>



This page provides diagnostic procedures and recovery strategies for handling failures in the `webnovel-writer` system. It covers database corruption, workflow interruptions, and the transition from legacy data structures to the modern hybrid architecture.

For information about the normal workflow and quality gates, see [webnovel-write](#4.1). For information about the storage architecture and why these failure modes exist, see [Storage System (v5.1)](#3.2).

---

## Purpose and Scope

This document addresses three categories of failures:

1.  **Data Layer Failures**: Corrupted `state.json`, `index.db`, or `vectors.db` requiring rebuild from source chapters.
2.  **Workflow Interruptions**: Task breakpoints during chapter writing that require safe recovery using `/webnovel-resume`.
3.  **Migration Issues**: Converting pre-v5.1 projects to the SQLite hybrid architecture and ensuring data integrity during state slimming.

Each section provides diagnostic commands, root cause analysis, and high-level recovery procedures.

---

## Failure Detection and Diagnosis

### Common Symptoms and Their Causes

| Symptom | Likely Cause | Diagnostic Command |
| :--- | :--- | :--- |
| `RuntimeError: 无法获取 state.json 文件锁` | Concurrent write conflict or orphaned lock | `ls -la .webnovel/state.json.lock` |
| `KeyError` when accessing entities | `index.db` out of sync with chapters | `python scripts/webnovel.py index stats` |
| Missing RAG results in context packs | `vectors.db` corruption or empty | `python scripts/webnovel.py rag stats` |
| `/webnovel-write` stops mid-workflow | Agent timeout or API failure | `/webnovel-resume` |
| `sqlite_sync_ok=False` in output | SQLStateManager failed to commit patches | `python webnovel.py projections retry --chapter N` |
| Corrupt `state.json` | Improper shutdown during write | Check for `state.corrupt_*.json` in `.webnovel/` |

Sources: [webnovel-writer/scripts/data_modules/state_manager.py:393-416](), [docs/operations/operations.md:103-112](), [webnovel-writer/scripts/init_project.py:294-300]()

### Diagnostic Workflow

```mermaid
graph TB
    Start["User reports issue"]
    
    CheckPre["1. Run webnovel.py preflight"]
    CheckDoc["2. Run webnovel.py doctor"]
    CheckLedger["3. Check run_ledger.json"]
    CheckGit["4. Verify Git Status"]
    
    PreOK{Preflight<br/>passed?}
    DocOK{Doctor<br/>healthy?}
    LedgerOK{Ledger<br/>consistent?}
    GitOK{Git<br/>clean?}
    
    FixEnv["Fix API keys or<br/>Python paths"]
    RebuildDB["Rebuild DB via<br/>index/rag commands"]
    ResumeFlow["Run /webnovel-resume"]
    RollbackGit["Run backup_manager<br/>rollback"]
    
    IdentifyRoot["Identify root cause:<br/>API timeout?<br/>Disk full?<br/>Conflict?"]
    
    Start --> CheckPre
    CheckPre --> PreOK
    
    PreOK -->|No| FixEnv
    PreOK -->|Yes| CheckDoc
    
    CheckDoc --> DocOK
    DocOK -->|No| RebuildDB
    DocOK -->|Yes| CheckLedger
    
    CheckLedger --> LedgerOK
    LedgerOK -->|No| ResumeFlow
    LedgerOK -->|Yes| CheckGit
    
    CheckGit --> GitOK
    GitOK -->|No| RollbackGit
    GitOK -->|Yes| IdentifyRoot
    
    FixEnv --> IdentifyRoot
    RebuildDB --> IdentifyRoot
    ResumeFlow --> IdentifyRoot
    RollbackGit --> IdentifyRoot
    
    IdentifyRoot --> End["Apply prevention<br/>strategy"]
```

**Title**: Diagnostic Workflow for Troubleshooting System Failures

Sources: [docs/operations/operations.md:85-98](), [webnovel-writer/scripts/backup_manager.py:231-254](), [webnovel-writer/evals/fixtures/behavior/fast.json:141-157]()

---

## Rebuilding Corrupted Databases

If the SQLite databases (`index.db` or `vectors.db`) become corrupted or out of sync with the markdown files in `正文/`, they must be rebuilt from the ground truth chapter files.

### 9.1 Rebuilding Corrupted Databases
This process involves iterating through chapter files and re-running the extraction and embedding pipelines.
*   **Index Rebuild**: Use `python scripts/webnovel.py index process-chapter --chapter N` to re-extract entities and metadata into `index.db`. [webnovel-writer/scripts/data_modules/state_manager.py:1005-1013]()
*   **Vector Rebuild**: Use `python scripts/webnovel.py rag index-chapter --chapter N` to re-generate embeddings for `vectors.db`. [docs/operations/operations.md:129-134]()
*   **Health Reporting**: Use `status_reporter.py` (via `webnovel.py status`) to generate health reports and identify gaps in the index. [docs/operations/operations.md:120-127]()
*   **Projection Replay**: Use `webnovel.py projections replay` to reconstruct the read-model from the `.story-system/commits/` source of truth. [docs/operations/operations.md:136-144]()

For details, see [Rebuilding Corrupted Databases](#9.1).

Sources: [docs/operations/operations.md:113-144](), [webnovel-writer/scripts/data_modules/state_manager.py:393-416]()

---

## Workflow Recovery

When a `/webnovel-write` task is interrupted, the system uses the `RunLedger` and Git integration to allow safe resumption.

### 9.2 Workflow Recovery
The system tracks the lifecycle of a task through `run_ledger.json`.
*   **Breakpoints**: The system identifies the last successful step (e.g., `draft`, `review`, `data`, `commit`, `projection`, `backup`) using `run_ledger.py`. [docs/operations/operations.md:155-161]()
*   **Anonymized Logging**: `run_last.log` provides a detailed, desensitized log of the last execution for debugging without leaking API keys. [docs/operations/operations.md:163-170]()
*   **Git Rollback**: If data becomes inconsistent, `backup_manager.py` provides a forward-only rollback that creates a new commit based on a previous chapter tag (`chN`), ensuring history is never lost. [webnovel-writer/scripts/backup_manager.py:294-307]()
*   **Corrupt State Recovery**: If `state.json` is corrupted, the system automatically backs it up as `state.corrupt_*.json` before attempting a rebuild. [webnovel-writer/scripts/init_project.py:294-300]()

For details, see [Workflow Recovery](#9.2).

Sources: [webnovel-writer/scripts/backup_manager.py:60-73](), [docs/operations/operations.md:145-161](), [webnovel-writer/scripts/run_behavior_evals.py:108-129]()

---

## Migration from Pre-v5.1

Projects created before version 5.1 used a monolithic JSON architecture. Version 5.1 introduced a hybrid SQLite system to handle larger datasets efficiently.

### 9.3 Migration from Pre-v5.1
Migrating an old project requires moving entity, relationship, and state change data from the old `state.json` into the new `index.db`.
*   **Migration Script**: `migrate_state_to_sqlite.py` automates the transfer. It includes a safety check that prevents pruning the old `state.json` if errors are detected. [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:235-258]()
*   **Atomic Writes**: Post-migration updates use `security_utils.atomic_write_json` to prevent partial file corruption. [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:105-106]()
*   **Verification**: The `state_validator.py` ensures the integrity of the migrated entities and relationships.

For details, see [Migration from Pre-v5.1](#9.3).

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:235-258](), [docs/operations/operations.md:171-181]()

---

## System Component Mapping

The following diagram maps high-level troubleshooting concepts to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Troubleshooting_Interface"
        WR["/webnovel-resume"]
        WD["/webnovel-doctor"]
        BP["backup_manager.py"]
    end

    subgraph "Code_Entity_Space"
        RL["run_ledger.py"]
        SM["StateManager"]
        IM["IndexManager"]
        GBM["GitBackupManager"]
        SRH["story_runtime_health.py"]
    end

    subgraph "Data_Storage"
        RJ["run_ledger.json"]
        IDB["index.db"]
        VDB["vectors.db"]
        RLOG["run_last.log"]
        GIT[".git/"]
    end

    WR --> RL
    WD --> SRH
    BP --> GBM
    RL --> RJ
    RL --> RLOG
    GBM --> GIT
    SRH --> IDB
    SRH --> VDB
    IM --> IDB
    SM --> IDB
```

**Title**: Mapping Troubleshooting Commands to Code Entities and Data Stores

Sources: [webnovel-writer/dashboard/app.py:55-58](), [webnovel-writer/scripts/backup_manager.py:75-87](), [docs/operations/operations.md:155-170]()

---

## Summary of Recovery Commands

| Goal | Command |
| :--- | :--- |
| Resume interrupted task | `/webnovel-resume` |
| Check project health | `/webnovel-doctor --deep` |
| Re-index a specific chapter | `python webnovel.py index process-chapter --chapter N` |
| Re-vectorize a chapter | `python webnovel.py rag index-chapter --chapter N` |
| Retry failed projection | `python webnovel.py projections retry --chapter N` |
| Rollback to chapter N | `python backup_manager.py --rollback N` |
| View desensitized logs | `cat .webnovel/logs/run_last.log` |

Sources: [docs/operations/operations.md:85-107](), [webnovel-writer/scripts/backup_manager.py:22-37](), [docs/operations/operations.md:158-167]()

---

