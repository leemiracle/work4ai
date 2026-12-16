<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · page 6 Glossary · fetched 2026-11-12 -->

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