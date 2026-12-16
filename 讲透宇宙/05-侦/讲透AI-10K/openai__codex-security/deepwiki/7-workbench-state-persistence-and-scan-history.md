<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 7 Workbench: State Persistence and Scan History · fetched 2026-11-19 -->

# Workbench: State Persistence and Scan History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



The Workbench serves as the persistent state layer for Codex Security, utilizing a SQLite database (`workbench.sqlite3`) [plugins/codex-security/scripts/workbench_db.py:187-189]() to manage workspaces, scan runs, findings, triage records, and remediation tracking. By decoupling ephemeral scan execution from long-term repository history, the workbench supports finding deduplication, incremental scans, multi-repository campaigns, and persistent security workflows across sessions.

### System Architecture Overview

The workbench bridges **Natural Language Space** (user intent, titles, summaries, and triage notes) and **Code Entity Space** (files, line ranges, repository generations, and git revisions). It is implemented via Python scripts in `plugins/codex-security/scripts/` [plugins/codex-security/scripts/workbench_db.py:1-45]() invoked by the TypeScript SDK and CLI.

```mermaid
graph TD
    subgraph "Execution Space"
        A["finalize_scan_contract.py"] -- "Scan Contract" --> B["workbench_db.py"]
    end

    subgraph "Workbench (Code Entity Space)"
        B -- "SQL Mutations" --> C[("workbench.sqlite3")]
        D["workbench_native_indexes.py"] -- "Queries" --> C
        E["workbench_scan_history.py"] -- "Scans & Comparisons" --> C
    end

    C -- "History & State" --> A
```
Sources: [plugins/codex-security/scripts/workbench_db.py:1-55](), [plugins/codex-security/scripts/workbench_scan_history.py:1-44]()

---

## 7.1. Workbench Database, Schema, and Migrations

The database connection layer manages connection pooling, WAL mode, foreign key enforcement, and schema migrations. Lifecycle commands such as `create-workspace`, `start-scan`, `complete-scan`, and `fail-scan` control state transitions via `workbench_db.py` and `workbench_cli.py` [plugins/codex-security/scripts/workbench_cli.py:57-82]().

For detailed technical documentation on database connections, migrations, and lifecycle commands, see [Workbench Database, Schema, and Migrations](#7.1).

Sources: [plugins/codex-security/scripts/workbench_db.py:1-105](), [plugins/codex-security/scripts/workbench_cli.py:57-82]()

---

## 7.2. Indexes, Queries, and Scan History

To deliver high-performance terminal UI rendering and historical comparisons, the workbench provides specialized read-only query modules. `workbench_native_indexes.py` implements global finding indexes, repository lists, and staleness ranking [plugins/codex-security/scripts/workbench_native_indexes.py:1-34](). `workbench_scan_history.py` handles scan history listing, search casefolding, and scan comparison operations [plugins/codex-security/scripts/workbench_scan_history.py:1-68]().

For detailed technical documentation on indexes, queries, and scan history rendering, see [Indexes, Queries, and Scan History](#7.2).

Sources: [plugins/codex-security/scripts/workbench_native_indexes.py:1-34](), [plugins/codex-security/scripts/workbench_scan_history.py:1-68]()

---

## 7.3. Target State, Saved Results, and Usage Accounting

Target state tracking (`workbench_target.py` and `workbench_target_state.py`) maps worktree identities and repository generations to findings [plugins/codex-security/scripts/workbench_target_state.py:1-40](). Additionally, the workbench manages saved results, retained code coverage, deferred identities, usage accounting, and database snapshotting [plugins/codex-security/scripts/workbench_db.py:40-46]().

For detailed technical documentation on target identity, saved results, and usage accounting, see [Target State, Saved Results, and Usage Accounting](#7.3).

Sources: [plugins/codex-security/scripts/workbench_db.py:40-46](), [plugins/codex-security/scripts/workbench_target_state.py:1-40]()

---

