<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 5 Processing and Analysis · fetched 2026-11-12 -->

# Processing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev_changelog.rst](docs/dev_changelog.rst)
- [rotkehlchen/accounting/accountant.py](rotkehlchen/accounting/accountant.py)
- [rotkehlchen/accounting/cost_basis/__init__.py](rotkehlchen/accounting/cost_basis/__init__.py)
- [rotkehlchen/accounting/cost_basis/base.py](rotkehlchen/accounting/cost_basis/base.py)
- [rotkehlchen/accounting/cost_basis/prefork.py](rotkehlchen/accounting/cost_basis/prefork.py)
- [rotkehlchen/accounting/export/csv.py](rotkehlchen/accounting/export/csv.py)
- [rotkehlchen/accounting/history_base_entries.py](rotkehlchen/accounting/history_base_entries.py)
- [rotkehlchen/accounting/pot.py](rotkehlchen/accounting/pot.py)
- [rotkehlchen/accounting/structures/processed_event.py](rotkehlchen/accounting/structures/processed_event.py)
- [rotkehlchen/chain/ethereum/modules/aave/v2/accountant.py](rotkehlchen/chain/ethereum/modules/aave/v2/accountant.py)
- [rotkehlchen/chain/ethereum/modules/makerdao/accountant.py](rotkehlchen/chain/ethereum/modules/makerdao/accountant.py)
- [rotkehlchen/chain/ethereum/modules/thegraph/accountant.py](rotkehlchen/chain/ethereum/modules/thegraph/accountant.py)
- [rotkehlchen/chain/evm/accounting/interfaces.py](rotkehlchen/chain/evm/accounting/interfaces.py)
- [rotkehlchen/db/upgrades/v50_v51.py](rotkehlchen/db/upgrades/v50_v51.py)
- [rotkehlchen/exchanges/data_structures.py](rotkehlchen/exchanges/data_structures.py)
- [rotkehlchen/history/events/structures/base.py](rotkehlchen/history/events/structures/base.py)
- [rotkehlchen/history/events/structures/eth2.py](rotkehlchen/history/events/structures/eth2.py)
- [rotkehlchen/history/price.py](rotkehlchen/history/price.py)
- [rotkehlchen/history/types.py](rotkehlchen/history/types.py)
- [rotkehlchen/tasks/events.py](rotkehlchen/tasks/events.py)
- [rotkehlchen/tests/api/test_balances.py](rotkehlchen/tests/api/test_balances.py)
- [rotkehlchen/tests/api/test_customized_event_duplicates.py](rotkehlchen/tests/api/test_customized_event_duplicates.py)
- [rotkehlchen/tests/api/test_event_matching.py](rotkehlchen/tests/api/test_event_matching.py)
- [rotkehlchen/tests/api/test_historical_assets_price.py](rotkehlchen/tests/api/test_historical_assets_price.py)
- [rotkehlchen/tests/api/test_history_events_export.py](rotkehlchen/tests/api/test_history_events_export.py)
- [rotkehlchen/tests/api/test_manually_tracked_balances.py](rotkehlchen/tests/api/test_manually_tracked_balances.py)
- [rotkehlchen/tests/api/test_periodic.py](rotkehlchen/tests/api/test_periodic.py)
- [rotkehlchen/tests/api/test_pnl_csv.py](rotkehlchen/tests/api/test_pnl_csv.py)
- [rotkehlchen/tests/api/test_statistics.py](rotkehlchen/tests/api/test_statistics.py)
- [rotkehlchen/tests/data/v50_rotkehlchen.db](rotkehlchen/tests/data/v50_rotkehlchen.db)
- [rotkehlchen/tests/fixtures/accounting.py](rotkehlchen/tests/fixtures/accounting.py)
- [rotkehlchen/tests/fixtures/blockchain.py](rotkehlchen/tests/fixtures/blockchain.py)
- [rotkehlchen/tests/fixtures/history.py](rotkehlchen/tests/fixtures/history.py)
- [rotkehlchen/tests/fixtures/rotkehlchen.py](rotkehlchen/tests/fixtures/rotkehlchen.py)
- [rotkehlchen/tests/unit/accounting/evm/test_aave.py](rotkehlchen/tests/unit/accounting/evm/test_aave.py)
- [rotkehlchen/tests/unit/accounting/evm/test_cowswap.py](rotkehlchen/tests/unit/accounting/evm/test_cowswap.py)
- [rotkehlchen/tests/unit/accounting/evm/test_thegraph.py](rotkehlchen/tests/unit/accounting/evm/test_thegraph.py)
- [rotkehlchen/tests/unit/accounting/test_basic.py](rotkehlchen/tests/unit/accounting/test_basic.py)
- [rotkehlchen/tests/unit/accounting/test_default_settings.py](rotkehlchen/tests/unit/accounting/test_default_settings.py)
- [rotkehlchen/tests/unit/accounting/test_misc.py](rotkehlchen/tests/unit/accounting/test_misc.py)
- [rotkehlchen/tests/unit/accounting/test_prefork_assets.py](rotkehlchen/tests/unit/accounting/test_prefork_assets.py)
- [rotkehlchen/tests/unit/accounting/test_settings.py](rotkehlchen/tests/unit/accounting/test_settings.py)
- [rotkehlchen/tests/unit/accounting/test_staking.py](rotkehlchen/tests/unit/accounting/test_staking.py)
- [rotkehlchen/tests/unit/events/test_customized_event_duplicates.py](rotkehlchen/tests/unit/events/test_customized_event_duplicates.py)
- [rotkehlchen/tests/unit/events/test_match_asset_movements.py](rotkehlchen/tests/unit/events/test_match_asset_movements.py)
- [rotkehlchen/tests/unit/test_cost_basis.py](rotkehlchen/tests/unit/test_cost_basis.py)
- [rotkehlchen/tests/unit/test_history_events.py](rotkehlchen/tests/unit/test_history_events.py)
- [rotkehlchen/tests/unit/test_price_historian.py](rotkehlchen/tests/unit/test_price_historian.py)
- [rotkehlchen/tests/utils/blockchain.py](rotkehlchen/tests/utils/blockchain.py)
- [rotkehlchen/tests/utils/history_base_entry.py](rotkehlchen/tests/utils/history_base_entry.py)
- [rotkehlchen/tests/utils/rotkehlchen.py](rotkehlchen/tests/utils/rotkehlchen.py)

</details>



The Processing and Analysis system in Rotki transforms raw blockchain data, exchange records, and manual entries into meaningful financial insights. This involves several interconnected subsystems that convert acquired data into tax reports, a comprehensive event history, and aggregated balances suitable for display and further analysis.

This parent page provides a high-level overview of these main systems. Detailed technical explanations and implementation specifics are covered in their respective child pages:

- [Accounting and PnL System](#5.1) — Accounting rules, cost basis methods, PnL calculation, and report generation
- [Historical Event System](#5.2) — Data model for events, event types and subtypes, normalized storage, and querying
- [Balance Aggregation](#5.3) — Aggregation of balances across blockchains, exchanges, with token detection and valuation
- [EVM Transaction Decoding](#5.4) — Architecture for decoding EVM transactions and logs into structured history events

---

## Processing Pipeline Overview

Rotki's processing pipeline consolidates data from multiple external sources — such as exchanges, blockchains, and manual user entries — and transforms it through storage, event processing, and aggregation into reports and portfolio views.

```mermaid
graph TB
    subgraph "Data Collection"
        Exchanges["Exchange APIs<br/>query_balances()"]
        Blockchains["Blockchain APIs<br/>query_transactions()"]
        Manual["Manual Entries<br/>ManuallyTrackedBalance"]
    end
    
    subgraph "Storage Layer"
        DBHistoryEvents["DBHistoryEvents<br/>history_events table"]
        DBEvmTx["DBEvmTx<br/>evm_transactions table"]
        DBBalances["timed_balances table"]
    end
    
    subgraph "Processing Layer"
        Accountant["Accountant<br/>process_history()"]
        AccountingPot["AccountingPot<br/>process_event()"]
        HistoricalBalances["HistoricalBalancesManager"]
    end
    
    subgraph "Analysis & Output"
        Reports["DBAccountingReports<br/>reports table"]
        CSVExporter["CSVExporter"]
        Statistics["Statistics Queries"]
    end
    
    Exchanges --> DBHistoryEvents
    Blockchains --> DBEvmTx
    Blockchains --> DBHistoryEvents
    Manual --> DBBalances
    
    DBHistoryEvents --> Accountant
    DBEvmTx --> Accountant
    DBBalances --> HistoricalBalances
    
    Accountant --> AccountingPot
    AccountingPot --> Reports
    
    Reports --> CSVExporter
    Reports --> Statistics
    DBHistoryEvents --> Statistics
    DBBalances --> Statistics
```

In this pipeline:

- Raw data from exchanges and blockchains is imported and stored in normalized event tables (`history_events`, `evm_transactions`).
- Manual balances tracked by users are stored in timed balances.
- The `Accountant` orchestrates processing of historical events for profit/loss calculation.
- `AccountingPot` represents accounting logic units that process individual events.
- Aggregated balances and reports are generated for display and export.

_Sources: [rotkehlchen/accounting/accountant.py:41-70](), [rotkehlchen/db/history_events.py:1-100](), [rotkehlchen/api/rest.py:635-647]()_

---

## Key Components

### Accountant

The `Accountant` class is the main processing orchestrator for history events and profit/loss calculations. It processes raw financial events into accounting entries, updates cost basis, and generates PnL reports.

```mermaid
classDiagram
    class Accountant {
        -DBHandler db
        -MessagesAggregator msg_aggregator
        -CSVExporter csvexporter
        -List~AccountingPot~ pots
        -Premium premium
        -LRUCacheWithRemove processable_events_cache
        +process_history(start_ts, end_ts, events)
        +export()
        +get_calculated_asset_amount(asset)
    }
    
    class AccountingPot {
        -DBHandler database
        -EVMAccountingAggregators evm_accounting_aggregators
        -MessagesAggregator msg_aggregator
        -int report_id
        +reset(settings, start_ts, end_ts, report_id)
        +process_event(event)
    }
    
    class DBAccountingReports {
        +add_report()
        +get_reports()
        +delete_report()
        +get_report_data()
    }
    
    class CSVExporter {
        +create_zip()
        +export()
    }
    
    Accountant --> "1..*" AccountingPot
    Accountant --> DBAccountingReports
    Accountant --> CSVExporter
```

The `Accountant` manages:

- Loading and caching of accounting rules and events.
- Processing event history within a time range.
- Interaction with price oracles to assign prices for assets.
- Generating finalized reports stored in the database.
- Exporting of reports as CSV for user consumption.

_Sources: [rotkehlchen/accounting/accountant.py:41-70](), [rotkehlchen/db/reports.py:1-50]()_

---

### DBHistoryEvents

`DBHistoryEvents` is the core class responsible for managing all financial event storage and queries. It provides an interface to store trades, transfers, deposits, withdrawals, staking rewards, gas usage, and other blockchain-related events.

```mermaid
graph LR
    subgraph "Event Sources"
        Decoder["Transaction Decoders"]
        Exchange["Exchange Importers"]
        Custom["Custom Events"]
    end
    
    subgraph "DBHistoryEvents"
        Add["add_history_event()"]
        AddMultiple["add_history_events()"]
        Edit["edit_history_event()"]
        Delete["delete_history_events()"]
        Query["get_history_events()"]
    end
    
    subgraph "Database Tables"
        HistoryEventsTable["history_events"]
        ChainEventsInfo["chain_events_info"]
        EthStakingInfo["eth_staking_events_info"]
    end
    
    Decoder --> Add
    Exchange --> AddMultiple
    Custom --> Add
    
    Add --> HistoryEventsTable
    AddMultiple --> HistoryEventsTable
    Edit --> HistoryEventsTable
    Delete --> HistoryEventsTable
    
    Query --> HistoryEventsTable
    Query --> ChainEventsInfo
    Query --> EthStakingInfo
```

Event data is normalized across multiple tables:

- `history_events` table holds generic financial event data.
- `chain_events_info` stores EVM-specific event metadata.
- `eth_staking_events_info` records ETH2 staking-related information.

This system supports detailed filtering, event linking, and normalization for efficient queries.

_Sources: [rotkehlchen/db/history_events.py:1-100](), [rotkehlchen/db/schema.py:300-400]()_

---

### Balance Aggregation

Rotki aggregates balances across chains, exchanges, and manual entries to provide an accurate portfolio snapshot.

The aggregation process involves:

- Querying blockchain balances via `ChainsAggregator`
- Querying exchange balances through `ExchangeManager`
- Loading manually tracked balances from the database
- Detecting and accounting for token holdings
- Converting all balances to user's main currency using current prices obtained via `Inquirer`

```mermaid
sequenceDiagram
    participant API as RestAPI
    participant Rotki as Rotkehlchen
    participant Chains as ChainsAggregator
    participant Exchanges as ExchangeManager
    participant DB as DBHandler
    participant Inquirer as Inquirer
    
    API->>Rotki: query_balances()
    
    Rotki->>Chains: query_balances()
    Chains-->>Rotki: blockchain_balances
    
    Rotki->>Exchanges: query_balances()
    Exchanges-->>Rotki: exchange_balances
    
    Rotki->>DB: get_manually_tracked_balances()
    DB-->>Rotki: manual_balances
    
    Rotki->>Inquirer: find_usd_price()
    Inquirer-->>Rotki: asset_prices
    
    Rotki->>Rotki: combine_balances()
    Rotki-->>API: aggregated_balances
```

This unified balance aggregation enables users to see their total assets and liabilities across all holdings with consistent valuation.

_Sources: [rotkehlchen/api/rest.py:635-647](), [rotkehlchen/rotkehlchen.py:500-600]()_

---

## API Endpoints for Processing

Rotki exposes REST API endpoints to allow external triggers for processing and data retrieval.

```mermaid
graph TD
    subgraph "API Endpoints"
        ProcessHistory["/history<br/>process_history()"]
        QueryBalances["/balances<br/>query_all_balances()"]
        GetReports["/reports<br/>get_reports()"]
        GetEvents["/history/events<br/>get_history_events()"]
    end
    
    subgraph "Async Task System"
        TaskManager["TaskManager<br/>greenlet spawning"]
        TaskResults["task_results dict"]
    end
    
    subgraph "Processing Logic"
        Accountant["Accountant<br/>process_history()"]
        QueryBalances_Logic["Rotkehlchen<br/>query_balances()"]
        DBHistoryEvents["DBHistoryEvents"]
        DBReports["DBAccountingReports"]
    end
    
    ProcessHistory -->|async_query=true| TaskManager
    TaskManager --> Accountant
    Accountant --> TaskResults
    
    QueryBalances -->|async_query=true| TaskManager
    TaskManager --> QueryBalances_Logic
    QueryBalances_Logic --> TaskResults
    
    GetReports --> DBReports
    GetEvents --> DBHistoryEvents
```

| Endpoint | Method | Purpose | Async |
|----------|--------|---------|-------|
| `/api/1/history` | POST | Process financial history and generate PnL report | Yes |
| `/api/1/balances` | GET | Retrieve aggregated balances | Yes |
| `/api/1/history/events` | GET | Query history events with filtering | No |
| `/api/1/reports` | GET | List accounting reports | No |
| `/api/1/reports/<report_id>/data` | GET | Get detailed report data | No |

_Sources: [rotkehlchen/api/rest.py:635-647](), [rotkehlchen/api/rest.py:769-850](), [rotkehlchen/api/v1/resources.py:1-500]()_

---

## Event Processing Flow

When processing history events, Rotki follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RestAPI
    participant TaskManager
    participant Accountant
    participant DBHistoryEvents
    participant AccountingPot
    participant PriceHistorian
    participant DBReports
    
    User->>RestAPI: POST /api/1/history
    RestAPI->>TaskManager: spawn async processing task
    TaskManager-->>User: returns task_id
    
    TaskManager->>Accountant: process_history()
    Accountant->>DBHistoryEvents: get_history_events()
    DBHistoryEvents-->>Accountant: returns sorted events
    
    Accountant->>DBReports: add_report()
    DBReports-->>Accountant: returns report_id
    
    loop For each event in history
        Accountant->>AccountingPot: process_event()
        AccountingPot->>PriceHistorian: query_historical_price()
        PriceHistorian-->>AccountingPot: returns price
        AccountingPot->>AccountingPot: update cost basis & calculate PnL
        AccountingPot-->>Accountant: event processing result
    end
    
    Accountant->>DBReports: save_report_data()
    Accountant-->>TaskManager: complete and return report_id
    
    User->>RestAPI: GET /api/1/tasks/<task_id>
    RestAPI-->>User: completion status and report_id
```

This processing enriches event data with price information, calculates gains/losses, and persists results.

_Sources: [rotkehlchen/api/rest.py:769-850](), [rotkehlchen/accounting/accountant.py:41-70]()_

---

## Database Storage

The Processing system stores data in normalized relational tables:

```mermaid
erDiagram
    history_events ||--o{ chain_events_info : "extends"
    history_events ||--o{ eth_staking_events_info : "extends"
    history_events ||--o{ history_events_mappings : "has"
    
    reports ||--|| report_overviews : "has"
    reports ||--o{ accounting_rule_events : "contains"
    
    timed_balances ||--|| assets : "references"
    timed_balances ||--|| balance_category : "references"
    
    history_events {
        int identifier PK
        int entry_type
        text asset
        real amount
        int timestamp
        text location
        text event_type
        text event_subtype
        text notes
    }
    
    chain_events_info {
        int identifier FK
        text tx_hash
        text counterparty
        text product
        text address
    }
    
    reports {
        int identifier PK
        int timestamp
        int first_processed_timestamp
        int last_processed_timestamp
        text settings
    }
    
    timed_balances {
        text category FK
        int timestamp
        text currency FK
        text amount
        text usd_value
    }
```

| Table | Purpose | Important Fields |
|-------|---------|------------------|
| `history_events` | Stores all financial and blockchain-related events | `identifier` (PK), `timestamp`, `event_type`, `asset`, `amount` |
| `chain_events_info` | Holds EVM-specific metadata for events | `tx_hash`, `counterparty`, `address` |
| `eth_staking_events_info` | ETH2 staking event details | `validator_index`, `exit_blocknumber` |
| `reports` | Stores accounting report metadata | `identifier` (PK), `timestamp`, processing range |
| `report_overviews` | Summary data per accounting report | Total PnL, number of events |
| `timed_balances` | Historical asset balance snapshots | `timestamp`, `currency`, `amount`, `usd_value` |

_Sources: [rotkehlchen/db/schema.py:300-500](), [rotkehlchen/db/history_events.py:1-100]()_

---

## Integration Points

### Data Collection Integration

The Processing and Analysis systems depend on upstream data acquisition to obtain raw data:

- **Blockchain Data:** EVM and other blockchain transaction decoders convert transaction logs into structured events ready for accounting and event history. See [EVM Transaction Decoding](#5.4).
- **Exchange Data:** Exchange integrations import trade and balance histories which are normalized into history events.
- **Manual Entries:** Users can input manual balance adjustments or custom events that are integrated into processing.

### Price Data Integration

All profit/loss and valuation calculations are dependent on price information:

- The `PriceHistorian` provides historical price queries from multiple oracles for event timestamped valuations.
- The `Inquirer` fetches current prices with caching and fallback capabilities.
- This integration ensures accurate cost basis and USD valuation across all assets during processing.

```mermaid
graph LR
    subgraph "Processing"
        AccountingPot["AccountingPot"]
        BalanceAgg["Balance Aggregation"]
    end
    
    subgraph "Price System"
        PriceHistorian["PriceHistorian"]
        Inquirer["Inquirer"]
        Cryptocompare["Cryptocompare"]
        Coingecko["Coingecko"]
    end
    
    AccountingPot -->|query_historical_price| PriceHistorian
    BalanceAgg -->|find_usd_price| Inquirer
    
    PriceHistorian --> Cryptocompare
    PriceHistorian --> Coingecko
    Inquirer --> Cryptocompare
    Inquirer --> Coingecko
```

_Sources: [rotkehlchen/history/price.py:1-100](), [rotkehlchen/inquirer.py:1-100]()_

---

## Report Export

After processing, users can export detailed CSV reports for further analysis or tax purposes via the `CSVExporter`:

```mermaid
graph TD
    User["User Request"]
    RestAPI["RestAPI.export_processed_history_csv()"]
    Accountant["Accountant.export()"]
    CSVExporter["CSVExporter.create_zip()"]
    
    subgraph "Generated Files"
        AllEvents["all_events.csv"]
        Summary["report_overview.csv"]
        PnLReport["pnl_report.csv"]
        MissingPrices["missing_prices.csv"]
    end
    
    User --> RestAPI
    RestAPI --> Accountant
    Accountant --> CSVExporter
    
    CSVExporter --> AllEvents
    CSVExporter --> Summary
    CSVExporter --> PnLReport
    CSVExporter --> MissingPrices
    
    AllEvents -->|"Archived in"| ZIPFile["report.zip"]
    Summary -->|"Archived in"| ZIPFile
    PnLReport -->|"Archived in"| ZIPFile
    MissingPrices -->|"Archived in"| ZIPFile
```

Files generated include:

- `all_events.csv`: All processed financial events with timestamps and asset details
- `report_overview.csv`: Summarizes PnL totals, event counts, and processing parameters
- `pnl_report.csv`: Detailed profit and loss breakdown per event type and asset
- `missing_prices.csv`: Captures asset/timestamp pairs where no price was found

_Sources: [rotkehlchen/accounting/export/csv.py:1-100](), [rotkehlchen/api/rest.py:1000-1100]()_

---

## Conclusion

The Processing and Analysis systems in Rotki provide the essential transformations required to convert heterogeneous raw financial and blockchain data into actionable, comprehensive portfolio insights, accounting reports, and transaction histories.

By orchestrating event normalization, cost basis calculation, PnL reporting, and balance aggregation, these systems form the backbone of the application's value proposition—enabling privacy-preserving, multi-source cryptocurrency portfolio management and tax reporting.

For the internals and technical deep-dives into each subsystem, please consult the following child pages:

- [Accounting and PnL System](#5.1)
- [Historical Event System](#5.2)
- [Balance Aggregation](#5.3)
- [EVM Transaction Decoding](#5.4)

---

# References

- [rotkehlchen/accounting/accountant.py:41-70]()
- [rotkehlchen/db/history_events.py:1-100]()
- [rotkehlchen/api/rest.py:635-647]()
- [rotkehlchen/api/rest.py:769-850]()
- [rotkehlchen/db/schema.py:300-500]()
- [rotkehlchen/accounting/export/csv.py:1-100]()
- [rotkehlchen/history/price.py:1-100]()
- [rotkehlchen/inquirer.py:1-100]()

---

