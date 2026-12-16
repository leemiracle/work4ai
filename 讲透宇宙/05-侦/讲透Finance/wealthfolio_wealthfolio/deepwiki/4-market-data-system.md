<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 4 Market Data System · fetched 2026-11-12 -->

# Market Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/assets/alternative_assets_service.rs](crates/core/src/assets/alternative_assets_service.rs)
- [crates/core/src/assets/assets_traits.rs](crates/core/src/assets/assets_traits.rs)
- [crates/core/src/quotes/client.rs](crates/core/src/quotes/client.rs)
- [crates/core/src/quotes/service_tests.rs](crates/core/src/quotes/service_tests.rs)
- [crates/core/src/quotes/store.rs](crates/core/src/quotes/store.rs)
- [crates/core/src/quotes/sync.rs](crates/core/src/quotes/sync.rs)
- [crates/core/src/quotes/sync_state.rs](crates/core/src/quotes/sync_state.rs)
- [crates/market-data/Cargo.toml](crates/market-data/Cargo.toml)
- [crates/market-data/src/lib.rs](crates/market-data/src/lib.rs)
- [crates/market-data/src/models/mod.rs](crates/market-data/src/models/mod.rs)
- [crates/market-data/src/models/quote.rs](crates/market-data/src/models/quote.rs)
- [crates/market-data/src/provider/alpha_vantage/mod.rs](crates/market-data/src/provider/alpha_vantage/mod.rs)
- [crates/market-data/src/provider/boerse_frankfurt/mod.rs](crates/market-data/src/provider/boerse_frankfurt/mod.rs)
- [crates/market-data/src/provider/finnhub/mod.rs](crates/market-data/src/provider/finnhub/mod.rs)
- [crates/market-data/src/provider/marketdata_app/mod.rs](crates/market-data/src/provider/marketdata_app/mod.rs)
- [crates/market-data/src/provider/metal_price_api/mod.rs](crates/market-data/src/provider/metal_price_api/mod.rs)
- [crates/market-data/src/provider/mod.rs](crates/market-data/src/provider/mod.rs)
- [crates/market-data/src/provider/openfigi/mod.rs](crates/market-data/src/provider/openfigi/mod.rs)
- [crates/market-data/src/provider/us_treasury_calc/mod.rs](crates/market-data/src/provider/us_treasury_calc/mod.rs)
- [crates/market-data/src/provider/yahoo/mod.rs](crates/market-data/src/provider/yahoo/mod.rs)
- [crates/market-data/src/registry/provider_registry.rs](crates/market-data/src/registry/provider_registry.rs)
- [crates/market-data/src/resolver/asset_resolver.rs](crates/market-data/src/resolver/asset_resolver.rs)
- [crates/market-data/src/resolver/chain.rs](crates/market-data/src/resolver/chain.rs)
- [crates/market-data/src/resolver/mod.rs](crates/market-data/src/resolver/mod.rs)
- [crates/market-data/src/resolver/rules_resolver.rs](crates/market-data/src/resolver/rules_resolver.rs)
- [crates/storage-sqlite/src/assets/repository.rs](crates/storage-sqlite/src/assets/repository.rs)
- [crates/storage-sqlite/src/market_data/model.rs](crates/storage-sqlite/src/market_data/model.rs)
- [crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs](crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs)
- [crates/storage-sqlite/src/market_data/repository.rs](crates/storage-sqlite/src/market_data/repository.rs)

</details>



The **Market Data System** is responsible for the ingestion, normalization, and persistence of financial instrument prices (quotes), exchange rates (FX), and asset metadata. It is architected as a decoupled pipeline that bridges external providers (e.g., Yahoo Finance, Alpha Vantage) with the local portfolio calculation engine.

The system is split into two primary layers:
1.  **Market Data Crate (`wealthfolio-market-data`)**: A standalone Rust library that abstracts third-party APIs into a unified interface with built-in resilience (rate limiting, circuit breaking).
2.  **Quote Service (`wealthfolio-core`)**: The domain layer that orchestrates synchronization based on portfolio activities and manages local SQLite storage.

### High-Level Architecture

The following diagram illustrates the flow from a sync trigger to the storage of a quote.

**Market Data Flow Diagram**
```mermaid
graph TD
    subgraph "Core Domain Layer"
        QS["QuoteSyncService"] -- "plans sync" --> SSP["SyncPlanningInputs"]
        QS -- "calls" --> MDC["MarketDataClient (Facade)"]
    end

    subgraph "Market Data Layer (wealthfolio-market-data)"
        MDC -- "orchestrates" --> PR["ProviderRegistry"]
        PR -- "resolves symbol" --> RC["ResolverChain"]
        PR -- "checks" --> CB["CircuitBreaker"]
        PR -- "applies" --> RL["RateLimiter"]
        
        PR -- "fetches" --> YP["YahooProvider"]
        PR -- "fetches" --> AV["AlphaVantageProvider"]
        PR -- "fetches" --> MP["MetalPriceApiProvider"]
    end

    subgraph "Storage Layer"
        QS -- "persists" --> QStore["QuoteStore (SQLite)"]
    end

    YP --> |Raw JSON| MDC
    AV --> |Raw JSON| MDC
    MDC -- "converts to" --> CoreQuote["core::Quote"]
    CoreQuote --> QStore
```
**Sources:** [crates/core/src/quotes/sync.rs:9-16](), [crates/core/src/quotes/client.rs:9-23](), [crates/market-data/src/registry/provider_registry.rs:29-38]()

---

### Core Components

#### Market Data Providers
The system supports a wide array of providers, each specialized for different asset classes (Equities, Crypto, Metals, Bonds). These are abstracted via the `MarketDataProvider` trait.
*   **Orchestration**: The `ProviderRegistry` manages failover logic, ensuring that if one provider fails (e.g., rate limit reached), the system attempts to fetch from the next available provider.
*   **Symbol Resolution**: The `SymbolResolver` chain converts internal asset identifiers into provider-specific symbols (e.g., converting a Toronto Stock Exchange asset to the `SHOP.TO` format for Yahoo).

For details, see [Market Data Providers](#4.1).

#### Quote Synchronization & Storage
The synchronization logic is **activity-driven**. Instead of fetching data for all assets indefinitely, the system calculates "sync windows" based on the first and last activity dates for a given holding.
*   **Sync State**: Tracks the `last_quote_date` and `data_source` per asset to allow incremental updates.
*   **Gap Filling**: Implements a carry-forward algorithm to handle non-trading days (weekends/holidays) by using the last known price.
*   **Persistence**: Quotes are stored in the `quotes` table via the `QuoteStore` trait, with `MANUAL` overrides taking priority over provider-sourced data.

For details, see [Quote Sync, Storage & Custom Providers](#4.2).

---

### Data Normalization (Code Entity Mapping)

The system maps external provider data structures to internal domain models to ensure the Portfolio Engine receives consistent data regardless of the source.

| Code Entity | Purpose | Source File |
| :--- | :--- | :--- |
| `QuoteContext` | Encapsulates instrument details (Symbol, MIC, Type) for fetching. | [crates/market-data/src/models/mod.rs:22-25]() |
| `ProviderInstrument` | Provider-specific symbol format (e.g., `FxPair`, `CryptoSymbol`). | [crates/market-data/src/models/mod.rs:23-23]() |
| `Quote` (Market) | Raw price data from the `market-data` crate. | [crates/market-data/src/models/quote.rs:1-20]() |
| `Quote` (Core) | Normalized domain model used for portfolio calculations. | [crates/core/src/quotes/model.rs:36-36]() |
| `SyncMode` | Determines if sync is `Incremental`, `RefetchRecent`, or `Backfill`. | [crates/core/src/quotes/sync_state.rs:22-47]() |

**Bridge: Provider to Core Mapping**
```mermaid
classDiagram
    class YahooProvider {
        +get_historical_quotes()
        -fetch_crumb()
    }
    class ProviderRegistry {
        +fetch_quotes(context, start, end)
        -ordered_providers()
    }
    class MarketDataClient {
        +fetch_quotes()
        -create_provider()
    }
    class QuoteSyncService {
        +sync_quotes()
        -calculate_sync_window()
    }

    YahooProvider ..> ProviderRegistry : Implements MarketDataProvider
    ProviderRegistry --> MarketDataClient : Injected into
    MarketDataClient --> QuoteSyncService : Facade for
```
**Sources:** [crates/market-data/src/provider/yahoo/mod.rs:81-93](), [crates/market-data/src/registry/provider_registry.rs:124-129](), [crates/core/src/quotes/client.rs:98-101](), [crates/core/src/quotes/sync.rs:3-5]()

### Sync Categorization Logic
The `QuoteSyncService` categorizes assets to optimize network usage:
*   **`Active`**: Assets currently held in a portfolio.
*   **`RecentlyClosed`**: Assets sold recently (syncs for a grace period to capture final price movements).
*   **`NeedsBackfill`**: Assets where new historical activities were added, requiring older price data.
*   **`Closed`**: Assets no longer held; synchronization is suspended to save API credits.

**Sources:** [crates/core/src/quotes/sync_state.rs:142-153](), [crates/core/src/quotes/sync.rs:104-109]()

---

