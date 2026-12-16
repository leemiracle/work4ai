<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · page 2 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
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



This page provides an overview of the core components that make up the cvxportfolio framework, explaining their purpose and how they interact to enable portfolio optimization and backtesting. For more detailed information on specific components, see the pages for [Simulator](#2.1), [Policies](#2.2), [Market Data](#2.3), [Objective Terms](#2.4), and [Constraints](#2.5).

## System Architecture Overview

The cvxportfolio library consists of several key components that work together to provide a comprehensive framework for portfolio optimization and backtesting:

```mermaid
graph TD
    subgraph "Core Components"
        S["Simulator"] --> P["Policies"]
        S --> MD["Market Data"]
        S --> R["Results"]
        P --> OT["Objective Terms"]
        P --> C["Constraints"]
        OT --> RM["Returns Models"]
        OT --> RK["Risk Models"]
        OT --> TC["Transaction Costs"]
        OT --> HC["Holding Costs"]
    end
```

Sources: [cvxportfolio/simulator.py:35-42](), [cvxportfolio/policies.py:35-36](), [cvxportfolio/risks.py:35-37](), [cvxportfolio/costs.py:35-48](), [cvxportfolio/returns.py:35-37](), [cvxportfolio/result.py:35-51]()

## Simulator

The simulator is the central component that orchestrates the backtesting process. It is responsible for loading historical market data, executing trading policies, applying trading costs, tracking portfolio performance, and generating results.

### Simulator Class Hierarchy

```mermaid
graph TD
    subgraph "Simulator Classes"
        MS["MarketSimulator"] --> SMS["StockMarketSimulator"]
    end
```

Sources: [cvxportfolio/simulator.py:70-803](), [cvxportfolio/simulator.py:803-866]()

- `MarketSimulator`: The base simulator class that implements the core simulation logic
- `StockMarketSimulator`: A specialized simulator for stock markets with realistic default costs and parameters

### Key Simulator Methods

```mermaid
graph LR
    subgraph "Simulator Methods"
        BT["backtest()"] --- "Run a single backtest"
        BTM["backtest_many()"] --- "Run multiple backtests (can be parallelized)"
        OH["optimize_hyperparameters()"] --- "Optimize policy hyperparameters"
        S["simulate()"] --- "Core simulation function for one time step"
    end
```

Sources: [cvxportfolio/simulator.py:652-680](), [cvxportfolio/simulator.py:690-797](), [cvxportfolio/simulator.py:548-649](), [cvxportfolio/simulator.py:232-367]()

The simulator processes a backtest through the following sequence:

```mermaid
flowchart TD
    Load["Load Market Data"] --> Init["Initialize Policy"]
    Init --> Loop["Loop Through Time"]
    Loop --> Exec["Execute Policy"]
    Exec --> Apply["Apply Costs"]
    Apply --> Update["Update Portfolio"]
    Update --> Next["Next Time Step"]
    Next --> |If more time steps|Loop
    Next --> |End of simulation|Result["Generate Results"]
```

Sources: [cvxportfolio/simulator.py:414-488](), [cvxportfolio/simulator.py:232-367]()

## Policies

Policies define the trading strategies that determine how to allocate a portfolio across different assets at each point in time.

### Policy Class Hierarchy

```mermaid
graph TD
    P["Policy (Base Class)"] --> SP["Simple Policies"]
    P --> OP["Optimization Policies"]
    
    SP --> Hold["Hold"]
    SP --> AC["AllCash"]
    SP --> Unif["Uniform"]
    SP --> MB["MarketBenchmark"]
    SP --> FW["FixedWeights"]
    SP --> PR["PeriodicRebalance"]
    
    OP --> SPO["SinglePeriodOptimization"]
    OP --> MPO["MultiPeriodOptimization"]
```

Sources: [cvxportfolio/policies.py:74-184](), [cvxportfolio/policies.py:186-202](), [cvxportfolio/policies.py:203-245](), [cvxportfolio/policies.py:246-317](), [cvxportfolio/policies.py:555-594](), [cvxportfolio/policies.py:673-776]()

#### Simple Policies
- `Hold`: Maintain the initial portfolio without trading
- `AllCash`: Allocate all capital to cash
- `Uniform`: Equal allocation across all assets
- `MarketBenchmark`: Market-weighted allocation
- `FixedWeights`: Rebalance to specified target weights
- `PeriodicRebalance`: Rebalance to target weights at specified intervals

#### Optimization-Based Policies
- `SinglePeriodOptimization`: Optimize portfolio for a single time period
- `MultiPeriodOptimization`: Optimize portfolio over multiple future time periods

For optimization-based policies, users specify:
- An objective function to maximize (constructed from objective terms)
- A list of constraints that must be satisfied

```mermaid
flowchart TD
    subgraph "Example Policy Construction"
        Obj["Objective = ReturnsForecast() - 0.5 * FullCovariance()"]
        Con["Constraints = [LongOnly(), LeverageLimit(1)]"]
        SPO["policy = SinglePeriodOptimization(Objective, Constraints)"]
        
        Obj --> SPO
        Con --> SPO
    end
```

Sources: [cvxportfolio/policies.py:673-776]()

## Market Data

Market data provides the historical data used for simulation and portfolio optimization.

### Market Data Class Hierarchy

```mermaid
graph TD
    MD["MarketData (Base Class)"] --> DMD["DownloadedMarketData"]
    MD --> UPMD["UserProvidedMarketData"]
    
    DMD --> YF["YahooFinance"]
    DMD --> FRED["FRED"]
```

Sources: [cvxportfolio/simulator.py:62-66]()

- `MarketData`: Abstract base class defining the interface for market data
- `DownloadedMarketData`: Data downloaded from public sources (Yahoo Finance, FRED)
- `UserProvidedMarketData`: Data provided by the user (custom dataframes)

The market data includes:
- Returns: Historical asset returns
- Volumes: Historical trading volumes
- Prices: Historical asset prices
- Cash Returns: Returns on cash (risk-free rate)

## Objective Terms

Objective terms are components used to build the objective function in optimization-based policies. All objective terms derive from the `Cost` base class.

### Objective Term Class Hierarchy

```mermaid
graph TD
    C["Cost (Base Class)"]
    
    C --> RM["Returns Models"]
    C --> RK["Risk Models"]
    C --> TC["Transaction Costs"]
    C --> HC["Holding Costs"]
    
    RM --> RF["ReturnsForecast"]
    RM --> CR["CashReturn"]
    
    RK --> FC["FullCovariance"]
    RK --> DC["DiagonalCovariance"]
    RK --> FMC["FactorModelCovariance"]
    RK --> WCR["WorstCaseRisk"]
    
    TC --> TCG["TransactionCost"]
    TC --> STCG["StocksTransactionCost"]
    
    HC --> HCG["HoldingCost"]
    HC --> SHCG["StocksHoldingCost"]
```

Sources: [cvxportfolio/costs.py:98-175](), [cvxportfolio/returns.py:115-237](), [cvxportfolio/returns.py:52-112](), [cvxportfolio/risks.py:66-150](), [cvxportfolio/risks.py:222-292](), [cvxportfolio/risks.py:294-437](), [cvxportfolio/costs.py:644-792](), [cvxportfolio/costs.py:515-643]()

#### Returns Models
- `ReturnsForecast`: Forecast future returns based on historical data or user-provided forecasts
- `CashReturn`: Model returns from cash/risk-free positions

#### Risk Models
- `FullCovariance`: Full covariance matrix for risk modeling
- `DiagonalCovariance`: Diagonal (variance-only) risk model
- `FactorModelCovariance`: Factor-based covariance model
- `WorstCaseRisk`: Worst-case risk modeling across multiple risk models

#### Transaction Costs
- `TransactionCost`: Generic transaction cost model
- `StocksTransactionCost`: Specialized transaction cost model for stock markets

#### Holding Costs
- `HoldingCost`: Generic holding cost model (e.g., borrowing fees, dividends)
- `StocksHoldingCost`: Specialized holding cost model for stock markets

## Results

The results of a simulation are stored in a `BacktestResult` object, which provides methods for analyzing and visualizing portfolio performance.

```mermaid
graph TD
    BR["BacktestResult"]
    
    BR --> Metrics["Performance Metrics"]
    BR --> Plots["Visualization Methods"]
    BR --> Data["Trading Data"]
    
    Metrics --> AR["annualized_average_return"]
    Metrics --> V["volatility"]
    Metrics --> SR["sharpe_ratio"]
    Metrics --> DD["drawdown"]
    
    Plots --> P["plot()"]
    Plots --> TP["times_plot()"]
    
    Data --> W["w (weights)"]
    Data --> H["h (holdings)"]
    Data --> U["u (trades)"]
    Data --> C["costs"]
```

Sources: [cvxportfolio/result.py:88-142](), [cvxportfolio/simulator.py:427-487]()

The `BacktestResult` provides:
- Performance metrics (returns, volatility, Sharpe ratio, drawdown)
- Visualization methods for portfolio performance
- Access to detailed trading data (weights, holdings, trades, costs)

## System Workflow

The following sequence diagram illustrates how the core components interact in a typical backtest:

```mermaid
sequenceDiagram
    participant User
    participant Simulator
    participant Policy
    participant MarketData
    participant Result
    
    User->>Simulator: Create Simulator with Market Data
    User->>Policy: Create Policy with Objectives and Constraints
    User->>Simulator: backtest(policy, start_time, end_time)
    
    Simulator->>MarketData: Load Data for time range
    
    loop For each time step
        Simulator->>MarketData: serve(t)
        MarketData-->>Simulator: past_returns, current_returns, etc.
        
        Simulator->>Policy: values_in_time(t, data)
        Policy-->>Simulator: trading weights
        
        Simulator->>Simulator: Execute trades and apply costs
        Simulator->>Simulator: Update portfolio
    end
    
    Simulator->>Result: Create BacktestResult
    Simulator-->>User: Return BacktestResult
    
    User->>Result: Compute metrics or plot results
```

Sources: [cvxportfolio/simulator.py:414-488](), [cvxportfolio/simulator.py:652-680]()

## Estimator Framework

The cvxportfolio library uses an estimator framework to manage component evaluation, data handling, and optimization.

```mermaid
graph TD
    E["Estimator"] --> DE["DataEstimator"]
    E --> SE["SimulatorEstimator"]
    E --> CE["CvxpyExpressionEstimator"]
    
    SE --> SC["SimulatorCost"]
    CE --> C["Cost"]
    
    C --> RF["ReturnsForecast"]
    C --> RK["Risk Models"]
    C --> TC["Transaction Costs"]
    C --> HC["Holding Costs"]
```

Sources: [cvxportfolio/estimator.py:32-269](), [cvxportfolio/estimator.py:272-349](), [cvxportfolio/costs.py:98-175]()

The estimator framework enables:
- Recursive evaluation of nested components
- Consistent data handling across different components
- Translation between optimization and simulation contexts
- Time-consistent evaluation across multiple periods

This unified framework is what allows the various components to work together seamlessly, with each component able to focus on its specific task while relying on the consistent interface provided by the estimator framework.

---

