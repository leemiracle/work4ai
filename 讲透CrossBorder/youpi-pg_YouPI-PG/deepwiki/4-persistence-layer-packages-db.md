<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 4 Persistence Layer (packages/db) · fetched 2026-11-17 -->

# Persistence Layer (packages/db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/database.js](packages/db/src/database.js)

</details>



## Purpose and Scope

The `packages/db` package provides the self-contained SQLite persistence layer for YOUPI PG V2. Built on top of native Node.js `node:sqlite` (`DatabaseSync`), it delivers embedded, zero-dependency, high-performance ACID storage with full transactional guarantees [packages/db/src/database.js:27-30](). 

This page provides a high-level overview of the database initialization, connection handling, concurrency primitives, and architecture. For granular details regarding schema definitions, repository APIs, and migration runbooks, consult the child pages linked below:
- **Schema and Invariants**: For details, see [Schema and Invariants (#4.1)]().
- **Repositories**: For details, see [Repositories (#4.2)]().
- **Migrations and Seeding**: For details, see [Migrations and Seeding (#4.3)]().

---

## Database Client and Connection Architecture

The core of the persistence layer is the `Database` class defined in `packages/db/src/database.js` [packages/db/src/database.js:31](). It manages connection paths, enforces strict file permissions on disk (`0o600` for files, `0o700` for directories) to protect sensitive PII and webhook secrets [packages/db/src/database.js:56-60](), and configures SQLite pragmas optimized for concurrent web traffic.

Upon instantiation, the client enforces:
- `PRAGMA foreign_keys = ON;` to maintain referential integrity [packages/db/src/database.js:64]().
- `PRAGMA busy_timeout = 5000;` to handle lock contention gracefully [packages/db/src/database.js:65]().
- `PRAGMA journal_mode = WAL;` (Write-Ahead Logging) to allow concurrent reads alongside writes [packages/db/src/database.js:66-68]().

```mermaid
graph TD
  subgraph "Persistence Layer Architecture"
    App["Application Services"] -->|invokes| DBClass["Database (packages/db/src/database.js)"]
    DBClass -->|instantiates| SyncEngine["DatabaseSync (node:sqlite)"]
    DBClass -->|triggers on boot| Migrator["runMigrations (packages/db/src/migrate.js)"]
    Migrator -->|reads DDL| Schema["sqlite-schema.sql"]
    SyncEngine -->|reads/writes| SqliteFile["youpi_pg.sqlite (WAL Mode)"]
  end
```
*Sources: [packages/db/src/database.js:1-181]()*, *[packages/db/src/database.js:31-74]()*

### Transaction Management and Concurrency Control

To prevent race conditions during single-slot FIFO queue acquisition, the `Database` class implements an `IMMEDIATE` transaction wrapper [packages/db/src/database.js:141-158](). Unlike deferred transactions which start as read-only and upgrade on first write, `BEGIN IMMEDIATE` acquires the database write lock upfront [packages/db/src/database.js:141-145]().

```mermaid
sequenceDiagram
  participant App as "Caller"
  participant DB as "Database (packages/db/src/database.js)"
  participant SQLite as "DatabaseSync (node:sqlite)"

  App->>DB: transaction(callback)
  DB->>SQLite: exec('BEGIN IMMEDIATE;')
  Note over DB,SQLite: Takes immediate write lock to block concurrent slot grabbers
  SQLite-->>DB: Lock Acquired
  DB->>App: execute callback()
  App-->>DB: Result / Error
  alt Success
    DB->>SQLite: exec('COMMIT;')
  else Exception
    DB->>SQLite: exec('ROLLBACK;')
  end
```
*Sources: [packages/db/src/database.js:141-158]()*

---

## Child Page Overviews

### Schema and Invariants
The underlying database layout is specified in `sqlite-schema.sql`. It defines tables for merchants, receiving accounts, payment sessions, customers, sessions, and device bindings. Key architectural invariants include the minor-unit money model (storing amounts in paise as integers to avoid floating-point drift), slot exclusivity indexes enforcing single active orders per VPA, queue positions, and WAL configurations.
- For details, see [Schema and Invariants (#4.1)]().

### Repositories
Data access is encapsulated behind dedicated repository classes that abstract raw SQL queries into clean domain APIs. These include `CustomerRepository`, `PaymentSessionRepository`, `MerchantRepository`, `ReceivingAccountRepository`, `CustomerSessionRepository`, and `DeviceRepository`.
- For details, see [Repositories (#4.2)]().

### Migrations and Seeding
Schema evolution is handled by `runMigrations`, which performs idempotent schema applications, column backfills, default merchant/VPA/demo customer seeding, and webhook secret rotations during boot or deployment upgrades.
- For details, see [Migrations and Seeding (#4.3)]().

---

