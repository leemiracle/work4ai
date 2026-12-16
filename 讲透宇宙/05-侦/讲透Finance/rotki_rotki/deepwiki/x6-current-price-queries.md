<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Current Price Queries · fetched 2026-11-12 -->

# Current Price Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/base/modules/aerodrome/decoder.py](rotkehlchen/chain/base/modules/aerodrome/decoder.py)
- [rotkehlchen/chain/ethereum/modules/convex/convex_cache.py](rotkehlchen/chain/ethereum/modules/convex/convex_cache.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/chain/evm/decoding/curve/curve_cache.py](rotkehlchen/chain/evm/decoding/curve/curve_cache.py)
- [rotkehlchen/chain/evm/decoding/gearbox/gearbox_cache.py](rotkehlchen/chain/evm/decoding/gearbox/gearbox_cache.py)
- [rotkehlchen/chain/evm/decoding/velodrome/constants.py](rotkehlchen/chain/evm/decoding/velodrome/constants.py)
- [rotkehlchen/chain/evm/decoding/velodrome/decoder.py](rotkehlchen/chain/evm/decoding/velodrome/decoder.py)
- [rotkehlchen/chain/evm/decoding/velodrome/velodrome_cache.py](rotkehlchen/chain/evm/decoding/velodrome/velodrome_cache.py)
- [rotkehlchen/chain/optimism/modules/velodrome/constants.py](rotkehlchen/chain/optimism/modules/velodrome/constants.py)
- [rotkehlchen/chain/optimism/modules/velodrome/decoder.py](rotkehlchen/chain/optimism/modules/velodrome/decoder.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
- [rotkehlchen/externalapis/coingecko.py](rotkehlchen/externalapis/coingecko.py)
- [rotkehlchen/externalapis/cryptocompare.py](rotkehlchen/externalapis/cryptocompare.py)
- [rotkehlchen/externalapis/defillama.py](rotkehlchen/externalapis/defillama.py)
- [rotkehlchen/globaldb/handler.py](rotkehlchen/globaldb/handler.py)
- [rotkehlchen/globaldb/manual_price_oracles.py](rotkehlchen/globaldb/manual_price_oracles.py)
- [rotkehlchen/icons.py](rotkehlchen/icons.py)
- [rotkehlchen/inquirer.py](rotkehlchen/inquirer.py)
- [rotkehlchen/interfaces.py](rotkehlchen/interfaces.py)
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/unit/decoders/test_aerodrome.py](rotkehlchen/tests/unit/decoders/test_aerodrome.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/decoders/test_velodrome.py](rotkehlchen/tests/unit/decoders/test_velodrome.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_cache.py](rotkehlchen/tests/unit/globaldb/test_globaldb_cache.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)

</details>



## Purpose and Scope

This page documents Rotki's current price querying system, which retrieves real-time cryptocurrency and fiat currency prices from multiple external oracles. Current price queries differ from historical price queries (see [Historical Price System](#3.2.3)) in that they fetch the most recent market prices with aggressive caching (5 minutes) to minimize API calls while maintaining reasonable freshness.

The system is built around the `Inquirer` singleton class [rotkehlchen/inquirer.py:95](), which orchestrates queries across multiple price oracles with automatic fallback, rate limit handling, and a sophisticated caching layer. For information about the oracle interface architecture and penalty system, see [Oracle Interface and Fallback Chain](#3.2.1).

Sources: [rotkehlchen/inquirer.py:1-1149]()

---

## Architecture Overview

The current price query system follows a multi-tier architecture with the `Inquirer` class as the central orchestrator, multiple oracle implementations providing price data, and a two-level caching strategy (in-memory + database fallback).

### Core Components

```mermaid
graph TB
    subgraph "Client Layer"
        FindUSDPrice["Inquirer.find_usd_price()"]
        FindPrice["Inquirer.find_price()"]
        QueryPrice["Inquirer.query_current_price()"]
    end
    
    subgraph "Inquirer Singleton"
        CacheCheck["Cache Lookup<br/>_cached_current_price<br/>LRU 512 entries"]
        OracleRouter["Oracle Router<br/>_oracles list"]
        SpecialCases["Special Asset Handler<br/>get_underlying_asset_price()"]
    end
    
    subgraph "Oracle Layer"
        CC["Cryptocompare<br/>_cryptocompare"]
        CG["Coingecko<br/>_coingecko"]
        DL["Defillama<br/>_defillama"]
        UV2["UniswapV2Oracle<br/>_uniswapv2"]
        UV3["UniswapV3Oracle<br/>_uniswapv3"]
        AL["Alchemy<br/>_alchemy"]
        MC["ManualCurrentOracle<br/>_manualcurrent"]
    end
    
    subgraph "Caching & Penalties"
        CachedEntry["CachedPriceEntry<br/>(price, time, oracle)"]
        PenaltyTracker["PenalizablePriceOracleMixin<br/>penalty_info"]
    end
    
    FindUSDPrice --> CacheCheck
    FindPrice --> CacheCheck
    QueryPrice --> CacheCheck
    
    CacheCheck -->|"cache miss or<br/>ignore_cache=True"| OracleRouter
    CacheCheck -->|"cache hit<br/>(< 300s old)"| CachedEntry
    
    OracleRouter --> SpecialCases
    SpecialCases -->|"standard asset"| CC
    SpecialCases -->|"LP tokens, etc"| SpecialCases
    
    OracleRouter --> CC
    OracleRouter --> CG
    OracleRouter --> DL
    OracleRouter --> UV2
    OracleRouter --> UV3
    OracleRouter --> AL
    OracleRouter --> MC
    
    CC --> PenaltyTracker
    CG --> PenaltyTracker
    DL --> PenaltyTracker
    
    OracleRouter --> CachedEntry
```

**Diagram: Current Price Query Architecture**

The `Inquirer` class implements a singleton pattern initialized with all oracle instances. Price queries flow through a cache check first [rotkehlchen/inquirer.py:689-705](), then to the oracle router which tries oracles in the configured order until one succeeds [rotkehlchen/inquirer.py:730-745](). Each successful query is cached for 5 minutes (`CURRENT_PRICE_CACHE_SECS = 300`) [rotkehlchen/inquirer.py:92]().

Sources: [rotkehlchen/inquirer.py:92](), [rotkehlchen/inquirer.py:95-448](), [rotkehlchen/inquirer.py:689-752]()

---

## Oracle Implementations

### Oracle Interface

All current price oracles implement the `CurrentPriceOracleInterface` which defines two key methods:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `query_current_price(from_assets, to_asset)` | Query prices for multiple assets against a single target asset | [rotkehlchen/interfaces.py:151-155]() |
| `rate_limited_in_last(seconds)` | Check if oracle hit rate limits recently | [rotkehlchen/interfaces.py:157-158]() |

Sources: [rotkehlchen/interfaces.py:140-158]()

### Cryptocompare

Cryptocompare is typically the first oracle in the fallback chain. It provides comprehensive coverage of cryptocurrencies and fiat currencies.

```mermaid
graph LR
    subgraph "Cryptocompare API Endpoints"
        PriceEndpoint["CCApiUrl.PRICE<br/>/data/price"]
        MultiPriceEndpoint["CCApiUrl.MULTI_PRICE<br/>/data/pricemulti"]
    end
    
    subgraph "Query Methods"
        QueryCurrent["query_current_price()"]
        QueryMulti["query_multiple_current_prices()"]
    end
    
    subgraph "Special Handling"
        SpecialCases["CRYPTOCOMPARE_SPECIAL_CASES_MAPPING<br/>~130 special mappings"]
        AssetConversion["to_cryptocompare()<br/>symbol conversion"]
    end
    
    subgraph "Rate Limiting"
        RetryLogic["Retry Logic<br/>3 attempts with backoff"]
        RateLimitCheck["RATE_LIMIT_MSG detection"]
        LastRateLimit["last_rate_limit timestamp"]
    end
    
    QueryCurrent --> SpecialCases
    QueryMulti --> SpecialCases
    SpecialCases --> AssetConversion
    
    QueryCurrent --> PriceEndpoint
    QueryMulti --> MultiPriceEndpoint
    
    PriceEndpoint --> RetryLogic
    MultiPriceEndpoint --> RetryLogic
    
    RetryLogic --> RateLimitCheck
    RateLimitCheck --> LastRateLimit
```

**Diagram: Cryptocompare Oracle Flow**

**Key Features:**

1. **Batch Queries**: `query_multiple_current_prices()` can query multiple assets in a single API call using the `pricemulti` endpoint [rotkehlchen/externalapis/cryptocompare.py:302-348]().
2. **Special Cases**: Leveraged tokens and certain Compound tokens are mapped to their underlying assets for pricing via `CRYPTOCOMPARE_SPECIAL_CASES_MAPPING` [rotkehlchen/externalapis/cryptocompare.py:82-165]().
3. **Rate Limit Handling**: Implements a `TokenBucket` rate limiter [rotkehlchen/externalapis/cryptocompare.py:204]() and specific retry logic for the `RATE_LIMIT_MSG` [rotkehlchen/externalapis/cryptocompare.py:327-340]().
4. **Symbol Mapping**: Uses the `cryptocompare` identifier stored in `common_asset_details` table [rotkehlchen/globaldb/handler.py:103]().

Sources: [rotkehlchen/externalapis/cryptocompare.py:82-348](), [rotkehlchen/globaldb/handler.py:102-106]()

### Coingecko

Coingecko serves as the primary fallback oracle, offering broader coverage of smaller-cap tokens and recently launched assets.

**Key Characteristics:**

- Uses Coingecko IDs (e.g., "ethereum" for ETH) [rotkehlchen/externalapis/coingecko.py:41]().
- Maintains a `DELISTED_ASSETS` set to avoid querying delisted tokens [rotkehlchen/externalapis/coingecko.py:48-207]().
- Implements `TokenBucket` rate limiting to respect API tiers [rotkehlchen/externalapis/coingecko.py:236]().
- Resolves asset IDs using the `coingecko` column in the global database [rotkehlchen/globaldb/handler.py:103]().

Sources: [rotkehlchen/externalapis/coingecko.py:33-279](), [rotkehlchen/globaldb/handler.py:102-106]()

### Defillama

Defillama provides chain-specific pricing, particularly useful for assets on chains with limited oracle coverage.

**Chain-Specific Queries:**

```mermaid
graph TB
    QueryPrice["query_current_price()"]
    
    subgraph "Asset Analysis"
        IsEvmToken{"Is EvmToken?"}
        IsSolanaToken{"Is SolanaToken?"}
        GetChainID["Extract chain_id/<br/>mint_address"]
    end
    
    subgraph "API Construction"
        BuildCoins["Build coins param<br/>chain:address format"]
        CoinsEndpoint["/coins/prices/current"]
    end
    
    subgraph "Response Processing"
        ParseJSON["Parse JSON response"]
        ExtractPrice["Extract price from<br/>coins.{id}.price"]
    end
    
    QueryPrice --> IsEvmToken
    IsEvmToken -->|"Yes"| GetChainID
    IsEvmToken -->|"No"| IsSolanaToken
    IsSolanaToken -->|"Yes"| GetChainID
    GetChainID --> BuildCoins
    BuildCoins --> CoinsEndpoint
    CoinsEndpoint --> ParseJSON
    ParseJSON --> ExtractPrice
```

**Diagram: Defillama Price Query Flow**

Defillama uses the `chain:address` format for identifiers [rotkehlchen/externalapis/defillama.py:145](). It handles both EVM tokens [rotkehlchen/externalapis/defillama.py:142-152]() and Solana tokens [rotkehlchen/externalapis/defillama.py:153-157]().

Sources: [rotkehlchen/externalapis/defillama.py:120-191]()

---

## Price Query Flow

### End-to-End Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Inquirer
    participant Cache
    participant Oracle1 as Cryptocompare
    participant Oracle2 as Coingecko
    participant Oracle3 as Defillama
    participant DB as GlobalDB
    
    Client->>Inquirer: find_usd_price(asset)
    Inquirer->>Inquirer: find_price(asset, A_USD)
    
    Inquirer->>Cache: lookup (asset, A_USD)
    
    alt Cache Hit (< 5 min old)
        Cache-->>Inquirer: CachedPriceEntry
        Inquirer-->>Client: price, oracle
    else Cache Miss
        Inquirer->>Inquirer: _query_currency_converters()
        
        Inquirer->>Oracle1: query_current_price([asset], A_USD)
        
        alt Oracle1 Success
            Oracle1-->>Inquirer: {asset: price}
            Inquirer->>Cache: store CachedPriceEntry
            Inquirer-->>Client: price, oracle
        else Oracle1 Failure (rate limit/error)
            Oracle1-->>Inquirer: Exception
            Inquirer->>Oracle2: query_current_price([asset], A_USD)
            
            alt Oracle2 Success
                Oracle2-->>Inquirer: {asset: price}
                Inquirer->>Cache: store CachedPriceEntry
                Inquirer-->>Client: price, oracle
            else Oracle2 Failure
                Oracle2-->>Inquirer: Exception
                Inquirer->>Oracle3: query_current_price([asset], A_USD)
                
                alt Oracle3 Success
                    Oracle3-->>Inquirer: {asset: price}
                    Inquirer->>Cache: store CachedPriceEntry
                    Inquirer-->>Client: price, oracle
                else All Oracles Failed
                    Oracle3-->>Inquirer: Exception
                    Inquirer->>DB: Check manual price
                    
                    alt Manual Price Exists
                        DB-->>Inquirer: manual_price
                        Inquirer-->>Client: price, MANUAL
                    else No Price Available
                        Inquirer-->>Client: ZERO_PRICE
                    end
                end
            end
        end
    end
```

**Diagram: Complete Price Query Sequence**

The `find_price` method [rotkehlchen/inquirer.py:689]() is the primary entry point. It first checks the in-memory `_cached_current_price` [rotkehlchen/inquirer.py:695](). If not found, it iterates through `self._oracles` [rotkehlchen/inquirer.py:730]().

Sources: [rotkehlchen/inquirer.py:689-752]()

---

## Special Asset Pricing

Many asset types require custom pricing logic handled by `get_underlying_asset_price()` [rotkehlchen/inquirer.py:186]().

### Protocol-Based Pricing

```mermaid
graph TB
    GetUnderlyingPrice["get_underlying_asset_price(token)"]
    
    subgraph "Protocol Detection"
        CheckProtocol{"token.protocol"}
    end
    
    subgraph "LP Token Pricing"
        UniswapLike["LP_TOKEN_AS_POOL_PROTOCOLS<br/>• Uniswap V2<br/>• Sushiswap<br/>• Velodrome<br/>etc."]
        CalcLPPrice["lp_price_from_uniswaplike_pool_contract()"]
    end
    
    subgraph "Vault Token Pricing"
        YearnV2["CPT_YEARN_V2"]
        YearnV3["CPT_YEARN_V3"]
        Morpho["CPT_MORPHO"]
        Beefy["CPT_BEEFY_FINANCE"]
        CalcVaultPrice["Query vault exchange rate<br/>price = share_price * underlying_price"]
    end
    
    subgraph "Curve Pricing"
        CurveLend["CPT_CURVE + CURVE_LEND_VAULT_SYMBOL"]
        CurvePool["CPT_CURVE (other)"]
        CalcCurvePrice["get_curve_vault_token_price()/<br/>find_curve_pool_price()"]
    end
    
    subgraph "DEX Position Pricing"
        UniV3["CPT_UNISWAP_V3"]
        UniV4["CPT_UNISWAP_V4"]
        QuickswapV3["CPT_QUICKSWAP_V3"]
        CalcPositionPrice["get_uniswap_v3_position_price()"]
    end
    
    subgraph "Underlying Token Aggregation"
        HasUnderlying{"token.underlying_tokens?"}
        SumPrices["price = Σ(underlying_price * weight)"]
    end
    
    GetUnderlyingPrice --> CheckProtocol
    CheckProtocol --> UniswapLike
    CheckProtocol --> YearnV2
    CheckProtocol --> YearnV3
    CheckProtocol --> Morpho
    CheckProtocol --> Beefy
    CheckProtocol --> CurveLend
    CheckProtocol --> CurvePool
    CheckProtocol --> UniV3
    CheckProtocol --> UniV4
    CheckProtocol --> QuickswapV3
    
    UniswapLike --> CalcLPPrice
    YearnV2 --> CalcVaultPrice
    YearnV3 --> CalcVaultPrice
    Morpho --> CalcVaultPrice
    Beefy --> CalcVaultPrice
    CurveLend --> CalcCurvePrice
    CurvePool --> CalcCurvePrice
    UniV3 --> CalcPositionPrice
    UniV4 --> CalcPositionPrice
    QuickswapV3 --> CalcPositionPrice
    
    CheckProtocol --> HasUnderlying
    HasUnderlying -->|"Yes"| SumPrices
```

**Diagram: Special Asset Pricing Routes**

- **Uniswap V3/V4 Positions**: Priced using `get_uniswap_v3_position_price` [rotkehlchen/inquirer.py:270]() and `get_uniswap_v4_position_price` [rotkehlchen/inquirer.py:274]().
- **Yearn Vaults**: Handled via `convertToAssets` or `pricePerShare` calls [rotkehlchen/inquirer.py:246-258]().
- **Curve Pools**: Priced using `get_curve_vault_token_price` [rotkehlchen/inquirer.py:241]() or by reading cached pool token data [rotkehlchen/inquirer.py:238]().
- **LP Tokens**: Priced via `lp_price_from_uniswaplike_pool_contract` [rotkehlchen/inquirer.py:285]().

Sources: [rotkehlchen/inquirer.py:186-320](), [rotkehlchen/chain/evm/utils.py:286]()

---

## Caching Mechanism

Rotki employs an in-memory `LRUCacheWithRemove` for current prices [rotkehlchen/inquirer.py:172]().

- **TTL**: 5 minutes (`CURRENT_PRICE_CACHE_SECS`) [rotkehlchen/inquirer.py:92]().
- **Key**: A tuple of `(from_asset, to_asset)` [rotkehlchen/inquirer.py:695]().
- **Manual Price Fallback**: If oracles fail, the system queries the `GlobalDB` for manual prices [rotkehlchen/inquirer.py:747-752]().

Sources: [rotkehlchen/inquirer.py:92](), [rotkehlchen/inquirer.py:172](), [rotkehlchen/inquirer.py:689-752]()

---

## Rate Limiting and Penalty System

The `PenalizablePriceOracleMixin` [rotkehlchen/utils/mixins/penalizable_oracle.py:13]() tracks failures and applies penalties.

- **Failure Tracking**: Oracles note failures via `note_failure_or_penalize()` [rotkehlchen/utils/mixins/penalizable_oracle.py:41]().
- **Penalization**: After 3 consecutive failures, an oracle is penalized for 24 hours [rotkehlchen/utils/mixins/penalizable_oracle.py:41]().
- **Rate Limit Check**: `rate_limited_in_last()` checks if an oracle was rate-limited within a specific window (default 60s) [rotkehlchen/utils/mixins/penalizable_oracle.py:41]().

Sources: [rotkehlchen/utils/mixins/penalizable_oracle.py:13-41](), [rotkehlchen/inquirer.py:731-732]()

---

