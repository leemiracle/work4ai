<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 8 Language-Specific Implementation Details · fetched 2026-11-12 -->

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

