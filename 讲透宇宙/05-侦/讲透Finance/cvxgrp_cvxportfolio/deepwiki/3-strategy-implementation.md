<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · page 3 Strategy Implementation · fetched 2026-11-12 -->

# Strategy Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ftse100_daily.py](examples/strategies/ftse100_daily.py)
- [examples/strategies/ftse100_daily_hyper_parameters.json](examples/strategies/ftse100_daily_hyper_parameters.json)
- [examples/strategies/ftse100_daily_initial_holdings.json](examples/strategies/ftse100_daily_initial_holdings.json)
- [examples/strategies/ftse100_daily_target_weights.json](examples/strategies/ftse100_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [examples/universes.py](examples/universes.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



## Purpose and Scope

This document describes how trading strategies are implemented and executed in the cvxportfolio library. It focuses on the operational aspects of defining, optimizing, and automatically running portfolio optimization strategies on different market indices on a regular schedule. This page covers the strategy execution framework, hyperparameter optimization system, and the structure of market-specific strategy implementations.

For information on the core simulation components used by strategies, see [Simulator](#2.1). For details on policy definition, see [Policies](#2.2). For information on specific objective terms used in strategies, see [Objective Terms](#2.4).

## Strategy Implementation Overview

The strategy implementation framework enables automated daily execution of portfolio optimization policies. The system handles:

1. Regular execution of strategies at specific market times
2. Hyperparameter optimization to tune strategy performance
3. Persistence of strategy weights and holdings in JSON files
4. Coordinated execution through a cron-based scheduler

### Strategy Implementation Architecture

```mermaid
flowchart TD
    subgraph "Strategy Definition Layer"
        SD[Strategy Definitions]
        SD --> S1["dow30_daily.py"]
        SD --> S2["ndx100_daily.py"]
        SD --> S3["ftse100_daily.py"]
        SD --> S4["sp500_daily.py"]
        
        S1 --> |"define"| PF1["policy()"]
        S2 --> |"define"| PF2["policy()"]
        S3 --> |"define"| PF3["policy()"] 
        S4 --> |"define"| PF4["policy()"]
    end
    
    subgraph "Strategy Execution Layer"
        SE["strategy_executor.py"]
        SE --> EXEC["execute_strategy()"]
        SE --> HPO["optimize_hyperparameters()"]
        CRON["strategies_runner.sh"]
        CRON --> |"runs"| SE
    end
    
    subgraph "Persistence Layer"
        TW["*_target_weights.json"]
        IH["*_initial_holdings.json"]
        HP["*_hyper_parameters.json"]
        EXEC --> TW
        EXEC --> IH
        HPO --> HP
    end
    
    subgraph "Core Library Layer"
        PO["Policy Objects"]
        MD["Market Data"]
        SIM["Simulator"]
    end
    
    PF1 --> |"creates"| PO
    PF2 --> |"creates"| PO
    PF3 --> |"creates"| PO
    PF4 --> |"creates"| PO
    
    PO --> |"used by"| EXEC
    MD --> |"feeds"| EXEC
    SIM --> |"powers"| EXEC
```

Sources: [examples/strategies/strategy_executor.py], [strategies_runner.sh], [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py]

## Strategy Definition

Strategies in cvxportfolio are defined as Python modules that specify:

1. A trading universe (list of ticker symbols)
2. A policy function that creates a portfolio optimization policy
3. Hyperparameter optimization parameters (objective function, time period)
4. Any strategy-specific constraints or objectives

### Strategy Components

Each strategy file follows a common pattern:

```mermaid
classDiagram
    class "Strategy Module" {
        UNIVERSE: list
        HYPERPARAMETER_OPTIMIZATION_START: datetime
        OBJECTIVE_FUNCTION: function
        policy(gamma_risk, gamma_trade, data): Policy
    }
    
    class "Policy Function" {
        +Creates optimization policy
        +Defines objectives
        +Sets constraints
        +Configures market data
    }
    
    class "SinglePeriodOptimization" {
        +objective: terms
        +constraints: list
        +market_data: MarketData
    }
    
    class "StrategyExecutor" {
        +execute_strategy()
        +optimize_hyperparameters()
        +get_data()
        +save_target_weights()
        +save_initial_holdings()
        +save_hyper_parameters()
    }
    
    "Strategy Module" --> "Policy Function" : defines
    "Policy Function" --> "SinglePeriodOptimization" : creates
    "StrategyExecutor" --> "Strategy Module" : loads
    "StrategyExecutor" --> "Policy Function" : calls
```

Sources: [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py], [examples/strategies/strategy_executor.py]

### Policy Function Structure

The core of each strategy is the `policy()` function, which constructs a cvxportfolio policy object. This function typically:

1. Creates or uses provided market data
2. Defines optimization objectives (return forecasts, risk models, transaction costs)
3. Sets constraints (long-only, leverage limits, etc.)
4. Returns a `SinglePeriodOptimization` policy with the configured components

Example policy function structure:

```
def policy(gamma_risk=15.0, gamma_trade=0.5, data=None):
    # Configure market data if not provided
    if data is None:
        data = cvx.UserProvidedMarketData(...)
    
    # Create optimization policy
    policy = cvx.SinglePeriodOptimization(
        objective=cvx.ReturnsForecast(...) 
            - gamma_risk * cvx.FullCovariance(...) 
            - gamma_trade * cvx.StocksTransactionCost(),
        constraints=[cvx.LongOnly(), cvx.LeverageLimit(1)],
        market_data=data)
    
    return policy
```

Sources: [examples/strategies/dow30_daily.py:31-71](), [examples/strategies/ndx100_daily.py:41-81](), [examples/strategies/ftse100_daily.py:32-72]()

## Strategy Execution Framework

Strategy execution is handled by the `StrategyExecutor` class in `strategy_executor.py`. This class provides methods for loading market data, executing strategies, and saving results.

### Execution Flow

```mermaid
sequenceDiagram
    participant CR as "Cron Job"
    participant SR as "strategies_runner.sh"
    participant SM as "Strategy Module"
    participant SE as "StrategyExecutor"
    participant PF as "policy function"
    participant MD as "Market Data"
    participant JS as "JSON Files"
    participant GIT as "Git Repository"
    
    CR->>SR: Run at scheduled time
    SR->>SM: Import strategy module
    SR->>SE: Create StrategyExecutor
    
    alt Hyperparameter Optimization
        SE->>MD: Load historical data
        SE->>SE: Grid search optimal parameters
        SE->>JS: Save hyper_parameters.json
    else Normal Execution
        SE->>JS: Load hyper_parameters.json
        SE->>MD: Load market data
        SE->>PF: Call with hyperparameters
        PF->>SE: Return policy
        SE->>SE: Execute policy
        SE->>JS: Save target_weights.json
        SE->>JS: Save initial_holdings.json
    end
    
    SR->>GIT: Commit and push changes
```

Sources: [examples/strategies/strategy_executor.py:124-196](), [strategies_runner.sh:20-43]()

### Automatic Scheduling

Strategies are executed by a cron job that runs the `strategies_runner.sh` script at specific times:

- FTSE 100 strategy: 8:30 AM London time (30 minutes after market open)
- Dow 30, NASDAQ 100, S&P 500 strategies: 10:00 AM New York time (30 minutes after market open)

This timing gives data providers sufficient time to update open prices, while still executing near market open.

Sources: [strategies_runner.sh:21-25]()

## Hyperparameter Optimization

Strategies use hyperparameter optimization to tune performance. The main parameters optimized are:

- `gamma_risk`: Controls risk aversion (higher values reduce volatility)
- `gamma_trade`: Controls trading aversion (higher values reduce turnover)

### Optimization Process

```mermaid
flowchart LR
    subgraph "Optimization Process"
        direction TB
        HP["hyperparameter_grid"] --> GS["Grid Search"]
        HPOS["HYPERPARAMETER_OPTIMIZATION_START"] --> BD["Backtest Data Period"]
        
        GS --> |"Evaluates"| OBJ["OBJECTIVE_FUNCTION"]
        BD --> |"Provides"| BT["Backtest"]
        
        BT --> |"Feeds"| OBJ
        OBJ --> |"Evaluates"| SR["Sharpe Ratio/Growth Rate"]
        
        SR --> |"Determines"| BP["Best Parameters"]
        BP --> |"Saved to"| HPF["hyper_parameters.json"]
    end
```

Sources: [examples/strategies/strategy_executor.py:198-252](), [examples/strategies/ndx100_daily_hyper_parameters.json], [examples/strategies/dow30_daily.py:73-84]()

### Parameter Storage

Optimized hyperparameters are stored in JSON files with timestamps, allowing the system to use appropriate parameters for each strategy execution date.

Example hyperparameter storage format:

```json
{
    "2024-01-11 14:30:00+00:00": {
        "gamma_risk": 0.9090909090909091,
        "gamma_trade": 0.6209213230591549
    },
    "2024-02-16 14:30:00+00:00": {
        "gamma_risk": 32.21020000000002,
        "gamma_trade": 0.0922959981770640
    }
}
```

Sources: [examples/strategies/ndx100_daily_hyper_parameters.json], [examples/strategies/ftse100_daily_hyper_parameters.json]

## Strategy Outputs and Persistence

Each strategy execution produces two main outputs saved as JSON files:

1. Target weights: Desired portfolio allocations for the current trading day
2. Initial holdings: Current portfolio holdings before trading

### Target Weights

Target weights represent the desired portfolio allocations calculated by the strategy for the current trading day. These are stored in JSON files with timestamp keys.

Example structure:

```json
{
    "2024-01-25 14:30:00+00:00": {
        "AAPL": 0.23948629917016848,
        "AMGN": 0.03168476054999264,
        "AXP": 9.330616661660874e-10,
        "MSFT": 0.2949673134511626,
        "USDOLLAR": 7.320025293539294e-09,
        "V": 0.074253433218071,
        "WMT": 0.00834701000719241
    }
}
```

Sources: [examples/strategies/dow30_daily_target_weights.json], [examples/strategies/ndx100_daily_target_weights.json]

### Initial Holdings

Initial holdings represent the portfolio state before execution of the current strategy. These are also stored in JSON files with timestamp keys.

Example structure:

```json
{
    "2024-01-25 14:30:00+00:00": {
        "AAPL": 247343.74154663077,
        "AMGN": 32724.3201293945,
        "AXP": 0.0,
        "MSFT": 306070.24554443365,
        "USDOLLAR": -171.00540332195985,
        "V": 76689.90344238284,
        "WMT": 8715.599670410153
    }
}
```

Sources: [examples/strategies/dow30_daily_initial_holdings.json], [examples/strategies/ndx100_daily_initial_holdings.json]

## Market-Specific Strategies

The framework includes implementations for several market indices, each with specific characteristics.

### Implemented Strategy Types

| Strategy | Universe | File | Description |
|----------|----------|------|-------------|
| Dow 30 | 30 stocks + USD | dow30_daily.py | Long-only portfolio on Dow Jones Industrial Average components |
| NASDAQ 100 | 100 stocks + USD | ndx100_daily.py | Long-only portfolio on NASDAQ 100 components |
| FTSE 100 | 100 stocks + GBP | ftse100_daily.py | Long-only portfolio on FTSE 100 components |
| S&P 500 | 500 stocks + USD | sp500_daily.py | Long-only portfolio on S&P 500 components |

Sources: [examples/strategies/dow30_daily.py], [examples/strategies/ndx100_daily.py], [examples/strategies/ftse100_daily.py], [examples/strategies/sp500_daily.py]

### Common Strategy Features

Despite differences in market universes, all implemented strategies share common features:

1. Long-only constraint (no short selling)
2. Unit leverage limit (no borrowing)
3. Mean-variance objective with transaction costs
4. Hyperparameter optimization for risk and trading aversion
5. Daily execution near market open

Source code for defining the universe is managed in `examples/universes.py`, which contains updated ticker lists for each market index.

Sources: [examples/universes.py]

## Integration with Core Library

The strategy implementation system integrates with several core components of the cvxportfolio library:

```mermaid
flowchart TD
    subgraph "Strategy Implementation"
        SE["StrategyExecutor"]
        SM["Strategy Modules"]
        PF["Policy Functions"]
    end
    
    subgraph "Core Library Components"
        PO["Policy Objects"]
        MD["MarketData"]
        OBJ["Objective Terms"]
        CON["Constraints"]
        SIM["MarketSimulator"]
    end
    
    SE --> |"uses"| SIM
    SM --> |"defines"| PF
    PF --> |"creates"| PO
    
    PO --> |"includes"| OBJ
    PO --> |"includes"| CON
    PO --> |"uses"| MD
    
    SE --> |"provides"| MD
    SE --> |"evaluates"| PO
```

Sources: [examples/strategies/strategy_executor.py], [examples/strategies/dow30_daily.py]

Each strategy module defines a policy function that creates a `SinglePeriodOptimization` policy, which is then executed by the `StrategyExecutor`. The policy uses objective terms (return forecasts, risk models, transaction costs) and constraints (long-only, leverage limits) from the core library.

---

