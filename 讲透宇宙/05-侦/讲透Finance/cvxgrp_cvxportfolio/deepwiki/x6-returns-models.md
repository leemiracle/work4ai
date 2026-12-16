<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page Returns Models · fetched 2026-11-12 -->

# Returns Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/forecast.py](cvxportfolio/forecast.py)
- [cvxportfolio/hyperparameters.py](cvxportfolio/hyperparameters.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_constraints.py](cvxportfolio/tests/test_constraints.py)
- [cvxportfolio/tests/test_costs.py](cvxportfolio/tests/test_costs.py)
- [cvxportfolio/tests/test_estimator.py](cvxportfolio/tests/test_estimator.py)
- [cvxportfolio/tests/test_forecast.py](cvxportfolio/tests/test_forecast.py)
- [cvxportfolio/tests/test_hyperparameters.py](cvxportfolio/tests/test_hyperparameters.py)
- [cvxportfolio/tests/test_policies.py](cvxportfolio/tests/test_policies.py)
- [cvxportfolio/tests/test_returns.py](cvxportfolio/tests/test_returns.py)
- [cvxportfolio/tests/test_risks.py](cvxportfolio/tests/test_risks.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/user_provided_forecasters.py](examples/user_provided_forecasters.py)

</details>



Returns models in cvxportfolio are essential components that predict future asset returns for portfolio optimization. These models form the foundation of the expected return term in optimization objectives and are typically the primary factor driving portfolio allocation decisions. This page explains the returns modeling system in cvxportfolio, including built-in forecasting methods and how to use custom forecasters. For information about risk modeling, see [Risk Models](#2.4.2).

## Core Returns Model Classes

The cvxportfolio library provides three main classes for returns modeling:

```mermaid
classDiagram
    class Cost {
        +compile_to_cvxpy()
    }
    class ReturnsForecast {
        +r_hat
        +decay
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    class ReturnsForecastError {
        +error_model
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    class CashReturn {
        +cash_returns
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    Cost <|-- ReturnsForecast
    Cost <|-- ReturnsForecastError
    Cost <|-- CashReturn
```

Sources: [cvxportfolio/returns.py:115-196](), [cvxportfolio/returns.py:52-114](), [cvxportfolio/returns.py:197-257](), [cvxportfolio/costs.py:99-141]()

### ReturnsForecast

`ReturnsForecast` is the primary class for modeling expected returns of non-cash assets. It represents the objective term:

$$\hat{r}_t^T z_t$$

Where $\hat{r}_t$ represents the forecasted returns at time $t$, and $z_t$ represents the trade weight vector.

Key features:
- Can use historical data to compute forecasts automatically
- Accepts user-provided forecasts
- Has a decay parameter for multi-period optimization
- Default forecaster is `HistoricalMeanReturn`

Example usage:
```python
# Default usage (historical mean returns)
returns_model = cvx.ReturnsForecast()

# With custom forecaster parameters
from cvxportfolio.forecast import HistoricalMeanReturn
returns_model = cvx.ReturnsForecast(
    r_hat=HistoricalMeanReturn(rolling=pd.Timedelta('365d')))

# With user-provided forecasts
returns_model = cvx.ReturnsForecast(r_hat=my_forecasts_dataframe)
```

Sources: [cvxportfolio/returns.py:115-196]()

### ReturnsForecastError

`ReturnsForecastError` models uncertainty in returns forecasts. It's used to penalize positions in assets with higher forecast uncertainty, which is a form of robust optimization. By default, it uses the root-mean-squared error of historical returns around their mean.

Sources: [cvxportfolio/returns.py:197-257]()

### CashReturn

`CashReturn` models the return of the cash account. By default, the forecast of cash return is the observed value from the last period.

This component is automatically included in `SinglePeriodOptimization` and `MultiPeriodOptimization` policies unless explicitly disabled with `include_cash_return=False`.

Sources: [cvxportfolio/returns.py:52-114]()

## Returns Forecasting System

The returns forecasting system in cvxportfolio is built on a flexible architecture that allows using built-in forecasters or custom user-defined ones.

```mermaid
flowchart TB
    subgraph "Forecaster Types"
        HMR["HistoricalMeanReturn"]
        RMR["RegressionMeanReturn"]
        UPF["UserProvidedForecasts"]
        CF["CustomForecaster"]
    end
    
    subgraph "ReturnsForecast Workflow"
        RF["ReturnsForecast(r_hat)"]
        PD["Past Data\n(past_returns)"]
        RF --> FO["Forecast\nOperation"]
        PD --> FO
        FO --> CV["Current\nValue"]
        CV --> OT["Objective\nTerm"]
    end
    
    HMR --> RF
    RMR --> RF
    UPF --> RF
    CF --> RF
```

Sources: [cvxportfolio/returns.py:115-196](), [cvxportfolio/forecast.py:380-465]()

### Built-in Forecasters

The main built-in forecaster for returns is `HistoricalMeanReturn`, which computes the mean of historical returns. It supports:

1. **Full historical mean**: Uses all available past returns data (default)
2. **Rolling window**: Specifies a time window for computing means (e.g., last year only)
3. **Exponential smoothing**: Weights recent returns more heavily

```python
# Full historical mean (default)
forecaster = HistoricalMeanReturn()

# Rolling window of 1 year
forecaster = HistoricalMeanReturn(rolling=pd.Timedelta('365d'))

# Exponential smoothing with half-life of 30 days
forecaster = HistoricalMeanReturn(half_life=pd.Timedelta('30d'))

# Combination of both
forecaster = HistoricalMeanReturn(
    rolling=pd.Timedelta('365d'),
    half_life=pd.Timedelta('30d'))
```

Sources: [cvxportfolio/forecast.py:380-465](), [cvxportfolio/forecast.py:233-254](), [cvxportfolio/forecast.py:356-378]()

### Custom Forecasters

You can create custom forecasters by either:

1. Providing pre-computed forecasts as a DataFrame
2. Implementing a class with a `values_in_time` method

For example, a simple custom forecaster might look like:

```python
class WindowMeanReturns:
    def __init__(self, window=20):
        self.window = window
        
    def values_in_time(self, past_returns, **kwargs):
        # Use only the most recent window periods
        recent_returns = past_returns.iloc[-self.window:, :-1]
        return recent_returns.mean()
```

This can then be used in a `ReturnsForecast`:

```python
returns_model = cvx.ReturnsForecast(r_hat=WindowMeanReturns(window=10))
```

Sources: [examples/user_provided_forecasters.py:57-85]()

## Integration with Optimization Policies

Returns models are integrated with optimization policies as terms in the objective function.

```mermaid
flowchart TB
    RF["ReturnsForecast"]
    RM["Risk Models"]
    TC["Transaction Costs"]
    HC["Holding Costs"]
    
    subgraph "SinglePeriodOptimization"
        RF --> OBJ["Objective Function"]
        RM --> OBJ
        TC --> OBJ
        HC --> OBJ
        OBJ --> OPT["Optimization"]
        CON["Constraints"] --> OPT
        OPT --> W["Optimal Weights"]
    end
```

### In SinglePeriodOptimization

Returns forecast is typically the first term in the objective, representing the expected return to maximize:

```python
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)
```

The negative sign before risk terms reflects that we want to maximize returns while minimizing risk.

Sources: [cvxportfolio/policies.py:671-758](), [cvxportfolio/tests/test_policies.py:686-696]()

### In MultiPeriodOptimization

For multi-period optimization, the `decay` parameter in `ReturnsForecast` becomes important. It determines how quickly the return forecasts decay in future periods:

- `decay=1.0` (default): No decay, same forecast used for all periods
- `decay=0.5`: Forecast halves each period
- `decay=0.0`: Only the current period's forecast is considered

```python
returns_model = cvx.ReturnsForecast(decay=0.8)  # Mild decay
```

At step τ of the MPO policy (where τ=0 is the initial step), the return predictions are multiplied by `decay^τ`.

Sources: [cvxportfolio/returns.py:146-157](), [cvxportfolio/returns.py:258-280]()

## Implementation and Performance Considerations

### Caching Mechanism

The forecasting system implements caching to avoid redundant calculations:

1. **On-line caching**: If multiple components need the same forecast (e.g., in multi-period optimization), it's computed only once
2. **Persistent caching**: Forecasted values can be saved to disk and reused in subsequent back-tests on the same market data

This is particularly useful for expensive computations like large covariance matrices.

Sources: [cvxportfolio/forecast.py:117-167]()

### Efficient Sequential Evaluation

Forecasters are optimized for sequential evaluation in time-series:

```mermaid
flowchart LR
    INIT["Initialize\nForecaster"] --> t1["Evaluate\nat t=1"]
    t1 --> t2["Evaluate\nat t=2"]
    t2 --> t3["Evaluate\nat t=3"]
    t3 --> "..."
    
    subgraph "Sequential Evaluation"
        direction TB
        FROM["From Scratch\n(first time)"] --> EF["_initial_compute()"]
        UPDATE["Update\n(subsequent times)"] --> EU["_online_update()"]
    end
    
    t1 --> FROM
    t2 --> UPDATE
    t3 --> UPDATE
```

At each time point, forecasters determine whether to:
1. Compute from scratch (first evaluation or after significant changes)
2. Update the previous value with new observations (more efficient)

This approach is much more efficient than recomputing from scratch for each time step, especially for covariance matrices.

Sources: [cvxportfolio/forecast.py:248-312]()

### Kelly Criterion

Variance, covariance, and standard deviation forecasters implement a `kelly` parameter (True by default) which implements a simplification related to the Kelly criterion for optimization.

For covariance matrices, using `kelly=True` means:
- Σᵏᵉˡˡʸ = E[rₜrₜᵀ] = Σ + μμᵀ

This results in the Markowitz optimization corresponding to a second-order Taylor approximation of a risk-constrained Kelly objective.

Sources: [cvxportfolio/forecast.py:38-58]()

## Examples and Practical Usage

### Basic Usage with Default Parameters

```python
# Simple mean-variance optimization with default returns forecaster
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)

# Run a backtest with this policy
result = cvx.StockMarketSimulator(['AAPL', 'MSFT', 'GOOG']).backtest(policy)
```

### Using Custom Rolling Windows

```python
from cvxportfolio.forecast import HistoricalMeanReturn

# Use only returns from the last 60 days
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(
        r_hat=HistoricalMeanReturn(rolling=pd.Timedelta('60d'))
    ) - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)
```

### Providing Your Own Forecasts

```python
# Assuming my_forecasts is a DataFrame with your return predictions
# It should have datetime index and stocks as columns
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(r_hat=my_forecasts) - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly()]
)
```

Sources: [cvxportfolio/returns.py:160-187](), [examples/user_provided_forecasters.py:55-130]()

## Conclusion

Returns models are a fundamental component of portfolio optimization in cvxportfolio. They drive the asset allocation decisions by providing forecasts of expected returns. The library offers flexibility in how these forecasts are generated:

1. Using historical means with various parameters
2. Implementing custom forecasting methods
3. Providing externally generated forecasts

When developing a portfolio strategy, careful consideration of the returns model is essential, as it directly impacts the resulting asset allocations and portfolio performance.

---

