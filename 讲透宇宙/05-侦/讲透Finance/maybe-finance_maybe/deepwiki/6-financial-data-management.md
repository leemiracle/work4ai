<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 6 Financial Data Management · fetched 2026-11-12 -->

# Financial Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/transactions_controller.rb](app/controllers/transactions_controller.rb)
- [app/javascript/controllers/bulk_select_controller.js](app/javascript/controllers/bulk_select_controller.js)
- [app/models/account.rb](app/models/account.rb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/transactions/_selection_bar.html.erb](app/views/transactions/_selection_bar.html.erb)
- [app/views/transactions/index.html.erb](app/views/transactions/index.html.erb)
- [app/views/transactions/show.html.erb](app/views/transactions/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/transactions/en.yml](config/locales/views/transactions/en.yml)
- [config/routes.rb](config/routes.rb)
- [db/schema.rb](db/schema.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/transactions_controller_test.rb](test/controllers/transactions_controller_test.rb)

</details>



## Purpose and Scope

This document covers the core financial data management systems within the Maybe finance application, including account management, transaction processing, and financial data operations. It provides an overview of how financial entities are modeled, stored, and manipulated within the system.

For detailed information about specific subsystems, see:
- Account management operations: [Account Management](#6.1)
- Transaction creation and processing: [Transaction Processing](#6.2)  
- Balance calculations and reconciliation: [Valuations and Balance Reconciliation](#6.3)
- CSV data import workflows: [Data Import System](#6.4)
- Bank connectivity via Plaid: [Plaid Integration](#6.5)

## Core Financial Data Architecture

The financial data management system is built around a hierarchical structure with `Family` as the aggregate root. All financial data belongs to a family and is organized through polymorphic account and entry systems.

### Financial Data Entity Hierarchy

```mermaid
graph TD
    Family["Family<br/>(Aggregate Root)"]
    Account["Account<br/>(Polymorphic)"]
    Entry["Entry<br/>(Polymorphic)"]
    
    subgraph "Account Types"
        Depository["Depository"]
        Investment["Investment"] 
        Property["Property"]
        CreditCard["CreditCard"]
        Loan["Loan"]
        OtherAsset["OtherAsset"]
        OtherLiability["OtherLiability"]
        Vehicle["Vehicle"]
        Crypto["Crypto"]
    end
    
    subgraph "Entry Types"
        Transaction["Transaction"]
        Trade["Trade"]
        Valuation["Valuation"]
    end
    
    subgraph "Supporting Data"
        Balance["Balance"]
        Holding["Holding"]
        Category["Category"]
        Tag["Tag"]
        Merchant["Merchant"]
    end
    
    Family -->|"has_many"| Account
    Family -->|"has_many"| Category
    Family -->|"has_many"| Tag
    Family -->|"has_many"| Merchant
    
    Account -->|"accountable"| Depository
    Account -->|"accountable"| Investment
    Account -->|"accountable"| Property
    Account -->|"accountable"| CreditCard
    Account -->|"accountable"| Loan
    Account -->|"accountable"| OtherAsset
    Account -->|"accountable"| OtherLiability
    Account -->|"accountable"| Vehicle
    Account -->|"accountable"| Crypto
    
    Account -->|"has_many"| Entry
    Account -->|"has_many"| Balance
    Account -->|"has_many"| Holding
    
    Entry -->|"entryable"| Transaction
    Entry -->|"entryable"| Trade
    Entry -->|"entryable"| Valuation
    
    Transaction -->|"belongs_to"| Category
    Transaction -->|"belongs_to"| Merchant
    Transaction -->|"has_many"| Tag
```

**Sources:** [db/schema.rb:242-257](), [db/schema.rb:22-48](), [db/schema.rb:207-228](), [app/models/account.rb:6-32]()

### Account Polymorphism and State Management

The `Account` model uses Rails' delegated types pattern to support different account types while maintaining a unified interface. Each account has a status managed through an AASM state machine.

```mermaid
stateDiagram-v2
    [*] --> active : initialize
    active --> draft : activate
    draft --> active : activate
    active --> disabled : disable
    disabled --> active : enable
    draft --> disabled : disable
    active --> pending_deletion : mark_for_deletion
    disabled --> pending_deletion : mark_for_deletion
    draft --> pending_deletion : mark_for_deletion
    pending_deletion --> [*] : destroy
```

**Account State Machine Methods:**
- `activate!` - transitions from draft/disabled to active
- `disable!` - transitions to disabled state  
- `enable!` - reactivates disabled account
- `mark_for_deletion!` - prepares account for background deletion
- `destroy_later` - schedules asynchronous deletion via `DestroyJob`

**Sources:** [app/models/account.rb:34-55](), [app/models/account.rb:91-104]()

## Data Access Patterns

### Account and Transaction Controllers

The system provides RESTful interfaces for financial data management through dedicated controllers that handle CRUD operations, search, and bulk operations.

```mermaid
graph LR
    subgraph "HTTP Layer"
        AccountsController["AccountsController"]
        TransactionsController["TransactionsController"]
    end
    
    subgraph "Model Layer"
        Account["Account"]
        Entry["Entry"]
        Transaction["Transaction"]
        Search["Transaction::Search"]
    end
    
    subgraph "Background Jobs"
        SyncJob["SyncJob"]
        DestroyJob["DestroyJob"]
    end
    
    AccountsController -->|"find, sync, destroy"| Account
    TransactionsController -->|"create, update, search"| Entry
    TransactionsController -->|"filter, paginate"| Search
    
    Account -->|"sync_later"| SyncJob
    Account -->|"destroy_later"| DestroyJob
    
    Entry -->|"has_one"| Transaction
    Entry -->|"sync_account_later"| SyncJob
```

**Key Controller Actions:**
- `AccountsController#show` - displays account details with activity feed
- `AccountsController#sync` - triggers account synchronization
- `TransactionsController#index` - searchable, paginated transaction list
- `TransactionsController#create` - creates new transaction entries
- `TransactionsController#clear_filter` - manages search filter state

**Sources:** [app/controllers/accounts_controller.rb:12-21](), [app/controllers/accounts_controller.rb:23-29](), [app/controllers/transactions_controller.rb:12-25](), [app/controllers/transactions_controller.rb:56-74]()

### Search and Filtering System

Transaction search is handled by a dedicated `Transaction::Search` class that builds complex queries with multiple filter types and provides summary totals.

```mermaid
graph TD
    SearchParams["Search Parameters"]
    TransactionSearch["Transaction::Search"]
    BaseScope["Base Query Scope"]
    FilteredScope["Filtered Scope"]
    Totals["Search Totals"]
    
    SearchParams -->|"filters hash"| TransactionSearch
    TransactionSearch -->|"transactions_scope"| BaseScope
    BaseScope -->|"apply filters"| FilteredScope
    TransactionSearch -->|"totals"| Totals
    
    subgraph "Available Filters"
        DateRange["start_date, end_date"]
        AccountFilter["accounts, account_ids"]
        CategoryFilter["categories"]
        MerchantFilter["merchants"]
        TagFilter["tags"]
        TypeFilter["types (income/expense/transfer)"]
        AmountFilter["amount, amount_operator"]
        TextSearch["search (name matching)"]
    end
    
    FilteredScope -->|"includes associations"| SearchResults["Paginated Results"]
```

**Search Features:**
- Date range filtering with default 30-day window
- Multi-select filters for accounts, categories, merchants, tags
- Amount filtering with operators (equal, greater than, less than)
- Text search across transaction names
- Filter state persistence in session
- Bulk selection and operations

**Sources:** [app/controllers/transactions_controller.rb:144-163](), [app/controllers/transactions_controller.rb:27-54](), [app/controllers/transactions_controller.rb:165-183]()

## User Interface Integration

### Account Management Interface

The account management interface provides both list and detail views with real-time balance tracking and activity feeds.

```mermaid
graph TD
    AccountsIndex["accounts/index.html.erb"]
    AccountShow["accounts/show.html.erb"]
    AccountPage["UI::AccountPage"]
    ActivityFeed["Account::ActivityFeedData"]
    
    AccountsIndex -->|"renders"| ManualAccounts["Manual Accounts List"]
    AccountsIndex -->|"renders"| PlaidItems["Connected Bank Items"]
    
    AccountShow -->|"uses"| AccountPage
    AccountPage -->|"with_activity_feed"| ActivityFeed
    
    subgraph "Account Detail Features"
        ChartView["Balance/Holdings Charts"]
        EntryList["Paginated Entry List"]
        SearchBox["Transaction Search"]
        SyncButton["Manual Sync Trigger"]
        Sparkline["Balance Trend Sparkline"]
    end
    
    AccountPage --> ChartView
    AccountPage --> EntryList
    AccountPage --> SearchBox
    AccountPage --> SyncButton
    AccountPage --> Sparkline
```

**Interface Components:**
- Account list with manual and connected account sections
- Account detail page with tabbed interface
- Real-time balance charts and sparklines
- Searchable transaction activity feed
- Manual sync triggers for connected accounts

**Sources:** [app/views/accounts/index.html.erb:1-28](), [app/views/accounts/show.html.erb:1-8](), [app/controllers/accounts_controller.rb:12-21]()

### Transaction Management Interface

The transaction interface supports both individual and bulk operations with advanced filtering and search capabilities.

```mermaid
graph LR
    TransactionsIndex["transactions/index.html.erb"]
    BulkSelect["bulk_select_controller.js"]
    SelectionBar["Selection Bar"]
    
    subgraph "Transaction Operations"
        NewTransaction["New Transaction Form"]
        EditTransaction["Edit Transaction Drawer"]
        BulkEdit["Bulk Edit Operations"]
        BulkDelete["Bulk Delete Operations"]
        FilterControls["Advanced Search Filters"]
    end
    
    TransactionsIndex -->|"data-controller"| BulkSelect
    BulkSelect -->|"shows/hides"| SelectionBar
    
    SelectionBar -->|"links to"| BulkEdit
    SelectionBar -->|"submits to"| BulkDelete
    
    TransactionsIndex --> NewTransaction
    TransactionsIndex --> EditTransaction
    TransactionsIndex --> FilterControls
```

**Bulk Operation Features:**
- Multi-select checkboxes with page-level selection
- Floating selection bar with operation counts
- Bulk edit drawer for mass updates
- Bulk delete with confirmation dialogs
- Selection state management via Stimulus controller

**Sources:** [app/views/transactions/index.html.erb:48-96](), [app/javascript/controllers/bulk_select_controller.js:34-44](), [app/views/transactions/_selection_bar.html.erb:1-23]()

## Database Schema Overview

The financial data is stored across several interconnected tables with careful attention to data integrity and performance optimization.

| Table | Primary Key | Purpose | Key Relationships |
|-------|-------------|---------|-------------------|
| `families` | uuid | Aggregate root for all financial data | Root entity |
| `accounts` | uuid | Polymorphic account container | `belongs_to :family`, `delegated_type :accountable` |
| `entries` | uuid | Base financial event record | `belongs_to :account`, `delegated_type :entryable` |
| `transactions` | uuid | Income/expense specific data | `has_one :entry, as: :entryable` |
| `balances` | uuid | Point-in-time account balances | `belongs_to :account` |
| `holdings` | uuid | Investment position data | `belongs_to :account, :security` |
| `categories` | uuid | Transaction categorization | `belongs_to :family` |
| `tags` | uuid | Transaction tagging system | `belongs_to :family` |
| `merchants` | uuid | Transaction merchant data | `belongs_to :family` |

**Key Database Features:**
- UUID primary keys for all tables
- Polymorphic associations via `accountable_type`/`accountable_id`
- Monetization support with `precision: 19, scale: 4`
- Comprehensive indexing for performance
- Foreign key constraints for data integrity

**Sources:** [db/schema.rb:22-48](), [db/schema.rb:207-228](), [db/schema.rb:730-740](), [db/schema.rb:110-121]()

---

