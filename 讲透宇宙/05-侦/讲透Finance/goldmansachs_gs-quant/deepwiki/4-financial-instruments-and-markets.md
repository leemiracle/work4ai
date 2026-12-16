<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 4 Financial Instruments and Markets · fetched 2026-11-12 -->

# Financial Instruments and Markets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/assets.py](gs_quant/api/gs/assets.py)
- [gs_quant/datetime/time.py](gs_quant/datetime/time.py)
- [gs_quant/documentation/09_security_master/Security Master SDK.ipynb](gs_quant/documentation/09_security_master/Security Master SDK.ipynb)
- [gs_quant/documentation/09_security_master/Security Master.ipynb](gs_quant/documentation/09_security_master/Security Master.ipynb)
- [gs_quant/markets/baskets.py](gs_quant/markets/baskets.py)
- [gs_quant/markets/indices_utils.py](gs_quant/markets/indices_utils.py)
- [gs_quant/markets/portfolio.py](gs_quant/markets/portfolio.py)
- [gs_quant/markets/position_set.py](gs_quant/markets/position_set.py)
- [gs_quant/markets/securities.py](gs_quant/markets/securities.py)
- [gs_quant/risk/results.py](gs_quant/risk/results.py)
- [gs_quant/test/datetime_/test_time.py](gs_quant/test/datetime_/test_time.py)
- [gs_quant/test/markets/test_portfolio.py](gs_quant/test/markets/test_portfolio.py)
- [gs_quant/test/markets/test_securities.py](gs_quant/test/markets/test_securities.py)
- [gs_quant/test/timeseries/test_measures_factset.py](gs_quant/test/timeseries/test_measures_factset.py)
- [gs_quant/timeseries/measures_factset.py](gs_quant/timeseries/measures_factset.py)

</details>



This page describes the financial instrument abstractions, asset classification system, security lookup interfaces, and portfolio constructs available in gs-quant. It covers how assets are identified, typed, and organized into portfolios, and how instrument definitions are structured.

For pricing and risk calculation using these instruments, see [Risk Management](#5). For custom equity basket creation and lifecycle management, see [Baskets](#4.3). For portfolio reporting and factor risk, see [Portfolio Management](#4.2).

---

## Overview

The financial instruments and markets subsystem sits between the raw API layer and the risk/analytics engines. It provides:

- A shared **asset classification vocabulary** (`AssetClass`, `AssetType`, `Currency`) used across the entire library.
- An **`Asset` class hierarchy** for resolving, identifying, and querying securities.
- A **`SecurityMaster`** interface for looking up securities by any identifier type.
- A **`Portfolio`** container that holds priceable instruments and connects to Marquee portfolios.
- A large library of typed **instrument dataclasses** (e.g. `IRSwap`, `EqOption`, `FXForward`) that flow through the risk calculation pipeline.

**Component Map**

```mermaid
graph TD
    subgraph "gs_quant/target/common.py"
        AssetClass["AssetClass (enum)"]
        AssetType_t["AssetType (enum)"]
        Currency["Currency (enum)"]
        DayCountFraction["DayCountFraction (enum)"]
        BuySell["BuySell (enum)"]
    end

    subgraph "gs_quant/markets/securities.py"
        Asset["Asset (ABC)"]
        SecMasterAsset["SecMasterAsset"]
        SecurityMaster["SecurityMaster"]
        AssetIdentifier["AssetIdentifier (enum)"]
        SecurityIdentifier["SecurityIdentifier (enum)"]
        AssetType_s["AssetType (enum)"]
        ExchangeCode["ExchangeCode (enum)"]
    end

    subgraph "gs_quant/markets/portfolio.py"
        Portfolio["Portfolio"]
    end

    subgraph "gs_quant/instrument/instrument.py"
        Instrument["Instrument (base)"]
    end

    AssetClass --> Asset
    AssetType_t --> Asset
    Asset --> SecMasterAsset
    SecurityMaster --> Asset
    SecurityMaster --> SecMasterAsset
    AssetIdentifier --> SecurityMaster
    SecurityIdentifier --> SecMasterAsset
    Instrument --> Portfolio
    Asset --> Portfolio
```

Sources: [gs_quant/markets/securities.py:57-260](), [gs_quant/markets/portfolio.py:46-75](), [gs_quant/api/gs/assets.py:36-45]()

---

## Asset Classification System

All assets in gs-quant are described by a combination of core enumerations defined in `gs_quant/common.py`.

### `AssetClass`

Broad categorization of the asset. Used to route pricing logic and data queries.

| Value | Description |
|---|---|
| `Equity` | Single stocks, ETFs, indices, baskets |
| `Rates` | Interest rate products |
| `FX` | FX crosses, forwards, options |
| `Credit` | Credit default swaps, bonds |
| `Commod` | Commodity derivatives |
| `Cash` | Cash instruments |

Sources: [gs_quant/markets/securities.py:40-40]()

### `AssetType`

Fine-grained product type within an asset class. The `AssetType` enum in `gs_quant/markets/securities.py` provides a securities-focused vocabulary:

| Value | Meaning |
|---|---|
| `STOCK` | Single Stock |
| `INDEX` | Equity index |
| `CUSTOM_BASKET` | Programmatically managed basket |
| `RESEARCH_BASKET` | GS Investment Research basket |
| `ETF` | Exchange-traded fund |
| `SWAP` | Interest rate swap |
| `FUTURE` | Listed future |
| `OPTION` | Option |

Sources: [gs_quant/markets/securities.py:68-205]()

### `Currency`

ISO 4217 currency codes used throughout instrument definitions, portfolio creation, and pricing.

Sources: [gs_quant/markets/securities.py:40-40]()

---

## Asset Hierarchy

**Class hierarchy: Asset resolution**

```mermaid
classDiagram
    class Entity {
        +id_: str
        +EntityType entity_type
    }
    class Asset {
        +id_: str
        +AssetClass asset_class
        +str name
        +str exchange
        +str currency
        +get_marquee_id() str
        +get_identifiers(as_of) dict
        +get_identifier(id_type, as_of) str
        +get_type() AssetType
    }
    class SecMasterAsset {
        +AssetType __asset_type
        +get_type() AssetType
        +get_marquee_id() str
        +get_identifier(id_type, as_of) str
    }
    class SecurityMaster {
        +get_asset(id_value, id_type, ...) Asset
        +get_many_assets(id_type, id_values, ...) list
        +map(identifiers, ...) DataFrame
        +search(query, ...) list
    }

    Entity <|-- Asset
    Asset <|-- SecMasterAsset
    SecurityMaster ..> Asset : "returns"
```

Sources: [gs_quant/markets/securities.py:260-1000]()

### `Asset` (Abstract Base Class)

`Asset` is the abstract base class for all securities. It provides:

- **`get_identifiers(as_of)`** — returns a `dict` of all known identifier values (TICKER, ISIN, CUSIP, etc.) at the given date.
- **`get_identifier(id_type, as_of)`** — returns a single identifier value for a given `AssetIdentifier` enum member.
- **`get_type()`** — returns the asset category (e.g., STOCK, INDEX).

Sources: [gs_quant/markets/securities.py:260-646]()

### `SecurityMaster`

The `SecurityMaster` class is the main entry point for resolving assets. It interfaces with `GsAssetApi` or `GsSecurityMasterApi` depending on the configured source.

| Method | Description |
|---|---|
| `get_asset(id_value, id_type, ...)` | Resolve a single asset |
| `get_many_assets(id_type, id_values)` | Resolve multiple assets |
| `map(identifiers, ...)` | Map between identifier types |
| `search(query, ...)` | Text search across the security universe |

Sources: [gs_quant/markets/securities.py:870-1100]()

---

## Asset Identifiers

### `AssetIdentifier` — Marquee Asset Service

Used for identifying assets within the Marquee ecosystem.

| Member | String Value | Description |
|---|---|---|
| `MARQUEE_ID` | `"MQID"` | Internal Marquee ID |
| `REUTERS_ID` | `"RIC"` | Reuters Instrument Code |
| `BLOOMBERG_ID` | `"BBID"` | Bloomberg ID + exchange |
| `CUSIP` | `"CUSIP"` | CUSIP code |
| `ISIN` | `"ISIN"` | ISIN |
| `TICKER` | `"TICKER"` | Exchange ticker |

Sources: [gs_quant/markets/securities.py:211-230]()

---

## Portfolio and Position Management

The library provides high-level constructs for managing collections of assets and instruments.

### `Portfolio`

`Portfolio` in `gs_quant/markets/portfolio.py` is the primary container for instruments. It can hold `Instrument` instances and nested `Portfolio` instances.

- **`calc(measures)`** — executes risk calculations across all contained instruments via `PricingContext`.
- **`save(overwrite=False)`** — persists the portfolio and its positions to Marquee via `GsPortfolioApi`.
- **`from_asset_id(asset_id)`** — constructs a portfolio by fetching positions from an existing Marquee asset (like a Basket).

Sources: [gs_quant/markets/portfolio.py:46-400]()

### `PositionSet` and `Position`

Used to define the composition of a portfolio or basket at a specific point in time.

- **`Position`** — Represents a single holding, identified by an asset ID or external identifier, with an associated weight, quantity, or notional.
- **`PositionSet`** — A collection of `Position` objects, often used for rebalancing workflows or historical composition tracking.

Sources: [gs_quant/markets/position_set.py:64-220](), [gs_quant/markets/position_set.py:351-400]()

---

## Baskets

The `Basket` class (extending `Asset`) allows for the creation and management of custom equity baskets.

- **`create()`** — Initializes a new basket on Marquee with a specific composition and methodology.
- **`rebalance()`** — Updates the basket's composition using a `PositionSet`.
- **`get_details()`** — Retrieves metadata, including return type, weighting strategy, and publication parameters.

For details, see [Baskets](#4.3).

Sources: [gs_quant/markets/baskets.py:108-200]()

---

## End-to-End Asset and Portfolio Flow

```mermaid
sequenceDiagram
    participant User
    participant SecurityMaster
    participant GsAssetApi
    participant Portfolio
    participant GsRiskApi

    User->>SecurityMaster: get_asset('GS', AssetIdentifier.TICKER)
    SecurityMaster->>GsAssetApi: query asset by ticker
    GsAssetApi-->>SecurityMaster: GsAsset data
    SecurityMaster-->>User: Asset instance

    User->>Portfolio: Portfolio([Instrument1, Instrument2])
    User->>Portfolio: calc(DollarPrice)
    Portfolio->>GsRiskApi: RiskRequest(instruments)
    GsRiskApi-->>Portfolio: PortfolioRiskResult
    Portfolio-->>User: Results (e.g. Pandas Series/DataFrame)
```

Sources: [gs_quant/markets/securities.py:870-1100](), [gs_quant/markets/portfolio.py:46-400]()

---

