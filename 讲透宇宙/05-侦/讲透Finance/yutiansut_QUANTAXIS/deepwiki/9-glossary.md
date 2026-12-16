<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [QUANTAXIS/QACmd/__init__.py](QUANTAXIS/QACmd/__init__.py)
- [QUANTAXIS/QAData/QADataStruct.py](QUANTAXIS/QAData/QADataStruct.py)
- [QUANTAXIS/QAData/__init__.py](QUANTAXIS/QAData/__init__.py)
- [QUANTAXIS/QAData/base_datastruct.py](QUANTAXIS/QAData/base_datastruct.py)
- [QUANTAXIS/QAData/data_fq.py](QUANTAXIS/QAData/data_fq.py)
- [QUANTAXIS/QAData/data_resample.py](QUANTAXIS/QAData/data_resample.py)
- [QUANTAXIS/QAFactor/__init__.py](QUANTAXIS/QAFactor/__init__.py)
- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAFetch/QAQuery.py](QUANTAXIS/QAFetch/QAQuery.py)
- [QUANTAXIS/QAFetch/QAQuery_Advance.py](QUANTAXIS/QAFetch/QAQuery_Advance.py)
- [QUANTAXIS/QAFetch/QATdx.py](QUANTAXIS/QAFetch/QATdx.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/main.py](QUANTAXIS/QASU/main.py)
- [QUANTAXIS/QASU/save_tdx.py](QUANTAXIS/QASU/save_tdx.py)
- [QUANTAXIS/QAUtil/QABar.py](QUANTAXIS/QAUtil/QABar.py)
- [QUANTAXIS/QAUtil/QACfg.py](QUANTAXIS/QAUtil/QACfg.py)
- [QUANTAXIS/QAUtil/QACode.py](QUANTAXIS/QAUtil/QACode.py)
- [QUANTAXIS/QAUtil/QACsv.py](QUANTAXIS/QAUtil/QACsv.py)
- [QUANTAXIS/QAUtil/QADate.py](QUANTAXIS/QAUtil/QADate.py)
- [QUANTAXIS/QAUtil/QADate_trade.py](QUANTAXIS/QAUtil/QADate_trade.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [QUANTAXIS/QAUtil/__init__.py](QUANTAXIS/QAUtil/__init__.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions and technical implementation details for core terms, abbreviations, and domain-specific concepts within the QUANTAXIS framework.

## Core System Architecture

### QARS (QUANTAXIS Rust System)
The high-performance core implemented in Rust. Version 2.1 introduces `QARS2` which provides a significant performance leap (up to 100x) for account operations and backtesting [README.md:16-29](). It is integrated into the Python environment via `qars3` (PyO3 bindings) [QUANTAXIS/__init__.py:38-44]().

### QIFI (QUANTAXIS Interactive Financial Interface)
A unified protocol for account communication and data exchange. It ensures 100% consistency across Python, Rust, and C++ implementations [README.md:183-194]().
*   **Code Entity**: `QifiAccount` [QUANTAXIS/QIFI/QifiAccount.py:1-10]().
*   **Bridge**: `QARSAccount` in the bridge layer automatically utilizes the Rust implementation if available, falling back to Python otherwise [QUANTAXIS/QARSBridge/qars_account.py:1-20]().

### QADataBridge
A zero-copy data transfer layer powered by `qadataswap`. It facilitates high-speed communication between Python and Rust/C++ processes using Apache Arrow and Shared Memory [README.md:127-142]().
*   **Key Function**: `convert_pandas_to_polars` [README.md:146-150]().
*   **Shared Memory**: `SharedMemoryWriter` and `SharedMemoryReader` [README.md:153-162]().

### Natural Language to Code Entity Map: Framework Core
The following diagram maps high-level framework concepts to their specific class and module implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["High Performance Core"]
        B["Unified Account Protocol"]
        C["Zero-Copy Data Layer"]
        D["Market Simulation"]
    end

    subgraph "Code Entity Space"
        A --> "qars3 (Rust Core)"
        B --> "QifiAccount (QIFI/QifiAccount.py)"
        C --> "QADataBridge (QADataBridge/)"
        D --> "QAMarket (QAMarket/)"
    end

    "qars3 (Rust Core)" --- "QARSAccount (QARSBridge/qars_account.py)"
    "QADataBridge (QADataBridge/)" --- "qadataswap (External Crate)"
```
Sources: [QUANTAXIS/__init__.py:38-52](), [README.md:98-142](), [setup.py:98-99]()

---

## Data Domain Concepts

### QADataStruct
The fundamental multi-security data container in QUANTAXIS. It wraps `pandas.DataFrame` objects to provide financial-specific methods like resampling and price adjustment [QUANTAXIS/QAData/QADataStruct.py:114-127]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BFQ** | Base Fully Qualified (No Adjustment). The raw price data. | [QUANTAXIS/QAData/QADataStruct.py:120]() |
| **QFQ** | Quick Forward Quantity (Forward Adjustment). Adjusted for splits/dividends relative to current price. | [QUANTAXIS/QAData/QADataStruct.py:145-177]() |
| **HFQ** | History Forward Quantity (Backward Adjustment). Adjusted relative to IPO price. | [QUANTAXIS/QAData/QADataStruct.py:194-205]() |
| **XDXR** | Ex-Dividend Ex-Rights. Data used to calculate adjustment factors. | [QUANTAXIS/QAData/QADataStruct.py:50]() |

### Data Resampling
The process of converting high-frequency data (e.g., 1min) to lower-frequency data (e.g., 5min, Daily).
*   **Logic**: Handled by `QA_data_min_resample` and `QA_data_day_resample` [QUANTAXIS/QAData/data_resample.py:1-50]().
*   **Types**: Supports Stock, Future, and Cryptocurrency [QUANTAXIS/QAData/QADataStruct.py:51-58]().

### Best IP Selection
A mechanism in `QATdx` that pings multiple TongDaxin (TDX) servers to find the lowest latency connection for data fetching [QUANTAXIS/QAFetch/QATdx.py:108-160]().

---

## Trading and Position Management

### Position State Variables
The `QA_Position` class tracks granular details for both Stock (T+1) and Futures (T+0) markets [QUANTAXIS/QAMarket/QAPosition.py:17-67]().

*   **volume_long_today**: Quantity of long positions opened today [QUANTAXIS/QAMarket/QAPosition.py:25]().
*   **volume_long_his**: Quantity of long positions carried over from previous days [QUANTAXIS/QAMarket/QAPosition.py:26]().
*   **frozen**: Quantity locked due to pending sell orders or margin requirements [QUANTAXIS/QAMarket/QAPosition.py:30-33]().
*   **position_cost**: The cost based on mark-to-market (逐日盯市) settlement prices [QUANTAXIS/QAMarket/QAPosition.py:45-46]().

### Order Lifecycle
Orders transition through several states defined in `QAParameter`:
1.  **NEW**: Created but not yet sent.
2.  **QUEUED**: Sent to broker/exchange and waiting in the order book.
3.  **SUCCESS_PART / SUCCESS_ALL**: Partially or fully filled.
4.  **CANCEL_PART / CANCEL_ALL**: Cancelled by user or system.
*   **Source**: [QUANTAXIS/QAUtil/QAParameter.py:10-12](), [QUANTAXIS/QAMarket/QAOrder.py:1-20]().

### Natural Language to Code Entity Map: Data & Trading
This diagram shows how data flows from external sources into the internal position management system.

```mermaid
graph LR
    subgraph "External Sources"
        TDX["TDX (TongDaxin)"]
        Mongo["MongoDB Collections"]
    end

    subgraph "Data Transformation"
        Fetcher["QA_fetch_stock_day (QAFetch/QAQuery.py)"]
        DS["QA_DataStruct_Stock_day (QAData/QADataStruct.py)"]
    end

    subgraph "Trading Logic"
        POS["QA_Position (QAMarket/QAPosition.py)"]
        PRESET["MARKET_PRESET (QAMarket/market_preset.py)"]
    end

    TDX --> Fetcher
    Fetcher --> DS
    DS --> POS
    PRESET -.->|"Tick Size/Margin"| POS
```
Sources: [QUANTAXIS/QAFetch/QAQuery.py:55-135](), [QUANTAXIS/QAData/QADataStruct.py:114-142](), [QUANTAXIS/QAMarket/QAPosition.py:122-150]()

---

## Infrastructure and Utilities

### QAEngine
An asynchronous event-driven engine used for task scheduling and market data distribution [QUANTAXIS/__init__.py:107-117]().
*   **QA_Event**: The base message object [QUANTAXIS/QAEngine/__init__.py:113]().
*   **QA_Worker**: The consumer that processes events [QUANTAXIS/QAEngine/__init__.py:116]().

### QAPubSub
A messaging subsystem based on RabbitMQ for 1-N and N-N message distribution, primarily used for real-time order flows and distributed computing [README.md:222-228]().

### MARKET_PRESET
A configuration system providing metadata for financial instruments, including:
*   **unit_table**: Contract multiplier (e.g., 10 for Gold futures) [QUANTAXIS/QAMarket/QAPosition.py:133]().
*   **price_tick**: Minimum price fluctuation [QUANTAXIS/QAMarket/QAPosition.py:134]().
*   **commission_coeff**: Fee rates for trading [QUANTAXIS/QAMarket/QAPosition.py:138-141]().

Sources:
- [QUANTAXIS/__init__.py:38-117]()
- [README.md:16-246]()
- [QUANTAXIS/QAData/QADataStruct.py:114-213]()
- [QUANTAXIS/QAFetch/QATdx.py:108-160]()
- [QUANTAXIS/QAMarket/QAPosition.py:17-192]()
- [QUANTAXIS/QAUtil/QAParameter.py:1-12]()