<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 6 Market Data Layer · fetched 2026-11-12 -->

# Market Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/__init__.py](backend_api_python/app/data_sources/__init__.py)
- [backend_api_python/app/data_sources/asia_stock_kline.py](backend_api_python/app/data_sources/asia_stock_kline.py)
- [backend_api_python/app/data_sources/base.py](backend_api_python/app/data_sources/base.py)
- [backend_api_python/app/data_sources/cache_manager.py](backend_api_python/app/data_sources/cache_manager.py)
- [backend_api_python/app/data_sources/circuit_breaker.py](backend_api_python/app/data_sources/circuit_breaker.py)
- [backend_api_python/app/data_sources/cn_stock.py](backend_api_python/app/data_sources/cn_stock.py)
- [backend_api_python/app/data_sources/factory.py](backend_api_python/app/data_sources/factory.py)
- [backend_api_python/app/data_sources/forex.py](backend_api_python/app/data_sources/forex.py)
- [backend_api_python/app/data_sources/futures.py](backend_api_python/app/data_sources/futures.py)
- [backend_api_python/app/data_sources/us_stock.py](backend_api_python/app/data_sources/us_stock.py)
- [backend_api_python/app/markets/registry.py](backend_api_python/app/markets/registry.py)
- [backend_api_python/app/routes/kline.py](backend_api_python/app/routes/kline.py)
- [backend_api_python/app/routes/market.py](backend_api_python/app/routes/market.py)
- [backend_api_python/app/services/kline.py](backend_api_python/app/services/kline.py)
- [backend_api_python/tests/test_three_minute_timeframe.py](backend_api_python/tests/test_three_minute_timeframe.py)

</details>



The Market Data Layer in QuantDinger is a unified, multi-tier system designed to provide consistent OHLCV (K-line) and ticker data across diverse asset classes, including Crypto, US Stocks, CN Stocks, HK Stocks, Forex, Futures, and MOEX [backend_api_python/app/markets/registry.py:21-29](). It abstracts the complexities of multiple upstream APIs (CCXT, yfinance, Twelve Data, Tiingo, AkShare) into a standardized interface for both the frontend UI and the Strategy Engine.

## Two-Tier Architecture

QuantDinger separates market data concerns into two distinct layers:

1.  **Data Sources (`data_sources`)**: Low-level adapters that implement the `BaseDataSource` interface. They handle raw API communication, normalization of vendor-specific data shapes, and specific error handling for each provider [backend_api_python/app/data_sources/base.py:28-56]().
2.  **Data Providers & Services**: Higher-level services like `KlineService` that coordinate caching, fallback logic, and complex data types like macroeconomics or news [backend_api_python/app/services/kline.py:14-18]().

### Data Flow Overview

The following diagram illustrates how a request for market data flows from the API through the factory to the specific adapters.

**Market Data Entity Mapping**
```mermaid
graph TD
    subgraph "API Space"
        R["/api/kline"] --> KS["KlineService"]
        R2["/api/market/symbols/search"] --> SS["SymbolSearch"]
    end

    subgraph "Service Space"
        KS --> DSF["DataSourceFactory.get_source()"]
        KS --> CM["CacheManager (Redis/Local)"]
    end

    subgraph "Adapter Space (data_sources)"
        DSF --> CDS["CryptoDataSource (CCXT)"]
        DSF --> USDS["USStockDataSource (yfinance/Finnhub)"]
        DSF --> CNDS["CNStockDataSource (Multi-Tier)"]
        DSF --> FXDS["ForexDataSource (TwelveData/Tiingo)"]
    end

    subgraph "External Providers"
        CDS --> BIN["Binance/OKX/etc"]
        USDS --> YF["yfinance"]
        USDS --> FH["Finnhub"]
        CNDS --> AK["AkShare"]
        FXDS --> TD["Twelve Data"]
    end

    style DSF stroke-width:4px
    style CDS stroke-width:2px
```
**Sources:** [backend_api_python/app/routes/kline.py:64-131](), [backend_api_python/app/data_sources/factory.py:71-156](), [backend_api_python/app/services/kline.py:21-69]()

## DataSourceFactory

The `DataSourceFactory` is the central registry for all market data adapters. It uses a normalization process to map various input strings (e.g., "us_stock", "equity", "alpaca") to canonical market keys like `USStock` [backend_api_python/app/data_sources/factory.py:30-68]().

*   **Normalization**: The `normalize_market` method ensures that regardless of the source (web UI or AI agent), the correct adapter is selected [backend_api_python/app/data_sources/factory.py:102-134]().
*   **Source Mapping**: Maps canonical markets to specific class implementations, such as `CryptoDataSource` for "Crypto" or `ForexDataSource` for "Forex" [backend_api_python/app/data_sources/factory.py:186-202]().

**Sources:** [backend_api_python/app/data_sources/factory.py:71-202]()

## Resiliency and Performance

To ensure high availability and minimize latency, the Market Data Layer implements several protective patterns:

### Caching and Request Guarding
QuantDinger uses a multi-layered caching strategy. 
*   **Application Cache**: `DataCache` provides thread-safe LRU eviction and TTL management for real-time quotes and K-lines [backend_api_python/app/data_sources/cache_manager.py:43-64]().
*   **Request Guard**: The `guarded_cached` utility in the API layer prevents "cache stampedes" by managing concurrency and providing stale-while-revalidate capabilities [backend_api_python/app/routes/kline.py:115-131]().

### Rate Limiting and Circuit Breakers
*   **Circuit Breakers**: Individual data sources are wrapped in circuit breakers to prevent failing upstreams from hanging the system [backend_api_python/app/data_sources/__init__.py:18-21]().
*   **Rate Limiting**: Adapters include logic for exponential backoff and "transient error" detection to handle API rate limits gracefully [backend_api_python/app/data_sources/asia_stock_kline.py:50-74]().
*   **Resource Guard**: Monitors file descriptor (FD) availability before initiating expensive network calls to prevent system exhaustion [backend_api_python/app/data_sources/asia_stock_kline.py:216-220]().

### Multi-Tier Fallback
For complex markets like China A-Shares, the system uses a tiered fallback mechanism:
1.  **Tier 1**: Paid, reliable providers (e.g., Twelve Data) [backend_api_python/app/data_sources/cn_stock.py:65-68]().
2.  **Tier 2**: Fast, free regional providers (e.g., Tencent) [backend_api_python/app/data_sources/cn_stock.py:78-82]().
3.  **Tier 3**: Global fallbacks (e.g., yfinance) [backend_api_python/app/data_sources/cn_stock.py:93-96]().
4.  **Tier 4**: Fragile/Community scrapers (e.g., AkShare) [backend_api_python/app/data_sources/cn_stock.py:106-110]().

**Sources:** [backend_api_python/app/data_sources/cache_manager.py:43-139](), [backend_api_python/app/data_sources/cn_stock.py:30-124](), [backend_api_python/app/data_sources/asia_stock_kline.py:50-74]()

## Sub-Topics

### [Market Data Sources](#6.1)
Detailed documentation on raw market data adapters. Covers CCXT for crypto, yfinance/Finnhub for US stocks, and the specialized fallback logic for Asian markets. Includes details on timeframe resampling (e.g., creating 3m bars from 1m data) and symbol normalization.
For details, see [Market Data Sources](#6.1).

### [Data Providers: Macro, News, and Sentiment](#6.2)
Overview of non-price data streams. Covers the integration with FRED/BLS for economic indicators, news sentiment via Adanos, and the multi-provider search service (Tavily/GDELT) used by AI agents for market context.
For details, see [Data Providers: Macro, News, and Sentiment](#6.2).

**Sources:** [backend_api_python/app/markets/registry.py:36-198](), [backend_api_python/app/routes/market.py:157-175]()

---

