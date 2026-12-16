<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page Holding Costs · fetched 2026-11-12 -->

# Holding Costs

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
- [cvxportfolio/tests/__main__.py](cvxportfolio/tests/__main__.py)
- [cvxportfolio/tests/test_result.py](cvxportfolio/tests/test_result.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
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
- [examples/strategies/marketneutral_daily.py](examples/strategies/marketneutral_daily.py)
- [examples/strategies/marketneutral_daily_hyper_parameters.json](examples/strategies/marketneutral_daily_hyper_parameters.json)

</details>



Holding costs represent the expenses associated with maintaining positions in a portfolio over time. In cvxportfolio, these costs include borrowing fees for short positions, potential fees for long positions, and dividend income from assets. This page documents how holding costs are modeled and implemented in the library for both simulation and optimization purposes.

For information about transaction costs that occur when trading, see [Transaction Costs](#2.4.3).

## 1. Overview

Holding costs are a critical component of portfolio management, particularly for strategies involving short positions or leveraged portfolios. These costs directly impact portfolio performance and can significantly influence optimal asset allocation decisions.

In cvxportfolio, holding costs are represented mathematically as:

$$s^T_t {(h^+_t)}_- + l^T_t {(h^+_t)}_+ - d^T_t h^+_t$$

Where:
- $s_t$ represents the short borrowing fees
- $l_t$ represents fees on long positions
- $d_t$ represents dividend rates
- ${(h^+_t)}_-$ denotes the negative (short) components of the post-trade holdings
- ${(h^+_t)}_+$ denotes the positive (long) components of the post-trade holdings

The holding costs are deducted from the portfolio value at each time step in a simulation, and they are included as a penalty term in the objective function for optimization-based policies.

```mermaid
graph TD
    subgraph "Holding Cost Components"
        SF["Short Fees"] --> HC["Holding Costs"]
        LF["Long Fees"] --> HC
        DIV["Dividends"] --> HC
    end
    
    subgraph "Usage Contexts"
        HC --> SIM["Simulation"]
        HC --> OPT["Optimization"]
    end
    
    subgraph "Simulation"
        SIM --> SMC["StockMarketSimulator"]
        SIM --> BT["Backtest Results"]
    end
    
    subgraph "Optimization"
        OPT --> SPO["SinglePeriodOptimization"]
        OPT --> MPO["MultiPeriodOptimization"]
    end
```

Sources: [cvxportfolio/costs.py:515-564](). 

## 2. Holding Cost Classes

The cvxportfolio library provides two main classes for holding costs:

### 2.1 Base HoldingCost Class

The `HoldingCost` class is the generic implementation that can be used for any type of assets. It allows for flexible specification of short fees, long fees, dividends, and other parameters.

```mermaid
classDiagram
    class SimulatorCost {
        +simulate()
    }
    class Cost {
        +compile_to_cvxpy()
    }
    Cost <|-- SimulatorCost
    SimulatorCost <|-- HoldingCost
    HoldingCost <|-- StocksHoldingCost
    
    class HoldingCost {
        +short_fees
        +long_fees
        +dividends
        +periods_per_year
        +__init__(short_fees, long_fees, dividends, periods_per_year)
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class StocksHoldingCost {
        +__init__(short_fees=5.0, long_fees=None, dividends=None)
    }
```

Sources: [cvxportfolio/costs.py:515-613](), [cvxportfolio/costs.py:95-111]()

#### Key Parameters

The `HoldingCost` class accepts the following parameters:

- **short_fees**: Annual percentage fees applied to short positions. These represent the cost of borrowing securities for short sales.
- **long_fees**: Annual percentage fees applied to long positions. These could represent management fees or other costs of maintaining long positions.
- **dividends**: Dividend rates per period that provide income from assets.
- **periods_per_year**: Number of trading periods per year, used to convert annual fee percentages to per-period fees.

In optimization, the `periods_per_year` parameter is estimated from historical data by default. In simulation, the actual time length between trading periods is used to calculate the holding cost, which means weekend periods will have higher holding costs than weekday periods.

Sources: [cvxportfolio/costs.py:515-564](), [cvxportfolio/costs.py:455-513]()

### 2.2 StocksHoldingCost Class

The `StocksHoldingCost` class is a specialized version of `HoldingCost` with default values suitable for liquid stocks in the US market.

```python
# Default parameters for StocksHoldingCost
short_fees = 5.0  # 5% annual borrowing fee for short positions
long_fees = None  # No fees on long positions by default
dividends = None  # No dividend modeling by default
```

This class provides a convenient way to include realistic holding costs for stock portfolios without needing to specify all parameters individually.

Sources: [cvxportfolio/costs.py:866-885]()

## 3. Using Holding Costs in Simulation

### 3.1 Default Inclusion in StockMarketSimulator

The `StocksHoldingCost` class is included by default in the `StockMarketSimulator`, which means that backtest results automatically account for the cost of borrowing securities for short positions.

```mermaid
graph LR
    subgraph "MarketSimulator"
        MS["MarketSimulator"]
        SMS["StockMarketSimulator"]
        MS --> SMS
    end
    
    subgraph "Default Costs"
        STC["StocksTransactionCost"]
        SHC["StocksHoldingCost"]
    end
    
    SMS --> STC
    SMS --> SHC
    
    SHC --> SHORT["short_fees: 5.0%"]
    
    subgraph "Backtest"
        BT["backtest()"]
        RES["BacktestResult"]
    end
    
    SMS --> BT
    BT --> RES
    RES --> COSTS["costs['StocksHoldingCost']"]
```

Sources: [cvxportfolio/simulator.py:803-865](), [cvxportfolio/result.py:234-242]()

### 3.2 Custom Holding Costs in Simulation

You can provide custom holding costs to the simulator by specifying them in the `costs` parameter:

```python
simulator = cvx.MarketSimulator(
    universe, 
    costs=[cvx.HoldingCost(short_fees=10)]  # Custom 10% annual borrowing fee
)
backtest_result = simulator.backtest(policy)
```

The holding costs are applied at each time step in the simulation, directly reducing the portfolio's cash balance.

Sources: [cvxportfolio/simulator.py:344-366](), [cvxportfolio/simulator.py:803-865]()

## 4. Using Holding Costs in Optimization

### 4.1 Including Holding Costs in Policy Objectives

Holding costs can be included in the objective of optimization-based policies to make the optimizer aware of these costs when determining the optimal allocation:

```python
policy = cvx.SinglePeriodOptimization(
    objective = cvx.ReturnsForecast() 
        - 0.5 * cvx.FullCovariance() 
        - cvx.HoldingCost(short_fees=10),  # 10% annual borrowing fee
    constraints = [cvx.LeverageLimit(3)]
)
```

By including holding costs in the objective, the optimizer will balance expected returns against risk and the cost of maintaining positions, potentially reducing the allocation to assets with high borrowing fees.

Sources: [cvxportfolio/costs.py:55-71](), [examples/strategies/marketneutral_daily.py:58-71]()

### 4.2 Balancing Holding Costs with Other Objectives

The impact of holding costs on the optimization can be controlled by multiplying the holding cost term by a coefficient:

```python
gamma_hold = 2.0  # Increase importance of holding costs

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() 
    - 0.5 * cvx.FullCovariance() 
    - gamma_hold * cvx.StocksHoldingCost(),
    constraints = [cvx.LeverageLimit(3)]
)
```

The coefficient `gamma_hold` determines how much the optimizer should prioritize minimizing holding costs relative to other objectives like maximizing expected returns or minimizing risk.

Sources: [examples/strategies/marketneutral_daily.py:58-71](), [cvxportfolio/costs.py:110-142]()

## 5. Implementation Details

### 5.1 Conversion of Annual Fees to Per-Period Fees

Holding costs are typically specified as annual percentages, but they need to be applied on a per-period basis in both simulation and optimization. The library handles this conversion internally:

```mermaid
graph TD
    subgraph "Annual Fees"
        AF["Annual Fee (e.g., 5%)"]
    end
    
    subgraph "Conversion Logic"
        PPY["Periods Per Year Calculation"]
        CONV["Annual to Per-Period Conversion"]
    end
    
    subgraph "Applied Fees"
        OP["Optimization: Estimated Average Period Length"]
        SIM["Simulation: Actual Period Length"]
    end
    
    AF --> CONV
    PPY --> CONV
    CONV --> OP
    CONV --> SIM
    
    subgraph "Special Case"
        WE["Weekend Periods: Higher Per-Period Fee"]
        WD["Weekday Periods: Lower Per-Period Fee"]
    end
    
    SIM --> WE
    SIM --> WD
```

In optimization, the average period length is estimated from historical data. In simulation, the actual time difference between consecutive trading timestamps is used, which means that holding costs over weekends or holidays will be higher than on normal trading days.

Sources: [cvxportfolio/costs.py:455-513](), [cvxportfolio/costs.py:333-345]()

### 5.2 Handling in Simulation vs. Optimization

The `HoldingCost` class behaves differently in simulation and optimization contexts:

**In Simulation**:
- Applied to post-trade holdings for each period
- Uses actual period length for fee calculation
- Directly reduces the portfolio's cash balance

**In Optimization**:
- Included as a penalty term in the objective function
- Uses estimated average period length
- Influences the optimizer's allocation decisions

The `YearDividedByTradingPeriod` helper class is used to handle this difference in behavior.

Sources: [cvxportfolio/costs.py:455-513](), [cvxportfolio/simulator.py:344-366]()

## 6. Practical Examples

### 6.1 Market Neutral Strategy with Holding Costs

Here's an example from the codebase that shows a market neutral strategy that incorporates holding costs:

```python
# Define strategy with holding costs
TARGET_LEVERAGE = 7
ANNUAL_SHORT_FEE = 0.5  # percent

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast()
    - gamma_hold_hp * cvx.StocksHoldingCost(short_fees=ANNUAL_SHORT_FEE)
    - gamma_trade_hp * cvx.StocksTransactionCost(),
    [
        cvx.LeverageLimit(TARGET_LEVERAGE),
        cvx.MarketNeutral(),
        cvx.DollarNeutral(),
        cvx.FullCovariance() <= cvx.AnnualizedVolatility(TARGET_ANNUAL_VOL),
    ]
)
```

This strategy uses optimization to balance expected returns against transaction costs and holding costs within constraints like leverage limits and market neutrality.

Sources: [examples/strategies/marketneutral_daily.py:58-71]()

### 6.2 Impact of Holding Costs on Portfolio Allocation

The impact of holding costs is particularly relevant for strategies that involve:

1. **Short positions**: Borrowing fees for short positions can significantly impact returns, especially for hard-to-borrow securities.
2. **Leveraged portfolios**: Higher leverage means more exposure to holding costs.
3. **Long-term positions**: The longer positions are held, the more impact holding costs have on cumulative returns.

By including holding costs in optimization, the policy will tend to:
- Reduce allocation to assets with high borrowing fees
- Potentially prefer long positions over short positions
- Consider the trade-off between expected returns and ongoing costs

Sources: [cvxportfolio/costs.py:515-564](), [cvxportfolio/simulator.py:344-366]()

## 7. Summary

Holding costs are an essential component of portfolio management that can significantly impact performance over time. The cvxportfolio library provides flexible tools for modeling these costs in both simulation and optimization contexts:

- The `HoldingCost` class provides a generic implementation for any asset type
- The `StocksHoldingCost` class offers convenient defaults for stock portfolios
- Holding costs can be included both in simulation (for accurate backtesting) and in optimization (for cost-aware allocation decisions)
- The system handles the conversion between annual percentage fees and per-period fees automatically

Understanding and properly accounting for holding costs is crucial for developing realistic trading strategies, especially those involving short positions or leveraged portfolios.

---

