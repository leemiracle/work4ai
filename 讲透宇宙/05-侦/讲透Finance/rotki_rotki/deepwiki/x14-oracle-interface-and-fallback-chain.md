<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Oracle Interface and Fallback Chain · fetched 2026-11-12 -->

# Oracle Interface and Fallback Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/accounting/accountant.py](rotkehlchen/accounting/accountant.py)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
- [rotkehlchen/constants/misc.py](rotkehlchen/constants/misc.py)
- [rotkehlchen/data_migrations/migrations/migration_3.py](rotkehlchen/data_migrations/migrations/migration_3.py)
- [rotkehlchen/exchanges/data_structures.py](rotkehlchen/exchanges/data_structures.py)
- [rotkehlchen/externalapis/coingecko.py](rotkehlchen/externalapis/coingecko.py)
- [rotkehlchen/externalapis/cryptocompare.py](rotkehlchen/externalapis/cryptocompare.py)
- [rotkehlchen/externalapis/defillama.py](rotkehlchen/externalapis/defillama.py)
- [rotkehlchen/globaldb/handler.py](rotkehlchen/globaldb/handler.py)
- [rotkehlchen/globaldb/manual_price_oracles.py](rotkehlchen/globaldb/manual_price_oracles.py)
- [rotkehlchen/history/price.py](rotkehlchen/history/price.py)
- [rotkehlchen/history/types.py](rotkehlchen/history/types.py)
- [rotkehlchen/icons.py](rotkehlchen/icons.py)
- [rotkehlchen/inquirer.py](rotkehlchen/inquirer.py)
- [rotkehlchen/interfaces.py](rotkehlchen/interfaces.py)
- [rotkehlchen/tests/api/test_assets.py](rotkehlchen/tests/api/test_assets.py)
- [rotkehlchen/tests/api/test_assets_updates.py](rotkehlchen/tests/api/test_assets_updates.py)
- [rotkehlchen/tests/api/test_balances.py](rotkehlchen/tests/api/test_balances.py)
- [rotkehlchen/tests/api/test_current_assets_price.py](rotkehlchen/tests/api/test_current_assets_price.py)
- [rotkehlchen/tests/api/test_icons.py](rotkehlchen/tests/api/test_icons.py)
- [rotkehlchen/tests/api/test_manually_tracked_balances.py](rotkehlchen/tests/api/test_manually_tracked_balances.py)
- [rotkehlchen/tests/api/test_periodic.py](rotkehlchen/tests/api/test_periodic.py)
- [rotkehlchen/tests/api/test_statistics.py](rotkehlchen/tests/api/test_statistics.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/fixtures/accounting.py](rotkehlchen/tests/fixtures/accounting.py)
- [rotkehlchen/tests/fixtures/blockchain.py](rotkehlchen/tests/fixtures/blockchain.py)
- [rotkehlchen/tests/fixtures/history.py](rotkehlchen/tests/fixtures/history.py)
- [rotkehlchen/tests/fixtures/rotkehlchen.py](rotkehlchen/tests/fixtures/rotkehlchen.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)
- [rotkehlchen/tests/unit/test_price_historian.py](rotkehlchen/tests/unit/test_price_historian.py)
- [rotkehlchen/tests/utils/blockchain.py](rotkehlchen/tests/utils/blockchain.py)
- [rotkehlchen/tests/utils/rotkehlchen.py](rotkehlchen/tests/utils/rotkehlchen.py)

</details>



**Purpose**: This page documents the oracle interface contracts and the fallback chain mechanism that Rotki uses to query asset prices from multiple data sources with automatic failover. The system tries oracles in a configurable order until a price is found, implementing rate limit detection and penalty systems to ensure reliable price data.

For information about specific price oracles (Cryptocompare, Coingecko, Defillama, DEX oracles), see [Current Price Queries](#3.2.2) and [Historical Price System](#3.2.3).

---

## Oracle Interface Architecture

Rotki defines two primary interface contracts for price oracles:

- `CurrentPriceOracleInterface` for querying current prices
- `HistoricalPriceOracleInterface` extending the current interface for querying historical prices at specific timestamps

### Current Price Oracle Interface

```mermaid
graph TB
    subgraph "Interface Contract"
        CPOI["CurrentPriceOracleInterface<br/>rotkehlchen/interfaces.py"]
    end
    
    subgraph "Core Methods"
        QCP["query_current_price()<br/>Single asset price query"]
        QMCP["query_multiple_current_prices()<br/>Batch price query"]
        RLL["rate_limited_in_last()<br/>Rate limit tracking"]
    end
    
    subgraph "Implementation Classes"
        CC["Cryptocompare"]
        CG["Coingecko"]
        DL["Defillama"]
        UV2["UniswapV2Oracle"]
        UV3["UniswapV3Oracle"]
        MCO["ManualCurrentOracle"]
    end
    
    CPOI --> QCP
    CPOI --> QMCP
    CPOI --> RLL
    
    CC -.implements.-> CPOI
    CG -.implements.-> CPOI
    DL -.implements.-> CPOI
    UV2 -.implements.-> CPOI
    UV3 -.implements.-> CPOI
    MCO -.implements.-> CPOI
```

All current price oracles implement the following methods:

| Method                    | Parameters              | Returns                    | Purpose                                 |
|---------------------------|-------------------------|----------------------------|-----------------------------------------|
| `query_current_price`      | `from_asset`, `to_asset`| `Price`                    | Query price for single asset pair       |
| `query_multiple_current_prices` | `from_assets`, `to_asset` | `dict[Asset, Price]`  | Batch query multiple assets             |
| `rate_limited_in_last`     | `seconds`               | `bool`                     | Check if oracle was rate limited recently |

**Sources**: [rotkehlchen/interfaces.py:28-91](), [rotkehlchen/inquirer.py:186-193]()

### Historical Price Oracle Interface

```mermaid
graph TB
    subgraph "Interface Hierarchy"
        CPOI["CurrentPriceOracleInterface"]
        HPOI["HistoricalPriceOracleInterface<br/>Extends current interface"]
    end
    
    subgraph "Additional Methods"
        CQH["can_query_history()<br/>Check oracle supports timestamp"]
        QHP["query_historical_price()<br/>Query price at timestamp"]
    end
    
    subgraph "Historical Oracle Implementations"
        HCC["Cryptocompare"]
        HCG["Coingecko"]
        HDL["Defillama"]
        HUV2["UniswapV2Oracle"]
        HUV3["UniswapV3Oracle"]
        HAL["Alchemy"]
    end
    
    CPOI --> HPOI
    HPOI --> CQH
    HPOI --> QHP
    
    HCC -.implements.-> HPOI
    HCG -.implements.-> HPOI
    HDL -.implements.-> HPOI
    HUV2 -.implements.-> HPOI
    HUV3 -.implements.-> HPOI
    HAL -.implements.-> HPOI
```

Methods added by the historical interface:

| Method                 | Parameters                       | Returns    | Purpose                                |
|------------------------|--------------------------------|------------|----------------------------------------|
| `can_query_history`    | `from_asset`, `to_asset`, `timestamp`, `seconds` | `bool`   | Checks if oracle can provide historical price |
| `query_historical_price` | `from_asset`, `to_asset`, `timestamp` | `Price`| Queries price at a specific timestamp     |

**Sources**: [rotkehlchen/interfaces.py:93-148](), [rotkehlchen/history/types.py:1-83]()

---

## Oracle Enumeration and Types

Rotki defines enums representing configured oracle types to manage the fallback order and instantiation.

### Current Price Oracles

```mermaid
graph LR
    subgraph "CurrentPriceOracle Enum<br/>(rotkehlchen/inquirer.py)"
        ENUM["CurrentPriceOracle"]
    end
    
    subgraph "Oracle Values"
        CC["CRYPTOCOMPARE"]
        CG["COINGECKO"]
        UV2["UNISWAPV2"]
        UV3["UNISWAPV3"]
        DL["DEFILLAMA"]
        BC["BLOCKCHAIN"]
        FIAT["FIAT"]
        MC["MANUALCURRENT"]
    end
    
    ENUM --> CC
    ENUM --> CG
    ENUM --> UV2
    ENUM --> UV3
    ENUM --> DL
    ENUM --> BC
    ENUM --> FIAT
    ENUM --> MC
```

These values represent distinct oracle implementations or special flags:

- `CRYPTOCOMPARE`: Uses Cryptocompare API
- `COINGECKO`: Uses Coingecko API
- `UNISWAPV2`, `UNISWAPV3`: On-chain Uniswap-based oracles
- `DEFILLAMA`: Uses Defillama API
- `MANUALCURRENT`: Manual price overrides stored locally
- `BLOCKCHAIN`: Special marker for blockchain-derived prices
- `FIAT`: Special marker for fiat exchange rates

**Sources**: [rotkehlchen/inquirer.py:139]()

### Historical Price Oracles

```mermaid
graph LR
    subgraph "HistoricalPriceOracle Enum<br/>(rotkehlchen/history/types.py)"
        HENUM["HistoricalPriceOracle"]
    end
    
    subgraph "Oracle Values"
        MAN["MANUAL = 1"]
        CG["COINGECKO = 2"]
        CC["CRYPTOCOMPARE = 3"]
        XR["XRATESCOM = 4"]
        MANC["MANUAL_CURRENT = 5"]
        DL["DEFILLAMA = 6"]
        UV2["UNISWAPV2 = 7"]
        UV3["UNISWAPV3 = 8"]
        AL["ALCHEMY = 9"]
    end
    
    HENUM --> MAN
    HENUM --> CG
    HENUM --> CC
    HENUM --> XR
    HENUM --> MANC
    HENUM --> DL
    HENUM --> UV2
    HENUM --> UV3
    HENUM --> AL
```

The default fallback order for historical price oracles is:

```python
DEFAULT_HISTORICAL_PRICE_ORACLES_ORDER = (
    HistoricalPriceOracle.CRYPTOCOMPARE,
    HistoricalPriceOracle.COINGECKO,
    HistoricalPriceOracle.DEFILLAMA,
    HistoricalPriceOracle.UNISWAPV3,
    HistoricalPriceOracle.UNISWAPV2,
)
```

**Sources**: [rotkehlchen/history/types.py:19-42]()

---

## Fallback Chain Mechanism

The fallback chain implements sequential attempts to get price data from multiple oracles, improving resilience and coverage.

### Inquirer Fallback Chain (Current Prices)

```mermaid
graph TB
    Start["Inquirer.find_prices()"]
    Preprocess["_preprocess_assets_to_query()<br/>- Check cache<br/>- Replace collection assets<br/>- Filter identical assets"]
    
    ManualPrices["_get_manual_prices()<br/>Check ManualCurrentOracle"]
    ManualFound{{"Manual<br/>price found?"}}
    
    FiatPairs["_query_fiat_pairs()<br/>Check fiat exchange rates"]
    FiatFound{{"Fiat<br/>pair found?"}}
    
    SpecialUSD["_get_special_usd_prices()<br/>- BSQ & KFEE special<br/>- EVM token underlying"]
    SpecialFound{{"Special<br/>price found?"}}
    
    QueryOracles["_query_oracle_instances()<br/>Try oracles in order"]
    
    subgraph "Oracle Loop"
        NextOracle["Next oracle from _oracles"]
        CheckRateLimit{{"Rate limited<br/>in last 60s?"}}
        CheckPenalty{{"Oracle penalized?"}}
        TryQuery["_try_oracle_price_query()"]
        QuerySuccess{{"Price found?"}}
        CachePrice["set_cached_price()"]
    end
    
    AllFailed["Set remaining to ZERO_PRICE"]
    Return["Return final prices dict"]
    
    Start --> Preprocess
    Preprocess --> ManualPrices
    ManualPrices --> ManualFound
    ManualFound -->|Yes| Return
    ManualFound -->|No| FiatPairs
    FiatPairs --> FiatFound
    FiatFound -->|Yes| Return
    FiatFound -->|No| SpecialUSD
    SpecialUSD --> SpecialFound
    SpecialFound -->|Yes| Return
    SpecialFound -->|No| QueryOracles
    QueryOracles --> NextOracle
    NextOracle --> CheckRateLimit
    CheckRateLimit -->|Yes| NextOracle
    CheckRateLimit -->|No| CheckPenalty
    CheckPenalty -->|Yes| NextOracle
    CheckPenalty -->|No| TryQuery
    TryQuery --> QuerySuccess
    QuerySuccess -->|Yes| CachePrice
    CachePrice --> QuerySuccess
    QuerySuccess -->|All priced| Return
    QuerySuccess -->|Some remain| NextOracle
    QuerySuccess -->|None| NextOracle
    NextOracle -->|No more oracles| AllFailed
    AllFailed --> Return
```

**Sources**: [rotkehlchen/inquirer.py:723-757](), [rotkehlchen/inquirer.py:540-609]()

#### Key Functions in the Fallback Chain

1. **_preprocess_assets_to_query**

   Prepares assets by:
   - Returning price 1 for same asset pairs
   - Replacing collection assets with main assets (e.g., ETH2 replaced by ETH)
   - Checking the current price cache (when not ignoring cache)
   - Filtering out duplicate and unknown assets before querying oracles

   **Sources**: [rotkehlchen/inquirer.py:723-757]()

2. **_get_manual_prices**

   Checks for user-set manual current prices via `ManualCurrentOracle`. If prices are found, they immediately return with highest priority.

   **Sources**: [rotkehlchen/inquirer.py:610-630](), [rotkehlchen/globaldb/manual_price_oracles.py:21-63]()

3. **_query_fiat_pairs**

   Attempts to get fiat-to-fiat exchange rates, using API services, before querying crypto oracles.

   **Sources**: [rotkehlchen/inquirer.py:897-986]() (implementation not fully shown)

4. **_get_special_usd_prices**

   Handles special price cases:
   - Calculates BSQ price as 5% of BTC price if requested in USD
   - Returns fixed 0.01 USD for KFEE token
   - For EVM tokens with underlying tokens or protocol-specific price logic, computes price based on their underlying token prices (using modules like `handle_defi_price_query`)

   **Sources**: [rotkehlchen/inquirer.py:632-659](), [rotkehlchen/inquirer.py:211-320]()

5. **_query_oracle_instances**

   Iterates over the configured oracles in priority order:
   - Skips oracles recently rate limited or penalized (PenalizablePriceOracleMixin)
   - Tries querying the oracle for prices of unpriced assets
   - Caches successful results
   - Continues until all prices are found or no oracles remain

   **Sources**: [rotkehlchen/inquirer.py:540-609]()

### PriceHistorian Fallback Chain (Historical Prices)

```mermaid
graph TB
    Start["PriceHistorian.query_historical_price()"]
    SameCheck{{"from_asset == to_asset?"}}
    ReturnOne["Return price 1 (Price.ONE)"]
    
    SpecialAsset["get_price_for_special_asset()<br/>- ETH2 to ETH mapping<br/>- KFEE special handling<br/>- Uniswap LP tokens"]
    SpecialFound{{"Special price found?"}}
    
    FiatQuery["Inquirer.query_historical_fiat_exchange_rates()"]
    FiatFound{{"Fiat price found?"}}
    
    CacheCheck["GlobalDBHandler.get_historical_price()<br/>1-hour tolerance cache lookup"]
    CacheFound{{"Cached price found?"}}
    
    subgraph "Oracle Loop"
        GetOracle["Get next oracle"]
        CanQuery["oracle_instance.can_query_history()"]
        CanQueryCheck{{"Oracle can query history?"}}
        QueryHistorical["oracle_instance.query_historical_price()"]
        QuerySuccess{{"Price found?"}}
        SaveCache["GlobalDBHandler.add_historical_prices()"]
        RateLimited{{"Remote error = rate limit?"}}
        SetFlag["Set rate_limited=True"]
    end
    
    Raise["Raise NoPriceForGivenTimestamp exception"]
    Return["Return queried price"]
    
    Start --> SameCheck
    SameCheck -->|Yes| ReturnOne
    SameCheck -->|No| SpecialAsset
    
    SpecialAsset --> SpecialFound
    SpecialFound -->|Yes| Return
    SpecialFound -->|No| FiatQuery
    
    FiatQuery --> FiatFound
    FiatFound -->|Yes| Return
    FiatFound -->|No| CacheCheck
    
    CacheCheck --> CacheFound
    CacheFound -->|Yes| Return
    CacheFound -->|No| GetOracle
    
    GetOracle --> CanQuery
    CanQuery --> CanQueryCheck
    CanQueryCheck -->|No| GetOracle
    CanQueryCheck -->|Yes| QueryHistorical
    
    QueryHistorical --> QuerySuccess
    QuerySuccess -->|Yes| SaveCache
    SaveCache --> Return
    QuerySuccess -->|No/Error| RateLimited
    RateLimited -->|Yes| SetFlag
    RateLimited -->|No| GetOracle
    SetFlag --> GetOracle
    
    GetOracle -->|No more oracles| Raise
```

**Sources**: [rotkehlchen/history/price.py:227-346]()

The historical price fallback applies a similar pattern:

- Early handling for special assets (ETH2 → ETH, KFEE, Uniswap positions)
- Queries fiat rate APIs for fiat pairs
- Checks a local global DB cache with 1-hour tolerance window
- Iterates through historical price oracles, querying only those that can provide data for the requested timestamp (`can_query_history()`)
- On a successful query, caches the price in the global DB
- Raises an exception if price remains unavailable after all oracles

**Sources**: [rotkehlchen/history/price.py:227-346]()

---

## Rate Limiting and Penalty System

### Rate Limit Detection

Each oracle tracks rate limiting to avoid hammering APIs:

- Oracles expose method `rate_limited_in_last(seconds: int) -> bool`
- The Inquirer skips oracles detected as rate limited in the recent period (default 60 seconds)

```mermaid
graph TB
    CheckOracle["Check next oracle"]
    RateLimitCheck["oracle_instance.rate_limited_in_last(DEFAULT_RATE_LIMIT_WAITING_TIME)"]
    PenaltyCheck["oracle_instance.is_penalized() if mixin"]
    
    SkipOracle["Skip and try next oracle"]
    QueryOracle["Attempt oracle query"]
    
    CheckOracle --> RateLimitCheck
    RateLimitCheck -->|True| SkipOracle
    RateLimitCheck -->|False| PenaltyCheck
    PenaltyCheck -->|True| SkipOracle
    PenaltyCheck -->|False| QueryOracle
```

The constant controlling the wait after rate limiting:

```python
DEFAULT_RATE_LIMIT_WAITING_TIME = 60  # seconds
```

**Sources**: [rotkehlchen/inquirer.py:173](), [rotkehlchen/inquirer.py:579-586](), [rotkehlchen/interfaces.py:40-48]()

### Penalizable Oracle Mixin

Some oracles implement the `PenalizablePriceOracleMixin` to track failure counts and manage penalties with exponential backoff.

```mermaid
graph TB
    subgraph "PenalizablePriceOracleMixin"
        PenaltyInfo["Stores:<br/>- query_failures<br/>- backoff_timeout<br/>- last_penalized_time"]
    end
    
    subgraph "Methods"
        NoteFailure["note_failure_or_penalize() - increments failures, applies penalty if limit exceeded"]
        IsPenalized["is_penalized() - returns True if currently penalized"]
    end
    
    subgraph "Logic"
        CheckFailures{"Failures > FAILURE_LIMIT?"}
        SetPenalty["Set last_penalized_at & backoff time"]
        IncrementFailures["Increment failure count"]
    end
    
    PenaltyInfo --> NoteFailure
    PenaltyInfo --> IsPenalized
    
    NoteFailure --> CheckFailures
    CheckFailures -->|Yes| SetPenalty
    CheckFailures -->|No| IncrementFailures
```

Failures are counted on query errors (e.g., HTTP 429 Too Many Requests). Once failure thresholds are exceeded, the oracle is temporarily penalized with increasing backoff time to avoid repeated rate limits.

**Example usage in Coingecko oracle**:

```python
try:
    ...  # API request
except requests.exceptions.RequestException as e:
    self.penalty_info.note_failure_or_penalize()
    raise RemoteError(...)
if response.status_code == HTTPStatus.TOO_MANY_REQUESTS:
    self.last_rate_limit = ts_now()
```

**Sources**: [rotkehlchen/externalapis/coingecko.py](), [rotkehlchen/utils/mixins/penalizable_oracle.py]() (not fully shown)

---

## Oracle Configuration

### Setting Oracle Order

Both the `Inquirer` and `PriceHistorian` classes allow setting oracle priority orders dynamically.

Example for current price oracles:

```python
Inquirer.set_oracles_order([
    CurrentPriceOracle.CRYPTOCOMPARE,
    CurrentPriceOracle.COINGECKO,
    CurrentPriceOracle.DEFILLAMA,
    CurrentPriceOracle.UNISWAPV3,
    CurrentPriceOracle.UNISWAPV2,
])
```

For historical price oracles:

```python
PriceHistorian.set_oracles_order([
    HistoricalPriceOracle.CRYPTOCOMPARE,
    HistoricalPriceOracle.COINGECKO,
    HistoricalPriceOracle.DEFILLAMA,
    HistoricalPriceOracle.UNISWAPV3,
    HistoricalPriceOracle.UNISWAPV2,
])
```

The `set_oracles_order` method validates that the oracle list:

- Is non-empty
- Contains no duplicates
- Maps oracle enums to their instance attributes (e.g., `CurrentPriceOracle.CRYPTOCOMPARE` → `self._cryptocompare`)

For the `Inquirer`, it also builds a parallel list `_oracles_not_onchain` excluding the Uniswap onchain oracles to support skipping them on demand.

**Sources**: [rotkehlchen/inquirer.py:477-490](), [rotkehlchen/history/price.py:111-118]()

### Onchain vs Non-Onchain Oracles

The fallback chain supports selectively skipping on-chain oracles (`UNISWAPV2` and `UNISWAPV3`) during price queries for efficiency.

Example parameter (in `Inquirer.find_prices`):

```python
def find_prices(
    from_assets: Sequence[Asset],
    to_asset: Asset,
    ignore_cache: bool = False,
    skip_onchain: bool = False,  # skips UniswapV2/V3 oracles if True
) -> dict[Asset, Price]:
```

This is supported by maintaining separate lists of oracle enums and instances with and without onchain oracles internally.

**Sources**: [rotkehlchen/inquirer.py:824-840](), [rotkehlchen/inquirer.py:571-576]()

---

## Oracle Instance Storage

### Inquirer Oracle Storage

```mermaid
graph TB
    subgraph "Inquirer Singleton"
        OraclesList["_oracles: Sequence[CurrentPriceOracle] | None"]
        OracleInstances["_oracle_instances: list[CurrentPriceOracleInstance] | None"]
        OraclesNotOnchain["_oracles_not_onchain: Sequence[CurrentPriceOracle] | None"]
        InstancesNotOnchain["_oracle_instances_not_onchain: list[CurrentPriceOracleInstance] | None"]
    end
    
    subgraph "Oracle Instance Attributes"
        CC["_cryptocompare: Cryptocompare"]
        CG["_coingecko: Coingecko"]
        DL["_defillama: Defillama"]
        AL["_alchemy: Alchemy"]
        MC["_manualcurrent: ManualCurrentOracle"]
        UV2["_uniswapv2: UniswapV2Oracle | None"]
        UV3["_uniswapv3: UniswapV3Oracle | None"]
    end
    
    OracleInstances -.references.-> CC
    OracleInstances -.references.-> CG
    OracleInstances -.references.-> DL
    OracleInstances -.references.-> AL
    OracleInstances -.references.-> MC
    OracleInstances -.references.-> UV2
    OracleInstances -.references.-> UV3
```

When `set_oracles_order()` is called, the instance builds `_oracle_instances` by mapping enum names to instance attributes:

```python
self._oracle_instances = [
    getattr(self, f'_{oracle!s}')
    for oracle in self._oracles
]
```

**Sources**: [rotkehlchen/inquirer.py:331-347](), [rotkehlchen/inquirer.py:484]()

### PriceHistorian Oracle Storage

```mermaid
graph TB
    subgraph "PriceHistorian Singleton"
        HOraclesList["_oracles: Sequence[HistoricalPriceOracle] | None"]
        HOracleInstances["_oracle_instances: list[HistoricalPriceOracleInstance] | None"]
    end
    
    subgraph "Historical Oracle Instances"
        HCC["_cryptocompare: Cryptocompare"]
        HCG["_coingecko: Coingecko"]
        HDL["_defillama: Defillama"]
        HAL["_alchemy: Alchemy"]
        HUV2["_uniswapv2: UniswapV2Oracle"]
        HUV3["_uniswapv3: UniswapV3Oracle"]
    end
    
    HOracleInstances -.references.-> HCC
    HOracleInstances -.references.-> HCG
    HOracleInstances -.references.-> HDL
    HOracleInstances -.references.-> HAL
    HOracleInstances -.references.-> HUV2
    HOracleInstances -.references.-> HUV3
```

Same approach for the historical oracle instances.

**Sources**: [rotkehlchen/history/price.py:68-78]()

---

## Price Caching Strategy

### Current Price Caching

```mermaid
graph TB
    subgraph "Cache Structure"
        CacheKey["Key: Tuple(from_asset, to_asset)"]
        CacheEntry["CachedPriceEntry:<br/>price, timestamp, oracle"]
    end
    
    subgraph "LRU Cache"
        LRUCache["_cached_current_price<br/>LRUCacheWithRemove[maxsize=1024]"]
    end
    
    subgraph "Cache Operations"
        GetCache["get_cached_current_price_entry()"]
        SetCache["set_cached_price()"]
        InvalidateCache["remove_cache_prices_for_asset()"]
    end
    
    subgraph "Cache Logic"
        CheckAge{"Age of cached entry?<br/>If older than CURRENT_PRICE_CACHE_SECS"}
        ReturnNone["Return None (expired)"]
        ReturnCache["Return cached entry"]
    end
    
    CacheKey --> LRUCache
    CacheEntry --> LRUCache
    
    GetCache --> CheckAge
    CheckAge -->|Too old| ReturnNone
    CheckAge -->|Fresh| ReturnCache
    
    SetCache --> LRUCache
    InvalidateCache --> LRUCache
```

- Cache key: `(from_asset, to_asset)` tuple
- Cache stores `CachedPriceEntry` with price, timestamp, and oracle source
- Maximum size 1024 entries with LRU eviction
- Cached prices older than 5 minutes (`CURRENT_PRICE_CACHE_SECS = 300`) are invalidated

Caching also applies to all assets in the same collection:

```python
def set_cached_price(cache_key: tuple[Asset, Asset], cached_price: CachedPriceEntry) -> None:
    # Save cached price for cache_key and related assets in same collection
    related_assets = GlobalDBHandler.get_assets_in_same_collection(cache_key[0].identifier)
    for related_asset in related_assets:
        Inquirer._cached_current_price.add(
            (related_asset, cache_key[1]),
            cached_price,
        )
```

**Sources**: [rotkehlchen/inquirer.py:325-329](), [rotkehlchen/inquirer.py:460-497]()

### Historical Price Caching

Historical prices are cached persistently in the global database without expiration.

When a historical price is successfully queried from an oracle, it is saved via:

```python
GlobalDBHandler.add_historical_prices([
    HistoricalPrice(
        from_asset=from_asset,
        to_asset=to_asset,
        source=oracle,
        timestamp=timestamp,
        price=price,
    ),
])
```

Price retrieval checks the cache for a near timestamp (within one hour):

```python
cached_price_entry = GlobalDBHandler.get_historical_price(
    from_asset=from_asset,
    to_asset=to_asset,
    timestamp=timestamp,
    max_seconds_distance=3600,  # One hour
)
```

**Sources**: [rotkehlchen/history/price.py:279-284](), [rotkehlchen/history/price.py:332-338]()

---

## Oracle Query Flow Summary

### Complete Current Price Query Flow

```mermaid
sequenceDiagram
    participant Client
    participant Inquirer
    participant Cache
    participant ManualOracle
    participant Cryptocompare
    participant Coingecko
    participant Defillama
    
    Client->>Inquirer: find_usd_price(asset)
    Inquirer->>Cache: check cache for price
    alt Cache hit
        Cache-->>Inquirer: return price
        Inquirer-->>Client: return price
    else Cache miss
        Inquirer->>ManualOracle: query manual prices
        alt Manual price found
            ManualOracle-->>Inquirer: return manual price
            Inquirer->>Cache: save price
            Inquirer-->>Client: return price
        else No manual price
            Inquirer->>Cryptocompare: query price
            alt Success
                Cryptocompare-->>Inquirer: return price
                Inquirer->>Cache: save price
                Inquirer-->>Client: return price
            else Cryptocompare fails
                Inquirer->>Coingecko: query price
                alt Success
                    Coingecko-->>Inquirer: return price
                    Inquirer->>Cache: save price
                    Inquirer-->>Client: return price
                else Coingecko fails
                    Inquirer->>Defillama: query price
                    Defillama-->>Inquirer: return price or ZERO_PRICE
                    Inquirer->>Cache: save price
                    Inquirer-->>Client: return price
                end
            end
        end
    end
```

**Sources**: [rotkehlchen/inquirer.py:540-609](), [rotkehlchen/inquirer.py:760-808]()

### Complete Historical Price Query Flow

```mermaid
sequenceDiagram
    participant Client
    participant PriceHistorian
    participant GlobalDB
    participant FiatAPI
    participant Cryptocompare
    participant Coingecko
    participant Defillama
    
    Client->>PriceHistorian: query_historical_price(asset, timestamp)
    PriceHistorian->>PriceHistorian: check special assets
    alt Special asset handling
        PriceHistorian-->>Client: return special price
    else Normal assets
        PriceHistorian->>FiatAPI: try fiat exchange rates
        alt Fiat price found
            FiatAPI-->>PriceHistorian: return fiat price
            PriceHistorian-->>Client: return price
        else Not a fiat pair
            PriceHistorian->>GlobalDB: check cache (1 hour window)
            alt Cache hit
                GlobalDB-->>PriceHistorian: return cached price
                PriceHistorian-->>Client: return price
            else Cache miss
                PriceHistorian->>Cryptocompare: can_query_history?
                alt Yes
                    Cryptocompare->>Cryptocompare: query_historical_price()
                    alt Success
                        Cryptocompare-->>PriceHistorian: return price
                        PriceHistorian->>GlobalDB: save price
                        PriceHistorian-->>Client: return price
                    else Fail
                        PriceHistorian->>Coingecko: can_query_history?
                        Coingecko->>Coingecko: query_historical_price()
                        alt Success
                            Coingecko-->>PriceHistorian: return price
                            PriceHistorian->>GlobalDB: save price
                            PriceHistorian-->>Client: return price
                        else Fail
                            PriceHistorian->>Defillama: try remaining oracles
                            Defillama-->>PriceHistorian: return price or error
                            PriceHistorian-->>Client: return price or raise error
                        end
                    end
                end
            end
        end
    end
```

**Sources**: [rotkehlchen/history/price.py:227-346]()

---

## Error Handling in Fallback Chains

The fallback chains handle errors gracefully and selectively skip oracles or assets causing errors:

| Exception                | Handling in Current Price Chain        | Handling in Historical Price Chain           | Source                      |
|--------------------------|--------------------------------------|----------------------------------------------|-----------------------------|
| `DefiPoolError`          | Skip oracle, try next                 | Skip oracle or try next                       | [rotkehlchen/inquirer.py:516-521]()            |
| `PriceQueryUnsupportedAsset` | Skip oracle, try next              | Skip oracle or try next                       | [rotkehlchen/inquirer.py:516-521]()            |
| `RemoteError`            | Skip oracle, try next; track rate limit | Skip oracle or try next                       | [rotkehlchen/inquirer.py:516-521]()            |
| `UnknownAsset`           | Skip asset entirely                   | Skip asset entirely                           | [rotkehlchen/history/price.py:312-323]()       |
| `WrongAssetType`         | Skip asset entirely                   | Skip asset entirely                           | [rotkehlchen/history/price.py:312-323]()       |
| `NoPriceForGivenTimestamp` | Try next oracle                      | Try next oracle or raise NoPriceForGivenTimestamp | [rotkehlchen/history/price.py:311-323]()       |

**Sources**: [rotkehlchen/inquirer.py:516-521](), [rotkehlchen/history/price.py:311-323]()

### Final Fallback Behavior

- **Current prices**: If all oracles fail for some assets, those assets' prices are set to zero (`ZERO_PRICE`):

  ```python
  found_prices.update(dict.fromkeys(unpriced_assets, (ZERO_PRICE, CurrentPriceOracle.BLOCKCHAIN)))
  ```

- **Historical prices**: If all oracles fail, a `NoPriceForGivenTimestamp` exception is raised:

  ```python
  raise NoPriceForGivenTimestamp(
      from_asset=from_asset,
      to_asset=to_asset,
      time=timestamp,
      rate_limited=rate_limited,
  )
  ```

**Sources**: [rotkehlchen/inquirer.py:607](), [rotkehlchen/history/price.py:341-346]()

---

# Summary

Rotki implements an extensible oracle interface system abstracted by two main contracts for current and historical price queries. Both fallback chains utilize a list of prioritized oracles and implement rate limit detection and penalization, ensuring steady acquisition of price data even in case of API limits or outages. Caching at both current and historical levels improves efficiency, while special handling covers fiat pairs and protocol-specific pricing cases. The fallback mechanism transparently manages API failures or unsupported assets, guaranteeing a robust price querying experience.

---

**Sources:**

- rotkehlchen/interfaces.py:28-148
- rotkehlchen/inquirer.py:325-497, 540-630, 632-659, 723-840
- rotkehlchen/globaldb/manual_price_oracles.py:21-63
- rotkehlchen/history/price.py:227-346
- rotkehlchen/history/types.py:19-42
- rotkehlchen/utils/mixins/penalizable_oracle.py (referenced)
- rotkehlchen/externalapis/coingecko.py (patterns)
- rotkehlchen/oracles/structures.py (referenced)
- rotkehlchen/inquirer.py:477-490
- rotkehlchen/history/price.py:111-118

---

