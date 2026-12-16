<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 7 WebSocket API (CCXT Pro) · fetched 2026-11-12 -->

# WebSocket API (CCXT Pro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [php/abstract/binance.php](php/abstract/binance.php)
- [php/abstract/binancecoinm.php](php/abstract/binancecoinm.php)
- [php/abstract/binanceus.php](php/abstract/binanceus.php)
- [php/abstract/binanceusdm.php](php/abstract/binanceusdm.php)
- [php/async/abstract/binance.php](php/async/abstract/binance.php)
- [php/async/abstract/binancecoinm.php](php/async/abstract/binancecoinm.php)
- [php/async/abstract/binanceus.php](php/async/abstract/binanceus.php)
- [php/async/abstract/binanceusdm.php](php/async/abstract/binanceusdm.php)
- [php/async/binance.php](php/async/binance.php)
- [php/binance.php](php/binance.php)
- [php/pro/binance.php](php/pro/binance.php)
- [php/pro/bingx.php](php/pro/bingx.php)
- [php/pro/bitmex.php](php/pro/bitmex.php)
- [php/pro/bybit.php](php/pro/bybit.php)
- [php/pro/cryptocom.php](php/pro/cryptocom.php)
- [php/pro/gate.php](php/pro/gate.php)
- [php/pro/htx.php](php/pro/htx.php)
- [php/pro/okx.php](php/pro/okx.php)
- [php/test/base/test_safe_methods.php](php/test/base/test_safe_methods.php)
- [python/ccxt/abstract/binance.py](python/ccxt/abstract/binance.py)
- [python/ccxt/abstract/binancecoinm.py](python/ccxt/abstract/binancecoinm.py)
- [python/ccxt/abstract/binanceus.py](python/ccxt/abstract/binanceus.py)
- [python/ccxt/abstract/binanceusdm.py](python/ccxt/abstract/binanceusdm.py)
- [python/ccxt/async_support/binance.py](python/ccxt/async_support/binance.py)
- [python/ccxt/binance.py](python/ccxt/binance.py)
- [python/ccxt/pro/apex.py](python/ccxt/pro/apex.py)
- [python/ccxt/pro/binance.py](python/ccxt/pro/binance.py)
- [python/ccxt/pro/bitmex.py](python/ccxt/pro/bitmex.py)
- [python/ccxt/pro/bybit.py](python/ccxt/pro/bybit.py)
- [python/ccxt/pro/cryptocom.py](python/ccxt/pro/cryptocom.py)
- [python/ccxt/pro/gate.py](python/ccxt/pro/gate.py)
- [python/ccxt/pro/okx.py](python/ccxt/pro/okx.py)
- [python/ccxt/pro/p2b.py](python/ccxt/pro/p2b.py)
- [python/ccxt/test/base/test_safe_methods.py](python/ccxt/test/base/test_safe_methods.py)

</details>



## Purpose and Scope

This document describes CCXT Pro, the professional WebSocket extension of the CCXT library that provides real-time streaming market data and trading functionality. CCXT Pro extends the unified REST API with asynchronous streaming methods for receiving continuous updates from cryptocurrency exchanges.

**For information about the REST API**, see [API Reference](#4). **For WebSocket architecture and implementation patterns**, see [WebSocket Architecture](#7.1). **For streaming data methods and patterns**, see [Real-time Data Streaming](#7.2).

CCXT Pro implements a subscription-based model where clients call `watch*` methods to subscribe to exchange data streams. These methods return promises that resolve with data updates as they arrive from the exchange, allowing applications to react to market changes in real-time without polling.

## Overview of CCXT Pro Architecture

CCXT Pro is built as a layer on top of the base CCXT library, extending exchange classes with WebSocket capabilities while maintaining the same unified API philosophy. The architecture follows the same multi-language transpilation model as the base library.

### CCXT Pro System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["User Application"]
    end
    
    subgraph "CCXT Pro Layer"
        PRO_EXCHANGE["Pro Exchange Classes<br/>python/ccxt/pro/binance.py<br/>php/pro/okx.php"]
        WATCH_METHODS["Watch Methods<br/>watchTicker()<br/>watchOrderBook()<br/>watchTrades()"]
        UNWATCH_METHODS["UnWatch Methods<br/>unWatchTicker()<br/>unWatchOrderBook()"]
    end
    
    subgraph "Base CCXT Layer"
        BASE_EXCHANGE["Base Exchange Classes<br/>python/ccxt/binance.py"]
        REST_METHODS["REST Methods<br/>fetchTicker()<br/>fetchOrderBook()"]
    end
    
    subgraph "WebSocket Infrastructure"
        WS_CLIENT["WebSocket Client<br/>python/ccxt/async_support/base/ws/client.py"]
        CACHE["Data Cache<br/>ArrayCache<br/>ArrayCacheBySymbolById"]
        SUBSCRIPTIONS["Subscription Manager"]
    end
    
    subgraph "Exchange WebSocket APIs"
        WS_BINANCE["Binance WS API"]
        WS_OKX["OKX WS API"]
        WS_OTHER["Other Exchange WS"]
    end
    
    APP --> WATCH_METHODS
    APP --> UNWATCH_METHODS
    WATCH_METHODS --> PRO_EXCHANGE
    UNWATCH_METHODS --> PRO_EXCHANGE
    PRO_EXCHANGE --> BASE_EXCHANGE
    PRO_EXCHANGE --> WS_CLIENT
    PRO_EXCHANGE --> CACHE
    PRO_EXCHANGE --> SUBSCRIPTIONS
    BASE_EXCHANGE --> REST_METHODS
    WS_CLIENT --> WS_BINANCE
    WS_CLIENT --> WS_OKX
    WS_CLIENT --> WS_OTHER
    CACHE --> WATCH_METHODS
```
Sources: [python/ccxt/pro/binance.py:19-23](), [php/pro/okx.php:21-23](), [python/ccxt/binance.py:40-43](), [python/ccxt/async_support/base/ws/client.py:10-11](), [python/ccxt/pro/binance.py:7-7]()

## Core Components

### Pro Exchange Classes

CCXT Pro exchange implementations extend their base REST counterparts with WebSocket-specific functionality. Each pro exchange class inherits from the base exchange and adds streaming capabilities by overriding the `describe` method and adding `watch*` methods.
For details, see [WebSocket Architecture](#7.1).

| Component | Location | Purpose |
|-----------|----------|---------|
| Pro Exchange Implementations | `python/ccxt/pro/*.py` | Exchange-specific WebSocket implementations |
| Pro Base Classes | `python/ccxt/async_support/base/ws/` | Foundation classes for WebSocket functionality |
| Cache Mechanisms | `ArrayCache`, `ArrayCacheBySymbolById` | Specialized caches for streaming data |

Sources: [python/ccxt/pro/binance.py:19-23](), [php/pro/binance.php:22-26](), [python/ccxt/pro/binance.py:7-7]()

### Watch Methods Taxonomy

```mermaid
graph LR
    subgraph "Public Data Streams"
        WATCH_TICKER["watchTicker()"]
        WATCH_TICKERS["watchTickers()"]
        WATCH_ORDERBOOK["watchOrderBook()"]
        WATCH_TRADES["watchTrades()"]
        WATCH_OHLCV["watchOHLCV()"]
        WATCH_MARK_PRICES["watchMarkPrices()"]
        WATCH_BIDS_ASKS["watchBidsAsks()"]
    end
    
    subgraph "Private Data Streams"
        WATCH_BALANCE["watchBalance()"]
        WATCH_ORDERS["watchOrders()"]
        WATCH_MY_TRADES["watchMyTrades()"]
        WATCH_POSITIONS["watchPositions()"]
        WATCH_LIQUIDATIONS["watchLiquidations()"]
        WATCH_MY_LIQUIDATIONS["watchMyLiquidations()"]
    end
    
    subgraph "Subscription Control"
        UNWATCH["unWatch*() methods"]
    end
    
    WATCH_TICKER --> UNWATCH
    WATCH_ORDERBOOK --> UNWATCH
    WATCH_ORDERS --> UNWATCH
```
Sources: [python/ccxt/pro/binance.py:27-84](), [python/ccxt/pro/bybit.py:28-67](), [php/pro/okx.php:24-52]()

## WebSocket Connection Lifecycle

### Connection State Machine

The WebSocket client manages connection states automatically. When a `watch*` method is called:

1.  **Connection Establishment**: If no connection exists, a WebSocket connection is opened to the exchange URL defined in `urls['api']['ws']`.
2.  **Subscription**: A subscription message is sent to the exchange for the requested data stream.
3.  **Data Reception**: Updates are received and cached using classes like `ArrayCache`.
4.  **Promise Resolution**: The method promise/future resolves with the latest data.
5.  **Continuous Updates**: Subsequent calls to the same `watch*` method return updated data as it arrives.

Sources: [python/ccxt/pro/binance.py:85-131](), [python/ccxt/pro/gate.py:80-96]()

## Data Caching and Updates

### Cache Architecture

CCXT Pro uses specialized cache classes to maintain the state of streaming data. These are typically imported from the base WebSocket support.

```mermaid
graph TB
    subgraph "Exchange WebSocket"
        WS_UPDATES["OrderBook Updates<br/>Snapshot<br/>Deltas"]
    end
    
    subgraph "CCXT Pro Cache"
        ARRAY_CACHE["ArrayCache<br/>python/ccxt/pro/binance.py"]
        TS_CACHE["ArrayCacheByTimestamp"]
        SYM_CACHE["ArrayCacheBySymbolById"]
    end
    
    subgraph "Application"
        WATCH_CALL["watchOrderBook()"]
        RETURNED_OB["Returned OrderBook"]
    end
    
    WS_UPDATES --> ARRAY_CACHE
    ARRAY_CACHE --> WATCH_CALL
    WATCH_CALL --> RETURNED_OB
```
Sources: [python/ccxt/pro/binance.py:7-7](), [php/pro/binance.php:17-20]()

CCXT Pro maintains internal caches for streaming data to provide:
- **Consistency**: Each `watch*` call returns a complete data structure, not just deltas.
- **Efficiency**: Order books are incrementally updated from deltas.
- **Snapshot Management**: Initial snapshots are fetched and maintained (e.g., `fetchPositionsSnapshot` option).
- **Synchronization**: Ensures data integrity across multiple subscriptions.

Sources: [python/ccxt/pro/bybit.py:132-133](), [php/pro/bingx.php:90-93]()

## Unified Watch Methods

For details on specific `watch*` methods and their usage, see [Real-time Data Streaming](#7.2).

### Public Market Data Methods

#### `watchTicker()`
Subscribes to real-time ticker updates for a single trading symbol.
Sources: [python/ccxt/pro/binance.py:43-43]()

#### `watchOrderBook()`
Subscribes to real-time order book updates with incremental deltas.
Sources: [python/ccxt/pro/binance.py:38-38]()

#### `watchTrades()`
Subscribes to real-time public trade stream.
Sources: [python/ccxt/pro/binance.py:47-47]()

### Private Account Data Methods

#### `watchBalance()`
Subscribes to real-time balance updates for the authenticated account.
Sources: [python/ccxt/pro/binance.py:29-29]()

#### `watchOrders()`
Subscribes to real-time order updates (new orders, fills, cancellations).
Sources: [python/ccxt/pro/binance.py:40-40]()

#### `watchPositions()`
Subscribes to real-time position updates for derivatives trading.
Sources: [python/ccxt/pro/binance.py:42-42]()

## UnWatch Methods

CCXT Pro provides `unWatch*` methods to explicitly unsubscribe from data streams and clean up resources.

| Method | Purpose |
|--------|---------|
| `unWatchTicker()` | Unsubscribe from ticker updates |
| `unWatchOrderBook()` | Unsubscribe from order book updates |
| `unWatchTrades()` | Unsubscribe from trade stream |
| `unWatchOHLCV()` | Unsubscribe from candlestick data |
| `unWatchOrders()` | Unsubscribe from order updates |
Sources: [python/ccxt/pro/binance.py:70-83](), [python/ccxt/pro/bybit.py:56-66]()

## Authentication for Private Streams

Private WebSocket streams require authentication, often involving a `listenKey` or a signed message.

### Authentication Patterns
- **Listen Key**: Used by exchanges like Binance and BingX where a token is fetched via REST and then used to open the WS.
- **Direct Signing**: Exchanges like Gate or Bybit may require signing the subscription message itself.

Sources: [php/pro/bingx.php:58-58](), [python/ccxt/pro/gate.py:140-143]()

## Rate Limiting and Throttling

WebSocket connections have different rate limits than REST APIs, often defined in the `options` or `streaming` property of the exchange description.

| Feature | Description |
|--------|----------|
| `keepAlive` | The interval for sending heartbeat/ping messages. |
| `streamLimits` | Maximum number of concurrent streams allowed per connection. |
| `subscriptionLimit` | Max subscriptions per individual stream. |

Sources: [python/ccxt/pro/binance.py:133-154](), [php/pro/bingx.php:106-108]()

## Multi-Language Support

CCXT Pro maintains the same multi-language architecture as the base library. The logic is written in TypeScript and transpiled to Python, PHP, and other languages.

**Key Differences:**

**Python:**
- Uses `asyncio` for asynchronous operations.
- Pro classes inherit from `ccxt.async_support.Exchange`.
Sources: [python/ccxt/pro/binance.py:19-19]()

**PHP:**
- Uses `React\Async` and `React\Promise` for asynchronous flow.
- Pro classes reside in the `ccxt\pro` namespace and extend `ccxt\async` counterparts.
Sources: [php/pro/binance.php:3-22]()

## Related Documentation

For additional information on related topics:

- **WebSocket Architecture**: See [WebSocket Architecture](#7.1) for internal directory structure and base classes.
- **Real-time Data Streaming**: See [Real-time Data Streaming](#7.2) for detailed usage of `watch*` methods.
- **API Reference**: See [API Reference](#4) for unified data structures (Tickers, Orders, etc).

---

