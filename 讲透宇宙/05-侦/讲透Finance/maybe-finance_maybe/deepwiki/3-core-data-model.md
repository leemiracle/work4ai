<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 3 Core Data Model · fetched 2026-11-12 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/users/en.yml](config/locales/views/users/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/migrate/20241227142333_add_error_trace_to_syncs.rb](db/migrate/20241227142333_add_error_trace_to_syncs.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/users_controller_test.rb](test/controllers/users_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



This document covers the foundational data structures and relationships that form the core of the Maybe finance application. It focuses on the primary domain models, their polymorphic relationships, and the synchronization infrastructure that keeps data consistent across external integrations.

For information about specific financial entry types and transaction processing, see [Financial Entries System](#3.3). For external service integrations and data providers, see [Provider System Architecture](#7.1). For synchronization mechanisms and state management, see [Synchronization System](#3.2).

## Family as Aggregate Root

The `Family` model serves as the aggregate root that owns and organizes all financial data within the application. Every user, account, transaction, and financial entity belongs to a single family, providing clear data boundaries and multi-tenancy.

```mermaid
graph TB
    Family[Family<br/>id, name, currency, locale] 
    
    User[User<br/>family_id, email, role]
    Account[Account<br/>family_id, accountable_type]
    Category[Category<br/>family_id, name, classification]
    Tag[Tag<br/>family_id, name, color]
    Merchant[Merchant<br/>family_id, name]
    Budget[Budget<br/>family_id, start_date, end_date]
    Rule[Rule<br/>family_id, resource_type]
    Import[Import<br/>family_id, type, status]
    PlaidItem[PlaidItem<br/>family_id, access_token]
    
    Family ||--o{ User : "has_many"
    Family ||--o{ Account : "has_many"
    Family ||--o{ Category : "has_many"
    Family ||--o{ Tag : "has_many"
    Family ||--o{ Merchant : "has_many"
    Family ||--o{ Budget : "has_many"
    Family ||--o{ Rule : "has_many"
    Family ||--o{ Import : "has_many"
    Family ||--o{ PlaidItem : "has_many"
```

**Family Core Attributes and Responsibilities**

| Attribute | Purpose | Default |
|-----------|---------|---------|
| `currency` | Base currency for financial calculations | "USD" |
| `locale` | Localization and formatting preferences | "en" |
| `date_format` | Date display format for the family | "%m-%d-%Y" |
| `country` | Country for regulatory and feature customization | "US" |
| `timezone` | Time zone for date/time calculations | nil |
| `auto_sync_on_login` | Whether to automatically sync data when users log in | true |

The Family model includes several key behaviors for managing financial data aggregation and cache invalidation. The `build_cache_key` method [app/models/family.rb:95-106]() creates cache keys that automatically invalidate when account data changes, ensuring consistent financial reporting across the application.

**Sources:** [db/schema.rb:242-257](), [app/models/family.rb:1-119]()

## Account Polymorphism System

The Account model uses Rails' `delegated_type` pattern to support multiple account types while maintaining a unified interface. This design allows different account types to have specialized attributes while sharing common financial behaviors.

```mermaid
graph TB
    Account[Account<br/>id, family_id, accountable_type, accountable_id]
    
    subgraph "Asset Account Types"
        Depository[Depository<br/>locked_attributes]
        Investment[Investment<br/>locked_attributes]
        Property[Property<br/>year_built, area_value]
        Vehicle[Vehicle<br/>year, make, model, mileage_value]
        Crypto[Crypto<br/>locked_attributes]
        OtherAsset[OtherAsset<br/>locked_attributes]
    end
    
    subgraph "Liability Account Types"
        CreditCard[CreditCard<br/>available_credit, apr, annual_fee]
        Loan[Loan<br/>interest_rate, term_months]
        OtherLiability[OtherLiability<br/>locked_attributes]
    end
    
    Entry[Entry<br/>account_id, entryable_type]
    Balance[Balance<br/>account_id, date, balance]
    Holding[Holding<br/>account_id, security_id, qty]
    
    Account ||--|| Depository : "accountable"
    Account ||--|| Investment : "accountable"
    Account ||--|| Property : "accountable"
    Account ||--|| Vehicle : "accountable"
    Account ||--|| Crypto : "accountable"
    Account ||--|| OtherAsset : "accountable"
    Account ||--|| CreditCard : "accountable"
    Account ||--|| Loan : "accountable"
    Account ||--|| OtherLiability : "accountable"
    
    Account ||--o{ Entry : "has_many"
    Account ||--o{ Balance : "has_many"
    Account ||--o{ Holding : "has_many"
```

**Account State Machine**

Accounts use the AASM gem to manage their lifecycle states:

| State | Description | Transitions |
|-------|-------------|-------------|
| `active` | Normal operational state (initial) | → `disabled`, `pending_deletion` |
| `draft` | Newly created, not yet activated | → `active`, `disabled` |
| `disabled` | Temporarily deactivated | → `active`, `pending_deletion` |
| `pending_deletion` | Scheduled for background deletion | Terminal state |

The Account model includes a virtual `classification` column [db/schema.rb:32]() that automatically categorizes accounts as either "asset" or "liability" based on their `accountable_type`. This classification drives balance sheet calculations and financial reporting.

**Account Balance Types**

The `balance_type` method [app/models/account.rb:151-162]() categorizes accounts by their balance composition:

- **Cash**: Liquid accounts (Depository, CreditCard)
- **Non-cash**: Illiquid accounts (Property, Vehicle, OtherAsset, Loan, OtherLiability)  
- **Investment**: Mixed liquidity (Investment, Crypto) - includes both cash balances and holdings

**Sources:** [db/schema.rb:22-48](), [app/models/account.rb:1-163](), [app/models/account.rb:29]()

## Entry Polymorphism for Financial Events

The Entry model serves as a unified interface for all financial events within an account. Using polymorphic associations, it can represent transactions, trades, valuations, and other financial activities while maintaining consistent data access patterns.

```mermaid
graph TB
    Account[Account<br/>id, family_id, balance]
    Entry[Entry<br/>id, account_id, entryable_type, entryable_id, amount, date, name]
    
    subgraph "Entry Types"
        Transaction[Transaction<br/>category_id, merchant_id, kind]
        Trade[Trade<br/>security_id, qty, price, currency]
        Valuation[Valuation<br/>kind: reconciliation]
    end
    
    Category[Category<br/>family_id, name, classification]
    Merchant[Merchant<br/>family_id, name]
    Security[Security<br/>ticker, name, exchange_operating_mic]
    Import[Import<br/>family_id, type, status]
    
    Account ||--o{ Entry : "has_many"
    Entry ||--|| Transaction : "entryable"
    Entry ||--|| Trade : "entryable"
    Entry ||--|| Valuation : "entryable"
    
    Transaction }o--|| Category : "belongs_to"
    Transaction }o--|| Merchant : "belongs_to"
    Trade }o--|| Security : "belongs_to"
    Entry }o--|| Import : "belongs_to"
```

**Entry Common Attributes**

| Attribute | Purpose | Constraints |
|-----------|---------|-------------|
| `amount` | Financial amount (precision: 19, scale: 4) | Required |
| `currency` | Currency code for the entry | Inherited from account if not set |
| `date` | Date of the financial event | Required |
| `name` | Description or label for the entry | Required |
| `excluded` | Whether to exclude from calculations | Default: false |
| `notes` | Additional details or metadata | Optional |

The Entry model includes specialized query scopes and associations based on entry type:

```ruby
# Accessing entries by type through account
account.transactions  # through entries where entryable_type = "Transaction"
account.trades        # through entries where entryable_type = "Trade"  
account.valuations    # through entries where entryable_type = "Valuation"
```

**Import Integration**

Entries can be associated with Import records [db/schema.rb:217](), allowing bulk operations and rollback functionality. The `import_id` foreign key enables tracking which entries were created through CSV imports or external data synchronization.

**Sources:** [db/schema.rb:207-228](), [app/models/account.rb:10-13]()

## Synchronization Infrastructure

The synchronization system provides a hierarchical state machine for managing data consistency across external integrations and background processing. It uses the Syncable concern to provide uniform sync behavior across different domain models.

```mermaid
graph TB
    Sync[Sync<br/>id, syncable_type, syncable_id, status, parent_id]
    
    subgraph "Syncable Models"
        Family[Family<br/>includes Syncable]
        Account[Account<br/>includes Syncable]
        PlaidItem[PlaidItem<br/>includes Syncable]
    end
    
    subgraph "Sync States"
        Pending[pending<br/>initial state]
        Syncing[syncing<br/>work in progress]  
        Completed[completed<br/>success]
        Failed[failed<br/>error occurred]
        Stale[stale<br/>timed out]
    end
    
    SyncJob[SyncJob<br/>background worker]
    
    Sync ||--|| Family : "syncable"
    Sync ||--|| Account : "syncable"
    Sync ||--|| PlaidItem : "syncable"
    Sync ||--o| Sync : "parent (hierarchical)"
    
    Pending --> Syncing : "start!"
    Syncing --> Completed : "complete!"
    Syncing --> Failed : "fail!"
    Pending --> Stale : "mark_stale!"
    Syncing --> Stale : "mark_stale!"
    
    SyncJob --> Sync : "processes"
```

**Sync State Transitions**

The Sync model uses AASM to manage state transitions [app/models/sync.rb:27-52]():

| Event | From States | To State | Purpose |
|-------|-------------|----------|---------|
| `start` | pending | syncing | Begin synchronization work |
| `complete` | syncing | completed | Mark successful completion |
| `fail` | syncing | failed | Mark error condition |
| `mark_stale` | pending, syncing | stale | Handle timeout/abandonment |

**Hierarchical Sync Management**

The sync system supports parent-child relationships [app/models/sync.rb:15-16]() where parent syncs wait for all children to complete before finalizing. This enables complex multi-step synchronization workflows:

1. Family sync creates PlaidItem child syncs
2. PlaidItem sync creates Account child syncs
3. Child completion propagates success/failure up the hierarchy

**Sync Window Management**

Syncs can specify date windows [db/schema.rb:680-681]() to limit the scope of data synchronization. The `expand_window_if_needed` method [app/models/sync.rb:107-127]() allows pending syncs to widen their date range when new sync requests overlap.

**Syncable Interface**

The Syncable concern [app/models/concerns/syncable.rb]() provides a uniform interface across models:

- `sync_later(parent_sync:, window_start_date:, window_end_date:)` - Schedule background sync
- `perform_sync(sync)` - Execute synchronization logic
- `perform_post_sync` - Cleanup and notification after sync completion

**Sources:** [db/schema.rb:667-685](), [app/models/sync.rb:1-197](), [app/models/concerns/syncable.rb:1-73]()

## Database Schema Overview

The application uses PostgreSQL with UUIDs as primary keys and several custom enum types. The schema includes sophisticated indexing for performance and data integrity constraints.

```mermaid
erDiagram
    families {
        uuid id PK
        string name
        string currency
        string locale
        string date_format
        timestamp latest_sync_completed_at
    }
    
    users {
        uuid id PK
        uuid family_id FK
        string email
        string role
        boolean active
    }
    
    accounts {
        uuid id PK
        uuid family_id FK
        string accountable_type
        uuid accountable_id FK
        decimal balance
        string currency
        string classification
        string status
    }
    
    entries {
        uuid id PK
        uuid account_id FK
        string entryable_type
        uuid entryable_id FK
        decimal amount
        date date
        string name
        boolean excluded
    }
    
    syncs {
        uuid id PK
        string syncable_type
        uuid syncable_id FK
        uuid parent_id FK
        string status
        date window_start_date
        date window_end_date
    }
    
    families ||--o{ users : ""
    families ||--o{ accounts : ""
    accounts ||--o{ entries : ""
    families ||--o{ syncs : ""
    accounts ||--o{ syncs : ""
    syncs ||--o| syncs : "parent"
```

**Key Schema Features**

- **UUID Primary Keys**: All tables use UUIDs for globally unique identifiers
- **PostgreSQL Extensions**: Enables `pgcrypto` for UUID generation and `plpgsql` for stored procedures
- **Custom Enums**: `account_status` enum for standardized status values [db/schema.rb:20]()
- **Polymorphic Indexes**: Optimized indexes for polymorphic associations [db/schema.rb:38-39]()
- **Precision Decimals**: Financial amounts use `precision: 19, scale: 4` for accuracy

**Virtual Columns**

The schema includes computed columns like the `classification` virtual column [db/schema.rb:32]() that automatically categorizes accounts based on their type, improving query performance for financial reporting.

**Sources:** [db/schema.rb:13-851]()

---

