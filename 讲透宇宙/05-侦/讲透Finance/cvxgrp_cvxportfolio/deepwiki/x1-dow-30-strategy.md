<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page Dow 30 Strategy · fetched 2026-11-12 -->

# Dow 30 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/case_shiller.py](examples/case_shiller.py)
- [examples/dow30.py](examples/dow30.py)
- [examples/hello_world.py](examples/hello_world.py)
- [examples/multiperiod_tcost.py](examples/multiperiod_tcost.py)
- [examples/sp500_ndx100.py](examples/sp500_ndx100.py)
- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/dow30_daily_initial_holdings.json](examples/strategies/dow30_daily_initial_holdings.json)
- [examples/strategies/dow30_daily_target_weights.json](examples/strategies/dow30_daily_target_weights.json)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily.py](examples/strategies/sp500_daily.py)
- [examples/strategies/sp500_daily_hyper_parameters.json](examples/strategies/sp500_daily_hyper_parameters.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)
- [examples/timing.py](examples/timing.py)
- [strategies_runner.sh](strategies_runner.sh)

</details>



## Introduction

The Dow 30 Strategy is a daily portfolio optimization strategy implementing a long-only allocation among the components of the Dow Jones Industrial Average. It uses Cvxportfolio's optimization framework to generate target weights based on a combination of returns forecasts, risk models, and transaction costs. The strategy is executed daily, shortly after market open, to rebalance the portfolio according to optimized target weights.

Sources: [examples/strategies/dow30_daily.py](), [strategies_runner.sh:21-35]()

## Strategy Overview

The Dow 30 Strategy employs a `SinglePeriodOptimization` policy that balances expected returns against risk and trading costs. It is a long-only, unit leverage allocation that optimizes a portfolio of the 30 Dow Jones Industrial Average components plus a cash position (referenced as "USDOLLAR").

The strategy uses hyperparameter optimization to determine the optimal risk aversion and transaction cost aversion multipliers. The optimization aims to maximize the Sharpe ratio over a historical period. The system executes daily around 10:00 AM New York time, after the market opens, allowing time for obtaining accurate opening prices.

### Strategy Flow Diagram

```mermaid
flowchart TB
    subgraph "Strategy Definition"
        PF["policy function"]
        GR["gamma_risk parameter"]
        GT["gamma_trade parameter"]
        PF --> |uses| GR
        PF --> |uses| GT
        PF --> SPO["SinglePeriodOptimization"]
    end

    subgraph "Objective Components"
        RF["ReturnsForecast"]
        RM["FullCovariance"]
        TC["StocksTransactionCost"]
        HC["StocksHoldingCost"]
        SPO --> |includes| RF
        SPO --> |includes| RM
        SPO --> |includes| TC
        SPO --> |includes| HC
    end

    subgraph "Constraints"
        LO["LongOnly"]
        LL["LeverageLimit(1)"]
        SPO --> |applies| LO
        SPO --> |applies| LL
    end

    subgraph "Daily Execution"
        SE["strategy_executor.py"]
        HP["Hyperparameter\nOptimization"]
        TW["Target Weights\n(dow30_daily_target_weights.json)"]
        IH["Initial Holdings\n(dow30_daily_initial_holdings.json)"]
        SE --> |optimizes| HP
        HP --> |optimizes| GR
        HP --> |optimizes| GT
        SE --> |executes| PF
        PF --> |generates| TW
        TW --> |updates| IH
    end
    
    subgraph "Automation"
        CRON["Cron Job"]
        SH["strategies_runner.sh"]
        CRON --> |triggers| SH
        SH --> |runs| SE
    end
```

Sources: [examples/strategies/dow30_daily.py](), [examples/strategies/strategy_executor.py:52-105](), [strategies_runner.sh:36-52]()

## Implementation Details

### Policy Structure

The Dow 30 Strategy is implemented using a function that creates a `SinglePeriodOptimization` policy with tunable hyperparameters. The core of the strategy is defined by:

1. An objective function that combines:
   - Returns forecast (positive component)
   - Risk model (negative component, scaled by gamma_risk)
   - Transaction costs (negative component, scaled by gamma_trade)
   - Holding costs (negative component)

2. Constraints that ensure:
   - Long-only positions (no short selling)
   - Unit leverage (fully invested portfolio)

### Portfolio Composition

The strategy invests in the 30 components of the Dow Jones Industrial Average, which includes major companies like Apple, Microsoft, and Nike. Looking at the target weights JSON file, we can see that the strategy tends to allocate most capital to a subset of stocks, with MSFT, AAPL, and UNH typically receiving the largest allocations.

For example, on January 26, 2024, the top allocations were:
- MSFT: 29.45%
- AAPL: 23.85%
- UNH: 9.58%
- CRM: 9.38%
- HD: 11.55%

While many other stocks received negligible allocations (effectively zero).

### Component Diagram

```mermaid
graph TD
    subgraph "Strategy Files"
        DOW["dow30_daily.py"]
        TW["dow30_daily_target_weights.json"]
        IH["dow30_daily_initial_holdings.json"]
        HP["dow30_daily_hyper_parameters.json"]
        DOW --> |generates| TW
        DOW --> |uses| IH
        DOW --> |uses| HP
    end
    
    subgraph "Policy Components"
        POL["policy(gamma_risk, gamma_trade)"]
        OBJ["Objective Terms"]
        CON["Constraints"]
        DOW --> |defines| POL
        POL --> |configures| OBJ
        POL --> |configures| CON
        
        OBJ --> RF["ReturnsForecast()"]
        OBJ --> RM["FullCovariance()"]
        OBJ --> TC["StocksTransactionCost()"]
        OBJ --> HC["StocksHoldingCost()"]
        
        CON --> LO["LongOnly()"]
        CON --> LL["LeverageLimit(1)"]
    end
    
    subgraph "Execution Framework"
        SE["strategy_executor.py"]
        MAIN["main() function"]
        RHP["run_hyperparameters()"]
        RES["run_execute_strategy()"]
        SE --> |defines| MAIN
        MAIN --> |calls| RHP
        MAIN --> |calls| RES
        DOW --> |invokes| SE
    end
```

Sources: [examples/strategies/dow30_daily.py](), [examples/strategies/strategy_executor.py:52-105](), [examples/strategies/dow30_daily_target_weights.json:1-34]()

## Execution Process

The Dow 30 Strategy operates on a daily basis, with the following execution flow:

1. **Scheduling**: A cron job triggers the `strategies_runner.sh` script at 10:00 AM New York time (shortly after market open).

2. **Data Acquisition**: The strategy uses market data including:
   - Opening prices from the previous trading session
   - Historical prices for returns and covariance estimation
   - Volume data for market benchmarking

3. **Optimization**:
   - Periodically runs hyperparameter optimization (not every day)
   - Uses optimal parameters to create the policy
   - Applies the policy to current market data and holdings

4. **Execution**:
   - Generates target weights for the current trading day
   - Stores these weights in `dow30_daily_target_weights.json`
   - Updates and maintains the holdings in `dow30_daily_initial_holdings.json`

5. **Version Control**:
   - The script commits the updated JSON files to the git repository
   - This creates an audit trail and history of the strategy's decisions

### Execution Timeline

```mermaid
sequenceDiagram
    participant CJ as "Cron Job"
    participant SR as "strategies_runner.sh"
    participant SE as "strategy_executor.py"
    participant DP as "dow30_daily.py"
    participant MD as "Market Data"
    participant JS as "JSON Storage"
    participant GR as "Git Repository"
    
    CJ->>SR: Trigger at 10:00 AM NY time
    SR->>GR: Pull latest changes
    SR->>DP: Execute strategy
    DP->>MD: Request market data
    MD->>DP: Return prices, volumes, etc.
    DP->>SE: Invoke strategy executor
    
    Note over SE: Create policy with optimal parameters
    SE->>MD: Get current market state
    MD->>SE: Return market data
    SE->>SE: Apply policy to generate target weights
    
    SE->>JS: Store target weights
    SE->>JS: Update holdings
    SR->>GR: Add JSON files
    SR->>GR: Commit changes
    SR->>GR: Push to repository
```

Sources: [strategies_runner.sh:36-52](), [examples/strategies/strategy_executor.py:107-337]()

## Hyperparameter Optimization

The Dow 30 Strategy optimizes two key hyperparameters:

1. **gamma_risk**: Controls the risk aversion of the strategy. Higher values make the strategy more conservative.
2. **gamma_trade**: Controls the transaction cost aversion. Higher values result in less frequent trading.

These parameters are optimized to maximize the Sharpe ratio of the strategy over a historical period. The optimization process:

1. Defines a range of values for each parameter
2. Backtests the strategy with different parameter combinations
3. Selects the combination that maximizes the objective (Sharpe ratio)
4. Stores the optimal parameters in a JSON file for use in live trading

The optimization isn't run daily but periodically to adapt to changing market conditions.

Sources: [examples/strategies/strategy_executor.py:107-169](), [examples/strategies/dow30_daily.py]()

## Portfolio Management

The strategy maintains two key files for tracking:

1. **Target Weights** (`dow30_daily_target_weights.json`): Contains the optimal portfolio weights calculated for each trading day. These represent the desired allocation of capital across the Dow 30 stocks.

2. **Initial Holdings** (`dow30_daily_initial_holdings.json`): Tracks the actual portfolio holdings at the beginning of each trading day, reflecting the results of previous executions.

By comparing these files over time, we can analyze how the strategy evolves and adapts to market conditions. The weights file shows that the strategy typically concentrates positions in a subset of stocks, while maintaining smaller or zero positions in others.

Examining the target weights over time shows that the strategy maintains relatively stable allocations to key holdings like AAPL, MSFT, and UNH, with more variation in smaller positions.

Sources: [examples/strategies/dow30_daily_target_weights.json:1-34](), [examples/strategies/dow30_daily_initial_holdings.json:1-34]()

## Integration with Cvxportfolio Framework

The Dow 30 Strategy integrates with the broader Cvxportfolio framework as shown in the relationship diagram below:

```mermaid
graph TD
    subgraph "Cvxportfolio Core"
        POL["Policy"]
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
        POL --> SPO
        POL --> MPO
    end
    
    subgraph "Strategy-Specific"
        DOW["dow30_daily.py"]
        DOW --> |uses| SPO
    end
    
    subgraph "Objective Terms"
        RF["ReturnsForecast"]
        RM["Risk Models"]
        TC["Transaction Costs"]
        HC["Holding Costs"]
        
        RM --> FCOV["FullCovariance"]
        RM --> DCOV["DiagonalCovariance"]
        RM --> FMC["FactorModelCovariance"]
        
        TC --> STC["StocksTransactionCost"]
        HC --> SHC["StocksHoldingCost"]
        
        SPO --> |uses| RF
        SPO --> |uses| RM
        SPO --> |uses| TC
        SPO --> |uses| HC
    end
    
    subgraph "Constraints"
        CON["Constraints"]
        CON --> LO["LongOnly"]
        CON --> LL["LeverageLimit"]
        CON --> MN["MarketNeutral"]
        
        SPO --> |applies| CON
    end
    
    subgraph "Execution"
        SE["strategy_executor.py"]
        SE --> DOW
        SE --> |runs| BT["Backtesting"]
        SE --> |optimizes| HP["Hyperparameters"]
        SE --> |produces| JS["JSON Files"]
    end
```

Sources: [examples/strategies/strategy_executor.py:52-105](), [examples/strategies/dow30_daily.py]()

## Conclusion

The Dow 30 Strategy demonstrates a practical application of portfolio optimization using the Cvxportfolio framework. It implements a long-only allocation strategy for the Dow Jones Industrial Average components, using single-period optimization with custom hyperparameters for risk and transaction cost aversion.

The daily execution process is automated through a cron job, ensuring consistent application of the strategy after market open. The target weights and actual holdings are stored in JSON files and version-controlled in a git repository, providing a transparent record of the strategy's decisions over time.

The strategy's implementation showcases key features of the Cvxportfolio framework, including policy definition, objective component configuration, constraint application, and hyperparameter optimization.

---

