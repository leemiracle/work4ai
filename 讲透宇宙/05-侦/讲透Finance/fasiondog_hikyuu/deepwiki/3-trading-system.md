<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · page 3 Trading System · fetched 2026-11-12 -->

# Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/trade_portfolio/portfolio.rst](docs/en/trade_portfolio/portfolio.rst)
- [docs/en/trade_sys/system.rst](docs/en/trade_sys/system.rst)
- [docs/zh/trade_portfolio/portfolio.rst](docs/zh/trade_portfolio/portfolio.rst)
- [docs/zh/trade_sys/system.rst](docs/zh/trade_sys/system.rst)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.cpp](hikyuu_cpp/hikyuu/trade_sys/system/System.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.h](hikyuu_cpp/hikyuu/trade_sys/system/System.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp)
- [hikyuu_pywrap/trade_sys/_System.cpp](hikyuu_pywrap/trade_sys/_System.cpp)

</details>



## Purpose and Scope

The Trading System module forms the core of the Hikyuu quantitative trading framework, providing the infrastructure for strategy development, multi-strategy portfolio management, asset allocation, and trade execution. It implements a modular architecture where trading strategies are built from independent, interchangeable components such as technical signals, position sizing, risk management, and market filters.

As a parent page, this document provides a high-level architectural overview of the trading system. For in-depth technical details, implementation specifics, and advanced usage, refer to the child pages:
- [Portfolio Management](#3.1)
- [Trade Management](#3.2)
- [Strategy Framework](#3.3)
- [System Components](#3.4)
- [Factors and Multi-Factor Models](#3.5)

---

## Architecture Overview

The trading system architecture bridges high-level financial concepts with precise C++ and Python code entities. Single-instrument strategies are represented by the `System` class, while multi-instrument portfolios and aggregated hierarchies are managed through `MultiSystem`.

### Diagram: System Component Mapping
```mermaid
graph TB
    subgraph "Single Strategy [System]"
        SYS["System<br/>hikyuu::System"]
        EV["Environment<br/>EnvironmentPtr"]
        CN["Condition<br/>ConditionPtr"]
        SG["Signal<br/>SignalPtr"]
        MM["Money Manager<br/>MMPtr"]
        ST["Stoploss<br/>StoplossPtr"]
        TP["Take Profit<br/>StoplossPtr"]
        PG["Profit Goal<br/>PGPtr"]
        SP["Slippage<br/>SlippagePtr"]
        TM["Account Manager<br/>TradeManagerPtr"]
    end
    
    subgraph "Portfolio Orchestration [MultiSystem]"
        MS["MultiSystem<br/>hikyuu::MultiSystem"]
        SE["Selector<br/>SelectorBase"]
        AF["Allocate Funds<br/>AllocateFundsBase"]
    end
    
    MS --> SE
    MS --> AF
    MS --> SYS
    SYS --> EV
    SYS --> CN
    SYS --> SG
    SYS --> MM
    SYS --> ST
    SYS --> TP
    SYS --> PG
    SYS --> SP
    SYS --> TM
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:38-142](), [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:83-106]()

---

## Sub-Topics and Child Pages

### 3.1 Portfolio Management
Portfolio management handles multi-strategy and multi-security allocation using `MultiSystem`. It supports three execution modes (Mode A: Signal Aggregation, Mode B: Fund Allocation, and Mode C: Shared Account Compatibility), along with custom selector algorithms (`SelectorBase`) and asset allocation engines (`AllocateFundsBase`) supporting L1, L2, and L3 hierarchies.
For details, see [Portfolio Management](#3.1).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:83](), [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:24-60]()

### 3.2 Trade Management
Trade management handles account simulation, cash and position records, execution performance metrics, and order broker integration via the `TradeManager` interface. It records all actual trades, handles capital adjustments, and maintains position valuations.
For details, see [Trade Management](#3.2).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:84-142]()

### 3.3 Strategy Framework
The strategy framework provides runtime environments, context management (`StrategyContext`), execution dispatchers (`RunSystemInStrategy`), and walk-forward optimization tools (`WalkForwardSystem`) to train, test, and validate trading strategies across historical and out-of-sample data windows.
For details, see [Strategy Framework](#3.3).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:32-40]()

### 3.4 System Components
Individual trading systems are composed of modular components that implement specific strategy responsibilities: signal generation (`SignalBase`), position sizing (`MoneyManagerBase`), risk stops (`StoplossBase`), profit targets (`ProfitGoalBase`), system validity conditions (`ConditionBase`), market environment filters (`EnvironmentBase`), and slippage models (`SlippageBase`).
For details, see [System Components](#3.4).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:16-25]()

### 3.5 Factors and Multi-Factor Models
Multi-factor models evaluate and score candidate assets across cross-sections. They utilize `Factor` and `FactorSet` abstractions synthesized through `MultiFactorBase` to compute IC, ICIR, score normalizations, and filter rules that integrate directly with selection algorithms.
For details, see [Factors and Multi-Factor Models](#3.5).
Sources: [docs/en/trade_portfolio/portfolio.rst:118-120]()

---

## Execution Flow

The execution cycle governs how market data (`KData`), queries (`KQuery`), and time moments (`runMoment`) drive trading logic, signal evaluation, risk checks, and trade submission.

### Diagram: Execution Flow Mapping
```mermaid
graph LR
    subgraph "Execution Entry"
        Query["KQuery"] --> KData["KData"]
        KData --> SysRun["System::run()<br/>hikyuu::System"]
    end
    
    subgraph "Moment Processing"
        SysRun --> Moment["runMoment()<br/>MomentResult"]
        Moment --> EV["Environment Validation<br/>_environmentIsValid()"]
        Moment --> CN["Condition Validation<br/>_conditionIsValid()"]
    end
    
    subgraph "Decision & Execution"
        EV --> SG["Signal Generation<br/>shouldBuy() / shouldSell()"]
        CN --> SG
        SG --> MM["Position Sizing<br/>_getBuyNumber()"]
        MM --> SP["Slippage & Pricing<br/>_getRealBuyPrice()"]
        SP --> TM["Order Submission<br/>TradeManager::buy()"]
    end
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.cpp:52-63](), [hikyuu_cpp/hikyuu/trade_sys/system/System.h:203-213]()

---

