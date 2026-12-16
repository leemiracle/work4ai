<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/doctor.go](cmd/engram/doctor.go)
- [cmd/engram/doctor_test.go](cmd/engram/doctor_test.go)
- [docs/DOCTOR.md](docs/DOCTOR.md)
- [internal/diagnostic/checks.go](internal/diagnostic/checks.go)
- [internal/diagnostic/diagnostic_test.go](internal/diagnostic/diagnostic_test.go)
- [internal/diagnostic/registry.go](internal/diagnostic/registry.go)
- [internal/diagnostic/repair.go](internal/diagnostic/repair.go)
- [internal/diagnostic/repair_test.go](internal/diagnostic/repair_test.go)
- [internal/store/diagnostic.go](internal/store/diagnostic.go)
- [internal/store/diagnostic_repair_test.go](internal/store/diagnostic_repair_test.go)
- [internal/store/legacy_null_project_test.go](internal/store/legacy_null_project_test.go)
- [internal/store/session_ownership_test.go](internal/store/session_ownership_test.go)

</details>



This page covers advanced Engram usage patterns and system behaviors that extend beyond basic installation and operation. Topics include privacy controls, strategies for preserving memory across agent compaction events, team collaboration workflows, configuration precedence, and the doctor diagnostic system.

---

## Privacy and Security

Engram implements defense-in-depth privacy controls across multiple layers: content redaction, strict file permissions, and robust cloud authentication.

### Content Redaction (`<private>` Tags)
Sensitive content wrapped in `<private>...</private>` tags is stripped at the store layer to prevent accidental persistence.
- **Store-Level Stripping**: The redaction logic is enforced by `AddObservation` and `AddPrompt`.
- **Scope Isolation**: Observations can be scoped to `project` (shared), `personal` (local only), or `global`.

### Cloud Security
The cloud runtime implements standard security protocols for self-hosted deployments:
- **JWT & Bcrypt**: Authentication uses HMAC-SHA256 JWT tokens, with passwords hashed via `bcrypt` [internal/store/store.go:147-180]().
- **API Key Management**: Supports hashed API keys for programmatic access.
- **Access Control**: Environment variables control project enrollment and access boundaries.

For details, see [Privacy and Security](#7.1).

**Sources**: [internal/store/store.go:147-180]()

---

## Compaction Survival Strategies

Agent compaction (context reset) occurs when conversation context exceeds token limits. Engram provides tools to ensure memory continuity across these resets.

### Mandatory Summarization
The Memory Protocol requires agents to call `mem_session_summary` before a session ends or context is cleared. This creates a high-level narrative anchor for future sessions.

### Context Injection
Agents use `mem_context` to pull recent session history back into their active window immediately after a compaction event. This implements a **Progressive Disclosure** pattern to optimize token usage.

For details, see [Compaction Survival Strategies](#7.2).

**Sources**: [cmd/engram/main.go:105-107]()

---

## Team Collaboration Workflows

Engram supports two distinct mechanisms for sharing memories across a team.

### Git-Based Sync (Local)
Memories are exported as compressed chunks into a `.engram/` directory. Team members share memories by committing these files to Git.
- **Implementation**: Managed via `engramsync.Syncer` which handles `Import()` and `Export()` operations [cmd/engram/main.go:120-126]().

### Cloud-Based Sync (Mutation Journal)
A more robust approach using an append-only mutation journal synced to a central Postgres instance.
- **Mutation Tracking**: Changes are logged in the `sync_mutations` table [internal/store/diagnostic.go:47-49]().
- **Lifecycle**: Managed by the `autosync.Manager` which handles the push/pull protocol [cmd/engram/main.go:127-137]().

### System Mapping: Sync Architecture
The following diagram bridges the logical sync flow to code entities.

Diagram: Sync Architecture Flow
```mermaid
graph TD
    subgraph "Local Store [internal/store/]"
        DB[("SQLite DB")]
        MutTable["sync_mutations Table [internal/store/diagnostic.go:47]"]
        StateTable["sync_state Table [internal/store/diagnostic_repair_test.go:168]"]
    end

    subgraph "Sync Logic [internal/cloud/autosync/]"
        Manager["autosync.Manager [cmd/engram/main.go:135-137]"]
        Syncer["engramsync.Syncer [cmd/engram/main.go:120]"]
    end

    DB -->|"Triggers"| MutTable
    Manager -->|"Status()"| StateTable
    Syncer -->|"Export()"| Chunks["Git Chunks (.engram/)"]
    Manager -->|"Transport"| Remote[("Cloud Postgres")]
```

For details, see [Team Collaboration Workflows](#7.3).

**Sources**: [cmd/engram/main.go:120-137](), [internal/store/diagnostic.go:47-52](), [internal/store/diagnostic_repair_test.go:168-172]()

---

## Configuration Precedence

Engram resolves settings using a hierarchical resolution strategy to ensure flexibility across environments.

### Resolution Hierarchy
1. **CLI Flags**: Highest priority (e.g., `engram serve --port`).
2. **Environment Variables**: System-level overrides like `ENGRAM_CLOUD_TOKEN`.
3. **Local Config**: `~/.engram/cloud.json` or `.engram/config.json` at the repo root.
4. **Defaults**: Hardcoded system fallbacks from `store.DefaultConfig()` [cmd/engram/main_test.go:29-37]().

For details, see [Configuration Precedence](#7.4).

**Sources**: [cmd/engram/main_test.go:29-37]()

---

## Doctor Diagnostic System

The `engram doctor` command and `mem_doctor` MCP tool provide automated operational diagnostics against local SQLite stores and generic MCP client registrations [docs/DOCTOR.md:3-76]().

### Check Registry
Diagnostics are structured around a registry of checks initialized by `diagnostic.DefaultRegistry()` [internal/diagnostic/registry.go:36-49](). Registered check codes include `session_project_directory_mismatch`, `manual_session_name_project_mismatch`, `invalid_session_identity`, `orphaned_observation_session`, `orphaned_pending_relations`, `unowned_session_project`, `ambiguous_active_runtime_sessions`, `sync_mutation_required_fields`, `sync_target_closed_space`, and `sqlite_lock_contention` [internal/diagnostic/checks.go:17-26]().

### Repair Modes & Safeguards
The system supports structured repair workflows via `engram doctor repair` with explicit modes:
- **Plan**: `RepairModePlan` identifies issues without writing changes [internal/diagnostic/repair.go:14]().
- **Dry-Run**: `RepairModeDryRun` simulates reclassifications and data adjustments [internal/diagnostic/repair.go:15]().
- **Apply**: `RepairModeApply` executes corrections, backing up SQLite databases with restricted permissions (`0600`/`0700`) prior to mutation [docs/DOCTOR.md:45-48](), [internal/diagnostic/repair.go:16]().
- **Alias Veto**: Repair planning inspects local `project_aliases` evidence to veto contradictory reclassifications [docs/DOCTOR.md:30-44]().

### System Mapping: Diagnostic Pipeline
This diagram shows how diagnostics flow from CLI/MCP interfaces through the validation runner to persistence layers.

Diagram: Diagnostic Pipeline Execution
```mermaid
graph LR
    subgraph "Interfaces"
        CLI["cmdDoctor [cmd/engram/doctor.go:16]"]
        MCP["mem_doctor Tool [docs/DOCTOR.md:24]"]
    end

    subgraph "Diagnostic Engine [internal/diagnostic/]"
        Runner["Runner.RunAll() [cmd/engram/main.go:76]"]
        Registry["DefaultRegistry() [internal/diagnostic/registry.go:36]"]
        Plan["BuildRepairPlan() [internal/diagnostic/repair.go:170]"]
    end

    subgraph "Persistence [internal/store/]"
        Store["Store.ListDiagnosticSessions() [internal/store/diagnostic.go:172]"]
        Repair["RepairPendingSessionProjects() [internal/diagnostic/repair.go:54]"]
    end

    CLI --> Runner
    MCP --> Runner
    Runner --> Registry
    Runner --> Store
    CLI --> Plan
    Plan --> Repair
```

For details, see [Doctor Diagnostic System](#7.5).

**Sources**: [docs/DOCTOR.md:3-76](), [cmd/engram/doctor.go:16-153](), [internal/diagnostic/checks.go:17-26](), [internal/diagnostic/registry.go:36-49](), [internal/diagnostic/repair.go:14-170](), [internal/store/diagnostic.go:172-172]()

---

