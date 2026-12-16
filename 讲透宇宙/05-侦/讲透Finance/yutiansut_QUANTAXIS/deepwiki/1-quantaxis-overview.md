<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 1 QUANTAXIS Overview · fetched 2026-11-12 -->

# QUANTAXIS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [QUANTAXIS/__main__.py](QUANTAXIS/__main__.py)
- [README.md](README.md)
- [STU/P1_Prepare.md](STU/P1_Prepare.md)
- [STU/P3_Backtest.md](STU/P3_Backtest.md)
- [STU/P4_Analysis.md](STU/P4_Analysis.md)
- [STU/P5_REALTIME.md](STU/P5_REALTIME.md)
- [STU/P6_Thought.md](STU/P6_Thought.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



QUANTAXIS is a comprehensive quantitative financial framework designed for trading strategy development, backtesting, real-time simulation, and production deployment. It provides an integrated ecosystem for quantitative researchers, traders, and financial analysts to work with multiple financial markets including stocks, futures, options, bonds, and cryptocurrencies.

The framework has evolved into a hybrid architecture, integrating a high-performance Rust core (**QARS2**) with its mature Python ecosystem to achieve significant performance gains in account operations and backtesting.

## Framework Architecture

QUANTAXIS is organized as a modular system with several interconnected components. The version 2.1.0 update introduced the **QARSBridge** and **QADataBridge** layers to facilitate seamless integration between Python and Rust.

```mermaid
graph TD
    subgraph "Hybrid Core"
        QA_Core["QUANTAXIS Core (Python)"]
        QARS2["QARS2 Core (Rust)"]
        QARSBridge["QARSBridge (FFI)"]
    end
    
    subgraph "Data System"
        QA_Fetch["QAFetch (Data Retrieval)"]
        QA_Data["QAData (Structures)"]
        QA_DataBridge["QADataBridge (Zero-Copy)"]
    end
    
    subgraph "Account & Portfolio"
        QA_Account["QAAccount (Python)"]
        QARSAccount["QARSAccount (Rust)"]
        QIFI["QIFI Protocol (Unified)"]
    end
    
    subgraph "Market & Trading"
        QA_Market["QAMarket (Simulation)"]
        QA_Order["Order Management"]
        QA_Engine["QAEngine (Async)"]
    end
    
    subgraph "Analysis & Backtesting"
        QA_Backtest["Backtesting System"]
        QA_Indicator["QAIndicator"]
        QA_Factor["QAFactor"]
    end
    
    QA_Core <--> QARSBridge <--> QARS2
    QA_Data <--> QA_DataBridge <--> QARS2
    
    QA_Fetch --> QA_Data
    QA_Account <--> QIFI
    QARSAccount <--> QIFI
    
    QA_Market --> QA_Order
    QA_Market --> QA_Engine
    
    QA_Backtest --> QA_Indicator
    QA_Backtest --> QA_Factor
```

Sources: [QUANTAXIS/__init__.py:38-53](), [README.md:22-50](), [setup.py:97-100]()

## Hybrid Architecture & Performance

The v2.1.0 release introduced a performance-first hybrid architecture. By leveraging Rust for compute-intensive tasks, the framework achieves:
*   **100x Account Acceleration**: Creating and updating accounts dropped from ~50ms to ~0.5ms [README.md:26-26]().
*   **10x Backtest Speed**: 10-year daily backtests reduced from 30 seconds to 3 seconds [README.md:27-27]().
*   **90% Memory Optimization**: Significant reduction in overhead for large-scale position tracking [README.md:28-28]().

### Key Integration Layers

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Rust Core** | `qars3` | The compiled Rust binary providing the high-performance backend [QUANTAXIS/__init__.py:39-41](). |
| **Account Bridge** | `QARSAccount` | A Python wrapper for the Rust account implementation, maintaining 100% QIFI compatibility [README.md:100-104](). |
| **Data Bridge** | `QADataBridge` | Provides zero-copy data transfer between Python (Pandas/Polars) and Rust (Arrow) [README.md:127-142](). |
| **Backtest Bridge**| `QARSBacktest`| Rust-accelerated backtesting engine exposed to Python [README.md:106-109](). |

Sources: [README.md:22-50](), [setup.py:159-179]()

## System Data Flow

The following diagram illustrates how market data flows from external providers into the internal structures, utilizing the zero-copy layer for high-speed processing.

```mermaid
flowchart TD
    subgraph "External Providers"
        TDX["PyTDX (TongDaxin)"]
        TS["Tushare Pro"]
        BS["Baostock"]
    end

    subgraph "Data Retrieval (Python)"
        QAFetch["QA_Fetcher"]
        QASU["QA_SU (Save Utils)"]
    end

    subgraph "Storage"
        MongoDB[(MongoDB)]
        ClickHouse[(ClickHouse)]
    end

    subgraph "Processing Layer"
        QADataStruct["QADataStruct (Pandas)"]
        QADatabridge["QADataBridge (Arrow/SharedMem)"]
        RustCore["QARS2 (Rust/Polars)"]
    end

    TDX --> QAFetch
    TS --> QAFetch
    BS --> QAFetch
    
    QAFetch --> QASU
    QASU --> MongoDB
    QASU --> ClickHouse
    
    MongoDB --> QADataStruct
    ClickHouse --> QADatabridge
    
    QADataStruct <--> QADatabridge
    QADatabridge <--> RustCore
```

Sources: [QUANTAXIS/__init__.py:68-104](), [QUANTAXIS/__init__.py:118-175](), [README.md:127-142]()

## Core Sub-systems

### 1. Data System (QAData & QAFetch)
The data system is responsible for the full lifecycle of market information.
*   **QAFetch**: Unified gateway for retrieving data from TDX, Tushare, and various Crypto exchanges [QUANTAXIS/__init__.py:118-175]().
*   **QADataStruct**: Standardized containers for multi-market data (Stock, Future, Index, Crypto) that support resampling and financial adjustments [QUANTAXIS/__init__.py:83-98]().
*   **QADataBridge**: Facilitates high-speed conversion between Pandas and Polars/Arrow formats, supporting 7x faster cross-process data transfer [README.md:137-140]().

### 2. Account & Market (QIFI & QAMarket)
QUANTAXIS uses the **QIFI (QUANTAXIS Interactive Financial Interface)** protocol as its backbone for account states.
*   **QIFI Protocol**: A cross-language standard ensuring that account, position, and order data are identical whether processed in Python, Rust, or C++ [README.md:190-194]().
*   **QARSAccount**: The high-performance implementation of the QIFI account in Rust, supporting both Stock (T+1) and Future (Margin/Short) trading rules [README.md:100-104]().

### 3. Execution Engine (QAEngine)
The `QAEngine` provides the asynchronous foundation for the framework.
*   **QA_Event & QA_Worker**: Core classes for event-driven programming [QUANTAXIS/__init__.py:113-116]().
*   **QA_AsyncScheduler**: Manages non-blocking task execution for real-time strategies [QUANTAXIS/__init__.py:109-109]().
*   **QAPubSub**: A RabbitMQ-based messaging system for distributed order flow and market data distribution [README.md:222-228]().

### 4. Analysis & Strategy (QAIndicator & QAFactor)
*   **QAIndicator**: A library of technical indicators and a framework for applying them across entire markets [README.md:210-214]().
*   **QAFactor**: A dedicated pipeline for factor research, including storage, backtesting, and factor combination [README.md:196-201]().

## Deployment and Services

QUANTAXIS is designed to run as a set of microservices:
*   **QAWebServer**: A Tornado-based RESTful API server providing endpoints for market data and account management [README.md:235-240]().
*   **QASchedule**: A task scheduling framework for automated maintenance and periodic data updates [setup.py:97-97]().
*   **Docker Support**: Pre-configured environments including `qa-base`, `qa-jupyter`, and `qa-service` for rapid deployment [README.md:76-101]().

Sources: [README.md:235-246](), [setup.py:80-100]()

## Getting Started

### Installation
The framework requires Python 3.9-3.12 [setup.py:41-41]().
```bash
# Basic installation
pip install -e .

# Full installation with Rust performance components
pip install -e .[full]
```

### CLI Tools
*   `quantaxis`: Main entry point for environment initialization and data maintenance [setup.py:182-182]().
*   `qawebserver`: Starts the Tornado web service [setup.py:185-185]().
*   `qarun`: CLI runner for strategies [setup.py:184-184]().

Sources: [setup.py:138-196](), [QUANTAXIS/__init__.py:66-66]()

---

