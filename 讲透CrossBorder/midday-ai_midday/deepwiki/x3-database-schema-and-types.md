<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Database Schema and Types · fetched 2026-11-17 -->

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

