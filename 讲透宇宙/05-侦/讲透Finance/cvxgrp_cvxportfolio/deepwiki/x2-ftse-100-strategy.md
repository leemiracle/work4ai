<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page FTSE 100 Strategy · fetched 2026-11-12 -->

# FTSE 100 Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strategies/ftse100_daily.py](examples/strategies/ftse100_daily.py)
- [examples/strategies/ftse100_daily_hyper_parameters.json](examples/strategies/ftse100_daily_hyper_parameters.json)
- [examples/strategies/ftse100_daily_initial_holdings.json](examples/strategies/ftse100_daily_initial_holdings.json)
- [examples/strategies/ftse100_daily_target_weights.json](examples/strategies/ftse100_daily_target_weights.json)
- [examples/universes.py](examples/universes.py)

</details>



The FTSE 100 Strategy is a daily portfolio optimization strategy implemented in the cvxportfolio framework, focused on trading stocks within the FTSE 100 index. This page documents the strategy's purpose, components, implementation details, and execution flow.

For information about other market-specific strategies, see [Market-Specific Strategies](#3.3).

## Overview

The FTSE 100 Strategy is a long-only, unit leverage allocation strategy that operates on the FTSE 100 universe, which comprises the 100 largest companies listed on the London Stock Exchange. The strategy uses single-period optimization to determine optimal portfolio weights, balancing expected returns against risk and transaction costs.

The strategy is designed to be executed daily with hyperparameters that are periodically optimized to maximize the Sharpe ratio.

Sources: 
- [examples/strategies/ftse100_daily.py:17-28]()
- [examples/universes.py:96-109]()

## Strategy Components

### FTSE 100 Universe

The strategy operates on the FTSE 100 universe defined in `examples/universes.py`. The universe consists of stock tickers from the 100 largest companies on the London Stock Exchange, with suffix '.L' appended to match Yahoo Finance's ticker format. The cash key is set to 'GBPOUND' for British pound sterling.

```
FTSE100 = ['AAF.L', 'AAL.L', 'ABF.L', ..., 'WPP.L', 'WTB.L']
```

Sources:
- [examples/universes.py:96-109]()

### Policy Function

The strategy is implemented through a `policy` function that creates a `SinglePeriodOptimization` object. This function defines the optimization objective and constraints, and handles the hyperparameters.

```python
def policy(gamma_risk, gamma_trade):
    gamma_risk_hp = cvx.Gamma(initial_value=gamma_risk)
    gamma_trade_hp = cvx.Gamma(initial_value=gamma_trade)
    return cvx.SinglePeriodOptimization(
        cvx.ReturnsForecast()
        - gamma_risk_hp * (
            cvx.FullCovariance() + 0.05 * cvx.RiskForecastError())
        - gamma_trade_hp * cvx.StocksTransactionCost(),
        [cvx.LongOnly(),  cvx.LeverageLimit(1)],
        benchmark=cvx.Uniform(),
        ignore_dpp=True,
        solver='CLARABEL'
    ), {'gamma_risk': gamma_risk_hp, 'gamma_trade': gamma_trade_hp}
```

Sources:
- [examples/strategies/ftse100_daily.py:41-64]()

### Objective Function Components

The objective function consists of three main components:

1. **Returns Forecast**: `cvx.ReturnsForecast()` - Maximizes expected returns based on historical data
2. **Risk Model**: `cvx.FullCovariance() + 0.05 * cvx.RiskForecastError()` - Minimizes portfolio variance and accounts for forecast error
3. **Transaction Costs**: `cvx.StocksTransactionCost()` - Minimizes the costs of trading

Each component is weighted by hyperparameters (`gamma_risk` and `gamma_trade`) that are optimized to maximize the Sharpe ratio.

Sources:
- [examples/strategies/ftse100_daily.py:55-59]()

### Constraints

The strategy imposes two key constraints:
- **Long Only**: `cvx.LongOnly()` - No short positions allowed
- **Leverage Limit**: `cvx.LeverageLimit(1)` - Total investment limited to 100% of capital

Sources:
- [examples/strategies/ftse100_daily.py:60]()

## Strategy Components Diagram

```mermaid
graph TD
    ftse100_strategy["FTSE 100 Strategy"] --> ftse100_universe["FTSE100 Universe"]
    ftse100_strategy --> policy_function["policy() Function"]
    policy_function --> single_period_opt["cvx.SinglePeriodOptimization"]
    single_period_opt --> objective_function["Objective Function"]
    single_period_opt --> constraints["Constraints"]
    single_period_opt --> benchmark["cvx.Uniform() Benchmark"]
    objective_function --> returns_forecast["cvx.ReturnsForecast()"]
    objective_function --> risk_model["Risk Model"]
    objective_function --> transaction_costs["cvx.StocksTransactionCost()"]
    risk_model --> full_covariance["cvx.FullCovariance()"]
    risk_model --> risk_forecast_error["cvx.RiskForecastError()"]
    constraints --> long_only["cvx.LongOnly()"]
    constraints --> leverage_limit["cvx.LeverageLimit(1)"]
```

Sources:
- [examples/strategies/ftse100_daily.py:41-64]()

## Configuration and Parameters

### Hyperparameters

The strategy uses two key hyperparameters that control the trade-offs in the objective function:

- `gamma_risk`: Risk aversion multiplier (initial value: 10.0)
- `gamma_trade`: Transaction cost aversion multiplier (initial value: 1.0)

These hyperparameters are stored in `ftse100_daily_hyper_parameters.json` and are periodically optimized based on historical performance.

| Timestamp | gamma_risk | gamma_trade |
|-----------|------------|-------------|
| 2024-02-16 | 2.357947691 | 1.21 |
| 2024-02-19 | 10.0 | 1.1 |

Sources:
- [examples/strategies/ftse100_daily.py:38]()
- [examples/strategies/ftse100_daily_hyper_parameters.json:1-10]()

### Initial Holdings and Target Weights

The strategy manages two key data files:

1. **Initial Holdings**: Stored in `ftse100_daily_initial_holdings.json`, contains current positions in each stock and cash
2. **Target Weights**: Stored in `ftse100_daily_target_weights.json`, contains the optimized allocation weights for each asset

Both files are structured as JSON objects with timestamps as keys, and assets/weights as nested key-value pairs.

Sources:
- [examples/strategies/ftse100_daily_initial_holdings.json:1-619]()
- [examples/strategies/ftse100_daily_target_weights.json:1-104]()

## Execution Flow

### Production Execution

When executed in production mode (`RESEARCH = False`), the strategy follows these steps:

1. The `policy` function creates a `SinglePeriodOptimization` object with configured hyperparameters
2. The `main` function from `strategy_executor.py` is called with the policy function, universe, and other parameters
3. The simulator loads market data for the FTSE 100 universe
4. Hyperparameters may be optimized based on historical data starting from `HYPERPAR_OPTIMIZE_START`
5. The strategy computes optimal target weights for the portfolio
6. Results are saved to the JSON output files

### Research Mode

In research mode (`RESEARCH = True`), the strategy:

1. Creates a market simulator with the FTSE 100 universe
2. Performs backtests against benchmark strategies (Uniform, Market, ETF)
3. Optimizes hyperparameters to maximize the Sharpe ratio
4. Visualizes performance through plots of cumulative returns and growth rates

## Execution Flow Diagram

```mermaid
graph TD
    run_script["Run ftse100_daily.py"] --> research_mode{"RESEARCH?"}
    research_mode -->|"False"| call_main["main() from strategy_executor.py"]
    research_mode -->|"True"| perform_research["Research Mode"]
    
    call_main --> create_policy["Create policy with Hyperparameters"]
    create_policy --> single_period_opt["cvx.SinglePeriodOptimization"]
    call_main --> optimize_hyperparams["Optimize Hyperparameters"]
    optimize_hyperparams --> objective["OBJECTIVE='sharpe_ratio'"]
    call_main --> backtest["Backtest Strategy"]
    backtest --> simulator["cvx.StockMarketSimulator"]
    simulator --> market_data["Market Data"]
    simulator --> universe["FTSE100 Universe"]
    simulator --> cash_key["cash_key='GBPOUND'"]
    backtest --> save_results["Save Results"]
    save_results --> target_weights["ftse100_daily_target_weights.json"]
    save_results --> initial_holdings["ftse100_daily_initial_holdings.json"]
    save_results --> hyper_params_json["ftse100_daily_hyper_parameters.json"]
    
    perform_research --> research_sim["cvx.StockMarketSimulator"]
    perform_research --> backtest_benchmarks["Backtest Benchmarks"]
    backtest_benchmarks --> uniform["cvx.Uniform()"]
    backtest_benchmarks --> market["cvx.MarketBenchmark()"]
    backtest_benchmarks --> etf["ETF (VUKE.L)"]
    perform_research --> research_optimize["Optimize Hyperparameters"]
    perform_research --> plot["Plot Results"]
```

Sources:
- [examples/strategies/ftse100_daily.py:66-122]()

## Integration with Cvxportfolio Ecosystem

```mermaid
graph TD
    subgraph "FTSE 100 Strategy Implementation"
        ftse100_daily["ftse100_daily.py"] --> policy_function["policy() Function"]
        ftse100_daily --> strategy_executor["strategy_executor.py"]
        ftse100_daily --> initial_values["INITIAL_VALUES"]
        initial_values --> gamma_risk["gamma_risk = 10.0"]
        initial_values --> gamma_trade["gamma_trade = 1.0"]
        policy_function --> single_period_opt["cvx.SinglePeriodOptimization"]
        policy_function --> hyper_params["Hyperparameters"]
        hyper_params --> gamma_risk_hp["gamma_risk"]
        hyper_params --> gamma_trade_hp["gamma_trade"]
    end
    
    subgraph "Cvxportfolio Framework"
        single_period_opt --> market_simulator["cvx.StockMarketSimulator"]
        single_period_opt --> objective_terms["Objective Terms"]
        single_period_opt --> constraint_terms["Constraint Terms"]
        market_simulator --> backtest["backtest()"]
        market_simulator --> optimize_hyperparameters["optimize_hyperparameters()"]
        objective_terms --> returns_forecast["cvx.ReturnsForecast()"]
        objective_terms --> risk_model["cvx.FullCovariance()"]
        objective_terms --> transaction_costs["cvx.StocksTransactionCost()"]
        constraint_terms --> long_only["cvx.LongOnly()"]
        constraint_terms --> leverage_limit["cvx.LeverageLimit(1)"]
    end
    
    ftse100_daily --> universes["examples/universes.py"]
    universes --> ftse100["FTSE100"]
    strategy_executor --> save_outputs["Save Outputs"]
    save_outputs --> target_weights["ftse100_daily_target_weights.json"]
    save_outputs --> initial_holdings["ftse100_daily_initial_holdings.json"]
    save_outputs --> hyper_params_json["ftse100_daily_hyper_parameters.json"]
```

Sources:
- [examples/strategies/ftse100_daily.py:1-122]()
- [examples/universes.py:96-109]()
- [examples/strategies/ftse100_daily_initial_holdings.json:1-619]()
- [examples/strategies/ftse100_daily_target_weights.json:1-104]()
- [examples/strategies/ftse100_daily_hyper_parameters.json:1-10]()

## Performance Evaluation

The FTSE 100 Strategy's performance is measured using the Sharpe ratio (excess return per unit of risk). The objective function for hyperparameter optimization is set to `'sharpe_ratio'`, which aims to maximize risk-adjusted returns.

In research mode, the strategy's performance is benchmarked against:
- Uniform allocation across the FTSE 100 stocks
- Market benchmark allocation
- VUKE.L ETF (which tracks the FTSE 100 index)

Performance metrics and visualizations show the cumulative returns and growth rates over the backtest period.

Sources:
- [examples/strategies/ftse100_daily.py:36]()
- [examples/strategies/ftse100_daily.py:76-122]()

---

