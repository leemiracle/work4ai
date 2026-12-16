<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 5 Financial Management Features · fetched 2026-11-12 -->

# Financial Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/DS/segmented_control.rb](app/components/DS/segmented_control.rb)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/javascript/controllers/budget_filter_controller.js](app/javascript/controllers/budget_filter_controller.js)
- [app/models/account.rb](app/models/account.rb)
- [app/models/budget.rb](app/models/budget.rb)
- [app/models/budget/rollover_calculator.rb](app/models/budget/rollover_calculator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/api/v1/budget_categories/_budget_category.json.jbuilder](app/views/api/v1/budget_categories/_budget_category.json.jbuilder)
- [app/views/budget_categories/_budget_category.html.erb](app/views/budget_categories/_budget_category.html.erb)
- [app/views/budget_categories/show.html.erb](app/views/budget_categories/show.html.erb)
- [app/views/budgets/_budget_categories.html.erb](app/views/budgets/_budget_categories.html.erb)
- [app/views/budgets/_budget_tabs.html.erb](app/views/budgets/_budget_tabs.html.erb)
- [app/views/budgets/_category_group.html.erb](app/views/budgets/_category_group.html.erb)
- [app/views/budgets/_category_section.html.erb](app/views/budgets/_category_section.html.erb)
- [app/views/budgets/show.html.erb](app/views/budgets/show.html.erb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/budgets/ca.yml](config/locales/views/budgets/ca.yml)
- [config/locales/views/budgets/de.yml](config/locales/views/budgets/de.yml)
- [config/routes.rb](config/routes.rb)
- [db/schema.rb](db/schema.rb)
- [test/components/DS/segmented_control_test.rb](test/components/DS/segmented_control_test.rb)
- [test/components/previews/segmented_control_component_preview.rb](test/components/previews/segmented_control_component_preview.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/budget_test.rb](test/models/budget_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)

</details>



This page provides a high-level overview of the core financial management capabilities within Sure, focusing on the essential domain models, workflows, and user-facing features that enable comprehensive personal finance management. It covers tracking and managing accounts, transactions, investment trades, budgets, imports, categories, recurring transactions, and financial goals.

For deeper dives into each feature area, links to child wiki pages are included after each section. For external data synchronization details, see [Provider Synchronization](#6). For AI-powered automation and categorization, see [Automation & Intelligence](#7).

---

## Core Domain Model

Sure organizes all financial data around a **Family-centric** model (`Family`), which serves as the top-level aggregation unit for users, accounts, transactions, and budgets [app/models/family.rb:1-55](). The key domain entities tied to financial management include:

- **Accounts** — Containers for financial positions, implemented as a polymorphic `Account` model delegating to specialized `accountable` types (Depository, Investment, Credit Card, etc.) [app/models/account.rb:1-98]().
- **Entries** — The universal transaction record, polymorphically representing different `entryable` types like transactions, trades, and valuations [app/models/account.rb:21-24]().
- **Categories** — Hierarchical classifications for grouping income and expenditures [app/models/family.rb:49]().
- **Merchants** — Entities representing payees or vendors, implemented via `FamilyMerchant` [app/models/family.rb:50]().
- **Tags** — Custom labels for flexible transaction organization [app/models/family.rb:48]().
- **Budgets** — Monthly plans broken down by category, supporting allocation and tracking [app/models/family.rb:52-53]().
- **Goals** — Financial objectives linked to accounts with progress tracking and saving pledges [app/models/family.rb:55]().
- **Insights** — AI-generated financial analysis and alerts [app/models/family.rb:119]().

### Entity Relationship Diagram: Natural Language ⇔ Code Entity Mapping

```mermaid
graph TB
    Family["Family (Model)"]
    
    subgraph "Account Domain"
        Account["Account (Model)<br/>(polymorphic container)"]
        Accountable["Accountable (Delegated Types)<br/>Depository, Investment, CreditCard, etc."]
    end
    
    subgraph "Entry Domain"
        Entry["Entry (Model)"]
        Transaction["Transaction (Entryable)"]
        Trade["Trade (Entryable)"]
        Valuation["Valuation (Entryable)"]
        Balance["Balance (Model)"]
        Holding["Holding (Model)"]
    end
    
    subgraph "Organization Domain"
        Category["Category (Model)"]
        Merchant["FamilyMerchant (Model)"]
        Tag["Tag (Model)"]
    end
    
    subgraph "Budget Domain"
        Budget["Budget (Model)"]
        BudgetCategory["BudgetCategory (Model)"]
    end

    subgraph "Goals Domain"
        Goal["Goal (Model)"]
        GoalPledge["GoalPledge (Model)"]
    end
    
    Family -->|"has_many"| Account
    Family -->|"has_many"| Category
    Family -->|"has_many"| Merchant
    Family -->|"has_many"| Tag
    Family -->|"has_many"| Budget
    Family -->|"has_many"| Goal
    Family -->|"has_many"| Insight["Insight (Model)"]
    
    Account -->|"delegated_type"| Accountable
    Account -->|"has_many"| Entry
    Account -->|"has_many"| Balance
    Account -->|"has_many"| Holding
    
    Entry -->|"entryable_type"| Transaction
    Entry -->|"entryable_type"| Trade
    Entry -->|"entryable_type"| Valuation
    
    Transaction -->|"belongs_to"| Category
    Transaction -->|"belongs_to"| Merchant
    Transaction -->|"has_many"| Tag
    
    Budget -->|"has_many"| BudgetCategory
    BudgetCategory -->|"belongs_to"| Category

    Goal -->|"has_many"| GoalPledge
```

**Sources:** [app/models/family.rb:32-55](), [app/models/family.rb:119](), [app/models/account.rb:18-30](), [app/models/account.rb:98]()

---

## Account Types & Polymorphism

The `Account` model acts as a polymorphic container via Rails' delegated types where each `accountable` type (e.g., `Depository`, `Investment`, `CreditCard`) encapsulates specific logic and data relevant to that category [app/models/account.rb:98-140]().

### Account Types Summary

| Accountable Type | Classification | Example Subtypes | Key Attributes / Notes |
|------------------|----------------|------------------|-----------------------|
| `Depository`     | Asset          | checking, savings | Standard cash account [app/models/depository.rb:1-5]() |
| `Investment`     | Asset          | 401k, brokerage   | Tracks `cash_balance` distinct from `balance` [app/models/account.rb:40]() |
| `Crypto`         | Asset          | wallets, exchanges| Multi-currency support [app/models/account.rb:108]() |
| `Property`       | Asset          | primary_residence | Physical asset tracking [app/models/account.rb:98]() |
| `Vehicle`        | Asset          | car, motorcycle  | Basic asset attributes [app/models/account.rb:98]() |
| `CreditCard`     | Liability      | general          | Liability classification [app/models/account.rb:42]() |
| `Loan`           | Liability      | mortgage, auto   | Standard loan logic [config/locales/views/accounts/en.yml:152]() |

Account state is managed via a state machine (`AASM`) with states: `active` (initial), `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164](). Users can also share accounts with specific permissions (`read_only`, `read_write`, `full_control`) using the `AccountShare` model [db/schema.rb:34-46]().

For comprehensive details on account creation, syncing, sharing, and lifecycle management, see [Account Management](#5.1).

**Sources:** [app/models/account.rb:40-42](), [app/models/account.rb:98-164](), [db/schema.rb:34-46]()

---

## Entry System

The `Entry` model serves as the universal financial record associating an `Account` with polymorphic `entryable` types representing different financial events [app/models/account.rb:21-24]().

### Entry Types & Key Attributes

| Entry Type   | Description           | Important Fields / Associations                              | Controller |
|--------------|-----------------------|--------------------------------------------------------------|------------|
| `Transaction`| Income/Expense records | `category_id`, `merchant_id`, `tags`, `attachments`          | `TransactionsController` |
| `Trade`      | Investment trades     | `security_id`, quantity, price                               | `TradesController` |
| `Valuation`  | Snapshot of balances  | Value at a specific date                                     | `ValuationsController` |

### Entry Type Association Diagram

```mermaid
graph LR
    Entry["Entry (Model)"]
    
    Transaction["Transaction (Entryable)"]
    Trade["Trade (Entryable)"]
    Valuation["Valuation (Entryable)"]
    
    Entry -->|"entryable_type: Transaction"| Transaction
    Entry -->|"entryable_type: Trade"| Trade
    Entry -->|"entryable_type: Valuation"| Valuation
    
    Transaction -->|"Attributes"| CategoryField["category_id, merchant_id, tags, attachments"]
    Trade -->|"Attributes"| TradeField["security_id, qty, price"]
```

For detailed functionality on transaction CRUD, filtering, duplicate detection, and transfer matching, refer to [Transaction Management](#5.2). For investment-oriented trade creation and holding tracking, see [Investment Trades & Holdings](#5.3).

**Sources:** [app/models/account.rb:21-24](), [app/controllers/accounts_controller.rb:75-129](), [db/schema.rb:107-130]()

---

## User Workflows

### Account Creation Workflow

Users can add accounts manually or via provider-linked integrations. On manual creation, the `Account.create_and_sync` method initializes the account with opening balance logic and an opening anchor valuation [app/models/account.rb:172-180]().

Accounts linked to providers (e.g., Plaid, SimpleFin, Mercury, Questrade, Wise, Coinbase, etc.) receive syncing via their associated provider items asynchronously [app/controllers/accounts_controller.rb:131-144](). The `AccountsController#index` handles listing accounts grouped by their respective providers [app/controllers/accounts_controller.rb:8-56]().

High-Level Account Creation Flow:

```mermaid
graph TD
    Start["User initiates account creation"]
    ShowForm["GET /accounts/new<br/>AccountsController#new"]
    ManualCreate["Manual Account Creation<br/>Account.create_and_sync"]
    ProviderLink["Provider Linked Account<br/>Provider Integration"]
    SyncLater["Async Sync with Provider or Balance Materialization"]

    Start --> ShowForm
    ShowForm --> ManualCreate
    ShowForm --> ProviderLink
    ManualCreate --> SyncLater
    ProviderLink --> SyncLater
```

For end-to-end details on account creation, linking, and lifecycle handling, see [Account Management](#5.1).

**Sources:** [app/controllers/accounts_controller.rb:8-56](), [app/controllers/accounts_controller.rb:131-147](), [app/models/account.rb:172-180]()

---

## Organization & Classification

### Categories, Tags & Merchants

- **Categories** define spending and income groups scoped to a family to classify transactions [app/models/family.rb:49]().
- **Merchants** represent transaction payees or vendors; these are managed via the `FamilyMerchant` model [app/models/family.rb:50]().
- **Tags** provide flexible, user-defined labels for transactions to complement categories [app/models/family.rb:48]().

### Budget Planning

Sure supports monthly budget creation per family with category allocations:

- Budgets utilize category allocations to track spending [app/models/family.rb:52-53]().
- Budget months can reflect custom start days to match user pay cycles [app/models/family.rb:144]().
- The system supports personal budgets per user or a shared household budget [app/models/budget.rb:64-89]().
- Carry-over of category balances is managed by the `Budget::RolloverCalculator` [app/models/budget.rb:85]().

For full workflows on budget setup, management, and tracking, see [Budget Planning](#5.4). For category and merchant management details, see [Categories, Tags & Merchants](#5.6).

**Sources:** [app/models/family.rb:48-53](), [app/models/budget.rb:64-89](), [app/models/budget.rb:85]()

---

## Import & Statement Management

Sure provides comprehensive import features for integrating transactional data:

- **CSV Import Wizard**: A multi-step UI guides uploading files, mapping columns, and publishing transactions [app/models/family.rb:36-38]().
- **Account Statements**: The `AccountStatement` model supports uploading bank and brokerage statements (PDF, CSV), storing metadata such as `opening_balance`, `closing_balance`, and tracking `parser_confidence` [db/schema.rb:48-72]().
- Statements can be linked to accounts for reconciliation, with `review_status` tracking whether they are `unmatched`, `linked`, or `rejected` [db/schema.rb:68, 94]().
- **Import Sessions**: The `ImportSession` model facilitates chunked programmatic imports [app/models/family.rb:37]().

For details on import workflows, column mapping, AI extraction, and data cleaning, see [Import System](#5.5).

**Sources:** [db/schema.rb:48-97](), [app/models/family.rb:36-40](), [app/controllers/accounts_controller.rb:76-79]()

---

## Goals & Savings Pledges

The platform includes a financial goals system to help families track objectives [app/models/family.rb:55]():

- Goals link to specific depository accounts for progress tracking [app/models/family.rb:106-113]().
- The `GoalPledge` model supports automatic (transfer-based) and manual savings pledges, with statuses such as `open`, `matched`, `cancelled`, and `expired` [db/schema.rb:21-22]().
- The system calculates `savings_inflow_velocity` to track net inflows into accounts linked to goals [app/models/family.rb:70-82]().

For full functionality on goal creation, linking accounts, progress metrics, and pledge workflows, see [Goals & Savings Pledges](#5.8).

**Sources:** [app/models/family.rb:55, 70-113](), [db/schema.rb:21-22]()

---

## Feature Subsections

For detailed documentation and technical information on each core financial management capability, see the following child pages:

- **[Account Management](#5.1)** — Covers manual and provider-linked account creation, state machine lifecycle, syncing, and account sharing.
- **[Transaction Management](#5.2)** — Details transaction CRUD, filtering, duplicate detection, and file attachments.
- **[Investment Trades & Holdings](#5.3)** — Explains trade entry, security resolution, and holdings tracking.
- **[Budget Planning](#5.4)** — Documents monthly budget creation, category allocation, and tracking against actuals.
- **[Import System](#5.5)** — Outlines the multi-step CSV/PDF import process including AI extraction and the Account Statement vault.
- **[Categories, Tags & Merchants](#5.6)** — Describes organization systems for categorizing and tagging financial data.
- **[Recurring Transactions & Transfers](#5.7)** — Covers recurring transaction identification, upcoming projections, and transfer matching.
- **[Goals & Savings Pledges](#5.8)** — Explains goal creation, progress tracking, and the GoalPledge mechanism.
- **[Financial Insights](#5.9)** — Documents the AI-powered financial insights system and built-in anomaly/budget generators.

---

**Sources:**
[app/models/family.rb:1-150](), [app/models/account.rb:1-180](), [db/schema.rb:13-110](), [app/controllers/accounts_controller.rb:1-150](), [app/models/budget.rb:1-200]()

---

