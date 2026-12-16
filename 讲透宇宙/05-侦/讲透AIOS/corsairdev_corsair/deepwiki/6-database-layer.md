<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 6 Database Layer · fetched 2026-11-16 -->

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)

</details>



The Corsair database layer provides a unified abstraction over multiple relational database backends, ensuring that integration metadata, credentials, and plugin-specific entities are stored securely and consistently [packages/corsair/db/kysely/database.ts:37-51](). It utilizes **Kysely** as its internal query builder and ORM engine, offering a type-safe interface for both internal framework operations and developer-facing entity management.

### System Overview

The database layer bridges the gap between raw database drivers (PostgreSQL, SQLite) and the high-level Corsair client. It is responsible for schema validation via Zod, envelope encryption of sensitive fields, and providing a consistent CRUD interface through the `CorsairOrm` [packages/corsair/db/orm.ts:209-214]().

#### Code-to-Entity Mapping

The following diagram illustrates how high-level database concepts in Corsair map to specific code entities and files.

**Database Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Connection"]
        B["Table Definitions"]
        C["Query Builder"]
        D["Entity CRUD"]
    end

    subgraph "Code Entity Space"
        A1["createCorsairDatabase"]
        B1["TABLE_SCHEMAS"]
        C1["Kysely_CorsairKyselyDatabase"]
        D1["CorsairTableClient_T"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [packages/corsair/db/kysely/database.ts:66-70](), [packages/corsair/db/orm.ts:41-46](), [packages/corsair/db/orm.ts:103-117]()

---

### Core Database Schema

Corsair operates on core tables that manage the lifecycle of integrations, accounts, entities, events, and permissions [packages/corsair/db/index.ts:7-135](). Every table is validated using Zod schemas to ensure data integrity across different database backends.

For a deep dive into table definitions, the `entity_id`/`version` pattern, account scoping, and event logging via `logEvent` or `logEventFromContext`, see [Core Database Schema](#6.1).

Sources: [packages/corsair/db/index.ts:7-135](), [packages/corsair/plugins/utils/events.ts:26-98]()

---

### Kysely-based ORM & Adapters

Corsair abstracts raw SQL through a custom ORM built on top of Kysely [packages/corsair/db/orm.ts:209-214](). This ORM provides a `CorsairTableClient<T>` interface for standard CRUD operations alongside specialized clients for complex entity logic [packages/corsair/db/orm.ts:103-184]().

**ORM Architecture**
```mermaid
graph LR
    subgraph "Client Layer"
        CC["createCorsair"]
    end

    subgraph "ORM Layer"
        ORM["CorsairOrm"]
        IC["corsair_integrations"]
        AC["corsair_accounts"]
        EC["corsair_entities"]
    end

    subgraph "Driver Layer"
        KY["Kysely"]
        PG["PostgresDialect"]
        SL["SqliteDialect"]
    end

    CC --> ORM
    ORM --> IC & AC & EC
    IC & AC & EC --> KY
    KY --> PG & SL
```

The database adapter layer supports PostgreSQL (via `pg` or `postgres-js`), SQLite (via `better-sqlite3` or Bun), and direct Kysely pass-through [packages/corsair/db/kysely/database.ts:66-70](). 

For details on configuring backends, date coercion via `SqliteDatePlugin`, schema verification via `setupCorsair`, DEK provisioning, and `backfill.yaml` processing, see [Database Adapters & Setup/Backfill](#6.2).

Sources: [packages/corsair/db/kysely/database.ts:66-70](), [packages/corsair/db/kysely/sqlite-date-plugin.ts:1-13](), [packages/corsair/db/orm.ts:209-214]()

---

