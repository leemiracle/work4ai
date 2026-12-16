<!-- source: DeepWiki mcp.deepwiki.com · repo we-promise/sure · page 6 Provider Synchronization · fetched 2026-11-12 -->

# Provider Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/jobs/application_job.rb](app/jobs/application_job.rb)
- [app/jobs/identify_recurring_transactions_job.rb](app/jobs/identify_recurring_transactions_job.rb)
- [app/models/coinbase_item.rb](app/models/coinbase_item.rb)
- [app/models/coinstats_item.rb](app/models/coinstats_item.rb)
- [app/models/concerns/syncable.rb](app/models/concerns/syncable.rb)
- [app/models/enable_banking_item.rb](app/models/enable_banking_item.rb)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/family/syncer.rb](app/models/family/syncer.rb)
- [app/models/indexa_capital_item.rb](app/models/indexa_capital_item.rb)
- [app/models/lunchflow_item.rb](app/models/lunchflow_item.rb)
- [app/models/mercury_item.rb](app/models/mercury_item.rb)
- [app/models/plaid_item.rb](app/models/plaid_item.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/sync.rb](app/models/sync.rb)
- [config/locales/views/plaid_items/en.yml](config/locales/views/plaid_items/en.yml)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/interfaces/syncable_interface_test.rb](test/interfaces/syncable_interface_test.rb)
- [test/jobs/application_job_test.rb](test/jobs/application_job_test.rb)
- [test/jobs/destroy_job_test.rb](test/jobs/destroy_job_test.rb)
- [test/jobs/identify_recurring_transactions_job_test.rb](test/jobs/identify_recurring_transactions_job_test.rb)
- [test/models/family/syncer_test.rb](test/models/family/syncer_test.rb)
- [test/models/lunchflow_item_test.rb](test/models/lunchflow_item_test.rb)
- [test/models/plaid_item_test.rb](test/models/plaid_item_test.rb)
- [test/models/sync_test.rb](test/models/sync_test.rb)

</details>



## Purpose and Scope

This document explains the provider synchronization system, which enables automatic data fetching from external financial institutions. The system supports multiple providers (Plaid, SimpleFIN, Coinbase, SnapTrade, Mercury, Binance, Up Bank, Questrade, Wise, Trading212, Redbark, etc.) through a unified architecture that connects domain-level `Account` records to external provider accounts.

For details on the `Sync` state machine and hierarchical sync orchestration, see [Sync Architecture & State Machine](#6.1). For provider-specific integration details, see [Supported Provider Integrations](#6.2). For market data and exchange rate providers, see [Market Data & Exchange Rates](#6.3).

This page covers:
- The polymorphic `AccountProvider` join table system
- The sync orchestration flow from Family → Item → Account
- The data processing pipeline (Importer → Processor)
- Configuration and status monitoring of sync providers

---

## AccountProvider Architecture

The system uses a polymorphic join table to link domain `Account` records to provider-specific account records. This allows a single account to sync data from multiple providers (e.g., transactions from Plaid + holdings from SnapTrade).

### Code Entity Mapping: Account to Providers

```mermaid
graph TD
    Account["Account<br/>(Domain Model)"]
    AccountProvider["AccountProvider<br/>(Polymorphic Join)"]
    
    PlaidAccount["PlaidAccount"]
    SimplefinAccount["SimplefinAccount"]
    CoinbaseAccount["CoinbaseAccount"]
    SnaptradeAccount["SnaptradeAccount"]
    MercuryAccount["MercuryAccount"]
    LunchflowAccount["LunchflowAccount"]
    EnableBankingAccount["EnableBankingAccount"]
    IndexaCapitalAccount["IndexaCapitalAccount"]
    AkahuAccount["AkahuAccount"]
    BrexAccount["BrexAccount"]
    KrakenAccount["KrakenAccount"]
    IbkrAccount["IbkrAccount"]
    SophtronAccount["SophtronAccount"]
    UpBankAccount["Up::Account"]
    WiseAccount["Wise::Account"]
    RedbarkAccount["Redbark::Account"]
    
    Account -->|has_many| AccountProvider
    AccountProvider -->|belongs_to| PlaidAccount
    AccountProvider -->|belongs_to| SimplefinAccount
    AccountProvider -->|belongs_to| CoinbaseAccount
    AccountProvider -->|belongs_to| SnaptradeAccount
    AccountProvider -->|belongs_to| MercuryAccount
    AccountProvider -->|belongs_to| LunchflowAccount
    AccountProvider -->|belongs_to| EnableBankingAccount
    AccountProvider -->|belongs_to| IndexaCapitalAccount
    AccountProvider -->|belongs_to| AkahuAccount
    AccountProvider -->|belongs_to| BrexAccount
    AccountProvider -->|belongs_to| KrakenAccount
    AccountProvider -->|belongs_to| IbkrAccount
    AccountProvider -->|belongs_to| SophtronAccount
    AccountProvider -->|belongs_to| UpBankAccount
    AccountProvider -->|belongs_to| RedbarkAccount
```

**Key Implementation Details:**

- **Item Models**: Each provider has a corresponding "Item" model (e.g., `PlaidItem`, `LunchflowItem`) that stores credentials and orchestrates syncs [app/models/plaid_item.rb:1-2](), [app/models/lunchflow_item.rb:1-2]().
- **Data Persistence**: Provider items store cached raw API responses in `raw_payload` columns to facilitate re-processing without re-fetching [app/models/plaid_item.rb:97-105](), [app/models/lunchflow_item.rb:89-95]().
- **Encryption**: Sensitive credentials like `access_token` or `api_key` are protected via `Active Record Encryption` [app/models/plaid_item.rb:7-12](), [app/models/lunchflow_item.rb:8-13]().
- **Syncable Concern**: The `Syncable` concern provides the interface for scheduling background jobs via `sync_later` [app/models/concerns/syncable.rb:53-79]().

**Sources:** [app/models/concerns/syncable.rb:1-5](), [app/models/plaid_item.rb:1-12](), [app/models/lunchflow_item.rb:1-13]()

---

## Provider Item and Account Hierarchy

Each provider follows a hierarchy: **Item** (the connection/credential container) → **Provider Accounts** (individual account metadata).

### Hierarchy Diagram: Provider to Domain

```mermaid
graph TB
    subgraph "Credential Layer (Items)"
        PlaidItem["PlaidItem<br/>access_token"]
        LunchflowItem["LunchflowItem<br/>api_key"]
        UpProvider["Provider::Up<br/>access_token"]
    end
    
    subgraph "Provider Account Layer"
        PA1["PlaidAccount<br/>plaid_id"]
        LFA1["LunchflowAccount<br/>id"]
        UA1["Up::Account<br/>id"]
    end
    
    subgraph "Domain Layer"
        Acc1["Account<br/>name: 'Chase Checking'"]
        Acc2["Account<br/>name: 'Lunchflow Savings'"]
        Acc3["Account<br/>name: 'Up Saver'"]
    end
    
    PlaidItem --> PA1
    LunchflowItem --> LFA1
    UpProvider -->|get_accounts| UA1
    
    PA1 -.->|via AccountProvider| Acc1
    LFA1 -.->|via AccountProvider| Acc2
    UA1 -.->|via AccountProvider| Acc3
```

**Provider Item Responsibilities:**
- **Credential Storage**: Encrypts and stores API keys or tokens [app/models/plaid_item.rb:7-12](), [app/models/lunchflow_item.rb:8-13]().
- **Sync Orchestration**: Triggers syncs for all child accounts via `schedule_account_syncs` [app/models/plaid_item.rb:86-94](), [app/models/lunchflow_item.rb:66-87]().
- **Connection Lifecycle**: Manages statuses like `requires_update` if credentials expire or items are not found [app/models/plaid_item.rb:4-5](), [app/models/lunchflow_item.rb:6]().

**Sources:** [app/models/plaid_item.rb:1-95](), [app/models/lunchflow_item.rb:1-100](), [app/models/provider/up.rb:14-21]()

---

## Synchronization Flow

Synchronization follows a hierarchical pattern: **Family** → **Item** → **Account**. Each level creates child `Sync` records that report completion back to their parent.

### Sync Orchestration Hierarchy

```mermaid
graph TB
    FamilySync["Sync (Family)<br/>status: pending"]
    
    subgraph "Item Level"
        PlaidItemSync["Sync (PlaidItem)<br/>parent_id: FamilySync"]
    end
    
    subgraph "Account Level"
        Acc1Sync["Sync (Account)<br/>parent_id: PlaidItemSync"]
    end
    
    FamilySync -- "1. Family.sync_later" --> FamilySyncJob[("SyncJob<br/>(FamilySync)")]
    FamilySyncJob --> FamilySyncState[("FamilySync<br/>status: syncing")]
    FamilySyncState -- "2. Family.perform_sync" --> PlaidItemSyncCreation[("PlaidItem.sync_later<br/>(parent: FamilySync)")]

    PlaidItemSyncCreation --> PlaidItemSyncJob[("SyncJob<br/>(PlaidItemSync)")]

    PlaidItemSyncJob --> PlaidItemSyncState[("PlaidItemSync<br/>status: syncing")]

    PlaidItemSyncState -- "3. PlaidItem.perform_sync" --> Acc1SyncCreation[("Account.sync_later<br/>(parent: PlaidItemSync)")]

    Acc1SyncCreation --> Acc1SyncJob[("SyncJob<br/>(Acc1Sync)")]

    Acc1SyncJob --> Acc1SyncState[("Acc1Sync<br/>status: syncing")]

    Acc1SyncState -- "4. Account.perform_sync" --> Acc1Complete[("Acc1Sync<br/>status: completed")]

    Acc1Complete -- "5. handle_completion_transition" --> PlaidItemSyncState

    PlaidItemSyncState -- "6. All children finalized" --> PlaidItemComplete[("PlaidItemSync<br/>status: completed")]

    PlaidItemComplete -- "7. handle_completion_transition" --> FamilySyncState

    FamilySyncState -- "8. All children finalized" --> FamilyComplete[("FamilySync<br/>status: completed")]
```

**Sync Logic:**
- **State Machine**: The `Sync` model uses `AASM` to manage transitions from `pending` to `syncing`, and finally `completed` or `failed` [app/models/sync.rb:31-56]().
- **Orchestration**: `Sync#perform` executes `syncable.perform_sync(self)`, which triggers the provider-specific import logic [app/models/sync.rb:179-209](), [app/models/concerns/syncable.rb:81-83]().
- **Family Level**: `Family::Syncer` uses reflection to discover all `*_items` associations that include `Syncable` to fan out child syncs [app/models/family/syncer.rb:33-53]().
- **Completion**: Transitions trigger `handle_completion_transition`, which bubbles up completion to parent syncs once all children are terminal [app/models/sync.rb:44-46](), [test/models/sync_test.rb:46-88](). Failures also propagate up the chain [test/models/sync_test.rb:90-134]().
- **Visibility**: Syncs are typically visible in the UI for 5 minutes (`VISIBLE_FOR`) unless they are requested to be cancelled [app/models/sync.rb:7](), [app/models/sync.rb:22]().
- **Auto-Sync**: The `AutoSync` concern can trigger family-wide syncs on login if the last sync is older than the current date [app/controllers/concerns/auto_sync.rb:1-22]().

**Sources:** [app/models/sync.rb:1-209](), [app/models/concerns/syncable.rb:53-83](), [app/models/family/syncer.rb:1-54](), [test/models/sync_test.rb:46-134](), [app/controllers/concerns/auto_sync.rb:1-22]()

---

## Data Processing Pipeline

Providers implement a two-stage pipeline: **Importer** (fetch and cache raw data) → **Processor** (transform data into domain models).

### Pipeline Architecture

```mermaid
graph LR
    subgraph "External"
        API["Provider API<br/>(Plaid/Lunchflow/Up)"]
    end
    
    subgraph "Importer (Stage 1)"
        Imp["Importer Class<br/>import"]
    end
    
    subgraph "Cache (Stage 2)"
        Raw["raw_payload<br/>(JSON)"]
    end
    
    subgraph "Processor (Stage 3)"
        Proc["Processor Class<br/>process"]
    end
    
    API --> Imp
    Imp --> Raw
    Raw --> Proc
    Proc --> Entry["Entry<br/>(Transaction/Trade)"]
```

**Stage 1: Importer**
- Fetches raw data from external APIs and stores it in provider item snapshots via methods like `upsert_plaid_snapshot!` or `upsert_lunchflow_snapshot!` [app/models/plaid_item.rb:97-105](), [app/models/lunchflow_item.rb:89-95]().
- Importers handle specific provider logic; for Plaid, this includes fetching transactions, holdings, and liabilities [app/models/provider/plaid.rb:91-134]().

**Stage 2: Processor**
- Reads cached raw data and maps it to domain models like `Account` balances and `Entry` records.
- For Plaid, `PlaidAccount::Processor` handles the mapping [app/models/plaid_item.rb:79-83](). For Lunchflow, `LunchflowAccount::Processor` is used [app/models/lunchflow_item.rb:47-64]().

**Sources:** [app/models/plaid_item.rb:72-83](), [app/models/lunchflow_item.rb:34-64](), [app/models/provider/plaid.rb:91-134]()

---

## Provider Status and UI

The UI provides detailed feedback on sync progress and health for each provider item.

- **Status Monitoring**: The `Sync` model tracks states like `failed` or `stale` [app/models/sync.rb:35-36]().
- **Stale Detection**: Syncs that haven't resolved within 24 hours (`STALE_AFTER`) are marked as `stale` by `Sync.clean` [app/models/sync.rb:4](), [app/models/sync.rb:59-61]().
- **Syncing State**: The `syncing?` method on `Syncable` models indicates if a sync is currently in progress, often using `Current.syncing_by_syncable` for performance [app/models/concerns/syncable.rb:8-19]().
- **Error Feedback**: If a sync fails, the error message is captured and can be surfaced via the `sync_error` helper [app/models/concerns/syncable.rb:93-95]().
- **Webhooks**: Providers like Plaid use webhooks to trigger updates, which are validated using provider-specific logic before processing [app/controllers/webhooks_controller.rb:5-37](), [app/models/provider/plaid.rb:14-43]().
- **Plaid Integration**: The frontend `plaid_controller.js` manages the Plaid Link lifecycle, handling success tokens and update modes [app/javascript/controllers/plaid_controller.js:1-167]().

**Sources:** [app/models/sync.rb:1-61](), [app/models/concerns/syncable.rb:8-19](), [app/controllers/webhooks_controller.rb:1-59](), [app/models/provider/plaid.rb:14-43](), [app/javascript/controllers/plaid_controller.js:1-167]()

---

