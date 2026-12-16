<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/.bashrc](.devcontainer/.bashrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.ruby-version](.ruby-version)
- [Dockerfile](Dockerfile)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [Procfile.dev](Procfile.dev)
- [README.md](README.md)
- [app/controllers/accounts_controller.rb](app/controllers/accounts_controller.rb)
- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/concerns/store_location.rb](app/controllers/concerns/store_location.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/destroy_job.rb](app/jobs/destroy_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/jobs/import_job.rb](app/jobs/import_job.rb)
- [app/jobs/sync_job.rb](app/jobs/sync_job.rb)
- [app/jobs/user_purge_job.rb](app/jobs/user_purge_job.rb)
- [app/mailers/application_mailer.rb](app/mailers/application_mailer.rb)
- [app/models/account.rb](app/models/account.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/demo/data_cleaner.rb](app/models/demo/data_cleaner.rb)
- [app/models/demo/generator.rb](app/models/demo/generator.rb)
- [app/models/depository.rb](app/models/depository.rb)
- [app/models/family.rb](app/models/family.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [app/models/trend.rb](app/models/trend.rb)
- [app/models/valuation.rb](app/models/valuation.rb)
- [app/views/accounts/_account.html.erb](app/views/accounts/_account.html.erb)
- [app/views/accounts/index.html.erb](app/views/accounts/index.html.erb)
- [app/views/accounts/show.html.erb](app/views/accounts/show.html.erb)
- [bin/docker-entrypoint](bin/docker-entrypoint)
- [config/application.rb](config/application.rb)
- [config/database.yml](config/database.yml)
- [config/environments/development.rb](config/environments/development.rb)
- [config/environments/production.rb](config/environments/production.rb)
- [config/initializers/codespaces.rb](config/initializers/codespaces.rb)
- [config/locales/views/accounts/en.yml](config/locales/views/accounts/en.yml)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [config/puma.rb](config/puma.rb)
- [config/routes.rb](config/routes.rb)
- [config/storage.yml](config/storage.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [db/schema.rb](db/schema.rb)
- [db/seeds.rb](db/seeds.rb)
- [docs/clients.md](docs/clients.md)
- [lib/tasks/demo_data.rake](lib/tasks/demo_data.rake)
- [test/controllers/accounts_controller_test.rb](test/controllers/accounts_controller_test.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/fixtures/accounts.yml](test/fixtures/accounts.yml)
- [test/fixtures/transactions.yml](test/fixtures/transactions.yml)
- [test/fixtures/valuations.yml](test/fixtures/valuations.yml)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/account_test.rb](test/models/account_test.rb)
- [test/models/family_test.rb](test/models/family_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/provider/plaid_test.rb](test/models/provider/plaid_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)
- [test/models/trend_test.rb](test/models/trend_test.rb)

</details>



This page provides definitions and technical context for domain-specific terms, architectural patterns, and jargon used within the Sure codebase. It serves as a reference for onboarding engineers to bridge the gap between financial domain concepts and their technical implementations in Rails.

## Core Domain Entities

### Family
The top-level organizational unit in Sure. All users, accounts, and financial data belong to a `Family`. It acts as the primary multi-tenancy boundary and data isolation layer.
*   **Implementation**: Defined in `Family` [app/models/family.rb:1-1]().
*   **Role**: Manages shared settings like `locale`, `date_format`, and `month_start_day` [app/models/family.rb:142-144](). It also defines `MONIKERS` (e.g., "Family", "Group") and `ASSISTANT_TYPES` (e.g., "builtin", "external") [app/models/family.rb:28-29]().
*   **Capabilities**: Handles high-level operations such as `savings_inflow_velocity` [app/models/family.rb:70-82]() and global account synchronization via the `Syncable` concern [app/models/family.rb:2-2]().

### Account
A financial container for holding value. Accounts are categorized into `asset` and `liability` via the `classification` enum [app/models/account.rb:42-42]().
*   **Implementation**: Defined in `Account` [app/models/account.rb:1-1]().
*   **Polymorphism**: Uses Rails `delegated_type` to handle specific behaviors for different financial products (e.g., `Depository`, `Investment`, `CreditCard`, `Loan`, `Crypto`, `Property`, `Vehicle`) [app/models/account.rb:98-98]().
*   **Manual vs Linked**: Accounts are "manual" if they have no associated `account_providers` or provider-specific IDs [app/models/account.rb:55-59](). "Linked" accounts sync data from external aggregators via `AccountProvider` [db/schema.rb:24-32]().
*   **State Machine**: Accounts have a state machine (`aasm`) with states like `active`, `draft`, `disabled`, and `pending_deletion` [app/models/account.rb:143-164]().

### Entry
The fundamental unit of financial movement. An `Entry` is a polymorphic wrapper that links a financial event to an `Account`. It tracks the historical state of an account's value.
*   **Implementation**: Defined in the `entries` table [db/schema.rb:131-131]().
*   **Entryables**: The concrete types of entries are `Transaction` (cash flow), `Trade` (securities), and `Valuation` (manual value updates) [app/models/account.rb:22-24]().
*   **Attributes**: Every `Entry` contains an `amount`, `currency`, and `date`.

### Transaction
A standard record of income or expense, typically associated with `Depository` or `CreditCard` accounts.
*   **Implementation**: Linked via `Entry` with `entryable_type: "Transaction"` [app/models/account.rb:22-22]().
*   **Metadata**: Includes category, merchant, and pending status. Transactions can be marked as transfers to exclude them from income/expense calculations.

### GoalPledge
A mechanism for committing to savings transfers or manual saves toward a specific financial goal.
*   **Implementation**: Defined in the database with custom types for `goal_pledge_kind` (transfer, manual_save) and `goal_pledge_status` (open, matched, cancelled, expired) [db/schema.rb:21-22]().
*   **Relationship**: An `Account` `has_many :goal_pledges` [app/models/account.rb:30-30]().
*   **Lifecycle**: The `SweepExpiredGoalPledgesJob` (mentioned in domain concepts) handles cleanup of pledges that were not met within their timeframe.

Sources: [app/models/family.rb:1-150](), [app/models/account.rb:1-164](), [db/schema.rb:21-32](), [app/models/sync.rb:1-13]()

---

## Architecture & Patterns

### Delegated Type
A Rails pattern used extensively in Sure to handle specialization without the downsides of Single Table Inheritance (STI). The base table (`accounts`) holds common metadata, while specific tables (e.g., `depositories`) hold type-specific attributes.
*   **Example**: `Account` delegates to `accountable` [app/models/account.rb:98-98]().

### Syncable
A concern included in models that can be synchronized with external data. It provides a standard interface for background synchronization.
*   **Usage**: Included in `Account` [app/models/account.rb:2-2]() and `Family` [app/models/family.rb:2-2]().
*   **Mechanism**: Managed via the `Sync` model [app/models/sync.rb:1-1](), which tracks status through a state machine: `pending`, `syncing`, `completed`, `failed`, `stale` [app/models/sync.rb:31-56]().

### AccountProvider
A join table (`account_providers`) that links a generic `Account` to a specific provider's account record (e.g., `PlaidAccount`, `UpAccount`).
*   **Implementation**: `account_providers` table [db/schema.rb:24-32]().
*   **Relationship**: An `Account` `has_many :account_providers` (linked via sync logic and `AccountProvider` join).

### Import & ImportSession
The system for bulk data entry. `Import` represents a specific upload, while `ImportSession` tracks a multi-step programmatic import process.
*   **Implementation**: `ImportSession` is managed by `Family` [app/models/family.rb:37-37]().
*   **Source Mapping**: `ImportSourceMapping` [app/models/family.rb:38-38]() persists column/field mappings for recurring imports.

Sources: [app/models/account.rb:1-172](), [app/models/family.rb:1-40](), [db/schema.rb:24-32](), [app/models/sync.rb:31-56]()

---

## Financial Data Providers & Markets

Sure integrates with numerous providers for banking, crypto, and market data.

| Provider / API | Description | Code Pointer |
| :--- | :--- | :--- |
| **Akahu** | New Zealand's open finance platform. | [app/models/family.rb:3-3](), [app/controllers/accounts_controller.rb:20-20]() |
| **Up Bank** | Australian neobank integration. | [app/models/family.rb:6-6](), [app/controllers/accounts_controller.rb:21-21]() |
| **Brex** | Business banking and corporate cards. | [app/models/family.rb:4-4](), [config/routes.rb:68-82]() |
| **Kraken** | Cryptocurrency exchange integration. | [app/models/family.rb:4-4](), [config/routes.rb:115-128]() |
| **IBKR** | Interactive Brokers integration. | [app/models/family.rb:5-5](), [config/routes.rb:175-187]() |
| **Questrade** | Canadian brokerage integration. | [app/models/family.rb:8-8](), [config/routes.rb:5-19]() |
| **Wise** | Multi-currency account integration. | [app/models/family.rb:5-5](), [config/routes.rb:51-66]() |
| **Sophtron** | US banking aggregator. | [app/models/family.rb:4-4](), [app/controllers/accounts_controller.rb:30-30]() |
| **Trading212** | European investment broker. | [app/models/family.rb:7-7](), [config/routes.rb:189-201]() |
| **Redbark** | Australian CDR open banking. | [app/models/family.rb:9-9](), [app/controllers/accounts_controller.rb:19-19]() |

Sources: [app/models/family.rb:1-10](), [config/routes.rb:5-201](), [app/controllers/accounts_controller.rb:19-35]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Monetize** | Macro for currency-aware decimal fields using `Money` library. | [app/models/account.rb:40-40]() |
| **Entryable** | Polymorphic object (`Transaction`, `Trade`, `Valuation`) linked to an `Entry`. | [app/models/account.rb:22-24]() |
| **Accountable** | Implementation of an account (e.g., `Depository`). | [app/models/account.rb:98-98]() |
| **AccountStatement** | Record representing a physical/digital bank statement vault entry. | [db/schema.rb:48-97]() |
| **TransactionAttachment** | Files (receipts, invoices) attached to specific transactions. | [app/models/account.rb:5-9]() |
| **ImpersonationSession** | Allows super_admins to view the app as a specific user. | [config/routes.rb:253-256]() |
| **WebAuthn** | FIDO2 standard for hardware security keys and passkeys (MFA). | [config/routes.rb:238-244]() |
| **preview_features_enabled** | Gate for experimental features like Goals and Savings Pledges. | [app/models/family.rb:123-140]() |
| **BalanceMaterializer** | Logic calculating point-in-time account balances from entries. | [app/models/account.rb:131-144]() |
| **DebugLogEntry** | Diagnostic log system for tracking provider sync details. | [app/controllers/accounts_controller.rb:48-51]() |
| **Insight::Generator** | Base class for AI-powered financial insights. | [app/models/family.rb:119-119]() |
| **Tauri / WKWebView** | Framework used for the macOS desktop application shell. | [README.md:46-47]() |
| **sure://** | Custom deep link scheme for desktop and mobile applications. | [README.md:46-47]() |
| **PKCE** | Proof Key for Code Exchange for secure mobile/desktop OAuth. | [config/routes.rb:231-236]() |
| **WealthAgentHarness** | Framework for external AI agents to model wealth. | [app/models/family.rb:29-29]() |
| **personal_budgets** | Boolean flag enabling per-user budget tracking. | [app/models/family.rb:148-148]() |
| **bitrig** | The native SwiftUI iOS/iPadOS application codebase. | [Client Applications section]() |
| **SureStore / SureAPIClient** | SwiftUI app state management and networking layer. | [KeychainStore and APNs integration]() |

Sources: [app/models/account.rb:1-125](), [app/controllers/accounts_controller.rb:1-136](), [db/schema.rb:48-1305](), [config/routes.rb:1-253](), [app/models/family.rb:1-150](), [README.md:1-60]()

---

## System Diagrams

### Natural Language to Code: Account Hierarchy
Mapping financial concepts to Ruby classes and database tables.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'My Checking Account'"]
        B["'My Car Loan'"]
        C["'Vanguard Brokerage'"]
    end

    subgraph "CodeEntitySpace"
        Account["class Account <br/> (accounts table)"]
        Depository["class Depository <br/> (depositories table)"]
        Loan["class Loan <br/> (loans table)"]
        Investment["class Investment <br/> (investments table)"]
    end

    A --> Account
    B --> Account
    C --> Account

    Account -- "accountable (delegated_type)" --> Depository
    Account -- "accountable (delegated_type)" --> Loan
    Account -- "accountable (delegated_type)" --> Investment
```
Sources: [app/models/account.rb:98-99](), [db/schema.rb:99-111]()

### Data Flow: Sync Lifecycle
How the `Sync` model manages external data updates.

```mermaid
sequenceDiagram
    participant U as "User"
    participant AC as "AccountsController"
    participant S as "Sync Model"
    participant P as "Provider (e.g. PlaidItem)"
    participant BM as "BalanceMaterializer"

    U->>AC: "Trigger Sync"
    AC->>S: "Sync.create(syncable: account)"
    S->>S: "start! (status: syncing)"
    S->>P: "perform_sync"
    P-->>S: "import_data"
    S->>S: "complete! (status: completed)"
    S->>BM: "recalculate balance"
```
Sources: [app/models/sync.rb:31-56](), [app/models/sync.rb:179-210](), [app/controllers/accounts_controller.rb:131-147]()

---

## Security & User Management Terms

### Role
Defines the permissions of a user within a family. Standard roles include `guest`, `member`, `admin`, `super_admin`.

### SSO & JIT Provisioning
Sure supports Single Sign-On with Just-In-Time (JIT) provisioning.
*   **AUTH_PROVIDERS_SOURCE**: Determines if providers are loaded from YAML or DB.
*   **AUTH_JIT_MODE**: Determines if new users are created automatically on SSO login.
*   **ALLOWED_OIDC_DOMAINS**: Restricts JIT provisioning to specific email domains.
*   **SsoAuditLog**: Tracks authentication events for security auditing.

### AccountSharing
Allows granular access control where one family member can share a specific account with another.
*   **Implementation**: `AccountShare` model [db/schema.rb:34-46]().
*   **Scopes**: `accessible_by`, `writable_by`, and `included_in_finances_for` [app/models/account.rb:70-92]().

Sources: [db/schema.rb:34-46](), [app/models/account.rb:70-92](), [app/models/family.rb:1-40]()