<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 3 Core Systems · fetched 2026-11-17 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/replicas.ts](packages/db/src/replicas.ts)
- [packages/email/package.json](packages/email/package.json)
- [packages/events/package.json](packages/events/package.json)
- [packages/job-client/src/queues.ts](packages/job-client/src/queues.ts)
- [packages/jobs/package.json](packages/jobs/package.json)
- [packages/location/package.json](packages/location/package.json)
- [packages/supabase/package.json](packages/supabase/package.json)
- [packages/supabase/src/client/client.ts](packages/supabase/src/client/client.ts)
- [packages/supabase/src/client/middleware.ts](packages/supabase/src/client/middleware.ts)
- [packages/supabase/src/client/server.ts](packages/supabase/src/client/server.ts)
- [packages/supabase/src/utils/account-matching.ts](packages/supabase/src/utils/account-matching.ts)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/fetch-with-retry.ts](packages/trpc/src/fetch-with-retry.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/components/button.tsx](packages/ui/src/components/button.tsx)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)

</details>



This page introduces the cross-cutting infrastructure systems shared across the Midday applications. These systems handle concerns that span multiple apps — authentication, data persistence, background processing, document extraction, banking integrations, and caching — and are implemented primarily as shared packages consumed by both `apps/api` and `apps/dashboard`.

For details on specific applications that consume these systems, see the [Applications](#2) section. For documentation on all shared packages (including UI, email, and utilities), see [Shared Packages](#4).

---

## What This Section Covers

The core systems are the server-side infrastructure components that underpin the product. They are implemented as workspace packages and called from application code.

| Subsystem | Package(s) | Primary Technology |
|---|---|---|
| Authentication & Sessions | `@midday/supabase` | Supabase SSR, Next.js middleware |
| Database Integration | `@midday/supabase`, `@midday/db` | Supabase, Drizzle ORM, PostgreSQL |
| Background Jobs | `@midday/jobs`, `trigger.dev` | Trigger.dev, BullMQ |
| Document Processing | `@midday/documents` | AI SDK, Azure, Google AI |
| Bank Connections | `@midday/banking` | Plaid, GoCardLess, Teller |
| Caching | `@midday/cache` | Upstash Redis, ioredis |

---

## System Architecture

The following diagram maps each core system to the code packages that implement it and the applications that consume them.

**Core Systems — Package Dependency Map**

```mermaid
graph TD
    subgraph "Applications"
        ["apps/dashboard"]
        ["apps/api"]
    end

    subgraph "Core System Packages"
        S1["@midday/supabase\n(auth, queries, mutations)"]
        S2["@midday/db\n(Drizzle ORM, schema)"]
        S3["@midday/jobs\n(Trigger.dev tasks)"]
        S4["@midday/documents\n(processors, extractors)"]
        S5["@midday/banking\n(provider adapters)"]
        S6["@midday/cache\n(Redis, ioredis)"]
        S7["@midday/encryption\n(jose)"]
        S8["@midday/notifications\n(email, push)"]
    end

    subgraph "External Services"
        DB[("Supabase / PostgreSQL")]
        REDIS[("Upstash Redis")]
        TRIGGER["Trigger.dev"]
        PLAID["Plaid / GoCardLess\n/ Teller"]
        AZURE["Azure / OpenAI / Google"]
    end

    ["apps/dashboard"] --> S1
    ["apps/dashboard"] --> S3
    ["apps/dashboard"] --> S4
    ["apps/api"] --> S1
    ["apps/api"] --> S2
    ["apps/api"] --> S5
    ["apps/api"] --> S6
    ["apps/api"] --> S7
    ["apps/api"] --> S8

    S1 --> DB
    S2 --> DB
    S3 --> TRIGGER
    S5 --> PLAID
    S4 --> AZURE
    S6 --> REDIS
```

Sources: [apps/api/src/index.ts:1-29](), [packages/db/src/client.ts:1-10](), [packages/supabase/package.json:25-37]()

---

## Runtime Data Flow

The following diagram shows the path data takes through the core systems during typical user operations, specifically focusing on the tRPC bridge between the dashboard and API.

**Request and Job Execution Flow**

```mermaid
sequenceDiagram
    participant DASH as "apps/dashboard (Next.js)"
    participant API as "apps/api (Hono + tRPC)"
    participant SUPA as "@midday/supabase"
    participant DB as "@midday/db (primaryDb)"
    participant CACHE as "@midday/cache"

    DASH->>API: "tRPC request (via httpLink)"
    API->>SUPA: "createTRPCContext() — validate JWT"
    API->>CACHE: "check Redis cache (shared-redis)"
    API->>DB: "primaryDb (Drizzle) query"
    DB-->>API: "typed results (snake_case)"
    API-->>DASH: "response (superjson)"
```

Sources: [apps/api/src/index.ts:101-126](), [apps/dashboard/src/trpc/server.tsx:44-75](), [packages/db/src/client.ts:112-116](), [apps/api/src/trpc/init.ts:1-20]()

---

## Authentication and Session Management

Authentication is handled by the `@midday/supabase` package using `@supabase/ssr`. The dashboard utilizes a server-side client that manages cookies automatically for Next.js Server Components and Middleware.

- **Session Retrieval**: Handled via `getServerRequestContext` in the dashboard to extract sessions for tRPC headers [apps/dashboard/src/trpc/server.tsx:53-65]().
- **Server Client**: Created using `createClient` exported from `@midday/supabase/server` [packages/supabase/package.json:26]().
- **JWT Handling**: The API validates `Authorization` headers in `createTRPCContext` [apps/api/src/index.ts:105]().

For details, see [Authentication and Session Management](#3.1).

---

## Database Architecture

Midday utilizes a PostgreSQL setup managed via Drizzle ORM. It features a primary-replica architecture to minimize latency across regions.

- **Connection Pooling**: Managed via `pg.Pool` with specific configurations for development vs production [packages/db/src/client.ts:18-28]().
- **Replication**: The system automatically selects a `replicaDb` based on the `RAILWAY_REPLICA_REGION` environment variable [packages/db/src/client.ts:121-168]().
- **Read-After-Write**: Consistency is maintained using a `x-force-primary` header, which directs reads to the `primaryDb` when a write has recently occurred [apps/dashboard/src/trpc/server.tsx:131-153]().

For details, see [Database Architecture](#3.2).

Sources: [packages/db/src/client.ts:104-174](), [apps/api/src/index.ts:55-100]()

---

## Background Job System

The platform relies on **Trigger.dev** and **BullMQ** for asynchronous tasks. This ensures that long-running processes like banking synchronization do not block the user interface.

- **Job Definitions**: Tasks are orchestrated in the `@midday/jobs` package [packages/jobs/package.json:1-34]().
- **Queue Management**: Handled via `@midday/job-client` which provides queue abstractions [apps/api/package.json:42]().

For details, see [Background Job System](#3.3).

---

## Document Processing Pipeline

The `@midday/documents` package provides the intelligence for the "Inbox" feature. It uses various AI models to extract structured data from unstructured files.

- **Extraction**: AI-powered extraction logic identifies vendors, amounts, and dates from PDF/images [apps/dashboard/package.json:29]().
- **Account Matching**: Utilities help link processed documents to existing transactions [packages/supabase/package.json:36]().

For details, see [Document Processing Pipeline](#3.4).

---

## Banking Integration System

Midday integrates with global banking providers to aggregate financial data.

- **Providers**: Supports Plaid, GoCardless, and Teller via `@midday/banking` [packages/supabase/package.json:13]().
- **Lifecycle**: Transactions and bank connections are managed through mutations in `@midday/supabase` [packages/supabase/package.json:30]().

For details, see [Banking Integration System](#3.5).

---

## Caching Strategy

Caching is used extensively to reduce database load and improve response times for complex financial calculations.

- **Redis**: The `shared-redis` client is used for cross-service caching [apps/api/src/index.ts:6]().
- **Request Caching**: React's `cache` utility is used for per-request memoization of the query client [apps/dashboard/src/trpc/server.tsx:21]().

For details, see [Caching Strategy](#3.6).

---

## Transaction Categorization

Midday uses AI to automatically categorize financial movements into a standardized hierarchy.

- **AI Categorization**: Leverages Google Gemini and OpenAI models via the AI SDK [apps/api/package.json:18-20]().
- **Management**: Logic is centralized in `@midday/categories` [apps/api/package.json:32]().

For details, see [Transaction Categorization](#3.7).

---

## AI Assistant and MCP Integration

The platform includes an AI chat assistant that uses the **Model Context Protocol (MCP)** to interact with the user's financial data.

- **Tooling**: Connectors allow the AI to fetch transactions or create invoices [apps/api/package.json:21-22]().
- **Infrastructure**: Uses `@midday/mcp-apps` and `@hono/mcp` to bridge the LLM with the platform's internal APIs [apps/api/package.json:24-48]().

For details, see [AI Assistant and MCP Integration](#3.8).

---

## Notifications and Activity System

The notification system keeps users informed about critical events like new transactions or overdue invoices.

- **Multi-channel**: Supports email (via Resend), Slack, and in-app alerts [apps/api/package.json:47-67]().
- **Package**: Implementation resides in `@midday/notifications` [apps/api/package.json:47]().

For details, see [Notifications and Activity System](#3.9).

---

