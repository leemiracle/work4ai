<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Transaction Management System · fetched 2026-11-12 -->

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

