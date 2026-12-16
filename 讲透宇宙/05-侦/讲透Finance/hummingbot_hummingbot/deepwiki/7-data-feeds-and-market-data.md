<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 7 Data Feeds and Market Data · fetched 2026-11-12 -->

# Data Feeds and Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
- [hummingbot/client/config/client_config_map.py](hummingbot/client/config/client_config_map.py)
- [hummingbot/client/config/conf_migration.py](hummingbot/client/config/conf_migration.py)
- [hummingbot/client/ui/__init__.py](hummingbot/client/ui/__init__.py)
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/rate_oracle.py](hummingbot/core/rate_oracle/rate_oracle.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/core/utils/__init__.py](hummingbot/core/utils/__init__.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py](hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py)
- [hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py](hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py](hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py)
- [hummingbot/data_feed/candles_feed/candles_base.py](hummingbot/data_feed/candles_feed/candles_base.py)
- [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py](hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py](hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py](hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py](hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py)
- [hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py](hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py](hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/client/ui/test_login_prompt.py](test/hummingbot/client/ui/test_login_prompt.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/core/rate_oracle/test_rate_oracle.py](test/hummingbot/core/rate_oracle/test_rate_oracle.py)
- [test/hummingbot/core/test_network_base.py](test/hummingbot/core/test_network_base.py)
- [test/hummingbot/core/utils/test_map_df_to_str.py](test/hummingbot/core/utils/test_map_df_to_str.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)
- [test/hummingbot/strategy/__init__.py](test/hummingbot/strategy/__init__.py)

</details>



This section provides an overview of the data feed subsystem in Hummingbot. This system is responsible for providing real-time and historical price data, cross-asset valuation rates, and OHLCV (Open, High, Low, Close, Volume) candle data to strategies and controllers.

The subsystem is divided into three primary components:
1.  **Candles Feeds**: High-performance OHLCV data streams.
2.  **Rate Oracle**: A singleton service for asset conversion and valuation.
3.  **Market Data Provider**: A high-level abstraction for V2 strategies to consume multiplexed data.

## System Overview

The following diagram illustrates how data flows from external sources (Exchanges and Gateway) through the internal data feed entities to the strategy layer.

### Data Flow Architecture
```mermaid
graph TD
    subgraph "ExternalSources"
        CEX["Centralized Exchanges (Binance, OKX, etc.)"]
        GW["Gateway (DEXs/AMM)"]
    end

    subgraph "DataFeedSubsystem"
        CF["CandlesBase (BinanceSpotCandles, etc.)"]
        RO["RateOracle (Singleton)"]
        MDP["MarketDataProvider"]
    end

    subgraph "StrategyLayer"
        V1["StrategyBase (V1)"]
        V2["StrategyV2Base / Controllers"]
    end

    CEX -- "WS/REST" --> CF
    CEX -- "REST" --> RO
    GW -- "HTTP/RPC" --> MDP
    
    CF -- "OHLCV Data" --> MDP
    RO -- "Price Rates" --> V1
    RO -- "Price Rates" --> MDP
    MDP -- "Multiplexed Data" --> V2
```
**Sources:** [hummingbot/data_feed/market_data_provider.py:28-49](), [hummingbot/core/rate_oracle/rate_oracle.py:60-89](), [hummingbot/data_feed/candles_feed/candles_base.py:21-45]()

---

## Candles Feed

The Candles Feed provides a standardized way to consume OHLCV data. Every exchange-specific candle feed inherits from `CandlesBase` [hummingbot/data_feed/candles_feed/candles_base.py:21](), which maintains a `deque` of candle records to ensure efficient memory usage and fast access to recent history [hummingbot/data_feed/candles_feed/candles_base.py:54]().

*   **Standardized Intervals**: Supports various timeframes from "1s" to "1M" mapped to seconds via `interval_to_seconds` [hummingbot/data_feed/candles_feed/candles_base.py:28-45]().
*   **Dual-Mode Operation**: Uses REST polling via `fetch_candles` for historical data initialization and WebSockets via `listen_for_subscriptions` for real-time updates [hummingbot/data_feed/candles_feed/candles_base.py:73-74]().
*   **Implementation Coverage**: Includes specialized classes for major exchanges such as `BinanceSpotCandles` [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:10](), `KrakenSpotCandles` [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:11](), and others.

For details, see [Candles Feed (#7.1)].

**Sources:** [hummingbot/data_feed/candles_feed/candles_base.py:49-65](), [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:10-20](), [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:11-23]()

---

## Rate Oracle and Price Sources

The `RateOracle` is a singleton service [hummingbot/core/rate_oracle/rate_oracle.py:70-73]() that provides exchange rates between any two tokens. It is primarily used for:
*   **Global Valuation**: Converting all balances to a common quote currency (defaulting to USD) for performance reporting [hummingbot/core/rate_oracle/rate_oracle.py:87]().
*   **Cross-Asset Pricing**: Helping strategies calculate profitability when trading across different base/quote pairs.

The `RateOracle` aggregates data from multiple `RateSourceBase` implementations, including `BinanceRateSource`, `KucoinRateSource`, `CoinGeckoRateSource`, and `CoinCapRateSource` [hummingbot/core/rate_oracle/rate_oracle.py:38-57](). It also allows falling back to live order books from registered connectors via `_get_rate_from_connectors` if a rate is not found in the primary source [hummingbot/core/rate_oracle/rate_oracle.py:103-122]().

For details, see [Rate Oracle and Price Sources (#7.2)].

**Sources:** [hummingbot/core/rate_oracle/rate_oracle.py:60-89](), [hummingbot/client/config/client_config_map.py:27-28]()

---

## Market Data Provider

The `MarketDataProvider` is a utility class designed for the V2 Strategy Framework. It acts as a facade that simplifies how `StrategyV2Base` and its `ControllerBase` components interact with market data.

*   **Multiplexing**: It manages multiple `CandlesFeed` instances and `ConnectorBase` instances simultaneously [hummingbot/data_feed/market_data_provider.py:40-41]().
*   **Non-Trading Connectors**: It can spin up "non-trading" connector instances using `LazyDict` [hummingbot/data_feed/market_data_provider.py:45]()—connectors initialized without requiring full API keys—to fetch public market data (order books, trades).
*   **Gateway Integration**: It facilitates price discovery for DEXs by communicating with the `GatewayHttpClient` for price and swap provider info [hummingbot/data_feed/market_data_provider.py:121-138]().

For details, see [Market Data Provider (#7.3)].

**Sources:** [hummingbot/data_feed/market_data_provider.py:28-49](), [hummingbot/data_feed/market_data_provider.py:106-145]()

---

## Code Entity Map

The following diagram maps the logical data concepts to their specific implementations in the codebase.

### Entity Relationship Diagram
```mermaid
classDiagram
    class RateOracle {
        +get_instance()
        +get_pair_rate(pair)
        +source: RateSourceBase
        +_connectors: Dict
    }
    class CandlesBase {
        +_candles: deque
        +fetch_candles()
        +listen_for_subscriptions()
        +interval_to_seconds: bidict
    }
    class MarketDataProvider {
        +candles_feeds: Dict
        +connectors: Dict
        +_non_trading_connectors: LazyDict
        +initialize_candles_feed(config)
        +get_price_by_type(connector, pair, type)
    }
    class GatewayHttpClient {
        +get_price(network, base, quote)
        +get_default_swap_provider(network)
    }

    RateOracle --|> NetworkBase
    CandlesBase --|> NetworkBase
    MarketDataProvider ..> CandlesBase : manages
    MarketDataProvider ..> RateOracle : queries
    MarketDataProvider ..> GatewayHttpClient : queries
```
**Sources:** [hummingbot/core/rate_oracle/rate_oracle.py:60](), [hummingbot/data_feed/candles_feed/candles_base.py:21](), [hummingbot/data_feed/market_data_provider.py:28](), [hummingbot/core/gateway/gateway_http_client.py:63]()

---

