<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · extra page Hybrid Storage & Migration · fetched 2026-11-19 -->

# Hybrid Storage & Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.compaction.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.compaction.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.free-plan.test.tsx](apps/screenpipe-app-tauri/components/settings/__tests__/retention-settings.free-plan.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-migration-card.test.tsx](apps/screenpipe-app-tauri/components/settings/storage-migration-card.test.tsx)
- [apps/screenpipe-app-tauri/components/settings/storage-migration-card.tsx](apps/screenpipe-app-tauri/components/settings/storage-migration-card.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-gate.test.tsx](apps/screenpipe-app-tauri/components/storage-migration-gate.test.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-gate.tsx](apps/screenpipe-app-tauri/components/storage-migration-gate.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx](apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx)
- [apps/screenpipe-app-tauri/components/storage-migration-prompt.tsx](apps/screenpipe-app-tauri/components/storage-migration-prompt.tsx)
- [apps/screenpipe-app-tauri/src-tauri/src/feedback_upload.rs](apps/screenpipe-app-tauri/src-tauri/src/feedback_upload.rs)
- [apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs](apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs)
- [crates/screenpipe-db/Cargo.toml](crates/screenpipe-db/Cargo.toml)
- [crates/screenpipe-db/src/db/setup.rs](crates/screenpipe-db/src/db/setup.rs)
- [crates/screenpipe-db/src/storage/bulk/cache.rs](crates/screenpipe-db/src/storage/bulk/cache.rs)
- [crates/screenpipe-db/src/storage/bulk/elements.rs](crates/screenpipe-db/src/storage/bulk/elements.rs)
- [crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs](crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs)
- [crates/screenpipe-db/src/storage/bulk/elements/retention.rs](crates/screenpipe-db/src/storage/bulk/elements/retention.rs)
- [crates/screenpipe-db/src/storage/bulk/lifecycle.rs](crates/screenpipe-db/src/storage/bulk/lifecycle.rs)
- [crates/screenpipe-db/src/storage/bulk/mod.rs](crates/screenpipe-db/src/storage/bulk/mod.rs)
- [crates/screenpipe-db/src/storage/bulk/schema.rs](crates/screenpipe-db/src/storage/bulk/schema.rs)
- [crates/screenpipe-db/src/storage/bulk/tests.rs](crates/screenpipe-db/src/storage/bulk/tests.rs)
- [crates/screenpipe-db/src/storage/diagnostics.rs](crates/screenpipe-db/src/storage/diagnostics.rs)
- [crates/screenpipe-db/src/storage/faults.rs](crates/screenpipe-db/src/storage/faults.rs)
- [crates/screenpipe-db/src/storage/import.rs](crates/screenpipe-db/src/storage/import.rs)
- [crates/screenpipe-db/src/storage/in_place.rs](crates/screenpipe-db/src/storage/in_place.rs)
- [crates/screenpipe-db/src/storage/lifecycle.rs](crates/screenpipe-db/src/storage/lifecycle.rs)
- [crates/screenpipe-db/src/storage/mod.rs](crates/screenpipe-db/src/storage/mod.rs)
- [crates/screenpipe-db/src/storage/reclaim.rs](crates/screenpipe-db/src/storage/reclaim.rs)
- [crates/screenpipe-db/src/storage/schema.rs](crates/screenpipe-db/src/storage/schema.rs)
- [crates/screenpipe-db/src/storage/sealing.rs](crates/screenpipe-db/src/storage/sealing.rs)
- [crates/screenpipe-db/tests/hybrid_storage.rs](crates/screenpipe-db/tests/hybrid_storage.rs)
- [crates/screenpipe-db/tests/in_place_migration.rs](crates/screenpipe-db/tests/in_place_migration.rs)
- [crates/screenpipe-db/tests/migration_source_recovery.rs](crates/screenpipe-db/tests/migration_source_recovery.rs)
- [crates/screenpipe-engine/tests/fixtures/retention-bulk-failure-diagnostic.txt](crates/screenpipe-engine/tests/fixtures/retention-bulk-failure-diagnostic.txt)

</details>



## Purpose and Scope

Screenpipe employs a hybrid storage architecture that blends on-disk compact Parquet payload archive files with relational SQLite metadata and indexes `[crates/screenpipe-db/src/storage/mod.rs:5-7]`. This hybrid approach enables advanced storage compaction, archival, and efficient search while maintaining seamless real-time recording capabilities. This page covers the implementation mechanics of this hybrid storage, migration workflows including resumable in-place conversions, error handling, migration progress tracking, and the interactive user interface components managing migration states.

---

## 1. HybridStorage: Architecture and Role

`HybridStorage` is the core abstraction defined in `crates/screenpipe-db/src/storage/mod.rs` that manages a dual storage model combining:

- **SQLite DB**: Handles indexing, relational metadata, and search using WAL mode and FTS5 extensions `[crates/screenpipe-db/src/storage/mod.rs:198-206]`.
- **Parquet Payload Archives**: Store large payload data compactly in columnar Parquet files external to SQLite for scalable storage `[crates/screenpipe-db/src/storage/mod.rs:5-7]`.

`HybridStorage` interacts with these layers to read, write, seal, and reclaim storage efficiently.

### Key Components and Data Flow

- **Payload Directory Structure**: Archives are organized under the storage root within designated payload paths, e.g., `bulk-v1/elements/` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:122]`.
- **Sealing Process**: Records are collected from SQLite `*_rows` staging tables, encoded into Parquet archives, and metadata within SQLite is updated to mark these records as archived `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.
- **Reclamation**: Old, unused payload files are identified and safely deleted to reclaim disk space `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- **In-place SQLite Conversion**: An offline exclusive SQLite connection runs a conversion process to progressively embed these archives’ data into SQLite/indexes without data loss or service interruption `[crates/screenpipe-db/src/storage/in_place.rs:51-68]`.
- **Migration Journaling/Diagnostics**: Progress, errors, and migration steps are durably logged in JSON and error files to facilitate retries and diagnostics `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:18-42]`.

```mermaid
flowchart TB
  subgraph StorageRoot["Storage Root on Disk"]
    SQL_DB[/"SQLite DB (WAL, FTS5)"/]
    Payload_Archives[/"Parquet Payload Archives"/]
    Error_Log["migration-error.txt"]
    Journal["storage-migration.json"]
  end

  User["User Recording & Queries"] --> SQL_DB
  SQL_DB -->|"seal_after / seal"| Payload_Archives
  SQL_DB -->|Track archived record refs| SQL_DB
  Payload_Archives -->|Reclaimer| Disk["Disk space reclaimed"]
  Migration["in_place::convert"] --> SQL_DB
  Migration --> Payload_Archives
  Migration --> Error_Log
  Migration --> Journal
```

Sources:  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  
- `crates/screenpipe-db/src/storage/in_place.rs:1-154`  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:1-195`  

---

## 2. Sealing: Creating Parquet Payload Archives

Sealing is the process that converts staged live records from SQLite into compacted Parquet archive files on disk `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.

### How Sealing Works

1. **Identify Sealable Records**: Query `_bulk_element_rows` for records flagged as not deleted and ready for sealing `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:76-81]`.
2. **Select Range**: Retrieve a contiguous range of records to encode `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:83-90]`.
3. **Encoding and Verification**:  
   - Records are encoded via the `codec` module into a Parquet file named with a UUID under `bulk-v1/elements/` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:120-124]`.
   - Encoding includes data parity checks; decoding back verifies the archive integrity `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:168-175]`.
4. **Write Metadata in SQLite**: Insert the archive’s description and rows into `_bulk_files` `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:136-143]`.
5. **Settle and Sync**: Sync directory metadata to ensure durable committing `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:180-188]`.
6. **Mark Records as Archived**: Update SQLite to mark sealed records so they aren't reprocessed `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95]`.
7. **Return Next Cursor**: Provide a cursor ID for incremental sealing continuation `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:58-63]`.

### Important Function: `seal_after`

- `seal_after` loops to find the next sealable range and rewrite the archive `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:58-95]`.
- Avoids interfering with concurrent edits by retrying if a range is blocked `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:64-94]`.
- Uses a write lock pool to serialize file metadata updates `[crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:135]`.

```mermaid
sequenceDiagram
  participant Storage as HybridStorage
  participant Pool as SqlitePool
  participant Writer as SqliteWritePool
  participant Parquet as codec::write

  Storage->>Pool: Query _bulk_element_rows for sealable records
  alt Records available
    Storage->>Writer: Lock writer & insert bulk file metadata
    Writer-->>Parquet: Request encode records to Parquet file
    Parquet-->>Writer: Confirm parity and encoding success
    Storage->>Pool: Update records as archived with file ref
    Storage->>Caller: Return count of sealed records and cursor
  else No sealable records
    Storage->>Caller: Return 0 and current cursor
  end
```

Sources:  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  

---

## 3. Reclamation: Disk Space Recovery

Reclamation safely removes old Parquet archive files no longer referenced or needed, freeing disk space without disrupting live recording `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.

- Uses a `Reclaimer` type that scans storage roots for unreferenced archives `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- Deletes safely only after ensuring no ongoing migration or referencing `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
- Runs asynchronously alongside migration and recording `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.

Sources:  
- `crates/screenpipe-db/src/storage/in_place.rs:135-139`

---

## 4. In-Place SQLite Conversion

To migrate legacy or external payloads into a consistent resident format, Screenpipe provides an **in-place conversion** operation that operates under exclusive offline SQLite ownership `[crates/screenpipe-db/src/storage/in_place.rs:4-7]`.

### Conversion Workflow

- Acquires an exclusive SQLite manager lease on the database file `[crates/screenpipe-db/src/storage/in_place.rs:77-79]`.
- Opens the database with appropriate pragmas for exclusive locking `[crates/screenpipe-db/src/storage/in_place.rs:92-118]`.
- Uses a single offline SQLite connection pool with limited concurrency `[crates/screenpipe-db/src/storage/in_place.rs:119-122]`.
- Runs migration steps atomically in batches `[crates/screenpipe-db/src/storage/in_place.rs:145-154]`:
  - Converts Parquet payloads or other bulk payloads into resident SQLite indexes `[crates/screenpipe-db/src/storage/in_place.rs:51-58]`.
  - Optionally reclaims payload files once safely embedded `[crates/screenpipe-db/src/storage/in_place.rs:135-139]`.
  - Updates `_storage_conversion_steps` table to track progress persistently `[crates/screenpipe-db/src/storage/in_place.rs:146]`.
- Supports **resuming after interruptions**, avoiding starting over `[crates/screenpipe-db/src/storage/in_place.rs:63-68]`.
- Includes consistency checks and validation `[crates/screenpipe-db/src/storage/in_place.rs:83-84]`.

### OfflineFile

- Encapsulates the exclusive SQLite File handle, connection pool, and lease `[crates/screenpipe-db/src/storage/in_place.rs:14-18]`.
- Ensures asynchronous shutdown and proper resource cleanup when dropped `[crates/screenpipe-db/src/storage/in_place.rs:20-34]`.

### Reserve Disk Space

- `reserve()` verifies enough free disk space is available before conversion batches `[crates/screenpipe-db/src/storage/in_place.rs:42-49]`.
- Ensures a buffer of space proportional to the configured `StorageBudget` `[crates/screenpipe-db/src/storage/in_place.rs:36-40]`.

```mermaid
classDiagram
  class OfflineFile {
    - Option<std::fs::File> file
    - SqlitePool pool
    - Option<SqliteManagerLease> lease
    + drop()
  }
  
  class HybridStorage {
    + root: PathBuf
    + descriptor: StorageDescriptor
    + decoder: DecoderPool
  }

  class MigrationProgress {
    <<trait>>
    + phase(phase_name: &str) -> Self
  }

  HybridStorage "1" --> "1..*" OfflineFile : owns during conversion
  OfflineFile --> SqlitePool : manages SQLite connections with exclusive locking
  HybridStorage --> MigrationProgress : reports migration staging progress
```

Sources:  
- `crates/screenpipe-db/src/storage/in_place.rs:14-154`  

---

## 5. Migration Journaling & Diagnostic State

Screenpipe records migration state between app sessions to ensure recoverability and user transparency `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:18-42]`.

### StorageMigrationState

- Wraps an internal `Operation` with a mutex for safe cross-thread access `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:93]`.
- `Operation` tracks `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:55-69]`:
  - Migration root path
  - Busy flag
  - Recovering flag
  - Message/status string
  - Error details
  - Timing info (start time, elapsed seconds)
  - Records processed, total record count
  - Bytes saved and available
  - Completion state
  - Background (hidden) migration flag

### Error Journals

- Migration errors are serialized to readable retry blocks (`storage-migration-error.txt`) with meaningful messages `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:39-42]`.
- Migration progress and checkpoints recorded in `storage-migration.json` `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:29-30]`.

### Commands exposed to frontend (Tauri commands)

- `get_storage_migration_activity` returns the current `StorageMigrationActivity` for UI polling `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:112-117]`.
- Controls progress updates via `update_operation()` that also emits Tauri events for webview listeners `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:119-127]`.

### Hidden UI Migration Starts

- Background (ui-hidden) migrations start automatically when permitted by policy and state `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:151-190]`.
- Logs both successes and failures without direct user interaction `[apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:169-190]`.

```mermaid
flowchart LR
  subgraph NativeBackend["Native Backend (Rust)"]
    MigrationState["StorageMigrationState (Mutex<Operation>)"]
    OperationDetails["Operation State: message, error, progress, etc."]
    MigrationErrorFile["storage-migration-error.txt"]
    MigrationJournal["storage-migration.json"]
    TauriCommands["get_storage_migration_activity"]
    EventEmitter["storage-migration-activity event"]
  end

  subgraph Frontend["Frontend (Webview)"]
    UI["StorageMigrationPrompt UI"]
  end

  MigrationState --> OperationDetails
  OperationDetails -.-> MigrationErrorFile
  OperationDetails -.-> MigrationJournal
  MigrationState --> TauriCommands
  TauriCommands --> EventEmitter
  EventEmitter --> UI
  UI --> TauriCommands
```

Sources:  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:21-125`  

---

## 6. Desktop Storage Migration User Experience (UX)

Screenpipe's desktop application presents UI components that interact with the migration state to provide users clear migration controls and messaging `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:38-79]`:

- The `StorageMigrationPrompt` component triggers when legacy storage is detected and migration is needed `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:68-79]`.
- It explains migration impact such as paused recording, system awake requirement `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:71-73]`.
- Offers buttons: **Start now**, **Do later**, **Try again** to control migration initiation and retries `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:54-76]`.
- Respects users' choice to defer migration for the current app session via session storage `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:81-92]`.
- Avoids repetitive prompts within the same app process unless the app is restarted (new session ID) `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:94-104]`.
- Shows progress, errors, and completion messages clearly `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.
- Also supports handling interrupted migrations and recovery workflows `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.

```mermaid
flowchart TB
  UI["StorageMigrationPrompt"]
  CommandLayer["Tauri Commands"]
  Backend["StorageMigrationState + in_place::convert"]

  UI -->|invoke startStorageMigration| CommandLayer
  UI -->|invoke cancelStorageMigration| CommandLayer
  UI -->|invoke deleteOriginalStorageDatabase| CommandLayer

  CommandLayer --> Backend
  Backend -->|emit storage-migration-activity| UI

  UI --> SessionStorage["Session Storage: doLaterFlag"]
  SessionStorage -.-> UI
```

### Testing & Resilience

- Tests validate withheld prompts if migration is busy or blocked due to app state `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:38-56]`.
- Tests cover interrupted in-place conversions showing only resume options `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:58-67]`.
- Confirms migration prompts respect session storage to avoid nagging `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:81-92]`.
- Verifies the prompt shows contextual messaging about storage state and migration readiness `[apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:68-79]`.

Sources:  
- `apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:1-133`  

---

## 7. Summary Diagram: Bridging Concepts to Code Entities

```mermaid
flowchart TB
  subgraph "Hybrid Storage Core"
    HS["HybridStorage (crates/screenpipe-db/src/storage/mod.rs)"]
    Parquet["Parquet Payload Archives"]
    SQLite["SQLite DB with FTS5"]
  end

  subgraph "Sealing & Reclamation"
    Seal["seal_after / seal (bulk/elements/lifecycle.rs)"]
    Reclaim["Reclaimer (storage/reclaim.rs)"]
  end

  subgraph "Migration & In-place Conversion"
    Offline["OfflineFile (storage/in_place.rs)"]
    Convert["convert / recover_recording (storage/in_place.rs)"]
    Progress["StorageMigrationState (storage_migration.rs)"]
    ErrorJournal["storage-migration-error.txt"]
    MigrationJournal["storage-migration.json"]
  end

  subgraph "Desktop Application UX"
    UI["StorageMigrationPrompt (storage-migration-prompt.tsx)"]
    Commands["Tauri Commands (storage_migration.rs)"]
  end

  UserRecording["User Recording & Queries"] --> HS
  HS --> Parquet
  HS --> SQLite

  HS --> Seal --> Parquet
  HS --> Reclaim --> DiskSpaceFree["Disk Free / Reclaimed"]

  Convert --> Offline --> SQLite
  Convert --> Seal
  Convert --> Progress --> ErrorJournal & MigrationJournal

  Commands --> Progress
  UI --> Commands
  Progress --> UI
```

Sources:  
- `crates/screenpipe-db/src/storage/mod.rs:198-206`  
- `crates/screenpipe-db/src/storage/bulk/elements/lifecycle.rs:48-95`  
- `crates/screenpipe-db/src/storage/in_place.rs:14-154`  
- `apps/screenpipe-app-tauri/src-tauri/src/storage_migration.rs:21-125`  
- `apps/screenpipe-app-tauri/components/storage-migration-prompt.test.tsx:1-133`

---

