<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 6 Data Layer · fetched 2026-11-19 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/migrations/20250916100000_initial_schema.sql](frontend/src-tauri/migrations/20250916100000_initial_schema.sql)
- [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql](frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql)
- [frontend/src-tauri/src/api/api.rs](frontend/src-tauri/src/api/api.rs)
- [frontend/src-tauri/src/database/manager.rs](frontend/src-tauri/src/database/manager.rs)
- [frontend/src-tauri/src/database/mod.rs](frontend/src-tauri/src/database/mod.rs)
- [frontend/src-tauri/src/database/models.rs](frontend/src-tauri/src/database/models.rs)
- [frontend/src-tauri/src/database/repositories/mod.rs](frontend/src-tauri/src/database/repositories/mod.rs)
- [frontend/src-tauri/src/database/repositories/setting.rs](frontend/src-tauri/src/database/repositories/setting.rs)
- [frontend/src-tauri/src/database/setup.rs](frontend/src-tauri/src/database/setup.rs)
- [frontend/src-tauri/src/summary/llm_client.rs](frontend/src-tauri/src/summary/llm_client.rs)
- [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx](frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx)
- [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx](frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx)
- [frontend/src/components/SummaryModelSettings.tsx](frontend/src/components/SummaryModelSettings.tsx)

</details>



This page covers all persistent and semi-persistent storage used by the Meetily Tauri desktop application: the primary SQLite database, the browser-side IndexedDB store used for crash recovery, and the Tauri plugin key-value store used for preferences and onboarding status. It describes the `DatabaseManager`, the full schema, the migration strategy, and the repository layer that abstracts SQL queries from the rest of the application.

For how the summary generation system reads and writes to the database, see the AI Summary System [AI Summary System](#5). For how audio transcript segments are written during a live recording, see the Audio Recording System [Audio Recording System](#3).

---

## Storage Mechanisms Overview

Meetily uses three distinct storage mechanisms, each serving a different purpose:

**Storage Mechanisms by Role**

```mermaid
graph TD
  subgraph "Rust / Tauri Backend [src-tauri/src/database]"
    SQLite["meeting_minutes.sqlite\n(sqlx::SqlitePool)"]
    WAL["*.sqlite-wal / *.sqlite-shm\n(WAL journal files)"]
    SQLite --- WAL
  end

  subgraph "Frontend (WebView) [frontend/src]"
    IndexedDB["IndexedDB\n(browser-native)"]
    TauriStore["store.json\n(tauri-plugin-store)"]
  end

  subgraph "Consumers"
    MeetingsRepo["MeetingsRepository"]
    TranscriptsRepo["TranscriptsRepository"]
    SummaryRepo["SummaryProcessesRepository"]
    SettingsRepo["SettingsRepository"]
    OnboardingCtx["OnboardingProvider"]
    RecoveryComp["TranscriptRecovery component"]
  end

  MeetingsRepo --> SQLite
  TranscriptsRepo --> SQLite
  SummaryRepo --> SQLite
  SettingsRepo --> SQLite
  OnboardingCtx --> TauriStore
  RecoveryComp --> IndexedDB
```

Sources: [frontend/src-tauri/src/database/manager.rs:7-9](), [frontend/src-tauri/src/database/mod.rs:1-6]()

| Storage | Technology | Location | Contents |
|---|---|---|---|
| Primary database | SQLite via `sqlx` | `<AppDataDir>/meeting_minutes.sqlite` | Meetings, transcripts, summaries, settings, licensing |
| Legacy database | SQLite (old format) | `<AppDataDir>/meeting_minutes.db` | Auto-migrated from Python backend on first run |
| Browser recovery store | IndexedDB | WebView process | In-progress transcript metadata for crash recovery |
| Preferences store | `tauri-plugin-store` | `store.json` | Auth tokens, onboarding status |

---

## SQLite Database

### DatabaseManager

`DatabaseManager` in [frontend/src-tauri/src/database/manager.rs]() is the central struct that owns the `sqlx::SqlitePool` and coordinates all database lifecycle operations. It is held in `AppState` and injected into every Tauri command via `tauri::State<'_, AppState>`.

**DatabaseManager Lifecycle**

```mermaid
flowchart TD
  AppStart["app startup\ninitialize_database_on_startup()"]
  FirstLaunch{"is_first_launch()\nmeeting_minutes.sqlite\nexists?"}
  EmitEvent["emit 'first-launch-detected'\n→ LegacyDatabaseImport modal"]
  NormalInit["DatabaseManager::\nnew_from_app_handle()"]
  LegacyExists{"meeting_minutes.db\nexists?"}
  CopyLegacy["fs::copy .db → .sqlite\nrun migrations"]
  CreateFresh["Sqlite::create_database()\nrun migrations"]
  WALCheck{"WAL error\non open?"}
  DeleteWAL["remove .sqlite-wal\nremove .sqlite-shm"]
  RetryOpen["retry SqlitePool::connect()"]
  Ready["AppState { db_manager }\npool ready for queries"]
  Shutdown["cleanup()\nPRAGMA wal_checkpoint(TRUNCATE)\npool.close()"]

  AppStart --> FirstLaunch
  FirstLaunch -- "yes (missing)" --> EmitEvent
  FirstLaunch -- "no (exists)" --> NormalInit
  NormalInit --> LegacyExists
  LegacyExists -- "yes" --> CopyLegacy
  LegacyExists -- "no" --> CreateFresh
  CopyLegacy --> WALCheck
  CreateFresh --> WALCheck
  WALCheck -- "yes" --> DeleteWAL --> RetryOpen --> Ready
  WALCheck -- "no" --> Ready
  Ready --> Shutdown
```

Sources: [frontend/src-tauri/src/database/manager.rs:12-118](), [frontend/src-tauri/src/database/setup.rs:9-38]()

Key methods on `DatabaseManager`:

| Method | Description |
|---|---|
| `new(tauri_db_path, backend_db_path)` | Opens or creates the `.sqlite` file; runs `sqlx::migrate!` [frontend/src-tauri/src/database/manager.rs:12-38]() |
| `new_from_app_handle(app_handle)` | Resolves `AppDataDir`, then calls `new()` with WAL recovery on error [frontend/src-tauri/src/database/manager.rs:44-118]() |
| `is_first_launch(app_handle)` | Returns `true` if `meeting_minutes.sqlite` does not exist [frontend/src-tauri/src/database/manager.rs:121-130]() |
| `import_legacy_database(app_handle, path)` | Copies external `.db` to `AppDataDir/meeting_minutes.db`, then calls `new_from_app_handle()` [frontend/src-tauri/src/database/manager.rs:133-158]() |
| `pool()` | Returns `&SqlitePool` for use by repositories [frontend/src-tauri/src/database/manager.rs:160-162]() |
| `with_transaction(f)` | Wraps an async closure in a `BEGIN`/`COMMIT`/`ROLLBACK` transaction [frontend/src-tauri/src/database/manager.rs:164-182]() |

---

### Schema and Models

All Rust-side table representations live in [frontend/src-tauri/src/database/models.rs](). Each struct derives `sqlx::FromRow`, `Serialize`, and `Deserialize`.

**Entity-Relationship Diagram**

```mermaid
erDiagram
  meetings {
    TEXT id PK
    TEXT title
    TEXT created_at
    TEXT updated_at
    TEXT folder_path
  }
  transcripts {
    TEXT id PK
    TEXT meeting_id FK
    TEXT transcript
    TEXT timestamp
    TEXT summary
    TEXT action_items
    TEXT key_points
    REAL audio_start_time
    REAL audio_end_time
    REAL duration
  }
  summary_processes {
    TEXT meeting_id PK_FK
    TEXT status
    TEXT created_at
    TEXT updated_at
    TEXT error
    TEXT result
    TEXT start_time
    TEXT end_time
    INTEGER chunk_count
    REAL processing_time
    TEXT metadata
    TEXT result_backup
    TEXT result_backup_timestamp
  }
  transcript_chunks {
    TEXT meeting_id FK
    TEXT meeting_name
    TEXT transcript_text
    TEXT model
    TEXT model_name
    INTEGER chunk_size
    INTEGER overlap
    TEXT created_at
  }
  settings {
    TEXT id PK
    TEXT provider
    TEXT model
    TEXT whisperModel
    TEXT groqApiKey
    TEXT openaiApiKey
    TEXT anthropicApiKey
    TEXT ollamaApiKey
    TEXT openRouterApiKey
    TEXT ollamaEndpoint
    TEXT customOpenAIConfig
  }
  transcript_settings {
    TEXT id PK
    TEXT provider
    TEXT model
    TEXT whisperApiKey
    TEXT deepgramApiKey
    TEXT elevenLabsApiKey
    TEXT groqApiKey
    TEXT openaiApiKey
  }

  meetings ||--o{ transcripts : "meeting_id"
  meetings ||--o| summary_processes : "meeting_id"
  meetings ||--o{ transcript_chunks : "meeting_id"
```

Sources: [frontend/src-tauri/src/database/models.rs:5-130](), [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql:5-15]()

**Rust model structs by table:**

| Table | Rust struct | Notable fields |
|---|---|---|
| `meetings` | `MeetingModel` | `folder_path: Option<String>` — path to recording directory [frontend/src-tauri/src/database/models.rs:11]() |
| `transcripts` | `Transcript` | Stores raw text and recording-relative timestamps [frontend/src-tauri/src/database/models.rs:26-38]() |
| `summary_processes` | `SummaryProcess` | `status` (`PENDING`/`COMPLETED`/`FAILED`/`CANCELLED`); `result_backup` for regeneration [frontend/src-tauri/src/database/models.rs:41-55]() |
| `settings` | `Setting` | Global LLM provider config; `customOpenAIConfig` holds JSON endpoint details [frontend/src-tauri/src/database/models.rs:70-99]() |
| `transcript_settings` | `TranscriptSetting` | Provider-specific API keys for transcription services [frontend/src-tauri/src/database/models.rs:111-130]() |

---

### Migrations

All schema migrations are SQL files under `frontend/src-tauri/migrations/`. They are applied automatically at startup via `sqlx::migrate!("./migrations")` inside `DatabaseManager::new()` [frontend/src-tauri/src/database/manager.rs:35]().

| Migration file | Effect |
|---|---|
| `20250916100000_initial_schema.sql` | Creates the base tables for meetings, transcripts, and settings. |
| `20250920155811_add_openrouter_api_key.sql` | Migrates the `settings` table to include `openRouterApiKey` [frontend/src-tauri/migrations/20250920155811_add_openrouter_api_key.sql:5-15]() |

---

## Repository Pattern and Tauri Commands

All SQL queries are issued through repository structs in `frontend/src-tauri/src/database/repositories/`. These are unit structs with `async` methods that accept a `&SqlitePool`.

**Repository to Table Mapping**

```mermaid
graph LR
  subgraph "Repositories [src-tauri/src/database/repositories]"
    MR["MeetingsRepository"]
    TR["TranscriptsRepository"]
    SR["SummaryProcessesRepository"]
    SET["SettingsRepository"]
  end

  subgraph "Tables"
    MT["meetings"]
    TT["transcripts"]
    SPT["summary_processes"]
    ST["settings"]
    TST["transcript_settings"]
  end

  MR --> MT
  TR --> TT
  SR --> SPT
  SET --> ST
  SET --> TST
```

Sources: [frontend/src-tauri/src/database/repositories/setting.rs:25](), [frontend/src-tauri/src/database/repositories/mod.rs:1-6]()

### Database Commands Surface

The Tauri API in `api.rs` and `setting.rs` exposes CRUD operations to the frontend.

| Repository Method | Tauri Command (Partial) | Description |
|---|---|---|
| `SettingsRepository::get_model_config` | `api_get_model_config` | Retrieves current LLM provider and model [frontend/src-tauri/src/database/repositories/setting.rs:32-39]() |
| `SettingsRepository::save_api_key` | `api_save_api_key` | Persists provider API keys to `settings` table [frontend/src-tauri/src/database/repositories/setting.rs:70-108]() |
| `SettingsRepository::save_transcript_config` | `api_save_transcript_config` | Persists STT engine settings [frontend/src-tauri/src/database/repositories/setting.rs:153-173]() |

---

## First-Launch and Legacy Migration Flow

On first launch, Meetily detects the absence of a primary database and triggers the `LegacyDatabaseImport` wizard [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:17-126]().

**First-Launch Import Flow**

```mermaid
sequenceDiagram
  participant App as "app startup\nsetup.rs"
  participant FE as "React\nLegacyDatabaseImport"
  participant HBD as "HomebrewDatabaseDetector"
  participant Cmd as "database/commands.rs"
  participant DM as "DatabaseManager"

  App->>App: "is_first_launch()"
  App-->>FE: "emit 'first-launch-detected'"
  FE->>HBD: "mount"
  HBD->>Cmd: "check_homebrew_database(path)"
  alt "Homebrew DB found"
    HBD->>Cmd: "import_and_initialize_database(path)"
    Cmd->>DM: "import_legacy_database()"
    DM->>DM: "fs::copy .db → .sqlite\nrun migrations"
    Cmd-->>FE: "reload window"
  else "Manual Import"
    FE->>Cmd: "select_legacy_database_path()"
    FE->>Cmd: "import_and_initialize_database(dbPath)"
  end
```

Sources: [frontend/src-tauri/src/database/setup.rs:9-26](), [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:31-75](), [frontend/src/components/DatabaseImport/LegacyDatabaseImport.tsx:22-104]()

Homebrew paths checked by `HomebrewDatabaseDetector` [frontend/src/components/DatabaseImport/HomebrewDatabaseDetector.tsx:14-17]():
- `/opt/homebrew/var/meetily/meeting_minutes.db` (Apple Silicon)
- `/usr/local/var/meetily/meeting_minutes.db` (Intel Mac)

---

## Browser-Side IndexedDB and Tauri Store

*   **IndexedDB**: Used by the frontend for local transcript recovery if the application crashes during a recording.
*   **Tauri Plugin Store**: Stores lightweight preferences and authentication tokens in `store.json` [frontend/src-tauri/src/api/api.rs:208-230]().

For details, see [Database Manager and Setup](#6.1), [Database Schema and Migrations](#6.2), and [Repositories and Tauri API Commands](#6.3).

---

