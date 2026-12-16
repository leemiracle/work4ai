# Page: CCXT Overview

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

# Page: Core Architecture

# Core Architecture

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
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)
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

This document explains CCXT's core architectural principle: **single-source, multi-language code generation**. It describes how TypeScript serves as the authoritative source from which all other language implementations are automatically generated through transpilation. This page covers the fundamental design decisions, directory structure, and the distinction between transpiled and non-transpiled code.

Sources: [README.md:5](), [ts/src/base/Exchange.ts:1-10](), [python/ccxt/base/exchange.py:1-7]()

---

## Single-Source Architecture Overview

CCXT implements a **source/generated architecture** where TypeScript is the single source of truth. All exchange implementations, parsing logic, and unified API methods are written once in TypeScript and automatically transpiled to JavaScript, Python, PHP, C#, Go, and Java.

### Design Rationale

This architecture solves the problem of maintaining consistency across multiple programming languages. By using a single source of truth, the library can support 100+ exchanges [README.md:14]() while ensuring that bug fixes and new features are propagated simultaneously to all supported environments.

Title: CCXT Transpilation Flow
```mermaid
graph TB
    subgraph "Single Source"
        TS["TypeScript Source<br/>ts/src/"]
    end
    
    subgraph "Transpilation Layer"
        TSC["tsc<br/>(TypeScript Compiler)"]
        CUSTOM["Custom Transpiler<br/>build/transpile.ts"]
    end
    
    subgraph "Generated Implementations"
        JS["JavaScript<br/>js/"]
        PY["Python<br/>python/ccxt/"]
        PHP["PHP<br/>php/"]
        CS["C#<br/>cs/ccxt/"]
        GO["Go<br/>go/v4/"]
        JAVA["Java<br/>java/"]
    end
    
    TS -->|"tsc compile"| TSC
    TS -->|"custom transpile"| CUSTOM
    
    TSC --> JS
    CUSTOM --> PY
    CUSTOM --> PHP
    CUSTOM --> CS
    CUSTOM --> GO
    CUSTOM --> JAVA
    
    style TS fill:#fff,stroke:#333,stroke-width:3px
```

**Key Principle**: Changes to exchange implementations are made only in TypeScript. Generated files in other languages are **never edited manually**.

Sources: [README.md:5](), [js/src/base/Exchange.js:3-5](), [go/v4/exchange_generated.go:3-4]()

---

## What Gets Transpiled vs. What Doesn't

CCXT distinguishes between **base classes** (manually maintained per language) and **derived exchange classes** (transpiled from TypeScript).

### Transpiled Components

All **derived exchange classes** (e.g., `binance.ts`, `kraken.ts`) are automatically generated. For example, the `Describe()` method in Go is a direct result of transpilation from the TypeScript `describe()` definition [go/v4/exchange_generated.go:6-15]().

| Source | Target |
|--------|--------|
| `ts/src/[exchange].ts` | `js/src/[exchange].js` |
| `ts/src/[exchange].ts` | `python/ccxt/[exchange].py` |
| `ts/src/[exchange].ts` | `php/[exchange].php` |
| `ts/src/[exchange].ts` | `go/v4/[exchange].go` |

Sources: [js/src/base/Exchange.js:3-5](), [go/v4/exchange_generated.go:1-10](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:9-10]()

### Non-Transpiled Components

**Base classes** contain language-specific logic for I/O, cryptography, and concurrency. These are maintained separately:

| Language | Base Class Entity | Location |
|----------|-------------------|----------|
| TypeScript | `class BaseExchange` | [ts/src/base/Exchange.ts:58]() |
| JavaScript | `class BaseExchange` | [js/src/base/Exchange.js:58]() |
| Python | `class BaseExchange(object)` | [python/ccxt/base/exchange.py:112]() |
| PHP | `class BaseExchange` | [php/Exchange.php:64]() |
| Go | `type BaseExchange struct` | [go/v4/exchange.go:1-50]() |

Title: Code Entity Association
```mermaid
graph LR
    subgraph "TypeScript (Source)"
        TS_BASE["ts/src/base/Exchange.ts<br/>(BaseExchange class)"]
        TS_DERIVED["ts/src/binance.ts<br/>(Binance class)"]
    end
    
    subgraph "Python (Generated)"
        PY_BASE["python/ccxt/base/exchange.py<br/>(BaseExchange class)"]
        PY_DERIVED["python/ccxt/binance.py<br/>(Binance class)"]
    end

    subgraph "PHP (Generated)"
        PHP_BASE["php/Exchange.php<br/>(BaseExchange class)"]
        PHP_DERIVED["php/binance.php<br/>(Binance class)"]
    end
    
    TS_BASE -.->|"Manual Porting"| PY_BASE
    TS_BASE -.->|"Manual Porting"| PHP_BASE
    
    TS_DERIVED -->|"Transpiler"| PY_DERIVED
    TS_DERIVED -->|"Transpiler"| PHP_DERIVED
```

Sources: [ts/src/base/Exchange.ts:58](), [js/src/base/Exchange.js:58](), [python/ccxt/base/exchange.py:112](), [php/Exchange.php:64](), [php/async/Exchange.php:51]()

---

## Directory Structure

The repository is organized to separate source code from generated artifacts:

### Core Directories

Title: Repository Organization
```mermaid
graph TB
    ROOT["/"]
    
    subgraph "Source (Edit These)"
        TS["ts/src/"]
        TS_BASE["ts/src/base/"]
    end
    
    subgraph "Generated (Do Not Edit)"
        JS["js/src/"]
        PY["python/ccxt/"]
        PHP["php/"]
        GO["go/v4/"]
        DIST["dist/"]
    end
    
    ROOT --> TS
    ROOT --> JS
    ROOT --> PY
    ROOT --> PHP
    ROOT --> GO
    ROOT --> DIST
```

### Directory Responsibilities

| Directory | Purpose | Edited Manually? |
|-----------|---------|------------------|
| `ts/src/` | TypeScript source code for all exchanges | ✅ Yes |
| `ts/src/base/` | TypeScript base classes and utilities | ✅ Yes |
| `js/src/` | JavaScript source (partially generated) | ❌ No |
| `python/ccxt/` | Python package including generated exchanges | ❌ No (except base) |
| `php/` | PHP package including generated exchanges | ❌ No (except base) |
| `go/v4/` | Go package including generated exchanges | ❌ No (except base) |
| `dist/` | Browserified bundles (e.g., `ccxt.browser.js`) | ❌ No |

Sources: [dist/ccxt.browser.js:1-5](), [js/src/base/Exchange.js:1-10](), [python/ccxt/base/exchange.py:1-10](), [php/Exchange.php:1-30]()

---

## Transpilation Pipeline Architecture

The transpilation process converts TypeScript's high-level syntax into equivalent constructs in other languages.

### Language-Specific Adaptation

The base classes handle the heavy lifting of adapting to language idioms. For example, the `fetch` method is implemented differently to handle asynchronous I/O:
- **JavaScript**: Uses `async/await` and internal fetch dispatchers [js/src/base/Exchange.js:108]().
- **Python**: Supports both synchronous and asynchronous (via `aiohttp`) versions [python/ccxt/base/exchange.py:125-132]().
- **PHP**: Uses `React\Http\Browser` for the async implementation [php/async/Exchange.php:80]().

### Data Normalization

A core architectural goal is the normalization of exchange responses into unified structures. The base class provides constants for rounding and precision that are consistent across all languages:
- `TRUNCATE = 0`
- `ROUND = 1`
- `DECIMAL_PLACES = 2`
- `TICK_SIZE = 4`

Sources: [php/Exchange.php:50-58](), [ts/src/base/Exchange.ts:154-159](), [python/ccxt/base/exchange.py:33]()

---

## Browser Distribution

CCXT provides a pre-bundled version for browser environments. The file `dist/ccxt.browser.js` is a Webpack-generated bundle [dist/ccxt.browser.js:2]() that includes a minimal `EventEmitter` [dist/ccxt.browser.js:215]() and base64 utilities [dist/ccxt.browser.js:69]().

Title: Browser Bundle Architecture
```mermaid
graph LR
    subgraph "Webpack Bundle (ccxt.browser.js)"
        CORE["CCXT Core Logic"]
        MOD8045["Module 8045: asPromise"]
        MOD8839["Module 8839: base64"]
        MOD4358["Module 4358: EventEmitter"]
    end
    
    CORE --> MOD8045
    CORE --> MOD8839
    CORE --> MOD4358
```

Sources: [dist/ccxt.browser.js:1-2](), [dist/ccxt.browser.js:25](), [dist/ccxt.browser.js:69](), [dist/ccxt.browser.js:215]()

---

## Versioning

CCXT uses a single-source versioning system. The version string (e.g., `4.5.76`) is propagated across all base files:
- **JS**: `static { this.ccxtVersion = '4.5.76'; }` [js/src/base/Exchange.js:60]()
- **Python**: `__version__ = '4.5.76'` [python/ccxt/base/exchange.py:7]()
- **PHP**: `const VERSION = '4.5.76';` [php/Exchange.php:66]()

Sources: [js/src/base/Exchange.js:60](), [python/ccxt/base/exchange.py:7](), [php/Exchange.php:66](), [php/async/Exchange.php:49]()

---

## Key Components

| Component | Description |
|-----------|-------------|
| `BaseExchange` | The foundational class providing unified methods like `fetchTicker` and utilities for signing requests. |
| `Precise` | A class for high-precision arithmetic to avoid floating-point errors in financial calculations [ts/src/base/Precise.ts]() [python/ccxt/base/precise.py:35](). |
| `Throttler` | Implements rate-limiting algorithms such as `leakyBucket` [python/ccxt/base/exchange.py:146](). |
| `WsClient` | The base for WebSocket connections in CCXT Pro [ts/src/base/ws/WsClient.ts]() [js/src/base/ws/WsClient.js:24](). |

Sources: [ts/src/base/Exchange.ts:37](), [python/ccxt/base/exchange.py:35](), [python/ccxt/base/exchange.py:146](), [js/src/base/Exchange.js:24]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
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
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)
- [wiki/Install.md](wiki/Install.md)

</details>



This document explains CCXT's multi-language architecture and transpilation system that enables the library to support TypeScript, JavaScript, Python, PHP, C#, Go, and Java from a single source codebase.

For information about the build pipeline that executes transpilation, see [Build System](#9). For language-specific implementation details and base class structures, see [Language-Specific Implementation Details](#8).

---

## Overview

CCXT employs a "write once, transpile everywhere" architecture where **TypeScript serves as the single source of truth** for all exchange implementations. A custom transpilation system automatically generates syntactically-correct Python, PHP, C#, Go, and Java code from the TypeScript source, ensuring API consistency across all supported languages.

**Key Architectural Decision**: Base classes are **NOT** transpiled. Each target language maintains manually-written base classes that provide language-specific infrastructure (HTTP clients, cryptography, etc.), while only the exchange-specific implementation classes are transpiled from TypeScript.

Sources: [package.json:2-4](), [python/README.md:5](), [python/README.md:25]()

---

## Single Source Architecture

The diagram below illustrates how TypeScript source code flows into the various target language distributions.

### Code Generation Data Flow
```mermaid
graph TB
    subgraph "Source Layer (TypeScript)"
        TS_SRC["ts/src/*.ts<br/>(Exchange Implementations)"]
        TS_BASE["ts/src/base/Exchange.ts<br/>(Base TypeScript Classes)"]
    end
    
    subgraph "Manual Base Classes (NOT Transpiled)"
        PY_BASE["python/ccxt/base/exchange.py"]
        PHP_BASE["php/Exchange.php"]
        CS_BASE["cs/ccxt/base/Exchange.cs"]
        GO_BASE["go/v4/exchange.go"]
        JAVA_BASE["java/lib/src/main/java/io/github/ccxt/BaseExchange.java"]
    end
    
    subgraph "Transpiled Output (Generated)"
        JS_OUT["js/ccxt.js"]
        PY_OUT["python/ccxt/*.py"]
        PHP_OUT["php/*.php"]
        CS_OUT["cs/ccxt/exchanges/*.cs"]
        GO_OUT["go/v4/*.go"]
        JAVA_OUT["java/lib/src/main/java/io/github/ccxt/*.java"]
    end
    
    TS_SRC -->|"tsc"| JS_OUT
    TS_SRC -->|"build/transpile.ts"| PY_OUT
    TS_SRC -->|"build/transpile.ts"| PHP_OUT
    TS_SRC -->|"build/csharpTranspiler.ts"| CS_OUT
    TS_SRC -->|"build/goTranspiler.ts"| GO_OUT
    TS_SRC -->|"build/javaTranspiler.ts"| JAVA_OUT
    
    PY_BASE -.->|"Inherited by"| PY_OUT
    PHP_BASE -.->|"Inherited by"| PHP_OUT
    CS_BASE -.->|"Inherited by"| CS_OUT
    GO_BASE -.->|"Inherited by"| GO_OUT
    JAVA_BASE -.->|"Inherited by"| JAVA_OUT
    
    TS_BASE -->|"tsc"| JS_OUT
```

**TypeScript Source Files** (`ts/src/`):
- **Exchange implementations**: `binance.ts`, `coinbase.ts`, etc. (100+ files).
- **WebSocket implementations**: `ts/src/pro/` directory.
- **Base classes**: `Exchange.ts` and `Precise.ts` provide the unified interface [ts/src/base/Exchange.ts:16-37]().

Sources: [package.json:38-47](), [ts/src/base/Exchange.ts:16-56](), [php/Exchange.php:64](), [python/ccxt/base/exchange.py:112]()

---

## File Organization by Transpilation Status

| Language | Transpiled Files | Manual Files (NOT Transpiled) |
|----------|------------------|-------------------------------|
| **JavaScript** | Compiled from TS via `tsc` | N/A |
| **Python** | `python/ccxt/*.py` | `python/ccxt/base/exchange.py` [python/ccxt/base/exchange.py:112]() |
| **PHP** | `php/*.php` | `php/Exchange.php` [php/Exchange.php:64]() |
| **C#** | `cs/ccxt/exchanges/*.cs` | `cs/ccxt/base/Exchange.cs` |
| **Go** | `go/v4/*.go` | `go/v4/exchange.go` |
| **Java** | `java/lib/.../*.java` | `java/lib/.../BaseExchange.java` |

**Python Special Case**: The system generates an asynchronous version first, which is then converted into a synchronous version.
1. `ts/src/*.ts` → `python/ccxt/async_support/*.py` [python/ccxt/pro/__init__.py:11]()
2. `python/ccxt/async_support/*.py` → `python/ccxt/*.py` [python/ccxt/__init__.py:11]()

Sources: [python/ccxt/__init__.py:11](), [python/ccxt/async_support/__init__.py:1](), [php/async/Exchange.php:51]()

---

## Transpilation Pipeline

The transpilation process is orchestrated via `npm` scripts defined in `package.json`.

### Transpiler Command Mapping
| Language | Command | Script Source |
|----------|---------|---------------|
| **C#** | `npm run transpileCS` | `tsx build/csharpTranspiler.ts --rest-and-ws` [package.json:40]() |
| **Java** | `npm run transpileJava` | `tsx build/javaTranspiler.ts --rest-and-ws` [package.json:43]() |
| **Go** | `npm run transpileGO` | `tsx build/goTranspiler.ts --rest-and-ws` [package.json:56]() |
| **Python** | `npm run transpile` | `tsx build/transpile.ts` [package.json:88]() |
| **PHP** | `npm run transpile` | `tsx build/transpile.ts` [package.json:88]() |

### Transpilation Logic Flow
```mermaid
graph LR
    subgraph "Input"
        TS["TypeScript Code<br/>(ts/src/exchange.ts)"]
    end
    
    subgraph "Processors"
        REG_TRANS["Regex Transpiler<br/>(build/transpile.ts)"]
        CS_TRANS["C# Transpiler<br/>(build/csharpTranspiler.ts)"]
        GO_TRANS["Go Transpiler<br/>(build/goTranspiler.ts)"]
        JAVA_TRANS["Java Transpiler<br/>(build/javaTranspiler.ts)"]
    end
    
    subgraph "Artifacts"
        PY_ARTIFACT["python/ccxt/exchange.py"]
        PHP_ARTIFACT["php/exchange.php"]
        CS_ARTIFACT["cs/ccxt/exchanges/exchange.cs"]
        GO_ARTIFACT["go/v4/exchange.go"]
        JAVA_ARTIFACT["java/lib/.../exchange.java"]
    end
    
    TS --> REG_TRANS
    TS --> CS_TRANS
    TS --> GO_TRANS
    TS --> JAVA_TRANS
    
    REG_TRANS --> PY_ARTIFACT
    REG_TRANS --> PHP_ARTIFACT
    CS_TRANS --> CS_ARTIFACT
    GO_TRANS --> GO_ARTIFACT
    JAVA_TRANS --> JAVA_ARTIFACT
```

Sources: [package.json:38-58](), [package.json:88-97]()

---

## Transpiler Constraints & Formatting Rules

Because the transpilers are largely **regex-based** (not full AST-based parsers), they rely on strict formatting conventions in the TypeScript source.

### Mandatory Rules Table

| Rule | Requirement | Reason |
|------|-------------|--------|
| **Indentation** | Exactly 4 spaces | Preserved across Python/PHP/C# |
| **Semicolons** | Mandatory after every statement | Required for PHP, C#, Java, and Go |
| **Bracket Spacing** | Space before `(` and `{` | `this.method (...)` [ts/src/base/Exchange.ts:68-79]() |
| **Key Access** | `obj['key']` only | Dot notation `obj.key` is not portable to PHP/Python dictionaries |
| **Variable Declarations** | `const` or `let` only | `var` is deprecated and harder to transpile |
| **Safe Methods** | Use `this.safeString`, `this.safeValue` | Prevents "Key not found" errors in Python/PHP [ts/src/base/Exchange.ts:78-83]() |

Sources: [ts/src/base/Exchange.ts:57-162](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:9-10]()

---

## Symbol vs Market ID Handling

A critical transpilation constraint involves the distinction between exchange-internal IDs and unified CCXT symbols. Transpiled code must always convert symbols to IDs before making requests.

### Unified Mapping Flow
```mermaid
graph LR
    SYMBOL["Unified Symbol<br/>'BTC/USDT'"]
    
    subgraph "BaseExchange Logic"
        M_LOOKUP["this.market(symbol)"]
        ID_LOOKUP["this.marketId(symbol)"]
    end
    
    SYMBOL --> M_LOOKUP
    SYMBOL --> ID_LOOKUP
    
    M_LOOKUP -->|"returns"| MARKET_OBJ["Market Object<br/>{ 'id': 'btc_usdt', ... }"]
    ID_LOOKUP -->|"returns"| EXCHANGE_ID["'btc_usdt'"]
    
    EXCHANGE_ID -->|"Used in"| REQ["API Request"]
```

### Correct Implementation Pattern
```typescript
// Correct pattern for transpilation
async fetchTicker (symbol: string, params = {}) {
    await this.loadMarkets ();
    const market = this.market (symbol);
    const request = {
        'symbol': market['id'], // CORRECT: Use exchange-specific ID
    };
    const response = await this.publicGetTicker (this.extend (request, params));
    return this.parseTicker (response, market);
}
```

Sources: [ts/src/base/Exchange.ts:127-133](), [python/ccxt/base/exchange.py:140-142]()

---

## Language-Specific Base Class Architecture

Each target language has a manually maintained `BaseExchange` class that implements the underlying networking and utility logic.

### Base Class Features
- **HTTP Transport**: Python uses `requests`/`aiohttp` [python/ccxt/base/exchange.py:96-98](), PHP uses `curl` [php/Exchange.php:77](), JavaScript uses `fetch`/`undici`.
- **Async Handling**: JavaScript uses `Promises`, Python uses `asyncio` [python/ccxt/async_support/base/exchange.py:9](), PHP uses `ReactPHP` [php/async/Exchange.php:41-43](), Java uses `CompletableFuture`.
- **Precise Math**: All languages implement a `Precise` class for fixed-point decimal arithmetic to avoid floating-point errors [ts/src/base/Precise.ts:37](), [python/ccxt/base/precise.py:35]().

### Metadata and Capabilities
The `describe()` method (or equivalent property) in the base class defines the capabilities of the exchange, which are then populated by the transpiled implementations [go/v4/exchange_generated.go:6-19]().

Sources: [python/ccxt/base/exchange.py:112-212](), [php/Exchange.php:64-220](), [go/v4/exchange_generated.go:6-19](), [python/ccxt/async_support/base/exchange.py:60-140]()

---

## Commit Guidelines

When contributing to CCXT, the following rules regarding transpiled code apply:

1. **Do NOT commit generated files**: Never manually edit or commit files in `js/`, `python/ccxt/`, `php/`, `cs/ccxt/exchanges/`, `go/v4/`, or `java/` that are marked as generated [go/v4/exchange_generated.go:3-4](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:9-10]().
2. **Edit the TypeScript source**: All changes to exchange logic must happen in `ts/src/`.
3. **Run Transpilation**: Use `npm run build` to verify that your TypeScript changes transpile correctly across all target languages [package.json:88]().

Sources: [go/v4/exchange_generated.go:3-4](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:9-10](), [package.json:88]()

---

# Page: Distribution and Packages

# Distribution and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This document describes how the CCXT library is packaged and distributed across multiple package registries and ecosystems. It covers the structure of distributed artifacts, the registry targets for each language, and the contents of each package format.

For information about the multi-language transpilation process that creates these packages, see [Multi-Language Support](1.2). For the automated release workflow, see [CI/CD and Release Process](11). For installation instructions, see [Installation Guide](2).

---

## Distribution Pipeline Architecture

The CCXT build system transforms TypeScript source code into multiple language-specific distributions.

```mermaid
graph TB
    subgraph "Source"
        TS["TypeScript Source<br/>ts/src/"]
    end
    
    subgraph "Build Process"
        TSC["tsc Compiler"]
        TRANS["Transpilers<br/>build/*Transpiler.ts"]
        BUNDLE["Rspack Bundler"]
    end
    
    subgraph "Build Artifacts"
        JS["JavaScript Files<br/>js/"]
        PY["Python Files<br/>python/"]
        PHP_FILES["PHP Files<br/>php/"]
        CS["C# Files<br/>cs/"]
        GO["Go Files<br/>go/"]
        JAVA["Java Files<br/>java/"]
        BROWSER["Browser Bundle<br/>dist/ccxt.browser.min.js"]
    end
    
    subgraph "Package Registries"
        NPM["npm Registry<br/>npmjs.com"]
        PYPI["PyPI<br/>pypi.org"]
        COMPOSER["Packagist<br/>packagist.org"]
        NUGET["NuGet Gallery<br/>nuget.org"]
        GOPROXY["Go Proxy<br/>proxy.golang.org"]
        MAVEN["Maven Central"]
    end
    
    TS --> TSC
    TS --> TRANS
    
    TSC --> JS
    TRANS --> PY
    TRANS --> PHP_FILES
    TRANS --> CS
    TRANS --> GO
    TRANS --> JAVA
    JS --> BUNDLE
    BUNDLE --> BROWSER
    
    JS --> NPM
    BROWSER --> NPM
    PY --> PYPI
    PHP_FILES --> COMPOSER
    CS --> NUGET
    GO --> GOPROXY
    JAVA --> MAVEN
```

**Sources:** [package.json:38-57](), [package.json:88-97](), [README.md:3-5]()

---

## Package Registry Overview

CCXT is distributed through primary package registries, each serving a specific language ecosystem:

| Language | Registry | Package Name | Entry Point | Install Command |
|----------|----------|--------------|-------------|-----------------|
| JavaScript | npm | `ccxt` | `js/ccxt.js` | `npm install ccxt` |
| Python | PyPI | `ccxt` | `python/__init__.py` | `pip install ccxt` |
| PHP | Packagist | `ccxt/ccxt` | `ccxt.php` | `composer require ccxt/ccxt` |
| C# | NuGet | `ccxt` | `cs/ccxt/ccxt.csproj` | `dotnet add package ccxt` |
| Go | Go Modules | `github.com/ccxt/ccxt/v4` | `go/v4/ccxt.go` | `go get github.com/ccxt/ccxt/v4` |
| Java | Maven | `io.github.ccxt:ccxt` | `java/` | (Maven/Gradle) |

**Sources:** [README.md:3-5](), [package.json:2-5]()

---

## JavaScript Distribution (npm)

### Package Contents

The npm package includes both modern ES modules and CommonJS distributions, along with TypeScript definitions.

```mermaid
graph TB
    subgraph "npm Package Root"
        PKG["package.json"]
        DTS["index.d.cts"]
        LIC["LICENSE.txt"]
        README["README.md"]
    end
    
    subgraph "ESM Distribution"
        JS_DIR["js/ directory"]
        CCXT_JS["js/ccxt.js<br/>(ESM entry)"]
        EXCHANGES["js/src/[exchange].js"]
    end
    
    subgraph "CommonJS Distribution"
        DIST_CJS["dist/ccxt.cjs<br/>(CJS entry)"]
        CJS_DIR["dist/cjs/src/"]
    end
    
    subgraph "Browser Bundle"
        DIST_DIR["dist/ directory"]
        BROWSER_MIN["dist/ccxt.browser.min.js"]
    end
    
    PKG --> JS_DIR
    PKG --> DIST_CJS
    PKG --> DIST_DIR
    
    style PKG fill:#f9f9f9
    style CCXT_JS fill:#f9f9f9
    style BROWSER_MIN fill:#f9f9f9
```

### Entry Points

The package defines exports for different environments in `package.json`:
- **ESM**: `js/ccxt.js` with types `js/ccxt.d.ts` [package.json:8-13]()
- **CommonJS**: `dist/ccxt.cjs` with types `index.d.cts` [package.json:14-17]()
- **Browser**: `dist/ccxt.browser.min.js` (via `unpkg` field) [package.json:5]()

### Distribution Artifacts
- `js/src/base/Exchange.js`: The base class implementation for JavaScript [js/src/base/Exchange.js:58]().
- `dist/ccxt.browser.js`: The full browser bundle [dist/ccxt.browser.js:1]().
- `dist/ccxt.browser.min.js`: The production-ready minified bundle [dist/ccxt.browser.min.js:1]().

**Sources:** [package.json:1-19](), [js/ccxt.js:34-39](), [js/ccxt.d.ts:1-7]()

---

## Python Distribution (PyPI)

### Package Structure

Python provides both synchronous and asynchronous support. The async version is located in the `async_support` subpackage.

**Entry Points**:
- **Synchronous**: `import ccxt` [README.md:5]()
- **Asynchronous**: `import ccxt.async_support as ccxt` [README.md:25]()

### Optional Dependencies

CCXT utilizes optional dependencies to enhance performance in Python:
- `coincurve`: For fast ECDSA signing (e.g., for Hyperliquid/Binance) [README.md:27-30]().
- `orjson`: For high-performance JSON parsing.

**Sources:** [README.md:25](), [package.json:59]()

---

## C# Distribution (NuGet)

### Package Contents

The C# distribution is compiled into a library targeting `.NET Standard 2.0` and `2.1`.

**Project Configuration**:
- **File**: `cs/ccxt/ccxt.csproj` [cs/ccxt/ccxt.csproj:1]()
- **Build Command**: `npm run buildCS` [package.json:48]()
- **Release Build**: `npm run buildCSRelease` [package.json:65]()

The C# base class `Exchange` handles core logic such as rate limiting and request signing [js/src/base/Exchange.js:58]().

**Sources:** [package.json:48-49](), [package.json:64-65]()

---

## Go Distribution (Go Modules)

### Package Structure

The Go distribution follows standard Go module conventions and is located in the `go/v4` directory of the repository.

**Module Path**: `github.com/ccxt/ccxt/go/v4` [README.md:3]()

**Build Scripts**:
- `npm run buildGO`: Builds the REST, Pro, and Prediction modules [package.json:52]().
- `npm run transpileGO`: Transpiles the library from TypeScript to Go [package.json:56]().

**Sources:** [package.json:52-58](), [package.json:85]()

---

## Java Distribution (Maven)

### Package Structure

The Java distribution is built using Gradle and published to Maven Central.

**Build Commands**:
- `npm run buildJava`: Transpiles and runs `./gradlew build` [package.json:67]().
- `npm run publishJava`: Publishes to Maven Central [package.json:51]().

**Sources:** [package.json:43-46](), [package.json:50-51](), [package.json:67]()

---

## Browser Distribution

CCXT is distributed as a single bundled file for browser environments, created using a bundler (Rspack/Webpack).

### Minified Bundle
- **File**: `dist/ccxt.browser.min.js` [dist/ccxt.browser.min.js:1]()
- **Purpose**: Production use in web applications.
- **Content**: Includes all exchange implementations and base dependencies (e.g., `aspromise`, `base64`, `eventemitter`, `fflate`) [dist/ccxt.browser.min.js:1]().

### Source Maps
- **File**: `dist/ccxt.browser.min.js.map` [dist/ccxt.browser.min.js.map:1]()
- **Purpose**: Debugging minified code in browser developer tools.

**Sources:** [dist/ccxt.browser.min.js:1](), [dist/ccxt.browser.min.js.map:1](), [package.json:5]()

---

## Versioning and Releases

### Single Source of Truth
The version number is centrally managed in `package.json` [package.json:3]() and propagated to all language distributions via the `vss` (Version Sync System) script [package.json:97]().

### Build Pipeline
The `npm run build` command triggers the full distribution sequence:
1. `pre-transpile`: Version syncing, TypeScript compilation, and bundling [package.json:97]().
2. `transpile`: Conversion of TS to Python, PHP, C#, Go, and Java [package.json:88]().
3. `post-transpile`: Syntax checking for generated files [package.json:99]().

**Sources:** [package.json:88-99](), [js/src/base/Exchange.js:60]()

---

# Page: Exchange Coverage

# Exchange Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document explains the CCXT Certification program, which identifies exchanges that meet enhanced quality, testing, and implementation standards within the CCXT library. For information about installing CCXT packages across different languages, see [Distribution and Packages](#1.3). For details on how exchanges implement the base API structure, see [Core Architecture](#1.1).

## Overview

CCXT Certification is a quality designation applied to exchanges that have undergone rigorous testing and maintain high implementation standards. Out of 100+ supported cryptocurrency exchanges, a subset has achieved CCXT Certified status. These exchanges receive priority support, more frequent updates, and undergo comprehensive testing across all unified API methods.

Certification status is declared in each exchange's `describe()` method configuration and is visible in the library's documentation through green certification badges.

Sources: [README.md:37-52](), [wiki/Manual.md:75-177]()

## The CCXT Certification Program

### Certification Criteria

An exchange achieves CCXT Certified status by meeting the following requirements:

1.  **Comprehensive API Coverage** - Full implementation of the Unified CCXT API methods across public and private endpoints.
2.  **Rigorous Testing** - Passing all live integration tests across multiple programming languages (JavaScript, Python, PHP, C#, Go, Java).
3.  **Active Maintenance** - Regular updates to accommodate exchange API changes within 24-48 hours.
4.  **Complete Documentation** - All methods documented with parameter specifications and examples.
5.  **Error Handling** - Proper mapping of exchange-specific errors to CCXT's standardized exception hierarchy in `js/src/base/errors.js` [js/src/base/errors.js:1-50]().
6.  **WebSocket Support** - CCXT Pro implementation available for real-time data streaming via `watch*` methods.
7.  **Multi-Market Support** - Implementation covers spot, margin, swap, futures, and options markets where applicable.

### How Certification is Declared

Each exchange declares its certification status in its `describe()` configuration object. This method is the source of truth for exchange capabilities.

```typescript
// Example from js/src/binance.js
describe() {
    return this.deepExtend(super.describe(), {
        'id': 'binance',
        'name': 'Binance',
        'certified': true,  // Certification flag [js/src/base/Exchange.js:63]()
        'pro': true,        // CCXT Pro support [js/src/base/Exchange.js:64]()
        // ... other configuration
    });
}
```
Sources: [js/src/base/Exchange.js:58-65](), [js/src/base/Exchange.d.ts:18-19](), [wiki/Manual.md:75-177]()

## Certified Exchanges

The following exchanges have achieved CCXT Certified status (partial list based on current metadata):

| Exchange ID | Exchange Name | Markets | API Version | Certification |
|-------------|---------------|---------|-------------|---------------|
| `binance` | Binance | Spot, Margin, Options | * | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `binanceusdm` | Binance USDⓈ-M | Futures (USDT) | * | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `binancecoinm` | Binance COIN-M | Futures (Coin) | * | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `bybit` | Bybit | Spot, Futures, Options | 5 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `okx` | OKX | Spot, Margin, Swap, Futures, Options | 5 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `gate` | Gate | Spot, Margin, Swap, Futures, Options | 4 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `kucoin` | KuCoin | Spot, Margin | 2 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `bitget` | Bitget | Spot, Margin, Swap, Futures | 2 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |
| `hyperliquid` | Hyperliquid | DEX Perpetuals | 1 | [![CCXT Certified](https://img.shields.io/badge/CCXT-Certified-green.svg)]() |

Sources: [README.md:42-52](), [wiki/Exchange-Markets.md:77-100]()

## Exchange Support Hierarchy

```mermaid
graph TB
    subgraph "CCXT_Exchange_Ecosystem"
        [Total_Exchanges] -- "100+" --> [Certified_Tier]
        [Total_Exchanges] -- "Standard" --> [Standard_Tier]
        
        [Certified_Tier] --> [Full_Unified_API]
        [Certified_Tier] --> [CCXT_Pro_WS]
        
        [Full_Unified_API] --> [Spot_Margin_Swap_Futures]
        
        [Standard_Tier] --> [Partial_Unified_API]
        [Standard_Tier] --> [Optional_WS]
        
        [Certified_Tier] -- "Testing" --> [Multi_Language_Live_Tests]
        [Standard_Tier] -- "Testing" --> [Static_Basic_Tests]
    end
    
    [Multi_Language_Live_Tests] --> [JS_TS]
    [Multi_Language_Live_Tests] --> [Python]
    [Multi_Language_Live_Tests] --> [PHP]
    [Multi_Language_Live_Tests] --> [CSharp]
    [Multi_Language_Live_Tests] --> [Go]
    [Multi_Language_Live_Tests] --> [Java]

    style [Certified_Tier] stroke-width:4px
```

**Diagram: CCXT Exchange Support Hierarchy**

This diagram illustrates the distinction between certified and standard exchanges within the CCXT ecosystem, including their testing coverage and feature support.

Sources: [README.md:1-26](), [wiki/Manual.md:75-177]()

## Certification vs Standard Support

### Feature Comparison

| Aspect | CCXT Certified | Standard Support |
|--------|----------------|------------------|
| **Unified API Coverage** | ~100% of applicable methods | 60-90% of methods |
| **Testing Frequency** | Daily live integration tests | Weekly or on-demand |
| **Multi-Language Testing** | All 6 languages | Primary languages only |
| **Error Mapping** | Complete exception hierarchy | Basic errors mapped |
| **WebSocket Support** | CCXT Pro available (certified) | Optional/Partial |
| **Response Time** | 24-48 hours for critical fixes | Best effort |

### Implementation Details: The `has` Property

The `has` property in `BaseExchange` tracks which methods are implemented by an exchange. Certified exchanges aim for `true` across all standard unified methods.

```typescript
// From js/src/base/Exchange.d.ts:134
has: Dictionary<boolean | 'emulated' | undefined>;
```

Common methods implemented by certified exchanges include:
- `fetchBalance`, `createOrder`, `cancelOrder` [wiki/Manual.md:17-26]()
- `fetchPositions`, `setLeverage`, `setMarginMode` [wiki/baseSpec.md:155-165]()
- `addMargin`, `reduceMargin` [wiki/baseSpec.md:4-34]()

Sources: [js/src/base/Exchange.js:125-145](), [wiki/baseSpec.md:1-200]()

## Testing Infrastructure for Certified Exchanges

```mermaid
graph TD
    [Commit_PR] --> [Static_Validation]
    [Static_Validation] --> [Request_Response_Fixtures]
    [Request_Response_Fixtures] --> [Transpilation_Check]
    
    [Transpilation_Check] --> [Live_Integration_Tests]
    
    subgraph "Live_Integration_Tests"
        [test_js]
        [test_python]
        [test_php]
        [test_csharp]
        [test_go]
        [test_java]
    end
    
    [Live_Integration_Tests] --> [Unified_Method_Verification]
    [Unified_Method_Verification] --> [Success_Deployment]

    style [Live_Integration_Tests] stroke-dasharray: 5 5
```

**Diagram: Certified Exchange Testing Pipeline**

All certified exchanges undergo comprehensive testing through this multi-layered pipeline before deployment to NPM, PyPI, and other registries.

Sources: [CHANGELOG.md:17-20](), [js/src/test/tests.js:1-50]()

## Geographic Distribution of Certified Exchanges

CCXT tracks the jurisdiction of supported exchanges to help users navigate regulatory requirements. This metadata is stored in the `countries` property.

```typescript
// From js/src/base/Exchange.d.ts:20
countries: Strings;
```

Common jurisdictions for certified exchanges include Seychelles, British Virgin Islands, and Malta.

Sources: [wiki/Exchange-Markets-By-Country.md:1-118]()

## Maintaining Certification

Exchanges maintain their certified status through:

1.  **Continuous Testing** - Daily execution of the full test suite in `js/src/test/` [js/src/test/tests.js:1-10]().
2.  **API Monitoring** - Automated detection of exchange API changes via CI workflows.
3.  **Rapid Updates** - Commitment to fix breaking changes within 24-48 hours.
4.  **Community Feedback** - Active issue resolution on GitHub.

If a certified exchange fails to maintain these standards (e.g., persistent test failures in one language), its certification status may be reviewed.

Sources: [CHANGELOG.md:1-45](), [wiki/Manual.md:75-177]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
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
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)
- [wiki/Install.md](wiki/Install.md)

</details>



This document provides comprehensive installation instructions for CCXT across all supported programming languages: JavaScript/Node.js, Python, PHP, C#, Go, and Java. CCXT is distributed through standard package managers for each language ecosystem, with support for both package manager installation and manual source installation.

For information about CCXT's multi-language architecture and transpilation system, see [Multi-Language Support](#1.2). For post-installation usage patterns, see [Getting Started](#3).

---

## Prerequisites by Language

CCXT has specific version and dependency requirements for each supported language runtime. All prerequisites must be met before installation.

### System Requirements by Language

| Language | Minimum Version | Required Extensions/Modules | Optional Performance Modules |
|----------|----------------|----------------------------|------------------------------|
| **Node.js** | 18.0.0+ | ES6, async/await support | `bufferutil`, `fflate` |
| **Python** | 3.0+ | `requests`, `aiohttp` | `orjson`, `aiohttp_fast_zlib` |
| **PHP** | 8.1+ | cURL, mbstring, PCRE, iconv, gmp | `clue/socks-react` (for SOCKS) |
| **C#** | netstandard 2.0 or 2.1 | .NET Standard runtime | None |
| **Go** | 1.20+ | Go modules support | None |
| **Java** | 21+ | Gradle/Maven | None |

**Sources:**
- [package.json:20-22]()
- [python/ccxt/async_support/base/exchange.py:13-16]()
- [php/Exchange.php:33-46]()
- [README.md:25]()

### Node.js Requirements

The CCXT library requires Node.js version 18.0.0 or higher. The `package.json` specifies this engine requirement explicitly:

```json
"engines": {
  "node": ">=18.0.0"
}
```

**Sources:**
- [package.json:20-22]()

### Python Requirements

Python 3.0+ is required. The library relies on `requests` for synchronous operations [python/ccxt/base/exchange.py:96-98]() and `aiohttp` for asynchronous support [python/ccxt/async_support/base/exchange.py:13](). Optional performance enhancements include `orjson` for faster JSON parsing [python/ccxt/base/exchange.py:81-86]() and `aiohttp_fast_zlib` for faster decompression [python/ccxt/async_support/base/exchange.py:43-48]().

**Sources:**
- [python/ccxt/base/exchange.py:81-98]()
- [python/ccxt/async_support/base/exchange.py:13-48]()

### PHP Requirements

PHP 8.1+ is required with mandatory extensions such as `cURL` and `gmp`. For asynchronous operations, CCXT uses `React\Http\Browser` [php/async/Exchange.php:80-82](). SOCKS proxy support in PHP requires the `clue/socks-react` package [php/async/Exchange.php:137-140]().

**Sources:**
- [php/Exchange.php:77-80]()
- [php/async/Exchange.php:80-82]()
- [php/async/Exchange.php:137-140]()

---

## Package Manager Installation

CCXT is distributed through official package managers. This is the recommended installation method.

```mermaid
graph TB
    subgraph "Source (TypeScript)"
        TS["ts/src/base/Exchange.ts"]
    end
    
    subgraph "Transpilation Layer"
        TP["build/transpile.ts"]
        GTP["build/goTranspiler.ts"]
        CTP["build/csharpTranspiler.ts"]
        JTP["build/javaTranspiler.ts"]
    end
    
    subgraph "Language Packages"
        NPM["NPM (JS/TS)"]
        PyPI["PyPI (Python)"]
        Packagist["Packagist (PHP)"]
        NuGet["NuGet (C#)"]
        GoMod["Go Modules"]
        Maven["Maven (Java)"]
    end
    
    TS --> TP
    TP --> NPM
    TP --> PyPI
    TP --> Packagist
    TS --> GTP --> GoMod
    TS --> CTP --> NuGet
    TS --> JTP --> Maven
```
**Figure: CCXT Multi-Language Distribution Flow**

**Sources:**
- [package.json:38-63]()
- [build/goTranspiler.ts:54-56]()

### JavaScript / TypeScript (NPM)

Install CCXT via npm:

```bash
npm install ccxt
```

The package supports both ES Modules and CommonJS [package.json:8-19](). For details, see [JavaScript/TypeScript Installation](#2.1).

**Sources:**
- [package.json:8-19]()

### Python (PyPI)

Install CCXT via pip:

```bash
pip install ccxt
```

The library provides both synchronous `ccxt` and asynchronous `ccxt.async_support` modules [python/ccxt/async_support/__init__.py:1-10](). For details, see [Python Installation](#2.2).

**Sources:**
- [python/ccxt/async_support/__init__.py:1-10]()

### PHP (Composer)

Install CCXT via Composer:

```bash
composer require ccxt/ccxt
```

For details, see [PHP Installation](#2.3).

**Sources:**
- [php/Exchange.php:64-70]()

### C# (NuGet) and Go

For .NET projects:
```bash
dotnet add package ccxt
```

For Go projects:
```bash
go get github.com/ccxt/ccxt/go/v4
```

For details, see [C# and Go Installation](#2.4).

**Sources:**
- [package.json:48-52]()

---

## Manual Installation from Source

For development or custom builds, clone the repository and build the project.

```bash
git clone https://github.com/ccxt/ccxt.git
cd ccxt
npm install
npm run build
```

### Build Commands Reference

| Target | Command | Primary File |
|--------|---------|--------------|
| Full Build | `npm run build` | [package.json:88]() |
| C# Build | `npm run buildCS` | [package.json:48]() |
| Java Build | `npm run buildJava` | [package.json:50]() |
| Go Build | `npm run buildGO` | [package.json:52]() |

**Sources:**
- [package.json:48-88]()

---

## Docker Environment

CCXT provides a Docker setup for testing and development across all supported languages.

```bash
npm run docker
```

This command triggers `docker-compose run --rm ccxt` [package.json:37](). For details, see [Docker Environment](#2.5).

**Sources:**
- [package.json:37]()

---

## Verification

To verify the installation, you can instantiate an exchange and load markets.

### Verification Diagram (Code Entity Space)

```mermaid
graph LR
    User["User Code"]
    subgraph "ccxt.binance"
        Init["__init__ / constructor"]
        LM["load_markets() / loadMarkets()"]
    end
    subgraph "BaseExchange"
        Fetch["fetch() / do_fetch()"]
    end
    
    User --> Init
    User --> LM
    LM --> Fetch
```
**Figure: Exchange Initialization and Market Loading Sequence**

**Sources:**
- [ts/src/base/Exchange.ts:162-180]()
- [python/ccxt/base/exchange.py:112-140]()
- [php/Exchange.php:64-88]()

---

# Page: JavaScript/TypeScript Installation

# JavaScript/TypeScript Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This document provides comprehensive installation instructions for CCXT in JavaScript and TypeScript environments. It covers npm package installation, module system options (CommonJS and ES Modules), browser integration via CDN, and direct TypeScript source usage for contributors and advanced users.

For installation in other languages, see:
- Python: [Python Installation](#2.2)
- PHP: [PHP Installation](#2.3)
- C# and Go: [C# and Go Installation](#2.4)
- Docker development environment: [Docker Environment](#2.5)

For general architectural concepts, see [Core Architecture](#1.1) and [Multi-Language Support](#1.2).

---

## System Requirements

| Requirement | Minimum Version | Notes |
|------------|----------------|-------|
| **Node.js** | 18.0.0+ | Required for modern `undici` and `fetch` support |
| **npm** | Bundled with Node.js | For package management |
| **TypeScript** | 7.0.2+ | Used for the core source code and development |
| **Browser** | ES6-compatible | Chrome 55+, Firefox 52+, Safari 10.1+, Edge 15+ |

Sources: [README.md:25](), [package.json:20-22](), [package-lock.json:55]()

---

## Installation Methods

### npm Package Installation

The primary installation method for JavaScript/TypeScript projects is through the npm registry:

```bash
npm install ccxt
```

This installs the latest stable version published to [npmjs.com/package/ccxt](https://www.npmjs.com/package/ccxt). The package includes pre-compiled JavaScript code, TypeScript type definitions, and the browser bundle.

**Package Contents Installed:**

```mermaid
graph TD
    NPM["npm install ccxt"]
    PKG["node_modules/ccxt/"]
    
    PKG --> JSON["package.json<br/>Package metadata"]
    PKG --> JS["js/<br/>Compiled JavaScript"]
    PKG --> DIST["dist/<br/>Browser bundles"]
    PKG --> LIC["LICENSE.txt"]
    PKG --> README["README.md"]
    
    JS --> JSSRC["js/src/*.js<br/>Exchange implementations"]
    JS --> JSBASE["js/src/base/*.js<br/>Base classes (transpiled)"]
    JS --> JSTYPE["js/ccxt.d.ts<br/>Type definitions"]
    
    DIST --> MIN["ccxt.browser.min.js<br/>Minified browser bundle"]
    DIST --> CJS["dist/ccxt.cjs<br/>CommonJS bundle"]
    
    style NPM fill:#f9f9f9
    style PKG fill:#e8f4f8
    style JS fill:#fff4e1
    style DIST fill:#ffe1f5
```

Sources: [package.json:1-19](), [dist/ccxt.browser.min.js:1-1]()

### Git Clone for Development

For contributors or users who need the full repository including TypeScript source and build tools:

```bash
# Full history (larger download)
git clone https://github.com/ccxt/ccxt.git

# Shallow clone (recommended, faster)
git clone https://github.com/ccxt/ccxt.git --depth 1
```

Sources: [package.json:28-31]()

---

## Module System Support

CCXT supports both CommonJS (CJS) and ES Modules (ESM), allowing integration with various JavaScript build systems and runtime environments.

### Module System Comparison

```mermaid
graph LR
    subgraph "CommonJS (CJS)"
        CJS_REQ["require('ccxt')"]
        CJS_PATH["dist/ccxt.cjs"]
        CJS_NODE["Node.js legacy support"]
    end
    
    subgraph "ES Modules (ESM)"
        ESM_IMP["import from 'ccxt'"]
        ESM_PATH["js/ccxt.js"]
        ESM_MODERN["Node.js 18+ & browsers"]
        ESM_TREE["Tree-shaking support"]
    end
    
    CCXT["ccxt package"]
    
    CCXT --> CJS_REQ
    CCXT --> ESM_IMP
    
    CJS_REQ --> CJS_PATH
    CJS_PATH --> CJS_NODE
    
    ESM_IMP --> ESM_PATH
    ESM_PATH --> ESM_MODERN
    ESM_PATH --> ESM_TREE
    
    style CCXT fill:#e8f4f8
    style CJS_REQ fill:#fff4e1
    style ESM_IMP fill:#e1ffe1
```

Sources: [package.json:6-19]()

### CommonJS (CJS) Usage

CommonJS is supported via the `./dist/ccxt.cjs` entry point. It provides a synchronous `require` interface:

```javascript
// CommonJS example
const ccxt = require('ccxt');

(async () => {
    const exchange = new ccxt.binance();
    const ticker = await exchange.fetchTicker('BTC/USDT');
    console.log(ticker);
})();
```

Sources: [package.json:14-17](), [dist/cjs/src/base/Exchange.js:1-11]()

### ES Modules (ESM) Usage

ES Modules are the default (`"type": "module"`) and use the `./js/ccxt.js` entry point:

```javascript
// ES Module example
import { binance, version } from 'ccxt';

console.log(version);
const exchange = new binance();
const ticker = await exchange.fetchTicker('BTC/USDT');
```

Sources: [package.json:6-13](), [js/ccxt.js:34-39]()

---

## Browser Usage

CCXT provides a pre-built browser bundle in `dist/ccxt.browser.min.js`.

### Installation Flow for Browser

```mermaid
graph TD
    DEV["Developer includes<br/>CDN script tag"]
    
    CDN_UN["unpkg.com/ccxt"]
    
    BUNDLE["ccxt.browser.min.js<br/>Minified bundle"]
    
    GLOBAL["Global 'ccxt' object<br/>window.ccxt"]
    
    DEV --> CDN_UN
    CDN_UN --> BUNDLE
    BUNDLE --> GLOBAL
    
    style DEV fill:#e8f4f8
    style BUNDLE fill:#fff4e1
    style GLOBAL fill:#e1ffe1
```

Sources: [package.json:5](), [dist/ccxt.browser.min.js:1-1]()

### CDN Integration

Include CCXT via a CDN `<script>` tag:

```html
<script type="text/javascript" src="https://unpkg.com/ccxt"></script>
<script>
    const exchange = new ccxt.binance();
    exchange.fetchTicker('BTC/USDT').then(console.log);
</script>
```

Sources: [package.json:5]()

---

## TypeScript Support

CCXT provides full type definitions in `js/ccxt.d.ts`.

### TypeScript Source Structure

```mermaid
graph TD
    TS_SRC["ts/src/"]
    BASE["ts/src/base/"]
    EXCH["ts/src/binance.ts"]
    
    JS_OUT["js/src/"]
    JS_BASE["js/src/base/Exchange.js"]
    
    TSC["tsc compiler"]
    
    TS_SRC --> EXCH
    TS_SRC --> BASE
    EXCH --> TSC
    BASE --> TSC
    TSC --> JS_OUT
    JS_OUT --> JS_BASE
    
    style TS_SRC fill:#e1f5ff
    style JS_OUT fill:#fff4e1
```

Sources: [js/ccxt.d.ts:1-7](), [ts/ccxt.ts:1-1]()

### Using TypeScript with CCXT

The npm package includes `types` for both ESM and CJS exports:

```typescript
import { binance, Exchange } from 'ccxt';

const exchange: Exchange = new binance();
```

Sources: [package.json:11](), [package.json:15](), [js/ccxt.d.ts:6]()

---

## Verification and Testing

### Basic Verification

```javascript
import { version, exchanges } from 'ccxt';
console.log('CCXT version:', version);
console.log('Available exchanges:', exchanges.length);
```

Sources: [js/ccxt.js:42](), [js/ccxt.js:44-146]()

### Test Public API Call

```javascript
import { BaseExchange } from './js/src/base/Exchange.js';
// BaseExchange is the parent class for all implementations
// [js/src/base/Exchange.js:58-60]
```

Sources: [js/src/base/Exchange.js:58-61](), [wiki/Manual.md:41-43]()

---

## Next Steps

- **Basic Usage**: See [Basic Usage Examples](#3.1)
- **Authentication**: See [Authentication](#3.2)
- **API Reference**: See [Public API Methods](#4.1)

---

# Page: Python Installation

# Python Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)

</details>



## Purpose and Scope

This document provides comprehensive instructions for installing the CCXT library in Python environments. It covers installation methods, Python version requirements, synchronous and asynchronous usage patterns, and optional performance-enhancing dependencies.

For JavaScript/TypeScript installation, see [JavaScript/TypeScript Installation](). For other language installations, see [C# and Go Installation]() and [PHP Installation]().

---

## Python Version Requirements

CCXT requires **Python 3.7.0 or higher** to support modern `async/await` syntax and asynchronous programming patterns used throughout the library.

| Python Version | Support Status | Notes |
|----------------|----------------|-------|
| 3.7.0+ | ✅ Supported | Minimum required version |
| 3.11 | ✅ Recommended | Used in CI/CD workflows |
| 3.6 and below | ❌ Not supported | Lacks async/await features |

Sources: [python/ccxt/async_support/bybit.py:8](), [python/ccxt/async_support/okx.py:8]()

---

## Installation Methods

### Using pip (Recommended)

The simplest installation method is via the Python Package Index (PyPI):

```bash
pip install ccxt
```

This installs the latest stable version of CCXT along with its required dependencies.

### From Source Repository

For development purposes or to use unreleased features, you can install directly from the GitHub repository:

```bash
# Clone the repository
git clone https://github.com/ccxt/ccxt.git

# Navigate to the Python directory
cd ccxt/python

# Install in development mode
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and see changes immediately without reinstalling.

Sources: [python/ccxt/test/base/tests_init.py:4-5]()

---

## Package Structure and Transpilation

```mermaid
graph TB
    subgraph "TypeScript Source Space"
        TS_CORE["ts/src/base/Exchange.ts<br/>(Base Class)"]
        TS_EXCH["ts/src/bybit.ts<br/>ts/src/okx.ts<br/>...100+ exchanges"]
    end
    
    subgraph "Transpilation Pipeline"
        TRANSPILER["Custom TS→PY Transpiler"]
        ABSTRACT["Abstract Layer Generation<br/>ccxt.abstract.bybit.ImplicitAPI"]
    end
    
    subgraph "Code Entity Space (Python)"
        PY_BASE["python/ccxt/base/exchange.py<br/>class Exchange"]
        PY_SYNC["python/ccxt/bybit.py<br/>class bybit(Exchange, ImplicitAPI)"]
        PY_ASYNC["python/ccxt/async_support/bybit.py<br/>class bybit(Exchange, ImplicitAPI)"]
    end
    
    TS_EXCH --> ABSTRACT
    ABSTRACT --> PY_SYNC
    ABSTRACT --> PY_ASYNC
    PY_BASE --> PY_SYNC
    PY_BASE --> PY_ASYNC
```

**Key Points:**
- **Base Classes:** The library relies on `ccxt.base.exchange.Exchange` for synchronous logic [python/ccxt/bybit.py:6]() and `ccxt.async_support.base.exchange.Exchange` for asynchronous logic [python/ccxt/async_support/bybit.py:6]().
- **Abstract Layer:** Exchange classes inherit from an `ImplicitAPI` class (e.g., [python/ccxt/abstract/bybit.py:5]()) which defines the exchange-specific REST endpoints as code entities.
- **Transpilation:** Most files contain a warning that they are generated and should not be edited directly [python/ccxt/bybit.py:3-4]().

Sources: [python/ccxt/bybit.py:6-7](), [python/ccxt/async_support/bybit.py:6-7](), [python/ccxt/abstract/bybit.py:5-6]()

---

## Synchronous vs Asynchronous Usage

CCXT provides two distinct modes of operation in Python.

### Synchronous (Blocking) API

The synchronous mode executes requests sequentially. It is found in the root `ccxt` package.

```python
from ccxt import bybit
exchange = bybit() # Inherits from ccxt.base.exchange.Exchange
markets = exchange.fetch_markets()
```

Sources: [python/ccxt/bybit.py:32]()

### Asynchronous (Non-Blocking) API

For concurrent operations, use the `async_support` module. These classes inherit from `asyncio`-compatible base classes.

```python
import asyncio
from ccxt.async_support import bybit

async def main():
    exchange = bybit() # Inherits from ccxt.async_support.base.exchange.Exchange
    markets = await exchange.fetch_markets()
    await exchange.close()

asyncio.run(main())
```

Sources: [python/ccxt/async_support/bybit.py:33](), [python/ccxt/async_support/okx.py:41]()

---

## Error Handling

CCXT uses a comprehensive exception hierarchy defined in `python/ccxt/base/errors.py`. All exchange-specific errors derive from `BaseError`.

```mermaid
graph TD
    subgraph "Error Hierarchy Space"
        BE["BaseError"]
        EE["ExchangeError"]
        AE["AuthenticationError"]
        NE["NetworkError"]
        TE["RequestTimeout"]
        
        BE --> EE
        BE --> OPF["OperationFailed"]
        EE --> AE
        OPF --> NE
        NE --> TE
    end
```

| Exception Class | Description | Source |
|-----------------|-------------|--------|
| `ExchangeError` | Base for all exchange-related errors | [python/ccxt/base/errors.py:70]() |
| `AuthenticationError` | Failure to authenticate (keys, nonces) | [python/ccxt/base/errors.py:74]() |
| `RateLimitExceeded` | Too many requests sent to the exchange | [python/ccxt/base/errors.py:190]() |
| `NetworkError` | Base for connection and timeout issues | [python/ccxt/base/errors.py:182]() |

Sources: [python/ccxt/base/errors.py:7-63](), [python/ccxt/base/errors.py:230-273]()

---

## Performance Enhancements

### Precise Arithmetic
CCXT uses a custom `Precise` class for high-precision decimal arithmetic to avoid floating-point errors common in financial applications.

Sources: [python/ccxt/base/precise.py:17](), [python/ccxt/bybit.py:29]()

### Throttling and Rate Limiting
The library includes built-in rate limiting. For example, Bybit has a `rateLimit` of 20ms [python/ccxt/bybit.py:41](), while OKX is set to approximately 110ms [python/ccxt/okx.py:48]().

---

## Verification and Testing

You can verify your installation by running the internal test suite initialization, which checks language-specific features and base library constants.

```python
import asyncio
from ccxt.test.base.tests_init import base_tests_init

asyncio.run(base_tests_init())
```

Sources: [python/ccxt/test/base/tests_init.py:81-144]()

### Platform-Specific Considerations
The test suite includes specific checks for:
- `datetime` parsing [python/ccxt/test/base/tests_init.py:93]()
- `cryptography` and signing [python/ccxt/test/base/tests_init.py:88]()
- JSON encoding/decoding [python/ccxt/test/base/tests_init.py:105]()

Sources: [python/ccxt/test/base/tests_init.py:81-144]()

---

# Page: PHP Installation

# PHP Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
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
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)

</details>



This page covers the installation of CCXT for PHP, including prerequisites, package manager setup, required extensions, and configuration for both synchronous and asynchronous operations. For general installation overview across all languages, see [Installation Guide](#2). For language-specific implementations and features, see [PHP Implementation Details](#8.3).

---

## Prerequisites

CCXT for PHP requires specific PHP versions and extensions to function correctly.

### PHP Version Requirements

| Component | Minimum PHP Version |
|-----------|-------------------|
| Core Library (Synchronous) | 8.1.0 |
| Async Support | 8.1.0 |
| WebSocket (CCXT Pro) | 8.1.0 |

**Sources:** [python/README.md:25-25](), [php/Exchange.php:47-47]()

### Required PHP Extensions

The following PHP extensions must be installed and enabled for full functionality:

| Extension | Purpose |
|-----------|---------|
| `bcmath` | Arbitrary precision mathematics for price/amount calculations |
| `curl` | HTTP requests to exchange APIs in synchronous mode |
| `iconv` | Character encoding conversions |
| `pcre` | Regular expression operations |
| `json` | JSON encoding/decoding |
| `openssl` | Cryptographic operations for API signatures |
| `gmp` | GNU Multiple Precision for large number operations |
| `mbstring` | Multi-byte string handling |

**Verifying Extensions**
```bash
php -m | grep -E "bcmath|curl|iconv|pcre|json|openssl|gmp"
```

---

## Installation via Composer

### Standard Installation
Install CCXT using Composer, PHP's dependency manager:

```bash
composer require ccxt/ccxt
```

### Development Installation
For development or to install from source:

```bash
git clone https://github.com/ccxt/ccxt.git
cd ccxt
composer install
```

---

## Package Structure and Autoloading

### Directory Layout

```mermaid
graph TB
    root["Repository Root"]
    ccxt_php["ccxt.php<br/>Bootstrap File"]
    php_dir["php/<br/>Synchronous Classes"]
    php_async["php/async/<br/>Asynchronous Classes"]
    php_pro["php/pro/<br/>WebSocket Support"]
    
    root --> ccxt_php
    root --> php_dir
    root --> php_async
    root --> php_pro
    
    php_dir --> exchange_base["Exchange.php<br/>BaseExchange Class"]
    php_dir --> exchanges["binance.php, bybit.php, etc.<br/>100+ Exchange Implementations"]
    
    php_async --> exchange_async["Exchange.php<br/>Async BaseExchange Class"]
    
    php_pro --> client_trait["ClientTrait.php<br/>WebSocket Client Trait"]
```

**Sources:** [php/Exchange.php:64-64](), [php/async/Exchange.php:51-51](), [php/pro/ClientTrait.php:1-1]()

### Autoloading Configuration

CCXT uses PSR-4 autoloading. The library supports three primary namespaces:
- `ccxt`: Synchronous API.
- `ccxt\async`: Asynchronous API based on ReactPHP.
- `ccxt\pro`: WebSocket streaming API.

**Sources:** [php/Exchange.php:31-31](), [php/async/Exchange.php:4-4]()

---

## Core Dependencies

### Required Packages (Async & Utilities)

The asynchronous implementation relies heavily on the **ReactPHP** ecosystem.

```mermaid
graph TB
    ccxt["ccxt/ccxt<br/>Main Package"]
    
    subgraph "Async Runtime (ReactPHP)"
        react_http["react/http<br/>Browser Client"]
        react_async["react/async<br/>Async/Await functionality"]
        react_promise["react/promise<br/>Promise implementation"]
        react_socket["react/socket<br/>Connector/Socket handling"]
    end
    
    subgraph "Cryptographic & Utility"
        msgpack["rybakit/msgpack<br/>MessagePack support"]
        starknet["starknet-php<br/>L2 Starknet support"]
        elliptic["simplito/elliptic-php<br/>Elliptic curve signatures"]
    end
    
    ccxt --> react_http
    ccxt --> react_async
    ccxt --> react_promise
    ccxt --> react_socket
    ccxt --> msgpack
    ccxt --> starknet
    ccxt --> elliptic
```

**Sources:** [php/Exchange.php:33-44](), [php/async/Exchange.php:39-43]()

### Optional Proxy Support
Install additional packages if you require proxying for asynchronous requests:

```bash
# For HTTP/HTTPS proxy support
composer require clue/http-proxy-react

# For SOCKS proxy support  
composer require clue/socks-react
```

**Sources:** [php/async/Exchange.php:126-146]()

---

## Synchronous vs Asynchronous Architecture

### Class Hierarchy

The PHP implementation maintains two parallel hierarchies. The asynchronous classes extend the synchronous base to reuse shared logic while overriding the transport layer.

```mermaid
graph TB
    base_sync["ccxt\\BaseExchange<br/>(php/Exchange.php)"]
    base_async["ccxt\\async\\BaseExchange<br/>(php/async/Exchange.php)"]
    
    binance_sync["ccxt\\binance"]
    binance_async["ccxt\\async\\binance"]
    
    base_sync --> binance_sync
    base_async --> binance_async
    base_async --"extends"--> base_sync
```

**Sources:** [php/Exchange.php:64-64](), [php/async/Exchange.php:51-51]()

### Transport Layer Differences

| Feature | Synchronous (`ccxt\`) | Asynchronous (`ccxt\async\`) |
|---------|-----------------------|-----------------------------|
| **Engine** | `curl` extension | `React\Http\Browser` |
| **Return Type** | Immediate data/objects | `React\Promise\Promise` |
| **Concurrency** | Sequential by default | Event-loop driven |
| **Rate Limiting** | Blocking `usleep` | Async `Throttler` |

**Sources:** [php/Exchange.php:77-80](), [php/async/Exchange.php:80-83](), [php/async/Exchange.php:59-59]()

---

## Verifying Installation

### Synchronous Usage
```php
require_once 'vendor/autoload.php';
$exchange = new \ccxt\binance();
$ticker = $exchange->fetch_ticker('BTC/USDT');
print_r($ticker);
```

### Asynchronous Usage
The async version requires an event loop (managed automatically by ReactPHP in recent versions) and uses `yield` or `await`.

```php
require_once 'vendor/autoload.php';
use React\Async;

$exchange = new \ccxt\async\binance();
Async\async(function () use ($exchange) {
    $ticker = await($exchange->fetch_ticker('BTC/USDT'));
    print_r($ticker);
})();
```

**Sources:** [php/async/Exchange.php:154-157]()

---

## Proxy Configuration

The `ccxt\async\BaseExchange` class includes a `setProxyAgents` method to handle proxy routing through ReactPHP connectors.

```mermaid
graph TD
    subgraph "Proxy Selection Logic"
        input["setProxyAgents(http, https, socks)"]
        is_http{"Is HTTP?"}
        is_socks{"Is SOCKS?"}
        clue_http["Clue\\React\\HttpProxy\\ProxyConnector"]
        clue_socks["Clue\\React\\Socks\\Client"]
    end
    
    input --> is_http
    is_http -- Yes --> clue_http
    is_http -- No --> is_socks
    is_socks -- Yes --> clue_socks
    
    clue_http --> connector["create_connector()"]
    clue_socks --> connector
    connector --> browser["set_request_browser()"]
```

**Sources:** [php/async/Exchange.php:122-152](), [php/async/Exchange.php:79-83]()

---

## Common Installation Issues

1.  **SOCKS Proxy Support**: If you attempt to use a SOCKS proxy without the `clue/socks-react` package, the library will throw a `NotSupported` exception.
    *   **Source:** [php/async/Exchange.php:138-140]()
2.  **Memory Limits**: For large WebSocket order books, you may need to increase the `response_buffer_max_size`. The default is set to 24 MiB.
    *   **Source:** [php/async/Exchange.php:69-69]()
3.  **SSL Validation**: By default, `validateServerSsl` is `true`. Ensure your system CA certificates are up to date.
    *   **Source:** [php/Exchange.php:84-84]()

**Sources:** [php/Exchange.php:1-200](), [php/async/Exchange.php:1-160](), [python/README.md:1-30]()

---

# Page: C# and Go Installation

# C# and Go Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)

</details>



This page provides detailed installation instructions for the C# (.NET) and Go implementations of CCXT. Both implementations are automatically transpiled from the TypeScript source code, ensuring API consistency across all supported languages.

## Overview

CCXT supports C# through .NET Standard 2.0/2.1 and Go 1.20+. The C# version is distributed via NuGet, while the Go version is available as a Go module. The current version for both is tracked in metadata files.

| Language | Distribution | Metadata File | Current Version |
| :--- | :--- | :--- | :--- |
| **C#** | NuGet | [cs/ccxt/base/Exchange.MetaData.cs:6-6]() | `4.5.76` |
| **Go** | Go Modules | [go/v4/exchange_metadata.go:3-3]() | `4.5.76` |

Sources: [cs/ccxt/base/Exchange.MetaData.cs:6-6](), [go/v4/exchange_metadata.go:3-3]()

---

## C# Installation

### Prerequisites

The C# implementation of CCXT requires:
- **.NET Standard 2.0** or **.NET Standard 2.1** compatible runtime.
- Compatible with .NET Framework 4.6.1+, .NET Core 2.0+, .NET 5+, .NET 6+, .NET 7+, .NET 8+.

### Installation via NuGet

The recommended method for installing CCXT in C# is through the NuGet package manager:

```bash
# Using .NET CLI
dotnet add package ccxt

# Using Package Manager Console (Visual Studio)
Install-Package ccxt
```

The package is published at: https://www.nuget.org/packages/ccxt

### C# Project Structure in Repository

```mermaid
graph TB
    subgraph "C# Implementation Space"
        CSBase["BaseExchange Class<br/>cs/ccxt/base/Exchange.BaseMethods.cs"]
        CSWrappers["Exchange Wrappers<br/>cs/ccxt/base/Exchange.Wrappers.cs"]
        CSMeta["Metadata<br/>cs/ccxt/base/Exchange.MetaData.cs"]
        CSExchanges["Exchange Implementations<br/>cs/ccxt/exchanges/"]
    end
    
    subgraph "Code Entities"
        BaseExchangeClass["BaseExchange partial class"]
        ExchangesList["BaseExchange.exchanges List"]
        HyperliquidClass["hyperliquid : Exchange class"]
    end
    
    CSBase --> BaseExchangeClass
    CSMeta --> ExchangesList
    CSExchanges --> HyperliquidClass
```

**C# Code Entity Mapping**
The C# implementation uses partial classes to organize the large `BaseExchange` implementation. Core metadata, including the list of supported exchanges like `binance` or `hyperliquid`, is defined in `BaseExchange.exchanges` [cs/ccxt/base/Exchange.MetaData.cs:8-8](). Individual exchanges extend the `Exchange` class, which in turn extends `BaseExchange` [cs/ccxt/exchanges/hyperliquid.cs:6-6]().

Sources: [cs/ccxt/base/Exchange.MetaData.cs:8-8](), [cs/ccxt/exchanges/hyperliquid.cs:6-6](), [cs/ccxt/base/Exchange.BaseMethods.cs:5-5]()

### Manual Installation from Source

To build CCXT for C# from source:

```bash
# 1. Clone the repository
git clone https://github.com/ccxt/ccxt.git
cd ccxt

# 2. Transpile and Build (Requires Node.js for transpilation)
npm run transpileCS
dotnet build cs/ccxt.sln
```

---

## Go Installation

### Prerequisites

The Go implementation of CCXT requires:
- **Go 1.20 or higher**.
- Go modules enabled.

### Installation via Go Modules

```bash
# Add CCXT REST API to your Go project
go get github.com/ccxt/ccxt/go/v4

# For WebSocket support (CCXT Pro)
go get github.com/ccxt/ccxt/go/v4/pro
```

The package is available at: https://pkg.go.dev/github.com/ccxt/ccxt/go/v4

### Go Project Structure in Repository

```mermaid
graph TB
    subgraph "Go Implementation Space"
        GoV4["go/v4/ package"]
        GoDynamic["Dynamic Factory<br/>go/v4/exchange_dynamic.go"]
        GoMeta["Metadata<br/>go/v4/exchange_metadata.go"]
        GoGenerated["Capabilities<br/>go/v4/exchange_generated.go"]
    end
    
    subgraph "Code Entities"
        DynamicallyCreateInstance["DynamicallyCreateInstance()"]
        ExchangesSlice["Exchanges []string"]
        DescribeMethod["BaseExchange.Describe()"]
        ICoreExchange["ICoreExchange Interface"]
    end
    
    GoDynamic --> DynamicallyCreateInstance
    GoMeta --> ExchangesSlice
    GoGenerated --> DescribeMethod
    GoV4 --> ICoreExchange
```

**Go Code Entity Mapping**
In the Go implementation, the `ICoreExchange` interface provides the unified API contract. The `DynamicallyCreateInstance` function [go/v4/exchange_dynamic.go:6-6]() acts as a factory, using a large switch statement to return specific exchange cores like `NewBinanceCore()` [go/v4/exchange_dynamic.go:37-39](). Capabilities and default settings for each exchange are defined in the `Describe()` method [go/v4/exchange_generated.go:6-6]().

Sources: [go/v4/exchange_dynamic.go:6-6](), [go/v4/exchange_dynamic.go:37-39](), [go/v4/exchange_generated.go:6-6](), [go/v4/exchange_metadata.go:10-10]()

---

## Testing Infrastructure

Both languages utilize a generated test suite that validates base exchange logic, cryptography, and data parsing.

### C# Tests
The C# test suite is initialized via `baseTestsInit` [cs/tests/Generated/Base/tests.init.cs:10-10](), which executes a sequence of unit tests including `testCryptography` [cs/tests/Generated/Base/tests.init.cs:18-18]() and `testSafeMethods` [cs/tests/Generated/Base/tests.init.cs:30-30](). CLI arguments for testing are parsed in `testMainClass.parseCliArgsAndProps` [cs/tests/Generated/TestMethods.cs:35-35]().

Sources: [cs/tests/Generated/Base/tests.init.cs:10-30](), [cs/tests/Generated/TestMethods.cs:35-53]()

### Go Tests
The Go test runner uses a `testMainClass` [go/tests/base/tests.go:8-8]() to manage execution state. It supports running static request/response tests via `RunStaticRequestTests` [go/tests/base/tests.go:107-108]() and `RunStaticResponseTests` [go/tests/base/tests.go:110-111](). The mapping of test names to Go functions is maintained in `FunctionsMap` [go/tests/base/test.functions.go:6-6]().

Sources: [go/tests/base/tests.go:8-64](), [go/tests/base/tests.init.go:6-87](), [go/tests/base/test.functions.go:6-131]()

---

## Summary Table

| Feature | C# Implementation | Go Implementation |
| :--- | :--- | :--- |
| **Namespace/Package** | `ccxt` [cs/ccxt/base/Exchange.BaseMethods.cs:1-1]() | `ccxt` [go/v4/exchange_generated.go:1-1]() |
| **Base Class/Interface** | `BaseExchange` [cs/ccxt/base/Exchange.BaseMethods.cs:5-5]() | `ICoreExchange` [go/v4/exchange_dynamic.go:6-6]() |
| **Instance Creation** | `new ccxt.binance()` | `DynamicallyCreateInstance("binance", args)` [go/v4/exchange_dynamic.go:6-6]() |
| **Async Pattern** | `Task<T>` / `await` [cs/ccxt/base/Exchange.Wrappers.cs:9-9]() | Channels `<-chan any` [go/tests/base/tests.go:60-60]() |

Sources: [cs/ccxt/base/Exchange.BaseMethods.cs:1-5](), [go/v4/exchange_generated.go:1-1](), [go/v4/exchange_dynamic.go:6-6](), [cs/ccxt/base/Exchange.Wrappers.cs:9-9](), [go/tests/base/tests.go:60-60]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



## Purpose and Scope

The Docker environment provides a unified, pre-configured container with all language runtimes and dependencies required for CCXT development and testing. This environment ensures consistency across development machines and CI/CD systems by packaging Node.js, Python, PHP, .NET, Go, and Java into a single Ubuntu-based container.

This document covers the Docker container's structure, build process, and installed components. For information about setting up a local development environment without Docker, see [Development Environment Setup](). For language-specific installation outside of Docker, see the individual installation pages: [JavaScript/TypeScript Installation](), [Python Installation](), [PHP Installation](), and [C# and Go Installation]().

**Sources:** [Dockerfile:1-53](), [package.json:37-37]()

---

## Container Architecture

The CCXT Docker container is built on Ubuntu 20.04 and includes six language runtimes configured to work with the CCXT codebase. The container mounts the CCXT repository at `/ccxt` and configures each language environment to recognize CCXT as a locally installed module.

### Multi-Language Runtime Structure

```mermaid
graph TB
    subgraph "Docker Container - Ubuntu 20.04"
        BASE["/ccxt<br/>(Working Directory)"]
        
        subgraph "Language Runtimes"
            NODE["Node.js 20<br/>JavaScript/TypeScript"]
            PYTHON["Python 3<br/>with pip3"]
            PHP["PHP 8.1<br/>with Extensions"]
            DOTNET[".NET SDK 7.0<br/>C# Support"]
            GO["Go 1.20+<br/>Go Support"]
            JAVA["Java 21<br/>Gradle Support"]
        end
        
        subgraph "Package Managers"
            NPM["npm"]
            PIP["pip3 + tox"]
            COMPOSER["Composer"]
            DOTNET_CLI["dotnet CLI"]
            GO_MOD["Go Modules"]
            GRADLE["Gradle Wrapper"]
        end
        
        subgraph "CCXT Module Configuration"
            NODE_MOD["/usr/lib/node_modules/ccxt<br/>(symlink to /ccxt)"]
            PYTHON_MOD["python3 -e install<br/>(editable mode)"]
            PHP_MOD["composer install<br/>(vendor dependencies)"]
            GO_MOD_PATH["go.mod/go.sum<br/>(local module)"]
            JAVA_BUILD["./gradlew build"]
        end
        
        BASE --> NODE
        BASE --> PYTHON
        BASE --> PHP
        BASE --> DOTNET
        BASE --> GO
        BASE --> JAVA
        
        NODE --> NPM
        PYTHON --> PIP
        PHP --> COMPOSER
        DOTNET --> DOTNET_CLI
        GO --> GO_MOD
        JAVA --> GRADLE
        
        NPM --> NODE_MOD
        PIP --> PYTHON_MOD
        COMPOSER --> PHP_MOD
        GO_MOD --> GO_MOD_PATH
        GRADLE --> JAVA_BUILD
    end
    
    style BASE fill:#f9f9f9
```

**Diagram: Docker Container Architecture**

This diagram shows how the container organizes multiple language runtimes around the `/ccxt` working directory. Each runtime is configured with its package manager and CCXT is installed as an importable module for Node.js and Python, while PHP, Go, and Java use their respective dependency and build management systems.

**Sources:** [Dockerfile:1-53](), [package.json:48-52](), [wiki/Install.md:164-172]()

---

## Build Process

The Docker image is built from the repository root using the `Dockerfile`. The build process follows a layered approach, installing dependencies in a specific order to optimize layer caching.

### Docker Build Stages

```mermaid
graph TD
    START["FROM ubuntu:20.04"]
    
    ADD["ADD ./ /ccxt<br/>WORKDIR /ccxt"]
    
    APT["apt-get update"]
    
    MISC["Install Miscellaneous<br/>curl, gnupg, git, ca-certificates"]
    
    PHP_SETUP["Add ondrej/php PPA"]
    PHP_INSTALL["Install PHP 8.1<br/>+ Extensions<br/>(curl, mbstring, bcmath, gmp)"]
    
    NODE_SETUP["Add NodeSource Repository<br/>NODE_MAJOR=20"]
    NODE_INSTALL["Install Node.js 20"]
    
    PYTHON_INSTALL["Install Python 3<br/>+ pip3"]
    PYTHON_DEPS["pip3 install:<br/>idna, setuptools, tox,<br/>aiohttp, cryptography,<br/>requests, psutil"]
    
    DOTNET_INSTALL[".NET SDK 7.0<br/>(via dotnet-install.sh)"]

    GO_INSTALL["Install Go 1.20+"]
    
    JAVA_INSTALL["Install Java 21 SDK"]
    
    NPM_INSTALL["npm install<br/>Symlink to /usr/lib/node_modules"]
    
    PYTHON_EDITABLE["pip3 install -e python/<br/>(Editable Install)"]
    
    COMPOSER_SETUP["composer-install.sh<br/>composer install"]

    GO_MOD_TIDY["go mod tidy<br/>(for Go modules)"]
    
    JAVA_GRADLE["./gradlew build<br/>(for Java modules)"]
    
    CLEANUP["apt-get autoremove<br/>Remove temp files"]
    
    START --> ADD
    ADD --> APT
    APT --> MISC
    MISC --> PHP_SETUP
    PHP_SETUP --> PHP_INSTALL
    PHP_INSTALL --> NODE_SETUP
    NODE_SETUP --> NODE_INSTALL
    NODE_INSTALL --> PYTHON_INSTALL
    PYTHON_INSTALL --> PYTHON_DEPS
    PYTHON_DEPS --> DOTNET_INSTALL
    DOTNET_INSTALL --> GO_INSTALL
    GO_INSTALL --> JAVA_INSTALL
    JAVA_INSTALL --> NPM_INSTALL
    NPM_INSTALL --> PYTHON_EDITABLE
    PYTHON_EDITABLE --> COMPOSER_SETUP
    COMPOSER_SETUP --> GO_MOD_TIDY
    GO_MOD_TIDY --> JAVA_GRADLE
    JAVA_GRADLE --> CLEANUP
    
    style START fill:#f9f9f9
    style CLEANUP fill:#f9f9f9
```

**Diagram: Docker Build Stage Sequence**

The build process installs dependencies in this specific order: system utilities → PHP → Node.js → Python → .NET → Go → Java → package installations → cleanup. This ordering ensures that each layer can be cached independently and rebuilt only when necessary.

**Sources:** [Dockerfile:1-53](), [package.json:50-50](), [wiki/Install.md:171-171]()

### Docker Context Exclusions

The `.dockerignore` file excludes development artifacts from the Docker build context:

| Excluded Pattern | Purpose |
|-----------------|---------|
| `.git` | Excludes Git history from build context |
| `.dockerignore` | Excludes self-reference |
| `Dockerfile` | Excludes self-reference |
| `node_modules` | Excludes Node.js dependencies (reinstalled in container) |
| `vendor` | Excludes PHP Composer dependencies (reinstalled in container) |
| `*.swp` | Excludes Vim swap files |
| `*.pyc` | Excludes Python compiled bytecode |

**Sources:** [.dockerignore:1-7]()

---

## Installed Components

The container installs specific versions of each language runtime and their associated dependencies.

### Language Runtime Versions

| Language | Version | Installation Method |
|----------|---------|---------------------|
| Node.js | 20.x | NodeSource repository via `deb.nodesource.com` |
| Python | 3.x (Ubuntu default) | Ubuntu apt package |
| PHP | 8.1 | Ondrej PPA (`ppa:ondrej/php`) |
| .NET SDK | 7.0 | Microsoft's `dotnet-install.sh` script |
| Go | 1.20+ | Official Go tarball |
| Java | 21+ | Official SDK installation |

**Sources:** [Dockerfile:16-40](), [wiki/Install.md:164-164]()

### Python Packages

The container pre-installs critical Python packages required by CCXT:

| Package | Version | Purpose |
|---------|---------|---------|
| `idna` | 2.9 | Internationalized domain names (force-reinstalled) |
| `setuptools` | 65.7.0 | Package building and distribution |
| `tox` | Latest | Test environment management |
| `aiohttp` | Latest | Async HTTP client (for async CCXT) |
| `cryptography` | Latest | Cryptographic operations |
| `requests` | Latest | Synchronous HTTP client |
| `psutil` | Latest | Process and system utilities |

**Sources:** [Dockerfile:27-33]()

### Node.js Configuration

Node.js is configured with a custom module path to make CCXT globally accessible:

1. **npm install**: Installs all dependencies from `package.json` [Dockerfile:42]()
2. **Symlink creation**: Creates `/usr/lib/node_modules/ccxt → /ccxt` [Dockerfile:43]()
3. **NODE_PATH**: Sets environment variable in `.bashrc` [Dockerfile:44]()

**Sources:** [Dockerfile:42-44]()

### Java Build Configuration

Java support is managed via Gradle within the `java/` directory. The Docker environment ensures the following can be executed:

```bash
cd java && ./gradlew build
```

This compiles the transpiled Java source files and prepares the `io.github.ccxt` library for testing.

**Sources:** [package.json:50-50](), [wiki/Install.md:171-171]()

---

## Transpilation and Build Scripts

The Docker environment is primarily used to run the CCXT transpilation pipeline, which converts TypeScript source code into other supported languages.

### Build Orchestration

The `package.json` defines several key scripts that are frequently run within the Docker container:

| Script | Command | Purpose |
|--------|---------|---------|
| `docker` | `docker-compose run --rm ccxt` | Primary entry point for Docker-based development [package.json:37]() |
| `build` | `npm run pre-transpile && npm run transpile && npm run post-transpile...` | Full build of all language targets [package.json:88]() |
| `csharp` | `npm run force-transpileCS && npm run buildCS` | Transpiles and builds C# targets [package.json:66]() |
| `java` | `npm run force-transpileJava && npm run buildJava` | Transpiles and builds Java targets [package.json:67]() |
| `go` | `npm run force-transpileGO && npm run buildGO` | Transpiles and builds Go targets [package.json:68]() |

**Sources:** [package.json:37-97]()

---

## Environment Variables

The container configures several environment variables during the build:

| Variable | Value | Purpose | Set At |
|----------|-------|---------|--------|
| `DEBIAN_FRONTEND` | `noninteractive` | Suppresses interactive prompts during apt-get | [Dockerfile:4]() |
| `NODE_MAJOR` | `20` | Specifies Node.js major version for repository | [Dockerfile:22]() |
| `NODE_PATH` | `/usr/lib/node_modules` | Enables global CCXT module resolution | [Dockerfile:44]() |
| `GOLANG_VERSION` | `1.20.14` | Specifies Go version for installation | [Dockerfile:38]() |

**Sources:** [Dockerfile:4-44]()

---

## Cleanup Strategy

After all installations complete, the Dockerfile performs cleanup to reduce final image size:

```dockerfile
RUN apt-get -y autoremove && apt-get clean && apt-get autoclean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
```

This command removes automatically installed packages no longer needed and clears downloaded package files and temporary directories.

**Sources:** [Dockerfile:53]()

---

## Summary Table

| Aspect | Configuration |
|--------|--------------|
| **Base Image** | Ubuntu 20.04 |
| **Working Directory** | `/ccxt` |
| **Node.js** | Version 20.x via NodeSource |
| **Python** | Version 3.x with editable install |
| **PHP** | Version 8.1 with required extensions |
| **.NET** | SDK 7.0 via official installer |
| **Go** | Version 1.20+ via official tarball |
| **Java** | Version 21+ with Gradle build system |
| **Image Optimization** | US mirror + aggressive cleanup |

**Sources:** [Dockerfile:1-53](), [wiki/Install.md:164-172](), [package.json:37-97]()

---

# Page: Getting Started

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

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page provides practical code examples for using CCXT to interact with cryptocurrency exchanges. These examples demonstrate the core patterns for instantiating exchange objects, fetching market data, and executing trades across all supported programming languages.

**Scope**: This document covers basic usage patterns for immediate practical use. For detailed authentication configuration, see [Authentication](#3.2). For concurrent/asynchronous programming patterns, see [Asynchronous Programming](#3.3). For comprehensive API method documentation, see [API Reference](#4).

---

## Exchange Instantiation and Initialization

All CCXT operations begin by creating an exchange instance. The library supports both manual instantiation (using a specific exchange class) and dynamic instantiation (using the exchange ID string).

### Basic Instantiation Flow

```mermaid
graph LR
    UserCode["User Code"]
    ImportCCXT["Import ccxt Library"]
    InstantiateExchange["Instantiate Exchange Object<br/>(e.g., new ccxt.binance())"]
    ConfigOptions["Configure Options<br/>(apiKey, secret, timeout, etc.)"]
    LoadMarkets["Call loadMarkets()"]
    ReadyToUse["Exchange Ready for API Calls"]
    
    UserCode --> ImportCCXT
    ImportCCXT --> InstantiateExchange
    InstantiateExchange --> ConfigOptions
    ConfigOptions --> LoadMarkets
    LoadMarkets --> ReadyToUse
```

Sources: [README.md:498-538](), [js/ccxt.js:50-53]()

---

### JavaScript/TypeScript Examples

**Manual Instantiation:**
```javascript
const ccxt = require('ccxt');

// Create exchange instance
let kraken = new ccxt.kraken();
let bitfinex = new ccxt.bitfinex({ verbose: true });

// With API credentials
let binance = new ccxt.binance({
    apiKey: 'YOUR_PUBLIC_API_KEY',
    secret: 'YOUR_SECRET_PRIVATE_KEY',
    timeout: 30000,
    enableRateLimit: true,
});

// Load markets before trading
await binance.loadMarkets();
console.log(binance.symbols);  // Array of available trading pairs
```

**Dynamic Instantiation:**
```javascript
const exchangeId = 'binance';
const exchangeClass = ccxt[exchangeId];
const exchange = new exchangeClass({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET',
    'enableRateLimit': true,
});
```

Sources: [README.md:498-516](), [js/ccxt.js:50-53](), [js/src/base/Exchange.js:61-112]()

---

### Python Examples (Synchronous)

**Manual Instantiation:**
```python
import ccxt

# Create exchange instance
hitbtc = ccxt.hitbtc({'verbose': True})
bitmex = ccxt.bitmex()

# With API credentials
kraken = ccxt.kraken({
    'apiKey': 'YOUR_PUBLIC_API_KEY',
    'secret': 'YOUR_SECRET_PRIVATE_KEY',
    'timeout': 30000,
    'enableRateLimit': True,
})

# Load markets before trading
kraken_markets = kraken.load_markets()
print(kraken.symbols)  # List of available trading pairs
```

**Dynamic Instantiation:**
```python
exchange_id = 'binance'
exchange_class = getattr(ccxt, exchange_id)
exchange = exchange_class({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET',
    'enableRateLimit': True,
})
```

Sources: [README.md:545-570](), [python/ccxt/bybit.py:32-35]()

---

### Python Examples (Asynchronous)

```python
import ccxt.async_support as ccxt
import asyncio

async def main():
    exchange = ccxt.binance({
        'apiKey': 'YOUR_API_KEY',
        'secret': 'YOUR_SECRET',
        'enableRateLimit': True,
    })
    
    try:
        await exchange.load_markets()
        ticker = await exchange.fetch_ticker('BTC/USDT')
        print(ticker)
    finally:
        await exchange.close()

asyncio.run(main())
```

Sources: [python/ccxt/async_support/bybit.py:33-36]()

---

### PHP Examples

**Manual Instantiation:**
```php
include 'ccxt.php';

// Create exchange instance
$poloniex = new \ccxt\poloniex();
$bittrex = new \ccxt\bittrex(array('verbose' => true));

// With API credentials
$zaif = new \ccxt\zaif(array(
    'apiKey' => 'YOUR_PUBLIC_API_KEY',
    'secret' => 'YOUR_SECRET_PRIVATE_KEY',
));

// Load markets before trading
$poloniex_markets = $poloniex->load_markets();
var_dump($poloniex->symbols);  // Array of available trading pairs
```

**Dynamic Instantiation:**
```php
$exchange_id = 'binance';
$exchange_class = "\\ccxt\\$exchange_id";
$exchange = new $exchange_class(array(
    'apiKey' => 'YOUR_API_KEY',
    'secret' => 'YOUR_SECRET',
    'timeout' => 30000,
    'enableRateLimit' => true,
));
```

Sources: [README.md:598-621]()

---

## Common Instantiation Options

The following table lists key configuration options available during exchange instantiation:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `apiKey` | string | Your API public key | `undefined` |
| `secret` | string | Your API secret key | `undefined` |
| `password` | string | Some exchanges require a password/passphrase | `undefined` |
| `uid` | string | Some exchanges require a user ID | `undefined` |
| `timeout` | integer | Request timeout in milliseconds | `10000` |
| `enableRateLimit` | boolean | Enable built-in rate limiter | `false` |
| `rateLimit` | integer | Rate limit delay in milliseconds | Varies by exchange |
| `verbose` | boolean | Enable verbose logging for debugging | `false` |
| `urls` | object | Override API endpoint URLs | Exchange defaults |
| `options` | object | Exchange-specific options | `{}` |

**Important**: Always set `enableRateLimit: true` to avoid exceeding exchange API limits. For production use, see [Rate Limiting and Throttling](#5.3) for detailed configuration.

Sources: [js/src/base/Exchange.js:61-112](), [README.md:504-516]()

---

## Fetching Public Market Data

Public API methods do not require authentication and can be called immediately after instantiating an exchange object. These methods provide access to market data, tickers, order books, and trade history.

### Public API Method Workflow

```mermaid
graph TB
    ExchangeObject["Exchange Object<br/>(e.g., binance)"]
    LoadMarkets["loadMarkets()<br/>load_markets()"]
    MarketsLoaded["Markets Cached in<br/>exchange.markets"]
    
    FetchTicker["fetchTicker(symbol)<br/>fetch_ticker(symbol)"]
    FetchOrderBook["fetchOrderBook(symbol)<br/>fetch_order_book(symbol)"]
    FetchTrades["fetchTrades(symbol)<br/>fetch_trades(symbol)"]
    FetchOHLCV["fetchOHLCV(symbol, timeframe)<br/>fetch_ohlcv(symbol, timeframe)"]
    
    UnifiedData["Unified Data Structures:<br/>Ticker, OrderBook, Trade, OHLCV"]
    
    ExchangeObject --> LoadMarkets
    LoadMarkets --> MarketsLoaded
    MarketsLoaded --> FetchTicker
    MarketsLoaded --> FetchOrderBook
    MarketsLoaded --> FetchTrades
    MarketsLoaded --> FetchOHLCV
    
    FetchTicker --> UnifiedData
    FetchOrderBook --> UnifiedData
    FetchTrades --> UnifiedData
    FetchOHLCV --> UnifiedData
```

Sources: [wiki/Manual.md:14-28](), [README.md:518-524]()

---

### Loading Markets

The `loadMarkets()` method fetches and caches all available markets (trading pairs) from the exchange:

**JavaScript:**
```javascript
const exchange = new ccxt.binance();
const markets = await exchange.loadMarkets();
console.log(exchange.symbols);  // ['BTC/USDT', 'ETH/USDT', ...]
console.log(exchange.markets['BTC/USDT']);  // Market object with details
```

**Python:**
```python
exchange = ccxt.binance()
markets = exchange.load_markets()
print(exchange.symbols)  # ['BTC/USDT', 'ETH/USDT', ...]
print(exchange.markets['BTC/USDT'])  # Market object with details
```

Sources: [README.md:518-520](), [wiki/Manual.md:17-17]()

---

### Fetching Ticker Data

The `fetchTicker()` method retrieves current price information for a trading pair:

**JavaScript:**
```javascript
const ticker = await exchange.fetchTicker('BTC/USDT');
console.log(ticker);
```

**Python:**
```python
ticker = exchange.fetch_ticker('BTC/USDT')
print(ticker)
```

Sources: [wiki/Manual.md:20-20](), [README.md:523]()

---

### Fetching Order Book Data

The `fetchOrderBook()` method retrieves the current order book (bids and asks) for a trading pair:

**JavaScript:**
```javascript
const orderbook = await exchange.fetchOrderBook('BTC/USDT');
console.log(orderbook);
```

Sources: [wiki/Manual.md:22-22](), [README.md:522]()

---

### Fetching OHLCV (Candlestick) Data

The `fetchOHLCV()` method retrieves historical candlestick data for charting:

**JavaScript:**
```javascript
// Fetch 1-hour candles
const ohlcv = await exchange.fetchOHLCV('BTC/USDT', '1h');
console.log(ohlcv[0]);
// [
//   1634567890000,  // timestamp
//   64000,          // open
//   64500,          // high
//   63800,          // low
//   64200,          // close
//   123.45          // volume
// ]
```

Sources: [wiki/Manual.md:23-23](), [js/ccxt.d.ts:6-6]()

---

## Trading with Private API Methods

Private API methods require authentication and allow you to query account information, manage balances, place orders, and execute trades.

### Private API Authentication Flow

```mermaid
graph TB
    UserCredentials["User Provides:<br/>apiKey, secret, password"]
    InstantiateWithAuth["Instantiate Exchange<br/>with Credentials"]
    SignRequest["Exchange.sign()<br/>Signs HTTP Request"]
    HTTPClient["HTTP Client<br/>(Node/Python/PHP/etc)"]
    ExchangeAPI["Exchange API Server"]
    ParseResponse["Parse Response<br/>Handle Errors"]
    UnifiedStructure["Return Unified Structure:<br/>Balance, Order, Trade, etc."]
    
    UserCredentials --> InstantiateWithAuth
    InstantiateWithAuth --> SignRequest
    SignRequest --> HTTPClient
    HTTPClient --> ExchangeAPI
    ExchangeAPI --> ParseResponse
    ParseResponse --> UnifiedStructure
```

Sources: [wiki/Manual.md:53-53](), [js/src/base/Exchange.js:21-21]()

---

### Fetching Account Balance

The `fetchBalance()` method retrieves your account balances across all currencies:

**JavaScript:**
```javascript
const balance = await exchange.fetchBalance();
console.log(balance['BTC'].free);  // 1.5 - available to trade
```

Sources: [wiki/Manual.md:17-17](), [README.md:526]()

---

### Creating Orders

CCXT provides unified methods for creating market and limit orders:

**JavaScript:**
```javascript
// Market buy
const marketOrder = await exchange.createMarketBuyOrder('BTC/USDT', 1);

// Limit sell
const limitOrder = await exchange.createLimitSellOrder('BTC/USDT', 1, 65000);
```

Sources: [wiki/Manual.md:18-18](), [README.md:528-532]()

---

### Canceling Orders

The `cancelOrder()` method cancels an open order:

**JavaScript:**
```javascript
// Cancel by order ID and symbol
const result = await exchange.cancelOrder('12346', 'BTC/USDT');
```

Sources: [wiki/Manual.md:19-19](), [wiki/baseSpec.md:135-138]()

---

## Common Patterns and Best Practices

### Trading Pair Symbol Format

CCXT uses a unified symbol format: `BASE/QUOTE` (e.g., `BTC/USDT`, `ETH/BTC`).

```mermaid
graph LR
    Symbol["Symbol: 'BTC/USDT'"]
    Base["Base Currency: 'BTC'<br/>(what you buy/sell)"]
    Quote["Quote Currency: 'USDT'<br/>(what you pay with)"]
    
    Symbol --> Base
    Symbol --> Quote
```

Sources: [README.md:458-465]()

---

### Error Handling

Always wrap API calls in try-catch blocks to handle exchange exceptions:

**JavaScript:**
```javascript
try {
    const balance = await exchange.fetchBalance();
} catch (error) {
    if (error instanceof ccxt.NetworkError) {
        console.log('Network error:', error.message);
    } else if (error instanceof ccxt.ExchangeError) {
        console.log('Exchange error:', error.message);
    }
}
```

Sources: [js/src/base/errors.js:21-21](), [python/ccxt/base/errors.py:10-27]()

---

### Checking Exchange Capabilities

Before calling a method, verify the exchange supports it using the `has` property:

```javascript
if (exchange.has['fetchOHLCV']) {
    const candles = await exchange.fetchOHLCV('BTC/USDT', '1h');
}
```

Sources: [python/ccxt/bybit.py:46-160](), [js/src/base/Exchange.js:126-126]()

---

## Method Naming Conventions

CCXT supports both camelCase (JavaScript/TypeScript/Java) and snake_case (Python/PHP) naming:

| Unified Method | JavaScript/TypeScript | Python |
|----------------|----------------------|--------|
| Fetch Ticker | `fetchTicker()` | `fetch_ticker()` |
| Fetch Balance | `fetchBalance()` | `fetch_balance()` |
| Create Order | `createOrder()` | `create_order()` |
| Cancel Order | `cancelOrder()` | `cancel_order()` |

Sources: [README.md:518-591](), [python/ccxt/bybit.py:46-160]()

---

# Page: Authentication

# Authentication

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



This document explains how CCXT handles authentication when making private API calls to cryptocurrency exchanges. Private API calls include operations like fetching account balance, placing orders, canceling orders, and withdrawing funds.

For information about how requests are signed and secured at a lower level, see [Market ID vs Symbol Conversion](#5.4). For details about error handling when authentication fails, see [Error Handling](#4.5).

---

## Overview

Authentication in CCXT is managed through the `BaseExchange` class, which defines a standard set of credential properties that exchanges can use. Each exchange implementation specifies which credentials are required and implements a `sign()` method that adds authentication information (headers, signatures, timestamps, etc.) to outgoing API requests.

The authentication process happens transparently - users provide credentials when instantiating an exchange, and CCXT automatically signs all private API requests.

**Key Components:**
- **Credential Properties**: Standard properties (`apiKey`, `secret`, `uid`, etc.) defined on exchange instances [ts/src/base/Exchange.ts:218-226]().
- **Required Credentials Check**: Validation that ensures necessary credentials are provided before making authenticated requests [ts/src/base/Exchange.ts:2890-2906]().
- **Request Signing**: Exchange-specific logic that adds authentication data to HTTP requests [ts/src/base/Exchange.ts:3627-3642]().
- **Authentication Mechanisms**: Various cryptographic methods (HMAC, RSA, EdDSA, Keccak) used by different exchanges [ts/src/base/Exchange.ts:3-12]().

**Sources:** [ts/src/base/Exchange.ts:3-226](), [ts/src/base/Exchange.ts:2890-3642]()

---

## Credential Types

CCXT supports multiple credential types to accommodate the authentication requirements of different exchanges.

```mermaid
graph TB
    [BaseExchange] --> [apiKey]
    [BaseExchange] --> [secret]
    [BaseExchange] --> [uid]
    [BaseExchange] --> [login]
    [BaseExchange] --> [password]
    [BaseExchange] --> [privateKey]
    [BaseExchange] --> [walletAddress]
    [BaseExchange] --> [token]
    [BaseExchange] --> [accountId]

    subgraph "Code Entity Space: BaseExchange Properties"
        [BaseExchange]
        [apiKey]
        [secret]
        [uid]
        [login]
        [password]
        [privateKey]
        [walletAddress]
        [token]
        [accountId]
    end
```

**Sources:** [ts/src/base/Exchange.ts:218-226](), [php/Exchange.php:218-226](), [python/ccxt/base/exchange.py:218-226]()

### Common Credential Combinations

| Credential Type | Purpose | Code Reference |
|----------------|---------|----------------|
| `apiKey` + `secret` | Standard API authentication | [ts/src/base/Exchange.ts:218-219]() |
| `apiKey` + `secret` + `password` | Additional passphrase for signing (e.g., OKX) | [ts/src/base/Exchange.ts:220]() |
| `apiKey` + `secret` + `uid` | User identifier required (e.g., CEX.IO) | [ts/src/base/Exchange.ts:221]() |
| `privateKey` + `walletAddress` | Wallet-based authentication for DEXs | [ts/src/base/Exchange.ts:224-225]() |
| `token` | Bearer token for specific institutional APIs | [ts/src/base/Exchange.ts:226]() |

---

## Setting Credentials

Credentials can be set via constructor options or by direct property assignment.

### 1. Constructor Parameters

```javascript
// JavaScript/TypeScript
const exchange = new ccxt.binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET'
});
```

### 2. Property Assignment

```python
# Python
exchange = ccxt.binance()
exchange.api_key = 'YOUR_API_KEY'
exchange.secret = 'YOUR_SECRET'
```

**Sources:** [ts/src/base/Exchange.ts:61-335](), [python/ccxt/base/exchange.py:218-226]()

---

## Required Credentials Configuration

Each exchange declares which credentials are required via the `requiredCredentials` property.

```mermaid
graph LR
    subgraph "Exchange Implementation"
        [describe] -- "defines" --> [requiredCredentials]
    end
    
    subgraph "Base Exchange Logic"
        [checkRequiredCredentials] -- "validates" --> [requiredCredentials]
        [sign] -- "calls" --> [checkRequiredCredentials]
    end
    
    subgraph "Validation Flags"
        [apiKey: true]
        [secret: true]
        [password: false]
    end
```

**Sources:** [ts/src/base/Exchange.ts:2890-2906](), [php/Exchange.php:2890-2906]()

---

## Authentication Flow

The following diagram illustrates the complete authentication flow when making a private API request:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Exchange as "Exchange Instance"
    participant Base as "BaseExchange Class"
    participant Check as "checkRequiredCredentials()"
    participant Sign as "sign() Method"
    participant Crypto as "Cryptographic Functions"
    
    User->>Exchange: createOrder(...)
    Exchange->>Base: Process request
    Base->>Check: Validate credentials present
    
    alt Missing Required Credentials
        Check-->>User: throw AuthenticationError
    end
    
    Base->>Sign: sign(path, api, method, params)
    
    Sign->>Crypto: Create signature (HMAC/RSA/EdDSA)
    Crypto-->>Sign: Signature string
    
    Sign-->>Base: Signed request (url, headers, body)
    Base->>Exchange: Execute HTTP request
```

**Sources:** [ts/src/base/Exchange.ts:2890-2906](), [ts/src/base/Exchange.ts:3627-3642]()

---

## The sign() Method

Every exchange implementation must override the `sign()` method. This method is responsible for generating nonces, timestamps, and cryptographic signatures.

### Implementation Pattern

```typescript
// Base class signature
sign (path: string, api: string = 'public', method: string = 'GET', params: any = {}, headers: any = undefined, body: any = undefined): any
```

Exchanges typically implement this logic:
1.  Check if the `api` type is `'private'`.
2.  Call `this.checkRequiredCredentials()`.
3.  Generate a `nonce` or `timestamp` using `this.nonce()` or `this.milliseconds()`.
4.  Construct the payload string (concatenation of path, method, body, etc.).
5.  Apply the cryptographic function (e.g., `this.hmac()`).
6.  Inject results into `headers` or `params`.

**Sources:** [ts/src/base/Exchange.ts:3627-3642](), [js/src/base/Exchange.js:3627-3642]()

---

## Common Authentication Mechanisms

### HMAC (Hash-based Message Authentication Code)
The most common method. CCXT provides a unified `hmac()` wrapper that abstracts underlying libraries like `noble-hashes` or Python's `hmac` module.

```typescript
// Internal usage in exchange implementations
const signature = this.hmac (this.encode (payload), this.encode (this.secret), sha256);
```

**Sources:** [ts/src/base/Exchange.ts:102](), [python/ccxt/base/exchange.py:74]()

### RSA and EdDSA
For exchanges requiring asymmetric keys (like Bybit or DEXs), CCXT uses `cryptography` in Python and `noble` libraries in JS/TS.

| Method | JS/TS Dependency | Python Dependency |
|--------|------------------|-------------------|
| **RSA** | `ethers` | `cryptography.hazmat` |
| **EdDSA** | `@noble/curves/secp256k1` | `cryptography.hazmat` |
| **Keccak** | `@noble/hashes/sha3` | `kornrunner\Keccak` (PHP) |

**Sources:** [ts/src/base/Exchange.ts:3-8](), [python/ccxt/base/exchange.py:41-45](), [php/Exchange.php:34]()

---

## Authentication Errors

When authentication fails, CCXT maps exchange-specific error codes to a unified exception hierarchy defined in `errors.ts`.

| CCXT Error | Common Cause |
|------------|--------------|
| `AuthenticationError` | Invalid `apiKey` or `secret` |
| `PermissionDenied` | API key lacks "Trade" or "Withdraw" permissions |
| `InvalidNonce` | Local clock is out of sync with exchange server |
| `AccountSuspended` | User account is frozen or disabled |

**Sources:** [ts/src/base/errors.ts:17-36](), [python/ccxt/base/errors.py:11-29]()

---

## Security Best Practices

1.  **Environment Variables**: Do not hardcode keys. Use `process.env` (JS) or `os.environ` (Python).
2.  **IP Whitelisting**: Configure your API keys on the exchange to only allow requests from your server's IP.
3.  **Sandbox Mode**: Use `exchange.setSandboxMode(true)` for testing without real funds [ts/src/base/Exchange.ts:62]().
4.  **Rate Limiting**: Ensure `enableRateLimit: true` is set to avoid IP bans during authenticated polling [python/ccxt/base/exchange.py:122]().

**Sources:** [ts/src/base/Exchange.ts:62](), [python/ccxt/base/exchange.py:122]()

---

# Page: Asynchronous Programming

# Asynchronous Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [php/Exchange.php](php/Exchange.php)
- [php/async/Exchange.php](php/async/Exchange.php)
- [php/pro/ClientTrait.php](php/pro/ClientTrait.php)
- [php/pro/base/functions.php](php/pro/base/functions.php)
- [python/README.md](python/README.md)
- [python/ccxt/__init__.py](python/ccxt/__init__.py)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/__init__.py](python/ccxt/async_support/__init__.py)
- [python/ccxt/async_support/base/exchange.py](python/ccxt/async_support/base/exchange.py)
- [python/ccxt/async_support/base/ws/functions.py](python/ccxt/async_support/base/ws/functions.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/base/exchange.py](python/ccxt/base/exchange.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/__init__.py](python/ccxt/pro/__init__.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)
- [python/ccxt/test/exchange/sync/test_fetch_tickers.py](python/ccxt/test/exchange/sync/test_fetch_tickers.py)
- [python/package.json](python/package.json)
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)

</details>



## Purpose and Scope

This page documents asynchronous programming patterns and practices in CCXT across all supported languages. It covers how to use `async/await` syntax for non-blocking I/O operations, enabling concurrent execution of multiple API requests to cryptocurrency exchanges. For general API usage patterns, see [Basic Usage Examples](#3.1). For WebSocket streaming (CCXT Pro), see [Real-time Data Streaming](#7.2).

---

## Overview

CCXT supports both synchronous and asynchronous execution models. Asynchronous programming allows multiple exchange API requests to execute concurrently without blocking the main thread, significantly improving performance when fetching data from multiple exchanges or making multiple requests to a single exchange.

The key benefits of asynchronous execution in CCXT include:

- **Concurrent requests**: Execute multiple API calls simultaneously.
- **Non-blocking I/O**: Application remains responsive during network operations.
- **Better performance**: Reduced total execution time when making multiple requests.
- **Efficient rate limiting**: Better utilization of exchange rate limits through internal throttlers.

**Architecture Diagram: Sync vs Async Execution Models**

```mermaid
graph TB
    subgraph "Synchronous Execution"
        SyncApp["User Application"]
        SyncEx1["Exchange Class<br/>Synchronous"]
        SyncAPI1["Exchange API<br/>Request 1"]
        SyncAPI2["Exchange API<br/>Request 2"]
        SyncAPI3["Exchange API<br/>Request 3"]
        
        SyncApp -->|"fetchTicker()"| SyncEx1
        SyncEx1 -->|"HTTP Request"| SyncAPI1
        SyncAPI1 -->|"Response"| SyncEx1
        SyncEx1 -->|"HTTP Request"| SyncAPI2
        SyncAPI2 -->|"Response"| SyncEx1
        SyncEx1 -->|"HTTP Request"| SyncAPI3
        SyncAPI3 -->|"Response"| SyncEx1
        SyncEx1 -->|"Results"| SyncApp
    end
    
    subgraph "Asynchronous Execution"
        AsyncApp["User Application"]
        AsyncEx1["Exchange Class<br/>Asynchronous"]
        AsyncAPI1["Exchange API<br/>Request 1"]
        AsyncAPI2["Exchange API<br/>Request 2"]
        AsyncAPI3["Exchange API<br/>Request 3"]
        
        AsyncApp -->|"await fetchTicker()"| AsyncEx1
        AsyncEx1 -->|"HTTP Request"| AsyncAPI1
        AsyncEx1 -->|"HTTP Request"| AsyncAPI2
        AsyncEx1 -->|"HTTP Request"| AsyncAPI3
        AsyncAPI1 -->|"Response"| AsyncEx1
        AsyncAPI2-->>AsyncEx1: "Response"
        AsyncAPI3-->>AsyncEx1: "Response"
        AsyncEx1 -->|"Results"| AsyncApp
    end
    
    Note1["Sequential<br/>Total Time = T1 + T2 + T3"]
    Note2["Concurrent<br/>Total Time ≈ max(T1, T2, T3)"]
    
    SyncAPI3 -.-> Note1
    AsyncAPI3 -.-> Note2
```

Sources: [ts/src/base/Exchange.ts:1-162](), [python/ccxt/base/exchange.py:112-225](), [php/Exchange.php:64-220]()

---

## Language-Specific Async Implementations

### JavaScript/TypeScript

JavaScript/TypeScript has native `async/await` support. All CCXT exchange methods that perform network I/O are asynchronous by default and return Promises.

**Key points:**
- All exchange methods are async and must be awaited.
- Uses native JavaScript Promises.
- The `Exchange` class in `ts/src/base/Exchange.ts` provides the base logic for all transpiled exchanges [ts/src/base/Exchange.ts:1-162]().
- Uses a `Throttler` to manage rate limits asynchronously [ts/src/base/Exchange.ts:74-74]().

**Basic async example:**

```javascript
import { binance } from 'ccxt';

const exchange = new binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET'
});

// All methods return promises
const ticker = await exchange.fetchTicker('BTC/USDT');
```

Sources: [ts/src/base/Exchange.ts:1-162](), [python/package.json:90-97]()

---

### Python

Python CCXT provides two separate implementations:
1. **Synchronous**: `import ccxt` - blocking I/O operations defined in `python/ccxt/base/exchange.py` [python/ccxt/base/exchange.py:112-112]().
2. **Asynchronous**: `import ccxt.async_support as ccxt` - non-blocking I/O with `asyncio` defined in `python/ccxt/async_support/base/exchange.py` [python/ccxt/async_support/base/exchange.py:60-60]().

**Python Async Module Structure**

```mermaid
graph LR
    subgraph "Python Package Structure"
        CCXTRoot["ccxt/"]
        SyncBase["base/exchange.py"]
        AsyncBase["async_support/base/exchange.py"]
        
        SyncExchanges["Synchronous Exchanges<br/>binance.py<br/>okx.py"]
        AsyncExchanges["async_support/<br/>Async Exchanges<br/>binance.py<br/>okx.py"]
        
        CCXTRoot --> SyncBase
        CCXTRoot --> AsyncBase
        SyncBase -.-> SyncExchanges
        AsyncBase -.-> AsyncExchanges
    end
    
    UserSync["User: import ccxt"]
    UserAsync["User: import ccxt.async_support"]
    
    UserSync -->|"Uses"| SyncExchanges
    UserAsync -->|"Uses"| AsyncExchanges
```

**Key differences:**
- Async version requires Python 3.7.0+.
- Async exchanges extend the synchronous `BaseExchange` but override I/O methods [python/ccxt/async_support/base/exchange.py:60-60]().
- Exchange objects must be closed after use with `await exchange.close()` to release the `aiohttp` session [python/ccxt/async_support/base/exchange.py:140-158]().
- Uses `asyncio.gather` for concurrent operations [python/ccxt/test/exchange/sync/test_fetch_tickers.py:27-27]().

Sources: [python/ccxt/async_support/base/exchange.py:60-158](), [python/ccxt/base/exchange.py:112-225](), [python/ccxt/async_support/okx.py:41-41]()

---

### PHP

PHP supports asynchronous operations in PHP 8.1+ using [ReactPHP](https://reactphp.org/).

**Key points:**
- The async implementation resides in the `ccxt\async` namespace [php/async/Exchange.php:4]().
- Uses `React\Async\async` to wrap transport methods [php/async/Exchange.php:154-157]().
- Requires explicit closing of resources via `$exchange->close()` [php/async/Exchange.php:100-118]().
- The `BaseExchange` in `php/async/Exchange.php` uses `React\Http\Browser` for non-blocking requests [php/async/Exchange.php:80-83]().

Sources: [php/async/Exchange.php:4-157](), [php/Exchange.php:64-220]()

---

### C# and Go

- **C#**: Uses native `async/await` and returns `Task<T>`. Method names are capitalized in the transpiled code [cs/ccxt/base/Exchange.cs:4-4]().
- **Go**: Uses goroutines for concurrency. The Go implementation provides an `Exchange` interface in `go/v4/exchange_interface.go` [go/v4/exchange_interface.go:1-1]().

---

## Common Async Patterns

### Concurrent Data Fetching

When fetching data from multiple exchanges or multiple symbols, `asyncio.gather` (Python) or `Promise.all` (JS) is preferred.

**Sequence Diagram: Concurrent Multi-Exchange Requests**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ex1 as "Binance Exchange"
    participant Ex2 as "OKX Exchange"
    participant API1 as "Binance API"
    participant API2 as "OKX API"
    
    App->>Ex1: await fetchTicker('BTC/USDT')
    App->>Ex2: await fetchTicker('BTC/USDT')
    
    Ex1->>API1: HTTP Request (aiohttp/fetch)
    Ex2->>API2: HTTP Request (aiohttp/fetch)
    
    Note over API1,API2: Requests execute concurrently
    
    API1-->>Ex1: Response
    Ex1-->>App: Ticker Data
    
    API2-->>Ex2: Response
    Ex2-->>App: Ticker Data
```

Sources: [python/ccxt/test/exchange/sync/test_fetch_tickers.py:25-29](), [python/ccxt/async_support/base/exchange.py:132-139]()

---

### Error Handling in Async Context

CCXT defines a hierarchy of exceptions in `ccxt.base.errors` (Python) and `base/errors.js` (JS) [python/ccxt/base/errors.py:1-29](), [ts/src/base/errors.ts:16-36]().

**Common Errors:**
- `NetworkError`: Issues with connectivity [python/ccxt/base/errors.py:12-12]().
- `ExchangeError`: Errors returned by the exchange API [python/ccxt/base/errors.py:11-11]().
- `RequestTimeout`: Request exceeded the configured `timeout` [python/ccxt/base/errors.py:16-16]().

Sources: [python/ccxt/base/errors.py:11-29](), [ts/src/base/errors.ts:16-36]()

---

## Internal Components

### The Throttler

The `Throttler` class (or `tokenBucket` logic) ensures that async requests do not violate exchange rate limits.

| Language | Entity Name | File |
| --- | --- | --- |
| JavaScript | `Throttler` | `ts/src/base/functions.js` (imported in [ts/src/base/Exchange.ts:74-74]()) |
| Python | `Throttler` | `python/ccxt/async_support/base/throttler.py` (imported in [python/ccxt/async_support/base/exchange.py:22-22]()) |
| PHP | `Throttler` | `php/async/Exchange.php` [php/async/Exchange.php:59-59]() |

### Session Management (Python)

In Python, the `BaseExchange` manages an `aiohttp.ClientSession` [python/ccxt/async_support/base/exchange.py:132-139](). If not provided in the constructor, the exchange creates its own session, which **must** be closed to prevent memory leaks and unclosed connection warnings [python/ccxt/async_support/base/exchange.py:99-101]().

Sources: [python/ccxt/async_support/base/exchange.py:72-158](), [php/async/Exchange.php:73-83]()

---

## Best Practices

1. **Explicit Closing**: In Python and PHP Async, always call `await exchange.close()` or `$exchange->close()` [python/ccxt/async_support/base/exchange.py:140-140](), [php/async/Exchange.php:100-100]().
2. **Context Managers**: In Python, use `async with` to ensure the exchange is closed automatically [python/ccxt/async_support/base/exchange.py:104-109]().
3. **Rate Limit Awareness**: Set `enableRateLimit: true` in the constructor to allow the internal throttler to manage request timing [python/ccxt/base/exchange.py:122-122]().

Sources: [python/ccxt/async_support/base/exchange.py:104-140](), [python/ccxt/base/exchange.py:122-122]()

---

# Page: API Reference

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

# Page: Public API Methods

# Public API Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This document covers **public API methods** in CCXT—methods that retrieve market data and public information from cryptocurrency exchanges without requiring authentication or API keys. These methods provide access to market prices, order books, trade history, exchange metadata, and other publicly available information.

For authenticated trading operations such as creating orders, checking balances, or managing positions, see [Private API Methods](#4.2). For custom exchange-specific endpoints not covered by the unified API, see [Custom Exchange API](#4.3). For detailed information about the data structures returned by these methods, see [Data Structures](#4.4).

---

## Overview

Public API methods allow unrestricted access to exchange data without user accounts or credentials. All exchanges in CCXT implement a standardized set of public methods with consistent signatures and return structures across JavaScript, TypeScript, Python, PHP, C#, Go, and Java.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **No Authentication** | Public methods do not require `apiKey` or `secret` configuration. |
| **Unified Interface** | Same method names and signatures across all exchanges (e.g., `fetchTicker`). |
| **Normalized Responses** | Exchange-specific responses are parsed into standardized structures. |
| **Rate Limited** | Subject to exchange rate limits, managed by the internal `Throttler`. |
| **Language Support** | Available in JS/TS, Python, PHP, C#, Go, and Java via transpilation. |

Sources: [README.md:5-25](), [js/src/base/Exchange.js:33-35]()

---

## Public API Method Categories

```mermaid
graph TB
    subgraph "Public API Methods"
        MARKET["Market Metadata<br/>fetchMarkets()<br/>fetchCurrencies()<br/>fetchTradingFees()"]
        TICKER["Price Data<br/>fetchTicker()<br/>fetchTickers()<br/>fetchBidsAsks()"]
        BOOK["Order Books<br/>fetchOrderBook()<br/>fetchOrderBooks()<br/>fetchL2OrderBook()"]
        TRADES["Trade History<br/>fetchTrades()<br/>fetchRecentTrades()"]
        OHLCV["Candlestick Data<br/>fetchOHLCV()"]
        STATUS["Exchange Status<br/>fetchStatus()<br/>fetchTime()"]
    end
    
    subgraph "User Application"
        APP[Application Code]
    end
    
    subgraph "Exchange Response"
        RAW[Raw Exchange Data]
        PARSED[Normalized Structure]
    end
    
    APP -->|Call| MARKET
    APP -->|Call| TICKER
    APP -->|Call| BOOK
    APP -->|Call| TRADES
    APP -->|Call| OHLCV
    APP -->|Call| STATUS
    
    MARKET -->|HTTP Request| RAW
    TICKER -->|HTTP Request| RAW
    BOOK -->|HTTP Request| RAW
    TRADES -->|HTTP Request| RAW
    OHLCV -->|HTTP Request| RAW
    STATUS -->|HTTP Request| RAW
    
    RAW -->|Parse & Normalize| PARSED
    PARSED -->|Return| APP
```

**Diagram: Public API Method Categories and Data Flow**

Sources: [wiki/Manual.md:12-28](), [js/src/base/Exchange.js:115-118]()

---

## Core Public Methods

### Market Metadata Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `loadMarkets()` | Load and cache all available markets | `Dict[str, Market]` |
| `fetchMarkets()` | Fetch market definitions from exchange | `List[Market]` |
| `fetchCurrencies()` | Fetch currency/asset definitions | `Dict[str, Currency]` |
| `fetchTradingFees()` | Fetch trading fee structures | `Dict[str, Fee]` |

### Price and Ticker Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fetchTicker(symbol)` | Fetch 24hr ticker data for one market | `Ticker` |
| `fetchTickers(symbols?)` | Fetch tickers for multiple markets | `Dict[str, Ticker]` |
| `fetchBidsAsks(symbols?)` | Fetch best bid/ask for markets | `Dict[str, BidAsk]` |

### Order Book Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fetchOrderBook(symbol, limit?)` | Fetch order book for a market | `OrderBook` |
| `fetchL2OrderBook(symbol, limit?)` | Fetch level 2 order book | `OrderBook` |
| `fetchOrderBooks(symbols?, limit?)` | Fetch multiple order books | `Dict[str, OrderBook]` |

### Trade History Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fetchTrades(symbol, since?, limit?)` | Fetch recent public trades | `List[Trade]` |
| `fetchRecentTrades(symbol, limit?)` | Alias for `fetchTrades` | `List[Trade]` |

### OHLCV (Candlestick) Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fetchOHLCV(symbol, timeframe, since?, limit?)` | Fetch candlestick data | `List[OHLCV]` |

Sources: [wiki/Manual.md:17-25](), [js/ccxt.d.ts:6](), [ts/src/bybit.ts:102-129]()

---

## Method Signatures and Parameters

### Standard Parameter Types

Public API methods use consistent parameter patterns:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `symbol` | `string` | Unified CCXT symbol | `'BTC/USDT'` |
| `symbols` | `string[]` | Multiple symbols (optional) | `['BTC/USDT', 'ETH/USDT']` |
| `since` | `number` | Start time in milliseconds | `1609459200000` |
| `limit` | `number` | Maximum results to return | `100` |
| `params` | `object` | Exchange-specific parameters | `{'type': 'spot'}` |

### Symbol Parameter Requirements

**Critical Distinction**: CCXT uses **unified symbols** (e.g., `'BTC/USDT'`), not exchange-specific market IDs. The library automatically converts between unified symbols and exchange market IDs using the `market()` and `marketId()` methods.

```mermaid
graph LR
    subgraph "User Code"
        SYMBOL["Unified Symbol<br/>'BTC/USDT'"]
    end
    
    subgraph "CCXT Internal"
        MARKET["this.market(symbol)<br/>Returns Market object"]
        MARKETID["market['id']<br/>Exchange-specific ID"]
    end
    
    subgraph "Exchange API"
        REQUEST["HTTP Request<br/>marketId: 'BTCUSDT' (e.g. Binance)"]
    end
    
    subgraph "Response Processing"
        RAWID["Response contains<br/>exchange marketId"]
        SAFESYM["this.safeSymbol(marketId)<br/>Converts back to unified"]
        UNIFIED["Returns 'BTC/USDT'"]
    end
    
    SYMBOL --> MARKET
    MARKET --> MARKETID
    MARKETID --> REQUEST
    REQUEST --> RAWID
    RAWID --> SAFESYM
    SAFESYM --> UNIFIED
```

**Diagram: Symbol to Market ID Conversion Flow**

Sources: [js/src/base/Exchange.js:35](), [ts/src/bybit.ts:10]()

---

## Unified Symbol vs Exchange Market ID

### The Critical Distinction

CCXT maintains a strict separation between:
- **Unified symbols**: Standardized format (`'BASE/QUOTE'`) used in all CCXT method calls.
- **Market IDs**: Exchange-specific identifiers used in raw API requests.

### Available Conversion Methods in `BaseExchange`

| Method | Purpose | Returns |
|--------|---------|---------|
| `this.market(symbol)` | Get complete market structure | `Market` object with `id`, `baseId`, `quoteId`, etc. |
| `this.marketId(symbol)` | Get just the exchange market ID | `string` |
| `this.safeSymbol(marketId)` | Convert market ID back to unified symbol | `string` |

Sources: [js/src/base/Exchange.js:33-35](), [ts/src/bybit.ts:10]()

---

## Response Parsing with Safe Methods

### The Safe Method Family

CCXT provides a family of `safe*` methods in `js/src/base/functions.js` for parsing exchange responses safely across all languages. These methods handle missing keys and null values gracefully.

```mermaid
graph TB
    subgraph "Exchange Response"
        JSON["Raw JSON Response<br/>{<br/> 'price': '50000.5',<br/> 'volume': 123.456,<br/> 'timestamp': 1609459200,<br/> 'market_id': 'BTCUSDT'<br/>}"]
    end
    
    subgraph "Safe Method Parsing"
        SAFE_STR["safeString(obj, 'price')<br/>→ '50000.5'"]
        SAFE_NUM["safeNumber(obj, 'volume')<br/>→ 123.456"]
        SAFE_TS["safeTimestamp(obj, 'timestamp')<br/>→ 1609459200000"]
        SAFE_SYM["safeSymbol(obj['market_id'])<br/>→ 'BTC/USDT'"]
    end
    
    subgraph "Unified Structure"
        TICKER["Ticker {<br/> symbol: 'BTC/USDT',<br/> last: 50000.5,<br/> volume: 123.456,<br/> timestamp: 1609459200000<br/>}"]
    end
    
    JSON --> SAFE_STR
    JSON --> SAFE_NUM
    JSON --> SAFE_TS
    JSON --> SAFE_SYM
    
    SAFE_STR --> TICKER
    SAFE_NUM --> TICKER
    SAFE_TS --> TICKER
    SAFE_SYM --> TICKER
```

**Diagram: Response Parsing with Safe Methods**

### Safe Method Reference

| Method | Purpose | Type Conversion |
|--------|---------|----------------|
| `safeString(obj, key)` | Parse string values | Any → `string` |
| `safeFloat(obj, key)` | Parse numeric values | String/Number → `float` |
| `safeInteger(obj, key)` | Parse integers | String/Number → `int` |
| `safeTimestamp(obj, key)` | Parse UNIX timestamps | Seconds → Milliseconds |
| `safeValue(obj, key)` | Parse nested objects | Any → Original type |

Sources: [js/src/base/Exchange.js:33-35](), [dist/ccxt.browser.js:33-35]()

---

## Common Public API Methods

### fetchMarkets()

Fetches all trading markets/pairs available on the exchange with detailed metadata.

**Returns:** Array of `Market` objects containing `id`, `symbol`, `base`, `quote`, `precision`, and `limits`.

Sources: [ts/src/bybit.ts:102](), [ts/src/okx.ts:104]()

### fetchTicker(symbol)

Fetches 24-hour rolling ticker statistics for a specific market.

**Returns:** `Ticker` object containing `high`, `low`, `bid`, `ask`, `last`, `vwap`, and `baseVolume`.

Sources: [ts/src/bybit.ts:126](), [ts/src/okx.ts:133]()

### fetchOrderBook(symbol, limit?)

Fetches the current order book (bids and asks) for a market.

**Returns:** `OrderBook` object containing `bids` and `asks` arrays (sorted `[price, amount]`).

Sources: [ts/src/bybit.ts:115](), [ts/src/okx.ts:119]()

### fetchOHLCV(symbol, timeframe, since?, limit?)

Fetches candlestick (OHLCV) data for charting.

**Returns:** Array of arrays: `[[timestamp, open, high, low, close, volume], ...]`

Sources: [ts/src/bybit.ts:107](), [ts/src/okx.ts:110]()

---

## Precision and Number Formatting

CCXT uses the `Precise` class for string-based arithmetic to avoid floating-point precision issues common in financial applications.

### The Precise Class

Internal numeric operations use `Precise` for accurate calculations.

```javascript
import { Precise } from './src/base/Precise.js';

const price = '0.00000001';
const amount = '100';
const cost = Precise.stringMul(price, amount); // '0.00000100'
```

Sources: [js/src/base/Exchange.js:22](), [ts/src/bybit.ts:8](), [ts/src/okx.ts:7]()

---

## Rate Limiting

CCXT includes a built-in `Throttler` to manage exchange rate limits. This is configured in the `describe()` method of each exchange.

**Example Configuration (Bybit):**
```typescript
'rateLimit': 20, // 20ms between requests
```

Sources: [js/src/base/Exchange.js:33](), [ts/src/bybit.ts:26](), [ts/src/okx.ts:24]()

---

## Error Handling

Public API methods can throw various exceptions defined in `src/base/errors.ts`.

| Exception | Typical Cause |
|-----------|---------------|
| `BadSymbol` | Symbol doesn't exist on exchange. |
| `NetworkError` | Connection issues or exchange downtime. |
| `RateLimitExceeded` | Hit exchange request limits. |
| `RequestTimeout` | Exchange failed to respond in time. |

Sources: [js/src/base/Exchange.js:21](), [ts/src/bybit.ts:7](), [ts/src/okx.ts:6]()

---

## Summary

Public API methods provide the foundation for accessing market data across 100+ cryptocurrency exchanges:

- **No authentication required** - immediately usable without API keys.
- **Unified interface** - consistent method names across the library.
- **Standardized responses** - normalized data structures.
- **Built-in rate limiting** - automatic request throttling.
- **Safe parsing** - robust response handling with `safe*` functions.

Sources: [README.md:1-25](), [wiki/Manual.md:1-46]()

---

# Page: Private API Methods

# Private API Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This document covers the private (authenticated) API methods in CCXT that require API keys and operate on a user's account. These methods enable trading, account management, balance queries, order management, withdrawals, deposits, and other account-specific operations.

Private API methods differ from public API methods (covered in [Public API Methods](#4.1)) in that they require authentication credentials (`apiKey` and `secret`) obtained from the exchange. While public APIs provide read-only access to market data, private APIs allow modification of account state and execution of trades.

For information about the structure of returned data (orders, trades, balances), see [Data Structures](#4.4). For accessing exchange-specific endpoints beyond the unified API, see [Custom Exchange API](#4.3).

---

## Authentication Requirements

All private API methods require authentication credentials to be configured when instantiating an exchange object. The exchange uses these credentials to sign requests according to each exchange's authentication protocol (HMAC, RSA, ECDSA, JWT, etc.).

### Configuring API Credentials

**JavaScript:**
```javascript
const exchange = new ccxt.binance({
    'apiKey': 'YOUR_PUBLIC_API_KEY',
    'secret': 'YOUR_SECRET_PRIVATE_KEY'
})
```

**Python:**
```python
exchange = ccxt.binance({
    'apiKey': 'YOUR_PUBLIC_API_KEY',
    'secret': 'YOUR_SECRET_PRIVATE_KEY'
})
```

**PHP:**
```php
$exchange = new \ccxt\binance(array(
    'apiKey' => 'YOUR_PUBLIC_API_KEY',
    'secret' => 'YOUR_SECRET_PRIVATE_KEY'
));
```

### Authentication Process Flow

The authentication flow involves signing the request parameters using the exchange's specific signing logic (often HMAC-SHA256 or RSA).

Title: Authentication Signature Flow
```mermaid
sequenceDiagram
    participant U as "User_Code"
    participant E as "Exchange_Instance (e.g. bybit.ts)"
    participant B as "BaseExchange (Exchange.ts)"
    participant X as "Exchange_API_Endpoint"

    U->>E: "createOrder(symbol, type, side, amount)"
    E->>E: "Build request params"
    E->>B: "sign(path, api, method, params, headers, body)"
    Note over B: "Applies HMAC/RSA signature"
    B-->>E: "Signed Request (Headers/Body)"
    E->>X: "HTTP Request with Authentication"
    X-->>E: "JSON Response"
    E->>E: "parseOrder(response)"
    E-->>U: "Unified Order Object"
```

Sources: [wiki/Manual.md:354-366](), [ts/src/base/Exchange.ts:58-61](), [ts/src/bybit.ts:18-19]()

---

## Private API Method Categories

Private API methods are organized into several functional categories. The `BaseExchange` class [js/src/base/Exchange.js:58]() defines the base structure for all exchanges. The `has` property [ts/src/bybit.ts:30-144]() indicates which methods are supported by a specific exchange implementation like `bybit` or `okx`.

Title: Private API Method Hierarchy
```mermaid
graph TB
    subgraph "Private_API_Methods"
        ACC["Account_Information"]
        TRD["Trading_Operations"]
        HIS["History_Queries"]
        FUN["Funding_Operations"]
        POS["Position_Management"]
    end
    
    ACC --> BAL["fetchBalance"]
    ACC --> ACCS["fetchAccounts"]
    
    TRD --> CREATE["createOrder"]
    TRD --> CANCEL["cancelOrder"]
    TRD --> EDIT["editOrder"]
    
    HIS --> TRADES["fetchMyTrades"]
    HIS --> LEDGER["fetchLedger"]
    
    FUN --> DEP["fetchDeposits"]
    FUN --> WD["withdraw"]
    
    POS --> FPOS["fetchPositions"]
    POS --> CPOS["closePosition"]
```

Sources: [wiki/Manual.md:12-28](), [ts/src/bybit.ts:30-144](), [ts/src/okx.ts:27-150]()

---

## Account Information Methods

### fetchBalance

Retrieves the user's account balance. Returns a unified balance structure containing `free`, `used`, and `total` amounts. This is a primary private method supported by most exchanges like Bybit [ts/src/bybit.ts:63]() and OKX [ts/src/okx.ts:62]().

**Method Signature:**
```javascript
fetchBalance(params = {})
```

**Returns:** `Balances` structure (see [Data Structures](#4.4))

Sources: [wiki/Manual.md:17](), [ts/src/bybit.ts:63](), [ts/src/okx.ts:62]()

---

## Trading Methods

Trading methods enable order creation and management. CCXT provides both generic and convenience methods.

### createOrder

The primary method for placing orders. Most exchanges implement this via the unified API [ts/src/bybit.ts:48]().

**Method Signature:**
```javascript
createOrder(symbol, type, side, amount, price = undefined, params = {})
```

**Arguments:**
- `symbol`: Unified market symbol (e.g., `'BTC/USDT'`)
- `type`: Order type (`'market'` or `'limit'`)
- `side`: Order side (`'buy'` or `'sell'`)
- `amount`: Amount of base currency
- `price`: Price per unit (required for limit orders)
- `params`: Exchange-specific parameters (e.g., `stopLoss`, `takeProfit`)

**Example (Bybit):**
Bybit supports advanced order features like `createOrderWithTakeProfitAndStopLoss` [ts/src/bybit.ts:50]().

Sources: [wiki/Manual.md:18](), [ts/src/bybit.ts:48-50](), [ts/src/okx.ts:47-49]()

### Order Management Methods

#### cancelOrder

Cancels an open order by its ID. Supported by Bybit [ts/src/bybit.ts:40]() and OKX [ts/src/okx.ts:38]().

**Method Signature:**
```javascript
cancelOrder(id, symbol = undefined, params = {})
```

#### editOrder

Modifies an existing order. Support is indicated in the exchange's `has` property [ts/src/okx.ts:59]().

Sources: [ts/src/bybit.ts:40](), [ts/src/okx.ts:38](), [ts/src/okx.ts:59]()

---

## Order Query Methods

### fetchOpenOrders

Fetches currently active orders. Exchanges like Bybit [ts/src/bybit.ts:111]() and OKX [ts/src/okx.ts:115]() provide this functionality.

Title: Order State Transitions
```mermaid
stateDiagram-v2
    [*] --> "Open_State": "createOrder()"
    "Open_State" --> "Closed_State": "Fully Filled"
    "Open_State" --> "Canceled_State": "cancelOrder()"
    "Open_State" --> "Partially_Filled": "Partial Fill"
    "Partially_Filled" --> "Closed_State": "Remaining Filled"
    
    note right of "Open_State"
        "fetchOpenOrders()"
    end note
```

Sources: [wiki/Manual.md:21-23](), [ts/src/bybit.ts:111](), [ts/src/okx.ts:115]()

---

## Funding Operations

### fetchDepositAddress

Fetches the deposit address for a currency. Support varies; Bybit supports it [ts/src/bybit.ts:80](), while OKX supports it via network-specific methods [ts/src/okx.ts:80]().

### withdraw

Initiates a withdrawal to an external address. This is a critical private method [ts/src/bybit.ts:143]().

Sources: [ts/src/bybit.ts:80](), [ts/src/bybit.ts:143](), [ts/src/okx.ts:78]()

---

## Position Management (Derivatives)

For exchanges supporting `swap`, `future`, or `option` markets [ts/src/bybit.ts:34-36](), position management is essential.

### fetchPositions

Retrieves all open positions. Supported by Bybit [ts/src/bybit.ts:120]() and OKX [ts/src/okx.ts:126]().

**Method Signature:**
```javascript
fetchPositions(symbols = undefined, params = {})
```

Sources: [ts/src/bybit.ts:120](), [ts/src/okx.ts:126]()

---

## Method Availability

Availability of private methods is defined in the `has` property of each exchange class.

| Method | Bybit Support | OKX Support |
|--------|---------------|-------------|
| `fetchBalance` | `true` [ts/src/bybit.ts:63]() | `true` [ts/src/okx.ts:62]() |
| `createOrder` | `true` [ts/src/bybit.ts:48]() | `true` [ts/src/okx.ts:47]() |
| `cancelAllOrders` | `true` [ts/src/bybit.ts:38]() | `false` [ts/src/okx.ts:36]() |
| `fetchMyTrades` | `true` [ts/src/bybit.ts:106]() | `true` [ts/src/okx.ts:109]() |
| `transfer` | `true` [ts/src/bybit.ts:142]() | `true` [ts/src/okx.ts:143]() |

---

## Error Handling

Private methods throw specific exceptions for common failures. These are defined in `errors.js` [js/src/base/Exchange.js:21]().

- `AuthenticationError`: Raised when API keys or signatures are invalid.
- `InsufficientFunds`: Raised when the account balance is too low for an order [ts/src/okx.ts:6]().
- `InvalidOrder`: Raised when order parameters (amount, price) are rejected by the exchange [ts/src/bybit.ts:7]().
- `RateLimitExceeded`: Raised when the user exceeds the exchange's request frequency limits [ts/src/okx.ts:6]().

Sources: [js/src/base/Exchange.js:21](), [ts/src/bybit.ts:7](), [ts/src/okx.ts:6]()

---

# Page: Custom Exchange API

# Custom Exchange API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [php/abstract/bingx.php](php/abstract/bingx.php)
- [php/abstract/bitget.php](php/abstract/bitget.php)
- [php/abstract/tokocrypto.php](php/abstract/tokocrypto.php)
- [php/alpaca.php](php/alpaca.php)
- [php/async/abstract/bingx.php](php/async/abstract/bingx.php)
- [php/async/abstract/bitget.php](php/async/abstract/bitget.php)
- [php/async/abstract/tokocrypto.php](php/async/abstract/tokocrypto.php)
- [php/async/alpaca.php](php/async/alpaca.php)
- [php/async/bingx.php](php/async/bingx.php)
- [php/async/bitget.php](php/async/bitget.php)
- [php/async/gate.php](php/async/gate.php)
- [php/async/tokocrypto.php](php/async/tokocrypto.php)
- [php/bingx.php](php/bingx.php)
- [php/bitget.php](php/bitget.php)
- [php/gate.php](php/gate.php)
- [php/pro/deepcoin.php](php/pro/deepcoin.php)
- [php/tokocrypto.php](php/tokocrypto.php)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)

</details>



This page documents how to access exchange-specific API endpoints that are not part of CCXT's unified API. The unified API methods (covered in [Public API Methods](#4.1) and [Private API Methods](#4.2)) provide a standardized interface across all exchanges. However, each exchange also exposes additional endpoints specific to their platform. CCXT provides a systematic way to access these custom endpoints through automatically-generated API methods.

## Overview

Every CCXT exchange class defines its available API endpoints in a structured format within the `describe()` method [python/ccxt/bybit.py:34-35](). The base `Exchange` class processes these endpoint definitions and automatically generates callable methods for each endpoint. This mechanism allows you to access any exchange-specific feature without needing explicit method implementations for every possible endpoint.

## API Endpoint Definition Structure

Exchanges define their API endpoints in the `api` property of their exchange descriptor. This definition maps API access levels (public/private) to HTTP methods (GET/POST/PUT/DELETE) to endpoint paths.

### Basic Structure

```mermaid
graph TB
    subgraph "Exchange Descriptor"
        DESC["describe() method returns object"]
    end
    
    subgraph "API Definition"
        API["'api' property"]
        PUB["'public' access level"]
        PRIV["'private' access level"]
    end
    
    subgraph "HTTP Methods"
        GET["'get' array of endpoints"]
        POST["'post' array of endpoints"]
        PUT["'put' array of endpoints"]
        DELETE["'delete' array of endpoints"]
    end
    
    subgraph "Endpoint Paths"
        EP1["'spot/v3/public/symbols'"]
        EP2["'v5/market/tickers'"]
        EP3["'v5/order/create'"]
    end
    
    DESC --> API
    API --> PUB
    API --> PRIV
    PUB --> GET
    PUB --> POST
    PRIV --> GET
    PRIV --> POST
    GET --> EP1
    GET --> EP2
    POST --> EP3
```

Sources: [python/ccxt/bybit.py:34-35](), [php/bitget.php:12-13](), [php/gate.php:12-13]()

### Example Definition

The following structure appears in exchange implementations, mapping different sub-APIs (like `spot`, `swap`, `contract`) to their respective endpoints:

| Property Path | Type | Description |
|--------------|------|-------------|
| `api` | object | Root API definition container |
| `api.public` | object | Public (unauthenticated) endpoints |
| `api.private` | object | Private (authenticated) endpoints |
| `api.public.get` | array/object | GET endpoints for public API |
| `api.private.post` | array/object | POST endpoints for private API |

In modern CCXT versions, the `api` property often organizes endpoints by sub-category (e.g., `spot`, `mix`, `user`) to handle different base URLs [php/bitget.php:160-167]().

Sources: [php/bitget.php:160-167](), [php/gate.php:38-64](), [php/bingx.php:125-137]()

## Implicit API Method Generation

Exchange classes inherit from an `ImplicitAPI` mixin (or similar mechanism) that processes the API definition and creates callable methods [python/ccxt/bybit.py:32-32]().

### Method Name Construction

```mermaid
graph LR
    subgraph "Endpoint String"
        EP["'v5/market/tickers'"]
    end
    
    subgraph "Parsing Process"
        SPLIT["Split by / and remove template params"]
        WORDS["['v5', 'market', 'tickers']"]
        CASE["Convert to CamelCase"]
    end
    
    subgraph "Method Name Components"
        ACCESS["Access Level: 'public'"]
        HTTP["HTTP Method: 'Get'"]
        PATH["Path Words: 'V5MarketTickers'"]
    end
    
    subgraph "Final Method"
        METHOD["publicGetV5MarketTickers()"]
    end
    
    EP --> SPLIT
    SPLIT --> WORDS
    WORDS --> CASE
    CASE --> PATH
    ACCESS --> METHOD
    HTTP --> METHOD
    PATH --> METHOD
```

Sources: [python/ccxt/bybit.py:32-33](), [python/ccxt/okx.py:40-41](), [php/bitget.php:9-11]()

### Naming Convention Rules

The method naming follows this pattern:

```
{accessLevel}{HttpMethod}{PathWordsInCamelCase}
```

Where:
- `accessLevel` = `public` or `private`
- `HttpMethod` = `Get`, `Post`, `Put`, `Delete` (capitalized)
- `PathWordsInCamelCase` = endpoint path with `/` removed and words capitalized

**Examples:**

| Endpoint Definition | Access | HTTP | Generated Method Name |
|-------------------|--------|------|----------------------|
| `'v5/market/tickers'` | public | get | `publicGetV5MarketTickers()` |
| `'v5/order/create'` | private | post | `privatePostV5OrderCreate()` |
| `'v2/spot/account'` | private | get | `privateGetV2SpotAccount()` |

Sources: [python/ccxt/bybit.py:32-33](), [python/ccxt/okx.py:40-41]()

## Method Invocation Pattern

All implicitly-generated API methods follow the same invocation pattern:

```mermaid
graph TB
    subgraph "Method Call"
        CALL["exchange.publicGetV5MarketTickers(params)"]
    end
    
    subgraph "Parameters Object"
        PARAMS["params = { ... }"]
        URLP["URL template params"]
        QUERY["Query string params"]
        BODY["Request body params"]
    end
    
    subgraph "Request Construction"
        URL["Substitute template params"]
        SIGN["Sign request if private"]
        SEND["Send HTTP request"]
    end
    
    subgraph "Response"
        RAW["Raw exchange response"]
    end
    
    CALL --> PARAMS
    PARAMS --> URLP
    PARAMS --> QUERY
    PARAMS --> BODY
    URLP --> URL
    QUERY --> URL
    BODY --> URL
    URL --> SIGN
    SIGN --> SEND
    SEND --> RAW
```

Sources: [python/ccxt/async_support/bybit.py:33-36](), [php/async/bitget.php:24-26]()

### Signature

```
method(params = {})
```

- **`params`** (object): Dictionary containing:
  - URL template substitutions (e.g., `pair`, `id`)
  - Query parameters
  - Request body parameters
  - CCXT-specific options (merged via `deep_extend`) [python/ccxt/bybit.py:35-36]()

- **Returns**: Raw response from the exchange (typically an object or array)

## URL Template Parameters

Endpoints often contain placeholder parameters in curly braces that must be provided in the `params` dictionary.

### Example: Required Template Parameters

If an endpoint is defined as:
`'v5/market/kline/{category}'`

The generated method `publicGetV5MarketKlineCategory()` requires a `category` parameter:

```python
# Python
import ccxt

exchange = ccxt.bybit()
params = {
    'category': 'linear',  # Required: substitutes {category}
    'symbol': 'BTCUSDT',   # Added as query parameter
    'interval': '1',       # Added as query parameter
}
response = exchange.public_get_v5_market_kline_category(params)
```

Sources: [python/ccxt/bybit.py:32-45](), [php/bitget.php:21-34]()

## Error Handling

Custom API methods can throw various exceptions defined in the CCXT error hierarchy [python/ccxt/base/errors.py:7-63]().

| Exception Type | When Thrown |
|---------------|-------------|
| `AuthenticationError` | Invalid API credentials [python/ccxt/base/errors.py:74-75]() |
| `RateLimitExceeded` | Too many requests [python/ccxt/base/errors.py:190-191]() |
| `InsufficientFunds` | Not enough balance for trade [python/ccxt/base/errors.py:126-127]() |
| `InvalidOrder` | Order parameters rejected by exchange [python/ccxt/base/errors.py:138-139]() |
| `OrderNotFound` | Attempting to cancel/fetch a non-existent order [python/ccxt/base/errors.py:142-143]() |

Sources: [python/ccxt/base/errors.py:7-63](), [python/ccxt/async_support/bybit.py:11-28]()

## Integration With Unified Methods

Custom API methods return raw exchange responses, unlike unified methods that parse responses into standardized structures. Unified methods like `fetchTicker` or `createOrder` call these custom methods internally and then normalize the results.

### Method Composition Pattern

```mermaid
graph TB
    subgraph "User Code"
        UC["exchange.fetchTicker('BTC/USDT')"]
    end
    
    subgraph "Unified Method (e.g. fetchTicker)"
        UM["fetchTicker(symbol, params)"]
        MARKET["market = this.market(symbol)"]
        MARKETID["marketId = market['id']"]
    end
    
    subgraph "Implicit Custom Method"
        CM["this.publicGetV5MarketTickers(request)"]
        REQ["request = {'symbol': marketId}"]
    end
    
    subgraph "Normalization"
        PARSE["parseTicker(response, market)"]
        UNIFIED["Return standardized Ticker object"]
    end
    
    UC --> UM
    UM --> MARKET
    MARKET --> MARKETID
    MARKETID --> REQ
    REQ --> CM
    CM --> PARSE
    PARSE --> UNIFIED
    UNIFIED --> UC
```

Sources: [python/ccxt/bybit.py:32-45](), [python/ccxt/okx.py:40-51](), [php/bitget.php:21-34]()

## Best Practices

### 1. Use Market IDs, Not Symbols
Always convert unified CCXT symbols to exchange-specific market IDs before sending to custom methods. Use `this.market(symbol)` to retrieve the market object and its `id` property.

### 2. Respect Rate Limits
Custom methods are subject to the same rate limiting as unified methods. The exchange's `rateLimit` property (e.g., 20ms for Bybit [python/ccxt/bybit.py:41-41]()) applies to all API calls.

### 3. Check `has` Property
Before relying on a specific feature, check the `has` property in the exchange descriptor to see if the unified version is implemented [python/ccxt/bybit.py:46-160]().

Sources: [python/ccxt/bybit.py:41-160](), [php/bitget.php:18-140](), [php/gate.php:17-154]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document defines the unified data structures returned by CCXT API methods. All exchange implementations normalize their exchange-specific responses into these standardized formats, enabling consistent cross-exchange integration.

For information about the API methods that return these structures, see [Public API Methods](#4.1) and [Private API Methods](#4.2). For details on how exchange responses are parsed and normalized, see [Response Parsing and Normalization](#5.5).

---

## Overview

CCXT defines unified data structures for all entities returned from exchange APIs. Exchange-specific responses are parsed and transformed into these standardized formats through parsing methods (e.g., `parseTrade()`, `parseOrder()`, `parseTicker()`). This normalization layer allows applications to work with multiple exchanges using identical data structures.

Key principles:
- All timestamps are **integer UTC timestamps in milliseconds** [js/src/base/Exchange.js:35-35]()
- All numeric values for amounts, prices, and costs use the `parseNumber()` method for consistent handling [js/src/base/Exchange.js:35-35]()
- Exchange-specific market IDs are converted to unified symbols [ts/src/bybit.ts:87-87]()
- Missing or unavailable fields are represented as `undefined` (JavaScript/TypeScript), `None` (Python), or `null` (PHP/C#/Go) [js/src/base/Exchange.js:65-81]()
- The original exchange response is always preserved in the `info` field

Sources: [js/src/base/Exchange.js:35-121](), [js/ccxt.d.ts:6-7]()

---

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Exchange API Response"
        RAW["Raw JSON Response<br/>Exchange-Specific Format"]
    end
    
    subgraph "CCXT Parsing Layer"
        PARSE["Parser Methods<br/>`parseTrade()`<br/>`parseOrder()`<br/>`parseTicker()`<br/>..."]
        SAFE["Safe Methods<br/>`safeString()`<br/>`safeNumber()`<br/>`safeTimestamp()`<br/>..."]
        SYMBOL["Symbol Conversion<br/>`safeSymbol()`<br/>`market()` / `marketId()`"]
        PRECISE["Number Handling<br/>`Precise` class<br/>`parseNumber()`"]
    end
    
    subgraph "Unified Structure"
        UNIFIED["Unified Data Structure<br/>{<br/>  symbol: 'BTC/USDT'<br/>  timestamp: 1234567890000<br/>  amount: 1.5<br/>  info: {...}<br/>}"]
    end
    
    subgraph "Application Layer"
        APP["User Application<br/>Cross-Exchange Logic"]
    end
    
    RAW --> PARSE
    PARSE --> SAFE
    PARSE --> SYMBOL
    PARSE --> PRECISE
    SAFE --> UNIFIED
    SYMBOL --> UNIFIED
    PRECISE --> UNIFIED
    UNIFIED --> APP
    
    style RAW fill:#f9f9f9
    style UNIFIED fill:#f9f9f9
```

**Data Normalization Flow**

This diagram illustrates how exchange-specific responses are transformed into unified structures. The parsing layer extracts fields using safe methods, converts market IDs to unified symbols, handles numeric precision, and constructs the standardized output format.

Sources: [js/src/base/Exchange.js:33-35](), [js/src/base/Precise.js:1-22]()

---

## Market Structure

A market represents a trading pair (e.g., BTC/USDT) on an exchange. Markets are loaded via `loadMarkets()` and cached internally in `this.markets`.

```mermaid
graph LR
    subgraph "Market Structure"
        M["Market Interface Object"]
        
        IDENT["Identity Fields<br/>`id`: exchange-specific ID<br/>`symbol`: BTC/USDT<br/>`base`: BTC<br/>`quote`: USDT"]
        
        IDS["Currency IDs<br/>`baseId`: exchange base<br/>`quoteId`: exchange quote<br/>`settleId`: settlement currency"]
        
        TYPE["Market Type<br/>`type`: spot/swap/future/option<br/>`spot`: boolean<br/>`margin`: boolean<br/>`swap`: boolean<br/>`future`: boolean<br/>`option`: boolean"]
        
        STATUS["Status & Contract Info<br/>`active`: boolean<br/>`contract`: boolean<br/>`linear`: boolean<br/>`inverse`: boolean"]
        
        PRECISION["Precision<br/>`precision`: {<br/>  `amount`: decimal places<br/>  `price`: decimal places<br/>}"]
        
        LIMITS["Trading Limits<br/>`limits`: {<br/>  `amount`: {min, max}<br/>  `price`: {min, max}<br/>  `cost`: {min, max}<br/>}"]
        
        INFO["Original Data<br/>`info`: {...}"]
    end
    
    M --> IDENT
    M --> IDS
    M --> TYPE
    M --> STATUS
    M --> PRECISION
    M --> LIMITS
    M --> INFO
```

**Market Object Structure**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Exchange-specific market identifier |
| `symbol` | `string` | Unified symbol (e.g., `'BTC/USDT'`) |
| `base` | `string` | Unified base currency code (e.g., `'BTC'`) |
| `quote` | `string` | Unified quote currency code (e.g., `'USDT'`) |
| `baseId` | `string` | Exchange-specific base currency identifier |
| `quoteId` | `string` | Exchange-specific quote currency identifier |
| `settle` | `string` | Unified settlement currency code (for derivatives) |
| `settleId` | `string` | Exchange-specific settlement currency identifier |
| `type` | `string` | Market type: `'spot'`, `'margin'`, `'swap'`, `'future'`, `'option'` |
| `spot` | `bool` | True if spot market |
| `margin` | `bool` | True if margin trading enabled |
| `swap` | `bool` | True if perpetual swap |
| `future` | `bool` | True if dated future |
| `option` | `bool` | True if option contract |
| `contract` | `bool` | True if derivative contract |
| `linear` | `bool` | True if settled in quote currency |
| `inverse` | `bool` | True if settled in base currency |
| `active` | `bool` | True if market is active and trading |
| `precision` | `object` | Price and amount precision settings [ts/src/bybit.ts:6-6]() |
| `limits` | `object` | Trading limits (min/max amount, price, cost) |
| `info` | `object` | Original exchange response |

### Symbol vs Market ID

CCXT distinguishes between **unified symbols** and **exchange-specific market IDs**:

- **Unified Symbol**: Cross-exchange format like `'BTC/USDT'`, used in all unified API calls.
- **Market ID**: Exchange-specific identifier like `'BTCUSDT'` or `'btc_usdt'`, used in raw exchange API requests.

The library provides internal methods to convert between these formats:
- `this.market(symbol)` - Returns full market structure for a unified symbol.
- `this.marketId(symbol)` - Returns exchange-specific market ID for a unified symbol.
- `this.safeSymbol(marketId, market)` - Converts market ID to unified symbol.

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:19-144]()

---

## Currency Structure

Represents a currency/token/coin available on the exchange.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Exchange-specific currency identifier |
| `code` | `string` | Unified currency code (e.g., `'BTC'`, `'ETH'`) |
| `name` | `string` | Full currency name |
| `active` | `bool` | True if deposits/withdrawals are enabled |
| `fee` | `number` | Default withdrawal fee |
| `precision` | `number` | Decimal places for amounts |
| `limits` | `object` | Deposit/withdrawal limits |
| `networks` | `object` | Multi-network metadata (if applicable) |
| `info` | `object` | Original exchange response |

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:78-85]()

---

## Ticker Structure

Contains current market statistics for a trading pair.

```mermaid
graph TB
    subgraph "Ticker Data Flow"
        EXCH["Exchange Response<br/>{<br/>  's': 'BTCUSDT',<br/>  'p': '50000.5',<br/>  'v': '1234.56',<br/>  ...<br/>}"]
        
        PARSE["`parseTicker(ticker, market)`<br/>1. Extract market ID<br/>2. Convert to symbol<br/>3. Parse numeric values<br/>4. Parse timestamps"]
        
        TICKER["Unified Ticker<br/>{<br/>  `symbol`: 'BTC/USDT',<br/>  `timestamp`: 1234567890000,<br/>  `high`: 51000,<br/>  `low`: 49000,<br/>  `bid`: 50000,<br/>  `ask`: 50001,<br/>  `last`: 50000.5,<br/>  `volume`: 1234.56,<br/>  `info`: {...}<br/>}"]
    end
    
    EXCH --> PARSE
    PARSE --> TICKER
```

**Ticker Parsing Flow**

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `string` | Unified market symbol |
| `timestamp` | `number` | UTC timestamp in milliseconds |
| `datetime` | `string` | ISO8601 datetime string |
| `high` | `number` | Highest price in 24h period |
| `low` | `number` | Lowest price in 24h period |
| `bid` | `number` | Current best bid price |
| `bidVolume` | `number` | Current best bid volume |
| `ask` | `number` | Current best ask price |
| `askVolume` | `number` | Current best ask volume |
| `vwap` | `number` | Volume weighted average price |
| `open` | `number` | Opening price |
| `close` | `number` | Closing price (last price) |
| `last` | `number` | Last traded price |
| `change` | `number` | Absolute price change |
| `percentage` | `number` | Relative price change percentage |
| `baseVolume` | `number` | Volume in base currency |
| `quoteVolume` | `number` | Volume in quote currency |
| `info` | `object` | Original exchange response |

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:126-127]()

---

## Order Book Structure

Represents the current state of bids and asks for a market.

```mermaid
graph LR
    subgraph "Order Book Structure"
        OB["OrderBook Object"]
        
        META["Metadata<br/>`symbol`: 'BTC/USDT'<br/>`timestamp`: milliseconds<br/>`datetime`: ISO8601<br/>`nonce`: sequence number"]
        
        BIDS["Bids Array<br/>[<br/>  [price, amount],<br/>  [49999, 1.5],<br/>  [49998, 2.0],<br/>  ...<br/>]"]
        
        ASKS["Asks Array<br/>[<br/>  [price, amount],<br/>  [50001, 1.2],<br/>  [50002, 0.8],<br/>  ...<br/>]"]
        
        INFO["`info`: {...}"]
    end
    
    OB --> META
    OB --> BIDS
    OB --> ASKS
    OB --> INFO
```

**Order Book Object Structure**

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `string` | Unified market symbol |
| `timestamp` | `number` | UTC timestamp in milliseconds |
| `datetime` | `string` | ISO8601 datetime string |
| `nonce` | `number` | Exchange-specific sequence number |
| `bids` | `array` | Array of bid price levels `[price, amount]` |
| `asks` | `array` | Array of ask price levels `[price, amount]` |
| `info` | `object` | Original exchange response |

Each price level is an array: `[price, amount]` where:
- `price` (`number`): Price level.
- `amount` (`number`): Volume available at this price.

Bids are sorted descending (highest first), asks are sorted ascending (lowest first).

Sources: [js/src/base/ws/OrderBook.js:26-26](), [js/ccxt.d.ts:6-6]()

---

## Trade Structure

Represents a single executed trade.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique trade identifier |
| `order` | `string` | Order ID that generated this trade |
| `symbol` | `string` | Unified market symbol |
| `timestamp` | `number` | UTC timestamp in milliseconds |
| `datetime` | `string` | ISO8601 datetime string |
| `side` | `string` | Trade direction: `'buy'` or `'sell'` |
| `takerOrMaker` | `string` | `'taker'` or `'maker'` |
| `price` | `number` | Price per unit |
| `amount` | `number` | Amount of base currency |
| `cost` | `number` | Total cost (amount × price) |
| `fee` | `object` | Fee details (cost, currency, rate) |
| `info` | `object` | Original exchange response |

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:106-106]()

---

## Order Structure

Represents an order placed on an exchange.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Exchange-generated order ID |
| `clientOrderId` | `string` | User-defined order ID |
| `timestamp` | `number` | Order creation timestamp in milliseconds |
| `datetime` | `string` | ISO8601 datetime string |
| `lastTradeTimestamp` | `number` | Timestamp of last trade execution |
| `symbol` | `string` | Unified market symbol |
| `type` | `string` | Order type: `'market'`, `'limit'`, etc. |
| `side` | `string` | Order side: `'buy'` or `'sell'` |
| `price` | `number` | Price per unit (limit orders) |
| `amount` | `number` | Ordered amount of base currency |
| `cost` | `number` | Total cost (filled × price) |
| `average` | `number` | Average fill price |
| `filled` | `number` | Filled amount of base currency |
| `remaining` | `number` | Remaining amount to be filled |
| `status` | `string` | Order status: `'open'`, `'closed'`, `'canceled'`, etc. |
| `fee` | `object` | Fee details |
| `trades` | `array` | Array of related trade objects |
| `info` | `object` | Original exchange response |

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:114-114]()

---

## Balance Structure

Represents account balance information.

```go
// Simplified conceptual representation of the Balance structure
{
    "info": { ... },
    "free": { "BTC": 1.5, "USDT": 50000 },
    "used": { "BTC": 0.3, "USDT": 10000 },
    "total": { "BTC": 1.8, "USDT": 60000 },
    "BTC": { "free": 1.5, "used": 0.3, "total": 1.8 },
    "USDT": { "free": 50000, "used": 10000, "total": 60000 }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `free` | `object` | Dictionary of all free balances by currency code |
| `used` | `object` | Dictionary of all used balances by currency code |
| `total` | `object` | Dictionary of all total balances by currency code |
| `{code}` | `object` | Individual currency object with `free`, `used`, `total` |
| `info` | `object` | Original exchange response |

Sources: [js/src/base/Exchange.js:113-113](), [js/ccxt.d.ts:6-6]()

---

## OHLCV Structure

Represents candlestick/kline data for charting.

OHLCV data is returned as an array of arrays, where each inner array represents one candlestick:

```javascript
[
    [ 1623456000000, 50000.0, 51000.0, 49000.0, 50500.0, 1234.56 ],
    [ 1623459600000, 50500.0, 50800.0, 50200.0, 50600.0, 987.65 ],
    ...
]
```

| Index | Type | Description |
|-------|------|-------------|
| `[0]` | `number` | Opening timestamp (UTC milliseconds) |
| `[1]` | `number` | Opening price |
| `[2]` | `number` | Highest price during period |
| `[3]` | `number` | Lowest price during period |
| `[4]` | `number` | Closing price |
| `[5]` | `number` | Volume in base currency |

Sources: [js/ccxt.d.ts:6-6](), [ts/src/bybit.ts:107-107]()

---

## Common Parsing Patterns

### Using Safe Methods

All parsing methods use safe extraction to handle missing fields. These methods are defined in the `BaseExchange` class.

| Method | Purpose |
|--------|---------|
| `safeString(obj, key, default)` | Extract string value [js/src/base/Exchange.js:35-35]() |
| `safeNumber(obj, key, default)` | Extract numeric value with precision handling [js/src/base/Exchange.js:35-35]() |
| `safeInteger(obj, key, default)` | Extract integer value [js/src/base/Exchange.js:35-35]() |
| `safeTimestamp(obj, key, default)` | Extract timestamp and normalize to milliseconds [js/src/base/Exchange.js:35-35]() |
| `safeValue(obj, key, default)` | Extract any value type [js/src/base/Exchange.js:35-35]() |

Sources: [js/src/base/Exchange.js:33-35]()

---

## Number Precision Handling

CCXT uses the `Precise` class for accurate numeric handling and rounding.

```javascript
import { Precise } from './base/Precise.js';

// Perform calculations with Precise class
const result = Precise.stringMul('0.1', '0.2'); // '0.02'
```

### Precise Class Methods

| Method | Description |
|--------|-------------|
| `Precise.stringAdd(a, b)` | Add two string numbers |
| `Precise.stringSub(a, b)` | Subtract string numbers |
| `Precise.stringMul(a, b)` | Multiply string numbers |
| `Precise.stringDiv(a, b)` | Divide string numbers |

Sources: [js/src/base/Precise.js:1-22](), [ts/src/bybit.ts:8-8]()

---

## Info Field Preservation

All unified structures include an `info` field containing the original, unmodified exchange response. This allows users to:
- Access exchange-specific fields not included in unified structure.
- Debug parsing issues.
- Implement exchange-specific logic when needed.

Sources: [js/src/base/Exchange.js:121-121](), [js/ccxt.d.ts:6-6]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)

</details>



This page documents the error handling mechanisms in CCXT, including the exception class hierarchy, error detection patterns, and debugging techniques. CCXT implements a comprehensive error handling system that normalizes errors across 100+ cryptocurrency exchanges into a unified exception hierarchy.

## Exception Class Hierarchy

CCXT defines a hierarchy of exception classes that are raised when errors occur during exchange operations. The base exception classes are defined in language-specific base files, then exported through the main package entry points.

**Diagram: CCXT Exception Class Hierarchy**

```mermaid
graph TD
    ["BaseError"] --> ["ExchangeError"]
    ["BaseError"] --> ["OperationFailed"]
    ["BaseError"] --> ["UnsubscribeError"]
    
    ["ExchangeError"] --> ["AuthenticationError"]
    ["ExchangeError"] --> ["ArgumentsRequired"]
    ["ExchangeError"] --> ["BadRequest"]
    ["ExchangeError"] --> ["OperationRejected"]
    ["ExchangeError"] --> ["InsufficientFunds"]
    ["ExchangeError"] --> ["InvalidAddress"]
    ["ExchangeError"] --> ["InvalidOrder"]
    ["ExchangeError"] --> ["NotSupported"]
    ["ExchangeError"] --> ["InvalidProxySettings"]
    ["ExchangeError"] --> ["ExchangeClosedByUser"]
    
    ["AuthenticationError"] --> ["PermissionDenied"]
    ["PermissionDenied"] --> ["AccountNotEnabled"]
    ["AuthenticationError"] --> ["AccountSuspended"]
    
    ["BadRequest"] --> ["BadSymbol"]
    
    ["OperationRejected"] --> ["NoChange"]
    ["NoChange"] --> ["MarginModeAlreadySet"]
    ["OperationRejected"] --> ["MarketClosed"]
    ["OperationRejected"] --> ["ManualInteractionNeeded"]
    ["OperationRejected"] --> ["RestrictedLocation"]
    
    ["InvalidAddress"] --> ["AddressPending"]
    
    ["InvalidOrder"] --> ["OrderNotFound"]
    ["InvalidOrder"] --> ["OrderNotCached"]
    ["InvalidOrder"] --> ["OrderImmediatelyFillable"]
    ["InvalidOrder"] --> ["OrderNotFillable"]
    ["InvalidOrder"] --> ["DuplicateOrderId"]
    ["InvalidOrder"] --> ["ContractUnavailable"]
    
    ["OperationFailed"] --> ["NetworkError"]
    ["OperationFailed"] --> ["BadResponse"]
    ["OperationFailed"] --> ["CancelPending"]
    
    ["NetworkError"] --> ["DDoSProtection"]
    ["NetworkError"] --> ["RateLimitExceeded"]
    ["NetworkError"] --> ["ExchangeNotAvailable"]
    ["NetworkError"] --> ["InvalidNonce"]
    ["NetworkError"] --> ["RequestTimeout"]
    
    ["ExchangeNotAvailable"] --> ["OnMaintenance"]
    
    ["InvalidNonce"] --> ["ChecksumError"]
    
    ["BadResponse"] --> ["NullResponse"]
```

The exception classes are defined and managed through a central hierarchy map in the base library.

| Language | Exception Definitions | Hierarchy Map |
|----------|----------------------|-----------------|
| Python   | [python/ccxt/base/errors.py:66-227]() | [python/ccxt/base/errors.py:7-63]() |
| C#       | [cs/ccxt/base/Exchange.BaseMethods.cs:9-100]() (metadata) | N/A (Inheritance based) |

Sources: [python/ccxt/base/errors.py:7-63](), [python/ccxt/base/errors.py:66-227]()

## Exception Types Reference

The following table describes the exception types defined in the CCXT hierarchy:

| Exception Class | Parent Class | Description |
|----------------|--------------|-------------|
| `BaseError` | `Exception` | Root exception class [python/ccxt/base/errors.py:66-67]() |
| `ExchangeError` | `BaseError` | Base for all exchange-related errors [python/ccxt/base/errors.py:70-71]() |
| `AuthenticationError` | `ExchangeError` | Invalid credentials or signing [python/ccxt/base/errors.py:74-75]() |
| `PermissionDenied` | `AuthenticationError` | API key lacks required permissions [python/ccxt/base/errors.py:78-79]() |
| `InsufficientFunds` | `ExchangeError` | Balance too low for operation [python/ccxt/base/errors.py:126-127]() |
| `InvalidOrder` | `ExchangeError` | Order parameters failed validation [python/ccxt/base/errors.py:138-139]() |
| `OrderNotFound` | `InvalidOrder` | Order ID does not exist [python/ccxt/base/errors.py:142-143]() |
| `RateLimitExceeded` | `NetworkError` | API rate limit reached [python/ccxt/base/errors.py:190-191]() |
| `ExchangeNotAvailable` | `NetworkError` | Exchange is down or unreachable [python/ccxt/base/errors.py:194-195]() |
| `OnMaintenance` | `ExchangeNotAvailable` | Exchange is in scheduled maintenance [python/ccxt/base/errors.py:198-199]() |
| `BadSymbol` | `BadRequest` | Trading symbol not recognized [python/ccxt/base/errors.py:98-99]() |
| `MarginModeAlreadySet` | `NoChange` | Setting margin mode to current value [python/ccxt/base/errors.py:110-111]() |

Sources: [python/ccxt/base/errors.py:66-227]()

## Error Detection Process

CCXT implements error handling by mapping exchange-specific error codes and messages to unified CCXT exceptions. This is primarily done in the `handleErrors` method of each exchange class.

**Diagram: Exchange Response Processing**

```mermaid
sequenceDiagram
    participant API as "Exchange API"
    participant EX as "Exchange Implementation"
    participant BE as "BaseExchange"

    API->>BE: HTTP Response (JSON/Body)
    BE->>BE: Parse JSON
    BE->>EX: handleErrors(code, reason, url, method, headers, body, response)
    Note over EX: Check response['code'] or response['error']
    EX->>EX: findMappedException(errorCode)
    alt Error Found
        EX-->>BE: throw UnifiedException
        BE-->>User: Catch Exception
    else No Error
        EX->>BE: Return null
        BE->>BE: Continue normalization
    end
```

### Exchange Implementation Example

Individual exchanges like **Bybit** or **OKX** import these exceptions and use them to map API error responses:

- **Bybit** imports exceptions such as `InsufficientFunds`, `OrderNotFound`, and `RateLimitExceeded` to handle its V5 API responses [python/ccxt/bybit.py:10-27]().
- **OKX** imports a wider range including `AccountNotEnabled`, `OperationRejected`, and `OnMaintenance` [python/ccxt/okx.py:10-35]().

Sources: [python/ccxt/bybit.py:10-27](), [python/ccxt/okx.py:10-35](), [python/ccxt/async_support/okx.py:11-36]()

## Exchange Metadata and Capabilities

The `describe()` method in each exchange defines the error-handling capabilities and supported methods. For example, an exchange implementation declares which unified methods it supports via the `has` property [cs/ccxt/base/Exchange.BaseMethods.cs:23-156]().

| Exchange | Certified | Pro | DEX | `has` Property Examples |
|----------|-----------|-----|-----|-------------------------|
| `hyperliquid` | Yes | Yes | Yes | `cancelOrders`: true, `setLeverage`: true [cs/ccxt/exchanges/hyperliquid.cs:15-114]() |
| `bybit` | Yes | Yes | No | `createOrder`: true, `fetchBalance`: true [python/ccxt/bybit.py:44-79]() |

Sources: [cs/ccxt/exchanges/hyperliquid.cs:15-114](), [python/ccxt/bybit.py:44-79]()

## Language-Specific Implementation

### C# Async Wrappers
In C#, CCXT uses a `BaseExchange` partial class to provide strongly-typed wrappers for exchange methods. These wrappers often wrap the internal async calls and convert results to unified types like `MarketInterface` or `TransferEntry` [cs/ccxt/base/Exchange.Wrappers.cs:14-83]().

### Python Async Support
Python implementations provide both synchronous and asynchronous versions. The async versions (e.g., `ccxt.async_support.okx`) inherit from `Exchange` and `ImplicitAPI` to provide non-blocking network operations while sharing the same error hierarchy [python/ccxt/async_support/okx.py:6-41]().

Sources: [cs/ccxt/base/Exchange.Wrappers.cs:14-83](), [python/ccxt/async_support/okx.py:6-41]()

## Testing Error Handling

CCXT includes a comprehensive test suite to ensure error handling and base methods work correctly across all transpiled languages.

1. **Base Initialization Tests**: Validates core logic like `testSafeMethods`, `testHandleMethods`, and `testNetworkMethods` [python/ccxt/test/base/tests_init.py:82-118](), [cs/tests/Generated/Base/tests.init.cs:12-48]().
2. **Static Tests**: The `testMainClass` in C# parses CLI arguments like `--requestTests` and `--responseTests` to run static validation against mocked API responses [cs/tests/Generated/TestMethods.cs:35-53]().
3. **Internal Logic**: Tests cover everything from `testDeepExtend` to `testPrecise` to ensure the underlying data manipulation used in error parsing is consistent [python/ccxt/test/base/tests_init.py:87-99]().

Sources: [python/ccxt/test/base/tests_init.py:81-144](), [cs/tests/Generated/Base/tests.init.cs:10-75](), [cs/tests/Generated/TestMethods.cs:35-53]()

---

# Page: Exchange Base Class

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

# Page: Exchange Properties

# Exchange Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This page documents the configurable properties that can be set on exchange instances in CCXT. These properties control authentication, network behavior, rate limiting, debugging output, and other aspects of exchange interaction. For information about exchange methods and capabilities, see [The describe() Method](#5.2). For rate limiting implementation details, see [Rate Limiting and Throttling](#5.3).

All properties can be set either during exchange instantiation or modified after creation. The base `Exchange` class defines these properties, and they are inherited by all exchange implementations.

## Property Categories

Exchange properties fall into several functional categories:

```mermaid
graph TB
    subgraph "Exchange Instance"
        PROPS["BaseExchange Properties"]
    end
    
    subgraph "Authentication"
        AUTH_API["apiKey"]
        AUTH_SECRET["secret"]
        AUTH_UID["uid"]
        AUTH_PWD["password"]
        AUTH_PRIVATE["privateKey"]
        AUTH_WALLET["walletAddress"]
    end
    
    subgraph "Network Configuration"
        NET_TIMEOUT["timeout"]
        NET_PROXY["proxyUrl"]
        NET_HTTP["httpProxy"]
        NET_HTTPS["httpsProxy"]
        NET_SOCKS["socksProxy"]
        NET_AGENT["userAgent"]
        NET_HEADERS["headers"]
        NET_VERIFY["validateServerSsl"]
    end
    
    subgraph "Rate Limiting"
        RATE_ENABLE["enableRateLimit"]
        RATE_LIMIT["rateLimit"]
        RATE_ALGO["rateLimiterAlgorithm"]
        RATE_WINDOW["rollingWindowSize"]
    end
    
    subgraph "Debug and Logging"
        DEBUG_VERBOSE["verbose"]
    end
    
    subgraph "Exchange-Specific"
        OPT_OPTIONS["options"]
        OPT_SANDBOX["isSandboxModeEnabled"]
    end
    
    PROPS --> AUTH_API
    PROPS --> AUTH_SECRET
    PROPS --> AUTH_UID
    PROPS --> AUTH_PWD
    PROPS --> AUTH_PRIVATE
    PROPS --> AUTH_WALLET
    
    PROPS --> NET_TIMEOUT
    PROPS --> NET_PROXY
    PROPS --> NET_HTTP
    PROPS --> NET_HTTPS
    PROPS --> NET_SOCKS
    PROPS --> NET_AGENT
    PROPS --> NET_HEADERS
    PROPS --> NET_VERIFY
    
    PROPS --> RATE_ENABLE
    PROPS --> RATE_LIMIT
    PROPS --> RATE_ALGO
    PROPS --> RATE_WINDOW
    
    PROPS --> DEBUG_VERBOSE
    
    PROPS --> OPT_OPTIONS
    PROPS --> OPT_SANDBOX
```

**Sources:** [js/src/base/Exchange.js:61-125](), [js/src/base/Exchange.d.ts:12-200](), [go/v4/exchange_generated.go:6-16]()

### Authentication Properties

Authentication properties store credentials required for accessing private API endpoints. Different exchanges may require different combinations of these properties.

| Property | Type | Description |
|----------|------|-------------|
| `apiKey` | string | Public API key for authentication [js/src/base/Exchange.d.ts:77]() |
| `secret` | string | Secret key for signing requests [js/src/base/Exchange.d.ts:78]() |
| `uid` | string | User ID (required by some exchanges) [js/src/base/Exchange.d.ts:79]() |
| `password` | string | API password (required by some exchanges) [js/src/base/Exchange.d.ts:81]() |
| `privateKey` | string | Private key for ECDSA/RSA signing [js/src/base/Exchange.d.ts:82]() |
| `walletAddress` | string | Wallet address for decentralized exchanges [js/src/base/Exchange.d.ts:83]() |

**Example - Setting authentication during instantiation:**

```javascript
// JavaScript
const exchange = new ccxt.binance({
    'apiKey': 'YOUR_PUBLIC_API_KEY',
    'secret': 'YOUR_SECRET_PRIVATE_KEY',
});
```

**Sources:** [js/src/base/Exchange.js:61-82](), [js/src/base/Exchange.d.ts:77-86]()

### Network Configuration Properties

Network properties control HTTP request behavior, timeouts, and proxy settings.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `timeout` | integer | 10000 | Request timeout in milliseconds [js/src/base/Exchange.js:111]() |
| `proxyUrl` | string | undefined | Proxy URL for all requests [js/src/base/Exchange.js:66]() |
| `httpProxy` | string | undefined | HTTP proxy URL [js/src/base/Exchange.js:68]() |
| `httpsProxy` | string | undefined | HTTPS proxy URL [js/src/base/Exchange.js:70]() |
| `socksProxy` | string | undefined | SOCKS proxy URL [js/src/base/Exchange.js:72]() |
| `userAgent` | string | varies | Custom User-Agent header [js/src/base/Exchange.js:74]() |
| `headers` | object | {} | Additional HTTP headers for all requests [js/src/base/Exchange.js:88]() |
| `validateServerSsl` | boolean | true | Validate server SSL certificate [js/src/base/Exchange.js:109]() |
| `validateClientSsl` | boolean | false | Validate client SSL certificate [js/src/base/Exchange.js:110]() |

**Proxy Configuration Flow:**

```mermaid
flowchart LR
    CLIENT["BaseExchange Request"]
    CHECK_PROXY_URL{"proxyUrl set?"}
    CHECK_PROXY_AGENTS{"httpProxy/httpsProxy/socksProxy set?"}
    USE_PROXY_URL["Route through<br/>proxyUrl"]
    USE_PROXY_AGENT["Route through<br/>Proxy Agent"]
    DIRECT["Direct Connection<br/>to Exchange"]
    EXCHANGE["Exchange API Endpoint"]
    
    CLIENT --> CHECK_PROXY_URL
    CHECK_PROXY_URL -->|Yes| USE_PROXY_URL
    CHECK_PROXY_URL -->|No| CHECK_PROXY_AGENTS
    CHECK_PROXY_AGENTS -->|Yes| USE_PROXY_AGENT
    CHECK_PROXY_AGENTS -->|No| DIRECT
    USE_PROXY_URL --> EXCHANGE
    USE_PROXY_AGENT --> EXCHANGE
    DIRECT --> EXCHANGE
```

**Sources:** [js/src/base/Exchange.js:66-111](), [js/src/base/Exchange.d.ts:22-49]()

### Rate Limiting Properties

Rate limiting properties control how CCXT manages request throttling to comply with exchange API limits.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enableRateLimit` | boolean | false | Enable automatic rate limiting [js/src/base/Exchange.js:158]() |
| `rateLimit` | integer | 2000 | Minimum milliseconds between requests [js/src/base/Exchange.d.ts:155]() |
| `rateLimiterAlgorithm` | string | 'leakyBucket' | Algorithm: 'leakyBucket' or 'rollingWindow' [js/src/base/Exchange.js:160]() |
| `rollingWindowSize` | integer | 0 | Window size for 'rollingWindow' algorithm [js/src/base/Exchange.js:159]() |

**Sources:** [js/src/base/Exchange.js:158-160](), [go/v4/exchange_generated.go:11-13]()

### Debug and Logging Properties

The `verbose` property controls debugging output, printing detailed information about HTTP requests and responses.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `verbose` | boolean | false | Enable verbose logging of all requests/responses [js/src/base/Exchange.js:112]() |

**Sources:** [js/src/base/Exchange.js:112](), [js/src/base/Exchange.d.ts:76]()

### Exchange-Specific Options

The `options` property allows passing exchange-specific configuration that doesn't fit into standard properties.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `options` | object | {} | Exchange-specific settings [js/src/base/Exchange.d.ts:15]() |
| `isSandboxModeEnabled` | boolean | false | Enable testnet/sandbox mode [js/src/base/Exchange.js:62]() |

**Sources:** [js/src/base/Exchange.js:62](), [js/src/base/Exchange.d.ts:15-16]()

## Setting and Modifying Properties

### During Instantiation

Properties are most commonly set during exchange instantiation by passing a configuration object to the constructor:

```javascript
// JavaScript
const exchange = new ccxt.binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET',
    'timeout': 30000,
    'enableRateLimit': true,
    'options': {
        'defaultType': 'spot'
    }
});
```

**Sources:** [js/src/base/Exchange.js:61-82]()

### After Instantiation

Properties can be modified after the exchange object is created:

```javascript
// JavaScript
const exchange = new ccxt.kraken();
exchange.apiKey = 'YOUR_API_KEY';
exchange.timeout = 30000;
exchange.verbose = true;
```

**Property Modification Flow:**

```mermaid
sequenceDiagram
    participant User
    participant ExchangeInstance as "Exchange Instance"
    participant BaseExchange as "BaseExchange Class"
    participant APIEndpoint as "Exchange API"
    
    User->>ExchangeInstance: new ccxt.binance({props})
    ExchangeInstance->>BaseExchange: constructor(userConfig)
    BaseExchange-->>ExchangeInstance: deepExtend defaults with userConfig
    
    User->>ExchangeInstance: exchange.apiKey = 'KEY'
    
    User->>ExchangeInstance: exchange.fetchTicker('BTC/USDT')
    ExchangeInstance->>BaseExchange: Apply properties to Request
    BaseExchange->>APIEndpoint: HTTP Request (Headers, Proxy, Timeout)
    APIEndpoint-->>BaseExchange: Response
    BaseExchange-->>ExchangeInstance: Normalized Data
    ExchangeInstance-->>User: Ticker Data
```

**Sources:** [js/src/base/Exchange.js:61-125](), [js/src/base/Exchange.d.ts:12-134]()

## Property Inheritance and Override

Exchange implementations inherit properties from the base `BaseExchange` class and can override defaults in their `describe()` method.

```mermaid
graph TB
    BASE["BaseExchange Class<br/>(js/src/base/Exchange.js)"]
    DERIVED["Derived Exchange<br/>(e.g., binance.ts)"]
    DESCRIBE["Describe() Method"]
    USER["User Configuration"]
    FINAL["Final Instance Properties"]
    
    BASE -->|"Default properties<br/>(timeout: 10000)"| DERIVED
    DERIVED -->|"Exchange-specific<br/>overrides"| DESCRIBE
    DESCRIBE -->|"Merged config"| FINAL
    USER -->|"Constructor config"| FINAL
```

**Priority Order (highest to lowest):**
1. Direct property assignment after instantiation.
2. Constructor configuration object.
3. Exchange-specific defaults from `describe()`.
4. Base `Exchange` class defaults.

**Sources:** [js/src/base/Exchange.js:61-125](), [go/v4/exchange_generated.go:6-16]()

## Complete Properties Reference Table

| Property | Type | Default | Category | Description |
|----------|------|---------|----------|-------------|
| `apiKey` | string | undefined | Auth | Public API key [js/src/base/Exchange.d.ts:77]() |
| `secret` | string | undefined | Auth | Secret key for signing [js/src/base/Exchange.d.ts:78]() |
| `timeout` | integer | 10000 | Network | HTTP timeout (ms) [js/src/base/Exchange.js:111]() |
| `proxyUrl` | string | undefined | Network | Proxy URL [js/src/base/Exchange.js:66]() |
| `userAgent` | string | varies | Network | Custom User-Agent [js/src/base/Exchange.js:74]() |
| `enableRateLimit` | boolean | false | Rate Limit | Enable throttling [js/src/base/Exchange.js:158]() |
| `rateLimit` | integer | 2000 | Rate Limit | Milliseconds between requests [js/src/base/Exchange.d.ts:155]() |
| `verbose` | boolean | false | Debug | Detailed logging [js/src/base/Exchange.js:112]() |
| `options` | object | {} | Custom | Exchange-specific settings [js/src/base/Exchange.d.ts:15]() |
| `isSandboxModeEnabled` | boolean | false | Mode | Enable testnet [js/src/base/Exchange.js:62]() |

**Sources:** [js/src/base/Exchange.js:61-160](), [js/src/base/Exchange.d.ts:12-200](), [go/v4/exchange_generated.go:6-16]()

---

# Page: The describe() Method

# The describe() Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)

</details>



This document explains the `describe()` method, which is the foundational method that each exchange implementation must define to declare its metadata, capabilities, API endpoints, and configuration. It serves as the blueprint for how the exchange instance behaves and interacts within the CCXT library.

For information about exchange properties that are configurable and set at runtime, see [Exchange Properties](#5.1). For details on specific exchange implementations that override or extend describe(), see [Exchange Implementations](#6).

---

## Overview

The `describe()` method:
- Returns a descriptor object (dictionary or map) representing the exchange’s metadata, available API endpoints, supported features, options, and URLs [cs/ccxt/base/Exchange.BaseMethods.cs:9-11]().
- Is implemented uniquely by each exchange class to expose its identity and API capabilities [cs/ccxt/exchanges/hyperliquid.cs:8-10]().
- Is called and processed during exchange instance initialization (construction).
- Enables the base Exchange class to generate implicit REST API methods automatically from the defined endpoints.
- Declares the exchange’s support for unified API features via the `has` field [python/ccxt/bybit.py:45-160]().

### Purpose and Data Flow

When an exchange instance is created, the following flow occurs:

1. The constructor of the base Exchange class calls the exchange’s `describe()` method.
2. The returned descriptor is deeply merged (`deepExtend`) with the base descriptor defaults [cs/ccxt/exchanges/hyperliquid.cs:10]().
3. The `api` field inside the descriptor is processed by the library's internal API definition logic.
4. Implicit methods for calling exchange API endpoints are created based on the `api` structure.
5. Properties such as `id`, `name`, `rateLimit`, `has`, `urls`, and others are assigned to the exchange instance [cs/ccxt/base/Exchange.BaseMethods.cs:12-21]().
6. User customizations in `options` can override defaults.
7. The exchange object is now ready for use with both implicit API calls and implemented unified methods.

---

## Descriptor Structure Diagram

Title: "Exchange Descriptor Data Flow"
```mermaid
graph TB
    subgraph "Exchange Class"
        DESCRIBE["describe() method"]
        DESCRIPTOR["Exchange Descriptor Object"]
    end
    
    subgraph "Descriptor Fields"
        META["Metadata<br/>id, name, countries, version"]
        RATE["Rate Limiting<br/>rateLimit, enableRateLimit"]
        URLS["URLs<br/>api, www, doc, logo"]
        API["API Endpoints<br/>public, private"]
        HAS["Capabilities Declaration<br/>has object"]
        TIME["Timeframes<br/>timeframes object"]
        OPTS["Options<br/>options object"]
    end
    
    subgraph "Base Exchange Processing"
        CONSTRUCT["Exchange Constructor"]
        DEFINE["Internal API Definition Logic"]
        IMPLICIT["Implicit API Methods<br/>publicGetTicker()<br/>privatePostOrder()"]
    end
    
    DESCRIBE -->|returns| DESCRIPTOR
    DESCRIPTOR --> META
    DESCRIPTOR --> RATE
    DESCRIPTOR --> URLS
    DESCRIPTOR --> API
    DESCRIPTOR --> HAS
    DESCRIPTOR --> TIME
    DESCRIPTOR --> OPTS
    
    DESCRIPTOR -->|processed by| CONSTRUCT
    API -->|processed by| DEFINE
    DEFINE -->|generates| IMPLICIT
```

*This diagram illustrates how the describe() method returns the descriptor object, listing key fields. The constructor processes this descriptor, generating implicit API methods from the `api` endpoints.*

Sources: [cs/ccxt/base/Exchange.BaseMethods.cs:9-245](), [cs/ccxt/exchanges/hyperliquid.cs:8-114](), [python/ccxt/bybit.py:35-160]()

---

## Core Descriptor Fields

### Identity Fields

| Field    | Type    | Description                                           |
|----------|---------|-----------------------------------------------------|
| `id`     | string  | Unique lowercase identifier for the exchange [cs/ccxt/base/Exchange.BaseMethods.cs:12]() |
| `name`   | string  | Human-readable exchange name [cs/ccxt/base/Exchange.BaseMethods.cs:13]() |
| `countries` | array  | ISO country codes where the exchange operates [cs/ccxt/base/Exchange.BaseMethods.cs:14]() |
| `version`| string  | API version used by the exchange [cs/ccxt/exchanges/hyperliquid.cs:14]() |
| `certified`| boolean | Whether the exchange is CCXT certified [cs/ccxt/base/Exchange.BaseMethods.cs:19]() |
| `pro`    | boolean | Whether the exchange is part of CCXT Pro [cs/ccxt/base/Exchange.BaseMethods.cs:20]() |

```csharp
// Example from hyperliquid.cs
{
    "id", "hyperliquid"
    "name", "Hyperliquid"
    "version", "v1"
    "certified", true
}
```

### URLs Object

The `urls` field contains important URLs related to the exchange for various usage scenarios [cs/ccxt/exchanges/hyperliquid.cs:132-146]().

| Key       | Type          | Description                         |
|-----------|---------------|-----------------------------------|
| `logo`    | string        | URL of the exchange logo image    |
| `api`     | string/object | Base URL(s) for API endpoints     |
| `www`     | string        | Exchange website URL               |
| `doc`     | string/array  | Links to API documentation        |
| `test`    | string/object | Testnet or sandbox API URLs       |
| `fees`    | string        | URL to fee schedule                |
| `referral`| string        | Referral or affiliate link         |

Example from `hyperliquid.cs` [cs/ccxt/exchanges/hyperliquid.cs:132-146]():

```csharp
{ "urls", new Dictionary<string, object>() {
    { "logo", "https://github.com/..." },
    { "api", new Dictionary<string, object>() {
        { "public", "https://api.{hostname}" },
        { "private", "https://api.{hostname}" },
    } },
    { "www", "https://hyperliquid.xyz" },
    { "doc", "https://hyperliquid.gitbook.io/..." },
} }
```

### Rate Limiting Configuration

| Field           | Type    | Description                                 |
|-----------------|---------|---------------------------------------------|
| `rateLimit`     | integer | Minimum milliseconds between API requests [cs/ccxt/base/Exchange.BaseMethods.cs:16]() |
| `enableRateLimit`| boolean | Whether internal rate-limiting is enabled [cs/ccxt/base/Exchange.BaseMethods.cs:15]() |
| `rateLimiterAlgorithm`| string | Algorithm used (e.g., leaky bucket) [cs/ccxt/base/Exchange.BaseMethods.cs:17]() |

---

## API Endpoints Definition

The `api` property is a nested object defining available API endpoints grouped by accessibility (`public` or `private`) and HTTP methods (`get`, `post`, `put`, `delete`). This field is critical for generating implicit API methods [cs/ccxt/exchanges/hyperliquid.cs:147-150]().

### API Structure

Title: "API Endpoint Hierarchy"
```mermaid
graph LR
    API["api object"]
    PUBLIC["public (unauthenticated)"]
    PRIVATE["private (authenticated)"]
    
    GET["get: []"]
    POST["post: []"]
    PUT["put: []"]
    DELETE["delete: []"]
    
    METHODS["Endpoint paths<br/>'info'<br/>'exchangeInfo'<br/>'order'"]
    
    API --> PUBLIC
    API --> PRIVATE
    
    PUBLIC --> GET
    PUBLIC --> POST
    PRIVATE --> GET
    PRIVATE --> POST
    PRIVATE --> PUT
    PRIVATE --> DELETE
    
    GET --> METHODS
    POST --> METHODS
```

Example snippet from `hyperliquid.cs` [cs/ccxt/exchanges/hyperliquid.cs:147-151]():

```csharp
{ "api", new Dictionary<string, object>() {
    { "public", new Dictionary<string, object>() {
        { "post", new Dictionary<string, object>() {
            { "info", new Dictionary<string, object>() { { "cost", 20 } } },
        } }
    } }
} }
```

---

## Implicit API Method Generation

The `api` descriptor is parsed by the base Exchange class to create implicit methods which internally perform HTTP requests.

### Implicit Method Naming Convention

The resulting method name is composed as:
`{accessibility}{HTTPMethod}{EndpointPathCapitalized}`

For example, given an endpoint `'info'` in `api.public.post`, the method generated is `publicPostInfo()`.

---

## Capabilities Declaration (`has` Object)

The `has` field declares which unified API features and methods the exchange supports. It is a key mechanism for introspection of exchange capabilities [cs/ccxt/base/Exchange.BaseMethods.cs:23-245]().

### `has` Object Structure Example

The base class provides a default `has` map with many features set to `null` or `true`/`false` [cs/ccxt/base/Exchange.BaseMethods.cs:23-245](). Specific exchanges override these values [python/ccxt/okx.py:52-159]().

| Value       | Description                           |
|-------------|-------------------------------------|
| `true`      | Feature is natively supported       |
| `false`     | Feature is not supported             |
| `'emulated'`| Feature is emulated in CCXT [cs/ccxt/base/Exchange.BaseMethods.cs:93]() |
| `null`      | Support is unknown or untested       |

Example from `okx.py` [python/ccxt/okx.py:52-60]():
```python
'has': {
    'spot': True,
    'margin': True,
    'swap': True,
    'future': True,
    'option': True,
    'addMargin': True,
    'borrowCrossMargin': True,
}
```

---

## Timeframes Configuration

Exchanges offering OHLCV (candlestick) data declare supported timeframes via the `timeframes` object [cs/ccxt/exchanges/hyperliquid.cs:115-130]().

Example from `hyperliquid.cs`:
```csharp
{ "timeframes", new Dictionary<string, object>() {
    { "1m", "1m" },
    { "5m", "5m" },
    { "1h", "1h" },
    { "1d", "1d" },
} }
```

When the user requests `fetchOHLCV(symbol, '1h')`, the exchange uses this mapping to translate the unified timeframe to the exchange-specific string.

---

## Options Object

The `options` field encapsulates exchange-specific default settings and controls behavior that may alter API calls or data handling. Common options include `defaultType` (e.g., 'spot', 'swap') and `networks`.

---

## Relationship to Unified API

The `describe()` method acts as the declarative bridge connecting the exchange's raw REST API to CCXT's unified API methods.

Title: "Natural Language to Code Entity Space"
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        CONCEPT_FEAT["Feature Support"]
        CONCEPT_ENDP["API Endpoints"]
        CONCEPT_META["Exchange Metadata"]
    end

    subgraph "Code Entities (ccxt namespace)"
        DESC["BaseExchange.describe()"]
        HAS_MAP["BaseExchange.has dictionary"]
        URLS_MAP["BaseExchange.urls dictionary"]
        WRAPPERS["Exchange.Wrappers.cs (Unified Methods)"]
    end

    CONCEPT_FEAT -.-> HAS_MAP
    CONCEPT_ENDP -.-> DESC
    CONCEPT_META -.-> URLS_MAP
    DESC --> HAS_MAP
    DESC --> URLS_MAP
    WRAPPERS --> DESC
```

**Explanation:**
- The `has` field from `describe()` lets unified API methods (like `fetchMarkets`) detect supported features [cs/ccxt/base/Exchange.Wrappers.cs:14-18]().
- Exchange classes override unified methods, providing logic that often calls implicit methods generated from the `api` descriptor.
- The `BaseExchange` class provides the default structure in `Exchange.BaseMethods.cs` [cs/ccxt/base/Exchange.BaseMethods.cs:9-11]().

Sources:
- [cs/ccxt/base/Exchange.BaseMethods.cs:9-245]()
- [cs/ccxt/base/Exchange.Wrappers.cs:14-18]()
- [python/ccxt/bybit.py:35-160]()
- [cs/ccxt/exchanges/hyperliquid.cs:8-150]()

---

## Descriptor Inheritance and Extension

CCXT supports inheritance of descriptors via `deepExtend()`. Derived or variant exchanges extend base exchange descriptors to avoid code duplication [cs/ccxt/exchanges/hyperliquid.cs:10]().

Title: "Descriptor Inheritance Flow"
```mermaid
graph TD
    BASE["BaseExchange.describe()"]
    IMPL["Exchange Class (e.g. okx.py)"]
    EXTEND["deep_extend / deepExtend"]
    RESULT["Final Exchange Descriptor"]

    BASE --> EXTEND
    IMPL -- "Overrides and provides new dict" --> EXTEND
    EXTEND --> RESULT
```

Example (`okx.py` extending `Exchange`) [python/ccxt/okx.py:43-44]():
```python
def describe(self) -> object:
    return self.deep_extend(super(okx, self).describe(), {
        'id': 'okx',
        'name': 'OKX',
        # ... specific overrides
    })
```

Sources:
- [cs/ccxt/exchanges/hyperliquid.cs:10]()
- [python/ccxt/okx.py:43-44]()
- [python/ccxt/bybit.py:35-36]()

---

# Page: Rate Limiting and Throttling

# Rate Limiting and Throttling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page documents CCXT's built-in rate limiting and throttling mechanisms that prevent exceeding exchange API rate limits. The library implements token-based algorithms to automatically delay requests when necessary, protecting users from being temporarily or permanently banned by exchanges.

---

## Overview

Rate limiting is the practice of controlling the frequency of API requests to comply with exchange-imposed limits. Exchanges enforce rate limits to prevent server overload, ensure fair resource distribution, and protect against abusive behavior.

CCXT provides automatic rate limiting that throttles requests before they are sent. When enabled, the library tracks request frequency and introduces delays to stay within limits.

By default, CCXT uses a **leaky bucket** rate limiter that releases requests at a steady, fixed rate. Users can optionally switch to a **rolling window** rate limiter by setting the `rateLimiterAlgorithm` option.

**Sources:** [js/src/base/Exchange.js:127-130](), [python/ccxt/bybit.py:41-42](), [python/ccxt/async_support/bybit.py:41-42]()

---

## Configuration Properties

The `BaseExchange` class exposes several properties for controlling rate limiting behavior:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enableRateLimit` | boolean | `false` | Master switch to enable/disable automatic rate limiting |
| `rateLimit` | integer | `2000` | Default delay between requests in milliseconds |
| `rateLimiterAlgorithm` | string | `'leakyBucket'` | Algorithm to use: `'leakyBucket'` or `'rollingWindow'` |
| `rollingWindowSize` | integer | `60000` | Time window size in milliseconds (for rolling window algorithm) |

Each exchange implementation overrides the default `rateLimit` value in its `describe()` method to match the exchange's specific requirements.

```javascript
// Example from Bybit implementation
// [python/ccxt/bybit.py:41-42]
'rateLimit': 20, // 20ms between requests
```

**Sources:** [js/src/base/Exchange.js:127-130](), [python/ccxt/bybit.py:41-42](), [python/ccxt/async_support/bybit.py:41-42]()

---

## Rate Limiting Algorithms

CCXT supports two primary algorithms for managing request flow.

### Leaky Bucket Algorithm (Default)

The **leaky bucket** algorithm releases requests at a steady, fixed rate, smoothing out bursts over time.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Burst["Burst of User Calls"]
        Smooth["Steady Stream to Exchange"]
    end

    subgraph "Code Entity Space"
        [Throttler] --> |"refillRate = 1/rateLimit"| [TokenBucket]
        [BaseExchange.throttle] --> [Throttler]
        [Throttler] --> |"wait if tokens < cost"| [sleep]
    end

    Burst --> [BaseExchange.throttle]
    [sleep] --> Smooth
```
**Leaky Bucket Code Association Diagram**

1.  **Queueing**: Requests are managed by a `Throttler` instance.
2.  **Constant Release**: Requests are released based on a `refillRate` calculated as `1 / rateLimit`.
3.  **Delay Calculation**: If a request arrives too soon, the system calculates the required wait time and invokes `sleep`.

**Sources:** [js/src/base/Exchange.js:33-35](), [python/ccxt/async_support/bybit.py:41-42]()

### Rolling Window Algorithm (Optional)

The **rolling window** algorithm enforces a maximum number of requests within a fixed time window (e.g., 50 requests per 10 seconds).

```mermaid
graph TD
    [UserRequest] --> [CheckWindow]
    [CheckWindow] --> [RequestHistory]
    [RequestHistory] --> [CountInWindow]
    [CountInWindow] --> |"Count < Limit"| [Allow]
    [CountInWindow] --> |"Count >= Limit"| [WaitUntilOldestExpires]
```
**Rolling Window Logic Flow**

1.  **Window Definition**: Defined by `rollingWindowSize`.
2.  **Request Tracking**: The system maintains a history of request timestamps.
3.  **Burst Support**: Allows rapid-fire requests until the window capacity is reached.

**Sources:** [js/src/base/Exchange.js:127-130]()

---

## Throttling Implementation

CCXT provides different implementations depending on the language and concurrency model.

### Asynchronous Throttling (JavaScript/TypeScript, Python Async)

Async implementations use a `Throttler` class to manage the token bucket without blocking the event loop.

```mermaid
sequenceDiagram
    participant U as User Code
    participant E as BaseExchange Instance
    participant T as Throttler
    participant TB as TokenBucket

    U->>E: await fetchTicker()
    E->>T: await throttle(cost)
    T->>TB: checkTokens(cost)
    alt Not enough tokens
        T->>T: await sleep(calculatedDelay)
    end
    T->>TB: subtractTokens(cost)
    T-->>E: proceed
    E->>E: _httpFetch()
```
**Asynchronous Throttling Sequence**

In JavaScript, the `BaseExchange` class imports `Throttler` from internal functions to manage this lifecycle.

**Sources:** [js/src/base/Exchange.js:33-35](), [python/ccxt/async_support/bybit.py:33-35]()

---

## Request Cost System

Different API endpoints have different weights or "costs". CCXT allows exchanges to define these costs so the throttler can adjust accordingly.

### Defining Costs in `describe()`

Exchanges specify costs in their API definition. For example, a standard private trade might cost more than a public ticker fetch.

```python
# Conceptual cost mapping in Exchange describe()
'api': {
    'public': {
        'get': {
            'ticker': 1,
            'orderBook': 2,
        },
    },
    'private': {
        'post': {
            'order': 5,
        },
    },
}
```

When `fetchTicker` is called, it implicitly passes `cost: 1` to the `throttle()` method. When `createOrder` is called, it passes `cost: 5`.

**Sources:** [python/ccxt/bybit.py:45-160](), [python/ccxt/async_support/bybit.py:45-160]()

---

## Error Handling: `RateLimitExceeded`

Despite local throttling, exchanges may still return rate limit errors (HTTP 429 or 403) due to:
1.  Multiple instances of CCXT using the same API key.
2.  Network latency causing requests to arrive in bursts.
3.  IP-based limits that CCXT cannot track perfectly.

CCXT maps these exchange responses to the `RateLimitExceeded` exception.

| Exception | Base Class | Description |
|-----------|------------|-------------|
| `RateLimitExceeded` | `DDoSProtection` | Thrown when the exchange explicitly rejects a request for being too frequent |

**Sources:** [js/src/base/Exchange.js:21](), [python/ccxt/bybit.py:25](), [js/ccxt.js:39]()

---

## Best Practices

1.  **Enable the Limiter**: Always set `enableRateLimit: true` in production environments.
2.  **Use Async gathered calls**: In JavaScript and Python Async, using `Promise.all` or `asyncio.gather` allows the `Throttler` to optimally sequence your requests.
3.  **Monitor `rateLimit`**: If you encounter `RateLimitExceeded` frequently, manually increase the `rateLimit` property in the constructor to add a safety buffer.

```javascript
const exchange = new ccxt.binance({
    'enableRateLimit': true,
    'rateLimit': 100, // Override default if needed
});
```

**Sources:** [js/src/base/Exchange.js:127-130](), [python/ccxt/bybit.py:41-42]()

---

# Page: Market ID vs Symbol Conversion

# Market ID vs Symbol Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page explains the crucial distinction between exchange-specific market IDs and CCXT's unified symbols. It details how CCXT handles the conversion between these two representations, which is fundamental for interacting with various exchanges through a standardized API.

## Purpose and Scope

CCXT aims to provide a unified API for interacting with numerous cryptocurrency exchanges. A key aspect of this unification is standardizing market representation. This page covers:
- The difference between exchange market IDs and CCXT unified symbols.
- The internal mechanisms CCXT uses to map between these two.
- The importance of this conversion for consistent data access.
- How market data is loaded and stored within the `Exchange` class.

## Market ID vs. Unified Symbol

Every exchange has its own way of identifying trading pairs, often referred to as "market IDs" or "instrument IDs". These IDs can vary significantly in format and naming conventions.

**Examples of Exchange Market IDs:**
- **Binance:** `BTCUSDT`, `ETHBTC` [[js/src/base/Exchange.js:33-35]]()
- **Kraken:** `XBTUSD`, `ETHXBT`
- **Bybit:** `BTCUSD`, `ETHUSDT` (for inverse and USDT perpetuals respectively) [[ts/src/bybit.ts:145-156]]()
- **Coinbase Pro:** `BTC-USD`, `ETH-BTC`

CCXT unifies these diverse market IDs into a consistent "symbol" format, typically `BASE/QUOTE:SETTLEMENT` (for futures/options) or `BASE/QUOTE` (for spot). This allows users to interact with different exchanges using the same symbol notation.

**Examples of CCXT Unified Symbols:**
- `BTC/USDT` (for spot markets)
- `ETH/BTC` (for spot markets)
- `BTC/USD:BTC` (for inverse perpetual futures where BTC is the settlement currency)
- `ETH/USDT:USDT` (for USDT perpetual futures where USDT is the settlement currency)

The conversion between these two forms is handled internally by CCXT, primarily within the `BaseExchange` class.

**Sources:** [js/src/base/Exchange.js:58-60](), [ts/src/bybit.ts:19-25](), [ts/src/okx.ts:18-24]()

## Market Data Loading and Storage

The `Exchange` class manages market information, including the mapping between exchange IDs and unified symbols. This data is typically loaded once when an exchange instance is initialized or when `loadMarkets()` is called.

### `loadMarkets()` Method

The `loadMarkets()` method is responsible for fetching all available trading markets from an exchange and normalizing them into CCXT's unified `Market` structure. This method populates several internal dictionaries for efficient lookup.

**Market Loading Flow**
```mermaid
graph TD
    A["User calls exchange.loadMarkets()"] --> B{"Markets already loaded?"};
    B -- "Yes" --> C["Return cached markets"];
    B -- "No" --> D["fetchMarkets()"];
    D --> E["Parse and normalize raw market data"];
    E --> F["Populate internal market dictionaries"];
    F --> G["Return normalized markets"];
```

**Sources:** [js/src/base/Exchange.js:1895-1920](), [dist/cjs/src/base/Exchange.js:1895-1920]()

### Internal Market Dictionaries

The `BaseExchange` class stores market information in several key dictionaries to facilitate quick lookups and conversions:

- `markets`: A dictionary where keys are unified symbols (e.g., `BTC/USDT`) and values are the full `Market` objects. [[js/src/base/Exchange.js:123-125]]()
- `markets_by_id`: A dictionary where keys are exchange-specific market IDs (e.g., `BTCUSDT`) and values are the full `Market` objects. [[js/src/base/Exchange.js:126-128]]()
- `symbols`: A list of all unified symbols. [[js/src/base/Exchange.js:129-131]]()
- `ids`: A list of all exchange-specific market IDs. [[js/src/base/Exchange.js:132-134]]()

These dictionaries are crucial for the conversion process.

**Internal Data Structures Mapping**
```mermaid
graph TD
    A["Normalized Market Object"] --> B["markets<br/>{ 'BTC/USDT': MarketObject }"];
    A --> C["markets_by_id<br/>{ 'BTCUSDT': MarketObject }"];
    A --> D["symbols<br/>[ 'BTC/USDT', 'ETH/USDT' ]"];
    A --> E["ids<br/>[ 'BTCUSDT', 'ETHUSDT' ]"];
```

**Sources:** [js/src/base/Exchange.js:123-134](), [dist/cjs/src/base/Exchange.js:123-134]()

## Conversion Functions

CCXT provides several helper functions within the `Exchange` class to handle the conversion between market IDs and symbols. These functions leverage the internal market dictionaries.

### `marketId(symbol)`

This function takes a unified `symbol` and returns the corresponding exchange-specific `marketId`.

```javascript
// Example usage
const exchange = new ccxt.binance();
await exchange.loadMarkets();
const marketId = exchange.marketId('BTC/USDT'); // Returns 'BTCUSDT'
```

**Implementation Details:**
1. Looks up the `symbol` in the `markets` dictionary to get the `Market` object.
2. Extracts the `id` property from the `Market` object.
3. Throws `BadSymbol` if the symbol is not found.

**Sources:** [js/src/base/Exchange.js:2000-2010](), [dist/cjs/src/base/Exchange.js:2000-2010]()

### `symbol(marketId)`

This function takes an exchange-specific `marketId` and returns the corresponding unified `symbol`.

```javascript
// Example usage
const exchange = new ccxt.binance();
await exchange.loadMarkets();
const symbol = exchange.symbol('BTCUSDT'); // Returns 'BTC/USDT'
```

**Implementation Details:**
1. Looks up the `marketId` in the `markets_by_id` dictionary to get the `Market` object.
2. Extracts the `symbol` property from the `Market` object.
3. Throws `BadSymbol` if the market ID is not found.

**Sources:** [js/src/base/Exchange.js:2012-2022](), [dist/cjs/src/base/Exchange.js:2012-2022]()

### `market(symbolOrId)`

This is a versatile function that can accept either a unified `symbol` or an exchange-specific `marketId` and returns the full `Market` object.

```javascript
// Example usage
const exchange = new ccxt.binance();
await exchange.loadMarkets();
const btcUsdtMarket = exchange.market('BTC/USDT'); // By symbol
const ethBtcMarket = exchange.market('ETHBTC');   // By marketId
```

**Implementation Details:**
1. First attempts to find the market using `symbolOrId` as a unified symbol in the `markets` dictionary.
2. If not found, it then attempts to find the market using `symbolOrId` as an exchange ID in the `markets_by_id` dictionary.
3. If still not found, it throws a `BadSymbol` error. [[js/src/base/errors.js:21-21]]()

**Sources:** [js/src/base/Exchange.js:1988-1998](), [dist/cjs/src/base/Exchange.js:1988-1998]()

## Data Flow for Market Conversion

The following diagram illustrates the data flow when a user requests market information or performs an operation using a unified symbol.

**Request Transformation Sequence**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Exchange as "Exchange Instance<br/>(e.g., binance)"
    participant BaseExchange as "Base Exchange Class"
    participant MarketData as "Internal Market Data<br/>(markets, markets_by_id)"

    User->>Exchange: fetchTicker('BTC/USDT')
    Exchange->>BaseExchange: fetchTicker('BTC/USDT')
    BaseExchange->>MarketData: Lookup 'BTC/USDT' in markets
    MarketData-->>BaseExchange: MarketObject { id: 'BTCUSDT', symbol: 'BTC/USDT', ... }
    BaseExchange->>BaseExchange: Extract marketId 'BTCUSDT'
    BaseExchange->>Exchange: Call exchange-specific API with 'BTCUSDT'
    Exchange-->>BaseExchange: Raw ticker data for 'BTCUSDT'
    BaseExchange->>BaseExchange: Normalize raw ticker data to unified format
    BaseExchange-->>Exchange: Unified Ticker Object
    Exchange-->>User: Unified Ticker Object
```

**Sources:** [js/src/base/Exchange.js:1988-2022](), [dist/cjs/src/base/Exchange.js:1988-2022]()

## Importance of Market Conversion

The market ID to symbol conversion is critical for:

- **Unified API:** Allows users to write exchange-agnostic code using standardized symbols.
- **Readability:** Unified symbols like `BTC/USDT` are generally more human-readable than arbitrary exchange IDs.
- **Error Handling:** CCXT can detect invalid symbols or IDs early and throw a `BadSymbol` error, preventing requests to the exchange with incorrect parameters. [[js/src/base/errors.js:21-21]]()
- **Data Consistency:** Ensures that market data returned by `fetchMarkets()`, `fetchTicker()`, `fetchOrderBook()`, etc., is always in a consistent, unified format, regardless of the underlying exchange's native representation.

Without this robust conversion mechanism, users would need to manually manage exchange-specific market IDs, defeating the purpose of a unified API library like CCXT.

## Conclusion

The distinction and conversion between exchange market IDs and CCXT unified symbols are foundational to the library's design. By abstracting away the inconsistencies of various exchange APIs, CCXT provides a powerful and user-friendly interface for cryptocurrency trading. The `loadMarkets()` method and the internal market dictionaries, along with helper functions like `marketId()`, `symbol()`, and `market()`, are key components in achieving this unification.

**Sources:**
- [js/src/base/Exchange.js:123-134]()
- [js/src/base/Exchange.js:1895-1920]()
- [js/src/base/Exchange.js:1988-1998]()
- [js/src/base/Exchange.js:2000-2010]()
- [js/src/base/Exchange.js:2012-2022]()
- [dist/cjs/src/base/Exchange.js:123-134]()
- [dist/cjs/src/base/Exchange.js:1895-1920]()
- [dist/cjs/src/base/Exchange.js:1988-1998]()
- [dist/cjs/src/base/Exchange.js:2000-2010]()
- [dist/cjs/src/base/Exchange.js:2012-2022]()
- [ts/src/bybit.ts:19-25]()
- [ts/src/okx.ts:18-24]()

---

# Page: Response Parsing and Normalization

# Response Parsing and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)

</details>



## Purpose and Scope

This document explains how CCXT transforms raw API responses from cryptocurrency exchanges into standardized, unified data structures. Every exchange returns data in its own format with exchange-specific field names, data types, and conventions. CCXT's response parsing system normalizes these disparate formats into consistent structures that work uniformly across all 100+ supported exchanges.

This page covers the internal parsing pipeline, the `safe*` method family for extracting values, the string-based arithmetic layer using the `Precise` class, and the final conversion to user-facing data structures. For information about the unified data structure definitions themselves, see [Data Structures](#4.4). For details on converting between exchange-specific market IDs and unified symbols, see [Market ID vs Symbol Conversion](#5.4).

---

## The Parsing Pipeline Overview

CCXT's response parsing follows a multi-stage pipeline that ensures type safety, precision, and consistency across all programming languages (TypeScript, JavaScript, Python, PHP, C#, Go, Java).

Title: Response Parsing Pipeline
```mermaid
graph TB
    subgraph "Exchange Layer"
        RAW["Raw API Response<br/>(JSON from exchange)"]
    end
    
    subgraph "Extraction Layer"
        SAFE["safe* Methods<br/>safeString, safeNumber, etc."]
    end
    
    subgraph "Internal Processing Layer"
        STRING["String-Based Values<br/>(Precise class arithmetic)"]
        CALC["Precise Calculations<br/>stringGt, stringAdd, etc."]
    end
    
    subgraph "Conversion Layer"
        PARSE["parseNumber()<br/>String → Float/String"]
    end
    
    subgraph "Output Layer"
        UNIFIED["Unified Structure<br/>(Order, Trade, Ticker, etc.)"]
    end
    
    RAW --> SAFE
    SAFE --> STRING
    STRING --> CALC
    CALC --> PARSE
    PARSE --> UNIFIED
    
    SAFE -.->|"Extract: trade['price']"| STRING
    STRING -.->|"Internal: '1234.56'"| CALC
    CALC -.->|"Computed: '1234.56'"| PARSE
    PARSE -.->|"User: 1234.56 or '1234.56'"| UNIFIED
```

Sources: [ts/src/bybit.ts:18-19](), [cs/ccxt/base/Exchange.BaseMethods.cs:155-156](), [cs/ccxt/base/Exchange.Wrappers.cs:124-128]()

---

## The safe* Method Family

The `safe*` methods are fundamental to CCXT's parsing infrastructure. They safely extract values from dictionaries/objects without throwing exceptions when keys don't exist, ensuring cross-language compatibility.

### Available safe* Methods

| Method | Purpose | Return Type | File Reference |
|--------|---------|-------------|----------------|
| `safeString` | Extract string values | String | [cs/tests/Generated/Base/tests.init.cs:30]() |
| `safeNumber` | Extract numeric values | Number/String | [cs/tests/Generated/Base/tests.init.cs:30]() |
| `safeInteger` | Extract integer values | Integer | [cs/tests/Generated/Base/tests.init.cs:30]() |
| `safeTimestamp` | Extract and convert UNIX timestamps | Integer | [cs/tests/Generated/Base/tests.init.cs:31]() |
| `safeBool` | Extract boolean values | Boolean | [cs/tests/Generated/Base/tests.init.cs:30]() |
| `safeValue` | Extract any value type | Any | [cs/tests/Generated/Base/tests.init.cs:30]() |

### Multi-Key safe* Methods

For searching across multiple possible keys, CCXT provides methods like `safeString2`, `safeStringN`, and `safeInteger2`. This is critical because exchanges often change field names between API versions or use different names for the same data point (e.g., `q` vs `qty` vs `amount`).

Title: Code Entity Association - safe* Methods
```mermaid
graph LR
    subgraph "BaseExchange Class"
        BE["BaseExchange"]
        SM["safeMethods"]
        ST["safeTicker"]
    end
    
    subgraph "Tests"
        TI["tests.init.cs"]
        TSM["testSafeMethods()"]
        TST["testSafeTicker()"]
    end
    
    TI --> TSM
    TI --> TST
    TSM -.->|"validates"| SM
    TST -.->|"validates"| ST
    BE --- SM
    BE --- ST
```

Sources: [cs/tests/Generated/Base/tests.init.cs:30-31](), [cs/ccxt/base/Exchange.BaseMethods.cs:155-160]()

---

## String-Based Internal Processing Layer

CCXT uses a string-based internal representation for all numeric values during parsing via the `Precise` class. This solves floating-point precision issues that plague financial calculations.

### The Precise Class

The `Precise` class provides string-based arbitrary-precision arithmetic. It is used to calculate values like `cost` (price * amount) without losing precision.

Title: Precise Arithmetic Data Flow
```mermaid
graph TB
    subgraph "Input Stage"
        RAW_PRICE["Raw Response<br/>price: '1234.567890123456'"]
        RAW_AMOUNT["Raw Response<br/>amount: '0.00000001'"]
    end
    
    subgraph "Extraction Stage"
        SAFE_PRICE["safeString(data, 'price')"]
        SAFE_AMOUNT["safeString(data, 'amount')"]
    end
    
    subgraph "Precise Logic"
        PRICE_STR["'1234.567890123456'"]
        AMOUNT_STR["'0.00000001'"]
        MUL["Precise.stringMul(price, amount)"]
        COST_STR["'0.000012345678901234'"]
    end
    
    subgraph "Output Stage"
        PARSE_COST["parseNumber(cost)"]
        FINAL_COST["0.000012345678901234"]
    end
    
    RAW_PRICE --> SAFE_PRICE
    RAW_AMOUNT --> SAFE_AMOUNT
    SAFE_PRICE --> PRICE_STR
    SAFE_AMOUNT --> AMOUNT_STR
    PRICE_STR --> MUL
    AMOUNT_STR --> MUL
    MUL --> COST_STR
    COST_STR --> PARSE_COST
    PARSE_COST --> FINAL_COST
```

Sources: [ts/src/bybit.ts:8](), [ts/src/okx.ts:7](), [cs/tests/Generated/Base/tests.init.cs:29]()

---

## Common Parser Methods

Each exchange implementation overrides standard parser methods to handle its specific API format. These methods are typically prefixed with `parse*`.

### Standard Parser Method Signatures

| Parser Method | Input | Output Structure | Reference |
|---------------|-------|------------------|-----------|
| `parseTrade` | Raw trade object | `Trade` | [ts/src/bybit.ts:10]() |
| `parseOrder` | Raw order object | `Order` | [ts/src/okx.ts:9]() |
| `parseTicker` | Raw ticker object | `Ticker` | [ts/src/gate.ts:8]() |
| `parseOHLCV` | Raw OHLCV list | `OHLCV` | [ts/src/bybit.ts:10]() |
| `parseBalance` | Raw balance object | `Balances` | [cs/ccxt/wrappers/hyperliquid.cs:162-166]() |

### Bulk Parser Methods

Bulk parsers iterate over arrays and call the singular parser method. For example, `parseTrades` calls `parseTrade` for each element in a list returned by the exchange.

Sources: [cs/ccxt/base/Exchange.Wrappers.cs:14-18](), [cs/ccxt/wrappers/hyperliquid.cs:44-48]()

---

## Static Response Testing

CCXT uses a comprehensive static testing system to ensure that parsers remain accurate even when exchange APIs change. These tests compare raw exchange responses (`httpResponse`) against the expected normalized output (`parsedResponse`).

### Static Test Example (Bybit)

The following structure is used in `ts/src/test/static/response/bybit.json` to validate the `fetchFundingRateHistory` method:

```json
{
  "method": "fetchFundingRateHistory",
  "httpResponse": {
    "result": {
      "list": [{ "symbol": "ZRXUSDT", "fundingRate": "-0.00010131" }]
    }
  },
  "parsedResponse": [
    {
      "symbol": "ZRX/USDT:USDT",
      "fundingRate": -0.00010131,
      "datetime": "2026-01-27T19:00:00.000Z"
    }
  ]
}
```

Title: Code Entity Association - Testing Pipeline
```mermaid
graph LR
    subgraph "Test Execution"
        TMC["testMainClass"]
        RSR["runStaticResponseTests()"]
        RST["runStaticRequestTests()"]
    end
    
    subgraph "Data Sources"
        SRESP["static/response/*.json"]
        SREQ["static/request/*.json"]
    end
    
    subgraph "Exchange Parsers"
        EX["bybit.ts / okx.ts"]
        PT["parseTrade()"]
        PO["parseOrder()"]
    end
    
    TMC --> RSR
    TMC --> RST
    RSR -.->|"loads"| SRESP
    RST -.->|"loads"| SREQ
    RSR -.->|"calls"| PT
    RSR -.->|"calls"| PO
    PT --- EX
    PO --- EX
```

Sources: [ts/src/test/static/response/bybit.json:5-75](), [cs/tests/Generated/TestMethods.cs:71-81](), [cs/tests/Generated/TestMethods.cs:152-164]()

---

## Timestamp Normalization

All timestamps in CCXT unified structures are normalized to **UTC milliseconds (integer)**.

### Conversion Logic
1. **Seconds to Milliseconds**: If an exchange returns seconds, `safeTimestamp` is used to multiply by 1000.
2. **ISO 8601 to Milliseconds**: Methods like `parse8601` convert string dates to integer timestamps.
3. **Consistency**: The `datetime` field in unified structures is always a string representation of the integer `timestamp` field.

Sources: [cs/tests/Generated/Base/tests.init.cs:23](), [ts/src/test/static/response/bybit.json:49-50]()

---

## Symbol and Market Resolution

A critical part of normalization is converting exchange-specific `marketId` (e.g., `ZRXUSDT`) into a CCXT `symbol` (e.g., `ZRX/USDT:USDT`).

- **Market Lookup**: Parsers use `this.safeSymbol(marketId)` which looks up the ID in the exchange's internal market registry.
- **Contextual Parsing**: When a `market` object is already known (e.g., passed as an argument to the parser), it is used to speed up resolution.

Sources: [ts/src/test/static/response/bybit.json:21-47](), [ts/src/test/static/request/bybit.json:14-16]()

---

# Page: Exchange Implementations

# Exchange Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/php/cli.php](examples/php/cli.php)
- [ts/src/binance.ts](ts/src/binance.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/hyperliquid.ts](ts/src/hyperliquid.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/pro/apex.ts](ts/src/pro/apex.ts)
- [ts/src/pro/binance.ts](ts/src/pro/binance.ts)
- [ts/src/pro/bingx.ts](ts/src/pro/bingx.ts)
- [ts/src/pro/bitmex.ts](ts/src/pro/bitmex.ts)
- [ts/src/pro/bybit.ts](ts/src/pro/bybit.ts)
- [ts/src/pro/cryptocom.ts](ts/src/pro/cryptocom.ts)
- [ts/src/pro/gate.ts](ts/src/pro/gate.ts)
- [ts/src/pro/hyperliquid.ts](ts/src/pro/hyperliquid.ts)
- [ts/src/pro/okx.ts](ts/src/pro/okx.ts)
- [ts/src/pro/p2b.ts](ts/src/pro/p2b.ts)
- [ts/src/pro/test/base/test.singleFlightWiring.ts](ts/src/pro/test/base/test.singleFlightWiring.ts)
- [ts/src/pro/toobit.ts](ts/src/pro/toobit.ts)
- [ts/src/test/static/currencies/binance.json](ts/src/test/static/currencies/binance.json)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/hyperliquid.json](ts/src/test/static/currencies/hyperliquid.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/binance.json](ts/src/test/static/markets/binance.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/hyperliquid.json](ts/src/test/static/markets/hyperliquid.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/binance.json](ts/src/test/static/request/binance.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/hyperliquid.json](ts/src/test/static/request/hyperliquid.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/binance.json](ts/src/test/static/response/binance.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/hyperliquid.json](ts/src/test/static/response/hyperliquid.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [ts/src/test/static/ws/bingx.json](ts/src/test/static/ws/bingx.json)
- [ts/src/test/static/ws/okx.json](ts/src/test/static/ws/okx.json)

</details>



This page documents how individual cryptocurrency exchanges are implemented in CCXT. It covers the architectural patterns, configuration structures, and implementation conventions used across all 100+ exchange integrations. For details on the base Exchange class architecture, see [Exchange Base Class](#5).

## Purpose and Scope

This document explains:
- How exchange classes extend the base Exchange class.
- The `describe()` method pattern and its configuration structure.
- API endpoint definitions and implicit method generation.
- Implementation conventions for unified API methods.
- Exchange-specific error mapping and rate limiting.
- Multi-market support (spot, margin, swap, future, option).

For details on which features are supported by each exchange, see [Exchange Features Matrix](#6.1). For a guide on implementing support for new exchanges, see [Adding New Exchanges](#6.2).

## Exchange Class Structure

Each exchange implementation is a TypeScript class that extends an abstract base (generated via the build system) and defines its configuration, API endpoints, and method implementations.

Title: Exchange Class Hierarchy
```mermaid
graph TB
    BaseExchange["Exchange Base Class<br/>(ts/src/base/Exchange.ts)"]
    AbstractBinance["abstract/binance.ts<br/>Generated API Methods"]
    Binance["binance.ts<br/>Implementation"]
    AbstractBybit["abstract/bybit.ts<br/>Generated API Methods"]
    Bybit["bybit.ts<br/>Implementation"]
    AbstractHyperliquid["abstract/hyperliquid.ts<br/>Generated API Methods"]
    Hyperliquid["hyperliquid.ts<br/>Implementation"]
    
    User["User Code"]
    UnifiedMethod["Unified Method Call<br/>exchange.fetchBalance()"]
    CustomMethod["Custom Method Call<br/>exchange.publicGetTicker()"]
    
    BaseExchange --> AbstractBinance
    AbstractBinance --> Binance
    BaseExchange --> AbstractBybit
    AbstractBybit --> Bybit
    BaseExchange --> AbstractHyperliquid
    AbstractHyperliquid --> Hyperliquid
    
    User --> UnifiedMethod
    User --> CustomMethod
    UnifiedMethod --> Binance
    CustomMethod --> AbstractBinance
    
    style BaseExchange stroke-dasharray: 5 5
```
Sources: [ts/src/binance.ts:6-20](), [ts/src/bybit.ts:5-18](), [ts/src/hyperliquid.ts:5-18]()

### Basic Structure
Each exchange implementation file follows a standard pattern where it overrides the `describe()` method to provide metadata and then implements unified API methods.

```typescript
// ts/src/binance.ts
import Exchange from './abstract/binance.js';

export default class binance extends Exchange {
    override describe (): any {
        return this.deepExtend (super.describe (), {
            'id': 'binance',
            'name': 'Binance',
            // ... configuration
        });
    }
    // Unified API implementations
    async fetchMarkets (params = {}) { ... }
}
```
Sources: [ts/src/binance.ts:20-23](), [ts/src/bybit.ts:18-21]()

## The describe() Method

The `describe()` method returns a configuration object that defines the exchange's identity, capabilities (`has`), API structure, and operational parameters.

Title: describe() Configuration Structure
```mermaid
graph TB
    describe["describe() Method"]
    
    subgraph "Exchange Identity"
        id["id: 'binance'"]
        name["name: 'Binance'"]
        certified["certified: true"]
        rateLimit["rateLimit: 50"]
    end
    
    subgraph "Capability Flags"
        has["has Object"]
        spot["spot: true"]
        swap["swap: true"]
        fetchBalance["fetchBalance: true"]
    end
    
    subgraph "API Structure"
        api["api Object"]
        public["public: { post: { info: ... } }"]
        private["private: { post: { exchange: ... } }"]
    end
    
    subgraph "URLs & Endpoints"
        urls["urls Object"]
        apiUrls["api: { public: '...' }"]
        doc["doc: '...'"]
    end
    
    describe --> id
    describe --> name
    describe --> certified
    describe --> rateLimit
    describe --> has
    describe --> api
    describe --> urls
    
    has --> spot
    has --> swap
    has --> fetchBalance
    
    api --> public
    api --> private
    
    urls --> apiUrls
    urls --> doc
```
Sources: [ts/src/binance.ts:21-175](), [ts/src/bybit.ts:19-144](), [ts/src/hyperliquid.ts:19-124]()

### Capability Flags (has Object)
The `has` object is a dictionary of boolean flags or strings (e.g., `'emulated'`) that tells the CCXT engine which features are available for a specific exchange implementation.

- `true`: The method is implemented and supported.
- `false`: The method is explicitly not supported by the exchange.
- `'emulated'`: The method is implemented by combining other API calls (e.g., `fetchTicker` emulated via `fetchTickers`).

Sources: [ts/src/binance.ts:30-144](), [ts/src/bybit.ts:30-144](), [ts/src/hyperliquid.ts:29-124]()

## API Endpoint Definitions

The `api` property defines all HTTP endpoints. CCXT's transpiler uses these definitions to generate implicit methods in the `abstract/` classes.

Title: API Definition to Implicit Methods
```mermaid
graph TB
    apiDefinition["api Object in describe()"]
    
    subgraph "API Structure (Hyperliquid Example)"
        public["public: { post: { info: 20 } }"]
        private["private: { post: { exchange: 20 } }"]
    end
    
    subgraph "Generated Code Entities"
        publicPostInfo["publicPostInfo()"]
        privatePostExchange["privatePostExchange()"]
    end
    
    apiDefinition --> public
    apiDefinition --> private
    
    public --> publicPostInfo
    private --> privatePostExchange
    
    style publicPostInfo fill:none
    style privatePostExchange fill:none
```
Sources: [ts/src/hyperliquid.ts:157-160](), [ts/src/binance.ts:21-22]()

### Implicit Method Naming
The pattern is `{type}{Method}{Path}`:
- **Type**: The key in the `api` object (e.g., `public`, `private`, `v5`).
- **Method**: The HTTP verb capitalized (e.g., `Get`, `Post`, `Put`, `Delete`).
- **Path**: The endpoint string converted to CamelCase.

For example, a `private` `post` to `order/create` on Bybit becomes `privatePostOrderCreate()`.
Sources: [ts/src/bybit.ts:19-20](), [ts/src/test/static/request/bybit.json:75]()

## Unified API Method Implementation

Unified methods provide standardized interfaces across all exchanges. Each exchange implements these methods by calling implicit API methods and normalizing the responses using `parse*` helper functions.

### Common Implementation Patterns
Exchanges like **Binance** and **Bybit** often need to route calls to different sub-APIs based on the `marketType` (spot, swap, future).

```typescript
// Example logic found in many implementations
const [ marketType, params ] = this.handleMarketTypeAndParams ('watchTicker', market, params);
// Route to correct URL or implicit method
```
Sources: [ts/src/pro/bingx.ts:108-114](), [ts/src/pro/binance.ts:83-127]()

## Exchange-Specific Error Mapping

Exchanges map their specific error codes or messages to CCXT's standardized exception hierarchy (e.g., `InsufficientFunds`, `OrderNotFound`).

| Exchange | Example Error Code | CCXT Standard Exception |
|----------|-------------------|-------------------------|
| OKX | `AccountSuspended` | `AccountSuspended` |
| Binance | `RateLimitExceeded` | `RateLimitExceeded` |
| Bybit | `OrderNotFound` | `OrderNotFound` |

Sources: [ts/src/okx.ts:6-7](), [ts/src/binance.ts:7-9](), [ts/src/bybit.ts:7-8]()

## Testing and Validation

CCXT uses a "static test" system where request and response formats are validated against JSON snapshots to ensure implementations don't regress.

- **Request Tests**: Validate that `createOrder` or `fetchTicker` generates the correct URL and body.
- **Response Tests**: Validate that the `parseOrder` or `parseBalance` methods correctly normalize raw exchange JSON.

Sources: [ts/src/test/static/request/bybit.json:1-10](), [ts/src/test/static/response/bybit.json:1-10](), [ts/src/test/static/request/hyperliquid.json:1-18]()

---

### Child Pages
- [Exchange Features Matrix](#6.1) — Matrix showing which features are supported by each exchange.
- [Adding New Exchanges](#6.2) — Guide for implementing support for new cryptocurrency exchanges.

---

# Page: Exchange Features Matrix

# Exchange Features Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/dummy.txt](build/dummy.txt)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

The Exchange Features Matrix is the systematic way CCXT tracks and exposes the functional capabilities of each of its 100+ supported cryptocurrency exchanges. Because cryptocurrency exchange APIs vary significantly in their offerings, CCXT uses a unified "capability declaration" system. This allows developers to programmatically check whether a specific exchange supports an operation (such as fetching OHLCV data, placing margin orders, or streaming WebSocket tickers) before attempting to call the corresponding method.

For technical details on the base class architecture that manages these flags, see [Exchange Base Class](5). For implementing these flags in a new integration, see [Adding New Exchanges](6.2).

Sources: [ts/src/base/Exchange.ts:134-135](), [README.md:13-25]()

---

## Overview of Exchange Capabilities

Every exchange in CCXT declares its supported features through the `has` property. This property is an object populated during the exchange's instantiation via the `describe()` method. 

### Data Flow for Feature Detection

```mermaid
graph TB
    subgraph "Natural Language Space (Requirements)"
        REQ["'I need to stream orderbooks and place margin trades'"]
    end

    subgraph "Code Entity Space (CCXT Implementation)"
        DESC["describe() method<br/>ts/src/exchangename.ts"]
        HAS_OBJ["this.has object<br/>Dictionary&lt;boolean | string&gt;"]
        BASE_EX["BaseExchange class<br/>ts/src/base/Exchange.ts"]
        
        subgraph "Capability Flags"
            WOB["watchOrderBook"]
            SPOT["spot"]
            MARGIN["margin"]
            CO["createOrder"]
        end
    end

    REQ --> |Maps to| WOB
    REQ --> |Maps to| MARGIN
    
    BASE_EX --> |Inherited by| DESC
    DESC --> |Populates| HAS_OBJ
    HAS_OBJ --> WOB
    HAS_OBJ --> SPOT
    HAS_OBJ --> MARGIN
    HAS_OBJ --> CO

    style DESC fill:#ffffff,stroke:#333,stroke-width:2px
    style HAS_OBJ fill:#ffffff,stroke:#333,stroke-width:2px
    style BASE_EX fill:#ffffff,stroke:#333,stroke-width:2px
```

Sources: [ts/src/base/Exchange.ts:58-135](), [js/src/base/Exchange.js:58-135]()

---

## The `has` Property Structure

The `has` property serves as the authoritative manifest of features. It is defined in the `BaseExchange` class and overridden by specific exchange implementations.

### Feature Value Types

The `has` property uses specific values to convey the level of support for a feature:

| Value Type | Meaning | Code Representation |
|------------|---------|---------------------|
| `true` | Feature is fully supported and implemented. | `true` |
| `false` | Feature is explicitly not supported by the exchange API. | `false` |
| `undefined` | Feature support is unknown or not yet implemented in CCXT. | `undefined` |
| `'emulated'` | The method is simulated using other available methods. | `'emulated'` |

### Example Implementation

In an exchange's `describe()` method, the `has` object is merged with the base defaults using `deepExtend`.

```typescript
// Example from a typical exchange implementation (e.g., binance.ts)
describe() {
    return this.deepExtend(super.describe(), {
        'id': 'example',
        'has': {
            'fetchOHLCV': true,
            'fetchTickers': 'emulated', // simulated by multiple fetchTicker calls
            'cancelAllOrders': false,   // API does not provide this endpoint
            'spot': true,
            'margin': true,
            'swap': false,
        },
    });
}
```

Sources: [ts/src/base/Exchange.ts:134-135](), [js/src/base/Exchange.js:58-135]()

---

## Feature Categories

CCXT categorizes features into three primary groups: Market Data (Public), Trading/Account (Private), and Real-time (WebSocket/Pro).

### Unified Feature Interaction Diagram

```mermaid
sequenceDiagram
    participant User as "Developer Code"
    participant Instance as "Exchange Instance (e.g. Binance)"
    participant Has as "exchange.has property"
    participant Method as "Unified Method (e.g. fetchTicker)"

    User->>Instance: Check capability: exchange.has['fetchTicker']
    Instance->>Has: Lookup 'fetchTicker'
    Has-->>User: returns true/false/'emulated'
    
    alt is true or 'emulated'
        User->>Method: await exchange.fetchTicker(symbol)
        Method-->>User: normalized Ticker object
    else is false
        User->>User: Skip or use fallback exchange
    end
```

### Common Feature Flags

| Category | Flag Name | Description |
|----------|-----------|-------------|
| **Public** | `fetchMarkets` | Retrieve trading pairs and their properties. |
| | `fetchOHLCV` | Retrieve candlestick data. |
| | `fetchOrderBook` | Retrieve L2/L3 order book data. |
| **Private** | `createOrder` | Place a new limit or market order. |
| | `fetchBalance` | Retrieve account balances. |
| | `withdraw` | Initiate a crypto withdrawal. |
| **Market Type** | `spot`, `margin`, `swap`, `future`, `option` | Indicates support for specific financial instruments. |
| **WebSocket** | `watchTicker`, `watchOrders`, `watchBalance` | Real-time streaming capabilities (CCXT Pro). |

Sources: [ts/src/base/Exchange.ts:134-135](), [wiki/Manual.md:12-28]()

---

## Handling Exceptions and Skips

Not all features work perfectly across all environments. CCXT maintains a `skip-tests.json` file that documents known limitations or temporary outages for specific exchange features. This file is used by the CI/CD pipeline to skip tests that are expected to fail due to exchange-side issues.

For example, an exchange might be skipped if:
- The endpoint is private and requires specific API keys not available in CI. [skip-tests.json:38-41]()
- The exchange has closed or is on maintenance. [skip-tests.json:42-44]()
- The exchange's internal engine has a known bug (e.g., timestamp sorting issues). [skip-tests.json:139-141]()

Sources: [skip-tests.json:1-145]()

---

## Implementation Details: The `describe()` Method

The `describe()` method is the most important function for feature declaration. It is called exactly once during the constructor of the exchange class.

```mermaid
graph LR
    subgraph "Exchange Instantiation"
        CONS["Constructor<br/>ts/src/base/Exchange.ts"]
        DESC["describe()<br/>(Implemented in subclass)"]
        DEEP["deepExtend()<br/>(Merges defaults with subclass)"]
        FINAL["this.has populated"]
    end

    CONS --> DESC
    DESC --> DEEP
    DEEP --> FINAL
```

### Key Functions and Classes
- **`BaseExchange`**: The root class defining the default `has` structure. [ts/src/base/Exchange.ts:58]()
- **`deepExtend`**: A utility function used to merge the base feature set with exchange-specific overrides without losing nested properties. [js/src/base/Exchange.js:33]()
- **`features`**: A property providing more granular metadata about exchange capabilities (e.g., specific order types supported). [ts/src/base/Exchange.d.ts:135]()

Sources: [ts/src/base/Exchange.ts:58-135](), [js/src/base/Exchange.js:33-135]()

---

## Checking Features at Runtime

Developers should always verify feature support before calling methods, especially in multi-exchange bots.

### JavaScript Example
```javascript
const exchange = new ccxt.binance();
if (exchange.has['fetchOHLCV']) {
    const ohlcv = await exchange.fetchOHLCV('BTC/USDT', '1h');
}
```

### Python Example
```python
exchange = ccxt.binance()
if exchange.has['fetchTicker']:
    ticker = exchange.fetch_ticker('BTC/USDT')
```

### Pro (WebSocket) Example
```javascript
const exchange = new ccxt.pro.binance();
if (exchange.has['watchOrderBook']) {
    const orderbook = await exchange.watchOrderBook('BTC/USDT');
}
```

Sources: [ts/src/base/Exchange.ts:134-135](), [README.md:45-52]()

---

# Page: Adding New Exchanges

# Adding New Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ts/src/binance.ts](ts/src/binance.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/pro/apex.ts](ts/src/pro/apex.ts)
- [ts/src/pro/binance.ts](ts/src/pro/binance.ts)
- [ts/src/pro/bingx.ts](ts/src/pro/bingx.ts)
- [ts/src/pro/bitmex.ts](ts/src/pro/bitmex.ts)
- [ts/src/pro/bybit.ts](ts/src/pro/bybit.ts)
- [ts/src/pro/cryptocom.ts](ts/src/pro/cryptocom.ts)
- [ts/src/pro/gate.ts](ts/src/pro/gate.ts)
- [ts/src/pro/okx.ts](ts/src/pro/okx.ts)
- [ts/src/pro/p2b.ts](ts/src/pro/p2b.ts)
- [ts/src/pro/test/base/test.singleFlightWiring.ts](ts/src/pro/test/base/test.singleFlightWiring.ts)
- [ts/src/pro/toobit.ts](ts/src/pro/toobit.ts)
- [ts/src/test/static/currencies/binance.json](ts/src/test/static/currencies/binance.json)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/binance.json](ts/src/test/static/markets/binance.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/binance.json](ts/src/test/static/request/binance.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/binance.json](ts/src/test/static/response/binance.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [ts/src/test/static/ws/bingx.json](ts/src/test/static/ws/bingx.json)
- [ts/src/test/static/ws/okx.json](ts/src/test/static/ws/okx.json)

</details>



This document serves as a guide for implementing support for new cryptocurrency exchanges within the CCXT library. It outlines the necessary steps, standards, and best practices to ensure that new integrations conform to the existing architecture and maintain the library's unified API approach. For information about the requirements for requesting new exchange support, see [Requesting New Exchange Support]().

## Overview of New Exchange Integration

When adding a new exchange, the primary goal is to ensure that the implementation adheres to the unification principles of the CCXT library. This involves standardizing market IDs, trading pair symbols, and API method names. The integration should leverage existing base functionality to avoid redundancy and maintain consistency across different exchanges.

### Key Considerations

1.  **Market IDs and Symbols**: Ensure that market IDs and trading pair symbols are standardized across all parsing methods, such as `fetchMarkets`, `fetchCurrencies`, `parseTrade`, and `parseOrder`. [ts/src/binance.ts:119-119]().
2.  **Unified API Methods**: All API method names and arguments must remain consistent with the existing unified API. New methods should not deviate from established naming conventions.
3.  **Input Sanitization**: All input data must be sanitized using the provided `safe` methods (e.g., `safeString`, `safeFloat`) to prevent errors and ensure data integrity. [ts/src/pro/bingx.ts:111-113]().
4.  **Bulk Operations**: Utilize base methods for bulk operations, such as `parseTrades` and `parseOrders`, to maintain efficiency and consistency.
5.  **Default Argument Values**: Respect default argument values in fetch methods. If parameters like `since` and `limit` are undefined, do not send them to the exchange.
6.  **Documentation**: Ensure that all API endpoints are documented with proper support for parameters substituted in the URLs. [ts/src/gate.ts:26-26]().

### Basic JSON Skeleton for New Exchange

The following structure serves as a template for defining a new exchange integration within the `describe()` method:

```typescript
{
   "id": "example",
   "name": "Example Exchange",
   "countries": ["US", "EU"],
   "rateLimit": 1000,
   "version": "v1",
   "urls": {
      "logo": "https://example.com/image.jpg",
      "api": {
          "public": "https://api.example.com/api/v1",
          "private": "https://api.example.com/api/v1"
      },
      "www": "https://www.example.com",
      "doc": "https://example.com/docs"
   },
   "has": {
      "fetchMarkets": true,
      "fetchTicker": true,
      "createOrder": true
   }
}
```
Sources:
- `ts/src/binance.ts` [21-145]()
- `ts/src/gate.ts` [16-140]()

## Exchange Class Structure

Each exchange implementation in CCXT is a class that extends the base `Exchange` class (or an abstract counterpart). This class contains the core logic for interacting with the exchange's API, including defining its capabilities, handling requests, and parsing responses. [ts/src/binance.ts:20-20](), [ts/src/bybit.ts:18-18]().

### `describe()` Method

The `describe()` method is crucial for defining an exchange's properties and capabilities. It returns a dictionary that extends the base exchange's description using `this.deepExtend`. [ts/src/okx.ts:18-19]().

The `has` object indicates which unified API methods the exchange supports.
*   `true`: The method is implemented. [ts/src/binance.ts:32-32]()
*   `false`: The method is explicitly not supported. [ts/src/binance.ts:43-43]()
*   `'emulated'`: The method is simulated using other API calls. [ts/src/binance.ts:76-76]()

### WebSocket (`pro`) Implementations

For exchanges that support WebSocket APIs, a corresponding `pro` class is created (e.g., `ts/src/pro/binance.ts`). This class extends the REST API class and overrides the `describe()` method to include WebSocket-specific capabilities via `describeData()`. [ts/src/pro/binance.ts:17-21](), [ts/src/pro/bybit.ts:14-19]().

```typescript
export default class binance extends binanceRest {
    override describe (): any {
        const superDescribe = super.describe ();
        return this.deepExtend (superDescribe, this.describeData ());
    }
    // ... define watchTicker, watchOrders, etc.
}
```
Sources:
- `ts/src/pro/binance.ts` [17-21]()
- `ts/src/pro/okx.ts` [13-15]()

### Diagram: Exchange Class Inheritance and Data Flow

This diagram illustrates how the `describe()` method and the `pro` extensions associate system configurations with specific code entities.

```mermaid
graph TD
    subgraph REST_Layer ["REST Implementation"]
        Base["Exchange (Base Class)"]
        BinanceRest["binance.ts (Class binance)"]
        BybitRest["bybit.ts (Class bybit)"]
        
        Base --> BinanceRest
        Base --> BybitRest
        
        BinanceRest --> B_Desc["describe() -> 'has': { 'spot': true }"]
        BybitRest --> C_Desc["describe() -> 'has': { 'fetchOHLCV': true }"]
    end

    subgraph WS_Layer ["WebSocket (Pro) Extension"]
        BinanceWS["pro/binance.ts (Class binance)"]
        BybitWS["pro/bybit.ts (Class bybit)"]
        
        BinanceRest --> BinanceWS
        BybitRest --> BybitWS
        
        BinanceWS --> BWS_Desc["describeData() -> 'has': { 'watchTicker': true }"]
        BybitWS --> CWS_Desc["describeData() -> 'has': { 'watchBalance': true }"]
    end
```
Sources:
- `ts/src/binance.ts` [20-32]()
- `ts/src/pro/binance.ts` [17-27]()
- `ts/src/bybit.ts` [18-107]()
- `ts/src/pro/bybit.ts` [14-33]()

## Implicit API Methods

In CCXT, the functions that make actual HTTP requests are often implicit. The `api` definition in the exchange description is used to generate magic functions. For example, a definition like `public: { get: ['ticker'] }` generates `publicGetTicker()`.

### Diagram: API Route to Code Entity Mapping

This diagram maps the natural language API routes defined in the exchange metadata to the generated function entities used in the code.

```mermaid
graph LR
    subgraph Metadata ["Exchange Metadata (describe)"]
        R1["'public': { 'get': ['market/tickers'] }"]
        R2["'private': { 'post': ['order/create'] }"]
    end

    subgraph CodeEntities ["Generated Code Entities"]
        F1["publicGetMarketTickers()"]
        F2["privatePostOrderCreate()"]
    end

    subgraph Implementation ["Unified API Logic"]
        U1["fetchTickers()"]
        U2["createOrder()"]
    end

    R1 -- "transpiler/magic" --> F1
    R2 -- "transpiler/magic" --> F2
    F1 -- "called by" --> U1
    F2 -- "called by" --> U2
```
Sources:
- `ts/src/gate.ts` [28-54]()
- `ts/src/binance.ts` [912-915] (Example of internal API usage)

## Testing New Exchange Implementations

Testing is critical to ensure correctness. CCXT uses static and live tests.

### Static Tests

Static tests verify logic without network calls by comparing against stored JSON mocks.

#### Request Tests
Request tests (e.g., `ts/src/test/static/request/bybit.json`) ensure that the parameters passed to a method like `createOrder` result in the correct URL and body. [ts/src/test/static/request/bybit.json:71-87]().

#### Response Tests
Response tests (e.g., `ts/src/test/static/response/bybit.json`) ensure that raw JSON from the exchange is correctly transformed into the CCXT unified structure. [ts/src/test/static/response/bybit.json:5-75]().

### Live Integration Tests

Live tests are executed against real exchange endpoints. The CI system runs these automatically. For example, the `js.yml` workflow triggers simulation tests for modified exchange files. [`.github/workflows/js.yml:189-194`]().

## Best Practices for Implementation

1.  **Precise Arithmetic**: Always use the `Precise` class for handling numbers and calculations to avoid floating-point errors. [ts/src/binance.ts:8-8](), [ts/src/gate.ts:5-5]().
2.  **Error Handling**: Map exchange-specific error codes to CCXT unified exceptions (e.g., `InsufficientFunds`, `OrderNotFound`) in the `exceptions` dictionary. [ts/src/bybit.ts:7-7](), [ts/src/okx.ts:6-6]().
3.  **Market Symbols**: Use the `marketId` for exchange requests but return the unified `symbol` in responses. [ts/src/pro/okx.ts:154-157]().
4.  **Rate Limiting**: Set the `rateLimit` property accurately to avoid DDoS bans. [ts/src/binance.ts:26-26](), [ts/src/okx.ts:24-24]().

Sources:
- `ts/src/base/Precise.ts` [1-1]()
- `ts/src/binance.ts` [7-8]()
- `ts/src/pro/okx.ts` [154-157]()
- `ts/src/okx.ts` [6-6]()

---

# Page: WebSocket API (CCXT Pro)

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

# Page: WebSocket Architecture

# WebSocket Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/ws/Client.cs](cs/ccxt/ws/Client.cs)
- [cs/tests/Program.cs](cs/tests/Program.cs)
- [php/pro/Client.php](php/pro/Client.php)
- [php/pro/test/base/tests_init.php](php/pro/test/base/tests_init.php)
- [python/ccxt/async_support/base/ws/client.py](python/ccxt/async_support/base/ws/client.py)
- [python/ccxt/pro/test/base/tests_init.py](python/ccxt/pro/test/base/tests_init.py)
- [ts/src/base/ws/Client.ts](ts/src/base/ws/Client.ts)
- [ts/src/base/ws/Future.ts](ts/src/base/ws/Future.ts)
- [ts/src/base/ws/WsClient.ts](ts/src/base/ws/WsClient.ts)
- [ts/src/binance.ts](ts/src/binance.ts)
- [ts/src/pro/apex.ts](ts/src/pro/apex.ts)
- [ts/src/pro/binance.ts](ts/src/pro/binance.ts)
- [ts/src/pro/bingx.ts](ts/src/pro/bingx.ts)
- [ts/src/pro/bitmex.ts](ts/src/pro/bitmex.ts)
- [ts/src/pro/bybit.ts](ts/src/pro/bybit.ts)
- [ts/src/pro/cryptocom.ts](ts/src/pro/cryptocom.ts)
- [ts/src/pro/gate.ts](ts/src/pro/gate.ts)
- [ts/src/pro/okx.ts](ts/src/pro/okx.ts)
- [ts/src/pro/p2b.ts](ts/src/pro/p2b.ts)
- [ts/src/pro/test/base/test.close.manual.ts](ts/src/pro/test/base/test.close.manual.ts)
- [ts/src/pro/test/base/test.singleFlightWiring.ts](ts/src/pro/test/base/test.singleFlightWiring.ts)
- [ts/src/pro/toobit.ts](ts/src/pro/toobit.ts)
- [ts/src/test/static/currencies/binance.json](ts/src/test/static/currencies/binance.json)
- [ts/src/test/static/markets/binance.json](ts/src/test/static/markets/binance.json)
- [ts/src/test/static/request/binance.json](ts/src/test/static/request/binance.json)
- [ts/src/test/static/response/binance.json](ts/src/test/static/response/binance.json)
- [ts/src/test/static/ws/bingx.json](ts/src/test/static/ws/bingx.json)
- [ts/src/test/static/ws/okx.json](ts/src/test/static/ws/okx.json)

</details>



## Purpose and Scope

This document describes the architecture and implementation patterns for CCXT Pro, the WebSocket streaming API that provides real-time market data feeds. The WebSocket implementation is maintained in the `ts/src/pro/` directory and follows the same transpilation-based multi-language approach as the REST API.

For information about using the WebSocket API methods (`watchTicker`, `watchTrades`, etc.), see [Real-time Data Streaming](#7.2). For details on the REST API architecture, see [Core Architecture](#1.1).

---

## Directory Structure

The WebSocket implementation is organized separately from the REST API but follows parallel structural patterns. All WebSocket source code resides in the `pro/` subdirectory.

### Source Code Organization

```
ts/src/pro/                          # WebSocket TypeScript source (single source of truth)
├── Exchange.ts                      # Base WebSocket class (not transpiled)
├── binance.ts                       # Binance WebSocket implementation
├── coinbase.ts                      # Coinbase WebSocket implementation
├── kraken.ts                        # Kraken WebSocket implementation
└── ...                              # 100+ exchange WebSocket implementations

js/src/pro/                          # Generated JavaScript (transpiled)
├── binance.js
├── coinbase.js
└── ...

python/ccxt/pro/                     # Generated Python (transpiled)
├── binance.py
├── coinbase.py
└── ...

php/pro/                             # Generated PHP (transpiled)
├── binance.php
├── coinbase.php
└── ...

cs/ccxt/pro/exchanges/               # Generated C# (transpiled)
├── binance.cs
├── coinbase.cs
└── ...
```

The key distinction is that base WebSocket classes (like `Exchange.ts` in the `pro/` directory) are **not transpiled**. Each target language maintains its own manually-implemented base WebSocket client class, while exchange-specific WebSocket implementations are automatically transpiled from TypeScript.

Sources:
- [ts/src/pro/binance.ts:17-20]()
- [ts/src/pro/bybit.ts:14-17]()
- [ts/src/pro/okx.ts:13-18]()
- [ts/src/pro/bingx.ts:13-16]()

---

## Dual Implementation Pattern

```mermaid
graph TB
    subgraph "REST API Layer"
        REST_BASE["Exchange.ts<br/>(Base REST Class)"]
        REST_BINANCE["ts/src/binance.ts<br/>(REST Implementation)"]
    end
    
    subgraph "WebSocket API Layer"
        WS_CLIENT["Client.ts<br/>(Base WS Client)"]
        WS_BINANCE["ts/src/pro/binance.ts<br/>(WS Implementation)"]
    end
    
    subgraph "Transpilation"
        TRANSP["Custom Transpiler"]
    end
    
    subgraph "Generated Artifacts"
        PY_REST["python/ccxt/async_support/binance.py"]
        PY_WS["python/ccxt/pro/binance.py"]
    end
    
    REST_BASE -.->|"extended by"| REST_BINANCE
    REST_BINANCE -.->|"extended by"| WS_BINANCE
    
    REST_BINANCE -->|"transpiled"| TRANSP
    WS_BINANCE -->|"transpiled"| TRANSP
    
    TRANSP --> PY_REST
    TRANSP --> PY_WS
    
    WS_CLIENT -.->|"used by"| WS_BINANCE
```

**Diagram: REST and WebSocket Parallel Implementation**

WebSocket exchange classes typically extend their REST counterparts. This allows WebSocket implementations to reuse REST API methods for authentication, market loading, and response parsing while adding streaming capabilities. For example, `ts/src/pro/binance.ts` extends `binanceRest` (which is imported from `../binance.js`) [ts/src/pro/binance.ts:6-17](). Similarly, `ts/src/pro/bybit.ts` extends `bybitRest` [ts/src/pro/bybit.ts:5-14]().

Sources:
- [ts/src/pro/binance.ts:6-17]()
- [ts/src/pro/bybit.ts:5-14]()
- [ts/src/pro/okx.ts:5-13]()
- [ts/src/pro/bingx.ts:4-13]()

---

## Base WebSocket Client Classes

Each language maintains its own `Client` base class implementation. These classes are **manually written** and **not transpiled** from TypeScript.

### Language-Specific Base Classes

| Language | File Path | Role |
|----------|-----------|------|
| TypeScript | `ts/src/base/ws/Client.ts` | Source reference for JS |
| Python | `python/ccxt/async_support/base/ws/client.py` | Asyncio-based WS Client |
| PHP | `php/pro/Client.php` | ReactPHP-based WS Client |
| C# | `cs/ccxt/ws/Client.cs` | System.Net.WebSockets Client |

The `Client` class provides:
- WebSocket connection management and lifecycle (`isConnected`, `connectionTimeout`) [python/ccxt/async_support/base/ws/client.py:41-42]().
- Subscription handling via `subscriptions` dictionary [python/ccxt/async_support/base/ws/client.py:33]().
- Message dispatching using `Future` objects to resolve pending `watch*` calls [python/ccxt/async_support/base/ws/client.py:104-126]().
- Heartbeat and Keep-alive logic (`keepAlive`, `heartbeat`, `ping`) [python/ccxt/async_support/base/ws/client.py:46-50]().
- Binary message decompression (`gunzip`, `inflate`) [python/ccxt/async_support/base/ws/client.py:53-54]().

Sources:
- [python/ccxt/async_support/base/ws/client.py:27-60]()
- [cs/ccxt/ws/Client.cs:15-67]()
- [ts/src/pro/binance.ts:13]()
- [ts/src/pro/bybit.ts:10]()

---

## Data Structures and Caching

WebSocket streams require local state to maintain order books, trade history, and balances. CCXT Pro uses specialized cache classes to manage this data efficiently across updates.

| Class | Purpose | Source |
|-------|---------|--------|
| `ArrayCache` | Fixed-size array for trades/OHLCV | [ts/src/pro/binance.ts:9]() |
| `ArrayCacheByTimestamp` | Cache that prevents duplicate timestamps | [ts/src/pro/binance.ts:9]() |
| `ArrayCacheBySymbolById` | Cache for orders/trades indexed by ID | [ts/src/pro/binance.ts:9]() |
| `ArrayCacheBySymbolBySide` | Specialized cache for side-based data | [ts/src/pro/binance.ts:9]() |

For example, in `apex.handleTrades`, an `ArrayCache` is initialized with a `tradesLimit` to store trade structures [ts/src/pro/apex.ts:141-146]().

Sources:
- [ts/src/pro/binance.ts:9]()
- [ts/src/pro/bybit.ts:8]()
- [ts/src/pro/apex.ts:6-7]()
- [ts/src/pro/apex.ts:141-146]()

---

## Exchange-Specific WebSocket Implementations

```mermaid
graph LR
    subgraph "Logic Flow"
        WATCH["watchTicker(symbol)"]
        WS["Client.connect(url)"]
        MSG["handleMessage(message)"]
        RESOLVE["Client.resolve(data, hash)"]
    end
    
    subgraph "Code Entities"
        EX["binance class"]
        CL["Client class"]
        HASH["messageHash string"]
    end
    
    EX -- calls --> WS
    WS -- triggers --> MSG
    MSG -- identifies --> HASH
    MSG -- calls --> RESOLVE
```

**Diagram: WebSocket Data Flow**

Exchange-specific WebSocket implementations in `ts/src/pro/[exchange].ts` contain the logic for each exchange:
- `describeData()`: Defines capabilities (`has['ws']`, `watchTicker`, etc.) and URLs [ts/src/pro/binance.ts:23-82]().
- `getUrl()`: Dynamically determines the WebSocket endpoint based on market type or access level [ts/src/pro/okx.ts:118-134]().
- `watchTicker()`: Initiates a subscription and returns a `Future` [ts/src/pro/bingx.ts:152-162]().
- `handleMessage()`: The central dispatcher for incoming WebSocket frames [ts/src/pro/apex.ts:113-132]().

Sources:
- [ts/src/pro/binance.ts:23-82]()
- [ts/src/pro/okx.ts:16-44]()
- [ts/src/pro/okx.ts:118-134]()
- [ts/src/pro/bingx.ts:13-34]()
- [ts/src/pro/apex.ts:113-132]()

---

## Build and Testing Integration

WebSocket code is built alongside REST code. The transpiler recognizes files in the `pro/` directory and generates corresponding `pro/` subdirectories in each target language.

### Testing Architecture

WebSocket code has dedicated test infrastructure to validate streaming functionality.

| Test Type | Implementation | Purpose |
|-----------|----------------|---------|
| Base WS Tests | `cs/tests/Program.cs` | Validates `ArrayCache` and `Client` keepalive [cs/tests/Program.cs:141-150](). |
| Request/Response Tests | `ts/src/test/static/request/binance.json` | Validates that outgoing WebSocket frames match expected schemas [ts/src/test/static/request/binance.json:1-12](). |
| Cache Atomicity | `testWsOrderBookCopyAtomicity` | Ensures order book snapshots are consistent during updates [cs/tests/Program.cs:196-201](). |

Sources:
- [cs/tests/Program.cs:141-150]()
- [cs/tests/Program.cs:178-213]()
- [ts/src/test/static/request/binance.json:1-12]()

---

## Authentication and Security

WebSocket implementations reuse the cryptographic primitives defined in the REST API for signing private subscriptions and orders.

- **HMAC/SHA**: Used for standard API signing [ts/src/pro/binance.ts:4]().
- **ED25519/RSA**: Used for modern high-performance WebSocket APIs [ts/src/pro/binance.ts:5, 11-12]().
- **Listen Keys**: Exchanges like Binance and BingX use REST endpoints to generate "listen keys" which are then passed to the WebSocket URL [ts/src/pro/bingx.ts:49-50]().

Sources:
- [ts/src/pro/binance.ts:4-12]()
- [ts/src/pro/bingx.ts:49-50]()
- [ts/src/pro/gate.ts:4-10]()

---

# Page: Real-time Data Streaming

# Real-time Data Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [php/pro/Exchange.php](php/pro/Exchange.php)
- [php/pro/test/Exchange/test_watch_bids_asks.php](php/pro/test/Exchange/test_watch_bids_asks.php)
- [php/pro/test/Exchange/test_watch_ohlcv.php](php/pro/test/Exchange/test_watch_ohlcv.php)
- [php/pro/test/Exchange/test_watch_ohlcv_for_symbols.php](php/pro/test/Exchange/test_watch_ohlcv_for_symbols.php)
- [php/pro/test/Exchange/test_watch_order_book.php](php/pro/test/Exchange/test_watch_order_book.php)
- [php/pro/test/Exchange/test_watch_order_book_for_symbols.php](php/pro/test/Exchange/test_watch_order_book_for_symbols.php)
- [php/pro/test/Exchange/test_watch_position.php](php/pro/test/Exchange/test_watch_position.php)
- [php/pro/test/Exchange/test_watch_ticker.php](php/pro/test/Exchange/test_watch_ticker.php)
- [php/pro/test/Exchange/test_watch_tickers.php](php/pro/test/Exchange/test_watch_tickers.php)
- [php/pro/test/Exchange/test_watch_trades.php](php/pro/test/Exchange/test_watch_trades.php)
- [php/pro/test/Exchange/test_watch_trades_for_symbols.php](php/pro/test/Exchange/test_watch_trades_for_symbols.php)
- [php/test/tests_async.php](php/test/tests_async.php)
- [php/test/tests_sync.php](php/test/tests_sync.php)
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
- [python/ccxt/test/tests_async.py](python/ccxt/test/tests_async.py)
- [python/ccxt/test/tests_sync.py](python/ccxt/test/tests_sync.py)

</details>



This document describes the real-time data streaming capabilities provided by CCXT Pro, the WebSocket extension of the CCXT library. It focuses on the `watch*` methods used for subscribing to various data streams from cryptocurrency exchanges. For an overview of the underlying WebSocket architecture, refer to section 7.1.

## Overview of Real-time Data Streaming

CCXT Pro enables applications to receive real-time updates from exchanges via WebSocket connections. The library provides a unified interface for subscribing to public and private data streams, abstracting away exchange-specific WebSocket protocols.

The core functionality revolves around a set of `watch*` methods, each designed for a specific type of data stream. These methods establish and manage WebSocket connections, handle subscriptions, and normalize incoming data into CCXT's standardized formats. All `watch*` methods are asynchronous and return promises/futures that resolve when new data arrives.

### Streaming Method Patterns

CCXT Pro provides three primary patterns for real-time data streaming:

1.  **Single Symbol Subscription**: Methods like `watchTicker(symbol)` subscribe to updates for a specific trading pair.
2.  **Multi-Symbol Subscription**: Methods like `watchTickers(symbols)` subscribe to multiple symbols simultaneously.
3.  **Wildcard Subscription**: Some exchanges support subscribing to all symbols using `watchTickers()` without parameters.

Each exchange implementation in the `pro/` directory extends the base exchange with WebSocket-specific methods.

Sources:
* [python/ccxt/pro/binance.py:27-84]()
* [python/ccxt/pro/bybit.py:28-67]()
* [python/ccxt/pro/okx.py:22-50]()

## Public Data Streams

Public data streams provide real-time market information that does not require authentication. These streams are essential for monitoring market conditions, such as price movements, order book depth, and recent trades.

### Watching Tickers

The `watchTicker` method subscribes to real-time ticker updates for a specific symbol. A ticker typically includes the latest price, 24-hour volume, high, low, and other summary statistics.

**Method Signature:**
`exchange.watchTicker(symbol, params)`

**Parameters:**
*   `symbol` (string): The unified market symbol (e.g., 'BTC/USDT')
*   `params` (object, optional): Exchange-specific parameters

**Returns:**
A `Ticker` object with standardized structure.

**Example (Python):**
```python
import ccxt.pro as ccxt
import asyncio

async def main():
    exchange = ccxt.binance({'enableRateLimit': True})
    while True:
        try:
            ticker = await exchange.watch_ticker('BTC/USDT')
            print(f"Price: {ticker['last']}, Volume: {ticker['baseVolume']}")
        except Exception as e:
            print(type(e).__name__, str(e))
            break
    await exchange.close()

asyncio.run(main())
```

Sources:
* [python/ccxt/pro/binance.py:43-44]()
* [python/ccxt/pro/bybit.py:51-52]()
* [python/ccxt/pro/okx.py:24-27]()

### Watching Trades

The `watchTrades` method provides a stream of real-time trade executions for a given symbol. This data is useful for analyzing market sentiment and liquidity.

**Method Signature:**
`exchange.watchTrades(symbol, since, limit, params)`

Sources:
* [python/ccxt/pro/apex.py:64-76]()
* [python/ccxt/pro/binance.py:47-48]()
* [python/ccxt/pro/bybit.py:53-55]()

### Watching Order Books

The `watchOrderBook` method streams real-time updates to the order book for a specified symbol. CCXT Pro handles order book reconstruction and checksum validation where supported by the exchange.

**Method Signature:**
`exchange.watchOrderBook(symbol, limit, params)`

**Order Book Update Strategies:**
1.  **Snapshot + Delta**: Initial full snapshot followed by incremental updates.
2.  **Checksum Validation**: Verifies order book integrity using exchange-provided checksums (e.g., OKX, Gate.io).
3.  **Nonce Sequencing**: Detects and handles missed updates.

Sources:
* [python/ccxt/pro/binance.py:38-39]()
* [python/ccxt/pro/okx.py:60-91]()
* [python/ccxt/pro/gate.py:121-125]()

## Private Data Streams

Private data streams provide real-time updates on user-specific information. These methods require authentication via API keys.

### Watching Balances

The `watchBalance` method streams real-time updates to the user's account balances.

**Method Signature:**
`exchange.watchBalance(params)`

Sources:
* [python/ccxt/pro/binance.py:29-29]()
* [python/ccxt/pro/bybit.py:39-39]()
* [python/ccxt/pro/gate.py:126-129]()

### Watching Orders and Positions

*   `watchOrders`: Real-time updates on the user's open, closed, and canceled orders.
*   `watchPositions`: Updates on open margin/futures positions.

Sources:
* [python/ccxt/pro/binance.py:40-42]()
* [python/ccxt/pro/bybit.py:50-54]()
* [python/ccxt/pro/okx.py:40-42]()

## WebSocket Client and Data Structures

CCXT Pro utilizes dedicated WebSocket clients and specialized data structures to manage real-time data efficiently.

### Client Class

The `Client` class [python/ccxt/async_support/base/ws/client.py:10-10]() manages individual WebSocket connections. Each exchange may maintain multiple `Client` instances for different endpoints (public vs. private).

**Diagram: Client Message Flow**

```mermaid
graph LR
    WatchMethod["watchTicker()<br/>watchTrades()"] -->|"calls"| Subscribe["subscribe(url, messageHash)"]
    Subscribe -->|"creates/gets"| ClientEntity["Client<br/>(ccxt.async_support.base.ws.client.Client)"]
    ClientEntity -->|"creates"| FutureEntity["Future object<br/>this.futures[messageHash]"]
    ClientEntity -->|"send()"| WsServer["WebSocket Server"]
    
    WsServer -->|"onMessage()"| ClientEntity
    ClientEntity -->|"resolve()"| FutureEntity
    FutureEntity -->|"returns data"| WatchMethod
```

Sources:
* [python/ccxt/pro/binance.py:10-10]()
* [python/ccxt/pro/bybit.py:11-11]()
* [python/ccxt/pro/okx.py:10-10]()

### ArrayCache and ArrayCacheBySymbolById

For trade and OHLCV data, CCXT Pro uses `ArrayCache` and `ArrayCacheBySymbolById` classes to maintain ordered, size-limited collections.

**Diagram: Cache Structure**

```mermaid
graph TD
    ArrayCacheEntity["ArrayCache<br/>(ccxt.async_support.base.ws.cache.ArrayCache)"] -->|"contains"| Array["Ordered array<br/>of objects"]
    ArrayCacheBySymbolByIdEntity["ArrayCacheBySymbolById<br/>(ccxt.async_support.base.ws.cache.ArrayCacheBySymbolById)"] -->|"extends"| ArrayCacheEntity
    
    Array -->|"append()"| NewItem["New item added"]
    NewItem -->|"if full"| RemoveOld["Remove oldest item based on limit"]
```

Sources:
* [python/ccxt/pro/binance.py:7-7]()
* [python/ccxt/pro/bybit.py:7-7]()
* [python/ccxt/pro/gate.py:7-7]()

## Subscription and Unsubscription

### Subscribing to Streams

When a `watch*` method is called, CCXT Pro follows this lifecycle:
1.  Check if a WebSocket connection exists for the requested stream.
2.  If not, create a new `Client` instance and establish connection.
3.  Send subscription message to the exchange.
4.  Store the subscription in `this.clients` map.
5.  Return a promise/future that resolves when data arrives.

### Unsubscribing from Streams

Corresponding `unWatch*` methods allow explicit unsubscription. Not all exchanges support unsubscription; check `exchange.has['unWatch*']` to verify support.

**Available unWatch Methods:**
*   `unWatchTicker(symbol)`
*   `unWatchOrderBook(symbol)`
*   `unWatchTrades(symbol)`

Sources:
* [python/ccxt/pro/binance.py:70-84]()
* [python/ccxt/pro/bybit.py:56-66]()
* [python/ccxt/pro/gate.py:66-79]()

## Error Handling and Reliability

CCXT Pro includes mechanisms for handling common WebSocket-related issues:

### Connection Management

**Automatic Reconnection**: When a WebSocket connection drops, CCXT Pro automatically attempts to reconnect and resubscribe to active streams.

### Ping-Pong Keep-Alive

Many exchanges require periodic PING messages to keep connections alive. CCXT Pro manages this automatically via the `streaming` configuration.

**Configuration:**
*   `streaming.keepAlive`: Interval in milliseconds.
*   `streaming.ping`: Custom ping function (e.g., for OKX or Apex).

Sources:
* [python/ccxt/pro/binance.py:132-134]()
* [python/ccxt/pro/okx.py:115-120]()
* [python/ccxt/pro/apex.py:58-61]()

### Checksum Validation

For order books, checksums verify data integrity. If a mismatch is detected, a `ChecksumError` is raised, triggering a resynchronization of the order book.

Sources:
* [python/ccxt/pro/binance.py:15-15]()
* [python/ccxt/pro/gate.py:16-16]()
* [python/ccxt/pro/gate.py:124-125]()

## Configuration

The behavior of real-time data streaming can be configured through the exchange instance's options.

| Option Name | Type | Description |
|-------------|------|-------------|
| `ws` | bool | Enables WebSocket functionality. |
| `streaming.keepAlive` | int | Interval for PING messages (ms). |
| `watchOrderBookRate` | int | Frequency of order book updates (ms). |

Sources:
* [python/ccxt/pro/binance.py:132-134]()
* [python/ccxt/pro/binance.py:159-159]()
* [python/ccxt/pro/okx.py:119-119]()

---

# Page: Language-Specific Implementation Details

# Language-Specific Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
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
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)

</details>



This page documents the architecture and implementation details for CCXT's multi-language support system. CCXT maintains a single TypeScript codebase that is transpiled to JavaScript, Python, PHP, C#, Go, and Java, ensuring API consistency across all target languages while accommodating language-specific patterns and features.

For general installation instructions, see [Installation Guide](#2). For information about the build and transpilation system, see [Transpilation Pipeline](#9.2).

## Multi-Language Architecture Overview

CCXT uses TypeScript as the single source of truth, with an automated transpilation system that generates implementations for target languages. This approach ensures API consistency while allowing each language to follow its native conventions and patterns.

**TypeScript Source to Multi-Language Output Flow**

```mermaid
graph TB
    subgraph "Source Code"
        ["ts/src/"] -- "Source" --> TSSource["TypeScript Source"]
        ["ts/src/base/Exchange.ts"] -- "Base" --> TSBase["Base Exchange"]
    end
    
    subgraph "Build System"
        ["build/transpile.ts"] -- "Core" --> Transpiler["Transpiler"]
        ["build/csharpTranspiler.ts"] -- "C#" --> CSTranspiler["C# Transpiler"]
        ["build/goTranspiler.ts"] -- "Go" --> GOTranspiler["Go Transpiler"]
        ["build/javaTranspiler.ts"] -- "Java" --> JavaTranspiler["Java Transpiler"]
    end
    
    subgraph "JavaScript/TypeScript"
        ["js/ccxt.js"] -- "ESM" --> JSES["ES Modules"]
        ["dist/ccxt.cjs"] -- "CJS" --> JSCJS["CommonJS"]
    end
    
    subgraph "Python"
        ["python/ccxt/base/exchange.py"] -- "Sync" --> PySync["Python Sync"]
        ["python/ccxt/async_support/base/exchange.py"] -- "Async" --> PyAsync["Python Async"]
    end
    
    subgraph "PHP"
        ["php/Exchange.php"] -- "Sync" --> PHPSync["PHP Sync"]
        ["php/async/Exchange.php"] -- "Async" --> PHPAsync["PHP Async"]
    end
    
    subgraph "C#"
        ["cs/ccxt/base/Exchange.cs"] -- "Base" --> CSBase["C# Base"]
    end
    
    subgraph "Go"
        ["go/v4/exchange.go"] -- "Base" --> GoBase["Go Base"]
    end

    subgraph "Java"
        ["java/lib/src/main/java/io/github/ccxt/BaseExchange.java"] -- "Base" --> JavaBase["Java Base"]
    end
    
    TSSource --> Transpiler
    TSBase --> Transpiler
    
    Transpiler --> JSES
    Transpiler --> JSCJS
    Transpiler --> PySync
    Transpiler --> PyAsync
    Transpiler --> PHPSync
    Transpiler --> PHPAsync
    
    TSBase --> CSTranspiler
    CSTranspiler --> CSBase
    
    TSBase --> GOTranspiler
    GOTranspiler --> GoBase

    TSBase --> JavaTranspiler
    JavaTranspiler --> JavaBase
```

**Sources:** [python/package.json:38-63](), [README.md:5-25]()

## Language Implementation Comparison

The following table summarizes key characteristics of each language implementation:

| Feature | JavaScript/TypeScript | Python | PHP | C# | Go | Java |
|---------|----------------------|--------|-----|----|----|----|
| **Min Version** | Node 18.0+ | Python 3 | PHP 8.1+ | .NET Std 2.0 | Go 1.20+ | Java 21+ |
| **Sync Support** | Yes | Yes | Yes | Yes | Yes | Yes |
| **Async Support** | Promises | asyncio | ReactPHP | Tasks | Goroutines | CompletableFuture |
| **HTTP Client** | fetch / native | requests / aiohttp | cURL / React-HTTP | HttpClient | net/http | HttpClient |
| **Package Manager** | NPM | PyPI | Composer | NuGet | Go Modules | Gradle/Maven |

**Sources:** [python/package.json:20-22](), [python/ccxt/base/exchange.py:96-98](), [python/ccxt/async_support/base/exchange.py:13-14](), [php/async/Exchange.php:80-82](), [README.md:25]()

## Language-Specific Entry Points and Structure

Each language implementation has a distinct package structure optimized for that language's ecosystem:

**Entry Points and Package Organization**

```mermaid
graph TB
    subgraph "JavaScript/TypeScript"
        ["import ccxt from 'ccxt'"] -- "Entry" --> JSEntry["JS Entry"]
        ["js/ccxt.d.ts"] -- "Types" --> JSTypes["TS Definitions"]
    end
    
    subgraph "Python"
        ["import ccxt"] -- "Sync" --> PySyncEntry["python/ccxt/__init__.py"]
        ["import ccxt.async_support as ccxt"] -- "Async" --> PyAsyncEntry["python/ccxt/async_support/__init__.py"]
    end
    
    subgraph "PHP"
        ["ccxt\\BaseExchange"] -- "Sync" --> PHPSyncClass["php/Exchange.php"]
        ["ccxt\\async\\BaseExchange"] -- "Async" --> PHPAsyncClass["php/async/Exchange.php"]
    end
    
    subgraph "C#"
        ["namespace ccxt"] -- "Namespace" --> CSNamespace["cs/ccxt/base/Exchange.cs"]
    end
    
    subgraph "Go"
        ["package ccxt"] -- "Package" --> GoPackage["go/v4/exchange.go"]
    end

    subgraph "Java"
        ["package io.github.ccxt"] -- "Package" --> JavaPackage["java/lib/src/main/java/io/github/ccxt/BaseExchange.java"]
    end
```

**Sources:** [python/ccxt/__init__.py:1-20](), [python/ccxt/async_support/__init__.py:1-11](), [php/Exchange.php:31-64](), [php/async/Exchange.php:4-51](), [cs/ccxt/base/Exchange.BaseMethods.cs:1-5](), [go/v4/exchange_generated.go:1-6](), [java/lib/src/main/java/io/github/ccxt/BaseExchange.java:1-5]()

## Synchronous vs Asynchronous Implementations

### JavaScript/TypeScript
JavaScript uses Promises and `async/await`. The base `Exchange` class provides the core logic, while `WsClient` handles WebSocket connections for CCXT Pro.
**Sources:** [ts/src/base/Exchange.ts:39-41]()

### Python
Python maintains two distinct versions:
- **Synchronous**: Uses `requests.Session` [python/ccxt/base/exchange.py:96-98]().
- **Asynchronous**: Inherits from `SyncExchange` and uses `aiohttp.ClientSession` [python/ccxt/async_support/base/exchange.py:60-138]().

### PHP
- **Synchronous**: Uses native cURL [php/Exchange.php:77-80]().
- **Asynchronous**: Extends the base class and uses `React\Http\Browser` [php/async/Exchange.php:51-83]().

### C#, Go, and Java
These languages utilize their native asynchronous patterns (Tasks, Goroutines, and CompletableFuture respectively) to provide non-blocking I/O.
**Sources:** [README.md:5](), [java/lib/src/main/java/io/github/ccxt/BaseExchange.java:1-5]()

## Language-Specific Details

For detailed information about each language implementation, see:

- [JavaScript/TypeScript Details](#8.1) — TypeScript source code structure and JavaScript compilation.
- [Python Implementation Details](#8.2) — Python-specific base classes, async patterns, and packaging.
- [PHP Implementation Details](#8.3) — PHP base classes, Composer dependencies, and synchronous API.
- [C# Implementation Details](#8.4) — C# base classes, NuGet packaging, and .NET compatibility.
- [Go Implementation Details](#8.5) — Go module structure, base implementation, and compilation process.
- [Java Implementation Details](#8.6) — Java module structure, typed subclass pattern, and CompletableFuture-based async API.

**Sources:** [python/package.json:38-68](), [README.md:25]()

---

# Page: JavaScript/TypeScript Details

# JavaScript/TypeScript Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [dist/cjs/src/binance.js](dist/cjs/src/binance.js)
- [dist/cjs/src/pro/binance.js](dist/cjs/src/pro/binance.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/abstract/binance.d.ts](js/src/abstract/binance.d.ts)
- [js/src/abstract/binancecoinm.d.ts](js/src/abstract/binancecoinm.d.ts)
- [js/src/abstract/binanceus.d.ts](js/src/abstract/binanceus.d.ts)
- [js/src/abstract/binanceusdm.d.ts](js/src/abstract/binanceusdm.d.ts)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/binance.d.ts](js/src/binance.d.ts)
- [js/src/binance.js](js/src/binance.js)
- [js/src/pro/binance.d.ts](js/src/pro/binance.d.ts)
- [js/src/pro/binance.js](js/src/pro/binance.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)
- [wiki/exchanges/binance.md](wiki/exchanges/binance.md)

</details>



This document details the structure, development, and compilation processes specific to the JavaScript and TypeScript implementations within the CCXT library. It covers how TypeScript serves as the primary source, how it's compiled to JavaScript, and the conventions that ensure cross-language compatibility.

## TypeScript as the Source of Truth

The CCXT library uses TypeScript as its single source of truth for exchange implementations. All exchange-specific logic, including API calls, response parsing, and data normalization, is written in TypeScript files located in the `ts/src/` directory. This approach ensures consistency across all supported languages, as Python, PHP, C#, Go, and Java versions are transpiled from this TypeScript codebase.

The core TypeScript files are organized as follows:
*   `ts/src/base/Exchange.ts`: Defines the `BaseExchange` class, which all exchange implementations extend. This file contains the foundational logic for rate limiting, request signing, and unified data structures. [ts/src/base/Exchange.ts:58-61]()
*   `ts/src/abstract/`: Contains abstract base classes for each exchange (e.g., `ts/src/abstract/binance.ts`), which define the endpoint mappings and method signatures used by the transpiler. [js/src/binance.js:10-10]()
*   `ts/src/pro/`: Contains TypeScript source for WebSocket (CCXT Pro) implementations. [js/ccxt.js:147-156]()
*   `ts/src/*.ts`: Individual TypeScript files for each exchange (e.g., `ts/src/binance.ts`). These files contain the derived exchange classes that implement the unified API methods. [js/ccxt.js:44-146]()

Sources: [ts/src/base/Exchange.ts:58-61](), [js/ccxt.js:44-156](), [js/src/binance.js:10-10]()

### TypeScript Source File Structure

The `ts/src/` directory is the heart of the CCXT library's exchange implementations. Each exchange is typically represented by a single TypeScript file that imports types and utility functions from the base directory.

```mermaid
graph TD
    subgraph "ts/src/"
        [TS_BASE_EXCHANGE] --> ["base/Exchange.ts (BaseExchange Class)"]
        [TS_PRECISE] --> ["base/Precise.ts (Arithmetic)"]
        [TS_FUNCTIONS] --> ["base/functions/ (Utility Helpers)"]
        [TS_TYPES] --> ["base/types.ts (Type Definitions)"]
        [TS_ABSTRACT] --> ["abstract/ (Exchange Endpoint Mappings)"]
        [TS_PRO_DIR] --> ["pro/ (WebSocket Implementations)"]
        [TS_EXCHANGE_A] --> ["binance.ts"]
        [TS_EXCHANGE_B] --> ["okx.ts"]
    end

    ["base/Exchange.ts (BaseExchange Class)"] --> ["binance.ts"]
    ["base/Exchange.ts (BaseExchange Class)"] --> ["okx.ts"]
    ["abstract/ (Exchange Endpoint Mappings)"] --> ["binance.ts"]
    ["base/functions/ (Utility Helpers)"] --> ["base/Exchange.ts (BaseExchange Class)"]
    ["base/types.ts (Type Definitions)"] --> ["base/Exchange.ts (BaseExchange Class)"]
```

"TypeScript Source File Structure"

Sources: [ts/src/base/Exchange.ts:8-35](), [js/ccxt.d.ts:1-127](), [js/src/binance.js:8-15]()

## JavaScript Compilation and Distribution

The TypeScript source code is compiled into multiple JavaScript formats to support different environments, including Node.js (CommonJS and ESM) and browsers.

### Compilation Targets

The build system generates several outputs:
1.  **Modern JavaScript (ESM)**: Located in `js/src/`, these files use standard `import/export` syntax and are the primary output for modern Node.js and bundlers. [js/src/base/Exchange.js:8-21]()
2.  **CommonJS (CJS)**: Located in `dist/cjs/`, intended for older Node.js environments using `require()`. [dist/cjs/src/base/Exchange.js:5-16]()
3.  **Browser Bundles**: 
    *   `dist/ccxt.browser.js`: A full, unminified Webpack bundle for browser usage. [dist/ccxt.browser.js:1-6]()
    *   `dist/ccxt.browser.min.js`: A minified version of the browser bundle for production use. [dist/ccxt.browser.min.js:1-1]()

```mermaid
graph LR
    [TS_SRC] --> ["ts/src/*.ts (TypeScript Source)"]
    [TS_SRC] -- "tsc" --> [JS_ESM]
    [JS_ESM] --> ["js/src/*.js (ESM)"]
    [JS_ESM] -- "Transpiler" --> [JS_CJS]
    [JS_CJS] --> ["dist/cjs/src/*.js (CommonJS)"]
    [JS_ESM] -- "Webpack" --> [BROWSER_JS]
    [BROWSER_JS] --> ["dist/ccxt.browser.js"]
    [BROWSER_JS] -- "Minifier" --> [BROWSER_MIN]
    [BROWSER_MIN] --> ["dist/ccxt.browser.min.js"]
```

"TypeScript to JavaScript Compilation Flow"

Sources: [js/src/base/Exchange.js:1-35](), [dist/cjs/src/base/Exchange.js:1-33](), [dist/ccxt.browser.js:1-25]()

### JavaScript/TypeScript Entity Mapping

The following table maps high-level system concepts to their specific code entities in the JavaScript/TypeScript implementation.

| System Concept | TypeScript/JS Entity | Role |
| :--- | :--- | :--- |
| **Base Exchange** | `BaseExchange` class | Core logic for all exchanges [js/src/base/Exchange.js:58]() |
| **Utility Functions** | `functions` object | Shared helpers like `safeString`, `safeFloat` [js/src/base/Exchange.js:33-35]() |
| **Precision Math** | `Precise` class | Handles string-based high-precision arithmetic [js/src/base/Exchange.js:22]() |
| **Error Handling** | `errors` module | Defines `ExchangeError`, `AuthenticationError`, etc. [js/src/base/Exchange.js:21]() |
| **WS Client** | `WsClient` class | Manages WebSocket connections for CCXT Pro [js/src/base/Exchange.js:24]() |
| **Order Book** | `OrderBook` class | Maintains real-time L2/L3 order book state [js/src/base/Exchange.js:26]() |

Sources: [js/src/base/Exchange.js:21-58](), [js/ccxt.js:34-39]()

## Development and Contribution Guidelines

When contributing to CCXT, specific rules must be followed in the TypeScript source to ensure the transpilation system can correctly convert the code to other languages.

### Exchange Descriptor (`describe`)

Every exchange class must implement a `describe()` method. This method returns a configuration object that defines the exchange's capabilities, URLs, and API endpoints.

*   **Has Capabilities**: The `has` property declares which unified API methods are supported (e.g., `fetchMarkets`, `createOrder`). [js/src/binance.js:31-68]()
*   **API Definition**: The `api` property maps exchange-specific HTTP methods and paths to the library's internal calling mechanism. [wiki/Manual.md:30-37]()
*   **Rate Limiting**: The `rateLimit` property defines the minimum delay between requests in milliseconds. [js/src/binance.js:27-27]()

### Code Style Requirements

1.  **Variable Declaration**: Use `const` and `let`. The `var` keyword is avoided in the source TypeScript to maintain compatibility with modern standards. [ts/src/base/Exchange.ts:33-35]()
2.  **Safe Value Access**: Use helper functions like `safeValue`, `safeString`, and `safeInteger` to extract data from exchange responses. This prevents "undefined" errors and ensures consistent types across languages. [js/src/base/Exchange.js:35-35]()
3.  **Precise Arithmetic**: Never use standard floating-point math (e.g., `+`, `-`, `*`, `/`) for financial values. Always use the `Precise` class methods. [js/src/base/Exchange.js:22-22]()

Sources: [js/src/binance.js:22-167](), [js/src/base/Exchange.js:33-35](), [wiki/Manual.md:70-74]()

## Browser Implementation Details

The browser bundle (`dist/ccxt.browser.js`) includes minimal implementations of essential utilities to ensure functionality without Node.js dependencies.

*   **EventEmitter**: A minimal version is included to support event-driven patterns like those used in CCXT Pro. [dist/ccxt.browser.js:215-223]()
*   **Base64**: A custom implementation of `base64` encoding and decoding is provided for browser environments. [dist/ccxt.browser.js:69-84]()
*   **Promisify**: The `asPromise` utility converts standard callback-style functions into Promises to maintain the library's async/await interface. [dist/ccxt.browser.js:25-56]()

Sources: [dist/ccxt.browser.js:8-56](), [dist/ccxt.browser.js:64-84](), [dist/ccxt.browser.js:204-223]()

---

# Page: Python Implementation Details

# Python Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ccxt/abstract/binance.py](python/ccxt/abstract/binance.py)
- [python/ccxt/abstract/binancecoinm.py](python/ccxt/abstract/binancecoinm.py)
- [python/ccxt/abstract/binanceus.py](python/ccxt/abstract/binanceus.py)
- [python/ccxt/abstract/binanceusdm.py](python/ccxt/abstract/binanceusdm.py)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/binance.py](python/ccxt/async_support/binance.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/binance.py](python/ccxt/binance.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/apex.py](python/ccxt/pro/apex.py)
- [python/ccxt/pro/binance.py](python/ccxt/pro/binance.py)
- [python/ccxt/pro/bitmex.py](python/ccxt/pro/bitmex.py)
- [python/ccxt/pro/bybit.py](python/ccxt/pro/bybit.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/pro/cryptocom.py](python/ccxt/pro/cryptocom.py)
- [python/ccxt/pro/gate.py](python/ccxt/pro/gate.py)
- [python/ccxt/pro/okx.py](python/ccxt/pro/okx.py)
- [python/ccxt/pro/p2b.py](python/ccxt/pro/p2b.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_safe_methods.py](python/ccxt/test/base/test_safe_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)

</details>



## Purpose and Scope

This document describes the Python-specific implementation details of the CCXT library. It covers the Python directory structure, base classes, synchronous and asynchronous API patterns, transpilation specifics, and packaging. The Python implementation is unique in that it provides both a synchronous and an asynchronous interface, largely generated from a single TypeScript source through the transpilation pipeline.

---

## Python Directory Structure

The Python implementation resides in the `python/` directory. It separates manually-written base logic from the generated (transpiled) exchange-specific classes.

```
python/
├── ccxt/
│   ├── __init__.py               # Sync package entry point
│   ├── base/                     # Manually-written base classes (NOT transpiled)
│   │   ├── exchange.py           # Base Exchange class (Sync)
│   │   ├── errors.py             # Exception hierarchy [python/ccxt/base/errors.py:1-274]
│   │   ├── precise.py            # Arbitrary precision arithmetic
│   │   ├── decimal_to_precision.py # Numeric formatting utilities
│   │   └── types.py              # Type hints for exchange methods [python/ccxt/binance.py:10]
│   ├── async_support/            # Asynchronous implementation
│   │   ├── __init__.py           # Async package entry point
│   │   ├── base/                 # Manually-written async base classes
│   │   │   ├── exchange.py       # Async base Exchange class
│   │   │   └── ws/               # WebSocket base classes (Pro)
│   │   ├── binance.py            # Transpiled async Binance [python/ccxt/async_support/binance.py:41]
│   │   └── [exchange].py         # Other transpiled async exchanges
│   ├── pro/                      # CCXT Pro (WebSocket) implementations
│   │   ├── binance.py            # Async WS Binance [python/ccxt/pro/binance.py:19]
│   │   └── [exchange].py         # Other async WS exchanges
│   ├── binance.py                # Transpiled sync Binance [python/ccxt/binance.py:40]
│   └── [exchange].py             # Other transpiled sync exchanges
└── setup.py                      # PyPI packaging script
```

Sources: [python/ccxt/binance.py:1-40](), [python/ccxt/async_support/binance.py:1-41](), [python/ccxt/pro/binance.py:1-19](), [python/ccxt/base/errors.py:1-273]()

---

## Base Classes vs Transpiled Exchange Classes

The Python implementation uses a hybrid approach where base infrastructure is manually written to handle language-specific I/O, while exchange-specific logic is transpiled.

### System Mapping: Code Entity Space

The following diagram maps high-level system components to their specific Python code entities.

Title: Python Code Entity Mapping
```mermaid
graph TB
    subgraph "Base Infrastructure (Manual)"
        SYNC_BASE["python/ccxt/base/exchange.py<br/>class Exchange"]
        ASYNC_BASE["python/ccxt/async_support/base/exchange.py<br/>class Exchange"]
        ERR_BASE["python/ccxt/base/errors.py<br/>class ExchangeError"]
        PREC["python/ccxt/base/precise.py<br/>class Precise"]
    end
    
    subgraph "Exchange Implementations (Transpiled)"
        SYNC_EX["python/ccxt/binance.py<br/>class binance(Exchange, ImplicitAPI)"]
        ASYNC_EX["python/ccxt/async_support/binance.py<br/>class binance(Exchange, ImplicitAPI)"]
        PRO_EX["python/ccxt/pro/binance.py<br/>class binance(async_support.binance)"]
    end

    SYNC_EX -- "inherits" --> SYNC_BASE
    ASYNC_EX -- "inherits" --> ASYNC_BASE
    PRO_EX -- "inherits" --> ASYNC_EX
    
    SYNC_EX -- "imports" --> ERR_BASE
    SYNC_EX -- "imports" --> PREC
```

Sources: [python/ccxt/binance.py:6-40](), [python/ccxt/async_support/binance.py:6-41](), [python/ccxt/pro/binance.py:6-19](), [python/ccxt/base/errors.py:70-71]()

---

## Synchronous and Asynchronous Patterns

CCXT Python supports two distinct I/O modes. The transpiler generates two versions of every exchange class: one for the `ccxt` namespace (Sync) and one for `ccxt.async_support` (Async).

### Data Flow: Request Execution

Title: Sync vs Async Request Execution Flow
```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant SyncEx as "ccxt.binance (Sync)"
    participant AsyncEx as "ccxt.async_support.binance (Async)"
    participant Net as "Networking Layer"

    Note over App, SyncEx: Synchronous Call
    App->>SyncEx: fetch_ticker('BTC/USDT')
    SyncEx->>SyncEx: describe()
    SyncEx->>Net: HTTP GET (Blocking)
    Net-->>SyncEx: JSON Response
    SyncEx-->>App: Normalized Ticker Object

    Note over App, AsyncEx: Asynchronous Call
    App->>AsyncEx: await fetch_ticker('BTC/USDT')
    AsyncEx->>AsyncEx: describe()
    AsyncEx->>Net: await HTTP GET (Non-blocking)
    Net-->>AsyncEx: JSON Response
    AsyncEx-->>App: Normalized Ticker Object
```

Sources: [python/ccxt/binance.py:40-42](), [python/ccxt/async_support/binance.py:41-43](), [python/ccxt/pro/binance.py:21-25]()

### Implementation Details
1.  **Sync Implementation**: Found in `python/ccxt/[exchange].py`. These classes inherit from `ccxt.base.exchange.Exchange`. They use blocking network calls (typically via `requests`).
2.  **Async Implementation**: Found in `python/ccxt/async_support/[exchange].py`. These classes inherit from `ccxt.async_support.base.exchange.Exchange` and use `asyncio` and `aiohttp` for non-blocking I/O [python/ccxt/async_support/binance.py:6-8]().
3.  **WebSocket (Pro)**: Found in `python/ccxt/pro/[exchange].py`. These inherit from the `async_support` version of the exchange [python/ccxt/pro/binance.py:19](). They utilize `ArrayCache` variants for efficient real-time data storage [python/ccxt/pro/binance.py:7]().

---

## Error Handling

CCXT uses a unified exception hierarchy defined in `python/ccxt/base/errors.py`. All exchange-specific errors are mapped to these base classes during the response parsing phase.

### Exception Hierarchy
The hierarchy is structured to allow users to catch broad categories of errors (e.g., `NetworkError`) or specific issues (e.g., `RateLimitExceeded`).

| Base Class | Subclasses (Examples) | Purpose |
| :--- | :--- | :--- |
| `BaseError` | `ExchangeError`, `OperationFailed` | Root of all CCXT exceptions [python/ccxt/base/errors.py:66] |
| `ExchangeError` | `AuthenticationError`, `InsufficientFunds`, `InvalidOrder` | Errors returned by the exchange API [python/ccxt/base/errors.py:70] |
| `AuthenticationError` | `PermissionDenied`, `AccountSuspended` | API key or permission issues [python/ccxt/base/errors.py:74] |
| `InvalidOrder` | `OrderNotFound`, `DuplicateOrderId` | Issues with order parameters or existence [python/ccxt/base/errors.py:138] |
| `NetworkError` | `DDoSProtection`, `RateLimitExceeded`, `RequestTimeout` | Connectivity and throttling issues [python/ccxt/base/errors.py:182] |

Sources: [python/ccxt/base/errors.py:7-63](), [python/ccxt/base/errors.py:66-227]()

---

## Type Hints and Metadata

The Python implementation makes extensive use of `ccxt.base.types` to provide IDE autocompletion and static type checking for unified response objects like `Ticker`, `Order`, and `OrderBook`.

### Example Metadata: Binance `describe()`
Each exchange implementation includes a `describe()` method that returns a dictionary defining its capabilities (`has`), URLs, and API endpoints.

```python
class binance(Exchange, ImplicitAPI):
    def describe(self) -> object:
        return self.deep_extend(super(binance, self).describe(), {
            'id': 'binance',
            'name': 'Binance',
            'rateLimit': 50,
            'has': {
                'spot': True,
                'margin': True,
                'swap': True,
                'future': True,
                'fetchBalance': True,
                'createOrder': True,
                # ...
            },
            # ...
        })
```

Sources: [python/ccxt/binance.py:40-92](), [python/ccxt/async_support/binance.py:41-93](), [python/ccxt/pro/binance.py:25-50]()

---

## Packaging

The library is distributed via PyPI as the `ccxt` package. The `setup.py` script manages dependencies such as `cryptography`, `requests`, and `aiohttp`.

- **Entry Points**: `python/ccxt/__init__.py` exposes the synchronous exchanges, while `python/ccxt/async_support/__init__.py` exposes the asynchronous ones.
- **Transpilation Notice**: Most files in the `ccxt/` and `ccxt/async_support/` directories contain a header warning that they are generated and should not be edited manually [python/ccxt/binance.py:3-4]().

Sources: [python/ccxt/binance.py:1-5](), [python/ccxt/async_support/binance.py:1-5](), [python/ccxt/pro/binance.py:1-5]()

---

# Page: PHP Implementation Details

# PHP Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [php/Exchange.php](php/Exchange.php)
- [php/abstract/binance.php](php/abstract/binance.php)
- [php/abstract/binancecoinm.php](php/abstract/binancecoinm.php)
- [php/abstract/binanceus.php](php/abstract/binanceus.php)
- [php/abstract/binanceusdm.php](php/abstract/binanceusdm.php)
- [php/async/Exchange.php](php/async/Exchange.php)
- [php/async/abstract/binance.php](php/async/abstract/binance.php)
- [php/async/abstract/binancecoinm.php](php/async/abstract/binancecoinm.php)
- [php/async/abstract/binanceus.php](php/async/abstract/binanceus.php)
- [php/async/abstract/binanceusdm.php](php/async/abstract/binanceusdm.php)
- [php/async/binance.php](php/async/binance.php)
- [php/binance.php](php/binance.php)
- [php/pro/ClientTrait.php](php/pro/ClientTrait.php)
- [php/pro/base/functions.php](php/pro/base/functions.php)
- [php/pro/binance.php](php/pro/binance.php)
- [php/pro/bingx.php](php/pro/bingx.php)
- [php/pro/bitmex.php](php/pro/bitmex.php)
- [php/pro/bybit.php](php/pro/bybit.php)
- [php/pro/cryptocom.php](php/pro/cryptocom.php)
- [php/pro/gate.php](php/pro/gate.php)
- [php/pro/htx.php](php/pro/htx.php)
- [php/pro/okx.php](php/pro/okx.php)
- [php/test/base/test_safe_methods.php](php/test/base/test_safe_methods.php)
- [python/README.md](python/README.md)
- [python/ccxt/__init__.py](python/ccxt/__init__.py)
- [python/ccxt/async_support/__init__.py](python/ccxt/async_support/__init__.py)
- [python/ccxt/async_support/base/exchange.py](python/ccxt/async_support/base/exchange.py)
- [python/ccxt/async_support/base/ws/functions.py](python/ccxt/async_support/base/ws/functions.py)
- [python/ccxt/base/exchange.py](python/ccxt/base/exchange.py)
- [python/ccxt/pro/__init__.py](python/ccxt/pro/__init__.py)
- [python/ccxt/test/exchange/sync/test_fetch_tickers.py](python/ccxt/test/exchange/sync/test_fetch_tickers.py)
- [python/package.json](python/package.json)
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)

</details>



This page documents the PHP-specific implementation details of the CCXT library, including base class structure, Composer dependencies, synchronous API, asynchronous ReactPHP extension, and type handling.

## Overview

CCXT's PHP implementation follows a unique architecture where exchange-specific classes are **transpiled from TypeScript**, while base classes are **manually implemented in PHP**. This approach provides:

- **Language-native base classes**: `php/Exchange.php` implements core functionality in idiomatic PHP [php/Exchange.php:64-79]().
- **Transpiled exchange classes**: All exchange implementations (e.g., `php/binance.php`) are automatically generated from TypeScript [php/binance.php:5-11]().
- **Dual execution models**: Both synchronous (blocking) and asynchronous (ReactPHP-based) APIs [php/async/Exchange.php:51-53]().
- **Composer integration**: Standard PHP package management with dependency isolation [python/package.json:1-4]().

```mermaid
graph TB
    TS_SRC["TypeScript Source<br/>ts/src/binance.ts"]
    TRANSPILER["Custom Transpiler<br/>build/transpile.ts"]
    
    PHP_BASE["Manual PHP Base<br/>php/Exchange.php<br/>php/async/Exchange.php"]
    PHP_EXCHANGES["Transpiled Exchanges<br/>php/binance.php"]
    
    SYNC["Synchronous API<br/>ccxt\\Exchange<br/>cURL HTTP Client"]
    ASYNC["Asynchronous API<br/>ccxt\\async\\Exchange<br/>ReactPHP Browser"]
    
    TS_SRC --> |"npm run transpileRest -- --php"| TRANSPILER
    TRANSPILER --> |"Generates"| PHP_EXCHANGES
    
    PHP_BASE --> |"Extends"| SYNC
    PHP_BASE --> |"Extends"| ASYNC
    
    PHP_EXCHANGES --> |"Extends"| SYNC
    PHP_EXCHANGES --> |"Also extends"| ASYNC
    
    SYNC --> |"Blocking I/O"| USER_SYNC["User Application"]
    ASYNC --> |"Non-blocking I/O"| USER_ASYNC["User Application"]
    
    style PHP_BASE fill:#f9f9f9
    style PHP_EXCHANGES fill:#e8f4ff
```

**PHP Implementation Architecture**

Sources: [python/package.json:112-115](), [php/Exchange.php:64-79](), [php/async/Exchange.php:51-53]()

## Dual Architecture: Sync vs Async

### Synchronous Implementation
The synchronous implementation (`ccxt\BaseExchange`) uses blocking PHP routines for HTTP requests. It is the default implementation for standard PHP scripts.
- **HTTP Client**: Manages cURL options via `public $curl_options` [php/Exchange.php:78]().
- **Blocking**: Each request blocks execution until a response is received or timeout occurs [php/Exchange.php:87]().

### Asynchronous Implementation
The asynchronous implementation (`ccxt\async\BaseExchange`) inherits from the synchronous base but overrides the I/O layer using ReactPHP [php/async/Exchange.php:51]().
- **HTTP Client**: Uses `React\Http\Browser` [php/async/Exchange.php:80-82]().
- **Event Loop**: Integrates with `React\EventLoop\Loop` [php/async/Exchange.php:43]().
- **Non-blocking**: Uses `React\Async\async` and `await` patterns to handle concurrent requests [php/async/Exchange.php:154-157]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        SyncClass["ccxt\\BaseExchange"]
        AsyncClass["ccxt\\async\\BaseExchange"]
        ReactBrowser["React\\Http\\Browser"]
        Connector["React\\Socket\\Connector"]
    end

    subgraph "Execution Space"
        Blocking["Blocking I/O (cURL/Stream)"]
        NonBlocking["Event Loop (ReactPHP)"]
    end

    SyncClass --> Blocking
    AsyncClass --> NonBlocking
    AsyncClass --> ReactBrowser
    ReactBrowser --> Connector
```

Sources: [php/Exchange.php:74-87](), [php/async/Exchange.php:51-82](), [php/async/Exchange.php:154-157]()

## Composer Dependencies

CCXT PHP requires several external libraries for cryptography and networking, specified in the build and runtime environment.

| Dependency | Purpose | Source |
|------------|---------|--------|
| `kornrunner/keccak` | Keccak/SHA3 hashing | [php/Exchange.php:34]() |
| `react/http` | Async HTTP client (ReactPHP) | [php/async/Exchange.php:80]() |
| `clue/socks-react` | SOCKS proxy support for Async | [php/async/Exchange.php:137-139]() |
| `StarkNet\Crypto` | StarkNet L2 signing | [php/Exchange.php:36-39]() |
| `Elliptic\EC` | ECDSA and EdDSA signing | [php/Exchange.php:41-42]() |
| `MessagePack` | MessagePack serialization | [php/Exchange.php:33]() |

Sources: [php/Exchange.php:33-45](), [php/async/Exchange.php:80-139]()

## Proxy Configuration

The PHP implementation supports multiple proxy protocols. In the async implementation, these are handled via specialized connectors provided by the ReactPHP ecosystem.

- **HTTP/HTTPS Proxies**: Handled by `\Clue\React\HttpProxy\ProxyConnector` [php/async/Exchange.php:126-130]().
- **SOCKS Proxies**: Handled by `\Clue\React\Socks\Client` [php/async/Exchange.php:137-142]().

```mermaid
graph TD
    User["Exchange Instance"]
    ProxyCheck["check_proxy_settings()"]
    SetAgents["setProxyAgents()"]
    
    User --> ProxyCheck
    ProxyCheck --> SetAgents
    SetAgents --> |"HTTP"| HttpConn["ProxyConnector"]
    SetAgents --> |"SOCKS"| SocksConn["Socks Client"]
    
    HttpConn --> Browser["React\\Http\\Browser"]
    SocksConn --> Browser
```

**Proxy Setup Data Flow**

Sources: [php/async/Exchange.php:122-152](), [php/async/Exchange.php:176-178]()

## Key Functions and Classes

### `ccxt\BaseExchange` (Base Class)
The foundation of all exchange implementations.
- **Properties**: Stores exchange metadata like `id`, `timeout`, and `rateLimit` [php/Exchange.php:82-87]().
- **Markets**: Holds normalized market data in `$this->markets` [php/Exchange.php:160]().

### `ccxt\async\BaseExchange` (Async Base)
Extends the base class to provide asynchronous capabilities.
- **`fetch()`**: Wraps the transport in an async promise [php/async/Exchange.php:154-157]().
- **`setProxyAgents()`**: Dynamically configures proxy connectors for the ReactPHP browser [php/async/Exchange.php:122-152]().

### Throttling and Rate Limiting
- **`Throttler`**: The async implementation uses a specialized `Throttler` class to manage request timing [php/async/Exchange.php:59]().
- **`rateLimit`**: Defined in milliseconds (e.g., `50` for Binance) [php/binance.php:17]().

Sources: [php/Exchange.php:82-160](), [php/async/Exchange.php:51-157](), [php/binance.php:11-17]()

## Data Flow: HTTP Request

The following diagram illustrates the data flow when an async request is made.

```mermaid
sequenceDiagram
    participant App as User Application
    participant Ex as ccxt\async\Exchange
    participant Browser as React\Http\Browser
    participant API as Exchange API

    App->>Ex: fetch_ticker('BTC/USDT')
    Ex->>Ex: sign(url, method, headers, body)
    Ex->>Browser: request(method, url, headers, body)
    Browser->>API: HTTP Request
    API-->>Browser: JSON Response
    Browser-->>Ex: Response Object
    Ex->>Ex: handle_errors(code, reason, url, method)
    Ex->>Ex: parse_ticker(response)
    Ex-->>App: Normalized Ticker Object
```

Sources: [php/async/Exchange.php:154-163](), [php/async/Exchange.php:194-200]()

## Implementation Details

### Precision and Rounding
CCXT PHP uses several constants to define rounding behavior:
- `TRUNCATE = 0` [php/Exchange.php:50]()
- `ROUND = 1` [php/Exchange.php:51]()
- `DECIMAL_PLACES = 2` [php/Exchange.php:56]()
- `SIGNIFICANT_DIGITS = 3` [php/Exchange.php:57]()
- `TICK_SIZE = 4` [php/Exchange.php:58]()

### User Agent
The library generates a default User-Agent string. User agents can be customized or selected from a predefined list including `chrome`, `chrome39`, and `chrome100` [php/Exchange.php:117-121]().

### Timeouts
Timeouts are defined in milliseconds. The default is `10000` (10 seconds) [php/Exchange.php:87]().

Sources: [php/Exchange.php:50-58](), [php/Exchange.php:87-121]()

---

# Page: C# Implementation Details

# C# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cs/ccxt/api/bybit.cs](cs/ccxt/api/bybit.cs)
- [cs/ccxt/api/bybiteu.cs](cs/ccxt/api/bybiteu.cs)
- [cs/ccxt/api/myokx.cs](cs/ccxt/api/myokx.cs)
- [cs/ccxt/api/okx.cs](cs/ccxt/api/okx.cs)
- [cs/ccxt/api/okxus.cs](cs/ccxt/api/okxus.cs)
- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.Errors.cs](cs/ccxt/base/Exchange.Errors.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/bybit.cs](cs/ccxt/exchanges/bybit.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/exchanges/myokx.cs](cs/ccxt/exchanges/myokx.cs)
- [cs/ccxt/exchanges/okx.cs](cs/ccxt/exchanges/okx.cs)
- [cs/ccxt/exchanges/okxus.cs](cs/ccxt/exchanges/okxus.cs)
- [cs/ccxt/exchanges/pro/bitget.cs](cs/ccxt/exchanges/pro/bitget.cs)
- [cs/ccxt/exchanges/pro/bybiteu.cs](cs/ccxt/exchanges/pro/bybiteu.cs)
- [cs/ccxt/exchanges/pro/lighter.cs](cs/ccxt/exchanges/pro/lighter.cs)
- [cs/ccxt/exchanges/pro/okxus.cs](cs/ccxt/exchanges/pro/okxus.cs)
- [cs/ccxt/exchanges/pro/wrappers/bybiteu.cs](cs/ccxt/exchanges/pro/wrappers/bybiteu.cs)
- [cs/ccxt/exchanges/pro/wrappers/lighter.cs](cs/ccxt/exchanges/pro/wrappers/lighter.cs)
- [cs/ccxt/exchanges/pro/wrappers/okxus.cs](cs/ccxt/exchanges/pro/wrappers/okxus.cs)
- [cs/ccxt/wrappers/bybit.cs](cs/ccxt/wrappers/bybit.cs)
- [cs/ccxt/wrappers/bybiteu.cs](cs/ccxt/wrappers/bybiteu.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/ccxt/wrappers/okx.cs](cs/ccxt/wrappers/okx.cs)
- [cs/ccxt/wrappers/okxus.cs](cs/ccxt/wrappers/okxus.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)

</details>



## Purpose and Scope

This page documents the C# implementation of the CCXT library, covering the transpilation process from TypeScript source code, base class architecture, build system, testing infrastructure, and NuGet package distribution. 

The C# implementation follows CCXT's unified architecture where **base classes are manually maintained** while **exchange-specific classes are automatically transpiled** from TypeScript source. For general information about CCXT's multi-language support strategy, see [Multi-Language Support](#1.2). For installation instructions, see [C# and Go Installation](#2.4).

---

## Architecture Overview

The C# implementation consists of two distinct code categories: manually-maintained base classes and auto-generated exchange implementations.

### System Architecture Diagram
The following diagram bridges the "Natural Language Space" of system components to the "Code Entity Space" of specific files and classes.

```mermaid
graph TB
    subgraph "TypeScript Source (Source of Truth)"
        TS_BASE["ts/src/base/Exchange.ts<br/>Base definitions"]
        TS_EXCH["ts/src/binance.ts<br/>Exchange logic"]
        TS_PRO["ts/src/pro/binance.ts<br/>WebSocket logic"]
    end
    
    subgraph "C# Base Layer (Manually Maintained)"
        CS_BASE["cs/ccxt/base/Exchange.cs<br/>Core partial class"]
        CS_BASE_METHODS["cs/ccxt/base/Exchange.BaseMethods.cs<br/>describe() & Unified API"]
        CS_WRAPPERS["cs/ccxt/base/Exchange.Wrappers.cs<br/>Unified Async Wrappers"]
    end
    
    subgraph "Generated Layer (Transpiled)"
        CS_EXCH["cs/ccxt/exchanges/binance.cs<br/>Transpiled Exchange class"]
        CS_API["cs/ccxt/api/binance.cs<br/>Low-level API methods"]
        CS_WRAP_EXCH["cs/ccxt/wrappers/binance.cs<br/>Type-safe wrappers"]
    end
    
    subgraph "Build Output"
        DLL["ccxt.dll<br/>NuGet Package"]
    end
    
    TS_EXCH -->|"Transpiler"| CS_EXCH
    TS_EXCH -->|"Transpiler"| CS_API
    TS_EXCH -->|"Transpiler"| CS_WRAP_EXCH
    
    CS_BASE -.->|"Partial Class"| CS_BASE_METHODS
    CS_BASE_METHODS -.->|"Inherited by"| CS_EXCH
    CS_EXCH -.->|"Wrapped by"| CS_WRAP_EXCH
    
    CS_BASE --> DLL
    CS_EXCH --> DLL
    CS_WRAP_EXCH --> DLL
```
**Sources:** [cs/ccxt/base/Exchange.BaseMethods.cs:5-6](), [cs/ccxt/exchanges/bybit.cs:6-7](), [cs/ccxt/wrappers/bybit.cs:7-8]()

### Key Principles

| Aspect | Implementation |
|--------|---------------|
| **Base Classes** | Manually written in C# using `partial class` definitions [cs/ccxt/base/Exchange.BaseMethods.cs:5-6]() |
| **Exchange Classes** | Auto-generated from TypeScript source, inheriting from `Exchange` [cs/ccxt/exchanges/okx.cs:6-7]() |
| **Target Framework** | .NET 7.0+ / .NET 8.0 / .NET 9.0 compatibility |
| **Wrappers** | Type-safe wrappers for unified methods to avoid `object` returns [cs/ccxt/base/Exchange.Wrappers.cs:14-18]() |

---

## Directory Structure

The C# implementation follows a clear separation between manually-maintained and generated code:

```
cs/
├── ccxt/
│   ├── api/                     # Auto-generated low-level API endpoints
│   ├── base/                    # Manually maintained base classes
│   │   ├── Exchange.BaseMethods.cs # Generated base methods like describe()
│   │   ├── Exchange.Wrappers.cs # Async wrappers for unified API
│   │   └── Exchange.MetaData.cs # Versioning and exchange list
│   ├── exchanges/               # Auto-generated REST exchange implementations
│   ├── wrappers/                # Type-safe wrappers for generated exchanges
│   └── ccxt.csproj              # .NET Project file
└── tests/
    └── Generated/               # Transpiled test suite
```
**Sources:** [cs/ccxt/base/Exchange.BaseMethods.cs:1-6](), [cs/ccxt/base/Exchange.Wrappers.cs:1-8](), [cs/ccxt/base/Exchange.MetaData.cs:1-8]()

---

## Base Class Architecture

### Core Base Classes

The `BaseExchange` class in C# is split across multiple files using the `partial` keyword to separate manual logic from generated boilerplate.

```mermaid
graph LR
    subgraph "BaseExchange Class (Partial)"
        BaseMethods["Exchange.BaseMethods.cs<br/>Generated describe()"]
        Wrappers["Exchange.Wrappers.cs<br/>Type-safe Task wrappers"]
        MetaData["Exchange.MetaData.cs<br/>Version & Registry"]
    end
    
    subgraph "Generated Exchange"
        Bybit["class bybit : Exchange"]
        OKX["class okx : Exchange"]
    end
    
    BaseMethods --- Wrappers
    Wrappers --- MetaData
    MetaData -.->|"Inherited by"| Bybit
    MetaData -.->|"Inherited by"| OKX
```
**Sources:** [cs/ccxt/base/Exchange.BaseMethods.cs:5-6](), [cs/ccxt/exchanges/bybit.cs:6-7](), [cs/ccxt/exchanges/okx.cs:6-7]()

### Key Methods and Data Flow

1.  **`describe()`**: Returns the exchange capability metadata. It is generated in `Exchange.BaseMethods.cs` and overridden in specific exchanges [cs/ccxt/base/Exchange.BaseMethods.cs:9-11]().
2.  **Unified Wrappers**: Methods like `FetchMarkets` wrap the internal `fetchMarkets` implementation to provide type-safe returns (e.g., `List<MarketInterface>`) instead of raw `object` [cs/ccxt/base/Exchange.Wrappers.cs:14-18]().
3.  **Async Pattern**: All network-related methods return `Task<T>`, adhering to the C# TAP (Task-based Asynchronous Pattern) [cs/ccxt/wrappers/bybit.cs:29-33]().
4.  **Low-Level API**: The `api/` directory contains classes like `bybit` that implement methods such as `publicGetSpotV3PublicSymbols`, which call `callAsync<T>` [cs/ccxt/api/bybit.cs:16-19]().

---

## Transpilation Process

The C# code is generated by the CCXT transpiler. This system maps TypeScript syntax to C# equivalents.

### Transpilation Mapping Table

| TypeScript Entity | C# Equivalent | Code Reference |
|-------------------|---------------|----------------|
| `Promise<T>` | `Task<T>` | [cs/ccxt/wrappers/bybit.cs:49-49]() |
| `Dictionary<string, any>` | `Dictionary<string, object>` | [cs/ccxt/base/Exchange.BaseMethods.cs:11-11]() |
| `number` | `double` or `Int64` | [cs/ccxt/base/Exchange.Wrappers.cs:39-39]() |
| `this.deepExtend()` | `this.deepExtend()` | [cs/ccxt/exchanges/bybit.cs:10-10]() |

**Sources:** [cs/ccxt/base/Exchange.Wrappers.cs:14-18](), [cs/ccxt/exchanges/bybit.cs:10-11]()

---

## Testing Framework

The C# implementation is validated through a series of generated tests located in `cs/tests/Generated/`.

### Test Execution Flow

The `testMainClass` in `cs/tests/Generated/TestMethods.cs` manages the execution of various test types, including static request/response tests and live integration tests.

```mermaid
graph TD
    START["testMainClass.init()"]
    ARGS["parseCliArgsAndProps()"]
    
    subgraph "Test Execution"
        STATIC_REQ["runStaticRequestTests()"]
        STATIC_RES["runStaticResponseTests()"]
        LIVE["startTest() (Live)"]
    end
    
    START --> ARGS
    ARGS --> STATIC_REQ
    ARGS --> STATIC_RES
    ARGS --> LIVE
```
**Sources:** [cs/tests/Generated/TestMethods.cs:55-75](), [cs/tests/Generated/TestMethods.cs:122-123]()

### Base Initialization Tests
The `BaseTest` class performs initial validation of language-specific features and common utility functions before exchange-specific tests run.

| Test Function | Purpose | Reference |
|---------------|---------|-----------|
| `testPrecise` | Validates high-precision arithmetic | [cs/tests/Generated/Base/tests.init.cs:29-29]() |
| `testCryptography` | Validates hashing and signing | [cs/tests/Generated/Base/tests.init.cs:18-18]() |
| `testSafeMethods` | Validates null-safe dictionary access | [cs/tests/Generated/Base/tests.init.cs:30-30]() |
| `testInitThrottler` | Validates rate limiter configuration | [cs/tests/Generated/Base/test.afterConstructor.cs:10-10]() |

**Sources:** [cs/tests/Generated/Base/tests.init.cs:10-75](), [cs/tests/Generated/Base/test.afterConstructor.cs:10-28]()

---

## .NET Compatibility and NuGet

### NuGet Packaging
The project is distributed as the `ccxt` NuGet package. It includes:
*   **REST Exchanges**: In the `ccxt` namespace [cs/ccxt/exchanges/bybit.cs:1-6]().
*   **WebSocket Exchanges**: In the `ccxt.pro` namespace [cs/tests/Generated/Base/tests.init.cs:1-2]().
*   **Metadata**: Versioning is tracked in `Exchange.MetaData.cs` [cs/ccxt/base/Exchange.MetaData.cs:6-6]().

### Configuration Properties
Exchange instances support standard CCXT configuration via `Dictionary<string, object>`:
*   `apiKey`, `secret`, `uid`, `password` [cs/tests/Generated/Base/test.afterConstructor.cs:129-133]()
*   `enableRateLimit`, `timeout` [cs/tests/Generated/TestMethods.cs:108-109]()
*   `sandbox` mode [cs/tests/Generated/Base/test.afterConstructor.cs:47-50]()

**Sources:** [cs/ccxt/base/Exchange.MetaData.cs:6-8](), [cs/tests/Generated/TestMethods.cs:105-111](), [cs/tests/Generated/Base/test.afterConstructor.cs:129-145]()

---

# Page: Go Implementation Details

# Go Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.fetchTrades.go](go/tests/base/test.fetchTrades.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/test.ticker.go](go/tests/base/test.ticker.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/bybit.go](go/v4/bybit.go)
- [go/v4/bybit_wrapper.go](go/v4/bybit_wrapper.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_errors.go](go/v4/exchange_errors.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/gate.go](go/v4/gate.go)
- [go/v4/gate_api.go](go/v4/gate_api.go)
- [go/v4/gate_wrapper.go](go/v4/gate_wrapper.go)
- [go/v4/myokx_api.go](go/v4/myokx_api.go)
- [go/v4/okx.go](go/v4/okx.go)
- [go/v4/okx_api.go](go/v4/okx_api.go)
- [go/v4/okx_wrapper.go](go/v4/okx_wrapper.go)
- [go/v4/okxus_api.go](go/v4/okxus_api.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)

</details>



This document covers the implementation details specific to the Go language version of CCXT. It explains the Go module structure, the base implementation, and the transpilation process from TypeScript source code to Go.

---

## Go Module Structure

The Go implementation is organized as a Go module located in the `go/` directory. The structure follows Go's standard module conventions, with the core library residing in the `v4` package.

```
go/
├── v4/                       # Main package (v4 module)
│   ├── exchange.go           # Core Exchange struct and manual base logic
│   ├── exchange_interface.go # Interface definitions (IBaseExchange, ICoreExchange)
│   ├── exchange_generated.go # Transpiled base methods and capability flags
│   ├── exchange_dynamic.go   # Dynamic exchange instantiation logic
│   ├── exchange_metadata.go  # Version and supported exchange list
│   ├── exchange_typed_interface.go # Auto-generated typed interfaces
│   ├── exchange_wrapper_structs.go # Option structs for unified methods
│   ├── *_wrapper.go          # Typed wrappers for exchanges (e.g., bybit_wrapper.go)
│   ├── *.go                  # Transpiled exchange implementations (e.g., bybit.go)
│   └── pro/                  # WebSocket implementations
│       ├── exchange_metadata.go # Pro version and WS supported exchanges
│       └── *.go              # Transpiled WS exchange implementations
└── tests/                    # Test infrastructure
    ├── base/                 # Base test utilities and transpiled tests
    └── main.go               # Test runner entry point
```

The `v4` directory contains the primary CCXT package. Exchange-specific implementations like `bybit.go` [go/v4/bybit.go:6-14]() are transpiled from their TypeScript counterparts. Each exchange typically consists of a `*Core` struct [go/v4/bybit.go:6-8]() and a high-level wrapper [go/v4/bybit_wrapper.go:3-7]().

**Code Entity Mapping Diagram:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        BASE_LOGIC["Base Exchange Logic"]
        EXCH_IMPL["Exchange Implementations"]
        DYNAMIC_INIT["Dynamic Instantiation"]
        TYPES["Type Definitions"]
    end

    subgraph "Code Entity Space"
        EXCH_STRUCT["Exchange struct\n(go/v4/exchange.go)"]
        EXCH_CORE["BybitCore struct\n(go/v4/bybit.go)"]
        DYN_CREATE["DynamicallyCreateInstance\n(go/v4/exchange_dynamic.go)"]
        I_CORE["IExchange interface\n(go/v4/exchange_typed_interface.go)"]
    end

    BASE_LOGIC --- EXCH_STRUCT
    EXCH_IMPL --- EXCH_CORE
    DYNAMIC_INIT --- DYN_CREATE
    TYPES --- I_CORE
```

Sources: [go/v4/bybit.go:6-14](), [go/v4/bybit_wrapper.go:3-7](), [go/v4/exchange_dynamic.go:6-50](), [go/v4/exchange_typed_interface.go:8-100]()

---

## Base Implementation

The Go base implementation consists of the `Exchange` struct and several interfaces. Unlike exchange implementations, the core `Exchange` struct is partially manually implemented to provide Go-idiomatic infrastructure.

### The Exchange Struct
The `Exchange` struct manages state, including thread safety and HTTP communication. Exchange-specific metadata and capability flags are stored in the `Describe()` method [go/v4/exchange_generated.go:6-150]().

### Interfaces and Typed Wrappers
CCXT Go uses a "Wrapper" pattern to provide a more idiomatic Go API:
- **Core Structs**: (e.g., `BybitCore`) contain the transpiled logic and return channels for async operations [go/v4/bybit.go:6-14]().
- **Wrapper Structs**: (e.g., `Bybit`) wrap the core and provide synchronous-looking methods that return concrete types and errors [go/v4/bybit_wrapper.go:3-17]().
- **Typed Interface**: `IExchange` defines the standard unified API methods across all exchanges [go/v4/exchange_typed_interface.go:8-100]().

**Data Flow: Unified Method Call (e.g., FetchStatus):**

```mermaid
graph LR
    USER["User Code"] --> WRAP["Bybit.FetchStatus()"]
    WRAP --> CORE["BybitCore.FetchStatus()"]
    CORE --> CHAN["<-chan any"]
    CHAN --> ERR_CHECK["IsError(res)"]
    ERR_CHECK --> RETURN["(Status, error)"]
```

Sources: [go/v4/bybit_wrapper.go:37-43](), [go/v4/exchange_typed_interface.go:60](), [go/v4/exchange_generated.go:6-20]()

---

## Transpilation Process

The Go version is generated from TypeScript source code. Because Go does not have a native `async/await` syntax identical to JavaScript, the transpiler uses channels to handle asynchronous data flow.

### Generated Capability Metadata
The `exchange_generated.go` file contains the default `Describe()` implementation for the base exchange, detailing every supported unified method and its default availability [go/v4/exchange_generated.go:19-150](). Individual exchanges like `BybitCore` then override this using `DeepExtend` to declare their specific features [go/v4/bybit.go:16-141]().

### Dynamic Instantiation
To support creating exchanges from strings (e.g., for CLI tools), `exchange_dynamic.go` provides the `DynamicallyCreateInstance` function. This function contains a large `switch` statement mapping exchange IDs to their respective `New*Core` constructors [go/v4/exchange_dynamic.go:6-243]().

**System Architecture: Metadata and Versioning:**

```mermaid
graph TD
    subgraph "Metadata Entities"
        VERSION["Version string\n(go/v4/exchange_metadata.go)"]
        EXCH_LIST["Exchanges []string\n(go/v4/exchange_metadata.go)"]
        PRO_LIST["Exchanges []string\n(go/v4/pro/exchange_metadata.go)"]
    end

    subgraph "Dynamic Registry"
        DYN_FUNC["DynamicallyCreateInstance\n(go/v4/exchange_dynamic.go)"]
    end

    EXCH_LIST --> DYN_FUNC
    VERSION --> DYN_FUNC
```

Sources: [go/v4/exchange_metadata.go:3-10](), [go/v4/pro/exchange_metadata.go:3-5](), [go/v4/exchange_dynamic.go:7-147]()

---

## Testing Infrastructure

The Go implementation includes a comprehensive test suite that mirrors the TypeScript testing logic.

### Test Runner Logic
The `testMainClass` in `go/tests/base/tests.go` handles the execution flow. It can run:
- **Static Tests**: Request/Response validation using local JSON fixtures [go/tests/base/tests.go:105-139]().
- **Live Tests**: Real network requests against exchange APIs [go/tests/base/tests.go:148-177]().

### Base Function Tests
The `BaseTestsInit` function [go/tests/base/tests.init.go:6-10]() registers and runs unit tests for the library's internal utility functions, such as:
- **Cryptography**: `TestCryptography`, `TestBinaryToBase64` [go/tests/base/tests.init.go:22-25]().
- **Data Handling**: `TestDeepExtend`, `TestSafeMethods`, `TestJson` [go/tests/base/tests.init.go:21-39]().
- **Exchange Logic**: `TestSetMarketsFromExchange`, `TestFetchHistory` [go/tests/base/tests.init.go:68-80]().

**Code Entity Mapping: Test System:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        TEST_REGISTRY["Method Registry"]
        TEST_BOOTSTRAP["Test Bootstrapper"]
        RUNNER_LOGIC["Runner Logic"]
    end

    subgraph "Code Entity Space"
        F_MAP["FunctionsMap\n(go/tests/base/test.functions.go)"]
        B_INIT["BaseTestsInit\n(go/tests/base/tests.init.go)"]
        T_MAIN["testMainClass\n(go/tests/base/tests.go)"]
    end

    TEST_REGISTRY --- F_MAP
    TEST_BOOTSTRAP --- B_INIT
    RUNNER_LOGIC --- T_MAIN
```

Sources: [go/tests/base/tests.go:42-59](), [go/tests/base/tests.init.go:11-87](), [go/tests/base/test.functions.go:6-131]()

---

# Page: Java Implementation Details

# Java Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/lib/src/main/java/io/github/ccxt/Exchange.java](java/lib/src/main/java/io/github/ccxt/Exchange.java)
- [java/lib/src/main/java/io/github/ccxt/api/BybitApi.java](java/lib/src/main/java/io/github/ccxt/api/BybitApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/BybiteuApi.java](java/lib/src/main/java/io/github/ccxt/api/BybiteuApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/MyokxApi.java](java/lib/src/main/java/io/github/ccxt/api/MyokxApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/OkxApi.java](java/lib/src/main/java/io/github/ccxt/api/OkxApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/OkxusApi.java](java/lib/src/main/java/io/github/ccxt/api/OkxusApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/WeexApi.java](java/lib/src/main/java/io/github/ccxt/api/WeexApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/WhitebitApi.java](java/lib/src/main/java/io/github/ccxt/api/WhitebitApi.java)
- [java/lib/src/main/java/io/github/ccxt/api/XtApi.java](java/lib/src/main/java/io/github/ccxt/api/XtApi.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/ApexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/ApexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BitfinexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BitfinexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BitgetCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BitgetCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BitoproCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BitoproCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BitrueCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BitrueCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/BybitCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/BybitCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/CoinexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/CoinexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/CoinoneCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/CoinoneCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/GateCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/GateCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/IndodaxCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/IndodaxCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/LbankCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/LbankCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/ModetradeCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/ModetradeCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/NdaxCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/NdaxCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/OkxCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/OkxCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/PhemexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/PhemexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/PoloniexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/PoloniexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/WeexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/WeexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/WhitebitCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/WhitebitCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/WooCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/WooCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/WoofiproCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/WoofiproCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/XtCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/XtCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/ZebpayCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/ZebpayCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/BitgetCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/BitgetCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/BitmexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/BitmexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/BlockchaincomCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/BlockchaincomCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/CryptocomCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/CryptocomCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/GateeuCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/GateeuCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/NadoCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/NadoCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/WeexCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/WeexCore.java)
- [java/lib/src/main/java/io/github/ccxt/exchanges/pro/WoofiproCore.java](java/lib/src/main/java/io/github/ccxt/exchanges/pro/WoofiproCore.java)
- [java/tests/src/main/java/tests/exchange/TestOrderBook.java](java/tests/src/main/java/tests/exchange/TestOrderBook.java)
- [java/tests/src/main/java/tests/exchange/TestTicker.java](java/tests/src/main/java/tests/exchange/TestTicker.java)
- [ts/src/test/base/test.afterConstructor.ts](ts/src/test/base/test.afterConstructor.ts)

</details>



The CCXT Java implementation is a transpiled version of the TypeScript source code, designed to provide a high-performance, asynchronous API for cryptocurrency trading. It leverages Java's strong typing where possible while maintaining the flexible data structures required for cross-exchange normalization.

## Module Structure and Hierarchy

The Java library is organized into a specific package hierarchy under `io.github.ccxt`. The structure separates the base infrastructure, the generated API definitions, and the exchange-specific logic.

### Core Class Hierarchy

The implementation uses a multi-tier inheritance pattern to separate hand-written base logic from generated code:

1.  **BaseExchange**: The root class containing shared infrastructure like rate limiting, HTTP client management, and common helper methods [java/lib/src/main/java/io/github/ccxt/Exchange.java:12-17]().
2.  **Exchange**: Extends `BaseExchange` and contains the unified trading methods (e.g., `fetchTicker`, `createOrder`) transpiled from TypeScript [java/lib/src/main/java/io/github/ccxt/Exchange.java:27-28]().
3.  **{ExchangeName}Api**: A generated class containing the low-level endpoint definitions for a specific exchange (e.g., `BinanceApi`).
4.  **{ExchangeName}Core**: A generated class that implements the exchange's logic (normalization, signing, and `describe()`) [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:10-11]().
5.  **{ExchangeName}**: The final user-facing class (e.g., `Binance`) which extends the `Core` class.

### Code Entity Association

The following diagram shows how system concepts map to specific Java classes and files.

**Architecture Mapping**
```mermaid
graph TD
    subgraph "Base Infrastructure"
        BaseEx["BaseExchange.java"]
        Ex["Exchange.java"]
    end

    subgraph "Generated API Layer"
        Api["io.github.ccxt.api.BinanceApi"]
    end

    subgraph "Generated Exchange Logic"
        Core["io.github.ccxt.exchanges.BinanceCore"]
    end

    subgraph "User Interface"
        Final["io.github.ccxt.exchanges.Binance"]
    end

    Ex -- "Extends" --> BaseEx
    Api -- "Extends" --> Ex
    Core -- "Extends" --> Api
    Final -- "Extends" --> Core
```
**Sources:** [java/lib/src/main/java/io/github/ccxt/Exchange.java:11-28](), [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:10-11](), [java/lib/src/main/java/io/github/ccxt/exchanges/XtCore.java:10-11]()

## Typed Subclass Pattern

CCXT Java employs a specific pattern where exchange logic is split between a "Core" class and a "Final" class.

### The Core Class
The `Core` class (e.g., `BinanceCore`, `XtCore`) is entirely generated. It contains the `describe()` method, which defines the exchange's capabilities, URLs, and API endpoint metadata [java/lib/src/main/java/io/github/ccxt/exchanges/XtCore.java:20-30](). It also includes the logic for signing requests and parsing exchange-specific responses into unified CCXT formats.

### The API Class
The API class (e.g., `BinanceApi`, `OkxApi`) acts as a bridge, defining the methods that correspond to raw REST endpoints. These classes extend the unified `Exchange` class, ensuring that every exchange has access to the standard CCXT interface [java/lib/src/main/java/io/github/ccxt/exchanges/OkxCore.java:5-10]().

**Entity Relationship Diagram**
```mermaid
classDiagram
    class BaseExchange {
        +rateLimit
        +apiKey
        +secret
    }
    class Exchange {
        +fetchTicker(symbol)
        +createOrder(symbol, type, side, amount)
    }
    class BinanceApi {
        +publicGetDepth(params)
        +privatePostOrder(params)
    }
    class BinanceCore {
        +describe()
        +sign()
    }
    class Binance {
        <<Final Class>>
    }

    Exchange --|> BaseExchange
    BinanceApi --|> Exchange
    BinanceCore --|> BinanceApi
    Binance --|> BinanceCore
```
**Sources:** [java/lib/src/main/java/io/github/ccxt/Exchange.java:27-28](), [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:10-11](), [java/lib/src/main/java/io/github/ccxt/exchanges/BybitCore.java:5-10]()

## Async API with CompletableFuture

The Java implementation is inherently asynchronous, utilizing `java.util.concurrent.CompletableFuture` for all network-bound operations.

### Async Naming Conventions
To support transpilation from TypeScript's `async/await`, the Java `Exchange` class provides untyped async aliases. These methods allow the transpiled code to call methods like `fetchOrdersAsync()` and receive a `CompletableFuture<Object>` that can be chained or joined [java/lib/src/main/java/io/github/ccxt/Exchange.java:91-96]().

### Common Async Methods
The following methods are whitelisted for async execution:
*   `fetchOrdersAsync` [java/lib/src/main/java/io/github/ccxt/Exchange.java:96]()
*   `fetchMyTradesAsync` [java/lib/src/main/java/io/github/ccxt/Exchange.java:97]()
*   `fetchTickersAsync` [java/lib/src/main/java/io/github/ccxt/Exchange.java:101]()
*   `fetchPositionsAsync` [java/lib/src/main/java/io/github/ccxt/Exchange.java:102]()

### Example Data Flow
When a user calls `fetchTicker`, the following internal flow occurs:
1.  The transpiled method in `Exchange.java` creates a `CompletableFuture`.
2.  It invokes `supplyAsync` to perform the request [java/lib/src/main/java/io/github/ccxt/Exchange.java:116-117]().
3.  The exchange-specific `sign()` method in the `Core` class prepares the request.
4.  The result is parsed and normalized before the future is completed.

## Packaging and Build System

The Java version is built using **Gradle** (though it is compatible with Maven via standard repository structures). 

### Distribution
The library is packaged under the group ID `io.github.ccxt`. It depends on standard Java libraries for HTTP networking and JSON parsing.

### Key Dependencies
*   **io.github.ccxt.base**: Contains `Precise` for high-precision arithmetic [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:6]() and `Helpers` for common utility functions [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:8]().
*   **io.github.ccxt.errors**: Contains the unified exception hierarchy (e.g., `ExchangeError`, `AuthenticationError`) [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:7]().

### Transpilation Marker
Files often contain a warning: `// PLEASE DO NOT EDIT THIS FILE, IT IS GENERATED AND WILL BE OVERWRITTEN`. This indicates that changes should be made in the TypeScript source or the `javaTranspiler.ts` logic rather than the Java files directly [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:1-2]().

**Sources:** [java/lib/src/main/java/io/github/ccxt/Exchange.java:1-9](), [java/lib/src/main/java/io/github/ccxt/exchanges/BinanceCore.java:1-9](), [java/lib/src/main/java/io/github/ccxt/exchanges/BybitCore.java:1-9]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



The CCXT build system transpiles TypeScript source code in [ts/src/]() to multiple target languages (JavaScript, Python, PHP, C#, Go, and Java). The system is orchestrated primarily through npm scripts defined in [package.json:33-116]() and executed in CI/CD workflows.

## Overview of the Build System

CCXT maintains TypeScript as the single source of truth in [ts/src/](), from which all other language implementations are generated through automated transpilation. The build system consists of multiple stages: pre-transpilation, TypeScript compilation, language-specific transpilation, and post-transpilation validation.

**High-Level Build Flow Diagram**

```mermaid
flowchart TD
    TS["ts/src/<br>TypeScript Source"]
    
    subgraph NPM["npm Scripts (package.json)"]
        BUILD["npm run build"]
        PRETRANS["npm run pre-transpile"]
        TSC["npm run tsBuild<br>(TypeScript Compiler)"]
        TRANSPILE["npm run transpile*<br>(language transpilers)"]
        POST["npm run post-transpile"]
    end
    
    subgraph OUTPUT["Generated Files"]
        JS["js/<br>JavaScript"]
        PY["python/<br>Python"]
        PHP["php/<br>PHP"]
        CS["cs/<br>C#"]
        GO["go/v4/<br>Go"]
        JAVA["java/<br>Java"]
    end
    
    TS --> BUILD
    BUILD --> PRETRANS
    PRETRANS --> TSC
    TSC --> JS
    BUILD --> TRANSPILE
    TRANSPILE --> PY
    TRANSPILE --> PHP
    TRANSPILE --> CS
    TRANSPILE --> GO
    TRANSPILE --> JAVA
    TRANSPILE --> POST
```

Sources: [package.json:88-99](), [build/transpile.ts:1-10]()

## Build System Architecture

The build system orchestrates transpilation through npm scripts. The core logic resides in `ast-transpiler`, a custom library developed by the CCXT team to convert TypeScript AST into other languages [package-lock.json:34]().

**NPM Script Dependencies Diagram**

```mermaid
flowchart LR
    subgraph INIT["Initialization"]
        INSTALL["npm install"]
        EXPORT["npm run export-exchanges"]
    end
    
    subgraph PRETRANS["Pre-Transpilation"]
        VSS["npm run vss"]
        EMITAPI["npm run emitAPI"]
    end
    
    subgraph BUILD["Transpilation"]
        TSC["npm run tsBuild"]
        TRANSPILE_JS["tsc → js/"]
        TRANSPILE_PY["tsx build/transpile.ts --python"]
        TRANSPILE_PHP["tsx build/transpile.ts --php"]
        TRANSPILE_CS["tsx build/csharpTranspiler.ts"]
        TRANSPILE_GO["tsx build/goTranspiler.ts"]
        TRANSPILE_JAVA["tsx build/javaTranspiler.ts"]
    end
    
    subgraph VALIDATE["Validation"]
        CHECK_PHP["npm run check-php-syntax"]
        CHECK_PY["npm run check-python-syntax"]
    end
    
    INSTALL --> EXPORT
    EXPORT --> VSS
    VSS --> EMITAPI
    EMITAPI --> TSC
    TSC --> TRANSPILE_JS
    EMITAPI --> TRANSPILE_PY
    EMITAPI --> TRANSPILE_PHP
    EMITAPI --> TRANSPILE_CS
    EMITAPI --> TRANSPILE_GO
    EMITAPI --> TRANSPILE_JAVA
    TRANSPILE_PHP --> CHECK_PHP
    TRANSPILE_PY --> CHECK_PY
```

Sources: [package.json:90-97](), [build/transpile.ts:73-84]()

### CI/CD Workflow Integration

Each language build is verified via GitHub Actions. The build system supports incremental transpilation by detecting "dirty" files—exchanges whose TypeScript source is newer than the generated output [build/transpile.ts:75-84]().

| Language | Transpiler Script | Main Build Script |
|----------|-------------------|-------------------|
| Python   | [build/transpile.ts]() | `npm run transpile-py` |
| PHP      | [build/transpile.ts]() | `npm run transpile-php` |
| C#       | [build/csharpTranspiler.ts]() | `npm run csharp` |
| Go       | [build/goTranspiler.ts]() | `npm run go` |
| Java     | [build/javaTranspiler.ts]() | `npm run java` |

Sources: [package.json:66-68](), [build/csharpTranspiler.ts:1-20](), [build/goTranspiler.ts:1-20](), [build/javaTranspiler.ts:1-20]()

## Transpilation Process

The transpilation process executes in a specific order to ensure dependencies are resolved correctly. The system uses a worker pool via `piscina` to parallelize transpilation tasks across multiple CPU cores [build/worker-program-batch.js:1-24]().

For details, see [Transpilation Pipeline](#9.2).

**Transpilation Pipeline Sequence Diagram**

```mermaid
flowchart TD
    SRC["ts/src/*.ts"]
    
    subgraph STAGE1["Stage 1: Export & API Generation"]
        EXPORT["npm run export-exchanges<br>→ ts/ccxt.ts"]
        EMIT["npm run emitAPI<br>→ Implicit API methods"]
    end
    
    subgraph STAGE2["Stage 2: TypeScript Compilation"]
        TSC["tsc<br>→ js/*.js"]
    end
    
    subgraph STAGE3["Stage 3: Worker Pool Transpilation"]
        PISCINA["Piscina Worker Pool"]
        PY_TRANS["build/transpile.ts --python"]
        PHP_TRANS["build/transpile.ts --php"]
        CS_TRANS["build/csharpTranspiler.ts"]
        GO_TRANS["build/goTranspiler.ts"]
        JAVA_TRANS["build/javaTranspiler.ts"]
    end
    
    subgraph STAGE4["Stage 4: Language Build"]
        DOTNET["dotnet build cs/"]
        GRADLE["./gradlew build"]
        GOBUILD["go build ./v4"]
    end
    
    SRC --> EXPORT
    EXPORT --> EMIT
    EMIT --> TSC
    TSC --> PISCINA
    PISCINA --> PY_TRANS
    PISCINA --> PHP_TRANS
    PISCINA --> CS_TRANS
    PISCINA --> GO_TRANS
    PISCINA --> JAVA_TRANS
    CS_TRANS --> DOTNET
    JAVA_TRANS --> GRADLE
    GO_TRANS --> GOBUILD
```

Sources: [build/worker-program-batch.js:9-14](), [package.json:48-52](), [build/java-worker.js:23-55]()

### Transpilation Stages

**Stage 1: Pre-Transpilation**
Before any transpilation occurs, exchange metadata must be exported.
- `npm run export-exchanges`: Scans `ts/src/` and generates `ts/ccxt.ts` [package.json:109]().
- `npm run emitAPI`: Generates implicit API method definitions for each exchange based on the `describe()` metadata [package.json:81-87]().

**Stage 2: TypeScript Compilation**
The TypeScript compiler (`tsc`) compiles TypeScript source to JavaScript. This generates the `js/` directory contents which are used as a reference for some transpilers [package.json:79]().

**Stage 3: Language-Specific Transpilation**
Target languages use specialized transpiler drivers that utilize `ast-transpiler`.
- **C#**: Rewrites core methods to typed `Task<T>` returns [build/csharpTranspiler.ts:61-164]().
- **Go**: Handles async-to-goroutine trampoline patterns [build/goTranspiler.ts:40-60]().
- **Java**: Generates both sync and `CompletableFuture` async wrappers [build/javaTranspiler.ts:45-79]().

## Build Scripts Reference

The build system provides npm scripts in [package.json]() for different build scenarios.

For details, see [Build Scripts Reference](#9.3).

### Key Build Commands

| Command | Purpose |
|---------|---------|
| `npm run build` | Standard build (pre-transpile, transpile, post-transpile, docs) [package.json:88]() |
| `npm run force-build` | Full multi-language build including Go, C#, and Java [package.json:70]() |
| `npm run tsBuild` | Compile TypeScript and add headers [package.json:79]() |
| `npm run bundle` | Generate browser bundles using Rollup [package.json:97]() |

## Development Environment Setup

To run the build system locally, developers need multiple runtimes. The `package.json` specifies Node.js >= 18.0.0 [package.json:20-22](). Additional requirements include:
- **Python 3** for Python builds.
- **PHP 8.1+** for PHP builds.
- **.NET SDK** for C# builds [package.json:48]().
- **Go 1.19+** for Go builds [package.json:52]().
- **Java 21+** and **Gradle** for Java builds [package.json:50-51]().

For details, see [Development Environment Setup](#9.1).

## Transpiler Code Style Rules

The transpilers rely on strict coding patterns in TypeScript to correctly map logic to target languages. Because the transpiler works at the AST level, certain JavaScript/TypeScript idioms may not transpile correctly to languages like C# or Go.

For details, see [Transpiler Code Style Rules](#9.4).

Sources: [build/csharp-worker.js:7-12](), [build/goTranspiler.ts:124-128]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



## Purpose and Scope

This document provides instructions for setting up a local development environment for contributing to CCXT. It covers the installation of required dependencies, configuration of the development workspace, and verification that the environment is correctly configured for building and testing CCXT across all supported languages (JavaScript, TypeScript, Python, PHP, C#, Go, and Java).

For information about the build process after environment setup, see [Build System](9.1). For running tests in the configured environment, see [Testing Framework](10.1).

## Overview

CCXT requires a multi-language development environment because the TypeScript source code is transpiled to JavaScript, Python, PHP, C#, Go, and Java. Contributors can choose between two setup approaches:

| Approach | Pros | Cons | Recommended For |
|----------|------|------|-----------------|
| **Docker** | All dependencies pre-installed, isolated environment, consistent across platforms | Requires Docker installation | Most contributors, first-time setup |
| **Native** | Faster build times, direct file system access, more control | Manual dependency installation, platform-specific issues | Experienced developers |

Both approaches are fully supported by the CCXT project infrastructure.

**Sources:** [package.json:37](), [wiki/Install.md:195-212]()

## Development Environment Architecture

The CCXT environment bridges multiple runtimes to support its transpilation pipeline. The source of truth resides in TypeScript files within the `ts/` directory.

### System Entity Mapping

```mermaid
graph TB
    subgraph "Language Runtimes & Code Entities"
        TS_SRC["ts/src/ (TypeScript Source)"]
        JS_GEN["js/ (Generated JS)"]
        PY_GEN["python/ccxt/ (Generated Python)"]
        PHP_GEN["php/ (Generated PHP)"]
        CS_GEN["cs/ccxt/ (Generated C#)"]
        GO_GEN["go/v4/ (Generated Go)"]
        JAVA_GEN["java/ (Generated Java)"]
    end
    
    subgraph "Transpiler Drivers (build/*.ts)"
        T_TS["transpile.ts"]
        T_CS["csharpTranspiler.ts"]
        T_GO["goTranspiler.ts"]
        T_JAVA["javaTranspiler.ts"]
    end

    TS_SRC -- "tsx build/transpile.ts" --> JS_GEN
    TS_SRC -- "tsx build/transpile.ts" --> PY_GEN
    TS_SRC -- "tsx build/transpile.ts" --> PHP_GEN
    TS_SRC -- "tsx build/csharpTranspiler.ts" --> CS_GEN
    TS_SRC -- "tsx build/goTranspiler.ts" --> GO_GEN
    TS_SRC -- "tsx build/javaTranspiler.ts" --> JAVA_GEN
```
**Sources:** [package.json:38-58](), [build/transpile.ts:34-45](), [build/goTranspiler.ts:1-20]()

## Docker-Based Setup (Recommended)

The Docker-based setup provides an isolated, pre-configured environment with all dependencies installed.

### Prerequisites
- Docker installed on your system.
- Git for cloning the repository.

### Setup Steps
1. **Clone the CCXT repository:**
   ```bash
   git clone https://github.com/ccxt/ccxt.git
   cd ccxt
   ```
2. **Run the Docker container:**
   ```bash
   npm run docker
   ```
   This command executes `docker-compose run --rm ccxt` as defined in [package.json:37]().

## Native Setup (Without Docker)

Native setup requires manual installation of runtimes for all supported languages.

### System Requirements

| Runtime | Minimum Version | File Reference |
|---------|----------------|----------------|
| **Node.js** | 18.0.0+ | [package.json:21]() |
| **TypeScript** | 7.0.2 / 6.0.3 | [package-lock.json:55-56]() |
| **.NET SDK** | 7.0+ (implied by netstandard2.1) | [cs/ccxt/ccxt.csproj:3]() |
| **Java** | 21+ | [wiki/Install.md:164]() |
| **PHP** | 8.1+ | [wiki/Install.md:135]() |

### Core Dependency Mapping

```mermaid
graph LR
    subgraph "Node.js Environment"
        NPM["npm install"]
        TSX["tsx (Build Runner)"]
        PISCINA["piscina (Worker Pool)"]
    end

    subgraph "Worker Processes"
        JS_W["js-worker.js"]
        CS_W["csharp-worker.js"]
        GO_W["go-worker.js"]
        JAVA_W["java-worker.js"]
    end

    NPM --> TSX
    TSX --> PISCINA
    PISCINA --> JS_W
    PISCINA --> CS_W
    PISCINA --> GO_W
    PISCINA --> JAVA_W
```
**Sources:** [package-lock.json:49-54](), [build/csharp-worker.js:54-90](), [build/java-worker.js:23-55](), [build/go-worker.js:27-63]()

### Build Scripts Reference
Key scripts used to initialize the environment and verify the setup:
- `npm run export-exchanges`: Generates the list of supported exchanges from `exchanges.json` [package.json:109]().
- `npm run emitAPI`: Generates implicit API methods for all languages [package.json:81]().
- `npm run tsBuild`: Compiles the TypeScript source into the `js/` directory [package.json:79]().
- `npm run build`: Performs the full transpilation suite and documentation generation [package.json:88]().

## Verification Steps

After setup, verify your environment by running the build pipeline:

1. **Install Node Dependencies:**
   ```bash
   npm install
   ```
   This installs `ast-transpiler` and other build-time utilities [package-lock.json:34]().
2. **Export Exchange List:**
   ```bash
   npm run export-exchanges
   ```
   This command executes `tsx build/export-exchanges.ts` [package.json:109]().
3. **Run a Full Build:**
   ```bash
   npm run build
   ```
   This will run `pre-transpile`, `transpile`, and `post-transpile` [package.json:88-99]().
4. **Verify C# Build:**
   ```bash
   npm run buildCS
   ```
   This ensures the .NET environment is functional via `dotnet build cs/ccxt.sln` [package.json:48]().
5. **Verify Java Build:**
   ```bash
   npm run buildJava
   ```
   This checks the Java/Gradle setup via `./gradlew build` [package.json:50]().

## Workspace Directory Structure

```
ccxt/
├── ts/src/                  # Source of truth (TypeScript)
├── js/                      # Transpiled JavaScript & Entry points
├── python/ccxt/             # Transpiled Python
├── php/                     # Transpiled PHP
├── go/v4/                   # Transpiled Go
├── java/                    # Transpiled Java
├── cs/ccxt/                 # Transpiled C# & .csproj
└── build/                   # Transpiler drivers and worker scripts
```
**Sources:** [package.json:11-12](), [cs/ccxt/ccxt.csproj:7](), [build/javaTranspiler.ts:152-156]()

**Sources:**
- [package.json:1-115]()
- [package-lock.json:1-60]()
- [cs/ccxt/ccxt.csproj:1-10]()
- [build/transpile.ts:1-115]()
- [build/csharp-worker.js:1-90]()
- [build/java-worker.js:1-55]()
- [build/go-worker.js:1-63]()
- [wiki/Install.md:1-212]()

---

# Page: Transpilation Pipeline

# Transpilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/base/Exchange.cs](cs/ccxt/base/Exchange.cs)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [cs/ccxt/ws/Exchange.WsBridge.cs](cs/ccxt/ws/Exchange.WsBridge.cs)
- [go/v4/exchange.go](go/v4/exchange.go)
- [go/v4/exchange_interface.go](go/v4/exchange_interface.go)
- [java/lib/src/main/java/io/github/ccxt/BaseExchange.java](java/lib/src/main/java/io/github/ccxt/BaseExchange.java)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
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
- [ts/src/base/Exchange.ts](ts/src/base/Exchange.ts)
- [ts/src/pro/test/base/tests.init.ts](ts/src/pro/test/base/tests.init.ts)
- [wiki/Install.md](wiki/Install.md)

</details>



## Purpose and Scope

This document describes CCXT's transpilation pipeline that converts TypeScript source code into JavaScript, Python, PHP, C#, Go, and Java implementations. The pipeline consists of pre-transpilation preparation, language-specific transpilation, and post-transpilation validation phases.

The system is designed around a single source of truth: the TypeScript implementations of exchange classes. While base classes are manually implemented in each language to handle low-level networking and cryptography, the business logic for over 100 exchanges is automatically generated to ensure cross-language consistency.

---

## Pipeline Architecture

The transpilation pipeline operates in three distinct phases: pre-transpilation preparation, language-specific transpilation, and post-transpilation validation.

### Pipeline Data Flow

```mermaid
graph TB
    subgraph "Input"
        TS["TypeScript Source<br/>ts/src/*.ts<br/>ts/src/pro/*.ts"]
    end
    
    subgraph "Pre-Transpilation Phase"
        EXPORT["export-exchanges<br/>Generate exchange metadata"]
        EMIT["emitAPI<br/>Generate API definitions"]
        VALIDATE["validate-types<br/>TypeScript type checking"]
    end
    
    subgraph "Transpilation Phase"
        TSC["tsc<br/>TypeScript Compiler"]
        PY_TRANS["Python Transpiler<br/>Regex-based"]
        PHP_TRANS["PHP Transpiler<br/>Regex-based"]
        CS_TRANS["csharpTranspiler.ts<br/>AST-based"]
        GO_TRANS["goTranspiler.ts<br/>AST + Regex"]
        JAVA_TRANS["javaTranspiler.ts<br/>AST-based"]
    end
    
    subgraph "Post-Transpilation Validation"
        ESLINT["ESLint<br/>JavaScript validation"]
        PY_CHECK["check-python-syntax"]
        PHP_CHECK["check-php-syntax"]
        CS_BUILD["dotnet build<br/>C# compilation"]
        GO_BUILD["go build<br/>Go compilation"]
        JAVA_BUILD["gradlew build<br/>Java compilation"]
    end
    
    subgraph "Output Artifacts"
        JS_OUT["js/src/*.js"]
        PY_OUT["python/ccxt/*.py"]
        PHP_OUT["php/*.php"]
        CS_OUT["cs/ccxt/exchanges/*.cs"]
        GO_OUT["go/v4/*.go"]
        JAVA_OUT["java/src/main/java/io/github/ccxt/*.java"]
    end
    
    TS --> EXPORT
    EXPORT --> EMIT
    EMIT --> VALIDATE
    
    VALIDATE --> TSC
    VALIDATE --> PY_TRANS
    VALIDATE --> PHP_TRANS
    VALIDATE --> CS_TRANS
    VALIDATE --> GO_TRANS
    VALIDATE --> JAVA_TRANS
    
    TSC --> JS_OUT
    PY_TRANS --> PY_OUT
    PHP_TRANS --> PHP_OUT
    CS_TRANS --> CS_OUT
    GO_TRANS --> GO_OUT
    JAVA_TRANS --> JAVA_OUT
    
    JS_OUT --> ESLINT
    PY_OUT --> PY_CHECK
    PHP_OUT --> PHP_CHECK
    CS_OUT --> CS_BUILD
    GO_OUT --> GO_BUILD
    JAVA_OUT --> JAVA_BUILD
```

**Sources:** [package.json:38-70](), [build/goTranspiler.ts:1-38](), [build/csharpTranspiler.ts:1-20](), [build/javaTranspiler.ts:1-20]()

---

## Language-Specific Transpilation Details

### Go Transpilation Implementation

The Go transpilation process utilizes a combination of `ast-transpiler` and custom logic in `build/goTranspiler.ts`. A key feature is the trampoline pattern for async methods.

*   **Trampoline Pattern**: TypeScript async methods are transpiled into a pair of Go functions: a public trampoline returning a channel (`<-chan any`) and a private body function executing in a goroutine [build/goTranspiler.ts:40-56]().
*   **Early Exit Guard**: To prevent leaked goroutines in retry loops, a `chSent` flag is threaded through cores that send from inside try/catch closures [build/goTranspiler.ts:72-88]().

### Java Transpilation Implementation

The Java pipeline generates a typed subclass pattern to maintain API usability while ensuring type safety.

*   **Core vs Wrapper**: The transpiler generates `*Core.java` files containing the logic, while `generateJavaWrappers.ts` creates the final exchange classes that users interact with [package.json:43-44]().
*   **Async API**: Java implementations utilize `CompletableFuture` for their asynchronous API, mirroring the Promise-based structure of the TypeScript source.

### C# Transpilation Implementation

C# transpilation targets `.netstandard2.0` and `2.1`.

*   **WS Bridge**: WebSocket support in C# is handled via a bridge class [cs/ccxt/ws/Exchange.WsBridge.cs:1-10]().
*   **Base Tests**: C# base tests are transpiled from TypeScript to ensure the underlying platform logic (cryptography, precise math) behaves identically across languages [package.json:42-42]().

---

## Exchange Classes vs Base Classes

A critical architectural distinction is that **only exchange implementation classes are transpiled**. Base classes, which contain the core logic for rate limiting, HTTP requests, and data normalization, are manually maintained in each target language.

### Base Class Association

```mermaid
graph LR
    subgraph "Natural Language / Design Space"
        UNI_API["Unified API Concept"]
        BASE_LOGIC["Base Exchange Logic"]
        EXCH_IMPL["Exchange Specific Logic"]
    end

    subgraph "Code Entity Space (Manual)"
        JS_BASE["Exchange.ts"]
        PY_BASE["exchange.py"]
        PHP_BASE["Exchange.php"]
        GO_BASE["exchange.go"]
        CS_BASE["Exchange.cs"]
        JAVA_BASE["BaseExchange.java"]
        
        JS_BASE ---|"implements"| BASE_LOGIC
        PY_BASE ---|"implements"| BASE_LOGIC
        PHP_BASE ---|"implements"| BASE_LOGIC
        GO_BASE ---|"implements"| BASE_LOGIC
        CS_BASE ---|"implements"| BASE_LOGIC
        JAVA_BASE ---|"implements"| BASE_LOGIC
    end

    subgraph "Code Entity Space (Generated)"
        BINANCE_PY["binance.py"]
        KRAKEN_GO["krakenfutures.go"]
        
        BINANCE_PY ---|"implements"| EXCH_IMPL
        KRAKEN_GO ---|"implements"| EXCH_IMPL
    end

    UNI_API -.-> JS_BASE
    UNI_API -.-> GO_BASE
    
    JS_BASE ===>|"Transpilation Source"| BINANCE_PY
    JS_BASE ===>|"Transpilation Source"| KRAKEN_GO
    
    PY_BASE ---|"Inherited by"| BINANCE_PY
    GO_BASE ---|"Inherited by"| KRAKEN_GO
```

**Sources:** [ts/src/base/Exchange.ts:182-182](), [python/ccxt/base/exchange.py:112-112](), [php/Exchange.php:64-64](), [go/v4/exchange.go:32-32](), [cs/ccxt/base/Exchange.cs:33-33](), [java/lib/src/main/java/io/github/ccxt/BaseExchange.java:42-42]()

---

## The Transpilation Logic (`transpile.ts`)

The primary transpiler engine for Python and PHP uses a series of complex regular expressions to convert TypeScript idioms into target language equivalents.

### Regex Transformation Pipeline

The `Transpiler` class in `build/transpile.ts` defines several regex sets:

1.  **Common Regexes**: Shared across all languages (e.g., converting `camelCase` to `snake_case` for Python/PHP).
    *   Example: `[ /\.safeValue2/g, '.safe_value_2']` [build/transpile.ts:119-119]()
2.  **Language Specific Regexes**:
    *   **Python**: Handles `isinstance` checks, `None` mapping, and `async/await` syntax [build/transpile.ts:165-175]().
    *   **PHP**: Handles `array()` syntax, `->` member access, and `namespace` declarations [build/transpile.ts:71-71]().

**Sources:** [build/transpile.ts:68-163](), [ts/src/base/Exchange.ts:57-162]()

---

## Post-Transpilation Validation and Testing

Once files are generated, they must pass language-specific validation and a suite of base tests that are themselves transpiled from TypeScript.

### Testing Pipeline

The `tests.init.ts` file in the TypeScript source defines the structure of the multi-language test suite.

```mermaid
graph TD
    subgraph "Test Execution Flow"
        TS_INIT["tests.init.ts"]
        TRANS_TEST["Transpile Tests"]
        
        subgraph "Language Runtimes"
            PY_TEST["python test.py"]
            PHP_TEST["php test.php"]
            GO_TEST["go test ./v4/..."]
            CS_TEST["dotnet test"]
            JAVA_TEST["gradlew test"]
        end
    end

    TS_INIT --> TRANS_TEST
    TRANS_TEST --> PY_TEST
    TRANS_TEST --> PHP_TEST
    TRANS_TEST --> GO_TEST
    TRANS_TEST --> CS_TEST
    TRANS_TEST --> JAVA_TEST
```

**Sources:** [ts/src/pro/test/base/tests.init.ts:1-17](), [package.json:35-36](), [python/ccxt/test/exchange/sync/test_fetch_tickers.py:9-10]()

### Validation Commands

| Language | Validation Tool | Command |
|----------|-----------------|---------|
| **JavaScript** | ESLint | `npm run eslint` |
| **Python** | Syntax Check | `npm run check-python-syntax` [package.json:99-99]() |
| **PHP** | Syntax Check | `npm run check-php-syntax` [package.json:99-99]() |
| **Go** | Go Compiler | `npm run buildGO` [package.json:52-52]() |
| **C#** | Dotnet | `npm run buildCS` [package.json:48-48]() |
| **Java** | Gradle | `npm run buildJava` [package.json:50-50]() |

**Sources:** [package.json:33-116]()

---

# Page: Build Scripts Reference

# Build Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



This page provides a comprehensive reference for all build scripts available in the CCXT project. These scripts are defined in [package.json:33-224]() and orchestrate the entire build, transpilation, testing, and deployment pipeline.

CCXT utilizes a sophisticated multi-language build system that transforms TypeScript source code into Python, PHP, C#, Go, and Java.

---

## Overview of Build Scripts

CCXT provides over 100 npm scripts organized into distinct functional categories. All scripts are executed via `npm run <script-name>` and are designed to work in both local development and CI environments.

### Build Script Categories

```mermaid
graph TB
    subgraph "Build Orchestration"
        build["build"]
        forceBuild["force-build"]
        preTrans["pre-transpile"]
        postTrans["post-transpile"]
    end
    
    subgraph "TypeScript Compilation"
        tsBuild["tsBuild"]
        tsBuildFile["tsBuildFile"]
        tsBuildEx["tsBuildExamples"]
        addHeaders["addJsHeaders"]
    end
    
    subgraph "API Generation"
        emitAPI["emitAPI"]
        emitAPITs["emitAPITs"]
        emitAPIPy["emitAPIPy"]
        emitAPIPhp["emitAPIPhp"]
        emitAPICs["emitAPICs"]
        emitAPIGo["emitAPIGo"]
        emitAPIJava["emitAPIJava"]
    end
    
    subgraph "Transpilation"
        transpile["transpile"]
        transpileRest["transpileRest"]
        transpileWs["transpileWs"]
        transpileCS["transpileCS"]
        transpileGO["transpileGO"]
        transpileJava["transpileJava"]
    end
    
    subgraph "Testing"
        liveTests["live-tests"]
        reqTests["request-tests"]
        respTests["response-tests"]
        idTests["id-tests"]
        baseTests["transpileCSBaseTests"]
    end
    
    subgraph "Utilities"
        exportExch["export-exchanges"]
        vss["vss"]
        validateTypes["validate-types"]
        bundle["bundle"]
        updateBadges["update-badges"]
    end
    
    build --> preTrans
    preTrans --> transpile
    transpile --> postTrans
    postTrans --> updateBadges
    
    preTrans --> exportExch
    preTrans --> tsBuild
    preTrans --> emitAPI
    preTrans --> validateTypes
    
    tsBuild --> addHeaders
    
    emitAPI --> emitAPITs
    emitAPI --> emitAPIPy
    emitAPI --> emitAPIPhp
    emitAPI --> emitAPICs
    emitAPI --> emitAPIGo
    emitAPI --> emitAPIJava
    
    transpile --> transpileRest
    transpile --> transpileWs
    
    forceBuild --> transpileCS
    forceBuild --> transpileGO
    forceBuild --> transpileJava
```

**Sources:** [package.json:33-224]()

---

## Core Build Scripts

The main entry points for building the entire project are as follows:

| Script | Command | Description |
|--------|---------|-------------|
| `build` | [package.json:88]() | Standard build: pre-transpile, transpile, post-transpile, and docs. |
| `force-build` | [package.json:70]() | Full rebuild: executes Go, Java, C# transpilation and builds their respective binaries. |
| `force-build-slow` | [package.json:89]() | Full rebuild using standard (non-parallel) `force-transpile`. |

### Build Flow Implementation

The build scripts utilize a series of sequential steps to ensure data integrity across languages.

```mermaid
graph LR
    start["npm run build"] --> preTrans["pre-transpile"]
    preTrans --> transpile["transpile"]
    transpile --> postTrans["post-transpile"]
    postTrans --> updateBadges["update-badges"]
    updateBadges --> buildDocs["build-docs"]
    
    preTrans --> A["export-exchanges"]
    preTrans --> B["vss"]
    preTrans --> C["tsBuild"]
    preTrans --> D["emitAPI"]
    preTrans --> E["validate-types"]
    preTrans --> F["tsBuildExamples"]
    preTrans --> G["check-js-syntax"]
    preTrans --> H["bundle"]
```

**Sources:** [package.json:70-97]()

---

## Pre-Transpile Scripts

These scripts prepare metadata and the TypeScript source before the heavy transpilation starts:

| Script | File/Command | Purpose |
|--------|--------------|---------|
| `export-exchanges` | [package.json:109]() | Generates exchange list metadata via `tsx build/export-exchanges.ts`. |
| `vss` | [package.json:129]() | Version Synchronization Script: updates version numbers across all language manifests. |
| `tsBuild` | [package.json:79]() | Compiles TS source via `tsc` and applies standard headers. |
| `emitAPI` | [package.json:81]() | Generates implicit API methods for all languages using `build/generateImplicitAPI.ts`. |

**Sources:** [package.json:79-129]()

---

## Language-Specific Transpilation and Compilation

CCXT uses `ast-transpiler` to convert TypeScript ASTs into target language code. The build system implements parallel worker pools using `piscina` for efficiency.

### C# Build System
C# transpilation involves stripping overloads and generating typed wrappers to accommodate C#'s strict typing.

| Script | Command | Purpose |
|--------|---------|---------|
| `transpileCS` | [package.json:40]() | Transpiles REST and WS exchanges to C#. |
| `buildCS` | [package.json:48]() | Compiles the C# solution using `dotnet build cs/ccxt.sln`. |
| `buildCSFast` | [package.json:49]() | Optimized build for `netstandard2.1` only. |

**Sources:** [package.json:40-49](), [build/csharpTranspiler.ts:1-20]()

### Go Build System
The Go transpiler handles unique concurrency patterns (channels/goroutines) and generates the `v4` module.

| Script | Command | Purpose |
|--------|---------|---------|
| `transpileGO` | [package.json:56]() | Full Go transpilation (REST + WS). |
| `buildGO` | [package.json:52]() | Compiles Go packages for REST, Pro, and Prediction. |
| `transpileGOBaseTests` | [package.json:58]() | Transpiles the base test suite to Go. |

**Sources:** [package.json:52-58](), [build/goTranspiler.ts:1-18]()

### Java Build System
Java transpilation generates a CompletableFuture-based API and uses Gradle for compilation.

| Script | Command | Purpose |
|--------|---------|---------|
| `transpileJava` | [package.json:43]() | Transpiles exchanges and generates Java wrappers. |
| `buildJava` | [package.json:50]() | Compiles Java code via `./gradlew build`. |
| `publishJava` | [package.json:51]() | Publishes the Java library to Maven Central. |

**Sources:** [package.json:43-51](), [build/javaTranspiler.ts:1-21]()

---

## Worker Pool Architecture

To speed up transpilation, CCXT offloads tasks to worker threads. Each language has a dedicated worker script that interfaces with `ast-transpiler`.

```mermaid
classDiagram
    class Piscina {
        <<Library>>
    }
    class CSharpWorker {
        +setupCsharpPrinter()
        +transpileCSharpByPath()
    }
    class GoWorker {
        +transformLeadingComment()
        +transpileGoByPath()
    }
    class JavaWorker {
        +transpileJavaByPath()
    }
    class ProgramBatch {
        +getProgramBatch()
        +createProgramBatch()
    }

    Piscina --> CSharpWorker : executes
    Piscina --> GoWorker : executes
    Piscina --> JavaWorker : executes
    CSharpWorker --> ProgramBatch : sticky ts.Program
    GoWorker --> ProgramBatch : sticky ts.Program
    JavaWorker --> ProgramBatch : sticky ts.Program
```

**Key Implementation Details:**
* **Sticky Programs:** The `getProgramBatch` function in [build/worker-program-batch.js:46-74]() ensures that a `ts.Program` is built once per worker thread per stage, significantly reducing the overhead of type-checking hundreds of files.
* **LRU Caching:** `worker-program-batch.js` maintains a small LRU cache of batches [build/worker-program-batch.js:25-31]() to handle concurrent build stages without redundant rebuilds.

**Sources:** [build/csharp-worker.js:54-90](), [build/go-worker.js:27-63](), [build/java-worker.js:23-55](), [build/worker-program-batch.js:1-75]()

---

## Post-Transpile Verification

After the code is generated, CCXT runs syntax checks to ensure that the transpiler hasn't produced invalid code for the target runtimes.

| Script | Command | Target |
|--------|---------|--------|
| `post-transpile` | [package.json:99]() | Runs Python and PHP syntax checks. |
| `check-python-syntax` | [package.json:117]() | Validates Python files using `python3 -m py_compile`. |
| `check-php-syntax` | [package.json:121]() | Validates PHP files using `php -l`. |
| `check-js-syntax` | [package.json:114]() | Validates JavaScript syntax. |

**Sources:** [package.json:99-121]()

---

## Documentation and Website Scripts

CCXT generates its documentation from the source code and wiki files.

| Script | Command | Purpose |
|--------|---------|---------|
| `build-docs` | [package.json:71]() | Runs `jsdoc2md.js`, `examples2md.js`, and generates implicit API docs. |
| `fumadocs-content` | [package.json:72]() | Converts Wiki Markdown to Fumadocs format via `tsx build/wiki-to-fumadocs.ts`. |
| `fumadocs-build` | [package.json:74]() | Builds the Next.js based documentation website. |

**Sources:** [package.json:71-76]()

---

# Page: Transpiler Code Style Rules

# Transpiler Code Style Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document outlines the critical code style and formatting rules that must be adhered to when contributing to the CCXT TypeScript source code. These rules are essential because the CCXT build system utilizes a complex transpilation pipeline to convert TypeScript source into Python, PHP, C#, Go, and Java. Deviations from these rules lead to transpilation failures or malformed syntax in target languages.

For a detailed understanding of the overall build process, refer to [9.2 Transpilation Pipeline]().

## Transpiler-Specific Formatting Requirements

The transpilers (e.g., `goTranspiler.ts`, `csharpTranspiler.ts`, `javaTranspiler.ts`) use Abstract Syntax Tree (AST) parsing combined with regex-based post-processing. Consistent formatting is the only way to ensure the regex passes correctly across all language targets.

### Indentation and Whitespace
*   **Indentation**: Always use exactly 4 spaces. Tabs are strictly prohibited.
*   **Empty Lines**: Avoid empty lines within method bodies.
*   **Method Separation**: Place exactly one empty line between method definitions.

Sources: [build/transpile.ts:155-158](), [build/goTranspiler.ts:32-38](), [build/javaTranspiler.ts:39-45]()

### Statement Termination
*   **Semicolons**: Every statement must end with a semicolon `;`. This is crucial for C-style languages like C#, Go, and Java.
*   **Array Length Hint**: When referencing array length, the line must end with `.length;`. This helps the transpiler distinguish between string length and array count in PHP.

Sources: [build/transpile.ts:615-659](), [build/csharpTranspiler.ts:149-152](), [build/javaTranspiler.ts:120-130]()

## Language-Agnostic Logic Rules

To maintain portability, certain TypeScript features are restricted or must be used via the `Exchange` base class abstractions.

### Object Key Access
*   **Associative Keys**: Always use single-quoted string key notation (`object['key']`). Dot notation (`object.key`) is often reserved for class properties and will fail when transpiling to Python dictionaries or PHP associative arrays.

Sources: [js/src/base/Exchange.js:33-35](), [build/transpile.ts:440-450]()

### Use of `safe*` Methods
Directly accessing keys in an object is dangerous because JavaScript returns `undefined`, while Python/PHP throw errors. You must use the unified `safeValue` methods defined in `functions.js` and imported into the `BaseExchange`.

| Method | Purpose |
| :--- | :--- |
| `safeValue(obj, key, default)` | Returns the value or a default if the key is missing. |
| `safeString(obj, key, default)` | Casts the result to a string. |
| `safeInteger(obj, key, default)` | Casts the result to an integer. |
| `safeFloat(obj, key, default)` | Casts the result to a float. |

Sources: [js/src/base/Exchange.js:33-35](), [js/src/base/Exchange.js:98-100]()

### Arithmetic and `Precise` Class
Floating-point math varies across runtimes. CCXT mandates the use of the `Precise` class for all arithmetic operations to ensure string-based decimal precision across all languages.

Sources: [js/src/base/Exchange.js:22-22](), [ts/src/base/Precise.ts:1-10]()

## Transpiler Data Flow

The following diagram illustrates how the language-specific transpilers process the TypeScript source into the target entities.

### Diagram: TypeScript to Multi-Language Mapping
```mermaid
graph TD
    subgraph "TypeScript Source (Natural Language Space)"
        TS_SRC["ts/src/base/Exchange.ts"]
        EX_SRC["ts/src/binance.ts"]
    end

    subgraph "Transpilation Engine (Logic Space)"
        TR["build/transpile.ts"]
        GO_TR["build/goTranspiler.ts"]
        CS_TR["build/csharpTranspiler.ts"]
        JA_TR["build/javaTranspiler.ts"]
    end

    subgraph "Target Entities (Code Entity Space)"
        GO_OUT["go/v4/binance.go"]
        CS_OUT["cs/ccxt/exchanges/Binance.cs"]
        JA_OUT["java/src/main/java/io/github/ccxt/binance.java"]
        PY_OUT["python/ccxt/binance.py"]
    end

    TS_SRC --> TR
    EX_SRC --> TR
    TR --> GO_TR
    TR --> CS_TR
    TR --> JA_TR

    GO_TR --> GO_OUT
    CS_TR --> CS_OUT
    JA_TR --> JA_OUT
    TR -- "Regex/AST" --> PY_OUT
```
Sources: [package.json:38-63](), [build/transpile.ts:36-41](), [build/goTranspiler.ts:54-63](), [build/csharpTranspiler.ts:50-56]()

## Cryptography and Control Characters

### Escaped Control Characters
*   **Double Quotes**: Always enclose strings containing `\n` or `\t` in double quotes (`"`). PHP and other languages do not parse control characters in single-quoted strings.
*   **ESLint**: Use `// eslint-disable-line quotes` when using double quotes for this purpose.

### Cryptography Methods
Do not use external libraries. Use the methods inherited from `BaseExchange` which wrap normalized internal functions:
*   `this.hash()`
*   `this.hmac()`
*   `this.binaryConcat()`

Sources: [js/src/base/Exchange.js:33-35](), [js/src/base/Exchange.js:120-125]()

## Structural Mapping

The transpiler maps TypeScript class structures to specific files and patterns in the target languages. For example, in Java, the system uses a typed subclass pattern where the generated code extends a core base class.

### Diagram: Class Property Mapping
```mermaid
classDiagram
    class BaseExchange_TS {
        +apiKey: Str
        +secret: Str
        +options: Dict
        +describe()
        +fetchMarkets()
    }
    class Exchange_Go {
        +ApiKey: string
        +Secret: string
        +Options: map[string]interface{}
        +Describe()
        +FetchMarkets()
    }
    class Binance_Java {
        +Binance()
        +fetchMarkets()
    }
    class BinanceCore_Java {
        +describe()
    }

    BaseExchange_TS --|> Exchange_Go : goTranspiler.ts
    BaseExchange_TS --|> BinanceCore_Java : javaTranspiler.ts
    BinanceCore_Java <|-- Binance_Java : generateJavaWrappers.ts
```
Sources: [js/src/base/Exchange.js:58-82](), [package.json:43-44](), [build/javaTranspiler.ts:50-60]()

## Common Regex Rules
The `transpile.ts` script applies a set of common regexes to transform JS-specific idioms into universal ones for Python and PHP targets.

| Regex Pattern | Replacement | Reason |
| :--- | :--- | :--- |
| `\.safeValue` | `.safe_value` | Snake case conversion for Python/PHP |
| `\.length;` | Language specific count | Array size detection (e.g. `count()` in PHP) |
| `this\.([a-zA-Z0-9]+)\s\(` | `this->$1(` | PHP method call conversion |

Sources: [build/transpile.ts:112-160](), [build/goTranspiler.ts:84-127](), [build/csharpTranspiler.ts:100-140]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [php/pro/Exchange.php](php/pro/Exchange.php)
- [php/pro/test/Exchange/test_watch_bids_asks.php](php/pro/test/Exchange/test_watch_bids_asks.php)
- [php/pro/test/Exchange/test_watch_ohlcv.php](php/pro/test/Exchange/test_watch_ohlcv.php)
- [php/pro/test/Exchange/test_watch_ohlcv_for_symbols.php](php/pro/test/Exchange/test_watch_ohlcv_for_symbols.php)
- [php/pro/test/Exchange/test_watch_order_book.php](php/pro/test/Exchange/test_watch_order_book.php)
- [php/pro/test/Exchange/test_watch_order_book_for_symbols.php](php/pro/test/Exchange/test_watch_order_book_for_symbols.php)
- [php/pro/test/Exchange/test_watch_position.php](php/pro/test/Exchange/test_watch_position.php)
- [php/pro/test/Exchange/test_watch_ticker.php](php/pro/test/Exchange/test_watch_ticker.php)
- [php/pro/test/Exchange/test_watch_tickers.php](php/pro/test/Exchange/test_watch_tickers.php)
- [php/pro/test/Exchange/test_watch_trades.php](php/pro/test/Exchange/test_watch_trades.php)
- [php/pro/test/Exchange/test_watch_trades_for_symbols.php](php/pro/test/Exchange/test_watch_trades_for_symbols.php)
- [php/test/tests_async.php](php/test/tests_async.php)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [php/test/tests_sync.php](php/test/tests_sync.php)
- [python/ccxt/test/tests_async.py](python/ccxt/test/tests_async.py)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [python/ccxt/test/tests_sync.py](python/ccxt/test/tests_sync.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



## Purpose and Scope

This document describes the testing framework used in CCXT to validate exchange implementations across all supported languages. The testing framework implements a multi-layered validation pyramid that progresses from fast offline tests to expensive live API integration tests. For information about the build system that generates testable code, see [Transpilation Pipeline](#9.2). For information about setting up a development environment to run these tests, see [Development Environment Setup](#9.1).

---

## Test Architecture Overview

The CCXT testing framework uses a **multi-layered validation approach** organized into four test categories. Tests progress from fast static validation to expensive live API integration.

### Four-Layer Test Hierarchy

The testing framework consists of four layers, each serving a distinct purpose in the validation process.

```mermaid
graph TB
    subgraph Layer1["Layer 1: Static Tests (No Network)"]
        IDTests["id-tests<br/>Exchange initialization"]
        RequestTests["request-tests<br/>URL/body formatting"]
        ResponseTests["response-tests<br/>Parsing validation"]
    end
    
    subgraph Layer2["Layer 2: Base Tests (Offline)"]
        BaseREST["test-base-rest<br/>Core unified methods"]
        BaseWS["test-base-ws<br/>WebSocket streaming"]
    end
    
    subgraph Layer3["Layer 3: Build Validation"]
        Lint["eslint/ruff<br/>Code quality"]
        Syntax["check-php-syntax<br/>PHP validation"]
    end
    
    subgraph Layer4["Layer 4: Live Tests (API Calls)"]
        LiveJS["JavaScript: node js/src/test/tests.init.js"]
        LivePython["Python: python3 python/ccxt/test/tests_init.py"]
        LivePHP["PHP: php -f php/test/tests_init.php"]
        LiveCS["C#: dotnet run --project cs/tests/tests.csproj"]
    end
    
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
```

The test orchestrator `run-tests.js` coordinates execution across all languages with configurable concurrency and timeout management. For details, see [Test Architecture](#10.1).

**Sources:** [run-tests.js:1-160](), [ts/src/test/tests.ts:118-138]()

---

## Test Orchestration System

### run-tests.js: Multi-Language Test Coordinator

The `run-tests.js` script is the primary test orchestrator that executes tests across all supported languages in parallel with centralized result aggregation.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Orchestrator as "run-tests.js"
    participant SkipConfig as "skip-tests.json"
    participant TaskPool as "TaskPool"
    participant Tests as "Language Tests (testMainClass)"
    
    CLI->>Orchestrator: node run-tests [flags] [exchanges]
    Orchestrator->>SkipConfig: Load skip rules
    
    loop For each exchange
        Orchestrator->>TaskPool: Queue testExchange()
        TaskPool->>Tests: Run sequentially per exchange
        Note over Tests: testMainClass.init()
        Tests-->>TaskPool: Return results
        TaskPool-->>Orchestrator: Aggregate results
    end
    
    Orchestrator-->>CLI: Exit 0 (success) or 1 (failure)
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `testMainClass` | [ts/src/test/tests.ts:58]() | The core test class transpiled to all languages |
| `testExchange()` | [run-tests.js:234-367]() | Executes tests for single exchange across all selected languages |
| `TaskPool()` | [run-tests.js:371-402]() | Manages parallel execution with configurable concurrency |
| `skip-tests.json` | [skip-tests.json:1-100]() | Centralized database of known issues and test skip rules |

For details on executing these scripts, see [Running Tests Locally](#10.2).

**Sources:** [run-tests.js:56-117](), [ts/src/test/tests.ts:58-103](), [skip-tests.json:1-100]()

---

## Test Types

### Static Tests (Mock-based)

Static tests validate API request construction and response parsing using mock data. These tests verify that the library generates correct URLs and parses exchange-specific responses into unified CCXT structures without making network calls.

- **Request Tests:** Intercept requests to verify URL, method, and body formatting via `--requestTests`.
- **Response Tests:** Use saved JSON samples to verify parsing logic via `--responseTests`.
- **Static WS Tests:** Validate WebSocket message handling without a live connection via `--wsTests`.

For details, see [Static Test System](#10.3).

**Sources:** [ts/src/test/tests.ts:86-99](), [ts/src/test/tests.ts:118-134]()

### Live Integration Tests

Live integration tests execute actual API calls against real exchange endpoints. They are used to verify that the exchange's API behavior matches CCXT's implementation and that credentials/authentication logic is correct.

**Credential Loading Logic:**
The test system loads credentials from `keys.json`, `keys.local.json`, or environment variables via `loadCredentialsFromEnv` and `expandSettings`.

```mermaid
graph LR
    subgraph "Credential Space"
        ENV["ENV_VARS"]
        KeysLocal["keys.local.json"]
        KeysGlobal["keys.json"]
    end
    
    subgraph "Code Entity Space"
        Init["testMainClass.init()"]
        Load["loadCredentialsFromEnv()"]
        Expand["expandSettings()"]
        Ex["Exchange Instance"]
    end
    
    ENV --> Load
    KeysLocal --> Expand
    KeysGlobal --> Expand
    Load --> Ex
    Expand --> Ex
    Init --> Load
```

For details, see [Live Integration Tests](#10.4).

**Sources:** [ts/src/test/tests.ts:193-211](), [python/ccxt/test/tests_async.py:128-142](), [php/test/tests_sync.php:156-175]()

---

## Test Optimization and Skip Rules

CCXT uses a sophisticated skip system to manage exchange-specific quirks, maintenance windows, or unimplemented features. This is controlled primarily via `skip-tests.json`.

- **Method Skips:** Specific unified methods (e.g., `fetchOrderBook`) can be skipped for an exchange if the endpoint is missing [skip-tests.json:5-8]().
- **Temporary Skips:** The `until` field allows setting an expiration date for a skip rule [skip-tests.json:12]().
- **Property Skips:** Granular property validation (e.g., `timestamp` or `spread`) can be disabled for specific methods [skip-tests.json:24-27]().

For details, see [Test Optimization and Skip Rules](#10.5).

**Sources:** [skip-tests.json:1-36](), [ts/src/test/tests.ts:213-250]()

---

## Pre-commit Hooks and Local Validation

Before code is pushed to the repository, local validation ensures that basic syntax and linting rules are met. This prevents common errors from reaching the CI pipeline.

- **Linting:** Automated checks for code style and potential errors.
- **Pre-push Hook:** Local validation that blocks pushes if tests or linting fail.

For details, see [Pre-commit Hooks and Local Validation](#10.6).

**Sources:** [run-tests.js:17-18]()

---

## Summary of Multi-Language Entry Points

The testing logic is written in TypeScript and transpiled to all supported languages, ensuring consistent validation across the ecosystem.

| Language | Entry Point | Core Test Class |
|----------|-------------|-----------------|
| TypeScript | [ts/src/test/tests.ts]() | `testMainClass` |
| Python (Async) | [python/ccxt/test/tests_async.py]() | `testMainClass` |
| Python (Sync) | [python/ccxt/test/tests_sync.py]() | `testMainClass` |
| PHP (Async) | [php/test/tests_async.php]() | `testMainClass` |
| PHP (Sync) | [php/test/tests_sync.php]() | `testMainClass` |

**Sources:** [ts/src/test/tests.ts:58](), [python/ccxt/test/tests_async.py:8](), [php/test/tests_async.php:18](), [python/ccxt/test/tests_sync.py:5]()

---

# Page: Test Architecture

# Test Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [cs/ccxt/base/Exchange.Encode.cs](cs/ccxt/base/Exchange.Encode.cs)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [go/v4/exchange_encode.go](go/v4/exchange_encode.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/encode.ts](ts/src/base/functions/encode.ts)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/base/test.binaryConcat.ts](ts/src/test/base/test.binaryConcat.ts)
- [ts/src/test/base/test.isJsonEncodedObject.ts](ts/src/test/base/test.isJsonEncodedObject.ts)
- [ts/src/test/base/test.rawencode.ts](ts/src/test/base/test.rawencode.ts)
- [ts/src/test/base/test.urlencode.ts](ts/src/test/base/test.urlencode.ts)
- [ts/src/test/base/test.urlencodeNested.ts](ts/src/test/base/test.urlencodeNested.ts)
- [ts/src/test/base/test.urlencodeWithArrayRepeat.ts](ts/src/test/base/test.urlencodeWithArrayRepeat.ts)
- [ts/src/test/base/tests.init.ts](ts/src/test/base/tests.init.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



## Purpose and Scope

This document describes the structure and organization of CCXT's comprehensive multi-language testing framework. It explains the different test types, how they are organized in the codebase, and how the multi-language test runners execute them across JavaScript, TypeScript, Python, PHP, C#, Go, and Java implementations.

The testing architecture is designed to validate the unified API behavior across multiple programming languages simultaneously, ensuring that the transpilation process preserves logic and data normalization.

## Test Types

CCXT employs five distinct test categories, each serving a specific purpose in validating the library's correctness:

| Test Type | Purpose | Requires API Keys | Implementation Entry Point |
|-----------|---------|-------------------|----------------------------|
| **Base Tests** | Validate base class functionality, cryptography, and helper methods | No | `ts/src/test/base/tests.init.ts` [ts/src/test/base/tests.init.ts:66-130]() |
| **ID Tests** | Verify exchange ID uniqueness and broker ID configuration | No | `ts/src/test/tests.ts` with `--idTests` [ts/src/test/tests.ts:135-138]() |
| **Request Tests** | Validate request construction without making actual API calls | No | `ts/src/test/tests.ts` with `--request` [ts/src/test/tests.ts:131-134]() |
| **Response Tests** | Validate response parsing using stored API response snapshots | No | `ts/src/test/tests.ts` with `--response` [ts/src/test/tests.ts:123-126]() |
| **Live Tests** | Execute real API calls against exchange endpoints | Yes (private methods) | `run-tests.js` / `ts/src/test/tests.ts` [ts/src/test/tests.ts:157]() |

### Base Tests

Base tests execute against the base `Exchange` class and language-specific base implementations. They verify core utility functions like cryptography, decimal precision, and data structure manipulation.

- **JS/TS Implementation**: `baseTestsInit` [ts/src/test/base/tests.init.ts:66-130]().
- **Included Tests**: Cryptography [ts/src/test/base/tests.init.ts:73](), binary conversions [ts/src/test/base/tests.init.ts:74-77](), and decimal precision [ts/src/test/base/tests.init.ts:80]().

**Sources:** [ts/src/test/base/tests.init.ts:1-132]()

### ID Tests

ID tests verify that each exchange has a unique identifier and correct broker ID configuration. These ensure that no naming conflicts exist and that attribution IDs are correctly applied.

**Sources:** [ts/src/test/tests.ts:135-138](), [ts/src/test/tests.ts:59]()

### Static Tests (Request & Response)

The static test system allows for validating exchange implementations without requiring live network access.
- **Request Tests**: Capture the parameters, URL, and headers of a generated request and compare them against a baseline [ts/src/test/tests.ts:88]().
- **Response Tests**: Feed a mock JSON response into the exchange's parsing methods and verify the normalized output [ts/src/test/tests.ts:86]().
- **WebSocket Static Tests**: Similar to REST, but for streaming data [ts/src/test/tests.ts:97]().

**Sources:** [ts/src/test/tests.ts:85-103](), [ts/src/test/tests.ts:118-134]()

### Live Tests

Live tests make actual API calls to exchange endpoints. They are orchestrated by `run-tests.js`, which manages parallel execution across languages.

**Sources:** [run-tests.js:1-60](), [ts/src/test/tests.ts:139-160]()

## Test Architecture Organization

The testing framework bridges the gap between the TypeScript source code and the generated target languages.

### Code Entity Space Diagram

```mermaid
graph TB
    subgraph "Orchestration"
        RUNNER["run-tests.js"]
        MAIN_CLASS["testMainClass (ts/src/test/tests.ts)"]
    end

    subgraph "Base Validation"
        BASE_INIT["baseTestsInit (ts/src/test/base/tests.init.ts)"]
        TEST_TICKER["testTicker (ts/src/test/Exchange/base/test.ticker.ts)"]
    end

    subgraph "Exchange Logic"
        EXCHANGE["Exchange (ts/src/btcbox.ts)"]
        SKIP_JSON["skip-tests.json"]
    end

    RUNNER -->|"spawns process"| MAIN_CLASS
    MAIN_CLASS -->|"loads"| SKIP_JSON
    MAIN_CLASS -->|"calls"| EXCHANGE
    MAIN_CLASS -->|"initializes"| BASE_INIT
    
    MAIN_CLASS -->|"imports"| TEST_TICKER
    TEST_TICKER -->|"asserts"| EXCHANGE
```

**Sources:** [run-tests.js:150-162](), [ts/src/test/tests.ts:58-84](), [ts/src/test/base/tests.init.ts:66-130](), [ts/src/test/Exchange/base/test.ticker.ts:6-45]()

### Natural Language to Code Mapping

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        LT["Live Integration Testing"]
        ST["Static Mock Testing"]
        BT["Base Utility Testing"]
        SK["Skip/Disable Tests"]
        WS["WebSocket Testing"]
    end

    subgraph "Code Entities"
        LT_CODE["run-tests.js"]
        ST_CODE["runStaticRequestTests() / runStaticResponseTests()"]
        BT_CODE["baseTestsInit()"]
        SK_CODE["skip-tests.json"]
        WS_CODE["--ws / watchTrades()"]
    end

    LT --- LT_CODE
    ST --- ST_CODE
    BT --- BT_CODE
    SK --- SK_CODE
    WS --- WS_CODE
```

**Sources:** [run-tests.js:6-12](), [ts/src/test/tests.ts:105-134](), [ts/src/test/base/tests.init.ts:66-130](), [skip-tests.json:1-10](), [ts/src/pro/dydx.ts:49-66]()

## Implementation Details

### The Test Main Class

The `testMainClass` in `ts/src/test/tests.ts` is the primary entry point for exchange-specific testing. It handles:
1. **CLI Argument Parsing**: Detects flags like `--ws`, `--private`, `--sandbox`, and `--responseTests` [ts/src/test/tests.ts:85-103]().
2. **Exchange Initialization**: Initializes the exchange instance with specific arguments like `enableRateLimit` and `timeout` [ts/src/test/tests.ts:141-147]().
3. **Method Discovery**: Dynamically imports test files for exchange methods based on the `exchange.has` properties [ts/src/test/tests.ts:181-191]().
4. **Specific Test Selection**: Allows running only specific methods (e.g., `fetchBalance`) via CLI [ts/src/test/tests.ts:162-179]().

**Sources:** [ts/src/test/tests.ts:58-200]()

### Shared Assertion Methods

To maintain consistency across languages, CCXT uses shared assertion helpers (e.g., `testSharedMethods`).

| Function | Purpose |
|----------|---------|
| `assertStructure` | Validates that a parsed object contains all required unified keys and correct types [ts/src/test/Exchange/base/test.ticker.ts:43]() |
| `assertTimestampAndDatetime` | Ensures timestamps and datetimes are correctly formatted and synced [ts/src/test/Exchange/base/test.ticker.ts:44]() |
| `assertGreater` | Validates that a value is greater than a threshold (e.g., price > 0) [ts/src/test/Exchange/base/test.ticker.ts:73]() |

**Sources:** [ts/src/test/Exchange/base/test.ticker.ts:6-86]()

### Skip Logic and Maintenance

The `skip-tests.json` file is a critical configuration file that allows developers to disable failing tests due to exchange downtime or API bugs.

- **skip**: Completely disables testing for an exchange [skip-tests.json:2, 11]().
- **skipMethods**: Disables specific methods or sub-tests within a method (e.g., `spread` validation in `orderBook`) [skip-tests.json:5-8, 24-27]().
- **until**: Provides an expiration date for a skip [skip-tests.json:12]().

**Sources:** [skip-tests.json:1-100]()

## Multi-Language Execution Flow

When a test is initiated via `run-tests.js`, the following flow occurs:

1. **Language Detection**: The script identifies which language runtimes are requested (`--js`, `--ts`, `--python`, `--php`, `--csharp`, `--go`, `--java`) [run-tests.js:24-34]().
2. **Concurrency Management**: Spawns worker processes with a configurable `maxConcurrency` (defaulting to 20 for light languages, 3 for Java) [run-tests.js:78-83]().
3. **Process Execution**: Executes the language-specific test wrapper with appropriate flags [run-tests.js:150-162]().
4. **Timeout Handling**: Monitors processes for hangs, with specific logic to identify unfinished methods during a timeout [run-tests.js:122-146]().

**Sources:** [run-tests.js:1-162]()

### Language-Specific Helpers

Each language has a `tests.helpers` file that abstracts environment-specific operations like file I/O, dynamic method calling, and encoding.

- **JavaScript/TypeScript**: [ts/src/test/tests.helpers.ts:1-55]()
- **PHP**: Handles errors via `set_exception_handler` and manages CLI arguments [php/test/tests_helpers.php:46-77]().
- **C#**: Implements binary and string encoding utilities in `BaseExchange` [cs/ccxt/base/Exchange.Encode.cs:13-248]().
- **Go**: Provides low-level encoding helpers like `base58ToBinary` [go/v4/exchange_encode.go:102-157]().

**Sources:** [php/test/tests_helpers.php:1-225](), [cs/ccxt/base/Exchange.Encode.cs:1-248](), [go/v4/exchange_encode.go:1-282]()

---

# Page: Running Tests Locally

# Running Tests Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [cs/tests/Generated/Base/test.sortBy.cs](cs/tests/Generated/Base/test.sortBy.cs)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/test.sortBy.go](go/tests/base/test.sortBy.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [js/src/test/base/test.sortBy.js](js/src/test/base/test.sortBy.js)
- [php/pro/test/Exchange/test_un_watch_positions.php](php/pro/test/Exchange/test_un_watch_positions.php)
- [php/pro/test/Exchange/test_watch_liquidations.php](php/pro/test/Exchange/test_watch_liquidations.php)
- [php/test/base/test_after_constructor.php](php/test/base/test_after_constructor.php)
- [php/test/base/test_fetch_history.php](php/test/base/test_fetch_history.php)
- [php/test/base/test_handle_methods.php](php/test/base/test_handle_methods.php)
- [php/test/base/test_io.php](php/test/base/test_io.php)
- [php/test/base/test_json.php](php/test/base/test_json.php)
- [php/test/base/test_set_markets_from_exchange.php](php/test/base/test_set_markets_from_exchange.php)
- [php/test/base/test_sort.php](php/test/base/test_sort.php)
- [php/test/base/test_sort_by.php](php/test/base/test_sort_by.php)
- [php/test/base/tests_init.php](php/test/base/tests_init.php)
- [php/test/exchange/async/test_create_order.php](php/test/exchange/async/test_create_order.php)
- [php/test/exchange/sync/test_create_order.php](php/test/exchange/sync/test_create_order.php)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/base/test_sort_by.py](python/ccxt/test/base/test_sort_by.py)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/base/test.sortBy.ts](ts/src/test/base/test.sortBy.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



This page documents how to execute CCXT's test suite on a local development machine. It covers test execution commands, credential configuration, and workflows for validating code changes before pushing to the repository.

---

## Overview of Local Testing Workflow

Local testing in CCXT follows a staged approach where different test types are executed in sequence. The fastest tests (base tests) run first to catch syntax and logic errors, followed by static tests that validate request/response handling without network calls, and finally live tests that interact with actual exchange APIs.

### Testing Data Flow

The following diagram illustrates how code changes flow through the testing pipeline across different language implementations.

**Code to Test Execution Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        DEV["Developer writes TS code"]
    end

    subgraph "Code Entity Space"
        TS_SRC["ts/src/*.ts"]
        BUILD["npm run build"]
        
        subgraph "Test Suites"
            BASE["Base Tests (Logic)"]
            STATIC["Static Tests (Mocks)"]
            LIVE["Live Tests (Network)"]
        end

        RUN_TESTS["run-tests.js"]
        TEST_HELPERS["tests.helpers.ts"]
        TEST_MAIN["testMainClass"]
    end
    
    DEV --> TS_SRC
    TS_SRC --> BUILD
    BUILD --> RUN_TESTS
    RUN_TESTS --> TEST_MAIN
    TEST_MAIN --> BASE
    TEST_MAIN --> STATIC
    TEST_MAIN --> LIVE
    
    TEST_MAIN -- "Uses" --> TEST_HELPERS
```
**Sources:** [ts/src/test/tests.ts:105-160](), [run-tests.js:1-60]()

---

## Prerequisites

Before running tests locally, ensure the following:

| Requirement | Command | Purpose |
|-------------|---------|---------|
| Dependencies installed | `npm install` | Install Node.js packages |
| Build completed | `npm run build` | Transpile TypeScript to all languages |
| API credentials (optional) | Configure environment variables | Enable private API testing |

### Build Requirement
Most test commands require that the build process has completed successfully. The build transpiles TypeScript source files to JavaScript, Python, PHP, C#, Go, and Java.

**Sources:** [run-tests.js:103-111]()

---

## Test Categories and Commands

### Base Tests
Base tests validate core library functionality (cryptography, precision, datetime parsing) without making network requests. These are defined in TypeScript and transpiled to each language.

**Test Entry Points by Language:**
- **JavaScript/TypeScript**: `ts/src/test/tests.ts` [ts/src/test/tests.ts:1-50]()
- **PHP**: `php/test/base/tests_init.php` [php/test/base/tests_init.php:76-142]()
- **C#**: `cs/tests/Generated/Base/tests.init.cs` (Referenced by `Program.cs`)

**Test Execution Commands:**
```bash
# Run all base tests (REST + WebSocket)
npm run test-base

# Run only REST base tests
npm run test-base-rest

# Run only WebSocket base tests
npm run test-base-ws
```

**Sources:** [php/test/base/tests_init.php:76-142](), [ts/src/test/tests.ts:1-55]()

---

## Static Tests

Static tests validate request generation and response parsing using mocked data stored in JSON files. They ensure that changes to exchange implementations do not break the expected data structures.

### Request and Response Validation
The `testMainClass` in `ts/src/test/tests.ts` handles the orchestration of static tests via CLI arguments.

**Static Test Components**
```mermaid
graph LR
    subgraph "Code Entities"
        TMC["testMainClass"]
        PARSER["parseCliArgsAndProps()"]
        REQ_RUNNER["runStaticRequestTests()"]
        RES_RUNNER["runStaticResponseTests()"]
    end

    subgraph "CLI Arguments"
        ARG_REQ["--request"]
        ARG_RES["--response"]
    end

    ARG_REQ --> PARSER
    ARG_RES --> PARSER
    PARSER --> TMC
    TMC --> REQ_RUNNER
    TMC --> RES_RUNNER
```

**Execution Commands:**
```bash
# Run request static tests
node run-tests --request

# Run response static tests
node run-tests --response
```
**Sources:** [ts/src/test/tests.ts:85-103](), [ts/src/test/tests.ts:118-134]()

---

## Live Integration Tests

Live tests make actual API calls to cryptocurrency exchanges. These tests require valid API credentials for private endpoints.

### The `run-tests` Command
The `run-tests.js` script is the primary launcher. It captures output and detects failures using specific string patterns and exit codes.

**Command Syntax:**
```bash
# Test specific exchange, all languages
node run-tests binance

# Test specific exchange and symbol
node run-tests kraken BTC/USD

# Test specific language(s)
node run-tests --js
node run-tests --python-async
node run-tests --csharp
node run-tests --java
node run-tests --go
```

### Skipping Tests
Exchanges or specific methods can be skipped using `skip-tests.json`. This file contains metadata about which tests should be bypassed for specific exchanges due to API limitations or temporary failures [skip-tests.json:1-18]().

**Sources:** [run-tests.js:100-101](), [skip-tests.json:1-92]()

---

## Configuring API Credentials

To enable private API testing, CCXT looks for credentials in environment variables.

### Credential Loading Logic
The `loadCredentialsFromEnv` function in `testMainClass` dynamically maps environment variables to exchange properties [ts/src/test/tests.ts:193-198]().

**Mapping Example:**
If an exchange requires `apiKey`, the test runner looks for an environment variable prefixed with the exchange ID (e.g., `BINANCE_APIKEY`).

**Sources:** [ts/src/test/tests.ts:193-198]()

---

## Language-Specific Implementation Details

Each language has a specific helper file that provides the low-level I/O and system functions required by the transpiled tests.

| Language | Helper File | Key Role |
|----------|-------------|----------|
| **JavaScript** | `ts/src/test/tests.helpers.ts` | Implements `ioFileRead`, `initExchange` [ts/src/test/tests.helpers.ts:88-91]() |
| **PHP** | `php/test/tests_helpers.php` | Implements `io_file_read`, `call_method` [php/test/tests_helpers.php:132-135]() |
| **Python** | `python/ccxt/test/tests_helpers.py` | Implements language-specific async/sync logic |

**Sources:** [ts/src/test/tests.helpers.ts:144-157](), [php/test/tests_helpers.php:82-95]()

---

## Test Failure Detection

The `run-tests.js` script identifies failures by scanning the standard output of test processes.

**Failure Signatures:**
- `[TEST_FAILURE]`: Explicitly printed by the test runner when an exception is caught [ts/src/test/tests.ts:109]().
- `RUNTEST_TIMED_OUT`: Indicates a test process exceeded the allowed duration [run-tests.js:122-124]().

**Sources:** [run-tests.js:122-124](), [ts/src/test/tests.ts:105-113]()

---

# Page: Static Test System

# Static Test System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



## Purpose and Scope

The Static Test System validates exchange implementations without making network calls to live exchange APIs. It ensures that exchange classes correctly format API requests (URLs, parameters, authentication signatures) and parse API responses (data normalization, structure validation) by testing against predefined input/output pairs. This system provides fast, deterministic validation of exchange implementations across all supported programming languages, including TypeScript, Python, PHP, C#, Go, and Java [run-tests.js:24-34]().

---

## Static Testing Overview

Static tests operate in three distinct layers, each validating different aspects of exchange implementations. The system uses `run-tests.js` as the primary orchestrator to launch language-specific test runners [run-tests.js:1-6]().

Title: Static Test Data Flow
```mermaid
graph TB
    subgraph "Static Test System - No Network Calls"
        IDTests["ID Tests<br/>Exchange Initialization"]
        RequestTests["Request Tests<br/>API Request Formatting"]
        ResponseTests["Response Tests<br/>API Response Parsing"]
    end
    
    subgraph "Test Inputs"
        RequestJSON["ts/src/test/static/request/*.json"]
        ResponseJSON["ts/src/test/static/response/*.json"]
        MarketJSON["ts/src/test/static/markets/*.json"]
        CurrencyJSON["ts/src/test/static/currencies/*.json"]
    end
    
    subgraph "Test Execution"
        RunTests["run-tests.js<br/>Test Orchestrator"]
        TestMain["testMainClass<br/>ts/src/test/tests.ts"]
        ExchangeImpl["Exchange Implementations<br/>ts/src/*.ts"]
    end
    
    subgraph "Validation Targets"
        URLs["URL Construction"]
        Params["Parameter Encoding"]
        Auth["Authentication Signatures"]
        Parsing["Response Parsing"]
        DataStruct["Data Structure Normalization"]
    end
    
    RequestJSON --> RequestTests
    ResponseJSON --> ResponseTests
    MarketJSON --> RequestTests
    CurrencyJSON --> RequestTests
    
    RunTests --> TestMain
    TestMain --> IDTests
    TestMain --> RequestTests
    TestMain --> ResponseTests
    
    IDTests --> ExchangeImpl
    RequestTests --> ExchangeImpl
    ResponseTests --> ExchangeImpl
    
    RequestTests --> URLs
    RequestTests --> Params
    RequestTests --> Auth
    
    ResponseTests --> Parsing
    ResponseTests --> DataStruct
```

**Sources:** [ts/src/test/tests.ts:58-67](), [ts/src/test/static/request/bybit.json:1-9](), [ts/src/test/static/response/bybit.json:1-5]()

---

## ID Tests

ID tests validate basic exchange initialization and identity properties. These tests ensure that each exchange can be instantiated correctly and exposes the required metadata. The `testMainClass` triggers these via the `--idTests` flag [ts/src/test/tests.ts:87-87]().

### Validation Points

- **Exchange ID**: Verifies the `id` property matches the expected exchange identifier (e.g., `bybit` [ts/src/bybit.ts:21-21](), `okx` [ts/src/okx.ts:20-20]()).
- **Name**: Confirms the exchange `name` property is set correctly (e.g., `Gate` [ts/src/gate.ts:18-18]()).
- **Has Properties**: Verifies the `has` object contains capability flags, such as `spot`, `margin`, `swap`, and `future` [ts/src/bybit.ts:30-35]().
- **Rate Limit**: Checks the `rateLimit` property is defined and within reasonable bounds [ts/src/gate.ts:20-20]().

**Sources:** [ts/src/bybit.ts:18-35](), [ts/src/okx.ts:17-27](), [ts/src/gate.ts:14-23](), [ts/src/test/tests.ts:135-138]()

---

## Request Tests

Request tests validate that exchange implementations correctly format API requests before they would be sent over the network. These tests intercept the request generation process and compare the output against expected values defined in JSON files.

Title: Request Generation Validation
```mermaid
graph LR
    TestDef["ts/src/test/static/request/*.json"]
    TestMain["testMainClass.runStaticRequestTests"]
    Method["Exchange Method<br/>createOrder, fetchBalance, etc."]
    URLGen["URL Generator"]
    ParamEnc["Parameter Encoder"]
    AuthSign["Authentication Signer"]
    Output["Generated Request<br/>URL + Body + Headers"]
    Expected["Expected Output<br/>From JSON"]
    Compare["Comparison"]
    
    TestDef --> TestMain
    TestMain --> Method
    Method --> URLGen
    Method --> ParamEnc
    Method --> AuthSign
    
    URLGen --> Output
    ParamEnc --> Output
    AuthSign --> Output
    
    TestDef --> Expected
    Output --> Compare
    Expected --> Compare
```

### Test Definition Structure

Request test definitions are stored in `ts/src/test/static/request/{exchange}.json` files with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `exchange` | string | Exchange identifier [ts/src/test/static/request/bybit.json:2-2]() |
| `skipKeys` | string[] | Parameter keys to ignore during comparison (e.g., `timestamp`, `orderLinkId`) [ts/src/test/static/request/bybit.json:3-7]() |
| `outputType` | string | Expected output format: `"json"` [ts/src/test/static/request/okx.json:7-7]() |
| `methods` | object | Test cases grouped by method name [ts/src/test/static/request/bybit.json:9-9]() |

### Example: Bybit CreateOrder Request

[ts/src/test/static/request/bybit.json:71-87]():
```json
"createOrder": [
    {
        "description": "takeProfit limit order",
        "method": "createOrder",
        "url": "https://api-testnet.bybit.com/v5/order/create",
        "input": [
            "ETH/USDT:USDT",
            "limit",
            "sell",
            0.1,
            10000,
            { "takeProfitPrice": 10000 }
        ],
        "output": { "symbol": "ETHUSDT", "side": "Sell", "orderType": "Limit", "price": "10000", "category": "linear", "qty": "0.1", "triggerDirection": 1, "triggerPrice": "10000", "reduceOnly": true }
    }
]
```

**Sources:** [ts/src/test/static/request/bybit.json:1-173](), [ts/src/test/static/request/okx.json:1-151](), [ts/src/test/tests.ts:118-134]()

---

## Response Tests

Response tests validate that exchange implementations correctly parse and normalize API responses into standardized CCXT data structures. The `testMainClass.runStaticResponseTests` function executes these [ts/src/test/tests.ts:123-126]().

Title: Response Parsing Logic
```mermaid
graph LR
    TestDef["ts/src/test/static/response/*.json"]
    TestMain["testMainClass.runStaticResponseTests"]
    MockResp["Mock API Response<br/>httpResponse"]
    Parser["Exchange Parser<br/>parseOrder, parseTicker, etc."]
    Normalize["Data Normalizer"]
    Output["Parsed Object<br/>parsedResponse"]
    Expected["Expected Output<br/>From JSON"]
    
    TestDef --> TestMain
    TestMain --> MockResp
    MockResp --> Parser
    Parser --> Normalize
    Normalize --> Output
    TestDef --> Expected
    Output --> Expected
```

### Test Case Format

Each test case contains the raw `httpResponse` and the expected `parsedResponse` [ts/src/test/static/response/bybit.json:14-112]().

### Example: Bybit Funding Rate Parsing

[ts/src/test/static/response/bybit.json:5-75]():
The test provides a raw Bybit V5 response containing a list of funding rates [ts/src/test/static/response/bybit.json:19-35]() and verifies it is parsed into the unified CCXT funding rate structure [ts/src/test/static/response/bybit.json:40-74](), including the conversion of market IDs to unified symbols (e.g., `ZRXUSDT` to `ZRX/USDT:USDT` [ts/src/test/static/response/bybit.json:43-47]()).

**Sources:** [ts/src/test/static/response/bybit.json:1-187](), [ts/src/test/static/response/okx.json:1-150](), [ts/src/test/tests.ts:118-126]()

---

## Static Data Management

The static test system relies on localized data snapshots to simulate the exchange state (markets and currencies) without network access.

### Market and Currency Snapshots

Before executing request or response tests, the system loads static snapshots:
- **Markets**: `ts/src/test/static/markets/{exchange}.json` (e.g., [ts/src/test/static/markets/okx.json]())
- **Currencies**: `ts/src/test/static/currencies/{exchange}.json` (e.g., [ts/src/test/static/currencies/bybit.json]())

### Skip Rules and Exceptions

The `skip-tests.json` file defines methods or specific properties that should be skipped for certain exchanges during testing due to API limitations or known issues [skip-tests.json:1-20]().

| Exchange | Skip Reason | Affected Methods |
|----------|-------------|------------------|
| **mudrex** | Private load markets | `fetchOrderBook`, `watchOrderBook` [skip-tests.json:2-9]() |
| **arkham** | Exchange closed | All methods [skip-tests.json:42-65]() |
| **alpaca** | Private endpoints | All methods [skip-tests.json:38-41]() |

**Sources:** [skip-tests.json:1-193](), [ts/src/test/tests.ts:76-77]()

---

## Test Execution

The system uses `run-tests.js` to manage parallel execution across languages. It captures stdout/stderr and provides humanized reporting [run-tests.js:1-14]().

### Command Line Interface

The orchestrator supports several flags to filter test execution:
- `--request`: Runs static request tests [run-tests.js:48]().
- `--response`: Runs static response tests [run-tests.js:49]().
- `--wsTests`: Runs static WebSocket tests [ts/src/test/tests.ts:97]().
- `--prediction`: Opts into prediction market tests [run-tests.js:52]().

### Shared Validation Logic

Unified data structures like tickers are validated using shared methods in `ts/src/test/Exchange/base/test.ticker.ts` [ts/src/test/Exchange/base/test.ticker.ts:6-13](). These methods ensure:
- **Structure**: Required fields like `symbol`, `timestamp`, `bid`, and `ask` are present [ts/src/test/Exchange/base/test.ticker.ts:14-35]().
- **Consistency**: The `last` price must equal the `close` price [ts/src/test/Exchange/base/test.ticker.ts:90-92]().
- **Logic**: Volumes and prices must generally be positive for standard markets [ts/src/test/Exchange/base/test.ticker.ts:72-86]().

**Sources:** [run-tests.js:22-76](), [ts/src/test/tests.ts:85-103](), [ts/src/test/Exchange/base/test.ticker.ts:1-110]()

---

# Page: Live Integration Tests

# Live Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



## Overview

Live integration tests are automated tests that execute actual API calls to real cryptocurrency exchanges to verify that CCXT implementations work correctly with live exchange APIs. Unlike static tests that validate code structure and request/response formatting, live tests interact with production exchange endpoints to ensure end-to-end functionality across all supported languages.

For information about static validation tests (request/response tests without network calls), see [Static Test System](#10.3). For the overall testing architecture, see [Test Architecture](#10.1).

Live integration tests serve several critical purposes:
- Verify that API implementations correctly interact with real exchange endpoints.
- Detect changes or breakages in exchange APIs before users encounter them.
- Validate authentication, request signing, and response parsing across all languages.
- Ensure consistency between JavaScript, Python, PHP, C#, Go, and Java implementations.
- Test both REST API (synchronous) and WebSocket (CCXT Pro) functionality.

**Sources:** [ts/src/test/tests.ts:105-160](), [python/ccxt/test/base/tests_init.py:81-144]()

---

## Test Orchestration System

The live test system is orchestrated by `run-tests.js` (for JS/TS environments) and corresponding entry points in other languages, coordinating execution across multiple exchanges and test types. The system supports parallel execution with configurable concurrency [run-tests.js:59-83]().

### Core Orchestrator Architecture

```mermaid
graph TB
    RunTests["run-tests.js<br/>Main Orchestrator"]
    
    subgraph "Configuration Inputs"
        CLIArgs["CLI Arguments<br/>exchanges, methods, flags"]
        KeysJSON["keys.json<br/>API Credentials"]
        SkipJSON["skip-tests.json<br/>Skip Rules"]
        ExchangesJSON["exchanges.json<br/>Exchange List"]
    end
    
    subgraph "Test Selection"
        LangFilter["Language Filter<br/>--js, --python-async, etc."]
        ExchangeFilter["Exchange Filter<br/>specific or all"]
        MethodFilter["Method Filter<br/>specific method or all"]
        SkipLogic["Skip Logic<br/>apply skip rules"]
    end
    
    subgraph "Language Test Runners"
        JSRunner["ts/src/test/tests.ts"]
        PythonRunner["python/ccxt/test/base/tests_init.py"]
        BaseRunner["tests.helpers.ts"]
    end
    
    subgraph "Test Entities"
        TestMain["testMainClass"]
        InitExchange["initExchange()"]
        ImportFiles["importFiles()"]
    end
    
    RunTests --> CLIArgs
    RunTests --> KeysJSON
    RunTests --> SkipJSON
    
    CLIArgs --> LangFilter
    LangFilter --> JSRunner
    LangFilter --> PythonRunner
    
    JSRunner --> TestMain
    PythonRunner --> TestMain
    
    TestMain --> InitExchange
    TestMain --> ImportFiles
```

**Sources:** [ts/src/test/tests.ts:58-160](), [run-tests.js:22-83](), [python/ccxt/test/base/tests_init.py:81-144]()

---

## API Credentials Configuration

Live tests require authentication credentials to access private API endpoints. Credentials are provided via environment variables or a local `keys.json`.

### Credential Loading Process

The `testMainClass` handles credential injection. It constructs the variable name by uppercasing the exchange ID and the credential name (e.g., `BINANCE_APIKEY`).

```mermaid
sequenceDiagram
    participant TM as testMainClass
    participant Env as ENV_VARS
    participant EX as Exchange Instance
    
    TM->>EX: loadCredentialsFromEnv(exchange)
    EX->>EX: Get requiredCredentials
    loop For each required credential
        TM->>Env: Lookup EXCHANGE_CREDENTIAL
        Env-->>TM: Return value
        TM->>EX: setExchangeProp(credential, value)
    end
```

**Sources:** [ts/src/test/tests.ts:193-198](), [ts/src/test/tests.ts:34-35]()

---

## Skip Rules System

The `skip-tests.json` file defines rules for skipping specific tests that are known to fail, are temporarily broken, or where the exchange lacks specific functionality.

### Skip Rule Structure
The file contains a nested structure allowing for granular control over what is tested.

| Level | Key | Description |
|-------|-----|-------------|
| **Exchange** | `skip` | Skips the entire exchange REST tests [skip-tests.json:2-3](). |
| **Exchange** | `skipWs` | Skips the entire exchange WebSocket tests [skip-tests.json:4](). |
| **Method** | `skipMethods` | A dictionary of methods (e.g., `fetchOrderBook`) to skip [skip-tests.json:5-8](). |
| **Property** | `skipMethods[method]` | Skips specific property validations within a method response [skip-tests.json:24-27](). |
| **Temporal** | `until` | A date string (YYYY-MM-DD) after which the skip expires [skip-tests.json:12](). |

**Sources:** [skip-tests.json:1-117]()

### Skip Rule Application Logic

```mermaid
flowchart TD
    Start["testMainClass.init()"]
    CheckSkip{"Exchange in skip-tests.json?"}
    CheckUntil{"Has 'until' date?"}
    DateExpired{"Date > Today?"}
    CheckMethod{"Method in skipMethods?"}
    SkipMethod["Skip specific method test"]
    RunTest["Execute callMethod()"]

    Start --> CheckSkip
    CheckSkip -->|Yes| CheckUntil
    CheckSkip -->|No| RunTest
    CheckUntil -->|Yes| DateExpired
    CheckUntil -->|No| CheckMethod
    DateExpired -->|No| CheckMethod
    DateExpired -->|Yes| RunTest
    CheckMethod -->|Yes| SkipMethod
    CheckMethod -->|No| RunTest
```

**Sources:** [ts/src/test/tests.ts:105-160](), [skip-tests.json:10-18]()

---

## Test Execution and Validation

Each unified method has a corresponding test file. These tests perform the network call and then validate the response against a standard format.

### Ticker Validation Example
The `testTicker` function ensures that exchange responses match the CCXT unified format and performs sanity checks on price relationships.

```mermaid
graph LR
    subgraph "Unified Format [testTicker]"
        Symbol["symbol: 'ETH/BTC'"]
        TS["timestamp: 1502962946216"]
        High["high: Number"]
        Low["low: Number"]
        Bid["bid: Number"]
        Ask["ask: Number"]
    end

    subgraph "Validation Logic"
        AssertStruct["assertStructure()"]
        AssertTS["assertTimestampAndDatetime()"]
        AssertPos["assertGreater(val, '0')"]
    end

    Symbol --> AssertStruct
    TS --> AssertTS
    High --> AssertPos
```

**Sources:** [ts/src/test/Exchange/base/test.ticker.ts:6-45](), [ts/src/test/Exchange/base/test.ticker.ts:72-81]()

### Common Validation Helpers
Tests use `testSharedMethods` to perform recurring checks:
- `assertStructure`: Verifies keys and data types [ts/src/test/Exchange/base/test.ticker.ts:43]().
- `assertTimestampAndDatetime`: Validates that the timestamp and ISO8601 string are consistent [ts/src/test/Exchange/base/test.ticker.ts:44]().
- `assertGreater`: Ensures values are positive where required [ts/src/test/Exchange/base/test.ticker.ts:73]().
- `stringEq`: Uses `Precise` to compare strings like `last` and `close` for exact equality [ts/src/test/Exchange/base/test.ticker.ts:92]().

---

## Data Flow: From CLI to API Call

The following diagram bridges the natural language command to the actual code entities involved in a live test.

```mermaid
sequenceDiagram
    participant CLI as "CLI: node run-tests --js binance fetchTicker"
    participant Runner as run-tests.js
    participant TM as testMainClass
    participant EX as binance (Exchange)
    participant TF as test.ticker.ts
    participant API as Binance API

    CLI->>Runner: Start process
    Runner->>TM: init("binance", undefined, "fetchTicker")
    TM->>TM: importFiles(exchange)
    TM->>EX: fetchTicker("BTC/USDT")
    EX->>API: GET /api/v3/ticker/24hr
    API-->>EX: JSON Response
    EX-->>TM: Unified Ticker Object
    TM->>TF: testTicker(exchange, skipped, method, entry, symbol)
    TF->>TF: assertStructure(entry, format)
```

**Sources:** [ts/src/test/tests.ts:105-160](), [run-tests.js:150-168](), [ts/src/test/Exchange/base/test.ticker.ts:6-43]()

---

## Error Handling in Tests

Live tests must distinguish between expected API behavior and implementation errors. The system uses the `ccxt.base.errors` hierarchy to identify failure types.

| Error Class | Usage in Testing |
|-------------|------------------|
| `AuthenticationError` | Indicates missing or invalid `keys.json` credentials [python/ccxt/base/errors.py:74](). |
| `RateLimitExceeded` | Triggered when tests run too frequently; handled by `enableRateLimit: true` [python/ccxt/base/errors.py:191](). |
| `ExchangeNotAvailable` | Used to detect maintenance windows or downtime during CI runs [python/ccxt/base/errors.py:194](). |
| `BadResponse` | Triggered when the exchange returns malformed JSON or `NullResponse` [python/ccxt/base/errors.py:214-218](). |

**Sources:** [python/ccxt/base/errors.py:7-63](), [ts/src/test/tests.ts:8-15]()

---

# Page: Test Optimization and Skip Rules

# Test Optimization and Skip Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/dummy.txt](build/dummy.txt)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)

</details>



## Purpose and Scope

This document describes CCXT's test optimization system and the rules governing test skipping. Given the repository's scale (100+ exchanges across multiple languages), running the entire test suite for every minor change is inefficient. The system uses two primary mechanisms: a change detection system to limit test scope based on modified files, and a centralized `skip-tests.json` configuration to manage known exchange issues and temporary failures.

---

## Overview: Important vs. Unimportant Changes

The core optimization strategy categorizes changes into two types to determine the necessary test coverage. This classification is primarily handled by the CI runner scripts and build scripts.

| Change Type | Definition | Test Scope | Rationale |
|------------|------------|------------|-----------|
| **Important** | Modifications to base classes, build scripts, test infrastructure, or core dependencies | Full test suite (all exchanges, all languages) | These changes affect the foundation of the library and require comprehensive validation. |
| **Unimportant** | Modifications to individual exchange implementations or static test data | Only the modified exchanges | Isolated exchange changes do not impact the logic of other exchanges. |

Sources: [run-tests.js:103-117](), [ts/src/test/tests.ts:105-138]()

---

## Test Skip Configuration (`skip-tests.json`)

The `skip-tests.json` file is the central authority for disabling tests that are known to fail due to exchange-side issues, maintenance, or missing features. It allows for granular control over what is skipped and for how long.

### Data Structure and Implementation

The configuration follows a hierarchical structure: `Exchange ID -> Skip Settings -> Method-specific Skips`.

```mermaid
classDiagram
    class SkipTestsConfig {
        +Dict exchanges
    }
    class ExchangeSkipSettings {
        +String skip
        +String until
        +String skipWs
        +Dict skipMethods
    }
    class MethodSkipSettings {
        +String methodName
        +String reason
        +Dict specificChecks
    }
    SkipTestsConfig *-- ExchangeSkipSettings
    ExchangeSkipSettings *-- MethodSkipSettings
```

**Diagram: Structure of skip-tests.json Configuration**

### Key Configuration Properties

| Property | Type | Description |
|----------|------|-------------|
| `skip` | String | A reason for skipping all REST tests for this exchange. [skip-tests.json:3]() |
| `until` | String | An ISO date (YYYY-MM-DD). Tests will resume after this date. [skip-tests.json:12]() |
| `skipWs` | String | A reason for skipping all WebSocket tests for this exchange. [skip-tests.json:4]() |
| `skipMethods` | Object | Map of method names (e.g., `fetchOrderBook`) to reasons or specific validation checks to skip. [skip-tests.json:5-8]() |

### Method-Specific Skip Rules

Methods can be skipped entirely or have specific validation checks disabled. For example, an exchange might support `fetchTicker` but return invalid timestamps or mismatched spreads.

```json
"alp": {
    "skipMethods": {
        "orderBook": {
            "spread": "bids[0][0] is not < asks[0][0]",
            "timestamp": ""
        },
        "fetchOHLCV": "new api doesnt work atm"
    }
}
```
Sources: [skip-tests.json:19-37](), [ts/src/test/tests.ts:193-210]()

---

## Test Execution and Optimization Flow

The test runners (`run-tests.js`, `tests.ts`) ingest the skip configuration and CLI arguments to build the final execution plan.

```mermaid
graph TD
    subgraph "Input Space"
        CLI["CLI Args<br/>--ws, --request, --response"]
        SKIP_JSON["skip-tests.json"]
        ENV["Env Vars<br/>API Keys"]
    end

    subgraph "Code Entity: testMainClass"
        PARSE["parseCliArgsAndProps()"]
        INIT["initInner()"]
        EXPAND["expandSettings()"]
        START["startTest()"]
    end

    subgraph "Execution"
        STATIC["runStaticRequestTests()"]
        LIVE["Live Integration Tests"]
    end

    CLI --> PARSE
    PARSE --> INIT
    SKIP_JSON --> EXPAND
    INIT --> EXPAND
    EXPAND --> START
    START -->|--request| STATIC
    START -->|Default| LIVE
```

**Diagram: Test Initialization and Configuration Expansion**

### Important Functions in `testMainClass`

1.  **`parseCliArgsAndProps()`**: Extracts flags like `--ws`, `--private`, and `--requestTests` to set the internal state of the test runner. [ts/src/test/tests.ts:85-103]()
2.  **`expandSettings(exchange)`**: Loads the specific skip rules from `skip-tests.json` for the current exchange and merges them into the exchange instance properties. [ts/src/test/tests.ts:193-210]()
3.  **`importFiles(exchange)`**: Dynamically loads the specific test files (e.g., `test.fetchTicker.ts`) based on the capabilities declared in the exchange's `has` property. [ts/src/test/tests.ts:181-191]()
4.  **`checkIfSpecificTestIsChosen(methodArgv)`**: Allows developers to run tests for a single method (e.g., `node run-tests binance fetchTicker()`). [ts/src/test/tests.ts:162-179]()

Sources: [ts/src/test/tests.ts:58-210](), [run-tests.js:126-146]()

---

## Multi-Language Consistency

The optimization and skip logic is replicated across all supported languages to ensure consistent CI results.

### Python Helper Implementation
The Python test suite uses `argparse` to mirror the JavaScript CLI interface and `io_file_read` to load the same `skip-tests.json` file.
- **File**: `python/ccxt/test/tests_helpers.py`
- **Logic**: Uses `getattr` to dynamically call test methods based on the unified method names. [python/ccxt/test/tests_helpers.py:183-185]()

### PHP Helper Implementation
The PHP test suite uses `io_file_read` to process the configuration and `call_user_func` to invoke the specific test functions.
- **File**: `php/test/tests_helpers.php`
- **Logic**: Implements `call_method` to bridge the gap between unified names and PHP-specific test namespaces. [php/test/tests_helpers.php:150-157]()

### Go Helper Implementation
The Go test suite provides similar utilities for checking CLI arguments and reading configuration files to maintain parity.
- **File**: `go/tests/base/utils.go`
- **Logic**: Implements `GetCliArgValue` to handle the same flag-based logic as the JS runner. [go/tests/base/utils.go:146-154]()

Sources: [python/ccxt/test/tests_helpers.py:63-86](), [php/test/tests_helpers.php:82-95](), [go/tests/base/utils.go:19-27]()

---

## Summary of Skip Logic Application

When a test is executed, the following logic determines if it should proceed:

1.  **Exchange Level**: If the exchange has a `skip` property in `skip-tests.json` and the `until` date has not passed, the entire exchange is skipped. [skip-tests.json:10-12]()
2.  **Method Level**: If a specific method (e.g., `fetchOHLCV`) is marked as a string in `skipMethods`, that specific test is skipped for that exchange. [skip-tests.json:35]()
3.  **Property Level**: If a method is mapped to an object (e.g., `{"spread": "reason"}`), the test runs, but the specific validation for that property is bypassed. [skip-tests.json:24-26]()
4.  **Environment Level**: Private tests are skipped unless API keys are provided via environment variables. [ts/src/test/tests.ts:193-210]()

Sources: [skip-tests.json:1-92](), [ts/src/test/tests.ts:193-210](), [ts/src/test/Exchange/base/test.ticker.ts:6-13]()

---

# Page: Pre-commit Hooks and Local Validation

# Pre-commit Hooks and Local Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/dummy.txt](build/dummy.txt)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [go/tests/base/test.futures.go](go/tests/base/test.futures.go)
- [go/tests/base/utils.go](go/tests/base/utils.go)
- [java/tests/src/main/java/tests/BaseTest.java](java/tests/src/main/java/tests/BaseTest.java)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [php/test/tests_helpers.php](php/test/tests_helpers.php)
- [python/ccxt/test/tests_helpers.py](python/ccxt/test/tests_helpers.py)
- [run-tests.js](run-tests.js)
- [skip-tests.json](skip-tests.json)
- [ts/src/base/functions/io.ts](ts/src/base/functions/io.ts)
- [ts/src/btcbox.ts](ts/src/btcbox.ts)
- [ts/src/pro/dydx.ts](ts/src/pro/dydx.ts)
- [ts/src/test/Exchange/base/test.ticker.ts](ts/src/test/Exchange/base/test.ticker.ts)
- [ts/src/test/tests.helpers.ts](ts/src/test/tests.helpers.ts)
- [ts/src/test/tests.ts](ts/src/test/tests.ts)
- [wiki/Install.md](wiki/Install.md)

</details>



This document describes CCXT's local validation system that prevents code with linting errors from being pushed to the repository. The pre-push Git hook provides immediate feedback to developers by running automated checks before code leaves the local machine, catching errors early and reducing wasted CI resources.

For information about CI/CD workflows that run after pushing, see [GitHub Actions Workflow Architecture](#11.1). For details about the testing framework, see [Test Architecture](#10.1). For transpilation code style rules, see [Transpiler Code Style Rules](#9.4).

## Purpose and Benefits

The pre-push hook serves as the first line of defense in CCXT's quality assurance pipeline. By running linting checks locally before code reaches GitHub, it:

- **Prevents broken code from reaching CI**: Catches syntax errors and style violations immediately.
- **Reduces CI resource usage**: Failed builds are caught locally rather than consuming GitHub Actions minutes.
- **Provides instant feedback**: Developers know immediately if their changes have issues.
- **Enforces consistency**: Ensures all code adheres to CCXT's strict transpilation formatting rules defined in the build scripts [build/transpile.ts:1-22]().

This is particularly critical in CCXT due to the transpilation-based architecture—formatting errors in TypeScript can cause transpilation failures that break all target languages [build/goTranspiler.ts:104-106](), [build/csharpTranspiler.ts:56-60]().

## Hook Installation and Setup

### Initial Configuration

Before making any contributions, developers must configure Git to use CCXT's custom hooks directory:

```bash
git config core.hooksPath .git-templates/hooks
```

This command tells Git to look for hooks in `.git-templates/hooks/` instead of the default `.git/hooks/` directory. This configuration must be set once per local repository clone. Failing to do so bypasses all local validation.

### Hook Location and Structure

The pre-push hook is located at:
- `.git-templates/hooks/pre-push`

This is a Bash script that executes automatically when `git push` is invoked. It is stored in a tracked directory to ensure the same validation logic is shared across all contributors.

## Pre-Push Hook Architecture

```mermaid
graph TD
    START["git push invoked"]
    HOOK["pre-push hook<br/>.git-templates/hooks/pre-push"]
    CHECK_DIFF["Analyze git diff<br/>vs upstream/master"]
    CHECK_DIRS{"Modified files in:<br/>ts/, python/ccxt/, php/, build/?"}
    
    SKIP["Skip checks<br/>exit 0"]
    
    FIND_TS["Find modified TS files<br/>git diff --name-only upstream/master"]
    RUN_ESLINT["Run ESLint on TS files<br/>eslint $MODIFIED_TS_FILES"]
    ESLINT_CHECK{"ESLint<br/>passed?"}
    ESLINT_FAIL["Print: ESLint failed<br/>exit with error code"]
    
    RUN_RUFF["Run Ruff on Python<br/>ruff ./python/ccxt"]
    RUFF_CHECK{"Ruff<br/>passed?"}
    RUFF_FAIL["Print: Python linting failed<br/>exit with error code"]
    
    RUN_PHP["Run PHP syntax check<br/>npm run check-php-syntax"]
    PHP_CHECK{"PHP syntax<br/>passed?"}
    PHP_FAIL["Print: PHP linting failed<br/>exit with error code"]
    
    SUCCESS["Print: All checks passed<br/>exit 0"]
    PUSH["Push proceeds to remote"]
    ABORT["Push aborted"]
    
    START --> HOOK
    HOOK --> CHECK_DIFF
    CHECK_DIFF --> CHECK_DIRS
    CHECK_DIRS -->|No| SKIP
    CHECK_DIRS -->|Yes| FIND_TS
    SKIP --> PUSH
    
    FIND_TS --> RUN_ESLINT
    RUN_ESLINT --> ESLINT_CHECK
    ESLINT_CHECK -->|No| ESLINT_FAIL
    ESLINT_CHECK -->|Yes| RUN_RUFF
    ESLINT_FAIL --> ABORT
    
    RUN_RUFF --> RUFF_CHECK
    RUFF_CHECK -->|No| RUFF_FAIL
    RUFF_CHECK -->|Yes| RUN_PHP
    RUFF_FAIL --> ABORT
    
    RUN_PHP --> PHP_CHECK
    PHP_CHECK -->|No| PHP_FAIL
    PHP_CHECK -->|Yes| SUCCESS
    PHP_FAIL --> ABORT
    
    SUCCESS --> PUSH
```

**Pre-Push Hook Execution Flow**

This diagram shows how the pre-push hook intercepts `git push` operations and validates code before allowing the push to proceed. The hook first checks if relevant directories were modified, then sequentially runs ESLint, Ruff, and PHP syntax checking. Any failure aborts the push immediately.

## Change Detection Logic

### Monitored Directories

The hook only runs validation checks if files in specific directories have been modified. This optimization prevents unnecessary linting when only documentation or non-code files change. The monitored directories are:
- `ts/`: TypeScript source files.
- `python/ccxt/`: Python base classes and generated exchange files.
- `php/`: PHP base classes and generated exchange files.
- `build/`: Build scripts that affect code generation [package.json:33-116]().

### Diff Analysis Process

The hook compares the current branch against `upstream/master` to determine which files have changed. If no changes are detected in the monitored directories, the hook exits with code `0` (success) without running any checks, allowing the push to proceed immediately.

```mermaid
graph LR
    A["git diff --name-only<br/>upstream/master"]
    B{"Changes in<br/>ts/, python/ccxt/,<br/>php/, build/?"}
    C["exit 0<br/>Skip all checks"]
    D["Proceed to<br/>linting stages"]
    
    A --> B
    B -->|"No"| C
    B -->|"Yes"| D
```

**Change Detection Decision Tree**

## Validation Stages

The hook runs three sequential validation stages. Each stage must pass before the next begins. Any failure immediately aborts the push.

### Stage 1: TypeScript ESLint

**Purpose**: Validate TypeScript code style and syntax.

The hook identifies all modified TypeScript files and runs ESLint on them. ESLint validates syntax correctness and code style compliance (4-space indentation, semicolons, single-quoted keys, etc.). These rules are critical for successful transpilation [package.json:39-43]().

### Stage 2: Python Ruff

**Purpose**: Validate Python code style and syntax.

Ruff is used to check the entire Python package (`./python/ccxt`). It ensures that both manually written base classes and transpiled exchange files are syntactically valid and follow PEP 8 conventions.

### Stage 3: PHP Syntax Check

**Purpose**: Validate PHP syntax correctness.

The hook runs PHP syntax checking via the npm script `npm run check-php-syntax` [package.json:99-99](). This command executes `php -l` (lint) on all PHP files to ensure they are syntactically parseable.

| Stage | Tool | Command | Validates | Failure Message |
|-------|------|---------|-----------|-----------------|
| 1 | ESLint | `eslint $MODIFIED_TS_FILES` | TS syntax, style, transpiler rules | "ESLint failed, check the TypeScript files..." |
| 2 | Ruff | `ruff ./python/ccxt` | Python syntax, style, imports | "Python linting failed, check the Python files..." |
| 3 | PHP Syntax | `npm run check-php-syntax` | PHP syntax correctness | "PHP linting failed, check the PHP files..." |

## Handling Validation Failures

When a linter returns a non-zero exit code, the hook prints a failure message and exits with that code, which causes Git to abort the push operation.

### Typical Failure Scenarios

- **ESLint failures**: Missing semicolons, incorrect indentation (not 4 spaces), or double-quoted strings where single-quotes are required [package.json:39-43]().
- **Ruff failures**: Import errors, syntax errors in transpiled code, or PEP 8 violations.
- **PHP syntax failures**: Missing semicolons, unmatched brackets, or syntax errors in transpiled PHP code [package.json:99-99]().

### Fixing Failures

1. Read the linter output to identify the file and line number.
2. Fix the issues in the **TypeScript source files** (do not fix generated files directly).
3. Re-run linting locally to verify the fix.
4. Re-attempt the `git push`.

## Bypassing the Hook

In exceptional circumstances, the hook can be bypassed using the `--no-verify` flag:

```bash
git push --no-verify
```

**Warning**: Bypassing the hook defeats its purpose and may result in failed CI builds and wasted resources.

## Integration with Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git (Local)
    participant Hook as pre-push Hook
    participant ESLint
    participant Ruff
    participant PHP as PHP Syntax
    participant Remote as GitHub Remote
    participant CI as GitHub Actions
    
    Dev->>Git: git push origin feature-branch
    Git->>Hook: Execute pre-push hook
    Hook->>Hook: Check git diff vs upstream/master
    
    alt No relevant changes
        Hook->>Git: exit 0 (skip checks)
        Git->>Remote: Push commits
    else Relevant changes detected
        Hook->>ESLint: eslint $MODIFIED_TS_FILES
        alt ESLint fails
            ESLint->>Hook: exit non-zero
            Hook->>Git: exit non-zero
            Git->>Dev: Push aborted (ESLint failed)
        else ESLint passes
            ESLint->>Hook: exit 0
            Hook->>Ruff: ruff ./python/ccxt
            alt Ruff fails
                Ruff->>Hook: exit non-zero
                Hook->>Git: exit non-zero
                Git->>Dev: Push aborted (Ruff failed)
            else Ruff passes
                Ruff->>Hook: exit 0
                Hook->>PHP: npm run check-php-syntax
                alt PHP fails
                    PHP->>Hook: exit non-zero
                    Hook->>Git: exit non-zero
                    Git->>Dev: Push aborted (PHP failed)
                else PHP passes
                    PHP->>Hook: exit 0
                    Hook->>Git: exit 0 (all checks passed)
                    Git->>Remote: Push commits
                    Remote->>CI: Trigger workflows
                end
            end
        end
    end
```

**Pre-Push Hook in Development Sequence**

## Troubleshooting

### Hook Not Running
Ensure the hooks path is configured: `git config core.hooksPath .git-templates/hooks`.

### ESLint/Ruff/PHP Not Found
Ensure dependencies are installed:
- `npm install` for ESLint and PHP syntax script [package.json:20-57]().
- `pip install ruff` for Python linting.
- Ensure `php` is in your system PATH.

### Failures in Generated Files
If `ruff` or `php -l` fails on files in `python/` or `php/`, the issue usually lies in the TypeScript source or the transpiler logic [build/transpile.ts:138-164](). Check the TypeScript source for syntax that might transpile incorrectly.

Sources: [package.json:33-116](), [build/transpile.ts:138-164](), [build/goTranspiler.ts:104-106](), [build/csharpTranspiler.ts:56-60](), [package-lock.json:20-57]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This document describes the continuous integration, continuous deployment (CI/CD), and release workflow for CCXT. It covers the automated build pipeline, testing execution, deployment logic, and multi-language package publication via GitHub Actions. For details about the testing framework itself, see [Testing Framework](#10). For information about the build system and transpilation, see [Build System](#9).

---

## CI/CD Architecture Overview

CCXT uses GitHub Actions for continuous integration and deployment. The system consists of parallel language-specific workflows for continuous testing, plus manual release workflows for publishing packages to multiple registries.

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Parallel Language Workflows"
        JSWorkflow["js.yml<br/>JavaScript/TypeScript"]
        PythonWorkflow["python.yml<br/>Python"]
        PHPWorkflow["php.yml<br/>PHP"]
        CSWorkflow["cs.yml<br/>C#"]
        GOWorkflow["go-app.yml<br/>Go"]
        JavaWorkflow["java.yml<br/>Java"]
    end
    
    subgraph "Workflow Stages (per language)"
        FileDetection["init_actions.sh<br/>Detect changed files"]
        TranspileBuild["Transpile & Build<br/>Language-specific"]
        StaticTests["Static Tests<br/>Lint, syntax, unit"]
        ArtifactUpload["Upload Artifacts<br/>shared_env + files"]
        LiveTests["Live Tests Job<br/>REST + WebSocket"]
    end
    
    subgraph "Master Branch Only"
        AutoCommit["Auto-commit generated<br/>code back to master"]
        WikiUpdate["Push to ccxt.wiki<br/>repository"]
    end
    
    subgraph "Release Workflows"
        ReleaseManual["release.yml<br/>Full Release"]
        ReleaseJS["release-js-only.yml<br/>JS Patch"]
        VersionBump["smart-bump.sh<br/>Determine version"]
        MultiPublish["Publish: npm, PyPI,<br/>NuGet, Go, Java"]
    end
    
    PushMaster --> JSWorkflow
    PushMaster --> PythonWorkflow
    PushMaster --> PHPWorkflow
    PushMaster --> CSWorkflow
    PushMaster --> GOWorkflow
    PushMaster --> JavaWorkflow
    
    PullRequest --> JSWorkflow
    PullRequest --> PythonWorkflow
    PullRequest --> PHPWorkflow
    PullRequest --> CSWorkflow
    PullRequest --> GOWorkflow
    PullRequest --> JavaWorkflow
    
    JSWorkflow --> FileDetection
    PythonWorkflow --> FileDetection
    PHPWorkflow --> FileDetection
    CSWorkflow --> FileDetection
    GOWorkflow --> FileDetection
    JavaWorkflow --> FileDetection
    
    FileDetection --> TranspileBuild
    TranspileBuild --> StaticTests
    StaticTests --> ArtifactUpload
    ArtifactUpload --> LiveTests
    
    LiveTests --> |master only| AutoCommit
    AutoCommit --> |js.yml only| WikiUpdate
    
    ManualDispatch --> ReleaseManual
    ManualDispatch --> ReleaseJS
    ReleaseManual --> VersionBump
    VersionBump --> MultiPublish
```

**Key Design Principles:**
- **Parallel Execution**: Workflows run simultaneously for each push/PR to provide rapid feedback across all supported runtimes.
- **Intelligent Test Scoping**: Uses `init_actions.sh` to detect modified files. Changes to core files trigger full tests; changes to individual exchanges test only those exchanges.
- **Automated Commits**: On the `master` branch, workflows auto-commit transpiled code (e.g., `js/`, `python/`, `php/`, `cs/`, `go/`, `java/`) back to the repository.
- **Manual Release**: Package publication is gated behind `workflow_dispatch` and restricted to specific maintainers `["kroitor", "frosty00", "carlosmiei"]` [ .github/workflows/release.yml:20 ]().

**Sources:** [.github/workflows/js.yml:7-12](), [.github/workflows/python.yml:7-12](), [.github/workflows/release.yml:4-20](), [.github/workflows/go-app.yml:3-8](), [.github/workflows/java.yml:7-12]()

---

## Workflow Execution Flow

### Workflow Trigger and Commit Filtering

Each language workflow filters commits to prevent infinite loops (where an automated commit triggers another build) and to skip builds for documentation-only changes.

**Commit Filter Implementation:**
Each workflow includes a conditional check in the job definition:
[ .github/workflows/js.yml:24 ]()
```yaml
if: ${{ !startsWith(github.event.head_commit.message, 'Update changelog for') && 
        !startsWith(github.event.head_commit.message, '[Automated changes]') && 
        !contains(github.event.head_commit.message, 'Merge branch ''master'' of https://github.com/ccxt/ccxt') }}
```

**Sources:** [.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24](), [.github/workflows/cs.yml:24](), [.github/workflows/go-app.yml:20](), [.github/workflows/java.yml:24]()

### File Change Detection and Scoping

The `init_actions.sh` script analyzes git diffs to determine the scope of the build.

```mermaid
graph TB
    InitScript["build/utils/init_actions.sh"]
    
    GitDiff["git diff --name-only<br/>HEAD^1 HEAD"]
    
    ImportantCheck{"Core files changed?<br/>(ts/, build/, etc)"}
    
    FullTest["env.important_modified = true"]
    TargetedTest["env.important_modified = false"]
    
    SetExchanges["Set env.rest_files<br/>Set env.ws_files"]
    
    InitScript --> GitDiff
    GitDiff --> ImportantCheck
    ImportantCheck --> |Yes| FullTest
    ImportantCheck --> |No| TargetedTest
    TargetedTest --> SetExchanges
```

**Sources:** [.github/workflows/js.yml:70](), [.github/workflows/python.yml:61](), [.github/workflows/php.yml:69](), [.github/workflows/cs.yml:56](), [.github/workflows/go-app.yml:44](), [.github/workflows/java.yml:58]()

---

## Language-Specific CI Workflows

Each language has a dedicated workflow that follows a standard pattern: Setup -> Transpile -> Static Tests -> Upload Artifacts -> Live Tests.

### Parallel CI Details

| Workflow | Primary Runtime | Transpilation Command | Artifacts |
|----------|-----------------|-----------------------|-----------|
| `js.yml` | Node.js 22 | `npm run pre-transpile-js` | `js-files` |
| `python.yml` | Python 3.12 | `npm run force-transpile-fast-py` | `python-files` |
| `php.yml` | PHP 8.5 | `npm run force-transpile-fast-php` | `php-files` |
| `cs.yml` | .NET 10.0 | `npm run force-transpileCS` | `cs-files` |
| `go-app.yml`| Go (latest) | `tsx build/goTranspiler.ts` | `go-files` |
| `java.yml` | JDK 21 | `npm run force-transpileJava` | `java-files` |

For detailed documentation of each language's specific CI steps, see [Language-Specific CI Workflows](#11.2).

**Sources:** [.github/workflows/js.yml:62-89](), [.github/workflows/python.yml:49-66](), [.github/workflows/php.yml:57-74](), [.github/workflows/cs.yml:49-61](), [.github/workflows/go-app.yml:39-53](), [.github/workflows/java.yml:50-63]()

---

## Automated Code Commits

On the `master` branch, CI workflows are responsible for keeping the transpiled code in sync with the TypeScript source. If a push to `master` contains TypeScript changes, the JS, Python, PHP, C#, Go, and Java workflows will:
1. Transpile the code to their respective target language.
2. Commit the changes with the prefix `[Automated changes]`.
3. Push back to `master`.

For details on this process, see [Automated Code Commits](#11.3).

**Sources:** [.github/workflows/js.yml:184-210](), [.github/workflows/python.yml:154-187](), [.github/workflows/php.yml:163-196](), [.github/workflows/cs.yml:156-189](), [.github/workflows/go-app.yml:199-232](), [.github/workflows/java.yml:148-181]()

---

## Release Workflow

The release process is manual and manages versioning and publication across all supported registries simultaneously.

### Release Workflow Stages

```mermaid
graph TD
    Trigger["Manual Trigger<br/>(release.yml)"]
    Setup["Setup all runtimes<br/>(Node, Py, PHP, .NET, Java)"]
    Tests["Run comprehensive tests<br/>(Base, Request, Response, Freshness)"]
    Bump["smart-bump.sh<br/>Determine new version"]
    Tag["Git Tag & Release<br/>(go/v4/version and version)"]
    Deploy["Simultaneous Deploy"]
    
    Deploy --> NPM["npm publish"]
    Deploy --> PyPI["PyPI (twine)"]
    Deploy --> NuGet["NuGet (.NET push)"]
    Deploy --> Java["Maven Central / Sonatype"]
    Deploy --> Go["Go Proxy update (via tag)"]
    
    Trigger --> Setup --> Tests --> Bump --> Tag --> Deploy
```

**Key Release Actions:**
- **Version Bumping**: Uses `build/smart-bump.sh` to determine the next version based on commit history [ .github/workflows/release.yml:99 ]().
- **Tagging**: Creates both a standard version tag and a Go-specific tag (e.g., `go/${VERSION}`) [ .github/workflows/release.yml:177-181 ]().
- **Deployment**: Publishes to npm, PyPI [ .github/workflows/release.yml:187 ](), NuGet, and updates the Go proxy.
- **Release Notes**: Automatically generated via `gh release create` [ .github/workflows/release.yml:184 ]().

For details on the manual steps and criteria, see [Release Workflow](#11.4). For information on specific deployment targets, see [Package Deployment Targets](#11.5).

**Sources:** [.github/workflows/release.yml:1-200](), [.github/workflows/release-js-only.yml:1-53]()

---

## Documentation Deployment

The documentation site (docs.ccxt.com) is built using Fumadocs and deployed as a Docker container.

**Deployment Trigger:**
- On published releases [ .github/workflows/docs-fumadocs.yml:15 ]().
- On manual dispatch [ .github/workflows/docs-fumadocs.yml:32 ]().
- On master pushes affecting `docs/website/**` or build scripts [ .github/workflows/docs-fumadocs.yml:29-31 ]().

**Wiki Mirroring:**
The workflow mirrors `wiki/*.md` to the `ccxt/ccxt.wiki` repository to ensure the GitHub Wiki and the docs site stay in sync [ .github/workflows/docs-fumadocs.yml:47-83 ]().

**Sources:** [.github/workflows/docs-fumadocs.yml:1-150]()

---

## Legacy CI Systems

CCXT previously used Travis CI for its build pipeline. While the project has migrated to GitHub Actions, the legacy configurations are maintained for historical reference.

For details, see [Legacy CI Systems](#11.6).

**Sources:** [.github/workflows/release.yml:112-113]() (Cleanup tasks).

---

# Page: GitHub Actions Workflow Architecture

# GitHub Actions Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This page provides a high-level overview of CCXT's GitHub Actions CI/CD architecture, focusing on the structural design of parallel language-specific workflows and their common patterns. It covers workflow triggers, job organization, artifact management, and the intelligent test optimization system. For detailed documentation of individual workflow implementations, see [Language-Specific CI Workflows](). For information about the automated commit mechanism, see [Automated Code Commits](). For release and deployment processes, see [Release Workflow]().

---

## Overview: Parallel Multi-Language CI

CCXT employs six independent, parallel GitHub Actions workflows—one for each target language (JavaScript, Python, PHP, C#, Go, and Java). This architecture enables isolated testing and build processes while maintaining consistency through shared patterns.

**Workflow Files and Their Responsibilities**

```mermaid
graph TB
    subgraph "Workflow Files"
        JS[".github/workflows/js.yml<br/>JavaScript/TypeScript"]
        PY[".github/workflows/python.yml<br/>Python"]
        PHP[".github/workflows/php.yml<br/>PHP"]
        CS[".github/workflows/cs.yml<br/>C#"]
        GO[".github/workflows/go-app.yml<br/>Go"]
        JAVA[".github/workflows/java.yml<br/>Java"]
    end
    
    subgraph "Common Stages"
        SETUP["Environment Setup<br/>(checkout, language runtime)"]
        INIT["init_actions.sh<br/>(determine changed files)"]
        TRANS["Transpilation<br/>(TS → target language)"]
        TEST["Testing<br/>(base, request, response)"]
        ARTIFACT["Artifact Upload<br/>(generated code + shared_env)"]
        COMMIT["Auto-commit<br/>(on master only)"]
    end
    
    subgraph "Parallel Execution"
        LIVE1["live-tests job<br/>(JS)"]
        LIVE2["live-tests job<br/>(Python)"]
        LIVE3["live-tests job<br/>(PHP)"]
        LIVE4["live-tests job<br/>(C#)"]
        LIVE5["live-tests job<br/>(Go)"]
        LIVE6["live-tests job<br/>(Java)"]
    end
    
    JS --> SETUP
    PY --> SETUP
    PHP --> SETUP
    CS --> SETUP
    GO --> SETUP
    JAVA --> SETUP
    
    SETUP --> INIT
    INIT --> TRANS
    TRANS --> TEST
    TEST --> ARTIFACT
    ARTIFACT --> COMMIT
    
    ARTIFACT --> LIVE1
    ARTIFACT --> LIVE2
    ARTIFACT --> LIVE3
    ARTIFACT --> LIVE4
    ARTIFACT --> LIVE5
    ARTIFACT --> LIVE6
```

**Sources:** [.github/workflows/js.yml:1-13](), [.github/workflows/python.yml:1-13](), [.github/workflows/php.yml:1-13](), [.github/workflows/cs.yml:1-13](), [.github/workflows/go-app.yml:1-8](), [.github/workflows/java.yml:1-12]()

---

## Workflow Triggers

All workflows share identical trigger configurations, ensuring consistent CI coverage across languages.

| Trigger Type | Branch | Purpose |
|-------------|---------|---------|
| `push` | `master`, `main` | Automatic builds on merge to main branch |
| `pull_request` | `master`, `main` | Pre-merge validation for all PRs |
| `workflow_dispatch` | Any | Manual workflow execution |

**Automated Commit Filtering**

Workflows include logic to prevent infinite recursion when CI auto-commits generated code:

```yaml
if: ${{ !startsWith(github.event.head_commit.message, 'Update changelog for') && !startsWith(github.event.head_commit.message, '[Automated changes]') && !contains(github.event.head_commit.message, 'Merge branch ''master'' of https://github.com/ccxt/ccxt') }}
```

This conditional at the job level ([.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24](), [.github/workflows/cs.yml:24](), [.github/workflows/go-app.yml:20](), [.github/workflows/java.yml:24]()) skips workflow execution when:
- Commit message starts with `Update changelog for` (from release process)
- Commit message starts with `[Automated changes]` (from CI auto-commits)
- Commit message contains a merge string from automated pulls

**Sources:** [.github/workflows/js.yml:7-12,24](), [.github/workflows/python.yml:7-12,24](), [.github/workflows/php.yml:7-12,24](), [.github/workflows/cs.yml:7-12,24](), [.github/workflows/go-app.yml:3-8,20](), [.github/workflows/java.yml:7-12,24]()

---

## Common Job Structure: Build and Live-Tests

Each workflow follows a two-job pattern that separates static validation from live API testing.

**Job Dependency Architecture**

```mermaid
graph LR
    subgraph "Job 1: build"
        TOKEN["Generate App token<br/>(actions/create-github-app-token)"]
        CHECKOUT["actions/checkout@v6"]
        RUNTIME["Setup Language Runtime"]
        NODE["actions/setup-node@v5"]
        DETERMINE["init_actions.sh"]
        TRANSPILE["Transpilation Steps"]
        TESTS["Static Tests:<br/>- Base tests<br/>- ID tests<br/>- Request tests<br/>- Response tests"]
        UPLOAD["Upload Artifacts:<br/>- Language files<br/>- shared_env.txt"]
        AUTOCOMMIT["Auto-commit to master<br/>(using App token)"]
    end
    
    subgraph "Job 2: live-tests"
        CHECKOUT2["actions/checkout@v5"]
        DOWNLOAD["Download Artifacts:<br/>- Language files<br/>- shared_env.txt"]
        LIVE["Live Exchange Tests"]
    end
    
    TOKEN --> CHECKOUT
    CHECKOUT --> RUNTIME
    RUNTIME --> NODE
    NODE --> DETERMINE
    DETERMINE --> TRANSPILE
    TRANSPILE --> TESTS
    TESTS --> UPLOAD
    UPLOAD --> AUTOCOMMIT
    
    UPLOAD -.->|needs: build| CHECKOUT2
    CHECKOUT2 --> DOWNLOAD
    DOWNLOAD --> LIVE
```

**Job Isolation and Artifact Passing**

The `build` job and `live-tests` job run on separate runner instances. The `live-tests` job declares a dependency via `needs: build` ([.github/workflows/cs.yml:192](), [.github/workflows/java.yml:183]()). Artifacts bridge the two jobs:

1. **Language-specific files**: Generated code uploaded by `build` job ([.github/workflows/js.yml:168-172](), [.github/workflows/python.yml:138-142](), [.github/workflows/php.yml:146-150](), [.github/workflows/cs.yml:135-144](), [.github/workflows/go-app.yml:161-168](), [.github/workflows/java.yml:127-135]())
2. **shared_env.txt**: Environment variables for test optimization ([.github/workflows/js.yml:162-166](), [.github/workflows/python.yml:130-134](), [.github/workflows/php.yml:140-144](), [.github/workflows/cs.yml:129-133](), [.github/workflows/go-app.yml:169-173](), [.github/workflows/java.yml:122-126]())

**Sources:** [.github/workflows/js.yml:22-198](), [.github/workflows/python.yml:22-187](), [.github/workflows/php.yml:22-198](), [.github/workflows/cs.yml:22-190](), [.github/workflows/go-app.yml:18-188](), [.github/workflows/java.yml:22-181]()

---

## Environment Variable Propagation System

CCXT's CI uses a custom mechanism to share environment variables between jobs, enabling intelligent test optimization across the build/live-tests boundary.

**shared_env.txt Generation and Restoration Flow**

```mermaid
graph TD
    subgraph "Build Job"
        INIT["init_actions.sh"]
        ANALYZE["Analyzes git diff<br/>Sets GitHub env vars:<br/>- important_modified<br/>- rest_files<br/>- ws_files"]
        WRITE["Writes to shared_env.txt"]
        UPLOAD_ENV["actions/upload-artifact@v4<br/>name: shared_env"]
    end
    
    subgraph "Live-Tests Job"
        DOWNLOAD_ENV["actions/download-artifact@v4<br/>name: shared_env"]
        CONDITIONAL["Conditionals use env vars:<br/>if: env.important_modified == 'true'"]
    end
    
    INIT --> ANALYZE
    ANALYZE --> WRITE
    WRITE --> UPLOAD_ENV
    
    UPLOAD_ENV -.->|Artifact transfer| DOWNLOAD_ENV
    DOWNLOAD_ENV --> CONDITIONAL
```

**Environment Variables**

| Variable | Type | Purpose |
|----------|------|---------|
| `important_modified` | Boolean string | `true` if core files changed; `false` if only specific exchanges modified |
| `rest_files` | Space-separated list | Exchange names modified in `ts/src/*.ts` |
| `ws_files` | Space-separated list | Exchange names modified in `ts/src/pro/*.ts` |
| `prediction_modified`| Boolean string | `true` if files in `ts/src/prediction/` changed |

These variables drive conditional test execution throughout workflows using syntax like:
- `if: env.important_modified == 'true'` - Run full test suite ([.github/workflows/js.yml:88](), [.github/workflows/python.yml:65]())
- `if: env.important_modified == 'false'` - Run targeted tests only ([.github/workflows/js.yml:94](), [.github/workflows/python.yml:68]())

**Sources:** [.github/workflows/js.yml:70,75-78,162-166](), [.github/workflows/python.yml:61,65,130-134](), [.github/workflows/php.yml:69,73,140-144](), [.github/workflows/cs.yml:56,60,129-133](), [.github/workflows/go-app.yml:44,52,169-173](), [.github/workflows/java.yml:58,62,122-126]()

---

## Intelligent Test Optimization

CCXT's workflows implement sophisticated logic to minimize CI resource usage by running only necessary tests based on changed files.

**Change Detection and Test Scope Determination**

The `build/utils/init_actions.sh` script ([.github/workflows/js.yml:70](), [.github/workflows/python.yml:61](), [.github/workflows/php.yml:69](), [.github/workflows/cs.yml:56](), [.github/workflows/go-app.yml:44](), [.github/workflows/java.yml:58]()) analyzes the git diff to determine what changed.

- **Important files** (triggers full tests): Changes to `ts/src/base/`, `build/`, or other core infrastructure.
- **Specific exchanges** (triggers targeted tests): Changes only to individual exchange files like `ts/src/binance.ts`.

**Conditional Execution Patterns**

Targeted transpilation for specific exchanges in Python:
```yaml
- name: Transpile to Python (specific)
  if: env.important_modified == 'false'
  run: |
    cleaned_rest_files=$(echo ${{ env.rest_files }} | tr -s ' ')
    for exchange in $cleaned_rest_files; do
      npm run transpileRest --python $exchange
    done
```

**Sources:** [.github/workflows/python.yml:67-77](), [.github/workflows/cs.yml:62-72](), [.github/workflows/go-app.yml:54-85](), [.github/workflows/java.yml:64-74]()

---

## Auto-Commit Mechanism Overview

On the `master` branch, workflows automatically commit generated code back to the repository. This uses a GitHub App token for authorization.

**Auto-Commit Workflow Integration**

```mermaid
graph LR
    subgraph "Checkout with Token"
        APP_TOKEN["actions/create-github-app-token@v3"]
        CHECKOUT["actions/checkout@v6<br/>token: steps.app-token.outputs.token"]
    end
    
    subgraph "Auto-Commit (master only)"
        CONFIG["git config user.name/email<br/>app-slug[bot]"]
        ADD["git add <lang-dir>/"]
        COMMIT["git commit -m '[Automated changes] <LANG> files'"]
        PUSH["git push origin HEAD:master<br/>(with retry loop)"]
    end
    
    APP_TOKEN --> CHECKOUT
    CHECKOUT --> CONFIG
    CONFIG --> ADD
    ADD --> COMMIT
    COMMIT --> PUSH
```

**App Token and User Identification**

Workflows generate a token via `actions/create-github-app-token@v3` ([.github/workflows/js.yml:40-47](), [.github/workflows/python.yml:27-34]()) and fetch the bot's user ID via `curl` to set the correct git email ([.github/workflows/js.yml:173-182](), [.github/workflows/python.yml:143-152]()).

**Push Retry Logic**

Because multiple parallel workflows push back to master, they implement a retry loop with rebasing to handle concurrent updates ([.github/workflows/js.yml:195-206](), [.github/workflows/python.yml:178-187](), [.github/workflows/php.yml:184-193](), [.github/workflows/cs.yml:178-187](), [.github/workflows/go-app.yml:191-200](), [.github/workflows/java.yml:170-179]()).

**Sources:** [.github/workflows/js.yml:40-47,173-206](), [.github/workflows/python.yml:27-34,143-187](), [.github/workflows/php.yml:33-40,152-193](), [.github/workflows/cs.yml:27-34,145-187](), [.github/workflows/go-app.yml:23-30,175-200](), [.github/workflows/java.yml:27-34,137-179]()

---

## Language-Specific Runtime Configuration

| Language | Setup Action | Version |
|----------|--------------|---------|
| JavaScript | `actions/setup-node@v5` | 22 ([.github/workflows/js.yml:60-62]()) |
| Python | `actions/setup-python@v6` | 3.12 ([.github/workflows/python.yml:47-50]()) |
| PHP | `shivammathur/setup-php@v2` | 8.5 ([.github/workflows/php.yml:53-60]()) |
| C# | `actions/setup-dotnet@v5` | 10.0.302 ([.github/workflows/cs.yml:47-49]()) |
| Go | `go mod download` | (Uses runner version) ([.github/workflows/go-app.yml:36-38]()) |
| Java | `actions/setup-java@v5` | 21 (Temurin) ([.github/workflows/java.yml:50-54]()) |

**Sources:** [.github/workflows/js.yml:60-62](), [.github/workflows/python.yml:47-50](), [.github/workflows/php.yml:53-60](), [.github/workflows/cs.yml:47-49](), [.github/workflows/go-app.yml:36-38](), [.github/workflows/java.yml:50-54]()

---

## Documentation and Release Workflows

### Fumadocs Deployment

The `Deploy Fumadocs` workflow ([.github/workflows/docs-fumadocs.yml:1]()) builds a containerized Next.js site. It converts `wiki/*.md` files to Fumadocs content using `build/wiki-to-fumadocs.ts` ([.github/workflows/docs-fumadocs.yml:107-108]()) and mirrors the content to the `ccxt.wiki` repo ([.github/workflows/docs-fumadocs.yml:47-83]()).

### Release Workflow

The `Release workflow` ([.github/workflows/release.yml:1]()) is a manual process (`workflow_dispatch`) that:
1. Runs a full battery of static tests across all languages ([.github/workflows/release.yml:78-95]()).
2. Bumps the version using `build/smart-bump.sh` ([.github/workflows/release.yml:96-103]()).
3. Creates GitHub releases and tags for both the main repo and Go sub-module ([.github/workflows/release.yml:177-184]()).
4. Publishes packages to PyPI ([.github/workflows/release.yml:185-191]()) and other registries.

**Sources:** [.github/workflows/docs-fumadocs.yml:1-108](), [.github/workflows/release.yml:1-191]()

---

# Page: Language-Specific CI Workflows

# Language-Specific CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the parallel GitHub Actions workflows that handle building, testing, and deployment of CCXT's multi-language codebase. Each workflow ([.github/workflows/js.yml](), [.github/workflows/python.yml](), [.github/workflows/php.yml](), [.github/workflows/cs.yml](), [.github/workflows/go-app.yml](), [.github/workflows/java.yml]()) follows a similar pattern but includes language-specific tooling, validation steps, and optimization strategies.

For information about the overall CI/CD architecture and how these workflows coordinate, see [GitHub Actions Workflow Architecture](11.1). For details on the release process that deploys artifacts from these workflows, see [Release Workflow](11.4). For the build system that generates the transpiled code, see [Transpilation Pipeline](9.2).

---

## Workflow Architecture Overview

All language workflows follow a standard execution model: a `build` job that transpiles and validates code, followed by a `live-tests` job that runs integration tests against actual exchange APIs. The workflows communicate through GitHub Actions artifacts.

### CI Workflow Entity Mapping

The following diagram bridges the natural language concepts of the CI system to the specific files and jobs defined in the codebase.

```mermaid
graph TD
    subgraph "CI Orchestration (YAML)"
        JS_W["js.yml"]
        PY_W["python.yml"]
        PHP_W["php.yml"]
        CS_W["cs.yml"]
        GO_W["go-app.yml"]
        JAVA_W["java.yml"]
    end
    
    subgraph "Transpilation & Build Entities"
        INIT_SCRIPT["init_actions.sh"]
        GO_TRANS["goTranspiler.ts"]
        GRANULAR_GO["granular-go-build.ts"]
        JAVA_SINGLE["transpileJavaSingle"]
        PY_FAST["force-transpile-fast-py"]
    end
    
    subgraph "Testing Entities"
        BASE_REST["test-base-rest-*"]
        REQ_TEST["request-*"]
        RES_TEST["response-*"]
        ID_TEST["id-tests-*"]
        SIMUL_RUNNER["run-tests-simul.sh"]
    end

    JS_W --> INIT_SCRIPT
    PY_W --> PY_FAST
    GO_W --> GO_TRANS
    GO_W --> GRANULAR_GO
    JAVA_W --> JAVA_SINGLE
    
    INIT_SCRIPT -.->|determines| REQ_TEST
    SIMUL_RUNNER -.->|executes| BASE_REST
```

**Sources:** [.github/workflows/js.yml:1-190](), [.github/workflows/python.yml:1-195](), [.github/workflows/php.yml:1-173](), [.github/workflows/cs.yml:1-154](), [.github/workflows/go-app.yml:1-207](), [.github/workflows/java.yml:1-182]()

---

## Common Workflow Pattern

All workflows implement a fundamental execution pattern with minor language-specific variations. This standardization ensures consistent behavior across the codebase.

### Workflow Triggers

Each workflow defines three trigger types:

| Trigger | Purpose | Configuration |
|---------|---------|---------------|
| `workflow_dispatch` | Manual execution via GitHub UI | No parameters |
| `push` | Automatic on push to `master` or `main` | Includes auto-commit step |
| `pull_request` | Validation for PRs targeting `master` or `main` | Skips auto-commit step |

**Sources:** [.github/workflows/js.yml:8-12](), [.github/workflows/python.yml:8-12](), [.github/workflows/php.yml:8-12](), [.github/workflows/cs.yml:8-12](), [.github/workflows/go-app.yml:4-8](), [.github/workflows/java.yml:8-12]()

### Commit Message Filtering

All workflows skip execution for automated commits to prevent infinite loops. The logic is applied at the job level:

```yaml
if: ${{ !startsWith(github.event.head_commit.message, 'Update changelog for') && !startsWith(github.event.head_commit.message, '[Automated changes]') && !contains(github.event.head_commit.message, 'Merge branch ''master'' of https://github.com/ccxt/ccxt') }}
```

**Sources:** [.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24](), [.github/workflows/cs.yml:24](), [.github/workflows/go-app.yml:20](), [.github/workflows/java.yml:24]()

### Modified Files Detection

The `init_actions.sh` script analyzes git diffs to determine test scope:

```mermaid
graph TD
    INIT["build/utils/init_actions.sh"]
    DIFF["git diff --name-only HEAD^1 HEAD"]
    IMPORTANT{"Important files<br/>modified?"}
    
    ENV_REST["env.rest_files"]
    ENV_WS["env.ws_files"]
    ENV_IMPORTANT["env.important_modified"]
    
    INIT --> DIFF
    DIFF --> IMPORTANT
    
    IMPORTANT -->|"Yes"| ENV_IMPORTANT
    ENV_IMPORTANT --> FULL["Set to 'true'"]
    
    IMPORTANT -->|"No"| EXTRACT["Extract REST/WS exchanges"]
    EXTRACT --> ENV_REST
    EXTRACT --> ENV_WS
    EXTRACT --> SPECIFIC["Set important_modified to 'false'"]
```

**Sources:** [.github/workflows/js.yml:70](), [.github/workflows/python.yml:61](), [.github/workflows/php.yml:69](), [.github/workflows/cs.yml:56](), [.github/workflows/go-app.yml:44](), [.github/workflows/java.yml:58]()

---

## JavaScript Workflow (js.yml)

The JavaScript workflow is unique because TypeScript is the source language. It handles the generation of the `js/` directory, documentation, and wiki updates.

### JavaScript-Specific Features

- **Wiki Mirroring**: On master pushes, it mirrors `wiki/*.md` to the `ccxt.wiki` repository via the `mirror-wiki` job (or historically within `js.yml` pushback).
- **Documentation**: Builds JS docs using `npm run build-docs` [ .github/workflows/js.yml:92 ]().
- **Entry Point Check**: Runs `check_entry_point_imports.sh` to ensure internal exports are correct [ .github/workflows/js.yml:72 ]().

**Sources:** [.github/workflows/js.yml:71-107]()

---

## Python Workflow (python.yml)

The Python workflow handles both synchronous and asynchronous implementations and includes Windows-specific testing.

### Python-Specific Features

- **Ruff Linting**: Validates Python syntax using `npm run check-python-syntax` [ .github/workflows/python.yml:82 ]().
- **Dual Testing**: For isolated changes, it runs both sync and async request tests [ .github/workflows/python.yml:100-101 ]().
- **Windows Runner**: Includes a `windows-2022` job that runs on master branch to ensure cross-platform compatibility [ .github/workflows/python.yml:189 ]().

**Sources:** [.github/workflows/python.yml:81-113]()

---

## PHP Workflow (php.yml)

The PHP workflow manages Composer dependencies and validates transpiled PHP code.

### PHP-Specific Features

- **PECL Extensions**: Sets up PHP with specific `zend.assertions` and `display_errors` settings [ .github/workflows/php.yml:58-60 ]().
- **Style Checking**: Runs `npm run check-php-style` in addition to syntax checks [ .github/workflows/php.yml:91-92 ]().
- **Async/Sync Requests**: Executes both `request-php-sync` and `request-php-async` for specific exchange changes [ .github/workflows/php.yml:110-111 ]().

**Sources:** [.github/workflows/php.yml:53-92]()

---

## C# Workflow (cs.yml)

The C# workflow uses the .NET SDK to compile the generated project, providing a strong validation of the transpiler's output.

### C#-Specific Features

- **SDK Version**: Targets .NET `10.0.302` [ .github/workflows/cs.yml:49 ]().
- **Project Compilation**: Runs `npm run buildCS` which triggers a full `dotnet build` [ .github/workflows/cs.yml:77 ]().
- **Granular Transpilation**: Uses `transpileCsSingle` with a `--ws` flag for WebSocket exchanges [ .github/workflows/cs.yml:71 ]().

**Sources:** [.github/workflows/cs.yml:47-77]()

---

## Go Workflow (go-app.yml)

The Go workflow uses a specialized transpiler and requires binary cleanup before committing back to the repository.

### Go-Specific Features

- **Transpiler**: Uses `tsx build/goTranspiler.ts` for full builds [ .github/workflows/go-app.yml:53 ]().
- **Granular Build**: Uses `tsx build/granular-go-build.ts` for specific file changes [ .github/workflows/go-app.yml:85 ]().
- **Unit Tests**: Executes native `go test` for v4 core logic [ .github/workflows/go-app.yml:99 ]().
- **Binary Cleanup**: The workflow excludes binaries from the upload artifact using negation patterns `!go/main` [ .github/workflows/go-app.yml:167 ]().

**Sources:** [.github/workflows/go-app.yml:47-106]()

---

## Java Workflow (java.yml)

The Java workflow uses Gradle to build the transpiled Java source code and run a comprehensive test suite.

### Java-Specific Features

- **JDK Setup**: Uses `temurin` distribution, Java version `21` [ .github/workflows/java.yml:53-54 ]().
- **Gradle Build**: Runs `npm run buildJava` which invokes Gradle tasks [ .github/workflows/java.yml:79 ]().
- **Specific Test Runner**: Uses Gradle directly to run tests for specific exchanges: `./java/gradlew -p java :tests:run --args="--requestTests $exchange"` [ .github/workflows/java.yml:94 ]().
- **Timeout Margins**: The `live-tests` job has an extended timeout of 60 minutes due to the resource-intensive nature of concurrent JVMs [ .github/workflows/java.yml:190 ]().

**Sources:** [.github/workflows/java.yml:50-105](), [.github/workflows/java.yml:190]()

---

## Release and Post-Release Workflows

The CI system includes specialized workflows for publishing packages and updating community channels.

### Release Workflow (`release.yml`)
This manual workflow (`workflow_dispatch`) coordinates the multi-registry deployment:
1. **Smart Bump**: Executes `build/smart-bump.sh` to determine the next version [ .github/workflows/release.yml:99 ]().
2. **Multi-Tagging**: Creates both standard version tags and Go-specific tags (e.g., `go/4.x.x`) [ .github/workflows/release.yml:177-181 ]().
3. **Deployment**: Publishes to PyPI using `pypa/gh-action-pypi-publish` [ .github/workflows/release.yml:188 ]().

### Post-Release Workflow (`post-release.yml`)
Triggered after the Release workflow succeeds:
1. **Changelog Pushback**: Uses `rhysd/changelog-from-release` to update `CHANGELOG.md` [ .github/workflows/post-release.yml:32 ]().
2. **Announcements**: Runs `release-announcement.ts` to notify Telegram and Discord [ .github/workflows/post-release.yml:45 ]().

**Sources:** [.github/workflows/release.yml:96-188](), [.github/workflows/post-release.yml:1-45]()

---

## Artifact and Auto-Commit System

The workflows utilize a robust artifact system to share environment states and transpiled files.

### Shared Environment (`shared_env.txt`)
The `init_actions.sh` script writes state to `shared_env.txt`, which is uploaded as an artifact named `shared_env` [ .github/workflows/js.yml:165 ](). This allows the `live-tests` job to know exactly which exchanges to test without re-running the diff logic.

### Auto-Commit Mechanism
For pushes to the master branch, the CI acts as a developer by committing transpiled code.

```mermaid
graph LR
    subgraph "Git Pushback Process"
        TOKEN["app-token"]
        CONFIG["git config user.name"]
        ADD["git add {lang}/"]
        REBASE["git rebase --autostash"]
        PUSH["git push origin HEAD:master"]
    end
    
    TOKEN --> CONFIG
    CONFIG --> ADD
    ADD --> REBASE
    REBASE --> PUSH
```

The system uses a retry loop (5 attempts) with random sleep intervals to handle race conditions where the master branch moves during the CI run [ .github/workflows/js.yml:195-202 ]().

**Sources:** [.github/workflows/js.yml:184-205](), [.github/workflows/release.yml:138-152]()

---

# Page: Automated Code Commits

# Automated Code Commits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



This page documents the automated commit mechanism used by CCXT's CI workflows to push transpiled code back to the master branch. After successful transpilation and testing, GitHub Actions workflows automatically commit generated artifacts (JavaScript, Python, PHP, C#, Go, and Java files) to the repository, creating a feedback loop where TypeScript changes trigger artifact regeneration.

For general CI workflow architecture, see [GitHub Actions Workflow Architecture](). For language-specific workflow details, see [Language-Specific CI Workflows](). For release-related commits, see [Release Workflow]().

---

## Overview

CCXT's build system operates on the principle that TypeScript is the single source of truth, stored in `ts/src/`. All other language implementations are generated artifacts. To keep these artifacts synchronized with the source, CI workflows automatically commit transpiled files back to the repository whenever changes are pushed to the master branch.

This creates a continuous integration loop:
1. Developer pushes TypeScript changes to master.
2. CI workflows transpile to all target languages (Python, PHP, C#, Go, Java).
3. CI workflows commit generated files back to master.
4. Commit message prefix prevents re-triggering of workflows (infinite loop prevention).

**Key Principle**: Only the master branch receives automated commits. Pull requests do not trigger auto-commits, ensuring clean PR diffs that show only developer-authored changes.

---

## Workflow Auto-Commit Architecture

The following diagram illustrates how the system transitions from natural language intent ("Commit these changes") to specific code entities and Git commands.

```mermaid
graph TD
    DevPush["Developer Push to Master<br/>(TypeScript changes)"]
    Trigger["Workflow Trigger<br/>(js.yml, python.yml, php.yml, cs.yml, go-app.yml, java.yml)"]
    CheckBranch{"Branch == master?"}
    Transpile["Transpilation Phase<br/>(e.g., tsx build/goTranspiler.ts)"]
    Test["Testing Phase<br/>(e.g., npm run request-js)"]
    
    subgraph "Git Pushback Logic"
        AppToken["Generate App Token<br/>(actions/create-github-app-token)"]
        GitConfig["git config user.name<br/>'[bot]'"]
        GitAdd["git add (language-specific paths)"]
        CheckChanges{"git diff --cached --quiet"}
        GitCommit["git commit -m '[Automated changes] ...'"]
        RetryLoop["Retry Loop (1-5 attempts)<br/>git rebase --autostash"]
        GitPush["git push origin HEAD:master"]
    end
    
    DevPush --> Trigger
    Trigger --> CheckBranch
    CheckBranch -->|Yes| Transpile
    CheckBranch -->|No (PR)| Transpile
    Transpile --> Test
    Test --> CheckBranch
    CheckBranch -->|Yes| AppToken
    AppToken --> GitConfig
    GitConfig --> GitAdd
    GitAdd --> CheckChanges
    CheckChanges -->|Modified| GitCommit
    GitCommit --> RetryLoop
    RetryLoop --> GitPush
    GitPush --> NextTrigger["Next Workflow Trigger"]
    NextTrigger -.->|"[Automated changes] prefix"| SkipFilter["Workflow Skipped"]
```

**Diagram: Automated Commit Flow in CI Workflows**

Sources: [.github/workflows/js.yml:184-217](), [.github/workflows/python.yml:154-187](), [.github/workflows/php.yml:163-196](), [.github/workflows/cs.yml:156-189](), [.github/workflows/go-app.yml:211-244](), [.github/workflows/java.yml:148-181]()

---

## Commit Triggering Conditions

### Branch Filtering

Auto-commits only occur when the workflow runs on the master branch. This is enforced through conditional execution:

```yaml
if: github.ref == 'refs/heads/master'
```

Workflows use a GitHub App token for authentication when running on master to ensure they have permissions to push back to protected branches.

Sources: [.github/workflows/js.yml:41-47](), [.github/workflows/python.yml:28-34](), [.github/workflows/php.yml:34-40](), [.github/workflows/cs.yml:28-34](), [.github/workflows/go-app.yml:24-30](), [.github/workflows/java.yml:28-34]()

### Commit Message Filtering (Infinite Loop Prevention)

To prevent an infinite loop where an automated commit triggers another CI run, CCXT uses strict message filtering at the job level.

| Commit Message Pattern | Reason |
|------------------------|--------|
| `[Automated changes]` | Prevents infinite loop from auto-commits. |
| `Update changelog for` | Prevents redundant runs during release pushbacks. |
| `Merge branch 'master'` | Prevents duplicate runs on merge commits. |

The filtering is implemented at the `jobs.<job_id>.if` level:

```yaml
if: ${{ !startsWith(github.event.head_commit.message, 'Update changelog for') && !startsWith(github.event.head_commit.message, '[Automated changes]') && !contains(github.event.head_commit.message, 'Merge branch ''master'' of https://github.com/ccxt/ccxt') }}
```

Sources: [.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24](), [.github/workflows/cs.yml:24](), [.github/workflows/go-app.yml:20](), [.github/workflows/java.yml:24]()

---

## Git Configuration and Identity

### Identity Configuration
Workflows use the `app-slug[bot]` identity generated via the `actions/create-github-app-token` step. This ensures automated commits are clearly identifiable.

```bash
git config user.name "${{ steps.app-token.outputs.app-slug }}[bot]"
git config user.email "${{ steps.app-user.outputs.id }}+${{ steps.app-token.outputs.app-slug }}[bot]@users.noreply.github.com"
```

Sources: [.github/workflows/js.yml:189-190](), [.github/workflows/python.yml:159-160](), [.github/workflows/php.yml:168-169]()

### Remote URL Authentication
The workflow sets the remote URL to use the temporary GitHub App token:

```bash
git remote set-url origin "https://x-access-token:${APP_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
```

Sources: [.github/workflows/js.yml:192-193](), [.github/workflows/python.yml:162-163](), [.github/workflows/php.yml:171-172]()

---

## Language-Specific Commit Patterns

Each language workflow is responsible for staging only its relevant generated files.

| Workflow | Staged Files/Directories | Sources |
|----------|--------------------------|---------|
| `js.yml` | `js/`, `dist/`, `wiki/`, `README.md`, `ts/ccxt.ts`, `examples/` | [.github/workflows/js.yml:197-203]() |
| `python.yml` | `python/`, `examples/py` | [.github/workflows/python.yml:167]() |
| `php.yml` | `php/`, `examples/php` | [.github/workflows/php.yml:176]() |
| `cs.yml` | `cs/` | [.github/workflows/cs.yml:169]() |
| `go-app.yml` | `go/` (excluding `go/main`) | [.github/workflows/go-app.yml:224]() |
| `java.yml` | `java/` | [.github/workflows/java.yml:161]() |

### The Wiki Pushback
The JavaScript workflow (`js.yml`) is uniquely responsible for committing changes to the `wiki/` directory and the root `README.md`. Other workflows explicitly reset these files if they were modified by the environment:

```bash
git checkout HEAD README.md wiki  # only JS does wiki pushback
```

Sources: [.github/workflows/python.yml:165](), [.github/workflows/php.yml:174](), [.github/workflows/cs.yml:167]()

---

## Conflict Resolution: The Retry Pattern

Because multiple language workflows (JS, Python, PHP, etc.) run in parallel and attempt to push to the same `master` branch, race conditions are frequent. CCXT uses a robust retry mechanism with `git rebase --autostash` to handle this.

```bash
for attempt in 1 2 3 4 5; do
  git fetch origin master
  git rebase --autostash origin/master
  if git push origin HEAD:master; then
    echo "pushed on attempt ${attempt}"
    exit 0
  fi
  echo "master moved, retrying (${attempt})..."
  sleep $(( (RANDOM % 5) + 2 ))
done
```

This logic ensures that if the Python workflow finishes while the JS workflow is pushing, the JS workflow will fetch the Python changes, rebase its own JS artifacts on top, and retry the push.

Sources: [.github/workflows/js.yml:208-217](), [.github/workflows/python.yml:178-187](), [.github/workflows/php.yml:187-196](), [.github/workflows/cs.yml:178-187]()

---

## Release-Time Commits

The `release.yml` workflow performs a specialized version of automated commits. Unlike the per-language CI, the release workflow:
1. Calculates a new version using `build/smart-bump.sh`. [.github/workflows/release.yml:99]()
2. Commits all files with a versioned message: `[Automated changes] ${COMMIT_MESSAGE}`. [.github/workflows/release.yml:133]()
3. Creates and pushes Git tags for Go (`go/${VERSION}`) and the main repository (`${VERSION}`). [.github/workflows/release.yml:177-181]()

### Post-Release Changelog Pushback
After a successful release, the `post-release.yml` workflow triggers to update the `CHANGELOG.md` using the `rhysd/changelog-from-release` action. This ensures the history is updated with the contents of the GitHub Release notes.

Sources: [.github/workflows/post-release.yml:1-35]()

---

# Page: Release Workflow

# Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



This document describes the CCXT release process, which is manually triggered through GitHub Actions. The workflow handles version bumping, building, testing, multi-language deployment, and changelog generation. For information about continuous integration workflows, see page 11.1. For details about individual package registries, see page 11.5.

The CCXT release workflow is designed to:
- Maintain consistent version numbers across all language implementations (JavaScript, Python, PHP, C#, Go, Java).
- Execute comprehensive testing before deployment.
- Deploy simultaneously to npm, PyPI, NuGet, Maven Central, and Go modules.
- Create tagged GitHub releases with automated release notes.
- Update the changelog automatically after successful releases.

**Sources:** [.github/workflows/release.yml:1-173](), [CHANGELOG.md:1-52]()

## Release Trigger and Authorization

The release workflow is manually triggered through GitHub's web interface using `workflow_dispatch`. Only authorized maintainers can initiate releases.

**Manual Trigger via workflow_dispatch**

```mermaid
graph LR
    subgraph "Trigger"
        UI["GitHub Actions UI"]
        Dispatch["workflow_dispatch event"]
    end
    
    subgraph "Authorization Check"
        RefCheck["github.ref == 'refs/heads/master'"]
        ActorCheck["github.actor in ['kroitor', 'frosty00', 'carlosmiei']"]
    end
    
    subgraph "Execution"
        ProdEnv["environment: Prod"]
        Workflow["release.yml workflow"]
    end
    
    UI --> Dispatch
    Dispatch --> RefCheck
    RefCheck --> ActorCheck
    ActorCheck --> ProdEnv
    ProdEnv --> Workflow
```

The workflow includes authorization guards at [.github/workflows/release.yml:19-20]():

```yaml
environment: Prod
if: github.ref == 'refs/heads/master' && contains(fromJSON('["kroitor", "frosty00", "carlosmiei"]'), github.actor)
```

This ensures that:
1. Releases can only be triggered from the `master` branch.
2. Only specific maintainers (`kroitor`, `frosty00`, `carlosmiei`) can execute releases.
3. The workflow requires approval from the `Prod` environment.

**Sources:** [.github/workflows/release.yml:1-20]()

## Version Number Management

CCXT maintains a single version number synchronized across all language implementations. The version follows semantic versioning and is determined using an intelligent version bump script.

**Version Bump via smart-bump.sh**

```mermaid
graph TB
    subgraph "Version Determination"
        SmartBump["build/smart-bump.sh"]
        NPMVersion["npm version command"]
        NewVersion["NEW_VERSION output"]
    end
    
    subgraph "Version Propagation"
        VSS["npm run vss"]
        VersionExport["npm run export-exchanges"]
    end
    
    SmartBump --> NewVersion
    NewVersion --> NPMVersion
    NPMVersion --> VSS
    NPMVersion --> VersionExport
```

The version bump process at [.github/workflows/release.yml:96-103]():

```yaml
- name: Set new Version
  run: |
    npm config set git-tag-version=false
    NEW_VERSION=$(./build/smart-bump.sh)
    NPM_VERSION=$(npm version "$NEW_VERSION")
    echo "NPM_VERSION=$NPM_VERSION" >> $GITHUB_ENV
    COMMIT_MESSAGE=${NPM_VERSION:1}
    echo "COMMIT_MESSAGE=$COMMIT_MESSAGE" >> $GITHUB_ENV
```

The `smart-bump.sh` script determines the appropriate version increment based on changes in the codebase. After version increment, synchronization commands propagate the version to all implementations at [.github/workflows/release.yml:104-105]():

```yaml
- name: vss
  run: npm run vss
```

**Sources:** [.github/workflows/release.yml:96-105](), [CHANGELOG.md:1-2]()

## Build and Test Phase

Before deployment, the release workflow executes a comprehensive build and test sequence to ensure code quality across all languages.

**Build and Test Steps**

```mermaid
graph TB
    subgraph "Environment Setup"
        SetupPHP["shivammathur/setup-php@v2"]
        SetupPython["actions/setup-python@v6"]
        SetupDotnet["actions/setup-dotnet@v5"]
        SetupJava["actions/setup-java@v5"]
    end
    
    subgraph "Build Phase"
        ExportExchanges["npm run export-exchanges"]
        ForceBuild["npm run force-build"]
    end
    
    subgraph "Test Suite"
        BaseTestsRest["npm run test-base-rest"]
        BaseTestsWs["npm run test-base-ws"]
        IdTests["npm run id-tests"]
        RequestTests["npm run request-tests"]
        ResponseTests["npm run response-tests"]
        FreshnessTest["npm run test-freshness"]
    end
    
    SetupPHP --> ExportExchanges
    SetupPython --> ExportExchanges
    SetupDotnet --> ExportExchanges
    SetupJava --> ExportExchanges
    ExportExchanges --> ForceBuild
    ForceBuild --> BaseTestsRest
    BaseTestsRest --> BaseTestsWs
    BaseTestsWs --> IdTests
    IdTests --> RequestTests
    RequestTests --> ResponseTests
    ResponseTests --> FreshnessTest
```

The workflow sets up multiple language runtimes at [.github/workflows/release.yml:41-65]():

- **PHP**: Version `8.5` with `zend.assertions=1`.
- **Python**: Version `3.12`.
- **.NET**: Version `10.0.x`.
- **Java**: Distribution `temurin`, version `21`.

The comprehensive test suite at [.github/workflows/release.yml:78-95]() includes:

| Test Type | Command | Purpose |
|-----------|---------|---------|
| Base REST | `npm run test-base-rest` | Tests base Exchange class REST functionality |
| Base WebSocket | `npm run test-base-ws` | Tests base Exchange class WebSocket functionality |
| ID Tests | `npm run id-tests` | Validates exchange ID consistency |
| Request Tests | `npm run request-tests` | Validates HTTP request formatting |
| Response Tests | `npm run response-tests` | Validates response parsing |
| Freshness Test | `npm run test-freshness` | Checks for outdated build artifacts |

**Sources:** [.github/workflows/release.yml:41-95]()

## Release Workflow Sequence

The release workflow orchestrates Git operations, tag creation, and multi-registry deployment.

**Git Operations and Tagging**

CCXT creates separate tags for the Go module and the main repository to support Go's versioning requirements. The workflow uses a retry loop for pushing to `master` to handle concurrent changes during the build process at [.github/workflows/release.yml:137-152]().

Tags are created for both the standard version and the Go-specific version at [.github/workflows/release.yml:177-181]():

```yaml
git tag -a "go/${VERSION}" -m "${COMMIT_MESSAGE}"
push_tag "go/${VERSION}"

git tag -a "${VERSION}" -m "${COMMIT_MESSAGE}"
push_tag "${VERSION}"
```

**Multi-Registry Deployment**

The workflow deploys to major registries:

1.  **PyPI (Python)**: Builds distributions and uses `pypa/gh-action-pypi-publish@release/v1` at [.github/workflows/release.yml:185-191]().
2.  **NuGet (C#)**: Executes `./cs/deploy.sh` using OIDC at [.github/workflows/release.yml:199-202]().
3.  **npm (JS/TS)**: Executes `npm publish --provenance` at [.github/workflows/release.yml:203-210]().
4.  **Maven Central (Java)**: Executes `npm run publishJava` at [.github/workflows/release.yml:211-218]().
5.  **Go Proxy**: Pokes `proxy.golang.org` to index the new version at [.github/workflows/release.yml:219-225]().

**Sources:** [.github/workflows/release.yml:137-225]()

## JavaScript-Only Release Workflow

For urgent updates that only affect the JavaScript/TypeScript implementation, a specialized workflow `release-js-only.yml` is used.

**JS-Only Release Sequence**

```mermaid
sequenceDiagram
    participant Maintainer
    participant GHA as GitHub Actions
    participant NPM as npm Registry
    
    Maintainer->>GHA: workflow_dispatch
    GHA->>GHA: Setup Node.js 24
    GHA->>GHA: npm ci
    GHA->>GHA: npm run pre-transpile-js
    GHA->>GHA: npm run tsBuild
    GHA->>NPM: npm publish --provenance
```

This workflow is also restricted to authorized maintainers and only runs on the `master` branch at [.github/workflows/release-js-only.yml:19](). It skips full multi-language builds to provide a faster path for JS fixes.

**Sources:** [.github/workflows/release-js-only.yml:1-53]()

## Post-Release Automation

After a successful release, a separate workflow `post-release.yml` is triggered to update the project changelog and notify the community.

**Post-Release Actions**

1.  **Changelog Update**: Uses `rhysd/changelog-from-release/action@v3` to append the latest release notes to `CHANGELOG.md` at [.github/workflows/post-release.yml:32-35]().
2.  **Announcements**: Executes `build/utils/release-announcement.ts` to post the release summary to Telegram and Discord at [.github/workflows/post-release.yml:40-45]().

**Sources:** [.github/workflows/post-release.yml:1-45](), [CHANGELOG.md:1-10]()

---

# Page: Package Deployment Targets

# Package Deployment Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



This page documents the package registries and distribution channels where CCXT is deployed, the package structure for each target platform, and the automation mechanisms required for deployment. CCXT follows a multi-registry distribution model to ensure the library is available natively in all supported languages.

## Deployment Targets Overview

CCXT is deployed to multiple package registries simultaneously during the manual release process. Each deployment target serves a specific language implementation:

| Target | Language | Registry URL | Package Name | Deploy Mechanism |
|--------|----------|--------------|--------------|------------------|
| **NPM** | JavaScript/TypeScript | https://registry.npmjs.com | `ccxt` | GitHub Action `npm-publish` |
| **PyPI** | Python | https://pypi.org | `ccxt` | `python -m build` & `gh-action-pypi-publish` |
| **NuGet** | C# | https://www.nuget.org | `ccxt` | `dotnet nuget push` |
| **Packagist** | PHP | https://packagist.org | `ccxt/ccxt` | Auto-sync from GitHub tags |
| **Go Packages** | Go | https://pkg.go.dev | github.com/ccxt/ccxt/go/v4 | Proxy indexing via `go list` |
| **Maven Central** | Java | https://central.sonatype.com | `io.github.ccxt:ccxt` | Gradle `:lib:publishToMavenCentral` |

**Sources:** [.github/workflows/release.yml:185-212](), [package.json:2-5](), [package.json:51]()

## Deployment Architecture

The deployment process is a multi-stage pipeline triggered manually. It ensures code consistency across all languages by running a comprehensive suite of static and base tests before pushing to public registries.

**Manual Release Workflow Architecture**

```mermaid
graph TB
    subgraph "Trigger"
        ManualTrigger["workflow_dispatch event"]
        AuthCheck["Authorization check:<br/>kroitor, frosty00, or carlosmiei<br/>on master branch"]
    end
    
    subgraph "Version Management"
        SmartBump["build/smart-bump.sh"]
        VSSScript["npm run vss (Version Sync)"]
        CommitFiles["git commit -m '[Automated changes] VERSION'"]
    end
    
    subgraph "Build & Validation"
        ForceBuild["npm run force-build"]
        BaseTests["npm run test-base-rest/ws"]
        StaticTests["npm run request/response-tests"]
    end
    
    subgraph "Git Operations"
        GitPush["git push origin HEAD:master"]
        CreateTags["Create tags:<br/>VERSION and go/VERSION"]
        CreateRelease["gh release create --generate-notes"]
    end
    
    subgraph "Deployment Targets"
        PythonDeploy["python -m build --outdir python/dist"]
        PyPIPush["pypa/gh-action-pypi-publish"]
        GoProxy["go list -m github.com/ccxt/ccxt/go/v4@VERSION"]
        JavaDeploy["./gradlew :lib:publishToMavenCentral"]
        NPMDeploy["npm publish (via JS-DevTools)"]
    end
    
    ManualTrigger --> AuthCheck
    AuthCheck --> SmartBump
    SmartBump --> VSSScript
    VSSScript --> ForceBuild
    ForceBuild --> BaseTests
    BaseTests --> StaticTests
    StaticTests --> CommitFiles
    CommitFiles --> GitPush
    GitPush --> CreateTags
    CreateTags --> CreateRelease
    
    CreateRelease --> PythonDeploy
    PythonDeploy --> PyPIPush
    CreateRelease --> GoProxy
    CreateRelease --> JavaDeploy
    CreateRelease --> NPMDeploy
```

**Sources:** [.github/workflows/release.yml:17-212](), [package.json:70](), [package.json:79-93]()

## NPM Registry Deployment

### Package Configuration

The JavaScript/TypeScript package is the source of truth for all other implementations. It is published to NPM using the `JS-DevTools/npm-publish@v3` action. The `package.json` defines dual-module support (ESM and CommonJS).

**Key Configuration Entities:**
- **Package Name**: `ccxt` [package.json:2]()
- **Module Type**: `module` [package.json:6]()
- **Exports Map**: Defines `import` (ESM) pointing to `./js/ccxt.js` and `require` (CJS) pointing to `./dist/ccxt.cjs` [package.json:8-19]()
- **Provenance**: Enabled for secure supply chain verification [package.json:26]()

**Sources:** [package.json:1-32](), [.github/workflows/release.yml:208-212]()

## PyPI Deployment

### Package Configuration

The Python package includes both synchronous and asynchronous implementations generated from the TypeScript source. Deployment uses the standard `build` and `twine`-compatible GitHub actions.

**Structure:**
- **Source Sync**: `npm run copy-python-files` synchronizes generated files into the `python/` directory [package.json:136]().
- **Build**: `python -m build --outdir python/dist` creates the source distribution and wheel [.github/workflows/release.yml:186]().
- **Authentication**: Uses a trusted publisher (OIDC) or `PYPI_API_TOKEN` [.github/workflows/release.yml:191]().

**Sources:** [.github/workflows/release.yml:185-192](), [package.json:136]()

## NuGet Gallery Deployment

### Package Configuration

The C# implementation targets `netstandard2.0` and `netstandard2.1`. The project file `cs/ccxt/ccxt.csproj` manages the package metadata.

**Build and Deployment Sequence:**
- **Build**: `dotnet build cs --configuration Release` [package.json:65]().
- **NuGet Push**: The release workflow uses `dotnet nuget push` to upload the generated `.nupkg` [.github/workflows/release.yml:197-200]().
- **Metadata**: Versioning is synced via `npm run vss` which updates the project files before the build [package.json:105]().

**Sources:** [package.json:65](), [package.json:105](), [.github/workflows/release.yml:193-200]()

## Go Module Publication

### Go Module Structure

CCXT Go distribution follows the `v4` module path convention: `github.com/ccxt/ccxt/go/v4`.

**Publication Mechanism:**
1. **Tagging**: A specific git tag `go/VERSION` is created to mark the module version [.github/workflows/release.yml:177-178]().
2. **Proxy Indexing**: The workflow triggers the Go proxy to fetch the new tag using `GOPROXY=https://proxy.golang.org go list -m ...` [.github/workflows/release.yml:205](). This ensures the version is immediately available to the `go get` command.

**Code Entities:**
- **Transpiler**: `build/goTranspiler.ts` [build/goTranspiler.ts:1-58]()
- **Build Script**: `npm run buildGO` [package.json:52]()

**Sources:** [.github/workflows/release.yml:177-207](), [package.json:52]()

## Maven Central Deployment

### Java Package Configuration

The Java implementation is published to Maven Central under the group ID `io.github.ccxt`.

**Deployment Process:**
- **Gradle Task**: Uses `./gradlew :lib:publishToMavenCentral` [.github/workflows/release.yml:202]().
- **Transpilation**: The Java source is generated via `build/javaTranspiler.ts` and `build/generateJavaWrappers.ts` [package.json:43-44]().
- **Automation**: Managed via `npm run publishJava` [package.json:51]().

**Sources:** [.github/workflows/release.yml:201-203](), [package.json:43-51]()

## Deployment Authentication and Security

### Required Secrets and Permissions

The `release.yml` workflow requires elevated permissions and specific secrets to interact with registries.

| Secret / Permission | Usage |
|---------------------|-------|
| `id-token: write` | Required for OIDC / Trusted Publishing on PyPI [.github/workflows/release.yml:12]() |
| `contents: write` | Required for committing automated version updates and tags [.github/workflows/release.yml:13]() |
| `CCXT_APP_CLIENT_ID` | Used to generate a GitHub App token for pushing to protected branches [.github/workflows/release.yml:32]() |
| `NPM_TOKEN` | For `JS-DevTools/npm-publish` [.github/workflows/release.yml:211]() |
| `NUGET_TOKEN` | For `dotnet nuget push` [.github/workflows/release.yml:199]() |

**Authorization Constraint:**
Only specific maintainers can trigger the release: `kroitor`, `frosty00`, or `carlosmiei` [.github/workflows/release.yml:20]().

**Sources:** [.github/workflows/release.yml:11-34](), [.github/workflows/release.yml:193-212]()

---

# Page: Legacy CI Systems

# Legacy CI Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This document provides historical reference for CCXT's deprecated Travis CI configuration. Travis CI was the continuous integration system used before the migration to GitHub Actions. The Travis configuration is now completely commented out in `.travis.yml` but remains in the repository for historical context and to understand the evolution of CCXT's build automation.

For current CI/CD workflows, see [GitHub Actions Workflow Architecture](). For language-specific workflow details, see [Language-Specific CI Workflows]().

**Sources:** `.travis.yml` (entire file)

---

## Travis CI Overview

The Travis CI configuration was a monolithic single-file workflow that handled building, testing, and deploying all language implementations (JavaScript, Python, PHP, C#, Go) from a single runner. This contrasts with the current GitHub Actions architecture, which uses separate parallel workflows for each language (e.g., [.github/workflows/js.yml:7-12](), [.github/workflows/python.yml:7-12](), [.github/workflows/php.yml:7-12](), [.github/workflows/cs.yml:7-12](), [.github/workflows/go-app.yml:3-8]()).

### Key Characteristics

| Aspect | Travis CI Configuration |
|--------|------------------------|
| **Runner OS** | Ubuntu Jammy (22.04) |
| **Primary Language** | Python 3.8.3 |
| **Workflow File** | `.travis.yml` (single file) |
| **Architecture** | Monolithic - all languages in one workflow |
| **Status** | Deprecated - fully commented out |
| **Deployment** | npm, PyPI, NuGet |

**Sources:** `.travis.yml:1-10`

---

## Travis CI Workflow Structure

The following diagram illustrates the sequential stages of the Travis CI build and deployment pipeline as it existed before deprecation.

### Travis CI Build Pipeline

```mermaid
graph TD
    START["Travis CI Trigger<br/>(Push to master)"]
    SKIP_CHECK{"Check Commit Message"}
    SKIP_AUTO["Skip: [Automated Changes]*"]
    SKIP_MERGE["Skip: Merge branch 'master'"]
    INSTALL["before_install:<br/>Install Dependencies"]
    NODE["Install Node.js v18.17.0<br/>nvm install"]
    PYTHON["Install Python Packages<br/>tox, cryptography, ruff"]
    PHP["Install PHP Composer<br/>composer install"]
    DOTNET["Install .NET SDK 7.0<br/>apt-get install dotnet"]
    GO["Install Go 1.21.6<br/>wget + tar extract"]
    CLI["Install GitHub CLI<br/>gh"]
    BUILD["script:<br/>./build.sh"]
    DEPLOY_CHECK{"Should Deploy?<br/>./build/deploy.sh"}
    VERSION["Bump Version<br/>npm version patch"]
    VSS["npm run vss"]
    BUILD_CS["npm run buildCSRelease"]
    PUSH["Push Changes<br/>./build/push.sh"]
    DEPLOY_NPM["deploy: npm<br/>provider: npm"]
    DEPLOY_CS["./cs/deploy.sh<br/>NuGet"]
    DEPLOY_PY["python/deploy.sh<br/>PyPI"]
    DONE["after_deploy:<br/>Completion"]
    
    START --> SKIP_CHECK
    SKIP_CHECK -->|"[Automated Changes]*"| SKIP_AUTO
    SKIP_CHECK -->|"Merge branch 'master'"| SKIP_MERGE
    SKIP_CHECK -->|"Normal commit"| INSTALL
    
    INSTALL --> NODE
    NODE --> PYTHON
    PYTHON --> PHP
    PHP --> DOTNET
    DOTNET --> GO
    GO --> CLI
    CLI --> BUILD
    
    BUILD --> DEPLOY_CHECK
    DEPLOY_CHECK -->|"Time elapsed > 12h"| VERSION
    DEPLOY_CHECK -->|"Too soon"| PUSH
    
    VERSION --> VSS
    VSS --> BUILD_CS
    BUILD_CS --> PUSH
    PUSH --> DEPLOY_NPM
    DEPLOY_NPM --> DEPLOY_CS
    DEPLOY_CS --> DEPLOY_PY
    DEPLOY_PY --> DONE
```

**Sources:** `.travis.yml:13-78`

---

## Installation Phase

The Travis CI configuration installed all language runtimes and build tools in a single `before_install` phase. This required significant setup time compared to the current GitHub Actions approach where each language uses pre-configured actions like `shivammathur/setup-php@v2` [.github/workflows/php.yml:53-60]() or `actions/setup-python@v6` [.github/workflows/python.yml:47-50]().

### Multi-Language Runtime Installation

```mermaid
graph LR
    subgraph "before_install Stage"
        NVM["nvm<br/>Node Version Manager"]
        NPM["npm ci --include=dev<br/>Install Node packages"]
        PIP["pip install<br/>tox, cryptography, ruff,<br/>twine, pyopenssl, aiohttp"]
        COMPOSER["composer install<br/>PHP dependencies"]
        APT["apt-get install<br/>dotnet-sdk-7.0"]
        WGET["wget + tar<br/>Go 1.21.6 tarball"]
        GITHUB["Install gh CLI<br/>GitHub CLI tool"]
    end
    
    NVM --> NPM
    PIP --> COMPOSER
    COMPOSER --> APT
    APT --> WGET
    WGET --> GITHUB
```

### Specific Package Installations

| Language/Tool | Packages Installed | Purpose |
|--------------|-------------------|---------|
| **Node.js** | v18.17.0 via nvm | TypeScript compilation |
| **Python** | `tox`, `cryptography`, `requests`, `ruff` | Testing and linting |
| **Python (Deploy)** | `twine` | PyPI package publishing |
| **Python (Runtime)** | `pyopenssl`, `aiohttp`, `typing-extensions`, `psutil` | Live tests and WS support |
| **PHP** | Composer dependencies | PHP exchange implementations |
| **.NET** | `dotnet-sdk-7.0`, `dotnet-runtime-7.0` | C# compilation |
| **Go** | Go 1.21.6 | Go compilation |
| **GitHub** | `gh` CLI | Repository operations |

**Sources:** `.travis.yml:26-55`

---

## Build Script Execution

The core build process was handled by `./build.sh`, which performed transpilation and testing across all languages. This logic has since been split into language-specific scripts like `build-go.sh` or NPM scripts like `npm run force-build` [.github/workflows/release.yml:77]().

```mermaid
graph LR
    SCRIPT["script: stage"]
    BUILD_SH["./build.sh 2>&1"]
    CHECKOUT["git checkout master<br/>composer.json"]
    BRANCH_CHECK{"Branch = master<br/>AND<br/>Not Pull Request?"}
    DEPLOY_SCRIPT["./build/deploy.sh"]
    DEPLOY_DECISION{"SHOULD_DEPLOY?"}
    
    SCRIPT --> BUILD_SH
    BUILD_SH --> CHECKOUT
    CHECKOUT --> BRANCH_CHECK
    BRANCH_CHECK -->|"Yes"| DEPLOY_SCRIPT
    BRANCH_CHECK -->|"No"| END["End"]
    DEPLOY_SCRIPT --> DEPLOY_DECISION
```

**Sources:** `.travis.yml:57-66`

---

## Automated Commit Skip Logic

Travis CI implemented logic to prevent infinite build loops when automated commits were pushed back to the repository. This same pattern is preserved in GitHub Actions workflows using `if` conditions and `cancel-in-progress` flags [.github/workflows/js.yml:19](), [.github/workflows/python.yml:19](), [.github/workflows/php.yml:19]().

### Skip Commit Detection Flow

```mermaid
graph TD
    COMMIT["Commit Pushed to Master"]
    CHECK_BRANCH{"Branch =<br/>master?"}
    CHECK_AUTO{"Commit message starts<br/>with '[Automated Changes]'?"}
    CHECK_MERGE{"Commit message starts<br/>with 'Merge branch master'?"}
    SKIP["echo 'Skipping build'<br/>exit 0"]
    CONTINUE["Continue Build"]
    
    COMMIT --> CHECK_BRANCH
    CHECK_BRANCH -->|"Yes"| CHECK_AUTO
    CHECK_BRANCH -->|"No"| CONTINUE
    CHECK_AUTO -->|"Yes"| SKIP
    CHECK_AUTO -->|"No"| CHECK_MERGE
    CHECK_MERGE -->|"Yes"| SKIP
    CHECK_MERGE -->|"No"| CONTINUE
```

### Skip Patterns

The configuration checked for two specific commit message patterns:

1. **Automated Changes Pattern:** `[Automated Changes]*`
   - Used when CI auto-commits transpiled code [.github/workflows/js.yml:204]().
   - Prevents re-triggering builds on generated code.

2. **Merge Commit Pattern:** `Merge branch 'master' of *`
   - Skips builds for merge commits that don't contain real changes.

**Sources:** `.travis.yml:14-24](), [.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24]()

---

## Deployment Decision Logic

Travis CI used a time-based deployment strategy to avoid publishing too frequently. This has been replaced by the `release.yml` workflow which is triggered via `workflow_dispatch` [.github/workflows/release.yml:4-9]().

### Deployment Time Gate

```mermaid
graph TD
    BUILD_SUCCESS["Build Successful<br/>(./build.sh completed)"]
    DEPLOY_SCRIPT["env DEPLOY_CACHE=.cache/deploy<br/>SECONDS_BEFORE_NEXT_DEPLOY=43200<br/>./build/deploy.sh"]
    TIME_CHECK{"Time since last deploy<br/>> 43200 seconds (12 hours)?"}
    SET_DEPLOY_TRUE["SHOULD_DEPLOY=true"]
    SET_DEPLOY_FALSE["SHOULD_DEPLOY=false"]
    VERSION_BUMP["npm config set git-tag-version=false<br/>npm version patch"]
    VSS_BUILD["npm run vss<br/>npm run copy-python-files<br/>npm run buildCSRelease"]
    PUSH_CHANGES["./build/push.sh<br/>with SHOULD_TAG=true"]
    PUSH_NO_TAG["./build/push.sh<br/>with SHOULD_TAG=false"]
    
    BUILD_SUCCESS --> DEPLOY_SCRIPT
    DEPLOY_SCRIPT --> TIME_CHECK
    TIME_CHECK -->|"Yes"| SET_DEPLOY_TRUE
    TIME_CHECK -->|"No"| SET_DEPLOY_FALSE
    SET_DEPLOY_TRUE --> VERSION_BUMP
    VERSION_BUMP --> VSS_BUILD
    VSS_BUILD --> PUSH_CHANGES
    SET_DEPLOY_FALSE --> PUSH_NO_TAG
```

### Deployment Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `DEPLOY_CACHE` | `.cache/deploy` | Cache file storing last deployment timestamp |
| `SECONDS_BEFORE_NEXT_DEPLOY` | `43200` (12 hours) | Minimum time between deployments |
| `SHOULD_TAG` | `true`/`false` | Whether to create a git tag for the release |
| `COMMIT_MESSAGE` | `NPM_VERSION` (e.g., "1.2.3") | Commit message for version bump |

**Sources:** `.travis.yml:60-77](), [.github/workflows/release.yml:96-103]()

---

## Multi-Registry Deployment

When deployment was triggered, Travis CI published to package registries sequentially. Modern CCXT uses dedicated actions like `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/release.yml:188]() and automated `gh release create` [.github/workflows/release.yml:184]().

### Deployment Target Flow

```mermaid
graph LR
    DEPLOY_START["Deployment Phase<br/>(SHOULD_DEPLOY=true)"]
    
    subgraph "npm Registry"
        NPM_PROVIDER["deploy:<br/>provider: npm"]
        NPM_EMAIL["email: igor.kroitor@gmail.com"]
        NPM_KEY["api_key:<br/>$NPM_SECURE_KEY"]
        NPM_CONDITION["condition:<br/>SHOULD_DEPLOY = true"]
    end
    
    subgraph "C# NuGet"
        CS_DEPLOY["./cs/deploy.sh"]
        CS_TOKEN["env: NUGGET_TOKEN"]
    end
    
    subgraph "Python PyPI"
        PY_DEPLOY["cd python<br/>./deploy.sh"]
        PY_TOKEN["env: PYPI_TOKEN"]
    end
    
    DEPLOY_START --> NPM_PROVIDER
    NPM_PROVIDER --> NPM_EMAIL
    NPM_EMAIL --> NPM_KEY
    NPM_KEY --> NPM_CONDITION
    NPM_CONDITION --> CS_DEPLOY
    CS_DEPLOY --> CS_TOKEN
    CS_TOKEN --> PY_DEPLOY
    PY_DEPLOY --> PY_TOKEN
```

**Sources:** `.travis.yml:81-100](), [.github/workflows/release.yml:185-195]()

---

## Comparison with GitHub Actions

The migration from Travis CI to GitHub Actions brought significant architectural improvements.

| Aspect | Travis CI | GitHub Actions |
|--------|-----------|----------------|
| **Workflow Files** | Single `.travis.yml` | Multiple: `js.yml`, `python.yml`, `php.yml`, `cs.yml`, `go-app.yml`, `java.yml` |
| **Execution** | Sequential (one language at a time) | Parallel (all languages simultaneously) |
| **Runtime Installation** | Manual installation of all runtimes | Pre-configured runners with dedicated setup actions |
| **Test Scope** | Always full test suite | Intelligent diff-based test selection via `init_actions.sh` [.github/workflows/js.yml:70]() |
| **Deployment** | Time-gated (12-hour minimum) | Manual workflow dispatch (`release.yml`) [.github/workflows/release.yml:4]() |
| **Platform Testing** | Ubuntu only | Ubuntu + self-hosted runners [.github/workflows/python.yml:23]() |

### Key Improvements

1. **Parallel Execution**: GitHub Actions workflows run concurrently, reducing total CI time.
2. **Intelligent Testing**: `utils/init_actions.sh` determines which exchanges to test based on modified files [.github/workflows/js.yml:70](), [.github/workflows/python.yml:61](), [.github/workflows/php.yml:69]().
3. **Dedicated Runners**: Each language gets its own environment, e.g., Node 22 [.github/workflows/js.yml:62](), Python 3.12 [.github/workflows/python.yml:49](), or PHP 8.5 [.github/workflows/php.yml:57]().
4. **Separate Deployment**: The `release.yml` workflow handles deployment independently from build workflows [.github/workflows/release.yml:1]().

**Sources:** `.travis.yml:1-101](), [.github/workflows/js.yml:1-225](), [.github/workflows/python.yml:1-210](), [.github/workflows/php.yml:1-215](), [.github/workflows/go-app.yml:1-182](), [.github/workflows/java.yml:1-182]()

---

# Page: Contributing to CCXT

# Contributing to CCXT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document provides a comprehensive guide for contributing code, documentation, and bug reports to the CCXT library. It covers the essential development workflow, critical rules that must be followed, and the process for submitting contributions.

For detailed information on specific topics, see:
- [Code Style and Standards](#12.1) — Detailed transpiler rules and formatting requirements
- [Pull Request Process](#12.2) — Step-by-step guide for submitting pull requests
- [Issue Reporting Guidelines](#12.3) — How to submit effective bug reports
- [Requesting New Exchange Support](#12.4) — Process for requesting new exchanges

For information about the build system architecture, see [Build System](#9). For testing procedures, see [Testing Framework](#10). For CI/CD workflows, see [CI/CD and Release Process](#11).

---

## Understanding CCXT's Architecture

Before contributing, it is essential to understand that CCXT uses a **single-source transpilation model**. TypeScript serves as the source of truth, and all other language implementations are automatically generated.

### Source vs Generated Files

```mermaid
graph TB
    subgraph "Source Files - Edit These"
        TS["TypeScript Source<br/>ts/src/*.ts"]
        TS_PRO["TypeScript WebSocket<br/>ts/src/pro/*.ts"]
        TS_BASE["TypeScript Base Class<br/>ts/src/base/Exchange.ts"]
    end
    
    subgraph "Generated Files - Do Not Edit"
        JS["JavaScript<br/>js/src/*.js"]
        PY["Python Exchanges<br/>python/ccxt/*.py"]
        PHP["PHP Exchanges<br/>php/*.php"]
        CS["C# Exchanges<br/>cs/ccxt/exchanges/*.cs"]
        GO["Go Exchanges<br/>go/v4/*.go"]
        JAVA["Java Exchanges<br/>java/src/main/java/io/github/ccxt/ccxt/*.java"]
    end
    
    TS -->|tsc| JS
    TS -->|transpile.ts| PY
    TS -->|transpile.ts| PHP
    TS -->|csharpTranspiler.ts| CS
    TS -->|goTranspiler.ts| GO
    TS -->|javaTranspiler.ts| JAVA
    
    style TS fill:#ffffff,stroke:#333,stroke-width:2px
    style TS_PRO fill:#ffffff,stroke:#333,stroke-width:2px
    style TS_BASE fill:#ffffff,stroke:#333,stroke-width:2px
    
    style JS fill:#ffffff,stroke-dasharray: 5 5
    style PY fill:#ffffff,stroke-dasharray: 5 5
    style PHP fill:#ffffff,stroke-dasharray: 5 5
    style CS fill:#ffffff,stroke-dasharray: 5 5
    style GO fill:#ffffff,stroke-dasharray: 5 5
    style JAVA fill:#ffffff,stroke-dasharray: 5 5
```

**Sources:** [package.json:38-63](), [build/goTranspiler.ts:1-20](), [build/csharpTranspiler.ts:1-20](), [build/javaTranspiler.ts:1-20](), [js/src/base/Exchange.js:3-5]()

---

## Critical Rules

These rules are **mandatory** and violations will cause build failures or pull request rejection:

### 1. Make Your Code Unified
**ALL CODE MUST BE UNIFIED** — Changes must work consistently across all supported languages (JavaScript, Python, PHP, C#, Go, Java). This is achieved by adhering to the subset of TypeScript supported by the custom transpilers.

### 2. Configure Git Hooks
Before any push, configure the local hooks to ensure linting and basic checks run:
`git config core.hooksPath .git-templates/hooks`

### 3. Do Not Edit Generated Files
Generated files contain a header warning: `PLEASE DO NOT EDIT THIS FILE, IT IS GENERATED AND WILL BE OVERWRITTEN`. Edit the corresponding `.ts` file in `ts/src/` instead.

**Never commit these files in pull requests:**
- `/js/src/*` (Compiled from TypeScript)
- `/python/ccxt/*.py` (Transpiled)
- `/php/*.php` (Transpiled)
- `/cs/ccxt/exchanges/*.cs` (Transpiled)
- `/go/v4/*.go` (Transpiled)
- `/java/src/main/java/io/github/ccxt/ccxt/*.java` (Transpiled)

**Sources:** [js/src/base/Exchange.js:3-5](), [package.json:88-99]()

### 4. Ensure Build Success
Before submitting, your changes must pass the local build:
`npm run build`

---

## Development Environment Setup

### Required Dependencies

| Dependency | Purpose |
|------------|---------|
| Node.js 18.0+ | Primary build tool and JS runtime [package.json:20-22]() |
| Python 3 | Python testing and environment [README.md:25]() |
| PHP 8.1+ | PHP testing and environment [README.md:25]() |
| .NET | C# compilation and testing [package.json:48-49]() |
| Go 1.20+ | Go compilation and testing [README.md:25]() |
| Java 21+ | Java compilation and testing [README.md:25]() |

**Sources:** [package.json:20-22](), [README.md:25](), [package-lock.json:12-19]()

### Installation Steps

```bash
git clone https://github.com/ccxt/ccxt.git
cd ccxt
npm ci
npm run build
```

---

## Contribution Workflow

```mermaid
graph TD
    START["Start Contributing"] --> FORK["Fork & Clone Repository"]
    FORK --> EDIT["Edit TypeScript Source<br/>ts/src/exchangename.ts"]
    EDIT --> BUILD["Run Build<br/>npm run build"]
    
    BUILD --> BUILD_CHECK{Build Success?}
    BUILD_CHECK -->|No| FIX_SYNTAX["Fix Syntax/Transpiler Errors"]
    FIX_SYNTAX --> EDIT
    BUILD_CHECK -->|Yes| TEST["Run Tests<br/>node run-tests exchangename"]
    
    TEST --> TEST_CHECK{Tests Pass?}
    TEST_CHECK -->|No| FIX_LOGIC["Fix Logic Errors"]
    FIX_LOGIC --> EDIT
    TEST_CHECK -->|Yes| COMMIT["Commit ONLY Source Files"]
    
    COMMIT --> PR["Create Pull Request"]
```

**Sources:** [package.json:88-97](), [README.md:7]()

---

## Code Must Follow Transpiler Rules

The custom transpilers in `build/` use regex-based substitution. Code must be written in a "transpiler-friendly" style.

### Key Transpiler Rules
- **No empty lines inside methods**: This can break the regex parser for method boundaries.
- **Use `this.safe*` methods**: Essential for portable property access across languages.
- **Indentation**: Use 4 spaces.
- **Explicit Semicolons**: Required for C# and PHP transpilation.

**Sources:** [js/src/base/Exchange.js:33-35](), [package.json:38-63]()

---

## Special Considerations

### Market IDs vs Unified Symbols
Always convert unified symbols to exchange-specific IDs before making requests. The `BaseExchange` class provides mapping logic.

### Safe Method Usage
The `BaseExchange` class provides a suite of `safe*` methods to handle the differences in how languages treat missing keys or null values.

| Method | Role |
|--------|------|
| `safeValue` | Safely extract a value from a dictionary [js/src/base/Exchange.js:33]() |
| `safeString` | Safely extract a string [js/src/base/Exchange.js:33]() |
| `safeInteger` | Safely extract an integer [js/src/base/Exchange.js:33]() |
| `safeFloat` | Safely extract a float [js/src/base/Exchange.js:35]() |

**Sources:** [js/src/base/Exchange.js:33-35](), [dist/cjs/src/base/Exchange.js:54-56]()

---

## Testing Your Changes

### Local Testing
You can run tests for a specific exchange. The build system includes scripts for running tests across different language environments.

### Static Tests
CCXT uses static request/response snapshots to verify normalization without hitting live APIs. These are executed via `npm run nyc-coverage` and other test scripts.

**Sources:** [package.json:34-36](), [package.json:90-98]()

---

## CI/CD and Release Process

CCXT uses GitHub Actions to automate the build and release of packages to npm, PyPI, NuGet, Go, and Maven.

- **Automated Commits**: CI workflows transpile the code and can auto-commit results to the repository.
- **Releases**: The release process handles version bumping (current version `4.5.76`) and deployment to package registries.

**Sources:** [package.json:3-5](), [js/ccxt.js:42](), [package.json:51]()

---

# Page: Code Style and Standards

# Code Style and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



## Purpose and Scope

This document defines the mandatory code style and formatting standards for contributing to the CCXT library. These standards are not merely stylistic preferences—they are **technical requirements** for successful transpilation from TypeScript to Python, PHP, C#, Go, and Java. Violations of these rules will cause the transpiler to either fail completely or generate malformed code in target languages.

For detailed information about the transpilation pipeline mechanics, see [Transpilation Pipeline](#9.2). For build-specific transpiler configuration, see [Transpiler Code Style Rules](#9.4). For the complete contribution workflow including pull request submission, see [Pull Request Process](#12.2).

**Audience**: This page is essential reading for anyone contributing TypeScript code to exchange implementations or unified API methods.

---

## Why Code Style Matters in CCXT

### Transpilation-Driven Requirements

CCXT uses a specialized transpilation system to convert TypeScript source files into five other languages. Unlike standard AST-based transpilers, the CCXT system performs complex pattern matching and text substitution to maintain semantic parity across vastly different runtime models (e.g., Python's `asyncio` vs. Go's goroutines). This approach requires strict adherence to formatting conventions.

The build system utilizes language-specific drivers such as `build/csharpTranspiler.ts`, `build/goTranspiler.ts`, and `build/javaTranspiler.ts` to manage the conversion process [build/csharpTranspiler.ts:1-10](), [build/goTranspiler.ts:1-15](), [build/javaTranspiler.ts:1-15]().

```mermaid
graph TB
    TS["TypeScript Source<br/>ts/src/*.ts"]
    RULES["Code Style Rules<br/>CONTRIBUTING.md"]
    TRANSPILER["Transpiler Pipeline<br/>build/transpile.ts"]
    
    subgraph "Success Path"
        VALID["Valid Code Style"]
        JS["JavaScript/ESM<br/>js/*.js"]
        PY["Python<br/>python/ccxt/*.py"]
        PHP["PHP<br/>php/*.php"]
        CS["C#<br/>cs/ccxt/exchanges/*.cs"]
        GO["Go<br/>go/v4/*.go"]
        JAVA["Java<br/>java/lib/src/main/java/..."]
    end
    
    subgraph "Failure Path"
        INVALID["Invalid Code Style"]
        ERROR["Transpilation Error<br/>Regex Mismatch"]
        MALFORMED["Malformed Syntax<br/>in Target Languages"]
    end
    
    TS --> VALID
    TS --> INVALID
    RULES -.->|"Enforce"| VALID
    VALID --> TRANSPILER
    TRANSPILER --> JS
    TRANSPILER --> PY
    TRANSPILER --> PHP
    TRANSPILER --> CS
    TRANSPILER --> GO
    TRANSPILER --> JAVA
    
    INVALID --> TRANSPILER
    TRANSPILER --> ERROR
    TRANSPILER --> MALFORMED
    
    style ERROR fill:#ffcccc
    style MALFORMED fill:#ffcccc
```

**Sources**: [build/transpile.ts:1-45](), [build/goTranspiler.ts:20-35](), [build/csharpTranspiler.ts:25-35]()

---

## Core Formatting Requirements

### Indentation and Whitespace

| Rule | Requirement | Rationale |
|------|-------------|-----------|
| Indentation | Exactly 4 spaces | Python requires consistent indentation; tabs break transpilation. |
| Empty lines in methods | **Forbidden** | Disrupts line-by-line pattern matching in `ast-transpiler`. |
| Empty lines between methods | **Required** | Delineates method boundaries for the transpiler. |
| Space before brackets | **Required** | `func (args)` not `func(args)` - enables proper parsing for Go and PHP. |

The Go transpiler, for instance, relies on specific regex signatures like `GO_CORE_SIGNATURE` to identify method bodies for trampoline generation [build/goTranspiler.ts:106-114]().

**Sources**: [build/goTranspiler.ts:106-123](), [build/transpile.ts:138-164]()

### Statement Termination and Comments

| Rule | Requirement | Reason |
|------|-------------|--------|
| Semicolons | **Always** at statement end | Essential for PHP, C#, and Java syntax compatibility. |
| Comment style | Double-slash `//` only | Ensures consistent stripping and transformation across languages. |
| Multi-line comments | **Avoid** in logic | Complex to parse reliably for target languages like Go. |

The Java transpiler uses `splitTopLevelArgs` and `findPrintlnCall` to specifically handle logging and comment transformations in tests [build/javaTranspiler.ts:89-140]().

**Sources**: [build/javaTranspiler.ts:89-140](), [build/goTranspiler.ts:128-140]()

### Variable Declaration

The `var` keyword is strictly prohibited. Use `const` for constants and `let` for mutable variables. The transpiler drivers map these to appropriate language constructs (e.g., `var` in C# with type inference or explicit types in Java).

**Sources**: [build/csharpTranspiler.ts:61-135](), [package.json:38-47]()

---

## Language Construct Requirements

### Dictionary Key Access Notation

**Critical Rule**: Always use single-quoted string key notation `object['key']`, never dot notation `object.key`.

```mermaid
graph LR
    subgraph "TypeScript Source Space"
        TS_DOT["object.key<br/>(property notation)"]
        TS_BRACKET["object['key']<br/>(string key notation)"]
    end
    
    subgraph "Transpiled Entity Space"
        PY_BRACKET["Python: object['key']"]
        PHP_BRACKET["PHP: $object['key']"]
        CS_BRACKET["C#: object['key']"]
        GO_VAL["Go: SafeValue(object, 'key')"]
        JAVA_VAL["Java: (Map)object.get('key')"]
    end
    
    TS_DOT -.->|"Fails Transpilation"| PY_BRACKET
    TS_BRACKET -->|"Transpiles to"| PY_BRACKET
    TS_BRACKET -->|"Transpiles to"| PHP_BRACKET
    TS_BRACKET -->|"Transpiles to"| CS_BRACKET
    TS_BRACKET -->|"Transpiles to"| GO_VAL
    TS_BRACKET -->|"Transpiles to"| JAVA_VAL
```

The C# transpiler specifically handles element access expressions to ensure dictionary assignments are not wrongly emitted as list index writes [build/csharp-worker.js:15-44]().

**Sources**: [build/csharp-worker.js:15-44](), [build/transpile.ts:147-164]()

### Typed Return Patterns (C# and Java)

For C# and Java, the transpiler performs sophisticated type mapping for unified methods. In C#, `TYPED_CORES` defines methods where `Task<object>` is rewritten to a specific `Task<T>` (e.g., `Task<Order>`) [build/csharpTranspiler.ts:61-135]().

In Java, internal calls are routed to `Async` variants to avoid colliding with typed synchronous overloads. This is managed via the `ZERO_REQUIRED_TYPED_WHITELIST` [build/javaTranspiler.ts:45-83]().

**Sources**: [build/csharpTranspiler.ts:61-135](), [build/javaTranspiler.ts:45-83]()

---

## Unified API Patterns

### Market ID vs Symbol Conversion

**Critical Rule**: Never send unified CCXT symbols directly to exchanges. Always convert symbols to exchange-specific market IDs using the base class methods.

```mermaid
graph LR
    subgraph "Code Entity Space: Outbound"
        SYMBOL["Unified Symbol: 'BTC/USDT'"]
        METHOD["Exchange.market(symbol)"]
        MARKET_OBJ["Market Struct"]
        MARKET_ID["Market ID: 'btcusdt'"]
    end
    
    subgraph "Code Entity Space: Inbound"
        RAW["Raw Response"]
        SAFE_ID["Exchange.safeString(raw, 'pair')"]
        SAFE_SYM["Exchange.safeSymbol(marketId)"]
        UNIFIED["Unified Symbol: 'BTC/USDT'"]
    end
    
    SYMBOL --> METHOD
    METHOD --> MARKET_OBJ
    MARKET_OBJ -->|"market['id']"| MARKET_ID
    
    RAW --> SAFE_ID
    SAFE_ID --> SAFE_SYM
    SAFE_SYM --> UNIFIED
```

**Sources**: [ts/src/base/functions.js:11](), [build/csharpTranspiler.ts:19]()

---

## Numeric Precision and String-Based Math

CCXT uses string-based arithmetic to avoid floating-point precision errors. This is critical for order amounts and prices.

| Method | Operation | Implementation Context |
|--------|-----------|------------------------|
| `Precise.stringAdd` | Addition | Core logic arithmetic |
| `Precise.stringSub` | Subtraction | Fee calculations |
| `Precise.stringMul` | Multiplication | Cost calculations |
| `Precise.stringDiv` | Division | Unit conversions |

**Sources**: [build/transpile.ts:11](), [build/csharpTranspiler.ts:164-170]()

---

## Code Validation and Enforcement

### Build and Syntax Checks

The `package.json` defines several scripts to enforce standards across languages:
- `check-js-syntax`: Validates TypeScript/JS syntax [package.json:97-98]().
- `check-python-syntax`: Ensures generated Python is valid [package.json:99]().
- `check-php-syntax`: Ensures generated PHP is valid [package.json:99]().
- `validate-types`: Runs the TypeScript compiler to check type integrity [package.json:90-97]().

### Incremental Build Logic

To maintain efficiency, the build system uses `filterDirtyExchangeFiles` to only transpile files that have changed, comparing `mtimes` of source and output files [build/transpile.ts:147-164]().

**Sources**: [package.json:90-99](), [build/transpile.ts:147-164](), [build/worker-program-batch.js:1-24]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



This document provides a step-by-step guide for submitting pull requests to the CCXT repository. It covers the workflow from initial setup through merge, including what to expect from automated checks and the review process.

For coding standards and formatting rules, see [Code Style and Standards](#12.1). For CI/CD internals and automated workflows, see [GitHub Actions Workflow Architecture](#11.1). For bug reports and feature requests, see [Issue Reporting Guidelines](#12.3).

---

## Prerequisites

Before submitting a pull request, ensure you have:

| Requirement | Purpose | Reference |
|-------------|---------|-----------|
| **Git configured with hooks** | Prevents broken code from reaching CI | [.github/workflows/js.yml:141]() |
| **Development environment** | Node.js >= 18.0.0, Python 3.12, .NET 10.0, Go, PHP 8.5 | [package.json:20-22](), [.github/workflows/release.yml:41-65]() |
| **Fork of ccxt/ccxt** | Your working copy of the repository | [package.json:28-31]() |
| **Transpilation Knowledge** | Understanding how TS source affects all languages | [build/transpile.ts:73-84]() |

### Configuring Git Hooks

The pre-push hook prevents broken code from reaching CI. You should configure your local environment to use the provided hooks:

```bash
git config core.hooksPath .git-templates/hooks
```

**Sources:** [.github/workflows/js.yml:141](), [.github/workflows/python.yml:118](), [package.json:20-22]()

---

## Step-by-Step Workflow

### 1. Fork and Clone the Repository

Create your own fork of the CCXT repository on GitHub, then clone it locally:

```bash
git clone https://github.com/YOUR_USERNAME/ccxt.git
cd ccxt
git remote add upstream https://github.com/ccxt/ccxt.git
```

### 2. Create a Feature Branch

Always create a new branch for your changes. Never work directly on `master`:

```bash
git checkout -b fix/exchange-issue
```

### 3. Make Your Changes

**CRITICAL:** Only edit TypeScript files in `ts/src/`. Never edit generated files in `js/`, `python/`, `php/`, `go/`, or `cs/` directories. The build system uses a worker pool to transpile these files automatically.

```
ts/src/
├── exchange.ts         # Edit base Exchange class here [ts/src/base/Exchange.ts:12]()
├── binance.ts          # Edit REST exchange implementations [ts/src/binance.ts:1]()
├── pro/
│   └── binance.ts      # Edit WebSocket implementations [ts/src/pro/binance.ts:1]()
└── test/
    └── static/
        ├── request/    # Add request test data [package.json:35]()
        └── response/   # Add response test data [package.json:35]()
```

**Sources:** [build/transpile.ts:37](), [build/worker-program-batch.js:1](), [package.json:35]()

### 4. Build and Test Locally

Before pushing, ensure your changes build and pass tests. CCXT uses a complex transpilation pipeline powered by `ast-transpiler`.

| Command | Purpose | Source |
|---------|---------|--------|
| `npm run build` | Full transpilation pipeline and docs generation | [package.json:88]() |
| `npm run export-exchanges` | Update `exchanges.json` metadata | [package.json:109]() |
| `npm run test-base-rest` | Run core REST base tests across languages | [package.json:79]() |
| `npm run id-tests` | Run exchange ID validation | [package.json:82]() |
| `npm run force-transpileCS` | Force C# transpilation | [package.json:41]() |
| `npm run force-transpileGO` | Force Go transpilation | [package.json:57]() |

**Sources:** [package.json:33-115](), [build/goTranspiler.ts:1-13](), [build/csharpTranspiler.ts:1-18]()

---

## Automated Checks

CCXT employs a multi-language CI pipeline via GitHub Actions. Every PR triggers workflows for JavaScript, Python, PHP, C#, and Go.

### PR Detection and Targeted Testing

The CI system uses `build/utils/init_actions.sh` to detect modified files. If only specific exchanges are modified, it runs "Targeted" tests to save time. If core files (base classes, build scripts) are changed, it runs a "Full" build (`env.important_modified == 'true'`).

```mermaid
graph TD
    PR["Pull Request Created"] --> Init["build/utils/init_actions.sh"]
    Init --> Check{"env.important_modified == 'true'?"}
    
    Check -- "Yes (base/, build/)" --> Full["Full Build Mode"]
    Check -- "No (ts/src/binance.ts)" --> Targeted["Targeted Build Mode"]
    
    Full --> BuildAll["npm run force-build"]
    Targeted --> BuildSpecific["tsx build/granular-go-build.ts $files"]
    
    Full --> TestAll["Run All Static Tests"]
    Targeted --> TestSpecific["npm run request-js -- $exchange"]
```

**Sources:** [.github/workflows/js.yml:69-78](), [.github/workflows/go-app.yml:43-85](), [.github/workflows/cs.yml:55-72](), [.github/workflows/python.yml:60-77]()

### Static Test System

CCXT uses a static test system to ensure that the transpiled code across all languages produces the exact same HTTP requests and parses responses identically.

1.  **Request Tests**: Compares the generated URL, Method, and Body against JSON snapshots.
2.  **Response Tests**: Compares the parsed unified structures against JSON snapshots.

```bash
# Example static test commands run by CI
npm run request-js -- binance
npm run response-py-async -- binance
npm run ws-tests-go -- binance
```

**Sources:** [.github/workflows/js.yml:126-155](), [.github/workflows/python.yml:92-123](), [.github/workflows/release.yml:84-89]()

---

## Code Review Process

Maintainers review PRs for adherence to the Unified API and Transpiler rules.

### Key Implementation Rules

| Rule | Description | Source |
|------|-------------|--------|
| **Safe Accessors** | Use `this.safeString`, `this.safeInteger` for parsing to avoid crashes. | [ts/src/base/Exchange.ts:12]() |
| **Typed Cores** | C# transpiler rewrites specific core methods to `Task<T>` for type safety. | [build/csharpTranspiler.ts:61-135]() |
| **Go Trampolines** | Go transpiler uses capacity-1 channels for async emulation. | [build/goTranspiler.ts:40-60]() |
| **Syntax Checks** | CI runs `check-python-syntax` and `check-php-syntax` post-transpilation. | [package.json:99]() |

### Code Entity Association

The following diagram maps high-level PR concepts to specific code entities within the CCXT repository.

```mermaid
classDiagram
    class PullRequest {
        +ts/src/exchange.ts : Source TypeScript
        +ts/src/test/static/ : Test Data
    }
    class BuildSystem {
        +build/transpile.ts : Main Transpiler Logic
        +build/goTranspiler.ts : Go Generator
        +build/csharpTranspiler.ts : C# Generator
        +build/javaTranspiler.ts : Java Generator
    }
    class CI_Workflows {
        +.github/workflows/js.yml : JS/TS CI
        +.github/workflows/python.yml : Python CI
        +.github/workflows/php.yml : PHP CI
        +.github/workflows/cs.yml : C# CI
        +.github/workflows/go-app.yml : Go CI
    }
    PullRequest --> BuildSystem : Triggers Transpilation
    BuildSystem --> CI_Workflows : Validates Output
```

**Sources:** [build/transpile.ts:34](), [build/goTranspiler.ts:1](), [build/csharpTranspiler.ts:1](), [.github/workflows/js.yml:1](), [.github/workflows/go-app.yml:1]()

---

## Release and Deployment

Once a PR is merged into `master`, it is eligible for release. CCXT releases are frequent (often multiple times per day).

### The Release Workflow

The `Release workflow` is triggered manually via `workflow_dispatch` by maintainers (`kroitor`, `frosty00`, `carlosmiei`).

1.  **Version Bump**: `build/smart-bump.sh` determines the next version based on changes. [.github/workflows/release.yml:99]()
2.  **Transpilation**: All languages are fully rebuilt using `npm run force-build`. [.github/workflows/release.yml:77]()
3.  **Automated Commits**: Transpiled files are committed back to `master` with the prefix `[Automated changes]`. [.github/workflows/release.yml:133]()
4.  **Publishing**:
    *   **NPM**: `npm publish` with provenance enabled. [package.json:23-27]()
    *   **PyPI**: `pypa/gh-action-pypi-publish` for Python. [.github/workflows/release.yml:188]()
    *   **Maven**: `./gradlew :lib:publishToMavenCentral` for Java. [package.json:51]()
    *   **Go**: Git tags are pushed for `go/v4`. [.github/workflows/release.yml:178]()

**Sources:** [.github/workflows/release.yml:17-191](), [package.json:1-57](), [.github/workflows/docs-fumadocs.yml:1-32]()

### Change Tracking

All merged PRs are automatically tracked in the `CHANGELOG.md`. The release workflow generates release notes using `gh release create --generate-notes`.

**Sources:** [.github/workflows/release.yml:184](), [package.json:3]()

---

# Page: Issue Reporting Guidelines

# Issue Reporting Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document provides technical guidelines for reporting bugs, requesting features, and providing useful information when creating issues in the CCXT repository. Following these guidelines helps maintainers diagnose problems quickly and prioritize work effectively across the multi-language codebase.

## Issue Submission Channels

CCXT uses GitHub Issues as the primary mechanism for tracking bugs, feature requests, and other project-related discussions. Issues should be submitted at the main repository: `https://github.com/ccxt/ccxt/issues`.

### When to Use Issues vs. Community Support

| Use GitHub Issues For | Use Community Channels For |
|----------------------|---------------------------|
| Confirmed bugs with reproducible examples | General usage questions |
| Feature requests with detailed specifications | "How do I...?" questions |
| Exchange API compatibility problems | Trading strategy discussions |
| Documentation errors or omissions | Integration troubleshooting |
| Build/transpilation failures | Environment setup help |

Community support channels include Discord and Telegram Chat [README.md:3]().

Sources: [README.md:3](), [wiki/Manual.md:58-67]()

---

## Issue Submission Workflow

The following diagram illustrates the process from encountering a problem to issue resolution, highlighting the interaction between the user and the codebase entities.

```mermaid
flowchart TD
    Start["User Encounters Problem"]
    Search["Search Existing Issues<br/>and Documentation"]
    Exists{"Issue<br/>Already<br/>Reported?"}
    Comment["Add Comment to<br/>Existing Issue"]
    Verify["Verify with Latest Version<br/>npm update ccxt / pip install -U ccxt"]
    StillExists{"Problem<br/>Persists?"}
    Community["Seek Help in<br/>Discord/Telegram"]
    Prepare["Prepare Issue Information:<br/>- Exchange ID<br/>- Method Name<br/>- Code Snippet<br/>- Error Output"]
    Submit["Submit GitHub Issue"]
    
    subgraph Codebase_Verification
        BaseEx["BaseExchange.verbose = true"]
        Errors["Check js/src/base/errors.js"]
    end
    
    Triage["Maintainer Triage:<br/>- Label assignment<br/>- Priority assessment"]
    Resolution["Investigation & Resolution"]
    Close["Issue Closed"]
    
    Start --> Search
    Search --> Exists
    Exists -->|Yes| Comment
    Exists -->|No| Verify
    Comment --> Close
    Verify --> StillExists
    StillExists -->|No| Close
    StillExists -->|Yes| Prepare
    Prepare --> Codebase_Verification
    Codebase_Verification --> Submit
    Submit --> Triage
    Triage --> Resolution
    Resolution --> Close
    
    StillExists -->|Uncertain| Community
    Community --> Prepare
```

**Diagram: Issue Submission Process**

Before submitting a new issue, users should verify if the exchange or method is already known to be problematic. The current library version is tracked in `BaseExchange.ccxtVersion` [js/src/base/Exchange.js:60]().

Sources: [js/src/base/Exchange.js:60-61](), [js/src/base/errors.js:1-50](), [README.md:3-7]()

---

## Required Information for Bug Reports

A well-formed bug report significantly speeds up diagnosis. Include the following technical details:

### Exchange and Method Information

Specify the exact exchange `id` and the unified or implicit method where the problem occurs. Reference the specific implementation file:
- Exchange implementation: `ts/src/[exchangeId].ts` (e.g., [ts/src/alpaca.ts:10]())
- Base class methods: `js/src/base/Exchange.js` [js/src/base/Exchange.js:58]()

### Error Messages and Stack Traces

Include the complete error message and stack trace. CCXT uses a standardized error hierarchy defined in `errors.js`. Common error types to identify include:
- `ExchangeError` [js/src/base/errors.js:25]()
- `AuthenticationError` [js/src/base/errors.js:28]()
- `RateLimitExceeded` [js/src/base/errors.js:43]()
- `NetworkError` [js/src/base/errors.js:37]()

When reporting, set `exchange.verbose = true` to capture full request/response logs [js/src/base/Exchange.js:112]().

Sources: [js/src/base/errors.js:1-50](), [js/src/base/Exchange.js:111-112](), [js/src/base/Exchange.d.ts:75-76]()

### Minimal Reproducible Example

Provide a minimal code example. Ensure you use the correct environment initialization, especially if testing WebSockets (`ccxt.pro`) or REST.

**Example Structure:**
```javascript
const ccxt = require('ccxt');
// For Pro/WS issues
// const ccxtpro = require('ccxt').pro; 

(async () => {
    // enableRateLimit is critical for debugging
    const exchange = new ccxt.binance({ 'enableRateLimit': true });
    // exchange.setSandboxMode(true); // If applicable
    try {
        const ticker = await exchange.fetchTicker('BTC/USDT');
        console.log(ticker);
    } catch (e) {
        // Log the exact error class
        console.log(e.constructor.name, e.message);
    }
})();
```

Sources: [js/src/base/Exchange.js:61-112](), [wiki/Manual.md:72-74]()

---

## Exchange-Specific Issue Mapping

When reporting exchange-specific issues, mapping the problem to the internal code structure helps maintainers.

```mermaid
graph TB
    Issue["GitHub Issue:<br/>Exchange Problem"]
    
    subgraph Exchange_Logic ["ts/src/[exchangeId].ts"]
        Describe["describe()"]
        HasFlags["this.has"]
        Exceptions["this.exceptions"]
    end
    
    subgraph Base_Logic ["js/src/base/Exchange.js"]
        Throttler["Throttler class"]
        Precise["Precise class"]
    end
    
    Issue --> Describe
    Describe --> HasFlags
    Describe --> Exceptions
    Issue --> Throttler
    Issue --> Precise
```

**Diagram: Mapping Issues to Code Entities**

- **`describe()`**: Defines exchange capabilities, URLs, and API endpoints. All exchange classes implement this to configure the `BaseExchange` instance [js/src/base/Exchange.js:58-61]().
- **`has`**: A dictionary of supported features (e.g., `fetchBalance`, `createOrder`) found in the exchange's `describe()` return value [js/src/base/Exchange.d.ts:134]().
- **`Precise`**: Used for high-precision arithmetic to avoid floating point errors [js/src/base/Precise.js:1-10]().

Sources: [js/src/base/Exchange.js:58-112](), [js/src/base/Exchange.d.ts:134-135](), [js/src/base/Precise.js:1-10]()

---

## Environment and Versioning

Specify the environment where the issue was encountered. CCXT is a multi-language library, and issues may be language-specific.

| Information | Technical Reference |
|------------|---------------|
| CCXT Version | `BaseExchange.ccxtVersion` [js/src/base/Exchange.js:60]() |
| Language | JS, TS, PY, PHP, CS, GO, JAVA [README.md:5]() |
| Rate Limiting | `enableRateLimit` property [js/src/base/Exchange.d.ts:158]() |
| Timeout | `timeout` property (default 10000ms) [js/src/base/Exchange.js:111]() |

If the issue involves the build system, refer to the transpilation rules mentioned in the contribution guide [README.md:7]().

Sources: [js/src/base/Exchange.js:60-112](), [js/src/base/Exchange.d.ts:155-160](), [README.md:1-25]()

---

## Feature Requests

Feature requests should include:
1. **Exchange ID**: Which exchange(s) support the feature.
2. **Endpoint**: Link to the official exchange API documentation.
3. **Unified Method**: Whether this should be a new unified method (e.g., `fetchTicker`) or an addition to an existing one [wiki/Manual.md:15-26]().
4. **Data Sample**: A raw JSON response from the exchange API to help with implementing normalization logic in the exchange class.

Sources: [wiki/Manual.md:12-44](), [js/src/base/Exchange.js:33-35]()

---

# Page: Requesting New Exchange Support

# Requesting New Exchange Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page documents the process for requesting that a new cryptocurrency exchange be added to the CCXT library. This covers submitting a feature request through GitHub Issues, providing the required information, and understanding how requests are prioritized and processed by the CCXT maintainers.

For information about implementing exchange support yourself as a contributor, see [6.2 Adding New Exchanges](). For general issue reporting guidelines, see [12.3 Issue Reporting Guidelines]().

---

## Overview

CCXT supports over 100 cryptocurrency exchanges and prediction markets [README.md:1-20](). As the ecosystem grows, new exchanges launch regularly. Community members can request support for exchanges not yet implemented by submitting a structured request through GitHub Issues. The project uses a dedicated issue template to collect necessary information for evaluating and prioritizing exchange integration requests.

---

## The Request Submission Process

### GitHub Issue Template Structure

CCXT uses a structured YAML-based issue template for new exchange requests. This ensures that all necessary technical information is collected upfront.

**Request Workflow Diagram**
```mermaid
graph TD
    USER["User Wants<br/>New Exchange"]
    NAVIGATE["Navigate to<br/>GitHub Issues"]
    SELECT["Select<br/>'New Exchange Request'<br/>Template"]
    FILL["Fill Required Fields"]
    
    subgraph "Required Information"
        NAME["Exchange Name"]
        URL["Exchange URL"]
        DOCS["API Documentation URL"]
    end
    
    subgraph "Optional Information"
        JUSTIFICATION["Why This Exchange?<br/>Business Case"]
    end
    
    SUBMIT["Submit Issue"]
    REVIEW["Maintainer Review"]
    
    subgraph "Possible Outcomes"
        ACCEPT["Accepted for<br/>Implementation"]
        COMMUNITY["Awaiting Community<br/>Contribution"]
        DEFER["Deferred/Low Priority"]
    end
    
    USER --> NAVIGATE
    NAVIGATE --> SELECT
    SELECT --> FILL
    
    FILL --> NAME
    FILL --> URL
    FILL --> DOCS
    FILL --> JUSTIFICATION
    
    NAME --> SUBMIT
    URL --> SUBMIT
    DOCS --> SUBMIT
    JUSTIFICATION --> SUBMIT
    
    SUBMIT --> REVIEW
    
    REVIEW --> ACCEPT
    REVIEW --> COMMUNITY
    REVIEW --> DEFER
```

**Sources:** [.github/ISSUE_TEMPLATE/NEW_EXCHANGE.yml:1-33]()

---

## Required Information Fields

The new exchange request template defines four input fields:

### 1. Exchange Name (Required)
The official brand name of the exchange.
*   **ID:** `exchange-name`
*   **Validation:** `required: true`

### 2. Exchange URL (Required)
The primary website URL (e.g., `https://www.binance.com`).
*   **ID:** `exchange-url`
*   **Validation:** `required: true`

### 3. API Documentation URL (Required)
The URL pointing to the exchange's official API documentation. This is critical for implementation.
*   **ID:** `api-docs`
*   **Validation:** `required: true`

### 4. Justification (Optional)
A text area to explain why this exchange should be prioritized. Maintainers evaluate user demand and business value here.
*   **Validation:** `required: false`

**Sources:** [.github/ISSUE_TEMPLATE/NEW_EXCHANGE.yml:5-33]()

---

## Request Evaluation Criteria

### Information Required by Maintainers

**Evaluation Logic**
```mermaid
graph LR
    subgraph "Submitted Request"
        REQ_NAME["Exchange Name"]
        REQ_URL["Exchange URL"]
        REQ_DOCS["API Docs URL"]
        REQ_WHY["Justification"]
    end
    
    subgraph "Maintainer Evaluation"
        CHECK_DOCS["Review API<br/>Documentation"]
        CHECK_FEATURES["Assess Available<br/>API Features"]
        CHECK_DEMAND["Evaluate User<br/>Demand"]
        CHECK_EFFORT["Estimate<br/>Implementation Effort"]
    end
    
    subgraph "Decision Factors"
        FACTOR_VOLUME["Trading Volume"]
        FACTOR_USERS["User Requests"]
        FACTOR_COMPLEXITY["API Complexity"]
        FACTOR_UNIFICATION["Unification<br/>Compatibility"]
    end
    
    REQ_DOCS --> CHECK_DOCS
    REQ_URL --> CHECK_FEATURES
    REQ_WHY --> CHECK_DEMAND
    
    CHECK_DOCS --> CHECK_EFFORT
    CHECK_FEATURES --> FACTOR_UNIFICATION
    CHECK_DEMAND --> FACTOR_USERS
    
    CHECK_EFFORT --> FACTOR_COMPLEXITY
    FACTOR_VOLUME --> CHECK_DEMAND
    
    FACTOR_VOLUME --> DECISION["Priority<br/>Decision"]
    FACTOR_USERS --> DECISION
    FACTOR_COMPLEXITY --> DECISION
    FACTOR_UNIFICATION --> DECISION
```

**Sources:** [.github/ISSUE_TEMPLATE/NEW_EXCHANGE.yml:28-33]()

---

## What Happens After Submission

### Issue Lifecycle

| Stage | Description | Timeline |
|-------|-------------|----------|
| **Submitted** | Issue created with `new exchange` label | Immediate |
| **Under Review** | Maintainers evaluate API documentation and feasibility | Variable |
| **Prioritized** | Request added to backlog with priority level | Variable |
| **In Progress** | Developer begins implementation in TypeScript | When resources available |
| **Completed** | Integrated and released in new version | Depends on complexity |

The template automatically applies the `"new exchange"` label to all requests [ .github/ISSUE_TEMPLATE/NEW_EXCHANGE.yml:3]().

---

## Exchange Implementation Requirements

Accepted exchanges must meet CCXT's unification standards. This involves extending the `BaseExchange` class [js/src/base/Exchange.js:58-61]() and defining capabilities.

### Core Implementation Components
```mermaid
graph TB
    subgraph "Exchange Integration"
        EXCHANGE["New Exchange<br/>Implementation"]
    end
    
    subgraph "Technical Requirements"
        REQ1["Unified API<br/>Method Names"]
        REQ2["Market ID /<br/>Symbol Conversion"]
        REQ3["Currency Code<br/>Standardization"]
        REQ4["Response Parsing<br/>to Unified Structures"]
        REQ5["Rate Limiting<br/>Implementation"]
    end
    
    subgraph "Code Quality Requirements"
        QUAL1["Transpileable<br/>TypeScript"]
        QUAL2["safe-Method<br/>Input Sanitization"]
        QUAL3["Precise<br/>Number Handling"]
        QUAL4["Consistent Code<br/>Style"]
    end
    
    EXCHANGE --> REQ1
    EXCHANGE --> REQ2
    EXCHANGE --> REQ3
    EXCHANGE --> REQ4
    EXCHANGE --> REQ5
    
    EXCHANGE --> QUAL1
    EXCHANGE --> QUAL2
    EXCHANGE --> QUAL3
    EXCHANGE --> QUAL4
```

**Sources:** [js/src/base/Exchange.js:33-35](), [wiki/Manual.md:5-44]()

### Exchange Descriptor Structure

Every exchange implementation defines a `describe()` method which declares its metadata and supported features (`has`) [js/src/base/Exchange.d.ts:134-135]().

**Code Entity Space: The describe() Method**
```mermaid
graph LR
    subgraph "Exchange Class (TypeScript)"
        CLASS["class binance extends Exchange"]
        DESC["describe() method"]
    end
    
    subgraph "Descriptor Object"
        ID["'id': 'binance'"]
        NAME["'name': 'Binance'"]
        RATE["'rateLimit': 50"]
        HAS["'has': { ... }"]
        URLS["'urls': { ... }"]
        API["'api': { ... }"]
    end
    
    subgraph "Feature Flags (has)"
        SPOT["'spot': true"]
        WS["'ws': true"]
        FT["'fetchTicker': true"]
    end
    
    CLASS --> DESC
    DESC --> ID
    DESC --> NAME
    DESC --> RATE
    DESC --> HAS
    DESC --> URLS
    DESC --> API
    
    HAS --> SPOT
    HAS --> WS
    HAS --> FT
```

**Sources:** [js/src/base/Exchange.d.ts:101-111](), [js/src/base/Exchange.d.ts:134-155]()

---

## Technical Validation and CI

Once implemented in TypeScript, the exchange undergoes transpilation and testing across all supported languages [README.md:25]().

### CI/CD Pipeline for New Exchanges

1.  **Transpilation:** Converts TypeScript source to JS, Python, PHP, C#, Go, and Java.
2.  **Static Tests:** Validates requests/responses against stored JSON fixtures.
3.  **Live Tests:** Runs integration tests against the actual API if credentials exist.

**Code Entity Space: Test Infrastructure**
```mermaid
graph TD
    TS_SRC["ts/src/binance.ts"]
    TRANSPILE["npm run transpile"]
    
    subgraph "Generated Code"
        JS["js/src/binance.js"]
        PY["python/ccxt/binance.py"]
        PHP["php/binance.php"]
        CS["cs/ccxt/exchanges/binance.cs"]
    end
    
    subgraph "Validation"
        STATIC["ts/src/test/static/request/binance.json"]
        RESP["ts/src/test/static/response/binance.json"]
        TEST_RUN["npm run test"]
    end
    
    TS_SRC --> TRANSPILE
    TRANSPILE --> JS
    TRANSPILE --> PY
    TRANSPILE --> PHP
    TRANSPILE --> CS
    
    JS --> TEST_RUN
    STATIC --> TEST_RUN
    RESP --> TEST_RUN
```

**Sources:** [CHANGELOG.md:17-19](), [js/src/test/tests.js:1-10]()

---

## Best Practices for Requesters

*   **Provide complete API documentation links:** Include REST and WebSocket docs.
*   **Check for existing requests:** Search GitHub Issues to avoid duplicates.
*   **Include trading volume data:** Cite sources like CoinMarketCap to help prioritization.
*   **Volunteer to help test:** Offer to provide test credentials or verify in sandbox modes [js/src/base/Exchange.js:62]().

**Sources:** [.github/ISSUE_TEMPLATE/NEW_EXCHANGE.yml:1-33](), [README.md:3-7]()

---

# Page: Project Structure and Organization

# Project Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the CCXT repository structure, explaining how source code, generated artifacts, and configuration files are organized. It serves as an entry point for understanding the physical layout of the codebase and the role of key directories and files.

For detailed information about specific subsystems:
- Repository directory structure and file purposes: see [Repository File Organization](#13.1)
- Git configuration specifics: see [Git Configuration Files](#13.2)
- Package configuration and content control: see [Package Configuration](#13.3)
- Community and support resources: see [Community and Support](#13.4)
- Licensing and ownership: see [License and Code Ownership](#13.5)
- Version history: see [Changelog and Version History](#13.6)

---

## Top-Level Repository Structure

The CCXT repository follows a clear organizational pattern that separates source code (TypeScript) from generated artifacts (JavaScript, Python, PHP, C#, Go, and Java). This separation is fundamental to the library's multi-language support.

```mermaid
graph TB
    subgraph "Source Space (TypeScript)"
        TS["ts/src/<br/>(Source of Truth)"]
    end

    subgraph "Code Entity Space (Generated Targets)"
        JS["js/src/<br/>(JavaScript/ESM)"]
        PY["python/ccxt/<br/>(Python Package)"]
        PHP["php/<br/>(PHP Namespace)"]
        CS["cs/ccxt/<br/>(C# Namespace)"]
        GO["go/v4/<br/>(Go Module)"]
        JAVA["java/src/<br/>(Java Module)"]
    end
    
    subgraph "Metadata & Build"
        PKG_JSON["package.json"]
        BUILD["build/"]
        DIST["dist/"]
    end
    
    TS -->|"Transpilation Pipeline"| JS
    TS -->|"Transpilation Pipeline"| PY
    TS -->|"Transpilation Pipeline"| PHP
    TS -->|"Transpilation Pipeline"| CS
    TS -->|"Transpilation Pipeline"| GO
    TS -->|"Transpilation Pipeline"| JAVA
    
    JS -->|"Bundling"| DIST
    BUILD -.->|"npm run build"| TS
    PKG_JSON -.->|"Defines Scripts"| BUILD
```

**Sources:** [package.json:8-19](), [package.json:33-125](), [js/ccxt.js:3-5]()

---

## Source Code vs Generated Code

The repository maintains a strict separation between source code and generated code. All exchange implementations are written once in TypeScript and then transpiled to other languages. Base classes are manually maintained for each language to handle platform-specific networking and cryptography.

```mermaid
graph LR
    subgraph "Natural Language Space (Developer Intent)"
        DEV["Developer writes Exchange logic"]
    end

    subgraph "Code Entity Space (Implementation)"
        TS_SRC["ts/src/binance.ts"]
        BASE_EX["js/src/base/Exchange.js"]
        BASE_ERR["js/src/base/errors.js"]
        DIST_BROWSER["dist/ccxt.browser.js"]
    end

    DEV --> TS_SRC
    TS_SRC -->|"build/transpile.ts"| GEN_JS["js/src/binance.js"]
    TS_SRC -->|"build/csharpTranspiler.ts"| GEN_CS["cs/ccxt/binance.cs"]
    
    BASE_EX -.->|"Inherited by"| GEN_JS
    GEN_JS -->|"webpack/rspack"| DIST_BROWSER
```

**Key Principle**: Exchange-specific implementations in `ts/src/` are transpiled, while base classes in each language directory are manually maintained. For example, `js/src/base/Exchange.js` [js/src/base/Exchange.js:58-81]() defines the `BaseExchange` class which all transpiled JavaScript exchanges inherit from.

**Sources:** [js/ccxt.js:3-5](), [js/src/base/Exchange.js:58-81](), [js/src/base/errors.js:1-21](), [package.json:38-47]()

---

## Configuration Files Ecosystem

The repository uses multiple configuration files to control version control behavior, package contents, and build processes.

| File | Purpose | Key Responsibility |
|------|---------|-------------------|
| `package.json` | Node.js metadata | Defines project dependencies, versions, and build scripts like `transpile` and `build` [package.json:1-125]() |
| `package-lock.json` | Dependency lock | Ensures reproducible builds for the JS/TS environment [package-lock.json:1-20]() |
| `README.md` | Entry Point | Provides high-level documentation and exchange support status [README.md:1-35]() |
| `dist/` | Distribution | Contains minified and bundled versions for browsers [dist/ccxt.browser.min.js:1]() |

**Sources:** [package.json:1-125](), [package-lock.json:1-20](), [README.md:1-35](), [dist/ccxt.browser.min.js:1]()

---

## Multi-Language Directory Organization

Each target language has its own directory structure with manually-maintained base classes and transpiled exchange implementations:

*   **JavaScript**: The entry point is `js/ccxt.js`, which exports all exchanges and base classes [js/ccxt.js:34-146]().
*   **TypeScript**: Definitions are provided in `js/ccxt.d.ts` for type safety [js/ccxt.d.ts:1-127]().
*   **C#**: Uses a solution-based structure located in `cs/` with transpilation handled by `build/csharpTranspiler.ts` [package.json:40-42]().
*   **Go**: Module structure located in `go/v4/`, built via `buildGO` script [package.json:52]().
*   **Java**: Located in `java/`, using Gradle for builds and `build/javaTranspiler.ts` for generation [package.json:43-45]().
*   **WebSocket (Pro)**: Real-time implementations reside in `src/pro/` subdirectories, such as `js/src/pro/binance.js` [js/ccxt.js:153]().

**Sources:** [js/ccxt.js:34-156](), [js/ccxt.d.ts:1-127](), [package.json:40-68](), [js/src/base/Exchange.js:24-26]()

---

## Build and CI/CD Supporting Files

The build system is orchestrated via `package.json` scripts that trigger various transpilers located in the `build/` directory.

| Task | Command | Site of Action |
|------|---------|----------------|
| **Full Build** | `npm run build` | Runs transpilation, updates badges, and generates docs [package.json:88]() |
| **Transpilation** | `npm run transpile` | Converts TS to multiple target languages [package.json:88]() |
| **Go Build** | `npm run buildGO` | Compiles Go modules and CLI [package.json:52-53]() |
| **Java Build** | `npm run buildJava` | Compiles Java library via Gradle [package.json:50]() |
| **Browser Bundle** | `npm run bundle` | Generates `dist/ccxt.browser.js` [package.json:97]() |

For more details, see [Build System](#9) and [CI/CD and Release Process](#11).

**Sources:** [package.json:33-125](), [dist/ccxt.browser.js:1-25]()

---

# Page: Repository File Organization

# Repository File Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This document provides a comprehensive map of the CCXT repository's file and directory structure. It explains the purpose of each major directory, the relationship between source and generated code, and the role of configuration files at the repository root. CCXT operates as a multi-language library where TypeScript serves as the source of truth for exchange logic, while base classes are maintained natively in each target language to handle platform-specific networking and cryptography. [js/src/base/Exchange.js:3-5](), [js/ccxt.js:3-6](), [package.json:3-6]().

---

## High-Level Directory Structure

The CCXT repository follows a clear organizational pattern where TypeScript serves as the single source of truth, and language-specific directories contain either generated code or manually-written base classes.

### Repository Component Map

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "Source Code (Manual Source of Truth)"
        TS["ts/<br/>TypeScript Source"]
        TS_SRC["ts/src/<br/>Exchange Implementations"]
        TS_PRO["ts/src/pro/<br/>WebSocket Support"]
    end
    
    subgraph "Generated Code (Transpiled Output)"
        JS["js/<br/>JavaScript Output"]
        PY["python/<br/>Python Output"]
        PHP["php/<br/>PHP Output"]
        CS["cs/<br/>C# Output"]
        GO["go/<br/>Go Output"]
        JAVA["java/<br/>Java Output"]
    end
    
    subgraph "Build Infrastructure"
        BUILD["build/<br/>Build Scripts"]
        DIST["dist/<br/>Browser Bundles"]
        GITHUB[".github/<br/>CI/CD Workflows"]
    end
    
    subgraph "Documentation & Examples"
        WIKI["wiki/<br/>Documentation"]
        EXAMPLES["examples/<br/>Code Samples"]
    end
    
    ROOT --> TS
    ROOT --> JS
    ROOT --> PY
    ROOT --> PHP
    ROOT --> CS
    ROOT --> GO
    ROOT --> JAVA
    ROOT --> BUILD
    ROOT --> DIST
    ROOT --> GITHUB
    ROOT --> WIKI
    ROOT --> EXAMPLES
    
    TS --> TS_SRC
    TS --> TS_PRO
```
**Sources:** [package.json:4-109](), [js/ccxt.js:44-146](), [README.md:5-25]()

---

## TypeScript Source Directory (`ts/`)

The `ts/` directory contains the authoritative TypeScript source code. All unified API logic and exchange-specific request/response handling originate here. [js/ccxt.js:1-5]().

### Directory Structure

| Path | Purpose | Generated/Manual |
|------|---------|------------------|
| `ts/src/` | Unified API exchange implementations | Manual |
| `ts/src/base/` | Base `Exchange` class and core functions | Manual |
| `ts/src/pro/` | WebSocket (CCXT Pro) implementations | Manual |
| `ts/src/test/` | Multi-language test suite entry points | Manual |
| `ts/src/abstract/` | Abstract API type definitions | Generated |

### Key Source Entities

```mermaid
graph LR
    subgraph "TypeScript Source Entities"
        EX_TS["ts/src/base/Exchange.ts"]
        FUNC_TS["ts/src/base/functions.ts"]
        ERR_TS["ts/src/base/errors.ts"]
        TYPES_TS["ts/src/base/types.ts"]
    end

    subgraph "Exchange Implementations"
        BINANCE["ts/src/binance.ts"]
        OKX["ts/src/okx.ts"]
        BYBIT["ts/src/bybit.ts"]
    end

    EX_TS --- BINANCE
    FUNC_TS --- EX_TS
    ERR_TS --- EX_TS
    TYPES_TS --- EX_TS
```
**Sources:** [js/ccxt.js:34-39](), [js/ccxt.d.ts:1-7](), [js/src/base/Exchange.js:8-35]()

---

## Language-Specific Directories

Each target language has its own directory containing transpiled exchange implementations and manually-written base classes.

### JavaScript (`js/`)
The `js/` directory contains the compiled JavaScript code (ESM). The entry point is `js/ccxt.js`, which exports all exchanges and base classes. [js/ccxt.js:34-156]().
- `js/src/`: Compiled exchange classes.
- `js/src/base/`: JavaScript-specific base classes like `BaseExchange`. [js/src/base/Exchange.js:58]()
- `js/src/pro/`: WebSocket implementations. [js/ccxt.js:148-156]()

### Browser Distribution (`dist/`)
Contains bundled versions of the library for direct browser usage via `<script>` tags.
- `dist/ccxt.browser.js`: Full uncompressed bundle. [dist/ccxt.browser.js:1-56]()
- `dist/ccxt.browser.min.js`: Minified production bundle. [dist/ccxt.browser.min.js:1]()
- `dist/ccxt.cjs`: CommonJS bundle for legacy Node.js environments. [package.json:16]()

### Python (`python/`)
Python supports both synchronous and asynchronous modes.
- `python/ccxt/`: Synchronous exchange implementations.
- `python/ccxt/async_support/`: Asynchronous exchange implementations using `aiohttp`.
- `python/ccxt/base/`: Python base classes and error definitions.

### PHP (`php/`)
- `php/`: Synchronous implementations.
- `php/async/`: Asynchronous implementations using ReactPHP.
- `php/abstract/`: Auto-generated abstract classes for API endpoints.

### C# (`cs/`)
The C# implementation is structured for .NET compatibility (netstandard2.0/2.1). [package.json:25](), [cs/ccxt/ccxt.csproj:1-5]()
- `cs/ccxt/exchanges/`: Transpiled C# exchange classes.
- `cs/ccxt/base/`: Manual C# base class implementations.

### Go (`go/`)
The Go implementation resides in the `go/` directory with `v4` as the current version. [package.json:52-58]()

### Java (`java/`)
Java implementation using Gradle and supporting Java 21+. [package.json:25](), [package.json:50-51]()

---

## Generated vs Manual Code Pattern

A critical architectural pattern in CCXT: **base classes are manually implemented per language, exchange classes are transpiled**.

```mermaid
graph TD
    subgraph "Manual Core (Source of Truth)"
        BASE_TS["ts/src/base/Exchange.ts"]
    end
    
    subgraph "Manual Core (Per-Language Implementations)"
        BASE_JS["js/src/base/Exchange.js"]
        BASE_PY["python/ccxt/base/exchange.py"]
        BASE_PHP["php/Exchange.php"]
    end
    
    subgraph "Transpiled Exchange Logic"
        EX_TS["ts/src/binance.ts"]
        EX_JS["js/src/binance.js"]
        EX_PY["python/ccxt/binance.py"]
        EX_PHP["php/binance.php"]
    end
    
    BASE_TS -.->|"Reference for"| BASE_JS
    BASE_TS -.->|"Reference for"| BASE_PY
    
    EX_TS -->|"Transpiler"| EX_JS
    EX_TS -->|"Transpiler"| EX_PY
    EX_TS -->|"Transpiler"| EX_PHP
    
    EX_JS --"Inherits"--> BASE_JS
    EX_PY --"Inherits"--> BASE_PY
    EX_PHP --"Inherits"--> BASE_PHP
```
**Sources:** [js/src/base/Exchange.js:3-5](), [js/ccxt.js:34-42](), [package.json:38-63]()

---

## Build and Configuration Infrastructure

### Build Scripts (`build/`)
The `build/` directory contains the transpilation engine and maintenance scripts. [package.json:38-87]().
- `csharpTranspiler.ts`: Converts TS to C#. [package.json:38-42]()
- `javaTranspiler.ts`: Converts TS to Java. [package.json:43-46]()
- `goTranspiler.ts`: Converts TS to Go. [package.json:54-58]()
- `generateImplicitAPI.ts`: Generates helper methods for exchange-specific endpoints. [package.json:81-87]()
- `wiki-to-fumadocs.ts`: Syncs documentation to the website. [package.json:72-75]()

### CI/CD Workflows (`.github/`)
Automation is handled via GitHub Actions.
- `workflows/js.yml`, `workflows/python.yml`, etc.: Language-specific testing and building.
- `workflows/release.yml`: Orchestrates multi-registry deployment (npm, PyPI, NuGet, Maven). [package.json:23-27]()

---

## Root-Level Configuration Files

| File | Purpose | Source Reference |
|------|---------|------------------|
| `package.json` | Project metadata, build scripts, and dependencies | [package.json:1-125]() |
| `package-lock.json` | Locked dependency tree for reproducible builds | [package-lock.json:1-20]() |
| `README.md` | Main documentation and exchange certification list | [README.md:1-45]() |
| `CONTRIBUTING.md` | Guidelines for adding new exchanges | [js/src/base/Exchange.js:4-5]() |

### Dependency Management
CCXT minimizes external dependencies to ensure security and portability. [package-lock.json:12-19]().
- **Core Dependencies:** `@noble/curves`, `@noble/hashes`, `@scure/starknet` (Cryptography), `undici` (HTTP), `ws` (WebSockets). [package-lock.json:13-18]()
- **Dev Dependencies:** `typescript`, `tsx`, `eslint`, `rspack` (Bundling). [package-lock.json:20-57]()

**Sources:** [package.json:1-30](), [package-lock.json:1-20](), [js/src/base/Exchange.js:8-35]()

---

# Page: Git Configuration Files

# Git Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This document covers the Git configuration files that control version control behavior in the CCXT repository, specifically `.gitignore` and `.gitattributes`. These files manage which artifacts are tracked in version control and how text files are normalized across different operating systems.

For information about Git hooks used for pre-push validation, see [Pre-commit Hooks and Local Validation](). For the broader repository structure, see [Repository File Organization]().

---

## Overview of Git Configuration Strategy

CCXT's Git configuration files serve a critical dual purpose in the repository's multi-language architecture:

1. **Exclude transient build artifacts** - Configuration files, IDE settings, and local test credentials.
2. **Include transpiled code** - Generated JavaScript, Python, PHP, C#, Go, and Java code is committed to the repository.

This second point is unusual: most projects exclude generated code from version control. However, CCXT's architecture requires transpiled code to be committed because each language's package (npm, PyPI, NuGet, Go modules) is distributed directly from the Git repository or built from it in CI.

### Code Entity Space to Git Configuration Mapping

The following diagram maps high-level system components to the specific Git configuration entities that manage them.

**System Mapping Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        SRC["TypeScript Source"]
        TRANS["Transpilation Artifacts"]
        SECRETS["API Credentials"]
        DEPS["Language Dependencies"]
        OS_SPEC["OS Specific Metadata"]
    end

    subgraph "Code Entity Space"
        TS_FILES["ts/src/*.ts"]
        GEN_JS["js/*.js"]
        GEN_PY["python/ccxt/*.py"]
        GEN_PHP["php/*.php"]
        GEN_CS["cs/*.cs"]
        GEN_GO["go/*.go"]
        GEN_JAVA["java/*.java"]
        KEYS["keys.local.json"]
        PY_CACHE["__pycache__"]
        NODE_MODS["node_modules/"]
        DS_STORE[".DS_Store"]
    end

    SRC --> TS_FILES
    TRANS --> GEN_JS
    TRANS --> GEN_PY
    TRANS --> GEN_PHP
    TRANS --> GEN_CS
    TRANS --> GEN_GO
    TRANS --> GEN_JAVA
    SECRETS --> KEYS
    DEPS --> PY_CACHE
    DEPS --> NODE_MODS
    OS_SPEC --> DS_STORE

    subgraph "Git Config Rules"
        GITIGNORE[".gitignore"]
        GITATTR[".gitattributes"]
    end

    TS_FILES -- "Tracked" --> GITIGNORE
    GEN_JS -- "Tracked" --> GITIGNORE
    GEN_PY -- "Tracked" --> GITIGNORE
    GEN_PHP -- "Tracked" --> GITIGNORE
    GEN_CS -- "Tracked" --> GITIGNORE
    GEN_GO -- "Tracked" --> GITIGNORE
    GEN_JAVA -- "Tracked" --> GITIGNORE
    
    KEYS -- "Excluded" --> GITIGNORE
    PY_CACHE -- "Excluded" --> GITIGNORE
    NODE_MODS -- "Excluded" --> GITIGNORE
    DS_STORE -- "Excluded" --> GITIGNORE

    GEN_JS -- "LF Normalization" --> GITATTR
    GEN_PHP -- "linguist-generated" --> GITATTR
```

**Sources:** [.gitignore:1-55](), [.github/workflows/js.yml:184-200](), [.github/workflows/python.yml:162-175]()

---

## .gitattributes Configuration

The `.gitattributes` file controls how Git handles line endings and configures GitHub's language statistics (linguist).

### Line Ending Normalization

CCXT enforces Unix-style line endings (`LF`, `\n`) for all text files. This is critical because:
- The transpiler expects consistent line endings when parsing TypeScript source.
- Generated code must have `LF` endings to work correctly across different environments (e.g., Python on Linux vs Windows).
- CI/CD runs on Ubuntu runners that expect `LF` endings [.github/workflows/release.yml:18]().

### Linguist Configuration for Generated Code

The `linguist-generated=true` attribute is applied to specific paths to hide them from language statistics and collapse them in diffs. This is particularly relevant for the PHP and Python directories, which contain thousands of transpiled files.

| Language | Path Example | Attribute |
|----------|--------------|-----------|
| PHP | `php/*.php` | `linguist-generated=true` |
| PHP Async | `php/async/*.php` | `linguist-generated=true` |
| Python | `python/ccxt/*.py` | `linguist-generated=true` |

### Data Flow of File Normalization

**Normalization Flow**
```mermaid
graph LR
    subgraph "Working Directory (Local)"
        WIN["Windows (CRLF)"]
        UNIX["Linux/macOS (LF)"]
    end

    subgraph "Git Index / Staging"
        NORM["Normalization (LF)"]
    end

    subgraph "Git Repository (Object Store)"
        STORE["Stored Content (LF)"]
    end

    WIN -- "git add" --> NORM
    UNIX -- "git add" --> NORM
    NORM -- "git commit" --> STORE
    STORE -- "git checkout" --> WIN
    STORE -- "git checkout" --> UNIX
```

---

## .gitignore Configuration

The `.gitignore` file specifies artifacts that must not be tracked. These fall into several technical categories [.gitignore:1-59]().

### IDE and Editor Files
The repository excludes configuration for major IDEs used in the project:
- Visual Studio (`.vs/`) [.gitignore:5]()
- VS Code (`.vscode/`) [.gitignore:6]()
- JetBrains (`.idea/`) [.gitignore:28]()
- NetBeans (`nbproject/`) [.gitignore:31]()

### Local Configuration and Credentials
CCXT uses local files for testing that are never committed to prevent credential leakage:
- `keys.local.json`: Global test keys [.gitignore:30]().
- `python/keys.json`: Python-specific test keys [.gitignore:38]().
- `config.js`, `config.py`, `config.php`: Local configuration overrides [.gitignore:16-18]().
- `.env`: Environment variables [.gitignore:41]().

### Build and Package Artifacts
The build system produces several transient directories that are excluded:

| Ecosystem | Excluded Entities |
|-----------|-------------------|
| Node.js | `node_modules/` [.gitignore:13](), `npm-debug.log` [.gitignore:14]() |
| Python | `__pycache__/` [.gitignore:40](), `*.pyc` [.gitignore:21](), `python/build/` [.gitignore:34](), `python/dist/` [.gitignore:35](), `ccxt.egg-info/` [.gitignore:19]() |
| PHP | `vendor/` [.gitignore:32](), `.php-cs-fixer.cache` [.gitignore:33]() |
| C# / .NET | `bin/` [.gitignore:47](), `obj/` [.gitignore:48]() |
| Go | `go/main` [.gitignore:52](), `go/tests/main` [.gitignore:53]() |
| MCP | `mcp/js/` [.gitignore:57](), `mcp/mcpb/staging/` [.gitignore:59]() |

**Sources:** [.gitignore:1-59]()

---

## Version Control for Transpiled Files

A unique aspect of CCXT is that transpiled files are **tracked** by Git. This is necessary because the library is distributed as a multi-language package where the source for Python, PHP, etc., must exist in the repository for package managers to function correctly.

### Transpilation Pipeline Interaction

**Transpilation Git Flow**
```mermaid
graph TD
    subgraph "Source (TypeScript)"
        TS_SRC["ts/src/binance.ts"]
    end

    subgraph "Transpiler (Build Scripts)"
        SCRIPT["npm run force-build"]
        JS_TRANS["pre-transpile-js"]
        PY_TRANS["force-transpile-fast-py"]
        PHP_TRANS["force-transpile-fast-php"]
        CS_TRANS["force-transpileCS"]
        GO_TRANS["goTranspiler.ts"]
    end

    subgraph "Generated Entities (Tracked)"
        JS_OUT["js/src/binance.js"]
        PY_OUT["python/ccxt/binance.py"]
        PHP_OUT["php/binance.php"]
        CS_OUT["cs/ccxt/binance.cs"]
        GO_OUT["go/v4/binance.go"]
    end

    TS_SRC --> SCRIPT
    SCRIPT --> JS_TRANS
    SCRIPT --> PY_TRANS
    SCRIPT --> PHP_TRANS
    SCRIPT --> CS_TRANS
    SCRIPT --> GO_TRANS

    JS_TRANS --> JS_OUT
    PY_TRANS --> PY_OUT
    PHP_TRANS --> PHP_OUT
    CS_TRANS --> CS_OUT
    GO_TRANS --> GO_OUT

    JS_OUT -- "git add" --> GIT_REPO["Git Repository"]
    PY_OUT -- "git add" --> GIT_REPO
    PHP_OUT -- "git add" --> GIT_REPO
    CS_OUT -- "git add" --> GIT_REPO
    GO_OUT -- "git add" --> GIT_REPO
```

### Automated Code Commits
In the CI/CD pipeline, the build system automatically runs the transpilation and commits the results back to the master branch. The workflows configure a bot user and push changes if the diff is not empty [.github/workflows/js.yml:184-200](), [.github/workflows/python.yml:154-187]().

**Sources:** [.github/workflows/js.yml:184-200](), [.github/workflows/python.yml:154-187](), [.github/workflows/php.yml:163-196](), [.github/workflows/cs.yml:156-189](), [.github/workflows/go-app.yml:184-215]()

---

## Local Overrides

Developers can use a `.custom_gitignore` file to add personal ignore rules (e.g., for local scripts or specific editor configurations) without modifying the main repository's `.gitignore`. This file is itself listed in the main `.gitignore` to prevent it from being committed [.gitignore:51]().

**Sources:** [.gitignore:51]()

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



## Purpose and Scope

This document describes the configuration files that control which files are included or excluded from various packaging and distribution processes in CCXT. As a multi-language library, CCXT manages artifacts for JavaScript/TypeScript, Python, PHP, C#, Go, and Java. This documentation covers `.npmignore` (npm package filtering), `.dockerignore` (Docker build context filtering), and package content control via `package.json`.

For information about package distribution and deployment, see [Package Deployment Targets](). For repository file organization, see [Repository File Organization](). For version control configuration, see [Git Configuration Files]().

## Configuration Files Overview

CCXT uses multiple ignore and configuration files to control file inclusion across different build and distribution contexts.

| File | Purpose | Scope |
|------|---------|-------|
| `.npmignore` | Controls npm package contents | JavaScript package distributed via npm registry |
| `.dockerignore` | Controls Docker build context | Docker container builds for multi-language development |
| `package.json` | Defines entry points and metadata | Node.js package behavior and dependency management |
| `cs/ccxt/ccxt.csproj` | Defines .NET package metadata | NuGet package configuration [cs/ccxt/ccxt.csproj:1-30]() |

**Diagram: Package Configuration Files in Build Pipeline**

```mermaid
graph TB
    subgraph "SourceRepository" ["Source Repository"]
        SRC["Repository Files<br/>(all files in git)"]
    end
    
    subgraph "IgnoreConfiguration" ["Ignore Configuration Files"]
        NPM_IGN[".npmignore"]
        DOCKER_IGN[".dockerignore"]
        CS_PROJ["ccxt.csproj"]
    end
    
    subgraph "BuildProcesses" ["Build Processes"]
        NPM_BUILD["npm pack / publish"]
        DOCKER_BUILD["docker build"]
        DOTNET_BUILD["dotnet build / pack"]
    end
    
    subgraph "OutputArtifacts" ["Output Artifacts"]
        NPM_PKG["npm package<br/>ccxt-X.Y.Z.tgz"]
        DOCKER_IMG["Docker image<br/>ccxt:latest"]
        NUGET_PKG["NuGet package<br/>ccxt.X.Y.Z.nupkg"]
    end
    
    SRC --> NPM_BUILD
    SRC --> DOCKER_BUILD
    SRC --> DOTNET_BUILD
    
    NPM_IGN --> NPM_BUILD
    DOCKER_IGN --> DOCKER_BUILD
    CS_PROJ --> DOTNET_BUILD
    
    NPM_BUILD --> NPM_PKG
    DOCKER_BUILD --> DOCKER_IMG
    DOTNET_BUILD --> NUGET_PKG
```

Sources: `package.json:1-35`(), `cs/ccxt/ccxt.csproj:1-30`(), `package.json:48-52`()

## NPM Package Configuration

The npm package configuration is defined primarily in `package.json`. CCXT uses a modern "module" type configuration to support ES Modules.

### Package Entry Points

The `package.json` file defines how consumers access the library in different environments:

| Property | Value | Purpose |
|----------|-------|---------|
| `type` | `"module"` | Sets ES Modules as the default format [package.json:6]() |
| `exports` | `.` | Maps imports to specific files [package.json:8-19]() |
| `unpkg` | `"dist/ccxt.browser.min.js"` | CDN entry point for browser users [package.json:5]() |

The `exports` map provides specific paths for both `import` (ESM) and `require` (CommonJS):
- **ESM**: Points to `./js/ccxt.js` and types to `./js/ccxt.d.ts` [package.json:10-13]().
- **CJS**: Points to `./dist/ccxt.cjs` and types to `./index.d.cts` [package.json:14-17]().

### NPM Ignore Strategy

CCXT follows a "whitelist" approach in `.npmignore` (not provided in context but standard practice in CCXT) by filtering out development-only files. The library is shipped as an all-in-one module implementation [wiki/Install.md:12-18]().

**Diagram: NPM Package Content Flow**

```mermaid
graph LR
    subgraph "FileSource" ["File Source"]
        JS_FILES["./js/*.js<br/>./js/src/"]
        DIST_FILES["./dist/*.js<br/>./dist/*.cjs"]
        META["package.json<br/>README.md<br/>LICENSE"]
    end
    
    subgraph "ExclusionRules" ["Exclusion Rules"]
        BUILD_SCRIPTS["build/*.ts"]
        EXAMPLES["examples/"]
        DOCS["docs/"]
    end
    
    subgraph "FinalPackage" ["Final npm Package"]
        PKG["Published Artifact"]
    end
    
    JS_FILES --> PKG
    DIST_FILES --> PKG
    META --> PKG
    BUILD_SCRIPTS -.->|"Filtered"| PKG
    EXAMPLES -.->|"Filtered"| PKG
    DOCS -.->|"Filtered"| PKG
```

Sources: `package.json:5-22`(), `wiki/Install.md:12-18`()

## C# NuGet Configuration

The C# distribution is managed via `cs/ccxt/ccxt.csproj`. It defines multi-targeting for `.NET Standard 2.0` and `2.1` [cs/ccxt/ccxt.csproj:3]().

### NuGet Metadata and Packaging

The project file contains metadata required for NuGet distribution:
- **Version**: Managed via `PackageVersion` [cs/ccxt/ccxt.csproj:14]().
- **Dependencies**: Includes `Newtonsoft.Json` and `Google.Protobuf` [cs/ccxt/ccxt.csproj:31-34]().
- **Content Inclusion**: Explicitly packs `README.md` and `ccxt5.png` icon [cs/ccxt/ccxt.csproj:43-46]().
- **Exclusions**: Prevents vendored build artifacts from being compiled by excluding `obj` and `bin` directories within the `static` folder [cs/ccxt/ccxt.csproj:35-42]().

Sources: `cs/ccxt/ccxt.csproj:1-54`()

## Docker Build Configuration

The `.dockerignore` file (not provided in context but referenced in `package.json`) is critical for the CCXT development environment because the repository contains thousands of transpiled files across multiple languages.

### Docker Interaction

The `package.json` file provides a shortcut for running the Docker environment:
- `npm run docker`: Executes `docker-compose run --rm ccxt` [package.json:37]().

**Diagram: Docker Context Association**

```mermaid
graph TB
    subgraph "CodeEntities" ["Code Entities"]
        DOCKER_SCRIPT["package.json script: 'docker'"]
        DOCKER_COMPOSE["docker-compose.yml"]
    end
    
    subgraph "SystemActions" ["System Actions"]
        BUILD_ACTION["docker-compose run --rm ccxt"]
        FILTER_ACTION["Exclude .git, node_modules"]
    end
    
    DOCKER_SCRIPT -->|"Calls"| BUILD_ACTION
    BUILD_ACTION -->|"Uses"| FILTER_ACTION
```

Sources: `package.json:37`(), `wiki/Install.md:195-211`()

## Transpilation and Build Configuration

The `package.json` file serves as the primary task runner for the entire multi-language project, coordinating complex transpilation workflows.

### Key Build Commands

| Command | Action | Implementation |
|---------|--------|----------------|
| `npm run build` | Full transpilation | Runs `pre-transpile`, `transpile`, `post-transpile`, `update-badges`, and `build-docs` [package.json:88]() |
| `npm run force-build` | Clean build | Forces transpilation for Go, C#, and Java [package.json:70]() |
| `npm run pre-transpile` | Setup phase | Runs `export-exchanges`, `vss`, `tsBuild`, `emitAPI`, `validate-types`, and `bundle` [package.json:97]() |

### Multi-Language Transpiler Drivers

Each language has a dedicated transpiler script that consumes the TypeScript source:
- **C#**: `build/csharpTranspiler.ts` [package.json:40-42]()
- **Go**: `build/goTranspiler.ts` [package.json:54-58]()
- **Java**: `build/javaTranspiler.ts` [package.json:43-46]()

These drivers use `ast-transpiler` [build/goTranspiler.ts:1](), [build/csharpTranspiler.ts:1](), [build/javaTranspiler.ts:1]() and coordinate with worker threads (`csharp-worker.js`, `go-worker.js`, `java-worker.js`) to parallelize the process using `Piscina` [build/worker-program-batch.js:1-14]().

Sources: `package.json:38-115`(), `build/worker-program-batch.js:1-24`(), `build/goTranspiler.ts:1-18`(), `build/csharpTranspiler.ts:1-18`(), `build/javaTranspiler.ts:1-21`()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page documents the various channels, resources, and methods available for getting help with CCXT, reporting issues, and engaging with the community. Whether you need technical support, want to report a bug, or wish to contribute to the project, this guide covers all available community resources and communication channels.

For information about contributing code, see [Contributing to CCXT](#12).

---

## Overview

CCXT provides multiple support channels tailored to different needs:

| Support Type | Channel | Best For |
|--------------|---------|----------|
| Documentation | GitHub Wiki, API Docs, Website | Learning CCXT, reference material |
| Quick Help | Discord, Telegram Chat | Technical questions, troubleshooting |
| Bug Reports | GitHub Issues | Reporting bugs, requesting features |
| Announcements | Twitter (X), Telegram Channel | Updates, releases, news |
| Interactive | CCXT Playground | Real-time code testing and AI help |
| Professional | CCXT Pro | WebSocket support, priority features |

**Sources:** [README.md:1-12](), [README.md:58-67]()

---

## Official Documentation and Tools

### Primary Documentation Resources

CCXT maintains a robust documentation ecosystem. The documentation site at `docs.ccxt.com` is the primary web-facing portal, while the GitHub Wiki serves as the source of truth for deep technical manuals [README.md:7-9]().

### Code Entity Association: Documentation Flow

The following diagram bridges the user's natural language needs to the specific code entities and directories that handle documentation generation and examples.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'How do I use fetchTicker?'"]
        Problem["'Exchange X is returning a 404'"]
    end

    subgraph "Documentation Entities"
        Wiki["GitHub Wiki (.md files)"]
        Manual["wiki/Manual.md"]
        Playground["docs.ccxt.com/playground"]
    end

    subgraph "Code Entity Space"
        ExamplesDir["examples/ directory"]
        BaseClass["js/src/base/Exchange.js"]
        TsSource["ts/src/base/Exchange.ts"]
    end

    UserQuery --> Manual
    UserQuery --> Playground
    Problem --> Wiki
    
    Manual -.-> TsSource
    ExamplesDir -.-> BaseClass
```

**Sources:** [wiki/Manual.md:1-57](), [README.md:7-12](), [js/src/base/Exchange.js:3-5]()

### CCXT Playground and AI Support
The CCXT Playground provides an interactive environment to test code in multiple languages (JavaScript, Python, PHP, C#, Go, Java) without local installation. It is frequently updated to reflect the latest library version, currently `4.5.76` [js/src/base/Exchange.js:60]().

### Examples Library
The `examples/` directory contains complete, runnable scripts for all supported languages. The library's multi-language nature is reflected in its distribution across registries like npm, PyPI, and NuGet [README.md:3-5]().

**Sources:** [README.md:5-7](), [js/ccxt.js:42-146]()

---

## Community Channels

### Discord Server
The official CCXT Discord server is the primary real-time community support channel.

**Join:** `https://discord.gg/ccxt` [README.md:3]()

### Telegram
CCXT maintains two Telegram channels:
- **Announcements:** `https://t.me/ccxt_announcements` [wiki/Manual.md:66]()
- **Chat:** `https://t.me/ccxt_chat` (Technical support) [README.md:3]()

### Social Media
- **Twitter (X):** `@ccxt_official` [README.md:3]()
- **Medium:** `https://medium.com/@ccxt` [wiki/Manual.md:61]()

---

## Getting Help and Reporting Issues

### Support Flow Decision Tree

```mermaid
graph TD
    Start["Need Help?"]
    
    Start --> DocCheck{"Is it a basic usage question?"}
    DocCheck -->|Yes| Manual["Check wiki/Manual.md"]
    DocCheck -->|No| PlaygroundCheck{"Want to test code instantly?"}
    
    PlaygroundCheck -->|Yes| Playground["Use CCXT Playground"]
    PlaygroundCheck -->|No| BugCheck{"Is it a bug or feature request?"}
    
    BugCheck -->|Yes| GHIssue["Open GitHub Issue"]
    BugCheck -->|No| Community{"Need quick technical help?"}
    
    Community -->|Yes| Discord["Ask on Discord/Telegram"]
    Community -->|No| Pro["Check CCXT Pro WebSocket Support"]
```

**Sources:** [wiki/Manual.md:58-67](), [README.md:7-12]()

### GitHub Issues
The primary channel for bug reports is the GitHub repository. When reporting issues, users should provide:
1. **CCXT Version:** e.g., `4.5.76` [js/src/base/Exchange.js:60]()
2. **Exchange ID:** The internal identifier used in code, such as `binance` or `kraken` [js/ccxt.js:50-113]()
3. **Verbose Logs:** Output obtained by setting `exchange.verbose = true` [js/src/base/Exchange.js:112]()

---

## Exchange-Specific Support

### Certified Exchanges
CCXT marks specific exchanges as "Certified" when they have verified integrations and provide stable APIs [README.md:37-45]().

| Exchange ID | Name | Certified Status |
|-------------|------|------------------|
| `binance` | Binance | Certified [README.md:42]() |
| `okx` | OKX | Certified [README.md:47]() |
| `bybit` | Bybit | Certified [README.md:45]() |

**Sources:** [README.md:40-50](), [js/src/base/Exchange.js:63]()

### CCXT Pro (WebSocket)
WebSocket support is documented separately but integrated into the same class hierarchy. Pro exchange classes (e.g., `binancePro`) extend the base implementations [js/ccxt.js:153]().

**Sources:** [wiki/ccxt.pro.manual.md:1-55](), [js/ccxt.js:148-156]()

---

## Package Distribution

Official packages are maintained across several ecosystems:

| Language | Registry | Package Name |
|----------|----------|--------------|
| JavaScript/TS | npm | `ccxt` [README.md:3]() |
| Python | PyPI | `ccxt` [README.md:3]() |
| C# | NuGet | `ccxt` [README.md:3]() |
| Go | Go Modules | `github.com/ccxt/ccxt/go/v4` [README.md:3]() |
| Java | Maven | `io.github.ccxt/ccxt` [README.md:3]() |
| PHP | Packagist | `ccxt/ccxt` [README.md:3]() |

**Sources:** [README.md:3-5](), [js/ccxt.js:34-42]()

---

## Summary

The CCXT community relies on a multi-channel support system. Documentation is centralized in the Wiki and manual, while real-time interaction happens on Discord and Telegram. For technical bugs, GitHub Issues remains the source of truth, supported by the `BaseExchange` class's built-in debugging features like `verbose` mode [js/src/base/Exchange.js:112]().

**Sources:** [README.md:1-12](), [wiki/Manual.md:1-57]()

---

# Page: License and Code Ownership

# License and Code Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This document describes the MIT License under which CCXT is distributed and the code ownership structure. It covers licensing terms, permissions, requirements, and the multi-language license propagation across the generated codebase.

---

## Overview

CCXT is distributed under the **MIT License**, one of the most permissive open-source licenses. The license grants broad permissions for use, modification, and distribution in both commercial and non-commercial contexts, while limiting the liability of the project maintainers.

The complete license text is embedded within the source files of each supported language to ensure compliance across the distribution ecosystem. The project versioning is managed via a central build system that updates version strings across all entry points.

**Sources:** [js/ccxt.js:9-31](), [js/src/base/Exchange.js:60](), [README.md:1-5]()

---

## MIT License Terms

The license text is standardized across the codebase and appears in the main entry files for JavaScript, Python, and PHP.

### License Grant

The MIT License grants the following permissions without restriction:

| Permission | Scope |
|------------|-------|
| **Use** | Run CCXT for any purpose |
| **Copy** | Create and distribute copies |
| **Modify** | Alter the source code |
| **Merge** | Combine with other software |
| **Publish** | Distribute publicly |
| **Sublicense** | Include in proprietary software under different terms |
| **Sell** | Include as part of commercial products |

### Requirements

Distribution of CCXT or substantial portions requires:

1. Include the copyright notice: `Copyright (c) 2017 Igor Kroitor`.
2. Include the complete MIT License text.
3. Apply these terms to all copies or substantial portions of the software.

### Warranty Disclaimer

```text
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

The authors and copyright holders bear no liability for claims, damages, or other liability arising from the software's use.

**Sources:** [js/ccxt.js:9-31](), [js/src/base/Exchange.js:1-5]()

---

## Code Ownership and Metadata

CCXT manages exchange metadata and versioning centrally, which is then propagated to all supported languages through the transpilation pipeline.

### Versioning and Metadata Structure

The library version is synchronized across all files, currently at `4.5.76`.

"Code Entity Space to Natural Language Space Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        JS_V["js/ccxt.js: version"]
        TS_V["js/ccxt.d.ts: version"]
        EX_V["js/src/base/Exchange.js: ccxtVersion"]
    end

    subgraph "Natural Language Space"
        Release["Current Library Release (4.5.76)"]
        Exchanges["Supported Exchanges List (103)"]
    end

    Release --> JS_V
    Release --> TS_V
    Release --> EX_V

    Exchanges --> EX_IMPORTS["js/ccxt.js: import exchange from './src/exchange.js'"]
```

**Sources:** [js/ccxt.js:42](), [js/ccxt.d.ts:8](), [js/src/base/Exchange.js:60](), [README.md:14]()

---

## License Distribution Across Languages

The MIT License text is included in the source headers of the main entry points for every language. The build process ensures that generated files carry the appropriate warnings regarding manual edits.

### License Propagation Diagram

"License and Source Flow"
```mermaid
graph TB
    subgraph "Source Space"
        TS_SRC["ts/src/base/Exchange.ts"]
    end
    
    subgraph "Transpiled Entity Space"
        JS_FILE["js/src/base/Exchange.js"]
        CJS_FILE["dist/cjs/src/base/Exchange.js"]
        BROWSER_FILE["dist/ccxt.browser.js"]
    end
    
    subgraph "Distribution Space"
        NPM["npm: ccxt"]
        PyPI["PyPI: ccxt"]
        NuGet["NuGet: ccxt"]
    end
    
    TS_SRC --> JS_FILE
    TS_SRC --> CJS_FILE
    JS_FILE --> BROWSER_FILE
    
    BROWSER_FILE --> NPM
    JS_FILE --> PyPI
    CJS_FILE --> NuGet
```

Each generated file contains a header warning that it is an automated output of the transpiler and should not be edited directly.

**Sources:** [js/src/base/Exchange.js:1-6](), [dist/cjs/src/base/Exchange.js:53-57](), [js/ccxt.js:1-6]()

---

## Third-Party Dependencies and Licensing

CCXT integrates several third-party libraries for cryptographic signing and low-level utilities. These dependencies are bundled or linked based on the environment.

### Dependency Landscape

| Dependency | Purpose | File Reference |
|------------|---------|----------------|
| `@noble/curves` | Elliptic curve cryptography (secp256k1) | [js/src/base/Exchange.js:8]() |
| `@noble/hashes` | SHA-2, SHA-3, Keccak hashes | [js/src/base/Exchange.js:9-12]() |
| `@scure/starknet` | Starknet-specific signing | [js/src/base/Exchange.js:10]() |
| `ethers` | Ethereum utilities and providers | [js/src/base/Exchange.js:28-29]() |
| `protobufjs` | Protocol buffer handling (e.g., MEXC) | [dist/ccxt.browser.js:8045]() |

**Sources:** [js/src/base/Exchange.js:8-32](), [dist/ccxt.browser.js:2-6]()

---

## Liability and Warranty Disclaimer

The "AS IS" nature of the library is a critical component of the license. This is reflected in the base `Exchange` class implementations where error handling is categorized into `NetworkError` and `ExchangeError` hierarchies.

### Error Hierarchy Specification
The library defines a granular exception system to handle the inherent instability of exchange APIs without providing a guarantee of success for any individual operation.

**Sources:** [js/src/base/errors.js:21](), [js/ccxt.js:39](), [js/ccxt.d.ts:7]()

---

## Summary of Terms

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Permissions** | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| **Requirements** | Include copyright notice and license text |
| **Warranty** | None - "AS IS" without warranties |
| **Liability** | Authors not liable for damages |
| **Commercial Use** | Fully permitted without fees |
| **Current Version** | `4.5.76` |

**Sources:** [js/ccxt.js:9-31](), [README.md:1-5](), [js/src/base/Exchange.js:60]()

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose and Scope

This document describes CCXT's changelog maintenance system and version history tracking. The changelog records all releases, version numbers, and notable changes to the library. This page covers the structure of the `CHANGELOG.md` file, the semantic versioning scheme used across all language packages, and the internal build scripts used to generate and update release history.

CCXT utilizes a highly automated release process where the changelog is generated from GitHub Pull Request metadata and commit history. This ensures that the language implementations (JavaScript, Python, PHP, C#, Go, Java) remain synchronized in their versioning and documentation.

---

## Changelog File Location and Purpose

The CCXT changelog is maintained in a single file at the repository root:

- **File**: `CHANGELOG.md` [CHANGELOG.md:1-2]()
- **Location**: Repository root directory
- **Format**: Markdown with structured release entries
- **Scope**: Tracks all releases across all language implementations

The changelog serves as the canonical version history for CCXT. Since all language implementations share the same version numbers and are released simultaneously, a single changelog documents changes for all platforms.

**Sources**: [CHANGELOG.md:1-52]()

---

## Changelog Structure and Content

The `CHANGELOG.md` file follows a standardized structure where each release is documented as a separate section. The entries are categorized by change type using conventional commit prefixes.

### Typical Changelog Entry Format

Each release entry in the changelog includes:

| Component | Description |
|-----------|-------------|
| **Version Header** | Version number linked to the GitHub release tag, e.g., `v4.5.75` [CHANGELOG.md:2-2]() |
| **Release Date** | ISO 8601 date format (YYYY-MM-DD) [CHANGELOG.md:2-2]() |
| **What's Changed** | Bullet-pointed list of PR titles, authors, and PR numbers [CHANGELOG.md:4-45]() |
| **New Contributors** | List of users making their first contribution in this release [CHANGELOG.md:47-50]() |
| **Full Changelog Link** | A comparison link between the current and previous version [CHANGELOG.md:51-51]() |

### Categories of Changes

Changes are categorized based on the pull request title prefixes:

- `feat`: New exchange support or new unified API features (e.g., `feat(base): ws auth single-flight primitives`) [CHANGELOG.md:29-29]()
- `fix`: Bug fixes for specific exchanges or base classes (e.g., `fix(binance): reject the auth flight`) [CHANGELOG.md:33-33]()
- `perf`: Performance optimizations (e.g., `perf(pro): speed up ArrayCache append`) [CHANGELOG.md:13-13]()
- `refactor`: Internal code restructuring without functional changes (e.g., `refactor(binance): migrate authenticate`) [CHANGELOG.md:31-31]()
- `chore`: Dependency updates and internal build system maintenance [CHANGELOG.md:36-36]()
- `test`: Updates to the testing suite [CHANGELOG.md:35-35]()

**Sources**: [CHANGELOG.md:1-52]()

---

## Version Numbering Scheme

CCXT follows semantic versioning (SemVer) principles across all language implementations: `MAJOR.MINOR.PATCH`.

### Synchronized Versioning

All language implementations share the same version number. For example, version `4.5.75` applies to:
- **npm**: `ccxt`
- **PyPI**: `ccxt`
- **NuGet**: `CCXT.NET`
- **Go**: `github.com/ccxt/ccxt/go/v4`
- **Maven/Gradle**: `com.github.ccxt:ccxt`

---

## Automated Changelog Generation

CCXT uses automated scripts to manage the `CHANGELOG.md` file. The process interacts with the GitHub API to aggregate PR data and format it into Markdown.

### Logic Flow for Changelog Update

The system can either generate a full history or update the existing file with the most recent changes.

```mermaid
graph TD
    START["Start Changelog Generation"]
    TYPE{Update Mode?}
    FULL["Full Rebuild"]
    LAST["Incremental Update"]
    
    GH_TAGS["Fetch GitHub Tags"]
    GH_PRS["Fetch GitHub PRs"]
    
    GEN_LOG["Generate Markdown"]
    WRITE["Write to CHANGELOG.md"]

    START --> TYPE
    TYPE -->|"Full Rebuild"| FULL
    TYPE -->|"Incremental"| LAST
    
    FULL --> GH_TAGS
    FULL --> GH_PRS
    GH_TAGS --> GEN_LOG
    GH_PRS --> GEN_LOG
    GEN_LOG --> WRITE
    
    LAST -->|"git describe --tags"| GET_TAG["Get lastTag"]
    GET_TAG --> GH_PRS_INC["Fetch recent PRs"]
    GH_PRS_INC --> INSERT["Insert at Top of CHANGELOG.md"]
    INSERT --> WRITE
```

**Sources**: [CHANGELOG.md:1-52]()

---

## Integration with Release Pipeline

The changelog generation is triggered during the CI/CD process when a new version is tagged.

### Natural Language to Code Entity Mapping

The following diagram bridges the high-level release concepts to the specific entities represented in the changelog.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        REL_MSG["Release Message"]
        VER_TAG["Version Tag"]
        PULL_REQ["Pull Request"]
        CONTRIB["Contributor"]
    end

    subgraph "Changelog Entity Space (CHANGELOG.md)"
        MD_HDR["# [v4.5.75]"]
        MD_DATE["2026-08-21"]
        MD_LIST["## What's Changed"]
        MD_USER["@kroitor"]
        MD_PR["#29914"]
    end

    REL_MSG --- MD_LIST
    VER_TAG --- MD_HDR
    VER_TAG --- MD_DATE
    PULL_REQ --- MD_PR
    CONTRIB --- MD_USER
```

**Sources**: [CHANGELOG.md:1-52]()

### Incremental Update Mechanism

When a new release is pushed, the system performs a regex-based insertion to place the new entry right after the main header.

1. **Identify Boundary**: Finds the most recent tag via Git commands.
2. **Map PRs**: Iterates through commits between the current state and the last tag, matching them with PR metadata from GitHub.
3. **Breaking Changes**: Detects breaking changes marked with `!` in the PR title (e.g., `refactor(binance)!:`) [CHANGELOG.md:14-14]().
4. **File Injection**: Reads `CHANGELOG.md` and replaces the top section with the newly formatted Markdown block.

**Sources**: [CHANGELOG.md:1-52]()

---

## Reading and Interpreting the Changelog

The `CHANGELOG.md` file serves as the authoritative record of CCXT's evolution.

| Use Case | How to Find It |
|----------|----------------|
| **Latest Release** | Top of `CHANGELOG.md` (e.g., v4.5.75) [CHANGELOG.md:2-2]() |
| **Breaking Changes** | Indicated by `!` in the prefix, e.g., `refactor(binance)!:` [CHANGELOG.md:14-14]() |
| **Contributor Credits** | Authors are linked via their GitHub handles in each bullet point [CHANGELOG.md:5-13]() |
| **PR Context** | Each entry includes a link to the original Pull Request (e.g., `#29936`) [CHANGELOG.md:6-6]() |

**Sources**: [CHANGELOG.md:1-52]()

---

# Page: Developer Tools and Ecosystem

# Developer Tools and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



The CCXT ecosystem extends beyond the core library to provide a comprehensive suite of tools for development, debugging, real-time monitoring, and AI-assisted trading. This ecosystem includes a powerful Command Line Interface (CLI), an interactive web-based Playground, a Model Context Protocol (MCP) server for LLMs, and an extensive library of cross-language code examples.

## Ecosystem Overview

The following diagram illustrates how the various supplementary tools and agent skills interact with the core CCXT library and the developer workflow.

### Developer Tool Interaction Map
```mermaid
graph TD
    subgraph "Natural Language & AI Space"
        MCP["CCXT MCP Server"]
        SKILLS[".agents/ & .claude/ Skills"]
        ASKAI["Ask-AI (docs.ccxt.com)"]
    end

    subgraph "Developer Interface"
        CLI["CCXT CLI"]
        PG["CCXT Playground"]
        DOCS["Documentation Site"]
        EX["examples/ Library"]
    end

    subgraph "Code Entity Space (Core)"
        EXCH["BaseExchange Class"]
        Unified["Unified API Methods"]
        Pro["CCXT Pro (WS)"]
    end

    MCP -->|Exposes Tools| Unified
    SKILLS -->|Context for| Unified
    CLI -->|Calls| Unified
    PG -->|Executes| EXCH
    EX -->|Implements| EXCH
    DOCS -->|References| EXCH
    Pro -.->|Extended by| CLI
```
Sources: [wiki/Manual.md:9-44](), [wiki/ccxt.pro.manual.md:15-55](), [js/src/base/Exchange.js:58-61]()

---

## CCXT CLI
The CCXT CLI is a command-line utility that provides instant access to exchange data without writing code. It supports both public and private API calls across all 100+ supported exchanges.

*   **Capabilities**: Fetching tickers, order books, OHLCV data (with terminal charts), and account balances.
*   **Authentication**: Supports loading API keys from environment variables or configuration files for private operations.
*   **Explain Command**: A unique feature that provides technical metadata about exchange methods and their requirements directly in the terminal.

For details, see [CCXT CLI](#14.1).

---

## CCXT Playground
The [CCXT Playground](https://docs.ccxt.com/playground) is an online multi-language IDE designed for rapid prototyping and testing of trading logic.

*   **Sandboxing**: Code is executed in a secure environment with an egress allowlist to prevent unauthorized data exfiltration.
*   **IntelliSense**: Powered by the Monaco editor, providing full autocomplete for CCXT classes and methods.
*   **Multi-Language**: Allows switching between JavaScript, Python, PHP, C#, Go, and Java implementations.

For details, see [CCXT Playground](#14.2).
Sources: [docs/playground/README.md:1-10](), [docs/playground/lib/languages.ts:1-20]()

---

## Documentation Website
The official documentation at [docs.ccxt.com](https://docs.ccxt.com) serves as the central knowledge hub for the project.

*   **Generation Pipeline**: The site is built using Fumadocs/Next.js, with content automatically synchronized from the `wiki/*.md` files in the main repository.
*   **Ask-AI**: An integrated AI assistant trained on the CCXT codebase and documentation to answer technical integration questions.

For details, see [Documentation Website](#14.3).

---

## Code Examples Library
The `examples/` directory in the CCXT repository contains hundreds of production-ready scripts across all supported languages.

### Language Distribution
| Language | Directory | Key Focus |
| :--- | :--- | :--- |
| **JS / TS** | `examples/js/`, `examples/ts/` | Web integrations, Node.js scripts |
| **Python** | `examples/py/` | Data science, async bot logic |
| **PHP** | `examples/php/` | Server-side web hooks |
| **C# / Go / Java** | `examples/` | High-performance enterprise integrations |

For details, see [Code Examples Library](#14.4).
Sources: [README.md:5-25](), [js/ccxt.d.ts:9-111]()

---

## CCXT MCP Server
The `ccxt-mcp` server implements the Model Context Protocol, allowing LLMs (like Claude or ChatGPT) to interact directly with cryptocurrency exchanges.

*   **Security**: API keys remain local to the user's machine.
*   **Capability Tiers**: Fine-grained control over whether the AI can only read data or also execute trades.
*   **Tool Categories**: Provides tools for market data, account balances, and order management.

For details, see [CCXT MCP Server](#14.5).

---

## Agent Skills and Claude Integration
CCXT provides specialized "skills" located in `.agents/` and `.claude/` directories to enhance AI agent performance.

*   **Language Skills**: Dedicated context for `ccxt-python`, `ccxt-typescript`, etc., helping LLMs write idiomatic code for each language.
*   **Specialized Agents**: Includes skills for specific tasks like adding new exchanges or managing Binance-specific agentic wallets.

For details, see [Agent Skills and Claude Integration](#14.6).

---

### Core Entity Mapping
The following diagram bridges natural language trading concepts to the specific code entities used by the tools and agents.

```mermaid
classDiagram
    class UnifiedAPI {
        <<Interface>>
        +fetchTicker(symbol)
        +fetchOrderBook(symbol)
        +createOrder(symbol, type, side, amount)
        +fetchBalance()
    }
    class BaseExchange {
        +apiKey
        +secret
        +throttler
        +markets
        +describe()
    }
    class MCPServer {
        +listTools()
        +callTool(name, args)
    }
    MCPServer ..> UnifiedAPI : Invokes
    UnifiedAPI --|> BaseExchange : Implemented in
```
Sources: [js/src/base/Exchange.js:58-131](), [wiki/Manual.md:15-37]()

---

# Page: CCXT CLI

# CCXT CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



The CCXT CLI is a command-line interface tool that provides direct access to the CCXT library's unified API. It allows developers and traders to interact with over 100 cryptocurrency exchanges without writing custom scripts for common tasks like fetching tickers, viewing order books, or plotting price charts.

## Purpose and Scope

The CCXT CLI serves as a Swiss-army knife for the CCXT ecosystem. It is implemented across multiple languages, though the primary implementations reside in JavaScript/TypeScript and Python. It enables:
*   **Quick Data Retrieval**: Instant access to normalized market data.
*   **Authentication Testing**: Validating API keys and private connectivity.
*   **Visualization**: Terminal-based OHLCV charts and live-updating order books.
*   **API Exploration**: Using the `explain` command to inspect unified methods and exchange-specific capabilities.

Sources: [README.md:9-11](), [js/src/base/Exchange.js:58-60]()

## Installation and Execution

The CLI can be invoked using various language runtimes depending on the environment. The CCXT library supports 100+ exchanges across JavaScript, TypeScript, Python, C#, PHP, Go, and Java.

| Language | Typical Command | Implementation Path |
| :--- | :--- | :--- |
| **TypeScript** | `ts-node cli.ts` | `ts/src/` |
| **JavaScript** | `node cli.js` | `js/src/` |
| **Python** | `python cli.py` | `python/ccxt/` |
| **PHP** | `php cli.php` | `php/` |

Sources: [README.md:25-26](), [js/ccxt.js:44-146]()

## Core Command Architecture

The CLI follows a standard pattern: `ccxt <exchange_id> <method> [params]`. The system dynamically maps command-line arguments to the `BaseExchange` class methods.

### System Data Flow

The following diagram illustrates how a CLI command is processed from the terminal into the CCXT base class.

**CLI Command Processing Flow**
```mermaid
graph TD
    User["User Terminal"] -- "ccxt binance fetchTicker BTC/USDT" --> Entry["CLI Entry Point"]
    Entry -- "Instantiate" --> ExchClass["BaseExchange Subclass (e.g., binance)"]
    Entry -- "Parse Args" --> Resolver["Method Resolver"]
    Resolver -- "Invoke" --> Method["BaseExchange.fetchTicker('BTC/USDT')"]
    Method -- "HTTP Request" --> API["Exchange REST API"]
    API -- "JSON Response" --> Parser["Response Normalizer"]
    Parser -- "Unified Data" --> Output["Terminal Output (Table/JSON)"]

    subgraph "Code Entity Space"
        ExchClass["binance class"]
        Method["fetchTicker()"]
        Parser["safeValue / safeString"]
    end
```
Sources: [js/src/base/Exchange.js:33-35](), [js/src/base/Exchange.js:58-61](), [wiki/Manual.md:7-44]()

## Key Commands and Features

### 1. Authentication
To perform private operations (e.g., `fetchBalance`, `createOrder`), the CLI looks for credentials. The `BaseExchange` class manages these via standard properties.

| Property | Description |
| :--- | :--- |
| `apiKey` | The public API key |
| `secret` | The private API secret |
| `uid` | User ID (required by some exchanges) |
| `password` | API password/passphrase |

Sources: [js/src/base/Exchange.d.ts:77-81](), [js/src/base/Exchange.js:143-154]()

### 2. OHLCV Charts
The CLI includes a terminal-based charting utility. When calling `fetchOHLCV`, the tool renders price action data. The unified `OHLCV` structure ensures consistent visualization regardless of the exchange source.

Sources: [js/ccxt.d.ts:6-8](), [wiki/baseSpec.md:104-108]()

### 3. Live Ticker and Orderbook
The CLI supports continuous polling or WebSocket-based updates (via CCXT Pro) for market data.
*   **Ticker**: Displays price, change, and volume.
*   **Orderbook**: Displays a visual representation of bids and asks using `WsOrderBook` or `OrderBook` classes.

Sources: [js/src/base/Exchange.js:24-26](), [wiki/ccxt.pro.manual.md:25-34]()

### 4. The Explain Command
The `explain` command is a metadata utility. It uses the exchange's `describe()` structure to report:
*   **Capabilities**: Which unified methods (e.g., `fetchOHLCV`, `withdraw`) are supported, tracked in the `has` property.
*   **URLs**: API endpoints and documentation links.
*   **Fees**: Default trading and funding fee structures.

**Metadata Mapping**
```mermaid
classDiagram
    class CLI_Explain {
        +exchangeId
        +printCapabilities()
        +printURLs()
    }
    class BaseExchange {
        +id: String
        +urls: Dictionary
        +has: Dictionary
        +features: Dictionary
        +describe(): Dict
    }
    CLI_Explain --> BaseExchange : queries
```
Sources: [js/src/base/Exchange.d.ts:132-135](), [js/src/base/Exchange.js:120-140]()

## Implementation Details

### Data Normalization
The CLI relies heavily on the `BaseExchange` class's ability to normalize various exchange responses into unified structures using internal functional helpers.

| Feature | Base Class Entity | Purpose |
| :--- | :--- | :--- |
| **Rate Limiting** | `Throttler` | Prevents IP bans during CLI loops |
| **Precision** | `decimalToPrecision` | Formats amounts for `createOrder` commands |
| **Error Handling** | `ExchangeError` | Catches and prints readable API errors |
| **Type Safety** | `safeFloat` / `safeString` | Ensures robust parsing of exchange JSON |

Sources: [js/src/base/Exchange.js:33-35](), [js/src/base/Exchange.js:21-22](), [js/src/base/Exchange.d.ts:157-160]()

### Multi-Language CLI Parity
Because CCXT uses a transpilation system, the CLI behavior is consistent across languages. The unified API methods like `fetchMarkets`, `fetchTicker`, and `fetchOrderBook` are generated from TypeScript source into all supported languages, ensuring that a command learned in one environment works in another.

Sources: [README.md:5-7](), [wiki/Manual.md:15-26]()

---

# Page: CCXT Playground

# CCXT Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)

</details>



The **CCXT Playground** is a multi-language online IDE hosted at [docs.ccxt.com/playground](https://docs.ccxt.com/playground). It provides a production-grade environment for writing and executing CCXT trading logic across TypeScript, Python, PHP, Go, C#, and Java [docs/playground/README.md:7-8]().

## Architecture and Deployment

The Playground is deployed as a containerized Next.js application [docs/playground/Dockerfile:1-5](). The deployment infrastructure uses a canary-based smoke test system to ensure that new versions are functional before promotion [ .github/workflows/deploy-playground.yml:4-7]().

### Core Components
*   **Monaco Editor**: Provides VS Code-like syntax highlighting and IntelliSense [docs/playground/README.md:13-14]().
*   **Backend Executor**: Spawns real language interpreters (Node, Python, PHP, Go, .NET, JDK) using pinned CCXT installs [docs/playground/README.md:20-21]().
*   **AI Assistant**: A specialized coding assistant that generates unified code for all six languages simultaneously [docs/playground/README.md:22-26]().
*   **Egress Proxy**: A Squid-based sidecar that enforces a strict allowlist of exchange API domains [docs/playground/README.md:70-72]().

### System Flow: Execution and AI Interaction
The following diagram illustrates the interaction between the user interface, the sandboxed execution environment, and the AI assistant.

**Playground Data Flow (Browser to Sandbox)**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        "Editor.tsx" -- "Source" --> "page.tsx"
        "AssistantPanel.tsx" -- "Streamed Code" --> "Editor.tsx"
        "page.tsx" -- "POST /api/run" --> "Executor"
    end

    subgraph "Backend (Docker Container)"
        "Executor" -- "spawn" --> "LanguageRunner"
        "LanguageRunner" -- "Egress Request" --> "SquidProxy"
        
        subgraph "Sandboxed Runtimes"
            "LanguageRunner" --> "Node_Runner"
            "LanguageRunner" --> "Python_Runner"
            "LanguageRunner" --> "Go_Runner"
        end
    end

    subgraph "External Services"
        "SquidProxy" -- "Allowlist Only" --> "Exchange_APIs"
        "AssistantPanel.tsx" -- "POST" --> "AI_ENDPOINT"
    end
```
Sources: [docs/playground/app/page.tsx:97-158](), [docs/playground/components/AssistantPanel.tsx:92-162](), [docs/playground/README.md:70-74]()

## Sandboxing and Safety

The Playground uses the **Docker container as the trust boundary** [docs/playground/README.md:46-48]().

### Resource Limits and Lockdown
The environment is hardened using several Docker-level protections [docs/playground/README.md:61-78]():
*   **Network Isolation**: The app runs on an `internal` network with no default internet access [.github/workflows/deploy-playground.yml:41-43]().
*   **Resource Caps**: Strict `mem_limit`, `cpus`, and `pids_limit` prevent host exhaustion.
*   **Privilege Drop**: Runs as a non-root user (`playground`) with `no-new-privileges` and all capabilities dropped [docs/playground/Dockerfile:67-68]().

### Egress Allowlist
The `egress-proxy` sidecar permits traffic only to validated exchange hostnames. These are dynamically generated at build time by `generate-allowlist.mjs`, which instantiates every CCXT exchange to extract hostnames from `exchange.urls.api` [docs/playground/README.md:90-94]().

## AI Assistant

The AI assistant is wired to a remote chat-completions endpoint defined by `PLAYGROUND_AI_URL` [docs/playground/lib/ai/assistant.ts:11-13](). It uses a specialized system prompt to ensure the output is compatible with the Playground's multi-language tabs.

**AI Interaction Logic**
```mermaid
graph LR
    subgraph "AssistantPanel.tsx"
        "send()" -- "messages + code" --> "API_AI_Route"
    end

    subgraph "lib/ai/assistant.ts"
        "API_AI_Route" -- "buildSystemPrompt()" --> "SystemPrompt"
        "SystemPrompt" -- "Rules" --> "MultiLangOutput"
    end

    subgraph "Language Tabs"
        "MultiLangOutput" -- "Fence: typescript" --> "TS_Tab"
        "MultiLangOutput" -- "Fence: python" --> "Py_Tab"
        "MultiLangOutput" -- "Fence: go" --> "Go_Tab"
    end
```
Sources: [docs/playground/lib/ai/assistant.ts:65-92](), [docs/playground/components/AssistantPanel.tsx:22-28]()

## Supported Languages and Runtimes

The Playground runtimes are provisioned via `setup-runtimes.sh` to ensure they are decoupled from the host [docs/playground/scripts/setup-runtimes.sh:7-9]().

| Language | Execution Method | IntelliSense | Source Reference |
| :--- | :--- | :--- | :--- |
| **TypeScript** | Node.js (`--experimental-transform-types`) | JSDoc + `.d.ts` | [docs/playground/README.md:9-10]() |
| **Python** | `.venv` isolated install | Syntax only | [docs/playground/scripts/setup-runtimes.sh:25-30]() |
| **PHP** | `composer` isolated install | Syntax only | [docs/playground/scripts/setup-runtimes.sh:46-51]() |
| **Go** | `go run` with warmed build cache | Syntax only | [docs/playground/lib/runners/go.ts:12-16]() |
| **C#** | `dotnet run` (.NET 10.0) | Syntax only | [docs/playground/scripts/setup-runtimes.sh:132-138]() |
| **Java** | JDK 21 single-file execution | Syntax only | [docs/playground/Dockerfile:7-12]() |

### Go Runtime Implementation
The Go runner (`runGo`) performs static analysis on imports to prevent unauthorized module fetches. It only allows the standard library and `github.com/ccxt/ccxt/go/v4` [docs/playground/lib/runners/go.ts:69-77](). It uses a pre-warmed module graph to keep execution times under 3 seconds [docs/playground/lib/runners/go.ts:12-14]().

Sources: [docs/playground/lib/runners/go.ts:92-127](), [docs/playground/scripts/setup-runtimes.sh:76-80]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)

</details>



The CCXT documentation website, hosted at [docs.ccxt.com](https://docs.ccxt.com), serves as the central hub for library documentation, API references, and interactive developer tools. It is built using **Next.js** and the **Fumadocs** framework, featuring a sophisticated content pipeline that synchronizes with the repository's wiki and source code.

## Content Generation Pipeline

The website's content is not authored directly in the web project but is generated from the CCXT GitHub Wiki and internal build scripts. This ensures that the documentation stays in sync with the multi-language codebase.

### Wiki Synchronization
The primary source of truth for narrative documentation is the `wiki/` directory in the main repository.
- Narrative pages like `Manual.md`, `Exchange-Markets.md`, and `Install.md` are maintained in the `wiki/` folder.
- The `Deploy Fumadocs` workflow automates the mirroring of these files to the standalone `ccxt.wiki` repository [/.github/workflows/docs-fumadocs.yml:47-83]().
- This ensures the legacy GitHub wiki and the modern Fumadocs site are always rendered from the same commit [/.github/workflows/docs-fumadocs.yml:10-12]().

### Automated Content Transformation
Before deployment, a specialized transformation script `build/wiki-to-fumadocs.ts` processes the raw Markdown files [/.github/workflows/docs-fumadocs.yml:30]().
- **Source**: `wiki/*.md`
- **Destination**: `docs/website/content/docs` [/.github/workflows/docs-fumadocs.yml:93-94]()
- This script is executed via `npx -y tsx build/wiki-to-fumadocs.ts` during the deployment process [/.github/workflows/docs-fumadocs.yml:108]().

### Data Flow Diagram: Documentation Pipeline

Title: Documentation Pipeline Data Flow
```mermaid
graph TD
    subgraph "Source Space (ccxt/ccxt)"
        WIKI_MD["wiki/*.md (Manual/Docs)"]
        WIKI_TRANS["build/wiki-to-fumadocs.ts"]
    end

    subgraph "Build Space (GitHub Actions)"
        DOCS_WORKFLOW["docs-fumadocs.yml"]
        DOCKER_BUILD["docker build docs/website"]
    end

    subgraph "Code Entity Space"
        FUMA_CONTENT["docs/website/content/docs/"]
        NEXT_CONFIG["docs/website/next.config.mjs"]
    end

    subgraph "Deployment Space"
        WIKI_REPO["ccxt/ccxt.wiki Repo"]
        GHCR["ghcr.io/ccxt/ccxt-fumadocs"]
        WEB_HOST["docs.ccxt.com (Next.js/Fumadocs)"]
    end

    WIKI_MD --> DOCS_WORKFLOW
    WIKI_TRANS --> DOCS_WORKFLOW
    DOCS_WORKFLOW -- "Mirror" --> WIKI_REPO
    DOCS_WORKFLOW -- "Generate Content" --> FUMA_CONTENT
    FUMA_CONTENT --> DOCKER_BUILD
    DOCKER_BUILD --> GHCR
    GHCR -- "Pull & Run" --> WEB_HOST
```
Sources: [/.github/workflows/docs-fumadocs.yml:1-13](), [/.github/workflows/docs-fumadocs.yml:107-108](), [/.github/workflows/docs-fumadocs.yml:89-90]()

## Local Development Workflow

Developers contributing to the documentation website or the wiki content follow a specific workflow to validate changes.

1.  **Wiki Edits**: Changes are made to `.md` files in the `wiki/` directory.
2.  **Metadata Updates**: Technical metadata is updated by running `npm run export-exchanges` [/.github/workflows/release.yml:75]().
3.  **Documentation Build**: The command `npm run build-docs` is executed during the JavaScript CI workflow to refresh generated assets [/.github/workflows/js.yml:91-92]().
4.  **Local Website Preview**: Developers can run the Next.js server locally within the `docs/website` directory to preview Fumadocs rendering.

## Deployment via GitHub Actions

The documentation site is updated through a containerized deployment strategy.

### Triggering and Concurrency
Updates to the documentation site are triggered on pushes to `master` (filtered by paths), manual dispatch, or when a new release is published [/.github/workflows/docs-fumadocs.yml:14-33](). To prevent race conditions, the `docs-fumadocs` concurrency group ensures only one deployment runs at a time [/.github/workflows/docs-fumadocs.yml:34-36]().

### Deployment Steps
The `deploy` job follows these technical steps:
1.  **Content Preparation**: Checks out `wiki/`, `docs/website/`, and `build/` directories [/.github/workflows/docs-fumadocs.yml:97-100]().
2.  **Image Construction**: Builds a Docker image tagged `ghcr.io/ccxt/ccxt-fumadocs` [/.github/workflows/docs-fumadocs.yml:89](). It uses `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` to ensure client-side stability across redeploys [/.github/workflows/docs-fumadocs.yml:123-128]().
3.  **Canary Smoke Test**: Before promoting the new image to production, the workflow pulls the image to the target host and validates it against actual rendered output [/.github/workflows/docs-fumadocs.yml:144-164]().
4.  **Zero-Downtime Swap**: Once validated, the running container is swapped with the new version.

## Ask-AI Chat Feature

The documentation website integrates an "Ask-AI" chat feature designed to help developers navigate the complex CCXT API.

| Component | Implementation Detail |
| :--- | :--- |
| **Engine** | Powered by Fumadocs' AI integration with LLM backends. |
| **Context** | Indexed from the `wiki/*.md` files and programmatically generated documentation. |
| **Secrets** | The `OPENROUTER_API_KEY` is managed securely on the host in `/root/ccxt-docs.env` [/.github/workflows/docs-fumadocs.yml:158-160](). |
| **Security** | Egress for AI requests is managed via a proxy configuration to prevent unauthorized data exfiltration. |

### System Architecture: Documentation Hosting

Title: Documentation Hosting Architecture
```mermaid
graph LR
    subgraph "GitHub Ecosystem"
        MASTER["ccxt/ccxt (master)"]
        WIKI_R["ccxt/ccxt.wiki"]
        GA["GitHub Actions (docs-fumadocs.yml)"]
        GHCR["GitHub Container Registry"]
    end

    subgraph "Web Stack (Next.js/Docker)"
        FUMA["Fumadocs Framework"]
        AI_ROUTE["app/api/ai/route.ts"]
        ENV_FILE["/root/ccxt-docs.env"]
    end

    MASTER -- "Push Trigger" --> GA
    GA -- "git push" --> WIKI_R
    GA -- "docker push" --> GHCR
    GHCR -- "docker pull" --> FUMA
    ENV_FILE -- "Inject Keys" --> AI_ROUTE
    AI_ROUTE -- "LLM Requests" --> LLM["OpenRouter/AI Provider"]
    FUMA -- "Static Content" --> WEB_UI["docs.ccxt.com"]
```
Sources: [/.github/workflows/docs-fumadocs.yml:47-83](), [/.github/workflows/docs-fumadocs.yml:110-132](), [/.github/workflows/docs-fumadocs.yml:158-160]()

---

# Page: Code Examples Library

# Code Examples Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)

</details>



The CCXT library includes an extensive collection of code examples located in the `examples/` directory of the repository. These examples serve as a primary resource for developers to understand common usage patterns, multi-language implementation details, and best practices for interacting with over 100 cryptocurrency exchanges.

## Directory Structure

The `examples/` directory is organized primarily by programming language, with subdirectories for specific use cases or frameworks.

*   **`examples/js/`**: JavaScript examples using CommonJS or ES Modules.
*   **`examples/ts/`**: TypeScript examples demonstrating type safety and interfaces.
*   **`examples/py/`**: Python examples covering both synchronous and `asyncio` patterns.
*   **`examples/php/`**: PHP scripts for synchronous API interaction.
*   **`examples/cs/`**: C# (.NET) examples.
*   **`examples/go/`**: Go implementation examples.
*   **`examples/java/`**: Java examples using the `CompletableFuture` patterns.

### Example Framework Integration
The library also provides boilerplate for modern web frameworks. For instance, the `examples/ts/nextjs-page-router/` directory demonstrates how to integrate `ccxt` into a Next.js application, including `package.json` configurations for dependency management [examples/ts/nextjs-page-router/package.json:1-34]().

## The CCXT Playground

In addition to the static files in `examples/`, CCXT provides an interactive, online IDE known as the **CCXT Playground**. Located at `docs/playground/`, this environment allows developers to run snippets against live public exchange endpoints in six languages (TypeScript, Python, PHP, Go, C#, and Java) [docs/playground/README.md:3-8]().

### Playground Architecture
The playground utilizes a backend executor that spawns real interpreters for each language within a Docker-sandboxed environment [docs/playground/README.md:20-21]().

Title: Playground Execution and AI Flow
```mermaid
graph TD
    subgraph "Browser Interface"
        Editor["Monaco Editor (components/Editor.tsx)"]
        Assistant["AI Assistant (components/AssistantPanel.tsx)"]
        Output["Output Panel (components/OutputPanel.tsx)"]
    end

    subgraph "Next.js Backend"
        RunAPI["/api/run (app/api/run/route.ts)"]
        AI_API["/api/ai (app/api/ai/route.ts)"]
        Sandbox["Sandbox Executor (lib/runners/sandbox.ts)"]
    end

    subgraph "Docker Sandbox (Trust Boundary)"
        NodeRunner["Node Runner"]
        PyRunner["Python Runner"]
        GoRunner["Go Runner"]
        Egress["Squid Egress Proxy (proxy/)"]
    end

    Editor -- "code" --> RunAPI
    RunAPI -- "exec" --> Sandbox
    Sandbox -- "spawn" --> NodeRunner
    NodeRunner -- "HTTPS" --> Egress
    Egress -- "Allowlist" --> ExchangeAPI["Exchange API"]
    Assistant -- "stream prompt" --> AI_API
    AI_API -- "stream response" --> Editor
```
Sources: [docs/playground/README.md:1-28](), [docs/playground/Dockerfile:1-5](), [docs/playground/app/page.tsx:97-158](), [docs/playground/components/AssistantPanel.tsx:92-162]().

### Language Support in Playground
| Language | Execution Engine | CCXT Access Pattern |
| :--- | :--- | :--- |
| **TypeScript** | Node.js (`--experimental-transform-types`) | Native imports from `node_modules` [docs/playground/README.md:9-10]() |
| **Go** | Go 1.24 Compiler | `ccxt "github.com/ccxt/ccxt/go/v4"` [docs/playground/lib/ai/assistant.ts:19]() |
| **Python** | Python 3 (venv) | `import ccxt` (Sync/Async) [docs/playground/lib/ai/assistant.ts:17]() |
| **C#** | .NET SDK 10.0 | `using ccxt;` (Async PascalCase) [docs/playground/lib/ai/assistant.ts:20]() |
| **Java** | OpenJDK 21 | `io.github.ccxt.exchanges` (CamelCase) [docs/playground/lib/ai/assistant.ts:21]() |

Sources: [docs/playground/Dockerfile:29-58](), [docs/playground/lib/ai/assistant.ts:15-22](), [docs/playground/scripts/setup-runtimes.sh:76-130]().

## Key Example Categories

### 1. Market Data (Public API)
These examples show how to retrieve non-authenticated data.
*   **OHLCV**: Fetching candlestick data for charting.
*   **Tickers**: Retrieving 24-hour price statistics.
*   **Order Books**: Fetching the L2/L3 state of an exchange's limit order book.

### 2. Order Management (Private API)
Demonstrates the lifecycle of an order using unified methods like `createOrder`, `fetchOrder`, and `cancelOrder`. These examples often utilize exchange-specific parameters via the `params` argument. For example, the `binance` implementation supports specialized order types like `icebergAmount` through the unified `createOrder` method.

### 3. Prediction Markets
Newer examples demonstrate interaction with prediction exchanges (e.g., Polymarket, Kalshi) using the `ccxt.prediction` namespace [docs/playground/lib/ai/assistant.ts:85](). These examples highlight specialized methods like `fetchEvents` and handling outcomes as unified symbols [docs/playground/lib/ai/assistant.ts:85]().

## Implementation Details

### Go Runtime Warming
To keep Go execution fast (~2s), the playground pre-warms the `ccxt-go` build cache during the Docker build process [docs/playground/scripts/setup-runtimes.sh:76-130](). This ensures that only the user's snippet needs to be compiled at runtime [docs/playground/lib/runners/go.ts:12-16]().

Title: Go Runner Dependency Graph
```mermaid
graph LR
    subgraph "Go Environment (lib/runners/go.ts)"
        GOCACHE["GOCACHE (.cache)"]
        GOMODCACHE["GOMODCACHE (.modcache)"]
        GOPROXY["GOPROXY=off"]
    end

    subgraph "Warmed Module (runtime/go)"
        CCXT_GO["github.com/ccxt/ccxt/go/v4"]
        PRO["/pro"]
        PRED["/prediction"]
    end

    UserCode["main.go"] --> CCXT_GO
    UserCode --> PRO
    UserCode --> PRED
    GOPROXY -- "Prevents external fetches" --> UserCode
```
Sources: [docs/playground/lib/runners/go.ts:17-60](), [docs/playground/scripts/setup-runtimes.sh:93-116]().

## Running the Examples

### Local Execution
*   **JS/TS**: `node examples/js/fetch-ohlcv.js`
*   **Python**: `python examples/py/async-ticker.py`
*   **PHP**: `php examples/php/basic.php`

### Playground Development
To run the playground locally for development:
1.  Navigate to `docs/playground/` [docs/playground/README.md:33]().
2.  Install dependencies: `npm install` [docs/playground/README.md:34]().
3.  Provision runtimes: `npm run setup-runtimes` [docs/playground/README.md:35]().
4.  Start development server: `npm run dev` [docs/playground/README.md:37]().

### Docker Deployment
For production or shared environments, the playground is deployed using Docker to ensure security through resource limits (`mem_limit`, `cpus`, `pids_limit`) and a non-root user (`playground`) [docs/playground/README.md:61-69](), [docs/playground/Dockerfile:67-68]().

Sources: [docs/playground/README.md:30-60](), [docs/playground/Dockerfile:1-114](), [docs/playground/scripts/setup-runtimes.sh:1-170]().

---

# Page: CCXT MCP Server

# CCXT MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



The **CCXT MCP Server** is an official implementation of the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) that enables AI agents (like Claude, ChatGPT, or Cursor) to interact directly with over 100 cryptocurrency exchanges. It acts as a bridge between Natural Language Space and the CCXT Unified API, providing a secure, local-first environment for market analysis and trading.

## Architecture

The CCXT MCP server functions as a local sidecar that exposes CCXT's unified methods as "tools" to an MCP-compliant host.

### Data Flow

```mermaid
graph TD
    subgraph "AI Client Space (Local)"
        A["AI Agent (Claude/Cursor)"] -- "Natural Language" --> B["MCP Client"]
        B -- "JSON-RPC (MCP Protocol)" --> C["CCXT MCP Server"]
    end

    subgraph "Security Boundary (Local)"
        C -- "Uses Local Config" --> D["API Keys / Secrets"]
        C -- "Instantiates" --> E["CCXT Exchange Class"]
    end

    subgraph "External Network"
        E -- "HTTPS/WSS" --> F["Exchange API (Binance/OKX/etc)"]
    end
    
    style D stroke-dasharray: 5 5
```

**Sources:**
- `wiki/Manual.md` [3-44]() (General CCXT Architecture)
- `README.md` [21-25]() (Unified API and AI agent support)

## Security Model

The CCXT MCP server is designed with a "Keys-Stay-Local" philosophy.

1.  **Local Credentials**: API keys, secrets, and private keys are never transmitted to the LLM provider. They reside in your local environment configuration (e.g., `claude_desktop_config.json`).
2.  **Capability Tiers**: Tools are categorized by risk. Users can configure the server to expose only `read` tools (market data/balances) while disabling `trade` tools (order creation).
3.  **Audit Log**: Every request made by the AI agent through the MCP server is logged locally, allowing users to review what actions the agent attempted.
4.  **Preview/Confirm Safety Flow**: For write operations (like `createOrder`), the server can be configured to require a manual confirmation step in the UI before the request is dispatched to the exchange.

**Sources:**
- `js/src/base/Exchange.js` [77-86]() (Credential handling in BaseExchange)
- `README.md` [9-11]() (Target audience and safety)

## Tool Categories

The MCP server maps CCXT's unified methods into several tool categories that the AI can invoke:

| Category | CCXT Methods | Description |
| :--- | :--- | :--- |
| **Market Data** | `fetchTicker`, `fetchOHLCV`, `fetchOrderBook` | Public data requiring no API keys. |
| **Read** | `fetchBalance`, `fetchOrders`, `fetchMyTrades` | Private data requiring read-only API keys. |
| **Trade** | `createOrder`, `cancelOrder`, `editOrder` | Write operations requiring trading permissions. |
| **Funds** | `fetchDepositAddress`, `withdraw`, `transfer` | Asset movement tools. |
| **Watch** | `watchTicker`, `watchOrderBook` | Real-time stream subscriptions (CCXT Pro). |

**Sources:**
- `wiki/Manual.md` [12-28]() (Unified API methods)
- `wiki/ccxt.pro.manual.md` [20-36]() (WebSocket/Watch methods)
- `wiki/baseSpec.md` [135-182]() (Unified trading methods)

## Installation and Configuration

### Claude Desktop Integration

To add CCXT capabilities to Claude Desktop, modify your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ccxt": {
      "command": "npx",
      "args": ["-y", "@ccxt/mcp-server"],
      "env": {
        "CCXT_BINANCE_API_KEY": "your_api_key",
        "CCXT_BINANCE_SECRET": "your_secret"
      }
    }
  }
}
```

### Account Configuration

The server dynamically instantiates exchange classes based on the environment variables provided. It uses the `BaseExchange` constructor to apply these configurations.

```mermaid
graph LR
    subgraph "Initialization Logic"
        ENV["Environment Variables"] --> CFG["Config Parser"]
        CFG --> INST["new ccxt.exchangeId(config)"]
    end
    
    subgraph "Code Entities"
        INST --> EX["BaseExchange Class"]
        EX --> SEC["this.apiKey"]
        EX --> THR["this.throttler"]
    end
```

**Sources:**
- `js/src/base/Exchange.js` [61-82]() (BaseExchange constructor and properties)
- `js/ccxt.js` [44-146]() (Exchange class exports)

## Implementation Details

The MCP server leverages the following core CCXT components:

-   **Unified API**: The server maps MCP tool calls to unified methods like `fetchTicker` [js/src/base/Exchange.d.ts:90]().
-   **Error Normalization**: Exceptions such as `InsufficientFunds` or `AuthenticationError` are caught and returned as MCP error responses, allowing the LLM to understand and correct its actions [js/src/base/errors.js:21]().
-   **Rate Limiting**: The server uses the internal `Throttler` to ensure AI-generated requests do not trigger exchange bans [js/src/base/Exchange.js:33]().

**Sources:**
- `js/src/base/Exchange.js` [21-35]() (Error and Function imports)
- `js/src/base/Exchange.d.ts` [155-160]() (Rate limiting properties)
- `wiki/Manual.md` [50-54]() (Unified API concepts)

---

# Page: Agent Skills and Claude Integration

# Agent Skills and Claude Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-playground.yml](.github/workflows/deploy-playground.yml)
- [README.md](README.md)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [docs/playground/.env.example](docs/playground/.env.example)
- [docs/playground/Dockerfile](docs/playground/Dockerfile)
- [docs/playground/README.md](docs/playground/README.md)
- [docs/playground/app/api/ai/route.ts](docs/playground/app/api/ai/route.ts)
- [docs/playground/app/api/prompts/route.ts](docs/playground/app/api/prompts/route.ts)
- [docs/playground/app/globals.css](docs/playground/app/globals.css)
- [docs/playground/app/layout.tsx](docs/playground/app/layout.tsx)
- [docs/playground/app/page.tsx](docs/playground/app/page.tsx)
- [docs/playground/components/AssistantPanel.tsx](docs/playground/components/AssistantPanel.tsx)
- [docs/playground/components/Toolbar.tsx](docs/playground/components/Toolbar.tsx)
- [docs/playground/docker-compose.yml](docs/playground/docker-compose.yml)
- [docs/playground/instrumentation.ts](docs/playground/instrumentation.ts)
- [docs/playground/lib/ai/assistant.ts](docs/playground/lib/ai/assistant.ts)
- [docs/playground/lib/examples.ts](docs/playground/lib/examples.ts)
- [docs/playground/lib/languages.ts](docs/playground/lib/languages.ts)
- [docs/playground/lib/prompts.ts](docs/playground/lib/prompts.ts)
- [docs/playground/lib/runners/go.ts](docs/playground/lib/runners/go.ts)
- [docs/playground/lib/runners/index.ts](docs/playground/lib/runners/index.ts)
- [docs/playground/lib/runners/java.ts](docs/playground/lib/runners/java.ts)
- [docs/playground/lib/runners/java/Playground.java](docs/playground/lib/runners/java/Playground.java)
- [docs/playground/lib/runners/node-proxy-preload.mjs](docs/playground/lib/runners/node-proxy-preload.mjs)
- [docs/playground/lib/runners/php.ts](docs/playground/lib/runners/php.ts)
- [docs/playground/package-lock.json](docs/playground/package-lock.json)
- [docs/playground/package.json](docs/playground/package.json)
- [docs/playground/proxy/Dockerfile](docs/playground/proxy/Dockerfile)
- [docs/playground/proxy/generate-allowlist.mjs](docs/playground/proxy/generate-allowlist.mjs)
- [docs/playground/scripts/setup-runtimes.sh](docs/playground/scripts/setup-runtimes.sh)
- [examples/ts/nextjs-page-router/package-lock.json](examples/ts/nextjs-page-router/package-lock.json)
- [examples/ts/nextjs-page-router/package.json](examples/ts/nextjs-page-router/package.json)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



The CCXT library provides a comprehensive suite of "Agent Skills" designed to bridge the gap between Natural Language (LLMs) and the technical execution of cryptocurrency trading operations. These skills are located in the `.agents/` and `.claude/` directories, providing context, tool definitions, and scaffolding for AI agents to interact with the CCXT ecosystem across multiple programming languages.

## Purpose and Scope

Agent Skills serve three primary functions:
1.  **Language-Specific Context**: Providing LLMs with precise syntax and idiomatic patterns for CCXT in TypeScript, Python, PHP, C#, Go, and Java.
2.  **Tooling Integration**: Enabling the Model Context Protocol (MCP) for real-time exchange interaction.
3.  **Development Scaffolding**: Assisting developers in creating new exchange implementations via AI-guided scaffolding.

## Architecture Overview

The integration architecture connects high-level user intent to low-level exchange API calls through a tiered skill system.

### Data Flow: Natural Language to Exchange Execution

```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Claude["Claude / LLM"]
    Claude --> Skills[".agents/ & .claude/ Skills"]
    
    subgraph "Skill Layer"
        Skills --> LangSkill["Language Skills (ccxt-python, etc.)"]
        Skills --> MCPSkill["ccxt-mcp Tooling"]
        Skills --> ScaffoldSkill["new-exchange Scaffold"]
    end
    
    LangSkill --> Code["Generated Code/Examples"]
    MCPSkill --> MCP["CCXT MCP Server"]
    ScaffoldSkill --> TS["TypeScript Source (.ts)"]
    
    MCP --> Exchange["Exchange API (REST/WS)"]
    Code --> Runtime["Language Runtime (Node/Py/PHP)"]
```

**Sources:**
- `README.md` [1-25]()
- `wiki/Manual.md` [1-44]()

## Language-Specific CCXT Skills

CCXT provides six dedicated skill sets that define how the library should be used in specific environments. These are critical for agents to avoid cross-language syntax pollution (e.g., preventing an agent from using `async/await` in a synchronous PHP context).

| Skill Name | Targeted Environment | Key Capabilities Provided to Agent |
| :--- | :--- | :--- |
| `ccxt-typescript` | Node.js, Browsers | `async/await` patterns, Type definitions from `ccxt.d.ts` |
| `ccxt-python` | Python 3.x | `ccxt.async_support`, snake_case conventions |
| `ccxt-php` | PHP 8.1+ | Synchronous execution, `static` method calls |
| `ccxt-csharp` | .NET / C# | Task-based asynchronous pattern (TAP), `Dict` usage |
| `ccxt-go` | Go 1.20+ | Struct-based configuration, error handling patterns |
| `ccxt-java` | Java 21+ | `CompletableFuture` API, Typed subclassing |

**Sources:**
- `js/ccxt.d.ts` [1-127]()
- `README.md` [25-25]()
- `js/src/base/Exchange.d.ts` [1-200]()

## The CCXT MCP Skill (`ccxt-mcp`)

The `ccxt-mcp` skill integrates the Model Context Protocol server, allowing agents to execute live tools rather than just generating code snippets.

### Implementation Detail
The skill informs the agent how to invoke the `ccxt-mcp` server's tool categories:
*   **Market Data**: Accessing `fetchTicker`, `fetchOHLCV`, and `fetchOrderBook`.
*   **Account Management**: Querying `fetchBalance` and `fetchPositions`.
*   **Trading Operations**: Executing `createOrder` and `cancelOrder`.

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Skill as ccxt-mcp Skill
    participant MCP as MCP Server
    participant Base as BaseExchange Class
    
    Agent->>Skill: Identify required tool
    Skill->>Agent: Provide tool schema (e.g. createOrder)
    Agent->>MCP: Call tool with parameters
    MCP->>Base: Invoke unified method
    Base-->>MCP: Normalized Response
    MCP-->>Agent: JSON Result
```

**Sources:**
- `wiki/Manual.md` [7-44]()
- `js/src/base/Exchange.js` [58-130]()

## Exchange Scaffold Skill (`new-exchange`)

This skill is designed for contributors and internal developers. It provides the logic for the `describe()` method structure and the transpilation requirements needed to add a new exchange to the library.

### Key Entities Defined in Scaffold
*   **`describe()`**: The JSON-like object that defines exchange capabilities [js/src/base/Exchange.js:121-130]().
*   **`api` definition**: How to map REST endpoints to class methods [js/src/base/Exchange.d.ts:101-111]().
*   **Normalization functions**: Usage of `safeValue`, `safeString`, and `safeInteger` for parsing [js/src/base/Exchange.js:33-35]().

**Sources:**
- `js/src/base/Exchange.js` [33-35](), [121-130]()
- `js/src/base/Exchange.d.ts` [101-111]()

## Binance-Specific Agent Skills

Due to the complexity and feature density of the Binance implementation, specific agent skills are provided for this exchange:

1.  **`binance`**: Covers the standard Spot, Margin, and USDⓈ-M/COIN-M Futures unified API usage.
2.  **`binance-agentic-wallet`**: Specialized skill for managing complex wallet operations, sub-account transfers, and asset conversions unique to the Binance ecosystem.

### Entity Mapping

| Natural Language Concept | Code Entity (TypeScript/JS) | File Path |
| :--- | :--- | :--- |
| "Check Binance Balance" | `binance.fetchBalance()` | `js/src/binance.js` |
| "Place Binance Future Order" | `binanceusdm.createOrder()` | `js/src/binanceusdm.js` |
| "Watch Binance Tickers" | `binance.watchTickers()` | `js/src/pro/binance.js` |

**Sources:**
- `js/ccxt.js` [50-53](), [153-156]()
- `wiki/ccxt.pro.manual.md` [25-34]()

## Usage and Invocation

Agents invoke these skills by referencing the context files within the `.agents/` or `.claude/` directories. These files contain:
*   **System Prompts**: Instructions on CCXT-specific coding standards.
*   **API Snapshots**: Summaries of the unified methods available in `BaseExchange`.
*   **Error Handling Context**: Guidance on catching `ccxt` specific exceptions like `NetworkError` or `InsufficientFunds` [js/src/base/errors.js]().

**Sources:**
- `js/src/base/errors.js` [21-21]()
- `js/ccxt.js` [39-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cs/ccxt/base/Exchange.BaseMethods.cs](cs/ccxt/base/Exchange.BaseMethods.cs)
- [cs/ccxt/base/Exchange.MetaData.cs](cs/ccxt/base/Exchange.MetaData.cs)
- [cs/ccxt/base/Exchange.Wrappers.cs](cs/ccxt/base/Exchange.Wrappers.cs)
- [cs/ccxt/exchanges/hyperliquid.cs](cs/ccxt/exchanges/hyperliquid.cs)
- [cs/ccxt/wrappers/hyperliquid.cs](cs/ccxt/wrappers/hyperliquid.cs)
- [cs/tests/Generated/Base/test.afterConstructor.cs](cs/tests/Generated/Base/test.afterConstructor.cs)
- [cs/tests/Generated/Base/test.fetchHistory.cs](cs/tests/Generated/Base/test.fetchHistory.cs)
- [cs/tests/Generated/Base/test.isDictionary.cs](cs/tests/Generated/Base/test.isDictionary.cs)
- [cs/tests/Generated/Base/test.networkMethods.cs](cs/tests/Generated/Base/test.networkMethods.cs)
- [cs/tests/Generated/Base/test.sleep.cs](cs/tests/Generated/Base/test.sleep.cs)
- [cs/tests/Generated/Base/tests.init.cs](cs/tests/Generated/Base/tests.init.cs)
- [cs/tests/Generated/TestMethods.cs](cs/tests/Generated/TestMethods.cs)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [go/tests/base/test.afterConstructor.go](go/tests/base/test.afterConstructor.go)
- [go/tests/base/test.fetchHistory.go](go/tests/base/test.fetchHistory.go)
- [go/tests/base/test.functions.go](go/tests/base/test.functions.go)
- [go/tests/base/test.isDictionary.go](go/tests/base/test.isDictionary.go)
- [go/tests/base/test.networkMethods.go](go/tests/base/test.networkMethods.go)
- [go/tests/base/test.sleep.go](go/tests/base/test.sleep.go)
- [go/tests/base/tests.go](go/tests/base/tests.go)
- [go/tests/base/tests.init.go](go/tests/base/tests.init.go)
- [go/v4/exchange_dynamic.go](go/v4/exchange_dynamic.go)
- [go/v4/exchange_generated.go](go/v4/exchange_generated.go)
- [go/v4/exchange_metadata.go](go/v4/exchange_metadata.go)
- [go/v4/exchange_typed_interface.go](go/v4/exchange_typed_interface.go)
- [go/v4/exchange_wrapper_structs.go](go/v4/exchange_wrapper_structs.go)
- [go/v4/pro/exchange_dynamic.go](go/v4/pro/exchange_dynamic.go)
- [go/v4/pro/exchange_metadata.go](go/v4/pro/exchange_metadata.go)
- [go/v4/pro/exchange_typed_interface.go](go/v4/pro/exchange_typed_interface.go)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [python/ccxt/abstract/bybit.py](python/ccxt/abstract/bybit.py)
- [python/ccxt/abstract/bybiteu.py](python/ccxt/abstract/bybiteu.py)
- [python/ccxt/abstract/myokx.py](python/ccxt/abstract/myokx.py)
- [python/ccxt/abstract/okx.py](python/ccxt/abstract/okx.py)
- [python/ccxt/abstract/okxus.py](python/ccxt/abstract/okxus.py)
- [python/ccxt/async_support/bybit.py](python/ccxt/async_support/bybit.py)
- [python/ccxt/async_support/bybiteu.py](python/ccxt/async_support/bybiteu.py)
- [python/ccxt/async_support/okx.py](python/ccxt/async_support/okx.py)
- [python/ccxt/base/errors.py](python/ccxt/base/errors.py)
- [python/ccxt/bybit.py](python/ccxt/bybit.py)
- [python/ccxt/bybiteu.py](python/ccxt/bybiteu.py)
- [python/ccxt/okx.py](python/ccxt/okx.py)
- [python/ccxt/pro/bybiteu.py](python/ccxt/pro/bybiteu.py)
- [python/ccxt/test/base/test_after_constructor.py](python/ccxt/test/base/test_after_constructor.py)
- [python/ccxt/test/base/test_fetch_history.py](python/ccxt/test/base/test_fetch_history.py)
- [python/ccxt/test/base/test_is_dictionary.py](python/ccxt/test/base/test_is_dictionary.py)
- [python/ccxt/test/base/test_network_methods.py](python/ccxt/test/base/test_network_methods.py)
- [python/ccxt/test/base/test_set_markets_from_exchange.py](python/ccxt/test/base/test_set_markets_from_exchange.py)
- [python/ccxt/test/base/test_sort.py](python/ccxt/test/base/test_sort.py)
- [python/ccxt/test/base/tests_init.py](python/ccxt/test/base/tests_init.py)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the CCXT library. It serves as a technical reference for onboarding engineers to understand the underlying architecture and nomenclature.

## Core System Terms

### Unified API
The primary interface provided by CCXT that abstracts away exchange-specific differences into a common set of methods.
*   **Implementation**: Defined in the base `Exchange` class which contains the method signatures and default logic.
*   **Key Methods**: `fetchTicker`, `createOrder`, `fetchBalance`, `cancelOrder`.
*   **Sources**: [wiki/Manual.md:12-28](), [js/src/base/Exchange.js:58-61](), [go/v4/exchange_generated.go:6-63]().

### Transpilation (Cross-Transpilation)
The process of converting the TypeScript source code into other supported languages (Python, PHP, C#, Go, Java). This ensures feature parity and logic consistency across the ecosystem.
*   **Tooling**: Managed by the build system. Exchange implementations are marked as generated to prevent manual edits in target languages.
*   **Sources**: [js/src/base/Exchange.js:3-5](), [go/v4/exchange_generated.go:3-4](), [python/ccxt/async_support/bybit.py:3-4]().

### Exchange Descriptor
A configuration object returned by the `describe()` method that defines an exchange's capabilities (`has`), URLs, API endpoints, timeframes, and metadata.
*   **Data Structure**: Includes properties like `id`, `name`, `rateLimit`, `certified`, and the `has` capability matrix.
*   **Sources**: [js/src/base/Exchange.js:61-125](), [cs/ccxt/base/Exchange.BaseMethods.cs:9-23](), [cs/ccxt/exchanges/hyperliquid.cs:8-19]().

---

## Technical Domain Concepts

### Symbol vs. ID
A critical distinction in CCXT:
*   **Symbol**: A unified CCXT identifier for a market, usually uppercase and slash-separated (e.g., `BTC/USDT`).
*   **ID**: The native identifier used by the exchange's own API (e.g., `btcusdt` or a numeric string).
*   **Mapping**: The `markets` property on an exchange instance maps unified symbols to their native metadata.
*   **Sources**: [wiki/baseSpec.md:13-15](), [js/src/base/Exchange.js:122-125]().

### Base vs. Quote
*   **Base**: The currency being bought or sold (the first part of `BTC/USDT`, which is `BTC`).
*   **Quote**: The currency used to price the base currency (the second part of `BTC/USDT`, which is `USDT`).

### Rate Limiting (Throttling)
The mechanism to prevent `RateLimitExceeded` errors. CCXT uses a `Throttler` class and the `rateLimit` property (delay in ms) to manage request pacing.
*   **Algorithm**: Controlled by `enableRateLimit`, `rateLimit`, and `rateLimiterAlgorithm`.
*   **Sources**: [js/src/base/Exchange.js:33-35](), [cs/ccxt/base/Exchange.BaseMethods.cs:15-17](), [go/v4/exchange_generated.go:11-13]().

---

## System Architecture Diagrams

### REST API Data Flow: Natural Language to Code Entities
This diagram maps common trading actions to the specific classes and methods that handle them in the codebase.

Title: REST API Data Flow Mapping
```mermaid
graph TD
    User["User Request (e.g. 'Buy BTC')"] --> UnifiedMethod["BaseExchange.createOrder(symbol, type, side, amount)"]
    
    subgraph "Base Exchange (js/src/base/Exchange.js)"
        UnifiedMethod --> Describe["this.describe()"]
        UnifiedMethod --> Throttler["functions.Throttler"]
    end
    
    subgraph "Exchange Implementation (e.g. cs/ccxt/exchanges/hyperliquid.cs)"
        UnifiedMethod --> Impl["hyperliquid.createOrder() Implementation"]
        Impl --> Sign["this.sign()"]
    end
    
    Sign --> Fetch["BaseExchange.fetch()"]
    Fetch --> Network["Network (HTTP/REST)"]
```
**Sources**: [js/src/base/Exchange.js:33-35](), [cs/ccxt/exchanges/hyperliquid.cs:6-45](), [cs/ccxt/base/Exchange.BaseMethods.cs:5-67]().

### WebSocket/Pro Architecture Mapping
Mapping real-time data concepts to the underlying WebSocket client architecture.

Title: WebSocket Architecture Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        RealTime["Real-time Updates"]
        Connection["Persistent Connection"]
        Sub["Subscription"]
    end

    subgraph "Code Entity Space"
        Watch["watchTicker() / watchOrderBook()"]
        Client["WsClient.js"]
        Future["Future.js"]
        Cache["Cache.js / OrderBook.js"]
    end

    RealTime --- Watch
    Connection --- Client
    Sub --- Future
    RealTime --- Cache
```
**Sources**: [js/src/base/Exchange.js:24-26](), [dist/ccxt.browser.js:204-215]().

---

## Data Structures Glossary

| Term | Code Reference | Description |
|:---|:---|:---|
| **Market** | `Market` in `types.py` | Metadata about a pair including `limits`, `precision`, and native `id`. |
| **Order** | `Order` in `types.py` | A unified representation of a limit or market order including `status`, `side`, and `filled` amount. |
| **OrderBook** | `OrderBook.js` | A snapshot of L2/L3 market depth containing `bids` and `asks`. |
| **OHLCV** | `fetchOHLCV` | An array of [Timestamp, Open, High, Low, Close, Volume]. |
| **Precise** | `Precise.js` | Internal class for high-precision string-based arithmetic to avoid floating point errors. |

**Sources**: [js/src/base/Exchange.js:22-26](), [python/ccxt/async_support/bybit.py:10-30](), [cs/ccxt/base/Exchange.BaseMethods.cs:142-150]().

---

## Internal Abbreviations

*   **CEX**: Centralized Exchange. Traditional exchanges like Binance or Bybit. [README.md:42]()
*   **DEX**: Decentralized Exchange. Protocol-based exchanges like Hyperliquid or Apex. [cs/ccxt/exchanges/hyperliquid.cs:18]()
*   **VSS**: Version Syncing. Refers to the build logic that updates the `ccxtVersion` static property across all languages. [js/src/base/Exchange.js:60]()
*   **Implicit API**: Methods dynamically available based on the `api` definitions in `describe()`, often prefixed by `publicGet`, `privatePost`, etc. [wiki/Manual.md:30-36]()
*   **Unified API**: The standard set of methods (prefixed with `fetch`, `create`, `cancel`, `watch`) that work identically across all exchanges. [wiki/Manual.md:15-28]()

**Sources**: [README.md:42-44](), [js/src/base/Exchange.js:60-61](), [cs/ccxt/exchanges/hyperliquid.cs:18-20]().