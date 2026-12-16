<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 3 Portfolio Engine · fetched 2026-11-12 -->

# Portfolio Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts)
- [apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts)
- [apps/tauri/src/commands/alternative_assets.rs](apps/tauri/src/commands/alternative_assets.rs)
- [crates/core/src/accounts/accounts_constants.rs](crates/core/src/accounts/accounts_constants.rs)
- [crates/core/src/activities/compiler.rs](crates/core/src/activities/compiler.rs)
- [crates/core/src/lots/mod.rs](crates/core/src/lots/mod.rs)
- [crates/core/src/portfolio/holdings/holdings_model.rs](crates/core/src/portfolio/holdings/holdings_model.rs)
- [crates/core/src/portfolio/holdings/holdings_service.rs](crates/core/src/portfolio/holdings/holdings_service.rs)
- [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs](crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs)
- [crates/core/src/portfolio/net_worth/net_worth_model.rs](crates/core/src/portfolio/net_worth/net_worth_model.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service.rs](crates/core/src/portfolio/net_worth/net_worth_service.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service_tests.rs](crates/core/src/portfolio/net_worth/net_worth_service_tests.rs)
- [crates/core/src/portfolio/performance/flow_classifier.rs](crates/core/src/portfolio/performance/flow_classifier.rs)
- [crates/core/src/portfolio/performance/mod.rs](crates/core/src/portfolio/performance/mod.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator.rs](crates/core/src/portfolio/snapshot/holdings_calculator.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs](crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs)
- [crates/core/src/portfolio/snapshot/positions_model.rs](crates/core/src/portfolio/snapshot/positions_model.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service.rs](crates/core/src/portfolio/snapshot/snapshot_service.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service_tests.rs](crates/core/src/portfolio/snapshot/snapshot_service_tests.rs)
- [crates/core/src/portfolio/snapshot/snapshot_traits.rs](crates/core/src/portfolio/snapshot/snapshot_traits.rs)
- [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql](crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql)
- [crates/storage-sqlite/src/lots.rs](crates/storage-sqlite/src/lots.rs)
- [crates/storage-sqlite/src/portfolio/snapshot/repository.rs](crates/storage-sqlite/src/portfolio/snapshot/repository.rs)

</details>



The Portfolio Engine is the core computational heart of Wealthfolio. It transforms raw financial activities into a time-series of account states, manages tax lots, calculates live valuations, and derives performance metrics. It is designed to handle multi-currency portfolios with support for both traditional investments and alternative assets.

## Overview Pipeline

The engine operates as a multi-stage pipeline where data flows from activities to snapshots, then to holdings, and finally to performance analytics.

```mermaid
graph TD
    subgraph "Data Ingestion"
        A["Activity (Raw)"] --> B["ActivityService"]
        B --> C["ActivityCompiler"]
    end

    subgraph "State Reconstruction"
        C --> D["HoldingsCalculator"]
        D --> E["AccountStateSnapshot"]
        E --> F["SnapshotRepository"]
    end

    subgraph "Valuation & Analytics"
        F --> G["HoldingsService"]
        G --> H["HoldingsValuationService"]
        H --> I["NetWorthService"]
        H --> J["PerformanceService"]
    end

    subgraph "Storage Entities"
        F -.-> K[("holdings_snapshots")]
        D -.-> L[("lots")]
    end

    style A fill:none
    style K fill:none
    style L fill:none
```
**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:1-115](), [crates/core/src/portfolio/holdings/holdings_service.rs:1-60]()

---

## 3.1 Activity Management & Lifecycle
Activities are the "source of truth" for transaction-based accounts. The `ActivityService` handles the normalization of raw data into a consistent taxonomy (e.g., `BUY`, `SELL`, `DIVIDEND`, `TRANSFER`). Before calculation, the `ActivityCompiler` expands complex activities like DRIPs into their constituent components.

For details, see [Activity Management & Lifecycle](#3.1).

**Sources:** [crates/core/src/activities/compiler.rs:1-50](), [crates/core/src/portfolio/snapshot/snapshot_service.rs:6-8]()

---

## 3.2 Snapshot Engine & Tax Lots
The `SnapshotService` orchestrates the reconstruction of an account's history. It uses the `HoldingsCalculator` state machine to process activities chronologically, maintaining a set of `Lot` records.

*   **Recalculation Modes:** Supports `Full`, `IncrementalFromLast`, and `SinceDate(date)` [crates/core/src/portfolio/snapshot/snapshot_service.rs:32-40]().
*   **Tax Lots:** Tracks acquisition dates and costs per share. It supports FIFO disposal and handles corporate actions like splits via `split_ratio` [crates/storage-sqlite/src/lots.rs:50-55]().
*   **Dual-Write:** The engine writes state both as a JSON blob in `holdings_snapshots` and as relational rows in the `lots` table [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:68-72]().

For details, see [Snapshot Engine & Tax Lots](#3.2).

**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:30-115](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-90](), [crates/storage-sqlite/src/lots.rs:1-56]()

---

## 3.3 Holdings, Valuation & Net Worth
While snapshots store historical "frozen" data (quantities and costs), the `HoldingsService` and `HoldingsValuationService` provide the live view.

*   **Valuation:** Integrates with `FxService` and `QuoteService` to calculate current market values in the user's base currency [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs:10-18]().
*   **Net Worth:** The `NetWorthService` aggregates assets (Investments, Cash, Property, etc.) and liabilities to provide a total wealth summary [crates/core/src/portfolio/net_worth/net_worth_service.rs:29-37]().
*   **Staleness:** Detects stale valuations if market data hasn't been updated within a threshold (default 90 days) [crates/core/src/portfolio/net_worth/net_worth_service.rs:25-26]().

For details, see [Holdings, Valuation & Net Worth](#3.3).

**Sources:** [crates/core/src/portfolio/holdings/holdings_service.rs:23-52](), [crates/core/src/portfolio/net_worth/net_worth_service.rs:1-60]()

---

## 3.4 Performance Analytics
The `PerformanceService` derives return metrics from the historical snapshots and market valuations. It distinguishes between internal flows (e.g., transfers between accounts) and external flows (contributions/withdrawals) using the `FlowClassifier` to ensure accurate return calculations.

*   **Metrics:** Calculates Time-Weighted Return (TWR) and Internal Rate of Return (IRR).
*   **Net Contribution:** Tracks the cumulative capital invested versus current market value [crates/core/src/portfolio/snapshot/positions_model.rs:1-30]().

For details, see [Performance Analytics](#3.4).

**Sources:** [crates/core/src/portfolio/performance/mod.rs:1-50](), [crates/core/src/portfolio/performance/flow_classifier.rs:1-40]()

---

## 3.5 Allocation Targets & Portfolio Rebalancing
The allocation system allows users to define target weights for their portfolio based on asset classifications (Sector, Region, Asset Class). The `DriftService` calculates the variance between current holdings and targets.

*   **Rebalancing:** Uses a greedy optimization algorithm to suggest trades that minimize drift.
*   **Scenarios:** Supports "Cash Flow Only" or "Sell to Rebalance" modes to model different investment strategies.

For details, see [Allocation Targets & Portfolio Rebalancing](#3.5).

**Sources:** [crates/core/src/portfolio/holdings/holdings_model.rs:124-126]()

---

## System Mapping: Code Entities

This diagram maps the high-level Portfolio Engine concepts to the specific Rust traits and structs that implement them.

```mermaid
classDiagram
    class SnapshotServiceTrait {
        <<interface>>
        recalculate_holdings_snapshots()
        get_daily_holdings_snapshots()
    }
    class SnapshotService {
        holdings_calculator: HoldingsCalculator
        snapshot_repository: SnapshotRepositoryTrait
    }
    class HoldingsCalculator {
        fx_service: FxServiceTrait
        transfer_lots_cache: Mutex
        calculate_state()
    }
    class LotRepositoryTrait {
        <<interface>>
        sync_lots_for_account()
        get_asset_lot_view()
    }
    class NetWorthService {
        calculate_market_value()
        categorize_by_asset_kind()
    }

    SnapshotServiceTrait <|.. SnapshotService
    SnapshotService *-- HoldingsCalculator
    SnapshotService --> SnapshotRepositoryTrait
    HoldingsCalculator --> LotRepositoryTrait
    NetWorthService --> SnapshotRepositoryTrait
```
**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:43-115](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-90](), [crates/core/src/portfolio/net_worth/net_worth_service.rs:29-37](), [crates/storage-sqlite/src/lots.rs:108-160]()

---

