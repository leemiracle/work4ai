<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 2 Installation Guide · fetched 2026-11-12 -->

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

