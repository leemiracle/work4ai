<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 9 Database · fetched 2026-11-12 -->

# Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/ui.go
- migrate/migrate.go
- migrate/sql/20180103142001_initial_schema.sql
- migrate/sql/20180805174141-tournaments.sql
- migrate/sql/20201005180855-console.sql
- migrate/sql/20210416090601-purchase.sql
- server/db.go
- server/logger.go

</details>



This page documents Nakama's database system, focusing on the schema, migration system, and the data persistence layer. It explains how Nakama connects to PostgreSQL and CockroachDB, manages schema versions, and handles transactions. For details on the storage API, see page 6 ("Storage and Data").

## Supported Database Engines

Nakama supports two primary database engines:

| Engine        | Recommended Use                |
|---------------|-------------------------------|
| PostgreSQL    | Default, single-node or cluster|
| CockroachDB   | Distributed, multi-region      |

Both engines are accessed through a unified interface. Nakama auto-detects the engine type and adapts transaction handling accordingly.

**System-to-Code Mapping Diagram: Database Layer and Engine Detection**

```mermaid
flowchart TD
    subgraph "NakamaServer"
        [NakamaCore]
        [DBLayer]
    end
    subgraph "DatabaseEngines"
        [PostgreSQL]
        [CockroachDB]
    end
    [NakamaCore] --> [DBLayer]
    [DBLayer] -->|"Auto-detects engine"| [PostgreSQL]
    [DBLayer] -->|"Auto-detects engine"| [CockroachDB]
    [DBLayer] -->|"Uses"| DbConnect["server/db.go:DbConnect()"]
    [DBLayer] -->|"Uses"| MigrationSystem["migrate/migrate.go"]
```
Sources: [server/db.go:42-146](), [migrate/migrate.go:53-102]()

## Database Connection and Configuration

Nakama manages database connections using the `DbConnect` function in `server/db.go`. The process includes parsing the connection URL, resolving the database address via DNS, and establishing connection pools.

**Key Configuration Parameters:**

| Parameter            | Description                          | File Reference |
|----------------------|--------------------------------------|----------------|
| `MaxOpenConns`       | Max open connections                 | [server/db.go:132]() |
| `MaxIdleConns`       | Max idle connections                 | [server/db.go:133]() |
| `ConnMaxLifetimeMs`  | Max connection lifetime (ms)         | [server/db.go:131]() |
| `DnsScanIntervalSec` | DNS scan interval (seconds)          | [server/db.go:149]() |

**Engine Detection and Adaptation**

Nakama determines the database engine by querying `SELECT version()`. If the version string starts with "CockroachDB", the system sets `isCockroach = true`.

**Code-Entity Sequence Diagram: Engine Detection**

```mermaid
sequenceDiagram
    participant "server/db.go:DbConnect()" as DbConnect
    participant "Database"
    DbConnect->>Database: Connect
    DbConnect->>Database: Query ["SELECT version()"]
    Database-->>DbConnect: Return version string
    alt version starts with "CockroachDB"
        DbConnect->>DbConnect: set isCockroach = true
    else PostgreSQL
        DbConnect->>DbConnect: set isCockroach = false
    end
```
Sources: [server/db.go:135-146]()

## Database Schema

Nakama's schema is defined by SQL migration files. The initial schema establishes the foundation for users, storage, and social graphs.

**Main Tables and Their Purposes**

| Table               | Purpose                                 |
|---------------------|-----------------------------------------|
| `users`             | User account information                |
| `user_device`       | Device identifiers and push tokens      |
| `user_edge`         | User social relationships (friends)     |
| `storage`           | Key-value storage for user/game data    |
| `leaderboard`       | Leaderboard and tournament definitions  |
| `leaderboard_record`| Individual scores and rankings          |
| `message`           | Chat and stream message history         |
| `purchase`          | Validated in-app purchase records       |
| `console_user`      | Administrative console credentials      |

For a complete breakdown of tables and relationships, see [Schema](#9.1).

**Schema-to-Code Mapping Diagram: Table Definitions**

```mermaid
flowchart TD
    subgraph "migrate/sql/*.sql"
        Initial["20180103142001_initial_schema.sql"]
        Tournaments["20180805174141-tournaments.sql"]
        Console["20201005180855-console.sql"]
        Purchase["20210416090601-purchase.sql"]
    end
    Initial -->|"Defines"| T1["users"]
    Initial -->|"Defines"| T2["storage"]
    Initial -->|"Defines"| T3["leaderboard"]
    Tournaments -->|"Alters"| T3
    Console -->|"Defines"| T4["console_user"]
    Purchase -->|"Defines"| T5["purchase"]
```
Sources: [migrate/sql/20180103142001_initial_schema.sql:18-158](), [migrate/sql/20180805174141-tournaments.sql:18-31](), [migrate/sql/20201005180855-console.sql:18-45](), [migrate/sql/20210416090601-purchase.sql:20-33]()

## Migrations

Nakama uses an embedded migration system to manage schema evolution. Migrations are stored as SQL files in `migrate/sql/` and are tracked via the `migration_info` table.

**Migration Commands**

| Command   | Description                                 | Function Mapping |
|-----------|---------------------------------------------|------------------|
| `up`      | Apply all pending migrations                | `ms.up()`        |
| `down`    | Revert migrations                           | `ms.down()`      |
| `redo`    | Rollback and reapply latest migration       | `ms.redo()`      |
| `status`  | Show applied and pending migrations         | `ms.status()`    |

On startup, the server calls `Check()` to verify that the database schema matches the expected version for the current binary.

For details on the migration system and creating new migrations, see [Migrations](#9.2).

Sources: [migrate/migrate.go:31-32](), [migrate/migrate.go:53-80](), [migrate/migrate.go:104-152]()

---

