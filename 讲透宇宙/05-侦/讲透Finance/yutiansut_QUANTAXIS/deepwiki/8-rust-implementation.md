<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 8 Rust Implementation · fetched 2026-11-12 -->

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [README.md](README.md)
- [qapro-rs/Cargo.toml](qapro-rs/Cargo.toml)
- [qapro-rs/examples/backtest.rs](qapro-rs/examples/backtest.rs)
- [qapro-rs/examples/factorplayground.rs](qapro-rs/examples/factorplayground.rs)
- [qapro-rs/examples/qafactor.rs](qapro-rs/examples/qafactor.rs)
- [qapro-rs/readme.md](qapro-rs/readme.md)
- [qapro-rs/src/parsers/engine.rs](qapro-rs/src/parsers/engine.rs)
- [qapro-rs/src/parsers/mod.rs](qapro-rs/src/parsers/mod.rs)
- [qapro-rs/src/parsers/parser/func.rs](qapro-rs/src/parsers/parser/func.rs)
- [qapro-rs/src/qadatastruct/factorstruct.rs](qapro-rs/src/qadatastruct/factorstruct.rs)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The Rust implementation of QUANTAXIS, known as **QAPRO-RS** or **QARS2**, provides a high-performance core designed to leverage Rust's speed, safety, and concurrency features. Starting with version 2.1.0, this core is integrated directly into the main QUANTAXIS framework via bridge layers, offering up to 100x performance improvements for account operations and 10x for backtesting [README.md:22-30]().

## Hybrid Architecture

QUANTAXIS uses a hybrid architecture where the high-level strategy logic remains in Python, while performance-critical components are offloaded to Rust. This is achieved through two primary bridge modules:

1.  **QARSBridge**: A Python wrapper for the Rust core (QARS2) using PyO3 bindings. It provides high-performance versions of `QARSAccount` and `QARSBacktest` [QUANTAXIS/QARSBridge/__init__.py:1-22]().
2.  **QADataBridge**: A zero-copy data transfer layer based on `QADataSwap`. It enables high-speed communication between Python, Rust, and C++ using Apache Arrow and Shared Memory [README.md:127-143]().

### Bridge Component Mapping

The following diagram maps the Python bridge entities to their underlying Rust implementations and communication protocols.

**Bridge Entity Mapping**
```mermaid
graph LR
    subgraph "Python Space (QUANTAXIS)"
        QA_Acc["QARSAccount (Python)"]
        QA_BT["QARSBacktest (Python)"]
        QA_DB["QADataBridge (Python)"]
    end

    subgraph "Rust Space (QAPRO-RS / QARS2)"
        R_Acc["QA_QIFIAccount (Rust Struct)"]
        R_BT["QARSBacktest (Rust Engine)"]
        R_DS["QADataStruct (Polars/Arrow)"]
    end

    subgraph "Communication Layer"
        PyO3["PyO3 Bindings"]
        DataSwap["QADataSwap (Shared Memory)"]
    end

    QA_Acc -- "Wraps via PyO3" --> R_Acc
    QA_BT -- "Wraps via PyO3" --> R_BT
    QA_DB -- "Zero-copy via Arrow" --> DataSwap
    DataSwap -- "Memory Mapping" --> R_DS
```
Sources: [QUANTAXIS/QARSBridge/__init__.py:35-43](), [QUANTAXIS/QARSBridge/qars_account.py:17-25](), [setup.py:159-169]()

## Core Rust Components

The Rust implementation is organized into several crates and modules that handle the heavy lifting of the framework.

### QARSBridge Integration
The `QARSBridge` module allows Python users to benefit from Rust performance with minimal code changes. It includes an automatic fallback mechanism: if the `qars3` Rust library is not detected, it reverts to standard Python implementations [QUANTAXIS/QARSBridge/__init__.py:35-55]().

*   **QARSAccount**: A Rust-implemented account system that is 100% compatible with the QIFI protocol. It reduces account creation time from 50ms to 0.5ms [QUANTAXIS/QARSBridge/qars_account.py:1-13]().
*   **QARSBacktest**: A Rust-accelerated backtesting engine that significantly reduces memory overhead and execution time [README.md:106-110]().

### Rust Crate Structure
The `qapro-rs` implementation relies on a modern stack including `Polars` for dataframes, `Actix` for asynchronous runtimes, and `Serde` for serialization [qapro-rs/Cargo.toml:14-55]().

| Module | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `qaconnector` | High-speed data retrieval from ClickHouse/MongoDB | [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:45-445]() |
| `qadatastruct` | Polars-based data structures (StockDay, StockAdj) | [qapro-rs/src/qadatastruct/stockday.rs:1-207]() |
| `qaaccount` | Core account logic, position management, and QIFI sync | [qapro-rs/src/qaaccount/account.rs:1-100]() |
| `qafactor` | Factor calculation and backtesting logic | [qapro-rs/src/qafactor/factorbacktest.rs:1-447]() |
| `parsers` | PQL (QUANTAXIS Query Language) and expression evaluation | [qapro-rs/src/parsers/mod.rs:1-10]() |

Sources: [qapro-rs/Cargo.toml:86-141](), [qapro-rs/readme.md:1-20]()

## Data and Factor Analysis

The Rust implementation leverages the `Polars` library for extremely fast data manipulation. This is particularly evident in factor analysis where stock data and factor data are joined and ranked [qapro-rs/examples/factorplayground.rs:55-81]().

### High-Performance Data Pipeline
The following diagram illustrates the high-performance data flow using the Rust core.

**Rust Data Flow (Code Space)**
```mermaid
flowchart TD
    subgraph "Persistence"
        CK["ClickHouse (QACKClient)"]
        PQ["Parquet (Local Cache)"]
    end

    subgraph "Rust Processing (qapro-rs)"
        DS["QADataStruct_StockDay"]
        FCT["QADataStruct_Factor"]
        Lazy["Polars LazyFrame (pct_change, groupby)"]
    end

    subgraph "Execution"
        ACC["QA_Account (Rust)"]
    end

    CK -- "async fetch" --> DS
    PQ -- "new_from_parquet" --> DS
    DS -- "JoinType::Inner" --> Lazy
    FCT -- "factor data" --> Lazy
    Lazy -- "collect()" --> ACC
    ACC -- "settle()" --> ACC
```
Sources: [qapro-rs/examples/factorplayground.rs:25-70](), [qapro-rs/examples/backtest.rs:27-60]()

## Sub-pages

### [Rust Data Connectors](#8.1)
Covers the technical details of the ClickHouse (`ckclient.rs`) and MongoDB (`mongoclient.rs`) connectors, the Arrow-based `QADataBridge` for zero-copy transfers, and the internal `QADataStruct` types in Rust.
For details, see [Rust Data Connectors](#8.1).

### [Factor Analysis in Rust](#8.2)
Covers the `qafactor` module, the WebSocket-based `qahandlers` API, the PQL query language parser, and the high-performance backtesting engine logic exposed through `QARSBridge`.
For details, see [Factor Analysis in Rust](#8.2).

## Performance Summary

| Operation | Python (Standard) | Rust (QARS2) | Improvement |
| :--- | :--- | :--- | :--- |
| Account Creation | 50 ms | 0.5 ms | 100x |
| Order Processing | 5 ms | 0.05 ms | 100x |
| 10-Year Day Backtest | 30 s | 3 s | 10x |
| Memory Usage | High | -90% | 10x |

Sources: [README.md:22-30](), [QUANTAXIS/QARSBridge/qars_account.py:4-9]()

---

