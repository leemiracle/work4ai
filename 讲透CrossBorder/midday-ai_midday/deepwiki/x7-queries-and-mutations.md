<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Queries and Mutations · fetched 2026-11-17 -->

# Queries and Mutations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/mcp/tools/documents.ts](apps/api/src/mcp/tools/documents.ts)
- [apps/api/src/mcp/tools/inbox.ts](apps/api/src/mcp/tools/inbox.ts)
- [apps/api/src/mcp/tools/invoices.ts](apps/api/src/mcp/tools/invoices.ts)
- [apps/api/src/mcp/types.ts](apps/api/src/mcp/types.ts)
- [apps/api/src/mcp/utils.ts](apps/api/src/mcp/utils.ts)
- [apps/api/src/rest/routers/mcp.ts](apps/api/src/rest/routers/mcp.ts)
- [apps/api/src/schemas/customers.ts](apps/api/src/schemas/customers.ts)
- [apps/api/src/schemas/invoice.ts](apps/api/src/schemas/invoice.ts)
- [apps/api/src/trpc/routers/invoice.ts](apps/api/src/trpc/routers/invoice.ts)
- [apps/dashboard/src/components/category.tsx](apps/dashboard/src/components/category.tsx)
- [apps/dashboard/src/locales/en.ts](apps/dashboard/src/locales/en.ts)
- [apps/dashboard/src/locales/sv.ts](apps/dashboard/src/locales/sv.ts)
- [apps/worker/src/processors/inbox/slack-upload.ts](apps/worker/src/processors/inbox/slack-upload.ts)
- [apps/worker/src/processors/registry.ts](apps/worker/src/processors/registry.ts)
- [apps/worker/src/queues/index.ts](apps/worker/src/queues/index.ts)
- [packages/db/drizzle.config.ts](packages/db/drizzle.config.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/src/queries/inbox.ts](packages/db/src/queries/inbox.ts)
- [packages/db/src/queries/invoices.ts](packages/db/src/queries/invoices.ts)
- [packages/db/src/queries/reports.ts](packages/db/src/queries/reports.ts)
- [packages/db/src/queries/transaction-matching.ts](packages/db/src/queries/transaction-matching.ts)
- [packages/db/src/queries/transactions.ts](packages/db/src/queries/transactions.ts)
- [packages/db/src/test/calculations-e2e.test.ts](packages/db/src/test/calculations-e2e.test.ts)
- [packages/db/src/test/helpers/seed.ts](packages/db/src/test/helpers/seed.ts)
- [packages/db/src/test/reports.test.ts](packages/db/src/test/reports.test.ts)
- [packages/db/src/utils/transaction-matching.ts](packages/db/src/utils/transaction-matching.ts)
- [packages/supabase/src/mutations/index.ts](packages/supabase/src/mutations/index.ts)
- [packages/supabase/src/queries/cached-queries.ts](packages/supabase/src/queries/cached-queries.ts)
- [packages/supabase/src/queries/index.ts](packages/supabase/src/queries/index.ts)
- [packages/supabase/src/types/db.ts](packages/supabase/src/types/db.ts)

</details>



This document covers the query and mutation patterns used throughout the Midday codebase, including Supabase client queries, Drizzle ORM operations, tRPC procedures, and optimization strategies for complex financial reports. For information about the database schema and table relationships, see [Database Schema and Types](3.2.1). For details on primary-replica routing and read-after-write consistency, see [Database Architecture](3.2).

---

## Query Patterns

The codebase uses two primary database access patterns: **Supabase client queries** for authentication and simple data access, and **Drizzle ORM queries** for complex business logic involving joins, aggregations, and filtering. Both are exposed to the frontend through **tRPC procedures** that provide end-to-end type safety.

### Supabase Client Queries

Supabase client queries provide a PostgreSQL REST API layer with automatic JWT validation. These queries are used primarily for authentication-related operations and simple data retrieval where Drizzle ORM would be overly verbose.

**Common Query Functions**

The `@midday/supabase` package provides reusable query functions:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `getUserQuery` | Fetches user details and joined team data | [packages/supabase/src/queries/index.ts:3-15]() |
| `getTeamByIdQuery` | Retrieves team metadata by ID | [packages/supabase/src/queries/index.ts:17-19]() |
| `getInboxAccountByIdQuery` | Gets credentials for email inbox providers | [packages/supabase/src/queries/index.ts:21-29]() |
| `getExistingInboxAttachmentsQuery` | Checks for duplicate inbox references | [packages/supabase/src/queries/index.ts:31-39]() |

These functions return Supabase query builders that can be further chained with `.single()`, `.throwOnError()`, or `.limit()`. The queries use the `.select()` syntax with PostgreSQL relationship traversal:

```typescript
// Example from getUserQuery
.select(`
  *,
  team:team_id(*)
`)
```

**Cached Server Queries**

For server components that need session data across multiple renders, the `getSession` function uses React's `cache()` to deduplicate requests within a single server-side render:

[packages/supabase/src/queries/cached-queries.ts:7-11]()

**Sources:** [packages/supabase/src/queries/index.ts](), [packages/supabase/src/queries/cached-queries.ts]()

---

### Drizzle ORM Queries

Drizzle ORM provides type-safe query building with automatic TypeScript inference. The codebase uses Drizzle for complex queries involving multiple tables, aggregations, and business logic, particularly for transactions and inbox management.

**Transaction Queries**

The `getTransactions` function implements a complex filtering system using Drizzle's `where` conditions. It supports Full-Text Search (FTS), status-based filtering, and date ranges:

*   **FTS and ILIKE Search**: Combines PostgreSQL `to_tsquery` with `ILIKE` for robust name and description searching [packages/db/src/queries/transactions.ts:133-145]().
*   **Status Mapping**: Maps UI statuses (e.g., "blank", "in_review", "receipt_match") to complex SQL conditions involving attachments and accounting sync records [packages/db/src/queries/transactions.ts:192-236]().
*   **Export State Logic**: The `isExportedCondition` checks for both the internal transaction status and existence of a successful record in the `accountingSyncRecords` table [packages/db/src/queries/transactions.ts:157-165]().

**Inbox Queries**

The `getInbox` query handles document management with specialized filters:
*   **Blocklist Filtering**: Excludes documents from blocked domains or emails using a dynamic `NOT IN` condition generated from `inboxBlocklist` entries [packages/db/src/queries/inbox.ts:59-97]().
*   **Grouping**: Only shows primary items by filtering for `groupedInboxId IS NULL` [packages/db/src/queries/inbox.ts:55]().
*   **Sorting**: Supports alphabetical, document date, and creation date sorting with specialized SQL handling for NULL dates [packages/db/src/queries/inbox.ts:185-209]().

**Invoice Queries**

The `getInvoices` function retrieves invoice data while excluding heavy JSONB blobs (like `paymentDetails` or `customerDetails`) to optimize list views [packages/db/src/queries/invoices.ts:183-186](). It supports filtering by recurring series, status, and customer [packages/db/src/queries/invoices.ts:124-164]().

**Sources:** [packages/db/src/queries/transactions.ts](), [packages/db/src/queries/inbox.ts](), [packages/db/src/queries/invoices.ts]()

---

### Financial Reports Query Optimization

The financial reports system demonstrates advanced query optimization patterns including parallel execution, in-memory caching, and strategic index usage.

#### Three-Layer Parallel Execution

Financial report queries like `getProfit` use a parallel strategy to minimize total query time:

1.  **Layer 1: Independent Parallel Queries**: Fetches target currency, net revenue, and COGS slugs simultaneously [packages/db/src/queries/reports.ts:213-226]().
2.  **Layer 2: Dependent Parallel Queries**: Uses results from Layer 1 to build expense and profit conditions.
3.  **Layer 3: Result Assembly**: Assembly of final data structures in memory, calculating percentage changes [packages/db/src/queries/reports.ts:55-58]().

#### In-Memory TTL Caching

Frequently accessed reference data is cached in-memory with a 5-minute TTL (`CACHE_TTL`) to reduce database round-trips:

*   **Team Currency Cache**: Stores base currency for teams [packages/db/src/queries/reports.ts:61-65]().
*   **COGS Slugs Cache**: Stores category slugs for "Cost of Goods Sold" derived from `transactionCategories` [packages/db/src/queries/reports.ts:67-70]().

#### Query Deduplication

The `dedupeByDb` utility prevents duplicate queries within the same request. This is critical when multiple dashboard widgets request the same financial data simultaneously [packages/db/src/queries/reports.ts:185-189]().

**Sources:** [packages/db/src/queries/reports.ts]()

---

## Query Execution Architecture

This diagram bridges the Natural Language concepts to the specific Code Entities used in the Midday query pipeline.

Title: Data Flow from UI to Database
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["User views Transactions"]
        ReportRequest["User views Profit Chart"]
    end

    subgraph "CodeEntitySpace"
        UIComponent["DataTable (React)"]
        Hook["useTransactions (Hook)"]
        TRPC["trpc.transactions.get (Procedure)"]
        DrizzleQuery["getTransactions (Drizzle)"]
        SupabaseQuery["getUserQuery (Supabase)"]
        
        ReportLogic["getProfit (Drizzle + Dedupe)"]
        Cache["teamCurrencyCache (Map)"]
        Conversion["resolvedAmount (SQL CASE)"]
    end

    subgraph "StorageSpace"
        PG["PostgreSQL (DB)"]
    end

    UserAction --> UIComponent
    UIComponent --> Hook
    Hook --> TRPC
    TRPC --> DrizzleQuery
    TRPC --> SupabaseQuery
    
    ReportRequest --> ReportLogic
    ReportLogic --> Cache
    ReportLogic --> Conversion
    ReportLogic --> PG
    
    DrizzleQuery --> PG
    SupabaseQuery --> PG
```

**Sources:** [packages/db/src/queries/transactions.ts](), [packages/db/src/queries/reports.ts](), [packages/supabase/src/queries/index.ts]()

---

## Mutation Patterns

Mutations modify database state and trigger cache invalidation to ensure UI consistency. The codebase uses **tRPC mutations** for type-safe client-server communication.

### Basic Mutation Operations

**Supabase Client Mutations**

Simple mutations use the Supabase client directly, often defined in the `@midday/supabase` package:

*   **Update Bank Connection**: Updates expiration dates and reference IDs for GoCardLess connections [packages/supabase/src/mutations/index.ts:11-26]().
*   **Update Team Plan**: Updates subscription status and plan types [packages/supabase/src/mutations/index.ts:36-48]().
*   **Delete Bank Connection**: Removes connections and returns reference data for cleanup [packages/supabase/src/mutations/index.ts:54-64]().

**Drizzle ORM Mutations**

Drizzle mutations provide type-safe insert/update/delete operations. For example, the `createActivity` function (used in transactions) inserts new activity logs [packages/db/src/queries/transactions.ts:47]().

### AI-Assisted Transaction Matching

The system includes complex mutations for transaction matching suggestions:
*   **Calibration**: The `getTeamCalibration` function analyzes historical match feedback (confirmed vs declined) to optimize confidence thresholds [packages/db/src/queries/transaction-matching.ts:197-248]().
*   **Threshold Optimization**: Uses an F1-score optimization algorithm to adjust thresholds based on team-specific performance data [packages/db/src/queries/transaction-matching.ts:139-195]().

Title: Mutation and Cache Invalidation Lifecycle
```mermaid
sequenceDiagram
    participant UI as "TeamSettings / UserMenu"
    participant TRPC as "tRPC Mutation"
    participant DB as "PostgreSQL (Primary)"
    participant QC as "QueryClient (React Query)"

    UI->>TRPC: Trigger updateTeamPlan
    TRPC->>DB: UPDATE teams SET plan = 'pro'
    DB-->>TRPC: Success (Row Data)
    TRPC-->>UI: Mutation Response
    UI->>QC: invalidateQueries(['teams'])
    QC->>TRPC: Refetch getTeamById
    TRPC->>DB: SELECT * FROM teams
    DB-->>QC: Updated Data
    QC-->>UI: Re-render with new state
```

**Sources:** [packages/supabase/src/mutations/index.ts](), [packages/db/src/queries/transaction-matching.ts]()

---

## Query Optimization Summary

| Optimization | Implementation | Impact |
|--------------|----------------|--------|
| **Resolved Amount** | SQL `CASE` expression for currency conversion using `exchangeRates` table | Accurate multi-currency reporting without application-level loops [packages/db/src/queries/reports.ts:154-166]() |
| **Deduplication** | `dedupeByDb` wrapper with unique key generation | Prevents redundant DB calls for identical financial parameters [packages/db/src/queries/reports.ts:185]() |
| **Pagination** | Cursor-based with `limit` and `offset` | Efficient loading of large transaction/inbox lists [packages/db/src/queries/inbox.ts:211-222]() |
| **FTS Vector** | `to_tsquery` on `ftsVector` and `fts` columns | High-performance text search across large datasets [packages/db/src/queries/transactions.ts:139](), [packages/db/src/queries/inbox.ts:130]() |

**Sources:** [packages/db/src/queries/reports.ts](), [packages/db/src/queries/transactions.ts](), [packages/db/src/queries/inbox.ts]()

---

