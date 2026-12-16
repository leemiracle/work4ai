<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 10 Testing Framework · fetched 2026-11-12 -->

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

