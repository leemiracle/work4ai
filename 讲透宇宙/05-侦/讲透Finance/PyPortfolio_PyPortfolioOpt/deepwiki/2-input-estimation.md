<!-- source: DeepWiki mcp.deepwiki.com · repo PyPortfolio/PyPortfolioOpt · page 2 Input Estimation · fetched 2026-11-12 -->

# Input Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/expected_returns.py](pypfopt/expected_returns.py)
- [pypfopt/risk_models.py](pypfopt/risk_models.py)
- [tests/test_expected_returns.py](tests/test_expected_returns.py)
- [tests/test_risk_models.py](tests/test_risk_models.py)

</details>



## Purpose and Scope

Input Estimation is the first step in portfolio optimization, responsible for converting historical price data into the mathematical parameters required by optimization algorithms. Specifically, this involves estimating **expected returns** ($\mu$) and **risk models** ($\Sigma$, typically the covariance matrix) from historical asset prices.

This document provides an overview of the input estimation pipeline and the two core modules that implement it. For detailed documentation of specific estimation methods, see:
- [Expected Returns](#2.1) — methods for estimating $\mu$
- [Risk Models](#2.2) — methods for estimating $\Sigma$

For information about how these inputs are used in optimization, see [Optimization Methods](#3).

Sources: [pypfopt/expected_returns.py:1-21](), [pypfopt/risk_models.py:1-22]()

## Input Requirements for Portfolio Optimization

Portfolio optimization algorithms require two key inputs:

| Input | Symbol | Description | Module |
|-------|--------|-------------|--------|
| **Expected Returns** | $\mu$ | Vector of anticipated annual returns for each asset | `pypfopt.expected_returns` [pypfopt/expected_returns.py:1-21]() |
| **Risk Model** | $\Sigma$ | Covariance matrix quantifying asset volatilities and correlations | `pypfopt.risk_models` [pypfopt/risk_models.py:1-22]() |

The quality of these estimates directly impacts optimization results. Poor estimates can lead to unstable portfolios with excessive concentration in specific assets. PyPortfolioOpt provides multiple estimation methods to balance statistical robustness with practical applicability.

Sources: [pypfopt/expected_returns.py:1-21](), [pypfopt/risk_models.py:1-22]()

## Module Architecture

```mermaid
graph TB
    subgraph "Data Input"
        Prices["Historical Prices<br/>(pd.DataFrame)"]
    end
    
    subgraph "pypfopt.expected_returns"
        RFP["returns_from_prices()"]
        MHR["mean_historical_return()"]
        EMA["ema_historical_return()"]
        CAPM["capm_return()"]
        ReturnModel["return_model()<br/>(convenience function)"]
    end
    
    subgraph "pypfopt.risk_models"
        SC["sample_cov()"]
        SemiCov["semicovariance()"]
        ExpCov["exp_cov()"]
        CS["CovarianceShrinkage"]
        RiskMatrix["risk_matrix()<br/>(convenience function)"]
    end
    
    subgraph "Outputs"
        Mu["Expected Returns mu<br/>(pd.Series)"]
        Sigma["Covariance Matrix S<br/>(pd.DataFrame)"]
    end
    
    Prices --> RFP
    Prices --> MHR
    Prices --> EMA
    Prices --> CAPM
    Prices --> ReturnModel
    
    Prices --> SC
    Prices --> SemiCov
    Prices --> ExpCov
    Prices --> CS
    Prices --> RiskMatrix
    
    MHR --> Mu
    EMA --> Mu
    CAPM --> Mu
    ReturnModel --> Mu
    
    SC --> Sigma
    SemiCov --> Sigma
    ExpCov --> Sigma
    CS --> Sigma
    RiskMatrix --> Sigma
    
    RFP -.->|used internally| MHR
    RFP -.->|used internally| EMA
    RFP -.->|used internally| CAPM
    RFP -.->|used internally| SC
    RFP -.->|used internally| SemiCov
    RFP -.->|used internally| ExpCov
```

**Module Architecture: Input Estimation Components**

The input estimation layer consists of two parallel modules that process historical prices independently. Both modules share common utilities for converting between prices and returns via functions such as `returns_from_prices()` [pypfopt/expected_returns.py:41-62]() and `_is_positive_semidefinite()` [pypfopt/risk_models.py:33-55]().

Sources: [pypfopt/expected_returns.py:1-21](), [pypfopt/risk_models.py:1-31]()

## Data Format Requirements

All estimation functions in PyPortfolioOpt expect data in a standardized format:

### Price Data Format

```python
# Expected format: pd.DataFrame
# - Index: dates (datetime index)
# - Columns: asset tickers/identifiers
# - Values: adjusted closing prices

df = pd.read_csv("prices.csv", parse_dates=True, index_col="date")
```

### Key Characteristics

| Aspect | Requirement | Notes |
|--------|-------------|-------|
| **Data Type** | `pd.DataFrame` | Functions issue runtime warnings for numpy arrays but still process them [pypfopt/expected_returns.py:159-161](), [pypfopt/risk_models.py:194-196]() |
| **Index** | Datetime | Dates should be in chronological order |
| **Columns** | Ticker symbols | Used to label outputs |
| **Values** | Adjusted prices | Must account for splits and dividends |
| **Missing Data** | Handled automatically | Leading NaNs are dropped; internal gaps may cause warnings [pypfopt/expected_returns.py:29-38]() |
| **Frequency** | Daily by default | Configurable via `frequency` parameter (252 for daily, 52 for weekly, etc.) [pypfopt/expected_returns.py:130-150]() |

### Returns vs Prices

Most functions accept prices by default, but can also work with returns data:

```python
# Method 1: Pass prices (default)
mu = expected_returns.mean_historical_return(prices)

# Method 2: Pass returns with flag
returns = expected_returns.returns_from_prices(prices)
mu = expected_returns.mean_historical_return(returns, returns_data=True)
```

Sources: [pypfopt/expected_returns.py:41-62](), [pypfopt/expected_returns.py:129-172](), [pypfopt/risk_models.py:172-203]()

## Estimation Pipeline

```mermaid
flowchart LR
    subgraph Input["1. Raw Data"]
        P["prices<br/>(pd.DataFrame)"]
    end
    
    subgraph Transform["2. Transformation"]
        RFP["returns_from_prices()"]
        Returns["returns<br/>(pd.DataFrame)"]
    end
    
    subgraph EstReturns["3a. Expected Returns"]
        MHR["mean_historical_return()"]
        EMA["ema_historical_return()"]
        CAPM["capm_return()"]
    end
    
    subgraph EstRisk["3b. Risk Models"]
        SC["sample_cov()"]
        ShrinkCS["CovarianceShrinkage.ledoit_wolf()"]
        ExpCov["exp_cov()"]
    end
    
    subgraph Output["4. Optimization Inputs"]
        Mu["mu (pd.Series)"]
        Sigma["S (pd.DataFrame)"]
    end
    
    P --> RFP
    RFP --> Returns
    
    Returns --> MHR
    Returns --> EMA
    Returns --> CAPM
    Returns --> SC
    Returns --> ShrinkCS
    Returns --> ExpCov
    
    MHR --> Mu
    EMA --> Mu
    CAPM --> Mu
    
    SC --> Sigma
    ShrinkCS --> Sigma
    ExpCov --> Sigma
```

**Data Flow: Price Data to Optimization Inputs**

The pipeline follows these steps:
1. **Load Historical Prices**: Daily adjusted closing prices for all assets.
2. **Convert to Returns**: Using `returns_from_prices()` [pypfopt/expected_returns.py:41-62]().
3. **Estimate Parameters**: Apply statistical methods to compute $\mu$ and $\Sigma$.
4. **Annualize Results**: Scale to annual frequency (default: 252 trading days) [pypfopt/expected_returns.py:130-150](), [pypfopt/risk_models.py:172-185]().

Sources: [pypfopt/expected_returns.py:41-62](), [pypfopt/expected_returns.py:129-172](), [pypfopt/risk_models.py:172-203]()

## Expected Returns Estimation (Overview)

The `pypfopt.expected_returns` module provides three main approaches for estimating future returns:

### Available Methods

| Method | Function | Key Characteristic | Typical Use Case |
|--------|----------|-------------------|------------------|
| **Mean Historical Return** | `mean_historical_return()` [pypfopt/expected_returns.py:129-172]() | Simple arithmetic or geometric mean | Baseline estimate |
| **Exponential Moving Average** | `ema_historical_return()` [pypfopt/expected_returns.py:174-204]() | Recent data weighted more heavily | Capturing recent trends |
| **CAPM** | `capm_return()` | Beta-based market model | Factor-based estimation |

For detailed documentation, parameter descriptions, and usage examples, see [Expected Returns](#2.1).

Sources: [pypfopt/expected_returns.py:13-20](), [pypfopt/expected_returns.py:91-127]()

## Risk Model Estimation (Overview)

The `pypfopt.risk_models` module provides methods for estimating covariance matrices:

### Available Methods

| Method | Function | Key Characteristic | Recommended? |
|--------|----------|-------------------|--------------|
| **Sample Covariance** | `sample_cov()` [pypfopt/risk_models.py:172-203]() | Unbiased but high estimation error | ❌ No — use shrinkage instead |
| **Semicovariance** | `semicovariance()` [pypfopt/risk_models.py:206-250]() | Downside risk focus | ✓ For downside risk optimization |
| **Exponential Covariance** | `exp_cov()` | Recent data weighted more | ✓ For recent trend focus |
| **Ledoit-Wolf Shrinkage** | `CovarianceShrinkage.ledoit_wolf()` | Optimal shrinkage towards structured target | ✅ **Recommended default** |
| **Oracle Approximating Shrinkage** | `CovarianceShrinkage.oracle_approximating()` | Lower MSE for Gaussian data | ✓ Alternative to Ledoit-Wolf |

For detailed documentation of covariance matrix estimation techniques, see [Risk Models](#2.2).

Sources: [pypfopt/risk_models.py:7-22](), [pypfopt/risk_models.py:116-170]()

## Convenience Functions

Both modules provide top-level convenience functions that dispatch to specific methods based on a string parameter:

### return_model()

```python
from pypfopt import expected_returns

# Single function for all return estimation methods
mu = expected_returns.return_model(
    prices,
    method="mean_historical_return",  # or "ema_historical_return", "capm_return"
    returns_data=False,
    **kwargs  # method-specific parameters
)
```

Supported methods are defined in [pypfopt/expected_returns.py:91-127]().

### risk_matrix()

```python
from pypfopt import risk_models

# Single function for all risk estimation methods
S = risk_models.risk_matrix(
    prices,
    method="ledoit_wolf",  # recommended default
    returns_data=False,
    **kwargs  # method-specific parameters
)
```

Supported methods are defined in [pypfopt/risk_models.py:116-170]().

Sources: [pypfopt/expected_returns.py:91-127](), [pypfopt/risk_models.py:116-170]()

## Practical Considerations

- **Frequency Parameter**: Controls annualization (default 252 for daily trading days) [pypfopt/expected_returns.py:130-150](), [pypfopt/risk_models.py:172-185]().
- **Log Returns vs Simple Returns**: Supported across return and risk functions via `log_returns=True` [pypfopt/expected_returns.py:41-62](), [pypfopt/risk_models.py:172-203]().
- **Handling Missing Data**: Leading NaNs are dropped automatically, while internal gaps raise warnings via `_check_returns()` [pypfopt/expected_returns.py:29-38]().
- **Positive Semidefinite Matrices**: Non-PSD covariance matrices are automatically fixed via `fix_nonpositive_semidefinite()` using spectral or diagonal methods [pypfopt/risk_models.py:33-114]().

Sources: [pypfopt/expected_returns.py:29-62](), [pypfopt/risk_models.py:33-114]()

---

