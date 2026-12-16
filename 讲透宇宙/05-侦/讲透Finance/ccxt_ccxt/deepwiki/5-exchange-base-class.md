<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 5 Exchange Base Class · fetched 2026-11-12 -->

# Exchange Base Class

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



The `Exchange` class is the base class for all exchange implementations in CCXT. Located at [ts/src/base/Exchange.ts]() in the TypeScript source, it defines the unified API interface and provides core functionality that all exchange-specific classes inherit. Each exchange implementation (e.g., `Binance`, `OKX`, `Bybit`) extends this base class and overrides specific methods to handle exchange-specific API differences.

The base class is **not transpiled** from TypeScript to other languages. Instead, each target language has its own manually-written base implementation:
- **Python**: [python/ccxt/base/exchange.py]()
- **PHP**: [php/Exchange.php]()
- **C#**: [cs/ccxt/base/Exchange.cs]()
- **Go**: [go/v4/exchange.go]()
- **Java**: [java/lib/src/main/java/io/github/ccxt/BaseExchange.java]()

Only the exchange-specific implementations (e.g., `binance.ts`, `okx.ts`) are transpiled from the TypeScript source.

Sources: [README.md:19](), [ts/src/base/Exchange.ts:58-60](), [python/ccxt/base/exchange.py:112-114](), [php/Exchange.php:64-66]()

## Core Architecture

The `Exchange` base class follows a different build pattern than exchange implementations. Base classes are **manually written** in each language and are **not** part of the transpilation pipeline. Exchange-specific classes, however, are transpiled from TypeScript source.

### Build and Transpilation Flow

```mermaid
flowchart TD
    TSExchange["ts/src/binance.ts\nts/src/okx.ts\nts/src/*.ts"] --> |"tsc"| JSExchange["js/src/binance.js\njs/src/okx.js"]
    JSExchange --> |"build/transpile.ts"| PyExchange["python/ccxt/binance.py\npython/ccxt/okx.py"]
    JSExchange --> |"build/transpile.ts"| PhpExchange["php/binance.php\nphp/okx.php"]
    JSExchange --> |"build/transpile.ts"| CsExchange["cs/ccxt/exchanges/binance.cs"]
    JSExchange --> |"build/goTranspiler.ts"| GoExchange["go/v4/binance.go"]
    
    BaseTS["ts/src/base/Exchange.ts\n(not transpiled)"] -.->|"reference"| TSExchange
    BasePy["python/ccxt/base/exchange.py\n(manually written)"] -.->|"extends"| PyExchange
    BasePhp["php/Exchange.php\n(manually written)"] -.->|"extends"| PhpExchange
    BaseCs["cs/ccxt/base/Exchange.cs\n(manually written)"] -.->|"extends"| CsExchange
    BaseGo["go/v4/exchange.go\n(manually written)"] -.->|"extends"| GoExchange
```

Sources: [js/src/base/Exchange.js:3-5](), [python/ccxt/base/exchange.py:1-5](), [php/Exchange.php:1-30]()

### Class Inheritance Structure (Python Example)

```mermaid
classDiagram
    Exchange <|-- binance
    Exchange <|-- bybit
    Exchange <|-- okx
    Exchange <|-- bitget
    
    class Exchange {
        +str id
        +str name
        +str version
        +bool certified
        +bool pro
        +dict has
        +dict markets
        +list symbols
        +dict currencies
        +dict timeframes
        +dict options
        +describe() dict
        +load_markets(reload) dict
        +fetch_markets(params) list
        +fetch(url, method, headers, body)
        +sign(path, api, method, params, headers, body)
        +handle_errors(code, reason, url, method, headers, body, response)
        +nonce() int
    }
    
    class binance {
        +id = "binance"
        +name = "Binance"
        +describe() dict
        +sign(path, api, method, params)
        +handle_errors(code, reason, url, method)
    }
```

Sources: [python/ccxt/base/exchange.py:112-230](), [python/ccxt/pro/__init__.py:60-65]()

## Core Features and Capabilities

### REST API Communication
The core functionality of the Exchange class is handling HTTP communication with exchange APIs. The `fetch()` method is the primary driver for all API requests. For details, see [Response Parsing and Normalization](#5.5).

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Exchange as "Exchange Base Class"
    participant API as "Exchange API"
    
    User->>Exchange: fetchTicker('BTC/USDT')
    Exchange->>Exchange: loadMarkets() if needed
    Exchange->>Exchange: Prepare request URL and params
    Exchange->>Exchange: sign(path, api, method, params, headers, body)
    Exchange->>Exchange: fetch(url, method, headers, body)
    
    Exchange->>API: HTTP Request
    API-->>Exchange: HTTP Response
    
    Exchange->>Exchange: handleErrors(statusCode, statusText, url, method, responseHeaders, responseBody)
    Exchange->>Exchange: parseTicker(response, symbol)
    Exchange-->>User: Standardized ticker object
```

Sources: [python/ccxt/base/exchange.py:535-664](), [php/Exchange.php:154-165]()

### The describe() Method Pattern
Every exchange class implements a `describe()` method that returns a configuration dictionary. This method is called during constructor execution and merged with user-provided configuration. For details, see [The describe() Method](#5.2).

Sources: [ts/src/base/Exchange.ts:61-65](), [python/ccxt/base/exchange.py:435-441]()

### Authentication and Request Signing
The base class provides cryptographic helper methods like `hmac`, `hash`, `jwt`, and `rsa`. However, each exchange implements its own `sign()` method to handle exchange-specific authentication.

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `hmac(message, secret, algorithm, digest)` | HMAC signing | [ts/src/base/Exchange.ts:102]() |
| `hash(message, algorithm, digest)` | Hashing | [ts/src/base/Exchange.ts:97]() |
| `totp(secret)` | 2FA codes | [ts/src/base/functions/totp.ts:8-21]() |
| `encode()`, `decode()` | Encoding | [ts/src/base/Exchange.ts:100](), [ts/src/base/Exchange.ts:115]() |

Sources: [ts/src/base/Exchange.ts:97-115](), [python/ccxt/base/exchange.py:1108-1226]()

### Rate Limiting and Throttling
CCXT implements rate limiting to prevent exceeding exchange API limits. By default, it uses a **leaky bucket** algorithm. For details, see [Rate Limiting and Throttling](#5.3).

| Property | Default | Description |
|----------|---------|-------------|
| `enableRateLimit` | `true` | Enable/disable rate limiting |
| `rateLimit` | `2000` | Milliseconds between requests |
| `rateLimiterAlgorithm` | `'leakyBucket'` | Algorithm used for throttling |

Sources: [python/ccxt/base/exchange.py:122-123](), [python/ccxt/base/exchange.py:145-146]()

## Market ID vs Symbol Conversion
A critical function of the base class is converting between exchange-specific **Market IDs** and CCXT **Unified Symbols**.
- **Market ID**: `BTCUSDT` (Binance), `BTC-USDT` (OKX)
- **Unified Symbol**: `BTC/USDT`

For details, see [Market ID vs Symbol Conversion](#5.4).

Sources: [python/ccxt/base/exchange.py:161-163](), [php/Exchange.php:161-163]()

## Core Properties
The Exchange base class contains numerous configurable properties. For details, see [Exchange Properties](#5.1).

| Property | Type | Description |
|----------|------|-------------|
| `timeout` | `int` | Request timeout in milliseconds |
| `verbose` | `bool` | Enable debug logging |
| `apiKey` | `str` | API key for authentication |
| `secret` | `str` | API secret for signing |
| `proxyUrl` | `str` | Proxy server URL |

Sources: [python/ccxt/base/exchange.py:124](), [python/ccxt/base/exchange.py:139](), [python/ccxt/base/exchange.py:218-219]()

## Common Methods

### Market Data Methods (Public)
- `loadMarkets(reload)`: Loads and caches markets [python/ccxt/base/exchange.py:1350-1450]()
- `fetchTicker(symbol)`: Fetches current ticker [python/ccxt/test/exchange/sync/test_fetch_tickers.py:32-35]()
- `fetchOrderBook(symbol)`: Retrieves order book [ts/src/base/Exchange.ts:42]()

### Trading Methods (Private)
- `createOrder(symbol, type, side, amount, price)`: Places a new order [python/ccxt/base/exchange.py:2200-2300]()
- `fetchBalance()`: Retrieves account balance [php/Exchange.php:167]()
- `cancelOrder(id, symbol)`: Cancels an order [python/ccxt/base/exchange.py:2350-2400]()

## Synchronous vs Asynchronous Implementations
Python and PHP provide both sync and async versions. The async implementation extends the sync base class and overrides I/O methods to be asynchronous.

| Feature | Sync Implementation | Async Implementation |
|---------|---------------------|----------------------|
| **Python** | [python/ccxt/base/exchange.py]() | [python/ccxt/async_support/base/exchange.py]() |
| **PHP** | [php/Exchange.php]() | [php/async/Exchange.php]() |
| **HTTP Client** | `requests` | `aiohttp` / `react-php` |

Sources: [python/ccxt/async_support/base/exchange.py:11-30](), [php/async/Exchange.php:51-60]()

---

