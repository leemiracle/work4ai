# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [.gitignore](.gitignore)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/package.json](apps/api/package.json)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/website/README.md](apps/website/README.md)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [docker-compose.test.yml](docker-compose.test.yml)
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



This document describes the physical organization of the Midday monorepo, including the directory layout, workspace configuration, and build orchestration. For information about setting up the development environment, see [Development Setup](#1.3). For details about the core technologies used, see [Technology Stack](#1.2).

## Overview

Midday uses a monorepo architecture managed by **Bun workspaces** and orchestrated by **TurboRepo**. The repository is divided into two primary directories: `apps/` containing user-facing applications and backend services, and `packages/` containing 25+ shared packages for UI components, business logic, and infrastructure utilities.

The monorepo structure enables:
- Shared code reuse across applications without publishing to npm.
- Type-safe imports with workspace protocol (`workspace:*`).
- Parallel build execution with intelligent caching via TurboRepo.
- Unified dependency management through version catalogs.

Sources: [package.json:1-69](), [turbo.json:1-87]()

## Directory Structure

```mermaid
graph TB
    Root["Root Directory"]
    
    Root --> Apps["apps/<br/>Applications & Services"]
    Root --> Packages["packages/<br/>25+ Shared Packages"]
    Root --> Config["Configuration Files"]
    
    Apps --> Dashboard["dashboard/<br/>@midday/dashboard<br/>Next.js on port 3001"]
    Apps --> Website["website/<br/>@midday/website<br/>Next.js on port 3000"]
    Apps --> API["api/<br/>@midday/api<br/>Hono + tRPC on port 3003"]
    Apps --> Desktop["desktop/<br/>@midday/desktop<br/>Tauri desktop app"]
    
    Packages --> UI["UI Components<br/>@midday/ui<br/>60+ components"]
    Packages --> Supabase["Supabase<br/>@midday/supabase<br/>Auth & DB client"]
    Packages --> Jobs["Jobs<br/>@midday/jobs<br/>Trigger.dev tasks"]
    Packages --> Email["Email<br/>@midday/email<br/>React Email templates"]
    Packages --> Invoice["Invoice<br/>@midday/invoice<br/>PDF/HTML generation"]
    Packages --> Documents["Documents<br/>@midday/documents<br/>AI extraction"]
    
    Config --> PackageJSON["package.json<br/>Workspace config"]
    Config --> TurboJSON["turbo.json<br/>Build pipeline"]
    Config --> BunLock["bun.lock<br/>Dependency lock"]
```

**Directory Layout:**

| Directory | Purpose | Count |
|-----------|---------|-------|
| `apps/` | User-facing applications and backend services | 4+ apps |
| `packages/` | Shared libraries and utilities | 25+ packages |
| Root | Configuration files (turbo.json, package.json, bun.lock) | N/A |

Sources: [package.json:4-6](), [apps/dashboard/package.json:1-103](), [apps/website/package.json:1-41](), [bun.lock:17-203]()

## Workspace Configuration

The monorepo uses **Bun workspaces** defined in the root `package.json`:

```json
{
  "name": "midday",
  "private": true,
  "workspaces": [
    "packages/*",
    "apps/*"
  ]
}
```

All packages and applications are referenced using the `workspace:*` protocol in their dependencies, which Bun resolves to the local workspace package at build time [apps/dashboard/package.json:25-39]().

**Version Catalog:**

Midday uses a version catalog in [package.json:29-57]() to centralize dependency versions:

```json
{
  "catalog": {
    "@ai-sdk/google": "^3.0.53",
    "@ai-sdk/openai": "3.0.48",
    "ai": "6.0.141",
    "date-fns": "^4.1.0",
    "hono": "4.12.9",
    "react": "19.2.4",
    "zod": "^4.3.6"
  }
}
```

Packages reference catalog versions using `catalog:` prefix (e.g., `"react": "catalog:"`), ensuring consistent versions across all workspaces [apps/dashboard/package.json:70]().

**Package Manager:**

The repository uses **Bun 1.3.11** as its package manager [package.json:28](). The lock file format is stored in [bun.lock:1-16]().

Sources: [package.json:1-74](), [bun.lock:1-16]()

## Applications Directory (`apps/`)

```mermaid
graph LR
    subgraph "apps/ Directory"
        Dashboard["apps/dashboard/<br/>package.json<br/>name: @midday/dashboard<br/>port: 3001"]
        Website["apps/website/<br/>package.json<br/>name: @midday/website<br/>port: 3000"]
        API["apps/api/<br/>package.json<br/>name: @midday/api<br/>port: 3003"]
        Desktop["apps/desktop/<br/>package.json<br/>name: @midday/desktop<br/>version: 0.5.0"]
    end
    
    Dashboard --> Next16["Next.js 16.2.1<br/>--turbopack<br/>dev script"]
    Website --> Next16
    API --> Hono["Hono 4.12.9<br/>bun --hot<br/>TZ=UTC"]
    Desktop --> Tauri["Tauri 2.x<br/>Vite build"]
```

### Dashboard Application

**Location:** `apps/dashboard/`  
**Package Name:** `@midday/dashboard`  
**Port:** 3001  
**Framework:** Next.js 16.2.1 with TurboPack enabled

The primary user-facing application. Key scripts from [apps/dashboard/package.json:5-15]():
- `dev`: `TZ=UTC next dev -p 3001 --turbopack`
- `build`: `NODE_ENV=production next build --turbopack`
- `typecheck`: `tsc --noEmit`

Key dependencies include:
- `@midday/ui`, `@midday/supabase`, `@midday/trpc`, `@midday/invoice` (workspace packages) [apps/dashboard/package.json:25-39]()
- `@tanstack/react-query`, `@tanstack/react-table` (data management) [apps/dashboard/package.json:47-48]()
- `@sentry/nextjs` (observability) [apps/dashboard/package.json:44]()
- `recharts`, `react-pdf` (visualization) [apps/dashboard/package.json:78-81]()

Sources: [apps/dashboard/package.json:1-103](), [apps/dashboard/README.md:1-2]()

### Website Application

**Location:** `apps/website/`  
**Package Name:** `@midday/website`  
**Port:** 3000  
**Framework:** Next.js 16.2.1 with TurboPack enabled

The public marketing website. Key scripts from [apps/website/package.json:5-12]():
- `dev`: `TZ=UTC next dev --turbopack -p 3000`
- `build`: `NODE_ENV=production next build --turbopack`

Minimal dependencies focused on marketing:
- `@midday/ui`, `@midday/app-store` (workspace packages) [apps/website/package.json:16-18]()
- `@openpanel/nextjs`, `@openstatus/react` (analytics) [apps/website/package.json:19-20]()
- `next-mdx-remote` (content rendering) [apps/website/package.json:28]()

Sources: [apps/website/package.json:1-41](), [apps/website/README.md:1-1]()

### API Service

**Location:** `apps/api/`  
**Package Name:** `@midday/api`  
**Port:** 3003  
**Framework:** Hono 4.12.9 with tRPC

The backend API service. It uses Upstash multi-region Redis for distributed caching and Railway internal Redis for BullMQ job queues [apps/api/README.md:18-21]().

**Cache Implementation:**
The API uses Redis for several caching layers [apps/api/README.md:59-63]():
- `apiKeyCache`: Caches API key lookups (30 min TTL).
- `userCache`: Caches user data (30 min TTL).
- `teamCache`: Caches team access permissions (30 min TTL).
- `replicationCache`: Tracks recent mutations for read-after-write consistency (10 sec TTL).

Sources: [apps/api/README.md:1-65](), [bun.lock:17-81]()

### Desktop Application

**Location:** `apps/desktop/`  
**Package Name:** `@midday/desktop`  
**Version:** 0.5.0  
**Framework:** Tauri 2.x with Vite

Native desktop application using Tauri plugins for deep linking, file system access, and auto-updates [bun.lock:173-185]().

Sources: [bun.lock:173-197]()

## Packages Directory (`packages/`)

```mermaid
graph TB
    subgraph "UI & Presentation"
        UI["@midday/ui<br/>60+ components<br/>exports 80+ paths"]
        Email["@midday/email<br/>React Email templates<br/>i18n locales"]
        Invoice["@midday/invoice<br/>PDF/HTML generation<br/>@react-pdf/renderer"]
    end
    
    subgraph "Data & Business Logic"
        Supabase["@midday/supabase<br/>Auth & DB client<br/>server/client exports"]
        Banking["@midday/banking<br/>Plaid, Teller, GoCardless<br/>transaction sync"]
        Documents["@midday/documents<br/>AI extraction<br/>@ai-sdk/google"]
    end
    
    subgraph "Infrastructure"
        Events["@midday/events<br/>Analytics tracking<br/>@openpanel/nextjs"]
    end
    
    subgraph "Job Processing"
        Jobs["@midday/jobs<br/>Trigger.dev tasks<br/>trigger.dev 4.4.3"]
    end
```

### Core Packages

**@midday/ui** (`packages/ui/`)  
Component library with 80+ exports defined in [packages/ui/package.json:18-102](). Includes:
- Radix UI primitives (accordion, dialog, dropdown, etc.) [packages/ui/package.json:106-129]().
- Custom components (chart, currency-input, editor) [packages/ui/package.json:23-44]().
- Animation components (dashboard, inbox-match, transaction-flow) [packages/ui/package.json:83-97]().
- Design system with Tailwind config export [packages/ui/package.json:69]().

**@midday/supabase** (`packages/supabase/`)  
Supabase client wrapper with multiple exports [packages/supabase/package.json:25-37]():
- `./server` - Server-side client.
- `./client` - Client-side client.
- `./middleware` - Next.js middleware integration.
- `./queries`, `./cached-queries` - Query helpers.
- `./types` - Generated TypeScript types.

Type generation script: `supabase gen types --lang=typescript --project-id $PROJECT_ID --schema public > src/types/db.ts` [packages/supabase/package.json:10]().

Sources: [packages/ui/package.json:1-147](), [packages/supabase/package.json:1-39]()

### Business Logic & Jobs

**@midday/jobs** (`packages/jobs/`)  
Trigger.dev job definitions with exports [packages/jobs/package.json:13-15]():
- `./schema` - Job schemas.

Scripts [packages/jobs/package.json:5-12]():
- `dev`: `trigger dev`
- `deploy`: `trigger deploy`

Key dependencies include `trigger.dev` 4.4.3 and various AI SDKs for document processing [packages/jobs/package.json:17-34]().

**@midday/email** (`packages/email/`)  
React Email templates with exports [packages/email/package.json:6-11]():
- `./emails/*` - Individual email templates.
- `./locales` - Internationalization.
- `./render` - Server-side rendering.

Sources: [packages/jobs/package.json:1-40](), [packages/email/package.json:1-37]()

## TurboRepo Build Pipeline

The build pipeline is configured in [turbo.json:1-100]() with the following tasks:

### Build Task Configuration
From [turbo.json:9-70]():
- **Depends On:** `^build` (dependencies must build first).
- **Outputs:** `.next/`, `dist/`, `build/`, `lib/` (excludes `.next/cache/`).
- **Pass-through Environment Variables:** 61 environment variables including `SUPABASE_SECRET_KEY`, `OPENAI_API_KEY`, and `MIDDAY_ENCRYPTION_KEY`.

### Task Types
- **dev**: Runs with `persistent: true` and `cache: false` [turbo.json:78-82]().
- **test**: Runs with `cache: false` and specific `TEST_DATABASE_URL` [turbo.json:74-77]().
- **lint**: Depends on topological sort of workspaces [turbo.json:88-90]().

### Common Scripts
Root-level scripts from [package.json:8-27]():
- `dev`: Runs all apps in parallel with `turbo dev --parallel`.
- `build`: Builds all apps with `turbo build`.
- `dev:dashboard`: `turbo dev --filter=@midday/dashboard`.
- `start:dashboard`: `turbo start --filter=@midday/dashboard`.

Sources: [turbo.json:1-100](), [package.json:8-27]()

## Dependency Graph

```mermaid
graph LR
    subgraph "Applications"
        Dashboard["@midday/dashboard"]
        Website["@midday/website"]
        API["@midday/api"]
    end
    
    subgraph "Data Layer"
        Supabase["@midday/supabase"]
        TRPC["@midday/trpc"]
    end
    
    subgraph "Domain Logic"
        Banking["@midday/banking"]
        Documents["@midday/documents"]
        Invoice["@midday/invoice"]
    end
    
    Dashboard --> Supabase
    Dashboard --> TRPC
    Dashboard --> Invoice
    Dashboard --> UI["@midday/ui"]
    
    Website --> UI
    Website --> AppStore["@midday/app-store"]
    
    API --> Supabase
    API --> Banking
    API --> Documents
    API --> Jobs["@midday/jobs"]
    
    Jobs --> DB["@midday/db"]
    Jobs --> Email["@midday/email"]
```

**Key Dependency Patterns:**

1. **Dashboard depends on:**
   - `@midday/api` (for tRPC calls) [apps/dashboard/package.json:25]().
   - `@midday/ui` (shared components) [apps/dashboard/package.json:38]().
   - `@midday/supabase` (auth and database client) [apps/dashboard/package.json:36]().

2. **API depends on:**
   - `@midday/jobs` (for background task triggering) [bun.lock:45]().
   - `@midday/banking` (for bank connection management) [bun.lock:31]().
   - `@midday/db` (for direct database access) [bun.lock:36]().

3. **Jobs depends on:**
   - `@midday/db` and `@midday/supabase` for data persistence [packages/jobs/package.json:19-23]().
   - `@midday/email` and `@midday/notifications` for user communication [packages/jobs/package.json:20-22]().

Sources: [apps/dashboard/package.json:25-39](), [apps/website/package.json:16-18](), [bun.lock:17-160](), [packages/jobs/package.json:16-34]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/dashboard/src/components/invoice/activity.tsx](apps/dashboard/src/components/invoice/activity.tsx)
- [apps/dashboard/src/components/search/search.tsx](apps/dashboard/src/components/search/search.tsx)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [apps/website/package.json](apps/website/package.json)
- [apps/website/tailwind.config.ts](apps/website/tailwind.config.ts)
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
- [packages/ui/tailwind.config.ts](packages/ui/tailwind.config.ts)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)

</details>



This document provides a technical deep dive into the core technologies, frameworks, and external service integrations that power the Midday platform. It covers the entire stack from the monorepo orchestration to the frontend UI, backend services, database architecture, and AI-powered features.

## Stack Overview

Midday is built as a full-stack TypeScript application utilizing a monorepo structure. The platform leverages Next.js for frontend applications, Hono for REST APIs, and tRPC for type-safe client-server communication. The stack emphasizes developer productivity through strong typing, shared packages, and high-performance runtimes like Bun.

### Core Technology Diagram

The following diagram bridges the high-level system components with the specific code entities and packages that implement them.

**Title: System Component to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Frontend Applications"
        Dashboard["Dashboard (Next.js)<br/>apps/dashboard"]
        Website["Website (Next.js)<br/>apps/website"]
        Desktop["Desktop (Tauri/React)<br/>apps/desktop"]
    end
    
    subgraph "Backend Services"
        API["API (Hono + tRPC)<br/>apps/api/src/index.ts"]
        Worker["Worker (BullMQ)<br/>package.json:39"]
        Jobs["Background Jobs<br/>packages/jobs"]
    end
    
    subgraph "Shared Infrastructure"
        DB["Drizzle ORM<br/>packages/db/src/client.ts"]
        Supabase["Supabase Client<br/>packages/supabase/src/client"]
        UI["UI Library<br/>packages/ui/src/components"]
        TRPC_Core["tRPC Router<br/>apps/api/src/trpc/routers/_app.ts"]
    end
    
    Dashboard -- "tRPC Calls" --> API
    API -- "Drizzle" --> DB
    Dashboard -- "Supabase SSR" --> Supabase
    Jobs -- "Trigger.dev" --> API
    UI -- "Exports" --> Dashboard
    UI -- "Exports" --> Website
```
**Sources:** [apps/api/src/index.ts:1-29](), [apps/dashboard/package.json:25-39](), [packages/db/src/client.ts:103-116](), [package.json:4-7](), [package.json:39]()

## Frontend Architecture

### Next.js and React
The Dashboard and Website applications utilize **Next.js 16.2.1** [apps/dashboard/package.json:62]() [apps/website/package.json:27](). They are built using the App Router and React Server Components (RSC) to optimize data fetching and reduce client-side bundle sizes. The dashboard utilizes `turbopack` for local development [apps/dashboard/package.json:8]().

| Application | Port | Framework | Purpose |
| :--- | :--- | :--- | :--- |
| Dashboard | 3001 | Next.js 16.2.1 | Core user application [apps/dashboard/package.json:8]() |
| Website | 3000 | Next.js 16.2.1 | Marketing and landing pages [apps/website/package.json:8]() |
| Desktop | - | Tauri + React | Native desktop experience [apps/desktop/package.json:176-188]() |

### UI and Styling
The design system is implemented in the `@midday/ui` package, exporting over 60 components [packages/ui/package.json:18-102](). It relies on **Radix UI** primitives for accessibility and **Tailwind CSS** for utility-first styling [packages/ui/package.json:106-129](). The library includes complex animations powered by `framer-motion` [packages/ui/package.json:143]() and specialized financial visualizations using `recharts` [apps/dashboard/package.json:81]().

**Sources:** [packages/ui/package.json:18-102](), [apps/dashboard/package.json:59-66](), [apps/dashboard/package.json:81]()

## Backend Architecture

### Hono API Service
The API service [apps/api/src/index.ts:29]() is built with **Hono**, a fast, lightweight framework running on the **Bun** runtime [apps/api/package.json:4](). It serves three primary functions:
1.  **tRPC Server**: Handles type-safe requests from the Dashboard via `trpcServer` middleware [apps/api/src/index.ts:101-126]().
2.  **REST Endpoints**: Provides OpenAPI-compliant routes for external integrations using `@hono/zod-openapi` [apps/api/src/index.ts:155-218]().
3.  **MCP Server**: Implements the Model Context Protocol for AI tool integration [apps/api/package.json:24-26]().

### tRPC Implementation
Type safety is enforced between the frontend and backend using **tRPC 11.16.0** [apps/dashboard/package.json:53](). The server-side router is defined in `apps/api/src/trpc/routers/_app.ts` [apps/api/src/index.ts:25]() and consumed via the `@midday/trpc` package. The dashboard implements a stable `getQueryClient` using React `cache` for server-side hydration [apps/dashboard/src/trpc/server.tsx:21]().

**Title: tRPC Data Flow**
```mermaid
sequenceDiagram
    participant C as "@midday/dashboard (Next.js)"
    participant S as "apps/api (Hono + tRPC)"
    participant D as "@midday/db (Drizzle)"
    
    C->>S: createTRPCClient query/mutation
    S->>S: createTRPCContext (Auth & DB)
    S->>D: primaryDb.select() / replicaDb.select()
    D-->>S: Data Result
    S-->>C: superjson serialized response
```
**Sources:** [apps/api/src/index.ts:101-126](), [apps/dashboard/src/trpc/server.tsx:44-75](), [apps/api/src/index.ts:24](), [apps/dashboard/src/trpc/server.tsx:21]()

## Data Layer

### PostgreSQL and Drizzle ORM
Midday uses **PostgreSQL** as its primary data store. **Drizzle ORM** provides the interface for type-safe queries and schema management [packages/db/src/client.ts:4]().

*   **Primary Database**: Handles all write operations via `primaryPool` [packages/db/src/client.ts:104-116]().
*   **Read Replicas**: Distributed across regions (FRA, IAD, SJC) to reduce latency [packages/db/src/client.ts:121-125](). The system uses `withReplicas` to manage traffic distribution [packages/db/src/client.ts:170-174]().
*   **Consistency**: The system supports `usePrimaryOnly()` for read-after-write consistency in critical flows, often triggered by a `force-primary` header [packages/db/src/client.ts:191-194]() [apps/dashboard/src/trpc/server.tsx:131-153]().

### Supabase Integration
The `@midday/supabase` package wraps the Supabase client for various environments:
*   `server.ts`: For Next.js Server Components [packages/supabase/package.json:26]().
*   `middleware.ts`: For session management and auth refresh [packages/supabase/package.json:31]().
*   `client.ts`: For browser-side operations [packages/supabase/package.json:27]().
*   `job.ts`: Specialized client for background worker contexts [packages/supabase/package.json:29]().

**Sources:** [packages/db/src/client.ts:104-174](), [packages/supabase/package.json:12-37](), [apps/dashboard/src/trpc/server.tsx:131-153]()

## AI and External Services

### AI Stack
The platform utilizes the **Vercel AI SDK** [package.json:38]() to integrate multiple LLM providers:
*   **OpenAI**: Powering general chat and insights [apps/dashboard/package.json:17]().
*   **Google Gemini**: Used for transaction categorization and document extraction [package.json:30]().
*   **Anthropic**: Leveraged for complex reasoning tasks [apps/api/package.json:18]().
*   **MCP**: Integration with Model Context Protocol via `@hono/mcp` and `@ai-sdk/mcp` [apps/api/package.json:19-24]().

### Background Jobs
Background tasks are managed via **Trigger.dev** [packages/jobs/package.json:32](). This includes:
*   **Bank Sync**: Periodic transaction fetching via Plaid, Teller, or GoCardless.
*   **Document Processing**: AI-powered extraction of receipts and invoices [packages/jobs/package.json:23]().
*   **Email Rendering**: React-based email templates rendered via `@react-email/render` [packages/email/package.json:25]().

**Sources:** [packages/jobs/package.json:16-34](), [apps/api/package.json:57](), [package.json:37](), [packages/email/package.json:25]()

## Development Infrastructure

### Monorepo Orchestration
**TurboRepo 2.9.3** is used to manage the monorepo pipeline [package.json:67](). It handles parallel execution of development servers, builds, and tests across all `apps/` and `packages/` [package.json:8-27]().

### Runtime and Tooling
*   **Runtime**: Bun 1.3.11 [package.json:28]().
*   **Linter/Formatter**: Biome 2.4.10 [package.json:66]().
*   **Language**: TypeScript 6.0.2 [package.json:54]().
*   **Monitoring**: Sentry is integrated across the API and Dashboard for error tracking [apps/api/src/index.ts:16]() [apps/dashboard/package.json:44]().

**Sources:** [package.json:1-74](), [bun.lock:1-16](), [apps/api/src/index.ts:16](), [apps/dashboard/package.json:44]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [apps/api/.env-template](apps/api/.env-template)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/railway.json](apps/api/railway.json)
- [apps/api/src/schemas/bank-connections.ts](apps/api/src/schemas/bank-connections.ts)
- [apps/api/src/trpc/routers/bank-connections.ts](apps/api/src/trpc/routers/bank-connections.ts)
- [apps/api/src/trpc/routers/invoice-recurring.ts](apps/api/src/trpc/routers/invoice-recurring.ts)
- [apps/api/src/utils/auth.ts](apps/api/src/utils/auth.ts)
- [apps/dashboard/.env-example](apps/dashboard/.env-example)
- [apps/dashboard/Dockerfile](apps/dashboard/Dockerfile)
- [apps/dashboard/next.config.ts](apps/dashboard/next.config.ts)
- [apps/dashboard/railway.json](apps/dashboard/railway.json)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx)
- [apps/dashboard/src/components/add-account-button.tsx](apps/dashboard/src/components/add-account-button.tsx)
- [apps/dashboard/src/components/bank-search-content.tsx](apps/dashboard/src/components/bank-search-content.tsx)
- [apps/dashboard/src/components/sheets/global-sheets-provider.tsx](apps/dashboard/src/components/sheets/global-sheets-provider.tsx)
- [apps/dashboard/src/hooks/use-app-oauth.ts](apps/dashboard/src/hooks/use-app-oauth.ts)
- [apps/dashboard/src/proxy.ts](apps/dashboard/src/proxy.ts)
- [apps/dashboard/src/utils/oauth-message.ts](apps/dashboard/src/utils/oauth-message.ts)
- [apps/worker/Dockerfile](apps/worker/Dockerfile)
- [apps/worker/railway.json](apps/worker/railway.json)
- [apps/worker/src/config.ts](apps/worker/src/config.ts)
- [packages/app-store/src/oauth-errors.ts](packages/app-store/src/oauth-errors.ts)
- [packages/cache/package.json](packages/cache/package.json)
- [packages/cache/src/redis-client.ts](packages/cache/src/redis-client.ts)
- [packages/cache/src/shared-redis.ts](packages/cache/src/shared-redis.ts)
- [packages/db/src/queries/bank-connections.ts](packages/db/src/queries/bank-connections.ts)
- [packages/health/src/probes.ts](packages/health/src/probes.ts)
- [packages/logger/package.json](packages/logger/package.json)

</details>



This page explains how to configure a local development environment for the Midday monorepo: required environment variables per application, Turborepo task configuration, port assignments, and the background jobs development workflow. For information about the technology choices behind these services, see [Technology Stack](#1.2). For CI/CD and production deployment, see [CI/CD and Deployment](#5.1).

---

## Prerequisites

The following tools must be installed before starting:

| Tool | Minimum version | Purpose |
|---|---|---|
| **Bun** | 1.3.10 | Package manager and runtime |
| **Turborepo** (`turbo`) | latest | Task orchestration |
| **Docker** | latest | Local Redis and Supabase |

All workspace dependencies are managed via Bun workspaces. The root `package.json` defines the workspace layout covering both `apps/*` and `packages/*`. GitHub Actions use a composite setup to cache Bun dependencies and `node_modules` [ .github/actions/setup/action.yml:1-27]().

---

## Local Service Ports

Each application in the monorepo binds to a fixed port during local development:

| Application | Package name | Default local port |
|---|---|---|
| Marketing website | `apps/website` | **3000** |
| Dashboard | `apps/dashboard` | **3001** |
| API service | `apps/api` | **3003** |

These values are reflected directly in the dashboard's `.env-example` [apps/dashboard/.env-example:5-6]() and the API's environment configuration [apps/api/.env-template:145]().

**Service communication diagram**

```mermaid
graph LR
  subgraph "Client_Space"["Client Space"]
    browser["Web Browser"]
  end

  subgraph "Application_Space"["Application Space"]
    website["apps/website\n:3000"]
    dashboard["apps/dashboard\n:3001"]
    api["apps/api\n:3003"]
  end

  subgraph "Infrastructure_Space"["Infrastructure Space"]
    supabase["Supabase\n:54321 (local)"]
    redis["Redis\n:6379 (local)"]
  end

  browser --> website
  browser --> dashboard
  dashboard --> api
  api --> supabase
  api --> redis
  dashboard --> supabase
```

Sources: [apps/dashboard/.env-example:1-6](), [apps/api/.env-template:145]()

---

## Turborepo Task Configuration

All tasks are defined in `turbo.json` at the repo root.

**Key task properties:**

| Task | `persistent` | `cache` | Notes |
|---|---|---|---|
| `dev` | `true` | `false` | Long-running; watches for changes |
| `jobs` | `true` | `false` | Long-running; connects to Trigger.dev |
| `build` | — | `true` | Produces `.next/`, `dist/`, etc. |
| `lint` | — | `true` | Uses Biome for linting [packages/cache/package.json:9]() |
| `typecheck` | — | `true` | Runs `tsc --noEmit` [packages/cache/package.json:11]() |

Sources: [packages/cache/package.json:8-12]()

**Build environment variable pass-through**

The `build` task forwards secret environment variables to the build process. For example, the `apps/dashboard` Dockerfile accepts these as `ARG` to facilitate Next.js standalone builds [apps/dashboard/Dockerfile:34-58]().

---

## Starting the Development Servers

To start all applications concurrently, run from the repo root:

```bash
turbo dev
```

To run only specific apps:

```bash
turbo dev --filter=@midday/dashboard
turbo dev --filter=@midday/api
```

### Local Redis Setup
The API and Worker services require Redis for caching and queue management. The `RedisCache` implementation in `packages/cache` connects via `REDIS_URL` [packages/cache/src/shared-redis.ts:6-12]().

```bash
docker run -d --name redis -p 6379:6379 redis:alpine
```

---

## Environment Variable Setup

Each application requires its own `.env` file. The `.env-example` and `.env-template` files document every required variable.

### Dashboard (`apps/dashboard`)
Copy `apps/dashboard/.env-example` to `apps/dashboard/.env`.

**Notable dashboard variables:**

| Variable | Default / Example | Purpose |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379` | Upstash multi-region cache [apps/dashboard/.env-example:15]() |
| `WEBHOOK_SECRET_KEY` | `6c369443-...` | Webhook signature verification [apps/dashboard/.env-example:40]() |
| `INVOICE_JWT_SECRET` | `secret` | Invoice token signing [apps/dashboard/.env-example:52]() |
| `FILE_KEY_SECRET` | `secret` | File encryption key [apps/dashboard/.env-example:66]() |
| `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` | *(32 byte base64)* | Required for Next.js Server Actions [apps/dashboard/.env-example:87]() |

### API (`apps/api`)
The API uses two separate Redis instances:
1. `REDIS_URL`: For distributed caching (`apiKeyCache`, `teamCache`, etc.) [apps/api/.env-template:66]().
2. `REDIS_QUEUE_URL`: For BullMQ job queues [apps/api/.env-template:72]().

It also requires configuration for banking providers like Plaid, Teller, and GoCardless [apps/api/.env-template:22-33]().

---

## Redis Cache Implementation

The `@midday/cache` package provides a `RedisCache` class that handles connection management and self-healing. It uses a shared `RedisClient` from `bun` [packages/cache/src/shared-redis.ts:2, 174-202]().

**Cache Architecture Diagram**

```mermaid
classDiagram
    class RedisCache {
        -prefix: string
        -defaultTTL: number
        -redis: RedisClient
        +get(key: string)
        +set(key: string, value: any)
        +delete(key: string)
        +healthCheck()
    }
    class RedisClient {
        +connected: boolean
        +connect()
        +close()
    }
    class SharedRedis {
        +getSharedRedisClient()
        +waitForRedisReady()
    }
    RedisCache --> SharedRedis : calls
    SharedRedis --> RedisClient : manages
```

Sources: [packages/cache/src/redis-client.ts:30-42](), [packages/cache/src/shared-redis.ts:102-109, 174-202]()

The cache implementation includes a `waitForRedisReady` helper that blocks for up to 2,000ms during initial connection to ensure service availability before processing requests [packages/cache/src/shared-redis.ts:208-217]().

---

## OAuth Development Workflow

For developing integrations (Slack, Outlook, etc.), the dashboard uses the `useAppOAuth` hook to manage popup-based authentication flows [apps/dashboard/src/hooks/use-app-oauth.ts:17-21]().

**OAuth Code Entity Flow**

```mermaid
sequenceDiagram
    participant User
    participant Hook as "useAppOAuth.ts"
    participant Popup as "OAuth Popup"
    participant API as "apps/api"

    User->>Hook: calls connect()
    Hook->>Popup: window.open("about:blank")
    Hook->>API: fetch installUrlEndpoint
    API-->>Hook: return { url }
    Hook->>Popup: navigate to provider URL
    Popup->>User: Complete OAuth
    Popup-->>Hook: postMessage("app_oauth_completed")
    Hook->>Hook: handleOAuthComplete()
```

Sources: [apps/dashboard/src/hooks/use-app-oauth.ts:29-163](), [apps/dashboard/src/utils/oauth-message.ts:1-10]()

---

## Running Background Jobs

Background jobs are powered by Trigger.dev. To start the jobs dev listener locally, ensure `TRIGGER_SECRET_KEY` is set in your environment [apps/api/.env-template:151]() and run:

```bash
turbo jobs
```

The `jobs` Turborepo task is persistent and bypasses cache to allow real-time task orchestration during development.

---

## Testing Strategy

The monorepo uses `bun test` for execution. Integration tests typically require a valid database connection and environment secrets.

**Testable Logic Example: Bank Connections**
Database queries like `getBankConnections` and `createBankConnection` in `packages/db` are critical targets. They handle sensitive data encryption (e.g., `iban`, `accountNumber`) using `@midday/encryption` before storage [packages/db/src/queries/bank-connections.ts:197-200]().

Sources: [packages/db/src/queries/bank-connections.ts:11-208]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/package.json](apps/api/package.json)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/website/README.md](apps/website/README.md)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [docker-compose.test.yml](docker-compose.test.yml)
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



This page provides an overview of all application workspaces located in the `apps/` directory of the Midday monorepo. Each application is a deployable unit with its own dependencies and runtime. For details on the shared packages that support these applications, see [Shared Packages](#4). For information on the repository layout and how Turborepo orchestrates tasks across all workspaces, see [Repository Structure](#1.1).

---

## Application Inventory

The monorepo contains five main applications under `apps/` and `packages/`:

| Package Name | Directory | Framework | Dev Port | Purpose |
|---|---|---|---|---|
| `@midday/dashboard` | `apps/dashboard` | Next.js 16 | `3001` | Primary authenticated user interface |
| `@midday/website` | `apps/website` | Next.js 16 | `3000` | Public-facing marketing site |
| `@midday/api` | `apps/api` | Hono + tRPC | `3003` | Backend API and tRPC server |
| `@midday/desktop` | `apps/desktop` | Tauri + Vite + React | — | Native desktop wrapper |
| `@midday/jobs` | `packages/jobs` | Trigger.dev | — | Background task orchestration |

Sources: [package.json:4-7](), [apps/dashboard/package.json:2-8](), [apps/website/package.json:2-8](), [apps/api/package.json:17-63](), [apps/desktop/package.json:174-196](), [packages/jobs/package.json:2-6]()

---

## Application Relationship Diagram

**How applications communicate**

```mermaid
graph TD
  browser["Browser"]
  desktop["@midday/desktop (Tauri)"]
  dashboard["@midday/dashboard (Next.js :3001)"]
  website["@midday/website (Next.js :3000)"]
  api["@midday/api (Hono/tRPC :3003)"]
  worker["BullMQ (bullmq)"]
  supabase["Supabase (PostgreSQL / Auth)"]
  redis["Redis (Upstash / Railway)"]
  triggerdev["Trigger.dev (@midday/jobs)"]

  browser -->|"HTTP"| dashboard
  browser -->|"HTTP"| website
  desktop -->|"embeds"| dashboard
  dashboard -->|"tRPC / REST"| api
  api -->|"queries / mutations"| supabase
  api -->|"REDIS_QUEUE_URL"| redis
  api -->|"triggers tasks"| triggerdev
  worker -->|"reads/writes"| supabase
  worker -->|"REDIS_URL"| redis
  triggerdev -->|"runs tasks"| supabase
```

Sources: [apps/api/package.json:17-75](), [apps/dashboard/package.json:16-91](), [apps/api/README.md:8-21](), [apps/desktop/package.json:176-188](), [package.json:39]()

---

## `@midday/dashboard` — Dashboard Application

**Location:** `apps/dashboard`  
**Framework:** Next.js 16.2.1 with Turbopack  
**Dev command:** `next dev -p 3001 --turbopack` [apps/dashboard/package.json:8]()

The dashboard is the primary authenticated interface where users manage finances. It consumes `@midday/api` via tRPC, uses Supabase for authentication and realtime updates, and renders PDF documents client-side using `@react-pdf/renderer`.

**Key dependency groups:**

| Category | Libraries |
|---|---|
| Data fetching | `@tanstack/react-query`, `@trpc/client`, `@trpc/tanstack-react-query` |
| Tables / virtualization | `@tanstack/react-table`, `@tanstack/react-virtual` |
| AI / chat | `ai`, `@ai-sdk/react`, `@ai-sdk/openai` |
| PDF rendering | `@react-pdf/renderer`, `react-pdf`, `pdfjs-dist` |
| Charts | `recharts` |
| Forms | `react-hook-form`, `@hookform/resolvers`, `next-safe-action` |
| Drag-and-drop | `@dnd-kit/core`, `@dnd-kit/sortable` |

For detailed documentation, see [Dashboard Application](#2.1).

Sources: [apps/dashboard/package.json:16-91]()

---

## `@midday/website` — Marketing Website

**Location:** `apps/website`  
**Framework:** Next.js 16.2.1 with Turbopack  
**Dev command:** `next dev --turbopack -p 3000` [apps/website/package.json:8]()

The website is the public marketing site. It shares the `@midday/ui` component library and `@midday/app-store` package. It uses `motion` for animations and `next-mdx-remote` for rendering content.

**Key dependency groups:**

| Category | Libraries |
|---|---|
| Content | `next-mdx-remote`, `remark-gfm`, `sugar-high` |
| Analytics | `@openpanel/nextjs` |
| Rate limiting | `@upstash/ratelimit`, `@upstash/redis` |
| AI (website chat) | `@ai-sdk/openai`, `@ai-sdk/react`, `ai` |
| Animation | `motion` |

For detailed documentation, see [Marketing Website](#2.2).

Sources: [apps/website/package.json:13-35]()

---

## `@midday/api` — API Service

**Location:** `apps/api`  
**Framework:** Hono 4.12.9 + `@hono/trpc-server`  
**Dev command:** `turbo dev --filter=@midday/api` [package.json:16]()

The API service is a Bun-native HTTP server exposing both tRPC procedures and REST endpoints. It integrates with Supabase, banking providers (Plaid, Teller, GoCardless), and job queues. It handles caching via Upstash Redis for user data, team permissions, and read-after-write consistency [apps/api/README.md:55-65]().

**Key dependency groups:**

| Category | Libraries |
|---|---|
| HTTP / routing | `hono`, `@hono/zod-openapi`, `@hono/mcp` |
| tRPC | `@trpc/server`, `@hono/trpc-server` |
| AI / MCP | `@ai-sdk/anthropic`, `@ai-sdk/mcp`, `@composio/core` |
| API docs | `@scalar/hono-api-reference` |
| Payments | `stripe`, `@polar-sh/sdk` |
| Job triggering | `@trigger.dev/sdk`, `@midday/jobs` |

For detailed documentation, see [API Service](#2.3).

Sources: [apps/api/package.json:17-75](), [apps/api/README.md:18-21]()

---

## `@midday/desktop` — Desktop Application

**Location:** `apps/desktop`  
**Framework:** Tauri 2 + Vite + React 19  
**Build tool:** Vite + `@vitejs/plugin-react` [apps/desktop/package.json:193-195]()

The desktop application is a Tauri shell that wraps the dashboard. It provides native OS capabilities including deep linking, global shortcuts, and file system access through the Tauri plugin system [apps/desktop/package.json:177-185]().

**Key Tauri plugins used:**

| Plugin | Purpose |
|---|---|
| `@tauri-apps/plugin-deep-link` | Handle custom URL schemes |
| `@tauri-apps/plugin-fs` | Native file system access |
| `@tauri-apps/plugin-global-shortcut` | System-wide keyboard shortcuts |
| `@tauri-apps/plugin-updater` | Auto-updates |

For detailed documentation, see [Desktop Application](#2.5).

Sources: [apps/desktop/package.json:173-197]()

---

## `@midday/jobs` — Worker and Jobs Services

**Location:** `packages/jobs`  
**Framework:** Trigger.dev 4.4.3  
**Dev command:** `turbo jobs --filter=@midday/jobs` [package.json:22]()

The jobs package handles long-running background tasks. It orchestrates complex workflows like document extraction, transaction syncing, and notification delivery. It integrates with AI services (Google Gemini) for transaction categorization and document processing.

**Key tasks handled:**

- Document processing and OCR (`sharp`, `heic-convert`) [packages/jobs/package.json:29-31]()
- Transaction categorization via AI (`@ai-sdk/google`) [packages/jobs/package.json:17]()
- Notification dispatch (`@midday/notifications`) [packages/jobs/package.json:22]()
- Financial exports (`node-xlsx`, `@fast-csv/format`) [packages/jobs/package.json:18-30]()

For detailed documentation, see [Worker and Jobs Services](#2.4).

Sources: [packages/jobs/package.json:1-39]()

---

## Application Dependency Map

**How apps depend on internal workspace packages**

```mermaid
graph LR
  dashboard["@midday/dashboard"]
  website["@midday/website"]
  api["@midday/api"]
  desktop["@midday/desktop"]

  ui["@midday/ui"]
  supabase_pkg["@midday/supabase"]
  jobs["@midday/jobs"]
  db["@midday/db"]
  documents["@midday/documents"]
  email["@midday/email"]
  invoice["@midday/invoice"]
  inbox["@midday/inbox"]
  banking["@midday/banking"]
  trpc_pkg["@midday/trpc"]
  desktop_client["@midday/desktop-client"]

  dashboard --> ui
  dashboard --> supabase_pkg
  dashboard --> trpc_pkg
  dashboard --> documents
  dashboard --> invoice
  dashboard --> inbox
  dashboard --> desktop_client

  website --> ui
  website --> app_store["@midday/app-store"]

  api --> supabase_pkg
  api --> db
  api --> jobs
  api --> documents
  api --> banking
  api --> inbox
  api --> invoice

  desktop --> desktop_client
```

Sources: [apps/dashboard/package.json:25-39](), [apps/website/package.json:16-18](), [apps/api/package.json:29-52](), [apps/desktop/package.json:176-188]()

---

# Page: Dashboard Application

# Dashboard Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/scripts/cancel-all-polar-subscriptions.ts](apps/api/scripts/cancel-all-polar-subscriptions.ts)
- [apps/api/src/__tests__/e2e/rest-api.e2e.test.ts](apps/api/src/__tests__/e2e/rest-api.e2e.test.ts)
- [apps/api/src/rest/routers/webhooks/polar/index.ts](apps/api/src/rest/routers/webhooks/polar/index.ts)
- [apps/api/src/trpc/routers/billing.ts](apps/api/src/trpc/routers/billing.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx)
- [apps/dashboard/src/app/[locale]/layout.tsx](apps/dashboard/src/app/[locale]/layout.tsx)
- [apps/dashboard/src/components/app-sunset-banner.tsx](apps/dashboard/src/components/app-sunset-banner.tsx)
- [apps/dashboard/src/components/chat/chat-input.tsx](apps/dashboard/src/components/chat/chat-input.tsx)
- [apps/dashboard/src/components/chat/chat-invoice-canvas.tsx](apps/dashboard/src/components/chat/chat-invoice-canvas.tsx)
- [apps/dashboard/src/components/chat/chat-messages.tsx](apps/dashboard/src/components/chat/chat-messages.tsx)
- [apps/dashboard/src/components/chat/chat-view.tsx](apps/dashboard/src/components/chat/chat-view.tsx)
- [apps/dashboard/src/components/chat/tool-call-group.tsx](apps/dashboard/src/components/chat/tool-call-group.tsx)
- [apps/dashboard/src/components/desktop-traffic-light.tsx](apps/dashboard/src/components/desktop-traffic-light.tsx)
- [apps/dashboard/src/components/header.tsx](apps/dashboard/src/components/header.tsx)
- [apps/dashboard/src/components/manage-subscription.tsx](apps/dashboard/src/components/manage-subscription.tsx)
- [apps/dashboard/src/components/widgets/header.tsx](apps/dashboard/src/components/widgets/header.tsx)
- [apps/dashboard/src/components/widgets/index.tsx](apps/dashboard/src/components/widgets/index.tsx)
- [apps/dashboard/src/store/chat.ts](apps/dashboard/src/store/chat.ts)
- [apps/dashboard/src/styles/globals.css](apps/dashboard/src/styles/globals.css)
- [apps/website/src/app/docs/content/assistant-mcp.mdx](apps/website/src/app/docs/content/assistant-mcp.mdx)
- [apps/website/src/app/updates/posts/joining-ramp.mdx](apps/website/src/app/updates/posts/joining-ramp.mdx)
- [docs/subscription-cancellation-flow.md](docs/subscription-cancellation-flow.md)
- [packages/db/src/queries/users.ts](packages/db/src/queries/users.ts)

</details>



## Purpose and Scope

The Dashboard Application (`apps/dashboard`) is the primary user-facing web application in the Midday platform. It provides a comprehensive financial management interface where users can manage transactions, process invoices, track time, handle email attachments, and interact with AI-powered features. This application is a Next.js project that integrates deeply with the shared packages and the central API service.

For detailed information on specific subsystems, see:
- **Architecture and Configuration**: [Architecture and Configuration](#2.1.1) — Next.js configuration, Sentry integration, environment variables, and build pipeline.
- **Navigation and Layout**: [Navigation and Layout](#2.1.2) — Sidebar, main menu, user menu, team dropdown, and icon system.
- **Transaction Management System**: [Transaction Management System](#2.1.3) — Transaction DataTable, virtual scrolling, real-time updates, and filtering.
- **Inbox and Document Processing**: [Inbox and Document Processing](#2.1.4) — Inbox UI, document preview, file handling, and AI matching workflow.
- **Invoice Management**: [Invoice Management](#2.1.5) — Invoice creation, PDF generation, auto-saving, and Stripe integration.
- **Charts and Financial Visualization**: [Charts and Financial Visualization](#2.1.6) — Chart components, Recharts integration, and financial widgets.

## Overview

The Dashboard Application is a Next.js application running on port 3001 in development. It serves as the central hub for all user interactions, providing real-time financial data management and AI-powered insights. It is designed to run both as a standard web application and as a specialized view within a desktop environment.

**Key Characteristics:**
- **Framework**: Next.js with App Router.
- **Styling**: Tailwind CSS with global styles defined in `apps/dashboard/src/styles/globals.css` [apps/dashboard/src/styles/globals.css:1-267]().
- **Desktop Integration**: Includes specific CSS overrides and logic for Electron-based desktop environments [apps/dashboard/src/styles/globals.css:96-151]().

Sources: [apps/dashboard/src/styles/globals.css:1-267](), [apps/dashboard/src/app/[locale]/layout.tsx:92-118]()

## High-Level Architecture

The dashboard follows a modular architecture using Next.js App Router layouts to manage global state, UI components like the sidebar and header, and specialized providers.

```mermaid
graph TB
    subgraph "Dashboard Application (apps/dashboard)"
        [RootLayout] --> [AppLayout]
        
        subgraph "Layout System [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx]"
            [AppLayout] --> [Sidebar]
            [AppLayout] --> [Header]
            [AppLayout] --> [GlobalSheetsProvider]
            [AppLayout] --> [GlobalTimerProvider]
            [AppLayout] --> [TimezoneDetector]
        end
        
        subgraph "Core UI Components"
            [Header] --> [UserMenu]
            [Header] --> [NotificationCenter]
            [Header] --> [OpenSearchButton]
            [Sidebar] --> [TeamDropdown]
        end
        
        subgraph "Data Layer"
            [HydrateClient] --> [TRPC_Queries]
            [TRPC_Queries] --> [batchPrefetch]
        end
    end
    
    [AppLayout] --> [FeaturePages]
    [FeaturePages] --> [OverviewView]
    [OverviewView] --> [ChatProvider]
```

Sources: [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:1-63](), [apps/dashboard/src/components/header.tsx:13-36](), [apps/dashboard/src/components/widgets/index.tsx:38-74]()

## Core Features

### 1. Layout and Navigation
The application uses a persistent `Sidebar` and `Header` component. The `Layout` component handles initial data prefetching for the current team, user settings, and global search using `batchPrefetch` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:24-28](). It enforces authentication and onboarding by redirecting users without a `fullName` or `teamId` to `/onboarding` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:41-43]().

### 2. AI Assistant (Ask Midday)
The dashboard features a sophisticated AI chat interface.
- **Chat View**: Managed by `ChatView` and `ChatProvider`, it supports file attachments (PDF/Images) and streaming responses [apps/dashboard/src/components/chat/chat-view.tsx:77-210]().
- **MCP Integration**: Supports Model Context Protocol (MCP) clients like Claude, ChatGPT, and Cursor for extended capabilities [apps/dashboard/src/components/chat/chat-input.tsx:23-30]().
- **Suggestions**: Provides context-aware suggestions for insights, transactions, and invoicing [apps/dashboard/src/components/chat/chat-input.tsx:32-71]().

### 3. Billing and Sunsetting
As Midday joins Ramp, the dashboard includes specific logic for the platform transition.
- **Sunset Banners**: An `AppSunsetBanner` is displayed across the application [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:51]().
- **Billing Changes**: New subscriptions are disabled in the `billingRouter` [apps/api/src/trpc/routers/billing.ts:47-58](). The `Billing` page informs users that accounts remain active without new charges [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx:40-51]().
- **Webhook Handling**: Polar webhooks manage the lifecycle of existing subscriptions, including `subscription.canceled` and `subscription.revoked` [apps/api/src/rest/routers/webhooks/polar/index.ts:93-220]().

## Feature-to-Code Mapping

This diagram bridges system features to specific code entities and components.

```mermaid
graph LR
    subgraph "User Interface"
        "Global Layout" --- [apps/dashboard/src/app/[locale]/layout.tsx]
        "App Header" --- [apps/dashboard/src/components/header.tsx]
        "AI Chat Input" --- [apps/dashboard/src/components/chat/chat-input.tsx]
    end

    subgraph "Business Logic"
        "Billing Router" --- [apps/api/src/trpc/routers/billing.ts]
        "Polar Webhooks" --- [apps/api/src/rest/routers/webhooks/polar/index.ts]
        "Widget Overview" --- [apps/dashboard/src/components/widgets/index.tsx]
    end

    subgraph "State & Data"
        "Server Prefetch" --- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx]
        "Chat State" --- [apps/dashboard/src/components/chat/chat-context.tsx]
    end
```

Sources: [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx](), [apps/dashboard/src/components/chat/chat-input.tsx](), [apps/api/src/trpc/routers/billing.ts](), [apps/api/src/rest/routers/webhooks/polar/index.ts]()

## Development Workflow

### Local Development
The dashboard runs on port 3001. It relies on `Providers` to initialize TRPC clients, analytics, and themes [apps/dashboard/src/app/[locale]/layout.tsx:108-114]().

### Desktop Mode
The application detects if it is running within the desktop app using `isDesktopApp()` [apps/dashboard/src/app/[locale]/layout.tsx:92](). When in desktop mode, specific styles are applied to the `html` element to handle transparency and window borders [apps/dashboard/src/styles/globals.css:96-110]().

Sources: [apps/dashboard/src/app/[locale]/layout.tsx:92-118](), [apps/dashboard/src/styles/globals.css:96-151]()

---

# Page: Architecture and Configuration

# Architecture and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [apps/api/.env-template](apps/api/.env-template)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/src/schemas/bank-connections.ts](apps/api/src/schemas/bank-connections.ts)
- [apps/api/src/trpc/routers/bank-connections.ts](apps/api/src/trpc/routers/bank-connections.ts)
- [apps/dashboard/.env-example](apps/dashboard/.env-example)
- [apps/dashboard/Dockerfile](apps/dashboard/Dockerfile)
- [apps/dashboard/next.config.ts](apps/dashboard/next.config.ts)
- [apps/dashboard/sentry.edge.config.ts](apps/dashboard/sentry.edge.config.ts)
- [apps/dashboard/sentry.server.config.ts](apps/dashboard/sentry.server.config.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx)
- [apps/dashboard/src/app/global-error.tsx](apps/dashboard/src/app/global-error.tsx)
- [apps/dashboard/src/components/add-account-button.tsx](apps/dashboard/src/components/add-account-button.tsx)
- [apps/dashboard/src/components/sheets/global-sheets-provider.tsx](apps/dashboard/src/components/sheets/global-sheets-provider.tsx)
- [apps/dashboard/src/hooks/use-app-oauth.ts](apps/dashboard/src/hooks/use-app-oauth.ts)
- [apps/dashboard/src/instrumentation-client.ts](apps/dashboard/src/instrumentation-client.ts)
- [apps/dashboard/src/instrumentation.ts](apps/dashboard/src/instrumentation.ts)
- [apps/dashboard/src/utils/oauth-message.ts](apps/dashboard/src/utils/oauth-message.ts)
- [apps/worker/Dockerfile](apps/worker/Dockerfile)
- [apps/worker/src/config.ts](apps/worker/src/config.ts)
- [packages/app-store/src/oauth-errors.ts](packages/app-store/src/oauth-errors.ts)
- [packages/cache/package.json](packages/cache/package.json)
- [packages/cache/src/redis-client.ts](packages/cache/src/redis-client.ts)
- [packages/cache/src/shared-redis.ts](packages/cache/src/shared-redis.ts)
- [packages/db/src/queries/bank-connections.ts](packages/db/src/queries/bank-connections.ts)
- [packages/logger/package.json](packages/logger/package.json)

</details>



This document describes the architectural setup and configuration of the **Dashboard Application** (running on port 3001), including Next.js configuration, runtime environments, error monitoring, environment variables, and deployment pipeline. The Dashboard is the primary user-facing Next.js application in the Midday monorepo.

For information about the API backend configuration, see [API Service](#2.3). For database configuration and connection management, see [Database Architecture](#3.2). For deployment infrastructure details, see [CI/CD and Deployment](#5.1).

## Next.js Application Architecture

The Dashboard application is built on Next.js 15 using the App Router architecture with multiple runtime targets. The application supports three execution contexts: Node.js server runtime, Edge runtime (for middleware), and client-side browser execution.

### Runtime Distribution

```mermaid
graph TB
    subgraph "Browser Runtime"
        ClientPages["Client Components<br/>page.tsx with 'use client'"]
        ClientSentry["Sentry Client SDK<br/>instrumentation-client.ts"]
        ReactQuery["TanStack Query<br/>Client-side data fetching"]
    end
    
    subgraph "Node.js Server Runtime"
        ServerComponents["Server Components<br/>page.tsx (default)"]
        ServerSentry["Sentry Server SDK<br/>sentry.server.config.ts"]
        ServerActions["Server Actions<br/>Encrypted with NEXT_SERVER_ACTIONS_ENCRYPTION_KEY"]
        TRPC["tRPC Client<br/>Server-side queries"]
    end
    
    subgraph "Edge Runtime"
        Middleware["middleware.ts<br/>Session validation"]
        EdgeSentry["Sentry Edge SDK<br/>sentry.edge.config.ts"]
        JWTValidation["Supabase JWT validation<br/>Session refresh"]
    end
    
    subgraph "Instrumentation Layer"
        InstrumentationTS["instrumentation.ts<br/>Runtime detector"]
    end
    
    InstrumentationTS -->|"NEXT_RUNTIME === 'nodejs'"| ServerSentry
    InstrumentationTS -->|"NEXT_RUNTIME === 'edge'"| EdgeSentry
    
    ClientPages --> ClientSentry
    ServerComponents --> ServerSentry
    Middleware --> EdgeSentry
    
    ServerComponents --> TRPC
    ClientPages --> ReactQuery
    
    Middleware --> JWTValidation
    ServerActions -.requires identical key across replicas.-> ServerActions
```

**Sources:** [apps/dashboard/src/instrumentation.ts:1-14](), [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/instrumentation-client.ts:1-26]()

The Next.js instrumentation system detects the runtime environment and initializes the appropriate Sentry SDK. The `instrumentation.ts` file conditionally imports server or edge configuration based on the `NEXT_RUNTIME` environment variable [apps/dashboard/src/instrumentation.ts:4-10]().

### Critical Configuration: Server Actions Encryption

The Dashboard application uses Next.js Server Actions extensively for mutations. A critical requirement for multi-region deployments is that the `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` environment variable must be **identical across all replicas and regions**. This prevents "Failed to find Server Action" errors when a request is handled by a different replica than the one that rendered the page [apps/dashboard/.env-example:84-87]().

In the Docker build process, this key is passed as a build argument and exported as an environment variable to ensure consistency [apps/dashboard/Dockerfile:57-59]().

## Next.js Build Configuration

The `next.config.ts` file defines several critical optimizations for the Dashboard application:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Build ID** | `generateBuildId: () => process.env.GIT_COMMIT_SHA` | Ensures all multi-region replicas share the same ID to prevent Server Action errors. |
| **Output Mode** | `output: "standalone"` | Produces a minimal production build containing only necessary files [apps/dashboard/Dockerfile:87](). |
| **Package Optimization** | `optimizePackageImports` | Reduces bundle size for libraries like `lucide-react`, `recharts`, and `framer-motion`. |
| **Transpilation** | `transpilePackages` | Transpiles shared monorepo packages like `@midday/ui` and `@midday/api`. |
| **Security Headers** | `X-Frame-Options: DENY` | Prevents clickjacking attacks by blocking iframe embedding. |

### Image Optimization
The application uses a custom image loader which interfaces with a dedicated `image-loader.ts`. Remote patterns are configured to allow images from various hostnames, specifically supporting banking institution logos via R2 and Logo.dev [apps/api/.env-template:34-41]().

**Sources:** [apps/dashboard/Dockerfile:87-89](), [apps/api/.env-template:34-41]()

## Sentry Integration Architecture

The Dashboard implements a sophisticated error tracking system with Sentry SDKs for three runtime environments: client, server, and edge. Each runtime has distinct configuration optimized for its execution context.

### Multi-Runtime Sentry Configuration

```mermaid
graph LR
    subgraph "Initialization Flow"
        NextStart["Next.js Starts"]
        Instrumentation["instrumentation.ts<br/>Runtime detection"]
    end
    
    subgraph "Server Runtime"
        ServerConfig["sentry.server.config.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>enableLogs: true"]
        ServerCapture["captureException()<br/>captureRequestError()"]
    end
    
    subgraph "Edge Runtime"
        EdgeConfig["sentry.edge.config.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>enableLogs: true"]
        EdgeCapture["Middleware errors"]
    end
    
    subgraph "Client Runtime"
        ClientConfig["instrumentation-client.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>replaysSessionSampleRate: 0.1<br/>replaysOnErrorSampleRate: 1.0"]
        ClientCapture["captureException()"]
    end
    
    NextStart --> Instrumentation
    
    Instrumentation -->|"process.env.NEXT_RUNTIME === 'nodejs'"| ServerConfig
    Instrumentation -->|"process.env.NEXT_RUNTIME === 'edge'"| EdgeConfig
    Instrumentation -->|"Browser bundle"| ClientConfig
    
    ServerConfig --> ServerCapture
    EdgeConfig --> EdgeCapture
    ClientConfig --> ClientCapture
```

**Sources:** [apps/dashboard/src/instrumentation.ts:1-14](), [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/instrumentation-client.ts:1-26]()

### Sentry Configuration Parameters

All three Sentry configurations share common settings but with runtime-specific optimizations:

**Common Configuration:**
- `dsn`: `process.env.NEXT_PUBLIC_SENTRY_DSN` - Project identifier [apps/dashboard/sentry.server.config.ts:8]().
- `environment`: `process.env.NODE_ENV` - Typically "production" or "development" [apps/dashboard/sentry.server.config.ts:9]().
- `enabled`: Only active in production (`process.env.NODE_ENV === "production"`) [apps/dashboard/sentry.server.config.ts:10]().
- `tracesSampleRate`: `0.1` (10% of transactions) - Reduces quota consumption [apps/dashboard/sentry.server.config.ts:13]().
- `enableLogs`: `true` - Captures console logs [apps/dashboard/sentry.server.config.ts:16]().

**Sources:** [apps/dashboard/sentry.server.config.ts:7-20](), [apps/dashboard/sentry.edge.config.ts:8-21](), [apps/dashboard/src/instrumentation-client.ts:7-23]()

## Error Handling Hierarchy

The Dashboard implements a two-tier error boundary system: a global error boundary for catastrophic failures and scoped error boundaries for layout-specific errors.

### Error Boundary Architecture

```mermaid
graph TB
    subgraph "Application Root"
        RootLayout["app/layout.tsx<br/>Root layout wrapper"]
    end
    
    subgraph "Global Error Boundary"
        GlobalError["app/global-error.tsx<br/>Catches unhandled errors<br/>Full-page replacement"]
        GlobalSentry["Sentry.captureException()<br/>Production only"]
        GlobalUI["Error UI:<br/>- Error message<br/>- Support email<br/>- Error ID<br/>- Reload button"]
    end
    
    subgraph "Scoped Error Boundary"
        ScopedError["app/[locale]/(app)/(sidebar)/error.tsx<br/>Catches layout-scoped errors<br/>Preserves sidebar/header"]
        ScopedSentry["Sentry.captureException()<br/>Production only"]
        ScopedUI["Error UI:<br/>- Error message<br/>- Support email<br/>- Error ID<br/>- Reset button"]
    end
    
    RootLayout -->|"Unhandled error"| GlobalError
    GlobalError --> GlobalSentry
    GlobalError --> GlobalUI
    
    RootLayout -->|"Layout-scoped error"| ScopedError
    ScopedError --> ScopedSentry
    ScopedError --> ScopedUI
```

**Sources:** [apps/dashboard/src/app/global-error.tsx:1-55](), [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx:1-55]()

### Global Error Boundary

The global error boundary at `app/global-error.tsx` is a special Next.js file that catches errors not handled by other error boundaries. It **replaces the entire application**, including the root layout [apps/dashboard/src/app/global-error.tsx:9-54]().

**Key Characteristics:**
- Receives `error: Error & { digest?: string }` prop [apps/dashboard/src/app/global-error.tsx:12]().
- Manually sets `<html>` and `<body>` tags with theme (`className="dark"`) [apps/dashboard/src/app/global-error.tsx:23-24]().
- Calls `Sentry.captureException(error)` in production via dynamic import [apps/dashboard/src/app/global-error.tsx:15-19]().
- Displays `error.digest` (Next.js-generated error ID) for debugging [apps/dashboard/src/app/global-error.tsx:38]().
- Provides reload button (`window.location.reload()`) [apps/dashboard/src/app/global-error.tsx:43]().

**Sources:** [apps/dashboard/src/app/global-error.tsx:1-55]()

## Caching and Redis Configuration

Midday uses a centralized Redis-based caching strategy via the `@midday/cache` package. This is used for session data, team permissions, and bank connection metadata.

### Redis Client Architecture

```mermaid
graph TD
    subgraph "Shared Redis Layer"
        SRC["shared-redis.ts<br/>getSharedRedisClient()"]
        Client["Bun RedisClient<br/>autoReconnect: true"]
        KeepAlive["startKeepalive()<br/>PING every 5s"]
    end

    subgraph "Cache Implementation"
        RC["redis-client.ts<br/>class RedisCache"]
        Methods["get(), set(), delete()"]
        Timeouts["withTimeout()<br/>1500ms limit"]
    end

    SRC --> Client
    RC --> SRC
    Methods --> Timeouts
    Timeouts --> Client
```

**Sources:** [packages/cache/src/shared-redis.ts:165-202](), [packages/cache/src/redis-client.ts:30-38]()

The Redis implementation uses the Bun `RedisClient` with self-healing capabilities. If a connection is lost for more than 15 seconds (`MAX_DISCONNECT_MS`), the client is automatically destroyed and recreated [packages/cache/src/shared-redis.ts:174-195](). The `RedisCache` class wraps these operations with a 1500ms timeout to ensure application responsiveness even during Redis latency spikes [packages/cache/src/redis-client.ts:6-28]().

## Build Pipeline and Optimization

The Dashboard build is optimized for performance and resource efficiency using TurboRepo and multi-stage Docker builds.

### Docker Build Pipeline

The Dashboard uses a 4-stage Dockerfile to produce a minimal production image [apps/dashboard/Dockerfile:1-103]():

1.  **Base**: Uses `oven/bun:1.3.10` [apps/dashboard/Dockerfile:2]().
2.  **Builder**: Runs `turbo prune @midday/dashboard --docker` to create a subset of the monorepo containing only the dashboard's dependencies [apps/dashboard/Dockerfile:14]().
3.  **Installer**: Installs CA certificates for Sentry CLI [apps/dashboard/Dockerfile:21](), runs `bun install` [apps/dashboard/Dockerfile:28](), and executes `turbo run build` [apps/dashboard/Dockerfile:73]().
4.  **Runner**: Copies the Next.js standalone output and static assets [apps/dashboard/Dockerfile:87-89](). It uses a custom `entrypoint.sh` to handle Git SHA and Sentry release stamping [apps/dashboard/Dockerfile:94-101]().

### Build-Time Optimizations
- **Sentry Source Maps**: Source maps are uploaded during build time using `SENTRY_AUTH_TOKEN`, `SENTRY_ORG`, and `SENTRY_PROJECT` build arguments [apps/dashboard/Dockerfile:52-54]().
- **Git SHA Stamping**: The build process captures the `GIT_COMMIT_SHA` and uses it as the `SENTRY_RELEASE` identifier [apps/dashboard/Dockerfile:70-72]().
- **Standalone Mode**: Next.js is built in standalone mode to minimize the final image size [apps/dashboard/Dockerfile:87]().

**Sources:** [apps/dashboard/Dockerfile:1-103]()

## Environment Variables and Build Args

The Dashboard requires several build-time arguments (prefixed with `NEXT_PUBLIC_`) to be baked into the client bundle during the Docker build [apps/dashboard/Dockerfile:34-50]():

| Argument | Description |
|----------|-------------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project endpoint [apps/dashboard/.env-example:2]() |
| `NEXT_PUBLIC_API_URL` | Backend Hono API endpoint [apps/dashboard/.env-example:6]() |
| `NEXT_PUBLIC_SENTRY_DSN` | Sentry DSN for error tracking [apps/dashboard/.env-example:63]() |
| `NEXT_PUBLIC_PLAID_ENVIRONMENT` | Plaid environment (sandbox/production) [apps/dashboard/.env-example:27]() |
| `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY` | Stripe key for client-side payments [apps/dashboard/.env-example:79]() |

**Sources:** [apps/dashboard/Dockerfile:34-50](), [apps/dashboard/.env-example:1-92]()

---

# Page: Navigation and Layout

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/scripts/cancel-all-polar-subscriptions.ts](apps/api/scripts/cancel-all-polar-subscriptions.ts)
- [apps/api/src/rest/routers/webhooks/polar/index.ts](apps/api/src/rest/routers/webhooks/polar/index.ts)
- [apps/api/src/trpc/routers/billing.ts](apps/api/src/trpc/routers/billing.ts)
- [apps/dashboard/public/assets/setup-animation-dark.json](apps/dashboard/public/assets/setup-animation-dark.json)
- [apps/dashboard/src/actions/revalidate-action.ts](apps/dashboard/src/actions/revalidate-action.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/billing/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/upgrade/page.tsx)
- [apps/dashboard/src/components/app-sunset-banner.tsx](apps/dashboard/src/components/app-sunset-banner.tsx)
- [apps/dashboard/src/components/delete-account.tsx](apps/dashboard/src/components/delete-account.tsx)
- [apps/dashboard/src/components/delete-team.tsx](apps/dashboard/src/components/delete-team.tsx)
- [apps/dashboard/src/components/display-name.tsx](apps/dashboard/src/components/display-name.tsx)
- [apps/dashboard/src/components/loading-transactions-event.tsx](apps/dashboard/src/components/loading-transactions-event.tsx)
- [apps/dashboard/src/components/main-menu.tsx](apps/dashboard/src/components/main-menu.tsx)
- [apps/dashboard/src/components/manage-subscription.tsx](apps/dashboard/src/components/manage-subscription.tsx)
- [apps/dashboard/src/components/secondary-menu.tsx](apps/dashboard/src/components/secondary-menu.tsx)
- [apps/dashboard/src/components/sidebar.tsx](apps/dashboard/src/components/sidebar.tsx)
- [apps/dashboard/src/components/tables/select-team/table.tsx](apps/dashboard/src/components/tables/select-team/table.tsx)
- [apps/dashboard/src/components/tables/teams/table.tsx](apps/dashboard/src/components/tables/teams/table.tsx)
- [apps/dashboard/src/components/team-dropdown.tsx](apps/dashboard/src/components/team-dropdown.tsx)
- [apps/dashboard/src/components/team-members.tsx](apps/dashboard/src/components/team-members.tsx)
- [apps/dashboard/src/components/user-menu.tsx](apps/dashboard/src/components/user-menu.tsx)
- [apps/website/src/app/updates/posts/joining-ramp.mdx](apps/website/src/app/updates/posts/joining-ramp.mdx)
- [docs/subscription-cancellation-flow.md](docs/subscription-cancellation-flow.md)
- [packages/db/src/queries/users.ts](packages/db/src/queries/users.ts)
- [packages/ui/src/components/icons.tsx](packages/ui/src/components/icons.tsx)

</details>



This page documents the application shell components for the Midday dashboard: the `Sidebar`, `MainMenu`, `UserMenu`, `TeamDropdown`, `SecondaryMenu`, and the `Icons` registry that serves them all. These components together form the persistent frame around every authenticated page.

For information on authentication and route protection, see [3.1 Authentication and Session Management]().

---

## Application Shell Overview

The dashboard layout is defined in `apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx`. It provides a structured environment for authenticated users, including data prefetching and onboarding enforcement.

### Layout Composition
The layout consists of several persistent regions:
- **Sidebar**: Left-aligned navigation containing the logo, `MainMenu`, and `TeamDropdown` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:48]().
- **Header**: Top-aligned bar containing the search trigger, notifications, and `UserMenu` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:52]().
- **Content Area**: Centered content region with responsive padding (`px-4 md:px-8`) [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:53-54]().
- **Global Providers**: Includes `GlobalSheetsProvider`, `GlobalTimerProvider`, and `ExportStatus` tracking [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:56-58]().

### Data Prefetching and Guards
Before rendering, the layout performs a `batchPrefetch` for current team data, invoice settings, and global search options [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:24-28](). It also enforces authentication and onboarding status; if a user lacks a `fullName` or `teamId`, they are redirected to the onboarding flow [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:41-43]().

**Component Composition Diagram**

```mermaid
graph TD
  Layout["Layout (sidebar/layout.tsx)"]
  Sidebar["Sidebar (sidebar.tsx)"]
  Header["Header (header.tsx)"]
  MainMenu["MainMenu (main-menu.tsx)"]
  TeamDropdown["TeamDropdown (team-dropdown.tsx)"]
  UserMenu["UserMenu (user-menu.tsx)"]
  GlobalSheets["GlobalSheetsProvider"]
  ExportStatus["ExportStatus"]
  
  Layout --> Sidebar
  Layout --> Header
  Layout --> GlobalSheets
  Layout --> ExportStatus
  
  Sidebar --> MainMenu
  Sidebar --> TeamDropdown
  Header --> UserMenu
  Layout --> PageContent["Page Content (children)"]
```

Sources: [apps/dashboard/src/app/[locale]/(app)/(sidebar)/layout.tsx:16-63](), [apps/dashboard/src/components/sidebar.tsx:26-59]()

---

## Sidebar

The `Sidebar` is a client component that manages its own expand/collapse state.

### Expand / Collapse Behavior
The sidebar expands and collapses via hover events (`onMouseEnter` and `onMouseLeave`) [apps/dashboard/src/components/sidebar.tsx:36-37](). Width transitions between `w-[70px]` (collapsed) and `w-[240px]` (expanded) using a `cubic-bezier` ease over 200ms [apps/dashboard/src/components/sidebar.tsx:32-34](). The `isExpanded` state is passed down to `MainMenu` and `TeamDropdown` so they can adjust their visual density.

**State and Layout Diagram**

```mermaid
stateDiagram-v2
  [*] --> Collapsed: default
  Collapsed --> Expanded: onMouseEnter
  Expanded --> Collapsed: onMouseLeave

  state Collapsed {
    width: "70px"
    label: "Icons only"
  }
  state Expanded {
    width: "240px"
    label: "Icons + Labels + Chevrons"
  }
```

Sources: [apps/dashboard/src/components/sidebar.tsx:27-59](), [apps/dashboard/src/components/main-menu.tsx:202-216]()

---

## MainMenu

The `MainMenu` component handles the primary navigation links. It uses a defined list of `items` mapping paths to names and optional child routes [apps/dashboard/src/components/main-menu.tsx:22-97]().

### Navigation Structure
| Path | Name | Icon | Sub-navigation (Children) |
|---|---|---|---|
| `/` | Overview | `Icons.Overview` | — |
| `/reports` | Reports | `Icons.Monitoring` | — |
| `/transactions` | Transactions | `Icons.Transactions` | Categories, Connect bank, Import, Create new |
| `/inbox` | Inbox | `Icons.Inbox2` | Settings |
| `/invoices` | Invoices | `Icons.Invoice` | Products, Create new |
| `/tracker` | Tracker | `Icons.Tracker` | Create new |
| `/customers` | Customers | `Icons.Customers` | Create new |
| `/vault` | Vault | `Icons.Vault` | — |
| `/apps` | Apps | `Icons.Apps` | All, Installed |
| `/settings` | Settings | `Icons.Settings` | General, Billing, Bank Connections, Members, Notifications, Developer |

### Item Expansion and Staggering
Sub-navigation items (rendered via `ChildItem`) are only visible when the sidebar is expanded and the specific parent item is toggled [apps/dashboard/src/components/main-menu.tsx:182](). Child items animate in with a staggered `transitionDelay` based on their index to create a smooth entrance effect [apps/dashboard/src/components/main-menu.tsx:148-151]().

Sources: [apps/dashboard/src/components/main-menu.tsx:9-97](), [apps/dashboard/src/components/main-menu.tsx:112-167]()

---

## Icons Registry

The icon system is centralized in `packages/ui/src/components/icons.tsx`. It provides a consistent `SVGIcon` wrapper that handles standard properties like `size`, `stroke`, and `viewBox` [packages/ui/src/components/icons.tsx:124-152]().

### Icon Mapping
The registry uses a mix of custom SVGs (like the Midday Logo) and icons from `react-icons/md` (Material Design) [packages/ui/src/components/icons.tsx:4-109]().

**Natural Language to Code Entity (Icons)**
| Concept | Code Entity (`Icons` key) | Source Entity |
|---|---|---|
| Platform Logo | `Icons.Logo` | Custom Path [packages/ui/src/components/icons.tsx:163-173]() |
| Small Logo | `Icons.LogoSmall` | Custom Path [packages/ui/src/components/icons.tsx:155-162]() |
| Account Balance | `MdOutlineAccountBalance` | `react-icons/md` [packages/ui/src/components/icons.tsx:30]() |
| Pie Chart | `MdOutlinePieChart` | `react-icons/md` [packages/ui/src/components/icons.tsx:76]() |
| GitHub | `FiGithub` | `react-icons/fi` [packages/ui/src/components/icons.tsx:2]() |

Sources: [packages/ui/src/components/icons.tsx:154-173](), [apps/dashboard/src/components/main-menu.tsx:9-20]()

---

## TeamDropdown

Located at the bottom of the sidebar, the `TeamDropdown` allows users to switch between different team contexts.

### Data and Switching Logic
- **Current User**: Fetched via `useUserQuery` [apps/dashboard/src/components/team-dropdown.tsx:45]().
- **Team List**: Fetched via `trpc.team.list` [apps/dashboard/src/components/team-dropdown.tsx:66-68]().
- **Switching**: Triggered by `changeTeamMutation` using `trpc.user.switchTeam` [apps/dashboard/src/components/team-dropdown.tsx:56-64]().
- **Revalidation**: After a team switch, `revalidateAfterTeamChange` (server action) is called to refresh the UI and clear stale data [apps/dashboard/src/components/team-dropdown.tsx:61]().

### Visual Feedback
The component uses `framer-motion` to animate the stack of team avatars. When `isActive` is true, the avatars expand vertically into a selectable list [apps/dashboard/src/components/team-dropdown.tsx:120-165](). It also includes an "Add" button to navigate to `/onboarding` for creating new teams [apps/dashboard/src/components/team-dropdown.tsx:133-142]().

Sources: [apps/dashboard/src/components/team-dropdown.tsx:43-112](), [apps/dashboard/src/actions/revalidate-action.ts]()

---

## UserMenu

The `UserMenu` provides access to personal account settings and global application features.

### Features and Integrations
- **Account Links**: Links to `/account`, `/account/support`, and `/account/teams` [apps/dashboard/src/components/user-menu.tsx:72-83]().
- **App Store Integration**: Displays logos for connected Model Context Protocol (MCP) apps (ChatGPT, Claude, Gemini, Cursor) [apps/dashboard/src/components/user-menu.tsx:88-113]().
- **Desktop Client**: Includes a link to download the Mac app if the user is currently in a web browser, detected via `isDesktopApp()` [apps/dashboard/src/components/user-menu.tsx:115-135]().
- **Theme Switching**: Integrates the `ThemeSwitch` component for light/dark mode toggling [apps/dashboard/src/components/user-menu.tsx:140]().

**UserMenu Data Flow**

```mermaid
flowchart LR
  UserQuery["useUserQuery (hook)"] --> UserMenu["UserMenu Component"]
  UserMenu --> Avatar["Avatar (AvatarImageNext)"]
  UserMenu --> SignOut["SignOut Component"]
  UserMenu --> ThemeSwitch["ThemeSwitch Component"]
  
  subgraph DataEntities ["Code Entities"]
    UserQuery -- "fullName, email, avatarUrl" --> UserMenu
  end
```

Sources: [apps/dashboard/src/components/user-menu.tsx:30-155](), [apps/dashboard/src/hooks/use-user.ts]()

---

## SecondaryMenu

The `SecondaryMenu` component provides horizontal sub-navigation within specific dashboard sections (e.g., Settings or Invoices). It takes an array of `items` containing `path` and `label` [apps/dashboard/src/components/secondary-menu.tsx:7-14](). It highlights the active link by comparing the `pathname` from `usePathname()` with the item's path [apps/dashboard/src/components/secondary-menu.tsx:29-31]().

Sources: [apps/dashboard/src/components/secondary-menu.tsx:16-39]()

---

# Page: Transaction Management System

# Transaction Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/schemas/transaction-categories.ts](apps/api/src/schemas/transaction-categories.ts)
- [apps/api/src/trpc/routers/transaction-categories.ts](apps/api/src/trpc/routers/transaction-categories.ts)
- [apps/dashboard/src/actions/ai/get-tax-rate.ts](apps/dashboard/src/actions/ai/get-tax-rate.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/transactions/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/transactions/page.tsx)
- [apps/dashboard/src/components/add-transactions.tsx](apps/dashboard/src/components/add-transactions.tsx)
- [apps/dashboard/src/components/amount-range.tsx](apps/dashboard/src/components/amount-range.tsx)
- [apps/dashboard/src/components/assign-user.tsx](apps/dashboard/src/components/assign-user.tsx)
- [apps/dashboard/src/components/attachment-item.tsx](apps/dashboard/src/components/attachment-item.tsx)
- [apps/dashboard/src/components/bulk-actions.tsx](apps/dashboard/src/components/bulk-actions.tsx)
- [apps/dashboard/src/components/filter-list.tsx](apps/dashboard/src/components/filter-list.tsx)
- [apps/dashboard/src/components/forms/category-edit-form.tsx](apps/dashboard/src/components/forms/category-edit-form.tsx)
- [apps/dashboard/src/components/forms/category-form.tsx](apps/dashboard/src/components/forms/category-form.tsx)
- [apps/dashboard/src/components/forms/transaction-create-form.tsx](apps/dashboard/src/components/forms/transaction-create-form.tsx)
- [apps/dashboard/src/components/forms/transaction-edit-form.tsx](apps/dashboard/src/components/forms/transaction-edit-form.tsx)
- [apps/dashboard/src/components/inbox/inbox-status.tsx](apps/dashboard/src/components/inbox/inbox-status.tsx)
- [apps/dashboard/src/components/invoice-search-filter.tsx](apps/dashboard/src/components/invoice-search-filter.tsx)
- [apps/dashboard/src/components/note.tsx](apps/dashboard/src/components/note.tsx)
- [apps/dashboard/src/components/select-category.tsx](apps/dashboard/src/components/select-category.tsx)
- [apps/dashboard/src/components/suggested-match.tsx](apps/dashboard/src/components/suggested-match.tsx)
- [apps/dashboard/src/components/tables/transactions/columns.tsx](apps/dashboard/src/components/tables/transactions/columns.tsx)
- [apps/dashboard/src/components/tables/transactions/data-table-header.tsx](apps/dashboard/src/components/tables/transactions/data-table-header.tsx)
- [apps/dashboard/src/components/tables/transactions/data-table.tsx](apps/dashboard/src/components/tables/transactions/data-table.tsx)
- [apps/dashboard/src/components/tables/transactions/export-bar.tsx](apps/dashboard/src/components/tables/transactions/export-bar.tsx)
- [apps/dashboard/src/components/tables/transactions/loading.tsx](apps/dashboard/src/components/tables/transactions/loading.tsx)
- [apps/dashboard/src/components/tax-rate-assistant.tsx](apps/dashboard/src/components/tax-rate-assistant.tsx)
- [apps/dashboard/src/components/tax-rate-input.tsx](apps/dashboard/src/components/tax-rate-input.tsx)
- [apps/dashboard/src/components/tracker-search-filter.tsx](apps/dashboard/src/components/tracker-search-filter.tsx)
- [apps/dashboard/src/components/transaction-attachments.tsx](apps/dashboard/src/components/transaction-attachments.tsx)
- [apps/dashboard/src/components/transaction-bank-account.tsx](apps/dashboard/src/components/transaction-bank-account.tsx)
- [apps/dashboard/src/components/transaction-details.tsx](apps/dashboard/src/components/transaction-details.tsx)
- [apps/dashboard/src/components/transaction-shortcuts.tsx](apps/dashboard/src/components/transaction-shortcuts.tsx)
- [apps/dashboard/src/components/transaction-status.tsx](apps/dashboard/src/components/transaction-status.tsx)
- [apps/dashboard/src/components/transactions-search-filter.tsx](apps/dashboard/src/components/transactions-search-filter.tsx)
- [apps/dashboard/src/components/unified-app.tsx](apps/dashboard/src/components/unified-app.tsx)
- [apps/dashboard/src/components/vault/vault-search-filter.tsx](apps/dashboard/src/components/vault/vault-search-filter.tsx)
- [apps/dashboard/src/hooks/use-transaction-params.ts](apps/dashboard/src/hooks/use-transaction-params.ts)
- [apps/dashboard/src/store/transactions.ts](apps/dashboard/src/store/transactions.ts)
- [docs/README.md](docs/README.md)
- [docs/inbox-matching.md](docs/inbox-matching.md)
- [packages/categories/src/tax-rates/index.ts](packages/categories/src/tax-rates/index.ts)
- [packages/db/src/queries/transaction-categories.ts](packages/db/src/queries/transaction-categories.ts)
- [packages/ui/src/components/combobox.tsx](packages/ui/src/components/combobox.tsx)
- [packages/ui/src/components/slider.tsx](packages/ui/src/components/slider.tsx)
- [packages/ui/src/components/switch.tsx](packages/ui/src/components/switch.tsx)

</details>



## Purpose and Scope

This document describes the Transaction Management System, which handles the display, manipulation, and categorization of financial transactions in the Midday dashboard. The system provides a comprehensive interface for viewing transaction details, bulk operations, filtering, sorting, and AI-powered categorization.

For information about transaction synchronization from banking providers, see [Banking Integration System (3.5)](). For document-to-transaction matching, see [Inbox and Document Processing (2.1.4)]().

---

## Transaction Data Model

### Database Schema

The `transactions` table stores all financial transaction data with the following key structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique transaction identifier |
| `internal_id` | string | Team-scoped unique identifier (`{teamId}_{providerId}`) |
| `team_id` | string | Team ownership reference |
| `bank_account_id` | string | Associated bank account |
| `name` | string | Transaction description/name |
| `description` | string | Additional transaction details |
| `amount` | number | Transaction amount |
| `currency` | string | Currency code (USD, EUR, etc.) |
| `date` | string | Transaction date |
| `status` | enum | `pending`, `posted`, `completed`, `excluded`, `archived` |
| `method` | enum | `card_purchase`, `transfer`, `payment`, `ach`, etc. |
| `category_slug` | string | Category reference |
| `assigned_id` | string | Assigned user reference |
| `manual` | boolean | Manually created vs bank-synced |
| `internal` | boolean | Excluded from analytics (internal transfers) |
| `recurring` | boolean | Marked as recurring transaction |
| `frequency` | enum | `weekly`, `monthly`, `annually` |
| `note` | string | User notes |
| `enrichment_completed` | boolean | AI enrichment completion flag |

**Sources:** [packages/db/src/schema.ts:504-635]() (Note: Reference based on typical schema patterns in Midday)

### Transaction Relationships

```mermaid
erDiagram
    "transactions" ||--o| "transaction_categories" : "categorized_by"
    "transactions" ||--o| "bank_accounts" : "belongs_to"
    "transactions" ||--o| "users" : "assigned_to"
    "transactions" ||--o{ "transaction_tags" : "has"
    "transactions" ||--o{ "transaction_attachments" : "has"
    "transactions" ||--o| "inbox" : "matched_with"
    
    "transactions" {
        string id PK
        string team_id FK
        string bank_account_id FK
        string category_slug FK
        string assigned_id FK
        number amount
        string currency
        string date
        string status
        boolean enrichment_completed
    }
    
    "transaction_categories" {
        string id PK
        string slug UK
        string name
        string color
    }
    
    "transaction_tags" {
        string transaction_id FK
        string tag_id FK
    }
    
    "transaction_attachments" {
        string id PK
        string transaction_id FK
        string path
    }
```

**Sources:** [apps/dashboard/src/components/tables/transactions/columns.tsx:30-30](), [apps/dashboard/src/components/transaction-details.tsx:39-40](), [apps/dashboard/src/components/select-category.tsx:23-48]()

---

## Component Architecture

### File Structure and Dependencies

```mermaid
graph TB
    subgraph "Transaction Table System"
        DataTable["DataTable<br/>data-table.tsx<br/>Main component"]
        Header["DataTableHeader<br/>data-table-header.tsx<br/>Sortable columns"]
        Columns["columns<br/>columns.tsx<br/>Column definitions"]
        VirtualRow["VirtualRow<br/>core/virtual-row.tsx<br/>Virtualized rows"]
        BulkEditBar["BulkEditBar<br/>bulk-edit-bar.tsx"]
        ExportBar["ExportBar<br/>export-bar.tsx"]
    end
    
    subgraph "State Management Hooks"
        TransactionsStore["useTransactionsStore<br/>store/transactions.ts<br/>Zustand store"]
        TransactionParams["useTransactionParams<br/>hooks/use-transaction-params.ts<br/>URL state"]
        FilterParams["useTransactionFilterParamsWithPersistence<br/>hooks/use-transaction-filter-params-with-persistence.ts"]
        TableSettings["useTableSettings<br/>hooks/use-table-settings.ts<br/>Column state"]
    end
    
    subgraph "Performance Hooks"
        Virtualizer["useVirtualizer<br/>@tanstack/react-virtual<br/>Row virtualization"]
        InfiniteScroll["useInfiniteScroll<br/>hooks/use-infinite-scroll.ts<br/>Load more trigger"]
        Realtime["useRealtime<br/>hooks/use-realtime.ts<br/>Supabase subscriptions"]
    end
    
    subgraph "Detail Panel"
        TransactionDetails["TransactionDetails<br/>transaction-details.tsx"]
        SelectCategory["SelectCategory<br/>select-category.tsx"]
        InlineCategory["InlineSelectCategory<br/>inline-select-category.tsx"]
        InlineTags["InlineSelectTags<br/>inline-select-tags.tsx"]
        InlineAssign["InlineAssignUser<br/>inline-assign-user.tsx"]
    end
    
    DataTable --> Header
    DataTable --> Columns
    DataTable --> VirtualRow
    DataTable --> BulkEditBar
    DataTable --> ExportBar
    
    DataTable --> TransactionsStore
    DataTable --> TransactionParams
    DataTable --> FilterParams
    DataTable --> TableSettings
    
    DataTable --> Virtualizer
    DataTable --> InfiniteScroll
    DataTable --> Realtime
    
    Columns --> InlineCategory
    Columns --> InlineTags
    Columns --> InlineAssign
    
    TransactionDetails --> SelectCategory
```

**Sources:** [apps/dashboard/src/components/tables/transactions/data-table.tsx:23-51](), [apps/dashboard/src/components/transaction-details.tsx:43-568]()

### Query and Mutation Architecture

```mermaid
flowchart TB
    subgraph "Components"
        DataTable["DataTable<br/>data-table.tsx<br/>useSuspenseInfiniteQuery"]
        TransactionDetails["TransactionDetails<br/>transaction-details.tsx<br/>useQuery"]
    end
    
    subgraph "Custom Hooks"
        UpdateCategoryHook["useUpdateTransactionCategory<br/>use-update-transaction-category.ts"]
        InvalidateHook["useInvalidateTransactionQueries<br/>use-invalidate-transaction-queries.ts"]
    end
    
    subgraph "tRPC Routes"
        GetInfinite["transactions.get<br/>infiniteQueryOptions"]
        GetById["transactions.getById<br/>queryOptions"]
        Update["transactions.update<br/>mutationOptions"]
        DeleteMany["transactions.deleteMany<br/>mutationOptions"]
    end
    
    subgraph "Cache & DB"
        QueryClient["@tanstack/react-query<br/>QueryClient"]
        PostgreSQL[("PostgreSQL<br/>transactions table")]
    end
    
    DataTable --> GetInfinite
    DataTable --> Update
    DataTable --> DeleteMany
    
    TransactionDetails --> GetById
    TransactionDetails --> Update
    
    Update --> InvalidateHook
    InvalidateHook --> QueryClient
    
    GetInfinite --> PostgreSQL
    GetById --> PostgreSQL
    Update --> PostgreSQL
```

**Sources:** [apps/dashboard/src/components/tables/transactions/data-table.tsx:145-210](), [apps/dashboard/src/components/transaction-details.tsx:43-197]()

---

## Transaction Table Component

### Core Architecture

The `DataTable` component implements a high-performance virtualized table using the following patterns:

**Data Fetching:**
- `useSuspenseInfiniteQuery` for cursor-based pagination [apps/dashboard/src/components/tables/transactions/data-table.tsx:152-153]().
- Server-side prefetching via `batchPrefetch` in the page component to populate the `HydrateClient` [apps/dashboard/src/app/[locale]/(app)/(sidebar)/transactions/page.tsx:58-72]().
- Real-time subscriptions via `useRealtime` listening for `INSERT` and `UPDATE` events on the `transactions` table [apps/dashboard/src/components/tables/transactions/data-table.tsx:165-174]().

**Performance:**
- Row virtualization with `useVirtualizer` providing an estimated row height of 45px [apps/dashboard/src/components/tables/transactions/data-table.tsx:13](), [apps/dashboard/src/components/tables/transactions/data-table.tsx:472-477]().
- Infinite scroll trigger via `useInfiniteScroll` which calls `fetchNextPage` when the bottom is reached [apps/dashboard/src/components/tables/transactions/data-table.tsx:24](), [apps/dashboard/src/components/tables/transactions/data-table.tsx:480-488]().
- Tab-specific row selection (Review vs All) managed in `useTransactionsStore` [apps/dashboard/src/components/tables/transactions/data-table.tsx:75-83]().

**UI Features:**
- Sticky columns managed via `useStickyColumns` and configured in `STICKY_COLUMNS.transactions` [apps/dashboard/src/components/tables/transactions/data-table.tsx:28](), [apps/dashboard/src/components/tables/transactions/data-table-header.tsx:26-27]().
- Bulk operations bar (`BulkEditBar`) and `ExportBar` triggered by row selection [apps/dashboard/src/components/tables/transactions/data-table.tsx:46-50]().
- Exporting transactions to accounting providers (Xero, QuickBooks, Fortnox) via the `ExportBar` [apps/dashboard/src/components/tables/transactions/export-bar.tsx:29-45]().

**Sources:** [apps/dashboard/src/components/tables/transactions/data-table.tsx:69-646](), [apps/dashboard/src/components/tables/transactions/export-bar.tsx:49-210]()

### Column Definitions and Inline Editing

Columns are defined in `columns.tsx` using `@tanstack/react-table`. Key columns include:

| Column ID | Component | Features |
|-----------|-----------|----------|
| `select` | `SelectCell` | Checkbox with Shift-click range support [apps/dashboard/src/components/tables/transactions/columns.tsx:32-56]() |
| `description`| `DescriptionCell` | Displays name, pending status, and description tooltip [apps/dashboard/src/components/tables/transactions/columns.tsx:65-109]() |
| `category` | `InlineSelectCategory` | Inline dropdown with AI enrichment state [apps/dashboard/src/components/tables/transactions/columns.tsx:415-473]() |
| `tags` | `InlineSelectTags` | Multi-select badge editor [apps/dashboard/src/components/tables/transactions/columns.tsx:492-510]() |
| `assigned` | `InlineAssignUser` | Team member assignment dropdown [apps/dashboard/src/components/tables/transactions/columns.tsx:544-571]() |

**Sources:** [apps/dashboard/src/components/tables/transactions/columns.tsx:1-643]()

---

## Transaction Details View

The `TransactionDetails` component (rendered in a Sheet) provides deep editing capabilities and document association.

### Optimistic Updates

The system uses a snapshot-and-rollback pattern for instant UI feedback when updating transaction properties [apps/dashboard/src/components/transaction-details.tsx:76-197]():

1. **onMutate**: Cancels outgoing queries and snapshots the current cache state [apps/dashboard/src/components/transaction-details.tsx:93-114]().
2. **Optimistic UI**: Directly modifies the `QueryClient` cache to reflect the change [apps/dashboard/src/components/transaction-details.tsx:117-172]().
3. **onError**: Reverts both caches if the mutation fails [apps/dashboard/src/components/transaction-details.tsx:176-186]().
4. **onSettled**: Invalidates queries to ensure UI consistency [apps/dashboard/src/components/transaction-details.tsx:187-195]().

### Feature Sections
- **Suggested Match**: Displays potential matches from the `inbox` table [apps/dashboard/src/components/transaction-details.tsx:37]().
- **Attachments**: Accordion for viewing and managing transaction documents [apps/dashboard/src/components/transaction-details.tsx:39]().
- **General Settings**: Toggles for `internal` and `recurring` status [apps/dashboard/src/components/transaction-details.tsx:442-533]().

**Sources:** [apps/dashboard/src/components/transaction-details.tsx:43-568]()

---

## Filtering and Search

The `TransactionsSearchFilter` component manages complex filtering logic and URL state persistence [apps/dashboard/src/components/transactions-search-filter.tsx:216-522]().

### Filter Types
- **Text Search**: Search query persisted in URL `q` parameter [apps/dashboard/src/components/transactions-search-filter.tsx:224-225]().
- **Status**: Computed UI statuses like `No receipt`, `Ready to export`, or `Export failed` [apps/dashboard/src/components/transactions-search-filter.tsx:81-89]().
- **Amount Range**: Visual slider for filtering by transaction value [apps/dashboard/src/components/amount-range.tsx:11-105]().
- **Categories/Accounts/Tags**: Multi-select filters fetched via tRPC [apps/dashboard/src/components/transactions-search-filter.tsx:151-198]().

### Review Tab Logic
The "Review" tab applies a strict filter: `fulfilled: true` and `exported: false`. This tab ignores user-applied filters to maintain a clean export queue [apps/dashboard/src/components/tables/transactions/data-table.tsx:122-133]().

**Sources:** [apps/dashboard/src/components/transactions-search-filter.tsx:1-522](), [apps/dashboard/src/components/tables/transactions/data-table.tsx:122-143]()

---

## Category Management

Categories are hierarchical and support AI-powered suggestions and user creation.

### Hierarchy and Flattening
The `SelectCategory` component flattens the category tree for display while maintaining visual hierarchy through indentation [apps/dashboard/src/components/select-category.tsx:51-75]():

```typescript
function flattenCategories(categories: any[]): any[] {
  const flattened: any[] = [];
  for (const category of categories) {
    flattened.push({ ...category, isChild: false });
    if (category.children && category.children.length > 0) {
      for (const child of category.children) {
        flattened.push({
          ...child,
          label: `  ${child.label}`, // Indentation for hierarchy
          isChild: true,
          parentId: category.id,
        });
      }
    }
  }
  return flattened;
}
```

### AI Categorization
Transactions are initially categorized via AI enrichment. While processing, the UI displays an "Analyzing" spinner [apps/dashboard/src/components/tables/transactions/columns.tsx:428-447](). The `useUpdateTransactionCategory` hook handles updating the category and checking for similar transactions [apps/dashboard/src/hooks/use-update-transaction-category.ts:30-30]().

**Sources:** [apps/dashboard/src/components/select-category.tsx:1-175](), [apps/dashboard/src/components/tables/transactions/columns.tsx:428-447]()

---

# Page: Inbox and Document Processing

# Inbox and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx)
- [apps/dashboard/src/components/file-preview.tsx](apps/dashboard/src/components/file-preview.tsx)
- [apps/dashboard/src/components/inbox/inbox-actions.tsx](apps/dashboard/src/components/inbox/inbox-actions.tsx)
- [apps/dashboard/src/components/inbox/inbox-empty.tsx](apps/dashboard/src/components/inbox/inbox-empty.tsx)
- [apps/dashboard/src/components/inbox/inbox-header.tsx](apps/dashboard/src/components/inbox/inbox-header.tsx)
- [apps/dashboard/src/components/inbox/inbox-item.tsx](apps/dashboard/src/components/inbox/inbox-item.tsx)
- [apps/dashboard/src/components/inbox/inbox-ordering.tsx](apps/dashboard/src/components/inbox/inbox-ordering.tsx)
- [apps/dashboard/src/components/inbox/inbox-search.tsx](apps/dashboard/src/components/inbox/inbox-search.tsx)
- [apps/dashboard/src/components/inbox/inbox-tabs.tsx](apps/dashboard/src/components/inbox/inbox-tabs.tsx)
- [apps/dashboard/src/components/inbox/inbox-view.tsx](apps/dashboard/src/components/inbox/inbox-view.tsx)
- [apps/dashboard/src/components/inbox/match-transaction.tsx](apps/dashboard/src/components/inbox/match-transaction.tsx)
- [apps/dashboard/src/components/inbox/suggested-match.tsx](apps/dashboard/src/components/inbox/suggested-match.tsx)
- [apps/dashboard/src/components/inbox/transaction-match-item.tsx](apps/dashboard/src/components/inbox/transaction-match-item.tsx)
- [apps/dashboard/src/components/select-attachment.tsx](apps/dashboard/src/components/select-attachment.tsx)
- [apps/dashboard/src/hooks/use-inbox-filter-params.ts](apps/dashboard/src/hooks/use-inbox-filter-params.ts)
- [apps/dashboard/src/hooks/use-inbox-params.ts](apps/dashboard/src/hooks/use-inbox-params.ts)
- [apps/dashboard/src/hooks/use-notifications.ts](apps/dashboard/src/hooks/use-notifications.ts)
- [apps/worker/src/schemas/inbox.ts](apps/worker/src/schemas/inbox.ts)
- [apps/worker/src/utils/enqueue.ts](apps/worker/src/utils/enqueue.ts)
- [apps/worker/src/utils/inbox-matching-notifications.ts](apps/worker/src/utils/inbox-matching-notifications.ts)
- [packages/db/src/queries/inbox-matching.ts](packages/db/src/queries/inbox-matching.ts)
- [packages/db/src/queries/transaction-attachments.ts](packages/db/src/queries/transaction-attachments.ts)
- [packages/jobs/scripts/register-bank-scheduler-team.ts](packages/jobs/scripts/register-bank-scheduler-team.ts)
- [packages/jobs/src/utils/inbox-matching-notifications.ts](packages/jobs/src/utils/inbox-matching-notifications.ts)
- [packages/jobs/src/utils/transaction-notifications.tsx](packages/jobs/src/utils/transaction-notifications.tsx)

</details>



## Purpose and Scope

This document describes the inbox system within the Dashboard application, which enables users to forward receipts, invoices, and other financial documents via email or direct upload for automatic processing and categorization. The inbox serves as the primary entry point for document-based transaction creation and matching.

The inbox system covers:
- Document preview and file handling via the `FilePreview` system.
- Inbox UI management including virtualized lists and real-time status updates.
- Document-to-transaction matching workflows and confidence scoring.
- Search and filtering capabilities for inbox items and attachments.

For details on the background job processing of documents, see [Document Processing Pipeline](#3.4). For the underlying document processing utilities, see [Documents Package](#4.2).

---

## System Architecture

The inbox system manages the lifecycle of documents from upload/forwarding to transaction matching. The UI utilizes high-performance patterns like virtualization and real-time subscriptions to handle large volumes of financial data.

### Inbox UI and Processing Flow

```mermaid
graph TB
    subgraph "Code Entity Space: UI & Logic"
        InboxView["InboxView\n(inbox-view.tsx)"]
        InboxItem["InboxItem\n(inbox-item.tsx)"]
        InboxDetails["InboxDetails\n(inbox-details.tsx)"]
        SuggestedMatch["SuggestedMatch\n(suggested-match.tsx)"]
        useRealtime["useRealtime\n(hook)"]
    end

    subgraph "Code Entity Space: Backend & DB"
        TRPC_Inbox["trpc.inbox.get\n(Router)"]
        InboxTable["inbox table\n(PostgreSQL)"]
        MatchQueries["inbox-matching.ts\n(Queries)"]
        Storage["Supabase Storage\n(vault bucket)"]
    end

    InboxView -->|"useSuspenseInfiniteQuery"| TRPC_Inbox
    TRPC_Inbox -->|"SELECT"| InboxTable
    InboxView -->|"Virtualizes"| InboxItem
    InboxItem -->|"Selects"| InboxDetails
    
    useRealtime -->|"Subscribe: team_id"| InboxTable
    useRealtime -->|"onEvent: INSERT/UPDATE"| InboxView
    
    InboxDetails --> SuggestedMatch
    SuggestedMatch -->|"confirmMatch.mutate"| MatchQueries
    MatchQueries -->|"UPDATE status='done'"| InboxTable
    
    InboxItem -->|"FilePreview"| Storage
```

**Sources:** [apps/dashboard/src/components/inbox/inbox-view.tsx:28-186](), [apps/dashboard/src/components/inbox/suggested-match.tsx:15-81](), [packages/db/src/queries/inbox-matching.ts:41-134]()

---

## Inbox View and State Management

The `InboxView` component is the central hub for the inbox interface. It utilizes `@tanstack/react-virtual` for efficient rendering and `nuqs` for URL-based state management.

### Data Fetching and Real-time Synchronization
- **Infinite Loading**: Uses `useSuspenseInfiniteQuery` with a cursor-based pagination strategy [apps/dashboard/src/components/inbox/inbox-view.tsx:63-76]().
- **Real-time Subscriptions**: Listens for `INSERT` and `UPDATE` events on the `inbox` table filtered by `team_id`. When a document finishes processing (status changes from `processing` to `done` or `suggested_match`), it triggers a debounced refetch [apps/dashboard/src/components/inbox/inbox-view.tsx:115-186]().
- **Sound Feedback**: Triggers a "match sound" via `useMatchSound` specifically when an item transitions to `suggested_match` status [apps/dashboard/src/components/inbox/inbox-view.tsx:166-172]().
- **Connection Timeout**: If a user just connected an account, the UI waits up to 60 seconds (`SYNC_TIMEOUT`) for items to appear before showing an empty state [apps/dashboard/src/components/inbox/inbox-view.tsx:95-109]().

### URL Parameters and Filtering
The inbox state is mirrored in the URL via `useInboxParams` and `useInboxFilterParams`:
- `inboxSort`: Supports `date`, `alphabetical`, and `document_date` [apps/dashboard/src/hooks/use-inbox-params.ts:14-18]().
- `inboxType`: Distinguishes between `list` and `details` views [apps/dashboard/src/hooks/use-inbox-params.ts:12-12]().
- `connected`: A boolean flag used to trigger the post-connection sync UI [apps/dashboard/src/hooks/use-inbox-params.ts:19-19]().

**Sources:** [apps/dashboard/src/components/inbox/inbox-view.tsx:1-186](), [apps/dashboard/src/hooks/use-inbox-params.ts:10-31]()

---

## Document-Transaction Matching Workflow

Midday employs an automated matching system that calculates confidence scores between inbox documents and bank transactions.

### Matching Logic and Confidence Scoring
The matching process is orchestrated by `calculateInboxSuggestions` in the database layer:
1. **Status Transition**: The inbox item status is set to `analyzing` during processing [packages/db/src/queries/inbox-matching.ts:161-165]().
2. **Scoring**: `findMatches` calculates scores based on multiple criteria (amount, date, name, currency) [packages/db/src/queries/inbox-matching.ts:168-172]().
3. **Classification**:
   - **Auto-Match**: If `matchType` is `auto_matched`, the system immediately links the transaction and sets status to `confirmed` [packages/db/src/queries/inbox-matching.ts:56-88]().
   - **Suggested Match**: Creates a `transactionMatchSuggestions` record with a `confidenceScore` and sets inbox status to `suggested_match` [packages/db/src/queries/inbox-matching.ts:90-132]().

### Notification and Review
Matching results trigger notifications via BullMQ workers or Trigger.dev tasks:
- **Auto-Matched**: Triggers `inbox_auto_matched` notification [apps/worker/src/utils/inbox-matching-notifications.ts:93-98]().
- **Review Required**: If confidence is lower, triggers `inbox_needs_review` with a `matchType` of `high_confidence` or `suggested` [apps/worker/src/utils/inbox-matching-notifications.ts:111-121]().

### User Interaction (SuggestedMatch Component)
When a suggestion is present, the `SuggestedMatch` component renders a confirmation UI:
- **Confidence Display**: Shows the calculated confidence percentage (e.g., "95% confidence") [apps/dashboard/src/components/inbox/suggested-match.tsx:165-168]().
- **Confirmation**: Calls `confirmMatch` mutation which updates the `inbox` record and invalidates relevant transaction queries [apps/dashboard/src/components/inbox/suggested-match.tsx:55-81]().
- **Learning**: Displays a toast notification indicating the AI learns from the user's choices to improve future matches [apps/dashboard/src/components/inbox/suggested-match.tsx:108-118]().

**Sources:** [packages/db/src/queries/inbox-matching.ts:41-172](), [apps/dashboard/src/components/inbox/suggested-match.tsx:15-208](), [apps/worker/src/utils/inbox-matching-notifications.ts:14-143]()

---

## File Preview and Attachment Selection

The system provides robust document visualization and selection tools for linking files to transactions.

### FilePreview Component
The `FilePreview` component handles different MIME types with specific rendering strategies:
- **PDFs**: Uses `PdfThumbnail` (dynamically imported with `ssr: false`) to render previews client-side [apps/dashboard/src/components/file-preview.tsx:12-15, 63-76]().
- **Images**: Uses the Next.js `Image` component with authenticated proxy URLs from `useFileUrl` [apps/dashboard/src/components/file-preview.tsx:83-125]().
- **Proxy URLs**: Requests authenticated URLs for storage objects in the `vault/` path [apps/dashboard/src/components/file-preview.tsx:48-60]().

### SelectAttachment Component
Used in transaction details to manually link documents:
- **Search and Suggestion**: Fetches attachments via `trpc.search.attachments` based on search queries or the current `transactionId` [apps/dashboard/src/components/select-attachment.tsx:41-49]().
- **Best Match Identification**: Highlights the top result as "Best Match" if it aligns with the transaction criteria [apps/dashboard/src/components/select-attachment.tsx:106-108, 153-157]().
- **Visual Context**: Each option includes a small `FilePreview` thumbnail and secondary text containing the date and customer/merchant name [apps/dashboard/src/components/select-attachment.tsx:114-150]().

**Sources:** [apps/dashboard/src/components/file-preview.tsx:34-126](), [apps/dashboard/src/components/select-attachment.tsx:29-197]()

---

## Notification Integration

Document processing events are integrated into the global notification system via the `useNotifications` hook.

- **Real-time Activities**: Subscribes to the `activities` table. When new document-related activities are inserted (priority <= 3), it invalidates the notification list query [apps/dashboard/src/hooks/use-notifications.ts:66-81]().
- **Optimistic Updates**: When a user marks a notification as read or archived, the UI performs an optimistic update to move the item between "Inbox" and "Archived" queries before the server confirms [apps/dashboard/src/hooks/use-notifications.ts:84-171]().
- **Cross-Currency Context**: Notifications for matches include metadata about whether the match was cross-currency, which is displayed in the notification payload [apps/worker/src/utils/inbox-matching-notifications.ts:57-78]().

**Sources:** [apps/dashboard/src/hooks/use-notifications.ts:38-188](), [apps/worker/src/utils/inbox-matching-notifications.ts:57-134]()

---

# Page: Invoice Management

# Invoice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/invoices/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/invoices/page.tsx)
- [apps/dashboard/src/components/inbox/inbox-details.tsx](apps/dashboard/src/components/inbox/inbox-details.tsx)
- [apps/dashboard/src/components/invoice-actions.tsx](apps/dashboard/src/components/invoice-actions.tsx)
- [apps/dashboard/src/components/invoice-details.tsx](apps/dashboard/src/components/invoice-details.tsx)
- [apps/dashboard/src/components/invoice-success.tsx](apps/dashboard/src/components/invoice-success.tsx)
- [apps/dashboard/src/components/invoice-summary.tsx](apps/dashboard/src/components/invoice-summary.tsx)
- [apps/dashboard/src/components/invoice/amount-input.tsx](apps/dashboard/src/components/invoice/amount-input.tsx)
- [apps/dashboard/src/components/invoice/customer-details.tsx](apps/dashboard/src/components/invoice/customer-details.tsx)
- [apps/dashboard/src/components/invoice/due-date.tsx](apps/dashboard/src/components/invoice/due-date.tsx)
- [apps/dashboard/src/components/invoice/editor.tsx](apps/dashboard/src/components/invoice/editor.tsx)
- [apps/dashboard/src/components/invoice/form-context.tsx](apps/dashboard/src/components/invoice/form-context.tsx)
- [apps/dashboard/src/components/invoice/form.tsx](apps/dashboard/src/components/invoice/form.tsx)
- [apps/dashboard/src/components/invoice/from-details.tsx](apps/dashboard/src/components/invoice/from-details.tsx)
- [apps/dashboard/src/components/invoice/input.tsx](apps/dashboard/src/components/invoice/input.tsx)
- [apps/dashboard/src/components/invoice/invoice-no.tsx](apps/dashboard/src/components/invoice/invoice-no.tsx)
- [apps/dashboard/src/components/invoice/issue-date.tsx](apps/dashboard/src/components/invoice/issue-date.tsx)
- [apps/dashboard/src/components/invoice/label-input.tsx](apps/dashboard/src/components/invoice/label-input.tsx)
- [apps/dashboard/src/components/invoice/line-items.tsx](apps/dashboard/src/components/invoice/line-items.tsx)
- [apps/dashboard/src/components/invoice/logo.tsx](apps/dashboard/src/components/invoice/logo.tsx)
- [apps/dashboard/src/components/invoice/meta.tsx](apps/dashboard/src/components/invoice/meta.tsx)
- [apps/dashboard/src/components/invoice/note-details.tsx](apps/dashboard/src/components/invoice/note-details.tsx)
- [apps/dashboard/src/components/invoice/payment-details.tsx](apps/dashboard/src/components/invoice/payment-details.tsx)
- [apps/dashboard/src/components/invoice/quantity-input.tsx](apps/dashboard/src/components/invoice/quantity-input.tsx)
- [apps/dashboard/src/components/invoice/settings-menu.tsx](apps/dashboard/src/components/invoice/settings-menu.tsx)
- [apps/dashboard/src/components/invoice/submit-button.tsx](apps/dashboard/src/components/invoice/submit-button.tsx)
- [apps/dashboard/src/components/invoice/summary.tsx](apps/dashboard/src/components/invoice/summary.tsx)
- [apps/dashboard/src/components/invoice/tax-input.tsx](apps/dashboard/src/components/invoice/tax-input.tsx)
- [apps/dashboard/src/components/invoice/utils.ts](apps/dashboard/src/components/invoice/utils.ts)
- [apps/dashboard/src/components/invoice/vat-input.tsx](apps/dashboard/src/components/invoice/vat-input.tsx)
- [apps/dashboard/src/components/invoices-open.tsx](apps/dashboard/src/components/invoices-open.tsx)
- [apps/dashboard/src/components/invoices-overdue.tsx](apps/dashboard/src/components/invoices-overdue.tsx)
- [apps/dashboard/src/components/invoices-paid.tsx](apps/dashboard/src/components/invoices-paid.tsx)
- [apps/dashboard/src/components/open-invoice-sheet.tsx](apps/dashboard/src/components/open-invoice-sheet.tsx)
- [apps/dashboard/src/components/open-url.tsx](apps/dashboard/src/components/open-url.tsx)
- [apps/dashboard/src/components/sheets/invoice-details-sheet.tsx](apps/dashboard/src/components/sheets/invoice-details-sheet.tsx)
- [apps/dashboard/src/components/tables/invoices/actions-menu.tsx](apps/dashboard/src/components/tables/invoices/actions-menu.tsx)
- [apps/dashboard/src/components/tables/invoices/columns.tsx](apps/dashboard/src/components/tables/invoices/columns.tsx)
- [apps/dashboard/src/components/tables/invoices/empty-states.tsx](apps/dashboard/src/components/tables/invoices/empty-states.tsx)
- [apps/dashboard/src/components/tables/invoices/table-header.tsx](apps/dashboard/src/components/tables/invoices/table-header.tsx)
- [apps/dashboard/src/hooks/use-invoice-params.ts](apps/dashboard/src/hooks/use-invoice-params.ts)
- [apps/dashboard/src/utils/format.ts](apps/dashboard/src/utils/format.ts)
- [packages/invoice/src/templates/html/components/logo.tsx](packages/invoice/src/templates/html/components/logo.tsx)
- [packages/invoice/src/templates/html/components/meta.tsx](packages/invoice/src/templates/html/components/meta.tsx)
- [packages/invoice/src/templates/html/index.tsx](packages/invoice/src/templates/html/index.tsx)
- [packages/invoice/src/templates/pdf/components/editor-content.tsx](packages/invoice/src/templates/pdf/components/editor-content.tsx)
- [packages/invoice/src/templates/pdf/components/meta.tsx](packages/invoice/src/templates/pdf/components/meta.tsx)
- [packages/invoice/src/templates/pdf/index.tsx](packages/invoice/src/templates/pdf/index.tsx)
- [packages/ui/src/components/quantity-input.tsx](packages/ui/src/components/quantity-input.tsx)

</details>



## Purpose and Scope

This document describes the invoice management system in the Midday Dashboard application. The system enables users to create, customize, and deliver professional invoices with support for multiple delivery methods (immediate, scheduled, recurring), payment collection via Stripe, and flexible template customization including PDF/HTML generation.

For information about transaction categorization and bank sync, see [Transaction Management System](#2.1.3). For document extraction and inbox processing, see [Inbox and Document Processing](#2.1.4).

## Architecture Overview

The invoice system spans multiple packages and components organized in a layered architecture:

```mermaid
graph TB
    subgraph "Dashboard UI Layer"
        InvoiceForm["Form Component<br/>apps/dashboard/src/components/invoice/form.tsx"]
        FormContext["Form Context & Validation<br/>apps/dashboard/src/components/invoice/form-context.tsx"]
        SettingsMenu["Settings Menu<br/>apps/dashboard/src/components/invoice/settings-menu.tsx"]
        SubmitButton["Submit Button<br/>apps/dashboard/src/components/invoice/submit-button.tsx"]
    end
    
    subgraph "Form Components"
        LineItems["Line Items Editor<br/>apps/dashboard/src/components/invoice/line-items.tsx"]
        Summary["Summary Calculator<br/>apps/dashboard/src/components/invoice/summary.tsx"]
        Meta["Meta Information<br/>apps/dashboard/src/components/invoice/meta.tsx"]
        CustomerDetails["Customer/From Details<br/>form sub-components"]
    end
    
    subgraph "Template Package"
        PdfTemplate["PDF Template<br/>packages/invoice/src/templates/pdf/index.tsx"]
        HtmlTemplate["HTML Template<br/>packages/invoice/src/templates/html/index.tsx"]
        Calculate["Calculation Engine<br/>packages/invoice/src/utils/calculate.ts"]
    end
    
    subgraph "Backend tRPC API"
        InvoiceDraft["invoice.draft mutation<br/>Auto-save draft"]
        InvoiceCreate["invoice.create mutation<br/>Finalize invoice"]
        RecurringCreate["invoiceRecurring.create mutation<br/>Create series"]
        TemplateUpsert["invoiceTemplate.upsert mutation<br/>Save settings"]
    end
    
    subgraph "Database"
        InvoicesTable["invoices table"]
        InvoiceRecurringTable["invoice_recurring table"]
        InvoiceTemplatesTable["invoice_templates table"]
    end
    
    InvoiceForm --> FormContext
    InvoiceForm --> LineItems
    InvoiceForm --> Summary
    InvoiceForm --> Meta
    InvoiceForm --> SubmitButton
    InvoiceForm --> SettingsMenu
    
    LineItems --> Calculate
    Summary --> Calculate
    
    InvoiceForm --> InvoiceDraft
    SubmitButton --> InvoiceCreate
    SubmitButton --> RecurringCreate
    SettingsMenu --> TemplateUpsert
    
    InvoiceDraft --> InvoicesTable
    InvoiceCreate --> InvoicesTable
    RecurringCreate --> InvoiceRecurringTable
    TemplateUpsert --> InvoiceTemplatesTable
    
    InvoiceCreate -.generates.-> PdfTemplate
    InvoiceCreate -.generates.-> HtmlTemplate
```

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:45-545](), [apps/dashboard/src/components/invoice/form-context.tsx:1-282](), [packages/invoice/src/templates/pdf/index.tsx:60-241](), [packages/invoice/src/templates/html/index.tsx:17-146]()

## Invoice Form System

### Form Structure and Validation

The invoice form uses React Hook Form with Zod validation, organized through `FormContext`:

```mermaid
graph LR
    subgraph "Form Schema"
        invoiceFormSchema["invoiceFormSchema<br/>form-context.tsx:214"]
        invoiceTemplateSchema["invoiceTemplateSchema<br/>form-context.tsx:10"]
        lineItemSchema["lineItemSchema<br/>form-context.tsx:59"]
        recurringConfigSchema["recurringConfigSchema<br/>form-context.tsx:69"]
    end
    
    subgraph "Form State"
        FormProvider["FormProvider<br/>react-hook-form"]
        useFormContext["useFormContext()<br/>consumed by child components"]
        InvoiceEditorStore["useInvoiceEditorStore<br/>zustand snapshot store"]
    end
    
    invoiceFormSchema --> invoiceTemplateSchema
    invoiceFormSchema --> lineItemSchema
    invoiceFormSchema --> recurringConfigSchema
    
    FormProvider --> useFormContext
    useFormContext --> InvoiceEditorStore
```

The `invoiceFormSchema` defines the complete invoice structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid | Invoice draft ID |
| `status` | string | Draft, scheduled, unpaid, paid, overdue, canceled |
| `template` | invoiceTemplateSchema | Template settings (currency, labels, flags) |
| `lineItems` | array | Array of line item objects |
| `fromDetails` | any | Editor content for sender details |
| `customerDetails` | any | Editor content for customer details |
| `paymentDetails` | any | Editor content for payment instructions |
| `noteDetails` | any | Editor content for notes |
| `invoiceNumber` | string | Unique invoice number |
| `issueDate` | string | ISO date string |
| `dueDate` | string | ISO date string |
| `amount` | number | Total calculated amount |
| `vat` | number | VAT amount |
| `tax` | number | Tax amount |
| `discount` | number | Discount amount |
| `scheduledAt` | string? | ISO datetime for scheduled delivery |
| `recurringConfig` | recurringConfigSchema? | Recurring series configuration |
| `invoiceRecurringId` | uuid? | Link to recurring series |

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:214-241](), [apps/dashboard/src/components/invoice/form-context.tsx:10-57]()

### Auto-Save Mechanism

The form implements debounced auto-save with snapshot-based change detection:

```mermaid
sequenceDiagram
    participant User
    participant Form as "Form Component"
    participant Store as "InvoiceEditorStore"
    participant Debounce as "useDebounceValue (500ms)"
    participant API as "draftInvoiceMutation"
    
    User->>Form: Edit field
    Form->>Store: Check if initialized
    
    alt First debounce after reset
        Store-->>Form: Not initialized
        Form->>Store: initialize(currentFormValues)
        Note over Form: Capture baseline, don't save
    else Subsequent changes
        Store-->>Form: Initialized
        Form->>Store: hasChanged(currentFormValues)?
        alt Has changed
            Store-->>Form: true
            Form->>Debounce: Wait 500ms
            Debounce->>Form: Trigger
            Form->>API: mutate(transformFormValuesToDraft)
            API-->>Form: onSuccess
            Form->>Store: setSnapshot(serialized)
        else No change
            Store-->>Form: false
            Note over Form: Skip save
        end
    end
```

The auto-save implementation in `apps/dashboard/src/components/invoice/form.tsx` uses a sophisticated approach:

1. **Initialization:** After `form.reset()`, the store is marked as uninitialized. The first debounce tick captures the fully hydrated state as the baseline snapshot [apps/dashboard/src/components/invoice/form.tsx:238-245]().

2. **Change Detection:** Subsequent debounce ticks serialize the current form values and compare against the snapshot using `JSON.stringify()`. This avoids false positives from React Hook Form's `isDirty` flag with computed fields [apps/dashboard/src/components/invoice/form.tsx:247-251]().

3. **Serialization Timing:** The form values are serialized *before* the mutation starts to prevent capturing unsaved changes if the user edits during the mutation [apps/dashboard/src/components/invoice/form.tsx:254-256]().

4. **Dual Mutation Handling:** For invoices in a recurring series, both `draftInvoiceMutation` and `updateRecurringTemplateMutation` must succeed before committing the snapshot [apps/dashboard/src/components/invoice/form.tsx:265-274]().

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:210-290](), [apps/dashboard/src/components/invoice/form-context.tsx:262-278]()

### Form Submission Flow

```mermaid
stateDiagram-v2
    [*] --> ValidateForm
    ValidateForm --> CheckDeliveryType
    
    CheckDeliveryType --> RecurringFlow: deliveryType === "recurring"
    CheckDeliveryType --> RegularFlow: other types
    
    RecurringFlow --> CreateRecurringSeries
    CreateRecurringSeries --> CheckIssueDate
    CheckIssueDate --> ScheduleFutureInvoice: isDateInFutureUTC(issueDate)
    CheckIssueDate --> SendImmediately: today or past
    ScheduleFutureInvoice --> UpdateInvoiceStatus
    UpdateInvoiceStatus --> SuccessPage
    SendImmediately --> CreateInvoice
    
    RegularFlow --> CreateInvoice
    CreateInvoice --> InvalidateQueries
    InvalidateQueries --> SuccessPage
    SuccessPage --> [*]
```

The submit handler in `apps/dashboard/src/components/invoice/form.tsx` implements different flows:

**Recurring Invoice Flow:**
1. Calculate `dueDateOffset` from issue date to due date using `differenceInDays()` [apps/dashboard/src/components/invoice/form.tsx:312]().
2. Call `createRecurringInvoiceMutation.mutateAsync()` to create the series [apps/dashboard/src/components/invoice/form.tsx:314]().
3. Store `invoiceRecurringId` in form state to prevent duplicate series on retry [apps/dashboard/src/components/invoice/form.tsx:345]().
4. Check if issue date is in the future using `isDateInFutureUTC()` [apps/dashboard/src/components/invoice/form.tsx:356]().
5. If future: set status to "scheduled" and let the scheduler handle sending [apps/dashboard/src/components/invoice/form.tsx:365-375]().

**Regular Invoice Flow:**
1. Call `createInvoiceMutation.mutate()` with the selected delivery type [apps/dashboard/src/components/invoice/form.tsx:385-399]().
2. Backend generates PDF/HTML, sends email if needed, creates Stripe payment link.
3. Invalidate multiple query caches: invoice list, invoice summary, payment status, global search [apps/dashboard/src/components/invoice/form.tsx:86-112]().

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:293-400]()

## Template System

### Template Schema and Customization

Templates define the appearance and behavior of invoices:

```mermaid
graph TB
    subgraph "Template Configuration"
        InvoiceSettings["Invoice Settings<br/>size, currency, dateFormat"]
        TaxPricing["Tax & Pricing<br/>includeTax, includeVat, includeDiscount"]
        EmailSettings["Email Settings<br/>includePdf, sendCopy"]
        PaymentSettings["Payment Settings<br/>paymentEnabled, paymentTermsDays"]
    end
    
    subgraph "Template Actions"
        SettingsMenu["SettingsMenu Component"]
        TemplateUpsert["invoiceTemplate.upsert API"]
        TemplateSelector["TemplateSelector Component"]
    end
    
    subgraph "Storage"
        InvoiceTemplatesTable["invoice_templates table"]
        DefaultTemplate["isDefault flag"]
    end
    
    SettingsMenu --> InvoiceSettings
    SettingsMenu --> TaxPricing
    SettingsMenu --> EmailSettings
    SettingsMenu --> PaymentSettings
    
    SettingsMenu --> TemplateUpsert
    TemplateSelector --> TemplateUpsert
    
    TemplateUpsert --> InvoiceTemplatesTable
    InvoiceTemplatesTable --> DefaultTemplate
```

The `invoiceTemplateSchema` includes fields for complete customization:

**Core Settings:**
- `size`: "a4" | "letter" [apps/dashboard/src/components/invoice/form-context.tsx:35]()
- `currency`: ISO currency code [apps/dashboard/src/components/invoice/form-context.tsx:32]()
- `dateFormat`: Support for multiple international formats [apps/dashboard/src/components/invoice/form-context.tsx:47]()

**Tax Flags:**
- `includeVat`, `includeTax`, `includeLineItemTax`, `includeDiscount` [apps/dashboard/src/components/invoice/form-context.tsx:36-43]()
- `includeDecimals`, `includeUnits`, `includeQr` [apps/dashboard/src/components/invoice/form-context.tsx:39-42]()

**Payment Settings:**
- `paymentEnabled`: Enable Stripe payment links [apps/dashboard/src/components/invoice/form-context.tsx:51]()
- `paymentTermsDays`: Default payment terms (0-365 days) [apps/dashboard/src/components/invoice/form-context.tsx:52]()

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:10-57](), [apps/dashboard/src/components/invoice/settings-menu.tsx:131-235]()

### PDF Generation Pipeline

The PDF template uses `@react-pdf/renderer` to generate professional invoices:

```mermaid
graph LR
    subgraph "Input Data"
        Invoice["Invoice object<br/>types.ts"]
        Template["Template settings"]
        LineItems["Line items array"]
    end
    
    subgraph "PDF Components"
        PdfTemplate["PdfTemplate function<br/>packages/invoice/src/templates/pdf/index.tsx"]
        Meta["Meta component<br/>Invoice #, dates"]
        LineItemsComp["LineItems component<br/>Table with items"]
        Summary["Summary component<br/>Subtotal, tax, total"]
        EditorContent["EditorContent component<br/>Rich text rendering"]
        QRCode["QRCode component<br/>QR code generation"]
    end
    
    subgraph "Output"
        PDFDocument["PDF Document<br/>Binary stream"]
    end
    
    Invoice --> PdfTemplate
    Template --> PdfTemplate
    LineItems --> PdfTemplate
    
    PdfTemplate --> Meta
    PdfTemplate --> LineItemsComp
    PdfTemplate --> Summary
    PdfTemplate --> EditorContent
    PdfTemplate --> QRCode
    
    Meta --> PDFDocument
    LineItemsComp --> PDFDocument
    Summary --> PDFDocument
    EditorContent --> PDFDocument
    QRCode --> PDFDocument
```

The PDF generation process in `packages/invoice/src/templates/pdf/index.tsx`:

1. **Font Registration:** Registers Inter font family with weights 400-700 and italic variants [packages/invoice/src/templates/pdf/index.tsx:13-54]().
2. **QR Code Generation:** Uses `qrcode` package to generate QR code data URL if `template.includeQr` is enabled [packages/invoice/src/templates/pdf/index.tsx:94-99]().
3. **Document Structure:** Creates a single `Page` with `size` from template [packages/invoice/src/templates/pdf/index.tsx:103-113]().
4. **Layout:** Uses flexbox layout with components like `Meta`, `LineItems`, and `Summary` [packages/invoice/src/templates/pdf/index.tsx:123-214]().

**Sources:** [packages/invoice/src/templates/pdf/index.tsx:60-241]()

### HTML Preview Template

The HTML template provides real-time preview in the dashboard:

```mermaid
graph TB
    subgraph "HTML Template"
        HtmlTemplate["HtmlTemplate component<br/>packages/invoice/src/templates/html/index.tsx"]
        ScrollArea["ScrollArea with fixed dimensions"]
        ResponsiveGrid["Responsive grid layout"]
    end
    
    subgraph "Shared Components"
        EditorContent["EditorContent<br/>Renders TipTap JSON"]
        LineItems["LineItems table"]
        Summary["Summary calculator"]
        Meta["Meta information"]
    end
    
    subgraph "Styling"
        TailwindCSS["Tailwind CSS classes"]
        DarkMode["Dark mode support"]
        MobileOptimized["Mobile-optimized layout"]
    end
    
    HtmlTemplate --> ScrollArea
    ScrollArea --> ResponsiveGrid
    ResponsiveGrid --> Meta
    ResponsiveGrid --> EditorContent
    ResponsiveGrid --> LineItems
    ResponsiveGrid --> Summary
    
    EditorContent --> TailwindCSS
    LineItems --> TailwindCSS
    Summary --> TailwindCSS
    
    TailwindCSS --> DarkMode
    TailwindCSS --> MobileOptimized
```

The HTML template mirrors the PDF structure but uses:
- `ScrollArea` component for viewport management [packages/invoice/src/templates/html/index.tsx:40-48]().
- Responsive grid classes for mobile support [packages/invoice/src/templates/html/index.tsx:70-71]().
- TipTap-compatible `EditorContent` for rich text blocks [packages/invoice/src/templates/html/index.tsx:75-81]().

**Sources:** [packages/invoice/src/templates/html/index.tsx:17-145]()

## Calculation Engine

### Real-Time Summary Updates

The `Summary` component recalculates totals on every form change:

1. **Watch Dependencies:** Monitors `lineItems`, `discount`, tax rates, and template flags [apps/dashboard/src/components/invoice/summary.tsx:16-71]().
2. **Calculate:** Calls `calculateTotal()` with current values [apps/dashboard/src/components/invoice/summary.tsx:73-86]().
3. **Update Form:** Uses `setValue()` to update computed fields: `amount`, `vat`, `tax`, `subtotal` [apps/dashboard/src/components/invoice/summary.tsx:88-94]().
4. **Animated Display:** Shows total with `AnimatedNumber` component for smooth transitions [apps/dashboard/src/components/invoice/summary.tsx:241-250]().

**Sources:** [apps/dashboard/src/components/invoice/summary.tsx:12-254]()

## Delivery Types

### Delivery Type State Machine

```mermaid
stateDiagram-v2
    [*] --> Create
    Create --> CreateAndSend
    Create --> Scheduled
    CreateAndSend --> Create
    CreateAndSend --> Scheduled
    Scheduled --> Create
    Scheduled --> CreateAndSend
    
    Create --> Recurring: if not in series
    CreateAndSend --> Recurring: if not in series
    Recurring --> [*]: creates series
```

The delivery type determines how the `SubmitButton` behaves:
- `create`: Saves without sending [apps/dashboard/src/components/invoice/form-context.tsx:48]().
- `create_and_send`: Saves and emails immediately.
- `scheduled`: Saves and schedules for a future date.
- `recurring`: Creates a series for repeated generation.

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:51-52](), [apps/dashboard/src/components/invoice/form-context.tsx:48]()

## Recurring Invoices

### Recurring Configuration Schema

Recurring invoices support multiple frequency types with complex validation:

```mermaid
graph TB
    subgraph "Frequency Types"
        Weekly["weekly<br/>Requires: frequencyDay (0-6)"]
        Biweekly["biweekly<br/>Requires: frequencyDay (0-6)"]
        MonthlyDate["monthly_date<br/>Requires: frequencyDay (1-31)"]
        MonthlyWeekday["monthly_weekday<br/>Requires: frequencyDay (0-6) + frequencyWeek (1-5)"]
        MonthlyLastDay["monthly_last_day<br/>No additional fields"]
        Quarterly["quarterly<br/>Requires: frequencyDay (1-31)"]
        SemiAnnual["semi_annual<br/>Requires: frequencyDay (1-31)"]
        Annual["annual<br/>Requires: frequencyDay (1-31)"]
        Custom["custom<br/>Requires: frequencyInterval (days)"]
    end
    
    subgraph "End Types"
        Never["never<br/>Continues indefinitely"]
        OnDate["on_date<br/>Requires: endDate"]
        AfterCount["after_count<br/>Requires: endCount"]
    end
    
    subgraph "Validation"
        SuperRefine["superRefine() validation<br/>form-context.tsx:89-212"]
    end
    
    Weekly --> SuperRefine
    Biweekly --> SuperRefine
    MonthlyDate --> SuperRefine
    MonthlyWeekday --> SuperRefine
    MonthlyLastDay --> SuperRefine
    Quarterly --> SuperRefine
    SemiAnnual --> SuperRefine
    Annual --> SuperRefine
    Custom --> SuperRefine
    
    Never --> SuperRefine
    OnDate --> SuperRefine
    AfterCount --> SuperRefine
```

The `recurringConfigSchema` uses Zod's `superRefine()` for complex validation:
- **Weekly/Biweekly:** `frequencyDay` must be 0-6 (Sunday-Saturday) [apps/dashboard/src/components/invoice/form-context.tsx:91-122]().
- **Monthly Date/Quarterly/Semi-Annual/Annual:** `frequencyDay` must be 1-31 (day of month) [apps/dashboard/src/components/invoice/form-context.tsx:135-153]().
- **Monthly Weekday:** Both `frequencyDay` (0-6) and `frequencyWeek` (1-5) are required [apps/dashboard/src/components/invoice/form-context.tsx:156-184]().

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:69-212]()

## Stripe Payment Integration

### Payment Status and Refunds

Invoices integrated with Stripe support payment tracking and refunds:

```mermaid
graph LR
    subgraph "Invoice Actions"
        InvoiceActions["InvoiceActions component<br/>invoice-actions.tsx"]
        RefundMutation["refundPayment mutation"]
        ReceiptDownload["Download Receipt"]
    end
    
    subgraph "Logic Gates"
        CanRefund{"status === 'paid' &&<br/>paymentIntentId exists?"}
        CanDownloadReceipt{"status === 'paid'?"}
    end
    
    subgraph "API"
        StripeAPI["Stripe API via backend"]
    end
    
    InvoiceActions --> CanRefund
    InvoiceActions --> CanDownloadReceipt
    
    CanRefund -->|true| RefundMutation
    RefundMutation --> StripeAPI
    
    CanDownloadReceipt -->|true| ReceiptDownload
```

The `InvoiceActions` component manages payment-related logic:
- **Refunds:** Only available for `paid` invoices with a valid `paymentIntentId` [apps/dashboard/src/components/invoice-actions.tsx:72]().
- **Receipts:** Available for all `paid` invoices [apps/dashboard/src/components/invoice-actions.tsx:73]().
- **Reminders:** Can be sent for unpaid invoices [apps/dashboard/src/components/invoice-actions.tsx:134-145]().

**Sources:** [apps/dashboard/src/components/invoice-actions.tsx:47-185]()

## Data Flow and Query Invalidation

### Cache Invalidation Strategy

After invoice mutations, multiple query caches are invalidated:

```mermaid
graph TB
    subgraph "Mutation Types"
        DraftMutation["invoice.draft<br/>Auto-save"]
        CreateMutation["invoice.create<br/>Finalize"]
        RecurringMutation["invoiceRecurring.create<br/>Series"]
    end
    
    subgraph "Invalidated Queries"
        InvoiceList["invoice.get.infiniteQuery"]
        InvoiceSummary["invoice.invoiceSummary"]
        InvoiceById["invoice.getById"]
        PaymentStatus["invoice.paymentStatus"]
        GlobalSearch["search.global"]
    end
    
    DraftMutation --> InvoiceList
    DraftMutation --> InvoiceSummary
    
    CreateMutation --> InvoiceList
    CreateMutation --> InvoiceById
    CreateMutation --> InvoiceSummary
    CreateMutation --> PaymentStatus
    CreateMutation --> GlobalSearch
```

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:66-105](), [apps/dashboard/src/components/invoice-actions.tsx:81-132]()

---

# Page: Charts and Financial Visualization

# Charts and Financial Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/setup.ts](apps/api/src/__tests__/setup.ts)
- [apps/api/src/__tests__/trpc/reports.test.ts](apps/api/src/__tests__/trpc/reports.test.ts)
- [apps/api/src/mcp/tools/reports.ts](apps/api/src/mcp/tools/reports.ts)
- [apps/api/src/schemas/reports.ts](apps/api/src/schemas/reports.ts)
- [apps/dashboard/src/components/charts/base-charts.tsx](apps/dashboard/src/components/charts/base-charts.tsx)
- [apps/dashboard/src/components/charts/burn-rate-chart.tsx](apps/dashboard/src/components/charts/burn-rate-chart.tsx)
- [apps/dashboard/src/components/charts/category-expense-donut-chart.tsx](apps/dashboard/src/components/charts/category-expense-donut-chart.tsx)
- [apps/dashboard/src/components/charts/chart-utils.ts](apps/dashboard/src/components/charts/chart-utils.ts)
- [apps/dashboard/src/components/charts/monthly-revenue-chart.tsx](apps/dashboard/src/components/charts/monthly-revenue-chart.tsx)
- [apps/dashboard/src/components/charts/profit-chart.tsx](apps/dashboard/src/components/charts/profit-chart.tsx)
- [apps/dashboard/src/components/charts/revenue-forecast-chart.tsx](apps/dashboard/src/components/charts/revenue-forecast-chart.tsx)
- [apps/dashboard/src/components/charts/runway-chart.tsx](apps/dashboard/src/components/charts/runway-chart.tsx)
- [apps/dashboard/src/components/charts/stacked-bar-chart.tsx](apps/dashboard/src/components/charts/stacked-bar-chart.tsx)
- [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx](apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx)
- [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx](apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx)
- [apps/dashboard/src/components/metrics/cards/expenses-card.tsx](apps/dashboard/src/components/metrics/cards/expenses-card.tsx)
- [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx](apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx)
- [apps/dashboard/src/components/metrics/cards/profit-card.tsx](apps/dashboard/src/components/metrics/cards/profit-card.tsx)
- [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx](apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx)
- [apps/dashboard/src/components/metrics/cards/runway-card.tsx](apps/dashboard/src/components/metrics/cards/runway-card.tsx)
- [apps/dashboard/src/components/metrics/components/metrics-settings.tsx](apps/dashboard/src/components/metrics/components/metrics-settings.tsx)
- [apps/dashboard/src/components/metrics/metrics-view.tsx](apps/dashboard/src/components/metrics/metrics-view.tsx)
- [apps/dashboard/src/components/public-metric-view.tsx](apps/dashboard/src/components/public-metric-view.tsx)
- [apps/website/src/app/docs/content/check-runway.mdx](apps/website/src/app/docs/content/check-runway.mdx)
- [docs/runway-burn-rate-analysis.md](docs/runway-burn-rate-analysis.md)
- [packages/categories/src/index.ts](packages/categories/src/index.ts)
- [packages/db/src/queries/overview.ts](packages/db/src/queries/overview.ts)
- [packages/insights/src/index.ts](packages/insights/src/index.ts)

</details>



## Purpose and Scope

This document describes the chart component system and financial visualization infrastructure in Midday. The system provides a theme-aware abstraction layer over the Recharts library, enabling consistent data visualization across the Dashboard application. This includes reusable chart components, configuration patterns, and integration with financial widgets that consume data from the reporting engine via tRPC and MCP tools.

## Chart Infrastructure Overview

The chart system is built around a context-based architecture that provides configuration and theming to all chart components within a container.

```mermaid
graph TB
    ChartContainer["ChartContainer<br/>(Wrapper Component)"]
    ChartContext["ChartContext<br/>(React Context)"]
    ChartConfig["ChartConfig<br/>(Type Definition)"]
    ChartStyle["ChartStyle<br/>(CSS Variables)"]
    ResponsiveContainer["ResponsiveContainer<br/>(Recharts Primitive)"]
    ChartChildren["Chart Components<br/>(LineChart, BarChart, etc)"]
    
    ChartContainer -->|"provides"| ChartContext
    ChartContainer -->|"accepts"| ChartConfig
    ChartContainer -->|"renders"| ChartStyle
    ChartContainer -->|"wraps"| ResponsiveContainer
    ResponsiveContainer -->|"contains"| ChartChildren
    ChartContext -->|"accessed by"| ChartTooltip["ChartTooltipContent"]
    ChartContext -->|"accessed by"| ChartLegend["ChartLegendContent"]
    ChartConfig -->|"defines colors for"| ChartStyle
    ChartStyle -->|"sets CSS vars for"| ChartChildren
    
    subgraph "packages/ui/src/components/chart.tsx"
        ChartContainer
        ChartContext
        ChartConfig
        ChartStyle
        ChartTooltip
        ChartLegend
    end
```

Sources: [packages/ui/src/components/chart.tsx:1-402]()

### ChartContainer Component

The `ChartContainer` is the root component that wraps all chart visualizations. It establishes the chart context, applies responsive sizing, and injects theme-specific CSS variables.

**Key Responsibilities:**
- Creates a unique chart ID for scoped CSS variables [packages/ui/src/components/chart.tsx:43-45]().
- Provides `ChartConfig` through React Context via `ChartContext.Provider` [packages/ui/src/components/chart.tsx:50-67]().
- Wraps content in `ResponsiveContainer` from Recharts [packages/ui/src/components/chart.tsx:60-62]().
- Applies extensive CSS class overrides for consistent styling across chart elements [packages/ui/src/components/chart.tsx:53-56]().

Sources: [packages/ui/src/components/chart.tsx:36-67]()

### ChartConfig Type Definition

The `ChartConfig` type defines the shape of chart configuration objects. It maps string keys to configuration objects that specify labels, colors, and optional icons for chart data series [packages/ui/src/components/chart.tsx:10-18]().

**Type Definition:**
```typescript
type ChartConfig = {
  [k in string]: {
    label?: React.ReactNode;
    icon?: React.ComponentType;
  } & (
    | { color?: string; theme?: never }
    | { color?: never; theme: Record<keyof typeof THEMES, string> }
  );
};
```

Sources: [packages/ui/src/components/chart.tsx:10-18]()

## Theme System and Color Configuration

The chart system implements a theme-aware color system using CSS variables, enabling automatic color adaptation between light and dark modes.

```mermaid
graph LR
    ChartConfig["ChartConfig Object<br/>{revenue: {theme: {light: '#000', dark: '#fff'}}}"]
    ChartStyle["ChartStyle Component<br/>Generates CSS"]
    CSSVars["CSS Variables<br/>--color-revenue"]
    DOMElement["DOM Element<br/>[data-chart='chart-id']"]
    RechartsElement["Recharts Element<br/>Uses var(--color-revenue)"]
    
    ChartConfig -->|"input to"| ChartStyle
    ChartStyle -->|"generates"| CSSVars
    CSSVars -->|"scoped to"| DOMElement
    DOMElement -->|"provides vars to"| RechartsElement
    
    ThemeToggle["Theme Toggle<br/>.dark class"]
    ThemeToggle -.->|"switches"| CSSVars
```

Sources: [packages/ui/src/components/chart.tsx:69-100]()

### CSS Variable Generation

The `ChartStyle` component generates scoped CSS variables for each color configuration by iterating over the `THEMES` constant (`{ light: "", dark: ".dark" }`) and creating `--color-{key}` variables scoped to the chart ID [packages/ui/src/components/chart.tsx:69-100]().

Sources: [packages/ui/src/components/chart.tsx:7-8](), [packages/ui/src/components/chart.tsx:69-100]()

## Financial Metric Components

Midday provides specialized components for financial metrics in `apps/dashboard/src/components/metrics/cards/`. These components use tRPC to fetch data and transform it for underlying Recharts-based components.

### Metric Card Architecture

```mermaid
graph TD
    MetricCard["MetricCard (e.g. BurnRateCard)"]
    useTRPC["useTRPC()"]
    useQuery["useQuery"]
    DataTransform["useMemo (Data Transformation)"]
    SpecificChart["SpecificChart (e.g. BurnRateChart)"]
    ShareMetric["ShareMetricButton"]

    MetricCard --> useTRPC
    MetricCard --> useQuery
    useQuery -->|"reports Router"| trpc_reports["trpc.reports.*"]
    MetricCard --> DataTransform
    MetricCard --> SpecificChart
    MetricCard --> ShareMetric
    
    subgraph "apps/dashboard/src/components/metrics/cards/"
        MetricCard
        DataTransform
    end
    
    subgraph "apps/dashboard/src/components/charts/"
        SpecificChart
    end
```

Sources: [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:30-36](), [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx:32-39](), [apps/dashboard/src/components/metrics/cards/runway-card.tsx:42-52]()

### Key Financial Charts

| Component | Chart Type | Data Source | Key Features |
|-----------|------------|-------------|--------------|
| `BurnRateChart` | `ComposedChart` | `trpc.reports.burnRate` | Area for actuals with SVG patterns, dashed line for average [apps/dashboard/src/components/charts/burn-rate-chart.tsx:93-176](). |
| `RunwayChart` | `ComposedChart` | `trpc.reports.runway` | Visualizes months of cash remaining; calculates monthly projections [apps/dashboard/src/components/metrics/cards/runway-card.tsx:57-116](). |
| `MonthlyRevenueChart` | `BarChart` | `trpc.reports.revenue` | Compares current period vs. previous period using custom bar fills [apps/dashboard/src/components/metrics/cards/monthly-revenue-card.tsx:125-131](). |
| `RevenueForecastChart` | `ComposedChart` | `trpc.reports.revenueForecast` | Combines historical actuals with projected data and confidence scores [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx:44-75](). |
| `CategoryExpenseDonutChart`| `PieChart` | `trpc.reports.spending` | Breakdown of expenses by category using a predefined gray scale [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx:42-55](). |

Sources: [apps/dashboard/src/components/charts/burn-rate-chart.tsx:93-176](), [apps/dashboard/src/components/metrics/cards/runway-card.tsx:57-116](), [apps/dashboard/src/components/metrics/cards/revenue-forecast-card.tsx:44-75](), [apps/dashboard/src/components/metrics/cards/category-expenses-card.tsx:42-55]()

## Data Flow and Reporting

Data visualization relies on the `reports` router and shared utilities for formatting and data manipulation.

### Chart Utilities and Formatting

The `chart-utils.ts` file provides centralized logic for styling and formatting:
- **Tick Formatters**: `createCompactTickFormatter` handles large numbers (e.g., "1.2M", "600k") [apps/dashboard/src/components/charts/chart-utils.ts:44-57]().
- **Dynamic Margins**: `useChartMargin` calculates the required left margin based on the maximum text length of the Y-axis ticks [apps/dashboard/src/components/charts/chart-utils.ts:151-186]().
- **X-Axis Formatting**: `formatChartMonth` adds the year (e.g., "Jan '23") if the dataset spans more than 12 months [apps/dashboard/src/components/charts/chart-utils.ts:193-195]().

Sources: [apps/dashboard/src/components/charts/chart-utils.ts:44-195]()

### Natural Language to Code Entity Space

This diagram maps the high-level reporting concepts and schemas used by the Model Context Protocol (MCP) to the specific code entities responsible for fetching and processing the data.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Revenue["'Show me my revenue'"]
        NL_Burn["'What is my burn rate?'"]
        NL_Runway["'How much runway do I have?'"]
    end
    
    subgraph "MCP Tool Layer (apps/api/src/mcp/tools/reports.ts)"
        Tool_Rev["reports_revenue"]
        Tool_Burn["reports_burn_rate"]
        Tool_Runway["reports_runway"]
    end

    subgraph "Schema Layer (apps/api/src/schemas/reports.ts)"
        Sch_Rev["getRevenueSchema"]
        Sch_Burn["getBurnRateSchema"]
        Sch_Runway["getRunwaySchema"]
    end
    
    subgraph "Database Query Layer (packages/db/src/queries/)"
        Query_Rev["getReports(db, { type: 'revenue' })"]
        Query_Burn["getBurnRate(db, ...)"]
        Query_Runway["getRunway(db, ...)"]
    end
    
    NL_Revenue --> Tool_Rev
    NL_Burn --> Tool_Burn
    NL_Runway --> Tool_Runway
    
    Tool_Rev -.-> Sch_Rev
    Tool_Burn -.-> Sch_Burn
    Tool_Runway -.-> Sch_Runway

    Tool_Rev --> Query_Rev
    Tool_Burn --> Query_Burn
    Tool_Runway --> Query_Runway
```

Sources: [apps/api/src/mcp/tools/reports.ts:47-151](), [apps/api/src/schemas/reports.ts:3-115]()

## Dashboard Layout and Customization

The dashboard allows users to customize their chart layout via `MetricsView`.

**Layout Logic:**
- `MetricsView` manages a list of `ChartLayoutItem` containing IDs and `colSpan` values [apps/dashboard/src/components/metrics/metrics-view.tsx:122-124]().
- It uses `normalizeRows` to ensure items fit within a 12-column grid, filling gaps automatically [apps/dashboard/src/components/metrics/metrics-view.tsx:69-105]().
- Layout changes are persisted via `updateMetricsSettingsAction` [apps/dashboard/src/components/metrics/metrics-view.tsx:126-130]().

**Resizing:**
Users can resize charts between predefined spans (4, 6, 8, 12) [apps/dashboard/src/components/metrics/metrics-view.tsx:30](). The `handleResizeChart` function updates the column span and re-normalizes the grid [apps/dashboard/src/components/metrics/metrics-view.tsx:132-144]().

Sources: [apps/dashboard/src/components/metrics/metrics-view.tsx:30-144]()

## Public Metrics and Sharing

Midday supports sharing specific financial metrics via public links.

- `ShareMetricButton` creates shared report links with specific filters [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:79-84]().
- `PublicMetricView` renders charts for non-authenticated users using a simplified layout [apps/dashboard/src/components/public-metric-view.tsx:43-63]().
- `ChartRenderer` selects the appropriate component based on the `ReportType` [apps/dashboard/src/components/public-metric-view.tsx:70-90]().

Sources: [apps/dashboard/src/components/public-metric-view.tsx:43-90](), [apps/dashboard/src/components/metrics/cards/burn-rate-card.tsx:79-84]()

---

# Page: Marketing Website

# Marketing Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/components/login-accordion.tsx](apps/dashboard/src/components/login-accordion.tsx)
- [apps/dashboard/src/components/login-testimonials.tsx](apps/dashboard/src/components/login-testimonials.tsx)
- [apps/dashboard/src/components/login-video-background.tsx](apps/dashboard/src/components/login-video-background.tsx)
- [apps/website/public/stories/speer.jpeg](apps/website/public/stories/speer.jpeg)
- [apps/website/src/app/agents/page.tsx](apps/website/src/app/agents/page.tsx)
- [apps/website/src/app/api/download/route.ts](apps/website/src/app/api/download/route.ts)
- [apps/website/src/app/computer/page.tsx](apps/website/src/app/computer/page.tsx)
- [apps/website/src/app/layout.tsx](apps/website/src/app/layout.tsx)
- [apps/website/src/app/policy/page.tsx](apps/website/src/app/policy/page.tsx)
- [apps/website/src/app/pricing/page.tsx](apps/website/src/app/pricing/page.tsx)
- [apps/website/src/app/robots.ts](apps/website/src/app/robots.ts)
- [apps/website/src/app/sitemap.ts](apps/website/src/app/sitemap.ts)
- [apps/website/src/app/story/page.tsx](apps/website/src/app/story/page.tsx)
- [apps/website/src/app/terms/page.tsx](apps/website/src/app/terms/page.tsx)
- [apps/website/src/app/testimonials/page.tsx](apps/website/src/app/testimonials/page.tsx)
- [apps/website/src/app/updates/[slug]/page.tsx](apps/website/src/app/updates/[slug]/page.tsx)
- [apps/website/src/app/updates/page.tsx](apps/website/src/app/updates/page.tsx)
- [apps/website/src/app/updates/page/[page]/page.tsx](apps/website/src/app/updates/page/[page]/page.tsx)
- [apps/website/src/app/updates/posts/cli.mdx](apps/website/src/app/updates/posts/cli.mdx)
- [apps/website/src/app/updates/posts/midday-computer.mdx](apps/website/src/app/updates/posts/midday-computer.mdx)
- [apps/website/src/components/agents.tsx](apps/website/src/components/agents.tsx)
- [apps/website/src/components/assistant.tsx](apps/website/src/components/assistant.tsx)
- [apps/website/src/components/comparison-page.tsx](apps/website/src/components/comparison-page.tsx)
- [apps/website/src/components/computer.tsx](apps/website/src/components/computer.tsx)
- [apps/website/src/components/customers.tsx](apps/website/src/components/customers.tsx)
- [apps/website/src/components/download.tsx](apps/website/src/components/download.tsx)
- [apps/website/src/components/file-storage.tsx](apps/website/src/components/file-storage.tsx)
- [apps/website/src/components/footer.tsx](apps/website/src/components/footer.tsx)
- [apps/website/src/components/header-integrations-preview.tsx](apps/website/src/components/header-integrations-preview.tsx)
- [apps/website/src/components/header.tsx](apps/website/src/components/header.tsx)
- [apps/website/src/components/inbox.tsx](apps/website/src/components/inbox.tsx)
- [apps/website/src/components/insights.tsx](apps/website/src/components/insights.tsx)
- [apps/website/src/components/invoicing.tsx](apps/website/src/components/invoicing.tsx)
- [apps/website/src/components/pagination.tsx](apps/website/src/components/pagination.tsx)
- [apps/website/src/components/post-status.tsx](apps/website/src/components/post-status.tsx)
- [apps/website/src/components/pre-accounting.tsx](apps/website/src/components/pre-accounting.tsx)
- [apps/website/src/components/pricing.tsx](apps/website/src/components/pricing.tsx)
- [apps/website/src/components/sdks.tsx](apps/website/src/components/sdks.tsx)
- [apps/website/src/components/sections/audio-summary-section.tsx](apps/website/src/components/sections/audio-summary-section.tsx)
- [apps/website/src/components/sections/comparison-hero.tsx](apps/website/src/components/sections/comparison-hero.tsx)
- [apps/website/src/components/sections/faq-section.tsx](apps/website/src/components/sections/faq-section.tsx)
- [apps/website/src/components/sections/pricing-comparison.tsx](apps/website/src/components/sections/pricing-comparison.tsx)
- [apps/website/src/components/sections/testimonials-section.tsx](apps/website/src/components/sections/testimonials-section.tsx)
- [apps/website/src/components/sections/time-savings-section.tsx](apps/website/src/components/sections/time-savings-section.tsx)
- [apps/website/src/components/sections/weekly-audio-section.tsx](apps/website/src/components/sections/weekly-audio-section.tsx)
- [apps/website/src/components/startpage.tsx](apps/website/src/components/startpage.tsx)
- [apps/website/src/components/testimonials.tsx](apps/website/src/components/testimonials.tsx)
- [apps/website/src/components/time-tracking.tsx](apps/website/src/components/time-tracking.tsx)
- [apps/website/src/components/transactions.tsx](apps/website/src/components/transactions.tsx)
- [apps/website/src/components/ui/live-waveform.tsx](apps/website/src/components/ui/live-waveform.tsx)
- [apps/website/src/styles/globals.css](apps/website/src/styles/globals.css)

</details>



The Marketing Website is the public-facing Next.js application deployed at `midday.ai` (running on port 3000 in development). It serves as the primary acquisition channel, providing product information, feature showcases, customer stories, and documentation. It is architecturally separate from the Dashboard application (port 3001).

## Application Architecture

The website is a standalone Next.js App Router application. The homepage is assembled in `StartPage` using dynamic imports for below-the-fold sections to optimize initial load performance. The persistent shell, including the `Header`, `Footer`, and `SunsetBanner`, is rendered by the root layout.

### Component and Route Structure

**Root layout and shell:**

Title: Website Layout Hierarchy
```mermaid
graph TB
    layout["apps/website/src/app/layout.tsx"]
    ThemeProvider["ThemeProvider"]
    NuqsAdapter["NuqsAdapter"]
    Header["Header"]
    main["main (container)"]
    Footer["Footer"]
    Analytics["Analytics (OpenPanel)"]
    SunsetBanner["SunsetBanner"]

    layout --> NuqsAdapter
    NuqsAdapter --> ThemeProvider
    ThemeProvider --> SunsetBanner
    ThemeProvider --> Header
    ThemeProvider --> main
    ThemeProvider --> Footer
    ThemeProvider --> Analytics
```

**Homepage composition in `StartPage`:**

Title: StartPage Component Architecture
```mermaid
graph TB
    StartPage["StartPage (apps/website/src/components/startpage.tsx)"]

    HeroSection["Hero Section (Video + Image Overlays)"]
    InboxMatch["InboxMatchAnimation (Dynamic Import)"]
    InvoicePayment["InvoicePaymentAnimation (Dynamic Import)"]
    TransactionFlow["TransactionFlowAnimation (Dynamic Import)"]
    FeaturesGridSection["FeaturesGridSection (sections/features-grid-section)"]
    TimeSavingsSection["TimeSavingsSection (sections/time-savings-section)"]
    PreAccountingSection["PreAccountingSection (sections/pre-accounting-section)"]
    TestimonialsSection["TestimonialsSection (sections/testimonials-section)"]
    IntegrationsSection["IntegrationsSection (sections/integrations-section)"]

    StartPage --> HeroSection
    StartPage --> InboxMatch
    StartPage --> InvoicePayment
    StartPage --> TransactionFlow
    StartPage --> FeaturesGridSection
    StartPage --> TimeSavingsSection
    StartPage --> PreAccountingSection
    StartPage --> TestimonialsSection
    StartPage --> IntegrationsSection
```

Sources: [apps/website/src/app/layout.tsx:116-154](), [apps/website/src/components/startpage.tsx:12-50](), [apps/website/src/components/startpage.tsx:130-145]()

### Technology Stack

| Technology | Purpose |
|------------|---------|
| Next.js (App Router) | Core Framework |
| Hedvig Letters Sans/Serif | Primary Typography via Google Fonts [apps/website/src/app/layout.tsx:15-33]() |
| `motion/react` | Component animations and transitions [apps/website/src/components/header.tsx:7]() |
| `next-themes` | System/light/dark theme management [apps/website/src/components/footer.tsx:7]() |
| `nuqs` | Type-safe URL search param state [apps/website/src/app/layout.tsx:7]() |
| `@midday/ui` | Shared design system and icons [apps/website/src/app/layout.tsx:2-3]() |
| `@midday/events/client` | Client-side event tracking (OpenPanel) [apps/website/src/components/startpage.tsx:3-4]() |
| Tailwind CSS | Utility-first styling [apps/website/src/styles/globals.css:1-3]() |

Sources: [apps/website/src/app/layout.tsx:1-154](), [apps/website/src/styles/globals.css:1-19]()

## Page Layout and Metadata

### Global Configuration
The root layout (`apps/website/src/app/layout.tsx`) defines the global HTML structure and default SEO metadata.

**Fonts** (loaded via `next/font/google`):
- `--font-hedvig-sans`: `Hedvig_Letters_Sans` [apps/website/src/app/layout.tsx:15-23]()
- `--font-hedvig-serif`: `Hedvig_Letters_Serif` [apps/website/src/app/layout.tsx:25-33]()

**Metadata:**
Default metadata includes a title template `"%s | Midday"` and a base URL derived from `baseUrl` [apps/website/src/app/layout.tsx:35-92](). A JSON-LD `Organization` schema is injected for search engine optimization [apps/website/src/app/layout.tsx:101-114]().

## Navigation and Content

### Header
The `Header` component ([apps/website/src/components/header.tsx]()) handles site-wide navigation. It includes a `HeaderIntegrationsPreview` and a rotating set of testimonials for social proof [apps/website/src/components/header.tsx:12-72]().

**Route Prefetching:**
The header actively prefetches core feature routes (e.g., `/assistant`, `/invoicing`) and app routes (e.g., `/integrations`, `/docs`) to reduce perceived latency [apps/website/src/components/header.tsx:80-100]().

### Homepage (StartPage)
The `StartPage` is the primary landing experience. It features:
- **Interactive Animations**: Dynamic imports of `InboxMatchAnimation`, `InvoicePaymentAnimation`, and `TransactionFlowAnimation` [apps/website/src/components/startpage.tsx:13-27]().
- **Feature Demos**: A set of 7 predefined video walkthroughs including Overview, Transactions, Inbox, Time tracking, Invoicing, Customers, and Files [apps/website/src/components/startpage.tsx:79-128]().
- **State Management**: Tracks video progress, modal states, and active features using React hooks [apps/website/src/components/startpage.tsx:131-145]().

### Agents and CLI Page
The `/agents` route features a specialized design. It renders the `Agents` component which includes an `InfraDiagram` illustrating the relationship between AI Agents, MCP/CLI, and the Midday backbone [apps/website/src/components/agents.tsx:12-77]().

Title: Agent Infrastructure Logic
```mermaid
graph TD
    Agents["Agents (External)"]
    Protocol["MCP / CLI / API"]
    MiddayBackbone["Midday Backbone (The backbone for your business)"]
    
    Invoices["Invoices"]
    Transactions["Transactions"]
    Tracker["Tracker"]
    Customers["Customers"]
    Reports["Reports"]
    Banking["Banking"]
    Exports["Exports"]

    Agents --> Protocol
    Protocol --> MiddayBackbone
    MiddayBackbone --> Invoices
    MiddayBackbone --> Transactions
    MiddayBackbone --> Tracker
    MiddayBackbone --> Customers
    MiddayBackbone --> Reports
    MiddayBackbone --> Banking
    MiddayBackbone --> Exports
```
Sources: [apps/website/src/components/agents.tsx:12-77]()

## Specialized Sections

### Testimonials
Customer stories are managed in `apps/website/src/components/testimonials.tsx` and `apps/website/src/components/sections/testimonials-section.tsx`. Testimonials include metadata such as name, company, country, and detailed "Challenge/Impact" content [apps/website/src/components/testimonials.tsx:6-85]().

### Comparison Pages
The site dynamically generates comparison pages for competitors. These utilize the `ComparisonPage` component and data from `@/data/competitors` [apps/website/src/app/sitemap.ts:82-85]().

### Blog and Updates
The `/updates` section uses MDX for content delivery.
- **Static Generation**: Posts are generated using `getBlogPosts()` and `generateStaticParams()` [apps/website/src/app/updates/[slug]/page.tsx:13-19]().
- **Pagination**: The main updates page supports paginated lists of posts [apps/website/src/app/updates/page.tsx:20-31]().

## Sitemap and SEO
The `sitemap.ts` file programmatically generates URLs for:
- Static routes (About, Story, Terms, etc.) [apps/website/src/app/sitemap.ts:13-52]()
- Blog/Updates posts [apps/website/src/app/sitemap.ts:55-58]()
- Integration pages and categories [apps/website/src/app/sitemap.ts:61-73]()
- Documentation and Comparison pages [apps/website/src/app/sitemap.ts:76-85]()

## Styling and Themes

The website uses a sophisticated CSS configuration in `apps/website/src/styles/globals.css`.

**Syntax Highlighting**:
Custom variables for code blocks (e.g., `--sh-class`, `--sh-keyword`) are defined for both light and dark modes to ensure readability in documentation and blog posts [apps/website/src/styles/globals.css:9-32]().

**Animations**:
Utility animations like `pulse-glow`, `fadeInBlur`, and `fadeInScale` are defined for interactive UI elements [apps/website/src/styles/globals.css:34-68]().

**Accessibility**:
The CSS includes a `prefers-reduced-motion` media query that disables or simplifies animations for users with motion sensitivities [apps/website/src/styles/globals.css:206-220]().

Sources: [apps/website/src/styles/globals.css:1-220](), [apps/website/src/app/layout.tsx:136-141](), [apps/website/src/components/footer.tsx:11]()

---

# Page: API Service

# API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/trpc/oauth-applications.test.ts](apps/api/src/__tests__/trpc/oauth-applications.test.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/api/src/rest/middleware/primary-read-after-write.ts](apps/api/src/rest/middleware/primary-read-after-write.ts)
- [apps/api/src/rest/routers/bank-accounts.ts](apps/api/src/rest/routers/bank-accounts.ts)
- [apps/api/src/rest/routers/customers.ts](apps/api/src/rest/routers/customers.ts)
- [apps/api/src/rest/routers/files/download.ts](apps/api/src/rest/routers/files/download.ts)
- [apps/api/src/rest/routers/invoice-payments.ts](apps/api/src/rest/routers/invoice-payments.ts)
- [apps/api/src/rest/routers/invoices.ts](apps/api/src/rest/routers/invoices.ts)
- [apps/api/src/rest/routers/notifications.ts](apps/api/src/rest/routers/notifications.ts)
- [apps/api/src/rest/routers/oauth.ts](apps/api/src/rest/routers/oauth.ts)
- [apps/api/src/rest/routers/search.ts](apps/api/src/rest/routers/search.ts)
- [apps/api/src/rest/routers/tags.ts](apps/api/src/rest/routers/tags.ts)
- [apps/api/src/rest/routers/teams.ts](apps/api/src/rest/routers/teams.ts)
- [apps/api/src/rest/routers/tracker-entries.ts](apps/api/src/rest/routers/tracker-entries.ts)
- [apps/api/src/rest/routers/transactions.ts](apps/api/src/rest/routers/transactions.ts)
- [apps/api/src/rest/routers/users.ts](apps/api/src/rest/routers/users.ts)
- [apps/api/src/schemas/oauth-flow.ts](apps/api/src/schemas/oauth-flow.ts)
- [apps/api/src/schemas/tracker-entries.ts](apps/api/src/schemas/tracker-entries.ts)
- [apps/api/src/schemas/transactions.ts](apps/api/src/schemas/transactions.ts)
- [apps/api/src/schemas/users.ts](apps/api/src/schemas/users.ts)
- [apps/api/src/trpc/init.ts](apps/api/src/trpc/init.ts)
- [apps/api/src/trpc/middleware/primary-read-after-write.ts](apps/api/src/trpc/middleware/primary-read-after-write.ts)
- [apps/api/src/trpc/middleware/team-permission.ts](apps/api/src/trpc/middleware/team-permission.ts)
- [apps/api/src/trpc/routers/oauth-applications.ts](apps/api/src/trpc/routers/oauth-applications.ts)
- [apps/api/src/trpc/routers/user.ts](apps/api/src/trpc/routers/user.ts)
- [apps/api/src/utils/db-retry.ts](apps/api/src/utils/db-retry.ts)
- [apps/api/src/utils/logger.ts](apps/api/src/utils/logger.ts)
- [apps/api/src/utils/request-trace.ts](apps/api/src/utils/request-trace.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/apps/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/apps/page.tsx)
- [apps/dashboard/src/components/app-connection-toast.tsx](apps/dashboard/src/components/app-connection-toast.tsx)
- [apps/dashboard/src/components/apps-header.tsx](apps/dashboard/src/components/apps-header.tsx)
- [apps/dashboard/src/components/apps-tabs.tsx](apps/dashboard/src/components/apps-tabs.tsx)
- [apps/dashboard/src/components/apps.tsx](apps/dashboard/src/components/apps.tsx)
- [apps/dashboard/src/components/forms/oauth-application-form.tsx](apps/dashboard/src/components/forms/oauth-application-form.tsx)
- [apps/dashboard/src/components/search-field.tsx](apps/dashboard/src/components/search-field.tsx)
- [apps/dashboard/src/hooks/use-team.ts](apps/dashboard/src/hooks/use-team.ts)
- [apps/dashboard/src/hooks/use-user.ts](apps/dashboard/src/hooks/use-user.ts)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [packages/app-store/src/index.ts](packages/app-store/src/index.ts)
- [packages/cache/src/team-cache.ts](packages/cache/src/team-cache.ts)
- [packages/db/migrations/0025_add_transactions_reports_index.sql](packages/db/migrations/0025_add_transactions_reports_index.sql)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/instrument.ts](packages/db/src/instrument.ts)
- [packages/db/src/queries/oauth-applications.ts](packages/db/src/queries/oauth-applications.ts)
- [packages/db/src/queries/oauth-flow.ts](packages/db/src/queries/oauth-flow.ts)
- [packages/db/src/replicas.ts](packages/db/src/replicas.ts)
- [packages/encryption/src/index.ts](packages/encryption/src/index.ts)
- [packages/job-client/src/queues.ts](packages/job-client/src/queues.ts)
- [packages/supabase/src/client/client.ts](packages/supabase/src/client/client.ts)
- [packages/supabase/src/client/middleware.ts](packages/supabase/src/client/middleware.ts)
- [packages/supabase/src/client/server.ts](packages/supabase/src/client/server.ts)
- [packages/supabase/src/utils/account-matching.ts](packages/supabase/src/utils/account-matching.ts)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/fetch-with-retry.ts](packages/trpc/src/fetch-with-retry.ts)
- [packages/ui/src/components/button.tsx](packages/ui/src/components/button.tsx)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)

</details>



The API Service is a Hono-based HTTP server running on Bun that provides type-safe RPC endpoints via tRPC and REST endpoints via OpenAPI. It serves as the primary backend for the Dashboard and external integrations.

The service is located at `apps/api` and listens on port `3003` by default [apps/api/src/index.ts:241]().

## Overview and Architecture

The API Service uses `OpenAPIHono` as its web framework, with tRPC mounted at `/trpc/*` via `@hono/trpc-server` [apps/api/src/index.ts:103-126](). REST routes are registered under `rest/routers` [apps/api/src/index.ts:21]().

**Architecture: Request Routing and Framework Integration**

```mermaid
graph TB
    subgraph "apps/api/src/index.ts"
        App["OpenAPIHono<Context>"]
        
        subgraph "Global Middleware"
            httpLogger["httpLogger()"]
            secureHeaders["secureHeaders()"]
            cors["cors()"]
        end
        
        subgraph "Route Handlers"
            TRPCMount["/trpc/* - trpcServer()"]
            RESTMount["/ - routers (REST)"]
            HealthReady["/health/ready"]
            OpenAPIDoc["/openapi - OpenAPI JSON"]
            ScalarUI["/ - Scalar UI"]
        end
        
        subgraph "tRPC Layer"
            appRouter["appRouter"]
            createTRPCContext["createTRPCContext"]
        end
    end

    subgraph "Clients"
        Dashboard["Dashboard (trpc/client)"]
        ExternalHTTP["External REST Clients"]
    end

    Dashboard -->|"POST /trpc/*"| TRPCMount
    ExternalHTTP -->|"GET/POST /v1/..."| RESTMount

    App --> httpLogger
    App --> secureHeaders
    App --> cors
    App --> TRPCMount
    App --> RESTMount
    App --> HealthReady
    App --> OpenAPIDoc
    App --> ScalarUI

    TRPCMount --> appRouter
    TRPCMount --> createTRPCContext
```

Sources: [apps/api/src/index.ts:1-126](), [apps/api/src/index.ts:21-25]()

## Technology Stack

### Core Framework
- **Hono**: Uses `OpenAPIHono` for Zod-driven OpenAPI documentation [apps/api/src/index.ts:29]().
- **Bun**: Runtime for native TypeScript execution and performance.
- **tRPC**: Mounted as a Hono middleware to provide end-to-end type safety for the Next.js Dashboard [apps/api/src/index.ts:103-126]().

### Middleware Chain
1. **`httpLogger`**: Structured request/response logging [apps/api/src/index.ts:31]().
2. **`secureHeaders`**: Configures security headers like `crossOriginResourcePolicy` [apps/api/src/index.ts:33-36]().
3. **`cors`**: Configures allowed origins from `ALLOWED_API_ORIGINS` and exposes headers like `Server-Timing` [apps/api/src/index.ts:38-69]().
4. **`Server-Timing`**: Custom middleware for `/trpc/*` that calculates procedure duration and exposes it via headers [apps/api/src/index.ts:76-99]().

Sources: [apps/api/src/index.ts:29-101]()

## tRPC Context and Procedures

### Context Creation
The `createTRPCContext` function [apps/api/src/trpc/init.ts:32-80]() assembles the data required for each procedure:

| Field | Source | Description |
|-------|--------|-------------|
| `session` | `verifyAccessToken` | Validates Supabase JWT from Authorization header [apps/api/src/trpc/init.ts:48]() |
| `db` | `db` singleton | Drizzle ORM client with primary/replica support [apps/api/src/trpc/init.ts:73]() |
| `forcePrimary` | `x-force-primary` | Header to bypass replicas for read-after-write consistency [apps/api/src/trpc/init.ts:56]() |
| `isInternalRequest` | `x-internal-key` | Validates internal service-to-service calls [apps/api/src/trpc/init.ts:42-45]() |

### Procedure Types
The API defines specialized procedure types to enforce security boundaries:

- **`publicProcedure`**: No authentication required [apps/api/src/trpc/init.ts:120-122]().
- **`protectedProcedure`**: Requires a valid user session and team membership [apps/api/src/trpc/init.ts:124-141]().
- **`internalProcedure`**: Exclusively for service-to-service calls (e.g., Workers) via `INTERNAL_API_KEY` [apps/api/src/trpc/init.ts:149-162]().
- **`protectedOrInternalProcedure`**: Accepts either a user session or an internal key [apps/api/src/trpc/init.ts:169-189]().

Sources: [apps/api/src/trpc/init.ts:32-189]()

## Team Permission Middleware

The `withTeamPermission` middleware ensures users only access data belonging to their active team [apps/api/src/trpc/middleware/team-permission.ts:125-164]().

**Permission Resolution Logic**
1. **Deduplication**: Uses a `WeakMap` (`resolveCache`) to ensure permission checks run once per batched request [apps/api/src/trpc/middleware/team-permission.ts:16]().
2. **Database Lookup**: Fetches user membership via `usersOnTeams` relation [apps/api/src/trpc/middleware/team-permission.ts:42-58]().
3. **Redis Caching**: Checks `teamCache` (key: `user:{userId}:team:{teamId}`) to avoid repeated DB hits [apps/api/src/trpc/middleware/team-permission.ts:80-92]().
4. **Enforcement**: Throws `TRPCError({ code: "FORBIDDEN" })` if access is denied [apps/api/src/trpc/middleware/team-permission.ts:103-106]().

Sources: [apps/api/src/trpc/middleware/team-permission.ts:12-123]()

## REST API and OpenAPI

The REST layer provides traditional endpoints for external integrations and specific dashboard features.

### Router Structure
REST routes are organized by domain and mounted in `apps/api/src/rest/routers/index.ts`.
- **Invoices**: `GET /invoices`, `POST /invoices/draft`, `GET /invoices/summary` [apps/api/src/rest/routers/invoices.ts:45-206]().
- **Teams**: `GET /teams`, `GET /teams/{id}`, `PATCH /teams/{id}` [apps/api/src/rest/routers/teams.ts:23-157]().
- **OAuth**: Implements RFC 7591 Dynamic Client Registration and authorization flows [apps/api/src/rest/routers/oauth.ts:72-232]().

### Validation and Response
REST endpoints use `withRequiredScope` middleware for OAuth scope enforcement [apps/api/src/rest/routers/teams.ts:42](). Responses are validated against Zod schemas using `validateResponse` to ensure contract compliance [apps/api/src/rest/routers/teams.ts:50]().

**Code Entity Mapping: REST Implementation**

```mermaid
graph LR
    subgraph "REST Routing (apps/api/src/rest/routers/)"
        Router["teamsRouter"]
        Route1["listTeams (GET /)"]
        Route2["getTeamById (GET /{id})"]
        Route3["updateTeamById (PATCH /{id})"]
    end

    subgraph "Logic & Data (packages/db/src/queries/)"
        Q1["getTeamsByUserId"]
        Q2["getTeamById"]
        Q3["updateTeamById"]
        Q4["hasTeamAccess"]
    end

    Router --> Route1
    Router --> Route2
    Router --> Route3

    Route1 --> Q1
    Route2 --> Q4
    Route2 --> Q2
    Route3 --> Q4
    Route3 --> Q3
```

Sources: [apps/api/src/rest/routers/teams.ts:44-156](), [apps/api/src/rest/routers/invoices.ts:69-205](), [apps/api/src/rest/routers/oauth.ts:1-157]()

## Database Interaction and Consistency

### Read-After-Write Consistency
The API handles PostgreSQL replication lag using the `withPrimaryReadAfterWrite` middleware [apps/api/src/trpc/middleware/primary-read-after-write.ts](). If a request includes the `x-force-primary` header (set by the Dashboard after mutations), the context's `db` instance is forced to use the primary node [apps/api/src/trpc/init.ts:56]().

### Connection Pooling
The service manages connections to primary and regional replicas (e.g., `europe-west4`, `us-east4`) via `pg.Pool` [packages/db/src/client.ts:104-135](). Pool stats are monitored and logged during high-performance debugging [packages/db/src/client.ts:196-211]().

**Database Client Configuration**

| Config | Value (Production) | Description |
|--------|--------------------|-------------|
| `max` | 40 | Maximum connections in the pool [packages/db/src/client.ts:19]() |
| `min` | 8 | Minimum connections to maintain [packages/db/src/client.ts:20]() |
| `idleTimeoutMillis` | 30000 | Time before closing idle connections [packages/db/src/client.ts:21]() |

Sources: [packages/db/src/client.ts:18-211](), [apps/api/src/trpc/init.ts:56](), [apps/api/src/trpc/middleware/primary-read-after-write.ts]()

## Internal Service Communication

The API provides an `internalProcedure` for service-to-service calls, specifically for components like BullMQ workers or Trigger.dev tasks that need to bypass user authentication but require system-level access.

**Service Communication Flow**

```mermaid
graph LR
    subgraph "Internal Services"
        Worker["BullMQ Worker"]
        Trigger["Trigger.dev Job"]
    end

    subgraph "API Service"
        Procedure["internalProcedure"]
        KeyAuth["safeCompare(x-internal-key, INTERNAL_API_KEY)"]
        DB["primaryDb"]
    end

    Worker -->|"x-internal-key"| Procedure
    Trigger -->|"x-internal-key"| Procedure
    Procedure --> KeyAuth
    KeyAuth --> DB
```

Sources: [apps/api/src/trpc/init.ts:149-162](), [apps/api/src/trpc/init.ts:42-45](), [packages/trpc/src/fetch-with-retry.ts:31-53]()

### Reliability and Retries
For service-to-service calls over Railway private networking, the `fetchWithRetry` utility is used [packages/trpc/src/fetch-with-retry.ts:31](). It handles transient networking issues like `ECONNRESET` or `ETIMEDOUT` with exponential backoff [packages/trpc/src/fetch-with-retry.ts:1-30]().

Sources: [packages/trpc/src/fetch-with-retry.ts:1-53]()

---

# Page: Worker and Jobs Services

# Worker and Jobs Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/page.tsx)
- [apps/dashboard/src/components/export-all-data.tsx](apps/dashboard/src/components/export-all-data.tsx)
- [apps/dashboard/src/components/export-status.tsx](apps/dashboard/src/components/export-status.tsx)
- [apps/dashboard/src/store/export.ts](apps/dashboard/src/store/export.ts)
- [apps/worker/src/index.ts](apps/worker/src/index.ts)
- [apps/worker/src/processors/base.ts](apps/worker/src/processors/base.ts)
- [apps/worker/src/processors/invoices/generate-recurring.ts](apps/worker/src/processors/invoices/generate-recurring.ts)
- [apps/worker/src/processors/transactions/export-team-data.ts](apps/worker/src/processors/transactions/export-team-data.ts)
- [apps/worker/src/processors/transactions/index.ts](apps/worker/src/processors/transactions/index.ts)
- [apps/worker/src/processors/transactions/update-base-currency.ts](apps/worker/src/processors/transactions/update-base-currency.ts)
- [apps/worker/src/queues/inbox.config.ts](apps/worker/src/queues/inbox.config.ts)
- [apps/worker/src/schemas/transactions.ts](apps/worker/src/schemas/transactions.ts)
- [apps/worker/src/utils/db-retry.ts](apps/worker/src/utils/db-retry.ts)
- [apps/worker/src/utils/error-details.ts](apps/worker/src/utils/error-details.ts)
- [packages/db/src/worker-client.ts](packages/db/src/worker-client.ts)
- [packages/email/emails/transactions-exported.tsx](packages/email/emails/transactions-exported.tsx)
- [packages/email/tsconfig.json](packages/email/tsconfig.json)
- [packages/jobs/tsconfig.json](packages/jobs/tsconfig.json)
- [packages/notifications/src/types/transactions-exported.ts](packages/notifications/src/types/transactions-exported.ts)
- [packages/workbench/src/core/queue-manager.ts](packages/workbench/src/core/queue-manager.ts)

</details>



The Worker and Jobs services handle asynchronous and background processing in Midday. The **Worker Service** uses BullMQ for queue-based task processing (e.g., exports, imports, and attachment processing), while the **Jobs Service** uses Trigger.dev for scheduled and long-running tasks such as bank synchronization and recurring invoice generation.

## System Architecture

Midday separates synchronous request-response operations from asynchronous background processing to prevent API timeouts and enable reliable retries.

```mermaid
graph TB
    subgraph "Trigger Points"
        API["API Service<br/>@midday/api"]
        Dashboard["Dashboard App<br/>@midday/dashboard"]
        Schedule["Trigger.dev Schedules"]
    end
    
    subgraph "Worker Service - BullMQ"
        WorkerApp["Worker App<br/>apps/worker"]
        Redis["Redis Connection<br/>getRedisConnection()"]
    end
    
    subgraph "Jobs Service - Trigger.dev"
        JobsPkg["@midday/jobs<br/>Trigger.dev tasks"]
        TransactionSync["Transaction Sync<br/>Bank feeds"]
    end
    
    subgraph "Processors"
        InboxProc["InboxQueueConfig<br/>process-attachment"]
        ExportProc["ExportTeamDataProcessor<br/>export-team-data"]
    end
    
    API -->|enqueue| Redis
    Dashboard -->|trigger| API
    Schedule --> TransactionSync
    
    Redis -->|poll| WorkerApp
    WorkerApp --> InboxProc
    WorkerApp --> ExportProc
```

**Sources:** [apps/worker/src/index.ts:1-10](), [apps/worker/src/config.ts:1-10](), [apps/worker/src/queues/inbox.config.ts:49-56]()

## Worker Service Architecture

The Worker Service (`apps/worker/`) is a dedicated application optimized for concurrent job processing. It uses a specialized database connection pool to handle the high throughput of background tasks.

### Database Connection Management
Unlike the standard application client, the worker uses a specialized pool via `worker-client.ts`.

- **Pool Optimization**: Configured with a `max` of 50 connections in production and 10 in development [packages/db/src/worker-client.ts:23-25]().
- **Idle Handling**: Set with an `idleTimeoutMillis` of 60 seconds and `allowExitOnIdle: true` to manage resources efficiently [packages/db/src/worker-client.ts:26-32]().
- **Replica Routing**: Workers route all reads through the primary pool via `executeOnReplica` to ensure read-after-write consistency, as workers often perform heavy writes followed by immediate reads [packages/db/src/worker-client.ts:106-118]().

**Sources:** [packages/db/src/worker-client.ts:1-137]()

### Queue Configurations
The worker categorizes jobs into specific queues with tailored `WorkerOptions`.

| Queue Name | Concurrency | Lock Duration | Purpose |
|-----------|-------------|---------------|---------|
| `inbox` | 50 | 11 minutes | Document extraction and attachment processing [apps/worker/src/queues/inbox.config.ts:39-40](). |
| `inbox-provider` | 10 | Standard | Gmail/Outlook provider sync jobs [apps/worker/src/queues/inbox.config.ts:86-88](). |

**Sources:** [apps/worker/src/queues/inbox.config.ts:37-46](), [apps/worker/src/queues/inbox.config.ts:96-112]()

## Key Worker Processors

Processors are mapped to job names in the `transactionProcessors` registry [apps/worker/src/processors/transactions/index.ts:27-36]().

### Team Data Export
The `ExportTeamDataProcessor` generates a comprehensive ZIP archive of a team's financial data.

1. **Data Gathering**: Fetches transactions, invoices, documents, customers, and tracker records [apps/worker/src/processors/transactions/export-team-data.ts:89-102]().
2. **CSV Generation**: Flattens nested database objects into CSV strings using `writeToString` [apps/worker/src/processors/transactions/export-team-data.ts:194-197]().
3. **Archive Creation**: Uses `archiver` to build a ZIP in memory. It specifically avoids streaming directly to storage to prevent timeouts during the data-gathering phase [apps/worker/src/processors/transactions/export-team-data.ts:177-190]().
4. **Attachment Inclusion**: Iterates through transaction attachments, downloading blobs from Supabase storage and appending them to the ZIP [apps/worker/src/processors/transactions/export-team-data.ts:206-214]().

**Sources:** [apps/worker/src/processors/transactions/export-team-data.ts:67-216](), [apps/worker/src/processors/transactions/index.ts:27-36]()

## UI Integration and Real-time Status

The Dashboard application interacts with the worker system through a dedicated store and status components.

### Export State Management
The `useExportStore` tracks active background tasks [apps/dashboard/src/store/export.ts:23-31]().
- `exportType`: Can be `file`, `accounting`, or `team-data` [apps/dashboard/src/store/export.ts:3-9]().
- `runId`: The unique identifier for the BullMQ job or Trigger.dev run [apps/dashboard/src/store/export.ts:6]().

### Status Monitoring
The `ExportStatus` component monitors the lifecycle of a job using the `useJobStatus` hook [apps/dashboard/src/components/export-status.tsx:88-91]().

- **Progress Tracking**: Updates a "progress" variant toast as the job reports completion percentages [apps/dashboard/src/components/export-status.tsx:181-193]().
- **Completion**: Upon completion, the component plays a success sound and invalidates tRPC queries for `documents` and `search` to ensure the new export appears in the UI [apps/dashboard/src/components/export-status.tsx:232-244]().

**Sources:** [apps/dashboard/src/store/export.ts:1-32](), [apps/dashboard/src/components/export-status.tsx:81-250]()

## Queue Management (Workbench)

For administrative oversight, the `QueueManager` provides a technical interface to the underlying Redis-backed BullMQ system.

- **Efficiency**: Uses `zrangebyscore` on Redis sorted sets (e.g., `bull:queueName:completed`) to fetch jobs by time range without loading the entire queue into memory [packages/workbench/src/core/queue-manager.ts:132-142]().
- **Caching**: Implements `LRUCache` for expensive metrics calculations with a 5-minute TTL [packages/workbench/src/core/queue-manager.ts:44-50]().
- **Polling**: Provides `getQuickCounts` for lightweight status polling of waiting, active, and failed jobs [packages/workbench/src/core/queue-manager.ts:245-251]().

**Sources:** [packages/workbench/src/core/queue-manager.ts:30-255]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/rest/routers/desktop.ts](apps/api/src/rest/routers/desktop.ts)
- [apps/api/src/rest/routers/index.ts](apps/api/src/rest/routers/index.ts)
- [apps/desktop/index.html](apps/desktop/index.html)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src-tauri/Cargo.lock](apps/desktop/src-tauri/Cargo.lock)
- [apps/desktop/src-tauri/Cargo.toml](apps/desktop/src-tauri/Cargo.toml)
- [apps/desktop/src-tauri/src/lib.rs](apps/desktop/src-tauri/src/lib.rs)
- [apps/desktop/src-tauri/tauri.conf.json](apps/desktop/src-tauri/tauri.conf.json)
- [packages/accounting/package.json](packages/accounting/package.json)
- [packages/app-store/package.json](packages/app-store/package.json)
- [packages/banking/package.json](packages/banking/package.json)
- [packages/db/src/utils/search-query.ts](packages/db/src/utils/search-query.ts)

</details>



## Purpose and Scope

The Midday Desktop application is a native wrapper for the Midday financial platform, built using the **Tauri v2** framework [apps/desktop/package.json:19](). It provides a standalone desktop experience by wrapping the web-based Dashboard while enabling deep operating system integrations, such as system tray access, global shortcuts, and native deep linking [apps/desktop/src-tauri/tauri.conf.json:32-44]().

The application leverages Rust for the native backend (the "Core") and React 19 for the frontend interface [apps/desktop/package.json:28-29]().

## System Architecture

The desktop application functions as a native shell that interacts with the Midday API and local OS APIs through Tauri's Inter-Process Communication (IPC) bridge.

### Code Entity Relationship Diagram

This diagram maps the high-level desktop components to their specific implementation files and modules.

```mermaid
graph TD
    subgraph "Native Layer (Rust - midday_lib)"
        Main["lib.rs"]
        UpdaterPlugin["tauri-plugin-updater"]
        DeepLinkPlugin["tauri-plugin-deep-link"]
        Tray["TrayIconBuilder"]
        SearchWin["create_preloaded_search_window"]
        UpdateCmd["check_for_updates"]
    end

    subgraph "Web Layer (React/Vite)"
        AppUI["index.html"]
        MainTSX["main.tsx"]
        Vite["vite.config.ts"]
    end

    subgraph "Remote API (apps/api)"
        UpdateRouter["desktopRouter"]
        UpdateManifest["GET /update"]
        DownloadProxy["GET /update/download"]
    end

    Main -->|Manages| SearchWin
    Main -->|Configures| Tray
    Main -->|Registers| DeepLinkPlugin
    Main -->|Invokes| UpdateCmd
    UpdateCmd -->|Uses| UpdaterPlugin
    
    UpdaterPlugin -->|Fetches Manifest| UpdateManifest
    UpdateManifest -->|Part of| UpdateRouter
    DownloadProxy -->|Part of| UpdateRouter
    
    Vite -->|Builds| AppUI
    AppUI -->|Loads| MainTSX
    MainTSX -->|IPC Commands| Main
```

**Sources:** [apps/desktop/src-tauri/src/lib.rs:1-15](), [apps/desktop/src-tauri/Cargo.toml:14-34](), [apps/api/src/rest/routers/desktop.ts:53-64](), [apps/desktop/index.html:10-14](), [apps/desktop/package.json:35-37]()

## Core Implementation Details

### Window Management and Search
The application maintains a specialized "Search Window" state, allowing for a spotlight-like interface that can be toggled via global shortcuts or the system tray [apps/desktop/src-tauri/src/lib.rs:17-19]().

- `show_window`: A Tauri command that ensures the "main" webview window is visible and focused [apps/desktop/src-tauri/src/lib.rs:20-39]().
- `toggle_search_window`: Handles the logic for showing/hiding the search interface. It includes logic to pre-load the window if it doesn't exist and emits `search-window-open` events to the frontend [apps/desktop/src-tauri/src/lib.rs:141-197]().
- `position_window_on_current_monitor`: Logic to ensure the search window appears centered on the user's active display by calculating physical positions [apps/desktop/src-tauri/src/lib.rs:201]().

### Update System
Midday implements a custom update flow that proxies GitHub releases through the Midday API. This architecture allows the app to fetch updates from private repositories (using `GITHUB_RELEASE_TOKEN`) and provides a consistent manifest format [apps/api/src/rest/routers/desktop.ts:41-51]().

| Function/Endpoint | Location | Role |
| :--- | :--- | :--- |
| `check_for_updates` | `lib.rs:88` | Manual check triggered by user via tray menu. |
| `silent_update_check` | `lib.rs:66` | Periodic background check that only prompts if an update is found. |
| `prompt_and_install_update` | `lib.rs:44` | Displays a native dialog using `tauri_plugin_dialog` for confirmation. |
| `GET /update` | `desktop.ts:55` | API endpoint that returns the Tauri-compatible `updateManifestSchema`. |
| `GET /update/download` | `desktop.ts:152` | Proxies artifact downloads from GitHub to the client. |

**Sources:** [apps/desktop/src-tauri/src/lib.rs:44-139](), [apps/api/src/rest/routers/desktop.ts:7-148](), [apps/desktop/src-tauri/Cargo.toml:30-31]()

## Deep Linking and OS Integration

The application registers the `midday://` protocol scheme via the `tauri-plugin-deep-link` [apps/desktop/src-tauri/tauri.conf.json:33-37](). This allows external triggers to pass data directly into the desktop runtime.

### Deep Link Flow

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Plugin as "tauri-plugin-deep-link"
    participant Lib as "lib.rs (midday_lib)"
    participant Web as "Webview (React)"

    OS->>Plugin: "Open midday://auth-callback?token=..."
    Plugin->>Lib: "Trigger on_open_url"
    Lib->>Web: "Emit 'deep-link' event"
    Web->>Web: "Process URL and navigate"
```

**Sources:** [apps/desktop/src-tauri/tauri.conf.json:32-37](), [apps/desktop/package.json:20](), [apps/desktop/src-tauri/src/lib.rs:8]()

## Desktop API Router

The `desktopRouter` in the API service handles the heavy lifting for the updater system [apps/api/src/rest/routers/desktop.ts:4]().

Key logic in `desktopRouter`:
1. **Manifest Rewriting**: It fetches the original `latest.json` asset from GitHub and rewrites the `url` fields to proxy through the Midday API (`/desktop/update/download`) [apps/api/src/rest/routers/desktop.ts:131-143]().
2. **Signature Preservation**: The manifest includes the cryptographic `signature` required by Tauri to verify the authenticity of the binary [apps/api/src/rest/routers/desktop.ts:13-23]().
3. **Download Proxying**: Validates that requested download URLs strictly belong to the `midday-ai/midday` repository to prevent open-redirect vulnerabilities [apps/api/src/rest/routers/desktop.ts:207-217]().

**Sources:** [apps/api/src/rest/routers/desktop.ts:1-241](), [apps/api/src/rest/routers/index.ts:37]()

## Development and Build

The application uses a hybrid build system: Vite for the React frontend and Cargo for the Rust native layer [apps/desktop/package.json:7-16]().

### Scripts
- `tauri:dev`: Runs the app in development mode with `MIDDAY_ENV=development` [apps/desktop/package.json:11]().
- `tauri:build:prod`: Compiles the final production binaries for all targets [apps/desktop/package.json:16]().

### Build Configuration
The `tauri.conf.json` defines the security and capability boundaries:
- **Identifier**: `ai.midday.app` [apps/desktop/src-tauri/tauri.conf.json:4]().
- **Security**: `dangerousDisableAssetCspModification` is set to true to allow the webview to load the dashboard assets, and `macOSPrivateApi` is enabled for advanced window effects [apps/desktop/src-tauri/tauri.conf.json:6-10]().
- **Updater**: Configured with a `pubkey` for verifying update signatures and an endpoint pointing to the Midday API [apps/desktop/src-tauri/tauri.conf.json:39-40]().

**Sources:** [apps/desktop/package.json:1-39](), [apps/desktop/src-tauri/tauri.conf.json:1-45]()

---

# Page: Core Systems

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

# Page: Authentication and Session Management

# Authentication and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/trpc/init.ts](apps/api/src/trpc/init.ts)
- [apps/api/src/trpc/middleware/primary-read-after-write.ts](apps/api/src/trpc/middleware/primary-read-after-write.ts)
- [apps/api/src/trpc/middleware/team-permission.ts](apps/api/src/trpc/middleware/team-permission.ts)
- [apps/api/src/trpc/routers/user.ts](apps/api/src/trpc/routers/user.ts)
- [apps/api/src/utils/db-retry.ts](apps/api/src/utils/db-retry.ts)
- [apps/dashboard/src/actions/mfa-verify-action.ts](apps/dashboard/src/actions/mfa-verify-action.ts)
- [apps/dashboard/src/actions/unenroll-mfa-action.ts](apps/dashboard/src/actions/unenroll-mfa-action.ts)
- [apps/dashboard/src/actions/verify-otp-action.ts](apps/dashboard/src/actions/verify-otp-action.ts)
- [apps/dashboard/src/app/[locale]/(public)/login/page.tsx](apps/dashboard/src/app/[locale]/(public)/login/page.tsx)
- [apps/dashboard/src/app/api/auth/callback/route.ts](apps/dashboard/src/app/api/auth/callback/route.ts)
- [apps/dashboard/src/components/app-connection-toast.tsx](apps/dashboard/src/components/app-connection-toast.tsx)
- [apps/dashboard/src/components/enroll-mfa.tsx](apps/dashboard/src/components/enroll-mfa.tsx)
- [apps/dashboard/src/components/mfa-list.tsx](apps/dashboard/src/components/mfa-list.tsx)
- [apps/dashboard/src/components/mfa-settings-list.tsx](apps/dashboard/src/components/mfa-settings-list.tsx)
- [apps/dashboard/src/components/modals/add-new-device.tsx](apps/dashboard/src/components/modals/add-new-device.tsx)
- [apps/dashboard/src/components/otp-sign-in.tsx](apps/dashboard/src/components/otp-sign-in.tsx)
- [apps/dashboard/src/components/remove-mfa-button.tsx](apps/dashboard/src/components/remove-mfa-button.tsx)
- [apps/dashboard/src/components/unenroll-mfa.tsx](apps/dashboard/src/components/unenroll-mfa.tsx)
- [apps/dashboard/src/components/verify-mfa.tsx](apps/dashboard/src/components/verify-mfa.tsx)
- [apps/dashboard/src/hooks/use-team.ts](apps/dashboard/src/hooks/use-team.ts)
- [apps/dashboard/src/hooks/use-user.ts](apps/dashboard/src/hooks/use-user.ts)
- [apps/dashboard/src/utils/constants.ts](apps/dashboard/src/utils/constants.ts)
- [apps/dashboard/src/utils/new-user-gate.ts](apps/dashboard/src/utils/new-user-gate.ts)
- [packages/cache/src/team-cache.ts](packages/cache/src/team-cache.ts)
- [packages/db/migrations/0025_add_transactions_reports_index.sql](packages/db/migrations/0025_add_transactions_reports_index.sql)
- [packages/db/src/instrument.ts](packages/db/src/instrument.ts)
- [packages/db/src/queries/users-on-team.ts](packages/db/src/queries/users-on-team.ts)
- [packages/encryption/src/index.ts](packages/encryption/src/index.ts)
- [packages/ui/src/components/calendar.tsx](packages/ui/src/components/calendar.tsx)
- [packages/ui/src/components/date-range-picker.tsx](packages/ui/src/components/date-range-picker.tsx)
- [packages/ui/src/components/input-otp.tsx](packages/ui/src/components/input-otp.tsx)

</details>



## Purpose and Scope

This document details the authentication and session management system in Midday's Dashboard and API applications. The system leverages Supabase Auth for user authentication, implements custom middleware for session validation and MFA enforcement, manages OAuth callback flows, and uses strategic cookie-based mechanisms to handle provider preferences and database replication lag.

## Authentication Architecture Overview

The authentication system integrates Supabase Auth with Next.js middleware and tRPC procedures to create a multi-layered security model. All requests pass through middleware that validates sessions and enforces MFA requirements.

```mermaid
graph TB
    Request["Incoming Request"]
    Middleware["middleware.ts<br/>updateSession()"]
    
    subgraph "Session Validation"
        GetSession["supabase.auth.getSession()"]
        SessionCheck{"Session<br/>exists?"}
    end
    
    subgraph "MFA Check"
        GetMFA["supabase.auth.mfa.getAuthenticatorAssuranceLevel()"]
        MFACheck{"Requires<br/>AAL2?"}
    end
    
    subgraph "Redirect Targets"
        Login["/login?return_to=..."]
        MFAVerify["/mfa/verify?return_to=..."]
        Protected["Protected Page"]
    end
    
    Request --> Middleware
    Middleware --> GetSession
    GetSession --> SessionCheck
    
    SessionCheck -->|"No session"| Login
    SessionCheck -->|"Has session"| GetMFA
    
    GetMFA --> MFACheck
    MFACheck -->|"nextLevel === aal2"| MFAVerify
    MFACheck -->|"Verified"| Protected
    
    Login -.->|"After auth"| Callback["/api/auth/callback"]
    Callback --> Middleware
```

**Diagram: Request Authentication Flow**

The core authentication logic resides in `middleware.ts`, which refreshes the session if needed and retrieves the current session status.

**Sources:** [apps/dashboard/src/app/api/auth/callback/route.ts:15-100](), [apps/dashboard/src/app/[locale]/(public)/login/page.tsx:22-140]()

## OAuth Callback and Session Initialization

The OAuth callback handler at `/api/auth/callback` processes authentication redirects from Supabase Auth and third-party providers.

### Code Exchange and New User Gating
The handler extracts the authorization code and exchanges it for a session using `supabase.auth.exchangeCodeForSession(code)` [apps/dashboard/src/app/api/auth/callback/route.ts:34-36](). Midday implements a gate for new users; if `isBlockedNewUser` returns true based on the user's creation date, the session is terminated and the user is redirected to a waitlist page [apps/dashboard/src/app/api/auth/callback/route.ts:43-46]().

### ForcePrimary Cookie for Replication Lag
To prevent race conditions where a newly created user record hasn't reached read replicas, the callback sets a `ForcePrimary` cookie (defined as `midday-force-primary` in `Cookies.ForcePrimary` [apps/dashboard/src/utils/constants.ts:10]()) for 30 seconds [apps/dashboard/src/app/api/auth/callback/route.ts:51-55](). This cookie is readable by client-side tRPC to force primary database reads during the initial onboarding or login phase [apps/dashboard/src/app/api/auth/callback/route.ts:70-73]().

### OTP Sign-In Flow
For users preferring email-based authentication, `OTPSignIn` uses `supabase.auth.signInWithOtp` [apps/dashboard/src/components/otp-sign-in.tsx:58-58](). Verification is handled by `verifyOtpAction`, which mirrors the OAuth callback logic by setting the `ForcePrimary` cookie and the `PreferredSignInProvider` cookie to `"otp"` [apps/dashboard/src/actions/verify-otp-action.ts:46-57]().

**Sources:** [apps/dashboard/src/app/api/auth/callback/route.ts:34-87](), [apps/dashboard/src/utils/constants.ts:1-11](), [apps/dashboard/src/actions/verify-otp-action.ts:13-60](), [apps/dashboard/src/components/otp-sign-in.tsx:37-161]()

## Multi-Factor Authentication (MFA)

Midday utilizes Supabase's TOTP (Time-based One-Time Password) implementation for MFA.

### MFA Enrollment
The `EnrollMFA` component handles the setup flow by calling `supabase.auth.mfa.enroll` with `factorType: "totp"` and issuer `"app.midday.ai"` [apps/dashboard/src/components/enroll-mfa.tsx:58-62](). It generates a QR code and a secret key for the user to scan. Enrollment is finalized by verifying a challenge code using `supabase.auth.mfa.challenge` and `supabase.auth.mfa.verify` [apps/dashboard/src/components/enroll-mfa.tsx:33-45]().

### MFA Verification
When a user with MFA enabled logs in, they are redirected to a verification screen. The `VerifyMfa` component lists active factors using `supabase.auth.mfa.listFactors()`, creates a challenge for the first TOTP factor, and verifies the submitted code [apps/dashboard/src/components/verify-mfa.tsx:21-58]().

### MFA Management Entities

| Component | File Path | Role |
|-----------|-----------|------|
| `EnrollMFA` | `apps/dashboard/src/components/enroll-mfa.tsx` | Initial TOTP setup and verification [apps/dashboard/src/components/enroll-mfa.tsx:16-160]() |
| `VerifyMfa` | `apps/dashboard/src/components/verify-mfa.tsx` | Challenge/Response during login [apps/dashboard/src/components/verify-mfa.tsx:7-123]() |
| `AddNewDeviceModal` | `apps/dashboard/src/components/modals/add-new-device.tsx` | Adding additional TOTP factors via a dialog [apps/dashboard/src/components/modals/add-new-device.tsx:14-156]() |

**Sources:** [apps/dashboard/src/components/enroll-mfa.tsx:16-160](), [apps/dashboard/src/components/verify-mfa.tsx:7-123](), [apps/dashboard/src/components/modals/add-new-device.tsx:14-156]()

## API Authorization and Team Permissions

Authorization is enforced at the tRPC layer using specialized procedures and middleware defined in `apps/api/src/trpc/init.ts` [apps/api/src/trpc/init.ts:120-189]().

### Procedure Types
The API distinguishes between different access levels:
- `publicProcedure`: No session required, uses timing and primary DB middleware [apps/api/src/trpc/init.ts:120-122]().
- `protectedProcedure`: Requires a valid user session (`verifyAccessToken`) and verifies team permissions via `withTeamPermissionMiddleware` [apps/api/src/trpc/init.ts:124-141]().
- `internalProcedure`: Authenticates exclusively via `x-internal-key` header matching `INTERNAL_API_KEY` [apps/api/src/trpc/init.ts:149-162]().
- `protectedOrInternalProcedure`: Accepts either a valid user session OR a valid internal key [apps/api/src/trpc/init.ts:169-189]().

### Team Permission Middleware
The `withTeamPermission` middleware resolves the user's `teamId` [apps/api/src/trpc/middleware/team-permission.ts:18-123](). It ensures the user record exists and checks access against a `teamCache` (Redis) to optimize performance [apps/api/src/trpc/middleware/team-permission.ts:80-93]().

```mermaid
graph TD
    subgraph "tRPC Middleware: withTeamPermission"
        Session["Session (JWT)"]
        DB["Database (Drizzle)"]
        Cache["teamCache (Redis)"]
        
        Session -->|"userId"| DBQuery["db.query.users.findFirst"]
        DBQuery -->|"teamId"| CacheCheck{"In Cache?"}
        CacheCheck -->|"No"| VerifyMembership["Check usersOnTeams"]
        VerifyMembership -->|"Success"| UpdateCache["teamCache.set"]
        CacheCheck -->|"Yes"| GrantAccess["Inject teamId into ctx"]
    end
```

**Diagram: Team Permission Validation Logic**

**Sources:** [apps/api/src/trpc/init.ts:120-189](), [apps/api/src/trpc/middleware/team-permission.ts:18-164](), [apps/api/src/trpc/routers/user.ts:19-34]()

## Client-Side Session Management

In the Dashboard, user state is managed via React Query hooks that interface with tRPC and Supabase client helpers.

- **useUserQuery**: A custom hook using `trpc.user.me.queryOptions()` to fetch and cache user data with a 6-hour refetch interval [apps/dashboard/src/hooks/use-user.ts:6-16]().
- **Provider Persistence**: The `PreferredSignInProvider` cookie is used to remember the user's last login method (Google, Apple, Azure, GitHub, or OTP) and adjust the login UI accordingly [apps/dashboard/src/app/[locale]/(public)/login/page.tsx:37-141]().
- **Force Primary Logic**: Requests check for the `midday-force-primary` cookie. In the API context, this is read from the `x-force-primary` header to determine if the request should hit the primary database [apps/api/src/trpc/init.ts:56-56]().

**Sources:** [apps/dashboard/src/hooks/use-user.ts:6-16](), [apps/dashboard/src/app/[locale]/(public)/login/page.tsx:37-141](), [apps/dashboard/src/utils/constants.ts:1-11](), [apps/api/src/trpc/init.ts:56-56]()

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/dashboard/src/components/search/search-modal.tsx](apps/dashboard/src/components/search/search-modal.tsx)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [apps/worker/src/processors/transactions/update-account-base-currency.ts](apps/worker/src/processors/transactions/update-account-base-currency.ts)
- [docs/database-connection-pooling.md](docs/database-connection-pooling.md)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/job-client.ts](packages/db/src/job-client.ts)
- [packages/db/src/replicas.ts](packages/db/src/replicas.ts)
- [packages/job-client/src/queues.ts](packages/job-client/src/queues.ts)
- [packages/supabase/src/client/client.ts](packages/supabase/src/client/client.ts)
- [packages/supabase/src/client/middleware.ts](packages/supabase/src/client/middleware.ts)
- [packages/supabase/src/client/server.ts](packages/supabase/src/client/server.ts)
- [packages/supabase/src/utils/account-matching.ts](packages/supabase/src/utils/account-matching.ts)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/fetch-with-retry.ts](packages/trpc/src/fetch-with-retry.ts)
- [packages/ui/src/components/button.tsx](packages/ui/src/components/button.tsx)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)

</details>



This page describes the technical architecture of Midday's database layer. It covers the PostgreSQL setup, the multi-region primary-replica strategy, connection management via Drizzle ORM, and the mechanisms used to ensure read-after-write consistency.

For details on table definitions and relationships, see [Database Schema and Types](#3.2.1). For details on query optimization and financial reporting logic, see [Queries and Mutations](#3.2.2).

---

## Architecture Overview

Midday uses a PostgreSQL database (hosted on Supabase) as its primary data store. The application connects to Supabase through **Supavisor** (Supabase's shared connection pooler) in **transaction mode** on port `6543` [docs/database-connection-pooling.md:5-18](). This setup allows for efficient multiplexing of client connections into a smaller number of Postgres backend connections.

| Component | Technology | Role |
|---|---|---|
| **Primary Database** | PostgreSQL (Supabase) | Source of truth; handles all write operations and critical reads. Located in EU (`eu-central-1`) [docs/database-connection-pooling.md:36-44](). |
| **Read Replicas** | PostgreSQL (Supabase) | Regional copies in US East (`us-east-1`) and US West (`us-west-1`) to handle read-only queries [docs/database-connection-pooling.md:36-44](). |
| **ORM** | Drizzle ORM | TypeScript ORM for schema definition and type-safe querying with snake_case naming conventions [packages/db/src/client.ts:112-115](). |
| **Connection Pool** | `pg` (node-postgres) | Manages persistent connections to primary and replica instances via `primaryPool` and `replicaPool` [packages/db/src/client.ts:104-155](). |

**Database Connection Topology**

```mermaid
graph TD
    subgraph "Application Layer"
        dash["apps/dashboard (Next.js)"]
        api["apps/api (Hono)"]
        worker["apps/worker (BullMQ)"]
    end

    subgraph "Database Package (@midday/db)"
        client["packages/db/src/client.ts"]
        replicas["packages/db/src/replicas.ts"]
        schema["packages/db/src/schema.ts"]
    end

    subgraph "Infrastructure (Supavisor Port 6543)"
        primary["primaryPool (DATABASE_PRIMARY_URL)"]
        rep_fra["replicaPool (DATABASE_FRA_URL)"]
        rep_iad["replicaPool (DATABASE_IAD_URL)"]
        rep_sjc["replicaPool (DATABASE_SJC_URL)"]
    end

    dash -- "tRPC" --> api
    api & worker --> client
    client --> replicas["withReplicas"]
    replicas -- "Write Operations" --> primary
    replicas -- "Read (Regional Map)" --> rep_fra
    replicas -- "Read (Regional Map)" --> rep_iad
    replicas -- "Read (Regional Map)" --> rep_sjc
```

Sources: [packages/db/src/client.ts:104-116](), [packages/db/src/client.ts:170-174](), [packages/db/src/client.ts:121-135](), [docs/database-connection-pooling.md:9-18]()

---

## Primary-Replica Architecture

Midday implements a regional routing strategy to minimize database latency for global users. The application detects its current deployment region and routes read queries to the nearest replica.

### Regional Routing
The `client.ts` file maps Railway regions to specific database replica URLs via `replicaUrlForRegion` [packages/db/src/client.ts:121-125]().
- `europe-west4-drams3a` routes to `DATABASE_FRA_URL`.
- `us-east4-eqdc4a` routes to `DATABASE_IAD_URL`.
- `us-west2` routes to `DATABASE_SJC_URL`.

If the environment variable `RAILWAY_REPLICA_REGION` is set, the client selects the corresponding replica pool; otherwise, it falls back to the primary database [packages/db/src/client.ts:127-155]().

### Connection Pooling
Midday uses the `pg` pooler with environment-specific configurations defined in `connectionConfig` [packages/db/src/client.ts:18-28]():
- **Production**: `max: 40` connections, `min: 8`, with a 30s `idleTimeoutMillis`.
- **Development**: `max: 8` connections, `min: 0`, with a 5s `idleTimeoutMillis`.

Monitoring is attached to the pools via `attachPoolMonitoring` to log errors and connection events, which are exposed via `getPoolStats()` [packages/db/src/client.ts:68-101](), [packages/db/src/client.ts:196-211]().

Sources: [packages/db/src/client.ts:18-28](), [packages/db/src/client.ts:121-155](), [docs/database-connection-pooling.md:32-44]()

---

## Read-After-Write Consistency

Because database replication is asynchronous, Midday uses a "Force Primary" mechanism to ensure that users see their own updates immediately.

### The `x-force-primary` Header
When a mutation occurs, the application can signal that the primary database must be used for subsequent reads.
1. **Client-Side**: The dashboard checks for a `ForcePrimary` cookie. If present, it attaches the `x-force-primary` header to tRPC requests [apps/dashboard/src/trpc/client.tsx:62-66]().
2. **Server-Side**: The API receives this header (allowed in CORS [apps/api/src/index.ts:55]()) and passes it to the tRPC context.
3. **Database Layer**: The `withReplicas` utility in `replicas.ts` provides a `usePrimaryOnly()` method that creates a database instance where all operations (including selects) are bound to the primary pool [packages/db/src/replicas.ts:52-112]().

### Usage in Server Components
For critical flows like authentication callbacks, the `getTRPCClient` utility allows forcing the primary database programmatically via the `forcePrimary` option, which bypasses the cookie-only check [apps/dashboard/src/trpc/server.tsx:131-153]().

Sources: [apps/dashboard/src/trpc/client.tsx:62-69](), [apps/dashboard/src/trpc/server.tsx:55-66](), [apps/dashboard/src/trpc/server.tsx:131-153](), [packages/db/src/replicas.ts:52-112]()

---

## Drizzle ORM Integration

Midday uses Drizzle ORM as the primary interface for database interactions. It provides a type-safe way to define schema and execute complex queries.

### Query Execution Context
Functions that interact with the database are designed to be flexible, accepting a `DatabaseOrTransaction` type. This allows queries to be executed either using the standard client or within the context of a `PgTransaction` [packages/db/src/client.ts:182-190]().

**Query Context Association**

```mermaid
classDiagram
    class Database {
        <<interface>>
        +select()
        +insert()
        +update()
        +usePrimaryOnly()
    }
    class TransactionClient {
        <<interface>>
        +rollback()
        +commit()
    }
    class DatabaseOrTransaction {
        <<type alias>>
    }
    
    DatabaseOrTransaction --|> Database : extends
    DatabaseOrTransaction --|> TransactionClient : extends

    class ReplicatedDatabase {
        +executeOnReplica()
        +transactionOnReplica()
    }

    ReplicatedDatabase --|> Database : extends
```

Sources: [packages/db/src/client.ts:182-190](), [packages/db/src/replicas.ts:5-14](), [packages/db/src/client.ts:112-116]()

---

## Performance and Caching

- **Request Retries**: Service-to-service calls over Railway private networking use `fetchWithRetry` with a 5s timeout and exponential backoff to handle DNS propagation lag during deployments [packages/trpc/src/fetch-with-retry.ts:31-53]().
- **Connection Instrumentation**: When `DEBUG_PERF` is enabled, database pools are instrumented via `instrumentPool` and Drizzle queries are logged using a custom `drizzleLogger` [packages/db/src/client.ts:109-115](), [packages/db/src/client.ts:30-31]().
- **Client-Side Caching**: The `makeQueryClient` utility sets a default `staleTime` of 2 minutes and a `gcTime` of 10 minutes to reduce redundant API calls [apps/dashboard/src/trpc/query-client.ts:28-33]().

Sources: [packages/trpc/src/fetch-with-retry.ts:31-53](), [packages/db/src/client.ts:15-30](), [apps/dashboard/src/trpc/query-client.ts:16-54]()

---

# Page: Database Schema and Types

# Database Schema and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/schemas/team.ts](apps/api/src/schemas/team.ts)
- [apps/api/src/trpc/routers/team.ts](apps/api/src/trpc/routers/team.ts)
- [apps/dashboard/src/app/[locale]/(app)/onboarding/page.tsx](apps/dashboard/src/app/[locale]/(app)/onboarding/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/teams/page.tsx](apps/dashboard/src/app/[locale]/(app)/teams/page.tsx)
- [apps/dashboard/src/components/category.tsx](apps/dashboard/src/components/category.tsx)
- [apps/dashboard/src/components/onboarding/onboarding-page.tsx](apps/dashboard/src/components/onboarding/onboarding-page.tsx)
- [apps/dashboard/src/components/onboarding/steps/create-team-step.tsx](apps/dashboard/src/components/onboarding/steps/create-team-step.tsx)
- [apps/dashboard/src/components/select-company-type.tsx](apps/dashboard/src/components/select-company-type.tsx)
- [apps/dashboard/src/components/select-heard-about.tsx](apps/dashboard/src/components/select-heard-about.tsx)
- [apps/dashboard/src/locales/en.ts](apps/dashboard/src/locales/en.ts)
- [apps/dashboard/src/locales/sv.ts](apps/dashboard/src/locales/sv.ts)
- [packages/db/drizzle.config.ts](packages/db/drizzle.config.ts)
- [packages/db/migrations/0029_add_team_heard_about.sql](packages/db/migrations/0029_add_team_heard_about.sql)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/src/queries/reports.ts](packages/db/src/queries/reports.ts)
- [packages/db/src/queries/teams.ts](packages/db/src/queries/teams.ts)
- [packages/db/src/schema.ts](packages/db/src/schema.ts)
- [packages/db/src/test/calculations-e2e.test.ts](packages/db/src/test/calculations-e2e.test.ts)
- [packages/db/src/test/helpers/seed.ts](packages/db/src/test/helpers/seed.ts)
- [packages/db/src/test/reports.test.ts](packages/db/src/test/reports.test.ts)
- [packages/supabase/src/mutations/index.ts](packages/supabase/src/mutations/index.ts)
- [packages/supabase/src/queries/cached-queries.ts](packages/supabase/src/queries/cached-queries.ts)
- [packages/supabase/src/queries/index.ts](packages/supabase/src/queries/index.ts)
- [packages/supabase/src/types/db.ts](packages/supabase/src/types/db.ts)

</details>



## Purpose and Scope

This document describes the PostgreSQL database schema used by Midday, its TypeScript type definitions, and the multi-tenant architecture that governs data isolation. The schema is primarily defined using Drizzle ORM in [packages/db/src/schema.ts]() and exported as TypeScript types in [packages/supabase/src/types/db.ts](). This structure provides comprehensive type safety for all database operations, including transactions, banking integrations, and document processing.

For information about specific query implementations, see [3.2.2 Database Queries and Mutations]().

## Database Type Structure

The database schema is represented by a single TypeScript `Database` type that follows Supabase's type generation conventions. This type provides compile-time type safety for all database operations across the monorepo.

```mermaid
graph TB
    Database["Database Type"]
    Public["public schema"]
    Tables["Tables"]
    Enums["Enums"]
    
    TableDef["Table Definition<br/>(e.g., transactions)"]
    Row["Row: Read type"]
    Insert["Insert: Write type"]
    Update["Update: Partial type"]
    Relationships["Relationships:<br/>Foreign keys"]
    
    Database --> Public
    Public --> Tables
    Public --> Enums
    
    Tables --> TableDef
    TableDef --> Row
    TableDef --> Insert
    TableDef --> Update
    TableDef --> Relationships
```

**Sources:** [packages/supabase/src/types/db.ts:9-15]()

Each table in the schema is defined with four distinct type signatures in the generated types:
- **Row**: Represents data as it exists in the database.
- **Insert**: Represents data for `INSERT` operations (optional fields have defaults).
- **Update**: Represents data for `UPDATE` operations (all fields optional).
- **Relationships**: Array defining foreign key relationships to other tables.

## Core Tables Overview

Midday utilizes a PostgreSQL database with 50+ tables. The following table summarizes the primary tables used for core business logic:

| Table | Purpose | Key Fields | Multi-tenant |
|-------|---------|------------|--------------|
| `teams` | Organization/workspace container | `id`, `name`, `email`, `plan`, `base_currency` | Root entity |
| `users` | User accounts and profiles | `id`, `email`, `full_name`, `team_id` | ✓ |
| `bank_connections` | Bank integration credentials | `id`, `provider`, `access_token`, `team_id` | ✓ |
| `transactions` | Financial transactions | `id`, `amount`, `date`, `category_id`, `team_id` | ✓ |
| `transaction_categories` | Hierarchical categorization | `id`, `name`, `slug`, `parent_id`, `team_id` | ✓ |
| `inbox` | Document processing queue | `id`, `status`, `transaction_id`, `team_id` | ✓ |
| `invoices` | Customer invoices | `id`, `invoice_number`, `status`, `team_id` | ✓ |
| `activities` | Notification and audit log | `id`, `type`, `metadata`, `status`, `team_id` | ✓ |

**Sources:** [packages/supabase/src/types/db.ts:16-142](), [packages/db/src/schema.ts:1-25](), [packages/db/src/queries/teams.ts:44-66]()

## Multi-Tenant Architecture

The database implements a strict multi-tenant architecture where nearly all tables include a `team_id` foreign key. This ensures data isolation between different organizations.

```mermaid
graph TB
    Teams["teams table<br/>(Root entity)"]
    
    subgraph "Team-scoped Tables"
        Users["users<br/>team_id FK"]
        BankConnections["bank_connections<br/>team_id FK"]
        Transactions["transactions<br/>team_id FK"]
        Invoices["invoices<br/>team_id FK"]
        Inbox["inbox<br/>team_id FK"]
        Categories["transaction_categories<br/>team_id FK"]
        Activities["activities<br/>team_id FK"]
    end
    
    Teams --> Users
    Teams --> BankConnections
    Teams --> Transactions
    Teams --> Invoices
    Teams --> Inbox
    Teams --> Categories
    Teams --> Activities
```

**Access Control Logic**
Access is governed by the `users_on_team` table which maps users to teams with specific roles (`owner`, `member`). Queries use the `hasTeamAccess` helper to verify permissions before data retrieval.

```typescript
// Access verification logic in packages/db/src/queries/teams.ts
export const hasTeamAccess = async (db: Database, teamId: string, userId: string) => {
  const result = await db
    .select({ teamId: usersOnTeam.teamId })
    .from(usersOnTeam)
    .where(and(eq(usersOnTeam.teamId, teamId), eq(usersOnTeam.userId, userId)))
    .limit(1);

  return result.length > 0;
};
```

**Sources:** [packages/db/src/queries/teams.ts:30-42](), [packages/db/src/schema.ts:197-197](), [packages/supabase/src/types/db.ts:127-142]()

## Financial Data Schema

The `transactions` table is the central entity for financial management, linking bank accounts, AI-powered categories, and document attachments.

```mermaid
erDiagram
    "transactions" {
        string id PK
        string team_id FK
        string category_id FK
        float amount
        string status "posted | pending | excluded"
        string method "card_purchase | transfer | ach"
    }
    
    "transaction_categories" {
        string id PK
        string team_id FK
        string name
        string slug
        string parent_id FK
    }
    
    "inbox" {
        string id PK
        string team_id FK
        string transaction_id FK
        string status "done | pending | processing"
    }
    
    "bank_connections" {
        string id PK
        string provider "plaid | teller | gocardless"
        string status "connected | disconnected"
    }

    "transactions" ||--o| "transaction_categories" : "categorized_by"
    "transactions" ||--o{ "inbox" : "matched_to_documents"
    "transactions" }o--|| "bank_connections" : "belongs_to"
```

**Key Financial Enums:**
- `transactionStatusEnum`: `posted`, `pending`, `excluded`, `completed`, `archived`, `exported` [packages/db/src/schema.ts:217-224]().
- `transactionMethodsEnum`: `payment`, `card_purchase`, `card_atm`, `transfer`, `ach`, `interest`, `deposit`, `wire`, `fee` [packages/db/src/schema.ts:203-215]().
- `bankProvidersEnum`: `gocardless`, `plaid`, `teller`, `enablebanking` [packages/db/src/schema.ts:63-68]().

**Amount Resolution and Currency:**
Financial reports use a `resolvedAmount` SQL expression to handle multi-currency conversions by checking `base_currency` and `base_amount` against `exchange_rates` [packages/db/src/queries/reports.ts:154-166]().

**Sources:** [packages/db/src/schema.ts:63-234](), [packages/db/src/queries/reports.ts:154-166]()

## Invoice and Recurring Billing Schema

The invoicing system supports one-off and recurring schedules with automated delivery and status tracking.

**Invoices Table Attributes:**
- `status`: `draft`, `overdue`, `paid`, `unpaid`, `canceled`, `scheduled`, `refunded` [packages/db/src/schema.ts:143-151]().
- `delivery_type`: `create`, `create_and_send`, `scheduled` [packages/db/src/schema.ts:136-140]().

**Recurring Series:**
Recurring invoices are managed via the `invoice_recurring_frequency` enum, which supports complex schedules such as `monthly_weekday` (e.g., 1st Friday) or `monthly_last_day` [packages/db/src/schema.ts:153-166](). Statuses include `active`, `paused`, `completed`, and `canceled` [packages/db/src/schema.ts:173-178]().

**Sources:** [packages/db/src/schema.ts:136-178]()

## Inbox and Document Schema

The `inbox` table acts as a staging area for uploaded documents and incoming emails before they are matched to transactions.

- **Status Workflow**: Documents move through `analyzing` -> `suggested_match` -> `done` (or `no_match`) [packages/db/src/schema.ts:114-125]().
- **Inbox Accounts**: External email providers (Gmail, Outlook) are connected via `inbox_accounts` to ingest attachments directly into the workspace [packages/db/src/schema.ts:86-94](), [packages/supabase/src/queries/index.ts:21-29]().

**Sources:** [packages/db/src/schema.ts:114-131](), [packages/supabase/src/queries/index.ts:21-39]()

## Relationship Patterns and Type Safety

Midday uses a dual-layer approach for database interactions:

1.  **Drizzle ORM**: Used for server-side logic, migrations, and complex joins. It uses the `pgTable` and `relations` definitions in [packages/db/src/schema.ts]().
2.  **Supabase Client**: Used for high-level queries and real-time features, instantiated with the generated `Database` type for full autocomplete and type checking [packages/supabase/src/queries/index.ts:1-15]().

**Type Inference Example:**
The application frequently uses `typeof teams.$inferInsert` or `Partial<typeof teams.$inferInsert>` to ensure that parameters passed to mutation functions like `updateTeamById` are valid according to the schema [packages/db/src/queries/teams.ts:110-120]().

**Sources:** [packages/db/src/schema.ts:1-25](), [packages/db/src/queries/teams.ts:108-137](), [packages/supabase/src/types/db.ts:9-15]()

---

# Page: Queries and Mutations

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

# Page: Background Job System

# Background Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/trpc/routers/inbox.ts](apps/api/src/trpc/routers/inbox.ts)
- [apps/dashboard/src/app/api/webhook/registered/route.ts](apps/dashboard/src/app/api/webhook/registered/route.ts)
- [apps/dashboard/src/components/inbox/connect-gmail.tsx](apps/dashboard/src/components/inbox/connect-gmail.tsx)
- [apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx](apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx)
- [apps/dashboard/src/components/inbox/inbox-get-started.tsx](apps/dashboard/src/components/inbox/inbox-get-started.tsx)
- [apps/dashboard/src/components/inbox/inbox-source-icon.tsx](apps/dashboard/src/components/inbox/inbox-source-icon.tsx)
- [apps/worker/src/index.ts](apps/worker/src/index.ts)
- [apps/worker/src/processors/base.ts](apps/worker/src/processors/base.ts)
- [apps/worker/src/processors/inbox/index.ts](apps/worker/src/processors/inbox/index.ts)
- [apps/worker/src/processors/invoices/generate-recurring.ts](apps/worker/src/processors/invoices/generate-recurring.ts)
- [apps/worker/src/processors/transactions/update-base-currency.ts](apps/worker/src/processors/transactions/update-base-currency.ts)
- [apps/worker/src/queues/inbox.config.ts](apps/worker/src/queues/inbox.config.ts)
- [apps/worker/src/utils/db-retry.ts](apps/worker/src/utils/db-retry.ts)
- [apps/worker/src/utils/error-details.ts](apps/worker/src/utils/error-details.ts)
- [apps/worker/src/utils/provider-notifications.ts](apps/worker/src/utils/provider-notifications.ts)
- [packages/db/src/queries/index.ts](packages/db/src/queries/index.ts)
- [packages/db/src/queries/transaction-enrichment.ts](packages/db/src/queries/transaction-enrichment.ts)
- [packages/db/src/worker-client.ts](packages/db/src/worker-client.ts)
- [packages/email/emails/trial-activation.tsx](packages/email/emails/trial-activation.tsx)
- [packages/email/emails/trial-expiring.tsx](packages/email/emails/trial-expiring.tsx)
- [packages/inbox/package.json](packages/inbox/package.json)
- [packages/inbox/src/connector.ts](packages/inbox/src/connector.ts)
- [packages/inbox/src/index.ts](packages/inbox/src/index.ts)
- [packages/inbox/src/providers/gmail.ts](packages/inbox/src/providers/gmail.ts)
- [packages/inbox/src/providers/outlook.ts](packages/inbox/src/providers/outlook.ts)
- [packages/inbox/src/utils.ts](packages/inbox/src/utils.ts)
- [packages/jobs/src/schema.ts](packages/jobs/src/schema.ts)
- [packages/jobs/src/tasks/inbox/provider/sync-account.ts](packages/jobs/src/tasks/inbox/provider/sync-account.ts)
- [packages/jobs/src/tasks/team/onboarding.ts](packages/jobs/src/tasks/team/onboarding.ts)
- [packages/jobs/src/tasks/transactions/enrich-transaction.ts](packages/jobs/src/tasks/transactions/enrich-transaction.ts)
- [packages/jobs/src/utils/enrichment-helpers.ts](packages/jobs/src/utils/enrichment-helpers.ts)
- [packages/jobs/src/utils/enrichment-schema.ts](packages/jobs/src/utils/enrichment-schema.ts)

</details>



This page covers the architecture and implementation of Midday's asynchronous background job system. The platform uses **Trigger.dev** as its primary orchestration engine for long-running tasks, scheduled operations, and webhook-triggered workflows, supplemented by **BullMQ** for high-throughput internal queue processing.

---

## Architecture Overview

The background job system handles critical financial workflows including transaction enrichment, bank synchronization, and automated onboarding. Jobs are defined in the `packages/jobs` workspace and executed by the Trigger.dev runtime.

**Job System Entity Map**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        REG["User Registration"]
        SYNC_BTN["Manual Sync Button"]
        CRON["Scheduled Interval"]
        IN_MAIL["Inbound Email"]
    end

    subgraph "Code Entity Space (apps/dashboard)"
        WH_REG["/api/webhook/registered/route.ts"]
        SA_SYNC["sync-inbox-account.tsx"]
        REALTIME["useRealtime hook"]
    end

    subgraph "Code Entity Space (packages/jobs)"
        TASK_ONBOARD["onboard-team"]
        TASK_INBOX["sync-inbox-account"]
        TASK_ENRICH["enrich-transactions"]
        SCHEMA["@midday/jobs/schema"]
    end

    subgraph "External & Infrastructure"
        RESEND["Resend API"]
        SUPA_STORAGE["Supabase Storage (vault)"]
        GEMINI["Google Gemini API"]
    end

    REG --> WH_REG
    WH_REG -->|"tasks.trigger"| TASK_ONBOARD
    SYNC_BTN --> SA_SYNC
    SA_SYNC -->|"trpc.inboxAccounts.sync"| TASK_INBOX
    TASK_INBOX -->|"upload"| SUPA_STORAGE
    TASK_ONBOARD -->|"resend.emails.send"| RESEND
    TASK_ENRICH -->|"generateObject"| GEMINI
```
Sources: [apps/dashboard/src/app/api/webhook/registered/route.ts:47-55](), [apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx:136-141](), [packages/jobs/src/tasks/inbox/provider/sync-account.ts:206-211](), [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26-37]()

---

## Infrastructure Configuration

Midday utilizes two distinct Redis instances to separate concerns between caching and job queuing:

- **`REDIS_URL`**: Upstash multi-region Redis used for distributed caching.
- **`REDIS_QUEUE_URL`**: Railway internal Redis dedicated to **BullMQ** job queues. This is kept on Railway to support persistent TCP connections and blocking operations required by BullMQ.

### Worker Database Client
The background workers use a specialized database pooler optimized for concurrency. The `workerPool` is configured with a higher `max` connection limit (up to 50 in production) and specific timeouts to handle the bursty nature of background tasks [packages/db/src/worker-client.ts:23-33]().

Sources: [packages/db/src/worker-client.ts:21-33]()

---

## Transaction Enrichment System

Transaction enrichment is an AI-powered background process that identifies legal entity names and assigns financial categories to raw bank transactions.

### Enrichment Workflow
The `enrich-transactions` task processes transaction IDs in batches (default `BATCH_SIZE = 50`) [packages/jobs/src/tasks/transactions/enrich-transaction.ts:20]().

1. **Data Preparation**: `prepareTransactionData` combines `counterpartyName`, `name`, and `description` into a comprehensive string for the LLM [packages/jobs/src/utils/enrichment-helpers.ts:140-169]().
2. **AI Processing**: Uses `google("gemini-2.5-flash-lite")` with a strict JSON schema (`enrichmentSchema`) to extract merchant names and categories [packages/jobs/src/tasks/transactions/enrich-transaction.ts:69-75]().
3. **Confidence Filtering**: Results are only applied if they meet specific thresholds:
    - **Category**: Confidence >= 0.7 [packages/jobs/src/utils/enrichment-schema.ts:105]().
    - **Merchant**: Confidence >= 0.6 [packages/jobs/src/utils/enrichment-schema.ts:106]().
4. **Persistence**: Updates are applied via `updateTransactionEnrichments`, which sets the `enrichment_completed` flag to `true` to prevent re-processing [packages/db/src/queries/transaction-enrichment.ts:125-146]().

Sources: [packages/jobs/src/tasks/transactions/enrich-transaction.ts:37-118](), [packages/jobs/src/utils/enrichment-helpers.ts:16-131](), [packages/jobs/src/utils/enrichment-schema.ts:104-108]()

---

## Inbox Synchronization Jobs

The `sync-inbox-account` task handles fetching and processing attachments from Gmail and Outlook providers.

### Sync Workflow Implementation
The task is defined using `schemaTask` with specific retry and concurrency limits to handle provider rate limiting [packages/jobs/src/tasks/inbox/provider/sync-account.ts:25-44]().

- **Batching**: Processes attachments in batches of 5 [packages/jobs/src/tasks/inbox/provider/sync-account.ts:23]().
- **Filtering Logic**:
    - **Size Check**: Skips files larger than 10MB (`MAX_ATTACHMENT_SIZE`) [packages/jobs/src/tasks/inbox/provider/sync-account.ts:22](), [packages/jobs/src/tasks/inbox/provider/sync-account.ts:129-139]().
    - **Deduplication**: Queries Supabase to check if the `referenceId` already exists [packages/jobs/src/tasks/inbox/provider/sync-account.ts:114-127]().
    - **Blocklist**: Filters out domains or specific emails configured in the team's blocklist [packages/jobs/src/tasks/inbox/provider/sync-account.ts:141-171]().
- **Storage**: Valid attachments are uploaded to the `vault` bucket using the path pattern `${teamId}/inbox/${safeFilename}` [packages/jobs/src/tasks/inbox/provider/sync-account.ts:206-211]().

Sources: [packages/jobs/src/tasks/inbox/provider/sync-account.ts:1-230](), [apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx:52-141]()

---

## Onboarding Workflows

The `onboard-team` task manages the user lifecycle from registration through the trial period [packages/jobs/src/tasks/team/onboarding.ts:10-78]().

| Step | Delay | Action | File Reference |
|---|---|---|---|
| **Registration** | Immediate | Create Resend Contact & Send `WelcomeEmail` | [packages/jobs/src/tasks/team/onboarding.ts:33-50]() |
| **Activation Nudge** | 3 Days | Send `TrialActivationEmail` if no bank is connected | [packages/jobs/src/tasks/team/onboarding.ts:58-76]() |
| **Trial Expiring** | ~13 Days | Send `TrialExpiringEmail` (warning of auto-billing) | [packages/email/emails/trial-expiring.tsx:23-49]() |

### Implementation Detail: `onboard-team`
The job utilizes the `wait.for` functionality from Trigger.dev to pause execution for several days [packages/jobs/src/tasks/team/onboarding.ts:58](). Before sending emails, it verifies the team's status via `shouldSendEmail` to avoid sending irrelevant notifications [packages/jobs/src/tasks/team/onboarding.ts:60]().

Sources: [packages/jobs/src/tasks/team/onboarding.ts:1-78](), [packages/email/emails/trial-expiring.tsx:23-121]()

---

## Webhook and Real-time Integration

### Database Webhooks
Midday integrates Supabase Database Webhooks with Trigger.dev. When a record is inserted into the `users` table, Supabase triggers a POST request to `/api/webhook/registered` [apps/dashboard/src/app/api/webhook/registered/route.ts:12]().

**Signature Verification**
The endpoint performs HMAC SHA256 verification using `WEBHOOK_SECRET_KEY` to ensure the request originated from the authorized Supabase instance [apps/dashboard/src/app/api/webhook/registered/route.ts:22-34](). Upon successful verification, it triggers the `onboard-team` task with a 10-minute delay [apps/dashboard/src/app/api/webhook/registered/route.ts:47-55]().

### UI Sync Patterns
The Dashboard uses a `useRealtime` hook to detect when background jobs (triggered by webhooks or external providers) insert data into the `inbox` table [apps/dashboard/src/components/inbox/inbox-get-started.tsx:51-77]().

```mermaid
sequenceDiagram
    participant DB as Supabase DB
    participant JOB as sync-inbox-account
    participant UI as Dashboard (useRealtime)
    
    JOB->>DB: INSERT into "inbox" table
    DB-->>UI: Realtime Payload (INSERT)
    UI->>UI: queryClient.invalidateQueries()
    UI->>UI: router.refresh()
```
Sources: [apps/dashboard/src/app/api/webhook/registered/route.ts:1-58](), [apps/dashboard/src/components/inbox/inbox-get-started.tsx:49-77]()

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/schemas/documents.ts](apps/api/src/schemas/documents.ts)
- [apps/api/src/schemas/files.ts](apps/api/src/schemas/files.ts)
- [apps/api/src/schemas/inbox.ts](apps/api/src/schemas/inbox.ts)
- [apps/api/src/trpc/routers/document-tags.ts](apps/api/src/trpc/routers/document-tags.ts)
- [apps/dashboard/src/components/tables/vault/columns.tsx](apps/dashboard/src/components/tables/vault/columns.tsx)
- [apps/dashboard/src/components/vault/vault-item.tsx](apps/dashboard/src/components/vault/vault-item.tsx)
- [apps/dashboard/src/hooks/use-file-url.ts](apps/dashboard/src/hooks/use-file-url.ts)
- [apps/dashboard/src/utils/document.ts](apps/dashboard/src/utils/document.ts)
- [packages/db/src/queries/document-tag-embedings.ts](packages/db/src/queries/document-tag-embedings.ts)
- [packages/documents/package.json](packages/documents/package.json)
- [packages/documents/src/classifier/classifier.ts](packages/documents/src/classifier/classifier.ts)
- [packages/documents/src/config/extraction-config.ts](packages/documents/src/config/extraction-config.ts)
- [packages/documents/src/embed/embed.ts](packages/documents/src/embed/embed.ts)
- [packages/documents/src/index.ts](packages/documents/src/index.ts)
- [packages/documents/src/loaders/loader.ts](packages/documents/src/loaders/loader.ts)
- [packages/documents/src/processors/base-extraction-engine.ts](packages/documents/src/processors/base-extraction-engine.ts)
- [packages/documents/src/processors/invoice/invoice-processor.ts](packages/documents/src/processors/invoice/invoice-processor.ts)
- [packages/documents/src/processors/receipt/receipt-processor.ts](packages/documents/src/processors/receipt/receipt-processor.ts)
- [packages/documents/src/schema.ts](packages/documents/src/schema.ts)
- [packages/documents/src/types.ts](packages/documents/src/types.ts)
- [packages/documents/src/utils.ts](packages/documents/src/utils.ts)
- [packages/documents/src/utils/domain-lookup.ts](packages/documents/src/utils/domain-lookup.ts)
- [packages/jobs/src/tasks/document/embed-document-tags.ts](packages/jobs/src/tasks/document/embed-document-tags.ts)
- [packages/jobs/src/tasks/document/process-document.ts](packages/jobs/src/tasks/document/process-document.ts)
- [packages/jobs/src/tasks/inbox/process-attachment.ts](packages/jobs/src/tasks/inbox/process-attachment.ts)

</details>



This page covers the `@midday/documents` package and its integration with the background job system. It documents the processor classes, extraction engine abstraction, OCR logic, and utility functions that form the AI-powered document processing pipeline. This pipeline is responsible for parsing invoices, receipts, and other financial documents uploaded by users or received via email.

---

## Package Overview

### @midday/documents
Located at `packages/documents/`, this package provides all document parsing and AI-powered extraction logic. It is consumed by background jobs that process inbox attachments and uploaded files.

**Entry points:**
- [packages/documents/src/index.ts:1-3]() (Main API)
- [packages/documents/src/loaders/loader.ts:14-143]() (Document Loading/OCR)
- [packages/documents/src/classifier/classifier.ts:1-35]() (Document Classification)

**Key Dependencies:**
- `ai`: Vercel AI SDK for model orchestration [packages/documents/package.json:27]().
- `@ai-sdk/google`: Integration for Gemini models [packages/documents/package.json:22]().
- `langchain`: Document loading and processing utilities [packages/documents/package.json:29]().
- `officeparser` & `mammoth`: Office document parsing [packages/documents/package.json:30-31]().
- `unpdf`: PDF manipulation [packages/documents/package.json:32]().

Sources: [packages/documents/package.json:1-38](), [packages/documents/src/index.ts:1-3]()

---

## Document Extraction Architecture

Midday uses a hierarchical extraction strategy that combines OCR, specialized cloud extractors, and LLMs for refinement and validation.

**Document Processing Pipeline — Class Relationships**

```mermaid
classDiagram
  class "BaseExtractionEngine~T~" ["BaseExtractionEngine<T>"] {
    #logger: Logger
    #config: ExtractionConfig
    +extract(documentUrl, options) Promise
    #getDocumentType()* string
    #calculateQualityScore(result)* QualityScore
    #getFieldsNeedingReExtraction(result)* string[]
    #mergeResults(primary, secondary)* T
    #validateConsistency(result)* ConsistencyResult
    #applyConsistencyFixes(result, fixes)* T
    #detectFormat(result)* DocumentFormat
    #calculateConfidence(result, qualityScore)* number
  }

  class "InvoiceProcessor" ["InvoiceProcessor"] {
    +getInvoice(params) Promise
    #getDocumentType() string
    #calculateQualityScore(result)
    #mergeResults(primary, secondary)
    #validateConsistency(result)
    #applyConsistencyFixes(result, fixes)
    #detectFormat(result)
    #calculateConfidence(result, qualityScore)
    -getWebsite(params)
  }

  class "ReceiptProcessor" ["ReceiptProcessor"] {
    +getReceipt(params) Promise
    #getDocumentType() string
    #calculateQualityScore(result)
    #mergeResults(primary, secondary)
    #validateConsistency(result)
    #applyConsistencyFixes(result, fixes)
    #detectFormat(result)
    #calculateConfidence(result, qualityScore)
    -getWebsite(params)
  }

  "BaseExtractionEngine<T>" <|-- "InvoiceProcessor"
  "BaseExtractionEngine<T>" <|-- "ReceiptProcessor"
```

Sources: [packages/documents/src/processors/invoice/invoice-processor.ts:24-160](), [packages/documents/src/processors/receipt/receipt-processor.ts:24-154](), [packages/documents/src/processors/base-extraction-engine.ts:1-150]()

### Extraction Logic
The `InvoiceProcessor` extends `BaseExtractionEngine` and utilizes `invoiceConfig` for its Zod schema [packages/documents/src/processors/invoice/invoice-processor.ts:24-28]().

**Key Extraction Steps:**
1. **Primary Extraction**: Uses `BaseExtractionEngine.extract()` to call the configured provider (e.g., Google Gemini or Azure).
2. **Quality Scoring**: Calls `calculateQualityScore` to identify missing critical fields or low-confidence data [packages/documents/src/processors/invoice/invoice-processor.ts:35-42]().
3. **Consistency Validation**: Checks if dates and amounts are logical via `validateInvoiceConsistency` [packages/documents/src/processors/invoice/invoice-processor.ts:55-69]().
4. **Website Enrichment**: Attempts to find the vendor's domain via `extractWebsite`, which cascades from explicit fields to email domains, and finally to a Google Gemini Grounding search [packages/documents/src/utils.ts:133-184]().

---

## Core Types and Schemas

The pipeline relies on strict Zod schemas to ensure data integrity across the extraction process.

| Schema | Purpose | Key Fields |
|------|---------|------------|
| `invoiceConfig.schema` | Defines structure for invoices | `invoice_number`, `invoice_date`, `due_date`, `total_amount`, `vendor_name` |
| `receiptConfig.schema` | Defines structure for receipts | `date`, `total_amount`, `store_name`, `payment_method` |
| `GetInvoiceOrReceiptResponse` | Unified response type | `name`, `amount`, `currency`, `tax_amount`, `document_type` |

Sources: [packages/documents/src/config/extraction-config.ts:1-100](), [packages/documents/src/types.ts:8-22](), [packages/documents/src/processors/invoice/invoice-processor.ts:22]()

---

## Document Loading and OCR

The `loadDocument` function in `packages/documents/src/loaders/loader.ts` handles various file formats and converts them into clean text.

| MimeType | Method | Implementation Detail |
|----------|--------|-----------------------|
| `application/pdf` | Google Gemini | Uses `gemini-3-flash-preview` with retry logic and a 60s timeout [packages/documents/src/loaders/loader.ts:24-83](). |
| `text/csv` | LangChain `CSVLoader` | Loads and maps page content [packages/documents/src/loaders/loader.ts:85-91](). |
| `application/docx` | `officeparser` | Asynchronous parsing of Office buffers [packages/documents/src/loaders/loader.ts:94-107](). |
| `application/rtf` | Custom Extractor | Uses `extractTextFromRtf` utility [packages/documents/src/loaders/loader.ts:119-125](). |

Sources: [packages/documents/src/loaders/loader.ts:14-143]()

---

## Processing Workflow

Document processing is orchestrated by background tasks using Trigger.dev.

**System Integration — Inbox Processing Flow**

```mermaid
sequenceDiagram
  participant Job as "processAttachment (Trigger.dev)"
  participant DB as "updateInboxWithProcessedData (DB Query)"
  participant Doc as "DocumentClient (@midday/documents)"
  participant Storage as "Supabase Storage (Vault Bucket)"

  Job->>Storage: createSignedUrl(filePath, 60)
  Job->>Doc: getInvoiceOrReceipt(documentUrl, effectiveMimetype)
  Doc->>Doc: extract() & validate()
  Doc-->>Job: Return result (amount, currency, website, etc.)
  Job->>DB: updateInboxWithProcessedData(inboxId, status: "analyzing")
  Job->>Job: tasks.trigger("batch-process-matching")
```

Sources: [packages/jobs/src/tasks/inbox/process-attachment.ts:132-206](), [packages/documents/src/processors/invoice/invoice-processor.ts:118-159]()

### Key Processing Steps:
1. **HEIC Conversion**: If the mimetype is `image/heic`, it is converted to `image/jpeg` via `convertHeic.triggerAndWait` before processing [packages/jobs/src/tasks/inbox/process-attachment.ts:59-74]().
2. **Extraction**: The `DocumentClient` is invoked to perform OCR and field extraction [packages/jobs/src/tasks/inbox/process-attachment.ts:154-158]().
3. **Database Update**: Extracted fields like `amount`, `currency`, `tax_amount`, and `invoice_number` are saved to the `inbox` table [packages/jobs/src/tasks/inbox/process-attachment.ts:166-179]().
4. **Classification**: Non-blocking classification tasks are triggered via `processDocument` to categorize the document further [packages/jobs/src/tasks/document/process-document.ts:13-95]().

---

## Utility Systems

### Website and Domain Extraction
The `extractWebsite` utility intelligently identifies the vendor's domain using a fallback chain:
1. **Explicit Field**: Checks the `website` field extracted from the document [packages/documents/src/utils.ts:140-143]().
2. **Email Domain**: Extracts the domain from the vendor's email address using `getDomainFromEmail`, excluding common providers like Gmail [packages/documents/src/utils.ts:146-162]().
3. **AI Lookup**: Performs a search using `lookupDomainByCompanyName` powered by Gemini Grounding [packages/documents/src/utils.ts:165-181]().

### Supported MIME Types
The pipeline strictly filters supported types for processing:
- **Allowed for Inbox**: `image/heic`, `image/png`, `image/jpeg`, `image/jpg`, `application/pdf`, `application/octet-stream` [packages/documents/src/utils.ts:4-11]().
- **Supported for Processing**: Includes `text/csv`, `application/docx`, `text/plain`, `application/pptx`, `application/rtf`, `text/markdown` [packages/documents/src/utils.ts:203-219]().

Sources: [packages/documents/src/utils.ts:4-239](), [packages/documents/src/utils/domain-lookup.ts:1-50]()

---

# Page: Banking Integration System

# Banking Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/rest/routers/webhooks/index.ts](apps/api/src/rest/routers/webhooks/index.ts)
- [apps/api/src/rest/routers/webhooks/plaid/index.ts](apps/api/src/rest/routers/webhooks/plaid/index.ts)
- [apps/api/src/rest/routers/webhooks/teller/index.ts](apps/api/src/rest/routers/webhooks/teller/index.ts)
- [apps/api/src/utils/check-team-eligibility.ts](apps/api/src/utils/check-team-eligibility.ts)
- [apps/api/src/utils/plaid.ts](apps/api/src/utils/plaid.ts)
- [apps/api/src/utils/teller.ts](apps/api/src/utils/teller.ts)
- [apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts](apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts)
- [apps/dashboard/src/app/api/enablebanking/session/route.ts](apps/dashboard/src/app/api/enablebanking/session/route.ts)
- [apps/dashboard/src/components/bank-account-list.tsx](apps/dashboard/src/components/bank-account-list.tsx)
- [apps/dashboard/src/components/bank-account.tsx](apps/dashboard/src/components/bank-account.tsx)
- [apps/dashboard/src/components/bank-connect-button.tsx](apps/dashboard/src/components/bank-connect-button.tsx)
- [apps/dashboard/src/components/bank-connections.tsx](apps/dashboard/src/components/bank-connections.tsx)
- [apps/dashboard/src/components/bank-logo.tsx](apps/dashboard/src/components/bank-logo.tsx)
- [apps/dashboard/src/components/connection-status.tsx](apps/dashboard/src/components/connection-status.tsx)
- [apps/dashboard/src/components/modals/connect-transactions-modal.tsx](apps/dashboard/src/components/modals/connect-transactions-modal.tsx)
- [apps/dashboard/src/components/modals/select-bank-accounts.tsx](apps/dashboard/src/components/modals/select-bank-accounts.tsx)
- [apps/dashboard/src/components/reconnect-provider.tsx](apps/dashboard/src/components/reconnect-provider.tsx)
- [apps/dashboard/src/components/teller-connect.tsx](apps/dashboard/src/components/teller-connect.tsx)
- [apps/dashboard/src/utils/connection-status.ts](apps/dashboard/src/utils/connection-status.ts)
- [apps/website/src/app/page.tsx](apps/website/src/app/page.tsx)
- [apps/website/src/lib/blog.ts](apps/website/src/lib/blog.ts)
- [apps/worker/src/processors/inbox/sync-scheduler.ts](apps/worker/src/processors/inbox/sync-scheduler.ts)
- [packages/banking/src/providers/plaid/plaid-api.ts](packages/banking/src/providers/plaid/plaid-api.ts)
- [packages/banking/src/providers/teller/teller-api.ts](packages/banking/src/providers/teller/teller-api.ts)
- [packages/events/src/client.tsx](packages/events/src/client.tsx)
- [packages/events/src/events.ts](packages/events/src/events.ts)
- [packages/events/src/server.ts](packages/events/src/server.ts)
- [packages/inbox/README.md](packages/inbox/README.md)
- [packages/inbox/src/errors.ts](packages/inbox/src/errors.ts)

</details>



## Purpose and Scope

The Banking Integration System is responsible for connecting user bank accounts to the Midday platform, synchronizing transaction data, and maintaining secure credential storage. This system supports four primary banking providers: **Plaid** (US/Canada), **Teller** (US), **GoCardless** (EU/UK), and **Enable Banking** (EU). It handles the complete lifecycle from initial bank connection through ongoing transaction synchronization and credential management.

---

## Banking Provider Architecture

The system supports multiple banking aggregation providers, each targeting specific geographic markets and protocols.

```mermaid
graph TB
    subgraph "Midday Platform"
        Dashboard["apps/dashboard<br/>Next.js Components"]
        API["apps/api<br/>tRPC Routers"]
        Jobs["@midday/jobs<br/>Trigger.dev Tasks"]
    end
    
    subgraph "US/North America"
        Plaid["Plaid API<br/>plaid-node"]
        Teller["Teller API<br/>window.TellerConnect"]
    end
    
    subgraph "EU/UK (Open Banking)"
        GoCardless["GoCardless API<br/>PSD2 Compliance"]
        EnableBanking["Enable Banking API<br/>Session-based auth"]
    end
    
    subgraph "Data Persistence"
        BankConnections[("bank_connections table<br/>Encrypted access_tokens")]
        BankAccounts[("bank_accounts table<br/>Metadata & balances")]
        Transactions[("transactions table")]
    end
    
    Dashboard -->|"1. Initialize Link"| API
    API -->|"2. Create Session"| Plaid
    API -->|"2. Create Session"| GoCardless
    
    Dashboard -->|"3. User Auth"| Plaid
    Dashboard -->|"3. User Auth"| Teller
    
    API -->|"4. Store Credentials"| BankConnections
    API -->|"5. Sync Accounts"| BankAccounts
    
    Jobs -->|"6. Periodic Sync"| API
    API -->|"7. Fetch & Transform"| Transactions
```

**Provider Selection Logic:**
- **Plaid**: Primary provider for North America, mature API with wide coverage [apps/dashboard/src/components/bank-connections.tsx:35]().
- **Teller**: High-performance alternative for US banks with direct integrations [apps/dashboard/src/components/bank-connections.tsx:33]().
- **GoCardless**: EU/UK provider leveraging Open Banking (PSD2) standards [apps/dashboard/src/components/bank-connections.tsx:28-29]().
- **Enable Banking**: Secondary EU provider for specific regional coverage [apps/dashboard/src/components/bank-connections.tsx:30-31]().

Sources: [apps/dashboard/src/components/bank-connections.tsx:26-39](), [apps/dashboard/src/components/reconnect-provider.tsx:128-206]()

---

## Bank Connection Lifecycle

### Connection Initiation
Users initiate connections through the `ConnectTransactionsModal`, which allows searching for banks or selecting a manual import path [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:14-60]().

```mermaid
sequenceDiagram
    participant User
    participant UI as "ConnectTransactionsModal"
    participant API as "tRPC: bankConnections"
    participant Provider as "Plaid/Teller/GoCardless"
    
    User->>UI: Click "Connect bank account"
    UI->>API: get() connections
    UI->>User: Show BankSearchContent
    User->>UI: Select Bank Provider
    UI->>API: banking.plaidLink.mutate() (example)
    API->>Provider: Create Link Token/Session
    Provider-->>UI: link_token / auth_url
    UI->>User: Open Provider Modal (Iframe/Redirect)
```

Sources: [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:14-60](), [apps/dashboard/src/components/reconnect-provider.tsx:61-82]()

### Credential Management and Encryption
Bank credentials (e.g., `access_token`) are stored in the `bank_connections` table. Sensitive details like account numbers and IBANs are fetched on-demand and decrypted only when the user explicitly requests to "reveal" them in the UI.

- **Storage**: The `bank_connections` table stores `access_token`, `enrollment_id`, and `institution_id` [apps/dashboard/src/components/reconnect-provider.tsx:30-35]().
- **Decryption**: The `bankAccounts.getDetails` tRPC procedure handles the decryption of sensitive fields like `iban` and `accountNumber` [apps/dashboard/src/components/bank-account.tsx:132-137]().

Sources: [apps/dashboard/src/components/bank-account.tsx:132-137](), [apps/dashboard/src/components/bank-account.tsx:184-185]()

### Connection Health and Reconnection
Connections can enter a `disconnected` or `expired` state. The system monitors these via the `connectionStatus` utility [apps/dashboard/src/components/bank-connections.tsx:52]().

- **Status Monitoring**: `buildConnectionIssues` aggregates issues from bank and inbox providers [apps/dashboard/src/components/connection-status.tsx:82]().
- **Reconnect Flow**: The `ReconnectProvider` component handles the logic for re-authorizing with the provider while maintaining the same `connection_id` [apps/dashboard/src/components/reconnect-provider.tsx:44-53]().
- **Logic Routing**: Plaid uses "update mode" which preserves account IDs (triggering a `sync`), while Teller may change account IDs (triggering a `reconnect` job) [apps/dashboard/src/components/reconnect-provider.tsx:93-115]().

Sources: [apps/dashboard/src/components/bank-connections.tsx:45-128](), [apps/dashboard/src/components/reconnect-provider.tsx:22-42](), [apps/dashboard/src/components/reconnect-provider.tsx:87-120]()

---

## Transaction Synchronization

### Manual Sync Workflow
Users can trigger a manual sync via the `SyncTransactions` component, which calls a server action `manualSyncTransactionsAction` [apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts:10]().

```mermaid
graph LR
    User["User Click Sync"] --> Action["manualSyncTransactionsAction"]
    Action --> Verify["Verify Team Ownership"]
    Verify --> Trigger["Trigger.dev Task:<br/>'sync-connection'"]
    Trigger --> Worker["Worker Process"]
    Worker --> API["Banking Provider API"]
    API --> DB["Upsert Transactions"]
```

Sources: [apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts:10-44](), [apps/dashboard/src/components/bank-connections.tsx:135-147]()

### Background Sync (Trigger.dev)
The system utilizes Trigger.dev for scheduled synchronization. The `sync-connection` task is responsible for:
1. Fetching transactions from the provider.
2. Deduplicating records.
3. Updating account balances.
4. Logging events (e.g., `TransactionsManualSync`) [apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts:18-21]().

Sources: [apps/dashboard/src/actions/transactions/manual-sync-transactions-action.ts:38-41](), [packages/events/src/events.ts:58-61]()

---

## Implementation Details

### Provider Redirect Handlers
For providers using OAuth redirects (Enable Banking, GoCardless), dedicated API routes handle the callback and session exchange.

- **Enable Banking Handler**: The `/api/enablebanking/session` route processes the `code` and `state`, determining if the flow was a new `connect` or a `reconnect` [apps/dashboard/src/app/api/enablebanking/session/route.ts:7-96](). It then uses `trpc.banking.enablebankingExchange` to finalize the session [apps/dashboard/src/app/api/enablebanking/session/route.ts:46]().

Sources: [apps/dashboard/src/app/api/enablebanking/session/route.ts:7-96]()

### UI Components and State

| Component | Role |
|-----------|------|
| `BankAccount` | Displays individual account balance, type, and sensitive details (masked) [apps/dashboard/src/components/bank-account.tsx:94](). |
| `BankConnections` | Manages the list of active provider connections and their statuses [apps/dashboard/src/components/bank-connections.tsx:1](). |
| `ReconnectProvider` | Abstracted button/icon that launches provider-specific auth flows [apps/dashboard/src/components/reconnect-provider.tsx:44](). |
| `ConnectionStatus` | A global hover-card showing all current connection issues across the team [apps/dashboard/src/components/connection-status.tsx:63](). |

Sources: [apps/dashboard/src/components/bank-account.tsx:94-200](), [apps/dashboard/src/components/bank-connections.tsx:130-190](), [apps/dashboard/src/components/connection-status.tsx:63-116]()

### Event Tracking
Banking actions are tracked for analytics using the `LogEvents` constants and the `setupAnalytics` client.

- **Key Events**: `ConnectBankCompleted`, `ConnectBankFailed`, `ReconnectConnection`, `DeleteConnection`.

Sources: [packages/events/src/events.ts:18-53](), [packages/events/src/server.ts:3-21]()

---

## Data Flow: Bank Connection Setup

```mermaid
graph TD
    subgraph "Frontend (Dashboard)"
        Modal["ConnectTransactionsModal"]
        Search["BankSearchContent"]
        Select["SelectBankAccountsModal"]
    end

    subgraph "Backend (API/tRPC)"
        Exchange["banking.enablebankingExchange"]
        Sync["bankConnections.reconnect"]
    end

    Modal -->|"Step: connect"| Search
    Search -->|"User Authenticates"| Exchange
    Exchange -->|"Step: account"| Select
    Select -->|"User selects accounts"| Sync
    Sync -->|"Finalize"| Success["BankConnections UI Update"]
```

Sources: [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:14-27](), [apps/dashboard/src/components/modals/select-bank-accounts.tsx:7-33](), [apps/dashboard/src/app/api/enablebanking/session/route.ts:54-65]()

---

# Page: Caching Strategy

# Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env-template](apps/api/.env-template)
- [apps/api/src/schemas/bank-connections.ts](apps/api/src/schemas/bank-connections.ts)
- [apps/api/src/trpc/init.ts](apps/api/src/trpc/init.ts)
- [apps/api/src/trpc/middleware/primary-read-after-write.ts](apps/api/src/trpc/middleware/primary-read-after-write.ts)
- [apps/api/src/trpc/middleware/team-permission.ts](apps/api/src/trpc/middleware/team-permission.ts)
- [apps/api/src/trpc/routers/bank-connections.ts](apps/api/src/trpc/routers/bank-connections.ts)
- [apps/api/src/trpc/routers/user.ts](apps/api/src/trpc/routers/user.ts)
- [apps/api/src/utils/db-retry.ts](apps/api/src/utils/db-retry.ts)
- [apps/dashboard/.env-example](apps/dashboard/.env-example)
- [apps/dashboard/src/components/add-account-button.tsx](apps/dashboard/src/components/add-account-button.tsx)
- [apps/dashboard/src/components/app-connection-toast.tsx](apps/dashboard/src/components/app-connection-toast.tsx)
- [apps/dashboard/src/hooks/use-team.ts](apps/dashboard/src/hooks/use-team.ts)
- [apps/dashboard/src/hooks/use-user.ts](apps/dashboard/src/hooks/use-user.ts)
- [apps/worker/src/config.ts](apps/worker/src/config.ts)
- [packages/cache/package.json](packages/cache/package.json)
- [packages/cache/src/redis-client.ts](packages/cache/src/redis-client.ts)
- [packages/cache/src/shared-redis.ts](packages/cache/src/shared-redis.ts)
- [packages/cache/src/team-cache.ts](packages/cache/src/team-cache.ts)
- [packages/db/migrations/0025_add_transactions_reports_index.sql](packages/db/migrations/0025_add_transactions_reports_index.sql)
- [packages/db/src/instrument.ts](packages/db/src/instrument.ts)
- [packages/db/src/queries/bank-connections.ts](packages/db/src/queries/bank-connections.ts)
- [packages/encryption/src/index.ts](packages/encryption/src/index.ts)
- [packages/logger/package.json](packages/logger/package.json)

</details>



This document describes the multi-layer caching architecture used throughout the Midday platform to optimize performance, reduce database load, and ensure data consistency. The system employs Redis for cross-request persistence, in-memory caches for request deduplication, and a read-after-write mechanism to handle database replication lag.

## Caching Architecture Overview

The caching strategy operates at multiple levels, utilizing both distributed Redis storage and local memory.

**Caching Architecture Layers**

```mermaid
graph TB
    subgraph "Client Layer"
        [Browser]
        [ReactQuery] -- "@tanstack/react-query" --> [Browser]
    end
    
    subgraph "Next.js / API Layer"
        direction TB
        [getSharedRedisClient] -- "packages/cache/src/shared-redis.ts" --> [SharedRedis]
        [teamCache] -- "RedisCache('team')" --> [SharedRedis]
        [replicationCache] -- "RedisCache('replication')" --> [SharedRedis]
        [userCache] -- "RedisCache('user')" --> [SharedRedis]
    end
    
    subgraph "Infrastructure"
        [UpstashRedis] -- "Multi-region" --> [Infrastructure]
        [RailwayRedis] -- "BullMQ Queues" --> [Infrastructure]
    end
    
    [Browser] -->|"tRPC Call"| [teamCache]
    [Browser] -->|"tRPC Call"| [replicationCache]
    
    [teamCache] --> [getSharedRedisClient]
    [replicationCache] --> [getSharedRedisClient]
    [userCache] --> [getSharedRedisClient]
    
    [getSharedRedisClient] -->|"REDIS_URL"| [UpstashRedis]
    
    subgraph "Workers"
        [BullMQWorker]
    end
    
    [BullMQWorker] -->|"REDIS_QUEUE_URL"| [RailwayRedis]
```

**Sources:** [packages/cache/src/shared-redis.ts:174-202](), [packages/cache/src/redis-client.ts:30-38](), [apps/api/.env-template:65-71]()

## Redis Caching Implementation

Midday uses **Upstash multi-region Redis** for distributed caching. The system is designed to route reads to the nearest replica and writes to the primary automatically via the `REDIS_URL` [packages/cache/src/shared-redis.ts:167-168]().

### Core Cache Instances
The system implements specialized cache instances via the `RedisCache` class [packages/cache/src/redis-client.ts:30-38]():

| Cache Name | Prefix | TTL | Purpose |
|------------|--------|-----|---------|
| `apiKeyCache` | `api-key` | 30 min | Caches API key lookups [packages/cache/package.json:14-14]() |
| `userCache` | `user` | 30 min | Caches user profile data [packages/cache/package.json:15-15]() |
| `teamCache` | `team` | 30 min | Caches team access permissions [packages/cache/src/team-cache.ts:5-5]() |
| `replicationCache` | `replication`| 10 sec | Tracks recent mutations for consistency [packages/cache/package.json:16-16]() |
| `bankingCache` | `banking` | Varies | Caches bank connection states [packages/cache/package.json:22-22]() |

### The RedisCache Class
The `RedisCache` class provides a type-safe wrapper around the shared Redis client with built-in timeouts and error handling [packages/cache/src/redis-client.ts:30-212]().

- **Timeout Protection**: Commands are wrapped in `withTimeout` to prevent hanging requests (1.5s timeout) [packages/cache/src/redis-client.ts:6-28]().
- **In-flight Deduplication**: Multiple concurrent `get` requests for the same key are merged into a single Redis call using an `inflight` Map [packages/cache/src/redis-client.ts:33-94]().
- **Graceful Degradation**: If Redis is unavailable (checked via `isConnected` and `waitForRedisReady`), the client logs a warning and returns `undefined` rather than throwing, allowing the application to fall back to the database [packages/cache/src/redis-client.ts:73-77]().

**Sources:** [packages/cache/src/redis-client.ts:6-125](), [packages/cache/src/shared-redis.ts:208-217]()

## Team Permissions Caching

Authorization checks are a primary consumer of the caching layer. The `withTeamPermission` middleware uses `teamCache` to avoid redundant database lookups on every protected tRPC procedure.

### Permission Resolution Flow

```mermaid
sequenceDiagram
    participant Middleware as "withTeamPermission (team-permission.ts)"
    participant Cache as "teamCache (RedisCache)"
    participant DB as "db (PostgreSQL)"

    Middleware->>DB: "users.findFirst (with usersOnTeams)"
    Note over DB: "withRetryOnPrimary()"
    DB-->>Middleware: "User + Memberships"
    
    alt "has teamId"
        Middleware->>Cache: "get('user:{userId}:team:{teamId}')"
        Cache-->>Middleware: "cached access (boolean | undefined)"
        
        alt "cache miss (undefined)"
            Middleware->>Middleware: "Check membership list in result"
            Middleware->>Cache: "set('user:{userId}:team:{teamId}', hasAccess)"
        end
    end
    
    Middleware-->>Middleware: "Return resolution to next()"
```

**Sources:** [apps/api/src/trpc/middleware/team-permission.ts:42-108](), [packages/cache/src/team-cache.ts:7-10]()

## Read-After-Write Consistency

Because Midday uses a primary-replica database architecture [apps/api/.env-template:11-16](), there is a risk of "stale reads" immediately after a mutation due to replication lag.

### Replication Cache Strategy
The system handles this via a `withPrimaryReadAfterWrite` middleware [apps/api/src/trpc/init.ts:14-15]().

1. **Mutation Tracking**: When a mutation occurs, the system flags the entity in the `replicationCache`.
2. **Force Primary**: The `protectedProcedure` and `publicProcedure` use `withPrimaryDbMiddleware` [apps/api/src/trpc/init.ts:121-127](). This middleware can check for replication lag and use the `x-force-primary` header or internal state to route queries to `DATABASE_PRIMARY_URL` instead of regional replicas [apps/api/src/trpc/init.ts:56-57]().
3. **Retry Logic**: Queries like `user.me` use `withRetryOnPrimary` to handle cases where a user might not be found in a replica immediately after signup [apps/api/src/trpc/routers/user.ts:22-24]().

**Sources:** [apps/api/src/trpc/init.ts:104-110](), [apps/api/src/trpc/routers/user.ts:19-34](), [apps/api/src/utils/db-retry.ts:1-10]()

## Client-Side Caching (React Query)

The Dashboard application uses `@tanstack/react-query` integrated with tRPC for client-side state management and optimistic updates.

### User Data Caching
The `useUserQuery` hook manages the current user's state with a long refetch interval (6 hours), as user profile data changes infrequently [apps/dashboard/src/hooks/use-user.ts:6-16]().

### Optimistic Updates
The `useUserMutation` hook implements an optimistic update pattern:
1. **onMutate**: Cancels outgoing queries for `user.me` and snapshots current data [apps/dashboard/src/hooks/use-user.ts:24-32]().
2. **Update**: Immediately updates the cache with the new data provided in the mutation [apps/dashboard/src/hooks/use-user.ts:34-37]().
3. **onError**: Reverts to the snapshot if the server call fails [apps/dashboard/src/hooks/use-user.ts:41-47]().
4. **onSettled**: Triggers a background refetch via `invalidateQueries` to ensure synchronization [apps/dashboard/src/hooks/use-user.ts:48-53]().

**Sources:** [apps/dashboard/src/hooks/use-user.ts:18-56](), [apps/dashboard/src/hooks/use-team.ts:15-55]()

## Cache Invalidation Patterns

Invalidation is handled through both TTL and manual deletion.

- **Time-Based (TTL)**: The `teamCache` uses a 30-minute TTL [packages/cache/src/team-cache.ts:5-5]().
- **Manual Invalidation**: The `teamCache` provides an `invalidateForUser` method that clears both the specific team access key and the general `teamPermissionsCache` [packages/cache/src/team-cache.ts:17-31](). This is used during actions like `switchTeam` [apps/api/src/trpc/routers/user.ts:62-69]().
- **Graceful Shutdown**: The system closes the shared Redis connection via `closeSharedRedisClient` during process termination to prevent resource leaks [packages/cache/src/shared-redis.ts:223-231]().

**Sources:** [packages/cache/src/team-cache.ts:17-31](), [apps/api/src/trpc/routers/user.ts:62-69](), [packages/cache/src/shared-redis.ts:223-231]()

---

# Page: Transaction Categorization

# Transaction Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/schemas/transaction-categories.ts](apps/api/src/schemas/transaction-categories.ts)
- [apps/api/src/trpc/routers/transaction-categories.ts](apps/api/src/trpc/routers/transaction-categories.ts)
- [apps/dashboard/src/actions/ai/get-tax-rate.ts](apps/dashboard/src/actions/ai/get-tax-rate.ts)
- [apps/dashboard/src/components/add-transactions.tsx](apps/dashboard/src/components/add-transactions.tsx)
- [apps/dashboard/src/components/forms/category-edit-form.tsx](apps/dashboard/src/components/forms/category-edit-form.tsx)
- [apps/dashboard/src/components/forms/category-form.tsx](apps/dashboard/src/components/forms/category-form.tsx)
- [apps/dashboard/src/components/forms/transaction-create-form.tsx](apps/dashboard/src/components/forms/transaction-create-form.tsx)
- [apps/dashboard/src/components/forms/transaction-edit-form.tsx](apps/dashboard/src/components/forms/transaction-edit-form.tsx)
- [apps/dashboard/src/components/tables/categories/columns.tsx](apps/dashboard/src/components/tables/categories/columns.tsx)
- [apps/dashboard/src/components/tables/categories/header.tsx](apps/dashboard/src/components/tables/categories/header.tsx)
- [apps/dashboard/src/components/tables/categories/table.tsx](apps/dashboard/src/components/tables/categories/table.tsx)
- [apps/dashboard/src/components/tax-amount.tsx](apps/dashboard/src/components/tax-amount.tsx)
- [apps/dashboard/src/components/tax-rate-assistant.tsx](apps/dashboard/src/components/tax-rate-assistant.tsx)
- [apps/dashboard/src/components/tax-rate-input.tsx](apps/dashboard/src/components/tax-rate-input.tsx)
- [apps/dashboard/src/hooks/use-transaction-params.ts](apps/dashboard/src/hooks/use-transaction-params.ts)
- [apps/dashboard/src/types/react-table.d.ts](apps/dashboard/src/types/react-table.d.ts)
- [packages/categories/src/tax-rates/index.ts](packages/categories/src/tax-rates/index.ts)
- [packages/db/src/queries/transaction-categories.ts](packages/db/src/queries/transaction-categories.ts)
- [packages/db/src/queries/transaction-enrichment.ts](packages/db/src/queries/transaction-enrichment.ts)
- [packages/jobs/src/tasks/transactions/enrich-transaction.ts](packages/jobs/src/tasks/transactions/enrich-transaction.ts)
- [packages/jobs/src/utils/enrichment-helpers.ts](packages/jobs/src/utils/enrichment-helpers.ts)
- [packages/jobs/src/utils/enrichment-schema.ts](packages/jobs/src/utils/enrichment-schema.ts)
- [packages/utils/src/tax.test.ts](packages/utils/src/tax.test.ts)
- [packages/utils/src/tax.ts](packages/utils/src/tax.ts)

</details>



## Purpose and Scope

This document describes the transaction categorization system in Midday, which automatically classifies financial transactions into meaningful categories for reporting and analysis. The system combines AI-powered categorization using Google Gemini with rule-based matching to assign transactions to a hierarchical category structure. It covers the category data model, the categorization algorithms, category management workflows, and the user interface components.

For information about transaction management and display, see [Transaction Management System](). For financial reporting that uses these categories, see [Queries and Mutations]().

---

## Category Hierarchy and Data Model

### Category Structure

Midday uses a two-level hierarchical category system with parent categories representing broad business areas and child categories for specific expense or revenue types. The category hierarchy is defined in both the database schema and code-level definitions.

**Core Categories for AI Classification:**

The system defines a subset of categories that are specifically suitable for AI-powered classification, ranging from operational expenses to banking fees.

| Category Slug | Purpose |
|--------------|---------|
| `software` | SaaS subscriptions, development tools |
| `travel` | Business trips, transportation |
| `marketing` | Marketing services, agencies |
| `professional-services-fees` | Legal, accounting, consulting |
| `equipment` | Computers, furniture, tools >$500 |
| `utilities` | Electric, water, gas, internet |
| `uncategorized` | Fallback for uncertain classifications |

Sources: [packages/jobs/src/utils/enrichment-schema.ts:4-59](), [packages/jobs/src/utils/enrichment-helpers.ts:93-114]()

### Database Schema

The `transaction_categories` table stores the hierarchy. Categories are scoped to a `team_id` or marked as `system` categories.

```mermaid
erDiagram
    "public.transaction_categories" {
        uuid id PK
        text name
        text slug
        text description
        text color
        boolean system
        numeric tax_rate
        text tax_type
        uuid parent_id FK
        uuid team_id FK
        timestamp created_at
    }
    
    "public.transactions" {
        uuid id PK
        uuid category_id FK
        text category_slug
        uuid team_id FK
        numeric amount
        text currency
        timestamp date
        boolean enrichment_completed
    }
    
    "public.teams" {
        uuid id PK
        text name
    }
    
    "public.transaction_categories" ||--o{ "public.transaction_categories" : "parent_id"
    "public.transaction_categories" ||--o{ "public.transactions" : "category_id"
    "public.teams" ||--o{ "public.transaction_categories" : "team_id"
    "public.teams" ||--o{ "public.transactions" : "team_id"
```

**Key Schema Features:**

- **Hierarchical Structure**: Categories use `parent_id` to create a two-level hierarchy. Parent categories have `parent_id = null`, child categories reference their parent [apps/dashboard/src/components/tables/categories/columns.tsx:93-94]().
- **System vs Custom**: The `system` boolean flag distinguishes built-in categories from user-created ones [apps/dashboard/src/components/tables/categories/columns.tsx:202-208]().
- **Visual Identity**: Each category has a `color` field for UI display [apps/dashboard/src/components/tables/categories/columns.tsx:151-152]().
- **Tax Support**: Categories include `taxRate` and `taxType` (e.g., `vat`, `sales_tax`, `gst`) fields for automatic tax calculations [apps/dashboard/src/components/tables/categories/columns.tsx:213-224](), [packages/utils/src/tax.ts:1-42]().
- **Enrichment State**: Transactions track processing state via `enrichment_completed` to prevent redundant AI calls [packages/db/src/queries/transaction-enrichment.ts:58-58]().

Sources: [apps/dashboard/src/components/tables/categories/columns.tsx:76-101](), [packages/db/src/queries/transaction-enrichment.ts:10-19](), [apps/dashboard/src/components/forms/category-edit-form.tsx:28-38](), [packages/utils/src/tax.ts:1-42]()

---

## AI-Powered Categorization

### Categorization Flow

The enrichment process is handled by the `enrichTransactions` task, which uses `google("gemini-2.5-flash-lite")` to categorize and extract legal merchant names from transactions in batches.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Raw Transaction Data<br/>Description, Amount, Currency"]
        Gemini["Google Gemini 2.5 Flash Lite<br/>LLM Analysis"]
        Prompt["Enrichment Prompt<br/>Rules & Examples"]
    end

    subgraph "Code Entity Space"
        EnrichTask["enrich-transaction.ts<br/>enrichTransactions schemaTask"]
        Schema["enrichment-schema.ts<br/>enrichmentSchema Zod Object"]
        Helpers["enrichment-helpers.ts<br/>generateEnrichmentPrompt()"]
        DBQueries["transaction-enrichment.ts<br/>updateTransactionEnrichments()"]
    end

    Input --> EnrichTask
    EnrichTask --> Helpers
    Helpers --> Prompt
    Prompt --> Gemini
    Gemini --> Schema
    Schema --> DBQueries
```

**Categorization Process:**

1. **Batch Preparation**: Transactions needing enrichment are fetched via `getTransactionsForEnrichment` [packages/db/src/queries/transaction-enrichment.ts:34-61]().
2. **Prompt Generation**: `generateEnrichmentPrompt` constructs a detailed prompt including legal entity transformation rules (e.g., "AMZN MKTP" → "Amazon.com Inc") and a list of allowed `transactionCategories` [packages/jobs/src/utils/enrichment-helpers.ts:16-132]().
3. **Structured Output**: The system uses `generateObject` with `output: "array"` and `enrichmentSchema` to receive structured JSON from Gemini [packages/jobs/src/tasks/transactions/enrich-transaction.ts:69-75]().
4. **Confidence Thresholds**: Results are only applied if they meet `CONFIDENCE_THRESHOLDS`. Category assignments require `CATEGORY_MIN` (0.7) confidence, while merchant name extraction requires `MERCHANT_MIN` (0.6) [packages/jobs/src/utils/enrichment-schema.ts:104-123]().
5. **Database Update**: Validated updates are applied in chunks of 50 via `updateTransactionEnrichments`, which also sets `enrichmentCompleted: true` [packages/db/src/queries/transaction-enrichment.ts:119-146]().

Sources: [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26-52](), [packages/jobs/src/utils/enrichment-helpers.ts:16-132](), [packages/jobs/src/utils/enrichment-schema.ts:104-123](), [packages/db/src/queries/transaction-enrichment.ts:70-152]()

---

## Category Management UI

### Category Display and Hierarchy

The `DataTable` in `apps/dashboard/src/components/tables/categories/table.tsx` renders the category list using a flattened hierarchy approach.

- **Flattening Logic**: `flattenCategories` converts the nested category tree into a flat array where children are flagged with `isChild: true` and linked via `parentId` [apps/dashboard/src/components/tables/categories/columns.tsx:76-101]().
- **Interactive Hierarchy**: Parent rows include toggle buttons (Chevron) to expand or collapse child categories, managed via `expandedCategories` state [apps/dashboard/src/components/tables/categories/table.tsx:33-35]().
- **Search Filtering**: A custom filter allows users to find categories by name. If a child matches, its parent is also shown to maintain context [apps/dashboard/src/components/tables/categories/table.tsx:95-112]().

Sources: [apps/dashboard/src/components/tables/categories/table.tsx:32-112](), [apps/dashboard/src/components/tables/categories/columns.tsx:103-211]()

### Editing and Forms

Categories can be created or modified through the `CategoryEditForm`.

- **Form Fields**: Supports editing `name`, `color`, `taxRate`, `taxType`, and the `parentId` [apps/dashboard/src/components/forms/category-edit-form.tsx:28-38]().
- **Hierarchy Constraints**: If a category already has children, the UI prevents changing its `parentId` to maintain integrity [apps/dashboard/src/components/forms/category-edit-form.tsx:176-181]().
- **Invalidation**: Updating a category's `taxRate` or `excluded` status triggers `invalidateTransactionQueries` to refresh financial reports and transaction views [apps/dashboard/src/components/forms/category-edit-form.tsx:85-90]().

Sources: [apps/dashboard/src/components/forms/category-edit-form.tsx:46-95](), [apps/dashboard/src/components/forms/category-edit-form.tsx:164-195]()

---

## Transaction Table Integration

Categories are a core part of the transaction lifecycle in the dashboard.

- **Manual Selection**: Users can manually assign categories using the `SelectCategory` component within `TransactionCreateForm` or `TransactionEditForm` [apps/dashboard/src/components/forms/transaction-create-form.tsx:40-40](), [apps/dashboard/src/components/forms/transaction-edit-form.tsx:27-27]().
- **Optimistic Updates**: When a category is changed on a transaction, `useMutation` optimistically updates both the list and detail views before the server responds [apps/dashboard/src/components/forms/transaction-edit-form.tsx:106-152]().
- **Manual Creation**: Transactions can be manually created with a specific `categorySlug` and `transactionType` (income/expense) [apps/dashboard/src/components/forms/transaction-create-form.tsx:50-73]().

Sources: [apps/dashboard/src/components/forms/transaction-edit-form.tsx:59-170](), [apps/dashboard/src/components/forms/transaction-create-form.tsx:121-144]()

---

## Localization and Tooltips

Category metadata is localized to provide context to users.

- **Localized Descriptions**: The `CategoryTooltip` attempts to fetch a localized description using the category slug (e.g., `t("transaction_categories.software")`) for system categories [apps/dashboard/src/components/tables/categories/columns.tsx:59-70]().
- **User Descriptions**: If a user has provided a custom description for a category, it takes priority over system localization [apps/dashboard/src/components/tables/categories/columns.tsx:55-57]().
- **System Labels**: Categories with `system: true` are visually distinguished with a "System" badge in the UI [apps/dashboard/src/components/tables/categories/columns.tsx:202-208]().

Sources: [apps/dashboard/src/components/tables/categories/columns.tsx:51-73](), [apps/dashboard/src/components/tables/categories/columns.tsx:202-208]()

---

# Page: AI Assistant and MCP Integration

# AI Assistant and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/evals/fixtures.ts](apps/api/evals/fixtures.ts)
- [apps/api/evals/scorers.ts](apps/api/evals/scorers.ts)
- [apps/api/evals/tool-selection.eval.ts](apps/api/evals/tool-selection.eval.ts)
- [apps/api/src/__tests__/e2e/rest-api.e2e.test.ts](apps/api/src/__tests__/e2e/rest-api.e2e.test.ts)
- [apps/api/src/chat/prompt.ts](apps/api/src/chat/prompt.ts)
- [apps/api/src/chat/tools.ts](apps/api/src/chat/tools.ts)
- [apps/api/src/chat/utils.ts](apps/api/src/chat/utils.ts)
- [apps/api/src/composio/client.ts](apps/api/src/composio/client.ts)
- [apps/api/src/mcp/apps.ts](apps/api/src/mcp/apps.ts)
- [apps/api/src/mcp/tools/customers.ts](apps/api/src/mcp/tools/customers.ts)
- [apps/api/src/mcp/tools/documents.ts](apps/api/src/mcp/tools/documents.ts)
- [apps/api/src/mcp/tools/inbox.ts](apps/api/src/mcp/tools/inbox.ts)
- [apps/api/src/mcp/tools/invoices.ts](apps/api/src/mcp/tools/invoices.ts)
- [apps/api/src/mcp/tools/tags.ts](apps/api/src/mcp/tools/tags.ts)
- [apps/api/src/mcp/tools/tracker.ts](apps/api/src/mcp/tools/tracker.ts)
- [apps/api/src/mcp/types.ts](apps/api/src/mcp/types.ts)
- [apps/api/src/mcp/utils.ts](apps/api/src/mcp/utils.ts)
- [apps/api/src/rest/routers/chat.ts](apps/api/src/rest/routers/chat.ts)
- [apps/api/src/rest/routers/mcp.ts](apps/api/src/rest/routers/mcp.ts)
- [apps/api/src/schemas/customers.ts](apps/api/src/schemas/customers.ts)
- [apps/api/src/schemas/invoice.ts](apps/api/src/schemas/invoice.ts)
- [apps/api/src/trpc/routers/invoice.ts](apps/api/src/trpc/routers/invoice.ts)
- [apps/dashboard/src/components/chat/chat-context.tsx](apps/dashboard/src/components/chat/chat-context.tsx)
- [apps/dashboard/src/components/chat/chat-input.tsx](apps/dashboard/src/components/chat/chat-input.tsx)
- [apps/dashboard/src/components/chat/chat-invalidation.ts](apps/dashboard/src/components/chat/chat-invalidation.ts)
- [apps/dashboard/src/components/chat/chat-invoice-canvas.tsx](apps/dashboard/src/components/chat/chat-invoice-canvas.tsx)
- [apps/dashboard/src/components/chat/chat-messages.tsx](apps/dashboard/src/components/chat/chat-messages.tsx)
- [apps/dashboard/src/components/chat/chat-view.tsx](apps/dashboard/src/components/chat/chat-view.tsx)
- [apps/dashboard/src/components/chat/tool-call-group.tsx](apps/dashboard/src/components/chat/tool-call-group.tsx)
- [apps/dashboard/src/components/desktop-traffic-light.tsx](apps/dashboard/src/components/desktop-traffic-light.tsx)
- [apps/dashboard/src/components/header.tsx](apps/dashboard/src/components/header.tsx)
- [apps/dashboard/src/components/onboarding/chat-demo-with-rail.tsx](apps/dashboard/src/components/onboarding/chat-demo-with-rail.tsx)
- [apps/dashboard/src/components/widgets/ask-midday.tsx](apps/dashboard/src/components/widgets/ask-midday.tsx)
- [apps/dashboard/src/components/widgets/header.tsx](apps/dashboard/src/components/widgets/header.tsx)
- [apps/dashboard/src/components/widgets/index.tsx](apps/dashboard/src/components/widgets/index.tsx)
- [apps/dashboard/src/store/chat.ts](apps/dashboard/src/store/chat.ts)
- [apps/dashboard/src/styles/globals.css](apps/dashboard/src/styles/globals.css)
- [apps/website/src/app/docs/content/assistant-mcp.mdx](apps/website/src/app/docs/content/assistant-mcp.mdx)
- [apps/website/src/app/mcp/cursor/page.tsx](apps/website/src/app/mcp/cursor/page.tsx)
- [apps/website/src/app/mcp/opencode/page.tsx](apps/website/src/app/mcp/opencode/page.tsx)
- [apps/website/src/app/mcp/page.tsx](apps/website/src/app/mcp/page.tsx)
- [apps/website/src/app/mcp/zapier/page.tsx](apps/website/src/app/mcp/zapier/page.tsx)
- [apps/website/src/app/updates/posts/mcp.mdx](apps/website/src/app/updates/posts/mcp.mdx)
- [apps/website/src/components/app-logo.tsx](apps/website/src/components/app-logo.tsx)
- [apps/website/src/components/mcp-chatgpt.tsx](apps/website/src/components/mcp-chatgpt.tsx)
- [apps/website/src/components/mcp-claude.tsx](apps/website/src/components/mcp-claude.tsx)
- [apps/website/src/components/mcp-cursor.tsx](apps/website/src/components/mcp-cursor.tsx)
- [apps/website/src/components/mcp-opencode.tsx](apps/website/src/components/mcp-opencode.tsx)
- [apps/website/src/components/mcp-raycast.tsx](apps/website/src/components/mcp-raycast.tsx)
- [apps/website/src/components/mcp-zapier.tsx](apps/website/src/components/mcp-zapier.tsx)
- [apps/website/src/components/mcp.tsx](apps/website/src/components/mcp.tsx)
- [apps/website/src/data/apps.ts](apps/website/src/data/apps.ts)
- [packages/app-store/src/logos.ts](packages/app-store/src/logos.ts)
- [packages/app-store/src/opencode-mcp/config.ts](packages/app-store/src/opencode-mcp/config.ts)
- [packages/app-store/src/zapier-mcp/config.ts](packages/app-store/src/zapier-mcp/config.ts)
- [packages/db/src/queries/invoices.ts](packages/db/src/queries/invoices.ts)
- [packages/db/src/queries/tracker-entries.ts](packages/db/src/queries/tracker-entries.ts)
- [packages/invoice/src/utils/logo.ts](packages/invoice/src/utils/logo.ts)
- [packages/mcp-apps/package.json](packages/mcp-apps/package.json)
- [packages/mcp-apps/src/__tests__/build-output.test.ts](packages/mcp-apps/src/__tests__/build-output.test.ts)
- [packages/ui/src/components/animations/chat-demo-animation.tsx](packages/ui/src/components/animations/chat-demo-animation.tsx)

</details>



The AI Assistant and Model Context Protocol (MCP) system in Midday provides a unified interface for financial management. It bridges the gap between natural language requests and the platform's core business logic, enabling users to manage invoices, track time, and analyze transactions through a chat interface or external AI clients like Claude, ChatGPT, and Cursor.

## Overview and Architecture

Midday's AI strategy is built on three pillars:
1.  **Native Chat Assistant**: A high-fidelity chat experience integrated into the Dashboard.
2.  **Model Context Protocol (MCP)**: A standardized server that exposes Midday's tools to external AI ecosystems.
3.  **Composio Integration**: A connector system that allows the AI to reach out to 3rd-party services (Slack, Notion, Gmail) to perform cross-platform actions.

### System Data Flow

The following diagram illustrates how a user prompt is routed through the system, whether it originates from the internal dashboard or an external MCP client.

**AI Request Lifecycle**
```mermaid
graph TD
    subgraph "Client Layer"
        A["ChatView (apps/dashboard/src/components/chat/chat-view.tsx)"]
        B["External MCP Client (Claude/Cursor)"]
    end

    subgraph "API Layer (Hono)"
        C["chatRouter (apps/api/src/rest/routers/chat.ts)"]
        D["MCPServer (apps/api/src/mcp/server.ts)"]
    end

    subgraph "Orchestration"
        E["streamMiddayAssistant"]
        F["Tool Registry (apps/api/src/chat/tools.ts)"]
        G["Composio Client (apps/api/src/composio/client.ts)"]
    end

    subgraph "Execution Layer"
        H["DB Queries (packages/db/src/queries)"]
        I["External Services (Slack/Notion)"]
    end

    A -->|"POST /chat"| C
    B -->|"JSON-RPC"| D
    C --> E
    D --> F
    E --> F
    F --> G
    F --> H
    G --> I
```
**Sources:** [apps/api/src/rest/routers/chat.ts:48-176](), [apps/api/src/chat/tools.ts:1-20](), [apps/dashboard/src/components/chat/chat-view.tsx:77-142]()

---

## AI Assistant Implementation

The Assistant is exposed via the `ChatView` component in the dashboard. It uses the Vercel AI SDK to handle streaming responses and tool-calling UI states.

### System Prompt and Context
The system prompt is dynamically generated based on the user's environment in `buildSystemPrompt` [apps/api/src/chat/prompt.ts:25-30](). It injects critical business context such as:
*   **User Context**: Name, Team Name, and Base Currency [apps/api/src/chat/prompt.ts:33-36]().
*   **Temporal Context**: Current time, timezone, and fiscal periods (Quarter/Month starts) using `getDateContext` [apps/api/src/chat/prompt.ts:38-43]().
*   **File Context**: Summaries of recently uploaded documents processed by the inbox pipeline [apps/api/src/chat/prompt.ts:89-93]().

### Tool Routing Logic
The assistant follows strict routing rules defined in the system prompt:
*   **Midday Domains**: Requests regarding transactions, invoices, or time tracking are routed to internal tools via `search_tools` [apps/api/src/chat/prompt.ts:59-60]().
*   **External Services**: If a user mentions an app like "Notion" or "Slack", the assistant uses `COMPOSIO_SEARCH_TOOLS` to find and execute external actions [apps/api/src/chat/prompt.ts:75-81]().
*   **Web Search**: Real-time data (exchange rates, tax rules) is fetched via `web_search` [apps/api/src/chat/prompt.ts:62-68]().

**Sources:** [apps/api/src/chat/prompt.ts:25-114](), [apps/dashboard/src/components/chat/chat-view.tsx:77-142]()

---

## Model Context Protocol (MCP) Server

Midday implements an MCP server to expose its internal business logic as standardized tools. This allows users to connect their Midday account directly to AI IDEs and assistants.

### Supported Clients
The MCP server is compatible with several client types defined in `MCP_CLIENTS`:
*   **IDEs**: Cursor, Windsurf, Zed, Cline [apps/dashboard/src/components/chat/chat-input.tsx:26-30](), [apps/website/src/components/mcp.tsx:63-79]().
*   **Chat Interfaces**: Claude Desktop, ChatGPT, Perplexity, Manus [apps/dashboard/src/components/chat/chat-input.tsx:24-29]().

### Tool Definitions
Tools are registered with granular scopes to ensure security. For example, `registerTrackerTools` checks for `tracker-projects.read` or `tracker-entries.write` before exposing specific functions [apps/api/src/mcp/tools/tracker.ts:50-60]().

| Tool Name | Purpose | Data Source |
| :--- | :--- | :--- |
| `tracker_projects_list` | Lists time tracking projects with filtering | `getTrackerProjects` [apps/api/src/mcp/tools/tracker.ts:112-123]() |
| `tracker_entries_list` | Queries time logged in a date range | `getTrackerRecordsByRange` [apps/api/src/mcp/tools/tracker.ts:320-330]() |
| `invoices_list` | Lists invoices with status filtering | `getInvoices` [apps/api/src/mcp/tools/invoices.ts:149-159]() |
| `invoices_get` | Gets full invoice details and PDF URL | `getInvoiceById` [apps/api/src/mcp/tools/invoices.ts:211-225]() |

**Sources:** [apps/api/src/mcp/tools/tracker.ts:47-175](), [apps/api/src/mcp/tools/invoices.ts:96-235](), [apps/website/src/components/mcp.tsx:25-116]()

---

## Composio Connector System

The `Composio` integration enables the AI to perform actions in external applications. It acts as a bridge between the Midday API and the Composio platform.

### Implementation
The system uses `COMPOSIO_SEARCH_TOOLS` to discover actions and `COMPOSIO_MULTI_EXECUTE_TOOL` to run them.
*   **Discovery**: When a user says "Post this to Slack", the assistant searches for Slack-related tools using the app name to scope results [apps/api/src/chat/prompt.ts:79]().
*   **Execution**: Actions are executed using the user's connected account tokens managed by the Composio client [apps/api/src/composio/client.ts:1-10]().

**Sources:** [apps/api/src/chat/prompt.ts:75-88](), [apps/api/src/composio/client.ts:1-10]()

---

## Technical Data Flow: Chat to Code

This diagram bridges the natural language "Mention" system in the UI to the underlying MCP tool execution and database queries.

**Mention and Tool Execution Mapping**
```mermaid
sequenceDiagram
    participant UI as "ChatInput (apps/dashboard/src/components/chat/chat-input.tsx)"
    participant API as "ChatRouter (apps/api/src/rest/routers/chat.ts)"
    participant Tool as "TrackerTools (apps/api/src/mcp/tools/tracker.ts)"
    participant DB as "TrackerQueries (packages/db/src/queries/tracker-entries.ts)"

    UI->>API: "POST /chat { message: '@Acme Start timer', mentionedApps: [{slug: 'midday'}] }"
    API->>API: "buildSystemPrompt(ctx)"
    API->>Tool: "Invoke 'tracker_projects_list' (via search_tools)"
    Tool->>DB: "getTrackerProjects(db, { q: 'Acme' })"
    DB-->>Tool: "Return projectId: 'proj_123'"
    Tool->>DB: "startTimer(db, { projectId: 'proj_123' })"
    DB-->>UI: "Streaming Response: 'Timer started for Acme'"
```
**Sources:** [apps/dashboard/src/components/chat/chat-input.tsx:131-168](), [apps/api/src/mcp/tools/tracker.ts:178-210](), [packages/db/src/queries/tracker-entries.ts:186-232]()

---

## Dashboard Integration

The AI Assistant is integrated into the dashboard through the `OverviewView`, allowing it to toggle between a standard dashboard and a chat-centric view using the `assistant` query parameter [apps/dashboard/src/components/widgets/index.tsx:22-30]().

### UI Components
*   **ChatInput**: Handles text entry, file attachments (PDF/Images), and app mentions (`@app`) [apps/dashboard/src/components/chat/chat-input.tsx:82-97](). It uses `createMentionSpan` to render rich mention bubbles in the input area [apps/dashboard/src/components/chat/chat-input.tsx:131-168]().
*   **ChatInvoiceCanvas**: A side-panel that opens when the AI is editing or creating an invoice, providing a real-time preview triggered by `handleInvoiceUpdate` [apps/dashboard/src/components/chat/chat-view.tsx:114-120]().
*   **InputBar**: Wraps the chat input with backdrop blur and rate-limit warnings [apps/dashboard/src/components/chat/chat-view.tsx:55-75]().

### Rate Limiting and Quota
The UI monitors rate limits and displays warnings when the user approaches their quota [apps/dashboard/src/components/chat/chat-view.tsx:123-124]().
*   **Limit Warning**: Displays remaining message count when `remaining <= 10` [apps/dashboard/src/components/chat/chat-view.tsx:191-197]().
*   **Exceeded State**: Informs the user to wait when the limit is reached [apps/dashboard/src/components/chat/chat-view.tsx:192-193]().

**Sources:** [apps/dashboard/src/components/widgets/index.tsx:21-54](), [apps/dashboard/src/components/chat/chat-view.tsx:182-201](), [apps/dashboard/src/components/chat/chat-input.tsx:131-168]()

---

# Page: Notifications and Activity System

# Notifications and Activity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/trpc/routers/customers.ts](apps/api/src/trpc/routers/customers.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/inbox/page.tsx)
- [apps/dashboard/src/components/inbox/inbox-empty.tsx](apps/dashboard/src/components/inbox/inbox-empty.tsx)
- [apps/dashboard/src/components/inbox/inbox-header.tsx](apps/dashboard/src/components/inbox/inbox-header.tsx)
- [apps/dashboard/src/components/inbox/inbox-item.tsx](apps/dashboard/src/components/inbox/inbox-item.tsx)
- [apps/dashboard/src/components/inbox/inbox-ordering.tsx](apps/dashboard/src/components/inbox/inbox-ordering.tsx)
- [apps/dashboard/src/components/inbox/inbox-search.tsx](apps/dashboard/src/components/inbox/inbox-search.tsx)
- [apps/dashboard/src/components/inbox/inbox-tabs.tsx](apps/dashboard/src/components/inbox/inbox-tabs.tsx)
- [apps/dashboard/src/components/inbox/inbox-view.tsx](apps/dashboard/src/components/inbox/inbox-view.tsx)
- [apps/dashboard/src/components/notification-center/notification-item.tsx](apps/dashboard/src/components/notification-center/notification-item.tsx)
- [apps/dashboard/src/hooks/use-inbox-filter-params.ts](apps/dashboard/src/hooks/use-inbox-filter-params.ts)
- [apps/dashboard/src/hooks/use-inbox-params.ts](apps/dashboard/src/hooks/use-inbox-params.ts)
- [apps/dashboard/src/hooks/use-notifications.ts](apps/dashboard/src/hooks/use-notifications.ts)
- [apps/dashboard/src/hooks/use-realtime.ts](apps/dashboard/src/hooks/use-realtime.ts)
- [apps/worker/.env-template](apps/worker/.env-template)
- [apps/worker/src/processors/customers/enrich-customer.ts](apps/worker/src/processors/customers/enrich-customer.ts)
- [packages/customers/package.json](packages/customers/package.json)
- [packages/customers/src/enrichment/company-enrich.ts](packages/customers/src/enrichment/company-enrich.ts)
- [packages/customers/src/enrichment/enrich.ts](packages/customers/src/enrichment/enrich.ts)
- [packages/customers/src/enrichment/index.ts](packages/customers/src/enrichment/index.ts)
- [packages/customers/src/enrichment/schema.ts](packages/customers/src/enrichment/schema.ts)
- [packages/customers/src/enrichment/verify.ts](packages/customers/src/enrichment/verify.ts)
- [packages/db/src/queries/transaction-attachments.ts](packages/db/src/queries/transaction-attachments.ts)
- [packages/email/components/button.tsx](packages/email/components/button.tsx)
- [packages/email/components/footer.tsx](packages/email/components/footer.tsx)
- [packages/email/components/get-started.tsx](packages/email/components/get-started.tsx)
- [packages/email/components/logo-footer.tsx](packages/email/components/logo-footer.tsx)
- [packages/email/components/logo.tsx](packages/email/components/logo.tsx)
- [packages/email/components/theme.tsx](packages/email/components/theme.tsx)
- [packages/email/emails/connection-expire.tsx](packages/email/emails/connection-expire.tsx)
- [packages/email/emails/connection-issue.tsx](packages/email/emails/connection-issue.tsx)
- [packages/email/emails/invite.tsx](packages/email/emails/invite.tsx)
- [packages/email/emails/invoice-overdue.tsx](packages/email/emails/invoice-overdue.tsx)
- [packages/email/emails/invoice-paid.tsx](packages/email/emails/invoice-paid.tsx)
- [packages/email/emails/invoice-reminder.tsx](packages/email/emails/invoice-reminder.tsx)
- [packages/email/emails/invoice.tsx](packages/email/emails/invoice.tsx)
- [packages/email/emails/transactions.tsx](packages/email/emails/transactions.tsx)
- [packages/email/emails/welcome.tsx](packages/email/emails/welcome.tsx)
- [packages/email/locales/index.ts](packages/email/locales/index.ts)
- [packages/email/locales/translations.ts](packages/email/locales/translations.ts)

</details>



The Notifications and Activity system in Midday provides a centralized mechanism for delivering updates to users across multiple channels, including in-app notifications, email, and external integrations (Slack, WhatsApp). It manages the lifecycle of user activities, from event triggers in the backend to real-time delivery in the dashboard.

## System Architecture

The system is built on a decoupled architecture where events are logged as activities in the database and then dispatched through various providers.

### Data Flow and Delivery
The system monitors changes and triggers notifications through background workers and tRPC mutations.

**Activity and Notification Flow**
```mermaid
graph TD
    subgraph "Event Sources"
        BULLMQ["BullMQ Processors"]
        TRIGGER["Trigger.dev Tasks"]
        API["tRPC API Mutations"]
    end

    subgraph "Persistence"
        DB_ACT["activities Table"]
    end

    subgraph "Delivery Engine"
        REALTIME["Supabase Realtime"]
        RESEND["Resend API"]
        WHATSAPP["WhatsApp Business API"]
    end

    subgraph "Client Applications"
        DASH["Dashboard UI"]
        HOOK_NOTIF["useNotifications Hook"]
        HOOK_REAL["useRealtime Hook"]
    end

    BULLMQ -->|"Insert Activity"| DB_ACT
    TRIGGER -->|"Send Email"| RESEND
    API -->|"Insert Activity"| DB_ACT
    
    DB_ACT -->|"CDC Event"| REALTIME
    REALTIME -->|"Payload"| HOOK_REAL
    HOOK_REAL -->|"Callback"| HOOK_NOTIF
    HOOK_NOTIF -->|"Render"| DASH
```
**Sources:** [apps/dashboard/src/hooks/use-notifications.ts:66-81](), [apps/worker/.env-template:28-29](), [apps/worker/.env-template:67-72]()

## In-App Notification Center

The in-app notification system provides real-time updates to users within the dashboard. It uses a combination of tRPC for state management and Supabase Realtime for live updates.

### Notification Management Logic
The `useNotifications` hook is the primary interface for the notification center [apps/dashboard/src/hooks/use-notifications.ts:38]().

- **Priority Filtering**: The hook fetches notifications with `maxPriority: 3` to separate high-importance alerts from general activity logs [apps/dashboard/src/hooks/use-notifications.ts:48-53]().
- **State Management**: It handles "unread", "read", and "archived" statuses using `useMutation` for optimistic updates [apps/dashboard/src/hooks/use-notifications.ts:84-188]().
- **Real-time Synchronization**: The `useRealtime` hook subscribes to the `activities` table, filtering by `user_id` to trigger cache invalidation when new notifications arrive [apps/dashboard/src/hooks/use-notifications.ts:66-81]().
- **Optimistic UI**: When moving a notification to archived, the system immediately removes it from the inbox list and adds it to the archived list before the server confirms the change [apps/dashboard/src/hooks/use-notifications.ts:111-147]().

**Sources:** [apps/dashboard/src/hooks/use-notifications.ts:1-210](), [apps/dashboard/src/hooks/use-realtime.ts:1-20]()

## Email Notification System

Midday uses the `@midday/email` package, powered by `react-email` and `Resend`, to generate localized, themed emails.

### Email Template Architecture
Templates are defined as React components in `packages/email/emails`. They use a shared `EmailThemeProvider` to ensure consistent branding and support for dark mode adaptation using CSS filters [packages/email/components/logo.tsx:9-34]().

**Email Entity Mapping**
```mermaid
classDiagram
    class EmailThemeProvider {
        +preview Text
        +themeClasses
        +lightStyles
    }
    class TransactionsEmail {
        +fullName string
        +transactions Transaction[]
        +locale string
    }
    class InvoiceEmail {
        +customerName string
        +amount number
        +currency string
        +link string
    }
    class WelcomeEmail {
        +fullName string
    }
    class InvoiceOverdueEmail {
        +customerName string
        +invoiceNumber string
    }

    TransactionsEmail ..> EmailThemeProvider
    InvoiceEmail ..> EmailThemeProvider
    WelcomeEmail ..> EmailThemeProvider
    InvoiceOverdueEmail ..> EmailThemeProvider
```
**Sources:** [packages/email/emails/transactions.tsx:150-169](), [packages/email/emails/invoice.tsx:66-107](), [packages/email/emails/welcome.tsx:23-30](), [packages/email/emails/invoice-overdue.tsx:24-34]()

### Key Notification Types
1.  **Transaction Summaries**: The `TransactionsEmail` provides a digest of recent bank activities, including date, description, and amount [packages/email/emails/transactions.tsx:212-245]().
2.  **Invoicing Workflow**:
    *   `InvoiceEmail`: Sent to customers with structured Gmail schema data for better visibility in the recipient's inbox [packages/email/emails/invoice.tsx:109-118]().
    *   `InvoicePaidEmail`: Triggered when the system matches a bank transaction to an open invoice [packages/email/emails/invoice-paid.tsx:55-65]().
    *   `InvoiceOverdueEmail`: Sent when an invoice remains unpaid past its due date [packages/email/emails/invoice-overdue.tsx:58-64]().
3.  **Team & Access**:
    *   `InviteEmail`: Handles team invitations, including the inviter's details and the team name [packages/email/emails/invite.tsx:32-39]().

### Localization and Theming
- **Multi-language Support**: The `getI18n` utility manages translations for supported locales like `en` and `sv` [packages/email/locales/index.ts:8-12]().
- **Dynamic Theming**: `getEmailThemeClasses` and `getEmailInlineStyles` provide CSS variables and styles that adapt to "light" or "dark" contexts [packages/email/emails/transactions.tsx:158-159]().
- **Logo Adaptation**: The `Logo` component uses a CSS filter (`invert(1)`) for automatic dark mode adaptation in email clients that support `prefers-color-scheme` or specific Outlook attributes [packages/email/components/logo.tsx:10-34]().

**Sources:** [packages/email/locales/index.ts:1-28](), [packages/email/components/theme.tsx:1-20](), [packages/email/components/logo.tsx:6-45]()

## Multi-Channel Delivery

Beyond email and in-app, the system is designed for multi-channel delivery through the worker and bot integrations.

### External Integrations
The system configuration supports several external messaging platforms:
- **Slack**: Used for file processing and notifications via the Slack App integration [apps/worker/.env-template:15-20]().
- **WhatsApp**: Integrated via the WhatsApp Business API for direct messaging [apps/worker/.env-template:67-72]().
- **SMS**: Support for messaging via Sendblue [apps/worker/.env-template:108-111]().

### Activity Feed & Inbox
The `InboxView` in the dashboard serves as a high-level activity feed for document processing and bank synchronization [apps/dashboard/src/components/inbox/inbox-view.tsx:28]().
- **Real-time Updates**: It uses `useRealtime` to listen for `INSERT` and `UPDATE` events on the `inbox` table, triggering sounds and UI refreshes when document matching occurs [apps/dashboard/src/components/inbox/inbox-view.tsx:115-186]().
- **Virtualization**: For performance, the activity feed uses `useVirtualizer` to render large lists of inbox items efficiently [apps/dashboard/src/components/inbox/inbox-view.tsx:188-195]().

**Sources:** [apps/dashboard/src/components/inbox/inbox-view.tsx:1-213](), [apps/worker/.env-template:15-111]()

---

# Page: Shared Packages

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/email/package.json](packages/email/package.json)
- [packages/events/package.json](packages/events/package.json)
- [packages/jobs/package.json](packages/jobs/package.json)
- [packages/location/package.json](packages/location/package.json)
- [packages/supabase/package.json](packages/supabase/package.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



Shared packages are reusable TypeScript modules located in the `packages/` directory that provide core functionality to the five main applications (Dashboard, Website, API, Worker, Desktop). These packages encapsulate domain logic, UI components, data access, and infrastructure utilities, enabling code reuse across the monorepo while maintaining clear separation of concerns. The packages are organized using Bun workspaces and TurboRepo for efficient build orchestration.

For information about individual package implementations, see the sub-pages: [UI Component Library](#4.1), [Documents Package](#4.2), [Email Templates and Localization](#4.3), [Supabase Package](#4.4), [Jobs Package](#4.5), [Invoice Package](#4.6), and [Additional Packages](#4.7).

## Workspace Structure and Organization

The monorepo uses Bun workspaces to manage 25+ shared packages, with workspace definitions in [package.json:4-7]() specifying `packages/*` and `apps/*` as workspace roots. Each package has its own `package.json` with a scoped name following the pattern `@midday/<name>` and uses the `workspace:*` protocol for internal dependencies.

### System to Code Entity Mapping: Monorepo Orchestration

The following diagram bridges the high-level system concepts to the specific configuration files that define the monorepo structure.

```mermaid
graph TB
    subgraph "Monorepo Orchestration (Natural Language)"
        Workspace["Workspace Management"]
        Pipeline["Build Pipeline"]
        Deps["Dependency Catalog"]
    end

    subgraph "Code Entities (packages/ & apps/)"
        RootConfig["package.json"]
        TurboConfig["turbo.json"]
        BunLock["bun.lock"]
    end

    Workspace -- "defines" --> RootConfig
    Pipeline -- "configures" --> TurboConfig
    Deps -- "locks versions" --> BunLock

    RootConfig -- "references" --> P1["packages/ui"]
    RootConfig -- "references" --> P2["packages/supabase"]
    RootConfig -- "references" --> A1["apps/dashboard"]
```

**Sources:** [package.json:1-69](), [apps/dashboard/package.json:1-103](), [apps/website/package.json:1-41](), [apps/api/package.json:1-79]()

## Package Categories and Purposes

The shared packages are organized into three functional categories based on their primary responsibilities:

| Category | Packages | Purpose |
|----------|----------|---------|
| **UI & Components** | `@midday/ui`, `@midday/email`, `@midday/invoice`, `@midday/documents` | Reusable UI components, email templates, PDF generation, document parsing |
| **Data & Logic** | `@midday/db`, `@midday/supabase`, `@midday/trpc`, `@midday/banking`, `@midday/accounting`, `@midday/categories`, `@midday/customers`, `@midday/inbox`, `@midday/insights` | Database access, authentication, API clients, domain logic |
| **Infrastructure** | `@midday/cache`, `@midday/events`, `@midday/logger`, `@midday/encryption`, `@midday/utils`, `@midday/location`, `@midday/plans`, `@midday/health`, `@midday/import`, `@midday/job-client`, `@midday/notifications`, `@midday/app-store`, `@midday/desktop-client`, `@midday/mcp-apps`, `@midday/connectors` | Caching, analytics, logging, security, utilities, monitoring, AI connectors |

**Sources:** [apps/dashboard/package.json:16-91](), [apps/api/package.json:17-73](), [bun.lock:1-204]()

## Package Dependency Graph

The following diagram shows the dependency relationships between core packages. Foundation packages like `@midday/logger` and `@midday/utils` are consumed by many other packages, while domain packages like `@midday/banking` and `@midday/accounting` depend on data access layers.

```mermaid
graph TD
    subgraph "Foundation Layer"
        Logger["@midday/logger"]
        Utils["@midday/utils"]
        Encryption["@midday/encryption"]
        Plans["@midday/plans"]
        Location["@midday/location"]
    end
    
    subgraph "Data Access Layer"
        Supabase["@midday/supabase"]
        Cache["@midday/cache"]
        TRPC["@midday/trpc"]
    end
    
    subgraph "Domain Logic Layer"
        Banking["@midday/banking"]
        Categories["@midday/categories"]
        Accounting["@midday/accounting"]
        Documents["@midday/documents"]
        Inbox["@midday/inbox"]
    end
    
    subgraph "Presentation Layer"
        UI["@midday/ui"]
        Email["@midday/email"]
        Invoice["@midday/invoice"]
    end
    
    subgraph "Job Layer"
        Jobs["@midday/jobs"]
        Notifications["@midday/notifications"]
    end
    
    Banking --> Cache
    Banking --> Location
    Banking --> Logger
    
    Categories --> Logger
    Accounting --> Encryption
    Documents --> Utils
    
    Inbox --> Supabase
    Inbox --> Utils
    
    Cache --> Logger
    Supabase --> Banking
    
    UI --> Plans
    UI --> Utils
    
    Email --> UI
    Email --> Utils
    
    Invoice --> UI
    Invoice --> Utils
    
    Jobs --> Email
    Jobs --> Encryption
    Jobs --> Notifications
    Jobs --> Supabase
    
    Notifications --> Email
    Notifications --> Inbox
```

**Sources:** [packages/ui/package.json:104-105](), [packages/supabase/package.json:12-21](), [packages/jobs/package.json:16-34](), [packages/email/package.json:21-30]()

## Application Package Consumption

Applications consume packages differently based on their runtime environment and responsibilities. The Dashboard consumes the most packages as the primary user interface.

### System to Code Entity Mapping: Application Dependencies

This diagram maps application services to the internal workspace packages they depend on, as defined in their respective `package.json` files.

```mermaid
graph LR
    subgraph "Applications"
        Dash["@midday/dashboard"]
        API["@midday/api"]
        Web["@midday/website"]
    end

    subgraph "Workspace Packages"
        UI["@midday/ui"]
        Sup["@midday/supabase"]
        Inv["@midday/invoice"]
        Doc["@midday/documents"]
        Jobs["@midday/jobs"]
    end

    Dash -- "imports" --> UI
    Dash -- "imports" --> Sup
    Dash -- "imports" --> Inv
    Dash -- "imports" --> Doc

    API -- "imports" --> Jobs
    API -- "imports" --> Sup

    Web -- "imports" --> UI
```

**Sources:** [apps/dashboard/package.json:25-39](), [apps/website/package.json:16-18](), [apps/api/package.json:27-52]()

## Package Exports and Entry Points

Packages define explicit export maps in their `package.json` files to control which modules can be imported by consumers. This pattern enforces package boundaries.

### Example: @midday/supabase Exports

The `@midday/supabase` package provides separate entry points for different runtime environments, such as server, client, and job-specific clients [packages/supabase/package.json:25-37]().

```typescript
// From packages/supabase/package.json exports
{
  "./server": "./src/client/server.ts",      // Server-side client
  "./client": "./src/client/client.ts",      // Browser-side client
  "./middleware": "./src/client/middleware.ts", // Next.js middleware
  "./queries": "./src/queries/index.ts",     // Server-side queries
  "./types": "./src/types/index.ts"          // TypeScript types
}
```

**Sources:** [packages/supabase/package.json:25-37]()

### Example: @midday/ui Exports

The UI package exports individual components to enable tree-shaking and organized imports [packages/ui/package.json:18-102]().

```typescript
// Sample exports from packages/ui/package.json
{
  "./button": "./src/components/button.tsx",
  "./dialog": "./src/components/dialog.tsx",
  "./table": "./src/components/table.tsx",
  "./chart": "./src/components/chart.tsx",
  "./icons": "./src/components/icons.tsx"
}
```

**Sources:** [packages/ui/package.json:18-102]()

## Catalog Dependencies

The root `package.json` defines a `catalog` section that centralizes dependency versions across the monorepo [package.json:29-57](). This ensures consistent versions of shared dependencies like React, TypeScript, and AI SDKs.

```json
// From package.json catalog section
{
  "catalog": {
    "@ai-sdk/openai": "3.0.48",
    "ai": "6.0.141",
    "date-fns": "^4.1.0",
    "react": "19.2.4",
    "typescript": "^6.0.2",
    "zod": "^4.3.6"
  }
}
```

Packages reference catalog entries using `"dependency": "catalog:"` syntax in their `package.json` files [apps/dashboard/package.json:17-19]().

**Sources:** [package.json:29-57](), [apps/dashboard/package.json:17-19]()

## Package Development Scripts

Each package defines standard scripts for development and maintenance:

| Script | Purpose | Example Command |
|--------|---------|-----------------|
| `clean` | Remove build artifacts | `rm -rf .turbo node_modules` |
| `lint` | Check code quality | `biome check .` |
| `typecheck` | Validate types | `tsc --noEmit` |
| `db:generate` | Generate DB types | `supabase gen types ...` |

**Sources:** [packages/ui/package.json:11-16](), [packages/supabase/package.json:5-10](), [packages/jobs/package.json:5-12]()

## Key Package Overview

### @midday/ui
Contains 60+ reusable React components built on Radix UI primitives. Exports Tailwind CSS configuration and global styles. See [UI Component Library](#4.1) for details.

### @midday/documents
Handles document parsing and AI-powered data extraction. Includes utilities for PDF and Office files. See [Documents Package](#4.2) for details.

### @midday/email
Provides React Email templates for transactional emails with internationalization support. See [Email Templates and Localization](#4.3) for details.

### @midday/supabase
Wraps the Supabase client with type-safe query builders and authentication helpers. See [Supabase Package](#4.4) for details.

### @midday/jobs
Defines Trigger.dev job schemas and implementations for background tasks. See [Jobs Package](#4.5) for details.

### @midday/invoice
Generates invoice PDFs and HTML using React PDF renderer. See [Invoice Package](#4.6) for details.

### @midday/location
Exports static data files for countries, currencies, and timezones [packages/location/package.json:13-20]().

### @midday/events
Wraps OpenPanel analytics for tracking user events across the platform [packages/events/package.json:19-23]().

## Private Package Scope

All shared packages are marked as `"private": true` in their `package.json` files, indicating they are not published to public registries and are only used within the monorepo.

**Sources:** [packages/ui/package.json:4](), [packages/supabase/package.json:4](), [packages/email/package.json:4](), [packages/jobs/package.json:4]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/public/assets/setup-animation-dark.json](apps/dashboard/public/assets/setup-animation-dark.json)
- [apps/dashboard/src/actions/revalidate-action.ts](apps/dashboard/src/actions/revalidate-action.ts)
- [apps/dashboard/src/components/delete-account.tsx](apps/dashboard/src/components/delete-account.tsx)
- [apps/dashboard/src/components/delete-team.tsx](apps/dashboard/src/components/delete-team.tsx)
- [apps/dashboard/src/components/display-name.tsx](apps/dashboard/src/components/display-name.tsx)
- [apps/dashboard/src/components/image-viewer.tsx](apps/dashboard/src/components/image-viewer.tsx)
- [apps/dashboard/src/components/invoice/activity.tsx](apps/dashboard/src/components/invoice/activity.tsx)
- [apps/dashboard/src/components/loading-transactions-event.tsx](apps/dashboard/src/components/loading-transactions-event.tsx)
- [apps/dashboard/src/components/main-menu.tsx](apps/dashboard/src/components/main-menu.tsx)
- [apps/dashboard/src/components/pdf-viewer.tsx](apps/dashboard/src/components/pdf-viewer.tsx)
- [apps/dashboard/src/components/search-address-input.tsx](apps/dashboard/src/components/search-address-input.tsx)
- [apps/dashboard/src/components/search/search.tsx](apps/dashboard/src/components/search/search.tsx)
- [apps/dashboard/src/components/secondary-menu.tsx](apps/dashboard/src/components/secondary-menu.tsx)
- [apps/dashboard/src/components/select-customer.tsx](apps/dashboard/src/components/select-customer.tsx)
- [apps/dashboard/src/components/sidebar.tsx](apps/dashboard/src/components/sidebar.tsx)
- [apps/dashboard/src/components/tables/select-team/table.tsx](apps/dashboard/src/components/tables/select-team/table.tsx)
- [apps/dashboard/src/components/tables/teams/table.tsx](apps/dashboard/src/components/tables/teams/table.tsx)
- [apps/dashboard/src/components/team-dropdown.tsx](apps/dashboard/src/components/team-dropdown.tsx)
- [apps/dashboard/src/components/team-members.tsx](apps/dashboard/src/components/team-members.tsx)
- [apps/dashboard/src/components/theme-switch.tsx](apps/dashboard/src/components/theme-switch.tsx)
- [apps/dashboard/src/components/user-menu.tsx](apps/dashboard/src/components/user-menu.tsx)
- [apps/dashboard/src/hooks/use-customer-params.ts](apps/dashboard/src/hooks/use-customer-params.ts)
- [apps/website/tailwind.config.ts](apps/website/tailwind.config.ts)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/dialog.tsx](packages/ui/src/components/dialog.tsx)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)
- [packages/ui/src/components/editor/extentions/bubble-menu/index.tsx](packages/ui/src/components/editor/extentions/bubble-menu/index.tsx)
- [packages/ui/src/components/editor/extentions/bubble-menu/link-item.tsx](packages/ui/src/components/editor/extentions/bubble-menu/link-item.tsx)
- [packages/ui/src/components/editor/extentions/register.ts](packages/ui/src/components/editor/extentions/register.ts)
- [packages/ui/src/components/editor/index.tsx](packages/ui/src/components/editor/index.tsx)
- [packages/ui/src/components/editor/styles.css](packages/ui/src/components/editor/styles.css)
- [packages/ui/src/components/editor/utils.ts](packages/ui/src/components/editor/utils.ts)
- [packages/ui/src/components/icons.tsx](packages/ui/src/components/icons.tsx)
- [packages/ui/src/components/input.tsx](packages/ui/src/components/input.tsx)
- [packages/ui/src/components/select.tsx](packages/ui/src/components/select.tsx)
- [packages/ui/src/globals.css](packages/ui/src/globals.css)
- [packages/ui/tailwind.config.ts](packages/ui/tailwind.config.ts)

</details>



## Purpose and Scope

The `@midday/ui` package is a comprehensive component library containing 60+ production-ready React components built on top of Radix UI primitives and styled with Tailwind CSS. This package serves as the single source of truth for all user interface components across the Midday platform, providing consistent design language, accessibility standards, and interaction patterns to the Dashboard, Website, and Desktop applications.

This document covers the component architecture, icon system, theming capabilities, and specialized UI entities like the Sidebar and Navigation systems.

**Sources:** [packages/ui/package.json:1-149]()

---

## Architecture and Dependencies

The UI library is architected as a collection of composable primitives that wrap Radix UI's unstyled components with Tailwind CSS styling. The package follows a minimal-bundle philosophy where each component is individually exported, allowing consuming applications to import only what they need.

```mermaid
graph TB
    subgraph "Foundation Layer"
        RadixUI["Radix UI Primitives<br/>@radix-ui/*<br/>Unstyled accessible components"]
        Tailwind["Tailwind CSS<br/>tailwindcss + tailwind-merge<br/>Utility-first styling"]
        CVA["class-variance-authority<br/>Type-safe variant styling"]
        FramerMotion["framer-motion<br/>Animation primitives"]
    end
    
    subgraph "@midday/ui Package"
        Components["Core Components<br/>Button, Input, Dialog, etc.<br/>60+ components"]
        Icons["Icon System<br/>icons.tsx<br/>100+ Material Design icons"]
        Utilities["Utilities<br/>cn.ts, utils.ts"]
        Theme["Theme System<br/>globals.css<br/>CSS variables"]
    end
    
    subgraph "Consuming Applications"
        Dashboard["@midday/dashboard<br/>Main application UI"]
        Website["@midday/website<br/>Marketing site"]
        Desktop["@midday/desktop<br/>Tauri desktop app"]
    end
    
    RadixUI --> Components
    Tailwind --> Components
    CVA --> Components
    FramerMotion --> Components
    
    Icons --> Components
    Utilities --> Components
    Theme --> Components
    
    Components --> Dashboard
    Components --> Website
    Components --> Desktop
    
    Icons --> Dashboard
    Icons --> Website
```

### Core Dependencies

The library relies on several primary dependency categories:

| Category | Packages | Purpose |
|----------|----------|---------|
| **UI Primitives** | `@radix-ui/react-*` | Accessible, unstyled component primitives (Dialog, Dropdown, Popover, etc.) |
| **Styling** | `tailwindcss`, `tailwind-merge`, `class-variance-authority` | CSS utilities, class merging, and variant management |
| **Icons** | `react-icons`, `@radix-ui/react-icons` | Comprehensive icon set including Material Design and Radix icons |
| **Forms** | `react-hook-form`, `zod` | Type-safe form management and validation |

**Sources:** [packages/ui/package.json:87-142](), [packages/ui/src/components/icons.tsx:1-110]()

---

## Icon System

The icon system provides 100+ icons using Material Design icons from `react-icons/md`, Radix UI icons, and custom SVG icons for branding. It utilizes a base `SVGIcon` component to ensure consistent sizing and stroke properties.

```mermaid
graph TB
    subgraph "Icon Entity Mapping"
        direction TB
        IconBase["SVGIcon Component<br/>packages/ui/src/components/icons.tsx:124-152"]
        IconsObj["Icons Export Object<br/>packages/ui/src/components/icons.tsx:154"]
        
        LogoSmall["Icons.LogoSmall<br/>packages/ui/src/components/icons.tsx:155-162"]
        LogoLarge["Icons.Logo<br/>packages/ui/src/components/icons.tsx:163-173"]
        
        MdRef["Material Design Icons<br/>react-icons/md"]
        RadixRef["Radix Icons<br/>@radix-ui/react-icons"]
    end

    MdRef --> IconsObj
    RadixRef --> IconsObj
    LogoSmall --> IconsObj
    LogoLarge --> IconsObj
    IconBase --> LogoSmall
```

### Usage Pattern
Icons are consumed via the exported `Icons` object. For example, the `MainMenu` in the dashboard application maps routes to specific icons using this system [apps/dashboard/src/components/main-menu.tsx:9-20]().

**Sources:** [packages/ui/src/components/icons.tsx:124-173](), [apps/dashboard/src/components/main-menu.tsx:9-20]()

---

## Navigation and Layout Components

The navigation system is a hybrid of shared UI primitives and application-specific logic located in the dashboard.

### Sidebar and Main Menu
The `Sidebar` component manages the expanded/collapsed state of the navigation bar [apps/dashboard/src/components/sidebar.tsx:26-38](). It hosts the `MainMenu`, which renders the primary navigation links.

```mermaid
graph TD
    subgraph "Navigation Logic"
        Sidebar["Sidebar Component<br/>apps/dashboard/src/components/sidebar.tsx"]
        MainMenu["MainMenu Component<br/>apps/dashboard/src/components/main-menu.tsx"]
        Item["Item Component<br/>apps/dashboard/src/components/main-menu.tsx:169"]
        ChildItem["ChildItem Component<br/>apps/dashboard/src/components/main-menu.tsx:112"]
    end

    Sidebar --> MainMenu
    MainMenu --> Item
    Item --> ChildItem
```

- **MainMenu**: Defines the site structure, including `Overview`, `Transactions`, `Invoices`, and `Settings` [apps/dashboard/src/components/main-menu.tsx:22-97]().
- **Item**: Handles the rendering of top-level links and their associated icons [apps/dashboard/src/components/main-menu.tsx:177-214]().
- **SecondaryMenu**: A horizontal navigation bar used for sub-navigation within pages [apps/dashboard/src/components/secondary-menu.tsx:16-38]().

### Team and User Menus
- **TeamDropdown**: Manages team switching and onboarding. It uses `framer-motion` for spring-based animations when switching between teams [apps/dashboard/src/components/team-dropdown.tsx:113-172](). It uses `useTRPC` to call `trpc.user.switchTeam` for state updates [apps/dashboard/src/components/team-dropdown.tsx:57-64]().
- **UserMenu**: Provides access to account settings, support, and theme switching [apps/dashboard/src/components/user-menu.tsx:30-153](). It integrates with the `ThemeSwitch` component for appearance management [apps/dashboard/src/components/user-menu.tsx:140]().

**Sources:** [apps/dashboard/src/components/sidebar.tsx:26-59](), [apps/dashboard/src/components/main-menu.tsx:22-110](), [apps/dashboard/src/components/team-dropdown.tsx:113-172](), [apps/dashboard/src/components/user-menu.tsx:30-153]()

---

## Theming and Styling

The UI library implements a comprehensive theming system using CSS custom properties (variables), enabling light/dark mode switching and consistent design tokens.

### Color System
All colors in `tailwind.config.ts` map to HSL CSS custom properties defined in `globals.css` [packages/ui/src/globals.css:5-80]().

| Tailwind Token | Light Mode (HSL) | Dark Mode (HSL) | Usage |
|----------------|------------------|-----------------|-------|
| `background` | `0, 0%, 100%` | `0, 0%, 5%` | Main page background |
| `primary` | `240 5.9% 10%` | `0 0% 98%` | Primary buttons/text |
| `border` | `45, 5%, 85%` | `0, 0%, 11%` | Component borders |
| `accent` | `40, 10%, 94%` | `0, 0%, 11%` | Hover states |

### Chart Theming
The system includes specific variables for financial data visualization, such as `chart-actual-line` and `chart-forecast-line`, which adapt to the active theme [packages/ui/src/globals.css:28-41]().

**Sources:** [packages/ui/src/globals.css:5-80](), [packages/ui/tailwind.config.ts:14-48]()

---

## Key Component Implementations

### Dialog (Modal)
The `Dialog` component wraps `Radix UI` primitives with custom animations defined in `globals.css` [packages/ui/src/components/dialog.tsx:8-56]().
- **DialogOverlay**: Uses `dialog-overlay-show` and `dialog-overlay-hide` animations [packages/ui/src/components/dialog.tsx:21]().
- **DialogContent**: Implements a standard modal container with an optional close button [packages/ui/src/components/dialog.tsx:34-55]().

### Data Tables
Tables are built using `@tanstack/react-table` for headless logic and `@midday/ui/table` for styling.
- **DataTable (Teams)**: Demonstrates the integration of filtering, row models, and cell rendering. It uses `useSuspenseQuery` with `trpc.team.list` to fetch data [apps/dashboard/src/components/tables/teams/table.tsx:18-70]().

### Form Components
Midday uses a combination of `react-hook-form` and `zod` for form management.
- **DisplayName Form**: An example of a `Card` containing a `Form` with a `SubmitButton` that handles its own loading state using `updateUserMutation.isPending` [apps/dashboard/src/components/display-name.tsx:28-93]().

### Specialized UI Entities
- **LoadingTransactionsEvent**: A complex status tracker for bank synchronization that uses Lottie animations and dynamic status updates from `useInitialConnectionStatus` [apps/dashboard/src/components/loading-transactions-event.tsx:26-175]().

**Sources:** [packages/ui/src/components/dialog.tsx:8-56](), [apps/dashboard/src/components/tables/teams/table.tsx:18-70](), [apps/dashboard/src/components/display-name.tsx:28-93](), [apps/dashboard/src/components/loading-transactions-event.tsx:26-175]()

---

## Build and Configuration

- **Tailwind Config**: The central configuration for the design system, defining fonts (Hedvig Sans/Serif), keyframes for animations (shimmer, jiggle, accordion, caret-blink), and custom screen sizes [packages/ui/tailwind.config.ts:1-153]().
- **Globals CSS**: Contains base Tailwind layers and specific component overrides, such as custom scrollbar hiding, dialog animations, and date picker styling [packages/ui/src/globals.css:1-177]().

**Sources:** [packages/ui/tailwind.config.ts:1-153](), [packages/ui/src/globals.css:1-177]()

---

# Page: Documents Package

# Documents Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/trpc/routers/document-tags.ts](apps/api/src/trpc/routers/document-tags.ts)
- [packages/db/src/queries/document-tag-embedings.ts](packages/db/src/queries/document-tag-embedings.ts)
- [packages/documents/package.json](packages/documents/package.json)
- [packages/documents/src/classifier/classifier.ts](packages/documents/src/classifier/classifier.ts)
- [packages/documents/src/config/extraction-config.ts](packages/documents/src/config/extraction-config.ts)
- [packages/documents/src/embed/embed.ts](packages/documents/src/embed/embed.ts)
- [packages/documents/src/index.ts](packages/documents/src/index.ts)
- [packages/documents/src/loaders/loader.ts](packages/documents/src/loaders/loader.ts)
- [packages/documents/src/processors/base-extraction-engine.ts](packages/documents/src/processors/base-extraction-engine.ts)
- [packages/documents/src/processors/invoice/invoice-processor.ts](packages/documents/src/processors/invoice/invoice-processor.ts)
- [packages/documents/src/processors/receipt/receipt-processor.ts](packages/documents/src/processors/receipt/receipt-processor.ts)
- [packages/documents/src/schema.ts](packages/documents/src/schema.ts)
- [packages/documents/src/types.ts](packages/documents/src/types.ts)
- [packages/documents/src/utils.ts](packages/documents/src/utils.ts)
- [packages/documents/src/utils/domain-lookup.ts](packages/documents/src/utils/domain-lookup.ts)
- [packages/jobs/src/tasks/document/embed-document-tags.ts](packages/jobs/src/tasks/document/embed-document-tags.ts)
- [packages/jobs/src/tasks/document/process-document.ts](packages/jobs/src/tasks/document/process-document.ts)
- [packages/jobs/src/tasks/inbox/process-attachment.ts](packages/jobs/src/tasks/inbox/process-attachment.ts)

</details>



The `@midday/documents` package contains all document processing logic for Midday: MIME type filtering, document loading and text extraction, structured data extraction from invoices and receipts, provider integration adapters, and document classification.

For how the output of this package flows into background jobs, see the Jobs Package ([4.5]()). For the inbox feature that feeds documents into this pipeline, see Inbox and Document Processing ([2.1.4]()).

---

## Package Layout

The package exports from several top-level modules to support different parts of the document pipeline:

| Export module | Path | Purpose |
|---|---|---|
| `.` | `packages/documents/src/index.ts` | Main entry point re-exporting client and utils [packages/documents/src/index.ts:1-3]() |
| `./loader` | `packages/documents/src/loaders/loader.ts` | Multi-format document loading and OCR [packages/documents/package.json:8-8]() |
| `./classifier` | `packages/documents/src/classifier/classifier.ts` | AI-powered document and image classification [packages/documents/package.json:9-9]() |
| `./embed` | `packages/documents/src/embed/embed.ts` | Document embedding generation [packages/documents/package.json:10-10]() |
| `./utils` | `packages/documents/src/utils.ts` | General document and domain utilities [packages/documents/package.json:11-11]() |

Sources: [packages/documents/package.json:1-12](), [packages/documents/src/index.ts:1-3]()

---

## Core Types

All public types are defined in `packages/documents/src/types.ts`.

| Type | Purpose |
|---|---|
| `GetDocumentRequest` | Input to a processor: `documentUrl`, `content`, `mimetype`, `companyName` [packages/documents/src/types.ts:1-6]() |
| `GetInvoiceOrReceiptResponse` | Normalized output: `name`, `date`, `amount`, `currency`, `website`, `type`, `description`, `tax_amount`, `tax_rate`, `invoice_number`, `document_type`, `metadata` [packages/documents/src/types.ts:8-22]() |
| `Attachment` | Single email attachment with `ContentLength`, `Content`, `Name`, `ContentType`, `ContentID` [packages/documents/src/types.ts:24-30]() |
| `DocumentClassifierRequest` | Text-based classification input [packages/documents/src/types.ts:34-36]() |
| `DocumentClassifierImageRequest` | Image-based classification input (raw `ArrayBuffer`) [packages/documents/src/types.ts:38-40]() |

Sources: [packages/documents/src/types.ts:1-41]()

---

## Document Loading and OCR

The `loadDocument` function handles text extraction across various file formats. It uses Google Gemini for PDF OCR and specialized libraries for Office documents.

**Supported Formats and Loaders:**
- **PDF**: Google Gemini (`gemini-3-flash-preview`) with a 60s timeout and `retryCall` logic [packages/documents/src/loaders/loader.ts:24-83]().
- **CSV**: LangChain `CSVLoader` [packages/documents/src/loaders/loader.ts:85-92]().
- **Office (DOCX, XLSX, etc.)**: `officeparser` via `parseOfficeAsync` [packages/documents/src/loaders/loader.ts:94-107]().
- **PowerPoint**: LangChain `PPTXLoader` [packages/documents/src/loaders/loader.ts:127-134]().
- **RTF**: Custom `extractTextFromRtf` group removal and text extraction [packages/documents/src/loaders/loader.ts:119-125]().

Sources: [packages/documents/src/loaders/loader.ts:14-142]()

---

## Extraction Architecture

### Class Hierarchy

**Diagram: Extraction Class Hierarchy**

```mermaid
classDiagram
    class "BaseExtractionEngine" {
        <<abstract>>
        #config: "ExtractionConfig"
        #logger: "Logger"
        +extract(documentUrl, options) "Promise<ExtractionResult>"
        #getDocumentType()* "string"
        #calculateQualityScore(result)* "QualityScore"
        #getFieldsNeedingReExtraction(result)* "string[]"
        #mergeResults(primary, secondary)* "T"
        #validateConsistency(result)* "ConsistencyResult"
        #applyConsistencyFixes(result, fixes)* "T"
        #detectFormat(result)* "DocumentFormat"
        #calculateConfidence(result, qualityScore)* "number"
        #mergeResultsWithConfidence(primary, secondary, p, s)* "T"
    }

    class "InvoiceProcessor" {
        +getInvoice(params) "Promise<InvoiceOutput>"
        #getDocumentType() "invoice"
        #calculateQualityScore(result)
        #mergeResults(primary, secondary)
        #validateConsistency(result)
        #getWebsite(website, email, vendorName)
    }

    class "ReceiptProcessor" {
        +getReceipt(params) "Promise<ReceiptOutput>"
        #getDocumentType() "receipt"
        #calculateQualityScore(result)
        #mergeResults(primary, secondary)
        #validateConsistency(result)
        #getWebsite(website, email, storeName)
    }

    "BaseExtractionEngine" <|-- "InvoiceProcessor"
    "BaseExtractionEngine" <|-- "ReceiptProcessor"
```

Sources: [packages/documents/src/processors/invoice/invoice-processor.ts:24-29](), [packages/documents/src/processors/receipt/receipt-processor.ts:24-29](), [packages/documents/src/processors/base-extraction-engine.ts:1-100]()

### Processor Configuration

Processors are driven by an `ExtractionConfig` which defines the AI model priority, quality thresholds, and critical fields via Zod schemas.

- **Invoice Schema**: Includes `invoice_number`, `invoice_date`, `due_date`, `vendor_name`, and `tax_type` [packages/documents/src/schema.ts:16-104]().
- **Receipt Schema**: Includes `store_name`, `subtotal_amount`, and `payment_method` [packages/documents/src/schema.ts:106-170]().

Sources: [packages/documents/src/schema.ts:1-170](), [packages/documents/src/config/extraction-config.ts:1-116]()

---

## Document Classification

The `DocumentClassifier` uses vision and text models to categorize documents.

- **`classifyDocument`**: Processes text samples using `getContentSample` to generate titles and tags [packages/jobs/src/tasks/document/process-document.ts:67-73]().
- **`classifyImage`**: Specifically handles image files for visual classification [packages/jobs/src/tasks/document/process-document.ts:41-48]().

If a classification attempt returns a null title, the system performs a retry with an explicit prompt to ensure a title is generated [packages/documents/src/classifier/classifier.ts:35-43]().

Sources: [packages/documents/src/classifier/classifier.ts:1-138](), [packages/jobs/src/tasks/document/process-document.ts:13-95]()

---

## Utility Functions

### Website Extraction

The `extractWebsite` function applies a three-tier priority chain to find a vendor's domain:

1. **Explicit website**: Found in the extracted document data and cleaned via `removeProtocolFromDomain` [packages/documents/src/utils.ts:140-143]().
2. **Email address**: Extracts domain from vendor email using `getDomainFromEmail`, skipping common providers like Gmail [packages/documents/src/utils.ts:146-162]().
3. **Vendor name lookup**: Uses `lookupDomainByCompanyName` (Gemini Grounding) to find the domain online [packages/documents/src/utils.ts:165-181]().

Sources: [packages/documents/src/utils.ts:133-184](), [packages/documents/src/utils/domain-lookup.ts:1-20]()

### MIME Type Handling

| Function | Purpose |
|---|---|
| `allowedMimeTypes` | HEIC, PNG, JPEG, JPG, PDF, octet-stream [packages/documents/src/utils.ts:4-11]() |
| `isMimeTypeSupportedForProcessing` | Checks if a file can be loaded by `loadDocument` or classified as an image [packages/documents/src/utils.ts:227-239]() |
| `getDocumentTypeFromMimeType` | Maps PDF/octet-stream to "invoice", others to "receipt" [packages/documents/src/utils.ts:186-194]() |

Sources: [packages/documents/src/utils.ts:4-239]()

---

## Data Flow Diagram

**Diagram: Document Processing Data Flow**

This diagram shows how the system bridges the "Natural Language Space" (unstructured documents) to the "Code Entity Space" (normalized objects).

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space (Unstructured)"]
        A["Raw Document\n(PDF, Image, DOCX)"]
    end

    subgraph Document_Package ["@midday/documents"]
        B["loadDocument()\n(packages/documents/src/loaders/loader.ts)"]
        C["DocumentClassifier\n(packages/documents/src/classifier/classifier.ts)"]
        D["InvoiceProcessor / ReceiptProcessor\n(packages/documents/src/processors)"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (Structured)"]
        E["GetInvoiceOrReceiptResponse\n(packages/documents/src/types.ts)"]
        F["updateInboxWithProcessedData()\n(packages/db/src/queries/inbox.ts)"]
    end

    A --> B
    B --> C
    B --> D
    D --> E
    E --> F
```

Sources: [packages/documents/src/loaders/loader.ts:14-20](), [packages/documents/src/processors/invoice/invoice-processor.ts:118-123](), [packages/jobs/src/tasks/inbox/process-attachment.ts:166-179](), [packages/documents/src/types.ts:8-22]()

**Diagram: Attachment Processing Sequence**

```mermaid
sequenceDiagram
    participant Job as "process-attachment (packages/jobs/src/tasks/inbox/process-attachment.ts)"
    participant Doc as "DocumentClient (@midday/documents)"
    participant Loader as "loadDocument (packages/documents/src/loaders/loader.ts)"
    participant DB as "updateInboxWithProcessedData (@midday/db)"

    Job->>Doc: "getInvoiceOrReceipt(params)"
    Doc->>Doc: "extract(documentUrl, options)"
    Doc->>Loader: "loadDocument({ content, metadata })"
    Loader-->>Doc: "Cleaned Extracted Text"
    Doc-->>Job: "GetInvoiceOrReceiptResponse"
    Job->>DB: "updateInboxWithProcessedData(db, result)"
```

Sources: [packages/jobs/src/tasks/inbox/process-attachment.ts:144-179](), [packages/documents/src/loaders/loader.ts:14-142](), [packages/documents/src/processors/invoice/invoice-processor.ts:118-159]()

---

# Page: Email Templates and Localization

# Email Templates and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/components/notification-center/notification-item.tsx](apps/dashboard/src/components/notification-center/notification-item.tsx)
- [packages/email/components/button.tsx](packages/email/components/button.tsx)
- [packages/email/components/footer.tsx](packages/email/components/footer.tsx)
- [packages/email/components/get-started.tsx](packages/email/components/get-started.tsx)
- [packages/email/components/logo-footer.tsx](packages/email/components/logo-footer.tsx)
- [packages/email/components/logo.tsx](packages/email/components/logo.tsx)
- [packages/email/components/theme.tsx](packages/email/components/theme.tsx)
- [packages/email/emails/connection-expire.tsx](packages/email/emails/connection-expire.tsx)
- [packages/email/emails/connection-issue.tsx](packages/email/emails/connection-issue.tsx)
- [packages/email/emails/invite.tsx](packages/email/emails/invite.tsx)
- [packages/email/emails/invoice-overdue.tsx](packages/email/emails/invoice-overdue.tsx)
- [packages/email/emails/invoice-paid.tsx](packages/email/emails/invoice-paid.tsx)
- [packages/email/emails/invoice-reminder.tsx](packages/email/emails/invoice-reminder.tsx)
- [packages/email/emails/invoice.tsx](packages/email/emails/invoice.tsx)
- [packages/email/emails/transactions-exported.tsx](packages/email/emails/transactions-exported.tsx)
- [packages/email/emails/transactions.tsx](packages/email/emails/transactions.tsx)
- [packages/email/emails/welcome.tsx](packages/email/emails/welcome.tsx)
- [packages/email/locales/index.ts](packages/email/locales/index.ts)
- [packages/email/locales/translations.ts](packages/email/locales/translations.ts)
- [packages/email/tsconfig.json](packages/email/tsconfig.json)
- [packages/jobs/tsconfig.json](packages/jobs/tsconfig.json)
- [packages/notifications/src/types/transactions-exported.ts](packages/notifications/src/types/transactions-exported.ts)

</details>



This document describes the `@midday/email` package, which provides React-based email templates with internationalization support for transactional emails sent by the Midday platform.

**Purpose**: The `@midday/email` package implements email templates using React Email components with built-in theme support for light/dark modes and localization support for multiple languages. Templates are used for user onboarding, transaction notifications, team invitations, and financial alerts.

**Scope**: This document covers the email template architecture, theme system, localization implementation, individual template components, and integration with email delivery services.

---

## Architecture Overview

The email package uses **React Email** as the rendering framework, allowing email templates to be written as React components that compile to production-ready HTML with inline styles for email client compatibility.

### System Architecture and Data Flow

The following diagram bridges the natural language concepts of email delivery to the specific code entities within the `@midday/email` package.

**Email System Entity Map**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserTrigger["User Event (e.g. Transaction Sync)"]
        LocaleSelection["Language Selection"]
        ThemeContext["Light/Dark Context"]
    end

    subgraph "Code Entity Space: @midday/email"
        TransactionsEmail["TransactionsEmail Component<br/>(emails/transactions.tsx)"]
        getI18n["getI18n() Function<br/>(locales/index.ts)"]
        translations["translations Dictionary<br/>(locales/translations.ts)"]
        EmailThemeProvider["EmailThemeProvider<br/>(components/theme.tsx)"]
        Logo["Logo Component<br/>(components/logo.tsx)"]
        Footer["Footer Component<br/>(components/footer.tsx)"]
    end

    UserTrigger --> TransactionsEmail
    LocaleSelection --> getI18n
    getI18n --> translations
    ThemeContext --> EmailThemeProvider
    
    TransactionsEmail --> getI18n
    TransactionsEmail --> EmailThemeProvider
    TransactionsEmail --> Logo
    TransactionsEmail --> Footer
```

**Sources**: [packages/email/emails/transactions.tsx:1-30](), [packages/email/emails/welcome.tsx:1-17](), [packages/email/emails/invite.tsx:1-19](), [packages/email/locales/index.ts:1-29](), [packages/email/emails/invoice.tsx:1-23]()

---

## Email Template System

### React Email Framework

All email templates are React components that use `@react-email/components` primitives. These components render to HTML with inline styles, ensuring compatibility across email clients including Outlook, Gmail, and Apple Mail.

**Core React Email Components Used**:
- `Body`: Email body wrapper [packages/email/emails/transactions.tsx:4]().
- `Container`: Main content container with max-width (600px) [packages/email/emails/transactions.tsx:5]().
- `Heading`: Typography for titles [packages/email/emails/transactions.tsx:6]().
- `Text`: Typography for body text [packages/email/emails/transactions.tsx:10]().
- `Link`: Hyperlinks with inline styles [packages/email/emails/transactions.tsx:7]().
- `Section`: Content grouping [packages/email/emails/transactions.tsx:9]().
- `Preview`: Preview text visible in inbox [packages/email/emails/transactions.tsx:8]().
- `Hr`: Horizontal rules [packages/email/components/footer.tsx:4]().

**Sources**: [packages/email/emails/transactions.tsx:3-11](), [packages/email/emails/welcome.tsx:1-9](), [packages/email/emails/invoice-overdue.tsx:1-8](), [packages/email/components/footer.tsx:1-10]()

### Theme System

The theme system provides consistent styling across light and dark modes using both CSS classes and inline styles.

**Theme Logic Flow**
```mermaid
graph LR
    getEmailThemeClasses["getEmailThemeClasses()<br/>Returns Tailwind classes"]
    getEmailInlineStyles["getEmailInlineStyles(theme)<br/>Returns inline style objects"]
    
    subgraph "Theme Classes (components/theme.tsx)"
        body["body: Background color"]
        container["container: Border color"]
        text["text: Primary text color"]
        mutedText["mutedText: Secondary text"]
        border["border: Border styles"]
    end
    
    subgraph "Inline Styles (components/theme.tsx)"
        bodyStyle["body: { backgroundColor }"]
        containerStyle["container: { borderColor }"]
        textStyle["text: { color }"]
    end
    
    getEmailThemeClasses --> body
    getEmailThemeClasses --> container
    getEmailThemeClasses --> text
    getEmailThemeClasses --> border
    
    getEmailInlineStyles --> bodyStyle
    getEmailInlineStyles --> containerStyle
    getEmailInlineStyles --> textStyle
```

**Usage Pattern**:
Templates retrieve theme definitions at the start of the component.
[packages/email/emails/transactions.tsx:158-159]():
```typescript
const themeClasses = getEmailThemeClasses();
const lightStyles = getEmailInlineStyles("light");
```

Both CSS classes and inline styles are applied to elements to ensure compatibility:
[packages/email/emails/transactions.tsx:170-173]():
```typescript
<Body
  className={`my-auto mx-auto font-sans ${themeClasses.body}`}
  style={lightStyles.body}
>
```

**Dark Mode Support**: The `Logo` component uses CSS blend modes and media queries to automatically invert in dark mode contexts, with special handling for Outlook.com [packages/email/components/logo.tsx:10-34]().

**Sources**: [packages/email/emails/transactions.tsx:158-160](), [packages/email/components/theme.tsx:12-20](), [packages/email/components/logo.tsx:10-44]()

---

## Localization System

### i18n Implementation

The localization system is implemented in [packages/email/locales/index.ts:1-29]() with a translation function factory.

**Key Features**:
- **Fallback Strategy**: Unsupported locales default to English [packages/email/locales/index.ts:12]().
- **Missing Key Handling**: Returns the key itself if translation is missing [packages/email/locales/index.ts:19]().
- **Dynamic Parameters**: Supports interpolation via `TranslationParams` [packages/email/locales/index.ts:2]().

**Supported Locales**:
Current locale support: [packages/email/locales/index.ts:8]()
```typescript
const supportedLocales = ["en", "sv"];
```

**Sources**: [packages/email/locales/index.ts:1-29](), [packages/email/locales/translations.ts:1-5]()

---

## Financial Email Templates

### Transactions Email
Notifies users of new bank transactions. It displays up to 10 transactions in a table format [packages/email/emails/transactions.tsx:166]().

**Data Flow**:
1. Receives `transactions` array [packages/email/emails/transactions.tsx:34]().
2. Formats date using `date-fns` [packages/email/emails/transactions.tsx:12]().
3. Highlights income amounts by checking `transaction.category === "income"` [packages/email/emails/transactions.tsx:53]().

**Sources**: [packages/email/emails/transactions.tsx:12-307]()

### Invoice Email System
The platform handles various invoice states through specialized templates.

| Template | File | Purpose |
|----------|------|---------|
| `InvoiceEmail` | `invoice.tsx` | Standard invoice delivery with Gmail Schema support |
| `InvoicePaidEmail` | `invoice-paid.tsx` | Confirmation when an invoice is matched to a transaction |
| `InvoiceOverdueEmail` | `invoice-overdue.tsx` | Alert when an invoice passes its due date |
| `InvoiceReminderEmail` | `invoice-reminder.tsx` | Manual or automated payment reminder |

**Gmail Structured Data**:
The `InvoiceEmail` and `InvoiceReminderEmail` templates include the `InvoiceSchema` component. This embeds JSON-LD structured data into the email body to enable Google's "Actions in the Inbox" and summary cards [packages/email/emails/invoice.tsx:109-118](), [packages/email/emails/invoice-reminder.tsx:48-57]().

**Sources**: [packages/email/emails/invoice.tsx:66-211](), [packages/email/emails/invoice-paid.tsx:23-81](), [packages/email/emails/invoice-overdue.tsx:24-91](), [packages/email/emails/invoice-reminder.tsx:29-109]()

---

## Banking and Connectivity

### Connection Expiration
The `ConnectionExpireEmail` notifies users when a bank consent (PSD2/Open Banking) is about to expire [packages/email/emails/connection-expire.tsx:26-31]().

**Implementation Details**:
- Uses `formatDistance` to show time remaining (e.g., "expires in 4 days") [packages/email/emails/connection-expire.tsx:33]().
- Includes a direct "Reconnect" CTA via `Button` [packages/email/emails/connection-expire.tsx:86]().

**Sources**: [packages/email/emails/connection-expire.tsx:1-107]()

---

## Reusable Components

### Footer
The `Footer` component provides consistent legal and social links. It includes:
- Social icons (X, LinkedIn) [packages/email/components/footer.tsx:34-55]().
- Navigation (Website, Pricing, Support, Notifications) [packages/email/components/footer.tsx:63-93]().
- Company address: "Midday Labs AB · Torsgatan 59, 113 37 Stockholm, Sweden" [packages/email/components/footer.tsx:100]().

**Sources**: [packages/email/components/footer.tsx:1-109]()

### Logo
The `Logo` component implements a CSS-blended filter to handle dark mode inversion without requiring separate image assets [packages/email/components/logo.tsx:6-45]().

**Logo Rendering Logic**
```mermaid
graph TD
    subgraph "Logo Rendering (components/logo.tsx)"
        StyleTag["Style Tag<br/>.logo-blend"]
        ImgTag["Img Component<br/>logo.png"]
    end
    
    subgraph "CSS Filters"
        StandardDark["@media (prefers-color-scheme: dark)<br/>filter: invert(1)"]
        OutlookDark["[data-ogsb] .logo-blend<br/>filter: invert(1)"]
        DisabledState[".disable-dark-mode<br/>filter: none"]
    end
    
    ImgTag --> StyleTag
    StyleTag --> StandardDark
    StyleTag --> OutlookDark
    StyleTag --> DisabledState
```

**Sources**: [packages/email/components/logo.tsx:1-46]()

---

# Page: Supabase Package

# Supabase Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/dashboard/src/components/category.tsx](apps/dashboard/src/components/category.tsx)
- [apps/dashboard/src/locales/en.ts](apps/dashboard/src/locales/en.ts)
- [apps/dashboard/src/locales/sv.ts](apps/dashboard/src/locales/sv.ts)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/replicas.ts](packages/db/src/replicas.ts)
- [packages/job-client/src/queues.ts](packages/job-client/src/queues.ts)
- [packages/supabase/src/client/client.ts](packages/supabase/src/client/client.ts)
- [packages/supabase/src/client/middleware.ts](packages/supabase/src/client/middleware.ts)
- [packages/supabase/src/client/server.ts](packages/supabase/src/client/server.ts)
- [packages/supabase/src/mutations/index.ts](packages/supabase/src/mutations/index.ts)
- [packages/supabase/src/queries/cached-queries.ts](packages/supabase/src/queries/cached-queries.ts)
- [packages/supabase/src/queries/index.ts](packages/supabase/src/queries/index.ts)
- [packages/supabase/src/types/db.ts](packages/supabase/src/types/db.ts)
- [packages/supabase/src/utils/account-matching.ts](packages/supabase/src/utils/account-matching.ts)
- [packages/supabase/src/utils/storage.ts](packages/supabase/src/utils/storage.ts)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/fetch-with-retry.ts](packages/trpc/src/fetch-with-retry.ts)
- [packages/ui/src/components/button.tsx](packages/ui/src/components/button.tsx)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)

</details>



The Supabase package (`@midday/supabase`) provides a centralized abstraction layer for Supabase database, authentication, and storage operations across the Midday application. This package exports type-safe client instances, reusable query and mutation functions, and cached data access patterns that ensure consistent database interaction patterns throughout the codebase.

For information about the database schema and table structures, see [Database Architecture](#3.2). For authentication and session management, see [Authentication and Session Management](#3.1).

## Package Structure

The package is organized into distinct modules that separate concerns and provide clear interfaces for database access:

```mermaid
graph TB
    subgraph "Supabase Package Exports [@midday/supabase]"
        CLIENT_MOD["client/"]
        QUERIES_MOD["queries/"]
        MUTATIONS_MOD["mutations/"]
        TYPES_MOD["types/"]
        UTILS_MOD["utils/"]
    end
    
    subgraph "Client Module"
        SERVER_CLIENT["server.ts<br/>createClient()"]
        CLIENT_CLIENT["client.ts<br/>createBrowserClient()"]
        MIDDLEWARE_CLIENT["middleware.ts<br/>updateSession()"]
    end
    
    subgraph "Queries Module"
        QUERY_INDEX["index.ts<br/>Query functions"]
        CACHED_QUERIES["cached-queries.ts<br/>getSession()"]
    end
    
    subgraph "Mutations Module"
        MUTATION_INDEX["index.ts<br/>Mutation functions"]
    end
    
    subgraph "Types Module"
        DB_TYPES["db.ts<br/>Database type"]
        CLIENT_TYPE["types.ts<br/>Client type"]
    end
    
    subgraph "Utils Module"
        STORAGE_UTILS["storage.ts<br/>Storage operations"]
    end
    
    CLIENT_MOD --> SERVER_CLIENT
    CLIENT_MOD --> CLIENT_CLIENT
    CLIENT_MOD --> MIDDLEWARE_CLIENT
    QUERIES_MOD --> QUERY_INDEX
    QUERIES_MOD --> CACHED_QUERIES
    MUTATIONS_MOD --> MUTATION_INDEX
    TYPES_MOD --> DB_TYPES
    TYPES_MOD --> CLIENT_TYPE
    UTILS_MOD --> STORAGE_UTILS
    
    SERVER_CLIENT -.uses.-> DB_TYPES
    CLIENT_CLIENT -.uses.-> DB_TYPES
    QUERY_INDEX -.uses.-> CLIENT_TYPE
    MUTATION_INDEX -.uses.-> CLIENT_TYPE
    CACHED_QUERIES -.uses.-> SERVER_CLIENT
```

**Package Organization:**

| Module | File(s) | Key Exports |
|--------|---------|-------------|
| `client/` | `server.ts`, `client.ts`, `middleware.ts` | `createClient()` (server), `createBrowserClient()`, `updateSession()` |
| `queries/` | `index.ts`, `cached-queries.ts` | `getUserQuery()`, `getTeamByIdQuery()`, `getInboxAccountByIdQuery()`, `getSession()` |
| `mutations/` | `index.ts` | `updateBankConnection()`, `updateTeamPlan()`, `deleteBankConnection()` |
| `types/` | `db.ts`, `types.ts` | `Database`, `Client`, table Row/Insert/Update types |
| `utils/` | `storage.ts` | `upload()`, `remove()`, `download()`, `signedUrl()` |

Sources: [packages/supabase/src/queries/index.ts:1-40](), [packages/supabase/src/mutations/index.ts:1-64](), [packages/supabase/src/queries/cached-queries.ts:1-12](), [packages/supabase/src/types/db.ts:1-100](), [packages/supabase/src/utils/storage.ts:1-74]()

## Client Architecture and Initialization

The package provides distinct client creation patterns that account for different execution contexts in the Next.js ecosystem.

```mermaid
graph LR
    subgraph "Server Context"
        RSC["React Server Components"]
        API_ROUTES["API Routes"]
        SERVER_ACTION["Server Actions"]
        
        RSC --> CREATE_SERVER["createClient()<br/>packages/supabase/src/client/server.ts"]
        API_ROUTES --> CREATE_SERVER
        SERVER_ACTION --> CREATE_SERVER
    end
    
    subgraph "Client Context"
        CLIENT_COMP["Client Components"]
        BROWSER["Browser JS"]
        
        CLIENT_COMP --> CREATE_BROWSER["createBrowserClient()<br/>packages/supabase/src/client/client.ts"]
        BROWSER --> CREATE_BROWSER
    end
    
    subgraph "Supabase Instance"
        CREATE_SERVER --> SUPABASE_SERVER["SupabaseClient<br/>(Server-side)"]
        CREATE_BROWSER --> SUPABASE_BROWSER["SupabaseClient<br/>(Browser-side)"]
    end
    
    SUPABASE_SERVER -.auth.-> COOKIES["Request Cookies"]
    SUPABASE_BROWSER -.auth.-> LOCALSTORAGE["LocalStorage"]
```

### Server-Side Client (`createClient`)
The server-side client is used in React Server Components and API routes. It manages authentication state through server-side cookies [packages/supabase/src/client/server.ts:31-46](). It supports both standard publishable keys and secret admin keys via the `admin` option [packages/supabase/src/client/server.ts:14-24](). In `apps/dashboard/src/trpc/server.tsx`, the `getTRPCClient` function uses this client indirectly to build headers for internal API communication [apps/dashboard/src/trpc/server.tsx:131-153]().

### Browser-Side Client (`createBrowserClient`)
Used in Client Components and browser-side JavaScript. It manages authentication through `localStorage` and handles automatic session synchronization across tabs.

Sources: [packages/supabase/src/queries/cached-queries.ts:7-11](), [packages/supabase/src/client/server.ts:1-58](), [packages/supabase/src/client/client.ts:1-10]()

## Type System and Database Schema

The `Database` type provides comprehensive TypeScript definitions for all database tables, enums, and relationships. This type is used to instantiate the Supabase client with the correct schema knowledge [packages/supabase/src/types/db.ts:9-14]().

**Core Table Types:**

| Table | Row Type Example | Relationship Example |
|-------|------------------|----------------------|
| `accounting_sync_records` | `created_at`, `status`, `sync_type` [packages/supabase/src/types/db.ts:18-33]() | `teams`, `transactions` [packages/supabase/src/types/db.ts:70-85]() |
| `activities` | `team_id`, `user_id`, `metadata` [packages/supabase/src/types/db.ts:88-100]() | `teams`, `users` [packages/supabase/src/types/db.ts:127-142]() |
| `api_keys` | `key_encrypted`, `scopes`, `is_active` [packages/supabase/src/types/db.ts:145-156]() | `teams`, `users` [packages/supabase/src/types/db.ts:181-196]() |

**Enum Definitions:**
The schema includes various enums for status and provider tracking, such as `accounting_provider`, `accounting_sync_status`, and `activity_source` [packages/supabase/src/types/db.ts:23-28]().

Sources: [packages/supabase/src/types/db.ts:1-215]()

## Query and Mutation Functions

Query and mutation functions provide reusable, type-safe data access patterns. All functions follow a consistent signature pattern accepting a `Client` instance [packages/supabase/src/queries/index.ts:3]().

### Query Functions
Encapsulate common database read operations:
- **`getUserQuery`**: Retrieves a user record including their team details using a single query and throws on error [packages/supabase/src/queries/index.ts:3-15]().
- **`getTeamByIdQuery`**: Fetches a single team record by ID [packages/supabase/src/queries/index.ts:17-19]().
- **`getInboxAccountByIdQuery`**: Selects specific fields (`email`, `provider`, `tokens`) for an inbox account [packages/supabase/src/queries/index.ts:21-29]().
- **`getExistingInboxAttachmentsQuery`**: Checks for existing inbox items based on a reference ID array using the `.in()` filter [packages/supabase/src/queries/index.ts:31-39]().

### Mutation Functions
Encapsulate write operations (INSERT, UPDATE, DELETE):
- **`updateBankConnection`**: Updates the `expires_at` (calculated using `addDays`) and `reference_id` for a bank connection, typically used for GoCardless updates [packages/supabase/src/mutations/index.ts:11-26]().
- **`updateTeamPlan`**: Updates subscription fields like `plan`, `canceled_at`, and `subscription_status` for a team and returns associated user IDs via the `users_on_team` relationship [packages/supabase/src/mutations/index.ts:36-48]().
- **`deleteBankConnection`**: Removes a connection and returns the `reference_id`, `provider`, and `access_token` for cleanup logic [packages/supabase/src/mutations/index.ts:54-64]().

Sources: [packages/supabase/src/queries/index.ts:1-40](), [packages/supabase/src/mutations/index.ts:1-64]()

## Request-Scoped Caching

Midday utilizes React's `cache` function in `packages/supabase/src/queries/cached-queries.ts` to provide request-scoped caching for the authentication session.

```mermaid
graph TB
    subgraph "Request Lifecycle"
        REQ["Incoming Request"]
        RSC1["Server Component A"]
        RSC2["Server Component B"]
    end
    
    subgraph "Cached Logic [packages/supabase/src/queries/cached-queries.ts]"
        GET_SESS["getSession()"]
        REACT_CACHE["React.cache()"]
    end
    
    subgraph "Supabase Auth"
        AUTH_SESS["supabase.auth.getSession()"]
    end
    
    REQ --> RSC1
    REQ --> RSC2
    RSC1 --> GET_SESS
    RSC2 --> GET_SESS
    GET_SESS --> REACT_CACHE
    REACT_CACHE -- "First Call" --> AUTH_SESS
    REACT_CACHE -- "Subsequent Calls" --> CACHED_VAL["Cached Session Result"]
```

The `getSession` function [packages/supabase/src/queries/cached-queries.ts:7-11]() ensures that multiple components within the same page request can access the user's session without making redundant network calls to the Supabase Auth service.

Sources: [packages/supabase/src/queries/cached-queries.ts:1-12]()

## Storage Utilities

The package includes utilities for interacting with Supabase Storage buckets, providing a higher-level API for file management.

| Function | Description | Implementation Detail |
|----------|-------------|-----------------------|
| `upload` | Uploads a file to a specific bucket and path | Sets `upsert: true` and `cacheControl: "3600"` [packages/supabase/src/utils/storage.ts:15-31](). |
| `remove` | Deletes a file or folder | Decodes URI component of the path before removal [packages/supabase/src/utils/storage.ts:38-45](). |
| `download` | Downloads file content | Directly calls `storage.from(bucket).download(path)` [packages/supabase/src/utils/storage.ts:52-57](). |
| `signedUrl` | Generates a temporary access URL | Supports download options and custom expiry [packages/supabase/src/utils/storage.ts:68-73](). |

Sources: [packages/supabase/src/utils/storage.ts:1-74]()

---

# Page: Jobs Package

# Jobs Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/trpc/routers/inbox.ts](apps/api/src/trpc/routers/inbox.ts)
- [apps/dashboard/src/app/api/webhook/registered/route.ts](apps/dashboard/src/app/api/webhook/registered/route.ts)
- [apps/dashboard/src/components/inbox/connect-gmail.tsx](apps/dashboard/src/components/inbox/connect-gmail.tsx)
- [apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx](apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx)
- [apps/dashboard/src/components/inbox/inbox-get-started.tsx](apps/dashboard/src/components/inbox/inbox-get-started.tsx)
- [apps/dashboard/src/components/inbox/inbox-source-icon.tsx](apps/dashboard/src/components/inbox/inbox-source-icon.tsx)
- [apps/worker/src/processors/inbox/index.ts](apps/worker/src/processors/inbox/index.ts)
- [apps/worker/src/utils/provider-notifications.ts](apps/worker/src/utils/provider-notifications.ts)
- [packages/db/src/queries/index.ts](packages/db/src/queries/index.ts)
- [packages/db/src/queries/transaction-enrichment.ts](packages/db/src/queries/transaction-enrichment.ts)
- [packages/email/emails/trial-activation.tsx](packages/email/emails/trial-activation.tsx)
- [packages/email/emails/trial-expiring.tsx](packages/email/emails/trial-expiring.tsx)
- [packages/inbox/package.json](packages/inbox/package.json)
- [packages/inbox/src/connector.ts](packages/inbox/src/connector.ts)
- [packages/inbox/src/index.ts](packages/inbox/src/index.ts)
- [packages/inbox/src/providers/gmail.ts](packages/inbox/src/providers/gmail.ts)
- [packages/inbox/src/providers/outlook.ts](packages/inbox/src/providers/outlook.ts)
- [packages/inbox/src/utils.ts](packages/inbox/src/utils.ts)
- [packages/jobs/src/schema.ts](packages/jobs/src/schema.ts)
- [packages/jobs/src/tasks/inbox/provider/sync-account.ts](packages/jobs/src/tasks/inbox/provider/sync-account.ts)
- [packages/jobs/src/tasks/team/onboarding.ts](packages/jobs/src/tasks/team/onboarding.ts)
- [packages/jobs/src/tasks/transactions/enrich-transaction.ts](packages/jobs/src/tasks/transactions/enrich-transaction.ts)
- [packages/jobs/src/utils/enrichment-helpers.ts](packages/jobs/src/utils/enrichment-helpers.ts)
- [packages/jobs/src/utils/enrichment-schema.ts](packages/jobs/src/utils/enrichment-schema.ts)

</details>



## Purpose and Scope

The `@midday/jobs` package provides asynchronous background job processing infrastructure for the Midday platform using [Trigger.dev](https://trigger.dev) as the orchestration engine. This package handles long-running operations that would timeout in synchronous HTTP request contexts.

**Core Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| Task definitions | Executable job implementations | `src/tasks/` subdirectories |
| Schema definitions | TypeScript payload interfaces | [packages/jobs/src/schema.ts:1-14]() |
| Enrichment Utilities | AI-powered transaction metadata logic | [packages/jobs/src/utils/enrichment-helpers.ts:1-132]() |
| Inbox Sync Logic | Multi-provider email attachment syncing | [packages/jobs/src/tasks/inbox/provider/sync-account.ts:25-221]() |

**Primary Job Domains:**

- **Transaction Enrichment** — AI-powered merchant legal name identification and categorization using Google Gemini [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26-37]().
- **Inbox Document Processing** — Multi-provider syncing from Gmail/Outlook to identify receipts and invoices [packages/jobs/src/tasks/inbox/provider/sync-account.ts:25-45]().
- **Onboarding Workflows** — Triggered emails for new users and bank connection nudges [packages/jobs/src/tasks/team/onboarding.ts:10-14]().
- **Scheduled Syncs** — Periodic synchronization of bank and accounting data.

**Sources:** [packages/jobs/package.json:1-39](), [packages/jobs/src/schema.ts:1-14](), [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26-37]()

---

## Package Architecture

The `@midday/jobs` package orchestrates long-running operations by integrating external services (banking APIs, AI providers, email services) with the Midday database through Trigger.dev task execution.

### Directory Structure

```
packages/jobs/
├── src/
│   ├── schema.ts                    # TypeScript payload interfaces
│   ├── utils/
│   │   ├── enrichment-helpers.ts    # LLM prompt and update preparation
│   │   ├── enrichment-schema.ts     # Zod schemas for AI responses
│   │   └── process-batch.ts         # Utility for batching task execution
│   └── tasks/
│       ├── transactions/
│       │   ├── sync.ts              # Scheduled transaction sync
│       │   └── enrich-transaction.ts # AI-powered metadata enrichment
│       ├── inbox/
│       │   ├── provider/
│       │   │   └── sync-account.ts  # Main inbox sync task
│       │   └── process-attachment.ts # Attachment handling logic
│       └── team/
│           └── onboarding.ts        # New user onboarding workflow
└── package.json
```

### System Integration Architecture

**Trigger.dev Job Orchestration Flow:**

```mermaid
graph TB
    subgraph "Job Trigger Sources"
        WebhookRegistered["apps/dashboard/src/app/api/webhook/registered/route.ts"]
        TRPCProcedures["apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx"]
        CronSchedule["Trigger.dev cron schedules"]
    end

    subgraph "packages/jobs Package"
        Schema["packages/jobs/src/schema.ts<br/>onboardTeamSchema<br/>syncInboxAccount schema"]
        TriggerSDK["@trigger.dev/sdk<br/>tasks.trigger()"]
        
        subgraph "Task Implementations"
            onboardTeam["src/tasks/team/onboarding.ts"]
            enrichTransactions["src/tasks/transactions/enrich-transaction.ts"]
            syncInboxAccount["src/tasks/inbox/provider/sync-account.ts"]
        end
        
        EnrichUtils["src/utils/enrichment-helpers.ts<br/>generateEnrichmentPrompt"]
    end

    subgraph "External Service Integrations"
        GoogleAI["@ai-sdk/google<br/>gemini-2.5-flash-lite"]
        InboxConnector["@midday/inbox/connector<br/>Gmail/Outlook Providers"]
        ResendAPI["@midday/jobs/utils/resend.ts<br/>Welcome/Trial Emails"]
    end

    subgraph "Data Persistence"
        SupabaseDB[("Supabase PostgreSQL<br/>transactions table<br/>users table")]
        SupabaseStorage[("Supabase Storage<br/>'vault' bucket")]
    end

    WebhookRegistered -->|"tasks.trigger('onboard-team')"| TriggerSDK
    TRPCProcedures -->|"tasks.trigger('sync-inbox-account')"| TriggerSDK
    CronSchedule -->|"Scheduled Sync"| TriggerSDK

    TriggerSDK --> onboardTeam
    TriggerSDK --> enrichTransactions
    TriggerSDK --> syncInboxAccount

    syncInboxAccount --> InboxConnector
    syncInboxAccount --> SupabaseDB
    syncInboxAccount --> SupabaseStorage
    
    enrichTransactions --> GoogleAI
    enrichTransactions --> EnrichUtils
    EnrichUtils --> SupabaseDB
    
    onboardTeam --> ResendAPI
    onboardTeam --> SupabaseDB
```

**Key Integration Points:**

| Integration | Purpose | Code Reference |
|-------------|---------|----------------|
| `tasks.trigger()` | Enqueue job execution from Next.js API routes | [apps/dashboard/src/app/api/webhook/registered/route.ts:47-55]() |
| `enrichTransactions` | AI merchant/category enrichment | [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26]() |
| `syncInboxAccount` | Orchestrates email syncing | [packages/jobs/src/tasks/inbox/provider/sync-account.ts:25]() |
| `onboardTeam` | Multi-day onboarding workflow | [packages/jobs/src/tasks/team/onboarding.ts:10]() |

**Sources:** [packages/jobs/src/tasks/transactions/enrich-transaction.ts:26-37](), [apps/dashboard/src/app/api/webhook/registered/route.ts:47-55](), [packages/jobs/src/tasks/team/onboarding.ts:10-14]()

---

## Transaction Enrichment System

The `enrich-transactions` task uses Google Gemini to identify formal legal business names and assign financial categories to raw transaction data.

### LLM Prompt and Logic Space

The system transforms raw bank descriptions into structured financial entities using a hierarchical priority:
1. **Current Merchant:** Existing provider name.
2. **Counterparty:** Bank-parsed name.
3. **Raw:** Transaction description string.

**Code Entity Association:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Description["'AMZN MKTP'"]
        Amount["-45.00"]
    end

    subgraph "Code Entity Space"
        prepareTransactionData["enrichment-helpers.ts: prepareTransactionData"]
        generateEnrichmentPrompt["enrichment-helpers.ts: generateEnrichmentPrompt"]
        enrichmentSchema["enrichment-schema.ts: enrichmentSchema"]
        updateTransactionEnrichments["transaction-enrichment.ts: updateTransactionEnrichments"]
    end

    Description --> prepareTransactionData
    prepareTransactionData --> generateEnrichmentPrompt
    generateEnrichmentPrompt --> enrichmentSchema
    enrichmentSchema -->|"Result: Amazon.com Inc"| updateTransactionEnrichments
```

### Confidence Thresholds
To ensure data quality, the system uses `CONFIDENCE_THRESHOLDS` defined in [packages/jobs/src/utils/enrichment-schema.ts:104-108]():
- **Category:** Minimum 0.7 confidence required to apply.
- **Merchant:** Minimum 0.6 confidence required to apply.
- **High Confidence:** 0.9 threshold for automatic acceptance.

**Sources:** [packages/jobs/src/utils/enrichment-helpers.ts:43-79](), [packages/jobs/src/utils/enrichment-schema.ts:104-123](), [packages/jobs/src/tasks/transactions/enrich-transaction.ts:69-75]()

---

## Inbox Synchronization System

The `sync-inbox-account` task is a critical background process that retrieves attachments from connected email providers and ingests them into the Midday "Vault".

### Implementation Details
- **Retry Policy:** 3 attempts with exponential backoff [packages/jobs/src/tasks/inbox/provider/sync-account.ts:32-38]().
- **Concurrency:** Limited to 10 concurrent executions [packages/jobs/src/tasks/inbox/provider/sync-account.ts:40]().
- **Filtering Logic:**
    1. **Deduplication:** Checks `reference_id` against `getExistingInboxAttachmentsQuery` [packages/jobs/src/tasks/inbox/provider/sync-account.ts:93-119]().
    2. **Size Constraint:** Skips files > 10MB [packages/jobs/src/tasks/inbox/provider/sync-account.ts:22, 130-139]().
    3. **Blocklist:** Filters based on `blockedDomains` and `blockedEmails` [packages/jobs/src/tasks/inbox/provider/sync-account.ts:142-171]().

**Sources:** [packages/jobs/src/tasks/inbox/provider/sync-account.ts:25-44](), [packages/jobs/src/tasks/inbox/provider/sync-account.ts:112-174]()

---

## Onboarding Workflows

The `onboard-team` task implements a multi-day workflow to increase user activation.

### Workflow Sequence
1. **Immediate:** Creates contact in Resend and sends `WelcomeEmail` [packages/jobs/src/tasks/team/onboarding.ts:33-50]().
2. **Wait (3 Days):** Uses `wait.for({ days: 3 })` to pause execution [packages/jobs/src/tasks/team/onboarding.ts:58]().
3. **Activation Nudge:** Checks if the team has connected a bank account. If not, sends `TrialActivationEmail` [packages/jobs/src/tasks/team/onboarding.ts:60-76]().

**Sources:** [packages/jobs/src/tasks/team/onboarding.ts:33-78]()

---

## Reliability and Error Handling

### Batch Processing
The `processBatch` utility is used across tasks (Inbox Sync, Transaction Enrichment) to throttle requests to external APIs and databases, ensuring the system stays within rate limits [packages/jobs/src/tasks/inbox/provider/sync-account.ts:194-197](), [packages/jobs/src/tasks/transactions/enrich-transaction.ts:57-60]().

### Authentication Failures
For inbox syncing, the system distinguishes between transient errors and permanent authentication failures (e.g., `invalid_grant`, `aadsts700082`) using `isAuthenticationError` [packages/inbox/src/utils.ts:67-131](). Permanent failures trigger a "Disconnected" state in the UI, prompting the user to reconnect [apps/dashboard/src/components/inbox/inbox-connected-accounts.tsx:153-191]().

**Sources:** [packages/inbox/src/utils.ts:67-131](), [packages/jobs/src/tasks/inbox/provider/sync-account.ts:194-197]()

---

# Page: Invoice Package

# Invoice Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(public)/i/[token]/opengraph-image.tsx](apps/dashboard/src/app/[locale]/(public)/i/[token]/opengraph-image.tsx)
- [apps/dashboard/src/app/[locale]/(public)/i/[token]/page.tsx](apps/dashboard/src/app/[locale]/(public)/i/[token]/page.tsx)
- [apps/dashboard/src/components/invoice-status.tsx](apps/dashboard/src/components/invoice-status.tsx)
- [apps/dashboard/src/components/invoice-toolbar.tsx](apps/dashboard/src/components/invoice-toolbar.tsx)
- [apps/dashboard/src/components/invoice/form-context.tsx](apps/dashboard/src/components/invoice/form-context.tsx)
- [apps/dashboard/src/components/invoice/form.tsx](apps/dashboard/src/components/invoice/form.tsx)
- [apps/dashboard/src/components/invoice/line-items.tsx](apps/dashboard/src/components/invoice/line-items.tsx)
- [apps/dashboard/src/components/invoice/meta.tsx](apps/dashboard/src/components/invoice/meta.tsx)
- [apps/dashboard/src/components/invoice/settings-menu.tsx](apps/dashboard/src/components/invoice/settings-menu.tsx)
- [apps/dashboard/src/components/invoice/submit-button.tsx](apps/dashboard/src/components/invoice/submit-button.tsx)
- [apps/dashboard/src/components/invoice/summary.tsx](apps/dashboard/src/components/invoice/summary.tsx)
- [packages/invoice/package.json](packages/invoice/package.json)
- [packages/invoice/src/index.tsx](packages/invoice/src/index.tsx)
- [packages/invoice/src/templates/html/components/description.tsx](packages/invoice/src/templates/html/components/description.tsx)
- [packages/invoice/src/templates/html/components/line-items.tsx](packages/invoice/src/templates/html/components/line-items.tsx)
- [packages/invoice/src/templates/html/components/meta.tsx](packages/invoice/src/templates/html/components/meta.tsx)
- [packages/invoice/src/templates/html/components/summary.tsx](packages/invoice/src/templates/html/components/summary.tsx)
- [packages/invoice/src/templates/html/format.tsx](packages/invoice/src/templates/html/format.tsx)
- [packages/invoice/src/templates/html/index.tsx](packages/invoice/src/templates/html/index.tsx)
- [packages/invoice/src/templates/og/components/avatar.tsx](packages/invoice/src/templates/og/components/avatar.tsx)
- [packages/invoice/src/templates/og/components/editor-content.tsx](packages/invoice/src/templates/og/components/editor-content.tsx)
- [packages/invoice/src/templates/og/components/header.tsx](packages/invoice/src/templates/og/components/header.tsx)
- [packages/invoice/src/templates/og/components/logo.tsx](packages/invoice/src/templates/og/components/logo.tsx)
- [packages/invoice/src/templates/og/components/meta.tsx](packages/invoice/src/templates/og/components/meta.tsx)
- [packages/invoice/src/templates/og/components/status.tsx](packages/invoice/src/templates/og/components/status.tsx)
- [packages/invoice/src/templates/og/format.tsx](packages/invoice/src/templates/og/format.tsx)
- [packages/invoice/src/templates/og/index.tsx](packages/invoice/src/templates/og/index.tsx)
- [packages/invoice/src/templates/pdf/components/description.tsx](packages/invoice/src/templates/pdf/components/description.tsx)
- [packages/invoice/src/templates/pdf/components/editor-content.tsx](packages/invoice/src/templates/pdf/components/editor-content.tsx)
- [packages/invoice/src/templates/pdf/components/line-items.tsx](packages/invoice/src/templates/pdf/components/line-items.tsx)
- [packages/invoice/src/templates/pdf/components/meta.tsx](packages/invoice/src/templates/pdf/components/meta.tsx)
- [packages/invoice/src/templates/pdf/components/summary.tsx](packages/invoice/src/templates/pdf/components/summary.tsx)
- [packages/invoice/src/templates/pdf/format.tsx](packages/invoice/src/templates/pdf/format.tsx)
- [packages/invoice/src/templates/pdf/index.tsx](packages/invoice/src/templates/pdf/index.tsx)
- [packages/invoice/src/utils/calculate.test.ts](packages/invoice/src/utils/calculate.test.ts)
- [packages/invoice/src/utils/calculate.ts](packages/invoice/src/utils/calculate.ts)
- [packages/invoice/src/utils/content.ts](packages/invoice/src/utils/content.ts)

</details>



## Purpose and Scope

The `@midday/invoice` package provides invoice and receipt generation capabilities for the Midday platform, including PDF rendering, HTML preview templates, OpenGraph image generation, and financial calculation utilities. This package is a shared workspace package used by the Dashboard application for invoice creation, public viewing, and management.

For information about the invoice management UI in the Dashboard, see [Invoice Management](). For email template rendering and delivery, see [Email Templates and Localization]().

**Sources:** [packages/invoice/src/templates/pdf/index.tsx:1-241](), [packages/invoice/src/templates/html/index.tsx:1-146](), [packages/invoice/src/utils/calculate.ts:1-80](), [packages/invoice/package.json:1-40]()

---

## Package Structure

The Invoice package is organized into template rendering (PDF, HTML, and OpenGraph), calculation utilities, and type definitions. It leverages `@react-pdf/renderer` for document generation and `Intl.NumberFormat` for localized currency display.

```mermaid
graph TB
    subgraph "@midday/invoice Package"
        Templates["Templates<br/>/src/templates/"]
        Utils["Utilities<br/>/src/utils/"]
        Types["Type Definitions<br/>/src/types.ts"]
        Defaults["Default Settings<br/>/src/defaults.ts"]
    end
    
    subgraph "Templates"
        PDFTemplate["pdf/index.tsx<br/>PdfTemplate()"]
        HTMLTemplate["html/index.tsx<br/>HtmlTemplate()"]
        OGTemplate["og/index.tsx<br/>OgTemplate()"]
        PDFComponents["pdf/components/<br/>LineItems, Summary, Description"]
        HTMLComponents["html/components/<br/>LineItems, Summary, Description"]
    end
    
    subgraph "Utils"
        Calculate["calculate.ts<br/>calculateTotal()<br/>calculateLineItemTotal()"]
        PDFFormat["pdf-format.ts<br/>formatCurrencyForPDF()"]
        Content["content.ts<br/>isValidJSON()"]
        Recurring["recurring.ts<br/>Recurring logic"]
    end
    
    Templates --> PDFTemplate
    Templates --> HTMLTemplate
    Templates --> OGTemplate
    
    PDFTemplate --> PDFComponents
    HTMLTemplate --> HTMLComponents
    
    PDFComponents --> Calculate
    HTMLComponents --> Calculate
    
    PDFComponents --> PDFFormat
    PDFComponents --> Content
```

**Package Exports:**
- **Templates:** `PdfTemplate` (async function), `HtmlTemplate` (React component), `OgTemplate` (for dynamic social images).
- **Calculations:** `calculateTotal`, `calculateLineItemTotal`.
- **Formatting:** `formatEditorContent` (PDF specific), `formatToHtml`.
- **Types:** `Invoice`, `Template`, `LineItem`, `EditorDoc`.

**Sources:** [packages/invoice/package.json:12-27](), [packages/invoice/src/templates/pdf/index.tsx:60-82](), [packages/invoice/src/templates/html/index.tsx:17-37](), [packages/invoice/src/utils/calculate.ts:1-80](), [packages/invoice/src/index.tsx:1-12]()

---

## Calculation Engine

The calculation engine in `packages/invoice/src/utils/calculate.ts` handles the core logic for financial totals, supporting sub-totals, discounts, VAT, and multiple tax modes.

### Calculation Flow

```mermaid
graph LR
    LineItems["Line Items<br/>price × quantity"]
    
    subgraph "calculateTotal()"
        Subtotal["Subtotal<br/>Sum of line items"]
        TaxMode{"Tax Mode?"}
        InvoiceTax["Invoice-level Tax<br/>subtotal × taxRate"]
        LineItemTax["Sum Line Item Tax<br/>Σ(item × item.taxRate)"]
        VAT["VAT Calculation<br/>subtotal × vatRate"]
        Discount["Apply Discount<br/>-discount"]
        Total["Total<br/>subtotal + tax + vat - discount"]
    end
    
    LineItems --> Subtotal
    Subtotal --> TaxMode
    TaxMode -->|"includeTax=true<br/>includeLineItemTax=false"| InvoiceTax
    TaxMode -->|"includeLineItemTax=true"| LineItemTax
    InvoiceTax --> VAT
    LineItemTax --> VAT
    Subtotal --> VAT
    VAT --> Discount
    Discount --> Total
```

### Tax Calculation Modes

The package supports three tax calculation modes:

1.  **No Tax:** (`includeTax=false`, `includeLineItemTax=false`)
2.  **Invoice-Level Tax:** (`includeTax=true`, `includeLineItemTax=false`). Tax is calculated as `(subTotal * taxRate) / 100` [packages/invoice/src/utils/calculate.ts:52-52]().
3.  **Line Item Tax:** (`includeLineItemTax=true`). Tax is calculated per line item: `(itemTotal * itemTaxRate) / 100` and then summed [packages/invoice/src/utils/calculate.ts:44-49]().

**Sources:** [packages/invoice/src/utils/calculate.ts:1-64](), [packages/invoice/src/utils/calculate.test.ts:1-254]()

---

## PDF Rendering Pipeline

The PDF generation utilizes `@react-pdf/renderer` and is primarily handled in `PdfTemplate`. It includes specific logic for handling rich text content (EditorDoc) and generating QR codes for payments.

### Rich Text to PDF Conversion
The `formatEditorContent` function transforms TipTap-style JSON content into `@react-pdf/renderer` primitives (`View`, `Text`, `Link`). It maps marks like `bold`, `italic`, `link`, and `strike` to PDF styles [packages/invoice/src/templates/pdf/format.tsx:15-122]().

### PDF Component Hierarchy
The PDF is structured using specialized components that ensure consistent layout:
- **`LineItems`**: Renders a row-based table. If `includeLineItemTax` is true, it adds a tax column [packages/invoice/src/templates/pdf/components/line-items.tsx:21-123]().
- **`Summary`**: Calculates and displays the final financial breakdown [packages/invoice/src/templates/pdf/components/summary.tsx:27-182]().
- **`Description`**: Determines if content is raw text or JSON for rich rendering [packages/invoice/src/templates/pdf/components/description.tsx:5-23]().
- **`QRCode`**: Optionally renders a QR code pointing to the public invoice URL [packages/invoice/src/templates/pdf/index.tsx:94-99]().

**Sources:** [packages/invoice/src/templates/pdf/index.tsx:1-241](), [packages/invoice/src/templates/pdf/format.tsx:15-122](), [packages/invoice/src/templates/pdf/components/line-items.tsx:21-123]()

---

## HTML Template and Public View

The `HtmlTemplate` component provides a high-fidelity preview of the invoice. It is used in both the internal dashboard and the public invoice viewing page.

### Public View Data Flow (`/i/[token]`)

The public invoice page (`apps/dashboard/src/app/[locale]/(public)/i/[token]/page.tsx`) handles security, metadata, and view tracking.

```mermaid
graph TD
    Request["GET /i/:token"]
    
    subgraph "Page Server Component"
        GetInvoice["trpc.invoice.getInvoiceByToken"]
        CheckViewer["decrypt(viewer) email check"]
        UpdateViewed["updateInvoiceViewedAt()"]
    end
    
    subgraph "Rendering Pipeline"
        Wrapper["InvoiceViewWrapper"]
        Toolbar["InvoiceToolbar"]
        Template["HtmlTemplate"]
    end
    
    Request --> GetInvoice
    GetInvoice --> CheckViewer
    CheckViewer -->|"Match"| UpdateViewed
    GetInvoice --> Wrapper
    Wrapper --> Toolbar
    Wrapper --> Template
```

### Invoice Toolbar and Downloads
The `InvoiceToolbar` component provides actions for the viewer:
- **Copy Link**: Copies the current URL [apps/dashboard/src/components/invoice-toolbar.tsx:73-76]().
- **Download**: If the invoice is paid, it uses `JSZip` to bundle the invoice and the receipt PDF into a single zip file [apps/dashboard/src/components/invoice-toolbar.tsx:83-116]().
- **Payment**: Triggers the `PaymentModal` if payment is enabled and the invoice is unpaid [apps/dashboard/src/components/invoice-toolbar.tsx:145-151]().

**Sources:** [apps/dashboard/src/app/[locale]/(public)/i/[token]/page.tsx:80-166](), [apps/dashboard/src/components/invoice-toolbar.tsx:37-156](), [packages/invoice/src/templates/html/components/line-items.tsx:20-101]()

---

## Status Management

Invoice statuses are rendered via the `InvoiceStatus` component, which supports both a standard UI badge and a `textOnly` mode for environments like PDF rendering where background colors might not be desired [apps/dashboard/src/components/invoice-status.tsx:36-53]().

| Status | Color (Light/Dark) | Behavior |
| :--- | :--- | :--- |
| `draft` / `canceled` | `#878787` | Grayed out |
| `paid` | `#00C969` | Success green |
| `overdue` | `#FFD02B` | Warning yellow |
| `scheduled` | `#1F6FEB` | Informational blue |
| `refunded` | `#F97316` | Orange |

**Sources:** [apps/dashboard/src/components/invoice-status.tsx:56-79]()

---

## OpenGraph Image Generation

The package includes an `OgTemplate` used for generating dynamic social preview images. This is integrated into the Next.js `opengraph-image.tsx` route for public invoices. It uses a specialized `Meta` component to display the invoice number, issue date, and due date in a format optimized for social sharing [packages/invoice/src/templates/og/components/meta.tsx:13-60]().

**Sources:** [packages/invoice/src/templates/og/index.tsx:1-68](), [packages/invoice/src/templates/og/components/meta.tsx:1-60](), [apps/dashboard/src/app/[locale]/(public)/i/[token]/opengraph-image.tsx:1-30]()

---

# Page: Additional Packages

# Additional Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/schemas/billing.ts](apps/api/src/schemas/billing.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/account/date-and-locale/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/account/date-and-locale/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/account/layout.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/account/layout.tsx)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/layout.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/settings/layout.tsx)
- [apps/dashboard/src/components/cancellation-dialog.tsx](apps/dashboard/src/components/cancellation-dialog.tsx)
- [apps/dashboard/src/components/change-timezone.tsx](apps/dashboard/src/components/change-timezone.tsx)
- [apps/dashboard/src/components/date-format-settings.tsx](apps/dashboard/src/components/date-format-settings.tsx)
- [apps/dashboard/src/components/locale-settings.tsx](apps/dashboard/src/components/locale-settings.tsx)
- [apps/dashboard/src/components/modals/connect-transactions-modal.tsx](apps/dashboard/src/components/modals/connect-transactions-modal.tsx)
- [apps/dashboard/src/components/modals/import-modal/context.tsx](apps/dashboard/src/components/modals/import-modal/context.tsx)
- [apps/dashboard/src/components/modals/import-modal/field-mapping.tsx](apps/dashboard/src/components/modals/import-modal/field-mapping.tsx)
- [apps/dashboard/src/components/modals/import-modal/index.tsx](apps/dashboard/src/components/modals/import-modal/index.tsx)
- [apps/dashboard/src/components/modals/import-modal/select-file.tsx](apps/dashboard/src/components/modals/import-modal/select-file.tsx)
- [apps/dashboard/src/components/modals/select-bank-accounts.tsx](apps/dashboard/src/components/modals/select-bank-accounts.tsx)
- [apps/dashboard/src/components/plans.tsx](apps/dashboard/src/components/plans.tsx)
- [apps/dashboard/src/components/select-account.tsx](apps/dashboard/src/components/select-account.tsx)
- [apps/dashboard/src/components/time-format-settings.tsx](apps/dashboard/src/components/time-format-settings.tsx)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src-tauri/Cargo.lock](apps/desktop/src-tauri/Cargo.lock)
- [apps/website/src/app/page.tsx](apps/website/src/app/page.tsx)
- [apps/website/src/components/sections/pricing-section.tsx](apps/website/src/components/sections/pricing-section.tsx)
- [apps/website/src/data/competitors.ts](apps/website/src/data/competitors.ts)
- [apps/website/src/lib/blog.ts](apps/website/src/lib/blog.ts)
- [apps/worker/src/processors/transactions/import-transactions.ts](apps/worker/src/processors/transactions/import-transactions.ts)
- [packages/accounting/package.json](packages/accounting/package.json)
- [packages/app-store/package.json](packages/app-store/package.json)
- [packages/banking/package.json](packages/banking/package.json)
- [packages/db/src/utils/search-query.ts](packages/db/src/utils/search-query.ts)
- [packages/events/src/client.tsx](packages/events/src/client.tsx)
- [packages/events/src/events.ts](packages/events/src/events.ts)
- [packages/events/src/server.ts](packages/events/src/server.ts)
- [packages/import/package.json](packages/import/package.json)
- [packages/import/src/csv-mapping-prompt.ts](packages/import/src/csv-mapping-prompt.ts)
- [packages/import/src/transform.ts](packages/import/src/transform.ts)
- [packages/import/src/utils.test.ts](packages/import/src/utils.test.ts)
- [packages/import/src/utils.ts](packages/import/src/utils.ts)
- [packages/import/src/validate.ts](packages/import/src/validate.ts)
- [packages/location/src/countries-intl.json](packages/location/src/countries-intl.json)
- [packages/location/src/countries-intl.ts](packages/location/src/countries-intl.ts)
- [packages/location/src/countries.ts](packages/location/src/countries.ts)
- [packages/location/src/index.ts](packages/location/src/index.ts)
- [packages/location/src/timezones.ts](packages/location/src/timezones.ts)
- [packages/plans/src/index.ts](packages/plans/src/index.ts)
- [packages/ui/src/components/combobox-dropdown.tsx](packages/ui/src/components/combobox-dropdown.tsx)
- [packages/ui/src/components/plan-cards.tsx](packages/ui/src/components/plan-cards.tsx)

</details>



This document covers the supporting utility packages in the Midday monorepo that provide cross-cutting functionality. These packages are small, focused, and shared across multiple applications.

For core UI components, see page 4.1. For email templates, see page 4.3. For database integration, see page 4.4. For background job definitions, see page 4.5.

---

## Package Overview

| Package | Primary Purpose | Key Exports |
|---------|----------------|-------------|
| `@midday/events` | Analytics event tracking | `LogEvents`, `track` |
| `@midday/plans` | Subscription tier definitions | `PLANS`, `getPlanPricing`, `starterFeatures` |
| `@midday/import` | CSV transaction processing | `formatDate`, `formatAmountValue` |
| `@midday/location` | Geographic and currency data | `getCountryCode`, `getCurrency`, `getTimezones` |
| `@midday/encryption` | Cryptographic utilities | `encryptOAuthState`, `generateFileKey` |
| `@midday/cache` | Redis caching abstractions | `RedisCache`, `teamCache` |
| `@midday/app-store` | Third-party integrations | `apps`, `UnifiedApp` |
| `@midday/mcp-apps` | Model Context Protocol apps | AI tool definitions for LLMs |

---

## Subscription & Plans (`@midday/plans`)

The `@midday/plans` package manages the product catalog and feature sets for Midday. It integrates with **Polar** for checkout processing [apps/dashboard/src/components/plans.tsx:7-52]().

### Plan Configuration
Plans are divided into `production` and `sandbox` environments based on the `POLAR_ENVIRONMENT` variable [packages/plans/src/index.ts:1-58]().
- **Starter**: Includes core invoicing, bank sync, and 5 AI connectors [packages/plans/src/index.ts:147-211]().
- **Pro**: Adds custom categories, customer enrichment, and 20 AI connectors [packages/plans/src/index.ts:213-262]().

### Pricing Logic
The `getPlanPricing` function determines currency and pricing based on the user's continent [packages/plans/src/index.ts:132-140]().
- **NA (North America)**: Uses USD ($) [packages/plans/src/index.ts:137-138]().
- **EU (Europe)**: Uses EUR (€) [packages/plans/src/index.ts:137-138]().

**Diagram: Subscription Upgrade Flow**

```mermaid
graph TD
    subgraph "UI Layer"
        PC["PlanCards.tsx"]
        P["Plans.tsx"]
    end

    subgraph "Logic Layer"
        GP["getPlanPricing()"]
        MC["createCheckoutMutation"]
    end

    subgraph "External"
        POLAR["Polar.sh Checkout"]
    end

    PC -- "detects currency/continent" --> GP
    P -- "handleCheckout()" --> MC
    MC -- "returns checkout url" --> POLAR
    POLAR -- "on success event" --> P
    P -- "revalidateAfterCheckout()" --> REVAL["Server Action"]
```

Sources: [packages/plans/src/index.ts:132-140](), [apps/dashboard/src/components/plans.tsx:85-141](), [packages/ui/src/components/plan-cards.tsx:54-70]()

---

## Transaction Import (`@midday/import`)

The `@midday/import` package provides utilities for parsing and normalizing CSV data from various bank exports.

### Normalization Utilities
- `formatDate`: Attempts to extract a `YYYY-MM-DD` string. It uses a fast-path regex for ISO formats to avoid timezone shifts and falls back to `chrono-node` for natural language dates like "Oct 1, 2025" [packages/import/src/utils.ts:23-49]().
- `formatAmountValue`: Handles different decimal separators (commas vs periods) and special minus signs. It can also invert values for credit card statements where expenditures might be represented as positive numbers [packages/import/src/utils.ts:51-85]().

### AI-Assisted Mapping
When a user uploads a CSV, the `FieldMapping` component utilizes the `generateCsvMapping` mutation to suggest which CSV columns map to Midday fields (e.g., `date`, `amount`, `description`) [apps/dashboard/src/components/modals/import-modal/field-mapping.tsx:87-106]().

Sources: [packages/import/src/utils.ts:23-85](), [apps/dashboard/src/components/modals/import-modal/field-mapping.tsx:52-54]()

---

## Location & Localization (`@midday/location`)

The `@midday/location` package provides geographic utilities, primarily by reading Cloudflare edge headers from the request [packages/location/src/index.ts:1-21]().

### Data Extraction
- `getCountryCode`: Reads `cf-ipcountry` (default "SE") [packages/location/src/index.ts:35-39]().
- `getTimezone`: Reads `cf-timezone` (default "Europe/Berlin") [packages/location/src/index.ts:41-45]().
- `getDateFormat`: Returns `MM/dd/yyyy` for the US, `yyyy-MM-dd` for East Asian countries, and `dd/MM/yyyy` for others like AU/NZ/IN [packages/location/src/index.ts:62-81]().
- `getCurrency`: Returns the currency code associated with the detected country code [packages/location/src/index.ts:56-60]().

Sources: [packages/location/src/index.ts:10-92]()

---

## Events Package (`@midday/events`)

Centralizes analytics tracking using **OpenPanel**.

### `LogEvents` Catalog
Events are grouped by channels to organize tracking across the platform [packages/events/src/events.ts:1-20]():
- `LogEvents.ImportTransactions`: Tracks successful CSV imports [packages/events/src/events.ts:86-89]().
- `LogEvents.CheckoutStarted`: Tracks when a user initiates a subscription upgrade [packages/events/src/events.ts:178-181]().
- `LogEvents.AssistantMessageSent`: Tracks interactions with the AI assistant [packages/events/src/events.ts:196-199]().

### Server vs Client Tracking
- **Server**: Uses `@openpanel/nextjs` with a secret key to track events from backend processes [packages/events/src/server.ts:1-21]().
- **Client**: Uses the `track` function for browser-side interactions [packages/events/src/client.tsx]().

Sources: [packages/events/src/events.ts:1-310](), [packages/events/src/server.ts:1-21](), [apps/dashboard/src/components/plans.tsx:93-99]()

---

## Desktop Application (`apps/desktop`)

The desktop application is built using **Tauri**, providing a native wrapper for the Midday web experience with added system-level capabilities [apps/desktop/package.json:1-30]().

### Key Features
- **Deep Linking**: Handled via `@tauri-apps/plugin-deep-link` for authentication redirects and protocol handling [apps/desktop/package.json:20]().
- **Global Shortcuts**: Support for system-wide hotkeys using `@tauri-apps/plugin-global-shortcut` [apps/desktop/package.json:23]().
- **Native File System**: Access to the local file system for document uploads via `@tauri-apps/plugin-fs` [apps/desktop/package.json:22]().

**Diagram: Desktop Architecture**

```mermaid
graph TD
    subgraph "Tauri Core (Rust)"
        MAIN["main.rs"]
        DL["Deep Link Handler"]
        FS["File System Plugin"]
    end

    subgraph "Frontend (React)"
        APP["Vite + React App"]
        API["@tauri-apps/api"]
    end

    subgraph "External"
        DASH["Dashboard (Web)"]
    end

    APP -- "calls" --> API
    API -- "bridge" --> MAIN
    DL -- "redirects" --> APP
    APP -- "renders" --> DASH
```

Sources: [apps/desktop/package.json:1-40]()

---

## Development Utilities

### `@midday/logger`
A centralized logging utility providing context-aware logging. It is used extensively in the API and background workers to trace execution flows.

### `@midday/utils`
General-purpose TypeScript helpers, such as `stripSpecialCharacters` used during file processing and import workflows [apps/dashboard/src/components/modals/import-modal/index.tsx:16]().

### `@midday/mcp-apps`
Definitions for the Model Context Protocol, enabling AI assistants (like Claude) to perform actions like fetching transactions or creating invoices via a standardized interface [packages/mcp-apps/package.json]().

Sources: [apps/dashboard/src/components/modals/import-modal/index.tsx:16](), [packages/mcp-apps/package.json]()

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/README.md](apps/api/README.md)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/website/README.md](apps/website/README.md)
- [docker-compose.test.yml](docker-compose.test.yml)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [turbo.json](turbo.json)

</details>



This document covers the operational aspects of the Midday codebase, including monorepo build orchestration, deployment pipelines, environment configuration, monitoring, and testing strategies. It focuses on the tooling and processes that support development workflow and production operations.

For local development setup and running services, see [Development Setup](#1.3). For specific service configurations, see [Applications](#2).

## Monorepo Build Orchestration

Midday uses **TurboRepo** to orchestrate builds, tests, and development servers across the monorepo. The build system manages task dependencies, caching, and parallel execution.

### Task Pipeline

```mermaid
graph TB
    subgraph "TurboRepo Tasks"
        topo["topo<br/>Topological ordering"]
        lint["lint<br/>ESLint checks"]
        typecheck["typecheck<br/>TypeScript validation"]
        build["build<br/>Production builds"]
        test["test<br/>Test execution"]
        dev["dev<br/>Development servers"]
    end
    
    subgraph "Task Dependencies"
        topo_dep["^topo<br/>Wait for upstream"]
        build_dep["^build<br/>Wait for upstream"]
    end
    
    subgraph "Build Outputs"
        next_output[".next/**<br/>Next.js build"]
        dist_output["dist/**<br/>Package bundles"]
        lib_output["lib/**<br/>Compiled libraries"]
    end
    
    subgraph "Caching Strategy"
        cache_inputs["$TURBO_DEFAULT$<br/>.env files"]
        cache_outputs["Build artifacts<br/>Exclude .next/cache"]
    end
    
    topo --> topo_dep
    lint --> topo_dep
    build --> build_dep
    
    build --> next_output
    build --> dist_output
    build --> lib_output
    
    build -.uses.-> cache_inputs
    build -.produces.-> cache_outputs
    
    dev -.no cache.-> cache_inputs
    test -.no cache.-> cache_inputs
```

**Sources:** [turbo.json:1-86]()

### Build Configuration

The `build` task in [turbo.json:9-70]() defines the production build pipeline:

- **Inputs**: All default files (`$TURBO_DEFAULT$`) plus `.env` files [turbo.json:10]().
- **Dependency**: `^build` ensures upstream packages build first [turbo.json:11]().
- **Outputs**: 
  - `.next/**` (excluding `.next/cache/**`) for Next.js applications [turbo.json:13-14]().
  - `dist/**` for bundled packages [turbo.json:17]().
  - `lib/**` for compiled libraries [turbo.json:19]().
  - `.expo/**` for React Native builds [turbo.json:16]().

The `passThroughEnv` array [turbo.json:21-69]() explicitly lists environment variables that must be available during build time, including database credentials, monitoring tokens, and external service API keys.

## Environment Configuration

Environment variables are managed through multiple layers: build-time pass-through, runtime configuration, and encrypted secrets storage.

### Environment Variable Categories

| Category | Examples | Usage |
|----------|----------|-------|
| **Database** | `DATABASE_PRIMARY_URL`, `DATABASE_FRA_URL` | Runtime connection strings [apps/api/README.md:37-41]() |
| **Redis** | `REDIS_URL`, `REDIS_QUEUE_URL` | Caching and BullMQ queues [apps/api/README.md:10-16]() |
| **Authentication** | `SUPABASE_SECRET_KEY` | Auth client initialization [turbo.json:22]() |
| **Banking APIs** | `PLAID_CLIENT_ID`, `TELLER_CERTIFICATE` | Transaction sync [turbo.json:31-34]() |
| **Monitoring** | `SENTRY_AUTH_TOKEN`, `OPENPANEL_SECRET_KEY` | Error tracking and analytics [turbo.json:38, 60]() |

### Configuration Pattern

Midday uses a multi-region Redis strategy for the API. `REDIS_URL` points to Upstash for distributed caching (e.g., `apiKeyCache`, `teamPermissionsCache`), while `REDIS_QUEUE_URL` points to Railway internal Redis for BullMQ persistent connections [apps/api/README.md:18-21, 57-63]().

For details, see [Environment Configuration](#5.2).

**Sources:** [apps/api/README.md:1-65](), [turbo.json:21-69]()

## Deployment Architecture

Midday deploys across multiple infrastructure providers, managed by GitHub Actions.

### Deployment Workflow

```mermaid
graph TB
    subgraph "GitHub Actions"
        detect["detect-changes<br/>turbo build --affected --dry-run"]
        validate["validate<br/>lint, typecheck, test"]
        evals["eval-tool-selection<br/>AI regression tests"]
    end
    
    subgraph "Production Deployment"
        railway_api["Deploy API to Railway<br/>@railway/cli up --service api"]
        railway_dashboard["Deploy Dashboard to Railway"]
        e2e["E2E API tests<br/>Against production /health"]
    end
    
    detect --> validate
    validate --> evals
    evals --> railway_api
    railway_api --> e2e
    railway_api --> railway_dashboard
```

**Sources:** [.github/workflows/production.yml:23-193]()

### CI/CD and Environments

The system maintains separate workflows for `Production` (main branch) [.github/workflows/production.yml:1-11]() and `Staging` (other branches) [.github/workflows/staging.yml:1-13]().

- **Railway**: Hosts the API service, Dashboard, and Worker. Deployments are triggered via the Railway CLI using `railway.json` configurations.
- **Vercel**: Hosts the Marketing Website and Dashboard frontends.
- **Trigger.dev**: Manages background jobs.

The API utilizes multi-region replicas to maintain availability across geographic locations [apps/api/README.md:37-41]().

For details, see [CI/CD and Deployment](#5.1).

**Sources:** [.github/workflows/production.yml:1-193](), [.github/workflows/staging.yml:1-193](), [apps/api/README.md:1-65]()

## Monitoring and Observability

The platform integrates multiple monitoring tools to track errors, performance, and user behavior.

- **Sentry**: Integrated across runtimes via build-time tokens [turbo.json:60-64]().
- **OpenPanel**: Used for product analytics and user behavior tracking [turbo.json:38]().
- **Health Checks**: Production deployments include a step to wait for the API to be healthy via a `/health` endpoint before running E2E tests [.github/workflows/production.yml:171-182]().
- **Redis Caching**: The API uses a `replicationCache` with a 10-second TTL to track recent mutations for read-after-write consistency across regions [apps/api/README.md:63]().

For details, see [Monitoring and Error Tracking](#5.3).

**Sources:** [apps/api/README.md:55-65](), [turbo.json:38, 60-64](), [.github/workflows/production.yml:171-182]()

## Testing Strategy

Midday uses a distributed testing approach with the `test` task configured in TurboRepo.

### Test Configuration and Utilities

- **Turbo Task**: The `test` task is configured with `cache: false` and requires a `TEST_DATABASE_URL` [turbo.json:74-77]().
- **Database**: Tests run against a dedicated PostgreSQL instance (`midday_test`) using `pgvector/pgvector:pg16` [docker-compose.test.yml:2-9]().
- **Schema Setup**: Test schemas are pushed using `drizzle-kit` and a helper script `setup-test-db.sql` during CI [.github/workflows/production.yml:88-91]().

### Financial Logic Tests
The codebase includes extensive tests for financial logic, specifically for recurring invoice scheduling.

```mermaid
graph LR
    subgraph "Natural Language Space"
        weekly["Weekly Scheduling"]
        monthly["Monthly (Date) Scheduling"]
        leap["Leap Year Handling"]
        custom["Custom Interval Scheduling"]
    end
    
    subgraph "Code Entity Space"
        func1["calculateNextScheduledDate<br/>packages/db/src/utils/invoice-recurring.ts"]
        func2["calculateFirstScheduledDate<br/>packages/db/src/utils/invoice-recurring.ts"]
        test1["describe('weekly frequency')<br/>packages/db/src/test/invoice-recurring.test.ts"]
        test2["test('handles 29th in February')<br/>packages/db/src/test/invoice-recurring.test.ts"]
    end
    
    weekly --> test1
    monthly --> func1
    leap --> test2
    custom --> func1
```

**Sources:** [turbo.json:74-77](), [.github/workflows/production.yml:60-88](), [packages/db/src/test/invoice-recurring.test.ts:11-214](), [packages/db/src/utils/invoice-recurring.ts:114-224]()

For details, see [Testing Strategy](#5.4).

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/railway.json](apps/api/railway.json)
- [apps/api/src/trpc/routers/invoice-recurring.ts](apps/api/src/trpc/routers/invoice-recurring.ts)
- [apps/api/src/utils/auth.ts](apps/api/src/utils/auth.ts)
- [apps/dashboard/Dockerfile](apps/dashboard/Dockerfile)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/next.config.ts](apps/dashboard/next.config.ts)
- [apps/dashboard/railway.json](apps/dashboard/railway.json)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx)
- [apps/dashboard/src/components/bank-search-content.tsx](apps/dashboard/src/components/bank-search-content.tsx)
- [apps/dashboard/src/components/sheets/global-sheets-provider.tsx](apps/dashboard/src/components/sheets/global-sheets-provider.tsx)
- [apps/dashboard/src/hooks/use-app-oauth.ts](apps/dashboard/src/hooks/use-app-oauth.ts)
- [apps/dashboard/src/proxy.ts](apps/dashboard/src/proxy.ts)
- [apps/dashboard/src/utils/oauth-message.ts](apps/dashboard/src/utils/oauth-message.ts)
- [apps/website/README.md](apps/website/README.md)
- [apps/worker/Dockerfile](apps/worker/Dockerfile)
- [apps/worker/railway.json](apps/worker/railway.json)
- [docker-compose.test.yml](docker-compose.test.yml)
- [packages/app-store/src/oauth-errors.ts](packages/app-store/src/oauth-errors.ts)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [packages/health/src/probes.ts](packages/health/src/probes.ts)
- [turbo.json](turbo.json)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline for the Midday platform, including GitHub Actions workflows, deployment targets, validation steps, and monitoring integration. The system uses TurboRepo for intelligent build orchestration and deploys services to three platforms: Railway (API, Dashboard, Worker), Vercel (Website), and Trigger.dev (Jobs).

## Workflow Architecture

Midday uses two primary GitHub Actions workflows to manage deployments:

| Workflow | Trigger | Target Environment | Concurrency Strategy |
|----------|---------|-------------------|---------------------|
| `production.yml` | Push to `main` branch | Production | Group: `production-${{ github.workflow }}`, no cancellation |
| `staging.yml` | Push to non-`main` branches | Staging | Group: `staging-${{ github.ref }}`, cancel-in-progress |

Both workflows follow a structured phase approach:

1.  **Detect Changes**: Uses TurboRepo to identify affected packages based on git diff.
2.  **Validate**: Runs lint, typecheck, and tests in parallel on affected packages.
3.  **Tool Selection Evals**: Runs LLM tool selection evaluations if the API is affected to prevent regressions in AI features.
4.  **Deploy API**: Deploys the API service (if affected) to Railway.
5.  **E2E Smoke Tests**: Runs tests against the newly deployed API endpoint.
6.  **Downstream Deployment**: Deploys Dashboard, Worker, Website, and Jobs (waiting for API success if both changed).

### Deployment Logic Flow
The following diagram illustrates how GitHub Actions coordinates the deployment of different services based on change detection.

```mermaid
graph TB
    PushMain["git push origin main"]
    PushBranch["git push origin feature/*"]
    
    subgraph ProductionWorkflow["production.yml"]
        ProdDetect["detect-changes job<br/>'turbo build --affected --dry-run'"]
        ProdValidate["validate job<br/>'turbo lint' + 'typecheck' + 'test'"]
        ProdEval["eval-tool-selection<br/>'bun run eval:run'"]
        ProdAPI["deploy-api job<br/>'railway up --service api'"]
        ProdE2E["e2e-api<br/>Smoke tests vs PRODUCTION_API_URL"]
        ProdDash["deploy-dashboard job<br/>'railway up --service dashboard'"]
    end
    
    PushMain --> ProdDetect
    PushMain --> ProdValidate
    ProdDetect --> ProdEval
    ProdEval --> ProdAPI
    ProdValidate --> ProdAPI
    ProdAPI --> ProdE2E
    ProdE2E --> ProdDash
    ProdAPI --> ProdDash
```

**Workflow Orchestration and Job Dependencies**

Sources: [.github/workflows/production.yml:1-214](), [.github/workflows/staging.yml:1-208]()

## Validation and Evaluation Pipeline

The validation pipeline ensures code quality and functional correctness before any deployment occurs.

### Quality Gates
The `validate` job runs `turbo lint`, `typecheck`, and `test` across affected packages. It utilizes a dedicated PostgreSQL service container (`pgvector/pgvector:pg16`) to support database-dependent tests, pushing the schema via `drizzle-kit push` before execution [[.github/workflows/production.yml:62-91]]().

### Tool Selection Evaluations
When the API service (`@midday/api`) is modified, the `eval-tool-selection` job is triggered [[.github/workflows/production.yml:109-112]](). This job runs evaluations to ensure that changes to the API or its prompt logic haven't degraded the AI's ability to select the correct tools for user requests. It requires rebuilding `better-sqlite3` for the Node environment within the runner [[.github/workflows/production.yml:122-123]]().

```mermaid
graph LR
    subgraph EvalJob["eval-tool-selection Job"]
        SetupEval[".github/actions/setup"]
        RebuildSqlite["'npx node-gyp rebuild'<br/>'better-sqlite3'"]
        RunEval["'bun run eval:run'<br/>'apps/api'"]
    end
    
    API_Changed{"API Affected?"} -->|Yes| EvalJob
    EvalJob --> DeployAPI["deploy-api"]
```

**AI Tool Selection Regression Testing**

Sources: [.github/workflows/production.yml:56-125](), [.github/workflows/staging.yml:56-125]()

## Railway Deployment (API, Dashboard, Worker)

Midday uses Docker-based deployments on Railway for its core backend and dashboard services.

### Docker Build Strategy
The platform uses a multi-stage Dockerfile approach to minimize image size and optimize build times. 
- **Pruning**: `turbo prune` is used to extract only the necessary workspace files for the specific application (e.g., `@midday/dashboard`) [[apps/dashboard/Dockerfile:14]]().
- **Build Args**: Railway passes `NEXT_PUBLIC_` environment variables as build arguments, which are then baked into the Next.js static assets during the build phase [[apps/dashboard/Dockerfile:34-50]]().
- **Standalone Output**: The Dashboard uses Next.js `output: "standalone"` in `next.config.ts` [[apps/dashboard/next.config.ts:5]]() to create a minimal production server, which is then copied into the final runner stage [[apps/dashboard/Dockerfile:87]]().

### Multi-Region and Replicas
The deployment configuration in `railway.json` defines scaling and region distribution:
- **Production**: 3 replicas across `europe-west4-drams3a`, `us-east4-eqdc4a`, and `us-west2` for high availability [[apps/api/railway.json:13-17]]().
- **Staging**: 1 replica per region to conserve costs [[apps/api/railway.json:20-28]]().
- **Health Checks**: Configured to `/health` (API) [[apps/api/railway.json:8]]() or `/api/health` (Dashboard) [[apps/dashboard/railway.json:8]]() with a 60-second timeout.

### Build ID Consistency
To prevent "Failed to find Server Action" errors in multi-region deployments, the Dashboard uses the Git SHA as the `generateBuildId` and `deploymentId` [[apps/dashboard/next.config.ts:12-13]](). This ensures all replicas across all regions serve the same build manifest and can successfully decrypt Server Action payloads using the `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` [[apps/dashboard/Dockerfile:58-59]]().

```mermaid
graph TD
    subgraph Dockerfile_Dashboard["apps/dashboard/Dockerfile"]
        Base["FROM oven/bun:1.3.10"]
        Prune["'turbo prune @midday/dashboard'"]
        Install["'bun install'"]
        Build["'bunx turbo run build'"]
        Runner["Final Image<br/>'standalone/server.js'"]
    end

    subgraph Railway_Infra["Railway Infrastructure"]
        EU["europe-west4-drams3a<br/>3 Replicas"]
        USE["us-east4-eqdc4a<br/>3 Replicas"]
        USW["us-west2<br/>3 Replicas"]
    end

    Build --> Runner
    Runner --> EU
    Runner --> USE
    Runner --> USW
```

**Multi-Region Docker Deployment Flow**

Sources: [apps/api/railway.json:1-31](), [apps/dashboard/railway.json:1-31](), [apps/api/README.md:13-16](), [apps/dashboard/Dockerfile:1-103](), [apps/dashboard/next.config.ts:1-95]()

## Deployment Dependencies

The pipeline enforces a strict deployment order to maintain system stability, particularly concerning the shared API.

1.  **API First**: The API service is always deployed before the Dashboard or Worker [[.github/workflows/production.yml:132-153]]().
2.  **Smoke Tests**: After the API is deployed, the `e2e-api` job waits for the `/health` endpoint to return success before running a suite of E2E tests against the live environment [[.github/workflows/production.yml:171-188]]().
3.  **Downstream**: Dashboard and Worker deployments only proceed if the API deployment (and its subsequent smoke tests) succeeds or was skipped because no API changes were detected [[.github/workflows/production.yml:196-203]]().

### Recurring Invoice Dependencies
The recurring invoice system relies on specific date utilities for scheduling, which are validated during the CI process. Functions like `calculateFirstScheduledDate` in `packages/db/src/queries/invoice-recurring.ts` determine when the initial invoice should be generated based on the `issueDate` [[packages/db/src/queries/invoice-recurring.ts:106-110]](). These utilities are critical for ensuring that deployment of the recurring billing engine is reliable across timezones and server restarts.

Sources: [.github/workflows/production.yml:154-187](), [.github/workflows/production.yml:191-203](), [packages/db/src/queries/invoice-recurring.ts:106-110]()

## Shared Deployment Utilities

### Git SHA Stamping
Before calling `railway up`, the CI workflow creates a `.git-commit-sha` file at the repository root [[.github/workflows/production.yml:147]](). This file is copied into the Docker image during the build process [[apps/dashboard/Dockerfile:63]]() and used to set the `GIT_COMMIT_SHA` and `SENTRY_RELEASE` environment variables via a custom `docker-entrypoint.sh` [[apps/dashboard/Dockerfile:94-101]]().

### Setup Action
A composite action `.github/actions/setup` standardizes the environment across all jobs by:
- Installing the required runtime (Bun).
- Mounting caches for faster subsequent runs.
- Running `bun install`.

Sources: [.github/workflows/production.yml:40](), [.github/workflows/staging.yml:40](), [apps/dashboard/Dockerfile:63-101](), [turbo.json:1-99]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env-template](apps/api/.env-template)
- [apps/api/src/schemas/bank-connections.ts](apps/api/src/schemas/bank-connections.ts)
- [apps/api/src/trpc/routers/bank-connections.ts](apps/api/src/trpc/routers/bank-connections.ts)
- [apps/api/src/trpc/routers/customers.ts](apps/api/src/trpc/routers/customers.ts)
- [apps/dashboard/.env-example](apps/dashboard/.env-example)
- [apps/dashboard/src/components/add-account-button.tsx](apps/dashboard/src/components/add-account-button.tsx)
- [apps/dashboard/src/hooks/use-realtime.ts](apps/dashboard/src/hooks/use-realtime.ts)
- [apps/worker/.env-template](apps/worker/.env-template)
- [apps/worker/src/config.ts](apps/worker/src/config.ts)
- [apps/worker/src/processors/customers/enrich-customer.ts](apps/worker/src/processors/customers/enrich-customer.ts)
- [packages/cache/package.json](packages/cache/package.json)
- [packages/cache/src/redis-client.ts](packages/cache/src/redis-client.ts)
- [packages/cache/src/shared-redis.ts](packages/cache/src/shared-redis.ts)
- [packages/customers/package.json](packages/customers/package.json)
- [packages/customers/src/enrichment/company-enrich.ts](packages/customers/src/enrichment/company-enrich.ts)
- [packages/customers/src/enrichment/enrich.ts](packages/customers/src/enrichment/enrich.ts)
- [packages/customers/src/enrichment/index.ts](packages/customers/src/enrichment/index.ts)
- [packages/customers/src/enrichment/schema.ts](packages/customers/src/enrichment/schema.ts)
- [packages/customers/src/enrichment/verify.ts](packages/customers/src/enrichment/verify.ts)
- [packages/db/src/queries/bank-connections.ts](packages/db/src/queries/bank-connections.ts)
- [packages/logger/package.json](packages/logger/package.json)

</details>



This document describes how environment variables are organized, managed, and consumed across the Midday monorepo. It covers environment variable patterns for each application, build-time vs runtime configuration, secrets management, and multi-environment deployment strategies.

For information about CI/CD pipelines and deployment workflows, see **Section 5.1**. For monitoring and observability configuration, see **Section 5.3**.

---

## Environment Variable Organization

The Midday monorepo uses a **per-application configuration model** where each application maintains its own `.env` file. Environment variables are not shared at the workspace root level, except during build-time where TurboRepo selectively passes through required variables.

### Configuration Files by Application

| Application | Configuration File | Purpose |
|------------|-------------------|---------|
| Dashboard | `apps/dashboard/.env` | Next.js app configuration, all external service credentials [apps/dashboard/.env-example:1-92]() |
| API | `apps/api/.env` | Hono service configuration (inherits Railway environment) [apps/api/.env-template:1-159]() |
| Worker | `apps/worker/.env` | BullMQ worker configuration (inherits Railway environment) [apps/worker/.env-template:1-111]() |
| Jobs | `packages/jobs/.env` | Trigger.dev job configuration |
| Website | `apps/website/.env` | Marketing site configuration (managed by Vercel) |

The Dashboard application maintains the most comprehensive environment configuration file `apps/dashboard/.env-example` as it integrates with all external services and serves as the reference for required credentials.

**Sources:** [apps/dashboard/.env-example:1-92](), [apps/api/.env-template:1-159](), [apps/worker/.env-template:1-111]()

---

## Application Configuration Patterns

### Redis Infrastructure Configuration

Midday uses a dual-Redis strategy for caching and background processing. The configuration distinguishes between these two roles via `REDIS_URL` and `REDIS_QUEUE_URL`.

```mermaid
graph TD
    subgraph "Redis_Infrastructure"
        Upstash["Upstash Redis (Multi-region)"]
        RailwayRedis["Railway Internal Redis"]
    end

    subgraph "Code_Entities"
        RedisCache["RedisCache Class"]
        SharedClient["getSharedRedisClient()"]
        BullMQ["BullMQ Worker"]
    end

    REDIS_URL["REDIS_URL"] --> SharedClient
    SharedClient --> RedisCache
    RedisCache --> Upstash

    REDIS_QUEUE_URL["REDIS_QUEUE_URL"] --> BullMQ
    BullMQ --> RailwayRedis
```

- **`REDIS_URL`**: Points to Upstash multi-region Redis for distributed caching. The system routes reads to the nearest replica and writes to the primary [apps/dashboard/.env-example:14-15](). This URL is resolved by `resolveRedisUrl()` in the `@midday/cache` package [packages/cache/src/shared-redis.ts:6-12]().
- **`REDIS_QUEUE_URL`**: Points to a Railway internal Redis instance. This is required for BullMQ job queues because they require persistent TCP connections and blocking operations incompatible with serverless-style Redis providers [apps/api/.env-template:71-72]().

**Sources:** [packages/cache/src/shared-redis.ts:6-12](), [packages/cache/src/redis-client.ts:30-41](), [apps/dashboard/.env-example:14-15](), [apps/api/.env-template:71-72]()

### Banking and Financial Integration

The platform integrates with multiple banking providers, each requiring specific environment variables for authentication and secure data handling.

| Provider | Key Variables | Usage |
|----------|---------------|-------|
| **Teller** | `TELLER_CERTIFICATE`, `TELLER_SIGNING_SECRET` | Base64 encoded certificates for mTLS [apps/dashboard/.env-example:17-22]() |
| **Plaid** | `PLAID_CLIENT_ID`, `PLAID_SECRET` | Standard API keys for Plaid Link [apps/dashboard/.env-example:24-28]() |
| **GoCardless** | `GOCARDLESS_SECRET_ID`, `GOCARDLESS_SECRET_KEY` | EU Open Banking integration [apps/api/.env-template:25-26]() |
| **Enable Banking** | `ENABLEBANKING_APPLICATION_ID`, `ENABLE_BANKING_KEY_CONTENT` | Open Banking integration [apps/api/.env-template:27-29]() |
| **Encryption** | `MIDDAY_ENCRYPTION_KEY`, `FILE_KEY_SECRET` | Encrypting sensitive data at rest [apps/api/.env-template:50-50]() |

Sensitive banking data like `iban` and `accountNumber` are encrypted using `encrypt()` from `@midday/encryption` before being stored in the database [packages/db/src/queries/bank-connections.ts:197-200]().

**Sources:** [apps/dashboard/.env-example:17-28](), [packages/db/src/queries/bank-connections.ts:197-200](), [apps/api/.env-template:21-32](), [apps/api/.env-template:50-50]()

### Customer Enrichment

The customer enrichment process, handled by the `@midday/customers` package, relies on an external service for company data.

```mermaid
graph TD
    CustomerData[("Customer Data (companyName, website, email)")] --> EnrichCustomer["enrichCustomer()"]
    EnrichCustomer --> LookupCompany["lookupCompany() (CompanyEnrich)"]
    LookupCompany --> CompanyEnrichAPI["CompanyEnrich API (COMPANY_ENRICH_API_KEY)"]
    CompanyEnrichAPI --> RawData[("Raw Enrichment Data")]
    RawData --> VerifyEnrichmentData["verifyEnrichmentData()"]
    VerifyEnrichmentData --> VerifiedData[("Verified Enrichment Data")]
```

The `enrichCustomer` function [packages/customers/src/enrichment/enrich.ts:38-103]() in `@midday/customers` orchestrates the process. It first derives a domain from the provided customer data using `deriveDomain` [packages/customers/src/enrichment/enrich.ts:109-141](), then calls `lookupCompany` [packages/customers/src/enrichment/company-enrich.ts]() to fetch data from the CompanyEnrich API. The `COMPANY_ENRICH_API_KEY` environment variable is used for authentication with this external service [apps/worker/.env-template:103-103](). Finally, `verifyEnrichmentData` [packages/customers/src/enrichment/verify.ts:257-260]() validates the fetched data against predefined schemas and formats.

**Sources:** [packages/customers/src/enrichment/enrich.ts:38-103](), [packages/customers/src/enrichment/enrich.ts:109-141](), [packages/customers/src/enrichment/verify.ts:257-260](), [apps/worker/.env-template:103-103]()

---

## Build-Time Configuration

TurboRepo controls which environment variables are available during build processes through the `passThroughEnv` configuration in `turbo.json`. This prevents accidental leakage of non-whitelisted variables into build artifacts.

```mermaid
graph LR
    subgraph "Environment_Sources"
        Local[".env files"]
        CI["GitHub Secrets"]
    end

    subgraph "TurboRepo_Orchestration"
        Turbo["turbo.json"]
        PassThrough["passThroughEnv whitelist"]
    end

    subgraph "Build_Tasks"
        NextBuild["apps/dashboard: build"]
        APIBuild["apps/api: build"]
    end

    Local --> Turbo
    CI --> Turbo
    Turbo --> PassThrough
    PassThrough --> NextBuild
    PassThrough --> APIBuild
```

The whitelisted variables typically include `SUPABASE_SECRET_KEY`, `OPENAI_API_KEY`, and `SENTRY_AUTH_TOKEN`.

---

## Runtime Configuration and Caching

### Redis Client Management
The `@midday/cache` package provides a shared singleton for Redis connections. The `getSharedRedisClient` function handles self-healing by recreating the client if it has been disconnected for longer than `MAX_DISCONNECT_MS` (15 seconds) [packages/cache/src/shared-redis.ts:174-202]().

The `RedisCache` class wraps this client to provide:
- **Prefixing**: All keys are namespaced via `getKey()` [packages/cache/src/redis-client.ts:69-71]().
- **Timeouts**: Commands are wrapped in `withTimeout` (1.5s default) to prevent blocking the event loop [packages/cache/src/redis-client.ts:6-21]().
- **Graceful Degradation**: If Redis is disconnected, cache operations return `undefined` rather than throwing, as seen in `executeGet` [packages/cache/src/redis-client.ts:117-124]().

### API Cache Layers
The platform exports several specialized caches through `@midday/cache`:
- **`api-key-cache`**: For API key lookups [packages/cache/package.json:14]().
- **`team-permissions-cache`**: For team permission lookups [packages/cache/package.json:18]().
- **`replication-cache`**: For tracking recent mutations to ensure read-after-write consistency [packages/cache/package.json:16]().

**Sources:** [packages/cache/src/shared-redis.ts:174-202](), [packages/cache/src/redis-client.ts:30-125](), [packages/cache/package.json:14-23]()

---

## Multi-Region Database Configuration

The API service is designed for multi-region deployment, requiring configuration for primary and replica databases.

```bash
# apps/api/.env-template
DATABASE_PRIMARY_URL="" # Primary (Frankfurt)
DATABASE_FRA_URL=""     # (Frankfurt replica)
DATABASE_SJC_URL=""     # (San Jose replica)
DATABASE_IAD_URL=""     # (North Virginia replica)
```

At runtime, the API uses the replica corresponding to its current region (detected via `RAILWAY_REPLICA_REGION`) for reads, while directing all writes to the `DATABASE_PRIMARY_URL` [apps/api/.env-template:10-16](), [apps/api/.env-template:63-63]().

**Sources:** [apps/api/.env-template:10-16](), [apps/api/.env-template:63-63]()

---

## Security and Encryption

### Critical Encryption Keys
- **`NEXT_SERVER_ACTIONS_ENCRYPTION_KEY`**: A base64-encoded 32-byte key. It **must** be identical across all replicas and regions for the Dashboard application to prevent "Failed to find Server Action" errors during multi-region request routing [apps/dashboard/.env-example:84-87]().
- **`MIDDAY_ENCRYPTION_KEY`**: Used for database-level encryption of sensitive banking tokens and account details [apps/api/.env-template:50-50]().
- **`FILE_KEY_SECRET`**: Used for securing file access keys in storage [apps/dashboard/.env-example:65-66]().

### Realtime and Public Variables
Variables prefixed with `NEXT_PUBLIC_` are bundled into the client-side JavaScript. This includes:
- **`NEXT_PUBLIC_SUPABASE_URL`**: Used by `useRealtime` hook to initialize the client-side Supabase connection via `getSupabaseClient()` [apps/dashboard/src/hooks/use-realtime.ts:26-34]().
- **`NEXT_PUBLIC_API_URL`**: Used by the dashboard to communicate with the Hono API [apps/dashboard/.env-example:6-6]().

**Sources:** [apps/dashboard/.env-example:84-87](), [apps/dashboard/src/hooks/use-realtime.ts:26-34](), [packages/db/src/queries/bank-connections.ts:197-200](), [apps/api/.env-template:50-50]()

---

# Page: Monitoring and Error Tracking

# Monitoring and Error Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/e2e/rest-api.e2e.test.ts](apps/api/src/__tests__/e2e/rest-api.e2e.test.ts)
- [apps/dashboard/sentry.edge.config.ts](apps/dashboard/sentry.edge.config.ts)
- [apps/dashboard/sentry.server.config.ts](apps/dashboard/sentry.server.config.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx)
- [apps/dashboard/src/app/global-error.tsx](apps/dashboard/src/app/global-error.tsx)
- [apps/dashboard/src/components/chat/chat-input.tsx](apps/dashboard/src/components/chat/chat-input.tsx)
- [apps/dashboard/src/components/chat/chat-invoice-canvas.tsx](apps/dashboard/src/components/chat/chat-invoice-canvas.tsx)
- [apps/dashboard/src/components/chat/chat-messages.tsx](apps/dashboard/src/components/chat/chat-messages.tsx)
- [apps/dashboard/src/components/chat/chat-view.tsx](apps/dashboard/src/components/chat/chat-view.tsx)
- [apps/dashboard/src/components/chat/tool-call-group.tsx](apps/dashboard/src/components/chat/tool-call-group.tsx)
- [apps/dashboard/src/components/desktop-traffic-light.tsx](apps/dashboard/src/components/desktop-traffic-light.tsx)
- [apps/dashboard/src/components/header.tsx](apps/dashboard/src/components/header.tsx)
- [apps/dashboard/src/components/widgets/header.tsx](apps/dashboard/src/components/widgets/header.tsx)
- [apps/dashboard/src/components/widgets/index.tsx](apps/dashboard/src/components/widgets/index.tsx)
- [apps/dashboard/src/instrumentation-client.ts](apps/dashboard/src/instrumentation-client.ts)
- [apps/dashboard/src/instrumentation.ts](apps/dashboard/src/instrumentation.ts)
- [apps/dashboard/src/store/chat.ts](apps/dashboard/src/store/chat.ts)
- [apps/dashboard/src/styles/globals.css](apps/dashboard/src/styles/globals.css)
- [apps/website/src/app/docs/content/assistant-mcp.mdx](apps/website/src/app/docs/content/assistant-mcp.mdx)

</details>



Midday implements comprehensive monitoring and error tracking across all applications and services to ensure system reliability, debug production issues, and understand user behavior. This document covers Sentry error tracking, OpenPanel analytics, error boundaries, logging patterns, and configuration across the Dashboard, Website, API, Worker, and Jobs services.

## Overview

The platform uses two primary monitoring services:

| Service | Purpose | Applications | Configuration |
|---------|---------|--------------|---------------|
| **Sentry** | Error tracking, performance monitoring, session replay | Dashboard, Website, API, Worker | `NEXT_PUBLIC_SENTRY_DSN` / `SENTRY_DSN` |
| **OpenPanel** | Product analytics, event tracking | Dashboard, Website | `NEXT_PUBLIC_OPENPANEL_CLIENT_ID`, `OPENPANEL_SECRET_KEY` |

Sentry is initialized across five distinct runtime contexts: Next.js client-side, Next.js server-side, Next.js Edge middleware, API service (Bun), and Worker service (Bun). Each runtime has tailored configuration for sampling rates and integration features.

**Sources:** [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [packages/events/src/server.ts:3-7]()

## Sentry Integration Architecture

```mermaid
graph TB
    subgraph "Dashboard Application [apps/dashboard]"
        ClientCode["Client-Side Code<br/>(React components)"]
        ServerComponents["Server Components<br/>(React Server)"]
        EdgeMiddleware["Edge Middleware<br/>(Session validation)"]
        
        ClientConfig["instrumentation-client.ts<br/>Sentry.init()"]
        ServerConfig["sentry.server.config.ts<br/>Sentry.init()"]
        EdgeConfig["sentry.edge.config.ts<br/>Sentry.init()"]
        
        ClientCode --> ClientConfig
        ServerComponents --> ServerConfig
        EdgeMiddleware --> EdgeConfig
    end
    
    subgraph "Instrumentation Entry [apps/dashboard/src/instrumentation.ts]"
        InstrumentTS["register() function"]
        InstrumentTS -->|"NEXT_RUNTIME === 'nodejs'"| ServerConfig
        InstrumentTS -->|"NEXT_RUNTIME === 'edge'"| EdgeConfig
        InstrumentTS -.->|"onRequestError"| SentryCaptureErr["Sentry.captureRequestError"]
    end
    
    subgraph "Error Boundaries"
        GlobalError["global-error.tsx<br/>Root-level fallback"]
        SidebarError["error.tsx<br/>Sidebar layout scoped"]
    end
    
    subgraph "Sentry Service"
        SentryAPI["Sentry API<br/>Error aggregation<br/>Performance traces<br/>Session replays"]
    end
    
    ClientConfig -->|"DSN: NEXT_PUBLIC_SENTRY_DSN"| SentryAPI
    ServerConfig -->|"DSN: NEXT_PUBLIC_SENTRY_DSN"| SentryAPI
    EdgeConfig -->|"DSN: NEXT_PUBLIC_SENTRY_DSN"| SentryAPI
    
    GlobalError -->|"Sentry.captureException()"| SentryAPI
    SidebarError -->|"Sentry.captureException()"| SentryAPI
```

**Sources:** [apps/dashboard/src/instrumentation.ts:1-14](), [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/app/global-error.tsx:14-20]()

## Runtime-Specific Sentry Configuration

### Dashboard Application

The Dashboard application initializes Sentry in three separate contexts based on the Next.js runtime environment. The `register()` function in `instrumentation.ts` serves as the entry point [apps/dashboard/src/instrumentation.ts:3-11]().

#### Client-Side Configuration
Client-side Sentry initialization occurs in `instrumentation-client.ts` with session replay features enabled. It samples 10% of all sessions and 100% of sessions that encounter an error.

#### Server-Side and Edge Configuration
Server-side initialization in `sentry.server.config.ts` and Edge initialization in `sentry.edge.config.ts` share similar configurations:
- **DSN**: `process.env.NEXT_PUBLIC_SENTRY_DSN` [apps/dashboard/sentry.server.config.ts:8-8]()
- **tracesSampleRate**: `0.1` (10% of transactions) [apps/dashboard/sentry.server.config.ts:13-13]()
- **enabled**: Only in production (`process.env.NODE_ENV === "production"`) [apps/dashboard/sentry.server.config.ts:10-10]()
- **enableLogs**: `true` [apps/dashboard/sentry.server.config.ts:16-16]()

**Sources:** [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/instrumentation.ts:1-14]()

## Error Boundaries and UX

Midday uses a hierarchical error handling strategy to maintain UI stability.

### Global Error Boundary
The `GlobalError` component in `apps/dashboard/src/app/global-error.tsx` acts as the last resort for uncaught exceptions.
- **Sentry Integration**: It captures exceptions manually via dynamic import of `@sentry/nextjs` when in production [apps/dashboard/src/app/global-error.tsx:15-19]().
- **User Actions**: Provides a "Try again" button that triggers `window.location.reload()` [apps/dashboard/src/app/global-error.tsx:43-48]().
- **Support**: Displays the `SUPPORT_EMAIL` constant and the error `digest` ID for troubleshooting [apps/dashboard/src/app/global-error.tsx:34-40]().

### Scoped Sidebar Error Boundary
The `SidebarError` component in `apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx` provides a localized error state. Because it is placed within the `(sidebar)` layout, the sidebar and header remain functional while the content area shows the error state [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx:9-14](). Like the global boundary, it reports to Sentry in production [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx:23-28]().

**Sources:** [apps/dashboard/src/app/global-error.tsx:1-55](), [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx:1-55]()

## OpenPanel Analytics

Analytics are managed via the `@midday/events` package, providing a unified interface for both client and server-side tracking.

### Event Definitions
Events are centrally defined in `packages/events/src/events.ts` as the `LogEvents` object. Each event includes a `name` and a `channel` for categorization [packages/events/src/events.ts:1-13]().

| Event Key | Name | Channel |
|-----------|------|---------|
| `SignIn` | "User Signed In" | `login` |
| `ConnectBankCompleted` | "Connect Bank Completed" | `bank` |
| `OnboardingCompleted` | "Onboarding Completed" | `onboarding` |
| `InvoiceCreated` | "Invoice Created" | `invoice` |
| `AssistantMessageSent` | "Assistant Message Sent" | `assistant` |

**Sources:** [packages/events/src/events.ts:1-304]()

### Implementation Patterns

```mermaid
graph LR
    subgraph "Analytics Client Space [packages/events/src/client.tsx]"
        Provider["Provider Component"]
        ClientTrack["track() function"]
    end

    subgraph "Analytics Server Space [packages/events/src/server.ts]"
        SetupAnalytics["setupAnalytics()"]
        ServerTrack["track() method"]
    end

    subgraph "External [OpenPanel]"
        OPAPI["OpenPanel Cloud API"]
    end

    Provider -->|"Mounts"| OPComponent["OpenPanelComponent"]
    ClientTrack -->|"Calls"| useOpenPanel["useOpenPanel() hook"]
    SetupAnalytics -->|"Instantiates"| OPClient["new OpenPanel()"]
    ServerTrack -->|"POST"| OPAPI
    OPComponent -->|"Auto-track"| OPAPI
```

- **Server-side**: `setupAnalytics()` initializes the `OpenPanel` client using `OPENPANEL_SECRET_KEY` [packages/events/src/server.ts:4-7](). It only sends events to the API when `NODE_ENV` is `production`; otherwise, it logs to the console [packages/events/src/server.ts:11-18]().
- **Client-side**: The `Provider` component mounts the `OpenPanelComponent` with `trackScreenViews` and `trackOutgoingLinks` enabled for production [packages/events/src/client.tsx:9-16]().

**Sources:** [packages/events/src/server.ts:1-21](), [packages/events/src/client.tsx:1-31]()

## Logging and Manual Tracking

In addition to automatic error capturing, the codebase uses manual tracking for significant user flows.

### Bank Connection Flow Tracking
The `ConnectTransactionsModal` and `SelectBankAccountsModal` manage complex multi-step states (`connect`, `account`, `import`) via the `useConnectParams` hook [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:15-18](). These transitions are tracked to identify drop-off points in the banking integration funnel. For example, closing the `ConnectTransactionsModal` resets the connection parameters [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:20-27]().

### Application Instrumentation
Next.js instrumentation is used to capture request-level errors via `Sentry.captureRequestError` exported as `onRequestError` [apps/dashboard/src/instrumentation.ts:13-13]().

**Sources:** [apps/dashboard/src/components/modals/connect-transactions-modal.tsx:14-27](), [apps/dashboard/src/components/modals/select-bank-accounts.tsx:7-14](), [apps/dashboard/src/instrumentation.ts:1-13]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/src/__tests__/setup.ts](apps/api/src/__tests__/setup.ts)
- [apps/api/src/__tests__/trpc/reports.test.ts](apps/api/src/__tests__/trpc/reports.test.ts)
- [apps/api/src/mcp/tools/reports.ts](apps/api/src/mcp/tools/reports.ts)
- [apps/api/src/schemas/reports.ts](apps/api/src/schemas/reports.ts)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/src/components/metrics/cards/runway-card.tsx](apps/dashboard/src/components/metrics/cards/runway-card.tsx)
- [apps/dashboard/src/components/public-metric-view.tsx](apps/dashboard/src/components/public-metric-view.tsx)
- [apps/website/README.md](apps/website/README.md)
- [apps/website/src/app/docs/content/check-runway.mdx](apps/website/src/app/docs/content/check-runway.mdx)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docs/runway-burn-rate-analysis.md](docs/runway-burn-rate-analysis.md)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/drizzle.config.ts](packages/db/drizzle.config.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/queries/overview.ts](packages/db/src/queries/overview.ts)
- [packages/db/src/queries/reports.ts](packages/db/src/queries/reports.ts)
- [packages/db/src/test/calculations-e2e.test.ts](packages/db/src/test/calculations-e2e.test.ts)
- [packages/db/src/test/helpers/seed.ts](packages/db/src/test/helpers/seed.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/test/reports.test.ts](packages/db/src/test/reports.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [packages/insights/src/index.ts](packages/insights/src/index.ts)
- [turbo.json](turbo.json)

</details>



This document describes the testing approach, infrastructure, and patterns used in the Midday codebase. The testing strategy spans from simple unit tests to comprehensive E2E calculation validation, tRPC integration tests, and specialized evaluation scripts for AI-driven features.

## Test Infrastructure

The Midday monorepo uses **Bun's built-in test runner** (`bun:test`) as the primary testing framework across all packages and applications.

### Configuration
- **TurboRepo Integration**: The global `test` task is configured in `turbo.json`. It is set with `"cache": false` to ensure fresh execution and requires the `TEST_DATABASE_URL` environment variable for database-dependent tasks [turbo.json:74-77]().
- **Database Package**: The `@midday/db` package contains the most extensive test setup, including dedicated scripts for performance, integration, and "golden dataset" validation [packages/db/package.json:7-21]().
- **Test Database**: A dedicated PostgreSQL instance (typically on port 5433) is used for integration and E2E tests. The schema is synchronized using `drizzle-kit push` against a test-specific configuration `drizzle.config.test.ts` [packages/db/package.json:18]().

### CI/CD Integration
Tests are executed in GitHub Actions during both `staging` and `production` workflows.
- **Validation Job**: Runs linting, typechecking, and tests in parallel using a `pgvector` Docker service for database-dependent tests [.github/workflows/production.yml:57-103]().
- **E2E Smoke Tests**: After deployment, a specialized suite runs against the live production API to verify health and core connectivity by hitting the `/health` endpoint and running tests in `apps/api/src/__tests__/e2e/` [.github/workflows/production.yml:157-189]().

Sources: [turbo.json:74-77](), [packages/db/package.json:7-21](), [.github/workflows/production.yml:57-103](), [.github/workflows/production.yml:157-189]()

## Calculation and Report Testing

The most critical part of the testing strategy is the verification of financial reports (Revenue, Profit, Burn Rate, Runway). These tests ensure that the complex SQL logic in `packages/db/src/queries/reports.ts` handles currency conversion and tax correctly.

### E2E Calculation Suite
The file `packages/db/src/test/calculations-e2e.test.ts` performs full-system validation of financial logic.
- **Deterministic Seeding**: Uses a comprehensive seed utility (`seedAll`) to create a predictable environment with fixed UUIDs for teams (e.g., `TEAM_USD_ID`), categories, and transactions [packages/db/src/test/helpers/seed.ts:32-106]().
- **Time Freezing**: Uses `setSystemTime` to align the test execution window with `SEED_REFERENCE_DATE`, which is essential for "Runway" and "Burn Rate" calculations that look at trailing windows [packages/db/src/test/helpers/seed.ts:18-22](), [packages/db/src/test/calculations-e2e.test.ts:33-38]().
- **Multi-Currency Validation**: Tests verify that `resolvedAmount` correctly handles base currency matches versus exchange rate fallbacks. For example, verifying that a EUR transaction is converted via the `exchange_rates` table when calculating revenue for a USD-based team [packages/db/src/test/calculations-e2e.test.ts:62-85](), [packages/db/src/queries/reports.ts:154-166]().

### Calculation Flow Diagram
The following diagram illustrates how natural language financial requests are mapped to code entities during testing and production.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Calculate my monthly profit in USD'"]
    end

    subgraph "Code Entity Space"
        QueryFunc["getProfit() [packages/db/src/queries/reports.ts:185-189]"]
        Resolver["resolvedAmount() [packages/db/src/queries/reports.ts:154-166]"]
        DBTrans["transactions [packages/db/src/schema.ts:48]"]
        DBRates["exchangeRates [packages/db/src/schema.ts:41]"]
        DBCats["transactionCategories [packages/db/src/schema.ts:50]"]
    end

    UserReq --> QueryFunc
    QueryFunc --> Resolver
    QueryFunc --> DBCats
    Resolver --> DBTrans
    Resolver --> DBRates
```
Sources: [packages/db/src/test/calculations-e2e.test.ts:48-156](), [packages/db/src/test/helpers/seed.ts:18-106](), [packages/db/src/queries/reports.ts:154-166](), [packages/db/src/queries/reports.ts:185-189](), [packages/db/src/schema.ts:48](), [packages/db/src/schema.ts:41](), [packages/db/src/schema.ts:50]()

## API and tRPC Testing

The `apps/api` package utilizes a robust mocking strategy to test tRPC procedures and REST endpoints without requiring a full database connection for every unit test.

### Mocking Strategy
A centralized `setup.ts` file configures the environment and provides a `mockDb` object that simulates the Drizzle ORM interface [apps/api/src/__tests__/setup.ts:48-80]().
- **Environment Isolation**: Mocks all external service keys (Plaid, Stripe, Resend, Supabase) to prevent module-level initialization failures during test runs [apps/api/src/__tests__/setup.ts:5-45]().
- **Reusable Mocks**: Provides a `mocks` object containing `bun:test` mock functions for every major query (e.g., `getTransactions`, `createInvoice`, `getInvoiceRecurringById`) [apps/api/src/__tests__/setup.ts:89-175]().

### Report Tool Testing
Since the AI Assistant (MCP) and Dashboard rely on report data, the tools are tested to ensure they correctly map parameters to the underlying database queries. For example, `reports_revenue` schema validation ensures `from` and `to` dates are in ISO 8601 format [apps/api/src/schemas/reports.ts:3-18]().

Sources: [apps/api/src/__tests__/setup.ts:5-175](), [apps/api/src/schemas/reports.ts:3-18]()

## Specialized Testing Patterns

### Transaction Matching & Golden Datasets
The database package includes specialized tests for the transaction matching engine to ensure AI and rule-based categorization remain accurate:
- **Golden Dataset**: `test:golden` runs against a "source of truth" dataset to prevent regressions in matching logic [packages/db/package.json:14]().
- **Performance Testing**: `test:performance` ensures that matching logic scales with large transaction volumes [packages/db/package.json:12]().
- **Evaluations**: Scripts like `matching-eval-db.ts` and `eval-similar-transactions.ts` provide quantitative accuracy scores for categorization and similarity matching [packages/db/package.json:8-10]().

### Recurring Invoice Logic
The recurring invoice system involves complex date math for scheduling.
- **Next Occurrence**: Logic in `packages/db/src/queries/invoice-recurring.ts` calculates the `nextScheduledAt` date based on the provided frequency [packages/db/src/queries/invoice-recurring.ts:106-110]().
- **Testing**: Utilities in `packages/db/src/utils/invoice-recurring.ts` are verified to handle various frequencies (monthly, weekly, last day of month) to ensure invoices are generated on the correct cadence.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["'Create a monthly recurring invoice'"]
    end

    subgraph "Code Entity Space"
        CreateFunc["createInvoiceRecurring() [packages/db/src/queries/invoice-recurring.ts:159-163]"]
        Util["packages/db/src/utils/invoice-recurring.ts"]
        DBSchema["invoiceRecurring [packages/db/src/schema.ts:43]"]
    end

    UserAction --> CreateFunc
    CreateFunc --> Util
    CreateFunc --> DBSchema
```
Sources: [packages/db/package.json:8-15](), [packages/db/src/queries/invoice-recurring.ts:106-110](), [packages/db/src/utils/invoice-recurring.ts:1-37](), [packages/db/src/queries/invoice-recurring.ts:159-163](), [packages/db/src/schema.ts:43]()

## Summary of Test Commands

| Scope | Command | Description |
| :--- | :--- | :--- |
| **Global** | `turbo test` | Runs all tests in the monorepo across all apps and packages. |
| **Database** | `bun test:e2e` | Runs E2E calculation tests with a real PostgreSQL instance [packages/db/package.json:17](). |
| **Database** | `bun test:golden` | Validates transaction matching against the golden dataset [packages/db/package.json:14](). |
| **API** | `bun test` | Runs tRPC and schema tests with a mocked database [apps/api/src/__tests__/setup.ts:48](). |
| **Evaluations** | `bun eval:run` | Runs AI tool selection evaluations in the API [.github/workflows/production.yml:126](). |

Sources: [packages/db/package.json:4-21](), [.github/workflows/production.yml:91-126]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/staging.yml](.github/workflows/staging.yml)
- [apps/api/README.md](apps/api/README.md)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/rest/middleware/db.ts](apps/api/src/rest/middleware/db.ts)
- [apps/api/src/schemas/team.ts](apps/api/src/schemas/team.ts)
- [apps/api/src/trpc/routers/team.ts](apps/api/src/trpc/routers/team.ts)
- [apps/dashboard/README.md](apps/dashboard/README.md)
- [apps/dashboard/package.json](apps/dashboard/package.json)
- [apps/dashboard/src/app/[locale]/(app)/onboarding/page.tsx](apps/dashboard/src/app/[locale]/(app)/onboarding/page.tsx)
- [apps/dashboard/src/app/[locale]/(app)/teams/page.tsx](apps/dashboard/src/app/[locale]/(app)/teams/page.tsx)
- [apps/dashboard/src/components/assign-user.tsx](apps/dashboard/src/components/assign-user.tsx)
- [apps/dashboard/src/components/attachment-item.tsx](apps/dashboard/src/components/attachment-item.tsx)
- [apps/dashboard/src/components/category.tsx](apps/dashboard/src/components/category.tsx)
- [apps/dashboard/src/components/invoice/form-context.tsx](apps/dashboard/src/components/invoice/form-context.tsx)
- [apps/dashboard/src/components/invoice/form.tsx](apps/dashboard/src/components/invoice/form.tsx)
- [apps/dashboard/src/components/invoice/line-items.tsx](apps/dashboard/src/components/invoice/line-items.tsx)
- [apps/dashboard/src/components/invoice/meta.tsx](apps/dashboard/src/components/invoice/meta.tsx)
- [apps/dashboard/src/components/invoice/settings-menu.tsx](apps/dashboard/src/components/invoice/settings-menu.tsx)
- [apps/dashboard/src/components/invoice/submit-button.tsx](apps/dashboard/src/components/invoice/submit-button.tsx)
- [apps/dashboard/src/components/invoice/summary.tsx](apps/dashboard/src/components/invoice/summary.tsx)
- [apps/dashboard/src/components/note.tsx](apps/dashboard/src/components/note.tsx)
- [apps/dashboard/src/components/onboarding/onboarding-page.tsx](apps/dashboard/src/components/onboarding/onboarding-page.tsx)
- [apps/dashboard/src/components/onboarding/steps/create-team-step.tsx](apps/dashboard/src/components/onboarding/steps/create-team-step.tsx)
- [apps/dashboard/src/components/select-category.tsx](apps/dashboard/src/components/select-category.tsx)
- [apps/dashboard/src/components/select-company-type.tsx](apps/dashboard/src/components/select-company-type.tsx)
- [apps/dashboard/src/components/select-heard-about.tsx](apps/dashboard/src/components/select-heard-about.tsx)
- [apps/dashboard/src/components/tables/transactions/columns.tsx](apps/dashboard/src/components/tables/transactions/columns.tsx)
- [apps/dashboard/src/components/tables/transactions/data-table-header.tsx](apps/dashboard/src/components/tables/transactions/data-table-header.tsx)
- [apps/dashboard/src/components/tables/transactions/data-table.tsx](apps/dashboard/src/components/tables/transactions/data-table.tsx)
- [apps/dashboard/src/components/tables/transactions/loading.tsx](apps/dashboard/src/components/tables/transactions/loading.tsx)
- [apps/dashboard/src/components/transaction-attachments.tsx](apps/dashboard/src/components/transaction-attachments.tsx)
- [apps/dashboard/src/components/transaction-bank-account.tsx](apps/dashboard/src/components/transaction-bank-account.tsx)
- [apps/dashboard/src/components/transaction-details.tsx](apps/dashboard/src/components/transaction-details.tsx)
- [apps/dashboard/src/locales/en.ts](apps/dashboard/src/locales/en.ts)
- [apps/dashboard/src/locales/sv.ts](apps/dashboard/src/locales/sv.ts)
- [apps/dashboard/src/trpc/client.tsx](apps/dashboard/src/trpc/client.tsx)
- [apps/dashboard/src/trpc/query-client.ts](apps/dashboard/src/trpc/query-client.ts)
- [apps/dashboard/src/trpc/server.tsx](apps/dashboard/src/trpc/server.tsx)
- [apps/dashboard/src/utils/session.ts](apps/dashboard/src/utils/session.ts)
- [apps/website/README.md](apps/website/README.md)
- [apps/website/package.json](apps/website/package.json)
- [bun.lock](bun.lock)
- [docker-compose.test.yml](docker-compose.test.yml)
- [package.json](package.json)
- [packages/db/drizzle.config.test.ts](packages/db/drizzle.config.test.ts)
- [packages/db/migrations/0029_add_team_heard_about.sql](packages/db/migrations/0029_add_team_heard_about.sql)
- [packages/db/src/client.ts](packages/db/src/client.ts)
- [packages/db/src/queries/invoice-recurring.ts](packages/db/src/queries/invoice-recurring.ts)
- [packages/db/src/queries/teams.ts](packages/db/src/queries/teams.ts)
- [packages/db/src/replicas.ts](packages/db/src/replicas.ts)
- [packages/db/src/schema.ts](packages/db/src/schema.ts)
- [packages/db/src/test/invoice-recurring.test.ts](packages/db/src/test/invoice-recurring.test.ts)
- [packages/db/src/utils/invoice-recurring.ts](packages/db/src/utils/invoice-recurring.ts)
- [packages/email/package.json](packages/email/package.json)
- [packages/events/package.json](packages/events/package.json)
- [packages/invoice/src/templates/html/components/meta.tsx](packages/invoice/src/templates/html/components/meta.tsx)
- [packages/invoice/src/templates/html/index.tsx](packages/invoice/src/templates/html/index.tsx)
- [packages/invoice/src/templates/pdf/components/editor-content.tsx](packages/invoice/src/templates/pdf/components/editor-content.tsx)
- [packages/invoice/src/templates/pdf/components/meta.tsx](packages/invoice/src/templates/pdf/components/meta.tsx)
- [packages/invoice/src/templates/pdf/index.tsx](packages/invoice/src/templates/pdf/index.tsx)
- [packages/job-client/src/queues.ts](packages/job-client/src/queues.ts)
- [packages/jobs/package.json](packages/jobs/package.json)
- [packages/location/package.json](packages/location/package.json)
- [packages/supabase/package.json](packages/supabase/package.json)
- [packages/supabase/src/client/client.ts](packages/supabase/src/client/client.ts)
- [packages/supabase/src/client/middleware.ts](packages/supabase/src/client/middleware.ts)
- [packages/supabase/src/client/server.ts](packages/supabase/src/client/server.ts)
- [packages/supabase/src/mutations/index.ts](packages/supabase/src/mutations/index.ts)
- [packages/supabase/src/queries/cached-queries.ts](packages/supabase/src/queries/cached-queries.ts)
- [packages/supabase/src/queries/index.ts](packages/supabase/src/queries/index.ts)
- [packages/supabase/src/types/db.ts](packages/supabase/src/types/db.ts)
- [packages/supabase/src/utils/account-matching.ts](packages/supabase/src/utils/account-matching.ts)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/fetch-with-retry.ts](packages/trpc/src/fetch-with-retry.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/components/button.tsx](packages/ui/src/components/button.tsx)
- [packages/ui/src/components/combobox.tsx](packages/ui/src/components/combobox.tsx)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [turbo.json](turbo.json)

</details>



This glossary defines technical terms, domain concepts, and architectural patterns used within the Midday codebase. It serves as a reference for engineers to map business logic to implementation details.

## Domain Concepts

### Inbox
The **Inbox** is a central processing hub for documents (receipts, invoices) before they are associated with transactions. It supports multiple ingestion methods including email forwarding and direct uploads [packages/supabase/src/queries/index.ts:21-29]().
- **Inbox Account**: A connection to an external email provider (Gmail/Outlook) used to sync attachments [packages/supabase/src/queries/index.ts:23-28]().
- **Reference ID**: A unique identifier (often a hash or provider-specific ID) used to prevent duplicate processing of the same attachment [packages/supabase/src/queries/index.ts:31-39]().

### Transaction Categorization
The system uses AI to assign financial categories to transactions.
- **Category Slug**: A unique string identifier (e.g., `software`, `travel`) used for programmatic reference to categories [apps/dashboard/src/components/transaction-details.tsx:80-84]().
- **Suggested Match**: An AI-driven recommendation that links an inbox document to a bank transaction based on amount, date, and metadata [apps/dashboard/src/components/transaction-details.tsx:37-37]().

### Banking Integration
- **Bank Connection**: A link between Midday and a financial institution via providers like Plaid, Teller, or GoCardless [packages/supabase/src/mutations/index.ts:11-26]().
- **Reference ID (Banking)**: The external ID provided by the banking aggregator to track the session or account [packages/supabase/src/mutations/index.ts:21-21]().

## Infrastructure & System Names

### Workspace & Monorepo
Midday uses a monorepo structure managed by **TurboRepo** [package.json:9-13]().
- **`apps/dashboard`**: The main Next.js web application running on port 3001 [apps/dashboard/package.json:2-8]().
- **`apps/api`**: The Hono-based backend service [apps/api/package.json:2-2]().
- **`apps/website`**: The public-facing marketing site running on port 3000 [apps/website/package.json:2-8]().
- **`packages/ui`**: Shared React component library based on Radix UI and Tailwind CSS [packages/ui/package.json:2-2]().
- **`packages/supabase`**: Centralized database clients, migrations, and type definitions [packages/supabase/package.json:2-2]().

### Job System
Background tasks are orchestrated using **Trigger.dev** and **BullMQ**.
- **Trigger.dev**: Used for long-running workflows like transaction syncing and document extraction [packages/jobs/package.json:32-32]().
- **BullMQ**: Used for high-throughput queue processing [package.json:39-39]().

## Code Entity Mapping

### Natural Language to Code Entity Space
The following diagram maps high-level business concepts to their specific implementations in the codebase.

"Natural Language Space to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Bank Sync"]
        B["User Auth"]
        C["AI Assistant"]
        D["UI Components"]
    end

    subgraph "Code Entity Space"
        A --> BC["bank_connections (Table)"]
        A --> TBS["updateBankConnection (Mutation)"]
        
        B --> SUP["@midday/supabase (Package)"]
        B --> MID["middleware.ts (JWT/Session)"]
        
        C --> AIC["ai (Vercel AI SDK)"]
        C --> TRP["trpc.transactions.getById (Query)"]
        
        D --> UI["@midday/ui (Package)"]
        D --> ICONS["Icons (Component)"]
    end

    BC -.- "[packages/supabase/src/types/db.ts]()"
    TBS -.- "[packages/supabase/src/mutations/index.ts]()"
    MID -.- "[packages/supabase/src/client/middleware.ts]()"
    ICONS -.- "[packages/ui/src/components/icons.tsx]()"
```
**Sources:** [packages/supabase/src/types/db.ts:9-15](), [packages/supabase/src/mutations/index.ts:11-15](), [packages/supabase/src/client/middleware.ts:1-35]().

### Transaction State Flow
This diagram illustrates how a transaction is represented and updated across different layers of the application.

"Transaction State Flow"
```mermaid
sequenceDiagram
    participant UI as "TransactionDetails.tsx"
    participant TRPC as "@midday/trpc"
    participant RQ as "React Query Cache"
    participant DB as "PostgreSQL (Supabase)"

    UI->>RQ: useQuery(trpc.transactions.getById)
    RQ-->>UI: Return placeholderData (from list cache)
    UI->>TRPC: mutate(updateTransactionMutation)
    TRPC->>DB: UPDATE transactions SET category_slug = '...'
    DB-->>TRPC: Return updated row
    TRPC-->>RQ: invalidateQueries()
    RQ-->>UI: Re-render with fresh data
```
**Sources:** [apps/dashboard/src/components/transaction-details.tsx:43-74](), [apps/dashboard/src/components/transaction-details.tsx:187-196]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **tRPC** | Type-safe RPC framework used for client-server communication. | [apps/dashboard/src/trpc/client.tsx]() |
| **Drizzle** | TypeScript ORM used for database migrations and type-safe queries. | [packages/db/src/client.ts]() |
| **Hono** | Lightweight web framework used for the API service. | [apps/api/src/index.ts]() |
| **Zustand** | State management library used for client-side global state. | [apps/dashboard/package.json:90-90]() |
| **Nuqs** | Type-safe search params state management for Next.js. | [apps/dashboard/package.json:66-66]() |
| **Postgrest** | The underlying RESTful API for Supabase tables. | [packages/supabase/src/types/db.ts:12-14]() |
| **Virtualizer** | Used for high-performance rendering of large transaction lists. | [apps/dashboard/src/components/tables/transactions/data-table.tsx:13-13]() |

## Database Schema Highlights

### Core Tables
- **`users`**: Stores user profile information and their current `team_id` [packages/supabase/src/queries/index.ts:3-15]().
- **`teams`**: Represents a workspace; holds subscription status and plan details [packages/supabase/src/mutations/index.ts:36-48]().
- **`transactions`**: Primary ledger of all financial movements [apps/dashboard/src/components/transaction-details.tsx:154-167]().
- **`activities`**: Audit log of system events and user actions [packages/supabase/src/types/db.ts:87-100]().
- **`accounting_sync_records`**: Tracks the synchronization status between Midday and external accounting software (e.g., Xero, QuickBooks) [packages/supabase/src/types/db.ts:17-33]().

**Sources:**
- [apps/dashboard/package.json:1-103]()
- [packages/supabase/src/queries/index.ts:1-40]()
- [packages/supabase/src/mutations/index.ts:1-65]()
- [packages/supabase/src/types/db.ts:1-100]()
- [apps/dashboard/src/components/transaction-details.tsx:1-200]()
- [apps/dashboard/src/components/tables/transactions/data-table.tsx:1-200]()