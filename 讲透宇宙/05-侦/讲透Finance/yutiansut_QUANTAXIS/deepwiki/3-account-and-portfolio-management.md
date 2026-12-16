<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 3 Account and Portfolio Management · fetched 2026-11-12 -->

# Account and Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the account, portfolio, and risk management systems in QUANTAXIS. It details how the framework manages trading balances, tracks positions across different markets (stocks and futures), and implements the **QIFI (Quantaxis Interactive Financial Interface)** protocol for cross-language and cross-system communication. This system supports backtesting, paper trading, and live execution.

## System Architecture Overview

The account management system is built on a hierarchical model where a `QA_Portfolio` aggregates multiple `QA_Account` (or `QIFI_Account`) instances, which in turn manage individual `QA_Position` objects.

```mermaid
graph TD
    subgraph "Code Entity Space: Account Management"
        QA_Portfolio["QA_Portfolio"]
        QA_Account["QA_Account"]
        QIFI_Account["QIFI_Account"]
        QARSAccount["QARSAccount (Rust Wrapper)"]
    end
    
    subgraph "Position Tracking"
        QA_Position["QA_Position"]
    end
    
    subgraph "Analysis & Bridge"
        QA_QIFIMANAGER["QA_QIFIMANAGER"]
        QARSBridge["QARSBridge"]
        QADataBridge["QADataBridge"]
    end
    
    QA_Portfolio --> QA_Account
    QA_Account --> QA_Position
    QIFI_Account --> QA_Position
    QARSAccount -- "via QARSBridge" --> QIFI_Account
    QA_QIFIMANAGER --> QIFI_Account
    QARSAccount -- "Zero-Copy" --> QADataBridge
```

Sources: [QUANTAXIS/QIFI/QifiAccount.py:35-54](), [QUANTAXIS/QARSBridge/__init__.py:1-22](), [QUANTAXIS/QIFI/QifiManager.py:28-37]()

## Position Management

Position management is centered on the `QA_Position` class, which provides a unified model for both stock (T+1) and futures (margin-based) trading. It implements the **DIFF** protocol for real-time state synchronization.

### Key Logic and Features
- **Multi-Market Support**: Handles stock T+1 rules and futures "Close-Today" vs "Close-Yesterday" logic [QUANTAXIS/QAMarket/QAPosition.py:148-150]().
- **Volume Tracking**: Distinguishes between `volume_long_today` and `volume_long_his` to comply with exchange settlement rules [QUANTAXIS/QAMarket/QAPosition.py:25-33]().
- **Cost Accounting**: Calculates `open_cost` (total capital committed) vs `position_cost` (mark-to-market basis) [QUANTAXIS/QAMarket/QAPosition.py:43-47]().
- **Order Validation**: The `order_check()` method ensures that sufficient volume or margin is available before an order is queued [QUANTAXIS/QAMarket/QAPosition.py:65-66]().

For details on settlement and margin logic, see [Position Management](#3.1).

Sources: [QUANTAXIS/QAMarket/QAPosition.py:17-67](), [QUANTAXIS/QAMarket/QAPosition.py:152-178]()

## QIFI Protocol and High Performance

The **QIFI** protocol is the backbone of QUANTAXIS account communication. It allows accounts to be serialized into JSON/BSON for storage in MongoDB or ClickHouse and transmitted over WebSockets.

### QIFI Account Lifecycle
1. **Initial**: Setup account with `init_cash` and load state via `reload()` [QUANTAXIS/QIFI/QifiAccount.py:114-144]().
2. **Trade Flow**: Orders are sent via `send_order()`, and updates are processed through `receive_deal()` or `make_deal()` [QUANTAXIS/QAFactor/featurebacktest.py:113-135]().
3. **Synchronization**: `sync()` persists the current state to the database [QUANTAXIS/QIFI/QifiAccount.py:143-143]().
4. **Settlement**: `settle()` performs end-of-day accounting and updates historical equity curves [QUANTAXIS/QAFactor/featurebacktest.py:156-156]().

### Performance Acceleration (QARSBridge)
For large-scale backtesting or high-frequency trading, QUANTAXIS provides the `QARSBridge`. This component wraps the **QARS2 Rust core**, offering significant speedups:
- **Account Operations**: Up to 100x faster than pure Python implementations [QUANTAXIS/QARSBridge/qars_account.py:4-8]().
- **Zero-Copy Data**: Uses `QADataBridge` and Apache Arrow for zero-copy data transfer between Python and Rust [QUANTAXIS/QADataBridge/arrow_converter.py:1-15]().

For details on the protocol specification and Rust integration, see [QIFI Protocol](#3.2).

Sources: [QUANTAXIS/QARSBridge/qars_account.py:20-61](), [QUANTAXIS/QARSBridge/__init__.py:35-55](), [QUANTAXIS/QADataBridge/__init__.py:1-25]()

## Account Analysis and Management

QUANTAXIS provides manager classes for historical performance analysis and multi-account monitoring.

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `QA_QIFIMANAGER` | Single account performance analysis. | `get_historyassets()`, `get_sharpe()`, `create_returns_tear_sheet()` |
| `QA_QIFISMANAGER` | Multi-account/Portfolio monitoring. | `get_portfolio_account()`, `get_portfolio_panel()`, `rankstrategy()` |

```mermaid
graph LR
    subgraph "Data Storage"
        MongoDB[("MongoDB: QAREALTIME / quantaxis")]
        ClickHouse[("ClickHouse: qifi.accounts")]
    end

    subgraph "Manager Entities"
        M1["QA_QIFIMANAGER (Python)"]
        M2["QA_QIFISMANAGER (Python)"]
    end

    M1 -- "Query History" --> MongoDB
    M1 -- "Performance Stats" --> Pyfolio["Pyfolio / Empyrical"]
    M2 -- "Aggregate Data" --> ClickHouse
```

Sources: [QUANTAXIS/QIFI/QifiManager.py:28-51](), [QUANTAXIS/QIFI/QifiManager.py:141-160](), [QUANTAXIS/QIFI/QifiAccount.py:116-133]()

## Integration with Strategy Framework

The account system is designed to be injected into strategies. For example, `QAFeatureBacktest` initializes a `QIFI_Account` and uses it to execute signals generated from factor analysis.

- **Initialization**: `self.account = QIFI_Account(...)` [QUANTAXIS/QAFactor/featurebacktest.py:47-48]()
- **Execution**: Signals trigger `account.send_order()` followed by `account.make_deal()` [QUANTAXIS/QAFactor/featurebacktest.py:113-115]()
- **Monitoring**: Real-time price updates are pushed to the account via `on_price_change()` [QUANTAXIS/QAFactor/featurebacktest.py:155-155]()

Sources: [QUANTAXIS/QAFactor/featurebacktest.py:16-53](), [QUANTAXIS/QAFactor/featurebacktest.py:95-157]()

---

