<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · extra page Storage, Cleanup and Diagnostics · fetched 2026-11-12 -->

# Storage, Cleanup and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice-service/main.go
- desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift
- desktop/windows/VoiceWorkbench/App.xaml.cs
- internal/diag/diag.go
- internal/diag/diag_test.go
- internal/engine/engine.go
- internal/msg/msg.go
- internal/store/db.go
- internal/store/legacy.go
- internal/store/store.go
- internal/store/store_test.go
- internal/workbench/bundled_test.go
- internal/workbench/cleanup.go
- internal/workbench/preferences.go
- internal/workbench/runtime_install.go

</details>



## Purpose and Scope
This document details the persistence, migration, directory management, residual resource reclamation, and diagnostic logging subsystems within the `yovoice` Go backend service. It covers the SQLite-based state store (`internal/store`), legacy `state.json` migration, storage path relocation handlers (`cmd/yovoice-service`), garbage collection of stale artifacts (`internal/workbench`), and structured process logging (`internal/diag`).

Sources: [internal/store/store.go:1-36](), [cmd/yovoice-service/main.go:1-42](), [internal/workbench/cleanup.go:1-25]()

---

## 1. SQLite Store and Snapshot Persistence

State persistence is managed by the `Store` struct in `internal/store/store.go`. Rather than persisting unstructured blobs on every mutation, `Store` maintains an in-memory `schema.State` synchronized with a single SQLite database (`yovoice.db`) via transactional snapshots (`internal/store/db.go`).

### Architecture and Data Flow
The database uses `DELETE` journal mode and `FULL` synchronous pragmas to ensure reliability on network or external storage volumes [internal/store/db.go:143-156()]. Connection pooling is strictly limited (`db.SetMaxOpenConns(1)`) to serialize access and release file handles for corruption recovery or directory migration [internal/store/db.go:163-165()].

```mermaid
graph TD
    subgraph "Memory Space"
        A["Store.Update"] --> B["clone(schema.State)"]
        B --> C["encode(next)"]
    end
    
    subgraph "Database Operations"
        C --> D["commit(db.db, s.saved, snap)"]
        D --> E["PRAGMA quick_check"]
        D --> F["yovoice.db"]
        D --> G["yovoice.backup.db"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: SQLite snapshot serialization and transactional commit pipeline.*

Sources: [internal/store/store.go:23-36](), [internal/store/db.go:18-55](), [internal/store/db.go:143-171]()

### Key Classes and Functions
- `store.Store`: Holds the database connection `db`, root directory `Root`, execution mutex `mu`, and `snapshot` structures tracking dirty rows [internal/store/store.go:25-36()].
- `store.Update(change func(*schema.State), persist bool)`: Clones the current state, applies modifications, encodes entity maps (`table`), and writes modified rows within a single database transaction [internal/store/store.go:203-252()].
- `store.openDB(path string)`: Opens SQLite with custom DSN parameters (`busy_timeout`, `journal_mode=DELETE`, `synchronous=FULL`) and executes schema migrations [internal/store/db.go:143-171()].

Sources: [internal/store/store.go:23-36](), [internal/store/store.go:203-252](), [internal/store/db.go:143-171]()

---

## 2. Legacy `state.json` Migration and Recovery

When upgrading from older versions, `Store.open()` checks for the presence of the SQLite database [internal/store/store.go:83-86()]. If `yovoice.db` does not exist, it triggers legacy ingestion.

### Migration Lifecycle
1. `readLegacy(s.Root)` imports configuration, drafts, voices, and history from legacy JSON files (`state.json` and `state.backup.json`) [internal/store/store.go:86-88()].
2. `createDB(path, state, nil)` initializes a fresh SQLite database and populates tables (`settings`, `characters`, `drafts`, `voices`, `models`, `history`, `ai_providers`) [internal/store/db.go:27-36()].
3. `retireLegacy(s.Root)` archives or removes the old JSON persistence files once SQLite verification succeeds [internal/store/store.go:112-113()].
4. If corruption is detected via `checkDB()` (`PRAGMA quick_check`), `Store.restore()` isolates the corrupted file into a timestamped `yovoice.corrupt-*.db` artifact and falls back to `yovoice.backup.db` [internal/store/store.go:101-108(), internal/store/store.go:133-153()].

Sources: [internal/store/store.go:83-114](), [internal/store/db.go:27-36](), [internal/store/db.go:200-210]()

---

## 3. Storage Relocation and Configuration

The data root directory can be relocated by desktop hosts or CLI arguments. Service initialization handles path validation and locking via command-line flags.

### Startup Execution Path
```mermaid
graph TD
    subgraph "CLI Entrypoint"
        A["os.Args"] --> B{"--prepare-data?"}
        B -- Yes --> C["store.PrepareDefault()"]
        B -- No --> D{"--data-root?"}
        D -- Yes --> E["printDataRoot()"]
        D -- No --> F{"--set-data-root?"}
        F -- Yes --> G["setDataRoot(path)"]
        F -- No --> H["run() main service loop"]
    end

    subgraph "Service Initialization"
        H --> I["os.MkdirAll(root)"]
        I --> J["platform.Lock(service.lock)"]
        J --> K["workbench.New(root)"]
        K --> L["wb.Reconcile()"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Service bootstrap workflow handling storage relocation parameters and file-locking.*

Sources: [cmd/yovoice-service/main.go:28-56](), [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:1-40]()

### Key Functions
- `main.run()`: Evaluates command-line arguments `--prepare-data`, `--data-root`, and `--set-data-root` before initializing the environment variables (`WORKBENCH_DATA`, `WORKBENCH_TOKEN`, `WORKBENCH_WEB`) [cmd/yovoice-service/main.go:28-46()].
- `DataRoot.resolve()` (macOS Swift Host): Resolves the active data directory by checking environment variables, querying `yovoice-service --data-root`, or defaulting to `~/.yovoice` [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:5-13()].
- `DataRoot.confirmAvailable()`: Protects against silent data loss if an external or relocated storage volume is unmounted, displaying a native modal prompt [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:45-84()].

Sources: [cmd/yovoice-service/main.go:28-46](), [desktop/macos/Sources/VoiceWorkbenchMac/DataRoot.swift:5-84]()

---

## 4. Residual Cleanup and Stale Resource Reclamation

The workbench automatically sweeps temporary files, orphaned generations, and unreferenced media upon startup or through periodic background calls.

### Cleanup Subroutines
- `Workbench.removeStale()`: Purges temporary directory markers (`.project-*`, `.state-*`), incomplete downloads (`audio-*`), and temporary upload segments (`upload-`, `api-upload-`, `[0-9a-f]{32}.wav`) [internal/workbench/cleanup.go:19-43()].
- `Workbench.removeStaleRuntimes()`: Scans the `runtime/` folder matching `vX.Y.Z-backend-nonce` patterns, removing engine binaries that are no longer referenced by `State.RuntimePath` or `State.Runtimes` [internal/workbench/cleanup.go:45-67(), internal/workbench/cleanup.go:14()].
- `Workbench.CleanupResiduals()`: Enforces a 24-hour grace period (`orphanHistoryGrace`) on unreferenced history versions and superseded story script takes, calculating freed disk space via `CleanupReport` [internal/workbench/cleanup.go:75-76(), internal/workbench/cleanup.go:200-246()].

| Target Artifact | Rule / Grace Period | Code Reference |
| :--- | :--- | :--- |
| **Temporary Uploads** | Immediately purged on startup if unmatched or left over from crashed sessions | [internal/workbench/cleanup.go:37-41]() |
| **Orphaned History** | Retained for 24 hours (`orphanHistoryGrace`), then removed if not bound to an active draft timeline | [internal/workbench/cleanup.go:75-76(), internal/workbench/cleanup.go:208-214]() |
| **Superseded Takes** | Replaced sentence-level audio versions removed from timeline tracks | [internal/workbench/cleanup.go:174-198(), internal/workbench/cleanup.go:217-219]() |
| **Unreferenced Media** | Evaluated against `State.MediaRefs()` maps for `outputs` and `voices` | [internal/workbench/cleanup.go:115-130]() |

Sources: [internal/workbench/cleanup.go:14-67](), [internal/workbench/cleanup.go:75-130](), [internal/workbench/cleanup.go:200-245]()

---

## 5. Diagnostic Logging

The `internal/diag` package provides structured logging facilities that capture service events, storage migrations, engine stderr streams, and panic recoveries into rotating log files inside the data root's `logs/` directory.

### Implementation Details
- `diag.Log(root string, event string, keysAndValues ...any)`: Appends structured entries with timestamps to the central diagnostic log.
- `diag.OpenProcessLog(path string, prefix string)`: Connects subprocess standard error and output streams (such as `audio.cpp` instances managed by `engine.Engine`) to disk log targets for offline debugging [internal/engine/engine.go:157-167()].

Sources: [cmd/yovoice-service/main.go:65-81](), [internal/engine/engine.go:157-167]()

---

