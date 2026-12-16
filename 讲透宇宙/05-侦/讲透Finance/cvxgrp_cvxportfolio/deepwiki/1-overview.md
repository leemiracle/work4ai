<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/costs.rst](docs/costs.rst)
- [docs/data.rst](docs/data.rst)
- [docs/estimators.rst](docs/estimators.rst)
- [docs/forecasts.rst](docs/forecasts.rst)
- [docs/index.rst](docs/index.rst)
- [docs/internals.rst](docs/internals.rst)
- [docs/manual.rst](docs/manual.rst)
- [docs/objective_terms.rst](docs/objective_terms.rst)
- [docs/policies.rst](docs/policies.rst)
- [docs/result.rst](docs/result.rst)
- [docs/returns.rst](docs/returns.rst)
- [docs/risks.rst](docs/risks.rst)
- [docs/simulator.rst](docs/simulator.rst)

</details>



Cvxportfolio is a Python library for portfolio optimization that enables users to quickly try optimization policies for asset management by back-testing their past performance with a sophisticated market simulator. This document provides a high-level understanding of the library's purpose, architecture, and components.

## Purpose and Scope

Cvxportfolio implements portfolio optimization models described in an accompanying research paper, providing an object-oriented framework that focuses on ease of use while maintaining flexibility and extensibility. The library allows users to:

- Define different trading policies (simple or optimization-based)
- Simulate these policies on historical market data
- Evaluate performance using various metrics
- Optimize hyperparameters for better results
- Access both historical and real-time market data

For detailed installation instructions, see [Installation & Setup](#1.1).

Sources: [docs/index.rst:22-33](), [docs/index.rst:40-47]()

## Core Components

The main architectural components of Cvxportfolio are organized as follows:

```mermaid
graph TD
    subgraph "Library Core"
        SIM["MarketSimulator"] --> BACK["backtest()"]
        SIM --> BACKM["backtest_many()"]
        SIM --> OPT["optimize_hyperparameters()"]
        
        POL["Policy"] --> SPOL["Simple Policies"]
        POL --> OPOL["Optimization Policies"]
        
        SPOL --> HOLD["Hold"]
        SPOL --> UNIF["Uniform"]
        SPOL --> AC["AllCash"]
        
        OPOL --> SPO["SinglePeriodOptimization"]
        OPOL --> MPO["MultiPeriodOptimization"]
        
        MD["MarketData"] --> UMD["UserProvidedMarketData"]
        MD --> DMD["DownloadedMarketData"]
        
        DMD --> YF["YahooFinance"]
        DMD --> FRED["Fred"]
        
        BR["BacktestResult"]
    end
    
    subgraph "Optimization Components"
        OBJ["Objective Terms"]
        CONS["Constraints"]
        
        OBJ --> RET["ReturnsForecast"]
        OBJ --> RISK["Risk Models"]
        OBJ --> TC["Transaction Costs"]
        OBJ --> HC["Holding Costs"]
        
        RISK --> FCOV["FullCovariance"]
        RISK --> DCOV["DiagonalCovariance"]
        RISK --> FMCOV["FactorModelCovariance"]
        
        CONS --> LO["LongOnly"]
        CONS --> LL["LeverageLimit"]
        CONS --> MN["MarketNeutral"]
    end
    
    OPOL --> OBJ
    OPOL --> CONS
    POL --> SIM
    MD --> SIM
    SIM --> BR
```

Sources: [docs/index.rst:49-73](), [docs/simulator.rst:27-44](), [docs/policies.rst:34-38]()

### Market Simulator

The `MarketSimulator` is the central component that faithfully mimics trading activity in a financial market. It allows users to:
- Run backtests with `backtest()` method
- Execute multiple policies in parallel with `backtest_many()`
- Optimize policy hyperparameters with `optimize_hyperparameters()`

The specialized implementation `StockMarketSimulator` is optimized for stock trading.

Sources: [docs/simulator.rst:27-63](), [docs/index.rst:49-52]()

### Policies

Policies define the logic for trading decisions. Cvxportfolio provides two main categories:

1. **Simple Policies**: Pre-defined rules-based strategies including:
   - `Hold`: Maintain current portfolio weights
   - `Uniform`: Equal allocation across all assets
   - `AllCash`: Convert everything to cash
   - `MarketBenchmark`: Follow a market index

2. **Optimization Policies**: Mathematical optimization-based strategies:
   - `SinglePeriodOptimization`: Optimizes over a single time period
   - `MultiPeriodOptimization`: Optimizes over multiple time periods using model predictive control

Users can also define custom policies by inheriting from the base `Policy` class.

Sources: [docs/policies.rst:20-38](), [docs/index.rst:52-55]()

### Market Data

The `MarketData` abstraction serves both historical data during backtests and real-time data in online usage. It has two main implementations:

1. **UserProvidedMarketData**: For user-supplied data
2. **DownloadedMarketData**: Automatically fetches data from public sources:
   - `YahooFinance`: For stock prices and volumes
   - `Fred`: For economic data like risk-free rates

Sources: [docs/data.rst:26-66](), [docs/index.rst:61-66]()

## Workflow Diagram

The typical workflow for using Cvxportfolio is illustrated below:

```mermaid
flowchart TD
    subgraph "1. Setup"
        D1["Define Market Data"]
        D2["Create Trading Policy"]
        D3["Configure Simulator"]
    end
    
    subgraph "2. Policy Definition"
        P1["Simple Policy"] --> P3["Policy object"]
        P2["Optimization Policy"] --> P3
        OBJ["Objective Terms"] --> P2
        CON["Constraints"] --> P2
    end
    
    subgraph "3. Execution"
        E1["Run Backtest"]
        E2["Analyze Results"]
        E3["Optimize Hyperparameters"]
        E4["Refine Strategy"]
    end
    
    D1 --> D3
    D2 --> D3
    P3 --> D2
    D3 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 -.-> P3
```

Sources: [docs/manual.rst:39-64](), [docs/index.rst:79-95]()

## Objective Components

For optimization-based policies, users define an objective function (to be maximized) and constraints. The objective function is typically composed of:

1. **Returns Forecast**: Expected future returns
2. **Risk Models**: Different ways to model risk, including:
   - `FullCovariance`: Complete covariance matrix
   - `DiagonalCovariance`: Simplified diagonal-only covariance
   - `FactorModelCovariance`: Factor-based risk model
3. **Transaction Costs**: Models trading costs
4. **Holding Costs**: Models costs for maintaining positions

A standard optimization formulation looks like:

```
objective = ReturnsForecast() - gamma_risk * FullCovariance() - gamma_hold * HoldingCost() - gamma_trade * TransactionCost()
constraints = [LongOnly(), LeverageLimit(1)]
strategy = SinglePeriodOptimization(objective, constraints)
```

Sources: [docs/manual.rst:57-64](), [docs/objective_terms.rst:20-27](), [docs/risks.rst:21-40](), [docs/costs.rst:21-41]()

## Results and Analysis

After running a backtest, Cvxportfolio returns a `BacktestResult` object that provides:

1. **Performance Metrics**:
   - Returns, growth rates, volatility
   - Sharpe ratio, information ratio
   - Drawdowns, turnover, leverage

2. **Visualization Methods**:
   - `plot()`: Creates a performance visualization
   - `times_plot()`: Shows execution timing information

3. **Time Series Data**:
   - Weights, holdings, cash positions
   - Trade history and portfolio value

Sources: [docs/result.rst:19-118](), [docs/index.rst:73-76]()

## Advanced Features

### Multi-Period Optimization

Cvxportfolio implements model-predictive control for portfolio optimization, allowing strategies to look multiple periods ahead when making decisions. This is a key differentiating feature that helps capture the temporal dimension of trading decisions.

Sources: [docs/manual.rst:297-407]()

### Parallel Backtesting

The library provides built-in support for running multiple backtests in parallel, either for different policies or for the same policy with different hyperparameters, improving computational efficiency.

Sources: [docs/manual.rst:489-516]()

### Market Data Caching

To improve reproducibility and performance, Cvxportfolio caches downloaded market data and expensive calculations (like covariance matrices) on disk.

Sources: [docs/manual.rst:408-456](), [docs/index.rst:67-72]()

## Where to Go Next

For more detailed information on specific components, refer to:
- [Core Components](#2) for details on the main system elements
- [Simulator](#2.1) for understanding the backtesting engine
- [Policies](#2.2) for details on trading strategy implementation
- [Market Data](#2.3) for information on data handling and sources
- [Strategy Implementation](#3) for guidance on implementing your own strategies
- [Examples & Tutorials](#4) for practical demonstrations

Sources: [docs/index.rst:79-95]()

---

