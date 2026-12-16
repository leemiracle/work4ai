<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 4 Database Layer · fetched 2026-11-16 -->

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog/unreleased/kong/fix-error-flattening-json.yml](changelog/unreleased/kong/fix-error-flattening-json.yml)
- [changelog/unreleased/kong/fix-nil-reference-schema-checker.yml](changelog/unreleased/kong/fix-nil-reference-schema-checker.yml)
- [kong/cmd/health.lua](kong/cmd/health.lua)
- [kong/cmd/init.lua](kong/cmd/init.lua)
- [kong/cmd/migrations.lua](kong/cmd/migrations.lua)
- [kong/cmd/quit.lua](kong/cmd/quit.lua)
- [kong/cmd/reload.lua](kong/cmd/reload.lua)
- [kong/cmd/restart.lua](kong/cmd/restart.lua)
- [kong/cmd/start.lua](kong/cmd/start.lua)
- [kong/cmd/stop.lua](kong/cmd/stop.lua)
- [kong/cmd/utils/migrations.lua](kong/cmd/utils/migrations.lua)
- [kong/cmd/utils/nginx_signals.lua](kong/cmd/utils/nginx_signals.lua)
- [kong/db/dao/init.lua](kong/db/dao/init.lua)
- [kong/db/errors.lua](kong/db/errors.lua)
- [kong/db/init.lua](kong/db/init.lua)
- [kong/db/schema/init.lua](kong/db/schema/init.lua)
- [kong/db/schema/metaschema.lua](kong/db/schema/metaschema.lua)
- [kong/db/strategies/connector.lua](kong/db/strategies/connector.lua)
- [kong/db/strategies/postgres/connector.lua](kong/db/strategies/postgres/connector.lua)
- [kong/db/strategies/postgres/init.lua](kong/db/strategies/postgres/init.lua)
- [kong/tools/cjson.lua](kong/tools/cjson.lua)
- [spec/01-unit/01-db/01-schema/01-schema_spec.lua](spec/01-unit/01-db/01-schema/01-schema_spec.lua)
- [spec/01-unit/01-db/01-schema/02-metaschema_spec.lua](spec/01-unit/01-db/01-schema/02-metaschema_spec.lua)
- [spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua](spec/01-unit/01-db/01-schema/11-declarative_config/05-error-flattening_spec.lua)
- [spec/01-unit/01-db/02-db-errors_spec.lua](spec/01-unit/01-db/02-db-errors_spec.lua)
- [spec/01-unit/01-db/04-dao_spec.lua](spec/01-unit/01-db/04-dao_spec.lua)
- [spec/02-integration/02-cmd/02-start_stop_spec.lua](spec/02-integration/02-cmd/02-start_stop_spec.lua)
- [spec/02-integration/02-cmd/10-migrations_spec.lua](spec/02-integration/02-cmd/10-migrations_spec.lua)
- [spec/02-integration/03-db/01-db_spec.lua](spec/02-integration/03-db/01-db_spec.lua)
- [spec/02-integration/03-db/11-postgres-ro_spec.lua](spec/02-integration/03-db/11-postgres-ro_spec.lua)

</details>



This document covers Kong's data persistence layer, including schema management, database abstraction, and data access patterns. The Database Layer provides a unified interface for managing Kong's configuration entities across different storage backends, with support for both traditional database deployments and database-less declarative configurations.

For information about database-less (declarative) configuration specifically, see [Declarative Configuration (DB-less Mode)](#4.3). For details about schema migration procedures, see [Migrations System](#4.4).

## Architecture Overview

Kong's Database Layer implements a multi-tier architecture that abstracts database operations behind a consistent API while supporting multiple storage strategies.

Title: Database Layer Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        AdminAPI["Admin API"]
        CoreLogic["Kong Core Logic"]
    end
    
    subgraph "Database Layer"
        DBInterface["DB Interface<br/>(kong.db)"]
        DAOLayer["DAO Layer<br/>(kong.db.dao)"]
        SchemaSystem["Schema System<br/>(kong.db.schema)"]
        ErrorHandling["Error Handling<br/>(kong.db.errors)"]
    end
    
    subgraph "Strategy Layer"
        PostgresStrategy["PostgreSQL Strategy<br/>(kong.db.strategies.postgres)"]
        OffStrategy["Declarative Strategy<br/>(database=off)"]
    end
    
    subgraph "Connector Layer"
        PostgresConnector["PostgreSQL Connector<br/>(postgres/connector.lua)"]
        LMDB["LMDB Cache<br/>(declarative mode)"]
    end
    
    subgraph "Storage Layer"
        PostgresDB[("PostgreSQL Database")]
        ConfigFiles["YAML/JSON Config Files"]
    end
    
    AdminAPI --> DBInterface
    CoreLogic --> DBInterface
    DBInterface --> DAOLayer
    DBInterface --> SchemaSystem
    DAOLayer --> PostgresStrategy
    DAOLayer --> OffStrategy
    PostgresStrategy --> PostgresConnector
    OffStrategy --> LMDB
    PostgresConnector --> PostgresDB
    LMDB --> ConfigFiles
    
    SchemaSystem --> ErrorHandling
    DAOLayer --> ErrorHandling
```

Sources: [kong/db/init.lua:30-124](), [kong/db/dao/init.lua:33-47](), [kong/db/init.lua:96-124]()

## Core Components

### DB Interface

The `DB` class (defined in `kong/db/init.lua`) is the central hub. It initializes the schema definitions for core entities, loads the appropriate database strategy, and instantiates the Data Access Objects (DAOs).

Title: DB Class and Lifecycle Entities
```mermaid
graph LR
    subgraph "DB Class Structure"
        DB["DB<br/>(kong.db.init)"]
        Strategies["strategies"]
        Connector["connector"]
        DAOs["daos"]
        Errors["errors"]
    end
    
    subgraph "Key Methods"
        InitConnector["init_connector()"]
        InitWorker["init_worker()"]
        Connect["connect()"]
        Reset["reset()"]
        Truncate["truncate()"]
    end
    
    DB --> Strategies
    DB --> Connector
    DB --> DAOs
    DB --> Errors
    
    DB --> InitConnector
    DB --> InitWorker
    DB --> Connect
    DB --> Reset
    DB --> Truncate
```

**Key Responsibilities:**
- **DAO Initialization**: Iterates through `CORE_ENTITIES` to load schemas and create DAO instances [kong/db/init.lua:58-86]().
- **Connection Lifecycle**: Manages `connect()`, `setkeepalive()`, and `close()` by delegating to the strategy connector [kong/db/init.lua:179-206]().
- **Version Compatibility**: Checks if the database version meets the minimum requirements defined in `constants` [kong/db/init.lua:251-271]().
- **Worker Initialization**: Sets up background tasks (like TTL cleanup) in `init_worker()` [kong/db/init.lua:165-176]().

Sources: [kong/db/init.lua:30-124](), [kong/db/init.lua:137-162](), [kong/db/init.lua:209-241]()

### Schema System

The schema system handles the definition and validation of Kong entities. It uses a `metaschema` to validate the entity definitions themselves before they are used to validate data.

**Core Schema Types:**

| Type | Description | Example Usage |
|------|-------------|---------------|
| `string` | Text fields with validation | Route names, hostnames |
| `number`/`integer` | Numeric values with range checks | Timeouts, port numbers |
| `array`/`set` | Collections of elements | Tags, allowed methods |
| `map` | Key-value dictionaries | Headers, configuration |
| `record` | Nested object structures | Plugin configurations |
| `foreign` | References to other entities | Service references in routes |

**Validation Rules:**
The `Schema` class provides a suite of validators including `between`, `eq`, `match`, `one_of`, and `len_min` [kong/db/schema/init.lua:64-117](). It also supports `entity_checks` for cross-field validation like `at_least_one_of` or `mutually_exclusive` [kong/db/schema/metaschema.lua:164-172]().

Sources: [kong/db/schema/init.lua:144-156](), [kong/db/schema/metaschema.lua:47-69](), [kong/db/schema/metaschema.lua:177-213]()

### DAO Layer

The `DAO` (Data Access Object) provides the interface for CRUD operations. It wraps the database strategy and ensures all data passing through it is validated against the entity's `Schema`.

**DAO Features:**
- **Validation**: Automatically validates entities during `insert` and `update` operations [kong/db/dao/init.lua:79-136]().
- **Pagination**: Supports paginated results via `page()` and `each()` iterators [kong/db/dao/init.lua:148-170]().
- **Workspaces**: Handles workspace-scoping for entities [kong/db/dao/init.lua:176-189]().
- **TTL**: Manages Time-To-Live for entities that support it [kong/db/dao/init.lua:196-205]().

Sources: [kong/db/dao/init.lua:34-47](), [kong/db/dao/init.lua:148-170](), [kong/db/dao/init.lua:172-205]()

## Database Strategies

Kong supports different storage backends (strategies). The strategy implementation is responsible for translating DAO commands into database-specific queries (e.g., SQL for PostgreSQL).

### PostgreSQL Strategy

The PostgreSQL strategy uses the `pgmoon` library for communication. It handles SQL generation, connection pooling, and specific Postgres data types like arrays and JSONB.

Title: PostgreSQL Strategy Components
```mermaid
graph TB
    subgraph "PostgreSQL Implementation"
        PgStrategy["PostgreSQL Strategy<br/>(kong/db/strategies/postgres/init.lua)"]
        PgConnector["PostgreSQL Connector<br/>(kong/db/strategies/postgres/connector.lua)"]
    end

    subgraph "Core Logic"
        Compile["compile()<br/>(Query Interpolation)"]
        Expand["expand()<br/>(Row to Entity)"]
        Collapse["collapse()<br/>(Entity to Row)"]
        Escape["escape_literal()"]
    end

    PgStrategy --> Compile
    PgStrategy --> Expand
    PgStrategy --> Collapse
    PgConnector --> PgStrategy
    PgStrategy --> Escape
```

**PostgreSQL Connector Features:**
- **Connection Logic**: Handles `luasocket` vs `nginx` socket types based on the execution phase [kong/db/strategies/postgres/connector.lua:190-211]().
- **Schema Management**: Manages search paths and schema resets [kong/db/strategies/postgres/connector.lua:150-184]().
- **TTL Cleanup**: Implements the logic to find and clean up expired rows [kong/db/strategies/postgres/connector.lua:83-147]().

Sources: [kong/db/strategies/postgres/init.lua:54-63](), [kong/db/strategies/postgres/init.lua:165-226](), [kong/db/strategies/postgres/connector.lua:190-234]()

## Command Line Integration

The database layer is heavily utilized by the Kong CLI for lifecycle management and migrations.

- **`kong start`**: Initializes the database connector and checks migration state before starting Nginx [kong/cmd/start.lua:67-82]().
- **`kong migrations`**: Provides commands like `bootstrap`, `up`, `finish`, and `reset` to manage the database schema [kong/cmd/migrations.lua:177-214]().

Sources: [kong/cmd/start.lua:67-82](), [kong/cmd/migrations.lua:11-52](), [kong/cmd/migrations.lua:177-214]()

---

