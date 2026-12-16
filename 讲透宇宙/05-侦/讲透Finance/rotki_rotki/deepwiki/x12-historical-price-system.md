<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Historical Price System · fetched 2026-11-12 -->

# Historical Price System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rotkehlchen/accounting/accountant.py](rotkehlchen/accounting/accountant.py)
- [rotkehlchen/balances/historical.py](rotkehlchen/balances/historical.py)
- [rotkehlchen/exchanges/data_structures.py](rotkehlchen/exchanges/data_structures.py)
- [rotkehlchen/history/price.py](rotkehlchen/history/price.py)
- [rotkehlchen/history/types.py](rotkehlchen/history/types.py)
- [rotkehlchen/tasks/historical_balances.py](rotkehlchen/tasks/historical_balances.py)
- [rotkehlchen/tests/api/test_balances.py](rotkehlchen/tests/api/test_balances.py)
- [rotkehlchen/tests/api/test_historical_balances.py](rotkehlchen/tests/api/test_historical_balances.py)
- [rotkehlchen/tests/api/test_manually_tracked_balances.py](rotkehlchen/tests/api/test_manually_tracked_balances.py)
- [rotkehlchen/tests/api/test_periodic.py](rotkehlchen/tests/api/test_periodic.py)
- [rotkehlchen/tests/api/test_statistics.py](rotkehlchen/tests/api/test_statistics.py)
- [rotkehlchen/tests/fixtures/accounting.py](rotkehlchen/tests/fixtures/accounting.py)
- [rotkehlchen/tests/fixtures/blockchain.py](rotkehlchen/tests/fixtures/blockchain.py)
- [rotkehlchen/tests/fixtures/history.py](rotkehlchen/tests/fixtures/history.py)
- [rotkehlchen/tests/fixtures/rotkehlchen.py](rotkehlchen/tests/fixtures/rotkehlchen.py)
- [rotkehlchen/tests/unit/test_historical_balances.py](rotkehlchen/tests/unit/test_historical_balances.py)
- [rotkehlchen/tests/unit/test_price_historian.py](rotkehlchen/tests/unit/test_price_historian.py)
- [rotkehlchen/tests/utils/blockchain.py](rotkehlchen/tests/utils/blockchain.py)
- [rotkehlchen/tests/utils/rotkehlchen.py](rotkehlchen/tests/utils/rotkehlchen.py)

</details>



## Purpose and Scope

The Historical Price System is responsible for retrieving asset prices at specific timestamps from external price oracles and caching them in the database. This system enables accurate historical accounting, profit/loss calculations, and portfolio valuation at any point in time.

For current (real-time) price queries, see [Current Price Queries](#3.2.2). For special pricing logic applied to DeFi assets, see [Special Asset Pricing](#3.2.4).

**Sources:** [rotkehlchen/history/price.py:1-68](), [rotkehlchen/history/types.py:1-83]()

---

## System Architecture

The Historical Price System consists of three main layers: the `PriceHistorian` singleton that orchestrates queries, a set of oracle implementations that fetch prices from external sources, and a database caching layer that stores results.

```mermaid
graph TB
    subgraph "Query Interface"
        PriceHistorian["PriceHistorian<br/>(Singleton)"]
        query_historical_price["query_historical_price()"]
        query_multiple_prices["query_multiple_prices()"]
    end
    
    subgraph "Oracle Layer"
        Cryptocompare["Cryptocompare<br/>query_historical_price()"]
        Coingecko["Coingecko<br/>query_historical_price()"]
        Defillama["Defillama<br/>query_historical_price()"]
        UniswapV2["UniswapV2Oracle<br/>query_historical_price()"]
        UniswapV3["UniswapV3Oracle<br/>query_historical_price()"]
        Alchemy["Alchemy<br/>query_historical_price()"]
    end
    
    subgraph "Caching Layer"
        GlobalDB[("GlobalDBHandler<br/>price_history table")]
        CacheAPI["get_historical_price()<br/>add_historical_prices()"]
    end
    
    subgraph "Special Handlers"
        SpecialAssets["get_price_for_special_asset()<br/>ETH2, KFEE, Uniswap LPs"]
        ForexAPI["query_historical_fiat_exchange_rates()<br/>xratescom"]
    end
    
    PriceHistorian --> query_historical_price
    PriceHistorian --> query_multiple_prices
    
    query_historical_price --> SpecialAssets
    query_historical_price --> ForexAPI
    query_historical_price --> GlobalDB
    
    query_historical_price --> Cryptocompare
    query_historical_price --> Coingecko
    query_historical_price --> Defillama
    query_historical_price --> UniswapV2
    query_historical_price --> UniswapV3
    query_historical_price --> Alchemy
    
    Cryptocompare --> CacheAPI
    Coingecko --> CacheAPI
    Defillama --> CacheAPI
    UniswapV2 --> CacheAPI
    UniswapV3 --> CacheAPI
    
    CacheAPI --> GlobalDB
```

**Sources:** [rotkehlchen/history/price.py:68-110](), [rotkehlchen/history/types.py:16-42](), [rotkehlchen/globaldb/handler.py:1-50]()

---

## PriceHistorian Singleton

The `PriceHistorian` class is a singleton that manages historical price queries across multiple oracles. It maintains references to all oracle instances and coordinates the query process. It uses an internal `HistoricalOracleState` to ensure thread-safe swaps of oracle ordering.

### Initialization

The singleton is initialized once with all required oracle instances:

```mermaid
graph LR
    Init["PriceHistorian.__new__()"]
    Oracles["Oracle Instances:<br/>_cryptocompare<br/>_coingecko<br/>_defillama<br/>_alchemy<br/>_moralis<br/>_uniswapv2<br/>_uniswapv3"]
    Order["set_oracles_order()"]
    State["HistoricalOracleState"]
    
    Init --> Oracles
    Oracles --> Order
    Order --> State
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `_cryptocompare` | `Cryptocompare` | Cryptocompare oracle instance [rotkehlchen/history/price.py:93]() |
| `_coingecko` | `Coingecko` | Coingecko oracle instance [rotkehlchen/history/price.py:94]() |
| `_defillama` | `Defillama` | Defillama oracle instance [rotkehlchen/history/price.py:95]() |
| `_alchemy` | `Alchemy` | Alchemy oracle instance [rotkehlchen/history/price.py:96]() |
| `_moralis` | `Moralis` | Moralis oracle instance [rotkehlchen/history/price.py:97]() |
| `_uniswapv2` | `UniswapV2Oracle` | Uniswap V2 on-chain oracle [rotkehlchen/history/price.py:98]() |
| `_uniswapv3` | `UniswapV3Oracle` | Uniswap V3 on-chain oracle [rotkehlchen/history/price.py:99]() |
| `_oracle_state` | `HistoricalOracleState` | Immutable tuple of active oracles and their instances [rotkehlchen/history/price.py:80-89]() |

**Sources:** [rotkehlchen/history/price.py:80-135](), [rotkehlchen/tests/fixtures/history.py:121-162]()

---

## Oracle System

All historical price oracles implement the `HistoricalPriceOracleInstance` protocol, providing `query_historical_price` and `can_query_history` methods.

```mermaid
graph TB
    Interface["HistoricalPriceOracleInstance<br/>(Protocol)"]
    
    Interface --> CC["Cryptocompare"]
    Interface --> CG["Coingecko"]
    Interface --> DF["Defillama"]
    Interface --> AL["Alchemy"]
    Interface --> UV2["UniswapV2Oracle"]
    Interface --> UV3["UniswapV3Oracle"]
    
    CC --> CCMethods["query_historical_price()<br/>can_query_history()"]
    CG --> CGMethods["query_historical_price()<br/>can_query_history()"]
    DF --> DFMethods["query_historical_price()<br/>can_query_history()"]
    UV2 --> UV2Methods["query_historical_price()<br/>can_query_history()"]
    UV3 --> UV3Methods["query_historical_price()<br/>can_query_history()"]
```

### HistoricalPriceOracle Enum

The system supports the following oracles, defined in `HistoricalPriceOracle`:

| Oracle | Value | Type | Description |
|--------|-------|------|-------------|
| `CRYPTOCOMPARE` | 3 | External API | Primary crypto source [rotkehlchen/history/types.py:22]() |
| `COINGECKO` | 2 | External API | Fallback crypto source [rotkehlchen/history/types.py:21]() |
| `DEFILLAMA` | 6 | External API | DeFi specific prices [rotkehlchen/history/types.py:25]() |
| `UNISWAPV2` | 7 | On-chain | Ethereum DEX historical prices [rotkehlchen/history/types.py:26]() |
| `UNISWAPV3` | 8 | On-chain | Ethereum DEX historical prices [rotkehlchen/history/types.py:27]() |
| `ALCHEMY` | 9 | External API | EVM token prices via Alchemy [rotkehlchen/history/types.py:28]() |
| `MORALIS` | 10 | External API | EVM token prices via Moralis [rotkehlchen/history/types.py:29]() |

**Sources:** [rotkehlchen/history/types.py:19-42](), [rotkehlchen/history/price.py:148-166]()

---

## Database Caching

Historical prices are cached in the `price_history` table in the GlobalDB to minimize external API calls.

### HistoricalPrice Data Structure

```mermaid
graph LR
    HP["HistoricalPrice<br/>(NamedTuple)"]
    HP --> from["from_asset: Asset"]
    HP --> to["to_asset: Asset"]
    HP --> source["source: HistoricalPriceOracle"]
    HP --> ts["timestamp: Timestamp"]
    HP --> price["price: Price"]
```

| Field | Type | Description |
|-------|------|-------------|
| `from_asset` | `Asset` | Asset being priced |
| `to_asset` | `Asset` | Asset denomination |
| `source` | `HistoricalPriceOracle` | Oracle that provided the price |
| `timestamp` | `Timestamp` | Unix timestamp of the price |
| `price` | `Price` | The price value |

### Cache Operations

The `GlobalDBHandler` provides methods for managing cached prices:

- `GlobalDBHandler.get_historical_price()`: Retrieves cached price within `max_seconds_distance` [rotkehlchen/history/price.py:181-186]().
- `GlobalDBHandler.add_historical_prices()`: Stores new price entries [rotkehlchen/history/price.py:328]().

**Sources:** [rotkehlchen/history/types.py:45-82](), [rotkehlchen/history/price.py:168-193]()

---

## Historical Price Query Flow

The following sequence diagram illustrates how a historical price query is processed:

```mermaid
sequenceDiagram
    participant Client
    participant PriceHistorian
    participant SpecialAssets
    participant Cache as "GlobalDB Cache"
    participant Oracle1 as "Oracle 1"
    participant Oracle2 as "Oracle 2"
    
    Client->>PriceHistorian: query_historical_price(from_asset, to_asset, timestamp)
    
    alt Same Asset
        PriceHistorian-->>Client: Price(ONE)
    end
    
    PriceHistorian->>SpecialAssets: get_price_for_special_asset()
    alt Is Special Asset (ETH2, KFEE, Uniswap LP)
        SpecialAssets-->>PriceHistorian: Price
        PriceHistorian-->>Client: Price
    end
    
    PriceHistorian->>Cache: get_historical_price(max_seconds_distance=3600)
    alt Cache Hit
        Cache-->>PriceHistorian: HistoricalPrice
        PriceHistorian-->>Client: Price
    end
    
    loop For Each Oracle in State.instances
        PriceHistorian->>Oracle1: can_query_history()
        alt Can Query
            PriceHistorian->>Oracle1: query_historical_price()
            alt Success
                Oracle1-->>PriceHistorian: Price
                PriceHistorian->>Cache: add_historical_prices()
                PriceHistorian-->>Client: Price
            else Failure
                Oracle1-->>PriceHistorian: Error
                PriceHistorian->>Oracle2: Try next oracle
            end
        end
    end
```

**Sources:** [rotkehlchen/history/price.py:227-346](), [rotkehlchen/tests/utils/history.py:1-50]()

---

## Special Asset Handling

Certain assets require special handling where their price is derived from another asset or a specific protocol calculation.

### Special Asset Categories

| Special Case | Identifier Check | Handling |
|--------------|------------------|----------|
| **ETH2** | `from_asset == A_ETH2` | Query **ETH** price instead [rotkehlchen/history/price.py:151-158]() |
| **KFEE** | `from_asset == A_KFEE` | Returns fixed price of **$0.01** [rotkehlchen/history/price.py:159-166]() |
| **EURe** | `asset_in_collection(id=240)` | Query **EUR** price instead [rotkehlchen/history/price.py:167-174]() |
| **Uniswap V2 LP** | `CPT_UNISWAP_V2` | Derives price from pool contract reserves [rotkehlchen/history/price.py:180-193]() |
| **Uniswap V3** | `CPT_UNISWAP_V3` | Calculates price for a specific range position [rotkehlchen/history/price.py:194-206]() |

**Sources:** [rotkehlchen/history/price.py:149-225](), [rotkehlchen/chain/evm/utils.py:12-13]()

---

## Query Performance and Caching Strategy

### Cache Hit Strategy

The system uses a hierarchical approach to minimize external queries:

1. **Exact Match**: Check for price at exact timestamp.
2. **Tolerance Window**: Check for price within `max_seconds_distance` (default: 1 hour).
3. **Oracle Query**: Query external oracles if no cache hit.
4. **Cache Store**: Store result for future queries.

### Multiple Price Queries

For batch price queries, the `query_multiple_prices()` method efficiently retrieves prices for multiple assets. It emits progress updates via `WSMessageType.PROGRESS_UPDATE` to keep the UI responsive during long-running tasks.

**Sources:** [rotkehlchen/history/price.py:348-399](), [rotkehlchen/api/websockets/typedefs.py:5-8]()

---

## Error Handling and Rate Limiting

The system tracks rate limiting per oracle to avoid redundant failing requests.

| Component | Logic |
|-----------|-------|
| **Rate Limit Check** | `PriceHistorian` checks if an oracle was rate limited recently before querying [rotkehlchen/history/price.py:312-316](). |
| **Fallback** | If an oracle fails with `RemoteError` or `NoPriceForGivenTimestamp`, the historian moves to the next oracle in the prioritized list [rotkehlchen/history/price.py:330-344](). |
| **Default Prices** | `query_price_or_use_default` provides a fallback `default_value` if all oracles fail [rotkehlchen/history/price.py:56-77](). |

**Sources:** [rotkehlchen/history/price.py:56-77](), [rotkehlchen/history/price.py:300-346]()

---

