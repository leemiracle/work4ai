<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 5 Utilities and Financial Metrics · fetched 2026-12-07 -->

# Utilities and Financial Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document covers the utility functions and financial performance metrics used throughout the rl-portfolio-management system. These utilities provide essential mathematical operations for portfolio evaluation, performance measurement, and data normalization. The module includes standard financial metrics such as Sharpe ratio and Maximum Drawdown, as well as mathematical utilities like softmax normalization that support the reinforcement learning pipeline.

For information about data preprocessing utilities, see [Data Pipeline](#8). For details about the core portfolio simulation and reward calculations, see [Portfolio Simulation (PortfolioSim)](#3.3).

## Core Financial Metrics

The system implements two fundamental financial performance metrics that are commonly used in portfolio management and algorithmic trading evaluation.

### Sharpe Ratio Calculation

The `sharpe` function calculates the risk-adjusted return metric, providing a standardized way to evaluate portfolio performance relative to volatility. The implementation follows the naive Sharpe ratio formula (equation 28 from the referenced research) with configurable frequency scaling and risk-free rate.

```python
def sharpe(returns, freq=30, rfr=0.0):
    """Given a set of returns, calculates naive (rfr=0) sharpe (eq 28) """
    return (np.sqrt(freq) * np.mean(returns - rfr)) / (np.std(returns - rfr) + eps)
```

The function accepts returns data, a frequency parameter for annualization (defaulting to 30 for 30-minute intervals), and an optional risk-free rate. The `eps` constant from the config module prevents division by zero in edge cases.

**Sources:** [rl_portfolio_management/util.py:4-6]()

### Maximum Drawdown (MDD)

The `MDD` function calculates the maximum observed loss from a peak to a trough during a specific period, providing insight into the worst-case scenario for portfolio performance. This metric is crucial for understanding downside risk.

```python
def MDD(X):
    """By nicktids, see issue 15."""
    mdd = 0
    peak = X[0]
    for x in X:
        if x > peak: 
            peak = x
        dd = (peak - x) / peak
        if dd > mdd:
            mdd = dd
    return mdd
```

The algorithm tracks the running maximum (peak) and calculates the relative drawdown at each point, maintaining the maximum drawdown encountered throughout the series.

**Sources:** [rl_portfolio_management/util.py:9-19]()

## Mathematical Utilities

### Softmax Normalization

The `softmax` function implements probability distribution normalization, essential for converting raw neural network outputs into valid portfolio weight allocations. This function includes numerical stability measures and temperature scaling.

```python
def softmax(w, t=1.0):
    """softmax implemented in numpy."""
    log_eps = np.log(eps)
    w = np.clip(w, log_eps, -log_eps)  # avoid inf/nan
    e = np.exp(np.array(w) / t)
    dist = e / np.sum(e)
    return dist
```

The implementation includes clipping to prevent numerical overflow and uses a temperature parameter `t` for controlling the sharpness of the distribution. When `t=1.0`, it produces the standard softmax; lower values create sharper distributions.

**Sources:** [rl_portfolio_management/util.py:22-28]()

## System Integration Flow

**Utility Functions in Portfolio Management Pipeline**

```mermaid
graph TD
    subgraph "RL Training Loop"
        A[Agent] --> B["Portfolio Actions"]
        B --> C["PortfolioSim"]
        C --> D["Portfolio Returns"]
    end
    
    subgraph "Action Processing"
        B --> E["softmax()"]
        E --> F["Normalized Weights"]
        F --> C
    end
    
    subgraph "Performance Evaluation"
        D --> G["sharpe()"]
        D --> H["MDD()"]
        G --> I["Risk-Adjusted Performance"]
        H --> J["Downside Risk Metrics"]
    end
    
    subgraph "Outputs"
        I --> K["Training Metrics"]
        J --> K
        K --> L["Model Evaluation"]
        K --> M["Performance Visualization"]
    end
```

**Sources:** [rl_portfolio_management/util.py:1-29]()

## Function Specifications and Testing

The utility functions are comprehensively tested to ensure mathematical correctness and numerical stability across various input conditions.

| Function | Purpose | Key Parameters | Return Type | Test Coverage |
|----------|---------|----------------|-------------|---------------|
| `sharpe` | Risk-adjusted return | `returns`, `freq=30`, `rfr=0.0` | float | Normal distribution validation |
| `MDD` | Maximum drawdown | `X` (array-like) | float | Edge cases and monotonic sequences |
| `softmax` | Probability normalization | `w`, `t=1.0` | numpy.ndarray | Sum validation and ordering |

### Sharpe Ratio Testing

The Sharpe ratio implementation is validated using statistical properties of normal distributions:

```python
def test_sharpe():
    x = np.random.normal(loc=1, scale=1, size=1000000)
    np.testing.assert_almost_equal(sharpe(x, freq=1), 1, decimal=2)
    
    x = np.random.normal(loc=1/np.sqrt(30), scale=1, size=1000000)
    np.testing.assert_almost_equal(sharpe(x, freq=30), 1, decimal=2)
```

**Sources:** [test/test_utils.py:27-34]()

### Maximum Drawdown Testing

The MDD function is tested with carefully constructed sequences to verify correct peak tracking and drawdown calculation:

```python
def test_maxdrawdown():
    assert MDD(np.array([0, 0, 0, 0, 1, 2, 3])) == 0  # No drawdown
    assert MDD(np.array([0, 0, 0, 0, 1, 2, 1])) == -1  # 50% drawdown
    assert MDD(np.array([0, 0, 0, 3, 1, 2, 1])) == -2  # 67% drawdown
```

**Sources:** [test/test_utils.py:20-24]()

### Softmax Testing

The softmax function validation ensures proper probability distribution properties:

```python
def test_softmax():
    x = np.random.random((20, 20))
    y = softmax(x)
    np.testing.assert_almost_equal(y.sum(), 1)  # Sums to 1
    assert (y > 0).all() and (y < 1).all()     # Valid probabilities
```

**Sources:** [test/test_utils.py:8-17]()

## Usage Patterns in the Codebase

**Integration Points for Utility Functions**

```mermaid
graph LR
    subgraph "RL Agents"
        A["PPO Agent"] --> B["Action Output"]
        C["VPG Agent"] --> B
    end
    
    subgraph "Action Processing"
        B --> D["softmax()"]
        D --> E["Portfolio Weights"]
    end
    
    subgraph "Environment"
        E --> F["PortfolioEnv"]
        F --> G["PortfolioSim"]
        G --> H["Episode Returns"]
    end
    
    subgraph "Evaluation"
        H --> I["sharpe()"]
        H --> J["MDD()"]
        I --> K["Performance Metrics"]
        J --> K
    end
    
    subgraph "Callbacks & Visualization"
        K --> L["LivePlotNotebook"]
        K --> M["Training Logs"]
    end
```

**Sources:** [rl_portfolio_management/util.py:1-29](), [test/test_utils.py:1-60]()

## Configuration and Constants

The utility functions rely on the `eps` constant from the configuration module to handle numerical edge cases:

- **Purpose**: Prevents division by zero and numerical instability
- **Usage**: Added to standard deviation in Sharpe ratio calculation and used for clipping in softmax
- **Import**: `from .config import eps`

This epsilon value ensures robust behavior when dealing with zero-variance returns or extreme weight values that could cause numerical overflow in the softmax function.

**Sources:** [rl_portfolio_management/util.py:2]()

---

