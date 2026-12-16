<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 9 Database & Persistence · fetched 2026-11-19 -->

# Database & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [hooks/use-local-storage.tsx](hooks/use-local-storage.tsx)
- [lib/db/index.ts](lib/db/index.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



The Scira persistence layer is built on a robust PostgreSQL foundation, utilizing **Drizzle ORM** for type-safe schema definitions and query building. The system is designed for high availability and performance, featuring a primary-replica architecture and sophisticated caching mechanisms to handle concurrent AI interactions and usage tracking.

## Architecture Overview

Scira employs a distributed database strategy to ensure low latency and high reliability. The application connects to a primary database for write operations and multiple read replicas for scaling read-heavy workloads like chat history retrieval.

### Data Flow & Connectivity

The connection logic is centralized in `lib/db/index.ts`, where the `maindb` (primary) and `db` (with replicas) instances are initialized.

Title: Database Connection Architecture
```mermaid
graph TD
    subgraph "Application Layer"
        [Server_Actions] --> [Queries_ts]
        [API_Routes] --> [Queries_ts]
    end

    subgraph "ORM Layer (Drizzle)"
        [Queries_ts] --> [db_withReplicas]
        [Queries_ts] --> [maindb_primary]
    end

    subgraph "Persistence Layer (PostgreSQL)"
        [maindb_primary] -- "Writes" --> [Primary_DB]
        [db_withReplicas] -- "Reads" --> [Replica_1]
        [db_withReplicas] -- "Reads" --> [Replica_2]
        [Primary_DB] -- "Replication" --> [Replica_1]
        [Primary_DB] -- "Replication" --> [Replica_2]
    end
```
Sources: [lib/db/index.ts:1-21](), [lib/db/queries.ts:25-25]()

## Core Components

### 1. Drizzle ORM & Schema
The schema is defined using TypeScript, providing end-to-end type safety from the database to the frontend. It includes tables for user management (integrated with Better Auth), chat history, message parts (stored as JSONB for flexibility), and detailed usage tracking for various AI models and search modes.

For a complete breakdown of tables and column types, see [Database Schema](#9.1).

### 2. Query Patterns & Performance
Scira utilizes advanced SQL patterns including:
- **Common Table Expressions (CTEs):** Used in `lib/db/queries.ts` for atomic operations like deleting a chat along with its associated messages and streams [lib/db/queries.ts:119-138]().
- **Upserts:** `onConflictDoUpdate` is used extensively for tracking usage counts (e.g., `extremeSearchUsage`) to ensure atomic increments [lib/db/schema.ts:211-211]().
- **Indexing:** The schema includes specialized indexes for performance, such as composite indexes on `userId` and `updatedAt` for fast history pagination [lib/db/schema.ts:110-114]().

For details on query implementation and migration history, see [Database Queries & Migrations](#9.2).

### 3. Caching Layer
To reduce database load, Scira implements a multi-tier caching strategy:
- **Request-level Cache:** React's `cache` function is used in `lib/db/queries.ts` to memoize user lookups within a single server request lifecycle [lib/db/queries.ts:74-90]().
- **Performance Cache:** A dedicated `performance-cache.ts` handles longer-lived data like subscription statuses and usage counts to prevent redundant DB hits during high-frequency API calls [lib/db/queries.ts:26-26]().
- **Local Storage:** On the client side, `useLocalStorage` is used for non-sensitive UI preferences and temporary state synchronization across tabs [hooks/use-local-storage.tsx:21-86]().

## System Entity Mapping

This diagram bridges the gap between the natural language concepts used in the UI and the underlying code entities in the database schema.

Title: Entity Mapping: UI Concepts to Code Symbols
```mermaid
graph LR
    subgraph "Natural Language (UI)"
        A["User Profile"]
        B["Chat History"]
        C["AI Message"]
        D["Pro Subscription"]
        E["Research Usage"]
    end

    subgraph "Code Entity (Schema)"
        A --> [user_table]
        B --> [chat_table]
        C --> [message_table]
        D --> [dodosubscription_table]
        D --> [polarSubscription_table]
        E --> [extreme_search_usage_table]
        E --> [agent_mode_usage_events_table]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [lib/db/schema.ts:20-206](), [lib/db/queries.ts:4-23]()

## Child Pages
- [Database Schema](#9.1) — Detailed documentation of all Drizzle tables, including `chat`, `message`, `userMcpServer`, and usage tracking tables.
- [Database Queries & Migrations](#9.2) — Technical deep-dive into query optimization, transaction management, and the migration workflow.

Sources: [lib/db/index.ts:1-21](), [lib/db/schema.ts:1-211](), [lib/db/queries.ts:1-223](), [hooks/use-local-storage.tsx:1-86]()

---

