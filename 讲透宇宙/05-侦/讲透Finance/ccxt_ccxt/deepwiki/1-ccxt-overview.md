<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 1 CCXT Overview · fetched 2026-11-12 -->

# CCXT Overview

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



## Purpose and Scope

This document provides a high-level introduction to the CCXT (CryptoCurrency eXchange Trading) library, its purpose as a unified cryptocurrency exchange API library, and the key architectural decisions that enable it to support multiple programming languages from a single source codebase. 

This overview covers the library's fundamental architecture, multi-language transpilation system, and distribution model. For detailed information about specific subsystems, refer to:
- Core architecture principles and transpilation mechanics: [Core Architecture](#1.1)
- Language-specific implementation details: [Multi-Language Support](#1.2)
- Package distribution across registries: [Distribution and Packages](#1.3)
- Supported exchanges and certification status: [Exchange Coverage](#1.4)

---

## What is CCXT

CCXT is an open-source library that provides a unified API for interacting with cryptocurrency exchanges worldwide. The library abstracts the differences between exchange-specific APIs into a consistent interface, enabling developers to write exchange-agnostic trading applications.

**Key Characteristics:**
- **Unified API**: Single consistent interface across all supported exchanges.
- **Multi-language**: Available in JavaScript, TypeScript, Python, PHP, C#, Go, and Java [README.md:5-5]().
- **Single-source**: All language implementations generated from TypeScript source code [README.md:5-7]().
- **Open-source**: MIT licensed and community-driven [README.md:7-7]().
- **Exchange Coverage**: Supports 100+ cryptocurrency exchanges and prediction markets [README.md:14-20]().
  - Includes prediction markets like Polymarket, Kalshi, and Hyperliquid [README.md:15-18]().
  - 23 exchanges are **CCXT Certified** with guaranteed API stability [README.md:40-52]().
  - REST API support available for all exchanges; WebSocket support (CCXT Pro) available for many [README.md:21-21]().

**Sources:** [README.md:1-60](), [js/ccxt.js:1-10](), [python/ccxt/__init__.py:1-10]()

### System to Code Mapping

The following diagram bridges the high-level system components to the specific code entities used in the CCXT library.

```mermaid
graph TB
    subgraph "Natural Language Space"
        API["Unified API"]
        BASE["Base Logic"]
        EXCH["Exchange Implementations"]
    end

    subgraph "Code Entity Space"
        subgraph "ts/src/base/"
            BaseExch["Exchange.ts"]
            Precise["Precise.ts"]
        end
        
        subgraph "ts/src/"
            BinanceTS["binance.ts"]
            BybitTS["bybit.ts"]
            OkxTS["okx.ts"]
        end

        subgraph "Unified Methods"
            FM["fetchMarkets()"]
            FT["fetchTicker()"]
            CO["createOrder()"]
        end
    end

    API --- FM
    API --- FT
    API --- CO
    BASE --- BaseExch
    BASE --- Precise
    EXCH --- BinanceTS
    EXCH --- BybitTS
    EXCH --- OkxTS

    FM -.-> BaseExch
    BinanceTS --"extends"--> BaseExch
```

**Sources:** [ts/src/base/Exchange.ts:58-60](), [ts/src/binance.ts:1-20](), [ts/src/base/Precise.ts:1-10]()

---

## Core Value Proposition: The Unified API

The primary value of CCXT is **API unification**. Each cryptocurrency exchange has its own unique API with different endpoint URLs, authentication schemes, and data structures. CCXT normalizes these differences.

**Unified Method Examples:**

| Unified Method | Purpose | Returns |
|----------------|---------|---------|
| `fetchMarkets()` | Load available trading pairs | Market structures |
| `fetchTicker(symbol)` | Get 24hr price statistics | Ticker structure |
| `fetchOrderBook(symbol)` | Get current order book | OrderBook structure |
| `createOrder(symbol, type, side, amount, price)` | Place an order | Order structure |
| `fetchBalance()` | Get account balances | Balance structure |

**Sources:** [ts/src/base/Exchange.ts:166-166](), [python/ccxt/base/exchange.py:36-36](), [php/Exchange.php:160-200]()

---

## Single-Source Multi-Language Architecture

CCXT implements a **source-generated architecture** where all language implementations are automatically transpiled from a single authoritative TypeScript codebase.

```mermaid
graph TB
    subgraph "Source (ts/src/)"
        TS_SRC["TypeScript Source<br/>'binance.ts'"]
    end
    
    subgraph "Transpiler (build/transpile.ts)"
        TRANS["Regex-based<br/>Transpilation Engine"]
    end
    
    subgraph "Generated Targets"
        JS_GEN["js/src/binance.js"]
        PY_GEN["python/ccxt/binance.py"]
        PHP_GEN["php/binance.php"]
        CS_GEN["cs/ccxt/exchanges/binance.cs"]
        GO_GEN["go/v4/binance.go"]
        JAVA_GEN["java/io/github/ccxt/binance.java"]
    end
    
    TS_SRC --> TRANS
    TRANS --> JS_GEN
    TRANS --> PY_GEN
    TRANS --> PHP_GEN
    TRANS --> CS_GEN
    TRANS --> GO_GEN
    TRANS --> JAVA_GEN
```

**Key Components:**
1. **TypeScript Source** (`ts/src/`): The authoritative source for exchange logic.
2. **Custom Transpiler** (`build/transpile.ts`): Converts TypeScript to Python, PHP, C#, Go, and Java.
3. **Language-Specific Base Classes**: The `BaseExchange` class is manually maintained in each language to handle platform-specific I/O and networking.

**Sources:** [js/src/base/Exchange.js:3-5](), [python/ccxt/base/exchange.py:112-114](), [php/Exchange.php:64-66](), [dist/ccxt.browser.js:1-50]()

---

## Key Architectural Principles

### 1. Source of Truth Model
**TypeScript** is the only manually edited source for exchange logic. This ensures that a fix for a bug in `binance.ts` is automatically propagated to all supported languages simultaneously.

### 2. Base Class Hierarchy
The `BaseExchange` class provides the foundation for all exchanges. It contains common utilities for:
- **Safe Accessors**: `safeString`, `safeInteger`, `safeValue` [ts/src/base/Exchange.ts:78-81]().
- **Cryptography**: `hmac`, `hash`, `totp` [ts/src/base/Exchange.ts:50-50]().
- **Precision**: `decimalToPrecision`, `Precise` class [ts/src/base/Exchange.ts:37-77]().

**Sources:** [ts/src/base/Exchange.ts:58-162](), [python/ccxt/base/exchange.py:112-210](), [php/Exchange.php:64-188]()

---

## Exchange Coverage and Certification

CCXT supports over 100 exchanges, categorized by their integration depth:

- **Certified Exchanges**: Exchanges like Binance, OKX, and Bybit that have undergone rigorous testing and provide referral benefits to CCXT users [README.md:40-52]().
- **Prediction Markets**: Specialized support for venues like Polymarket and Kalshi [README.md:15-16]().
- **CCXT Pro**: WebSocket support for real-time data streaming [README.md:21-21]().

**Sources:** [README.md:28-157](), [python/ccxt/pro/__init__.py:60-100]()

---

## Distribution and Package Registries

CCXT is distributed through native package managers for every supported language:

| Language | Package Manager | Package Name |
|----------|-----------------|--------------|
| JavaScript | npm | `ccxt` |
| Python | PyPI | `ccxt` |
| PHP | Composer | `ccxt/ccxt` |
| C# | NuGet | `ccxt` |
| Go | Go Modules | `github.com/ccxt/ccxt/go/v4` |
| Java | Maven | `io.github.ccxt/ccxt` |

**Sources:** [README.md:3-3](), [dist/ccxt.browser.js:1-10]()

---

## Next Steps

For deeper understanding of CCXT architecture and implementation:
- **Core Architecture**: See [Core Architecture](#1.1) for transpilation mechanics.
- **Multi-Language Details**: See [Multi-Language Support](#1.2) for language-specific implementations.
- **Distribution**: See [Distribution and Packages](#1.3) for packaging details.
- **WebSocket**: See [WebSocket API (CCXT Pro)](#7) for real-time data streaming.

---

