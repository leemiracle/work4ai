<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 8 Troubleshooting and Recovery · fetched 2026-11-13 -->

# Troubleshooting and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/duplicates_proxied_integration_test.go](cmd/bd/duplicates_proxied_integration_test.go)
- [cmd/bd/hooks_timeout_process_test.go](cmd/bd/hooks_timeout_process_test.go)
- [docs/architecture/dolt.md](docs/architecture/dolt.md)
- [docs/architecture/index.md](docs/architecture/index.md)
- [docs/cli-reference/mol.md](docs/cli-reference/mol.md)
- [docs/core-concepts/graph-links.md](docs/core-concepts/graph-links.md)
- [docs/core-concepts/index.md](docs/core-concepts/index.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/getting-started/sync-setup.md](docs/getting-started/sync-setup.md)
- [docs/integrations/aider.md](docs/integrations/aider.md)
- [docs/integrations/azure-devops.md](docs/integrations/azure-devops.md)
- [docs/integrations/claude-code-plugin.md](docs/integrations/claude-code-plugin.md)
- [docs/integrations/github-copilot.md](docs/integrations/github-copilot.md)
- [docs/integrations/junie.md](docs/integrations/junie.md)
- [docs/recovery/sync-failures.md](docs/recovery/sync-failures.md)
- [docs/reference/faq.md](docs/reference/faq.md)
- [docs/reference/git-integration.md](docs/reference/git-integration.md)
- [docs/reference/json-schema.md](docs/reference/json-schema.md)
- [docs/reference/troubleshooting.md](docs/reference/troubleshooting.md)
- [engdocs/design/otel/otel-data-model.md](engdocs/design/otel/otel-data-model.md)
- [engdocs/staged-for-removal/DOLT-BACKEND.md](engdocs/staged-for-removal/DOLT-BACKEND.md)
- [test/docsync/doltpin_test.go](test/docsync/doltpin_test.go)

</details>



This page provides a high-level overview of common failure modes in Beads (`bd`) and the paths available for recovery. As a distributed system built on a version-controlled SQL backend (Dolt), troubleshooting often involves verifying the health of the local database server, resolving synchronization conflicts, or repairing data integrity.

## Diagnostic Framework

The primary tool for diagnosing issues is the `bd doctor` command [cmd/bd/doctor.go:68-71](). It runs a comprehensive suite of health checks covering installation integrity, database versioning, schema compatibility, file permissions, and environment configuration [cmd/bd/doctor.go:78-90](). The command supports various modes, including performance diagnostics (`--perf`), focused check targeting (`--check`), server mode checks (`--server`), migration validation (`--migration`), and AI agent-tailored output (`--agent`) [cmd/bd/doctor.go:98-155]().

### Debugging Subsystems

For deep troubleshooting, Beads supports specific environment variables that enable verbose logging for key subsystems. These provide insights when investigating intermittent or complex failures.

| Variable | Subsystem | Purpose | Output Location |
| :--- | :--- | :--- | :--- |
| `BD_DEBUG` | General | Enables general debug logging | stderr |
| `BD_DEBUG_RPC` | RPC/Server | Logs communication between CLI and Dolt server | stderr |
| `BD_DEBUG_SYNC` | Sync | Debugs timestamp protection and sync conflicts | stderr |
| `BD_DEBUG_ROUTING`| Routing | Debugs multi-repo resolution and rig mapping | stderr |

For details on using these variables and interpreting their output, see [Diagnosing Problems](#8.1).

Sources: [cmd/bd/doctor.go:19-63]()

---

## Common Failure Modes

### Dolt Server and Connectivity

Beads stores issue data in a Dolt SQL database. Common connection-related failure modes include:

*   **Circuit Breaker Triggered:** When the Dolt server is unreachable or appears down, a circuit breaker activates to prevent CLI commands from hanging. This behavior is instrumented with `bd.db.circuit_trips_total` and `bd.db.circuit_rejected_total` metrics [engdocs/design/otel/otel-data-model.md:31-32]().
*   **Server Mode Health Checks:** Running `bd doctor --server` performs specific connectivity and schema validations against the Dolt server instance, including host/port reachability, version checks, and connection pool health [cmd/bd/doctor.go:129-136]().
*   **Database Locked:** This can occur if the Dolt server is running in embedded mode and another `bd` process holds a file lock, or if a `bd` process has hung [docs/reference/troubleshooting.md:103-115]().
*   **Dolt Journal Corruption:** After an unclean shutdown, the Dolt server might report `possible data loss detected in journal file at offset ...: corrupted journal` [docs/reference/troubleshooting.md:164-170](). This requires specific recovery steps, often involving moving aside the corrupted data directory and re-bootstrapping from a remote [docs/reference/troubleshooting.md:178-184]().

### Data Integrity and Environment Issues

*   **Gitignore Drift:** The file `.beads/.gitignore` must contain required patterns to prevent committing local-only runtime files like `dolt/`, `ephemeral.sqlite3`, or `daemon.*` [cmd/bd/doctor/gitignore.go:112-139](). Missing patterns can lead to repository pollution [cmd/bd/doctor/gitignore.go:157-168]().
*   **Outdated Git Hooks:** Git hooks managed by `bd` (e.g., `pre-commit`, `post-merge`, `pre-push`) may become outdated. `bd doctor` detects version mismatches and suggests updates via `bd hooks install --force` [cmd/bd/doctor/git.go:150-162]().
*   **Graph Integrity:** Deep graph validation with `bd doctor --deep` detects parent-child relationship inconsistencies, circular dependency chains, and invalid agent bead states [cmd/bd/doctor.go:119-128]().
*   **Dolt Format Incompatibility:** Detects old databases created by pre-0.56 versions that may be incompatible with the current server-only architecture [cmd/bd/doctor/database.go:28-50]().
*   **Corrupted Database:** Physical corruption (disk failures, power loss) requires rebuilding from a Dolt remote or backup. Logical consistency issues (ID collisions) are handled by `bd doctor --fix` [docs/reference/troubleshooting.md:135-159]().

### Troubleshooting Code-to-Entity Mapping

The diagram below bridges high-level troubleshooting concepts to the concrete code entities responsible for health checks and fixes.

**Beads Diagnostic Architecture**

```mermaid
graph TD
    subgraph "CLI_Entrypoint"
        bd_doctor["bd doctor"] --> cmd_bd_doctor_go["cmd/bd/doctor.go"]
        bd_doctor_fix["bd doctor --fix"] --> cmd_bd_doctor_fix_go["cmd/bd/doctor_fix.go"]
    end

    subgraph "Check_Logic_Packages"
        CheckGitignore["CheckGitignore"] --> cmd_bd_doctor_gitignore_go["cmd/bd/doctor/gitignore.go"]
        CheckGitHooks["CheckGitHooks"] --> cmd_bd_doctor_git_go["cmd/bd/doctor/git.go"]
        CheckDatabaseVersion["CheckDatabaseVersion"] --> cmd_bd_doctor_database_go["cmd/bd/doctor/database.go"]
        CheckDoltServer["CheckDoltServer"] --> cmd_bd_doctor_server_go["cmd/bd/doctor/server.go"]
    end

    subgraph "Persistent_Artifacts"
        metadata_json["metadata.json"]
        git_hooks_dir[".git/hooks/"]
        beads_gitignore[".beads/.gitignore"]
        dolt_server_log[".beads/dolt-server.log"]
        dolt_db_dir[".beads/dolt/"]
        embeddeddolt_db_dir[".beads/embeddeddolt/"]
        SQL_Tables["Dolt SQL Tables (issues, dependencies)"]
    end

    cmd_bd_doctor_go --> CheckGitignore
    cmd_bd_doctor_go --> CheckGitHooks
    cmd_bd_doctor_go --> CheckDatabaseVersion
    cmd_bd_doctor_go --> CheckDoltServer

    CheckGitignore --> beads_gitignore
    CheckGitHooks --> git_hooks_dir
    CheckDatabaseVersion --> metadata_json
    CheckDoltServer --> dolt_server_log
    CheckDoltServer --> dolt_db_dir
    CheckDoltServer --> embeddeddolt_db_dir

    cmd_bd_doctor_fix_go --> dolt_server_log
    cmd_bd_doctor_fix_go --> dolt_db_dir
    cmd_bd_doctor_fix_go --> embeddeddolt_db_dir
    cmd_bd_doctor_fix_go --> beads_gitignore
    cmd_bd_doctor_fix_go --> git_hooks_dir
    cmd_bd_doctor_fix_go --> SQL_Tables
```

Sources: [cmd/bd/doctor.go:68-155](), [cmd/bd/doctor/gitignore.go:141-175](), [cmd/bd/doctor/git.go:42-70](), [cmd/bd/doctor_fix.go:208-225](), [cmd/bd/doctor/database.go:62-90](), [cmd/bd/doctor/server.go:1-100]()

---

## Recovery Paths

### Automated Repairs

The `bd doctor --fix` command attempts to automatically repair detected issues in a prioritized, dependency-aware order [cmd/bd/doctor_fix.go:208-225]().

*   **Interactive:** `bd doctor --fix --interactive` lets users review and approve fixes individually [cmd/bd/doctor_fix.go:114-132]().
*   **Dry Run:** Preview the changes without applying them using `bd doctor --dry-run` [cmd/bd/doctor_fix.go:19-54]().
*   **Agent Mode:** Outputs ZFC-compliant diagnostics via `EnrichForAgent` with remediation commands for AI agents [cmd/bd/doctor/agent.go:36-67]().
*   **Fresh Clone Recovery:** For fresh clones missing a database, `doctor --fix` can create a new Dolt store and import issues from `issues.jsonl` using `DatabaseVersionWithBdVersion` [cmd/bd/doctor/fix/migrate.go:32-96]().

### Data Recovery and Maintenance

*   **Automated Backups:** Automated fixes for data corruption move bad data to `*.corrupt.backup/` directories [cmd/bd/doctor/gitignore.go:72-73]().
*   **Gitignore Repair:** `FixGitignore` restores the canonical `.beads/.gitignore` template and ensures secure `0600` file permissions [cmd/bd/doctor/gitignore.go:226-238]().
*   **Database Repair:** The `DatabaseVersion` fix updates version metadata in-process to avoid lock contention [cmd/bd/doctor/fix/migrate.go:26-50]().
*   **Backup and Restore:** `bd backup` creates a Dolt-native backup, and `bd backup restore` can recover from it [docs/reference/troubleshooting.md:158-159]().
*   **Dolt Merge Conflict Resolution:** When `bd dolt pull` or `bd sync` encounters conflicts, Dolt's merge capabilities are used. `bd` may fall back to a hard reset if a merge cannot be settled [docs/architecture/dolt.md:113-115]().

### Recovery Entity Mapping

The following diagram maps common problem states to the internal recovery logic and resulting repaired states.

**Recovery Entity Mapping**

```mermaid
graph LR
    subgraph "Problem_State"
        StaleLockFiles["Stale *.lock Files"]
        OutdatedGitHooks["Outdated Git Hooks"]
        OutdatedBeadsGitignore["Outdated .beads/.gitignore"]
        MissingDoltDB["Missing Dolt DB"]
        CorruptedDoltJournal["Corrupted Dolt Journal"]
        DatabaseLocked["Database Locked"]
    end

    subgraph "Recovery_Logic_Functions"
        ApplyFixList["applyFixList (cmd/bd/doctor_fix.go)"]
        FixGitignore["FixGitignore (cmd/bd/doctor/gitignore.go)"]
        BdHooksInstall["bd hooks install (cmd/bd/doctor/git.go)"]
        DatabaseVersionFix["DatabaseVersion (cmd/bd/doctor/fix/migrate.go)"]
        ManualDoltDataMove["Manual Data Move (mv .beads/dolt ...)"]
        BdDoltStop["bd dolt stop"]
        KillBdProcesses["Kill hanging bd processes"]
    end

    subgraph "Result_State"
        LockfilesCleared["Lockfiles Cleared"]
        UpdatedHooks["Updated Hooks"]
        UpdatedGitignore["Updated Gitignore"]
        DoltStoreCreated["Dolt Store Created/Re-bootstrapped"]
        JournalRepaired["Journal Repaired (via re-bootstrap)"]
        DatabaseUnlocked["Database Unlocked"]
    end

    StaleLockFiles --> ApplyFixList
    ApplyFixList --> LockfilesCleared

    OutdatedBeadsGitignore --> FixGitignore
    FixGitignore --> UpdatedGitignore

    OutdatedGitHooks --> BdHooksInstall
    BdHooksInstall --> UpdatedHooks

    MissingDoltDB --> DatabaseVersionFix
    DatabaseVersionFix --> DoltStoreCreated

    CorruptedDoltJournal --> ManualDoltDataMove
    ManualDoltDataMove --> DoltStoreCreated
    
    DatabaseLocked --> BdDoltStop
    DatabaseLocked --> KillBdProcesses
    BdDoltStop --> DatabaseUnlocked
    KillBdProcesses --> DatabaseUnlocked
```

Sources: [cmd/bd/doctor/gitignore.go:177-229](), [cmd/bd/doctor_fix.go:208-225](), [cmd/bd/doctor/git.go:150-162](), [cmd/bd/doctor/fix/migrate.go:26-96](), [docs/reference/troubleshooting.md:106-115](), [docs/reference/troubleshooting.md:178-184]()

---

## Child Pages

*   **[Diagnosing Problems](#8.1)** — Detailed use of `bd doctor`, diagnostic environment variables, circuit breaker behavior, stale lock cleanup, and the `doctor fix` subsystem for automated health restoration.
*   **[Migration and Data Recovery](#8.2)** — Handling database transitions (legacy SQLite to Dolt), schema skew and remote migrate gates, hash-ID migration, broken migration repair, backup/restore workflows, and conflict resolution during Dolt merges.

Sources: [cmd/bd/doctor.go:1-63](), [cmd/bd/doctor_fix.go:1-219](), [cmd/bd/doctor/gitignore.go:1-140](), [cmd/bd/doctor/git.go:1-191](), [cmd/bd/doctor/fix/migrate.go:1-132](), [cmd/bd/doctor/agent.go:1-143]()

---

