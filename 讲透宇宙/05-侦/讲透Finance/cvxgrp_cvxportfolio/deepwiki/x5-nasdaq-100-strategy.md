<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page NASDAQ 100 Strategy · fetched 2026-11-12 -->

# NASDAQ 100 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOs_ROADMAP.rst](TODOs_ROADMAP.rst)
- [examples/etfs.py](examples/etfs.py)
- [examples/market_neutral.py](examples/market_neutral.py)
- [examples/market_neutral_nocosts.py](examples/market_neutral_nocosts.py)
- [examples/paper_examples/common.py](examples/paper_examples/common.py)
- [examples/paper_examples/data_risk_model.py](examples/paper_examples/data_risk_model.py)
- [examples/paper_examples/hello_world.py](examples/paper_examples/hello_world.py)
- [examples/paper_examples/multi_period_opt.py](examples/paper_examples/multi_period_opt.py)
- [examples/paper_examples/portfolio_simulation.py](examples/paper_examples/portfolio_simulation.py)
- [examples/paper_examples/rank_and_spo.py](examples/paper_examples/rank_and_spo.py)
- [examples/paper_examples/real_time_optimization.py](examples/paper_examples/real_time_optimization.py)
- [examples/paper_examples/single_period_opt.py](examples/paper_examples/single_period_opt.py)
- [examples/paper_examples/single_period_opt_lin_tcost.py](examples/paper_examples/single_period_opt_lin_tcost.py)
- [examples/paper_examples/solution_time.py](examples/paper_examples/solution_time.py)
- [examples/regression_covariance.py](examples/regression_covariance.py)
- [examples/risk_models.py](examples/risk_models.py)
- [examples/strategies/dow30_daily.py](examples/strategies/dow30_daily.py)
- [examples/strategies/ndx100_daily.py](examples/strategies/ndx100_daily.py)
- [examples/strategies/ndx100_daily_hyper_parameters.json](examples/strategies/ndx100_daily_hyper_parameters.json)
- [examples/strategies/ndx100_daily_initial_holdings.json](examples/strategies/ndx100_daily_initial_holdings.json)
- [examples/strategies/ndx100_daily_target_weights.json](examples/strategies/ndx100_daily_target_weights.json)
- [examples/strategies/sp500_daily_initial_holdings.json](examples/strategies/sp500_daily_initial_holdings.json)
- [examples/strategies/sp500_daily_target_weights.json](examples/strategies/sp500_daily_target_weights.json)
- [examples/strategies/sp500_targetvol_daily.py](examples/strategies/sp500_targetvol_daily.py)
- [examples/strategies/strategy_executor.py](examples/strategies/strategy_executor.py)

</details>



The NASDAQ 100 Strategy is a daily trading strategy implemented within the cvxportfolio framework that focuses on optimizing portfolio allocation across the NASDAQ 100 stock universe. This strategy aims to outperform benchmark indices like the QQQ ETF through a convex optimization approach that balances expected returns against risk and transaction costs.

For information about other market-specific strategies, see the Market-Specific Strategies overview [Market-Specific Strategies](#3.3).

## 1. Strategy Overview

The NASDAQ 100 Strategy implements a single-period optimization policy that trades daily on the NASDAQ 100 universe. It uses historical data to forecast returns and estimate covariance, applies risk and transaction cost constraints, and optimizes for the Sharpe ratio.

```mermaid
flowchart TD
    subgraph "Strategy Configuration"
        Config["NDX100 Configuration"] --> OptStart["Optimization Start: 2012-01-01"]
        Config --> Objective["Objective: Sharpe Ratio"]
        Config --> InitValues["Initial Values: 
        gamma_risk=20, gamma_trade=1"]
    end

    subgraph "Policy Components"
        Policy["NDX100 Policy"] --> RetForecast["ReturnsForecast"]
        Policy --> RiskModel["FullCovariance Risk Model"]
        Policy --> TCost["StocksTransactionCost"]
        Policy --> Constraints["Constraints:
        - LongOnly
        - LeverageLimit(1)"]
        Policy --> Benchmark["Benchmark: Uniform"]
        Policy --> Solver["Solver: CLARABEL"]
    end

    Config --> Policy
    Policy --> Execution["Strategy Execution"]
    Execution --> Results["Trading Decisions"]
```

Sources: [examples/strategies/ndx100_daily.py:35-68](), [examples/strategies/strategy_executor.py:16-33]()

## 2. Policy Implementation

The NASDAQ 100 Strategy is implemented as a `SinglePeriodOptimization` policy, which formulates and solves a convex optimization problem at each trading interval. The policy function creates the optimization model with specific hyperparameters that are tuned to maximize the Sharpe ratio.

### 2.1 Core Policy Components

The policy combines three main components:
- **Returns Forecast**: Predicts expected returns for the securities
- **Risk Model**: Uses a full covariance matrix to model risk
- **Transaction Cost Model**: Accounts for the costs of trading

These components are weighted by hyperparameters that control the trade-off between expected returns, risk aversion, and transaction cost aversion.

```mermaid
classDiagram
    class SinglePeriodOptimization {
        +objective terms
        +constraints
        +benchmark
        +solver
    }
    
    class ReturnsForecast {
        +forecast expected returns
    }
    
    class FullCovariance {
        +estimate risk
    }
    
    class StocksTransactionCost {
        +model trading costs
    }
    
    class Constraints {
        +LongOnly()
        +LeverageLimit(1)
    }
    
    class Hyperparameters {
        +gamma_risk
        +gamma_trade
    }
    
    SinglePeriodOptimization o-- ReturnsForecast
    SinglePeriodOptimization o-- FullCovariance
    SinglePeriodOptimization o-- StocksTransactionCost
    SinglePeriodOptimization o-- Constraints
    Hyperparameters --> SinglePeriodOptimization
```

Sources: [examples/strategies/ndx100_daily.py:45-67]()

### 2.2 Policy Function

The policy function returns both the policy object and handles to its hyperparameters, which is essential for hyperparameter optimization:

```python
def policy(gamma_risk, gamma_trade):
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_risk_hp * cvx.FullCovariance()
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [cvx.LongOnly(), cvx.LeverageLimit(1)],
        benchmark=cvx.Uniform(),
        ignore_dpp=True,
        solver='CLARABEL',
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}
```

Sources: [examples/strategies/ndx100_daily.py:45-67]()

## 3. Strategy Execution Process

The NASDAQ 100 Strategy is executed through the `strategy_executor.py` module, which handles both hyperparameter optimization and daily strategy execution.

### 3.1 Execution Flow

```mermaid
flowchart TD
    Start[Start Execution] --> Mode{Execution Mode}
    
    Mode -->|"hyperparameters"| HyperOpt[Run Hyperparameter Optimization]
    Mode -->|"strategy"| Strategy[Run Strategy]
    
    HyperOpt --> LoadHP[Load Existing Hyperparameters]
    LoadHP --> CheckHP{Already ran today?}
    CheckHP -->|Yes| End
    CheckHP -->|No| OptimizeHP[Optimize Hyperparameters]
    OptimizeHP --> StoreHP[Store Optimized Parameters]
    
    Strategy --> LoadData[Load Market Data]
    Strategy --> LoadCurrentHP[Load Current Hyperparameters]
    Strategy --> LoadHoldings[Load Current Holdings]
    LoadData & LoadCurrentHP & LoadHoldings --> Execute[Execute Strategy]
    Execute --> ComputeWeights[Compute Target Weights]
    ComputeWeights --> StoreWeights[Store Target Weights]
    ComputeWeights --> StoreHoldings[Store Updated Holdings]
    
    StoreHP --> End
    StoreWeights --> End
    StoreHoldings --> End
    
    End[End Execution]
```

Sources: [examples/strategies/strategy_executor.py:52-277]()

### 3.2 Hyperparameter Optimization

The strategy optimizes the `gamma_risk` and `gamma_trade` hyperparameters to maximize the Sharpe ratio. The optimization is performed over historical data starting from January 1, 2012.

Recent hyperparameter values:

| Date | gamma_risk | gamma_trade |
|------|------------|-------------|
| 2023-12-27 | 21.11 | 0.39 |
| 2024-01-11 | 0.91 | 0.62 |
| 2024-01-12 | 51.87 | 0.39 |
| 2024-02-16 | 32.21 | 0.09 |

Sources: [examples/strategies/ndx100_daily_hyper_parameters.json:1-18]()

### 3.3 Data Management

The strategy maintains three key files:
- **Initial Holdings**: Tracks current portfolio allocation
- **Target Weights**: Stores target allocation weights
- **Hyperparameters**: Records optimized hyperparameter values

These files are updated on each execution of the strategy.

## 4. Integration with Cvxportfolio Framework

The NASDAQ 100 Strategy leverages the broader cvxportfolio framework for portfolio optimization and execution.

```mermaid
flowchart LR
    subgraph "Strategy Definition"
        NDX["NASDAQ 100 Strategy"]
        Universe["NDX100 Universe"]
        HP["Hyperparameters"]
        Policy["Policy Function"]
    end
    
    subgraph "Cvxportfolio Framework"
        Executor["Strategy Executor"]
        Simulator["MarketSimulator"]
        Data["MarketData"]
        Optimizer["Hyperparameter Optimizer"]
    end
    
    NDX --> Executor
    Universe --> Simulator
    HP --> Optimizer
    Policy --> Executor
    
    Executor --> Simulator
    Simulator --> Data
    Optimizer --> Simulator
    
    subgraph "Output"
        Weights["Target Weights"]
        Holdings["Current Holdings"]
        Performance["Performance Metrics"]
    end
    
    Executor --> Weights
    Executor --> Holdings
    Simulator --> Performance
```

Sources: [examples/strategies/strategy_executor.py:16-33](), [examples/strategies/ndx100_daily.py:97-118]()

## 5. Performance and Holdings

### 5.1 Current Holdings

The strategy maintains a portfolio of NASDAQ 100 stocks with varying allocations. Initially, the strategy starts with all cash (USDOLLAR) and gradually builds positions across the NASDAQ 100 universe.

Sample of recent holdings (partial list):

| Ticker | Allocation (USD) |
|--------|------------------|
| AAPL   | 64,542.84        |
| AMZN   | 66,202.08        |
| NVDA   | 146,847.33       |
| TSLA   | 213,046.69       |
| META   | 29,026.14        |
| MSFT   | 51,724.00        |

Sources: [examples/strategies/ndx100_daily_initial_holdings.json:1042-1144]()

### 5.2 Target Weights

The strategy computes target weights for each security in the NASDAQ 100 universe. These weights represent the ideal allocation that maximizes the strategy's objective.

Sample of recent target weights (partial list):

| Ticker | Target Weight |
|--------|---------------|
| AAPL   | 0.0655        |
| AMZN   | 0.0662        |
| NVDA   | 0.1439        |
| TSLA   | 0.2225        |
| META   | 0.0281        |
| MSFT   | 0.0514        |

Sources: [examples/strategies/ndx100_daily_target_weights.json:1042-1144]()

## 6. Running the Strategy

The NASDAQ 100 Strategy can be run in two modes:
- **Hyperparameter Optimization Mode**: Optimizes the strategy's hyperparameters
- **Strategy Execution Mode**: Executes the strategy with the current hyperparameters

To run the strategy from the command line:

```
# For hyperparameter optimization
python -m examples.strategies.ndx100_daily hyperparameters

# For strategy execution
python -m examples.strategies.ndx100_daily strategy
```

Sources: [examples/strategies/ndx100_daily.py:115-118](), [examples/strategies/strategy_executor.py:79-94]()

## 7. Comparison with Other Strategies

The NASDAQ 100 Strategy is similar in structure to other market-specific strategies like the Dow 30 Strategy, but with a different universe and potentially different hyperparameter values. The strategy has shown promising results in backtests, outperforming benchmark indices like the QQQ ETF.

Sources: [examples/strategies/ndx100_daily.py:17-34](), [examples/strategies/dow30_daily.py:17-37]()

---

