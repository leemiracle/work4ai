<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Act: Apply, Journal, and Undo · fetched 2026-11-19 -->

# Act: Apply, Journal, and Undo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/act/apply.ts](src/act/apply.ts)
- [src/act/backup.ts](src/act/backup.ts)
- [src/act/cli.ts](src/act/cli.ts)
- [src/act/journal.ts](src/act/journal.ts)
- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/act/undo.ts](src/act/undo.ts)
- [src/optimize.ts](src/optimize.ts)
- [tests/act-journal.test.ts](tests/act-journal.test.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/act-undo.test.ts](tests/act-undo.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)

</details>



## Purpose and Scope
This page documents the implementation of the `src/act/` subsystem within CodeBurn (`https://github.com/getagentseal/codeburn`). The `act` subsystem bridges optimization detection (`src/optimize.ts`) and direct remediation by translating abstract `WasteFinding` objects into concrete, transactional file mutations (`ActionPlan` and `PlannedChange`). It provides atomic application with pre-execution snapshotting, JSONL journaling (`ActionRecord`), drift checking via SHA-256 hashing, precise rollback on failure, file-based undo (`undoAction`), and longitudinal savings tracking (`computeActReport`).

---

## 1. From Findings to Action Plans: Planning and Safety Contracts

Optimization detectors surface waste (e.g., unused MCP servers, bloated `CLAUDE.md` files, unoptimized model defaults) as `WasteFinding` records. The `src/act/plans.ts` module maps these findings into executable plans via `planFindings()` and `planFor()` [src/act/plans.ts:98-105]().

### Planning Data Structures
An `ActionPlan` defines a set of `PlannedChange` entities along with metadata such as affected MCP servers and baseline context [src/act/types.ts:65-77](). A `PlannedChange` can be an `edit`, `create`, or `move` operation [src/act/types.ts:61-64](). Each content mutation carries an optional `expectedHash` (the SHA-256 hash of the target file when the plan was built) to prevent silent clobbering if the file is modified concurrently [src/act/types.ts:55-60]().

```mermaid
graph TD
    subgraph "Natural Language & Detector Space"
        W1["'unused-mcp' / 'mcp-low-coverage'"]
        W2["'unused-skills' / 'unused-agents'"]
        W3["'bash-output-cap'"]
    end

    subgraph "Code Entity Space (src/act/plans.ts)"
        PF["planFindings() / planFor()"]
        BP["buildPlan()"]
        BM["buildMcpRemove()"]
        BA["buildArchive()"]
        BS["buildShellConfig()"]
    end

    subgraph "Output Contracts (src/act/types.ts)"
        AP["ActionPlan"]
        PC["PlannedChange (edit | create | move)"]
    end

    W1 --> PF
    W2 --> PF
    W3 --> PF
    PF --> BP
    BP --> BM
    BP --> BA
    BP --> BS
    BM --> AP
    BA --> AP
    BS --> AP
    AP --> PC
```
*Sources: [src/act/plans.ts:98-125](), [src/act/types.ts:61-77]()*

### Path Resolution and Version Gating
Plan generation relies on `resolvePaths()`, which constructs absolute paths for `.mcp.json`, `.claude/settings.json`, user configuration (`~/.claude.json`), skills, agents, commands, and shell profile configuration [src/act/plans.ts:77-96](). Certain plans (such as `mcp-alwaysload-hygiene`) enforce version gates by probing the installed CLI version via `probeClaudeVersion()` executing `claude --version` with a strict timeout [src/act/plans.ts:65-75]().

Sources: [src/act/plans.ts:65-125](), [src/act/types.ts:55-77]()

---

## 2. The Act Transaction: Apply, Journal, and Undo

The `src/act/apply.ts` module implements the sole mutation pipeline for applying action plans [src/act/apply.ts:8-12](). 

### Transaction Lifecycle
The execution sequence guarantees atomicity through file locking, pre-execution backups, hash drift verification, sequential writes, post-apply hashing, and durable journal appending [src/act/apply.ts:12-105]().

```mermaid
graph TD
    A["runAction(plan, actionsDir)"] --> B["withLock() acquire advisory lock"]
    B --> C["mkdir(backupDir) & snapshotFile() backups"]
    C --> D["sha256File() check expectedHash drift"]
    D -- "Drift Detected" --> E["Throw Error & Abort (No Mutation)"]
    D -- "Match" --> F["Execute mutations (rename / writeFile)"]
    F -- "Error Thrown" --> G["revertChange() reverse applied changes"]
    G --> H["Remove backupDir & rethrow error"]
    F -- "Success" --> I["lstat() & sha256File() compute afterHash"]
    I --> J["appendRecord() write ActionRecord to journal.jsonl"]
    J --> K["Return ActionRecord"]
```
*Sources: [src/act/apply.ts:12-105](), [src/act/backup.ts:1-50](), [src/act/journal.ts:1-40]()*

### Backup and Restoration (`src/act/backup.ts`)
Before any file is mutated, `snapshotFile()` copies existing target files into a designated backup directory (`backups/<id>/<n>.bak`) relative to the actions directory [src/act/apply.ts:23-28](). If a target file does not exist, its snapshot reference is recorded as `null` [src/act/types.ts:13](). The `revertChange()` function restores original byte content or removes files that were created by the action [src/act/apply.ts:100]().

### Journaling (`src/act/journal.ts`)
Successful transactions produce an `ActionRecord` appended as a JSON line to `journal.jsonl` [src/act/journal.ts:1-30]() via `appendRecord()` [src/act/apply.ts:97](). Concurrent writes across processes or GUI surfaces are serialized using `withLock()` [src/act/journal.ts:31-60]().

### Undo (`src/act/undo.ts`)
The `undoAction()` function reverses an applied action by locating its `ActionRecord`, verifying that current file hashes match recorded `afterHash` values (to prevent undoing over unrecorded modifications), restoring backups, and updating the journal record status from `applied` to `undone` [src/act/undo.ts:1-77]().

Sources: [src/act/apply.ts:1-105](), [src/act/backup.ts:1-78](), [src/act/journal.ts:1-80](), [src/act/undo.ts:1-77]()

---

## 3. Baselines and Realized Savings Calculation

To measure whether applied fixes successfully reduce token overhead, CodeBurn captures baselines at apply time and evaluates post-apply sessions [src/act/report.ts:36-110]().

### Baseline Capture and Metric Reconciliation
When an action is applied, an `ActionBaseline` is embedded in the `ActionRecord` [src/act/types.ts:33-41](). This captures the window size, capture timestamp, estimated token savings, affected session counts, and kind-specific metrics (e.g., server name to schema tokens per session for MCP removals) [src/act/types.ts:20-38]().

```mermaid
graph TD
    subgraph "Capture Space (At Apply Time)"
        R1["WasteFinding"] --> B1["ActionBaseline (windowDays, metrics, estimatedTokens)"]
        B1 --> AR["ActionRecord (status: 'applied')"]
    end

    subgraph "Reconciliation Space (computeActReport)"
        AR --> CR["computeActReport()"]
        PS["Parsed Post-Apply Sessions"] --> CR
        CR --> WSC["Window-Scaled Estimation"]
        CR --> RZ["Realized Tokens Calculation"]
        RZ --> V["AppliedVerdict ('worked' | 'partial' | 'no-effect' | 'pending')"]
    end
```
*Sources: [src/act/types.ts:33-41](), [src/act/report.ts:67-110]()*

### Realized Savings Evaluation (`computeActReport`)
The `computeActReport()` function in `src/act/report.ts` compares pre-apply baselines against post-apply session telemetry [src/act/report.ts:11-110](). 

| Action Kind | Realization Metric | Verdict Threshold (`VERDICT_WORKED_RATIO`) |
| :--- | :--- | :--- |
| `mcp-remove` / `mcp-project-scope` | Per-session schema tokens multiplied by post-window session count (excluding keepers) [src/act/report.ts:180-210]() | Realized tokens $\ge 70\%$ of window-scaled estimate [src/act/report.ts:5-10]() |
| `archive-*` (skill, agent, command) | Definition token footprint multiplied by post-window session execution count [src/act/report.ts:54-58]() | Realized tokens $\ge 70\%$ of window-scaled estimate |
| `claude-md-rule` / `shell-config` | Frequency reduction of target junk reads or command output caps | Rate reduction $\ge 70\%$ |
| `guard-install` | Session cost and abandonment correlation tracking [src/act/report.ts:83-90]() | Tracked as correlation metrics [src/act/report.ts:39-44]() |

Applied fixes are assigned an `AppliedVerdict` (`worked`, `partial`, `no-effect`, or `pending`) based on whether realized savings meet the threshold after satisfying the minimum age requirement (`REPORT_MIN_AGE_DAYS`) [src/act/types.ts:79-105]().

Sources: [src/act/report.ts:1-300](), [src/act/types.ts:33-105]()

---

