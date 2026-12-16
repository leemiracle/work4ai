<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 2 Applications · fetched 2026-11-17 -->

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

