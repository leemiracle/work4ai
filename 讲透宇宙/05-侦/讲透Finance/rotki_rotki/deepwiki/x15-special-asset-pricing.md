<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Special Asset Pricing · fetched 2026-11-12 -->

# Special Asset Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [rotkehlchen/assets/asset.py](rotkehlchen/assets/asset.py)
- [rotkehlchen/assets/converters.py](rotkehlchen/assets/converters.py)
- [rotkehlchen/assets/resolver.py](rotkehlchen/assets/resolver.py)
- [rotkehlchen/assets/spam_assets.py](rotkehlchen/assets/spam_assets.py)
- [rotkehlchen/assets/utils.py](rotkehlchen/assets/utils.py)
- [rotkehlchen/chain/ethereum/interfaces/ammswap/ammswap.py](rotkehlchen/chain/ethereum/interfaces/ammswap/ammswap.py)
- [rotkehlchen/chain/ethereum/interfaces/ammswap/types.py](rotkehlchen/chain/ethereum/interfaces/ammswap/types.py)
- [rotkehlchen/chain/ethereum/interfaces/ammswap/utils.py](rotkehlchen/chain/ethereum/interfaces/ammswap/utils.py)
- [rotkehlchen/chain/ethereum/modules/balancer/v1/decoder.py](rotkehlchen/chain/ethereum/modules/balancer/v1/decoder.py)
- [rotkehlchen/chain/ethereum/modules/balancer/v2/decoder.py](rotkehlchen/chain/ethereum/modules/balancer/v2/decoder.py)
- [rotkehlchen/chain/ethereum/modules/makerdao/sai/decoder.py](rotkehlchen/chain/ethereum/modules/makerdao/sai/decoder.py)
- [rotkehlchen/chain/ethereum/modules/sushiswap/sushiswap.py](rotkehlchen/chain/ethereum/modules/sushiswap/sushiswap.py)
- [rotkehlchen/chain/ethereum/modules/uniswap/uniswap.py](rotkehlchen/chain/ethereum/modules/uniswap/uniswap.py)
- [rotkehlchen/chain/ethereum/modules/uniswap/utils.py](rotkehlchen/chain/ethereum/modules/uniswap/utils.py)
- [rotkehlchen/chain/ethereum/modules/yearn/__init__.py](rotkehlchen/chain/ethereum/modules/yearn/__init__.py)
- [rotkehlchen/chain/ethereum/modules/yearn/constants.py](rotkehlchen/chain/ethereum/modules/yearn/constants.py)
- [rotkehlchen/chain/ethereum/modules/yearn/decoder.py](rotkehlchen/chain/ethereum/modules/yearn/decoder.py)
- [rotkehlchen/chain/ethereum/modules/yearn/utils.py](rotkehlchen/chain/ethereum/modules/yearn/utils.py)
- [rotkehlchen/chain/ethereum/oracles/uniswap.py](rotkehlchen/chain/ethereum/oracles/uniswap.py)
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
- [rotkehlchen/tests/api/test_sushiswap.py](rotkehlchen/tests/api/test_sushiswap.py)
- [rotkehlchen/tests/api/test_uniswap.py](rotkehlchen/tests/api/test_uniswap.py)
- [rotkehlchen/tests/external_apis/test_coingecko.py](rotkehlchen/tests/external_apis/test_coingecko.py)
- [rotkehlchen/tests/external_apis/test_cryptocompare.py](rotkehlchen/tests/external_apis/test_cryptocompare.py)
- [rotkehlchen/tests/external_apis/test_defillama.py](rotkehlchen/tests/external_apis/test_defillama.py)
- [rotkehlchen/tests/external_apis/test_yearn.py](rotkehlchen/tests/external_apis/test_yearn.py)
- [rotkehlchen/tests/unit/decoders/test_makerdao_sai.py](rotkehlchen/tests/unit/decoders/test_makerdao_sai.py)
- [rotkehlchen/tests/unit/decoders/test_spam.py](rotkehlchen/tests/unit/decoders/test_spam.py)
- [rotkehlchen/tests/unit/decoders/test_yearn.py](rotkehlchen/tests/unit/decoders/test_yearn.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb.py](rotkehlchen/tests/unit/globaldb/test_globaldb.py)
- [rotkehlchen/tests/unit/test_assets.py](rotkehlchen/tests/unit/test_assets.py)
- [rotkehlchen/tests/unit/test_defi_oracles.py](rotkehlchen/tests/unit/test_defi_oracles.py)
- [rotkehlchen/tests/unit/test_inquirer.py](rotkehlchen/tests/unit/test_inquirer.py)

</details>



## Purpose and Scope

This document describes how Rotki handles price queries for assets that require special pricing logic beyond standard oracle queries. These include LP tokens, vault tokens, NFT-based liquidity positions, and other DeFi assets whose value is derived from underlying assets or complex pool mechanics.

For general price querying mechanisms and oracle selection, see [Current Price Queries](#3.2.2). For historical price queries, see [Historical Price System](#3.2.3).

## Overview of Special Assets

Special assets are tokens whose price cannot be directly queried from standard price oracles (Cryptocompare, Coingecko, etc.) and instead require custom pricing logic. These fall into several categories:

| Category | Examples | Pricing Method |
|----------|----------|----------------|
| **LP Tokens** | Uniswap V2, Sushiswap, Velodrome | Calculate from pool reserves and token prices |
| **Curve LP Tokens** | 3CRV, crvUSD pools | Use virtual price and underlying token prices |
| **Vault Tokens** | Yearn vaults, Beefy vaults, Morpho vaults | Query price per share and underlying asset price |
| **NFT Positions** | Uniswap V3/V4, Quickswap V3/V4 | Calculate from position amounts and tick ranges |
| **Protocol-Specific Tokens** | Balancer BPT, Aura pools, Gearbox, Hop | Custom logic per protocol |
| **Tokens with Underlying Assets** | Wrapped tokens, receipt tokens | Sum weighted underlying token prices |
| **Fixed-Price Tokens** | BSQ, KFEE | Hardcoded conversion rates |

Sources: [rotkehlchen/inquirer.py:211-319](), [rotkehlchen/inquirer.py:662-708]()

## Entry Points for Special Pricing

### Current Price Queries

The primary entry point for special asset pricing in current price queries is the `_maybe_get_evm_token_usd_price()` method in the `Inquirer` class:

**Diagram: EVM Token Price Logic Routing**
```mermaid
graph TD
    FindUSDPrice["Inquirer.find_usd_price()"] --> PreprocessAssets["_preprocess_assets_to_query()"]
    PreprocessAssets --> GetSpecialUSDPrices["_get_special_usd_prices()"]
    GetSpecialUSDPrices --> MaybeGetEvmTokenUSDPrice["_maybe_get_evm_token_usd_price()"]
    MaybeGetEvmTokenUSDPrice --> CheckSpecialTokens{"Is token in<br/>special_tokens set?"}
    MaybeGetEvmTokenUSDPrice --> CheckProtocol{"Has protocol with<br/>price logic?"}
    MaybeGetEvmTokenUSDPrice --> CheckUnderlyingTokens{"Has underlying_tokens?"}
    
    CheckSpecialTokens -->|Yes| HandleDefiPrice["handle_defi_price_query()"]
    CheckProtocol -->|Yes| GetUnderlyingAssetPrice["get_underlying_asset_price()"]
    CheckUnderlyingTokens -->|Yes| GetUnderlyingAssetPrice
    
    GetUnderlyingAssetPrice --> ProtocolSwitch{"Protocol type?"}
    ProtocolSwitch -->|LP_TOKEN_AS_POOL| FindLPPrice["find_lp_price_from_uniswaplike_pool()"]
    ProtocolSwitch -->|CPT_CURVE| FindCurvePoolPrice["find_curve_pool_price()"]
    ProtocolSwitch -->|CPT_YEARN_V2/V3| FindYearnPrice["find_yearn_price()"]
    ProtocolSwitch -->|CPT_UNISWAP_V3/V4| GetUniswapPositionPrice["get_uniswap_v*_position_price()"]
    ProtocolSwitch -->|CPT_BALANCER| GetBalancerPoolPrice["get_balancer_pool_price()"]
    ProtocolSwitch -->|Others| OtherProtocols["Protocol-specific pricing"]
```

**Key Decision Points:**

1. **Special Tokens Check**: Assets in `Inquirer.special_tokens` set (populated at initialization) require `handle_defi_price_query()` processing [rotkehlchen/inquirer.py:683]().
2. **Protocol Check**: Tokens with protocol in `EVM_PROTOCOLS_WITH_PRICE_LOGIC` need special handling [rotkehlchen/inquirer.py:692]().
3. **Underlying Tokens Check**: Tokens with `underlying_tokens` attribute require aggregated pricing [rotkehlchen/inquirer.py:693]().

Sources: [rotkehlchen/inquirer.py:662-708](), [rotkehlchen/inquirer.py:211-319]()

### Historical Price Queries

For historical prices, the `PriceHistorian.get_price_for_special_asset()` method handles special cases:

**Diagram: Historical Special Asset Routing**
```mermaid
graph TD
    QueryHistoricalPrice["PriceHistorian.query_historical_price()"]
    QueryHistoricalPrice --> GetPriceForSpecialAsset["PriceHistorian.get_price_for_special_asset()"]
    
    GetPriceForSpecialAsset --> CheckETH2{"from_asset == A_ETH2?"}
    GetPriceForSpecialAsset --> CheckKFEE{"from_asset == A_KFEE?"}
    GetPriceForSpecialAsset --> CheckEUReCollection{"In EURe collection?"}
    GetPriceForSpecialAsset --> CheckUniswapNFT{"Uniswap V2/V3 position?"}
    
    CheckETH2 -->|Yes| UseETHPrice["Use A_ETH price"]
    CheckKFEE -->|Yes| FixedPrice["Return fixed $0.01"]
    CheckEUReCollection -->|Yes| UseEURPrice["Use A_EUR price"]
    CheckUniswapNFT -->|Yes| QueryUniswapPositionPrice["query_uniswap_position_price()"]
    
    CheckETH2 -->|No| NextCheck["Continue checking..."]
    CheckKFEE -->|No| NextCheck
    CheckEUReCollection -->|No| NextCheck
    CheckUniswapNFT -->|No| ReturnNone["Return None<br/>(not a special asset)"]
```

Sources: [rotkehlchen/history/price.py:149-225]()

## Protocol-Specific Pricing Implementations

### Uniswap-Like LP Tokens

LP tokens from Uniswap V2, Sushiswap, Velodrome, Aerodrome, and similar protocols are priced using pool reserves.

*   **Protocols**: Defined in `LP_TOKEN_AS_POOL_PROTOCOLS` constant [rotkehlchen/inquirer.py:75-76]().
*   **Pricing Function**: `Inquirer.find_lp_price_from_uniswaplike_pool()` [rotkehlchen/inquirer.py:900-964]().

**Method:**
1.  Query pool's `getReserves()` to get reserve amounts.
2.  Query pool's `totalSupply()` to get total LP tokens.
3.  Get prices for both tokens in the pool.
4.  Calculate: `(reserve0 * token0_price + reserve1 * token1_price) / total_supply`.

Sources: [rotkehlchen/inquirer.py:218-219](), [rotkehlchen/chain/evm/utils.py:78](), [rotkehlchen/tests/unit/test_inquirer.py:419-432]()

### Curve LP Tokens

Curve pools use a mechanism based on virtual price and pool tokens.

*   **Protocols**: `CPT_CURVE` on multiple chains [rotkehlchen/inquirer.py:48-52]().
*   **Pricing Function**: `Inquirer.find_curve_pool_price()` [rotkehlchen/inquirer.py:966-1055]().

**Method:**
1.  Check if pool data is cached in `globaldb` cache with key `CacheType.CURVE_POOL_TOKENS` [rotkehlchen/inquirer.py:142]().
2.  If not cached, query pool data via Curve API.
3.  Extract `virtualPrice` and coin addresses from pool data.
4.  Calculate price from virtual price and underlying coin prices.

Sources: [rotkehlchen/inquirer.py:229-230](), [rotkehlchen/tests/unit/test_inquirer.py:520-557]()

### Yearn Vaults

Yearn vault tokens are priced using their price per share.

*   **Protocols**: `CPT_YEARN_V2`, `CPT_YEARN_V3`, `CPT_YEARN_STAKING` [rotkehlchen/inquirer.py:30-34]().
*   **Pricing Function**: `Inquirer.find_yearn_price()` [rotkehlchen/inquirer.py:1057-1149]().

**Method:**
1.  Query vault's `pricePerShare()` or `pricePerShare(address)` method.
2.  Get underlying token price from oracles.
3.  Calculate: `price_per_share * underlying_token_price`.

Sources: [rotkehlchen/inquirer.py:232-234](), [rotkehlchen/inquirer.py:239-240]()

### Uniswap V3/V4 NFT Positions

Uniswap V3 and V4 use NFTs to represent liquidity positions, requiring position-specific pricing.

*   **Protocols**: `CPT_UNISWAP_V3`, `CPT_UNISWAP_V4` [rotkehlchen/inquirer.py:68-70]().
*   **Pricing Functions**: `get_uniswap_v3_position_price()` and `get_uniswap_v4_position_price()` [rotkehlchen/inquirer.py:69-70]().

**Method:**
1.  Query NFT position details (token0, token1, liquidity, tick range).
2.  Calculate token amounts from liquidity and current tick.
3.  Sum: `amount0 * price0 + amount1 * price1`.

Sources: [rotkehlchen/inquirer.py:263-274](), [rotkehlchen/history/price.py:204-223]()

## Underlying Token Pricing

Many tokens derive their value from underlying assets, defined in the `underlying_tokens` attribute of `EvmToken`.

**Diagram: Underlying Token Weighted Aggregation**
```mermaid
graph LR
    Token["Token with<br/>underlying_tokens"]
    Token --> UnderlyingToken1["UnderlyingToken 1<br/>(address, weight)"]
    Token --> UnderlyingToken2["UnderlyingToken 2<br/>(address, weight)"]
    Token --> UnderlyingToken3["UnderlyingToken 3<br/>(address, weight)"]
    
    UnderlyingToken1 --> GetPrice1["Get USD price 1"]
    UnderlyingToken2 --> GetPrice2["Get USD price 2"]
    UnderlyingToken3 --> GetPrice3["Get USD price 3"]
    
    GetPrice1 --> Sum["Sum:<br/>price1 * weight1 +<br/>price2 * weight2 +<br/>price3 * weight3"]
    GetPrice2 --> Sum
    GetPrice3 --> Sum
    
    Sum --> FinalPrice["Final Token Price"]
```

**Implementation**: [rotkehlchen/inquirer.py:309-318]()

**Process:**
1.  Check if token has `underlying_tokens` attribute.
2.  For each `UnderlyingToken`:
    *   Resolve token identifier for the parent chain [rotkehlchen/assets/asset.py:72-78]().
    *   Query USD price recursively via `Inquirer.find_usd_price_and_oracle()`.
    *   Multiply price by token's weight.
3.  Sum all weighted prices.

Sources: [rotkehlchen/inquirer.py:309-318](), [rotkehlchen/assets/asset.py:48-78](), [rotkehlchen/tests/unit/test_inquirer.py:393-413]()

## Special Case Assets

### BSQ (Bisq Token)
*   **Asset**: `A_BSQ` [rotkehlchen/inquirer.py:82]().
*   **Pricing**: Fixed conversion rate of 100 satoshis (`BTC_PER_BSQ`) per BSQ [rotkehlchen/inquirer.py:91]().
*   **Implementation**: `Inquirer.find_usd_price()` handles the multiplication of `BTC_PER_BSQ` by the current BTC price [rotkehlchen/inquirer.py:646-651]().

### KFEE (Kraken Fee Credits)
*   **Asset**: `A_KFEE` [rotkehlchen/inquirer.py:104]().
*   **Pricing**: Fixed at $0.01 USD.
*   **Implementation**: Handled in `Inquirer.find_usd_price()` [rotkehlchen/inquirer.py:652-653]() and `PriceHistorian.get_price_for_special_asset()` [rotkehlchen/history/price.py:182-194]().

### ETH2 (Staked Ethereum)
*   **Asset**: `A_ETH2` [rotkehlchen/inquirer.py:94]().
*   **Pricing**: Priced 1:1 with ETH.
*   **Implementation**: Handled in `PriceHistorian` [rotkehlchen/history/price.py:174-180]().

Sources: [rotkehlchen/inquirer.py:646-653](), [rotkehlchen/history/price.py:174-194]()

## Special Tokens Registry

The `Inquirer` class maintains a `special_tokens` set initialized at instantiation with hardcoded asset identifiers that require `handle_defi_price_query()` processing.

**Initialization**: [rotkehlchen/inquirer.py:387-419]()

**Special Tokens Include:**
*   Yearn V1 vault tokens (e.g., `A_YV1_DAI`, `A_YV1_USDC`).
*   Curve pool tokens (e.g., `A_3CRV`, `A_CRV_3CRV`).
*   Harvest Finance Farm tokens (e.g., `A_FARM_USDC`, `A_FARM_WETH`).
*   vTHOR token.

Sources: [rotkehlchen/inquirer.py:387-419](), [rotkehlchen/inquirer.py:683]()

## Complete Price Calculation Flow

**Diagram: Inquirer Price Resolution Flow**
```mermaid
graph TB
    subgraph "Entry Point"
        FindUSDPrice["Inquirer.find_usd_price(asset)"]
    end
    
    subgraph "Preprocessing"
        CheckCache{"Check price cache<br/>(5 min TTL)"}
        CheckSameAsset{"asset == USD?"}
        MaybeReplace["_maybe_replace_asset()<br/>(handle collections, ETH2)"]
    end
    
    subgraph "Special Pricing Decision"
        GetManualPrices["Check manual_current_price<br/>in globaldb"]
        QueryFiatPair["Check if fiat pair"]
        GetSpecialUSDPrices["_get_special_usd_prices()"]
        
        CheckBSQ{"asset == BSQ?"}
        CheckKFEE{"asset == KFEE?"}
        MaybeGetEvmToken["_maybe_get_evm_token_usd_price()"]
    end
    
    subgraph "EVM Token Special Logic"
        CheckInSpecialTokens{"In special_tokens?"}
        CheckProtocol{"Has protocol with<br/>price logic?"}
        CheckUnderlying{"Has underlying_tokens?"}
        
        HandleDefiPrice["handle_defi_price_query()"]
        GetUnderlyingAssetPrice["get_underlying_asset_price()"]
    end
    
    subgraph "Protocol Routing"
        ProtocolSwitch{"Determine protocol"}
        
        LPPoolLogic["LP Token Pricing<br/>(Uniswap-like)"]
        CurveLogic["Curve Pool Pricing"]
        YearnLogic["Yearn Vault Pricing"]
        UniswapV3Logic["Uniswap V3/V4 NFT Pricing"]
        BalancerLogic["Balancer Pool Pricing"]
        OtherProtocolLogic["Other Protocol Logic<br/>(Morpho, Beefy, Aura, etc.)"]
        UnderlyingTokensLogic["Sum Underlying Tokens<br/>(weighted)"]
    end
    
    FindUSDPrice --> CheckCache
    CheckCache -->|Hit| ReturnCached["Return cached price"]
    CheckCache -->|Miss| CheckSameAsset
    CheckSameAsset -->|Yes| ReturnOne["Return price = 1"]
    CheckSameAsset -->|No| MaybeReplace
    MaybeReplace --> GetManualPrices
    
    GetManualPrices -->|Found| ReturnManual["Return manual price"]
    GetManualPrices -->|Not found| QueryFiatPair
    QueryFiatPair -->|Is fiat pair| ReturnFiat["Return fiat rate"]
    QueryFiatPair -->|Not fiat| GetSpecialUSDPrices
    
    GetSpecialUSDPrices --> CheckBSQ
    CheckBSQ -->|Yes| ReturnBSQPrice["Return BTC_PER_BSQ * BTC_price"]
    CheckBSQ -->|No| CheckKFEE
    CheckKFEE -->|Yes| ReturnKFEEPrice["Return $0.01"]
    CheckKFEE -->|No| MaybeGetEvmToken
    
    MaybeGetEvmToken --> CheckInSpecialTokens
    CheckInSpecialTokens -->|Yes| HandleDefiPrice
    CheckInSpecialTokens -->|No| CheckProtocol
    
    CheckProtocol -->|Yes| GetUnderlyingAssetPrice
    CheckProtocol -->|No| CheckUnderlying
    CheckUnderlying -->|Yes| GetUnderlyingAssetPrice
    CheckUnderlying -->|No| QueryOracleInstances["_query_oracle_instances()"]
    
    HandleDefiPrice --> GetUnderlyingAssetPrice
    GetUnderlyingAssetPrice --> ProtocolSwitch
    
    ProtocolSwitch --> LPPoolLogic
    ProtocolSwitch --> CurveLogic
    ProtocolSwitch --> YearnLogic
    ProtocolSwitch --> UniswapV3Logic
    ProtocolSwitch --> BalancerLogic
    ProtocolSwitch --> OtherProtocolLogic
    ProtocolSwitch --> UnderlyingTokensLogic
```

Sources: [rotkehlchen/inquirer.py:760-808](), [rotkehlchen/inquirer.py:632-709](), [rotkehlchen/inquirer.py:211-319]()

## Code Organization

### Main Implementation Files

| File | Purpose |
|------|---------|
| `rotkehlchen/inquirer.py` | Main `Inquirer` class with `get_underlying_asset_price()` and special pricing routing. |
| `rotkehlchen/history/price.py` | `PriceHistorian` class with `get_price_for_special_asset()` for historical prices. |
| `rotkehlchen/chain/ethereum/defi/price.py` | `handle_defi_price_query()` for special token pricing. |
| `rotkehlchen/chain/evm/utils.py` | `lp_price_from_uniswaplike_pool_contract()` for LP tokens. |

Sources: [rotkehlchen/inquirer.py:1-195](), [rotkehlchen/history/price.py:149-225]()

### Testing Special Asset Pricing

Test coverage for special asset pricing is extensive in `rotkehlchen/tests/unit/test_inquirer.py`.

**Key Test Cases:**
*   `test_price_underlying_tokens()`: Tests weighted underlying token pricing [rotkehlchen/tests/unit/test_inquirer.py:393-413]().
*   `test_find_uniswap_v2_lp_token_price()`: Tests Uniswap V2 LP pricing [rotkehlchen/tests/unit/test_inquirer.py:419-432]().
*   `test_find_curve_lp_token_price()`: Tests Curve pool pricing across chains [rotkehlchen/tests/unit/test_inquirer.py:520-557]().
*   `test_find_velodrome_v2_lp_token_price()`: Tests Velodrome LP tokens [rotkehlchen/tests/unit/test_inquirer.py:483-494]().

Sources: [rotkehlchen/tests/unit/test_inquirer.py:393-557]()

---

