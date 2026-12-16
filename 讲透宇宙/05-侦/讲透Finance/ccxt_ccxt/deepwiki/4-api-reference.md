<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 4 API Reference · fetched 2026-11-12 -->

# API Reference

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



This document provides a comprehensive reference for the CCXT Unified API, which standardizes methods across 100+ cryptocurrency exchanges. The Unified API allows you to interact with different exchanges using identical method calls and data structures, abstracting away exchange-specific implementation details.

For exchange-specific methods not covered by the Unified API, see [Custom Exchange API](#4.3). For detailed information about the data structures returned by API methods, see [Data Structures](#4.4). For error handling patterns, see [Error Handling](#4.5).

## API Architecture Overview

CCXT provides two API layers: the Unified API with standardized methods across exchanges, and the Custom/Implicit API for exchange-specific endpoints.

**CCXT API Layer Architecture**

```mermaid
graph TB
    UserCode["User Application"]
    
    subgraph ExchangeClass["Exchange Class (ts/src/base/Exchange.ts)"]
        UnifiedAPI["Unified API Methods<br/>fetchTicker, createOrder, etc."]
        ImplicitAPI["Implicit API Methods<br/>publicGetTicker, privatePostOrder"]
        DefineRestApi["defineRestApi()<br/>Generates implicit methods"]
        Sign["sign(path, api, method, params)<br/>Request authentication"]
        Fetch["fetch(url, method, headers, body)<br/>HTTP client"]
    end
    
    subgraph ExchangeImpl["Exchange Implementation (ts/src/binance.ts)"]
        Describe["describe() property<br/>API endpoint definitions"]
        ParseOrder["parseOrder(order, market)"]
        ParseTicker["parseTicker(ticker, market)"]
        HandleErrors["handleErrors(code, reason, url, method)"]
    end
    
    ExchangeAPI["Exchange REST API<br/>e.g., https://api.binance.com/api/v3"]
    
    UserCode --> UnifiedAPI
    UserCode --> ImplicitAPI
    UnifiedAPI --> ImplicitAPI
    ImplicitAPI --> Sign
    Sign --> Fetch
    Fetch --> ExchangeAPI
    ExchangeAPI --> Fetch
    Fetch --> HandleErrors
    HandleErrors --> ParseOrder
    HandleErrors --> ParseTicker
    DefineRestApi --> Describe
    Describe --> ImplicitAPI
```

**Key Components:**

- **Exchange Base Class** [ts/src/base/Exchange.ts:58-162]() : Contains all unified methods and core functionality.
- **Implicit API Generation**: Auto-generated methods derived from the `api` definitions in an exchange's `describe()` property [php/Exchange.php:157-157]().
- **sign()** method: Adds authentication headers and signatures to requests [python/ccxt/base/exchange.py:224-224]().
- **fetch()** method: HTTP client wrapper with error handling [php/async/Exchange.php:154-157]().
- **parse*()** methods: Normalize exchange-specific responses to unified structures [ts/src/base/Exchange.ts:33-35]().

**Sources:** [ts/src/base/Exchange.ts:58-162](), [js/src/base/Exchange.js:58-121](), [php/Exchange.php:64-200](), [python/ccxt/base/exchange.py:112-224]()

## Method Naming Conventions

CCXT Unified API methods follow consistent naming conventions. The method prefix indicates its authentication requirement and operation type.

**Method Naming Pattern**

| Prefix | Authentication | Purpose | Examples |
|--------|---------------|---------|----------|
| `load*` | Public | Load and cache data | `loadMarkets()`, `loadMarkets(reload=true)` |
| `fetch*` | Public | Retrieve current data | `fetchTicker(symbol)`, `fetchOrderBook(symbol)`, `fetchOHLCV(symbol)` |
| `fetch*` | Private | Retrieve account data | `fetchBalance()`, `fetchOrders(symbol)`, `fetchMyTrades(symbol)` |
| `create*` | Private | Create new entity | `createOrder(symbol, type, side, amount, price)` |
| `cancel*` | Private | Cancel entity | `cancelOrder(id, symbol)`, `cancelAllOrders(symbol)` |
| `edit*` | Private | Modify entity | `editOrder(id, symbol, type, side, amount, price)` |
| `set*` | Private | Configure setting | `setLeverage(leverage, symbol)`, `setMarginMode(marginMode)` |
| `watch*` | Public/Private | WebSocket streaming (Pro) | `watchTicker(symbol)`, `watchOrders(symbol)` |

**Camelcase vs Underscore Notation:**

CCXT supports both notations in all languages. For instance, in Python, `fetch_ticker` and `fetchTicker` are equivalent [python/ccxt/base/exchange.py:1-110]().

**Sources:** [ts/src/base/Exchange.ts:33-35](), [python/ccxt/base/exchange.py:57-59](), [php/Exchange.php:190-197]()

## Public vs Private API Methods

The CCXT Unified API is divided into two categories based on authentication requirements:

| Category | Authentication | Purpose | Examples |
|----------|---------------|---------|----------|
| **Public API** | Not required | Market data, tickers, order books, trades, OHLCV candles | `fetchMarkets()`, `fetchTicker()`, `fetchOrderBook()` |
| **Private API** | Required (API keys) | Account management, trading, order management, balance queries | `fetchBalance()`, `createOrder()`, `cancelOrder()` |

For detailed documentation of each method category, see:
- [Public API Methods](#4.1) - Complete list of public methods and their parameters
- [Private API Methods](#4.2) - Complete list of private methods and their parameters

## Authentication and Credentials

Private API methods require authentication. Credentials are set as instance properties.

**Credential Properties**

```mermaid
graph TB
    ExchangeInstance["new ccxt.exchange(config)"]
    
    subgraph CredentialProps["Credential Properties (Exchange.ts:218-224)"]
        ApiKey["this.apiKey<br/>String: API key"]
        Secret["this.secret<br/>String: Secret key"]
        Uid["this.uid<br/>String: User ID"]
        Password["this.password<br/>String: Password"]
        PrivateKey["this.privateKey<br/>String: Private key"]
        WalletAddress["this.walletAddress<br/>String: Wallet address"]
    end
    
    ExchangeInstance --> CredentialProps
    CredentialProps --> ApiKey
    CredentialProps --> Secret
    CredentialProps --> Uid
    CredentialProps --> Password
    CredentialProps --> PrivateKey
    CredentialProps --> WalletAddress
```

**Common Credential Patterns:**

| Exchange Type | Required Credentials | Example Exchanges |
|--------------|---------------------|-------------------|
| Standard CEX | `apiKey`, `secret` | Binance, Coinbase, Kraken |
| With UID | `apiKey`, `secret`, `uid` | CEX.IO, Poloniex |
| DEX (Wallet) | `privateKey`, `walletAddress` | Hyperliquid, dYdX |

**Sources:** [python/ccxt/base/exchange.py:218-224](), [js/src/base/Exchange.js:68-81](), [php/Exchange.php:218-224]()

## Request/Response Flow

Unified API methods execute through a standardized pipeline from user code to exchange API.

**API Request Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Unified as "Unified Method<br/>createOrder()"
    participant Implicit as "Implicit Method<br/>privatePostOrder()"
    participant Sign as "sign()"
    participant Throttle as "throttler.throttle()"
    participant Fetch as "fetch()"
    participant ExchAPI as "Exchange API"
    
    User->>Unified: createOrder(symbol, type, side, amount, price)
    Unified->>Implicit: this.privatePostOrder(request)
    Implicit->>Sign: Add auth headers & signature
    Implicit->>Throttle: Check rate limit
    Throttle-->>Implicit: Proceed
    Implicit->>Fetch: HTTP request
    Fetch->>ExchAPI: POST /api/v3/order
    ExchAPI-->>Fetch: JSON response
    Fetch-->>Implicit: {status, headers, body}
    Implicit-->>Unified: Raw exchange response
    Unified-->>User: Return Normalized Order
```

**Pipeline Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `sign()` | [python/ccxt/base/exchange.py:224-224]() | Adds authentication (HMAC, RSA, etc.) |
| `throttler` | [php/async/Exchange.php:59-59]() | Enforces rate limits using token bucket algorithm |
| `fetch()` | [php/async/Exchange.php:154-157]() | HTTP client wrapper |
| `exceptions` | [ts/src/base/errors.ts:16-36]() | Maps exchange error codes to CCXT exceptions |

**Sources:** [ts/src/base/Exchange.ts:33-46](), [php/async/Exchange.php:59-59](), [python/ccxt/base/exchange.py:175-175]()

## Example Usage Across Languages

### JavaScript/TypeScript

```javascript
import ccxt from 'ccxt';
const exchange = new ccxt.binance({
    apiKey: 'YOUR_API_KEY',
    secret: 'YOUR_SECRET'
});
const ticker = await exchange.fetchTicker('BTC/USDT');
```

### Python

```python
import ccxt
exchange = ccxt.binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET'
})
ticker = exchange.fetch_ticker('BTC/USDT')
```

### PHP

```php
<?php
$exchange = new \ccxt\binance([
    'apiKey' => 'YOUR_API_KEY',
    'secret' => 'YOUR_SECRET'
]);
$ticker = $exchange->fetch_ticker('BTC/USDT');
```

**Sources:** [js/ccxt.js:1-10](), [python/ccxt/__init__.py:1-10](), [php/Exchange.php:1-64]()

## Rate Limiting

CCXT enforces rate limits automatically to comply with exchange API restrictions. The `throttler` property manages the timing of requests [php/async/Exchange.php:59-59]().

**Rate Limiter Architecture**

```mermaid
graph TB
    APICall["API Method Call"]
    Throttle["throttler.throttle()"]
    
    subgraph RateLimitConfig["Rate Limit Configuration"]
        EnableRateLimit["this.enableRateLimit<br/>Boolean (default: true)"]
        RateLimit["this.rateLimit<br/>ms between requests"]
        Algorithm["rateLimiterAlgorithm<br/>'leakyBucket' or 'rollingWindow'"]
    end
    
    APICall --> Throttle
    Throttle --> EnableRateLimit
    EnableRateLimit --> Algorithm
```

**Sources:** [python/ccxt/base/exchange.py:122-123](), [python/ccxt/base/exchange.py:144-146](), [php/async/Exchange.php:58-59]()

## For More Information

- **[Public API Methods](#4.1)**: Market data methods like `fetchTicker`.
- **[Private API Methods](#4.2)**: Trading methods like `createOrder`.
- **[Custom Exchange API](#4.3)**: Accessing non-unified endpoints.
- **[Data Structures](#4.4)**: Definitions of `Market`, `Order`, `Trade`, etc.
- **[Error Handling](#4.5)**: Exception types and recovery patterns.

**Sources:** [README.md:7-7](), [wiki/Manual.md:1-20]()

---

