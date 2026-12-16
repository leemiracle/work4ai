<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Market Data Aggregation · fetched 2026-11-19 -->

# Market Data Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_klines.go](api/handler_klines.go)
- [api/handler_trader_symbol_test.go](api/handler_trader_symbol_test.go)
- [hook/README.md](hook/README.md)
- [hook/hooks.go](hook/hooks.go)
- [hook/http_client_hook.go](hook/http_client_hook.go)
- [hook/ip_hook.go](hook/ip_hook.go)
- [hook/trader_hook.go](hook/trader_hook.go)
- [kernel/hyperliquid_rank_test.go](kernel/hyperliquid_rank_test.go)
- [market/api_client.go](market/api_client.go)
- [market/data.go](market/data.go)
- [market/data_hyperliquid_xyz_test.go](market/data_hyperliquid_xyz_test.go)
- [market/data_klines.go](market/data_klines.go)
- [market/data_test.go](market/data_test.go)
- [market/timeframe.go](market/timeframe.go)
- [market/types.go](market/types.go)
- [provider/hyperliquid/kline.go](provider/hyperliquid/kline.go)
- [provider/hyperliquid/kline_test.go](provider/hyperliquid/kline_test.go)
- [trader/bitget/trader_orders.go](trader/bitget/trader_orders.go)
- [trader/gate/trader_orders.go](trader/gate/trader_orders.go)
- [trader/hyperliquid/symbol_conversion_test.go](trader/hyperliquid/symbol_conversion_test.go)
- [trader/kucoin/trader_orders.go](trader/kucoin/trader_orders.go)
- [web/src/lib/api/index.ts](web/src/lib/api/index.ts)

</details>



The `market` package forms the core data aggregation subsystem of NOFX, responsible for polling multi-exchange candlestick data (klines), calculating real-time technical indicators (EMA, MACD, RSI, ATR, Bollinger Bands), managing funding rates, tracking open interest, and routing asset queries across crypto, forex, and specialized decentralized asset networks (such as Hyperliquid's `xyz` dex). This page details the collection pipeline, timeframe normalization, data structures, exchange fallback mechanisms, and API endpoint integration.

---

## 1. Collection Pipeline & Orchestration

The market data collection pipeline is orchestrated primarily via `market.Get` and `market.GetWithExchange`, which normalize trading symbols, detect asset classes (such as stock/forex perpetuals on Hyperliquid vs. traditional crypto perpetuals), fetch multiple timeframe klines concurrently or sequentially, validate data freshness to prevent price freeze staleness, and compute technical indicator series [market/data.go:28-142]().

HTTP endpoints expose this pipeline via `api.Server.handleKlines`, which inspects query parameters (`symbol`, `interval`, `exchange`, `limit`), maps exchanges to the appropriate upstream provider (CoinAnk for centralized crypto exchanges, Hyperliquid for native perps/xyz assets, Alpaca for US stocks, TwelveData for forex/metals), and returns sanitized JSON arrays [api/handler_klines.go:24-82]().

### Pipeline Architecture

```mermaid
graph TD
    A["API Client Request"] -->|"/api/klines?symbol=BTCUSDT&exchange=binance"| B["api.Server.handleKlines"]
    B -->|"Route by Exchange"| C{"Exchange Type"}
    C -->| "binance / bybit / okx" | D["getKlinesFromCoinank"]
    C -->| "hyperliquid / xyz" | E["s.getKlinesFromHyperliquid"]
    C -->| "alpaca" | F["s.getKlinesFromAlpaca"]
    C -->| "forex / metals" | G["s.getKlinesFromTwelveData"]
    D --> H["coinank_api.Kline"]
    E --> I["hyperliquid.Client.GetCandles"]
    H --> J["market.Kline Array"]
    I --> J
    J --> K["HTTP Response JSON"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [market/data.go:28-142](), [api/handler_klines.go:24-82]()*

---

## 2. Klines, Timeframes, and Technical Indicators

Timeframe parsing and validation are handled by `market.NormalizeTimeframe` and `market.TFDuration`, which enforce a canonical set of intervals ranging from `1m` to `1d` [market/timeframe.go:10-44](). 

Kline retrieval functions (`getKlinesFromCoinAnk` and `getKlinesFromHyperliquid`) map string intervals to exchange-specific SDK enums [market/data_klines.go:18-152](). When fetching data from CoinAnk's free open API, the package uses backward chronological scanning (`coinank_enum.To`) and implements automatic fallback to Binance if exchange-specific liquidity or index queries fail [market/data_klines.go:76-96]().

### Timeframe & Indicator Flow

```mermaid
graph TD
    A["market.GetWithTimeframes"] --> B["market.NormalizeTimeframe"]
    B --> C{"Is Xyz Dex Asset?"}
    C -->|Yes| D["getKlinesFromHyperliquid"]
    C -->|No| E["getKlinesFromCoinAnk"]
    D --> F["calculateTimeframeSeries"]
    E --> F
    F --> G["Calculate EMA20 / EMA50"]
    F --> H["Calculate MACD"]
    F --> I["Calculate RSI7 / RSI14"]
    F --> J["Calculate BOLL Upper/Middle/Lower"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [market/data.go:144-213](), [market/timeframe.go:10-44](), [market/data_klines.go:18-153]*

---

## 3. Data Structures & Types

The `market` package defines comprehensive data contracts to encapsulate candles, indicators, open interest, and multi-timeframe series [market/types.go:6-77]().

*   `Data`: The top-level aggregated market data struct containing current prices, price change percentages across 1h and 4h horizons, current indicator values, open interest, funding rate, and intraday/longer-term context [market/types.go:6-20]().
*   `KlineBar`: Represents a single OHLCV candlestick with millisecond timestamps (`Time`, `Open`, `High`, `Low`, `Close`, `Volume`) [market/types.go:22-30]().
*   `TimeframeSeriesData`: Aggregates full OHLCV arrays alongside pre-calculated indicator vectors (`EMA20Values`, `EMA50Values`, `MACDValues`, `RSI7Values`, `RSI14Values`, `BOLLUpper`, `BOLLMiddle`, `BOLLLower`, and `ATR14`) for a specific timeframe [market/types.go:32-48]().
*   `OIData` & `IntradayData`: Specialized telemetry containers capturing open interest metrics and short-term (3-minute interval) indicator series [market/types.go:50-65]().

Sources: [market/types.go:6-77]()

---

## 4. Exchange-Specific Providers & Fallback Logic

To handle fragmented liquidity across centralized exchanges and decentralized perpetual protocols, `market` delegates data fetching based on asset metadata and exchange flags [market/data.go:34-78]().

1.  **Hyperliquid & XYZ Assets**: Assets recognized as Hyperliquid perpetuals or `xyz` dex instruments (stocks, forex, commodities) are routed directly to `hyperliquid.Client.GetCandles`, preserving the required `xyz:` prefix formatting [market/data_klines.go:115-152]().
2.  **CoinAnk Integration**: Centralized cryptocurrency exchanges (Binance, Bybit, OKX, Bitget, Gate, Aster) use `coinank_api.Kline` [market/data_klines.go:18-113](). Symbol formatting adjustments (e.g., converting `BTCUSDT` to OKX's `BTC-USDT-SWAP` format) are automatically applied [api/handler_klines.go:160-169]().
3.  **Staleness Detection**: The function `isStaleData` evaluates consecutive klines to detect price freeze conditions, throwing guard errors before corrupting AI decision prompts [market/data.go:61-65]().

Sources: [market/data.go:34-78](), [market/data_klines.go:18-152](), [api/handler_klines.go:160-169]()

---

## 5. HTTP API Client & Hook Integration

The package interacts with external APIs via robust HTTP client implementations [market/api_client.go](). Network calls incorporate hook integrations (`hook/` package) that support custom proxy routing, IP rotation, and HTTP client interceptors [hook/http_client_hook.go](). This ensures high availability when polling rate-limited public market data endpoints across cloud provider regions.

Sources: [market/api_client.go](), [hook/http_client_hook.go]()

---

