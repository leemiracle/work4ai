<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [README.md](README.md)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/package.json](apps/api/package.json)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/website/README.md](apps/website/README.md)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [docker-compose.test.yml](docker-compose.test.yml)
- [github.png](github.png)
- [package.json](package.json)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [packages/email/package.json](packages/email/package.json)
- [packages/events/package.json](packages/events/package.json)
- [packages/jobs/package.json](packages/jobs/package.json)
- [packages/location/package.json](packages/location/package.json)
- [packages/supabase/package.json](packages/supabase/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [turbo.json](turbo.json)

</details>



Midday is a financial management platform for one-person companies, built as a Turborepo monorepo. The codebase is organized into five main applications and 25+ shared packages that provide banking integration, AI-powered document processing, invoice management, and financial reporting capabilities.

## Purpose and Scope

Midday provides financial operations infrastructure for solo entrepreneurs and small teams. The platform enables:

- **Banking Integration**: Connect and sync bank accounts via Plaid (US), Teller (US), and GoCardless (EU).
- **Transaction Management**: Automatic categorization using AI, bulk operations, and real-time updates.
- **Document Processing**: AI-powered extraction from invoices and receipts using Azure, Google Gemini, and OpenAI.
- **Inbox Matching**: Email forwarding to `@inbox.midday.ai` with automatic transaction matching.
- **Invoice Management**: PDF/HTML generation with Stripe and Polar payment integration.
- **Financial Reporting**: Profit, revenue, burn rate, and runway calculations with AI insights.

The system consists of:
- **User-facing applications**: Dashboard (port 3001), Website (port 3000), Desktop (Tauri).
- **Backend services**: API (port 3003, Hono + tRPC), Worker (BullMQ), Jobs (Trigger.dev).
- **Shared packages**: 25+ packages for domain logic, data access, and utilities.

**Sources:** [apps/dashboard/package.json:1-91](), [apps/website/package.json:1-35](), [package.json:1-74](), [README.md:21-37]()

## Monorepo Organization

The repository follows a workspace-based monorepo pattern managed by Turborepo with Bun as the package manager. The structure separates user-facing applications from backend services and shared packages.

**Monorepo Workspace Layout**

```mermaid
graph TB
    Root["midday/ root<br/>package.json<br/>packageManager: bun@1.3.11<br/>turbo.json"]

    subgraph UserFacing["User-Facing Applications"]
        Dashboard["apps/dashboard<br/>@midday/dashboard<br/>Next.js 16.2.1<br/>Port 3001"]
        Website["apps/website<br/>@midday/website<br/>Next.js 16.2.1<br/>Port 3000"]
        Desktop["apps/desktop<br/>@midday/desktop<br/>Tauri v2"]
    end

    subgraph BackendSvc["Backend Services"]
        API["apps/api<br/>@midday/api<br/>Hono + tRPC<br/>Port 3003"]
        Jobs["packages/jobs<br/>@midday/jobs<br/>Trigger.dev tasks"]
    end

    subgraph UIData["UI & Data Packages"]
        UI["@midday/ui<br/>60+ components<br/>Radix + Tailwind"]
        Supabase["@midday/supabase<br/>Auth + Storage<br/>server/client/job"]
        TRPC["@midday/trpc<br/>Type-safe API"]
    end

    subgraph DomainLogic["Domain Logic Packages"]
        Banking["@midday/banking<br/>Plaid/Teller/GoCardless"]
        Documents["@midday/documents<br/>AI extraction"]
        Invoice["@midday/invoice<br/>PDF/HTML generation"]
        Email["@midday/email<br/>React Email<br/>i18n templates"]
    end

    Root --> UserFacing
    Root --> BackendSvc

    Dashboard -.->|"workspace:*"| UI
    Dashboard -.->|"workspace:*"| TRPC
    Dashboard -.->|"workspace:*"| Supabase
    Dashboard -.->|"workspace:*"| Invoice
    Dashboard -.->|"workspace:*"| Email

    API -.->|"workspace:*"| Banking
    API -.->|"workspace:*"| Documents
    API -.->|"workspace:*"| Supabase

    Jobs -.->|"workspace:*"| Supabase
    Jobs -.->|"workspace:*"| Email
```

**Workspace Configuration**: The root [package.json:4-7]() defines two workspace glob patterns: `packages/*` and `apps/*`. All internal packages use the `workspace:*` protocol for cross-package dependencies. Shared version pinning uses the `catalog:` protocol defined in [package.json:29-57](), ensuring consistent versions of React (19.2.4), TypeScript (^6.0.2), and core AI SDKs across all workspaces.

**Build Orchestration**: Turborepo coordinates parallel builds, tests, and linting. Common scripts in [package.json:8-27]():

| Script | Command | Purpose |
|---|---|---|
| `dev` | `turbo dev --parallel` | Run all dev servers concurrently |
| `build` | `turbo build` | Build all workspaces in dependency order |
| `test` | `turbo test --parallel` | Run tests across workspaces |
| `dev:dashboard` | `turbo dev --filter=@midday/dashboard` | Dashboard only (port 3001) |
| `jobs:dashboard` | `turbo jobs --filter=@midday/jobs` | Trigger.dev dev runner |

For more details, see [Repository Structure](#1.1).

**Sources:** [package.json:1-74](), [bun.lock:1-16]()

## Technology Stack Overview

Midday leverages a modern TypeScript-first stack centered around the Bun runtime and Next.js.

**Core Stack**
- **Framework**: Next.js 16.2.1 with React 19.2.4 (App Router) [apps/dashboard/package.json:62-70]()
- **Runtime**: Bun 1.3.11 [package.json:28]()
- **Database/Auth**: Supabase (PostgreSQL, Storage, Auth) [packages/supabase/package.json:12-20]()
- **API**: Hono 4.12.9 with tRPC for type-safe communication [bun.lock:60-63]()
- **Jobs**: Trigger.dev 4.4.3 for background tasks [packages/jobs/package.json:32]()
- **UI**: Tailwind CSS and Radix UI components [packages/ui/package.json:106-129]()

**External Integrations**
- **Banking**: Plaid, Teller, and GoCardless [README.md:67-69]()
- **AI**: OpenAI, Google Gemini, and Anthropic [package.json:30-31](), [bun.lock:20-22]()
- **Payments**: Stripe and Polar [apps/dashboard/package.json:41-46]()
- **Analytics**: OpenPanel [apps/website/package.json:19]()

For more details, see [Technology Stack](#1.2).

**Sources:** [package.json:28-57](), [apps/dashboard/package.json:16-91](), [apps/website/package.json:13-35](), [bun.lock:17-81]()

## System Architecture

**Application and Service Communication**

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        Browser["Browser<br/>React Components<br/>TanStack Query"]
        Desktop["Tauri Desktop<br/>@midday/desktop"]
    end

    subgraph APILayer["API Layer"]
        TRPCRouter["tRPC Router<br/>@midday/api/trpc/routers/_app.ts"]
        HonoAPI["Hono REST API<br/>apps/api/src/index.ts"]
    end

    subgraph AuthLayer["Authentication"]
        SupabaseAuth["Supabase Auth Middleware<br/>@midday/supabase/middleware"]
    end

    subgraph DataLayer["Data Layer"]
        PrimaryDB["PostgreSQL<br/>@midday/db"]
        RedisCache["Redis Cache<br/>@midday/cache"]
    end

    subgraph BackgroundLayer["Background Processing"]
        TriggerJobs["Trigger.dev<br/>@midday/jobs"]
        BullMQ["BullMQ<br/>Redis Queues"]
    end

    Browser -->|"tRPC/REST"| APILayer
    Desktop -->|"tRPC/REST"| APILayer
    
    APILayer --> SupabaseAuth
    APILayer --> PrimaryDB
    APILayer --> RedisCache
    
    HonoAPI -->|"Trigger"| TriggerJobs
    HonoAPI -->|"BullMQ"| BullMQ
```

**Caching and State**: The API uses Redis for distributed caching and state management. The `@midday/supabase` package provides specialized entry points for different environments, such as `./server` for Next.js Server Components and `./job` for background workers [packages/supabase/package.json:25-37](). The API implements several caches including `apiKeyCache`, `userCache`, and `teamPermissionsCache` [apps/api/README.md:59-62]().

**Background Jobs**: The system utilizes two primary job processors:
1. **Trigger.dev**: Handles scheduled tasks like transaction syncing and onboarding workflows [packages/jobs/package.json:1-39]().
2. **BullMQ**: Manages high-throughput queues for tasks like email delivery and exports [package.json:39]().

For more details on setting up the environment, see [Development Setup](#1.3).

**Sources:** [apps/api/README.md:55-65](), [packages/jobs/package.json:1-39](), [packages/supabase/package.json:25-37](), [package.json:39]()

---

