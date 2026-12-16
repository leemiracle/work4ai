<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 3 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [php/Exchange.php](php/Exchange.php)
- [php/async/Exchange.php](php/async/Exchange.php)
- [php/pro/ClientTrait.php](php/pro/ClientTrait.php)
- [php/pro/base/functions.php](php/pro/base/functions.php)
- [python/README.md](python/README.md)
- [python/ccxt/__init__.py](python/ccxt/__init__.py)
- [python/ccxt/async_support/__init__.py](python/ccxt/async_support/__init__.py)
- [python/ccxt/async_support/base/exchange.py](python/ccxt/async_support/base/exchange.py)
- [python/ccxt/async_support/base/ws/functions.py](python/ccxt/async_support/base/ws/functions.py)
- [python/ccxt/base/exchange.py](python/ccxt/base/exchange.py)
- [python/ccxt/pro/__init__.py](python/ccxt/pro/__init__.py)
- [python/ccxt/test/exchange/sync/test_fetch_tickers.py](python/ccxt/test/exchange/sync/test_fetch_tickers.py)
- [python/package.json](python/package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document provides a quick start guide for using the CCXT library after installation. It covers basic concepts, instantiation patterns, and common operations for fetching market data. For installation instructions, see [Installation Guide](#2). For detailed examples of specific operations, see [Basic Usage Examples](#3.1). For information about authenticated trading operations, see [Authentication](#3.2).

---

## Overview

CCXT provides a unified interface to interact with over 100 cryptocurrency exchanges through REST and WebSocket APIs. The library is available in multiple languages (JavaScript, Python, PHP, C#, Go, Java) with identical functionality across all implementations.

### Public vs Private APIs

CCXT divides exchange functionality into two categories:

**Public APIs** (no authentication required):
- Market data and trading pair information
- Real-time price feeds and tickers
- Order book depth
- Recent trade history
- OHLCV candlestick data

**Private APIs** (authentication required):
- Account balance queries
- Order placement and cancellation
- Order history and status
- Deposits and withdrawals
- Account management

Sources: [README.md:13-26](), [README.md:337-365]()

---

## Basic Workflow

```mermaid
flowchart TD
    START["User Application"]
    INSTALL["Import CCXT Library"]
    INSTANTIATE["Instantiate Exchange<br/>(e.g., new ccxt.binance())"]
    LOAD["Load Markets<br/>(exchange.loadMarkets())"]
    PUBLIC["Public API Operations<br/>(fetchTicker, fetchOrderBook, etc.)"]
    AUTH["Set API Credentials<br/>(apiKey, secret)"]
    PRIVATE["Private API Operations<br/>(fetchBalance, createOrder, etc.)"]
    
    START --> INSTALL
    INSTALL --> INSTANTIATE
    INSTANTIATE --> LOAD
    LOAD --> PUBLIC
    LOAD --> AUTH
    AUTH --> PRIVATE
    
    style PUBLIC fill:#e1f5ff
    style PRIVATE fill:#ffe1e1
```

**Basic CCXT Usage Flow**

Sources: [README.md:337-378](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:69-73]()

---

## Instantiating an Exchange

All exchanges in CCXT are accessed through exchange-specific classes. Each exchange inherits from a base `Exchange` class that provides common functionality.

### Instantiation Pattern

```mermaid
classDiagram
    class BaseExchange {
        <<base class>>
        +id: string
        +name: string
        +markets: dict
        +symbols: array
        +loadMarkets()
        +fetchTicker(symbol)
        +fetchOrderBook(symbol)
        +fetchTrades(symbol)
        +fetchBalance()
        +createOrder(symbol, type, side, amount, price)
    }
    
    class binance {
        +fetchMarkets()
        +fetchTicker(symbol)
        +createOrder(...)
    }
    
    class kraken {
        +fetchMarkets()
        +fetchTicker(symbol)
        +createOrder(...)
    }
    
    class bybit {
        +fetchMarkets()
        +fetchTicker(symbol)
        +createOrder(...)
    }
    
    BaseExchange <|-- binance
    BaseExchange <|-- kraken
    BaseExchange <|-- bybit
```

**Exchange Class Hierarchy**

Each exchange implementation (e.g., `binance`, `kraken`, `bybit`) extends the base `Exchange` class and implements exchange-specific behavior while maintaining a unified API interface.
Sources: [python/ccxt/base/exchange.py:112-224](), [php/Exchange.php:64-221](), [ts/src/base/Exchange.ts:58-166](), [js/src/base/Exchange.js:58-121]()

### JavaScript/TypeScript

```javascript
const ccxt = require('ccxt');

// Instantiate without credentials (public API only)
const exchange = new ccxt.binance();

// Instantiate with credentials (public + private API)
const authenticatedExchange = new ccxt.binance({
    apiKey: 'YOUR_API_KEY',
    secret: 'YOUR_SECRET'
});

// Dynamic instantiation by exchange ID
const exchangeId = 'kraken';
const dynamicExchange = new ccxt[exchangeId]();
```
Sources: [js/ccxt.js:44-148](), [js/ccxt.d.ts:8-148]()

### Python

```python
import ccxt

# Instantiate without credentials
exchange = ccxt.binance()

# Instantiate with credentials
authenticated_exchange = ccxt.binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET'
})

# Dynamic instantiation
exchange_id = 'kraken'
exchange_class = getattr(ccxt, exchange_id)
dynamic_exchange = exchange_class()
```
Sources: [python/ccxt/__init__.py:60-100]()

### PHP

```php
$exchange = new \ccxt\binance();

$authenticatedExchange = new \ccxt\binance(array(
    'apiKey' => 'YOUR_API_KEY',
    'secret' => 'YOUR_SECRET'
));
```
Sources: [php/Exchange.php:64-65]()

---

## Loading Markets

Before fetching data or placing orders, you must load the exchange's market information. This operation fetches all available trading pairs, their symbols, and metadata.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Exch as "Exchange Instance"
    participant API as "Exchange REST API"
    participant Cache as "markets cache"
    
    App->>Exch: loadMarkets()
    Exch->>API: GET /api/v1/exchangeInfo
    API-->>Exch: Market data response
    Exch->>Cache: Store markets dict
    Exch->>Cache: Store symbols array
    Exch-->>App: Return markets dict
    
    Note over App,Cache: Markets cached for subsequent operations
    
    App->>Exch: fetchTicker('BTC/USDT')
    Exch->>Cache: Look up market info
    Cache-->>Exch: Market metadata
    Exch->>API: GET /api/v1/ticker?symbol=BTCUSDT
    API-->>Exch: Ticker data
    Exch-->>App: Unified ticker structure
```

**Market Loading and Caching Process**

### Example Usage

| Language | Code |
|----------|------|
| JavaScript | `await exchange.loadMarkets()` |
| Python | `exchange.load_markets()` |
| PHP | `$exchange->load_markets()` |

After loading markets, the exchange instance populates two key properties:

- `exchange.markets` - Dictionary mapping unified symbols to market structures.
- `exchange.symbols` - Array of all available unified symbols (e.g., `['BTC/USDT', 'ETH/USDT', ...]`).

Sources: [python/ccxt/base/exchange.py:140-141](), [php/Exchange.php:160-161](), [js/src/base/Exchange.js:112-116]()

---

## Understanding Unified Symbols

CCXT uses a standardized symbol format across all exchanges: `BASE/QUOTE`

| Unified Symbol | Description | Exchange-Specific Format (varies) |
|----------------|-------------|-------------------------------------|
| `BTC/USDT` | Bitcoin to Tether | Binance: `BTCUSDT`, Kraken: `XBTUSDT` |
| `ETH/USD` | Ethereum to US Dollar | Coinbase: `ETH-USD`, Kraken: `ETHUSD` |
| `LTC/BTC` | Litecoin to Bitcoin | Various: `LTCBTC`, `LTC_BTC`, etc. |

**Important:** Always use unified symbols when calling CCXT methods. The library internally converts these to exchange-specific market IDs.

```mermaid
flowchart LR
    USER["User Code<br/>Uses: 'BTC/USDT'"]
    CCXT["CCXT Library<br/>market() / marketId()"]
    BINANCE["Binance API<br/>Expects: 'BTCUSDT'"]
    KRAKEN["Kraken API<br/>Expects: 'XBTUSDT'"]
    COINBASE["Coinbase API<br/>Expects: 'BTC-USDT'"]
    
    USER -->|"Unified Symbol"| CCXT
    CCXT -->|"Exchange-Specific ID"| BINANCE
    CCXT -->|"Exchange-Specific ID"| KRAKEN
    CCXT -->|"Exchange-Specific ID"| COINBASE
```

**Symbol Conversion in CCXT**

Sources: [wiki/Manual.md:100-102]()

---

## Fetching Public Market Data

Once markets are loaded, you can fetch various types of public market data without authentication.

### Common Public API Methods

```mermaid
graph TB
    FETCH_TICKER["fetchTicker(symbol)<br/>Latest price and 24h stats"]
    FETCH_TICKERS["fetchTickers(symbols)<br/>Multiple tickers at once"]
    FETCH_ORDERBOOK["fetchOrderBook(symbol, limit)<br/>Current bids and asks"]
    FETCH_TRADES["fetchTrades(symbol, since, limit)<br/>Recent trade history"]
    FETCH_OHLCV["fetchOHLCV(symbol, timeframe, since, limit)<br/>Candlestick data"]
    FETCH_STATUS["fetchStatus()<br/>Exchange operational status"]
    FETCH_TIME["fetchTime()<br/>Server timestamp"]
    
    FETCH_TICKER -.->|"Returns"| TICKER_STRUCT["Ticker structure<br/>{symbol, bid, ask, last, volume, ...}"]
    FETCH_ORDERBOOK -.->|"Returns"| ORDERBOOK_STRUCT["OrderBook structure<br/>{bids: [[price, amount], ...], asks: [...]}"]
    FETCH_TRADES -.->|"Returns"| TRADES_ARRAY["Trade array<br/>[{price, amount, side, timestamp, ...}, ...]"]
    FETCH_OHLCV -.->|"Returns"| OHLCV_ARRAY["OHLCV array<br/>[[timestamp, open, high, low, close, volume], ...]"]
```

**Public API Methods and Return Structures**

### Example: Fetching a Ticker

**JavaScript:**
```javascript
const ticker = await exchange.fetchTicker('BTC/USDT');
console.log(ticker.last);    // Last trade price
console.log(ticker.bid);     // Best bid price
console.log(ticker.ask);     // Best ask price
console.log(ticker.volume);  // 24h volume
```

**Python:**
```python
ticker = exchange.fetch_ticker('BTC/USDT')
print(ticker['last'])    # Last trade price
print(ticker['bid'])     # Best bid price
print(ticker['ask'])     # Best ask price
print(ticker['volume'])  # 24h volume
```

### Example: Fetching Order Book

**JavaScript:**
```javascript
const orderbook = await exchange.fetchOrderBook('ETH/USDT', 10);
console.log(orderbook.bids[0]);  // [price, amount] - Best bid
console.log(orderbook.asks[0]);  // [price, amount] - Best ask
```

**Python:**
```python
orderbook = exchange.fetch_order_book('ETH/USDT', 10)
print(orderbook['bids'][0])  # [price, amount] - Best bid
print(orderbook['asks'][0])  # [price, amount] - Best ask
```

Sources: [python/ccxt/test/exchange/sync/test_fetch_tickers.py:32-52]()

---

## Configuration Options

When instantiating an exchange, you can pass various configuration options to the constructor:

| Option | Type | Description |
|--------|------|-------------|
| `apiKey` | string | Your API key for authentication |
| `secret` | string | Your API secret for authentication |
| `password` | string | Additional password (some exchanges) |
| `timeout` | number | Request timeout in milliseconds (default: 10000) |
| `enableRateLimit` | boolean | Enable built-in rate limiting (default: true) |
| `verbose` | boolean | Enable debug logging (default: false) |
| `proxyUrl` | string | Proxy URL for all requests |

**Example with options:**

```javascript
const exchange = new ccxt.binance({
    apiKey: 'YOUR_KEY',
    secret: 'YOUR_SECRET',
    enableRateLimit: true,
    timeout: 30000,
    verbose: false
});
```
Sources: [python/ccxt/base/exchange.py:122-124](), [php/Exchange.php:87-92](), [js/src/base/Exchange.js:66-112]()

---

## Rate Limiting

CCXT includes built-in rate limiting to prevent exceeding exchange API limits. By default, the library uses a **leaky bucket** algorithm that queues requests and releases them at a steady rate controlled by the `rateLimit` property.

```mermaid
flowchart TD
    REQ1["Request 1"]
    REQ2["Request 2"]
    REQ3["Request 3"]
    REQ4["Request 4"]
    QUEUE["Request Queue<br/>(Leaky Bucket)"]
    LIMITER["Rate Limiter<br/>Controls release rate"]
    API["Exchange API"]
    
    REQ1 --> QUEUE
    REQ2 --> QUEUE
    REQ3 --> QUEUE
    REQ4 --> QUEUE
    QUEUE --> LIMITER
    LIMITER -->|"Throttled"| API
    
    style LIMITER fill:#ffe1e1
```

**Built-in Rate Limiting Architecture**

### Rate Limiter Configuration

You can switch to a **rolling window** algorithm if preferred:

```python
exchange = ccxt.binance({
    'rateLimiterAlgorithm': 'rollingWindow',
    'rollingWindowSize': 5000  # 5 seconds window
})
```

| Algorithm | Behavior |
|-----------|----------|
| `leakyBucket` (default) | Queues requests, releases at steady rate |
| `rollingWindow` | Enforces max requests per time window |

Sources: [python/ccxt/base/exchange.py:122-123](), [python/ccxt/base/exchange.py:145-146](), [php/async/Exchange.php:58-59]()

---

## Error Handling

CCXT throws standardized exceptions across all exchanges. Common exception types include:

| Exception | Description |
|-----------|-------------|
| `ExchangeError` | Generic exchange error |
| `NetworkError` | Connection or timeout issues |
| `AuthenticationError` | Invalid API credentials |
| `PermissionDenied` | Insufficient API key permissions |
| `InvalidOrder` | Order parameters invalid |
| `InsufficientFunds` | Not enough balance |
| `OrderNotFound` | Order ID doesn't exist |

For detailed error handling patterns, see [Error Handling](#4.5).
Sources: [python/ccxt/base/exchange.py:11-28](), [php/Exchange.php:220-221](), [js/src/base/Exchange.js:21](), [dist/cjs/src/base/Exchange.js:11]()

---

## Synchronous vs Asynchronous APIs

CCXT supports both synchronous and asynchronous programming models across all languages:

**JavaScript:** All methods return Promises (use `await` or `.then()`).
```javascript
const ticker = await exchange.fetchTicker('BTC/USDT');
```
Sources: [dist/ccxt.browser.js:32-33](), [dist/ccxt.browser.min.js:1]()

**Python:** Two separate imports available.
```python
import ccxt                        # Synchronous API
import ccxt.async_support as ccxt  # Asynchronous API (asyncio)
```
Sources: [python/ccxt/__init__.py:11](), [python/ccxt/pro/__init__.py:11]()

**PHP:** Two separate namespaces.
```php
$sync = new \ccxt\binance();       # Synchronous
$async = new \ccxt\async\binance(); # Asynchronous (ReactPHP)
```
Sources: [php/Exchange.php:31](), [php/async/Exchange.php:4]()

For comprehensive async/await patterns and best practices, see [Asynchronous Programming](#3.3).

---

## Complete Example

```mermaid
sequenceDiagram
    participant App
    participant CCXT as "CCXT Exchange"
    participant API as "Exchange API"
    
    App->>CCXT: new ccxt.binance()
    Note over CCXT: Exchange instantiated
    
    App->>CCXT: loadMarkets()
    CCXT->>API: GET /exchangeInfo
    API-->>CCXT: Markets data
    CCXT-->>App: markets dict
    
    App->>CCXT: fetchTicker('BTC/USDT')
    Note over CCXT: Convert to exchange ID
    CCXT->>API: GET /ticker?symbol=BTCUSDT
    API-->>CCXT: Raw ticker data
    Note over CCXT: Parse to unified structure
    CCXT-->>App: Unified ticker
    
    App->>CCXT: fetchOrderBook('BTC/USDT', 10)
    CCXT->>API: GET /depth?symbol=BTCUSDT&limit=10
    API-->>CCXT: Raw order book
    CCXT-->>App: Unified order book
```

**Complete Workflow: Public API Operations**

### JavaScript Example

```javascript
const ccxt = require('ccxt');

(async () => {
    // Instantiate exchange
    const exchange = new ccxt.binance({
        enableRateLimit: true,
        timeout: 30000
    });
    
    // Load markets
    await exchange.loadMarkets();
    console.log('Available symbols:', exchange.symbols.slice(0, 5));
    
    // Fetch ticker
    const ticker = await exchange.fetchTicker('BTC/USDT');
    console.log('BTC/USDT Price:', ticker.last);
})();
```

### Python Example

```python
import ccxt

# Instantiate exchange
exchange = ccxt.binance({
    'enableRateLimit': True,
    'timeout': 30000
})

# Load markets
exchange.load_markets()
print('Available symbols:', exchange.symbols[:5])

# Fetch ticker
ticker = exchange.fetch_ticker('BTC/USDT')
print('BTC/USDT Price:', ticker['last'])
```

---

## Next Steps

After familiarizing yourself with basic CCXT usage:

1. **For specific examples** of common operations (placing orders, checking balances, etc.), see [Basic Usage Examples](#3.1)

2. **For authentication and API key setup**, see [Authentication](#3.2)

3. **For async/await patterns and concurrent operations**, see [Asynchronous Programming](#3.3)

4. **For comprehensive API method documentation**, see [API Reference](#4)

5. **For WebSocket streaming data**, see [WebSocket API (CCXT Pro)](#7)

---

