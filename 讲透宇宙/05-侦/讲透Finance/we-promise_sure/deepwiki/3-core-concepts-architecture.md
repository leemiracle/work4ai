<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 3 Core Concepts & Architecture · fetched 2026-11-12 -->

# Core Concepts & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/api/v1/accounts_controller.rb](app/controllers/api/v1/accounts_controller.rb)
- [app/controllers/api/v1/balance_sheet_controller.rb](app/controllers/api/v1/balance_sheet_controller.rb)
- [app/controllers/api/v1/transactions_controller.rb](app/controllers/api/v1/transactions_controller.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/splits_controller.rb](app/controllers/splits_controller.rb)
- [app/controllers/transactions/bulk_updates_controller.rb](app/controllers/transactions/bulk_updates_controller.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/entry.rb](app/models/entry.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [app/views/api/v1/accounts/_account.json.jbuilder](app/views/api/v1/accounts/_account.json.jbuilder)
- [app/views/api/v1/accounts/index.json.jbuilder](app/views/api/v1/accounts/index.json.jbuilder)
- [app/views/api/v1/accounts/show.json.jbuilder](app/views/api/v1/accounts/show.json.jbuilder)
- [app/views/api/v1/transactions/_transaction.json.jbuilder](app/views/api/v1/transactions/_transaction.json.jbuilder)
- [app/views/transactions/bulk_updates/new.html.erb](app/views/transactions/bulk_updates/new.html.erb)
- [config/application.rb](config/application.rb)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [mobile/lib/services/balance_sheet_service.dart](mobile/lib/services/balance_sheet_service.dart)
- [spec/requests/api/v1/accounts_spec.rb](spec/requests/api/v1/accounts_spec.rb)
- [spec/requests/api/v1/balance_sheet_spec.rb](spec/requests/api/v1/balance_sheet_spec.rb)
- [spec/requests/api/v1/categories_spec.rb](spec/requests/api/v1/categories_spec.rb)
- [spec/requests/api/v1/chats_spec.rb](spec/requests/api/v1/chats_spec.rb)
- [spec/requests/api/v1/tags_spec.rb](spec/requests/api/v1/tags_spec.rb)
- [spec/requests/api/v1/transactions_spec.rb](spec/requests/api/v1/transactions_spec.rb)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/api/v1/accounts_controller_test.rb](test/controllers/api/v1/accounts_controller_test.rb)
- [test/controllers/api/v1/balance_sheet_controller_test.rb](test/controllers/api/v1/balance_sheet_controller_test.rb)
- [test/controllers/api/v1/transactions_controller_test.rb](test/controllers/api/v1/transactions_controller_test.rb)
- [test/controllers/splits_controller_test.rb](test/controllers/splits_controller_test.rb)
- [test/controllers/transactions/bulk_updates_controller_test.rb](test/controllers/transactions/bulk_updates_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



## Purpose and Scope

This document explains the fundamental architectural patterns, core data models, and technology stack that power the Sure personal finance application. It highlights how Sure uses modern Rails conventions including polymorphic and delegated types, asynchronous background processing, and integration of multiple external provider APIs into a cohesive system.

For detailed technical specifics on each topic, see the corresponding child pages:
- [Family-Centric Data Model](#3.1) — The `Family` entity as the top-level aggregator for users, accounts, and financial data.
- [Entry System (Transactions, Trades, Valuations)](#3.2) — Explain the polymorphic `Entry` model and its relationship to `Transaction`, `Trade`, and `Valuation` entryables.
- [Account Type System & Polymorphism](#3.3) — Detail the polymorphic `Account` model and its various accountable types (Depository, Investment, CreditCard, etc.).
- [Provider Integration Architecture](#3.4) — Explain the `AccountProvider` polymorphic join table pattern and how provider-specific accounts link to the unified `Account` model.
- [Background Job & Sync System](#3.5) — Describe Sidekiq-based background processing, sync jobs, and the async data synchronization architecture.
- [Application Stack & Dependencies](#3.6) — Document the Rails 7.2 stack, key gems (Sidekiq, OmniAuth, ViewComponent, Hotwire), and infrastructure dependencies.
- [Money & Multi-Currency System](#3.7) — Document the custom Money library, currency handling, exchange rate integration, and multi-currency support.

---

## Rails Application Stack

Sure is built on **Rails 7.2** [db/schema.rb:13]() with a Hotwire-driven frontend for seamless server-rendered HTML and progressive interactions. The architecture utilizes Puma for web serving, Sidekiq workers for asynchronous jobs [config/routes.rb:1-2](), and PostgreSQL for data persistence [db/schema.rb:16]().

The frontend uses Stimulus and Turbo from Hotwire, enhanced with ViewComponent and Tailwind CSS for UI components and styling.

### Application Stack Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        [RailsApp] -- "Rails 7.2" --> [PumaServer]
        [RailsApp] -- "ActiveJob" --> [SidekiqWorker]
    end
    
    subgraph "Frontend Stack"
        [RailsApp] -- "Hotwire" --> [Turbo_Stimulus]
        [RailsApp] -- "UI" --> [ViewComponent]
        [RailsApp] -- "Styles" --> [TailwindCSS]
    end
    
    subgraph "Data Layer"
        [RailsApp] -- "PostgreSQL" --> [DB_pgcrypto]
        [RailsApp] -- "Caching/Queue" --> [Redis]
        [SidekiqWorker] -- "Fetch" --> [Redis]
        [RailsApp] -- "Blobs" --> [ActiveStorage]
    end
```
Sources: [db/schema.rb:13-17](), [config/routes.rb:1-4](), [app/models/account.rb:94]()

### Database Schema Highlights

- PostgreSQL is configured with UUID primary keys using `gen_random_uuid()` [db/schema.rb:24]().
- Enabled extensions include `pgcrypto` for cryptographic functions and `plpgsql` [db/schema.rb:15-16]().
- Custom enums defined for state management: `account_status`, `goal_pledge_kind`, and `goal_pledge_status` [db/schema.rb:20-22]().
- Use of virtual columns for `classification` based on delegated types [db/schema.rb:109]().
- JSONB columns for flexible storage, such as `sanitized_parser_output` in `account_statements` [db/schema.rb:69]().

Sources: [db/schema.rb:13-114]()

---

## Family-Centric Data Model

The `Family` model is the core aggregate root that ties together all users, accounts, financial entries, and related entities. Each family encapsulates a group of users who share financial data and resources.

### Key Relationships Diagram

```mermaid
graph TD
    ["Family"] -- "has_many" --> ["User"]
    ["Family"] -- "has_many" --> ["Account"]
    ["Family"] -- "has_many" --> ["Category"]
    ["Family"] -- "has_many" --> ["FamilyMerchant"]
    ["Family"] -- "has_many" --> ["Budget"]
    ["Family"] -- "has_many" --> ["Rule"]
    ["Family"] -- "has_many" --> ["Import"]
    ["Family"] -- "has_many" --> ["Goal"]
    ["Family"] -- "has_many" --> ["AccountStatement"]
    ["Family"] -- "has_many" --> ["ImportSession"]

    ["Account"] -- "has_many" --> ["Entry"]
    ["Account"] -- "has_many" --> ["Balance"]
    ["Account"] -- "has_many" --> ["Holding"]
    ["Account"] -- "has_many" --> ["AccountShare"]
```

This design centralizes financial data ownership and permission boundaries around the `Family` entity [app/models/family.rb:32-55]().

Sources: [app/models/family.rb:31-54](), [app/models/account.rb:14-38](), [db/schema.rb:34-46](), [db/schema.rb:48-97]()

For details, see [Family-Centric Data Model](#3.1).

---

## Polymorphic Account System

The `Account` model uses Rails' `delegated_type` to unify disparate financial instrument types under a single interface while preserving type-specific attributes and behavior [app/models/account.rb:98]().

| Account Type  | Code Entity | Classification |
|---------------|-------------|----------------|
| `Depository`  | `Depository` | Asset |
| `Investment`  | `Investment` | Asset |
| `Crypto`      | `Crypto` | Asset |
| `Property`    | `Property` | Asset |
| `Vehicle`     | `Vehicle` | Asset |
| `CreditCard`  | `CreditCard` | Liability |
| `Loan`        | `Loan` | Liability |

The core `Account` class manages balance, currency, and lifecycle state through an `aasm` state machine with states: `active`, `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164]().

Sources: [app/models/account.rb:98-164](), [db/schema.rb:99-109](), [app/models/account.rb:42]()

For details, see [Account Type System & Polymorphism](#3.3).

---

## Entry System (Transactions, Trades, Valuations)

Financial activities are captured using a polymorphic `Entry` model [db/schema.rb:110]() that points to specific entryables:

- **Transaction**: Regular cash flow entries with merchant and category details [app/models/account.rb:22]().
- **Trade**: Investment transactions involving securities and quantities [app/models/account.rb:24]().
- **Valuation**: Point-in-time assessments of asset values [app/models/account.rb:23]().

The `Entry` model handles logical grouping through `parent_entry_id` for split transactions [app/controllers/accounts_controller.rb:123]().

Sources: [app/models/account.rb:21-24](), [db/schema.rb:110-114](), [app/controllers/accounts_controller.rb:75-126]()

For details, see [Entry System (Transactions, Trades, Valuations)](#3.2).

---

## Provider Integration Architecture

Sure connects to external financial providers via a polymorphic join table, `AccountProvider` [db/schema.rb:24](). This pattern links provider-specific accounts to unified internal `Account` records.

### Provider Linking Diagram

```mermaid
graph LR
    ["Account"] -- "has_many" --> ["AccountProvider"]
    
    ["AccountProvider"] -- "belongs_to" --> ["PlaidAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["SimplefinAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["SnaptradeAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["MercuryAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["CoinbaseAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["BinanceAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["EnableBankingAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["AkahuAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["BrexAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["IbkrAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["UpAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["QuestradeAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["WiseAccount"]
    ["AccountProvider"] -- "belongs_to" --> ["Trading212Account"]
    ["AccountProvider"] -- "belongs_to" --> ["RedbarkAccount"]

    ["Family"] -- "PlaidConnectable" --> ["Plaid_Sync"]
    ["Family"] -- "UpConnectable" --> ["Up_Sync"]
    ["Family"] -- "IbkrConnectable" --> ["Ibkr_Sync"]
    ["Family"] -- "QuestradeConnectable" --> ["Questrade_Sync"]
    ["Family"] -- "WiseConnectable" --> ["Wise_Sync"]
```

Sources: [db/schema.rb:24-32](), [app/models/family.rb:3-9](), [app/controllers/accounts_controller.rb:15-33]()

For details, see [Provider Integration Architecture](#3.4).

---

## Background Job & Sync System

Sure relies on **Sidekiq** for background processing [config/routes.rb:1-2](). The synchronization process is managed through the `Syncable` concern [app/models/account.rb:2]().

- The `Syncable` concern encapsulates sync-related behavior.
- Manual accounts trigger balance materialization via `sync_later` [app/controllers/accounts_controller.rb:142]().
- Linked accounts trigger synchronization for all associated `AccountProvider` items [app/controllers/accounts_controller.rb:136-139]().
- The `sync_all` action allows a user to trigger a family-wide update [app/controllers/accounts_controller.rb:65-68]().

Sources: [app/models/account.rb:2](), [app/controllers/accounts_controller.rb:65-144](), [app/models/family.rb:2]()

For details, see [Background Job & Sync System](#3.5).

---

## Money & Multi-Currency System

Sure uses a custom Money library integrated via the `Monetizable` concern [app/models/account.rb:2]().

- Monetary fields like `balance` and `cash_balance` are wrapped with `monetize` [app/models/account.rb:40]().
- The `Family` model handles currency preferences, including `primary_currency_code` [app/models/family.rb:154-156]().
- Families can normalize enabled currencies and determine defaults based on country [app/models/family.rb:152-170]().
- Multi-currency support is reflected in historical sparklines and conversion warnings [app/controllers/accounts_controller.rb:150-155](), [config/locales/views/accounts/en.yml:80]().

Sources: [app/models/account.rb:40](), [app/models/family.rb:152-171](), [db/schema.rb:108](), [app/controllers/accounts_controller.rb:150-155]()

For details, see [Money & Multi-Currency System](#3.7).

---

