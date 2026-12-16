<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 8 Data Management · fetched 2026-11-13 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/references/data/v2-migration-guide.md](docs/references/data/v2-migration-guide.md)
- [src/main/core/preboot/__tests__/v2MigrationGate.test.ts](src/main/core/preboot/__tests__/v2MigrationGate.test.ts)
- [src/main/core/preboot/v2MigrationGate.ts](src/main/core/preboot/v2MigrationGate.ts)
- [src/main/data/README.md](src/main/data/README.md)
- [src/main/data/db/DbService.ts](src/main/data/db/DbService.ts)
- [src/main/data/db/README.md](src/main/data/db/README.md)
- [src/main/data/migration/v2/README.md](src/main/data/migration/v2/README.md)
- [src/main/data/migration/v2/core/MigrationDbService.ts](src/main/data/migration/v2/core/MigrationDbService.ts)
- [src/main/data/migration/v2/core/MigrationPaths.ts](src/main/data/migration/v2/core/MigrationPaths.ts)
- [src/main/data/migration/v2/core/__tests__/MigrationDbService.test.ts](src/main/data/migration/v2/core/__tests__/MigrationDbService.test.ts)
- [src/main/data/migration/v2/core/__tests__/migrationErrors.test.ts](src/main/data/migration/v2/core/__tests__/migrationErrors.test.ts)
- [src/main/data/migration/v2/core/__tests__/versionPolicy.test.ts](src/main/data/migration/v2/core/__tests__/versionPolicy.test.ts)
- [src/main/data/migration/v2/core/migrationErrors.ts](src/main/data/migration/v2/core/migrationErrors.ts)
- [src/main/data/migration/v2/core/versionPolicy.ts](src/main/data/migration/v2/core/versionPolicy.ts)
- [src/main/data/migration/v2/index.ts](src/main/data/migration/v2/index.ts)

</details>





## Purpose and Scope

This page provides a high-level overview of data storage, persistence, caching, migrations, and file management across Cherry Studio. Cherry Studio employs a multi-tiered data strategy combining process-level memory stores, multi-tier caches, user preferences, and a SQLite database accessed via Drizzle ORM (`DbService`). 

As a parent documentation page, this section introduces the core architectural areas and links to detailed child pages for each persistence subsystem.

Sources: [src/main/data/db/DbService.ts:37-44](), [src/main/data/README.md:14-30]()

---

## Architectural Overview

Cherry Studio divides its data storage into distinct subsystems depending on lifespan, criticality, and accessibility requirements. Database access is centralized through `DbService`, while migrations use a dedicated bare database connection via `MigrationDbService` [src/main/data/db/DbService.ts:41-43](), [src/main/data/migration/v2/core/MigrationDbService.ts:37-41]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Early Boot Parameters"]
        NL2["Temporary UI Cache"]
        NL3["User Preferences"]
        NL4["Chat Topics & Messages"]
    end

    subgraph "Code Entity Space"
        CE1["BootConfigService"]:::code
        CE2["CacheService"]:::code
        CE3["PreferenceService"]:::code
        CE4["DbService"]:::code
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4

    classDef code font-family:monospace,stroke-dasharray:5 5
```
Sources: [src/main/data/db/DbService.ts:37-43](), [src/main/data/README.md:24-29]()

---

## Subsystem Overviews

### 8.1 Preference, Cache and BootConfig Stores

Cherry Studio manages non-SQLite data through three specialized infrastructure services:

- **BootConfigService**: Handles early application boot-time configuration stored in file-backed boot config. It holds essential pre-lifecycle flags and settings needed before full service initialization.

- **CacheService**: Implements a three-tier cache with in-memory, cross-window shared memory, and durable persistence layers. It optimizes UI responsiveness and data fetching by caching transient and semi-persistent data.

- **PreferenceService**: Manages user preferences with synchronization across multiple renderer windows, ensuring consistent user experience and configuration state.

All share underlying schema conventions designed for cross-window consistency and efficient synchronization.

For deep technical details, schema definitions, and usage patterns, see [Preference, Cache and BootConfig Stores](#8.1).

Sources: [src/main/data/README.md:24-28]()

---

### 8.2 V2 Data Migration System

The v2 migration system is a **one-shot upgrade path** transitioning legacy user data from v1 stores (Redux Persist, Dexie, and legacy files) to the v2 architecture which is SQLite-backed. Key components include:

- **MigrationEngine**: Orchestrates the migration sequence by registering domain-specific migrators that execute in defined order.

- **MigrationDbService**: A temporary lightweight SQLite connection set up solely for migration with WAL mode enabled and foreign keys off during migration. It ensures migration runs on a pristine schema before main app services initialize.

- **MigrationPaths**: Centralized path registry that safely resolves all filesystem locations needed during migration, critical to avoid data loss from path mismatches (particularly for users with custom userData directories).

- **Version Policy and v2MigrationGate**: Enforces a strict linear upgrade path:
  ```
  v1.old → v1.last (≥1.9.12) → v2.x → v3.0+
  ```
  blocking unsupported jumps and ensuring users do not bypass essential conversion steps.

- **Migration Window IPC**: Manages user-driven migration UI via an Electron migration window, with IPC handlers registering progress and commands.

This gate runs preboot, asynchronous to `application.bootstrap()`, blocking app startup until migration completes successfully or errors out if irrecoverable.

For detailed migration flows, domain migrators, and compatibility gates, see [V2 Data Migration System](#8.2).

Sources: [src/main/core/preboot/v2MigrationGate.ts:1-159](), [src/main/data/migration/v2/README.md:1-136](), [src/main/data/migration/v2/core/MigrationDbService.ts:25-106]()

---

### 8.3 Message and Topic Persistence

Cherry Studio's primary business data — chat topics, messages, message blocks, tags, and groups — are persistently stored in a SQLite database (`cherrystudio.sqlite`). The schema is defined via Drizzle ORM and organized under `src/main/data/db/schemas/`.

- Table definitions use snake_case pluralized names (e.g., `topic`, `message`).
- Drizzle infers row types distinctly (`XxxRow` for DB rows, `InsertXxxRow` for inserts).
- Business logic exposes clean CRUD interfaces within domain services such as `TopicService`, `MessageService`, and `AgentSessionMessageService`.
- Fractional indexing and ordering semantics guarantee consistent message display and branching workflows.
- Pin, tag, and group management provide rich metadata and organization support.

For schema designs, transaction wrappers (`withWriteTx`), and service CRUD patterns, see [Message and Topic Persistence](#8.3).

Sources: [src/main/data/db/README.md:14-18]()

---

### 8.4 Export System

Cherry Studio provides a multi-platform export framework to serialize chat history and knowledge into external document formats:

- Supported platforms include Notion, Yuque, Obsidian, Joplin, Siyuan, Markdown files, and Nutstore.
- The architecture supports extensible format adaptors and image export.
- The core `topicToMarkdown` pipeline transforms internal topic/message models into markdown suitable for external consumption.

This system enables efficient data portability and integration with external knowledge management tools.

For platform integrations and the `topicToMarkdown` pipeline, see [Export System](#8.4).

Sources: [docs/references/data/v2-migration-guide.md:10-12]()

---

### 8.5 Backup and Restore

Data durability is enhanced with integrated backup and restore capabilities supporting various storage backends:

- Backup destinations include WebDAV, Amazon S3, local disk, Nutstore cloud, and LAN transfer.
- Backup management is automated via `AutoBackupService` and manual options via LegacyBackupManager.
- Restore operations support seamless recovery with user-guided UI (`DataSettings`).
- Backup processes are tightly integrated with the database and other storage services to maintain consistent snapshots.

For restoration strategies, auto-backup configurations, and UI settings, see [Backup and Restore](#8.5).

Sources: [src/main/data/db/DbService.ts:14-16]()

---

### 8.6 File Manager (v2)

The FileManager subsystem manages user file entries with distinction between internal and external origins:

- Models include `FileEntry` and `FileRef` representing file metadata and references.
- Storage layout is organized for performance and concurrency, with optimistic concurrency control (OCC) and atomic write semantics.
- Features include a recycle bin, directory watching for external changes, orphaned file sweep, and orphan cleanup.
- Includes its own FilesPage UI for browsing and managing local files.
- Maintains compatibility with legacy v1 file storage services.

For file reference models, storage layouts, and the FilesPage UI implementation, see [File Manager (v2)](#8.6).

Sources: [src/main/data/README.md:14-30]()

---

## Data Operations and Entity Mapping

Cherry Studio maintains a clear separation and mapping between high-level natural language concepts and the underlying data entities and services managing their persistence.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_A["Migration Gate & Version Check"]
        NL_B["Schema & CRUD Execution"]
    end

    subgraph "Code Entity Space"
        CE_A["MigrationEngine"]:::code
        CE_B["MigrationDbService"]:::code
        CE_C["DbService"]:::code
    end

    subgraph "Persistence Space"
        DB_A[("cherrystudio.sqlite")]:::db
    end

    NL_A --> CE_A
    CE_A --> CE_B
    CE_B --> DB_A
    NL_B --> CE_C
    CE_C --> DB_A

    classDef code font-family:monospace,stroke-dasharray:5 5
    classDef db font-family:monospace,shape:cylinder
```

- The `MigrationEngine` drives the one-shot migration before boot, using the isolated `MigrationDbService` accessing the same SQLite file with migration-specific configurations (e.g., foreign keys off during migration).
- After migration completion, the main runtime services access the database via the full-featured `DbService`.
- Natural language concepts such as "Chat Topics & Messages" map into the instantiated database rows managed by Drizzle ORM models.

Sources: [src/main/data/db/DbService.ts:53-54](), [src/main/data/migration/v2/core/MigrationDbService.ts:25-41](), [src/main/core/preboot/v2MigrationGate.ts:1-159]()

---

This high-level overview provides a foundation to understand the data management architecture in Cherry Studio. For detailed technical and implementation specifics, please refer to the linked child pages:

- [Preference, Cache and BootConfig Stores](#8.1)
- [V2 Data Migration System](#8.2)
- [Message and Topic Persistence](#8.3)
- [Export System](#8.4)
- [Backup and Restore](#8.5)
- [File Manager (v2)](#8.6)

---

