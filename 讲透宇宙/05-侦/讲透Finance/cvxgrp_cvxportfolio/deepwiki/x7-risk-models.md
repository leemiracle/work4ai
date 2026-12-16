<!-- source: DeepWiki mcp.deepwiki.com · repo cvxgrp/cvxportfolio · extra page Risk Models · fetched 2026-11-12 -->

# Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOs_ROADMAP.rst](TODOs_ROADMAP.rst)
- [cvxportfolio/costs.py](cvxportfolio/costs.py)
- [cvxportfolio/estimator.py](cvxportfolio/estimator.py)
- [cvxportfolio/policies.py](cvxportfolio/policies.py)
- [cvxportfolio/result.py](cvxportfolio/result.py)
- [cvxportfolio/returns.py](cvxportfolio/returns.py)
- [cvxportfolio/risks.py](cvxportfolio/risks.py)
- [cvxportfolio/simulator.py](cvxportfolio/simulator.py)
- [cvxportfolio/tests/test_simulator.py](cvxportfolio/tests/test_simulator.py)
- [examples/etfs.py](examples/etfs.py)
- [examples/market_neutral.py](examples/market_neutral.py)
- [examples/market_neutral_nocosts.py](examples/market_neutral_nocosts.py)
- [examples/risk_models.py](examples/risk_models.py)
- [examples/strategies/sp500_targetvol_daily.py](examples/strategies/sp500_targetvol_daily.py)

</details>



Risk models in cvxportfolio are objective terms that quantify and penalize potential volatility and losses in a portfolio. They play a crucial role in balancing expected returns against risk in optimization-based portfolio management. This page covers the different types of risk models available, how they work, and how to use them effectively in portfolio optimization.

For information about transaction costs and holding costs, which are sometimes combined with risk models in the objective function, see [Transaction Costs](#2.4.3) and [Holding Costs](#2.4.4). For information about returns forecasting, see [Returns Models](#2.4.1).

## Risk Model Architecture

Risk models in cvxportfolio inherit from the `Cost` base class, which allows them to be combined with other objective terms and constraints. The risk models are typically used in the objective function of optimization policies as penalty terms.

```mermaid
classDiagram
    class Cost {
        +__mul__(other)
        +__add__(other)
        +__sub__(other)
        +__le__(other)
        +__ge__(other)
        +compile_to_cvxpy()
    }
    
    class FullCovariance {
        -Sigma
        -_sigma_sqrt
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class DiagonalCovariance {
        -sigma_squares
        -_sigmas_parameter
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class FactorModelCovariance {
        -F
        -d
        -Sigma_F
        -num_factors
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class RiskForecastError {
        -sigma_squares
        -_sigmas_parameter
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    class WorstCaseRisk {
        -risks
        +initialize_estimator()
        +values_in_time()
        +compile_to_cvxpy()
    }
    
    Cost <|-- FullCovariance
    Cost <|-- DiagonalCovariance
    Cost <|-- FactorModelCovariance
    Cost <|-- RiskForecastError
    Cost <|-- WorstCaseRisk
```

Sources: [cvxportfolio/risks.py:35-368](), [cvxportfolio/costs.py:98-175]()

## Risk Model Integration in the System

Risk models integrate with the broader system architecture as components of policy optimization and constraints.

```mermaid
flowchart TD
    subgraph "Data Flow"
        MD["MarketData"]
        HR["Historical Returns"]
        HV["Historical Volumes"]
        CP["Current Prices"]
        MD --> HR
        MD --> HV
        MD --> CP
    end

    subgraph "Risk Model Estimation"
        RM["Risk Models"]
        FC["FullCovariance"]
        DC["DiagonalCovariance"]
        FMC["FactorModelCovariance"]
        RFE["RiskForecastError"]
        WCR["WorstCaseRisk"]
        
        RM --> FC
        RM --> DC
        RM --> FMC
        RM --> RFE
        RM --> WCR
        
        HR --> FC
        HR --> DC
        HR --> FMC
        HR --> RFE
    end

    subgraph "Policy Components"
        RF["ReturnsForecast"]
        TC["Transaction Costs"]
        HC["Holding Costs"]
        CON["Constraints"]
    end

    subgraph "Optimization Policy"
        SPO["SinglePeriodOptimization"]
        MPO["MultiPeriodOptimization"]
        
        RF --> SPO & MPO
        RM --> SPO & MPO
        TC --> SPO & MPO
        HC --> SPO & MPO
        CON --> SPO & MPO
    end

    subgraph "Simulation"
        SIM["MarketSimulator"]
        
        SPO --> SIM
        MPO --> SIM
        MD --> SIM
    end

    subgraph "Results"
        BR["BacktestResult"]
        SIM --> BR
    end
```

Sources: [cvxportfolio/simulator.py:35-80](), [cvxportfolio/policies.py:672-796]()

## Types of Risk Models

### FullCovariance

The `FullCovariance` class implements a quadratic risk model using the full covariance matrix of asset returns. This is represented mathematically as:

$$(w^+_t - w^b_t)^T \Sigma_t (w^+_t - w^b_t)$$

where $w^+_t$ are the post-trade weights, $w^b_t$ are the benchmark weights, and $\Sigma_t$ is the covariance matrix.

```python
# Basic usage
risk_model = cvx.FullCovariance()

# With custom covariance forecaster
from cvxportfolio.forecast import HistoricalFactorizedCovariance
forecaster = HistoricalFactorizedCovariance(rolling=pd.Timedelta('365d'))
risk_model = cvx.FullCovariance(Sigma=forecaster)
```

By default, `FullCovariance` uses `HistoricalFactorizedCovariance` to compute the full covariance matrix from past returns at each point in time and factorizes it for computational efficiency.

Sources: [cvxportfolio/risks.py:66-150]()

### DiagonalCovariance

The `DiagonalCovariance` class implements a simplified risk model using only the diagonal elements of the covariance matrix (the variances):

$$(w^+_t - w^b_t)^T \mathbf{diag}(\sigma_t^2) (w^+_t - w^b_t)$$

This model ignores correlations between assets, focusing only on individual asset volatilities.

```python
# Basic usage
risk_model = cvx.DiagonalCovariance()

# With custom variance forecaster
from cvxportfolio.forecast import HistoricalVariance
forecaster = HistoricalVariance(half_life=pd.Timedelta('30d'))
risk_model = cvx.DiagonalCovariance(sigma_squares=forecaster)
```

`DiagonalCovariance` is computationally more efficient than `FullCovariance` and can be more stable when correlations are difficult to estimate accurately.

Sources: [cvxportfolio/risks.py:222-291]()

### FactorModelCovariance

The `FactorModelCovariance` class implements a factor model representation of the covariance matrix:

$$(w^+_t - w^b_t)^T (F \Sigma_F F^T + \mathbf{diag}(d)) (w^+_t - w^b_t)$$

where:
- $F$ is the factor exposure matrix
- $\Sigma_F$ is the factor covariance matrix
- $d$ is the vector of idiosyncratic variances

```python
# Basic usage with automatic factor extraction
risk_model = cvx.FactorModelCovariance(num_factors=5)

# With user-provided factors
F = pd.DataFrame(...) # Factor exposures
Sigma_F = pd.DataFrame(...) # Factor covariance
d = pd.Series(...) # Idiosyncratic variances
risk_model = cvx.FactorModelCovariance(F=F, Sigma_F=Sigma_F, d=d)
```

`FactorModelCovariance` provides a good balance between accuracy and computational efficiency, especially for large asset universes.

Sources: [cvxportfolio/risks.py:294-436]()

### RiskForecastError

The `RiskForecastError` class implements a risk model that accounts for the uncertainty in return forecasts:

$$\delta^T |w^+_t - w^b_t|$$

where $\delta$ represents the standard errors of the return estimates.

```python
# Basic usage
risk_model = cvx.RiskForecastError()

# With custom error forecaster
from cvxportfolio.forecast import HistoricalMeanError
forecaster = HistoricalMeanError(rolling=pd.Timedelta('180d'))
risk_model = cvx.RiskForecastError(deltas=forecaster)
```

This model can make portfolios more robust to estimation errors.

Sources: [cvxportfolio/risks.py:153-219]()

### WorstCaseRisk

The `WorstCaseRisk` class considers the worst-case risk across multiple risk models for robust optimization:

```python
# Combining multiple risk models
risk_models = [
    cvx.FullCovariance(),
    cvx.DiagonalCovariance() + 0.25 * cvx.DiagonalCovariance()
]
worst_case_risk = cvx.WorstCaseRisk(risk_models)
```

This approach helps create portfolios that are robust to model uncertainty.

Sources: [cvxportfolio/risks.py:474-531]()

## Using Risk Models

### In Optimization Policies

Risk models are most commonly used as penalty terms in optimization policies:

```python
# Basic mean-variance optimization
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(), 
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)

# Multi-period optimization with factor model
policy = cvx.MultiPeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    planning_horizon=3
)
```

The coefficient before the risk model (0.5 in the examples) controls the risk aversion level.

Sources: [cvxportfolio/policies.py:672-796](), [examples/risk_models.py:142-149]()

### As Constraints

Risk models can also be used as constraints to enforce volatility limits:

```python
# Target volatility constraint
target_volatility = 0.05 / np.sqrt(252)  # 5% annualized volatility
constraints = [
    cvx.FullCovariance() <= target_volatility**2,
    cvx.LongOnly(),
    cvx.LeverageLimit(1)
]

policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(),
    constraints
)
```

This constraint ensures that the portfolio's estimated volatility does not exceed the target.

Sources: [examples/market_neutral_nocosts.py:66-75]()

### Combining Risk Models

Risk models can be combined for more robust risk management:

```python
# Weighted combination of risk models
risk_model = 0.6 * cvx.FullCovariance() + 0.4 * cvx.DiagonalCovariance()

# Combined with transaction costs and holding costs
objective = cvx.ReturnsForecast() \
    - gamma_risk * risk_model \
    - gamma_trade * cvx.TransactionCost() \
    - cvx.HoldingCost()
```

Combining different risk models can provide more stable estimates and better out-of-sample performance.

Sources: [examples/market_neutral.py:78-83]()

## Performance Considerations

Risk models vary significantly in computational cost:

| Risk Model | Performance | Memory Usage | Appropriate Universe Size |
|------------|-------------|--------------|---------------------------|
| DiagonalCovariance | Very fast | Low | Any size |
| FactorModelCovariance | Fast with few factors | Medium | Up to thousands of assets |
| FullCovariance | Slowest | High | Up to hundreds of assets |
| RiskForecastError | Fast | Low | Any size |
| WorstCaseRisk | Depends on component models | Depends on component models | Depends on component models |

For large universes (500+ assets):
- Consider using `FactorModelCovariance` with a small number of factors
- Set `ignore_dpp=True` in policy constructors to disable DPP caching for large problems
- Use appropriate solvers (ECOS for smaller problems, CLARABEL for larger ones)

```python
# Efficient setup for large universes
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    ignore_dpp=True,
    solver='CLARABEL'
)
```

Sources: [examples/market_neutral.py:83-92](), [examples/market_neutral_nocosts.py:80-83]()

## Common Pitfalls

1. **Non-convexity issues**: Ensure combinations of risk models remain convex. For example, using a negative coefficient with a risk model can create non-convex objectives, which will raise `ConvexityError`.

2. **Estimation errors**: Historical covariance matrices can be poorly estimated with limited data. Consider:
   - Using longer history
   - Applying exponential smoothing (set `half_life` parameter)
   - Using factor models with a small number of factors

3. **Computational challenges**: Full covariance models with large universes can be computationally intensive:
   - First-time calculations may be slow but are cached for future use
   - Consider using simpler models for initial testing

4. **Risk constraint feasibility**: When using risk models as constraints, ensure the constraint is feasible. An overly tight risk constraint may result in infeasible optimization problems.

Sources: [cvxportfolio/tests/test_simulator.py:554-568]()

## Examples

### Basic Mean-Variance Optimization

```python
import cvxportfolio as cvx

# Create a policy with full covariance risk model
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - 0.5 * cvx.FullCovariance(),
    [cvx.LongOnly(), cvx.LeverageLimit(1)]
)

# Backtest the policy
simulator = cvx.StockMarketSimulator(['AAPL', 'MSFT', 'GOOG', 'AMZN'])
result = simulator.backtest(policy)
```

### Market Neutral Strategy with Target Volatility

```python
import cvxportfolio as cvx
import numpy as np

# Target volatility (5% annualized)
target_volatility = 0.05 / np.sqrt(252)

# Create a policy with volatility constraint
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast(),
    [
        cvx.FullCovariance() <= target_volatility**2,
        cvx.DollarNeutral(),
        cvx.MarketNeutral(),
        cvx.LeverageLimit(7)
    ]
)
```

### Multi-Factor Risk Model for Large Universe

```python
import cvxportfolio as cvx

# Create a policy with factor model risk
policy = cvx.SinglePeriodOptimization(
    cvx.ReturnsForecast() - cvx.FactorModelCovariance(num_factors=5),
    [cvx.LongOnly(), cvx.LeverageLimit(1)],
    ignore_dpp=True,
    solver='CLARABEL'
)

# Backtest with a large universe
simulator = cvx.StockMarketSimulator(large_universe_list)
result = simulator.backtest(policy)
```

Sources: [examples/market_neutral_nocosts.py:62-83](), [examples/strategies/sp500_targetvol_daily.py:28-46]()

---

